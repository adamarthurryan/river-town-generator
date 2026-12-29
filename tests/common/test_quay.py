"""The quay, the landing in use, access by each way in, and those who come by water (task 5.9).

On the hand-made island, with a landing on its south coast. The sea gets deeper by 1 m for each 20 m out.
"""

import math
from dataclasses import replace
from functools import cache

import pytest
from shapely import LineString, Point

from tests.common.river_people import STRIPS
from tests.ground.hand_made_sites import SMALL, island
from tests.model.small_world import act, make_street
from tests.model.stand_ins import eyes_of, founded, respond
from townkit.common.arrivals import Draws, drawn
from townkit.common.comers import Comers, begins_at, coming, drawn_to, who_comes
from townkit.common.consequences import the_sea_as_found
from townkit.common.kinds import Quay, Road, Sea
from townkit.common.quay import (
    BY_WATER,
    BuildQuay,
    QuaySite,
    access,
    access_by_water,
    landing_in_use,
    no_quay_serves,
)
from townkit.ground.features import Landing
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.ground.site import Land, WayIn
from townkit.kernel.clock import Clock
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Aim, Body
from townkit.model.causes import stands
from townkit.model.pursue import go_on_with_works
from townkit.model.times import Context
from townkit.model.wants import gather
from townkit.model.works import LongProject, Works

HERE = Landing(place=(210.0, 250.0), inland=(0.0, -1.0))
"""On the south coast of the island, whose middle is at (210, 150) and whose radius is 100 m."""
BY_SEA = WayIn((210, 292), "water")
BY_LAND = WayIn((5, 150), "land")


@cache
def coast() -> Ground:
    ground = island().make(seed=1, size=SMALL).ground
    return replace(ground, features=(*ground.features, HERE))


def on_the_coast() -> World:
    world = World(coast(), Clock(first=1000, last=1100, step=10), seed=1)
    the_sea_as_found(world, Land(coast(), (210.0, 241.0), (BY_SEA,), "the sea"))
    return world


def a_quay(world: World, line: LineString) -> Quay:
    with act(world) as tx:
        return tx.add(Quay, title="Quay", geom=line)
    raise AssertionError("the act gave up")


def at(landing: Landing | None) -> Place:
    assert landing is not None
    return landing.place


# ---- The landing in use


def test_without_a_quay_boats_land_where_the_ground_says() -> None:
    assert world_landing(on_the_coast()) == HERE.place


def world_landing(world: World) -> Place:
    return at(world.ask.view(landing_in_use))


def test_a_quay_that_ships_reach_is_the_landing() -> None:
    world = on_the_coast()
    a_quay(world, LineString([(190, 252), (230, 252)]))
    assert world_landing(world) == pytest.approx((210, 252))


def test_a_quay_far_from_the_water_serves_no_ships() -> None:
    world = on_the_coast()
    a_quay(world, LineString([(190, 200), (230, 200)]))
    assert world_landing(world) == HERE.place


def test_where_there_is_no_landing_there_is_none_in_use_and_the_sea_is_open() -> None:
    ground = island().make(seed=1, size=SMALL).ground
    world = World(ground, Clock(first=1000, last=1100, step=10), seed=1)
    assert world.ask.view(landing_in_use) is None
    assert world.ask.view(access_by_water) == 1


# ---- Access by each way in


def test_by_land_access_is_whole_and_by_water_it_is_less_without_a_quay() -> None:
    world = on_the_coast()
    without = access(world.ask, BY_SEA)
    assert access(world.ask, BY_LAND) == 1
    # Deep water, 2.5 m or more, lies some 50 m out: so the land lets ships come at less than 1.
    assert 0 < without < BY_WATER.without_quay
    a_quay(world, LineString([(190, 252), (230, 252)]))
    assert access(world.ask, BY_SEA) == pytest.approx(without / BY_WATER.without_quay, rel=0.1)


def test_ships_come_worse_the_further_off_deep_water_lies() -> None:
    world = on_the_coast()
    reach = access(world.ask, BY_SEA) / BY_WATER.without_quay
    ground = coast()
    rows, columns = (ground.water & (-ground.elevation > BY_WATER.deep)).nonzero()
    deep = [
        math.hypot(east - HERE.place[0], south - HERE.place[1])
        for east, south in ground.places_of((rows, columns))
    ]
    assert reach == pytest.approx(math.exp(-(min(deep) - BY_WATER.near) / BY_WATER.fade))


# ---- Who comes by water


def comers(world: World, way: WayIn, ashore: float = 9.0) -> Comers:
    with act(world) as tx:
        return tx.add(
            Comers,
            name="by sea",
            place="Lisk",
            way=way,
            begins=(210, 241),
            draw=(210, 241),
            weight=2.0,
            ashore=ashore,
        )
    raise AssertionError("the act gave up")


def test_those_who_come_by_water_come_ashore_at_the_landing_in_use() -> None:
    world = on_the_coast()
    sailors, walkers = comers(world, BY_SEA), comers(world, BY_LAND)
    assert begins_at(world.ask, sailors) == pytest.approx((210, 241))
    a_quay(world, LineString([(170, 246), (190, 246)]))
    landing = world.ask.view(landing_in_use)
    assert landing is not None
    expected = (landing.place[0] + 9 * landing.inland[0], landing.place[1] + 9 * landing.inland[1])
    assert begins_at(world.ask, sailors) == pytest.approx(expected)
    assert drawn_to(world.ask, walkers) == pytest.approx(expected)
    assert begins_at(world.ask, walkers) == (210, 241)


def test_how_many_come_by_water_follows_the_access() -> None:
    world = on_the_coast()
    sailors = comers(world, BY_SEA)
    assert coming(world.ask, sailors) == pytest.approx(2.0 * access(world.ask, BY_SEA))


def test_places_overseas_have_names_of_their_own_and_the_weights_of_the_context() -> None:
    land = Land(coast(), (210.0, 241.0), (BY_SEA, WayIn((10, 10), "water")), "the sea")
    world = World(coast(), Clock(first=1000, last=1100, step=10), seed=1)
    context = Context(name="a sea", overseas=(3.0, 3.0))
    found = who_comes(world, land, context, ("Ash", "Birch"), overseas=("Lisk", "Osmark"))
    assert sorted(one.place for one in found) == ["Lisk", "Osmark"]
    assert [one.weight for one in found] == [3.0, 3.0]
    without = who_comes(world, land, context, ("Ash", "Birch"))
    assert sorted(one.place for one in without) == ["Ash", "Birch"]
    with pytest.raises(ValueError, match="2 ways in by water, and there are 1 names for places overseas"):
        who_comes(world, land, context, ("Ash", "Birch"), overseas=("Lisk",))


# ---- The quay

QUAY = BuildQuay(because="Ships can lie alongside", length=(60.0, 60.0), out=(8.0, 8.0), shortest=20.0)


def merchants(quay: BuildQuay = QUAY) -> Body:
    return Body(
        name="merchants", title="the merchants", aims=(Aim(name="quay", project=quay, when=no_quay_serves()),)
    )


def test_a_quay_stands_out_from_the_shore_with_a_street_behind_it() -> None:
    site = QuaySite(HERE, 60, 8, 0, again=False)
    laid = QUAY.lay_out(coast(), site)
    assert not isinstance(laid, str)
    edge, street, made = laid
    middle = edge.interpolate(0.5, normalized=True)
    # Out on the water. On a coast as round as this one, smoothing the shore takes some metres off.
    assert coast().water_outline.contains(middle)
    assert 2 < middle.distance(Point(HERE.place)) <= 8
    assert street.distance(edge) == pytest.approx(6.2, abs=0.5)
    assert made.intersects(coast().water_outline)
    assert street.interpolate(0.5, normalized=True).y < middle.y  # inland, to the north


def test_the_merchants_build_a_quay_and_ships_come_to_it() -> None:
    world = on_the_coast()
    make_street(world, (210, 150), (210, 215))
    sort = merchants()
    founded(world, sort)
    [chosen] = respond(world, ActorSorts("a test", [sort]))
    [quay] = world.ask.standing(Quay)
    assert chosen.reason.key == "merchants.quay"
    assert world_landing(world) == pytest.approx(quay.geom.interpolate(0.5, normalized=True).coords[0])
    # The water behind it was filled in, and the sea drawn anew.
    ground = world.ask.ground(Ground)
    assert not ground.water_outline.contains(Point(210, 252))
    assert len(world.ask.ever(Sea)) == 2
    streets = [road for road in world.ask.standing(Road) if road.title == QUAY.way]
    assert streets and any(road.geom.distance(Point(210, 215)) < 1 for road in streets)  # joined to the town
    [told] = [act.told for act in world.history.acts if act.told]
    assert told.title.key == "merchants.quay.told"
    # It serves, so they want no other.
    assert respond(world, ActorSorts("a test", [sort])) == []


def test_once_their_quay_is_left_dry_they_build_another_near_it() -> None:
    world = on_the_coast()
    a_quay(world, LineString([(190, 200), (230, 200)]))
    sort = merchants()
    founded(world, sort)
    [chosen] = respond(world, ActorSorts("a test", [sort]))
    assert len(world.ask.standing(Quay)) == 2
    [told] = [act.told for act in world.history.acts if act.told]
    assert told.title.key == "merchants.quay.told_again"
    assert chosen.option.again


# ---- A works, a stretch at a time


SLOW = replace(QUAY, each=4.0, draws=Draws(households=30.0, per_year=1.0))
"""60 m in two stretches of 40, each in 4 years: 8 years, longer than a turn of 5."""


def go_on(world: World, sort: Body) -> None:
    """A turn later: what they have begun goes on, and then they act. As in a turn (`townkit.model.turn`)."""
    world.advance()
    sorts = ActorSorts("a test", [sort])
    eyes = eyes_of(world, sorts)
    for want in gather(eyes):
        if isinstance(want.aim.project, LongProject) and (now := want.as_it_is(eyes)):
            go_on_with_works(world, eyes, now)
    respond(world, sorts)


def test_a_quay_goes_up_a_stretch_at_a_time_and_serves_only_when_its_front_is_whole() -> None:
    world = World(coast(), Clock(first=1000, last=1100, step=5), seed=1)
    the_sea_as_found(world, Land(coast(), (210.0, 241.0), (BY_SEA,), "the sea"))
    make_street(world, (210, 150), (210, 215))
    sort = merchants(SLOW)
    founded(world, sort)
    site = QuaySite(HERE, 60, 8, 0, again=False)
    assert SLOW.stretches(site) == 2 and SLOW.years(site) == 8
    respond(world, ActorSorts("a test", [sort]))
    [works] = world.ask.standing(Works)
    # Begun: nothing of it serves, the water is not filled in, and nothing is drawn.
    assert not world.ask.standing(Quay) and works.plan
    assert world_landing(world) == HERE.place
    assert world.ask.ground(Ground).water_outline.contains(Point(210, 252))
    # The first stretch is up, and still nothing serves.
    go_on(world, sort)
    [works] = world.ask.standing(Works)
    assert len(works.plan) == 1 and not world.ask.standing(Quay)
    assert world.ask.ground(Ground).water_outline.contains(Point(210, 252))
    go_on(world, sort)
    [quay] = world.ask.standing(Quay)
    assert not world.ask.standing(Works)
    assert world_landing(world) == pytest.approx(quay.geom.interpolate(0.5, normalized=True).coords[0])
    world.advance()
    assert world.ask.view(drawn) == pytest.approx(5.0)


def test_only_the_first_quay_draws_households() -> None:
    world = on_the_coast()
    a_quay(world, LineString([(190, 200), (230, 200)]))
    sort = merchants(replace(QUAY, draws=Draws(households=30.0, per_year=1.0)))
    founded(world, sort)
    respond(world, ActorSorts("a test", [sort]))
    assert all(quay.draws is None for quay in world.ask.standing(Quay))


# ---- What 5.10 added: a quay nobody builds along, a waterfront that moves out, and stepping ashore


def test_along_a_quay_where_nobody_may_build_there_are_no_lots() -> None:
    world = on_the_coast()
    make_street(world, (210, 150), (210, 215))
    sort = merchants(replace(QUAY, plots=False))
    founded(world, sort)
    respond(world, ActorSorts("a test", [sort]))
    [quay] = world.ask.standing(Quay)
    along = [road for road in world.ask.standing(Road) if road.title == QUAY.way]
    street = min(along, key=lambda road: road.geom.distance(quay.geom))
    assert not street.frontage
    # Its link to the town is a street like any other.
    assert all(road.frontage for road in along if road is not street)
    lots = world.ask.view(STRIPS.every_lot)
    on_quay = {road.id for road in along if not road.frontage}
    assert on_quay and not any(lot.street in on_quay for lot in lots)


def test_a_waterfront_that_moves_out_buries_the_quay_and_draws() -> None:
    world = on_the_coast()
    make_street(world, (210, 150), (210, 215))
    sort = merchants()
    founded(world, sort)
    respond(world, ActorSorts("a test", [sort]))
    [first] = world.ask.standing(Quay)
    front = replace(
        QUAY, in_front=True, out=(30.0, 30.0), draws=Draws(households=30.0, per_year=1.0), title="New quay"
    )
    later = Body(
        name="later", title="the merchants", aims=(Aim(name="reclaim", project=front, when=stands(Quay)),)
    )
    world.advance()
    founded(world, later)
    [chosen] = respond(world, ActorSorts("a test", [later]))
    [quay] = world.ask.standing(Quay)
    assert quay.title == "New quay" and quay.draws is not None
    assert first.id not in {one.id for one in world.ask.standing(Quay)}
    assert quay.geom.distance(first.geom) > 15  # further out
    assert chosen.option.again


def test_where_a_street_runs_by_the_landing_those_who_come_by_water_step_onto_it() -> None:
    world = on_the_coast()
    sailors = comers(world, BY_SEA)
    a_quay(world, LineString([(170, 246), (190, 246)]))
    landing = world.ask.view(landing_in_use)
    assert landing is not None
    east, south = landing.place
    make_street(world, (east - 20, south - 4), (east + 10, south - 4))
    # At the nearer end, where a road can be found to start from.
    assert begins_at(world.ask, sailors) == pytest.approx((east + 10, south - 4), abs=0.5)
