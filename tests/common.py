"""Fixtures and helpers of this project's tests (loaded as a plugin by tests/conftest.py)."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.playstation_plus.api import PlaystationPlusClient
from custom_components.playstation_plus.const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

# What the example endpoint answers. Real projects keep captured answers in tests/fixtures/.
STATUS = {"count": 3, "items": ["first", "second", "third"]}


def make_entry(**options: Any) -> MockConfigEntry:
    """A config entry with the default options."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="PlayStation Plus",
        data={},
        options={CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL, **options},
    )


@pytest.fixture
def entry() -> MockConfigEntry:
    """A config entry with the default options."""
    return make_entry()


@pytest.fixture
def status() -> Generator[AsyncMock]:
    """The client's status call, answering STATUS; set side_effect to fail it."""
    with patch.object(
        PlaystationPlusClient, "async_get_status", AsyncMock(return_value=dict(STATUS))
    ) as mock:
        yield mock


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> MockConfigEntry:
    """Add an entry and set it up."""
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry
