"""Config and options flow of the PlayStation Plus integration."""

from __future__ import annotations

import re
from typing import Any

import probatio
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import (
    STORE_GAMES,
    PlaystationPlusClient,
    PlaystationPlusError,
    PlaystationPlusQueryError,
)
from .const import (
    CONF_DASHBOARD,
    CONF_REGION,
    CONF_SCAN_INTERVAL,
    CONF_TIER,
    CONF_WINDOW_WEEKS,
    DEFAULT_DASHBOARD,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIER,
    DEFAULT_WINDOW_WEEKS,
    DOMAIN,
    ENGLISH_REGION,
    MAX_SCAN_INTERVAL,
    MAX_WINDOW_WEEKS,
    MIN_SCAN_INTERVAL,
    MIN_WINDOW_WEEKS,
    REGIONS,
    TIERS,
)

_REGION_RE = re.compile(r"([a-z]{2})(-hant|-hans)?[-_]([a-z]{2})", re.IGNORECASE)


def _tier_selector() -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=list(TIERS), mode=SelectSelectorMode.LIST, translation_key="tier"
        )
    )


def clean_region(value: str) -> str | None:
    """A typed store region as Sony writes it (de-DE), or None when it cannot be one."""
    match = _REGION_RE.fullmatch(value.strip())
    if match is None:
        return None
    script = f"-{match[2][1:].capitalize()}" if match[2] else ""
    return f"{match[1].lower()}{script}-{match[3].upper()}"


def default_region(country: str | None, language: str | None) -> str:
    """The store of Home Assistant's country, in its language when the store has it."""
    code = (country or "US").upper()
    wanted = (language or "en").split("-")[0].lower()
    stores = [region for region in REGIONS if region.endswith(f"-{code}")]
    return next(
        (region for region in stores if region.split("-")[0] == wanted),
        stores[0] if stores else ENGLISH_REGION,
    )


class PlaystationPlusConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up PlayStation Plus for one store and plan."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the store and the plan; one entry is enough (single_config_entry)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            region = clean_region(user_input[CONF_REGION])
            error = "invalid_region" if region is None else await self._async_check(region)
            if error is None:
                return self.async_create_entry(
                    title="PlayStation Plus",
                    data={CONF_REGION: region},
                    options={
                        CONF_TIER: user_input[CONF_TIER],
                        CONF_WINDOW_WEEKS: DEFAULT_WINDOW_WEEKS,
                        CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL,
                        CONF_DASHBOARD: DEFAULT_DASHBOARD,
                    },
                )
            field = "base" if error in ("cannot_connect", "query_changed") else CONF_REGION
            errors[field] = error

        config = self.hass.config
        schema = probatio.Schema(
            {
                probatio.Required(
                    CONF_REGION, default=default_region(config.country, config.language)
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=list(REGIONS), custom_value=True, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
                probatio.Required(CONF_TIER, default=DEFAULT_TIER): _tier_selector(),
            }
        )
        if user_input is not None:
            schema = self.add_suggested_values_to_schema(schema, user_input)
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def _async_check(self, region: str) -> str | None:
        """Why this store cannot be used; None when it has a Game Catalog."""
        client = PlaystationPlusClient(async_get_clientsession(self.hass), region)
        try:
            games = await client.async_get_catalog(STORE_GAMES)
        except PlaystationPlusQueryError:
            return "query_changed"
        except PlaystationPlusError:
            return "cannot_connect"
        return None if games else "no_catalog"

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> PlaystationPlusOptionsFlow:
        """Options of an entry."""
        return PlaystationPlusOptionsFlow()


class PlaystationPlusOptionsFlow(OptionsFlowWithReload):
    """Plan, time window, update interval and dashboard; the entry reloads after a change."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show and save the options."""
        if user_input is not None:
            return self.async_create_entry(
                data={
                    CONF_TIER: user_input[CONF_TIER],
                    CONF_WINDOW_WEEKS: int(user_input[CONF_WINDOW_WEEKS]),
                    CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                    CONF_DASHBOARD: user_input[CONF_DASHBOARD],
                }
            )
        options = self.config_entry.options
        schema = probatio.Schema(
            {
                probatio.Required(
                    CONF_TIER, default=options.get(CONF_TIER, DEFAULT_TIER)
                ): _tier_selector(),
                probatio.Required(
                    CONF_WINDOW_WEEKS, default=options.get(CONF_WINDOW_WEEKS, DEFAULT_WINDOW_WEEKS)
                ): _slider(MIN_WINDOW_WEEKS, MAX_WINDOW_WEEKS),
                probatio.Required(
                    CONF_SCAN_INTERVAL,
                    default=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): _slider(MIN_SCAN_INTERVAL, MAX_SCAN_INTERVAL, "h"),
                probatio.Required(
                    CONF_DASHBOARD, default=options.get(CONF_DASHBOARD, DEFAULT_DASHBOARD)
                ): BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)


def _slider(low: int, high: int, unit: str | None = None) -> NumberSelector:
    config = NumberSelectorConfig(min=low, max=high, step=1, mode=NumberSelectorMode.SLIDER)
    if unit is not None:
        config["unit_of_measurement"] = unit
    return NumberSelector(config)
