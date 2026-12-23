"""The client: what it asks, and which answers it takes for an error."""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.playstation_plus.api import (
    BLOG_URL,
    FEED_MONTHLY,
    FEED_URL,
    STORE_GAMES,
    STORE_URL,
    PlaystationPlusClient,
    PlaystationPlusError,
    PlaystationPlusNotFoundError,
    PlaystationPlusQueryError,
)


@pytest.fixture
async def client(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> PlaystationPlusClient:
    """A client of the German store."""
    return PlaystationPlusClient(async_get_clientsession(hass), "de-DE")


@pytest.fixture(autouse=True)
def no_waiting():
    """Retries without their pauses."""
    with patch("custom_components.playstation_plus.api.asyncio.sleep", AsyncMock()):
        yield


def grid(products: list[Any], total: int, last: bool = True) -> dict[str, Any]:
    """An answer of the store."""
    return {
        "data": {
            "categoryGridRetrieve": {
                "products": products,
                "pageInfo": {"totalCount": total, "isLast": last},
            }
        }
    }


async def test_catalog_request(
    client: PlaystationPlusClient, aioclient_mock: AiohttpClientMocker
) -> None:
    """The store wants its headers, a known query, and compact JSON."""
    aioclient_mock.get(STORE_URL, json=grid([{"id": "a"}, "broken"], 1))
    assert await client.async_get_catalog(STORE_GAMES) == [{"id": "a"}]
    _, url, _, headers = aioclient_mock.mock_calls[0]
    assert url.query["operationName"] == "categoryGridRetrieve"
    assert json.loads(url.query["variables"])["id"] == STORE_GAMES
    assert len(json.loads(url.query["extensions"])["persistedQuery"]["sha256Hash"]) == 64
    assert headers["x-psn-store-locale-override"] == "de-DE"
    assert headers["Content-Type"] == "application/json"


@pytest.mark.parametrize(
    ("answer", "error"),
    [
        (grid([{"id": "a"}], 485), PlaystationPlusError),
        ({"data": {"categoryGridRetrieve": {"products": None}}}, PlaystationPlusError),
        ({"data": {"categoryGridRetrieve": None}}, PlaystationPlusError),
        ({"errors": [{"message": "PersistedQueryNotFound"}]}, PlaystationPlusQueryError),
        ({"errors": [{"message": "Query is not whitelisted"}]}, PlaystationPlusQueryError),
        ({"errors": [{"message": "Internal"}], "data": None}, PlaystationPlusError),
        ([], PlaystationPlusError),
    ],
)
async def test_catalog_errors(
    client: PlaystationPlusClient,
    aioclient_mock: AiohttpClientMocker,
    answer: Any,
    error: type[Exception],
) -> None:
    """An incomplete list is an error, and errors come with HTTP 200."""
    aioclient_mock.get(STORE_URL, json=answer)
    with pytest.raises(PlaystationPlusError) as raised:
        await client.async_get_catalog(STORE_GAMES)
    assert type(raised.value) is error


async def test_feed(client: PlaystationPlusClient, aioclient_mock: AiohttpClientMocker) -> None:
    """The feed groups its games by letter."""
    answer = [{"games": [{"name": "A"}]}, {"games": None}, 5, {"games": [{"name": "B"}, None]}]
    aioclient_mock.get(FEED_URL, json=answer)
    assert await client.async_get_feed(FEED_MONTHLY) == [{"name": "A"}, {"name": "B"}]
    assert aioclient_mock.mock_calls[0][1].query["locale"] == "de-de"


async def test_status_codes(
    client: PlaystationPlusClient, aioclient_mock: AiohttpClientMocker
) -> None:
    """A missing list is told apart; a busy server is asked again, a refusal is not."""
    aioclient_mock.get(FEED_URL, status=404)
    with pytest.raises(PlaystationPlusNotFoundError):
        await client.async_get_feed(FEED_MONTHLY)
    aioclient_mock.clear_requests()
    aioclient_mock.get(BLOG_URL, status=503)
    with pytest.raises(PlaystationPlusError, match="503"):
        await client.async_get_blog()
    assert aioclient_mock.call_count == 3
    aioclient_mock.clear_requests()
    aioclient_mock.get(BLOG_URL, status=403)
    with pytest.raises(PlaystationPlusError, match="403"):
        await client.async_get_blog()
    assert aioclient_mock.call_count == 1


async def test_timeout_has_a_reason(
    client: PlaystationPlusClient, aioclient_mock: AiohttpClientMocker
) -> None:
    """A timeout has no text of its own."""
    aioclient_mock.get(BLOG_URL, exc=TimeoutError())
    with pytest.raises(PlaystationPlusError, match="TimeoutError"):
        await client.async_get_blog()
