"""A small town on the oasis, to see the site grow one (phase 5b). It is not the medina of 5b.5.

The Maghreb pack as it stands, with its context, for three centuries. One thing is changed, for without it no
town begins: caravans go by the water (`WearRoad.by_the_draw`). On a river the ford brings them by; on a
plain nothing does. What else the pack lacks here is for 5b.5 to find.

    python -m townkit try tests/packs/oasis_town.py --seeds 1-3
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
    name="Oasis town",
    site=oasis.oasis(),
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_maghreb.context,
    peoples=(culture,),
    first=800,
    last=1100,
    turn=5,
)
