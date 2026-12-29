"""The Maghreb from 800 to 1900, before the colonial new towns: caravan trade that grows, and people who come.

The numbers come from the old generator, `scenarios/contexts/medieval-maghreb.toml` and, for how many people
come and what builders learn, `scenarios/cultures/maghreb.toml`. The research is
`ideas/research/medina-research.md`. It found no figures for how a town grew, nor for when brick and upper
floors came, so those numbers are guesses. The conquest and the plague are left to phase 5.
"""

from townkit.author import Arrivals, Context, Dated, Era, Growth, guess

# Trade across the desert and the sea fills the main streets. It swells the traffic on the roads.
TRADE = Dated(
    name="trade",
    meaning="how much passes on the roads, next to the year 800",
    eras=(Era(title="Caravans come more often", start=950, full=1300, spread=40, to=guess(2.4)),),
)

# The five below were settings and layers of the old culture: what builders learn, which comes from outside.
# Fez houses were mostly brick (ideas/research/medina-research.md, "Houses"). When that came about is a guess.
EARTH = Dated(
    name="material.earth.pull",
    meaning="how much townspeople want to build a house of rammed earth: 1 as at first",
    eras=(Era(title="Fired brick replaces rammed earth", start=1050, full=1500, spread=50, to=guess(0.6)),),
)

STONE = Dated(
    name="material.stone.pull",
    meaning="how much townspeople want to build a house of rubble stone, next to rammed earth at first",
    before=guess(0.35),
)

BRICK = Dated(
    name="material.brick.pull",
    meaning="how much townspeople want to build a house of brick, next to rammed earth at first",
    before=guess(0.1),
    eras=(Era(title="More people build in brick", start=1050, full=1500, spread=50, to=guess(0.9)),),
)

# A rich house in Fez of the early 1300s had a gallery of two floors round its court. When the third floor
# came was not found (ideas/research/medina-research.md, "Houses").
FLOORS = Dated(
    name="building.max_floors",
    meaning="how many floors a house may have",
    before=1.0,
    eras=(
        Era(title="Houses gain an upper floor", start=1130, spread=50, to=guess(2.0)),
        Era(title="The richest houses reach three floors", start=1450, spread=60, to=guess(3.0)),
    ),
)

# Heirs whose house is worn out buy the plot next door by this share.
MERGING = Dated(
    name="plot.merge_rate",
    meaning="the share of heirs who buy the plot next door when their house is worn out",
    before=guess(0.03),
)

context = Context(
    name="medieval_maghreb",
    trade="trade",
    conditions=(
        TRADE,
        EARTH,
        STONE,
        BRICK,
        FLOORS,
        MERGING,
        # No population figures for a town of this size were found. Fez may have been largest about 1200.
        Growth(most=guess((170, 390)), middle=guess(1090), width=guess(85)),
    ),
    shocks=(Arrivals(title="people looking for a living", because="They came to find a living"),),
)
