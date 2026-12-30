"""How a want is pursued: the part that is alike for every project.

    go_on_with_works(world, eyes, want)             # what is begun goes on in every turn
    pursue(world, eyes, want)                       # when somebody gets round to it: see `turn.py`

1. The project gives its options, a table. If there are none, nothing is done and nothing is recorded.
2. Each option gets a score, from fields and from the project's own columns.
3. The best is taken, and carried out in an act. Its reason is what set it apart from the others.
4. If carrying it out gives up, all of it is undone, and the next best is tried.

A want of a cohort is for many. The options are listed and read once, and the members choose one after the
other. After each act the live fields are read again, so the next one sees who has settled where. What is held
for the turn is not read again, and nor are the columns. An actor without members who lacks several things at
once chooses as often, from the same table.

**What takes longer than a turn** is founded, and nothing more is done in that turn. In each later turn in
which it is still wanted, the years since the turn before are worked on it: as many parts are built as fit in
them, each in an act of its own, and what is left of the years is kept in hand.

**Who builds has one crew.** Whoever wants two works at once goes on with the one that has the higher urgency
for each year of work left. With one crew that order makes them wait least in all, and it is the reason why a
works that is nearly done is finished first. It is no bonus: it follows from what is left to do.

**A `Watcher` can look on.** Scores are not kept, so whoever wants to know them must see them as they are
made.
"""

from dataclasses import dataclass
from typing import Any

import numpy as np

from townkit.ground.field import Field
from townkit.ground.maps import Counts, Marks, Numbers
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.people import Group
from townkit.kernel.reasons import Measured, Reason
from townkit.kernel.store import stands_in
from townkit.kernel.world import World

from .actors import Actor, Aim
from .causes import Eyes
from .fields import Weights
from .outlook import Scores
from .projects import Case, Chosen, Column, Options, Project
from .wants import Want, want_of
from .works import LongProject, Step, Works

SOON = 0.01
"""Years. A works with less than this to do is as good as done, and a rounding of years is less than this."""


# ---- Weighing


@dataclass(frozen=True, eq=False)
class Best:
    """The option that is chosen, among those that were left."""

    row: int
    """Its line in the table."""
    place: int
    """Its line in `scores`, which leaves out what was closed."""
    scores: Scores
    rows: Counts
    """For each line of `scores`, its line in the table."""


class Table[Option]:
    """The options of a project, and what the fields and the columns give for each."""

    def __init__(self, project: Project[Option], case: Case, options: Options[Option]) -> None:
        self.project = project
        self.case = case
        self.options = options
        self.names = tuple(project.weights.numbers)
        """The columns first, and then the fields."""
        self.values: Numbers = np.zeros((len(options), len(self.names)))
        self.open: Marks = np.ones(len(options), bool)
        """Which can still be chosen."""
        self._live: list[int] = []
        self.measures: list[Field | Column] = []
        """What stands behind each name."""
        own = {one.name: one for one in project.own}
        if own.keys() != options.own.keys():
            raise ValueError(
                f"{project} declares the columns {sorted(own)}, and its options have {sorted(options.own)}"
            )
        least = project.least_values.numbers
        self.least: list[tuple[int, float]] = [
            (self.names.index(name), value) for name, value in least.items()
        ]
        """For `only_where`: the column of each field, and the least it may have."""
        for column, name in enumerate(self.names):
            if name in own:
                self.values[:, column] = options.own[name]
                self.measures.append(own[name])
                continue
            field = case.outlook.fields.find(name, str(project))
            self.measures.append(field)
            if field.live:
                self._live.append(column)
            self._read(column)

    def _read(self, column: int) -> None:
        name = self.names[column]
        if self.options.places is None:
            raise ValueError(f"{self.project} weighs the field '{name}', and its options have no places")
        self.values[:, column] = self.case.outlook.read(name, self.options.places, whose=str(self.project))

    def look_again(self) -> None:
        """Reads the live fields again, after somebody has acted."""
        for column in self._live:
            self._read(column)

    def close(self, row: int) -> None:
        """This one is taken, or cannot be done. Nobody tries it again this turn."""
        self.open[row] = False

    def would_do(self) -> Marks:
        """Which options have what `only_where` asks, as the fields are now."""
        found = np.ones(len(self.options), bool)
        for column, least in self.least:
            found &= self.values[:, column] >= least
        return found

    def open_to(self, who: Group) -> Marks:
        """Which options are still open, and may be chosen by him."""
        found = self.open.copy()
        if self.options.only_for is not None:
            found &= self.options.only_for == who.id
        if self.options.open_to is not None:
            found &= self.options.open_to(who)
        return found

    def best(self, who: Group, weights: Weights) -> Best | None:
        """What somebody who cares for this would choose now, if anything is worth it."""
        if tuple(weights.numbers) != self.names:
            raise ValueError(f"{self.project}: whoever chooses must weigh {self.names}, in this order")
        left = np.flatnonzero(self.open_to(who) & self.would_do())
        if not len(left):
            return None
        scores = Scores(self.names, np.array(list(weights.numbers.values())), self.values[left])
        place = int(np.argmax(scores.total))
        if self.project.least is not None and scores.total[place] < self.project.least:
            return None
        return Best(int(left[place]), place, scores, left)

    def reason_for(self, best: Best, key: str) -> Reason:
        """What set this option apart: the field or column with the strongest lead. Its numbers go with the
        reason, and a sentence for them. If nothing did, or if this is no choice between places, it is the
        general reason of the project."""
        facts = self.project.facts(self.options.what[best.row])
        leading = best.scores.leading(best.place)
        if not leading or self.options.places is None:
            return Reason(key, facts)
        name, _ = leading[0]
        column = self.names.index(name)
        values = best.scores.values[:, column]
        decided = Measured(name, float(values[best.place]), float(values.mean()))
        measure = self.measures[column]
        here, average = measure.unit.written(decided.here, decided.average)
        told = {"measure": measure.measures, "here": here, "average": average}
        return Reason(f"{key}.{name}", {**facts, **told}, decided)


def list_options[Option](world: World, eyes: Eyes, want: Want, project: Project[Option]) -> Table[Option]:
    """The table that a project makes for a want. It changes nothing."""
    case = Case(eyes, want, world.rng(want.actor, f"{want.aim.name}: options"))
    return Table(project, case, project.options(case))


def choice_of[Option](
    world: World, table: Table[Option], who: Group, weights: Weights, key: str
) -> tuple[Best, Chosen[Option]] | None:
    """What one of them chooses now, and why."""
    best = table.best(who, weights)
    if best is None:
        return None
    option = table.options.what[best.row]
    reason = table.reason_for(best, key)
    rng = world.rng(who, f"{table.case.want.aim.name}: carry out")
    return best, Chosen(table.case, option, who, float(best.scores.total[best.place]), reason, rng)


# ---- Whoever looks on


@dataclass(frozen=True, eq=False)
class Attempt:
    """Somebody looked for an answer to a want: it was done, or it gave up, or there was nothing to choose."""

    want: Want
    who: Group
    table: Table[Any]
    """As it is at this moment. It changes with the next attempt, and `best.scores` does not."""
    best: Best | None = None
    """None if nothing was left that would do."""
    reason: Reason | None = None
    given_up: str | None = None
    """Why it was undone, if it was."""


class Watcher:
    """Is told what goes on while a town grows, and does nothing with it. A command has one that takes notes.

    It must change nothing and draw nothing. Then a town is the same with it and without.
    """

    def wanted(self, want: Want) -> None:
        """Somebody wants this in this turn, whether anybody gets round to it or not."""

    def tried(self, attempt: Attempt) -> None:
        """It is told after the act, so what was done is the last in the history."""

    def looked(self, actor: Actor, aim: Aim, seconds: float) -> None:
        """It took so many seconds to see what an actor lacks for an aim. This and the two below are for
        `try`, which says what costs time."""

    def spent(self, want: Want, seconds: float) -> None:
        """So many seconds went to what was done for a want in a turn: its options, its scores and its acts.
        A view that is worked out when first asked for counts for whoever asks first."""

    def turned(self, part: str, seconds: float) -> None:
        """So many seconds went to a part of the turn that is nobody's want, such as nature, or looking
        round."""


NOBODY = Watcher()


# ---- Doing


def pursue(world: World, eyes: Eyes, want: Want, watcher: Watcher = NOBODY) -> list[Chosen[Any]]:
    """Does what can be done for a want in this turn, and says what that was."""
    project = want.aim.project
    seekers = project.in_order(want.members) if want.members else [want.actor] * want.count
    done: list[Chosen[Any]] = []
    if isinstance(project, LongProject):
        seekers = list(dict.fromkeys(seekers))  # one crew each, however much there is to do
        builders = Builders(world, eyes, want, project, watcher)
        seekers = [who for who in seekers if not builders.go_on(who, done)]
    if seekers:
        choose_in_turn(world, eyes, want, seekers, done, watcher)
    return done


def go_on_with_works(world: World, eyes: Eyes, want: Want, watcher: Watcher = NOBODY) -> list[Chosen[Any]]:
    """Goes on with what they have begun for the sake of a want, and begins nothing. `pursue`, if it comes
    later in the same turn, finds their years spent."""
    project = want.aim.project
    done: list[Chosen[Any]] = []
    if isinstance(project, LongProject):
        builders = Builders(world, eyes, want, project, watcher)
        for who in want.members or (want.actor,):
            if own_works(world.ask, who, want.aim.name):
                builders.go_on(who, done)
    return done


def choose_in_turn(
    world: World, eyes: Eyes, want: Want, seekers: list[Group], done: list[Chosen[Any]], watcher: Watcher
) -> None:
    """One after the other, each takes the best that is left for him."""
    project = want.aim.project
    table = list_options(world, eyes, want, project)
    key = want.actor.sort.reason_key(want.aim)
    for who in seekers:
        weights = project.weights_for(who)
        while found := choice_of(world, table, who, weights, key):
            best, chosen = found
            years = project.years(chosen.option)
            is_works = longer_than_a_turn(years, world.clock)
            if is_works and not comes_first(eyes, want, who, years):
                break
            table.close(best.row)
            with world.act(by=want.actor.source, why=chosen.reason) as tx:
                if not isinstance(project, LongProject):
                    refuse_long(project, years, world.clock)
                    project.carry_out(tx, chosen)
                else:
                    works = project.found(tx, chosen)
                    if is_works:
                        put_down(tx, works, project, who, world.clock, 0)
                    else:
                        build_whole(world, tx, chosen, project, works)
            watcher.tried(Attempt(want, who, table, best, chosen.reason, tx.given_up))
            if tx.done:
                done.append(chosen)
                table.look_again()
                break
        else:  # nothing is left that would do
            watcher.tried(Attempt(want, who, table))


def longer_than_a_turn(years: float, clock: Clock) -> bool:
    return years > (clock.step / clock.dates_per_year) + SOON


def refuse_long(project: Project[Any], years: float, clock: Clock) -> None:
    if longer_than_a_turn(years, clock):
        raise ValueError(
            f"{project} takes {years:g} years, which is longer than a turn. Build it on LongProject, "
            "which says how it begins and what its steps are"
        )


# ---- Works


def put_down(
    tx: Transaction, works: Works, project: LongProject[Any], who: Group, clock: Clock, in_hand: float
) -> None:
    """Writes on a works who has worked on it now, and what he has in hand. This leaves no trace in the
    history. The years until the next turn are his to work in, so its ground is kept at least that long."""
    changed = tx.change(works)
    changed.holder = who.id
    changed.in_hand = in_hand
    changed.worked_on = clock.now
    changed.kept_until = clock.now + clock.step + clock.dates(project.keeps)


def finish_if_done(tx: Transaction, step: Step[Any], works: Works, why: Reason) -> None:
    if step.is_done(tx.ask, works):
        tx.change(works).finished = True
        tx.end(works, why)


def build_whole(
    world: World, tx: Transaction, chosen: Chosen[Any], project: LongProject[Any], works: Works
) -> None:
    """All steps in the act that founds it, for something that fits in a turn."""
    case = Case(chosen.case.eyes, chosen.case.want, world.rng(works, "steps"), works)
    key = case.want.actor.sort.reason_key(case.want.aim)
    if longer_than_a_turn(project.step.years_left(works), world.clock):
        raise ValueError(f"{project} says that it fits in a turn, and its plan is longer than that")
    while not project.step.is_done(tx.ask, works):
        table = Table(project.step, case, project.step.options(case))
        found = choice_of(world, table, chosen.who, project.step.weights_for(chosen.who), f"{key}.step")
        if found is None:
            tx.give_up(f"{works.title}: it could be begun and not finished")
        project.step.carry_out(tx, found[1])
    finish_if_done(tx, project.step, works, Reason(f"{key}.done"))


def comes_first(eyes: Eyes, want: Want, who: Group, years: float) -> bool:
    """Whether somebody works on this, and not on another works that he has begun and still wants."""
    here = (want.urgency / max(years, SOON), want.aim.name)
    for aim in want.actor.sort.every_aim():
        works = own_works(eyes.ask, who, aim.name)
        if aim is want.aim or works is None or not works.is_kept(eyes.ask.year):
            continue
        other = want_of(want.actor, aim, eyes)
        if other and isinstance(aim.project, LongProject):
            left = aim.project.step.years_left(works) - works.in_hand
            if (other.urgency / max(left, SOON), aim.name) > here:
                return False
    return True


def has_worked(ask: Ask, who: Group) -> bool:
    """Whether his years of this turn are spent. To found something takes none of them."""
    return any(
        works.holder == who.id and works.worked_on == ask.year and works.start < ask.year
        for works in ask.ever(Works)
    )


def own_works(ask: Ask, who: Group, aim: str) -> Works | None:
    """What somebody is building for the sake of an aim."""
    for works in ask.standing(Works):
        if works.holder == who.id and works.aim == aim:
            return works
    return None


def works_to_take_over(ask: Ask, project: LongProject[Any]) -> Works | None:
    """One that such a project began, and that nobody holds any more: he is gone, or let it stand too long."""
    for works in ask.standing(Works):
        if works.project == project.name:
            holder = ask.find(Group, works.holder)
            if not stands_in(holder, ask.year) or not works.is_kept(ask.year):
                return works
    return None


@dataclass(frozen=True, eq=False)
class Builders:
    """Those who go on with what they, or others, have begun."""

    world: World
    eyes: Eyes
    want: Want
    project: LongProject[Any]
    watcher: Watcher

    def go_on(self, who: Group, done: list[Chosen[Any]]) -> bool:
        """Works on what there is. No if there is nothing to go on with, so that he may begin anew."""
        ask, clock, step = self.world.ask, self.world.clock, self.project.step
        works = own_works(ask, who, self.want.aim.name) or works_to_take_over(ask, self.project)
        if works is None:
            return False
        was_kept = works.is_kept(clock.now)
        left = step.years_left(works) - works.in_hand
        spent = works.worked_on == clock.now or has_worked(ask, who)
        if spent or not comes_first(self.eyes, self.want, who, left):
            return True
        years = works.in_hand + clock.passed / clock.dates_per_year
        while stands_in(works, clock.now):
            chosen = self.build_next(works, who, years)
            if chosen is None:
                break
            years -= step.years(chosen.option)
            done.append(chosen)
        if stands_in(works, clock.now) and works.worked_on < clock.now and not was_kept:
            self.give_up(works)
            return False
        return True

    def build_next(self, works: Works, who: Group, years: float) -> Chosen[Any] | None:
        """The best part that can be built, if there are years enough. If not, the years go into it."""
        step = self.project.step
        case = Case(self.eyes, self.want, self.world.rng(works, "steps"), works)
        table = Table(step, case, step.options(case))
        key = self.want.actor.sort.reason_key(self.want.aim)
        while found := choice_of(self.world, table, who, step.weights_for(who), f"{key}.step"):
            best, chosen = found
            left = years - step.years(chosen.option)
            with self.world.act(by=self.want.actor.source, why=chosen.reason) as tx:
                if left < -SOON:
                    put_down(tx, works, self.project, who, self.world.clock, years)
                else:
                    step.carry_out(tx, chosen)
                    put_down(tx, works, self.project, who, self.world.clock, max(left, 0))
                    finish_if_done(tx, step, works, Reason(f"{key}.done"))
            if left < -SOON:
                return None
            self.watcher.tried(Attempt(self.want, who, table, best, chosen.reason, tx.given_up))
            if tx.done:
                return chosen
            table.close(best.row)
        self.watcher.tried(Attempt(self.want, who, table))
        return None

    def give_up(self, works: Works) -> None:
        """Nothing more can be built of it, and its ground is no longer kept. What stands of it stays."""
        key = self.want.actor.sort.reason_key(self.want.aim)
        with self.world.act(by=self.want.actor.source, why=Reason(f"{key}.given_up")) as tx:
            tx.end(works)
