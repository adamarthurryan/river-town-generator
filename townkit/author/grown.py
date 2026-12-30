"""`grow`: writes a town to a file, and makes the pages on which it can be opened.

The viewers in `web/` know their towns by a list in the page. So the towns grown here lie in a folder of
their own, `web/grown/`, with a copy of both pages in which the list names what is in that folder. The pages
are made anew each time. Git leaves the folder out, and the chosen towns in `web/` are not touched.
"""

import json
import re
from collections.abc import Collection
from pathlib import Path
from tempfile import TemporaryDirectory

from .growing import grow, year_in
from .look import facts_of
from .saving import save_town
from .scenario import Scenario, put_together

WEB = Path(__file__).parents[2] / "web"
FOLDER = WEB / "grown"
PAGES = ("index.html", "3d.html")
FIRST_TOWN = "millford"
"""The town that the pages in `web/` open with."""


def grow_to_file(scenario: Scenario, seed: int, year: int | None = None, file: Path | None = None) -> str:
    """Says where the file is, and how to open it. A town in a file of one's own choice gets no page."""
    run = grow(scenario, seed, year_in(scenario, year))
    stem = f"{scenario.name.lower().replace(' ', '-')}-{seed}" + (f"-{run.world.year}" if year else "")
    path = file or FOLDER / f"{stem}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    save_town(run, put_together(scenario), path)
    lines = [
        f"{path.resolve()}",
        f"{scenario.name}, seed {seed}, {scenario.first} to {run.world.year}: {facts_of(run.world)}.",
    ]
    if file is None:
        make_pages(FOLDER, path.stem)
        lines += [
            "To open it: python -m http.server -d web, and then http://localhost:8000/grown/",
            f"In 3D: http://localhost:8000/grown/3d.html?town={path.stem}",
        ]
    return "\n".join(lines)


def town_text(scenario: Scenario, seed: int, year: int | None = None, left_out: Collection[str] = ()) -> str:
    """The file that `grow --out` would write, as text. For the tools in `tools/`, and the towns that are kept
    in `tests/` as a measure, which leave out `saving.LAND_AND_WOOD`."""
    run = grow(scenario, seed, year_in(scenario, year))
    with TemporaryDirectory() as folder:
        path = Path(folder) / "town.json"
        save_town(run, put_together(scenario), path, left_out)
        return path.read_text(encoding="utf-8")


def make_pages(folder: Path, opened: str) -> None:
    """The viewers for all towns in a folder. `opened` is the one that they begin with."""
    towns = [[path.stem, title_of(path)] for path in sorted(folder.glob("*.json"))]
    listed = f"const TOWNS={json.dumps(towns)};"
    for name in PAGES:
        page = (WEB / name).read_text(encoding="utf-8")
        page, found = re.subn(r"const TOWNS=\[.*\];", lambda _: listed, page)
        if found != 1:
            raise ValueError(f"web/{name} has no list of towns in one line, `const TOWNS=[...];`")
        page = page.replace(f"'{FIRST_TOWN}'", json.dumps(opened))
        (folder / name).write_text(page, encoding="utf-8")


def title_of(path: Path) -> str:
    """As the list on the page has it. The first row is the second line of the file."""
    with path.open(encoding="utf-8") as lines:
        next(lines)
        meta = json.loads(next(lines).rstrip(",\n"))
    named = meta["name"]
    if meta.get("scenario") and not named.startswith(meta["scenario"]):
        named += f" ({meta['scenario']}, seed {meta['seed']})"
    return f"{named}, {meta['start']} to {meta['end']}"
