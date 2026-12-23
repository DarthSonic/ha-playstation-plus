"""Whether an automation sends the news of the watchlist.

News reach people through an automation, normally one made from the notification blueprint. The
dashboard asks here whether one listens, to point to the blueprint when none does.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.automation import DATA_COMPONENT
from homeassistant.const import STATE_ON
from homeassistant.core import HomeAssistant

from .const import EVENT_WATCHLIST
from .entity import news_entity_id


def _as_set(value: Any) -> set[str]:
    if isinstance(value, str):
        return {value}
    if isinstance(value, list | tuple | set):
        return {str(item) for item in value}
    return set()


def listens(config: dict[str, Any], entity_id: str, event_type: str) -> bool:
    """True when an automation has a trigger for this kind of news of the entity."""
    triggers = config.get("triggers", config.get("trigger")) or []
    for trigger in triggers if isinstance(triggers, list) else [triggers]:
        if not isinstance(trigger, dict) or trigger.get("enabled", True) is False:
            continue
        kind = trigger.get("trigger", trigger.get("platform"))
        if kind == "event.received":
            targets = _as_set((trigger.get("target") or {}).get("entity_id"))
            types = _as_set((trigger.get("options") or {}).get("event_type"))
            if entity_id in targets and event_type in types:
                return True
        elif kind == "state" and entity_id in _as_set(trigger.get("entity_id")):
            # A state trigger without attribute fires on every event of the entity.
            attribute = trigger.get("attribute")
            wanted = _as_set(trigger.get("to"))
            if attribute is None or (
                attribute == "event_type" and (not wanted or event_type in wanted)
            ):
                return True
    return False


def watchlist_listener(hass: HomeAssistant, entry_id: str) -> bool:
    """Does a switched-on automation send the news of the watchlist?"""
    entity_id = news_entity_id(hass, entry_id)
    component = hass.data.get(DATA_COMPONENT)
    if entity_id is None or component is None:
        return False
    for automation in component.entities:
        state = hass.states.get(automation.entity_id)
        config = getattr(automation, "raw_config", None)
        if (
            state is not None
            and state.state == STATE_ON
            and isinstance(config, dict)
            and listens(config, entity_id, EVENT_WATCHLIST)
        ):
            return True
    return False
