"""The fabric: what is built, as fire and wear see it.

They must see what stands, or they could not work on it. They are not handed the records, but a copy of what
matters to them, and nothing of people: not who lives there, what they can pay, what they do for a living, or
what a place is worth.

A process on the fabric may say which fields make it likelier to begin at a piece (`OnFabric.weighs`), as a
fire begins sooner among crowded houses and by a forge. It is handed the score of each piece, and not the
fields, nor whom they are about.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import cached_property
from typing import NamedTuple

import numpy as np
from shapely import Polygon
from shapely.geometry.base import BaseGeometry

from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers
from townkit.ground.process import Process

from .fields import Weights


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
    enclosed: BaseGeometry | None = None
    """The ground inside a town wall that is closed, if one stands. A fire does not cross it."""
    scores: Callable[[], Numbers] | None = None
    """Works out `likely`, which is asked only in a turn in which the process acts."""

    @cached_property
    def likely(self) -> Numbers:
        """For each piece, in their order, the score of the fields that the process weighs
        (`OnFabric.weighs`). Empty if it weighs none."""
        return np.zeros(0) if self.scores is None else self.scores()


class OnFabric(Process[Fabric]):
    """The base of a process on what is built that weighs fields, such as a fire."""

    weighs: Mapping[str, float] = field(default_factory=dict[str, float])
    """Which fields of a piece make it likelier that the process begins there, each with its weight."""

    @property
    def weights(self) -> Weights:
        return Weights(f"where {self} begins", self.weighs)
