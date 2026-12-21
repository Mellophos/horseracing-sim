__all__ = ["get", "list_all"]

import json
from importlib import resources

from ..constants import HorseID, Namespace, AssetID

ASSETS_PACKAGE = "horseracing_sim.assets"
HORSES_PACKAGE = "horseracing_sim.assets.{}.horses"


def get(horse_id: HorseID | str | int) -> dict:
    """Get a Horse from assets with given Horse ID."""
    if not isinstance(horse_id, HorseID):
        horse_id = HorseID(horse_id)

    filename = f"{horse_id.name}.json"
    file_path = resources.files(
        HORSES_PACKAGE.format(horse_id.namespace.name)
    ).joinpath(filename)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Horse ID {horse_id!r} not found in "
            f"namespace {horse_id.namespace.name!r}."
        )

    with file_path.open("r") as f:
        return json.load(f)


def list_all(namespace: Namespace | str | None = None) -> dict[AssetID, str]:
    """List all Horses from assets."""
    if isinstance(namespace, Namespace):
        namespace = namespace.name

    if namespace:
        try:
            packages = [resources.files(HORSES_PACKAGE.format(namespace))]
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
            if pkg.is_dir() and pkg.name == "horses"
        ]

    return {
        HorseID(data["id"]): data["name"]
        for pkg in packages
        for item in pkg.iterdir()
        if item.is_file() and item.name.endswith(".json")
        for data in [json.loads(item.read_text())]
    }
