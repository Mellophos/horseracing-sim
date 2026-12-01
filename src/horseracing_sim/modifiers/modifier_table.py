from dataclasses import dataclass
from types import MappingProxyType
from typing import Generic, TypeVar, Mapping

K = TypeVar("K")
V = TypeVar("V")


@dataclass(frozen=True)
class ModifierTable(Generic[K, V]):
    name: str
    values: Mapping[K, V]
    source: str = ""
    expected_keys: frozenset[K] | None = None

    def __post_init__(self):
        values = dict(self.values)

        if self.expected_keys is not None:
            missing = self.expected_keys - values.keys()
            unexpected = values.keys() - self.expected_keys

            if missing or unexpected:
                raise ValueError(
                    f"{self.name}: "
                    f"Missing={missing}, "
                    f"Unexpected={unexpected}"
                )
        object.__setattr__(
            self,
            "values",
            MappingProxyType(values),
        )

    def __getitem__(self, key: K) -> V:
        return self.values[key]
