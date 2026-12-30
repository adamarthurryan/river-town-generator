"""Numbers for the end of phase 4: the new towns beside the old ones grown without events.

    python planning/reviews/phases-4-5/end_of_phase_4.py rivertown 1-8     # both generators, seeds 1 to 8
    python planning/reviews/phases-4-5/end_of_phase_4.py medina 1-8 --keep DIR   # keep the saved towns in DIR, and read them again

For each town, at the end: households; the median area of a lived-on plot; metres of street for each
household, and the share of it that is lanes (grade 0, not worn by travellers); how far half the homes live
from the heart; the share of houses of each material at three years; mean floors; and how floors sort
with land value and with the distance from the heart (Spearman, over homes). The old towns keep no means
of their households, so floors stand in for both, as in 4.5's handover. Land value is the saved map
(`kind: map`, 0 to 35 within each year), read at the middle of each plot.

The old towns are grown with no events (`tools/grow.py`, `quiet`); the new have none yet."""

import argparse
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from shapely import LineString, Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
import grow  # noqa: E402

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def grown(job: tuple[str, str, int]) -> tuple[str, int, str | None]:
    which, name, seed = job
    text, why = grow.new_town(name, seed) if which == "new" else grow.grow(name, seed, change=grow.quiet)
    if text is None:
        print(f"{which} {name} {seed}: {why}", file=sys.stderr)
    return which, seed, text


def standing(row: dict, year: float) -> bool:
    return row["start"] <= year and (row.get("end") is None or row["end"] > year)


def ranks(values: np.ndarray) -> np.ndarray:
    order = values.argsort(kind="stable")
    out = np.empty(len(values))
    out[order] = np.arange(len(values))
    return out


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(ranks(a), ranks(b))[0, 1])


def land_value(meta: dict, rows: list[dict], year: float) -> tuple[np.ndarray, dict] | None:
    maps = [row for row in rows if row.get("kind") == "map" and row.get("field") == "land_value"]
    if not maps or "mapgrid" not in meta:
        return None
    frames = [(y, text) for y, text in maps[0]["at"] if y <= year] or maps[0]["at"][:1]
    grid = meta["mapgrid"]
    values = np.array([DIGITS.index(c) for c in frames[-1][1]], float)
    return values.reshape(-1, grid["nx"]), grid


def measures(text: str, years: tuple[int, int, int]) -> dict:
    rows = json.loads(text)
    meta = next(row for row in rows if row.get("kind") == "meta")
    end = meta["end"]
    heart = np.array(meta["heart"], float)
    plots = {row["id"]: row for row in rows if row.get("kind") == "plot"}
    buildings = [row for row in rows if row.get("kind") == "building" and row.get("plot") in plots]

    def homes(year: float) -> dict[int, dict]:
        """The largest building standing on each plot that stands: its house."""
        found: dict[int, tuple[float, dict]] = {}
        for row in buildings:
            if standing(row, year) and standing(plots[row["plot"]], year):
                area = Polygon(np.reshape(row["g"], (-1, 2))).area
                if row["plot"] not in found or area > found[row["plot"]][0]:
                    found[row["plot"]] = (area, row)
        return {plot: row for plot, (_, row) in found.items()}

    out: dict = {"name": meta["name"]}
    last = homes(end)
    out["households"] = len(last)
    areas = [Polygon(np.reshape(plots[p]["g"], (-1, 2))).area for p in last]
    out["plot m2"] = float(np.median(areas)) if areas else float("nan")
    middles = np.array([Polygon(np.reshape(plots[p]["g"], (-1, 2))).centroid.coords[0] for p in last])
    distance = np.hypot(*(middles - heart).T) if len(middles) else np.zeros(0)
    out["half live within m"] = float(np.median(distance)) if len(distance) else float("nan")
    roads = [row for row in rows if row.get("kind") == "road" and standing(row, end)]
    length = sum(LineString(np.reshape(row["g"], (-1, 2))).length for row in roads)
    lanes = sum(
        LineString(np.reshape(row["g"], (-1, 2))).length
        for row in roads
        if row["grade"][-1][1] == 0 and row.get("maker") != "travellers"
    )
    out["street m a home"] = length / max(len(last), 1)
    out["lanes, share"] = lanes / max(length, 1)
    for year in years:
        here = homes(min(year, end))
        count = Counter(row["material"] for row in here.values())
        total = max(sum(count.values()), 1)
        out[f"materials {year}"] = {k: round(v / total, 2) for k, v in count.most_common()}
    floors = np.array([last[p]["floors"] for p in last], float)
    out["floors"] = float(floors.mean()) if len(floors) else float("nan")
    out["floors~distance"] = spearman(floors, distance)
    found = land_value(meta, rows, end)
    if found is not None and len(middles):
        values, grid = found
        columns = np.clip(
            np.round((middles[:, 0] - grid["first"]) / grid["cell"]).astype(int), 0, values.shape[1] - 1
        )
        lines = np.clip(
            np.round((middles[:, 1] - grid["first"]) / grid["cell"]).astype(int), 0, values.shape[0] - 1
        )
        value = values[lines, columns]
        out["floors~value"] = spearman(floors, value)
        dear, cheap = value >= np.quantile(value, 0.75), value <= np.quantile(value, 0.25)
        out["floors dear/cheap"] = f"{floors[dear].mean():.2f}/{floors[cheap].mean():.2f}"
        out["value~distance"] = spearman(value, distance)
    return out


def seeds(words: list[str]) -> list[int]:
    return sorted(
        {s for w in words for a, _, b in [w.partition("-")] for s in range(int(a), int(b or a) + 1)}
    )


def main() -> None:
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("scenario")
    ask.add_argument("seeds", nargs="+")
    ask.add_argument(
        "--keep", metavar="DIR", help="save the towns here, and read them from here if they are there"
    )
    given = ask.parse_args()
    todo = [(which, given.scenario, seed) for which in ("old", "new") for seed in seeds(given.seeds)]
    texts: dict[tuple[str, int], str] = {}
    left = []
    for which, name, seed in todo:
        path = given.keep and os.path.join(given.keep, f"{name}-{which}-{seed}.json")
        if path and os.path.exists(path):
            with open(path) as f:
                texts[which, seed] = f.read()
        else:
            left.append((which, name, seed))
    with ProcessPoolExecutor() as pool:
        for which, seed, text in pool.map(grown, left):
            if text is None:
                continue
            texts[which, seed] = text
            if given.keep:
                os.makedirs(given.keep, exist_ok=True)
                with open(os.path.join(given.keep, f"{given.scenario}-{which}-{seed}.json"), "w") as f:
                    f.write(text)
    first = json.loads(next(iter(texts.values())))
    meta = next(row for row in first if row.get("kind") == "meta")
    end = meta["end"]
    years = (meta["start"] + (end - meta["start"]) // 3, meta["start"] + 2 * (end - meta["start"]) // 3, end)
    years = tuple(int(round(y, -1)) for y in years)
    for which in ("old", "new"):
        print(f"\n== {given.scenario}, {which}")
        found = [
            measures(texts[which, seed], years) | {"seed": seed}
            for seed in seeds(given.seeds)
            if (which, seed) in texts
        ]
        for one in found:
            print(json.dumps(one, default=lambda v: round(v, 2)))
        for key in (
            "households",
            "plot m2",
            "street m a home",
            "lanes, share",
            "half live within m",
            "floors",
            "floors~value",
            "floors~distance",
            "value~distance",
        ):
            got = np.array([one.get(key, np.nan) for one in found], float)
            print(
                f"  {key:22} median {np.nanmedian(got):8.2f}   range {np.nanmin(got):.2f} to {np.nanmax(got):.2f}"
            )
        for year in years:
            mean = Counter()
            for one in found:
                mean.update(one[f"materials {year}"])
            print(
                f"  materials {year}: "
                + ", ".join(f"{k} {v / len(found):.2f}" for k, v in mean.most_common())
            )


if __name__ == "__main__":
    main()
