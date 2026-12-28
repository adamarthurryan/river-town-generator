"""Works: what takes longer to build than a turn. It is begun in one act, and goes on step by step.

    class BuildChapel(LongProject[Place]):
        step: Step[Any] = BuildPart()

        def options(self, case): ...                 # the sites
        def years(self, option): ...                 # of the whole
        def begin(self, tx, chosen) -> Plan: ...     # takes the ground, and says what is to be built

    class BuildPart(Step[Part]):
        def build(self, tx, works, part) -> Sequence[Record[Any]]: ...

**One rule by duration.** What takes no longer than a turn is done in one act, whole or not at all, also by a
`LongProject`. What takes longer is a works. So with shorter turns more things are works, and no project says
which it is.

**A step is a small project of its own.** Its options are the parts that can be built next, and it is weighed,
chosen and given a reason as any other. With a plan that is closed, `build` is all it needs. With an open one
it finds the next part from what is there: write `next_parts`, `is_done` and `years_left`.

**What is built counts as the thing only when the works is finished.** A stretch of a wall is a `Wall`, and is
seen. But `finished(ask, Wall)` does not give it, nor is it one for `none_stands(Wall)`.

**The ground of a works is kept for it** while somebody works on it, and for some years after (`keeps`). Then
others may build there, though the works may still be taken up again.
"""

from abc import abstractmethod
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar

from shapely import Polygon
from shapely.geometry.base import BaseGeometry

from townkit.kernel.ask import Ask
from townkit.kernel.change import Act, Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.reasons import Fact
from townkit.kernel.records import Link, Record, Saved, Working, record
from townkit.kernel.views import view

from .projects import Case, Chosen, Options, Project


@dataclass(frozen=True, eq=False)
class Part:
    """One part of a works, that is built whole. A project that needs to know more has a class of its own."""

    name: str
    years: float
    """How long it takes, in years and never in turns."""


@dataclass(frozen=True, eq=False)
class Plan:
    """What the founding act of a works settles."""

    ground: Polygon
    """What it takes. Nobody else builds there while it is kept."""
    parts: tuple[Part, ...] = ()
    """What is to be built. Empty if the plan is open."""
    stands: tuple[Record[Any], ...] = ()
    """What the founding act made of the thing itself, such as its yard."""


@record("works", detail=0.08)
class Works(Record[Polygon]):
    """Something that is being built, or that was left unfinished. Its steps are `history.of(works.id)`.

    It ends when it is finished, or when it is given up for good. One that only stands still has no end.
    """

    title: Saved[str]
    parts: Saved[list[Link]] = field(default_factory=list[Link])
    """What has been built of it so far."""
    finished: Saved[bool] = False

    project: Working[str]
    aim: Working[str]
    holder: Working[int]
    """The id of who builds it: an actor, or one member of a cohort."""
    plan: Working[tuple[Part, ...]] = ()
    """What is still to be built."""
    in_hand: Working[float] = 0.0
    """Years of work that went into the part that is not finished yet."""
    worked_on: Working[int]
    """The last date on which somebody worked on it."""
    kept_until: Working[int]
    """The last date on which its ground is kept, if nobody works on it any more."""

    def is_kept(self, year: int) -> bool:
        """Whether others must leave its ground alone, and its holder still counts on going on."""
        return year <= self.kept_until


class Step[AnyPart: Part](Project[AnyPart]):
    """How a works goes on: which part is next, and how it is built."""

    name: str = "step"
    quotes: ClassVar[Mapping[str, str]] = {"part": "the name of the part that was built"}

    @abstractmethod
    def build(self, tx: Transaction, works: Works, part: AnyPart) -> Sequence[Record[Any]]:
        """Builds one part, and gives back what stands of it. It may change the plan: `tx.change(works)`."""

    # ---- What an open plan writes

    def next_parts(self, case: Case, works: Works) -> Options[AnyPart]:
        """What could be built next: the first of the plan. If there is nothing, the works stands still.

        Leave out what cannot be built as things are, such as where somebody has settled. `build` can give up
        too, but it is not asked before all the years of the part have gone into it.
        """
        plan: Any = works.plan
        return Options(plan[:1])

    def is_done(self, ask: Ask, works: Works) -> bool:
        """Whether nothing is left to build. An open plan must say, for it has no list."""
        return not works.plan

    def years_left(self, works: Works) -> float:
        """How much is left to do. With an open plan, what they think it is."""
        return sum(part.years for part in works.plan)

    # ---- What makes it a project

    def options(self, case: Case) -> Options[AnyPart]:
        if case.works is None:
            raise ValueError(f"{self} is a step, and there is no works to go on with")
        return self.next_parts(case, case.works)

    def years(self, option: AnyPart) -> float:
        return option.years

    def facts(self, option: AnyPart) -> Mapping[str, Fact]:
        return {"part": option.name}

    def carry_out(self, tx: Transaction, chosen: Chosen[AnyPart]) -> None:
        works = chosen.case.works
        if works is None:
            raise ValueError(f"{self} is a step, and there is no works to go on with")
        built = self.build(tx, works, chosen.option)
        changed = tx.change(works)
        changed.parts.extend(one.id for one in built)
        changed.plan = tuple(part for part in works.plan if part is not chosen.option)


class LongProject[Option](Project[Option]):
    """A project that may take longer than a turn. In place of `carry_out` it says how it begins."""

    title: str
    """What is built, as a reader sees it: `Chapel`."""
    step: Step[Any]
    when_done: str = "It is finished"
    when_given_up: str = "It is given up, and stays unfinished"
    keeps: float = param(guess(20.0), "years", "how long its ground is kept once nobody works on it", least=0)

    @abstractmethod
    def begin(self, tx: Transaction, chosen: Chosen[Option]) -> Plan:
        """Takes the ground: clears what is in the way, and says what is to be built. Checks what can be known
        before the start, such as whether a wall has two gates."""

    def carry_out(self, tx: Transaction, chosen: Chosen[Option]) -> None:
        self.found(tx, chosen)

    def found(self, tx: Transaction, chosen: Chosen[Option]) -> Works:
        plan = self.begin(tx, chosen)
        return tx.add(
            Works,
            title=self.title,
            geom=plan.ground,
            parts=[one.id for one in plan.stands],
            project=self.name,
            aim=chosen.case.want.aim.name,
            holder=chosen.who.id,
            plan=plan.parts,
            worked_on=tx.ask.year,
            kept_until=tx.ask.year,
        )

    @property
    def stages(self) -> tuple[Project[Any], ...]:
        return self, self.step

    def sentences(self, key: str) -> dict[str, str]:
        ends = {f"{key}.done": self.when_done, f"{key}.given_up": self.when_given_up}
        return super().sentences(key) | self.step.sentences(f"{key}.step") | ends


# ---- What others see of it


@view(depends=(Works,))
def unfinished(ask: Ask) -> frozenset[int]:
    """The ids of all parts of works that are not finished, whether somebody builds on or not."""
    return frozenset(part for works in ask.ever(Works) if not works.finished for part in works.parts)


def finished[Kind: Record[Any]](ask: Ask, kind: type[Kind]) -> list[Kind]:
    """What stands of a kind, without what is only half built. Of most things that is all."""
    left_out = ask.view(unfinished)
    return [thing for thing in ask.standing(kind) if thing.id not in left_out]


def works_that_keep(ask: Ask, shape: BaseGeometry) -> list[Works]:
    """The works whose ground lies under a shape and is still kept. Whoever wants to build there gives up."""
    return [
        works
        for works in ask.near(Works, shape, 0)
        if works.is_kept(ask.year) and works.geom.intersection(shape).area > SLIVER
    ]


SLIVER = 1.0
"""Square metres that two outlines may overlap by, where they only touch."""


def kept_ground_is_left_alone(ask: Ask, act: Act) -> str | None:
    """A check for a debug run: nothing with an outline is built on ground that is kept for a works.

    A street may cross it: there must be a way through until a wall is closed.
    """
    if not any(works.is_kept(ask.year) for works in ask.standing(Works)):
        return None
    touched = {*act.added, *act.reshaped}
    for thing in ask.standing(Record):
        if thing.id not in touched or not isinstance(thing.geom, Polygon):
            continue
        for works in works_that_keep(ask, thing.geom):
            if thing is not works and thing.id not in works.parts:
                return f"{thing!r} stands on the ground of {works!r}, which is kept until {works.kept_until}"
    return None
