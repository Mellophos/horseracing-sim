import math

from ..constants import Strategy, RacePhase, Grade, PosKeepMode
from ..modifiers import STRAT_PHASE, GRADE_DIST, POS_KEEP_MOD


def calc_base_speed(course_dist: int) -> float:
    return 20.0 - (course_dist - 2000) / 1000


def calc_minimum_speed(base_spd: float, guts_stat: float) -> float:
    return 0.85 * base_spd + math.sqrt(200 * guts_stat) * 0.001


def calc_base_target_speed(
        base_spd: float,
        strategy: Strategy,
        race_phase: RacePhase,
        speed_stat: float,
        dist_aptitude: Grade
) -> float:
    strat_phase_coef = STRAT_PHASE[strategy][race_phase]
    dist_prof_mod = GRADE_DIST[dist_aptitude]

    if race_phase.value <= 1:
        return base_spd * strat_phase_coef
    else:
        return (
            base_spd * strat_phase_coef
            + math.sqrt(500 * speed_stat) * dist_prof_mod
            * 0.002
        )


def calc_position_keep_coefficient(
        mode: PosKeepMode,
        race_phase: RacePhase,
) -> float:
    pos_keep_coef = POS_KEEP_MOD[mode]
    if race_phase is RacePhase.MID:
        return pos_keep_coef[0]
    else:
        return pos_keep_coef[1]


def calc_target_speed():
    # [ ] determine Phase
    # [ ] calculate BaseSpeed
    # [ ] calculate BaseTargetSpeed
    # [ ] apply PositionKeepCoef
    # [ ] apply ForceInModifier
    # [ ] apply SlopeModifier
    # [ ] apply MoveLaneModifier
    # [ ] clamp result (MinimumSpeed <= TargetSpeed <= 30)
    pass

