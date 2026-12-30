"""Features: what is special about one ground and lies at a certain place on it.

    for crossing in ground.features_of(Crossing):           # none, one or several
        ...
    ground.metres_below(centre, places)                     # along the flows
    ground.shoreline(shore)

A site makes them and gives them to its ground. Each class says which capabilities it provides. When the
ground moves, each feature says what becomes of it. A site may have a class of its own, such as a channel that
is a `Flow` with an outlet. The ground holds that in the same way.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from functools import cached_property
from typing import TYPE_CHECKING, ClassVar

import numpy as np
import shapely
from shapely import LineString, Point, Polygon

from townkit.kernel.capabilities import Capability
from townkit.kernel.params import Parameters

from .maps import Place

if TYPE_CHECKING:
    from .ground import Ground, GroundChange

CROSSING = Capability("feature.crossing", "an easy way over what is hard to go over")
FLOW = Capability("feature.flow", "water that runs one way")
SHORE = Capability("feature.shore", "the edge of a sea")
LANDING = Capability("feature.landing", "a place on a shore where boats come in")


@dataclass(frozen=True)
class Feature:
    """The base of all features. A subclass is a frozen dataclass too."""

    provides: ClassVar[tuple[Capability, ...]]
    """A class that builds on another names those of the other as well: `(*Flow.provides, CHANNEL)`."""

    def check(self, ground: "Ground") -> None:
        """Refuses a feature that makes no sense on the ground that a site gives it to."""

    def after_move(self, change: "GroundChange") -> "Feature | None":
        """What becomes of it when the ground moves: itself, another in its place, or None if it is gone.

        `change.after` still has the features from before.
        """
        return self


@dataclass(frozen=True)
class Crossing(Feature):
    """A place where one can get over water, or through hills: a ford, a gap, a pass.

    What people build here is theirs, and is a record. It does not change the crossing. Whoever needs both
    looks for a record that meets the `area`.
    """

    provides = (CROSSING,)

    place: Place
    """The middle of it."""
    across: tuple[float, float]
    """The way over, as a step of 1 metre: so far to the east, and so far to the south. From either side."""
    width: float
    """Metres to go from one side to the other."""
    wait: float
    """What it costs whoever goes over, on top of the going, in metres of level going. It is not in
    `ground.cost`. Spread over the width it is `wait / width` a metre."""
    approach: float
    """Metres on each side that belong to it: the bank, down which one comes to a ford."""
    breadth: float
    """Metres from one edge of the way over to the other. Within that, ways may go over the water."""

    def __post_init__(self) -> None:
        numbers = (*self.place, *self.across, self.width, self.wait, self.approach, self.breadth)
        if not np.isfinite(numbers).all():
            raise ValueError(f"every number of a crossing must be finite: {self}")
        if abs(np.hypot(*self.across) - 1) > 1e-6:
            raise ValueError(f"the way across a crossing must be a step of 1 metre, not {self.across}")
        if self.width <= 0 or self.breadth <= 0:
            raise ValueError(f"the width and the breadth of a crossing must be above 0: {self}")
        if self.wait < 0 or self.approach < 0:
            raise ValueError(f"the wait and the approach of a crossing must be 0 or more: {self}")

    @cached_property
    def line(self) -> LineString:
        """The way over, with the approach on both sides."""
        return self.line_beyond(self.approach)

    @cached_property
    def area(self) -> Polygon:
        """The ground and the water that belong to it."""
        return self.line.buffer(self.breadth / 2)

    def line_beyond(self, metres: float) -> LineString:
        """The way over, and so many metres further on both sides."""
        reach = self.width / 2 + metres
        return LineString([self._place_at(-reach), self._place_at(reach)])

    def _place_at(self, metres: float) -> Place:
        """So many metres from the middle, on the way over."""
        return self.place[0] + self.across[0] * metres, self.place[1] + self.across[1] * metres

    def check(self, ground: "Ground") -> None:
        for end in map(Point, self.line.coords):
            if not ground.outline.covers(end):
                raise ValueError(f"the crossing at {self.place} reaches off the map, to {end}")
            if ground.meets_water(end):
                raise ValueError(f"the crossing at {self.place} ends in open water, at {end}")
        if ground.cost_without_crossings()[ground.cells_along(self.line)].max() <= ground.going.crossing:
            raise ValueError(
                f"the crossing at {self.place} is over ground that is easy to go over without it. "
                "A place is metres to the east first, and then to the south"
            )

    def after_move(self, change: "GroundChange") -> "Crossing | None":
        """It grows as wide as the water, if that took a bank. It is gone if no other side is left on the
        map, or if the water under it is gone.
        """
        if not change.area.intersects(self.area):
            return self
        if change.before.meets_water(self.line) and not change.after.meets_water(self.line):
            return None
        back = self._metres_to_ground(change.after, -1)
        on = self._metres_to_ground(change.after, 1)
        if not np.isfinite(back + on):
            return None
        if back + on == 0:
            return self
        return replace(self, place=self._place_at((on - back) / 2), width=self.width + back + on)

    def _metres_to_ground(self, ground: "Ground", side: int) -> float:
        """How much further than now it is to the bank, on one side. Infinite if there is none on the map."""
        edge = self._place_at(side * self.width / 2)
        far = self._place_at(side * (self.width + ground.width + ground.height))
        way = LineString([edge, far]).intersection(ground.outline)
        dry = way.difference(ground.water_outline)
        return np.inf if dry.is_empty else Point(edge).distance(dry)


@dataclass(frozen=True)
class Flow(Feature):
    """Water that runs one way: a river, a stream, a channel. It may be too narrow for the map of water.

    It stays as it is when the ground moves. Water that is turned aside is a new `Flow`, and is made by
    whatever turned it.
    """

    provides = (FLOW,)

    line: LineString
    """Its middle, from where it comes to where it goes. It may begin and end off the map."""

    def __post_init__(self) -> None:
        if not isinstance(self.line, LineString):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise TypeError(f"a flow runs along a LineString, not a {type(self.line).__name__}")
        if self.line.has_z:
            raise ValueError("the line of a flow has heights: shapes are flat")
        if self.line.is_empty or not self.line.is_valid:
            raise ValueError(f"a flow needs two places or more, one below the other, not {self.line}")

    def check(self, ground: "Ground") -> None:
        if not self.line.intersects(ground.outline):
            raise ValueError(f"the flow from {self.line.coords[0]} to {self.line.coords[-1]} is off the map")


@dataclass(frozen=True)
class Shore(Feature):
    """The edge of a sea. It moves with the water, so only the sea is named, and the ground finds the line."""

    provides = (SHORE,)

    sea: Place
    """A place out at sea, which tells the sea from other water. Best is the edge of the map, far from land:
    if the place itself becomes ground, the water nearest to it is taken for the sea."""

    def check(self, ground: "Ground") -> None:
        if not ground.meets_water(Point(self.sea)):
            raise ValueError(f"the sea of a shore is said to be at {self.sea}, where there is no open water")
        if ground.shoreline(self).is_empty:
            raise ValueError(f"the sea at {self.sea} meets no ground on the map, so it has no shore")


class WeighsLandings(Parameters, ABC):
    """How a site weighs its shore for a landing. A landing may carry one, so that a quay can be put at the
    best place near the landing in use, on the ground as it is then."""

    @abstractmethod
    def best_near(self, ground: "Ground", place: Place, within: float) -> "Landing | None":
        """The best landing within so many metres of a place, or None if no shore is that near."""


@dataclass(frozen=True)
class Landing(Feature):
    """A place on the water's edge where boats can come in: sheltered water, deep water near, and dry ground
    behind. The site finds it. What people build there, such as a quay, is a record and does not move it.

    It keeps to the edge of the water. Where the shore moves, by silt or by the sea taking land, it goes to
    the nearest place on the new edge. So boats come ashore by the silt until a quay is built.
    """

    provides = (LANDING,)

    place: Place
    """On the water's edge."""
    inland: tuple[float, float]
    """The way up from the water, as a step of 1 metre."""
    weighs: WeighsLandings | None = field(default=None, compare=False)
    """How the site weighs its shore, if it says. It goes with the landing when that moves."""

    KEEP_OFF: ClassVar[float] = 20.0
    """Metres from the edge of the map, within which it is not moved: that edge is no shore."""

    def __post_init__(self) -> None:
        if not np.isfinite((*self.place, *self.inland)).all():
            raise ValueError(f"every number of a landing must be finite: {self}")
        if abs(np.hypot(*self.inland) - 1) > 1e-6:
            raise ValueError(f"the way inland from a landing must be a step of 1 metre, not {self.inland}")

    def check(self, ground: "Ground") -> None:
        if not ground.outline.covers(Point(self.place)):
            raise ValueError(f"the landing at {self.place} is off the map")
        if ground.water_outline.boundary.distance(Point(self.place)) > ground.cell:
            raise ValueError(f"the landing at {self.place} is not on the water's edge")

    def best_near(self, ground: "Ground", place: Place, within: float) -> "Landing | None":
        """Where boats would best come in within so many metres of a place, on the ground as it is now: where
        a quay is to go. A site that knows how to weigh its shore says so (`weighs`); else it is the nearest
        place on the water's edge, or None if no edge is that near."""
        if self.weighs is not None:
            return self.weighs.best_near(ground, place, within)
        edge = shapely.intersection(
            ground.water_outline.boundary, ground.outline.buffer(-self.KEEP_OFF, join_style="mitre")
        )
        if edge.is_empty or edge.distance(Point(place)) > within:
            return None
        east, south = shapely.shortest_line(Point(place), edge).coords[-1]
        nearest = (float(east), float(south))
        inland = ground.inland(nearest)
        return replace(self, place=nearest, inland=self.inland if inland == (0.0, 0.0) else inland)

    def after_move(self, change: "GroundChange") -> "Landing | None":
        """At the nearest place of the new edge, if that is not where it is. Gone if no edge is left."""
        edge = shapely.intersection(
            change.after.water_outline.boundary,
            change.after.outline.buffer(-self.KEEP_OFF, join_style="mitre"),
        )
        if edge.is_empty:
            return None
        here = Point(self.place)
        if edge.distance(here) < STILL_THERE:
            return self
        east, south = shapely.shortest_line(here, edge).coords[-1]
        place = (float(east), float(south))
        inland = change.after.inland(place)
        return replace(self, place=place, inland=self.inland if inland == (0.0, 0.0) else inland)


STILL_THERE = 0.01
"""Metres. A landing this close to the water's edge is on it."""


@dataclass(frozen=True)
class Bluff(Feature):
    """A height that stands out, and that people would notice. The first centre likes to be near one.

    No part can need one, so it provides nothing. It stays when the ground moves.
    """

    provides = ()

    place: Place
    """The top of it. It may be just off the map."""

    def __post_init__(self) -> None:
        if not np.isfinite(self.place).all():
            raise ValueError(f"a bluff cannot be at {self.place}")


def shoreline_of(sea: Polygon, within: Polygon) -> LineString:
    """The longest piece of the edge of the sea, inside an area. Empty if there is none."""
    edge = sea.boundary.intersection(within)
    if not isinstance(edge, LineString):
        edge = shapely.line_merge(edge)
    pieces = [piece for piece in shapely.get_parts(edge).tolist() if isinstance(piece, LineString)]
    return max(pieces, key=lambda piece: piece.length, default=LineString())
