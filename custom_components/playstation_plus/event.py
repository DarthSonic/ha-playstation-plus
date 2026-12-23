"""The news: an event entity that fires when the games change."""

from __future__ import annotations

from typing import Any

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import EVENT_TYPES, NEWS_KEY
from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator
from .entity import PlaystationPlusEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlaystationPlusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the news."""
    async_add_entities([PlaystationPlusNews(entry.runtime_data)])


class PlaystationPlusNews(PlaystationPlusEntity, EventEntity):
    """Fires once per kind of news in an update, with the games it is about."""

    _attr_event_types = EVENT_TYPES
    _unrecorded_attributes = frozenset({"games"})

    def __init__(self, coordinator: PlaystationPlusCoordinator) -> None:
        """Set up the event entity."""
        super().__init__(coordinator, NEWS_KEY)

    async def async_added_to_hass(self) -> None:
        """Listen for news; those of the first update waited for this."""
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.async_add_event_listener(self._handle_news))

    @callback
    def _handle_news(
        self, event_type: str, games: list[dict[str, Any]], extra: dict[str, Any]
    ) -> None:
        self._trigger_event(
            event_type,
            {
                "count": len(games),
                "titles": [game["title"] for game in games],
                "games": games,
                **extra,
            },
        )
        self.async_write_ha_state()
