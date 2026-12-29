"""Pictures of the oasis site (5b): its land, its channels and gardens, and its processes over time.

    python planning/reviews/phases-4-5/oasis_land.py land 1-3        # oasis-land.png: seeds side by side
    python planning/reviews/phases-4-5/oasis_land.py years 1 --scenario tests/packs/oasis_town.py
    python planning/reviews/phases-4-5/oasis_land.py nature 1-3            # the processes alone, 800 to 1900

`land` draws what the site made for each seed: heights, the wadi's bed, the outlets, the channels and their
gardens, the ways in and the start. `years` grows a town and draws the ground every so many years, with what
the processes changed, and prints the flow of each outlet and the area of the gardens. `nature` runs the
processes of the site with no town, as the turn does (each is handed the ground only), and draws seeds side by
side at some years: a row for each seed.
"""

import argparse
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from packs.sites import oasis
from townkit.author.check import load, module_of
from townkit.author.picture import between, save_sheet
from townkit.author.scenario import begin_town
from townkit.ground.ground import Ground, GroundChange
from townkit.ground.maps import Numbers, Place
from townkit.ground.site import MapSize
from townkit.kernel.chance import Chance
from townkit.kernel.clock import Clock

FOLDER = Path(__file__).parent
SCALE = 0.5
"""Pixels for each metre."""
GARDEN = (96, 150, 70)
CHANNEL = (40, 90, 200)
OUTLET = (20, 40, 160)
WAY_IN = (40, 40, 40)
START = (200, 30, 40)
SAND = (236, 214, 150)
DESERT = ((214, 200, 170), (226, 210, 178), (205, 180, 150), (170, 140, 115), (140, 110, 95))
"""The land from 0 to 50 m up."""
BED = (180, 200, 215)
STEP_UP = 2
"""Metres from one darker line to the next."""


def colours_of_land(ground: Ground) -> Numbers:
    colours = between(DESERT, ground.elevation, (0, 50))
    level = np.floor(ground.elevation / STEP_UP)
    colours[1:][level[1:] != level[:-1]] *= 0.88
    colours[:, 1:][level[:, 1:] != level[:, :-1]] *= 0.88
    colours[ground.wet] = colours[ground.wet] * 0.4 + np.array(BED) * 0.6
    return colours


def picture(
    ground: Ground,
    title: str,
    ways: Sequence[Place] = (),
    start: Place | None = None,
    first: Ground | None = None,
) -> Image.Image:
    colours = colours_of_land(ground)
    if first is not None:
        # Where the ground rose since the first ground: sand.
        raised = ground.elevation > first.elevation + 0.05
        colours[raised] = colours[raised] * 0.3 + np.array(SAND) * 0.7
    base = Image.fromarray(colours.clip(0, 255).astype(np.uint8))
    size = round(ground.width * SCALE), round(ground.height * SCALE)
    image = base.resize(size, Image.Resampling.NEAREST)
    pen = ImageDraw.Draw(image, "RGBA")

    def paper(coords: Iterable[Sequence[float]]) -> list[tuple[float, float]]:
        return [(east * SCALE, south * SCALE) for east, south in coords]

    for channel in ground.features_of(oasis.Channel):
        for piece in channel.garden.geoms:
            pen.polygon(paper(piece.exterior.coords), fill=(*GARDEN, 150), outline=(*GARDEN, 255))
    for channel in ground.features_of(oasis.Channel):
        pen.line(paper(channel.line.coords), fill=CHANNEL, width=2)
        east, south = paper([channel.tail])[0]
        pen.rectangle((east - 2, south - 2, east + 2, south + 2), fill=CHANNEL)
    for outlet in ground.features_of(oasis.Outlet):
        east, south = paper([outlet.place])[0]
        pen.ellipse((east - 5, south - 5, east + 5, south + 5), fill=OUTLET, outline="white")
        pen.text((east + 7, south - 6), f"{outlet.flow:.1f} L/s", fill=OUTLET)
    for east, south in paper(ways):
        pen.polygon([(east, south - 6), (east - 5, south + 4), (east + 5, south + 4)], fill=WAY_IN)
    if start is not None:
        east, south = paper([start])[0]
        pen.ellipse((east - 3, south - 3, east + 3, south + 3), outline=START, width=2)
    pen.rectangle((0, 0, size[0], 16), fill=(255, 255, 255, 210))
    pen.text((4, 2), title, fill=(0, 0, 0))
    return image


def seeds_of(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def land(seeds: list[int]) -> None:
    site = oasis.oasis()
    images = []
    for seed in seeds:
        made = site.make(seed, MapSize())
        ground = made.ground
        channels = ground.features_of(oasis.Channel)
        gardens = sum(channel.garden.area for channel in channels) / 10_000 if channels else 0
        flows = " + ".join(f"{outlet.flow:.1f}" for outlet in ground.features_of(oasis.Outlet))
        title = f"oasis, seed {seed}: {flows} L/s, {len(channels)} channels, {gardens:.0f} ha of gardens"
        print(title)
        images.append(picture(ground, title, [way.place for way in made.ways_in], made.start))
    path = FOLDER / "oasis-land.png"
    save_sheet(path, [images])
    print(path)


def years(seed: int, scenario: str, every: int) -> None:
    loaded = load(module_of(scenario))
    run = begin_town(loaded, seed)
    world = run.world
    first = run.first_ground
    images = []
    clock = world.clock
    for year in range(clock.first, clock.last + 1, every):
        run.until(year)
        ground = world.ask.ground(Ground)
        outlets = ground.features_of(oasis.Outlet)
        channels = ground.features_of(oasis.Channel)
        flows = " + ".join(f"{outlet.flow:.1f}" for outlet in outlets)
        gardens = sum(channel.garden.area for channel in channels) / 10_000
        sand = (ground.elevation > first.elevation + 0.05).sum() * ground.cell**2 / 10_000
        title = f"seed {seed}, {world.year}: {flows} L/s, {gardens:.0f} ha of gardens, {sand:.1f} ha of sand"
        print(title)
        images.append(picture(ground, title, first=first))
    path = FOLDER / f"oasis-years-{seed}.png"
    rows = [images[number : number + 3] for number in range(0, len(images), 3)]
    save_sheet(path, rows)
    print(path)


def nature(seeds: list[int], years: tuple[int, ...] = (800, 1100, 1400, 1650, 1900)) -> None:
    site = oasis.oasis()
    rows = []
    for seed in seeds:
        first = site.make(seed, MapSize()).ground
        ground = first
        chance = Chance(seed)
        clock = Clock(first=years[0], last=years[-1], step=5)
        states = {one.name: one.begin(ground, chance.rng(one.name, "begin")) for one in site.processes}
        row = []
        while True:
            for process in site.processes:
                rng = chance.rng(process.name, f"step {clock.now}")
                for effect in process.step(states[process.name], ground, clock, rng):
                    if isinstance(effect, GroundChange):
                        ground = effect.after
            if clock.now in years:
                flows = " + ".join(f"{outlet.flow:.1f}" for outlet in ground.features_of(oasis.Outlet))
                gardens = sum(channel.garden.area for channel in ground.features_of(oasis.Channel)) / 10_000
                sand = (ground.elevation > first.elevation + 0.05).sum() * ground.cell**2 / 10_000
                title = f"seed {seed}, {clock.now}: {flows} L/s, {gardens:.0f} ha gardens, {sand:.1f} ha sand"
                print(title)
                row.append(picture(ground, title, first=first).resize((450, 330), Image.Resampling.LANCZOS))
            if clock.now == clock.last:
                break
            clock = clock.next()
        rows.append(row)
    path = FOLDER / "oasis-nature.png"
    save_sheet(path, rows)
    print(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("what", choices=("land", "years", "nature"))
    parser.add_argument("seeds")
    parser.add_argument("--scenario", default="tests/packs/oasis_town.py")
    parser.add_argument("--every", type=int, default=150)
    arguments = parser.parse_args()
    if arguments.what == "land":
        land(seeds_of(arguments.seeds))
    elif arguments.what == "nature":
        nature(seeds_of(arguments.seeds))
    else:
        years(seeds_of(arguments.seeds)[0], arguments.scenario, arguments.every)


if __name__ == "__main__":
    sys.path.insert(0, str(Path.cwd()))
    main()
