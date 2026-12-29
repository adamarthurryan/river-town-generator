"""A household takes a plot, builds a house on it and lives there.

    home = TakePlot(
        because="A dry spot near the first houses",
        form=STRIPS,
        house=HOUSE,
        needs={"near.heart": 3.2, "steepness": -9.0},
    )

The options are all lots along the streets that are free now, and all plots that stand empty, with a house or
without. They are weighed in one table. A craft has a `TakePlot` too, with needs and a house of its own. All
of a people use one plot form, or each would divide the streets in another way.
"""

from collections.abc import Sequence
from typing import Any, ClassVar

import numpy as np
import shapely

from townkit.ground.field import PER_HUNDRED, Places
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.views import View
from townkit.model.projects import Case, Chosen, Column, Options

from .build_house import BuildHouse
from .households import FindHome, Household, house_on, move_in
from .kinds import Plot, Road
from .plot_form import Lot, PlotForm

MIDDLE = 0.4
"""How far back on a plot people live and work, as a share of its depth: there its slope is read."""


class TakePlot(FindHome[Lot | Plot]):
    """A household takes a plot along a street, and builds on it. The richest choose first, for they can pay
    for the best place."""

    name: str = "take_plot"
    own: ClassVar[tuple[Column, ...]] = (
        Column(
            "taste",
            guess(0.5),
            "whatever else people like about it, drawn for each place",
            "Personal liking for the place, drawn by chance",
            PER_HUNDRED,
        ),
    )

    form: PlotForm
    """One object for all who settle here, or they would divide the same streets in two ways."""
    house: BuildHouse
    takes: float = param(guess(0.5), "years", "from choosing a place to living there", least=0)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return self.house.reads

    def options(self, case: Case) -> Options[Lot | Plot]:
        free, places, tastes = self.free_places(case.ask)
        return Options(free, places, {"taste": tastes})

    def free_places(self, ask: Ask) -> tuple[tuple[Lot | Plot, ...], Places, list[float]]:
        """The lots that are free now and the plots that stand empty, where each is, and a taste for each."""
        lots = ask.view(self.form.free_lots)
        empty = [plot for plot in ask.standing(Plot) if not plot.is_lived_on]
        frames = [one.frame for one in (*lots, *empty)]
        streets = [*(lot.street for lot in lots), *(plot.road for plot in empty)]
        tastes = [*(lot.taste for lot in lots), *(ask.draws_of(plot, "taste").random() for plot in empty)]
        # One steps out into the middle of the street. The front of a plot may lie in the cell beside it, and
        # then the walk would begin with some 30 metres over rough ground, for this lot and not for the next.
        lines = np.array([ask.find(Road, street).geom for street in streets], object)
        fronts = shapely.points(np.array([frame.at(0.5, 0) for frame in frames]).reshape(-1, 2))
        steps = shapely.line_interpolate_point(lines, shapely.line_locate_point(lines, fronts))
        places = Places([frame.at(0.5, MIDDLE) for frame in frames], shapely.get_coordinates(steps), streets)
        return (*lots, *empty), places, tastes

    def in_order(self, members: Sequence[Group]) -> Sequence[Group]:
        return sorted(members, key=lambda one: -one.means if isinstance(one, Household) else 0)

    def years(self, option: Lot | Plot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Lot | Plot]) -> None:
        plot = chosen.option
        household = tx.ask.find(Household, chosen.who.id)
        if isinstance(plot, Lot):
            lot = self.form.still_free(tx.ask, plot)
            if lot is None:
                tx.give_up("somebody has built there since")
            plot = tx.add(Plot, geom=self.form.outline(tx.ask, lot), frame=lot.frame, road=lot.street)
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        house = house_on(tx.ask, plot)
        if house is None:
            self.house.build_on(tx, plot, household, chosen, Reason(f"{key}.house"))
        else:
            self.house.move_into(tx, house, household, Reason(f"{key}.changed"))
        move_in(tx, household, plot)

    def sentences(self, key: str) -> dict[str, str]:
        return super().sentences(key) | dict(self.house.words(key))
