"""The quay, the landing in use, and how well each way in serves the town (the old `shore.py`).

    ask.view(landing_in_use)                         # the quay that ships reach, or where boats come ashore
    access(ask, way)                                 # 0 to 1: how well people come by a way in
    Aim(name="quay", project=BuildQuay(...), when=at_least(households, 25) & no_quay_serves(), given=...)

**The landing in use** is the middle of the last quay that ships still reach. Without one it is the landing of
the ground, which keeps to the water's edge as the shore moves. Those who come by water come ashore there
(`comers.begins_at`), so when it moves they want a way from there, and wear one.

**Access** is the old `shore.access`: by land 1, and by water as well as the land lets ships come near (deep
water close to the landing), and less without a quay, where goods go through the surf in small boats. All who
come from a place count by the access of its way in. So a harbour that silts up loses its trade.

**The quay** is a works of the merchants, a body of people, at a date that is given. It is the old verb
`quay`: a line along the shore, some metres out, with the water behind it filled in and a street along it. It
stands at the best landing near the one in use, by the site's measure (`Landing.best_near`). Nothing here
says "after the sea": a quay that the sea took, or that silt left dry, serves no more, and the merchants want
one again.

It goes up as great works do (`LongProject`): its front a stretch at a time, each in `each` years. Nothing of
it counts until the last stretch is up. Then the water behind it is filled in, its street is laid, and it
serves. A street through a wall opens a postern there (`barriers.break_through`).
"""

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any, ClassVar

import numpy as np
import shapely
from shapely import LineString, Point, Polygon
from shapely.ops import substring

from townkit.ground.features import LANDING, Landing, Shore
from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers, Place
from townkit.ground.raster import ways_from
from townkit.ground.shapes import largest
from townkit.ground.site import WayIn
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Fact, Reason
from townkit.kernel.records import Record
from townkit.kernel.views import view
from townkit.model.causes import Condition, Eyes
from townkit.model.projects import Case, Chosen, Options
from townkit.model.works import LongProject, Part, Plan, Step, Works

from .arrivals import Draws
from .consequences import chart_the_sea
from .kinds import Compound, LostGround, Plot, Quay, Road, Wall
from .lay_way import GONE_ROUND, LaysWay, in_the_way, whole
from .road_net import TOUCH, point_on, smooth_line
from .way_out import cells_of


class ByWater(Parameters):
    """The numbers of the landing in use and of access by water. The old generator's, all guesses."""

    stranded: float = param(
        guess(12.0), "m", "a quay further than this from the water serves no ships", least=0
    )
    without_quay: float = param(
        guess(0.6), "share", "of the access by water, where goods go through the surf without a quay", least=0
    )
    deep: float = param(
        guess(2.5), "m", "of water that a laden ship needs: the coast's `Landings.deep`", least=0
    )
    near: float = param(guess(25.0), "m", "deep water as near the landing as this costs nothing", least=0)
    fade: float = param(
        guess(100.0), "m", "each so many metres further to deep water leaves 1/e of the access", least=1
    )


BY_WATER = ByWater()


def serving(ask: Ask, ground: Ground, by_water: ByWater = BY_WATER) -> Quay | None:
    """The last quay that is built and that ships still reach, if any."""
    for quay in sorted(ask.standing(Quay), key=lambda one: (one.start, one.id), reverse=True):
        middle = quay.geom.interpolate(0.5, normalized=True)
        if ground.distance_to_water[ground.cell_at((middle.x, middle.y))] <= by_water.stranded:
            return quay
    return None


@view(depends=(Quay,), ground=True)
def landing_in_use(ask: Ask) -> Landing | None:
    """Where ships come in now: the middle of the quay that serves, or the landing of the ground. None where
    the ground has no landing."""
    ground = ask.ground(Ground)
    landings = ground.features_of(Landing)
    if not landings:
        return None
    quay = serving(ask, ground)
    if quay is None:
        return landings[0]
    middle = quay.geom.interpolate(0.5, normalized=True)
    place = (float(middle.x), float(middle.y))
    inland = ground.inland(place)
    return replace(landings[0], place=place, inland=landings[0].inland if inland == (0.0, 0.0) else inland)


@view(depends=(Quay, landing_in_use), ground=True)
def access_by_water(ask: Ask) -> float:
    """The old `shore.access` by sea: (1 with a quay, else `without_quay`) times how near deep water is."""
    landing = ask.view(landing_in_use)
    if landing is None:
        return 1.0
    ground = ask.ground(Ground)
    rows, columns = np.nonzero(ground.water & (ground.water_level - ground.elevation > BY_WATER.deep))
    if not len(rows):
        return 0.0
    places = ground.places_of((rows, columns))
    to_deep = float(np.min(np.hypot(*(places - landing.place).T)))
    reach = float(np.exp(-max(0.0, to_deep - BY_WATER.near) / BY_WATER.fade))
    return reach * (1.0 if serving(ask, ground) else BY_WATER.without_quay)


def access(ask: Ask, way: WayIn) -> float:
    """How well people come by a way in, 0 to 1. By land always 1."""
    return 1.0 if way.by == "land" else ask.view(access_by_water)


# ---- Who wants a quay


class NoQuayServes(Condition):
    """There is a landing, and no quay that ships reach: none was built, or the sea took it, or silt left it
    dry."""

    def size(self, eyes: Eyes, actor: Group) -> float:
        ground = eyes.ask.ground(Ground)
        return 1.0 if ground.features_of(Landing) and serving(eyes.ask, ground) is None else 0.0

    def __str__(self) -> str:
        return "no quay serves the landing"


def no_quay_serves() -> Condition:
    """A cause for an aim: the landing has no quay that ships reach."""
    return NoQuayServes()


# ---- Building one


@dataclass(frozen=True)
class QuaySite:
    """Where a quay would go, and its size, drawn before it is chosen."""

    landing: Landing
    length: float
    out: float
    moved: float
    """Metres from the landing in use."""
    again: bool
    """Whether a quay was built before."""


@dataclass(frozen=True, eq=False)
class QuayStretch(Part):
    """One stretch of the front of a quay. With the last, the water behind is filled in and it serves."""

    site: QuaySite
    last: bool
    key: str
    """With what the keys of its reasons begin."""
    quay: "BuildQuay"
    """Who lays it out, and fills it in at the end."""


class RaiseFront(Step[QuayStretch]):
    """The next stretch of the front, along the shore."""

    name: str = "raise_front"
    because: str = "The next stretch of the front"

    def build(self, tx: Transaction, works: Works, part: QuayStretch) -> Sequence[Record[Any]]:
        return part.quay.finish(tx, works, part) if part.last else ()


class BuildQuay(LongProject[QuaySite], LaysWay[QuaySite]):
    """A quay along the shore near the landing in use, the water behind it filled in, and a street behind.

    It is the old verb `quay`. Its front goes up a stretch at a time; with the last the water behind is filled
    in, and the street laid. Plots in the way of the street are cut back by the rule of what is hit. Ships
    come alongside it from then on, and those who come by sea come ashore there and wear a way to the others:
    that is the old moving of trade by sea to the streets from the new landing."""

    seldom_set: ClassVar[tuple[str, ...]] = (
        *LaysWay.seldom_set,
        "from_edge",
        "shortest",
        "behind",
        "height",
        "street",
        "shore_bend",
        "front_bend",
        "clear",
        "keeps",
        "wall_room",
        "front_within",
    )

    name: str = "quay"
    title: str = "Quay"
    step: Step[Any] = field(default_factory=RaiseFront)
    way: str = "The street along the quay"
    told: str = "A quay is built"
    told_again: str = "A new quay on the new shore"
    note: str = "It stands {metres} m out from the shore."
    note_again: str = "It stands {moved} m from the old quay."
    short: str = ""
    """On the time line, for the first quay."""
    short_again: str = ""
    """On the time line, for a later one."""
    closing_again: str = ""
    """What a reader is asked at the end, if a new quay was built where the old one no longer served, and
    nothing later has a question."""
    quotes: ClassVar[Mapping[str, str]] = {
        "metres": "how far out from the shore it stands",
        "moved": "for a later quay, how far it is from the last one",
    }

    length: tuple[float, float] = param(guess((110.0, 170.0)), "m", "how long: the least and the most")
    out: tuple[float, float] = param(guess((7.0, 11.0)), "m", "how far out: the least and the most")
    # Nothing was read on how long a town quay took. A front of timber, filled behind with earth and rubbish,
    # some 40 m in a season and a half, is a guess: a quay of 110 to 170 m takes 4.5 to 7.5 years.
    stretch: float = param(guess(40.0), "m", "of front built as one stretch", least=1)
    each: float = param(guess(1.5), "years", "to build one stretch of the front", least=0)
    draws: Draws | None = None
    """How many more households come to live in the town once the first quay serves. A later one draws none,
    as the old `new_landing` drew none."""
    within: float = param(guess(60.0), "m", "the first, within this of the landing in use", least=0)
    # The old 280 where silt left the last quay dry, and 160 where the sea took it.
    again_within: float = param(guess(280.0), "m", "a later one, within this of the landing in use", least=0)
    from_edge: float = param(
        guess(25.0), "m", "of the shore within this of the edge of the map is no place for it"
    )
    shortest: float = param(guess(60.0), "m", "a quay with less room along the shore is not built", least=0)
    behind: float = param(
        guess(25.0), "m", "inland from the shore, from where the water is filled in", least=0
    )
    height: float = param(guess(3.1), "m", "above the water, of the ground filled in behind it", least=0.01)
    street: float = param(guess(6.2), "m", "from the front, the middle of the street along it", least=0)
    shore_bend: float = param(guess(30.0), "m", "how far along the shore its bends are spread out", least=0)
    front_bend: float = param(guess(20.0), "m", "how far along its front the bends are spread out", least=0)
    clear: float = param(guess(4.2), "m", "how far the street keeps from a yard", least=0)
    in_front: bool = False
    """Built in front of the quay that serves, further out, which it buries; its street is then a street
    inland: the old `quay` with `ground`, as a waterfront that moves out. It draws as a first quay does."""
    front_within: float = param(
        guess(40.0), "m", "in front of a quay, a landing must be within this of the one in use", least=0
    )
    buried: str = "Buried behind the new waterfront"
    """Why the quay in front of which it stands ends."""
    plots: bool = True
    """Whether plots may be laid out along its street. Where nobody may build along it, it is not begun
    with a wall nearer its street than `wall_room`: the old `plots = 0`."""
    wall_room: float = param(
        guess(4.0), "m", "without plots, a wall as near its street as this is in the way", least=0
    )

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (LANDING,)

    def stretches(self, option: QuaySite) -> int:
        return max(1, math.ceil(option.length / self.stretch))

    def years(self, option: QuaySite) -> float:
        return self.stretches(option) * self.each

    def options(self, case: Case) -> Options[QuaySite]:
        ask = case.ask
        ground = ask.ground(Ground)
        in_use = ask.view(landing_in_use)
        landings = ground.features_of(Landing)
        if in_use is None or not landings:
            return Options([])
        quays = ask.ever(Quay)
        again = bool(quays)
        if self.in_front:
            # The old one stood where the landing in use is, and needed a landing near it.
            if serving(ask, ground) is None:
                return Options([])
            if landings[0].best_near(ground, in_use.place, self.front_within) is None:
                return Options([])
            best = in_use
        else:
            best = landings[0].best_near(ground, in_use.place, self.again_within if again else self.within)
        if best is None:
            return Options([])
        # As it is told: from the last quay, which the sea or the silt has left, as the old `new_landing`.
        moved = quays[-1].geom.distance(Point(best.place)) if again else 0.0
        length = float(case.rng.uniform(*self.length))
        out = float(case.rng.uniform(*self.out))
        return Options([QuaySite(best, length, out, moved, again)])

    def facts(self, option: QuaySite) -> Mapping[str, Fact]:
        return {"metres": round(option.out), "moved": int(round(option.moved, -1))}

    def begin(self, tx: Transaction, chosen: Chosen[QuaySite]) -> Plan:
        """The ground of the quay and its street kept, if there is room; and its front in stretches."""
        site = chosen.option
        ground = tx.ask.ground(Ground)
        laid = self.lay_out(ground, site)
        if isinstance(laid, str):
            tx.give_up(laid)
        _, street, made = laid
        if made.intersection(ground.water_outline).area <= 1:
            tx.give_up("there is no water there to fill in")
        if lost_this_year(tx.ask, made):
            tx.give_up("the ground there was lost this year")
        if any(tx.ask.near(Compound, street, self.clear)):
            tx.give_up("a yard is in the way")
        if not self.plots and any(tx.ask.near(Wall, street, self.wall_room)):
            tx.give_up("the wall is in the way")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        count = self.stretches(site)
        parts = tuple(
            QuayStretch(f"stretch {number} of {count}", self.each, site, number == count, key, self)
            for number in range(1, count + 1)
        )
        return Plan(ground=largest(shapely.make_valid(made)), parts=parts)

    def finish(self, tx: Transaction, works: Works, part: QuayStretch) -> list[Record[Any]]:
        """The water behind the front filled in, the street along it laid and joined to the town, and the quay
        itself. What stands of it."""
        site, key = part.site, part.key
        ground = tx.ask.ground(Ground)
        laid = self.lay_out(ground, site)
        if isinstance(laid, str):
            tx.give_up(laid)
        edge, street, made = laid
        if made.intersection(ground.water_outline).area <= 1:
            tx.give_up("there is no water there to fill in")
        if lost_this_year(tx.ask, made):
            tx.give_up("the ground there was lost this year")
        change = tx.move_ground(ground.raise_(made, to=ground.water_level + self.height, wet=False))
        chart_the_sea(tx, change.after)
        # Where the filled ground tapers off, so does the street.
        dry = street.difference(change.after.water_outline.buffer(1))
        street = max(shapely.get_parts(dry).tolist(), key=lambda one: one.length, default=None)
        if not isinstance(street, LineString) or street.length < self.shortest / 2:
            tx.give_up("the street along it would be in the water")
        along = self.put_down(tx, street, street.buffer(self.cut))
        for road in along:
            tx.change(road).title = self.way
            if not self.plots:
                tx.change(road).frontage = False
        link = self.link(tx.ask, street, along, works.geom)
        if link is not None:
            for road in self.put_down(tx, link, link.buffer(self.cut)):
                tx.change(road).title = self.way
        if self.in_front:
            for old in tx.ask.standing(Quay):
                tx.end(old, Reason(f"{key}.buried"))
        draws = self.draws.draw if self.draws and (self.in_front or not site.again) else None
        quay = tx.add(Quay, title=self.title, geom=edge, draws=draws)
        facts = dict(self.facts(site))
        again = "_again" if site.again else ""
        short = Reason(f"{key}.short{again}") if (self.short_again if site.again else self.short) else None
        closing = Reason(f"{key}.closing_again") if site.again and self.closing_again else None
        title, note = Reason(f"{key}.told{again}", facts), Reason(f"{key}.note{again}", facts)
        tx.tell(title, note, short=short, closing=closing)
        return [quay]

    def link(self, ask: Ask, street: LineString, along: Sequence[Road], own: Polygon) -> LineString | None:
        """The cheapest way from the street along the quay to the nearest other street, over dry ground and
        round yards, as the old `link`, but over the quay's `own` ground. None if they meet already, or if no
        street is near."""
        ground = ask.ground(Ground)
        others = [road for road in ask.standing(Road) if road not in along]
        if not others or any(road.geom.distance(street) <= TOUCH for road in others):
            return None
        lived = [plot.geom for plot in ask.standing(Plot) if plot.is_lived_on]
        around = [shape for shape in in_the_way(ask, GONE_ROUND) if not shape.equals(own)]
        cost = self.cost(ask, whole(ground), lived, around, ground.cell)
        cost[ground.water] = np.inf
        ways = ways_from(cost, cells_of(ground, [street]), ground.cell)
        ends = cells_of(ground, [road.geom for road in others])
        nearest = self.nearest(ways, ends)
        if isinstance(nearest, str):
            return None
        places = self.path(ground, ways, (int(ends[0][nearest]), int(ends[1][nearest])), whole(ground))
        first = point_on(street, places[0])
        end = Point(places[-1])
        joint = point_on(min(others, key=lambda one: float(one.geom.distance(end))).geom, places[-1])
        middle = [
            place
            for place in places[1:-1]
            if joint.distance(Point(place)) > self.trim and first.distance(Point(place)) > self.trim
        ]
        corners = [(first.x, first.y), *middle, (joint.x, joint.y)]
        if first.distance(joint) < TOUCH:
            return None
        line = smooth_line(corners, self.bend) if len(corners) > 2 else LineString(corners)
        return None if line.intersects(ground.water_outline) else line

    def lay_out(self, ground: Ground, site: QuaySite) -> tuple[LineString, LineString, Polygon] | str:
        """The front of the quay, the street along it and the ground filled in behind it; or why there is no
        room. The old geometry, step by step."""
        [shore] = ground.features_of(Shore)
        line = ground.shoreline(shore, margin=self.from_edge)
        if line.is_empty:
            return "there is no shore"
        middle, half = line.project(Point(site.landing.place)), site.length / 2
        start, end = max(0.0, middle - half), min(line.length, middle + half)
        if end - start < self.shortest:
            return "there is no room for a quay"
        along = substring(line, start, end)
        places = np.asarray(smooth_line(places_of(along.coords), self.shore_bend).coords)
        east, south = places[len(places) // 2]
        inland = ground.inland((float(east), float(south)))
        seaward = sideways(places, -np.asarray(inland if inland != (0.0, 0.0) else site.landing.inland))
        front = np.asarray(smooth_line(places_of(places + seaward * site.out), self.front_bend).coords)
        into = sideways(front, seaward[len(seaward) // 2])
        edge, street = LineString(front), LineString(front - into * self.street)
        outline = Polygon(np.vstack([front, (places - seaward * self.behind)[::-1]]))
        made = largest(shapely.make_valid(outline)) if not outline.is_valid else outline
        if made.is_empty or not street.is_simple or not edge.is_simple:
            return "the shore bends too much"
        return edge, street, made

    def sentences(self, key: str) -> dict[str, str]:
        told = {
            f"{key}.told": self.told,
            f"{key}.told_again": self.told_again,
            f"{key}.note": self.note,
            f"{key}.note_again": self.note_again,
        }
        more = {
            f"{key}.short": self.short,
            f"{key}.short_again": self.short_again,
            f"{key}.closing_again": self.closing_again,
        }
        buried = {f"{key}.buried": self.buried} if self.in_front else {}
        return super().sentences(key) | told | buried | {key: text for key, text in more.items() if text}


def places_of(points: Iterable[Iterable[float]]) -> list[Place]:
    return [(float(east), float(south)) for east, south in points]


def sideways(places: Numbers, towards: Numbers) -> Numbers:
    """At each point of a line, the step of 1 metre at right angles to it, on the side `towards` points to in
    the middle (the old `across`)."""
    along = np.gradient(places, axis=0)
    along = along / np.maximum(np.hypot(*along.T), 1e-9)[:, None]
    across = np.column_stack([-along[:, 1], along[:, 0]])
    return across if across[len(across) // 2] @ towards > 0 else -across


def lost_this_year(ask: Ask, area: Polygon) -> bool:
    """Whether some of an area is ground that was lost this year. Nothing is made on it in the same year: the
    rule `ground_gone` of `tests/rules.py` would take it for what stood there and did not end."""
    return any(
        lost.end == ask.year and lost.geom.intersection(area).area > 1 for lost in ask.ever(LostGround)
    )
