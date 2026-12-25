from .course_state import RuntimeCourse
from .runner import Runner
from .speed import calc_base_speed
from ..horse import RaceEntry
from ..race import Race


def initialise_horse_states(
        entries: list[RaceEntry],
        course: RuntimeCourse
) -> tuple[Runner, ...]:
    base_spd = calc_base_speed(course.distance)
    return tuple(
        sorted(
            (
                Runner(
                    race_entry=entry,
                    pp=pp,
                    base_spd=base_spd,
                    course=course
                )
                for pp, entry in enumerate(entries, start=1)
                if not entry.scratched
            ),
            key=lambda x: x.pp
        )
    )


def initialise_runtime_course(race: Race) -> RuntimeCourse:
    return RuntimeCourse(
        course=race.course,
        season=race.season,
        weather=race.weather,
        ground_condition=race.ground_condition
    )
