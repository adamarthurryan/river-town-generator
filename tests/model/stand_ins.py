"""Stand-ins for what later tasks bring: a project (3.4), the times (3.5), and people who come (3.11)."""

from collections.abc import Mapping
from dataclasses import dataclass

from tests.model.small_world import act
from townkit.common.households import Household, come
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSort, bring_in
from townkit.model.causes import Eyes
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook


@dataclass(frozen=True)
class StandIn:
    """A project that is only a name."""

    name: str


def look(world: World, conditions: Mapping[str, float] | None = None) -> Eyes:
    """What people are handed this turn, with no fields to weigh."""
    return Eyes(world.ask, Outlook(world, Fields([])), conditions or {})


def founded(world: World, sort: ActorSort, name: str = "") -> Actor:
    with act(world) as tx:
        return bring_in(world, tx, sort, name=name)
    raise AssertionError("the act gave up")


def arrive(world: World, cohort: Actor, count: int, craft: str | None = None) -> list[Household]:
    with act(world) as tx:
        return come(world, tx, cohort, count, craft=craft)
    raise AssertionError("the act gave up")
