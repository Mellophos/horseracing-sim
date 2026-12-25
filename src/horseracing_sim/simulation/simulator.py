import random
from copy import deepcopy
from enum import Enum

from .config import SimulationConfig, SimulationInfo
from .course_state import RuntimeCourse
from .initialisation import initialise_horse_states, initialise_runtime_course
from .runner import Runner
from .snapshots import RaceSnapshot
from ..horse import RaceEntry
from ..race import Race
from ..utils import derive_seed


class SimState(Enum):
    NOT_STARTED = 0
    RUNNING = 1
    FINISHED = 2


class RaceSimulator:
    def __init__(
            self,
            race: Race,
            *,
            seed: int | None = None,
            config: SimulationConfig | None = None
    ):
        self.config: SimulationConfig = config if config is not None else SimulationConfig()
        self.state: SimState = SimState.NOT_STARTED

        self.race: Race = deepcopy(race)
        self.race_entries: list[RaceEntry] = self.race.race_entries

        self.course: RuntimeCourse = initialise_runtime_course(self.race)

        self.runners: tuple[Runner, ...] = initialise_horse_states(
                self.race_entries, self.course
            )
        for rnr in self.runners:
            rnr.reset_state()

        self.current_frame: int = 0
        initial_race_state = RaceSnapshot.record(self.current_frame, self.runners)
        self.history: list[RaceSnapshot] = [initial_race_state]
        self.previous_frame: RaceSnapshot = initial_race_state

        self.seed: int = seed if seed is not None else derive_seed(self.race.seed, "simulator")
        self._rng: random.Random = random.Random(self.seed)

        for rnr in self.runners:
            rnr.first_perception(
                SimulationInfo(
                    self.runners,
                    self.previous_frame,
                )
            )

    def run(self):
        self.start()

        while self.state is SimState.RUNNING:
            self.tick()

    def start(self):
        if self.state is SimState.NOT_STARTED:
            for rnr in self.runners:
                rnr.state.is_racing = True

            self.state = SimState.RUNNING

    def tick(self):
        if self.state is SimState.RUNNING:
            self.step()
            self.update_finish_state()
            current_race_state = RaceSnapshot.record(self.current_frame, self.runners)
            self.history.append(current_race_state)
            self.previous_frame = deepcopy(current_race_state)

    def step(self):
        self.current_frame += 1

        for rnr in self.runners:
            if rnr.state.is_racing:
                rnr.update(
                    config=self.config,
                    info=SimulationInfo(
                        self.runners,
                        self.previous_frame,
                    )
                )

    def update_finish_state(self):
        for rnr in self.runners:
            if (
                    rnr.state.pos.dist >= self.race.course.distance
                    and rnr.state.is_racing
            ):
                rnr.state.is_racing = False
                rnr.state.finish_frames = (
                    self.current_frame - 1,
                    self.current_frame
                )

        if all(
                not rnr.state.is_racing for rnr in self.runners
        ):
            self.state = SimState.FINISHED

    def reset(
            self,
            *,
            reset_rng: bool = True
    ):
        self.current_frame = 0
        self.state = SimState.NOT_STARTED

        for rnr in self.runners:
            rnr.reset_state(reset_rng)

        initial_race_state = RaceSnapshot.record(self.current_frame, self.runners)
        self.history = [initial_race_state]
        self.previous_frame = deepcopy(initial_race_state)

        for rnr in self.runners:
            rnr.first_perception(
                SimulationInfo(
                    self.runners,
                    self.previous_frame,
                )
            )

        if reset_rng:
            self._rng.seed(self.seed)
