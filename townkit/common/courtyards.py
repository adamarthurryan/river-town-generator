"""The plot form `courtyards`: compact plots wall to wall, each built over round a court open to the sky.

    COURTYARDS = Courtyards(width=(8.5, 13.5), depth=(9, 14), setback=2.2, keep=2.0)
    HOUSE = BuildHouse(form=CourtyardHouse(), ...)

Plots are laid out along a street as strips are, but short and wide, and rows seldom break. **A plot takes in
the scraps of ground beside it** that are too narrow for anybody else, so plots fill a block to its core. **A
plot closes the far end of a lane that ends blind** (a street whose `closed` is above 0, which begins at that
end). **It is split from front to back,** into two houses side by side, each with its own door.

**The house covers the whole plot** round a court whose share of it is drawn. Where its wings would be thinner
than `wing`, there is no court. **Its door** is on the front, where it faces no other door across the way.

This is the old generator's `Courtyards` (`rivertown/plots.py`), and its numbers.
"""

import math
from collections.abc import Sequence
from typing import ClassVar

import numpy as np
import shapely
from shapely import LineString, Point, Polygon, affinity, box
from shapely.geometry.base import BaseGeometry

from townkit.ground.maps import Place
from townkit.ground.shapes import GRID, polygons_of
from townkit.kernel.ask import Ask
from townkit.kernel.params import guess, param
from townkit.model.works import works_that_keep

from .build_house import HouseForm
from .frame import Frame
from .kinds import Building, Plot
from .plot_form import Lot
from .strips import Strips, as_place


class Courtyards(Strips):
    """Compact plots wall to wall, which take in the scraps of ground beside them.

    The numbers that have a default are those of the old generator, the sizes those of its medina."""

    seldom_set: ClassVar[tuple[str, ...]] = (*Strips.seldom_set, "touch", "most", "spikes")

    width: tuple[float, float] = param(
        guess((8.5, 13.5)), "m", "along the street: the least and the most", least=1
    )
    depth: tuple[float, float] = param(guess((9.0, 14.0)), "m", "back from the street: the same", least=1)
    least: float = param(guess(45.0), "m2", "the smallest plot that is of use", least=0)
    breaks: float = param(guess(0.3), "share", "how often a row of plots stops", least=0, most=1)
    gap: tuple[float, float] = param(guess((0.0, 0.0)), "m", "what is left open where a row stops", least=0)
    fill: float = param(
        guess(6.0), "m", "scraps of ground no wider than this, beside a plot, are taken into it", least=0
    )
    most: float = param(guess(0.5), "share", "of a plot, as much as its scraps may add", least=0)
    touch: tuple[float, float] = param(
        guess((0.3, 0.7)), "share", "of the front, from where to where it must be open", least=0, most=1
    )
    spikes: float = param(guess(0.5), "m", "thinner points of a plot are left off", least=0)
    ends: bool = True
    """Whether a plot closes the far end of a lane that ends blind."""

    def frames_along(
        self, line: LineString, rng: np.random.Generator, setback: float | None = None, blind: bool = False
    ) -> list[Frame]:
        back = self.setback if setback is None else setback
        closing = [self.at_the_end(line, rng, back)] if blind and self.ends else []
        return [*closing, *super().frames_along(line, rng, back)]

    def at_the_end(self, line: LineString, rng: np.random.Generator, setback: float) -> Frame:
        """A plot across the far end of a lane, as wide and deep as any, facing back along it, as far from
        its end as plots along it are from its middle. (The old generator had 0.4 m, and let a plot reach
        0.3 m into the room it keeps.)"""
        end = np.array(line.coords[0])
        before = np.array(line.interpolate(min(4.0, line.length)).coords[0])
        ahead = (end - before) / max(float(np.hypot(*(end - before))), 1e-6)
        across = np.array([-ahead[1], ahead[0]])
        width, depth = float(rng.uniform(*self.width)), float(rng.uniform(*self.depth))
        front = end + ahead * setback
        left, right = front - across * width / 2, front + across * width / 2
        corners = (left, right, left + ahead * depth, right + ahead * depth)
        start, finish, back_start, back_end = (as_place(corner.tolist()) for corner in corners)
        return Frame(start, finish, back_start, back_end)

    def needs_open(self, frame: Frame) -> LineString:
        """The middle of the front, and the ground behind it as far as a court."""
        first, last = self.touch
        return LineString([frame.at(first, 0.04), frame.at(last, 0.04), frame.at(0.5, 0.28)])

    def outline(self, ask: Ask, lot: Lot) -> Polygon:
        """The plot, with the scraps beside it that are too narrow for anybody else: up to `fill` metres
        between it and the next plot, street or yard, and together no more than `most` of the plot."""
        ground = largest(shapely.set_precision(lot.ground, GRID))
        if ground is None:
            return lot.ground
        reach = self.fill / 2
        around = ground.buffer(2 * reach)
        others = [plot.geom for plot in ask.near(Plot, ground, 2 * reach)]
        others += [works.geom for works in works_that_keep(ask, around)]
        fixed = union([*self.lasting(ask, around), *others])
        near = polygons_of(shapely.intersection(fixed, mended(ground.buffer(4 * reach)), grid_size=GRID))
        built = union([near, ground])
        shut = on_grid(built.buffer(reach, join_style="mitre").buffer(-reach, join_style="mitre"))
        scraps = polygons_of(shapely.difference(shut, built, grid_size=GRID))
        scraps = shapely.intersection(scraps, on_grid(around), grid_size=GRID)
        room = self.most * ground.area
        taken: list[Polygon] = []
        for scrap in sorted(polygons_of(scraps).geoms, key=lambda piece: piece.area):
            if scrap.area <= 0.3 or scrap.area >= room:
                continue
            if scrap.buffer(0.05).intersection(ground).area > 0.05:
                taken.append(scrap)
                room -= scrap.area
        if not taken:
            return ground
        whole = less(union([scrap.buffer(0.06) for scrap in taken] + [ground]), fixed)
        if whole is not None:
            tidy = Polygon(whole.exterior).buffer(-self.spikes, join_style="mitre")
            whole = less(largest(tidy.buffer(self.spikes, join_style="mitre")), fixed)
        if whole is None or any(Polygon(hole).area > 1 for hole in whole.interiors):
            return ground  # it would reach round somebody else's plot
        return whole if whole.area >= ground.area * 0.97 else ground

    def halves(self, plot: Plot) -> list[tuple[Frame, Polygon]]:
        """Two houses side by side, each with its own door: whatever shape the plot has, it is cut from the
        middle of its front straight to the back."""
        frame = plot.frame
        middle, back = np.array(frame.at(0.5, 0)), np.array(frame.at(0.5, 1))
        ahead = (back - middle) / max(float(np.hypot(*(back - middle))), 1e-6)
        side = np.array([ahead[1], -ahead[0]])
        if (np.array(frame.front_start) - middle) @ side < 0:
            side = -side
        found: list[tuple[Frame, Polygon]] = []
        for along, way in (((0.0, 0.5), side), ((0.5, 1.0), -side)):
            corners = [middle - ahead * 60, middle + ahead * 60, middle + ahead * 60 + way * 60]
            half = Polygon([*corners, middle - ahead * 60 + way * 60])
            piece = largest(shapely.intersection(plot.geom, half, grid_size=GRID))
            found.append((frame.piece(along), piece or Polygon()))
        return found


class CourtyardHouse(HouseForm):
    """The whole plot built over, round a court open to the sky, with its door on the street where it faces no
    other door. The numbers are those of the old generator's medina."""

    seldom_set: ClassVar[tuple[str, ...]] = ("inside", "lean", "least", "smallest_court", "steps")

    court: tuple[float, float] = param(
        guess((0.17, 0.34)), "share", "of the plot, how much the court takes: the least and the most", least=0
    )
    wing: float = param(guess(2.5), "m", "the least depth of the rooms round the court", least=0)
    doors: float = param(
        guess(3.0), "m", "so far to one side of a door across the way is as good as any", least=0
    )
    inside: float = param(guess(0.12), "m", "how far its walls keep from the edge of the plot", least=0)
    lean: float = param(guess(0.8), "m", "how far the court may lie off the middle, each way", least=0)
    least: float = param(guess(22.0), "m2", "the smallest house", least=1)
    smallest_court: float = param(guess(5.0), "m2", "a smaller court is no court", least=0)
    steps: int = param(guess(14), "count", "places along the front where a door may be", least=2)

    def outline(self, plot: Plot, walk: float, rng: np.random.Generator) -> Polygon | None:
        within = largest(plot.geom.buffer(-self.inside, join_style="mitre"))
        share = float(rng.uniform(*self.court))
        off = rng.uniform(-self.lean, self.lean, 2)
        if within is None or within.area < self.least:
            return None
        walls = Polygon(within.exterior)
        inner = largest(walls.buffer(-self.wing, join_style="mitre"))
        if inner is None or inner.area < self.smallest_court:
            return walls
        middle = inner.centroid if inner.contains(inner.centroid) else inner.representative_point()
        frame = plot.frame
        stretch = float(np.clip(math.sqrt(frame.width / max(frame.depth, 1e-6)), 0.75, 1.33))
        side = math.sqrt(share * walls.area)
        east, south = np.array(frame.front_end) - np.array(frame.front_start)
        court = box(-side * stretch / 2, -side / stretch / 2, side * stretch / 2, side / stretch / 2)
        court = affinity.rotate(court, math.degrees(math.atan2(south, east)), origin=(0, 0))
        court = affinity.translate(court, middle.x + off[0], middle.y + off[1])
        open_court = largest(court.intersection(inner))
        if open_court is None or open_court.area < self.smallest_court:
            return walls
        return Polygon(walls.exterior, [open_court.exterior])

    def door(self, ask: Ask, plot: Plot, walls: Polygon) -> Place | None:
        """The place on the front that is furthest from the doors across the way. One `doors` metres to one
        side is as good as any, and nearer the middle is a little better."""
        frame = plot.frame
        along = np.array(frame.front_end, float) - np.array(frame.front_start, float)
        along /= max(float(np.hypot(*along)), 1e-6)
        middle = np.array(frame.at(0.5, 0))
        reach = frame.width / 2 + 8
        across: list[float] = []
        for house in ask.near(Building, plot.geom, reach):
            if house.plot == plot.id or house.door is None:
                continue
            offset = np.array(house.door) - middle
            if abs(offset @ np.array([-along[1], along[0]])) > 1 and float(np.hypot(*offset)) < reach:
                across.append(float(offset @ along))

        def worth(share: float) -> float:
            metres = (share - 0.5) * frame.width
            return min([abs(metres - other) for other in across] + [self.doors]) - 0.05 * abs(metres)

        best = max(np.linspace(0.12, 0.88, self.steps).tolist(), key=worth)
        edge = plot.geom.exterior
        door = edge.interpolate(edge.project(Point(frame.at(best, 0))))
        return round(door.x, 2), round(door.y, 2)


def on_grid(shape: BaseGeometry) -> BaseGeometry:
    """Its polygons, mended and with their corners on the grid. A buffer may leave a shape that the next
    overlay cannot read. A speck that mending left inside another piece is taken into it."""
    found = polygons_of(shapely.set_precision(shapely.make_valid(shape), GRID))
    if found.is_valid:
        return found
    return polygons_of(shapely.union_all(list(found.geoms), grid_size=GRID))


def mended(shape: BaseGeometry) -> BaseGeometry:
    """As it is, if the next overlay can read it, or else on the grid. A buffer of a plot with a thin spike
    once gave a speck inside its outline (medina seed 2, after the plague of 1400)."""
    return shape if shape.is_valid else on_grid(shape)


def largest(shape: BaseGeometry | None) -> Polygon | None:
    """The largest outline in what cutting or joining gave, or None if there is none."""
    if shape is None or shape.is_empty:
        return None
    pieces = polygons_of(shape if shape.is_valid else shape.buffer(0)).geoms
    return max(pieces, key=lambda piece: piece.area, default=None)


def union(shapes: Sequence[BaseGeometry]) -> BaseGeometry:
    """All of some areas, without the points and lines that cutting may have left."""
    return polygons_of(shapely.union_all([polygons_of(shape) for shape in shapes], grid_size=GRID))


def less(shape: BaseGeometry | None, other: BaseGeometry) -> Polygon | None:
    """The largest piece of a shape outside another."""
    if shape is None:
        return None
    return largest(shapely.difference(polygons_of(shape), polygons_of(other), grid_size=GRID))
