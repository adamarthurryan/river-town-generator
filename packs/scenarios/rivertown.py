"""The river town: people of north-west Europe at a ford in a green, wooded valley, from 1000 to 1750."""

from packs.contexts import medieval_europe
from packs.cultures import northwest_europe
from packs.sites import river
from townkit.author import MapSize, Scenario

scenario = Scenario(
    name="River town",
    site=river.green_valley(),
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_europe.context,
    peoples=(northwest_europe.culture,),
    first=1000,
    last=1750,
    turn=5,
)
