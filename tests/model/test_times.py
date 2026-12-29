"""The conditions of the times, routes and shocks, without a town."""

from collections.abc import Mapping, Sequence
from dataclasses import fields

import numpy as np
import pytest

from tests.model.small_world import act, new_world
from tests.model.test_process import in_the_year
from tests.model.toy_times import ARRIVALS, PLAGUE, SICKLY, TRADE, Plague
from townkit.kernel.ask import Ask
from townkit.kernel.clock import Clock
from townkit.kernel.views import EVERY_CONDITION, View
from townkit.model.times import Context, Dated, Era, Measures, Route, Shift, Times, Toll

CANNON = Era(title="Cannon", start=1040, to=5)


def dated(*eras: Era, before: float = 1.0) -> Dated:
    return Dated(name="threat", meaning="how much there is to fear", before=before, eras=eras)


def over_the_years(course: Dated, *years: int) -> list[float]:
    drawn = tuple(0 for _ in course.eras)
    return [round(course.at(drawn, year), 3) for year in years]


def test_a_condition_rises_evenly_and_goes_back_at_its_end() -> None:
    course = dated(Era(title="Raids", start=1010, full=1030, end=1050, to=3))
    assert over_the_years(course, 1000, 1010, 1020, 1030, 1049, 1050) == [1, 1, 2, 3, 3, 1]


def test_an_era_that_begins_later_goes_over_an_earlier_one() -> None:
    course = dated(CANNON, Era(title="Raids", start=1010, to=3))
    assert over_the_years(course, 1000, 1020, 1040) == [1, 3, 5]


def test_an_era_is_earlier_or_later_from_town_to_town() -> None:
    course = dated(Era(title="Raids", start=1050, to=3, spread=20))
    clock = Clock(first=1000, last=1100, step=5)
    late = [course.begin(clock, np.random.default_rng(seed))[0] for seed in range(200)]
    assert min(late) < -15 and max(late) > 15 and abs(np.mean(late)) < 3
    assert (course.at((-20,), 1030), course.at((20,), 1069)) == (3, 1)


def test_an_era_must_be_in_order() -> None:
    with pytest.raises(ValueError, match="'Raids' must begin"):
        Era(title="Raids", start=1050, full=1040)


@pytest.mark.parametrize(
    ("wrong", "message"),
    [
        ({"routes": [Route(name="road", side="west", condition="traed")]}, "Did you mean 'trade'"),
        ({"shocks": [PLAGUE]}, "'arrivals' is not known"),
        ({"conditions": [TRADE, TRADE]}, "two conditions"),
        ({"shocks": [PLAGUE, PLAGUE], "conditions": [ARRIVALS]}, "two shocks"),
        ({"routes": [Route(name="road", side="west"), Route(name="road", side="east")]}, "two routes"),
    ],
)
def test_what_does_not_fit_in_a_context_is_refused(
    wrong: Mapping[str, Sequence[object]], message: str
) -> None:
    parts = {"conditions": (TRADE,), **{name: tuple(some) for name, some in wrong.items()}}
    with pytest.raises((LookupError, ValueError), match=message):
        Context(name="planted", **parts)  # pyright: ignore[reportArgumentType]


def test_a_shift_wears_off() -> None:
    world = new_world()
    times = Times(world, Context(name="planted", conditions=(ARRIVALS,), shocks=(PLAGUE,)))
    as_it_was = [times.conditions(year)["arrivals"] for year in (1050, 1060, 1070, 1090)]
    times.shift(PLAGUE, Shift("arrivals", by=-10, years=20), 1060)
    now = [times.conditions(year)["arrivals"] for year in (1050, 1060, 1070, 1090)]
    assert np.subtract(as_it_was, now).tolist() == pytest.approx([0, 10, 5, 0])


def test_a_shock_shifts_only_what_it_says_that_it_reads() -> None:
    times = Times(new_world(), SICKLY)
    with pytest.raises(LookupError, match="shifts the condition 'trade'"):
        times.shift(PLAGUE, Shift("trade", by=1), 1000)


def test_a_toll_is_a_share() -> None:
    with pytest.raises(ValueError, match="a toll is a share"):
        Toll(1.2)


def test_the_plague_comes_sooner_to_a_large_town_and_only_in_its_years() -> None:
    def came(households: int, year: int) -> int:
        clock = in_the_year(5, now=year)
        rng = np.random.default_rng(1)
        return sum(
            bool(list(Plague().strike(None, Measures(households), {"arrivals": 50}, clock, rng)))
            for _ in range(400)
        )

    assert came(200, 1060) > 2 * came(50, 1060) > 0
    assert came(200, 1030) == came(200, 1085) == 0


def test_the_times_know_one_number_of_the_town() -> None:
    """If this fails, somebody widened what the times may know. That is a matter of the design."""
    # Row 385: the times see only how many households there are. Task 5.1 added `drawn`, how many more would
    # live here because of what stands (the old `attract`), for the arrivals to count them in the town's size.
    # It is a number and no place, and no shock but `Arrivals` reads it. That is against the letter of row
    # 385, and is for the user to confirm (planning/reviews/phases-4-5/README.md, 5.1).
    assert [one.name for one in fields(Measures)] == ["households", "drawn"]


# ---- In the world


def test_a_view_that_reads_a_condition_is_new_when_that_changes() -> None:
    world = new_world()
    asked: list[float] = []

    def twice(ask: Ask) -> float:
        asked.append(ask.condition("trade"))
        return 2 * ask.condition("trade")

    view = View("twice", twice, [], conditions=["trade"])
    for trade in (1, 1, 3):
        world.set_conditions({"trade": trade, "threat": len(asked)})
        assert world.ask.view(view) == 2 * trade
    assert asked == [1, 3]


def test_a_view_may_read_whatever_condition_it_finds_in_the_world() -> None:
    """As traffic does: each place outside has a condition, and a context names it."""
    asked: list[float] = []

    def all_together(ask: Ask) -> float:
        asked.append(ask.condition("trade") + ask.condition("threat"))
        return asked[-1]

    world = new_world()
    view = View("all together", all_together, [], conditions=[EVERY_CONDITION])
    for trade, threat in ((1, 2), (1, 2), (3, 2), (3, 4)):
        world.set_conditions({"trade": trade, "threat": threat})
        assert world.ask.view(view) == trade + threat
    assert len(asked) == 3, "worked out again only when one of them has changed"


def test_a_view_must_name_the_condition_that_it_reads() -> None:
    world = new_world()
    world.set_conditions({"trade": 1})
    silent = View("silent", lambda ask: ask.condition("trade"), [])
    with pytest.raises(ValueError, match="does not name it in its `conditions`"):
        world.ask.view(silent)


def test_the_times_do_not_change_while_somebody_acts() -> None:
    world = new_world()
    with pytest.raises(RuntimeError, match="while an act is open"), act(world):
        world.set_conditions({"trade": 1})


def test_a_condition_is_a_number() -> None:
    with pytest.raises(ValueError, match="'trade' cannot be nan"):
        new_world().set_conditions({"trade": float("nan")})
