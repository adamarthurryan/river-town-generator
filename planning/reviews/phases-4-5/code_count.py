"""The count of the end of phase 4 (row 388): what the towns need of the new generator, without the kernel and
the author tools, against what it replaced of the old, in "parts" (names, numbers, texts, calls and sums), as
`planning/reviews/r3d-trial/trials.py code` counts them.

    python planning/reviews/phases-4-5/code_count.py

Replaced: every method of the old `Town` but those of events, walls, losses and nature (`LEFT`), and of the
other files what phase 4 ported (`ELSE`), with `market_street` of events.py (4.7). The loader, `mechanisms` and
`roles` are left out on both sides, for the author tools took their place."""

import ast, sys
from pathlib import Path

sys.path.insert(0, "planning/reviews/r3d-trial")
from trials import measure, own_nodes

R = Path("rivertown")
town = [n for n in own_nodes(R / "town.py").body if isinstance(n, ast.ClassDef) and n.name == "Town"][0]
methods = {n.name: n for n in town.body if isinstance(n, ast.FunctionDef)}
LEFT = {
    "lose",
    "fence",
    "open_gates",
    "move_heart",
    "set_wall",
    "unwall",
    "outside",
    "events",
    "mend",
    "rebuild",
    "nature",
    "gained",
    "lost_ground",
    "reached",
    "soak",
    "closing",
}
ported_town = measure([m for k, m in methods.items() if k not in LEFT])[1]
left_town = measure([m for k, m in methods.items() if k in LEFT])[1]
ELSE = {
    "land": ("Land", "River", "offered", "make", "check", "needs"),
    "roads": None,
    "shapes": None,
    "plots": ("Frame", "Strips", "Courtyards"),
    "fields": tuple(
        n
        for n in "field cells walk nearness centrality distance traffic privacy steepness flood water downstream land_value neighbours density taste emitted score sample ground behind appraise chart columns weigh known check".split()
    ),
    "layers": None,
    "outside": None,
    "people": None,
    "export": None,
    "losses": ("join", "lay", "give_up"),
    "events": ("market_street",),
}
other = 0
for f, names in ELSE.items():
    body = own_nodes(R / f"{f}.py").body
    other += measure([n for n in body if names is None or getattr(n, "name", "") in names])[1]
print(
    "Town ported",
    ported_town,
    "left",
    left_town,
    "other files ported",
    other,
    "total replaced",
    ported_town + other,
)
whole = sum(measure(own_nodes(f).body)[1] for f in R.glob("*.py"))
print(
    "rivertown whole",
    whole,
    "of which loader, mechanisms, roles",
    sum(measure(own_nodes(R / f"{f}.py").body)[1] for f in ("scenario", "mechanisms", "roles")),
)


def parts(paths):
    return sum(measure(own_nodes(p).body)[1] for p in paths)


T = Path("townkit")
P = Path("packs")
new = {k: parts(sorted((T / k).glob("*.py"))) for k in ("kernel", "ground", "model", "common", "author")}
packs_site = parts(sorted((P / "sites").rglob("*.py")))
packs_rest = parts([p for p in sorted(P.rglob("*.py")) if "sites" not in p.parts])
print(new, "packs sites", packs_site, "packs rest", packs_rest)
need = new["ground"] + new["model"] + new["common"]
print("towns need, code only:", need, "with packs:", need + packs_site + packs_rest)
print(
    "ratio code only %.2f, with packs %.2f"
    % (need / (ported_town + other), (need + packs_site + packs_rest) / (ported_town + other))
)

# ---- The end of phase 5 (task 5.10). Phase 5 ported the rest of what the four scenarios need: events, walls,
# losses, nature and the shore. So what is replaced is now all of the old generator but the loader,
# `mechanisms` and `roles` (as before), and what phase 6 is to port: the remains of an earlier people
# (`past.py`) and the planned grid (`plan.py`). On the new side the oasis site is left out: the old generator
# had no oasis.
later = sum(measure(own_nodes(R / f"{f}.py").body)[1] for f in ("scenario", "mechanisms", "roles", "past", "plan"))
replaced_5 = whole - later
oasis = parts([P / "sites" / "oasis.py"])
with_packs_5 = need + packs_site - oasis + packs_rest
print("phase 5: replaced", replaced_5, "oasis", oasis)
print("phase 5 ratio code only %.2f, with packs %.2f" % (need / replaced_5, with_packs_5 / replaced_5))
