"""A hamlet by a ford, whole: a culture, a context and a scenario. **It is a pattern to copy.**

The people are invented, and so is every number, which is what `guess` says of it. In `packs/` the three
parts are files of their own, in `cultures/`, `contexts/` and `scenarios/`, and only the scenario imports the
others.
`python -m townkit check tests/author/hamlet.py` finds nothing wrong with it.
"""

from packs.sites import river
from townkit.author import (
    FLOW,
    Arrivals,
    BuildHouse,
    Context,
    Craft,
    Culture,
    Dated,
    Era,
    FindHeart,
    FrontHouse,
    Growth,
    Households,
    MapSize,
    Material,
    Route,
    Scenario,
    Site,
    Strips,
    TakePlot,
    Wayfarers,
    WearRoad,
    guess,
)

# ---- The culture. What is used in several places, or may be changed by a scenario, has a name here.

TIMBER = Material(name="timber", lasts=guess((45, 130)), left=guess((10, 60)))
STRIPS = Strips(width=guess((7, 12)), depth=guess((28, 44)))

HOME = TakePlot(
    form=STRIPS,
    house=BuildHouse(form=FrontHouse(), material="timber", because="Built again on the same plot"),
    needs={
        "near.heart": guess(3.2),
        "walk.heart": guess(-10.0),
        "steepness": guess(-9.0),
        "flood": guess(-1.1),
    },
    because="Room for one more house",
    because_of={
        "near.heart": "Close to the middle of the hamlet",
        "walk.heart": "A short walk from the middle of the hamlet",
        "flood": "A dry spot",
    },
)


def fisher(site: Site) -> Craft:
    """Where a river runs, they keep above the houses."""
    needs = {"water": guess(2.4), "walk.heart": guess(-6.0), "flood": guess(-0.2)}
    if site.has(FLOW):
        needs["flow.below"] = guess(-0.8)
    return Craft(
        name="fisher",
        title="Fisher",
        home=TakePlot(
            form=STRIPS,
            house=BuildHouse(
                form=FrontHouse(),
                material="timber",
                because="Built again near the boats",
                when_new="Built for a fisher",
            ),
            needs=needs,
            because="Room to dry the nets",
            because_of={
                "water": "Close to the boats",
                "walk.heart": "A short walk from the middle of the hamlet",
            },
        ),
    )


def culture(site: Site) -> Culture:
    c = Culture(name="ford_people", materials=(TIMBER,), worn="Worn out and pulled down")
    c.add(
        Wayfarers(
            name="travellers",
            title="travellers",
            nearby=("Ashby", "Birling", "Corran", "Dunmoor", "Elder", "Fenwick", "Garth"),
            way=WearRoad(because="The easiest way from {one} to {other}"),
            halt=FindHeart(because="Travellers rest here, near the ford"),
        )
    )
    c.add(Households(name="household", title="household", home=HOME, crafts=(fisher(site),)))
    return c


# ---- The context

TRADE = Dated(
    name="trade",
    meaning="how much passes, next to the first year",
    eras=(Era(title="Trade picks up", start=1040, full=1090, to=guess(2.0)),),
)

context = Context(
    name="quiet_times",
    conditions=(TRADE, Growth(most=guess((40, 40)), middle=guess(1030), width=guess(8))),
    routes=(Route(name="the coast road", side="west", weight=guess(2.0), condition="trade"),),
    shocks=(Arrivals(title="people looking for a living", because="They came to find a living"),),
)

# ---- The scenario

scenario = Scenario(
    name="Hamlet",
    site=river.green_valley(),
    size=MapSize(width=1100, height=800, cell=5),
    context=context,
    peoples=(culture,),
    first=1000,
    last=1100,
    turn=5,
)
