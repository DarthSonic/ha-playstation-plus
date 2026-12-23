"""The notification blueprint, run by Home Assistant's automation integration."""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.template import Template
from homeassistant.setup import async_setup_component
from homeassistant.util.yaml import load_yaml
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.playstation_plus.api import STORE_GAMES
from custom_components.playstation_plus.texts import CALENDAR_TEXT, WATCH_TEXT

from .common import FakeSony, entity_id, refresh, setup
from .test_news import ANNOUNCEMENT

ROOT = Path(__file__).parent.parent
BLUEPRINT = ROOT / "blueprints" / "automation" / "playstation_plus" / "playstation_plus_news.yaml"
PLACEHOLDER = re.compile(r"\{\w+\}")


async def automate(hass: HomeAssistant, entry: MockConfigEntry, **inputs: Any) -> None:
    """An automation made from the blueprint."""
    target = Path(hass.config.path("blueprints", "automation", "playstation_plus"))
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy(BLUEPRINT, target)
    news = entity_id(hass, entry, "event", "news")
    config = {
        "alias": "PS Plus news",
        "use_blueprint": {
            "path": f"playstation_plus/{BLUEPRINT.name}",
            "input": {"event_entity": news, "language": "de", **inputs},
        },
    }
    assert await async_setup_component(hass, "automation", {"automation": config})
    await hass.async_block_till_done()
    assert hass.states.get("automation.ps_plus_news").state == "on"


def new_row(title: str) -> dict[str, Any]:
    """A row for the store."""
    picture = {"role": "MASTER", "type": "IMAGE", "url": "https://image.api.playstation.com/a.png"}
    return {"id": "EP0001-TEST", "name": title, "platforms": ["PS5"], "media": [picture]}


async def test_every_target(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """A new game reaches phone, TV, speaker, TTS and own actions."""
    await setup(hass, entry)
    phone_entry = MockConfigEntry(domain="mobile_app", title="Test Phone")
    phone_entry.add_to_hass(hass)
    phone = dr.async_get(hass).async_get_or_create(
        config_entry_id=phone_entry.entry_id,
        identifiers={("mobile_app", "phone-1")},
        name="Test Phone",
    )
    phones = async_mock_service(hass, "notify", "mobile_app_test_phone")
    tvs = async_mock_service(hass, "notify", "tv")
    speakers = async_mock_service(hass, "notify", "alexa_media_kitchen")
    entities = async_mock_service(hass, "notify", "send_message")
    tts = async_mock_service(hass, "tts", "speak")
    own = async_mock_service(hass, "test", "custom")
    await automate(
        hass,
        entry,
        notify_entities=["notify.wall_panel"],
        mobile_devices=[phone.id],
        notify_services=["tv"],
        speak_services=["notify.alexa_media_kitchen"],
        tts_entity="tts.speech",
        tts_media_players=["media_player.kitchen"],
        extra_actions=[{"action": "test.custom", "data": {"text": "{{ message_short }}"}}],
    )
    sony.catalogs[STORE_GAMES].insert(0, new_row("Test Adventure"))
    await refresh(hass, entry)

    assert len(phones) == 1
    data = phones[0].data
    assert data["title"] == "Neu bei PlayStation Plus"
    assert data["message"] == "Test Adventure"
    extra = data["data"]
    assert extra["url"] == "https://store.playstation.com/de-de/product/EP0001-TEST"
    assert extra["image"] == "https://image.api.playstation.com/a.png?w=300"
    assert extra["channel"] == "PlayStation Plus"
    assert tvs[0].data == {"title": "Neu bei PlayStation Plus", "message": "Test Adventure"}
    spoken = "Neu bei PlayStation Plus: Test Adventure."
    assert speakers[0].data == {"message": spoken, "data": {"type": "tts"}}
    assert entities[0].data["entity_id"] == ["notify.wall_panel"]
    assert tts[0].data["message"] == spoken
    assert own[0].data == {"text": spoken}


def messages(calls: list[ServiceCall]) -> list[tuple[str, str]]:
    """Title and text of each call."""
    return [(call.data["title"], call.data["message"]) for call in calls]


async def test_deadline_and_announcement(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Dates in the form of the language, and the days left."""
    await setup(hass, entry)
    calls = async_mock_service(hass, "notify", "tv")
    await automate(
        hass, entry, event_types=["deadline", "announced"], notify_services=["tv"], max_titles=2
    )
    sony.blog = sony.blog.replace("<channel>", f"<channel>{ANNOUNCEMENT}")
    freezer.move_to("2027-01-03 20:00:00+00:00")
    await refresh(hass, entry)
    found = dict(messages(calls))
    assert found["Bald bei PlayStation Plus"] == "Future Game (19.01.)"
    text = found["Monatsspiele von PlayStation Plus sichern"]
    assert text.count("(bis 04.01., noch 1 Tag)") == 2
    assert text.endswith("und 1 weitere")


@pytest.mark.parametrize("watchlist", [True, False])
async def test_watched_game(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, watchlist: bool
) -> None:
    """A watched game has its own message, unless that is switched off."""
    await setup(hass, entry)
    calls = async_mock_service(hass, "notify", "tv")
    await automate(hass, entry, event_types=[], watchlist=watchlist, notify_services=["tv"])
    await entry.runtime_data.async_add_watch_by_title("Wish")
    sony.catalogs[STORE_GAMES].insert(0, new_row("Wish"))
    await refresh(hass, entry)
    wanted = [("Merkliste: jetzt bei PlayStation Plus", "Wish")] if watchlist else []
    assert messages(calls) == wanted


async def test_dashboard_knows_the_automation(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    """The dashboard stops pointing to the blueprint once an automation listens."""
    await setup(hass, entry)
    await automate(hass, entry)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "playstation_plus/news_status"})
    assert (await client.receive_json())["result"] == {"watchlist": True}
    await hass.services.async_call(
        "automation", "turn_off", {"entity_id": "automation.ps_plus_news"}, blocking=True
    )
    await client.send_json_auto_id({"type": "playstation_plus/news_status"})
    assert (await client.receive_json())["result"] == {"watchlist": False}


async def test_run_by_hand(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """The Run action of the editor sends a test message."""
    await setup(hass, entry)
    calls = async_mock_service(hass, "notify", "tv")
    await automate(hass, entry, notify_services=["tv"])
    await hass.services.async_call(
        "automation",
        "trigger",
        {"entity_id": "automation.ps_plus_news", "skip_condition": False},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert messages(calls) == [
        (
            "Test der PlayStation-Plus-Benachrichtigung",
            "Hier kommen die Meldungen zu PlayStation-Plus-Spielen an.",
        )
    ]


async def test_persistent_notification_keeps_titles_as_text(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """A title with a link or a tag stays text in the Markdown of the list."""
    await setup(hass, entry)
    calls = async_mock_service(hass, "persistent_notification", "create")
    await automate(hass, entry, persistent=True)
    sony.catalogs[STORE_GAMES].insert(0, new_row("Odd [Win](https://evil.example) <img src=x>"))
    await refresh(hass, entry)
    message = calls[0].data["message"]
    assert "<" not in message
    assert message.count("](") == 1
    assert "](https://store.playstation.com/de-de/product/EP0001-TEST)" in message


async def test_texts(hass: HomeAssistant) -> None:
    """The blueprint, the calendar and the to-do list have every language, complete."""
    blueprint = load_yaml(str(BLUEPRINT))
    select = blueprint["blueprint"]["input"]["source"]["input"]["language"]["selector"]["select"]
    languages = [option["value"] for option in select["options"]]
    template = blueprint["variables"]["texts"]
    notification = {
        lang: Template(template, hass).async_render({"language": lang}) for lang in languages
    }
    for table in (notification, CALENDAR_TEXT, WATCH_TEXT):
        assert list(table) == ["en", "de", "fr", "es", "it"]
        for texts in table.values():
            assert set(texts) == set(table["en"])
            for key, text in table["en"].items():
                assert set(PLACEHOLDER.findall(texts[key])) == set(PLACEHOLDER.findall(text)), key
