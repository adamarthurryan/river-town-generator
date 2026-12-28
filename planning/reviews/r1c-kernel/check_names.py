"""Holds the list of names in README.md to the code: every public name of townkit/kernel once, and no other.

python planning/reviews/r1c-kernel/check_names.py
"""

import ast
import re
import sys
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).parent
KERNEL = HERE.parents[2] / "townkit" / "kernel"


def names_in(module: Path) -> Iterator[str]:
    """Whatever a module defines at its top, but for what begins with an underscore."""
    for node in ast.parse(module.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.ClassDef | ast.FunctionDef):
            yield node.name
        elif isinstance(node, ast.TypeAlias):
            yield node.name.id
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            yield from (target.id for target in targets if isinstance(target, ast.Name))


def main() -> None:
    in_code = sorted(
        f"{module.stem}.{name}"
        for module in KERNEL.glob("*.py")
        for name in names_in(module)
        if not name.startswith("_")
    )
    text = (HERE / "README.md").read_text(encoding="utf-8")
    listed = re.findall(r"^\| `(\w+\.\w+)` \| ([PMK]) \|", text, re.MULTILINE)
    in_list = sorted(name for name, _ in listed)
    print("in the code, not in the list:", sorted(set(in_code) - set(in_list)))
    print("in the list, not in the code:", sorted(set(in_list) - set(in_code)))
    counts = {user: sum(1 for _, one in listed if one == user) for user in "PMK"}
    print(f"{len(in_code)} names in the code, {len(in_list)} in the list: {counts}")
    sys.exit(in_code != in_list)


if __name__ == "__main__":
    main()
