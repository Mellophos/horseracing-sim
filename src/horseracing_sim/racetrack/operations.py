from typing import Literal, Annotated, Any

from pydantic import Field, BaseModel, field_validator

from .event_builder import EventBuilder
from horseracing_sim.events import CourseEventType
from horseracing_sim.constants import Surface


class InsertOperation(BaseModel):
    index: int
    event: CourseEventType
    op: Literal["insert"] = "insert"


class ReplaceOperation(BaseModel):
    index: int
    event: CourseEventType
    op: Literal["replace"] = "replace"


class ModifyOperation(BaseModel):
    index: int
    kwargs: dict[str, str | float | int]
    op: Literal["modify"] = "modify"


class RemoveOperation(BaseModel):
    indexes: list[int]
    op: Literal["remove"] = "remove"


class AppendOperation(BaseModel):
    event: CourseEventType
    op: Literal["append"] = "append"


class ExtendOperation(BaseModel):
    events: list[CourseEventType]
    op: Literal["extend"] = "extend"


EventOperation = Annotated[
    InsertOperation | ReplaceOperation | ModifyOperation
    | RemoveOperation | AppendOperation | ExtendOperation,
    Field(discriminator="op")
]


class EventBuilderConfig(BaseModel):
    key: tuple[Surface, int, str]
    operations: list[EventOperation]

    def build(self, events: list[CourseEventType]) -> list[CourseEventType]:
        builder = EventBuilder(events)

        for op in self.operations:
            match op.op:
                case "insert":
                    builder.insert(
                        index=op.index,
                        event=op.event
                    )
                case "replace":
                    builder.replace(
                        index=op.index,
                        event=op.event
                    )
                case "modify":
                    builder.modify(
                        index=op.index,
                        **op.kwargs
                    )
                case "remove":
                    builder.remove(
                        *op.indexes
                    )
                case "append":
                    builder.append(
                        event=op.event
                    )
                case "extend":
                    builder.extend(
                        op.events
                    )
                case _:
                    raise TypeError(
                        f"Unknown operation: {op.op}"
                    )

        return builder.build()

    @field_validator("key", mode="before")
    @classmethod
    def normalise_surface_enums(cls, value: Any) -> Any:
        surface, dist, layout = value
        return (
            Surface.validate(surface),
            dist,
            layout
        )


class LayoutConfig(BaseModel):
    track: str
    layout: str
    distances: set[int]
    chute: str | None = None
    from_dist: int | None = None
