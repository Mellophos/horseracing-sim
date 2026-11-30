from typing import Iterable

from .events import CourseEventType, CourseEvent


class EventBuilder:
    def __init__(self, events: list[CourseEventType]):
        self._events = list(events)

    def insert(self, index: int, event: CourseEventType) -> None:
        self._validate_event(event)
        self._events.insert(index, event)

    def replace(self, index: int, event: CourseEventType) -> None:
        self._validate_event(event)
        self._events[index] = event

    def modify(self, index: int, **kwargs) -> None:
        if "id" in kwargs:
            raise ValueError("id cannot be modified")

        self._events[index] = self._events[index].model_copy(update=kwargs)

    def remove(self, *indexes: int) -> None:
        if len(indexes) != len(set(indexes)):
            raise ValueError("Duplicate indexes are not allowed.")

        if any(
                not isinstance(index, int) or isinstance(index, bool)
                for index in indexes
        ):
            raise TypeError("Indexes must be integers.")

        for index in indexes:
            if not -len(self._events) <= index < len(self._events):
                raise IndexError(f"Invalid event index: {index}")

        for index in sorted(indexes, reverse=True):
            self._events.pop(index)

    def append(self, event: CourseEventType) -> None:
        self._validate_event(event)
        self._events.append(event)

    def extend(self, events: Iterable[CourseEventType]) -> None:
        events = list(events)

        for event in events:
            self._validate_event(event)

        self._events.extend(events)

    def build(self) -> list[CourseEventType]:
        return sorted(
            self._events,
            key=lambda event: (event.trigger_at, event.id)
        )

    @staticmethod
    def _validate_event(event: CourseEventType) -> None:
        if not isinstance(event, CourseEvent):
            raise TypeError(
                f"Expected CourseEventType, got {type(event).__name__}."
            )
