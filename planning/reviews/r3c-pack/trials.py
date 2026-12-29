"""The numbers and messages of review R3.c. Nothing here is part of `townkit`.

python planning/reviews/r3c-pack/trials.py mistakes          # six mistakes planted in the real packs
python planning/reviews/r3c-pack/trials.py reasons           # how homes get their reason, by rule
python planning/reviews/r3c-pack/trials.py reasons --all     # and each home whose sentence would be another
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from packs.scenarios.rivertown import scenario  # noqa: E402
from townkit.author.growing import grow  # noqa: E402
from townkit.common.households import Household, Households  # noqa: E402
from townkit.common.take_plot import TakePlot  # noqa: E402
from townkit.model.pursue import Attempt, Best, Table, Watcher  # noqa: E402

# ---- Six mistakes, planted one at a time in a copy of the packs

CULTURE = "packs/cultures/northwest_europe.py"
CONTEXT = "packs/contexts/medieval_europe.py"
SCENARIO = "packs/scenarios/rivertown.py"
SECOND_CRAFT = "crafts=(tanner(site), tanner(site)),"
ISLAND = ("from packs.sites import river", "from tests.ground.hand_made_sites import island")
type Swap = tuple[str, str, str]
"""The file, what stands there, and what is put in its place."""
MISTAKES: dict[str, tuple[Swap, ...]] = {
    "1. A misspelt field": (
        (CULTURE, '"steepness": guess(-9.0),\n        # The', '"steepnes": guess(-9.0),\n        # The'),
    ),
    "2a. A need that nobody here can answer": (
        (CULTURE, '"near.heart": guess(1.5)', '"near.trade": guess(1.5)'),
        (
            CULTURE,
            '"near.heart": "Close to where travellers stop",\n        "walk.heart": "A short walk from where '
            'travellers stop",\n    }',
            '"walk.heart": "A short walk from where travellers stop",\n    }',
        ),
    ),
    "2b. A need that the site cannot answer (on the island of the tests)": (
        (CULTURE, "if site.has(FLOW):", "if True:"),
        (SCENARIO, *ISLAND),
        (SCENARIO, "river.green_valley()", "island()"),
    ),
    "3. A name used twice": ((CULTURE, "crafts=(tanner(site),),", SECOND_CRAFT),),
    "4. A number of the wrong kind": ((CULTURE, "width=guess((7, 12.5))", "width=guess(7)"),),
    "5. A missing word": ((CULTURE, '            because="Room for a tan yard",\n', ""),),
    "6. An import from outside the vocabulary": (
        (CONTEXT, "from townkit.author import", "import numpy as np\nfrom townkit.author import"),
    ),
}


def told_of(swaps: Sequence[Swap]) -> str:
    """What `check` prints, run as an author runs it."""
    with tempfile.TemporaryDirectory() as folder:
        for name in ("packs", "townkit", "tests"):
            shutil.copytree(ROOT / name, Path(folder) / name, ignore=shutil.ignore_patterns("__pycache__"))
        for file, old, new in swaps:
            path = Path(folder) / file
            code = path.read_text(encoding="utf-8")
            assert code.count(old) == 1, (file, old)
            path.write_text(code.replace(old, new), encoding="utf-8")
        command = [sys.executable, "-m", "townkit", "check", "rivertown"]
        return subprocess.run(command, cwd=folder, capture_output=True, text=True, check=False).stdout


def mistakes() -> None:
    with Pool(3) as pool:
        for name, told in zip(MISTAKES, pool.map(told_of, MISTAKES.values()), strict=True):
            print(f"{name}\n{told}")


# ---- How the reason of a home is worded

SEEDS = (1, 2, 3, 4, 5, 6)
DROPPED = {"traffic": "Frontage on a busy street", "steepness": "Level ground to build on"}
"""Two sentences that the author took out, for they were never given."""
SHARE = 0.5
"""Of the middle way: how much of the strongest lead a field must have."""


@dataclass(frozen=True)
class Lead:
    field: str
    lead: float
    value: float
    is_good: bool


@dataclass(frozen=True)
class Home:
    """One choice of a home, with every field that spoke for it, the strongest first."""

    seed: int
    plot: int
    year: int
    leads: tuple[Lead, ...]
    near_best: tuple[Lead, ...]
    """The same, measured against the best tenth of all places, and not against all."""


class Notes(Watcher):
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.homes: list[Home] = []

    def tried(self, attempt: Attempt) -> None:
        best = attempt.best
        if best is None or attempt.given_up is not None or attempt.want.aim.name != "home":
            return
        scores = best.scores
        shares = scores.shares
        tenth = np.argsort(-scores.total)[: max(2, len(shares) // 10)]
        against_best = shares[best.place] - shares[tenth].mean(axis=0)
        strongest_first = [(scores.names[one], float(against_best[one])) for one in np.argsort(-against_best)]
        ask = attempt.table.case.ask
        self.homes.append(
            Home(
                seed=self.seed,
                plot=ask.find(Household, attempt.who.id).home or -1,
                year=ask.year,
                leads=leads_of(attempt.table, best, scores.leading(best.place)),
                near_best=leads_of(attempt.table, best, [one for one in strongest_first if one[1] > 0]),
            )
        )


def leads_of(table: Table[Any], best: Best, leading: Sequence[tuple[str, float]]) -> tuple[Lead, ...]:
    found: list[Lead] = []
    for name, lead in leading:
        column = table.names.index(name)
        low, high = table.runs[column]
        value = float(best.scores.values[best.place, column])
        worst, finest = (low, high) if best.scores.weights[column] > 0 else (high, low)
        is_good = (value - worst) / (finest - worst) > table.project.good
        found.append(Lead(name, lead, value, is_good))
    return tuple(found)


type Rule = Callable[[Home, dict[str, str]], Lead | None]


def as_built(home: Home, sentences: dict[str, str]) -> Lead | None:
    first = home.leads[0] if home.leads else None
    return first if first and first.is_good and first.field in sentences else None


def strongest_true(home: Home, sentences: dict[str, str]) -> Lead | None:
    return next((one for one in home.leads if one.is_good and one.field in sentences), None)


def middle_way(home: Home, sentences: dict[str, str]) -> Lead | None:
    found = strongest_true(home, sentences)
    return found if found and found.lead >= SHARE * home.leads[0].lead else None


def against_the_best(home: Home, sentences: dict[str, str]) -> Lead | None:
    """As built, but a lead is over the best tenth of all places."""
    first = home.near_best[0] if home.near_best else None
    return first if first and first.is_good and first.field in sentences else None


RULES: dict[str, Rule] = {
    "as built": as_built,
    "strongest that is true": strongest_true,
    f"the same, with {SHARE:.0%} of the lead": middle_way,
    "as built, against the best tenth": against_the_best,
}


def homes_of(seed: int) -> list[Home]:
    notes = Notes(seed)
    grow(scenario, seed, scenario.last, notes)
    return notes.homes


def counted(title: str, counts: Sequence[int], after: str = "") -> str:
    return f"{title:<36}" + "".join(f"{one:>8}" for one in [*counts, sum(counts)]) + after


def reasons(tell_all: bool) -> None:
    [people] = scenario.peoples
    [households] = (one for one in people(scenario.site).sorts if isinstance(one, Households))
    home = households.home
    assert isinstance(home, TakePlot)
    of_pack = dict(home.because_of)
    with Pool(3) as pool:
        towns = pool.map(homes_of, SEEDS, chunksize=1)
    every = [one for town in towns for one in town]
    print(f"{'':<36}" + "".join(f"{f'seed {seed}':>8}" for seed in SEEDS) + f"{'all':>8}")
    print(counted("homes", [len(town) for town in towns]))
    for title, sentences in (("The pack as it is", of_pack), ("With the two dropped", of_pack | DROPPED)):
        print(f"\n{title}. How many have the general sentence:")
        for name, rule in RULES.items():
            print(counted(name, [sum(rule(one, sentences) is None for one in town) for town in towns]))
        print("What decided, over all:")
        for name, rule in RULES.items():
            fields = Counter(found.field if (found := rule(one, sentences)) else "general" for one in every)
            print(f"  {name}: " + ", ".join(f"{field} {count}" for field, count in fields.most_common()))
        compare(every, sentences, tell_all)


def compare(homes: Sequence[Home], sentences: dict[str, str], tell_all: bool) -> None:
    """The homes that have the general sentence as built, by what the strongest true one would be."""
    shares: dict[str, list[float]] = {}
    lines: list[str] = []
    for one in homes:
        found = strongest_true(one, sentences)
        if as_built(one, sentences) or found is None:
            continue
        share = found.lead / one.leads[0].lead
        shares.setdefault(found.field, []).append(share)
        leads = ", ".join(f"{lead.field} {lead.lead:+.2f} ({lead.value:.2f})" for lead in one.leads)
        where = f"seed {one.seed}, plot {one.plot}, {one.year}"
        lines.append(f'{share:4.0%}  {where}: "{sentences[found.field]}"  {leads}')
    print("Given anew by the strongest that is true, and how large its lead is beside the strongest of all:")
    for field, some in shares.items():
        some.sort()
        few = sum(share < SHARE for share in some)
        middle = some[len(some) // 2]
        print(
            f"  {field}: {len(some)}, from {some[0]:.0%} to {some[-1]:.0%}, half of them below {middle:.0%}; "
            f"{few} below {SHARE:.0%}"
        )
    if tell_all:
        print("\n".join(sorted(lines)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("what", choices=("mistakes", "reasons"))
    parser.add_argument("--all", action="store_true")
    given = parser.parse_args()
    if given.what == "mistakes":
        mistakes()
    else:
        reasons(given.all)
