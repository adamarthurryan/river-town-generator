"""A household takes a plot, builds a house on it and lives there.

    home = TakePlot(
        because="A dry spot near the first houses",
        form=STRIPS,
        house=HOUSE,
        needs={"near.heart": 3.2, "steepness": -9.0},
    )

The options are all lots along the streets that are free now, and all plots that stand empty, with a house or
without, from which a street leads out of the town (`way_out.reached`): nobody makes a home where the old
generator would have given one up (`losses.give_up`). They are weighed in one table. A craft has a `TakePlot`
too, with needs and a house of its own. All of a people use one plot form, or each would divide the streets in
another way.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import field
from functools import cached_property
from typing import Any, ClassVar

import numpy as np
import shapely

from townkit.ground.field import PER_HUNDRED, Places
from townkit.ground.maps import Marks, Numbers, Place
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.views import View
from townkit.model.fields import Weights
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Column, Options

from .build_house import BuildHouse
from .households import FindHome, Household, dweller_of, fall_with_their_houses, house_on, move_in, move_out
from .kinds import Plot, Road
from .plot_form import Lot, PlotForm
from .way_out import reached

MIDDLE = 0.4
"""How far back on a plot people live and work, as a share of its depth: there its slope is read."""


def steps_out(ask: Ask, fronts: Sequence[Place], streets: Sequence[int]) -> Numbers:
    """Where one steps out of each front into the middle of its street, with a line for each.

    The front of a plot may lie in the cell beside the street, and then a walk from it would begin with some
    30 metres over rough ground, for this lot and not for the next.
    """
    if not fronts:
        return np.zeros((0, 2))
    lines = np.array([ask.find(Road, street).geom for street in streets], object)
    points = shapely.points(np.array(fronts, float).reshape(-1, 2))
    steps = shapely.line_interpolate_point(lines, shapely.line_locate_point(lines, points))
    return shapely.get_coordinates(steps).reshape(-1, 2)


class Buys(Parameters):
    """Who buys out those who live where they want to be, pulls their houses down, and builds. Those who sold
    want a home again. A craft buys out one poorer household without a craft, and a compound up to `most`
    plots, those nobody lives on for nothing."""

    because: str
    """Why the house of those who sold ended."""
    price: float = param(guess(0.8), "points", "what buying out a household takes off the score of its place")
    most: int = param(1, "plots", "bought at most. A household buys one", least=0)


class TakePlot(FindHome[Lot | Plot]):
    """A household takes a plot along a street, and builds on it. The richest choose first, for they can pay
    for the best place."""

    seldom_set: ClassVar[tuple[str, ...]] = ("takes",)

    name: str = "take_plot"
    own: ClassVar[tuple[Column, ...]] = (
        Column(
            "taste",
            guess(0.5),
            "whatever else people like about it, drawn for each place",
            "Personal liking for the place, drawn by chance",
            PER_HUNDRED,
        ),
        # A price is in points of the score already, so it is taken off as it is.
        Column(
            "price",
            -1.0,
            "points paid by `buys`, 0 where the place is free",
            "Price of buying out who lived there",
        ),
    )

    form: PlotForm
    """One object for all who settle here, or they would divide the same streets in two ways."""
    house: BuildHouse
    lean: Mapping[str, float] = field(default_factory=dict[str, float])
    """Weights that a household of means m adds (2m - 1) times to `needs`: the rich add them, the poor take
    them off. `{"land_value": 1.0}`."""
    buys: Buys | None = None
    """For a craft that may buy out a poorer household."""
    takes: float = param(guess(0.5), "years", "from choosing a place to living there", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.buys is not None and self.buys.most != 1:
            raise ValueError(
                f"{self}: a household buys one plot, and `most` of its `buys` is {self.buys.most}"
            )

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return self.house.reads

    def options(self, case: Case) -> Options[Lot | Plot]:
        free, places, tastes = self.free_places(case.ask)
        if self.buys is None:
            return Options(free, places, {"taste": tastes, "price": np.zeros(len(free))})
        sold, sellers = self.for_sale(case.ask)
        where, more_tastes = self.places_of(case.ask, sold)
        means = np.array([*(-math.inf for _ in free), *(seller.means for seller in sellers)])

        def open_to(who: Group) -> Marks:
            # A household that is no poorer than the buyer would not sell. Free places are open to all.
            return means < (who.means if isinstance(who, Household) else 0.0)

        return Options(
            (*free, *sold),
            Places(
                np.concatenate([places.middles, where.middles]).reshape(-1, 2),
                np.concatenate([places.fronts, where.fronts]).reshape(-1, 2),
                [*places.facing.tolist(), *where.facing.tolist()],
            ),
            {
                "taste": [*tastes, *more_tastes],
                "price": [*(0.0 for _ in free), *(self.buys.price for _ in sold)],
            },
            open_to=open_to,
        )

    def for_sale(self, ask: Ask) -> tuple[list[Plot], list[Household]]:
        """The plots that may be bought, and who lives on each: a household without a craft, in a house."""
        plots: list[Plot] = []
        sellers: list[Household] = []
        for plot in ask.standing(Plot):
            seller = dweller_of(ask, plot) if plot.is_lived_on else None
            if seller and seller.craft is None and house_on(ask, plot):
                plots.append(plot)
                sellers.append(seller)
        return plots, sellers

    def free_places(self, ask: Ask) -> tuple[tuple[Lot | Plot, ...], Places, list[float]]:
        """The lots that are free now and the plots that stand empty, where each is, and a taste for each."""
        lots = ask.view(self.form.free_lots)
        empty = [plot for plot in ask.standing(Plot) if not plot.is_lived_on]
        lots, empty = reached(ask, lots), reached(ask, empty)
        places, tastes = self.places_of(ask, [*lots, *empty])
        return (*lots, *empty), places, tastes

    def places_of(self, ask: Ask, some: Sequence[Lot | Plot]) -> tuple[Places, list[float]]:
        """Where each lot or plot is, and a taste for each."""
        if not some:
            return Places(np.zeros((0, 2)), np.zeros((0, 2)), []), []
        frames = [one.frame for one in some]
        streets = [one.street if isinstance(one, Lot) else one.road for one in some]
        tastes = [one.taste if isinstance(one, Lot) else ask.draws_of(one, "taste").random() for one in some]
        steps = steps_out(ask, [frame.at(0.5, 0) for frame in frames], streets)
        places = Places([frame.at(0.5, MIDDLE) for frame in frames], steps, streets)
        return places, tastes

    def in_order(self, members: Sequence[Group]) -> Sequence[Group]:
        return sorted(members, key=lambda one: -one.means if isinstance(one, Household) else 0)

    @cached_property
    def weights(self) -> Weights:
        """With each field of `lean` that `needs` does not name, at 0."""
        columns = {one.name: one.weight for one in self.own}
        given: dict[str, Any] = columns | dict(self.by_default) | dict(self.needs)
        return Weights(str(self), given | {name: 0.0 for name in self.lean if name not in given})

    def weights_for(self, who: Group) -> Weights:
        if not self.lean or not isinstance(who, Household):
            return self.weights
        lean = Weights(f"{self}, its `lean`", self.lean).numbers
        leaning = 2 * who.means - 1
        numbers = {
            name: weight + leaning * lean.get(name, 0.0) for name, weight in self.weights.numbers.items()
        }
        return Weights(self.weights.whose, numbers)

    def leaning(self, outlook: Outlook, places: Places) -> Numbers:
        """How much better each place suits the richest than one of middling means: the fields of `lean`,
        weighed. The poorest feel the opposite."""
        total = np.zeros(len(places))
        for name, weight in Weights(f"{self}, its `lean`", self.lean).numbers.items():
            total += weight * outlook.read(name, places, whose=f"{self}, its `lean`")
        return total

    def years(self, option: Lot | Plot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Lot | Plot]) -> None:
        plot = chosen.option
        household = tx.ask.find(Household, chosen.who.id)
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        if isinstance(plot, Lot):
            lot = self.form.still_free(tx.ask, plot)
            if lot is None:
                tx.give_up("somebody has built there since")
            plot = tx.add(Plot, geom=self.form.outline(tx.ask, lot), frame=lot.frame, road=lot.street)
        elif dweller_of(tx.ask, plot):
            # It was for sale, or somebody has moved in since it was listed.
            self.buy_out(tx, plot, household, Reason(f"{key}.bought"))
        house = house_on(tx.ask, plot)
        if house is None:
            self.house.build_on(tx, plot, household, chosen, Reason(f"{key}.house"))
        else:
            self.house.move_into(tx, house, household, Reason(f"{key}.changed"))
        move_in(tx, household, plot)

    def buy_out(self, tx: Transaction, plot: Plot, buyer: Household, why: Reason) -> None:
        """Those who live there sell, and want a home again. Their house is pulled down."""
        seller = dweller_of(tx.ask, plot)
        house = house_on(tx.ask, plot)
        if self.buys is None or seller is None or seller.craft is not None or house is None:
            tx.give_up("somebody lives there since")
        if seller.means >= buyer.means:
            tx.give_up("who lives there is no poorer than the buyer")
        tx.end(house, why)
        fall_with_their_houses(tx, why)
        move_out(tx, seller)

    def sentences(self, key: str) -> dict[str, str]:
        bought = {f"{key}.bought": self.buys.because} if self.buys else {}
        return super().sentences(key) | dict(self.house.words(key)) | bought
