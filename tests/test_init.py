"""Setting up and unloading an entry, the sensor, and what happens when the service fails."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import AsyncMock

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.playstation_plus.api import PlaystationPlusError
from custom_components.playstation_plus.const import DEFAULT_SCAN_INTERVAL, DOMAIN

from .common import STATUS, setup


def sensor_id(hass: HomeAssistant, entry: MockConfigEntry, key: str) -> str:
    """The entity id of a sensor, found by its unique id."""
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
    assert entity_id is not None
    return entity_id


async def test_setup_and_unload(
    hass: HomeAssistant, status: AsyncMock, entry: MockConfigEntry
) -> None:
    """The entry loads, the sensor shows the value, and the entry unloads."""
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED

    state = hass.states.get(sensor_id(hass, entry, "count"))
    assert state is not None
    assert state.state == str(STATUS["count"])
    assert state.attributes["items"] == STATUS["items"]

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_unreachable_at_start_retries(
    hass: HomeAssistant, status: AsyncMock, entry: MockConfigEntry
) -> None:
    """When the service fails at the start, Home Assistant tries again later."""
    status.side_effect = PlaystationPlusError("down")
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_failed_update_keeps_entry(
    hass: HomeAssistant,
    status: AsyncMock,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """A failed update makes the sensor unavailable; the next good one brings it back."""
    await setup(hass, entry)
    entity_id = sensor_id(hass, entry, "count")

    status.side_effect = PlaystationPlusError("down")
    freezer.tick(timedelta(minutes=DEFAULT_SCAN_INTERVAL))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == STATE_UNAVAILABLE

    status.side_effect = None
    freezer.tick(timedelta(minutes=DEFAULT_SCAN_INTERVAL))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == str(STATUS["count"])
