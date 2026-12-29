"""A small harbour town: the people of north-west Europe on the green coast, from 1000 to 1600 (task 5.6).

It is not the harbour scenario of 5.10, which ports the storms, the quay and the trade by sea. It tries the
coast, its landing and what the sea does there, with the years of silting, of the sea taking land and of
the storm that `scenarios/harbour.toml` gives.

    python -m townkit try tests/packs/harbour_town.py --seeds 1-3
"""

from packs.contexts import medieval_europe
from packs.cultures import northwest_europe
from packs.sites import harbour
from townkit.author import MapSize, Scenario

# The years are those of the old scenario. When a process may begin is the scenario's to say.
coast = harbour.Coast(
    name="green coast",
    climate="green",
    water_name="the sea",
    processes=(
        harbour.Silting(earliest=1240, latest=1560),
        harbour.SeaTakesLand(earliest=1230, latest=1680),
        harbour.Storm(earliest=1180, latest=1700),
    ),
)

scenario = Scenario(
    name="Small harbour town",
    site=coast,
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_europe.context,
    peoples=(northwest_europe.culture,),
    first=1000,
    last=1600,
    turn=5,
)
