"""The only way to change the world: an act, which is done whole or not at all. And the history of acts.

    with world.act(by=RAIN, why=Reason("spring.rose")) as tx:
        spring = tx.add(Spring, geom=outline)
        for well in tx.ask.standing(Well):
            if well.geom.within(outline):
                tx.end(well)
        if not tx.ask.standing(Well):
            tx.give_up("no well would be left")
    if not tx.done:
        ...  # nothing has changed, and tx.given_up says why

A change is made at once, so the code inside an act sees its own work. If the act gives up, or fails with an
error, all of it is undone.
"""

from collections import defaultdict
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, fields
from types import TracebackType
from typing import Any, NoReturn, Protocol, Self

from shapely import Polygon

from .ask import Ask
from .ground import GroundMove
from .reasons import Reason
from .records import Earlier, Record, Source
from .store import Entry, Store, copy_of, stands_in

# ---- The history


@dataclass(frozen=True, slots=True)
class Told:
    """What the log says of an act."""

    title: Reason
    note: Reason | None
    short: Reason | None = None
    """A word or two, for a mark on a time line."""
    minor: bool = False
    """Whether its mark gives way to those of others where they would run into each other."""
    closing: Reason | None = None
    """What a reader is asked at the end, if this is the last act told that has a question."""


@dataclass(frozen=True, slots=True)
class Act:
    """One thing that was done: when, by whom, why, and the ids of all it touched."""

    year: int
    by: Source
    why: Reason
    added: tuple[int, ...]
    ended: tuple[int, ...]
    reshaped: tuple[int, ...]
    changed: tuple[int, ...]
    """What was there already, and had another saved attribute set, such as an address."""
    ground_moved: bool
    """Whether it changed the ground. Where, is known by the things it made or ended."""
    told: Told | None


class Check(Protocol):
    """A function that looks at the world after each act of a debug run, and says what is wrong, or None.

    It is called while the act can still be undone, and is known by its name. It is handed what the act did.
    """

    __name__: str

    def __call__(self, ask: Ask, act: Act, /) -> str | None: ...


class CheckFailed(Exception):  # noqa: N818  Its name says more than "error" would.
    """An act left the world in a state that a check refuses. All of the act was undone."""


class History:
    """The acts that were done, in order. An act that was given up is not among them."""

    def __init__(self) -> None:
        self._acts: list[Act] = []
        self._by_id: defaultdict[int, list[Act]] = defaultdict(list)

    @property
    def acts(self) -> Sequence[Act]:
        return self._acts

    @property
    def log(self) -> list[Act]:
        """The acts that are told."""
        return [act for act in self._acts if act.told is not None]

    def of(self, entry_id: int) -> Sequence[Act]:
        """The acts that touched the one with this id. The first made it."""
        return self._by_id.get(entry_id, [])

    def keep(self, act: Act) -> None:
        """Only a transaction calls this."""
        self._acts.append(act)
        for entry_id in dict.fromkeys((*act.added, *act.ended, *act.reshaped, *act.changed)):
            self._by_id[entry_id].append(act)


# ---- The transaction

# These cannot be set by hand on what `change` gives. Each has its own way, or never changes.
NOT_BY_HAND = frozenset({"id", "start", "by", "cause", "replaces", "end", "why", "geom", "was"})


class GivenUp(Exception):  # noqa: N818  It is not an error.
    """Leaves an act that is given up. It goes no further than the `with` of the act."""


class Transaction:
    """One act while it is being done. `World.act` makes it, and it serves one `with`."""

    def __init__(
        self,
        store: Store,
        ask: Ask,
        history: History,
        by: Source,
        why: Reason,
        checks: Sequence[Check] = (),
    ) -> None:
        self.ask = ask
        self.by = by
        self.why = why
        self.done = False
        """Whether the act was carried out. False as long as it is open."""
        self.given_up: str | None = None
        """Why it was given up, for whoever tries the next option."""
        self._store = store
        self._history = history
        self._checks = checks
        self._begun = False
        self._open = False
        self._first_new = 0
        self._ground = store.ground
        self._before: dict[int, Entry] = {}
        """What it has touched, by id, each as it was."""
        self._ended: list[int] = []
        self._reshaped: list[int] = []
        self._told: Told | None = None

    # ---- What an act can do

    def add[**Values, Kind: Entry](
        self, kind: Callable[Values, Kind], *args: Values.args, **values: Values.kwargs
    ) -> Kind:
        """Makes a thing, or a group of people: `tx.add(Spring, geom=outline)`.

        The act gives the id and the source, and also the start and the cause if they are not given here.
        """
        self._check_open()
        make: Callable[..., Kind] = kind
        supplied = {"start": self._store.year, "cause": self.why}
        entry = make(*args, id=self._store.next_id, by=self.by, **(supplied | values))
        self._store.add(entry)
        self._keep_before(entry)
        return entry

    def end(self, entry: Entry, why: Reason | None = None) -> None:
        """Ends it this year, for the reason of the act or for one of its own."""
        self._touch(entry)
        entry.end = self._store.year
        entry.why = why or self.why
        self._ended.append(entry.id)

    def replace[**Values, Kind: Record[Any]](
        self,
        old: Sequence[Record[Any]],
        kind: Callable[Values, Kind],
        /,  # A thing may have an attribute called `old`, as a street has.
        *args: Values.args,
        **values: Values.kwargs,
    ) -> Kind:
        """Ends the old ones, and makes a new thing that says it replaces them.

        One that this act has ended already is left as it is. So it can be ended first, for a reason of its
        own, and one thing can be replaced by several.
        """
        for one in old:
            if one.id not in self._ended:
                self.end(one)
        make: Callable[..., Kind] = kind
        return self.add(make, *args, replaces=[one.id for one in old], **values)

    def reshape[Kind: Record[Polygon]](self, thing: Kind, geom: Polygon) -> Kind:
        """Gives an outline another shape, and keeps the one it had. A line is replaced instead."""
        if thing.shape is not Polygon:
            raise TypeError(f"{thing!r} has no outline to reshape: replace it")
        thing.check_shape(geom)
        self._touch(thing)
        since = thing.was[-1].until if thing.was else thing.start
        # A shape that it had for less than a year is not kept.
        if since < self._store.year:
            thing.was.append(Earlier(self._store.year, thing.geom))
        thing.geom = geom
        self._reshaped.append(thing.id)
        return thing

    def change[Kind: Entry](self, entry: Kind) -> Kind:
        """The way to set any other attribute: `tx.change(spring).title = "Old spring"`."""
        self._touch(entry)
        return entry

    def move_ground[Move: GroundMove](self, move: Move) -> Move:
        """Carries out a move of the ground, and gives it back.

        It must start from the present ground. Of two moves in one act, the second starts from what the first
        one leaves.
        """
        self._check_open()
        if move.before is not self._store.ground:
            raise ValueError("this move starts from a ground that is not the present one: ask for it again")
        self._store.move_ground(move.after)
        return move

    def tell(
        self,
        title: Reason,
        note: Reason | None = None,
        *,
        short: Reason | None = None,
        minor: bool = False,
        closing: Reason | None = None,
    ) -> None:
        """Puts the act in the log. An act is told once. With `short` it is marked on the time line too, and a
        `minor` mark gives way to others. `closing` is the question the town ends with, if no later act has
        one."""
        self._check_open()
        if self._told is not None:
            raise ValueError(f"the act {self.why.key} is told already, as {self._told.title.key}")
        self._told = Told(title, note, short, minor, closing)

    def give_up(self, text: str) -> NoReturn:
        """Leaves the act and undoes all of it. The code goes on after the `with`."""
        self._check_open()
        self.given_up = text
        raise GivenUp(text)

    # ---- How it begins and ends

    def __enter__(self) -> Self:
        if self._store.in_act:
            raise RuntimeError(f"the act {self.why.key} cannot begin while another is open")
        if self._begun:
            raise RuntimeError(f"the act {self.why.key} is over: begin a new one")
        self._store.in_act = True
        self._begun = True
        self._open = True
        self._first_new = self._store.next_id
        self._ground = self._store.ground
        return self

    def __exit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> bool:
        try:
            if error is None and self.given_up is None:
                self._commit()
        finally:
            if not self.done:
                self._undo()
            self._open = False
            self._store.end_act()
        return isinstance(error, GivenUp)

    def _commit(self) -> None:
        act = Act(
            year=self._store.year,
            by=self.by,
            why=self.why,
            added=tuple(range(self._first_new, self._store.next_id)),
            ended=tuple(self._ended),
            reshaped=tuple(dict.fromkeys(self._reshaped)),
            changed=tuple(self._changed()),
            ground_moved=self._store.ground is not self._ground,
            told=self._told,
        )
        # Up to here an error undoes all. What comes after this is not undone, so it must not fail.
        self._check(act)
        for entry_id in self._ended:
            self._store.sort_out(self._store.find(entry_id))
        # An act that changed nothing, or working data only, leaves no trace.
        if act.added or act.ended or act.reshaped or act.changed or act.ground_moved or act.told:
            self._history.keep(act)
        self.done = True

    def _check(self, act: Act) -> None:
        for check in self._checks:
            if wrong := check(self.ask, act):
                raise CheckFailed(f"{check.__name__}, after the act {self.why.key} in {act.year}: {wrong}")

    def _undo(self) -> None:
        for entry_id, before in self._before.items():
            entry = self._store.find(entry_id)
            for one in fields(before):
                setattr(entry, one.name, getattr(before, one.name))
        self._store.forget_from(self._first_new)
        if self._store.ground is not self._ground:
            self._store.move_ground(self._ground)

    def _changed(self) -> Iterator[int]:
        """The ids of those that had an attribute set through `change`. Refuses what is not to be set so."""
        for entry_id, before in self._before.items():
            names = set(names_changed(before, self._store.find(entry_id)))
            if entry_id in self._ended:
                names -= {"end", "why"}
            if entry_id in self._reshaped:
                names -= {"geom", "was"}
            if refused := sorted(names & NOT_BY_HAND):
                raise ValueError(f"{before!r}: {', '.join(refused)} cannot be set through change()")
            if names and entry_id < self._first_new:
                yield entry_id

    def _touch(self, entry: Entry) -> None:
        self._check_open()
        if self._store.find(entry.id) is not entry:
            raise ValueError(f"{entry!r} is not in the world: was the act that made it given up?")
        if not stands_in(entry, self._store.year):
            raise ValueError(f"{entry!r} ended in {entry.end}, and can no longer change")
        if entry.id not in self._before:
            self._keep_before(entry)

    def _keep_before(self, entry: Entry) -> None:
        before = copy_of(entry)
        self._before[entry.id] = before
        self._store.touch(before)

    def _check_open(self) -> None:
        if not self._open or self.given_up is not None:
            raise RuntimeError(f"the act {self.why.key} is not open: changes are made inside its `with`")


def names_changed(before: Entry, now: Entry) -> Iterator[str]:
    """The attributes that differ. Of a thing, only the saved ones: working data has no history."""
    if isinstance(before, Record):
        names = [column.name for column in before.columns]
    else:
        names = [one.name for one in fields(before)]
    for name in names:
        old = getattr(before, name)
        new = getattr(now, name)
        if old is not new and old != new:
            yield name
