"""The country round a town, for the saved file: people clear the wood, and lay out fields to eat from.

    rows = Countryside().rows(world, first_ground)

Nobody in the world weighs this. It is worked out when a town is saved, from the wood that was there, the
places that were built on, and how many homes there were in each year. The larger the town, the further its
fields reach. What is planted there is for the culture to say (`Farmland`), and is not in these rows.

The same town always gives the same country.
"""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np
import shapely
from numpy.typing import NDArray
from shapely import LineString, MultiPoint, Polygon
from shapely.geometry.base import BaseGeometry
from shapely.ops import nearest_points

from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers
from townkit.ground.shapes import polygons_of
from townkit.kernel.chance import Chance
from townkit.kernel.export import Row
from townkit.kernel.params import Parameters, guess, param, spot_of
from townkit.kernel.records import Record, coordinates
from townkit.kernel.refusals import refuse
from townkit.kernel.world import World

from .kinds import Compound, Hall, Heart, LostGround, Market, Plot, Road, Wall

BUILT_ON = (Plot, Compound, Hall, Market)
"""What takes ground from a field."""
CLEARED = (*BUILT_ON, Road, Wall)
"""What no tree stands on, or close beside."""

DETAIL = 0.08
"""How far the outline of a field may be off, in metres."""
SLIVER = 1.0
"""Square metres of a field that are not worth a change."""


@dataclass(frozen=True, eq=False)
class Reach:
    """How far from the heart the fields go, in each turn. It never gets less: fields are not given up."""

    years: NDArray[np.int64]
    metres: Numbers

    def first_year(self, distance: Numbers) -> NDArray[np.int64]:
        """When the fields came so far. The year after the last one if they never did."""
        return np.append(self.years, self.years[-1] + 1)[np.searchsorted(self.metres, distance)]


@dataclass(frozen=True, eq=False)
class Strip:
    """Ground that is taken out of a field for some years, such as a lane."""

    start: int
    end: int | None
    ground: BaseGeometry


class Farmland(Parameters):
    """What a people grow round their town, as a reader is told it. Nobody in the town weighs it.

    Farmland(planted="strips", dry="Ploughed strips", wet="Water meadow")
    Farmland(planted="trees", dry="Olive grove", wet="Irrigated garden")
    """

    planted: Literal["strips", "trees"]
    """How the viewer draws a field: as plain ground, or with trees in rows."""
    dry: str
    """What a field on dry ground is called."""
    wet: str
    """What a field on ground that floods is called."""

    def __post_init__(self) -> None:
        super().__post_init__()
        for name, title in (("dry", self.dry), ("wet", self.wet)):
            if not title.strip():
                text = f"Farmland: `{name}` says what such a field is called, and is empty"
                refuse(ValueError(text), spot_of(self))

    def row(self) -> Row:
        """For the meta of the saved file, beside the climate."""
        return {"fields": self.planted, "dry_title": self.dry, "wet_title": self.wet}


class Countryside(Parameters):
    """How the land round a town is used. The numbers are those of the old generator, which has no source for
    them."""

    # ---- How far

    first_fields: float = param(guess(150.0), "m", "how far fields reach, before `more_fields`", least=0)
    more_fields: float = param(
        guess(21.0), "m", "how much further they reach, times the root of the number of homes", least=0
    )

    # ---- Trees

    trees_apart: float = param(guess(13.0), "m", "from one tree to the next, about", least=1)
    from_water: float = param(guess(6.0), "m", "no tree is nearer to open water", least=0)
    from_built: float = param(guess(9.0), "m", "no tree is nearer to a plot or a road", least=0)
    thin: float = param(guess(0.15), "share", "how thick the wood must be for a tree, on average", least=0)
    luck: float = param(guess(0.3), "share", "how much more or less will do for a single tree", least=0)
    steep: float = param(guess(0.19), "share", "from this slope on, trees are left for longer", least=0)
    left_longer: float = param(
        guess(1.7), "share", "a tree on a steep slope is cut as if it were so much further off", least=1
    )

    # ---- Fields

    fields_apart: float = param(guess(118.0), "m", "from the middle of a field to the next, about", least=20)
    hedge: float = param(guess(5.0), "m", "from the edge of a field to the middle of its hedge", least=0)
    bank: float = param(guess(16.0), "m", "how far a field keeps from open water", least=0)
    old_road: float = param(
        guess(6.0), "m", "how far a field keeps from the middle of a road that was there before it", least=0
    )
    new_road: float = param(
        guess(3.8), "m", "how far it gives way to the middle of a road that came later", least=0
    )
    smallest: float = param(guess(1500.0), "m2", "a smaller field is not laid out", least=1)
    smallest_piece: float = param(guess(600.0), "m2", "a smaller piece of a field is given up", least=1)
    too_steep: float = param(guess(0.17), "share", "no field on a steeper slope", least=0)
    built_over: float = param(
        guess(0.22), "share", "of a field that is built over, when the rest is given up too", least=0, most=1
    )

    def rows(self, world: World, first: Ground) -> list[Row]:
        """`first` is the ground as it was before anything moved."""
        reach = self.reach(world)
        return [self.tree_row(world, first, reach), *self.field_rows(world, first, reach)]

    def reach(self, world: World) -> Reach:
        clock = world.clock
        years = np.append(np.arange(clock.first, clock.now, clock.step), clock.now)
        plots = world.ask.ever(Plot)
        starts = np.sort([plot.start for plot in plots])
        ends = np.sort([plot.end for plot in plots if plot.end is not None])
        homes = np.searchsorted(starts, years, "right") - np.searchsorted(ends, years, "right")
        most = np.maximum.accumulate(homes)
        return Reach(years, np.where(most > 0, self.first_fields + self.more_fields * np.sqrt(most), 0.0))

    # ---- Trees

    def tree_row(self, world: World, first: Ground, reach: Reach) -> Row:
        """Three numbers for each tree: where it stands, and the year in which it is cut."""
        # A stream that begins anew, and not one of the world, so that a town can be saved twice.
        rng = Chance(world.seed).rng("the countryside", "trees")
        places = scattered(rng, first, self.trees_apart, start=0.5, luck=0.46)
        luck = rng.uniform(-self.luck, self.luck, len(places))
        longer = rng.uniform(0.93, 1.07, len(places))

        points = shapely.points(places)
        cells = first.cells_at(places)
        in_water = first.water[cells] | shapely.dwithin(points, first.water_outline, self.from_water)
        grew = ~in_water & (first.wood[cells] + luck >= self.thin)

        longer *= np.where(first.slope[cells] > self.steep, self.left_longer, 1)
        cut = reach.first_year(longer * distance_to_heart(world, places))
        things = [(thing.geom, thing.start) for kind in CLEARED for thing in world.ask.ever(kind)]
        things += [(lost.geom, lost.end or lost.start) for lost in world.ask.ever(LostGround)]
        index = shapely.STRtree([geom for geom, _ in things])
        near, thing = index.query(points, "dwithin", distance=self.from_built)
        np.minimum.at(cut, near, np.array([year for _, year in things], np.int64)[thing])

        seen = grew & (cut > world.clock.first)
        rounded = np.column_stack([np.round(places[seen]).astype(int), cut[seen]])
        return {"kind": "trees", "g": rounded.ravel().tolist()}

    # ---- Fields

    def field_rows(self, world: World, first: Ground, reach: Reach) -> Iterator[Row]:
        roads = world.ask.ever(Road)
        beginning = world.clock.first
        before = [road.geom for road in roads if road.start == beginning]
        strips = [
            Strip(road.start, road.end, road.geom.buffer(self.new_road))
            for road in roads
            if road.start > beginning
        ]
        built: list[Record[Polygon]] = [thing for kind in BUILT_ON for thing in world.ask.ever(kind)]
        index = shapely.STRtree([thing.geom for thing in built])
        southward, eastward = np.gradient(first.elevation, first.cell)
        uphill = np.arctan2(southward, eastward)
        """The way up the slope, as an angle from the east towards the south."""
        for field in self.possible_fields(world, first, before):
            middle = field.representative_point()
            cell = first.cell_at((middle.x, middle.y))
            distance = distance_to_heart(world, np.array([[middle.x, middle.y]]))
            start = int(reach.first_year(0.95 * distance)[0])
            if first.slope[cell] > self.too_steep or start > world.year:
                continue
            end = self.given_up(field, [built[number] for number in index.query(field, "intersects")])
            if end is not None and end <= start:
                continue
            angle = round(float(uphill[cell]), 2)
            for since, until, piece in self.pieces(field, start, end, strips):
                row: Row = {"kind": "field", "start": since, "wet": bool(first.wet[cell]), "a": angle}
                yield {**row, **({} if until is None else {"end": until}), "g": coordinates(piece, DETAIL)}

    def possible_fields(self, world: World, first: Ground, roads: Sequence[LineString]) -> Iterator[Polygon]:
        """The whole map, divided into fields between the water and the roads that were there before them."""
        rng = Chance(world.seed).rng("the countryside", "fields")
        # Some of the middles lie off the map, so that fields at its edge are no larger than others.
        middles = scattered(rng, first, self.fields_apart, start=-0.5, luck=0.32)
        kept = shapely.union_all(
            [first.water_outline.buffer(self.bank), *(road.buffer(self.old_road) for road in roads)]
        )
        for part in shapely.get_parts(shapely.voronoi_polygons(MultiPoint(middles))).tolist():
            inside = part.intersection(first.outline).buffer(-self.hedge).difference(kept)
            yield from (piece for piece in polygons_of(inside).geoms if piece.area >= self.smallest)

    def given_up(self, field: Polygon, built: Sequence[Record[Polygon]]) -> int | None:
        """The year in which too much of it is built over, if it comes to that."""
        taken: BaseGeometry = Polygon()
        for thing in sorted(built, key=lambda one: (one.start, one.id)):
            taken = taken.union(thing.geom.intersection(field))
            if taken.area > self.built_over * field.area:
                return thing.start
        return None

    def pieces(
        self, field: Polygon, start: int, end: int | None, strips: Sequence[Strip]
    ) -> Iterator[tuple[int, int | None, Polygon]]:
        """A field as later roads leave it: each piece, with its years. It is laid out round those that are
        there, gives way to a new one, and takes the ground back when one is given up."""
        strips = [
            one
            for one in strips
            if (one.end is None or one.end > start)
            and (end is None or one.start < end)
            and one.ground.intersection(field).area >= SLIVER
        ]
        changes = {year for one in strips for year in (one.start, one.end) if year is not None}
        years = [start, *sorted(year for year in changes if year > start and (end is None or year < end))]
        ploughed: dict[bytes, tuple[int, Polygon]] = {}
        """What is under the plough now, by its outline, and since when."""
        for year in years:
            there = [
                one.ground for one in strips if one.start <= year and (one.end is None or one.end > year)
            ]
            now = {piece.wkb: piece for piece in self.left_of(field, there)}
            for outline, (since, piece) in ploughed.items():
                if outline not in now:
                    yield since, year, piece
            ploughed = {outline: ploughed.get(outline, (year, piece)) for outline, piece in now.items()}
        for since, piece in ploughed.values():
            yield since, end, piece

    def left_of(self, field: Polygon, strips: Sequence[BaseGeometry]) -> list[Polygon]:
        """The pieces that are worth ploughing."""
        rest = polygons_of(field.difference(shapely.union_all(strips)))
        # Only outlines are saved, so a road that ends inside a field needs a slit to its edge.
        slits = [
            LineString(nearest_points(Polygon(hole), piece.exterior)).buffer(0.3)
            for piece in rest.geoms
            for hole in piece.interiors
        ]
        if slits:
            rest = polygons_of(rest.difference(shapely.union_all(slits)))
        return [piece for piece in rest.geoms if piece.area >= self.smallest_piece]


def scattered(
    rng: np.random.Generator, ground: Ground, apart: float, *, start: float, luck: float
) -> Numbers:
    """Places all over the map, one to a row, about so far apart. `start` says how far from the edge the first
    ones lie, and `luck` how far each may be off its line. Both are shares of `apart`."""
    easts, souths = np.meshgrid(
        *(np.arange(start * apart, side - start * apart, apart) for side in (ground.width, ground.height))
    )
    places = np.column_stack([easts.ravel(), souths.ravel()])
    return places + rng.uniform(-luck * apart, luck * apart, places.shape)


def distance_to_heart(world: World, places: Numbers) -> Numbers:
    """In metres, from where the heart is now."""
    heart = world.ask.ever(Heart)[-1].geom
    return np.hypot(places[:, 0] - heart.x, places[:, 1] - heart.y)
