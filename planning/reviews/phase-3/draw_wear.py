"""Draws one river town of 60 households while its houses wear out and are built again, at four dates.

    python planning/reviews/phase-3/draw_wear.py            # wear.png, and the numbers, in seconds

The town grows for 60 years and then stays as large for 300. The people, and how long timber lasts, are those of
the stand-in of the tests (`tests/common/river_people.py`). The bars are the houses that fell in each turn.
"""

import collections
from pathlib import Path

from draw_homes import HERE, INK, VALLEYS, Drawn, draw_panel, save_sheet
from PIL import Image, ImageDraw, ImageFont

from tests.common.river_people import WEAR, river_town
from townkit.common.kinds import Building, Heart, Plot, Road
from townkit.kernel.store import stands_in
from townkit.kernel.world import World

GROWS, STEADY, HOMES = 60, 300, 60
DATES = (1060, 1160, 1260, 1360)
VALLEY, SEED = "green", 1
PIXELS, METRES = 560, 300
AGAIN = [(244, 190, 140), (222, 130, 80), (176, 70, 44), (116, 32, 34), (52, 14, 34)]
"""The colour of a house by how many stood on its plot before it: none, one, and so on."""


def town_in(world: World, year: int) -> Drawn:
    ask = world.ask
    before: collections.Counter[int] = collections.Counter()
    houses: list[tuple[int, Building]] = []
    for house in ask.ever(Building):
        if stands_in(house, year):
            houses.append((before[house.plot], house))
        before[house.plot] += 1
    ages = [year - house.start for _, house in houses]
    [heart] = ask.standing(Heart)
    return Drawn(
        f"{year}: {len(houses)} houses, on average {sum(ages) / len(ages):.0f} years old, the oldest {max(ages)}",
        VALLEY,
        SEED,
        heart.geom,
        [road.geom for road in ask.ever(Road) if stands_in(road, year)],
        [plot.geom for plot in ask.ever(Plot) if stands_in(plot, year)],
        [(house.geom, AGAIN[min(times, len(AGAIN) - 1)]) for times, house in houses],
    )


def bars(fell: list[int], wide: int, font: ImageFont.FreeTypeFont | ImageFont.ImageFont) -> Image.Image:
    """How many houses fell in each turn, from the first year on."""
    picture = Image.new("RGB", (wide, 170), "white")
    pen = ImageDraw.Draw(picture)
    pen.text((8, 4), "Houses that fell in each turn of 5 years", fill=INK, font=font)
    left, floor, each = 30, 140, (wide - 60) / len(fell)
    for turn, count in enumerate(fell):
        west = left + turn * each
        if count:
            pen.rectangle((west, floor - 12 * count, west + each - 3, floor), fill=AGAIN[2])
        if turn % 10 == 0:
            pen.text((west, floor + 6), str(1000 + 5 * turn), fill=INK, font=font)
    for count in (4, 8):
        pen.text((8, floor - 12 * count - 6), str(count), fill=INK, font=font)
        pen.line((left, floor - 12 * count, wide - 30, floor - 12 * count), fill=(205, 205, 205))
    pen.text((wide - 480, 4), "Houses that stood on the plot before:", fill=INK, font=font)
    for times, colour in enumerate(AGAIN):
        east = wide - 250 + 45 * times
        pen.rectangle((east, 5, east + 12, 17), fill=colour)
        pen.text((east + 17, 4), "4 or more" if times == 4 else str(times), fill=INK, font=font)
    return picture


def main(folder: Path) -> None:
    make, size, _ = VALLEYS[VALLEY]
    run = river_town(make().make(SEED, size), SEED, HOMES, years=GROWS, steady=STEADY, on_fabric=(WEAR,))
    run.to_the_end()
    ended = collections.Counter(house.end for house in run.world.ask.ever(Building))
    fell = [ended[year] for year in range(1000, DATES[-1] + 1, 5)]
    print("houses that fell in each turn:", *fell)
    font = ImageFont.load_default(12)
    panels = [draw_panel(town_in(run.world, year), PIXELS, METRES, font) for year in DATES]
    wide = 2 * panels[0].width
    save_sheet(folder / "wear.png", [panels[:2], panels[2:], [bars(fell, wide, font)]])


if __name__ == "__main__":
    main(HERE)
