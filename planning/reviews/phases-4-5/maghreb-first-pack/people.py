"""The people of a North African medina, made for the years 800 to 1900: courtyard houses wall to wall, lanes
that end blind, and the institutions of an Islamic town.

Its rules are modelled on Fez and Tunis. The research is `ideas/research/medina-research.md`, which says which
points are only weakly supported. The numbers come from the old generator, `scenarios/cultures/maghreb.toml`;
those it gives no source for are guesses here too. The suq, the kasbah, the wall and the bridge are left to
phase 5, and so is the coast.
"""

from packs.cultures.maghreb.dead_ends import DeadEnd, Privacy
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
    source,
)

RESEARCH = "ideas/research/medina-research.md"

# Fez houses have walls of brick, rubble stone, the two mixed, or rammed earth (RESEARCH, "Houses"). Rammed
# earth is the commonest at first; the context's eras make brick commoner. How long each lasts is a guess.
EARTH = Material(name="rammed earth", lasts=guess((80, 210)), pull="material.earth.pull")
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

# One study models a medina house on a plot 11 by 8 m, 88 m2 (RESEARCH, "Houses"). It is a model, not a
# survey.
COURTYARDS = Courtyards(
    width=guess((8.5, 13.5)),
    depth=guess((9.0, 14.0)),
    fill=guess(6.0),
    # Through streets were at least 7 cubits wide, 3.2 to 3.5 m (RESEARCH, "Lanes").
    setback=source(2.2, f"{RESEARCH}, Lanes"),
    keep=guess(2.0),
)

HOUSE = BuildHouse(
    # About 0.23 of the plot as court fits the figures for Tripoli, the only ones found (RESEARCH, "Houses").
    form=CourtyardHouse(court=guess((0.17, 0.34)), wing=guess(2.5), doors=guess(3.0)),
    materials=MATERIALS,
    max_floors=FLOORS,
    # A room over the lane was allowed if it harmed nobody and left height for riders (RESEARCH, "Lanes").
    # `SpanLane` says it, but with it a town took more than 60 s to grow (some 10% more), so it is left out.
    split=Split(wider_than=guess(17.0), because="Divided between two households"),
    join=JoinPlots(
        up_to=guess(25.0),
        rate="plot.merge_rate",
        because="A neighbour bought the plot left empty next door",
        joined="Two plots bought up and joined",
    ),
    because="Built again on the same plot",
)

HOME = TakePlot(
    form=COURTYARDS,
    house=HOUSE,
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
    # worth more the further it stands back from the shops (RESEARCH, "Mosques, markets and baths").
    lean={"land_value": guess(0.5), "nuisance": guess(-0.9), "privacy": guess(0.5)},
    because="A dry spot near the first houses",
)

# A dead end belongs in common to those whose doors open on it (RESEARCH, "Lanes"). Its numbers are those of
# `dead_ends.py`, which are the old ones.
DEAD_END = DeadEnd(
    weighs_as=HOME,
    because="Laid out to reach their houses, and owned by them in common",
    cuts="Cut back for a new lane",
)

LANE = CutLane(
    needs={"near.heart": guess(3.0)},
    gap=guess(21.0),
    deepest=guess(48.0),
    farthest=guess(70.0),
    shortest=guess(14.0),
    bend=guess(6.5),
    bank=guess(15.0),
    cut=guess(2.0),
    because="A way through to land behind the streets",
)

# Through streets of 3.23 to 3.5 m were measured (RESEARCH, "Lanes"); the widest grades go beyond that.
WIDEN = WidenStreet(widths=guess((2.4, 2.9, 3.5, 4.2)), because="So many passed that the street was widened")

# A plot that the plague left empty went back to open ground after 120 years (`lapse` of the old plague).
BACK = BackToField(
    because="Nobody built here, and it went back to garden",
    left="Left empty, and went back to garden",
    streets=guess(55.0),
    plots=guess(120.0),
)


def nuisance(strength: float, reach: float) -> Emission:
    """Stench, smoke and noise of work. Households weigh it by their means, and it makes land cheap."""
    return Emission(
        name="nuisance",
        measures="Stench, smoke and noise of work nearby",
        low="Clean air",
        high="Smoke and stench",
        strength=strength,
        reach=reach,
    )


def craft_house(use: str, title: str) -> BuildHouse:
    """The house of a craft: a courtyard house, whose court is the workplace."""
    return BuildHouse(
        form=CourtyardHouse(court=guess((0.17, 0.34)), wing=guess(2.5), doors=guess(3.0)),
        materials=MATERIALS,
        max_floors=FLOORS,
        use=use,
        because="Built again on the same plot, for the same work",
        when_new=f"A {use} for a new {title.lower()}",
        when_changed=f"Turned into a {use} by who moved in",
    )


# As in the river town, a margin on top of what a lane offers counts the same thing twice. The old was 0.6.
OWN_LANE_MARGIN = guess(0.0)


def tanner(site: Site) -> Craft:
    """By the water, and not beside the great mosque. In Fez they were in the middle of the town, by the river
    and by a spring; in Tunis at the edge (RESEARCH, "Tanners, dyers and water")."""
    needs = {
        "water": guess(3.0),
        # The old tanner did not weigh it, and some stood where the river floods. NW Europe has -0.2.
        "flood": guess(-0.3),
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
        # Hides are soaked and rinsed in water, so they cannot do without it.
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
    """By the water, as the tanner, and away from the tanners. In Tunis the dyers were at the edge."""
    home = TakePlot(
        form=COURTYARDS,
        house=craft_house("dye house", "Dyer"),
        needs={
            "water": guess(2.4),
            "flood": guess(-0.3),
            "nuisance": guess(-0.6),
            "near.heart": guess(2.0),
            "walk.heart": guess(-8.0),
            "steepness": guess(-7.0),
            "taste": guess(0.3),
        },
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
    """By a busy street, but away from the great mosque and the quiet lanes."""
    home = TakePlot(
        form=COURTYARDS,
        house=craft_house("smithy", "Blacksmith"),
        needs={
            # Mules pass here to be shod.
            "traffic": guess(0.9),
            "privacy": guess(-1.5),
            "density": guess(-0.4),
            # Only trades without noise, dirt or smell were allowed near the mosque in Tunis (RESEARCH).
            "congregation": guess(-1.2),
            "flood": guess(-1.1),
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


# What makes land dear: the walk to the middle, the great mosque nearby, clean air. Passers-by count little.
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

# Invented places, real words. Their meanings are in RESEARCH, "Names".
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


def culture(site: Site) -> Culture:
    at_a_crossing = site.has(CROSSING)
    c = Culture(
        name="maghreb",
        materials=MATERIALS,
        worn="Worn out and pulled down",
        land_value=LAND_VALUE,
        fields=(Privacy(),),
        maps={"land_value": "Land value", "nuisance": "Nuisance", "privacy": "Quiet"},
        words={
            "begin.title": "A few houses at the ford" if at_a_crossing else "A few houses where tracks meet",
            "begin.note": "Caravans already cross here." if at_a_crossing else "Caravans already rest here.",
        },
        town_name=TownName(
            parts=(
                ("Mashra ", "Wadi ", "Ayn ") if site.has(FLOW) else ("Ayn ",),
                ("ar-Rumman", "al-Luz", "al-Qasab", "ad-Difla", "al-Laqlaq", "as-Sarw", "al-Kharrub"),
            )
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
                because="Caravans rest here, near the ford" if at_a_crossing else "Caravans rest here",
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
                # Newcomers lay out a dead end before they settle, if a place on it beats the last free place
                # they would take by the old `bid`, 0.1.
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
            aims=(
                # The old towns had lanes cut by the ruler too, as the river town has. A second body that cuts
                # the same lanes made a town take more than 60 s, so the commune alone cuts them here.
                Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(3)),
                Aim(name="paving", project=WIDEN, when=busy_streets(WIDEN), patience=guess(2)),
                Aim(name="gardens", project=BACK, when=nobody_uses(BACK), patience=guess(8)),
            ),
        ),
    )
    islamic_town.add_to(
        c,
        site,
        form=COURTYARDS,
        great_mosque=("Congregational Mosque",),
        mosques=(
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
        hammams=(
            "Hammam of the Cypress",
            "Hammam of the Cistern",
            "Hammam of the Arch",
            "Hammam of the Potters",
        ),
        funduqs=(
            "Funduq of the Oil Sellers",
            "Funduq of the Salt Merchants",
            "Funduq of the Linen Merchants",
            "Funduq of the Muleteers",
            "Funduq of the Grain Sellers",
        ),
        # Medieval mosques in the Maghreb often faced 154 to 159, not the bearing computed today. In Marrakesh
        # one faces 103 (RESEARCH, "Mosques, markets and baths").
        facing=source(157.0, f"{RESEARCH}, Orientation"),
        great_sway=guess(6.0),
        sway=guess(20.0),
        # A survey of Fez about 1200 has one place of prayer to 114 houses, one funduq to 191, and one bath to
        # 960. With that a town this small would have no bath, so the old generator had 260, a guess.
        mosque_serves=source(115.0, f"{RESEARCH}, Mosques, markets and baths"),
        hammam_serves=guess(260.0),
        funduq_serves=source(190.0, f"{RESEARCH}, Mosques, markets and baths"),
        mosque_patience=islamic_town.patience(islamic_town.MOSQUE_CHANCE, 115.0),
        hammam_patience=islamic_town.patience(islamic_town.HAMMAM_CHANCE, 260.0),
        funduq_patience=islamic_town.patience(islamic_town.FUNDUQ_CHANCE, 190.0),
    )
    return c
