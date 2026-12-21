from .modifier_table import ModifierTable
from ..constants import GroundCond, Mood, Surface, Grade, Strategy

MOOD = ModifierTable(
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
        Strategy.RUNAWAY: (1.063, 0.962, 0.95, 0.95),
        Strategy.FRONT: (1.000, 0.980, 0.962, 0.962),
        Strategy.PACE: (0.978, 0.991, 0.975, 0.975),
        Strategy.LATE: (0.938, 0.998, 0.994, 0.994),
        Strategy.END: (0.931, 1.000, 1.000, 1.000),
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