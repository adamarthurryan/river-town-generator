"""Houses age and fall in, and who lives there builds again."""

from dataclasses import replace

import numpy as np
import pytest
from shapely import box

from tests.common.first_roads import small_land
from tests.common.river_people import TANNER, WEAR, household, people_of, river_town
from tests.model.small_world import act, crossroads, land
from tests.model.stand_ins import arrive, founded, respond
from townkit.common.consequences import built
from townkit.common.households import Household, home_of, homes_agree, house_on, leave, move_in
from townkit.common.kinds import Building, Plot
from townkit.common.take_plot import TakePlot
from townkit.common.wear import Material, Wear
from townkit.ground.process import Falls
from townkit.kernel.clock import Clock
from townkit.model.actors import ActorSorts
from townkit.model.fabric import Fabric, Piece

OAK = Material(name="oak", lasts=(40, 140), left=(20, 60))
MUD = Material(name="mud", lasts=(20, 60))
PEOPLE = people_of(household(least=None))


def fallen_by(year: int, step: int, *, material: str = "oak", left: int | None = None) -> float:
    """The chance that a house of the year 1000 has fallen by some year, over many turns."""
    house = Piece(1, box(0, 0, 8, 8), material, 1000, None)
    stands = 1.0
    for now in range(1000 + step, year + 1, step):
        clock = Clock(first=now - step, last=9999, step=step, turns=1)
        seen = house if left is None or left >= now else house._replace(left=left)
        fabric = Fabric(land().ground, (seen,))
        [falls] = Wear(materials=(OAK, MUD)).step(None, fabric, clock, np.random.default_rng(1))
        assert isinstance(falls, Falls)
        stands *= 1 - falls.chances[1]
    return 1 - stands


@pytest.mark.parametrize("step", [2, 5, 10, 20])
def test_how_long_a_house_lasts_does_not_hang_on_the_length_of_a_turn(step: int) -> None:
    kept = [fallen_by(year, step) for year in (1040, 1060, 1100, 1140)]
    assert kept == pytest.approx([0, 0.2, 0.6, 1])
    left = [fallen_by(year, step, left=1020) for year in (1040, 1060, 1080)]
    assert left == pytest.approx([0, 1 - 0.5 * 0.8, 1])
    assert fallen_by(1040, step, material="mud") == pytest.approx(0.5)


def test_what_cannot_be_is_refused() -> None:
    with pytest.raises(ValueError, match="'oak': 90 to 90 years"):
        replace(OAK, lasts=(90, 90))
    with pytest.raises(ValueError, match="two materials with the name 'oak'"):
        Wear(materials=(OAK, OAK))


def test_a_material_that_wear_does_not_know_is_refused_before_a_town_is_grown() -> None:
    timbre = replace(WEAR, materials=(replace(OAK, name="timbre"),))
    with pytest.raises(LookupError, match="the material 'timber' is not known. Did you mean 'timbre'"):
        river_town(small_land(), 1, 10, on_fabric=(timbre,))


def test_walls_put_to_another_use_are_as_old_as_they_were() -> None:
    world = crossroads(checks=[homes_agree])
    cohort = founded(world, PEOPLE)
    [one] = arrive(world, cohort, 1)
    respond(world, ActorSorts("a test", [PEOPLE]))
    [plot], [old] = world.ask.standing(Plot), world.ask.standing(Building)
    world.advance()
    assert isinstance(TANNER.home, TakePlot)
    with act(world) as tx:
        leave(tx, one)
    world.advance()
    [tanner] = arrive(world, cohort, 1, TANNER.name)
    with act(world) as tx:
        TANNER.home.house.move_into(tx, old, tanner, tx.why)
        move_in(tx, tanner, plot)
    [new], [piece] = world.ask.standing(Building), world.ask.view(built)
    assert (piece.id, piece.since) == (new.id, old.start)
    assert new.start > old.start


def test_whoever_lives_there_builds_again_and_nobody_else_does() -> None:
    """A hamlet over 200 years, from which somebody goes when it is full. Nobody comes in his place."""
    run = river_town(
        small_land(),
        1,
        20,
        years=40,
        steady=160,
        on_fabric=(WEAR,),
        checks=[homes_agree],
    )
    world, ask = run.world, run.world.ask
    plots = 0
    while world.clock.now < world.clock.last:
        run.turn()
        if world.year == 1040:
            run.context = replace(run.context, shocks=())
            plots = len(ask.standing(Plot))
            gone = ask.standing(Household)[0]
            deserted = home_of(ask, gone)
            with act(world) as tx:
                leave(tx, gone)
            assert deserted
        for one in ask.standing(Household):
            home = home_of(ask, one)
            assert home
            assert house_on(ask, home)
        world.advance()
    fallen = [house for house in ask.ever(Building) if house.end]
    assert {house.why.key for house in fallen if house.why} == {WEAR.name}
    again = [house for house in ask.ever(Building) if house.replaces]
    assert {house.cause.key for house in again} <= {"household.house", "household.house.tanner"}
    for house in again:
        [before] = [ask.find(Building, old) for old in house.replaces]
        assert (before.end, before.plot) == (house.start, house.plot)
    assert len(ask.standing(Plot)) == plots
    [empty] = [plot for plot in ask.standing(Plot) if not plot.is_lived_on]
    assert house_on(ask, empty) is None
    assert len(again) == len(fallen) - 1 > plots
