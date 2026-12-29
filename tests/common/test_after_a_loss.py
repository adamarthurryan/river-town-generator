"""Standing wants after a loss (task 5.8): a home, a way round, a landing and a centre, on hand-made worlds.

Nothing here says "after the sea". Each is a want that is always there, and a loss only makes it arise.
"""

import pytest
from shapely import LineString, Point, box

from tests.common.first_roads import WEST, begun
from tests.common.test_consequences import STREAM, a_world, by_nature
from tests.common.test_great_works import MARKET, PEOPLE, ruler, with_homes
from tests.common.test_way_out import lives_on, lost, people, town
from tests.model.small_world import act, add_plot
from tests.model.stand_ins import arrive, founded, respond
from townkit.common import way_out
from townkit.common.consequences import GONE_FOR_GOOD, InATown, gone_for_good, measures
from townkit.common.frame import Frame
from townkit.common.households import Household, Households, home_of, move_in, move_out
from townkit.common.kinds import Building, Compound, Heart, LostGround, Market, Plot, Road
from townkit.common.plot_form import Lot
from townkit.common.quay import lost_this_year
from townkit.common.way_out import WayToYard, reached, would_cut_off, yards_cut_off
from townkit.ground.ground import Ground
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts

# ---- A home


def test_nobody_makes_a_home_on_a_plot_or_a_lot_from_which_no_street_leads_out() -> None:
    world, cohort, _, road, lane = town(people())
    plot = lives_on(world, cohort, 201, 200, lane)
    [household] = world.ask.standing(Household)
    with act(world) as tx:
        move_out(tx, tx.ask.find(Household, household.id))
    plot = world.ask.find(Plot, plot.id)
    frame = Frame((201, 220), (201, 230), (221, 220), (221, 230))
    on_lane = Lot(lane.id, frame, box(201, 220, 221, 230), 0.5)
    on_road = Lot(road.id, frame, box(240, 104, 250, 114), 0.5)
    assert reached(world.ask, [plot, on_lane, on_road]) == [plot, on_lane, on_road]
    rest = lost(world, lane, (150, 240))
    assert rest is not None
    on_rest = Lot(rest.id, frame, box(201, 220, 221, 230), 0.5)
    assert reached(world.ask, [world.ask.find(Plot, plot.id), on_rest, on_road]) == [on_road]


def test_in_a_world_where_no_street_leads_out_every_place_will_do() -> None:
    world = a_world()
    with act(world) as tx:
        add_plot(tx, (100, 100))
    plots = world.ask.standing(Plot)
    assert reached(world.ask, plots) == list(plots)


def lost_their_plots(gone: tuple[float, float]) -> tuple[World, list[Household]]:
    """Six households on plots by the stream, whose ground the stream takes. Their people say what share of
    those who lose their plot leave for good."""
    world = a_world()
    cohort = founded(
        world, Households(name="household", title="household", home=people().home, gone_for_good=gone)
    )
    ones = arrive(world, cohort, 8)
    with act(world) as tx:
        for number, one in enumerate(ones[:6]):
            plot = add_plot(tx, (60 + 20 * number, 120))
            move_in(tx, tx.ask.find(Household, one.id), plot)
    world.advance()
    with by_nature(world) as tx:
        change = world.ask.ground(Ground).sink(box(40, 100, 200, 140), depth=2)
        InATown().ground_moved(world, tx, change, STREAM)
    return world, ones


@pytest.mark.parametrize(("share", "left"), [((1.0, 1.0), 6), ((0.0, 0.0), 0)])
def test_of_those_who_lose_their_plot_their_peoples_share_leave_for_good(
    share: tuple[float, float], left: int
) -> None:
    world, ones = lost_their_plots(share)
    gone = [one for one in world.ask.ever(Household) if one.end is not None]
    assert len(gone) == left
    assert all(one.why and one.why.key == GONE_FOR_GOOD for one in gone)
    # The others look for another home, and those who had none are left alone.
    staying = [world.ask.find(Household, one.id) for one in ones if one.id not in {g.id for g in gone}]
    assert all(home_of(world.ask, one) is None for one in staying)
    assert len(staying) == 8 - left


def test_those_who_left_for_good_are_drawn_here_no_longer() -> None:
    world, _ = lost_their_plots((1.0, 1.0))
    assert world.ask.view(gone_for_good) == 6
    assert world.ask.view(measures).drawn == -6


# ---- A way to a yard or a hall


def yard_on(world: World, road: Road, west: float, north: float) -> Compound:
    """A yard of 20 by 20 metres beside a street, with a building in it."""
    with act(world) as tx:
        yard = tx.add(Compound, geom=box(west, north, west + 20, north + 20), title="A yard", road=road.id)
        tx.add(
            Building,
            geom=box(west + 4, north + 4, west + 12, north + 12),
            plot=yard.id,
            material="stone",
            use="chapel",
            floors=1,
        )
        return yard
    raise AssertionError("the act gave up")


def test_households_together_lay_a_way_to_a_yard_that_is_cut_off() -> None:
    sort = people()
    world, _, sorts, road, lane = town(sort)
    yard = yard_on(world, lane, 202, 200)
    assert yards_cut_off(world.ask) == []
    rest = lost(world, lane, (150, 240))
    assert yards_cut_off(world.ask) == [yard]
    [done] = respond(world, sorts)
    assert done.reason.key == "household.way_to_yard"
    [way] = [one for one in world.ask.standing(Road) if one.cause.key == "household.way_to_yard"]
    assert way.by.name == "household" and way.geom.distance(road.geom) < 1
    assert rest and way.geom.distance(rest.geom) < 1
    assert yards_cut_off(world.ask) == [] and not way.geom.intersects(yard.geom.buffer(-1))


def test_a_yard_to_which_no_way_can_be_laid_is_given_up_with_what_stands_in_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(way_out, "WAY_TO_YARD", WayToYard(most=5))
    sort = people()
    world, _, sorts, _, lane = town(sort)
    yard = yard_on(world, lane, 202, 200)
    lost(world, lane, (150, 240))
    respond(world, sorts)
    yard = world.ask.find(Compound, yard.id)
    assert yard.end == world.year and yard.why and yard.why.key == "household.way_to_yard.left"
    assert not [one for one in world.ask.standing(Building) if one.plot == yard.id]


def test_a_street_that_is_the_only_way_out_of_a_yard_is_kept() -> None:
    world, _, _, _, lane = town(people())
    yard_on(world, lane, 202, 200)
    assert would_cut_off(world.ask, lane)


def test_every_people_wants_a_way_to_a_yard_in_the_common_words() -> None:
    [aim] = [aim for aim in people().every_aim() if aim.name == "way_to_yard"]
    assert aim.project is way_out.WAY_TO_YARD
    assert set(aim.project.sentences("household.way_to_yard")) == {
        "household.way_to_yard",
        "household.way_to_yard.left",
    }


# ---- A way round


def test_where_no_way_round_is_left_the_travellers_wear_one_through_the_plots() -> None:
    """The road from the west is cut, and a row of plots from edge to edge closes every way round."""
    run = begun()
    world = run.world
    with act(world) as tx:
        for road in [
            one for one in tx.ask.standing(Road) if one.geom.intersects(LineString([(40, 0), (40, 300)]))
        ]:
            tx.end(road)
        for south in range(5, 300, 10):
            add_plot(tx, (40, south))
    for _ in range(3):
        world.advance()
        run.turn()
    west = [road for road in world.ask.standing(Road) if road.geom.distance(Point(WEST.place)) < 10]
    assert west, "a road leads from the west again"
    through = [one for one in world.ask.ever(Plot) if one.why and one.why.key == "travellers.way.through"]
    assert through, "a plot in the way ended"
    assert all(
        not road.geom.intersects(plot.geom.buffer(-0.5))
        for road in world.ask.standing(Road)
        for plot in world.ask.standing(Plot)
    )


# ---- A centre


def test_when_the_heart_is_lost_the_middle_of_the_town_moves_and_that_is_told() -> None:
    run = begun()
    world = run.world
    [first] = world.ask.standing(Heart)
    with act(world) as tx:
        tx.end(first)
    world.advance()
    run.turn()
    [second] = world.ask.standing(Heart)
    assert second.replaces == [first.id]
    [told] = [one for one in world.history.acts if one.told and one.why.key.startswith("travellers.halt")]
    assert told.told is not None and told.told.title.key == "travellers.halt.told_again"
    assert told.told.note is not None and told.told.note.facts["metres"] == round(
        first.geom.distance(second.geom), -1
    )


def test_a_market_place_opened_again_is_told_so() -> None:
    world = with_homes(24)
    body = ruler(MARKET)
    sorts = ActorSorts("a test", [PEOPLE, body])
    founded(world, body)
    respond(world, sorts)
    [market] = world.ask.standing(Market)
    with act(world) as tx:
        tx.end(market)
    world.advance()
    respond(world, sorts)
    keys = [
        one.told.title.key
        for one in world.history.acts
        if one.told and one.why.key.startswith("ruler.market")
    ]
    assert keys == ["ruler.market.told", "ruler.market.told_again"]


# ---- A landing


def test_nothing_is_made_on_ground_in_the_year_it_was_lost() -> None:
    world = a_world()
    with act(world) as tx:
        tx.add(
            LostGround,
            title="Land the sea took",
            geom=box(0, 0, 50, 50),
            start=world.clock.first,
            end=world.year,
        )
    assert lost_this_year(world.ask, box(40, 40, 60, 60))
    assert not lost_this_year(world.ask, box(60, 60, 80, 80))
    world.advance()
    assert not lost_this_year(world.ask, box(40, 40, 60, 60))
