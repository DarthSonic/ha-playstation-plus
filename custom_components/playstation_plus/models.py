"""Data model of a PlayStation Plus game, made from the answers of the store and the feed."""

from __future__ import annotations

import html
import math
import re
import unicodedata
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from datetime import date
from functools import lru_cache
from typing import Any
from urllib.parse import quote

from homeassistant.util import dt as dt_util

from .const import CATALOG_CLASSICS
from .genres import genre_code

# Control characters and the marks that turn the direction of text: a title goes into
# attributes, notifications and calendars on one line.
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]+")
_MARKS_RE = re.compile(r"[™®©]")
_NON_WORD_RE = re.compile(r"[\W_]+")
_TAG_RE = re.compile(r"<[^>]*>")
_BREAK_RE = re.compile(r"<\s*(?:br|/p|/li)\s*/?\s*>", re.IGNORECASE)
_PRODUCT_RE = re.compile(r"[A-Za-z0-9_-]{5,80}")
_URL_RE = re.compile(r"https://[^\s()\[\]<>\"'\\]+")
_PEGI_RE = re.compile(r"^(PEGI \d+)\+$")
# Sony's pictures of these ratings are named usk_0_everyone and usk_18_restricted.
AGE_RATINGS = {"USK Everyone": "USK 0", "USK Restricted": "USK 18"}
# What Sony adds to a title for the store: "PS4™ & PS5™", "(PS5)", "Version: PS4",
# "| PS4 & PS5", "(PlayStation Plus)", "[PS1 Emulation]".
_SUFFIX_RE = re.compile(
    r"[\s\-–|:(\[]*(?:"
    r"\b(?:Version:?\s*)?PS[45][™®]?(?:\s*[&+/,]\s*PS[45][™®]?)*[)\]]?(?:\s+(?:Free Upgrade|LV))?"
    r"|[(\[]\s*(?:PlayStation Plus|PS[12] Emulation)\s*[)\]]"
    r")\s*$",
    re.IGNORECASE,
)
# Editions the blog names and the store does not, or the other way round.
_EDITION_RE = re.compile(r"\W+(?:cross\W?gen|standard)\s+(?:edition|bundle)\s*$", re.IGNORECASE)

# The longest texts kept; the real ones are far shorter.
TITLE_MAX = 150
NAME_MAX = 150
SHORT_MAX = 50
GENRES_MAX = 10
DESCRIPTION_MAX = 5000
SCREENSHOTS_MAX = 12

# The hosts whose pictures the dashboard shows, and that scale them with "?w=".
IMAGE_HOSTS = ("https://image.api.playstation.com/", "https://blog.playstation.com/")
STORE_PAGE = "https://store.playstation.com"
PLATFORMS = ("PS5", "PS4")


# --- texts -------------------------------------------------------------------------------


def clean_text(value: Any, limit: int = TITLE_MAX) -> str | None:
    """A text of Sony on one line: no control characters, single spaces, cut at limit."""
    if not isinstance(value, str):
        return None
    text = " ".join(_CONTROL_RE.sub(" ", value).split())
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text or None


def clean_title(value: Any) -> str | None:
    """A title without the platforms and notes the store adds to it."""
    text = clean_text(value)
    if text is None:
        return None
    return _SUFFIX_RE.sub("", text).strip() or text


def normalize_title(title: str) -> str:
    """A title as people type it: no trademark signs, case or punctuation."""
    text = unicodedata.normalize("NFKC", _MARKS_RE.sub("", title)).casefold()
    return _NON_WORD_RE.sub(" ", text).strip()


@lru_cache(maxsize=4096)
def title_key(title: str) -> str:
    """What makes two products, or a product and an announcement, the same game."""
    text = _EDITION_RE.sub("", _SUFFIX_RE.sub("", title)) or title
    return normalize_title(text).removeprefix("the ").replace(" ", "")


def game_id(title: str, catalog: str) -> str:
    """The id of a game: its title, since Sony sells one game as several products.

    A classic has its own: some share the title of a newer game (MediEvil).
    """
    key = title_key(title)
    return f"classics.{key}" if catalog == CATALOG_CLASSICS else key


def plain_description(value: Any) -> str | None:
    """A description of the store as plain text with line breaks."""
    if not isinstance(value, str):
        return None
    text = html.unescape(_TAG_RE.sub("", _BREAK_RE.sub("\n", value)))
    lines = [" ".join(_CONTROL_RE.sub(" ", line).split()) for line in text.splitlines()]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if len(text) > DESCRIPTION_MAX:
        text = text[: DESCRIPTION_MAX - 1].rstrip() + "…"
    return text or None


# --- values ------------------------------------------------------------------------------


def clean_age_rating(value: Any) -> str | None:
    """An age rating; Sony has two names for some of them."""
    text = clean_text(value, SHORT_MAX)
    return AGE_RATINGS.get(text, _PEGI_RE.sub(r"\1", text)) if text else None


def safe_url(url: Any) -> str | None:
    """An https address that stays one in HTML, in a srcset and in Markdown."""
    return url if isinstance(url, str) and _URL_RE.fullmatch(url) else None


def safe_image(url: Any) -> str | None:
    """A picture on one of Sony's image hosts, without its parameters."""
    if (url := safe_url(url)) is None or not url.startswith(IMAGE_HOSTS):
        return None
    return url.split("?", 1)[0]


def image_url(url: str | None, width: int) -> str | None:
    """A picture scaled by Sony's image service."""
    base = safe_image(url)
    return f"{base}?w={width}" if base else None


def parse_day(value: Any) -> date | None:
    """The day of a date or a time, in Home Assistant's time zone."""
    if not isinstance(value, str) or not value:
        return None
    if len(value) == 10:
        return dt_util.parse_date(value)
    moment = dt_util.parse_datetime(value)
    return dt_util.as_local(moment).date() if moment is not None else None


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if math.isfinite(value) else None


def _platforms(value: Any) -> list[str]:
    items = value if isinstance(value, list) else []
    return [p for p in PLATFORMS if p in items]


def _strings(value: Any, limit: int = SHORT_MAX) -> list[str]:
    result: list[str] = []
    for item in value if isinstance(value, list) else []:
        text = clean_text(item, limit)
        if text and text not in result:
            result.append(text)
    return result


@dataclass(slots=True)
class Game:
    """One game of PlayStation Plus, with all products Sony sells it as."""

    id: str
    title: str
    products: list[str] = field(default_factory=list)
    concept_id: int | None = None
    # The page of an announced game that is not in the store list yet.
    link: str | None = None
    platforms: list[str] = field(default_factory=list)
    image: str | None = None
    hero: str | None = None
    # Codes of genres.py, or a genre as the store writes it.
    genres: list[str] = field(default_factory=list)
    age_rating: str | None = None
    release_date: date | None = None
    price: str | None = None
    streaming: bool | None = None
    publisher: str | None = None
    rating: float | None = None
    rating_count: int | None = None
    # When it came to PlayStation Plus; None for games that were there before.
    added: date | None = None
    # Its place in Sony's list, the newest first.
    position: int = 0
    # Keys of its English titles, by which the blog names it.
    aliases: list[str] = field(default_factory=list)
    # When the details of the product page were read.
    detailed: date | None = None

    def __post_init__(self) -> None:
        """Only values of the right type, whether parsed or restored from the store file."""
        title = clean_title(self.title)
        if not title or not isinstance(self.id, str) or not self.id:
            raise ValueError("A game needs an id and a title")
        self.title = title
        self.products = [
            p for p in self.products or [] if isinstance(p, str) and _PRODUCT_RE.fullmatch(p)
        ]
        if isinstance(self.concept_id, bool) or not isinstance(self.concept_id, int):
            self.concept_id = None
        self.link = safe_url(self.link)
        self.platforms = _platforms(self.platforms)
        self.image = safe_image(self.image)
        self.hero = safe_image(self.hero)
        self.genres = _strings(self.genres)[:GENRES_MAX]
        self.age_rating = clean_age_rating(self.age_rating)
        self.price = clean_text(self.price, SHORT_MAX)
        self.publisher = clean_text(self.publisher, NAME_MAX)
        self.streaming = self.streaming if isinstance(self.streaming, bool) else None
        rating = _number(self.rating)
        self.rating = float(rating) if rating is not None and 0 < rating <= 5 else None
        count = _number(self.rating_count)
        self.rating_count = int(count) if count is not None else None
        self.position = self.position if isinstance(self.position, int) else 0
        self.aliases = _strings(self.aliases, TITLE_MAX)

    @property
    def keys(self) -> set[str]:
        """The titles by which an announcement can mean this game."""
        return {title_key(self.title), *self.aliases}

    def url(self, region: str) -> str | None:
        """Its page in the PlayStation Store, or the announcement."""
        base = f"{STORE_PAGE}/{region.lower()}"
        if self.products:
            return f"{base}/product/{quote(self.products[0])}"
        if self.concept_id is not None:
            return f"{base}/concept/{self.concept_id}"
        return self.link

    def add_feed(self, row: dict[str, Any]) -> None:
        """Take over what only the feed of playstation.com knows."""
        concept = row.get("conceptId")
        if isinstance(concept, int) and not isinstance(concept, bool):
            self.concept_id = concept
        if codes := feed_genres(row):
            self.genres = codes
        rating = row.get("ageRating")
        if isinstance(rating, dict) and (text := clean_age_rating(rating.get("description"))):
            self.age_rating = text
        self.release_date = parse_day(row.get("releaseDate")) or self.release_date
        if isinstance(row.get("streamingSupported"), bool):
            self.streaming = row["streamingSupported"]

    def add_details(self, product: dict[str, Any], rating: dict[str, Any], today: date) -> None:
        """Take over the product page and the star rating."""
        self.publisher = clean_text(product.get("publisherName"), NAME_MAX) or self.publisher
        self.release_date = parse_day(product.get("releaseDate")) or self.release_date
        if not self.genres:
            self.genres = product_genres(product)
        content = product.get("contentRating")
        if not self.age_rating and isinstance(content, dict):
            self.age_rating = clean_age_rating(content.get("description"))
        value = _number(rating.get("averageRating"))
        count = _number(rating.get("totalRatingsCount"))
        if value and count and 0 < value <= 5:
            self.rating, self.rating_count = float(value), int(count)
        self.detailed = today

    def keep_from(self, old: Game) -> None:
        """Keep what an earlier update knew and the new rows do not say."""
        self.added = old.added
        self.detailed = old.detailed
        self.publisher = self.publisher or old.publisher
        self.rating = self.rating if self.rating is not None else old.rating
        self.rating_count = self.rating_count if self.rating_count is not None else old.rating_count
        self.concept_id = self.concept_id if self.concept_id is not None else old.concept_id
        self.genres = self.genres or old.genres
        self.age_rating = self.age_rating or old.age_rating
        self.release_date = self.release_date or old.release_date
        self.streaming = self.streaming if self.streaming is not None else old.streaming
        self.aliases = self.aliases or old.aliases

    def to_dict(self) -> dict[str, Any]:
        """Serialize for the integration's store; empty values are left out."""
        data = {k: v for k, v in asdict(self).items() if v is not None and v != []}
        for key in ("release_date", "added", "detailed"):
            if key in data:
                data[key] = data[key].isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Game:
        """Restore a game the store saved."""
        values = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        for key in ("release_date", "added", "detailed"):
            values[key] = parse_day(values.get(key))
        return cls(**values)


# --- parsing -----------------------------------------------------------------------------


def feed_genres(row: dict[str, Any]) -> list[str]:
    """The genre codes of a feed row, each once, in lower case."""
    codes = [g.lower() for g in row.get("genre") or [] if isinstance(g, str)]
    return list(dict.fromkeys(codes))[:GENRES_MAX]


def product_genres(product: dict[str, Any]) -> list[str]:
    """The genres of a product page, as codes where the name is known."""
    names = [
        name
        for item in product.get("combinedLocalizedGenres") or []
        if isinstance(item, dict) and (name := clean_text(item.get("value"), SHORT_MAX))
    ]
    return list(dict.fromkeys(genre_code(name) for name in names))[:GENRES_MAX]


def _picture(media: Any, *roles: str) -> str | None:
    found = {
        item["role"]: item.get("url")
        for item in reversed(media if isinstance(media, list) else [])
        if isinstance(item, dict) and item.get("type") == "IMAGE" and item.get("role")
    }
    return next((url for role in roles if (url := safe_image(found.get(role)))), None)


def parse_catalog(rows: Iterable[dict[str, Any]], catalog: str) -> dict[str, Game]:
    """The games of a store list by id; products of the same game become one."""
    games: dict[str, Game] = {}
    for position, row in enumerate(rows):
        title = clean_title(row.get("name"))
        product = row.get("id")
        if not title or not isinstance(product, str) or not _PRODUCT_RE.fullmatch(product):
            continue
        key = game_id(title, catalog)
        if not key.removeprefix("classics."):
            continue
        platforms = _platforms(row.get("platforms"))
        if (game := games.get(key)) is not None:
            if product not in game.products:
                game.products.append(product)
            game.platforms = _platforms([*game.platforms, *platforms])
            continue
        price = row.get("price")
        media = row.get("media")
        games[key] = Game(
            id=key,
            title=title,
            products=[product],
            platforms=platforms,
            image=_picture(media, "MASTER", "GAMEHUB_COVER_ART"),
            hero=_picture(media, "GAMEHUB_COVER_ART", "SIXTEEN_BY_NINE_BANNER", "BACKGROUND"),
            price=price.get("basePrice") if isinstance(price, dict) else None,
            position=position,
        )
    return games


def parse_feed(rows: Iterable[dict[str, Any]], catalog: str) -> dict[str, Game]:
    """The games of a feed list by id."""
    games: dict[str, Game] = {}
    for position, row in enumerate(rows):
        title = clean_title(row.get("name"))
        if not title or not title_key(title):
            continue
        key = game_id(title, catalog)
        product = row.get("productId")
        platforms = _platforms(row.get("device"))
        if (game := games.get(key)) is not None:
            if isinstance(product, str) and product not in game.products:
                game.products.append(product)
            game.platforms = _platforms([*game.platforms, *platforms])
            continue
        game = games[key] = Game(
            id=key,
            title=title,
            products=[product],
            platforms=platforms,
            image=row.get("imageUrl"),
            position=position,
        )
        game.add_feed(row)
    return games


@dataclass(slots=True)
class GameMedia:
    """What a dashboard shows when a game is opened."""

    description: str | None = None
    screenshots: list[str] = field(default_factory=list)
    players: str | None = None


def parse_media(product: dict[str, Any]) -> GameMedia:
    """Description, screenshots and number of players of a product page."""
    concept = product.get("concept") if isinstance(product.get("concept"), dict) else {}
    texts: dict[str, Any] = {}
    for source in (concept, product):
        for item in source.get("descriptions") or []:
            if isinstance(item, dict) and item.get("value"):
                texts[str(item.get("type"))] = item["value"]
    shots: list[str] = []
    for source in (product, concept):
        for item in source.get("media") or []:
            if isinstance(item, dict) and item.get("role") == "SCREENSHOT":
                url = safe_image(item.get("url"))
                if url and url not in shots:
                    shots.append(url)
    players = next(
        (
            clean_text(str(item.get("value")), SHORT_MAX)
            for item in product.get("compatibilityNotices") or []
            if isinstance(item, dict) and item.get("type") == "NO_OF_PLAYERS"
        ),
        None,
    )
    return GameMedia(
        description=plain_description(texts.get("LONG") or texts.get("SHORT")),
        screenshots=shots[:SCREENSHOTS_MAX],
        players=players,
    )
