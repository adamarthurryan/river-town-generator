"""A plot changes hands when its house is worn out.

    Households(..., bidders=3)          # three newcomers bid against the heirs
    Craft(..., stays=1.0)               # a craft moves only to a place that suits it better by a point

This is the old generator's `handover` (`rivertown/town.py`). When a house has fallen of age, the heirs bid
for the plot against `bidders` newcomers. Each bids what the place is worth to his means, by the `lean` of the
home (`TakePlot.lean`), and a little more or less by chance (`bids`). So in a dear street the rich come to
outbid the poor over the years, and in a cheap one the poor. Whoever bids most builds the new house. Heirs who
are outbid leave the town, and a newcomer lives there in their place.

A household that has a craft first asks whether a free place would now suit its work better by `stays`. If
so it moves, and wants a home again by the usual cause, and the plot goes to the newcomers alone.

A house that ended in any other way, as when a lane went through it, is built again by those who lived there.

Before any bids, the heirs may split the plot, or buy the plot next door: see `split_join.py`.
"""

from typing import TYPE_CHECKING

import numpy as np

from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.reasons import Reason
from townkit.model.projects import Case, Chosen, Options
from townkit.model.pursue import Table

from .households import WORN_OUT, Household, Households, last_houses, leave, move_in, move_out
from .kinds import Building, Plot
from .split_join import Built, join_up, split_up
from .take_plot import TakePlot

if TYPE_CHECKING:
    from .build_house import BuildHouse

SOLD = "plot.sold"
"""Why the heirs left: they were outbid."""
BOUGHT = "plot.bought"
"""Why a newcomer built the house."""


def hand_over(
    tx: Transaction, chosen: Chosen[Plot], household: Household, house: "BuildHouse"
) -> list[Built]:
    """Who builds a new house, on which plot, and why. Those who live there, on their plot, or the heirs and a
    newcomer on its halves, or the heirs on it and the plot next door (`split_join.py`), or a newcomer who
    outbid them. Nobody, if a craft moved away and nobody bids."""
    plot = chosen.option
    want = chosen.case.want
    sort = want.actor.sort
    if not isinstance(sort, Households) or not worn_out(tx.ask, plot):
        return [(plot, household, chosen.reason)]
    key = sort.reason_key(want.aim)
    if household.craft is None:
        if house.split and (halves := split_up(tx, chosen, household, house.split, key)):
            return halves
        if house.join and (joined := join_up(tx, chosen, household, house.join, key)):
            return joined
    builder, why = outbid(tx, chosen, household)
    return [] if builder is None else [(plot, builder, why)]


def outbid(tx: Transaction, chosen: Chosen[Plot], household: Household) -> tuple[Household | None, Reason]:
    """Who builds on a plot whose house is worn out: the heirs, or a newcomer who outbid them."""
    plot = chosen.option
    want = chosen.case.want
    sort = want.actor.sort
    assert isinstance(sort, Households)
    heirs: Household | None = household
    if household.craft is not None:
        if stays(chosen, household):
            return household, chosen.reason
        move_out(tx, household)
        heirs = None
    if not sort.bidders:
        return heirs, chosen.reason
    rng = tx.ask.draws_of(plot, f"bids of {tx.ask.year}")
    means = rng.random(sort.bidders) ** sort.few_rich
    if heirs:
        means = np.append(means, heirs.means)
    worth = 0.0
    if isinstance(sort.home, TakePlot):
        places, _ = sort.home.places_of(tx.ask, [plot])
        worth = float(sort.home.leaning(chosen.case.outlook, places)[0])
    bids = (2 * means - 1) * worth + rng.normal(0, sort.bids, len(means))
    winner = int(np.argmax(bids))
    if heirs and winner == len(means) - 1:
        return heirs, chosen.reason
    if heirs:
        leave(tx, heirs, Reason(SOLD))
    name = f"{want.actor.name} {tx.ask.year} for plot {plot.id}"
    why = Reason(BOUGHT)
    newcomer = tx.add(Household, cause=why, name=name, belongs_to=[want.actor.id], means=float(means[winner]))
    move_in(tx, newcomer, plot)
    return newcomer, why


def worn_out(ask: Ask, plot: Plot) -> bool:
    """Whether the last house on the plot ended by wear, and by nothing else."""
    last = ask.view(last_houses).get(plot.id)
    house = None if last is None else ask.find(Building, last)
    return bool(house and house.why and house.why.key.rpartition(".")[2] == WORN_OUT)


def stays(chosen: Chosen[Plot], household: Household) -> bool:
    """Whether a craft stays on its plot: no free place suits its work better by `stays`."""
    craft = household.craft
    if craft is None or not isinstance(craft.home, TakePlot):
        return True
    home = craft.home
    case = Case(chosen.case.eyes, chosen.case.want, chosen.rng)
    places, tastes = home.places_of(case.ask, [chosen.option])
    here = Table(home, case, Options([chosen.option], places, {"taste": tastes, "price": [0.0]}))
    weights = home.weights_for(household)
    elsewhere = Table(home, case, home.options(case)).best(household, weights)
    if elsewhere is None:
        return True
    there = here.best(household, weights)
    if there is None:
        return False
    best = float(elsewhere.scores.total[elsewhere.place])
    return float(there.scores.total[there.place]) + craft.stays >= best
