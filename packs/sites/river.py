"""A valley with one river, which can be waded at one place. A town starts at that ford.

    river.green_valley().make(seed=3, size=MapSize(width=1500, height=1100, cell=5))
    river.green_valley(river_shift=170)             # the same hills, with the river 170 m further on
    river.dry_valley(rock_rises_towards=90)         # the same land, with its rock rising to the east

**This is the pattern for a new site.** The parts of the land come first, each with its numbers and the one
thing it makes: the river, the hills, the rock, the ford, and what covers the ground. The site at the end puts
them together in `make_ground`, which reads as the order in which such a land comes about.

Heights are in metres above the bed of the river. A map is [row, column], and a place is (east, south).

Every number here is a guess, made to look right on a map of some 1500 by 1100 m. None is measured in a real
valley.
"""

from typing import NamedTuple

import numpy as np
import shapely
from shapely import LineString

from townkit.author import (
    CROSSING,
    FLOW,
    Bluff,
    Counts,
    Crossing,
    Earthquake,
    Flow,
    Going,
    Ground,
    Layer,
    MapSize,
    Marks,
    Numbers,
    Parameters,
    Place,
    Site,
    Telling,
    WaysByLand,
    cell_centres,
    cells_at,
    guess,
    noise,
    param,
    polygons_of,
    slope_of,
)

# ---- The river


class Course(NamedTuple):
    """Where the river runs on one map."""

    places: Numbers
    """The points of its middle line, one to a row, each as metres to the east and to the south."""
    widths: Numbers
    """Metres from bank to bank, at each of these points."""

    @property
    def line(self) -> LineString:
        return LineString(self.places)

    def outline(self) -> shapely.MultiPolygon:
        """The water as a shape: a piece for each stretch between two points, joined."""
        stretches = [
            LineString(self.places[number : number + 2]).buffer(self.widths[number] / 2)
            for number in range(len(self.places) - 1)
        ]
        # Hundreds of round ends lie inside one another. Corners that stand out less than this are dropped.
        return polygons_of(shapely.union_all(stretches).simplify(0.4))

    def across(self, number: int) -> Numbers:
        """The way over the river at one of its points, as a step of 1 metre."""
        along = self.places[number + 1] - self.places[number - 1]
        along /= np.hypot(*along)
        return np.array([-along[1], along[0]])


class Meanders(Parameters):
    """How the river winds across the map, and how wide it is."""

    west_to_east: float = param(
        guess(0.4),
        "share",
        "of the maps have it run between west and east, the others north and south",
        least=0,
        most=1,
    )
    off_middle: float = param(
        guess(0.08),
        "share",
        "how far its middle may lie from that of the map, of the size of the map",
        least=0,
    )
    # Bends of three sizes lie on top of one another: a long sweep, bends, and small ones.
    bends: tuple[float, float, float] = param(
        guess((0.55, 1.3, 2.6)), "count", "how many bends of each size there are across the map", least=0
    )
    least_bend: tuple[float, float, float] = param(
        guess((40.0, 30.0, 8.0)), "m", "how far a bend of each size swings out at least", least=0
    )
    most_bend: tuple[float, float, float] = param(
        guess((110.0, 75.0, 26.0)), "m", "how far a bend of each size swings out at most", least=0
    )
    width: float = param(guess(24.0), "m", "from bank to bank, on average", least=1)
    # It grows wider and narrower in waves of two lengths. The narrow places are where a ford is sought.
    width_waves: tuple[float, float] = param(
        guess((2.1, 5.0)), "count", "how many times it widens and narrows across the map", least=0
    )
    width_change: tuple[float, float] = param(
        guess((8.0, 4.0)), "m", "how much wider and narrower it gets in each of these waves", least=0
    )
    beyond: float = param(
        guess(0.06), "share", "how far it goes on past the edge of the map, of the size of the map", least=0
    )
    points: int = param(guess(260), "count", "how many points its line has", least=20)

    def draw(self, rng: np.random.Generator, size: MapSize, shift: float) -> Course:
        """`shift` moves all of it sideways: to the south, or to the east if it runs north and south."""
        is_west_to_east = rng.random() < self.west_to_east
        if is_west_to_east:
            length, breadth = size.width, size.height
        else:
            length, breadth = size.height, size.width
        along = np.linspace(-self.beyond, 1 + self.beyond, self.points)
        middle = breadth * (0.5 + rng.uniform(-self.off_middle, self.off_middle)) + shift
        swings = rng.uniform(self.least_bend, self.most_bend)
        sideways = middle + sum(
            wave(along, count, swing, rng.random()) for count, swing in zip(self.bends, swings, strict=True)
        )
        widths = sum(
            (
                wave(along, count, change, rng.random())
                for count, change in zip(self.width_waves, self.width_change, strict=True)
            ),
            start=np.full(self.points, self.width),
        )
        ways = (along * length, sideways) if is_west_to_east else (sideways, along * length)
        return Course(np.column_stack(ways), widths)


def wave(along: Numbers, count: float, height: float, start: float) -> Numbers:
    """So many waves between 0 and 1, so high. `start` says where in a wave it begins, from 0 to 1."""
    return height * np.sin(2 * np.pi * (count * along + start))


# ---- The valley and its hills


class Hills(Parameters):
    """How the land rises from the river: a level floor, then hills, and one bluff near the water."""

    bank: float = param(guess(2.2), "m", "how high the ground is beside the river")
    floor: float = param(
        guess(300.0),
        "m",
        "from the river, where the floor of the valley has mostly given way to hills",
        least=1,
    )
    floor_shape: float = param(
        guess(1.7),
        "share",
        "how level the floor is: the more, the flatter it starts and the steeper it ends",
        least=0,
    )
    rise: float = param(guess(25.0), "m", "how much higher the land far from the river is, on average")
    hill_widths: tuple[float, ...] = param(
        guess((190.0, 85.0, 35.0)), "m", "how broad the hills of each size are; see `noise`", least=1
    )
    hill_strengths: tuple[float, ...] = param(
        guess((1.0, 0.45, 0.1)), "share", "how high the hills of each size are, beside one another", least=0
    )
    hill_height: float = param(guess(13.0), "m", "how high a hill of strength 1 stands", least=0)
    deepest: float = param(guess(-1.2), "share", "no hollow is deeper than this strength")
    highest: float = param(guess(3.0), "share", "no hill is higher than this strength")
    bluff_height: float = param(
        guess(15.0), "m", "how high the bluff stands above the land round it", least=0
    )
    bluff_width: float = param(guess(85.0), "m", "from its top, where a third of its height is left", least=1)
    bluff_along: tuple[float, float] = param(
        guess((0.36, 0.64)),
        "share",
        "of the course of the river, between which the bluff stands",
        least=0,
        most=0.99,
    )
    bluff_from_river: tuple[float, float] = param(
        guess((150.0, 210.0)),
        "m",
        "from the middle of the river to the top of the bluff, least and most",
        least=0,
    )

    def draw(
        self, rng: np.random.Generator, size: MapSize, river: LineString, to_river: Numbers
    ) -> tuple[Numbers, Place]:
        """How high the ground is, as if there were no water, and where the bluff is."""
        off_floor = 1 - np.exp(-((to_river / self.floor) ** self.floor_shape))
        hills = noise(rng, to_river.shape, size.cell, widths=self.hill_widths, strengths=self.hill_strengths)
        bluff = self._place_bluff(rng, river)
        easts, souths = cell_centres(size.rows, size.columns, size.cell)
        from_bluff = (easts - bluff[0]) ** 2 + (souths - bluff[1]) ** 2
        # The hills fade out towards the river, so that its banks are low all along.
        height = (
            self.bank
            + self.rise * off_floor
            + np.clip(hills, self.deepest, self.highest) * self.hill_height * off_floor
            + self.bluff_height * np.exp(-(from_bluff / self.bluff_width**2))
        )
        return height, bluff

    def _place_bluff(self, rng: np.random.Generator, river: LineString) -> Place:
        """Beside the river, on either side, somewhere along its middle."""
        share = rng.uniform(*self.bluff_along)
        side = rng.choice([-1, 1])
        foot = river.interpolate(share, normalized=True)
        further = river.interpolate(share + 0.01, normalized=True)
        away = np.array([-(further.y - foot.y), further.x - foot.x])
        away = away / np.hypot(*away) * side * rng.uniform(*self.bluff_from_river)
        return foot.x + float(away[0]), foot.y + float(away[1])


# ---- The rock

GREEN_ROCK = (
    Layer("clay", {"clay": 1.0}),
    Layer("limestone", {"stone": 1.0}),
    Layer("sandstone", {"stone": 0.7}),
)

DRY_ROCK = (
    Layer("marl", {"clay": 1.0}),
    Layer("limestone", {"stone": 1.0}),
    Layer("sandstone", {"stone": 0.6}),
)


class Rock(Parameters):
    """Layers that lie on one another, all tilted the same way. Where the land is high, an upper one shows."""

    layers: tuple[Layer, ...] = GREEN_ROCK
    """From the bottom up. How good each thing from them is, is a guess too."""
    tops: tuple[float, ...] = param(
        guess((13.0, 29.0)),
        "m",
        "how high the top of each layer lies in the middle of the map, but for the last",
    )
    tilt: float = param(guess(0.016), "share", "how much the layers rise, in metres for each metre", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if len(self.tops) != len(self.layers) - 1:
            raise ValueError(
                f"{len(self.layers)} layers need {len(self.layers) - 1} tops, not {len(self.tops)}: the last "
                "layer has none, for it goes on up"
            )

    def draw(
        self, rng: np.random.Generator, size: MapSize, height: Numbers, rises_towards: float | None
    ) -> Counts:
        """The number of the layer at the surface of each cell."""
        # Drawn also if it is not used: what is drawn after it then stays the same.
        angle = rng.uniform(0, 2 * np.pi)
        if rises_towards is not None:
            # A compass counts from the north, and an angle on the map from the east. Both turn the same way.
            angle = np.radians(rises_towards - 90)
        easts, souths = cell_centres(size.rows, size.columns, size.cell)
        towards = (easts - size.width / 2) * np.cos(angle) + (souths - size.height / 2) * np.sin(angle)
        number = np.zeros(height.shape, np.int64)
        for top in self.tops:
            number += height > top + towards * self.tilt
        return number


# ---- What covers the ground


class Cover(Parameters):
    """The wood that stood before anyone came, and how uneven the ground is underfoot."""

    wood_widths: tuple[float, ...] = param(
        guess((75.0, 25.0)), "m", "how broad the woods and clearings of each size are; see `noise`", least=1
    )
    wood_strengths: tuple[float, ...] = param(
        guess((1.0, 0.5)), "share", "how much those of each size count", least=0
    )
    wood_on_slopes: float = param(
        guess(5.0), "share", "how much thicker the wood is, for each metre that the ground rises in a metre"
    )
    wood_far_off: float = param(guess(0.3), "share", "how much thicker the wood is far from the river")
    far_off: float = param(guess(260.0), "m", "how far from the river that is", least=0)
    uneven_widths: tuple[float, ...] = param(
        guess((45.0, 15.0)), "m", "how broad the patches of good and bad going are; see `noise`", least=1
    )
    uneven_strengths: tuple[float, ...] = param(
        guess((0.22, 0.12)), "share", "how much better and worse the going is in those of each size", least=0
    )

    def draw_wood(
        self, rng: np.random.Generator, size: MapSize, slope: Numbers, to_river: Numbers
    ) -> Numbers:
        """How thick it is: 0 and less is open, 1 is deep wood. Less grows on the floor of the valley."""
        patches = noise(rng, slope.shape, size.cell, widths=self.wood_widths, strengths=self.wood_strengths)
        return patches + slope * self.wood_on_slopes + (to_river > self.far_off) * self.wood_far_off

    def draw_roughness(self, rng: np.random.Generator, size: MapSize) -> Numbers:
        """A factor on what it costs to go there. As a power, so that it is never 0 or less."""
        shape = size.rows, size.columns
        patches = noise(rng, shape, size.cell, widths=self.uneven_widths, strengths=self.uneven_strengths)
        return np.exp(patches)


# ---- The ford


class Ford(Parameters):
    """The best place to wade through: narrow, with gentle and dry banks, not far from the middle of the map
    or from the bluff.

    Each point of the river has a price, and the ford is where that is lowest. A metre of water costs 1, and
    all else is measured against that.
    """

    wait: float = param(
        guess(150.0),
        "m",
        "what it costs to wade through, in metres of level going, until there is a bridge",
        least=0,
    )
    approach: float = param(guess(9.0), "m", "of bank on each side that belong to it", least=0)
    breadth: float = param(guess(20.0), "m", "from one edge of the way through to the other", least=1)
    between: tuple[float, float] = param(
        guess((0.23, 0.77)),
        "share",
        "of the course of the river, between which it is sought",
        least=0.01,
        most=0.99,
    )
    every: int = param(guess(2), "count", "of the points of the river, one in so many is looked at", least=1)
    bank_places: tuple[float, ...] = param(
        guess((40.0, 80.0, 130.0)),
        "m",
        "from the river, on both sides, where its banks are looked at",
        least=0,
    )
    steep: float = param(
        guess(90.0), "m", "price of a place on the bank, for each metre that it rises in a metre", least=0
    )
    wet: float = param(guess(5.0), "m", "price of a place on the bank that floods", least=0)
    off_middle: float = param(
        guess(0.09), "share", "price of a metre away from the middle of the map", least=0
    )
    bluff_distance: float = param(guess(190.0), "m", "how far from the bluff is best", least=0)
    off_bluff: float = param(
        guess(0.04), "share", "price of a metre nearer to the bluff than that, or further", least=0
    )

    def find(self, course: Course, slope: Numbers, wet: Marks, bluff: Place, size: MapSize) -> Crossing:
        first, last = (round(share * len(course.places)) for share in self.between)

        def price(number: int) -> float:
            place = course.places[number]
            step = course.across(number)
            banks = [place + side * metres * step for side in (-1, 1) for metres in self.bank_places]
            cells = cells_at(banks, slope.shape, size.cell)
            from_middle = np.hypot(place[0] - size.width / 2, place[1] - size.height / 2)
            from_bluff = np.hypot(place[0] - bluff[0], place[1] - bluff[1])
            return float(
                course.widths[number]
                + np.sum(self.steep * slope[cells] + self.wet * wet[cells])
                + self.off_middle * from_middle
                + self.off_bluff * abs(from_bluff - self.bluff_distance)
            )

        best = min(range(first, last, self.every), key=price)
        east, south = course.places[best].tolist()
        to_east, to_south = course.across(best).tolist()
        return Crossing(
            place=(east, south),
            across=(to_east, to_south),
            width=float(course.widths[best]),
            wait=self.wait,
            approach=self.approach,
            breadth=self.breadth,
        )


# ---- The site


class RiverValley(Site):
    """All of it together. `green_valley` and `dry_valley`, below, are the two that are in use."""

    provides = (CROSSING, FLOW)
    by_land: WaysByLand = WaysByLand(count=6)

    river_shift: float = param(
        0.0, "m", "how far the river is moved, to the south or to the east, over the same hills"
    )
    rock_rises_towards: float | None = param(
        None, "degrees", "the way the rock rises, by the compass: 90 is east. None: drawn from the seed"
    )
    water_level: float = param(guess(2.0), "m", "how high the river stands above its bed", least=0)
    flood_height: float = param(guess(4.6), "m", "ground lower than this floods, if it is near the river")
    flood_reach: float = param(
        guess(200.0), "m", "how far from the middle of the river it can flood", least=0
    )

    river: Meanders = Meanders()
    hills: Hills = Hills()
    rock: Rock = Rock()
    cover: Cover = Cover()
    ford: Ford = Ford()

    def make_ground(self, seed: int, size: MapSize) -> Ground:
        # These three streams, and the order of the draws from the first, are those of the old generator, so
        # that a seed gives the same valley in both. A new site asks `self.rng(seed, "hills")` for each part.
        rng = np.random.default_rng([seed, 1])
        river_rng = np.random.default_rng([seed, 2])
        flow_rng = np.random.default_rng([seed, 11])

        # The river comes first, and the land is laid round it.
        course = self.river.draw(river_rng, size, self.river_shift)
        to_river, river_width = distance_and_width(course, size)
        land, bluff = self.hills.draw(rng, size, course.line, to_river)
        elevation = np.where(to_river < river_width / 2, 0, land)
        # The cells of the water reach a metre beyond its outline, so that nothing stands on the brink.
        water = to_river < river_width / 2 + 1
        wet = (elevation < self.flood_height) & (to_river < self.flood_reach)

        rock = self.rock.draw(rng, size, elevation, self.rock_rises_towards)
        going = Going()
        slope = slope_of(elevation, self.water_level, size.cell, going)
        wood = self.cover.draw_wood(rng, size, slope, to_river)
        roughness = self.cover.draw_roughness(rng, size)

        ford = self.ford.find(course, slope, wet, bluff, size)
        # Which way it runs is even chances, for nothing in the shape of this valley says it.
        runs_as_drawn = flow_rng.random() < 0.5
        flow = Flow(course.line if runs_as_drawn else course.line.reverse())
        return Ground(
            cell=size.cell,
            elevation=elevation,
            water=water,
            water_outline=course.outline(),
            wet=wet,
            rock=rock,
            roughness=roughness,
            wood=wood,
            layers=self.rock.layers,
            water_level=self.water_level,
            going=going,
            features=(ford, flow, Bluff(bluff)),
        )

    def start(self, ground: Ground) -> Place:
        """In the middle of the ford: all who want to get over come by."""
        [ford] = ground.features_of(Crossing)
        return ford.place


def distance_and_width(course: Course, size: MapSize) -> tuple[Numbers, Numbers]:
    """Two maps: how far it is to the middle of the river, and how wide the river is where it is nearest."""
    centres = shapely.points(*cell_centres(size.rows, size.columns, size.cell))
    line = course.line
    share = shapely.line_locate_point(line, centres, normalized=True)
    # This takes the points to be evenly spaced along the line. They are not: they lie further apart where the
    # river swings out. So its cells may be some metres wider or narrower than its outline. The old generator
    # has it so, and it is kept for as long as the two are held against each other.
    last = len(course.places) - 1
    number = np.clip(share * last, 0, last).astype(int)
    return np.asarray(shapely.distance(centres, line)), course.widths[number]


# ---- The two valleys


def green_valley(*, river_shift: float = 0, rock_rises_towards: float | None = None) -> RiverValley:
    """In hilly, wooded land, as in north-west Europe."""
    return RiverValley(
        name="green valley",
        climate="green",
        water_name="the river",
        river_shift=river_shift,
        rock_rises_towards=rock_rises_towards,
    )


# The old dry valley's earthquake (`scenarios/sites/dry-valley.toml`), with its numbers. Its years are the
# scenario's: `changed(river.dry_valley(), river.EARTHQUAKE, earliest=1522, latest=1760)`.
EARTHQUAKE = Earthquake(
    told=Telling(
        title="An earthquake",
        note="Houses it brings down, the weakest walls first: {lost}.",
        note_none="The ground shakes, but no house comes down.",
        short="Earthquake",
    )
)


def dry_valley(*, river_shift: float = 0, rock_rises_towards: float | None = None) -> RiverValley:
    """In dry hills, as in the Maghreb, where the ground shakes now and then. The shape of the land is that of
    the green valley."""
    return RiverValley(
        name="dry valley",
        climate="dry",
        water_name="the river",
        river_shift=river_shift,
        rock_rises_towards=rock_rises_towards,
        rock=Rock(layers=DRY_ROCK),
        processes=(EARTHQUAKE,),
    )
