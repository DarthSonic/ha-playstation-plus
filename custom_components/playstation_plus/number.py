"""The lead time of the reminder to claim the monthly games."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import MAX_DEADLINE_DAYS
from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator
from .entity import PlaystationPlusEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlaystationPlusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the lead time."""
    async_add_entities([DeadlineDays(entry.runtime_data)])


class DeadlineDays(PlaystationPlusEntity, NumberEntity):
    """How many days before the last day to claim the reminder comes; 0 sends none."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 0
    _attr_native_max_value = MAX_DEADLINE_DAYS
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTime.DAYS
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: PlaystationPlusCoordinator) -> None:
        """Set up the lead time."""
        super().__init__(coordinator, "deadline_days")

    @property
    def available(self) -> bool:
        """A setting, also while Sony cannot be reached."""
        return True

    @property
    def native_value(self) -> int:
        """The days before the deadline."""
        return self.coordinator.deadline_days

    async def async_set_native_value(self, value: float) -> None:
        """Change the lead time."""
        await self.coordinator.async_set_deadline_days(round(value))
