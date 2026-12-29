"""The kinds of record in a town.

`Saved` is in the saved file, and `Working` is not. What every kind has is in `townkit.kernel.records.Record`.
"""

from dataclasses import field
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray
from shapely import LineString, Point, Polygon

from townkit.kernel.records import Link, Record, Saved, Working, record
from townkit.model.fields import Emits

from .centres import HEART, CentreKind
from .frame import Frame, Place

# How far a saved shape may be off, in metres.
OUTLINE = 0.08
LINE = 0.25
LAND = 0.5

type Cells = NDArray[np.intp]
"""Cells of the maps, one to a line, each as its row and its column."""


class Vacancy(NamedTuple):
    """Years in which nobody lived there. `until` is None while it lasts."""

    since: int
    until: int | None


class GradeChange(NamedTuple):
    """From a year on, a street has this grade. 0 is a lane, and a higher grade is a wider street."""

    since: int
    grade: int


class Stall(NamedTuple):
    """A place for one small shop, on what holds it: a market or a compound. See `shops.py`."""

    outline: Polygon
    front: Place
    """Where it opens: on the street, or on the yard."""
    street: int
    """The id of the street it is read from."""
    shop: int | None = None
    """The id of the last shop built on it. It stands empty if that has ended, or there was none."""


class Draw(NamedTuple):
    """How many more households would live in the town because something stands there: the old `attract`."""

    households: float
    per_year: float
    """How many of them come in a year, from the year it was finished."""


class TrafficCount(NamedTuple):
    """How many used a street in a year."""

    year: int
    volume: float


# ---- Streets and houses


@record("road", detail=LINE)
class Road(Record[LineString]):
    title: Saved[str | None] = None
    grade: Saved[list[GradeChange]] = field(default_factory=list[GradeChange])
    traffic: Saved[list[TrafficCount]] = field(default_factory=list[TrafficCount], metadata={"key": "hist"})
    """Its traffic in some of the years, for the saved file: see `walking.count_traffic`. That of today is a
    view, `Walking.traffic`."""
    through: Saved[float] = 0.0
    """Travellers between places outside who came this way when they last wore it. 0 for a street of the town
    only. How many come today follows from `passing`: see `comers.travellers_on`."""
    closed: Saved[int] = 0
    """How many dead ends deep. 0 for a street that is open at both ends."""
    ring: Saved[bool] = False
    """On the line of a wall that is gone."""
    planned: Saved[bool] = False
    """Laid out as part of a plan."""
    old: Saved[bool] = False
    """On the line of a street of an earlier people."""

    passing: Working[dict[tuple[int, int], float]] = field(default_factory=dict[tuple[int, int], float])
    """Who among the travellers comes this way: the ids of the two `Comers` between whose places they go, and
    the pull between these."""
    setback: Working[float | None] = None
    """Metres from its middle to the front of a plot along it, if not as far as the plot form says: along a
    narrow lane, as whoever laid it out says."""
    keep: Working[float | None] = None
    """Metres from its middle that no plot may reach, if not as far as the plot form says."""
    draws: Working[Draw | None] = None
    """How many more households come to live in the town because it was laid, as a ring street."""
    frontage: Working[bool] = True
    """Whether plots may be laid out along it. Not along a quay where nobody may build."""


@record("plot", detail=OUTLINE)
class Plot(Record[Polygon]):
    road: Saved[Link]
    """The street it faces. This is an address, and changes when that street is replaced."""
    trade: Saved[str | None] = None
    empty: Saved[list[Vacancy]] = field(default_factory=list[Vacancy])
    """Do not set this or `trade` by hand: `households.move_in` and `leave` do."""
    people: Saved[int] = 0
    """Which people laid it out. 0 is the first."""

    frame: Working[Frame]
    cells: Working[Cells | None] = None
    """The cells of the maps under it."""

    @property
    def is_lived_on(self) -> bool:
        """Whether somebody lives there now, or works there. Who it is, `households.dweller_of` knows."""
        return not self.empty or self.empty[-1].until is not None


@record("building", detail=OUTLINE)
class Building(Record[Polygon]):
    plot: Saved[Link]
    """What it stands on: a plot, a compound or a landmark."""
    material: Saved[str]
    use: Saved[str]
    floors: Saved[int]
    trade: Saved[str | None] = None
    shop: Saved[str | None] = None
    """What it sells, if it is a small shop."""
    door: Saved[Place | None] = None
    spans: Saved[bool] = False
    """A room over a lane."""
    empty: Saved[list[Vacancy]] = field(default_factory=list[Vacancy])
    people: Saved[int] = 0
    """Which people built it. 0 is the first."""

    walls_since: Working[int | None] = None
    """The year its walls went up, if they were those of another building before."""
    outbuilding: Working[bool] = False
    """Part of the house on its plot, such as a workshop in the yard or a room over the lane. It falls with
    the house, and wear does not see it by itself."""
    gave_way: Working[str | None] = None
    """If a blow brought it down, such as a fire: the weakness of the materials that gave way first in it
    (`burns`), or "" if none did. None if no blow did. Whoever builds again there shuns those materials."""

    @property
    def built_in(self) -> int:
        """The year its walls went up. They may be older than the use they are put to."""
        return self.start if self.walls_since is None else self.walls_since


# ---- The heart, compounds and landmarks


@record("heart")
class Heart(Record[Point]):
    """The one place that everybody walks to. It is there before there is a market.

    When it moves, another replaces it.
    """

    centre_of: Working[tuple[CentreKind, ...]] = (HEART,)


@record("compound", detail=OUTLINE)
class Compound(Record[Polygon]):
    title: Saved[str]
    road: Saved[Link]
    ground: Saved[str | None] = None
    """What covers the yard, if not earth."""
    people: Saved[int] = 0

    centre_of: Working[tuple[CentreKind, ...]] = ()
    """What people come here for, such as to pray. Whoever founds it says so."""
    apart: Working[float] = 0.0
    """Metres from its middle within which nobody cuts a lane, as round a castle. Whoever founds it says."""
    emits: Working[tuple[Emits, ...]] = ()
    """What it gives off, each a field for others to weigh, such as the nearness of a church. Whoever founds
    it says."""
    stalls: Working[tuple[Stall, ...]] = ()
    """Places for small shops in its yard, which it lets."""


@record("", detail=OUTLINE)
class Landmark(Record[Polygon]):
    """What halls and markets share. It is not a kind by itself."""

    title: Saved[str]

    centre_of: Working[tuple[CentreKind, ...]] = ()
    """What people come here for, such as to trade. Whoever makes it says so."""
    apart: Working[float] = 0.0
    """Metres from its middle within which nobody cuts a lane. Whoever makes it says so."""
    stalls: Working[tuple[Stall, ...]] = ()
    """Places for small shops, which it lets, as along a market street."""
    ways: Working[tuple[int, ...]] = ()
    """The ids of the streets laid to reach it, such as the way up to a hall. Kept while it stands."""
    draws: Working[Draw | None] = None
    """How many more households come to live in the town because it stands. Whoever makes it says so."""


@record("hall", detail=OUTLINE)
class Hall(Landmark):
    pass


@record("market", detail=OUTLINE)
class Market(Landmark):
    pass


# ---- Walls, and other great works


@record("wall", detail=LINE)
class Wall(Record[LineString]):
    """A stretch of a town wall. It may stop short of the water."""

    title: Saved[str]
    material: Saved[str]

    keep: Working[float | None] = None
    """Metres from its line where no plot may reach, if not as far as the plot form says."""
    encloses: Working[Polygon | None] = None
    """The ground the whole wall goes round, the same for all its stretches."""
    postern: Working[str] = "Postern"
    """What a small gate through it is called, whoever opens one."""


@record("gate")
class Gate(Record[Point]):
    title: Saved[str]


@record("postern")
class Postern(Gate):
    """A small gate. Whoever asks for gates gets posterns too."""


@record("bridge", detail=LINE)
class Bridge(Record[LineString]):
    title: Saved[str]

    traffic: Working[float] = 1.0
    """What it multiplies those by who go over it between places outside, next to the ford."""
    draws: Working[Draw | None] = None
    """How many more households come to live in the town because it stands."""


@record("quay", detail=LINE)
class Quay(Record[LineString]):
    title: Saved[str]

    draws: Working[Draw | None] = None
    """How many more households come to live in the town because it serves. Whoever builds it says so."""


# ---- Land and water that change


@record("sea", detail=LAND)
class Sea(Record[Polygon]):
    title: Saved[str]


@record("ground", detail=LAND)
class NewGround(Record[Polygon]):
    """Ground that was not there before."""

    title: Saved[str]
    dry: Saved[int | None] = None
    """The year it is dry enough to use. Until then it is marsh. None if it was dry from the start."""


@record("lost", detail=LAND)
class LostGround(Record[Polygon]):
    """Ground that is no more. It ends in the year it was lost."""

    title: Saved[str]


# ---- What is left behind


@record("damage", detail=OUTLINE)
class Damage(Record[Polygon]):
    """Where a fire or an earthquake struck. It ends when the scar has gone."""

    title: Saved[str]


@record("trace", detail=LINE)
class Trace(Record[LineString]):
    """The line of a street that nobody lives on any more."""

    title: Saved[str]
    lasts_until: Working[float | None] = None


@record("ruin", detail=OUTLINE)
class Ruin(Record[Polygon]):
    """What is left of a building."""

    title: Saved[str]
    material: Saved[str]
    lasts_until: Working[float | None] = None


@record("oldwall", detail=LINE)
class OldWall(Record[LineString]):
    """A stretch of wall that nobody keeps up."""

    title: Saved[str]
    material: Saved[str]
    lasts_until: Working[float | None] = None
