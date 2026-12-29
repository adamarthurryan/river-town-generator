"""Fields are found by name, and refused with words that help. Things give off fields of their own."""

import math
from typing import Any

import numpy as np
import pytest

from tests.ground.hand_made_sites import island, valley
from tests.model.small_world import Column, act, add_plot, new_world, settle
from townkit.common.centres import HEART
from townkit.common.fields import Steepness, fields_of_every_town
from townkit.common.kinds import Plot, Vacancy
from townkit.ground.field import Places
from townkit.kernel.capabilities import Contract, check_contracts
from townkit.kernel.params import guess, source
from townkit.model.fields import Emits, Emitted, Emitter, Fields, Weights
from townkit.model.outlook import Outlook

FIELDS = Fields(fields_of_every_town())


# ---- Weights


def test_weights_lose_their_marks_and_keep_where_they_are_from() -> None:
    weights = Weights("the tanner", {"water": guess(2.4), "flood": source(-3, "a note"), "density": 1})
    assert weights.numbers == {"water": 2.4, "flood": -3, "density": 1}
    assert weights.marks["water"].guess
    assert weights.marks["flood"].source == "a note"
    assert not weights.marks["density"].guess


@pytest.mark.parametrize("value", ["2", None, True, math.nan, math.inf, (1.0, 2.0)])
def test_a_weight_that_is_no_number_is_refused(value: Any) -> None:  # noqa: ANN401
    with pytest.raises(TypeError, match="the tanner: the weight of the field 'water' must be a number"):
        Weights("the tanner", {"water": value})


# ---- The table of fields


def test_a_misspelt_field_is_refused_with_who_named_it_and_the_nearest() -> None:
    message = r"the craft 'tanner': the field 'flow.bellow' is not known. Did you mean 'flow.below'\? Known: "
    weights = Weights("the craft 'tanner'", {"flow.bellow": 1.2})
    with pytest.raises(LookupError, match=message):
        FIELDS.contracts(weights)
    with pytest.raises(LookupError, match=message):
        FIELDS.used_by(weights)


def test_a_field_that_the_land_cannot_answer_is_refused_by_who_uses_it() -> None:
    needs = FIELDS.contracts(Weights("the craft 'tanner'", {"water": 2.4, "flow.below": 1.2}))
    town = Contract("the project 'first centre'", provides=[HEART])
    check_contracts([valley().contract, town, *needs])
    with pytest.raises(
        LookupError, match="the field 'flow.below', for the craft 'tanner' needs 'feature.flow'"
    ):
        check_contracts([island().contract, town, *needs])


def test_two_fields_of_one_name_are_refused_and_a_change_says_so() -> None:
    steeper = Steepness(free=0.1)
    with pytest.raises(ValueError, match="two fields with the name 'steepness'"):
        Fields([*FIELDS, steeper])
    changed = FIELDS.changed(steeper)
    assert changed.find("steepness", "a test") is steeper
    assert [one.name for one in changed] == [one.name for one in FIELDS]
    with pytest.raises(LookupError, match="'steepnes' is not known. Did you mean 'steepness'"):
        FIELDS.changed(Steepness(name="steepnes"))


def test_only_the_fields_in_use_are_kept() -> None:
    used = FIELDS.used_by(Weights("one", {"water": 1, "flood": -1}), Weights("another", {"water": 2}))
    assert [one.name for one in used] == ["water", "flood"]


def test_a_field_without_a_text_is_refused() -> None:
    with pytest.raises(ValueError, match="Column: a field needs a text for `meaning`"):
        Column(name="planted", numbers=(), meaning=" ")
    with pytest.raises(ValueError, match="Column: a field needs a text for `measures`"):
        Column(name="planted", numbers=(), measures="")


# ---- What things give off


def nuisance(*emitters: Emitter[Any]) -> Emitted:
    return Emitted(
        name="nuisance",
        meaning="smoke and stench",
        low="Clean",
        high="Foul",
        measures="Smoke",
        emitters=emitters,
    )


def test_what_is_given_off_fades_with_the_distance_and_adds_up() -> None:
    world = new_world()
    settle(world, (100, 150), trade="tanner")
    settle(world, (200, 150), trade="smith")
    settle(world, (300, 150))
    tanners = Emitter(Plot, Emits(strength=0.6, reach=45), lambda plot: plot.trade == "tanner")
    smiths = Emitter(Plot, Emits(strength=0.3, reach=30), lambda plot: plot.trade == "smith")
    outlook = Outlook(world, Fields([nuisance(tanners, smiths)]))
    found = outlook.read("nuisance", Places([(100, 150), (145, 150), (200, 180)]))
    by_hand = [
        0.6 + 0.3 * math.exp(-100 / 30),
        0.6 * math.exp(-1) + 0.3 * math.exp(-55 / 30),
        0.6 * math.exp(-math.hypot(100, 30) / 45) + 0.3 * math.exp(-1),
    ]
    assert np.allclose(found, by_hand)


def test_whatever_no_longer_stands_gives_off_nothing() -> None:
    world = new_world()
    settle(world, (100, 150))
    fields = Fields([nuisance(Emitter(Plot, Emits(strength=1)))])
    here = Places([(100, 150)])
    assert Outlook(world, fields).read("nuisance", here) == [1]
    with act(world) as tx:
        tx.end(world.ask.find(Plot, 0))
    assert Outlook(world, fields).read("nuisance", here) == [0]


def test_an_empty_plot_can_be_left_out() -> None:
    world = new_world()
    with act(world) as tx:
        add_plot(tx, (100, 150), empty=[Vacancy(990, None)])
        add_plot(tx, (300, 150), empty=[Vacancy(980, 990)])
    emitter = Emitter(Plot, Emits(strength=1, reach=1), lambda plot: plot.is_lived_on)
    outlook = Outlook(world, Fields([nuisance(emitter)]))
    assert np.allclose(outlook.read("nuisance", Places([(100, 150), (300, 150)])), [0, 1])
