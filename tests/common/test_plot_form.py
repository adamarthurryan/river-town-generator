"""Where plots could be along streets, and which of those places are free."""

import pytest
import shapely
from shapely import LineString, box

from tests.common.river_people import STRIPS
from tests.model.small_world import act, crossroads, found_centre, make_street, new_world
from townkit.common.kinds import Plot, Road
from townkit.common.plot_form import Lot
from townkit.common.strips import Strips
from townkit.ground.ground import Ground
from townkit.kernel.world import World
from townkit.model.works import SLIVER, Works


def free(world: World) -> list[Lot]:
    return list(world.ask.view(STRIPS.free_lots))


def take(world: World, lot: Lot) -> Plot:
    with act(world) as tx:
        return tx.add(Plot, geom=lot.ground, frame=lot.frame, road=lot.street)
    raise AssertionError("the act gave up")


def test_strips_hang_from_both_sides_of_a_street_and_do_not_overlap() -> None:
    world = new_world()
    street = make_street(world, (10, 150), (410, 150))
    lots = list(world.ask.view(STRIPS.every_lot))
    assert {lot.ground.centroid.y > 150 for lot in lots} == {True, False}
    for lot in lots:
        assert lot.street == street.id
        assert 7 <= lot.frame.width <= 12.5
        assert 28 - 1.5 <= lot.frame.depth <= 44 + 1.5
        assert lot.ground.distance(street.geom) == pytest.approx(STRIPS.setback)
    whole = shapely.union_all([lot.ground for lot in lots])
    assert whole.area == pytest.approx(sum(lot.ground.area for lot in lots), rel=1e-6)


def test_on_a_bend_every_lot_has_a_sound_shape() -> None:
    world = new_world()
    make_street(world, (60, 60), (100, 60), (100, 100), (70, 100), (70, 75))
    assert all(lot.frame.part().is_valid for lot in world.ask.view(STRIPS.every_lot))


def test_one_more_lane_leaves_the_lots_of_other_streets_as_they_are() -> None:
    one, more = crossroads(), new_world()
    make_street(more, (300, 155), (300, 290))
    make_street(more, (10, 150), (410, 150), through=20)
    street = one.ask.standing(Road)[0]
    same = more.ask.standing(Road)[1]
    assert [lot.frame for lot in one.ask.view(STRIPS.every_lot) if lot.street == street.id] == [
        lot.frame for lot in more.ask.view(STRIPS.every_lot) if lot.street == same.id
    ]


def test_nothing_is_offered_over_water_a_street_a_yard_a_plot_or_kept_ground() -> None:
    world = crossroads()
    yard = found_centre(world, (250, 130))
    taken = take(world, free(world)[3])
    with act(world) as tx:
        tx.add(
            Works, geom=box(300, 160, 340, 200), title="A hall", project="hall", aim="hall", holder=0,
            worked_on=1000, kept_until=1010,
        )  # fmt: skip
    [works] = world.ask.standing(Works)
    ground = world.ask.ground(Ground)
    lots = free(world)
    assert lots
    for lot in lots:
        assert lot.ground.distance(ground.water_outline) >= STRIPS.bank - 0.1
        assert all(lot.ground.distance(road.geom) >= STRIPS.keep - 0.1 for road in world.ask.standing(Road))
        assert lot.ground.distance(yard.geom) >= STRIPS.apart - 0.1
        assert lot.ground.intersection(taken.geom).area < SLIVER
        assert lot.ground.intersection(works.geom).area < SLIVER
        assert lot.ground.area >= STRIPS.least


def test_a_place_that_could_not_be_built_on_is_back_when_the_ground_is_free() -> None:
    world = crossroads()
    before = free(world)
    plot = take(world, before[0])
    during = free(world)
    assert before[0].frame not in [lot.frame for lot in during]
    assert STRIPS.still_free(world.ask, before[0]) is None
    world.advance()
    with act(world) as tx:
        tx.end(plot)
    assert [lot.frame for lot in free(world)] == [lot.frame for lot in before]


def test_a_lot_asked_again_alone_is_what_the_whole_table_says() -> None:
    world = crossroads()
    found_centre(world, (250, 130))
    every = {lot.frame: lot for lot in world.ask.view(STRIPS.every_lot)}
    left = {lot.frame: lot for lot in free(world)}
    for frame, lot in every.items():
        again = STRIPS.still_free(world.ask, lot)
        assert (again is None) == (frame not in left)
        assert again is None or again.ground.equals(left[frame].ground)


def test_another_form_has_its_own_lots() -> None:
    world = crossroads()
    wide = Strips(width=(20, 25), depth=(28, 44))
    assert all(lot.frame.width >= 20 for lot in world.ask.view(wide.free_lots))
    assert len(world.ask.view(wide.free_lots)) < len(free(world))
    assert LineString(wide.needs_open(free(world)[0].frame)).is_valid
