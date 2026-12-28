"""Stand-ins: a project that does nothing, people who come, and a turn in which nobody waits."""

from collections.abc import Mapping
from typing import Any

from tests.model.small_world import act
from townkit.common.fields import fields_of_every_town
from townkit.common.households import Household, come
from townkit.kernel.change import Transaction
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSort, ActorSorts, bring_in
from townkit.model.causes import Eyes
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Options, Project
from townkit.model.pursue import pursue
from townkit.model.wants import gather


class StandIn(Project[None]):
    """A project that is only a name."""

    because: str = "It is planted"

    def options(self, case: Case) -> Options[None]:
        return Options([])

    def years(self, option: None) -> float:
        return 0

    def carry_out(self, tx: Transaction, chosen: Chosen[None]) -> None:
        raise AssertionError("there is no option to carry out")


def look(world: World, conditions: Mapping[str, float] | None = None) -> Eyes:
    """What people are handed this turn, with no fields to weigh."""
    world.set_conditions(conditions or {})
    return Eyes(world.ask, Outlook(world, Fields([])))


def founded(world: World, sort: ActorSort, name: str = "") -> Actor:
    with act(world) as tx:
        return bring_in(world, tx, sort, name=name)
    raise AssertionError("the act gave up")


def arrive(world: World, cohort: Actor, count: int, craft: str | None = None) -> list[Household]:
    with act(world) as tx:
        return come(world, tx, cohort, count, craft=craft)
    raise AssertionError("the act gave up")


def eyes_of(world: World, sorts: ActorSorts, conditions: Mapping[str, float] | None = None) -> Eyes:
    """What people are handed this turn, with all that their projects read."""
    world.set_conditions(conditions or {})
    fields = Fields(fields_of_every_town()).used_by(*sorts.weights())
    return Eyes(world.ask, Outlook(world, fields, also=sorts.reads()))


def respond(
    world: World, sorts: ActorSorts, conditions: Mapping[str, float] | None = None
) -> list[Chosen[Any]]:
    """People act, and nobody waits: each want is tried, the most pressing first. In a real turn each draws
    how long it takes (`townkit.model.turn`). This is for tests of what they do, and not of when."""
    eyes = eyes_of(world, sorts, conditions)
    done: list[Chosen[Any]] = []
    for want in gather(eyes):
        if now := want.as_it_is(eyes):
            done += pursue(world, eyes, now)
    return done
