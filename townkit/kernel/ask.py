"""Questions about what stands and stood. Whatever is not the kernel reads the world through these."""

from .store import Entry, Store, stands_in


class Ask:
    """Every question takes a class and also finds its subclasses. Answers run from the lowest id up.

    `Record` asks for all things, and `Group` for all people. The answers are to be read, not changed.
    While an act is open, they take in what it has done so far.
    """

    def __init__(self, store: Store) -> None:
        self._store = store

    @property
    def year(self) -> int:
        """The present year."""
        return self._store.year

    def find[Kind: Entry](self, kind: type[Kind], entry_id: int) -> Kind:
        """The one with this id, whether it still stands or not."""
        found = self._store.find(entry_id)
        if not isinstance(found, kind):
            raise TypeError(f"{found!r} is not a {kind.__name__}")
        return found

    def standing[Kind: Entry](self, kind: type[Kind]) -> list[Kind]:
        """What stands now. This does not look through what has ended."""
        return [entry for entry in self._store.maybe_standing(kind) if stands_in(entry, self.year)]

    def stood_in[Kind: Entry](self, kind: type[Kind], year: int) -> list[Kind]:
        """What stood in a year, from its start until before its end. This looks through everything."""
        if year > self.year:
            raise ValueError(f"what stands in {year} is not known in {self.year}")
        return [entry for entry in self._store.ever(kind) if stands_in(entry, year)]

    def ever[Kind: Entry](self, kind: type[Kind]) -> list[Kind]:
        """Everything there ever was, also what was made and unmade in one year."""
        return list(self._store.ever(kind))
