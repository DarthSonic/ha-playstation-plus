"""Diagnostics of the PlayStation Plus integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator

# Everything secret or personal in the entry and the data; users attach the file to public issues.
TO_REDACT: set[str] = set()


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: PlaystationPlusConfigEntry
) -> dict[str, Any]:
    """The entry without secrets, how its setup went, and what the last update returned."""
    diagnostics: dict[str, Any] = {
        "entry": async_redact_data(entry.as_dict(), TO_REDACT),
        # When the setup failed, the reason is what helps most. Error texts of aiohttp name the
        # host, its port and the address it resolved to: for a server of the user's own (a
        # local device, an own URL), take them out before the file goes to a public issue.
        "setup": {"state": entry.state.value, "reason": entry.reason},
    }
    # Home Assistant sets runtime_data only once the setup succeeded, and removes it on unload.
    coordinator: PlaystationPlusCoordinator | None = getattr(entry, "runtime_data", None)
    if coordinator is not None:
        diagnostics["data"] = async_redact_data(coordinator.data or {}, TO_REDACT)
        diagnostics["last_update_success"] = coordinator.last_update_success
    return diagnostics
