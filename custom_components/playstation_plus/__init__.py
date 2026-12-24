"""The PlayStation Plus integration."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    CONF_DASHBOARD,
    DEFAULT_DASHBOARD,
    DOMAIN,
    STRATEGY_FILE,
    STRATEGY_URL,
    SUPPORT_FILE,
    TIER_PREMIUM,
)
from .coordinator import STORE_VERSION, PlaystationPlusConfigEntry, PlaystationPlusCoordinator
from .sensor import sensor_keys
from .websocket import async_register_websocket_commands

try:
    from .dashboard import async_show_dashboard
except ImportError:
    # It builds on inner parts of Home Assistant; without them only the sidebar entry is missing.
    async_show_dashboard = None

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.CALENDAR,
    Platform.EVENT,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.TODO,
]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard to the frontend and register its commands."""
    async_register_websocket_commands(hass)
    await _async_register_frontend(hass)
    return True


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Offer the dashboard as 'PlayStation Plus' in the new-dashboard dialog."""
    if getattr(hass, "http", None) is None or "frontend" not in hass.config.components:
        return
    integration = await async_get_integration(hass, DOMAIN)
    folder = Path(__file__).parent / "frontend"
    # Only these files are served, not their folder.
    for name in (STRATEGY_FILE, SUPPORT_FILE):
        path = folder / name
        # The content hash in the URL makes browsers and the Companion app load a changed file
        # at once, also when the version stays the same (a manual copy, a beta).
        digest = await hass.async_add_executor_job(_file_digest, path)
        url = f"{STRATEGY_URL}/{name}"
        await hass.http.async_register_static_paths(
            [StaticPathConfig(url, str(path), cache_headers=False)]
        )
        add_extra_js_url(hass, f"{url}?v={integration.version}-{digest}")


def _file_digest(path: Path) -> str:
    """A short hash of a file's content."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


async def async_setup_entry(hass: HomeAssistant, entry: PlaystationPlusConfigEntry) -> bool:
    """Set up PlayStation Plus from a config entry."""
    coordinator = PlaystationPlusCoordinator(hass, entry)
    await coordinator.async_load()
    # Raises ConfigEntryNotReady when nothing could be read and nothing is stored.
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    _async_remove_stale(hass, entry, coordinator.tier)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(coordinator.async_start())
    _async_add_dashboard(hass, entry)
    return True


def _async_add_dashboard(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Show the dashboard in the sidebar, unless it is switched off in the options."""
    if not entry.options.get(CONF_DASHBOARD, DEFAULT_DASHBOARD):
        return
    if async_show_dashboard is None:
        _LOGGER.warning("The dashboard cannot be added on its own; add it under Dashboards")
        return
    if (remove := async_show_dashboard(hass)) is not None:
        entry.async_on_unload(remove)


def _async_remove_stale(hass: HomeAssistant, entry: ConfigEntry, tier: str) -> None:
    """Remove the sensors a smaller plan has no games for; they would stay unavailable."""
    registry = er.async_get(hass)
    for key in set(sensor_keys(TIER_PREMIUM)) - set(sensor_keys(tier)):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
        if entity_id is not None:
            registry.async_remove(entity_id)


async def async_unload_entry(hass: HomeAssistant, entry: PlaystationPlusConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.async_save()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete the stored games and the watchlist of a removed entry."""
    await Store(hass, STORE_VERSION, f"{DOMAIN}.{entry.entry_id}").async_remove()
