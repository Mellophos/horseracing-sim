import json
import re
from importlib import resources

__all__ = ["get", "list_all"]

HORSES_PACKAGE = "horseracing_sim.assets.horses"
pattern = re.compile(r"^horse_[0-9]{5}$")


def get(horse_id: str | int) -> dict:
    """Get a Horse from assets with given Horse ID."""
    horse_id = _normalise_horse_id(horse_id)
    filename = f"{horse_id}.json"

    file_path = resources.files(HORSES_PACKAGE).joinpath(filename)
    if not file_path.is_file():
        raise FileNotFoundError(f"Horse ID {horse_id!r} not found in assets.")

    with file_path.open("r") as f:
        return json.load(f)


def list_all() -> dict:
    """List all Horses from assets."""
    ids = {}

    for item in resources.files(HORSES_PACKAGE).iterdir():
        if item.is_file() and item.name.endswith(".json"):
            with item.open() as f:
                data = json.load(f)
            ids[data["id"]] = data["name"]

    return ids


def _normalise_horse_id(horse_id: str | int) -> str:
    if isinstance(horse_id, int):
        horse_id = f"horse_{horse_id}"

    if not pattern.fullmatch(horse_id):
        raise ValueError(f"Invalid Horse ID: {horse_id!r}")
    return horse_id
