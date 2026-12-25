from .modifier_table import ModifierTable
from ..constants import GroundCond, Mood, Surface, Grade, Strategy, PosKeepMode, RacePhase

MOOD_MOD = ModifierTable(
    name="Mood Multiplier",
    source="pg. 5 [Base Stats]",
    values={
        Mood.AWFUL: 0.96,
        Mood.BAD: 0.98,
        Mood.NORMAL: 1.00,
        Mood.GOOD: 1.02,
        Mood.GREAT: 1.04,
    },
    expected_keys=frozenset(Mood),
)

SURFACE_POWER = ModifierTable(
    name="Surface-Power Modifier",
    source="pg.6 [Ground Modifier for Power]",
    values={
        Surface.TURF: {
            GroundCond.FIRM: 0,
            GroundCond.GOOD: -50,
            GroundCond.SOFT: -50,
            GroundCond.HEAVY: -50
        },
        Surface.DIRT: {
            GroundCond.FIRM: -100,
            GroundCond.GOOD: -50,
            GroundCond.SOFT: -100,
            GroundCond.HEAVY: -100
        },
        Surface.ARTIFICIAL: {
            GroundCond.FIRM: -5,
            GroundCond.GOOD: 0,
            GroundCond.SOFT: -5,
            GroundCond.HEAVY: -10,
        }
    },
    expected_keys=frozenset(Surface),
)

SURFACE_SPEED = ModifierTable(
    name="Surface-Speed Modifier",
    source="pg.6 [Ground Modifier for Speed]",
    values={
        Surface.TURF: {
            GroundCond.FIRM: 0,
            GroundCond.GOOD: 0,
            GroundCond.SOFT: 0,
            GroundCond.HEAVY: -50
        },
        Surface.DIRT: {
            GroundCond.FIRM: 0,
            GroundCond.GOOD: 0,
            GroundCond.SOFT: 0,
            GroundCond.HEAVY: -50
        },
        Surface.ARTIFICIAL: {
            GroundCond.FIRM: -10,
            GroundCond.GOOD: -10,
            GroundCond.SOFT: -10,
            GroundCond.HEAVY: -10
        }
    },
    expected_keys=frozenset(Surface),
)

GRADE_WIT = ModifierTable(
    name="Grade-Wit Multiplier",
    source="pg.6 [Strategy Proficiency Modifier]",
    values={
        Grade.S: 1.1,
        Grade.A: 1.0,
        Grade.B: 0.85,
        Grade.C: 0.75,
        Grade.D: 0.6,
        Grade.E: 0.4,
        Grade.F: 0.2,
        Grade.G: 0.1,
    },
    expected_keys=frozenset(Grade),
)

STRAT_PHASE = ModifierTable(
    name="Strategy-Phase Multiplier",
    source="pg.8 [Strategy Phase Modifier]",
    values={
        Strategy.RUNAWAY: {
            RacePhase.EARLY: 1.063,
            RacePhase.MID: 0.962,
            RacePhase.LATE: 0.95,
            RacePhase.FINAL: 0.95,
        },
        Strategy.FRONT: {
            RacePhase.EARLY: 1.000,
            RacePhase.MID: 0.980,
            RacePhase.LATE: 0.962,
            RacePhase.FINAL: 0.962,
        },
        Strategy.PACE: {
            RacePhase.EARLY: 0.978,
            RacePhase.MID: 0.991,
            RacePhase.LATE: 0.975,
            RacePhase.FINAL: 0.975
        },
        Strategy.LATE: {
            RacePhase.EARLY: 0.938,
            RacePhase.MID: 0.998,
            RacePhase.LATE: 0.994,
            RacePhase.FINAL: 0.994
        },
        Strategy.END: {
            RacePhase.EARLY: 0.931,
            RacePhase.MID: 1.000,
            RacePhase.LATE: 1.000,
            RacePhase.FINAL: 1.000
        },
    },
    expected_keys=frozenset(Strategy),
)

STRAT_HP = ModifierTable(
    name="Strategy Multiplier",
    source="pg.12 [Strategy Coefficient",
    values={
        Strategy.RUNAWAY: 0.86,
        Strategy.FRONT: 0.95,
        Strategy.PACE: 0.89,
        Strategy.LATE: 1.0,
        Strategy.END: 0.995
    },
    expected_keys=frozenset(Strategy),
)

GRADE_DIST = ModifierTable(
    name="Grade-Distance Multiplier",
    source="pg.8 [Distance Proficiency Modifier]",
    values={
        Grade.S: 1.05,
        Grade.A: 1.0,
        Grade.B: 0.9,
        Grade.C: 0.8,
        Grade.D: 0.6,
        Grade.E: 0.4,
        Grade.F: 0.2,
        Grade.G: 0.1,
    },
    expected_keys=frozenset(Grade),
)

POS_KEEP_MOD = ModifierTable(
    name="Position Keep Modifier",
    source="pg.25-27 [Position Keeping]",
    values={
        PosKeepMode.INACTIVE: (1.000, 1.000),
        PosKeepMode.NORMAL: (1.000, 1.000),
        PosKeepMode.SPEED_UP: (1.040, 1.040),
        PosKeepMode.OVERTAKE: (1.050, 1.050),
        PosKeepMode.PACE_UP: (1.040, 1.040),
        PosKeepMode.PACE_DOWN: (0.945, 0.915),
        PosKeepMode.PACE_UP_EX: (2.000, 2.000),
    },
    expected_keys=frozenset(PosKeepMode),
)
