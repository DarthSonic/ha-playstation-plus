"""The watchlist as a to-do list: add games by title, tick them off, take them off."""

from __future__ import annotations

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CATALOG_MONTHLY, DOMAIN, WATCHLIST_KEY
from .coordinator import PlaystationPlusConfigEntry, PlaystationPlusCoordinator, WatchError
from .entity import PlaystationPlusEntity
from .library import Entry
from .texts import WATCH_TEXT, texts
from .watchlist import STATUS_COMING, STATUS_GONE

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlaystationPlusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the watchlist."""
    async_add_entities([WatchlistTodo(entry.runtime_data)])


class WatchlistTodo(PlaystationPlusEntity, TodoListEntity):
    """The watched games as a to-do list.

    Each game is one item: its title, the date that matters and a line on how it stands. A
    typed title may be a game PlayStation Plus does not have yet.
    """

    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
    )

    def __init__(self, coordinator: PlaystationPlusCoordinator) -> None:
        """Set up the list."""
        super().__init__(coordinator, WATCHLIST_KEY)

    @property
    def available(self) -> bool:
        """The watchlist is known also while Sony cannot be reached."""
        return True

    @property
    def todo_items(self) -> list[TodoItem]:
        """The watched games, the next date first."""
        items = []
        for item, status, entry in self.coordinator.sorted_watchlist():
            due = None
            if entry is not None and status != STATUS_GONE:
                due = entry.date if status == STATUS_COMING else entry.until
            items.append(
                TodoItem(
                    summary=item.title,
                    uid=item.game_id,
                    status=(
                        TodoItemStatus.COMPLETED
                        if item.completed is not None
                        else TodoItemStatus.NEEDS_ACTION
                    ),
                    due=due,
                    description=self._description(status, entry),
                    completed=item.completed,
                )
            )
        return items

    def _description(self, status: str, entry: Entry | None) -> str:
        words = texts(WATCH_TEXT, self.coordinator.language)
        if status == STATUS_GONE or entry is None:
            parts = [words["gone"]]
            if entry is not None and entry.game.price:
                parts.append(words["price"].format(price=entry.game.price))
            return " · ".join(parts)
        if status == STATUS_COMING and entry.date is not None:
            text = words["coming"].format(date=entry.date.strftime(words["date"]))
        elif entry.catalog == CATALOG_MONTHLY and entry.until is not None:
            text = words["monthly"].format(date=entry.until.strftime(words["date"]))
        else:
            text = words["monthly_open" if entry.catalog == CATALOG_MONTHLY else entry.catalog]
        return " · ".join([text, *entry.game.platforms])

    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Put the game of a typed title on the watchlist."""
        title = (item.summary or "").strip()
        try:
            await self.coordinator.async_add_watch_by_title(title)
        except WatchError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=f"watch_{err.code}",
                translation_placeholders={"title": title, "matches": ", ".join(err.matches)},
            ) from err

    async def async_update_todo_item(self, item: TodoItem) -> None:
        """Tick a game off or take it up again; its title stays the game's."""
        watched = self.coordinator.watch_item(item.uid or "")
        if watched is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="watch_unknown_game"
            )
        if item.summary is not None and item.summary.strip() != watched.title:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="watch_rename")
        if item.status is not None:
            await self.coordinator.async_complete_watch(
                watched.game_id, item.status == TodoItemStatus.COMPLETED
            )

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        """Take games off the watchlist."""
        await self.coordinator.async_remove_watch(uids)
