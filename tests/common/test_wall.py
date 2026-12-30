"""The town wall: raised a stretch at a time with its gates, a gate for a street that meets it, and the wall
coming down with a ring street on its line (task 5.2)."""

import numpy as np
import pytest
import shapely
from shapely import LineString, Point

from tests.common.river_people import household
from tests.model.small_world import crossroads, make_street, settle
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from townkit.common.arrivals import Draws, drawn
from townkit.common.barriers import side_by_side, walled
from townkit.common.households import Households, households
from townkit.common.kinds import Gate, Postern, Road, Wall
from townkit.common.road_net import lay
from townkit.common.walking import ON_FOOT
from townkit.common.wall import (
    Enclose,
    NoLineError,
    OpenGate,
    TakeDown,
    enclosed,
    ring_streets,
    ungated,
    ungated_streets,
)
from townkit.ground.ground import Ground
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Aim, Body
from townkit.model.causes import at_least, below, none_stands, stands
from townkit.model.pursue import go_on_with_works
from townkit.model.wants import gather
from townkit.model.works import LongProject, Works, finished

PEOPLE = Households(name="household", title="household", home=household(None))
BY_HAND = Source(Mover.ACTOR, "the ruler")
REASON = Reason("test.wall")

# The old numbers draw a wall of 350 m or more, round a town. This valley is 420 by 300 m.
WALL = Enclose(
    because="Raids",
    title="Town wall",
    material="stone",
    takes_in=1.0,
    stretch=60.0,
    each=3.0,
    fewest=4,
    middle=30.0,
    rounded=(40.0, 30.0),
    corner=20.0,
    water=5.0,
    water_line=10.0,
    shortest=100.0,
    piece=10.0,
    keep=5.0,
    clear=3.0,
    gate="{place} Gate",
)
OPEN = OpenGate(because="A new lane needed a way through the wall")
DOWN = TakeDown(because="Cannon", draws=Draws(households=20, per_year=1))

WANTS_A_WALL = Aim(name="wall", project=WALL, when=at_least(households, 1) & none_stands(Wall), patience=1)
WANTS_A_GATE = Aim(name="gate", project=OPEN, when=ungated_streets(OPEN), patience=0.5)
WANTS_IT_DOWN = Aim(name="unwall", project=DOWN, when=below("wall.worth", 0.5) & stands(Wall), patience=1)


def ruler(*aims: Aim) -> Body:
    return Body(name="ruler", title="the ruler", aims=aims)


def town() -> World:
    """Houses round the heart, where the busy street and the lane meet."""
    world = crossroads()
    settle(world, (130, 130), (170, 130), (130, 175), (170, 175), (115, 150), (185, 165))
    arrive(world, founded(world, PEOPLE), 6)
    return world


def go_on(world: World, sorts: ActorSorts, conditions: dict[str, float] | None = None) -> None:
    """A turn later: what they have begun goes on, and then they act."""
    world.advance()
    eyes = eyes_of(world, sorts, conditions)
    for want in gather(eyes):
        if isinstance(want.aim.project, LongProject) and (now := want.as_it_is(eyes)):
            go_on_with_works(world, eyes, now)
    respond(world, sorts, conditions)


def walled_town() -> tuple[World, ActorSorts]:
    world = town()
    body = ruler(WANTS_A_WALL, WANTS_A_GATE, WANTS_IT_DOWN)
    sorts = ActorSorts("a test", [PEOPLE, body])
    founded(world, body)
    respond(world, sorts, {"wall.worth": 1.0})
    for _ in range(3):
        go_on(world, sorts, {"wall.worth": 1.0})
    return world, sorts


# ---- Where it stands in the way


def test_the_cells_of_a_wall_meet_side_by_side() -> None:
    rows, columns = side_by_side((np.array([0, 1, 2]), np.array([0, 1, 1])))
    marks = np.zeros((3, 3), bool)
    marks[rows, columns] = True
    # The step from (0, 0) to (1, 1) is aslant: (0, 1) closes it.
    assert marks[0, 1] and marks[1, 1] and marks[2, 1]


def test_a_wall_is_dear_to_walk_through_but_at_its_gates() -> None:
    world = town()
    with world.act(by=BY_HAND, why=REASON) as tx:
        tx.add(Wall, geom=LineString([(100, 100), (100, 200)]), title="Town wall", material="stone")
    ground = world.ask.ground(Ground)
    at_the_street = ground.cell_at((100, 150))
    assert world.ask.view(walled)[at_the_street]
    assert world.ask.view(ON_FOOT.cost, now=True)[at_the_street] == ON_FOOT.wall
    with world.act(by=BY_HAND, why=REASON) as tx:
        tx.add(Gate, geom=Point(100, 150), title="West Gate")
    assert not world.ask.view(walled)[at_the_street]
    assert world.ask.view(ON_FOOT.cost, now=True)[at_the_street] == 1
    assert world.ask.view(walled)[ground.cell_at((100, 110))]


# ---- Raised a stretch at a time


def test_a_wall_goes_up_a_stretch_at_a_time_and_counts_only_when_it_is_closed() -> None:
    world = town()
    body = ruler(WANTS_A_WALL)
    sorts = ActorSorts("a test", [PEOPLE, body])
    founded(world, body)
    respond(world, sorts)
    [works] = world.ask.standing(Works)
    stretches = len(works.plan)
    assert stretches >= 4 and not world.ask.standing(Wall)
    # In a turn of ten years three stretches of three years go up, and the wall is not closed yet.
    go_on(world, sorts)
    assert 0 < len(world.ask.standing(Wall)) < stretches
    assert not finished(world.ask, Wall) and world.ask.view(enclosed) is None
    for _ in range(3):
        go_on(world, sorts)
    walls = finished(world.ask, Wall)
    assert len(walls) == stretches and not world.ask.standing(Works)
    inside = world.ask.view(enclosed)
    assert inside is not None and inside.contains(Point(150, 150))
    assert all(wall.material == "stone" and wall.keep == WALL.keep for wall in walls)


def test_every_street_that_crosses_it_has_a_way_through() -> None:
    world, _ = walled_town()
    assert finished(world.ask, Wall)
    assert not ungated(world.ask, WALL.shared)
    # The first two are gates, and the lane gets a postern.
    gates = world.ask.standing(Gate)
    assert sum(type(gate) is Gate for gate in gates) == 2
    assert sum(type(gate) is Postern for gate in gates) >= 1


# ---- A street that meets a wall wants a gate


def test_a_street_laid_through_the_wall_gets_a_postern() -> None:
    world, sorts = walled_town()
    before = len(world.ask.standing(Postern))
    make_street(world, (150, 145), (150, 40))
    assert ungated(world.ask, OPEN.shared)
    respond(world, sorts, {"wall.worth": 1.0})
    assert not ungated(world.ask, OPEN.shared)
    assert len(world.ask.standing(Postern)) == before + 1


def test_whoever_lays_a_street_through_the_wall_opens_a_postern_in_the_same_act() -> None:
    world, _ = walled_town()
    before = len(world.ask.standing(Postern))
    with world.act(by=BY_HAND, why=REASON) as tx:
        lay(tx, LineString([(150, 145), (150, 40)]), 50)
    assert not ungated(world.ask, OPEN.shared)
    [new] = world.ask.standing(Postern)[before:]
    assert new.title == WALL.postern


# ---- The wall comes down


def test_the_wall_comes_down_and_a_ring_street_is_laid_on_its_line() -> None:
    world, sorts = walled_town()
    line = shapely.line_merge(shapely.union_all([wall.geom for wall in world.ask.standing(Wall)]))
    # While the wall is worth something, nobody takes it down.
    respond(world, sorts, {"wall.worth": 1.0})
    assert finished(world.ask, Wall)
    world.advance()
    respond(world, sorts, {"wall.worth": 0.0})
    assert not world.ask.standing(Wall) and not world.ask.standing(Gate)
    ring = [world.ask.find(Road, one) for one in world.ask.view(ring_streets)]
    assert ring and all(road.ring for road in ring)
    assert min(road.geom.distance(line) for road in ring) < 2
    assert any(road.draws is not None for road in ring)
    world.advance()
    assert world.ask.view(drawn) > 0


# ---- A wall along the shore, with a sea gate (task 5.10, the old `sea_gate`)


def test_a_wall_with_a_sea_gate_runs_along_the_shore_and_closes() -> None:
    from shapely import Polygon

    from tests.ground.hand_made_sites import SMALL, island

    ground = island().make(seed=1, size=SMALL).ground
    by_the_sea = Enclose(
        because="A new dynasty secures its towns", title="Town wall", material="earth", sea_gate="Sea Gate"
    )
    houses = Point(210, 150).buffer(95)
    # A yard by the water is left outside, with room round it; one further in is taken in.
    yard = Polygon([(205, 240), (215, 240), (215, 247), (205, 247)])
    keep = by_the_sea.by_the_water(ground, [yard])
    assert not keep[0] and len(keep[1]) == 1
    area, line = by_the_sea.wall_round(ground, houses, keep)
    assert line.is_closed and line.is_simple
    water = ground.water_outline
    assert line.distance(water) >= by_the_sea.along_shore.shore - 0.5
    assert line.distance(yard) >= by_the_sea.along_shore.leave - 0.5
    assert area.contains(Point(210, 150))
    # Without a sea gate it ends short of the water: here, round an island, it cannot.
    with pytest.raises(NoLineError):
        WALL.wall_round(ground, houses)


def test_the_way_through_nearest_the_landing_becomes_the_sea_gate() -> None:
    from tests.common.test_quay import HERE, on_the_coast
    from tests.model.small_world import act

    world = on_the_coast()
    line = LineString([(150, 238), (270, 238)])
    with act(world) as tx:
        tx.add(Postern, geom=Point(205, 238), title="Postern")
        tx.add(Gate, geom=Point(160, 238), title="West Gate")
    by_the_sea = Enclose(because="Raids", title="Town wall", material="earth", sea_gate="Sea Gate")
    with act(world) as tx:
        by_the_sea.name_sea_gate(tx, line, "ruler.wall")
    gates = {gate.title: type(gate) for gate in world.ask.standing(Gate)}
    assert gates == {"Sea Gate": Gate, "West Gate": Gate}
    assert HERE.place[1] - 238 < by_the_sea.along_shore.landing
