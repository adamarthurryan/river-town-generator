"""`check`, by mistakes planted one at a time in the hamlet: each is told with its file, its line, what is
valid, and the nearest name there is."""

import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from townkit.author.check import Findings, check
from townkit.author.commands import main

HAMLET = Path(__file__).with_name("hamlet.py")
Plant = Callable[..., Findings]
Swap = tuple[str, str]


@pytest.fixture
def plant(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Plant:
    """Checks the hamlet with some of its text swapped, as the file `planted_....py`."""
    monkeypatch.syspath_prepend(tmp_path)
    file = tmp_path / "planted.py"

    def planted(*swaps: Swap) -> Findings:
        code = HAMLET.read_text(encoding="utf-8")
        for old, new in swaps:
            assert old in code
            code = code.replace(old, new, 1)
        file.write_text(code, encoding="utf-8")
        sys.modules.pop(file.stem, None)
        return check(str(file))

    return planted


def line_of(findings: Findings, number: int = 0) -> str:
    """The text of the line that a refusal names."""
    spot = findings.refusals[number].spot
    assert spot
    return Path(spot.file).read_text(encoding="utf-8").splitlines()[spot.line - 1].strip()


def test_nothing_is_wrong_with_the_hamlet() -> None:
    assert str(check(str(HAMLET))) == "Nothing is wrong."


IMPORTS = "from packs.sites import river\n"
FISHERS_HOME = "home=TakePlot("
CHANGED = (("context = Context(", "quiet = Context("), ("    WearRoad,\n", "    WearRoad,\n    changed,\n"))


def changed_to(how: str) -> tuple[Swap, ...]:
    return (*CHANGED, ("scenario = Scenario(", f"context = changed(quiet, {how})\nscenario = Scenario("))


# What is planted, how the line begins that is named, and what the message has to say.
MISTAKES: dict[str, tuple[tuple[Swap, ...], str, tuple[str, ...]]] = {
    "a misspelt field": (
        (('"flood": guess(-0.2)', '"flod": guess(-0.2)'),),
        FISHERS_HOME,
        ("'flod' is not known", "Did you mean 'flood'?", "the aim 'home.fisher'", "steepness"),
    ),
    "a centre that nobody makes": (
        (('"near.heart": guess(3.2)', '"near.trade": guess(3.2)'),),
        "HOME = TakePlot(",
        ("'near.trade' needs 'centre.trade'", "nobody here makes one", "near.heart"),
    ),
    "an actor's name used twice": (
        (("    return c", '    c.add(Households(name="household", title="more", home=HOME))\n    return c'),),
        'c.add(Households(name="household", title="more", home=HOME))',
        ("the name 'household' already", ".py:100", "`change`"),
    ),
    "a craft's name used twice": (
        (("(fisher(site),)", "(fisher(site), fisher(site))"),),
        "return Craft(",
        ("two crafts", "with the name 'fisher'", "the first at"),
    ),
    "one number for two": (
        (("lasts=guess((45, 130))", "lasts=guess(45)"),),
        "TIMBER = Material(",
        ("Material.lasts must be of type tuple[float, float], not 45", "(one, two)"),
    ),
    "a text for a number": (
        (("guess((7, 12))", '("7", 12)'),),
        "STRIPS = Strips(",
        ("Strips.width must be of type tuple[float, float], not ('7', 12)",),
    ),
    "a number out of range": (
        (("start=1040", "start=1040, spread=-3"),),
        "eras=(Era(",
        ("Era.spread must be 0 or more (years), not -3",),
    ),
    "a missing sentence": (
        (('            because="Room to dry the nets",\n', ""),),
        FISHERS_HOME,
        ("TakePlot", "Missing: because (text)"),
    ),
    "a sentence that nobody reads": (
        (('"walk.heart": "{here}', '"walk.hart": "{here}'),),
        "HOME = TakePlot(",
        ("the reason 'walk.hart' is not known", "Did you mean 'walk.heart'?", "a name that `needs` weighs"),
    ),
    "a sentence of the vocabulary that there is not": (
        (("worn=", 'words={"comers.cam": "From afar"}, worn='),),
        "c = Culture(",
        ("Did you mean 'comers.came'?",),
    ),
    "a craft that gives off a field there is": (
        (
            (
                "share=guess(0.045),",
                'share=guess(0.045),\n        emits=(Emission(name="water", measures="Fish"),),',
            ),
            ("    Craft,\n", "    Craft,\n    Emission,\n"),
        ),
        "emits=(Emission(",
        ("the craft 'fisher' gives off 'water'", "a name of its own"),
    ),
    "a misspelt field in land value": (
        (
            ("worn=", 'land_value=LandValue(needs={"centrality": 1.0, "trafic": 0.1}), worn='),
            ("    FLOW,\n", "    FLOW,\n    LandValue,\n"),
        ),
        "land_value=LandValue(",
        ("its `land_value`: the field 'trafic' is not known", "Did you mean 'traffic'?"),
    ),
    "land value that weighs itself": (
        (
            ("worn=", 'land_value=LandValue(needs={"land_value": 1.0}), worn='),
            ("    FLOW,\n", "    FLOW,\n    LandValue,\n"),
        ),
        "land_value=LandValue(",
        ("its `land_value`: the field 'land_value' is not known",),
    ),
    "a map of a field there is not": (
        (("worn=", 'maps={"land_value": "Land value"}, worn='),),
        "c = Culture(",
        ("its `maps`: the field 'land_value' is not known",),
    ),
    "a field in only_where that is not weighed": (
        (
            (
                '            because="Room to dry the nets",\n',
                '            because="Room to dry the nets",\n            only_where={"watr": 0.2},\n',
            ),
        ),
        FISHERS_HOME,
        ("`only_where`, the field 'watr' is not known", "Did you mean 'water'?"),
    ),
    "a wrong word in braces": (
        (("to {other}", "to {othr}"),),
        "way=WearRoad(",
        ("the fact 'othr' is not known", "Did you mean 'other'?"),
    ),
    "a wrong keyword": (
        (("WearRoad(because=", "WearRoad(becuse="),),
        "way=WearRoad(",
        ("WearRoad: the parameter 'becuse' is not known", "Did you mean 'because'?"),
    ),
    "a material that is not listed": (
        (
            (
                'materials=(TIMBER,), because="Built again on',
                'materials=(Material(name="timbr"),), because="Built again on',
            ),
        ),
        "house=BuildHouse(",
        ("the material 'timbr' is not known", "Did you mean 'timber'?"),
    ),
    "a material made twice": (
        (
            (
                'materials=(TIMBER,), because="Built again on',
                'materials=(Material(name="timber"),), because="Built again on',
            ),
        ),
        "house=BuildHouse(",
        ("the material 'timber' is another `Material` than the culture's", "Make it once"),
    ),
    "a second plot form": (
        ((f"{FISHERS_HOME}\n            form=STRIPS", f"{FISHERS_HOME}\n            form=Strips()"),),
        "form=Strips(),",
        ("a second plot form", "Make it once"),
    ),
    "another way of walking": (
        (
            ("worn=", "walking=Walking(), worn="),
            ("    WearRoad,\n", "    Walking,\n    WearRoad,\n"),
        ),
        "house=BuildHouse(",
        ("its `walking` is another `Walking` than that of the culture 'ford_people'", "make it once"),
    ),
    "a condition that there is not": (
        (('condition="trade"', 'condition="trad"'),),
        "routes=(Route(",
        ("the condition 'trad' is not known", "Did you mean 'trade'?"),
    ),
    "a route that no way in can take": (
        (("routes=(", 'routes=(*(Route(name=f"road {n}", side="west") for n in range(5)), '),),
        "routes=(*(Route(",
        ("no way in on that half of the map that is free", "'any'"),
    ),
    "too few names for places": (
        ((', "Corran", "Dunmoor", "Elder", "Fenwick", "Garth"', ""),),
        "Wayfarers(",
        ("2 different names", "can have 6 ways in"),
    ),
    "nobody who lives there": (
        (('    c.add(Households(name="household"', '    print(Households(name="household"'),),
        "c = Culture(",
        ("has 0 `Households`", "`c.add(...)`"),
    ),
    "a change of what there is not": (
        changed_to("TRADE, befor=2"),
        "context = changed(",
        ("Dated: the parameter 'befor' is not known", "Did you mean 'before'?"),
    ),
    "a change of something elsewhere": (
        changed_to("TIMBER, left=(1, 2)"),
        "context = changed(",
        ("does not have the Material that was made at",),
    ),
    "an import from outside the vocabulary": (
        ((IMPORTS, IMPORTS + "from townkit.model.turn import Run\n"),),
        "from townkit.model.turn import Run",
        ("may not import 'townkit.model.turn.Run'", "python -m townkit describe"),
    ),
    "a word of the vocabulary by a way round": (
        ((IMPORTS, IMPORTS + "from townkit.common.strips import Strips as Rows\n"),),
        "from townkit.common.strips import",
        ("Write `from townkit.author import Strips`",),
    ),
}
# After these, nothing more can be looked at.
STOPPING: dict[str, tuple[tuple[Swap, ...], str, tuple[str, ...]]] = {
    "a side that there is not": (
        (('side="west"', 'side="wst"'),),
        "routes=(Route(",
        ("the side 'wst' is not known", "Did you mean 'west'?"),
    ),
    "a name that the vocabulary does not have": (
        (("    FrontHouse,", "    FrontHose,"),),
        "FrontHose,",
        ("townkit.author: the name 'FrontHose' is not known", "Did you mean 'FrontHouse'?"),
    ),
    "a pack that there is not": (
        ((IMPORTS, "from packs.sites import rivr\n"),),
        "from packs.sites import rivr",
        ("Did you mean 'river'?",),
    ),
    "what is not Python": (
        (("-> Culture:", "-> Culture"),),
        "def culture(",
        ("this is not Python: expected ':'",),
    ),
    "a name that is not defined": (
        (("form=STRIPS", "form=STRIP"),),
        "form=STRIP,",
        ("NameError", "Did you mean: 'STRIPS'?"),
    ),
    "a culture without return": (
        (("    return c\n", ""),),
        "def culture(",
        ("must give a Culture, and gave None", "`return`"),
    ),
    "a people without a comma": (
        (("peoples=(culture,)", "peoples=(culture)"),),
        "scenario = Scenario(",
        ("not the function 'culture'", "with a comma"),
    ),
    "a craft that there is not": (
        (("    return c", '    c.change(c.find(Craft, "fishr"), title="Fishers")\n    return c'),),
        "c.change(",
        ("the Craft 'fishr' is not known", "Did you mean 'fisher'?"),
    ),
    "a file without a scenario": (
        (("scenario = Scenario(", "hamlet = Scenario("),),
        '"""A hamlet',
        ("no `scenario`",),
    ),
}


@pytest.mark.parametrize("name", [*MISTAKES, *STOPPING])
def test_a_planted_mistake_is_told_with_its_line(name: str, plant: Plant) -> None:
    swaps, line, says = (MISTAKES | STOPPING)[name]
    findings = plant(*swaps)
    assert line_of(findings).startswith(line)
    assert not [one for one in says if one not in findings.refusals[0].text], str(findings)
    assert findings.stopped == (name in STOPPING)
    # The same thing is not told twice, but four roads of one line are four, and two houses are two.
    assert len(findings.refusals) == 1 or name in (
        "a route that no way in can take",
        "another way of walking",
    )


ISLAND = (
    (IMPORTS, "from tests.ground.hand_made_sites import island\n"),
    ("river.green_valley()", "island()"),
)
UNASKED = ("    if site.has(FLOW):\n        needs", "    needs")


def test_a_need_that_the_site_cannot_answer(plant: Plant) -> None:
    """The island is no pack, and no road leads to it. So there are two refusals more."""
    findings = plant(*ISLAND, UNASKED)
    [text] = [one.text for one in findings.refusals if "flow.below" in one.text]
    assert "needs 'feature.flow' (water that runs one way), which the site 'island' does not have" in text
    assert "`if site.has(FLOW):`" in text
    assert "flow.below" not in text.partition("Fields here")[2]
    assert not [one for one in plant(*ISLAND).refusals if "flow.below" in one.text]


def test_a_misspelt_field_that_would_not_do_either(plant: Plant) -> None:
    findings = plant(*ISLAND, UNASKED, ('"flow.below"', '"flow.bellow"'))
    [text] = [one.text for one in findings.refusals if "flow.bellow" in one.text]
    assert "Did you mean 'flow.below'? But that needs 'feature.flow'" in text


def test_all_mistakes_are_told_at_once(plant: Plant) -> None:
    findings = plant(
        ('"flood": guess(-0.2)', '"flod": guess(-0.2)'),
        ("WearRoad(because=", "WearRoad(becuse="),
        ('condition="trade"', 'condition="trad"'),
        ("weight=guess(2.0)", "weight=-1"),
    )
    told = str(findings)
    assert all(word in told for word in ("'flood'", "'because'", "'trade'", "Route.weight", "4 mistakes"))


def test_a_mistake_in_a_function_of_another_pack_names_who_called_it(plant: Plant) -> None:
    findings = plant(("green_valley()", 'green_valley(river_shift="far")'))
    told = str(findings.refusals[0])
    assert told.startswith("packs/sites/river.py:")
    assert "(called from " in told


def test_what_was_loaded_with_a_fault_is_not_kept(plant: Plant) -> None:
    before = set(sys.modules)
    plant(("WearRoad(because=", "WearRoad(becuse="))
    assert not [name for name in set(sys.modules) - before if name.startswith("planted")]


def test_a_scenario_that_there_is_not() -> None:
    assert "the scenario 'no_such' is not known" in str(check("no_such"))


def test_a_condition_that_nobody_reads_is_a_note_and_no_mistake(
    plant: Plant, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    unread = (', condition="trade"', "")
    findings = plant(unread)
    assert not findings.refusals
    [note] = findings.notes
    assert "planted.py:" in note
    assert "nobody reads the condition 'trade'" in note
    assert str(findings).startswith("Nothing is wrong.\n\nOnly a note: ")
    assert main(["check", str(tmp_path / "planted.py")]) == 0
    assert "Only a note" in capsys.readouterr().out
    # Beside a mistake it would only be in the way.
    assert not plant(unread, ("weight=guess(2.0)", "weight=-1")).notes
    # The context's own `trade` reads it.
    assert not plant(unread, ('name="quiet_times",', 'name="quiet_times",\n    trade="trade",')).notes


def test_a_craft_that_nobody_takes_up_is_a_note(plant: Plant) -> None:
    findings = plant(("share=guess(0.045),", ""))
    assert not findings.refusals
    [note] = findings.notes
    assert "the craft 'fisher' has a `share` of 0" in note


def test_a_file_outside_the_project_is_told_where_it_may_lie(tmp_path: Path) -> None:
    file = tmp_path / "far_away.py"
    file.write_text(HAMLET.read_text(encoding="utf-8"), encoding="utf-8")
    told = str(check(str(file)))
    assert f"{file} lies outside the project" in told
    assert "Copy it into packs/scenarios/" in told


def test_the_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["check", str(HAMLET)]) == 0
    assert main(["check", "no_such"]) == 1
    assert "1 mistake" in capsys.readouterr().out
