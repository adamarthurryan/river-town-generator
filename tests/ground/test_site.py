"""The contract of a site: what it says before there is a ground, what it makes, and what is refused."""

from dataclasses import replace
from typing import Any

import numpy as np
import pytest
from shapely import Point, box

from tests.ground.hand_made_sites import SMALL, Island, Valley, island, valley
from townkit.ground.features import CROSSING, FLOW, SHORE, Bluff, Crossing
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.ground.site import WATERWAY, MapSize, Site, WayIn, WaysByLand, reached_regions
from townkit.kernel.capabilities import Contract, check_contracts
from townkit.kernel.chance import Chance
from townkit.kernel.params import parameters_of

NAMES: dict[str, Any] = {"name": "planted", "climate": "green", "water_name": "the stream"}


def refused(site: Site, match: str, size: MapSize = SMALL) -> None:
    with pytest.raises(ValueError, match=match):
        site.make(3, size)


# ---- Before there is a ground


def test_it_says_what_it_has_before_a_ground_is_made() -> None:
    assert valley().has(FLOW)
    assert not island().has(FLOW)
    assert island().has(SHORE)


def test_what_others_need_is_held_against_it() -> None:
    needs = Contract("the field 'downstream'", requires=[FLOW])
    check_contracts([valley().contract, needs])
    with pytest.raises(LookupError, match=r"'way.water' by the site 'island'"):
        check_contracts([island().contract, needs])


def test_its_numbers_are_parameters() -> None:
    assert [one.name for one in parameters_of(Valley)] == ["north_bank", "south_bank", "ford_wait"]
    wider = Valley(**NAMES, south_bank=70)
    assert wider.make(1, SMALL).ground.features_of(Crossing)[0].width == 48


@pytest.mark.parametrize(
    ("given", "match"),
    [
        ({"name": " "}, "Valley needs a name"),
        ({"climate": "gren"}, "the site 'planted': the climate 'gren' is not known. Did you mean 'green'"),
        ({"south_bnak": 50}, "Did you mean 'south_bank'"),
        ({"provides": ()}, "the parameter 'provides' is not known"),
    ],
)
def test_a_wrong_description_is_refused(given: dict[str, Any], match: str) -> None:
    with pytest.raises((TypeError, ValueError), match=match):
        Valley(**(NAMES | given))


def test_a_promise_in_quotes_is_refused() -> None:
    class Quoted(Valley):
        provides: Any = ("feature.flow",)

    with pytest.raises(TypeError, match="'feature.flow' is not a capability"):
        Quoted(**NAMES)


def test_a_site_without_a_start_cannot_be_made() -> None:
    class Unfinished(Site):
        def make_ground(self, seed: int, size: MapSize) -> Ground:
            raise NotImplementedError

    unfinished: Any = Unfinished
    with pytest.raises(TypeError, match=r"abstract method '?start"):
        unfinished(name="unfinished", climate="dry")


def test_a_map_is_whole_cells() -> None:
    assert (SMALL.rows, SMALL.columns) == (30, 42)
    for faulty in ({"width": 421.0}, {"height": 0.0}, {"cell": 0.0}, {"cell": -10.0}):
        with pytest.raises(ValueError, match="whole cells"):
            replace(SMALL, **faulty)


# ---- What it makes


def test_a_valley_has_ways_in_on_both_banks() -> None:
    land = valley().make(3, SMALL)
    souths = [way.place[1] for way in land.ways_in]
    assert {way.by for way in land.ways_in} == {"land"}
    assert min(souths) < 22
    assert max(souths) > 48
    assert land.ground.provides == (CROSSING, FLOW)


def test_an_island_is_reached_by_water_only() -> None:
    land = island().make(3, SMALL)
    assert land.ways_in == (WayIn((210, 292), "water"),)
    assert land.ground.distance_to_water[land.ground.cell_at(land.start)] > 0


def test_the_same_seed_gives_the_same_land_and_another_seed_another() -> None:
    first, again, other = (valley().make(seed, SMALL) for seed in (3, 3, 4))
    assert np.array_equal(first.ground.roughness, again.ground.roughness)
    assert first.ways_in == again.ways_in
    assert not np.array_equal(first.ground.roughness, other.ground.roughness)


def test_draws_are_named_by_class_and_purpose_and_start_anew() -> None:
    site = valley()
    drawn = site.rng(3, "hills").random()
    assert site.rng(3, "hills").random() == drawn
    assert Valley(name="other", climate="dry", water_name="the wadi").rng(3, "hills").random() == drawn
    assert island().rng(3, "hills").random() != drawn
    assert Chance(3).rng("the site Valley", "hills").random() == drawn


# ---- Ways in by land


def test_ways_by_land_keep_apart_and_off_the_water() -> None:
    land = valley().make(3, SMALL)
    places = [Point(way.place) for way in land.ways_in]
    assert len(places) > 2
    assert min(a.distance(b) for a in places for b in places if a is not b) > 150
    cells = land.ground.cells_at([way.place for way in land.ways_in])
    assert land.ground.distance_to_water[cells].min() > 10


def test_without_luck_the_lowest_place_wins() -> None:
    land = valley().make(3, SMALL)
    ways = WaysByLand(count=1, apart=0, from_water=100, luck=0)
    # The first side is the larger one, to the south, where the land rises.
    [way] = ways.find(land.ground, land.start, np.random.default_rng(1))
    along_edge = [y for y in range(60, 241, 20) if land.ground.distance_to_water[y // 10, 0] > 100]
    assert way.place[1] == min(along_edge)


def test_ground_that_no_crossing_leads_to_has_no_way_in() -> None:
    ground = replace(valley().make(3, SMALL).ground, features=())
    ways = Valley(**NAMES).by_land.find(ground, (200.0, 200.0), np.random.default_rng(1))
    assert ways
    assert all(way.place[1] > 48 for way in ways)


def test_one_gets_over_one_crossing_to_the_next() -> None:
    ground = valley().make(3, SMALL).ground
    [ford] = ground.features_of(Crossing)
    sunk = ground.sink(box(0, 150, 420, 170), depth=1).after
    second = replace(ford, place=(100.0, 160.0), width=20.0)
    both = replace(sunk, features=(second, ford), from_site=False)
    assert reached_regions(both, (100.0, 5.0)) == [1, 2, 3]
    assert len(reached_regions(sunk, (100.0, 5.0))) == 2
    assert reached_regions(both, (20.0, 160.0)) == []


# ---- What is refused


class Planted(Valley):
    """A valley with one thing wrong."""

    begins: tuple[Place, ...] = ((229, 35),)
    enters: tuple[WayIn, ...] = (WayIn((8, 100), "land"),)

    def start(self, ground: Ground) -> Place | None:
        return self.begins[0] if self.begins else None

    def ways_in(self, ground: Ground, start: Place, seed: int) -> tuple[WayIn, ...]:
        return self.enters


def test_the_planted_valley_is_sound_as_it_is() -> None:
    assert Planted(**NAMES).make(3, SMALL).start == (229, 35)


@pytest.mark.parametrize(
    ("begins", "match"),
    [
        ((), "the site 'planted', seed 3: it found no place to start"),
        (((500.0, 100.0),), r"the start at \(500.0, 100.0\) is off the map"),
        (((50.0, 35.0),), "is in open water, and in no crossing"),
    ],
)
def test_a_start_that_makes_no_sense_is_refused(begins: tuple[Place, ...], match: str) -> None:
    refused(Planted(**NAMES, begins=begins), match)


@pytest.mark.parametrize(
    ("enters", "match"),
    [
        ((), "there is no way in, by land or by water"),
        ((WayIn((210, 150), "land"),), "by land at .* is 150 m inside the map"),
        ((WayIn((8, 35), "land"),), "by land at .* is in open water"),
        ((WayIn((8, 100), "water"),), "by water at .* is on dry ground"),
        ((WayIn((-5, 100), "land"),), "is off the map"),
        ((WayIn((8, 35), "water"),), r"it has 'way.water' .*, which is not in its `provides`"),
    ],
)
def test_a_way_in_that_makes_no_sense_is_refused(enters: tuple[WayIn, ...], match: str) -> None:
    refused(Planted(**NAMES, enters=enters), match)


def test_a_promise_that_the_ground_does_not_keep_is_refused() -> None:
    class Boastful(Valley):
        provides = (*Valley.provides, SHORE, WATERWAY)

    refused(
        Boastful(**NAMES), r"it promises 'feature.shore' \(.*\), 'way.water' \(.*\), and the ground it made"
    )


def test_a_feature_that_was_not_promised_is_refused() -> None:
    class Silent(Island):
        provides = (WATERWAY,)

    refused(Silent(**NAMES), r"it has 'feature.shore' .* not in its `provides`")


def test_water_without_a_name_is_refused() -> None:
    refused(Valley(name="planted", climate="green"), "open water, which needs a `water_name`")


def test_a_ground_of_another_size_is_refused() -> None:
    class Stubborn(Valley):
        def make_ground(self, seed: int, size: MapSize) -> Ground:
            return super().make_ground(seed, SMALL)

    refused(Stubborn(**NAMES), "it was asked for", MapSize(width=500, height=300, cell=10))


# ---- What the ground got for it


def test_a_bluff_stays_and_provides_nothing() -> None:
    ground = valley().make(3, SMALL).ground
    bluff = Bluff((300.0, 250.0))
    with_bluff = replace(ground, features=(*ground.features, bluff))
    assert with_bluff.provides == ground.provides
    assert with_bluff.sink(box(290, 240, 310, 260), depth=1).after.features_of(Bluff) == (bluff,)
    with pytest.raises(ValueError, match="a bluff cannot be at"):
        Bluff((np.nan, 0.0))


def test_no_wood_stands_on_ground_that_was_laid() -> None:
    ground = valley().make(3, SMALL).ground
    deep = replace(ground, wood=np.ones(ground.wood.shape))
    raised = deep.raise_(box(0, 0, 100, 300), to=1, wet=False).after
    # The stream was filled in, and the south was higher already.
    assert raised.wood[3, 2] == 0
    assert raised.wood[25, 2] == 1
    assert raised.wood[3, 20] == 1
