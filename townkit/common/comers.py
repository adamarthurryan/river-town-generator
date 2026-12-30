"""Who comes from outside, and by which way in. Here the site and the context meet, and nowhere else.

A site says where one can come onto its map (`WayIn`), and a context which routes lead here (`Route`). Neither
knows the other. `who_comes` gives each route the way in that lies furthest to its side. Whoever comes by one
that no route takes is from a place nearby.

    comers = who_comes(world, land, context, nearby=("Ashby", "Thorpe", ...))      # refuses what does not fit
    travellers_on(ask, road)                                                       # how many pass there today
    begins_at(ask, comers)                                                         # where they come in now
    swollen_by_trade(ask)                                                          # times so many, for trade

Each place outside is a group in the world, the `Comers`. How many come from it follows the times, and how
well its way in serves the town (`quay.access`). Its chances go by its own name, so one more route changes
nothing for the others but the way in that it takes from them.

**By water** they come from places overseas, which the wayfarers name (`overseas`), and they come ashore at
the landing in use (`quay.landing_in_use`). That moves with the shore, and to a quay when one is built. So
when it moves, they want a way from there to the others, and wear one.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from shapely import Point

from townkit.ground.features import Landing
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.ground.site import Land, WayIn
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import spot_of
from townkit.kernel.people import Group
from townkit.kernel.refusals import refuse
from townkit.kernel.world import World
from townkit.model.actors import Actor
from townkit.model.times import Context, Route

from .kinds import Road
from .quay import access, landing_in_use

SIDES: Mapping[str, Place] = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
"""Which way each side of the map lies from its middle: metres to the east, and to the south."""


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Comers(Group):
    """Those who come from one place outside. They belong to the travellers.

    Their name is that of the route, or of the way in if no route takes it.
    """

    place: str
    """What the place they come from is called."""
    way: WayIn
    begins: Place
    """Where their way over the land begins: on the edge of the map, or where they land from the water."""
    draw: Place
    """What draws them here, such as a ford."""
    weight: float
    """How many come, next to a route of weight 1, before the times have their say."""
    ashore: float = 0.0
    """How many metres up from the landing they come ashore, where their way over the land begins."""
    condition: str = ""
    """The condition that this is multiplied by, if any."""
    trade: str = ""
    """The context's `trade`: the condition that all who pass on the roads are multiplied by. The same for
    all comers."""


def coming(ask: Ask, comers: Comers) -> float:
    """How many come from there today, next to a route of weight 1, as far as their way in lets them."""
    times = ask.condition(comers.condition) if comers.condition else 1
    return max(0.0, comers.weight * times) * access(ask, comers.way)


def begins_at(ask: Ask, comers: Comers) -> Place:
    """Where their way over the land begins now: on the edge of the map, or, by water, a few steps up from the
    landing in use. Where a street runs nearer the landing than that, as along a quay, they step onto it, at
    the nearer end of it, where it meets the others."""
    landing = ask.view(landing_in_use) if comers.way.by == "water" else None
    if landing is None:
        return comers.begins
    east, south = landing.place
    up = (east + landing.inland[0] * comers.ashore, south + landing.inland[1] * comers.ashore)
    at = Point(landing.place)
    near = [road for road in ask.near(Road, at.buffer(comers.ashore), 0)]
    if not near:
        return up
    street = min(near, key=lambda road: (road.geom.distance(at), road.id)).geom
    if street.distance(at) >= comers.ashore:
        return up
    ends = [street.coords[0], street.coords[-1]]
    east, south = min(ends, key=lambda end: math.dist(end, landing.place))
    return float(east), float(south)


def drawn_to(ask: Ask, comers: Comers) -> Place:
    """What draws them here now: where there is a landing, the landing in use, as it moves; else `draw`."""
    landing = ask.view(landing_in_use)
    if landing is None:
        return comers.draw
    east, south = landing.place
    return east + landing.inland[0] * comers.ashore, south + landing.inland[1] * comers.ashore


def passing_between(ask: Ask, first: int, second: int, pull: float) -> float:
    """How many go from one place outside to the other today, and back. The numbers are the ids."""
    return pull * coming(ask, ask.find(Comers, first)) * coming(ask, ask.find(Comers, second))


def travellers_on(ask: Ask, road: Road) -> float:
    """How many of them come along a road today. A road that is made without saying who comes keeps what it
    was given as `through`."""
    if not road.passing:
        return road.through
    return sum(passing_between(ask, *pair, pull) for pair, pull in road.passing.items())


def swollen_by_trade(ask: Ask) -> float:
    """How many times more pass on the roads than the routes send: the context's `trade` today, or 1.

    It is not in `travellers_on`, for it swells the traffic and not the roads: travellers wear a way for as
    many as the places send, as in the old generator, where `trade.volume` counted only in the traffic."""
    names = {one.trade for one in ask.standing(Comers) if one.trade}
    return max(0.0, ask.condition(names.pop())) if names else 1.0


# ---- Who comes by which way in


@dataclass(frozen=True)
class Arrival:
    """One way in, and who comes by it. It is settled before anybody comes."""

    name: str
    place: str
    way: WayIn
    weight: float
    condition: str = ""
    trade: str = ""


def who_comes(
    world: World, land: Land, context: Context, nearby: Sequence[str], overseas: Sequence[str] = ()
) -> list[Arrival]:
    """One for each way in, in the order of the site. `nearby` are names for the places that no route comes
    from, and `overseas` for those across the water, if they are given. Those weigh `context.overseas`.
    Refuses a route that no way in can take, and too few names."""
    taken = ways_of_routes(world, land, context)
    # Each way in has its name and its weight whether a route takes it or not. So no route changes another's.
    names = shuffled(world, "the places nearby", sorted(set(nearby)))
    if len(names) < len(land.ways_in):
        raise ValueError(
            f"this land has {len(land.ways_in)} ways in, and there are {len(names)} names for places nearby: "
            "give one for each way in, or more"
        )
    used = {names[number] for number in range(len(land.ways_in)) if number not in taken}
    by_water = [
        number for number, way in enumerate(land.ways_in) if way.by == "water" and number not in taken
    ]
    ports = dict(zip(by_water, shuffled(world, "the places overseas", sorted(set(overseas))), strict=False))
    if overseas and len(ports) < len(by_water):
        raise ValueError(
            f"this land has {len(by_water)} ways in by water, and there are {len(ports)} names for places "
            "overseas: give one for each, or more"
        )
    arrivals: list[Arrival] = []
    for number, way in enumerate(land.ways_in):
        route = taken.get(number)
        if route is None:
            name = f"way in {number + 1}"
            weights = context.overseas if number in ports else context.nearby
            weight = float(world.rng(name, "weight").uniform(*weights))
            arrivals.append(Arrival(name, ports.get(number, names[number]), way, weight, trade=context.trade))
            continue
        called = shuffled(world, named(route), list(route.places or (route.name,)))
        place = next((name for name in called if name not in used), called[0])
        used.add(place)
        arrivals.append(Arrival(route.name, place, way, route.weight, route.condition, context.trade))
    return arrivals


def ways_of_routes(world: World, land: Land, context: Context) -> dict[int, Route]:
    """Which way in each route takes, by the number of the way: the free one by land that lies furthest its
    way. Of two as far, it is the one nearer the middle of that side.

    The greatest route chooses first, and those that may come from any side last. Each of these comes from a
    direction that is drawn for it.
    """
    middle = land.ground.width / 2, land.ground.height / 2
    by_land = [number for number, way in enumerate(land.ways_in) if way.by == "land"]
    taken: dict[int, Route] = {}
    for route in sorted(context.routes, key=lambda one: (one.side == "any", -one.weight, one.name)):
        east, south = direction_of(world, route)

        def how_far(number: int, east: float = east, south: float = south) -> tuple[float, float]:
            place = land.ways_in[number].place
            to_east, to_south = place[0] - middle[0], place[1] - middle[1]
            return east * to_east + south * to_south, -abs(east * to_south - south * to_east)

        free = [number for number in by_land if number not in taken]
        if not free:
            others = ", ".join(f"'{one.name}'" for one in taken.values()) or "none"
            text = (
                f"{context}: the route '{route.name}' finds no way in. This land has {len(by_land)} by land, "
                f"and these routes took them: {others}. Leave a route out"
            )
            refuse(ValueError(text), spot_of(route))
            continue
        best = max(free, key=how_far)
        if route.side != "any" and how_far(best)[0] <= 0:
            text = (
                f"{context}: the route '{route.name}' comes from the {route.side}, and this land has no way "
                f"in on that half of the map that is free. Its ways in by land are at "
                f"{', '.join(str(land.ways_in[number].place) for number in by_land)}. Give it another "
                "`side`, or 'any'"
            )
            refuse(ValueError(text), spot_of(route))
            continue
        taken[best] = route
    return taken


def direction_of(world: World, route: Route) -> Place:
    if route.side != "any":
        return SIDES[route.side]
    turn = world.rng(named(route), "side").uniform(0, 2 * math.pi)
    return math.cos(turn), math.sin(turn)


def named(route: Route) -> str:
    """What the chances of a route go by."""
    return f"the route '{route.name}'"


def shuffled(world: World, whose: str, names: list[str]) -> list[str]:
    order = world.rng(whose, "names").permutation(len(names))
    return [names[number] for number in order.tolist()]


def bring_comers(tx: Transaction, travellers: Actor, land: Land, arrivals: Sequence[Arrival]) -> None:
    """They come from now on. What each asks for is a way through to the others."""
    landings = land.ground.features_of(Landing)
    ashore = float(np.hypot(*np.subtract(land.start, landings[0].place))) if landings else 0.0
    for one in arrivals:
        tx.add(
            Comers,
            name=one.name,
            belongs_to=[travellers.id],
            place=one.place,
            way=one.way,
            begins=edge_beside(land.ground, one.way.place) if one.way.by == "land" else land.start,
            draw=land.start,
            weight=one.weight,
            ashore=ashore,
            condition=one.condition,
            trade=one.trade,
        )


def edge_beside(ground: Ground, place: Place) -> Place:
    """The nearest place on the edge of the map. A way in lies some metres inside it."""
    edge = ground.outline.exterior
    nearest = edge.interpolate(edge.project(Point(place)))
    return round(nearest.x, 3), round(nearest.y, 3)
