"""Numbers and pictures of the lane-walk trial: lanes, homes and spread, before and after.

python planning/reviews/lane-walk/measure.py grow CODE NAME SEED [--story]   # one town, grown by the code in CODE
python planning/reviews/lane-walk/measure.py grow CODE m0.4 SEED --margin 0.4  # the same with another margin
python planning/reviews/lane-walk/measure.py look                            # the tables and the sheets
python planning/reviews/lane-walk/measure.py look3                           # the same, of the third trial

Seconds are fairer from towns grown one at a time without `--story`, as tbefore and tafter.

`grow` writes looks/lane-walk/NAME-SEED.json and a picture of the town in each year of PICTURES. With `--story`
it also follows each lane: the lack it was cut for, and what its lots scored in the next turn.
"""

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).parent
FOLDER = HERE.parents[2] / "looks" / "lane-walk"
"""Git leaves it out."""
SEEDS = (1, 2, 3, 4, 5, 6, 7, 8)
PICTURES = {seed: ((1300, 1750) if seed == 1 else (1750,)) if seed in (1, 2, 4, 7) else () for seed in SEEDS}
MARGINS = {"m0.0": 0.0, "m0.4": 0.4, "after": 0.8, "m1.2": 1.2}
"""The margin of `frontage`, and the name of the towns grown with it. 0.8 is the pack's."""
MARGIN_SEEDS = (1, 2)
JUDGED = {"j0.0": 0.0, "j0.4": 0.4, "j0.8": 0.8}
"""The third trial, a lane judged by the lots along it: the margin, and the name of the towns grown with it."""
LAST = 1750
METRES = 1000
"""How much of the map round the heart a picture shows."""


def grow(code: Path, name: str, seed: int, story: bool, margin: float | None) -> None:
    sys.path.insert(0, str(code))
    if margin is not None:
        # For this run only: the pack is made anew with another margin for `frontage`.
        import townkit.author
        from townkit.common.cut_lane import FewFreePlaces

        def few_free_places(home: Any, lane: Any, **numbers: float) -> FewFreePlaces:
            return FewFreePlaces(home=home, lane=lane, **(numbers | {"margin": margin}))

        townkit.author.few_free_places = few_free_places  # type: ignore[attr-defined]
    from packs.scenarios.rivertown import scenario
    from townkit.author.growing import grow as grow_until
    from townkit.author.picture import draw, save, town_scene
    from townkit.common import cut_lane
    from townkit.common.kinds import Heart, Plot, Road
    from townkit.model.pursue import Attempt, Watcher

    class Story(Watcher):
        """Takes notes of each lane, and changes nothing."""

        def __init__(self) -> None:
            self.run: Any = None
            self.year = 0
            self.lanes: list[dict[str, Any]] = []
            self.waiting: list[tuple[dict[str, Any], Any]] = []
            self.given_up: list[list[Any]] = []

        def wanted(self, want: Any) -> None:
            if self.run is None:
                return
            if self.run.world.year != self.year:
                self.year = self.run.world.year
                self.eyes = self.run.look_round()
                self.behind: dict[str, Any] | None = None
                self.next_turn()
            cause = want.aim.when
            if self.behind is None and isinstance(cause, cut_lane.FewFreePlaces):
                # The best ground behind as the cause scores it, at the start of the turn, field by field.
                behind = cause.lane.behind(self.eyes.ask)
                behind = behind.part(np.flatnonzero(cause.home.would_do(self.eyes.outlook, behind.places)))
                if len(behind):
                    scores = self.eyes.outlook.score(cause.home.field_weights("story"), behind.places)
                    best = int(np.argmax(scores.total))
                    self.behind = {
                        "at": behind.places.middles[best].round().tolist(),
                        "depth": float(behind.depth[best]),
                        "parts": dict(zip(scores.names, scores.shares[best].round(2).tolist(), strict=True)),
                    }

        def next_turn(self) -> None:
            eyes = self.eyes
            for lane, home in self.waiting:
                _, places, _ = home.free_places(eyes.ask)
                scores = eyes.outlook.score(home.field_weights("story"), places)
                will_do = home.would_do(eyes.outlook, places)
                on_lane = np.isin(places.facing, lane["ids"]) & will_do
                if on_lane.any():
                    best = int(np.flatnonzero(on_lane)[np.argmax(scores.total[on_lane])])
                    lane["next turn: best on the lane"] = float(scores.total[best])
                    lane["next turn: its lot"] = {
                        "at": places.middles[best].round().tolist(),
                        "parts": dict(zip(scores.names, scores.shares[best].round(2).tolist(), strict=True)),
                    }
                else:
                    lane["next turn: best on the lane"] = None
                lane["next turn: best free"] = float(scores.total[will_do].max()) if will_do.any() else None
            self.waiting = []

        def tried(self, attempt: Attempt) -> None:
            project = attempt.want.aim.project
            if not isinstance(project, cut_lane.CutLane) or attempt.best is None:
                return
            target = attempt.table.options.what[attempt.best.row]
            if attempt.given_up:
                self.given_up.append([self.run.world.year, list(target.place), attempt.given_up])
                return
            ask = self.run.world.ask
            year = ask.year
            ids = [road.id for road in ask.standing(Road) if road.start == year and road.by.name != "travellers"]
            known = {one for lane in self.lanes for one in lane["ids"]}
            ids = [one for one in ids if one not in known]
            cause = attempt.want.aim.when
            last = cut_lane._LAST.get("compared")
            given, compared = last if last else ((), None)
            lane: dict[str, Any] = {"year": year, "by": attempt.want.actor.name, "ids": ids}
            lane["to"] = [round(one) for one in target.place]
            if compared is not None and given[5] == year and given[1] is getattr(cause, "home", None):
                lane["best free"] = float(compared.free.max()) if len(compared.free) else None
                lane["best behind"] = compared.behind
                lane["best behind, field by field"] = self.behind
            self.lanes.append(lane)
            self.waiting.append((lane, cause.home))

    watcher = Story() if story else Watcher()
    began = time.perf_counter()
    run = grow_until(scenario, seed, scenario.first, watcher)
    if isinstance(watcher, Story):
        watcher.run = run
    world = run.world
    ask = world.ask
    ever: dict[int, set[int]] = {}
    turns: list[tuple[int, list[tuple[float, float]]]] = []
    heart = ask.standing(Heart)[0].geom.centroid

    def note() -> None:
        lived = [plot for plot in ask.standing(Plot) if plot.is_lived_on]
        for plot in lived:
            ever.setdefault(int(plot.road), set()).add(plot.id)
        middles = [(plot.geom.centroid.x - heart.x, plot.geom.centroid.y - heart.y) for plot in lived]
        turns.append((ask.year, middles))

    note()
    while world.clock.now < world.clock.last and world.clock.next().now <= LAST:
        world.advance()
        run.turn()
        note()
    seconds = time.perf_counter() - began
    lanes = [road for road in ask.standing(Road) if road.by.name != "travellers"]
    lived_on = {int(plot.road) for plot in ask.standing(Plot) if plot.is_lived_on}
    found: dict[str, Any] = {
        "seconds": seconds,
        "pieces": len(lanes),
        "empty": sum(road.id not in lived_on for road in lanes),
        "by": {who: sum(road.by.name == who for road in lanes) for who in {road.by.name for road in lanes}},
        "spread": [spread(year, middles) for year, middles in turns],
    }
    if isinstance(watcher, Story):
        for lane in watcher.lanes:
            lane["homes ever"] = sum(len(ever.get(one, ())) for one in lane["ids"])
        found["lanes"] = watcher.lanes
        found["given up"] = watcher.given_up
    FOLDER.mkdir(parents=True, exist_ok=True)
    (FOLDER / f"{name}-{seed}.json").write_text(json.dumps(found, indent=1), encoding="utf-8")
    for year in PICTURES[seed]:
        homes = next(count for when, count, *_ in found["spread"] if when >= year)
        title = f"{name.capitalize()}, seed {seed}, {year}: {homes} homes, {len(lanes_in(ask, year))} pieces of lane"
        save(draw(town_scene(world, title, year), 620, METRES, with_key=False), FOLDER / f"{name}-{seed}-{year}.png")
    print(f"{name} {seed}: {seconds:.1f} s", flush=True)


def lanes_in(ask: Any, year: int) -> list[Any]:
    from townkit.common.kinds import Road

    return [road for road in ask.stood_in(Road, year) if road.by.name != "travellers"]


def spread(year: int, middles: list[tuple[float, float]]) -> tuple[int, int, float, float]:
    metres = np.hypot(*np.array(middles).reshape(-1, 2).T)
    return year, len(middles), float(np.median(metres)), float(np.quantile(metres, 0.9))


def seconds(name: str, seed: int, grown: dict[str, Any]) -> float:
    """From a town grown alone and without `--story`, under the name tbefore or tafter, if there is one."""
    alone = FOLDER / f"t{name}-{seed}.json"
    return json.loads(alone.read_text())["seconds"] if alone.exists() else grown["seconds"]


def look() -> None:
    from PIL import Image

    sys.path.insert(0, str(HERE.parents[2]))
    from townkit.author.picture import save_sheet

    print(
        "| Seed | Pieces of lane | Empty at the end | Homes | Half, nine in ten within, at ~175 homes | At the end | Seconds |"
    )
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for seed in SEEDS:
        both = [json.loads((FOLDER / f"{name}-{seed}.json").read_text()) for name in ("before", "after")]
        at = [next((row for row in one["spread"] if row[1] >= 175), one["spread"][-1]) for one in both]
        end = [one["spread"][-1] for one in both]
        cells = [" → ".join(str(one[key]) for one in both) for key in ("pieces", "empty")] + [
            " → ".join(str(row[1]) for row in end),
            " → ".join(f"{row[2]:.0f}, {row[3]:.0f} m ({row[1]} in {row[0]})" for row in at),
            " → ".join(f"{row[2]:.0f}, {row[3]:.0f} m" for row in end),
            " → ".join(f"{seconds(name, seed, one):.1f}" for name, one in zip(("before", "after"), both, strict=True)),
        ]
        print(f"| {seed} | " + " | ".join(cells) + " |")
    for seed, years in PICTURES.items():
        rows = [[Image.open(FOLDER / f"{name}-{seed}-{year}.png") for name in ("before", "after")] for year in years]
        if rows:
            save_sheet(HERE / f"seed-{seed}.png", rows)
    print()
    print("| Margin | Pieces of lane | Empty at the end | Half within at ~175 homes | Half within at the end |")
    print("| --- | --- | --- | --- | --- |")
    for name, margin in MARGINS.items():
        towns = [json.loads((FOLDER / f"{name}-{seed}.json").read_text()) for seed in SEEDS]
        at = [next((row for row in one["spread"] if row[1] >= 175), None) for one in towns]
        halves = [row[2] for row in at if row is not None]
        cells = [
            str(sum(one["pieces"] for one in towns)),
            str(sum(one["empty"] for one in towns)),
            f"{np.mean(halves):.0f} m (of {len(halves)} towns; {min(halves):.0f} to {max(halves):.0f})",
            f"{np.mean([one['spread'][-1][2] for one in towns]):.0f} m",
        ]
        print(f"| {margin:g} | " + " | ".join(cells) + " |")
    rows = [[Image.open(FOLDER / f"{name}-{seed}-1750.png") for name in MARGINS] for seed in MARGIN_SEEDS]
    save_sheet(HERE / "margins.png", rows)


def look3() -> None:
    """The third trial beside the towns before the trials and the second trial ("after", margin 0.8)."""
    from PIL import Image

    sys.path.insert(0, str(HERE.parents[2]))
    from townkit.author.picture import save_sheet

    print("| Towns | Pieces of lane | Empty at the end | Half, nine in ten within, at ~175 homes |", end="")
    print(" At the end | Seconds |")
    print("| --- | --- | --- | --- | --- | --- |")
    for name in ("before", "after", *JUDGED):
        towns = [json.loads((FOLDER / f"{name}-{seed}.json").read_text()) for seed in SEEDS]
        at = [row for one in towns if (row := next((row for row in one["spread"] if row[1] >= 175), None))]
        end = [one["spread"][-1] for one in towns]
        cells = [
            f"{sum(one['pieces'] for one in towns)} ({', '.join(str(one['pieces']) for one in towns)})",
            str(sum(one["empty"] for one in towns)),
            f"{ranged([row[2] for row in at])}; {ranged([row[3] for row in at])}",
            f"{ranged([row[2] for row in end])}; {ranged([row[3] for row in end])}",
            f"{np.mean([one['seconds'] for one in towns]):.1f}",
        ]
        print(f"| {name} | " + " | ".join(cells) + " |")
    columns = ("before", "after", *JUDGED)
    rows = [[Image.open(FOLDER / f"{name}-{seed}-1750.png") for name in columns] for seed in MARGIN_SEEDS]
    save_sheet(HERE / "judged.png", rows)
    save_sheet(HERE / "judged-1300.png", [[Image.open(FOLDER / f"{name}-1-1300.png") for name in columns]])


def ranged(metres: list[float]) -> str:
    return f"{np.mean(metres):.0f} m ({min(metres):.0f} to {max(metres):.0f})"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("grow", "look", "look3"))
    parser.add_argument("code", type=Path, nargs="?")
    parser.add_argument("name", nargs="?")
    parser.add_argument("seed", type=int, nargs="?")
    parser.add_argument("--story", action="store_true")
    parser.add_argument("--margin", type=float)
    given = parser.parse_args()
    if given.what == "grow":
        grow(given.code, given.name, given.seed, given.story, given.margin)
    elif given.what == "look":
        look()
    else:
        look3()
