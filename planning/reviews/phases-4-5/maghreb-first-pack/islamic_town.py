"""The institutions of an Islamic town: one mosque for the Friday prayer, mosques for the quarters,
bathhouses, and inns with warehouses (funduqs).

There was no single type of "Islamic town" (ideas/research/medina-research.md, "One model, or many towns?"):
this holds only four kinds of building, and what each looks for in a place. A culture that uses it says what
depends on the region: how many households each of the last three serves, which way mosques face, and the
names. It must have the material brick, and the field `privacy`. The buildings are drawn after those of the
Maghreb, such as the minaret in a corner of the court.

The numbers are those of the old generator, `scenarios/traditions/islamic-town.toml`, which names no source
for what a building looks for, so these are guesses.
"""

from townkit.author import (
    FAITH,
    TRADE,
    Aim,
    Body,
    Buys,
    CentreKind,
    CompoundBuilding,
    Culture,
    Emission,
    FoundCompound,
    Site,
    Strips,
    guess,
    unserved,
)


def emission(name: str, measures: str, low: str, high: str, reach: float) -> Emission:
    return Emission(name=name, measures=measures, low=low, high=high, strength=guess(1.0), reach=reach)


CONGREGATION = emission(
    "congregation", "The congregational mosque nearby", "Far from it", "By the great mosque", guess(90.0)
)
"""Booksellers and perfumers seek it; noisy and smelly trades keep away; it makes land dear."""
SANCTITY = emission("sanctity", "Mosques nearby", "No mosque near", "By a mosque", guess(70.0))
BATHING = emission("bathing", "Bathhouses nearby", "No bathhouse near", "By a bathhouse", guess(120.0))
LODGING = emission("lodging", "Funduqs nearby", "No funduq near", "By a funduq", guess(60.0))

# The prayer hall lies across the bearing it faces, with a court behind it and a minaret in its corner.
GREAT_MOSQUE_HALL = CompoundBuilding(
    use="mosque",
    material="brick",
    parts=((8, 0, 16, 32), (-8, 14.25, 17, 3.5), (-8, -14.25, 17, 3.5), (-15, 0, 3.5, 32), (-15, 13.5, 6, 6)),
)
MOSQUE_HALL = CompoundBuilding(
    use="mosque",
    material="brick",
    parts=(
        (2.5, 0, 6, 12),
        (-3.5, 4.75, 6.5, 2.5),
        (-3.5, -4.75, 6.5, 2.5),
        (-6, 0, 2, 12),
        (-6, 4.5, 3.5, 3.5),
    ),
)
BATHHOUSE = CompoundBuilding(
    use="bathhouse", material="brick", parts=((-5, 0, 7, 9), (1, 0, 6, 7), (6, 0, 5, 9))
)
FUNDUQ = CompoundBuilding(
    use="funduq",
    material="brick",
    floors=3,
    parts=((0, 7.5, 20, 5), (0, -7.5, 20, 5), (7.5, 0, 5, 20), (-7.5, 0, 5, 20)),
)


CONGREGATIONAL = CentreKind(name="centre.congregation", meaning="the mosque for the Friday prayer")
"""Without a kind of its own, a neighbourhood mosque that came first served the town, and none was founded.
With FAITH as well, one was still not founded in some towns, so it has this kind alone."""
BATHS = CentreKind(name="centre.baths", meaning="a bathhouse")
"""The vocabulary has no kind for a bathhouse, and a founding needs one to know who is unserved."""

# The old chance of a founding in a turn of 5 years, for each household unserved.
MOSQUE_CHANCE = 0.0012
HAMMAM_CHANCE = 0.0006
FUNDUQ_CHANCE = 0.0008
GREAT_MOSQUE_CHANCE = 0.004


def patience(chance: float, serves: float) -> float:
    """Years that `serves` unserved households wait for a founding, by the old `chance`:
    5 / (chance x serves). Twice as many wait half that. Give it plain numbers; what it gives is a guess."""
    return guess(5 / (chance * serves))


def add_to(
    c: Culture,
    site: Site,
    *,
    form: Strips,
    great_mosque: tuple[str, ...],
    mosques: tuple[str, ...],
    hammams: tuple[str, ...],
    funduqs: tuple[str, ...],
    facing: float,
    great_sway: float,
    sway: float,
    mosque_serves: float,
    hammam_serves: float,
    funduq_serves: float,
    mosque_patience: float,
    hammam_patience: float,
    funduq_patience: float,
) -> None:
    """Puts in the bodies that found the four kinds of building. `form` is the people's plot form, the names
    are lists to draw from, `facing` is the bearing mosques face (90 to the east), and each `serves` is how
    many households one serves, with the years that so many unserved wait for one (`patience`)."""
    great = FoundCompound(
        because="The whole town needs one place for the Friday prayer",
        title="Congregational Mosque",
        names=great_mosque,
        form=form,
        buildings=(GREAT_MOSQUE_HALL,),
        ground="paved",
        buys=Buys(
            because="Bought and cleared for the congregational mosque", most=guess(12), price=guess(0.12)
        ),
        centre_of=(CONGREGATIONAL,),
        emits=(CONGREGATION, SANCTITY),
        facing=facing,
        sway=great_sway,
        scale=guess((0.8, 1.05)),
        needs={
            "near.heart": guess(4.0),
            "walk.heart": guess(-10.0),
            "traffic": guess(0.3),
            "privacy": guess(-1.5),
            "steepness": guess(-9.0),
            "flood": guess(-2.0),
            "taste": guess(0.2),
        },
        told="The congregational mosque is founded",
        note="{name}. Plots bought and cleared to make room: {plots}.",
        short="Mosque",
    )
    mosque = FoundCompound(
        because="The daily prayers need a place close to home",
        title="Mosque",
        names=mosques,
        form=form,
        buildings=(MOSQUE_HALL,),
        ground="paved",
        buys=Buys(because="Given or bought for a neighbourhood mosque", most=guess(4), price=guess(0.3)),
        centre_of=(FAITH,),
        emits=(SANCTITY,),
        facing=facing,
        sway=sway,
        scale=guess((0.85, 1.15)),
        needs={
            "near.heart": guess(1.6),
            "walk.heart": guess(-8.0),
            "density": guess(2.0),
            "sanctity": guess(-4.0),
            "steepness": guess(-7.0),
            "flood": guess(-1.5),
            "taste": guess(0.4),
        },
        told="A neighbourhood mosque is built",
        told_again="Another neighbourhood mosque is built",
    )
    hammam = FoundCompound(
        because="Built to serve the quarter, and to pay for a mosque with its takings",
        title="Hammam",
        names=hammams,
        form=form,
        buildings=(BATHHOUSE,),
        ground="paved",
        buys=Buys(because="Bought and cleared for a bathhouse", most=guess(4), price=guess(0.25)),
        centre_of=(BATHS,),
        emits=(BATHING,),
        scale=guess((0.9, 1.1)),
        needs={
            "near.heart": guess(2.0),
            "walk.heart": guess(-8.0),
            "density": guess(1.0),
            "water": guess(0.8),
            "bathing": guess(-4.0),
            "steepness": guess(-7.0),
            "taste": guess(0.3),
        },
        told="A bathhouse opens",
        told_again="Another bathhouse opens",
        short="Baths",
    )
    funduq = FoundCompound(
        because="Merchants from outside need rooms, and a safe court for goods and animals",
        title="Funduq",
        names=funduqs,
        form=form,
        buildings=(FUNDUQ,),
        ground="paved",
        buys=Buys(because="Bought and cleared for a funduq", most=guess(6), price=guess(0.25)),
        centre_of=(TRADE,),
        emits=(LODGING,),
        scale=guess((0.85, 1.1)),
        needs={
            "near.heart": guess(2.4),
            "walk.heart": guess(-8.0),
            "traffic": guess(0.9),
            "privacy": guess(-2.0),
            "lodging": guess(-2.0),
            "steepness": guess(-9.0),
            "flood": guess(-1.0),
            "taste": guess(0.3),
        },
        told="A funduq opens",
        told_again="Another funduq opens",
        short="Funduq",
    )
    c.add(
        Body(
            name="townspeople",
            title="the ruler and the townspeople",
            # One for the town, whichever culture uses this.
            aims=(
                Aim(
                    name="friday_prayer",
                    project=great,
                    when=unserved(great, serves=guess(100000.0)),
                    patience=patience(GREAT_MOSQUE_CHANCE, 100000.0),
                ),
            ),
        ),
        Body(
            name="quarter",
            title="the people of the quarter",
            aims=(
                Aim(
                    name="daily_prayer",
                    project=mosque,
                    when=unserved(mosque, serves=mosque_serves),
                    patience=mosque_patience,
                ),
            ),
        ),
        Body(
            name="endowment",
            title="an endowment",
            aims=(
                Aim(
                    name="baths",
                    project=hammam,
                    when=unserved(hammam, serves=hammam_serves),
                    patience=hammam_patience,
                ),
                Aim(
                    name="lodging",
                    project=funduq,
                    when=unserved(funduq, serves=funduq_serves),
                    patience=funduq_patience,
                ),
            ),
        ),
    )
