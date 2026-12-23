"""Titles, and games made from the answers of the store and the feed."""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.playstation_plus.const import CATALOG_CLASSICS, CATALOG_GAMES
from custom_components.playstation_plus.genres import GENRES, genre_code, genre_label
from custom_components.playstation_plus.models import (
    Game,
    clean_title,
    game_id,
    image_url,
    parse_catalog,
    parse_feed,
    parse_media,
    plain_description,
    title_key,
)

from .common import load


@pytest.mark.parametrize(
    ("raw", "clean"),
    [
        ("Atomfall PS4™ & PS5™", "Atomfall"),
        ("Dying Light 2 Stay Human PS4&PS5 LV", "Dying Light 2 Stay Human"),
        ("GRIS | PS4 & PS5", "GRIS"),
        ("Hogwarts Legacy Version: PS5", "Hogwarts Legacy"),
        (
            "The Elder Scrolls V: Skyrim Special Edition - PS5 & PS4",
            "The Elder Scrolls V: Skyrim Special Edition",
        ),
        ("Expeditions: A MudRunner Game (PS4 & PS5)", "Expeditions: A MudRunner Game"),
        ("Insurgency: Sandstorm [PS4 & PS5]", "Insurgency: Sandstorm"),
        ("Fate/Samurai Remnant(PS4 & PS5)", "Fate/Samurai Remnant"),
        ("Dead Cells (PS4® & PS5®)", "Dead Cells"),
        ("Green Hell PS4 + PS5 Free Upgrade", "Green Hell"),
        ("Ghost of Tsushima DIRECTOR'S CUT (PlayStation Plus)", "Ghost of Tsushima DIRECTOR'S CUT"),
        ("Worms Armageddon [PS1 Emulation]", "Worms Armageddon"),
        ("Oddworld: New 'n' Tasty (PS4™)", "Oddworld: New 'n' Tasty"),
        ("Destiny 2: Legacy Collection (2025)", "Destiny 2: Legacy Collection (2025)"),
        ("Two\nlines \u202eand  spaces", "Two lines and spaces"),
        ("PS5", "PS5"),
    ],
)
def test_clean_title(raw: str, clean: str) -> None:
    """The platforms Sony adds go, real parts of a title stay."""
    assert clean_title(raw) == clean


@pytest.mark.parametrize(
    ("store", "announced"),
    [
        ("MotoGP™26", "MotoGP 26"),
        ("Tony Hawk's™ Pro Skater™ 3 + 4 - Cross-Gen Edition", "Tony Hawk’s Pro Skater 3+4"),
        ("The Lord of the Rings: Return to Moria™", "Lord of the Rings: Return to Moria"),
        (
            "Cricket 26 - The Official Game of the Ashes",
            "Cricket 26 – The Official Game of the Ashes",
        ),
        ("DEATH STRANDING 2: ON THE BEACH", "Death Stranding 2: On the Beach"),
    ],
)
def test_same_game(store: str, announced: str) -> None:
    """The store and the blog write titles differently."""
    assert title_key(store) == title_key(announced)


def test_different_games_stay_apart() -> None:
    """Parts of a series, and a classic with the title of a newer game."""
    assert title_key("Hotline Miami") != title_key("Hotline Miami 2: Wrong Number")
    assert game_id("MediEvil", CATALOG_GAMES) != game_id("MediEvil", CATALOG_CLASSICS)


def test_catalog_groups_products() -> None:
    """PS4 and PS5 products of one title are one game, with the first one's page."""
    games = parse_catalog(load("store_games"), CATALOG_GAMES)
    game = games["horizonforbiddenwest"]
    assert game.products == [
        "EP9000-PPSA01521_00-FORBIDDENWESTPS5",
        "EP9000-CUSA24705_00-FORBIDDENWESTPS4",
    ]
    assert game.platforms == ["PS5", "PS4"]
    assert game.price == "€59,99"
    assert game.image.startswith("https://image.api.playstation.com/")
    assert (
        game.url("de-DE")
        == "https://store.playstation.com/de-de/product/EP9000-PPSA01521_00-FORBIDDENWESTPS5"
    )
    positions = [g.position for g in games.values()]
    assert positions == sorted(positions)
    assert positions[0] == 0


def test_feed_fields() -> None:
    """The feed brings genres, age rating, release date and streaming."""
    games = parse_feed(load("feed_de")["plus-monthly-games-list"], "monthly")
    game = games["dragonballxenoverse2"]
    assert game.genres == ["fighting", "casual", "action"]
    assert game.age_rating == "USK 12"
    assert game.release_date is not None
    assert game.concept_id


def test_broken_rows_are_left_out() -> None:
    """Rows without a title or id, and values of the wrong type."""
    rows = [
        {},
        {"id": "EP1-X", "name": None},
        {"id": 5, "name": "Number"},
        {"id": "../../x", "name": "Path"},
        {"id": "EP0001-CUSA00001_00-X", "name": "™"},
        {
            "id": "EP0001-CUSA00002_00-X",
            "name": "Fine",
            "media": [{"role": "MASTER", "type": "IMAGE", "url": "https://evil.example/a.png"}],
            "price": "free",
            "platforms": "PS5",
        },
    ]
    games = parse_catalog(rows, CATALOG_GAMES)
    assert list(games) == ["fine"]
    assert games["fine"].image is None
    assert games["fine"].platforms == []


def test_game_survives_the_store() -> None:
    """Saving and restoring keeps the game; a broken one is an error, not a half game."""
    game = parse_catalog(load("store_games"), CATALOG_GAMES)["horizonforbiddenwest"]
    game.add_details(load("product"), load("rating"), date(2026, 12, 23))
    assert game.rating == 4.76
    assert game.rating_count == 82969
    assert Game.from_dict(game.to_dict()) == game
    with pytest.raises(ValueError, match="title"):
        Game.from_dict({"id": "x", "title": ""})
    assert Game.from_dict({"id": "x", "title": "X", "rating": "high", "url": 1}).rating is None


def test_images() -> None:
    """Sony's hosts scale with a parameter; other hosts are not shown."""
    assert image_url("https://image.api.playstation.com/a.png?w=9", 300) == (
        "https://image.api.playstation.com/a.png?w=300"
    )
    assert image_url("https://image.api.playstation.com.evil.example/a.png", 300) is None
    assert image_url("javascript:alert(1)", 300) is None


def test_description_is_plain_text() -> None:
    """Line breaks stay, tags and entities go."""
    assert plain_description("A<br/><br/>B &amp; <b>C</b><script>x</script>") == "A\n\nB & Cx"
    media = parse_media(load("product"))
    assert media.description == "Erste Zeile.\n\nZweite & dritte Zeile."
    assert all(s.startswith("https://image.api.playstation.com/") for s in media.screenshots)
    assert parse_media({"concept": None, "media": "x"}).screenshots == []


def test_genres() -> None:
    """Every language names the same codes, and names lead back to codes."""
    assert len({frozenset(names) for names in GENRES.values()}) == 1
    assert genre_code("Rollenspiel") == "role_playing_games"
    assert genre_code("Unbekannt") == "Unbekannt"
    assert genre_label("racing", "de") == "Rennspiel"
    assert genre_label("racing", "pt-BR") == "Racing"
    assert genre_label("new_code", "de") == "New code"


@pytest.mark.parametrize(
    "tail", [") ![x](https://evil.example/x", " 1w, https://evil.example/x", "\n", '"', "<b>"]
)
def test_addresses_stay_addresses(tail: str) -> None:
    """A link or picture cannot end early in Markdown, a srcset or HTML."""
    game = Game(
        id="x",
        title="X",
        link=f"https://blog.playstation.com/a{tail}",
        image=f"https://image.api.playstation.com/a.png{tail}",
    )
    assert game.link is None
    assert game.image is None


@pytest.mark.parametrize(
    ("sony", "shown"),
    [
        ("USK Everyone", "USK 0"),
        ("USK Restricted", "USK 18"),
        ("USK 16", "USK 16"),
        ("PEGI 12+", "PEGI 12"),
        ("ESRB Everyone 10+", "ESRB Everyone 10+"),
        ("", None),
    ],
)
def test_age_ratings(sony: str, shown: str | None) -> None:
    """One name for each rating, so the search has no filter twice."""
    assert Game(id="x", title="X", age_rating=sony).age_rating == shown
