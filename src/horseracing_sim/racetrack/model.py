from typing import Literal, Any

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator

from .operations import LayoutConfig, EventBuilderConfig
from .track_layout import TrackLayout, Chute
from horseracing_sim.course import Course
from horseracing_sim.constants import Surface, TrackID

SurfaceOrLiteral = Surface | Literal["turf", "dirt", "artificial"]

_id_counter = 0


def default_id():
    global _id_counter
    _id_counter += 1
    return TrackID.build("cusstom", _id_counter)


class Racetrack(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        arbitrary_types_allowed=True
    )

    name: str
    id: TrackID = Field(default_factory=default_id)

    layouts: dict[str, TrackLayout]
    chutes: dict[str, Chute] = Field(default_factory=dict)

    course_configs: dict[Surface, list[LayoutConfig]]

    event_builders: list[EventBuilderConfig] = Field(default_factory=list)

    metadata: dict = Field(default_factory=dict)

    def get_layout(
            self,
            surface: Surface,
            distance: int,
            layout: str
    ) -> LayoutConfig:
        surface_config = self.course_configs.get(surface)
        if surface_config is None:
            available_surfaces = ", ".join(
                s.name.lower() for s in self.course_configs
            )
            raise KeyError(
                f"No tracks configured for {surface.name!r}. "
                f"Available surface: {available_surfaces!r}"
            )

        for config in surface_config:
            if (
                    config.layout == layout
                    and distance in config.distances
            ):
                layout_config = config
                return layout_config

        available_layouts = sorted(
            c.layout
            for c in surface_config
            if distance in c.distances
        )

        if available_layouts:
            raise KeyError(
                f"No tracks configured for: "
                f"{surface.name!r}, {distance!r}, {layout!r}. "
                f"Available layouts for this distance: "
                f"{available_layouts!r}"
            )

        available_distances = sorted(
            c.distances
            for c in surface_config
        )

        raise KeyError(
            f"No tracks configured for: "
            f"{surface.name!r}, {distance!r}, {layout!r}. "
            f"Available distances: {available_distances}."
        )

    def _get_builder(
            self,
            surface: Surface,
            distance: int,
            layout: str,
    ) -> EventBuilderConfig | None:
        for builder in self.event_builders:
            if builder.key == (surface, distance, layout):
                return builder
        return None

    def get_course(
            self,
            surface: SurfaceOrLiteral,
            distance: int,
            layout: str,
    ) -> Course:
        surface = Surface.validate(surface)
        config = self.get_layout(surface, distance, layout)
        track = self.layouts.get(config.track)

        if track is None:
            raise KeyError(
                f"No tracks found for: "
                f"({surface.name.lower()!r}, {distance}, {layout!r})"
            )
        if config.chute is not None:
            chute = self.chutes.get(config.chute)
        else:
            chute = None

        event_list = track.events_until(distance, chute, config.from_dist)
        builder = self._get_builder(surface, distance, layout)

        if builder is not None:
            event_list = builder.build(event_list)

        return Course(
            **{
                "name": self.name,
                "surface": surface,
                "distance": distance,
                "layout": layout,
                "width": track.width,
                "events": event_list,
                "track_id": self.id.raw
            }
        )

    @field_validator("course_configs", mode="before")
    @classmethod
    def normalise_surface_enums(cls, value: Any) -> Any:
        return {
            Surface.validate(surface): config
            for surface, config in value.items()
        }

    @field_serializer("course_configs")
    def ser_course_configs(self, value: Any) -> Any:
        return {
            surface.name.lower(): config
            for surface, config in value.items()
        }
