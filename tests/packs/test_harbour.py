"""The two coasts: that each seed gives a land one can use, and that the sea does what it says there."""

import numpy as np
import pytest
from shapely import Point

from packs.sites.harbour import Coast, Inroad, SeaTakesLand, Silt, Silting, dry_coast, green_coast
from townkit.author import (
    LANDING,
    SHORE,
    WATERWAY,
    Clock,
    Ground,
    GroundChange,
    Landing,
    MapSize,
    Process,
    Shore,
)

LARGE = MapSize(width=1500, height=1100, cell=5)
SMALL = MapSize(width=1100, height=800, cell=4)
COARSE = MapSize(width=1500, height=1100, cell=10)
"""As large as the large one, and made in less time."""


def test_what_a_pack_can_ask_before_there_is_a_ground() -> None:
    assert green_coast().has(SHORE)
    assert dry_coast().has(LANDING)
    assert green_coast().has(WATERWAY)
    assert [process.name for process in green_coast().processes] == ["silting", "sea_takes_land", "storm"]


@pytest.mark.parametrize("seed", range(1, 9))
@pytest.mark.parametrize(("site", "size"), [(green_coast(), LARGE), (dry_coast(), SMALL)], ids=str)
def test_every_seed_gives_a_land(site: Coast, size: MapSize, seed: int) -> None:
    land = site.make(seed, size)
    ground = land.ground
    [landing] = ground.features_of(Landing)
    [shore] = ground.features_of(Shore)
    assert ground.shoreline(shore).distance(Point(landing.place)) < 1e-6
    # The town starts on dry ground, a few steps up from the landing.
    assert not ground.water[ground.cell_at(land.start)]
    assert np.hypot(land.start[0] - landing.place[0], land.start[1] - landing.place[1]) == pytest.approx(9)
    assert ground.water[
        ground.cell_at((landing.place[0] - 12 * landing.inland[0], landing.place[1] - 12 * landing.inland[1]))
    ]
    by = [way.by for way in land.ways_in]
    assert by.count("water") == 2
    assert 3 <= by.count("land") <= 4
    # One sea, and one piece of land.
    assert len(ground.water_outline.geoms) == 1
    assert ground.regions.max() == 1
    # The bed falls away from the shore.
    assert ground.elevation[ground.water].min() < ground.water_level - 3


def coarse_ground(seed: int = 1) -> Ground:
    return green_coast().make(seed, COARSE).ground


def run(process: Process[Ground], state: object, ground: Ground, years: int) -> list[GroundChange]:
    """All it does over so many years, in turns of 5, and what the ground is after each change."""
    clock = Clock(first=1000, last=1000 + years, step=5)
    rng = np.random.default_rng(7)
    changes: list[GroundChange] = []
    while True:
        for change in process.step(state, ground, clock, rng):
            assert isinstance(change, GroundChange)
            assert change.before is ground
            changes.append(change)
            ground = change.after
        if clock.now == clock.last:
            return changes
        clock = clock.next()


def test_silt_makes_marsh_that_dries_and_the_landing_follows_the_shore() -> None:
    ground = coarse_ground()
    silting = Silting(each_year=1.0)
    state = Silt(will=True, metres=5.0, years=150)
    changes = run(silting, state, ground, 300)
    gained = [change for change in changes if not change.gained.is_empty]
    assert 5 <= len(gained) <= 8
    assert state.began == 1005
    first = gained[0]
    point = first.gained.representative_point()
    inside = (point.x, point.y)
    assert first.after.is_wet(inside)
    after = changes[-1].after
    # Sixty years on, what came up first is dry.
    assert not after.is_wet(inside)
    assert after.water.sum() < ground.water.sum()
    [before], [now] = ground.features_of(Landing), after.features_of(Landing)
    assert now.place != before.place
    assert after.water_outline.boundary.distance(Point(now.place)) < 1e-6
    # The bed under the water rose too.
    still = after.water & ground.water
    assert (after.elevation[still] >= ground.elevation[still]).all()
    assert (after.elevation[still] > ground.elevation[still]).any()


def test_a_bay_that_will_not_silt_never_does() -> None:
    assert run(Silting(each_year=1.0), Silt(will=False, metres=5.0, years=150), coarse_ground(), 200) == []


def test_silt_waits_for_its_years() -> None:
    state = Silt(will=True, metres=5.0, years=150)
    run(Silting(each_year=1.0, earliest=1100), state, coarse_ground(), 150)
    assert state.began == 1100


def test_the_sea_takes_a_strip_of_shore_once() -> None:
    ground = coarse_ground()
    taking = SeaTakesLand(each_year=1.0)
    changes = run(taking, Inroad(will=True), ground, 100)
    [change] = changes
    assert 2000 < change.lost.area < 280 * 65
    assert change.gained.is_empty
    assert ground.outline.buffer(-taking.rim + 0.01).covers(change.area)
    assert run(taking, Inroad(will=False), ground, 100) == []
    assert len(run(SeaTakesLand(each_year=1.0, most=3), Inroad(will=True), ground, 100)) == 3
