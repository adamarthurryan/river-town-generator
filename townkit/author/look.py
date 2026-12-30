"""`look`: a picture of a town, or of a field over its land, for a model that opens it.

The metres along its edges are those that `explain --at` takes, and the numbers on the plots, in a close
picture, are the ids for `explain --id`.
"""

from pathlib import Path

import numpy as np

from townkit.common.households import Household, home_of
from townkit.common.kinds import Heart
from townkit.common.widen_street import street_widths
from townkit.kernel.world import World
from townkit.model.fields import Weights
from townkit.model.outlook import Outlook
from townkit.model.turn import Run

from .growing import field_name, grow, number, year_in
from .picture import Shade, draw, save, town_scene
from .scenario import Scenario, culture_of

FOLDER = Path("looks")
"""Where pictures go if no file is named. Git leaves it out."""
WHOLE, NEAR = 1100, 1000
"""How wide the map is, in pixels: all of it, and a part."""
ROUND_THE_HEART = 320
"""Metres from side to side of a close picture."""


def look(
    scenario: Scenario,
    seed: int,
    year: int | None = None,
    field: str | None = None,
    close: bool = False,
    file: Path | None = None,
    materials: bool = False,
) -> str:
    """Writes the picture, and says where it is and what is on it."""
    run = grow(scenario, seed, year_in(scenario, year))
    world = run.world
    shade = shade_of(run, field) if field else None
    title = f"{scenario.name}, seed {seed}, {world.year}: {facts_of(world)}"
    if shade:
        title += f". Field '{shade.field.name}'"
    names = [one.name for one in culture_of(scenario).materials] if materials else []
    scene = town_scene(world, title, shade=shade, widths=street_widths(run.sorts), materials=names)
    parts = [scenario.name.lower().replace(" ", "-"), str(seed), str(world.year)]
    parts += [field] if field else []
    parts += ["close"] if close else []
    parts += ["materials"] if materials else []
    path = file or FOLDER / f"{'-'.join(parts)}.png"
    save(draw(scene, NEAR if close else WHOLE, ROUND_THE_HEART if close else None), path)
    lines = [f"{path.resolve()}", title]
    lines += [
        f"The heart is at {heart.geom.x:.0f},{heart.geom.y:.0f}." for heart in world.ask.standing(Heart)
    ]
    if shade:
        on_land = shade.values[~scene.ground.water]
        least, half, most = (number(one) for one in np.quantile(on_land, (0, 0.5, 1)).tolist())
        lines.append(
            f"'{shade.field.name}' is {shade.field.meaning}. On land it is from {least} to {most} here, and "
            f"half of the land has less than {half}."
        )
    return "\n".join(lines)


def shade_of(run: Run, name: str) -> Shade:
    """The field as people find it at the end of this turn, over every cell."""
    fields = run.fields.used_by(Weights("this picture", {field_name(run, name): 1}))
    return Shade(fields.find(name, "this picture"), Outlook(run.world, fields).map_of(name))


def facts_of(world: World) -> str:
    there = world.ask.standing(Household)
    homes = sum(home_of(world.ask, one) is not None for one in there)
    return f"{homes} homes" + (f", {len(there) - homes} households without" if homes < len(there) else "")
