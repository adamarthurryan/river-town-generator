"""The maps of the ground, the questions, and what is refused."""

import math
from collections.abc import Callable
from typing import Any

import numpy as np
import pytest
import shapely
from shapely import LineString, MultiPolygon, Point, Polygon, box

from tests.ground.hand_made_ground import (
    CELL,
    COLUMNS,
    EAST,
    IN_RIVER,
    ON_ISLAND,
    ROWS,
    WEST,
    given,
    make_ground,
)
from townkit.ground.ground import Going, Ground, Layer, slope_of
from townkit.ground.maps import cell_centres, cells_at

SHAPE = (ROWS, COLUMNS)
NO_WATER: dict[str, Any] = {"water": np.zeros(SHAPE, bool), "water_outline": MultiPolygon()}


# ---- The maps, and which way they run


def test_rows_run_to_the_south_and_columns_to_the_east() -> None:
    ground = make_ground()
    assert (ground.width, ground.height, ground.rows, ground.columns) == (300, 200, 40, 60)
    assert ground.outline.bounds == (0, 0, 300, 200)
    assert ground.cell_at((12, 3)) == (0, 2)
    assert ground.cell_at((3, 12)) == (2, 0)
    falls = np.repeat(np.arange(40.0)[:, None], 60, axis=1)
    south_is_higher = make_ground(elevation=falls)
    assert south_is_higher.elevation_at((100, 190)) == 38
    assert south_is_higher.elevation_at((290, 10)) == 2


def test_the_maps_can_only_be_read_and_the_site_keeps_its_own() -> None:
    values = given()
    ground = Ground(**values)
    values["elevation"][0, 0] = 99
    assert ground.elevation[0, 0] != 99
    maps = [ground.elevation, ground.water, ground.wet, ground.rock, ground.wood, ground.slope]
    maps += [ground.distance_to_water, ground.regions, ground.cost, *ground.hauls]
    for one in maps:
        assert one.shape == SHAPE
        with pytest.raises(ValueError, match="read-only"):
            one[0, 0] = 1


def test_the_ground_itself_cannot_be_changed() -> None:
    with pytest.raises(AttributeError):
        make_ground().cell = 3  # pyright: ignore[reportAttributeAccessIssue]


def test_slope_is_metres_up_for_each_metre_along() -> None:
    easts, souths = cell_centres(ROWS, COLUMNS, CELL)
    ground = make_ground(elevation=5 + 0.03 * easts + 0.04 * souths, **NO_WATER)
    assert ground.slope_at((150, 100)) == pytest.approx(0.05)


def test_open_water_counts_as_level_and_not_as_a_hole() -> None:
    level = np.where(given()["water"], -30.0, 2.0)
    assert make_ground(elevation=level).slope.max() == pytest.approx(0)


def test_a_site_can_have_the_slope_before_there_is_a_ground() -> None:
    going = Going(smoothing=3)
    ground = make_ground(going=going)
    assert (slope_of(ground.elevation, ground.water_level, CELL, going) == ground.slope).all()
    cells = cells_at([WEST, EAST], ground.slope.shape, CELL)
    assert ground.slope[cells].tolist() == [ground.slope_at(WEST), ground.slope_at(EAST)]


def test_distance_to_water() -> None:
    ground = make_ground()
    assert ground.distance_to_water[ground.cell_at(IN_RIVER)] == 0
    # The middles of the two cells are at 102.5 and 162.5 metres.
    assert ground.distance_to_water[ground.cell_at((102, 20))] == 60
    assert np.isinf(make_ground(**NO_WATER).distance_to_water).all()


# ---- Regions


def test_a_river_and_a_lake_part_the_ground_into_regions() -> None:
    ground = make_ground()
    numbers = [int(ground.regions[ground.cell_at(place)]) for place in (WEST, EAST, ON_ISLAND, IN_RIVER)]
    assert numbers == [1, 2, 3, 0]
    assert ground.is_same_region(WEST, (150, 190))
    assert ground.is_same_region(EAST, (290, 190))
    assert not ground.is_same_region(WEST, EAST)
    assert not ground.is_same_region(EAST, ON_ISLAND)
    assert not ground.is_same_region(IN_RIVER, IN_RIVER)


def test_ground_with_no_water_is_one_region_and_water_alone_is_none() -> None:
    assert (make_ground(**NO_WATER).regions == 1).all()
    sea = make_ground(water=np.ones(SHAPE, bool), water_outline=box(0, 0, 300, 200))
    assert (sea.regions == 0).all()
    assert np.isinf(sea.hauls[0]).all()


def test_ground_whose_cost_and_rock_stay_has_the_same_hauls() -> None:
    ground = make_ground()
    hauls = ground.hauls
    assert make_ground().hauls is hauls
    moved = ground.sink(box(20, 20, 60, 60), depth=1).after
    assert moved.hauls is not hauls
    assert not np.array_equal(moved.hauls[0], hauls[0])


def test_ground_that_touches_only_at_a_corner_is_two_regions() -> None:
    water = np.zeros((2, 2), bool)
    water[0, 0] = water[1, 1] = True
    flat = np.full((2, 2), 5.0)
    outline = MultiPolygon([box(0, 0, 5, 5), box(5, 5, 10, 10)])
    rock = np.zeros((2, 2), int)
    ground = make_ground(
        elevation=flat, water=water, water_outline=outline, wet=water, rock=rock, roughness=flat, wood=flat
    )
    assert not ground.is_same_region((7, 2), (2, 7))


# ---- What going costs, and haul


def test_what_a_metre_of_going_costs() -> None:
    flat = np.where(given()["water"], 0.0, 2.0)
    rough = np.ones(SHAPE)
    rough[ground_cell := (20, 5)] = 1.5
    ground = make_ground(elevation=flat, roughness=rough, going=Going(rim_width=2))
    assert ground.cost[ground.cell_at((100, 100))] == 1
    assert ground.cost[ground.cell_at((150, 100))] == pytest.approx(2.6)  # wet
    assert ground.cost[ground.cell_at(IN_RIVER)] == 500
    assert ground.cost[ground_cell] == 1.5
    assert [float(ground.cost[20, column]) for column in range(3)] == [6, 6, 1]
    assert make_ground(elevation=flat, going=Going(rim_width=0)).cost[0, 0] == 1


def test_a_slope_costs_more_up_to_a_limit() -> None:
    easts, _ = cell_centres(ROWS, COLUMNS, CELL)
    gentle = make_ground(elevation=5 + 0.1 * easts, **NO_WATER)
    steep = make_ground(elevation=5 + 2 * easts, **NO_WATER)
    assert gentle.cost[20, 15] == pytest.approx(1 + 1.3**2)
    assert steep.cost[20, 15] == 61


def test_rock_is_carted_from_the_nearest_dry_outcrop() -> None:
    flat = np.where(given()["water"], 0.0, 2.0)
    ground = make_ground(elevation=flat)
    [stone] = ground.supplies("stone", (52, 100))
    # From the first cell of limestone, at 102.5 metres.
    assert stone == (0.8, pytest.approx(50))
    [clay] = ground.supplies("clay", (52, 100))
    assert clay == (1.0, 0)
    assert ground.supplies("gold", WEST) == []
    all_wet = make_ground(wet=np.ones(SHAPE, bool))
    assert math.isinf(all_wet.supplies("stone", WEST)[0].haul)


# ---- Questions about many places, lines and shapes


def test_many_places_are_in_the_cells_that_each_is_in() -> None:
    ground = make_ground()
    places = [(12.0, 3.0), (3.0, 12.0), (-40.0, 500.0), (300.0, 200.0), (5.0, 5.0)]
    rows, columns = ground.cells_at(places)
    each = list(zip(rows.tolist(), columns.tolist(), strict=True))
    assert each == [ground.cell_at(place) for place in places]
    assert each[2:4] == [(39, 0), (39, 59)]  # Off the map: the nearest cell at the edge.
    assert ground.elevation[rows, columns].shape == (5,)
    assert ground.places_of((rows, columns))[0].tolist() == [12.5, 2.5]


def test_the_cells_along_a_line_run_from_its_start_to_its_end_and_leave_no_gap() -> None:
    ground = make_ground()
    line = LineString([(280, 10), (10, 190)])
    rows, columns = ground.cells_along(line)
    assert (rows[0], columns[0]) == ground.cell_at((280, 10))
    assert (rows[-1], columns[-1]) == ground.cell_at((10, 190))
    assert max(np.abs(np.diff(rows)).max(), np.abs(np.diff(columns)).max()) == 1


@pytest.mark.parametrize(
    "shape",
    [
        box(13, 27, 80, 44),
        Point(150, 100).buffer(70),
        box(-50, -50, 20, 20),
        box(400, 400, 500, 500),
        Polygon(),
    ],
)
def test_the_cells_in_a_shape_are_those_whose_middle_is_in_it(shape: Polygon) -> None:
    ground = make_ground()
    easts, souths = cell_centres(ROWS, COLUMNS, CELL)
    assert (ground.cells_in(shape) == shapely.contains_xy(shape, easts, souths)).all()


def test_whether_a_line_meets_water() -> None:
    ground = make_ground()
    assert ground.meets_water(LineString([WEST, EAST]))
    assert not ground.meets_water(LineString([WEST, (150, 20)]))
    assert ground.is_wet((150, 20))
    assert not ground.is_wet(WEST)


# ---- What is refused


def with_one(name: str, value: float) -> dict[str, Any]:
    spoilt = given()[name].copy()
    spoilt[3, 7] = value
    return {name: spoilt}


REFUSED: list[tuple[Callable[[], dict[str, Any]], type[Exception], str]] = [
    (
        lambda: {"wet": np.zeros((60, 40), bool)},
        ValueError,
        r"'wet' is \(60, 40\), and 'elevation' is \(40, 60\)",
    ),
    (lambda: {"elevation": np.zeros(9)}, ValueError, "a map has 2 rows and 2 columns or more"),
    (lambda: with_one("elevation", np.nan), ValueError, "'elevation' has nan in row 3, column 7"),
    (lambda: with_one("roughness", np.inf), ValueError, "'roughness' has inf in row 3, column 7"),
    (lambda: with_one("roughness", 0), ValueError, "'roughness' is a factor, and must be above 0"),
    (lambda: with_one("rock", 2), ValueError, "'rock' runs from 0 to 2, and there are 2 layers"),
    (lambda: with_one("rock", -2), ValueError, "'rock' runs from -2"),
    (lambda: {"rock": np.zeros(SHAPE)}, TypeError, "'rock' is of float64, not of int64"),
    (lambda: {"water": np.zeros(SHAPE)}, TypeError, "'water' is of float64, not of bool"),
    (lambda: {"cell": 0}, ValueError, "a cell cannot be 0 metres wide"),
    (lambda: {"water_level": np.nan}, ValueError, "the water cannot stand at nan metres"),
    (
        lambda: {"water_outline": LineString([(0, 0), (9, 9)])},
        TypeError,
        "must be a Polygon or a MultiPolygon",
    ),
    (lambda: {"water_outline": Polygon([(0, 0), (9, 9), (9, 0), (0, 9)])}, ValueError, "not a sound shape"),
    (lambda: {"water_outline": box(0, 160, 300, 180)}, ValueError, "are more than a cell apart in"),
]


@pytest.mark.parametrize(("fault", "error", "message"), REFUSED)
def test_a_fault_in_what_the_site_gives_is_refused(
    fault: Callable[[], dict[str, Any]], error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message):
        make_ground(**fault())


def test_what_a_layer_gives_cannot_be_changed() -> None:
    gives = {"stone": 0.7}
    layer = Layer("sandstone", gives)
    gives["stone"] = 1.0
    assert layer.gives["stone"] == 0.7
