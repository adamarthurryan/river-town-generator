"""A hamlet as a file that is whole: `grow`, and what `saving`, `land_rows` and `countryside` put in it."""

import importlib
import json
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import shapely
from jsonschema import Draft202012Validator
from shapely import MultiPoint, Polygon

from packs.sites.river import dry_valley, green_valley
from tests.model.toy_times import Earthquake, by_the_stream
from townkit.author import Farmland, Telling, TownName, grown, saving
from townkit.author.commands import main
from townkit.author.growing import grow
from townkit.author.scenario import Scenario, begin_town, put_together
from townkit.common.kinds import Building, Heart, Plot, Road
from townkit.common.walking import COUNTED_EVERY
from townkit.ground.maps import Numbers
from townkit.kernel.params import made_anew
from townkit.kernel.schema import schema_of
from townkit.model.turn import Run

from .hamlet import scenario as hamlet

RULES: Any = importlib.import_module("rules")
HAMLET = str(Path(__file__).with_name("hamlet.py"))

SCENARIOS: dict[str, Scenario] = {
    "green": made_anew(hamlet, {"site": green_valley()}, None),
    "dry": made_anew(hamlet, {"site": dry_valley()}, None),
}
HAMLETS = [("green", 1), ("green", 2), ("dry", 1), ("dry", 2)]


@cache
def grown_whole(valley: str, seed: int) -> Run:
    return grow(SCENARIOS[valley], seed, hamlet.last)


def saved(valley: str, seed: int, path: Path) -> str:
    saving.save_town(grown_whole(valley, seed), put_together(SCENARIOS[valley]), path)
    return path.read_text(encoding="utf-8")


@pytest.mark.parametrize(("valley", "seed"), HAMLETS)
def test_a_hamlet_keeps_the_rules_and_the_schema(valley: str, seed: int, tmp_path: Path) -> None:
    path = tmp_path / "hamlet.json"
    rows = json.loads(saved(valley, seed, path))
    assert RULES.problems(RULES.from_file(path)) == []
    errors = Draft202012Validator(schema_of([Building, Heart, Plot, Road])).iter_errors(rows)
    assert [error.message for error in errors] == []


def test_a_town_that_is_saved_twice_gives_the_same_file(tmp_path: Path) -> None:
    first = saved("green", 1, tmp_path / "one.json")
    assert saved("green", 1, tmp_path / "two.json") == first
    grown_whole.cache_clear()
    assert saved("green", 1, tmp_path / "three.json") == first


def test_it_has_all_that_the_viewers_read(tmp_path: Path) -> None:
    rows = json.loads(saved("green", 1, tmp_path / "hamlet.json"))
    meta = rows[0]
    assert meta["log"][0]["year"] == hamlet.first
    [era] = meta["layers"]
    assert era["title"] == "Trade picks up"
    assert era["start"] >= 1040
    assert {place["name"] for place in meta["places"]} >= {"Ashby"}
    assert meta["trades"] == [{"id": "fisher", "title": "Fisher"}]
    assert meta["country"] == {
        "ground": "green",
        "fields": "strips",
        "dry_title": "Ploughed strips",
        "wet_title": "Water meadow",
    }
    assert meta["name"] in {"Ashford", "Ashwade", "Elmford", "Elmwade", "Wilford", "Wilwade"}
    assert meta["scenario"] == hamlet.name
    kinds = {row["kind"] for row in rows}
    assert kinds >= {"grid", "contour", "river", "trees", "field", "road", "plot", "building"}


def test_the_traffic_is_counted_now_and_then_on_each_road(tmp_path: Path) -> None:
    rows = json.loads(saved("green", 1, tmp_path / "hamlet.json"))
    roads = [row for row in rows if row["kind"] == "road" and row["start"] == hamlet.first]
    assert roads
    for road in roads:
        years = [year for year, _ in road["hist"]]
        there = range(hamlet.first, (road.get("end") or hamlet.last + 1), COUNTED_EVERY)
        assert years == list(there)
        assert road["hist"][0][1] > 0


def test_counting_the_traffic_changes_no_town() -> None:
    counted = grown_whole("green", 1).world.ask
    run = begin_town(SCENARIOS["green"], 1)
    run.noted = ()
    run.to_the_end()
    alone = run.world.ask
    assert not any(road.traffic[1:] for road in alone.ever(Road))
    for kind in (Plot, Road):
        assert [one.geom.wkb for one in alone.ever(kind)] == [one.geom.wkb for one in counted.ever(kind)]


# ---- The country round it


def test_trees_are_gone_where_people_built_and_fields_keep_off_roads(tmp_path: Path) -> None:
    rows = json.loads(saved("green", 1, tmp_path / "hamlet.json"))
    ask = grown_whole("green", 1).world.ask
    [trees] = [in_threes(row["g"]) for row in rows if row["kind"] == "trees"]
    left = trees[trees[:, 2] > hamlet.last]
    assert 0 < len(left) < len(trees)
    plots = shapely.union_all([plot.geom for plot in ask.standing(Plot)])
    # A tree is saved to the nearest metre.
    assert plots.distance(MultiPoint(left[:, :2])) > 9 - 1

    now = [row for row in rows if row["kind"] == "field" and "end" not in row]
    fields = [Polygon(np.reshape(row["g"], (-1, 2))) for row in now]
    assert fields
    assert all(field.distance(road.geom) > 3.5 for field in fields for road in ask.standing(Road))
    assert shapely.union_all(fields).area == pytest.approx(sum(field.area for field in fields))


def in_threes(numbers: list[int]) -> Numbers:
    return np.reshape(np.array(numbers, float), (-1, 3))


# ---- The command


def test_grow_writes_the_file_that_was_asked_for(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file = tmp_path / "new" / "town.json"
    assert main(["grow", HAMLET, "--seed", "1", "--year", "1020", "--out", str(file)]) == 0
    assert str(file) in capsys.readouterr().out
    assert json.loads(file.read_text(encoding="utf-8"))[0]["end"] == 1020
    assert [one.name for one in file.parent.iterdir()] == ["town.json"]


def test_grow_makes_pages_that_list_the_towns(tmp_path: Path) -> None:
    saved("green", 1, tmp_path / "hamlet-1.json")
    saved("dry", 1, tmp_path / "hamlet-2.json")
    grown.make_pages(tmp_path, "hamlet-2")
    for name in grown.PAGES:
        page = (tmp_path / name).read_text(encoding="utf-8")
        assert 'const TOWNS=[["hamlet-1", "Ashwade (Hamlet, seed 1), 1000 to 1100"], ["hamlet-2", ' in page
        assert "millford" not in page


def test_grow_refuses_as_the_other_commands_do(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file = tmp_path / "town.json"
    assert main(["grow", HAMLET, "--seed", "1", "--year", "900", "--out", str(file)]) == 2
    assert "900" in capsys.readouterr().out
    assert not file.exists()


def test_a_town_is_named_by_its_seed_alone() -> None:
    name = TownName(parts=(("Ash", "Elm", "Wil", "Oak"), ("ford", "wade", "by")))
    names = [name.draw(seed) for seed in range(1, 40)]
    assert names == [name.draw(seed) for seed in range(1, 40)]
    assert len(set(names)) > 6
    assert TownName(parts=(("Ayn ",), ("al-Luz",))).draw(3) == "Ayn al-Luz"


def test_a_name_and_what_is_grown_need_their_words() -> None:
    with pytest.raises(ValueError, match="one piece in each"):
        TownName(parts=(("Ash",), ()))
    with pytest.raises(ValueError, match="Known: strips, trees"):
        Farmland(planted="vines", dry="Vineyard", wet="Water meadow")  # pyright: ignore[reportArgumentType]
    with pytest.raises(ValueError, match="`wet` says what"):
        Farmland(planted="trees", dry="Olive grove", wet=" ")


# ---- What is told (5.3)


def test_the_closing_question_is_the_scenarios_or_the_cultures_if_nothing_asks_one(tmp_path: Path) -> None:
    run = grown_whole("green", 1)
    path = tmp_path / "hamlet.json"
    asks = made_anew(SCENARIOS["green"], {"closing": "Where did the first travellers stop?"}, None)
    saving.save_town(run, put_together(asks), path)
    assert (
        json.loads(path.read_text(encoding="utf-8"))[0]["closing"] == "Where did the first travellers stop?"
    )
    saving.save_town(run, put_together(SCENARIOS["green"]), path)
    assert json.loads(path.read_text(encoding="utf-8"))[0]["closing"] == ""


def test_the_beginning_is_from_no_part_and_the_acts_of_people_from_the_culture() -> None:
    run = grown_whole("green", 1)
    part = saving.part_of(put_together(SCENARIOS["green"]))
    parts = {act.told.title.key: part(act) for act in run.world.history.log if act.told}
    assert parts.pop("begin.title") is None
    assert set(parts.values()) <= {"culture"}


def test_the_closing_question_is_that_of_the_last_act_that_hit_something() -> None:
    asks = Telling(title="It shakes", title_none="It shakes a little", closing="What fell?")
    run = by_the_stream(nature=(Earthquake(each_year=1000, strength=1, told=asks),), last=1030)
    run.to_the_end()
    assert (
        saving.closing(run, put_together(SCENARIOS["green"]), lambda reason: reason.key)
        == "earthquake.closing"
    )
    calm = by_the_stream(nature=(Earthquake(each_year=1000, strength=0, told=asks),), last=1030)
    calm.to_the_end()
    assert saving.closing(calm, put_together(SCENARIOS["green"]), lambda reason: reason.key) == ""
