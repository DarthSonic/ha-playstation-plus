"""Diagnostics of the PlayStation Plus integration."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: PlaystationPlusConfigEntry
) -> dict[str, Any]:
    """Settings, how the setup and the sources went, and the lists as titles.

    Users attach the file to public issues. The games are public and there is no account; of
    the watchlist, which is personal, it holds only the number of games.
    """
    diagnostics: dict[str, Any] = {
        "data": dict(entry.data),
        "options": dict(entry.options),
        "setup": {"state": entry.state.value, "reason": entry.reason},
    }
    # Home Assistant sets runtime_data only once the setup succeeded, and removes it on unload.
    coordinator: PlaystationPlusCoordinator | None = getattr(entry, "runtime_data", None)
    if coordinator is None:
        return diagnostics
    data = coordinator.data
    diagnostics["sources"] = coordinator.diagnostics()
    diagnostics["last_update_success"] = coordinator.last_update_success
    diagnostics["lists"] = {
        name: [
            {
                "title": e.game.title,
                "catalog": e.catalog,
                "date": e.date.isoformat() if e.date else None,
                "until": e.until.isoformat() if e.until else None,
                "estimated": e.estimated,
            }
            for e in getattr(data, name)
        ]
        for name in ("monthly", "new", "coming", "removed")
    }
    return diagnostics
