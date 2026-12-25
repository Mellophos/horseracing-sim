from dataclasses import dataclass
from typing import TYPE_CHECKING

from .horse_state import HorseState, HorseStateSnapshot
from .snapshots import RaceSnapshot
from ..constants import Strategy, HORSE_LANE

if TYPE_CHECKING:
    from .runner import Runner


class Perception:
    def __init__(self):
        # [ ] Calculate horse visibility
        self.visibility: float = 20

    def update(
            self,
            pp: int,
            state: HorseState,
            runners: tuple[Runner, ...],
            snapshot: RaceSnapshot,
    ) -> HorsePerception:
        current_dist = state.pos.dist
        current_lane = state.pos.lane
        current_speed = state.speed.current

        runners_ahead = []
        runners_behind = []

        blocked_front = False
        blocked_left = False
        blocked_right = False

        nearest_ahead = None
        nearest_behind = None
        nearest_left = None
        nearest_right = None

        for other_pp, other_state in snapshot.horse_states.items():
            if other_pp == pp:
                continue

            relative_dist = current_dist - other_state.pos.dist
            relative_lane = current_lane - other_state.pos.lane
            relative_spd = current_speed - other_state.speed.current

            observation = RunnerObservation(
                runner_pp=other_pp,
                state=other_state,
                strategy=runners[other_pp - 1].entry.chosen_strat,
                relative_dist=relative_dist,
                relative_lane=relative_lane,
                relative_spd=relative_spd,
                is_visible=rnr_is_visible(
                    self.visibility, relative_dist, relative_lane
                ),
            )

            if relative_dist > 0:
                runners_ahead.append(observation)
            else:
                runners_behind.append(observation)

            blocked_front |= rnr_is_blocking_front(relative_dist, relative_lane)
            blocked_left |= rnr_is_blocking_left(relative_dist, relative_lane)
            blocked_right |= rnr_is_blocking_right(relative_dist, relative_lane)

            if relative_dist < 0:
                if nearest_ahead is None or relative_dist > nearest_ahead.relative_dist:
                    nearest_ahead = observation

            elif relative_dist > 0:
                if nearest_behind is None or relative_dist < nearest_behind.relative_dist:
                    nearest_behind = observation

            if relative_lane > 0:
                if nearest_left is None or relative_lane < nearest_left.relative_lane:
                    nearest_left = observation

            elif relative_lane < 0:
                if nearest_right is None or relative_lane > nearest_right.relative_lane:
                    nearest_right = observation

        return HorsePerception(
            runners_ahead=tuple(runners_ahead),
            runners_behind=tuple(runners_behind),
            blocked_front=blocked_front,
            blocked_left=blocked_left,
            blocked_right=blocked_right,
            nearest_ahead=nearest_ahead,
            nearest_behind=nearest_behind,
            nearest_left=nearest_left,
            nearest_right=nearest_right,
        )


@dataclass(frozen=True)
class RunnerObservation:
    runner_pp: int
    state: HorseStateSnapshot

    strategy: Strategy

    relative_dist: float
    relative_lane: float
    relative_spd: float

    is_visible: bool


@dataclass(frozen=True)
class HorsePerception:
    runners_ahead: tuple[RunnerObservation, ...]
    runners_behind: tuple[RunnerObservation, ...]

    blocked_front: bool
    blocked_left: bool
    blocked_right: bool

    nearest_ahead: RunnerObservation | None
    nearest_behind: RunnerObservation | None
    nearest_left: RunnerObservation | None
    nearest_right: RunnerObservation | None


def rnr_is_visible(
        visibility: float,
        relative_dist: float,
        relative_lane: float
) -> bool:
    cond1 = 0 <= relative_dist <= visibility
    cond2 = abs(relative_lane) <= (
            (
                    (relative_dist / visibility)
                    * 11.5 * HORSE_LANE
                    + 2 * HORSE_LANE
            ) / 2
    )

    return cond1 and cond2


def rnr_is_blocking_front(
        relative_dist: float,
        relative_lane: float
) -> bool:
    cond1 = 0.4 < relative_dist < 3.2
    cond2 = abs(relative_lane) <= (
            0.8 - 0.4 * (
            relative_dist / 4
    ) * 1.5 * HORSE_LANE
    )

    return cond1 and cond2


def rnr_is_blocking_left(
        relative_dist: float,
        relative_lane: float
) -> bool:
    cond1 = -2 < relative_dist < 1.05
    cond2 = 0 < relative_lane < 2 * HORSE_LANE
    return cond1 and cond2


def rnr_is_blocking_right(
        relative_dist: float,
        relative_lane: float
) -> bool:
    cond1 = -2 < relative_dist < 1.05
    cond2 = -2 * HORSE_LANE < relative_lane < 0
    return cond1 and cond2
