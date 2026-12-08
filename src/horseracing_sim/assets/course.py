import json
from importlib import resources

__all__ = ["get", "list_all"]

from horseracing_sim.constants import (
    ValidatedCourseID,
    validate_course_id,
    ValidatedTrackID,
    validate_track_id
)

TRACKS_PACKAGE = "horseracing_sim.assets.tracks"


def get(course_id: ValidatedCourseID | str) -> dict:
    """Get a Course from assets with given Course ID."""
    validate_course_id(course_id)
    track_id = f"track_{course_id.split('_')[1]}"

    track_dir = resources.files(TRACKS_PACKAGE).joinpath(track_id)
    if not track_dir.is_dir():
        raise FileNotFoundError(f"Track {track_id!r} not found in assets")

    course_file = track_dir.joinpath(f"{course_id}.json")

    if not course_file.is_file():
        raise FileNotFoundError(
            f"Course {course_id!r} not found in track {track_id!r}.")

    with course_file.open("r") as f:
        return json.load(f)


def list_all(track_id: ValidatedTrackID | str | int) -> dict:
    """List all Courses of a Track with given Track ID."""
    ids = {}
    track_id = _normalise_track_id(track_id)

    track_dir = resources.files(TRACKS_PACKAGE).joinpath(track_id)
    if not track_dir.is_dir():
        raise FileNotFoundError(f"Track {track_id!r} not found in assets")

    for item in track_dir.iterdir():
        if item.is_file() and item.name.startswith("course_"):
            with item.open() as f:
                data = json.load(f)

            course_id = data["id"]
            _, _, surface, layout, dist = course_id.split("_")

            if surface not in ids.keys():
                ids[surface] = {}

            if layout not in ids[surface].keys():
                ids[surface][layout] = {}

            ids[surface][layout][dist] = course_id

    return ids


def _normalise_track_id(track_id: str | int) -> str:
    if isinstance(track_id, int):
        return f"track_{track_id:05d}"

    validate_track_id(track_id)
    return track_id
