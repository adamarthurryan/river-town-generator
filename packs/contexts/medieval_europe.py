"""North-west Europe from 1000 to 1750, seen from a small town: trade that grows, and people who come.

The numbers come from the old generator, `scenarios/contexts/medieval-europe.toml` and, for how many people
come and what builders learn, `scenarios/cultures/northwest-europe.toml`. The first says that its dates are
the usual ones for the region and its numbers guesses. The second names no source.
"""

from townkit.author import Arrivals, Context, Dated, Era, Growth, guess

# It swells the traffic on the roads (`Context.trade`), as the old `trade.volume` did.
TRADE = Dated(
    name="trade",
    meaning="how much passes on the roads, next to the year 1000",
    # Still growing when a story ends in 1750.
    eras=(Era(title="Trade picks up", start=1000, full=2050, spread=40, to=guess(4.0)),),
)

WALL_WORTH = Dated(
    name="wall.worth",
    meaning="what a town wall is worth to who holds the town: 1 before cannon, 0 nothing",
    eras=(Era(title="Cannon make walls useless", start=1590, spread=50, to=0.0),),
)

# The three below are layers of the old culture: what townspeople learn, which comes to them from outside.
# Before 1180 nobody builds a house of stone, nor one of brick before 1420.
STONE = Dated(
    name="material.stone.pull",
    meaning="how much townspeople want to build a house of stone, next to timber, which is 1",
    before=0.0,
    eras=(
        Era(title="Townspeople begin to build in stone", start=1180, full=1750, spread=50, to=guess(1.05)),
    ),
)

BRICK = Dated(
    name="material.brick.pull",
    meaning="how much townspeople want to build a house of brick, next to timber, which is 1",
    before=0.0,
    eras=(Era(title="Brick comes into use", start=1420, full=1700, spread=60, to=guess(0.8)),),
)

FLOORS = Dated(
    name="building.max_floors",
    meaning="how many floors a house may have",
    before=guess(2.0),
    eras=(Era(title="Carpenters learn to build higher", start=1255, spread=40, to=guess(3.0)),),
)

# A layer of the old context. Heirs whose house is worn out buy the plot next door by this share.
MERGING = Dated(
    name="plot.merge_rate",
    meaning="the share of heirs who buy the plot next door when their house is worn out",
    before=0.0,
    eras=(Era(title="Plots begin to be bought and joined", start=1335, spread=40, to=guess(0.22)),),
)

context = Context(
    name="medieval_europe",
    trade="trade",
    conditions=(
        TRADE,
        WALL_WORTH,
        STONE,
        BRICK,
        FLOORS,
        MERGING,
        Growth(most=guess((80, 340)), middle=guess(1300), width=guess(78)),
    ),
    shocks=(Arrivals(title="people looking for a living", because="They came to find a living"),),
)
