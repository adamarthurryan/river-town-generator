"""The turn: its order, how often each want is answered, and that nobody's chance hangs on another's."""

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import replace

import numpy as np
import pytest
from shapely import LineString

from tests.model.small_world import make_street, new_world
from tests.model.stand_ins import StandIn, founded
from tests.model.toy_projects import BuildChapel
from tests.model.toy_times import (
    PLAGUE,
    QUIET,
    SICKLY,
    TRADE,
    Arriving,
    Earthquake,
    Fire,
    Plague,
    RestlessBank,
    Wear,
    by_the_stream,
)
from townkit.common.consequences import InATown
from townkit.common.fields import fields_of_every_town
from townkit.common.households import Household, homes_agree
from townkit.common.kinds import Building, Plot, Road
from townkit.ground.ground import Ground
from townkit.ground.process import Effect, Process
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.records import Mover
from townkit.kernel.views import view
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Aim, Body
from townkit.model.causes import above, at_least, none_stands
from townkit.model.fields import Fields
from townkit.model.projects import Case, Chosen, Options, Project
from townkit.model.times import Blow, Context, Measures, Shock
from townkit.model.turn import Run
from townkit.model.works import Works

# ---- How often


class CutLane(Project[int]):
    """Somebody cuts a lane. Where it lies does not matter here."""

    name: str = "cut_lane"
    because: str = "A lane was wanted"

    def options(self, case: Case) -> Options[int]:
        return Options([len(case.ask.standing(Road))])

    def years(self, option: int) -> float:
        return 0.5

    def carry_out(self, tx: Transaction, chosen: Chosen[int]) -> None:
        south = 60 + chosen.option / 10
        tx.add(Road, geom=LineString([(10, south), (200, south)]))


@view(depends=(Road,), year=True)
def lane_is_lacking(ask: Ask) -> int:
    """1 if nobody has cut one this turn, and one is enough for a turn."""
    return int(all(road.start < ask.year for road in ask.standing(Road)))


def cutter(name: str, patience: float) -> Body:
    lane = Aim(name="lane", project=CutLane(), when=at_least(lane_is_lacking, 1), patience=patience)
    return Body(name=name, title=f"the {name}", aims=(lane,))


COMMUNE, RULER = cutter("commune", 3), cutter("ruler", 9)


def a_run(*bodies: Body, step: int = 5, seed: int = 1, last: int = 1100, context: Context = QUIET) -> Run:
    ground = new_world().ask.ground(Ground)
    world = World(ground, Clock(first=1000, last=last, step=step), seed)
    for body in bodies:
        founded(world, body)
    quiet = Context(name="planted", conditions=context.conditions)
    return Run(
        world,
        context=quiet,
        sorts=ActorSorts("the test", bodies),
        fields=Fields(fields_of_every_town()),
        consequences=InATown(),
    )


def lanes(run: Run) -> list[tuple[int, str]]:
    """The year of each lane, and who cut it."""
    run.to_the_end()
    return [(road.start, road.by.name) for road in run.world.ask.ever(Road)]


@pytest.mark.parametrize("step", [5, 10])
def test_the_ruler_cuts_one_lane_in_four_whatever_the_length_of_a_turn(step: int) -> None:
    """The commune would wait 3 years and he 9, so he gets there first in 3 of 12 cases."""
    cut = Counter(
        who for seed in range(3) for _, who in lanes(a_run(COMMUNE, RULER, step=step, seed=seed, last=5000))
    )
    assert cut.total() > 1000
    assert cut["the ruler"] / cut.total() == pytest.approx(0.25, abs=0.04)


@pytest.mark.parametrize("step", [5, 10])
def test_the_years_until_it_is_done_are_as_the_patience_says(step: int) -> None:
    """Half of the chapels that can wait 30 years are begun within 21, in turns of any length."""
    slow = cutter("ruler", 30)
    first = [next(iter(lanes(a_run(slow, step=step, seed=seed, last=1400))))[0] for seed in range(300)]
    # A turn tells of the years that end with it, but for the first, which stands for those of the beginning.
    assert np.mean(np.array(first) - 1000 + step <= 20) == pytest.approx(1 - np.exp(-20 / 30), abs=0.08)


def test_one_more_actor_moves_the_draws_of_no_other() -> None:
    @view(depends=())
    def always(ask: Ask) -> int:
        return 1

    def patient(name: str) -> Body:
        aim = Aim(name="lane", project=CutLane(), when=at_least(always, 1), patience=12)
        return Body(name=name, title=f"the {name}", aims=(aim,))

    def of_the_commune(run: Run) -> list[int]:
        return [year for year, who in lanes(run) if who == "the commune"]

    alone = of_the_commune(a_run(patient("commune"), last=1500))
    assert 20 < len(alone) < 60
    assert of_the_commune(a_run(patient("commune"), patient("ruler"), patient("abbot"), last=1500)) == alone


def test_a_works_that_is_begun_waits_for_nobody() -> None:
    """It can wait 40 years. Once it is begun, it goes on in every turn."""
    build = BuildChapel(needs={"near.heart": 1.0})
    chapel = Aim(name="chapel", project=build, when=none_stands(Building), patience=40)
    context = Context(name="planted", conditions=())
    for seed in range(20):
        run = a_run(
            Body(name="parish", title="the parish", aims=(chapel,)), seed=seed, last=1600, context=context
        )
        make_street(run.world, (10, 150), (410, 150))
        run.to_the_end()
        [works] = run.world.ask.ever(Works)
        rooms = [house.start - works.start for house in run.world.ask.ever(Building)]
        assert (rooms, works.finished) == ([10, 25, 30], True)


# ---- The order


def test_nature_and_the_times_come_first_in_every_turn() -> None:
    run = by_the_stream(
        nature=(RestlessBank(often=5), Earthquake()), on_fabric=(Fire(), Wear()), context=SICKLY
    )
    run.to_the_end()
    order = {Mover.PROCESS: 0, Mover.TIMES: 1, Mover.ACTOR: 2}
    acts = [(act.year, order[act.by.mover]) for act in run.world.history.acts]
    built = [one for one in acts if one[0] > 1000]
    assert built == sorted(built)
    assert {mover for _, mover in built} == {0, 1, 2}


def test_people_answer_a_loss_in_the_same_turn() -> None:
    """Those whose home the stream took look for another at once. A home can wait half a year."""
    run = by_the_stream(nature=(RestlessBank(often=8),), seed=2)
    run.to_the_end()
    lost = [
        plot for plot in run.world.ask.ever(Plot) if plot.end and plot.why and plot.why.key == "restless_bank"
    ]
    years = {plot.end for plot in lost}
    assert len(lost) > 5
    for year in years:
        assert any(plot.start == year for plot in run.world.ask.ever(Plot))


class Watcher(Process[Ground]):
    """Notes what it is handed, and does nothing."""

    name: str = "watcher"
    title: str = "nobody"
    because: str = "Nothing"

    def begin(self, sees: Ground, rng: np.random.Generator) -> list[Ground]:
        return [sees]

    def step(
        self, state: list[Ground], sees: Ground, clock: Clock, rng: np.random.Generator
    ) -> Iterable[Effect]:
        state.append(sees)
        return ()


def test_each_process_is_handed_the_ground_as_the_one_before_it_left_it() -> None:
    run = by_the_stream(nature=(RestlessBank(often=1), Watcher()))
    run.to_the_end()
    seen: list[Ground] = run._states["watcher"]  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert len({id(ground) for ground in seen}) > 3
    assert seen[-1] is run.world.ask.ground(Ground)


def test_a_process_remembers_nothing_of_another_run() -> None:
    nature = (RestlessBank(),)
    acts = [
        [(act.year, act.by.name, act.added, act.ended) for act in run.world.history.acts]
        for run in (by_the_stream(nature=nature), by_the_stream(nature=nature))
        if run.to_the_end() is None
    ]
    assert acts[0] == acts[1]


# ---- Nobody's chance hangs on another's


class Idle(Shock):
    name: str = "idle"
    title: str = "nobody"
    because: str = "Nothing"

    def strike(
        self,
        state: None,
        measures: Measures,
        conditions: Mapping[str, float],
        clock: Clock,
        rng: np.random.Generator,
    ) -> Iterable[Blow]:
        rng.random(7)
        return ()


def test_one_more_process_shock_or_condition_moves_the_draws_of_no_other() -> None:
    class Drawing(Watcher):
        def step(
            self, state: list[Ground], sees: Ground, clock: Clock, rng: np.random.Generator
        ) -> Iterable[Effect]:
            rng.random(5)
            return ()

    more = replace(
        SICKLY, conditions=(replace(TRADE, name="piety"), *SICKLY.conditions), shocks=(Idle(), *SICKLY.shocks)
    )

    def history(context: Context, *first: Process[Ground]) -> list[tuple[int, str, tuple[int, ...]]]:
        run = by_the_stream(nature=(*first, RestlessBank()), on_fabric=(Fire(), Wear()), context=context)
        run.to_the_end()
        assert run.times.conditions(1050)["trade"] > 1
        return [(act.year, act.by.name, tuple(act.ended)) for act in run.world.history.acts]

    assert history(SICKLY) == history(more, Drawing())


# ---- What is refused before a town is grown, and towns in which nobody is left


def test_what_people_ask_of_the_times_must_be_there() -> None:
    fearful = Aim(name="safety", project=StandIn(name="wall"), when=above("arivals", 1), patience=3)
    with pytest.raises(LookupError, match="Did you mean 'arrivals'"):
        a_run(Body(name="ruler", title="the ruler", aims=(fearful,)))


def test_two_processes_of_one_name_are_refused() -> None:
    with pytest.raises(ValueError, match="two processes with the name 'restless_bank'"):
        by_the_stream(nature=(RestlessBank(), RestlessBank()))


def test_a_field_of_the_exposure_must_be_there() -> None:
    wrong = replace(SICKLY, shocks=(replace(PLAGUE, exposure={"densty": 1.0}),))
    with pytest.raises(LookupError, match="Did you mean 'density'"):
        by_the_stream(context=wrong)


def test_a_town_to_which_nobody_ever_came_runs_to_its_last_year() -> None:
    nobody = replace(SICKLY, shocks=(PLAGUE,))
    run = by_the_stream(nature=(RestlessBank(),), on_fabric=(Fire(), Wear()), context=nobody)
    run.to_the_end()
    assert (run.world.year, run.world.ask.ever(Household)) == (1100, [])


def test_everybody_dies_and_the_houses_fall() -> None:
    deadly = Plague(first=1060, last=1060, each_year=1000, share=(1, 1))
    fewer = replace(QUIET, shocks=(Arriving(until=1060), deadly))
    run = by_the_stream(on_fabric=(Wear(),), context=fewer, last=1300, checks=[homes_agree])
    run.to_the_end()
    assert run.world.ask.standing(Household) == []
    assert not any(plot.is_lived_on for plot in run.world.ask.standing(Plot))
    assert run.world.ask.standing(Building) == []


def test_the_conditions_can_be_told_for_every_year_afterwards() -> None:
    run = by_the_stream(context=SICKLY)
    told: dict[int, float] = {}
    run.turn()
    while run.world.clock.now < run.world.clock.last:
        run.world.advance()
        run.turn()
        told[run.world.year] = run.world.ask.condition("arrivals")
    assert {year: run.times.conditions(year)["arrivals"] for year in told} == told
