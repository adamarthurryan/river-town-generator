"""Whether the parts of a scenario fit together: the third part of `check`. Each fault is refused with the
line of the pack where the thing was made, and the next is looked for. What is no fault, and yet good to
know, is a note."""

from collections.abc import Iterable
from dataclasses import dataclass, fields

from townkit import author
from townkit.common.centres import CentreKind
from townkit.common.comers import ways_of_routes
from townkit.common.found_compound import FoundCompound
from townkit.common.households import Craft, Emission, Households
from townkit.common.land_value import NAME as LAND_VALUE
from townkit.common.plot_form import PlotForm
from townkit.common.take_plot import TakePlot
from townkit.common.walking import Walking
from townkit.common.wear_road import Wayfarers
from townkit.ground.field import Field
from townkit.ground.site import Land, MapSize
from townkit.kernel.capabilities import Capability
from townkit.kernel.names import nearest
from townkit.kernel.params import spot_of
from townkit.kernel.refusals import Spot, refuse
from townkit.kernel.world import World
from townkit.model.fields import Emitted, Weights
from townkit.model.times import Course

from .culture import parts_of
from .scenario import Parts, Scenario

SEEDS = (1, 2, 3)
"""The lands on which the routes are tried. Ways in differ from seed to seed."""
COARSER = (4, 2, 1)
"""How much larger the cells of these lands may be: the first that will do. Only the ways in are looked at."""


def check_fit(parts: Parts) -> list[Land]:
    """Gives back the lands on which it was tried."""
    parts.sorts.check_conditions([course.name for course in parts.context.conditions])
    parts.wear.check_materials(parts.sorts)
    check_who_is_there(parts)
    check_plot_forms(parts)
    check_walking(parts)
    check_crafts(parts)
    check_needs(parts)
    lands = [coarse_land(parts.scenario, seed) for seed in SEEDS]
    check_names_nearby(parts, lands)
    check_routes(parts, lands)
    return lands


def check_who_is_there(parts: Parts) -> None:
    for kind, what_for in ((Wayfarers, "who wear the first roads"), (Households, "who live in the town")):
        count = sum(isinstance(sort, kind) for sort in parts.sorts)
        if count != 1:
            text = f"{parts.culture} has {count} `{kind.__name__}`, {what_for}, and needs one: `c.add(...)`"
            refuse(ValueError(text), spot_of(parts.culture))


def check_plot_forms(parts: Parts) -> None:
    """Two forms would divide the same streets in two ways."""
    forms: list[PlotForm] = []
    for _, _, stage in parts.sorts.stages():
        if isinstance(stage, TakePlot | FoundCompound) and stage.form not in forms:
            forms.append(stage.form)
    for other in forms[1:]:
        text = (
            f"{parts.culture} has a second plot form, beside that at {spot_of(forms[0])}. All of a people "
            "share one. Make it once, as in `STRIPS = Strips(...)`, and give that to each `form`"
        )
        refuse(ValueError(text), spot_of(other))


def check_walking(parts: Parts) -> None:
    """Fields and projects that read the traffic or the walks must see the same, or paving would follow
    other walks than those that people weigh."""
    for one in parts_of(tuple(parts.sorts)):
        for name, given in ((part.name, getattr(one, part.name)) for part in fields(one)):
            if isinstance(given, Walking) and given is not parts.culture.walking:
                text = (
                    f"{one}: its `{name}` is another `Walking` than that of {parts.culture}. All of a people "
                    "walk alike: make it once, as in `WALKING = Walking(...)`, and give that to the culture "
                    "and to each `walking`"
                )
                refuse(ValueError(text), spot_of(one))


def crafts_of(parts: Parts) -> list[Craft]:
    return [craft for sort in parts.sorts if isinstance(sort, Households) for craft in sort.crafts]


def check_crafts(parts: Parts) -> None:
    """What a craft or a compound gives off is a field of its own name, and one field for all that give off
    that name."""
    made_by_them = {field.name for field in parts.fields if isinstance(field, Emitted)}
    given = [(f"the craft '{craft.name}'", one) for craft in crafts_of(parts) for one in craft.emits]
    founders = {id(stage): stage for _, _, stage in parts.sorts.stages() if isinstance(stage, FoundCompound)}
    given += [(str(founder), one) for founder in founders.values() for one in founder.emits]
    first: dict[str, Emission] = {}
    for whose, emission in given:
        if emission.name not in made_by_them:
            text = (
                f"{whose} gives off '{emission.name}', and that is the name of a field there is already. "
                "Give what it gives off a name of its own"
            )
            refuse(ValueError(text), spot_of(emission))
            continue
        before = first.setdefault(emission.name, emission)
        if (before.measures, before.low, before.high) != (emission.measures, emission.low, emission.high):
            text = (
                f"{whose} gives off '{emission.name}' with other words than the one at {spot_of(before)}. "
                "Give one field the same `measures`, `low` and `high`"
            )
            refuse(ValueError(text), spot_of(emission))


# ---- What people weigh


@dataclass(frozen=True)
class Offer:
    """What can be weighed in a town of this scenario."""

    site: str
    fields: dict[str, Field]
    provided: frozenset[Capability]
    """By the land, or by what somebody here can make."""

    def missing_for(self, needed: Iterable[Capability]) -> Capability | None:
        return next((one for one in needed if one not in self.provided), None)

    def refuse_wrong(self, weights: Weights, spot: Spot | None, columns: Iterable[str] = ()) -> None:
        """Refuses each field that is not known, or that nobody can answer here. `columns` are the numbers
        that a project weighs beside the fields."""
        there = [name for name, field in self.fields.items() if self.missing_for(field.requires) is None]
        there += columns
        for name in weights.numbers:
            if name not in there:
                what = f"{weights.whose}: the field '{name}'"
                text = self.why_not(name, there)
                refuse(LookupError(f"{what} {text} Fields here: {', '.join(sorted(there))}"), spot)

    def why_not(self, name: str, there: list[str]) -> str:
        field = self.fields.get(name)
        if field is None:
            near = nearest(name, {*self.fields, *there})
            if near is None:
                return "is not known."
            of_near = f" But that {self.why_not(near, there)}" if near not in there else ""
            return f"is not known. Did you mean '{near}'?{of_near}"
        missing = self.missing_for(field.requires)
        if isinstance(missing, CentreKind):
            return f"needs {missing}, and nobody here makes one. Leave it out."
        # What a pack imports for it, such as `FLOW`.
        constant = next((word for word in author.__all__ if getattr(author, word) == missing), missing)
        return (
            f"needs {missing}, which {self.site} does not have. Leave it out, or weigh it only "
            f"`if site.has({constant}):`."
        )


def check_needs(parts: Parts) -> None:
    stages = list(parts.sorts.stages())
    provided = {*parts.site.provides, *(one for _, _, stage in stages for one in stage.provides)}
    offer = Offer(
        str(parts.scenario.site), {field.name: field for field in parts.fields}, frozenset(provided)
    )
    seen: list[object] = []
    for sort, aim, stage in stages:
        # A household and a craft may share a house. What is wrong with it is said once.
        if stage in seen:
            continue
        seen.append(stage)
        whose = f"{sort}, the aim '{aim.name}'"
        offer.refuse_wrong(stage.field_weights(whose), spot_of(stage), [column.name for column in stage.own])
        if missing := offer.missing_for(stage.requires):
            text = f"{whose}: {stage} needs {missing}, which nothing here provides. Leave it out"
            refuse(LookupError(text), spot_of(stage))
    for shock in parts.context.shocks:
        offer.refuse_wrong(shock.weights, spot_of(shock))
    for harm in parts.harms:
        offer.refuse_wrong(harm.weights, spot_of(harm))
    culture = parts.culture
    if culture.land_value:
        # Land value cannot weigh itself, and it is not there yet when its own fields are looked for.
        value = Offer(offer.site, {**offer.fields}, offer.provided)
        value.fields.pop(LAND_VALUE, None)
        weights = Weights(f"{culture}, its `land_value`", culture.land_value.needs)
        value.refuse_wrong(weights, spot_of(culture.land_value))
    offer.refuse_wrong(Weights(f"{culture}, its `maps`", dict.fromkeys(culture.maps, 1.0)), spot_of(culture))


# ---- What is there for nothing


def notes_on(parts: Parts) -> list[str]:
    """What is no mistake, for a pack may be ahead of what can read it. Each has its line."""
    unread = [
        f"{spot_of(course)}: nobody reads the condition '{course.name}': no route, shock, aim, project or "
        "field, nor the context's `trade`. So it does nothing. Leave it if something will read it later. If "
        f'not, name it where it should count, such as `Route(..., condition="{course.name}")`, or take it out'
        for course in conditions_nobody_reads(parts)
    ]
    nobody_comes = [
        f"{spot_of(craft)}: the craft '{craft.name}' has a `share` of 0, so nobody who comes takes it up. "
        "Give the share of all households that live by it"
        for craft in crafts_of(parts)
        if craft.share == 0
    ]
    return unread + nobody_comes


def conditions_nobody_reads(parts: Parts) -> list[Course]:
    context = parts.context
    read = {route.condition for route in context.routes} | {context.trade}
    read.update(name for shock in context.shocks for name in shock.conditions)
    read.update(name for sort in parts.sorts for aim in sort.every_aim() for name in aim.when.conditions)
    weights = [
        *parts.sorts.weights(),
        *(shock.weights for shock in context.shocks),
        *(harm.weights for harm in parts.harms),
    ]
    views = [view for field in parts.fields.used_by(*weights) for view in field.reads]
    read.update(name for view in [*views, *parts.sorts.reads()] for name in view.all_conditions)
    return [course for course in context.conditions if course.name not in read]


# ---- Who comes from where


def check_names_nearby(parts: Parts, lands: list[Land]) -> None:
    most = max(parts.site.by_land.count, *(len(land.ways_in) for land in lands))
    for sort in parts.sorts:
        if isinstance(sort, Wayfarers) and (names := len(set(sort.nearby))) < most:
            text = (
                f"{sort}: `nearby` has {names} different names, and {parts.scenario.site} can have {most} "
                f"ways in. Give {most} names of places or more"
            )
            refuse(ValueError(text), spot_of(sort))


def check_routes(parts: Parts, lands: list[Land]) -> None:
    routes = parts.context.routes
    for land, seed in zip(lands, SEEDS, strict=True):
        world = World(land.ground, parts.scenario.clock, seed)
        if len(ways_of_routes(world, land, parts.context)) < len(routes):
            return  # Another land would say the same with other places.


def coarse_land(scenario: Scenario, seed: int) -> Land:
    """The land of a seed, less finely looked at than in a town, which takes a tenth of the time."""
    size = scenario.size
    for coarser in COARSER[:-1]:
        cell = size.cell * coarser
        if size.width % cell or size.height % cell:
            continue
        try:
            return scenario.site.make(seed, MapSize(width=size.width, height=size.height, cell=cell))
        except ValueError:
            continue
    return scenario.site.make(seed, size)
