"""Views: what is worked out from the world, and kept until something it depends on changes.

    @view(depends=(Spring, Brook))
    def wet_ground(ask: Ask) -> NDArray[np.bool_]:
        ...

    wet = ask.view(wet_ground)

A view depends on kinds of record or of people, on other views, and on the year, the ground and the conditions
of the times if it says so.
Its function is handed an `Ask` that refuses all else, so a view cannot read what it did not declare. It is
worked out when it is first asked for, and again only after a change to what it depends on.

One that costs much, or that all should see alike, can say that it is an overlay. Then it is worked out once
in a turn and held by whoever runs the turn, and `ask.view` refuses it unless told `now=True`.
"""

from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, fields, is_dataclass
from functools import cache
from typing import TYPE_CHECKING, Any, cast

import numpy as np
from shapely import STRtree
from shapely.geometry.base import BaseGeometry

from .people import Group
from .records import Record
from .store import Entry

if TYPE_CHECKING:
    from .ask import Ask


EVERY_CONDITION = "every condition"
"""In the `conditions` of a view that finds the names of those it reads in the world, such as on a group. So
they cannot be written in the code. A change of any condition makes it old."""


class View[Answer]:
    """Something that can be worked out from the world. `ask.view` gives the answer."""

    def __init__(
        self,
        name: str,
        work_out: "Callable[[Ask], Answer]",
        depends: Sequence[object],
        year: bool = False,
        ground: bool = False,
        overlay: bool = False,
        conditions: Sequence[str] = (),
    ) -> None:
        self.name = name
        self.work_out = work_out
        self.kinds: list[type[Entry]] = []
        """The kinds it may read. A kind stands for its subclasses too."""
        self.views: list[View[Any]] = []
        """The views it may ask."""
        self.reads_year = year
        self.reads_ground = ground
        self.conditions = tuple(conditions)
        """The conditions of the times that it reads itself."""
        for one in depends:
            if isinstance(one, View):
                self.views.append(one)
            elif isinstance(one, type) and issubclass(one, Record | Group):
                self.kinds.append(one)
            else:
                raise TypeError(f"the view {name} cannot depend on {one!r}: it is no kind and no view")
        kinds_of_views = [kind for other in self.views for kind in other.all_kinds]
        self.all_kinds = tuple(dict.fromkeys([*self.kinds, *kinds_of_views]))
        """The kinds that make it old: its own, and those of the views it asks."""
        self.ages = year or any(other.ages for other in self.views)
        """Whether a new year makes it old."""
        self.on_ground = ground or any(other.on_ground for other in self.views)
        """Whether it is old when the ground moves."""
        of_views = [name for other in self.views for name in other.all_conditions]
        self.all_conditions = tuple(dict.fromkeys([*self.conditions, *of_views]))
        """The conditions that make it old when they change."""
        self.is_overlay = overlay or any(other.is_overlay for other in self.views)
        """Whether it is worked out once in a turn. What asks an overlay is one too."""

    def __repr__(self) -> str:
        return f"the view {self.name}"

    def check_kind(self, kind: type[Entry]) -> None:
        if not issubclass(kind, tuple(self.kinds)):
            raise ValueError(f"{self!r} reads {kind.__name__}, and does not say that it depends on it")

    def check_view(self, other: "View[Any]") -> None:
        """This refuses a circle too. A view can only name views that were made before it."""
        if other not in self.views:
            raise ValueError(f"{self!r} asks {other!r}, and does not say that it depends on it")

    def check_year(self) -> None:
        if not self.reads_year:
            raise ValueError(f"{self!r} reads the year, and does not say so with year=True")

    def check_ground(self) -> None:
        if not self.reads_ground:
            raise ValueError(f"{self!r} reads the ground, and does not say so with ground=True")

    def check_condition(self, name: str) -> None:
        if name not in self.conditions and EVERY_CONDITION not in self.conditions:
            raise ValueError(
                f"{self!r} reads the condition '{name}', and does not name it in its `conditions`"
            )


def view[Answer](
    *,
    depends: Sequence[type[Entry] | View[Any]],
    year: bool = False,
    ground: bool = False,
    overlay: bool = False,
    conditions: Sequence[str] = (),
) -> "Callable[[Callable[[Ask], Answer]], View[Answer]]":
    """Makes a function a view. `year=True` is for one that reads the present year, and `ground=True` for one
    that reads the ground. What reads the ground alone has no kinds: `depends=()`. `overlay=True` is for one
    that is worked out once in a turn. `conditions` names those of the times that it reads.

    What stands may change with the year too, when an end comes that was set beforehand. That is a change to
    its kind, and needs no `year=True`.
    """

    def define(work_out: "Callable[[Ask], Answer]") -> View[Answer]:
        return View(work_out.__name__, work_out, depends, year, ground, overlay, conditions)

    return define


# ---- Keeping an answer as it is


def protect(answer: object, name: str) -> None:
    """Locks the arrays in an answer, and refuses what cannot be locked. Whoever asks gets the same object.

    It looks into tuples and frozen dataclasses. Records in an answer are not protected, here or anywhere.
    """
    if isinstance(answer, Record | Group):
        return  # said first, for an answer may hold thousands
    if isinstance(answer, np.ndarray):
        answer.setflags(write=False)
    elif isinstance(answer, list | dict | set | Iterator) or is_open_dataclass(answer):
        raise TypeError(
            f"the view {name} answers with a {type(answer).__name__}, which whoever asks could spoil: "
            "use a tuple, a frozenset, a MappingProxyType, an array or a frozen dataclass"
        )
    else:
        for part in parts_of(answer):
            # Records are passed over here too: a tuple may hold thousands.
            if not isinstance(part, Record | Group):
                protect(part, name)


def is_open_dataclass(answer: object) -> bool:
    if not is_dataclass(answer) or isinstance(answer, Record | Group):
        return False
    return not cast(Any, answer).__dataclass_params__.frozen


def parts_of(answer: object) -> Sequence[object]:
    if isinstance(answer, tuple):
        return cast(tuple[object, ...], answer)
    if is_dataclass(answer) and not isinstance(answer, Record | Group):
        return [getattr(answer, one.name) for one in fields(answer)]
    return ()


# ---- The first view: where things are


@dataclass(frozen=True, slots=True)
class Index[Kind: Record[Any]]:
    """The things of a kind that stand, by where they are. The tree counts them as the tuple does."""

    things: tuple[Kind, ...]
    tree: STRtree

    def near(self, shape: BaseGeometry, metres: float) -> list[Kind]:
        found = self.tree.query(shape, predicate="dwithin", distance=metres)
        return [self.things[place] for place in sorted(found.tolist())]


@cache
def index_of[Kind: Record[Any]](kind: type[Kind]) -> View[Index[Kind]]:
    """The index of a kind. It is one view for each kind, made when it is first needed."""

    def work_out(ask: "Ask") -> Index[Kind]:
        things = tuple(ask.standing(kind))
        return Index(things, STRtree([thing.geom for thing in things]))

    return View(f"index_of({kind.__name__})", work_out, depends=[kind])
