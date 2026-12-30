"""Who comes to live in the town: as many as are missing to a curve.

    Context(
        name="medieval_europe",
        conditions=(Growth(most=(80, 340), middle=1300, width=78),),
        shocks=(Arrivals(title="people looking for a living", because="There was room here"),),
    )

**This is steering, and it is kept in this one file.** How large a town gets should follow from what it lives
on. Until phase 7 brings that, a context says it by a curve, as the old generator did.

**What a great work draws** is added to the curve: so many more households, who come at so many a year from
the year it was finished (`Draws`, the old `attract`). Whoever builds it says how many. A pack writes
`OpenSquare(..., draws=Draws(households=80, per_year=0.5))`. When the thing is gone, so is its draw.
"""

import math
from collections.abc import Iterable, Mapping

import numpy as np

from townkit.kernel.ask import Ask
from townkit.kernel.clock import Clock
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.views import view
from townkit.model.times import Blow, Course, Measures, Newcomers, Shock
from townkit.model.works import Works, unfinished

from .kinds import Bridge, Draw, Hall, Market, Quay, Road

ARRIVALS = "arrivals"


class Growth(Course):
    """How many households would live in the town: slow growth at first, then fast, and then slow again."""

    name: str = ARRIVALS
    meaning: str = "how many households would live in this town, if nothing went wrong"

    first: float = param(guess(5.0), "households", "how many come at once when the town begins", least=0)
    most: tuple[float, float] = param(
        guess((80.0, 340.0)),
        "households",
        "how many more there are in the end: the least and the most",
        least=0,
    )
    middle: int = param(guess(1300), "year", "when half of these are there")
    width: float = param(guess(78.0), "years", "how long the fast part takes: some four times this", least=1)

    def begin(self, clock: Clock, rng: np.random.Generator) -> float:
        """How large this one town would get."""
        return rng.uniform(*self.most)

    def at(self, drawn: float, year: int) -> float:
        return self.first + drawn / (1 + math.exp(-(year - self.middle) / self.width))


class Draws(Parameters):
    """How many more households live in a town because a great work stands there. The old `attract`."""

    households: float = param(guess(50.0), "households", "how many more there are in the end", least=0)
    per_year: float = param(guess(0.5), "households a year", "how fast they come", least=1e-6)

    @property
    def draw(self) -> Draw:
        return Draw(float(self.households), float(self.per_year))


DRAWING = (Hall, Market, Bridge, Quay, Road)
"""The kinds that may draw households. For another kind, give it `draws` and add it here."""


@view(depends=(*DRAWING, Works, unfinished), year=True)
def drawn(ask: Ask) -> float:
    """How many more households would live in the town by now, for what stands there and is finished. Each
    draws from the year it was finished."""
    half_built = ask.view(unfinished)
    done = {part: works.end for works in ask.ever(Works) if works.finished for part in works.parts}
    found = 0.0
    for kind in DRAWING:
        for thing in ask.standing(kind):
            if thing.draws is None or thing.id in half_built:
                continue
            since = done.get(thing.id) or thing.start
            found += min(thing.draws.households, thing.draws.per_year * max(0, ask.year - since))
    return found


class Arrivals(Shock):
    """Households come, as many in each turn as are missing to the condition `arrivals`, which `Growth` is,
    and to what the town's great works draw (`Measures.drawn`)."""

    name: str = ARRIVALS

    @property
    def conditions(self) -> tuple[str, ...]:
        return (ARRIVALS,)

    def strike(
        self,
        state: None,
        measures: Measures,
        conditions: Mapping[str, float],
        clock: Clock,
        rng: np.random.Generator,
    ) -> Iterable[Blow]:
        missing = round(conditions[ARRIVALS] + measures.drawn) - measures.households
        if missing > 0:
            yield Newcomers(missing)
