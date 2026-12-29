# R3.d: the trial as a whole

**Held Dec 29, 2026.** Go on, lanes first (row 387); the size of the code is accepted, and counted again after phase 4 (row 388). What this page wants changed in the plan is changed.

For the design review after task 3.11 of `planning/redesign-plan.md`, the end of phase 3. Phase 4 ports most of the old generator onto this, so it is the last cheap moment to change the design. Every number comes from [trials.py](trials.py), run for this review, unless another place is named. The review of how a pack is written is beside it, in [r3c-pack](../r3c-pack/README.md).

In one paragraph: **the design holds, and the towns are not towns yet.** The new generator grows villages in which each household chose its place, breaks none of the town rules, says why each house is where it is, and takes a fifth of the time. But the villages are ribbons of houses along the roads. That is what the plan foresaw, for lanes come in phase 4. The price is code: it is already as large as the old generator, with about a third of the old one ported.

## For you to decide

| # | Question | Recommended |
| --- | --- | --- |
| 1 | **Go on to phase 4, change the design, or stop?** | **Go on, without changing the design, but change the order.** Nothing in phase 3 had to be bent out of shape. The kernel grew by a quarter, and holds no word about towns. The one large thing not yet proved is that a town fills in behind its streets. So lanes (4.1) come first and alone, and **I show you the towns before the rest of the phase is begun.** If lanes do not make a town of a ribbon, we know after one task and not after eleven. [More](#why-go-on) |
| 2 | **The new code will be about twice the size of the old. Is that a price you accept?** | **Yes, with a check at the end of phase 4.** It buys clear parts that can be read by themselves, messages, reasons and speed. It costs more to read as a whole. If what the towns need has by then grown to more than twice what it replaced, we stop and simplify before phase 5. [More](#the-code) |

The plan also needs mending: some work has no task, and some tasks are in the wrong order. That is listed [below](#what-must-change-in-the-plan-before-phase-4). It needs no decision of yours unless you see something you want otherwise.

### Why go on

**For it:**

- Four contracts were agreed at R3.a and R3.b, and tasks 3.6 to 3.11 kept to them. One was mended in one place.
- An author who had seen none of the code wrote the first real culture, and it passed at once.
- A reader can ask any house why it stands there, and gets the true sum.
- `tests/rules.py` finds nothing in the three towns, over 750 years.
- There is a first sign that lanes will do it. In task 3.7 a town without lanes left 60 of 300 households without a home; four lanes drawn by hand gave all of them one (the handover of 3.7).

**Against it, honestly:**

- A village of strips along a road is the easiest case. Lanes, compounds and walls take ground from others, and that has only been tried on toys.
- So far one sort of people chooses, from one sort of place. Whether several bodies with several wants stay in balance is not known.
- It is a rewrite, and those grow. The size of the code says the same.

**Changing the design now** would need a fault to point at, and I found none that lies in the design. **Stopping** would save the old generator from nothing: its faults in `docs/how-it-works.md`, section 13, are still there.

## Three villages

The same seeds, on the same land. The roads and names differ, for chances are drawn another way. The new villages grow more slowly, so each is beside the old one in the year when it had as many homes.

![New and old villages, drawn alike](villages.png)

*Drawn alike by `look`. Red-brown: houses. Red dot: the middle of the town. Dark blue, only in the old ones: crafts.*

| | | Homes | Year | Half live within | Nine in ten within | Street for each home |
| --- | --- | --- | --- | --- | --- | --- |
| Seed 1 | new | 48 | 1150 | 121 m | 215 m | 8.9 m |
| | old | 50 | 1125 | 157 m | 219 m | 13.0 m |
| | new | 175 | 1300 | **310 m** | 463 m | 7.6 m |
| | old | 177 | 1265 | **168 m** | 315 m | 9.6 m |
| Seed 2 | new | 46 | 1150 | 112 m | 205 m | 7.2 m |
| | old | 47 | 1110 | 102 m | 321 m | 14.6 m |
| | new | 165 | 1300 | **298 m** | 438 m | 8.1 m |
| | old | 173 | 1215 | **180 m** | 372 m | 13.3 m |
| Seed 3 | new | 26 | 1150 | 63 m | 103 m | 12.3 m |
| | old | 26 | 1055 | 82 m | 213 m | 29.2 m |
| | new | 89 | 1300 | 140 m | 227 m | 9.8 m |
| | old | 89 | 1150 | 179 m | 291 m | 13.3 m |

*The street for each home counts only streets on which somebody lives.*

**As hamlets they are alike,** and the new ones are tidier: some fifty houses on both sides of the road from the ford. Plots are the same size (some 310 to 370 m2). Houses keep off the wet meadow, and the middle lies near the crossing.

**From about 150 homes they part.** The old town has a hall, a church and a market, and lanes behind the main street; in seed 2 it has a wall. The new one has more of the same street. Its houses stand shoulder to shoulder, so the next comer goes to the end of the row. In seed 1 the village is one ribbon of some 700 m, with a second across the river.

![The same in today's viewer](viewer.png)

*In today's viewer, which reads the new files as they are. The last pair is seed 1 in 1750: 343 homes in one line, against 492 in a town.*

### What is odd, and what mends it

| What | Mended by |
| --- | --- |
| Ribbons of up to 700 m, with no lanes and no depth | 4.1, lanes |
| No middle to see: no market, church or hall | 4.3 compounds, 5.1 |
| Only timber, for 750 years | 4.4 materials |
| No tanner, dyer or smith | 4.2 crafts. `--as tanner` shows where one would live |
| Nobody ever goes without a home, and nobody leaves | 5.5 plague, 7.3 livings. Room runs out only near 750 homes on this land |
| After 1600 nothing happens but houses built again on their plots | 4.5, 4.6, and phase 5 |
| New towns end smaller: 343, 323 and 172 homes, against 492, 580 and 373 | 5.1. In the old one a market, a bridge and a hall bring more people; the number at the start is the same |
| All streets are as narrow as on the first day. In the old towns busy ways are widened and paved | **No task.** See the plan, below |
| Houses run up to the edge of the map, as in seed 1 in 1750 | **No task.** Lanes will take most of it. Look again after 4.1 |

## Five houses

`python -m townkit explain rivertown --seed 1 --id 64` and the like. They were picked so that each sentence is seen once. The last column is my judgement.

| House | Its sentence | What the sum says | Does it make sense to a reader? |
| --- | --- | --- | --- |
| Seed 1, 64, in 1000 | "Close to where travellers stop" | Nearness led with 1.80, the walk had 1.74. Best of 693 places | **Yes.** One of the first dozen, beside the ford |
| Seed 1, 170, in 1120 | "A short walk from where travellers stop" | The walk led with 1.43: three minutes, against eleven from the average place | **Yes** |
| Seed 2, 876, in 1345 | "A spot that stays dry" | Dry ground led with 0.84, the walk had 0.71 | **Yes, but it is dull.** 230 homes in this town say the same. The meadows there are wide |
| Seed 1, 1661, in 1505 | "Next to other houses" | Neighbours led with 0.43; the walk and dry ground had 0.36 each | **Half.** It is true, but the place was the best of a poor lot, and nothing says so |
| Seed 1, 940, in 1350 | "Room for one more house along the street" | The walk led with 0.59, but takes ten minutes, so it was not said | **It says little.** It has neighbours too, at 0.43. This is question 1 of [R3.c](../r3c-pack/README.md) |

So the sums make sense in all five, and the sentence in three or four. Who the household was, and what came after, can be read as well: house 64 was built again seven times on its plot, last in 1705.

## The code

**One project beside the methods it came from.** How a household takes a plot:

| | Old: 9 methods of `Town` | New: `take_plot.py`, `plot_form.py`, `strips.py` |
| --- | --- | --- |
| Lines | 95, some of 250 signs | 379, of which 236 are code |
| Signs | 7,400 | 17,000 |
| Names, numbers, texts, calls and sums | 1,119 | 1,092 |
| Knows | 35 names of `self`, which has 148 | What it is handed: a case, a choice, an act |

They do the same amount of work. The new code spreads it over more lines and says what it does.

**What each knows.** The old `claim` is 14 lines. It cuts the plot, picks the reason by a chain of `if`, asks whether there is a wall, looks for Roman remains, and mends a list of centres. Its reason is a guess at what the score had seen. The new project lists the options, says how long it takes, and takes the plot. It does not know what a wall is. The reason comes from the scores.

**What one must read to change it.** Old: `claim`, `settle`, `free` and whatever else touches the ten things of `self` that it uses, which are set all over a file of 914 lines. New: the project (95 lines) and its contract (`townkit/model/projects.py`). But whoever wants to know why a household acts at all must also read wants, actors and the turn. For one change the new way is clearer. For a first look at the whole it is more to read.

**The total,** tests apart:

| | Lines | Of them code | Names, numbers, texts, calls and sums |
| --- | --- | --- | --- |
| `townkit/kernel` | 2,354 | 1,468 | 5,333 |
| `townkit/ground` | 1,660 | 929 | 3,988 |
| `townkit/model` | 2,333 | 1,327 | 4,897 |
| `townkit/common` | 3,105 | 1,934 | 8,191 |
| `townkit/author` | 2,642 | 1,895 | 7,758 |
| **`townkit/` together** | **12,103** | **7,557** | **30,174** |
| `packs/` | 686 | 516 | 1,719 |
| **`rivertown/` together** | **3,769** | **2,759** | **31,713** |
| Of it, what is ported so far | | | **about 10,300** |

Lines cannot be compared, for the old code has several statements to a line. The last column can. Tests of the new generator are another 11,933 lines.

**Is it a worry? Yes, a real one, but not yet an alarm.** What did the work of 10,300 now takes 32,000, three times as much. About 13,000 of that are the kernel and the tools for authors. They grow little from here, and the old generator has no like of most of them. The rest is 18,800, or 1.8 times what it replaced. If the other two thirds are ported at that rate, the whole ends near 70,000, over twice the old. **This is a projection from a third of the work, and may be off by a lot.** The later parts can lean on what is there, which speaks for less. They also have more special cases, which speaks for more.

## Speed

| | Seed 1 | Seed 2 | Seed 3 |
| --- | --- | --- | --- |
| New, 1000 to 1750 | 6.8 s, 343 homes | 6.7 s, 323 homes | 5.5 s, 172 homes |
| Old, 1000 to 1750 | 27.6 s, 492 homes | 34.6 s, 580 homes | 26.3 s, 373 homes |

One town at a time. The old towns are larger and have far more in them, so this is not a race that was won.

A larger new town, of seed 2: 304 homes in 6.7 s, 603 in 9.7 s. With 1,002 households only 752 found a place, and that took 11.5 s. So time grows more slowly than the town. The dearest single thing is listing and weighing places, a quarter of the time.

**What the rest may add.** The budget is 60 s. Suppose all that is still to come costs as much as a whole old town does today, 35 s. Then a town takes some 45 s, and is within it. The risks are lanes, where each trial cuts streets and makes the walk to be measured anew, and several centres, each with a walk of its own (4.3).

## What did not fit, and what was bent

| What | What was done | Where it stands |
| --- | --- | --- |
| Roads and a middle must be there before the first house, but all who act in a turn see the town as it was when the turn began | They are set up openly before the first turn (`run.before_the_town`) | Fine. It is said plainly, and is true: the roads were there first |
| Several travellers may want a way at once, but one actor wanted one thing at a time | A lack can say how many `times` it is felt | Fine |
| A plot and its house are two things, and one decision | One act makes both | Fine, and in line with R1.b |
| `explain` needs the scores, and the file has none | It grows the town again and looks on | Fine while a town takes seconds |
| Newcomers come by a curve, not for a reason | Kept on purpose, in one place, in the context | Goes in phase 7 |
| A list of wishes cannot say "only where" | A number was raised until it worked | Question 2 of R3.c |
| `try` cannot ask the rules, for they are in the tests and read a saved file | Left out | Needs a task, below |

**Added to the kernel, and not foreseen by the design.** It had 1,901 lines after phase 1, 1,987 after phase 2, and has 2,354 now.

| What | Task | Why |
| --- | --- | --- |
| Maps that are worked out once in a turn | 3.2 | Walking is dear. You agreed to it beforehand (rows 376 and 377) |
| The conditions of the times are kept with the world, and a thing can be replaced by another in its place | 3.5 | No question could see that they had changed |
| A question may depend on all conditions at once | 3.6 | Travellers read whichever their routes name |
| Chances that begin anew for each thing | 3.7 | One more lane must not move every other plot |
| A refusal knows its line, and a check can gather all of them | 3.9 | So that an author hears of all mistakes at once |

None of them knows of a town. Tasks 3.1, 3.3, 3.4, 3.8, 3.10 and 3.11 did not open the kernel. This review did not either.

## What must change in the plan before phase 4

None of this is in the plan yet. It waits for your word on question 1.

**Order and size:**

- **4.1, lanes, first and alone,** then a look at the towns with you. The plan has 4.1 to 4.7 side by side.
- **4.6 needs 4.1,** for it deals with lanes that nobody built on. **4.4 needs 4.1** for its rooms over lanes. The table says that both need only phase 3.
- **4.3 is too large.** It holds compounds, walks to every kind of centre, and another look at who chooses ground first (rows 382 and 383). Split it: centres and walks, then compounds.
- **4.8 needs a module that no table names:** what a pack may import to write a project of its own (`townkit.author.making`, in `docs/redesign/7-authoring-format.md`). It should stand in the row.

**A new small task 4.0, tools,** for the "done when" of phase 4 leans on them, and nobody has them:

- `tools/grow.py` learns to grow new towns, so that `report.py` can lay batches beside the old ones.
- A few small new towns are saved under `tests/`, as the measure of what a change did. The plan wanted them from phase 3 on.
- `try` asks the rules.

**Notes from finished tasks that have no owner.** I read the handovers of phases 1 to 3 against the tables. These are in no task:

| What | Proposed owner |
| --- | --- |
| Busy streets are widened and paved. Old towns do it by traffic; records have a place for it, and nothing sets it | 4.1 |
| "Only where", if you agree to it | 4.2 |
| The colours of a map by land value and the like, in the saved file (old row 99) | 4.5 |
| Roads that nobody uses any more | 4.6 |
| The name of the town | 4.9 |
| Trade that swells the traffic on the roads. `trade` is written down, and no route reads it | 4.9 |
| A pack that sets the numbers of a field, such as how far nearness reaches | 4.9, if a culture needs it |
| Travellers who have a way and do not take a new bridge. The note names 4.10, which is about something else | 5.1 |
| Labels on the time line that give way to others, and which pack an event is from | 5.3 |
| Fire that stops at a town wall (R3.b) | 5.4 |
| Households in the saved file (row 375) | 7.8 |
| A list of all guesses (`describe --guesses`) | 4.0, or drop it |
| Faults of the old river land that were kept to be equal to it, such as banks up to 4 m off | 9.3 |
| Houses at the edge of the map | Look again after 4.1 |

**What must change in the design itself:** little. The sketches in `docs/redesign/` that were wrong were mended along the way. Two things are to be written there once decided: the wording of reasons and "only where", both from R3.c.

## Risks for phase 4

| Risk | What would show it early |
| --- | --- |
| Lanes are cut, and the town still does not fill in, for the next house weighs the walk and finds the ribbon as good | The pictures after 4.1, and how far half of the homes live from the middle |
| Two bodies cut lanes against each other, or none cuts any: the first real test of urgencies on one scale | How often each want was met, in `try` |
| Taking ground from others: buying out, splitting, joining. Shapes that are cut again and again lose slivers | `tests/rules.py` on batches, from 4.1 on |
| The Maghreb does not fit without opening `common/` | 4.8. It is the proof of the first aim, and comes late in the phase. A small trial of its plot form could come sooner |
| Tasks side by side touch the same files (`take_plot`, `common/kinds.py`, the vocabulary) | Do them in turn, or two at a time |
| The code grows faster than the towns | The count above, taken again at the end of the phase |

## To run it again

```
python planning/reviews/r3d-trial/trials.py towns        # first: it grows what the others read
python planning/reviews/r3d-trial/trials.py villages
python planning/reviews/r3d-trial/trials.py explain
python planning/reviews/r3d-trial/trials.py code
python planning/reviews/r3d-trial/trials.py speed
NODE_PATH=$(npm root -g) node planning/reviews/r3d-trial/viewer.cjs
```
