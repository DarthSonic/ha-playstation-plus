"""The watchlist: to-do list, sensor and its news."""

from __future__ import annotations

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import STORE_GAMES
from custom_components.playstation_plus.const import CONF_TIER

from .common import FakeSony, entity_id, refresh, setup, state_of
from .test_news import ANNOUNCEMENT, collect


async def add(hass: HomeAssistant, entry: MockConfigEntry, title: str) -> None:
    """Type a title into the to-do list."""
    await todo(hass, entry, "add_item", item=title)


async def todo(hass: HomeAssistant, entry: MockConfigEntry, action: str, **data: Any) -> Any:
    """Call an action of the to-do list."""
    target = entity_id(hass, entry, "todo", "watchlist")
    return await hass.services.async_call(
        "todo",
        action,
        {"entity_id": target, **data},
        blocking=True,
        return_response=action == "get_items",
    )


async def items(hass: HomeAssistant, entry: MockConfigEntry) -> list[dict[str, Any]]:
    """The items of the to-do list."""
    answer = await todo(hass, entry, "get_items", status=["needs_action", "completed"])
    return next(iter(answer.values()))["items"]


async def test_known_games(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """A typed title finds its game, also by its beginning or its English name."""
    hass.config.language = "de"
    await setup(hass, entry)
    await add(hass, entry, "astro bot")
    await add(hass, entry, "Amnesia")
    await add(hass, entry, "Poppy Playtime: Chapter 2")
    found = {item["summary"]: item for item in await items(hass, entry)}
    assert found["ASTRO BOT"]["description"] == "Im Spielekatalog · PS5"
    assert (
        found["Amnesia: The Bunker"]["description"] == "Monatsspiel, bis 04.01.2027 sichern · PS4"
    )
    assert found["Amnesia: The Bunker"]["due"] == "2027-01-04"
    assert "Poppy Playtime: Kapitel 2" in found
    state = state_of(hass, entry, "watchlist")
    assert state.state == "3"
    assert {g["status"] for g in state.attributes["games"]} == {"available"}
    # The same game is there once.
    await add(hass, entry, "ASTRO BOT")
    assert state_of(hass, entry, "watchlist").state == "3"


async def test_ambiguous_title(hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry) -> None:
    """Several games fit: the error names them."""
    await setup(hass, entry)
    with pytest.raises(ServiceValidationError) as raised:
        await add(hass, entry, "Poppy Playtime")
    assert "Kapitel 1" in raised.value.translation_placeholders["matches"]
    with pytest.raises(ServiceValidationError):
        await add(hass, entry, "™")


async def test_wish_arrives(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """A game that is not there yet: announced, arrived, removed, each told once."""
    await setup(hass, entry)
    await add(hass, entry, "future game")
    assert state_of(hass, entry, "watchlist").attributes["games"][0]["status"] == "gone"
    fired = collect(hass, entry)
    sony.blog = sony.blog.replace("<channel>", f"<channel>{ANNOUNCEMENT}")
    await refresh(hass, entry)
    await refresh(hass, entry)
    freezer.move_to("2027-01-22 20:00:00+00:00")
    row = {"id": "EP0001-FUTURE", "name": "Future Game PS4 & PS5", "platforms": ["PS5"]}
    sony.catalogs[STORE_GAMES].insert(0, row)
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert state_of(hass, entry, "watchlist").attributes["games"][0]["title"] == "Future Game"
    sony.remove(STORE_GAMES, "Future Game")
    for _ in range(3):
        await refresh(hass, entry)
    news = [(e["event_type"], e.get("stage")) for e in fired if e["event_type"] != "deadline"]
    assert news == [
        ("announced", None),
        ("watchlist", "announced"),
        ("added", None),
        ("watchlist", "arrived"),
        ("removed", None),
        ("watchlist", "removed"),
    ]


async def test_done_and_removed(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """A ticked-off game sends nothing; a renamed one is refused; one taken off is gone."""
    await setup(hass, entry)
    await add(hass, entry, "ASTRO BOT")
    await todo(hass, entry, "update_item", item="ASTRO BOT", status="completed")
    assert state_of(hass, entry, "watchlist").state == "0"
    fired = collect(hass, entry)
    sony.remove(STORE_GAMES, "ASTRO BOT")
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert [e["event_type"] for e in fired] == ["removed"]
    with pytest.raises(ServiceValidationError):
        await todo(hass, entry, "update_item", item="ASTRO BOT", rename="Other")
    await todo(hass, entry, "remove_item", item="ASTRO BOT")
    assert await items(hass, entry) == []


async def test_watchlist_is_kept(
    hass: HomeAssistant, sony: FakeSony, entry: MockConfigEntry
) -> None:
    """After a restart it is there; a smaller plan does not report its games as removed."""
    await setup(hass, entry)
    await add(hass, entry, "ASTRO BOT")
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_TIER: "essential"})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    game = state_of(hass, entry, "watchlist").attributes["games"][0]
    assert (game["title"], game["status"]) == ("ASTRO BOT", "gone")
    assert game["image"].startswith("https://image.api.playstation.com/")
    assert state_of(hass, entry, "news", "event").state == "unknown"
