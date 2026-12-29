"""The people of north-west Europe in a small town, made for the years 1000 to 1750.

They build in timber, on long strips of land with the short side on the street.

The numbers come from the old generator, `scenarios/cultures/northwest-europe.toml`. That file names no source
for any of them, so all are guesses here too.
"""

from packs.traditions import waterside
from townkit.author import (
    CROSSING,
    FAITH,
    FLOW,
    LANDING,
    POWER,
    TRADE,
    WALL_FIELDS,
    Aim,
    BackToField,
    Body,
    Bridge,
    BuildBridge,
    BuildHouse,
    BuildQuay,
    Buys,
    CompoundBuilding,
    Craft,
    Culture,
    CutLane,
    Draws,
    Emission,
    Enclose,
    Farmland,
    FillYard,
    FindHeart,
    Fire,
    FoundCompound,
    FrontHouse,
    Given,
    Hall,
    Households,
    JoinPlots,
    LandValue,
    Market,
    Material,
    OpenGate,
    OpenSquare,
    Quay,
    Site,
    Split,
    Strips,
    Stronghold,
    TakeDown,
    TakePlot,
    Telling,
    TownName,
    Wall,
    Wayfarers,
    WearRoad,
    WidenStreet,
    WorkYard,
    Yard,
    above,
    at_least,
    below,
    busy_streets,
    few_free_places,
    guess,
    households,
    never_gone,
    no_quay_serves,
    nobody_uses,
    none_stands,
    stands,
    stood_for,
    ungated_streets,
    unserved,
)

# Households choose among these by one draw, as the old generator did: by the pull of each, which the times
# change (see `packs/contexts/medieval_europe.py`), how near its rock is, and what they can pay. How long one
# stands once nobody keeps it up is not in the old data for stone and brick, so it is the default.
# Timber burns, and whoever builds again after a fire chooses it half as often (the old `after_loss`).
TIMBER = Material(
    name="timber", lasts=guess((45, 130)), left=guess((10, 60)), burns=True, after_loss=guess(0.5)
)
# Churches are of stone too. They do not wear: whoever holds a compound keeps it up, as in the old generator.
STONE = Material(
    name="stone",
    lasts=guess((140, 320)),
    pull="material.stone.pull",
    rich=guess(4.0),
    rock="stone",
    carry=guess(120.0),
    imported=guess(0.06),
)
BRICK = Material(
    name="brick",
    lasts=guess((110, 260)),
    pull="material.brick.pull",
    rich=guess(3.0),
    rock="clay",
    carry=guess(300.0),
    imported=guess(0.06),
)
MATERIALS = (TIMBER, STONE, BRICK)
FLOORS = "building.max_floors"

STRIPS = Strips(width=guess((7, 12.5)), depth=guess((28, 44)))

HOME = TakePlot(
    form=STRIPS,
    house=BuildHouse(
        form=FrontHouse(),
        materials=MATERIALS,
        max_floors=FLOORS,
        # The old plots of strips had their yards built over, in timber whatever the house.
        fill_yard=FillYard(material=TIMBER, because="The yard is built over as the town fills"),
        # The old `split_over` and `join_up_to` of `[plots]`. Half burgages are known from Thame within a
        # generation of its founding, and at Coventry some 80 of 260 burgages were divided by 1280
        # (ideas/research/medieval-town-morphology-research.md, "Growth"). Plots of 5 to 15 m are known, so
        # halves of 5.2 m and more are within reason. Nothing there sets these numbers.
        split=Split(wider_than=guess(10.4), because="Split in two as rents rose"),
        join=JoinPlots(
            up_to=guess(24.0),
            rate="plot.merge_rate",
            # The old chance was 0.06 in a turn of five years, given with the plague, the one event that
            # emptied plots. Here it is the neighbours' own, whatever emptied the plot.
            empty=guess(0.012),
            because="A neighbour bought the plot left empty next door",
            joined="Two plots bought up and joined",
        ),
        because="Built again on the same plot",
    ),
    needs={
        "near.heart": guess(3.2),
        "walk.heart": guess(-10.0),
        "traffic": guess(0.4),
        "steepness": guess(-9.0),
        # The old number is -1.1. With it whole hamlets stood on land that floods, with dry land 100 m on.
        "flood": guess(-2.0),
        "neighbours": guess(0.22),
        "taste": guess(0.5),
        # Inside a wall that is closed, outside it, and on the ring street once it is gone.
        "wall.inside": guess(0.45),
        "wall.outside": guess(-0.25),
        "ring": guess(1.6),
    },
    # The rich look for dear land and clean air, the poor for what is cheap.
    lean={"land_value": guess(1.0), "nuisance": guess(-0.8)},
    because="Room for one more house along the street",
)


# The old generator weighed deep ground by the depth it opens times the nearness of the heart. Here the two
# are added, and these weights are a guess at the same trade: 15 m more depth for a tenth more nearness.
LANE = CutLane(needs={"near.heart": guess(3.0)}, because="A way in to unbuilt land behind the streets")

WIDEN = WidenStreet(because="So many passed that the street was widened and paved")

# The old generator looked every 15 years for lanes nobody had built on for 55. A plot that the plague left
# empty went back to open ground after 90 (`lapse` of the plague, in the old context).
BACK = BackToField(
    because="Nobody built here, and it went back to field",
    left="Left empty, and went back to open ground",
    streets=guess(55.0),
    plots=guess(90.0),
)


def nuisance(strength: float, reach: float) -> Emission:
    """Stench and smoke, as the tanner, the dyer and the smith give it off, each by its own numbers.
    Households weigh it by their means (`lean`), and it makes land cheap."""
    return Emission(
        name="nuisance",
        measures="Stench and smoke of work nearby",
        low="Clean air",
        high="Foul",
        strength=strength,
        reach=reach,
    )


NUISANCE_OF_TANNERS = nuisance(strength=guess(0.6), reach=guess(45.0))
NUISANCE_OF_DYERS = nuisance(strength=guess(0.35), reach=guess(35.0))
NUISANCE_OF_SMITHS = nuisance(strength=guess(0.3), reach=guess(30.0))

FIRE_OF_SMITHS = Emission(
    name="fire_risk",
    measures="Forges nearby, which may set the houses round them alight",
    low="No forge near",
    high="By a forge",
    strength=guess(0.5),
    reach=guess(30.0),
)
"""The great fire begins sooner near a forge (`FIRE`)."""

# The old event `fire` of the culture: once, from 1200 to 1720, in a town of 100 households or more (here:
# houses), by a chance of 0.012 in a turn of 5 years. It reaches 15 to 35% of the houses, from one of the 25
# likeliest, which are the most crowded and those by a forge. Timber burns; of the rest 55% fall. The scar
# shows for 25 years.
FIRE = Fire(
    earliest=1200,
    latest=1720,
    houses=guess(100),
    weighs={"density": guess(1.0), "fire_risk": guess(0.3)},
    told=Telling(
        title="The great fire",
        note="Houses it takes: {lost}. Owners rebuild on their old plots, more often in stone or brick.",
        note_none="It is put out before it spreads.",
        short="Fire",
    ),
)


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


def craft_house(use: str, yard: str, title: str) -> BuildHouse:
    """The house of a craft, with what it needs in the yard. The old yards were all of timber."""
    return BuildHouse(
        form=FrontHouse(),
        materials=MATERIALS,
        max_floors=FLOORS,
        use=use,
        work_yard=WorkYard(use=yard, material=TIMBER, because=f"The {title.lower()} needs room to work"),
        because="Built again on the same plot, for the same work",
        when_new=f"A {use} for a new {title.lower()}",
        when_changed=f"Turned into a {use} by who moved in",
    )


# Each craft that has a lane of its own wants it when the ground behind beats the best free place, by
# `way_margin`. The old margin was 0.8, the worth of not having to cut a lane. As for the lanes of homes (row
# 393), what a lane offers now counts its walk, its empty street and its real lots, so a margin on top counted
# them twice. So it is 0 here too.
OWN_LANE_MARGIN = guess(0.0)


def tanner(site: Site) -> Craft:
    """Where water runs, the tanners keep below the town, for they foul it."""
    needs = {
        "water": guess(2.4),
        "near.heart": guess(1.5),
        "walk.heart": guess(-8.0),
        "steepness": guess(-9.0),
        "flood": guess(-0.2),
        "land_value": guess(-0.5),
        "taste": guess(0.3),
    }
    if site.has(FLOW):
        needs["flow.below"] = guess(1.2)
        because = "Hides need running water, and nobody upstream wants the smell"
    elif site.has(LANDING):
        # There is no downstream on a coast: people keep the smell from the landing.
        needs["landing"] = guess(-1.2)
        because = "Hides need water, and the smell keeps other people away"
    else:
        because = "Hides need water, and the smell keeps other people away"
    home = TakePlot(
        form=STRIPS,
        house=craft_house("tannery", "tan yard", "Tanner"),
        needs=needs,
        # Hides are soaked and rinsed in running water. With 2.4 for water alone, some went 600 m from the
        # river, only to be downstream. A water of 0.2 is some 65 m from the bank.
        only_where={"water": guess(0.2)},
        because=because,
    )
    return Craft(
        name="tanner",
        title="Tanner",
        home=home,
        share=guess(0.035),
        emits=(NUISANCE_OF_TANNERS,),
        way=CutLane(weighs_as=home, because="A way to ground that suits a tanner"),
        way_margin=OWN_LANE_MARGIN,
    )


def dyer(site: Site) -> Craft:
    """By the water, as the tanner, but nearer those who buy the cloth, and away from the tanners."""
    needs = {
        "water": guess(2.2),
        "near.heart": guess(2.2),
        "walk.heart": guess(-8.0),
        "traffic": guess(0.1),
        "steepness": guess(-9.0),
        "flood": guess(-0.3),
        # Not right beside the tanners, who foul the water.
        "nuisance": guess(-0.5),
        "land_value": guess(-0.2),
        "taste": guess(0.3),
    }
    if site.has(FLOW):
        needs["flow.below"] = guess(0.6)
        because = "Cloth must be rinsed in the river, not far from the people who buy it"
    else:
        because = "Cloth must be rinsed by the water, not far from the people who buy it"
    home = TakePlot(
        form=STRIPS,
        house=craft_house("dye house", "drying shed", "Dyer"),
        needs=needs,
        # Cloth is rinsed in the water, as hides are, so a dyer cannot do without it either.
        only_where={"water": guess(0.2)},
        because=because,
    )
    return Craft(
        name="dyer",
        title="Dyer",
        home=home,
        share=guess(0.025),
        emits=(NUISANCE_OF_DYERS,),
        way=CutLane(weighs_as=home, because="A way to ground that suits a dyer"),
        way_margin=OWN_LANE_MARGIN,
    )


def smith() -> Craft:
    """By the busy streets, but away from the crowd, for a forge sets fire to its neighbours."""
    home = TakePlot(
        form=STRIPS,
        house=craft_house("smithy", "forge", "Smith"),
        needs={
            # Carts to mend and horses to shoe.
            "traffic": guess(0.8),
            "density": guess(-0.8),
            "near.heart": guess(2.4),
            "walk.heart": guess(-10.0),
            "steepness": guess(-9.0),
            "flood": guess(-1.1),
            "land_value": guess(-0.3),
            "taste": guess(0.3),
        },
        because="Carts and horses pass here, and there is room around the fire",
    )
    # The old smith had no lane of its own.
    return Craft(
        name="smith",
        title="Smith",
        home=home,
        share=guess(0.025),
        emits=(NUISANCE_OF_SMITHS, FIRE_OF_SMITHS),
    )


# What makes land dear: the walk to the middle, alike in a town of any size, the passers-by in front, the
# crowd round about, dry ground and clean air. The numbers are the old generator's, but for `traffic`.
LAND_VALUE = LandValue(
    needs={
        "centrality": guess(1.0),
        # The old number is 0.1. In Gloucester in 1455 a lane in the centre paid about half the rent of a main
        # street there (log of the rent -0.71). In Hull in 1347 rent fell by about a quarter for each doubling
        # of the distance from the busy centre (-0.43 x ln 2 = -0.30). So a street counted some 2.4 doublings.
        # Here a central street and a central lane differ by about 2.5 in `traffic`, and a doubling between
        # 100 and 300 m takes some 0.22 off `centrality`: 2.4 x 0.22 / 2.5 = 0.21. Each figure is from one
        # town, so it is a guess. Source: ideas/research/medieval-town-morphology-research.md, "What a
        # place was worth".
        "traffic": guess(0.2),
        "density": guess(0.2),
        "flood": guess(-0.1),
        "nuisance": guess(-0.5),
    },
    smooth=guess(25.0),
)


# ---- The ruler's great works, which were events of the old generator: the hall, the market, the bridge and
# the wall.
# Their dates, the households they wait for, the odds that a town has them at all and how many more people
# each draws are the old ones. The old chance in a turn of five years is a patience of 5 / chance years.
# Phase 7 is to give them causes in place of dates.

DATES = "The old generator's date for it, the usual one for the region; phase 7 is to give it a cause"


def hall(site: Site) -> Stronghold:
    """The ruler's seat, on high ground near the town. The old one stood whole at once. Here each building
    takes its years. A stone keep of some 16 by 14 m took about eight: Orford's, 1165 to 1173, by the Pipe
    Rolls as they are usually cited, which were not read here. The timber hall and stables, a year or two."""
    at_a_crossing = site.has(CROSSING)
    if at_a_crossing:
        note = "It stands on the high ground above the crossing."
    elif site.has(LANDING):
        note = "It stands on the high ground above the harbour."
    else:
        note = "It stands on the high ground above the town."
    return Stronghold(
        because="To hold the crossing and take tolls" if at_a_crossing else "To hold the town and take tolls",
        title="The hall",
        buildings=(
            CompoundBuilding(
                use="keep", material="stone", floors=3, parts=((-9, -6, 16, 14),), years=guess(8.0)
            ),
            CompoundBuilding(use="great hall", material="timber", parts=((12, 6, 10, 20),), years=guess(2.0)),
            CompoundBuilding(use="stables", material="timber", parts=((-8, 16, 18, 7),), years=guess(1.0)),
        ),
        away=guess((85.0, 220.0)),
        radius=guess((29.0, 36.0)),
        centre_of=(POWER,),
        draws=Draws(households=guess(35.0), per_year=guess(0.4)),
        way="The way up to the hall",
        cleared="Cleared for the hall",
        told="The ruler builds a hall",
        note=note,
        short="Hall",
    )


MARKET = OpenSquare(
    because="The ruler wants rents and tolls from traders",
    title="Market place",
    form=STRIPS,
    length=guess((54.0, 72.0)),
    width=guess((22.0, 30.0)),
    centre_of=(TRADE,),
    draws=Draws(households=guess(80.0), per_year=guess(0.5)),
    cleared="Cleared for the market place",
    told="A market is chartered",
    note="The street is widened, and the houses in the way go.",
    short="Market",
    told_again="A new market place is laid out",
    note_again="The old market place is gone. A street at the heart is widened, and the houses there go.",
)

# Old London Bridge had 19 arches and took 33 years (1176 to 1209), some 1.7 years an arch. That is a guess
# for a small town's bridge too; it was not read in a source here.
BRIDGE = BuildBridge(
    because="Carts were waiting on high water",
    title="Bridge",
    traffic=guess(1.35),
    each=guess(1.7),
    draws=Draws(households=guess(70.0), per_year=guess(0.5)),
    told="A bridge replaces the ford",
    note="More carts come this way, and the main street gets busier.",
)


# The old wall stood whole at once. Here a stretch of some 150 m goes up in three years, so a wall of 1.2 km
# takes some 24. That is a guess: town walls in stone were often built over decades, as money came in, and
# nothing was read here on how long one took.
WALL = Enclose(
    because="Raids, and a ruler who wants gates to tax",
    title="Town wall",
    material="stone",
    takes_in=guess(0.84),
    stretch=guess(150.0),
    each=guess(3.0),
    gate="{place} Gate",
    postern="Postern",
    gate_cause="Every way in is a place to take a toll",
    postern_cause="A small door so a lane is not cut off",
    cleared="Cleared for the wall and its ditch",
    told="The town is to be walled",
    note="It is to be {length} m long, and goes up in {stretches} stretches.",
    closed="The town is walled",
    closed_note="It has {gates} gates. {inside}% of the houses are inside.",
    short="Wall",
    closing="The wall still stands. Which streets had to bend to reach a gate? "
    "Click a house for its history.",
)

OPEN_GATE = OpenGate(because="A new lane needed a way through the wall")

UNWALL = TakeDown(
    because="Cannon have made it useless, and the stone is wanted",
    gone="Pulled down with the wall",
    cleared="Cleared for the ring street",
    draws=Draws(households=guess(95.0), per_year=guess(1.1)),
    told="The wall comes down",
    note="Its line becomes a ring street. {outside}% of the houses were already outside.",
    short="Wall down",
    closing="Can you tell where the wall stood? "
    "Switch on “What is gone” to check, or click a house for its history.",
)


def ruler(site: Site) -> Body:
    at_a_crossing = site.has(CROSSING)
    aims = [
        Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(9)),
        Aim(
            name="seat",
            project=hall(site),
            when=at_least(households, guess(10)) & none_stands(Hall),
            given=Given(because=DATES, earliest=1060, spread=50, odds=guess(0.93)),
            patience=guess(42.0),
        ),
        Aim(
            name="market",
            project=MARKET,
            when=at_least(households, guess(28)) & none_stands(Market),
            given=Given(because=DATES, earliest=1120, spread=70, odds=guess(0.92)),
            patience=guess(50.0),
        ),
        # The old wall waited for 90 households and came between 1220 and 1450, and its chance was 0.08 in a
        # turn: a patience of 62.5. While walls are worth something, `above` gives a lack of 2, so 125.
        # Cannon make walls useless (`wall.worth`, the context): then nobody begins one, nor goes on with it.
        Aim(
            name="wall",
            project=WALL,
            when=above("wall.worth", 0.5) & at_least(households, guess(90)) & none_stands(Wall),
            given=Given(because=DATES, earliest=1220, spread=80, odds=guess(0.78)),
            patience=guess(125.0),
        ),
        # The old wall had a gate wherever a new lane met it, at once.
        Aim(name="gate", project=OPEN_GATE, when=ungated_streets(OPEN_GATE), patience=guess(0.5)),
        Aim(
            name="unwall",
            project=UNWALL,
            when=below("wall.worth", 0.5) & stands(Wall),
            given=Given(because=DATES, odds=guess(0.75)),
            patience=guess(62.5),
        ),
    ]
    if at_a_crossing and site.has(FLOW):
        aims.append(
            Aim(
                name="bridge",
                project=BRIDGE,
                when=at_least(households, guess(40)) & none_stands(Bridge),
                given=Given(because=DATES, earliest=1170, spread=80, odds=guess(0.9)),
                patience=guess(50.0),
            )
        )
    return Body(name="ruler", title="ruler", aims=tuple(aims))


def by_the_sea(site: Site) -> tuple[Craft, ...]:
    """The old `[on.sea]`: merchants, fishers and shipwrights, of `packs/traditions/waterside.py`."""
    if not site.has(LANDING):
        return ()
    return waterside.crafts(
        form=STRIPS,
        way_margin=OWN_LANE_MARGIN,
        merchant=waterside.Named(
            title="Merchant",
            house=craft_house("merchant's house", "warehouse", "Merchant"),
            because="Goods come ashore here, and the long plot has room for a warehouse",
            share=guess(0.05),
        ),
        fisher=waterside.Named(
            title="Fisher",
            house=craft_house("fisher's house", "net shed", "Fisher"),
            because="Boats can be pulled up on the shore, and nets dried beside it",
            share=guess(0.045),
        ),
        shipwright=waterside.Named(
            title="Shipwright",
            house=craft_house("shipwright's house", "boat shed", "Shipwright"),
            because="Hulls are built on open ground close to the water",
            share=guess(0.012),
        ),
    )


def merchants(site: Site) -> tuple[Body, ...]:
    """The old event `quay` of `[on.sea]`, as a want of the merchants with its date given (task 5.9). They
    want a quay again where the sea took theirs or silt left it dry: the old `new_landing` and
    `rebuilt_quay`, with one patience. The old `reclaim`, a second quay further out, is not ported yet."""
    if not site.has(LANDING):
        return ()
    # The old `attract` of the first quay: 70 more households, at 0.5 a year. The old new quay drew none.
    quay = BuildQuay(
        because="Ships can lie alongside, where goods had to be carried through the surf",
        draws=Draws(households=guess(70.0), per_year=guess(0.5)),
        told="A quay is built",
        note="More goods come by sea, and merchants want the plots behind it.",
        short="Quay",
        told_again="A new quay on the new shore",
        note_again="It stands {moved} m from the old quay, on the shore as it is now.",
        short_again="New quay",
        closing_again="The sea once came up to the old quay. Can you find where? "
        "Switch on “What is gone” to check.",
    )
    # The old odds were 0.95. They hold for the one aim, so a town without a first quay builds none later.
    given = Given(
        because="The old event's years: no cause in the town is known for when the first quay came",
        earliest=1090,
        spread=70,
        odds=guess(0.95),
    )
    # The old chance was 0.1 in a turn of 5 years, once the town had 25 houses: 5 / -ln(0.9) is 47.5 years.
    when = at_least(households, guess(25)) & no_quay_serves()
    aim = Aim(name="quay", project=quay, when=when, given=given, patience=guess(47.5))
    return (Body(name="merchants", title="the merchants", aims=(aim, reclaim())),)


# The old event `reclaim`: once a quay has served for 60 years in a town of 100 households, the merchants
# build a new one 32 to 46 m further out, and the ground behind it is made. The old one is buried, and its
# street is a street inland. It came between 1190 and 1500, in seven towns in ten, with a chance of 0.06 in
# a turn of five years: 5 / -ln(0.94) is 81 years. Its last year is not ported: a want has no last year. It
# came once: here the old quay ends, so it is not wanted again (`never_gone`).
NEW_FRONT = BuildQuay(
    because="Ships need deeper water, and the ground won behind a new quay can be built on",
    title="New quay",
    in_front=True,
    length=guess((140.0, 230.0)),
    out=guess((32.0, 46.0)),
    draws=Draws(households=guess(40.0), per_year=guess(0.5)),
    way="The street along the new quay",
    told_again="The waterfront moves out",
    note_again="A new quay stands {metres} m further out. The old one is buried, and its street is now a "
    "street inland.",
    short_again="New front",
    closing_again="The town grew out into the water. Which street was once the quay? "
    "Switch on “What is gone” to check.",
)


def reclaim() -> Aim:
    return Aim(
        name="reclaim",
        project=NEW_FRONT,
        when=at_least(households, guess(100)) & stood_for(Quay, guess(60.0)) & never_gone(Quay),
        given=Given(because=DATES, earliest=1190, spread=50, odds=guess(0.7)),
        patience=guess(81.0),
    )


def first_words(site: Site) -> tuple[str, str, tuple[str, ...]]:
    """How the founding is told, and the last parts of the name of a town: by a ford, a beach, or neither."""
    if site.has(CROSSING):
        return (
            "A few houses at the ford",
            "Travellers already cross here.",
            ("ford", "wade", "bridge", "hythe"),
        )
    if site.has(LANDING):
        return (
            "A few huts above the beach",
            "Boats already come ashore here.",
            ("mouth", "haven", "ness", "wick"),
        )
    return "A few houses where tracks meet", "Travellers already rest here.", ("ton", "ham", "stead")


def culture(site: Site) -> Culture:
    at_a_crossing = site.has(CROSSING)
    title, note, last_parts = first_words(site)
    c = Culture(
        name="northwest_europe",
        materials=MATERIALS,
        worn="Worn out and pulled down",
        land_value=LAND_VALUE,
        maps={"land_value": "Land value", "nuisance": "Nuisance"},
        words={"begin.title": title, "begin.note": note},
        town_name=TownName(
            parts=(
                (
                    "Harrow",
                    "Ald",
                    "Wen",
                    "Mill",
                    "Oster",
                    "Bram",
                    "Kels",
                    "Thorn",
                    "Eller",
                    "Stan",
                    "Marl",
                    "Cope",
                ),
                last_parts,
            )
        ),
        farmland=Farmland(planted="strips", dry="Ploughed strips", wet="Water meadow"),
        fields=WALL_FIELDS,
        closing="This town never had a wall, so nothing marks where the old part ends. Can you tell? "
        "Switch on “Colour by age” to check.",
        harms=(FIRE,),
    )
    halt = "Travellers rest here, near the crossing" if at_a_crossing else "Travellers rest here"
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
            # The old `[on.sea.names] sea`. They are named only where there is a landing.
            overseas=("Varrenholm", "Lisk", "Osmark", "Tarrow", "Brennet") if site.has(LANDING) else (),
            way=WearRoad(because="The easiest way from {one} to {other}"),
            # The usual -1.1 left some hearts in a wet meadow, with the houses on dry land beyond. It was -2.2
            # for wet ground, which is 1 where a point floods, and `flood` is 2 there.
            halt=FindHeart(because=halt, needs={"flood": guess(-2.0)}),
        ),
        Households(
            name="household",
            title="household",
            home=HOME,
            crafts=(tanner(site), dyer(site), smith(), *by_the_sea(site)),
            few_rich=guess(2.2),
            bidders=guess(3),
            # The old owners rebuilt after a fire by a chance of 0.35 in a turn of 5 years: 5 / -ln(0.65).
            rebuild=guess(11.6),
        ),
        Body(
            name="commune",
            title="households together",
            aims=(
                Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(3)),
                Aim(name="paving", project=WIDEN, when=busy_streets(WIDEN), patience=guess(2)),
                # Half the 15 years between two looks of the old generator.
                Aim(name="fields", project=BACK, when=nobody_uses(BACK), patience=guess(8)),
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
        ruler(site),
        *merchants(site),
    )
    return c
