"""Notification state independent of Tk, wall clocks and callback execution."""

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from math import isfinite


@dataclass
class Notification:
    """One message; countdown begins only when promoted into the visible set."""

    id: int
    message: str
    kind: str
    remaining: float | None
    duration: float
    action_label: str = ""
    action: Callable[[], None] | None = None
    pauses: set[str] = field(default_factory=set)


class GestorAvisos:
    """Deterministic FIFO with explicit elapsed milliseconds and pause reasons."""

    def __init__(self) -> None:
        self._visible: list[Notification] = []
        self._pending: deque[Notification] = deque()
        self._next_id = 0

    @property
    def visible(self) -> tuple[Notification, ...]:
        """Read the visible messages in arrival order."""
        return tuple(self._visible)

    def show(
        self,
        message: str,
        *,
        kind: str = "success",
        duration_ms: float = 5000,
        action_label: str = "",
        action: Callable[[], None] | None = None,
    ) -> Notification:
        """Enqueue a message without consuming its waiting time."""
        if not isfinite(duration_ms) or duration_ms <= 0:
            raise ValueError("Duration must be finite and positive")
        if action is not None and (not callable(action) or not action_label.strip()):
            raise ValueError("Actions require a callback and a readable label")
        kind = kind if kind in ("success", "error", "info", "warning") else "info"
        self._next_id += 1
        item = Notification(
            self._next_id, message, kind, None if kind == "error" else duration_ms, duration_ms, action_label, action
        )
        self._pending.append(item)
        self._promote()
        return item

    def advance(self, elapsed_ms: float) -> None:
        """Advance only currently visible, unpaused messages."""
        if not isfinite(elapsed_ms) or elapsed_ms < 0:
            raise ValueError("Elapsed time must be finite and nonnegative")
        for item in self._visible:
            if item.remaining is not None and not item.pauses:
                item.remaining = max(0, item.remaining - elapsed_ms)
        self._visible = [item for item in self._visible if item.remaining != 0]
        self._promote()

    def set_paused(self, notification_id: int, reason: str, paused: bool) -> None:
        """Keep independent hover/focus reasons from cancelling each other."""
        for item in self._visible:
            if item.id == notification_id:
                if paused:
                    item.pauses.add(reason)
                else:
                    item.pauses.discard(reason)

    def close(self, notification_id: int) -> None:
        """Dismiss a visible or queued message and promote its successor."""
        self._visible = [item for item in self._visible if item.id != notification_id]
        self._pending = deque(item for item in self._pending if item.id != notification_id)
        self._promote()

    def take_action(self, notification_id: int) -> Callable[[], None] | None:
        """Consume an action before returning it to the UI for execution."""
        for item in self._visible:
            if item.id == notification_id and item.action is not None:
                callback = item.action
                item.action = None
                self.close(notification_id)
                return callback
        return None

    def _promote(self) -> None:
        while len(self._visible) < 3 and self._pending:
            self._visible.append(self._pending.popleft())
