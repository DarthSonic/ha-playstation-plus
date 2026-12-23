"""Client for the public PlayStation Plus sources: PlayStation Store, playstation.com, the blog.

All three answer without an account. None is documented, so every answer is checked for its
shape, and a source that fails is reported as such instead of as an empty list.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

import aiohttp

STORE_URL = "https://web.np.playstation.com/api/graphql/v1/op"
FEED_URL = "https://www.playstation.com/bin/imagic/gameslist"
BLOG_URL = "https://blog.playstation.com/category/ps-plus/feed/"

# The store answers only queries it knows, named by their hash. A new hash is read from the
# network log of store.playstation.com, never guessed.
OPERATIONS = {
    "categoryGridRetrieve": "4e41660b6732f35c99fc5541926b7502a09557924e8c2cfebd1beb1a5c8c8f81",
    "metGetProductById": "a128042177bd93dd831164103d53b73ef790d56f51dae647064cb8f9d9fc9d1a",
    "wcaProductStarRatingRetrive": (
        "799fa113378f699281e0eda3154c54e03d763f6a98ad9a1378d58b1c2cb76cec"
    ),
}
STORE_GAMES = "3a7006fe-e26f-49fe-87e5-4473d7ed0fb2"
STORE_CLASSICS = "8056ad23-7f30-485c-a628-b99f9d5aec5d"
# Newest first; the store gives the order but no dates.
STORE_SORT = {"name": "contentCollections.contentCollectionStartDate", "isAscending": False}
PAGE_SIZE = 1000
MAX_PAGES = 5

FEED_MONTHLY = "plus-monthly-games-list"
FEED_GAMES = "plus-games-list"
FEED_CLASSICS = "plus-classics-list"

RETRIES = 3
TIMEOUT = aiohttp.ClientTimeout(total=60)
USER_AGENT = "HomeAssistant-PlayStationPlus"


class PlaystationPlusError(Exception):
    """A source could not be read."""


class PlaystationPlusNotFoundError(PlaystationPlusError):
    """The source does not exist, for example a list a country does not have."""


class PlaystationPlusQueryError(PlaystationPlusError):
    """The store no longer knows a query: Sony changed it, and the integration needs an update."""


class PlaystationPlusClient:
    """Reads the PlayStation Plus sources of one region (a store locale such as de-DE)."""

    def __init__(self, session: aiohttp.ClientSession, region: str) -> None:
        """Create a client on Home Assistant's session."""
        self._session = session
        self.region = region

    async def _request(self, url: str, *, text: bool = False, **kwargs: Any) -> Any:
        """Ask a source, with a few retries when it is busy or unreachable."""
        headers = {"User-Agent": USER_AGENT, **kwargs.pop("headers", {})}
        last_error: Exception | None = None
        for attempt in range(RETRIES):
            try:
                async with self._session.get(
                    url, timeout=TIMEOUT, headers=headers, **kwargs
                ) as response:
                    if response.status == 404:
                        raise PlaystationPlusNotFoundError(f"{url} returned 404")
                    if response.status >= 500 or response.status == 429:
                        last_error = PlaystationPlusError(f"{url} returned {response.status}")
                    elif response.status >= 400:
                        raise PlaystationPlusError(f"{url} returned {response.status}")
                    elif text:
                        return await response.text(encoding="utf-8", errors="replace")
                    else:
                        return await response.json(content_type=None)
            except (TimeoutError, aiohttp.ClientError, ValueError) as err:
                last_error = err
            if attempt < RETRIES - 1:
                await asyncio.sleep(2**attempt)
        # A timeout has no text of its own.
        reason = str(last_error) or type(last_error).__name__
        raise PlaystationPlusError(reason) from last_error

    # --- PlayStation Store ------------------------------------------------------------

    async def _query(self, operation: str, variables: dict[str, Any]) -> dict[str, Any]:
        compact = (",", ":")
        extensions = {"persistedQuery": {"version": 1, "sha256Hash": OPERATIONS[operation]}}
        answer = await self._request(
            STORE_URL,
            params={
                "operationName": operation,
                "variables": json.dumps(variables, separators=compact),
                "extensions": json.dumps(extensions, separators=compact),
            },
            headers={
                "Accept": "application/json",
                # The store refuses requests without it, also a GET without a body.
                "Content-Type": "application/json",
                "x-psn-store-locale-override": self.region,
            },
        )
        data = answer.get("data") if isinstance(answer, dict) else None
        if isinstance(data, dict) and any(value is not None for value in data.values()):
            return data
        errors = answer.get("errors") if isinstance(answer, dict) else None
        message = json.dumps(errors)[:300] if errors else "unexpected answer"
        lowered = message.lower()
        if "persistedquery" in lowered or "whitelist" in lowered:
            raise PlaystationPlusQueryError(f"{operation}: {message}")
        raise PlaystationPlusError(f"{operation}: {message}")

    async def async_get_catalog(self, category: str) -> list[dict[str, Any]]:
        """Every product of a store category, newest first; an incomplete list is an error.

        The caller finds removed games by what is missing, so half a list must not pass.
        """
        rows: list[dict[str, Any]] = []
        for _ in range(MAX_PAGES):
            data = await self._query(
                "categoryGridRetrieve",
                {
                    "id": category,
                    "pageArgs": {"size": PAGE_SIZE, "offset": len(rows)},
                    "sortBy": STORE_SORT,
                    "filterBy": [],
                    "facetOptions": [],
                },
            )
            grid = data.get("categoryGridRetrieve")
            products = grid.get("products") if isinstance(grid, dict) else None
            info = grid.get("pageInfo") if isinstance(grid, dict) else None
            if not isinstance(products, list) or not isinstance(info, dict):
                raise PlaystationPlusError("Unexpected catalog answer")
            rows.extend(row for row in products if isinstance(row, dict))
            total = info.get("totalCount")
            if info.get("isLast") or not products:
                if isinstance(total, int) and len(rows) < total:
                    raise PlaystationPlusError(f"Catalog incomplete: {len(rows)} of {total}")
                return rows
        raise PlaystationPlusError("Catalog has too many pages")

    async def async_get_product(self, product_id: str) -> dict[str, Any]:
        """Description, genre, publisher, age rating and pictures of one product."""
        data = await self._query("metGetProductById", {"productId": product_id})
        product = data.get("productRetrieve")
        if not isinstance(product, dict):
            raise PlaystationPlusError("Unexpected product answer")
        return product

    async def async_get_rating(self, product_id: str) -> dict[str, Any]:
        """The players' star rating of one product."""
        data = await self._query("wcaProductStarRatingRetrive", {"productId": product_id})
        product = data.get("productRetrieve")
        rating = product.get("starRating") if isinstance(product, dict) else None
        return rating if isinstance(rating, dict) else {}

    # --- playstation.com and the blog -------------------------------------------------

    async def async_get_feed(self, name: str, region: str | None = None) -> list[dict[str, Any]]:
        """The games of a list of playstation.com; it groups them by first letter."""
        data = await self._request(
            FEED_URL, params={"locale": (region or self.region).lower(), "categoryList": name}
        )
        if not isinstance(data, list):
            raise PlaystationPlusError(f"Unexpected answer for {name}")
        return [
            game
            for bucket in data
            if isinstance(bucket, dict)
            for game in bucket.get("games") or []
            if isinstance(game, dict)
        ]

    async def async_get_blog(self, page: int = 1) -> str:
        """The PlayStation Plus posts of the PlayStation Blog, as RSS with their full text."""
        params = {"paged": str(page)} if page > 1 else None
        return await self._request(BLOG_URL, text=True, params=params)
