"""Where the things and the people of a world are kept. Only the kernel uses this.

Packs and projects read through `Ask`, and change through a transaction.
"""

from collections import defaultdict
from collections.abc import Collection, Mapping, Sequence
from copy import copy
from dataclasses import fields
from typing import Any, cast

from .ground import AnyGround
from .names import not_known
from .people import Group
from .records import Record

type Entry = Record[Any] | Group
"""Whatever has an id, a start and an end."""


def stands_in(entry: Entry, year: int) -> bool:
    """From its start on, and no longer in the year it ends. What starts and ends in one year stood never."""
    return entry.start <= year and (entry.end is None or year < entry.end)


def copy_of[Kind: Entry](entry: Kind) -> Kind:
    """A copy with lists of its own, so that adding to those of the entry leaves the copy as it is."""
    kept = copy(entry)
    for one in fields(entry):
        value = getattr(entry, one.name)
        if isinstance(value, list | dict | set):
            setattr(kept, one.name, copy(value))
    return kept


def is_as(before: Entry, now: Entry) -> bool:
    """Whether an entry is still as its copy. Working data counts too, since a view may read it."""
    for one in fields(now):
        old = getattr(before, one.name)
        new = getattr(now, one.name)
        if old is new:
            continue
        # Only a list, dict or set is compared by what is in it. An array or a shape is replaced, not changed.
        if not isinstance(new, list | dict | set):
            return False
        try:
            if old != new:
                return False
        except ValueError:  # Two arrays in a list cannot be compared so. Then they are not the same one.
            return False
    return True


class Store:
    """Every entry there ever was, by id, and by class for quick answers.

    An id is the number of entries made before it, things and people counted together.

    Each class has a mark, a number that goes up whenever an entry of that class or of a subclass changes. It
    never goes down, also not when an act is undone. So what was worked out under one mark holds as long as
    the mark is the same. The ground has a mark too.
    """

    def __init__(self, year: int, ground: AnyGround) -> None:
        self.year = year
        self.ground = ground
        self.ground_mark = 0
        self.conditions: Mapping[str, float] = {}
        """How the times are now, by name."""
        self.in_act = False
        """Whether an act is open."""
        self._entries: list[Entry] = []
        # An entry is listed under its class and every class above it. All lists run from the lowest id up.
        self._ever: defaultdict[type, list[Entry]] = defaultdict(list)
        self._standing: defaultdict[type, dict[int, Entry]] = defaultdict(dict)
        self._marks: defaultdict[type, int] = defaultdict(int)
        self._touched: dict[int, Entry] = {}
        """What the open act has touched, by id, each as it was when the marks were last right."""

    @property
    def next_id(self) -> int:
        """The id of the entry that is made next."""
        return len(self._entries)

    def find(self, entry_id: int) -> Entry:
        if not 0 <= entry_id < self.next_id:
            raise LookupError(f"nothing has the id {entry_id}")
        return self._entries[entry_id]

    def ever[Kind: Entry](self, kind: type[Kind]) -> Sequence[Kind]:
        return cast(Sequence[Kind], self._ever.get(kind, []))

    def maybe_standing[Kind: Entry](self, kind: type[Kind]) -> Collection[Kind]:
        """All that stands now, and the few that have ended since they were last sorted out."""
        return cast(Collection[Kind], self._standing.get(kind, {}).values())

    def condition(self, name: str) -> float:
        if name not in self.conditions:
            raise LookupError(not_known("the condition", name, self.conditions))
        return self.conditions[name]

    def add(self, entry: Entry) -> None:
        if entry.id != self.next_id:
            raise ValueError(f"{entry!r} is new, and should have the id {self.next_id}")
        if entry.start > self.year:
            raise ValueError(f"{entry!r} would start in {entry.start}, and it is {self.year}")
        if entry.end is not None and entry.end < entry.start:
            raise ValueError(f"{entry!r} would end in {entry.end}, before its start in {entry.start}")
        self._entries.append(entry)
        for kind in type(entry).__mro__:
            self._ever[kind].append(entry)
            if stands_in(entry, self.year):
                self._standing[kind][entry.id] = entry
        self._raise_marks(entry)

    def sort_out(self, entry: Entry) -> None:
        """Takes an entry that has ended from those that stand. Questions are answered well without this."""
        for kind in type(entry).__mro__:
            self._standing[kind].pop(entry.id, None)

    def forget_from(self, entry_id: int) -> None:
        """Takes out the entry with this id and all that came after it, as if they had never been made."""
        while self.next_id > entry_id:
            entry = self._entries.pop()
            self.sort_out(entry)
            for kind in type(entry).__mro__:
                self._ever[kind].pop()

    # ---- The year and the acts, and what they change

    def advance(self, year: int) -> None:
        """Goes on to a later year, and sorts out what has its end by then."""
        self.year = year
        # Every entry is listed under `object` too.
        for entry in list(self._standing[object].values()):
            if not stands_in(entry, year):
                self.sort_out(entry)
                self._raise_marks(entry)

    def move_ground(self, ground: AnyGround) -> None:
        """Puts another ground in place of the present one."""
        self.ground = ground
        self.ground_mark += 1

    def touch(self, before: Entry) -> None:
        """The open act is about to change an entry, or has made it. This is a copy of how it is now."""
        self._touched[before.id] = before

    def end_act(self) -> None:
        """The act was done or undone. Nothing that it touched is as it was while the act was open."""
        for before in self._touched.values():
            self._raise_marks(before)
        self._touched.clear()
        self.in_act = False

    def mark(self, kind: type[Entry]) -> int:
        """The mark of a class. It is right after `mark_changes`."""
        return self._marks[kind]

    def mark_changes(self) -> None:
        """Raises the marks for what the open act has changed since this was last called.

        An act sets attributes on the entry itself, at any time after it touched it. So they are compared.
        """
        for entry_id, before in self._touched.items():
            entry = self._entries[entry_id]
            if not is_as(before, entry):
                self._touched[entry_id] = copy_of(entry)
                self._raise_marks(entry)

    def _raise_marks(self, entry: Entry) -> None:
        for kind in type(entry).__mro__:
            self._marks[kind] += 1
