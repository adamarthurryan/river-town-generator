"""Draws a town, or a field over its land, for `look` and for the reviews.

    scene = town_scene(run.world, "Hamlet, seed 1, 1100")
    draw(scene, pixels=1100).save("town.png")               # the whole map, with its key
    draw(scene, pixels=900, metres=300).save("close.png")   # so many metres round the heart
    save_sheet(path, [[draw(one, 330, with_key=False) for one in scenes]])

What is drawn is a `Scene`, which anybody can make, also of a town that this generator did not grow.

It uses Pillow, which comes with scikit-image. No town needs this module to grow.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont
from shapely import LineString, Point, Polygon

from townkit.common.comers import Comers
from townkit.common.kinds import (
    Bridge,
    Building,
    Compound,
    Damage,
    Gate,
    Hall,
    Heart,
    Market,
    Plot,
    Quay,
    Road,
    Vacancy,
    Wall,
)
from townkit.common.widen_street import WIDTHS, grade_of
from townkit.ground.features import Crossing, Flow
from townkit.ground.field import Field
from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers, Place
from townkit.kernel.world import World

type Colour = tuple[int, int, int]
type Font = ImageFont.FreeTypeFont | ImageFont.ImageFont

INK = (25, 25, 25)
WATER = (62, 116, 168)
FLOODS = (150, 190, 215)
HEART = (200, 30, 40)
ROAD = (150, 108, 70)
BLIND = (95, 62, 38)
PLOT = (214, 226, 170)
PLOT_EDGE = (120, 130, 90)
HOUSE = (150, 62, 40)
CRAFT = (70, 60, 140)
EMPTY = (190, 180, 172)
BESIDE = (205, 140, 110)
"""What a household built beside its house: in the yard, or over the lane."""
BY_MATERIAL = ((140, 95, 50), (125, 125, 135), (178, 60, 45), (70, 110, 150), (200, 170, 60), (60, 140, 90))
"""Houses of each material, in the order in which the culture lists them."""
YARD = (176, 204, 150)
YARD_EDGE = (90, 110, 70)
PAVED = (222, 206, 178)
PUBLIC = (70, 70, 84)
"""A building of a compound, such as a church."""
SHOP = (215, 120, 30)
"""A small shop, in a market or round a yard."""
MARKET = (236, 222, 196)
FORD = (240, 220, 90)
SCAR = (235, 90, 20)
"""The outline of where a blow struck, such as a fire, while it shows."""
QUAY = (30, 30, 30)
QUAY_WIDTH = 2.5
"""Metres, as a quay is drawn."""
ON_FIELD = (70, 70, 70)
"""Houses, where the colours belong to a field."""
HEIGHTS = ((178, 200, 160), (222, 222, 184), (236, 220, 188), (208, 184, 160), (244, 240, 236))
"""The land, from 0 to 60 m up."""
FIELD = ((250, 247, 235), (215, 200, 225), (165, 135, 195), (110, 70, 150), (55, 15, 95))
"""A field, from its least to its most."""

LANE = 5.0
"""How wide a road is drawn at the least, in metres, so that a lane is seen on a whole map. A wider street is
drawn as wide as it is."""
CHANNEL = 1.5
"""How wide a flow that is too narrow for the map of water is drawn, in metres, such as a channel."""
BRIDGE_WIDTH = 7.0
"""How wide a bridge is drawn, in metres."""
WALL_WIDTH = 4.0
"""How thick a town wall is drawn, in metres. A gap is left at each gate."""
WALL = (95, 85, 80)
GATE_GAP = 4.0
"""Metres from a gate, as far as the wall is not drawn."""
BLIND_LANE = 2.0
"""The same, for a lane that ends blind. It is drawn darker, so it is seen though it is narrower."""
STEP_UP = 4
"""Metres of height from one darker line to the next."""
FINE = 2
"""The map is drawn so many times larger and then made smaller, so that thin lines are seen."""
MARGIN = 34
"""Pixels for the numbers beside the map."""


@dataclass(frozen=True, eq=False)
class Shade:
    """A field over the land, in place of the colours of the ground."""

    field: Field
    values: Numbers
    """A number for each cell of the ground."""


@dataclass(frozen=True, eq=False)
class Scene:
    """What is drawn, and its title. All places are in metres to the east and to the south."""

    title: str
    ground: Ground
    heart: Point | None = None
    roads: Sequence[tuple[LineString, float]] = ()
    """Each with how wide it is drawn, in metres."""
    blind: Sequence[tuple[LineString, float]] = ()
    """Lanes that end blind, drawn as the roads, darker, and as narrow as they are."""
    plots: Sequence[Polygon] = ()
    quays: Sequence[LineString] = ()
    yards: Sequence[tuple[Polygon, Colour]] = ()
    """The ground of compounds, of earth or paved."""
    houses: Sequence[tuple[Polygon, Colour]] = ()
    names: Sequence[tuple[str, Place]] = ()
    """What is written beside a place, whatever the size of the picture."""
    numbers: Sequence[tuple[str, Place]] = ()
    """What is written in a place, if the picture is close enough."""
    walls: Sequence[LineString] = ()
    """Town walls, drawn with a gap at each of their `gates`."""
    gates: Sequence[Point] = ()
    scars: Sequence[Polygon] = ()
    """Where a blow struck, while it shows: drawn as an outline."""
    shade: Shade | None = None
    keyed: Sequence[tuple[str, Colour]] = ()
    """What the key says besides, such as the colour of each material."""


# ---- A town as a scene


def town_scene(
    world: World,
    title: str,
    year: int | None = None,
    shade: Shade | None = None,
    widths: Sequence[float] = WIDTHS,
    materials: Sequence[str] = (),
) -> Scene:
    """What stands now, or what stood in an earlier year. The number of a plot is its id. A street is as wide
    as `widths` says for its grade, then. With the names of `materials`, a house has the colour of its own."""
    year = world.year if year is None else year
    ask = world.ask
    hearts = ask.stood_in(Heart, year)
    plots = ask.stood_in(Plot, year)
    compounds = ask.stood_in(Compound, year)
    markets = ask.stood_in(Market, year)
    halls = ask.stood_in(Hall, year)
    public = {one.id for one in [*compounds, *halls]}
    buildings = ask.stood_in(Building, year)
    of = {name: BY_MATERIAL[number % len(BY_MATERIAL)] for number, name in enumerate(materials)}

    def colour(house: Building) -> Colour:
        if shade:
            return ON_FIELD
        if house.shop:
            return SHOP
        if house.plot in public:
            return PUBLIC
        return of.get(house.material, ON_FIELD) if materials else colour_of(house, year)

    return Scene(
        title=title,
        ground=ask.ground(Ground),
        heart=hearts[0].geom if hearts else None,
        roads=[
            (road.geom, max(LANE, widths[min(grade_of(road, year), len(widths) - 1)]))
            for road in ask.stood_in(Road, year)
            if not road.closed
        ]
        + [(bridge.geom, BRIDGE_WIDTH) for bridge in ask.stood_in(Bridge, year)],
        blind=[
            (road.geom, max(BLIND_LANE, 2 * road.keep if road.keep else widths[0]))
            for road in ask.stood_in(Road, year)
            if road.closed
        ],
        plots=[plot.geom for plot in plots],
        walls=[wall.geom for wall in ask.stood_in(Wall, year)],
        gates=[gate.geom for gate in ask.stood_in(Gate, year)],
        quays=[quay.geom for quay in ask.stood_in(Quay, year)],
        scars=[scar.geom for scar in ask.stood_in(Damage, year)],
        yards=[
            *((market.geom, MARKET) for market in markets),
            *((hall.geom, YARD) for hall in halls),
            *((compound.geom, PAVED if compound.ground else YARD) for compound in compounds),
        ],
        houses=[(house.geom, colour(house)) for house in buildings],
        names=[
            *((comers.place, comers.begins) for comers in ask.stood_in(Comers, year)),
            *((compound.title, below(compound.geom)) for compound in compounds),
            *((market.title, below(market.geom)) for market in markets),
            *((hall.title, below(hall.geom)) for hall in halls),
        ],
        numbers=[(str(plot.id), plot.frame.at(0.5, 0.65)) for plot in plots],
        shade=shade,
        keyed=[(f"built of {name}", colour) for name, colour in of.items()]
        if materials and not shade
        else [],
    )


def below(outline: Polygon) -> Place:
    """A place for a name under an outline, so that it hides nothing in it."""
    _, _, _, south = outline.bounds
    return outline.centroid.x, south + NAME_BELOW


NAME_BELOW = 7.0
"""Metres from the south edge of a yard to its name."""


def colour_of(house: Building, year: int) -> Colour:
    if any(was_empty(one, year) for one in house.empty):
        return EMPTY
    if house.outbuilding:
        return BESIDE
    return CRAFT if house.trade else HOUSE


def was_empty(one: Vacancy, year: int) -> bool:
    return one.since <= year and (one.until is None or year < one.until)


# ---- The picture


@dataclass(frozen=True)
class Window:
    """The part of the map that is seen, and how large."""

    west: float
    north: float
    wide: float
    high: float
    pixels: float
    """For each metre."""

    def on_paper(self, places: Iterable[Sequence[float]], larger: float = 1) -> list[tuple[float, float]]:
        scale = self.pixels * larger
        return [((one[0] - self.west) * scale, (one[1] - self.north) * scale) for one in places]

    def shows(self, place: Sequence[float]) -> bool:
        return 0 <= place[0] - self.west <= self.wide and 0 <= place[1] - self.north <= self.high


def draw(
    scene: Scene,
    pixels: int,
    metres: float | None = None,
    *,
    with_key: bool = True,
    around: Point | None = None,
) -> Image.Image:
    """The whole map, or so many metres round the heart, or `around` another place. `pixels` is how wide the
    map is. The key says what each colour is, and has a scale. With it there are metres along the edges, to
    find a place again."""
    window = window_of(scene, pixels, metres, around)
    font = ImageFont.load_default(12)
    picture = draw_map(scene, window)
    pen = ImageDraw.Draw(picture)
    if with_key:
        draw_grid(picture, window)
    write_names(pen, scene, window, font)
    if not with_key:
        framed = Image.new("RGB", (picture.width + 6, picture.height + 22), "white")
        framed.paste(picture, (3, 19))
        ImageDraw.Draw(framed).text((4, 3), scene.title, fill=INK, font=font)
        return framed
    key = draw_key(scene, window, picture.width + MARGIN, font)
    framed = Image.new("RGB", (picture.width + 2 * MARGIN, picture.height + MARGIN + key.height), "white")
    framed.paste(picture, (MARGIN, MARGIN + 10))
    framed.paste(key, (MARGIN, picture.height + MARGIN + 14))
    write_metres(framed, window, font)
    ImageDraw.Draw(framed).text((MARGIN, 4), scene.title, fill=INK, font=ImageFont.load_default(16))
    return framed


def window_of(scene: Scene, pixels: int, metres: float | None, around: Point | None = None) -> Window:
    ground = scene.ground
    middle = around or scene.heart
    if metres is None or middle is None:
        return Window(0, 0, ground.width, ground.height, pixels / ground.width)
    wide, high = min(metres, ground.width), min(metres, ground.height)
    west = min(max(middle.x - wide / 2, 0), ground.width - wide)
    north = min(max(middle.y - high / 2, 0), ground.height - high)
    return Window(west, north, wide, high, pixels / wide)


def draw_map(scene: Scene, window: Window) -> Image.Image:
    ground = scene.ground
    colours = colours_of_field(ground, scene.shade) if scene.shade else colours_of_land(ground)
    cell = ground.cell
    size = round(window.wide * window.pixels), round(window.high * window.pixels)
    picture = Image.fromarray(colours.clip(0, 255).astype(np.uint8)).resize(
        (FINE * size[0], FINE * size[1]),
        Image.Resampling.NEAREST,
        box=(
            window.west / cell,
            window.north / cell,
            (window.west + window.wide) / cell,
            (window.north + window.high) / cell,
        ),
    )
    pen = ImageDraw.Draw(picture)
    scale = window.pixels * FINE
    for line in channels_of(ground):
        pen.line(window.on_paper(line.coords, FINE), fill=WATER, width=max(2, round(CHANNEL * scale)))
    for roads, colour in ((scene.roads, ROAD), (scene.blind, BLIND)):
        for road, wide in roads:
            line = window.on_paper(road.coords, FINE)
            pen.line(line, fill=colour, width=max(2, round(wide * scale)), joint="curve")
    for crossing in ground.features_of(Crossing):
        pen.line(window.on_paper(crossing.area.exterior.coords, FINE), fill=FORD, width=3)
    for quay in scene.quays:
        pen.line(window.on_paper(quay.coords, FINE), fill=QUAY, width=max(2, round(QUAY_WIDTH * scale)))
    for plot in scene.plots:
        fill = None if scene.shade else PLOT
        line = window.on_paper(plot.exterior.coords, FINE)
        pen.polygon(line, fill=fill, outline=PLOT_EDGE, width=max(1, round(0.4 * scale)))
    for yard, colour in scene.yards:
        line = window.on_paper(yard.exterior.coords, FINE)
        pen.polygon(
            line, fill=None if scene.shade else colour, outline=YARD_EDGE, width=max(1, round(0.6 * scale))
        )
    for house, colour in scene.houses:
        pen.polygon(window.on_paper(house.exterior.coords, FINE), fill=colour)
        for court in house.interiors if window.pixels >= CLOSE else ():  # on a whole map, a ring
            pen.polygon(window.on_paper(court.coords, FINE), fill=None if scene.shade else PLOT)
    gaps = shapely.union_all([gate.buffer(GATE_GAP) for gate in scene.gates]) if scene.gates else None
    for wall in scene.walls:
        shown = wall.difference(gaps) if gaps is not None else wall
        for piece in shapely.get_parts(shown).tolist():
            if isinstance(piece, LineString) and not piece.is_empty:
                line = window.on_paper(piece.coords, FINE)
                pen.line(line, fill=WALL, width=max(2, round(WALL_WIDTH * scale)), joint="curve")
    for scar in scene.scars:
        pen.line(window.on_paper(scar.exterior.coords, FINE), fill=SCAR, width=max(3, round(1.2 * scale)))
    if scene.heart:
        [(east, south)] = window.on_paper(scene.heart.coords, FINE)
        pen.ellipse((east - 10, south - 10, east + 10, south + 10), fill=HEART, outline="white", width=3)
    return picture.resize(size, Image.Resampling.LANCZOS)


def channels_of(ground: Ground) -> list[LineString]:
    """The flows that are no river: those that are too narrow for the map of water, such as channels."""
    return [flow.line for flow in ground.features_of(Flow) if not ground.meets_water(flow.line)]


def colours_of_land(ground: Ground) -> Numbers:
    colours = between(HEIGHTS, ground.elevation, (0, 60))
    level = np.floor(ground.elevation / STEP_UP)
    colours[1:][level[1:] != level[:-1]] *= 0.9
    colours[:, 1:][level[:, 1:] != level[:, :-1]] *= 0.9
    colours[ground.wet] = colours[ground.wet] * 0.6 + np.array(FLOODS) * 0.4
    colours[ground.water] = WATER
    return colours


def colours_of_field(ground: Ground, shade: Shade) -> Numbers:
    colours = between(FIELD, shade.values, shade.field.runs)
    colours[ground.water] = WATER
    return colours


def between(stops: Sequence[Colour], values: Numbers, runs: tuple[float, float]) -> Numbers:
    """A colour for each number. What lies beyond the run has the colour of its end."""
    at = np.linspace(*runs, len(stops))
    return np.stack([np.interp(values, at, [stop[band] for stop in stops]) for band in range(3)], axis=-1)


# ---- What is written on it, and round it


def grid_step(window: Window) -> int:
    """Metres from one line to the next: a round number, for some five to ten of them."""
    return next(step for step in (10, 20, 50, 100, 200, 500, 1000, 10000) if window.wide / step <= 12)


def grid_lines(first: float, length: float, step: int) -> list[int]:
    return [at for at in range(0, round(first + length) + 1, step) if at >= first]


def draw_grid(picture: Image.Image, window: Window) -> None:
    lined = picture.copy()
    pen = ImageDraw.Draw(lined)
    step = grid_step(window)
    for east in grid_lines(window.west, window.wide, step):
        [(at, _)] = window.on_paper([(east, 0)])
        pen.line((at, 0, at, picture.height), fill=INK)
    for south in grid_lines(window.north, window.high, step):
        [(_, at)] = window.on_paper([(0, south)])
        pen.line((0, at, picture.width, at), fill=INK)
    picture.paste(Image.blend(picture, lined, 0.12))


def write_metres(framed: Image.Image, window: Window, font: Font) -> None:
    pen = ImageDraw.Draw(framed)
    step = grid_step(window)
    for east in grid_lines(window.west, window.wide, step):
        [(at, _)] = window.on_paper([(east, 0)])
        pen.text((MARGIN + at, MARGIN + 8), str(east), fill=INK, font=font, anchor="mb")
    for south in grid_lines(window.north, window.high, step):
        [(_, at)] = window.on_paper([(0, south)])
        pen.text((MARGIN - 4, MARGIN + 10 + at), str(south), fill=INK, font=font, anchor="rm")


def write_names(pen: ImageDraw.ImageDraw, scene: Scene, window: Window, font: Font) -> None:
    wide, high = window.wide * window.pixels, window.high * window.pixels
    for name, place in scene.names:
        if window.shows(place):
            [(east, south)] = window.on_paper([place])
            half = font.getlength(name) / 2 + 4
            at = min(max(east, half), wide - half), min(max(south, 12), high - 12)
            pen.text(at, name, fill=INK, font=font, anchor="mm", stroke_width=2, stroke_fill="white")
    if window.pixels < CLOSE:
        return
    small = ImageFont.load_default(10)
    for number, place in scene.numbers:
        if window.shows(place):
            [at] = window.on_paper([place])
            pen.text(at, number, fill=INK, font=small, anchor="mm", stroke_width=1, stroke_fill="white")


CLOSE = 2.5
"""Pixels for each metre, from which on the number of a plot fits into it."""


def key_of(scene: Scene) -> list[tuple[str, Colour]]:
    """What each colour is, for what there is in this scene."""
    ground = scene.ground
    colours = {colour for _, colour in scene.houses}
    there: list[tuple[bool, str, Colour]] = [
        (scene.heart is not None, "heart", HEART),
        (bool(ground.water.any()), "water", WATER),
        (scene.shade is None and bool(ground.wet.any()), "floods now and then", mixed(FLOODS, HEIGHTS[0])),
        (bool(ground.features_of(Crossing)), "crossing (outline)", FORD),
        (bool(channels_of(ground)), "channel", WATER),
        (bool(scene.roads), "road", ROAD),
        (bool(scene.quays), "quay", QUAY),
        (bool(scene.blind), "dead end", BLIND),
        (bool(scene.walls), "town wall, open at its gates", WALL),
        (bool(scene.scars), "where a fire, a storm or an earthquake struck (outline)", SCAR),
        (bool(scene.plots), "plot (outline)" if scene.shade else "plot", PLOT_EDGE if scene.shade else PLOT),
        (any(colour == YARD for _, colour in scene.yards), "yard of a compound", YARD),
        (any(colour == PAVED for _, colour in scene.yards), "paved yard", PAVED),
        (any(colour == MARKET for _, colour in scene.yards), "market", MARKET),
        (SHOP in colours, "small shop", SHOP),
        (PUBLIC in colours, "church, or another building of a compound", PUBLIC),
        (HOUSE in colours, "house", HOUSE),
        (CRAFT in colours, "house of a craft", CRAFT),
        (EMPTY in colours, "house that stands empty", EMPTY),
        (BESIDE in colours, "built in a yard, or over a lane", BESIDE),
        (ON_FIELD in colours, "house", ON_FIELD),
    ]
    return [(text, colour) for is_there, text, colour in there if is_there] + list(scene.keyed)


def mixed(one: Colour, other: Colour) -> Colour:
    red, green, blue = (round(0.4 * a + 0.6 * b) for a, b in zip(one, other, strict=True))
    return red, green, blue


def draw_key(scene: Scene, window: Window, wide: int, font: Font) -> Image.Image:
    key = Image.new("RGB", (wide, 96), "white")
    pen = ImageDraw.Draw(key)
    step = grid_step(window)
    pen.rectangle((0, 6, step * window.pixels, 10), fill=INK)
    pen.text((step * window.pixels + 6, 1), f"{step} m. North is up", fill=INK, font=font)
    left, top = 0.0, 24
    for text, colour in key_of(scene):
        needs = 30 + font.getlength(text)
        if left + needs > wide:
            left, top = 0.0, top + 18
        pen.rectangle((left, top, left + 12, top + 12), fill=colour, outline=INK)
        pen.text((left + 17, top - 1), text, fill=INK, font=font)
        left += needs
    if scene.shade:
        field = scene.shade.field
        low, high = field.runs
        colours = between(FIELD, np.linspace(low, high, 200)[None, :], field.runs)
        bar = Image.fromarray(np.repeat(colours, 12, axis=0).astype(np.uint8))
        first = f"{field.low} ({low:g})"
        pen.text((0, top + 19), first, fill=INK, font=font)
        start = round(font.getlength(first)) + 8
        key.paste(bar, (start, top + 20))
        pen.text((start + 208, top + 19), f"{field.high} ({high:g})", fill=INK, font=font)
    else:
        text = f"Land is green where low, brown further up, white at 60 m. A darker line: {STEP_UP} m up."
        pen.text((0, top + 19), text, fill=INK, font=font)
    if scene.numbers and window.pixels >= CLOSE:
        pen.text((0, top + 37), "The number on a plot is its id.", fill=INK, font=font)
    return key


def save(picture: Image.Image, path: Path) -> None:
    """As a small file: with 160 colours, which is enough for a map."""
    path.parent.mkdir(parents=True, exist_ok=True)
    few = picture.quantize(160, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    few.save(path, optimize=True)


def save_sheet(path: Path, rows: Sequence[Sequence[Image.Image]]) -> None:
    """Several pictures as one, and says how large the file is."""
    heights = [max(panel.height for panel in row) for row in rows]
    sheet = Image.new("RGB", (max(sum(one.width for one in row) for row in rows), sum(heights)), "white")
    for number, row in enumerate(rows):
        for column, panel in enumerate(row):
            sheet.paste(panel, (sum(one.width for one in row[:column]), sum(heights[:number])))
    save(sheet, path)
    print(f"{path}: {path.stat().st_size / 1000:.0f} kB")
