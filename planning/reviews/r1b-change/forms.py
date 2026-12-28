"""Four ways to write `tx.add`, each with the same mistakes planted. For review R1.b.

`trials.py` runs pyright on this file, and then runs each mistake. The first way is the real one. The other
three have a stand-in here. Their wall must be given its id, year, source and cause, as before this task.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, TypedDict

from shapely import LineString, box

from townkit.common.kinds import Wall
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Saved, Source, record
from townkit.kernel.world import World

RULER = Source(Mover.ACTOR, "ruler")
RAIDS = Reason("wall.raised")
LINE = LineString([(0, 0), (90, 0)])
SQUARE = box(0, 0, 9, 9)


class New(TypedDict):
    id: int
    start: int
    by: Source
    cause: Reason


@record("wall")
class WholeWall(Record[LineString]):
    id: Saved[int]
    start: Saved[int]
    by: Saved[Source] = field(metadata={"key": "maker"})
    cause: Saved[Reason]
    title: Saved[str]
    material: Saved[str]


@dataclass(kw_only=True)
class StampedWall:
    stamp: New
    title: str
    material: str
    geom: LineString


class StandIn:
    """What the other three ways need of a transaction."""

    def new(self) -> New:
        return New(id=0, start=1200, by=RULER, cause=RAIDS)

    def put[Kind](self, thing: Kind) -> Kind:
        return thing

    def add_any[Kind](self, kind: type[Kind], **values: Any) -> Kind:  # noqa: ANN401
        return kind(**self.new(), **values)


@dataclass
class Flat:
    width: float = 100.0
    height: float = 100.0


tx = World(Flat(), Clock(first=1200, last=1300, step=10), seed=1).act(by=RULER, why=RAIDS)
other = StandIn()

type Planted = dict[str, Callable[[], object]]

# One mistake to a line, for pyright names the line.
# fmt: off
# ruff: noqa: E501
CLASS_AND_NAMES: Planted = {
    "no mistake": lambda: tx.add(Wall, title="Wall", material="stone", geom=LINE),
    "a misspelt name": lambda: tx.add(Wall, title="Wall", material="stone", geom=LINE, tilte="Wall"),
    "a missing name": lambda: tx.add(Wall, title="Wall", geom=LINE),
    "a wrong type": lambda: tx.add(Wall, title="Wall", material=3, geom=LINE),
    "a wrong shape": lambda: tx.add(Wall, title="Wall", material="stone", geom=SQUARE),
    "made without the act": lambda: Wall(title="Wall", material="stone", geom=LINE),
}
UNPACKED: Planted = {
    "no mistake": lambda: other.put(WholeWall(**other.new(), title="Wall", material="stone", geom=LINE)),
    "a misspelt name": lambda: other.put(WholeWall(**other.new(), title="Wall", material="stone", geom=LINE, tilte="")),
    "a missing name": lambda: other.put(WholeWall(**other.new(), title="Wall", geom=LINE)),
    "a wrong type": lambda: other.put(WholeWall(**other.new(), title="Wall", material=3, geom=LINE)),
    "a wrong shape": lambda: other.put(WholeWall(**other.new(), title="Wall", material="stone", geom=SQUARE)),
    "made without the act": lambda: other.put(WholeWall(title="Wall", material="stone", geom=LINE)),
    "made and not put in": lambda: WholeWall(**other.new(), title="Wall", material="stone", geom=LINE),
}
STAMPED: Planted = {
    "no mistake": lambda: other.put(StampedWall(stamp=other.new(), title="Wall", material="stone", geom=LINE)),
    "a misspelt name": lambda: other.put(StampedWall(stamp=other.new(), title="", material="", geom=LINE, tilte="")),
    "a missing name": lambda: other.put(StampedWall(stamp=other.new(), title="Wall", geom=LINE)),
    "a wrong type": lambda: other.put(StampedWall(stamp=other.new(), title="Wall", material=3, geom=LINE)),
    "a wrong shape": lambda: other.put(StampedWall(stamp=other.new(), title="Wall", material="", geom=SQUARE)),
    "made without the act": lambda: other.put(StampedWall(title="Wall", material="stone", geom=LINE)),
    "made and not put in": lambda: StampedWall(stamp=other.new(), title="Wall", material="stone", geom=LINE),
}
ANY_NAMES: Planted = {
    "no mistake": lambda: other.add_any(WholeWall, title="Wall", material="stone", geom=LINE),
    "a misspelt name": lambda: other.add_any(WholeWall, title="Wall", material="stone", geom=LINE, tilte="Wall"),
    "a missing name": lambda: other.add_any(WholeWall, title="Wall", geom=LINE),
    "a wrong type": lambda: other.add_any(WholeWall, title="Wall", material=3, geom=LINE),
    "a wrong shape": lambda: other.add_any(WholeWall, title="Wall", material="stone", geom=SQUARE),
    "made without the act": lambda: WholeWall(title="Wall", material="stone", geom=LINE),
}
# fmt: on

FORMS: dict[str, Planted] = {
    "tx.add(Wall, title=...)": CLASS_AND_NAMES,
    "tx.put(Wall(**tx.new(), title=...))": UNPACKED,
    "tx.put(Wall(stamp=tx.new(), title=...))": STAMPED,
    "tx.add(Wall, title=...), names not typed": ANY_NAMES,
}
