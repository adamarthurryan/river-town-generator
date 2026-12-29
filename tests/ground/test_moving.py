"""How the ground moves: what it is afterwards, what is reported, and how acts and views take it."""

from collections.abc import Callable
from typing import assert_type

import numpy as np
import pytest
from shapely import LineString, MultiPolygon, Point, Polygon, box
from shapely.geometry.base import BaseGeometry

from tests.ground.hand_made_ground import (
    EAST,
    IN_RIVER,
    ISLAND,
    ON_ISLAND,
    WATER_LEVEL,
    WEST,
    given,
    make_ground,
)
from townkit.ground.ground import NO_ROCK, Ground, GroundChange
from townkit.ground.maps import Counts
from townkit.kernel.ask import Ask
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source, record
from townkit.kernel.views import view
from townkit.kernel.world import World

SEA = Source(Mover.PROCESS, "the sea")
STORM = Reason("storm")

CAUSEWAY = box(155, 90, 185, 110)
TRENCH = box(90, 0, 110, 200)


def surface_of(shape: MultiPolygon) -> float:
    return round(shape.area, 1)


# ---- Sinking


def test_sinking_splits_a_region() -> None:
    ground = make_ground()
    north, south = (50.0, 20.0), (50.0, 180.0)
    change = ground.sink(box(0, 90, 160, 110), depth=1.5)
    assert ground.is_same_region(north, south)
    assert not change.after.is_same_region(north, south)
    assert change.before is ground


def test_what_is_worked_out_follows_when_ground_sinks() -> None:
    ground = make_ground()
    far = ground.distance_to_water[ground.cell_at((62, 100))]
    after = ground.sink(TRENCH, depth=1.5).after
    place = (100.0, 100.0)
    assert after.elevation_at(place) == WATER_LEVEL - 1.5
    assert after.water[after.cell_at(place)]
    assert after.meets_water(Point(place))
    assert far == 100
    assert after.distance_to_water[after.cell_at((62, 100))] == 30
    assert after.cost[after.cell_at(place)] == 500
    [clay] = after.supplies("clay", (150, 100))
    assert clay.haul > 1000  # The clay is over the water now.


def test_sinking_reports_the_ground_that_was_lost() -> None:
    change = make_ground().sink(box(120, 0, 170, 200), depth=1.5)
    # The river is there from 160 metres on.
    assert change.lost.bounds == (120, 0, 160, 200)
    assert surface_of(change.lost) == 40 * 200
    assert change.gained.is_empty
    assert surface_of(change.area) == 50 * 200
    assert not change.after.wet[change.after.cell_at((150, 100))]


def test_an_area_in_two_pieces_and_over_an_edge_of_the_lake() -> None:
    pieces = MultiPolygon([box(0, 0, 20, 20), box(190, 100, 210, 120)])
    change = make_ground().sink(pieces, depth=1)
    assert sorted(piece.bounds for piece in change.lost.geoms) == [(0, 0, 20, 20), (190, 100, 200, 120)]


def test_an_area_over_the_river_that_meets_the_lake_along_a_line() -> None:
    """The overlay took no mixture of areas and lines, and stopped a town (found in 4.11)."""
    change = make_ground().sink(box(170, 70, 200, 90), depth=1.5)
    assert surface_of(change.lost) == 20 * 20
    assert change.gained.is_empty
    back = change.after.raise_(box(170, 70, 200, 90), to=3, wet=False)
    assert surface_of(back.gained) == 30 * 20
    assert back.lost.is_empty


def test_sinking_what_is_water_already_loses_nothing_and_never_makes_it_less_deep() -> None:
    ground = make_ground()
    after = ground.sink(box(162, 50, 178, 80), depth=0.5).after
    assert after.elevation_at((170, 60)) == 0
    assert (after.water == ground.water).all()
    change = ground.sink(box(162, 50, 178, 80), depth=9)
    assert change.lost.is_empty
    assert change.after.elevation_at((170, 60)) == WATER_LEVEL - 9


# ---- The bed under the water


def test_the_bed_settles_under_the_water_and_the_water_stays() -> None:
    ground = make_ground()
    bed = ground.elevation + 1.5
    change = ground.settle(bed)
    after = change.after
    assert after.elevation_at(IN_RIVER) == 1.5
    assert after.elevation_at(WEST) == ground.elevation_at(WEST)
    assert (after.water == ground.water).all()
    assert change.lost.is_empty and change.gained.is_empty
    # A bed that would come up out of the water lies level with it, until it is raised.
    high = ground.settle(ground.elevation + 9).after
    assert high.elevation_at(IN_RIVER) == WATER_LEVEL
    assert high.water[high.cell_at(IN_RIVER)]


def test_a_bed_that_is_no_map_of_the_ground_is_refused() -> None:
    ground = make_ground()
    with pytest.raises(ValueError, match="a bed is a map"):
        ground.settle(ground.elevation[:, 1:])
    with pytest.raises(ValueError, match="a bed is a map"):
        ground.settle(np.full(ground.elevation.shape, np.nan))


# ---- Raising


def test_raising_joins_two_regions() -> None:
    ground = make_ground()
    change = ground.raise_(CAUSEWAY, to=3, wet=False)
    assert not ground.is_same_region(WEST, EAST)
    assert change.after.is_same_region(WEST, EAST)
    assert not change.after.is_same_region(WEST, ON_ISLAND)
    assert change.gained.bounds == (160, 90, 180, 110)
    assert change.lost.is_empty
    assert not change.after.meets_water(LineString([(150, 100), (190, 100)]))


def test_raised_ground_is_as_high_as_said_or_higher_and_has_no_rock_in_reach() -> None:
    after = make_ground().raise_(CAUSEWAY, to=6, wet=False).after
    assert after.elevation_at(IN_RIVER) == 6
    assert after.rock[after.cell_at(IN_RIVER)] == NO_ROCK
    # The bank was higher than that already.
    bank = (157.0, 100.0)
    assert after.elevation_at(bank) == pytest.approx(5 + 0.02 * 157.5)
    assert after.rock[after.cell_at(bank)] == 1


def test_marsh_is_drained_by_raising_it_again() -> None:
    marsh = make_ground().raise_(CAUSEWAY, to=2.3, wet=True).after
    assert marsh.is_wet(IN_RIVER)
    change = marsh.raise_(CAUSEWAY, to=2.6, wet=False)
    assert not change.after.is_wet(IN_RIVER)
    assert change.gained.is_empty
    assert surface_of(change.area) == 30 * 20


def test_cells_of_water_beside_the_outline_go_with_it() -> None:
    """A site may mark cells that lie just outside the outline. They must not stay as a wall of water."""
    water = given()["water"] | (np.roll(given()["water"], 1, axis=1) & (np.arange(60) < 38))
    ground = make_ground(water=water)
    beside = (182.0, 100.0)
    assert ground.water[ground.cell_at(beside)]
    after = ground.raise_(box(160, 90, 180, 110), to=3, wet=False).after
    assert after.is_same_region(WEST, beside)
    assert after.is_same_region(WEST, EAST)


def test_all_water_can_go() -> None:
    ground = make_ground()
    after = ground.raise_(ground.outline, to=3, wet=False).after
    assert after.water_outline.intersection(ground.outline).area == 0
    assert (after.regions == 1).all()
    assert np.isinf(after.distance_to_water).all()


def test_ground_that_sinks_and_is_raised_again_is_in_one_region_as_before() -> None:
    ground = make_ground()
    sunk = ground.sink(TRENCH, depth=1).after
    assert sunk.regions.max() == 4
    again = sunk.raise_(TRENCH, to=3, wet=False)
    assert (again.after.regions == ground.regions).all()
    assert surface_of(again.gained) == TRENCH.area


def test_one_change_after_another_leaves_the_grounds_before_as_they_were() -> None:
    ground = make_ground()
    first = ground.raise_(CAUSEWAY, to=3, wet=False)
    second = first.after.sink(CAUSEWAY, depth=1)
    assert [one.water[one.cell_at(IN_RIVER)] for one in (ground, first.after, second.after)] == [1, 0, 1]


# ---- What is refused

FAULTS: list[tuple[BaseGeometry, type[Exception], str]] = [
    (box(250, 0, 310, 20), ValueError, r"reaches off the map: it runs from 250, 0, 310, 20 .* 300 by 200"),
    (box(900, 900, 950, 950), ValueError, "reaches off the map"),
    (LineString([(0, 0), (9, 9)]), TypeError, "must be a Polygon or a MultiPolygon, not a LineString"),
    (Polygon(), ValueError, "the area that moves is empty"),
    (Polygon([(0, 0), (9, 9), (9, 0), (0, 9)]), ValueError, "not a sound shape: Self-intersection"),
    (Polygon([(0, 0, 1), (9, 0, 1), (9, 9, 1)]), ValueError, "has heights: shapes are flat"),
]


@pytest.mark.parametrize(("area", "error", "message"), FAULTS)
def test_an_area_that_cannot_move_is_refused(
    area: BaseGeometry, error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message):
        make_ground().sink(area, depth=1)
    with pytest.raises(error, match=message):
        make_ground().raise_(area, to=3, wet=False)


@pytest.mark.parametrize("metres", [0, -1, float("nan"), float("inf")])
def test_a_depth_or_a_height_that_means_nothing_is_refused(metres: float) -> None:
    with pytest.raises(ValueError, match="cannot sink to a depth of"):
        make_ground().sink(ISLAND, depth=metres)
    with pytest.raises(ValueError, match="would be under the water, which stands at 2"):
        make_ground().raise_(ISLAND, to=metres, wet=False)


# ---- In a world


@record("jetty")
class Jetty(Record[LineString]):
    pass


@view(depends=(), ground=True)
def regions(ask: Ask) -> Counts:
    return ask.ground(Ground).regions


def new_world() -> World:
    return World(make_ground(), Clock(first=1200, last=1300, step=10), seed=3)


def test_an_act_takes_the_ground_and_ends_what_stood_there() -> None:
    world = new_world()
    with world.act(by=SEA, why=STORM) as tx:
        tx.add(Jetty, geom=LineString([(50, 100), (60, 100)]))
        tx.add(Jetty, geom=LineString([(150, 100), (165, 100)]))
    world.advance()
    assert world.ask.view(regions).max() == 3
    with world.act(by=SEA, why=STORM) as tx:
        change = tx.move_ground(tx.ask.ground(Ground).sink(TRENCH.union(box(140, 90, 160, 110)), depth=1))
        assert_type(change, GroundChange)
        for jetty in tx.ask.near(Jetty, change.lost, 0):
            tx.end(jetty)
        assert tx.ask.view(regions).max() == 4
    assert [jetty.id for jetty in world.ask.standing(Jetty)] == [0]
    assert world.ask.view(regions) is world.ask.ground(Ground).regions
    assert world.history.acts[-1].ground_moved


def test_an_act_that_gives_up_puts_the_ground_back() -> None:
    world = new_world()
    ground = world.ask.ground(Ground)
    before = world.ask.view(regions)
    with world.act(by=SEA, why=STORM) as tx:
        first = tx.move_ground(ground.sink(TRENCH, depth=1))
        tx.move_ground(first.after.raise_(CAUSEWAY, to=3, wet=False))
        assert tx.ask.view(regions) is not before
        tx.give_up("too much")
    assert world.ground is ground
    assert world.ask.view(regions) is before


def test_whoever_is_handed_the_ground_cannot_move_it() -> None:
    """A process is handed the ground, and gives back what it would do. Without an act, nothing happens."""

    def step(ground: Ground) -> list[GroundChange]:
        first = ground.sink(TRENCH, depth=1)
        return [first, first.after.sink(ISLAND, depth=1)]

    world = new_world()
    ground = world.ask.ground(Ground)
    changes = step(ground)
    assert world.ground is ground
    assert ground.regions.max() == 3
    with world.act(by=SEA, why=STORM) as tx:
        for change in changes:
            tx.move_ground(change)
    assert world.ground is changes[-1].after


def random_areas(count: int) -> list[Polygon]:
    rng = np.random.default_rng(1)
    return [Point(rng.uniform((20, 20), (280, 180))).buffer(rng.uniform(3, 20)) for _ in range(count)]


@pytest.mark.parametrize("wet", [True, False])
def test_after_many_moves_the_cells_and_the_outline_still_tell_of_one_water(wet: bool) -> None:
    ground = make_ground()
    moves: list[Callable[[Ground, Polygon], GroundChange]] = [
        lambda ground, area: ground.sink(area, depth=1),
        lambda ground, area: ground.raise_(area, to=3, wet=wet),
    ]
    for number, area in enumerate(random_areas(60)):
        change = moves[number % 2](ground, area)
        ground = change.after
        assert (ground.water == ground.cells_in(ground.water_outline)).mean() > 0.995
        [empty, moved] = sorted((change.lost, change.gained), key=lambda one: one.area)
        assert empty.is_empty
        assert moved.area <= area.area + 0.1
