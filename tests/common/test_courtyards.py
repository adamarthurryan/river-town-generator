"""Courtyard plots: how they lie along a street and close a lane that ends blind, the scraps they take in, how
they are split, and the house round a court with its door."""

import numpy as np
import pytest
import shapely
from shapely import GeometryCollection, LineString, MultiPolygon, Polygon, box

from tests.model.small_world import act, make_street, new_world
from townkit.common.courtyards import CourtyardHouse, Courtyards, mended, on_grid
from townkit.common.frame import Frame
from townkit.common.kinds import Building, Plot, Road
from townkit.common.plot_form import Lot
from townkit.kernel.world import World

COURTYARDS = Courtyards(setback=2.2, keep=2.0)
HOUSE = CourtyardHouse()
LINE = LineString([(20, 150), (220, 150)])


def frames(line: LineString = LINE, setback: float | None = None, blind: bool = False) -> list[Frame]:
    return COURTYARDS.frames_along(line, np.random.default_rng(1), setback, blind)


def square_plot(world: World, west: float, north: float, size: float = 12, road: int = 0) -> Plot:
    frame = Frame((west, north), (west + size, north), (west, north + size), (west + size, north + size))
    with act(world) as tx:
        return tx.add(Plot, geom=frame.part(), frame=frame, road=road)
    raise AssertionError("the act gave up")


# ---- Along a street


def test_plots_are_short_and_lie_wall_to_wall() -> None:
    found = frames()
    assert len(found) > 20
    assert all(8.5 - 1e-6 <= frame.width <= 13.5 + 1e-6 for frame in found)
    assert all(9 - 1.5 - 1e-6 <= frame.depth <= 14 + 1.5 + 1e-6 for frame in found)
    # Rows seldom break, and leave nothing open where they do.
    south = sorted(
        (frame for frame in found if frame.front_start[1] > 150), key=lambda one: one.front_start[0]
    )
    gaps = [
        abs(one.front_start[0] - other.front_end[0]) for other, one in zip(south, south[1:], strict=False)
    ]
    assert max(gaps) < 1e-6


def test_their_fronts_stand_back_as_far_as_the_street_says() -> None:
    assert all(LINE.distance(frame.part()) == pytest.approx(2.2) for frame in frames())
    assert all(LINE.distance(frame.part()) == pytest.approx(1.2) for frame in frames(setback=1.2))


def test_a_plot_closes_a_lane_that_ends_blind_where_its_line_begins() -> None:
    lane = LineString(
        [(100, 150), (100, 110)]
    )  # it ends blind at (100, 150), and meets a street to the north
    found = frames(lane, setback=1.2, blind=True)
    closing = found[0]
    assert closing.at(0.5, 0) == pytest.approx((100, 151.2))
    assert closing.at(0.5, 1)[1] > 151.2 + 8  # it lies beyond the end, facing back along the lane
    assert len(found) > len(frames(lane, setback=1.2))


def test_a_street_that_says_how_near_plots_stand_has_its_lots_there() -> None:
    world = new_world()
    with act(world) as tx:
        tx.add(Road, geom=LineString([(40, 150), (200, 150)]), closed=1, setback=1.2, keep=1.1)
    lots = world.ask.view(COURTYARDS.every_lot)
    assert len(lots)
    road = world.ask.standing(Road)[0]
    assert min(road.geom.distance(lot.ground) for lot in lots) == pytest.approx(1.2, abs=0.01)
    # A lot is open if it keeps 1.1 m from the lane, and not 2 m as from a street.
    assert len(world.ask.view(COURTYARDS.free_lots)) > 0.8 * len(lots)


# ---- What a plot takes


def test_a_plot_takes_in_a_narrow_scrap_beside_it() -> None:
    world = new_world()
    make_street(world, (20, 150), (220, 150))
    square_plot(world, 100, 152.2, road=1)
    # Its lot ends 3 m short of the plot next door: nobody could use what lies between.
    frame = Frame((85, 152.2), (97, 152.2), (85, 164.2), (97, 164.2))
    lot = Lot(1, frame, frame.part(), 0.5)
    outline = COURTYARDS.outline(world.ask, lot)
    assert outline.area > frame.part().area + 25
    neighbour = world.ask.standing(Plot)[0]
    assert outline.intersection(neighbour.geom).area < 0.1


def test_a_plot_takes_in_no_scrap_wider_than_fill() -> None:
    world = new_world()
    make_street(world, (20, 150), (220, 150))
    square_plot(world, 110, 152.2, road=1)
    frame = Frame((85, 152.2), (97, 152.2), (85, 164.2), (97, 164.2))
    lot = Lot(1, frame, frame.part(), 0.5)
    outline = COURTYARDS.outline(world.ask, lot)
    # It may take in the strip between its front and the room kept along the street, and no more.
    assert outline.bounds[2] == pytest.approx(97, abs=0.1)
    assert outline.area < frame.part().area + 0.25 * 12


def test_a_plot_is_split_from_its_front_to_its_back() -> None:
    world = new_world()
    plot = square_plot(world, 100, 152, size=16)
    (left_frame, left), (right_frame, right) = COURTYARDS.halves(plot)
    assert left.area == pytest.approx(128, abs=1) and right.area == pytest.approx(128, abs=1)
    assert left.bounds[2] == pytest.approx(108) and right.bounds[0] == pytest.approx(108)
    assert left_frame.width == pytest.approx(8) and right_frame.depth == pytest.approx(16)


# ---- The house


def test_the_house_is_built_round_a_court() -> None:
    world = new_world()
    plot = square_plot(world, 100, 152, size=12)
    walls = HOUSE.outline(plot, 100, np.random.default_rng(3))
    assert isinstance(walls, Polygon)
    assert len(walls.interiors) == 1
    court = Polygon(walls.interiors[0])
    assert 0.17 * 140 * 0.5 < court.area < 0.34 * 144
    assert plot.geom.contains(walls)
    # The wings round it are as deep as `wing`.
    assert Polygon(walls.exterior).buffer(-HOUSE.wing + 0.01).contains(court)


def test_a_house_too_small_for_its_wings_has_no_court() -> None:
    world = new_world()
    plot = square_plot(world, 100, 152, size=6.5)
    walls = HOUSE.outline(plot, 100, np.random.default_rng(3))
    assert isinstance(walls, Polygon) and not walls.interiors


def test_its_door_is_on_the_street_and_faces_no_door_across_the_way() -> None:
    world = new_world()
    make_street(world, (20, 150), (220, 150))
    across = square_plot(world, 100, 136, size=12, road=1)
    with act(world) as tx:
        tx.add(
            Building,
            geom=box(100, 136, 112, 148),
            plot=across.id,
            material="earth",
            use="house",
            floors=1,
            door=(106.0, 148.0),
        )
    plot = square_plot(world, 100, 152, size=12, road=1)
    door = HOUSE.door(world.ask, plot, plot.geom)
    assert door is not None
    assert door[1] == pytest.approx(152)
    assert abs(door[0] - 106) >= HOUSE.doors - 1e-6


def test_a_speck_that_mending_left_inside_another_piece_is_taken_into_it() -> None:
    """Medina seed 2, 1550: the ground round a plot had a speck of 0.02 m2 inside it, and the next overlay
    failed with "side location conflict". An outline that is invalid so is mended."""
    # Mending keeps the pieces of a collection apart, and they may overlap.
    nested = GeometryCollection([box(0, 0, 40, 40), box(20, 20, 20.2, 20.2), LineString([(0, 0), (50, 50)])])
    taken = on_grid(nested)
    assert taken.is_valid
    assert len(shapely.get_parts(taken)) == 1
    assert taken.area == pytest.approx(1600)
    speck = MultiPolygon([box(0, 0, 40, 40), box(20, 20, 20.2, 20.2)])
    assert not speck.is_valid
    assert mended(speck).is_valid
    assert mended(box(0, 0, 1, 1)) == box(0, 0, 1, 1)
