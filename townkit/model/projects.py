"""Projects: how people go about what they want. A pack writes one as "who, among which options, and how".

    class TakePlace(Project[Place]):
        name: str = "take_place"
        because: str = "A place to live"

        def options(self, case: Case) -> Options[Place]: ...            # what could be done: a table
        def years(self, option: Place) -> float: ...                    # how long it takes
        def carry_out(self, tx: Transaction, chosen: Chosen[Place]) -> None: ...

    TakePlace(needs={"near.heart": 4.0, "steepness": -9.0}, because_of={"near.heart": "..."})

**What a project does not do** is weigh, choose, open the act, or say why. That is alike for all, and is in
`pursue.py`. A project that may take longer than a turn builds on `LongProject`, in `works.py`.

**A score has two sorts of part**, and both reach the reason in the same way. A field gives a number for a
place, such as how near the heart is. A column is a number that only this project knows, such as a price. The
project declares it in `own`, with the weight it has if a pack does not name it, and gives the numbers with
the options. Chance in a choice is a column too, such as a taste that is drawn for each place.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import cached_property
from typing import TYPE_CHECKING, Any, ClassVar

import numpy as np
from numpy.typing import ArrayLike

from townkit.ground.field import Places, Unit
from townkit.ground.maps import Marks, Numbers
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.names import not_known
from townkit.kernel.params import Parameters, param, spot_of
from townkit.kernel.people import Group
from townkit.kernel.reasons import Fact, Reason, check_facts
from townkit.kernel.refusals import refuse
from townkit.kernel.views import View

from .fields import Weights

if TYPE_CHECKING:
    from .causes import Eyes
    from .outlook import Outlook
    from .wants import Want
    from .works import Works


@dataclass(frozen=True)
class Column:
    """A number that a project gives each of its options, beside the fields."""

    name: str
    """What `needs` and `because_of` call it."""
    weight: float
    """How much it counts if a pack does not say. It may be a guess."""
    meaning: str
    """What it is, with its unit: "homes that must be bought"."""
    measures: str
    """What a reader sees it as, which claims nothing, as for a field: "Homes that must be bought"."""
    unit: Unit = Unit()


MEASURED = "{measure}: {here}, average {average}"
"""The sentence for whatever decided, if a pack has none of its own."""
MEASURED_FACTS = ("measure", "here", "average")


class Options[Option]:
    """What could be done, as a table: a line for each option. No options is a fine answer."""

    def __init__(
        self,
        what: Iterable[Option],
        places: Places | None = None,
        own: Mapping[str, ArrayLike] | None = None,
        only_for: Sequence[Group] | None = None,
        open_to: Callable[[Group], Marks] | None = None,
    ) -> None:
        """`places` says where each one is, for the fields. Without it this is no choice between places, such
        as which part of a works is next, and the reason is `because`, whatever was weighed.

        `own` has a number for each option, for each column.

        `only_for` is for what a member of a cohort can do with what is its own, such as its plot: it says who
        may choose each one. Without it, all may choose any.

        `open_to` says which a member may choose, if that depends on who he is, such as a plot that only a
        richer household can buy: a mark for each option.
        """
        self.what: Sequence[Option] = tuple(what)
        self.places = places
        self.own: dict[str, Numbers] = {name: np.array(one, float) for name, one in (own or {}).items()}
        self.only_for = None if only_for is None else np.array([one.id for one in only_for], int)
        self.open_to = open_to
        if self.only_for is not None and len(self.only_for) != len(self.what):
            raise ValueError(f"{len(self.what)} options cannot be for {len(self.only_for)} members")
        if places is not None and len(places) != len(self.what):
            raise ValueError(f"{len(self.what)} options cannot have {len(places)} places")
        for name, numbers in self.own.items():
            if numbers.shape != (len(self.what),) or not np.isfinite(numbers).all():
                raise ValueError(f"the column '{name}' needs a finite number for each of the options")

    def __len__(self) -> int:
        return len(self.what)


@dataclass(frozen=True, eq=False)
class Case:
    """All that a project is handed when it is asked for its options."""

    eyes: "Eyes"
    want: "Want"
    rng: np.random.Generator
    """For what has to be drawn before there is a choice, such as the size of a yard."""
    works: "Works | None" = None
    """The works that is gone on with, if this is about a step of one."""

    @property
    def ask(self) -> Ask:
        """What stands, as it is now."""
        return self.eyes.ask

    @property
    def outlook(self) -> "Outlook":
        """The maps over the town, as they were when people looked round."""
        return self.eyes.outlook


@dataclass(frozen=True, eq=False)
class Chosen[Option]:
    """What was chosen, by whom, and why. A project is handed it to carry it out."""

    case: Case
    option: Option
    who: Group
    """For whom it is: one member of a cohort, or else the actor."""
    score: float
    reason: Reason
    rng: np.random.Generator
    """For what is drawn as it is carried out. It is that of `who`."""


class Project[Option](Parameters, ABC):
    """What all projects have: how somebody goes about what they want. They weigh each thing that could be
    done, and do the best.

    An `Option` is whatever the project needs to know to carry one out."""

    name: str
    because: str
    """The sentence for why it was done, where nothing set the place apart, or where none was chosen."""
    needs: Mapping[str, float] = field(default_factory=dict[str, float])
    """The weight of each field, and of any number of its own that should count otherwise than it does."""
    because_of: Mapping[str, str] = field(default_factory=dict[str, str])
    """Most packs leave it out: what decided is given as "Length of walk to the middle of the town: 10 min,
    average 13". A sentence here stands in place of that, for a name in `needs`. It is given whether the
    place is good or only better than others. So word it as a measure or a comparison, such as "{here} on foot
    to the market, {average} from elsewhere", and not as a claim, such as "Close to the market". It may name
    {measure}, {here} and {average}."""

    only_where: Mapping[str, float] = field(default_factory=dict[str, float])
    """The least value of a field in `needs`, for what cannot be done without it: a place with less is no
    option. If none is left, nothing is done this turn. It is not a way to steer."""
    least: float | None = param(
        None, "points", "what scores less is not worth it. If it is left open, any will do"
    )

    own: ClassVar[tuple[Column, ...]] = ()
    by_default: ClassVar[Mapping[str, float]] = {}
    """Fields it weighs if `needs` does not say, with their weights. It may be a guess."""
    quotes: ClassVar[Mapping[str, str]] = {}
    """What its sentences may name in braces, such as `{one}`, each with what it is. `facts` gives these."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.name.strip() or not self.because.strip():
            raise ValueError(f"{type(self).__name__}: a project needs a name and a sentence in `because`")
        for name in self.because_of:
            if name not in self.weights.numbers:
                text = not_known(f"{self}: the reason", name, self.weights.numbers)
                advice = (
                    " A sentence in `because_of` stands under a name that `needs` weighs. If the name is "
                    "misspelt in `needs`, mend it there"
                )
                refuse(LookupError(text + advice), spot_of(self))
        columns = [one.name for one in self.own]
        for name in self.only_where:
            if name not in self.weights.numbers or name in columns:
                text = not_known(
                    f"{self}: `only_where`, the field", name, self.field_weights(str(self)).numbers
                )
                advice = " It names a field that `needs` weighs, for what cannot be done without it"
                refuse(LookupError(text + advice), spot_of(self))
        check_facts("because", self.because, self.quotes)
        for name, sentence in self.because_of.items():
            check_facts(name, sentence, (*self.quotes, *MEASURED_FACTS))

    def __str__(self) -> str:
        return f"the project '{self.name}'"

    # ---- What each project writes

    @abstractmethod
    def options(self, case: Case) -> Options[Option]:
        """What could be done now. Of two that score alike, the first is taken."""

    @abstractmethod
    def years(self, option: Option) -> float:
        """How long it takes to carry this one out."""

    @abstractmethod
    def carry_out(self, tx: Transaction, chosen: Chosen[Option]) -> None:
        """Do it. Whether the ground is still free is asked here. If not, `tx.give_up`: the next is tried."""

    # ---- What a project writes if it needs to

    @property
    def provides(self) -> tuple[Capability, ...]:
        """What it can make, such as a place to trade."""
        return ()

    @property
    def requires(self) -> tuple[Capability, ...]:
        """What some part must provide, or this cannot be done at all. Fields say so for themselves."""
        return ()

    @property
    def reads(self) -> tuple[View[Any], ...]:
        """The maps it asks the outlook for itself, with `case.outlook.view`."""
        return ()

    def in_order(self, members: Sequence[Group]) -> Sequence[Group]:
        """Who of a cohort chooses first. As they came, if a project does not say."""
        return members

    def weights_for(self, who: Group) -> Weights:
        """What one of them cares for, if they differ. It must name the same as `weights` does."""
        return self.weights

    def facts(self, option: Option) -> Mapping[str, Fact]:
        """What the sentences may quote, such as the name of a part: a value for each of `quotes`."""
        return {}

    # ---- What follows from that

    @cached_property
    def weights(self) -> Weights:
        """Of the columns and the fields together."""
        columns = {one.name: one.weight for one in self.own}
        return Weights(str(self), columns | dict(self.by_default) | dict(self.needs))

    @property
    def stages(self) -> tuple["Project[Any]", ...]:
        """The project, and the one for its steps if it has any."""
        return (self,)

    @cached_property
    def least_values(self) -> Weights:
        """Of `only_where`, the numbers without their marks."""
        return Weights(f"{self}, `only_where`", self.only_where)

    def would_do(self, outlook: "Outlook", places: Places) -> Marks:
        """Which places have at least what `only_where` asks, by the fields as the outlook has them."""
        found = np.ones(len(places), bool)
        for name, least in self.least_values.numbers.items():
            found &= outlook.read(name, places, whose=str(self)) >= least
        return found

    def field_weights(self, whose: str) -> Weights:
        """Only those of fields, for whoever checks them or takes the outlook. `whose` is for a refusal."""
        columns = [one.name for one in self.own]
        marks: Any = self.weights.marks
        return Weights(whose, {name: mark for name, mark in marks.items() if name not in columns})

    def sentences(self, key: str) -> dict[str, str]:
        """Every sentence it may give as a reason, by its key."""
        return {key: self.because} | {
            f"{key}.{name}": self.because_of.get(name, MEASURED) for name in self.weights.numbers
        }
