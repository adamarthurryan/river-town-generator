"""The oasis: that each seed gives a land one can use, and that its parts do what they say."""

import numpy as np
import pytest
from shapely import Point

from packs.sites.oasis import SIDES, Oasis, Outlet, Plain, Side, Wadi, frame_of, oasis
from townkit.author import Ground, MapSize, Numbers

LARGE = MapSize(width=1500, height=1100, cell=5)
COARSE = MapSize(width=1500, height=1100, cell=20)
"""As large as the large one, and made in a tenth of the time."""


@pytest.mark.parametrize("seed", range(1, 9))
def test_every_seed_gives_a_land(seed: int) -> None:
    land = oasis().make(seed, LARGE)
    ground = land.ground

    outlets = ground.features_of(Outlet)
    assert 1 <= len(outlets) <= 2
    assert land.start == max(outlets, key=lambda one: one.flow).place
    assert not ground.water.any()
    assert ground.wood.max() <= 0
    assert ground.elevation.min() == 0
    assert len(land.ways_in) >= 2
    for outlet in outlets:
        assert not ground.is_wet(outlet.place)
        assert 6 <= outlet.flow <= 18


@pytest.mark.parametrize("side", SIDES)
def test_the_plain_falls_away_from_the_higher_ground(side: Side) -> None:
    # Without its low ridges, which are as high as the plain falls in some hundred metres.
    site = Oasis(name="test", climate="dry", high_side=side, plain=Plain(ridges=0), wadi=Wadi(odds=0))
    ground = site.make_ground(3, COARSE)
    frame = frame_of(side, COARSE)
    # By bands of 100 m from the high edge: the higher ground, and then a plain that falls.
    bands = [(frame.down >= at) & (frame.down < at + 100) for at in (0, 400, 600, 800, 1000)]
    heights = [float(np.median(ground.elevation[band])) for band in bands if band.any()]
    assert heights == sorted(heights, reverse=True)
    assert heights[0] - heights[1] > 15


def test_an_outlet_lies_below_the_foot_and_away_from_the_wadi() -> None:
    for seed in range(1, 9):
        ground = Oasis(name="test", climate="dry").make_ground(seed, COARSE)
        for outlet in ground.features_of(Outlet):
            assert ground.slope_at(outlet.place) < 0.05
            if ground.wet.any():
                wet = wet_places(ground)
                assert np.hypot(*(wet - outlet.place).T).min() > 100


def test_a_wadi_lies_lower_than_the_plain_beside_it() -> None:
    seeds = [seed for seed in range(1, 9) if oasis().make_ground(seed, COARSE).wet.any()]
    assert 2 <= len(seeds) <= 7
    ground = oasis().make_ground(seeds[0], COARSE)
    near = ground.cells_in(Point(wet_places(ground)[0]).buffer(80))
    assert ground.elevation[near & ground.wet].mean() < ground.elevation[near & ~ground.wet].mean() - 0.5


def test_the_same_seed_gives_the_same_land() -> None:
    one, other = (oasis().make_ground(5, COARSE) for _ in range(2))
    assert (one.elevation == other.elevation).all()
    assert one.features == other.features


def wet_places(ground: Ground) -> Numbers:
    rows, columns = np.nonzero(ground.wet)
    return ground.places_of((rows, columns))
