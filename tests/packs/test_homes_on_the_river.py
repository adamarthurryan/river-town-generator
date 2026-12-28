"""River towns of roads and homes, grown whole with a stand-in people, and the file that one is saved in."""

import importlib
import json
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from packs.sites.river import dry_valley, green_valley
from tests.common import hand_made_world as hand_made
from tests.common.first_roads import comers_of
from tests.common.river_people import STRIPS, river_town
from townkit.common.households import Household, home_of, homes_agree
from townkit.common.kinds import Building, Heart, Plot, Road
from townkit.ground.ground import Ground
from townkit.ground.site import MapSize
from townkit.kernel.export import Row, save
from townkit.kernel.reasons import Sentences
from townkit.kernel.schema import schema_of
from townkit.model.turn import Run
from townkit.model.works import kept_ground_is_left_alone

RULES: Any = importlib.import_module("rules")

SITES = {
    "green": (green_valley, MapSize(width=1500, height=1100, cell=5)),
    "dry": (dry_valley, MapSize(width=1100, height=800, cell=4)),
}
VALLEYS = [("green", 2), ("dry", 1)]


@cache
def grown(valley: str, seed: int) -> Run:
    make, size = SITES[valley]
    land = make().make(seed, size)
    run = river_town(land, seed, 60, years=60, checks=(homes_agree, kept_ground_is_left_alone))
    run.to_the_end()
    return run


@pytest.mark.parametrize(("valley", "seed"), VALLEYS)
def test_everybody_finds_a_home_near_the_heart(valley: str, seed: int) -> None:
    ask = grown(valley, seed).world.ask
    there = ask.standing(Household)
    assert len(there) == 60
    assert all(home_of(ask, one) for one in there)
    [heart] = ask.standing(Heart)
    assert max(plot.geom.distance(heart.geom) for plot in ask.standing(Plot)) < 500


@pytest.mark.parametrize(("valley", "seed"), VALLEYS)
def test_no_plot_lies_on_water_or_a_road(valley: str, seed: int) -> None:
    ask = grown(valley, seed).world.ask
    water = ask.ground(Ground).water_outline
    roads = ask.standing(Road)
    for plot in ask.standing(Plot):
        assert plot.geom.distance(water) > STRIPS.bank - 0.1
        assert all(plot.geom.distance(road.geom) > STRIPS.keep - 0.1 for road in roads)


def test_tanners_go_to_the_water_and_are_few() -> None:
    ask = grown("green", 2).world.ask
    crafts = [house.trade for house in ask.standing(Building) if house.trade]
    assert crafts == ["tanner"] * round(0.035 * 60)


def test_the_same_seed_gives_the_same_town() -> None:
    run = grown("dry", 1)
    grown.cache_clear()
    again = grown("dry", 1)
    assert [plot.geom.wkb for plot in again.world.ask.ever(Plot)] == [
        plot.geom.wkb for plot in run.world.ask.ever(Plot)
    ]


@pytest.mark.parametrize(("valley", "seed"), VALLEYS)
def test_the_saved_town_keeps_the_rules(valley: str, seed: int, tmp_path: Path) -> None:
    run = grown(valley, seed)
    [heart] = run.world.ask.standing(Heart)
    path = tmp_path / "town.json"
    meta: Row = {
        **hand_made.META,
        "heart": [round(heart.geom.x), round(heart.geom.y)],
        "places": [{"name": one.place, "at": [round(end) for end in one.begins]} for one in comers_of(run)],
    }
    save(run.world, path, words_of(run), meta, land_of(run))
    rows = json.loads(path.read_text())
    assert sum(row.get("kind") == "building" for row in rows) == 60
    assert not RULES.problems(RULES.from_file(str(path)))
    assert not list(Draft202012Validator(schema_of([Road, Heart, Plot, Building])).iter_errors(rows))


def words_of(run: Run) -> Sentences:
    """Every sentence of the stand-in people."""
    words = Sentences()
    words.add("the times", {"comers.came": "People came this way before there was a town"})
    words.add("the stand-in", run.sorts.sentences())
    return words


def land_of(run: Run) -> list[Row]:
    """The land of the hand-made town, which the schema asks for, with the river that this town stands by."""
    water = run.world.ask.ground(Ground).water_outline
    rivers: list[Row] = [
        {"kind": "river", "g": [round(number, 1) for place in part.exterior.coords[:-1] for number in place]}
        for part in water.geoms
    ]
    return [*(row for row in hand_made.land_rows() if row["kind"] != "river"), *rivers]
