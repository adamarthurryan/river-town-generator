"""The commands: `python -m townkit <command>`. Each is a function that is handed what was typed, and gives 0
if all is well."""

import argparse
import re
from collections.abc import Callable, Sequence
from pathlib import Path

from townkit.ground.maps import Place

from .check import check
from .describe import describe
from .explain import explain
from .growing import NotGrownError, WrongAskError, sound_scenario
from .grown import grow_to_file
from .guesses import guesses_in
from .look import FOLDER, look
from .scenario import put_together
from .trial import try_out

ABOUT = """\
Tools for whoever writes a pack. The way round: describe, write, check, try, look, explain,
and grow for a file that the viewers can open.
`try`, `look`, `explain` and `grow` run `check` first, and stop with what it says. They grow the town anew
each time: the same scenario and seed give the same town, and to an earlier year the same town as it was
then."""

EXITS = """\
Exit code: 0 if all is well, also with warnings; 1 if something is wrong with the scenario, or if a seed gives
no town; 2 if what was typed cannot be answered."""


def run_check(typed: argparse.Namespace) -> int:
    findings = check(typed.scenario)
    print(findings)
    return 1 if findings.refusals else 0


def run_describe(typed: argparse.Namespace) -> int:
    print(guesses_in(put_together(sound_scenario(typed.guesses))) if typed.guesses else describe())
    return 0


def run_try(typed: argparse.Namespace) -> int:
    text, all_grew = try_out(sound_scenario(typed.scenario, typed.craft), typed.seeds, typed.until)
    print(text)
    return 0 if all_grew else 1


def run_look(typed: argparse.Namespace) -> int:
    scenario = sound_scenario(typed.scenario, typed.craft)
    print(look(scenario, typed.seed, typed.year, typed.field, typed.close, typed.out, typed.materials))
    return 0


def run_explain(typed: argparse.Namespace) -> int:
    scenario = sound_scenario(typed.scenario, typed.craft)
    print(explain(scenario, typed.seed, at=typed.at, entry_id=typed.id, year=typed.year))
    return 0


def run_grow(typed: argparse.Namespace) -> int:
    print(grow_to_file(sound_scenario(typed.scenario), typed.seed, typed.year, typed.out))
    return 0


# ---- What can be typed


def seeds_in(text: str) -> list[int]:
    """`1-3`, `7` or `1,4,8-10`."""
    if not re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", text):
        raise argparse.ArgumentTypeError(f"'{text}' is not of the form 1-3, 7 or 1,4,8-10")
    seeds: list[int] = []
    for part in text.split(","):
        first, _, last = part.partition("-")
        seeds += range(int(first), int(last or first) + 1)
    if not seeds:
        raise argparse.ArgumentTypeError(f"'{text}' names no seed: write the lower one first")
    return list(dict.fromkeys(seeds))


def place_in(text: str) -> Place:
    try:
        east, south = map(float, text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not of the form 640,455") from None
    return east, south


def parser() -> argparse.ArgumentParser:
    whole = argparse.ArgumentParser(
        prog="python -m townkit",
        description=ABOUT,
        epilog=EXITS,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = whole.add_subparsers(required=True, metavar="command")

    def command(
        name: str, run: Callable[[argparse.Namespace], int], about: str, more: str = ""
    ) -> argparse.ArgumentParser:
        one = commands.add_parser(name, help=about, description=f"{about}. {more}", epilog=EXITS)
        one.set_defaults(run=run)
        return one

    def scenario_of(one: argparse.ArgumentParser) -> None:
        one.add_argument(
            "scenario", help="the name of a file in packs/scenarios/, or a path inside the project"
        )

    def craft_of(one: argparse.ArgumentParser) -> None:
        about = "let all who come seek a home as this craft does, to see where they would live"
        one.add_argument("--as", dest="craft", metavar="CRAFT", help=about)

    def seed_and_year_of(one: argparse.ArgumentParser) -> None:
        scenario_of(one)
        one.add_argument("--seed", type=int, default=1, help="which town (1)")
        one.add_argument("--year", type=int, help="as it is in this year (the last of the scenario)")

    describes = command("describe", run_describe, "the vocabulary: every class, number and field there is")
    describes.add_argument(
        "--guesses",
        metavar="SCENARIO",
        help="instead, every number marked as a guess that a town of this scenario is grown from, "
        "by the line of the pack that made what it is of",
    )

    scenario_of(command("check", run_check, "all that is wrong with a scenario, before a town is grown"))

    tries = command(
        "try",
        run_try,
        "grows a few towns, and says what came of them",
        "A column for each seed: who came, what was done for each want and what came to nothing, what fell, "
        "which sentences were given. Above it stand warnings of what is wrong in any town. All else is fact, "
        "and nothing to aim at.",
    )
    scenario_of(tries)
    craft_of(tries)
    tries.add_argument("--seeds", type=seeds_in, default=[1, 2, 3], help="such as 1-3, 7 or 1,4,8-10 (1-3)")
    tries.add_argument("--until", type=int, metavar="YEAR", help="stop in this year, for a small town")

    looks = command(
        "look",
        run_look,
        "a picture of a town, or of a field over its land",
        "Prints the path of a png. Open it: a town that ran is not yet one that makes sense. The numbers "
        "along its edges are metres to the east and to the south, for `explain --at`.",
    )
    seed_and_year_of(looks)
    craft_of(looks)
    looks.add_argument(
        "--field", help="colour the land by this field, such as near.heart, at the end of that year"
    )
    looks.add_argument(
        "--close", action="store_true", help="only what is round the heart, with the ids of plots"
    )
    looks.add_argument(
        "--materials", action="store_true", help="houses in the colour of what they are built of"
    )
    looks.add_argument("--out", type=Path, metavar="FILE", help=f"where to write it (a name in {FOLDER}/)")

    explains = command(
        "explain",
        run_explain,
        "why something stands where it does",
        "Its life, who made it, and the choice behind it: the place that was taken beside the next best and "
        "the average, by field, and why it was given its sentence.",
    )
    seed_and_year_of(explains)
    craft_of(explains)
    which = explains.add_mutually_exclusive_group(required=True)
    which.add_argument("--at", type=place_in, metavar="EAST,SOUTH", help="what stands there, in metres")
    which.add_argument("--id", type=int, help="of a plot, a house, a road, the heart or a household")

    grows = command(
        "grow",
        run_grow,
        "writes a town to a file, whole, for the viewers",
        "Without --out it goes into web/grown/, with pages that open the towns there. It says how.",
    )
    seed_and_year_of(grows)
    grows.add_argument("--out", type=Path, metavar="FILE", help="where to write it, without any page")
    return whole


def main(arguments: Sequence[str] | None = None) -> int:
    typed = parser().parse_args(arguments)
    try:
        return typed.run(typed)
    except NotGrownError as error:
        print(error)
        return 1
    except WrongAskError as error:
        print(error)
        return 2
