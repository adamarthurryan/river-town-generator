"""Travellers wear tracks across the land, from one place outside to another. They are there before the town.

    travellers = Wayfarers(
        name="travellers",
        title="travellers",
        nearby=("Ashby", "Thorpe", ...),
        way=WearRoad(because="Worn by those who go between {one} and {other}"),
        halt=FindHeart(because="Where the ways meet"),
    )

**Who wants what.** Travellers want a way through between each two places outside, if enough of them go.
**Among which options.** The pairs that have no way yet. The one by which the most go is worn first. The
others come after it and use what is there, for a track that is worn is easier going. So tracks come together
where that costs less than to go straight.
**Why this one.** The reason names the two places.

Each pair is an act of its own. A pair has a way as long as the roads by which it goes lead all the way. So if
one is cut they want a way again, and if more come than before they may want one for the first time.
"""

import itertools
import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import ClassVar

import numpy as np
import shapely
from shapely import LineString

from townkit.ground.features import Crossing
from townkit.ground.ground import Ground
from townkit.ground.maps import Cells, Marks, Numbers, Place
from townkit.ground.raster import NoWayError, route
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Fact
from townkit.kernel.views import view
from townkit.model.actors import Actor, Aim, Travellers, members_of
from townkit.model.causes import Cause, Eyes, Lack, none_stands
from townkit.model.projects import Case, Chosen, Column, Options, Project
from townkit.model.works import finished

from .comers import Comers, begins_at, passing_between, travellers_on
from .find_heart import FindHeart
from .kinds import Bridge, Building, Compound, GradeChange, Hall, Heart, Plot, Road, Wall
from .lay_way import in_the_way
from .quay import landing_in_use
from .road_net import RoadNet, join_at, lay, nearest_road, smooth_line
from .walking import NO_STREET, streets

IN_THE_WAY = (Plot, Building, Compound, Hall, Wall)
"""What travellers go round. Where a road leads through, as at a gate, they go by the road."""


@dataclass(frozen=True, eq=False)
class Journey:
    """Two places outside, and how many go from one to the other."""

    one: Comers
    other: Comers
    pull: float
    """How likely they are to come by here."""
    travellers: float
    """How many there are today."""


@dataclass(frozen=True, eq=False)
class Stretch:
    """A piece of a way that is on no road yet."""

    places: list[Place]
    """The middle of each cell. The first and the last are on the road it leaves, and on that it comes to."""
    from_road: bool
    """If not, it begins where the travellers come from."""
    to_road: bool


class WearRoad(Project[Journey]):
    """The way that is easiest over the ground and the roads there are. What of it is new becomes a road."""

    seldom_set: ClassVar[tuple[str, ...]] = (
        "worn",
        "wood",
        "deep",
        "bend",
        "piece",
        "joint",
        "short_cut",
        "clear",
    )

    name: str = "wear_road"
    own = (
        Column("travellers", 1.0, "how many go between the two places", "Travellers between the two places"),
    )
    quotes = {"one": "the place that they come from", "other": "the place that they go to"}

    worn: float = param(guess(0.3), "share", "what going by road costs, next to the ground under it", least=0)
    wood: float = param(guess(0.5), "share", "what deep wood adds to what a metre costs", least=0)
    deep: float = param(guess(0.6), "share", "from here on wood is deep", least=0)
    bend: float = param(guess(25.0), "m", "how far along a track its bends are spread out", least=0)
    piece: float = param(guess(110.0), "m", "how long one road is. A longer way is several", least=20)
    joint: float = param(
        guess(15.0), "m", "a track ends at the end of a road that is as near as this", least=1
    )
    short_cut: float = param(
        guess(30.0), "m", "one that leaves the roads for less than this is no road of its own", least=0
    )
    clear: float = param(guess(4.0), "m", "how far a track keeps from what stands", least=0)
    by_the_draw: bool = False
    """Whether every way goes by what draws people here, as caravans go by the water of an oasis. Else a way
    goes by it only where that is easiest, as at a ford. Found in 5b: on a plain nothing else brings them."""

    def options(self, case: Case) -> Options[Journey]:
        lacking = without_way(case.ask, case.want.actor)
        return Options(lacking, own={"travellers": [journey.travellers for journey in lacking]})

    def years(self, option: Journey) -> float:
        return 0

    def facts(self, option: Journey) -> Mapping[str, Fact]:
        return {"one": option.one.place, "other": option.other.place}

    def carry_out(self, tx: Transaction, chosen: Chosen[Journey]) -> None:
        journey = chosen.option
        start, end = begins_at(tx.ask, journey.one), begins_at(tx.ask, journey.other)
        ground = tx.ask.ground(Ground)
        cost = self.going(tx.ask)
        stops = [start, journey.one.draw, end] if self.by_the_draw else [start, end]
        cells_of = [ground.cell_at(place) for place in stops]
        for cell in (cells_of[0], cells_of[-1]):
            # Where they come in nothing stops them, as on a new quay, where its street keeps plots back.
            if np.isinf(cost[cell]) and not ground.water[cell]:
                cost[cell] = ground.cost[cell]
        try:
            cells = joined_routes(cost, cells_of)
        except NoWayError:
            tx.give_up(f"there is no way over land from {journey.one.place} to {journey.other.place}")
        for stretch in self.new_stretches(tx.ask, cells, start, end):
            self.wear(tx, stretch)
        for place in (start, end):
            meet_a_road(tx, place)
        way = RoadNet(tx.ask.standing(Road)).way(start, end)
        if way is None:
            tx.give_up(f"no road leads from {journey.one.place} to {journey.other.place}")
        go_by(tx, journey, way)

    # ---- Its steps

    def going(self, ask: Ask) -> Numbers:
        """What a metre costs travellers. Water only lets them through at a crossing."""
        ground = ask.ground(Ground)
        plain = ground.cost + self.wood * (ground.wood > self.deep)
        cost = plain.copy()
        cost[ground.water & ~at_crossings(ground)] = np.inf
        cost[self.taken(ask, ground)] = np.inf
        roads = ask.view(streets, now=True).ids != NO_STREET
        # A track may bend off the middle of a ford. Then that is the ford, or the next would make another.
        plain[roads & ground.water] = ground.going.crossing
        cost[roads] = plain[roads] * self.worn
        return cost

    def taken(self, ask: Ask, ground: Ground) -> Marks:
        """The cells that something stands on, or beside. Between cells of a barrier no way slips through."""
        margin = max(self.clear, 0.75 * ground.cell)
        shapes = np.array(in_the_way(ask, IN_THE_WAY), object)
        return ground.cells_in(shapely.union_all(shapely.buffer(shapes, margin)))

    def new_stretches(self, ask: Ask, cells: Cells, start: Place, end: Place) -> list[Stretch]:
        """Where the way leaves the roads."""
        ground = ask.ground(Ground)
        off_road = ask.view(streets, now=True).ids[cells] == NO_STREET
        places = [(float(east), float(south)) for east, south in ground.places_of(cells)]
        places[0], places[-1] = start, end
        # The numbers at which it leaves a road, and those at which it is on one again.
        edges = np.flatnonzero(np.diff(np.concatenate([[False], off_road, [False]])))
        return [
            Stretch(places[max(first - 1, 0) : last + 1], first > 0, last < len(places))
            for first, last in edges.reshape(-1, 2).tolist()
        ]

    def wear(self, tx: Transaction, stretch: Stretch) -> None:
        """A new road, joined to those that it comes from and goes to."""
        first, last = stretch.places[0], stretch.places[-1]
        if stretch.from_road and stretch.to_road and LineString(stretch.places).length < self.short_cut:
            net = RoadNet(tx.ask.standing(Road))
            if net.are_joined(nearest_road(tx.ask, first), nearest_road(tx.ask, last)):
                return
        if stretch.from_road:
            first = join_at(tx, first, self.joint)
        if stretch.to_road:
            last = join_at(tx, last, self.joint)
        if first == last:
            return
        places = [first, *stretch.places[1:-1], last]
        # Where there is little room, as at a narrow ford, its bends are sharper.
        lines = [smooth_line(places, self.bend / sharper) for sharper in (1, 2, 4)]
        line = next((line for line in (*lines, LineString(places)) if self.is_open(tx.ask, line)), None)
        if line is None:
            tx.give_up("something stands where the new road would join the old one")
        lay(tx, line, self.piece)

    def is_open(self, ask: Ask, line: LineString) -> bool:
        """Whether a road can run here: over nothing that stands, and over water only at a crossing."""
        ground = ask.ground(Ground)
        ways_over = [crossing.area for crossing in ground.features_of(Crossing)]
        # On the maps the edge of the water may be half a cell from that of its outline.
        deep = shapely.difference(ground.water_outline.buffer(-ground.cell / 2), shapely.union_all(ways_over))
        return not line.intersects(deep) and not any(ask.near(kind, line, 0) for kind in IN_THE_WAY)


def joined_routes(going: Numbers, stops: Sequence[tuple[int, int]]) -> Cells:
    """The cells of the easiest way from the first to the last, by way of those between."""
    legs = [route(going, one, other) for one, other in itertools.pairwise(stops)]
    rows = np.concatenate([legs[0][0], *(leg[0][1:] for leg in legs[1:])])
    columns = np.concatenate([legs[0][1], *(leg[1][1:] for leg in legs[1:])])
    return rows, columns


def at_crossings(ground: Ground) -> Marks:
    marks = np.zeros(ground.water.shape, bool)
    for crossing in ground.features_of(Crossing):
        marks |= ground.cells_in(crossing.area)
    return marks


def meet_a_road(tx: Transaction, place: Place) -> None:
    """Where travellers come in and a road of others passes by already, theirs begins on that."""
    if RoadNet(tx.ask.standing(Road)).has_joint(place):
        return
    joint = join_at(tx, place, 0)
    if joint != place:
        tx.add(Road, geom=LineString([place, joint]), grade=[GradeChange(tx.ask.year, 0)])


def go_by(tx: Transaction, journey: Journey, way: Sequence[Road]) -> None:
    """From now on those of a journey take these roads, and no others."""
    pair = journey.one.id, journey.other.id
    for road in tx.ask.standing(Road):
        if (pair in road.passing) == (road in way):
            continue
        others = {one: pull for one, pull in road.passing.items() if one != pair}
        changed = tx.change(road)
        changed.passing = others | {pair: journey.pull} if road in way else others
        changed.through = travellers_on(tx.ask, road) if road.passing else 0


def over_bridges(ask: Ask) -> float:
    """What the bridges that stand multiply those by who meet here with water between them."""
    return math.prod(bridge.traffic for bridge in finished(ask, Bridge))


def take_the_bridge(tx: Transaction, bridge: Bridge, within: float) -> None:
    """Those who go over the water where a bridge now stands come more often, by its `traffic`: on every
    road of their way, and not only by the bridge. Their roads are those that go over water `within` so many
    metres of it. The old bridge multiplied those on all roads within 60 m of the ford."""
    ground = tx.ask.ground(Ground)
    over = [road for road in tx.ask.near(Road, bridge.geom, within) if ground.meets_water(road.geom)]
    pairs = {pair for road in over for pair in road.passing}
    for road in tx.ask.standing(Road):
        if not pairs & road.passing.keys():
            continue
        changed = tx.change(road)
        changed.passing = {
            pair: pull * bridge.traffic if pair in pairs else pull for pair, pull in road.passing.items()
        }
        changed.through = travellers_on(tx.ask, road)


# ---- Who still wants a way


@view(depends=(Road, Comers, landing_in_use))
def with_a_way(ask: Ask) -> frozenset[tuple[int, int]]:
    """The pairs of comers whose roads lead all the way from the one to the other."""
    by_pair: defaultdict[tuple[int, int], list[Road]] = defaultdict(list)
    for road in ask.standing(Road):
        for pair in road.passing:
            by_pair[pair].append(road)
    found: set[tuple[int, int]] = set()
    for pair, roads in by_pair.items():
        one, other = (ask.find(Comers, end) for end in pair)
        if RoadNet(roads).way(begins_at(ask, one), begins_at(ask, other)) is not None:
            found.add(pair)
    return frozenset(found)


def without_way(ask: Ask, travellers: Group) -> list[Journey]:
    """Each two places outside between which enough people go, and that no road joins yet."""
    if not isinstance(travellers, Actor) or not isinstance(travellers.sort, Wayfarers):
        raise TypeError(f"{travellers!r} are no wayfarers, so nobody knows where they come from")
    sort = travellers.sort
    ground = ask.ground(Ground)
    found: list[Journey] = []
    for one, other in itertools.combinations(members_of(ask, travellers, Comers), 2):
        first, second = begins_at(ask, one), begins_at(ask, other)
        if first == second or (one.id, other.id) in ask.view(with_a_way):
            continue
        by_water = "water" in (one.way.by, other.way.by)
        apart = by_water or not ground.is_same_region(first, second)
        pull = sort.across * over_bridges(ask) if apart else sort.beside
        travellers_now = passing_between(ask, one.id, other.id, pull)
        if travellers_now >= sort.few:
            found.append(Journey(one, other, pull, travellers_now))
    return found


class NoWayThrough(Cause):
    """There are places outside with no way from the one to the other."""

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        lacking = without_way(eyes.ask, actor)
        return Lack(1 if lacking else 0, times=len(lacking))

    def __str__(self) -> str:
        return "there is no way through between two places outside"


# ---- What a pack writes


class Wayfarers(Travellers):
    """All who pass through, as one actor. They are there before the town, and wear its first roads.

    Its members are the `Comers`, those of each place outside."""

    way: WearRoad
    halt: FindHeart
    """Where they stop, which becomes the middle of the town."""
    nearby: tuple[str, ...]
    """What the places nearby may be called: one for each way in, or more."""
    overseas: tuple[str, ...] = ()
    """Names for the places across the water, one for each way in by water or more. They weigh the context's
    `overseas`. Without them, they are as those nearby."""
    few: float = param(
        guess(0.1), "travellers", "where fewer go, no track is worn. Two routes of weight 1 give `across`"
    )
    across: float = param(
        guess(1.6), "share", "how likely two places are to meet here with water between them", least=0
    )
    beside: float = param(
        guess(0.5), "share", "the same for two on one side, who have other ways to go", least=0
    )
    way_patience: float = param(
        guess(2.0), "years", "how long until those who begin to come have worn a track", least=0.01
    )
    halt_patience: float = param(guess(1.0), "years", "how long until they have a place to stop", least=0.01)

    def every_aim(self) -> tuple[Aim, ...]:
        way = Aim(name="way", project=self.way, when=NoWayThrough(), patience=self.way_patience)
        halt = Aim(name="halt", project=self.halt, when=none_stands(Heart), patience=self.halt_patience)
        return (way, halt, *self.aims)
