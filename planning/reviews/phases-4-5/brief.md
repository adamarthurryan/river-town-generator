# The brief for each task of a phase

Given by the lead to the agent that does one task. The task's own part is in the prompt. Written for phases 4, 5 and 5b; brought up to date for phase 6 on Dec 30, 2026.

You do one task of the redesign of a town generator, in /home/user/river-town-generator on the branch the lead names. Do not commit or push; the lead does. Do not change `rivertown/`, `web/`, or the rules in `tests/rules.py`. Decide what is yours to decide, and write down what is the user's for the phase's review page.

## Read first

- `CLAUDE.md`, all of it.
- `DECISIONS.md`: all rows, especially those from 381.
- `planning/redesign-plan.md`:
  - "Handoff notes" at the top;
  - "For whoever starts", with "How the work is run";
  - the standards;
  - the table, the notes and "Done when" of the task's phase.
- `docs/how-it-works.md`: "Start here", section 12 (how to change it), and the parts on what the task touches.
- The build log of the phase so far (`planning/build-log/phase-N.md`). Older logs only for a module you change.
- The phase's review page in `planning/reviews/`.
- The research notes in `ideas/research/` that bear on the task.
- The old code in `rivertown/` that the task ports.

## How

- **Port, do not think up again.** The mechanism and the pack's numbers come from the old generator and its data (`scenarios/`).
- **Each act is a project of the actor who would do it.** It has a reason recorded as data, in the shape the earlier tasks used (wants, causes, projects; one act, one decision).
- **Every judgement number is a named param** with a unit and a meaning, marked `guess` where it is one.
- **The research may correct a pack number.** Where it shows a number is wrong, you may set it from the research, with its source in a comment and marked a guess. Anything larger goes in the handover as a proposal.
- **Never tune toward a picture.**
- **If the kernel or `townkit/model` must change, keep it small,** and say why in the handover.

## Working habits

Most of an agent's time in phases 4 and 5 went to waiting on the machine. So:

- Wait for a background run with a tool that wakes you when it ends. Never `sleep N`.
- While you work, try a small seed (seed 3) and the kept towns (`tools/compare.py --new`). Grow seeds 1 to 8 only at the end of a phase.
- Run the tests of the files you touched first, and the quick set once before you hand back.
- There is no time limit (row 394). Do not make a speed pass.
- Write status in one place: your handover in the build log. The lead keeps the plan's handoff notes and `CLAUDE.md`.

## Done when

- `ruff format --check`, `ruff check`, `pyright` and `pytest` (the quick set) are all clean.
- There are tests on hand-made worlds.
- You have run `python tools/compare.py --new`, then `--write`. Say what changed in the kept towns.
- You have run `python -m townkit try <scenario> --seeds 3`. Report the town rules and the counts the task is about. Seeds 1 to 8 are grown at the end of the phase, not for each task.
- There are one or two pictures from `python -m townkit look`, or a small script in the phase's review folder. Look at each with your Read tool.
- `describe` stays under its word limit. If it can't, trim it (`seldom_set`), or raise the limit with a reason in the test's comment.
- "## Handover, <task>" is written in the phase's build log, `planning/build-log/phase-N.md`, after the last one. Not in the plan. Write the task's status there only; the lead updates the plan and `CLAUDE.md`.
- `docs/redesign/7-authoring-format.md` is updated if what a pack writes changes.
- A section "### <task> <title>" is appended to the phase's review page in `planning/reviews/` (for phases 4, 5 and 5b, `phases-4-5/README.md`), in the style of the sections there. Give the picture's path and what it shows. Mark decisions "**Taken, to confirm:**". Add proposals and what is odd. A few lines, in plain short sentences.

Report to the lead, briefly:

- what you ported;
- the numbers;
- what the picture shows;
- what you left undone;
- the path of the best picture for the user.
