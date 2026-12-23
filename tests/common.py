"""Fixtures and helpers of this project's tests (loaded as a plugin by tests/conftest.py).

The answers in tests/fixtures/ are trimmed captures of the live sources of 2026-12-23
(scripts/capture_fixtures.py), so the tests run on that day.
"""

from __future__ import annotations

import copy
import json
from collections.abc import Generator
from functools import cache
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import (
    STORE_CLASSICS,
    STORE_GAMES,
    PlaystationPlusClient,
    PlaystationPlusError,
)
from custom_components.playstation_plus.const import (
    CONF_DASHBOARD,
    CONF_REGION,
    CONF_SCAN_INTERVAL,
    CONF_TIER,
    CONF_WINDOW_WEEKS,
    DOMAIN,
    TIER_PREMIUM,
)

FIXTURES = Path(__file__).parent / "fixtures"
# Noon in every time zone the tests use.
NOW = "2026-12-23 12:00:00+00:00"


@cache
def _read(name: str) -> str:
    return (FIXTURES / name).read_text("utf-8")


def load(name: str) -> Any:
    """A captured answer, as a copy of its own."""
    return json.loads(_read(f"{name}.json"))


def blog() -> str:
    """The captured posts of the blog, March to December 2026."""
    return _read("blog.xml")


class FakeSony:
    """Answers in place of the client; change the lists, or put an error in their place."""

    def __init__(self) -> None:
        """Start with the captured answers."""
        self.catalogs: dict[str, Any] = {
            STORE_GAMES: load("store_games"),
            STORE_CLASSICS: load("store_classics"),
        }
        german, english = load("feed_de"), load("feed_en")
        self.feeds: dict[tuple[str, str], Any] = {
            **{("de-DE", name): rows for name, rows in german.items()},
            **{("en-US", name): rows for name, rows in english.items()},
        }
        self.blog: Any = blog()
        self.product: Any = load("product")
        self.rating: Any = load("rating")
        self.calls: list[tuple[str, str]] = []

    def fail(self, error: Exception | None = None) -> None:
        """Let every source fail."""
        error = error or PlaystationPlusError("down")
        self.catalogs = dict.fromkeys(self.catalogs, error)
        self.feeds = dict.fromkeys(self.feeds, error)
        self.blog = self.product = self.rating = error

    @staticmethod
    def _answer(value: Any) -> Any:
        if isinstance(value, Exception):
            raise value
        return copy.deepcopy(value)

    async def catalog(self, client: PlaystationPlusClient, category: str) -> Any:
        """A store list."""
        self.calls.append(("catalog", category))
        return self._answer(self.catalogs[category])

    async def feed(self, client: PlaystationPlusClient, name: str, region: str | None = None):
        """A list of playstation.com."""
        self.calls.append(("feed", name))
        return self._answer(self.feeds.get((region or client.region, name), []))

    async def posts(self, client: PlaystationPlusClient, page: int = 1) -> Any:
        """A page of the blog; all captured posts are on the first."""
        self.calls.append(("blog", str(page)))
        return self._answer(self.blog if page == 1 or isinstance(self.blog, Exception) else "")

    async def get_product(self, client: PlaystationPlusClient, product_id: str) -> Any:
        """A product page."""
        self.calls.append(("product", product_id))
        return self._answer(self.product)

    async def get_rating(self, client: PlaystationPlusClient, product_id: str) -> Any:
        """A star rating."""
        self.calls.append(("rating", product_id))
        return self._answer(self.rating)

    def remove(self, category: str, title: str) -> list[dict[str, Any]]:
        """Take a game out of a store list; returns its rows."""
        rows = [row for row in self.catalogs[category] if row["name"].startswith(title)]
        assert rows, f"no {title} in the fixture"
        self.catalogs[category] = [r for r in self.catalogs[category] if r not in rows]
        return rows


@pytest.fixture
def sony(freezer: Any) -> Generator[FakeSony]:
    """The sources, answering the captures of the day the clock is set to."""
    freezer.move_to(NOW)
    fake = FakeSony()

    def method(function: Any) -> Any:
        async def call(client: PlaystationPlusClient, *args: Any, **kwargs: Any) -> Any:
            return await function(client, *args, **kwargs)

        return call

    with (
        patch.object(PlaystationPlusClient, "async_get_catalog", method(fake.catalog)),
        patch.object(PlaystationPlusClient, "async_get_feed", method(fake.feed)),
        patch.object(PlaystationPlusClient, "async_get_blog", method(fake.posts)),
        patch.object(PlaystationPlusClient, "async_get_product", method(fake.get_product)),
        patch.object(PlaystationPlusClient, "async_get_rating", method(fake.get_rating)),
    ):
        yield fake


def make_entry(**options: Any) -> MockConfigEntry:
    """A config entry of the German store with the default options."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="PlayStation Plus",
        data={CONF_REGION: "de-DE"},
        options={
            CONF_TIER: TIER_PREMIUM,
            CONF_WINDOW_WEEKS: 5,
            CONF_SCAN_INTERVAL: 6,
            CONF_DASHBOARD: True,
            **options,
        },
    )


@pytest.fixture
def entry() -> MockConfigEntry:
    """A config entry with the default options."""
    return make_entry()


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> MockConfigEntry:
    """Add an entry and set it up, with the details read in the background."""
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    return entry


async def refresh(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Update once more."""
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done(wait_background_tasks=True)


def entity_id(hass: HomeAssistant, entry: MockConfigEntry, domain: str, key: str) -> str | None:
    """The entity id of a key, found by its unique id."""
    return er.async_get(hass).async_get_entity_id(domain, DOMAIN, f"{entry.entry_id}_{key}")


def state_of(
    hass: HomeAssistant, entry: MockConfigEntry, key: str, domain: str = "sensor"
) -> State:
    """The state of an entity."""
    found = entity_id(hass, entry, domain, key)
    assert found is not None, key
    state = hass.states.get(found)
    assert state is not None
    return state


def titles(state: State) -> list[str]:
    """The titles in a game list."""
    return [game["title"] for game in state.attributes["games"]]
