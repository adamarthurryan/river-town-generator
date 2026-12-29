"""How what nature and the times do is told: titles and notes with facts, the words when nothing was hit, the
closing question, and the mark on the time line."""

from dataclasses import replace

import pytest

from tests.model.toy_times import QUIET, Arriving, Earthquake, Plague, by_the_stream
from townkit.common.kinds import Building
from townkit.ground.process import Telling
from townkit.kernel.change import Act
from townkit.model.turn import Run

QUAKE = Telling(
    title="The ground shakes",
    note="Houses down: {lost}.",
    title_none="The ground shakes a little",
    note_none="No house comes down.",
    short="Quake",
    closing="Can you tell which houses are newer than the quake?",
)


def told(run: Run, key: str) -> list[Act]:
    return [act for act in run.world.history.acts if act.why.key == key]


@pytest.mark.parametrize("strength", [1.0, 0.0])
def test_a_process_is_told_with_its_facts_and_the_words_for_nothing_hit(strength: float) -> None:
    quake = Earthquake(each_year=1000, strength=strength, told=QUAKE)
    run = by_the_stream(nature=(quake,), last=1060)
    run.to_the_end()
    acts = told(run, "earthquake")
    assert acts, "it shakes in every turn"
    for act in acts:
        assert act.told and act.told.short and act.told.short.key == "earthquake.short"
        houses = act.told.title.facts["lost"]
        assert isinstance(houses, int)
        hit = houses > 0
        assert hit == (strength > 0 and act.year > 1000)
        assert act.told.title.key == ("earthquake.told" if hit else "earthquake.told_none")
        assert act.told.note and act.told.note.key == ("earthquake.note" if hit else "earthquake.note_none")
        # One that hit nothing asks nothing.
        assert (act.told.closing is not None) == hit


def test_the_houses_it_tells_of_are_those_it_brought_down() -> None:
    quake = Earthquake(each_year=1000, strength=1, told=QUAKE)
    run = by_the_stream(nature=(quake,), last=1060)
    run.to_the_end()
    houses = {house.id for house in run.world.ask.ever(Building)}
    for act in told(run, "earthquake"):
        assert act.told
        assert act.told.title.facts["lost"] == len(houses.intersection(act.ended))


def test_a_process_that_takes_people_tells_how_many_and_has_hit_even_if_no_house_fell() -> None:
    quake = Earthquake(each_year=1000, strength=0, takes=0.5, told=replace(QUAKE, note="Gone: {gone}."))
    run = by_the_stream(nature=(quake,), last=1060)
    run.to_the_end()
    gone = [act.told.title.facts["gone"] for act in told(run, "earthquake") if act.told]
    assert any(isinstance(count, int) and count > 0 for count in gone)
    for act in told(run, "earthquake"):
        assert act.told
        took = act.told.title.facts["gone"]
        assert act.told.title.facts["lost"] == 0
        assert act.told.title.key == ("earthquake.told" if took else "earthquake.told_none")


def test_a_process_told_once_is_told_the_first_time_only() -> None:
    quake = Earthquake(each_year=1000, strength=1, told=replace(QUAKE, every_time=False))
    run = by_the_stream(nature=(quake,), last=1060)
    run.to_the_end()
    assert len(told(run, "earthquake")) > 1
    assert sum(1 for act in told(run, "earthquake") if act.told) == 1


def test_without_a_telling_nothing_is_told() -> None:
    run = by_the_stream(nature=(Earthquake(each_year=1000, strength=1),), last=1030)
    run.to_the_end()
    acts = told(run, "earthquake")
    assert acts
    assert not any(act.told for act in acts)


def test_a_shock_is_told_with_how_many_households_it_took() -> None:
    plague = Plague(
        first=1050,
        last=1050,
        each_year=1000,
        share=(0.5, 0.5),
        told=Telling(title="Plague", note="Households gone: {households}.", short="Plague"),
    )
    run = by_the_stream(context=replace(QUIET, shocks=(Arriving(), plague)), last=1080)
    run.to_the_end()
    [act] = [act for act in told(run, "plague") if act.told]
    assert act.year == 1050
    assert act.told and act.told.note
    gone = act.told.note.facts["households"]
    assert isinstance(gone, int) and gone > 0


def test_its_words_are_sentences_of_the_process() -> None:
    quake = Earthquake(told=QUAKE)
    assert quake.sentences() == {
        "earthquake": quake.because,
        "earthquake.told": "The ground shakes",
        "earthquake.note": "Houses down: {lost}.",
        "earthquake.told_none": "The ground shakes a little",
        "earthquake.note_none": "No house comes down.",
        "earthquake.short": "Quake",
        "earthquake.closing": "Can you tell which houses are newer than the quake?",
    }


def test_a_telling_that_quotes_what_is_not_given_is_refused() -> None:
    with pytest.raises(LookupError, match="households"):
        Earthquake(told=Telling(title="It shakes", note="Households: {households}."))
    with pytest.raises(LookupError, match="lost"):
        Plague(told=Telling(title="Plague", note="Houses: {lost}."))
    with pytest.raises(ValueError, match="title"):
        Earthquake(told=Telling(title=" "))
