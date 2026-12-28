"""Who comes to live in the town: as many as are missing to a curve.

    Context(
        name="medieval_europe",
        conditions=(Growth(most=(80, 340), middle=1300, width=78),),
        shocks=(Arrivals(title="people looking for a living", because="There was room here"),),
    )

**This is steering, and it is kept in this one file.** How large a town gets should follow from what it lives
on. Until phase 7 brings that, a context says it by a curve, as the old generator did.
"""

import math
from collections.abc import Iterable, Mapping

import numpy as np

from townkit.kernel.clock import Clock
from townkit.kernel.params import guess, param
from townkit.model.times import Blow, Course, Measures, Newcomers, Shock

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


class Arrivals(Shock):
    """Households come, as many in each turn as are missing to the condition `arrivals`, which `Growth` is."""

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
        missing = round(conditions[ARRIVALS]) - measures.households
        if missing > 0:
            yield Newcomers(missing)
