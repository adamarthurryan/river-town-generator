"""Projects are weighed, chosen, carried out and given a reason, with no town but a few hand-made places."""

from dataclasses import replace
from typing import Any, ClassVar

import pytest

from tests.model.small_world import Column as Planted
from tests.model.small_world import crossroads, new_world, settle
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from tests.model.toy_projects import BuildChapel, Lot, TakePlace
from townkit.author.growing import why_nothing
from townkit.common.centres import FAITH, TRADE
from townkit.common.fields import fields_of_every_town, homes
from townkit.common.households import Household, Households, home_of, homes_agree
from townkit.common.kinds import Compound, Heart, Plot, Quay
from townkit.ground.field import Places
from townkit.kernel.capabilities import check_contracts
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Measured, Sentences
from townkit.kernel.views import View
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Aim, Body
from townkit.model.causes import Eyes, none_stands
from townkit.model.fields import Fields, Weights
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Column, Options, Project
from townkit.model.pursue import Attempt, Table, Watcher, list_options, pursue
from townkit.model.wants import Want, gather


class Pick(Project[str]):
    """Takes one of a few planted options, and leaves a compound for it. Some cannot be carried out."""

    name: str = "pick"
    because: str = "One was wanted"
    own: ClassVar[tuple[Column, ...]] = (
        Column("price", guess(-1.0), "what it costs", "Price"),
        Column("size", 1.0, "how large it is", "Size"),
    )

    what: tuple[str, ...]
    prices: tuple[float, ...] = param((), "points", "of each option")
    sizes: tuple[float, ...] = param((), "points", "of each option")
    impossible: tuple[str, ...] = ()
    lasts: float = param(1.0, "years", "how long each takes")

    def options(self, case: Case) -> Options[str]:
        places = Places([(100 + 20 * number, 200) for number in range(len(self.what))])
        return Options(self.what, places, {"price": self.prices, "size": self.sizes})

    def years(self, option: str) -> float:
        return self.lasts

    def carry_out(self, tx: Transaction, chosen: Chosen[str]) -> None:
        settle_it(tx, chosen.option)
        if chosen.option in self.impossible:
            tx.give_up("it is planted")


def settle_it(tx: Transaction, title: str) -> None:
    [plot] = tx.ask.standing(Plot)
    tx.add(Compound, geom=plot.geom, title=title, road=0)


def wanting(project: Project[str], *numbers: Planted) -> tuple[World, Eyes, Want]:
    """A commune that wants something by this project. There are only the fields that are planted."""
    world = new_world()
    settle(world, (300, 250))
    aim = Aim(name="something", project=project, when=none_stands(Quay))
    founded(world, Body(name="commune", title="the commune", aims=(aim,)))
    eyes = Eyes(world.ask, Outlook(world, Fields(numbers)))
    [want] = gather(eyes)
    return world, eyes, want


def picked(project: Project[str], *numbers: Planted) -> tuple[str, str] | None:
    """What was taken, and the key of the reason."""
    done = pursue(*wanting(project, *numbers))
    return (done[0].option, done[0].reason.key) if done else None


def told(project: Project[str], *numbers: Planted) -> str:
    """The sentence for what was taken."""
    world, eyes, want = wanting(project, *numbers)
    [done] = pursue(world, eyes, want)
    words = Sentences()
    words.add("a test", ActorSorts("a test", [want.actor.sort]).sentences())
    return words(done.reason)


# ---- Choosing


def test_the_best_is_taken_by_columns_and_fields_together() -> None:
    of = ("a", "b", "c")
    assert picked(Pick(what=of, prices=(1, 5, 9), sizes=(2, 7, 9))) == ("b", "commune.something.size")
    # A pack can weigh a column otherwise, and add a field.
    dear = Pick(what=of, prices=(1, 5, 9), sizes=(2, 7, 9), needs={"price": -2.0})
    assert picked(dear) == ("a", "commune.something.price")
    sunny = Pick(what=of, prices=(1, 5, 9), sizes=(2, 7, 9), needs={"sun": 5.0})
    assert picked(sunny, Planted(name="sun", numbers=(0, 0, 1))) == ("c", "commune.something.sun")


def test_nothing_is_recorded_if_there_is_no_option_or_none_is_worth_it() -> None:
    for project in (Pick(what=()), Pick(what=("a",), prices=(3,), sizes=(1,), least=0)):
        world, eyes, want = wanting(project)
        before = len(world.history.acts)
        assert pursue(world, eyes, want) == []
        assert len(world.history.acts) == before


def test_only_where_a_field_is_high_enough_is_there_an_option() -> None:
    sun = Planted(name="sun", numbers=(0.2, 0.6, 0.4))
    project = Pick(what=("a", "b", "c"), prices=(0, 0, 0), sizes=(9, 1, 5), needs={"sun": 1.0})
    assert picked(project, sun) == ("a", "commune.something.size")
    shady = Pick(
        what=("a", "b", "c"), prices=(0, 0, 0), sizes=(9, 1, 5), needs={"sun": 1.0}, only_where={"sun": 0.4}
    )
    # Much size does not make up for too little sun.
    assert picked(shady, sun) == ("c", "commune.something.size")


def test_if_no_place_would_do_nothing_is_done_and_whoever_looks_on_is_told() -> None:
    attempts: list[Attempt] = []

    class Notes(Watcher):
        def tried(self, attempt: Attempt) -> None:
            attempts.append(attempt)

    project = Pick(what=("a", "b"), prices=(0, 0), sizes=(9, 1), needs={"sun": 1.0}, only_where={"sun": 0.5})
    world, eyes, want = wanting(project, Planted(name="sun", numbers=(0.2, 0.4)))
    assert pursue(world, eyes, want, Notes()) == []
    [attempt] = attempts
    assert attempt.best is None
    assert why_nothing(attempt) == "no place would do, only where sun is 0.5 or more"


def test_only_where_names_a_field_that_is_weighed() -> None:
    with pytest.raises(LookupError, match="`only_where`, the field 'sun' is not known"):
        Pick(what=("a",), only_where={"sun": 0.5})
    with pytest.raises(LookupError, match="`only_where`, the field 'size' is not known"):
        Pick(what=("a",), only_where={"size": 0.5})


def test_if_one_gives_up_the_next_is_tried_and_only_that_is_recorded() -> None:
    project = Pick(what=("a", "b", "c"), prices=(0, 0, 0), sizes=(9, 8, 7), impossible=("a", "b"))
    world, eyes, want = wanting(project)
    before = len(world.history.acts)
    [done] = pursue(world, eyes, want)
    assert done.option == "c"
    assert [one.title for one in world.ask.ever(Compound)] == ["c"]
    assert len(world.history.acts) == before + 1
    # A body wants one, and has it. It is not tried for more.
    assert world.history.acts[-1].by.name == "the commune"


def test_whoever_looks_on_is_told_of_each_attempt() -> None:
    told: list[tuple[str | None, str | None]] = []

    class Notes(Watcher):
        def tried(self, attempt: Attempt) -> None:
            told.append((attempt.reason.key if attempt.reason else None, attempt.given_up))
            if attempt.best:
                # What it was weighed with stays as it was, and its lines still lead to those of the table.
                assert attempt.best.rows[attempt.best.place] == attempt.best.row

    project = Pick(what=("a", "b"), prices=(0, 0), sizes=(9, 8), impossible=("a",))
    world, eyes, want = wanting(project)
    pursue(world, eyes, replace(want, lacking=2), Notes())
    [(_, first), (_, second), nothing] = told
    assert first
    assert second is None
    assert nothing == (None, None)


def test_who_lacks_two_things_at_once_does_both_the_better_first() -> None:
    """As travellers do, who are no single crew. Each is an act of its own."""
    world, eyes, want = wanting(Pick(what=("a", "b", "c"), prices=(0, 0, 0), sizes=(7, 9, 8)))
    before = len(world.history.acts)
    done = pursue(world, eyes, replace(want, lacking=2))
    assert [one.option for one in done] == ["b", "c"]
    assert len(world.history.acts) == before + 2


# ---- The reason


def test_the_reason_is_what_set_the_winner_apart_and_not_its_largest_share() -> None:
    texts = {"size": "It is large", "price": "It is cheap"}
    project = Pick(what=("a", "b"), prices=(1, 9), sizes=(10, 10), because_of=texts)
    [done] = pursue(*wanting(project))
    assert (done.option, done.reason.key) == ("a", "commune.something.price")
    # The numbers are there as they were weighed, whatever the pack says of them.
    assert done.reason.decided == Measured("price", 1, 5)


def test_the_strongest_reason_is_given_though_the_place_is_poor() -> None:
    project = Pick(what=("a", "b"), prices=(0, 0), sizes=(0, 0), needs={"sun": 1.0})
    # The sunnier of two dark places is taken for its sun.
    assert told(project, Planted(name="sun", numbers=(0.1, 0.3))) == "Planted: 0.3, average 0.2"
    shunned = Pick(what=("a", "b"), prices=(0, 0), sizes=(0, 0), needs={"sun": -1.0})
    assert told(shunned, Planted(name="sun", numbers=(0.7, 0.9))) == "Planted: 0.7, average 0.8"


def test_a_pack_may_word_what_decided() -> None:
    texts = {"size": "{here} large, and {average} elsewhere"}
    project = Pick(what=("a", "b"), prices=(0, 0), sizes=(1, 4), because_of=texts)
    assert told(project) == "4 large, and 2.5 elsewhere"
    with pytest.raises(LookupError, match="the fact 'hare' is not known. Did you mean 'here'"):
        Pick(what=("a",), because_of={"size": "{hare} large"})


def test_with_one_option_or_all_alike_nothing_decided() -> None:
    texts = {"size": "It is large"}
    assert picked(Pick(what=("a",), prices=(0,), sizes=(9,), because_of=texts)) == ("a", "commune.something")
    alike = Pick(what=("a", "b"), prices=(0, 0), sizes=(9, 9), because_of=texts)
    assert picked(alike) == ("a", "commune.something")


class PickWithoutPlaces(Pick):
    """What it weighs only says which comes first."""

    def options(self, case: Case) -> Options[str]:
        table = super().options(case)
        return Options(table.what, own=table.own)


def test_what_is_no_choice_between_places_has_the_general_reason() -> None:
    [done] = pursue(*wanting(PickWithoutPlaces(what=("a", "b"), prices=(1, 9), sizes=(0, 0))))
    assert (done.option, done.reason.key, done.reason.decided) == ("a", "commune.something", None)


# ---- A cohort

PLACE = TakePlace(
    needs={"near.heart": 4.0, "neighbours": 0.5, "traffic": 0.4},
    because_of={"near.heart": "Close to the middle of the town", "traffic": "On a busy street"},
)
PEOPLE = Households(name="household", title="household", home=PLACE)
SORTS = ActorSorts("the culture 'small'", [PEOPLE])


def test_each_of_a_cohort_takes_a_place_the_richest_first() -> None:
    world = crossroads(checks=[homes_agree])
    cohort = founded(world, PEOPLE)
    came = arrive(world, cohort, 6)
    done = respond(world, SORTS)
    assert len(done) == 6
    means = [one.who.means for one in done if isinstance(one.who, Household)]
    assert means == sorted(means, reverse=True)
    assert all(home_of(world.ask, one) for one in came)
    assert gather(eyes_of(world, SORTS)) == []
    # Each took what was the best for him, by the scores as they were then.
    assert len({one.option for one in done}) == 6


def test_what_a_neighbour_did_is_seen_at_once_and_what_is_held_is_not() -> None:
    world = crossroads()
    cohort = founded(world, PEOPLE)
    arrive(world, cohort, 2)
    eyes = eyes_of(world, SORTS)
    [want] = gather(eyes)
    table = list_options(world, eyes, want, PLACE)
    before = table.values.copy()
    settle(world, table.options.what[0].middle)
    table.look_again()
    changed = (table.values != before).any(axis=0)
    assert [name for name, one in zip(table.names, changed, strict=True) if one] == ["neighbours"]


def test_more_people_than_places_leaves_some_without() -> None:
    picky = TakePlace(needs={"near.heart": 1.0}, least=0.8)
    people = Households(name="household", title="household", home=picky)
    sorts = ActorSorts("a test", [people])
    world = crossroads()
    arrive(world, founded(world, people), 40)
    done = respond(world, sorts)
    assert 0 < len(done) < 40
    assert min(one.score for one in done) >= 0.8
    [want] = gather(eyes_of(world, sorts))
    assert want.count == 40 - len(done)


class ByMeans(TakePlace):
    """The rich want to be near the middle, and the poor do not care."""

    def weights_for(self, who: Group) -> Weights:
        rich = isinstance(who, Household) and who.means > 0.5
        return Weights(str(self), {"near.heart": 1.0 if rich else 0.0, "water": 0.0 if rich else 1.0})


def test_members_may_weigh_the_same_fields_differently() -> None:
    project = ByMeans(needs={"near.heart": 1.0, "water": 0.0})
    people = Households(name="household", title="household", home=project)
    world = crossroads()
    arrive(world, founded(world, people), 12)
    done = respond(world, ActorSorts("a test", [people]))
    rich = [one for one in done if isinstance(one.who, Household) and one.who.means > 0.5]
    poor = [one for one in done if one not in rich]
    assert rich
    assert poor
    assert max(one.option.middle[1] for one in poor) < max(one.option.middle[1] for one in rich)


class PickOwn(Pick):
    """Each may only take what is for him, and the last option is for nobody here."""

    def options(self, case: Case) -> Options[str]:
        table = super().options(case)
        return Options(table.what, table.places, table.own, only_for=[*case.want.members, *self.others(case)])

    def others(self, case: Case) -> list[Group]:
        return [case.want.actor] * (len(self.what) - len(case.want.members))


def test_an_option_may_be_for_one_member_only() -> None:
    world, eyes, want = wanting(PickOwn(what=("a", "b"), prices=(0, 0), sizes=(1, 9)))
    [done] = pursue(world, eyes, want)
    assert (done.option, done.who) == ("b", want.actor)
    with pytest.raises(ValueError, match="2 options cannot be for 1 members"):
        Options(("a", "b"), only_for=[want.actor])


class Muddled(TakePlace):
    def weights_for(self, who: Group) -> Weights:
        return Weights(str(self), {"water": 1.0})


def test_a_member_who_weighs_something_else_is_refused() -> None:
    people = Households(name="household", title="household", home=Muddled(needs={"near.heart": 1.0}))
    world = crossroads()
    arrive(world, founded(world, people), 1)
    with pytest.raises(ValueError, match=r"whoever chooses must weigh \('near.heart',\)"):
        respond(world, ActorSorts("a test", [people]))


# ---- With no town, and what a pack got wrong


def test_a_project_can_be_tried_with_no_town() -> None:
    """The table alone: three places on bare land, and nobody who does anything."""
    world, eyes, want = wanting(Pick(what=()))
    project = TakePlace(needs={"sun": 2.0})
    eyes = Eyes(world.ask, Outlook(world, Fields([Planted(name="sun", numbers=(1, 3, 2))])))
    what = [Lot((100.0 * number, 200), (100.0 * number, 200), 0) for number in (1, 2, 3)]
    options = Options(what, Places([lot.middle for lot in what]))
    table = Table(project, Case(eyes, want, world.rng("a test", "options")), options)
    best = table.best(want.actor, project.weights)
    assert best is not None
    assert best.row == 1
    assert best.scores.total.tolist() == [2, 6, 4]


def test_mistakes_of_a_project_are_refused_by_name() -> None:
    with pytest.raises(
        LookupError, match="the project 'pick': the reason 'prize' is not known. Did you mean"
    ):
        Pick(what=("a",), because_of={"prize": "It is cheap"})
    with pytest.raises(ValueError, match="needs a name and a sentence in `because`"):
        Pick(what=("a",), because="")
    with pytest.raises(ValueError, match="takes 12 years, which is longer than a turn"):
        picked(Pick(what=("a",), prices=(0,), sizes=(0,), lasts=12))
    with pytest.raises(ValueError, match="the column 'price' needs a finite number for each"):
        picked(Pick(what=("a", "b"), prices=(0,), sizes=(0, 0)))
    with pytest.raises(LookupError, match="the project 'pick': the field 'sin' is not known"):
        picked(
            Pick(what=("a",), prices=(0,), sizes=(0,), needs={"sin": 1.0}), Planted(name="sun", numbers=())
        )
    with pytest.raises(ValueError, match="2 options cannot have 1 places"):
        Options(["a", "b"], Places([(0, 0)]))


def test_what_all_projects_of_a_people_need_is_known_before_a_town_is_grown() -> None:
    craft = TakePlace(needs={"near.trade": 1.0})
    chapel = Aim(name="chapel", project=BuildChapel(needs={"near.heart": 1.0}), when=none_stands(Heart))
    people = Households(name="household", title="household", home=craft, aims=(chapel,))
    sorts = ActorSorts("a test", [people])
    fields = Fields(fields_of_every_town())
    with pytest.raises(LookupError, match="the aim 'home' needs 'centre.trade'") as refusal:
        check_contracts(sorts.contracts(fields))
    assert f"{TRADE}" in str(refusal.value)
    assert "'centre.faith' by the project 'build_chapel', for the actor 'household'" in str(refusal.value)
    assert FAITH.name in str(refusal.value)
    used = fields.used_by(*sorts.weights())
    assert [field.name for field in used] == ["near.trade", "near.heart"]
    words = Sentences()
    words.add("a test", sorts.sentences())
    assert set(sorts.sentences()) == {
        "household.home",
        "household.home.near.trade",
        "household.chapel",
        "household.chapel.near.heart",
        "household.chapel.step",
        "household.chapel.done",
        "household.chapel.given_up",
        # Every people's households want a way out, and a way to a yard, in the common words.
        "household.way_out",
        "household.way_out.left",
        "household.way_to_yard",
        "household.way_to_yard.left",
    }


class ReadsHomes(TakePlace):
    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (homes,)


def test_the_maps_that_projects_ask_for_are_held_by_the_outlook() -> None:
    people = Households(name="household", title="household", home=ReadsHomes())
    sorts = ActorSorts("a test", [people])
    assert sorts.reads() == [homes]
    assert len(eyes_of(crossroads(), sorts).outlook.view(homes)) == 0
