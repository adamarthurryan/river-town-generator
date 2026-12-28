"""The two river valleys: that each seed gives a land one can use, and that its parts do what they say."""

import numpy as np
import pytest
from shapely import LineString, Point

from packs.sites.river import DRY_ROCK, RiverValley, Rock, dry_valley, green_valley
from townkit.author import CROSSING, FLOW, Bluff, Crossing, Flow, Ground, MapSize
from townkit.ground.site import reached_regions

LARGE = MapSize(width=1500, height=1100, cell=5)
SMALL = MapSize(width=1100, height=800, cell=4)
COARSE = MapSize(width=1500, height=1100, cell=20)
"""As large as the large one, and made in a tenth of the time."""


def ground_of(seed: int, *, river_shift: float = 0, rock_rises_towards: float | None = None) -> Ground:
    site = green_valley(river_shift=river_shift, rock_rises_towards=rock_rises_towards)
    return site.make_ground(seed, COARSE)


def test_what_a_pack_can_ask_before_there_is_a_ground() -> None:
    assert green_valley().has(FLOW)
    assert dry_valley().has(CROSSING)
    assert (green_valley().climate, dry_valley().climate) == ("green", "dry")


@pytest.mark.parametrize("seed", range(1, 9))
@pytest.mark.parametrize(("site", "size"), [(green_valley(), LARGE), (dry_valley(), SMALL)], ids=str)
def test_every_seed_gives_a_land(site: RiverValley, size: MapSize, seed: int) -> None:
    land = site.make(seed, size)
    ground = land.ground

    [ford] = ground.features_of(Crossing)
    [river] = ground.features_of(Flow)
    assert land.start == ford.place
    assert ground.water[ground.cell_at(ford.place)]
    assert river.line.distance(Point(ford.place)) < 1e-6
    # From edge to edge, so that it parts the map in two. The ford joins them.
    assert not ground.outline.contains(Point(river.line.coords[0]))
    assert not ground.outline.contains(Point(river.line.coords[-1]))
    assert len(reached_regions(ground, land.start)) == 2

    assert 4 <= len(land.ways_in) <= 6
    assert {int(ground.regions[ground.cell_at(way.place)]) for way in land.ways_in} == {1, 2}
    assert ground.elevation[ground.wet].max() < site.flood_height
    assert set(np.unique(ground.rock)) == {0, 1, 2}


def test_the_river_moves_and_the_hills_stay() -> None:
    before = ground_of(3)
    after = ground_of(3, river_shift=170)
    [old_river] = before.features_of(Flow)
    [new_river] = after.features_of(Flow)
    # On this map it runs from north to south, and so it moves to the east.
    moved = np.subtract(new_river.line.coords, old_river.line.coords)
    np.testing.assert_allclose(moved[:, 0], 170 if spans_south(old_river.line) else 0, atol=1e-9)
    np.testing.assert_allclose(moved[:, 1], 0 if spans_south(old_river.line) else 170, atol=1e-9)
    assert (after.roughness == before.roughness).all()
    far = (before.distance_to_water > 600) & (after.distance_to_water > 600)
    assert np.abs(after.elevation - before.elevation)[far].max() < 2


def spans_south(line: LineString) -> bool:
    west, north, east, south = line.bounds
    return south - north > east - west


def test_the_rock_rises_towards_a_point_of_the_compass_and_nothing_else_changes() -> None:
    drawn = ground_of(3)
    set_by_hand = ground_of(3, rock_rises_towards=90)
    for name in ("elevation", "water", "wet", "wood", "roughness"):
        assert (getattr(drawn, name) == getattr(set_by_hand, name)).all(), name
    # Where the lower rock rises to the east, it comes to the surface there on higher ground than in the west.
    flat = np.full((COARSE.rows, COARSE.columns), 13.0)
    rock = Rock().draw(np.random.default_rng(0), COARSE, flat, rises_towards=90)
    assert (rock[:, 0] == 1).all()
    assert (rock[:, -1] == 0).all()
    north = Rock().draw(np.random.default_rng(0), COARSE, flat, rises_towards=0)
    assert (north[0] == 0).all()
    assert (north[-1] == 1).all()


def test_the_bluff_stands_out_beside_the_river() -> None:
    for seed in range(1, 9):
        ground = ground_of(seed)
        [bluff] = ground.features_of(Bluff)
        [river] = ground.features_of(Flow)
        assert 100 < river.line.distance(Point(bluff.place)) <= 210
        assert ground.elevation_at(bluff.place) > 15


def test_each_layer_but_the_last_has_a_top() -> None:
    with pytest.raises(ValueError, match="3 layers need 2 tops, not 1"):
        Rock(layers=DRY_ROCK, tops=(13,))
