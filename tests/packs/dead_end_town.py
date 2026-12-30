"""A small town of courtyard houses and dead ends, to try the first logic of one culture (task 4.8).

It is not the Maghreb pack, which comes in task 4.9: only what the dead ends need, with the old numbers of
`scenarios/cultures/maghreb.toml` and the guesses that the old file had. Households weigh the field `privacy`,
and lay out dead ends (`packs/cultures/maghreb/dead_ends.py`); the commune cuts lanes through, as in the river
town, by the old lanes of the Maghreb. It grows on the green river valley, in cells of 4 m as the old medina.

    python -m townkit try tests/packs/dead_end_town.py --seeds 1-3
"""

from packs.cultures.maghreb.dead_ends import DeadEnd, Privacy
from packs.sites import river
from townkit.author import (
    Aim,
    Arrivals,
    Body,
    BuildHouse,
    Context,
    CourtyardHouse,
    Courtyards,
    Culture,
    CutLane,
    FindHeart,
    Growth,
    Households,
    MapSize,
    Material,
    Scenario,
    Site,
    TakePlot,
    Wayfarers,
    WearRoad,
    WidenStreet,
    busy_streets,
    few_free_places,
    guess,
)

EARTH = Material(name="rammed earth", lasts=guess((80, 210)))

COURTYARDS = Courtyards(
    width=guess((8.5, 13.5)),
    depth=guess((9.0, 14.0)),
    fill=guess(6.0),
    # Through streets were at least 7 cubits wide, 3.2 to 3.5 m (ideas/research/medina-research.md).
    setback=guess(2.2),
    keep=guess(2.0),
)

HOME = TakePlot(
    form=COURTYARDS,
    house=BuildHouse(
        form=CourtyardHouse(court=guess((0.17, 0.34)), wing=guess(2.5), doors=guess(3.0)),
        materials=(EARTH,),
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
    because="A dry spot near the first houses",
)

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

WIDEN = WidenStreet(widths=guess((2.4, 2.9, 3.5, 4.2)), because="So many passed that the street was widened")


def culture(site: Site) -> Culture:
    c = Culture(name="dead_end_trial", materials=(EARTH,), fields=(Privacy(),))
    c.add(
        Wayfarers(
            name="travellers",
            title="travellers",
            nearby=("Sefrou", "Meknes", "Taza", "Sale", "Ouezzane", "Azrou", "Ifrane", "Tiflet", "Khemisset"),
            way=WearRoad(because="The easiest way between places further off"),
            halt=FindHeart(because="Caravans already rest here", needs={"flood": guess(-2.0)}),
        ),
        Households(
            name="household",
            title="household",
            home=HOME,
            few_rich=guess(2.2),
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
            aims=(
                Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=guess(3)),
                Aim(name="paving", project=WIDEN, when=busy_streets(WIDEN), patience=guess(2)),
            ),
        ),
    )
    return c


context = Context(
    name="dead_end_years",
    conditions=(Growth(most=guess((170, 390)), middle=guess(1090), width=guess(85)),),
    shocks=(Arrivals(title="people looking for a living", because="They came to find a living"),),
)

scenario = Scenario(
    name="Dead ends",
    site=river.green_valley(),
    size=MapSize(width=1100, height=800, cell=4),
    context=context,
    peoples=(culture,),
    first=900,
    last=1250,
    turn=5,
)
