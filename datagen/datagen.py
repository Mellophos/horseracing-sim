import json
import re
from abc import ABC, abstractmethod
from pathlib import Path

from jsonschema.validators import Draft202012Validator

from horseracing_sim.constants import Surface
from horseracing_sim.racetrack.base import RacetrackBase
from horseracing_sim.racetrack.tokyo import Tokyo
from horseracing_sim.validation.json import load_schema

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class JsonDataGenerator:
    def __init__(self):
        self.output_dir = Path(PROJECT_ROOT / "src/horseracing_sim/assets")
        self.providers = []

    def add_provider(
            self,
            provider_class,
            schema_identifier: str,
            overwrite_existing: bool = False
    ):
        provider = provider_class(self.output_dir, schema_identifier,
                                  overwrite_existing)
        self.providers.append(provider)

    def run(self):
        print(f"Starting data generation in: {self.output_dir}")
        for provider in self.providers:
            provider.generate()
        print("Generation complete.")


class BaseJsonProvider(ABC):
    def __init__(
            self, output_dir: str | Path,
            schema_identifier: str,
            overwrite_existing: bool = False
    ):
        self.output_dir = Path(output_dir)
        self.identifier = schema_identifier
        self.overwrite_existing = overwrite_existing
        if schema_identifier != "":
            self.schema = load_schema(schema_identifier)
        else:
            self.schema = None

    def write_json(self, relative_path: str, data: dict,
                   schema_identifier: str):
        try:
            self.validate_json(data, schema_identifier)
        except ValueError as e:
            print(e)
            return

        full_path = self.output_dir / relative_path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        with full_path.open("w", encoding="utf-8") as f:
            f.write(self.format_json(data, indent=2))
        print(f"    Generated: {relative_path}")
        pass

    def validate_json(self, data: dict, schema_identifier: str):
        if schema_identifier == "":
            return
        schema = load_schema(schema_identifier)
        validator = Draft202012Validator(schema)

        errors = sorted(
            validator.iter_errors(data),
            key=lambda error: list(error.absolute_path),
        )

        if errors:
            messages = "\n".join(
                f"|       - "
                f"{'.'.join(map(str, error.absolute_path)) or '<root>'}: "
                f"{error.message}"
                for error in errors
            )

            raise ValueError(
                f"V   Validation failed ({self.identifier}):\n{messages}")

    def check_file_exists(self, path, obj_name, obj_id):
        if path.exists():
            print(f"E   {obj_name} {obj_id!r} already exists.")
            return True
        else:
            return False

    @staticmethod
    def format_json(data, indent) -> str:
        formatted = json.dumps(data, ensure_ascii=False, indent=indent)

        def replace_array(m: re.Match[str]) -> str:
            content = m.group(1)
            return "[" + " ".join(
                content.split()) + "]" if content.strip() else "[]"

        formatted = re.sub(
            r"\[\s*([^\[\]]*?)\s*]",
            replace_array,
            formatted
        )
        return formatted

    @abstractmethod
    def generate(self):
        pass


class HorseProvider(BaseJsonProvider):
    def generate(self):
        horses = []

        for horse in horses:
            horse_id = horse["id"]
            path = self.output_dir / "horses" / f"{horse_id}.json"
            if (
                    not self.overwrite_existing
                    and self.check_file_exists(path, "Horse", horse_id)
            ):
                continue

            self.write_json(
                f"horses/{horse_id}.json",
                horse,
                self.identifier)


class RacetrackProvider(BaseJsonProvider):
    def generate(self):
        racetrack: type[RacetrackBase] = Tokyo

        metadata = racetrack.METADATA
        track_id = metadata['id']
        path = self.output_dir / "tracks" / track_id / "metadata.json"

        if (
                self.overwrite_existing
                and self.check_file_exists(path, "Track" "Metadata", track_id)
        ):
            self.write_json(
                f"tracks/{track_id}/metadata.json",
                metadata,
                "")

        for surface in Surface:
            if surface not in racetrack.COURSE_CONFIGS.keys():
                continue

            configs = (
                config for config in racetrack.COURSE_CONFIGS[surface].keys()
            )
            for config in configs:
                distance, layout = config
                try:
                    course = racetrack.get_course(surface, distance, layout)
                except (ValueError, KeyError, TypeError, IndexError):
                    print(
                        f"E   Error found for:"
                        f" {racetrack.NAME!r}, {layout!r}, {distance}."
                        f"Check that this configuration is correct."
                    )
                    continue
                course_data = course.model_dump(mode='json')
                course_id = course.id

                path = (self.output_dir
                        / "tracks"
                        / f"{track_id}"
                        / f"{course_id}.json")
                if (
                        not self.overwrite_existing
                        and self.check_file_exists(path, "Course", course_id)
                ):
                    continue

                self.write_json(
                    f"tracks/{track_id}/{course_id}.json",
                    course_data,
                    self.identifier
                )


if __name__ == "__main__":
    generator = JsonDataGenerator()

    generator.add_provider(
        HorseProvider,
        "horse-0.1.0",
        overwrite_existing=False,
    )
    generator.add_provider(
        RacetrackProvider,
        "course-0.1.0",
        overwrite_existing=True,
    )

    generator.run()
