"""Sites: what a kind of land must say of itself, so that anything can be grown on it.

    class Valley(Site):
        provides = (CROSSING, FLOW)
        width: float = param(guess(24), "m", "how wide the river is", least=1)

        def make_ground(self, seed: int, size: MapSize) -> Ground: ...
        def start(self, ground: Ground) -> Place | None: ...

    valley = Valley(name="the green valley", climate="green", water_name="the river")
    valley.has(FLOW)                            # before there is a ground: for an `if` in a pack
    land = valley.make(seed=3, size=MapSize(width=1500, height=1100, cell=5))

A `Site` holds what is the same for every seed. A `Land` is what it makes for one.

**A new site must give** a name, a climate, `make_ground` and `start`. If its ground has features, it lists
their capabilities in `provides`. If it has open water, it names it. **It may give** `ways_in`, if some come
by water, `own_fields`, if places can be weighed by something that only this kind of land has, and
`processes`, if nature does something there. Its own numbers are parameters. All that is special at one place
is a feature of the ground.

A site says where people can come in and what is there. It never says who comes, how many, or what they build.
"""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from typing import ClassVar, Literal

import numpy as np
from shapely import Point

from townkit.kernel.capabilities import Capability, Contract
from townkit.kernel.chance import Chance
from townkit.kernel.params import Parameters, guess, param

from .features import Crossing
from .field import Field
from .ground import Ground
from .maps import Numbers, Place
from .process import Process

type Climate = Literal["green", "dry"]

WATERWAY = Capability("way.water", "a way in by boat, from off the map")

RIM = 20.0
"""Metres. A way in is no further than this from the edge of the map."""


class MapSize(Parameters):
    """How large a map is, and how finely it is looked at."""

    width: float = param(1500.0, "m", "from west to east", least=0)
    height: float = param(1100.0, "m", "from north to south", least=0)
    cell: float = param(5.0, "m", "the side of the squares in which the land is looked at", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        for name, metres in (("width", self.width), ("height", self.height)):
            if not (self.cell > 0 and metres >= 2 * self.cell and metres % self.cell == 0):
                raise ValueError(
                    f"the {name} of the map, {metres} m, must be 2 or more whole cells of {self.cell} m"
                )

    @property
    def rows(self) -> int:
        return round(self.height / self.cell)

    @property
    def columns(self) -> int:
        return round(self.width / self.cell)


@dataclass(frozen=True)
class WayIn:
    """Where people can come onto the map from outside. Which places lie beyond it, what they are called and
    how much comes from there is for the culture and the context to say."""

    place: Place
    """At the edge of the map, on ground or out on the water."""
    by: Literal["land", "water"]


@dataclass(frozen=True, eq=False)
class Land:
    """What a site made for one seed. The world takes the ground. Whoever sets a world up keeps the rest."""

    ground: Ground
    """The first ground, with its features. The saved file shows this one, whatever moved later."""
    start: Place
    """What draws people here: a crossing, a landing, a spring. The first centre is sought round it, and what
    comes by water goes on by land from here. It may be in the water of a crossing: nothing stands on it."""
    ways_in: tuple[WayIn, ...]
    """One or more. The first tracks run between them, and a context lets its routes come in by them."""
    water_name: str = ""
    """What people call the water: the site's `water_name`."""


class WaysByLand(Parameters):
    """Finds ways in by land: the lowest places along the edge, by turns on each side of the crossings."""

    count: int = param(guess(4), "count", "how many there are, if there is room", least=0)
    apart: float = param(guess(420.0), "m", "how far each is from the others, or more", least=0)
    from_water: float = param(guess(47.0), "m", "how far each is from open water, or more", least=0)
    luck: float = param(
        guess(40.0), "m", "how much higher than another a place may be and still win", least=0
    )
    from_edge: float = param(guess(8.0), "m", "how far inside the map they lie", least=0, most=RIM)
    from_corner: float = param(guess(60.0), "m", "how far each is from the corners of the map", least=0)
    step: float = param(guess(20.0), "m", "how far apart the places are that are looked at", least=1)

    def find(self, ground: Ground, start: Place, rng: np.random.Generator) -> list[WayIn]:
        """Fewer than `count` if there is no room, and none if no ground that one can reach meets the edge."""
        places = self._along_edge(ground)
        places = places[ground.distance_to_water[ground.cells_at(places)] > self.from_water]
        cells = ground.cells_at(places)
        sides = reached_regions(ground, start)
        found: list[WayIn] = []
        for turn in range(self.count if sides else 0):
            free = ground.regions[cells] == sides[turn % len(sides)]
            for other in found:
                free &= np.hypot(*(places - other.place).T) > self.apart
            if not free.any():
                continue
            heights = ground.elevation[cells][free] + self.luck * rng.random(int(free.sum()))
            east, south = places[free][np.argmin(heights)]
            found.append(WayIn((float(east), float(south)), "land"))
        return found

    def _along_edge(self, ground: Ground) -> Numbers:
        """Places along the west and the east edge, and then along the north and the south."""
        easts = np.arange(self.from_corner, ground.width - self.from_corner + 1, self.step)
        souths = np.arange(self.from_corner, ground.height - self.from_corner + 1, self.step)
        west_and_east = [(x, y) for x in (self.from_edge, ground.width - self.from_edge) for y in souths]
        north_and_south = [(x, y) for y in (self.from_edge, ground.height - self.from_edge) for x in easts]
        return np.array(west_and_east + north_and_south, float).reshape(-1, 2)


class Site(Parameters, ABC):
    """The base of all sites. Whatever is used of a site is here, or in the `Land` that it makes."""

    name: str
    """What a refusal calls it."""
    climate: Climate
    """For the `if` of a culture (what it builds with, what it plants), and for the colours of the viewer."""
    water_name: str = ""
    """What people call the water, as in "the river". For the saved file and the records of a sea. A site with
    open water needs it."""
    by_land: WaysByLand = WaysByLand()
    """How `ways_in` finds the ways by land."""
    processes: tuple[Process[Ground], ...] = ()
    """What nature does here, such as a sea that takes land. It is a description, and what a process remembers
    is made anew for each run. So one site serves many towns, and a scenario can give it others."""
    provides: ClassVar[tuple[Capability, ...]] = ()
    """What there is on every ground it makes, whatever the seed: the capabilities of its features, and
    `WATERWAY` if one can come by water."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.name.strip():
            raise ValueError(f"a site of the class {type(self).__name__} needs a name")
        self.contract  # noqa: B018  It refuses what is no capability.

    def __str__(self) -> str:
        return f"the site '{self.name}'"

    # ---- What a new site gives

    @abstractmethod
    def make_ground(self, seed: int, size: MapSize) -> Ground:
        """The ground for one seed, with its features. The same seed always gives the same ground."""

    @abstractmethod
    def start(self, ground: Ground) -> Place | None:
        """The one place that draws people here, or None if this ground has none, which is then refused."""

    def ways_in(self, ground: Ground, start: Place, seed: int) -> Sequence[WayIn]:
        """Where people can come in. By land only, unless a site adds others to these."""
        return self.by_land.find(ground, start, self.rng(seed, "ways in"))

    def own_fields(self) -> Sequence[Field]:
        """What can be weighed only on this kind of land, such as how near a landing is. None, for most.

        What any land with a certain feature has, such as `flow.below`, is not listed here.
        """
        return ()

    # ---- What it can ask, and what others ask of it

    def rng(self, seed: int, purpose: str) -> np.random.Generator:
        """Random draws for one purpose, such as "hills". They start anew each time, so ask once for each.

        They go by the class and not by the name: two sites of one class differ only by their numbers.
        """
        return Chance(seed).rng(f"the site {type(self).__name__}", purpose)

    @property
    def contract(self) -> Contract:
        """For `check_contracts`, which holds what others need against it before a ground is made."""
        return Contract(str(self), provides=self.provides)

    def has(self, capability: Capability) -> bool:
        """For the `if` of a pack: `if site.has(FLOW)`."""
        return self.contract.has(capability)

    def make(self, seed: int, size: MapSize) -> Land:
        """The land for one seed. Refuses, with the reason, one on which nothing could begin."""
        whose = f"{self}, seed {seed}"
        ground = self.make_ground(seed, size)
        if (ground.rows, ground.columns, ground.cell) != (size.rows, size.columns, size.cell):
            raise ValueError(f"{whose}: it was asked for {size}, and made {ground!r}")
        if ground.water.any() and not self.water_name.strip():
            raise ValueError(f"{whose}: it has open water, which needs a `water_name`, such as 'the river'")
        start = self.start(ground)
        if start is None:
            raise ValueError(f"{whose}: it found no place to start")
        if fault := fault_of_start(ground, start):
            raise ValueError(f"{whose}: the start at {start} {fault}")
        ways = tuple(self.ways_in(ground, start, seed))
        if not ways:
            raise ValueError(f"{whose}: there is no way in, by land or by water")
        for way in ways:
            if fault := fault_of_way(ground, way):
                raise ValueError(f"{whose}: the way in by {way.by} at {way.place} {fault}")
        self._check_promises(whose, ground, ways)
        return Land(ground, start, ways, self.water_name)

    def _check_promises(self, whose: str, ground: Ground, ways: tuple[WayIn, ...]) -> None:
        """What is there and what was said must be the same, or `has` gives a wrong answer."""
        by_water = any(way.by == "water" for way in ways)
        there = (*ground.provides, WATERWAY) if by_water else ground.provides
        broken = [str(one) for one in self.provides if one not in there]
        if broken:
            raise ValueError(f"{whose}: it promises {', '.join(broken)}, and the ground it made has none")
        unsaid = [str(one) for one in there if one not in self.provides]
        if unsaid:
            raise ValueError(f"{whose}: it has {', '.join(unsaid)}, which is not in its `provides`")


# ---- What makes no sense


def fault_of_start(ground: Ground, start: Place) -> str:
    """What is wrong with a place to start, or nothing."""
    if not ground.outline.covers(Point(start)):
        return "is off the map"
    if not reached_regions(ground, start):
        return "is in open water, and in no crossing"
    return ""


def fault_of_way(ground: Ground, way: WayIn) -> str:
    """What is wrong with a way in, or nothing."""
    place = Point(way.place)
    if not ground.outline.covers(place):
        return "is off the map"
    inside = ground.outline.exterior.distance(place)
    if inside > RIM:
        return f"is {inside:.0f} m inside the map. A way in is within {RIM:g} m of its edge"
    in_water = ground.water[ground.cell_at(way.place)]
    if way.by == "land" and in_water:
        return "is in open water"
    if way.by == "water" and not in_water:
        return "is on dry ground"
    return ""


def reached_regions(ground: Ground, start: Place) -> list[int]:
    """The regions one can get to from a place, on foot and by crossings, the largest first.

    None if the place is in open water. In the water of a crossing, one gets to its banks.
    """
    banks: list[set[int]] = []
    reached = {int(ground.regions[ground.cell_at(start)])} - {0}
    for crossing in ground.features_of(Crossing):
        # A cell further on, for the cell under the end of the line may still count as water.
        ends = crossing.line_beyond(crossing.approach + ground.cell).coords
        sides = {int(ground.regions[ground.cell_at((east, south))]) for east, south in ends} - {0}
        banks.append(sides)
        if not reached and crossing.area.covers(Point(start)):
            reached = set(sides)
    # A bank may lead on to another crossing, so look again for as long as more is reached.
    while more := set[int]().union(*(sides for sides in banks if sides & reached)) - reached:
        reached |= more
    return sorted(reached)
