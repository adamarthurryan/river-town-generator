"""`describe` says all that a pack can use, and says it briefly."""

from pathlib import Path

import pytest

from townkit import author
from townkit.author.commands import main
from townkit.author.describe import PACKS, PARTS, describe, plain
from townkit.author.guesses import OF_THE_VOCABULARY, guesses_in, walk
from townkit.author.scenario import put_together
from townkit.common.fields import fields_of_every_town
from townkit.kernel.params import guess, parameters_of, spot_of
from townkit.model.fields import Weights

from .hamlet import TIMBER
from .hamlet import scenario as hamlet

# What only a site needs. A site is written after `packs/sites/river.py`, and by its docstrings.
FOR_SITES = """
    Bluff Capability Climate Clock Counts Crossing Effect Feature Field Flow Going Ground GroundChange Harm
    Layer Marks Numbers Parameters Place Places Process Shore Sight Site Unit WayIn WaysByLand cell_centres
    cells_at fading happens noise param polygons_of slope_of smoothed Landing distance_to lines_at
    pieces_of read_between ways_from WeighsLandings Earthquake Struck PER_HUNDRED
""".split()


def test_every_name_of_the_vocabulary_is_described_or_for_sites() -> None:
    told = describe()
    missing = [name for name in author.__all__ if name not in FOR_SITES and name not in told]
    assert not missing


def test_every_number_and_field_is_there() -> None:
    told = describe()
    classes = [one for some in PARTS.values() for one in some if isinstance(one, type)]
    numbers = [one for cls in classes if issubclass(cls, author.Parameters) for one in parameters_of(cls)]
    assert len(numbers) > 50
    # Those that no pack sets stand on one line, by name and value.
    seldom = [f" {one.name} {plain(one.default)} {one.unit}" for one in numbers]
    assert not [
        one.name
        for one, short in zip(numbers, seldom, strict=True)
        if f"- {one.name}: " not in told and short not in told
    ]
    assert not [one.name for one in fields_of_every_town() if one.name not in told]


def test_a_number_has_its_unit_its_meaning_and_its_range() -> None:
    line = "- share: float = 0.5 share (guess): of a lot, that must be left for a plot (from 0 to 1)"
    assert line in describe().splitlines()


def test_what_a_field_needs_and_what_a_sentence_may_name() -> None:
    told = describe()
    [flow] = [line for line in told.splitlines() if line.startswith("- flow.below")]
    assert flow.endswith("Needs FLOW")
    assert "A place far from the water has it too" in flow
    assert "- sentences may name {one}: " in told


def test_how_far_a_field_reaches() -> None:
    lines = describe().splitlines()
    [water] = [number for number, line in enumerate(lines) if line.startswith("- water: ")]
    assert lines[water + 1] == '  - a reader sees "Nearness to water: 100 of 100"'
    assert lines[water + 2] == "  - reach: 40 m, how far from the water about a third is left"


def test_the_packs_are_named() -> None:
    assert "packs.sites.river" in describe()
    assert "- green_valley(" in describe()
    # A pack that is a folder is its `__init__.py`; a folder of packs is none.
    assert "- packs.cultures.maghreb: The people of a North African medina" in describe()
    assert "- packs.cultures: " not in describe()


def test_it_can_be_read_in_one_go() -> None:
    # 5000 until crafts came (4.2), 6100 with compounds (4.3b), 6500 with materials (4.4). Land value (4.5)
    # made room for itself: the numbers of `CutLane` and `Yard` that no pack sets are one line each
    # (`seldom_set`). Splitting, joining and giving back to field (4.6) took some 460 words: the numbers
    # that no pack sets of `FrontHouse`, `Strips`, `BuildHouse`, `FillYard`, `WearRoad`, `FindHeart` and
    # others went on one line too. Shops (4.7) took some 500 words: four classes and a cause. The numbers
    # that no pack sets of the shops and of `FoundCompound` went on one line, and the limit is 7000. The
    # second plot form and its house (4.8) took some 330 words, with their seldom set numbers on one line,
    # and the limit is 7500. What could go next: the long sentences of `Project` and `Aim`, which a pack
    # reads once. What a pack writes logic with, `townkit.author.making`, is not described here. A town's
    # name, its farmland, a craft's work yard and trade on the roads (4.9a) took some 270 words. The Maghreb
    # pack and its tradition (4.9b) are listed among the packs, and each pack adds its lines: the limit was
    # 8000. After 4.9b the packs are not counted, for they grow with every pack and are read only for their
    # names (some 270 words now). What a marked number can do, and `unserved` and kinds of centre, took some
    # 150 words. The limit was 7600, without the packs. The great works (5.1) took some 750 words: three
    # projects (a stronghold, a market place, a bridge), what each draws, `none_stands`, and `LongProject`,
    # which says once what the works have in common. Their numbers that no pack sets are on one line. The
    # limit is 8400. What could go next: the "weighs also" lines, which are long and alike. The wall (5.2)
    # took some 670 words: three projects (`Enclose`, `OpenGate`, `TakeDown`) and three causes, with what
    # no pack sets on one line. Its texts are many, for a wall names its gates and posterns and says why
    # each is there. The limit was 9100. The quay and places overseas (5.9) took some 250 words, and the quay
    # as a works in stretches (`stretch`, `each`, `draws`, its step) some 160 more. The limit was 9600. The
    # oasis (5b) and what is told (5.3: `Telling`, and the closing question of a culture, a scenario, a wall
    # and a quay) took some 200 words, which are texts and cannot be put on one line. The limit was 9900.
    # Households lost at one blow (5.5: `Depopulation`, `evenly` on a shock, and the facts a shock may
    # quote) took some 290 words: the years, the odds and the share are what a context sets. The limit was
    # 10200. Fire, what gives way in a blow and building again after it (5.4) took some 470 words: `Fire`
    # shows what every process has (its name, title and sentences), and its numbers that no pack sets are on
    # one line. Merged, the two came to 10670; the limit was 10700. The wants after a loss (5.8) took some
    # 120 words: the words told when a market place is opened again and when the heart moves, which are
    # texts, and the share of households who leave for good, which a culture may set. The limit was 10800.
    # The conqueror (5.9b) took some 180 words: `TearDown`, whose texts are the old words of a conquest, and
    # three causes (`stood_for`, `gone_for`, `never_gone`), each a line. The limit was 11000. The packs
    # whole (5.10) took some 140 words: a wall along the shore with a sea gate (`sea_gate`), a quay nobody
    # builds along (`plots`), and a waterfront that moves out (`in_front`, and why the old quay ends), each
    # a value a pack sets. The limit is 11200.
    vocabulary, packs, _ = describe().partition(PACKS)
    assert packs
    assert len(vocabulary.split()) < 11200


def test_the_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["describe"]) == 0
    assert "### TakePlot" in capsys.readouterr().out


# ---- --guesses


def test_guesses_are_listed_by_the_line_that_made_them() -> None:
    told = guesses_in(put_together(hamlet))
    lines = told.splitlines()
    numbers = [line for line in lines if line.startswith("- ")]
    assert lines[0].startswith(f"{len(numbers)} numbers that the scenario 'Hamlet' is grown from are guesses")
    spot = spot_of(TIMBER)
    assert spot
    made = lines.index(f"tests/author/hamlet.py:{spot.line}")
    assert lines[made + 1].startswith("- Material.lasts = (45, 130) years: how old")
    assert OF_THE_VOCABULARY in lines
    assert "- Walk.pace = 4800 m (as the default): how far one gets in an hour" in numbers
    assert not [line for line in numbers if ".first = " in line and "Scenario" in line]


def test_a_weight_that_is_a_guess_is_listed() -> None:
    weights = Weights("the craft 'tanner'", {"water": guess(2.0), "near.heart": 1.0})
    assert list(walk(weights, (), None, set())) == [(None, "- the craft 'tanner': the weight of 'water' = 2")]


def test_describe_lists_the_guesses_of_a_scenario(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["describe", "--guesses", str(Path(__file__).with_name("hamlet.py"))]) == 0
    assert "Material.lasts" in capsys.readouterr().out
