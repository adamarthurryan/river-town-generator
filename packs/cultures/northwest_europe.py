"""The people of north-west Europe in a small town, made for the years 1000 to 1750.

They build in timber, on long strips of land with the short side on the street.

The numbers come from the old generator, `scenarios/cultures/northwest-europe.toml`. That file names no source
for any of them, so all are guesses here too.
"""

from townkit.author import (
    CROSSING,
    FLOW,
    Aim,
    Body,
    BuildHouse,
    Craft,
    Culture,
    CutLane,
    Emission,
    FindHeart,
    FrontHouse,
    Households,
    Material,
    Site,
    Strips,
    TakePlot,
    Wayfarers,
    WearRoad,
    WidenStreet,
    busy_streets,
    few_free_places,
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
)


# The old generator weighed deep ground by the depth it opens times the nearness of the heart. Here the two
# are added, and these weights are a guess at the same trade: 15 m more depth for a tenth more nearness.
LANE = CutLane(needs={"near.heart": guess(3.0)}, because="A way in to unbuilt land behind the streets")

WIDEN = WidenStreet(because="So many passed that the street was widened and paved")


NUISANCE_OF_TANNERS = Emission(
    name="nuisance",
    measures="Stench and smoke of work nearby",
    low="Clean air",
    high="Foul",
    strength=guess(0.6),
    reach=guess(45.0),
)
"""Nobody here weighs it yet. The old households did in their `lean`, by their means, which is task 4.5."""


def tanner(site: Site) -> Craft:
    """Where water runs, the tanners keep below the town, for they foul it."""
    needs = {
        "water": guess(2.4),
        "near.heart": guess(1.5),
        "walk.heart": guess(-8.0),
        "steepness": guess(-9.0),
        "flood": guess(-0.2),
        "taste": guess(0.3),
    }
    if site.has(FLOW):
        needs["flow.below"] = guess(1.2)
    home = TakePlot(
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
        # Hides are soaked and rinsed in running water. With 2.4 for water alone, some went 600 m from the
        # river, only to be downstream. A water of 0.2 is some 65 m from the bank.
        only_where={"water": guess(0.2)},
        because="Room for a tan yard",
    )
    return Craft(
        name="tanner",
        title="Tanner",
        home=home,
        share=guess(0.035),
        emits=(NUISANCE_OF_TANNERS,),
        way=CutLane(weighs_as=home, because="A way to ground that suits a tanner"),
        way_margin=guess(0.8),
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
            # The usual -1.1 left some hearts in a wet meadow, with the houses on dry land beyond. It was -2.2
            # for wet ground, which is 1 where a point floods, and `flood` is 2 there.
            halt=FindHeart(because=halt, needs={"flood": guess(-2.0)}),
        ),
        Households(
            name="household",
            title="household",
            home=HOME,
            crafts=(tanner(site),),
            few_rich=guess(2.2),
        ),
        Body(
            name="commune",
            title="households together",
            aims=(
                Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(3)),
                Aim(name="paving", project=WIDEN, when=busy_streets(WIDEN), patience=guess(2)),
            ),
        ),
        Body(
            name="ruler",
            title="ruler",
            aims=(Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(9)),),
        ),
    )
    return c
