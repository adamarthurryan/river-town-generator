"""Actors: the people who can change a town, and what each sort of them is after.

    raids = above("threat", 0.5) & none_stands(Wall)
    safety = Aim(name="safety", project=Enclose(), when=raids, patience=3)
    ruler = Body(name="ruler", title="the ruler", aims=(safety,))
    with world.act(by=..., why=...) as tx:
        bring_in(world, tx, ruler)

**A sort** is what a pack writes. **An actor** is one of that sort in the town, with a start and an end: there
may be two parishes at once, or no ruler yet. There are three sorts:

- a `Body` does things as one: a commune, a parish, a ruler. It may have members and a seat.
- `Travellers` pass through, and have no seat. The one sort there is, `Wayfarers`, is in `townkit.common`, and
  its members are those who come from each place outside.
- a cohort stands for many who each want something for themselves. The one there is, `Households`, is in
  `townkit.common`.

Who the members of an actor are is written on the members, in `belongs_to`, and nowhere else.
"""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from typing import Any

from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Contract
from townkit.kernel.change import Transaction
from townkit.kernel.names import not_known
from townkit.kernel.params import Parameters, guess, param, spot_of
from townkit.kernel.people import Group
from townkit.kernel.records import Mover, Source
from townkit.kernel.refusals import refuse
from townkit.kernel.views import View
from townkit.kernel.world import World

from .causes import Cause, Origin
from .fields import Fields, Weights
from .projects import Project


class Given(Parameters):
    """A date for something people do. It is the exception, so it says why it does not come from the town."""

    because: str
    earliest: int = param(
        0, "year", "from when it is wanted, before the spread. 0 is from the start", least=0
    )
    spread: int = param(0, "years", "how much earlier or later it may be from one town to the next", least=0)
    odds: float = param(
        1.0, "share", "of towns in which it is wanted at all. In the others it never is", least=0, most=1
    )

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.because.strip():
            raise ValueError("a date that is given needs a reason in `because`")


class Aim(Parameters):
    """What a sort of actor is after, and how it goes about it. It is a want while its cause holds.

    **How to choose `patience`.** Ask of this want alone: if it is only just lacking, how many years would
    these people go on without it? Do not ask what should come before what: the order follows. Some to hold on
    to, all of them guesses: a roof half a year, a way out of one's house 1, a wall when raids are common 3, a
    place to trade 10, a church for one's own quarter 30.
    """

    name: str
    """What is wanted: `safety`, `frontage`."""
    project: Project[Any]
    when: Cause
    given: Given | None = None
    """Only if the pack gives a date too. Then it is wanted from that date on, while the cause holds."""
    patience: float = param(guess(10.0), "years", "how long they would go on without it", least=0.01)

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.name.strip():
            raise ValueError("an aim needs a name")

    @property
    def origin(self) -> Origin:
        return Origin.GIVEN if self.given else self.when.origin


# ---- What a pack writes


class ActorSort(Parameters):
    """What all sorts of actor have."""

    name: str
    """What code and other parts call it. An actor has this name too, unless it is given one of its own."""
    title: str
    """Who made something, as a reader sees it on a record: `households together`."""
    aims: tuple[Aim, ...] = ()

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.name.strip() or not self.title.strip():
            raise ValueError(f"{type(self).__name__}: a sort of actor needs a name and a title")
        self.check_names()

    def __str__(self) -> str:
        return f"the actor '{self.name}'"

    def check_names(self) -> None:
        names = [aim.name for aim in self.every_aim()]
        for name in names:
            if names.count(name) > 1:
                raise ValueError(f"{self} has two aims with the name '{name}'")

    def every_aim(self) -> tuple[Aim, ...]:
        """Those in `aims`, and any that follow from the rest of what the pack wrote."""
        return self.aims

    def reason_key(self, aim: Aim) -> str:
        """With what the keys of all reasons for the sake of one aim begin: `ruler.safety`."""
        return f"{self.name}.{aim.name}"


class Body(ActorSort):
    """People who act as one: a commune, a parish, a ruler and his men."""


class Travellers(ActorSort):
    """People who pass through."""


class ActorSorts:
    """All sorts of actor of a people, by name. Two of one name are refused."""

    def __init__(self, whose: str, sorts: Iterable[ActorSort]) -> None:
        self.whose = whose
        """Whose they are, as a refusal names it: "the culture 'maghreb'"."""
        self._by_name: dict[str, ActorSort] = {}
        for sort in sorts:
            if sort.name in self._by_name:
                raise ValueError(f"{whose}: there are two sorts of actor with the name '{sort.name}'")
            self._by_name[sort.name] = sort

    def __iter__(self) -> Iterator[ActorSort]:
        return iter(self._by_name.values())

    def find(self, name: str) -> ActorSort:
        if name not in self._by_name:
            raise LookupError(not_known(f"{self.whose}: the actor", name, self._by_name))
        return self._by_name[name]

    def check_conditions(self, known: Iterable[str]) -> None:
        """Refuses an aim that reads a condition which the times do not have, before a town is grown."""
        known = list(known)
        for sort in self._by_name.values():
            for aim in sort.every_aim():
                for name in aim.when.conditions:
                    if name not in known:
                        what = f"{sort}, the aim '{aim.name}': the condition"
                        refuse(LookupError(not_known(what, name, known)), spot_of(aim.when))

    # ---- What all their projects need, for whoever puts a town together

    def weights(self) -> list[Weights]:
        """What fields they weigh: `Outlook(world, fields.used_by(*sorts.weights()), sorts.reads())`. Those of
        their projects, and of causes that weigh places."""
        found = [stage.field_weights(f"{sort}, the aim '{aim.name}'") for sort, aim, stage in self.stages()]
        return found + [one for sort in self for aim in sort.every_aim() for one in aim.when.weighs]

    def reads(self) -> list[View[Any]]:
        """The maps that projects ask the outlook for themselves."""
        return list(dict.fromkeys(view for _, _, stage in self.stages() for view in stage.reads))

    def contracts(self, fields: Fields) -> list[Contract]:
        """What projects and the fields they weigh provide and require, for `check_contracts`."""
        contracts = [
            Contract(f"{stage}, for {sort}", provides=stage.provides, requires=stage.requires)
            for sort, _, stage in self.stages()
        ]
        return contracts + [one for weights in self.weights() for one in fields.contracts(weights)]

    def sentences(self) -> dict[str, str]:
        """Every sentence that may go on a record as a reason, by its key: for `Sentences.add`."""
        found: dict[str, str] = {}
        for sort in self._by_name.values():
            for aim in sort.every_aim():
                for key, sentence in aim.project.sentences(sort.reason_key(aim)).items():
                    if key in found:
                        raise ValueError(f"{sort}: two reasons have the key '{key}'. Rename an aim")
                    found[key] = sentence
        return found

    def stages(self) -> Iterator[tuple[ActorSort, Aim, Project[Any]]]:
        """Every project of theirs, and the one for its steps if it has any, with whose it is and what for."""
        for sort in self._by_name.values():
            for aim in sort.every_aim():
                for stage in aim.project.stages:
                    yield sort, aim, stage


# ---- Who is in the town


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Actor(Group):
    """One actor in the town. Make it with `bring_in`, and end it as anything else: `tx.end(actor)`.

    Its members stay when it ends. They no longer have it, since only what stands counts.
    """

    sort: ActorSort
    seat: int | None = None
    """The id of what it has its seat in, such as a church or a castle. It may be gone: see `seat_of`."""
    begins: dict[str, int] = field(default_factory=dict[str, int])
    """For each aim with a date that is given: the year from which this actor wants it."""

    def __post_init__(self) -> None:
        if self.seat is not None and not isinstance(self.sort, Body):
            raise ValueError(f"{self.sort} cannot have a seat: only a body can")

    @property
    def source(self) -> Source:
        """For `world.act(by=actor.source)`: who made it, as the record will say."""
        return Source(Mover.ACTOR, self.sort.title)


def bring_in(
    world: World, tx: Transaction, sort: ActorSort, *, name: str = "", seat: int | None = None
) -> Actor:
    """An actor comes, or is formed. A second one of a sort needs a name of its own: its chances go by it."""
    name = name or sort.name
    if any(other.name == name for other in tx.ask.standing(Actor)):
        raise ValueError(f"there is an actor with the name '{name}' already: give this one another")
    begins = {aim.name: drawn_date(world, name, aim.name, aim.given) for aim in sort.every_aim() if aim.given}
    return tx.add(Actor, name=name, sort=sort, seat=seat, begins=begins)


NEVER = 10**9
"""The year from which an aim is wanted in a town where it never is."""


def drawn_date(world: World, actor: str, aim: str, given: Given) -> int:
    """The year from which it is wanted here. Whether it is wanted at all is drawn by itself, so that the
    odds move no date."""
    shift = world.rng(actor, f"the date of {aim}").uniform(-given.spread, given.spread)
    if given.odds < 1 and world.rng(actor, f"whether {aim}").random() >= given.odds:
        return NEVER
    return given.earliest + round(shift)


def join(tx: Transaction, member: Group, actor: Actor) -> None:
    """Somebody becomes a member of a body, and stays with all others he belongs to."""
    if not isinstance(actor.sort, Body) or actor not in tx.ask.standing(Actor):
        raise ValueError(f"nobody can join {actor.name}: it is no body of people that is there now")
    if actor.id not in member.belongs_to:
        tx.change(member).belongs_to.append(actor.id)


def members_of[Kind: Group](ask: Ask, actor: Group, kind: type[Kind]) -> list[Kind]:
    """Who belongs to it now, by when they came."""
    return [one for one in ask.standing(kind) if actor.id in one.belongs_to]
