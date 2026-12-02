import random
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator, PrivateAttr
)

from ..constants import GroundCond, Season, Weather
from ..models.course import Course
from ..models.horse import Entry, RaceEntry
from ..utils import derive_seed, random_seed, bracket


class Race(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        arbitrary_types_allowed=True,
    )

    name: str = Field(min_length=1)
    grade: str = ""

    season: Season | None = None
    weather: Weather | None = None
    ground_condition: GroundCond | None = None

    course: Course

    entries: tuple[Entry, ...]
    seed: int = Field(default_factory=random_seed)

    race_entries: tuple[RaceEntry, ...] = Field(default_factory=tuple)

    _rng: random.Random = PrivateAttr()

    @model_validator(mode="before")
    @classmethod
    def convert_entries(cls, data: Any) -> Any:
        if isinstance(data, dict):
            data = data.copy()
            if "entries" in data:
                data["entries"] = tuple(data["entries"])

        return data

    @model_validator(mode="after")
    def initialise_fields(self) -> "Race":
        rng = random.Random(self.seed)

        if self.season is None:
            object.__setattr__(self, "season", rng.choice(list(Season)))

        if self.weather is None:
            object.__setattr__(self, "weather", rng.choice(list(Weather)))

        if self.ground_condition is None:
            object.__setattr__(self, "ground_condition", rng.choice(list(GroundCond)))

        self._rng = rng

        object.__setattr__(
            self,
            "race_entries",
            tuple(
                RaceEntry.from_entry(
                    entry,
                    self.course.distance_cat,
                    self.course.surface,
                    self.ground_condition,
                    seed=derive_seed(self.seed, entry.horse.id, idx),
                )
                for idx, entry in enumerate(self.entries)
            )
        )

        return self

    def __str__(self) -> str:
        result = [
            f"{self.name} {f'({self.grade})' if self.grade != "" else ""}",
            f"{self.course.name}  "
            f"{self.course.surface.name.capitalize()} "
            f"{f'({self.course.layout.capitalize()})  ' if self.course.layout != 'main' else '  '}"
            f"{self.course.distance}m ("
            f"{self.course.distance_cat.name.capitalize()})",
            f"{self.season.name.capitalize()}  "
            f"{self.weather.name.capitalize()}  "
            f"{self.ground_condition.name.capitalize()}",
            f"[BK][PP] HORSE............. -> | STRATEGY | MOOD   |"
        ]
        for pp, entry in enumerate(self.race_entries, start=1):
            result.append(
                f"[{bracket(pp, len(self.race_entries)):<2}][{pp:<2}] "
                f"{entry.horse.name:.<18} -> | "
                f"{entry.chosen_strat.name.capitalize():<8} | "
                f"{entry.mood.name.capitalize():<6} |"
            )
        return "\n".join(result)
