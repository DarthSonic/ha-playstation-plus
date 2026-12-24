"""The dashboard: views and HTML, made with Node.js from Home Assistant's own state."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.playstation_plus.api import STORE_GAMES
from custom_components.playstation_plus.const import CONF_TIER, STRATEGY_FILE, STRATEGY_URL
from custom_components.playstation_plus.search import SEARCH_GROUPS, SORTS, catalog_search

from .common import FakeSony, make_entry, refresh, setup

ROOT = Path(__file__).parent.parent
STRATEGY = ROOT / "custom_components" / "playstation_plus" / "frontend" / STRATEGY_FILE
RUNNER = Path(__file__).parent / "frontend" / "render_strategy.mjs"
NODE = shutil.which("node")
EVIL = "<img src=x onerror=alert(1)>\"' & Co"

pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is needed for the dashboard")

DETAILS = {
    "id": "x",
    "title": "X",
    "description": f"Erste Zeile\n{EVIL}",
    "publisher": EVIL,
    "players": "1-4",
    "screenshots": [
        "https://image.api.playstation.com/a.png?w=9",
        "javascript:alert(1)",
        'https://image.api.playstation.com/b.png"onload="alert(1)',
    ],
    "hero": "javascript:alert(1)",
    "url": "javascript:alert(1)",
    "complete": True,
}


def snapshot(hass: HomeAssistant, language: str) -> dict[str, Any]:
    """The parts of the frontend's hass object the dashboard reads."""
    return {
        "entities": {
            e.entity_id: {
                "entity_id": e.entity_id,
                "platform": e.platform,
                "device_id": e.device_id,
                "translation_key": e.translation_key,
                "hidden": e.hidden_by is not None,
            }
            for e in er.async_get(hass).entities.values()
        },
        "devices": {
            d.id: {"name": d.name, "name_by_user": d.name_by_user}
            for d in dr.async_get(hass).devices
        },
        "states": {
            s.entity_id: {"state": s.state, "attributes": dict(s.attributes)}
            for s in hass.states.async_all()
        },
        "locale": {"language": language},
    }


async def render(
    hass: HomeAssistant, tmp_path: Path, language: str = "de", **more: Any
) -> dict[str, Any]:
    """Run the strategy and the builders on the current state."""
    path = tmp_path / "input.json"
    data = {"hass": snapshot(hass, language), "details": DETAILS, **more}
    path.write_text(json.dumps(data, default=str), "utf-8")
    result = await hass.async_add_executor_job(
        lambda: subprocess.run(
            [str(NODE), str(RUNNER), str(STRATEGY), str(path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


class Tags(HTMLParser):
    """Collects tags, attributes and addresses; the text is what a reader sees."""

    def __init__(self, html: str) -> None:
        """Read the HTML."""
        super().__init__()
        self.tags: set[str] = set()
        self.names: set[str] = set()
        self.links: list[str] = []
        self.text = ""
        self.feed(html)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Note a tag."""
        self.tags.add(tag)
        self.names.update(name for name, _ in attrs)
        self.links.extend(value or "" for name, value in attrs if name in ("src", "href"))

    def handle_data(self, data: str) -> None:
        """Note the text."""
        self.text += data


async def test_views(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """The views with their lists, and the footer below each."""
    hass.config.language = "de"
    await setup(hass, entry)
    result = await render(hass, tmp_path)
    views = result["dashboard"]["views"]
    assert [v["path"] for v in views] == ["new", "upcoming", "search"]
    assert [(x["kind"], x.get("catalog")) for x in result["lists"]] == [
        ("monthly", None),
        ("new", "game_catalog"),
        ("new", "classics"),
        ("coming", None),
        ("watchlist", None),
        ("removed", None),
    ]
    for view in views:
        assert view["footer"]["card"] == {"type": "custom:playstation-plus-support"}
        assert "support" not in json.dumps(view["sections"])
    monthly, games, classics = result["lists"][:3]
    assert "Amnesia: The Bunker" in monthly["titles"]
    text = Tags(monthly["html"]).text
    assert "noch 12 Tage · bis 04.01.2027 · Horror, Action" in text
    assert "22.12.2026" in Tags(games["html"]).text
    assert classics["titles"]
    assert set(games["titles"]).isdisjoint(classics["titles"])
    dialog = Tags(monthly["dialogs"][0]).text
    assert "Monatsspiel: bis 04.01.2027 sichern (noch 12 Tage)" in dialog
    assert "Essential" in dialog


@pytest.mark.parametrize("tier", ["essential", "extra"])
async def test_smaller_plans(
    hass: HomeAssistant, sony: FakeSony, tmp_path: Path, tier: str
) -> None:
    """Only the lists of the plan."""
    await setup(hass, make_entry(**{CONF_TIER: tier}))
    result = await render(hass, tmp_path)
    catalogs = [x["catalog"] for x in result["lists"] if x["kind"] == "new"]
    assert catalogs == (["game_catalog"] if tier == "extra" else [])


async def test_options_and_no_entities(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Without the integration a hint; the parts can be switched off."""
    result = await render(hass, tmp_path)
    assert "config_flow_start" in json.dumps(result["dashboard"])
    await setup(hass, entry)
    config = {"title": "Mine", "layout": "grid", "search": False, "sponsor": False}
    dashboard = (await render(hass, tmp_path, config=config))["dashboard"]
    assert dashboard["title"] == "Mine"
    assert [v["path"] for v in dashboard["views"]] == ["new", "upcoming"]
    assert not [v for v in dashboard["views"] if "footer" in v]
    assert "support" not in json.dumps(dashboard)
    assert '"layout": "grid"' in json.dumps(dashboard)


async def test_playstation_network(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """The view of the own PlayStation: the own account first, then friends, then consoles."""
    await setup(hass, entry)
    psn = MockConfigEntry(domain="playstation_network", title="PSN")
    psn.add_to_hass(hass)
    registry, devices = er.async_get(hass), dr.async_get(hass)

    def add(device: str, domain: str, key: str) -> None:
        found = devices.async_get_or_create(
            config_entry_id=psn.entry_id, identifiers={("playstation_network", device)}, name=device
        )
        registry.async_get_or_create(
            domain,
            "playstation_network",
            f"{device}_{key}",
            config_entry=psn,
            device_id=found.id,
            translation_key=key,
        )

    for person in ("A friend", "Me"):
        for key in ("online_status", "now_playing", "trophy_level"):
            add(person, "sensor", key)
        add(person, "image", "now_playing_image")
    add("Me", "binary_sensor", "ps_plus_status")
    add("PlayStation 5", "media_player", "playstation")

    views = (await render(hass, tmp_path))["dashboard"]["views"]
    view = next(v for v in views if v["path"] == "my-playstation")
    headings = [s["cards"][0].get("heading") for s in view["sections"]]
    assert headings == ["Me", "A friend", "PlayStation 5"]
    kinds = [card["type"] for card in view["sections"][0]["cards"]]
    assert kinds == ["heading", "conditional", "tile", "tile", "tile", "statistics-graph"]
    config = {"my_playstation": False}
    views = (await render(hass, tmp_path, config=config))["dashboard"]["views"]
    assert "my-playstation" not in [v["path"] for v in views]


async def test_text_of_sony_stays_text(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Titles, names and addresses cannot add tags, attributes or scripts."""
    await setup(hass, entry)
    row = {
        "id": "EP0001-EVIL",
        "name": EVIL,
        "platforms": ["PS5", EVIL],
        "price": {"basePrice": EVIL},
    }
    sony.catalogs[STORE_GAMES].insert(0, row)
    await refresh(hass, entry)
    coordinator = entry.runtime_data
    evil = next(e.game for e in coordinator.data.new if "onerror" in e.game.title)
    # Also what the parsers would not let through.
    evil.genres = [EVIL]
    evil.publisher = evil.age_rating = evil.price = EVIL
    evil.platforms = [EVIL]
    await coordinator.async_set_watch(evil.id, True)
    filters = {"genre": [EVIL], "platform": [EVIL]}
    result = await render(
        hass, tmp_path, search=catalog_search(coordinator, limit=50), filters=filters
    )
    pages = [x["html"] for x in result["lists"]]
    pages += [d for x in result["lists"] for d in x["dialogs"]]
    pages += list(result["search"].values())
    assert any(EVIL in Tags(page).text for page in pages)
    known_tags = {
        *("a", "b", "button", "dd", "details", "div", "dl", "dt", "figure", "h2", "ha-icon"),
        *("img", "input", "p", "span", "summary"),
    }
    for page in pages:
        seen = Tags(page)
        assert seen.tags <= known_tags
        assert not {name for name in seen.names if name.startswith("on")}
        assert all(link.startswith("https://") for link in seen.links)


async def test_watch_button(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """The hint on the blueprint shows only while nothing sends the messages."""
    await setup(hass, entry)
    watch = (await render(hass, tmp_path))["watch"]
    assert 'aria-pressed="false"' in watch["off"]
    assert "blueprint_import" not in watch["off"] + watch["sent"]
    assert "Nachricht" in watch["sent"]
    link = next(x for x in Tags(watch["silent"]).links if "blueprint_import" in x)
    path = "blueprints/automation/playstation_plus/playstation_plus_news.yaml"
    assert link.endswith(path.replace("/", "%2F"))
    assert (ROOT / path).is_file()


async def test_search_card(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """The card knows the filters and orders of the command, and labels every value."""
    await setup(hass, entry)
    answer = catalog_search(entry.runtime_data, limit=50)
    chosen = {"catalog": ["classics"], "flags": ["watched"]}
    result = await render(hass, tmp_path, search=answer, filters=chosen)
    assert result["groups"] == list(SEARCH_GROUPS)
    assert result["sorts"] == list(SORTS)
    facets = Tags(result["search"]["facets"]).text
    assert "Monatsspiele3" in facets
    assert "game_catalog" not in facets
    assert "Klassiker-Katalog" in Tags(result["search"]["active"]).text


def flatten(tree: Any, prefix: str = "") -> dict[str, str]:
    """Texts by their dotted keys."""
    if not isinstance(tree, dict):
        return {prefix: str(tree)}
    return {k: v for key, x in tree.items() for k, v in flatten(x, f"{prefix}.{key}").items()}


async def test_texts(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Every language has the same texts with the same placeholders."""
    tables = (await render(hass, tmp_path))["texts"]
    assert set(tables) == {"en", "de", "fr", "es", "it"}
    english = flatten(tables["en"])
    for table in tables.values():
        other = flatten(table)
        assert list(other) == list(english)
        for key, text in english.items():
            assert set(re.findall(r"\{\w+\}", other[key])) == set(re.findall(r"\{\w+\}", text)), key


async def test_file_is_served(
    hass: HomeAssistant,
    sony: FakeSony,
    entry: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    """The browser gets the file, with a hash in its address, and nothing else of the folder."""
    assert await async_setup_component(hass, "http", {})
    hass.config.components.add("frontend")
    hass.data["frontend_extra_module_url"] = urls = set()
    await setup(hass, entry)
    client = await hass_client_no_auth()
    assert (await client.get(f"{STRATEGY_URL}/{STRATEGY_FILE}")).status == 200
    assert (await client.get(f"{STRATEGY_URL}/../manifest.json")).status == 404
    assert any(re.search(r"\.js\?v=[\d.]+-[0-9a-f]{10}$", str(url)) for url in urls)
