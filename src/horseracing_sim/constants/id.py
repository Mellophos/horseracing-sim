import re
from dataclasses import dataclass
from typing import Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import CoreSchema, core_schema

from ..constants import Surface

NAMESPACE_RE = re.compile(r"[a-z0-9_-]{2,32}")
RAW_ID_RE = re.compile(r"[a-z0-9_-]+")


class AssetID(str):
    prefix = ""

    def __new__(cls, value: str | int) -> "AssetID":
        value = cls.normalize_raw_id(value)
        cls.parse(value)
        return str.__new__(cls, value)

    @classmethod
    def __get_pydantic_core_schema__(
            cls,
            source_type: Any,
            handler: GetCoreSchemaHandler,
    ) -> CoreSchema:
        return core_schema.no_info_after_validator_function(
            cls,
            handler(str),
        )

    @classmethod
    def parse(cls, value: str) -> tuple[str, str]:
        if not isinstance(value, str):
            raise TypeError(
                f"Expected str, got {type(value).__name__}"
            )

        namespace, sep, body = value.partition(":")

        if not sep:
            raise ValueError(f"Missing ':' separator in {value!r}")

        if not NAMESPACE_RE.fullmatch(namespace):
            raise ValueError(f"Invalid namespace: {namespace!r}")

        if not body.startswith(cls.prefix):
            raise ValueError(
                f"{cls.__name__} must start with {cls.prefix!r}"
            )

        raw_id = body[len(cls.prefix):]

        if not RAW_ID_RE.fullmatch(raw_id):
            raise ValueError(f"Invalid raw ID: {raw_id!r}")

        cls.validate_parts(namespace, raw_id)

        return namespace, raw_id

    @classmethod
    def validate_parts(cls, namespace: str, raw_id: str) -> None:
        pass

    @classmethod
    def normalize_raw_id(cls, raw_id: str | int) -> str:
        if isinstance(raw_id, bool):
            raise TypeError("raw_id cannot be a boolean")

        if isinstance(raw_id, int):
            return f"{raw_id:05d}"

        if isinstance(raw_id, str):
            return raw_id

        raise TypeError(  # type: ignore[unreachable-code]
            f"Expected str or int, got {type(raw_id).__name__}"
        )

    @classmethod
    def is_valid(cls, value: str) -> bool:
        try:
            cls.parse(value)
            return True
        except (ValueError, TypeError):
            return False

    @classmethod
    def build(cls, namespace: Namespace | str, raw_id: str | int):
        if isinstance(namespace, Namespace):
            namespace = namespace.name
        raw_id = cls.normalize_raw_id(raw_id)
        return cls(f"{namespace}:{cls.prefix}{raw_id}")

    @property
    def namespace(self) -> Namespace:
        """The namespace of this ID"""
        return Namespace(self.partition(":")[0])

    @property
    def raw(self) -> str:
        """The raw name of this ID without its namespace and prefix"""
        return self.partition(":")[2][len(self.prefix):]

    @property
    def name(self) -> str:
        """The base name of this ID without its parent namespace"""
        return self.partition(":")[2]


class NumericAssetID(AssetID):
    @classmethod
    def validate_parts(cls, namespace: str, raw_id: str) -> None:
        if not re.fullmatch(r"[0-9]{5}", raw_id):
            raise ValueError(
                f"{cls.__name__} must contain exactly 5 digits"
            )


class HorseID(NumericAssetID):
    prefix = "horse_"


class TrackID(NumericAssetID):
    prefix = "track_"


class CourseID(AssetID):
    prefix = "course_"

    @classmethod
    def validate_parts(cls, namespace: str, raw_id: str) -> None:
        if not re.fullmatch(
                r"[0-9]{5}_(?:turf|dirt|artificial)_[a-z]+_[0-9]{4}",
                raw_id,
        ):
            raise ValueError(
                f"Invalid {cls.__name__}: {raw_id!r}"
            )

    @property
    def track_id(self) -> TrackID:
        track_id = self.raw.split("_", maxsplit=1)[0]
        return TrackID.build(self.namespace, track_id)

    @property
    def components(self) -> tuple[TrackID, Surface, str, int]:
        track_id = self.track_id
        _, surface, layout, distance = self.rsplit("_", maxsplit=3)
        surface = Surface[surface.upper()]
        distance = int(distance)

        return track_id, surface, layout, distance


@dataclass(frozen=True, slots=True)
class Namespace:
    name: str

    def __post_init__(self) -> None:
        if not NAMESPACE_RE.fullmatch(self.name):
            raise ValueError(f"Invalid namespace: {self.name!r}")

    def horse(self, raw_id: str | int) -> HorseID:
        return HorseID.build(self.name, raw_id)

    def track(self, raw_id: str | int) -> TrackID:
        return TrackID.build(self.name, raw_id)

    def course(self, raw_id: str) -> CourseID:
        return CourseID.build(self.name, raw_id)
