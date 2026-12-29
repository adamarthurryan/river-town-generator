"""A harbour town of the Maghreb: the people of the medina on a dry coast, from 800 to 1900.

The town is invented. The map, the years and the closing question are those of
`scenarios/medina-harbour.toml`.
What these people do on any coast is in the culture; what the sea and the ground do is the site's, with the
years of the old scenario."""

from packs.contexts import medieval_maghreb
from packs.cultures import maghreb
from packs.sites import harbour, river
from townkit.author import MapSize, Scenario, changed

# The old scenario gave the harbour site the earthquake of the dry valley, with the same numbers: the harbour
# site is shared with north-west Europe, where the ground hardly shakes. Fez had earthquakes in 1522 and 1624.
coast = harbour.Coast(
    name="dry coast",
    climate="dry",
    water_name="the sea",
    processes=(
        harbour.Storm(earliest=1050, latest=1800),
        harbour.Silting(earliest=1150, latest=1650),
        harbour.SeaTakesLand(earliest=1100, latest=1780),
        changed(river.EARTHQUAKE, river.EARTHQUAKE, earliest=1522, latest=1760),
    ),
)

scenario = Scenario(
    name="North African harbour",
    site=coast,
    size=MapSize(width=1100, height=800, cell=4),
    context=medieval_maghreb.context,
    peoples=(maghreb.culture,),
    closing="Start at the landing. Which way would goods go from a ship to the suq, and who takes a share on "
    "the way?",
    first=800,
    last=1900,
    turn=5,
)
