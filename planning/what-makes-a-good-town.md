# What makes a town good, and how to tell

Dec 27, 2026. A working note. The measures in it were tried once with throwaway scripts; nothing is built.

## The goal

The generator and its data model are young, and towns should keep changing and gaining features. So the aim of testing is not to keep today's towns. It is to notice when towns become less interesting or less varied.

Two qualities matter most:

- **The plan makes sense.** Things stand where they do for a reason a person could work out.
- **The town tells a story, or several.** One thing happens because of another, and different parts of town have different histories.

A third follows if those two hold: **two seeds of one scenario are different places.**

That the history can be *read* in the plan is welcome, but it should emerge. We may notice it in a report. We do not tune towards it.

Neither quality is steered for. Things happen for their own reasons, and a town may fail (`cause-and-effect.md`). If towns turn out dull, look for a missing cause.

## How it was tried

The 17 viewer towns, 10 new river towns and 10 new medinas (seeds 101 to 110) were measured. So were 10 **dull** river towns on the same seeds: no events, and trades that do not care where they are. A measure that cannot tell the dull towns from the real ones says nothing about interest.

| Measure | Real towns | Dull towns | Worth keeping? |
| --- | --- | --- | --- |
| Tanners stand nearer the water than the same number of random plots would | True in all 20 new towns, beyond almost every random draw | No pattern in 7 or 8 of 10 | **Yes.** It shows a reason at work |
| Different reasons given in the town's records | River 40 to 55, medina 45 to 62 | 23 to 28 | Yes, as a rough count |
| Order of events differs between seeds | 20 different histories in 20 | 1 to 3 events each | Yes |
| Old ground lies near the heart | Yes, in all | Yes, in all | No. Any growing town does this |
| Neighbouring plots are of like age; plot sizes vary; joined plots are twice as wide | Yes | The same | No |
| How many things happened to one plot | Typically 3 to 5 | The same, 3 to 4 | No. It counts ordinary rebuilding, not story |

The last row is the useful warning: a number can sound like "story" and only measure churn.

## What it showed about the towns

- **Stories stop early.** In 11 of the 17 viewer towns, 3 of the 10 new river towns and 8 of the 10 new medinas, the last logged event is 240 years or more before the end. Five of those medinas have nothing after about 1370. Houses are still rebuilt, but nothing happens to the town. This counts events only. **With new eras counted too** (brick, cannon, taller houses), 4 of the 17 viewer towns and none of the new river towns are that quiet, but still 8 of the 10 new medinas. So it is mainly a medina problem.
- **Few events follow from others.** In the river town, one of seven events depends on something earlier (the wall comes down once there are cannon). In the medina it is two of eight, one chain: wall, conquest, new wall. The harbours do best, with silting that leads to a new landing or to decline. Most events are separate episodes with their own dates.
- **Some traces are laid on purpose.** Where a river town's wall came down, a street always runs on its line, because an event puts it there. Where a medina's wall was torn down, its line is no more visible than any line beside it. Neither is wrong, but the first is not emergence.

This gives sprints 1b and 1c something to aim at. Contexts should carry events into the quiet centuries, and events should more often be answers to earlier ones: a route closes, so inns empty, so a quarter is given up.

## How to check it

**Sense: compare with chance.** For each agent with a strong need, compare where it stands with the same number of random plots in the same town. This needs no target number, only "clearly better than chance", over a batch of seeds and not in every town. The needs are already in the data, so a new agent is covered without writing a test. If an agent does no better than chance, either its need does nothing or something overrides it, and both are worth knowing. This can be a test.

**Story and variety: a report, then a look.** For a batch of seeds of one scenario, put on one page: the small maps side by side, each town's events on a timeline, which events followed from others, the longest quiet stretch, and how often each event happens at all. A person looks at it after a change and says whether towns got better or worse. No thresholds, because a threshold would become the goal.

**Keep a dull control.** Any new measure is tried on dull towns first. If they score as well, it is dropped.

## The trial's measures

The scripts were not kept. For whoever builds this (sprint 1a, tasks 2 and 10):

- **Against chance:** the median distance from tanners' plots to the water, against 500 draws of the same number of random plots in the same town.
- **Age of a plot:** trace back through `replaces` to the first plot. The plot's own start date resets when plots join or split.
- **Causes:** the number of different `cause` and `why` texts in the records.
- **Old wall line:** the share of the line within 7 m of a street, against the same line moved 30 and 45 m in and out.
- **Dull control:** the river town with no events, and every trade's needs set to `taste` alone.
- Thirty towns took just under five minutes on four processors.

## Not settled

How to tell whether an event *visibly* changed the town. A first try, counting records begun and ended around its date, was too crude to trust.
