"""A field: a number for each place, such as how steep it is. People weigh places by their fields.

    class Shade(Field):
        name: str = "shade"
        meaning: str = "how much shade there is: 1 in deep wood, 0 in the open"
        low: str = "Sun"
        high: str = "Shade"
        measures: str = "Shade"
        unit: ClassVar[Unit] = PER_HUNDRED

        deep: float = param(guess(1.0), "share", "wood as thick as this gives full shade", least=0.1)

        def at(self, sight: Sight, places: Places) -> Numbers:
            ground = sight.ground
            return np.clip(ground.wood[ground.cells_at(places.middles)] / self.deep, 0, 1)

A field is asked about many places at once. One that is a map reads its map at the cells of the places. One
that is worked out from points does so for all of them. Whoever asks need not know which it is.

The contract is here and not with the model, because a site may have fields of its own.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, ClassVar, Protocol, Self

import numpy as np
from numpy.typing import ArrayLike, NDArray

from townkit.kernel.capabilities import Capability
from townkit.kernel.params import Parameters
from townkit.kernel.views import View

from .ground import Ground
from .maps import Numbers, locked

NOT_SAID = -1
"""In `Places.facing`: whoever made the places does not know what they front on."""


@dataclass(frozen=True, eq=False, init=False)
class Places:
    """Places that are weighed against each other. Each array has a line for each: east, and then south."""

    middles: Numbers
    """Where one would live or work: some way back from the street."""
    fronts: Numbers
    """Where one steps out onto the street."""
    facing: NDArray[np.int64]
    """The id of what each fronts on, or `NOT_SAID`. Then a field takes what is nearest to the front."""

    def __init__(
        self, middles: ArrayLike, fronts: ArrayLike | None = None, facing: ArrayLike | None = None
    ) -> None:
        """Without `fronts` they are the middles, as for places that are not on a street.

        Say what they are `facing` if you know it. The nearest may be another: at a corner, or if what they
        face was made this turn.
        """
        checked = as_places(middles)
        object.__setattr__(self, "middles", checked)
        object.__setattr__(self, "fronts", checked if fronts is None else as_places(fronts))
        if len(self.middles) != len(self.fronts):
            raise ValueError(f"{len(self.middles)} places cannot have {len(self.fronts)} fronts")
        ids = np.full(len(self.middles), NOT_SAID) if facing is None else np.array(facing, np.int64)
        if ids.shape != (len(self.middles),):
            raise ValueError(f"{len(self.middles)} places cannot be facing {ids.shape} things")
        object.__setattr__(self, "facing", locked(ids))

    def __len__(self) -> int:
        return len(self.middles)

    @classmethod
    def over(cls, ground: Ground, every: int) -> Self:
        """Places all over the map, row by row: the middle of one cell in so many, each way."""
        rows, columns = np.mgrid[every // 2 : ground.rows : every, every // 2 : ground.columns : every]
        return cls(ground.places_of((rows.ravel(), columns.ravel())))


def as_places(given: ArrayLike) -> Numbers:
    places = np.array(given, float).reshape(-1, 2)
    if not np.isfinite(places).all():
        raise ValueError("a place has a coordinate that is no number")
    return locked(places)


class Answers(Protocol):
    """Whatever can give the answer of a view: the present world, or what was found at the start of a turn."""

    def view[Answer](self, view: View[Answer], /) -> Answer: ...


class Sight:
    """What a field is handed: the ground, and the answers of the views that it says it reads."""

    def __init__(self, field: "Field", ground: Ground, answers: Answers) -> None:
        self.ground = ground
        self._field = field
        self._answers = answers

    def view[Answer](self, view: View[Answer]) -> Answer:
        if view not in self._field.reads:
            raise ValueError(f"{self._field} asks {view!r}, and does not name it in its `reads`")
        return self._answers.view(view)


@dataclass(frozen=True)
class Unit:
    """How a reader sees a number: `Unit(" min", lambda hours: 60 * hours)` writes 0.2 as "12 min"."""

    after: str = ""
    """What stands after the number, with a space before it if it needs one."""
    seen_as: Callable[[float], float] = float
    """From the number that is weighed to the one that is read."""

    def written(self, here: float, average: float) -> tuple[str, str]:
        """Both as short as they can be read, with more digits only while they look alike. The second has no
        unit, for it stands beside the first."""
        first = second = ""
        for more in range(3):
            first, second = (as_read(self.seen_as(number), more) for number in (here, average))
            if first != second:
                break
        return first + self.after, second


def as_read(number: float, more: int = 0) -> str:
    """A whole number from 10 on, and below that a decimal: 147, 13, 2.4, 0.7, 0.05. `more` adds digits."""
    size = abs(number)
    whole = len(str(int(size))) if size >= 1 else 0
    digits = whole + more + (size < 10)
    return f"{round(float(f'{number:.{digits}g}'), 3) + 0.0:g}"


PER_HUNDRED = Unit(" of 100", lambda share: 100 * share)
PERCENT = Unit("%", lambda share: 100 * share)


class Field(Parameters, ABC):
    """The base of all fields. The numbers it works with are its parameters, so a pack can set them."""

    name: str
    """What weights call it, such as `flow.below`."""
    meaning: str
    """What it measures, and what its lowest and highest numbers stand for."""
    low: str
    """The least of it in a few words, for the key of a map."""
    high: str
    """The most of it, in the same way."""
    measures: str
    """What is measured, as a reader sees it: "Length of walk to the middle". It must be true whether there is
    much of it or little, so it claims nothing: not "A short walk"."""
    unit: ClassVar[Unit] = Unit()
    """How its numbers are written for a reader."""
    runs: ClassVar[tuple[float, float]] = (0, 1)
    """From where to where it runs, as a rule. A map is coloured between the two. Nothing is cut off there."""
    live: ClassVar[bool] = False
    """Whether it sees what stands at the moment it is asked. If not, it sees the town as it was when people
    began to choose this turn, and so all of them see the same."""

    def __post_init__(self) -> None:
        super().__post_init__()
        for what in ("name", "meaning", "low", "high", "measures"):
            if not getattr(self, what).strip():
                raise ValueError(f"{type(self).__name__}: a field needs a text for `{what}`")

    def __str__(self) -> str:
        return f"the field '{self.name}'"

    @property
    def requires(self) -> tuple[Capability, ...]:
        """What some part must provide, or nobody can use the field."""
        return ()

    @property
    def reads(self) -> tuple[View[Any], ...]:
        """The views it may ask. The ground it may always read."""
        return ()

    @abstractmethod
    def at(self, sight: Sight, places: Places) -> Numbers:
        """A finite number for each place."""


def fading(metres: Numbers, reach: Numbers | float) -> Numbers:
    """1 at no distance, about a third at the reach, a twentieth at three times the reach."""
    return np.exp(-metres / reach)
