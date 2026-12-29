"""A small town made by hand: three streets, twenty plots, and what happens to them in three hundred years.

No rule of the model is at work here. Each act is written out, to try the kernel and the kinds together.
`test_hand_made_world.py` holds the file it gives to the rules, and the review R1.c shows it in the viewer.
"""

from collections.abc import Sequence

from shapely import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry

from tests.ground.hand_made_sites import SMALL, valley
from townkit.common.frame import Frame, Place
from townkit.common.kinds import Building, Damage, GradeChange, Market, Plot, Road
from townkit.kernel.ask import Ask
from townkit.kernel.change import Act, Check, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.export import Row
from townkit.kernel.reasons import Reason, Sentences
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World

TRAVELLERS = Source(Mover.ACTOR, "travellers")
HOUSEHOLD = Source(Mover.ACTOR, "household")
TOGETHER = Source(Mover.ACTOR, "households together")
RULER = Source(Mover.ACTOR, "ruler")
FIRE = Source(Mover.PROCESS, "fire")

SETBACK = 3.0  # metres from the middle of a street to a plot
WIDTH = 15.0  # metres of street to a plot
DEPTH = 30.0  # metres from the front of a plot to its back
LEAST = 150.0  # square metres that are still of use as a plot
SLIVER = 0.3  # square metres that are not worth a change

HIGH_STREET = LineString([(0, 140), (420, 170)])
FORD_LANE = LineString([(210, 155), (235, 0)])
HILL_LANE = LineString([(120, 148.6), (100, 300)])

type Stretch = tuple[float, int]
"""A place for a plot along a street: metres from the start of the street, and its side, 1 or -1."""

# The nearest to where the first two streets meet come first.
ON_HIGH_STREET: list[Stretch] = [
    (190, 1),
    (201, -1),
    (220, 1),
    (186, -1),
    (175, 1),
    (171, -1),
    (235, 1),
    (160, 1),
    (156, -1),
    (145, 1),
    (141, -1),
    (250, 1),
    (126, -1),
    (130, 1),
]
ON_FORD_LANE: list[Stretch] = [(40, 1), (40, -1), (55, 1), (55, -1)]
ON_HILL_LANE: list[Stretch] = [(40, 1), (55, 1)]


LAND = valley().make(seed=1, size=SMALL)
"""The stream runs between the first streets and the north edge, and Ford Lane goes through its ford."""


# ---- The acts


def tread_streets(world: World) -> None:
    with world.act(by=TRAVELLERS, why=Reason("street.trodden")) as tx:
        tx.add(Road, title="High Street", geom=HIGH_STREET, grade=[GradeChange(world.year, 1)])
        tx.add(Road, title="Ford Lane", geom=FORD_LANE, grade=[GradeChange(world.year, 0)])
        tx.tell(Reason("begin.title"), Reason("begin.note"))


def settle(world: World, street: Road, stretch: Stretch) -> None:
    """A household takes a plot, and builds."""
    with world.act(by=HOUSEHOLD, why=Reason("plot.on_the_way")) as tx:
        build_house(tx, mark_out(tx, street, stretch))


def cut_lane(world: World) -> None:
    with world.act(by=TOGETHER, why=Reason("lane.cut")) as tx:
        lane = tx.add(Road, title="Hill Lane", geom=HILL_LANE, grade=[GradeChange(world.year, 0)])
        for stretch in ON_HILL_LANE:
            build_house(tx, mark_out(tx, lane, stretch))
        tx.tell(Reason("lane.title"), Reason("lane.note"), short=Reason("lane.short"))


def burn(world: World, area: Polygon) -> None:
    with world.act(by=FIRE, why=Reason("fire.spread")) as tx:
        tx.add(Damage, title="Burnt", geom=area, end=world.year + 40)
        lost = tx.ask.near(Building, area, 0)
        for house in lost:
            tx.end(house)
        tx.tell(Reason("fire.title"), Reason("fire.note", {"lost": len(lost)}), short=Reason("fire.short"))


def rebuild(world: World) -> None:
    """On each plot whose house has burnt. The house is not standing, so it is named and not replaced."""
    for plot in world.ask.standing(Plot):
        houses = [house for house in world.ask.ever(Building) if house.plot == plot.id]
        if houses[-1].end is None:
            continue
        with world.act(by=HOUSEHOLD, why=Reason("house.rebuilt")) as tx:
            build_house(tx, plot, material="brick", floors=2, replaces=[houses[-1].id])


def lay_out_market(world: World, sites: list[Polygon]) -> list[str]:
    """On the first site that costs no more than one home. Gives the reasons why the others were given up."""
    given_up: list[str] = []
    for site in sites:
        with world.act(by=RULER, why=Reason("market.wanted")) as tx:
            clear_for_market(tx, site)
        if tx.done:
            break
        given_up.append(str(tx.given_up))
    return given_up


def clear_for_market(tx: Transaction, site: Polygon) -> None:
    tx.add(Market, title="Market place", geom=site)
    high_street = tx.ask.standing(Road)[0]
    tx.change(high_street).grade = [*high_street.grade, GradeChange(tx.ask.year, 2)]
    lost = clear(tx, site, Reason("plot.for_market"))
    if lost > 1:
        tx.give_up(f"it would cost {lost} homes")
    tx.tell(Reason("market.title"), Reason("market.note", {"lost": lost}), short=Reason("market.short"))


def clear(tx: Transaction, area: Polygon, why: Reason) -> int:
    """Cuts back the plots that reach into an area, or ends them. Gives the number of houses that went."""
    lost = 0
    for plot in tx.ask.near(Plot, area, 0):
        if plot.geom.intersection(area).area < SLIVER:
            continue
        rest = largest(plot.geom.difference(area))
        if rest is None or rest.area < LEAST:
            tx.end(plot, why)
        else:
            tx.reshape(plot, rest)
        for house in tx.ask.standing(Building):
            if house.plot == plot.id and (plot.end is not None or house.geom.intersects(area)):
                tx.end(house, why)
                lost += 1
    return lost


def join_plots(world: World, street: Road, stretches: list[Stretch]) -> None:
    """Of plots side by side, the first takes in the next, and then the one after it, all in one turn.

    Its own house stays.
    """
    first, *others = [plot_at(world.ask, street, stretch) for stretch in stretches]
    for other in others:
        with world.act(by=HOUSEHOLD, why=Reason("plot.joined")) as tx:
            for house in tx.ask.standing(Building):
                if house.plot == other.id:
                    tx.end(house)
            left, right = first.frame, other.frame
            wide = Frame(left.front_start, right.front_end, left.back_start, right.back_end)
            whole = part_of(wide, (0, 1), (0, 1))
            first = tx.replace([first, other], Plot, geom=whole, frame=wide, road=street.id)


# ---- What the acts share


def frame_of(street: Road, stretch: Stretch) -> Frame:
    along, side = stretch
    return Frame(
        front_start=beside(street, along, side * SETBACK),
        front_end=beside(street, along + WIDTH, side * SETBACK),
        back_start=beside(street, along, side * (SETBACK + DEPTH)),
        back_end=beside(street, along + WIDTH, side * (SETBACK + DEPTH)),
    )


def beside(street: Road, along: float, off: float) -> Place:
    """A place at some metres along a straight street, and some metres to one side of it."""
    (x, y), (end_x, end_y) = street.geom.coords[0], street.geom.coords[-1]
    length = street.geom.length
    ahead = ((end_x - x) / length, (end_y - y) / length)
    return x + ahead[0] * along + ahead[1] * off, y + ahead[1] * along - ahead[0] * off


def part_of(frame: Frame, along: tuple[float, float], back: tuple[float, float]) -> Polygon:
    """A piece of a plot, from one share of its width to another, and of its depth."""
    (left, right), (front, behind) = along, back
    corners = [frame.at(left, front), frame.at(right, front), frame.at(right, behind), frame.at(left, behind)]
    return Polygon(corners)


def mark_out(tx: Transaction, street: Road, stretch: Stretch) -> Plot:
    frame = frame_of(street, stretch)
    return tx.add(Plot, geom=part_of(frame, (0, 1), (0, 1)), frame=frame, road=street.id)


def build_house(
    tx: Transaction, plot: Plot, material: str = "timber", floors: int = 1, replaces: Sequence[int] = ()
) -> None:
    tx.add(
        Building,
        geom=part_of(plot.frame, (0.05, 0.6), (0, 0.35)),
        plot=plot.id,
        material=material,
        use="house",
        floors=floors,
        door=plot.frame.at(0.3, 0),
        replaces=list(replaces),
    )


def plot_at(ask: Ask, street: Road, stretch: Stretch) -> Plot:
    middle = Point(frame_of(street, stretch).at(0.5, 0.5))
    [found] = ask.near(Plot, middle, 0)
    return found


def largest(shape: BaseGeometry) -> Polygon | None:
    pieces = [piece for piece in getattr(shape, "geoms", [shape]) if isinstance(piece, Polygon)]
    return max(pieces, key=lambda piece: piece.area, default=None)


# ---- The town


def build(checks: Sequence[Check] = ()) -> World:
    world = World(LAND.ground, Clock(first=1000, last=1300, step=10), seed=1, checks=checks)
    tread_streets(world)
    high_street, ford_lane = world.ask.standing(Road)
    waiting = [(high_street, one) for one in ON_HIGH_STREET] + [(ford_lane, one) for one in ON_FORD_LANE]
    while waiting:
        for street, stretch in waiting[:2]:
            settle(world, street, stretch)
        waiting = waiting[2:]
        world.advance()
    go_on_to(world, 1100)
    cut_lane(world)
    go_on_to(world, 1150)
    burn(world, along_street(high_street, (218, 262), 1, (0, 16)))
    go_on_to(world, 1160)
    rebuild(world)
    go_on_to(world, 1200)
    lay_out_market(world, market_sites(high_street))
    go_on_to(world, 1230)
    join_plots(world, high_street, [(130, 1), (145, 1), (160, 1)])
    go_on_to(world, 1300)
    return world


def market_sites(street: Road) -> list[Polygon]:
    """The first takes the front of several plots. The second is open ground for the most part."""
    return [along_street(street, (160, 204), 1, (0, 26)), along_street(street, (196, 230), -1, (0, 26))]


def along_street(street: Road, along: tuple[float, float], side: int, back: tuple[float, float]) -> Polygon:
    """A piece of ground, between two places along a street, and so far back from the line of its plots."""
    (start, end), (near, far) = along, back
    corners = [(start, near), (end, near), (end, far), (start, far)]
    return Polygon([beside(street, place, side * (SETBACK + off)) for place, off in corners])


def go_on_to(world: World, year: int) -> None:
    while world.year < year:
        world.advance()


def faces_a_street(ask: Ask, act: Act) -> str | None:
    """A check for a debug run. A plot that stands faces a street that stands."""
    streets = {street.id for street in ask.standing(Road)}
    lost = [plot for plot in ask.standing(Plot) if plot.road not in streets]
    return f"{lost} have no street" if lost else None


# ---- What the kernel does not know of: the words, and the land

WORDS = Sentences()
WORDS.add(
    "the hand-made town",
    {
        "street.trodden": "People came this way before there was a town",
        "begin.title": "Two roads meet above a ford",
        "begin.note": "The first households settle where they meet.",
        "plot.on_the_way": "A place on the way through",
        "lane.cut": "A way in to unbuilt land behind the street",
        "lane.title": "A lane is cut up the hill",
        "lane.note": "Two households build on it at once.",
        "lane.short": "Lane",
        "fire.spread": "Fire spread from house to house",
        "fire.title": "Fire",
        "fire.note": "It takes {lost} houses.",
        "fire.short": "Fire",
        "house.rebuilt": "Built again after the fire, in brick",
        "market.wanted": "The ruler wants the tolls of a market",
        "plot.for_market": "Cleared for the market place",
        "market.title": "A market place is laid out",
        "market.note": "It costs {lost} home.",
        "market.short": "Market",
        "plot.joined": "Bought by the household next door",
    },
)

META: Row = {
    "name": "Handmade",
    "heart": [210, 155],
    "closing": "Every act here was written by hand.",
    "water": "the river",
    "rock": ["clay"],
    "layers": [],
    "places": [
        {"name": "Westby", "at": [4, 140]},
        {"name": "Eastby", "at": [416, 170]},
        {"name": "Hillby", "at": [100, 296], "start": 1100},
    ],
}

BANK = 52.0
"""Metres from the north edge at which the land begins to rise from the river, by a tenth of the way."""


def land_rows() -> list[Row]:
    """The least that the viewers want of the land: heights, a river, contours, trees and a field."""
    columns, lines = SMALL.columns, SMALL.rows
    middles = [(line + 0.5) * SMALL.cell for line in range(lines)]
    heights = [round(max(0.0, middle - BANK)) for middle in middles]  # in tenths of a metre
    trees = [number for x in range(20, 420, 40) for y in (262, 284) for number in (x, y, 1301)]
    return [
        {
            "kind": "grid",
            "cell": SMALL.cell,
            "nx": columns,
            "ny": lines,
            "height": [height for height in heights for _ in range(columns)],
            "rock": "0" * columns * lines,
            "flood": "".join("1" * columns if height < 10 else "0" * columns for height in heights),
        },
        *(
            {"kind": "contour", "z": z, "g": [0, BANK + 10 * z, SMALL.width, BANK + 10 * z]}
            for z in (4, 8, 12, 16, 20, 24)
        ),
        {"kind": "river", "g": [0, 22, 420, 22, 420, 48, 0, 48]},
        {"kind": "trees", "g": trees},
        {
            "kind": "field",
            "start": 1040,
            "wet": False,
            "a": 0.07,
            "g": [270, 200, 410, 210, 410, 255, 270, 245],
        },
    ]
