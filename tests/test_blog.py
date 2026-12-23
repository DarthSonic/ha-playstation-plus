"""The blog parser, on every post of March to December 2026."""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.playstation_plus.blog import (
    Post,
    first_tuesday,
    parse_blog,
    parse_post,
    period_end,
    period_start,
)
from custom_components.playstation_plus.const import (
    CATALOG_CLASSICS,
    CATALOG_GAMES,
    CATALOG_MONTHLY,
)

from .common import blog

GAMES_TITLE = "PlayStation Plus Game Catalog for December: Astro Bot and more"
MONTHLY_TITLE = "PlayStation Plus Monthly Games for December: Some Game"
LINK = "https://blog.playstation.com/post/"


@pytest.fixture(scope="module")
def posts() -> list[Post]:
    """All captured posts."""
    return parse_blog(blog())


def post_of(posts: list[Post], kind: str, month: int) -> Post:
    """The post about a month's games."""
    return next(p for p in posts if p.kind == kind and p.games[0].date.month == month)


def test_every_post_and_game_has_what_is_needed(posts: list[Post]) -> None:
    """Nineteen posts; every game has a day and a picture, none is a heading."""
    assert len(posts) == 19
    for post in posts:
        assert len(post.games) >= 3
        for game in post.games:
            assert game.date is not None, game.title
            assert game.image, game.title
            assert "PlayStation" not in game.title
            assert "|" not in game.title
            assert not game.title.endswith("*")


def test_december_catalog(posts: list[Post]) -> None:
    """The day of the lineup, and the games with a day of their own."""
    post = post_of(posts, CATALOG_GAMES, 12)
    assert [(g.title, g.catalog, g.date.day, g.platforms) for g in post.games] == [
        ("Astro Bot", CATALOG_GAMES, 15, ["PS5"]),
        ("Mass Effect Legendary Edition", CATALOG_GAMES, 15, ["PS4"]),
        ("Dynasty Warriors: Origins", CATALOG_GAMES, 15, ["PS5"]),
        ("LEGO Party!", CATALOG_GAMES, 22, ["PS5", "PS4"]),
        ("Marvel Cosmic Invasion", CATALOG_GAMES, 22, ["PS5", "PS4"]),
        ("The Alters", CATALOG_GAMES, 9, ["PS5"]),
        ("Tales of the Shire: A The Lord of The Rings Game", CATALOG_GAMES, 22, ["PS5"]),
        ("Ratchet & Clank", CATALOG_CLASSICS, 15, ["PS5", "PS4"]),
        ("Tetris Forever", CATALOG_CLASSICS, 15, ["PS5", "PS4"]),
    ]


def test_monthly_deadlines(posts: list[Post]) -> None:
    """From and until when the games can be claimed, over the turn of the year."""
    december = post_of(posts, CATALOG_MONTHLY, 12)
    assert (december.start, december.end) == (date(2026, 12, 1), date(2027, 1, 4))
    assert december.previous_end == date(2026, 11, 30)
    assert len(december.games) == 3


def test_monthly_post_without_platforms(posts: list[Post]) -> None:
    """April names its games in headings only."""
    april = post_of(posts, CATALOG_MONTHLY, 4)
    assert [g.title for g in april.games] == [
        "Lords of the Fallen",
        "Tomb Raider I-III Remastered",
        "Sword Art Online Fractured Daydream",
    ]


def test_game_with_its_own_deadline(posts: list[Post]) -> None:
    """In June one game of the month before stayed two weeks longer."""
    june = post_of(posts, CATALOG_MONTHLY, 6)
    until = {g.title: g.until for g in june.games if g.until}
    assert until == {"EA Sports FC 26": date(2026, 6, 16)}


def test_rule_fits_every_deadline_sony_named(posts: list[Post]) -> None:
    """The estimate is the day before the next first Tuesday."""
    named = [p for p in posts if p.kind == CATALOG_MONTHLY and p.end is not None]
    assert len(named) == 8
    for post in named:
        assert period_end(post.start) == post.end
        assert period_start(post.start) == post.start


def test_first_tuesday() -> None:
    """Also when the month begins with one."""
    assert first_tuesday(2026, 12) == date(2026, 12, 1)
    assert first_tuesday(2027, 1) == date(2027, 1, 5)
    assert period_start(date(2027, 1, 4)) == date(2026, 12, 1)


def test_posts_survive_the_store(posts: list[Post]) -> None:
    """Saving and restoring keeps everything."""
    assert [Post.from_dict(p.to_dict()) for p in posts] == posts


def test_january_dates_belong_to_the_next_year() -> None:
    """A post of December that names a day in January."""
    body = (
        "<p>The full lineup will be available to play January 19.</p>"
        "<h2>First Game| PS5, PS4In this game you play.</h2>"
    )
    post = parse_post(GAMES_TITLE, LINK, date(2026, 12, 30), body)
    assert [(g.title, g.date) for g in post.games] == [("First Game", date(2027, 1, 19))]


def test_other_posts_and_broken_feeds() -> None:
    """Other posts are skipped, and broken input gives nothing instead of an error."""
    assert parse_post("PlayStation Plus is on sale", LINK, date(2026, 12, 1), "<p>x</p>") is None
    assert parse_post(MONTHLY_TITLE, LINK, date(2026, 12, 1), "<p>No games here</p>") is None
    assert parse_blog("") == []
    assert parse_blog("<item><title>x</title></item><item>") == []
    broken = blog().replace("+0000</pubDate>", "never</pubDate>").replace("2026", "x")
    assert parse_blog(broken) == []


def test_links_and_pictures_of_other_hosts_are_dropped() -> None:
    """Only addresses of the blog are taken over."""
    body = '<img src="https://evil.example/x.jpg"><h2>Some Game | PS5</h2>'
    post = parse_post(MONTHLY_TITLE, LINK, date(2026, 12, 1), body)
    assert post.games[0].image is None
    assert (
        parse_blog(blog().replace("https://blog.playstation.com/2026", "https://e.example")) == []
    )
