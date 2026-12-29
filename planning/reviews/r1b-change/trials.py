"""What pyright finds in four forms of `tx.add`, changing at once against drafts, and what acts cost.

PYTHONPATH=. python planning/reviews/r1b-change/trials.py
"""

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import Any

import forms
from examples import Flat, clear
from shapely import LineString, Point, Polygon, STRtree, box

from townkit.common.frame import Frame
from townkit.common.kinds import Building, Gate, Plot, Road, Wall
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction, copy_of
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source
from townkit.kernel.store import Entry
from townkit.kernel.world import World

RULER = Source(Mover.ACTOR, "ruler")
RAIDS = Reason("wall.raised")

# ---- 1. The forms of tx.add


def lines_with_errors() -> dict[int, str]:
    run = [sys.executable, "-m", "pyright", "--outputjson", str(Path(forms.__file__))]
    report = json.loads(subprocess.run(run, capture_output=True, text=True, check=False).stdout)
    return {
        found["range"]["start"]["line"] + 1: found["message"].splitlines()[0]
        for found in report["generalDiagnostics"]
        if found["severity"] == "error"
    }


def outcome(attempt: Callable[[], object]) -> str:
    try:
        attempt()
    except (TypeError, ValueError) as error:
        return f"{type(error).__name__}: {error}"
    return "taken"


def compare_forms() -> None:
    errors = lines_with_errors()
    with forms.tx:
        for form, planted in forms.FORMS.items():
            print(form)
            for mistake, attempt in planted.items():
                print(f"  {mistake:21} pyright: {errors.get(attempt.__code__.co_firstlineno, '-')}")
                print(f"  {'':21} run:     {outcome(attempt)}")


# ---- 2. Changing at once, against drafts


class Drafts:
    """The other way, of task 1.3: an act changes copies, and the world takes them in at the end."""

    def __init__(self, world: World) -> None:
        self.ask = Ask(world._store)  # pyright: ignore[reportPrivateUsage]
        self.copies: dict[int, Entry] = {}

    def reshape(self, plot: Plot, geom: Polygon) -> Plot:
        draft = copy_of(plot)
        draft.geom = geom
        self.copies[plot.id] = draft
        return draft


def one_plot() -> tuple[World, Plot]:
    world = World(Flat(), Clock(first=1200, last=1300, step=100), seed=1)
    with world.act(by=RULER, why=RAIDS) as tx:
        street = tx.add(Road, geom=LineString([(0, 0), (90, 0)]))
        frame = Frame((0, 0), (20, 0), (0, 20), (20, 20))
        tx.add(Plot, geom=box(0, 0, 20, 20), frame=frame, road=street.id)
    return world, world.ask.standing(Plot)[0]


def cut_back_and_build(tx: Transaction | Drafts, plot: Plot) -> Polygon:
    """Half of the plot is taken, and a house is laid out on what is left. The natural way to write it."""
    tx.reshape(plot, box(0, 0, 10, 20))
    return plot.geom.buffer(-1)


def compare_ways() -> None:
    left = box(0, 0, 10, 20)
    for name in ("at once", "drafts"):
        world, plot = one_plot()
        street = world.ask.find(Road, plot.road)
        meanwhile: list[STRtree] = []
        print(name)
        with world.act(by=RULER, why=RAIDS) as act:
            house = cut_back_and_build(act if name == "at once" else Drafts(world), plot)
            off = house.difference(left).area
            seen = world.ask.standing(Plot)[0].geom
            meanwhile.append(STRtree([seen]))
            street.title = "Forgotten"  # the slip: without tx.change
            print(f"  the house, laid out from the plot in hand:  {off:.0f} m2 off the plot")
            print(f"  the plot, for a helper that asks the world: {seen.area:.0f} m2, and 200 are left")
            act.give_up("no reason")
        index = meanwhile[0].geometries[0].area
        print(f"  given up: an index made meanwhile has {index:.0f} m2, the plot {plot.geom.area:.0f}")
        print(f"  given up: a title set without tx.change is {street.title}")


# ---- 3. What acts cost


def large_world() -> World:
    """50 streets with 32 plots and houses each, and some sheds: 3,500 records that stand."""
    world = World(Flat(), Clock(first=1200, last=1300, step=100), seed=1)
    with world.act(by=RULER, why=RAIDS) as tx:
        for row in range(50):
            south = row * 30.0
            street = tx.add(Road, geom=LineString([(0, south), (400, south)]))
            for number in range(32):
                west = number * 12.0
                east = west + 12
                frame = Frame((west, south + 2), (east, south + 2), (west, south + 28), (east, south + 28))
                outline = box(west, south + 2, east, south + 28)
                plot = tx.add(Plot, geom=outline, frame=frame, road=street.id)
                for shed in range(2 if row * 32 + number < 250 else 1):
                    walls = box(west + 1, south + 3 + 12 * shed, west + 11, south + 13 + 12 * shed)
                    tx.add(Building, geom=walls, plot=plot.id, material="timber", use="house", floors=1)
    world.advance()
    return world


def raise_wall(tx: Transaction) -> None:
    """A wall right through the town: some 50 plots and their houses go, and as many plots are cut back."""
    line = LineString([(203, -10), (203, 1490)])
    tx.add(Wall, title="Wall", material="stone", geom=line)
    clear(tx, line.buffer(7), Reason("plot.in_the_way"))
    for street in tx.ask.standing(Road):
        tx.add(Gate, title="Gate", geom=Point(203, street.geom.coords[0][1]))


def best(rounds: int, attempt: Callable[[], float]) -> str:
    return f"{min(attempt() for _ in range(rounds)) * 1000:8.2f} ms"


def spatial_index(world: World) -> STRtree:
    return STRtree([one.geom for one in world.ask.standing(Record)])


def copies(world: World) -> list[Record[Any]]:
    return [copy_of(one) for one in world.ask.standing(Record)]


def clocked(work: Callable[[], object]) -> float:
    begin = perf_counter()
    work()
    return perf_counter() - begin


def end_of_act(world: World, *, give_up: bool) -> float:
    """The time from the last change until the act is over."""
    begin = 0.0
    with world.act(by=RULER, why=RAIDS) as tx:
        raise_wall(tx)
        begin = perf_counter()
        if give_up:
            tx.give_up("no money")
    return perf_counter() - begin


def body_of_act(world: World) -> float:
    time = 0.0
    with world.act(by=RULER, why=RAIDS) as tx:
        time = clocked(lambda: raise_wall(tx))
        tx.give_up("only to see how long it takes")
    return time


def measure() -> None:
    world = large_world()
    trial = large_world()
    end_of_act(trial, give_up=False)
    act = trial.history.acts[-1]
    standing = len(world.ask.standing(Record))
    print(f"{standing} records stand")
    print(f"the act adds {len(act.added)}, ends {len(act.ended)} and reshapes {len(act.reshaped)}")
    print("  the work of the act itself         ", best(5, lambda: body_of_act(world)))
    print("  its end, when it is carried out    ", best(5, lambda: end_of_act(large_world(), give_up=False)))
    print("  its end, when it is given up       ", best(20, lambda: end_of_act(world, give_up=True)))
    print("  for scale, a copy of every record  ", best(5, lambda: clocked(lambda: copies(world))))
    print("  for scale, a spatial index of all  ", best(5, lambda: clocked(lambda: spatial_index(world))))
    print(
        f"{len(world.ask.standing(Record))} stand after that. Acts in the history: {len(world.history.acts)}"
    )


def main() -> None:
    print("---- The forms of tx.add")
    compare_forms()
    print("\n---- At once, or drafts")
    compare_ways()
    print("\n---- What an act costs")
    measure()


if __name__ == "__main__":
    main()
