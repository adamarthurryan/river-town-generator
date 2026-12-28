"""The clock goes from turn to turn, and what recurs in years is due at the right turns, for any step."""

from collections.abc import Iterator
from dataclasses import FrozenInstanceError

import pytest

from townkit.kernel.clock import Clock


def turns_of(clock: Clock) -> Iterator[Clock]:
    """The clock in each turn, from the first date to the last."""
    yield clock
    while clock.now < clock.last:
        clock = clock.next()
        yield clock


def due(clock: Clock, years: int) -> list[int]:
    return [turn.now for turn in turns_of(clock) if turn.every(years)]


def test_a_clock_goes_on_by_its_step_and_reaches_its_last_date() -> None:
    turns = list(turns_of(Clock(first=1200, last=1212, step=5)))
    assert [turn.now for turn in turns] == [1200, 1205, 1210, 1212]
    assert [turn.passed for turn in turns] == [0, 5, 5, 2]
    with pytest.raises(ValueError, match="the clock ends in 1212"):
        turns[-1].next()


def test_a_clock_of_one_date_has_one_turn() -> None:
    assert [turn.now for turn in turns_of(Clock(first=1200, last=1200, step=5))] == [1200]


@pytest.mark.parametrize(
    ("step", "years", "dates"),
    [
        (5, 10, [1200, 1210, 1220, 1230]),
        (1, 10, [1200, 1210, 1220, 1230]),
        (10, 10, [1200, 1210, 1220, 1230]),
        # The step does not fit: due in the turn that passes 1210, 1220 and 1230.
        (4, 10, [1200, 1212, 1220, 1232]),
        (7, 10, [1200, 1214, 1221, 1232]),
        # Longer than what recurs: due once in a turn. The last turn is short, and does not reach 1233.
        (10, 3, [1200, 1210, 1220, 1230]),
        (5, 50, [1200]),
    ],
)
def test_what_recurs_is_due_for_any_step(step: int, years: int, dates: list[int]) -> None:
    assert due(Clock(first=1200, last=1232, step=step), years) == dates


def test_what_recurs_does_not_drift() -> None:
    clock = Clock(first=1203, last=1903, step=7)
    assert len(due(clock, 50)) == 1 + 700 // 50


def test_a_clock_can_count_weeks() -> None:
    clock = Clock(first=0, last=120, step=1, dates_per_year=52)
    assert due(clock, 1) == [0, 52, 104]
    assert clock.dates(0.5) == 26
    assert [clock.dates(weeks / 52) for weeks in range(200)] == list(range(200))


def test_a_part_of_a_date_counts_as_a_whole_one() -> None:
    clock = Clock(first=1200, last=1300, step=5)
    assert [clock.dates(years) for years in (0, 0.5, 1, 2.5, 100)] == [0, 1, 1, 3, 100]


def test_whoever_holds_the_clock_cannot_move_it() -> None:
    clock = Clock(first=1200, last=1300, step=5)
    clock.next()
    assert clock.now == 1200
    with pytest.raises(FrozenInstanceError):
        clock.turns = 3  # type: ignore[misc]


@pytest.mark.parametrize(
    ("first", "last", "step", "dates_per_year"), [(1200, 1199, 5, 1), (1200, 1300, 0, 1), (1200, 1300, 5, 0)]
)
def test_a_clock_that_cannot_run_is_refused(first: int, last: int, step: int, dates_per_year: int) -> None:
    with pytest.raises(ValueError, match="a clock"):
        Clock(first=first, last=last, step=step, dates_per_year=dates_per_year)


def test_what_recurs_every_0_years_is_refused() -> None:
    with pytest.raises(ValueError, match="every 0 years"):
        Clock(first=1200, last=1300, step=5).every(0)
