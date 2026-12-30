"""What `try`, `look` and `explain` share: a scenario that is sound, and a town grown from it to some year.

The same seed gives the same town, to whatever year it is grown. So a command grows the town anew each time,
and no file has to be kept in step with a pack that changes.
"""

from contextlib import suppress
from typing import Any

from townkit.common.beginning import SENTENCES
from townkit.common.households import Households
from townkit.ground.site import Site
from townkit.kernel.names import not_known
from townkit.kernel.params import made_anew, spot_of
from townkit.kernel.refusals import gathering
from townkit.model.pursue import NOBODY, Attempt, Watcher
from townkit.model.turn import Run
from townkit.model.wants import Want

from .check import Findings, StoppedError, check, load, module_of, refused_with_its_line
from .culture import Culture
from .scenario import Scenario, begin_town


class WrongAskError(Exception):
    """What was typed asks for something that is not there, such as a year before the town."""


class NotGrownError(Exception):
    """Something is wrong with the scenario, or with this seed of it. The text is as from `check`."""


def sound_scenario(name: str, craft: str | None = None) -> Scenario:
    """The scenario, if `check` finds nothing wrong with it. With a craft, all who come live by that."""
    findings = check(name)
    if findings.refusals:
        raise NotGrownError(str(findings))
    scenario = load(module_of(name))
    return all_as(scenario, craft) if craft else scenario


def all_as(scenario: Scenario, craft: str) -> Scenario:
    """The same, but whoever comes seeks a home, builds, and cuts a lane of their own, as those of one craft
    do. It shows where they would live if there were many of them."""
    [people] = scenario.peoples

    def with_one_home(site: Site) -> Culture:
        culture = people(site)
        [households] = (one for one in culture.sorts if isinstance(one, Households))
        try:
            chosen = households.find_craft(craft)
        except LookupError as error:
            raise WrongAskError(str(error)) from None
        given = {"home": chosen.home, "crafts": (), "way": chosen.way, "way_margin": chosen.way_margin}
        culture.change(households, **given)
        return culture

    given = {"name": f"{scenario.name} as {craft}", "peoples": (with_one_home,)}
    return made_anew(scenario, given, spot_of(scenario))


def year_in(scenario: Scenario, year: int | None) -> int:
    """A year of the town. If none is asked for it is the last."""
    if year is None:
        return scenario.last
    if not scenario.first <= year <= scenario.last:
        raise WrongAskError(f"{scenario} runs from {scenario.first} to {scenario.last}, so not to {year}")
    return year


def grow(scenario: Scenario, seed: int, year: int, watcher: Watcher = NOBODY) -> Run:
    """The town as it is in that year, or at the last turn before it. `check` tries the lands of three seeds.
    On that of another seed there may be too few ways in, or no place to begin, and that is said here."""
    run: Run | None = None
    with gathering() as found, suppress(StoppedError), refused_with_its_line(spot_of(scenario)):
        run = begin_town(scenario, seed, watcher)
    if run is None or found:
        raise NotGrownError(f"Seed {seed}: no town can begin.\n{Findings(tuple(found), run is None)}")
    run.until(year)
    return run


# ---- In words


def field_name(run: Run, name: str) -> str:
    """The name of a field that is there."""
    known = [field.name for field in run.fields]
    if name not in known:
        raise WrongAskError(not_known("the field", name, known))
    return name


def aim_of(want: Want) -> str:
    """Whose want it is and what for, without the name of the culture: `household.home`."""
    return without_pack(want.actor.sort.reason_key(want.aim))


def without_pack(key: str) -> str:
    """A key without the name of its culture, context or site, which stands before all of theirs. What the
    vocabulary says by itself has none."""
    return key if key in SENTENCES else key.partition(".")[2]


def why_nothing(attempt: Attempt) -> str:
    """Why there was nothing to choose."""
    table: Any = attempt.table
    if not len(table.options):
        return "there was no option at all"
    if not table.open.any():
        return "every option was taken, or had failed, this turn"
    mine = table.open_to(attempt.who)
    if not mine.any():
        return "none of the options was for them"
    if not (mine & table.would_do()).any():
        least = table.project.least_values.numbers.items()
        return (
            f"{NO_PLACE}, only where {' and '.join(f'{name} is {value:g}' for name, value in least)} or more"
        )
    return f"none of the options left scores {table.project.least:g}, the `least` of the project"


NO_PLACE = "no place would do"
"""How the want fails if `only_where` left nothing: a fact that `try` counts."""


def number(value: float) -> str:
    """As short as it can be read: 0.61, -12.3, 1040."""
    size = abs(value)
    text = f"{value:.0f}" if size >= 100 else f"{value:.1f}" if size >= 10 else f"{value:.2f}"
    return "0" if float(text) == 0 else text
