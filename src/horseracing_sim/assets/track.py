import json
import re
from importlib import resources

__all__ = ["get", "list_all"]

TRACKS_PACKAGE = "horseracing_sim.assets.tracks"
pattern = re.compile(r"^track_[0-9]{5}$")


def get(track_id: str | int) -> dict:
    """Get a Racetrack from assets with given Track ID."""
    track_id = _normalise_track_id(track_id)

    track_dir = resources.files(TRACKS_PACKAGE).joinpath(track_id)
    track_file = track_dir.joinpath("metadata.json")

    if not track_file.is_file():
        raise FileNotFoundError(f"Track {track_id!r} not found in assets.")

    with track_file.open("r") as f:
        return json.load(f)


def list_all() -> dict:
    """List all Racetracks from assets."""
    ids = {}

    for item in resources.files(TRACKS_PACKAGE).iterdir():
        if item.is_dir():
            for file in item.iterdir():
                if file.is_file() and file.name == "metadata.json":
                    with file.open() as f:
                        data = json.load(f)
                    ids[data["id"]] = data["name"]

    return ids


def _normalise_track_id(track_id: str | int) -> str:
    if isinstance(track_id, int):
        return f"track_{track_id:05d}"

    if not pattern.fullmatch(track_id):
        raise ValueError(f"Invalid Track ID: {track_id!r}")
    return track_id
