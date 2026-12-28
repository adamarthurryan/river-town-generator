"""Households: who lives in the town, what each can pay, what it does for a living, and where it lives.

    people = Households(
        name="household",
        title="household",
        home=TakePlot(needs=...),
        crafts=(Craft(name="tanner", title="Tanner", home=TakePlot(needs=...)),),
    )
    with world.act(by=..., why=...) as tx:
        cohort = bring_in(world, tx, people)
        come(world, tx, cohort, 12)
        come(world, tx, cohort, 1, craft="tanner")

One actor, the cohort, wants homes for all of them: one want for those without a craft, and one for each
craft. So places are scored once for many. But each household is somebody of its own, with a history: when it
came, where it moved, and why it left.

**Where somebody lives is written on the household, and nowhere else.** A household has a home as long as the
plot it names stands. So whatever ends a plot, be it the sea, leaves people who want a home, and has nobody to
tell. If only the house falls, the plot is still theirs. A plot keeps the years in which it stood empty and
what is worked there, for the saved file and for the maps. `move_in` and `leave` write both, and
`homes_agree` is a check for a debug run that they do.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from townkit.kernel.ask import Ask
from townkit.kernel.change import Act, Transaction
from townkit.kernel.names import not_known
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.store import stands_in
from townkit.kernel.views import view
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSort, Aim, members_of
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.projects import Project

from .kinds import Plot, Vacancy

# ---- What a pack writes


class Craft(Parameters):
    """What some households do for a living, if it says where they must live."""

    name: str
    title: str
    """As a reader sees it: `Tanner`."""
    home: Project[Any]
    """How they come by a place to live and work."""
    patience: float = param(
        guess(0.5), "years", "how long such a household goes on without a place", least=0.01
    )


class Households(ActorSort):
    """All the households of a people, as one actor. What else they want together goes in `aims`."""

    home: Project[Any]
    """How those without a craft come by a place to live."""
    crafts: tuple[Craft, ...] = ()
    patience: float = param(guess(0.5), "years", "how long a household goes on without a home", least=0.01)
    few_rich: float = param(
        guess(2.2), "power", "how much rarer the rich are than the poor. At 1 all means are alike", least=0.1
    )

    def every_aim(self) -> tuple[Aim, ...]:
        """A home for those without a craft, one for each craft, and what is in `aims`."""
        home = Aim(name="home", project=self.home, when=WithoutHome(), patience=self.patience)
        of_crafts = [
            Aim(
                name=f"home.{craft.name}",
                project=craft.home,
                when=WithoutHome(craft=craft),
                patience=craft.patience,
            )
            for craft in self.crafts
        ]
        return (home, *of_crafts, *self.aims)

    def find_craft(self, name: str) -> Craft:
        for craft in self.crafts:
            if craft.name == name:
                return craft
        raise LookupError(not_known(f"{self}: the craft", name, [craft.name for craft in self.crafts]))


class WithoutHome(Cause):
    """There are members without a home: those of one craft, or those without any."""

    craft: Craft | None = None

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        """1 if it is anybody. Each of them lacks all of it, so more of them do not make it more pressing."""
        without = tuple(
            one
            for one in members_of(eyes.ask, actor, Household)
            if one.craft is self.craft and home_of(eyes.ask, one) is None
        )
        return Lack(1 if without else 0, without)

    def __str__(self) -> str:
        return f"a {self.craft.name if self.craft else 'household'} has no home"


# ---- Who is in the town


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Household(Group):
    """One household. It belongs to its cohort, and to any body it has joined."""

    means: float
    """What it can pay beside others: 0 is the poorest there is, 1 the richest."""
    craft: Craft | None = None
    home: int | None = None
    """The id of the plot it lives on. That may be gone: ask `home_of`."""


def home_of(ask: Ask, household: Household) -> Plot | None:
    """The plot it lives on, or None if it has none, or if that plot is gone."""
    if household.home is None:
        return None
    plot = ask.find(Plot, household.home)
    return plot if stands_in(plot, ask.year) else None


@view(depends=(Household,))
def households(ask: Ask) -> int:
    """How many there are, with a home or without."""
    return len(ask.standing(Household))


@view(depends=(Household,))
def dwellers(ask: Ask) -> Mapping[int, int]:
    """Who lives where: the id of the household for that of its plot. The plot may be gone."""
    return MappingProxyType({one.home: one.id for one in ask.standing(Household) if one.home is not None})


def dweller_of(ask: Ask, plot: Plot) -> Household | None:
    """The household that lives on a plot, if any does."""
    found = ask.view(dwellers).get(plot.id)
    return None if found is None else ask.find(Household, found)


# ---- How they come, move and go


def come(
    world: World, tx: Transaction, cohort: Actor, count: int, *, craft: str | None = None
) -> list[Household]:
    """So many households come, without a home yet. What each can pay is drawn for it.

    Each is named by its craft, its year and a number. So one more tanner changes nothing for those who were
    there, for the other tanners of the year, or for those without a craft.
    """
    sort = cohort.sort
    if not isinstance(sort, Households):
        raise TypeError(f"{sort} has no households, so none can come to it")
    its_craft = sort.find_craft(craft) if craft else None
    year = tx.ask.year
    alike = [
        one for one in members_of(tx.ask, cohort, Household) if one.start == year and one.craft is its_craft
    ]
    called = " ".join([cohort.name, *([craft] if craft else []), str(year)])
    came: list[Household] = []
    for number in range(len(alike) + 1, len(alike) + count + 1):
        name = f"{called}.{number}"
        means = float(world.rng(name, "means").random() ** sort.few_rich)
        came.append(tx.add(Household, name=name, belongs_to=[cohort.id], means=means, craft=its_craft))
    return came


def move_in(tx: Transaction, household: Household, plot: Plot) -> None:
    """The household lives on this plot from now on, and no longer where it lived before."""
    if not stands_in(plot, tx.ask.year):
        raise ValueError(f"{household!r} cannot live on {plot!r}, which ended in {plot.end}")
    there = dweller_of(tx.ask, plot)
    if there is household:
        return
    if there:
        raise ValueError(f"{household!r} cannot live on {plot!r}: {there!r} does")
    move_out(tx, household)
    tx.change(household).home = plot.id
    changed = tx.change(plot)
    changed.trade = household.craft.name if household.craft else None
    if not plot.is_lived_on:
        since = changed.empty.pop().since
        # A plot that was left this same year was never empty.
        if since < tx.ask.year:
            changed.empty.append(Vacancy(since, tx.ask.year))


def move_out(tx: Transaction, household: Household) -> None:
    """The household gives up its home, and wants another. If its plot stands, it is empty from now on."""
    plot = home_of(tx.ask, household)
    if plot:
        tx.change(plot).empty.append(Vacancy(tx.ask.year, None))
    if household.home is not None:
        tx.change(household).home = None


def leave(tx: Transaction, household: Household, why: Reason | None = None) -> None:
    """The household is no more here: it went away, or died out."""
    move_out(tx, household)
    tx.end(household, why)


def homes_agree(ask: Ask, act: Act) -> str | None:
    """A check for a debug run of a town whose plots all come by `move_in`: do plots and households agree?"""
    lived_on = Counter(one.home for one in ask.standing(Household))
    for plot in ask.standing(Plot):
        if lived_on[plot.id] != int(plot.is_lived_on):
            says = "is lived on" if plot.is_lived_on else "is empty"
            return f"{plot!r} says that it {says}, and {lived_on[plot.id]} households live there"
    return None
