"""The fabric: what is built, as fire and wear see it.

They must see what stands, or they could not work on it. They are not handed the records, but a copy of what
matters to them, and nothing of people: not who lives there, what they can pay, what they do for a living, or
what a place is worth.
"""

from dataclasses import dataclass
from typing import NamedTuple

from shapely import Polygon

from townkit.ground.ground import Ground


class Piece(NamedTuple):
    """One thing that is built."""

    id: int
    """For `Falls`. It says nothing else."""
    outline: Polygon
    material: str
    since: int
    """The year it was built."""
    left: int | None
    """The year from which nobody keeps it up, or None if somebody does."""


@dataclass(frozen=True, eq=False)
class Fabric:
    """All that a `Process[Fabric]` is handed, besides the clock and its own chance."""

    ground: Ground
    pieces: tuple[Piece, ...]
    """All that stands, the oldest first."""
