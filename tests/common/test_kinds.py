"""The kinds of record in a town, held against the saved towns in web/ and the reader in tests/rules.py."""

import importlib
import json
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from shapely import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry

from townkit.common import kinds
from townkit.common.frame import Frame
from townkit.common.kinds import (
    Bridge,
    Building,
    Compound,
    Damage,
    Gate,
    GradeChange,
    Hall,
    Heart,
    Landmark,
    LostGround,
    Market,
    NewGround,
    OldWall,
    Plot,
    Postern,
    Quay,
    Road,
    Ruin,
    Sea,
    Trace,
    TrafficCount,
    Vacancy,
    Wall,
)
from townkit.kernel.ask import Ask
from townkit.kernel.chance import Chance
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Earlier, Mover, Record, Source, saved_keys, to_saved
from townkit.kernel.store import Store

ROOT = Path(__file__).parents[2]
RULES: Any = importlib.import_module("rules")

KINDS: dict[str, type[Record[Any]]] = {
    found.kind: found
    for found in vars(kinds).values()
    if isinstance(found, type) and issubclass(found, Record) and found.kind
}

# Keys of today's files that the new classes leave out, by kind, each with the reason. There are none.
LEFT_OUT: dict[str, dict[str, str]] = {}

SOMEBODY = Source(Mover.ACTOR, "household")
FIRST: dict[str, Any] = {"start": 1200, "by": SOMEBODY, "cause": Reason("first")}
OUTLINE = Polygon([(0, 0), (30, 0), (30, 20), (0, 20)])
SMALLER = Polygon([(0, 0), (20, 0), (20, 20), (0, 20)])
COURT = Polygon(OUTLINE.exterior, [[(10, 5), (20, 5), (20, 15), (10, 15)]])
LINE = LineString([(0, 0), (30, 0), (30, 40)])
SPOT = Point(5, 5)
FRAME = Frame((0, 0), (30, 0), (0, 20), (30, 20))

# One of each kind, with as much set as the kind can hold.
EXAMPLES: list[Record[Any]] = [
    Road(
        id=0,
        geom=LINE,
        title="Ring",
        grade=[GradeChange(1200, 0), GradeChange(1300, 2)],
        traffic=[TrafficCount(1250, 3.14)],
        through=2.55,
        closed=1,
        ring=True,
        planned=True,
        old=True,
        **FIRST,
    ),
    Plot(
        id=1,
        geom=SMALLER,
        was=[Earlier(1300, OUTLINE)],
        road=0,
        trade="tanner",
        empty=[Vacancy(1310, 1320), Vacancy(1400, None)],
        people=1,
        frame=FRAME,
        replaces=[0],
        **FIRST,
    ),
    Building(
        id=2,
        geom=COURT,
        plot=1,
        material="brick",
        use="house",
        floors=2,
        trade="tanner",
        shop="bookseller",
        door=(5.0, 0.0),
        spans=True,
        empty=[Vacancy(1310, None)],
        people=1,
        end=1420,
        why=Reason("worn"),
        **FIRST,
    ),
    Compound(id=3, geom=OUTLINE, title="Baths", road=0, ground="paved", people=1, **FIRST),
    Hall(id=4, geom=OUTLINE, title="The hall", **FIRST),
    Market(id=5, geom=OUTLINE, title="Market place", **FIRST),
    Wall(id=6, geom=LINE, title="Town wall", material="stone", **FIRST),
    Gate(id=7, geom=SPOT, title="North gate", **FIRST),
    Postern(id=8, geom=SPOT, title="Postern", **FIRST),
    Bridge(id=9, geom=LINE, title="Bridge", **FIRST),
    Quay(id=10, geom=LINE, title="Quay", **FIRST),
    Sea(id=11, geom=OUTLINE, title="The sea", **FIRST),
    NewGround(id=12, geom=OUTLINE, title="New ground", dry=1260, **FIRST),
    LostGround(id=13, geom=OUTLINE, title="Lost ground", end=1300, **FIRST),
    Damage(id=14, geom=OUTLINE, title="Burnt", end=1230, **FIRST),
    Trace(id=15, geom=LINE, title="Old street", replaces=[0], **FIRST),
    Ruin(id=16, geom=OUTLINE, title="Ruin", material="stone", replaces=[2], **FIRST),
    OldWall(id=17, geom=LINE, title="Old wall", material="stone", replaces=[6], **FIRST),
    Heart(id=18, geom=SPOT, **FIRST),
]


def words(reason: Reason) -> str:
    """The key itself, in place of a sentence."""
    return reason.key


def test_every_kind_has_an_example() -> None:
    assert {example.kind for example in EXAMPLES} == set(KINDS)


# ---- Read back as tests/rules.py reads a town


def read_back(example: Record[Any], folder: Path) -> dict[str, Any]:
    land = {"kind": "meta", "w": 100, "h": 100, "start": 1200, "heart": [5, 5]}
    path = folder / "town.json"
    path.write_text(json.dumps([land, to_saved(example, words)]), encoding="utf-8")
    [found] = RULES.from_file(path).all
    return found


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda example: example.kind)
def test_each_kind_is_read_back_by_the_rules(example: Record[Any], tmp_path: Path) -> None:
    found = read_back(example, tmp_path)
    assert (found["id"], found["kind"]) == (example.id, example.kind)
    assert (found["start"], found["end"]) == (example.start, example.end)
    assert (found["maker"], found["by"], found["cause"]) == ("household", "actor", "first")
    assert found.get("replaces", []) == example.replaces
    assert found["geom"].equals(example.geom)
    assert [until for until, _ in found["was"]] == [earlier.until for earlier in example.was]
    for (_, shape), earlier in zip(found["was"], example.was, strict=True):
        assert shape.equals(earlier.geom)


def test_the_attributes_of_a_kind_are_read_back(tmp_path: Path) -> None:
    road, plot, building = (read_back(example, tmp_path) for example in EXAMPLES[:3])
    assert road["grade"] == [[1200, 0], [1300, 2]]
    assert road["hist"] == [[1250, 3.1]]
    assert plot["road"] == 0
    assert plot["empty"] == [[1310, 1320], [1400, None]]
    assert building["door"] == [5.0, 0.0]
    assert building["why"] == "worn"


def test_working_data_stays_out_of_the_file(tmp_path: Path) -> None:
    assert not {"frame", "cells"} & read_back(EXAMPLES[1], tmp_path).keys()


def test_a_plain_plot_saves_little() -> None:
    plot = Plot(id=1, geom=OUTLINE, road=0, frame=FRAME, **FIRST)
    assert set(to_saved(plot, words)) == {"id", "kind", "start", "maker", "by", "cause", "road", "g"}


# ---- Held against the saved towns. Reading them takes half a second, once


@cache
def rows_of_today() -> dict[str, dict[frozenset[str], dict[str, Any]]]:
    """From the towns in web/: for each kind, one row for each set of keys that it has somewhere."""
    found: dict[str, dict[frozenset[str], dict[str, Any]]] = defaultdict(dict)
    for path in sorted((ROOT / "web").glob("*.json")):
        for row in json.loads(path.read_text(encoding="utf-8")):
            if "id" in row:
                found[row["kind"]].setdefault(frozenset(row), row)
    return found


def shape_of(kind: type[Record[Any]], numbers: list[float], holes: list[list[float]]) -> BaseGeometry:
    points = list(zip(numbers[::2], numbers[1::2], strict=True))
    if kind.shape is Polygon:
        return Polygon(points, [list(zip(hole[::2], hole[1::2], strict=True)) for hole in holes])
    make: Any = kind.shape
    return make(points if len(points) > 1 else points[0])


def rebuilt(row: dict[str, Any]) -> Record[Any]:
    """A row of today as a record. Its sentences stand in for the keys of reasons."""
    kind = KINDS[row["kind"]]
    given: dict[str, Any] = {column.name: row[column.key] for column in kind.columns if column.key in row}
    given["by"] = Source(Mover.ACTOR, row["maker"])
    given["cause"] = Reason(row["cause"])
    given["geom"] = shape_of(kind, row["g"], row.get("holes", []))
    given["was"] = [Earlier(until, shape_of(kind, shape, [])) for until, shape in row.get("was", [])]
    if "why" in row:
        given["why"] = Reason(row["why"])
    if kind is Plot:
        given["frame"] = FRAME
    return kind(**given)


@pytest.mark.xdist_group("web")
def test_every_kind_and_key_of_today_can_be_saved() -> None:
    today = rows_of_today()
    assert set(today) <= set(KINDS)
    for kind, rows in today.items():
        assert frozenset().union(*rows) - saved_keys(KINDS[kind]) == LEFT_OUT.get(kind, {}).keys(), kind


@pytest.mark.xdist_group("web")
def test_a_row_of_today_comes_back_the_same() -> None:
    for rows in rows_of_today().values():
        for row in rows.values():
            again = to_saved(rebuilt(row), words)
            assert again.pop("by") == "actor"
            shapes = {"g", "holes", "was"}  # Simplified again, so perhaps with fewer points.
            assert {k: v for k, v in again.items() if k not in shapes} == {
                k: v for k, v in row.items() if k not in shapes
            }
            assert again.keys() == row.keys()


# ---- In a world


@dataclass
class Plain:
    width: float = 800.0
    height: float = 600.0


def test_whoever_asks_for_gates_gets_posterns_too() -> None:
    store = Store(1200, Plain())
    gate = Gate(id=0, **FIRST, geom=SPOT, title="North gate")
    postern = Postern(id=1, **FIRST, geom=SPOT, title="Water gate")
    hall = Hall(id=2, **FIRST, geom=OUTLINE, title="Hall")
    for thing in (gate, postern, hall):
        store.add(thing)
    ask = Ask(store, Chance(1))
    assert ask.standing(Gate) == [gate, postern]
    assert ask.standing(Postern) == [postern]
    assert ask.standing(Landmark) == [hall]
