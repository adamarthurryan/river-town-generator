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
    Aim,
    BackToField,
    Body,
    BuildHouse,
    CourtyardHouse,
    Courtyards,
    Craft,
    Culture,
    CutLane,
    Emission,
    Farmland,
    FindHeart,
    Households,
    JoinPlots,
    LandValue,
    Material,
    Site,
    SpanLane,
    Split,
    TakePlot,
    TownName,
    Wayfarers,
    WearRoad,
    WidenStreet,
    busy_streets,
    few_free_places,
    guess,
    nobody_uses,
)

from .dead_ends import DeadEnd, Privacy

# Fez houses have walls of brick, rubble stone, the two mixed, or rammed earth (the research, "Houses").
# Households choose among these by one draw: by the pull of each, which the times change
# (`packs/contexts/medieval_maghreb.py`), how near its rock is, and what they can pay.
EARTH = Material(name="earth", lasts=guess((80, 210)), pull="material.earth.pull")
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


def culture(site: Site) -> Culture:
    at_a_crossing = site.has(CROSSING)
    c = Culture(
        name="maghreb",
        materials=MATERIALS,
        worn="Worn out and pulled down",
        land_value=LAND_VALUE,
        fields=(Privacy(),),
        maps={"privacy": "Quiet", "land_value": "Land value", "nuisance": "Nuisance"},
        words={
            "begin.title": "A few houses at the ford" if at_a_crossing else "A few houses where tracks meet",
            "begin.note": "Caravans already cross here." if at_a_crossing else "Caravans already rest here.",
        },
        town_name=TownName(
            parts=(("Mashra ", "Wadi ", "Ayn ") if site.has(FLOW) else ("Ayn ",), NAMES_AFTER)
        ),
        farmland=Farmland(planted="trees", dry="Olive grove", wet="Irrigated garden"),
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
