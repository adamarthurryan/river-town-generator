"""A body founds a compound: a large plot of its own, with its buildings on it, such as a church in its yard.

    CHURCH = FoundCompound(
        because="A place to worship and to bury the dead",
        title="Church",
        form=STRIPS,
        buildings=(CompoundBuilding(use="church", material="stone", parts=((0, 0, 18, 9.5),)),),
        yard=Yard(width=(42, 52), depth=(40, 48)),
        buys=Buys(because="Bought and cleared for a churchyard", most=5, price=0.4),
        centre_of=(FAITH,),
    )
    Aim(name="worship", project=CHURCH, when=unserved(CHURCH, serves=160), patience=31)

**Who wants what.** A body wants another when households are unserved: more than a centre of the kind
serves for each that stands, or more who live further than a walk of `reach` from the nearest. **Among
which options.** Every lot along the streets, built on or not, with the yard behind its front. All are scored
roughly by the fields of `needs`, and the best are tried, until none could beat what was found less its
price. **How.** The plots in the way are bought, up to `most`, and end; those who lived there want a home
again. The yard bends round the plots that are not bought. The buildings are turned to a compass bearing,
and set inside it.

**Without a yard** (a mosque in a medina) the ground is cut round the buildings, with a corner on the street.
All plots they touch are bought, and what is left of those can be built on again.

This is the old generator's `found`, `ground` and `fit`, with their numbers. It is done in one act: the old
built it at once, and a small parish church went up in a few years, within a turn. A great work that takes
longer than a turn is for phase 5, as a `LongProject`.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, ClassVar

import numpy as np
import shapely
from numpy.typing import NDArray
from shapely import LineString, Point, Polygon, affinity, box
from shapely.geometry.base import BaseGeometry

from townkit.ground.field import PER_HUNDRED, Places
from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers, Place
from townkit.ground.shapes import largest
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Fact, Reason, check_facts
from townkit.kernel.views import View
from townkit.model.actors import Actor, Body
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.projects import Case, Chosen, Column, Options, Project
from townkit.model.works import works_that_keep

from .centres import CentreKind
from .households import Emission, dweller_of, fall_with_their_houses, move_out
from .kinds import Building, Compound, Plot, Stall
from .plot_form import Lot, PlotForm
from .shops import Booths
from .take_plot import Buys, steps_out
from .walking import ON_FOOT, Walking, standing_centres

# ---- Its options


@dataclass(frozen=True, eq=False)
class Drawn:
    """What is drawn for a compound before its site is chosen, in metres and degrees."""

    width: float
    depth: float
    scale: float
    sway: float


@dataclass(frozen=True, eq=False)
class Site:
    """Where a compound could be: its ground, its buildings, and the plots that must be bought."""

    lot: Lot
    drawn: Drawn
    ground: Polygon
    buildings: tuple[Polygon, ...]
    bought: tuple[int, ...]
    """The ids of the plots."""
    lived_on: int
    """How many of those somebody lives on."""


@dataclass(frozen=True, eq=False)
class Front:
    """The middle of the front of a lot, the way along the street and the way back from it, each one metre."""

    at: Place
    along: NDArray[np.float64]
    into: NDArray[np.float64]

    def middle(self, back: float) -> Place:
        east, south = np.asarray(self.at) + self.into * back
        return float(east), float(south)

    def rectangle(self, width: float, depth: float) -> Polygon:
        start = np.asarray(self.at)
        corners = [start + self.along * u * width + self.into * v * depth for u, v in CORNERS]
        return Polygon(corners)

    def across(self, half: float) -> LineString:
        """So many metres of the front each way."""
        start = np.asarray(self.at)
        return LineString([start - self.along * half, start + self.along * half])


CORNERS = ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))


def front_of(lot: Lot) -> Front:
    frame = lot.frame
    at = np.asarray(frame.at(0.5, 0))
    along = np.subtract(frame.front_end, frame.front_start)
    into = np.asarray(frame.at(0.5, 1)) - at
    return Front(
        (float(at[0]), float(at[1])), along / max(np.hypot(*along), 1e-9), into / max(np.hypot(*into), 1e-9)
    )


def bought(ask: Ask, plots: Sequence[Plot]) -> tuple[tuple[int, ...], int]:
    """The ids of the plots, and how many are lived on."""
    return tuple(plot.id for plot in plots), sum(dweller_of(ask, plot) is not None for plot in plots)


# ---- What a pack writes


class CompoundBuilding(Parameters):
    """One building of a compound: boxes joined into one outline."""

    use: str
    material: str
    """One of the culture."""
    parts: tuple[tuple[float, float, float, float], ...]
    """Boxes, in metres: along and across from the middle of the group, length and breadth. It faces along."""
    floors: int = param(1, "count", "floors", least=1)
    years: float = param(
        guess(1.0),
        "years",
        "to build it, where it is one part of a works, as in a stronghold. A compound is built in one act",
        least=0,
    )


class Yard(Parameters):
    """Open ground round the buildings: a rectangle behind a front on the street."""

    seldom_set: ClassVar[tuple[str, ...]] = ("free", "bought", "left", "inside")
    """Numbers that `describe` gives on one line, for no pack sets them."""

    width: tuple[float, float] = param((40.0, 50.0), "m", "along the street: least and most", least=1)
    depth: tuple[float, float] = param((40.0, 50.0), "m", "back from it: least and most", least=1)
    free: float = param(guess(0.85), "share", "of it, left by streets and water", least=0, most=1)
    bought: float = param(
        guess(0.35), "share", "of a plot in it, from which on it is bought", least=0, most=1
    )
    left: float = param(guess(0.8), "share", "of it, left by plots not bought", least=0, most=1)
    inside: float = param(guess(2.0), "m", "from the buildings to its edge", least=0)


class FoundCompound(Project[Site]):
    """A compound with its buildings, on ground that may have to be bought. It may be a centre of a kind."""

    seldom_set: ClassVar[tuple[str, ...]] = ("apart", "takes")

    name: str = "found_compound"
    own: ClassVar[tuple[Column, ...]] = (
        Column(
            "taste",
            guess(0.3),
            "whatever else they like about it, drawn for each lot",
            "Liking for the place, drawn by chance",
            PER_HUNDRED,
        ),
        # A price is in points of the score already, so it is taken off as it is.
        Column("price", -1.0, "points paid by `buys` for plots lived on", "Price of the plots"),
    )
    quotes: ClassVar[Mapping[str, str]] = {"plots": "how many plots are bought"}

    title: str
    """Its name if none is left in `names`: `Church`."""
    form: PlotForm
    """That of the people. Its lots are tried as fronts."""
    buildings: tuple[CompoundBuilding, ...]
    yard: Yard | None = None
    """Without it, its ground is cut round the buildings."""
    names: tuple[str, ...] = ()
    """One is drawn that no compound has."""
    ground: str | None = None
    """What covers the yard, if not earth: `paved`."""
    buys: Buys | None = None
    """Without it, nothing is bought."""
    shops: Booths | None = None
    """Small shops round the inside of the yard, which the body lets (`LetShops`). Only with a yard."""
    centre_of: tuple[CentreKind, ...] = ()
    """What people come here for."""
    emits: tuple[Emission, ...] = ()
    """Fields for others to weigh."""
    apart: float = param(0.0, "m", "from its middle, where no lane is cut", least=0)
    facing: float | None = param(
        None,
        "degrees",
        "the bearing its buildings face, 90 to the east. If open, away from the street",
    )
    sway: float = param(0.0, "degrees", "off that, either way", least=0)
    scale: tuple[float, float] = param((1.0, 1.0), "share", "of the size of the buildings", least=0)
    walking: Walking = ON_FOOT
    takes: float = param(guess(4.0), "years", "to build", least=0)
    told: str = "{name} is founded"
    told_again: str = "Another is founded: {name}"
    note: str = "Plots bought: {plots}."
    short: str = ""
    """On the time line, for the first."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.buildings:
            raise ValueError(f"{self} has no buildings")
        if self.shops is not None and self.yard is None:
            raise ValueError(f"{self} has no yard, so there is no room for `shops`")
        for name, sentence in (("told", self.told), ("told_again", self.told_again), ("note", self.note)):
            check_facts(name, sentence, (*TOLD, *self.quotes))

    # ---- What it reads and makes

    @property
    def provides(self) -> tuple[Capability, ...]:
        return self.centre_of

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return tuple(self.walking.ways_to(kind) for kind in self.centre_of)

    def years(self, option: Site) -> float:
        return self.takes

    def facts(self, option: Site) -> Mapping[str, Fact]:
        return {"plots": len(option.bought)}

    # ---- The options

    def options(self, case: Case) -> Options[Site]:
        drawn = self.draw(case.rng)
        lots: list[Lot] = list(case.ask.view(self.form.every_lot))
        if not lots:
            return Options([], Places(np.zeros((0, 2))), {"taste": [], "price": []})
        places = self.places_of(case.ask, lots, drawn)
        streets = [lot.street for lot in lots]
        tastes = np.array([lot.taste for lot in lots])
        rough = case.outlook.score(self.field_weights(str(self)), places).total
        rough += self.weights.numbers["taste"] * tastes
        found: list[tuple[int, Site]] = []
        best = -math.inf
        for row in np.argsort(-rough, kind="stable")[:TRIES].tolist():
            if rough[row] <= best:
                break
            site = self.lay_out(case.ask, lots[row], drawn)
            if site is None:
                continue
            found.append((row, site))
            best = max(best, rough[row] - self.price_of(site))
        rows = [row for row, _ in found]
        return Options(
            [site for _, site in found],
            Places(
                places.middles[rows].reshape(-1, 2),
                places.fronts[rows].reshape(-1, 2),
                [streets[row] for row in rows],
            ),
            {"taste": tastes[rows], "price": [self.price_of(site) for _, site in found]},
        )

    def places_of(self, ask: Ask, lots: Sequence[Lot], drawn: Drawn) -> Places:
        """Every lot as a place: the middle of the yard behind its front, as drawn. `tests/sense.py` takes
        these as what chance may choose from, as the old tool took every lot along the streets."""
        fronts = [front_of(lot) for lot in lots]
        middles = [front.middle(drawn.depth / 2) for front in fronts]
        streets = [lot.street for lot in lots]
        return Places(middles, steps_out(ask, [front.at for front in fronts], streets), streets)

    def draw(self, rng: np.random.Generator) -> Drawn:
        """The size of the yard and of the buildings, and how far they turn from the bearing: once a turn."""
        width, depth = (
            (float(rng.uniform(*span)) for span in (self.yard.width, self.yard.depth))
            if self.yard
            else (0.0, 0.0)
        )
        scale = float(rng.uniform(*self.scale))
        sway = float(rng.uniform(-1, 1)) * self.sway
        return Drawn(width, depth, scale, sway)

    def price_of(self, site: Site) -> float:
        """Plots that nobody lives on go for nothing."""
        return 0.0 if self.buys is None else self.buys.price * site.lived_on

    # ---- Where it fits

    def lay_out(self, ask: Ask, lot: Lot, drawn: Drawn) -> Site | None:
        """The ground, buildings and plots to buy at one lot, or None if they do not fit."""
        front = front_of(lot)
        if self.yard is None:
            return self.cut_round(ask, lot, front, drawn)
        return self.in_a_yard(ask, lot, front, drawn, self.yard)

    def in_a_yard(self, ask: Ask, lot: Lot, front: Front, drawn: Drawn, yard: Yard) -> Site | None:
        """A plot mostly inside the yard is bought whole, and the yard bends round the others."""
        rectangle = front.rectangle(drawn.width, drawn.depth)
        if not ask.ground(Ground).outline.contains(rectangle):
            return None
        solid = self.what_stays(ask, rectangle)
        ground = largest(rectangle.difference(solid))
        if ground.area < yard.free * rectangle.area:
            return None
        near = ask.near(Plot, ground, 0)
        taken = [plot for plot in near if plot.geom.intersection(ground).area > yard.bought * plot.geom.area]
        if not self.may_buy(taken):
            return None
        ground = shapely.union_all([ground, *(plot.geom.buffer(0.4) for plot in taken)]).buffer(1).buffer(-1)
        others = [plot.geom.buffer(0.3) for plot in ask.near(Plot, ground, 0) if plot not in taken]
        ground = largest(ground.difference(shapely.union_all([solid, *others])))
        if ground.area < yard.left * rectangle.area:
            return None
        # No slivers between neighbours.
        smooth = Polygon(ground.exterior).buffer(-2, join_style="mitre").buffer(2, join_style="mitre")
        ground = largest(smooth.intersection(ground))
        if ground.is_empty or ground.distance(front.across(0.12 * drawn.width)) > OPENS:
            return None
        outlines = self.footprints(front, drawn)
        room = ground.buffer(-yard.inside)
        middle = ground.centroid
        for east, south in NUDGES:
            put = [affinity.translate(one, middle.x + east, middle.y + south) for one in outlines]
            if all(room.contains(one) for one in put):
                return Site(lot, drawn, ground, tuple(put), *bought(ask, taken))
        return None

    def cut_round(self, ask: Ask, lot: Lot, front: Front, drawn: Drawn) -> Site | None:
        """The buildings stand with a corner on the street, and their ground is cut round them."""
        outlines = self.footprints(front, drawn)
        hull = largest(shapely.union_all(outlines).convex_hull)
        corners = np.array(hull.exterior.coords)
        back = -(corners @ front.into)
        shift = np.asarray(front.at) + front.into * (back.max() + 0.3)
        if self.facing is not None:
            nearest = corners[back > back.max() - 0.5]
            shift -= front.along * float((nearest @ front.along).mean())
        outlines = [affinity.translate(one, *shift) for one in outlines]
        hull = affinity.translate(hull, *shift)
        if not ask.ground(Ground).outline.contains(hull):
            return None
        way_in = shapely.union_all([front.across(3.0), hull.centroid]).convex_hull
        ground = largest(shapely.union_all([hull.buffer(0.5, join_style="mitre"), way_in]))
        solid = self.what_stays(ask, ground)
        near = ask.near(Plot, ground, 0)
        taken = [plot for plot in near if plot.geom.intersection(hull).area > SLIVER]
        if not self.may_buy(taken):
            return None
        ground = largest(
            ground.difference(shapely.union_all([solid, *(p.geom for p in near if p not in taken)]))
        )
        if ground.is_empty or ground.distance(Point(front.at)) > CORNER:
            return None
        if any(one.difference(ground).area > SLIVER for one in outlines):
            return None
        within = [one if ground.contains(one) else largest(one.intersection(ground)) for one in outlines]
        return Site(lot, drawn, ground, tuple(within), *bought(ask, taken))

    def what_stays(self, ask: Ask, near: Polygon) -> BaseGeometry:
        """Water, streets, yards and halls, and ground kept for a works, each with the room left round it."""
        kept = [works.geom for works in works_that_keep(ask, near)]
        return shapely.union_all([*self.form.lasting(ask, near), *kept])

    def may_buy(self, plots: Sequence[Plot]) -> bool:
        return len(plots) <= (self.buys.most if self.buys else 0)

    def footprints(self, front: Front, drawn: Drawn) -> list[Polygon]:
        """The buildings about the place (0, 0), turned to their bearing, or away from the street."""
        if self.facing is None:
            angle = math.degrees(math.atan2(front.into[1], front.into[0])) + drawn.sway
        else:
            angle = self.facing - 90 + drawn.sway
        found: list[Polygon] = []
        for building in self.buildings:
            boxes = [
                box(x - long / 2, y - wide / 2, x + long / 2, y + wide / 2)
                for x, y, long, wide in building.parts
            ]
            outline = affinity.scale(shapely.union_all(boxes), drawn.scale, drawn.scale, origin=(0, 0))
            found.append(largest(affinity.rotate(outline, angle, origin=(0, 0))))
        return found

    # ---- Carrying out

    def carry_out(self, tx: Transaction, chosen: Chosen[Site]) -> None:
        site = self.lay_out(tx.ask, chosen.option.lot, chosen.option.drawn)
        if site is None:
            tx.give_up("there is no room for it any more")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        plots = [tx.ask.find(Plot, one) for one in site.bought]
        for plot in plots:
            self.clear(tx, plot, Reason(f"{key}.bought"))
        before = {compound.title for compound in tx.ask.ever(Compound)}
        name = self.name_for(tx.ask, chosen.rng)
        compound = tx.replace(
            plots,
            Compound,
            title=name,
            geom=site.ground,
            road=site.lot.street,
            ground=self.ground,
            centre_of=self.centre_of,
            apart=self.apart,
            emits=self.emits,
            stalls=self.booths(site, chosen.rng),
        )
        for building, outline in zip(self.buildings, site.buildings, strict=True):
            tx.add(
                Building,
                geom=outline,
                plot=compound.id,
                material=building.material,
                use=building.use,
                floors=building.floors,
            )
        self.take_seat(tx, chosen.who, compound)
        first = not before.intersection((*self.names, self.title))
        facts: dict[str, Fact] = {"name": name, "plots": len(plots)}
        title = Reason(f"{key}.told" if first else f"{key}.told_again", facts)
        short = Reason(f"{key}.short") if first and self.short else None
        # A compound is marked as the old ones were: it gives way to the great works and what happened.
        tx.tell(title, Reason(f"{key}.note", facts), short=short, minor=True)

    def booths(self, site: Site, rng: np.random.Generator) -> tuple[Stall, ...]:
        """The old `booths`, round the inside of the yard, clear of the way in from the street."""
        if self.shops is None:
            return ()
        front = front_of(site.lot)
        middle = site.ground.centroid
        way_in = LineString([np.asarray(front.at) - front.into, (middle.x, middle.y)])
        return self.shops.lay_out(site.ground, site.buildings, way_in, site.lot.street, rng)

    def clear(self, tx: Transaction, plot: Plot, why: Reason) -> None:
        """Those who live there sell, and want a home again. What stands on it is pulled down."""
        seller = dweller_of(tx.ask, plot)
        if seller:
            move_out(tx, seller)
        for building in tx.ask.near(Building, plot.geom, 0):
            if building.plot == plot.id:
                tx.end(building, why)
        fall_with_their_houses(tx, why)
        tx.end(plot, why)

    def name_for(self, ask: Ask, rng: np.random.Generator) -> str:
        taken = {compound.title for compound in ask.standing(Compound)}
        free = [name for name in self.names if name not in taken]
        return free[int(rng.integers(len(free)))] if free else self.title

    def take_seat(self, tx: Transaction, who: Group, compound: Compound) -> None:
        """A body that has no seat has it in the first compound it founds."""
        if isinstance(who, Actor) and isinstance(who.sort, Body) and who.seat is None:
            tx.change(who).seat = compound.id

    def sentences(self, key: str) -> dict[str, str]:
        told = {f"{key}.told": self.told, f"{key}.told_again": self.told_again, f"{key}.note": self.note}
        short = {f"{key}.short": self.short} if self.short else {}
        bought = {f"{key}.bought": self.buys.because} if self.buys else {}
        return super().sentences(key) | told | short | bought


TRIES = 400
"""Lots tried at most, the best first, for room. Fewer cost less time, and may miss a site."""
TOLD = ("name",)
"""What the sentences of the log may name besides `quotes`: the name it was given."""
OPENS = 0.5
"""Metres: how near the yard must come to the middle of its front, or it does not open on the street."""
CORNER = 0.8
"""Metres: how near ground that is cut round the buildings must come to its front."""
SLIVER = 1.0
"""Square metres of a plot that a building may touch without its being bought."""
NUDGES = sorted(
    ((float(east), float(south)) for east in range(-12, 13, 3) for south in range(-12, 13, 3)),
    key=lambda shift: shift[0] ** 2 + shift[1] ** 2,
)
"""Metres from the middle of the yard where the buildings are tried, the nearest first."""


# ---- Why it is wanted


class Unserved(Cause):
    """Households are unserved by the centres of a kind: more than these serve, `serves` for each that stands,
    or more who live further than `reach` on foot from the nearest. Whichever is more counts.

    The lack is the unserved, in so many `serves`. Fewer than that is a want too, which they wait for longer:
    the old generator gave a compound a chance in each turn of so much for each household unserved.
    """

    compound: FoundCompound
    """What the body founds. The kind is its first in `centre_of`."""
    serves: float = param(guess(160.0), "households", "how many one centre of the kind serves", least=1)
    reach: float = param(
        guess(800.0),
        "m",
        "a walk to the nearest one, along streets, beyond which a household is unserved",
        least=0,
    )

    most: float = param(
        math.inf,
        "count",
        "of the kind that may stand: once so many stand, nobody is unserved. 1 is one for the whole town",
        least=1,
    )

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.compound.centre_of:
            raise ValueError(
                f"{self.compound} ('{self.compound.title}') is a centre of no kind, so nobody can be "
                "unserved by it. Give it one: `centre_of=(FAITH,)`, or a kind of the pack's own, made as "
                '`CentreKind("centre.baths", "a bathhouse")`. The first of `centre_of` is the one counted'
            )

    @property
    def kind(self) -> CentreKind:
        return self.compound.centre_of[0]

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        return Lack(self.unserved(eyes) / self.serves)

    def unserved(self, eyes: Eyes) -> float:
        homes = [plot for plot in eyes.ask.standing(Plot) if plot.is_lived_on]
        standing = len(standing_centres(eyes.ask, self.kind))
        if not homes or standing >= self.most:
            return 0.0
        too_many = len(homes) - standing * self.serves
        ground = eyes.ask.ground(Ground)
        fronts = ground.cells_at([plot.frame.at(0.5, 0) for plot in homes])
        walks: Numbers = eyes.outlook.view(self.compound.walking.ways_to(self.kind)).distance[fronts]
        too_far = int((walks > self.reach).sum())
        return float(max(too_many, too_far, 0))

    def __str__(self) -> str:
        kind, serves, reach = self.kind.short, self.serves, self.reach
        fewer = f", while fewer than {self.most:g} stand" if self.most < math.inf else ""
        beyond = f"or some beyond {reach:g} m on foot of one{fewer}"
        return f"more households than {serves:g} for each '{kind}', {beyond}"


def unserved(compound: FoundCompound, **numbers: float) -> Unserved:
    """A cause for an aim with `FoundCompound`: households are unserved by its kind of centre, the first of
    its `centre_of`. They are those beyond `serves` households (160) for each centre of the kind that stands,
    or those who live further than `reach` metres (800) on foot along the streets from the nearest one,
    whichever are more. The lack is the unserved in so many `serves`: the aim's `patience` is how many years
    they wait when one centre's worth is unserved, and they wait longer for fewer. `most` (no limit) is how
    many may stand: with `most=1` there is one for the whole town, wanted more as the town grows. A kind of
    centre is a `CentreKind`: one of those listed below, or one of the pack's own."""
    return Unserved(compound=compound, **numbers)
