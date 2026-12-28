"""The first roads and the heart on the river site, and the file that such a town is saved in."""

import importlib
import json
from functools import cache
from pathlib import Path
from typing import Any

import pytest
import shapely
from jsonschema import Draft202012Validator
from shapely import box

from packs.sites.river import dry_valley, green_valley
from tests.common import hand_made_world as hand_made
from tests.common.first_roads import QUIET, comers_of, lines_of, run_on
from townkit.common.beginning import begin
from townkit.common.kinds import Heart, Road
from townkit.common.road_net import RoadNet
from townkit.ground.features import Crossing
from townkit.ground.ground import Ground
from townkit.ground.site import Land, MapSize
from townkit.kernel.export import Row, save
from townkit.kernel.reasons import Sentences
from townkit.kernel.schema import schema_of
from townkit.model.turn import Run

RULES: Any = importlib.import_module("rules")

SITES = {
    "green": (green_valley, MapSize(width=1500, height=1100, cell=5)),
    "dry": (dry_valley, MapSize(width=1100, height=800, cell=4)),
}
VALLEYS = [("green", 1), ("green", 2), ("dry", 1), ("dry", 2)]


@cache
def begun_on(valley: str, seed: int) -> tuple[Land, Run]:
    make, size = SITES[valley]
    land = make().make(seed, size)
    run = run_on(land, QUIET, seed=seed)
    begin(run, land)
    return land, run


@pytest.mark.parametrize(("valley", "seed"), VALLEYS)
def test_the_roads_join_all_ways_in_and_cross_at_the_ford(valley: str, seed: int) -> None:
    land, run = begun_on(valley, seed)
    roads = run.world.ask.standing(Road)
    net = RoadNet(roads)
    first, *others = comers_of(run)
    assert len(others) == len(land.ways_in) - 1
    assert all(net.way(first.begins, other.begins) for other in others)
    ground = run.world.ask.ground(Ground)
    fords = shapely.union_all([crossing.area for crossing in ground.features_of(Crossing)])
    deep = ground.water_outline.difference(fords)
    assert all(road.geom.intersection(deep).length < ground.cell for road in roads)


@pytest.mark.parametrize(("valley", "seed"), VALLEYS)
def test_the_heart_is_dry_and_near_the_ford(valley: str, seed: int) -> None:
    land, run = begun_on(valley, seed)
    [heart] = run.world.ask.standing(Heart)
    assert heart.geom.distance(shapely.Point(land.start)) <= 260
    assert heart.geom.distance(land.ground.water_outline) > 20


def test_the_same_seed_gives_the_same_roads() -> None:
    land, run = begun_on("dry", 1)
    again = run_on(land, QUIET, seed=1)
    begin(again, land)
    assert lines_of(again) == lines_of(run)


WORDS = Sentences()
WORDS.add(
    "the test",
    {
        "comers.came": "People came this way before there was a town",
        "travellers.way": "Worn by those who go between {one} and {other}",
        "travellers.halt": "Where the ways meet",
    },
)


def test_the_saved_town_opens_and_keeps_the_rules(tmp_path: Path) -> None:
    land, run = begun_on("green", 1)
    [heart] = run.world.ask.standing(Heart)
    path = tmp_path / "town.json"
    meta: Row = {
        **hand_made.META,
        "heart": [round(heart.geom.x), round(heart.geom.y)],
        "places": [{"name": one.place, "at": [round(end) for end in one.begins]} for one in comers_of(run)],
    }
    save(run.world, path, WORDS, meta, hand_made.land_rows())
    rows = json.loads(path.read_text())
    roads = [row for row in rows if row.get("kind") == "road"]
    assert len(roads) == len(run.world.ask.standing(Road))
    town = RULES.from_file(str(path))
    assert not RULES.problems(town)
    assert not list(Draft202012Validator(schema_of([Road, Heart])).iter_errors(rows))
    rim = box(0, 0, land.ground.width, land.ground.height).exterior
    assert sum(road.geom.distance(rim) < RULES.EDGE for road in run.world.ask.standing(Road)) >= 6
