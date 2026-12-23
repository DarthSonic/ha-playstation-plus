"""Calendar of the monthly games, arrivals and departures."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import CATALOG_MONTHLY
from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator
from .entity import PlaystationPlusEntity
from .genres import genre_label
from .library import Entry
from .texts import CALENDAR_TEXT, texts

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlaystationPlusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar."""
    async_add_entities([PlaystationPlusCalendar(entry.runtime_data)])


class PlaystationPlusCalendar(PlaystationPlusEntity, CalendarEntity):
    """All-day events: monthly games and their last day, games that come and that left."""

    def __init__(self, coordinator: PlaystationPlusCoordinator) -> None:
        """Set up the calendar."""
        super().__init__(coordinator, "calendar")

    def _game(self, kind: str, entry: Entry, day: date) -> CalendarEvent:
        words = texts(CALENDAR_TEXT, self.coordinator.language)
        game = entry.game
        lines = []
        if game.genres:
            labels = [genre_label(code, self.coordinator.language) for code in game.genres]
            lines.append(f"{words['genres']}: {', '.join(labels)}")
        if game.platforms:
            lines.append(f"{words['platforms']}: {', '.join(game.platforms)}")
        if url := game.url(self.coordinator.region):
            lines.append(f"{words['store']}: {url}")
        return _all_day(
            day,
            words[kind].format(title=game.title),
            "\n".join(lines),
            f"{kind}_{entry.catalog}_{game.id}",
        )

    def _month(self, kind: str, entries: list[Entry], day: date) -> CalendarEvent:
        words = texts(CALENDAR_TEXT, self.coordinator.language)
        lines = [
            " · ".join(filter(None, (e.game.title, e.game.url(self.coordinator.region))))
            for e in entries
        ]
        if kind == "deadline" and any(e.estimated for e in entries):
            lines.append(words["estimated"])
        titles = ", ".join(e.game.title for e in entries)
        return _all_day(
            day, words[kind].format(titles=titles), "\n".join(lines), f"{kind}_{day.isoformat()}"
        )

    def _events(self) -> list[CalendarEvent]:
        data = self.coordinator.data
        months: dict[tuple[str, date], list[Entry]] = defaultdict(list)
        for entry in (*data.monthly, *(e for e in data.coming if e.catalog == CATALOG_MONTHLY)):
            if entry.date is not None:
                months["monthly", entry.date].append(entry)
            if entry.until is not None:
                months["deadline", entry.until].append(entry)
        events = [self._month(kind, entries, day) for (kind, day), entries in months.items()]
        for kind, entries in (
            ("added", data.new),
            ("coming", [e for e in data.coming if e.catalog != CATALOG_MONTHLY]),
            ("removed", data.removed),
        ):
            events.extend(self._game(kind, e, e.date) for e in entries if e.date is not None)
        return sorted(events, key=lambda event: (event.start, event.summary))

    @property
    def event(self) -> CalendarEvent | None:
        """The running or next event."""
        today = dt_util.now().date()
        return next((event for event in self._events() if event.end > today), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Events between two times."""
        return [
            event
            for event in self._events()
            if event.start_datetime_local < end_date and event.end_datetime_local > start_date
        ]


def _all_day(day: date, summary: str, description: str, uid: str) -> CalendarEvent:
    return CalendarEvent(
        start=day, end=day + timedelta(days=1), summary=summary, description=description, uid=uid
    )
