"""Task 5.9b: the walls of the medinas, torn down by a conqueror and built again, beside the old towns.

    python planning/reviews/phases-4-5/conquest.py medina 1-8 --keep DIR    # both generators, towns kept in DIR
    python planning/reviews/phases-4-5/conquest.py --picture medina 1       # before and after, to looks/

For each town, old first: what the log tells of the walls (the year, the title and the note), and each wall:
when it was begun and closed (the old one stood at once), when it came down, and how long it is. The towns in
DIR are read again if they are there, as `walls.py --keep DIR` does, so the two can share them.
"""

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from shapely import LineString, union_all

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
from end_of_phase_4 import seeds  # noqa: E402
from great_works import grown  # noqa: E402

WALLS = ("walled", "torn down", "built again", "wall", "Walls")
"""What the log says of a wall, in the old words and the new."""
STOOD = (200, 60, 40)
"""The colour of the line of the wall that was torn down."""


def walls_of(text: str) -> list[str]:
    rows = json.loads(text)
    meta = next(row for row in rows if row.get("kind") == "meta")
    lines = [
        f"{one['year']}: {one['title']}. {one.get('note', '')}"
        for one in meta["log"]
        if any(word in one["title"] for word in WALLS)
    ]
    walls = [row for row in rows if row.get("kind") == "wall"]
    by_end: dict[int | None, list[dict]] = {}
    for row in walls:
        by_end.setdefault(row.get("end"), []).append(row)
    for end, group in sorted(by_end.items(), key=lambda one: min(row["start"] for row in one[1])):
        line = union_all([LineString(np.reshape(row["g"], (-1, 2))) for row in group])
        begun = min(row["start"] for row in group)
        closed = max(row["start"] for row in group)
        lines.append(
            f"wall: begun {begun}, closed {closed}, down {end or '-'}, {round(line.length)} m, "
            f"{len(group)} stretches"
        )
    return lines


def picture(name: str, seed: int) -> Path:
    from dataclasses import replace

    from townkit.author.growing import grow, sound_scenario
    from townkit.author.look import ROUND_THE_HEART
    from townkit.author.picture import draw, save_sheet, town_scene
    from townkit.common.kinds import Heart, Wall
    from townkit.common.widen_street import street_widths

    scenario = sound_scenario(name)
    run = grow(scenario, seed, scenario.last)
    ask = run.world.ask
    walls = ask.ever(Wall)
    down = sorted({wall.end for wall in walls if wall.end is not None})
    if not down:
        raise SystemExit(f"{name} {seed}: no wall came down")
    torn = down[0]
    again = [wall.start for wall in walls if wall.start > torn]
    years = [(torn - 5, "the walls stand"), (torn, "torn down")]
    if again:
        years.append((max(again), "built again"))
    years.append((scenario.last, "at the end"))
    widths = street_widths(run.sorts)
    gone = [(wall.geom.buffer(4), STOOD) for wall in walls if wall.end == torn]
    heart = ask.ever(Heart)[-1].geom
    panels = []
    for year, title in years:
        scene = town_scene(run.world, f"{name} {seed}, {year}: {title}", year=year, widths=widths)
        if year >= torn:
            scene = replace(scene, yards=[*scene.yards, *gone], keyed=[("where the first wall stood", STOOD)])
        panels.append(draw(scene, 640, ROUND_THE_HEART * 3.2, around=heart))
    path = HERE.parents[2] / "looks" / f"conquest-{name}-{seed}.png"
    save_sheet(path, [panels[:2], panels[2:]])
    return path


def main() -> None:
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("scenario")
    ask.add_argument("seeds", nargs="+")
    ask.add_argument("--keep", metavar="DIR", help="save the towns here, and read them from here")
    ask.add_argument("--picture", action="store_true", help="draw the first seed, before and after")
    given = ask.parse_args()
    if given.picture:
        print(picture(given.scenario, seeds(given.seeds)[0]))
        return
    texts: dict[tuple[str, int], str] = {}
    left = []
    for which in ("old", "new"):
        for seed in seeds(given.seeds):
            path = given.keep and os.path.join(given.keep, f"{given.scenario}-{which}-{seed}.json")
            if path and os.path.exists(path):
                with open(path) as f:
                    texts[which, seed] = f.read()
            else:
                left.append((which, given.scenario, seed))
    with ProcessPoolExecutor() as pool:
        for which, seed, text in pool.map(grown, left):
            if text is None:
                continue
            texts[which, seed] = text
            if given.keep:
                os.makedirs(given.keep, exist_ok=True)
                with open(os.path.join(given.keep, f"{given.scenario}-{which}-{seed}.json"), "w") as f:
                    f.write(text)
    for seed in seeds(given.seeds):
        for which in ("old", "new"):
            if (which, seed) in texts:
                print(f"{given.scenario} {seed} {which}:")
                for line in walls_of(texts[which, seed]):
                    print(f"    {line}")


if __name__ == "__main__":
    main()
