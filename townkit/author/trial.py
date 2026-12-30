"""`try`: grows a scenario for a few seeds, and says in short text what came of it.

It has facts and no marks. What it warns of holds for any town, such as that nobody came, or that it breaks
one of the town rules. Whether a town is a good one, no number here says: `look` at it. A fact is not there to
be aimed at.
"""

import importlib.util
import time
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType

from townkit.common.beginning import SENTENCES
from townkit.common.households import Household, Households, WithoutHome, WithoutHouse, home_of
from townkit.common.kinds import Building, Compound, Market, Plot, Road
from townkit.common.outbuildings import NowAndThen
from townkit.kernel.ask import Ask
from townkit.kernel.people import Group
from townkit.kernel.reasons import Sentences
from townkit.kernel.records import Record
from townkit.kernel.store import Entry
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSort, Aim
from townkit.model.projects import MEASURED
from townkit.model.pursue import Attempt, Watcher
from townkit.model.turn import Run
from townkit.model.wants import Want

from .fit import conditions_nobody_reads
from .growing import NO_PLACE, NotGrownError, aim_of, grow, why_nothing, without_pack, year_in
from .saving import LAND_AND_WOOD, save_town
from .scenario import Parts, Scenario, put_together

DATES = 5
"""For how many dates the number of households is told."""
RULES_FILE = Path(__file__).parents[2] / "tests" / "rules.py"
"""The rules that every town must obey, of either generator. They read a saved file only, and stay where they
are until the old generator goes (phase 9). So they are loaded by their path, and each town is saved."""
BROKEN_LINES = 5
"""How many of the faults that the rules find in one town are told. The rest are counted."""
COSTLIEST = 12
"""How many of the wants and parts of the turn that took most seconds are told."""


class Tally(Watcher):
    """Counts what people want and what comes of it, by whose want it is and what for."""

    def __init__(self) -> None:
        self.turns_wanted: Counter[str] = Counter()
        self.done: Counter[str] = Counter()
        self.failed: Counter[tuple[str, str]] = Counter()
        """By the want, and why it came to nothing."""
        self.decided: Counter[tuple[str, str]] = Counter()
        """By the want, and the field or the project's own number that set the chosen place apart."""
        self.seconds: defaultdict[str, float] = defaultdict(float)
        """By a want, seeing the lack or doing what was done, or by a part of the turn."""

    def wanted(self, want: Want) -> None:
        self.turns_wanted[aim_of(want)] += 1

    def tried(self, attempt: Attempt) -> None:
        aim = aim_of(attempt.want)
        if attempt.best is None:
            why = why_nothing(attempt)
            self.failed[aim, why if why.startswith(NO_PLACE) else f"nothing found: {why}"] += 1
        elif attempt.given_up is not None:
            self.failed[aim, f"given up: {attempt.given_up}"] += 1
        else:
            self.done[aim] += 1
            if attempt.reason and attempt.reason.decided:
                self.decided[aim, attempt.reason.decided.name] += 1

    def looked(self, actor: Actor, aim: Aim, seconds: float) -> None:
        self.seconds[f"{without_pack(actor.sort.reason_key(aim))}, seeing what is lacked"] += seconds

    def spent(self, want: Want, seconds: float) -> None:
        self.seconds[f"{aim_of(want)}, by `{want.aim.project.name}`"] += seconds

    def turned(self, part: str, seconds: float) -> None:
        self.seconds[part] += seconds


@dataclass(frozen=True)
class Town:
    """What is told of one seed."""

    seed: int
    world: World
    tally: Tally
    seconds: float
    broken: Sequence[str] | None
    """What the town rules found, each as a line. None if they could not be asked."""


type Row = tuple[str, Sequence[object]]
"""What a line is about, and its number for each seed."""


def try_out(scenario: Scenario, seeds: Sequence[int], until: int | None = None) -> tuple[str, bool]:
    """The text, and whether every seed gave a town."""
    year = year_in(scenario, until)
    parts = put_together(scenario)
    towns: list[Town] = []
    faults: list[str] = []
    for seed in seeds:
        tally = Tally()
        began = time.perf_counter()
        try:
            run = grow(scenario, seed, year, tally)
        except NotGrownError as error:
            faults.append(str(error))
            continue
        seconds = time.perf_counter() - began
        towns.append(Town(seed, run.world, tally, seconds, broken_rules(run, parts)))
    told = [about(parts, towns)] if towns else []
    return "\n\n".join([*told, *faults]), not faults


def about(parts: Parts, towns: Sequence[Town]) -> str:
    scenario = parts.scenario
    warnings = list(warnings_of(parts, towns)) or ["none"]
    given = {town.seed: sentences_given(town.world) for town in towns}
    never: list[str] = []
    often: list[Row] = []
    for key, sentence in sentences_of(parts, towns).items():
        counts = [given[town.seed][key] for town in towns]
        text = f'{without_pack(key)}: "{sentence}"'
        if any(counts):
            often.append((text, counts))
        else:
            never.append(text)
    seeds = [town.seed for town in towns]
    lines = [
        f"{scenario.name}, {scenario.first} to {towns[0].world.year}, in turns of {scenario.turn} years.",
        *listed("Warnings", warnings),
        *listed(
            f"What the town rules found ({RULES_FILE.relative_to(RULES_FILE.parents[1])})", told_rules(towns)
        ),
        *table("Who and what is there", who_and_what(towns), seeds),
        *table("Done for each want, so many times", what_was_done(parts, towns), seeds),
        *table("Tried for a want, and came to nothing", what_failed(towns), seeds),
        *table("What decided between places, so many times", what_decided(towns), seeds),
        *table("Fell or ended", what_ended(parts, towns), seeds),
        *table(f"Seconds spent, the {COSTLIEST} that cost most", what_cost_time(towns), seeds),
        *table("Sentences given, by so many acts", often, seeds),
        *listed("Sentences never given", never or ["none"]),
    ]
    return "\n".join(lines)


def listed(title: str, texts: Iterable[str]) -> list[str]:
    return ["", f"{title}:", *(f"- {text}" for text in texts)]


def table(title: str, rows: Sequence[Row], seeds: Sequence[int]) -> list[str]:
    """The numbers come first, for the texts are of any length."""
    if not rows:
        return ["", f"{title}: nothing"]
    lines = ["", f"{title}:", "".join(f"{f'seed {seed}':>9}" for seed in seeds)]
    return lines + ["".join(f"{value!s:>9}" for value in values) + f"  {text}" for text, values in rows]


# ---- What is there, and what was done


def who_and_what(towns: Sequence[Town]) -> list[Row]:
    asks = [town.world.ask for town in towns]
    clock = towns[0].world.clock
    turns = range(0, clock.turns, max(1, clock.turns // DATES))
    there = [ask.standing(Household) for ask in asks]
    rows: list[Row] = []
    for year in [*(clock.first + turn * clock.step for turn in turns), clock.now]:
        rows.append((f"households in {year}", [len(ask.stood_in(Household, year)) for ask in asks]))
    crafts = sorted({one.craft.name for some in there for one in some if one.craft})
    for craft in crafts:
        having = [sum(bool(one.craft and one.craft.name == craft) for one in some) for some in there]
        rows.append((f"of these of the craft '{craft}'", having))
    homeless = [sum(home_of(ask, one) is None for one in some) for ask, some in zip(asks, there, strict=True)]
    empty = [sum(not plot.is_lived_on for plot in ask.standing(Plot)) for ask in asks]
    return [
        *rows,
        ("of these without a home", homeless),
        ("plots", [len(ask.standing(Plot)) for ask in asks]),
        ("of these empty", empty),
        *built_rows(towns),
        ("compounds", [len(ask.standing(Compound)) for ask in asks]),
        *shop_rows(asks),
        ("metres of road", [round(sum(road.geom.length for road in ask.standing(Road))) for ask in asks]),
        ("seconds to grow it", [f"{town.seconds:.1f}" for town in towns]),
    ]


def shop_rows(asks: Sequence[Ask]) -> list[Row]:
    """Markets and small shops, by trade, if there are any."""
    shops = [[one for one in ask.standing(Building) if one.shop] for ask in asks]
    if not any(shops):
        return []
    rows: list[Row] = [
        ("markets", [len(ask.standing(Market)) for ask in asks]),
        ("small shops", [len(some) for some in shops]),
    ]
    for trade in sorted({one.shop or "" for some in shops for one in some}):
        rows.append(
            (f"of these of the trade '{trade}'", [sum(one.shop == trade for one in some) for some in shops])
        )
    return rows


def built_rows(towns: Sequence[Town]) -> list[Row]:
    """Houses, what they were built of over the years, and what was built beside them."""
    asks = [town.world.ask for town in towns]
    clock = towns[0].world.clock
    turns = range(0, clock.turns, max(1, clock.turns // DATES))
    plots = [{plot.id for plot in ask.ever(Plot)} for ask in asks]
    standing = [
        [one for one in ask.standing(Building) if one.plot in on] for ask, on in zip(asks, plots, strict=True)
    ]
    houses = [[one for one in some if not one.outbuilding] for some in standing]
    materials = sorted({one.material for some in houses for one in some})
    rows: list[Row] = [("houses", [len(some) for some in houses])]
    for year in [*(clock.first + turn * clock.step for turn in turns), clock.now]:
        then = [
            [one for one in ask.stood_in(Building, year) if one.plot in on and not one.outbuilding]
            for ask, on in zip(asks, plots, strict=True)
        ]
        shares = ["/".join(share_of(some, name) for name in materials) for some in then]
        rows.append((f"of houses in {year}, % of {', '.join(materials)}", shares))
    for count in sorted({one.floors for some in houses for one in some}):
        rows.append(
            (f"of these of {count} floors", [sum(one.floors == count for one in some) for some in houses])
        )
    rows.append(
        ("built in a yard", [sum(one.outbuilding and not one.spans for one in some) for some in standing])
    )
    rows.append(("built over a lane", [sum(one.spans for one in some) for some in standing]))
    return rows


def share_of(houses: Sequence[Building], material: str) -> str:
    return f"{100 * sum(one.material == material for one in houses) / max(1, len(houses)):.0f}"


def what_was_done(parts: Parts, towns: Sequence[Town]) -> list[Row]:
    rows: list[Row] = []
    for sort, aim in aims_of(parts, towns):
        key = without_pack(sort.reason_key(aim))
        rows.append((f"{key}, by `{aim.project.name}`", [town.tally.done[key] for town in towns]))
    return rows


def what_cost_time(towns: Sequence[Town]) -> list[Row]:
    """To see what to leave out of a scenario that grows too slowly. The rest is what the seconds to grow it
    hold besides, such as beginning the town."""
    every: defaultdict[str, float] = defaultdict(float)
    for town in towns:
        for what, seconds in town.tally.seconds.items():
            every[what] += seconds
    costliest = sorted(every, key=lambda what: -every[what])[:COSTLIEST]
    rows: list[Row] = [
        (what, [f"{town.tally.seconds.get(what, 0.0):.1f}" for town in towns]) for what in costliest
    ]
    rest = [town.seconds - sum(town.tally.seconds.get(what, 0.0) for what in costliest) for town in towns]
    return [*rows, ("the rest, and beginning the town", [f"{seconds:.1f}" for seconds in rest])]


def what_failed(towns: Sequence[Town]) -> list[Row]:
    return by_want([town.tally.failed for town in towns])


def what_decided(towns: Sequence[Town]) -> list[Row]:
    return by_want([town.tally.decided for town in towns])


def by_want(counts: Sequence[Counter[tuple[str, str]]]) -> list[Row]:
    """The most frequent first."""
    every: Counter[tuple[str, str]] = sum(counts, Counter())
    return [
        (f"{aim}, {what}", [count[aim, what] for count in counts]) for (aim, what), _ in every.most_common()
    ]


def what_ended(parts: Parts, towns: Sequence[Town]) -> list[Row]:
    """Not what gave way to another in the same act, such as a road that was cut in two by a new one."""
    words = parts.words()
    counts = [Counter(ended_in(town.world, words)) for town in towns]
    every: Counter[str] = sum(counts, Counter())
    return [(text, [count[text] for count in counts]) for text, _ in every.most_common()]


def ended_in(world: World, words: Sentences) -> Iterator[str]:
    entries = entries_of(world)
    for act in world.history.acts:
        added = [entries[one] for one in act.added]
        replaced = {old for one in added if isinstance(one, Record) for old in one.replaces}
        for one in (entries[number] for number in act.ended if number not in replaced):
            kind = one.kind if isinstance(one, Record) else type(one).__name__.lower()
            yield f'{kind}: "{words(one.why or act.why)}"'


def entries_of(world: World) -> dict[int, Entry]:
    """All things and people there ever were, by id."""
    ask = world.ask
    return {one.id: one for some in (ask.ever(Record), ask.ever(Group)) for one in some}


# ---- Sentences


def sentences_of(parts: Parts, towns: Sequence[Town]) -> dict[str, str]:
    """All that the packs and the vocabulary have, by key, but for those of crafts that nobody has. That which
    is made from what decided is left out too: `what_decided` counts it."""
    found = {**SENTENCES}
    for _, sentences in parts.sentences():
        found.update(sentences)
    left_out: set[str] = set()
    for sort, aim in all_aims(parts):
        if craft_of(aim) in crafts_nobody_has(parts, towns):
            left_out.update(aim.project.sentences(sort.reason_key(aim)))
    return {key: sentence for key, sentence in found.items() if key not in left_out and sentence != MEASURED}


def sentences_given(world: World) -> Counter[str]:
    """In how many acts each was a reason, by its key: of the act, of something it made or ended, or
    what is told of it."""
    entries = entries_of(world)
    counts: Counter[str] = Counter()
    for act in world.history.acts:
        reasons = [act.why, *(entries[one].cause for one in act.added)]
        reasons += [why for one in act.ended if (why := entries[one].why)]
        if act.told:
            reasons += [text for text in (act.told.title, act.told.note, act.told.short) if text]
        counts.update({reason.key for reason in reasons})
    return counts


# ---- Whose wants are told


def all_aims(parts: Parts) -> Iterator[tuple[ActorSort, Aim]]:
    return ((sort, aim) for sort in parts.sorts for aim in sort.every_aim())


def aims_of(parts: Parts, towns: Sequence[Town]) -> list[tuple[ActorSort, Aim]]:
    """All, but for those of crafts that nobody has."""
    missing = crafts_nobody_has(parts, towns)
    return [(sort, aim) for sort, aim in all_aims(parts) if craft_of(aim) not in missing]


def craft_of(aim: Aim) -> str | None:
    cause = aim.when
    whose = isinstance(cause, WithoutHome | WithoutHouse | NowAndThen)
    return cause.craft.name if whose and cause.craft else None


def crafts_nobody_has(parts: Parts, towns: Sequence[Town]) -> set[str]:
    there = {one.craft.name for town in towns for one in town.world.ask.ever(Household) if one.craft}
    crafts = {one.name for sort in parts.sorts if isinstance(sort, Households) for one in sort.crafts}
    return crafts - there


# ---- The town rules


@cache
def town_rules() -> ModuleType | None:
    """The rules, or None if `tests/rules.py` is not beside `townkit/`, as in a copy of the package alone."""
    if not RULES_FILE.is_file():
        return None
    found = importlib.util.spec_from_file_location("town_rules", RULES_FILE)
    if found is None or found.loader is None:
        return None
    rules = importlib.util.module_from_spec(found)
    found.loader.exec_module(rules)
    return rules


def broken_rules(run: Run, parts: Parts) -> list[str] | None:
    """Each fault that the rules find in the town as it is now, as a line. The land is not needed for them."""
    rules = town_rules()
    if rules is None:
        return None
    with TemporaryDirectory() as folder:
        path = Path(folder) / "town.json"
        save_town(run, parts, path, LAND_AND_WOOD)
        problems = rules.problems(rules.from_file(path))
    return [f"{problem.rule}, {problem.year}: {problem.text}" for problem in problems]


def told_rules(towns: Sequence[Town]) -> list[str]:
    if any(town.broken is None for town in towns):
        return [f"not asked, for there is no {RULES_FILE}"]
    lines: list[str] = []
    for town in towns:
        broken = town.broken or []
        lines += [f"seed {town.seed}: {line}" for line in broken[:BROKEN_LINES]]
        if len(broken) > BROKEN_LINES:
            lines.append(f"seed {town.seed}: and {len(broken) - BROKEN_LINES} more")
    return lines or ["nothing"]


# ---- What looks wrong, whatever the town


def warnings_of(parts: Parts, towns: Sequence[Town]) -> Iterator[str]:
    for town in towns:
        if town.broken:
            yield f"seed {town.seed} breaks the town rules {len(town.broken)} times: see below"
        came = town.world.ask.ever(Household)
        if not came:
            yield f"seed {town.seed}: nobody came to live here"
        elif all(one.home is None for one in came):
            yield f"seed {town.seed}: nobody who came found a home"
    for craft in sorted(crafts_nobody_has(parts, towns)):
        yield f"nobody has the craft '{craft}'. Its wants and its sentences are left out below"
    for course in conditions_nobody_reads(parts):
        yield f"nobody reads the condition '{course.name}': no route, shock, aim, project or field"
    for sort, aim in aims_of(parts, towns):
        key = without_pack(sort.reason_key(aim))
        wanted = sum(town.tally.turns_wanted[key] for town in towns)
        done = sum(town.tally.done[key] for town in towns)
        if wanted and not done:
            tried = any(one == key for town in towns for one, _ in town.tally.failed)
            why = (
                "see below why"
                if tried
                else f"nobody got round to it, with a patience of {aim.patience:g} years"
            )
            yield f"'{key}' was wanted in {wanted} turns and never done: {why}"
        if aim in sort.aims and not wanted:
            yield f"'{key}' was never wanted. It would be when this is so: {aim.when}"
