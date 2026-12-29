"""The conqueror, who wants no walls that others could hold, and the walls built again after (task 5.9b): the
old event `conquest` and its verb `unenclose`, and the Maghreb's `rewall`."""

from shapely import LineString

from tests.common.test_wall import BY_HAND, PEOPLE, REASON, WALL, go_on, ruler, town
from tests.model.stand_ins import eyes_of, founded, respond
from townkit.common.households import households
from townkit.common.kinds import Gate, Road, Wall
from townkit.common.wall import TearDown, ring_streets
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts, Aim, Body
from townkit.model.causes import above, at_least, gone_for, never_gone, none_stands, stood_for, whole_since
from townkit.model.works import finished

TEAR = TearDown(
    because="The town held out against a siege", short="Walls down", closing="Where did they stand?"
)

FIRST_WALL = Aim(
    name="wall",
    project=WALL,
    when=at_least(households, 1) & none_stands(Wall) & never_gone(Wall),
    patience=1,
)
REWALL = Aim(name="rewall", project=WALL, when=gone_for(Wall, 10), patience=1)
OPEN_TOWN = Aim(
    name="open_town",
    project=TEAR,
    when=above("army", 0.5) & stood_for(Wall, 10) & never_gone(Wall),
    patience=1,
)
CONQUEROR = Body(name="conqueror", title="a conqueror", aims=(OPEN_TOWN,))


def walled(*aims: Aim) -> tuple[World, ActorSorts]:
    """A town whose wall the ruler has just closed, with a conqueror in the land and no army about."""
    world = town()
    body = ruler(*aims)
    sorts = ActorSorts("a test", [PEOPLE, body, CONQUEROR])
    founded(world, body)
    founded(world, CONQUEROR)
    respond(world, sorts, {"army": 0.0})
    for _ in range(3):
        go_on(world, sorts, {"army": 0.0})
    assert finished(world.ask, Wall)
    return world, sorts


def conqueror_in(world: World) -> Actor:
    [actor] = [one for one in world.ask.standing(Actor) if one.sort is CONQUEROR]
    return actor


def years(world: World, sorts: ActorSorts, count: int, army: float = 0.0) -> None:
    """Turns of ten years go by."""
    for _ in range(count // 10):
        go_on(world, sorts, {"army": army})


def test_the_conqueror_waits_until_the_wall_has_stood_and_an_army_is_about() -> None:
    world, sorts = walled(FIRST_WALL)
    actor = conqueror_in(world)
    # It counts from when the wall was closed, not from its first stretch.
    closed = whole_since(world.ask, finished(world.ask, Wall))
    assert closed is not None and closed > min(wall.start for wall in world.ask.standing(Wall))
    since = world.ask.year - closed
    assert not stood_for(Wall, since + 1).look(eyes_of(world, sorts, {"army": 1.0}), actor).size
    years(world, sorts, 10)
    assert stood_for(Wall, 10).look(eyes_of(world, sorts, {"army": 1.0}), actor).size == 1
    # It has stood long enough, but no army is about: it stands.
    assert finished(world.ask, Wall)
    years(world, sorts, 10, army=1.0)
    assert not world.ask.standing(Wall) and not world.ask.standing(Gate)


def test_torn_down_the_walls_leave_no_street_on_their_line_and_are_told() -> None:
    world, sorts = walled(FIRST_WALL)
    roads = len(world.ask.standing(Road))
    years(world, sorts, 10)
    years(world, sorts, 10, army=1.0)
    assert not world.ask.standing(Wall)
    assert len(world.ask.standing(Road)) == roads and not world.ask.view(ring_streets)
    gone = [wall for wall in world.ask.ever(Wall) if wall.end is not None]
    assert gone and all(wall.why and wall.why.key == "conqueror.open_town.gone" for wall in gone)
    [act] = [
        one for one in world.history.log if one.told and one.told.title.key == "conqueror.open_town.told"
    ]
    assert act.by.name == "a conqueror" and act.told and act.told.short and act.told.closing
    assert 0 <= int(act.told.title.facts["outside"]) <= 100


def test_no_first_wall_again_once_one_is_lost_and_the_conqueror_does_not_come_back() -> None:
    world, sorts = walled(FIRST_WALL, REWALL)
    years(world, sorts, 10)
    years(world, sorts, 10, army=1.0)
    torn = world.ask.year
    assert not world.ask.standing(Wall)
    # The first wall is not wanted again at once, and the second waits for ten years without walls.
    respond(world, sorts, {"army": 1.0})
    assert not world.ask.standing(Wall)
    years(world, sorts, 50, army=1.0)
    walls = finished(world.ask, Wall)
    assert walls and all(wall.start > torn for wall in walls)
    # The new walls have stood long, with the army still about: they are his own, and stand.
    assert all(wall.end is None for wall in walls)


def test_none_stands_again_while_a_wall_is_half_built_and_the_want_holds() -> None:
    world, sorts = walled(FIRST_WALL, REWALL)
    actor = conqueror_in(world)
    with world.act(by=BY_HAND, why=REASON) as tx:
        for wall in world.ask.standing(Wall):
            tx.end(wall, REASON)
    eyes = eyes_of(world, sorts)
    assert gone_for(Wall, 0).look(eyes, actor).size == 1
    assert not gone_for(Wall, 10).look(eyes, actor).size
    assert not never_gone(Wall).look(eyes, actor).size
    # The ruler begins a wall again after ten years: while it is not closed, the want holds.
    years(world, sorts, 20)
    assert world.ask.standing(Wall) and not finished(world.ask, Wall)
    assert gone_for(Wall, 10).look(eyes_of(world, sorts), actor).size == 1


def test_a_wall_put_up_by_hand_counts_from_its_start() -> None:
    world = town()
    sorts = ActorSorts("a test", [PEOPLE, CONQUEROR])
    actor = founded(world, CONQUEROR)
    with world.act(by=BY_HAND, why=REASON) as tx:
        tx.add(Wall, geom=LineString([(100, 100), (100, 200)]), title="Town wall", material="stone")
    assert not stood_for(Wall, 10).look(eyes_of(world, sorts), actor).size
    world.advance()
    assert stood_for(Wall, 10).look(eyes_of(world, sorts), actor).size == 1
    assert never_gone(Wall).look(eyes_of(world, sorts), actor).size == 1
