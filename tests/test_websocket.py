"""The commands of the dashboard: search, details and the watchlist."""

from __future__ import annotations

from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.playstation_plus.api import PlaystationPlusError
from custom_components.playstation_plus.const import DOMAIN
from custom_components.playstation_plus.search import catalog_search

from .common import FakeSony, entity_id, load, setup, state_of


async def ask(client: Any, command: str, **data: Any) -> dict[str, Any]:
    """Send a command; returns the whole answer."""
    await client.send_json_auto_id({"type": f"{DOMAIN}/{command}", **data})
    return await client.receive_json()


async def test_search(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """Text, filters that count, sorting and pages."""
    await setup(hass, entry)
    coordinator = entry.runtime_data
    everything = catalog_search(coordinator, limit=50)
    assert everything["total"] == len(coordinator.entries())
    assert everything["games"][0]["date"] == "2026-12-22"
    assert dict(everything["facets"]["catalog"])["monthly"] == 3

    found = catalog_search(coordinator, "poppy chapter")
    assert {g["title"] for g in found["games"]} == {
        "Poppy Playtime: Kapitel 1",
        "Poppy Playtime: Kapitel 2",
    }, "the English title finds the German game"

    ps4 = catalog_search(coordinator, filters={"platform": ["PS4"]}, limit=50)
    assert ps4["total"] == dict(everything["facets"]["platform"])["PS4"]
    assert all("PS4" in g["platforms"] for g in ps4["games"])
    # The other values of a filter count as if it was not set.
    assert ps4["facets"]["platform"] == everything["facets"]["platform"]
    both = catalog_search(coordinator, filters={"platform": ["PS4"], "genre": ["Horror"]})
    assert 0 < both["total"] < ps4["total"]

    titles = [g["title"] for g in catalog_search(coordinator, sort="title", limit=50)["games"]]
    assert titles == sorted(
        titles, key=lambda t: "".join(c for c in t.casefold() if c.isalnum() or c == " ")
    )
    page = catalog_search(coordinator, sort="title", offset=5, limit=5)
    assert [g["title"] for g in page["games"]] == titles[5:10]

    await coordinator.async_set_watch("astrobot", True)
    watched = catalog_search(coordinator, filters={"flags": ["watched"]})
    assert [g["title"] for g in watched["games"]] == ["ASTRO BOT"]


async def test_commands(
    hass: HomeAssistant,
    sony: FakeSony,
    entry: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
) -> None:
    """What the dashboard asks for."""
    await setup(hass, entry)
    client = await hass_ws_client(hass)
    answer = await ask(client, "search", query="astro", filters={"platform": ["PS5"]})
    assert answer["result"]["total"] == 1

    details = (await ask(client, "game_details", game_id="astrobot"))["result"]
    assert details["description"] == "Erste Zeile.\n\nZweite & dritte Zeile."
    assert details["complete"] is True
    assert details["rating_count"] == 82969

    assert (await ask(client, "set_watch", game_id="astrobot", enabled=True))["result"] == {
        "game_id": "astrobot",
        "watched": True,
    }
    assert state_of(hass, entry, "watchlist").state == "1"
    assert (await ask(client, "set_watch", game_id="astrobot", enabled=False))["success"]
    assert state_of(hass, entry, "watchlist").state == "0"
    assert (await ask(client, "news_status"))["result"] == {"watchlist": False}


@pytest.mark.parametrize(
    ("command", "data", "code"),
    [
        ("game_details", {"game_id": "nothing"}, "not_found"),
        ("set_watch", {"game_id": "nothing", "enabled": True}, "unknown_game"),
        ("set_watch", {"game_id": "x" * 201, "enabled": True}, "invalid_format"),
        ("search", {"query": "x" * 101}, "invalid_format"),
        ("search", {"filters": {"other": ["x"]}}, "invalid_format"),
        ("search", {"limit": 5000}, "invalid_format"),
    ],
)
async def test_refused(
    hass: HomeAssistant,
    sony: FakeSony,
    entry: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
    command: str,
    data: dict[str, Any],
    code: str,
) -> None:
    """Unknown games and values out of range."""
    await setup(hass, entry)
    client = await hass_ws_client(hass)
    answer = await ask(client, command, **data)
    assert answer["error"]["code"] == code


async def test_read_only_user(
    hass: HomeAssistant,
    sony: FakeSony,
    entry: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
    hass_read_only_access_token: str,
) -> None:
    """Who may only read cannot change the watchlist, as with the to-do list."""
    await setup(hass, entry)
    client = await hass_ws_client(hass, hass_read_only_access_token)
    assert (await ask(client, "search"))["success"]
    answer = await ask(client, "set_watch", game_id="astrobot", enabled=True)
    assert answer["error"]["code"] == "unauthorized"
    assert state_of(hass, entry, "watchlist").state == "0"


async def test_details_without_the_store(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """The known facts are shown when the product page fails; the next try reads it."""
    await setup(hass, entry)
    sony.product = PlaystationPlusError("down")
    details = await entry.runtime_data.async_game_details("astrobot")
    assert details["complete"] is False
    assert details["title"] == "ASTRO BOT"
    sony.product = load("product")
    assert (await entry.runtime_data.async_game_details("astrobot"))["complete"] is True


async def test_listening_automation(
    hass: HomeAssistant,
    sony: FakeSony,
    entry: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
) -> None:
    """An automation on the news entity counts, one for other news does not."""
    await setup(hass, entry)
    client = await hass_ws_client(hass)
    news = entity_id(hass, entry, "event", "news")

    def automation(event_type: str) -> dict[str, Any]:
        return {
            "alias": event_type,
            "triggers": {
                "trigger": "state",
                "entity_id": news,
                "attribute": "event_type",
                "to": event_type,
            },
            "actions": [],
        }

    await async_setup_component(hass, "automation", {"automation": [automation("added")]})
    await hass.async_block_till_done()
    assert (await ask(client, "news_status"))["result"]["watchlist"] is False


async def test_not_loaded(
    hass: HomeAssistant,
    sony: FakeSony,
    entry: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
) -> None:
    """Without a loaded entry the commands answer with an error."""
    await setup(hass, entry)
    client = await hass_ws_client(hass)
    await hass.config_entries.async_unload(entry.entry_id)
    assert (await ask(client, "search"))["error"]["code"] == "not_found"
