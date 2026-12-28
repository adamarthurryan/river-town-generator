"""Where the things and the people of a world are kept. Only the kernel uses this.

Packs and projects read through `Ask`, and change through a transaction.
"""

from collections import defaultdict
from collections.abc import Collection, Sequence
from typing import Any, cast

from .people import Group
from .records import Record

type Entry = Record[Any] | Group
"""Whatever has an id, a start and an end."""


def stands_in(entry: Entry, year: int) -> bool:
    """From its start on, and no longer in the year it ends. What starts and ends in one year stood never."""
    return entry.start <= year and (entry.end is None or year < entry.end)


class Store:
    """Every entry there ever was, by id, and by class for quick answers.

    An id is the number of entries made before it, things and people counted together.
    """

    def __init__(self, year: int) -> None:
        self.year = year
        self.in_act = False
        """Whether an act is open."""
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

    def ever[Kind: Entry](self, kind: type[Kind]) -> Sequence[Kind]:
        return cast(Sequence[Kind], self._ever.get(kind, []))

    def maybe_standing[Kind: Entry](self, kind: type[Kind]) -> Collection[Kind]:
        """All that stands now, and the few that have ended since they were last sorted out."""
        return cast(Collection[Kind], self._standing.get(kind, {}).values())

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
