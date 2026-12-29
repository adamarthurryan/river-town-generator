"""The Maghreb from 800 to 1900.

Before the colonial new towns: caravan and sea trade, and what builders learn.

The numbers come from the old generator: `scenarios/contexts/medieval-maghreb.toml` for trade, and the
settings, layers and `[growth]` of `scenarios/cultures/maghreb.toml` for what builders learn and how many
people come. The research is `ideas/research/medina-research.md`. It found no population figures that
would set growth, and no dates for brick or for upper floors, so all these numbers are guesses. The
conquest and the plague of the old context are shocks, for phase 5.
"""

from townkit.author import Arrivals, Context, Dated, Era, Growth, guess

# The old `trade.volume`. It swells the traffic on the roads (`Context.trade`).
TRADE = Dated(
    name="trade",
    meaning="how much passes on the roads, next to the year 800",
    eras=(
        Era(
            title="Caravans come more often",
            start=950,
            full=1300,
            spread=40,
            to=guess(2.4),
        ),
    ),
)

# The four below were settings and layers of the old culture: what townspeople learn, which comes to them
# from outside. Fez houses were mostly of brick; when that came about is a guess.
EARTH = Dated(
    name="material.earth.pull",
    meaning="how much townspeople want to build a house of rammed earth",
    before=guess(1.0),
    eras=(Era(title="More people build in brick", start=1050, full=1500, spread=50, to=guess(0.6)),),
)

STONE = Dated(
    name="material.stone.pull",
    meaning="how much townspeople want to build a house of stone, next to rammed earth at first, which is 1",
    before=guess(0.35),
)

BRICK = Dated(
    name="material.brick.pull",
    meaning="how much townspeople want to build a house of brick, next to rammed earth at first, which is 1",
    before=guess(0.1),
    eras=(Era(title="More people build in brick", start=1050, full=1500, spread=50, to=guess(0.9)),),
)

# The one dated case in the research is a house of two floors round its court in Fez, early 1300s.
FLOORS = Dated(
    name="building.max_floors",
    meaning="how many floors a house may have",
    before=1.0,
    eras=(
        Era(title="Houses gain an upper floor", start=1130, spread=50, to=guess(2.0)),
        Era(title="The richest houses reach three floors", start=1450, spread=60, to=guess(3.0)),
    ),
)

# Rooms over the lanes. The old rates were for a turn of five years (0.001, 0.004, 0.007), so these are a
# fifth of them. That such rooms were allowed if they harmed nobody is documented; how many there were is not.
COVER = Dated(
    name="lane.cover_rate",
    meaning="the share of houses on a narrow lane that build a room over it, in a year",
    before=guess(0.0002),
    eras=(
        Era(title="Houses gain an upper floor", start=1130, spread=50, to=guess(0.0008)),
        Era(title="The richest houses reach three floors", start=1450, spread=60, to=guess(0.0014)),
    ),
)

# The old setting, the same in all years: few heirs buy the plot next door.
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
        COVER,
        MERGING,
        Growth(most=guess((170, 390)), middle=guess(1090), width=guess(85)),
    ),
    shocks=(Arrivals(title="people looking for a living", because="They came to find a living"),),
)
