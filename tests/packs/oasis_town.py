"""A medina on the oasis (task 5b.5): the Maghreb pack, written for a river, on a land it has never seen.

The pack and its context as they stand, for the years of the medina (`packs/scenarios/medina.py`). One thing
is changed, for without it no town begins: caravans go by the water (`WearRoad.by_the_draw`). On a river the
ford brings them by; on a plain nothing does. Tanners and dyers find the channels by the field `water`, which
reads every flow, and go to their tails by `flow.below`, as below a town on a river. The water may weaken, and
sand comes (`packs/sites/oasis.py`).

    python -m townkit try tests/packs/oasis_town.py --seeds 1-8
"""

from packs.contexts import medieval_maghreb
from packs.cultures import maghreb
from packs.lands import CHANNEL
from packs.sites import oasis
from townkit.author import Culture, MapSize, Scenario, Site, WearRoad


def culture(site: Site) -> Culture:
    c = maghreb.culture(site)
    if site.has(CHANNEL):
        c.change(c.find(WearRoad, "wear_road"), by_the_draw=True)
    return c


scenario = Scenario(
    name="Oasis medina",
    site=oasis.oasis(),
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_maghreb.context,
    peoples=(culture,),
    first=800,
    last=1900,
    turn=5,
)
