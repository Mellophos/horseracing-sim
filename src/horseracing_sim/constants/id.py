import re
from typing import Annotated, NewType

from pydantic import BeforeValidator

HorseID = NewType("HorseID", str)
TrackID = NewType("TrackID", str)
CourseID = NewType("CourseID", str)


def validate_horse_id(value: str) -> str:
    if not re.fullmatch(r"horse_[0-9]{5}", value):
        raise ValueError(f"Invalid Horse ID: {value!r}")
    return HorseID(value)


def validate_track_id(value: str) -> str:
    if not re.fullmatch(r"track_[0-9]{5}", value):
        raise ValueError(f"Invalid Track ID: {value!r}")
    return TrackID(value)


def validate_course_id(value: str) -> str:
    if not re.fullmatch(
            r"course_[0-9]{5}_(?:turf|dirt|artificial)_[a-z]+_[0-9]{4}",
            value,
    ):
        raise ValueError(f"Invalid Course ID: {value!r}")
    return CourseID(value)


ValidatedHorseID = Annotated[HorseID, BeforeValidator(validate_horse_id)]
ValidatedTrackID = Annotated[TrackID, BeforeValidator(validate_track_id)]
ValidatedCourseID = Annotated[CourseID, BeforeValidator(validate_course_id)]
