"""The people of north-west Europe in a small town, made for the years 1000 to 1750.

They build in timber, on long strips of land with the short side on the street.

The numbers come from the old generator, `scenarios/cultures/northwest-europe.toml`. That file names no source
for any of them, so all are guesses here too.
"""

from townkit.author import (
    CROSSING,
    FAITH,
    FLOW,
    Aim,
    Body,
    BuildHouse,
    Buys,
    CompoundBuilding,
    Craft,
    Culture,
    CutLane,
    Emission,
    FindHeart,
    FoundCompound,
    FrontHouse,
    Households,
    Material,
    Site,
    Strips,
    TakePlot,
    Wayfarers,
    WearRoad,
    WidenStreet,
    Yard,
    busy_streets,
    few_free_places,
    guess,
    unserved,
)

TIMBER = Material(name="timber", lasts=guess((45, 130)), left=guess((10, 60)))
# Churches are of stone. They do not wear: whoever holds a compound keeps it up, as in the old generator. How
# long it stands once nobody does is not in the old data, so it is the default.
STONE = Material(name="stone", lasts=guess((140, 320)), left=guess((10, 60)))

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


NEAR_A_CHURCH = Emission(
    name="sanctity",
    measures="Churches nearby, in a straight line",
    low="No church near",
    high="By a church",
    strength=guess(1.0),
    reach=guess(170.0),
)
"""The church weighs it, and so keeps away from those the town has. Nobody else does, nor did."""

CHURCH = FoundCompound(
    because="The households want a place to worship and to bury their dead",
    title="Church",
    names=(
        "St Mary's Church",
        "St Peter's Church",
        "All Saints' Church",
        "St Nicholas's Church",
        "Holy Cross Church",
        "St John's Church",
        "Trinity Church",
        "St Michael's Church",
        "St Margaret's Church",
    ),
    form=STRIPS,
    # Nave, chancel at the east end, tower at the west.
    buildings=(
        CompoundBuilding(
            use="church",
            material="stone",
            parts=((0, 0, 18, 9.5), (12.5, 0, 8, 6), (-11, 0, 5.5, 6)),
        ),
    ),
    yard=Yard(width=guess((42, 52)), depth=guess((40, 48))),
    buys=Buys(because="Bought and cleared for a churchyard", most=guess(5), price=guess(0.4)),
    centre_of=(FAITH,),
    emits=(NEAR_A_CHURCH,),
    facing=guess(90.0),
    sway=guess(9.0),
    scale=guess((0.85, 1.1)),
    needs={
        "near.heart": guess(3.0),
        "walk.heart": guess(-8.0),
        "density": guess(2.5),
        "traffic": guess(0.1),
        "steepness": guess(-9.0),
        "flood": guess(-2.0),
        "taste": guess(0.3),
        "sanctity": guess(-6.0),
    },
    told="A church is founded",
    told_again="Another church is founded",
    note="{name}. Plots bought and cleared to make room: {plots}.",
    short="Church",
)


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
    c = Culture(name="northwest_europe", materials=(TIMBER, STONE), worn="Worn out and pulled down")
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
            name="parish",
            title="the parish",
            # The old chance of a church in a turn of 5 years was 0.001 for each household unserved, and 160
            # are served by one. So 160 unserved wait 5 / (0.001 * 160), some 31 years, and 320 half that.
            aims=(
                Aim(
                    name="worship",
                    project=CHURCH,
                    when=unserved(CHURCH, serves=guess(160.0)),
                    patience=guess(31.0),
                ),
            ),
        ),
        Body(
            name="ruler",
            title="ruler",
            aims=(Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(9)),),
        ),
    )
    return c
