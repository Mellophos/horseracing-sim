__all__ = ["get", "list_all"]

import json
from importlib import resources

from ..constants import TrackID, Namespace, AssetID

ASSETS_PACKAGE = "horseracing_sim.assets"
TRACKS_PACKAGE = "horseracing_sim.assets.{}.tracks"


def get(track_id: TrackID | str | int) -> dict:
    """Get a Racetrack from assets with given Track ID."""
    if not isinstance(track_id, TrackID):
        track_id = TrackID(track_id)

    track_dir = resources.files(
        TRACKS_PACKAGE.format(track_id.namespace.name)
    ).joinpath(track_id.name)
    meta_file = track_dir.joinpath("metadata.json")

    if not meta_file.is_file():
        raise FileNotFoundError(f"Track {track_id!r} not found in assets.")

    with meta_file.open("r") as f:
        return json.load(f)


def list_all(namespace: Namespace | str | None = None) -> dict[AssetID, str]:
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
        TrackID(data["id"]): data["name"]
        for pkg in packages
        for track in pkg.iterdir()
        for item in track.iterdir()
        if item.is_file() and item.name == "metadata.json"
        for data in [json.loads(item.read_text())]
    }
