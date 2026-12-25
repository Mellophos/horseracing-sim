from enum import Enum, unique
from typing import Any


@unique
class DistanceCat(Enum):
    SPRINT = (0, 1000, 1300)
    MILE = (1, 1301, 1899)
    INTERMEDIATE = (2, 1900, 2100)
    LONG = (3, 2101, 2700)
    EXTENDED = (4, 2701, 5000)

    def __init__(self, value, min_dist, max_dist):
        self._value_ = value
        self.min_dist = min_dist
        self.max_dist = max_dist

    @classmethod
    def from_dist(cls, distance: int) -> "DistanceCat":
        for category in cls:
            if category.min_dist <= distance <= category.max_dist:
                return category
        raise ValueError(f"Distance {distance} out of categorisation range")


@unique
class Surface(Enum):
    TURF = 0
    DIRT = 1
    ARTIFICIAL = 2

    @classmethod
    def validate(
            cls,
            value: Any
    ) -> "Surface":
        if isinstance(value, Surface):
            return value

        if isinstance(value, int):
            return Surface(value)

        if isinstance(value, str):
            try:
                return Surface(int(value))
            except ValueError:
                try:
                    return Surface[value.upper()]
                except KeyError:
                    raise ValueError(
                        f"Invalid surface: {value!r}. "
                    )

        raise ValueError(  # type: ignore[unreachable-code]
            f"Invalid surface: {value!r}. "
        )


@unique
class Season(Enum):
    SPRING = 0
    SUMMER = 1
    AUTUMN = 2
    WINTER = 3


@unique
class Weather(Enum):
    SUNNY = 0
    CLOUDY = 1
    LIGHT_RAIN = 2
    HEAVY_RAIN = 3
    SNOWING = 4


@unique
class GroundCond(Enum):
    FIRM = 0
    GOOD = 1
    SOFT = 2
    HEAVY = 3
