import random
from copy import deepcopy
from enum import Enum

from .config import SimulationConfig
from .initialisation import initialise_horse_states
from .snapshots import FrameSnapshot
from ..horse import RaceEntry
from ..horse_state import HorseState
from ..race import Race
from ..utils import derive_seed, random_seed


class SimState(Enum):
    NOT_STARTED = 0
    RUNNING = 1
    FINISHED = 2


class RaceSimulator:
    def __init__(self, race: Race, *, seed: int | None = None, config: SimulationConfig = SimulationConfig()):
        self.config: SimulationConfig = config
        self.state: SimState = SimState.NOT_STARTED
        self.seed: int = seed if seed is not None else random_seed()

        self._race: Race = deepcopy(race)
        self.race_entries: list[RaceEntry] = self._race.race_entries

        self.horse_states: list[HorseState] = initialise_horse_states(
            self.race_entries, self._race.course.distance
        )
        self._initial_horse_states: list[HorseState] = deepcopy(self.horse_states)

        self.current_frame: int = 0
        self.history: list[FrameSnapshot] = [
            FrameSnapshot.record(self.current_frame, self.horse_states)
        ]

        self._rng = random.Random(
            derive_seed(self._race.seed, self.seed)
        )

    def run(self):
        self.start()

        while self.state is SimState.RUNNING:
            self.tick()

    def start(self):
        for state in self.horse_states:
            state.is_racing = True

        self.state = SimState.RUNNING

    def tick(self):
        if self.state is SimState.RUNNING:
            self.step()
            self.update_finish_state()
            self.history.append(
                FrameSnapshot.record(self.current_frame, self.horse_states)
            )

    def step(self):
        self.current_frame += 1

        for entry, state in zip(self.race_entries, self.horse_states):
            if state.is_racing:
                rng = random.Random(entry.seed)
                state.pos.dist += rng.uniform(0.5, 2.0)

    def update_finish_state(self):
        for state in self.horse_states:
            if (
                    state.pos.dist >= self._race.course.distance
                    and state.is_racing
            ):
                state.is_racing = False
                state.finish_frames = (
                    self.current_frame - 1,
                    self.current_frame
                )

        if all(
                not state.is_racing for state in self.horse_states
        ):
            self.state = SimState.FINISHED

    def reset(self):
        self.horse_states = deepcopy(self._initial_horse_states)
        self.current_frame = 0
        self.state = SimState.NOT_STARTED

        self._rng = random.Random(
            derive_seed(self._race.seed, "simulator")
        )

        self.history = [
            FrameSnapshot.record(0, self.horse_states)
        ]
