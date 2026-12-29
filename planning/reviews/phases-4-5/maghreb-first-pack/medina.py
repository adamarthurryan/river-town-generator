"""A North African medina at a river crossing in a dry valley, from 800 to 1900. The town is invented; its
rules are modelled on Fez and Tunis (ideas/research/medina-research.md)."""

from packs.contexts import medieval_maghreb
from packs.cultures.maghreb import people
from packs.sites import river
from townkit.author import MapSize, Scenario

scenario = Scenario(
    name="North African medina",
    site=river.dry_valley(),
    size=MapSize(width=1100, height=800, cell=4),
    context=medieval_maghreb.context,
    peoples=(people.culture,),
    first=800,
    last=1900,
    turn=5,
)
