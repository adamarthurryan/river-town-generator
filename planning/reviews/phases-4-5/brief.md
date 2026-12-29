# The brief for each task of phases 4, 5 and 5b

Given by the lead to the agent that does one task. The task's own part is in the prompt.

You do one task of the redesign of a town generator, in /home/user/river-town-generator on branch `claude/compassionate-bell-bw97s3`. Do not commit or push; the lead does. Do not change `rivertown/`, `web/`, or the rules in `tests/rules.py`. The user is not asked anything until the end of phase 5b: decide what is yours to decide, and write down what is the user's.

## Read first

- `CLAUDE.md`, all of it.
- `DECISIONS.md`: all rows, especially those from 381.
- `planning/redesign-plan.md`:
  - "For whoever starts";
  - the standards;
  - "How the work is run";
  - the table, the notes and "Done when" of the task's phase;
  - every handover of the phase so far, and the notes between them.
- `planning/reviews/phases-4-5/README.md`.
- The research notes in `ideas/research/` that bear on the task.
- In `docs/how-it-works.md`, the parts on what the task ports, and the old code in `rivertown/` that does it.

## How

- **Port, do not think up again.** The mechanism and the pack's numbers come from the old generator and its data (`scenarios/`).
- **Each act is a project of the actor who would do it.** It has a reason recorded as data, in the shape the earlier tasks used (wants, causes, projects; one act, one decision).
- **Every judgement number is a named param** with a unit and a meaning, marked `guess` where it is one.
- **The research may correct a pack number.** Where it shows a number is wrong, you may set it from the research, with its source in a comment and marked a guess. Anything larger goes in the handover as a proposal.
- **Never tune toward a picture.**
- **If the kernel or `townkit/model` must change, keep it small,** and say why in the handover.

## Done when

- `ruff format --check`, `ruff check`, `pyright` and `pytest` (the quick set) are all clean.
- There are tests on hand-made worlds.
- You have run `python tools/compare.py --new`, then `--write`. Say what changed in the kept towns.
- You have run `python -m townkit try <scenario> --seeds 1-3`. Report the town rules, the seconds against the 60 s limit, and the counts the task is about.
- There are one or two pictures from `python -m townkit look`, or a small script in `planning/reviews/phases-4-5/`. Look at each with your Read tool.
- `describe` stays under its word limit. If it can't, trim it (`seldom_set`), or raise the limit with a reason in the test's comment.
- "Handover, <task>" is written in the plan after the last handover. The plan's status line, its item 5 and `CLAUDE.md` (state, and the `townkit/` row) say the task is done and which is next.
- `docs/redesign/7-authoring-format.md` is updated if what a pack writes changes.
- A section "### <task> <title>" is appended to `planning/reviews/phases-4-5/README.md`, in the style of the sections there. Give the picture's path and what it shows. Mark decisions "**Taken, to confirm:**". Add proposals and what is odd. A few lines, in plain short sentences.

Report to the lead, briefly:

- what you ported;
- the numbers;
- what the picture shows;
- what you left undone;
- the path of the best picture for the user.
