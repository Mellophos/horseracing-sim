from dataclasses import dataclass
from typing import TYPE_CHECKING

from .horse_state import HorseStateSnapshot

if TYPE_CHECKING:
    from .runner import Runner


@dataclass(frozen=True, slots=True)
class RaceSnapshot:
    frame: int
    horse_states: dict[int, HorseStateSnapshot]

    @classmethod
    def record(cls, frame: int, runners: tuple[Runner, ...]):
        return cls(
            frame=frame,
            horse_states=dict(
                {
                    rnr.pp: rnr.state.record()
                    for rnr in runners
                }
            )
        )

    def to_dict(self) -> dict:
        return {
            "frame": self.frame,
            "horse_states": [
                {pp: state.to_dict()}
                for pp, state in self.horse_states.items()
            ],
        }
