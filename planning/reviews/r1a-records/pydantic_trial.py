"""A trial for design review R1.a: plot, road and building once more, written with pydantic 2.14.4.

It is held against the plain dataclasses in townkit/, and prints every number and row in README.md.
Nothing imports it, and pydantic is not in the requirements.

    pip install pydantic==2.14.4
    PYTHONPATH=. python planning/reviews/r1a-records/pydantic_trial.py
"""

import gc
import inspect
import json
import time
import tracemalloc
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Any, ClassVar

import numpy as np
import pydantic
from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, SerializationInfo, computed_field
from shapely import LineString, MultiPolygon, Polygon, box

from townkit.common import kinds
from townkit.common.frame import Frame, Place
from townkit.common.kinds import GradeChange, TrafficCount, Vacancy
from townkit.kernel import records
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Earlier, Mover, Record, Source, coordinates, to_saved

ROOT = Path(__file__).parents[3]
MANY = 50_000
ROUNDS = 7


# ---- The three kinds with pydantic


def in_words(reason: Reason, info: SerializationInfo) -> str:
    """The caller gives the lookup as `context`, since a serializer takes no argument of ours."""
    return info.context(reason)


def tenth(number: float) -> float:
    return round(number, 1)


def by_name(source: Source) -> str:
    return source.name


def outline(geom: Polygon) -> list[float]:
    return coordinates(geom, kinds.OUTLINE)  # type: ignore[return-value]


def line(geom: LineString) -> list[float]:
    return coordinates(geom, kinds.LINE)  # type: ignore[return-value]


def spot(place: Place) -> list[float]:
    return [tenth(number) for number in place]


type Sentence = Annotated[Reason, PlainSerializer(in_words)]
type Maker = Annotated[Source, PlainSerializer(by_name)]
type Outline = Annotated[Polygon, PlainSerializer(outline)]
type Line = Annotated[LineString, PlainSerializer(line)]
type Tenth = Annotated[float, PlainSerializer(tenth)]
type Spot = Annotated[Place, PlainSerializer(spot)]


SERIALIZERS = (in_words, tenth, by_name, outline, line, spot)


class Model[Shape](BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="forbid", strict=True)
    kind: ClassVar[str]

    id: int
    start: int
    end: int | None = None
    by: Maker = Field(serialization_alias="maker")
    cause: Sentence
    why: Sentence | None = None
    replaces: list[int] = Field(default_factory=list)
    was: list[tuple[int, Shape]] = Field(default_factory=list)
    geom: Shape = Field(serialization_alias="g")

    @computed_field(alias="by")
    @property
    def mover(self) -> str:
        return self.by.mover.value

    def saved(self, words: Callable[[Reason], str]) -> dict[str, Any]:
        row = self.model_dump(by_alias=True, exclude_defaults=True, context=words)
        return {"kind": self.kind, **row}


class ModelRoad(Model[Line]):
    kind = "road"

    title: str | None = None
    grade: list[GradeChange] = Field(default_factory=list)
    traffic: list[tuple[int, Tenth]] = Field(default_factory=list, serialization_alias="hist")
    through: Tenth = 0.0
    closed: int = 0
    ring: bool = False
    planned: bool = False
    old: bool = False

    cells: np.ndarray | None = Field(default=None, exclude=True)
    flow: float = Field(default=0.0, exclude=True)


class ModelPlot(Model[Outline]):
    kind = "plot"

    road: int
    trade: str | None = None
    empty: list[Vacancy] = Field(default_factory=list)
    people: int = 0

    frame: Frame = Field(exclude=True)
    cells: np.ndarray | None = Field(default=None, exclude=True)


class ModelBuilding(Model[Outline]):
    kind = "building"

    plot: int
    material: str
    use: str
    floors: int
    trade: str | None = None
    shop: str | None = None
    door: Spot | None = None
    spans: bool = False
    empty: list[Vacancy] = Field(default_factory=list)
    people: int = 0

    life: float | None = Field(default=None, exclude=True)

    def saved(self, words: Callable[[Reason], str]) -> dict[str, Any]:
        row = super().saved(words)
        if self.geom.interiors:
            row["holes"] = [coordinates(Polygon(hole), kinds.OUTLINE) for hole in self.geom.interiors]
        return row


class LooseModelPlot(ModelPlot):
    """As pydantic is without `strict`."""

    model_config = ConfigDict(strict=False)


class GuardedModelPlot(ModelPlot):
    """Also checks what is assigned later."""

    model_config = ConfigDict(validate_assignment=True)


# ---- Real records, once as today's file has them and once as the new code saves them

SORTS = {
    "travellers": Mover.ACTOR,
    "time": Mover.PROCESS,
    "accident": Mover.PROCESS,
    "the sea": Mover.PROCESS,
}

EXAMPLES = [("millford", "plot"), ("ayn-al-qasab", "building"), ("millford", "road")]


def words(reason: Reason) -> str:
    """The rebuilt records carry today's sentence as the key."""
    return reason.key


def points(numbers: list[float]) -> list[Place]:
    return list(zip(numbers[::2], numbers[1::2], strict=True))


def given_for(row: dict[str, Any]) -> dict[str, Any]:
    """What a constructor needs, from a row of today's file. The frame is made up from four corners."""
    line = row["kind"] == "road"
    shape = LineString if line else Polygon
    renamed = {"maker", "g", "hist", "kind", "holes"}
    given = {key: value for key, value in row.items() if key not in renamed}
    given["by"] = Source(SORTS.get(row["maker"], Mover.ACTOR), row["maker"])
    given["cause"] = Reason(row["cause"])
    if "why" in row:
        given["why"] = Reason(row["why"])
    holes = [points(hole) for hole in row.get("holes", [])]
    given["geom"] = shape(points(row["g"])) if line else Polygon(points(row["g"]), holes)
    given["was"] = [Earlier(until, shape(points(numbers))) for until, numbers in row.get("was", [])]
    if "empty" in row:
        given["empty"] = [Vacancy(*years) for years in row["empty"]]
    if "door" in row:
        given["door"] = tuple(row["door"])
    if line:
        given["grade"] = [GradeChange(*change) for change in row["grade"]]
        given["traffic"] = [TrafficCount(*count) for count in row["hist"]]
    if row["kind"] == "plot":
        first, second, third, fourth = points(row["g"])[:4]
        given["frame"] = Frame(first, second, fourth, third)
    return given


def read(town: str) -> list[dict[str, Any]]:
    return json.loads((ROOT / "web" / f"{town}.json").read_text(encoding="utf-8"))


def telling(rows: list[dict[str, Any]], kind: str) -> dict[str, Any]:
    """The first record of a kind that shows the most keys, in few points."""
    of_kind = [row for row in rows if row["kind"] == kind and len(row["g"]) <= 12 and "end" in row]
    return max(of_kind, key=lambda row: (len(row), -row["id"]))


def short(value: object) -> str:
    """A value as JSON, with long lists cut."""
    if isinstance(value, list) and len(value) > 4 and all(isinstance(part, int | float) for part in value):
        return f"[{', '.join(map(str, value[:4]))}, ... {len(value)} numbers]"
    if isinstance(value, list) and value and isinstance(value[0], list):
        more = f", ... {len(value)} in all" if len(value) > 2 else ""
        return f"[{', '.join(map(short, value[:2]))}{more}]"
    return json.dumps(value)


def show_records() -> None:
    models = {"plot": ModelPlot, "building": ModelBuilding, "road": ModelRoad}
    classes: dict[str, type[Record[Any]]] = {
        "plot": kinds.Plot,
        "building": kinds.Building,
        "road": kinds.Road,
    }
    for town, kind in EXAMPLES:
        today = telling(read(town), kind)
        given = given_for(today)
        now = to_saved(classes[kind](**given), words)
        model = models[kind](**given).saved(words)
        print(
            f"\n### {kind} {today['id']} of web/{town}.json. The model saves the same: {plain(model) == now}"
        )
        print(f"{'key':9} {'today':62} new")
        for key in [*today, *(key for key in now if key not in today)]:
            old = short(today[key]) if key in today else "-"
            new = short(now[key]) if key in now else "-"
            print(f"{key:9} {old:62} {'same' if old == new else new}")


def plain(value: Any) -> Any:  # noqa: ANN401
    """Tuples as lists, as they are in JSON."""
    return json.loads(json.dumps(value))


def show_makers() -> None:
    makers: Counter[str] = Counter()
    made: dict[str, Counter[str]] = {}
    for path in sorted((ROOT / "web").glob("*.json")):
        for row in json.loads(path.read_text(encoding="utf-8")):
            if "id" in row:
                makers[row["maker"]] += 1
                made.setdefault(row["maker"], Counter())[row["kind"]] += 1
    print(f"\n### Makers of the {makers.total()} records in web/")
    for maker, number in makers.most_common():
        print(f"{number:6} {maker:38} {', '.join(f'{kind} {many}' for kind, many in made[maker].items())}")


# ---- What is refused, and in which words

SQUARE = box(0, 0, 8, 30)
FRAME = Frame((0, 0), (8, 0), (0, 30), (8, 30))
GIVEN: dict[str, Any] = {
    "id": 12,
    "start": 1200,
    "by": Source(Mover.ACTOR, "household"),
    "cause": Reason("plot.busy_street"),
    "geom": SQUARE,
    "road": 3,
    "frame": FRAME,
}


def without(name: str) -> dict[str, Any]:
    return {key: value for key, value in GIVEN.items() if key != name}


MISTAKES: dict[str, dict[str, Any]] = {
    "no cause": without("cause"),
    "a misspelt name": {**GIVEN, "tarde": "tanner"},
    "a year as text": {**GIVEN, "start": "1200"},
    "two pieces as shape": {**GIVEN, "geom": MultiPolygon([SQUARE, box(20, 0, 28, 30)])},
    "an empty shape": {**GIVEN, "geom": Polygon()},
}


def outcome(make: Callable[..., object], given: dict[str, Any]) -> str:
    try:
        made: Any = make(**given)
    except (TypeError, ValueError) as error:
        return f"{type(error).__name__}: {error}"
    return f"taken, with start={made.start!r}"


def show_refusals() -> None:
    for name, given in MISTAKES.items():
        print(f"\n### {name}")
        print("dataclass:        ", outcome(kinds.Plot, given))
        print("pydantic, strict: ", outcome(ModelPlot, given))
        print("pydantic, default:", outcome(LooseModelPlot, given).splitlines()[0])


# ---- How two records with working data compare


def attempt(work: Callable[[], object]) -> str:
    try:
        return str(work())
    except (TypeError, ValueError) as error:
        return f"{type(error).__name__}: {str(error).splitlines()[0]}"


def show_unmarked() -> None:
    """What happens if somebody adds working data and forgets to say so."""

    def forgetful_class() -> object:
        @records.record("plot")
        class Forgetful(kinds.Plot):
            grid: float = 0.0

        return Forgetful

    class ForgetfulModel(ModelPlot):
        grid: float = 0.0

    print("\n### An attribute without a mark")
    print("dataclass:", attempt(forgetful_class))
    print("pydantic: saved with", list(ForgetfulModel(**GIVEN, grid=2.0).saved(words))[-2:])


def show_behaviour() -> None:
    print("\n### Two plots with the same values, each with its own map cells")
    for name, make in (("dataclass", kinds.Plot), ("pydantic", ModelPlot)):
        one, other = (make(**{**GIVEN, "cells": np.array([[1, 2], [1, 3]])}) for _ in range(2))
        print(f"{name}, one == other:", attempt(lambda one=one, other=other: one == other))
        print(f"{name}, len({{one, other}}):", attempt(lambda one=one, other=other: len({one, other})))
    schema = ModelPlot.model_json_schema(mode="serialization")
    print("\n### The schema pydantic makes for a saved plot")
    print("keys:", ", ".join(schema["properties"]))
    print("g:", json.dumps(schema["properties"]["g"]))


# ---- What it costs


def fastest(work: Callable[[], object]) -> float:
    """Milliseconds, the best of some rounds, with the garbage collector off."""
    times: list[float] = []
    for _ in range(ROUNDS):
        gc.collect()
        gc.disable()
        begun = time.perf_counter()
        made = work()
        times.append(time.perf_counter() - begun)
        gc.enable()
        del made
    return min(times) * 1000


def bytes_each(make: Callable[..., object], given: dict[str, Any]) -> float:
    tracemalloc.start()
    held = [make(**given) for _ in range(MANY)]
    size = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return size / len(held)


def assign(things: list[Any]) -> None:
    for thing in things:
        thing.end = 1300


def show_costs() -> None:
    makers: list[tuple[str, Callable[..., Any], dict[str, Any]]] = [
        ("a dict, as today", dict, GIVEN),
        ("dataclass", kinds.Plot, GIVEN),
        ("pydantic, strict", ModelPlot, GIVEN),
        ("pydantic, strict, and on assignment", GuardedModelPlot, GIVEN),
    ]
    print(f"\n### {MANY} plots, in milliseconds, best of {ROUNDS}")
    print(f"{'':40} {'build':>8} {'set end':>8} {'save':>8} {'bytes each':>11}")
    for name, make, given in makers:
        build = fastest(lambda make=make, given=given: [make(**given) for _ in range(MANY)])
        size = bytes_each(make, given)
        if make is dict:
            print(f"{name:40} {build:8.0f} {'':8} {'':8} {size:11.0f}")
            continue
        things = [make(**given) for _ in range(MANY)]
        setting = fastest(lambda things=things: assign(things))
        if make is kinds.Plot:
            saving = fastest(lambda things=things: [to_saved(thing, words) for thing in things])
        else:
            saving = fastest(lambda things=things: [thing.saved(words) for thing in things])
        print(f"{name:40} {build:8.0f} {setting:8.1f} {saving:8.0f} {size:11.0f}")


def code_lines(*things: Any) -> int:  # noqa: ANN401
    """Lines that are neither empty nor a docstring."""
    texts = [inspect.getsource(thing).splitlines() for thing in things]
    return sum(1 for text in texts for line in text if line.strip() and not line.strip().startswith('"""'))


def show_lines() -> None:
    print("\n### Lines, without docstrings")
    print("Road, Plot, Building as dataclasses:", code_lines(kinds.Road, kinds.Plot, kinds.Building))
    print("Road, Plot, Building with pydantic: ", code_lines(ModelRoad, ModelPlot, ModelBuilding))
    print("What the dataclasses stand on, townkit/kernel/records.py:", code_lines(records))
    print("What the models stand on, here:", code_lines(Model, *SERIALIZERS))


if __name__ == "__main__":
    print("pydantic", pydantic.VERSION)
    show_records()
    show_makers()
    show_refusals()
    show_unmarked()
    show_behaviour()
    show_costs()
    show_lines()
