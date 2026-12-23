"""The watchlist: games someone keeps an eye on.

A game gets on the list from the dashboard or by its title in the to-do list, also one that
is not in PlayStation Plus yet. The list tells when Sony announces it, when it arrives and
when it is gone again. A sensor (for the dashboard) and a to-do list show the same entries.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

from .models import Game, clean_text, normalize_title, safe_image, title_key

STATUS_COMING = "coming"
STATUS_AVAILABLE = "available"
STATUS_GONE = "gone"
STATUSES = (STATUS_COMING, STATUS_AVAILABLE, STATUS_GONE)
MAX_ITEMS = 200


@dataclass(slots=True)
class WatchItem:
    """One game on the watchlist."""

    # The id it was put on the list with; it stays when the game gets another id.
    game_id: str
    title: str
    created: datetime
    # Titles by which it is found, in the store of the country and in the blog.
    keys: list[str] = field(default_factory=list)
    image: str | None = None
    url: str | None = None
    # How it stood when that was last looked at; news are the difference.
    status: str = STATUS_GONE
    completed: datetime | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize for the store."""
        return {
            "game_id": self.game_id,
            "title": self.title,
            "created": self.created.isoformat(),
            "keys": list(self.keys),
            "image": self.image,
            "url": self.url,
            "status": self.status,
            "completed": self.completed.isoformat() if self.completed else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WatchItem:
        """Read from the store."""
        status = data.get("status")
        url = data.get("url")
        return cls(
            game_id=str(data["game_id"]),
            title=clean_text(data["title"]) or str(data["game_id"]),
            created=dt_util.parse_datetime(str(data.get("created") or "")) or dt_util.utcnow(),
            keys=[str(key) for key in data.get("keys") or []],
            image=safe_image(data.get("image")),
            url=url if isinstance(url, str) and url.startswith("https://") else None,
            status=status if status in STATUSES else STATUS_GONE,
            completed=dt_util.parse_datetime(str(data.get("completed") or "")),
        )


def find_games(title: str, games: Iterable[Game]) -> list[Game]:
    """The games a typed title can mean: the one of this title, else all that contain it.

    Titles that start with it come before others.
    """
    wanted = normalize_title(title)
    if not wanted:
        return []
    known = list(games)
    key = title_key(title)
    if exact := [g for g in known if key in g.keys]:
        return exact[:1]
    names = [(normalize_title(g.title), g) for g in known]
    for test in (
        lambda name: name.startswith(f"{wanted} "),
        lambda name: f" {wanted} " in f" {name} ",
    ):
        if matches := [g for name, g in names if test(name)]:
            return matches
    return []
