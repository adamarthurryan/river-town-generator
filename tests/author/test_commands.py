"""`try`, `look` and `explain` on the hamlet: what they say of it, and that they change nothing by looking."""

import re
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from townkit.author import Aim, BuildHouse, Context, Culture, Dated, FrontHouse, MapSize, above, trial
from townkit.author.commands import main, seeds_in
from townkit.author.explain import Choices, explain
from townkit.author.growing import NotGrownError, grow
from townkit.author.look import look
from townkit.author.scenario import Scenario, begin_town, put_together
from townkit.author.trial import Tally, try_out
from townkit.common.households import Household, Households
from townkit.common.kinds import Heart, Plot
from townkit.common.wear_road import Wayfarers
from townkit.ground.site import Site
from townkit.kernel.export import save
from townkit.kernel.params import made_anew
from townkit.kernel.world import World

from .hamlet import TIMBER, culture
from .hamlet import scenario as hamlet

HAMLET = str(Path(__file__).with_name("hamlet.py"))
EARLY = 1030
"""A year in which the hamlet is small and grows fast."""

COARSE = MapSize(width=1100, height=800, cell=10)
"""The land is made in a quarter of the time."""
scenario = made_anew(hamlet, {"size": COARSE}, None)


def with_other(**given: object) -> Scenario:
    return made_anew(scenario, given, None)


def saved(world: World, path: Path) -> str:
    save(world, path, put_together(scenario).words())
    return path.read_text(encoding="utf-8")


def test_a_town_is_the_same_when_somebody_looks_on(tmp_path: Path) -> None:
    towns = [grow(scenario, 2, scenario.last, watcher) for watcher in (Choices(), Tally())]
    alone = begin_town(scenario, 2)
    alone.to_the_end()
    [first, second, third] = [saved(run.world, tmp_path / "town.json") for run in (*towns, alone)]
    assert first == second == third


def test_an_earlier_year_is_that_of_the_whole_town() -> None:
    whole = grow(scenario, 1, scenario.last).world.ask.stood_in(Plot, EARLY)
    early = grow(scenario, 1, EARLY + 2).world
    assert early.year == EARLY
    assert [plot.id for plot in early.ask.standing(Plot)] == [plot.id for plot in whole]


# ---- try


def test_try_counts_the_same_as_the_town(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["try", HAMLET, "--seeds", "1,3", "--until", str(EARLY)]) == 0
    told = capsys.readouterr().out
    worlds = [grow(hamlet, seed, EARLY).world for seed in (1, 3)]
    plots = [len(world.ask.standing(Plot)) for world in worlds]
    assert f"{''.join(f'{count:>9}' for count in plots)}  plots\n" in told
    fishers = [sum(bool(one.craft) for one in world.ask.standing(Household)) for world in worlds]
    assert f"{''.join(f'{count:>9}' for count in fishers)}  of these of the craft 'fisher'\n" in told
    others = [count - fisher for count, fisher in zip(plots, fishers, strict=True)]
    assert f"{''.join(f'{count:>9}' for count in others)}  household.home, by `take_plot`\n" in told
    assert '- household.home: "Room for one more house"' in told


def test_try_counts_what_decided_in_each_choice_of_a_place() -> None:
    told, _ = try_out(scenario, [1], EARLY)
    counted = told.partition("What decided between places")[2].partition("Fell or ended")[0]
    homes = [line.split() for line in counted.splitlines() if "household.home" in line]
    by_name: Counter[str] = Counter()
    for count, _, name in homes:
        by_name[name] += int(count)
    world = grow(scenario, 1, EARLY).world
    decided = [plot.cause.decided.name for plot in world.ask.ever(Plot) if plot.cause.decided]
    assert by_name == Counter(decided)
    # The roads are weighed too, but only for which comes first.
    assert "travellers.way" not in counted


def test_try_says_what_cost_time_and_it_adds_up_to_the_seconds_to_grow_it() -> None:
    told, _ = try_out(scenario, [1], EARLY)
    grown = float(next(line for line in told.splitlines() if "seconds to grow it" in line).split()[0])
    spent = told.partition("Seconds spent, the")[2].partition("\n\n")[0].splitlines()[2:]
    assert any(line.endswith("household.home, by `take_plot`") for line in spent)
    assert any(line.endswith("household.home, seeing what is lacked") for line in spent)
    assert spent[-1].endswith("the rest, and beginning the town")
    assert sum(float(line.split()[0]) for line in spent) == pytest.approx(grown, abs=0.1 * len(spent))


def test_a_craft_that_nobody_takes_can_be_seen(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["try", HAMLET, "--as", "fisher", "--seeds", "1", "--until", str(EARLY)]) == 0
    told = capsys.readouterr().out
    assert "Hamlet as fisher, 1000 to 1030" in told
    assert '"Built for a fisher"' in told.partition("Sentences never given")[0]
    assert "nobody has the craft" not in told
    file = tmp_path / "fishers.png"
    typed = ["look", HAMLET, "--as", "fisher", "--year", str(EARLY), "--out", str(file)]
    assert main(typed) == 0
    assert file.is_file()


def test_try_warns_of_what_nobody_reads_or_ever_wants() -> None:
    def with_hopes(site: Site) -> Culture:
        people = culture(site)
        household = people.find(Households, "household")
        rebuild = BuildHouse(form=FrontHouse(), materials=(TIMBER,), because="Never seen")
        people.change(household, aims=(Aim(name="hope", project=rebuild, when=above("trade", 99)),))
        return people

    weather = Dated(name="weather", meaning="how wet it is, next to today")
    context = made_anew(scenario.context, {"conditions": (*scenario.context.conditions, weather)}, None)
    told, _ = try_out(with_other(peoples=(with_hopes,), context=context), [1], EARLY)
    assert "nobody reads the condition 'weather'" in told
    assert "nobody reads the condition 'trade'" not in told
    assert "'household.hope' was never wanted. It would be when this is so: trade is above 99" in told


def test_try_says_that_nobody_came() -> None:
    quiet = Context(name="quiet", conditions=scenario.context.conditions, routes=scenario.context.routes)
    told, all_grew = try_out(with_other(context=quiet), [1], EARLY)
    assert all_grew
    assert "seed 1: nobody came to live here" in told


def test_try_asks_the_town_rules() -> None:
    told, _ = try_out(scenario, [1], EARLY)
    assert "What the town rules found (tests/rules.py):\n- nothing" in told
    assert "breaks the town rules" not in told


def test_try_warns_of_what_the_town_rules_find(monkeypatch: pytest.MonkeyPatch) -> None:
    def problems(_: object) -> list[SimpleNamespace]:
        return [
            SimpleNamespace(rule="ways_out", year=1020 + one, text=f"plot {one} has no way out")
            for one in range(7)
        ]

    def from_file(path: Path) -> Path:
        return path

    rules = SimpleNamespace(from_file=from_file, problems=problems)
    monkeypatch.setattr(trial, "town_rules", lambda: rules)
    told, _ = try_out(scenario, [1], EARLY)
    assert "- seed 1 breaks the town rules 7 times: see below" in told
    assert "- seed 1: ways_out, 1024: plot 4 has no way out" in told
    assert f"- seed 1: and {7 - trial.BROKEN_LINES} more" in told


def test_try_says_when_the_town_rules_are_not_there(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(trial, "town_rules", lambda: None)
    told, _ = try_out(scenario, [1], EARLY)
    assert "- not asked, for there is no" in told


def test_who_finds_nothing_is_told_with_the_reason() -> None:
    """A place must score so much here that few will do."""

    def picky(site: Site) -> Culture:
        people = culture(site)
        people.change(people.find(Households, "household").home, least=1.5)
        return people

    choosy = with_other(peoples=(picky,))
    told, _ = try_out(choosy, [1], EARLY)
    assert "household.home, nothing found: none of the options left scores 1.5" in told
    world = grow(choosy, 1, EARLY).world
    without = next(one for one in world.history.acts[-1].added)
    assert "It has no home. In 1030 nothing was found for `household.home`" in explain(
        choosy, 1, entry_id=without, year=EARLY
    )


def test_a_seed_that_gives_no_town_is_told() -> None:
    def far_off(site: Site) -> Culture:
        people = culture(site)
        people.change(people.find(Wayfarers, "travellers").halt, within=0)
        return people

    nowhere = with_other(peoples=(far_off,))
    with pytest.raises(NotGrownError, match="Seed 1: no town can begin.\n.*no road passes"):
        grow(nowhere, 1, EARLY)
    told, all_grew = try_out(nowhere, [2])
    assert not all_grew
    assert "Seed 2: no town can begin" in told


# ---- look


def test_look_writes_a_picture_and_names_it(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file = tmp_path / "new" / "near.png"
    typed = ["look", HAMLET, "--year", str(EARLY), "--field", "near.heart", "--close", "--out", str(file)]
    assert main(typed) == 0
    told = capsys.readouterr().out
    [heart] = grow(hamlet, 1, EARLY).world.ask.standing(Heart)
    assert told.startswith(str(file))
    assert f"The heart is at {heart.geom.x:.0f},{heart.geom.y:.0f}." in told
    with Image.open(file) as picture:
        assert picture.width > 1000


def test_the_picture_goes_where_its_name_says(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    look(scenario, 1, EARLY)
    assert (tmp_path / "looks" / f"hamlet-1-{EARLY}.png").is_file()


# ---- explain


@pytest.fixture(scope="module")
def plot() -> Plot:
    """One that was taken for the reason that decided."""
    plots = grow(scenario, 1, EARLY).world.ask.standing(Plot)
    return next(one for one in plots if one.cause.key.endswith("near.heart"))


def test_explain_has_the_table_of_the_choice(plot: Plot) -> None:
    told = explain(scenario, 1, entry_id=plot.id, year=EARLY)
    assert '"Nearness on foot to the middle of the town: ' in told
    assert "`near.heart` set it apart most" in told
    rows = {line.split()[0]: line.split()[1:] for line in told.splitlines() if line.startswith("  ")}
    assert {"near.heart", "walk.heart", "steepness", "flood", "taste"} <= rows.keys()
    # The numbers must agree with each other: weight x (here - average) is the lead, and the leads add up.
    weight, here, _, average, lead = map(float, rows["near.heart"])
    assert weight * (here - average) == pytest.approx(lead, abs=0.04)
    here, following, average, lead = map(float, rows["score"])
    assert here >= following
    assert here - average == pytest.approx(lead, abs=0.02)


def test_a_place_an_id_and_the_house_there_give_the_same(plot: Plot) -> None:
    middle = plot.geom.representative_point()
    by_place = explain(scenario, 1, at=(middle.x, middle.y), year=EARLY)
    assert by_place == explain(scenario, 1, entry_id=plot.id, year=EARLY)
    house = re.search(r"- Building (\d+)", by_place)
    assert house
    assert by_place == explain(scenario, 1, entry_id=int(house[1]), year=EARLY)


# ---- What is typed


def test_a_mistake_is_told_as_by_check(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file = tmp_path / "planted_try.py"
    file.write_text(Path(HAMLET).read_text(encoding="utf-8").replace('"steepness"', '"steepnes"', 1))
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(tmp_path)
        assert main(["check", str(file)]) == 1
        by_check = capsys.readouterr().out
        for typed in (["try"], ["look"], ["explain", "--id", "1"]):
            assert main([typed[0], str(file), *typed[1:]]) == 1
            assert capsys.readouterr().out == by_check
    assert "Did you mean 'steepness'?" in by_check


@pytest.mark.parametrize(
    ("typed", "says"),
    [
        (["look", HAMLET, "--year", "1300"], "runs from 1000 to 1100"),
        (["look", HAMLET, "--field", "near.hart", "--year", "1000"], "Did you mean 'near.heart'?"),
        (["try", HAMLET, "--as", "fishr"], "Did you mean 'fisher'?"),
        (["explain", HAMLET, "--id", "9999", "--year", "1000"], "nothing has the id 9999"),
        (["explain", HAMLET, "--at", "20,20", "--year", "1000"], "nothing stands at 20,20"),
    ],
)
def test_what_cannot_be_answered(typed: list[str], says: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(typed) == 2
    assert says in capsys.readouterr().out


def test_seeds() -> None:
    assert seeds_in("1-3") == [1, 2, 3]
    assert seeds_in("4,1-2,2") == [4, 1, 2]
