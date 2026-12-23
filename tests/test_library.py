"""What counts as new, coming, removed and claimable."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pytest

from custom_components.playstation_plus.blog import Announced, Post, parse_blog
from custom_components.playstation_plus.const import (
    CATALOG_CLASSICS,
    CATALOG_GAMES,
    CATALOG_MONTHLY,
)
from custom_components.playstation_plus.library import SHRINK_UPDATES, Library

from .common import blog, load

TODAY = date(2026, 12, 23)
PLAN = (CATALOG_MONTHLY, CATALOG_GAMES, CATALOG_CLASSICS)


def row(title: str, product: str | None = None) -> dict[str, Any]:
    """A store row."""
    name = "".join(c for c in title if c.isalnum()).upper()
    return {"id": product or f"EP0001-{name}", "name": title, "platforms": ["PS5"]}


def rows(*titles: str) -> list[dict[str, Any]]:
    """Rows of these titles, after ten that are always there."""
    return [row(title) for title in (*titles, *(f"Old game {n}" for n in range(10)))]


def announce(*games: tuple[str, date], kind: str = CATALOG_GAMES, **extra: Any) -> Post:
    """A post with these games."""
    return Post(
        kind,
        extra.pop("published", TODAY - timedelta(days=7)),
        "https://blog.playstation.com/post/",
        [Announced(title, kind, ["PS5"], day) for title, day in games],
        **extra,
    )


@pytest.fixture
def library() -> Library:
    """A library that has learned a small catalog."""
    result = Library()
    result.apply_catalog(CATALOG_GAMES, rows("Leaver"), [], {}, TODAY - timedelta(days=1))
    return result


def apply(library: Library, *titles: str, today: date = TODAY):
    """Another update of the small catalog."""
    return library.apply_catalog(CATALOG_GAMES, rows(*titles), [], {}, today)


def titles(entries: list[Any]) -> list[str]:
    """The titles of entries."""
    return [e.game.title for e in entries]


def test_captured_day() -> None:
    """The lists of 2026-12-23 from the captured answers, on the first run."""
    german, english = load("feed_de"), load("feed_en")
    names = {g["conceptId"]: g["name"] for games in english.values() for g in games}
    library = Library()
    library.apply_posts(parse_blog(blog()))
    library.apply_monthly(german["plus-monthly-games-list"], names)
    for catalog, store, feed in (
        (CATALOG_GAMES, "store_games", "plus-games-list"),
        (CATALOG_CLASSICS, "store_classics", "plus-classics-list"),
    ):
        changes = library.apply_catalog(catalog, load(store), german[feed], names, TODAY)
        assert not changes.added, "the first list is learned"
    data = library.build(PLAN, 5, TODAY)
    assert len(data.monthly) == 3
    assert {e.until for e in data.monthly} == {date(2027, 1, 4)}
    assert not any(e.estimated for e in data.monthly)
    # The blog names it in English, the German store in German, the feed links both.
    assert "Tales of the Shire: Ein „Der Herr der Ringe™“-Spiel" in titles(data.new)
    assert data.new[0].date == date(2026, 12, 22)
    assert data.coming == []
    assert data.removed == []
    chapter = library.catalogs[CATALOG_GAMES]["poppyplaytimekapitel2"]
    assert chapter.added == date(2026, 10, 27)
    restored = Library.from_dict(library.to_dict())
    assert restored.to_dict() == library.to_dict()
    assert restored.build(PLAN, 5, TODAY) == data


def test_added(library: Library) -> None:
    """A new game counts from the day the blog named, or from today."""
    library.apply_posts([announce(("Named", TODAY - timedelta(days=2)), ("Early", TODAY))])
    changes = apply(library, "Leaver", "Named", "Unnamed")
    assert {g.title: g.added for g in changes.added} == {
        "Named": TODAY - timedelta(days=2),
        "Unnamed": TODAY,
    }
    data = library.build(PLAN, 5, TODAY)
    assert titles(data.new) == ["Unnamed", "Named"]
    assert titles(library.build(PLAN, 5, TODAY + timedelta(weeks=6)).new) == []


def test_old_announcement_does_not_date_a_return(library: Library) -> None:
    """A game that comes back months after an announcement is new today."""
    library.apply_posts([announce(("Back", TODAY - timedelta(days=90)))])
    assert apply(library, "Leaver", "Back").added[0].added == TODAY


def test_coming(library: Library) -> None:
    """Announced games until they are in the store, with a short grace."""
    soon = TODAY + timedelta(days=5)
    library.apply_posts([announce(("Soon", soon), ("Late", TODAY - timedelta(days=2)))])
    data = library.build(PLAN, 5, TODAY)
    assert titles(data.coming) == ["Late", "Soon"]
    assert data.coming[1].game.url("de-DE") == "https://blog.playstation.com/post/"
    assert titles(library.build(PLAN, 5, TODAY + timedelta(days=1)).coming) == ["Soon"]
    apply(library, "Leaver", "Soon")
    assert titles(library.build(PLAN, 5, TODAY).coming) == ["Late"]
    # A smaller plan does not have the Game Catalog.
    assert library.build((CATALOG_MONTHLY,), 5, TODAY).coming == []


def test_removed_after_two_updates(library: Library) -> None:
    """One list without a game may be a hiccup; two mean it left."""
    assert apply(library).removed == []
    assert "leaver" in library.catalogs[CATALOG_GAMES]
    changes = apply(library)
    assert [g.title for g in changes.removed] == ["Leaver"]
    data = library.build(PLAN, 5, TODAY)
    assert titles(data.removed) == ["Leaver"]
    assert data.removed[0].date == TODAY
    # When it returns, it is new and no longer removed.
    assert [g.title for g in apply(library, "Leaver").added] == ["Leaver"]
    assert library.build(PLAN, 5, TODAY).removed == []


def test_missing_once_is_forgotten(library: Library) -> None:
    """A game that was missing once and is back starts from zero."""
    apply(library)
    assert apply(library, "Leaver").added == []
    assert apply(library).removed == []


def test_one_of_two_products_leaves(library: Library) -> None:
    """The PS4 version goes, the game stays."""
    both = [*rows(), row("Twin", "EP0001-TWIN5"), row("Twin", "EP0001-TWIN4")]
    library.apply_catalog(CATALOG_GAMES, both, [], {}, TODAY)
    for _ in range(3):
        changes = library.apply_catalog(CATALOG_GAMES, both[:-1], [], {}, TODAY)
        assert "Twin" not in [g.title for g in changes.removed]


def test_renamed_game(library: Library) -> None:
    """The same product under a new title is neither new nor removed."""
    changed = [row("Leaver: Definitive", "EP0001-LEAVER"), *rows()]
    for _ in range(3):
        changes = library.apply_catalog(CATALOG_GAMES, changed, [], {}, TODAY)
        assert not changes.added
        assert not changes.removed
    assert "leaverdefinitive" in library.catalogs[CATALOG_GAMES]
    assert "leaver" not in library.catalogs[CATALOG_GAMES]


def test_shrunk_list_is_not_believed(library: Library) -> None:
    """Half a catalog is a fault, until it stays like that; then it is learned quietly."""
    few = rows()[:5]
    for _ in range(SHRINK_UPDATES - 1):
        with pytest.raises(ValueError, match="shrank"):
            library.apply_catalog(CATALOG_GAMES, few, [], {}, TODAY)
        assert len(library.catalogs[CATALOG_GAMES]) == 11
    changes = library.apply_catalog(CATALOG_GAMES, few, [], {}, TODAY)
    assert not changes.removed
    assert len(library.catalogs[CATALOG_GAMES]) == 5
    with pytest.raises(ValueError, match="no games"):
        library.apply_catalog(CATALOG_GAMES, [], [], {}, TODAY)


def monthly_row(title: str) -> dict[str, Any]:
    """A row of the feed."""
    return {"name": title, "productId": f"EP0001-{title.upper()}", "device": ["PS5"]}


def test_monthly_deadline_estimated() -> None:
    """Without a word of Sony the day before the next first Tuesday, marked as such."""
    library = Library()
    library.apply_monthly([monthly_row("Regional")], {})
    entry = library.build(PLAN, 5, TODAY).monthly[0]
    assert (entry.until, entry.estimated) == (date(2027, 1, 4), True)
    start = date(2026, 12, 1)
    library.apply_posts([announce(("Regional", start), kind=CATALOG_MONTHLY, start=start)])
    entry = library.build(PLAN, 5, TODAY).monthly[0]
    assert (entry.date, entry.until, entry.estimated) == (start, date(2027, 1, 4), True)


def test_monthly_change_while_the_feed_is_late() -> None:
    """After the deadline the old games go, and the blog names the new ones."""
    december, january = date(2026, 12, 1), date(2027, 1, 5)
    library = Library()
    library.apply_monthly([monthly_row("Old")], {})
    old = announce(("Old", december), kind=CATALOG_MONTHLY, start=december, end=date(2027, 1, 4))
    new = announce(
        ("Fresh", january),
        kind=CATALOG_MONTHLY,
        published=date(2026, 12, 30),
        start=january,
        end=date(2027, 2, 1),
    )
    new.url += "january"
    library.apply_posts([old, new])
    before = library.build(PLAN, 5, date(2027, 1, 4))
    assert titles(before.monthly) == ["Old"]
    assert titles(before.coming) == ["Fresh"]
    after = library.build(PLAN, 5, january)
    assert titles(after.monthly) == ["Fresh"]
    assert after.monthly[0].until == date(2027, 2, 1)
    assert after.coming == []


def test_broken_store_file() -> None:
    """What cannot be read is left out."""
    library = Library.from_dict(
        {
            "catalogs": {CATALOG_GAMES: [{"id": "a", "title": "A"}, {"id": "b"}, 5], "x": []},
            "posts": [{"kind": "monthly"}],
            "removed": [{"game": {}, "day": "x"}],
        }
    )
    assert list(library.catalogs) == [CATALOG_GAMES]
    assert list(library.catalogs[CATALOG_GAMES]) == ["a"]
    assert library.posts == {}
    assert library.removed == []
