"""Every output and number that the README of review R3.b quotes. Some 40 seconds, and 10 more with a browser.

PYTHONPATH=. python planning/reviews/r3b-turn/trials.py [NAMES OF TRIALS]
PYTHONPATH=. python planning/reviews/r3b-turn/trials.py the_picture --viewer     # needs node and playwright
"""

import importlib
import inspect
import json
import subprocess
import sys
import tempfile
import time
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import fields, replace
from pathlib import Path
from typing import Any

import numpy as np

from packs.sites.river import green_valley
from tests.common import hand_made_world as hand_made
from tests.model.small_world import make_street, put_heart
from tests.model.stand_ins import arrive, founded
from tests.model.test_turn import COMMUNE, RULER, a_run, lanes
from tests.model.toy_times import (
    ARRIVALS,
    PEOPLE,
    QUIET,
    SICKLY,
    TRADE,
    Fire,
    Plague,
    RestlessBank,
    Wear,
    by_the_stream,
)
from townkit.common.consequences import InATown
from townkit.common.fields import fields_of_every_town
from townkit.common.households import Household, home_of
from townkit.common.kinds import Building, Plot, Road
from townkit.ground.site import MapSize
from townkit.kernel.clock import Clock
from townkit.kernel.export import save
from townkit.kernel.reasons import Reason, Sentences
from townkit.kernel.records import Mover
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts
from townkit.model.fabric import Fabric, Piece
from townkit.model.fields import Fields
from townkit.model.times import Context, Measures
from townkit.model.turn import Run

HERE = Path(__file__).parent
SEED = 14
"""A town in which the stream and the plague both come, with some years between them."""

# ---- The contracts and the turn, as they are in the code


def the_turn() -> None:
    lines = inspect.getsource(Run.turn).rstrip()
    print(lines)
    print(f"{len(lines.splitlines())} lines")


def what_each_is_handed() -> None:
    print("Fabric:", [one.name for one in fields(Fabric)], "a piece:", list(Piece._fields))
    print("Measures:", [one.name for one in fields(Measures)])
    print(inspect.getsource(RestlessBank))
    print(inspect.getsource(Plague))


# ---- What the town did afterwards


def the_town(seed: int = SEED) -> Run:
    return by_the_stream(nature=(RestlessBank(),), context=SICKLY, seed=seed)


def afterwards() -> None:
    run = the_town()
    print("year households homeless plots empty streets  what came")
    run.turn()
    while run.world.clock.now < run.world.clock.last:
        run.world.advance()
        run.turn()
        ask, year = run.world.ask, run.world.year
        there = ask.standing(Household)
        plots = ask.standing(Plot)
        now = [act for act in run.world.history.acts if act.year == year]
        came = [
            f"{act.by.name}: {summed_up(run.world, act.ended)}"
            for act in now
            if act.by.mover is not Mover.ACTOR and act.why.key != "arriving"
        ]
        begun = sum(plot.start == year for plot in ask.ever(Plot))
        homeless = sum(home_of(ask, one) is None for one in there)
        empty = sum(not plot.is_lived_on for plot in plots)
        print(
            f"{year} {len(there):7} {homeless:8} {len(plots):6} {empty:5} {len(ask.standing(Road)):6}  "
            f"{'; '.join(came)}{'; then ' + str(begun) + ' new plots' if came else ''}"
        )


def summed_up(world: World, ended: Sequence[int]) -> str:
    of_kind = {
        one.id: kind.__name__.lower()
        for kind in (Household, Plot, Building, Road)
        for one in world.ask.ever(kind)
    }
    kinds = Counter(of_kind[one] for one in ended)
    return ", ".join(f"{count} {kind}" for kind, count in kinds.items()) or "nobody and nothing"


def who_answers_when() -> None:
    """Of those whom the stream drives out, how many still have no home at the end of the same turn."""
    driven = still = 0
    for seed in range(1, 25):
        run = by_the_stream(nature=(RestlessBank(often=15),), seed=seed)
        run.turn()
        while run.world.clock.now < run.world.clock.last:
            run.world.advance()
            run.turn()
            ask, year = run.world.ask, run.world.year
            taken = [one for one in ask.ever(Plot) if one.end == year]
            driven += sum(one.why is not None and one.why.key == "restless_bank" for one in taken)
            still += sum(home_of(ask, one) is None for one in ask.standing(Household))
    print(f"homes the stream took in 24 towns: {driven}; without a home at the end of a turn: {still}")


# ---- How often


def the_rulers_share() -> None:
    print("lanes in 6 times 3000 years, one wanted each turn")
    print("turn, of the commune, of the ruler, his share, cut in how many turns")
    for step in (2, 5, 10, 20):
        runs = [a_run(COMMUNE, RULER, step=step, seed=seed, last=4000) for seed in range(6)]
        cut = Counter(who for run in runs for _, who in lanes(run))
        share, turns = cut["the ruler"] / cut.total(), len(runs) * (3000 / step + 1)
        print(f"{step:3} {cut['the commune']:5} {cut['the ruler']:5} {share:5.0%} {cut.total() / turns:5.0%}")


# ---- How little hangs on what


def whose_draws_move() -> None:
    def acts(*, context: Context = SICKLY, fire: bool = True) -> list[tuple[int, str]]:
        on_fabric = (Fire(), Wear()) if fire else (Wear(),)
        run = by_the_stream(nature=(RestlessBank(),), on_fabric=on_fabric, context=context, seed=SEED)
        run.to_the_end()
        return [(act.year, act.by.name) for act in run.world.history.acts if act.by.mover is not Mover.ACTOR]

    whole = acts()
    one_more = replace(SICKLY, conditions=(replace(TRADE, name="piety"), ARRIVALS, TRADE))
    print("one more condition: the same history?", acts(context=one_more) == whole)
    without = acts(fire=False)
    stream = [one for one in whole if one[1] == "the stream"]
    alone = [one for one in without if one[1] == "the stream"]
    print("the stream, with and without fire in the town:", stream, alone)


# ---- Speed


FULL_SIZE = MapSize(width=1400, height=1000, cell=4)
NOBODY_COMES = replace(QUIET, shocks=())


def speed() -> None:
    small = by_the_stream(
        nature=(RestlessBank(),), on_fabric=(Fire(), Wear()), context=NOBODY_COMES, last=1300
    )
    of_a_turn("a small valley, 1,260 cells", small)
    of_a_turn("a river valley, 87,500 cells", on_the_river())


def of_a_turn(what: str, run: Run) -> None:
    """The same town with nobody in it, then with 100 households, then while ten more come in each turn."""
    print(f"{what}: ms in a turn, the middle one and the longest of 10")
    [cohort] = run.world.ask.standing(Actor)
    states = (("nobody", 0, 0), ("100 households", 100, 0), ("and ten more each turn", 0, 10))
    for state, first, each in states:
        if first:
            arrive(run.world, cohort, first)
        took: list[float] = []
        run.turn()
        for _ in range(10):
            run.world.advance()
            if each:
                arrive(run.world, cohort, each)
            begun = time.perf_counter()
            run.turn()
            took.append(1000 * (time.perf_counter() - begun))
        print(f"  {state:24} {float(np.median(took)):6.1f} {max(took):6.1f}")


def on_the_river() -> Run:
    """Five streets of 800 m by the ford of a real site."""
    land = green_valley().make(seed=1, size=FULL_SIZE)
    world = World(land.ground, Clock(first=1000, last=1300, step=5), seed=1)
    x, y = land.start
    for number in range(5):
        make_street(world, (x - 400, y + 60 * number), (x + 400, y + 60 * number), through=20)
    put_heart(world, (x, y))
    founded(world, PEOPLE)
    return Run(
        world,
        nature=(RestlessBank(),),
        on_fabric=(Fire(), Wear()),
        context=NOBODY_COMES,
        sorts=ActorSorts("the toy culture", [PEOPLE]),
        fields=Fields(fields_of_every_town()),
        consequences=InATown(),
    )


# ---- The picture


def the_picture() -> None:
    run = the_town()
    with run.world.act(by=hand_made.TRAVELLERS, why=Reason("begin.title")) as tx:
        tx.tell(Reason("begin.title"), Reason("begin.note"))
    run.to_the_end()
    words = Sentences()
    told = ("begin.title", "begin.note")
    words.add("the hand-made town", {key: hand_made.WORDS(Reason(key)) for key in told})
    words.add("the streets", {"plot.wanted": "It was there at the start"})
    words.add("nature", RestlessBank().sentences())
    for shock in SICKLY.shocks:
        words.add(str(shock), shock.sentences())
    words.add("the toy culture", ActorSorts("the toy culture", [PEOPLE]).sentences())
    folder = Path(tempfile.mkdtemp())
    town = folder / "millford.json"
    save(run.world, town, words, hand_made.META, hand_made.land_rows())
    lost = [row for row in json.loads(town.read_text(encoding="utf-8")) if row["kind"] == "lost"]
    print("lost ground:", [(row["start"], row["end"], row["title"], row["cause"]) for row in lost])
    rules: Any = importlib.import_module("tests.rules")
    print("tests/rules.py finds:", rules.problems(rules.from_file(town)) or "nothing")
    if "--viewer" in sys.argv:
        script = str(HERE / "viewer.cjs")
        subprocess.run(["node", script, str(HERE.parents[2] / "web"), str(town), str(folder)], check=True)
        print(f"pictures in {folder}")


TRIALS: Sequence[Callable[[], None]] = (
    the_turn,
    what_each_is_handed,
    afterwards,
    who_answers_when,
    the_rulers_share,
    whose_draws_move,
    speed,
    the_picture,
)

if __name__ == "__main__":
    asked = [name for name in sys.argv[1:] if not name.startswith("--")]
    for trial in TRIALS:
        if not asked or trial.__name__ in asked:
            print(f"\n==== {trial.__name__}")
            trial()
