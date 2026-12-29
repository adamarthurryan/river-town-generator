"""Every output and number that the README of review R3.a quotes. Some 30 seconds, and 5 more with a browser.

PYTHONPATH=. python planning/reviews/r3a-actors/trials.py [NAMES OF TRIALS]
"""

import importlib
import inspect
import json
import math
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
from shapely import Point

from tests.common import hand_made_world as hand_made
from tests.ground.hand_made_sites import valley
from tests.model.small_world import add_plot, crossroads, found_centre, make_street, put_heart
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from tests.model.toy_projects import BuildChapel, DigOn, DigStone, TakePlace
from townkit.common.centres import HEART, TRADE
from townkit.common.fields import Near, Passers, Steepness
from townkit.common.households import Household, Households, home_of, move_in
from townkit.common.kinds import Building, Compound, Heart, Plot, Road
from townkit.common.walking import ON_FOOT
from townkit.ground.field import Places
from townkit.ground.site import MapSize
from townkit.kernel.change import Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.export import save
from townkit.kernel.reasons import Reason, Sentences
from townkit.kernel.records import Record
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts, Aim, Body
from townkit.model.causes import above, none_stands
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Options, Project
from townkit.model.pursue import Best, Table, list_options, pursue
from townkit.model.wants import gather
from townkit.model.works import Works, finished

HERE = Path(__file__).parent

HOME = TakePlace(
    needs={"near.heart": 4.0, "traffic": 0.4, "neighbours": 0.5, "density": -1.2, "steepness": -9.0},
    because_of={
        "near.heart": "Close to the middle of the town",
        "traffic": "Frontage on a busy street",
        "neighbours": "Next to others who live here",
        "density": "Room to spare round about",
        "steepness": "Level ground",
    },
)
PEOPLE = Households(name="household", title="household", home=HOME)
PIOUS = above("piety", 0.5) & none_stands(Compound)
CHAPEL = Aim(name="chapel", project=BuildChapel(needs={"near.heart": 1.0}), when=PIOUS, patience=10)
PARISH = Body(name="parish", title="the parish", aims=(CHAPEL,))
SORTS = ActorSorts("the toy culture", [PEOPLE, PARISH])
WORDS = Sentences()
WORDS.add("the toy culture", SORTS.sentences())


def settled(turns: int, each: int) -> World:
    """A crossroads to which so many households have come in each of some turns."""
    world = crossroads()
    cohort = founded(world, PEOPLE)
    for _ in range(turns):
        arrive(world, cohort, each)
        respond(world, SORTS, {"piety": 0})
        world.advance()
    return world


# ---- One choice, as a table


def the_project() -> None:
    print(inspect.getsource(TakePlace))
    lines = inspect.getsource(TakePlace).splitlines()
    print(f"{len(lines)} lines, of which {sum(1 for line in lines if line.strip())} are not empty")


def one_table() -> None:
    """Six households have come. What does the next one weigh?"""
    world = settled(turns=1, each=6)
    [cohort] = world.ask.standing(Actor)
    arrive(world, cohort, 1)
    eyes = eyes_of(world, SORTS, {"piety": 0})
    [want] = gather(eyes)
    print(want)
    table = list_options(world, eyes, want, HOME)
    best = table.best(want.actor, HOME.weights)
    assert best is not None
    scores = best.scores
    ranked = np.argsort(-scores.total, kind="stable")
    shown = [*ranked[:4], ranked[len(ranked) // 2], ranked[-1]]
    print(f"{len(scores.total)} free lots. Each cell: value, share, lead")
    print("lot (east, south)  " + "".join(f"{name:>22}" for name in table.names) + "    score")
    for row in shown:
        lot = table.options.what[row]
        cells = [
            f"{value:8.2f}{share:7.2f}{lead:7.2f}"
            for value, share, lead in zip(
                scores.values[row], scores.shares[row], scores.leads[row], strict=True
            )
        ]
        won = "  <- taken" if row == best.row else ""
        where = f"{lot.middle[0]:.0f}, {lot.middle[1]:.0f}"
        print(f"{where:19}" + "".join(cells) + f"{scores.total[row]:9.2f}{won}")
    means = "".join(f"{mean:22.2f}" for mean in scores.shares.mean(axis=0))
    print(f"{'the mean share':19}{means}{scores.total.mean():9.2f}")
    [done] = pursue(world, eyes, want)
    household = world.ask.find(Household, done.who.id)
    plot = home_of(world.ask, household)
    assert plot is not None
    print(f"leading: {[(name, round(lead, 2)) for name, lead in scores.leading(best.place)]}")
    print(f"on the record: {plot!r}, by {plot.by.name}, cause {plot.cause.key}: {WORDS(plot.cause)}")


# ---- Reasons

COMPARED = {
    "near.heart": "Closer to the middle of the town than most free places",
    "traffic": "On a busier street than most free places",
    "neighbours": "With more neighbours than most free places",
    "density": "With more room round about than most free places",
    "steepness": "On more level ground than most free places",
}


@dataclass
class Told:
    """One choice, with what could be said of it."""

    options: int
    leading: list[tuple[str, float]]
    value: float
    decided: str | None

    @property
    def words(self) -> tuple[str, str, str]:
        """The sentence as built; always the plain one; and always the comparison."""
        if not self.leading:
            return HOME.because, HOME.because, HOME.because
        name = self.leading[0][0]
        built = HOME.because_of[self.decided] if self.decided else HOME.because
        return built, HOME.because_of[name], COMPARED[name]

    @property
    def second(self) -> float:
        """The lead of the second field as a share of the first."""
        return self.leading[1][1] / self.leading[0][1] if len(self.leading) > 1 else 0


def every_choice(work: Callable[[], object]) -> list[Told]:
    """Runs something, and notes each choice that is made meanwhile."""
    told: list[Told] = []
    ask_what_decided = Table.what_decided

    def noting(table: Table[Any], best: Best) -> str | None:
        decided = ask_what_decided(table, best)
        leading = best.scores.leading(best.place)
        value = float(best.scores.values[best.place, table.names.index(leading[0][0])]) if leading else 0
        told.append(Told(len(best.scores.total), leading, value, decided))
        return decided

    Table.what_decided = noting
    try:
        work()
    finally:
        Table.what_decided = ask_what_decided
    return told


def reasons() -> None:
    told = every_choice(lambda: settled(turns=9, each=12))
    print(f"{len(told)} choices, of {told[0].options} free lots at first and {told[-1].options} at the end")
    print("led by:", dict(Counter(one.leading[0][0] for one in told if one.leading)))
    print("on the record:", dict(Counter(one.words[0] for one in told)))
    untrue = [one for one in told if one.leading and one.decided is None]
    close = [one for one in told if one.second > 0.8]
    print(f"the leading number is not good: {len(untrue)} of {len(told)}")
    print(
        f"the second lead is more than 0.8 of the first: {len(close)}, more than 0.95: "
        f"{sum(one.second > 0.95 for one in told)}"
    )
    show("the first of all", told[0])
    show("two close together", max(told, key=lambda one: one.second))
    far = [one for one in untrue if one.leading[0][0] == "near.heart"]
    show("the leading field is still bad", min(far, key=lambda one: one.value))
    show("one option", max(told, key=lambda one: -one.options))


def what_is_good() -> None:
    """Where the better half of a field begins, for the numbers behind a plain sentence."""
    near, slope, traffic = Near(centre=HEART), Steepness(), Passers(walking=ON_FOOT)
    for homes in (10, 150):
        reach = near.reach + near.growth * math.sqrt(homes)
        print(f"close, among {homes} homes: a walk of less than {reach * math.log(2):.0f} m")
    print(f"level: a slope of less than {slope.free + sum(slope.runs) / 2:.0%}")
    print(f"busy: more than {math.expm1(sum(traffic.runs) / 2):.1f} who pass")


def show(title: str, one: Told) -> None:
    leads = ", ".join(f"{name} {lead:.2f}" for name, lead in one.leading[:3])
    built, plain, compared = one.words
    print(f"{title}: {one.options} options; leads: {leads or 'none'}; value of the first {one.value:.2f}")
    print(f"    as built:             {built}")
    print(f"    always the sentence:  {plain}")
    print(f"    always a comparison:  {compared}")


# ---- Works


def parish_runs(step: int, until: int, pious_until: int = 9999) -> tuple[World, Works]:
    world = crossroads(step)
    founded(world, PARISH)
    while True:
        respond(world, SORTS, {"piety": 1 if world.year < pious_until else 0})
        if world.year >= until:
            break
        world.advance()
    return world, world.ask.ever(Works)[0]


def print_works(world: World, works: Works) -> None:
    state = "finished" if works.finished else f"not finished, {len(works.plan)} part(s) to go"
    print(f"{works!r} '{works.title}', {works.start} to {works.end}, {state}")
    for act in world.history.of(works.id):
        added = ", ".join(name_of(world, one) for one in act.added)
        print(f"  {act.year}  {act.by.name}: {WORDS(act.why)}. Added: {added}")
    if not works.finished:
        print(f"  its ground is kept until {works.kept_until}; years in hand {works.in_hand:g}")


def name_of(world: World, entry_id: int) -> str:
    thing = world.ask.find(Record, entry_id)
    return thing.use if isinstance(thing, Building) else thing.kind


def works() -> None:
    print("-- finished")
    print_works(*parish_runs(step=10, until=1050))
    print("-- stopped after two parts: from 1026 on nobody wants it")
    world, stopped = parish_runs(step=5, until=1080, pious_until=1026)
    print_works(world, stopped)
    yards = world.ask.standing(Compound)
    print(f"  yards that stand: {len(yards)}; that count as a chapel: {len(finished(world.ask, Compound))}")


def turns() -> None:
    print("step: parts as they are dated, if wanted for ever; and if wanted until 1025, inclusive")
    for step in (1, 5, 10, 30):
        runs = [parish_runs(step, 1090, until) for until in (9999, 1026)]
        dates = [[(one.use, one.start) for one in world.ask.ever(Building)] for world, _ in runs]
        print(f"{step:3}: {dates[0]}; {dates[1]}")
    print("an open plan: where each pit is")
    dig = DigStone(step=DigOn(needs={"water": 5.0}))
    masons = Body(name="masons", title="masons", aims=(Aim(name="stone", project=dig, when=PIOUS),))
    for step in (1, 5, 10):
        world = crossroads(step)
        founded(world, masons)
        while world.year < 1040:
            respond(world, ActorSorts("masons", [masons]), {"piety": 1})
            world.advance()
        pits = [pit.geom.centroid for pit in world.ask.standing(Compound)]
        print(f"{step:3}: {[(round(pit.x), round(pit.y)) for pit in pits]}")


# ---- Urgency: the order only, or also how often


def lanes(step: int, how: str, seeds: int = 400) -> tuple[float, float]:
    """Lanes that a commune and a ruler cut in 100 years, if one more is always wanted, and one is enough
    for a turn. The commune would wait 3 years, and the ruler 9."""
    counts = np.zeros(2)
    for seed in range(seeds):
        rng = np.random.default_rng(seed)
        for _ in range(100 // step):
            waits = rng.exponential((3, 9))
            willing = [who for who in (0, 1) if how == "order only" or waits[who] <= step]
            if how == "drawn years":
                willing.sort(key=lambda who: waits[who])
            if willing:
                counts[willing[0]] += 1
    return counts[0] / seeds, counts[1] / seeds


def order_or_chance() -> None:
    print("lanes in 100 years: turn, how, of the commune, of the ruler, his share")
    for how in ("order only", "order, and a chance", "drawn years"):
        for step in (5, 10):
            commune, ruler = lanes(step, how)
            print(f"{step:3}  {how:20} {commune:5.1f} {ruler:5.1f} {ruler / (commune + ruler):5.0%}")
    print("patience: the chance that it is done in a turn of 5 years, and the years until half have done it")
    patiences = {"a roof": 0.5, "a lane, commune": 3, "a lane, ruler": 9, "a market": 10, "a church": 30}
    for what, years in patiences.items():
        print(f"  {what:16} {years:4}: {1 - math.exp(-5 / years):4.0%}, {years * math.log(2):4.1f}")


# ---- What comes first in a turn


def homes_or_works_first() -> None:
    for first in ("homes", "the chapel"):
        world = crossroads()
        cohort = founded(world, PEOPLE)
        parish = founded(world, PARISH)
        arrive(world, cohort, 20)
        eyes = eyes_of(world, SORTS, {"piety": 1})
        wants = sorted(gather(eyes), key=lambda want: (want.actor is parish) != (first == "the chapel"))
        for want in wants:
            pursue(world, eyes, want)
        heart = world.ask.standing(Heart)[0].geom
        [yard] = world.ask.standing(Compound)
        walks = [plot.geom.centroid.distance(heart) for plot in world.ask.standing(Plot)]
        print(
            f"{first} first: the chapel is {yard.geom.centroid.distance(heart):.0f} m from the heart, "
            f"a home {np.mean(walks):.0f} m on average"
        )


def heart_and_market() -> None:
    """All households walk to the heart. How busy is the street on which a market stands?"""
    world = settled(turns=4, each=12)
    make_street(world, (330, 155), (330, 290))
    found_centre(world, (345, 230), TRADE)
    world.advance()
    flows = Outlook(world, Fields([]), also=(ON_FOOT.traffic,)).view(ON_FOOT.traffic).flow
    high_street, _, to_market = [flows[street.id] for street in world.ask.standing(Road)]
    print(f"48 homes. Traffic on the high street {high_street:.1f}, on that of the market {to_market:.1f}")


# ---- Speed


class Claim(Project[int]):
    """Takes one of many places that are given, as `take_plot` will, but with no geometry to work out."""

    name: str = "claim"
    because: str = "A place to live"
    many: ClassVar[Places]

    def options(self, case: Case) -> Options[int]:
        taken = {plot.road for plot in case.ask.standing(Plot)}
        free = [number for number in range(len(self.many)) if number not in taken][:FREE]
        return Options(free, Places(self.many.middles[free]))

    def years(self, option: int) -> float:
        return 0.5

    def carry_out(self, tx: Transaction, chosen: Chosen[int]) -> None:
        east, south = self.many.middles[chosen.option].tolist()
        plot = add_plot(tx, (east, south), road=chosen.option)
        move_in(tx, tx.ask.find(Household, chosen.who.id), plot)


FREE = 500
"""How many places are free at a time. A town of today has some 350 to 500."""


def speed() -> None:
    land = valley().make(seed=1, size=MapSize(width=1500, height=1100, cell=5))
    easts, souths = np.meshgrid(np.arange(100, 1400, 16.0), np.arange(200, 1050, 16.0))
    order = np.random.default_rng(1).permutation(easts.size)
    Claim.many = Places(np.column_stack([easts.ravel(), souths.ravel()])[order])
    weights = {
        "near.heart": 4.0,
        "walk.heart": -2.0,
        "steepness": -9.0,
        "flood": -3.0,
        "traffic": 0.4,
        "water": 0.2,
        "neighbours": 0.5,
        "density": -1.2,
    }
    for live in (True, False):
        used = {name: one for name, one in weights.items() if live or name not in ("neighbours", "density")}
        people = Households(name="household", title="household", home=Claim(needs=used))
        sorts = ActorSorts("speed", [people])
        world = World(land.ground, Clock(first=1000, last=1500, step=5), seed=1)
        make_street(world, (100, 500), (1400, 500))
        put_heart(world, (750, 500))
        cohort = founded(world, people)
        spent: defaultdict[str, float] = defaultdict(float)
        with timed(spent, {Table: "look_again best what_decided", World: "rng", Transaction: "__exit__"}):
            claims = 0
            begun = time.perf_counter()
            for turn in range(100):
                if turn * 30 == 510:
                    print(
                        f"{len(used)} fields, {FREE} free places, up to {claims} homes: "
                        f"{1000 * spent['pursue'] / claims:.2f} ms a claim"
                    )
                arrive(world, cohort, 30)
                before = time.perf_counter()
                eyes = eyes_of(world, sorts)
                spent["taking the outlook"] += time.perf_counter() - before
                [want] = gather(eyes)
                before = time.perf_counter()
                claims += len(pursue(world, eyes, want))
                spent["pursue"] += time.perf_counter() - before
                world.advance()
            total = time.perf_counter() - begun
        print(
            f"{len(used)} fields, {FREE} free places, up to {claims} homes, in 100 turns: {total:.1f} s, "
            f"pursue {1000 * spent['pursue'] / claims:.2f} ms a claim"
        )
        print("   ms a claim, of that:", {name: round(1000 * one / claims, 3) for name, one in spent.items()})


@contextmanager
def timed(spent: defaultdict[str, float], what: dict[type, str]) -> Iterator[None]:
    """Adds up the time that some methods take."""
    kept = [(owner, name, getattr(owner, name)) for owner, names in what.items() for name in names.split()]

    def timing(name: str, method: Callable[..., Any]) -> Callable[..., Any]:
        def call(*args: Any, **values: Any) -> Any:
            begun = time.perf_counter()
            try:
                return method(*args, **values)
            finally:
                spent[name] += time.perf_counter() - begun

        return call

    for owner, name, method in kept:
        setattr(owner, name, timing(name, method))
    try:
        yield
    finally:
        for owner, name, method in kept:
            setattr(owner, name, method)


# ---- In the saved file


def saved_file() -> None:
    """A hand-made town with a chapel that is finished, and a priory that stopped, for today's readers."""
    world = World(hand_made.LAND.ground, Clock(first=1000, last=1100, step=10), seed=1)
    hand_made.tread_streets(world)
    high_street, ford_lane = world.ask.standing(Road)
    for stretch in hand_made.ON_HIGH_STREET:
        hand_made.settle(world, high_street, stretch)
    for stretch in hand_made.ON_FORD_LANE:
        hand_made.settle(world, ford_lane, stretch)
    with world.act(by=hand_made.TRAVELLERS, why=Reason("street.trodden")) as tx:
        tx.add(Heart, geom=Point(210, 155))
    founded(world, PARISH)
    canons = Aim(
        name="priory", project=BuildChapel(needs={"near.heart": 1.0}, title="Priory"), when=above("vows", 0.5)
    )
    sort = Body(name="canons", title="the canons", aims=(canons,))
    founded(world, sort)
    sorts = ActorSorts("the toy culture", [PARISH, sort])
    while world.year < 1100:
        respond(world, sorts, {"piety": 1, "vows": 1 if world.year < 1025 else 0})
        world.advance()
    words = Sentences()
    words.add("the hand-made town", {key: hand_made.WORDS(Reason(key)) for key in HAND_MADE_KEYS})
    words.add("the toy culture", sorts.sentences())
    folder = Path(tempfile.mkdtemp())
    town = folder / "millford.json"
    save(world, town, words, hand_made.META, hand_made.land_rows())
    for row in json.loads(town.read_text(encoding="utf-8")):
        if row["kind"] in ("works", "compound"):
            print(json.dumps(row))
    rules: Any = importlib.import_module("tests.rules")
    print("tests/rules.py finds:", rules.problems(rules.from_file(town)) or "nothing")
    if "--viewer" in sys.argv:
        script = str(HERE / "viewer.cjs")
        subprocess.run(["node", script, str(HERE.parents[2] / "web"), str(town), str(folder)], check=True)
        print(f"pictures in {folder}")


HAND_MADE_KEYS = ("street.trodden", "begin.title", "begin.note", "plot.on_the_way")

TRIALS: Sequence[Callable[[], None]] = (
    the_project,
    one_table,
    reasons,
    what_is_good,
    works,
    turns,
    order_or_chance,
    homes_or_works_first,
    heart_and_market,
    speed,
    saved_file,
)


def main() -> None:
    wanted = [name for name in sys.argv[1:] if not name.startswith("-")]
    for trial in TRIALS:
        if not wanted or trial.__name__ in wanted:
            print(f"\n==== {trial.__name__}")
            trial()


if __name__ == "__main__":
    main()
