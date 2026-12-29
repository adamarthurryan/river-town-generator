"""The river valleys are those of the old generator, to the last bit.

**This file goes in phase 9, with `rivertown/`.** It is the only one of the new tests that may import it. With
it goes what the site keeps only to be equal: its three streams, and the width of the river in
`distance_and_width`.
"""

from pathlib import Path
from typing import Any

import numpy as np
import pytest

from packs.sites.river import RiverValley, dry_valley, green_valley
from rivertown import land as old_land
from rivertown import scenario
from townkit.author import Bluff, Crossing, Flow, MapSize

SCENARIOS = Path(__file__).parents[2] / "scenarios"
SITES = {"rivertown": green_valley, "medina": dry_valley}

type Options = tuple[float, float | None]
"""What `--river` and `--tilt` are set to."""
PLAIN: Options = (0, None)
OPTIONS: list[Options] = [PLAIN, (170, None), (-120, None), (0, 90), (0, 0), (60, 215)]

QUICK: list[tuple[str, int, Options]] = [
    ("rivertown", 1, PLAIN),
    ("rivertown", 2, (170, 90)),
    ("medina", 3, (-120, None)),
]
ALL = [(name, seed, options) for name in SITES for seed in range(1, 9) for options in OPTIONS]

MAPS = {
    "elevation": "h",
    "water": "water_mask",
    "wet": "flood",
    "rock": "rock",
    "wood": "wood",
    "roughness": "rough",
    "slope": "sl",
    "cost": "base_cost",
}


def assert_same_land(name: str, seed: int, options: Options) -> None:
    river_shift, rises_towards = options
    given: dict[str, Any] = scenario.load(str(SCENARIOS / f"{name}.toml"))
    make_old: Any = old_land.make  # The old code has no types.
    old = make_old(given, seed, river_shift, rises_towards)
    site: RiverValley = SITES[name](river_shift=river_shift, rock_rises_towards=rises_towards)
    land = site.make(seed, MapSize(**given["map"]))
    ground = land.ground

    for new_name, old_name in MAPS.items():
        assert np.array_equal(getattr(ground, new_name), getattr(old, old_name)), new_name
    assert len(ground.hauls) == len(old.haul)
    for new_haul, old_haul in zip(ground.hauls, old.haul, strict=True):
        assert np.array_equal(new_haul, old_haul)
    layers = [{"id": layer.name, **layer.gives} for layer in ground.layers]
    assert layers == [{key: value for key, value in one.items() if key != "top"} for one in old.layers]

    [outline] = ground.water_outline.geoms
    assert outline.equals_exact(old.water_poly, 0)
    [ford] = ground.features_of(Crossing)
    assert ford.place == tuple(old.ford)
    assert ford.across == tuple(old.ford_n)
    assert ford.width == old.ford_w
    assert ford.wait / ford.width == old.wait
    assert ford.area.equals_exact(old.crossing, 1e-9)
    assert land.start == tuple(old.start)

    [flow] = ground.features_of(Flow)
    old_line = old.river if old.flow == 1 else old.river.reverse()
    assert flow.line.equals_exact(old_line, 0)
    [bluff] = ground.features_of(Bluff)
    assert bluff.place == tuple(old.bluff)
    assert (site.climate, site.water_name) == (old.climate, old.water)


@pytest.mark.parametrize(("name", "seed", "options"), QUICK)
def test_the_land_is_the_same(name: str, seed: int, options: Options) -> None:
    assert_same_land(name, seed, options)


@pytest.mark.full
@pytest.mark.parametrize(("name", "seed", "options"), ALL)
def test_every_land_is_the_same(name: str, seed: int, options: Options) -> None:
    assert_same_land(name, seed, options)
