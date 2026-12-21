from dataclasses import dataclass
from typing import Literal

from ..events import CourseEventType

LayoutType = Literal["loop", "linear"]


@dataclass(slots=True, frozen=True)
class TrackLayout:
    type: LayoutType
    width: float
    length: int
    events: list[CourseEventType]

    def __post_init__(self):
        if self.type not in ("loop", "linear"):
            raise ValueError(
                f"Invalid layout type: {self.type!r}. "
                f"Expected: 'loop', 'linear'."
            )

        if self.width <= 0:
            raise ValueError("Width must be positive")

        if self.length <= 0:
            raise ValueError(
                "Length must be positive"
            )

        if any(
                not 0 <= event.trigger_at <= self.length
                for event in self.events
        ):
            raise ValueError(
                "All events must be within the track's length."
            )

        object.__setattr__(
            self,
            "events",
            sorted(self.events, key=lambda e: (e.trigger_at, e.id))
        )

    def _build_events_for_loop(
            self,
            distance: int,
            stop_at: int
    ) -> list[CourseEventType]:
        if len(self.events) == 0:
            return []

        event_list = []
        total_dist = distance
        laps = total_dist // self.length + 1
        for lap in range(laps):
            for event in self.events[1:-1]:
                if lap + 1 == laps:
                    if (
                            event.trigger_at >= distance
                            or event.trigger_at >= stop_at
                    ):
                        break
                else:
                    if event.trigger_at >= distance:
                        break

                event_list.append(
                    event.model_copy(
                        update={"trigger_at": distance - event.trigger_at}
                    )
                )

            distance -= self.length

        event_list.append(
            self.events[0].model_copy(
                update={"trigger_at": total_dist}
            )
        )

        return sorted(event_list, key=lambda e: (e.trigger_at, e.id))

    def _build_events_for_linear(
            self,
            distance: int,
            stop_at: int
    ) -> list[CourseEventType]:
        if len(self.events) == 0:
            return []

        event_list = []
        for event in self.events[1:]:
            if event.trigger_at > stop_at:
                break

            event_list.append(
                event.model_copy(
                    update={"trigger_at": distance - event.trigger_at}
                )
            )

        event_list.append(
            self.events[0].model_copy(
                update={"trigger_at": distance}
            )
        )

        return sorted(event_list, key=lambda e: (e.trigger_at, e.id))

    def _merge_chute_events(
            self,
            events: list[CourseEventType],
            distance: int,
            chute: Chute,
            chute_from_dist: int
    ) -> list[CourseEventType]:
        total_laps = distance // self.length if self.type == "loop" else 0
        for event in chute.events:
            if event.trigger_at + chute_from_dist >= distance:
                break

            events.append(
                event.model_copy(
                    update={
                        "trigger_at": distance - (
                                chute_from_dist + event.trigger_at
                        ) - total_laps * self.length
                    }
                )
            )

        return sorted(events, key=lambda e: (e.trigger_at, e.id))

    def events_until(
            self,
            distance: int,
            chute: Chute | None = None,
            chute_from_dist: int | None = None,
    ) -> list[CourseEventType]:
        stop_at = chute_from_dist if chute_from_dist else distance

        if self.type == "loop":
            events = self._build_events_for_loop(distance, stop_at)
        elif self.type == "linear":
            events = self._build_events_for_linear(distance, stop_at)

        if chute is not None and chute_from_dist is not None:
            events = self._merge_chute_events(events, distance, chute, chute_from_dist)

        return events


@dataclass(slots=True, frozen=True)
class Chute:
    length: int
    events: list[CourseEventType]

    def __post_init__(self):
        if self.length <= 0:
            raise ValueError("Length must be positive")

        if any(
                not 0 <= event.trigger_at <= self.length
                for event in self.events
        ):
            raise ValueError(
                "Chute events must be within the chute's length."
            )

        object.__setattr__(
            self,
            "events",
            sorted(self.events, key=lambda e: (e.trigger_at, e.id))
        )
