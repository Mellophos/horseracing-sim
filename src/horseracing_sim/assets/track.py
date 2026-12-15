import json
from importlib import resources

__all__ = ["get", "list_all"]

from ..constants import TrackID

ASSETS_PACKAGE = "horseracing_sim.assets"
TRACKS_PACKAGE = r"horseracing_sim.assets.{}.tracks"


def get(track_id: TrackID | str | int) -> dict:
    """Get a Racetrack from assets with given Track ID."""
    if not isinstance(track_id, TrackID):
        track_id = TrackID(track_id)

    track_dir = resources.files(TRACKS_PACKAGE.format(track_id.namespace)).joinpath(f"track_{track_id.raw_id}")
    track_file = track_dir.joinpath("metadata.json")

    if not track_file.is_file():
        raise FileNotFoundError(f"Track {track_id!r} not found in assets.")

    with track_file.open("r") as f:
        return json.load(f)


def list_all(namespace: str | None = None) -> dict:
    """List all Racetracks from assets."""
    if namespace:
        try:
            packages = [resources.files(TRACKS_PACKAGE.format(namespace))]
        except ModuleNotFoundError:
            raise ModuleNotFoundError(
                f"Namespace {namespace!r} does not exist."
            ) from None
    else:
        packages = [
            pkg
            for directory in resources.files(ASSETS_PACKAGE).iterdir()
            if directory.is_dir() and directory.name != "schemas"
            for pkg in directory.iterdir()
            if pkg.is_dir() and pkg.name == "tracks"
        ]

    return {
        data["id"]: data["name"]
        for pkg in packages
        for track in pkg.iterdir()
        for item in track.iterdir()
        if item.is_file() and item.name == "metadata.json"
        for data in [json.loads(item.read_text())]
    }
