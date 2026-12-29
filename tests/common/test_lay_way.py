"""What every way that is laid over the ground shares: its cost, the cheapest end, the line back, what stands
in the way, and laying it."""

import numpy as np
from shapely import LineString, box

from tests.common.test_way_out import lives_on, people, town
from tests.model.small_world import act, found_centre
from townkit.common.cut_lane import CutLane
from townkit.common.kinds import Compound, Plot, Road
from townkit.common.lay_way import GONE_ROUND, in_the_way, whole
from townkit.common.way_out import WAY_OUT
from townkit.ground.ground import Ground
from townkit.ground.raster import ways_from


def test_a_lived_on_plot_costs_more_and_a_yard_is_gone_round() -> None:
    world, cohort, _, road, _ = town(people())
    lives_on(world, cohort, 300, 150, road)
    found_centre(world, (100, 200))
    ground = world.ask.ground(Ground)
    lived = [plot.geom for plot in world.ask.standing(Plot)]
    cost = WAY_OUT.cost(world.ask, whole(ground), lived, in_the_way(world.ask, GONE_ROUND))
    plot, yard = ground.cell_at((305, 155)), ground.cell_at((105, 205))
    assert cost[plot] == ground.cost[plot] + WAY_OUT.plots
    assert cost[yard] == WAY_OUT.gone_round
    beside = ground.cell_at((115, 205))
    assert cost[beside] == ground.cost[beside]
    # With a margin, the cells round the yard are gone round too.
    wide = WAY_OUT.cost(world.ask, whole(ground), [], in_the_way(world.ask, GONE_ROUND), ground.cell)
    assert wide[beside] == WAY_OUT.gone_round


def test_a_part_of_the_map_costs_as_the_same_cells_of_the_whole() -> None:
    world, cohort, _, road, _ = town(people())
    lives_on(world, cohort, 300, 150, road)
    ground = world.ask.ground(Ground)
    lived = [plot.geom for plot in world.ask.standing(Plot)]
    window = slice(10, 20), slice(25, 35)
    part = WAY_OUT.cost(world.ask, window, lived, [])
    assert np.array_equal(part, WAY_OUT.cost(world.ask, whole(ground), lived, [])[window])


def test_the_cheapest_end_is_taken_and_one_too_far_is_said() -> None:
    world, *_ = town(people())
    ground = world.ask.ground(Ground)
    ways = ways_from(ground.cost, (np.array([20]), np.array([20])), ground.cell)
    ends = np.array([20, 20]), np.array([21, 30])
    assert WAY_OUT.nearest(ways, ends) == 0
    too_far = WAY_OUT.nearest(ways, (np.array([20]), np.array([40])), "street that leads out")
    assert isinstance(too_far, str)
    assert too_far.startswith("the nearest street that leads out is as far as")


def test_the_line_back_runs_from_where_it_began_to_its_end_in_a_window() -> None:
    world, *_ = town(people())
    ground = world.ask.ground(Ground)
    window = slice(10, 25), slice(15, 30)
    cost = WAY_OUT.cost(world.ask, window, [], [])
    ways = ways_from(cost, (np.array([2]), np.array([3])), ground.cell)
    places = WAY_OUT.path(ground, ways, (9, 12), window)
    assert places[0] == (185.0, 125.0)
    assert places[-1] == (275.0, 195.0)


def test_what_is_in_the_way_is_found_in_an_area_or_anywhere_with_ground_kept_for_a_works() -> None:
    world, *_ = town(people())
    yard = found_centre(world, (100, 200))
    assert in_the_way(world.ask, (Compound,)) == [yard.geom]
    assert in_the_way(world.ask, (Compound,), box(300, 300, 320, 320)) == []


def test_a_lane_is_put_down_as_streets_of_about_a_piece_and_cuts_back_the_plots() -> None:
    world, cohort, _, road, _ = town(people())
    plot = lives_on(world, cohort, 300, 150, road)
    lane = CutLane(because="A way in")
    line = LineString([(310, 100), (310, 400)])
    laid: list[Road] = []
    with act(world) as tx:
        laid = lane.put_down(tx, line, line.buffer(lane.cut))
    assert len(laid) == round(300 / lane.piece)
    assert all(one in world.ask.standing(Road) for one in laid)
    assert plot not in world.ask.standing(Plot)
