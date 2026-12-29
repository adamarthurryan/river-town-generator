"""Travellers wear tracks and stop where these meet. On a small valley with one ford at (229, 35)."""

import itertools

import pytest
from shapely import LineString, Point, box

from tests.common.first_roads import (
    EAST,
    NORTH,
    SOUTH,
    STEADY,
    WEST,
    begun,
    on_a_route,
    run_on,
    small_land,
)
from tests.model.small_world import act, add_plot
from tests.model.toy_times import PEOPLE
from townkit.common.beginning import NoTownError, begin
from townkit.common.comers import edge_beside, travellers_on
from townkit.common.kinds import Hall, Heart, Plot, Road
from townkit.common.road_net import RoadNet, cut_at, smooth_line
from townkit.common.walking import Walking
from townkit.common.wear_road import Wayfarers, without_way
from townkit.ground.features import Crossing
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.ground.site import WayIn
from townkit.kernel.world import World
from townkit.model.actors import Actor
from townkit.model.times import Route
from townkit.model.turn import Run


def the_travellers(world: World) -> Actor:
    [found] = [one for one in world.ask.standing(Actor) if isinstance(one.sort, Wayfarers)]
    return found


def leads(world: World, one: WayIn, other: WayIn) -> bool:
    ground = world.ask.ground(Ground)
    ends = [edge_beside(ground, way.place) for way in (one, other)]
    return RoadNet(world.ask.standing(Road)).way(*ends) is not None


def turns(run: Run, count: int) -> None:
    for _ in range(count):
        run.world.advance()
        run.turn()


# ---- The first tracks


def test_a_way_leads_from_each_place_outside_to_each_other() -> None:
    world = begun().world
    assert all(leads(world, *pair) for pair in itertools.combinations((NORTH, WEST, EAST, SOUTH), 2))
    assert not without_way(world.ask, the_travellers(world))


def test_tracks_cross_water_at_the_crossing_only() -> None:
    world = begun().world
    ground = world.ask.ground(Ground)
    [ford] = ground.features_of(Crossing)
    wet = [road.geom.intersection(ground.water_outline) for road in world.ask.standing(Road)]
    assert any(line.length > 0 for line in wet)
    assert all(ford.area.buffer(1).covers(line) for line in wet if not line.is_empty)


def test_tracks_come_together() -> None:
    """From the north to the three others there is one way over the ford, and not three."""
    roads = begun().world.ask.standing(Road)
    straight = sum(
        Point(one.place).distance(Point(other.place))
        for one, other in itertools.combinations((NORTH, WEST, EAST, SOUTH), 2)
    )
    assert sum(road.geom.length for road in roads) < 0.6 * straight
    for one, other in itertools.combinations(roads, 2):
        assert one.geom.intersection(other.geom.buffer(5)).length < 20


def test_the_reason_names_the_two_places() -> None:
    run = begun()
    road = run.world.ask.standing(Road)[0]
    assert road.by.name == "travellers" and road.cause.key == "travellers.way"
    assert {"one", "other"} <= set(road.cause.facts)


def test_no_long_road_and_every_piece_joins_the_next() -> None:
    roads = begun().world.ask.standing(Road)
    assert all(road.geom.length < 170 for road in roads)
    ends = [end for road in roads for end in (road.geom.coords[0], road.geom.coords[-1])]
    alone = {end for end in ends if sum(Point(end).distance(road.geom) < 0.1 for road in roads) == 1}
    assert alone == {(165, 0), (0, 155), (420, 145), (205, 300)}, "only at the edge of the map"


def test_more_go_where_ways_come_together() -> None:
    world = begun().world
    found = {road.id: travellers_on(world.ask, road) for road in world.ask.standing(Road)}
    at_the_ford = max(world.ask.standing(Road), key=lambda road: -road.geom.distance(Point(229, 35)))
    assert found[at_the_ford.id] == max(found.values())
    assert at_the_ford.through == pytest.approx(found[at_the_ford.id])


def test_the_traffic_of_a_street_follows_the_times() -> None:
    route = Route(name="the coast road", side="west", weight=3.0, condition="trade")
    run = begun(on_a_route(route, trade=STEADY))
    traffic = Walking().traffic
    before = sum(run.world.ask.view(traffic, now=True).flow.values())
    run.world.set_conditions({"trade": 2.0})
    after = sum(run.world.ask.view(traffic, now=True).flow.values())
    assert after > before > 0


# ---- The heart


def test_the_heart_is_on_a_road_near_the_ford_and_dry() -> None:
    world = begun().world
    [heart] = world.ask.standing(Heart)
    ground = world.ask.ground(Ground)
    assert min(road.geom.distance(heart.geom) for road in world.ask.standing(Road)) < 0.1
    assert ground.distance_to_water[ground.cell_at((heart.geom.x, heart.geom.y))] >= 33
    assert heart.geom.distance(Point(229, 35)) < 100
    assert heart.by.name == "travellers" and heart.cause.key.startswith("travellers.halt.")


def test_a_land_where_nobody_can_stop_is_refused() -> None:
    along_the_bank = small_land(WayIn((5, 60), "land"), WayIn((415, 60), "land"))
    with pytest.raises(NoTownError, match="no road passes a dry place"):
        begun(land=along_the_bank)


# ---- How a run begins


def test_road_and_heart_are_there_before_the_first_household() -> None:
    land = small_land()
    run = run_on(land, on_a_route(), also=[PEOPLE])
    begin(run, land)
    made = [act.why.key for act in run.world.history.acts]
    ways = made.count("travellers.way")
    assert made[:-1] == ["comers.came", *["travellers.way"] * ways] and ways == 6
    assert made[-1].startswith("travellers.halt")


def test_nothing_is_done_before_the_town_twice() -> None:
    run = begun()
    before = len(run.world.history.acts)
    run.before_the_town(the_travellers(run.world))
    turns(run, 5)
    assert len(run.world.history.acts) == before


# ---- Later


def test_who_comes_later_wears_a_way_when_enough_come() -> None:
    """The road from the west has no trade until 1050. Until then nobody has worn a track there."""
    run = begun(on_a_route(Route(name="the coast road", side="west", weight=1.0, condition="trade")))
    world = run.world
    assert not leads(world, WEST, EAST) and leads(world, NORTH, EAST)
    turns(run, 4)
    assert not leads(world, WEST, EAST)
    turns(run, 5)
    assert leads(world, WEST, EAST)
    west = min(world.ask.standing(Road), key=lambda road: road.geom.distance(Point(WEST.place)))
    assert west.start >= 1050


def test_a_road_that_is_cut_is_worn_anew_round_what_stands_there() -> None:
    run = begun()
    world = run.world
    cut = min(world.ask.standing(Road), key=lambda road: road.geom.distance(Point(WEST.place)))
    middle = cut.geom.interpolate(0.5, normalized=True)
    with act(world) as tx:
        tx.end(cut)
        tx.add(Hall, geom=middle.buffer(12), title="A hall")
    assert not leads(world, WEST, EAST)
    turns(run, 3)
    assert leads(world, WEST, EAST)
    assert all(not road.geom.intersects(middle.buffer(12)) for road in world.ask.standing(Road))


def test_a_new_track_goes_round_a_plot_and_leaves_a_street_of_others_whole() -> None:
    """A plot has the street it faces as its address, so a road that joins that street does not cut it."""
    land = small_land()
    run = run_on(land)
    begin(run, land)
    world = run.world
    street = min(world.ask.standing(Road), key=lambda road: road.geom.distance(Point(NORTH.place)))
    with act(world) as tx:
        add_plot(tx, (260, 110), road=street.id)
        for road in world.ask.standing(Road):
            if Point(EAST.place).distance(road.geom) < 200 and road is not street:
                tx.end(road)
    turns(run, 4)
    assert leads(world, EAST, NORTH)
    [plot] = world.ask.standing(Plot)
    assert all(not road.geom.intersects(plot.geom) for road in world.ask.standing(Road))
    assert street in world.ask.standing(Road)


def test_nobody_wades_where_there_is_no_ford() -> None:
    """Without a way over land the travellers go on wanting one, and the town goes on without it."""
    run = begun()
    world = run.world
    with act(world) as tx:
        for road in world.ask.near(Road, Point(229, 35), 45):
            tx.end(road)
        tx.add(Hall, geom=box(200, 52, 250, 70), title="A hall")
    turns(run, 4)
    assert not leads(world, NORTH, EAST)
    assert without_way(world.ask, the_travellers(world))


# ---- Lines and nets


def test_the_ends_of_a_smoothed_line_stay() -> None:
    zigzag: list[Place] = [(0, 0), (50, 0), (50, 50), (100, 50), (100, 100)]
    line = smooth_line(zigzag, 25)
    assert (line.coords[0], line.coords[-1]) == ((0, 0), (100, 100))
    assert line.length < LineString(zigzag).length


def test_the_pieces_of_a_line_join() -> None:
    line = LineString([(0, 0), (30, 0), (30, 40), (90, 40)])
    pieces = cut_at(line, [20, 70, 100])
    assert sum(piece.length for piece in pieces) == pytest.approx(line.length)
    assert all(one.coords[-1] == other.coords[0] for one, other in itertools.pairwise(pieces))
