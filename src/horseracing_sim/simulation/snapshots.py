from dataclasses import dataclass

from ..horse_state import HorseStateSnapshot, HorseState


@dataclass(frozen=True, slots=True)
class FrameSnapshot:
    frame: int
    horse_states: tuple[HorseStateSnapshot, ...]

    @classmethod
    def record(cls, frame: int, horse_states: list[HorseState]):
        return cls(
            frame=frame,
            horse_states=tuple(
                state.record()
                for state in horse_states
            )
        )

    def to_dict(self) -> dict:
        return {
            "frame": self.frame,
            "horse_states": [state.to_dict() for state in self.horse_states]
        }
