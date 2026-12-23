"""Sensors of the PlayStation Plus integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import TIER_ESSENTIAL, TIER_EXTRA, TIERS, WATCHLIST_KEY
from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator
from .entity import PlaystationPlusEntity
from .library import Entry, PlusData

PARALLEL_UPDATES = 0

# Long game lists stay out of the recorder database.
UNRECORDED = frozenset({"games"})


@dataclass(frozen=True, kw_only=True)
class PlaystationPlusSensorDescription(SensorEntityDescription):
    """Describes a sensor: its value and the games behind it."""

    value_fn: Callable[[PlusData], int | date | None]
    attr_fn: Callable[[PlusData, PlaystationPlusCoordinator], dict[str, Any]]
    # The smallest plan the sensor has anything to say for.
    tier: str = TIER_ESSENTIAL


def _games(entries: list[Entry], coordinator: PlaystationPlusCoordinator) -> dict[str, Any]:
    return {"games": [coordinator.attributes(entry) for entry in entries]}


def _deadline(data: PlusData, _: PlaystationPlusCoordinator) -> dict[str, Any]:
    first = data.deadline
    if first is None or first.until is None:
        return {}
    return {
        "days_left": max((first.until - data.day).days, 0),
        "estimated": first.estimated,
        "titles": [e.game.title for e in data.monthly if e.until == first.until],
    }


def _next(data: PlusData, coordinator: PlaystationPlusCoordinator) -> dict[str, Any]:
    if not data.coming:
        return {}
    first = data.coming[0]
    same_day = [e for e in data.coming if e.date == first.date]
    game = coordinator.attributes(first)
    return {
        "titles": [e.game.title for e in same_day],
        "image": game.get("image"),
        "url": game.get("url"),
    }


SENSORS: tuple[PlaystationPlusSensorDescription, ...] = (
    PlaystationPlusSensorDescription(
        key="monthly_games",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.monthly),
        attr_fn=lambda data, c: _games(data.monthly, c),
    ),
    PlaystationPlusSensorDescription(
        key="claim_deadline",
        device_class=SensorDeviceClass.DATE,
        value_fn=lambda data: data.deadline.until if data.deadline else None,
        attr_fn=_deadline,
    ),
    PlaystationPlusSensorDescription(
        key="new_games",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.new),
        attr_fn=lambda data, c: {**_games(data.new, c), "window_weeks": c.window_weeks},
        tier=TIER_EXTRA,
    ),
    PlaystationPlusSensorDescription(
        key="coming_soon",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.coming),
        attr_fn=lambda data, c: _games(data.coming, c),
    ),
    PlaystationPlusSensorDescription(
        key="next_arrival",
        device_class=SensorDeviceClass.DATE,
        value_fn=lambda data: data.coming[0].date if data.coming else None,
        attr_fn=_next,
    ),
    PlaystationPlusSensorDescription(
        key="removed_games",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.removed),
        attr_fn=lambda data, c: {**_games(data.removed, c), "window_weeks": c.window_weeks},
        tier=TIER_EXTRA,
    ),
    PlaystationPlusSensorDescription(
        key="catalog_size",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: sum(len(games) for games in data.catalogs.values()),
        attr_fn=lambda data, _: {name: len(games) for name, games in data.catalogs.items()},
        tier=TIER_EXTRA,
    ),
)


def sensor_keys(tier: str) -> list[str]:
    """The sensors a plan has, for the clean-up after a change of the plan."""
    return [d.key for d in SENSORS if TIERS.index(d.tier) <= TIERS.index(tier)]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlaystationPlusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors of the plan."""
    coordinator = entry.runtime_data
    keys = sensor_keys(coordinator.tier)
    async_add_entities(
        [
            *(PlaystationPlusSensor(coordinator, d) for d in SENSORS if d.key in keys),
            WatchlistSensor(coordinator),
        ]
    )


class PlaystationPlusSensor(PlaystationPlusEntity, SensorEntity):
    """A number or a date, with the games behind it."""

    entity_description: PlaystationPlusSensorDescription
    _unrecorded_attributes = UNRECORDED

    def __init__(
        self,
        coordinator: PlaystationPlusCoordinator,
        description: PlaystationPlusSensorDescription,
    ) -> None:
        """Set up the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> int | date | None:
        """The state."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The games behind the state."""
        return self.entity_description.attr_fn(self.coordinator.data, self.coordinator)


class WatchlistSensor(PlaystationPlusEntity, SensorEntity):
    """The watchlist for the dashboard: every watched game, with how it stands."""

    _unrecorded_attributes = UNRECORDED
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: PlaystationPlusCoordinator) -> None:
        """Set up the sensor."""
        super().__init__(coordinator, WATCHLIST_KEY)

    @property
    def available(self) -> bool:
        """The watchlist is known also while Sony cannot be reached."""
        return True

    @property
    def native_value(self) -> int:
        """How many watched games are not ticked off."""
        return sum(item.completed is None for item in self.coordinator.watchlist)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The watched games, the next date first."""
        coordinator = self.coordinator
        rows = coordinator.sorted_watchlist()
        return {"games": [coordinator.watch_attributes(*row) for row in rows]}
