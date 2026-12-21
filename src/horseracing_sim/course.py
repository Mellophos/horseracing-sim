from typing import Any, Iterable

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
    field_validator
)

from .events import CourseEventType, Straight, Corner
from .constants import (
    Surface,
    DistanceCat,
    CourseID,
    TrackID,
)


class Course(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    version: str = Field(pattern=r"^course-[0-9]+\.[0-9]+\.[0-9]+$", init=False)
    id: CourseID = Field(init=False)

    name: str = Field(min_length=1)
    surface: Surface
    distance: int = Field(ge=1000, le=5000)
    width: float = Field(ge=1, default=22.5)
    events: Iterable[CourseEventType] = Field(default_factory=tuple)

    @property
    def distance_cat(self) -> DistanceCat:
        return DistanceCat.from_dist(self.distance)

    @property
    def layout(self) -> str:
        return self.id.raw.split("_")[2]

    @model_validator(mode="after")
    def validate_id_consistency(self):
        _, id_surface, _, id_distance = self.id.components

        if id_surface != self.surface:
            raise ValueError(
                f"ID surface '{id_surface}' does not match "
                f"surface attribute '{self.surface.name}'"
            )

        if id_distance != self.distance:
            raise ValueError(
                f"ID distance '{id_distance}' does not match "
                f"distance attribute '{self.distance}'"
            )

        return self

    @model_validator(mode="before")
    @classmethod
    def populate_defaults(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        data = data.copy()

        data.setdefault("version", "course-0.1.0")

        data["events"] = tuple(data.get("events", ()))

        if "id" not in data:
            track_id = data.pop("track_id", "00000")
            ns = "custom"
            if isinstance(track_id, TrackID):
                ns = track_id.namespace.name
                track_id = track_id.raw

            surface = data.get("surface")
            distance = data.get("distance")
            layout = data.pop("layout", "main").lower()

            if surface is not None and distance is not None:
                surface = Surface.validate(surface).name.lower()

                data["id"] = (
                    f"{ns}:course_{track_id}_{surface}_{layout}_{distance}"
                )

        return data

    @field_validator("events", mode="after")
    @classmethod
    def sort_events(
            cls,
            events: tuple[CourseEventType, ...]
    ) -> tuple[CourseEventType, ...]:
        return tuple(
            sorted(events, key=lambda event: (event.trigger_at, event.id)))


class CourseState(BaseModel):
    surface: Surface
    width: float
    gradient: float
    section: Straight | Corner | None = None
