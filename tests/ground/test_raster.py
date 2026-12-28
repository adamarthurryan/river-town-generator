"""Ways over a map of cost, and the nearest of some cells, on maps whose answers can be seen by eye."""

from math import sqrt

import numpy as np
import pytest

from tests.ground.hand_made_ground import EAST, IN_RIVER, WEST, make_ground
from townkit.ground.maps import Cells, Marks, Numbers
from townkit.ground.raster import (
    NoWayError,
    Ways,
    distance_to,
    nearest_marked,
    noise,
    pieces_of,
    route,
    ways_from,
)

INFINITE = np.inf
COSTS = {".": 1.0, "o": 4.0, "~": 500.0, "#": INFINITE}


def cost_map(*rows: str) -> Numbers:
    return np.array([[COSTS[sign] for sign in row] for row in rows])


def marked(*rows: str) -> Marks:
    return np.array([[sign == "x" for sign in row] for row in rows])


def cells(*pairs: tuple[int, int]) -> Cells:
    rows, columns = np.array(pairs, np.intp).reshape(-1, 2).T
    return rows, columns


def pairs_of(way: Cells) -> list[tuple[int, int]]:
    return list(zip(way[0].tolist(), way[1].tolist(), strict=True))


def cost_of(way: Cells, cost: Numbers, cell: float) -> float:
    """What a way costs, added up a step at a time: half of each step is in one cell and half in the next."""
    metres = np.hypot(np.diff(way[0]), np.diff(way[1])) * cell
    here = cost[way]
    return float((metres * (here[:-1] + here[1:]) / 2).sum())


WALL_WITH_GAP = cost_map(
    "..#..",
    "..#..",
    ".....",
)
CLOSED_OFF = cost_map(
    "..#..",
    "..#..",
    "..#..",
)
HILLS = 1 + 5 * np.random.default_rng(4).random((22, 30))


# ---- Ways


def test_on_level_ground_the_distance_is_in_metres() -> None:
    ways = ways_from(cost_map("....", "...."), cells((0, 0)), cell=5)
    assert ways.distance[0].tolist() == [0, 5, 10, 15]
    assert ways.distance[1, 1] == pytest.approx(5 * sqrt(2))


def test_half_of_a_step_is_at_the_cost_of_each_cell() -> None:
    assert ways_from(cost_map(".o."), cells((0, 0)), cell=2).distance.tolist() == [[0, 5, 10]]


def test_a_way_goes_through_the_gap_in_a_wall() -> None:
    ways = ways_from(WALL_WITH_GAP, cells((0, 0)), cell=1)
    way = ways.back((0, 4))
    assert pairs_of(way)[0] == (0, 4)
    assert (2, 2) in pairs_of(way)
    assert pairs_of(way)[-1] == (0, 0)
    assert ways.distance[0, 4] == pytest.approx(4 * sqrt(2))


def test_what_cannot_be_reached_is_infinite_and_has_no_way_back() -> None:
    ways = ways_from(CLOSED_OFF, cells((0, 0)), cell=1)
    assert np.isfinite(ways.distance[:, :2]).all()
    assert np.isinf(ways.distance[:, 2:]).all()
    for cell in ((0, 4), (0, 2)):
        with pytest.raises(NoWayError, match=f"row 0, column {cell[1]} cannot be reached"):
            ways.back(cell)
        with pytest.raises(NoWayError, match="there is no way from row 0, column 0"):
            route(CLOSED_OFF, (0, 0), cell)
    with pytest.raises(NoWayError, match="row 1, column 3"):
        ways.count_back(cells((0, 1), (1, 3)))


def test_a_high_cost_is_a_price_and_no_barrier() -> None:
    ways = ways_from(cost_map("..~..", "..~.."), cells((0, 0)), cell=1)
    assert ways.distance[0, 4] == 1 + 250.5 * 2 + 1
    assert pairs_of(ways.back((0, 4)))[2][1] == 2


def test_a_way_slips_between_two_cells_that_touch_at_a_corner() -> None:
    assert pairs_of(route(cost_map(".#", "#."), (0, 0), (1, 1))) == [(0, 0), (1, 1)]


def test_each_cell_is_reached_from_the_cheaper_of_two_starts() -> None:
    ways = ways_from(cost_map(".o....."), cells((0, 0), (0, 6)), cell=1)
    assert ways.distance.tolist() == [[0, 2.5, 4, 3, 2, 1, 0]]
    assert pairs_of(ways.back((0, 1)))[-1] == (0, 0)
    assert pairs_of(ways.back((0, 2)))[-1] == (0, 6)
    assert pairs_of(ways.back((0, 6))) == [(0, 6)]


def test_with_no_start_nothing_is_reached() -> None:
    ways = ways_from(WALL_WITH_GAP, cells(), cell=1)
    assert np.isinf(ways.distance).all()
    with pytest.raises(NoWayError):
        ways.back((0, 0))


def test_a_start_where_nobody_can_go_reaches_only_itself() -> None:
    ways = ways_from(CLOSED_OFF, cells((1, 2)), cell=1)
    assert ways.distance[1, 2] == 0
    assert np.isinf(ways.distance).sum() == 14


def test_the_way_back_costs_what_the_distance_says() -> None:
    ways = ways_from(HILLS, cells((3, 4), (20, 25)), cell=5)
    for cell in np.ndindex(22, 30):
        assert cost_of(ways.back(cell), HILLS, 5) == pytest.approx(ways.distance[cell])


def test_a_route_is_the_way_back_the_other_way_round() -> None:
    way = route(HILLS, (3, 4), (20, 25))
    back = ways_from(HILLS, cells((3, 4)), cell=5).back((20, 25))
    assert pairs_of(way) == pairs_of(back)[::-1]
    assert pairs_of(route(HILLS, (3, 4), (3, 4))) == [(3, 4)]


def test_ways_back_are_counted_where_they_run_together() -> None:
    ways = ways_from(cost_map("....", "###."), cells((0, 0)), cell=1)
    count = ways.count_back(cells((0, 3), (1, 3), (0, 1), (0, 1)))
    assert count.tolist() == [[4, 4, 2, 1], [0, 0, 0, 1]]
    assert not ways.count_back(cells()).any()


def test_the_count_is_that_of_the_ways_back_one_by_one() -> None:
    ways = ways_from(HILLS, cells((3, 4)), cell=5)
    ends = [(0, 29), (21, 0), (21, 29), (12, 12), (12, 13)]
    one_by_one = np.zeros(HILLS.shape, int)
    for end in ends:
        one_by_one[ways.back(end)] += 1
    assert (ways.count_back(cells(*ends)) == one_by_one).all()


def test_later_ways_leave_earlier_ones_alone_and_none_can_be_written_in() -> None:
    first = ways_from(HILLS, cells((3, 4)), cell=5)
    distance = first.distance.copy()
    ways_from(HILLS, cells((20, 25)), cell=5)
    assert (first.distance == distance).all()
    for one in (first.distance, first.before):
        with pytest.raises(ValueError, match="read-only"):
            one[0] = 1


@pytest.mark.parametrize("fault", [np.nan, -1.0])
def test_a_cost_that_makes_no_sense_is_refused(fault: float) -> None:
    cost = HILLS.copy()
    cost[2, 7] = fault
    with pytest.raises(ValueError, match="in row 2, column 7: a cost is 0 or more"):
        ways_from(cost, cells((0, 0)), cell=5)
    with pytest.raises(ValueError, match="in row 2, column 7"):
        route(cost, (0, 0), (1, 1))


@pytest.mark.parametrize("off", [(-1, 0), (0, 5), (3, 0)])
def test_a_cell_off_the_map_is_refused(off: tuple[int, int]) -> None:
    ways: Ways = ways_from(WALL_WITH_GAP, cells((0, 0)), cell=1)
    with pytest.raises(ValueError, match="invalid entry"):
        ways_from(WALL_WITH_GAP, cells(off), cell=1)
    with pytest.raises(ValueError, match="invalid entry"):
        ways.back(off)
    with pytest.raises(ValueError, match="invalid entry"):
        route(WALL_WITH_GAP, (0, 0), off)
    with pytest.raises(ValueError, match="invalid entry"):
        route(WALL_WITH_GAP, off, (0, 0))


def test_ways_on_a_ground_go_by_its_places() -> None:
    ground = make_ground()
    ways = ways_from(ground.cost, ground.cells_at(WEST), ground.cell)
    places = ground.places_of(ways.back(ground.cell_at(EAST)))
    assert ground.cell_at(tuple(places[0])) == ground.cell_at(EAST)
    assert ground.cell_at(tuple(places[-1])) == ground.cell_at(WEST)
    # The river is 20 metres wide, and a metre of it costs 500.
    assert ways.distance[ground.cell_at(EAST)] > 20 * 500
    dry = np.where(ground.water, INFINITE, ground.cost)
    assert np.isinf(ways_from(dry, ground.cells_at(WEST), ground.cell).distance[ground.cell_at(IN_RIVER)])


# ---- The nearest of some cells


def test_the_nearest_marked_cell_and_how_far_it_is() -> None:
    marks = marked(
        "x....",
        ".....",
        "....x",
    )
    nearest = nearest_marked(marks, cell=5)
    assert nearest.distance[1, 1] == pytest.approx(5 * sqrt(2))
    assert (nearest.distance == distance_to(marks, cell=5)).all()
    name = np.zeros(marks.shape, int)
    name[0, 0] = 7
    name[2, 4] = 9
    assert name[nearest.cells].tolist() == [[7, 7, 7, 9, 9], [7, 7, 7, 9, 9], [7, 7, 9, 9, 9]]


def test_with_no_cell_marked_all_are_infinitely_far_and_none_is_the_nearest() -> None:
    none = np.zeros((3, 4), bool)
    assert np.isinf(distance_to(none, cell=5)).all()
    with pytest.raises(ValueError, match="no cell is marked"):
        nearest_marked(none, cell=5)


# ---- Noise


def make_noise(seed: int, *widths: float, strengths: tuple[float, ...] = (1.0,)) -> Numbers:
    rng = np.random.default_rng(seed)
    return noise(rng, (60, 80), 5, widths=widths, strengths=strengths)


def test_noise_is_as_strong_as_it_is_said_to_be() -> None:
    assert make_noise(1, 40).std() == pytest.approx(1)
    assert make_noise(1, 40, strengths=(3,)).std() == pytest.approx(3)
    assert (make_noise(1, 40) == make_noise(1, 40)).all()
    assert (make_noise(1, 40) != make_noise(2, 40)).any()


def test_broad_noise_changes_less_from_cell_to_cell() -> None:
    def step(width: float) -> float:
        return float(np.abs(np.diff(make_noise(1, width))).mean())

    assert step(20) > 1.5 * step(40) > 2 * step(80)


def test_small_humps_lie_on_top_of_broad_ones() -> None:
    both = make_noise(1, 80, 10, strengths=(1, 0.2))
    assert (both - make_noise(1, 80)).std() == pytest.approx(0.2)


def test_each_width_of_noise_needs_a_strength() -> None:
    with pytest.raises(ValueError, match="2 widths of noise need as many strengths, not 1"):
        make_noise(1, 80, 10)


# ---- Pieces


def test_pieces_are_numbered_from_the_largest() -> None:
    pieces = pieces_of(marked("x.xx", ".x.x"))
    assert pieces.tolist() == [[2, 0, 1, 1], [0, 3, 0, 1]]
