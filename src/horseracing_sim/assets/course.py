__all__ = ["get", "list_all"]

import json
from importlib import resources

from ..constants import CourseID, TrackID, Surface, AssetID

TRACKS_PACKAGE = "horseracing_sim.assets.{}.tracks"


def get(course_id: CourseID | str) -> dict:
    """Get a Course from assets with given Course ID."""
    if not isinstance(course_id, CourseID):
        course_id = CourseID(course_id)
    track_id = course_id.track_id

    track_dir = resources.files(
        TRACKS_PACKAGE.format(course_id.namespace.name)
    ).joinpath(track_id.name)

    if not track_dir.is_dir():
        raise FileNotFoundError(f"Track {track_id!r} not found in assets")

    course_file = track_dir.joinpath(f"{course_id.name}.json")

    if not course_file.is_file():
        raise FileNotFoundError(
            f"Course {course_id!r} not found in track {track_id!r}.")

    with course_file.open("r") as f:
        return json.load(f)


def list_all(
        track_id: TrackID | str | int
) -> dict[Surface, dict[str, dict[int, AssetID]]]:
    """List all Courses of a Track with given Track ID."""
    if not isinstance(track_id, TrackID):
        track_id = TrackID(track_id)

    ids = {}

    track_dir = resources.files(
        TRACKS_PACKAGE.format(track_id.namespace.name)
    ).joinpath(track_id.name)

    if not track_dir.is_dir():
        raise FileNotFoundError(f"Track {track_id!r} not found in assets")

    for item in track_dir.iterdir():
        if item.is_file() and item.name.startswith("course_"):
            with item.open() as f:
                data = json.load(f)

            course_id = CourseID(data["id"])
            _, surface, layout, dist = course_id.raw.split("_")
            surface = Surface[surface.upper()]
            dist = int(dist)

            if surface not in ids.keys():
                ids[surface] = {}

            if layout not in ids[surface].keys():
                ids[surface][layout] = {}

            ids[surface][layout][dist] = course_id

    return ids
