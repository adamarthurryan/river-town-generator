"""An oasis: a dry plain that falls gently away from higher ground, where water comes out at its foot.

    oasis.oasis().make(seed=3, size=MapSize(width=1500, height=1100, cell=5))

There is no river and no open water. Water is drawn from under the higher ground by a qanat (a foggara, a
khettara): a tunnel that comes out on the plain at an outlet, from which it runs on by gravity. The town
begins there. A dry wadi may cross the map; its bed floods now and then.

The parts of the land come first, each with its numbers and the one thing it makes: the plain and the higher
ground, the wadi, the rock, what covers the ground, and the outlets. The site at the end puts them together.

Heights are in metres above the lowest ground on the map. A map is [row, column], and a place is (east,
south). The research is `ideas/research/oasis-caravan-research.md`. Where a number has a source there, it
says so; all the others are guesses, made to look right on a map of some 1500 by 1100 m.
"""

from dataclasses import dataclass, field, replace
from typing import ClassVar, Literal, NamedTuple

import numpy as np
import shapely
from shapely import LineString, MultiPolygon, Point
from shapely.ops import substring

from packs.lands import CHANNEL
from townkit.author import (
    FLOW,
    Capability,
    Clock,
    Counts,
    Effect,
    Feature,
    Field,
    Flow,
    Going,
    Ground,
    GroundChange,
    Harm,
    Layer,
    MapSize,
    Marks,
    Numbers,
    Parameters,
    Place,
    Places,
    Process,
    Sight,
    Site,
    Unit,
    cell_centres,
    fading,
    guess,
    happens,
    noise,
    param,
    polygons_of,
    smoothed,
    source,
)

type Side = Literal["north", "east", "south", "west"]

SIDES: tuple[Side, ...] = ("north", "east", "south", "west")


class Frame(NamedTuple):
    """How far each cell is from the edge on the side of the higher ground, and how far along that edge.

    The land is drawn in these two, so that the same numbers serve whichever side the higher ground is on.
    """

    side: Side
    down: Numbers
    """Metres from the edge on the high side, for each cell. The plain falls as this grows."""
    along: Numbers
    """Metres along that edge, for each cell."""
    length: float
    """How long that edge is."""
    depth: float
    """How far it is across the map from that edge to the other."""

    def place(self, down: float, along: float) -> Place:
        """A place on the map, from its two metres in this frame."""
        width, height = (
            (self.length, self.depth) if self.side in ("north", "south") else (self.depth, self.length)
        )
        east, south = {
            "north": (along, down),
            "south": (along, height - down),
            "west": (down, along),
            "east": (width - down, along),
        }[self.side]
        return float(east), float(south)


def frame_of(side: Side, size: MapSize) -> Frame:
    easts, souths = cell_centres(size.rows, size.columns, size.cell)
    if side == "north":
        return Frame(side, souths, easts, size.width, size.height)
    if side == "south":
        return Frame(side, size.height - souths, easts, size.width, size.height)
    if side == "west":
        return Frame(side, easts, souths, size.height, size.width)
    return Frame(side, size.width - easts, souths, size.height, size.width)


def wave(along: Numbers, length: float, waves: float, height: float, start: float) -> Numbers:
    """So many waves over a length, so high. `start` says where in a wave it begins, from 0 to 1."""
    return height * np.sin(2 * np.pi * (waves * along / length + start))


# ---- The plain and the higher ground


class Plain(Parameters):
    """Higher ground along one side, a fan of gravel at its foot, and then a plain that falls gently away.

    Where a hill country meets an alluvial fan is where a qanat is begun (the research, "Where the water came
    from": documented). How steep each part is, is a guess.
    """

    foot: tuple[float, float] = param(
        guess((170.0, 260.0)), "m", "from the edge on the high side to the foot of the higher ground", least=0
    )
    foot_waves: float = param(guess(2.5), "count", "how many times the foot swings in and out along it")
    foot_swing: float = param(guess(35.0), "m", "how far it swings in and out", least=0)
    rise: float = param(guess(32.0), "m", "how much higher the higher ground is than its foot, at most")
    rise_width: float = param(
        guess(110.0), "m", "from the foot, where two thirds of that rise is reached", least=1
    )
    crags: float = param(
        guess(6.0), "m", "how high a hump of strength 1 stands on the higher ground", least=0
    )
    crag_widths: tuple[float, ...] = param(
        guess((60.0, 20.0)), "m", "how broad the humps of each size are on the higher ground", least=1
    )
    crag_strengths: tuple[float, ...] = param(
        guess((1.0, 0.4)), "share", "how high those of each size are, beside one another", least=0
    )
    tilt: float = param(
        guess(0.005),
        "share",
        "how far the plain falls, in metres for each metre. It must fall faster than a qanat, which falls 1 "
        "in 1000 to 1 in 1500 (the research), or the water would never come out",
        least=0.0015,
    )
    fan: float = param(guess(3.0), "m", "how much higher the fan stands at the foot than the plain would")
    fan_width: float = param(
        guess(150.0), "m", "from the foot, where two thirds of the fan are gone", least=1
    )
    ridges: float = param(guess(1.6), "m", "how high a low ridge of strength 1 stands on the plain", least=0)
    ridge_widths: tuple[float, ...] = param(
        guess((220.0, 90.0, 30.0)), "m", "how broad the ridges and hollows of each size are", least=1
    )
    ridge_strengths: tuple[float, ...] = param(
        guess((1.0, 0.5, 0.15)), "share", "how high those of each size are, beside one another", least=0
    )

    def draw(self, rng: np.random.Generator, size: MapSize, frame: Frame) -> tuple[Numbers, Numbers]:
        """How high the ground is, and how far each cell is beyond the foot (below 0 on the higher ground)."""
        foot = rng.uniform(*self.foot) + wave(
            frame.along, frame.length, self.foot_waves, self.foot_swing, rng.random()
        )
        beyond = frame.down - foot
        shape = size.rows, size.columns
        crags = noise(rng, shape, size.cell, widths=self.crag_widths, strengths=self.crag_strengths)
        ridges = noise(rng, shape, size.cell, widths=self.ridge_widths, strengths=self.ridge_strengths)
        up = np.maximum(-beyond, 0)
        on_plain = np.maximum(beyond, 0)
        upland = (1 - np.exp(-up / self.rise_width)) * (self.rise + self.crags * crags)
        plain = (
            self.fan * np.exp(-on_plain / self.fan_width)
            - self.tilt * on_plain
            + self.ridges * ridges * (1 - np.exp(-on_plain / self.fan_width))
        )
        return np.where(beyond < 0, self.fan + upland, plain), beyond


# ---- The wadi


class Wadi(Parameters):
    """A dry stream bed that comes down from the higher ground and crosses the plain. It floods now and then.

    Ghardaia stands 200 m from its wadi, which flooded in 2008 (the research: documented). How often a wadi
    floods was not found. Its shape is a guess.
    """

    odds: float = param(guess(0.6), "share", "of the maps have one", least=0, most=1)
    width: tuple[float, float] = param(
        guess((25.0, 50.0)), "m", "how wide its bed is, least and most", least=1
    )
    depth: float = param(guess(2.0), "m", "how far its bed lies below the plain beside it", least=0)
    gorge: float = param(guess(5.0), "m", "how far it is cut in where it comes through the higher ground")
    bank: float = param(guess(14.0), "m", "how wide each bank is, down which the ground falls to the bed")
    lean: float = param(
        guess(25.0), "degrees", "how far it may run aslant of the fall of the plain, either way", least=0
    )
    bends: tuple[float, float] = param(
        guess((1.2, 3.5)), "count", "how many bends of two sizes it has across the map", least=0
    )
    swing: tuple[float, float] = param(
        guess((60.0, 18.0)), "m", "how far a bend of each size swings out", least=0
    )
    enters: tuple[float, float] = param(
        guess((0.15, 0.85)), "share", "of the high edge, between which it comes onto the map", least=0, most=1
    )

    def draw(self, rng: np.random.Generator, frame: Frame) -> LineString | None:
        """The middle of its bed, from the high edge to beyond the other, or None if there is none.

        All is drawn, so that what is drawn after it is the same with or without one.
        """
        is_there = rng.random() < self.odds
        start = rng.uniform(*self.enters) * frame.length
        lean = np.tan(np.radians(rng.uniform(-self.lean, self.lean)))
        phases = rng.random(2)
        downs = np.linspace(-40.0, frame.depth + 40.0, 160)
        alongs = start + lean * downs
        for count, swing, phase in zip(self.bends, self.swing, phases, strict=True):
            alongs = alongs + wave(downs, frame.depth, count, swing, phase)
        if not is_there:
            return None
        return LineString([frame.place(down, along) for down, along in zip(downs, alongs, strict=True)])

    def cut(self, height: Numbers, beyond: Numbers, to_bed: Numbers, width: float) -> tuple[Numbers, Marks]:
        """The ground with the bed cut into it, and which cells are of the bed."""
        sunk = np.where(beyond < 0, self.depth + self.gorge, self.depth)
        share = np.clip((width / 2 + self.bank - to_bed) / self.bank, 0, 1)
        return height - sunk * share * share * (3 - 2 * share), to_bed < width / 2


# ---- The rock


OASIS_ROCK = (
    Layer("silt", {"clay": 1.0}),
    Layer("gravel", {"stone": 0.3}),
    Layer("limestone", {"stone": 1.0}),
)
"""From the bottom up: silt on the plain, gravel on the fan, limestone in the higher ground. All guesses."""


class Rock(Parameters):
    """Which layer comes out where: the fan of gravel near the foot, rock in the higher ground, silt below."""

    layers: tuple[Layer, ...] = OASIS_ROCK
    gravel: float = param(guess(130.0), "m", "how far the gravel of the fan reaches out from the foot")
    rock: float = param(guess(25.0), "m", "how far up from the foot the rock comes out")

    def draw(self, beyond: Numbers, bed: Marks) -> Counts:
        """The number of the layer at the surface of each cell. A wadi lays gravel in its bed."""
        number = np.zeros(beyond.shape, np.int64)
        number[(beyond < self.gravel) | bed] = 1
        number[beyond < -self.rock] = 2
        return number


# ---- What covers the ground


class Cover(Parameters):
    """No wood grows here. Sand and stones make the going worse in patches."""

    uneven_widths: tuple[float, ...] = param(
        guess((60.0, 15.0)), "m", "how broad the patches of good and bad going are", least=1
    )
    uneven_strengths: tuple[float, ...] = param(
        guess((0.22, 0.12)), "share", "how much better and worse the going is in those of each size", least=0
    )
    stony: float = param(guess(0.3), "share", "how much worse the going is on the higher ground", least=0)

    def draw_roughness(self, rng: np.random.Generator, size: MapSize, beyond: Numbers) -> Numbers:
        """A factor on what it costs to go there. As a power, so that it is never 0 or less."""
        shape = size.rows, size.columns
        patches = noise(rng, shape, size.cell, widths=self.uneven_widths, strengths=self.uneven_strengths)
        return np.exp(patches + self.stony * (beyond < 0))


# ---- Where the water comes out


@dataclass(frozen=True)
class Outlet(Feature):
    """Where the water of a qanat comes out, and how much it gives. The town begins at the largest.

    No part needs one by itself, so it provides nothing. It stays when the ground moves. When its water
    weakens, another takes its place.
    """

    provides = ()

    place: Place
    flow: float
    """Litres a second, all the year round."""

    def __post_init__(self) -> None:
        if not (np.isfinite(self.place).all() and np.isfinite(self.flow) and self.flow >= 0):
            raise ValueError(f"an outlet cannot be at {self.place}, nor give {self.flow} litres a second")

    def check(self, ground: Ground) -> None:
        if not ground.outline.covers(Point(self.place)):
            raise ValueError(f"the outlet at {self.place} is off the map")


class Outlets(Parameters):
    """Where a qanat comes out on the plain, below the foot of the higher ground, and how much it gives.

    A qanat drains the water under the foot of the higher ground and brings it out by gravity at a lower point
    (the research: documented). That there are one or two, and where, is a guess.
    """

    two: float = param(
        guess(0.6), "share", "of the maps have two outlets; the others have one", least=0, most=1
    )
    flow: tuple[float, float] = param(
        guess((6.0, 18.0)),
        "litres a second",
        "how much one gives, least and most. The research: an Iranian qanat gave 15 on average in 1942 and "
        "7.6 in 2005, a foggara of the Touat about 3.4",
        least=0,
    )
    out: tuple[float, float] = param(
        guess((90.0, 260.0)), "m", "how far beyond the foot it comes out, least and most", least=0
    )
    between: tuple[float, float] = param(
        guess((0.2, 0.8)), "share", "of the high edge, between which they lie", least=0, most=1
    )
    apart: float = param(guess(320.0), "m", "how far two are from each other, or more", least=0)
    from_wadi: float = param(guess(140.0), "m", "how far each is from the bed of a wadi, or more", least=0)
    tries: int = param(
        guess(60), "count", "how many places are drawn for each, before it is given up", least=1
    )

    def draw(
        self, rng: np.random.Generator, frame: Frame, beyond: Numbers, to_bed: Numbers, size: MapSize
    ) -> list[Outlet]:
        """One or two, the largest first. Fewer if no place will do."""
        count = 2 if rng.random() < self.two else 1
        found: list[Outlet] = []
        for _ in range(count):
            flow = float(rng.uniform(*self.flow))
            for _ in range(self.tries):
                along = rng.uniform(*self.between) * frame.length
                # Out from the foot, which lies further down at some places than at others.
                cell = column_of(frame, along, size)
                foot_down = foot_at(frame, beyond, cell)
                place = frame.place(foot_down + rng.uniform(*self.out), along)
                far_apart = all(np.hypot(*np.subtract(place, one.place)) >= self.apart for one in found)
                row, column = cells_of(place, size)
                if far_apart and to_bed[row, column] >= self.from_wadi:
                    found.append(Outlet(place, flow))
                    break
        return sorted(found, key=lambda outlet: -outlet.flow)


def column_of(frame: Frame, along: float, size: MapSize) -> int:
    """The number of the line of cells, across the map from the high edge, that lies at so far along it."""
    count = size.columns if frame.side in ("north", "south") else size.rows
    return min(max(int(along // size.cell), 0), count - 1)


def foot_at(frame: Frame, beyond: Numbers, line: int) -> float:
    """How far from the high edge the foot is, on one line of cells across the map."""
    if frame.side in ("north", "south"):
        downs, past = frame.down[:, line], beyond[:, line]
    else:
        downs, past = frame.down[line, :], beyond[line, :]
    return float(np.mean(downs - past))


def cells_of(place: Place, size: MapSize) -> tuple[int, int]:
    row = min(max(int(place[1] // size.cell), 0), size.rows - 1)
    column = min(max(int(place[0] // size.cell), 0), size.columns - 1)
    return row, column


# ---- The channels


@dataclass(frozen=True)
class Channel(Flow):
    """Water led from an outlet across the plain in an open channel, by gravity, to the gardens beside it.

    Its line runs from the outlet to its tail, where the last of its water is used up; below that it is dry.
    It stays when the ground moves. When the water weakens, another takes its place, with less water, a
    shorter line and smaller gardens.
    """

    provides = (*Flow.provides, CHANNEL)

    flow: float
    """Litres a second: its share of what the outlet gives."""
    garden: MultiPolygon = field(default_factory=MultiPolygon)
    """The ground that its water keeps: palms, and what grows under them. Nothing in it says who owns it, or
    whether anybody has built on it since."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not (np.isfinite(self.flow) and self.flow >= 0):
            raise ValueError(f"a channel cannot carry {self.flow} litres a second")

    @property
    def outlet(self) -> Place:
        """Where its water comes from."""
        east, south = self.line.coords[0]
        return float(east), float(south)

    @property
    def tail(self) -> Place:
        """Where its water is used up, or where it leaves the map."""
        east, south = self.line.coords[-1]
        return float(east), float(south)


class Channels(Parameters):
    """How the water of an outlet is led across the plain, and how far it goes.

    At the outlet a comb of stone splits the flow into channels, each by its share (the research, "How the
    water was shared": documented for the foggaras of the Touat and Gourara). Here they fan out and run
    downhill, as the open channels below a qanat do. Each waters the ground beside it, from the outlet down,
    until its water is used up: there is its tail. How many there are and how they run is a guess.
    """

    split: tuple[int, int] = param(
        guess((2, 4)),
        "count",
        "how many channels the water of one outlet is split into, least and most",
        least=1,
    )
    evenness: float = param(
        guess(4.0), "share", "how even their shares are: the more, the more alike", least=0.1
    )
    fan: float = param(
        guess(100.0), "degrees", "how wide they fan out from the outlet, round the fall of the plain", least=0
    )
    step: float = param(guess(10.0), "m", "how long each piece of a channel is", least=1)
    wander: float = param(guess(4.0), "degrees", "how much it turns at each step by chance", least=0)
    bend: float = param(
        guess(30.0), "degrees", "how far it may turn away from the way it set out on, either way", least=0
    )
    smoothing: float = param(
        guess(250.0), "m", "the fall of the plain at the outlet is taken over ground as wide as this", least=0
    )
    apart: float = param(
        guess(25.0), "m", "a channel ends where it comes this near to another, beyond its outlet", least=0
    )
    longest: float = param(guess(2000.0), "m", "how long a channel is at most", least=0)
    cut: float = param(
        guess(1.5),
        "m",
        "how deep a channel is dug through a rise. Where the ground rises more, it ends",
        least=0,
    )
    keeps: float = param(
        source(
            1.4,
            "ideas/research/oasis-caravan-research.md, 'How much ground and how many people': palms need "
            "15,000 to 35,000 m3 a hectare a year, so 1 L/s keeps 0.9 to 2 ha",
        ),
        "ha",
        "of gardens that one litre a second keeps watered",
        least=0,
    )
    reach: float = param(guess(70.0), "m", "how far from a channel its water is led to gardens", least=0)
    head: float = param(
        guess(0.5),
        "m",
        "how far above the ground beside it the water stands in a channel, banked up",
        least=0,
    )
    steepest: float = param(guess(0.06), "share", "no garden is laid on ground steeper than this", least=0)

    def lines(
        self, rng: np.random.Generator, ground: Ground, outlet: Outlet, others: list[LineString]
    ) -> list[tuple[LineString, float]]:
        """Each channel of an outlet as it would run if it had water enough, with its flow.

        They are dug, and do not seek the hollows as a stream would: each holds to the way it set out on, but
        for a little.
        """
        count = int(rng.integers(self.split[0], self.split[1] + 1))
        shares = rng.dirichlet(np.full(count, self.evenness))
        east_fall, south_fall = falls_of(ground, self.smoothing)
        cell = ground.cell_at(outlet.place)
        downhill = float(np.arctan2(south_fall[cell], east_fall[cell]))
        spread = np.radians(self.fan) * (np.arange(count) - (count - 1) / 2) / max(count - 1, 1)
        found: list[tuple[LineString, float]] = []
        for angle, share in zip(downhill + spread, shares, strict=True):
            line = self.walk(rng, ground, outlet.place, float(angle), [*others, *(one for one, _ in found)])
            found.append((line, outlet.flow * float(share)))
        return found

    def walk(
        self, rng: np.random.Generator, ground: Ground, start: Place, angle: float, others: list[LineString]
    ) -> LineString:
        """From the outlet, step by step, until it is off the map, at a wadi, at a rise, or at another."""
        # Those of the same outlet begin at the same place, and are only looked at further on.
        apart = shapely.difference(
            shapely.union_all([*others, LineString()]), Point(start).buffer(2 * self.apart)
        )
        shapely.prepare(apart)
        place = start
        level = ground.elevation_at(start)
        places = [start]
        turned = 0.0
        for _ in range(int(self.longest // self.step)):
            bend = np.radians(self.bend)
            turned = float(np.clip(turned + rng.normal(0, np.radians(self.wander)), -bend, bend))
            heading = angle + turned
            place = (place[0] + self.step * np.cos(heading), place[1] + self.step * np.sin(heading))
            if not ground.outline.covers(Point(place)):
                places.append(place)
                break
            if ground.is_wet(place) or ground.elevation_at(place) > level + self.cut:
                break
            if shapely.dwithin(apart, Point(place), self.apart):
                break
            level = min(level, ground.elevation_at(place))
            places.append(place)
        if len(places) < 2:
            places.append((start[0] + self.step * np.cos(angle), start[1] + self.step * np.sin(angle)))
        return LineString(places)

    def watered(self, ground: Ground, lines: list[tuple[LineString, float]]) -> list[tuple[float, Marks]]:
        """For each channel, how far along it its water goes, and the cells that it waters.

        A cell is watered by the channel nearest to it, if it is within reach, lies below the water in the
        channel there, is not of a wadi and is not steep. Each channel waters the cells nearest to its outlet
        first, and goes on until it has watered as much as its flow keeps. Then the rest is dry.
        """
        shape = ground.elevation.shape
        easts, souths = cell_centres(ground.rows, ground.columns, ground.cell)
        points = shapely.points(easts.ravel(), souths.ravel())
        distances = np.array([shapely.distance(points, line) for line, _ in lines]).reshape(
            len(lines), *shape
        )
        nearest = distances.argmin(axis=0)
        found: list[tuple[float, Marks]] = []
        for number, (line, flow) in enumerate(lines):
            along = np.asarray(shapely.line_locate_point(line, points)).reshape(shape)
            water = np.interp(along, *levels_along(ground, line, ground.cell)) + self.head
            can = (
                (nearest == number)
                & (distances[number] <= self.reach)
                & (ground.elevation <= water)
                & ~ground.wet
                & (ground.slope <= self.steepest)
            )
            cells = np.flatnonzero(can)
            order = cells[np.argsort(along.ravel()[cells], kind="stable")]
            needed = round(flow * self.keeps * 10_000 / ground.cell**2)
            kept = order[:needed]
            marks = np.zeros(shape, bool)
            marks.ravel()[kept] = True
            if len(kept) < needed:
                found.append((line.length, marks))
            else:
                found.append((max(float(along.ravel()[kept].max()), self.step), marks))
        return found

    def draw(self, ground: Ground, outlets: list[Outlet], rngs: list[np.random.Generator]) -> list[Channel]:
        """The channels of every outlet, each as far as its water goes. Each outlet has its own draws."""
        lines: list[tuple[LineString, float]] = []
        for outlet, rng in zip(outlets, rngs, strict=True):
            lines += self.lines(rng, ground, outlet, [line for line, _ in lines])
        if not lines:
            return []
        watered = self.watered(ground, lines)
        return [
            Channel(line=cut_at(line, tail), flow=flow, garden=outline_of(marks, ground.cell))
            for (line, flow), (tail, marks) in zip(lines, watered, strict=True)
        ]


def outline_of(marks: Marks, cell: float) -> MultiPolygon:
    """The cells that are marked, as a shape: a box for each run of them along a row, all joined."""
    edges = np.diff(np.pad(marks, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    rows, firsts = np.nonzero(edges == 1)
    _, ends = np.nonzero(edges == -1)
    boxes = shapely.box(firsts * cell, rows * cell, ends * cell, (rows + 1) * cell)
    # The steps of the cells are smoothed off, by less than half a cell.
    return polygons_of(shapely.union_all(boxes).simplify(0.4 * cell))


def cut_at(line: LineString, metres: float) -> LineString:
    """The first so many metres of a line."""
    piece = substring(line, 0, metres)
    if not isinstance(piece, LineString):
        raise ValueError(f"a line cannot be cut {metres} m from its start")
    return piece


def falls_of(ground: Ground, smoothing: float) -> tuple[Numbers, Numbers]:
    """Two maps: how much the smoothed ground falls towards the east, and towards the south."""
    surface = smoothed(ground.elevation, smoothing / ground.cell)
    souths = np.gradient(surface, ground.cell, axis=0)
    easts = np.gradient(surface, ground.cell, axis=1)
    return -easts, -souths


def levels_along(ground: Ground, line: LineString, step: float) -> tuple[Numbers, Numbers]:
    """Metres along a line, and how high the water can stand there: never higher than it stood before."""
    alongs = np.append(np.arange(0, line.length, step), line.length)
    points = shapely.line_interpolate_point(line, alongs)
    heights = ground.elevation[ground.cells_at(shapely.get_coordinates(points))]
    return alongs, np.minimum.accumulate(heights)


# ---- What only an oasis has to weigh

PER_HUNDRED = Unit(" of 100", lambda share: 100 * share)


class Upstream(Field):
    """The water is freshest at the top, and the better-off live at the outlet or just above it; the lower
    reaches get dirtier water, and lose it first in dry years (the research, "Where the town stood":
    documented for the qanat towns of Iran)."""

    name: str = "upstream"
    meaning: str = (
        "how near the top of the water: 1 at an outlet, less along the channels from there, and less away "
        "from them. A place goes by the channel nearest to it"
    )
    low: str = "Tail of the water"
    high: str = "Top of the water"
    measures: str = "Nearness to the top of the water, along the channels"
    unit: ClassVar[Unit] = PER_HUNDRED

    reach: float = param(
        guess(250.0),
        "m",
        "along a channel from its outlet, and then away from it, where a third is left",
        least=1,
    )

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (CHANNEL,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        channels = sight.ground.features_of(Channel)
        if not channels:
            return np.zeros(len(places))
        points = shapely.points(places.middles)
        lines = [channel.line for channel in channels]
        distances = np.array([shapely.distance(points, line) for line in lines])
        nearest = distances.argmin(axis=0)
        along = np.array([shapely.line_locate_point(line, points) for line in lines])
        each = np.arange(len(places))
        return fading(along[nearest, each] + distances[nearest, each], self.reach)


class DrawnWater(Field):
    """The field `water` is open water, for banks and floods. This is water that one can draw."""

    name: str = "water.drawn"
    meaning: str = "how near water that can be drawn is: 1 at a channel, 0 far from one"
    low: str = "Far from drawn water"
    high: str = "At a channel"
    measures: str = "Nearness to water that can be drawn"
    unit: ClassVar[Unit] = PER_HUNDRED

    reach: float = param(guess(30.0), "m", "how far from a channel about a third is left", least=1)

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (CHANNEL,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        channels = sight.ground.features_of(Channel)
        if not channels:
            return np.zeros(len(places))
        points = shapely.points(places.middles)
        metres = np.min([shapely.distance(points, channel.line) for channel in channels], axis=0)
        return fading(metres, self.reach)


class Garden(Field):
    """Gardens are worth more than the ground a house stands on. That people kept off them is a guess: every
    source seen gives defence or the slope of the water as the reason a town stood where it did."""

    name: str = "garden"
    meaning: str = "1 in a garden that a channel waters, less beyond its edge, 0 far from one"
    low: str = "Open ground"
    high: str = "In a garden"
    measures: str = "Nearness to a watered garden"
    unit: ClassVar[Unit] = PER_HUNDRED

    reach: float = param(guess(15.0), "m", "beyond the edge of a garden, where a third is left", least=1)

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (CHANNEL,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        gardens = [piece for channel in sight.ground.features_of(Channel) for piece in channel.garden.geoms]
        if not gardens:
            return np.zeros(len(places))
        metres = shapely.distance(shapely.points(places.middles), MultiPolygon(gardens))
        return fading(np.asarray(metres), self.reach)


# ---- What nature does here


class Weakening:
    """What `WaterWeakens` remembers of each outlet, by its place: until when its water falls, and how much
    of what its gardens were laid out for is left."""

    def __init__(self) -> None:
        self.until: dict[Place, float] = {}
        self.left: dict[Place, float] = {}


class WaterWeakens(Process[Ground]):
    """The water of an outlet falls, slowly, over decades, in some histories. Its channels carry less, and
    the lowest gardens die first.

    A qanat changes only slowly from wet years to dry (documented). The lower reaches lose their water first
    in dry years (documented for Iran). Water fails slowly: El Meghier fell from 50 to 3 L/s between 1970 and
    2007, by pumping; the Garamantes' foggaras gave less as the water under them fell (documented). How often
    it began before there were pumps, how fast and for how long, are guesses. That people dig further, or a
    new channel, to win some back is theirs to do, and is not here.
    """

    name: str = "water_weakens"
    title: str = "the water"
    because: str = "The water of the outlet fell, and the lowest gardens died"

    begins: float = param(
        guess(0.001), "a year", "how often the water of an outlet begins to fall", least=0, most=1
    )
    fall: float = param(
        guess(0.015),
        "share a year",
        "how much of its water it loses each year while it falls",
        least=0,
        most=1,
    )
    lasts: tuple[float, float] = param(
        guess((20.0, 80.0)), "years", "how long it falls, least and most", least=0
    )
    notice: float = param(
        guess(0.15),
        "share",
        "how much less water there is before the lowest gardens are given up, and when the fall is over",
        least=0,
        most=1,
    )

    def begin(self, sees: Ground, rng: np.random.Generator) -> Weakening:
        return Weakening()

    def step(self, state: Weakening, sees: Ground, clock: Clock, rng: np.random.Generator) -> list[Effect]:
        year = clock.now / clock.dates_per_year
        since = year - clock.passed / clock.dates_per_year
        shares: dict[Place, float] = {}
        for outlet in sees.features_of(Outlet):
            # Both are drawn each turn, so that one outlet moves the draws of no other.
            starts = happens(rng, clock, self.begins)
            lasts = rng.uniform(*self.lasts)
            place = outlet.place
            until = state.until.get(place, -np.inf)
            if until > since:
                state.left[place] = state.left.get(place, 1.0) * (1 - self.fall) ** (min(year, until) - since)
            elif starts:
                state.until[place] = year + lasts
            left = state.left.get(place, 1.0)
            # Gardens are given up when there is clearly less water, and once more when it stops falling.
            if left <= 1 - self.notice or (left < 1 and until <= year):
                shares[place] = left
                state.left[place] = 1.0
        if not shares:
            return []
        features: list[Feature] = []
        for feature in sees.features:
            if isinstance(feature, Outlet) and feature.place in shares:
                feature = Outlet(feature.place, feature.flow * shares[feature.place])
            elif isinstance(feature, Channel) and feature.outlet in shares:
                feature = weakened(feature, shares[feature.outlet], sees)
            features.append(feature)
        return [GroundChange(sees, replace(sees, features=tuple(features)), MultiPolygon())]


def weakened(channel: Channel, share: float, ground: Ground) -> Channel:
    """The same channel with a share of its water. It keeps that share of its gardens, those nearest to its
    outlet, and its tail moves up to the last of them."""
    rows, columns = np.nonzero(ground.cells_in(channel.garden))
    places = ground.places_of((rows, columns))
    along = np.asarray(shapely.line_locate_point(channel.line, shapely.points(places)))
    kept = np.argsort(along, kind="stable")[: round(len(along) * share)]
    marks = np.zeros(ground.elevation.shape, bool)
    marks[rows[kept], columns[kept]] = True
    tail = float(along[kept].max()) if len(kept) else 0
    line = cut_at(channel.line, max(tail, min(channel.line.length, ground.cell)))
    return Channel(line=line, flow=channel.flow * share, garden=outline_of(marks, ground.cell))


class Drifting:
    """What `SandComes` remembers: from which edge the sand comes, and how far in it lies."""

    def __init__(self, side: Side, front: float) -> None:
        self.side: Side = side
        self.front = front


class SandComes(Process[Ground]):
    """Sand drifts in from the open desert on one side and lies where nothing holds it. A garden holds it off;
    where gardens died, it comes. What stands under a drift may be buried.

    At Dunhuang the desert has reached the edge of the town; at Mhamid dunes cover houses left by people who
    moved away (the research: documented, and weak). How fast it comes is disputed (1.2 to 150 m a year, both
    weak); these numbers are guesses for times before overgrazing.
    """

    name: str = "sand_comes"
    title: str = "the sand"
    because: str = "Sand drifted in and lies here"
    gained: str = "Drifted sand"

    each_year: float = param(guess(0.02), "a year", "how often a drift of sand comes", least=0, most=1)
    speed: float = param(
        guess(0.5), "m a year", "how fast the edge of the sand moves in from its side", least=0
    )
    first: float = param(guess(40.0), "m", "how far in from its side the sand lies at first", least=0)
    size: tuple[float, float] = param(
        guess((35.0, 80.0)), "m", "from the middle of a drift to its edge, least and most", least=1
    )
    depth: float = param(guess(1.5), "m", "how deep a drift lies on its highest ground", least=0)
    held: float = param(guess(10.0), "m", "how far round a garden the sand is held off", least=0)
    buries: float = param(
        guess(0.5), "share", "the chance that what stands under a drift is lost", least=0, most=1
    )

    def begin(self, sees: Ground, rng: np.random.Generator) -> Drifting:
        """From one of the low edges: there is no sand on the higher ground."""
        edges: dict[Side, Numbers] = {
            "north": sees.elevation[0],
            "south": sees.elevation[-1],
            "west": sees.elevation[:, 0],
            "east": sees.elevation[:, -1],
        }
        low: list[Side] = [
            side for side in SIDES if float(np.mean(edges[side])) <= float(np.mean(sees.elevation))
        ]
        return Drifting(low[int(rng.integers(len(low)))], self.first)

    def step(self, state: Drifting, sees: Ground, clock: Clock, rng: np.random.Generator) -> list[Effect]:
        state.front += self.speed * clock.passed / clock.dates_per_year
        # All is drawn each turn, so that the draws do not hang on what came before.
        comes = happens(rng, clock, self.each_year)
        along, inwards, radius = rng.random(), rng.random(), rng.uniform(*self.size)
        if not comes:
            return []
        frame = frame_of(state.side, MapSize(width=sees.width, height=sees.height, cell=sees.cell))
        middle = frame.place(min(inwards * state.front, frame.depth), along * frame.length)
        gardens = [piece for channel in sees.features_of(Channel) for piece in channel.garden.geoms]
        held = shapely.buffer(MultiPolygon(gardens), self.held) if gardens else MultiPolygon()
        drift = polygons_of(Point(middle).buffer(radius).intersection(sees.outline).difference(held))
        under = sees.cells_in(drift)
        if drift.is_empty or not under.any():
            return []
        moved = sees.raise_(drift, to=float(sees.elevation[under].max()) + self.depth, wet=False)
        return [moved, Harm(np.where(under, self.buries, 0.0))]


# ---- The site


class Oasis(Site):
    """All of it together. `oasis`, below, is the one in use."""

    provides = (FLOW, CHANNEL)

    high_side: Side | None = None
    """Where the higher ground is. None: drawn from the seed."""
    water_level: float = param(
        guess(-6.0), "m", "where open water would stand. There is none: this lies below all the ground"
    )

    plain: Plain = Plain()
    wadi: Wadi = Wadi()
    rock: Rock = Rock()
    cover: Cover = Cover()
    outlets: Outlets = Outlets()
    channels: Channels = Channels()

    def make_ground(self, seed: int, size: MapSize) -> Ground:
        side_rng = self.rng(seed, "side")
        drawn_side = SIDES[int(side_rng.integers(4))]
        frame = frame_of(self.high_side or drawn_side, size)

        height, beyond = self.plain.draw(self.rng(seed, "plain"), size, frame)
        bed_line = self.wadi.draw(self.rng(seed, "wadi"), frame)
        to_bed = np.full(height.shape, np.inf)
        bed: Marks = np.zeros(height.shape, bool)
        if bed_line is not None:
            easts, souths = cell_centres(size.rows, size.columns, size.cell)
            to_bed = np.asarray(shapely.distance(shapely.points(easts, souths), bed_line))
            width = self.rng(seed, "wadi width").uniform(*self.wadi.width)
            height, bed = self.wadi.cut(height, beyond, to_bed, width)
        elevation = height - height.min()

        outlets = self.outlets.draw(self.rng(seed, "outlets"), frame, beyond, to_bed, size)
        wet, rock = bed, self.rock.draw(beyond, bed)
        roughness = self.cover.draw_roughness(self.rng(seed, "cover"), size, beyond)

        def ground_with(features: tuple[Feature, ...]) -> Ground:
            return Ground(
                cell=size.cell,
                elevation=elevation,
                water=np.zeros(elevation.shape, bool),
                water_outline=MultiPolygon(),
                wet=wet,
                rock=rock,
                roughness=roughness,
                wood=np.full(elevation.shape, -1.0),
                layers=self.rock.layers,
                water_level=self.water_level,
                going=Going(),
                features=features,
            )

        # The channels run over the ground as it is, so it is made first without them.
        bare = ground_with(tuple(outlets))
        rngs = [self.rng(seed, f"channels {number}") for number in range(len(outlets))]
        channels = self.channels.draw(bare, outlets, rngs)
        return ground_with((*outlets, *channels))

    def own_fields(self) -> tuple[Field, ...]:
        return (Upstream(), DrawnWater(), Garden())

    def start(self, ground: Ground) -> Place | None:
        """At the outlet that gives the most: all who come want water. None if no place would do for one."""
        outlets = ground.features_of(Outlet)
        return max(outlets, key=lambda outlet: outlet.flow).place if outlets else None


def oasis(*, high_side: Side | None = None) -> Oasis:
    """A qanat oasis on a dry plain, as in the Sahara or in Iran. Its water may weaken, and sand comes."""
    return Oasis(name="oasis", climate="dry", high_side=high_side, processes=(WaterWeakens(), SandComes()))
