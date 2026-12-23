"""Base entity of the PlayStation Plus integration."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NEWS_KEY, WATCHLIST_KEY
from .coordinator import PlaystationPlusCoordinator


def news_entity_id(hass: HomeAssistant, entry_id: str) -> str | None:
    """The entity id of the news, as the user may have renamed it."""
    return er.async_get(hass).async_get_entity_id("event", DOMAIN, f"{entry_id}_{NEWS_KEY}")


def watchlist_entity_id(hass: HomeAssistant, entry_id: str) -> str | None:
    """The entity id of the to-do list with the watched games."""
    return er.async_get(hass).async_get_entity_id("todo", DOMAIN, f"{entry_id}_{WATCHLIST_KEY}")


class PlaystationPlusEntity(CoordinatorEntity[PlaystationPlusCoordinator]):
    """An entity of the service, named by its translation key."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PlaystationPlusCoordinator, key: str) -> None:
        """Set up the entity on the device of the config entry."""
        super().__init__(coordinator)
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=coordinator.config_entry.title,
            entry_type=DeviceEntryType.SERVICE,
            manufacturer="Sony Interactive Entertainment",
            model=coordinator.region,
            configuration_url="https://www.playstation.com/ps-plus/",
        )
