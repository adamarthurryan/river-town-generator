"""The commands: `python -m townkit <command>`. Each is a function that is handed what was typed, and gives 0
if all is well. `try`, `look` and `explain` (task 3.10) join them in `main`."""

import argparse
from collections.abc import Sequence

from .check import check
from .describe import describe


def run_check(typed: argparse.Namespace) -> int:
    findings = check(typed.scenario)
    print(findings)
    return 1 if findings.refusals else 0


def run_describe(typed: argparse.Namespace) -> int:
    print(describe())
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m townkit", description="Tools for whoever writes a pack.")
    commands = parser.add_subparsers(required=True, metavar="command")

    checks = commands.add_parser("check", help="all that is wrong with a scenario, before a town is grown")
    checks.add_argument("scenario", help="the name of a file in packs/scenarios/, or a path")
    checks.set_defaults(run=run_check)

    describes = commands.add_parser("describe", help="the vocabulary: every class, number and field there is")
    describes.set_defaults(run=run_describe)

    typed = parser.parse_args(arguments)
    return typed.run(typed)
