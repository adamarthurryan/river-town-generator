"""The vocabulary a pack may import. A pack imports nothing else from townkit.

There are two halves. A culture, a context and a scenario **describe**: they make objects of these classes,
and write no class of their own. A site **makes a land**, so it has maps and shapes to do that with, and may
write fields and processes. What a pack needs to write a project, a field or a view of its own is in
`townkit.author.making`, beside this one, so that whoever only describes need not read it.

`python -m townkit describe` prints the first half, made from the classes themselves.
"""

from townkit.common.arrivals import Arrivals, Draws, Growth
from townkit.common.back_to_field import BackToField, nobody_uses
from townkit.common.bridge import BuildBridge
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.centres import FAITH, HEART, POWER, TRADE, WATER, CentreKind
from townkit.common.countryside import Farmland
from townkit.common.courtyards import CourtyardHouse, Courtyards
from townkit.common.cut_lane import CutLane, few_free_places
from townkit.common.depopulation import Depopulation
from townkit.common.find_heart import FindHeart
from townkit.common.found_compound import CompoundBuilding, FoundCompound, Yard, unserved
from townkit.common.harms import Earthquake, Fire
from townkit.common.households import Craft, Emission, Households, households
from townkit.common.kinds import Bridge, Hall, Market, Quay, Wall
from townkit.common.land_value import LandValue
from townkit.common.market_place import OpenSquare
from townkit.common.materials import Material
from townkit.common.outbuildings import FillYard, SpanLane, WorkYard
from townkit.common.quay import BuildQuay, no_quay_serves
from townkit.common.shops import Booths, LetShops, ShopStreet, ShopTrade, empty_shops
from townkit.common.split_join import JoinPlots, Split
from townkit.common.strips import Strips
from townkit.common.stronghold import Stronghold
from townkit.common.take_plot import Buys, TakePlot
from townkit.common.walking import Errand, Walking
from townkit.common.wall import WALL_FIELDS, Enclose, OpenGate, TakeDown, TearDown, ungated_streets
from townkit.common.wear_road import Wayfarers, WearRoad
from townkit.common.widen_street import WidenStreet, busy_streets
from townkit.ground.features import (
    CROSSING,
    FLOW,
    LANDING,
    SHORE,
    Bluff,
    Crossing,
    Feature,
    Flow,
    Landing,
    Shore,
    WeighsLandings,
)
from townkit.ground.field import PER_HUNDRED, Field, Places, Sight, Unit, fading
from townkit.ground.ground import Going, Ground, GroundChange, Layer, slope_of
from townkit.ground.maps import Counts, Marks, Numbers, Place, cell_centres, cells_at
from townkit.ground.process import Effect, Harm, Process, Struck, Telling, happens
from townkit.ground.raster import distance_to, lines_at, noise, pieces_of, read_between, smoothed, ways_from
from townkit.ground.shapes import polygons_of
from townkit.ground.site import WATERWAY, Climate, MapSize, Site, WayIn, WaysByLand
from townkit.kernel.capabilities import Capability
from townkit.kernel.clock import Clock
from townkit.kernel.params import Parameters, guess, param, source
from townkit.model.actors import Aim, Body, Given
from townkit.model.causes import (
    above,
    at_least,
    below,
    gone_for,
    never_gone,
    none_stands,
    stands,
    stood_for,
)
from townkit.model.times import Context, Dated, Era, Route

from .culture import Culture, TownName, changed
from .scenario import Scenario

__all__ = [
    "CROSSING",
    "FAITH",
    "FLOW",
    "HEART",
    "LANDING",
    "POWER",
    "SHORE",
    "TRADE",
    "WATER",
    "WATERWAY",
    "Aim",
    "Stronghold",
    "OpenSquare",
    "Market",
    "Hall",
    "Bridge",
    "BuildBridge",
    "Enclose",
    "OpenGate",
    "TakeDown",
    "TearDown",
    "Wall",
    "Quay",
    "WALL_FIELDS",
    "ungated_streets",
    "below",
    "stands",
    "stood_for",
    "gone_for",
    "never_gone",
    "Draws",
    "Arrivals",
    "BackToField",
    "Bluff",
    "Booths",
    "Body",
    "BuildHouse",
    "BuildQuay",
    "Buys",
    "Capability",
    "CentreKind",
    "Climate",
    "Clock",
    "Context",
    "Counts",
    "CourtyardHouse",
    "Courtyards",
    "Craft",
    "Crossing",
    "Culture",
    "CutLane",
    "Dated",
    "Depopulation",
    "Effect",
    "Emission",
    "Errand",
    "Era",
    "Feature",
    "Field",
    "Farmland",
    "FillYard",
    "FindHeart",
    "Flow",
    "FrontHouse",
    "Given",
    "Going",
    "Ground",
    "GroundChange",
    "Growth",
    "Harm",
    "Fire",
    "Earthquake",
    "Struck",
    "PER_HUNDRED",
    "Households",
    "JoinPlots",
    "LandValue",
    "Landing",
    "LetShops",
    "Layer",
    "MapSize",
    "Marks",
    "Material",
    "Numbers",
    "Parameters",
    "Place",
    "Places",
    "Process",
    "Telling",
    "Route",
    "Scenario",
    "ShopStreet",
    "ShopTrade",
    "Shore",
    "Sight",
    "Site",
    "SpanLane",
    "Split",
    "Strips",
    "TakePlot",
    "TownName",
    "Unit",
    "Walking",
    "Wayfarers",
    "WayIn",
    "WaysByLand",
    "WeighsLandings",
    "WearRoad",
    "WidenStreet",
    "WorkYard",
    "above",
    "at_least",
    "busy_streets",
    "cell_centres",
    "cells_at",
    "empty_shops",
    "changed",
    "fading",
    "few_free_places",
    "guess",
    "happens",
    "households",
    "no_quay_serves",
    "nobody_uses",
    "none_stands",
    "noise",
    "pieces_of",
    "read_between",
    "lines_at",
    "distance_to",
    "ways_from",
    "param",
    "polygons_of",
    "slope_of",
    "smoothed",
    "source",
    "CompoundBuilding",
    "FoundCompound",
    "Yard",
    "unserved",
]
