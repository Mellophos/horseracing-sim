from copy import deepcopy
from dataclasses import dataclass

from ..constants import Season, Weather, GroundCond, DistanceCat, Surface
from ..course import Course
from ..events import (
    StraightSection,
    Corner,
    Slope,
    SurfaceChange,
    WidthChange,
    Straight,
    CourseEvent
)


class RuntimeCourse:
    def __init__(
            self,
            course: Course,
            season: Season,
            weather: Weather,
            ground_condition: GroundCond,
    ) -> None:
        self.course: Course = deepcopy(course)
        self.distance: int = course.distance
        self.season: Season = season
        self.weather: Weather = weather
        self.ground_condition: GroundCond = ground_condition
        self.states: tuple[CourseState, ...] = init_course_states(self.course)

    @property
    def distance_cat(self) -> DistanceCat:
        return DistanceCat.from_dist(self.distance)

    @property
    def min_width(self) -> float:
        return min(state.width for state in self.states)

    @property
    def max_width(self) -> float:
        return max(state.width for state in self.states)

    @property
    def max_gradient(self) -> float:
        return max(abs(state.gradient) for state in self.states)

    def state_at(self, distance: int) -> CourseState:
        for state in self.states:
            if state.start <= distance < state.end:
                return state
        raise ValueError(
            f"Distance {distance} is outside the course."
        )


@dataclass(frozen=True)
class CourseState:
    start: int
    end: int

    surface: Surface
    width: float
    gradient: float

    section: StraightSection | Corner | None = None


def init_course_states(course: Course) -> tuple[CourseState, ...]:
    events = course.events

    # construct duration-based intervals
    intervals = build_intervals(events)

    # validate event boundaries
    for start, end, event in intervals:
        if start < 0 or end > course.distance:
            raise ValueError(
                f"{type(event).__name__} extends outside the course: "
                f"[{start}, {end})"
            )

    for event in events:
        if event.trigger_at > course.distance:
            raise ValueError(
                f"{type(event).__name__} occurs outside the course"
            )

    # check overlapping events
    check_overlaps(intervals, Slope, "slope")
    check_overlaps(intervals, SurfaceChange, "surface change")
    check_overlaps(
        intervals,
        (StraightSection, Corner),
        "section",
    )

    # get every point where the course changes
    boundaries = {0, course.distance}

    for start, end, _ in intervals:
        boundaries.add(start)
        boundaries.add(end)

    width_changes = sorted(
        (
            event for event in events
            if isinstance(event, WidthChange)
        ),
        key=lambda event: event.trigger_at,
    )

    for event in width_changes:
        boundaries.add(event.trigger_at)

    boundaries = sorted(boundaries)

    # create CourseStates
    states = []

    current_surface = course.surface
    current_width = course.width

    width_index = 0

    for start, end in zip(boundaries, boundaries[1:]):
        # apply all width changes at or before this interval
        while (
                width_index < len(width_changes)
                and width_changes[width_index].trigger_at <= start
        ):
            current_width = width_changes[width_index].change_to
            width_index += 1

        # events active throughout this interval
        active = [
            event
            for event_start, event_end, event in intervals
            if event_start <= start and event_end >= end
        ]

        # active section
        sections = [
            event for event in active
            if isinstance(event, (StraightSection, Corner))
        ]

        current_section = sections[0] if sections else None

        # active slope
        slopes = [
            event for event in active
            if isinstance(event, Slope)
        ]

        current_gradient = slopes[0].gradient if slopes else 0.0

        # active surface
        surfaces = [
            event for event in active
            if isinstance(event, SurfaceChange)
        ]

        current_surface = (
            surfaces[0].change_to if surfaces
            else course.surface
        )

        states.append(
            CourseState(
                start=start,
                end=end,
                surface=current_surface,
                width=current_width,
                gradient=current_gradient,
                section=current_section,
            )
        )

    return tuple(states)


def build_straight_section(
        start: Straight,
        end: Straight,
) -> StraightSection:
    return StraightSection(
        trigger_at=start.trigger_at,
        start=start,
        end=end,
        length=end.trigger_at - start.trigger_at,
        straight_id=start.straight_id,
        type=start.type,
    )


def build_straight_sections(
        events: list[CourseEvent],
) -> list[StraightSection]:
    open_straights: dict[int, Straight] = {}
    sections = []

    for event in sorted(events, key=lambda e: e.trigger_at):
        if not isinstance(event, Straight):
            continue

        straight_id = event.straight_id

        if event.is_start:
            if straight_id in open_straights:
                raise ValueError(
                    f"Straight {straight_id} has multiple start events"
                )

            open_straights[straight_id] = event

        else:
            if straight_id not in open_straights:
                raise ValueError(
                    f"Straight {straight_id} ends without a start event"
                )

            start = open_straights.pop(straight_id)

            sections.append(
                build_straight_section(start, event)
            )

    if open_straights:
        raise ValueError(
            f"Unclosed straight sections: {list(open_straights)}"
        )

    return sections


def build_intervals(
        events: list[CourseEvent],
) -> list[tuple[int, int, CourseEvent]]:
    intervals = []

    for section in build_straight_sections(events):
        intervals.append((
            section.start.trigger_at,
            section.end.trigger_at,
            section,
        ))

    for event in events:
        if isinstance(event, (Corner, Slope, SurfaceChange)):
            start, end = event_interval(event)
            intervals.append((start, end, event))

    return intervals


def check_overlaps(
        intervals: list[tuple[int, int, CourseEvent]],
        event_type: type,
        description: str,
) -> None:
    selected = sorted(
        (
            (start, end)
            for start, end, event in intervals
            if isinstance(event, event_type)
        ),
        key=lambda interval: interval[0],
    )

    for previous, current in zip(selected, selected[1:]):
        if current[0] < previous[1]:
            raise ValueError(
                f"Overlapping {description} events: "
                f"{previous} and {current}"
            )


def event_interval(event: CourseEvent) -> tuple[int, int]:
    return event.trigger_at, event.trigger_at + event.length
