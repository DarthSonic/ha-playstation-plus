"""Diagnostics: what users attach to issues."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import PlaystationPlusError
from custom_components.playstation_plus.diagnostics import async_get_config_entry_diagnostics

from .common import STATUS, setup


async def test_diagnostics(hass: HomeAssistant, status: AsyncMock, entry: MockConfigEntry) -> None:
    """The last answer of the service."""
    await setup(hass, entry)
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["setup"] == {"state": "loaded", "reason": None}
    assert diagnostics["data"] == STATUS
    assert diagnostics["last_update_success"] is True


async def test_diagnostics_without_setup(
    hass: HomeAssistant, status: AsyncMock, entry: MockConfigEntry
) -> None:
    """A failed setup still gives the file, with the reason: runtime_data is missing then."""
    status.side_effect = PlaystationPlusError("unreachable")
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["setup"]["state"] == "setup_retry"
    assert "unreachable" in diagnostics["setup"]["reason"]
    assert "data" not in diagnostics
    json.dumps(diagnostics)
