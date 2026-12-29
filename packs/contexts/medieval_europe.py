"""North-west Europe from 1000 to 1750, seen from a small town: trade that grows, and people who come.

The numbers come from the old generator, `scenarios/contexts/medieval-europe.toml` and, for how many people
come, `scenarios/cultures/northwest-europe.toml`. The first says that its dates are the usual ones for the
region and its numbers guesses. The second names no source.
"""

from townkit.author import Arrivals, Context, Dated, Era, Growth, guess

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

context = Context(
    name="medieval_europe",
    conditions=(
        TRADE,
        WALL_WORTH,
        Growth(most=guess((80, 340)), middle=guess(1300), width=guess(78)),
    ),
    shocks=(Arrivals(title="people looking for a living", because="They came to find a living"),),
)
