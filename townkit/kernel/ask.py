"""Questions about what stands and stood. Whatever is not the kernel reads the world through these."""

from typing import Any, NamedTuple

import numpy as np
from shapely.geometry.base import BaseGeometry

from .chance import Chance
from .ground import AnyGround
from .records import Record
from .store import Entry, Store, stands_in
from .views import EVERY_CONDITION, View, index_of, protect


class Kept(NamedTuple):
    """The answer of a view, and how things were when it was worked out."""

    marks: tuple[float, ...]
    answer: Any


class Ask:
    """Every question takes a class and also finds its subclasses. Answers run from the lowest id up.

    `Record` asks for all things, and `Group` for all people. The answers are to be read, not changed.
    While an act is open, they take in what it has done so far.
    """

    def __init__(self, store: Store, chance: Chance) -> None:
        self._store = store
        self._chance = chance
        self._kept: dict[View[Any], Kept] = {}
        self._reader: View[Any] | None = None
        """The view that this is handed to, if it is handed to one. It may read only what it declared."""

    @property
    def year(self) -> int:
        """The present year."""
        if self._reader:
            self._reader.check_year()
        return self._store.year

    def condition(self, name: str) -> float:
        """How the times are now in one respect, such as how much trade passes."""
        if self._reader:
            self._reader.check_condition(name)
        return self._store.condition(name)

    def ground[Kind: AnyGround](self, kind: type[Kind]) -> Kind:
        """The present ground. The class says what it is, as it does for things, so its maps have types."""
        if self._reader:
            self._reader.check_ground()
        ground = self._store.ground
        if not isinstance(ground, kind):
            raise TypeError(f"the ground is a {type(ground).__name__}, not a {kind.__name__}")
        return ground

    def find[Kind: Entry](self, kind: type[Kind], entry_id: int) -> Kind:
        """The one with this id, whether it still stands or not."""
        self._check_kind(kind)
        found = self._store.find(entry_id)
        if not isinstance(found, kind):
            raise TypeError(f"{found!r} is not a {kind.__name__}")
        return found

    def standing[Kind: Entry](self, kind: type[Kind]) -> list[Kind]:
        """What stands now. This does not look through what has ended."""
        self._check_kind(kind)
        year = self._store.year
        return [entry for entry in self._store.maybe_standing(kind) if stands_in(entry, year)]

    def stood_in[Kind: Entry](self, kind: type[Kind], year: int) -> list[Kind]:
        """What stood in a year, from its start until before its end. This looks through everything."""
        self._check_kind(kind)
        if year > self._store.year:
            raise ValueError(f"what stands in {year} is not known in {self._store.year}")
        return [entry for entry in self._store.ever(kind) if stands_in(entry, year)]

    def ever[Kind: Entry](self, kind: type[Kind]) -> list[Kind]:
        """Everything there ever was, also what was made and unmade in one year."""
        self._check_kind(kind)
        return list(self._store.ever(kind))

    def near[Kind: Record[Any]](self, kind: type[Kind], shape: BaseGeometry, metres: float) -> list[Kind]:
        """What stands within so many metres of a shape. With 0 metres, what touches it or lies over it."""
        self._check_kind(kind)
        if not metres >= 0:
            raise ValueError(f"nothing can be {metres} metres near")
        return self._answer(index_of(kind)).near(shape, metres)

    def draws_of(self, owner: Entry, purpose: str) -> np.random.Generator:
        """What is drawn once and for all for a thing, such as how the ground beside it is divided. Each time
        it gives the same draws from the first on, so a view may use it. It needs no `depends`: what a thing
        is drawn by never changes."""
        return self._chance.fixed(owner, purpose)

    def view[Answer](self, view: View[Answer], *, now: bool = False) -> Answer:
        """The answer of a view. Whoever asks gets the same object, until something the view reads changes.

        An overlay is refused, for it is held for the turn. `now=True` gives it as things are now.
        """
        if self._reader:
            self._reader.check_view(view)
        elif view.is_overlay and not now:
            raise ValueError(
                f"{view!r} is an overlay, which is worked out once in a turn and held. Ask whoever holds it, "
                "or say now=True to have it worked out as things are now"
            )
        return self._answer(view)

    def _answer[Answer](self, view: View[Answer]) -> Answer:
        self._store.mark_changes()
        marks: tuple[float, ...] = tuple(self._store.mark(kind) for kind in view.all_kinds)
        # The numbers themselves: what is worked out from them is as old as they are.
        names = view.all_conditions
        if EVERY_CONDITION in names:
            names = tuple(self._store.conditions)
        marks += tuple(self._store.condition(name) for name in names)
        if view.ages:
            marks = (*marks, self._store.year)
        if view.on_ground:
            marks = (*marks, self._store.ground_mark)
        kept = self._kept.get(view)
        if kept is None or kept.marks != marks:
            answer = view.work_out(self._for(view))
            protect(answer, view.name)
            kept = self._kept[view] = Kept(marks, answer)
        return kept.answer

    def _for(self, view: View[Any]) -> "Ask":
        """The same questions, for the function of a view. What is kept is shared."""
        ask = Ask(self._store, self._chance)
        ask._kept = self._kept
        ask._reader = view
        return ask

    def _check_kind(self, kind: type[Entry]) -> None:
        if self._reader:
            self._reader.check_kind(kind)
