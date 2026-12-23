"""The config flow and the options flow."""

from __future__ import annotations

from typing import Any

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import (
    STORE_GAMES,
    PlaystationPlusError,
    PlaystationPlusQueryError,
)
from custom_components.playstation_plus.config_flow import clean_region, default_region
from custom_components.playstation_plus.const import (
    CONF_DASHBOARD,
    CONF_REGION,
    CONF_SCAN_INTERVAL,
    CONF_TIER,
    CONF_WINDOW_WEEKS,
    DOMAIN,
)

from .common import FakeSony, setup

ANSWERS = {CONF_REGION: "de-DE", CONF_TIER: "extra"}


async def start(hass: HomeAssistant) -> dict[str, Any]:
    """Open the config flow."""
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})


async def answer(hass: HomeAssistant, result: dict[str, Any], **changes: Any) -> dict[str, Any]:
    """Fill in the form."""
    done = await hass.config_entries.flow.async_configure(result["flow_id"], {**ANSWERS, **changes})
    await hass.async_block_till_done(wait_background_tasks=True)
    return done


async def test_user_creates_entry(hass: HomeAssistant, sony: FakeSony) -> None:
    """The store has a catalog: an entry with the plan and the default options."""
    result = await start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await answer(hass, result, **{CONF_REGION: "DE_de"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "PlayStation Plus"
    assert result["data"] == {CONF_REGION: "de-DE"}
    assert result["options"] == {
        CONF_TIER: "extra",
        CONF_WINDOW_WEEKS: 5,
        CONF_SCAN_INTERVAL: 6,
        CONF_DASHBOARD: True,
    }


@pytest.mark.parametrize(
    ("catalog", "region", "errors"),
    [
        (PlaystationPlusError("down"), "de-DE", {"base": "cannot_connect"}),
        (PlaystationPlusQueryError("gone"), "de-DE", {"base": "query_changed"}),
        ([], "cs-CZ", {CONF_REGION: "no_catalog"}),
        ([], "Germany", {CONF_REGION: "invalid_region"}),
    ],
)
async def test_errors_then_success(
    hass: HomeAssistant, sony: FakeSony, catalog: Any, region: str, errors: dict[str, str]
) -> None:
    """The form says what is wrong; the next try succeeds."""
    good = sony.catalogs[STORE_GAMES]
    sony.catalogs[STORE_GAMES] = catalog
    result = await answer(hass, await start(hass), **{CONF_REGION: region})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == errors
    sony.catalogs[STORE_GAMES] = good
    result = await answer(hass, result)
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_single_entry(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """A second entry is refused (single_config_entry in the manifest)."""
    entry.add_to_hass(hass)
    result = await start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options_change_and_reload(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """The options are saved, and the entry reloads with them."""
    await setup(hass, entry)
    before = entry.runtime_data
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    options = {
        CONF_TIER: "essential",
        CONF_WINDOW_WEEKS: 8,
        CONF_SCAN_INTERVAL: 12,
        CONF_DASHBOARD: False,
    }
    result = await hass.config_entries.options.async_configure(result["flow_id"], options)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == options
    assert entry.runtime_data is not before
    assert entry.runtime_data.update_interval.total_seconds() == 12 * 3600
    assert entry.runtime_data.catalogs == ["monthly"]


@pytest.mark.parametrize(
    ("typed", "region"),
    [
        ("de-de", "de-DE"),
        (" EN_gb ", "en-GB"),
        ("zh-hant-tw", "zh-Hant-TW"),
        ("de", None),
        ("de-DE/../x", None),
        ("", None),
    ],
)
def test_clean_region(typed: str, region: str | None) -> None:
    """Typed regions in Sony's form; anything else never reaches a header."""
    assert clean_region(typed) == region


@pytest.mark.parametrize(
    ("country", "language", "region"),
    [
        ("DE", "de", "de-DE"),
        ("CH", "fr", "fr-CH"),
        ("CH", "en", "de-CH"),
        ("GB", "en-GB", "en-GB"),
        ("CZ", "cs", "en-US"),
        (None, None, "en-US"),
    ],
)
def test_default_region(country: str | None, language: str | None, region: str) -> None:
    """The form suggests the store of Home Assistant's country."""
    assert default_region(country, language) == region
