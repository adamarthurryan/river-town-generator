# 6. Getting there

**Overtaken (Dec 28, 2026) by [`planning/redesign-plan.md`](../../planning/redesign-plan.md).** This note planned to refactor today's code in place, keeping today's towns through the first half. Since then the user has said that today's towns may be lost and that packs are written by a language model. The plan builds a new generator beside the old one, with packs in Python. The note is kept for its reasoning on the order of steps.

How to reach the recommended design (the foundation, then B, written down in packs, in Python) from today's code. In steps, each of which leaves a generator that runs and towns that can be looked at. No step is "write it all again".

The steps fall in two halves. In the first, **the towns do not change**, and `tools/compare.py` is the proof of each step. In the second they do, and batches of towns (`tools/report.py`) are the judge.

## First half: the same towns, on a foundation

| # | Step | What it leaves | Size |
| --- | --- | --- | --- |
| 1 | Split the long lines; set up a formatter and a type checker | Code that can be diffed and stepped through | S |
| 2 | Typed records. A class for each kind, with what is saved marked. The exporter and a schema come from the classes; the file gets a version | No `keep` list; no misspelt keys | M |
| 3 | `ask` and transactions round `Town`. Verbs and helpers stop setting `T.something`. A test holds it, as `test_structure.py` holds the reading of data | The blackboard is an interface | L |
| 4 | Views in place of `stale`, `survey()`, `find_centres()`, `join_roads()`. A spatial index as one of them | Less to remember, and a faster `claim()` | M |
| 5 | Reasons and parameters: sentences to the packs' data, numbers named and declared | No text in code; a guide that is generated | M |
| 6 | The site contract: a base class with everything a site must give, and features (crossings, flow, shore) in place of `L.ford` and `'sea' in offers` | The oasis has a place to stand | M |

After step 6 the review's flaws of structure are gone, and nothing about the towns has been decided.

**Then one step that changes every town once, on purpose:**

| # | Step | What it leaves | Size |
| --- | --- | --- | --- |
| 7 | Random streams by owner: each plot, street and actor draws for itself | From here on, `compare.py` can say what a change did, house by house | M |

It comes last in this half so that steps 1 to 6 can be proved against today's towns, and first before the second half so that every step there can be judged.

## Second half: the model

| # | Step | What it leaves | Size |
| --- | --- | --- | --- |
| 8 | Packs. Code moves to the part that owns it: the shore to the harbour, the grid to the Romans, remains to a pack of their own. Strategies where cultures differ (direction A) | Culture logic out of the shared code | M |
| 9 | Actors, wants and projects for what is nearly that already: households, crafts, compounds, lanes. `settle`, `found`, `lane`, `nook` and `way` become projects | The new model, on the half of the generator that fits it best | L |
| 10 | Events sorted by who acts. Those of people become *given* wants, each verb a project held by its maker. Those of nature become processes of the site, which see the ground only. Those from outside become conditions and shocks of the context. The one slot for an event in a turn goes | One model. Dates are still history's | M |
| 11 | Standing wants: a way out, a gate, a home, a landing. `losses.py` shrinks to "the ground is gone" | The known faults close as a class | M |
| 12 | Growth as a want: livings and newcomers in place of the curve | Sprint 1b, task 2 | L |
| 13 | Centres in place of the heart. Peoples as sets of actors | Quarters, and two peoples in one town | L |
| 14 | Wants with a cause in place of given ones, one at a time: what people do comes out of the town and the pressures on it. Nature's acts lose their years and keep a rate | The rule for dates ([README](README.md#where-dates-come-from-the-rule)). A given date that is left is a cause still to be found | L |

## Where the planned sprints fit

- **Sprint 1b (livelihoods)** is steps 11 and 12, with the research and the balance it already plans. Built on today's code, it would put livelihoods beside the growth curve, the events and the agents: a fourth kind of behaviour. Built after step 10, it is a want and two projects.
- **Sprint 1c (the caravan city)** needs step 6 for the oasis, and is far easier after 13 for its quarters. Its culture and context are data, and can be written at any time.

So there is a real choice of order:

| Order | For | Against |
| --- | --- | --- |
| **Foundation first** (1 to 7), then the sprints on the new model | Each sprint is built once, the right way round | Many weeks with no new town to show |
| **Sprints first**, as planned, then the redesign | New towns soon | 1b and 1c are written against the grain, and written again later |
| **Interleaved**: steps 1, 2, 6 and 7; then 1c's site and culture; then 3 to 5 and 8 to 12 with 1b inside; then 13 with 1c's quarters | Something to look at all along. The cheap steps come first | Needs discipline: the oasis must not reach round the contract |

The interleaved order is the one this note would choose.

## What could go wrong

- **The first half drags.** Refactoring with no new towns is dull, and step 3 is large. Guard: each step is proved by `compare.py` and merged by itself.
- **The second half cannot be balanced.** Towns under the new model are worse for a while. Guard: step 10 keeps every date as it is, so the model changes before the behaviour does; and no step is merged until a batch report has been looked at.
- **The kernel grows opinions.** The pull to put "just this one rule" into the kernel does not stop. Guard: the kernel holds no word for anything in a town but ground, thing, actor, process, condition and centre, and a test can hold that, as one holds the reading of data today.
- **The design is wrong somewhere.** It is a sketch. Guard: before step 9, write one project (`cut_lane`) and one standing want (`way out`) against the foundation as a trial, and change this note by what is learnt.
