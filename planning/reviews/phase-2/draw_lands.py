"""Draws the maps of some lands, a row for each.

    python planning/reviews/phase-2/draw_lands.py                         # lands.png in this folder
    python planning/reviews/phase-2/draw_lands.py out.png green 3 --wide 2      # one land, larger, in rows of 2

Pillow comes with scikit-image, so nothing more needs to be installed.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2]))

from packs.sites.river import dry_valley, green_valley  # noqa: E402
from townkit.author import Bluff, Crossing, Flow, MapSize  # noqa: E402
from townkit.ground.site import Land  # noqa: E402

VALLEYS = {
    "green": (green_valley, MapSize(width=1500, height=1100, cell=5)),
    "dry": (dry_valley, MapSize(width=1100, height=800, cell=4)),
}
LANDS = [("green", 1), ("green", 3), ("dry", 2), ("dry", 5)]

WATER = (62, 116, 168)
INK = (25, 25, 25)
RED = (200, 30, 40)
HEIGHTS = [(104, 143, 90), (190, 200, 130), (222, 196, 140), (166, 124, 88), (240, 236, 230)]
WOODS = [(246, 243, 228), (190, 212, 150), (36, 92, 48)]
COSTS = [(250, 248, 240), (244, 190, 100), (190, 70, 50), (70, 20, 50)]
ROCKS = np.array([(186, 122, 88), (214, 208, 190), (226, 186, 96)])
REGIONS = np.array([WATER, (236, 208, 150), (172, 204, 172), (220, 120, 120)])


def ramp(values: np.ndarray, low: float, high: float, stops: list[tuple[int, int, int]]) -> np.ndarray:
    """A colour for each value, from the first stop at `low` to the last at `high`."""
    at = np.linspace(low, high, len(stops))
    return np.stack([np.interp(values, at, [stop[band] for stop in stops]) for band in range(3)], axis=-1)


def panels(land: Land) -> dict[str, np.ndarray]:
    """The maps in colours, by the words above them."""
    ground = land.ground
    relief = ramp(ground.elevation, 0, 60, HEIGHTS)
    contours = np.zeros(ground.water.shape, bool)
    level = np.floor(ground.elevation / 4)
    contours[1:] |= level[1:] != level[:-1]
    contours[:, 1:] |= level[:, 1:] != level[:, :-1]
    relief[contours] *= 0.82
    flood = np.where(ground.wet[..., None], (150, 190, 215), relief)
    rock = ROCKS[ground.rock].astype(float)
    wood = ramp(ground.wood, 0, 2, WOODS)
    cost = ramp(np.log(ground.cost), 0, np.log(60), COSTS)
    maps = {
        "height, 0 to 60 m, a line each 4 m": relief,
        "flood land (pale blue)": flood,
        f"rock: {', '.join(layer.name for layer in ground.layers)}": rock,
        "wood, open to deep": wood,
        "regions": REGIONS[np.minimum(ground.regions, 3)].astype(float),
        "cost of going, 1 to 60 and more": cost,
    }
    for title, colours in maps.items():
        if not title.startswith("cost"):
            colours[ground.water] = WATER
    return maps


def draw_panel(land: Land, title: str, colours: np.ndarray, width: int, font: ImageFont.FreeTypeFont) -> Image.Image:
    ground = land.ground
    scale = width / ground.width
    picture = Image.fromarray(colours.clip(0, 255).astype(np.uint8))
    picture = picture.resize((width, round(ground.height * scale)), Image.Resampling.NEAREST)
    pen = ImageDraw.Draw(picture)

    def on_paper(line: shapely.LineString) -> list[tuple[float, float]]:
        return [(east * scale, south * scale) for east, south in line.coords]

    def mark(place: tuple[float, float], size: float, fill: tuple[int, int, int]) -> None:
        east, south = place[0] * scale, place[1] * scale
        pen.ellipse((east - size, south - size, east + size, south + size), fill=fill, outline=INK)

    for flow in ground.features_of(Flow):
        for metres in np.arange(100, flow.line.length, 220):
            back, tip = (flow.line.interpolate(metres + step) for step in (-22, 22))
            along = np.array([tip.x - back.x, tip.y - back.y]) / 44
            aside = np.array([-along[1], along[0]])
            top = np.array([tip.x, tip.y])
            corners = [top, top - 34 * along + 15 * aside, top - 34 * along - 15 * aside]
            pen.polygon([(float(x) * scale, float(y) * scale) for x, y in corners], fill="white")
    for crossing in ground.features_of(Crossing):
        pen.line(on_paper(crossing.line_beyond(25)), fill=RED, width=max(3, width // 150))
        pen.line([*on_paper(crossing.area.exterior)], fill=INK)
    for bluff in ground.features_of(Bluff):
        east, south = bluff.place[0] * scale, bluff.place[1] * scale
        pen.polygon([(east, south - 7), (east - 6, south + 5), (east + 6, south + 5)], fill="white", outline=INK)
    for way in land.ways_in:
        mark(way.place, 5, (255, 220, 60))
    mark(land.start, 2, (255, 255, 255))
    framed = Image.new("RGB", (width + 6, picture.height + 24), "white")
    framed.paste(picture, (3, 21))
    ImageDraw.Draw(framed).text((4, 3), title, fill=INK, font=font)
    return framed


def draw(path: Path, lands: list[tuple[str, int]], wide: int, width: int) -> None:
    font = ImageFont.load_default(13)
    rows: list[list[Image.Image]] = []
    for valley, seed in lands:
        make, size = VALLEYS[valley]
        land = make().make(seed, size)
        drawn = [
            draw_panel(land, f"{valley} {seed}: {title}" if number == 0 else title, colours, width, font)
            for number, (title, colours) in enumerate(panels(land).items())
        ]
        rows += [drawn[first : first + wide] for first in range(0, len(drawn), wide)]
    heights = [row[0].height for row in rows]
    sheet = Image.new("RGB", (wide * rows[0][0].width, sum(heights)), "white")
    for number, row in enumerate(rows):
        for column, picture in enumerate(row):
            sheet.paste(picture, (column * picture.width, sum(heights[:number])))
    sheet.quantize(96, dither=Image.Dither.NONE).save(path, optimize=True)
    print(f"{path}: {path.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", nargs="?", type=Path, default=HERE / "lands.png")
    parser.add_argument("valley", nargs="?", choices=VALLEYS)
    parser.add_argument("seed", nargs="?", type=int, default=1)
    parser.add_argument("--wide", type=int, default=6, help="maps beside one another")
    parser.add_argument("--width", type=int, default=0, help="of each map, in pixels")
    given = parser.parse_args()
    chosen = [(given.valley, given.seed)] if given.valley else LANDS
    draw(given.path, chosen, given.wide, given.width or (700 if given.valley else 300))
