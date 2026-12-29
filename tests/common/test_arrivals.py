"""Newcomers, as many as are missing to a curve."""

import numpy as np

from townkit.common.arrivals import Arrivals, Growth
from townkit.kernel.clock import Clock
from townkit.model.times import Measures, Newcomers

CLOCK = Clock(first=1000, last=1750, step=5)
ARRIVALS = Arrivals(title="people looking for a living", because="There was room")


def test_a_town_grows_slowly_then_fast_and_then_slowly_again() -> None:
    growth = Growth(first=5, most=(100, 100), middle=1300, width=50)
    drawn = growth.begin(CLOCK, np.random.default_rng(1))
    first, middle, last = (growth.at(drawn, year) for year in (1000, 1300, 1750))
    assert 5 <= first < 6
    assert middle == 55
    assert 104 < last < 105


def came(households: int, wanted: float) -> list[object]:
    measures = Measures(households=households)
    return list(ARRIVALS.strike(None, measures, {"arrivals": wanted}, CLOCK, np.random.default_rng(1)))


def test_as_many_come_as_are_missing() -> None:
    assert came(households=10, wanted=14.2) == [Newcomers(4)]


def test_nobody_comes_or_goes_if_there_are_enough() -> None:
    assert came(households=20, wanted=14.2) == []
