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
tell. If only the house falls, the plot is still theirs, and they want another house on it. A plot keeps the
years in which it stood empty and what is worked there, for the saved file and for the maps. Its house keeps
such years too. `move_in` and `leave` write them, and `homes_agree` is a check for a debug run that they do.
"""

import math
from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from townkit.kernel.ask import Ask
from townkit.kernel.change import Act, Transaction
from townkit.kernel.names import not_known
from townkit.kernel.params import Parameters, guess, param, spot_of
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.refusals import refuse
from townkit.kernel.store import stands_in
from townkit.kernel.views import view
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSort, Aim, members_of
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.fields import Emits, Emitted, Emitter
from townkit.model.projects import Project
from townkit.model.times import refuse_twice

from .kinds import Building, Compound, Plot, Vacancy

WORN_OUT = "wear"
"""The name of the process by which houses wear out. A house that ended by it, and by nothing else, is worn
out, and its plot may change hands (`change_hands.py`)."""

# ---- What a pack writes


class FindHome[Option](Project[Option]):
    """The base of projects by which a household comes by a plot and a house."""

    house: Project[Any]
    """How it builds. If the house falls and the plot is still theirs, they want another, by this alone."""


class Emission(Emits):
    """What a craft gives off where it works, such as stench: a field of this name for others to weigh. Each
    gives `strength` on the spot, a third of it `reach` metres off, and all add up."""

    name: str
    """As `needs` names it: `nuisance`."""
    measures: str
    """As a reader sees it: "Stench of work nearby"."""
    low: str = "Little"
    """The ends, in the key of a picture."""
    high: str = "Much"


class Craft(Parameters):
    """What some households do for a living, if it says where they must live. Newcomers take it up while
    fewer than `share` of all households have it."""

    name: str
    title: str
    """As a reader sees it: `Tanner`."""
    home: Project[Any]
    """How they come by a place to live and work: a `TakePlot`."""
    share: float = param(
        0.0, "share", "of all households, how many the town keeps in this work", least=0, most=1
    )
    emits: tuple[Emission, ...] = ()
    """What their work gives off."""
    patience: float = param(
        guess(0.5), "years", "how long such a household goes on without a place", least=0.01
    )
    way: Project[Any] | None = None
    """A lane of their own, `CutLane(weighs_as=home, ...)`, which they cut to ground that suits them if no
    free place does as well by `way_margin`. Without it they take what is free."""
    way_margin: float = param(guess(0.8), "points", "how much better ground behind must suit them")
    stays: float = param(
        guess(1.0), "points", "when its house is worn out, how much better a free place must suit it to move"
    )


class Households(ActorSort):
    """All the households of a people, as one actor. What else they want together goes in `aims`."""

    home: Project[Any]
    """How those without a craft come by a place to live: a `TakePlot`."""
    crafts: tuple[Craft, ...] = ()
    patience: float = param(guess(0.5), "years", "how long a household goes on without a home", least=0.01)
    way: Project[Any] | None = None
    """As for a craft: a lane that those without a craft cut for themselves. Most peoples have none, and
    leave lanes to a body that wants `frontage`."""
    way_margin: float = param(guess(0.8), "points", "how much better ground behind must suit them")
    few_rich: float = param(
        guess(2.2), "power", "how much rarer the rich are than the poor. At 1 all means are alike", least=0.1
    )
    bidders: int = param(
        0, "households", "newcomers who bid against the heirs for a plot whose house is worn out", least=0
    )
    bids: float = param(guess(0.5), "points", "how far a bid may differ from what the place is worth to one")
    rebuild: float = param(
        guess(11.6),
        "years",
        "how long a household whose house a blow brought down, as a fire, goes on before it builds again",
        least=0.01,
    )
    gone_for_good: tuple[float, float] = param(
        guess((0.3, 0.8)),
        "share",
        "of those whose plot the ground took, who leave for good: drawn for each loss (old `drown.leave`)",
        least=0,
        most=1,
    )

    def __post_init__(self) -> None:
        super().__post_init__()
        total = sum(craft.share for craft in self.crafts)
        if total > 1:
            text = f"{self}: the shares of its crafts add up to {total:g}, which is more than all households"
            refuse(ValueError(text), spot_of(self))

    def check_names(self) -> None:
        refuse_twice(f"crafts of {self}", self.crafts)
        # Two crafts of one name have two aims of one name as well, and that need not be said again.
        if len({craft.name for craft in self.crafts}) == len(self.crafts):
            super().check_names()

    def every_aim(self) -> tuple[Aim, ...]:
        """A home for those without a craft, one for each craft, a house for whoever has only the plot, a way
        out for whoever is cut off from the streets, a way to a yard or a hall that is cut off, and what is in
        `aims`."""
        found = homes_and_houses(self.home, None, self.patience, self.way, self.way_margin, self.rebuild)
        for craft in self.crafts:
            found += homes_and_houses(
                craft.home, craft, craft.patience, craft.way, craft.way_margin, self.rebuild
            )
        return (*found, way_out(), way_to_yard(), *self.aims)

    def find_craft(self, name: str) -> Craft:
        for craft in self.crafts:
            if craft.name == name:
                return craft
        raise LookupError(not_known(f"{self}: the craft", name, [craft.name for craft in self.crafts]))


def homes_and_houses(
    home: Project[Any],
    craft: Craft | None,
    patience: float,
    way: Project[Any] | None,
    margin: float,
    rebuild: float,
) -> list[Aim]:
    """What those of one craft want for themselves, or those without any: `home.tanner`, `house.tanner`,
    `rebuild.tanner` after a blow, `yard.tanner`, `span.tanner` and `next_door.tanner` if their house says so,
    and `way.tanner` for a lane of their own."""
    whose = f".{craft.name}" if craft else ""
    aims = [Aim(name=f"home{whose}", project=home, when=WithoutHome(craft=craft), patience=patience)]
    if isinstance(home, FindHome):
        # Here and not at the top, for a house knows households.
        from .build_house import BuildHouse
        from .outbuildings import NowAndThen

        house: Project[Any] = home.house
        aims.append(
            Aim(name=f"house{whose}", project=house, when=WithoutHouse(craft=craft), patience=patience)
        )
        # When they build again is drawn by the cause; once they do, they are as quick as for any house.
        when = AfterBlow(craft=craft, rebuild=rebuild)
        aims.append(Aim(name=f"rebuild{whose}", project=house, when=when, patience=patience))
        later = (house.fill_yard, house.span_lane) if isinstance(house, BuildHouse) else ()
        for name, project in zip(("yard", "span"), later, strict=True):
            if project is not None:
                when = NowAndThen(project=project, craft=craft)
                aims.append(Aim(name=f"{name}{whose}", project=project, when=when, patience=patience))
        if isinstance(house, BuildHouse) and house.join is not None and house.join.empty > 0:
            from .split_join import EmptyNextDoor

            when = EmptyNextDoor(join=house.join, craft=craft)
            aims.append(Aim(name=f"next_door{whose}", project=house.join, when=when, patience=patience))
    if way is not None:
        # Here and not at the top, for a lane knows households: who seeks a home, and where they live.
        from .cut_lane import CutLane, better_behind

        if not isinstance(way, CutLane):
            raise TypeError(f"the way of {craft.name if craft else 'households'} must be a `CutLane`")
        when = better_behind(home, way, craft, margin)
        aims.append(Aim(name=f"way{whose}", project=way, when=when, patience=patience))
    return aims


def way_out() -> Aim:
    """The want that the households of every people have, whatever their pack says: a way out of the town
    from a house that no street reaches. Its words and numbers are those of `way_out.WAY_OUT`."""
    # Here and not at the top, for a way out knows households.
    from .way_out import WAY_OUT

    return Aim(name="way_out", project=WAY_OUT, when=WAY_OUT.when, patience=WAY_OUT.patience)


def way_to_yard() -> Aim:
    """The want that households of every people have together: a way out of the town from a yard or a hall
    that no street reaches, as the old generator's "households together" laid. Its words and numbers are
    those of `way_out.WAY_TO_YARD`."""
    from .way_out import WAY_TO_YARD

    return Aim(name="way_to_yard", project=WAY_TO_YARD, when=WAY_TO_YARD.when, patience=WAY_TO_YARD.patience)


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


class WithoutHouse(Cause):
    """There are members with a plot and no house on it: it fell, and the plot is still theirs. Those whose
    house a blow brought down are left to `AfterBlow`."""

    craft: Craft | None = None

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        without = tuple(
            one
            for one in members_of(eyes.ask, actor, Household)
            if one.craft is self.craft
            and (plot := home_of(eyes.ask, one))
            and house_on(eyes.ask, plot) is None
            and not struck_down(eyes.ask, plot)
        )
        return Lack(1 if without else 0, without)

    def __str__(self) -> str:
        return f"a {self.craft.name if self.craft else 'household'} has a plot and no house"


class AfterBlow(Cause):
    """There are members whose house a blow brought down, such as a fire, and the plot is still theirs, and
    who get round to building again this year. Each in its own time, for the ground must be cleared and much
    else was lost with the house: a household does so in `rebuild` years on average, by a draw of its own
    plot and year, as the old owners rebuilt by a chance in each turn."""

    craft: Craft | None = None
    rebuild: float = param(
        guess(11.6), "years", "how long a household goes on before it builds again", least=0.01
    )

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        ask = eyes.ask
        chance = 1 - math.exp(-eyes.years / self.rebuild)
        ready = tuple(
            one
            for one in members_of(ask, actor, Household)
            if one.craft is self.craft
            and (plot := home_of(ask, one))
            and house_on(ask, plot) is None
            and struck_down(ask, plot)
            and ask.draws_of(plot, f"building again in {ask.year}").random() < chance
        )
        return Lack(1 if ready else 0, ready)

    def __str__(self) -> str:
        return f"a {self.craft.name if self.craft else 'household'} builds again after a blow"


def struck_down(ask: Ask, plot: Plot) -> bool:
    """Whether a blow, such as a fire, brought down the last house on the plot."""
    last = ask.view(last_houses).get(plot.id)
    return last is not None and ask.find(Building, last).gave_way is not None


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


@view(depends=(Building,))
def last_houses(ask: Ask) -> Mapping[int, int]:
    """The last house that was built on each plot, by the id of the plot. It may have fallen. What is built in
    its yard or over the lane is no house."""
    return MappingProxyType({house.plot: house.id for house in ask.ever(Building) if not house.outbuilding})


def house_on(ask: Ask, plot: Plot) -> Building | None:
    """The house that stands on a plot, if one does."""
    found = ask.view(last_houses).get(plot.id)
    house = None if found is None else ask.find(Building, found)
    return house if house and stands_in(house, ask.year) else None


@view(depends=(Building,))
def outbuildings(ask: Ask) -> Mapping[int, tuple[int, ...]]:
    """What stands on each plot beside its house, by the id of the plot: a workshop in the yard, a room over
    the lane. Each by its id."""
    found: dict[int, tuple[int, ...]] = {}
    for one in ask.standing(Building):
        if one.outbuilding:
            found[one.plot] = (*found.get(one.plot, ()), one.id)
    return MappingProxyType(found)


def outbuildings_on(ask: Ask, plot: Plot) -> list[Building]:
    return [ask.find(Building, one) for one in ask.view(outbuildings).get(plot.id, ())]


def fall_with_their_houses(tx: Transaction, why: Reason | None = None) -> None:
    """What is part of a house ends if its house has ended. Whoever ends houses calls this after."""
    ask = tx.ask
    houses = ask.view(last_houses)
    year = ask.year
    # All are looked at before any ends, for each end makes the houses be looked up anew.
    alone = [
        some
        for plot, some in ask.view(outbuildings).items()
        if plot not in houses or not stands_in(ask.find(Building, houses[plot]), year)
    ]
    for one in (number for some in alone for number in some):
        tx.end(ask.find(Building, one), why)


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


def come_to_work(world: World, tx: Transaction, cohort: Actor, count: int) -> list[Household]:
    """So many households come. Of them, as many take up each craft as the town is short of: its `share` of
    all households who will be here, less those who have it. The rest have no craft.

    This is the old generator's `short`. Who has a craft and finds no home yet still has it. A craft that has
    lost people is short again, so newcomers take it up. Those that are shortest choose first, then by name,
    so the order of the crafts in a pack does not count.
    """
    sort = cohort.sort
    if not isinstance(sort, Households):
        raise TypeError(f"{sort} has no households, so none can come to it")
    there = members_of(tx.ask, cohort, Household)
    working = Counter(one.craft.name for one in there if one.craft)
    short = {
        craft.name: round(craft.share * (len(there) + count)) - working[craft.name] for craft in sort.crafts
    }
    came: list[Household] = []
    left = count
    for name in sorted(short, key=lambda name: (-short[name], name)):
        taking = max(0, min(short[name], left))
        came += come(world, tx, cohort, taking, craft=name)
        left -= taking
    return [*came, *come(world, tx, cohort, left)]


def emitted_fields(sorts: Iterable[ActorSort], known: Collection[str]) -> list[Emitted]:
    """A field for each name that crafts or compounds give off: from plots that are lived on by one of the
    craft, and from compounds that their founders said give it off. A name that is `known` as another field is
    left out: `check` refuses it."""
    # Here and not at the top, for a compound knows households: who sells, and who wants a home again.
    from .found_compound import FoundCompound

    sorts = list(sorts)
    by_name: dict[str, list[tuple[str, Emission, Emitter[Any]]]] = {}
    crafts = [craft for sort in sorts if isinstance(sort, Households) for craft in sort.crafts]
    given = [
        (craft.name, one, Emitter(Plot, one, works_at(craft))) for craft in crafts for one in craft.emits
    ]
    founders = {
        id(stage): stage
        for sort in sorts
        for aim in sort.every_aim()
        for stage in aim.project.stages
        if isinstance(stage, FoundCompound)
    }
    emissions = {id(one): (founder.title, one) for founder in founders.values() for one in founder.emits}
    given += [(title, one, Emitter(Compound, one, gives_off(one))) for title, one in emissions.values()]
    for whose, emission, emitter in given:
        if emission.name not in known:
            by_name.setdefault(emission.name, []).append((whose, emission, emitter))
    return [
        Emitted(
            name=name,
            meaning=f"what is given off by {', '.join(dict.fromkeys(whose for whose, _, _ in found))}. Each "
            "gives its strength on the spot, fading with the distance, and all add up",
            low=found[0][1].low,
            high=found[0][1].high,
            measures=found[0][1].measures,
            emitters=tuple(emitter for _, _, emitter in found),
        )
        for name, found in by_name.items()
    ]


def gives_off(emission: Emission) -> Callable[[Compound], bool]:
    """Whether a compound gives this off: its founder said so."""
    return lambda compound: any(one is emission for one in compound.emits)


def works_at(craft: Craft) -> Callable[[Plot], bool]:
    """Whether one of the craft lives and works on a plot."""
    return lambda plot: plot.is_lived_on and plot.trade == craft.name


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
    tx.change(plot).trade = household.craft.name if household.craft else None
    for thing in (plot, house_on(tx.ask, plot)):
        if thing and thing.empty and thing.empty[-1].until is None:
            changed = tx.change(thing)
            since = changed.empty.pop().since
            # What was left this same year was never empty.
            if since < tx.ask.year:
                changed.empty.append(Vacancy(since, tx.ask.year))


def move_out(tx: Transaction, household: Household) -> None:
    """The household gives up its home, and wants another. Its plot and its house are empty from now on, if
    they stand."""
    plot = home_of(tx.ask, household)
    for thing in (plot, house_on(tx.ask, plot)) if plot else ():
        if thing:
            tx.change(thing).empty.append(Vacancy(tx.ask.year, None))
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
        house = house_on(ask, plot)
        if house and plot.is_lived_on != (not house.empty or house.empty[-1].until is not None):
            return f"{house!r} and {plot!r} do not agree on whether anybody lives there"
    return None
