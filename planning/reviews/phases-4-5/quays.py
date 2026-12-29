"""The quays of the small harbour town, and how well ships reach it (task 5.9).

    python planning/reviews/phases-4-5/quays.py [seeds, default 1 2 3]

For each seed: each quay, when it was built and how far from the landing in use, and whether ships still
reach it at the end; and the access by water every hundred years.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[3]))

from townkit.author.growing import grow, sound_scenario  # noqa: E402
from townkit.common.kinds import Quay  # noqa: E402
from townkit.common.quay import access_by_water, serving  # noqa: E402
from townkit.ground.ground import Ground  # noqa: E402


def main(seeds: list[int]) -> None:
    scenario = sound_scenario("tests/packs/harbour_town.py")
    for seed in seeds:
        run = grow(scenario, seed, scenario.first)
        access: list[str] = []
        while run.world.year < scenario.last:
            run.until(run.world.year + 100)
            access.append(f"{run.world.year} {run.world.ask.view(access_by_water):.2f}")
        ask = run.world.ask
        ground = ask.ground(Ground)
        serves = serving(ask, ground)
        print(f"seed {seed}: access by water, {', '.join(access)}")
        for quay in ask.ever(Quay):
            act = next(one for one in run.world.history.acts if one.told and quay.start == one.year)
            state = "serves" if quay is serves else "ships do not reach it" if quay.end is None else "gone"
            print(f"  quay {quay.id}: {quay.start}, {quay.geom.length:.0f} m, {state}. {act.told.title.key}")


if __name__ == "__main__":
    main([int(one) for one in sys.argv[1:]] or [1, 2, 3])
