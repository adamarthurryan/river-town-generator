"""A market place is opened at the heart: the street there is widened into an open place, with new frontage
round it.

    MARKET = OpenSquare(
        because="The ruler wants rents and tolls from traders",
        title="Market place",
        form=STRIPS,
        length=(54, 72),
        width=(22, 30),
        centre_of=(TRADE,),
    )
    Aim(name="market", project=MARKET, when=at_least(households, 28) & none_stands(Market),
        given=Given(because="...", earliest=1120, spread=70), patience=50)

**Who wants what.** Whoever the pack says: in north-west Europe the ruler, who wants rents and tolls, from
the year the pack gives, while there is no market. **Among which options.** One: the street at the heart, the
square long along it and a little to one side, clear of water and of yards. **How.** Houses in the way end,
and their plots keep what is left of them, if it is half or more. Those who lived there build again. A street
is laid round the inside of the square, so that plots face it.

This is the old generator's `open_square` and `spot` (`rivertown/events.py`), with their numbers. Of `spot`
only the first case is ported, the square at the heart: the old one put a second square on another busy
street, and no pack asks for a second.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import ClassVar

import numpy as np
import shapely
from numpy.typing import NDArray
from shapely import LineString, Polygon
from shapely.geometry.polygon import orient

from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.ground.shapes import largest
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.reasons import Fact, Reason, check_facts
from townkit.model.projects import Case, Chosen, Options, Project
from townkit.model.works import SLIVER

from .arrivals import Draws
from .centres import CentreKind
from .consequences import InATown
from .kinds import Compound, Heart, Landmark, Market, Road
from .plot_form import PlotForm
from .road_net import lay


@dataclass(frozen=True, eq=False)
class Square:
    """Where a market place would be."""

    at: Place
    ground: Polygon


class OpenSquare(Project[Square]):
    """The street at the heart widened into an open place, with plots round it."""

    seldom_set: ClassVar[tuple[str, ...]] = ("aside", "water", "keeps", "takes", "piece")

    name: str = "open_square"
    quotes: ClassVar[Mapping[str, str]] = {"area": "square metres of open ground"}

    title: str
    """The name of the market: `Market place`."""
    form: PlotForm
    """That of the people. The street round the square is as far from the plots as the form says."""
    length: tuple[float, float] = param(guess((54.0, 72.0)), "m", "along the street: least and most", least=4)
    width: tuple[float, float] = param(guess((22.0, 30.0)), "m", "across it: least and most", least=4)
    aside: float = param(guess(5.0), "m", "how far it lies to one side of the street, either way", least=0)
    water: float = param(guess(8.0), "m", "how far it keeps from open water", least=0)
    keeps: float = param(
        guess(0.5),
        "share",
        "of its ground that a plot needs to go on when the square takes some",
        least=0,
        most=1,
    )
    piece: float = param(guess(110.0), "m", "how long one street round it is", least=20)
    centre_of: tuple[CentreKind, ...] = ()
    """What people come to the market for, such as to trade."""
    draws: Draws | None = None
    """How many more households come to live in the town once it is open."""
    takes: float = param(guess(1.0), "years", "to clear and lay out", least=0)
    cleared: str = "Cleared for the market place"
    """Why a house or a plot in the way ended."""
    told: str = "{name} is opened"
    note: str = "The street is widened, and the houses in the way go."
    short: str = ""
    """On the time line."""
    told_again: str = "{name} is opened again"
    """Told when one stood before."""
    note_again: str = "The old one is gone. A street at the heart is widened."

    def __post_init__(self) -> None:
        super().__post_init__()
        for name, sentence in (
            ("told", self.told),
            ("note", self.note),
            ("told_again", self.told_again),
            ("note_again", self.note_again),
        ):
            check_facts(name, sentence, ("name", *self.quotes))

    @property
    def provides(self) -> tuple[Capability, ...]:
        return self.centre_of

    def years(self, option: Square) -> float:
        return self.takes

    def facts(self, option: Square) -> Mapping[str, Fact]:
        return {"area": round(option.ground.area)}

    def options(self, case: Case) -> Options[Square]:
        square = self.lay_out(case)
        if square is None:
            return Options([], Places(np.zeros((0, 2))))
        return Options([square], Places([square.at]))

    def lay_out(self, case: Case) -> Square | None:
        """The old `open_square` at the heart. None if there is no street there, or no open ground."""
        ask = case.ask
        hearts = ask.standing(Heart)
        roads = ask.standing(Road)
        if not hearts or not roads:
            return None
        heart = hearts[0].geom
        road = min(roads, key=lambda one: one.geom.distance(heart))
        along = road.geom.project(heart)
        before, after = (np.asarray(road.geom.interpolate(along + metres).coords[0]) for metres in (-6, 6))
        if np.hypot(*(after - before)) < 1e-6:
            return None
        at = np.asarray(road.geom.interpolate(along).coords[0])
        way = (after - before) / np.hypot(*(after - before))
        across = np.array([-way[1], way[0]])
        rng = case.rng
        half_long = float(rng.uniform(*self.length)) / 2
        half_wide = float(rng.uniform(*self.width)) / 2
        aside = float(rng.choice([-1, 1])) * self.aside
        ground = ask.ground(Ground)
        compounds = [compound.geom for compound in ask.standing(Compound)]
        off = shapely.union_all(
            [shapely.buffer(ground.water_outline, self.water), *(one.buffer(0.5) for one in compounds)]
        )

        def place(aside: float) -> Polygon:
            def corner(a: float, b: float) -> NDArray[np.float64]:
                return at + way * a + across * (b + aside)

            corners = [
                corner(-half_long, -3 - aside),
                corner(-half_long * 0.5, -half_wide),
                corner(half_long * 0.6, -half_wide * 0.9),
                corner(half_long, -3 - aside),
                corner(half_long, 3 - aside),
                corner(half_long * 0.5, half_wide),
                corner(-half_long * 0.6, half_wide),
                corner(-half_long, 3 - aside),
            ]
            return largest(Polygon(corners).difference(off))

        found = place(aside)
        # It opens beside a yard, on the roomier side.
        if any(one.distance(found) < 1 for one in compounds):
            found = max(found, place(-aside), key=lambda one: one.area)
        if found.is_empty:
            return None
        return Square((float(at[0]), float(at[1])), found)

    def carry_out(self, tx: Transaction, chosen: Chosen[Square]) -> None:
        square = chosen.option
        others = [thing for kind in (Compound, Landmark) for thing in tx.ask.near(kind, square.ground, 0)]
        if any(thing.geom.intersection(square.ground).area > SLIVER for thing in others):
            tx.give_up("somebody has built there since")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        InATown(keeps=self.keeps).cut_through(tx, square.ground.buffer(0.5), Reason(f"{key}.cleared"))
        round_it = [road.id for road in self.streets_round(tx, square.ground)]
        tx.add(
            Market,
            title=self.title,
            geom=square.ground,
            centre_of=self.centre_of,
            ways=tuple(round_it),
            draws=self.draws.draw if self.draws else None,
        )
        facts: dict[str, Fact] = {"name": self.title, "area": round(square.ground.area)}
        again = "_again" if len(tx.ask.ever(Market)) > 1 else ""
        short = Reason(f"{key}.short") if self.short else None
        tx.tell(Reason(f"{key}.told{again}", facts), Reason(f"{key}.note{again}", facts), short=short)

    def streets_round(self, tx: Transaction, ground: Polygon) -> list[Road]:
        """A street round the inside of the square, so far in that plots facing it stand at its edge. The
        old one marked out places for plots round it."""
        inside = largest(ground.buffer(-self.form.setback))
        if inside.is_empty or inside.length < 20:
            return []
        ring = LineString(orient(inside).exterior.coords)
        # Two pieces at least, for a street does not close on itself.
        laid = lay(tx, ring, min(self.piece, ring.length / 2))
        for road in laid:
            tx.change(road).title = self.title
        return laid

    def sentences(self, key: str) -> dict[str, str]:
        told = {f"{key}.told": self.told, f"{key}.note": self.note, f"{key}.cleared": self.cleared}
        told |= {f"{key}.told_again": self.told_again, f"{key}.note_again": self.note_again}
        short = {f"{key}.short": self.short} if self.short else {}
        return super().sentences(key) | told | short
