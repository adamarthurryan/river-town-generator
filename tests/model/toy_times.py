"""Toy nature and toy times: a stream that takes its bank, an earthquake, fire, wear, a plague, and people who
come. And a town by the stream for them to work on. The first of each is a pattern to copy."""

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import shapely
from shapely import Point
from shapely.affinity import scale

from tests.ground.hand_made_sites import SMALL, valley
from tests.model.small_world import add_plot, make_street, put_heart
from tests.model.stand_ins import founded
from tests.model.toy_projects import Lot, TakePlace, is_free, lots
from townkit.common.consequences import InATown
from townkit.common.fields import fields_of_every_town
from townkit.common.households import Household, Households, move_in
from townkit.common.kinds import Building, Plot
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.ground.process import Effect, Falls, Harm, Process, happens
from townkit.kernel.ask import Ask
from townkit.kernel.change import Check, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.params import guess, param
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Body
from townkit.model.fabric import Fabric, Piece
from townkit.model.fields import Fields
from townkit.model.projects import Case, Chosen, Options
from townkit.model.times import (
    Blow,
    Context,
    Course,
    Dated,
    Era,
    Measures,
    Newcomers,
    Shift,
    Shock,
    Toll,
)
from townkit.model.turn import Run

# ---- Nature, which is handed the ground


@dataclass
class Undercut:
    """What the stream remembers."""

    years: float = 0.0
    """Since its bank last gave way."""


class RestlessBank(Process[Ground]):
    """Now and then a stream takes a piece of its bank, anywhere along it. The longer ago the last time was,
    the likelier it is."""

    name: str = "restless_bank"
    title: str = "the stream"
    because: str = "The stream undercut its bank, and took it"
    lost: str = "Land the stream took"

    ripe: float = param(
        guess(60.0), "years", "when a bank has stood so long, it goes once in `often`", least=1
    )
    often: float = param(guess(40.0), "years", "between two times, for a bank that is ripe", least=1)
    length: tuple[float, float] = param(guess((70.0, 130.0)), "m", "along the stream", least=1)
    width: tuple[float, float] = param(guess((14.0, 30.0)), "m", "how far into the land", least=1)

    def begin(self, sees: Ground, rng: np.random.Generator) -> Undercut:
        return Undercut()

    def step(self, state: Undercut, sees: Ground, clock: Clock, rng: np.random.Generator) -> Iterable[Effect]:
        state.years += clock.passed / clock.dates_per_year
        if not happens(rng, clock, state.years / self.ripe / self.often):
            return
        state.years = 0
        banks = shapely.intersection(sees.water_outline.boundary, sees.outline.buffer(-1))
        place = shapely.line_interpolate_point(shapely.line_merge(banks), rng.random(), normalized=True)
        piece = scale(place.buffer(1), rng.uniform(*self.length) / 2, rng.uniform(*self.width))
        yield sees.sink(shapely.intersection(piece, sees.outline), depth=1.5)


class Earthquake(Process[Ground]):
    """It shakes all the land at once, and slopes the most."""

    name: str = "earthquake"
    title: str = "an earthquake"
    because: str = "The ground shook, and it fell"

    each_year: float = param(guess(0.01), "a year", "how often the ground shakes", least=0)
    strength: float = param(guess(0.3), "share", "of the houses on level ground that fall", least=0, most=1)

    def step(self, state: None, sees: Ground, clock: Clock, rng: np.random.Generator) -> Iterable[Effect]:
        if happens(rng, clock, self.each_year):
            yield Harm(np.minimum(1, self.strength * (1 + 5 * sees.slope)))


# ---- Fire and wear, which are handed what is built


class Fire(Process[Fabric]):
    """It begins in any house, so a larger town burns more often. It leaps to what stands close."""

    name: str = "fire"
    title: str = "a fire"
    because: str = "It burned down"

    each_house: float = param(
        guess(0.0004), "a year", "how often a fire gets out of hand in a house", least=0
    )
    leaps: float = param(guess(12.0), "m", "how wide a gap it can cross", least=0)
    catches: float = param(guess(0.6), "share", "the chance that it does, each time", least=0, most=1)

    def step(self, state: None, sees: Fabric, clock: Clock, rng: np.random.Generator) -> Iterable[Effect]:
        if not happens(rng, clock, self.each_house * len(sees.pieces)):
            return
        whole = [sees.pieces[int(rng.integers(len(sees.pieces)))]]
        burning = list(whole)
        while burning:
            here = burning.pop()
            for other in sees.pieces:
                near = other not in whole and other.outline.distance(here.outline) <= self.leaps
                if near and rng.random() < self.catches:
                    whole.append(other)
                    burning.append(other)
        yield Falls({one.id: 1.0 for one in whole})


class Wear(Process[Fabric]):
    """A house falls between two ages, any year being as likely, and sooner if nobody keeps it up. It draws
    nothing itself: it says how likely it is that one of this age does not last another turn."""

    name: str = "wear"
    title: str = "time"
    because: str = "Worn out"

    lasts: tuple[float, float] = param(guess((60.0, 110.0)), "years", "the least and the most", least=1)
    left: float = param(guess(30.0), "years", "how long one lasts that nobody keeps up", least=1)

    def step(self, state: None, sees: Fabric, clock: Clock, rng: np.random.Generator) -> Iterable[Effect]:
        yield Falls({piece.id: self.chance(piece, clock) for piece in sees.pieces})

    def chance(self, piece: Piece, clock: Clock) -> float:
        first, last = self.lasts
        age = clock.now - piece.since
        worn = min(age - first, clock.passed) / (last - age + clock.passed) if first < age < last else 0
        gone = 1 if age >= last else worn
        return gone if piece.left is None else max(gone, 1 - math.exp(-clock.passed / self.left))


# ---- The times, which are handed a few numbers


class Plague(Shock):
    """It comes in some years only, and sooner where many live. Crowded homes are hit the most. Fewer people
    look for a place in a town for long after."""

    name: str = "plague"
    title: str = "the plague"
    because: str = "Died of the plague"
    first: int = param(1040, "year", "from when on it goes about")
    last: int = param(1080, "year", "until when")
    each_year: float = param(guess(0.05), "a year", "how often it reaches a town of 100 households", least=0)
    share: tuple[float, float] = param(guess((0.25, 0.5)), "share", "of all who die", least=0, most=1)

    @property
    def conditions(self) -> tuple[str, ...]:
        return ("arrivals",)

    def strike(
        self,
        state: None,
        measures: Measures,
        conditions: Mapping[str, float],
        clock: Clock,
        rng: np.random.Generator,
    ) -> Iterable[Blow]:
        comes = happens(rng, clock, self.each_year * measures.households / 100)
        if comes and self.first <= clock.now <= self.last:
            yield Toll(rng.uniform(*self.share))
            yield Shift("arrivals", by=-0.5 * conditions["arrivals"], years=60)


class Arriving(Shock):
    """Not a shock at all, but it fits: as many come each turn as there are too few."""

    name: str = "arriving"
    title: str = "people looking for a living"
    because: str = "There was room here"

    until: int = param(9999, "year", "the last in which anybody comes")

    @property
    def conditions(self) -> tuple[str, ...]:
        return ("arrivals",)

    def strike(
        self,
        state: None,
        measures: Measures,
        conditions: Mapping[str, float],
        clock: Clock,
        rng: np.random.Generator,
    ) -> Iterable[Blow]:
        missing = round(conditions["arrivals"]) - measures.households
        if missing > 0 and clock.now <= self.until:
            yield Newcomers(missing)


class Curve(Course):
    """A condition with a course of its own: slow, fast, and slow again."""

    most: float = param(60.0, "as the condition", "where it ends")
    middle: float = param(1020.0, "year", "when it is half way")
    width: float = param(12.0, "years", "how long the fast part takes", least=1)

    def at(self, drawn: None, year: int) -> float:
        return self.most / (1 + math.exp(-(year - self.middle) / self.width))


# ---- A town by the stream


class Settle(TakePlace):
    """As its base, with a house. A plot that somebody has left will do too, with a house or without."""

    def options(self, case: Case) -> Options[Lot]:
        free = [lot for lot in case.ask.view(lots) if empty_plot(case.ask, lot) or is_free(case.ask, lot)]
        places = Places(
            [lot.middle for lot in free], [lot.front for lot in free], [lot.street for lot in free]
        )
        return Options(free, places)

    def carry_out(self, tx: Transaction, chosen: Chosen[Lot]) -> None:
        plot = empty_plot(tx.ask, chosen.option)
        if plot is None:
            if not is_free(tx.ask, chosen.option):
                tx.give_up("somebody has built there since")
            plot = add_plot(tx, chosen.option.middle, road=chosen.option.street)
            house = plot.geom.buffer(-1.5, join_style="mitre")
            tx.add(Building, geom=house, plot=plot.id, material="timber", use="house", floors=1)
        move_in(tx, tx.ask.find(Household, chosen.who.id), plot)


def empty_plot(ask: Ask, lot: Lot) -> Plot | None:
    for plot in ask.near(Plot, Point(lot.middle), 0):
        if not plot.is_lived_on:
            return plot
    return None


PEOPLE = Households(
    name="household",
    title="household",
    home=Settle(
        needs={"near.heart": 4.0, "traffic": 0.4, "neighbours": 0.5, "density": -1.2, "steepness": -9.0}
    ),
)

ARRIVALS = Curve(name="arrivals", meaning="how many households would live in this town")
TRADE = Dated(
    name="trade",
    meaning="how much passes, next to the first year",
    eras=(Era(title="Trade picks up", start=1000, full=1100, to=3.0, spread=10),),
)
PLAGUE = Plague(exposure={"density": 1.0})
QUIET = Context(name="quiet times", conditions=(ARRIVALS, TRADE), shocks=(Arriving(),))
SICKLY = Context(name="sickly times", conditions=(ARRIVALS, TRADE), shocks=(Arriving(), PLAGUE))


def by_the_stream(
    *,
    nature: Sequence[Process[Ground]] = (),
    on_fabric: Sequence[Process[Fabric]] = (),
    context: Context = QUIET,
    bodies: Sequence[Body] = (),
    seed: int = 1,
    step: int = 5,
    last: int = 1100,
    checks: Sequence[Check] = (),
) -> Run:
    """A street along the bank, two lanes up the hill, and the heart between them."""
    site = valley()
    world = World(
        site.make(seed=1, size=SMALL).ground, Clock(first=1000, last=last, step=step), seed, checks=checks
    )
    make_street(world, (0, 66), (420, 66), through=20)
    make_street(world, (150, 66), (150, 290))
    make_street(world, (270, 66), (270, 290))
    put_heart(world, (210, 66))
    sorts = ActorSorts("the toy culture", [PEOPLE, *bodies])
    for sort in (PEOPLE, *bodies):
        founded(world, sort)
    return Run(
        world,
        nature=nature,
        on_fabric=on_fabric,
        context=context,
        sorts=sorts,
        fields=Fields(fields_of_every_town()),
        consequences=InATown(),
    )
