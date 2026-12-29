"""The oasis: that each seed gives a land one can use, and that its parts do what they say."""

from functools import cache

import numpy as np
import pytest
import shapely
from shapely import LineString, MultiPolygon, Point, box

from packs.lands import CHANNEL
from packs.sites.oasis import (
    SIDES,
    Channel,
    Channels,
    Garden,
    Oasis,
    Outlet,
    Plain,
    SandComes,
    Side,
    Upstream,
    Wadi,
    WaterWeakens,
    cut_at,
    frame_of,
    oasis,
    outline_of,
)
from townkit.author import (
    FLOW,
    Clock,
    Effect,
    Feature,
    Flow,
    Ground,
    GroundChange,
    Harm,
    Layer,
    MapSize,
    Numbers,
    Places,
    Sight,
    cell_centres,
)
from townkit.common.fields import Water
from townkit.ground.site import Land
from townkit.kernel.views import View

LARGE = MapSize(width=1500, height=1100, cell=5)
COARSE = MapSize(width=1500, height=1100, cell=20)
"""As large as the large one, and made in a tenth of the time."""


@cache
def land_of(seed: int) -> Land:
    return oasis().make(seed, LARGE)


@pytest.mark.parametrize("seed", range(1, 9))
def test_every_seed_gives_a_land(seed: int) -> None:
    land = land_of(seed)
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


# ---- The channels


@pytest.mark.parametrize("seed", range(1, 9))
def test_every_seed_has_channels_that_are_flows(seed: int) -> None:
    ground = land_of(seed).ground
    assert set(ground.provides) == {FLOW, CHANNEL}
    channels = ground.features_of(Channel)
    assert len(channels) == len(ground.features_of(Flow))
    for outlet in ground.features_of(Outlet):
        own = [channel for channel in channels if channel.outlet == outlet.place]
        assert 2 <= len(own) <= 4
        assert sum(channel.flow for channel in own) == pytest.approx(outlet.flow)
    for channel in channels:
        # It ends at a wadi, it does not run in one.
        assert not ground.wet[ground.cells_along(channel.line)].any()
        assert ground.outline.buffer(Channels().step + 1).covers(Point(channel.tail))


def test_a_site_says_it_has_channels_before_there_is_a_ground() -> None:
    assert oasis().has(CHANNEL)
    assert oasis().has(FLOW)


TILTED = MapSize(width=600, height=800, cell=5)


def tilted_plain(features: tuple[Feature, ...] = ()) -> Ground:
    """Level from west to east, and falling 1 m in 100 to the south."""
    _, souths = cell_centres(TILTED.rows, TILTED.columns, TILTED.cell)
    elevation = 10 - souths / 100
    return Ground(
        cell=TILTED.cell,
        elevation=elevation,
        water=np.zeros(elevation.shape, bool),
        water_outline=MultiPolygon(),
        wet=np.zeros(elevation.shape, bool),
        rock=np.zeros(elevation.shape, int),
        roughness=np.ones(elevation.shape),
        wood=np.full(elevation.shape, -1.0),
        layers=(Layer("silt", {"clay": 1.0}),),
        water_level=-5,
        features=features,
    )


DOWN = LineString([(300, 50), (300, 790)])


def test_a_channel_waters_as_much_as_its_flow_keeps_from_its_outlet_down() -> None:
    channels = Channels(reach=50)
    [(tail, watered)] = channels.watered(tilted_plain(), [(DOWN, 5.0)])
    hectares = watered.sum() * TILTED.cell**2 / 10_000
    assert hectares == pytest.approx(5.0 * channels.keeps, abs=0.05)
    # 100 m wide, for the ground on both sides lies below the water banked up in it. A half round above the
    # outlet is watered first, as gardens lie over the last stretch of a qanat too.
    above = np.pi * 50**2 / 2
    assert tail == pytest.approx((5.0 * channels.keeps * 10_000 - above) / 100, abs=10)
    rows, _ = np.nonzero(watered)
    assert rows.min() * TILTED.cell <= 55
    [(less, _)] = channels.watered(tilted_plain(), [(DOWN, 2.5)])
    assert less == pytest.approx((2.5 * channels.keeps * 10_000 - above) / 100, abs=10)


def test_water_does_not_run_uphill_to_a_garden() -> None:
    across = LineString([(10, 400), (590, 400)])
    [(_, watered)] = Channels(reach=60, head=0.2).watered(tilted_plain(), [(across, 3.0)])
    rows, _ = np.nonzero(watered)
    # The ground rises 1 m in 100 to the north, so the water reaches 20 m up and the full reach down.
    assert rows.min() * TILTED.cell >= 400 - 25
    assert rows.max() * TILTED.cell >= 400 + 50


def test_a_place_is_weighed_by_how_near_the_top_of_the_water_it_is() -> None:
    channel = Channel(line=LineString([(300, 50), (300, 500)]), flow=4.0)
    ground = tilted_plain((channel,))
    places = Places([(300, 50), (300, 300), (300, 500), (340, 300), (590, 790)])
    upstream = Upstream().at(Sight(Upstream(), ground, NO_VIEWS), places)
    assert upstream[0] == pytest.approx(1)
    assert upstream[0] > upstream[1] > upstream[2] > upstream[4]
    assert upstream[3] < upstream[1]
    # A channel is water, as a river is: the field of every town reads every flow.
    water = Water().at(Sight(Water(), ground, NO_VIEWS), places)
    assert water[:3] == pytest.approx(1)
    assert water[3] == pytest.approx(np.exp(-40 / Water().reach))
    # The tail of a channel is below its outlet, as below a town on a river.
    assert (ground.metres_below((300, 50), [(300, 500), (320, 450)]) >= 390).all()


class NoViews:
    def view[Answer](self, view: View[Answer], /) -> Answer:
        raise AssertionError("these fields read no views")


NO_VIEWS = NoViews()


# ---- The gardens


@pytest.mark.parametrize("seed", range(1, 4))
def test_the_gardens_are_what_the_water_keeps(seed: int) -> None:
    ground = land_of(seed).ground
    channels = ground.features_of(Channel)
    keeps = Channels().keeps
    hectares = [channel.garden.area / 10_000 for channel in channels]
    # As much as its flow keeps, or less if it ends at a wadi, a rise or the edge of the map with water left.
    assert all(area <= channel.flow * keeps * 1.03 for area, channel in zip(hectares, channels, strict=True))
    assert 0.3 * sum(channel.flow for channel in channels) * keeps < sum(hectares)
    gardens = [channel.garden for channel in channels]
    for number, one in enumerate(gardens):
        for other in gardens[number + 1 :]:
            assert one.intersection(other).area < 50
    assert not ground.wet[ground.cells_in(shapely.union_all(gardens))].any()


def test_gardens_are_weighed_as_ground_one_would_not_build_on() -> None:
    garden = MultiPolygon([box(280, 50, 320, 300)])
    channel = Channel(line=LineString([(300, 50), (300, 300)]), flow=1.0, garden=garden)
    ground = tilted_plain((channel,))
    places = Places([(300, 100), (320 + Garden().reach, 100), (500, 600)])
    near = Garden().at(Sight(Garden(), ground, NO_VIEWS), places)
    assert near == pytest.approx([1, np.exp(-1), 0], abs=1e-6)


def test_marked_cells_become_one_shape() -> None:
    marks = np.zeros((10, 10), bool)
    marks[2:5, 3:7] = True
    marks[5:8, 3:4] = True
    shape = outline_of(marks, 5)
    assert shape.area == pytest.approx((12 + 3) * 25, rel=0.05)
    assert len(shape.geoms) == 1


# ---- What nature does


def watered_plain(flow: float = 4.0) -> Ground:
    """The tilted plain with an outlet near the north edge, and a channel south from it, with its gardens."""
    outlet = Outlet((300.0, 50.0), flow)
    [(tail, marks)] = Channels(reach=50).watered(tilted_plain(), [(DOWN, flow)])
    channel = Channel(line=cut_at(DOWN, tail), flow=flow, garden=outline_of(marks, TILTED.cell))
    return tilted_plain((outlet, channel))


def turn_of(year: int, step: int = 5) -> Clock:
    clock = Clock(first=year - step, last=year + 100, step=step)
    return clock.next()


def test_when_the_water_weakens_the_lowest_gardens_die_first() -> None:
    ground = watered_plain()
    [before] = ground.features_of(Channel)
    process = WaterWeakens(notice=0)
    state = process.begin(ground, np.random.default_rng(1))
    state.until[(300.0, 50.0)] = 1100.0
    [change] = process.step(state, ground, turn_of(1050), np.random.default_rng(1))
    assert isinstance(change, GroundChange)
    assert change.area.is_empty
    share = (1 - process.fall) ** 5
    [outlet] = change.after.features_of(Outlet)
    [after] = change.after.features_of(Channel)
    assert outlet.flow == pytest.approx(4.0 * share)
    assert after.flow == pytest.approx(4.0 * share)
    assert after.garden.area == pytest.approx(before.garden.area * share, rel=0.02)
    assert after.garden.difference(before.garden).area < 1
    # What is left is the top of the gardens, and the tail moved up.
    assert after.garden.bounds[3] < before.garden.bounds[3] - 5
    assert after.garden.bounds[1] == pytest.approx(before.garden.bounds[1])
    assert after.line.length < before.line.length
    assert (change.after.elevation == ground.elevation).all()


def test_the_gardens_shrink_only_when_the_fall_is_noticed() -> None:
    ground = watered_plain()
    process = WaterWeakens(fall=0.012, notice=0.15)
    state = process.begin(ground, np.random.default_rng(1))
    state.until[(300.0, 50.0)] = 1030.0
    # Some 6 % less in each turn: not yet at 11 %, and at 17 %.
    assert not process.step(state, ground, turn_of(1005), np.random.default_rng(1))
    assert not process.step(state, ground, turn_of(1010), np.random.default_rng(2))
    assert process.step(state, ground, turn_of(1015), np.random.default_rng(3))


def test_water_does_not_weaken_where_it_has_not_begun_to() -> None:
    ground = watered_plain()
    process = WaterWeakens(begins=0)
    state = process.begin(ground, np.random.default_rng(1))
    assert not process.step(state, ground, turn_of(1050), np.random.default_rng(1))
    assert not state.until


def test_sand_lies_where_no_garden_holds_it() -> None:
    ground = watered_plain()
    process = SandComes(each_year=1, first=800, size=(150.0, 150.0))
    state = process.begin(ground, np.random.default_rng(1))
    # The plain falls to the south, so the sand comes from there or from a side.
    assert state.side in ("south", "east", "west")
    effects: list[Effect] = []
    for number in range(20):
        effects = process.step(state, ground, turn_of(1000 + 5 * number), np.random.default_rng(number))
        if effects:
            break
    [moved, harm] = effects
    assert isinstance(moved, GroundChange) and isinstance(harm, Harm)
    raised = moved.after.elevation > ground.elevation
    assert raised.any()
    [channel] = ground.features_of(Channel)
    held = ground.cells_in(channel.garden.buffer(process.held - TILTED.cell))
    assert not (raised & held).any()
    assert moved.after.elevation[raised].max() == pytest.approx(
        ground.elevation[raised].max() + process.depth
    )
    assert set(np.unique(harm.force[raised])) == {process.buries}
    assert not harm.force[~raised].any()
    assert moved.after.features == ground.features
