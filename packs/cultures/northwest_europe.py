"""The people of north-west Europe in a small town, made for the years 1000 to 1750.

They build in timber, on long strips of land with the short side on the street.

The numbers come from the old generator, `scenarios/cultures/northwest-europe.toml`. That file names no source
for any of them, so all are guesses here too.
"""

from townkit.author import (
    CROSSING,
    FLOW,
    BuildHouse,
    Craft,
    Culture,
    FindHeart,
    FrontHouse,
    Households,
    Material,
    Site,
    Strips,
    TakePlot,
    Wayfarers,
    WearRoad,
    guess,
)

TIMBER = Material(name="timber", lasts=guess((45, 130)), left=guess((10, 60)))

STRIPS = Strips(width=guess((7, 12.5)), depth=guess((28, 44)))

HOME = TakePlot(
    form=STRIPS,
    house=BuildHouse(form=FrontHouse(), material="timber", because="Built again on the same plot"),
    needs={
        "near.heart": guess(3.2),
        "walk.heart": guess(-10.0),
        "traffic": guess(0.4),
        "steepness": guess(-9.0),
        # The old number is -1.1. With it whole hamlets stood on land that floods, with dry land 100 m on.
        "flood": guess(-2.0),
        "neighbours": guess(0.22),
        "taste": guess(0.5),
    },
    because="Room for one more house along the street",
    because_of={
        "near.heart": "Close to where travellers stop",
        "walk.heart": "A short walk from where travellers stop",
        "flood": "A spot that stays dry",
        "neighbours": "Next to other houses",
    },
)


def tanner(site: Site) -> Craft:
    """Where water runs, the tanners keep below the town, for they foul it."""
    needs = {
        # The old number is 2.4. With it some went far from the river, only to be downstream.
        "water": guess(5.0),
        "near.heart": guess(1.5),
        "walk.heart": guess(-8.0),
        "steepness": guess(-9.0),
        "flood": guess(-0.2),
        "taste": guess(0.3),
    }
    because_of = {
        "water": "By the water that hides need",
        "near.heart": "Close to where travellers stop",
        "walk.heart": "A short walk from where travellers stop",
    }
    if site.has(FLOW):
        needs["flow.below"] = guess(1.2)
        because_of["flow.below"] = "Downstream, where they foul the water for fewer people"
    return Craft(
        name="tanner",
        title="Tanner",
        home=TakePlot(
            form=STRIPS,
            house=BuildHouse(
                form=FrontHouse(),
                material="timber",
                use="tannery",
                because="Built again on the same plot, for the same work",
                when_new="A tannery for a new tanner",
                when_changed="Turned into a tannery by who moved in",
            ),
            needs=needs,
            because="Room for a tan yard",
            because_of=because_of,
        ),
    )


def culture(site: Site) -> Culture:
    c = Culture(name="northwest_europe", materials=(TIMBER,), worn="Worn out and pulled down")
    halt = "Travellers rest here, near the crossing" if site.has(CROSSING) else "Travellers rest here"
    c.add(
        Wayfarers(
            name="travellers",
            title="travellers",
            nearby=(
                "Saltmere",
                "Highfold",
                "Corran",
                "Westerby",
                "Dunmoor",
                "Ashwick",
                "Tolland",
                "Fenmarch",
                "Grayholt",
                "Pellow",
                "Ironside",
                "Larkham",
                "Oxley",
                "Skarn",
                "Netherby",
            ),
            way=WearRoad(because="The easiest way from {one} to {other}"),
            # The usual -2.2 left some hearts in a wet meadow, with the houses on dry land beyond.
            halt=FindHeart(
                because=halt,
                needs={"wet": guess(-4.0)},
                because_of={"wet": "Travellers rest here, on dry ground"},
            ),
        ),
        Households(
            name="household",
            title="household",
            home=HOME,
            crafts=(tanner(site),),
            few_rich=guess(2.2),
        ),
    )
    return c
