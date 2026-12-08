from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
    field_validator
)

from .events import CourseEventType
from ..constants import (
    Surface,
    DistanceCat,
    BuiltinTrackID,
    Weather,
    Season,
    GroundCond,
    ValidatedTrackID
)
from ..constants import ValidatedCourseID


class Course(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_by_name=True,
    )

    version: str = Field(pattern=r"^course-[0-9]+\.[0-9]+\.[0-9]+$")
    id: ValidatedCourseID

    name: str = Field(min_length=1)
    surface: Surface
    distance: int = Field(ge=1000, le=5000)
    width: float = Field(ge=1, default=22.5)
    events: tuple[CourseEventType, ...] = Field(default_factory=tuple)

    def __init__(
            self,
            /,
            *,
            layout: str = "main",
            **data):
        if "version" not in data:
            data["version"] = "course-0.1.0"

        if "id" not in data:
            try:
                track_id = BuiltinTrackID[data["name"].upper()].value
            except KeyError:
                track_id = "00000"

            surface = data.get("surface")
            distance = data.get("distance")

            if surface is not None and distance is not None:
                if isinstance(surface, Surface):
                    surface = surface.name.lower()
                elif isinstance(surface, str):
                    surface = surface.lower()
                else:
                    surface = Surface(surface).name.lower()

            data["id"] = (
                f"course_{track_id}_{surface}_{layout.lower()}_{distance}"
            )
        super().__init__(**data)

    @property
    def distance_cat(self) -> DistanceCat:
        return DistanceCat.from_dist(self.distance)

    @property
    def layout(self) -> str:
        return self.id.split("_")[3]

    @property
    def track_id(self) -> ValidatedTrackID:
        return ValidatedTrackID(f"track_{self.id.split('_')[1]}")

    @model_validator(mode="after")
    def validate_id_consistency(self):
        _, _, id_surface, _, id_distance = self.id.split("_")

        if id_surface.upper() != self.surface.name:
            raise ValueError(
                f"ID surface '{id_surface}' does not match "
                f"surface attribute '{self.surface.name}'"
            )

        if int(id_distance) != self.distance:
            raise ValueError(
                f"ID distance '{id_distance}' does not match "
                f"distance attribute '{self.distance}'"
            )

        return self

    @field_validator("events", mode="after")
    @classmethod
    def sort_events(
            cls,
            events: tuple[CourseEventType, ...]
    ) -> tuple[CourseEventType, ...]:
        return tuple(
            sorted(events, key=lambda event: (event.trigger_at, event.id)))


class CourseState(BaseModel):
    course: Course
    distance: int = Field(ge=1000, le=5000)

    season: Season
    weather: Weather
    ground_condition: GroundCond

    surface: Surface
    width: float
    gradient: float
