"""Numbers for task 4.11: houses with no way out, by the rule `ways_out` of `tests/rules.py`.

    python planning/reviews/phases-4-5/ways_out.py rivertown 1 2 3 4 5 6 7 8
    python planning/reviews/phases-4-5/ways_out.py tests/packs/dead_end_town.py 1 2 3
    python planning/reviews/phases-4-5/ways_out.py rivertown 1 2 3 --floods             # floods take banks
    python planning/reviews/phases-4-5/ways_out.py rivertown 1 2 3 --floods --without   # nobody wants a way
    python planning/reviews/phases-4-5/ways_out.py rivertown --picture 2 1750 --floods  # a picture

For each seed, to 1750: how many houses the rule finds without a way out, the first year one was, the ways out
that households laid (`way_out`), the households that left for want of one, the floods and the streets they
cut, and the seconds.

`--floods` gives the site a flood that now and then takes a piece of the bank near the ford, as nature does,
without knowing the town. The old river town had none: its numbers are made up, to try the want in a whole
town. `--without` takes the want of a way out from the households, as before this task.
"""

import sys
import time
from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import shapely
from shapely.affinity import rotate, scale

sys.path.insert(0, str(Path(__file__).parents[3]))

from townkit.author.check import load, module_of  # noqa: E402
from townkit.author.growing import grow  # noqa: E402
from townkit.author.saving import LAND_AND_WOOD, save_town  # noqa: E402
from townkit.author.scenario import put_together  # noqa: E402
from townkit.author.trial import town_rules  # noqa: E402
from townkit.common import households  # noqa: E402
from townkit.common.households import Household  # noqa: E402
from townkit.common.kinds import LostGround, Road  # noqa: E402
from townkit.ground.features import Crossing  # noqa: E402
from townkit.ground.ground import Ground  # noqa: E402
from townkit.ground.process import Effect, Process, happens  # noqa: E402
from townkit.kernel.clock import Clock  # noqa: E402
from townkit.kernel.params import guess, made_anew, param  # noqa: E402

LAST = 1750
WAY = (200, 60, 40)
"""The colour of a way out that households laid."""


class ScouringFlood(Process[Ground]):
    """Now and then a flood takes a piece of the bank within `near` of a crossing, on either side."""

    name: str = "scouring_flood"
    title: str = "the river in flood"
    because: str = "The river rose and took the bank"
    lost: str = "Bank the river took"

    each_year: float = param(guess(1 / 40), "a year", "how often a flood takes a bank", least=0)
    near: float = param(guess(300.0), "m", "from the crossing, along the bank", least=1)
    length: tuple[float, float] = param(guess((60.0, 140.0)), "m", "along the bank", least=1)
    width: tuple[float, float] = param(guess((25.0, 50.0)), "m", "how far into the land", least=1)

    def step(self, state: None, sees: Ground, clock: Clock, rng: np.random.Generator) -> Iterable[Effect]:
        if not happens(rng, clock, self.each_year):
            return
        [crossing] = sees.features_of(Crossing)
        near = shapely.Point(crossing.place).buffer(self.near).intersection(sees.outline.buffer(-1))
        banks = shapely.intersection(sees.water_outline.boundary, near)
        if banks.is_empty:
            return
        place = shapely.line_interpolate_point(shapely.line_merge(banks), rng.random(), normalized=True)
        piece = scale(place.buffer(1), rng.uniform(*self.length) / 2, rng.uniform(*self.width) / 2)
        piece = rotate(piece, rng.uniform(0, 180))
        change = sees.sink(shapely.intersection(piece, sees.outline), depth=1.5)
        try:
            change.lost, change.gained  # noqa: B018
        except shapely.errors.GEOSException:
            # Where the piece meets the water along a line, `GroundChange` cannot say what was lost (a fault
            # in `townkit/ground/ground.py`, `GroundChange._from`). Such a flood is left out.
            return
        yield change


def chosen(name: str, floods: bool, without: bool) -> Any:  # noqa: ANN401
    scenario = load(module_of(name))
    if without:
        every_aim = households.Households.every_aim
        households.Households.every_aim = lambda self: tuple(  # type: ignore[method-assign]
            aim for aim in every_aim(self) if aim.name != "way_out"
        )
    if floods:
        site = made_anew(scenario.site, {"processes": (*scenario.site.processes, ScouringFlood())}, None)
        scenario = made_anew(scenario, {"site": site}, None)
    return scenario


def main() -> None:
    flags = {one for one in sys.argv[1:] if one.startswith("--")}
    name, *seeds = [one for one in sys.argv[1:] if not one.startswith("--")]
    scenario = chosen(name, "--floods" in flags, "--without" in flags)
    if "--picture" in flags:
        print(picture(scenario, int(seeds[0]), int(seeds[1])))
        return
    parts = put_together(scenario)
    rules = town_rules()
    assert rules is not None
    print("seed  no way out  first  ways laid  left  floods  streets cut  seconds")
    for seed in map(int, seeds):
        began = time.perf_counter()
        run = grow(scenario, seed, LAST)
        seconds = time.perf_counter() - began
        with TemporaryDirectory() as folder:
            path = Path(folder) / "town.json"
            save_town(run, parts, path, LAND_AND_WOOD)
            found = rules.problems(rules.from_file(path), ["ways_out"])
        ask = run.world.ask
        laid = sum(1 for road in ask.ever(Road) if road.cause.key.endswith("way_out"))
        left = sum(1 for one in ask.ever(Household) if one.why and one.why.key.endswith("way_out.left"))
        floods = len(ask.ever(LostGround))
        cut = sum(1 for road in ask.ever(Road) if road.why and road.why.key.endswith("scouring_flood"))
        first = min((problem.year for problem in found), default="-")
        counts = f"{len(found):10}  {first!s:>5}  {laid:9}  {left:4}  {floods:6}  {cut:11}"
        print(f"{seed:4}  {counts}  {seconds:7.1f}", flush=True)
        for problem in found:
            print(f"      {problem.year}  {problem.text}")


def picture(scenario: Any, seed: int, year: int) -> Path:  # noqa: ANN401
    from townkit.author.look import NEAR, ROUND_THE_HEART
    from townkit.author.picture import draw, save, town_scene
    from townkit.common.widen_street import street_widths

    run = grow(scenario, seed, year)
    ask = run.world.ask
    ways = [road.geom.buffer(3) for road in ask.ever(Road) if road.cause.key.endswith("way_out")]
    lost = [ground.geom for ground in ask.ever(LostGround)]
    title = f"{scenario.name}, seed {seed}, {year}: ways out that households laid in red"
    scene = town_scene(run.world, title, widths=street_widths(run.sorts))
    marked = [(shape, WAY) for shape in ways]
    scene = replace(scene, yards=[*scene.yards, *marked], keyed=[("way out", WAY)])
    path = Path(__file__).parents[3] / "looks" / f"ways-out-{seed}-{year}.png"
    save(draw(scene, NEAR, ROUND_THE_HEART * 2), path)
    print(f"{len(ways)} ways out laid; {len(lost)} pieces of bank taken")
    return path


if __name__ == "__main__":
    main()
