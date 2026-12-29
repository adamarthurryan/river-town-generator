"""Small shops: rows of them along a busy street or round a yard, and the trades that bid for each.

    SHOP_TRADES = (
        ShopTrade(name="cloth_seller", use="cloth shop", share=0.27, because="...", needs={"traffic": 0.4}),
        ShopTrade(name="shoemaker", use="shoe shop", share=0.25, because="...", needs={"traffic": 0.6}),
    )
    SUQ = ShopStreet(because="Rents from shops pay for the mosque", title="Suq", form=STRIPS, reach=105)
    LET = LetShops(because="The shop goes to who bids most", trades=SHOP_TRADES, materials=MATERIALS)
    Body(name="endowment", title="the endowment", aims=(
        Aim(name="suq", project=SUQ, when=at_least(households, 60) & none_stands(Market), patience=62),
        Aim(name="letting", project=LET, when=empty_shops(LET), patience=0.5),
    ))

**Who wants what.** Whoever lays out shops lets them, and wants to while one stands empty. **Among which
options.** Each empty shop, with each trade: what that trade bids for it is its score on its own needs, with
a little chance. **How.** The highest bid of a trade that has fewer than its share of the shops gets it; once
every trade has its share, the highest bid of any. The shop is built for that trade, by whoever lets it.

**Where shops come from.** `ShopStreet` lines the busy streets near the heart with them, in the front rooms
of the houses there, and that row is a market. A compound may have them round the inside of its yard
(`FoundCompound(shops=Booths(...))`). Each place for a shop is a `Stall` on what holds it. A shop wears out
as a house does, and is let again.

This is the old generator's `market_street`, `booths`, `cell`, `hold` and `let`, with their numbers. The old
data had shops only in the Maghreb: the north-west European town has none.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from functools import cached_property
from types import MappingProxyType
from typing import Any, ClassVar

import numpy as np
import shapely
from numpy.typing import NDArray
from shapely import LineString, Polygon
from shapely.geometry.base import BaseGeometry
from shapely.geometry.polygon import orient
from shapely.ops import substring

from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers
from townkit.ground.shapes import largest
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Fact, Measured, Reason, check_facts
from townkit.kernel.records import Record
from townkit.kernel.store import stands_in
from townkit.kernel.views import View
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.fields import Weights
from townkit.model.outlook import Scores
from townkit.model.projects import Case, Chosen, Column, Options, Project
from townkit.model.works import SLIVER

from .arrivals import Draws
from .centres import HEART, CentreKind
from .consequences import InATown
from .kinds import Building, Compound, Landmark, Market, Road, Stall
from .materials import Material, chances, choose
from .plot_form import PlotForm
from .take_plot import steps_out
from .walking import ON_FOOT, Walking

# ---- Where a shop can be


HOLDERS: tuple[type[Landmark | Compound], ...] = (Landmark, Compound)
"""What may hold stalls."""


def is_empty(ask: Ask, stall: Stall) -> bool:
    return stall.shop is None or not stands_in(ask.find(Building, stall.shop), ask.year)


class Booths(Parameters):
    """Small shops in rows round the inside of a yard. They open on its middle, and leave its buildings and
    the way in from the street free."""

    seldom_set: ClassVar[tuple[str, ...]] = ("front", "depth")

    front: tuple[float, float] = param((2.4, 3.6), "m", "of each along its row: least and most", least=0.5)
    depth: tuple[float, float] = param(
        (2.6, 3.4), "m", "of each, back from its door: least and most", least=0.5
    )

    def lay_out(
        self,
        ground: Polygon,
        buildings: Sequence[Polygon],
        way_in: LineString,
        street: int,
        rng: np.random.Generator,
    ) -> tuple[Stall, ...]:
        """The old `booths`: round the edge, a shop wherever it fits with room to stand in front of it."""
        room = largest(ground.buffer(-0.2))
        if room.is_empty:
            return ()
        ring = orient(room).exterior
        room = room.buffer(0.1)
        solid = shapely.union_all([*(one.buffer(1.5) for one in buildings), way_in.buffer(2)])
        found: list[Stall] = []
        taken: list[tuple[Polygon, Polygon]] = []
        along = 0.0
        while (wide := float(rng.uniform(*self.front))) + along < ring.length:
            start, end = point_on(ring, along), point_on(ring, along + wide - 0.15)
            deep = float(rng.uniform(*self.depth))
            inward = left_of(end - start)
            shop = Polygon([start, end, end + inward * deep, start + inward * deep])
            free = Polygon([start, end, end + inward * (deep + 1.5), start + inward * (deep + 1.5)])
            if (
                not shop.is_valid
                or not room.contains(shop)
                or shop.intersects(solid)
                or any(shop.intersection(y).area + free.intersection(x).area > 0.05 for x, y in taken)
            ):
                along += 0.5
                continue
            along += wide
            taken.append((shop, free))
            door = (start + end) / 2 + inward * deep
            found.append(Stall(shop, (float(door[0]), float(door[1])), street))
        return tuple(found)


def point_on(line: LineString, metres: float) -> NDArray[np.float64]:
    return np.asarray(line.interpolate(max(0.0, min(metres, line.length))).coords[0], float)


def left_of(along: NDArray[np.float64]) -> NDArray[np.float64]:
    """One metre to the left of a way along, as seen on the map: into a ring that goes round anticlockwise."""
    unit = along / max(float(np.hypot(*along)), 1e-6)
    return np.array([-unit[1], unit[0]])


# ---- A row of shops along the busy streets near the heart


@dataclass(frozen=True, eq=False)
class Row:
    """Where the shops of a market street would be, and the ground of the market."""

    stalls: tuple[Stall, ...]
    ground: Polygon


class ShopStreet(Project[Row]):
    """The busier streets within a walk of the heart are lined with small shops on both sides. They take the
    front rooms of the houses there, and leave doors free. The row is a market, which may be a centre."""

    seldom_set: ClassVar[tuple[str, ...]] = ("busy", "shortest", "fewest", "keeps", "takes")

    name: str = "shop_street"
    quotes: ClassVar[Mapping[str, str]] = {"shops": "how many small shops there are"}

    title: str
    """The name of the market: `Suq`."""
    form: PlotForm
    """That of the people. Shops stand as far from the street as its plots."""
    reach: float = param(guess(105.0), "m", "on foot from the heart, along streets, where shops are", least=1)
    front: tuple[float, float] = param(guess((2.4, 3.6)), "m", "of each shop along the street", least=0.5)
    depth: tuple[float, float] = param(guess((2.6, 3.4)), "m", "of each shop, back from it", least=0.5)
    busy: float = param(guess(4.0), "passers", "a street with more, or with travellers, is busy", least=0)
    shortest: float = param(guess(60.0), "m", "of busy street in all, without which there is no row", least=0)
    fewest: int = param(6, "count", "shops, without which there is no row", least=1)
    keeps: float = param(
        guess(0.5),
        "share",
        "of its ground that a plot needs to go on when shops take its front",
        least=0,
        most=1,
    )
    centre_of: tuple[CentreKind, ...] = ()
    """What people come to the market for, such as to trade."""
    draws: Draws | None = None
    """How many more households come to live in the town once it is laid out."""
    walking: Walking = ON_FOOT
    takes: float = param(guess(2.0), "years", "to lay out", least=0)
    cleared: str = "Front rooms taken for shops"
    """Why a house or a plot in the way ended."""
    told: str = "{name} is laid out"
    note: str = "{shops} small shops line the street."
    short: str = ""
    """On the time line."""

    def __post_init__(self) -> None:
        super().__post_init__()
        for name, sentence in (("told", self.told), ("note", self.note)):
            check_facts(name, sentence, ("name", *self.quotes))

    @property
    def provides(self) -> tuple[Capability, ...]:
        return self.centre_of

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.walking.ways_to(HEART), self.walking.traffic)

    def years(self, option: Row) -> float:
        return self.takes

    def facts(self, option: Row) -> Mapping[str, Fact]:
        return {"shops": len(option.stalls)}

    def options(self, case: Case) -> Options[Row]:
        row = self.lay_out(case)
        return Options([] if row is None else [row])

    def lay_out(self, case: Case) -> Row | None:
        """The old `market_street`. None if there is no busy street near the heart, or no room."""
        ask = case.ask
        ground = ask.ground(Ground)
        walk = case.outlook.view(self.walking.ways_to(HEART)).distance
        flow = case.outlook.view(self.walking.traffic).flow
        others = [market.geom for market in ask.standing(Market)]
        lines: list[tuple[LineString, Road]] = []
        for road in ask.standing(Road):
            if road.closed or not (road.through or flow.get(road.id, 0.0) > self.busy):
                continue
            lines += [(piece, road) for piece in self.near_the_heart(road.geom, ground, walk, others)]
        if sum(line.length for line, _ in lines) < self.shortest:
            return None
        back = self.form.setback
        solid = self.what_stays(ask, back)
        doors = [shapely.Point(house.door) for house in ask.standing(Building) if house.door]
        rng = case.rng
        stalls: list[Stall] = []
        for line, road in lines:
            for side in (1, -1):
                stalls += self.along(line, road.id, side, back, solid, doors, stalls, rng)
        band = [line.buffer(back, cap_style="flat") for line, _ in lines]
        way = (
            shapely.union_all([*band, *(stall.outline.buffer(0.4) for stall in stalls)])
            .buffer(0.6)
            .buffer(-0.6)
        )
        kept = [compound.geom for compound in ask.standing(Compound)] + others
        way = largest(way.difference(shapely.union_all(kept)) if kept else way)
        # Only shops on the one market street, and not on a piece cut off from it.
        stalls = [stall for stall in stalls if stall.outline.difference(way).area < 0.3]
        if len(stalls) < self.fewest or way.is_empty:
            return None
        return Row(tuple(stalls), way)

    def near_the_heart(
        self, line: LineString, ground: Ground, walk: Numbers, others: Sequence[Polygon]
    ) -> list[LineString]:
        """The stretches of a street within `reach` of the heart, and not by another market."""
        steps = np.arange(0, line.length + 1, 2.0)
        points = [line.interpolate(float(step)) for step in steps]
        cells = ground.cells_at([point.coords[0] for point in points])
        near = (walk[cells] <= self.reach) & np.array(
            [all(other.distance(point) > 8 for other in others) for point in points], bool
        )
        found: list[LineString] = []
        first = 0
        while first < len(steps):
            last = first
            while last < len(steps) and near[last]:
                last += 1
            piece = substring(line, float(steps[first]), float(steps[last - 1])) if last - first > 4 else None
            if isinstance(piece, LineString):
                found.append(piece)
            first = last + 1
        return found

    def what_stays(self, ask: Ask, back: float) -> BaseGeometry:
        """Water, the streets, compounds and halls and other markets: no shop stands on them."""
        ground = ask.ground(Ground)
        found: list[BaseGeometry] = [shapely.buffer(ground.water_outline, 4.0)]
        found += [road.geom.buffer(back - 0.15) for road in ask.standing(Road)]
        found += [compound.geom.buffer(0.1) for compound in ask.standing(Compound)]
        found += [landmark.geom.buffer(2.0) for landmark in ask.standing(Landmark)]
        return shapely.union_all(found)

    def along(
        self,
        line: LineString,
        street: int,
        side: int,
        back: float,
        solid: BaseGeometry,
        doors: Sequence[shapely.Point],
        before: Sequence[Stall],
        rng: np.random.Generator,
    ) -> list[Stall]:
        """Shops on one side of a stretch of street, one after the other, where each fits."""
        found: list[Stall] = []
        along = float(rng.uniform(0.5, 2.0))
        while (wide := float(rng.uniform(*self.front))) + along < line.length:
            start, end = point_on(line, along), point_on(line, along + wide)
            across = left_of(end - start) * side
            first, last = start + across * back, point_on(line, along + wide - 0.15) + across * back
            deep = float(rng.uniform(*self.depth))
            shop = Polygon([first, last, last + across * deep, first + across * deep])
            along += wide
            near = [*before, *found][-90:]
            if (
                not shop.is_valid
                or shop.intersection(solid).area > 0.3
                or any(shop.distance(door) < 0.9 for door in doors)
                or any(shop.intersection(other.outline).area > 0.2 for other in near)
            ):
                continue
            shop = largest(shop.difference(solid))
            if shop.is_empty:
                continue
            middle = (first + last) / 2
            found.append(Stall(shop, (float(middle[0]), float(middle[1])), street))
        return found

    def carry_out(self, tx: Transaction, chosen: Chosen[Row]) -> None:
        row = chosen.option
        others = [thing for kind in (Compound, Landmark) for thing in tx.ask.near(kind, row.ground, 0)]
        if any(thing.geom.intersection(row.ground).area > SLIVER for thing in others):
            tx.give_up("somebody has built there since")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        rule = InATown(keeps=self.keeps)
        rule.cut_through(
            tx,
            shapely.union_all([stall.outline.buffer(0.1) for stall in row.stalls]),
            Reason(f"{key}.cleared"),
        )
        tx.add(
            Market,
            title=self.title,
            geom=row.ground,
            centre_of=self.centre_of,
            stalls=row.stalls,
            draws=self.draws.draw if self.draws else None,
        )
        facts: dict[str, Fact] = {"name": self.title, "shops": len(row.stalls)}
        short = Reason(f"{key}.short") if self.short else None
        tx.tell(Reason(f"{key}.told", facts), Reason(f"{key}.note", facts), short=short)

    def sentences(self, key: str) -> dict[str, str]:
        told = {f"{key}.told": self.told, f"{key}.note": self.note, f"{key}.cleared": self.cleared}
        short = {f"{key}.short": self.short} if self.short else {}
        return super().sentences(key) | told | short


# ---- The trades that bid for a shop, and who lets it


class ShopTrade(Parameters):
    """A trade that rents small shops: as many as its share of them, where its needs are best met."""

    name: str
    """What the saved file calls it: `cloth_seller`."""
    use: str
    """What its shop is: `cloth shop`."""
    because: str
    """Why it is here, for each of its shops."""
    share: float = param(0.0, "share", "of all the shops that it wants", least=0, most=1)
    needs: Mapping[str, float] = field(default_factory=dict[str, float])
    """The weight of each field, as for a project."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.name.strip() or not self.because.strip():
            raise ValueError("a shop trade needs a name and a sentence in `because`")

    @cached_property
    def weights(self) -> Weights:
        return Weights(f"the shop trade '{self.name}'", self.needs)


@dataclass(frozen=True, eq=False)
class Letting:
    """One shop, and the trade that bids for it."""

    holder: int
    stall: int
    """Its place in the holder's `stalls`."""
    trade: ShopTrade
    decided: Measured | None
    """What made the trade bid most here: the field with the strongest lead, among the empty shops."""
    told: Mapping[str, Fact]


class LetShops(Project[Letting]):
    """Whoever holds shops lets each empty one to the trade that bids most for it."""

    seldom_set: ClassVar[tuple[str, ...]] = ("means", "noise", "takes")

    name: str = "let_shops"
    own: ClassVar[tuple[Column, ...]] = (
        Column(
            "bid", 1.0, "what a trade offers: its score on its own needs, with chance", "Bid for the shop"
        ),
    )

    trades: tuple[ShopTrade, ...]
    materials: tuple[Material, ...]
    """What a shop may be built of, chosen as a household of `means` would."""
    means: float = param(
        guess(0.6), "share", "what a shopkeeper can pay, as the means of a household", least=0
    )
    noise: float = param(guess(0.25), "points", "how much chance there is in a bid: its spread", least=0)
    takes: float = param(guess(0.5), "years", "to fit out a shop", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.trades:
            raise ValueError(f"{self} has no trades to let to")
        if not self.materials:
            raise ValueError(f"{self}: a shop needs one material at least, in `materials`")
        names = [trade.name for trade in self.trades]
        for name in names:
            if names.count(name) > 1 or name in self.weights.numbers:
                raise ValueError(f"{self}: the trade '{name}' is named twice, or as a column")
        if sum(trade.share for trade in self.trades) > 1 + 1e-9:
            raise ValueError(f"{self}: the shares of the trades are more than 1 in all")

    def field_weights(self, whose: str) -> Weights:
        """The fields of every trade, so that they are worked out."""
        marks: dict[str, Any] = dict(super().field_weights(whose).marks)
        for trade in self.trades:
            marks.update({name: mark for name, mark in trade.weights.marks.items() if name not in marks})
        return Weights(whose, marks)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.the_times,)

    @cached_property
    def the_times(self) -> View[Mapping[str, float]]:
        """The pull of each material."""
        names = [*dict.fromkeys(one.pull for one in self.materials if one.pull)]

        def work_out(ask: Any) -> Mapping[str, float]:  # noqa: ANN401
            return MappingProxyType({name: ask.condition(name) for name in names})

        return View(f"the times, as {self} reads them", work_out, depends=(), conditions=names)

    def years(self, option: Letting) -> float:
        return self.takes

    def options(self, case: Case) -> Options[Letting]:
        empty = empty_stalls(case.ask, case.want.actor)
        if not empty:
            return Options([], Places(np.zeros((0, 2))), {"bid": []})
        stalls = [stall for _, _, stall in empty]
        fronts = steps_out(case.ask, [stall.front for stall in stalls], [stall.street for stall in stalls])
        middles = [stall.outline.centroid.coords[0] for stall in stalls]
        places = Places(middles, fronts, [stall.street for stall in stalls])
        lettings: list[Letting] = []
        bids: list[float] = []
        rows: list[int] = []
        for trade in self.trades:
            scores = case.outlook.score(trade.weights, places)
            chance = case.rng.normal(0, self.noise, len(stalls)) if self.noise else np.zeros(len(stalls))
            for number, (holder, index, _) in enumerate(empty):
                decided, told = self.what_decided(case, scores, number)
                lettings.append(Letting(holder.id, index, trade, decided, told))
                bids.append(float(scores.total[number] + chance[number]))
                rows.append(number)
        return Options(
            lettings, Places(places.middles[rows], places.fronts[rows], places.facing[rows]), {"bid": bids}
        )

    def what_decided(
        self, case: Case, scores: Scores, number: int
    ) -> tuple[Measured | None, Mapping[str, Fact]]:
        leading = scores.leading(number)
        if not leading:
            return None, {}
        name, _ = leading[0]
        column = scores.names.index(name)
        values = scores.values[:, column]
        decided = Measured(name, float(values[number]), float(values.mean()))
        measure = case.outlook.fields.find(name, str(self))
        here, average = measure.unit.written(decided.here, decided.average)
        return decided, {"measure": measure.measures, "here": here, "average": average}

    def carry_out(self, tx: Transaction, chosen: Chosen[Letting]) -> None:
        letting = chosen.option
        holder = tx.ask.find(Record, letting.holder)
        if not isinstance(holder, HOLDERS) or not stands_in(holder, tx.ask.year):
            tx.give_up("what holds the shop is no more")
        stall = holder.stalls[letting.stall]
        if not is_empty(tx.ask, stall):
            tx.give_up("somebody has the shop since")
        held = shops_held(tx.ask, chosen.case.want.actor)
        short = {trade.name: self.short_of(trade, held) for trade in self.trades}
        if short[letting.trade.name] <= 0 and any(left > 0 for left in short.values()):
            tx.give_up(f"the trade '{letting.trade.name}' has its share")
        material = self.material(tx, chosen, holder, letting.stall, stall)
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        why = Reason(f"{key}.{letting.trade.name}", letting.told, letting.decided)
        shop = tx.add(
            Building,
            cause=why,
            geom=stall.outline,
            plot=holder.id,
            material=material,
            use=letting.trade.use,
            floors=1,
            shop=letting.trade.name,
            replaces=[] if stall.shop is None else [stall.shop],
        )
        stalls = list(holder.stalls)
        stalls[letting.stall] = stall._replace(shop=shop.id)
        tx.change(holder).stalls = tuple(stalls)

    def short_of(self, trade: ShopTrade, held: tuple[int, Mapping[str, int]]) -> int:
        """The old `want`: its share of all the shops, less those it has."""
        count, by_trade = held
        return round(trade.share * count) - by_trade.get(trade.name, 0)

    def material(
        self, tx: Transaction, chosen: Chosen[Letting], holder: Landmark | Compound, index: int, stall: Stall
    ) -> str:
        times = chosen.case.outlook.view(self.the_times)
        rng = tx.ask.draws_of(holder, f"shop {index} of {tx.ask.year}")
        weights = chances(self.materials, times, tx.ask.ground(Ground), stall.front, self.means)
        found = choose(weights, rng)
        if found is None:
            tx.give_up("no material has a pull and a supply here")
        return self.materials[found].name

    def sentences(self, key: str) -> dict[str, str]:
        return super().sentences(key) | {f"{key}.{trade.name}": trade.because for trade in self.trades}


def holders_of(ask: Ask, actor: Group) -> list[Landmark | Compound]:
    """What this actor made that holds stalls."""
    source = getattr(actor, "source", None)
    return [
        holder
        for kind in HOLDERS
        for holder in ask.standing(kind)
        if holder.stalls and (source is None or holder.by == source)
    ]


def empty_stalls(ask: Ask, actor: Group) -> list[tuple[Landmark | Compound, int, Stall]]:
    return [
        (holder, index, stall)
        for holder in holders_of(ask, actor)
        for index, stall in enumerate(holder.stalls)
        if is_empty(ask, stall)
    ]


def shops_held(ask: Ask, actor: Group) -> tuple[int, Mapping[str, int]]:
    """How many stalls this actor lets, and how many shops stand on them, by trade."""
    count = 0
    by_trade: dict[str, int] = {}
    for holder in holders_of(ask, actor):
        for stall in holder.stalls:
            count += 1
            if not is_empty(ask, stall) and stall.shop is not None:
                trade = ask.find(Building, stall.shop).shop or ""
                by_trade[trade] = by_trade.get(trade, 0) + 1
    return count, by_trade


class EmptyShops(Cause):
    """A shop of theirs stands empty. Each is let by itself."""

    let: LetShops

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        empty = len(empty_stalls(eyes.ask, actor))
        return Lack(1 if empty else 0, times=max(1, empty))

    def __str__(self) -> str:
        return "a shop of theirs stands empty"


def empty_shops(let: LetShops) -> EmptyShops:
    """A cause for an aim with `LetShops`: a shop that the actor holds stands empty."""
    return EmptyShops(let=let)
