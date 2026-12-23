"""What is in PlayStation Plus, was and will be: the state the updates build on.

Sony's store says which games are there, but neither since when nor what left. Both come from
comparing one update with the one before; the dates come from the blog where it names them.
Nothing here does I/O, so the rules can be tested with plain lists.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from .blog import Announced, Post, period_end, period_start
from .const import CATALOG_CLASSICS, CATALOG_GAMES, CATALOG_MONTHLY, MAX_WINDOW_WEEKS
from .models import Game, parse_catalog, parse_day, parse_feed, title_key

_LOGGER = logging.getLogger(__name__)

STORE_CATALOGS = (CATALOG_GAMES, CATALOG_CLASSICS)
# A list this much shorter than the last one is taken for a fault of the store...
SHRINK_FACTOR = 0.7
# ... until it stayed that short for this many updates.
SHRINK_UPDATES = 8
# A game has left when this many complete lists in a row do not have it.
MISSING_UPDATES = 2
# An announced game may come to the store of a country a little later than Sony said.
COMING_GRACE = timedelta(days=2)
# The day in the blog counts as the day a new game arrived when it is not older than this.
ARRIVAL_MATCH = timedelta(days=21)
POSTS_MAX = 30


@dataclass(slots=True)
class Entry:
    """A game in one of the lists shown, with the date that matters there."""

    game: Game
    catalog: str
    # Since when it is there, when it comes or when it was gone.
    date: date | None = None
    # The last day to claim a monthly game, and whether Sony named it.
    until: date | None = None
    estimated: bool = False


@dataclass(slots=True)
class PlusData:
    """Everything the entities show."""

    day: date
    monthly: list[Entry] = field(default_factory=list)
    new: list[Entry] = field(default_factory=list)
    coming: list[Entry] = field(default_factory=list)
    removed: list[Entry] = field(default_factory=list)
    catalogs: dict[str, dict[str, Game]] = field(default_factory=dict)

    @property
    def deadline(self) -> Entry | None:
        """The monthly game whose last day comes first."""
        dated = [e for e in self.monthly if e.until is not None]
        return min(dated, key=lambda e: e.until, default=None)


@dataclass(slots=True)
class Changes:
    """What one update of a store list changed."""

    added: list[Game] = field(default_factory=list)
    removed: list[Game] = field(default_factory=list)
    # Old id to new id of games Sony renamed.
    renamed: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class Removed:
    """A game that left, and the day that was noticed."""

    game: Game
    catalog: str
    day: date


class Library:
    """The lists of the last good updates."""

    def __init__(self) -> None:
        """Start empty; the first list of each kind is learned without announcing it."""
        self.catalogs: dict[str, dict[str, Game]] = {}
        self.monthly: dict[str, Game] = {}
        self.posts: dict[str, Post] = {}
        self.removed: list[Removed] = []
        self._missing: dict[str, dict[str, int]] = {}
        self._shrunk: dict[str, int] = {}

    # --- storage ----------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Serialize for the store."""
        return {
            "catalogs": {
                name: [game.to_dict() for game in games.values()]
                for name, games in self.catalogs.items()
            },
            "monthly": [game.to_dict() for game in self.monthly.values()],
            "posts": [post.to_dict() for post in self.posts.values()],
            "removed": [
                {"game": r.game.to_dict(), "catalog": r.catalog, "day": r.day.isoformat()}
                for r in self.removed
            ],
            "missing": self._missing,
            "shrunk": self._shrunk,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Library:
        """Restore what the store saved; entries that cannot be read are left out."""
        library = cls()
        for name, games in (data.get("catalogs") or {}).items():
            if name in STORE_CATALOGS:
                library.catalogs[name] = _restore_games(games)
        library.monthly = _restore_games(data.get("monthly"))
        for raw in data.get("posts") or []:
            try:
                post = Post.from_dict(raw)
            except KeyError, TypeError, ValueError:
                continue
            library.posts[post.url] = post
        for raw in data.get("removed") or []:
            try:
                day = parse_day(raw["day"])
                if day is not None:
                    library.removed.append(
                        Removed(Game.from_dict(raw["game"]), str(raw["catalog"]), day)
                    )
            except KeyError, TypeError, ValueError:
                continue
        library._missing = {
            str(name): {str(key): int(count) for key, count in counts.items()}
            for name, counts in (data.get("missing") or {}).items()
        }
        library._shrunk = {str(k): int(v) for k, v in (data.get("shrunk") or {}).items()}
        return library

    # --- taking over answers ----------------------------------------------------------

    def apply_posts(self, posts: Iterable[Post]) -> None:
        """Take over blog posts; Sony corrects them, so the newest reading counts."""
        for post in posts:
            self.posts[post.url] = post
        newest = sorted(self.posts.values(), key=lambda p: p.published, reverse=True)
        self.posts = {post.url: post for post in newest[:POSTS_MAX]}

    def apply_catalog(
        self,
        catalog: str,
        rows: Iterable[dict[str, Any]],
        feed: Iterable[dict[str, Any]],
        english: dict[int, str],
        today: date,
    ) -> Changes:
        """Take over a complete store list and say what changed.

        The first list is learned: nothing in it counts as added.
        """
        old = self.catalogs.get(catalog)
        games = parse_catalog(rows, catalog)
        if not games:
            raise ValueError("The list has no games")
        if old and len(games) < SHRINK_FACTOR * len(old):
            self._shrunk[catalog] = self._shrunk.get(catalog, 0) + 1
            if self._shrunk[catalog] < SHRINK_UPDATES:
                raise ValueError(f"The list shrank from {len(old)} to {len(games)} games")
            # It stays like this, so Sony changed the list: learn it anew.
            _LOGGER.info("The list %s now has %s games", catalog, len(games))
            old = None
            self._missing.pop(catalog, None)
        self._shrunk.pop(catalog, None)

        _enrich(games.values(), feed, english)
        changes = Changes()
        self._keep_known(games, old or {}, changes)
        announced = self._announced(catalog, today)
        for game in games.values():
            match = _find(announced, game.keys)
            day = match.date if match else None
            is_new = old is not None and game.id not in old and not _renamed(game, changes)
            if is_new:
                recent = day is not None and today - ARRIVAL_MATCH <= day <= today
                game.added = day if recent else today
                changes.added.append(game)
            elif game.added is None and day is not None:
                # In the store before its day: it is there since today at the latest.
                game.added = min(day, today)
        if old is not None:
            self._find_removed(catalog, games, old, changes, today)
        self.catalogs[catalog] = games
        back = {game.id for game in games.values()}
        self.removed = [
            r
            for r in self.removed
            if r.day >= today - timedelta(weeks=MAX_WINDOW_WEEKS)
            and (r.catalog != catalog or r.game.id not in back)
        ]
        return changes

    @staticmethod
    def _keep_known(games: dict[str, Game], old: dict[str, Game], changes: Changes) -> None:
        by_product = {product: game.id for game in old.values() for product in game.products}
        for game in games.values():
            before = old.get(game.id)
            if before is None:
                # The same product under another title is the same game, not a new one.
                known = next((by_product[p] for p in game.products if p in by_product), None)
                if known is not None and known not in games:
                    changes.renamed[known] = game.id
                    before = old[known]
            if before is not None:
                game.keep_from(before)

    def _find_removed(
        self,
        catalog: str,
        games: dict[str, Game],
        old: dict[str, Game],
        changes: Changes,
        today: date,
    ) -> None:
        counts = self._missing.get(catalog, {})
        waiting: dict[str, int] = {}
        for game_id, game in old.items():
            if game_id in games or game_id in changes.renamed:
                continue
            count = counts.get(game_id, 0) + 1
            if count < MISSING_UPDATES:
                waiting[game_id] = count
                games[game_id] = game
            else:
                changes.removed.append(game)
                self.removed.append(Removed(game, catalog, today))
        self._missing[catalog] = waiting

    def apply_monthly(self, rows: Iterable[dict[str, Any]], english: dict[int, str]) -> None:
        """Take over the feed's monthly games."""
        games = parse_feed(rows, CATALOG_MONTHLY)
        _enrich(games.values(), (), english)
        for game in games.values():
            if (before := self.monthly.get(game.id)) is not None:
                game.keep_from(before)
        self.monthly = games

    # --- the blog ---------------------------------------------------------------------

    def _announced(self, catalog: str, today: date) -> dict[str, Announced]:
        """The games the blog named for a catalog by key, the latest post first."""
        result: dict[str, Announced] = {}
        for post in sorted(self.posts.values(), key=lambda p: p.published, reverse=True):
            if post.published > today:
                continue
            for game in post.games:
                if game.catalog == catalog:
                    result.setdefault(game.key, game)
        return result

    def _monthly_until(self, post: Post, game: Announced | None) -> tuple[date | None, bool]:
        """The last day to claim a game of a monthly post, and whether it is estimated."""
        if game is not None and game.until is not None:
            return game.until, False
        if post.end is not None:
            return post.end, False
        if post.start is None:
            return None, True
        for later in self.posts.values():
            # The next post tells how long the games before can still be claimed.
            end = later.previous_end
            if end is not None and period_start(end) == period_start(post.start):
                return end, False
        return period_end(post.start), True

    def _monthly_posts(self) -> list[Post]:
        posts = [p for p in self.posts.values() if p.kind == CATALOG_MONTHLY and p.start]
        return sorted(posts, key=lambda p: p.start, reverse=True)

    # --- building the lists -----------------------------------------------------------

    def build(self, catalogs: Iterable[str], window_weeks: int, today: date) -> PlusData:
        """The lists to show for a plan on a day."""
        chosen = [c for c in STORE_CATALOGS if c in catalogs]
        data = PlusData(today)
        data.catalogs = {c: self.catalogs[c] for c in chosen if c in self.catalogs}
        data.monthly = self._build_monthly(today)
        since = today - timedelta(weeks=window_weeks)
        for catalog, games in data.catalogs.items():
            data.new.extend(
                Entry(game, catalog, date=game.added)
                for game in games.values()
                if game.added is not None and since < game.added <= today
            )
        data.new.sort(
            key=lambda e: (-e.date.toordinal(), e.catalog != CATALOG_GAMES, e.game.position)
        )
        data.coming = self._build_coming([CATALOG_MONTHLY, *chosen], data, today)
        data.removed = sorted(
            (
                Entry(r.game, r.catalog, date=r.day)
                for r in self.removed
                if r.catalog in chosen and r.day > since
            ),
            key=lambda e: (-e.date.toordinal(), e.game.title.casefold()),
        )
        return data

    def _build_monthly(self, today: date) -> list[Entry]:
        posts = self._monthly_posts()
        entries: list[Entry] = []
        for game in self.monthly.values():
            found: Entry | None = None
            for post in posts:
                match = _find({g.key: g for g in post.games}, game.keys)
                if match is None:
                    continue
                until, estimated = self._monthly_until(post, match)
                found = Entry(game, CATALOG_MONTHLY, post.start, until, estimated)
                if post.start <= today:
                    break
            if found is None:
                found = Entry(game, CATALOG_MONTHLY, until=period_end(today), estimated=True)
            if (found.date is None or found.date <= today) and (
                found.until is None or found.until >= today
            ):
                entries.append(found)
        if entries:
            return sorted(entries, key=lambda e: (e.until or date.max, e.game.position))
        # The feed is late, or the country has none: the games of the running post.
        for post in posts:
            if post.start > today:
                continue
            for position, announced in enumerate(post.games):
                until, estimated = self._monthly_until(post, announced)
                if until is not None and until >= today:
                    game = _announced_game(announced, post, position)
                    entries.append(Entry(game, CATALOG_MONTHLY, post.start, until, estimated))
            break
        return entries

    def _build_coming(self, catalogs: list[str], data: PlusData, today: date) -> list[Entry]:
        there: dict[str, set[str]] = {
            name: {key for game in games.values() for key in game.keys}
            for name, games in data.catalogs.items()
        }
        there[CATALOG_MONTHLY] = {key for e in data.monthly for key in e.game.keys}
        coming: dict[tuple[str, str], Entry] = {}
        for post in sorted(self.posts.values(), key=lambda p: p.published, reverse=True):
            for position, announced in enumerate(post.games):
                name = announced.catalog
                if name not in catalogs or announced.date is None:
                    continue
                if name != CATALOG_MONTHLY and name not in data.catalogs:
                    continue  # its list was never read, so nobody knows what is there
                # Monthly games come on time everywhere; the others wait for the store.
                grace = timedelta(days=-1) if name == CATALOG_MONTHLY else COMING_GRACE
                if announced.date + grace < today or announced.key in there[name]:
                    continue
                until, estimated = (
                    self._monthly_until(post, announced)
                    if name == CATALOG_MONTHLY
                    else (None, False)
                )
                game = _announced_game(announced, post, position)
                coming.setdefault(
                    (name, announced.key), Entry(game, name, announced.date, until, estimated)
                )
        return sorted(
            coming.values(), key=lambda e: (e.date, catalogs.index(e.catalog), e.game.position)
        )


def _restore_games(raw: Any) -> dict[str, Game]:
    games: dict[str, Game] = {}
    for data in raw if isinstance(raw, list) else []:
        try:
            game = Game.from_dict(data)
        except AttributeError, TypeError, ValueError:
            continue
        games[game.id] = game
    return games


def _renamed(game: Game, changes: Changes) -> bool:
    return game.id in changes.renamed.values()


def _find(announced: dict[str, Announced], keys: set[str]) -> Announced | None:
    return next((announced[key] for key in keys if key in announced), None)


def _announced_game(announced: Announced, post: Post, position: int) -> Game:
    return Game(
        id=announced.id,
        title=announced.title,
        platforms=announced.platforms,
        image=announced.image,
        hero=announced.image,
        link=post.url,
        position=position,
    )


def _enrich(games: Iterable[Game], feed: Iterable[dict[str, Any]], english: dict[int, str]) -> None:
    """Add what the feed knows, and the titles by which the blog may name a game."""
    rows = {row["productId"]: row for row in feed if isinstance(row.get("productId"), str)}
    for game in games:
        row = next((rows[p] for p in game.products if p in rows), None)
        titles = []
        if row is not None:
            game.add_feed(row)
            titles.append(row.get("name"))
        if game.concept_id is not None:
            titles.append(english.get(game.concept_id))
        keys = {title_key(title) for title in titles if isinstance(title, str)}
        game.aliases = sorted(keys - {"", title_key(game.title)})
