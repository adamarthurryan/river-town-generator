"""Makes the hand-made world of review R1.c, saves it, tells what is in it, and takes pictures of it.

PYTHONPATH=. python planning/reviews/r1c-kernel/build_world.py FOLDER [--pictures]

The world itself is written out in tests/common/hand_made_world.py, for a test holds it to the rules. FOLDER
gets town.json. With --pictures it also gets a copy of the viewers in web/, which open the file there, and a
picture for each of some years. That needs node, and Playwright with its Chromium.
"""

import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

from tests.common import hand_made_world as hand_made
from townkit.kernel.export import save
from townkit.kernel.records import Record
from townkit.kernel.world import World

HERE = Path(__file__).parent
ROOT = HERE.parents[2]


def print_history(world: World) -> None:
    for act in world.history.acts:
        touched = [
            f"{verb} {len(ids)}"
            for verb in ("added", "ended", "reshaped", "changed")
            if (ids := getattr(act, verb))
        ]
        print(f"{act.year}  {act.by.name:20} {act.why.key:18} {', '.join(touched)}")


def take_pictures(town: Path, folder: Path) -> None:
    """The viewers open towns by name, so the file stands in for one of theirs, in a copy."""
    copy = folder / "web"
    shutil.copytree(ROOT / "web", copy, ignore=shutil.ignore_patterns("*.json"), dirs_exist_ok=True)
    shutil.copy(town, copy / "millford.json")
    subprocess.run(["node", str(HERE / "pictures.cjs"), str(copy), str(folder)], check=True)


def main() -> None:
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    world = hand_made.build(checks=[hand_made.faces_a_street])
    town = folder / "town.json"
    save(world, town, hand_made.WORDS, hand_made.META, hand_made.land_rows())
    print_history(world)
    print("records:", dict(Counter(thing.kind for thing in world.ask.ever(Record))))
    print("standing at the end:", dict(Counter(thing.kind for thing in world.ask.standing(Record))))
    print(f"{town}: {town.stat().st_size} bytes")
    if "--pictures" in sys.argv:
        take_pictures(town, folder)


if __name__ == "__main__":
    main()
