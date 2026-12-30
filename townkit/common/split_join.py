"""Plots split in two, and two joined into one.

    BuildHouse(
        ...,
        split=Split(wider_than=10.4, because="Split in two as rents rose"),
        join=JoinPlots(up_to=24, rate="plot.merge_rate", because="A neighbour bought a plot left empty"),
    )

These are the old generator's rules (`rivertown/town.py`: `age`, `split`, `merge`, `vacant`). Each is a choice
of a household, about its own plot, and is made in one act.

**When a house is worn out**, its heirs choose what to do with the plot, in the act in which they build again
(`change_hands.hand_over`). Near the heart, a plot wider than `wider_than` may be split, by a chance that
grows with the town: the heirs live on one half, and a newcomer builds on the other. Else, while the times
say that plots are bought up (`rate`, a condition), the heirs may buy the plot next door, if the two together
are no wider than `up_to`; who lived there leaves the town. Else the plot changes hands as before. A craft
does neither, as in the old generator.

**A plot that stands empty** may be bought by a neighbour, now and then (`empty`, a chance in a year). The two
become one plot; the neighbour's house stays, and what is built beside it, as the same walls on the new plot.
"""

import math
from collections.abc import Callable
from functools import cached_property
from typing import Any, ClassVar, NamedTuple

from shapely import Polygon

from townkit.ground.ground import Ground
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.views import View
from townkit.model.actors import Actor, members_of
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Options, Project

from .centres import HEART
from .frame import Frame
from .households import (
    Craft,
    Household,
    Households,
    dweller_of,
    fall_with_their_houses,
    home_of,
    house_on,
    households,
    leave,
    move_in,
    outbuildings_on,
)
from .kinds import Building, Plot
from .plot_form import PlotForm
from .walking import ON_FOOT, Walking

TOUCH = 0.6
"""Metres between the front corners of two plots that lie side by side in one row."""

type Built = tuple[Plot, Household, Reason]
"""A plot that wants a house, who builds it, and why."""


class Joined(NamedTuple):
    """Two plots side by side, and what they make together."""

    other: Plot
    """The one that is bought."""
    both: tuple[Plot, Plot]
    frame: Frame
    geom: Polygon


# ---- Split


class Split(Parameters):
    """Near the heart, a wide plot whose house is worn out is split in two along the street. The heirs build
    on one half, and a newcomer on the other."""

    because: str
    """Why the plot ended, and why the halves and their houses are there."""
    wider_than: float = param(guess(10.4), "m", "of front, the narrowest plot that is split", least=0)
    within: float = param(guess(330.0), "m", "a walk to the heart within which plots are split", least=0)
    often: float = param(
        guess(0.3),
        "share",
        "of such plots, split when the house is worn out, in a full town",
        least=0,
        most=1,
    )
    full: float = param(guess(215.0), "households", "of a full town; the chance grows with fullness", least=1)
    half: float = param(guess(60.0), "m2", "the smallest half", least=0)
    walking: Walking = ON_FOOT

    seldom_set: ClassVar[tuple[str, ...]] = ("within", "full", "half")


def split_up(tx: Transaction, chosen: Chosen[Plot], heirs: Household, split: Split, key: str) -> list[Built]:
    """The two halves, if the plot is split now, with the heirs on the first and a newcomer on the second.
    Else nothing, and nothing has changed."""
    ask = tx.ask
    plot = chosen.option
    sort = chosen.case.want.actor.sort
    form = home_form(sort)
    if form is None or not isinstance(sort, Households) or plot.frame.width <= split.wider_than:
        return []
    walk = walk_to_heart(ask, chosen.case.outlook, split.walking, plot)
    chance = split.often * ask.view(households) / split.full
    if walk > split.within or ask.draws_of(plot, f"a split in {ask.year}").random() >= chance:
        return []
    halves = form.halves(plot)
    if any(half.area < split.half for _, half in halves):
        return []
    why = Reason(f"{key}.split", {"metres": round(plot.frame.width, 1), "walk": round(walk)})
    tx.end(plot, why)
    made = [
        tx.replace([plot], Plot, cause=why, geom=half, frame=frame, road=plot.road) for frame, half in halves
    ]
    first, second = made
    means = float(ask.draws_of(plot, f"halves of {ask.year}").random() ** sort.few_rich)
    name = f"{chosen.case.want.actor.name} {ask.year} for half of plot {plot.id}"
    newcomer = tx.add(Household, cause=why, name=name, belongs_to=heirs.belongs_to, means=means)
    move_in(tx, heirs, first)
    move_in(tx, newcomer, second)
    return [(first, heirs, why), (second, newcomer, why)]


def home_form(sort: Any) -> PlotForm | None:  # noqa: ANN401  Any sort of actor may be asked.
    """The plot form of a people, by the home of its households."""
    # Here and not at the top, for a plot is taken with a house.
    from .take_plot import TakePlot

    if not isinstance(sort, Households) or not isinstance(sort.home, TakePlot):
        return None
    return sort.home.form


def walk_to_heart(ask: Ask, outlook: Outlook, walking: Walking, plot: Plot) -> float:
    doorstep = ask.ground(Ground).cell_at(plot.frame.at(0.5, 0))
    return float(outlook.view(walking.ways_to(HEART)).distance[doorstep])


# ---- Join


class JoinPlots(Project[Plot]):
    """A household buys the plot next door, and the two become one. Heirs may do so when their house is worn
    out, by `rate`. A neighbour of an empty plot does so now and then, and keeps its house."""

    seldom_set: ClassVar[tuple[str, ...]] = ("takes",)

    name: str = "join_plots"
    joined: str
    """Why heirs who bought the plot next door have a new plot and house, and why those who sold left."""
    up_to: float = param(guess(24.0), "m", "of front, the widest that two plots may be together", least=0)
    rate: str = ""
    """The condition of the times: the share of heirs who buy the plot next door when their house is worn
    out. Without one, none do."""
    empty: float = param(
        guess(0.012), "share", "of empty plots beside a house, bought by the neighbour in a year", least=0
    )
    takes: float = param(guess(0.5), "years", "to buy it and pull down the fence", least=0)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.the_times,) if self.rate else ()

    @cached_property
    def the_times(self) -> View[float]:
        def work_out(ask: Ask) -> float:
            return ask.condition(self.rate)

        return View(f"the condition read by {self}", work_out, depends=(), conditions=[self.rate])

    def options(self, case: Case) -> Options[Plot]:
        own = [
            (plot, one)
            for one in case.want.members
            if isinstance(one, Household) and (plot := home_of(case.ask, one))
        ]
        return Options([plot for plot, _ in own], only_for=[one for _, one in own])

    def years(self, option: Plot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Plot]) -> None:
        plot = chosen.option
        house = house_on(tx.ask, plot)
        if house is None:
            tx.give_up("the house is gone")
        form = home_form(chosen.case.want.actor.sort)
        found = None if form is None else beside(tx.ask, form, plot, self.up_to, is_empty)
        if found is None:
            tx.give_up("no plot beside it stands empty")
        household = tx.ask.find(Household, chosen.who.id)
        why = chosen.reason
        pull_down(tx, found.other, why)
        kept = outbuildings_on(tx.ask, plot)
        new = tx.replace(found.both, Plot, geom=found.geom, frame=found.frame, road=plot.road)
        # The same walls stand on the new plot. A house names the plot it stands on, which must be older.
        for one in [house, *kept]:
            tx.replace(
                [one],
                Building,
                geom=one.geom,
                plot=new.id,
                material=one.material,
                use=one.use,
                floors=one.floors,
                trade=one.trade,
                door=one.door,
                spans=one.spans,
                walls_since=one.built_in,
                outbuilding=one.outbuilding,
            )
        move_in(tx, household, new)


def join_up(
    tx: Transaction, chosen: Chosen[Plot], heirs: Household, join: JoinPlots, key: str
) -> list[Built]:
    """The joined plot, if the heirs buy the plot next door now. Else nothing, and nothing has changed."""
    ask = tx.ask
    plot = chosen.option
    rate = ask.condition(join.rate) if join.rate else 0.0
    if rate <= 0 or ask.draws_of(plot, f"a join in {ask.year}").random() >= rate:
        return []
    form = home_form(chosen.case.want.actor.sort)
    found = None if form is None else beside(ask, form, plot, join.up_to, for_sale)
    if found is None:
        return []
    why = Reason(f"{key}.joined", {"metres": round(found.frame.width, 1)})
    seller = dweller_of(ask, found.other)
    pull_down(tx, found.other, why)
    if seller:
        leave(tx, seller, why)
    for one in found.both:
        tx.end(one, why)
    new = tx.replace(found.both, Plot, cause=why, geom=found.geom, frame=found.frame, road=plot.road)
    move_in(tx, heirs, new)
    return [(new, heirs, why)]


def for_sale(ask: Ask, plot: Plot) -> bool:
    """Whether heirs may buy it: nobody lives there, or a household without a craft, in a house."""
    if not plot.is_lived_on:
        return True
    one = dweller_of(ask, plot)
    return one is not None and one.craft is None and house_on(ask, plot) is not None


def is_empty(ask: Ask, plot: Plot) -> bool:
    return not plot.is_lived_on


def lived_in(ask: Ask, plot: Plot) -> bool:
    return plot.is_lived_on and house_on(ask, plot) is not None


def beside(
    ask: Ask, form: PlotForm, plot: Plot, up_to: float, ok: Callable[[Ask, Plot], bool]
) -> Joined | None:
    """The first plot in the same row, on either side, for which `ok` holds, and that may be joined to this
    one, with the plot and frame they would make. The first by its id, as in the old generator."""
    for other in sorted(ask.near(Plot, plot.geom, 1.0), key=lambda one: one.id):
        if other.id == plot.id or other.road != plot.road or not ok(ask, other):
            continue
        if plot.frame.width + other.frame.width >= up_to:
            continue
        for first, second in ((plot, other), (other, plot)):
            if math.dist(first.frame.front_end, second.frame.front_start) >= TOUCH:
                continue
            around = [
                one.geom
                for one in ask.near(Plot, first.geom.union(second.geom), 0)
                if one.id not in (first.id, second.id)
            ]
            made = form.joined(first, second, around)
            if made is not None:
                return Joined(other, (first, second), *made)
    return None


def pull_down(tx: Transaction, plot: Plot, why: Reason) -> None:
    """What stands on a plot that is joined to another, and is not kept, is pulled down."""
    if house := house_on(tx.ask, plot):
        tx.end(house, why)
        fall_with_their_houses(tx, why)


# ---- Who wants to buy an empty plot


class EmptyNextDoor(Cause):
    """Households beside a plot that stands empty, whose chance to buy it came up this year."""

    join: JoinPlots
    craft: Craft | None = None

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        ask = eyes.ask
        chance = 1 - math.exp(-self.join.empty * eyes.years)
        form = home_form(actor.sort) if isinstance(actor, Actor) else None
        if form is None:
            return Lack(0)
        mine = {
            one.home: one
            for one in members_of(ask, actor, Household)
            if one.craft is self.craft and one.home is not None
        }
        lacking: dict[int, Household] = {}
        for plot in ask.standing(Plot):
            if (
                plot.is_lived_on
                or ask.draws_of(plot, f"bought by a neighbour in {ask.year}").random() >= chance
            ):
                continue
            found = beside(
                ask, form, plot, self.join.up_to, lambda ask, other: other.id in mine and lived_in(ask, other)
            )
            if found is not None:
                one = mine[found.other.id]
                lacking[one.id] = one
        return Lack(1 if lacking else 0, tuple(lacking.values()))

    def __str__(self) -> str:
        return f"a plot beside a {self.craft.name if self.craft else 'household'} stands empty"
