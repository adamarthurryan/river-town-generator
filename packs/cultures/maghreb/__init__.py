"""The people of a North African medina, made for the years 800 to 1900: courtyard houses, lanes that end
blind, and the institutions of an Islamic town.

Their rules are modelled on Fez and Tunis. What is theirs alone, the dead ends and the field `privacy`, is in
`dead_ends.py`; the mosques, baths and funduqs are the tradition `packs/traditions/islamic_town.py`.

The numbers come from the old generator, `scenarios/cultures/maghreb.toml`. Where the research
(`ideas/research/medina-research.md`) says something of a number, the comment says so. It is never enough
to set one, so all are guesses. The suq, the kasbah, the walls and the bridge were events: phase 5.

Research: ideas/research/medina-research.md.
"""

from packs.traditions import islamic_town
from townkit.author import (
    CROSSING,
    FLOW,
    POWER,
    TRADE,
    WALL_FIELDS,
    Aim,
    BackToField,
    Body,
    Bridge,
    BuildBridge,
    BuildHouse,
    CompoundBuilding,
    CourtyardHouse,
    Courtyards,
    Craft,
    Culture,
    CutLane,
    Draws,
    Emission,
    Enclose,
    Farmland,
    FindHeart,
    Given,
    Hall,
    Households,
    JoinPlots,
    LandValue,
    LetShops,
    Market,
    Material,
    OpenGate,
    ShopStreet,
    ShopTrade,
    Site,
    SpanLane,
    Split,
    Stronghold,
    TakePlot,
    TearDown,
    TownName,
    Wall,
    Wayfarers,
    WearRoad,
    WidenStreet,
    above,
    at_least,
    busy_streets,
    empty_shops,
    few_free_places,
    gone_for,
    guess,
    households,
    never_gone,
    nobody_uses,
    none_stands,
    stood_for,
    ungated_streets,
)

from .dead_ends import DeadEnd, Privacy

# Fez houses have walls of brick, rubble stone, the two mixed, or rammed earth (the research, "Houses").
# Households choose among these by one draw: by the pull of each, which the times change
# (`packs/contexts/medieval_maghreb.py`), how near its rock is, and what they can pay.
# Rammed earth falls first when the ground shakes, and whoever builds again after an earthquake chooses it
# less (the old `weak` and `after_loss`).
EARTH = Material(
    name="earth", lasts=guess((80, 210)), pull="material.earth.pull", weak=True, after_loss=guess(0.6)
)
STONE = Material(
    name="stone",
    lasts=guess((150, 380)),
    pull="material.stone.pull",
    rich=guess(1.0),
    rock="stone",
    carry=guess(160.0),
    imported=guess(0.1),
)
BRICK = Material(
    name="brick",
    lasts=guess((140, 360)),
    pull="material.brick.pull",
    rich=guess(2.5),
    rock="clay",
    carry=guess(300.0),
    imported=guess(0.2),
)
MATERIALS = (EARTH, STONE, BRICK)
FLOORS = "building.max_floors"

# One study models a medina house on a plot 11 m wide, 88 m2. Through streets were at least 7 cubits wide,
# 3.2 to 3.5 m, so plots stand 2.2 m from the middle of a street.
COURTYARDS = Courtyards(
    width=guess((8.5, 13.5)),
    depth=guess((9.0, 14.0)),
    fill=guess(6.0),
    setback=guess(2.2),
    keep=guess(2.0),
)

# The court's share of the plot: about 0.23 fits the figures for Tripoli, the only ones found.
COURTYARD_HOUSE = CourtyardHouse(court=guess((0.17, 0.34)), wing=guess(2.5), doors=guess(3.0))

# Upper rooms may reach over a lane if they harm nobody and leave height for riders (the research, "Lanes").
SPAN = SpanLane(
    condition="lane.cover_rate",
    because="Built over the lane, high enough for a rider to pass, to gain a room",
)

HOME = TakePlot(
    form=COURTYARDS,
    house=BuildHouse(
        form=COURTYARD_HOUSE,
        materials=MATERIALS,
        max_floors=FLOORS,
        span_lane=SPAN,
        # The old `split_over` and `join_up_to`. Houses passed by inheritance in shares (the research,
        # "What it simplifies"); how often a plot was divided is not known.
        split=Split(wider_than=guess(17.0), because="Divided between two households"),
        join=JoinPlots(
            up_to=guess(25.0),
            rate="plot.merge_rate",
            because="A neighbour bought the plot left empty next door",
            joined="Two plots bought up and joined",
        ),
        because="Built again on the same plot",
    ),
    needs={
        "near.heart": guess(3.6),
        # Water, bread, the bath and the mosque are all fetched or reached on foot.
        "walk.heart": guess(-26.0),
        "privacy": guess(1.3),
        # Passers-by are no advantage to a home.
        "traffic": guess(-0.15),
        "steepness": guess(-7.0),
        "flood": guess(-1.1),
        "neighbours": guess(0.3),
        "taste": guess(0.4),
        # Inside the wall, or outside it, once it is closed. Gates were shut at night (ideas/research).
        "wall.inside": guess(0.5),
        "wall.outside": guess(-0.3),
    },
    # The rich pay for clean air and quiet rather than for a front on the main street. In Tunis a house is
    # valued more the further it stands back from the shops (the research, "Mosques, markets and baths").
    lean={"land_value": guess(0.5), "nuisance": guess(-0.9), "privacy": guess(0.5)},
    because="A dry spot near the first houses",
)

DEAD_END = DeadEnd(
    weighs_as=HOME,
    because="Laid out to reach their houses, and owned by them in common",
    cuts="Cut back for a new lane",
)

# The old `[lanes]` and `[streets]`. The old lanes kept their places 28 m apart in a town whose `gap` was
# 44 m, and that much less where the gap was less: 28 x 21 / 44.
LANE = CutLane(
    needs={"near.heart": guess(3.0)},
    gap=guess(21.0),
    deepest=guess(48.0),
    farthest=guess(70.0),
    shortest=guess(14.0),
    bend=guess(6.5),
    bank=guess(15.0),
    cut=guess(2.0),
    spacing=guess(13.4),
    cuts="Cut back for a new lane",
    because="A way through to land behind the streets",
)

WIDEN = WidenStreet(widths=guess((2.4, 2.9, 3.5, 4.2)), because="So many passed that the street was widened")

BACK = BackToField(
    because="Nobody built along it, and it went back to the groves",
    left="Left empty, and went back to the groves",
    streets=guess(55.0),
    plots=guess(120.0),
)


def nuisance(strength: float, reach: float) -> Emission:
    """Stench, smoke and noise, as the tanner, the dyer and the smith give it off, each by its own numbers."""
    return Emission(
        name="nuisance",
        measures="Stench, smoke and noise of work nearby",
        low="Clean air",
        high="Smoke and stench",
        strength=strength,
        reach=reach,
    )


def craft_house(use: str, title: str) -> BuildHouse:
    """The house of a craft. A courtyard house has no yard for a workshop: the work is in the court."""
    return BuildHouse(
        form=COURTYARD_HOUSE,
        materials=MATERIALS,
        max_floors=FLOORS,
        use=use,
        because="Built again on the same plot, for the same work",
        when_new=f"A {use} for a new {title.lower()}",
        when_changed=f"Turned into a {use} by who moved in",
    )


# A craft's own lane is wanted when the ground behind beats the best free place by `way_margin`. The old
# margin was 0.6. As for north-west Europe (row 393), the offer of a lane counts its walk, its empty street
# and its real lots, so a margin on top would count these twice.
OWN_LANE_MARGIN = guess(0.0)


def tanner(site: Site) -> Craft:
    """By the water, in the middle as in Fez or at the edge as in Tunis, but not beside the great mosque."""
    needs = {
        "water": guess(3.0),
        # Not beside the great mosque, though in Fez they were not far from it.
        "congregation": guess(-0.8),
        "near.heart": guess(1.6),
        "walk.heart": guess(-8.0),
        "steepness": guess(-7.0),
        "taste": guess(0.3),
    }
    if site.has(FLOW):
        needs["flow.below"] = guess(0.7)
    home = TakePlot(
        form=COURTYARDS,
        house=craft_house("tannery", "Tanner"),
        needs=needs,
        # Hides are soaked and rinsed in running water: the tanneries of Fez are by the river and by a spring.
        only_where={"water": guess(0.2)},
        because="Hides need running water, and the pits stand in the open court",
    )
    return Craft(
        name="tanner",
        title="Tanner",
        home=home,
        share=guess(0.03),
        emits=(nuisance(strength=guess(0.7), reach=guess(40.0)),),
        # In effect for good: the tanneries of Fez have not moved for centuries.
        stays=guess(9.0),
        way=CutLane(weighs_as=home, because="A way to ground that suits a tanner"),
        way_margin=OWN_LANE_MARGIN,
    )


def dyer() -> Craft:
    """By the water too, and away from the tanners. In Tunis the dyers were at the edge of the medina."""
    home = TakePlot(
        form=COURTYARDS,
        house=craft_house("dye house", "Dyer"),
        needs={
            "water": guess(2.4),
            "nuisance": guess(-0.6),
            "near.heart": guess(2.0),
            "walk.heart": guess(-8.0),
            "steepness": guess(-7.0),
            "taste": guess(0.3),
        },
        # Cloth is rinsed in the water, as hides are.
        only_where={"water": guess(0.2)},
        because="Cloth and yarn must be rinsed in running water",
    )
    return Craft(
        name="dyer",
        title="Dyer",
        home=home,
        share=guess(0.02),
        emits=(nuisance(strength=guess(0.3), reach=guess(30.0)),),
        stays=guess(9.0),
        way=CutLane(weighs_as=home, because="A way to ground that suits a dyer"),
        way_margin=OWN_LANE_MARGIN,
    )


def smith() -> Craft:
    """By a busy street, where mules pass, but away from the great mosque and from quiet lanes."""
    home = TakePlot(
        form=COURTYARDS,
        house=craft_house("smithy", "Blacksmith"),
        needs={
            "traffic": guess(0.9),
            "privacy": guess(-1.5),
            "density": guess(-0.4),
            "congregation": guess(-1.2),
            "near.heart": guess(1.8),
            "walk.heart": guess(-8.0),
            "steepness": guess(-7.0),
            "taste": guess(0.3),
        },
        because="Noise and fire are kept off from the great mosque, and mules pass here to be shod",
    )
    return Craft(
        name="smith",
        title="Blacksmith",
        home=home,
        share=guess(0.02),
        emits=(nuisance(strength=guess(0.35), reach=guess(30.0)),),
        stays=guess(4.0),
    )


# What makes land dear: the walk to the middle, the crowd round about, dry ground, clean air, and the great
# mosque. Passers-by count for little: in Tunis a house was worth more the further it stood back from the
# shops (the research, "Mosques, markets and baths").
LAND_VALUE = LandValue(
    needs={
        "centrality": guess(1.0),
        "traffic": guess(0.05),
        "density": guess(0.1),
        "flood": guess(-0.1),
        "nuisance": guess(-0.6),
        "congregation": guess(0.5),
    },
    smooth=guess(15.0),
)

# Invented places, real words. Their meanings are in the research, "Names".
PLACES = (
    "Suq al-Khamis",
    "Suq al-Arba",
    "al-Jabal",
    "as-Sahil",
    "al-Ghaba",
    "al-Ma'din",
    "al-Mallaha",
    "Ighrem",
    "Tighremt",
    "Tizi n Tala",
    "Aghbal",
    "Tamda",
    "Azaghar",
)
NAMES_AFTER = ("ar-Rumman", "al-Luz", "al-Qasab", "ad-Difla", "al-Laqlaq", "as-Sarw", "al-Kharrub")


# ---- The suq, the kasbah and the bridge, which were events of the old generator. Their dates, the households
# they wait for, the odds that a town has them at all and how many more people each draws are the old ones.
# The old chance in a turn of five years is a patience of 5 / chance years. Phase 7 is to give them causes.

DATES = "The old generator's date for it; phase 7 is to give it a cause"

# The trades that rent the small shops of the suq, with the old shares and needs. `congregation` is the
# nearness of the great mosque, which the tradition gives off.
SHOP_TRADES = (
    ShopTrade(
        name="bookseller",
        use="bookseller's shop",
        because="Scholars and readers come to the great mosque. The rent goes to its endowment",
        share=guess(0.1),
        needs={"congregation": guess(4.0)},
    ),
    ShopTrade(
        name="perfumer",
        use="perfumer's shop",
        because="Scent and spices sell best where people gather to pray",
        share=guess(0.18),
        needs={"congregation": guess(3.4), "traffic": guess(0.1)},
    ),
    ShopTrade(
        name="cloth_seller",
        use="cloth shop",
        because="Good cloth needs passing trade and safe keeping near the centre",
        share=guess(0.27),
        needs={"congregation": guess(2.2), "traffic": guess(0.4)},
    ),
    ShopTrade(
        name="shoemaker",
        use="shoemaker's shop",
        because="Slippers sell to everyone who passes",
        share=guess(0.25),
        needs={"traffic": guess(0.6)},
    ),
    ShopTrade(
        name="coppersmith",
        use="coppersmith's shop",
        because="The hammering is kept away from the great mosque",
        share=guess(0.2),
        needs={"congregation": guess(-1.5), "traffic": guess(0.3)},
    ),
)

# Shops took the front rooms of the houses on the main street (the research, "Mosques, markets and baths").
SUQ = ShopStreet(
    because="Rents from shops pay for the mosque, its lamps and its teachers",
    title="Suq",
    form=COURTYARDS,
    reach=guess(105.0),
    front=guess((2.4, 3.6)),
    depth=guess((2.6, 3.4)),
    centre_of=(TRADE,),
    draws=Draws(households=guess(80.0), per_year=guess(0.5)),
    cleared="Front rooms taken for shops",
    told="The suq is laid out",
    note="{shops} small shops line the main street, in the front rooms of the houses.",
    short="Suq",
)

LET = LetShops(
    because="The shop goes to the trade that bids most for it", trades=SHOP_TRADES, materials=MATERIALS
)

# Rammed earth went up a course at a time, and a small governor's seat of earth took a few years. These are
# guesses; nothing was read on how long a kasbah took.
KASBAH = Stronghold(
    because="The governor wants a seat of his own, apart from the town",
    title="Kasbah",
    buildings=(
        CompoundBuilding(
            use="governor's house",
            material="earth",
            floors=2,
            parts=((-9, 8, 18, 4), (-9, -8, 18, 4), (-16, 0, 4, 20), (-2, 0, 4, 20)),
            years=guess(3.0),
        ),
        CompoundBuilding(use="barracks", material="earth", parts=((12, 4, 7, 22),), years=guess(2.0)),
        CompoundBuilding(use="store", material="earth", parts=((8, -14, 12, 6),), years=guess(1.0)),
    ),
    away=guess((130.0, 260.0)),
    radius=guess((36.0, 41.0)),
    corners=4,
    centre_of=(POWER,),
    draws=Draws(households=guess(30.0), per_year=guess(0.4)),
    way="The way up to the kasbah",
    cleared="Cleared for the kasbah",
    told="A kasbah is built",
    note="It stands on high ground at the edge of the houses.",
    short="Kasbah",
)

# The first bridges of Fez were built from 1037 to 1049 (the old data). Some 1.7 years an arch is the guess of
# north-west Europe: Old London Bridge, 19 arches in 33 years.
BRIDGE = BuildBridge(
    because="The river cuts the town in two when it is high",
    title="Bridge",
    traffic=guess(1.3),
    each=guess(1.7),
    draws=Draws(households=guess(60.0), per_year=guess(0.5)),
    told="A bridge replaces the ford",
    note="The far bank is closer now, and the main street gets busier.",
)


# The Almohads began the new walls of Fez under al-Mansur, and al-Nasir finished them in 1204 or 1212: some
# ten to twenty years for a long circuit of rammed earth (ideas/research/medina-research.md). For the wall
# of a small town, 1.5 years a stretch of 150 m is a guess. The old wall stood whole at once.
WALL = Enclose(
    because="A new dynasty secures its towns",
    title="Town wall",
    material="earth",
    takes_in=guess(0.9),
    stretch=guess(150.0),
    each=guess(1.5),
    gate="Bab {place}",
    postern="Small gate",
    gate_cause="Goods are taxed at the gates, and these are shut at night",
    postern_cause="A small gate so a street is not cut off",
    cleared="Cleared for the wall",
    told="The town is to be walled",
    note="Of rammed earth with lime, {length} m long. It goes up in {stretches} stretches.",
    closed="The town is walled",
    closed_note="It has {gates} gates. {inside}% of the houses are inside.",
    short="Wall",
    closing="Start at a gate and find your way to the congregational mosque. "
    "Which turnings end in a dead end, and why did people want them to?",
)

OPEN_GATE = OpenGate(because="A new lane needed a way through the wall")

# The old event `rewall`: a later ruler builds the walls again, round more of the town, on another line.
REWALL = Enclose(
    because="A later ruler of the same dynasty wants the town safe",
    title="Town wall",
    material="earth",
    takes_in=guess(0.94),
    stretch=guess(150.0),
    each=guess(1.5),
    gate="Bab {place}",
    postern="Small gate",
    gate_cause="Goods are taxed at the gates, and these are shut at night",
    postern_cause="A small gate so a street is not cut off",
    cleared="Cleared for the new wall",
    told="The walls are to be built again",
    note="Of rammed earth with lime, {length} m long. It goes up in {stretches} stretches.",
    closed="The walls are built again",
    closed_note="The town has grown, so they take in more ground. They have {gates} gates, and {inside}% of "
    "the houses are inside.",
    short="New walls",
    closing="This town's walls were torn down and built again on another line. "
    "Switch on “What is gone” to see where the first ones stood.",
)

# The old event `conquest` and its verb `unenclose`, with the old words. The army is the context's.
TEAR_DOWN = TearDown(
    because="The town held out against a siege, and this is its punishment",
    gone="Pulled down with the wall",
    told="The walls are torn down",
    note="{outside}% of the houses were already outside. The town lies open.",
    short="Walls down",
    closing="This town's walls were torn down after a siege. "
    "Switch on “What is gone” to see where they stood, and what was built there since.",
)

# Whether a town holds out against the army, so that it is punished, is history's.
SIEGES = "Fez lost its walls after a siege in 1145 or 1146; which towns held out is not known"


def conqueror() -> Body:
    """He wants no walls that others could hold. The old conquest came to a town walled for 25 years or more,
    in half the towns (odds 0.5), with a chance of 0.08 in a turn of five years: a patience of 62.5. It came
    once: here he never comes back to a town that has lost its walls, for those built after are his own."""
    return Body(
        name="conqueror",
        title="a conqueror",
        aims=(
            Aim(
                name="open_town",
                project=TEAR_DOWN,
                when=above("army", 0.5) & stood_for(Wall, guess(25.0)) & never_gone(Wall),
                given=Given(because=SIEGES, odds=guess(0.5)),
                patience=guess(62.5),
            ),
        ),
    )


def great_works(site: Site) -> tuple[Body, ...]:
    """The endowment of the great mosque lays out the suq and lets its shops, the governor builds a kasbah,
    the ruler walls the town, builds the walls again if they are lost, and builds a bridge where the river is
    crossed, and a conqueror tears down the walls of a town that held out against his army."""
    endowment = Body(
        name="waqf",
        title="the endowment of the great mosque",
        aims=(
            Aim(
                name="suq",
                project=SUQ,
                when=at_least(households, guess(60)) & none_stands(Market),
                given=Given(because=DATES, earliest=920, spread=80, odds=guess(0.95)),
                patience=guess(62.0),
            ),
            Aim(name="letting", project=LET, when=empty_shops(LET), patience=guess(0.5)),
        ),
    )
    governor = Body(
        name="governor",
        title="the governor",
        aims=(
            Aim(
                name="seat",
                project=KASBAH,
                when=at_least(households, guess(70)) & none_stands(Hall),
                given=Given(because=DATES, earliest=1040, spread=90, odds=guess(0.8)),
                patience=guess(50.0),
            ),
        ),
    )
    # The old wall waited for 80 households and came between 1070 and 1200, with a chance of 0.12 in a turn
    # of five years: a patience of 42. Its `latest` is not ported: a want has no last year.
    # A first wall only: once one is lost, it is built again by `rewall`.
    walls = (
        Aim(
            name="wall",
            project=WALL,
            when=at_least(households, guess(80)) & none_stands(Wall) & never_gone(Wall),
            given=Given(because=DATES, earliest=1070, spread=60, odds=guess(0.85)),
            patience=guess(42.0),
        ),
        Aim(name="gate", project=OPEN_GATE, when=ungated_streets(OPEN_GATE), patience=guess(0.5)),
        # The old `rewall` waited until the town had been without walls for 40 years, and came in nine
        # towns in ten, with a chance of 0.08 in a turn: a patience of 62.5.
        Aim(
            name="rewall",
            project=REWALL,
            when=gone_for(Wall, guess(40.0)),
            given=Given(because="The old generator's odds; phase 7 is to give it a cause", odds=guess(0.9)),
            patience=guess(62.5),
        ),
    )
    bridge = Aim(
        name="bridge",
        project=BRIDGE,
        when=at_least(households, guess(60)) & none_stands(Bridge),
        given=Given(because=DATES, earliest=1040, spread=80, odds=guess(0.9)),
        patience=guess(50.0),
    )
    crossed = site.has(CROSSING) and site.has(FLOW)
    ruler = Body(name="ruler", title="the ruler", aims=(bridge, *walls) if crossed else walls)
    return endowment, governor, ruler, conqueror()


def culture(site: Site) -> Culture:
    at_a_crossing = site.has(CROSSING)
    c = Culture(
        name="maghreb",
        materials=MATERIALS,
        worn="Worn out and pulled down",
        land_value=LAND_VALUE,
        fields=(Privacy(), *WALL_FIELDS[:2]),
        maps={"privacy": "Quiet", "land_value": "Land value", "nuisance": "Nuisance"},
        words={
            "begin.title": "A few houses at the ford" if at_a_crossing else "A few houses where tracks meet",
            "begin.note": "Caravans already cross here." if at_a_crossing else "Caravans already rest here.",
        },
        town_name=TownName(
            parts=(("Mashra ", "Wadi ", "Ayn ") if site.has(FLOW) else ("Ayn ",), NAMES_AFTER)
        ),
        farmland=Farmland(planted="trees", dry="Olive grove", wet="Irrigated garden"),
        closing="Follow a lane until it ends. Whose doors open on it? "
        "Click the lane, then a house, for their history.",
    )
    c.add(
        Wayfarers(
            name="travellers",
            title="travellers",
            nearby=PLACES,
            way=WearRoad(because="The easiest way between places further off"),
            halt=FindHeart(
                because="Caravans already cross here" if at_a_crossing else "Caravans already rest here",
                needs={"flood": guess(-2.0)},
            ),
        ),
        Households(
            name="household",
            title="household",
            home=HOME,
            crafts=(tanner(site), dyer(), smith()),
            few_rich=guess(2.2),
            bidders=guess(3),
            # The old owners rebuilt after an earthquake by a chance of 0.3 in a turn of 5 years: 5 / -ln 0.7.
            rebuild=guess(14.0),
            aims=(
                # The old newcomers laid out a dead end before they settled, if a place there beat the last
                # free place they would take by `bid`, 0.1.
                Aim(
                    name="dead_end",
                    project=DEAD_END,
                    when=few_free_places(HOME, DEAD_END, enough=1.0, margin=guess(0.1)),
                    patience=guess(0.25),
                ),
            ),
        ),
        Body(
            name="commune",
            title="households together",
            # The old generator cut these lanes by one rule, and only named the ruler as their maker one time
            # in four. So there is one actor here, and not a ruler with a want of his own beside it.
            aims=(
                Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(3)),
                Aim(name="paving", project=WIDEN, when=busy_streets(WIDEN), patience=guess(2)),
                Aim(name="fields", project=BACK, when=nobody_uses(BACK), patience=guess(8)),
            ),
        ),
        *great_works(site),
    )
    islamic_town.add_to(
        c,
        site,
        form=COURTYARDS,
        # Medieval mosques in the Maghreb often faced 154 to 159 degrees, not the bearing computed today. In
        # Marrakesh one faces 103 and others 154 to 159 (the research, "Orientation").
        facing=guess(157.0),
        great_sway=guess(6.0),
        sway=guess(20.0),
        # A survey of Fez about 1200 has one place of prayer to 114 houses and one funduq to 191. It has one
        # bath to 960, and then a town this small would have none, so this is a guess.
        mosque_serves=guess(115.0),
        bath_serves=guess(260.0),
        inn_serves=guess(190.0),
        great_names=("Congregational Mosque",),
        mosque_names=(
            "Mosque of the Fig Tree",
            "Mosque of the Well",
            "Mosque of the Steps",
            "Mosque of the Stork",
            "Mosque of the Weavers",
            "Mosque of the Two Doors",
            "Mosque of the Lantern",
            "Mosque of the Mill",
            "Mosque of the Reeds",
        ),
        bath_names=(
            "Hammam of the Cypress",
            "Hammam of the Cistern",
            "Hammam of the Arch",
            "Hammam of the Potters",
        ),
        inn_names=(
            "Funduq of the Oil Sellers",
            "Funduq of the Salt Merchants",
            "Funduq of the Linen Merchants",
            "Funduq of the Muleteers",
            "Funduq of the Grain Sellers",
        ),
    )
    return c
