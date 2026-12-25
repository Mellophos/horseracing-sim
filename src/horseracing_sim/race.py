import random
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
    PrivateAttr,
    field_serializer
)
from pydantic_core.core_schema import FieldSerializationInfo

from . import assets
from .constants import GroundCond, Season, Weather
from .course import Course
from .horse import Entry, RaceEntry, Horse
from .utils import derive_seed, random_seed


class Race(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        arbitrary_types_allowed=True,
        serialize_by_alias=True,
    )

    name: str = Field(min_length=1)
    grade: str = ""
    class_: str = Field(serialization_alias="class")

    season: Season | None = None
    weather: Weather | None = None
    ground_condition: GroundCond | None = None

    course: Course

    entries: tuple[Entry, ...]
    seed: int = Field(default_factory=random_seed)

    race_entries: list[RaceEntry] = Field(default_factory=list, exclude=True)

    _rng: random.Random = PrivateAttr()

    @model_validator(mode="before")
    @classmethod
    def resolve_references(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        data = data.copy()

        if isinstance(data.get("course"), str):
            try:
                course = assets.course.get(data["course"])
            except FileNotFoundError as e:
                raise ValueError(
                    f"Failed to resolve course {data['course']!r}: {e}"
                )

            course = Course.model_validate(course)
            data["course"] = course

        if "entries" in data:
            resolved_entries = []

            for entry in data["entries"]:
                if not isinstance(entry, dict):
                    resolved_entries.append(entry)
                    continue

                entry = entry.copy()

                horse_id = entry.pop("horse_id")
                try:
                    horse = assets.horse.get(horse_id)
                except FileNotFoundError as e:
                    raise ValueError(
                        f"Failed to resolve horse {horse_id!r}: {e}"
                    )

                horse = Horse.model_validate(horse)

                resolved_entries.append(
                    Entry(
                        horse=horse,
                        **entry
                    )
                )

            data["entries"] = tuple(resolved_entries)

        if isinstance(data.get("season"), int):
            data["season"] = Season(data["season"])

        if isinstance(data.get("weather"), int):
            data["weather"] = Weather(data["weather"])

        if isinstance(data.get("ground_condition"), int):
            data["ground_condition"] = GroundCond(data["ground_condition"])

        if "class" in data.keys():
            data["class_"] = data.pop("class")

        return data

    @model_validator(mode="after")
    def initialise_fields(self) -> "Race":
        rng = random.Random(self.seed)

        if self.season is None:
            object.__setattr__(
                self,
                "season",
                rng.choice(list(Season)))

        if self.weather is None:
            object.__setattr__(
                self,
                "weather",
                rng.choice(list(Weather)))

        if self.ground_condition is None:
            object.__setattr__(
                self,
                "ground_condition",
                rng.choice(list(GroundCond)))

        self._rng = rng

        object.__setattr__(
            self,
            "race_entries",
            list(
                RaceEntry.from_entry(
                    entry,
                    self.course.distance_cat,
                    self.course.surface,
                    self.ground_condition,  # type: ignore
                    seed=derive_seed(self.seed, entry.horse.id, idx),
                )
                for idx, entry in enumerate(self.entries)
            )
        )

        return self

    @field_serializer("entries")
    def serialize_entries(
            self, entries: tuple[Entry, ...],
            info: FieldSerializationInfo
    ):
        if info.context and info.context.get("mode") == "storage":
            return [
                {
                    "horse_id": entry.horse.id,
                    "chosen_strat": entry.chosen_strat.value
                    if not isinstance(entry.chosen_strat, str)
                    else entry.chosen_strat,
                    "mood": entry.mood.value if entry.mood else None
                }
                for entry in entries
            ]
        return entries

    @field_serializer("course")
    def serialize_course(self, course: Course, info: FieldSerializationInfo):
        if info.context and info.context.get("mode") == "storage":
            return course.id
        return course

    def scratch(self, *indexes: int):
        for index in indexes:
            if not 0 <= index < len(self.race_entries):
                raise IndexError(f"Race entry {index} not found")

            self.race_entries[index].scratched = True

    def shuffle_runners(self):
        rng = random.Random(derive_seed(self.seed, "shuffle_runners"))
        race_entries = list(self.race_entries)
        rng.shuffle(race_entries)
        object.__setattr__(self, "race_entries", race_entries)
