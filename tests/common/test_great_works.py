"""Great works of a body of people: a stronghold, a market place, a bridge, and what each draws (task 5.1)."""

from collections.abc import Sequence

import numpy as np
import pytest
from shapely import Point

from tests.common.first_roads import begun
from tests.common.river_people import STRIPS, household
from tests.model.small_world import act, crossroads
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from townkit.common.arrivals import Arrivals, Draws, drawn
from townkit.common.bridge import BuildBridge
from townkit.common.centres import POWER, TRADE
from townkit.common.comers import travellers_on
from townkit.common.found_compound import CompoundBuilding
from townkit.common.households import Households, homes_agree, households
from townkit.common.kinds import Bridge, Building, Hall, Market, Plot, Road
from townkit.common.market_place import OpenSquare
from townkit.common.stronghold import Stronghold
from townkit.common.walking import ON_FOOT
from townkit.common.wear_road import over_bridges
from townkit.ground.features import Crossing
from townkit.ground.ground import Ground
from townkit.kernel.change import Check
from townkit.kernel.clock import Clock
from townkit.kernel.world import World
from townkit.model.actors import NEVER, ActorSorts, Aim, Body, Given, bring_in
from townkit.model.causes import at_least, none_stands
from townkit.model.pursue import go_on_with_works
from townkit.model.times import Measures
from townkit.model.wants import gather, want_of
from townkit.model.works import LongProject, Works, finished, kept_ground_is_left_alone

CHECKS: Sequence[Check] = (homes_agree, kept_ground_is_left_alone)
PEOPLE = Households(name="household", title="household", home=household(None))

HALL = Stronghold(
    because="To hold the crossing",
    title="The hall",
    buildings=(
        CompoundBuilding(use="keep", material="stone", floors=3, parts=((-9, -6, 16, 14),), years=8),
        CompoundBuilding(use="great hall", material="timber", parts=((12, 6, 10, 20),), years=4),
    ),
    away=(85, 140),
    radius=(29, 32),
    margin=20,
    clear=30,
    centre_of=(POWER,),
    draws=Draws(households=30, per_year=1),
    way="The way up to the hall",
)
SQUARE = OpenSquare(
    because="Rents and tolls",
    title="Market place",
    form=STRIPS,
    centre_of=(TRADE,),
    draws=Draws(households=80, per_year=0.5),
)


def ruler(*aims: Aim) -> Body:
    return Body(name="ruler", title="the ruler", aims=aims)


SEAT = Aim(name="seat", project=HALL, when=at_least(households, 1) & none_stands(Hall), patience=1)
MARKET = Aim(name="market", project=SQUARE, when=at_least(households, 1) & none_stands(Market), patience=1)


def go_on(world: World, sorts: ActorSorts) -> None:
    """A turn later: what they have begun goes on, and then they act. As in a turn (`townkit.model.turn`)."""
    world.advance()
    eyes = eyes_of(world, sorts)
    for want in gather(eyes):
        if isinstance(want.aim.project, LongProject) and (now := want.as_it_is(eyes)):
            go_on_with_works(world, eyes, now)
    respond(world, sorts)


def with_homes(count: int = 16) -> World:
    world = crossroads(checks=CHECKS)
    cohort = founded(world, PEOPLE)
    arrive(world, cohort, count)
    respond(world, ActorSorts("a test", [PEOPLE]))
    world.advance()
    return world


# ---- A stronghold


def test_a_stronghold_is_begun_with_its_ring_and_way_up_and_counts_only_when_its_buildings_stand() -> None:
    world = with_homes()
    body = ruler(SEAT)
    sorts = ActorSorts("a test", [PEOPLE, body])
    lord = founded(world, body)
    respond(world, sorts)
    [hall] = world.ask.standing(Hall)
    [works] = world.ask.standing(Works)
    assert hall.id in works.parts and hall.centre_of == (POWER,) and hall.apart == HALL.apart
    assert not finished(world.ask, Hall)
    assert all(building.plot != hall.id for building in world.ask.standing(Building))
    heart = (150, 150)
    assert 85 <= hall.geom.centroid.distance(Point(heart)) <= 140 + 24
    # The way up is laid, joined to the streets, and named.
    ways = [world.ask.find(Road, one) for one in hall.ways]
    assert ways and all(way.title == "The way up to the hall" for way in ways)
    assert min(way.geom.distance(hall.geom) for way in ways) < 2
    # It is still wanted, for what is half built does not count, and it goes on until it is done.
    assert want_of(lord, SEAT, eyes_of(world, sorts))
    for _ in range(3):
        go_on(world, sorts)
    assert finished(world.ask, Hall) == [hall]
    raised = [building for building in world.ask.standing(Building) if building.plot == hall.id]
    assert sorted(building.use for building in raised) == ["great hall", "keep"]
    assert not world.ask.standing(Works)


def test_nothing_lived_on_is_left_in_the_ring() -> None:
    world = with_homes(30)
    body = ruler(SEAT)
    founded(world, body)
    respond(world, ActorSorts("a test", [PEOPLE, body]))
    [hall] = world.ask.standing(Hall)
    for plot in world.ask.standing(Plot):
        assert plot.geom.intersection(hall.geom).area < 1


# ---- A market place


def test_a_market_place_opens_at_the_heart_with_a_street_round_it_and_the_houses_in_the_way_go() -> None:
    world = with_homes(24)
    before = {house.id for house in world.ask.standing(Building)}
    body = ruler(MARKET)
    sorts = ActorSorts("a test", [PEOPLE, body])
    founded(world, body)
    respond(world, sorts)
    [market] = world.ask.standing(Market)
    assert market.centre_of == (TRADE,) and market.geom.distance(Point(150, 150)) < 1
    assert 54 * 22 * 0.5 < market.geom.area < 72 * 30
    gone = before - {house.id for house in world.ask.standing(Building)}
    assert gone, "a house stood by the heart, in the way"
    assert all(world.ask.find(Building, one).why for one in gone)
    # The street round it: inside the square, so that plots facing it stand at its edge.
    round_it = [world.ask.find(Road, one) for one in market.ways]
    assert len(round_it) >= 2 and all(market.geom.buffer(0.5).contains(road.geom) for road in round_it)
    # Those who lost their house build again, and nobody builds on the square.
    world.advance()
    respond(world, sorts)
    for plot in world.ask.standing(Plot):
        assert plot.geom.intersection(market.geom).area < 1


def test_a_market_place_draws_households_from_the_year_it_opens_as_many_as_it_says() -> None:
    world = with_homes()
    body = ruler(MARKET)
    founded(world, body)
    assert world.ask.view(drawn) == 0
    respond(world, ActorSorts("a test", [PEOPLE, body]))
    assert world.ask.view(drawn) == 0
    world.advance()
    assert world.ask.view(drawn) == pytest.approx(0.5 * 10)
    while world.clock.now < world.clock.last:
        world.advance()
    assert world.ask.view(drawn) == pytest.approx(min(80, 0.5 * 90))


def test_newcomers_come_for_what_the_town_draws() -> None:
    shock = Arrivals(title="people", because="They came")
    clock = Clock(first=1000, last=1100, step=10)
    blows = list(shock.strike(None, Measures(households=10, drawn=5.0), {"arrivals": 12.0}, clock, None))  # type: ignore[arg-type]
    assert [blow.count for blow in blows] == [7]  # type: ignore[union-attr]


# ---- A bridge


BRIDGE = BuildBridge(because="Carts waited on high water", title="Bridge", traffic=1.5, each=4.0)
CROSS = Aim(name="bridge", project=BRIDGE, when=none_stands(Bridge), patience=1)


def test_a_bridge_goes_up_an_arch_at_a_time_and_takes_the_wait_off_the_ford_only_when_it_stands() -> None:
    run = begun()
    world = run.world
    ground = world.ask.ground(Ground)
    [ford] = ground.features_of(Crossing)
    assert BRIDGE.arches(ford) == 3 and BRIDGE.years(ford) == 12
    over = [
        road
        for road in world.ask.standing(Road)
        if road.geom.distance(ford.line) < ford.breadth and ground.meets_water(road.geom) and road.passing
    ]
    assert over, "the travellers' road crosses at the ford"
    before = {road.id: travellers_on(world.ask, road) for road in world.ask.standing(Road)}
    wet = ground.water & ground.cells_in(ford.area)
    waiting = world.ask.view(ON_FOOT.cost, now=True)[wet].mean()
    body = ruler(CROSS)
    sorts = ActorSorts("a test", [body])
    founded(world, body)
    respond(world, sorts)
    [works] = world.ask.standing(Works)
    assert not world.ask.standing(Bridge) and works.plan
    # Half built, nothing of it counts: two arches stand after the first turn, and the third is not up.
    go_on(world, sorts)
    [works] = world.ask.standing(Works)
    assert len(works.plan) == 1 and not world.ask.standing(Bridge)
    assert world.ask.view(ON_FOOT.cost, now=True)[wet].mean() == waiting and over_bridges(world.ask) == 1
    go_on(world, sorts)
    [bridge] = world.ask.standing(Bridge)
    assert bridge.geom.length > ford.width and not world.ask.standing(Works)
    assert world.ask.view(ON_FOOT.cost, now=True)[wet].mean() < waiting
    assert over_bridges(world.ask) == 1.5
    for road in over:
        now = world.ask.find(Road, road.id)
        assert travellers_on(world.ask, now) == pytest.approx(1.5 * before[road.id])


# ---- A date that is given


def test_a_given_date_with_odds_may_never_come_and_the_odds_move_no_date() -> None:
    def date(odds: float, seed: int) -> int:
        aim = Aim(
            name="seat",
            project=HALL,
            when=none_stands(Hall),
            given=Given(because="history", earliest=1060, spread=50, odds=odds),
        )
        world = World(crossroads().ask.ground(Ground), Clock(first=1000, last=1100, step=10), seed=seed)
        with act(world) as tx:
            return bring_in(world, tx, ruler(aim)).begins["seat"]
        raise AssertionError("the act gave up")

    for seed in range(1, 6):
        first = date(1.0, seed)
        assert 1010 <= first <= 1110
        some = date(0.5, seed)
        assert some in (first, NEVER)
        assert date(0.0, seed) == NEVER


def test_the_drawn_households_count_from_the_year_a_works_was_finished() -> None:
    world = with_homes()
    body = ruler(SEAT)
    sorts = ActorSorts("a test", [PEOPLE, body])
    founded(world, body)
    respond(world, sorts)
    assert world.ask.view(drawn) == 0
    years = []
    for _ in range(4):
        go_on(world, sorts)
        years.append(world.ask.view(drawn))
    assert years[0] == 0 and years[-1] > 0
    assert np.all(np.diff(years) >= 0)
