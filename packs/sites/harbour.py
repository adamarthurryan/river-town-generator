"""A coast with a bay, and headlands that shelter it, and hills inland. A town starts at the best landing.

    harbour.green_coast().make(seed=3, size=MapSize(width=1500, height=1100, cell=5))
    harbour.dry_coast()                              # the same coast, in a dry land

The parts of the land come first, as in `packs/sites/river.py`: the line of the coast and its headlands, the
bed of the sea, the hills, and the landing. Then what the sea does, as two processes: silt that settles in
the quiet water of the bay, and storms that take a strip of shore for good. The site at the end puts them
together.

Heights are in metres above the bed of the sea at the shore: the sea stands at 1 m. A map is [row, column],
and a place is (east, south).

The shape of the land, the landing and the processes are those of the old generator (`rivertown/land.py`,
`Harbour`, and `scenarios/sites/harbour.toml`). Every number is a guess there, made to look right on a map of
some 1500 by 1100 m, and is marked so here. What is known of real harbours is in
`ideas/research/harbour-research.md`.
"""

from typing import ClassVar, NamedTuple

import numpy as np
import shapely
from shapely import LineString, MultiPolygon, Polygon
from shapely.ops import substring

from packs.sites.river import Cover, Rock
from townkit.author import (
    LANDING,
    PER_HUNDRED,
    SHORE,
    WATERWAY,
    Capability,
    Clock,
    Field,
    Going,
    Ground,
    GroundChange,
    Harm,
    Landing,
    MapSize,
    Marks,
    Numbers,
    Parameters,
    Place,
    Places,
    Process,
    Shore,
    Sight,
    Site,
    Struck,
    Telling,
    Unit,
    WayIn,
    WeighsLandings,
    cell_centres,
    distance_to,
    guess,
    happens,
    lines_at,
    noise,
    param,
    pieces_of,
    read_between,
    slope_of,
    smoothed,
    ways_from,
)

WATER_LEVEL = 1.0
"""Metres. The sea stands this high above its bed at the shore, as in the old generator."""


# ---- The line of the coast


class Drawn(NamedTuple):
    """The coast as it is first drawn: before the bed of the sea is shaped and the water is found."""

    land: Marks
    """One piece of land, and one sea that reaches the edge of the map."""
    capes: Numbers
    """How much each cell is part of a headland, from 0 to about 1."""
    seaward: int
    """Which edge the open sea is at: 0 south, 1 north, 2 east, 3 west."""


class Coastline(Parameters):
    """A shore across the map, with a bay, a headland on one side of it and a smaller one on the other.

    It runs along the map, some way in from the edge where the open sea is. Sizes are for a map of
    `reference_area`; a smaller map has a smaller bay and smaller headlands.
    """

    reference_area: float = param(guess(1.65e6), "m2", "the size of map the sizes below are for", least=1)
    from_edge: tuple[float, float] = param(
        guess((0.3, 0.37)),
        "share",
        "of the breadth of the map, from the edge of the sea to the shore",
        least=0,
    )
    swell_counts: tuple[float, float] = param(
        guess((0.6, 1.7)), "count", "how many long and short waves the shore makes along the map", least=0
    )
    least_swell: tuple[float, float] = param(
        guess((15.0, 8.0)), "m", "how far each sort of wave swings in and out, at least", least=0
    )
    most_swell: tuple[float, float] = param(guess((45.0, 24.0)), "m", "and at most", least=0)
    bay_along: tuple[float, float] = param(
        guess((0.36, 0.64)), "share", "of the length of the map, between which the bay lies", least=0, most=1
    )
    bay_width: tuple[float, float] = param(
        guess((0.11, 0.19)), "share", "of the length of the map: how wide the bay is (a Gaussian)", least=0
    )
    bay_depth: tuple[float, float] = param(guess((70.0, 150.0)), "m", "how far the bay reaches in", least=0)
    cape_reach: tuple[float, float] = param(
        guess((120.0, 230.0)), "m", "how far the larger headland reaches out to sea", least=0
    )
    cape_width: tuple[float, float] = param(guess((55.0, 95.0)), "m", "how broad it is", least=1)
    other_reach: tuple[float, float] = param(
        guess((0.0, 130.0)), "m", "how far the smaller headland, on the other side, reaches out", least=0
    )
    other_width: tuple[float, float] = param(guess((45.0, 90.0)), "m", "how broad that is", least=1)
    cape_off_bay: tuple[float, float] = param(
        guess((0.6, 1.2)), "share", "of its own breadth, how far beyond the bay a headland stands", least=0
    )
    cape_lean: tuple[float, float] = param(
        guess((0.1, 0.9)), "share", "how much a headland bends towards the bay as it reaches out", least=0
    )
    full_cape: float = param(
        guess(110.0), "m", "a headland that reaches out this far stands out fully as one", least=1
    )
    cape_inland: float = param(guess(130.0), "m", "how far inland a headland still counts as one", least=1)
    ragged_widths: tuple[float, ...] = param(
        guess((60.0, 25.0)), "m", "how broad the bends of a ragged shore are; see `noise`", least=1
    )
    ragged_strengths: tuple[float, ...] = param(
        guess((9.0, 4.0)), "m", "how far they reach in and out", least=0
    )

    def draw(self, shape_rng: np.random.Generator, rng: np.random.Generator, size: MapSize) -> Drawn:
        """`shape_rng` draws the shape of the coast, and `rng` how ragged it is."""
        easts, souths = cell_centres(size.rows, size.columns, size.cell)
        width, height = size.width, size.height
        seaward = int(shape_rng.integers(4))
        # Along the shore and in from the sea, and how long and broad the map is that way.
        along, inward, length, breadth = [
            (easts, height - souths, width, height),
            (easts, souths, width, height),
            (souths, width - easts, height, width),
            (souths, easts, height, width),
        ][seaward]
        scale = np.sqrt(width * height / self.reference_area)
        shore = breadth * shape_rng.uniform(*self.from_edge)
        swings = [
            shape_rng.uniform(least, most)
            for least, most in zip(self.least_swell, self.most_swell, strict=True)
        ]
        # Added up apart first, as the old generator did, so that the sums are the same to the last bit.
        shore = shore + sum(
            swing * np.sin(2 * np.pi * (count * along / length + shape_rng.random()))
            for count, swing in zip(self.swell_counts, swings, strict=True)
        )
        bay = length * shape_rng.uniform(*self.bay_along)
        wide = length * shape_rng.uniform(*self.bay_width)
        shore = shore + scale * shape_rng.uniform(*self.bay_depth) * np.exp(-(((along - bay) / wide) ** 2))

        side = shape_rng.choice([-1, 1])
        headlands = (
            (side, scale * shape_rng.uniform(*self.cape_reach), scale * shape_rng.uniform(*self.cape_width)),
            (
                -side,
                scale * shape_rng.uniform(*self.other_reach),
                scale * shape_rng.uniform(*self.other_width),
            ),
        )
        capes = np.zeros(easts.shape)
        for sign, reach, cape_width in headlands:
            root = bay + sign * (wide * 1.1 + cape_width * shape_rng.uniform(*self.cape_off_bay))
            lean = -sign * shape_rng.uniform(*self.cape_lean)
            cape = np.exp(-(((along - root - lean * np.maximum(0, shore - inward)) / cape_width) ** 2))
            stands_out = min(1, reach / self.full_cape)
            capes = capes + cape * stands_out * np.exp(
                -((np.maximum(0, inward - shore) / self.cape_inland) ** 2)
            )
            shore = shore - reach * cape

        ragged = noise(
            rng, easts.shape, size.cell, widths=self.ragged_widths, strengths=self.ragged_strengths
        )
        land = inward - shore + ragged > 0
        land = pieces_of(~land) != 1  # one sea, and no lakes
        land = pieces_of(land) == 1  # and no islands
        return Drawn(land, capes, seaward)


# ---- The bed of the sea, and the height of the land


class SeaBed(Parameters):
    """The bed falls away from the shore, more steeply under a headland, where rock stands out."""

    shelf: float = param(guess(0.034), "share", "metres down for each metre out, on average", least=0)
    uneven_width: float = param(
        guess(120.0), "m", "how broad the patches of steeper and gentler bed are", least=1
    )
    uneven: float = param(guess(0.45), "share", "how much steeper and gentler, as a power", least=0)
    under_capes: float = param(guess(0.5), "share", "how much steeper under a headland, as a power", least=0)
    rises: float = param(
        guess(0.05), "share", "metres up for each metre in from the shore, for finding the water", least=0
    )
    highest: float = param(guess(3.0), "m", "the same goes no higher than this", least=0)
    smoothing: float = param(guess(1.0), "cells", "how much the line of the shore is smoothed", least=0)

    def draw(self, rng: np.random.Generator, size: MapSize, inland: Numbers, capes: Numbers) -> Numbers:
        """How far above or below the shore each cell is, in metres: the shore is where it is 0.

        `inland` is the distance from the drawn coast, in metres, and below 0 out at sea.
        """
        shape = inland.shape
        patches = noise(rng, shape, size.cell, widths=(self.uneven_width,), strengths=(1.0,))
        shelf = self.shelf * np.exp(self.uneven * patches + self.under_capes * np.clip(capes, 0, 1))
        rising = np.where(inland < 0, inland * shelf, np.minimum(inland * self.rises, self.highest))
        return smoothed(rising, self.smoothing)


class Heights(Parameters):
    """The land rises from a beach to hills inland. The headlands stand high, as rock against the sea does."""

    beach: float = param(guess(2.4), "m", "how much the land rises just behind the shore", least=0)
    beach_width: float = param(guess(20.0), "m", "over how far it does, to two thirds", least=1)
    firm_width: float = param(
        guess(110.0), "m", "how broad the patches of higher and lower beach are", least=1
    )
    firm: float = param(guess(0.35), "share", "how much higher and lower they are", least=0)
    firm_range: tuple[float, float] = param(
        guess((0.35, 1.8)), "share", "the least and the most of that, as a factor", least=0
    )
    rise: float = param(guess(24.0), "m", "how much higher the land far inland is", least=0)
    inland: float = param(guess(270.0), "m", "from the shore, where most of that rise is", least=1)
    inland_shape: float = param(guess(1.6), "share", "how level the land behind the shore is", least=0)
    hill_widths: tuple[float, ...] = param(
        guess((190.0, 85.0, 35.0)), "m", "how broad the hills of each size are; see `noise`", least=1
    )
    hill_strengths: tuple[float, ...] = param(
        guess((1.0, 0.45, 0.1)), "share", "how high the hills of each size are, beside one another", least=0
    )
    hill_height: float = param(guess(13.0), "m", "how high a hill of strength 1 stands", least=0)
    deepest: float = param(guess(-1.2), "share", "no hollow is deeper than this strength")
    highest: float = param(guess(3.0), "share", "no hill is higher than this strength")
    cape_height: float = param(guess(15.0), "m", "how much higher a headland stands", least=0)
    cape_rise: float = param(guess(40.0), "m", "over how far from the shore it rises, to two thirds", least=1)
    flood_height: float = param(guess(2.9), "m", "ground lower than this floods, if it is near the shore")
    flood_reach: float = param(guess(200.0), "m", "how far from the shore it can flood", least=0)

    def draw(self, rng: np.random.Generator, size: MapSize, inland: Numbers, capes: Numbers) -> Numbers:
        """How high the land is, from `inland`, the distance from the coast in metres, 0 out at sea."""
        shape = inland.shape
        away = 1 - np.exp(-((inland / self.inland) ** self.inland_shape))
        hills = noise(rng, shape, size.cell, widths=self.hill_widths, strengths=self.hill_strengths)
        patches = noise(rng, shape, size.cell, widths=(self.firm_width,), strengths=(1.0,))
        firm = np.clip(1 + self.firm * patches, *self.firm_range)
        return (
            WATER_LEVEL
            + self.beach * firm * (1 - np.exp(-inland / self.beach_width))
            + self.rise * away
            + np.clip(hills, self.deepest, self.highest) * self.hill_height * away
            + self.cape_height * capes * (1 - np.exp(-inland / self.cape_rise))
        )


# ---- The sea as it is


class Sea(NamedTuple):
    outline: MultiPolygon
    water: Marks


def sea_of(surface: Numbers, size: MapSize, smallest: float) -> Sea:
    """The open water where `surface` is below 0, without pools smaller than `smallest` square metres.

    The map is drawn out by two cells at its edge, so that the shore meets the edge of the map, and closed by
    one of land, so that every line round the water is a loop.
    """
    margin = np.pad(np.pad(surface, 2, "edge"), 1, constant_values=1)
    loops = [Polygon(line) for line in lines_at(margin, 0, size.cell, first=-2.5) if len(line) > 3]
    joined = shapely.union_all([loop.buffer(0) for loop in loops if loop.area > smallest])
    sea = joined.intersection(shapely.box(0, 0, size.width, size.height)).simplify(0.5)
    pieces = [Polygon(piece.exterior) for piece in shapely.get_parts(sea).tolist()]
    outline = MultiPolygon([piece for piece in pieces if piece.area > smallest])
    easts, souths = cell_centres(size.rows, size.columns, size.cell)
    return Sea(outline, shapely.contains_xy(outline, easts, souths))


class Shelter(Parameters):
    """How sheltered the water is: 0 off a straight coast or out at sea, 1 where land shuts it in all round.

    From each point of a coarse grid, it looks along so many rays for land. A ray that runs free to the edge
    of the map, or `far`, is open water that way.
    """

    rays: int = param(guess(32), "count", "how many ways it looks", least=1)
    far: float = param(guess(800.0), "m", "how far it looks", least=1)
    step: float = param(guess(20.0), "m", "how far apart the points along a ray are", least=1)
    coarse: float = param(guess(20.0), "m", "how far apart the points of the grid are", least=1)

    def of(self, water: Marks, cell: float) -> Numbers:
        """A map of it, read between the points of the grid."""
        rows, columns = water.shape
        every = max(1, round(self.coarse / cell))
        part = slice(every // 2, None, every)
        easts, souths = (one[part, part] for one in cell_centres(rows, columns, cell))
        width, height = columns * cell, rows * cell
        open_share = np.zeros(easts.shape)
        for angle in np.arange(self.rays) * 2 * np.pi / self.rays:
            free = np.ones(easts.shape, bool)
            run = np.zeros(easts.shape)
            for metres in np.arange(self.step / 2, self.far, self.step):
                east, south = easts + metres * np.cos(angle), souths + metres * np.sin(angle)
                off = (east < 0) | (south < 0) | (east >= width) | (south >= height)
                row = np.clip(south // cell, 0, rows - 1).astype(int)
                column = np.clip(east // cell, 0, columns - 1).astype(int)
                run[free & off] = self.far
                free &= ~off & water[row, column]
                run[free] = metres
            open_share = open_share + np.minimum(run, self.far) / self.far / self.rays
        grid = np.clip(1 - 2 * open_share, 0, 1)
        at_rows, at_columns = np.mgrid[0:rows, 0:columns] / every - (every // 2) / every
        return read_between(grid, at_rows, at_columns)


# ---- The landing


class Landings(Parameters):
    """Where a ship could best come in: sheltered water, deep water close to the shore, dry and level ground
    behind with room for a town, and an easy way inland. Not far from the middle of the map either.

    Each place along the shore gets a score, in points, and the best is the landing.
    """

    deep: float = param(guess(2.5), "m", "of water that a laden ship needs", least=0)
    from_edge: float = param(guess(170.0), "m", "of the shore within this of the edge of the map is left out")
    every: float = param(guess(10.0), "m", "along the shore from one place looked at to the next", least=1)
    out: float = param(guess(12.0), "m", "out from the shore, where the shelter is read", least=0)
    shelter: float = param(guess(3.0), "points", "for water that is wholly sheltered", least=0)
    to_deep: float = param(guess(60.0), "m", "further to deep water costs a point", least=1)
    level: float = param(guess(0.2), "share", "ground less steep than this is room for a town", least=0)
    room_width: float = param(guess(170.0), "m", "how far round room is counted (a Gaussian)", least=1)
    room_at: float = param(guess(120.0), "m", "inland, where room is counted", least=0)
    room: float = param(guess(3.0), "points", "where all round is room", least=0)
    behind: tuple[float, ...] = param(
        guess((45.0, 80.0, 130.0)), "m", "inland, where the ground behind is looked at", least=0
    )
    steep: float = param(guess(5.0), "points", "off, for each metre up in a metre behind", least=0)
    wet: float = param(guess(0.5), "points", "off, where all the ground behind floods", least=0)
    far_inland: float = param(guess(300.0), "m", "from the coast, where the land inland begins", least=1)
    way_at: float = param(guess(15.0), "m", "inland, where the way inland is measured from", least=0)
    least_way: float = param(guess(60.0), "m", "the way inland is not held against a place under this")
    hard_way: float = param(guess(0.4), "points", "off, for each time the way is harder than level", least=0)
    off_middle: float = param(
        guess(0.002), "points", "off, for each metre from the middle of the map", least=0
    )
    moved: float = param(
        guess(0.01),
        "points",
        "off, for each metre from the landing in use, when a quay is put near it",
        least=0,
    )
    near_edge: float = param(
        guess(25.0), "m", "of the shore within this of the edge of the map is left out, when a quay is put"
    )

    def best(
        self,
        ground: Ground,
        shore: Shore,
        inland: Numbers,
        shelter: Numbers,
        bed: Numbers,
        near: Place | None = None,
        within: float = np.inf,
    ) -> Landing | None:
        """`inland` is how far each cell is from the coast in metres, and `bed` is how far below the sea. With
        `near`, only the shore within so many metres of there, and less the further off (the old
        `landings(near, within)`)."""
        margin = self.from_edge if near is None else self.near_edge
        line = ground.shoreline(shore, margin=margin)
        if line.is_empty:
            return None
        deep = ground.water & (bed > self.deep)
        to_deep = distance_to(deep, ground.cell) if deep.any() else np.full(bed.shape, 1e4)
        room_map = smoothed(
            (~ground.water).astype(float) * (ground.slope < self.level), self.room_width / ground.cell
        )
        far = (inland > self.far_inland) & ~ground.water
        if not far.any():
            far = inland >= inland.max()
        rows, columns = np.nonzero(far)
        way_inland = ways_from(ground.cost, (rows, columns), ground.cell).distance
        found: list[tuple[float, Place, tuple[float, float]]] = []
        middle = np.array([ground.width / 2, ground.height / 2])
        for metres in np.arange(5, line.length, self.every):
            point = line.interpolate(metres)
            place = np.array([point.x, point.y])
            if near is not None and np.hypot(*(place - near)) > within:
                continue
            step = np.array(ground.inland((point.x, point.y)))
            behind = [place + step * metres for metres in self.behind]
            cell = ground.cell_at
            score = (
                self.shelter * shelter[cell(tuple(place - step * self.out))]
                - to_deep[cell(tuple(place))] / self.to_deep
                + self.room * room_map[cell(tuple(place + step * self.room_at))]
                - self.steep * np.mean([ground.slope_at(tuple(one)) for one in behind])
                - self.wet * np.mean([ground.is_wet(tuple(one)) for one in behind])
            )
            at = cell(tuple(place + step * self.way_at))
            score -= self.hard_way * max(
                0, way_inland[at] / max(self.least_way, self.far_inland - inland[at]) - 1
            )
            score -= self.off_middle * np.hypot(*(place - middle))
            if near is not None:
                score -= self.moved * np.hypot(*(place - near))
            found.append((float(score), (point.x, point.y), (float(step[0]), float(step[1]))))
        if not found:
            return None
        _, place, step = max(found, key=lambda one: one[0])
        return Landing(place=place, inland=step)


class QuayPlaces(WeighsLandings):
    """How the coast weighs its shore when a quay is to go near the landing in use, as the old `quay` did:
    by `Landings`, on the ground as it is then, less for each metre away."""

    landings: Landings = Landings()
    shelter: Shelter = Shelter()

    def best_near(self, ground: Ground, place: Place, within: float) -> Landing | None:
        [shore] = ground.features_of(Shore)
        shelter = self.shelter.of(ground.water, ground.cell)
        bed = np.where(ground.water, ground.water_level - ground.elevation, 0.0)
        # From the water as it is now. The first landing had it from the coast as it was drawn.
        inland = np.where(ground.water, 0.0, ground.distance_to_water)
        found = self.landings.best(ground, shore, inland, shelter, bed, near=place, within=within)
        return None if found is None else Landing(place=found.place, inland=found.inland, weighs=self)


# ---- What the sea does


def year_of(clock: Clock) -> float:
    return clock.now / clock.dates_per_year


def in_years(year: float, earliest: float | None, latest: float | None) -> bool:
    return (earliest is None or year >= earliest) and (latest is None or year <= latest)


class Silt:
    """What the silting remembers: whether this bay silts up at all, how much, and the new ground that is
    still marsh."""

    def __init__(self, will: bool, metres: float, years: float) -> None:
        self.will = will
        self.metres = metres
        self.years = years
        self.began: float | None = None
        self.rises = 0
        """How many times the bed has risen since it began."""
        self.marsh: list[tuple[float, MultiPolygon]] = []
        """New ground, and the year it came up. It dries out in time."""


class Silting(Process[Ground]):
    """Sand and mud settle in the quiet water of a bay. Over a century or two the bed rises, most where the
    water is sheltered, and the shore creeps out. What comes up is marsh, which dries out in time.

    It comes to half the bays, once, at a time of chance. The old generator had it as an event of the site,
    with its years given by the scenario. Those are `earliest` and `latest` here. The Zwin silted from the
    late 13th century, and was unusable by about 1500 (ideas/research/harbour-research.md).
    """

    name: str = "silting"
    title: str = "the sea"
    because: str = "Sand and mud settled in the quiet water of the bay"
    gained: str = "Ground the sea has left"
    told: Telling | None = Telling(
        title="The harbour begins to silt up",
        note="The shore creeps outwards, and ships must lie further off.",
        short="Silting",
        every_time=False,
    )

    odds: float = param(guess(0.5), "share", "of the bays that silt up at all", least=0, most=1)
    each_year: float = param(guess(0.05), "a year", "how often it begins, while it may", least=0)
    earliest: float | None = param(None, "year", "it does not begin before this year. None: any year")
    latest: float | None = param(None, "year", "nor after this one. None: any year")
    metres: tuple[float, float] = param(
        guess((3.0, 6.5)), "m", "how much the bed rises in the most sheltered water, least and most", least=0
    )
    years: tuple[float, float] = param(guess((120.0, 220.0)), "years", "how long it goes on", least=1)
    every: float = param(
        guess(20.0), "years", "from one shoreline to the next: the bed rises once in so many", least=1
    )
    open_water: float = param(
        guess(0.2), "share", "of the rise that comes in open water, beside that in sheltered water", least=0
    )
    comes_up: float = param(guess(0.3), "m", "how high above the sea new ground lies", least=0.01)
    dry: float = param(guess(1.0), "m", "how high above the sea it lies once it is dry", least=0.01)
    dries: float = param(guess(60.0), "years", "how long new ground stays marsh", least=0)
    smallest: float = param(guess(2000.0), "m2", "water cut off and smaller than this silts up", least=0)
    shelter: Shelter = Shelter()

    def begin(self, sees: Ground, rng: np.random.Generator) -> Silt:
        return Silt(rng.random() < self.odds, rng.uniform(*self.metres), rng.uniform(*self.years))

    def step(self, state: Silt, sees: Ground, clock: Clock, rng: np.random.Generator) -> list[GroundChange]:
        year = year_of(clock)
        effects: list[GroundChange] = []
        ground = sees
        for born, area in list(state.marsh):
            if year - born < self.dries:
                continue
            state.marsh.remove((born, area))
            # What the sea took back meanwhile stays sea.
            still = shapely.difference(area, ground.water_outline).intersection(ground.outline)
            if still.area > 1:
                change = ground.raise_(still, to=ground.water_level + self.dry, wet=False)
                effects.append(change)
                ground = change.after
        began = happens(rng, clock, self.each_year)
        if state.began is None and state.will and began and in_years(year, self.earliest, self.latest):
            state.began = year
        if state.began is None:
            return effects
        while state.rises * self.every < state.years and year >= state.began + (state.rises + 1) * self.every:
            state.rises += 1
            for change in self.rise(ground, state, year):
                effects.append(change)
                ground = change.after
            if not ground.water.any():
                break
        return effects

    def rise(self, ground: Ground, state: Silt, year: float) -> list[GroundChange]:
        """The bed rises once. What comes up out of the water is new ground, and marsh."""
        shelter = self.shelter.of(ground.water, ground.cell)
        rise = state.metres * self.every / state.years * (self.open_water + (1 - self.open_water) * shelter)
        bed = np.where(ground.water, ground.elevation + rise, ground.elevation)
        size = MapSize(width=ground.width, height=ground.height, cell=ground.cell)
        sea = sea_of(bed - ground.water_level, size, self.smallest)
        settled = ground.settle(bed)
        left = shapely.difference(ground.water_outline, sea.outline).intersection(ground.outline)
        left = MultiPolygon([one for one in shapely.get_parts(left).tolist() if isinstance(one, Polygon)])
        if left.area < 1:
            return [settled]
        dry = round(year + self.dries)
        up = settled.after.raise_(left, to=ground.water_level + self.comes_up, wet=True, dry=dry)
        state.marsh.append((year, up.gained))
        return [settled, up]


class Inroad:
    """What the sea's inroads remember."""

    def __init__(self, will: bool) -> None:
        self.will = will
        self.times = 0


class SeaTakesLand(Process[Ground]):
    """Storm after storm cuts into the shore, until a strip of it goes in one night, as at Dunwich.

    Any stretch of the shore may be the one. It goes faster where the water is open, and slower where the
    ground is high, for there is more of it to carry off. What stands there is nothing to the sea.
    """

    name: str = "sea_takes_land"
    title: str = "the sea"
    because: str = "Storm after storm cut into the shore, until a strip of it went in one night"
    lost: str = "Land the sea took"
    told: Telling | None = Telling(
        title="The sea takes part of the town",
        note="Houses it takes, ground and all: {lost}. The shore there now lies up to {metres} m further in.",
        title_none="The sea takes a strip of shore",
        note_none="No house stood there. The shore there now lies up to {metres} m further in.",
        short="Land lost",
        closing="Part of this town lies under the sea. Can you tell where the shore was cut? "
        "Switch on “What is gone” to see what stood there.",
    )

    odds: float = param(guess(0.2), "share", "of the coasts where it happens at all", least=0, most=1)
    each_year: float = param(guess(0.03), "a year", "how often, while it may", least=0)
    earliest: float | None = param(None, "year", "not before this year. None: any year")
    latest: float | None = param(None, "year", "nor after this one. None: any year")
    most: int = param(guess(1), "count", "how many times on one coast", least=0)
    length: tuple[float, float] = param(
        guess((150.0, 280.0)), "m", "along the shore, least and most", least=1
    )
    width: tuple[float, float] = param(guess((35.0, 65.0)), "m", "how far in it reaches, at most", least=1)
    depth: float = param(guess(1.6), "m", "how deep the water is over it afterwards", least=0.01)
    from_edge: float = param(guess(60.0), "m", "of the shore within this of the edge of the map is left out")
    rim: float = param(guess(12.0), "m", "it stays this far inside the map", least=0)
    every: float = param(guess(20.0), "m", "along the shore from one stretch looked at to the next", least=1)
    out: float = param(
        guess(12.0), "m", "out to sea, where the piece begins and its shelter is read", least=0
    )
    bend: float = param(guess(30.0), "m", "how far along the shore a bend of its new edge is spread", least=1)
    shelter: Shelter = Shelter()

    def begin(self, sees: Ground, rng: np.random.Generator) -> Inroad:
        return Inroad(rng.random() < self.odds)

    def step(self, state: Inroad, sees: Ground, clock: Clock, rng: np.random.Generator) -> list[GroundChange]:
        if not happens(rng, clock, self.each_year) or not state.will or state.times >= self.most:
            return []
        if not in_years(year_of(clock), self.earliest, self.latest):
            return []
        piece = self.weak_shore(sees, rng)
        if piece is None:
            return []
        state.times += 1
        return [sees.sink(piece, depth=self.depth)]

    def weak_shore(self, ground: Ground, rng: np.random.Generator) -> Polygon | None:
        """The piece of coast that goes next: a lens along the shore. None if no stretch is long enough."""
        [shore] = ground.features_of(Shore)
        line = ground.shoreline(shore, margin=self.from_edge)
        half = rng.uniform(*self.length) / 2
        width = rng.uniform(*self.width)
        wave = rng.uniform(0.75, 1.1, 5)
        draw = rng.random()
        rim = shapely.box(self.rim, self.rim, ground.width - self.rim, ground.height - self.rim)
        shelter = self.shelter.of(ground.water, ground.cell)
        found: list[tuple[float, Polygon]] = []
        for middle in np.arange(half, line.length - half, self.every):
            piece_of_shore = substring(line, middle - half, middle + half)
            if not isinstance(piece_of_shore, LineString):
                continue
            stretch = smooth_places(piece_of_shore, self.bend)
            share = np.linspace(0, 1, len(stretch))
            centre = len(stretch) // 2
            out = -sideways(stretch, np.array(ground.inland(tuple(stretch[centre]))))
            reach = width * np.sin(np.pi * share) ** 0.6 * np.interp(share, np.linspace(0, 1, 5), wave)
            inner = smooth_places(LineString(stretch - out * reach[:, None]), self.bend / 1.5)
            outline = Polygon(np.vstack([stretch + out * self.out, inner[::-1]])).buffer(0)
            piece = max(shapely.get_parts(outline).tolist(), key=lambda one: one.area, default=None)
            if not isinstance(piece, Polygon) or not rim.contains(piece):
                continue
            under = ground.cells_in(piece) & ~ground.water
            if under.any():
                exposed = 1 - shelter[ground.cell_at(tuple(stretch[centre] + out[centre] * self.out))]
                high = max(float(ground.elevation[under].mean()), 0.1)
                found.append((exposed / high, piece))
        if not found:
            return None
        wear = np.cumsum([weight for weight, _ in found])
        if wear[-1] <= 0:
            return None
        chosen = min(int(np.searchsorted(wear, draw * wear[-1], "right")), len(found) - 1)
        return found[chosen][1]


def sideways(places: Numbers, towards: Numbers) -> Numbers:
    """At each point of a line, the step of 1 metre at right angles to it, on the side `towards` points to."""
    along = np.gradient(places, axis=0)
    along = along / np.maximum(np.hypot(*along.T), 1e-9)[:, None]
    across = np.column_stack([-along[:, 1], along[:, 0]])
    return across if across[len(across) // 2] @ towards > 0 else -across


def smooth_places(line: LineString, width: float) -> Numbers:
    """Places every 5 m along a line, without its corners. Its ends stay where they are."""
    count = max(3, int(line.length / 5))
    even = shapely.get_coordinates(
        shapely.line_interpolate_point(line, np.linspace(0, 1, count + 1), normalized=True)
    )
    margin = min(count, 14)
    longer = np.vstack([2 * even[0] - even[margin:0:-1], even, 2 * even[-1] - even[-2 : -margin - 2 : -1]])
    curve = np.column_stack([smoothed(numbers, width / 5) for numbers in longer.T])[
        margin : margin + count + 1
    ]
    curve[0], curve[-1] = even[0], even[-1]
    return curve


# ---- The storm


class Exposure(Parameters):
    """How far a high sea would reach: 1 on the lowest ground by the shore, nothing from `high` up, and a
    third as much `reach` metres inland. The old field `exposed`, with its numbers. The height is the
    elevation of the land, which is the old height."""

    reach: float = param(guess(60.0), "m", "inland from the water, where a third of it is left", least=1)
    high: float = param(guess(4.5), "m", "ground as high as this, or higher, is out of reach", least=0)
    rise: float = param(guess(3.0), "m", "below `high`, how far down it is at its full", least=0.01)

    def of(self, ground: Ground) -> Numbers:
        """For each cell of the map. 0 in the water."""
        near = np.exp(-ground.distance_to_water / self.reach)
        low = np.clip((self.high - ground.elevation) / self.rise, 0, 1)
        return np.where(ground.water, 0.0, near * low)


class Exposed(Field):
    name: str = "exposed"
    meaning: str = "how far a high sea would reach: 1 on the lowest ground by the shore, 0 high up or inland"
    low: str = "Out of reach"
    high: str = "By the sea, and low"
    measures: str = "Low ground by the sea"
    unit: ClassVar[Unit] = PER_HUNDRED

    exposure: Exposure = Exposure()

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (SHORE,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        ground = sight.ground
        return self.exposure.of(ground)[ground.cells_at(places.middles)]


class Storm(Process[Ground]):
    """A gale on top of a spring tide drives the sea over the low ground by the shore, and wrecks what stands
    there. The old event `storm` of the site, with its years given by the scenario.

    The old one wrecked a share of the households (6 to 18%), the highest on `exposed` and a draw of their
    own, and none below 0.3 of that sum. A process does not know where the houses are, so here the surge
    reaches a level of the same sum, drawn for each storm, on every cell. In the small harbour town of seed 2
    in 1235, a level of 0.3 reaches 11% of the houses and one of 0.45 some 4%. So the level is drawn between
    the two, and the old floor of 0.3 is its least (task 5.4). It wrecks what it reaches by `others`, whatever
    it is made of.

    It takes people too, as the old `depopulate` after it did: those whose home is on the lowest ground by the
    shore are drowned, or go and never come back, and their houses stand empty. The old one took 1 to 5% of
    the households, the highest on `exposed` and a draw of their own (0.3), and none below 0.45 of that sum.
    In the small harbour town of seeds 1 and 2 in 1380, 25 and 31 of some 420 homes are above that floor. So
    each is taken with a chance drawn from 0.15 to 0.7, which takes 1 to 5% of the town on average (task
    5.4, merged after 5.5). The slump in arrivals after it is not ported: a process may not change the
    times. What becomes of the empty plots is the culture's, as after the plague.
    """

    name: str = "storm"
    title: str = "the storm"
    because: str = "Wrecked by the storm"
    told: Telling | None = Telling(
        title="A storm surge",
        note="Houses it wrecks on the low ground by the shore: {lost}. Households it takes, drowned or never "
        "back: {gone}.",
        note_none="The sea runs over the low ground by the shore, but wrecks no house.",
        short="Storm",
    )

    odds: float = param(guess(0.75), "share", "of the coasts where it comes at all", least=0, most=1)
    each_year: float = param(
        guess(0.00404), "a year", "how often, while it may (the old 0.02 in a turn of 5 years)", least=0
    )
    earliest: float | None = param(None, "year", "it does not come before this year. None: any year")
    latest: float | None = param(None, "year", "nor after this one. None: any year")
    most: int = param(guess(1), "count", "how many times on one coast", least=0)
    exposure: Exposure = Exposure()
    chance: float = param(
        guess(0.25),
        "share",
        "added to the exposure of each spot, by a draw of its own (the old `taste`)",
        least=0,
    )
    level: tuple[float, float] = param(
        guess((0.3, 0.45)),
        "share",
        "the exposure, with that draw, that the surge reaches: least and most",
        least=0,
    )
    least: float = param(guess(0.3), "share", "below this, nothing is reached, whatever the level", least=0)
    others: float = param(guess(0.75), "share", "of what it reaches, how much is wrecked", least=0, most=1)
    scar: float = param(guess(20.0), "years", "how long the ground shows it", least=0)
    takes_chance: float = param(
        guess(0.3),
        "share",
        "added to the exposure of each spot for who is taken, by a draw of its own",
        least=0,
    )
    takes_above: float = param(
        guess(0.45), "share", "the exposure, with that draw, from which it takes people", least=0
    )
    takes: tuple[float, float] = param(
        guess((0.15, 0.7)),
        "share",
        "of those whose home is there, how many it takes: least and most",
        least=0,
        most=1,
    )

    def begin(self, sees: Ground, rng: np.random.Generator) -> list[int]:
        """Whether it comes to this coast at all, and how often it has come."""
        return [int(rng.random() < self.odds), 0]

    def step(self, state: list[int], sees: Ground, clock: Clock, rng: np.random.Generator) -> list[Harm]:
        if not happens(rng, clock, self.each_year):
            return []
        will, count = state
        if not will or count >= self.most or not in_years(year_of(clock), self.earliest, self.latest):
            return []
        state[1] += 1
        score = self.exposure.of(sees) + self.chance * rng.random(sees.elevation.shape)
        level = max(rng.uniform(*self.level), self.least)
        reached = (score >= level) & ~sees.water
        exposure = self.exposure.of(sees) + self.takes_chance * rng.random(sees.elevation.shape)
        takes = np.where((exposure >= self.takes_above) & ~sees.water, rng.uniform(*self.takes), 0.0)
        return [Harm(reached.astype(float), Struck(others=self.others, scar=self.scar), takes)]


# ---- The site


class Coast(Site):
    """All of it together. `green_coast` and `dry_coast`, below, are the two that are in use."""

    provides = (SHORE, LANDING, WATERWAY)

    coastline: Coastline = Coastline()
    sea_bed: SeaBed = SeaBed()
    heights: Heights = Heights()
    rock: Rock = Rock()
    cover: Cover = Cover()
    landings: Landings = Landings()
    shelter: Shelter = Shelter()
    exposure: Exposure = Exposure()
    """For the field `exposed`. The storm has its own, with the same numbers."""
    smallest: float = param(guess(2000.0), "m2", "a pool smaller than this is no open water", least=0)
    from_landing: float = param(guess(9.0), "m", "inland from the landing, where the town starts", least=0)
    by_water: int = param(guess(2), "count", "how many ways in there are by sea", least=0)
    from_edge: float = param(guess(8.0), "m", "how far inside the map those lie", least=0, most=20)

    def make_ground(self, seed: int, size: MapSize) -> Ground:
        # The two streams, and the order of the draws from them, are those of the old generator, so that a
        # seed gives the same coast in both.
        rng = np.random.default_rng([seed, 1])
        shape_rng = np.random.default_rng([seed, 2])

        drawn = self.coastline.draw(shape_rng, rng, size)
        land = drawn.land
        signed = (distance_to(~land, 1.0) - distance_to(land, 1.0)) * size.cell
        inland = np.maximum(0, signed)
        level = self.sea_bed.draw(rng, size, smoothed(signed, 1), drawn.capes)
        height = np.where(land, self.heights.draw(rng, size, inland, drawn.capes), 0)
        sea = sea_of(level, size, self.smallest)
        # The bed under the water, the land elsewhere. A few cells of the drawn land lie in the water, and
        # keep their height. Some more of the drawn sea are dry, and lie level with the water.
        bed = WATER_LEVEL + np.minimum(level, 0)
        elevation = np.where(land, height, np.where(sea.water, bed, WATER_LEVEL))
        wet = land & (height < self.heights.flood_height) & (inland < self.heights.flood_reach)

        # Under the water the old generator had the rock of height 0, and so has this.
        rock = self.rock.draw(rng, size, height, None)
        going = Going()
        slope = slope_of(elevation, WATER_LEVEL, size.cell, going)
        wood = self.cover.draw_wood(rng, size, slope, inland)
        roughness = self.cover.draw_roughness(rng, size)

        shore = Shore(self.open_sea(sea.water, size))
        ground = Ground(
            cell=size.cell,
            elevation=elevation,
            water=sea.water,
            water_outline=sea.outline,
            wet=wet,
            rock=rock,
            roughness=roughness,
            wood=wood,
            layers=self.rock.layers,
            water_level=WATER_LEVEL,
            going=going,
            features=(shore,),
        )
        shelter = self.shelter.of(ground.water, ground.cell)
        landing = self.landings.best(ground, shore, inland, shelter, np.where(sea.water, -level, 0.0))
        if landing is None:
            return ground
        weighs = QuayPlaces(landings=self.landings, shelter=self.shelter)
        landing = Landing(place=landing.place, inland=landing.inland, weighs=weighs)
        return Ground(
            cell=size.cell,
            elevation=elevation,
            water=sea.water,
            water_outline=sea.outline,
            wet=wet,
            rock=rock,
            roughness=roughness,
            wood=wood,
            layers=self.rock.layers,
            water_level=WATER_LEVEL,
            going=going,
            features=(shore, landing),
        )

    def own_fields(self) -> tuple[Field, ...]:
        return (Exposed(exposure=self.exposure),)

    def open_sea(self, water: Marks, size: MapSize) -> Place:
        """The middle of the edge of the map that has the most water: the open sea."""
        edges = (water[-1].mean(), water[0].mean(), water[:, -1].mean(), water[:, 0].mean())
        half = size.cell / 2
        return [
            (size.width / 2, size.height - half),
            (size.width / 2, half),
            (size.width - half, size.height / 2),
            (half, size.height / 2),
        ][int(np.argmax(edges))]

    def start(self, ground: Ground) -> Place | None:
        """A few steps up from the landing: all who come by sea come ashore here."""
        landings = ground.features_of(Landing)
        if not landings:
            return None
        landing = landings[0]
        east, south = landing.place
        return east + landing.inland[0] * self.from_landing, south + landing.inland[1] * self.from_landing

    def ways_in(self, ground: Ground, start: Place, seed: int) -> list[WayIn]:
        """By land, and by sea from places spread along the edge of the open sea."""
        ways = list(self.by_land.find(ground, start, self.rng(seed, "ways in")))
        rng = self.rng(seed, "ways by water")
        [shore] = ground.features_of(Shore)
        east, south = shore.sea
        # `open_sea` put the sea in the middle of the edge, so it is half way along one side.
        along_east = east == ground.width / 2
        length = ground.width if along_east else ground.height
        beyond = south if along_east else east
        far_side = ground.height if along_east else ground.width
        edge = far_side - self.from_edge if beyond > far_side / 2 else self.from_edge
        for number in range(self.by_water):
            metres = length * (number + rng.uniform(0.35, 0.65)) / self.by_water
            place = (metres, edge) if along_east else (edge, metres)
            if ground.water[ground.cell_at(place)]:
                ways.append(WayIn(place, "water"))
        return ways


# ---- The two coasts

WHAT_THE_SEA_DOES: tuple[Process[Ground], ...] = (Silting(), SeaTakesLand(), Storm())


def green_coast() -> Coast:
    """In green, rolling land, as in north-west Europe."""
    return Coast(name="green coast", climate="green", water_name="the sea", processes=WHAT_THE_SEA_DOES)


def dry_coast() -> Coast:
    """In a dry land, as in the Maghreb. The shape of the coast is that of the green one."""
    return Coast(name="dry coast", climate="dry", water_name="the sea", processes=WHAT_THE_SEA_DOES)
