"""A house with no street in reach wants a way out. It is the first of the wants that are always there.

    households.way_out()                            # the aim, which `Households.every_aim` gives every people

**Who wants what.** A household whose plot has no street within `reach` that leads out of the town: along
other streets, or over a market place, to the edge of the map (`cut_off`). Whoever cut it off: a lane given
up, a street lost to the river, a road that travellers left. Nobody has to call for it, and no pack can
leave it out: every people's households want it, in the words and with the numbers of `WAY_OUT`.
**Among which options.** Each household that lacks it has one: a way from its street, if one is left near the
house, or else from its plot, to the nearest street that leads out.
**How.** The cheapest way over the ground, round houses and yards, is laid as a street, and plots in its way
are cut back, as for a lane. A plot whose street is gone faces the new one. If no way can be laid, the
household leaves the town, and the plot stands empty.

This is the old generator's `join`, `lay` and `link` (`rivertown/losses.py`, `town.py`), which "households
together" laid after a loss, and its `give_up` of a house with no street within `REACH` (14 m). The old one
was asked only by `losses.py`, so a lane that was given up for another reason left houses with no way out
(the faults `emptied`, `rerouted` and `abandoned` in `tests/known.py`). Here it is asked every turn, whatever
the cause. The rule `ways_out` of `tests/rules.py` asks the same of a saved town, with the same numbers.
"""

from collections.abc import Collection, Iterable, Sequence
from typing import ClassVar

import numpy as np
import shapely
from shapely import LineString, Point
from shapely.geometry.base import BaseGeometry
from shapely.ops import nearest_points

from townkit.ground.ground import Ground
from townkit.ground.maps import Cells, Place
from townkit.ground.raster import ways_from
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.store import stands_in
from townkit.kernel.views import view
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.projects import Case, Chosen, Options
from townkit.model.works import works_that_keep

from .households import Household, dweller_of, leave
from .kinds import Building, Compound, Hall, Market, Plot, Road
from .lay_way import GONE_ROUND, LaysWay, whole
from .plot_form import Lot, same_objects
from .road_net import point_on, smooth_line

TOUCH = 1.0
"""Metres. Two streets this near each other meet, as the rule `ways_out` has it."""
EDGE = 8.0
"""Metres. A street this near the edge of the map leads out of it, as the rule `ways_out` has it."""
REACH = 14.0
"""Metres from a plot to the street that serves it: the old `REACH`, and the rule's `FRONT`."""

type Yard = Compound | Hall
"""What nobody may walk over, so that a street must reach it."""


# ---- Which streets lead out


def leading_out(roads: Sequence[Road], markets: Sequence[Market], ground: Ground) -> frozenset[int]:
    """The ids of the streets and market places from which one can walk out of the town along the others."""
    things: list[Road | Market] = [*roads, *markets]
    if not things:
        return frozenset()
    shapes = [thing.geom for thing in things]
    tree = shapely.STRtree(shapes)
    first, second = tree.query(shapes, predicate="dwithin", distance=TOUCH)
    groups = list(range(len(things)))

    def group_of(number: int) -> int:
        while groups[number] != number:
            groups[number] = groups[groups[number]]
            number = groups[number]
        return number

    for one, other in zip(first.tolist(), second.tolist(), strict=True):
        groups[group_of(one)] = group_of(other)
    rim = ground.outline.exterior
    out = {group_of(number) for number, road in enumerate(roads) if road.geom.distance(rim) < EDGE}
    return frozenset(thing.id for number, thing in enumerate(things) if group_of(number) in out)


@view(depends=(Road, Market), ground=True)
def led_out(ask: Ask) -> frozenset[int]:
    """The ids of the streets and market places that lead out of the town, as they are now."""
    return leading_out(ask.standing(Road), ask.standing(Market), ask.ground(Ground))


def without_way(ask: Ask, out: Collection[int], reach: float, served: "Served | None" = None) -> list[Plot]:
    """The plots that somebody lives on and that have no street within `reach` among those of `out`.
    `served` keeps what was found from one time to the next."""
    lived = [plot for plot in ask.standing(Plot) if plot.is_lived_on]
    ways = [thing.geom for kind in (Road, Market) for thing in ask.standing(kind) if thing.id in out]
    if not lived:
        return []
    if not ways:
        return lived
    near = (served or Served()).near([plot.geom for plot in lived], ways, reach)
    return [plot for plot, has_one in zip(lived, near, strict=True) if not has_one]


class Served:
    """Whether each plot has one of some ways within reach, as it was last found. It is asked in every turn,
    and most plots and ways are the same as the time before: a plot is the same if its shape is the same
    object, and so are the ways, in the same order. When the ways or the reach change, all is found again."""

    MOST: ClassVar[int] = 50_000
    """At most so many plots are kept, so that towns grown one after another do not fill the memory."""

    def __init__(self) -> None:
        self._ways: tuple[BaseGeometry, ...] = ()
        self._reach = -1.0
        self._tree: shapely.STRtree | None = None
        self._plots: dict[int, tuple[BaseGeometry, bool]] = {}

    def near(self, plots: Sequence[BaseGeometry], ways: Sequence[BaseGeometry], reach: float) -> list[bool]:
        """For each plot, whether a way lies within `reach` of it."""
        if self._tree is None or reach != self._reach or not same_objects(self._ways, ways):
            self._ways, self._reach, self._tree = tuple(ways), reach, shapely.STRtree(ways)
            self._plots = {}
        kept = [self._plots.get(id(shape)) for shape in plots]
        found = [one[1] if one and one[0] is shape else None for one, shape in zip(kept, plots, strict=True)]
        new = [number for number, one in enumerate(found) if one is None]
        if new:
            near, _ = self._tree.query([plots[one] for one in new], predicate="dwithin", distance=reach)
            within = set(near.tolist())
            if len(self._plots) >= self.MOST:
                self._plots = {}
            for place, number in enumerate(new):
                found[number] = place in within
                self._plots[id(plots[number])] = (plots[number], place in within)
        return [bool(one) for one in found]


SERVED = Served()
"""What `cut_off` found the last time."""
FREE = Served()
"""What `reached` found the last time."""


def reached[Free: Lot | Plot](ask: Ask, some: Iterable[Free], reach: float = REACH) -> list[Free]:
    """Those of some free lots or empty plots from which one can walk out of the town: a lot whose street
    leads out, a plot with a street within `reach` that does. All, if no street leads out at all, as in a
    small world made by hand."""
    out = ask.view(led_out)
    if not out:
        return list(some)
    lots = [one for one in some if not isinstance(one, Lot) or one.street in out]
    plots = [one for one in lots if isinstance(one, Plot)]
    if not plots:
        return lots
    ways = [thing.geom for kind in (Road, Market) for thing in ask.standing(kind) if thing.id in out]
    near = FREE.near([plot.geom for plot in plots], ways, reach)
    cut = {plot.id for plot, has_one in zip(plots, near, strict=True) if not has_one}
    return [one for one in lots if not isinstance(one, Plot) or one.id not in cut]


def cut_off(ask: Ask, reach: float = REACH) -> list[Plot]:
    """The plots that somebody lives on and from which no street leads out of the town."""
    return without_way(ask, ask.view(led_out), reach, SERVED)


def yards_without_way(ask: Ask, out: Collection[int], reach: float) -> list[Yard]:
    """The yards and halls on which something is built and that have no street within `reach` among those of
    `out`. A market is open ground, which one may walk over, and is a way itself."""
    built = {house.plot for house in ask.standing(Building)}
    yards = [yard for kind in GONE_ROUND for yard in ask.standing(kind) if yard.id in built]
    ways = [thing.geom for kind in (Road, Market) for thing in ask.standing(kind) if thing.id in out]
    if not yards or not ways:
        return yards
    near, _ = shapely.STRtree(ways).query([yard.geom for yard in yards], predicate="dwithin", distance=reach)
    within = set(near.tolist())
    return [yard for number, yard in enumerate(yards) if number not in within]


def yards_cut_off(ask: Ask, reach: float = REACH) -> list[Yard]:
    """The yards and halls on which something is built and from which no street leads out of the town."""
    if not ask.view(led_out):
        return []
    return yards_without_way(ask, ask.view(led_out), reach)


def would_cut_off(ask: Ask, road: Road, reach: float = REACH) -> bool:
    """Whether some house, yard or hall, or some other street, that has a way out now would have none without
    this street. A street that nobody lives on yet, such as a dead end just laid, is not left hanging."""
    roads = [one for one in ask.standing(Road) if one.id != road.id]
    out = leading_out(roads, ask.standing(Market), ask.ground(Ground))
    if not ask.view(led_out) - {road.id} <= out:
        return True
    if len(without_way(ask, out, reach)) > len(cut_off(ask, reach)):
        return True
    # Only a yard that the street comes near could hang on it.
    if not any(ask.near(kind, road.geom, reach) for kind in GONE_ROUND):
        return False
    return len(yards_without_way(ask, out, reach)) > len(yards_cut_off(ask, reach))


# ---- The want


class NoWayOut(Cause):
    """Households whose plot has no street in reach that leads out of the town. Each lacks a whole way."""

    reach: float = param(guess(REACH), "m", "from a plot, how near a street that leads out must be", least=0)

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        """Nobody, if no street leads out of the town at all: then there is nothing to lay a way to."""
        if not eyes.ask.view(led_out):
            return Lack(0)
        members = [
            one
            for plot in cut_off(eyes.ask, self.reach)
            if (one := dweller_of(eyes.ask, plot)) and actor.id in one.belongs_to
        ]
        return Lack(1 if members else 0, tuple(sorted(members, key=lambda one: one.id)))

    def __str__(self) -> str:
        return "a house has no street in reach that leads out of the town"


class YardCutOff(Cause):
    """Yards and halls on which something is built, and that have no street in reach that leads out of the
    town. Each is a way to be laid."""

    reach: float = param(guess(REACH), "m", "from a yard, how near a street that leads out must be", least=0)

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        yards = yards_cut_off(eyes.ask, self.reach)
        return Lack(1 if yards else 0, times=len(yards))

    def __str__(self) -> str:
        return "a yard or a hall has no street in reach that leads out of the town"


# ---- The project


class LaysWayOut[Cut: Plot | Compound | Hall](LaysWay[Cut]):
    """A way from something that is cut off to the nearest street that leads out of the town.

    The numbers that have a default are those of the old generator, or of a lane where it had none."""

    seldom_set: ClassVar[tuple[str, ...]] = (*LaysWay.seldom_set, "reach", "patience")
    """Numbers that `describe` gives on one line, for no pack sets them."""

    left: str
    """Why it was given up, where no way could be laid."""

    reach: float = param(guess(REACH), "m", "from a plot, how near a street that leads out must be", least=0)
    trim: float = param(guess(4.0), "m", "the end of a way nearer the street than this is left out", least=0)
    bend: float = param(guess(10.0), "m", "how far along a way its bends are spread out", least=0)
    patience: float = param(
        guess(1.0), "years", "how long people go on with no way out of a house or a yard", least=0.01
    )

    @property
    def when(self) -> Cause:
        """The cause of the want, with the same `reach`."""
        raise NotImplementedError

    def plan(self, ask: Ask, cut: Cut) -> LineString | str | None:
        """The line of the way, as it would be laid now; or why none can be; or None if the streets meet
        already."""
        ground = ask.ground(Ground)
        out = ask.view(led_out)
        roads = ask.standing(Road)
        leading = [road for road in roads if road.id in out]
        if not leading:
            return "no street leads out of the town"
        start = self.loose_from(roads, out, cut)
        starts = cells_of(ground, start)
        lived = [other.geom for other in ask.standing(Plot) if other.is_lived_on and other.id != cut.id]
        # What it goes round, as `in_the_way` gives it, but for a yard that is cut off itself.
        yards = [one.geom for kind in GONE_ROUND for one in ask.standing(kind) if one.id != cut.id]
        around = yards + [works.geom for works in works_that_keep(ask, ground.outline)]
        # A cell further off, or a way from one cell to the next might clip a corner.
        cost = self.cost(ask, whole(ground), lived, around, ground.cell)
        ways = ways_from(cost, starts, ground.cell)
        ends = cells_of(ground, [road.geom for road in leading])
        nearest = self.nearest(ways, ends, "street that leads out")
        if isinstance(nearest, str):
            return nearest
        places = self.path(ground, ways, (int(ends[0][nearest]), int(ends[1][nearest])), whole(ground))
        corners = self.joined(places, start, leading)
        if corners is None:
            return None
        # Smoothed, a way may cut the corner of a yard that it went round. Then it keeps its corners.
        line = smooth_line(corners, self.bend) if len(corners) > 2 else LineString(corners)
        if any(one.id != cut.id for kind in GONE_ROUND for one in ask.near(kind, line, 0)):
            line = LineString(corners)
        if line.intersects(ground.water_outline):
            return "the way would go through water"
        return line

    def loose_from(self, roads: Sequence[Road], out: Collection[int], cut: Cut) -> list[BaseGeometry]:
        """Where the way begins: the streets that are in reach of what is cut off and those that they meet,
        or its edge if none is."""
        near = [road for road in roads if road.geom.distance(cut.geom) <= self.reach and road.id not in out]
        if not near:
            return [cut.geom.exterior]
        loose = {road.id for road in near}
        while True:
            more = {
                road.id
                for road in roads
                if road.id not in loose
                and road.id not in out
                and any(road.geom.distance(other.geom) <= TOUCH for other in roads if other.id in loose)
            }
            if not more:
                return [road.geom for road in roads if road.id in loose]
            loose |= more

    def joined(
        self, places: list[Place], start: Sequence[BaseGeometry], leading: Sequence[Road]
    ) -> list[Place] | None:
        """The corners of the way: the places, with a point on where it begins and one on the street it ends
        on."""
        begin = min(start, key=lambda shape: shape.distance(Point(places[0])))
        first = nearest_points(begin, Point(places[0]))[0]
        road = min(leading, key=lambda one: one.geom.distance(Point(places[-1])))
        joint = point_on(road.geom, places[-1])
        middle = [
            place
            for place in places[1:-1]
            if joint.distance(Point(place)) > self.trim and first.distance(Point(place)) > self.trim
        ]
        ends = [(first.x, first.y), *middle, (joint.x, joint.y)]
        if Point(ends[0]).distance(Point(ends[-1])) < TOUCH:
            return None
        return ends

    def lay_from(self, tx: Transaction, cut: Cut, line: LineString) -> list[Road]:
        """The way laid. It begins at the edge of what is cut off, which is not cut back."""
        return self.put_down(tx, line, line.buffer(self.cut).difference(cut.geom))

    def sentences(self, key: str) -> dict[str, str]:
        return super().sentences(key) | {f"{key}.left": self.left}


class WayOut(LaysWayOut[Plot]):
    """A way from a house that is cut off to the nearest street that leads out of the town."""

    name: str = "way_out"
    because: str = "Their street no longer led out of the town, so they laid a way to one that did"
    left: str = "No way out could be laid, and they left the town"
    """Why a household left, where no way could be laid."""

    @property
    def when(self) -> NoWayOut:
        """The cause of the want, with the same `reach`."""
        return NoWayOut(reach=self.reach)

    def options(self, case: Case) -> Options[Plot]:
        members = [one for one in case.want.members if isinstance(one, Household)]
        homes = [case.ask.find(Plot, one.home) for one in members if one.home is not None]
        return Options(homes, only_for=[one for one in members if one.home is not None])

    def carry_out(self, tx: Transaction, chosen: Chosen[Plot]) -> None:
        plot = chosen.option
        household = chosen.who
        if not stands_in(plot, tx.ask.year) or dweller_of(tx.ask, plot) is not household:
            tx.give_up("they do not live there any more")
        if plot not in cut_off(tx.ask, self.reach):
            tx.give_up("a way out was laid for others since")
        line = self.plan(tx.ask, plot)
        if line is None:
            tx.give_up("their street meets one that leads out")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        if isinstance(line, str):
            assert isinstance(household, Household)
            leave(tx, household, Reason(f"{key}.left"))
            return
        laid = self.lay_from(tx, plot, line)
        street = tx.ask.find(Road, plot.road) if plot.road else None
        if street is None or not stands_in(street, tx.ask.year):
            tx.change(plot).road = min(laid, key=lambda road: road.geom.distance(plot.geom)).id


class WayToYard(LaysWayOut[Compound | Hall]):
    """A way from a yard or a hall that is cut off to the nearest street that leads out of the town, laid by
    households together, as in the old generator (`losses.streets`). Nobody may walk over a yard, so a street
    must reach it. If none can be laid, it is given up, with what stands in it."""

    name: str = "way_to_yard"
    because: str = "Its street no longer led out of the town, so a way was laid to one that did"
    left: str = "No way to it could be laid, and it was given up"

    @property
    def when(self) -> YardCutOff:
        """The cause of the want, with the same `reach`."""
        return YardCutOff(reach=self.reach)

    def options(self, case: Case) -> Options[Compound | Hall]:
        return Options(yards_cut_off(case.ask, self.reach))

    def carry_out(self, tx: Transaction, chosen: Chosen[Compound | Hall]) -> None:
        yard = chosen.option
        if not stands_in(yard, tx.ask.year):
            tx.give_up("it is gone")
        if yard.id not in {one.id for one in yards_cut_off(tx.ask, self.reach)}:
            tx.give_up("a way to it was laid for others since")
        line = self.plan(tx.ask, yard)
        if line is None:
            tx.give_up("its street meets one that leads out")
        if isinstance(line, str):
            key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
            why = Reason(f"{key}.left")
            for house in tx.ask.standing(Building):
                if house.plot == yard.id:
                    tx.end(house, why)
            tx.end(yard, why)
            return
        laid = self.lay_from(tx, yard, line)
        nearest = min(laid, key=lambda road: road.geom.distance(yard.geom)).id
        if isinstance(yard, Compound):
            street = tx.ask.find(Road, yard.road)
            if not stands_in(street, tx.ask.year):
                tx.change(yard).road = nearest
        else:
            tx.change(yard).ways = (*yard.ways, *(road.id for road in laid))


WAY_OUT = WayOut()
"""The way out of the households of every people."""
WAY_TO_YARD = WayToYard()
"""The way to a yard or a hall that households of every people lay together."""


def cells_of(ground: Ground, shapes: Sequence[BaseGeometry]) -> Cells:
    """The cells under some lines, each once."""
    found = [np.column_stack(ground.cells_along(LineString(shape.coords))) for shape in shapes]
    rows, columns = np.unique(np.vstack(found), axis=0).T
    return rows, columns
