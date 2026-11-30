import json
import re
from abc import ABC, abstractmethod
from pathlib import Path

from jsonschema.validators import Draft202012Validator

from horseracing_sim.constants import Surface
from horseracing_sim.models.racetrack import Racetrack
from horseracing_sim.models.tokyo import Tokyo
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
        horses = [
            {
                "version": "horse-0.1.0",
                "id": "horse_00001",
                "name": "Special Week",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 2,
                        "mile": 5,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 7
                    },
                    "strategies": {
                        "front": 1,
                        "pace": 7,
                        "late": 7,
                        "end": 5
                    }
                },
                "stats": {
                    "speed": 102,
                    "stamina": 108,
                    "power": 120,
                    "guts": 110,
                    "wit": 110
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00003",
                "name": "Tokai Teio",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 4,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 5
                    },
                    "strategies": {
                        "front": 4,
                        "pace": 7,
                        "late": 5,
                        "end": 3
                    }
                },
                "stats": {
                    "speed": 109,
                    "stamina": 109,
                    "power": 102,
                    "guts": 112,
                    "wit": 118
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00004",
                "name": "Maruzensky",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 4
                    },
                    "distances": {
                        "sprint": 6,
                        "mile": 7,
                        "intermediate": 7,
                        "long": 3,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 7,
                        "pace": 3,
                        "late": 1,
                        "end": 1
                    }
                },
                "stats": {
                    "speed": 118,
                    "stamina": 84,
                    "power": 105,
                    "guts": 122,
                    "wit": 121
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00006",
                "name": "Oguri Cap",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 6
                    },
                    "distances": {
                        "sprint": 6,
                        "mile": 7,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 2,
                        "pace": 7,
                        "late": 7,
                        "end": 4
                    }
                },
                "stats": {
                    "speed": 124,
                    "stamina": 81,
                    "power": 130,
                    "guts": 103,
                    "wit": 112
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00017",
                "name": "Symboli Rudolf",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 5,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 7
                    },
                    "strategies": {
                        "front": 6,
                        "pace": 7,
                        "late": 7,
                        "end": 5
                    }
                },
                "stats": {
                    "speed": 106,
                    "stamina": 111,
                    "power": 101,
                    "guts": 118,
                    "wit": 114
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00030",
                "name": "Rice Shower",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 4,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 7
                    },
                    "strategies": {
                        "front": 6,
                        "pace": 7,
                        "late": 5,
                        "end": 1
                    }
                },
                "stats": {
                    "speed": 87,
                    "stamina": 143,
                    "power": 86,
                    "guts": 125,
                    "wit": 109
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00007",
                "name": "Gold Ship",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 5,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 7
                    },
                    "strategies": {
                        "front": 1,
                        "pace": 6,
                        "late": 6,
                        "end": 7
                    }
                },
                "stats": {
                    "speed": 106,
                    "stamina": 124,
                    "power": 129,
                    "guts": 99,
                    "wit": 92
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00009",
                "name": "Daiwa Scarlet",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 7,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 7,
                        "pace": 7,
                        "late": 3,
                        "end": 1
                    }
                },
                "stats": {
                    "speed": 109,
                    "stamina": 99,
                    "power": 103,
                    "guts": 122,
                    "wit": 117
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00008",
                "name": "Vodka",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 7,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 5,
                        "pace": 6,
                        "late": 7,
                        "end": 2
                    }
                },
                "stats": {
                    "speed": 124,
                    "stamina": 79,
                    "power": 136,
                    "guts": 97,
                    "wit": 114
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00013",
                "name": "Mejiro McQueen",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 3
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 1,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 7
                    },
                    "strategies": {
                        "front": 6,
                        "pace": 7,
                        "late": 4,
                        "end": 2
                    }
                },
                "stats": {
                    "speed": 87,
                    "stamina": 136,
                    "power": 87,
                    "guts": 125,
                    "wit": 115
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00011",
                "name": "Grass Wonder",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 5,
                        "mile": 7,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 2,
                        "pace": 7,
                        "late": 7,
                        "end": 2
                    }
                },
                "stats": {
                    "speed": 118,
                    "stamina": 91,
                    "power": 129,
                    "guts": 96,
                    "wit": 116
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00014",
                "name": "El Condor Pasa",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 6
                    },
                    "distances": {
                        "sprint": 5,
                        "mile": 7,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 3,
                        "pace": 7,
                        "late": 7,
                        "end": 5
                    }
                },
                "stats": {
                    "speed": 110,
                    "stamina": 98,
                    "power": 103,
                    "guts": 121,
                    "wit": 118
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00010",
                "name": "Taiki Shuttle",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 6
                    },
                    "distances": {
                        "sprint": 7,
                        "mile": 7,
                        "intermediate": 1,
                        "long": 1,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 5,
                        "pace": 7,
                        "late": 3,
                        "end": 1
                    }
                },
                "stats": {
                    "speed": 118,
                    "stamina": 87,
                    "power": 119,
                    "guts": 113,
                    "wit": 113
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00020",
                "name": "Seiun Sky",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 1,
                        "mile": 2,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 7
                    },
                    "strategies": {
                        "front": 7,
                        "pace": 6,
                        "late": 4,
                        "end": 3
                    }
                },
                "stats": {
                    "speed": 120,
                    "stamina": 120,
                    "power": 108,
                    "guts": 101,
                    "wit": 101
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00026",
                "name": "Mihono Bourbon",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 5,
                        "mile": 6,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 7
                    },
                    "strategies": {
                        "front": 7,
                        "pace": 3,
                        "late": 1,
                        "end": 1
                    }
                },
                "stats": {
                    "speed": 117,
                    "stamina": 88,
                    "power": 112,
                    "guts": 124,
                    "wit": 109
                }
            },
            {
                "version": "horse-0.1.0",
                "id": "horse_00018",
                "name": "Air Groove",
                "aptitudes": {
                    "surfaces": {
                        "turf": 7,
                        "dirt": 1
                    },
                    "distances": {
                        "sprint": 4,
                        "mile": 6,
                        "intermediate": 7,
                        "long": 7,
                        "extended": 1
                    },
                    "strategies": {
                        "front": 4,
                        "pace": 7,
                        "late": 7,
                        "end": 1
                    }
                },
                "stats": {
                    "speed": 111,
                    "stamina": 105,
                    "power": 105,
                    "guts": 112,
                    "wit": 117
                }
            }
        ]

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
        racetrack: type[Racetrack] = Tokyo

        metadata = racetrack.METADATA
        track_id = metadata['id']
        path = self.output_dir / "tracks" / track_id / "metadata.json"

        if not (
                self.overwrite_existing
                and self.check_file_exists(path, "Track" "Metadata", track_id)
        ):
            self.write_json(
              f"tracks/{track_id}/metadata.json",
              metadata,
              "")

        for surface in Surface:
            if surface not in racetrack.DIST_CONFIGS.keys():
                continue

            configs = (
                config for config in racetrack.DIST_CONFIGS[surface].keys()
            )
            for config in configs:
                distance, layout = config
                try:
                    course = racetrack.get_course(surface, layout, distance)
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
        overwrite_existing=False,
    )

    generator.run()
