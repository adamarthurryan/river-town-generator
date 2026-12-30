"""Plots split and joined: by heirs when a house is worn out, and by a neighbour when a plot is empty."""

from shapely import box

from tests.common.river_people import STRIPS, TIMBER
from tests.model.small_world import act, crossroads
from tests.model.stand_ins import founded, respond
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.frame import Frame
from townkit.common.households import (
    WORN_OUT,
    Household,
    Households,
    home_of,
    homes_agree,
    house_on,
    move_in,
    outbuildings_on,
)
from townkit.common.kinds import Building, Plot, Road, Vacancy
from townkit.common.split_join import JoinPlots, Split
from townkit.common.take_plot import TakePlot
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts

SPLIT = Split(because="Split in two as rents rose", often=1.0, full=1.0)
JOIN = JoinPlots(
    because="A neighbour bought the plot next door", joined="Two plots bought up", rate="plot.merge_rate"
)
MERGING = {"plot.merge_rate": 1.0}


def people(split: Split | None = None, join: JoinPlots | None = None) -> Households:
    house = BuildHouse(because="Built again", form=FrontHouse(), materials=(TIMBER,), split=split, join=join)
    home = TakePlot(because="Room for a house", form=STRIPS, house=house, needs={"taste": 0.0})
    return Households(name="household", title="household", home=home)


def lives_on(world: World, cohort: Actor, west: float, wide: float = 10.0, empty: bool = False) -> Plot:
    """A plot on the busy street, south of it, from `west` so many metres along, with a house on it. Somebody
    lives there, unless it is `empty`."""
    [busy] = [road for road in world.ask.standing(Road) if road.through]
    with act(world) as tx:
        east, front, back = west + wide, 156.0, 186.0
        plot = tx.add(
            Plot,
            geom=box(west, front, east, back),
            frame=Frame((west, front), (east, front), (west, back), (east, back)),
            road=busy.id,
        )
        if empty:
            tx.change(plot).empty = [Vacancy(world.year, None)]
        else:
            one = tx.add(Household, name=f"of {west}", belongs_to=[cohort.id], means=0.5)
            move_in(tx, one, plot)
            tx.add(
                Building,
                geom=box(west + 0.5, front + 1, east - 0.5, front + 9),
                plot=plot.id,
                material="timber",
                use="house",
                floors=1,
            )
        return plot
    raise AssertionError("the act gave up")


def wears_out(world: World, plot: Plot) -> None:
    with world.act(by=Source(Mover.PROCESS, "time"), why=Reason(WORN_OUT)) as tx:
        house = house_on(tx.ask, plot)
        assert house
        tx.end(house)
    world.advance()


def town(sort: Households) -> tuple[World, Actor, ActorSorts]:
    world = crossroads(checks=[homes_agree])
    return world, founded(world, sort), ActorSorts("a test", [sort])


# ---- Split


def test_a_wide_plot_near_the_heart_is_split_and_a_newcomer_builds_on_one_half() -> None:
    world, cohort, sorts = town(people(split=SPLIT))
    plot = lives_on(world, cohort, 160, wide=12)
    [heirs] = world.ask.standing(Household)
    wears_out(world, plot)
    respond(world, sorts)
    assert plot.end == world.year and plot.why and plot.why.key == "household.house.split"
    halves = world.ask.standing(Plot)
    assert len(halves) == 2 and all(half.replaces == [plot.id] for half in halves)
    assert sorted(round(half.frame.width, 1) for half in halves) == [6.0, 6.0]
    assert abs(sum(half.geom.area for half in halves) - plot.geom.area) < 1
    newcomer = next(one for one in world.ask.standing(Household) if one is not heirs)
    assert {home_of(world.ask, heirs), home_of(world.ask, newcomer)} == set(halves)
    assert all(house_on(world.ask, half) for half in halves)


def test_a_narrow_plot_or_one_far_from_the_heart_is_not_split() -> None:
    for wide, within in ((10.0, 330.0), (12.0, 1.0)):
        world, cohort, sorts = town(people(split=Split(because="Split", often=1, full=1, within=within)))
        plot = lives_on(world, cohort, 160, wide=wide)
        wears_out(world, plot)
        respond(world, sorts)
        assert world.ask.standing(Plot) == [plot]
        assert house_on(world.ask, plot)


def test_a_house_that_fell_otherwise_does_not_split_its_plot() -> None:
    world, cohort, sorts = town(people(split=SPLIT))
    plot = lives_on(world, cohort, 160, wide=12)
    with world.act(by=Source(Mover.ACTOR, "commune"), why=Reason("a lane went through")) as tx:
        house = house_on(tx.ask, plot)
        assert house
        tx.end(house)
    world.advance()
    respond(world, sorts)
    assert world.ask.standing(Plot) == [plot]


# ---- Joined when a house is worn out


def test_heirs_buy_the_plot_next_door_and_who_lived_there_leaves() -> None:
    world, cohort, sorts = town(people(join=JOIN))
    plot = lives_on(world, cohort, 160)
    other = lives_on(world, cohort, 170)
    heirs, seller = (one for one in world.ask.standing(Household))
    sold = house_on(world.ask, other)
    wears_out(world, plot)
    respond(world, sorts, MERGING)
    [joined] = world.ask.standing(Plot)
    assert joined.replaces == [plot.id, other.id] and joined.cause.key == "household.house.joined"
    assert round(joined.frame.width, 1) == 20 and abs(joined.geom.area - 600) < 1
    assert seller.end == world.year and seller.why and seller.why.key == "household.house.joined"
    assert sold and sold.end == world.year
    assert home_of(world.ask, heirs) is joined and house_on(world.ask, joined)


def test_plots_are_not_joined_without_the_times_nor_when_too_wide() -> None:
    for merging, up_to in ((0.0, 24.0), (1.0, 19.0)):
        join = JoinPlots(because="Bought", joined="Joined", rate="plot.merge_rate", up_to=up_to)
        world, cohort, sorts = town(people(join=join))
        plot = lives_on(world, cohort, 160)
        other = lives_on(world, cohort, 170)
        wears_out(world, plot)
        respond(world, sorts, {"plot.merge_rate": merging})
        assert set(world.ask.standing(Plot)) == {plot, other}


def test_a_plot_across_a_gap_is_no_neighbour() -> None:
    world, cohort, sorts = town(people(join=JOIN))
    plot = lives_on(world, cohort, 160)
    lives_on(world, cohort, 172)
    wears_out(world, plot)
    respond(world, sorts, MERGING)
    assert len(world.ask.standing(Plot)) == 2


# ---- An empty plot bought by a neighbour


def workshop(world: World, plot: Plot) -> Building:
    with act(world) as tx:
        return tx.add(
            Building,
            geom=box(plot.frame.front_start[0] + 1, 175, plot.frame.front_start[0] + 5, 180),
            plot=plot.id,
            material="timber",
            use="workshop",
            floors=1,
            outbuilding=True,
        )
    raise AssertionError("the act gave up")


def test_a_neighbour_buys_an_empty_plot_and_keeps_its_house_and_what_stands_beside_it() -> None:
    join = JoinPlots(because="A neighbour bought the plot next door", joined="Joined", empty=1000.0)
    world, cohort, sorts = town(people(join=join))
    plot = lives_on(world, cohort, 160)
    house = house_on(world.ask, plot)
    assert house
    shed = workshop(world, plot)
    empty = lives_on(world, cohort, 170, empty=True)
    [neighbour] = world.ask.standing(Household)
    world.advance()
    respond(world, sorts)
    [joined] = world.ask.standing(Plot)
    assert joined.replaces == [plot.id, empty.id]
    assert home_of(world.ask, neighbour) is joined
    kept = house_on(world.ask, joined)
    assert kept and kept.replaces == [house.id] and kept.geom.equals(house.geom)
    assert kept.built_in == house.start and kept.cause.key == "household.next_door"
    [moved] = outbuildings_on(world.ask, joined)
    assert moved.replaces == [shed.id] and moved.built_in == shed.start


def test_nobody_buys_an_empty_plot_without_a_join() -> None:
    world, cohort, sorts = town(people())
    lives_on(world, cohort, 160)
    lives_on(world, cohort, 170, empty=True)
    world.advance()
    respond(world, sorts)
    assert len(world.ask.standing(Plot)) == 2
