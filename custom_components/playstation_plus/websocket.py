"""Websocket commands of the dashboard: details of a game, the watchlist and the search.

Every signed-in user may read: these are public games. The watchlist may change whoever may
control the to-do list it belongs to.
"""

from __future__ import annotations

from typing import Any

import probatio
from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import Unauthorized

from .const import DOMAIN
from .coordinator import PlaystationPlusCoordinator, WatchError
from .entity import watchlist_entity_id
from .notifications import watchlist_listener
from .search import DEFAULT_SORT, MAX_QUERY, SEARCH_GROUPS, SORTS, catalog_search

COMMAND_GAME_DETAILS = f"{DOMAIN}/game_details"
COMMAND_SET_WATCH = f"{DOMAIN}/set_watch"
COMMAND_NEWS_STATUS = f"{DOMAIN}/news_status"
COMMAND_SEARCH = f"{DOMAIN}/search"
MAX_ID = 200
MAX_PAGE = 50
SEARCH_PAGE = 20
# Most values chosen in one filter of the search, and their length.
MAX_VALUES = 100
MAX_VALUE = 200

_GAME_ID = probatio.All(str, probatio.Length(min=1, max=MAX_ID))


@callback
def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """Register the commands; works before the websocket API itself is loaded."""
    websocket_api.async_register_command(hass, ws_game_details)
    websocket_api.async_register_command(hass, ws_set_watch)
    websocket_api.async_register_command(hass, ws_news_status)
    websocket_api.async_register_command(hass, ws_search)


@callback
def _coordinator(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> PlaystationPlusCoordinator | None:
    """The coordinator of the one entry; answers with an error when it is not loaded."""
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        return entry.runtime_data
    connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "PlayStation Plus is not loaded")
    return None


@websocket_api.websocket_command(
    {probatio.Required("type"): COMMAND_GAME_DETAILS, probatio.Required("game_id"): _GAME_ID}
)
@websocket_api.async_response
async def ws_game_details(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Send description, screenshots and facts of a game."""
    if (coordinator := _coordinator(hass, connection, msg)) is None:
        return
    details = await coordinator.async_game_details(msg["game_id"])
    if details is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown game")
        return
    connection.send_result(msg["id"], details)


@websocket_api.websocket_command(
    {
        probatio.Required("type"): COMMAND_SET_WATCH,
        probatio.Required("game_id"): _GAME_ID,
        probatio.Required("enabled"): bool,
    }
)
@websocket_api.async_response
async def ws_set_watch(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Put a game on the watchlist or take it off."""
    if (coordinator := _coordinator(hass, connection, msg)) is None:
        return
    todo = watchlist_entity_id(hass, coordinator.config_entry.entry_id)
    # Without the entity (switched off or removed) only the policy for all entities counts.
    if not connection.user.permissions.check_entity(todo or "todo.none", POLICY_CONTROL):
        raise Unauthorized(entity_id=todo, permission=POLICY_CONTROL)
    try:
        item = await coordinator.async_set_watch(msg["game_id"], msg["enabled"])
    except WatchError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    connection.send_result(msg["id"], {"game_id": msg["game_id"], "watched": item is not None})


@websocket_api.websocket_command({probatio.Required("type"): COMMAND_NEWS_STATUS})
@callback
def ws_news_status(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Whether an automation sends the news of the watchlist."""
    if (coordinator := _coordinator(hass, connection, msg)) is None:
        return
    listening = watchlist_listener(hass, coordinator.config_entry.entry_id)
    connection.send_result(msg["id"], {"watchlist": listening})


@websocket_api.websocket_command(
    {
        probatio.Required("type"): COMMAND_SEARCH,
        probatio.Optional("query", default=""): probatio.All(str, probatio.Length(max=MAX_QUERY)),
        probatio.Optional("filters", default={}): {
            probatio.Optional(group): probatio.All(
                [probatio.All(str, probatio.Length(max=MAX_VALUE))],
                probatio.Length(max=MAX_VALUES),
            )
            for group in SEARCH_GROUPS
        },
        probatio.Optional("sort", default=DEFAULT_SORT): probatio.In(SORTS),
        probatio.Optional("offset", default=0): probatio.All(int, probatio.Range(min=0)),
        probatio.Optional("limit", default=SEARCH_PAGE): probatio.All(
            int, probatio.Range(min=1, max=MAX_PAGE)
        ),
    }
)
@callback
def ws_search(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """One page of the search page's games, and the values of its filters with counts."""
    if (coordinator := _coordinator(hass, connection, msg)) is None:
        return
    connection.send_result(
        msg["id"],
        catalog_search(
            coordinator, msg["query"], msg["filters"], msg["sort"], msg["offset"], msg["limit"]
        ),
    )
