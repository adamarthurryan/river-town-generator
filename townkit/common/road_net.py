"""The roads as a net: which way leads from place to place along them, and how a new one is joined to them.

    net = RoadNet(ask.standing(Road))
    net.way(place, other)                           # the roads one takes, or None if they do not lead there
    line = smooth_line(places)                      # a track, from places in the middle of cells
    lay(tx, line, ...)                              # as roads, in pieces

Roads meet where one ends on another, at its end or along it. Two that only cross do not meet.
"""

import itertools
import math
from collections.abc import Iterable, Sequence
from typing import Any

import networkx as nx
import numpy as np
import shapely
from shapely import LineString, Point

from townkit.ground.maps import Numbers, Place
from townkit.ground.raster import smoothed
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction

from .barriers import break_through
from .kinds import Compound, GradeChange, Plot, Road

TOUCH = 0.5
"""Metres. A road that ends this near to another ends on it."""


class RoadNet:
    """Some roads, as they are now."""

    def __init__(self, roads: Sequence[Road]) -> None:
        self.roads = tuple(roads)
        self._net: Any = nx.Graph()
        self._joints: Numbers = np.empty((0, 2))
        """The places where a road ends. The number of its line is what the net calls one."""
        if not roads:
            return
        ends = [end for road in roads for end in (road.geom.coords[0], road.geom.coords[-1])]
        self._joints = np.unique(np.round(ends, 2), axis=0)
        tree = shapely.STRtree(np.asarray(shapely.points(self._joints)))
        for road in roads:
            touching = tree.query(road.geom, predicate="dwithin", distance=TOUCH).tolist()
            along = sorted((road.geom.project(Point(self._joints[joint])), joint) for joint in touching)
            for (here, one), (there, other) in itertools.pairwise(along):
                self._add(one, other, there - here, road)

    def _add(self, one: int, other: int, metres: float, road: Road) -> None:
        if not self._net.has_edge(one, other) or self._net.edges[one, other]["metres"] > metres:
            self._net.add_edge(one, other, metres=metres, road=road)

    def way(self, start: Place, end: Place) -> list[Road] | None:
        """The roads of the shortest way, from the joint that is nearest to one place to that nearest to the
        other. None if there is no way, or if no road begins within a few metres of them."""
        first, last = self._joint_at(start), self._joint_at(end)
        if first is None or last is None or not nx.has_path(self._net, first, last):
            return None
        joints: list[int] = nx.shortest_path(self._net, first, last, weight="metres")
        roads = [self._net.edges[one, other]["road"] for one, other in itertools.pairwise(joints)]
        return list(dict.fromkeys(roads))

    def has_joint(self, place: Place) -> bool:
        """Whether a road begins or ends here."""
        return self._joint_at(place) is not None

    def are_joined(self, road: Road, other: Road) -> bool:
        """Whether one can go from the one to the other by road."""
        joints = [self._joint_at(first_of(one.geom)) for one in (road, other)]
        return None not in joints and nx.has_path(self._net, *joints)

    def _joint_at(self, place: Place) -> int | None:
        if not len(self._joints):
            return None
        metres = np.hypot(*(self._joints - place).T)
        nearest = int(np.argmin(metres))
        return nearest if metres[nearest] <= 2 * TOUCH and nearest in self._net else None


# ---- Joining


def nearest_road(ask: Ask, place: Place) -> Road:
    return min(ask.standing(Road), key=lambda road: road.geom.distance(Point(place)))


def join_at(tx: Transaction, place: Place, snap: float) -> Place:
    """A place on the road nearest to here, for a new one to end on.

    It is the end of that road if this is no further than `snap`. Else a road that travellers wear at this
    moment is cut in two there, so that each half can have a traffic of its own. One that was there before
    stays whole: its plots have it as their address.
    """
    road = nearest_road(tx.ask, place)
    along = road.geom.project(Point(place))
    if along <= snap:
        return first_of(road.geom)
    if along >= road.geom.length - snap:
        return first_of(road.geom.reverse())
    joint = road.geom.interpolate(along)
    if is_being_worn(tx, road):
        for half in cut_at(road.geom, [along]):
            tx.replace(
                [road],
                Road,
                geom=half,
                cause=road.cause,
                grade=list(road.grade),
                through=road.through,
                passing=dict(road.passing),
            )
    return joint.x, joint.y


def is_being_worn(tx: Transaction, road: Road) -> bool:
    """Whether the same people made it this year, and nobody has settled on it."""
    settled = [*tx.ask.standing(Plot), *tx.ask.standing(Compound)]
    is_new = road.start == tx.ask.year and road.by == tx.by
    return is_new and all(one.road != road.id for one in settled)


def lay(tx: Transaction, line: LineString, piece: float) -> list[Road]:
    """Roads along a line, each about as long as `piece`. So a long road can be busy at one end only. Where
    it crosses a wall with no way through, a postern is opened."""
    count = max(1, round(line.length / piece))
    cuts = [line.length * number / count for number in range(1, count)]
    break_through(tx, line)
    return [tx.add(Road, geom=part, grade=[GradeChange(tx.ask.year, 0)]) for part in cut_at(line, cuts)]


# ---- Lines


def point_on(line: LineString, place: Place) -> Point:
    """The point of a line that is nearest to a place."""
    return line.interpolate(line.project(Point(place)))


def first_of(line: LineString) -> Place:
    east, south = line.coords[0]
    return east, south


def cut_at(line: LineString, cuts: Iterable[float]) -> list[LineString]:
    """The pieces of a line, cut at so many metres from its start. Each begins exactly where the last ends."""
    places = [Point(line.coords[0]), *(line.interpolate(metres) for metres in cuts), Point(line.coords[-1])]
    metres = [0.0, *cuts, line.length]
    vertices = [(line.project(Point(corner)), corner) for corner in line.coords[1:-1]]
    pieces: list[LineString] = []
    for number, (start, end) in enumerate(itertools.pairwise(metres)):
        between = [corner for along, corner in vertices if start + 1e-6 < along < end - 1e-6]
        pieces.append(LineString([places[number].coords[0], *between, places[number + 1].coords[0]]))
    return pieces


STEP = 5.0
"""Metres between the places of a line that is smoothed, so that it is smoothed alike everywhere."""


def smooth_line(places: Sequence[Place], width: float) -> LineString:
    """A line through places in the middle of cells, without its corners. Its ends stay where they are.

    `width` says how far along the line a bend is spread out, in metres (a Gaussian).
    """
    line = LineString(places)
    count = max(3, math.ceil(line.length / STEP))
    even = shapely.get_coordinates(
        shapely.line_interpolate_point(line, np.linspace(0, 1, count + 1), normalized=True)
    )
    # Beyond each end the line goes on as its own image, turned round the end. So the end is not drawn in.
    margin = min(count, math.ceil(3 * width / STEP))
    before = 2 * even[0] - even[margin:0:-1]
    after = 2 * even[-1] - even[-2 : -margin - 2 : -1]
    longer = np.vstack([before, even, after])
    curve = np.column_stack([smoothed(numbers, width / STEP) for numbers in longer.T])[
        margin : margin + count + 1
    ]
    curve[0], curve[-1] = places[0], places[-1]
    return LineString(curve)
