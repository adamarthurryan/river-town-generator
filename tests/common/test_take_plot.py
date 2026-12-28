"""Households take plots, build on them, and build again when a house has fallen."""

from collections.abc import Sequence

from tests.common.river_people import STRIPS, TANNER, household, people_of
from tests.model.small_world import act, crossroads
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from townkit.common.households import Household, home_of, homes_agree, house_on, leave, move_in
from townkit.common.kinds import Building, Plot, Vacancy
from townkit.common.take_plot import TakePlot
from townkit.ground.ground import Ground
from townkit.kernel.change import Check
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts
from townkit.model.wants import gather
from townkit.model.works import SLIVER, kept_ground_is_left_alone

PEOPLE = people_of(household(least=None))
SORTS = ActorSorts("a test", [PEOPLE])
CHECKS: Sequence[Check] = (homes_agree, kept_ground_is_left_alone)


def settled(count: int, tanners: int = 0) -> tuple[World, Actor]:
    """A crossroads at which so many households have built."""
    world = crossroads(checks=CHECKS)
    cohort = founded(world, PEOPLE)
    arrive(world, cohort, count)
    if tanners:
        arrive(world, cohort, tanners, TANNER.name)
    respond(world, SORTS)
    return world, cohort


def home(world: World, one: Household) -> Plot:
    plot = home_of(world.ask, one)
    assert plot
    return plot


def house_of(world: World, one: Household) -> Building:
    house = house_on(world.ask, home(world, one))
    assert house
    return house


def fall(world: World, house: Building) -> None:
    with act(world) as tx:
        tx.end(house)


def test_each_household_has_a_plot_and_a_house_on_it() -> None:
    world, _ = settled(20)
    for one in world.ask.standing(Household):
        plot, house = home(world, one), house_of(world, one)
        assert plot.geom.contains(house.geom)
        assert (house.start, house.use, house.cause.key) == (plot.start, "house", "household.home.house")
    plots = world.ask.standing(Plot)
    assert len(plots) == 20
    assert all(
        one.geom.intersection(other.geom).area < SLIVER
        for one in plots
        for other in plots
        if one is not other
    )


def test_plot_and_house_come_in_one_act() -> None:
    world, _ = settled(1)
    [plot], [house] = world.ask.standing(Plot), world.ask.standing(Building)
    acts = [act for act in world.history.acts if plot.id in act.added]
    assert len(acts) == 1
    assert house.id in acts[0].added


def test_the_richest_chooses_first() -> None:
    world, _ = settled(12)
    by_means = sorted(world.ask.standing(Household), key=lambda one: -one.means)
    assert [one.home for one in by_means] == [plot.id for plot in world.ask.standing(Plot)]


def test_a_house_that_falls_is_built_again_on_its_own_plot() -> None:
    world, _ = settled(6, tanners=1)
    tanner = next(one for one in world.ask.standing(Household) if one.craft)
    other = next(one for one in world.ask.standing(Household) if not one.craft)
    world.advance()
    for one in (tanner, other):
        plot, old = home(world, one), house_of(world, one)
        fall(world, old)
        eyes = eyes_of(world, SORTS)
        [want] = gather(eyes)
        assert want.members == (one,)
        [done] = respond(world, SORTS)
        new = house_of(world, one)
        assert home(world, one) is plot
        assert (new.replaces, new.use, new.trade) == ([old.id], old.use, old.trade)
        assert new.cause == done.reason
        assert not gather(eyes_of(world, SORTS))


def test_each_builds_on_his_own_plot_and_not_on_that_of_another() -> None:
    world, _ = settled(8)
    before = {one.id: one.home for one in world.ask.standing(Household)}
    world.advance()
    for house in world.ask.standing(Building):
        fall(world, house)
    for done in respond(world, SORTS):
        assert done.option.id == before[done.who.id]
    assert len(world.ask.standing(Building)) == 8
    assert {one.id: one.home for one in world.ask.standing(Household)} == before


def test_an_empty_house_is_moved_into_if_it_is_the_best_place() -> None:
    world, cohort = settled(30)
    first = world.ask.standing(Plot)[0]
    one = next(one for one in world.ask.standing(Household) if one.home == first.id)
    house = house_of(world, one)
    world.advance()
    with act(world) as tx:
        leave(tx, one)
    assert house.empty == [Vacancy(1010, None)]
    world.advance()
    [new] = arrive(world, cohort, 1)
    respond(world, SORTS)
    assert home(world, new) is first
    assert house_of(world, new) is house
    assert house.empty == first.empty == [Vacancy(1010, 1020)]


def test_an_empty_plot_without_a_house_gets_one() -> None:
    world, cohort = settled(30)
    first = world.ask.standing(Plot)[0]
    one = next(one for one in world.ask.standing(Household) if one.home == first.id)
    old = house_of(world, one)
    world.advance()
    with act(world) as tx:
        leave(tx, one)
        tx.end(old)
    [new] = arrive(world, cohort, 1)
    respond(world, SORTS)
    assert home(world, new) is first
    assert house_of(world, new).replaces == [old.id]


def test_a_tanner_puts_an_empty_house_to_his_own_use() -> None:
    world, _ = settled(1, tanners=1)
    tanner = next(one for one in world.ask.standing(Household) if one.craft)
    neighbour = next(one for one in world.ask.standing(Household) if not one.craft)
    old = house_of(world, neighbour)
    plot = home(world, neighbour)
    assert isinstance(TANNER.home, TakePlot)
    world.advance()
    with act(world) as tx:
        leave(tx, neighbour)
        TANNER.home.house.move_into(tx, old, tanner, tx.why)
        move_in(tx, tanner, plot)
    new = world.ask.standing(Building)[-1]
    assert (new.use, new.trade, new.replaces, new.plot) == ("tannery", "tanner", [old.id], plot.id)
    assert new.geom.equals(old.geom)
    assert "household.home.tanner.changed" in SORTS.sentences()


def test_a_tanner_lives_nearer_the_water_than_the_others_do() -> None:
    world, _ = settled(30, tanners=4)
    water = world.ask.ground(Ground).water_outline
    far = {True: list[float](), False: list[float]()}
    for one in world.ask.standing(Household):
        far[one.craft is not None].append(home(world, one).geom.distance(water))
    assert sum(far[True]) / 4 < sum(far[False]) / 30


def test_more_than_there_is_room_for_wait_and_no_place_is_tried_twice() -> None:
    world, _ = settled(300)
    homed = [one for one in world.ask.standing(Household) if home_of(world.ask, one)]
    assert 50 < len(homed) < 300
    assert len(world.ask.view(STRIPS.free_lots)) == 0
    acts = len(world.history.acts)
    world.advance()
    assert respond(world, SORTS) == []
    assert len(world.history.acts) == acts


def test_the_same_seed_gives_the_same_town() -> None:
    first, again = settled(12, 1)[0], settled(12, 1)[0]
    assert [house.geom.wkb for house in first.ask.ever(Building)] == [
        house.geom.wkb for house in again.ask.ever(Building)
    ]


def test_one_more_tanner_shifts_no_lot_and_no_draw_of_the_others() -> None:
    one, two = settled(12, 1)[0], settled(12, 2)[0]
    offered = [[(lot.frame, lot.taste) for lot in world.ask.view(STRIPS.every_lot)] for world in (one, two)]
    assert offered[0] == offered[1]
    means = [
        [household.means for household in world.ask.standing(Household) if not household.craft]
        for world in (one, two)
    ]
    assert means[0] == means[1]
    frames = [{plot.frame for plot in world.ask.standing(Plot) if not plot.trade} for world in (one, two)]
    assert len(frames[0] & frames[1]) >= 11
