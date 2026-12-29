"""A house with no street in reach that leads out wants a way out: the household lays one, or leaves."""

import pytest
from shapely import LineString, box

from tests.common.river_people import STRIPS, TIMBER
from tests.model.small_world import act, make_street, new_world
from tests.model.stand_ins import founded, respond
from townkit.common import way_out
from townkit.common.back_to_field import BackToField
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.frame import Frame
from townkit.common.households import Household, Households, dweller_of, home_of, homes_agree, move_in
from townkit.common.kinds import Building, Compound, Plot, Road
from townkit.common.take_plot import TakePlot
from townkit.common.way_out import WAY_OUT, WayOut, cut_off, would_cut_off
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts


def people() -> Households:
    house = BuildHouse(because="Built again", form=FrontHouse(), materials=(TIMBER,))
    home = TakePlot(because="Room for a house", form=STRIPS, house=house, needs={"taste": 0.0})
    return Households(name="household", title="household", home=home)


def town(sort: Households) -> tuple[World, Actor, ActorSorts, Road, Road]:
    """A road from edge to edge of the map, west to east, and a lane south from it that ends in the fields."""
    world = new_world(checks=[homes_agree])
    road = make_street(world, (0, 100), (420, 100), through=20)
    lane = make_street(world, (200, 100), (200, 240))
    return world, founded(world, sort), ActorSorts("a test", [sort]), road, lane


def lives_on(world: World, cohort: Actor, west: float, north: float, road: Road) -> Plot:
    """A plot of 10 by 20 metres east of the lane, with a house and somebody in it."""
    with act(world) as tx:
        east, south = west + 20, north + 10
        plot = tx.add(
            Plot,
            geom=box(west, north, east, south),
            frame=Frame((west, north), (west, south), (east, north), (east, south)),
            road=road.id,
        )
        one = tx.add(Household, name=f"of {north}", belongs_to=[cohort.id], means=0.5)
        move_in(tx, one, plot)
        tx.add(
            Building,
            geom=box(west + 1, north + 1, west + 9, south - 1),
            plot=plot.id,
            material="timber",
            use="house",
            floors=1,
        )
        return plot
    raise AssertionError("the act gave up")


def lost(world: World, road: Road, keep: tuple[float, float] | None) -> Road | None:
    """The river takes the part of the lane nearest the road. What is left of it, from `keep`, stays."""
    with world.act(by=Source(Mover.PROCESS, "the river"), why=Reason("flood")) as tx:
        tx.end(road)
        if keep is None:
            return None
        rest = tx.add(Road, geom=LineString([(200, keep[0]), (200, keep[1])]), replaces=[road.id])
        for plot in tx.ask.standing(Plot):
            if plot.road == road.id:
                tx.change(plot).road = rest.id
        return rest
    raise AssertionError("the act gave up")


def test_a_house_whose_lane_leads_out_wants_nothing() -> None:
    world, cohort, sorts, _, lane = town(people())
    lives_on(world, cohort, 201, 200, lane)
    assert cut_off(world.ask) == []
    assert respond(world, sorts) == []


def test_a_house_cut_off_lays_a_way_from_its_lane_to_the_road() -> None:
    world, cohort, sorts, road, lane = town(people())
    plot = lives_on(world, cohort, 201, 200, lane)
    rest = lost(world, lane, (150, 240))
    assert cut_off(world.ask) == [plot]
    [done] = respond(world, sorts)
    assert done.reason.key == "household.way_out"
    [way] = [one for one in world.ask.standing(Road) if one.cause.key == "household.way_out"]
    assert way.cause.key == "household.way_out" and way.by.name == "household"
    assert rest and way.geom.distance(rest.geom) < 1 and way.geom.distance(road.geom) < 1
    assert cut_off(world.ask) == []
    assert plot.road == rest.id


def test_a_house_whose_street_is_gone_lays_a_way_from_its_plot_and_faces_it() -> None:
    world, cohort, sorts, road, lane = town(people())
    plot = lives_on(world, cohort, 201, 200, lane)
    lost(world, lane, None)
    assert cut_off(world.ask) == [plot]
    respond(world, sorts)
    [way] = [one for one in world.ask.standing(Road) if one.cause.key == "household.way_out"]
    assert way.geom.distance(plot.geom) < 1 and way.geom.distance(road.geom) < 1
    assert plot.road == way.id and cut_off(world.ask) == []


def test_two_houses_on_one_lane_lay_one_way() -> None:
    world, cohort, sorts, _, lane = town(people())
    lives_on(world, cohort, 201, 200, lane)
    lives_on(world, cohort, 201, 220, lane)
    lost(world, lane, (150, 240))
    assert len(cut_off(world.ask)) == 2
    assert len(respond(world, sorts)) == 1
    assert cut_off(world.ask) == []


def test_the_way_goes_round_a_yard() -> None:
    world, cohort, sorts, road, lane = town(people())
    lives_on(world, cohort, 201, 200, lane)
    lost(world, lane, (150, 240))
    yard = box(180, 110, 220, 140)
    with act(world) as tx:
        tx.add(Compound, geom=yard, title="A yard", road=road.id)
    respond(world, sorts)
    [way] = [one for one in world.ask.standing(Road) if one.cause.key == "household.way_out"]
    assert not way.geom.intersects(yard) and cut_off(world.ask) == []


def test_where_no_way_can_be_laid_they_leave_and_the_plot_stands_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(way_out, "WAY_OUT", WayOut(most=5))
    world, cohort, sorts, _, lane = town(people())
    plot = lives_on(world, cohort, 201, 200, lane)
    [household] = world.ask.standing(Household)
    lost(world, lane, (150, 240))
    respond(world, sorts)
    assert household.end == world.year and household.why and household.why.key == "household.way_out.left"
    assert (
        not plot.is_lived_on and dweller_of(world.ask, plot) is None and home_of(world.ask, household) is None
    )
    assert len(world.ask.standing(Road)) == 2


def test_every_people_wants_it_in_the_common_words() -> None:
    [aim] = [aim for aim in people().every_aim() if aim.name == "way_out"]
    assert aim.project is WAY_OUT and aim.patience == WAY_OUT.patience
    sentences = WAY_OUT.sentences("household.way_out")
    assert set(sentences) == {"household.way_out", "household.way_out.left"}


def test_a_street_that_is_the_only_way_out_of_a_house_is_not_given_up() -> None:
    world, cohort, _, _, lane = town(people())
    beyond = make_street(world, (200, 240), (300, 240))
    lives_on(world, cohort, 280, 245, beyond)
    assert would_cut_off(world.ask, lane) and would_cut_off(world.ask, beyond)
    for _ in range(6):
        world.advance()
    back = BackToField(because="Nobody built here", left="Left empty", streets=20)
    due = [one for one in back.due(world.ask, _outlook(world, back)) if isinstance(one, Road)]
    assert lane not in due


def _outlook(world: World, back: BackToField):  # noqa: ANN202
    from townkit.common.fields import fields_of_every_town
    from townkit.model.fields import Fields
    from townkit.model.outlook import Outlook

    return Outlook(world, Fields(fields_of_every_town()), also=back.reads)
