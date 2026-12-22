from dataclasses import dataclass

from ..constants import FRAME_RATE


@dataclass(frozen=True, slots=True)
class SimulationConfig:
    fps: int = FRAME_RATE

    @property
    def dt(self) -> float:
        return 1.0 / self.fps
