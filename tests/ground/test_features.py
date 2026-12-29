"""Crossings, flows and shores: what they answer, what a move does to them, and what is refused."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
import pytest
from shapely import LineString, Point, box

from tests.ground.hand_made_ground import COLUMNS, EAST, IN_RIVER, ROWS, WEST, given, make_ground
from townkit.ground.features import CROSSING, FLOW, LANDING, SHORE, Crossing, Flow, Landing, Shore
from townkit.ground.ground import Ground, along_line
from townkit.ground.maps import cell_centres
from townkit.kernel.capabilities import Capability, Contract, check_contracts
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World


def ford(south: float = 100, **others: Any) -> Crossing:  # noqa: ANN401
    """A ford through the river, which runs from 160 to 180 metres east."""
    values: dict[str, Any] = {
        "place": (170.0, south),
        "across": (1.0, 0.0),
        "width": 20.0,
        "wait": 150.0,
        "approach": 9.0,
        "breadth": 20.0,
    }
    return Crossing(**(values | others))


RIVER_FLOW = Flow(LineString([(170, -20), (170, 220)]))
BROOK = Flow(LineString([(20, 190), (120, 190)]))
"""A flow to the east that is on no map of water."""

EAST_BANK = box(180, 80, 190, 120)
"""Ground on the east side of the ford at 100 metres, 10 metres wide."""


def only_crossing(ground: Ground) -> Crossing:
    [crossing] = ground.features_of(Crossing)
    return crossing


# ---- The list


def test_a_ground_may_have_no_feature() -> None:
    ground = make_ground()
    assert ground.features == ()
    assert ground.features_of(Crossing) == ()
    assert ground.provides == ()


def test_features_are_found_by_class_and_provide_each_capability_once() -> None:
    first, second = ford(30), ford(150)
    ground = make_ground(features=[first, RIVER_FLOW, second])
    assert ground.features_of(Crossing) == (first, second)
    assert ground.features_of(Flow) == (RIVER_FLOW,)
    assert ground.features_of(Shore) == ()
    assert ground.provides == (CROSSING, FLOW)
    site = Contract("the site 'river'", provides=ground.provides)
    check_contracts([site, Contract("the field 'flow.below'", requires=[FLOW])])
    assert not site.has(SHORE)


CHANNEL = Capability("feature.channel", "water led to where it is wanted")


@dataclass(frozen=True)
class Channel(Flow):
    """A class of a site's own, as an oasis will have."""

    provides = (*Flow.provides, CHANNEL)
    outlet: str


def test_a_site_may_have_a_class_of_its_own_that_is_a_flow_too() -> None:
    channel = Channel(BROOK.line, outlet="spring")
    ground = make_ground(features=(channel,))
    assert ground.features_of(Flow) == ground.features_of(Channel) == (channel,)
    assert ground.provides == (FLOW, CHANNEL)
    assert ground.metres_below((20, 190), [(100, 190)]).tolist() == [80]


# ---- Crossings


def test_a_crossing_has_a_line_and_an_area() -> None:
    crossing = ford()
    assert list(crossing.line.coords) == [(151, 100), (189, 100)]
    assert list(crossing.line_beyond(5).coords) == [(155, 100), (185, 100)]
    assert crossing.area.bounds == pytest.approx((141, 90, 199, 110))


def test_going_is_easy_over_each_crossing_and_as_hard_as_before_beside_it() -> None:
    plain = make_ground()
    ground = make_ground(features=(ford(32), ford(102)))
    easy = ground.cost != plain.cost
    assert np.unique(np.nonzero(easy)[0]).tolist() == [6, 20]
    assert (ground.cost[easy] == ground.going.crossing).all()
    # From 151 to 189 metres, bank and water.
    assert np.nonzero(easy[20])[0].tolist() == list(range(30, 38))
    assert (ground.cost_without_crossings() == plain.cost).all()


def test_loads_go_over_a_crossing() -> None:
    clay_without = make_ground().supplies("clay", EAST)[0].haul
    clay_with = make_ground(features=(ford(),)).supplies("clay", EAST)[0].haul
    assert clay_without > 20 * 500
    assert clay_with < 1000


def test_a_crossing_on_a_slant_leaves_no_gap() -> None:
    slant = ford(across=(0.6, 0.8), width=36.0)
    ground = make_ground(features=(slant,))
    rows, columns = ground.cells_along(slant.line)
    assert (ground.cost[rows, columns] == ground.going.crossing).all()


def test_a_pass_through_hills_is_a_crossing_without_water() -> None:
    easts, _ = cell_centres(ROWS, COLUMNS, 5.0)
    ridge = 200 * np.exp(-(((easts - 80) / 20) ** 2))
    gap = ford(place=(80.0, 100.0), width=60.0, wait=0.0)
    ground = make_ground(elevation=given()["elevation"] + ridge, features=(gap,))
    beside, through = ground.cell_at((65, 50)), ground.cell_at((65, 100))
    assert ground.cost[beside] > 50
    assert ground.cost[through] == ground.going.crossing


# ---- Crossings, when the ground moves


@pytest.mark.parametrize("across", [(1.0, 0.0), (-1.0, 0.0)])
def test_a_ford_grows_as_wide_as_the_water_when_its_bank_sinks(across: tuple[float, float]) -> None:
    before = make_ground(features=(ford(across=across), ford(30), RIVER_FLOW))
    after = before.sink(EAST_BANK, depth=1).after
    wider, other = after.features_of(Crossing)
    assert (wider.width, wider.wait) == (30, 150)
    assert wider.place == (175, 100)
    assert other is before.features_of(Crossing)[1]
    assert after.features_of(Flow) == (RIVER_FLOW,)
    assert after.cost[after.cell_at((198, 100))] == after.going.crossing
    assert after.cost[after.cell_at((187, 85))] == after.going.water
    # The ground before still has the old one.
    assert before.features_of(Crossing)[0].width == 20


def test_a_ford_stays_the_same_when_ground_sinks_elsewhere_or_only_touches_it() -> None:
    ground = make_ground(features=(ford(),))
    [far, bank] = [box(20, 20, 60, 60), box(186, 80, 196, 120)]
    assert ground.sink(far, depth=1).after.features_of(Crossing)[0] is ground.features[0]
    assert ground.sink(bank, depth=1).after.features_of(Crossing)[0] is ground.features[0]


def test_a_ford_is_gone_when_no_bank_is_left_or_no_water() -> None:
    ground = make_ground(features=(ford(30), ford(150)))
    no_bank = ground.sink(box(180, 20, 300, 40), depth=1).after
    assert no_bank.features == ground.features[1:]
    filled = ground.raise_(box(150, 10, 190, 50), to=3, wet=False).after
    assert filled.features == ground.features[1:]
    assert filled.cost[filled.cell_at((170, 30))] < filled.going.crossing


def test_a_ford_stays_when_only_part_of_its_water_is_filled_in() -> None:
    ground = make_ground(features=(ford(),))
    after = ground.raise_(box(155, 80, 165, 120), to=3, wet=False).after
    assert only_crossing(after) is ground.features[0]


def test_a_second_move_starts_from_the_features_that_the_first_left() -> None:
    first = make_ground(features=(ford(),)).sink(EAST_BANK, depth=1)
    second = first.after.sink(box(140, 80, 160, 120), depth=1)
    assert only_crossing(second.before).width == 30
    assert only_crossing(second.after).width == 50
    assert only_crossing(second.after).place == (165, 100)


def test_an_act_that_gives_up_leaves_the_features_as_they_were() -> None:
    world = World(make_ground(features=(ford(),)), Clock(first=1200, last=1300, step=10), seed=3)
    old = only_crossing(world.ask.ground(Ground))
    with world.act(by=Source(Mover.PROCESS, "the river"), why=Reason("flood")) as tx:
        tx.move_ground(tx.ask.ground(Ground).sink(EAST_BANK, depth=1))
        assert only_crossing(tx.ask.ground(Ground)).width == 30
        tx.give_up("too much")
    assert only_crossing(world.ask.ground(Ground)) is old


# ---- Flows


def test_what_lies_down_a_flow_is_below() -> None:
    ground = make_ground(features=(RIVER_FLOW,))
    places = [(40, 182), (190, 12), IN_RIVER]
    # Each is measured from the middle of its cell.
    assert ground.metres_below(IN_RIVER, places).tolist() == pytest.approx([80, -90, 0])
    north = Flow(RIVER_FLOW.line.reverse())
    assert make_ground(features=(north,)).metres_below(IN_RIVER, places).tolist() == pytest.approx(
        [-80, 90, 0]
    )


def test_with_two_flows_each_place_goes_by_the_one_that_is_nearest_to_it() -> None:
    ground = make_ground(features=(RIVER_FLOW, BROOK))
    # The first is nearest to the brook, and the second to the river.
    below = ground.metres_below((42, 102), [(82, 182), (152, 142)])
    assert below.tolist() == pytest.approx([40, 40])


def test_flows_run_on_when_the_ground_moves_and_are_not_measured_again() -> None:
    ground = make_ground(features=(RIVER_FLOW,))
    after = ground.sink(box(20, 20, 60, 60), depth=1).after
    assert after.metres_below(WEST, [EAST]) == ground.metres_below(WEST, [EAST])
    assert after._along_flows is ground._along_flows  # pyright: ignore[reportPrivateUsage]


def test_when_one_flow_of_two_changes_the_other_is_not_measured_again() -> None:
    ground = make_ground(features=(RIVER_FLOW, BROOK))
    shorter = Flow(LineString([(20, 190), (90, 190)]))
    after = make_ground(features=(RIVER_FLOW, shorter))
    below = after.metres_below((42, 102), [(82, 182), (152, 142)])
    assert below.tolist() == pytest.approx([40, 40])
    river = along_line(RIVER_FLOW.line, ROWS, COLUMNS, ground.cell)
    assert along_line(RIVER_FLOW.line, ROWS, COLUMNS, after.cell) is river
    assert (after._along_flows[1][0] == river[0]).all()  # pyright: ignore[reportPrivateUsage]


def test_without_a_flow_nothing_is_below() -> None:
    with pytest.raises(LookupError, match="this ground has no flow"):
        make_ground().metres_below(WEST, [EAST])


# ---- Shores

SEA = box(0, 150, 300, 200)
COAST: dict[str, Any] = {
    "water": np.arange(ROWS)[:, None].repeat(COLUMNS, axis=1) >= 30,
    "water_outline": SEA,
}
SHORE_OF_SEA = Shore(sea=(150, 199))


def test_a_shore_runs_between_the_sea_and_the_ground_but_not_along_the_edge_of_the_map() -> None:
    ground = make_ground(**COAST, features=(SHORE_OF_SEA,))
    assert ground.shoreline(SHORE_OF_SEA).equals(LineString([(1, 150), (299, 150)]))
    assert ground.shoreline(SHORE_OF_SEA, margin=39).equals(LineString([(40, 150), (260, 150)]))
    assert ground.shoreline(SHORE_OF_SEA, margin=60).is_empty


def test_a_shore_follows_when_ground_is_lost_and_gained() -> None:
    ground = make_ground(**COAST, features=(SHORE_OF_SEA,))
    bay = ground.sink(box(100, 120, 130, 160), depth=1).after
    assert bay.shoreline(SHORE_OF_SEA).length == 298 + 60
    mole = bay.raise_(box(200, 140, 210, 170), to=3, wet=False).after
    assert mole.shoreline(SHORE_OF_SEA).length == 298 + 60 + 40
    dry = ground.raise_(ground.outline, to=3, wet=False).after
    assert dry.shoreline(SHORE_OF_SEA).is_empty


def test_two_waters_may_each_have_a_shore() -> None:
    lake, river = Shore(sea=(210, 100)), Shore(sea=IN_RIVER)
    ground = make_ground(features=(lake, river))
    # The lake is 80 metres each way, and its island is a shorter shore.
    assert ground.shoreline(lake).length == 320
    assert ground.shoreline(river).length == 198


# ---- Landings

LANDING_ON_SEA = Landing(place=(150.0, 150.0), inland=(0.0, -1.0))


def test_the_way_inland_points_away_from_the_water() -> None:
    ground = make_ground(**COAST)
    east, south = ground.inland((150, 140))
    assert (east, south) == pytest.approx((0, -1))
    assert ground.inland((150, 10)) == (0, 0)


def test_a_landing_keeps_to_the_edge_of_the_water() -> None:
    ground = make_ground(**COAST, features=(SHORE_OF_SEA, LANDING_ON_SEA))
    assert ground.provides == (SHORE, LANDING)
    far_off = ground.sink(box(10, 100, 30, 160), depth=1).after
    assert far_off.features_of(Landing) == (LANDING_ON_SEA,)
    # The sea takes a bay, and the landing goes to its edge.
    bay = ground.sink(box(100, 120, 200, 160), depth=1).after
    [landing] = bay.features_of(Landing)
    assert landing.place == pytest.approx((150, 120))
    assert landing.inland == pytest.approx((0, -1), abs=0.05)
    # Silt fills in before it, and it goes out to the new edge.
    silted = ground.raise_(box(0, 150, 300, 170), to=3, wet=True).after
    [landing] = silted.features_of(Landing)
    assert landing.place == pytest.approx((150, 170))
    dry = ground.raise_(ground.outline, to=3, wet=False).after
    assert dry.features_of(Landing) == ()


def test_a_landing_off_the_edge_of_the_water_is_refused() -> None:
    with pytest.raises(ValueError, match="not on the water's edge"):
        make_ground(**COAST, features=(Landing(place=(150.0, 100.0), inland=(0.0, -1.0)),))
    with pytest.raises(ValueError, match="a step of 1 metre"):
        Landing(place=(150.0, 150.0), inland=(0.0, -2.0))


# ---- What is refused

REFUSED: list[tuple[Callable[[], object], type[Exception], str]] = [
    (lambda: ford(across=(1.0, 1.0)), ValueError, "must be a step of 1 metre"),
    (lambda: ford(width=0), ValueError, "width and the breadth of a crossing must be above 0"),
    (lambda: ford(wait=-1), ValueError, "wait and the approach of a crossing must be 0 or more"),
    (lambda: ford(place=(np.nan, 3)), ValueError, "every number of a crossing must be finite"),
    (lambda: Flow(LineString([(5, 5), (5, 5)])), ValueError, "a flow needs two places or more"),
    (lambda: Flow(LineString()), ValueError, "a flow needs two places or more"),
    (lambda: Flow(LineString([(5, 5, 1), (9, 5, 1)])), ValueError, "shapes are flat"),
    (lambda: Flow(Point(5, 5)), TypeError, "runs along a LineString, not a Point"),  # pyright: ignore[reportArgumentType]
]

MISPLACED: list[tuple[object, type[Exception], str]] = [
    (ford(across=(0.0, 1.0), width=300.0), ValueError, r"reaches off the map, to POINT \(170 -59\)"),
    (ford(width=1.0), ValueError, "ends in open water, at"),
    (ford(place=(100.0, 120.0)), ValueError, "over ground that is easy to go over without it"),
    (Flow(LineString([(400, 0), (400, 90)])), ValueError, r"flow from \(400.0, 0.0\) .* is off the map"),
    (Shore(sea=WEST), ValueError, "where there is no open water"),
    ("a ford", TypeError, "'a ford' is not a feature of the ground"),
]


@pytest.mark.parametrize(("make", "error", "message"), REFUSED)
def test_a_feature_that_makes_no_sense_is_refused(
    make: Callable[[], object], error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message):
        make()


@pytest.mark.parametrize(("feature", "error", "message"), MISPLACED)
def test_a_feature_that_does_not_fit_the_ground_is_refused(
    feature: object, error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message):
        make_ground(features=(feature,))


def test_a_sea_that_covers_the_map_has_no_shore() -> None:
    everywhere = {"water": np.ones((ROWS, COLUMNS), bool), "water_outline": box(0, 0, 300, 200)}
    with pytest.raises(ValueError, match="meets no ground on the map"):
        make_ground(**everywhere, features=(SHORE_OF_SEA,))
