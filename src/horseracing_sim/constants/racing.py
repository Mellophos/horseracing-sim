from enum import Enum, unique


@unique
class RacePhase(Enum):
    EARLY = 0
    MID = 1
    LATE = 2
    FINAL = 3


@unique
class PosKeepMode(Enum):
    INACTIVE = 0
    NORMAL = 1

    SPEED_UP = 2
    OVERTAKE = 3

    PACE_UP = 4
    PACE_DOWN = 5

    PACE_UP_EX = 6
