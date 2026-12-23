"""Diagnostics: what users attach to issues."""

from __future__ import annotations

import json

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import STORE_CLASSICS, PlaystationPlusError
from custom_components.playstation_plus.diagnostics import async_get_config_entry_diagnostics

from .common import FakeSony, setup


async def test_diagnostics(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """The lists and how each source answered; no titles of the watchlist."""
    sony.catalogs[STORE_CLASSICS] = PlaystationPlusError("down")
    await setup(hass, entry)
    await entry.runtime_data.async_add_watch_by_title("My secret wish")
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["setup"] == {"state": "loaded", "reason": None}
    assert diagnostics["sources"]["errors"] == {"classics": "down"}
    assert diagnostics["sources"]["watchlist"] == 1
    assert len(diagnostics["sources"]["posts"]) == 19
    assert len(diagnostics["lists"]["monthly"]) == 3
    assert "secret" not in json.dumps(diagnostics)


async def test_diagnostics_without_setup(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """A failed setup still gives the file, with the reason: runtime_data is missing then."""
    sony.fail(PlaystationPlusError("unreachable"))
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["setup"]["state"] == "setup_retry"
    assert "unreachable" in diagnostics["setup"]["reason"]
    assert "lists" not in diagnostics
    json.dumps(diagnostics)
