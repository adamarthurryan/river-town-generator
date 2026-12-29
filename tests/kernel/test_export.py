"""The saved file and its schema. The kinds here are planted ones, and the readers of today are not asked."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
import pytest
from jsonschema import Draft202012Validator
from shapely import LineString, Point, Polygon, box

from townkit.kernel.clock import Clock
from townkit.kernel.export import VERSION, Row, save
from townkit.kernel.people import Group
from townkit.kernel.reasons import Measured, Reason
from townkit.kernel.records import Link, Mover, Record, Saved, Source, Working, record, saved_keys
from townkit.kernel.schema import schema_of
from townkit.kernel.world import World

RAIN = Source(Mover.PROCESS, "the rain")
WET = Reason("spring.wet")
SQUARE = box(0, 0, 10, 10)


class Depth(NamedTuple):
    year: int
    metres: float | None


type Place = tuple[float, float]


@record("spring", detail=0.5)
class Spring(Record[Polygon]):
    title: Saved[str | None] = None
    depths: Saved[list[Depth]]
    outlet: Saved[Place | None] = None
    salt: Saved[bool] = False
    flow: Working[float] = 0.0


@record("reeds")
class Reeds(Record[Point]):
    spring: Saved[Link]


@record("brook")
class Brook(Record[LineString]):
    springs: Saved[list[Link]]
    into: Saved[Link | None] = None


KINDS: list[type[Record[Any]]] = [Spring, Reeds, Brook]


@dataclass
class Plain:
    width: float = 800.0
    height: float = 600.0


def words(reason: Reason) -> str:
    return f"<{reason.key}>"


def new_world() -> World:
    return World(Plain(), Clock(first=1200, last=1230, step=10), seed=3)


def add_spring(world: World, **others: Any) -> Spring:  # noqa: ANN401
    with world.act(by=RAIN, why=WET) as tx:
        tx.add(Spring, geom=SQUARE, depths=[], **others)
    return world.ask.ever(Spring)[-1]


def replace(world: World, old: Spring) -> Spring:
    with world.act(by=RAIN, why=WET) as tx:
        tx.replace([old], Spring, geom=SQUARE, depths=[])
    return world.ask.ever(Spring)[-1]


def rows_of(world: World, folder: Path, meta: Row | None = None, rows: tuple[Row, ...] = ()) -> list[Any]:
    path = folder / "world.json"
    save(world, path, words, meta, rows)
    return json.loads(path.read_text(encoding="utf-8"))


def records_of(world: World, folder: Path) -> dict[int, dict[str, Any]]:
    return {row["id"]: row for row in rows_of(world, folder) if "id" in row}


# ---- The file


def test_the_first_row_tells_of_the_whole(tmp_path: Path) -> None:
    world = new_world()
    world.advance()
    [meta] = rows_of(world, tmp_path, meta={"name": "The delta"})
    assert meta == {
        "kind": "meta",
        "version": VERSION,
        "seed": 3,
        "w": 800,
        "h": 600,
        "start": 1200,
        "end": 1210,
        "step": 10,
        "log": [],
        "name": "The delta",
    }


def test_there_is_one_row_to_a_line_and_those_from_outside_come_before_the_records(tmp_path: Path) -> None:
    world = new_world()
    add_spring(world)
    rows = rows_of(world, tmp_path, rows=({"kind": "mist"},))
    assert [row["kind"] for row in rows] == ["meta", "mist", "spring"]
    lines = (tmp_path / "world.json").read_text(encoding="utf-8").splitlines()
    assert [lines[0], lines[-1]] == ["[", "]"]
    assert [json.loads(line.removesuffix(",")) for line in lines[1:-1]] == rows


def test_the_log_is_written_from_the_acts_that_are_told(tmp_path: Path) -> None:
    world = new_world()
    with world.act(by=RAIN, why=WET) as tx:
        tx.tell(Reason("flood.title"))
    with world.act(by=RAIN, why=WET) as tx:
        tx.tell(Reason("drought.title"), Reason("drought.note"), short=Reason("drought.short"))
    add_spring(world)
    [meta, _] = rows_of(world, tmp_path)
    assert meta["log"] == [
        {"year": 1200, "id": "flood.title", "title": "<flood.title>", "note": ""},
        {
            "year": 1200,
            "id": "drought.title",
            "title": "<drought.title>",
            "note": "<drought.note>",
            "short": "<drought.short>",
        },
    ]


def test_a_line_of_the_log_says_if_its_mark_gives_way_and_which_part_it_is_from(tmp_path: Path) -> None:
    world = new_world()
    with world.act(by=RAIN, why=WET) as tx:
        tx.tell(Reason("flood.title"), short=Reason("flood.short"), minor=True, closing=Reason("flood.asks"))
    add_spring(world)
    path = tmp_path / "world.json"
    save(world, path, words, part_of=lambda act: "site")
    [meta, _] = json.loads(path.read_text(encoding="utf-8"))
    # The closing question is not written with the act: whoever saves the town picks one.
    assert meta["log"] == [
        {
            "year": 1200,
            "id": "flood.title",
            "title": "<flood.title>",
            "note": "",
            "short": "<flood.short>",
            "minor": True,
            "part": "site",
        }
    ]


def test_nothing_of_the_people_is_saved(tmp_path: Path) -> None:
    world = new_world()
    with world.act(by=RAIN, why=WET) as tx:
        tx.add(Group, name="fishers")
    add_spring(world)
    assert list(records_of(world, tmp_path)) == [1]


@pytest.mark.parametrize("row", [{}, {"kind": "meta"}, {"kind": "mist", "id": 3}])
def test_a_row_that_could_be_taken_for_one_of_the_kernel_is_refused(row: Row, tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="needs a kind of its own, and no id"):
        rows_of(new_world(), tmp_path, rows=(row,))


def test_what_the_kernel_knows_cannot_be_given(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match=r"cannot be given: \['seed', 'w'\]"):
        rows_of(new_world(), tmp_path, meta={"w": 3, "seed": 4, "name": "The delta"})


@pytest.mark.parametrize("value", [float("nan"), np.zeros(2)])
def test_what_no_reader_could_read_is_refused_and_no_file_is_left(value: Any, tmp_path: Path) -> None:  # noqa: ANN401
    with pytest.raises(ValueError, match="the row mist"):
        rows_of(new_world(), tmp_path, rows=({"kind": "mist", "g": value},))
    assert list(tmp_path.iterdir()) == []


def test_a_world_is_not_saved_while_an_act_is_open(tmp_path: Path) -> None:
    world = new_world()
    with world.act(by=RAIN, why=WET), pytest.raises(RuntimeError, match="while an act is open"):
        rows_of(world, tmp_path)


# ---- What is made and unmade in one turn


def test_what_was_unmade_in_its_own_turn_is_left_out_and_pointed_through(tmp_path: Path) -> None:
    world = new_world()
    old = add_spring(world)
    world.advance()
    second = replace(world, old)
    third = replace(world, second)
    last = replace(world, third)
    rows = records_of(world, tmp_path)
    assert list(rows) == [old.id, last.id]
    assert rows[last.id]["replaces"] == [old.id]


def test_two_that_replaced_the_same_give_it_once(tmp_path: Path) -> None:
    world = new_world()
    old = add_spring(world)
    world.advance()
    with world.act(by=RAIN, why=WET) as tx:
        halves = [tx.replace([old], Spring, geom=SQUARE, depths=[]) for _ in range(2)]
        tx.replace(halves, Spring, geom=SQUARE, depths=[])
    [whole] = world.ask.standing(Spring)
    assert records_of(world, tmp_path)[whole.id]["replaces"] == [old.id]


def test_what_replaced_only_that_replaces_nothing(tmp_path: Path) -> None:
    world = new_world()
    last = replace(world, add_spring(world))
    assert "replaces" not in records_of(world, tmp_path)[last.id]


def test_it_is_written_after_all_if_something_else_names_it(tmp_path: Path) -> None:
    world = new_world()
    first = add_spring(world)
    with world.act(by=RAIN, why=WET) as tx:
        tx.add(Reeds, geom=Point(1, 1), spring=first.id)
    last = replace(world, first)
    rows = records_of(world, tmp_path)
    assert (rows[first.id]["start"], rows[first.id]["end"]) == (1200, 1200)
    assert rows[last.id]["replaces"] == [first.id]


def test_so_is_what_that_one_names(tmp_path: Path) -> None:
    world = new_world()
    spring = add_spring(world)
    line = LineString([(0, 0), (9, 0)])
    with world.act(by=RAIN, why=WET) as tx:
        brook = tx.add(Brook, geom=line, springs=[spring.id])
        tx.add(Brook, geom=line, springs=[], into=brook.id)
        tx.end(brook)
        tx.end(spring)
    assert list(records_of(world, tmp_path)) == [0, 1, 2]


@pytest.mark.parametrize("named", [0, 99])
def test_a_link_to_people_or_to_nothing_is_refused_by_name(named: int, tmp_path: Path) -> None:
    world = new_world()
    with world.act(by=RAIN, why=WET) as tx:
        tx.add(Group, name="fishers")
        tx.add(Reeds, geom=Point(1, 1), spring=named)
    with pytest.raises(LookupError, match=f"reeds 1, spring: no record has the id {named}"):
        rows_of(world, tmp_path)


# ---- The schema


def faults(rows: list[Any], kinds: list[type[Record[Any]]] = KINDS) -> list[str]:
    schema: Any = schema_of(kinds)
    Draft202012Validator.check_schema(schema)
    return [error.message for error in Draft202012Validator(schema).iter_errors(rows)]


def written(folder: Path) -> list[Any]:
    """A file with one of each, and as much set as they can hold."""
    world = new_world()
    ring = Polygon(SQUARE.exterior, [box(4, 4, 6, 6).exterior])
    add_spring(world)
    with world.act(by=RAIN, why=WET) as tx:
        tx.tell(Reason("flood.title"), short=Reason("flood.short"))
        tx.add(
            Spring,
            geom=ring,
            title="Old",
            depths=[Depth(1200, 3.0), Depth(1210, None)],
            outlet=(1.0, 2.0),
            salt=True,
        )
        tx.add(Reeds, geom=Point(1, 1), spring=0, cause=Reason("reeds", decided=Measured("wet", 0.5, 0.2)))
        tx.add(Brook, geom=LineString([(0, 0), (9, 0)]), springs=[0, 1], into=3)
    world.advance()
    with world.act(by=RAIN, why=WET) as tx:
        tx.reshape(tx.ask.standing(Spring)[1], SQUARE)
        tx.end(tx.ask.standing(Spring)[0])
    return rows_of(world, folder, rows=({"kind": "mist", "g": [1]},))


def test_a_file_is_as_its_schema_says(tmp_path: Path) -> None:
    assert faults(written(tmp_path)) == []


def test_the_schema_has_the_keys_that_are_saved() -> None:
    definitions: Any = schema_of(KINDS)["$defs"]
    for kind in KINDS:
        assert definitions[kind.kind]["properties"].keys() == saved_keys(kind)


@pytest.mark.parametrize(
    ("place", "change"),
    [
        (0, {"version": VERSION + 1}),
        (0, {"log": [{"year": 1200, "title": "Flood"}]}),
        (1, {"id": 7}),
        (1, {"kind": "meta"}),
        (2, {"end": None}),
        (2, {"flow": 3.0}),
        (3, {"depths": [[1200]]}),
        (3, {"depths": [[1200, 3.0, 4]]}),
        (3, {"g": [0, 0, 1, 1]}),
        (3, {"by": "nobody"}),
        (3, {"title": 3}),
        (4, {"decided": ["wet", 0.5]}),
        (4, {"g": [0, 0, 1]}),
        (4, {"spring": "the first"}),
        (5, {"into": 1.5}),
    ],
)
def test_a_planted_fault_is_found(place: int, change: Mapping[str, Any], tmp_path: Path) -> None:
    rows = written(tmp_path)
    rows[place] |= change
    assert faults(rows)


def test_what_is_always_there_may_not_be_missing(tmp_path: Path) -> None:
    rows = written(tmp_path)
    del rows[4]["spring"]
    assert faults(rows) == ["'spring' is a required property"]


def test_a_record_of_a_kind_that_was_not_given_is_a_fault(tmp_path: Path) -> None:
    assert faults(written(tmp_path), kinds=[Spring, Reeds])


def test_an_attribute_of_a_type_without_a_form_is_refused_by_name() -> None:
    @record("pond")
    class Pond(Record[Polygon]):
        levels: Saved[dict[str, int]]

    with pytest.raises(TypeError, match=r"Pond\.levels: the schema has no form for dict"):
        schema_of([Pond])
