"""Reads the announcements of the PlayStation Blog: the only place where Sony names dates.

Two kinds of posts matter: "PlayStation Plus Game Catalog for <month>" names the games of the
Game Catalog with the days they arrive, "PlayStation Plus Monthly Games for <month>" the games
to claim and until when. Both are prose, so the parser holds on to what all posts share: a
line "<title> | PS5, PS4" per game, a picture before it, and sentences with a month and a day.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from typing import Any

from homeassistant.util import dt as dt_util

from .const import CATALOG_CLASSICS, CATALOG_GAMES, CATALOG_MONTHLY
from .models import clean_title, game_id, parse_day, safe_image, title_key

MAX_LENGTH = 5_000_000
MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_ITEM_RE = re.compile(r"<item>(.*?)</item>", re.DOTALL)
_BODY_RE = re.compile(r"<content:encoded>\s*<!\[CDATA\[(.*?)\]\]>", re.DOTALL)
_KIND_RE = re.compile(r"PlayStation Plus (Game Catalog|Monthly Games) for \w+", re.IGNORECASE)
_DAY = (
    rf"(?:(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,?\s+)?(?:{'|'.join(MONTHS)})\s+\d{{1,2}}"
    r"(?:st|nd|rd|th)?\b(?:,?\s+20\d\d)?"
)
_DAY_RE = re.compile(rf"({'|'.join(MONTHS)})\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+(20\d\d))?")
# "Astro Bot | PS5", "Nine Sols| PS5, PS4", also with the description right behind it.
_GAME_RE = re.compile(r"^(.{1,150}?)\s*\|\s*(PS[45](?:\s*[,/&]\s*PS[45])*)")
_ARRIVES_RE = re.compile(rf"\bavailable\b.{{0,80}}?({_DAY})", re.IGNORECASE)
_TODAY_RE = re.compile(r"\bavailable\b(?:\s+\w+)?\s+today\b", re.IGNORECASE)
_SPAN_RE = re.compile(rf"\bfrom\s+({_DAY})(?:\s+(?:to|until|till|through)\s+({_DAY}))?")
_UNTIL_RE = re.compile(rf"\b(?:until|through)\s+({_DAY})")
_LAST_CHANCE_RE = re.compile(rf"\bhave until\s+({_DAY}),?\s+to\s+(?:add|download|claim)")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
# Headings of a post that are no games, for the posts that leave the platforms out.
_NO_GAME_RE = re.compile(r"download the image|last chance|playstation|\bpack\b", re.IGNORECASE)


@dataclass(slots=True)
class Announced:
    """One game of a post."""

    title: str
    catalog: str
    platforms: list[str] = field(default_factory=list)
    date: date | None = None
    until: date | None = None
    image: str | None = None

    @property
    def id(self) -> str:
        """The id the game has in the catalog when its title is the same there."""
        return game_id(self.title, self.catalog)

    @property
    def key(self) -> str:
        """Its title as it is compared."""
        return title_key(self.title)


@dataclass(slots=True)
class Post:
    """One post: the games of a month."""

    kind: str
    published: date
    url: str
    games: list[Announced] = field(default_factory=list)
    # Monthly games: from and until when they can be claimed, and the end of the ones before.
    start: date | None = None
    end: date | None = None
    previous_end: date | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize for the store."""
        return {
            "kind": self.kind,
            "published": self.published.isoformat(),
            "url": self.url,
            "start": _iso(self.start),
            "end": _iso(self.end),
            "previous_end": _iso(self.previous_end),
            "games": [
                {
                    "title": g.title,
                    "catalog": g.catalog,
                    "platforms": g.platforms,
                    "date": _iso(g.date),
                    "until": _iso(g.until),
                    "image": g.image,
                }
                for g in self.games
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Post:
        """Restore a post the store saved."""
        published = parse_day(data["published"])
        if published is None:
            raise ValueError("A post needs its day")
        return cls(
            kind=str(data["kind"]),
            published=published,
            url=str(data["url"]),
            start=parse_day(data.get("start")),
            end=parse_day(data.get("end")),
            previous_end=parse_day(data.get("previous_end")),
            games=[
                Announced(
                    title=str(g["title"]),
                    catalog=str(g["catalog"]),
                    platforms=[str(p) for p in g.get("platforms") or []],
                    date=parse_day(g.get("date")),
                    until=parse_day(g.get("until")),
                    image=safe_image(g.get("image")),
                )
                for g in data["games"]
            ],
        )


def _iso(value: date | None) -> str | None:
    return value.isoformat() if value else None


class _Blocks(HTMLParser):
    """The pictures, headings and paragraphs of a post, in order."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str]] = []
        self._tag: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "img":
            self.blocks.append(("img", dict(attrs).get("src") or ""))
        elif tag == "br":
            self._text.append("\n")
        elif tag == "p" or re.fullmatch(r"h[1-6]", tag):
            self._end()
            self._tag = "p" if tag == "p" else "h"

    def handle_endtag(self, tag: str) -> None:
        if tag == "p" or re.fullmatch(r"h[1-6]", tag):
            self._end()

    def handle_data(self, data: str) -> None:
        if self._tag:
            self._text.append(data)

    def _end(self) -> None:
        text = "\n".join(
            line for raw in "".join(self._text).split("\n") if (line := " ".join(raw.split()))
        )
        if self._tag and text:
            self.blocks.append((self._tag, text))
        self._tag, self._text = None, []


def _day(text: str, published: date) -> date | None:
    """The day a sentence names; the year follows from the day of the post."""
    match = _DAY_RE.search(text)
    if match is None:
        return None
    month, day = MONTHS.index(match[1]) + 1, int(match[2])
    year = int(match[3]) if match[3] else published.year
    try:
        found = date(year, month, day)
        if not match[3] and found < published - timedelta(days=90):
            found = date(year + 1, month, day)
    except ValueError:
        return None
    return found


def _arrival(text: str, published: date) -> date | None:
    """When a sentence says a game becomes available; the first country counts."""
    if match := _ARRIVES_RE.search(text):
        return _day(match[1], published)
    return published if _TODAY_RE.search(text) else None


def _about(text: str, game: Announced) -> bool:
    """True for a paragraph that starts with the game's title, or goes on after it."""
    return title_key(text).startswith(game.key) or text.lower().startswith("will be available")


def parse_post(title: str, link: str, published: date, body: str) -> Post | None:
    """Read one post; None when it is not about the games of a month."""
    kind_match = _KIND_RE.search(title)
    if kind_match is None:
        return None
    monthly = kind_match[1].lower() == "monthly games"
    post = Post(CATALOG_MONTHLY if monthly else CATALOG_GAMES, published, link)
    parser = _Blocks()
    parser.feed(body)
    parser.close()

    catalog = post.kind
    picture: str | None = None
    current: Announced | None = None
    default: date | None = None
    # Headings with a picture before them, in case no line names the platforms.
    headings: list[Announced] = []
    for tag, text in parser.blocks:
        if tag == "img":
            picture = safe_image(text) or picture
            continue
        line = text.split("\n", 1)[0]
        if match := _GAME_RE.match(line):
            name = clean_title(match[1].rstrip("* "))
            if name and title_key(name):
                current = Announced(name, catalog, re.findall(r"PS[45]", match[2]), image=picture)
                post.games.append(current)
            picture = None
            continue
        if tag == "h":
            if "download the image" in line.lower():
                continue
            if not monthly and re.fullmatch(r"PlayStation Plus Premium\W*", line):
                catalog = CATALOG_CLASSICS
            elif monthly and picture and not _NO_GAME_RE.search(line):
                name = clean_title(line)
                if name and title_key(name):
                    headings.append(Announced(name, catalog, image=picture))
            current = None
            picture = None
            continue
        if monthly and (match := _LAST_CHANCE_RE.search(text)):
            post.previous_end = _day(match[1], published)
        elif current is not None:
            if _about(text, current):
                if monthly and (match := _UNTIL_RE.search(text)):
                    current.until = _day(match[1], published)
                elif not monthly:
                    current.date = _arrival(text, published) or current.date
        elif not post.games and not headings:
            for sentence in _SENTENCE_RE.split(text.replace("\n", " ")):
                if monthly:
                    if post.start is None and (match := _SPAN_RE.search(sentence)):
                        post.start = _day(match[1], published)
                        post.end = _day(match[2], published) if match[2] else None
                elif _ARRIVES_RE.search(sentence):
                    default = _arrival(sentence, published)
    if not post.games:
        post.games = headings
    for game in post.games:
        game.date = post.start if monthly else game.date or default
    return post if post.games else None


def parse_blog(text: str) -> list[Post]:
    """The posts of a blog feed that announce games, newest first."""
    posts: list[Post] = []
    for item in _ITEM_RE.findall(text[:MAX_LENGTH]):
        title = re.search(r"<title>(.*?)</title>", item, re.DOTALL)
        link = re.search(r"<link>\s*(https://blog\.playstation\.com/[^<\s]*)", item)
        day = re.search(r"<pubDate>(.*?)</pubDate>", item)
        body = _BODY_RE.search(item)
        if not (title and link and day and body):
            continue
        try:
            published = dt_util.as_local(parsedate_to_datetime(day[1].strip())).date()
        except ValueError:
            continue
        post = parse_post(html.unescape(title[1]), html.unescape(link[1]), published, body[1])
        if post is not None:
            posts.append(post)
    return sorted(posts, key=lambda post: post.published, reverse=True)


# --- the rhythm of the monthly games -----------------------------------------------------


def first_tuesday(year: int, month: int) -> date:
    """The day the monthly games change."""
    first = date(year, month, 1)
    return first + timedelta(days=(1 - first.weekday()) % 7)


def period_start(day: date) -> date:
    """The first Tuesday that began the period of a day."""
    start = first_tuesday(day.year, day.month)
    if start > day:
        before = day.replace(day=1) - timedelta(days=1)
        start = first_tuesday(before.year, before.month)
    return start


def period_end(day: date) -> date:
    """The last day to claim the monthly games of a day: before the next first Tuesday."""
    start = period_start(day)
    after = (start.replace(day=1) + timedelta(days=32)).replace(day=1)
    return first_tuesday(after.year, after.month) - timedelta(days=1)
