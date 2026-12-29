"""Streets that nobody uses, and plots long empty, go back to field, by somebody, for a reason."""

from shapely import box

from tests.common.river_people import TIMBER
from tests.model.small_world import act, add_plot, crossroads, make_street
from tests.model.stand_ins import founded, respond
from townkit.common.back_to_field import BackToField, nobody_uses
from townkit.common.kinds import Building, Plot, Road, Vacancy
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Aim, Body

BACK = BackToField(because="Nobody built here", left="Left empty", streets=20, plots=30)
COMMUNE = Body(
    name="commune",
    title="households together",
    aims=(Aim(name="fields", project=BACK, when=nobody_uses(BACK), patience=8),),
)
SORTS = ActorSorts("a test", [COMMUNE])


def later(world: World, years: int) -> None:
    founded(world, COMMUNE)
    for _ in range(years // 10):
        world.advance()


def lane(world: World) -> Road:
    [one] = [road for road in world.ask.standing(Road) if not road.through]
    return one


def test_a_lane_nobody_built_on_goes_back_to_field_and_a_road_travellers_take_stays() -> None:
    world = crossroads()
    later(world, 20)
    unused = lane(world)
    respond(world, SORTS)
    assert unused.end == world.year and unused.why and unused.why.key == "commune.fields"
    assert [road.through for road in world.ask.standing(Road)] == [20]


def test_a_lane_that_is_young_or_that_somebody_lives_on_stays() -> None:
    world = crossroads()
    later(world, 10)
    respond(world, SORTS)
    assert lane(world).end is None
    world = crossroads()
    with act(world) as tx:
        add_plot(tx, (160, 200), road=lane(world).id)
    later(world, 20)
    respond(world, SORTS)
    assert lane(world).end is None


def test_a_lane_that_households_walk_along_stays() -> None:
    world = crossroads()
    first = lane(world)
    beyond = make_street(world, (150, 290), (250, 290))
    with act(world) as tx:
        add_plot(tx, (200, 296), road=beyond.id)
    later(world, 20)
    respond(world, SORTS)
    assert first.end is None and beyond.end is None


def empty_and_lived_on(world: World) -> tuple[Plot, Building, Plot]:
    """A plot empty since now, with a house, and one beside it that is lived on."""
    [busy] = [road for road in world.ask.standing(Road) if road.through]
    with act(world) as tx:
        empty = add_plot(tx, (100, 160), road=busy.id, empty=[Vacancy(world.year, None)])
        outline = box(97, 156, 103, 162)
        house = tx.add(Building, geom=outline, plot=empty.id, material=TIMBER.name, use="house", floors=1)
        return empty, house, add_plot(tx, (120, 160), road=busy.id)
    raise AssertionError("the act gave up")


def test_a_plot_long_empty_goes_back_to_open_ground_with_its_house() -> None:
    world = crossroads()
    empty, house, lived = empty_and_lived_on(world)
    later(world, 30)
    respond(world, SORTS)
    assert empty.end == world.year and empty.why and empty.why.key == "commune.fields.plot"
    assert house.end == world.year
    assert world.ask.standing(Plot) == [lived]
