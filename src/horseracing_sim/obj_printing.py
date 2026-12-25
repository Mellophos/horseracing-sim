from dataclasses import dataclass

from .constants import BASHIN
from .race import Race
from .simulation.runner import Runner
from .simulation.simulator import RaceSimulator
from .utils import inverse_lerp, bracket


def format_race_card_header(race: Race, title: str, width: int = 53) -> list[str]:
    course = race.course

    line_1 = (f"{race.name.upper()}"
              f"{f'  {race.grade}' if race.grade else ''}")
    line_2 = race.class_
    line_3 = (
        f"{course.name.upper()}  "
        f"{course.surface.name.capitalize()} "
        f"{f'({course.layout.capitalize()}) '
        if course.layout.lower() != 'main' else ''} "
        f"{course.distance}m ({course.distance_cat.name.capitalize()})"
    )
    line_4 = (
        f"{len(race.entries)} Rnrs  "
        f"{race.season.name.capitalize()}  "  # type: ignore
        f"{race.weather.name.capitalize()}  "  # type: ignore
        f"{race.ground_condition.name.capitalize()}"  # type: ignore
    )

    width = max(width, *(
        len(line) + 2 for line in (title, line_1, line_2, line_3, line_4)
    ))
    border = "─" * width

    return [
        f"┌{border}┐",
        *(f"│{line.center(width)}│" for line in
          (title, line_1, line_2, line_3, line_4)),
    ]


def format_entries_table(race: Race) -> list[str]:
    border = "┌" + "─" * 31 + "┬" + "─" * 10 + "┬" + "─" * 8 + "┐"
    header = "│[BK][PP] HORSE............. -> │ STRATEGY │ MOOD   │"
    footer = "└" + "─" * 31 + "┴" + "─" * 10 + "┴" + "─" * 8 + "┘"

    runners = [border, header]

    for pp, entry in enumerate(race.race_entries, start=1):
        if entry.scratched:
            runners.append(
                f"│\033[9m[{bracket(pp, len(race.entries)):<2}][{pp:<2}] "
                f"{entry.horse.name:.<18} -> │ "
                f"{entry.chosen_strat.name.capitalize():<8} │ "
                f"{entry.mood.name.capitalize():<6} \033[0m│"
            )
            continue

        runners.append(
            f"│[{bracket(pp, len(race.entries)):<2}][{pp:<2}] "
            f"{entry.horse.name:.<18} -> │ "
            f"{entry.chosen_strat.name.capitalize():<8} │ "
            f"{entry.mood.name.capitalize():<6} │"
        )

    runners.append(footer)
    return runners


def race_card(race: Race) -> str:
    result = format_race_card_header(race, "RACE CARD")
    result.extend(
        f"│{l}│"
        for l in format_entries_table(race)
    )
    result.append("└" + "─" * 53 + "┘")
    return "\n".join(result)


MARGIN_THRESHOLDS = (
    (0.2, 'nse'),
    (0.4, 'hd'),
    (0.8, 'nk'),
    (BASHIN / 2, '1/2'),
    (BASHIN * 3 / 4, '3/4'),
    (BASHIN, '1')
)


@dataclass
class RaceResult:
    runner: Runner
    finish_time: float
    post_position: int


def results_table(sim: RaceSimulator) -> str:
    result = format_race_card_header(sim.race, "RESULTS", 57)
    result.extend(
        f"│{l.center(57)}│"
        for l in format_results_table(sim)
    )
    result.append("└" + "─" * 57 + "┘")
    return '\n'.join(result)


def format_results_table(sim: RaceSimulator) -> list[str]:
    placings = get_final_placings(sim)

    border = "┌" + "─" * 32 + "┬" + "─" * 11 + "┬" + "─" * 8 + "┐"
    header = "│[FP][BK][PP] HORSE............. │ FIN. TIME │ MARGIN │"
    footer = "└" + "─" * 32 + "┴" + "─" * 11 + "┴" + "─" * 8 + "┘"

    results = [border, header]

    for position, result in enumerate(placings, start=1):
        results.append(
            format_result_row(
                position=position,
                pp=result.post_position,
                name=result.runner.entry.horse.name,
                finish_time=format_finish_time(result.finish_time),
                margin=get_margin(placings, position),
                runner_count=len(sim.runners),
            )
        )
    results.append(footer)
    return results


def get_final_placings(sim: RaceSimulator) -> list[RaceResult]:
    placings = []

    for pp, runner in enumerate(sim.runners, start=1):
        finish_time = get_finish_time(sim, pp, runner)
        placings.append(RaceResult(runner, finish_time, pp))

    return sorted(placings, key=lambda x: x.finish_time)


def get_finish_time(sim: RaceSimulator, runner_index: int, runner) -> float:
    finish_frames = runner.state.finish_frames

    distance_1 = (
        sim.history[finish_frames[0]]
        .horse_states[runner_index]
        .pos.dist
    )

    distance_2 = (
        sim.history[finish_frames[1]]
        .horse_states[runner_index]
        .pos.dist
    )

    subframe = finish_frames[0] + inverse_lerp(
        distance_1, distance_2, sim.race.course.distance
    )

    return subframe * sim.config.dt


def get_margin(placings, position: int) -> str:
    if position == 1:
        return ''

    finish_time = placings[position - 1].finish_time
    previous_finish_time = placings[position - 2].finish_time

    finish_time_diff = (finish_time - previous_finish_time) * 15

    return format_margin(finish_time_diff)


def format_margin(finish_time_diff: float) -> str:
    if finish_time_diff < BASHIN:
        return get_short_margin(finish_time_diff)

    length, sublength = divmod(finish_time_diff, BASHIN)
    length = int(length)

    if sublength >= BASHIN * 3 / 4:
        return f'{length}.3/4'

    if sublength >= BASHIN / 2:
        return f'{length}.1/2'

    if sublength >= BASHIN / 4:
        return f'{length}.1/4'

    return f'{length}'


def get_short_margin(finish_time_diff: float) -> str:
    for maximum, margin_name in MARGIN_THRESHOLDS:
        if finish_time_diff <= maximum:
            return margin_name
    raise ValueError(
        f'No short margin found for {finish_time_diff=}'
    )


def format_finish_time(finish_time: float) -> str:
    minutes, seconds = divmod(finish_time, 60)
    return f'{int(minutes):>2}:{round(seconds, 1):<6}'


def format_result_row(
        position: int,
        pp: int,
        name: str,
        finish_time: str,
        margin: str,
        runner_count: int
) -> str:
    return (
        f'│[{position:<2}][{bracket(pp, runner_count)} ][{pp:<2}] '
        f'{name:.<18} │ '
        f'{finish_time} │{margin:^8}│'
    )
