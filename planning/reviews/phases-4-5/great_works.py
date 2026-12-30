"""Task 5.1: the great works of the new towns beside the events of the old ones, seed for seed.

    python planning/reviews/phases-4-5/great_works.py rivertown 1-3            # both generators
    python planning/reviews/phases-4-5/great_works.py medina 1-3 --keep DIR    # keep the saved towns in DIR

For each town: each hall, market and bridge, with the year it was begun, the year it stood whole (the old
ones stood at once) and how far its middle is from the heart; then households at the end, the share of street
length that is lanes, and how far half and nine in ten of the homes live from the heart. The old towns are
grown with their events; the new ones with the given wants of 5.1."""

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from shapely import LineString, Point, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools"), HERE]
import grow  # noqa: E402
from end_of_phase_4 import measures, seeds  # noqa: E402

KINDS = ("hall", "market", "bridge")


def grown(job: tuple[str, str, int]) -> tuple[str, int, str | None]:
    which, name, seed = job
    text, why = grow.new_town(name, seed) if which == "new" else grow.grow(name, seed)
    if text is None:
        print(f"{which} {name} {seed}: {why}", file=sys.stderr)
    return which, seed, text


def shape(row: dict) -> Point | LineString | Polygon:
    points = np.reshape(row["g"], (-1, 2))
    if len(points) == 1:
        return Point(points[0])
    if row["kind"] == "bridge":
        return LineString(points)
    return Polygon(points)


def works_of(text: str) -> list[dict]:
    rows = json.loads(text)
    meta = next(row for row in rows if row.get("kind") == "meta")
    heart = Point(meta["heart"])
    whole = {
        part: row["end"]
        for row in rows
        if row.get("kind") == "works" and row.get("finished")
        for part in row.get("parts", [])
    }
    found = []
    for row in rows:
        if row.get("kind") not in KINDS:
            continue
        found.append(
            {
                "kind": row["kind"],
                "title": row.get("title"),
                "begun": row["start"],
                "whole": whole.get(row["id"], row["start"]),
                "ended": row.get("end"),
                "m from heart": round(shape(row).centroid.distance(heart)),
            }
        )
    return found


def homes_within(text: str) -> tuple[float, float]:
    rows = json.loads(text)
    meta = next(row for row in rows if row.get("kind") == "meta")
    end = meta["end"]
    heart = np.array(meta["heart"], float)
    plots = [
        row
        for row in rows
        if row.get("kind") == "plot" and row["start"] <= end and (row.get("end") is None or row["end"] > end)
    ]
    middles = np.array([Polygon(np.reshape(row["g"], (-1, 2))).centroid.coords[0] for row in plots])
    distance = np.hypot(*(middles - heart).T)
    return float(np.median(distance)), float(np.quantile(distance, 0.9))


def main() -> None:
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("scenario")
    ask.add_argument("seeds", nargs="+")
    ask.add_argument("--keep", metavar="DIR", help="save the towns here, and read them from here")
    ask.add_argument("--new-only", action="store_true", help="grow only the new towns")
    given = ask.parse_args()
    kinds = ("new",) if given.new_only else ("old", "new")
    texts: dict[tuple[str, int], str] = {}
    left = []
    for which in kinds:
        for seed in seeds(given.seeds):
            path = given.keep and os.path.join(given.keep, f"{given.scenario}-{which}-{seed}.json")
            if path and os.path.exists(path) and which == "old":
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
        for which in kinds:
            if (which, seed) not in texts:
                continue
            text = texts[which, seed]
            got = measures(text, (1000, 1000, 1000))
            half, most = homes_within(text)
            print(
                f"{given.scenario} {seed} {which}: households {got['households']}, "
                f"lanes {got['lanes, share']:.2f} of street, half within {half:.0f} m, nine in ten {most:.0f} m"
            )
            for one in works_of(text):
                print(f"    {json.dumps(one)}")


if __name__ == "__main__":
    main()
