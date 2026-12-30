"""The numbers and pictures of review R4.a: towns with lanes, beside the ribbons of R3.d and the old towns.

python planning/reviews/r4a-lanes/lanes.py towns                   # new and old towns of seeds 1 to 3, to looks/r4a/
python planning/reviews/r4a-lanes/lanes.py towns --ribbon DIR      # the ribbons, grown by a checkout of 4.0 in DIR
python planning/reviews/r4a-lanes/lanes.py look                    # the table, towns-<seed>.png, and five lanes

It reads only the saved files. Lanes are the streets that were not worn by travellers.
"""

import argparse
import json
import subprocess
import sys
import warnings
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
from shapely import LineString, Point, Polygon

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
FOLDER = ROOT / "looks" / "r4a"
"""Git leaves it out."""
SEEDS = (1, 2, 3)
SIZES = (50, 175, None)
"""Homes in the pictures. None is the end."""
WIDTHS = (2.6, 4.4, 6.2, 8.0)
"""Metres a street is drawn, by its grade, as the old towns have it."""
type Row = dict[str, Any]

GROW = """
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from packs.scenarios.rivertown import scenario
from townkit.author.growing import grow
from townkit.author.saving import save_town
from townkit.author.scenario import put_together
run = grow(scenario, int(sys.argv[2]), scenario.last)
save_town(run, put_together(scenario), Path(sys.argv[3]))
"""


# ---- Growing


def old_town(seed: int) -> None:
    sys.path.insert(0, str(ROOT))
    from rivertown import scenario as old_scenario
    from rivertown.export import export
    from rivertown.town import Town

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        town: Any = Town(seed, 0, old_scenario.load(str(ROOT / "scenarios" / "rivertown.toml"))).run()
    export(town, str(FOLDER / f"old-{seed}.json"), "", {})


def towns(ribbon: Path | None) -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:
        code, name = (ribbon, "ribbon") if ribbon else (ROOT, "new")
        command = [sys.executable, "-I", "-c", GROW, str(code), str(seed), str(FOLDER / f"{name}-{seed}.json")]
        subprocess.run(command, check=True)
        if not ribbon:
            old_town(seed)
        print(f"seed {seed}: grown", flush=True)


# ---- Reading


def rows_of(which: str, seed: int) -> list[Row]:
    return json.loads((FOLDER / f"{which}-{seed}.json").read_text(encoding="utf-8"))


def stands(row: Row, year: int) -> bool:
    return row["start"] <= year and (row.get("end") is None or year < row["end"])


def homes(rows: list[Row], year: int) -> list[Row]:
    def lived_on(row: Row) -> bool:
        empty = row.get("empty") or []
        return not any(since <= year and (until is None or year < until) for since, until in empty)

    return [row for row in rows if row.get("kind") == "plot" and stands(row, year) and lived_on(row)]


def points(row: Row) -> list[tuple[float, float]]:
    flat: list[float] = row["g"]
    return list(zip(flat[::2], flat[1::2], strict=True))


def year_of_size(rows: list[Row], count: int | None) -> int:
    """The first turn with so many homes, or the last year."""
    end: int = rows[0]["end"]
    if count is None:
        return end
    return next((year for year in range(rows[0]["start"], end + 1, 5) if len(homes(rows, year)) >= count), end)


def spread(rows: list[Row], year: int) -> str:
    there = homes(rows, year)
    heart = np.array(rows[0]["heart"])
    middles = np.array([Polygon(points(row)).centroid.coords[0] for row in there])
    metres = np.hypot(*(middles - heart).T)
    lanes = [row for row in rows if row.get("kind") == "road" and row["maker"] != "travellers" and stands(row, year)]
    return (
        f"{len(there):4} homes in {year}: half within {np.median(metres):4.0f} m, nine in ten within "
        f"{np.quantile(metres, 0.9):4.0f} m; {len(lanes):3} pieces of street not worn by travellers"
    )


# ---- Looking


def scene_of(rows: list[Row], year: int, title: str, ground: Any) -> Any:
    from townkit.author.picture import CRAFT, HOUSE, Scene

    here = [row for row in rows if "id" in row and stands(row, year)]

    def width(row: Row) -> float:
        grade = max((g for since, g in row.get("grade") or [[0, 0]] if since <= year), default=0)
        return WIDTHS[min(grade, len(WIDTHS) - 1)]

    return Scene(
        title=title,
        ground=ground,
        heart=Point(rows[0]["heart"]),
        roads=[(LineString(points(row)), width(row)) for row in here if row["kind"] == "road"],
        plots=[Polygon(points(row)) for row in here if row["kind"] in ("plot", "compound", "hall", "market")],
        houses=[
            (Polygon(points(row)), CRAFT if row.get("trade") else HOUSE)
            for row in here
            if row["kind"] == "building"
        ],
    )


def five_lanes(rows: list[Row]) -> None:
    lanes = [row for row in rows if row.get("kind") == "road" and row["maker"] != "travellers"]
    print(f"\nSeed 1: {len(lanes)} streets not worn by travellers. By whom:")
    makers: dict[str, int] = {}
    for row in lanes:
        makers[row["maker"]] = makers.get(row["maker"], 0) + 1
    for maker, count in sorted(makers.items(), key=lambda one: -one[1]):
        print(f"  {count:4}  {maker}")
    print("Five of them, spread over the years:")
    for row in lanes[:: max(1, len(lanes) // 5)][:5]:
        decided = f", decided by {row['decided']}" if row.get("decided") else ""
        print(f"  {row['id']:5} in {row['start']}, by {row['maker']}: {row['cause']}{decided}")


def look() -> None:
    sys.path.insert(0, str(ROOT))
    from packs.scenarios.rivertown import scenario
    from townkit.author.growing import grow
    from townkit.author.picture import draw, save_sheet
    from townkit.ground.ground import Ground

    for seed in SEEDS:
        ground = grow(scenario, seed, scenario.first).world.ask.ground(Ground)
        new, ribbon, old = rows_of("new", seed), rows_of("ribbon", seed), rows_of("old", seed)
        sheet: list[list[Any]] = []
        print(f"\nseed {seed}")
        for size in SIZES:
            year = year_of_size(new, size)
            count = len(homes(new, year))
            line: list[Any] = []
            for which, rows in (("with lanes", new), ("ribbon", ribbon), ("old", old)):
                then = year_of_size(rows, count if size else None)
                print(f"  {which:10} {spread(rows, then)}")
                title = f"{which.capitalize()}, seed {seed}, {then}: {len(homes(rows, then))} homes"
                line.append(draw(replace(scene_of(rows, then, title, ground)), 470, with_key=False))
            sheet.append(line)
        save_sheet(HERE / f"towns-{seed}.png", sheet)
    five_lanes(rows_of("new", 1))
    for seed in SEEDS:
        rows = rows_of("new", seed)
        lived = {row["road"] for row in homes(rows, rows[0]["end"])}
        lanes = [row for row in rows if row.get("kind") == "road" and row["maker"] != "travellers"]
        empty = [row["start"] for row in lanes if row.get("end") is None and row["id"] not in lived]
        print(f"seed {seed}: {len(empty)} of {len(lanes)} pieces of lane have nobody living on them at the end, cut in {empty}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("towns", "look"))
    parser.add_argument("--ribbon", type=Path, help="a checkout of the code before lanes")
    given = parser.parse_args()
    towns(given.ribbon) if given.what == "towns" else look()
