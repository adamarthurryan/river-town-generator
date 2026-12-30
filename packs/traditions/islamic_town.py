"""Mosques, bathhouses and funduqs, for any Islamic town.

The institutions of an Islamic town: one mosque for the Friday prayer, mosques for the quarters, bathhouses,
and inns with warehouses (funduqs).

    islamic_town.add_to(c, site, form=COURTYARDS, facing=guess(157), ...)

There was no single type of "Islamic town" (`ideas/research/medina-research.md`, "One model, or many
towns?"). This holds only four kinds of building, and what each looks for in a place. A culture that uses it
says what depends on the region: how many households each of the last three serves, which way mosques face,
and the names. It must build with a material called `brick`. The buildings are drawn after those of the
Maghreb, such as the minaret in a corner of the court.

The numbers are the old generator's, `scenarios/traditions/islamic-town.toml`. It named no source for them,
so all are guesses. Its chance in a turn of five years, for each household unserved, is a patience here:
5 / (chance x serves) years, as for the church of north-west Europe, with the `serves` of the Maghreb. It is
how long a body waits when a whole centre's worth of households is unserved, and longer if fewer are.

A place where many pass is weighed against by `privacy`, if the culture has that field. The tradition does
not bring it.
"""

from townkit.author import (
    FAITH,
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

FRIDAY = CentreKind("centre.friday", "a mosque for the Friday prayer of the whole town")
BATHS = CentreKind("centre.baths", "a bathhouse")
INN = CentreKind("centre.inn", "an inn for merchants and their goods")

CONGREGATION = Emission(
    name="congregation",
    measures="The congregational mosque nearby, in a straight line",
    low="Far from it",
    high="By it",
    strength=guess(1.0),
    reach=guess(90.0),
)
"""Shops of books and scent seek it, noisy and foul crafts keep from it."""

SANCTITY = Emission(
    name="sanctity",
    measures="Mosques nearby, in a straight line",
    low="No mosque near",
    high="By a mosque",
    strength=guess(1.0),
    reach=guess(70.0),
)
"""The neighbourhood mosque keeps away from those there are by it."""

BATHING = Emission(
    name="bathing",
    measures="Bathhouses nearby, in a straight line",
    low="No bathhouse near",
    high="By a bathhouse",
    strength=guess(1.0),
    reach=guess(120.0),
)

LODGING = Emission(
    name="lodging",
    measures="Funduqs nearby, in a straight line",
    low="No funduq near",
    high="By a funduq",
    strength=guess(1.0),
    reach=guess(60.0),
)


def add_to(
    c: Culture,
    site: Site,
    *,
    form: Strips,
    facing: float,
    great_sway: float,
    sway: float,
    mosque_serves: float,
    bath_serves: float,
    inn_serves: float,
    great_names: tuple[str, ...],
    mosque_names: tuple[str, ...],
    bath_names: tuple[str, ...],
    inn_names: tuple[str, ...],
) -> None:
    """The four kinds of building, each founded by a body of its own. `form` is the culture's plot form,
    `facing` the bearing of mosques, and the rest how many households each serves and what each is called."""
    quiet = any(field.name == "privacy" for field in c.fields)

    def among_people(weight: float) -> dict[str, float]:
        return {"privacy": weight} if quiet else {}

    great_mosque = FoundCompound(
        name="great_mosque",
        because="The whole town needs one place for the Friday prayer",
        title="Congregational mosque",
        names=great_names,
        form=form,
        ground="paved",
        # The prayer hall lies across the bearing it faces, with a court behind it and a minaret in a corner.
        buildings=(
            CompoundBuilding(
                use="mosque",
                material="brick",
                parts=(
                    (8, 0, 16, 32),
                    (-8, 14.25, 17, 3.5),
                    (-8, -14.25, 17, 3.5),
                    (-15, 0, 3.5, 32),
                    (-15, 13.5, 6, 6),
                ),
            ),
        ),
        buys=Buys(
            because="Bought and cleared for the congregational mosque", most=guess(12), price=guess(0.12)
        ),
        centre_of=(FRIDAY, FAITH),
        emits=(CONGREGATION, SANCTITY),
        facing=facing,
        sway=great_sway,
        scale=guess((0.8, 1.05)),
        needs={
            "near.heart": guess(4.0),
            "walk.heart": guess(-10.0),
            "traffic": guess(0.3),
            **among_people(guess(-1.5)),
            "steepness": guess(-9.0),
            "flood": guess(-2.0),
            "taste": guess(0.2),
        },
        told="The congregational mosque is founded",
        short="Mosque",
    )
    mosque = FoundCompound(
        name="mosque",
        because="The daily prayers need a place close to home",
        title="Mosque",
        names=mosque_names,
        form=form,
        ground="paved",
        buildings=(
            CompoundBuilding(
                use="mosque",
                material="brick",
                parts=(
                    (2.5, 0, 6, 12),
                    (-3.5, 4.75, 6.5, 2.5),
                    (-3.5, -4.75, 6.5, 2.5),
                    (-6, 0, 2, 12),
                    (-6, 4.5, 3.5, 3.5),
                ),
            ),
        ),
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
        name="hammam",
        because="Built to serve the quarter, and to pay for a mosque with its takings",
        title="Bathhouse",
        names=bath_names,
        form=form,
        ground="paved",
        buildings=(
            CompoundBuilding(
                use="bathhouse", material="brick", parts=((-5, 0, 7, 9), (1, 0, 6, 7), (6, 0, 5, 9))
            ),
        ),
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
        name="funduq",
        because="Merchants from outside need rooms, and a safe court for goods and animals",
        title="Funduq",
        names=inn_names,
        form=form,
        ground="paved",
        buildings=(
            CompoundBuilding(
                use="funduq",
                material="brick",
                floors=3,
                parts=((0, 7.5, 20, 5), (0, -7.5, 20, 5), (7.5, 0, 5, 20), (-7.5, 0, 5, 20)),
            ),
        ),
        buys=Buys(because="Bought and cleared for a funduq", most=guess(6), price=guess(0.25)),
        centre_of=(INN,),
        emits=(LODGING,),
        scale=guess((0.85, 1.1)),
        needs={
            "near.heart": guess(2.4),
            "walk.heart": guess(-8.0),
            "traffic": guess(0.9),
            **among_people(guess(-2.0)),
            "lodging": guess(-2.0),
            "steepness": guess(-9.0),
            "flood": guess(-1.0),
            "taste": guess(0.3),
        },
        told="A funduq opens",
        told_again="Another funduq opens",
        short="Funduq",
    )

    # One for the whole town, whichever culture uses this: so many that it serves, and a walk beyond the map.
    # The old chance was 0.004 for each household in a turn: 5 / (0.004 x 100000) years.
    town_serves = guess(100000.0)
    c.add(
        Body(
            name="townspeople",
            title="the ruler and the townspeople",
            aims=(
                Aim(
                    name="friday_prayer",
                    project=great_mosque,
                    when=unserved(great_mosque, serves=town_serves, reach=guess(5000.0)),
                    patience=guess(0.0125),
                ),
            ),
        ),
        Body(
            name="quarter",
            title="the people of the quarter",
            aims=(
                Aim(
                    name="prayer",
                    project=mosque,
                    when=unserved(mosque, serves=mosque_serves),
                    patience=guess(36.0),  # 5 / (0.0012 x 115),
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
                    when=unserved(hammam, serves=bath_serves),
                    patience=guess(32.0),  # 5 / (0.0006 x 260),
                ),
                Aim(
                    name="lodging",
                    project=funduq,
                    when=unserved(funduq, serves=inn_serves),
                    patience=guess(33.0),  # 5 / (0.0008 x 190),
                ),
            ),
        ),
    )
