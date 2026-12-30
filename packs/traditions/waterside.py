"""People who live by the sea, in any culture: merchants, fishers and shipwrights, and what each looks for.

    crafts = waterside.crafts(form=STRIPS, way_margin=OWN_LANE_MARGIN, merchant=Named(...), ...)

A culture that uses it says, for each, what they are called, the house they build, why they come and what
share of the households they are (`Named`). It needs a site with a landing: `site.has(LANDING)`.

The numbers are the old generator's, `scenarios/traditions/waterside.toml`. It named no source for them, so
all are guesses. What is known of real harbours is in `ideas/research/harbour-research.md`: merchants of Lynn
had their own quays, and fishers lived at the edge, by the beach where nets were dried. Where shipwrights
worked was not found.
"""

from typing import NamedTuple

from townkit.author import BuildHouse, Buys, Craft, CutLane, Strips, TakePlot, guess


class Named(NamedTuple):
    """What a culture says of one of them."""

    title: str
    """As a reader sees it: `Merchant`."""
    house: BuildHouse
    """Their house, with what they need in the yard, such as a warehouse."""
    because: str
    """Why they come to a place."""
    share: float
    """Of all households."""


def crafts(
    *, form: Strips, way_margin: float, merchant: Named, fisher: Named, shipwright: Named
) -> tuple[Craft, Craft, Craft]:
    """The three, with what the culture says of each. `way_margin` is that of the culture's own crafts."""
    return (
        craft(
            "merchant",
            merchant,
            form,
            {
                "landing": guess(3.6),
                "water": guess(0.2),
                "near.heart": guess(1.5),
                "walk.heart": guess(-14.0),
                "traffic": guess(0.2),
                "steepness": guess(-9.0),
                "flood": guess(-0.2),
                "nuisance": guess(-0.8),
                "taste": guess(0.3),
            },
            stays=guess(1.5),
            buys=Buys(because="Sold to a merchant, who wanted to be near the landing", price=guess(0.8)),
        ),
        craft(
            "fisher",
            fisher,
            form,
            {
                # Boats are pulled up on the open shore, but not where the ships lie.
                "water": guess(2.6),
                "landing": guess(-1.4),
                "density": guess(-0.6),
                "walk.heart": guess(-11.0),
                "steepness": guess(-9.0),
                "flood": guess(0.0),
                "land_value": guess(-0.6),
                "taste": guess(0.3),
            },
            stays=guess(1.2),
            way_margin=way_margin,
        ),
        craft(
            "shipwright",
            shipwright,
            form,
            {
                "water": guess(2.8),
                "landing": guess(-0.4),
                # Long timbers need room.
                "density": guess(-1.2),
                "walk.heart": guess(-11.0),
                "steepness": guess(-9.0),
                "flood": guess(0.0),
                "taste": guess(0.3),
            },
            stays=guess(1.2),
            way_margin=way_margin,
        ),
    )


def craft(
    name: str,
    named: Named,
    form: Strips,
    needs: dict[str, float],
    *,
    stays: float,
    buys: Buys | None = None,
    way_margin: float | None = None,
) -> Craft:
    """One of them. With a `way_margin` they cut a lane of their own to ground that suits them, as the old
    `lane` of the fisher and the shipwright."""
    home = TakePlot(
        form=form,
        house=named.house,
        needs=needs,
        buys=buys,
        because=named.because,
    )
    if way_margin is None:
        return Craft(name=name, title=named.title, home=home, share=named.share, stays=stays)
    return Craft(
        name=name,
        title=named.title,
        home=home,
        share=named.share,
        stays=stays,
        way=CutLane(weighs_as=home, because=f"A way to ground that suits a {named.title.lower()}"),
        way_margin=way_margin,
    )
