"""The config flow and the options flow."""

from __future__ import annotations

from unittest.mock import AsyncMock

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import PlaystationPlusError
from custom_components.playstation_plus.const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

from .common import setup


async def start(hass: HomeAssistant) -> dict:
    """Open the config flow."""
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})


async def test_user_creates_entry(hass: HomeAssistant, status: AsyncMock) -> None:
    """The service answers: an entry with the default options."""
    result = await start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL}


async def test_user_error_then_success(hass: HomeAssistant, status: AsyncMock) -> None:
    """An unreachable service shows on the form; the next try succeeds."""
    status.side_effect = PlaystationPlusError("down")
    result = await start(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    status.side_effect = None
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_single_entry(hass: HomeAssistant, status: AsyncMock, entry: MockConfigEntry) -> None:
    """A second entry is refused (single_config_entry in the manifest)."""
    entry.add_to_hass(hass)
    result = await start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options_change_interval_and_reload(
    hass: HomeAssistant, status: AsyncMock, entry: MockConfigEntry
) -> None:
    """The new interval is saved, and the entry reloads with it."""
    await setup(hass, entry)
    calls = status.await_count
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SCAN_INTERVAL: 60}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {CONF_SCAN_INTERVAL: 60}
    assert status.await_count == calls + 1, "the reload fetches again"
    assert entry.runtime_data.update_interval.total_seconds() == 60 * 60
