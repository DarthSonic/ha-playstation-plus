"""The news entity, the calendar and the reminder to claim the monthly games."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import FEED_MONTHLY, STORE_GAMES

from .common import FakeSony, entity_id, refresh, setup, state_of

ANNOUNCEMENT = """
<item><title>PlayStation Plus Game Catalog for January: Future Game and more</title>
<link>https://blog.playstation.com/2026/12/23/january/</link>
<pubDate>Wed, 23 Dec 2026 11:00:00 +0000</pubDate>
<content:encoded><![CDATA[<p>The full lineup will be available January 19.</p>
<img src="https://blog.playstation.com/tachyon/future.jpg" /><h2>Future Game | PS5</h2>
]]></content:encoded></item>
"""


def collect(hass: HomeAssistant, entry: MockConfigEntry) -> list[dict[str, Any]]:
    """The attributes of every event the news entity fires from now on."""
    news = entity_id(hass, entry, "event", "news")
    fired: list[dict[str, Any]] = []

    @callback
    def changed(event: Event) -> None:
        if event.data["entity_id"] == news and event.data["new_state"]:
            fired.append(dict(event.data["new_state"].attributes))

    hass.bus.async_listen("state_changed", changed)
    return fired


async def test_first_run_is_silent(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """The games of the first day are no news, nor is the same list again."""
    await setup(hass, entry)
    await refresh(hass, entry)
    assert state_of(hass, entry, "news", "event").state == "unknown"


async def test_added_and_removed(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """A game that leaves is reported once, after two updates; its return as added."""
    await setup(hass, entry)
    fired = collect(hass, entry)
    astro = sony.remove(STORE_GAMES, "ASTRO BOT")
    await refresh(hass, entry)
    assert fired == []
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert [(e["event_type"], e["titles"], e["count"]) for e in fired] == [
        ("removed", ["ASTRO BOT"], 1)
    ]
    assert fired[0]["games"][0]["catalog"] == "game_catalog"
    assert state_of(hass, entry, "removed_games").state == "1"
    sony.catalogs[STORE_GAMES][:0] = astro
    await refresh(hass, entry)
    assert (fired[-1]["event_type"], fired[-1]["titles"]) == ("added", ["ASTRO BOT"])
    assert state_of(hass, entry, "removed_games").state == "0"


async def test_announced(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """A new post announces its games once; sensor and calendar have them."""
    await setup(hass, entry)
    fired = collect(hass, entry)
    sony.blog = sony.blog.replace("<channel>", f"<channel>{ANNOUNCEMENT}")
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert [(e["event_type"], e["titles"]) for e in fired] == [("announced", ["Future Game"])]
    assert fired[0]["games"][0]["date"] == "2027-01-19"
    arrival = state_of(hass, entry, "next_arrival")
    assert arrival.state == "2027-01-19"
    assert arrival.attributes["titles"] == ["Future Game"]


async def test_new_monthly_games(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """New games in the feed, also when the old ones are still there."""
    await setup(hass, entry)
    fired = collect(hass, entry)
    extra = {"name": "January Game", "productId": "EP0001-JANUARY", "device": ["PS5"]}
    sony.feeds["de-DE", FEED_MONTHLY].append(extra)
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert [(e["event_type"], e["titles"]) for e in fired] == [("monthly", ["January Game"])]


async def test_deadline_reminder(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Three days before the last day, once; the number moves it."""
    await setup(hass, entry)
    fired = collect(hass, entry)
    freezer.move_to("2026-12-31 20:00:00+00:00")
    await refresh(hass, entry)
    assert fired == []
    freezer.move_to("2027-01-01 20:00:00+00:00")
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert [e["event_type"] for e in fired] == ["deadline"]
    assert fired[0]["count"] == 3
    assert fired[0]["games"][0]["days_left"] == 3


async def test_deadline_days(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """A longer lead time makes the reminder due at once; the value is kept."""
    await setup(hass, entry)
    fired = collect(hass, entry)
    number = entity_id(hass, entry, "number", "deadline_days")
    await hass.services.async_call(
        "number", "set_value", {"entity_id": number, "value": 14}, blocking=True
    )
    assert [e["event_type"] for e in fired] == ["deadline"]
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert state_of(hass, entry, "deadline_days", "number").state == "14"
    assert len([e for e in fired if e.get("event_type") == "deadline" and e.get("count")]) >= 1


async def test_calendar(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """The month, its last day, and the arrivals."""
    hass.config.language = "de"
    await setup(hass, entry)
    calendar = entity_id(hass, entry, "calendar", "calendar")
    start = dt_util.now() - timedelta(days=30)
    answer = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": calendar,
            "start_date_time": start.isoformat(),
            "end_date_time": (start + timedelta(days=60)).isoformat(),
        },
        blocking=True,
        return_response=True,
    )
    events = {e["summary"]: e for e in answer[calendar]["events"]}
    last = next(e for name, e in events.items() if name.startswith("Letzter Tag zum Sichern: "))
    assert (last["start"], last["end"]) == ("2027-01-04", "2027-01-05")
    assert "Amnesia: The Bunker" in last["description"]
    astro = events["Neu bei PlayStation Plus: ASTRO BOT"]
    assert astro["start"] == "2026-12-15"
    assert "Plattformen: PS5" in astro["description"]
    assert any(name.startswith("Monatsspiele von PlayStation Plus: ") for name in events)
    assert hass.states.get(calendar).attributes["message"].startswith("Letzter Tag")
