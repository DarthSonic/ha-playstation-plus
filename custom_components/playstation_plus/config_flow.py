"""Config and options flow of the PlayStation Plus integration."""

from __future__ import annotations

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
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)

from .api import PlaystationPlusClient, PlaystationPlusError
from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)


class PlaystationPlusConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up PlayStation Plus."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Check that the service answers; one entry is enough (single_config_entry)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            client = PlaystationPlusClient(async_get_clientsession(self.hass))
            try:
                await client.async_get_status()
            except PlaystationPlusError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title="PlayStation Plus",
                    data={},
                    options={CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL},
                )
        return self.async_show_form(step_id="user", errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> PlaystationPlusOptionsFlow:
        """Options of an entry."""
        return PlaystationPlusOptionsFlow()


class PlaystationPlusOptionsFlow(OptionsFlowWithReload):
    """The update interval; the entry reloads after a change."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show and save the options."""
        if user_input is not None:
            return self.async_create_entry(
                data={CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL])}
            )
        current = self.config_entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        schema = probatio.Schema(
            {
                probatio.Required(CONF_SCAN_INTERVAL, default=current): NumberSelector(
                    NumberSelectorConfig(
                        min=MIN_SCAN_INTERVAL,
                        max=MAX_SCAN_INTERVAL,
                        step=1,
                        mode=NumberSelectorMode.BOX,
                        unit_of_measurement="min",
                    )
                )
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
