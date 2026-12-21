from collections.abc import Callable
from dataclasses import dataclass
from typing import ClassVar, Iterable, Any, Literal

from .event_builder import EventBuilder
from .track_layout import TrackLayout, Chute
from ..course import Course
from ..constants import Surface, TrackID


@dataclass(slots=True, frozen=True)
class TrackConfig:
    track: TrackLayout
    chute: Chute | None = None
    from_dist: int | None = None


SurfaceOrLiteral = Surface | Literal["turf", "dirt", "artificial"]
DistLayoutConfig = dict[tuple[int, str], TrackConfig]
Configuration = dict[Surface, DistLayoutConfig]


def eventbuilder(
        surface: SurfaceOrLiteral,
        distance: int,
        layout: str,
):
    if (
            not isinstance(distance, int)
            or isinstance(distance, bool)
            or not 1000 <= distance <= 5000
    ):
        raise ValueError(
            f"Invalid distance: {distance!r}."
        )
    key = (Surface.validate(surface), distance, layout)

    def decorator(func: Any):
        if isinstance(func, staticmethod):
            func.__func__._eventbuilder_key = key
        else:
            func._eventbuilder_key = key
        return func

    return decorator


class RacetrackBase:
    NAME: ClassVar[str]
    id: ClassVar[TrackID]

    COURSE_CONFIGS: ClassVar[Configuration]
    METADATA: ClassVar[dict[str, Any]]

    EVENT_BUILDERS: ClassVar[
        dict[tuple[Surface, int, str], Callable[[EventBuilder], None]]
    ]

    _id_count: ClassVar[int] = 0

    @classmethod
    def _get_layout(
            cls,
            surface: Surface,
            distance: int,
            layout: str
    ) -> TrackConfig:
        surface_config = cls.COURSE_CONFIGS.get(surface)
        if surface_config is None:
            available_surfaces = ", ".join(
                s.name.lower() for s in cls.COURSE_CONFIGS
            )
            raise KeyError(
                f"No tracks configured for {surface.name!r}. "
                f"Available surfaces: {available_surfaces}"
            )

        config = surface_config.get((distance, layout))

        if config is not None:
            return config

        available_layouts = sorted(
            name
            for dist, name in surface_config
            if dist == distance
        )

        if available_layouts:
            raise KeyError(
                f"No tracks configured for: "
                f"{surface.name!r}, {distance!r}, {layout!r}. "
                f"Available layouts for this distance: "
                f"{available_layouts!r}"
            )

        available_distances = sorted({
            dist for dist, _ in surface_config
        })

        raise KeyError(
            f"No tracks configured for: "
            f"{surface.name!r}, {distance!r}, {layout!r}. "
            f"Available distances: {available_distances}."
        )

    @classmethod
    def _get_builder(
            cls,
            surface: Surface,
            distance: int,
            layout: str,
    ) -> Callable[[EventBuilder], None] | None:
        return cls.EVENT_BUILDERS.get((surface, distance, layout))  # type: ignore

    @classmethod
    def get_course(
            cls,
            surface: SurfaceOrLiteral,
            distance: int,
            layout: str,
    ) -> Course:
        surface = Surface.validate(surface)
        config = cls._get_layout(surface, distance, layout)
        track = config.track
        event_list = track.events_until(distance, config.chute, config.from_dist)
        builder = cls._get_builder(surface, distance, layout)

        if builder is not None:
            event_builder = EventBuilder(event_list)
            builder(event_builder)
            event_list = event_builder.build()

        return Course(
            **{
                "name": cls.NAME,
                "surface": surface,
                "distance": distance,
                "layout": layout,
                "width": track.width,
                "events": event_list,
                "track_id": cls.id
            }
        )

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()

        if "NAME" not in cls.__dict__:
            raise AttributeError(
                f"{cls.__name__} has no NAME attribute."
            )
        if "COURSE_CONFIGS" not in cls.__dict__:
            raise AttributeError(
                f"{cls.__name__} has no COURSE_CONFIGS attribute."
            )

        cls.EVENT_BUILDERS = {}
        for name, attribute in cls.__dict__.items():
            func = (
                attribute.__func__
                if isinstance(attribute, staticmethod)
                else attribute
            )

            key = getattr(func, "_eventbuilder_key", None)

            if key is not None:
                if key in cls.EVENT_BUILDERS:
                    raise ValueError(
                        f"Duplicate event builder registration: {key!r}"
                    )

                cls.EVENT_BUILDERS[key] = func

        cls.METADATA = dict(
            cls.__dict__.get("METADATA", {})
        )
        if "version" not in cls.METADATA.keys():
            cls.METADATA["version"] = "track-0.1.0"

        if not isinstance(getattr(cls, "NAME", None), str):
            raise TypeError(
                f"{cls.__name__}.NAME must be a string."
            )

        cls.COURSE_CONFIGS = _normalise_course_configs(cls.COURSE_CONFIGS)
        _validate_course_configs(cls.COURSE_CONFIGS)

        track_id = cls.__dict__.get("id")
        if track_id is None:
            RacetrackBase._id_count += 1
            track_id = f"custom:track_{RacetrackBase._id_count:05d}"
        cls.id = TrackID(track_id)  # type: ignore

def layout_config(
        track: TrackLayout,
        layout: str,
        distances: Iterable[int],
        chute: Chute | None = None,
        from_dist: int | None = None
) -> DistLayoutConfig:
    if (
            chute is not None and from_dist is None or
            chute is None and from_dist is not None
    ):
        raise ValueError(
            "Both chute and from_dist must be provided."
        )

    if isinstance(distances, (str, bytes)):
        raise TypeError(
            "distances must be an iterable of integers."
        )

    distances = tuple(distances)

    if not distances:
        raise ValueError("At least one distance must be provided.")

    if any(
            not isinstance(dist, int)
            or isinstance(dist, bool)
            or not (1000 <= dist <= 5000)
            for dist in distances
    ):
        raise ValueError(
            "All distances must be integers in range [1000, 5000].")

    if len(distances) != len(set(distances)):
        raise ValueError("Duplicate distances are not allowed.")

    if from_dist is not None and from_dist < 0:
        raise ValueError("from_dist cannot be negative.")

    return {
        (dist, layout): TrackConfig(
            track=track,
            chute=chute,
            from_dist=from_dist
        )
        for dist in distances
    }


def _normalise_course_configs(
        config: Configuration
) -> Configuration:
    result = {}
    for surface, configs in config.items():
        surface = Surface.validate(surface)

        if surface in result:
            raise ValueError(
                f"Duplicate configuration for: {surface.name!r}."
            )
        result[surface] = dict(configs)

    return result


def _validate_course_configs(config: Configuration) -> None:
    if not isinstance(config, dict):
        raise TypeError("DIST_CONFIGS must be a dictionary.")

    for surface, dist_layout_config in config.items():
        if not isinstance(surface, Surface):
            raise TypeError(
                f"Invalid surface key: {surface!r}. "
                "Expected a Surface."
            )

        if not isinstance(dist_layout_config, dict):
            raise TypeError(
                f"Configuration for {surface!r} must be a dictionary."
            )

        for key, track_config in dist_layout_config.items():
            if (
                    not isinstance(key, tuple)
                    or len(key) != 2
            ):
                raise TypeError(
                    f"Invalid track configuration key: {key!r}. "
                    "Expected a tuple of (distance, layout)."
                )

            distance, layout = key

            if (
                    not isinstance(distance, int)
                    or isinstance(distance, bool)
                    or not 1000 <= distance <= 5000
            ):
                raise ValueError(
                    f"Invalid distance: {distance!r}."
                )

            if not isinstance(layout, str):
                raise TypeError(
                    f"Invalid layout: {layout!r}. "
                    "Expected a string."
                )

            if not isinstance(track_config, TrackConfig):
                raise TypeError(
                    f"Invalid track configuration: {track_config!r}. "
                    "Expected TrackConfig."
                )
