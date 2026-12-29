"""Task 5.2: the walls of the new towns beside those of the old ones, seed for seed.

    python planning/reviews/phases-4-5/walls.py rivertown 1-3 --keep DIR    # both generators, towns kept in DIR
    python planning/reviews/phases-4-5/walls.py medina 1-3 --keep DIR

For each town: when the wall was begun and closed (the old one stood at once), when it came down, how long it
is, its gates and posterns (at first, and later), the share of the homes inside when it closed and at the end,
the ring street, and how far half and nine in ten of the homes live from the heart at the end. The towns in
DIR are read again if they are there, so that `great_works.py --keep DIR` and this share them."""

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from shapely import LineString, Point, Polygon, contains_xy, union_all

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from end_of_phase_4 import seeds  # noqa: E402
from great_works import grown, homes_within  # noqa: E402


def standing(row: dict, year: int) -> bool:
    return row["start"] <= year and (row.get("end") is None or row["end"] > year)


def walls_of(text: str) -> dict:
    rows = json.loads(text)
    meta = next(row for row in rows if row.get("kind") == "meta")
    walls = [row for row in rows if row.get("kind") == "wall"]
    if not walls:
        return {"wall": None}
    lines = [LineString(np.reshape(row["g"], (-1, 2))) for row in walls]
    begun = min(row["start"] for row in walls)
    closed = max(row["start"] for row in walls)
    gone = {row.get("end") for row in walls}
    gates = [row for row in rows if row.get("kind") in ("gate", "postern")]
    first = [row for row in gates if row["start"] <= closed]
    later = [row for row in gates if row["start"] > closed]
    line = union_all(lines)
    ring = [row for row in rows if row.get("kind") == "road" and row.get("ring")]
    plots = [row for row in rows if row.get("kind") == "plot"]

    def inside(year: int) -> float | None:
        # The old towns keep no outline of what the wall went round: the hull of its line stands for it.
        area = Polygon(line.convex_hull.exterior) if line.convex_hull.geom_type == "Polygon" else None
        lived = [row for row in plots if standing(row, year)]
        if area is None or not lived:
            return None
        middles = np.array([Polygon(np.reshape(row["g"], (-1, 2))).centroid.coords[0] for row in lived])
        return round(float(np.mean(contains_xy(area, *middles.T))), 2)

    heart = Point(meta["heart"])
    return {
        "wall": {
            "begun": begun,
            "closed": closed,
            "stretches": len(walls),
            "down": sorted(one for one in gone if one is not None) or None,
            "m long": round(line.length),
            "m from heart, nearest": round(line.distance(heart)),
            "gates": sorted(row["title"] for row in first if row["kind"] == "gate"),
            "posterns at first": sum(row["kind"] == "postern" for row in first),
            "later": sum(1 for _ in later),
            "inside when closed": inside(closed),
            "inside at the end": inside(meta["end"]) if None in gone else None,
            "ring street m": round(sum(LineString(np.reshape(row["g"], (-1, 2))).length for row in ring)),
        }
    }


def main() -> None:
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("scenario")
    ask.add_argument("seeds", nargs="+")
    ask.add_argument("--keep", metavar="DIR", help="save the towns here, and read them from here")
    given = ask.parse_args()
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
            if (which, seed) not in texts:
                continue
            text = texts[which, seed]
            half, most = homes_within(text)
            print(
                f"{given.scenario} {seed} {which}: half the homes within {half:.0f} m, nine in ten {most:.0f} m"
            )
            print(f"    {json.dumps(walls_of(text)['wall'])}")


if __name__ == "__main__":
    main()
