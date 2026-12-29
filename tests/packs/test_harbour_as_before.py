"""The coasts are those of the old generator, to the last bit; and silt raises the bed as it did.

**This file goes in phase 9, with `rivertown/`.** As `test_river_as_before.py`, it may import it. With it goes
what the site keeps only to be equal: its two streams, and the cells of drawn land that lie in the water.
"""

from pathlib import Path
from typing import Any

import numpy as np
import pytest

from packs.sites.harbour import Coast, Silt, Silting, dry_coast, green_coast
from rivertown import land as old_land
from rivertown import scenario
from townkit.author import Clock, Landing, MapSize

SCENARIOS = Path(__file__).parents[2] / "scenarios"
SITES = {"harbour": green_coast, "medina-harbour": dry_coast}

QUICK = [("harbour", 1), ("medina-harbour", 2)]
ALL = [(name, seed) for name in SITES for seed in range(1, 9)]

MAPS = {
    "water": "water_mask",
    "wet": "flood",
    "rock": "rock",
    "wood": "wood",
    "roughness": "rough",
    "slope": "sl",
    "cost": "base_cost",
}


def old_and_new(name: str, seed: int) -> tuple[Any, Coast, Any]:
    given: dict[str, Any] = scenario.load(str(SCENARIOS / f"{name}.toml"))
    make_old: Any = old_land.make  # The old code has no types.
    site = SITES[name]()
    return make_old(given, seed), site, site.make(seed, MapSize(**given["map"]))


def assert_same_land(name: str, seed: int) -> None:
    old, site, land = old_and_new(name, seed)
    ground = land.ground
    for new_name, old_name in MAPS.items():
        assert np.array_equal(getattr(ground, new_name), getattr(old, old_name)), new_name
    for new_haul, old_haul in zip(ground.hauls, old.haul, strict=True):
        assert np.array_equal(new_haul, old_haul)
    on_land = old.h > 0
    assert np.array_equal(np.where(on_land, ground.elevation, 0), old.h)
    # Under the water, the bed is the old `level`, below the shore at 1 m.
    under = ground.water & ~on_land
    assert np.array_equal(ground.elevation[under], 1 + np.minimum(old.level[under], 0))
    assert ground.water_outline.equals(old.water_poly)
    assert ground.water_outline.symmetric_difference(old.water_poly).area == 0

    [landing] = ground.features_of(Landing)
    assert landing.place == tuple(old.landing)
    assert landing.inland == tuple(old.landing_in)
    assert land.start == tuple(old.start)
    assert (site.climate, site.water_name) == (old.climate, old.water)


@pytest.mark.parametrize(("name", "seed"), QUICK)
def test_the_coast_is_the_same(name: str, seed: int) -> None:
    assert_same_land(name, seed)


@pytest.mark.full
@pytest.mark.parametrize(("name", "seed"), ALL)
def test_every_coast_is_the_same(name: str, seed: int) -> None:
    assert_same_land(name, seed)


@pytest.mark.full
@pytest.mark.parametrize("seed", [1, 3])
def test_silt_raises_the_bed_as_it_did(seed: int) -> None:
    """Over 160 years the shore is the same but for a few square metres. The old one drew the whole sea anew
    each time, and this one keeps what was water already."""
    old, _, land = old_and_new("harbour", seed)
    old.silt(1000, 5.0, 150, maker="", cause="", title="", stranded="", note="", part="")
    silting = Silting()
    state = Silt(will=True, metres=5.0, years=150)
    state.began = 1000
    ground = land.ground
    for turn in range(1, 9):
        old.turn(1000 + 20 * turn)
        clock = Clock(first=1000, last=1200, step=20, turns=turn)
        for change in silting.step(state, ground, clock, np.random.default_rng(1)):
            ground = change.after
        assert old.water_poly.symmetric_difference(ground.water_outline).area < 300
        assert (old.water_mask != ground.water).sum() <= 10
    assert old.water_poly.area < land.ground.water_outline.area - 50_000
