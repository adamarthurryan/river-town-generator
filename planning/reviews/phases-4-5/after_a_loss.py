"""Numbers and a picture for task 5.8: what the standing wants do after the sea takes the landing.

    python planning/reviews/phases-4-5/after_a_loss.py 1 2 3              # numbers, to 1600
    python planning/reviews/phases-4-5/after_a_loss.py --picture 1        # before and after, to looks/

The town is the small harbour town of `sea_took_the_landing.py`, where the sea takes all within 110 m of the
landing in 1400: the heart, the market place, the church, the quay and some 60 houses. Nothing in the code
says "after the sea". For each seed: households whose plot was lost, and of them those who left for good;
ways out that households laid; ways to a yard; plots and houses that the travellers' road went through; how
far the middle of the town moved; when a market place was opened again, and the quays after the loss; what
the town rules `ways_out` and `gates_in_walls` find (the old faults `gate`, `emptied`, `rerouted` and
`abandoned`); and the seconds.
"""

import sys
import time
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).parents[3]))
sys.path.insert(0, str(Path(__file__).parent))

from sea_took_the_landing import scenario  # noqa: E402

from townkit.author.growing import grow  # noqa: E402
from townkit.author.saving import LAND_AND_WOOD, save_town  # noqa: E402
from townkit.author.scenario import put_together  # noqa: E402
from townkit.author.trial import town_rules  # noqa: E402
from townkit.common.households import Household  # noqa: E402
from townkit.common.kinds import Building, Heart, LostGround, Market, Plot, Quay, Road  # noqa: E402
from townkit.kernel.ask import Ask  # noqa: E402

YEAR = 1400
"""When the sea takes the landing."""
LAST = 1600
LAID = (200, 60, 40)
"""The colour of the ways laid after the loss: ways out, to a yard, and the travellers' new roads."""
TAKEN = "takes_the_landing"


def ways_since(ask: Ask, year: int) -> list[Road]:
    """The ways that the wants after a loss laid: by households, to a yard, and by the travellers."""
    ends = ("way_out", "way_to_yard", "travellers.way")
    return [road for road in ask.ever(Road) if road.start >= year and road.cause.key.endswith(ends)]


def numbers(seed: int) -> str:
    began = time.perf_counter()
    run = grow(scenario, seed, LAST)
    seconds = time.perf_counter() - began
    ask = run.world.ask
    lost = sum(1 for plot in ask.ever(Plot) if plot.why and plot.why.key.endswith(TAKEN) and plot.end == YEAR)
    left = sum(1 for one in ask.ever(Household) if one.why and one.why.key == "home.lost.left")
    ways = [road for road in ask.ever(Road) if road.cause.key.endswith("way_out")]
    yards = [road for road in ask.ever(Road) if road.cause.key.endswith("way_to_yard")]
    through = [
        thing
        for kind in (Plot, Building)
        for thing in ask.ever(kind)
        if thing.why and thing.why.key.endswith("way.through")
    ]
    hearts = ask.ever(Heart)
    moved = round(hearts[0].geom.distance(hearts[-1].geom)) if len(hearts) > 1 else 0
    markets = [market.start for market in ask.ever(Market)][1:]
    quays = [quay.start for quay in ask.ever(Quay) if quay.start > YEAR]
    parts = put_together(scenario)
    rules = town_rules()
    assert rules is not None
    with TemporaryDirectory() as folder:
        path = Path(folder) / "town.json"
        save_town(run, parts, path, LAND_AND_WOOD)
        found = rules.problems(rules.from_file(path), ["ways_out", "gates_in_walls"])
    return (
        f"{seed:4}  {lost:9}  {left:9}  {len(ways):8}  {len(yards):7}  {len(through):7}  {moved:5}  "
        f"{markets!s:>10}  {quays!s:>12}  {len(found):5}  {seconds:7.1f}"
    )


def picture(seed: int) -> Path:
    from townkit.author.look import ROUND_THE_HEART
    from townkit.author.picture import draw, save_sheet, town_scene
    from townkit.common.widen_street import street_widths

    after = YEAR + 10
    run = grow(scenario, seed, after)
    ask = run.world.ask
    widths = street_widths(run.sorts)
    hearts = ask.ever(Heart)
    lost = [ground.geom for ground in ask.ever(LostGround)]
    panels = []
    for year, title in ((YEAR - 5, "before the sea took the landing"), (after, "ten years after")):
        scene = town_scene(run.world, f"Seed {seed}, {year}: {title}", year=year, widths=widths)
        if year > YEAR:
            laid = [(road.geom.buffer(5), LAID) for road in ways_since(ask, YEAR)]
            scene = replace(
                scene,
                yards=[*scene.yards, *laid],
                scars=[*scene.scars, *lost],
                keyed=[("laid after the loss", LAID)],
            )
        panels.append(draw(scene, 760, ROUND_THE_HEART * 2.2, around=hearts[0].geom))
    path = Path(__file__).parents[3] / "looks" / f"after-a-loss-{seed}.png"
    save_sheet(path, [panels])
    return path


def main() -> None:
    flags = {one for one in sys.argv[1:] if one.startswith("--")}
    seeds = [int(one) for one in sys.argv[1:] if not one.startswith("--")]
    if "--picture" in flags:
        print(picture(seeds[0]))
        return
    print(
        "seed  plots lost  for good  ways out  to yard  through  moved  market again  quays after  rules"
        "  seconds"
    )
    for seed in seeds:
        print(numbers(seed), flush=True)


if __name__ == "__main__":
    main()
