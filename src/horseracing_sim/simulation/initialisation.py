from ..horse import RaceEntry
from ..horse_state import HorseState


def base_speed(course_dist: int) -> float:
    return 20.0 - (course_dist - 2000) / 1000


def initialise_horse_states(entries: list[RaceEntry], course_dist: int) -> list[HorseState]:
    base_spd = base_speed(course_dist)
    return list(
        HorseState.from_race_entry(entry, pp, base_spd, course_dist)
        for pp, entry in enumerate(entries, start=1)
    )
