import json
from functools import lru_cache
from importlib.resources import files

from jsonschema.validators import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012


def parse_schema_identifier(identifier: str) -> tuple[str, str]:
    try:
        name, version = identifier.rsplit("-", 1)
    except ValueError:
        raise ValueError(f"Invalid schema identifier: {identifier}")

    if not name or not version:
        raise ValueError(f"Invalid schema identifier: {identifier}")

    return name, version


@lru_cache(maxsize=1)
def load_registry() -> Registry:
    schema_root = (
            files("horseracing_sim")
            / "assets"
            / "schemas"
    )

    registry = Registry()

    for schema_file in schema_root.glob("*/*/schema.json"):
        schema = json.loads(
            schema_file.read_text(encoding="utf-8")
        )

        resource = Resource.from_contents(
            schema,
            default_specification=DRAFT202012,
        )

        registry = registry.with_resource(
            uri=schema["$id"],
            resource=resource,
        )

    return registry


@lru_cache(maxsize=32)
def load_schema(identifier: str) -> dict:
    name, version = parse_schema_identifier(identifier)

    schema_path = (
            files("horseracing_sim")
            / "assets"
            / "schemas"
            / name
            / version
            / "schema.json"
    )

    if not schema_path.is_file():
        raise ValueError(f"Schema not found: {identifier!r}")

    return json.loads(schema_path.read_text(encoding="utf-8"))


def validate_json(data: dict) -> None:
    if not isinstance(data, dict):
        raise ValueError(f"Invalid json: {data!r}")

    identifier = data.get("version")
    if not isinstance(identifier, str):
        raise ValueError("Missing or invalid schema")

    schema = load_schema(identifier)
    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        registry=load_registry(),
    )

    errors = sorted(
        validator.iter_errors(data),
        key=lambda error: list(error.absolute_path),
    )

    if errors:
        messages = "\n".join(
            f"- {'.'.join(map(str, error.absolute_path)) or '<root>'}: "
            f"{error.message}"
            for error in errors
        )

        raise ValueError(f"Validation failed ({identifier}):\n{messages}")
