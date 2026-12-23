"""Setting up an entry, its entities, and what happens when sources fail."""

from __future__ import annotations

from datetime import timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.playstation_plus.api import (
    FEED_MONTHLY,
    STORE_CLASSICS,
    STORE_GAMES,
    PlaystationPlusError,
    PlaystationPlusNotFoundError,
    PlaystationPlusQueryError,
)
from custom_components.playstation_plus.const import CONF_TIER, DOMAIN

from .common import FakeSony, entity_id, make_entry, refresh, setup, state_of, titles


async def test_setup_and_unload(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """The sensors of the captured day."""
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    monthly = state_of(hass, entry, "monthly_games")
    assert monthly.state == "3"
    game = monthly.attributes["games"][0]
    assert game["until"] == "2027-01-04"
    assert game["days_left"] == 12
    assert game["until_estimated"] is False
    assert game["plan"] == "essential"
    assert game["genres"] == ["Horror", "Action"]
    assert game["image"].endswith("?w=300")
    deadline = state_of(hass, entry, "claim_deadline")
    assert deadline.state == "2027-01-04"
    assert deadline.attributes["days_left"] == 12
    assert len(deadline.attributes["titles"]) == 3
    new = state_of(hass, entry, "new_games")
    assert new.state == "13"
    assert new.attributes["window_weeks"] == 5
    assert state_of(hass, entry, "coming_soon").state == "0"
    assert state_of(hass, entry, "next_arrival").state == "unknown"
    assert state_of(hass, entry, "removed_games").state == "0"
    size = state_of(hass, entry, "catalog_size")
    assert int(size.state) == size.attributes["game_catalog"] + size.attributes["classics"]
    assert state_of(hass, entry, "deadline_days", "number").state == "3"

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_details_come_in_the_background(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """Rating and publisher of the games shown, read once a week."""
    await setup(hass, entry)
    game = state_of(hass, entry, "new_games").attributes["games"][0]
    assert game["rating"] == 4.76
    assert game["publisher"]
    asked = [call for call in sony.calls if call[0] == "product"]
    assert 13 <= len(asked) < 40, "only the games shown and those without a genre"
    sony.calls.clear()
    await refresh(hass, entry)
    assert not [call for call in sony.calls if call[0] == "product"]


@pytest.mark.parametrize(
    ("tier", "missing", "asked"),
    [
        ("essential", {"new_games", "removed_games", "catalog_size"}, set()),
        ("extra", set(), {STORE_GAMES}),
        ("premium", set(), {STORE_GAMES, STORE_CLASSICS}),
    ],
)
async def test_plan_decides(
    hass: HomeAssistant, sony: FakeSony, tier: str, missing: set[str], asked: set[str]
) -> None:
    """A plan has its lists and sensors, and nothing else is asked for."""
    entry = await setup(hass, make_entry(**{CONF_TIER: tier}))
    keys = {
        e.unique_id.removeprefix(f"{entry.entry_id}_")
        for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
        if e.domain == "sensor"
    }
    every = {"new_games", "removed_games", "catalog_size"}
    assert every - keys == missing
    assert {"monthly_games", "claim_deadline", "coming_soon", "next_arrival"} <= keys
    assert {name for kind, name in sony.calls if kind == "catalog"} == asked


async def test_smaller_plan_removes_sensors(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """After a change of the plan no dead sensors stay, and nothing is announced."""
    await setup(hass, entry)
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_TIER: "essential"})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entity_id(hass, entry, "sensor", "catalog_size") is None
    assert state_of(hass, entry, "monthly_games").state == "3"
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_TIER: "premium"})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert int(state_of(hass, entry, "catalog_size").state) > 0
    assert state_of(hass, entry, "news", "event").state == "unknown"


async def test_nothing_known_retries(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """When everything fails at the first start, Home Assistant tries again later."""
    sony.fail()
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert "down" in entry.reason


async def test_changed_query_is_named(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """A query the store no longer knows needs an update, and the reason says so."""
    sony.fail(PlaystationPlusQueryError("PersistedQueryNotFound"))
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert entry.error_reason_translation_key == "query_changed"


async def test_failed_update_keeps_the_last_state(
    hass: HomeAssistant,
    sony: FakeSony,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """All sources fail: the entities keep their games, and the log says it once."""
    await setup(hass, entry)
    sony.fail()
    for _ in range(2):
        freezer.tick(timedelta(hours=6))
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=True)
    assert state_of(hass, entry, "new_games").state == "13"
    assert state_of(hass, entry, "monthly_games").state != STATE_UNAVAILABLE
    warnings = [
        r for r in caplog.records if r.levelname == "WARNING" and "could not be read" in r.message
    ]
    assert len([r for r in warnings if r.message.startswith("blog ")]) == 1


async def test_restart_without_sony(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """The stored games are there after a restart, also when Sony cannot be reached."""
    await setup(hass, entry)
    sony.fail()
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.state is ConfigEntryState.LOADED
    assert state_of(hass, entry, "new_games").state == "13"


async def test_one_list_fails(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """The others work; the missing one is learned without news when it is back."""
    sony.catalogs[STORE_CLASSICS], classics = (
        PlaystationPlusError("down"),
        sony.catalogs[STORE_CLASSICS],
    )
    await setup(hass, entry)
    assert "classics" not in state_of(hass, entry, "catalog_size").attributes
    sony.catalogs[STORE_CLASSICS] = classics
    await refresh(hass, entry)
    assert state_of(hass, entry, "catalog_size").attributes["classics"] > 0
    assert state_of(hass, entry, "news", "event").state == "unknown"


async def test_country_without_feed(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """The monthly games come from the English feed, or from the blog."""
    german = sony.feeds["de-DE", FEED_MONTHLY]
    sony.feeds["de-DE", FEED_MONTHLY] = PlaystationPlusNotFoundError("404")
    sony.feeds["en-US", FEED_MONTHLY] = german
    await setup(hass, entry)
    assert state_of(hass, entry, "monthly_games").state == "3"
    assert "monthly" not in entry.runtime_data.errors


async def test_monthly_games_from_the_blog(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """Without any feed the post of the month names the games."""
    sony.feeds = {}
    await setup(hass, entry)
    monthly = state_of(hass, entry, "monthly_games")
    assert "Amnesia: The Bunker" in titles(monthly)
    assert monthly.attributes["games"][0]["until"] == "2027-01-04"


async def test_new_day(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """At midnight the days left count down, without asking Sony."""
    await setup(hass, entry)
    sony.calls.clear()
    freezer.move_to("2026-12-24 08:00:25+00:00")  # midnight in the tests' time zone
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert state_of(hass, entry, "claim_deadline").attributes["days_left"] == 11


async def test_remove_entry_deletes_the_store(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, hass_storage: dict
) -> None:
    """Nothing stays behind."""
    await setup(hass, entry)
    await entry.runtime_data.async_save()
    key = f"{DOMAIN}.{entry.entry_id}"
    assert key in hass_storage
    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert key not in hass_storage
