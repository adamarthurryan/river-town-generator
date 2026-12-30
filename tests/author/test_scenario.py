"""A culture, a context and a scenario as a pack writes them: how they are changed, and a town from them."""

from collections.abc import Iterator

import pytest

from packs.sites import river
from townkit.author import Craft, Culture, Households, Scenario, changed
from townkit.author.culture import parts_of
from townkit.author.scenario import begin_town, put_together
from townkit.common.centres import HEART
from townkit.common.centres import TRADE as TRADE_CENTRE
from townkit.common.households import Household
from townkit.common.kinds import Building
from townkit.common.take_plot import TakePlot
from townkit.common.walking import Errand, Walking
from townkit.kernel.params import parameters_of
from townkit.kernel.reasons import Reason
from townkit.model.turn import Run

from .hamlet import HOME, STRIPS, TIMBER, TRADE, context, culture, scenario

SITE = river.green_valley()


@pytest.fixture
def people() -> Culture:
    return culture(SITE)


def homes(people: Culture) -> Iterator[TakePlot]:
    return (one for one in parts_of(people.sorts) if isinstance(one, TakePlot))


# ---- Changes


def test_a_change_goes_wherever_the_thing_is(people: Culture) -> None:
    people.change(STRIPS, width=(9, 10))
    forms = {id(home.form): home.form for home in homes(people)}
    # Still one object for all, and it is a new one.
    [form] = forms.values()
    assert form is not STRIPS
    assert vars(form)["width"] == (9, 10)
    assert vars(form)["depth"] == STRIPS.depth


def test_a_change_leaves_the_pack_as_it_was(people: Culture) -> None:
    people.change(TIMBER, lasts=(60, 140))
    assert people.materials[0].lasts == (60, 140)
    assert TIMBER.lasts == (45, 130)
    assert culture(SITE).materials[0].lasts == (45, 130)


def test_what_is_not_changed_is_still_a_guess(people: Culture) -> None:
    people.change(TIMBER, lasts=(60, 140))
    guesses = {one.name: one.guess for one in parameters_of(people.materials[0])}
    assert (guesses["lasts"], guesses["left"]) == (False, True)


def test_what_a_function_made_is_found_by_its_name(people: Culture) -> None:
    people.change(people.find(Craft, "fisher"), title="Fishing family")
    assert people.find(Craft, "fisher").title == "Fishing family"
    with pytest.raises(LookupError, match="Did you mean 'fisher'"):
        people.find(Craft, "fishr")


def test_how_people_walk_is_changed_as_the_rest() -> None:
    trade = Errand(to=TRADE_CENTRE, often=0.5)
    people = Culture(name="walkers", materials=(TIMBER,), walking=Walking(errands=(Errand(to=HEART), trade)))
    before = people.walking
    people.change(trade, often=1.0)
    assert [errand.often for errand in people.walking.errands] == [1.0, 1.0]
    assert people.walking is not before
    assert trade.often == 0.5


def test_a_change_is_checked_as_the_first_number_was(people: Culture) -> None:
    with pytest.raises(TypeError, match="Did you mean 'lasts'"):
        people.change(TIMBER, last=(60, 140))
    with pytest.raises(LookupError, match="does not have the Dated"):
        people.change(TRADE, before=2)


def test_a_context_is_changed_into_another() -> None:
    other = changed(context, TRADE, before=0.5)
    assert vars(other.conditions[0])["before"] == 0.5
    assert vars(context.conditions[0])["before"] == 1
    assert other.routes is context.routes


# ---- Put together


def test_keys_begin_with_the_name_of_the_pack() -> None:
    words = put_together(scenario).words()
    assert words(Reason("ford_people.household.home")) == "Room for one more house"
    assert words(Reason("quiet_times.arrivals")) == "They came to find a living"
    # What the vocabulary says by itself has no pack.
    assert words(Reason("people.came")) == "They were here when the town began"


def test_wear_is_made_from_the_materials(people: Culture) -> None:
    assert people.wear().materials == people.materials


def test_there_is_one_people_so_far() -> None:
    with pytest.raises(ValueError, match="has 2 peoples"):
        Scenario(name="Two", site=SITE, context=context, peoples=(culture, culture))


# ---- A town


@pytest.fixture(scope="module")
def town() -> Run:
    run = begin_town(scenario, seed=2)
    run.to_the_end()
    return run


def test_a_town_grows_from_the_hamlet(town: Run) -> None:
    ask = town.world.ask
    assert len(ask.standing(Household)) > 10
    assert len(ask.standing(Building)) > 10


def test_every_reason_in_it_has_its_sentence(town: Run) -> None:
    words = put_together(scenario).words()
    assert all(words(act.why) for act in town.world.history.acts)


def test_it_is_the_same_home_that_the_pack_has(people: Culture) -> None:
    assert people.find(Households, "household").home is HOME
