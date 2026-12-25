import math
from copy import deepcopy

from .config import SimulationConfig, SimulationInfo
from .course_state import RuntimeCourse
from .horse_state import HorseState
from .perception import Perception
from ..horse import RaceEntry


class Runner:
    def __init__(
            self,
            race_entry: RaceEntry,
            pp: int,
            base_spd: float,
            course: RuntimeCourse,
    ):
        self.pp: int = pp
        self.entry: RaceEntry = race_entry
        self.state: HorseState = HorseState.from_race_entry(
            entry=race_entry,
            pp=pp,
            base_spd=base_spd,
            course_dist=course.distance
        )
        self._initial_state: HorseState = deepcopy(self.state)

        self.course: RuntimeCourse = course
        self.perception: Perception = Perception()

    def first_perception(self, info: SimulationInfo):
        self.perception.update(
            pp=self.pp,
            state=self.state,
            runners=info.runners,
            snapshot=info.snapshot
        )

    def reset_state(self, reset_rng: bool = True):
        self.state = deepcopy(self._initial_state)
        if reset_rng:
            self.entry.reset_rng()

    def update(
            self,
            config: SimulationConfig,
            info: SimulationInfo,
    ):
        observation = self.perception.update(
            pp=self.pp,
            state=self.state,
            runners=info.runners,
            snapshot=info.snapshot
        )
        update_state(self, config.dt)

    def update_finish_state(self, course_dist: int):
        if self.state.pos.dist >= course_dist and self.state.is_racing:
            self.state.is_racing = False


# very temporary
def update_state(runner: Runner, dt: float):
    if runner.state.speed.current < runner.state.speed.target:
        runner.state.accel = (
                0.006 * math.sqrt(500.0 * runner.entry.final_stats.power)
        )
    elif runner.state.speed.current > runner.state.speed.target:
        runner.state.accel = -0.8
    else:
        runner.state.accel = 0.0

    new_spd = runner.state.speed.current + runner.state.accel * dt
    runner.state.pos.dist += ((runner.state.speed.current + new_spd) / 2) * dt
    runner.state.speed.current = new_spd
