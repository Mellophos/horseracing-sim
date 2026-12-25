from dataclasses import dataclass, asdict
from typing import Any

from ..constants import PosKeepMode, RacePhase, HORSE_LANE
from ..horse import RaceEntry
from .health import calc_max_hp
from .speed import calc_minimum_speed, calc_base_target_speed


@dataclass(slots=True)
class Position:
    dist: float
    lane: float


@dataclass(slots=True)
class Speed:
    current: float
    target: float
    base_target: float
    minimum: float


@dataclass(slots=True)
class HP:
    current: float
    cons_rate: float


@dataclass(slots=True)
class Lane:
    target: float
    speed_current: float
    speed_target: float
    speed_actual: float


@dataclass(slots=True)
class PositionKeep:
    mode: PosKeepMode = PosKeepMode.NORMAL
    start_dist: float | None = None
    next_check_frame: int | None = None


@dataclass(slots=True)
class HorseState:
    pos: Position
    speed: Speed
    accel: float
    hp: HP
    lane: Lane
    pos_keep: PositionKeep
    is_racing: bool = False
    finish_frames: tuple[int, int] | None = None

    @classmethod
    def from_race_entry(
            cls,
            entry: RaceEntry,
            pp: int,
            base_spd: float,
            course_dist: int,
    ) -> "HorseState":
        lane = (pp * 0.625)
        hp = calc_max_hp(
            strategy=entry.chosen_strat,
            stamina_stat=entry.final_stats.stamina,
            course_dist=course_dist
        )
        min_spd = calc_minimum_speed(
            base_spd=base_spd,
            guts_stat=entry.final_stats.guts
        )
        base_target_spd = calc_base_target_speed(
            base_spd=base_spd,
            strategy=entry.chosen_strat,
            race_phase=RacePhase.EARLY,
            speed_stat=entry.final_stats.speed,
            dist_aptitude=entry.distance_apt
        )

        return cls(
            pos=Position(
                dist=0.0,
                lane=lane,
            ),
            speed=Speed(
                current=3.0,
                target=base_target_spd,
                base_target=base_target_spd,
                minimum=min_spd,
            ),
            accel=0.0,
            hp=HP(
                current=hp,
                cons_rate=0.0,
            ),
            lane=Lane(
                target=0.0,
                speed_current=0.0,
                speed_target=0.0,
                speed_actual=0.0,
            ),
            pos_keep=PositionKeep(),
        )

    def record(self) -> HorseStateSnapshot:
        return HorseStateSnapshot(
            pos=PositionSnapshot(**asdict(self.pos)),
            speed=SpeedSnapshot(**asdict(self.speed)),
            accel=self.accel,
            hp=HPSnapshot(**asdict(self.hp)),
            lane=LaneSnapshot(**asdict(self.lane)),
            pos_keep=PositionKeepSnapshot(**asdict(self.pos_keep)),
            is_racing=self.is_racing,
            finish_frames=self.finish_frames,
        )


@dataclass(frozen=True, slots=True)
class PositionSnapshot:
    dist: float
    lane: float


@dataclass(frozen=True, slots=True)
class SpeedSnapshot:
    current: float
    target: float
    base_target: float
    minimum: float


@dataclass(frozen=True, slots=True)
class HPSnapshot:
    current: float
    cons_rate: float


@dataclass(frozen=True, slots=True)
class LaneSnapshot:
    target: float
    speed_current: float
    speed_target: float
    speed_actual: float


@dataclass(frozen=True, slots=True)
class PositionKeepSnapshot:
    mode: PosKeepMode
    start_dist: float | None
    next_check_frame: int | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode.name,
            "start_dist": self.start_dist,
            "next_check_frame": self.next_check_frame,
        }


@dataclass(frozen=True, slots=True)
class HorseStateSnapshot:
    pos: PositionSnapshot
    speed: SpeedSnapshot
    accel: float
    hp: HPSnapshot
    lane: LaneSnapshot
    pos_keep: PositionKeepSnapshot
    is_racing: bool
    finish_frames: tuple[int, int] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "pos": asdict(self.pos),
            "speed": asdict(self.speed),
            "accel": self.accel,
            "hp": asdict(self.hp),
            "lane": asdict(self.lane),
            "pos_keep": self.pos_keep.to_dict(),
            "is_racing": self.is_racing,
            "finish_frames": self.finish_frames,
        }

# class PositionKeeping(State.Compound):
#     normal = State(value=PosKeepMode.NORMAL, initial=True)
#     inactive = State(value=PosKeepMode.INACTIVE, final=True)
#     speed_up = State(value=PosKeepMode.SPEED_UP)
#     overtake = State(value=PosKeepMode.OVERTAKE)
#     pace_up = State(value=PosKeepMode.PACE_UP)
#     pace_down = State(value=PosKeepMode.PACE_DOWN)
#     pace_up_ex = State(value=PosKeepMode.PACE_UP_EX)
#
#     enter_mode = (
#         normal.to(speed_up)
#         | normal.to(overtake)
#         | normal.to(pace_up)
#         | normal.to(pace_down)
#         | normal.to(pace_up_ex)
#         | normal.to.itself()
#     )
#     to_normal = normal.from_(
#         speed_up,
#         overtake,
#         pace_up,
#         pace_down,
#         pace_up_ex,
#     )
#     deactivate = inactive.from_.any()
#
#
# class Runner(StateChart):
#     waiting = State(initial=True)
#     finished = State(final=True)
#
#     class racing(State.Parallel):
#         position_keep = PositionKeeping
