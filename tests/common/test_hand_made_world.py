"""Phase 1 as a whole: a town made by hand is changed by acts, saved, and read by `tests/rules.py`."""

import importlib
import json
from collections import Counter
from dataclasses import fields
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from tests.common import hand_made_world as hand_made
from townkit.common import kinds
from townkit.common.kinds import Building, Plot, Road
from townkit.kernel.change import CheckFailed
from townkit.kernel.export import save
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Record
from townkit.kernel.schema import schema_of
from townkit.kernel.world import World

RULES: Any = importlib.import_module("rules")

KINDS: list[type[Record[Any]]] = [
    found
    for found in vars(kinds).values()
    if isinstance(found, type) and issubclass(found, Record) and found.kind
]


@cache
def finished() -> World:
    """The town in its last year. Tests that change it build their own."""
    return hand_made.build()


@pytest.fixture
def path(tmp_path: Path) -> Path:
    saved = tmp_path / "town.json"
    save(finished(), saved, hand_made.WORDS, hand_made.META, hand_made.land_rows())
    return saved


def contents(world: World) -> list[object]:
    """Everything in a world that can be told apart: values, what stands, what a view says, and the acts."""
    things = world.ask.ever(Record)
    values = [(id(one), {f.name: repr(getattr(one, f.name)) for f in fields(one)}) for one in things]
    standing = [one.id for one in world.ask.standing(Record)]
    middle = hand_made.HIGH_STREET.centroid
    near = [plot.id for plot in world.ask.near(Plot, middle, 60)]
    return [values, standing, near, list(world.history.acts)]


def test_it_has_three_streets_and_had_twenty_plots() -> None:
    ask = finished().ask
    assert len(ask.ever(Road)) == 3
    assert len(ask.stood_in(Plot, 1140)) == 20
    assert len(ask.stood_in(Building, 1140)) == 20


def test_some_were_ended_and_others_reshaped() -> None:
    acts = finished().history.acts
    find = finished().ask.find
    ended = Counter(find(Record, one).kind for act in acts for one in act.ended)
    reshaped = [find(Record, one).kind for act in acts for one in act.reshaped]
    assert ended == {"plot": 5, "building": 6}
    assert reshaped == ["plot"]


def test_an_act_given_up_halfway_changes_nothing() -> None:
    world = hand_made.build()
    before = contents(world)
    crowded = hand_made.market_sites(world.ask.standing(Road)[0])[:1]
    assert hand_made.lay_out_market(world, crowded) == ["it would cost 2 homes"]
    assert contents(world) == before


def test_the_rules_find_nothing(path: Path) -> None:
    town = RULES.from_file(path)
    assert RULES.problems(town) == []
    # The rules have something to look at.
    assert len(town.of("building")) == 23


def test_a_plot_made_and_unmade_in_one_turn_is_not_in_the_file(path: Path) -> None:
    [between] = [plot for plot in finished().ask.ever(Plot) if plot.start == plot.end]
    [joined] = [plot for plot in finished().ask.standing(Plot) if between.id in plot.replaces]
    rows = {row["id"]: row for row in json.loads(path.read_text()) if "id" in row}
    assert between.id not in rows
    assert len(rows) == len(finished().ask.ever(Record)) - 1
    assert len(rows[joined.id]["replaces"]) == 3


def test_the_file_is_as_the_schema_says(path: Path) -> None:
    schema = schema_of(KINDS)
    Draft202012Validator.check_schema(schema)
    assert list(Draft202012Validator(schema).iter_errors(json.loads(path.read_text()))) == []


def test_a_debug_run_passes_and_gives_the_same_town() -> None:
    checked = hand_made.build(checks=[hand_made.faces_a_street])
    assert checked.history.acts == finished().history.acts


def test_a_debug_run_refuses_an_act_that_forgets_a_street() -> None:
    world = hand_made.build(checks=[hand_made.faces_a_street])
    before = contents(world)
    lane = world.ask.standing(Road)[-1]
    with pytest.raises(
        CheckFailed, match=r"faces_a_street, after the act lane\.closed in 1300: .* no street"
    ):
        with world.act(by=hand_made.RULER, why=Reason("lane.closed")) as tx:
            tx.end(lane)
    assert contents(world) == before
