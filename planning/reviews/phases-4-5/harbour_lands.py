"""The green coast of seeds 1 to 3 beside the old harbour land, and what the sea does to it (task 5.6).

    python planning/reviews/phases-4-5/harbour_lands.py            # harbour-lands.png in this folder

Each row is one seed. Left: the old land (`rivertown.land.Harbour`), with its landing. Middle: the new one,
with the depth of the sea, the landing, the start and the ways in. Right: the new one after 160 years of silt
and one strip that the sea took, both forced to happen; new ground is pale, and land the sea took is red.
"""

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from packs.sites.harbour import Inroad, SeaTakesLand, Silt, Silting, green_coast  # noqa: E402
from rivertown import land as old_land  # noqa: E402
from rivertown import scenario  # noqa: E402
from townkit.author import Clock, Ground, Landing, MapSize  # noqa: E402

SEEDS = (1, 2, 3)
SCALE = 0.3
"""Pixels for each metre."""
SHALLOW, DEEP = np.array((120, 170, 205)), np.array((30, 70, 130))
HEIGHTS = [(104, 143, 90), (190, 200, 130), (222, 196, 140), (166, 124, 88), (240, 236, 230)]
NEW_GROUND = np.array((236, 226, 170))
TAKEN = (200, 40, 40)
INK = (20, 20, 20)


def ramp(values: np.ndarray, low: float, high: float, stops: list[tuple[int, int, int]]) -> np.ndarray:
    at = np.linspace(low, high, len(stops))
    return np.stack([np.interp(values, at, [stop[band] for stop in stops]) for band in range(3)], axis=-1)


def colours(height: np.ndarray, water: np.ndarray, depth: np.ndarray | None) -> np.ndarray:
    out = ramp(height, 0, 60, HEIGHTS)
    if depth is None:
        out[water] = SHALLOW
    else:
        share = np.clip(depth / 9, 0, 1)[..., None]
        out[water] = (SHALLOW * (1 - share) + DEEP * share)[water]
    return out


def picture(rgb: np.ndarray, cell: float) -> Image.Image:
    image = Image.fromarray(rgb.astype(np.uint8))
    return image.resize((round(image.width * cell * SCALE), round(image.height * cell * SCALE)), Image.NEAREST)


def mark(draw: ImageDraw.ImageDraw, place: tuple[float, float], colour: tuple[int, int, int], size: int = 5) -> None:
    east, south = place[0] * SCALE, place[1] * SCALE
    draw.ellipse([east - size, south - size, east + size, south + size], fill=colour, outline=INK)


def outline(draw: ImageDraw.ImageDraw, shape: Any, colour: tuple[int, int, int]) -> None:  # noqa: ANN401
    for piece in getattr(shape, "geoms", [shape]):
        if piece.is_empty:
            continue
        draw.polygon([(east * SCALE, south * SCALE) for east, south in piece.exterior.coords], outline=colour, width=2)


def after_the_sea(ground: Ground) -> tuple[Ground, list[Any], list[Any]]:
    """160 years of silt, and one strip taken, each forced to happen at once."""
    gained: list[Any] = []
    lost: list[Any] = []
    processes: list[tuple[Any, Any]] = [
        (Silting(each_year=1.0), Silt(will=True, metres=5.0, years=150)),
        (SeaTakesLand(each_year=1.0), Inroad(will=True)),
    ]
    rng = np.random.default_rng(1)
    clock = Clock(first=1000, last=1165, step=5)
    while True:
        for process, state in processes:
            for change in process.step(state, ground, clock, rng):
                gained.append(change.gained)
                lost.append(change.lost)
                ground = change.after
        if clock.now == clock.last:
            return ground, gained, lost
        clock = clock.next()


def main() -> None:
    given: dict[str, Any] = scenario.load(str(ROOT / "scenarios" / "harbour.toml"))
    make_old: Any = old_land.make
    size = MapSize(**given["map"])
    font = ImageFont.load_default(size=18)
    rows: list[Image.Image] = []
    for seed in SEEDS:
        old = make_old(given, seed)
        land = green_coast().make(seed, size)
        ground = land.ground
        old_image = picture(colours(old.h, old.water_mask, None), size.cell)
        draw = ImageDraw.Draw(old_image)
        mark(draw, tuple(old.landing), (250, 220, 40))
        draw.text((8, 6), f"seed {seed}, old", fill=INK, font=font)

        depth = np.where(ground.water, ground.water_level - ground.elevation, 0)
        new_image = picture(colours(ground.elevation, ground.water, depth), size.cell)
        draw = ImageDraw.Draw(new_image)
        [landing] = ground.features_of(Landing)
        mark(draw, landing.place, (250, 220, 40))
        mark(draw, land.start, (220, 40, 40), 3)
        for way in land.ways_in:
            mark(draw, way.place, (255, 255, 255) if way.by == "water" else (60, 60, 60), 6)
        draw.text((8, 6), f"seed {seed}, new", fill=INK, font=font)

        later, gained, lost = after_the_sea(ground)
        depth = np.where(later.water, later.water_level - later.elevation, 0)
        rgb = colours(later.elevation, later.water, depth)
        rgb[~later.water & ground.water] = NEW_GROUND
        later_image = picture(rgb, size.cell)
        draw = ImageDraw.Draw(later_image)
        for shape in lost:
            outline(draw, shape, TAKEN)
        [moved] = later.features_of(Landing)
        mark(draw, landing.place, (150, 150, 150), 4)
        mark(draw, moved.place, (250, 220, 40))
        draw.text((8, 6), f"seed {seed}, after the sea", fill=INK, font=font)

        row = Image.new("RGB", (old_image.width * 3 + 20, old_image.height), (255, 255, 255))
        for number, image in enumerate((old_image, new_image, later_image)):
            row.paste(image, (number * (old_image.width + 10), 0))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, sum(row.height + 10 for row in rows)), (255, 255, 255))
    for number, row in enumerate(rows):
        sheet.paste(row, (0, number * (row.height + 10)))
    sheet.save(HERE / "harbour-lands.png")
    print(HERE / "harbour-lands.png")


if __name__ == "__main__":
    main()
