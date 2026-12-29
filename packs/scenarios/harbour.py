"""The harbour town: people of north-west Europe on a green coast, from 1000 to 1750.

The map, the years and the closing question are those of `scenarios/harbour.toml`. What these people do on
any coast (the merchants, fishers and shipwrights, the quay) is in the culture; what the sea does is the
site's, with the years of the old scenario."""

from packs.contexts import medieval_europe
from packs.cultures import northwest_europe
from packs.sites import harbour
from townkit.author import MapSize, Scenario

# When the sea may do each thing is the scenario's to say: the old scenario's years.
coast = harbour.Coast(
    name="green coast",
    climate="green",
    water_name="the sea",
    processes=(
        harbour.Storm(earliest=1180, latest=1700),
        harbour.Silting(earliest=1240, latest=1560),
        harbour.SeaTakesLand(earliest=1230, latest=1680),
    ),
)

scenario = Scenario(
    name="Harbour town",
    site=coast,
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_europe.context,
    peoples=(northwest_europe.culture,),
    closing="Why does the town stand here and not further along the coast? "
    "Click the quay, or a house behind it, for its history.",
    first=1000,
    last=1750,
    turn=5,
)
