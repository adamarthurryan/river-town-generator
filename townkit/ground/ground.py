"""The ground: the maps every site gives, what is worked out from them, and how the ground can move.

    ground = ask.ground(Ground)
    ground.slope[ground.cell_at(place)]
    ground.is_same_region(place, other)
    ground.features_of(Crossing)

    change = tx.move_ground(ground.sink(area, depth=1.6))
    for thing in tx.ask.near(Record, change.lost, 0):
        ...

A ground never changes. `sink` and `raise_` give a `GroundChange`, with another ground in it, and only an act
puts that in the world. So a map that was worked out is never old: it belongs to one ground, and other ground
works out its own.
"""

from collections.abc import Mapping
from dataclasses import InitVar, dataclass, field, replace
from functools import cached_property, lru_cache
from types import MappingProxyType
from typing import Any, NamedTuple

import numpy as np
import shapely
from numpy.typing import ArrayLike, NDArray
from shapely import LineString, MultiPolygon, Point, Polygon
from shapely.geometry.base import BaseGeometry

from townkit.kernel.capabilities import Capability
from townkit.kernel.params import Parameters, guess, param

from .features import Crossing, Feature, Flow, Shore, shoreline_of
from .maps import Cell, Cells, Counts, Marks, Numbers, Place, cell_centres, cells_at, locked, same_maps
from .raster import distance_to, grown, pieces_of, smoothed, ways_from
from .shapes import GRID, checked_area, polygons_of

INLAND_SMOOTHING = 4.0
"""Cells. The way inland is that of the water's edge smoothed over about this many cells, as the old coast."""

NO_ROCK = -1
"""In the map of rock: none within reach, for it lies under ground that was laid on it."""


class Going(Parameters):
    """What it costs to go over the ground. Level, dry and even ground costs 1 for each metre."""

    smoothing: float = param(
        guess(1.2), "cells", "humps up to about this wide do not count as slope", least=0
    )
    steepness: float = param(
        guess(13.0), "share", "a slope costs (this times the slope) squared on top of level going", least=0
    )
    steepest: float = param(guess(60.0), "share", "the most that a slope adds", least=0)
    wet: float = param(guess(1.6), "share", "what wet ground adds", least=0)
    water: float = param(
        guess(500.0), "share", "what a metre of open water costs, in place of the rest", least=1
    )
    crossing: float = param(
        guess(4.0),
        "share",
        "what a metre of a crossing and its approach costs, in place of the rest",
        least=0,
    )
    rim_width: int = param(guess(6), "cells", "how wide the rim along the edge of the map is", least=0)
    rim: float = param(guess(5.0), "share", "what the rim adds, so that ways keep off the edge", least=0)


def slope_of(elevation: Numbers, water_level: float, cell: float, going: Going) -> Numbers:
    """The map `Ground.slope`, for a site that needs it before there is a ground: to say where woods stand, or
    where a ford is easy to come to. Give it the same `Going` as the ground.
    """
    surface = np.maximum(elevation, water_level)
    southward, eastward = np.gradient(smoothed(surface, going.smoothing), cell)
    return locked(np.hypot(eastward, southward))


@dataclass(frozen=True)
class Layer:
    """One layer of rock, and what can be dug from it."""

    name: str
    gives: Mapping[str, float] = field(default_factory=dict[str, float])
    """How good each thing from it is, as a share of the best: `{"stone": 0.7}`."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "gives", MappingProxyType(dict(self.gives)))


class Supply(NamedTuple):
    """Something that can be dug, as whoever wants it at one place sees it."""

    quality: float
    """A share of the best."""
    haul: float
    """What it costs to cart it here, in metres of level going. Infinite if no way or no outcrop is there."""


@dataclass(frozen=True, kw_only=True, eq=False, repr=False)
class Ground:
    """What is listed first is given by the site. All else is worked out from it.

    The maps have one shape, which says how large the ground is. They are copied and locked when it is made.
    """

    cell: float
    """Metres along each side of a cell."""
    elevation: Numbers
    """Height of the ground in metres, and of the bed where there is open water. The site says from where."""
    water: Marks
    """Where there is open water, for good. It is not ground, and is in no region."""
    water_outline: MultiPolygon
    """The same water as a shape, for whatever is drawn finer than a cell. It may reach off the map."""
    wet: Marks
    """Low ground that floods now and then. Open water may be marked too, and counts as water."""
    rock: Counts
    """The number of the layer that comes to the surface, counted from 0, or `NO_ROCK`."""
    roughness: Numbers
    """How uneven the going is, as a factor on what it costs. 1 is even."""
    wood: Numbers
    """How thick the wood was before anyone came. 0 and less is open, 1 is deep wood. What stands of it later
    is not known here. The first tracks keep out of it, and the trees of the saved file follow from it."""
    layers: tuple[Layer, ...]
    """The layers of rock, from the bottom up."""
    water_level: float
    """How high open water stands, in metres, on the same scale as the elevation."""
    going: Going = Going()
    features: tuple[Feature, ...] = ()
    """What is special about this ground: crossings, flows, shores, and whatever else the site has."""
    from_site: InitVar[bool] = True
    """Whether the outline of the water is held against its cells, and the features against the ground. Not
    needed after a move."""

    def __post_init__(self, from_site: bool) -> None:
        # In this order, since each check stands on those before it.
        if not (np.isfinite(self.cell) and self.cell > 0):
            raise ValueError(f"a cell cannot be {self.cell} metres wide")
        for name, kind in MAPS.items():
            object.__setattr__(self, name, self._checked_map(name, kind))
        if not (self.roughness > 0).all():
            raise ValueError("the map 'roughness' is a factor, and must be above 0 everywhere")
        if not np.isfinite(self.water_level):
            raise ValueError(f"the water cannot stand at {self.water_level} metres")
        if self.rock.min() < NO_ROCK or self.rock.max() >= len(self.layers):
            raise ValueError(
                f"the map 'rock' runs from {self.rock.min()} to {self.rock.max()}, and there are "
                f"{len(self.layers)} layers, counted from 0"
            )
        object.__setattr__(
            self, "water_outline", checked_area(self.water_outline, "the outline of the water")
        )
        shapely.prepare(self.water_outline)
        object.__setattr__(self, "features", tuple(self.features))
        for feature in self.features:
            if not isinstance(feature, Feature):  # pyright: ignore[reportUnnecessaryIsInstance]
                raise TypeError(f"{feature!r} is not a feature of the ground, such as a Crossing or a Flow")
        if from_site:
            self._check_water()
            for feature in self.features:
                feature.check(self)

    def _checked_map(self, name: str, kind: type[np.generic]) -> NDArray[np.generic]:
        given: NDArray[np.generic] = np.asarray(getattr(self, name))
        shape = np.shape(self.elevation)
        if given.shape != shape:
            raise ValueError(f"the map {name!r} is {given.shape}, and 'elevation' is {shape}")
        if given.ndim != 2 or min(given.shape) < 2:
            raise ValueError(f"the map {name!r} is {given.shape}: a map has 2 rows and 2 columns or more")
        if not np.can_cast(given.dtype, kind, "safe"):
            raise TypeError(f"the map {name!r} is of {given.dtype}, not of {kind.__name__}")
        if not np.isfinite(given).all():
            row, column = np.argwhere(~np.isfinite(given))[0]
            raise ValueError(
                f"the map {name!r} has {given[row, column]} in row {row}, column {column}: "
                "every value must be a finite number"
            )
        return locked(given.astype(kind))

    def _check_water(self) -> None:
        """Refuses an outline that is another water than the cells, as when east and south are swapped."""
        inside = self.cells_in(self.water_outline)
        apart = inside & ~grown(self.water) | self.water & ~grown(inside)
        if apart.any():
            row, column = np.argwhere(apart)[0]
            raise ValueError(
                f"the map 'water' and the outline of the water are more than a cell apart in {apart.sum()} "
                f"cells, the first in row {row}, column {column}. A map is [row, column], and a shape has "
                "metres to the east first"
            )

    def __repr__(self) -> str:
        return f"<Ground of {self.width:g} by {self.height:g} m, in cells of {self.cell:g} m>"

    # ---- How large it is

    @property
    def rows(self) -> int:
        return self.elevation.shape[0]

    @property
    def columns(self) -> int:
        return self.elevation.shape[1]

    @property
    def width(self) -> float:
        """Metres from west to east."""
        return self.columns * self.cell

    @property
    def height(self) -> float:
        """Metres from north to south. How high the ground is, is its elevation."""
        return self.rows * self.cell

    @cached_property
    def outline(self) -> Polygon:
        """The edge of the map."""
        return shapely.box(0, 0, self.width, self.height)

    # ---- Maps that follow from those the site gave. Each is worked out when it is first asked for

    @cached_property
    def slope(self) -> Numbers:
        """Metres up for each metre along. Open water counts as level, and not as a hole."""
        return slope_of(self.elevation, self.water_level, self.cell, self.going)

    @cached_property
    def distance_to_water(self) -> Numbers:
        """Metres to the nearest cell of open water, middle to middle. Infinite if there is none."""
        return distance_to(self.water, self.cell)

    @cached_property
    def regions(self) -> Counts:
        """The connected pieces of ground, numbered from 1, the largest first. Open water is 0.

        Cells that touch only at a corner are not connected. A number holds for this ground only, and may mean
        another piece after a move. So keep a place, and not its number.
        """
        return pieces_of(~self.water)

    @cached_property
    def cost(self) -> Numbers:
        """What it costs to go a metre here, in metres of level going. A crossing's `wait` is not in it."""
        cost = self.cost_without_crossings()
        for crossing in self.features_of(Crossing):
            cost[self._cells_over(crossing)] = self.going.crossing
        return locked(cost)

    def cost_without_crossings(self) -> Numbers:
        """The same map, as it would be if there were no crossing. It is worked out each time."""
        going = self.going
        cost = 1 + np.minimum((self.slope * going.steepness) ** 2, going.steepest) + going.wet * self.wet
        cost[self.water] = going.water
        cost *= self.roughness
        width = going.rim_width
        if width:
            for rim in (cost[:width], cost[-width:], cost[:, :width], cost[:, -width:]):
                rim += going.rim
        return cost

    def _cells_over(self, crossing: Crossing) -> Cells:
        """The cells under its line. It is looked at in 60 places or more, as the old generator did: finer
        than `cells_along`, so that the corners it clips are found too.
        """
        count = max(60, round(crossing.line.length / (self.cell * 0.2)))
        points = shapely.line_interpolate_point(crossing.line, np.linspace(0, 1, count), normalized=True)
        return self.cells_at(shapely.get_coordinates(points))

    @cached_property
    def hauls(self) -> tuple[Numbers, ...]:
        """For each layer of rock, what it costs to cart from its nearest outcrop, in metres of level going.

        Nothing is dug on wet ground, where silt lies over the rock. Infinite if the layer comes out nowhere.

        Ground that moves is new ground, but a move may leave the cost and the rock as they were, as when only
        a feature changes: then the hauls of the ground before are given again.
        """
        dry = ~self.wet & ~self.water
        outcrops = tuple((self.rock == number) & dry for number in range(len(self.layers)))
        if _HAULS and _HAULS[0][0] == self.cell and same_maps(_HAULS[0][1], (self.cost, *outcrops)):
            return _HAULS[0][2]
        found = tuple(self._haul_from(one) for one in outcrops)
        _HAULS[:] = [(self.cell, (self.cost, *outcrops), found)]
        return found

    def _haul_from(self, outcrops: Marks) -> Numbers:
        rows, columns = np.nonzero(outcrops)
        return ways_from(self.cost, (rows, columns), self.cell).distance

    # ---- Questions. A place off the map is taken to be in the nearest cell at the edge

    def cell_at(self, place: Place) -> Cell:
        """The cell a place is in, to read a map with: `ground.wet[ground.cell_at(place)]`."""
        row = int(place[1] // self.cell)
        column = int(place[0] // self.cell)
        return min(max(row, 0), self.rows - 1), min(max(column, 0), self.columns - 1)

    def cells_at(self, places: ArrayLike) -> Cells:
        """The same for many places at once: a list of them, or an array with a line for each."""
        return cells_at(places, self.elevation.shape, self.cell)

    def cells_along(self, line: LineString) -> Cells:
        """The cells under a line, in its order. It is looked at so often that a cell may come twice."""
        step = self.cell * 0.6
        steps = np.arange(0, line.length + step, step)
        return self.cells_at(shapely.get_coordinates(shapely.line_interpolate_point(line, steps)))

    def cells_in(self, shape: BaseGeometry) -> Marks:
        """The cells whose middle is inside a shape, as a map. A shape narrower than a cell may have none."""
        marks = np.zeros(self.elevation.shape, bool)
        if shape.is_empty:
            return marks
        # Only the part of the map round the shape is looked at.
        west, north, east, south = shape.bounds
        first = self.cell_at((west, north))
        last = self.cell_at((east, south))
        part = slice(first[0], last[0] + 1), slice(first[1], last[1] + 1)
        easts, souths = self._centres
        marks[part] = shapely.contains_xy(shape, easts[part], souths[part])
        return marks

    def places_of(self, cells: Cells) -> Numbers:
        """The middle of each cell, as an array with a line for each place."""
        rows, columns = cells
        return (np.column_stack([columns, rows]) + 0.5) * self.cell

    def elevation_at(self, place: Place) -> float:
        return float(self.elevation[self.cell_at(place)])

    def slope_at(self, place: Place) -> float:
        return float(self.slope[self.cell_at(place)])

    def is_wet(self, place: Place) -> bool:
        return bool(self.wet[self.cell_at(place)])

    def is_same_region(self, place: Place, other: Place) -> bool:
        """Whether dry feet can go from one to the other. A place in open water is in no region."""
        region = self.regions[self.cell_at(place)]
        return bool(region != 0 and region == self.regions[self.cell_at(other)])

    def meets_water(self, shape: BaseGeometry) -> bool:
        """Whether a line or an outline touches open water or lies over it."""
        return self.water_outline.intersects(shape)

    def supplies(self, of: str, place: Place) -> list[Supply]:
        """The layers that give something, such as "clay": how good it is, and how far to cart it here."""
        cell = self.cell_at(place)
        return [
            Supply(layer.gives[of], float(haul[cell]))
            for layer, haul in zip(self.layers, self.hauls, strict=True)
            if layer.gives.get(of)
        ]

    # ---- Features

    def features_of[Kind: Feature](self, kind: type[Kind]) -> tuple[Kind, ...]:
        """All features of a class, and of the classes that build on it. There may be none."""
        return tuple(feature for feature in self.features if isinstance(feature, kind))

    @property
    def provides(self) -> tuple[Capability, ...]:
        """The capabilities that come with the features, each once."""
        return tuple(dict.fromkeys(one for feature in self.features for one in feature.provides))

    def metres_below(self, place: Place, others: ArrayLike) -> Numbers:
        """How far down the flow each of many places is from one place. Above it, the number is negative.

        Each of the others is measured along the flow that is nearest to it, from the point of that flow which
        is nearest to the one place. All are taken to be in the middle of their cell.
        """
        nearest, along = self._along_flows
        if not len(along):
            raise LookupError("nothing is above or below here: this ground has no flow")
        row, column = self.cell_at(place)
        rows, columns = self.cells_at(others)
        flow = nearest[rows, columns]
        return along[flow, rows, columns] - along[flow, row, column]

    @cached_property
    def _along_flows(self) -> tuple[Counts, Numbers]:
        lines = tuple(flow.line for flow in self.features_of(Flow))
        return along_lines(lines, self.rows, self.columns, self.cell)

    def shoreline(self, shore: Shore, margin: float = 0) -> LineString:
        """The line between the sea and the ground, this many metres or more from the edge of the map.

        If it is in pieces, as with an island, this is the longest. It is empty if there is none.
        """
        seas = list(self.water_outline.geoms)
        if not seas:
            return LineString()
        sea = min(seas, key=Point(shore.sea).distance)
        # A metre further in, or the edge of the map would be taken for a shore.
        return shoreline_of(sea, self.outline.buffer(-1 - margin, join_style="mitre"))

    def inland(self, place: Place) -> tuple[float, float]:
        """The way away from open water at a place near it, as a step of 1 metre. (0, 0) far from any."""
        southward, eastward = self._away_from_water
        cell = self.cell_at(place)
        east, south = float(eastward[cell]), float(southward[cell])
        length = float(np.hypot(east, south))
        return (east / length, south / length) if length > 1e-9 else (0.0, 0.0)

    @cached_property
    def _away_from_water(self) -> tuple[Numbers, Numbers]:
        # Water is -1 and ground 1, smoothed over some 4 cells: it rises towards the ground.
        sides = smoothed(np.where(self.water, -1.0, 1.0), INLAND_SMOOTHING)
        southward, eastward = np.gradient(sides)
        return locked(np.asarray(southward, float)), locked(np.asarray(eastward, float))

    @cached_property
    def _centres(self) -> tuple[Numbers, Numbers]:
        return cell_centres(self.rows, self.columns, self.cell)

    # ---- How it can move

    def sink(self, area: BaseGeometry, depth: float) -> "GroundChange":
        """The ground in an area goes under open water for good, this many metres deep or more."""
        area = self._checked_on_map(area)
        if not (np.isfinite(depth) and depth > 0):
            raise ValueError(f"ground cannot sink to a depth of {depth} metres")
        inside = self.cells_in(area)
        bed = np.minimum(self.elevation, self.water_level - depth)
        after = replace(
            self,
            elevation=np.where(inside, bed, self.elevation),
            water=self.water | inside,
            water_outline=polygons_of(shapely.union(self.water_outline, area, grid_size=GRID)),
            # What was water before keeps its mark, whatever that says.
            wet=self.wet & ~(inside & ~self.water),
            from_site=False,
        )
        return self._change_to(after, area)

    def settle(self, bed: Numbers) -> "GroundChange":
        """The bed under open water lies at these heights, as when silt settles or is scoured away.

        The map is read only under the water, which stays where it is: a bed that would come up out of it lies
        level with it. To make ground of that, `raise_` it after. All the water counts as the area that moved,
        and nothing is lost or gained.
        """
        bed = np.asarray(bed, float)
        if bed.shape != self.elevation.shape or not np.isfinite(bed).all():
            raise ValueError(f"a bed is a map of {self.elevation.shape} finite heights, not {bed.shape}")
        after = replace(
            self,
            elevation=np.where(self.water, np.minimum(bed, self.water_level), self.elevation),
            from_site=False,
        )
        return self._change_to(after, polygons_of(shapely.intersection(self.water_outline, self.outline)))

    def raise_(self, area: BaseGeometry, to: float, *, wet: bool, dry: int | None = None) -> "GroundChange":
        """The ground in an area lies at an elevation or higher, and what water was there is gone.

        `wet` says whether it floods from now on, as marsh does. To drain marsh, raise it with `wet=False`.
        `dry` is the year by which wet ground will be drained, if that is known: the ground does not change by
        itself, so whoever drains it says so, and the records of the new ground keep the year.
        Where something was laid on it, no rock is within reach and no wood stands.
        """
        if dry is not None and not wet:
            raise ValueError(f"ground that is dry now will not be dry by {dry}: give `dry` with `wet=True`")
        area = self._checked_on_map(area)
        if not (np.isfinite(to) and to > self.water_level):
            raise ValueError(
                f"ground at {to} metres would be under the water, which stands at {self.water_level}"
            )
        outline = polygons_of(shapely.difference(self.water_outline, area, grid_size=GRID))
        inside = self.cells_in(area)
        # The site's cells of water may lie just outside its outline. Where the outline goes, so do they.
        beside = self.water & self.cells_in(area.buffer(self.cell)) & ~self.cells_in(outline)
        changed = inside | beside
        laid_on = changed & (self.elevation < to)
        after = replace(
            self,
            elevation=np.where(changed, np.maximum(self.elevation, to), self.elevation),
            water=self.water & ~changed,
            water_outline=outline,
            wet=np.where(changed, wet, self.wet),
            rock=np.where(laid_on, NO_ROCK, self.rock),
            wood=np.where(laid_on, np.minimum(self.wood, 0), self.wood),
            from_site=False,
        )
        return self._change_to(after, area, dry)

    def _change_to(self, after: "Ground", area: MultiPolygon, dry: int | None = None) -> "GroundChange":
        """The change, once each feature has said what becomes of it."""
        change = GroundChange(self, after, area, dry)
        moved = [feature.after_move(change) for feature in self.features]
        if all(now is feature for now, feature in zip(moved, self.features, strict=True)):
            return change
        kept = tuple(feature for feature in moved if feature is not None)
        return replace(change, after=replace(after, features=kept, from_site=False))

    def _checked_on_map(self, area: BaseGeometry) -> MultiPolygon:
        checked = checked_area(area, "the area that moves")
        if checked.is_empty:
            raise ValueError("the area that moves is empty")
        if not self.outline.covers(checked):
            bounds = ", ".join(f"{bound:g}" for bound in checked.bounds)
            raise ValueError(
                f"the area that moves reaches off the map: it runs from {bounds} (west, north, east, south), "
                f"and the map is {self.width:g} by {self.height:g} metres. Cut it with `ground.outline` first"
            )
        return checked


_HAULS: list[tuple[float, tuple[NDArray[Any], ...], tuple[Numbers, ...]]] = []
"""The cell, the cost and the outcrops of each layer, and the hauls, of the ground whose hauls were last
worked out."""

MAPS: Mapping[str, type[np.generic]] = MappingProxyType(
    {
        "elevation": np.float64,
        "water": np.bool_,
        "wet": np.bool_,
        "rock": np.int64,
        "roughness": np.float64,
        "wood": np.float64,
    }
)
"""The maps a site gives, and what is in them."""


@lru_cache(maxsize=4)
def along_lines(
    lines: tuple[LineString, ...], rows: int, columns: int, cell: float
) -> tuple[Counts, Numbers]:
    """A map of the number of the line that is nearest, and for each line a map of how far along it one is.

    It takes up to half a second. The answer is kept outside the ground, for a move does not change it.
    """
    along = np.zeros((len(lines), rows, columns))
    for number, line in enumerate(lines):
        along[number] = along_line(line, rows, columns, cell)[0]
    if len(lines) < 2:
        return locked(np.zeros((rows, columns), np.int64)), locked(along)
    nearest = np.argmin([along_line(line, rows, columns, cell)[1] for line in lines], axis=0)
    return locked(nearest), locked(along)


@lru_cache(maxsize=32)
def along_line(line: LineString, rows: int, columns: int, cell: float) -> tuple[Numbers, Numbers]:
    """How far along one line, and how far from it, the middle of each cell is. Kept for each line, for when
    one flow of several changes, as a channel that dries, the others stay as they were."""
    easts, souths = cell_centres(rows, columns, cell)
    places = np.asarray(shapely.points(easts, souths))
    return locked(shapely.line_locate_point(line, places)), locked(shapely.distance(line, places))


@dataclass(frozen=True, eq=False)
class GroundChange:
    """What `sink` and `raise_` report. Nothing has moved until an act takes it, with `tx.move_ground`.

    Another change after this one starts from `after`.
    """

    before: Ground
    after: Ground
    """With its features as the move left them. A crossing may have grown wider, or be gone."""
    area: MultiPolygon
    """All that was asked for, whatever was there."""
    dry: int | None = None
    """The year by which what was gained will be dry enough to use, if it is marsh now and that is known."""

    @cached_property
    def lost(self) -> MultiPolygon:
        """The part that was ground and is open water now. What stood here has nothing to stand on."""
        return self._from(self.before, self.after)

    @cached_property
    def gained(self) -> MultiPolygon:
        """The part that was open water and is ground now."""
        return self._from(self.after, self.before)

    def _from(self, dry: Ground, under: Ground) -> MultiPolygon:
        """The part of the area that is water in the second ground and not in the first."""
        # Where the area meets the water along a line, the line is dropped: the overlay takes no mixture.
        water = polygons_of(shapely.intersection(self.area, under.water_outline, grid_size=GRID))
        return polygons_of(shapely.difference(water, dry.water_outline, grid_size=GRID))
