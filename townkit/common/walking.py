"""How far everything is on foot, where the nearest street is, and how many pass on each street.

    to_trade = ON_FOOT.ways_to(TRADE)
    outlook = Outlook(world, fields, also=(streets, to_trade))
    ways = outlook.view(to_trade)
    ways.distance[ground.cell_at(place)]                # metres of street to the nearest market, or infinite
    ways.back(ground.cell_at(place))                    # the way there

    ways.distance[outlook.view(streets).nearest]        # for each cell, that from the street nearest to it

All of these are overlays: they are worked out once in a turn, when people look round. So a street that is
made this turn shortens walks from the next one. Only the traffic depends on plots.

**The unit is a metre along a street.** To walk over anything else costs more.

**For what people build in the way**, `Walking.cost` is the one place. A bridge (task 5.1) takes the wait off
the crossing it meets. A wall (task 5.2) puts a high cost on its cells, but for its gates (`barriers.walled`).
For another, name its kind or view in `depends`, and add the lines there. Nothing else has to change.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache, cached_property
from types import MappingProxyType
from typing import Any

import numpy as np

from townkit.ground.features import Crossing
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.ground.maps import Cells, Counts, Marks, Numbers
from townkit.ground.raster import Ways, nearest_marked, ways_from
from townkit.kernel.ask import Ask
from townkit.kernel.params import Parameters, guess, param, spot_of
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source
from townkit.kernel.refusals import refuse
from townkit.kernel.views import EVERY_CONDITION, View, view
from townkit.kernel.world import World
from townkit.model.works import finished, unfinished

from .barriers import walled
from .centres import HEART, CentreKind
from .comers import Comers, swollen_by_trade, travellers_on
from .kinds import Bridge, Compound, Heart, Landmark, Plot, Road, TrafficCount
from .quay import access_by_water

# ---- Streets


@dataclass(frozen=True, eq=False)
class Streets:
    """Where the streets are, as maps."""

    ids: Counts
    """The id of the street in each cell, or `NO_STREET`. Where several meet, the last that was made."""
    distance: Numbers
    """Metres to the nearest street, in a straight line. Infinite if there is none."""
    nearest: Cells
    """The cell of a street that is nearest to each cell. If there is no street, each cell itself."""


NO_STREET = -1

NEW_STREET = -2
"""What a place behind the streets faces in `Places.facing`: a street that is not there yet, from its middle
to its front, where it would join the streets. The walk along it is counted, and nobody passes on it yet."""


def walk_from(ways: Ways, places: Places, cells: Cells) -> Numbers:
    """What the walk from each place costs, by the ways, in metres of street. It starts at the front; for a
    place that faces a street not there yet, at its middle, down that street, straight to the front."""
    walk = ways.distance[cells]
    along = np.hypot(*(places.middles - places.fronts).T)
    return walk + np.where(places.facing == NEW_STREET, along, 0.0)


@view(depends=(Road,), ground=True, overlay=True)
def streets(ask: Ask) -> Streets:
    ground = ask.ground(Ground)
    ids = np.full((ground.rows, ground.columns), NO_STREET)
    for road in ask.standing(Road):
        ids[ground.cells_along(road.geom)] = road.id
    marks = ids != NO_STREET
    if not marks.any():
        rows, columns = np.indices(ids.shape)
        return Streets(ids, np.full(ids.shape, np.inf), (rows, columns))
    return Streets(ids, *nearest_marked(marks, ground.cell))


# ---- Centres

CAN_BE_CENTRES: tuple[type[Heart | Compound | Landmark], ...] = (Heart, Compound, Landmark)
"""The kinds of thing that say what they are a centre of. For another, such as a quay, add it here."""


def standing_centres(ask: Ask, centre: CentreKind) -> list[Record[Any]]:
    return [thing for kind in CAN_BE_CENTRES for thing in ask.standing(kind) if centre in thing.centre_of]


@cache
def centres_of(centre: CentreKind, /) -> View[Numbers]:
    """Where the centres of a kind are: a place in each, with a line for each. There may be none."""

    def work_out(ask: Ask) -> Numbers:
        places = [thing.geom.representative_point() for thing in standing_centres(ask, centre)]
        return np.array([(place.x, place.y) for place in places], float).reshape(-1, 2)

    return View(f"centres_of({centre.short})", work_out, depends=CAN_BE_CENTRES)


# ---- Traffic


@dataclass(frozen=True, eq=False)
class Traffic:
    """How many pass where, on an ordinary day."""

    walkers: Numbers
    """How many walks of households pass through each cell on their errands, each counted by how often it is
    made: 1 for each home on its way to the heart, if nothing else is said."""
    flow: Mapping[int, float]
    """For each street by its id: how busy it is over most of its length. A traveller from outside counts as
    one, and a household for a share of one."""


class Errand(Parameters):
    """Where households walk on an ordinary day: to the nearest centre of a kind, and back.

    Errand(to=TRADE, often=guess(0.5))      # to the market every second day
    """

    to: CentreKind
    often: float = param(
        guess(1.0), "walks", "how many times a household walks there on an ordinary day", least=0
    )


# ---- Walking


class Walking(Parameters):
    """How people walk, where they go each day, and the views that follow. All of a people walk alike: the
    culture has one, and its fields and projects are given that."""

    off_street: float = param(
        guess(4.0), "share", "what a metre off the streets costs, on top of the ground", least=0
    )
    ground: float = param(
        guess(5.0), "share", "how much the cost of the ground counts for, off the streets", least=0
    )
    household: float = param(
        guess(0.22), "share", "what a walk of a household counts for in traffic, next to a traveller", least=0
    )
    wall: float = param(guess(4000.0), "share", "what a metre through a wall costs, but at a gate", least=0)
    errands: tuple[Errand, ...] = (Errand(to=HEART),)
    """Where households walk each day, and how often. A walk is made only where a centre of its kind
    stands, and one to a kind of which none stands costs nothing. Without a heart nobody walks there."""

    def __post_init__(self) -> None:
        super().__post_init__()
        kinds = [errand.to for errand in self.errands]
        for kind in dict.fromkeys(kind for kind in kinds if kinds.count(kind) > 1):
            text = f"{type(self).__name__} has two errands to '{kind.name}'. Give one, with how `often`"
            refuse(ValueError(text), spot_of(self))

    @cached_property
    def cost(self) -> View[Numbers]:
        """What a metre costs in each cell, in metres of street."""

        def cost(ask: Ask) -> Numbers:
            ground = ask.ground(Ground)
            cost = self.off_street + self.ground * ground.cost
            cost[ask.view(streets).ids != NO_STREET] = 1
            cost[ask.view(walled)] = self.wall
            bridges = [bridge.geom for bridge in finished(ask, Bridge)]
            for crossing in ground.features_of(Crossing):
                # A bridge takes off the wait of the crossing it meets.
                if any(bridge.intersects(crossing.area) for bridge in bridges):
                    continue
                # Whoever wades waits, on a street or not. The banks are only the way down to it.
                cost[ground.water & ground.cells_in(crossing.area)] += crossing.wait / crossing.width
            return cost

        depends = [streets, walled, Bridge, unfinished]
        return View("the cost of walking", cost, depends=depends, ground=True, overlay=True)

    @cache  # noqa: B019
    def ways_to(self, centre: CentreKind, /) -> View[Ways]:
        """The way from every cell to the nearest centre of a kind, by what it costs. A walk ends at its edge.

        If there is none, every distance is infinite.
        """
        where = centres_of(centre)
        # The cost and the starts of the last answer, and the answer. A new street or centre that changes
        # neither, such as a street made wider, does not change the ways, which cost most of any view to work
        # out. So they are not worked out again.
        last: list[tuple[Numbers, Marks, Ways]] = []

        def ways(ask: Ask) -> Ways:
            ground = ask.ground(Ground)
            starts = np.zeros((ground.rows, ground.columns), bool)
            for thing in standing_centres(ask, centre):
                starts |= ground.cells_in(thing.geom)
            # A point, or what is smaller than a cell, holds the middle of none.
            starts[ground.cells_at(ask.view(where))] = True
            cost = ask.view(self.cost)
            if last and np.array_equal(last[0][0], cost) and np.array_equal(last[0][1], starts):
                return last[0][2]
            found = ways_from(cost, np.nonzero(starts), ground.cell)
            last[:] = [(cost, starts, found)]
            return found

        depends = [*CAN_BE_CENTRES, where, self.cost]
        return View(f"the ways to '{centre.name}'", ways, depends, ground=True, overlay=True)

    @cached_property
    def walkers(self) -> View[Traffic]:
        """The households alone: each goes on its errands to the nearest centre of each kind that stands."""
        to_centres = [(errand, centres_of(errand.to), self.ways_to(errand.to)) for errand in self.errands]

        def walkers(ask: Ask) -> Traffic:
            ground = ask.ground(Ground)
            homes = [plot for plot in ask.standing(Plot) if plot.is_lived_on]
            fronts = ground.cells_at([plot.frame.at(0.5, 0) for plot in homes])
            walkers = np.zeros((ground.rows, ground.columns))
            for errand, where, ways_to in to_centres:
                # Where none stands, its ways are not worked out.
                if not homes or not len(ask.view(where)):
                    continue
                ways = ask.view(ways_to)
                # A home that cannot reach one does not go.
                reached = np.isfinite(ways.distance[fronts])
                walkers += errand.often * ways.count_back((fronts[0][reached], fronts[1][reached]))
            flow: dict[int, float] = {}
            for road in ask.standing(Road):
                on_most = float(np.median(walkers[ground.cells_along(road.geom)]))
                flow[road.id] = self.household * on_most
            return Traffic(walkers, MappingProxyType(flow))

        depends = [Plot, Road, *(view for _, where, ways_to in to_centres for view in (where, ways_to))]
        return View("the walkers", walkers, depends, ground=True, overlay=True)

    @cached_property
    def traffic(self) -> View[Traffic]:
        """The households, and the travellers on the roads they have worn, as many as come in these times and
        as trade swells them (the context's `trade`)."""

        def traffic(ask: Ask) -> Traffic:
            of_town = ask.view(self.walkers)
            trade = swollen_by_trade(ask)
            flow = {
                road.id: of_town.flow[road.id] + trade * travellers_on(ask, road)
                for road in ask.standing(Road)
            }
            return Traffic(of_town.walkers, MappingProxyType(flow))

        # Each place outside has a condition of its own, whose name the context gave.
        depends = [self.walkers, Road, Comers, access_by_water]
        return View("the traffic", traffic, depends, overlay=True, conditions=[EVERY_CONDITION])


ON_FOOT = Walking()
"""As people walk if nothing else is said."""


# ---- For the saved file

COUNTED_EVERY = 50
"""Years from one count of the traffic to the next."""


def count_traffic(world: World, walking: Walking = ON_FOOT) -> None:
    """Writes down on each street how busy it is, now and then. `Run` calls it at the end of each turn, for
    nobody can work out later how many passed. Only the file tells it: nobody in the town reads it."""
    if not world.clock.every(COUNTED_EVERY):
        return
    flow = world.ask.view(walking.traffic, now=True).flow
    with world.act(by=Source(Mover.ACTOR, "all who go by"), why=Reason("traffic.counted")) as tx:
        for road in tx.ask.standing(Road):
            tx.change(road).traffic = [*road.traffic, TrafficCount(world.year, flow[road.id])]
