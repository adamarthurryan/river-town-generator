"""Households lost at one blow (the old `depopulate`): when it comes, what it takes, and that fewer come
after. The town is the toy one by the stream, whose curve of arrivals has the same name as `Growth`'s."""

from dataclasses import replace

import numpy as np
import pytest

from tests.model.toy_times import ARRIVALS, QUIET, Arriving, by_the_stream
from townkit.common.depopulation import Depopulation, Fate
from townkit.common.households import Household
from townkit.common.kinds import Plot
from townkit.ground.process import Telling
from townkit.kernel.clock import Clock
from townkit.model.times import Blow, Measures, Shift, Toll

SICKNESS = Depopulation(
    name="plague",
    title="the plague",
    because="Sickness came up the road",
    earliest=1050,
    latest=1050,
    each_year=1000,
    share=(0.5, 0.5),
    exposure={"density": 1.0},
    evenly=0.5,
    recover=(40, 40),
    lasting=(0.25, 0.25),
    told=Telling(
        title="Plague", note="Households lost: {households} of {before} ({percent}%).", short="Plague"
    ),
)


def strike(
    shock: Depopulation, fate: Fate, year: int, households: int = 100, arrivals: float = 120
) -> list[Blow]:
    clock = Clock(first=1000, last=1100, step=5)
    while clock.now < year:
        clock = clock.next()
    rng = np.random.default_rng(1)
    return list(shock.strike(fate, Measures(households, drawn=10), {"arrivals": arrivals}, clock, rng))


def test_it_comes_once_in_its_years_to_a_town_large_enough_where_it_may() -> None:
    assert strike(SICKNESS, Fate(may=False), 1050) == []
    assert strike(SICKNESS, Fate(may=True), 1045) == []
    assert strike(SICKNESS, Fate(may=True), 1055) == []
    assert strike(replace(SICKNESS, least=101), Fate(may=True), 1050) == []
    fate = Fate(may=True)
    assert strike(SICKNESS, fate, 1050)
    assert fate.came
    assert strike(SICKNESS, fate, 1050) == []


def test_it_takes_its_share_and_lowers_the_curve_by_those_lost_and_those_still_to_come() -> None:
    toll, shift = strike(SICKNESS, Fate(may=True), 1050, households=100, arrivals=120)
    assert toll == Toll(0.5)
    # 50 lost on average, and 120 + 10 - 100 who were still to come.
    assert shift == Shift("arrivals", by=-80, years=40, lasting=0.25, smooth=True)


def test_a_shift_that_eases_is_made_up_slowly_at_first_and_part_of_it_never() -> None:
    shift = Shift("arrivals", by=-80, years=40, lasting=0.25, smooth=True)
    assert [round(shift.left(years), 3) for years in (0, 10, 20, 40, 80)] == [1, 0.883, 0.625, 0.25, 0.25]
    even = Shift("arrivals", by=-80, years=40)
    assert [even.left(years) for years in (0, 10, 40, 80)] == [1, 0.75, 0, 0]
    with pytest.raises(ValueError, match="share"):
        Shift("arrivals", by=-1, lasting=1.5)


def test_in_a_town_it_empties_homes_tells_how_many_and_fewer_come_after() -> None:
    run = by_the_stream(context=replace(QUIET, shocks=(SICKNESS, Arriving())), last=1050)
    run.until(1045)
    before = len(run.world.ask.standing(Household))
    run.until(1050)
    [act] = [act for act in run.world.history.acts if act.why.key == "plague"]
    assert act.told and act.told.note
    facts = act.told.note.facts
    assert facts["before"] == before
    gone = facts["households"]
    assert isinstance(gone, int) and 0.3 * before < gone < 0.7 * before
    assert facts["percent"] == round(100 * gone / before)
    # Their plots stand empty. Newcomers take a few in the same turn, as many as the toll was over average.
    emptied = set(act.changed) & {plot.id for plot in run.world.ask.ever(Plot)}
    assert len(emptied) == gone
    standing = {plot.id: plot for plot in run.world.ask.standing(Plot)}
    assert sum(not standing[one].is_lived_on for one in emptied) > 0.8 * len(emptied)
    # The town would hold fewer: those it lost at least.
    assert run.world.ask.condition("arrivals") < ARRIVALS.at(None, 1050) - 0.3 * before


def test_without_it_the_town_is_the_same() -> None:
    quiet = by_the_stream(context=replace(QUIET, shocks=(Arriving(),)), last=1060)
    never = by_the_stream(context=replace(QUIET, shocks=(replace(SICKNESS, odds=0), Arriving())), last=1060)
    quiet.to_the_end()
    never.to_the_end()
    assert len(quiet.world.history.acts) == len(never.world.history.acts)
    assert len(quiet.world.ask.standing(Household)) == len(never.world.ask.standing(Household))
