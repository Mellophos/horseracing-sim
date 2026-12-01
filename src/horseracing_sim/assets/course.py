import json
import re
from importlib import resources

__all__ = ["get", "list_all"]

TRACKS_PACKAGE = "horseracing_sim.assets.tracks"

course_pattern = re.compile(
    "^course_[0-9]{5}_(?:turf|dirt|artificial)_[a-z]+_[0-9]{4}$"
)
track_pattern = re.compile("^track_[0-9]{5}$")


def get(course_id: str) -> dict:
    """Get a Course from assets with given Course ID."""
    _validate_course_id(course_id)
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


def list_all(track_id: str | int) -> dict:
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


def _validate_course_id(course_id: str):
    if not course_pattern.fullmatch(course_id):
        raise ValueError(f"Invalid Course ID: {course_id}")


def _normalise_track_id(track_id: str | int) -> str:
    if isinstance(track_id, int):
        return f"track_{track_id:05d}"

    if not track_pattern.fullmatch(track_id):
        raise ValueError(f"Invalid Track ID: {track_id!r}")
    return track_id
