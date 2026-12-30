"""How a town begins: with a road that others made, and a place on it where they stop.

    run = Run(world, context=context, sorts=sorts, ...)
    begin(run, land)
    bring_people(run)
    run.to_the_end()

Travellers were here before the town. What they did took centuries, and is no part of the first turn, in which
each want draws how long it waits. If it were, some households would come before the road. And whoever chooses
in a turn sees the town as it was when all looked round. So who settles in the same turn in which the heart is
found would not know where it is.

So all this is done before the first turn, and it is all that is done before it. Its records have the first
year. The sea, if there is one, is recorded as they found it. Travellers go on wanting ways as the town
grows, and then they wait like all others.
"""

from townkit.ground.site import Land
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.model.actors import Actor, bring_in
from townkit.model.turn import Run

from .comers import bring_comers, who_comes
from .consequences import the_sea_as_found
from .kinds import Heart
from .wear import Wear
from .wear_road import Wayfarers

SENTENCES = {
    "comers.came": "They came by here before there was a town",
    "people.came": "They were here when the town began",
    "sea.found": "As the first people here found it",
    "begin.title": "Travellers stop here",
    "begin.note": "Their roads were here before the town.",
    "traffic.counted": "So many go by here",
    "plot.sold": "The heirs were outbid for the plot when the house was worn out",
    "plot.bought": "Built again by who outbid the heirs for the plot",
    "scar.healed": "Built over again, or grown over",
    "home.lost.left": "Their plot was lost, and they left the town for good",
}
"""Why those are there who came before the first turn, and the sea (`consequences.the_sea_as_found`), what
a reader is told of the first year, why a street has a number (`walking.count_traffic`), and why a plot
changed hands (`change_hands.py`), why the scar of a blow is gone (`consequences.InATown.scar`), and why a
household left for good after its plot was lost (`consequences.GONE_FOR_GOOD`). A pack may give other
words."""


class NoTownError(Exception):
    """No town can begin on this land: travellers find no place where they could stop."""


def begin(run: Run, land: Land) -> None:
    """Travellers come, wear their tracks, and stop somewhere. Refuses, before anything is made, a route that
    no way in can take, and a house of a material that wear does not know. `land` is what the site made, and
    its ground is that of the world."""
    world = run.world
    sorts = [sort for sort in run.sorts if isinstance(sort, Wayfarers)]
    if len(sorts) != 1:
        raise ValueError(f"{run.sorts.whose}: a town begins with one sort of wayfarers, not {len(sorts)}")
    [sort] = sorts
    if land.ground is not world.ground or world.clock.turns:
        raise ValueError("a town begins in the first year, on the land that its world was made with")
    for process in run.on_fabric:
        if isinstance(process, Wear):
            process.check_materials(run.sorts)
    arrivals = who_comes(world, land, run.context, sort.nearby, sort.overseas)
    the_sea_as_found(world, land)
    with world.act(by=Source(Mover.TIMES, run.context.name), why=Reason("comers.came")) as tx:
        bring_comers(tx, bring_in(world, tx, sort), land, arrivals)
    [travellers] = [actor for actor in world.ask.standing(Actor) if actor.sort is sort]
    run.before_the_town(travellers)
    if not world.ask.standing(Heart):
        raise NoTownError(
            f"seed {world.seed}: no road passes a dry place near {land.start}, where people would stop"
        )


def bring_people(run: Run) -> None:
    """All other actors of the culture are there from the first year. Of households it is only the cohort, to
    which they come later."""
    world = run.world
    with world.act(by=Source(Mover.TIMES, run.context.name), why=Reason("people.came")) as tx:
        for sort in run.sorts:
            if not isinstance(sort, Wayfarers):
                bring_in(world, tx, sort)
        # The viewers fail if nothing is told in the first year.
        tx.tell(Reason("begin.title"), Reason("begin.note"))
