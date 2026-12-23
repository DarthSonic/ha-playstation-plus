"""The search page of the dashboard: a text and filters over all games of the plan."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from .const import CATALOGS
from .genres import genre_label
from .library import Entry, PlusData
from .models import PLATFORMS, normalize_title
from .watchlist import STATUS_AVAILABLE, STATUS_COMING

if TYPE_CHECKING:
    from .coordinator import PlaystationPlusCoordinator

GROUP_FLAGS = "flags"
# The values chosen in one filter are alternatives, the filters narrow the result together;
# the flags are switches that each narrow it.
SEARCH_GROUPS = ("catalog", "status", "platform", "genre", "age", GROUP_FLAGS)
SORTS = ("added", "title", "released")
DEFAULT_SORT = "added"
MAX_QUERY = 100
STATUS_NEW = "new"
FLAG_STREAMING = "streaming"
FLAG_WATCHED = "watched"
_STATUSES = (STATUS_AVAILABLE, STATUS_NEW, STATUS_COMING)
_NUMBER = re.compile(r"\d+")


@dataclass(slots=True)
class _Row:
    """A game ready to be filtered."""

    entry: Entry
    title: str
    text: str
    status: str
    # Its place among the last added: announced games, then by date, then in Sony's order.
    age: tuple[Any, ...]
    values: dict[str, tuple[str, ...]]


# Built once for each state of the coordinator's data and language, on the first search.
_ROWS: WeakKeyDictionary[PlaystationPlusCoordinator, tuple[PlusData, str, list[_Row]]] = (
    WeakKeyDictionary()
)


def _age_key(value: str) -> tuple[int, str]:
    numbers = _NUMBER.findall(value)
    return (int(numbers[0]) if numbers else 999, value.casefold())


def _rows(coordinator: PlaystationPlusCoordinator) -> list[_Row]:
    data, language = coordinator.data, coordinator.language
    cached = _ROWS.get(coordinator)
    if cached is not None and cached[0] is data and cached[1] == language:
        return cached[2]
    new = {(e.catalog, e.game.id) for e in data.new}
    coming = {(e.catalog, e.game.id) for e in data.coming}
    rows: list[_Row] = []
    for entry in coordinator.entries():
        game = entry.game
        key = (entry.catalog, game.id)
        if key in coming:
            status, statuses = STATUS_COMING, (STATUS_COMING,)
            day = entry.date or date.max
            age: tuple[Any, ...] = (2, day.toordinal(), 0.0)
        else:
            is_new = key in new or entry in data.monthly
            status = STATUS_NEW if is_new else STATUS_AVAILABLE
            statuses = (STATUS_AVAILABLE, STATUS_NEW) if is_new else (STATUS_AVAILABLE,)
            size = max(len(data.catalogs.get(entry.catalog, ())), 1)
            # Sony gives an order for all games, but a date only for the ones the blog names.
            age = (
                (0, -entry.date.toordinal(), game.position)
                if entry.date
                else (1, 0, game.position / size)
            )
        names = (game.title, game.publisher or "", *(game.aliases))
        rows.append(
            _Row(
                entry,
                normalize_title(game.title),
                " ".join(normalize_title(name) for name in names if name),
                status,
                age,
                {
                    "catalog": (entry.catalog,),
                    "status": statuses,
                    "platform": tuple(game.platforms),
                    "genre": tuple(genre_label(code, language) for code in game.genres),
                    "age": (game.age_rating,) if game.age_rating else (),
                    GROUP_FLAGS: (FLAG_STREAMING,) if game.streaming else (),
                },
            )
        )
    _ROWS[coordinator] = (data, language, rows)
    return rows


def _passes(group: str, wanted: set[str], values: tuple[str, ...]) -> bool:
    if group == GROUP_FLAGS:
        return wanted.issubset(values)
    return not wanted.isdisjoint(values)


def _relevance(row: _Row, phrase: str, words: list[str]) -> int:
    """How well a title fits the typed text: the same, starting so, all words, elsewhere."""
    if not words or row.title == phrase:
        return 0
    if row.title.startswith(phrase):
        return 1
    return 2 if all(word in row.title for word in words) else 3


def _sort_key(sort: str) -> Callable[[_Row], tuple[Any, ...]]:
    def key(row: _Row) -> tuple[Any, ...]:
        game = row.entry.game
        if sort == "added":
            return (*row.age, row.title)
        if sort == "released":
            day = game.release_date
            return (day is None, -day.toordinal() if day else 0, row.title)
        return (row.title, game.id)

    return key


def _orders(rows: list[_Row]) -> dict[str, list[str]]:
    """The values of every filter that some game has, in the order they are listed."""
    found = {group: {v for row in rows for v in row.values[group]} for group in SEARCH_GROUPS}
    return {
        "catalog": [c for c in CATALOGS if c in found["catalog"]],
        "status": [s for s in _STATUSES if s in found["status"]],
        "platform": [p for p in PLATFORMS if p in found["platform"]],
        "genre": sorted(found["genre"], key=str.casefold),
        "age": sorted(found["age"], key=_age_key),
        GROUP_FLAGS: [FLAG_STREAMING, FLAG_WATCHED],
    }


def catalog_search(
    coordinator: PlaystationPlusCoordinator,
    query: str = "",
    filters: dict[str, list[str]] | None = None,
    sort: str = DEFAULT_SORT,
    offset: int = 0,
    limit: int = 20,
) -> dict[str, Any]:
    """One page of the games that fit, and the values of the filters.

    The text is looked for in titles and publishers. Every filter lists its values with the
    number of games each would show, the other filters as they are set.
    """
    rows = _rows(coordinator)
    selected = {g: set(v) for g, v in (filters or {}).items() if g in SEARCH_GROUPS and v}
    words = normalize_title(query[:MAX_QUERY]).split()
    phrase = " ".join(words)
    counts: dict[str, Counter[str]] = {group: Counter() for group in SEARCH_GROUPS}
    found: list[_Row] = []
    for row in rows:
        if not all(word in row.text for word in words):
            continue
        values = row.values
        if coordinator.watch_item_of(row.entry.game) is not None:
            values = {**values, GROUP_FLAGS: (*values[GROUP_FLAGS], FLAG_WATCHED)}
        failing = [g for g, wanted in selected.items() if not _passes(g, wanted, values[g])]
        if not failing:
            found.append(row)
            for group in SEARCH_GROUPS:
                counts[group].update(values[group])
        elif len(failing) == 1 and failing[0] != GROUP_FLAGS:
            # Only this filter keeps it out: one more of its values would show it.
            counts[failing[0]].update(values[failing[0]])

    order = _sort_key(sort)
    found.sort(key=lambda row: (_relevance(row, phrase, words), order(row)))
    return {
        "total": len(found),
        "offset": offset,
        "games": [
            {**coordinator.attributes(row.entry), "status": row.status}
            for row in found[offset : offset + limit]
        ],
        "facets": {
            group: [[value, counts[group][value]] for value in values]
            for group, values in _orders(rows).items()
            if len(values) > 1
        },
    }
