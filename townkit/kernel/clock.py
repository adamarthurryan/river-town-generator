"""The clock: the first and the last date of a run, the step between turns, and the present.

A date is a whole number. What it counts is for the run to say: years, or weeks with 52 of them to a year.
Whatever is known in years is asked for in years, so it holds for any step.
"""

import math
from dataclasses import dataclass, replace
from typing import Self


@dataclass(frozen=True, slots=True, kw_only=True)
class Clock:
    """How the time stands in one turn. It does not move: `World.advance` puts the next one in its place."""

    first: int
    last: int
    step: int
    """Dates from one turn to the next. The last turn is shorter if the step does not fit."""
    dates_per_year: int = 1
    turns: int = 0
    """How many turns have gone by."""

    def __post_init__(self) -> None:
        if self.last < self.first:
            raise ValueError(f"a clock cannot run from {self.first} to {self.last}")
        if self.step < 1 or self.dates_per_year < 1:
            raise ValueError("a clock needs a step of 1 or more, and 1 or more dates to a year")

    @property
    def now(self) -> int:
        """The present date."""
        return min(self.first + self.turns * self.step, self.last)

    @property
    def passed(self) -> int:
        """Dates since the turn before, and 0 on the first date."""
        return self.now - (self.first + max(self.turns - 1, 0) * self.step)

    def next(self) -> Self:
        """The clock of the next turn."""
        if self.now == self.last:
            raise ValueError(f"the clock ends in {self.last}")
        return replace(self, turns=self.turns + 1)

    def every(self, years: int) -> bool:
        """Whether something that recurs is due: on the first date, and each time so many years are full.

        It is due in the turn that reaches or passes that date. In a longer turn it is still due only once.
        """
        if years < 1:
            raise ValueError(f"nothing can recur every {years} years")
        span = self.dates(years)
        gone = self.now - self.first
        return gone == 0 or gone // span > (gone - self.passed) // span

    def dates(self, years: float) -> int:
        """How many dates it takes until so many years are over. Part of a date counts as a whole one.

        So half a year is one date if dates are years: it is over by the next, and no more can be said.
        """
        # Rounded first, since 7 / 52 * 52 may come out a hair above 7.
        return math.ceil(round(years * self.dates_per_year, 6))
