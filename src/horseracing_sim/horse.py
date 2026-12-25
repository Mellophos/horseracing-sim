import random
from dataclasses import dataclass

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
    field_validator,
    field_serializer,
)

from .constants import (
    Surface,
    Grade,
    DistanceCat,
    Strategy,
    Mood,
    GroundCond,
    StrategySelectionMode,
    HorseID,
)
from .modifiers import MOOD_MOD, SURFACE_SPEED, SURFACE_POWER, GRADE_WIT
from .utils import clamp, soft_cap, random_seed


def stat_clamp(stat: float) -> float:
    return clamp(stat, 1, 2500)


def derive_grade(
        primary: Grade,
        secondary: Grade,
        primary_weight: float = 0.6,
        secondary_weight: float = 0,
) -> Grade:
    if secondary_weight == 0:
        secondary_weight = 1 - primary_weight
    value = (
            primary.value * primary_weight
            + secondary.value * secondary_weight
    )
    return Grade(round(value))


class Stats(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    speed: float = Field(ge=1, le=2500)
    stamina: float = Field(ge=1, le=2500)
    power: float = Field(ge=1, le=2500)
    guts: float = Field(ge=1, le=2500)
    wit: float = Field(ge=1, le=2500)


class Aptitudes(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    surfaces: dict[Surface, Grade]
    distances: dict[DistanceCat, Grade]
    strategies: dict[Strategy, Grade]

    @model_validator(mode="before")
    @classmethod
    def convert_string_keys_to_enum_values(cls, data):
        if not isinstance(data, dict):
            return data

        data = dict(data)

        enum_mappings = {
            "surfaces": Surface,
            "distances": DistanceCat,
            "strategies": Strategy,
        }

        for field_name, enum_cls in enum_mappings.items():
            if field_name in data and isinstance(data[field_name], dict):
                converted_dict = {}
                for k, v in data[field_name].items():
                    try:
                        enum_member = enum_cls[str(k).upper()]
                        converted_dict[enum_member.value] = v
                    except KeyError:
                        converted_dict[k] = v

                data[field_name] = converted_dict
        return data

    @field_validator("surfaces", mode="after")
    @classmethod
    def derive_artificial_surface_aptitude(cls, data):
        if Surface.ARTIFICIAL not in data.keys():
            turf = data.get(Surface.TURF)
            dirt = data.get(Surface.DIRT)

            if turf is not None and dirt is not None:
                data[Surface.ARTIFICIAL] = derive_grade(turf, dirt)

        return data

    @field_validator("strategies", mode="after")
    @classmethod
    def derive_runaway_strategy_aptitude(cls, data):
        if Strategy.RUNAWAY not in data.keys():
            front = data.get(Strategy.FRONT)
            pace = data.get(Strategy.PACE)

            if front is not None and pace is not None:
                data[Strategy.RUNAWAY] = derive_grade(front, pace, 0.6)

        return data

    @field_serializer("surfaces")
    def serialize_surface_aptitude(self, surfaces: dict[Surface, Grade]):
        return {
            surface.name.lower(): grade.value
            for surface, grade in surfaces.items()
        }

    @field_serializer("distances")
    def serialize_distance_aptitude(self, distances: dict[DistanceCat, Grade]):
        return {
            dist.name.lower(): grade.value
            for dist, grade in distances.items()
        }

    @field_serializer("strategies")
    def serialize_strategy_aptitude(self, strategies: dict[Strategy, Grade]):
        return {
            strat.name.lower(): grade.value
            for strat, grade in strategies.items()
        }


class Horse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
    )

    version: str = Field(pattern=r"^horse-[0-9]+\.[0-9]+\.[0-9]+$")
    id: HorseID
    name: str = Field(min_length=2, max_length=18)
    stats: Stats
    aptitudes: Aptitudes


@dataclass
class Entry:
    horse: Horse
    chosen_strat: Strategy | StrategySelectionMode
    mood: Mood | None = None


@dataclass
class RaceEntry:
    horse: Horse

    chosen_strat: Strategy
    mood: Mood

    distance_apt: Grade
    surface_apt: Grade
    strategy_apt: Grade

    base_stats: Stats
    final_stats: Stats

    seed: int
    _rng: random.Random

    scratched: bool = False

    @classmethod
    def from_entry(
            cls,
            entry: Entry,
            distance_cat: DistanceCat,
            surface: Surface,
            ground_condition: GroundCond,
            *,
            scratched: bool = False,
            seed: int | None = None,
    ) -> RaceEntry:
        if seed is None:
            seed = random_seed()
        rng = random.Random(seed)

        horse = entry.horse

        if isinstance(entry.chosen_strat, Strategy):
            chosen_strat = entry.chosen_strat
        else:
            chosen_strat = Strategy.choose(
                entry.chosen_strat,
                horse.aptitudes.strategies,
                seed=seed,
            )

        if entry.mood is not None:
            mood = entry.mood
        else:
            mood = rng.choice(list(Mood))

        dist_aptitude = horse.aptitudes.distances[distance_cat]
        surf_aptitude = horse.aptitudes.surfaces[surface]
        strat_aptitude = horse.aptitudes.strategies[chosen_strat]

        mood_coef = MOOD_MOD[mood]

        raw_stats = {
            k: stat_clamp(soft_cap(v, 1200, 0.5))
            for k, v in horse.stats.model_dump().items()
        }

        base_stats = Stats(
            **{
                k: stat_clamp(v * mood_coef)
                for k, v in raw_stats.items()
            },
        )

        final_stats = Stats(
            speed=stat_clamp(
                base_stats.speed + SURFACE_SPEED[surface][ground_condition],
            ),
            stamina=stat_clamp(base_stats.stamina),
            power=stat_clamp(
                base_stats.power + SURFACE_POWER[surface][ground_condition],
            ),
            guts=stat_clamp(base_stats.guts),
            wit=stat_clamp(
                base_stats.wit + GRADE_WIT[strat_aptitude],
            ),
        )

        return cls(
            horse=horse,
            chosen_strat=chosen_strat,
            mood=mood,
            distance_apt=dist_aptitude,
            surface_apt=surf_aptitude,
            strategy_apt=strat_aptitude,
            base_stats=base_stats,
            final_stats=final_stats,
            scratched=scratched,
            seed=seed,
            _rng=rng,
        )

    def reset_rng(self):
        self._rng.seed(self.seed)
