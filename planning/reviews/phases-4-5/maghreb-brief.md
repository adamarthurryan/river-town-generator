# The brief for the Maghreb pack (task 4.9b)

Two authors are given this same brief (row 391; plan, "4.9, two authors"). Each writes the pack in a copy of the project of their own and sees nothing of the other's.

- **The first author** knows nothing of the code. Use only:
  - `python -m townkit describe`, `check`, `try`, `look` and `explain`;
  - the example `tests/author/hamlet.py`, and the north-west European pack (`packs/cultures/northwest_europe.py`, `packs/contexts/medieval_europe.py`, `packs/scenarios/rivertown.py`);
  - the dead ends, already written for this culture: `packs/cultures/maghreb/dead_ends.py` and the small scenario `tests/packs/dead_end_town.py`;
  - `docs/redesign/7-authoring-format.md`;
  - the sources named below.

  Do not open `townkit/`, `rivertown/`, the tests (but the two files named) or the plan.
- **The second author** may read all of it.

## What to write

A people of the medieval Maghreb, and the town they build, as the old generator has them, in the new format. Great works and shocks (the suq as an event, the wall, the earthquake, plague, and the founding works) are left to phase 5. So is the harbour.

- The culture: `packs/cultures/maghreb/`, beside `dead_ends.py`, which it uses.
- The context: `packs/contexts/medieval_maghreb.py`, its years and its conditions.
- The tradition: `packs/traditions/islamic_town.py`.
- The scenario: `packs/scenarios/medina.py`, on the dry valley of `packs/sites/river.py`, with the map and years of `scenarios/medina.toml`.

## Where its content comes from

- **The research:** `ideas/research/medina-research.md`. No number goes in without a source or a `guess()`.
- **The old data,** whose numbers are the first choice:
  - `scenarios/cultures/maghreb.toml`;
  - `scenarios/contexts/medieval-maghreb.toml`;
  - `scenarios/traditions/islamic-town.toml`;
  - `scenarios/medina.toml`.
- **The old towns** to compare with: `web/medina-*.json`, if there are any, and `planning/reports/now/medina.html` (or make it with `python tools/report.py medina 1-8`).

## How

Follow this loop:

1. `describe`.
2. Write.
3. `check`, until clean.
4. `try medina --seeds 1-3`.
5. `look`, and open the pictures with your Read tool. Ask `explain` about what looks odd.

Do not commit.

- **Logic the vocabulary lacks:**
  - The first author writes it as a class in the pack, with what `townkit.author` and `townkit.author.making` give. Write down why it was needed.
  - The second author may change `common/` if two packs would need it. Write down why.
- **The town rules must find nothing,** and each town must grow in under 60 s.

## The log

Write it to `planning/reviews/phases-4-5/maghreb-log-<first|second>.md`, and answer each question:

- What was unclear in `describe` or the example, and what did you guess?
- Which word meant something else than you took it for? What showed it?
- What could not be said, and what did you do instead?
- Which messages were enough to mend a fault at once, and which were not? Quote them.
- What did you say twice?
- How many rounds of `check` and of `try`, and what changed after each?
- What would you change first?

Then add a short table of the towns, seeds 1 to 3:

- homes;
- share of homes on a dead end;
- crafts;
- seconds;
- the rules;

and the old medinas beside them where you can.

## Report

Report to the lead, briefly:

- the files;
- the numbers;
- the best picture;
- the three things in the format that cost you most.
