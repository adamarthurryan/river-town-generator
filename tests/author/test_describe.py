"""`describe` says all that a pack can use, and says it briefly."""

import pytest

from townkit import author
from townkit.author.commands import main
from townkit.author.describe import PARTS, describe
from townkit.common.fields import fields_of_every_town
from townkit.kernel.params import parameters_of

# What only a site needs. A site is written after `packs/sites/river.py`, and by its docstrings.
FOR_SITES = """
    Bluff Capability Climate Clock Counts Crossing Effect Feature Field Flow Going Ground Harm Layer Marks
    Numbers Parameters Place Places Process Shore Sight Site Unit WayIn WaysByLand cell_centres cells_at
    fading happens noise param polygons_of slope_of smoothed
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
    assert not [one.name for one in numbers if f"- {one.name}: " not in told]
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
    assert lines[water + 1] == '  - a reader sees "Nearness to open water: 100 of 100"'
    assert lines[water + 2] == "  - reach: 40 m, how far from the water about a third is left"


def test_the_packs_are_named() -> None:
    assert "packs.sites.river" in describe()
    assert "- green_valley(" in describe()


def test_it_can_be_read_in_one_go() -> None:
    assert len(describe().split()) < 5000


def test_the_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["describe"]) == 0
    assert "### TakePlot" in capsys.readouterr().out
