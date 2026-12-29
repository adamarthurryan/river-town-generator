"""Lanes: where people would cut one, how it is cut, what it does to plots in its way, and who wants it."""

from collections.abc import Sequence

import numpy as np
import pytest
from shapely import Point, Polygon

from tests.common.river_people import STRIPS, TANNER, household, people_of
from tests.model.small_world import act, make_street, new_world, put_heart
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from townkit.common.centres import HEART
from townkit.common.cut_lane import CutLane, Target, compare, few_free_places, seekers
from townkit.common.fields import Walk
from townkit.common.households import Craft, Household, Households, home_of, homes_agree
from townkit.common.kinds import Building, Compound, Plot, Road
from townkit.common.road_net import RoadNet
from townkit.common.take_plot import TakePlot
from townkit.common.walking import NEW_STREET, streets
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.kernel.change import Check
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts, Aim, Body
from townkit.model.pursue import Table, choice_of, list_options, pursue
from townkit.model.wants import Want, gather
from townkit.model.works import kept_ground_is_left_alone

HOME = household(least=None)
LANE = CutLane(needs={"near.heart": 3.0}, because="A way in behind the streets")
COMMUNE = Body(
    name="commune",
    title="households together",
    aims=(Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=3),),
)
PEOPLE = people_of(HOME)
SORTS = ActorSorts("a test", [PEOPLE, COMMUNE])
CHECKS: Sequence[Check] = (homes_agree, kept_ground_is_left_alone)


def high_street(checks: Sequence[Check] = CHECKS) -> World:
    """One street from west to east, with the heart in its middle. The stream is to the north."""
    world = new_world(checks=checks)
    make_street(world, (10, 150), (410, 150))
    put_heart(world, (210, 150))
    return world


def settled(count: int) -> tuple[World, list[Household]]:
    world = high_street()
    cohort = founded(world, PEOPLE)
    came = arrive(world, cohort, count)
    respond(world, ActorSorts("households", [PEOPLE]))
    return world, came


def commune_of(world: World) -> Actor:
    """The commune, which is brought in if it is not there."""
    found = [one for one in world.ask.standing(Actor) if one.sort is COMMUNE]
    return found[0] if found else founded(world, COMMUNE)


def table_of(world: World) -> Table[Target]:
    commune = commune_of(world)
    want = Want(commune, COMMUNE.aims[0], 1.0)
    return list_options(world, eyes_of(world, SORTS), want, LANE)


def cut(world: World, row: int, lane: CutLane = LANE) -> tuple[bool, str | None]:
    """Cuts the lane of one line of the table, as the commune."""
    table = table_of(world)
    table.open[:] = False
    table.open[row] = True
    found = choice_of(world, table, table.case.want.actor, LANE.weights, "commune.frontage")
    assert found
    _, chosen = found
    with world.act(by=table.case.want.actor.source, why=chosen.reason) as tx:
        lane.carry_out(tx, chosen)
    return tx.done, tx.given_up


def best_row(world: World) -> int:
    table = table_of(world)
    best = table.best(table.case.want.actor, LANE.weights)
    assert best
    return best.row


# ---- Where


def test_a_lane_may_end_only_on_deep_dry_level_ground_away_from_the_water() -> None:
    world = high_street()
    ground = world.ask.ground(Ground)
    behind = LANE.behind(world.ask)
    assert len(behind)
    found = world.ask.view(streets, now=True)
    assert (behind.depth > LANE.gap).all() and (behind.depth <= LANE.farthest).all()
    assert (found.distance[behind.cells] == behind.depth).all()
    assert not ground.wet[behind.cells].any()
    assert (ground.slope[behind.cells] < LANE.steep).all()
    assert (ground.distance_to_water[behind.cells] > LANE.bank).all()


def test_each_is_read_as_if_from_the_nearest_street() -> None:
    world = high_street()
    behind = LANE.behind(world.ask)
    assert np.allclose(behind.places.fronts[:, 1], 155)  # the middle of the cells of the street
    assert np.allclose(behind.places.fronts[:, 0], behind.places.middles[:, 0])


def test_the_walk_down_the_lane_is_counted() -> None:
    # Or ground behind promises more than the lots of a lane give, and a lane is cut that nobody takes.
    world = high_street()
    behind = LANE.behind(world.ask)
    outlook = eyes_of(world, SORTS).outlook
    at_the_street = Places(behind.places.fronts, behind.places.fronts, behind.places.facing)
    lane = np.hypot(*(behind.places.middles - behind.places.fronts).T)
    pace = Walk(centre=HEART).pace
    walk = outlook.read("walk.heart", behind.places) - outlook.read("walk.heart", at_the_street)
    assert np.allclose(walk, lane / pace)


def test_those_tried_in_a_turn_lie_apart() -> None:
    world = high_street()
    table = table_of(world)
    places = np.array([target.place for target in table.options.what])
    apart = np.hypot(*(places[:, None] - places[None]).transpose(2, 0, 1))
    np.fill_diagonal(apart, np.inf)
    assert apart.min() >= LANE.spacing
    assert len(places) > 3


def test_nothing_is_cut_near_what_stands_apart() -> None:
    world = high_street()
    with act(world) as tx:
        tx.add(Compound, geom=Point(300, 240).buffer(8), title="A castle", road=0, apart=60.0)
    behind = LANE.behind(world.ask)
    metres = np.hypot(*(behind.places.middles - (300, 240)).T)
    assert metres.min() >= 60 - 10  # the middle of a cell may be half a cell in
    assert len(behind)


# ---- How


def test_a_lane_runs_from_its_place_to_the_nearest_street_and_joins_it() -> None:
    world = high_street()
    row = best_row(world)
    target = table_of(world).options.what[row]
    done, given_up = cut(world, row)
    assert done, given_up
    first, *lanes = world.ask.standing(Road)
    assert lanes and all(lane.grade[-1].grade == 0 for lane in lanes)
    far_end = max((lane.geom.coords[-1] for lane in lanes), key=lambda end: Point(end).distance(first.geom))
    assert Point(far_end).distance(Point(target.place)) < 10
    net = RoadNet(world.ask.standing(Road))
    assert all(net.are_joined(lane, first) for lane in lanes)
    assert sum(lane.geom.length for lane in lanes) >= LANE.shortest


def test_it_goes_on_to_a_street_on_the_other_side_if_one_is_near() -> None:
    world = new_world(checks=CHECKS)
    north = make_street(world, (10, 110), (410, 110))
    south = make_street(world, (10, 290), (410, 290))
    put_heart(world, (210, 110))
    # The land rises to the south of the small map, so the way there costs more than it would on the level.
    through = CutLane(needs={"near.heart": 3.0}, because="A way through", through=900)
    done, given_up = cut(world, best_row(world), through)
    assert done, given_up
    lanes = [road for road in world.ask.standing(Road) if road not in (north, south)]
    ends = [Point(end) for lane in lanes for end in (lane.geom.coords[0], lane.geom.coords[-1])]
    assert min(end.distance(north.geom) for end in ends) < 0.01
    assert min(end.distance(south.geom) for end in ends) < 0.01


def test_a_lane_that_would_be_too_short_is_given_up() -> None:
    world = high_street()
    short = CutLane(needs={"near.heart": 3.0}, because="A way in", shortest=1000)
    table = table_of(world)
    found = choice_of(world, table, table.case.want.actor, LANE.weights, "commune.frontage")
    assert found
    _, chosen = found
    with world.act(by=table.case.want.actor.source, why=chosen.reason) as tx:
        short.carry_out(tx, chosen)
    assert tx.given_up and "not worth it" in tx.given_up
    assert len(world.ask.standing(Road)) == 1


def test_plots_in_its_way_are_cut_back_or_end_and_their_people_want_again() -> None:
    world, came = settled(40)
    plots_before = {plot.id for plot in world.ask.standing(Plot)}
    done = False
    for row in range(len(table_of(world).options)):
        done, _ = cut(world, row)
        if done and set(plot.id for plot in world.ask.standing(Plot)) != plots_before:
            break
    assert done
    ended = [plot for plot in world.ask.ever(Plot) if plot.end is not None]
    cut_back = [plot for plot in world.ask.standing(Plot) if plot.was]
    assert ended or cut_back
    for plot in ended:
        assert plot.why and plot.why.key == "commune.frontage.through"
    without_home = [one for one in came if home_of(world.ask, one) is None]
    assert len(without_home) == len(ended)
    fallen = [house for house in world.ask.ever(Building) if house.end is not None]
    eyes = eyes_of(world, SORTS)
    wants = {want.aim.name: want for want in gather(eyes)}
    if without_home:
        assert set(wants["home"].members) == set(without_home)
    with_plot_and_no_house = [house for house in fallen if house.plot not in {plot.id for plot in ended}]
    if with_plot_and_no_house:
        assert "house" in wants


# ---- Who wants it


def test_frontage_is_not_lacking_while_good_places_are_free() -> None:
    world, _ = settled(2)
    eyes = eyes_of(world, SORTS)
    assert COMMUNE.aims[0].when.look(eyes, commune_of(world)).size == 0


def test_who_came_this_year_and_found_a_home_seeks_no_more() -> None:
    # Else a lane was cut for them after they had settled, and often nobody came to live on it.
    world, came = settled(90)
    housed = [one for one in came if home_of(world.ask, one) is not None]
    assert housed and all(one.start == world.ask.year for one in housed)
    assert set(seekers(world.ask, None)) == {one for one in came if home_of(world.ask, one) is None}


def test_frontage_is_lacking_when_those_who_seek_find_no_place_that_will_do() -> None:
    world, _ = settled(90)
    assert seekers(world.ask, None)
    eyes = eyes_of(world, SORTS)
    lack = COMMUNE.aims[0].when.look(eyes, commune_of(world))
    assert lack.size > 0.5
    # It is the commune's want, and one lane meets it: the next free places are on the lane.
    done = respond(world, SORTS)
    assert any(chosen.case.want.aim.name == "frontage" for chosen in done)


def test_the_place_that_is_measured_is_the_place_the_lane_goes_to() -> None:
    # Else the lack is measured at one place and the lane cut at another, and the lack never closes.
    world, _ = settled(90)
    commune_of(world)
    eyes = eyes_of(world, SORTS)
    going = LANE.goes_to(eyes)
    assert going is not None
    target, line = going
    assert np.allclose(line.coords[-1], target.place) or line.distance(Point(target.place)) < 1
    [chosen] = [one for one in respond(world, SORTS) if one.case.want.aim.name == "frontage"]
    assert np.allclose(chosen.option.place, target.place)


def test_a_lane_is_measured_by_the_best_of_its_lots_as_many_as_seek() -> None:
    # Its far end is its worst lot: those near its mouth are nearer the heart.
    world, _ = settled(90)
    eyes = eyes_of(world, SORTS)
    going = LANE.goes_to(eyes)
    assert going is not None
    target, line = going
    lots = LANE.lots_on(world.ask, line, HOME.form)
    assert len(lots) > 4
    assert (lots.facing == NEW_STREET).all()
    scores = np.sort(eyes.outlook.score(HOME.field_weights("a test"), lots).total)[::-1]
    assert LANE.offers(eyes, HOME, 1) == pytest.approx(scores[0])
    assert LANE.offers(eyes, HOME, 3) == pytest.approx(scores[:3].mean())
    assert LANE.offers(eyes, HOME, 1000) == pytest.approx(scores.mean())
    at_the_end = Places(np.array([target.place]), lots.fronts[:1], [NEW_STREET])
    assert scores[0] > eyes.outlook.score(HOME.field_weights("a test"), at_the_end).total[0]
    assert compare(eyes, HOME, LANE, 3).behind == pytest.approx(scores[:3].mean())


def test_lots_that_stand_on_plots_are_not_offered() -> None:
    world, _ = settled(90)
    going = LANE.goes_to(eyes_of(world, SORTS))
    assert going is not None
    lots = LANE.lots_on(world.ask, going[1], HOME.form)
    plots = [plot.geom for plot in world.ask.standing(Plot)]
    assert not any(plot.contains(Point(middle)) for middle in lots.middles.tolist() for plot in plots)


def test_a_place_that_no_lane_can_reach_is_not_measured() -> None:
    world = high_street()
    first = table_of(world).options.what[best_row(world)]
    ring = Polygon(Point(first.place).buffer(26).exterior, [Point(first.place).buffer(20).exterior.coords])
    with act(world) as tx:
        tx.add(Compound, geom=ring, title="A churchyard", road=0)
    assert first.place in [target.place for target in table_of(world).options.what]
    going = LANE.goes_to(eyes_of(world, SORTS))
    assert going is not None
    assert not np.allclose(going[0].place, first.place)
    assert isinstance(LANE.plan(world.ask, first), str)
    nowhere = CutLane(needs={"near.heart": 3.0}, because="A way in", shortest=1000)
    assert nowhere.goes_to(eyes_of(world, SORTS)) is None


def test_a_craft_cuts_a_lane_of_its_own_to_ground_that_suits_it_better() -> None:
    home = TANNER.home
    assert isinstance(home, TakePlot)
    tan_yard = TakePlot(
        form=STRIPS,
        house=home.house,
        # Water counts for more than the walk down the lane to the high street takes off.
        needs={"water": 10.0, "near.heart": 1.5, "steepness": -9.0},
        because="Room for a tan yard",
    )
    tanner = Craft(
        name="tanner",
        title="Tanner",
        home=tan_yard,
        way=CutLane(weighs_as=tan_yard, because="A way to the water"),
    )
    people = Households(name="household", title="household", home=HOME, crafts=(tanner,))
    sorts = ActorSorts("a test", [people])
    world = high_street()
    cohort = founded(world, people)
    arrive(world, cohort, 1, craft="tanner")
    eyes = eyes_of(world, sorts)
    assert "way.tanner" in {want.aim.name for want in gather(eyes)}
    [want] = [want for want in gather(eyes) if want.aim.name == "way.tanner"]
    [chosen] = pursue(world, eyes, want)
    target: Target = chosen.option
    assert world.ask.ground(Ground).distance_to_water[target.cell] < 70
    assert len(world.ask.standing(Road)) > 1


def test_a_way_must_be_a_lane() -> None:
    with pytest.raises(TypeError, match="CutLane"):
        Households(name="household", title="household", home=HOME, way=HOME, crafts=()).every_aim()
