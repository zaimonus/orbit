"""Event queue for decoupled communication."""

from collections import deque
from dataclasses import dataclass, field
from typing import Any, cast


@dataclass(slots=True)
class EventQueue:
    """Buffer of posted events that can be polled per event type.

    Useful for consumers that prefer polling over callbacks, e.g. systems
    that drain events once per tick.
    """

    _events: dict[type[Any], deque[tuple[int, Any]]] = field(default_factory=dict)
    _sequence: int = 0

    def post[T](self, event: T) -> None:
        """Post an event for later polling.

        Args:
            event: Event instance queued under its runtime type.

        """
        self._events.setdefault(type(event), deque()).append((self._sequence, event))
        self._sequence += 1

    def poll[T](self, event_type: type[T]) -> list[T]:
        """Remove and return the queued events of a type.

        Args:
            event_type: Event type to drain.

        Returns:
            Queued events of that type in post order, empty when none are queued.

        """
        queued = self._events.pop(event_type, None)
        if not queued:
            return []
        return cast("list[T]", [event for _, event in queued])

    def peek[T](self, event_type: type[T]) -> list[T]:
        """Return the queued events of a type without removing them.

        Args:
            event_type: Event type to inspect.

        Returns:
            Queued events of that type in post order, empty when none are queued.

        """
        queued = self._events.get(event_type)
        if not queued:
            return []
        return cast("list[T]", [event for _, event in queued])

    def drain(self) -> list[Any]:
        """Remove and return every queued event.

        Returns:
            All queued events in global post order.

        """
        if not self._events:
            return []
        entries = sorted(
            (entry for queued in self._events.values() for entry in queued),
            key=lambda entry: entry[0],
        )
        self._events.clear()
        return [event for _, event in entries]

    def pending(self, event_type: type[Any] | None = None) -> int:
        """Count the queued events.

        Args:
            event_type: Event type to count. Counts every type when None.

        Returns:
            Number of queued events.

        """
        if event_type is None:
            return sum(len(queued) for queued in self._events.values())
        queued = self._events.get(event_type)
        return len(queued) if queued else 0

    def clear(self, event_type: type[Any] | None = None) -> None:
        """Discard queued events.

        Args:
            event_type: Event type to discard. Discards every type when None.

        """
        if event_type is None:
            self._events.clear()
        else:
            self._events.pop(event_type, None)

    def __len__(self) -> int:
        """Return the number of queued events.

        Returns:
            Number of queued events.

        """
        return sum(len(queued) for queued in self._events.values())
