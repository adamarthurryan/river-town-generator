"""A town that was grown, as a file that is whole: the records, the land, the country round it, and the story.

    save_town(grow(scenario, 3, 1750), put_together(scenario), path)

The kernel writes the records and the log. All else that the viewers read of a town is put together here.
"""

from collections.abc import Collection
from pathlib import Path

from townkit.common.charts import Charts, SeaBed, grid
from townkit.common.comers import Comers
from townkit.common.countryside import Countryside
from townkit.common.households import Households
from townkit.common.kinds import Heart
from townkit.common.widen_street import street_widths
from townkit.ground.land_rows import currents, land_rows
from townkit.kernel.export import Json, Row, save
from townkit.kernel.records import coordinates
from townkit.model.turn import Run

from .scenario import Parts

LAND_AND_WOOD = ("grid", "contour", "trees", "map")
"""Rows that make up most of a small file, and say nothing of the town itself: the heights and rock of every
cell, the lines of height, the wood, and the maps of fields, which are worked out from the rest. The towns
kept in `tests/` as a measure leave them out."""


def save_town(run: Run, parts: Parts, path: Path, left_out: Collection[str] = ()) -> None:
    """Writes the town as it is now. It changes nothing, so a town that is saved twice gives the same file.
    Rows of the kinds in `left_out` are not written, such as `LAND_AND_WOOD`."""
    ground = run.first_ground
    charts = [*(one.rows() for one in run.noted if isinstance(one, Charts | SeaBed))]
    rows = [
        *land_rows(ground),
        *Countryside().rows(run.world, ground),
        *(row for some in charts for row in some),
    ]
    rows = [row for row in rows if row["kind"] not in left_out]
    save(run.world, path, parts.words(), meta_of(run, parts), rows)


def meta_of(run: Run, parts: Parts) -> Row:
    """What the viewers want to know of the whole, beside what the kernel knows."""
    ask = run.world.ask
    ground = run.first_ground
    trades: list[Json] = [
        {"id": craft.name, "title": craft.title}
        for sort in run.sorts
        if isinstance(sort, Households)
        for craft in sort.crafts
    ]
    culture = parts.culture
    named = culture.town_name.draw(run.world.seed) if culture.town_name else None
    farmland = culture.farmland.row() if culture.farmland else {}
    return {
        "name": named or f"{parts.scenario.name} {run.world.seed}",
        "scenario": parts.scenario.name,
        "heart": coordinates(ask.ever(Heart)[-1].geom, 0),
        "places": [place_row(one) for one in ask.ever(Comers)],
        "layers": [{"title": title, "start": year, "part": "context"} for year, title in run.times.told()],
        "rock": [layer.name for layer in ground.layers],
        "flow": currents(ground),
        "country": {"ground": parts.site.climate, **farmland},
        "water": parts.site.water_name,
        "trades": trades,
        "widths": list(street_widths(run.sorts)),
        "mapgrid": grid(ground),
        "closing": "",
    }


def place_row(comers: Comers) -> Row:
    """A place outside, where its road leaves the map."""
    east, south = comers.begins
    sea: Row = {"sea": True} if comers.way.by == "water" else {}
    return {"name": comers.place, "at": [round(east, 1), round(south, 1)], **sea}
