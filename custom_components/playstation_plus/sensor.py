"""Sensors of the PlayStation Plus integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator
from .entity import PlaystationPlusEntity

# Only the first ones are kept for the dashboard, so the state stays small.
MAX_ITEMS = 25
# Long lists stay out of the recorder database: it keeps no attributes over 16 KB anyway
# and would grow with every update.
UNRECORDED = frozenset({"items"})


@dataclass(frozen=True, kw_only=True)
class PlaystationPlusSensorDescription(SensorEntityDescription):
    """A sensor, with how to read its value and attributes from the coordinator's data."""

    value_fn: Callable[[dict[str, Any]], StateType]
    attributes_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None


# The example of the template: a count, with the items as an attribute for dashboard cards.
SENSORS: tuple[PlaystationPlusSensorDescription, ...] = (
    PlaystationPlusSensorDescription(
        key="count",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.get("count"),
        attributes_fn=lambda data: {"items": list(data.get("items") or [])[:MAX_ITEMS]},
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlaystationPlusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(PlaystationPlusSensor(coordinator, description) for description in SENSORS)


class PlaystationPlusSensor(PlaystationPlusEntity, SensorEntity):
    """A value of the service."""

    entity_description: PlaystationPlusSensorDescription
    _unrecorded_attributes = UNRECORDED

    def __init__(
        self, coordinator: PlaystationPlusCoordinator, description: PlaystationPlusSensorDescription
    ) -> None:
        """Set up the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        """The value from the last update."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Details for dashboard cards and templates."""
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)
