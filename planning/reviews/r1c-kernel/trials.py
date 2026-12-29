"""The outputs and the numbers that the README of review R1.c quotes. Some 5 seconds.

PYTHONPATH=. python planning/reviews/r1c-kernel/trials.py
"""

import json
import tempfile
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from shapely import Point, Polygon, box

from tests.common import hand_made_world as hand_made
from townkit.common.frame import Frame
from townkit.common.kinds import Plot, Road, Wall
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability, Contract, check_contracts
from townkit.kernel.change import Act, Check
from townkit.kernel.clock import Clock
from townkit.kernel.export import save
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Link, Mover, Record, Saved, Source, record
from townkit.kernel.schema import schema_of
from townkit.kernel.views import view
from townkit.kernel.world import World

SOMEBODY = Source(Mover.ACTOR, "somebody")
DUG = Reason("dug")


def new_world(checks: Sequence[Check] = ()) -> World:
    return World(hand_made.LAND.ground, Clock(first=1000, last=1300, step=10), seed=1, checks=checks)


def milliseconds(work: Callable[[], object], rounds: int = 20) -> float:
    """The best of several rounds."""
    best = float("inf")
    for _ in range(rounds):
        begun = time.perf_counter()
        work()
        best = min(best, time.perf_counter() - begun)
    return best * 1000


# ---- Refusals by capability

FLOW = Capability("feature.flow", "water that runs one way")
SHORE = Capability("feature.shore", "the edge of a sea")
CROSSING = Capability("feature.crossing", "a place where water can be crossed")
TRADE = Capability("centre.trade", "a place where people buy and sell")


def refusals() -> None:
    harbour = Contract("the site 'harbour'", provides=[SHORE, CROSSING])
    parts = [
        harbour,
        Contract("the project 'charter_market'", provides=[TRADE]),
        Contract("the field 'flow.below', for the craft 'tanner'", requires=[FLOW]),
        Contract("the project 'bridge'", requires=[CROSSING]),
    ]
    for attempt in (lambda: check_contracts(parts), lambda: harbour.has("feature.flow")):  # type: ignore[arg-type]
        try:
            attempt()
        except (LookupError, TypeError) as refusal:
            print(f"{type(refusal).__name__}: {refusal}\n")


# ---- Below the ground


@record("void")
class Void(Record[Polygon]):
    level: Saved[int]


@record("stair")
class Stair(Record[Point]):
    upper: Saved[Link]
    lower: Saved[Link]


def below_the_ground() -> None:
    world = new_world()
    hall = box(0, 0, 10, 10)
    with world.act(by=SOMEBODY, why=DUG) as tx:
        upper = tx.add(Void, geom=hall, level=-1)
        lower = tx.add(Void, geom=hall, level=-2)
        tx.add(Stair, geom=Point(5, 5), upper=upper.id, lower=lower.id)
    print("near the upper void, 0 metres:", world.ask.near(Void, hall, 0))
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "world.json"
        save(world, path, lambda reason: reason.key)
        rows = json.loads(path.read_text(encoding="utf-8"))
    print("the stair:", {key: rows[3][key] for key in ("upper", "lower", "g")})
    sloping = Polygon([(20, 0, -4), (30, 0, -4), (30, 9, -6), (20, 9, -6)])
    try:
        with world.act(by=SOMEBODY, why=DUG) as tx:
            tx.add(Void, geom=sloping, level=-1)
    except ValueError as refusal:
        print("a sloping floor:", refusal)


# ---- Views, checks and people


def many_plots(count: int, checks: Sequence[Check] = ()) -> World:
    world = new_world(checks)
    with world.act(by=SOMEBODY, why=DUG) as tx:
        tx.add(Road, geom=hand_made.HIGH_STREET)
    for _ in range(count):
        add_plot(world)
    return world


def add_plot(world: World) -> None:
    """Somewhere on a lattice. No check of the town is asked, so they may lie anywhere."""
    line, column = divmod(len(world.ask.ever(Plot)), 60)
    x, y = column * 7.0, line * 6.0
    frame = Frame((x, y), (x + 6, y), (x, y + 5), (x + 6, y + 5))
    with world.act(by=SOMEBODY, why=DUG) as tx:
        tx.add(Plot, geom=hand_made.part_of(frame, (0, 1), (0, 1)), frame=frame, road=0)


def views_by_kind() -> None:
    """How often a view is worked out when forty plots are taken in one turn, and it is asked before each."""
    worked_out = {"streets": 0, "streets and plots": 0}

    @view(depends=(Road, Wall))
    def by_streets(ask: Ask) -> int:
        worked_out["streets"] += 1
        return len(ask.standing(Road))

    @view(depends=(Road, Wall, Plot))
    def by_streets_and_plots(ask: Ask) -> int:
        worked_out["streets and plots"] += 1
        return len(ask.standing(Plot))

    world = many_plots(100)
    for _ in range(40):
        world.ask.view(by_streets)
        world.ask.view(by_streets_and_plots)
        add_plot(world)
    print("40 plots taken; a view that reads each of these was worked out so often:", worked_out)


def speeds() -> None:
    world = many_plots(3000)
    middle = box(200, 140, 210, 150)
    world.ask.near(Plot, middle, 15)
    asked = milliseconds(lambda: world.ask.near(Plot, middle, 15))
    looped = milliseconds(lambda: [one for one in world.ask.standing(Plot) if one.geom.dwithin(middle, 15)])
    print(f"3000 plots: ask.near {asked:.1f} ms, a loop over all {looped:.1f} ms")
    plain = milliseconds(lambda: add_plot(world))
    checked = many_plots(3000, checks=[hand_made.faces_a_street])
    slow = milliseconds(lambda: add_plot(checked))
    print(f"an act that adds one plot: {plain:.2f} ms, and with one check over all plots {slow:.2f} ms")


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Cohort(Group):
    homeless: int = 0
    means: NDArray[np.float64]


def a_cohort() -> None:
    world = new_world()
    with world.act(by=SOMEBODY, why=DUG) as tx:
        tx.add(Cohort, name="households", means=np.zeros(3))
    cohort = world.ask.standing(Cohort)[0]
    while world.clock.now < world.clock.last:
        world.advance()
        with world.act(by=SOMEBODY, why=DUG) as tx:
            tx.change(cohort).homeless += 1
    print(f"a cohort whose number changes in each of {world.clock.turns} turns: ", end="")
    print(f"{len(world.history.acts)} acts in the history")
    try:
        with world.act(by=SOMEBODY, why=DUG) as tx:
            tx.change(cohort).means = np.ones(3)
    except ValueError as error:
        print(f"an array on it that changes: {error}")


def not_caught() -> None:
    world = many_plots(1)
    [plot] = world.ask.standing(Plot)
    before = len(world.history.acts)
    plot.trade = "tanner"
    print(f"set without tx: trade is {plot.trade}, acts that say so: {len(world.history.acts) - before}")


def a_check_that_fails() -> None:
    def no_more_than_two(ask: Ask, act: Act) -> str | None:
        return f"{len(ask.standing(Plot))} plots stand" if len(ask.standing(Plot)) > 2 else None

    try:
        many_plots(3, checks=[no_more_than_two])
    except Exception as error:
        print(f"{type(error).__name__}: {error}")


if __name__ == "__main__":
    refusals()
    a_check_that_fails()
    below_the_ground()
    views_by_kind()
    speeds()
    a_cohort()
    not_caught()
    print(json.dumps(schema_of([Wall])["$defs"], indent=1).split('"wall": ')[1])
