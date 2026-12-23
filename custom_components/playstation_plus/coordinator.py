"""Coordinator of the PlayStation Plus integration: reads the sources and reports what changed."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable, Iterable
from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    FEED_CLASSICS,
    FEED_GAMES,
    FEED_MONTHLY,
    STORE_CLASSICS,
    STORE_GAMES,
    PlaystationPlusClient,
    PlaystationPlusError,
    PlaystationPlusNotFoundError,
    PlaystationPlusQueryError,
)
from .blog import parse_blog
from .const import (
    CATALOG_CLASSICS,
    CATALOG_GAMES,
    CATALOG_MONTHLY,
    CATALOG_TIER,
    CATALOGS,
    CONF_REGION,
    CONF_SCAN_INTERVAL,
    CONF_TIER,
    CONF_WINDOW_WEEKS,
    DEFAULT_DEADLINE_DAYS,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIER,
    DEFAULT_WINDOW_WEEKS,
    DOMAIN,
    ENGLISH_REGION,
    EVENT_ADDED,
    EVENT_ANNOUNCED,
    EVENT_DEADLINE,
    EVENT_MONTHLY,
    EVENT_REMOVED,
    EVENT_WATCHLIST,
    MAX_DEADLINE_DAYS,
    STAGE_ANNOUNCED,
    STAGE_ARRIVED,
    STAGE_REMOVED,
    TIERS,
)
from .genres import genre_label
from .library import Changes, Entry, Library, PlusData
from .models import Game, GameMedia, clean_text, image_url, parse_media, title_key
from .watchlist import (
    MAX_ITEMS,
    STATUS_AVAILABLE,
    STATUS_COMING,
    STATUS_GONE,
    WatchItem,
    find_games,
)

_LOGGER = logging.getLogger(__name__)

STORE_VERSION = 1
SAVE_DELAY = 15
# The product pages are read for the games shown, a few at a time, and kept this long.
DETAILS_MAX_AGE = timedelta(days=7)
DETAILS_PARALLEL = 3
DETAILS_MAX = 80
MEDIA_MAX_AGE = timedelta(days=1)
MEDIA_CACHE_SIZE = 100

_CATEGORIES = {CATALOG_GAMES: STORE_GAMES, CATALOG_CLASSICS: STORE_CLASSICS}
_FEEDS = {CATALOG_GAMES: FEED_GAMES, CATALOG_CLASSICS: FEED_CLASSICS}

type PlaystationPlusConfigEntry = ConfigEntry[PlaystationPlusCoordinator]
type EventListener = Callable[[str, list[dict[str, Any]], dict[str, Any]], None]


class WatchError(Exception):
    """A game cannot be put on the watchlist; the code says why."""

    def __init__(self, code: str, matches: Iterable[str] = ()) -> None:
        """Remember the code, and the titles a typed one can mean."""
        super().__init__(code)
        self.code = code
        self.matches = list(matches)


class _Lookup:
    """The games of the lists by id and by title: there before announced before gone."""

    def __init__(self, data: PlusData | None) -> None:
        """Index the lists once."""
        self.data = data
        self.by_id: dict[str, tuple[str, Entry]] = {}
        self.by_key: dict[str, tuple[str, Entry]] = {}
        self.entries: list[Entry] = []
        if data is None:
            return
        there = [
            Entry(game, catalog, date=game.added)
            for catalog, games in data.catalogs.items()
            for game in games.values()
        ]
        self.entries = [*data.monthly, *there, *data.coming]
        for status, entries in (
            (STATUS_AVAILABLE, [*data.monthly, *there]),
            (STATUS_COMING, data.coming),
            (STATUS_GONE, data.removed),
        ):
            for entry in entries:
                self.by_id.setdefault(entry.game.id, (status, entry))
                for key in entry.game.keys:
                    self.by_key.setdefault(key, (status, entry))


class PlaystationPlusCoordinator(DataUpdateCoordinator[PlusData]):
    """Reads PlayStation Plus on a schedule and shares its games with the entities."""

    config_entry: PlaystationPlusConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PlaystationPlusConfigEntry) -> None:
        """Set up the coordinator from a config entry."""
        options = entry.options
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(hours=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)),
        )
        self.region: str = entry.data[CONF_REGION]
        self.client = PlaystationPlusClient(async_get_clientsession(hass), self.region)
        tier = options.get(CONF_TIER, DEFAULT_TIER)
        self.tier: str = tier if tier in TIERS else DEFAULT_TIER
        self.window_weeks: int = int(options.get(CONF_WINDOW_WEEKS, DEFAULT_WINDOW_WEEKS))
        # The lists of the plan, each plan with those of the smaller ones.
        self.catalogs: list[str] = [
            c for c in CATALOGS if TIERS.index(CATALOG_TIER[c]) <= TIERS.index(self.tier)
        ]
        self.library = Library()
        self.deadline_days = DEFAULT_DEADLINE_DAYS
        # Sources that failed in the last update, with the reason; for log and diagnostics.
        self.errors: dict[str, str] = {}
        self.last_success: dict[str, datetime] = {}
        self._failing: set[str] = set()

        self._store: Store[dict[str, Any]] = Store(
            hass, STORE_VERSION, f"{DOMAIN}.{entry.entry_id}"
        )
        # What was reported before; None until the first update has taught it.
        self._known_monthly: set[str] | None = None
        self._known_announced: set[str] | None = None
        self._known_deadline: str | None = None
        self._watch: dict[str, WatchItem] = {}
        # After a change of the plan the watched games are looked at once without news.
        self._quiet_watch = False
        self._lookup: _Lookup | None = None
        self._listener: EventListener | None = None
        self._pending: list[tuple[str, list[dict[str, Any]], dict[str, Any]]] = []
        self._details_task: asyncio.Task[None] | None = None
        self._media: dict[str, tuple[datetime, GameMedia]] = {}

    # --- storage ----------------------------------------------------------------------

    async def async_load(self) -> None:
        """Restore the lists and what was reported from the last run."""
        stored = await self._store.async_load() or {}
        for raw in stored.get("watchlist") or []:
            try:
                item = WatchItem.from_dict(raw)
            except KeyError, TypeError, ValueError:
                continue
            self._watch[item.game_id] = item
        days = stored.get("deadline_days", DEFAULT_DEADLINE_DAYS)
        if isinstance(days, int) and not isinstance(days, bool):
            self.deadline_days = min(max(days, 0), MAX_DEADLINE_DAYS)
        if stored.get("region") != self.region:
            return  # the games of another country are not the ones of this one
        try:
            self.library = Library.from_dict(stored.get("library") or {})
        except AttributeError, TypeError, ValueError:
            _LOGGER.warning("The stored games could not be read and are fetched anew")
            return
        # A list that left the plan is learned anew when the plan has it again.
        for catalog in list(self.library.catalogs):
            if catalog not in self.catalogs:
                del self.library.catalogs[catalog]
        known = stored.get("known") or {}
        same_plan = stored.get("tier") == self.tier
        self._quiet_watch = not same_plan
        if known.get("monthly") is not None:
            self._known_monthly = set(known["monthly"])
        if known.get("announced") is not None and same_plan:
            self._known_announced = set(known["announced"])
        self._known_deadline = known.get("deadline")

    @callback
    def _data_to_save(self) -> dict[str, Any]:
        return {
            "region": self.region,
            "tier": self.tier,
            "library": self.library.to_dict(),
            "known": {
                "monthly": _sorted(self._known_monthly),
                "announced": _sorted(self._known_announced),
                "deadline": self._known_deadline,
            },
            "watchlist": [item.to_dict() for item in self._watch.values()],
            "deadline_days": self.deadline_days,
        }

    async def async_save(self) -> None:
        """Write the store now, for example before a reload."""
        await self._store.async_save(self._data_to_save())

    # --- update -----------------------------------------------------------------------

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        """Rebuild the lists when a new day begins; dates and deadlines depend on it."""
        return async_track_time_change(self.hass, self._handle_new_day, hour=0, minute=0, second=20)

    @callback
    def _handle_new_day(self, _now: datetime) -> None:
        if self.data is None:
            return
        self.data = self._build()
        self._report(self.data, {})
        self._store.async_delay_save(self._data_to_save, SAVE_DELAY)
        self.async_update_listeners()

    def _build(self) -> PlusData:
        return self.library.build(self.catalogs, self.window_weeks, dt_util.now().date())

    async def _async_update_data(self) -> PlusData:
        """Read all sources; one that fails keeps its last answer."""
        today = dt_util.now().date()
        answers = await self._async_fetch()
        english: dict[int, str] = {
            row["conceptId"]: row["name"]
            for name, answer in answers.items()
            if name.startswith("english_") and isinstance(answer, list)
            for row in answer
            if isinstance(row.get("conceptId"), int) and isinstance(row.get("name"), str)
        }
        self.errors = {
            name: _reason(answer)
            for name, answer in answers.items()
            if isinstance(answer, BaseException)
            and not isinstance(answer, PlaystationPlusNotFoundError)
        }
        self._take_blog(answers)
        self._take_monthly(answers, english)
        changes: dict[str, Changes] = {}
        for catalog in self.catalogs:
            rows = answers.get(catalog)
            if catalog not in _CATEGORIES or not isinstance(rows, list):
                continue
            feed = answers.get(f"feed_{catalog}")
            try:
                changes[catalog] = self.library.apply_catalog(
                    catalog, rows, feed if isinstance(feed, list) else [], english, today
                )
            except ValueError as err:
                self.errors[catalog] = str(err)
        self._log_errors(answers)

        data = self._build()
        self._check_usable(data, answers)
        self.data = data  # the news below look their games up in it
        self._report(data, changes)
        self._store.async_delay_save(self._data_to_save, SAVE_DELAY)
        self._start_details(data)
        return data

    async def _async_fetch(self) -> dict[str, Any]:
        """The answers of all sources by name; an error stands in for a failed one."""
        client = self.client
        requests: dict[str, Awaitable[Any]] = {
            "blog": client.async_get_blog(),
            CATALOG_MONTHLY: client.async_get_feed(FEED_MONTHLY),
        }
        if len(self.library.posts) == 0:
            requests["blog_2"] = client.async_get_blog(2)
        for catalog in self.catalogs:
            if catalog in _CATEGORIES:
                requests[catalog] = client.async_get_catalog(_CATEGORIES[catalog])
                requests[f"feed_{catalog}"] = client.async_get_feed(_FEEDS[catalog])
        if not self.region.lower().startswith("en-"):
            # The blog is in English: these lists link its titles to those of the store.
            for catalog in self.catalogs:
                feed = _FEEDS.get(catalog, FEED_MONTHLY)
                requests[f"english_{catalog}"] = client.async_get_feed(feed, ENGLISH_REGION)
        results = await asyncio.gather(*requests.values(), return_exceptions=True)
        for result in results:
            if isinstance(result, BaseException) and not isinstance(result, PlaystationPlusError):
                raise result
        return dict(zip(requests, results, strict=True))

    def _take_blog(self, answers: dict[str, Any]) -> None:
        pages = [answers.get("blog"), answers.get("blog_2")]
        posts = [post for page in pages if isinstance(page, str) for post in parse_blog(page)]
        if posts:
            self.library.apply_posts(posts)
        elif "blog" not in self.errors:
            # The feed answers but holds no post that can be read: its form has changed.
            self.errors["blog"] = "no post could be read"

    def _take_monthly(self, answers: dict[str, Any], english: dict[int, str]) -> None:
        rows = answers.get(CATALOG_MONTHLY)
        if isinstance(rows, PlaystationPlusNotFoundError):
            # Some countries have no feed; the monthly games are the same nearly everywhere.
            rows = answers.get(f"english_{CATALOG_MONTHLY}")
        if isinstance(rows, list) and rows:
            self.library.apply_monthly(rows, english)

    def _log_errors(self, answers: dict[str, Any]) -> None:
        """Name a failing source once, and once when it is back."""
        now = dt_util.utcnow()
        for name in answers:
            before = self.last_success.get(name)
            if name not in self.errors:
                self.last_success[name] = now
                if name in self._failing:
                    _LOGGER.info("%s of PlayStation Plus can be read again", name)
            elif name not in self._failing:
                _LOGGER.warning(
                    "%s of PlayStation Plus could not be read, its last state stays (%s): %s",
                    name,
                    f"from {dt_util.as_local(before):%Y-%m-%d %H:%M}" if before else "none yet",
                    self.errors[name],
                )
        self._failing = set(self.errors)

    def _check_usable(self, data: PlusData, answers: dict[str, Any]) -> None:
        """Fail only when there is nothing to show; otherwise the last state stays."""
        store_lists = [c for c in self.catalogs if c != CATALOG_MONTHLY]
        if data.catalogs or (not store_lists and (data.monthly or not self.errors)):
            return
        names = store_lists or list(self.errors)
        changed = any(isinstance(answers.get(n), PlaystationPlusQueryError) for n in names)
        raise UpdateFailed(
            translation_domain=DOMAIN,
            translation_key="query_changed" if changed else "cannot_connect",
            translation_placeholders={
                "error": next((self.errors[n] for n in names if n in self.errors), "")
            },
        )

    # --- details of the games shown ---------------------------------------------------

    def _start_details(self, data: PlusData) -> None:
        """Read publisher and rating of the games shown, in the background."""
        if self._details_task is not None and not self._details_task.done():
            return
        oldest = data.day - DETAILS_MAX_AGE
        shown = [e.game for e in (*data.monthly, *data.new)]
        watched = [e.game for item in self._watch.values() if (e := self.watch_state(item)[1])]
        # Games the feed does not know have no genre, which the search filters by.
        bare = [g for games in data.catalogs.values() for g in games.values() if not g.genres]
        games = {
            game.id: game
            for game in (*shown, *watched, *bare)
            if game.products and (game.detailed is None or game.detailed < oldest)
        }
        if games:
            self._details_task = self.config_entry.async_create_background_task(
                self.hass,
                self._async_fetch_details(list(games.values())[:DETAILS_MAX]),
                name=f"{DOMAIN} details",
            )

    async def _async_fetch_details(self, games: list[Game]) -> None:
        gate = asyncio.Semaphore(DETAILS_PARALLEL)
        today = dt_util.now().date()

        async def fetch(game: Game) -> bool:
            async with gate:
                try:
                    product = await self.client.async_get_product(game.products[0])
                    rating = await self.client.async_get_rating(game.products[0])
                except PlaystationPlusError as err:
                    _LOGGER.debug("No details of %s: %s", game.title, err)
                    return False
            game.add_details(product, rating, today)
            return True

        if any(await asyncio.gather(*(fetch(game) for game in games))) and self.data is not None:
            # A new object, so that the search builds its index again.
            self.data = self._build()
            self._store.async_delay_save(self._data_to_save, SAVE_DELAY)
            self.async_update_listeners()

    async def async_game_details(self, game_id: str) -> dict[str, Any] | None:
        """Description, screenshots and facts of a game, read when a dashboard opens it.

        Without an answer of the store the known facts are returned, with "complete" False.
        """
        entry = self.entry_of(game_id)
        if entry is None:
            return None
        game = entry.game
        now = dt_util.utcnow()
        cached = self._media.get(game_id)
        media = cached[1] if cached and now - cached[0] < MEDIA_MAX_AGE else None
        if media is None and game.products:
            try:
                product = await self.client.async_get_product(game.products[0])
            except PlaystationPlusError as err:
                _LOGGER.debug("No details of %s: %s", game.title, err)
            else:
                media = parse_media(product)
                self._media.pop(game_id, None)
                self._media[game_id] = (now, media)
                while len(self._media) > MEDIA_CACHE_SIZE:
                    self._media.pop(next(iter(self._media)))
                if game.detailed is None:
                    try:
                        rating = await self.client.async_get_rating(game.products[0])
                    except PlaystationPlusError:
                        rating = {}
                    game.add_details(product, rating, dt_util.now().date())
        return {
            **self.attributes(entry),
            "hero": image_url(game.hero or game.image, 1280),
            "description": media.description if media else None,
            "screenshots": media.screenshots if media else [],
            "players": media.players if media else None,
            # An announced game has no page in the store yet, so nothing is missing.
            "complete": media is not None or not game.products,
        }

    # --- games as attributes ----------------------------------------------------------

    @property
    def language(self) -> str:
        """The language of Home Assistant, for genres and texts."""
        return self.hass.config.language or "en"

    def attributes(self, entry: Entry) -> dict[str, Any]:
        """A game as the dashboard, the news and templates get it."""
        game = entry.game
        today = dt_util.now().date()
        data: dict[str, Any] = {
            "id": game.id,
            "title": game.title,
            "catalog": entry.catalog,
            "plan": CATALOG_TIER.get(entry.catalog),
            "date": entry.date.isoformat() if entry.date else None,
            "until": entry.until.isoformat() if entry.until else None,
            "days_left": max((entry.until - today).days, 0) if entry.until else None,
            "until_estimated": entry.estimated if entry.until else None,
            "image": image_url(game.image, 300),
            "url": game.url(self.region),
            "platforms": list(game.platforms),
            "genres": [genre_label(code, self.language) for code in game.genres],
            "age_rating": game.age_rating,
            "release_date": game.release_date.isoformat() if game.release_date else None,
            "publisher": game.publisher,
            "price": game.price,
            "streaming": game.streaming,
            "rating": game.rating,
            "rating_count": game.rating_count,
            "watched": self.watch_item_of(game) is not None,
        }
        return {key: value for key, value in data.items() if value is not None}

    def entries(self) -> list[Entry]:
        """Every game that is there or announced, once per list."""
        return self._games().entries

    def entry_of(self, game_id: str) -> Entry | None:
        """The game of an id: there, announced or gone."""
        found = self._games().by_id.get(game_id)
        return found[1] if found else None

    def _games(self) -> _Lookup:
        """The games of the current lists by id and title, made once per state."""
        if self._lookup is None or self._lookup.data is not self.data:
            self._lookup = _Lookup(self.data)
        return self._lookup

    # --- news -------------------------------------------------------------------------

    @callback
    def async_add_event_listener(self, listener: EventListener) -> CALLBACK_TYPE:
        """Register the event entity; sends the news that waited for it."""
        self._listener = listener
        pending, self._pending = self._pending, []
        for event_type, games, extra in pending:
            listener(event_type, games, extra)

        @callback
        def remove() -> None:
            if self._listener is listener:
                self._listener = None

        return remove

    @callback
    def _emit(self, event_type: str, entries: list[Entry], **extra: Any) -> None:
        if not entries:
            return
        games = [self.attributes(entry) for entry in entries]
        if self._listener is None:
            self._pending.append((event_type, games, extra))
        else:
            self._listener(event_type, games, extra)

    @callback
    def _report(self, data: PlusData, changes: dict[str, Changes]) -> None:
        """Send the news of an update; what is seen for the first time is only learned."""
        for catalog, change in changes.items():
            self._rename_watched(change)
            self._emit(EVENT_ADDED, [Entry(g, catalog, date=g.added) for g in change.added])
        gone = {(c, g.id) for c, change in changes.items() for g in change.removed}
        self._emit(EVENT_REMOVED, [e for e in data.removed if (e.catalog, e.game.id) in gone])
        self._report_monthly(data)
        self._report_announced(data)
        self._report_deadline(data)
        self._report_watched()

    def _report_monthly(self, data: PlusData) -> None:
        if not data.monthly:
            return
        keys = {key for entry in data.monthly for key in entry.game.keys}
        if self._known_monthly is not None:
            known = self._known_monthly
            self._emit(EVENT_MONTHLY, [e for e in data.monthly if not known & e.game.keys])
        self._known_monthly = keys

    def _report_announced(self, data: PlusData) -> None:
        current = {f"{e.catalog}:{title_key(e.game.title)}": e for e in data.coming}
        if self._known_announced is not None:
            new = [e for key, e in current.items() if key not in self._known_announced]
            self._emit(EVENT_ANNOUNCED, new)
        elif not self.library.posts:
            return  # the blog was not read yet, there is nothing to learn
        self._known_announced = set(current)

    def _report_deadline(self, data: PlusData) -> None:
        first = data.deadline
        if first is None or first.until is None:
            return
        key = first.until.isoformat()
        if self._known_deadline is None:
            # Learned like the lists, unless the reminder is still ahead.
            due = (first.until - data.day).days <= self.deadline_days
            self._known_deadline = key if due else ""
            return
        if self.deadline_days <= 0 or self._known_deadline == key:
            return
        if (first.until - data.day).days <= self.deadline_days:
            self._known_deadline = key
            self._emit(EVENT_DEADLINE, [e for e in data.monthly if e.until == first.until])

    async def async_set_deadline_days(self, days: int) -> None:
        """Set how many days before the deadline the reminder comes; 0 sends none."""
        self.deadline_days = min(max(days, 0), MAX_DEADLINE_DAYS)
        if self.data is not None:
            self._report_deadline(self.data)
        await self.async_save()
        self.async_update_listeners()

    # --- watchlist --------------------------------------------------------------------

    @property
    def watchlist(self) -> list[WatchItem]:
        """The watched games, in the order they were added."""
        return list(self._watch.values())

    def watch_item(self, item_id: str) -> WatchItem | None:
        """The entry of the watchlist with this id."""
        return self._watch.get(item_id)

    def watch_item_of(self, game: Game) -> WatchItem | None:
        """The entry of the watchlist that means this game."""
        if (item := self._watch.get(game.id)) is not None:
            return item
        keys = game.keys
        return next((i for i in self._watch.values() if not keys.isdisjoint(i.keys)), None)

    def watch_state(self, item: WatchItem) -> tuple[str, Entry | None]:
        """The status of a watched game, with its entry if it is known."""
        games = self._games()
        if (found := games.by_id.get(item.game_id)) is not None:
            return found
        return next(
            (games.by_key[key] for key in item.keys if key in games.by_key), (STATUS_GONE, None)
        )

    def sorted_watchlist(self) -> list[tuple[WatchItem, str, Entry | None]]:
        """The watched games: open ones first, announced ones by date, then the others."""
        rank = {STATUS_COMING: 0, STATUS_AVAILABLE: 1, STATUS_GONE: 2}
        rows = [(item, *self.watch_state(item)) for item in self._watch.values()]

        def key(row: tuple[WatchItem, str, Entry | None]) -> tuple[Any, ...]:
            item, status, entry = row
            due = (entry.date if status == STATUS_COMING else entry.until) if entry else None
            return (
                item.completed is not None,
                rank[status],
                due or date.max,
                item.title.casefold(),
            )

        return sorted(rows, key=key)

    def watch_attributes(self, item: WatchItem, status: str, entry: Entry | None) -> dict[str, Any]:
        """A watched game for the dashboard."""
        if entry is not None:
            data = self.attributes(entry)
        else:
            data = {
                "id": item.game_id,
                "title": item.title,
                "image": image_url(item.image, 300),
                "url": item.url,
                "platforms": [],
                "genres": [],
            }
        data.update(
            watch_id=item.game_id,
            status=status,
            completed=item.completed is not None,
            watched=True,
        )
        return {key: value for key, value in data.items() if value is not None}

    def _remember(self, item: WatchItem, status: str, entry: Entry | None) -> None:
        """Keep how a watched game stands, and what finds and shows it later."""
        item.status = status
        if entry is None:
            return
        item.title = entry.game.title
        item.image = entry.game.image or item.image
        item.url = entry.game.url(self.region) or item.url
        item.keys = sorted({*item.keys, *entry.game.keys})

    def _rename_watched(self, change: Changes) -> None:
        for old, new in change.renamed.items():
            if (item := self._watch.get(old)) is not None and new not in item.keys:
                item.keys.append(new.removeprefix("classics."))

    @callback
    def _report_watched(self) -> None:
        stages: dict[str, list[Entry]] = {
            STAGE_ARRIVED: [],
            STAGE_ANNOUNCED: [],
            STAGE_REMOVED: [],
        }
        for item in self._watch.values():
            before = item.status
            status, entry = self.watch_state(item)
            self._remember(item, status, entry)
            if status == before or item.completed is not None or self._quiet_watch:
                continue
            if status == STATUS_AVAILABLE and entry is not None:
                stages[STAGE_ARRIVED].append(entry)
            elif status == STATUS_COMING and entry is not None:
                stages[STAGE_ANNOUNCED].append(entry)
            elif before == STATUS_AVAILABLE:
                # A monthly game past its deadline is in no list; its entry says enough.
                stages[STAGE_REMOVED].append(entry or _gone_entry(item))
        for stage, entries in stages.items():
            self._emit(EVENT_WATCHLIST, entries, stage=stage)
        self._quiet_watch = False

    async def _async_watch_changed(self) -> None:
        await self.async_save()
        self.async_update_listeners()

    async def async_set_watch(self, game_id: str, enabled: bool) -> WatchItem | None:
        """Put a known game on the watchlist or take it off."""
        entry = self.entry_of(game_id)
        item = self._watch.get(game_id)
        if item is None and entry is not None:
            item = self.watch_item_of(entry.game)
        if not enabled:
            if item is not None:
                del self._watch[item.game_id]
                await self._async_watch_changed()
            return None
        if item is not None:
            return item
        if entry is None:
            raise WatchError("unknown_game")
        return await self._async_add(WatchItem(game_id, entry.game.title, dt_util.utcnow()))

    async def _async_add(self, item: WatchItem) -> WatchItem:
        if len(self._watch) >= MAX_ITEMS:
            raise WatchError("watchlist_full")
        item.keys = item.keys or [title_key(item.title)]
        self._remember(item, *self.watch_state(item))
        self._watch[item.game_id] = item
        await self._async_watch_changed()
        return item

    async def async_add_watch_by_title(self, title: str) -> WatchItem:
        """Put a typed title on the watchlist, also one PlayStation Plus does not have yet."""
        text = clean_text(title)
        key = title_key(text) if text else ""
        if text is None or not key:
            raise WatchError("no_title")
        games = {entry.game.id: entry.game for entry in self.entries()}
        found = find_games(text, games.values())
        if len(found) > 1:
            raise WatchError("ambiguous", [game.title for game in found[:5]])
        if found:
            item = await self.async_set_watch(found[0].id, True)
            if item is not None:
                return item
        existing = next((i for i in self._watch.values() if key in i.keys), None)
        return existing or await self._async_add(WatchItem(key, text, dt_util.utcnow()))

    async def async_complete_watch(self, item_id: str, completed: bool) -> None:
        """Tick a watched game off, or take it up again; ticked-off games send nothing."""
        item = self._watch.get(item_id)
        if item is None:
            raise WatchError("unknown_game")
        if (item.completed is not None) != completed:
            item.completed = dt_util.utcnow() if completed else None
            await self._async_watch_changed()

    async def async_remove_watch(self, item_ids: Iterable[str]) -> None:
        """Take games off the watchlist."""
        if any([self._watch.pop(item_id, None) is not None for item_id in item_ids]):
            await self._async_watch_changed()

    # --- diagnostics ------------------------------------------------------------------

    def diagnostics(self) -> dict[str, Any]:
        """How the sources answered, and counts."""
        library = self.library
        return {
            "region": self.region,
            "tier": self.tier,
            "errors": self.errors,
            "last_success": {k: v.isoformat() for k, v in self.last_success.items()},
            "catalogs": {name: len(games) for name, games in library.catalogs.items()},
            "without_genre": sum(
                not g.genres for games in library.catalogs.values() for g in games.values()
            ),
            "posts": [
                {
                    "url": post.url,
                    "start": post.start.isoformat() if post.start else None,
                    "end": post.end.isoformat() if post.end else None,
                    "games": len(post.games),
                    "without_date": sum(g.date is None for g in post.games),
                }
                for post in library.posts.values()
            ],
            "watchlist": len(self._watch),
            "deadline_days": self.deadline_days,
        }


def _gone_entry(item: WatchItem) -> Entry:
    return Entry(Game(id=item.game_id, title=item.title, image=item.image, link=item.url), "")


def _sorted(values: set[str] | None) -> list[str] | None:
    return None if values is None else sorted(values)


def _reason(error: BaseException) -> str:
    return str(error) or type(error).__name__
