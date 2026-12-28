"""Where the things and the people of a world are kept. Only the kernel uses this.

Packs and projects read through `Ask`. A transaction is the only one that calls `apply`.
"""

from collections import defaultdict
from collections.abc import Collection, Mapping, Sequence
from copy import copy
from dataclasses import fields
from typing import Any

from .people import Group
from .records import Record

type Entry = Record[Any] | Group
"""Whatever has an id, a start and an end."""


def stands_in(entry: Entry, year: int) -> bool:
    """From its start on, and no longer in the year it ends. What starts and ends in one year stood never."""
    return entry.start <= year and (entry.end is None or year < entry.end)


def draft_of[Kind: Entry](entry: Kind) -> Kind:
    """A copy to make changes on. It has lists of its own, so adding to them leaves the entry as it is."""
    draft = copy(entry)
    for one in fields(entry):
        value = getattr(entry, one.name)
        if isinstance(value, list | dict | set):
            setattr(draft, one.name, copy(value))
    return draft


class Store:
    """Every entry there ever was, by id, and by class for quick answers.

    An id is the number of entries made before it, things and people counted together.
    """

    def __init__(self, year: int) -> None:
        self.year = year
        self._entries: list[Entry] = []
        # An entry is listed under its class and every class above it. All lists run from the lowest id up.
        self._ever: defaultdict[type, list[Entry]] = defaultdict(list)
        self._standing: defaultdict[type, dict[int, Entry]] = defaultdict(dict)

    @property
    def next_id(self) -> int:
        """The id of the entry that is made next."""
        return len(self._entries)

    def find(self, entry_id: int) -> Entry:
        if not 0 <= entry_id < self.next_id:
            raise LookupError(f"nothing has the id {entry_id}")
        return self._entries[entry_id]

    def ever(self, kind: type[Entry]) -> Sequence[Entry]:
        return self._ever.get(kind, [])

    def maybe_standing(self, kind: type[Entry]) -> Collection[Entry]:
        """All that stands now, and the few whose end was set beforehand and has come since."""
        return self._standing.get(kind, {}).values()

    def apply(self, drafts: Mapping[int, Entry]) -> None:
        """Takes in the drafts of one act, by id: new entries, lowest id first, and changed copies.

        A new entry is kept as it is. The values of a changed copy go to the entry that was there, so whoever
        holds that entry sees the change. If one draft is refused, nothing is changed.
        """
        self._check(drafts.values())
        for draft in drafts.values():
            if draft.id == self.next_id:
                self._add(draft)
            else:
                self._change(draft)

    def _check(self, drafts: Collection[Entry]) -> None:
        next_id = self.next_id
        for draft in drafts:
            if draft.end is not None and draft.end < draft.start:
                raise ValueError(f"{draft!r} would end in {draft.end}, before its start in {draft.start}")
            if draft.id >= self.next_id:
                if draft.id != next_id:
                    raise ValueError(f"{draft!r} is new, and should have the id {next_id}")
                if draft.start > self.year:
                    raise ValueError(f"{draft!r} would start in {draft.start}, and it is {self.year}")
                next_id += 1
            else:
                self._check_change(draft)

    def _check_change(self, draft: Entry) -> None:
        entry = self.find(draft.id)
        if type(entry) is not type(draft):
            raise TypeError(f"{draft!r} cannot take the place of {entry!r}")
        if draft.start != entry.start:
            raise ValueError(f"{entry!r} started in {entry.start}, and that cannot change")
        if not stands_in(entry, self.year):
            raise ValueError(f"{entry!r} ended in {entry.end}, and can no longer change")
        if draft.end is not None and draft.end < self.year:
            raise ValueError(f"{entry!r} cannot end in {draft.end}, for it is {self.year}")

    def _add(self, entry: Entry) -> None:
        self._entries.append(entry)
        for kind in type(entry).__mro__:
            self._ever[kind].append(entry)
            if stands_in(entry, self.year):
                self._standing[kind][entry.id] = entry

    def _change(self, draft: Entry) -> None:
        entry = self._entries[draft.id]
        for one in fields(entry):
            setattr(entry, one.name, getattr(draft, one.name))
        if not stands_in(entry, self.year):
            for kind in type(entry).__mro__:
                del self._standing[kind][entry.id]
