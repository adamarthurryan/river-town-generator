"""People who come, stay together for a time, and go. They are not on the map: things are."""

from dataclasses import dataclass, field

from .reasons import Reason
from .records import SUPPLIED, Source


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Group:
    """People who act as one, few or many. A sort of group is a subclass, under the same `@dataclass(...)`.

    Its start is the year it came or was formed, and its end the year it left or broke up.
    """

    id: int = field(default=SUPPLIED)
    start: int = field(default=SUPPLIED)
    end: int | None = None
    by: Source = field(default=SUPPLIED)
    cause: Reason = field(default=SUPPLIED)
    why: Reason | None = None
    """Why it ended."""
    name: str
    belongs_to: list[int] = field(default_factory=list[int])
    """The ids of the larger groups it is part of."""

    def __repr__(self) -> str:
        return f"{type(self).__name__} {self.id}"
