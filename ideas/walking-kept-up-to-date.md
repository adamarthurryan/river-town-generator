# Walking distance, kept up to date in place of worked out anew

Dec 28, 2026. An idea of the user's: could a tree make the cost of walking cheap to update? It can. This is for task 3.2 of `planning/redesign-plan.md`. Nothing is built.

## The idea

When walking distances are worked out from the market, each cell gets its distance and the neighbour it was reached from. Those links form a tree, with the market at its root. The tree says which cells a change can touch:

- **Going gets dearer in some cells** (a plot is fenced, a street is lost). Only what hangs below those cells in the tree can change. Forget those distances, and fill them in again from the cells round about.
- **Going gets cheaper** (a street is made). Start from those cells, and go on only as long as a distance gets shorter.

The answer is exact. This is known as a dynamic shortest path (Ramalingam and Reps, 1996; D* Lite in robotics is a relative). The names are from memory and were not looked up.

## Measured

The old generator, river town of seed 3, at its end: 220 by 300 cells, 373 plots, 90 streets. Some 40 plots and 39 streets were taken away and put back, one at a time. The update is plain Python, with no compiled code.

| Change | Cells whose distance changes, median (most) | Update in ms, median (mean, most) | All anew |
| --- | --- | --- | --- |
| A plot is taken | 0.06% (0.4%) | 0.4 (0.5, 2) | 28 |
| A street is made | 4% (34%) | 8 (18, 96) | 28 |
| A street is lost | 4% (34%) | 21 (45, 231) | 28 |

Every updated map was equal to the one worked out anew, to within a millionth of a millionth.

So it is very good for plots: 2,847 claims would cost some 1.5 seconds a town, and not 80 to 100. For streets it gains little, and for a large one it loses. The best is both: update for a small change, and work all out anew when many cells changed.

## What it costs

- Some 50 lines of code that must be right. A test can hold it to the plain way on random changes.
- The kernel's views are worked out whole. One that is updated must be handed its last answer and what changed since, and must be put back if an act gives up. The changed cells are few, so keeping their old values is enough.

## When

Row 376 of `DECISIONS.md` stands: walking does not depend on plots, and is worked out once in a turn. Build that first in 3.2, and measure. Take this up if the towns show that walking must follow plots or streets within a turn, or if walking still costs too much time.

It does not by itself keep households from crowding into one good spot in a turn. That comes from what a household knows of its neighbours. Counting those near a place is cheap already (`ask.near`, some 0.1 ms), so that overlay can be asked anew for each household.
