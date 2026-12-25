from dataclasses import dataclass
from typing import TYPE_CHECKING

from .snapshots import RaceSnapshot

if TYPE_CHECKING:
    from .runner import Runner


@dataclass(frozen=True, slots=True)
class SimulationConfig:
    frame_rate: int = 15

    @property
    def dt(self) -> float:
        return 1.0 / self.frame_rate


@dataclass(frozen=True, slots=True)
class SimulationInfo:
    runners: tuple[Runner, ...]
    snapshot: RaceSnapshot
