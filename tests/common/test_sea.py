"""Ground gained and lost on a coast: the sea as records, new ground with the year it dries, the sea bed."""

from functools import cache
from typing import Any

import pytest
from shapely import Point, box

from tests.ground.hand_made_sites import SMALL, island, valley
from tests.model.small_world import act, add_plot
from tests.model.toy_times import RestlessBank
from townkit.common.beginning import SENTENCES
from townkit.common.charts import SeaBed
from townkit.common.consequences import InATown, the_sea_as_found
from townkit.common.kinds import Building, LostGround, NewGround, Plot, Sea
from townkit.ground.ground import Ground
from townkit.ground.site import Land
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World

SEA = RestlessBank(name="the_sea", title="the sea", because="The sea took it", lost="Land the sea took")
RULES = InATown()


@cache
def island_land() -> Land:
    return island().make(seed=1, size=SMALL)


def on_the_island() -> World:
    land = island_land()
    world = World(land.ground, Clock(first=1000, last=1100, step=10), seed=1)
    the_sea_as_found(world, land)
    return world


def moves(world: World, change: Any) -> None:  # noqa: ANN401
    with world.act(by=Source(Mover.PROCESS, SEA.title), why=Reason(SEA.name)) as tx:
        RULES.ground_moved(world, tx, change, SEA)


def ground(world: World) -> Ground:
    return world.ask.ground(Ground)


def test_the_sea_is_recorded_as_it_was_found() -> None:
    world = on_the_island()
    [sea] = world.ask.standing(Sea)
    assert (sea.title, sea.by, sea.cause, sea.start) == (
        "The sea", Source(Mover.PROCESS, "the sea"), Reason("sea.found"), 1000
    )  # fmt: skip
    assert sea.geom.equals(island_land().ground.water_outline.geoms[0])
    assert "sea.found" in SENTENCES


def test_a_land_without_a_shore_has_no_sea_recorded() -> None:
    land = valley().make(seed=1, size=SMALL)
    world = World(land.ground, Clock(first=1000, last=1100, step=10), seed=1)
    the_sea_as_found(world, land)
    assert world.ask.ever(Sea) == []


def a_house(world: World) -> tuple[Plot, Building]:
    with act(world) as tx:
        plot = add_plot(tx, (210, 238))
        outline = box(207, 235, 213, 241)
        return plot, tx.add(Building, geom=outline, plot=plot.id, material="timber", use="house", floors=1)
    raise AssertionError("the act gave up")


def test_what_stood_on_land_the_sea_took_ends_by_the_sea() -> None:
    world = on_the_island()
    [first] = world.ask.standing(Sea)
    plot, house = a_house(world)
    world.advance()
    moves(world, ground(world).sink(box(170, 225, 250, 260), depth=2))
    assert (world.ask.standing(Plot), world.ask.standing(Building)) == ([], [])
    for one in (world.ask.find(Plot, plot.id), world.ask.find(Building, house.id)):
        assert (one.end, one.why) == (1010, Reason(SEA.name))
    [lost] = world.ask.ever(LostGround)
    assert (lost.start, lost.end, lost.by, lost.title) == (
        1000,
        1010,
        Source(Mover.PROCESS, "the sea"),
        SEA.lost,
    )
    [sea] = world.ask.standing(Sea)
    assert (first.end, first.why, sea.replaces, sea.title, sea.start) == (
        1010, Reason(SEA.name), [first.id], "The sea", 1010
    )  # fmt: skip
    assert sea.geom.area == pytest.approx(first.geom.area + lost.geom.area, rel=0.01)


def test_new_ground_keeps_the_year_it_dries_and_the_sea_is_drawn_anew() -> None:
    world = on_the_island()
    [first] = world.ask.standing(Sea)
    marsh = Point(210, 150).buffer(130).difference(Point(210, 150).buffer(100))
    moves(
        world, ground(world).raise_(marsh.intersection(box(150, 230, 270, 290)), to=0.3, wet=True, dry=1060)
    )
    news = world.ask.standing(NewGround)
    assert news and {(new.dry, new.title) for new in news} == {(1060, SEA.gained)}
    [sea] = world.ask.standing(Sea)
    assert sea.replaces == [first.id] and sea.geom.area < first.geom.area


def test_ground_that_is_dry_now_has_no_year_to_dry_by() -> None:
    with pytest.raises(ValueError, match="give `dry` with `wet=True`"):
        island_land().ground.raise_(box(150, 230, 270, 290), to=1, wet=False, dry=1060)


def test_a_bed_that_settles_leaves_the_sea_as_it_was() -> None:
    world = on_the_island()
    [first] = world.ask.standing(Sea)
    moves(world, ground(world).settle(ground(world).elevation + 0.5))
    assert world.ask.standing(Sea) == [first]


def test_pieces_too_small_are_not_recorded() -> None:
    world = on_the_island()
    moves(world, ground(world).sink(box(206, 243, 210, 251), depth=2))
    assert world.ask.ever(LostGround) == []
    assert len(world.ask.ever(Sea)) == 2


def test_the_sea_bed_is_drawn_when_the_ground_has_moved() -> None:
    world = on_the_island()
    bed = SeaBed()
    bed(world)
    bed(world)
    world.advance()
    moves(world, ground(world).sink(box(100, 190, 320, 262), depth=2))
    bed(world)
    assert [row["kind"] for row in bed.rows()] == ["depth"]
    assert [year for year, _ in bed.drawn] == [1000, 1010]
    columns = len(range(2, SMALL.columns, 4))
    first, then = (text for _, text in bed.drawn)
    assert len(first) == len(range(2, SMALL.rows, 4)) * columns
    assert set(first) <= set("0123456789abcdefghijklmnopqrstuvwxyz") and first != then
    land = valley().make(seed=1, size=SMALL)
    river = SeaBed()
    river(World(land.ground, Clock(first=1000, last=1100, step=10), seed=1))
    assert river.rows() == []
