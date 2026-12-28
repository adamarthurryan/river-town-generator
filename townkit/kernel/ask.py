"""Questions about what stands and stood. Whatever is not the kernel reads the world through these."""

from collections.abc import Iterable, Iterator, Mapping

from .store import Entry, Store, stands_in


class Ask:
    """Every question takes a class and also finds its subclasses. Answers run from the lowest id up.

    `Record` asks for all things, and `Group` for all people. The answers are to be read, not changed.

    `drafts` are changes that are not in the world yet, by id. They are seen in place of what the world has,
    so that an act can ask about its own work. The mapping is read anew at each question.
    """

    def __init__(self, store: Store, drafts: Mapping[int, Entry] | None = None) -> None:
        self._store = store
        self._drafts = {} if drafts is None else drafts

    @property
    def year(self) -> int:
        """The present year."""
        return self._store.year

    def find[Kind: Entry](self, kind: type[Kind], entry_id: int) -> Kind:
        """The one with this id, whether it still stands or not."""
        found = self._drafts.get(entry_id) or self._store.find(entry_id)
        if not isinstance(found, kind):
            raise TypeError(f"{found!r} is not a {kind.__name__}")
        return found

    def standing[Kind: Entry](self, kind: type[Kind]) -> list[Kind]:
        """What stands now. This does not look through what has ended."""
        latest = self._latest(kind, self._store.maybe_standing(kind))
        return [entry for entry in latest if stands_in(entry, self.year)]

    def stood_in[Kind: Entry](self, kind: type[Kind], year: int) -> list[Kind]:
        """What stood in a year, from its start until before its end. This looks through everything."""
        if year > self.year:
            raise ValueError(f"what stands in {year} is not known in {self.year}")
        return [entry for entry in self.ever(kind) if stands_in(entry, year)]

    def ever[Kind: Entry](self, kind: type[Kind]) -> list[Kind]:
        """Everything there ever was, also what was made and unmade in one year."""
        return list(self._latest(kind, self._store.ever(kind)))

    def _latest[Kind: Entry](self, kind: type[Kind], entries: Iterable[Entry]) -> Iterator[Kind]:
        """These entries, each as its draft if it has one, and then the drafts of new ones."""
        for entry in entries:
            latest = self._drafts.get(entry.id, entry)
            if isinstance(latest, kind):
                yield latest
        for entry_id, draft in self._drafts.items():
            if entry_id >= self._store.next_id and isinstance(draft, kind):
                yield draft
