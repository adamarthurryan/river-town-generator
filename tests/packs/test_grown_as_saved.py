"""The small towns kept in tests/packs/grown/ grow again the same, and keep the town rules.

When one differs, `python tools/compare.py --new` says how, and `--write` saves them once that is explained.
"""

import importlib
import tomllib
from pathlib import Path
from typing import Any

import pytest

from townkit.author.check import load, module_of
from townkit.author.grown import town_text
from townkit.author.saving import LAND_AND_WOOD

RULES: Any = importlib.import_module("rules")
FOLDER = Path(__file__).with_name("grown")
TOWNS: list[dict[str, Any]] = tomllib.loads((FOLDER / "towns.toml").read_text(encoding="utf-8"))["towns"]
LARGEST = 160_000
"""Bytes. A file that is larger is no longer small. It was 100,000 until the great works (5.1) drew more
households: seed 2 has 149 in 1200, against 71 before, and its market place and bridge are worth keeping.
It was 150,000 until the wall (5.2): seed 2 is walled by 1200, which is worth keeping too."""


@pytest.mark.parametrize("town", TOWNS, ids=[town["name"] for town in TOWNS])
def test_a_kept_town_grows_again_the_same(town: dict[str, Any]) -> None:
    file = FOLDER / f"{town['name']}.json"
    grown = town_text(load(module_of(town["scenario"])), town["seed"], town["until"], LAND_AND_WOOD)
    assert grown == file.read_text(encoding="utf-8"), "see how: python tools/compare.py --new"


@pytest.mark.parametrize("town", TOWNS, ids=[town["name"] for town in TOWNS])
def test_a_kept_town_keeps_the_rules_and_is_small(town: dict[str, Any]) -> None:
    file = FOLDER / f"{town['name']}.json"
    assert RULES.problems(RULES.from_file(file)) == []
    assert file.stat().st_size < LARGEST
