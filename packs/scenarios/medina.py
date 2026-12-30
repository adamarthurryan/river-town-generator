"""A North African medina in a dry river valley, from 800 to 1900.

The town is invented; its rules are modelled on Fez and Tunis (ideas/research/medina-research.md). The map
and years are those of `scenarios/medina.toml`, and so are the years of its earthquake."""

from packs.contexts import medieval_maghreb
from packs.cultures import maghreb
from packs.sites import river
from townkit.author import MapSize, Scenario, changed

scenario = Scenario(
    name="North African medina",
    # Fez had earthquakes in 1522 and 1624. The old scenario let it come between 1522 and 1760.
    site=changed(river.dry_valley(), river.EARTHQUAKE, earliest=1522, latest=1760),
    size=MapSize(width=1100, height=800, cell=4),
    context=medieval_maghreb.context,
    peoples=(maghreb.culture,),
    # Fez began in 789 and 809, and the story ends before the colonial new towns.
    first=800,
    last=1900,
    turn=5,
)
