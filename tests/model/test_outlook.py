"""All who choose in a turn see the same town, but for what is live. A score says what each field did."""

from collections.abc import Callable
from typing import Any, ClassVar

import numpy as np
import pytest
from shapely import box

from tests.ground.hand_made_sites import SMALL, Valley, valley
from tests.model.small_world import Asking, Column, act, add_plot, new_world, settle
from townkit.common.fields import Density, Neighbours, Steepness, Water
from townkit.common.kinds import Plot
from townkit.ground.field import Field, Places
from townkit.ground.ground import Ground
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.views import View, index_of, view
from townkit.kernel.world import World
from townkit.model.fields import Fields, Weights
from townkit.model.outlook import Outlook, Scores


class HeldDensity(Density):
    """As the town was when people looked round. The real one is live."""

    live: ClassVar[bool] = False


FIELDS = Fields([HeldDensity(within=50, full=1), Neighbours(), Water()])
HERE = Places([(200, 150)])


def seen(outlook: Outlook) -> tuple[float, float]:
    """Homes round about, as they were when people looked round, and next door, as they are now."""
    return outlook.read("density", HERE).item(), outlook.read("neighbours", HERE).item()


# ---- Once in a turn


def test_who_asks_first_makes_no_difference() -> None:
    asked_early = new_world()
    asked_late = new_world()
    answers: list[tuple[float, float]] = []
    for world, early in ((asked_early, True), (asked_late, False)):
        settle(world, (210, 150))
        outlook = Outlook(world, FIELDS)
        if early:
            assert seen(outlook) == (1, 1)
        settle(world, (190, 150))
        answers.append(seen(outlook))
    assert answers == [(1, 2), (1, 2)]


def give_up(tx: Transaction) -> None:
    tx.give_up("no")


def fail(tx: Transaction) -> None:
    raise ZeroDivisionError


@pytest.mark.parametrize("leave", [give_up, fail])
def test_asked_first_inside_an_act_that_is_undone(leave: Callable[[Transaction], None]) -> None:
    world = new_world()
    settle(world, (210, 150))
    outlook = Outlook(world, FIELDS)
    try:
        with act(world) as tx:
            add_plot(tx, (190, 150))
            tx.end(world.ask.find(Plot, 0))
            add_plot(tx, (200, 170))
            assert seen(outlook) == (1, 2)
            leave(tx)
    except ZeroDivisionError:
        pass
    assert seen(outlook) == (1, 1)


def test_the_next_turn_sees_what_was_done_in_this_one() -> None:
    world = new_world()
    outlook = Outlook(world, FIELDS)
    settle(world, (210, 150))
    assert seen(outlook) == (0, 1)
    world.advance()
    with pytest.raises(RuntimeError, match="the outlook of 1000, and it is 1010: take a new one"):
        outlook.read("density", HERE)
    assert seen(Outlook(world, FIELDS)) == (1, 1)


def test_the_ground_too_is_as_it_was() -> None:
    class LiveWater(Water):
        name: str = "water now"
        live: ClassVar[bool] = True

    world = new_world()
    outlook = Outlook(world, Fields([Water(), LiveWater()]))
    with act(world) as tx:
        tx.move_ground(world.ask.ground(Ground).sink(box(180, 130, 220, 170), depth=1))
    assert outlook.read("water", HERE) < 0.1
    assert outlook.read("water now", HERE) == 1


def test_nobody_looks_round_inside_an_act() -> None:
    world = new_world()
    with act(world), pytest.raises(RuntimeError, match="while an act is open"):
        Outlook(world, FIELDS)


def counted(world: World) -> tuple[View[float], list[None]]:
    times: list[None] = []

    def work_out(ask: Ask) -> float:
        times.append(None)
        return len(ask.standing(Plot))

    return View("plots", work_out, depends=[Plot]), times


def test_a_view_is_worked_out_once_in_a_turn_and_not_at_all_if_nothing_changed() -> None:
    world = new_world()
    plots, times = counted(world)
    twice = Fields([Asking(asks=plots, says=(plots,)), Asking(name="again", asks=plots, says=(plots,))])
    outlook = Outlook(world, twice)
    for east in (100, 150, 200):
        settle(world, (east, 150))
        assert outlook.read("asking", HERE) == outlook.read("again", HERE) == 0
    assert len(times) == 1
    world.advance()
    assert Outlook(world, twice).read("asking", HERE) == 3
    world.advance()
    assert Outlook(world, twice).read("asking", HERE) == 3
    assert len(times) == 2


def test_an_outlook_gives_the_views_it_was_asked_to_hold() -> None:
    world = new_world()
    settle(world, (100, 150))
    plots, _ = counted(world)
    also_read = Asking(asks=plots, says=(plots,))
    outlook = Outlook(world, Fields([]), also=(plots,))
    settle(world, (200, 150))
    assert outlook.view(plots) == 1
    with pytest.raises(LookupError, match="the view plots is not held by this outlook: name it in `also`"):
        Outlook(world, Fields([also_read])).view(plots)
    world.advance()
    with pytest.raises(RuntimeError, match="take a new one"):
        outlook.view(plots)


def test_a_live_field_cannot_read_an_overlay() -> None:
    class Impatient(Asking):
        live: ClassVar[bool] = True

    overlay = View("roads", lambda ask: 1.0, depends=[Plot], overlay=True)
    outlook = Outlook(new_world(), Fields([Impatient(asks=overlay, says=(overlay,))]))
    with pytest.raises(ValueError, match="the view roads is an overlay"):
        outlook.read("asking", HERE)


@view(depends=(Plot,))
def all_plots(ask: Ask) -> tuple[Plot, ...]:
    return tuple(ask.standing(Plot))


@pytest.mark.parametrize("answers_with_records", [all_plots, index_of(Plot)])
def test_records_cannot_be_held_for_a_turn(answers_with_records: View[Any]) -> None:
    world = new_world()
    settle(world, (200, 150))
    field = Asking(asks=answers_with_records, says=(answers_with_records,))
    with pytest.raises(TypeError, match="the field 'asking' reads the view .* which answers with records"):
        Outlook(world, Fields([field]))


# ---- What a field is handed, and what it gives


@pytest.mark.parametrize("live", [False, True])
def test_a_field_that_reads_what_it_does_not_name_is_refused(live: bool) -> None:
    class Sly(Asking):
        pass

    Sly.live = live
    outlook = Outlook(new_world(), Fields([Sly(asks=all_plots, says=())]))
    with pytest.raises(ValueError, match="the field 'asking' asks the view all_plots, and does not name it"):
        outlook.read("asking", HERE)


@pytest.mark.parametrize(
    ("numbers", "message"),
    [
        ((1.0, 2.0), r"the field 'planted' gave numbers of the shape \(2,\) for 1 places"),
        ((np.nan,), r"the field 'planted' gave nan at \(200.0, 150.0\)"),
        ((np.inf,), "gave inf at"),
    ],
)
def test_what_is_no_number_for_each_place_is_refused(numbers: tuple[float, ...], message: str) -> None:
    outlook = Outlook(new_world(), Fields([Column(name="planted", numbers=numbers)]))
    with pytest.raises(ValueError, match=message):
        outlook.read("planted", HERE)


# ---- Scores


def scores(weights: dict[str, float], **columns: tuple[float, ...]) -> Scores:
    count = len(next(iter(columns.values())))
    fields = Fields(Column(name=name, numbers=numbers) for name, numbers in columns.items())
    places = Places([(100 + 10 * one, 150) for one in range(count)])
    return Outlook(new_world(), fields).score(Weights("a test", weights), places)


def test_a_score_is_the_sum_of_what_each_field_adds() -> None:
    found = scores({"near": 4, "steep": -10}, near=(0.5, 0.25), steep=(0.1, 0.0))
    assert found.names == ("near", "steep")
    assert np.allclose(found.shares, [[2, -1], [1, 0]])
    assert np.allclose(found.total, [1, 1])


def test_a_field_leads_where_an_option_is_better_than_the_average() -> None:
    found = scores({"near": 4, "busy": 1}, near=(0.9, 0.9, 0.9), busy=(0.8, 0.1, 0.0))
    # Being near adds most to the score of each, and yet it is not why the first is the best.
    assert found.shares[0].argmax() == 0
    assert found.leading(0) == [("busy", pytest.approx(0.5))]
    assert found.leading(2) == []


def test_a_field_with_a_weight_below_0_leads_where_there_is_little_of_it() -> None:
    found = scores({"smell": -2, "steep": -9}, smell=(0.0, 0.6, 0.6), steep=(0.2, 0.2, 0.2))
    assert found.leading(0) == [("smell", pytest.approx(0.8))]


def test_what_is_bad_everywhere_can_still_lead_where_it_is_least_bad() -> None:
    found = scores({"steep": -10, "busy": 1}, steep=(0.2, 0.4), busy=(0.1, 0.0))
    assert found.leading(0) == [("steep", pytest.approx(1)), ("busy", pytest.approx(0.05))]


def test_the_leads_add_up_to_what_the_score_is_above_the_average() -> None:
    stream = np.random.default_rng(1)
    columns = {name: tuple(stream.random(20).tolist()) for name in "abc"}
    found = scores({"a": 1, "b": -3, "c": 0.5}, **columns)
    assert np.allclose(found.leads.sum(axis=1), found.total - found.total.mean())


def test_one_option_has_nothing_to_lead_and_none_have_no_score() -> None:
    assert scores({"near": 4}, near=(0.9,)).leading(0) == []
    none = scores({"near": 4}, near=())
    assert none.total.shape == (0,)
    assert none.leads.shape == (0, 1)


def test_without_weights_all_places_score_0() -> None:
    assert scores({}, near=(1, 2)).total.tolist() == [0, 0]


def test_weights_name_who_asked_for_a_field_that_is_not_there() -> None:
    with pytest.raises(LookupError, match="the potter: the field 'watr' is not known. Did you mean 'water'"):
        Outlook(new_world(), FIELDS).score(Weights("the potter", {"watr": 1}), HERE)


# ---- Over the whole map


def test_a_map_of_a_field_is_read_at_one_cell_in_so_many() -> None:
    world = new_world()
    outlook = Outlook(world, Fields([Steepness(free=0)]))
    slope = world.ask.ground(Ground).slope
    assert np.array_equal(outlook.map_of("steepness"), slope)
    assert np.array_equal(outlook.map_of("steepness", every=4), slope[2::4, 2::4])


# ---- Fields of one site


def test_a_site_can_have_a_field_of_its_own() -> None:
    class Wooded(Valley):
        def own_fields(self) -> tuple[Field, ...]:
            return (Column(name="shade", numbers=(0.5,)),)

    site = Wooded(name="wooded", climate="green", water_name="the stream")
    world = new_world()
    outlook = Outlook(world, Fields([Water(), *site.own_fields()]))
    assert outlook.read("shade", HERE) == 0.5
    assert valley().own_fields() == ()
    assert site.make(1, SMALL).ground.rows == world.ask.ground(Ground).rows
