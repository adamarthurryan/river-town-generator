# R4.a: lanes

**Held Dec 29, 2026.** Go on with phase 4, as recommended in all three questions (row 392).

For the stop after task 4.1 of `planning/redesign-plan.md`. Every number comes from [lanes.py](lanes.py). "Ribbon" is the new generator as it was before lanes (task 4.0), "old" is `rivertown/`.

In one sentence: **the ribbon becomes a town.** Lanes run back from the main street near the heart and fill with houses, and at 175 homes half the homes live as close to the middle as in the old town.

## For you to decide

| # | Question | Recommended |
| --- | --- | --- |
| 1 | **Go on with the rest of phase 4?** | **Yes.** The one large thing that phase 3 left unproven is shown in three towns. Nothing in the design had to change, and the kernel was not opened. |
| 2 | **The margin that decides when a lane is wanted.** A lane is wanted when too few free places suit newcomers nearly as well as ground behind the streets would. "Nearly" is 0.8 points, the old generator's worth of not having to cut a lane. It is the one guess that sets how many lanes there are: at 0, seed 2 had 95 lanes and tried one every turn; at 0.8 it has 27 pieces. | **Keep 0.8 for now**, and look again in 4.2, when crafts and their own lanes come in. It is the old number, and the towns look right with it. |
| 3 | **Lanes that nobody lives on.** 6 of 24 pieces of lane in seed 1, 9 of 27 in seed 2 and 2 of 8 in seed 3 have no house at the end. Most were cut after 1400, when few people still come. | **Leave it to 4.6**, which gives up lanes that nobody built on, as the old town did after 55 years. My guess, not yet checked: late in a town, a handful of newcomers against a handful of good places is already a lack, and they then settle elsewhere. If you would rather it were understood now, I will look before 4.2. |

## The towns

![Seed 1](towns-1.png)

*Seed 1 at some 50 and 175 homes and at the end. Left: with lanes. Middle: the ribbon. Right: the old town in the year it had as many homes. At the end the old town is larger: it has a market, a bridge and a hall, which bring people (phase 5).*

![Seed 2](towns-2.png)

[Seed 3](towns-3.png) is a smaller town, and alike.

**How far the homes live from the heart**, in a straight line from each plot:

| | Homes | With lanes: half within | Ribbon | Old | With lanes: nine in ten within | Ribbon | Old |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Seed 1 | 175 | **151 m** | 310 m | 168 m | 348 m | 463 m | 315 m |
| | end | 242 m | 391 m | 257 m | 442 m | 568 m | 466 m |
| Seed 2 | 175 | **166 m** | 317 m | 189 m | 379 m | 453 m | 385 m |
| | end | 211 m | 343 m | 295 m | 429 m | 487 m | 572 m |
| Seed 3 | 172 | 157 m | 224 m | 206 m | 268 m | 355 m | 371 m |

*At the end the new towns have 343, 323 and 172 homes, the old ones 492, 580 and 373.*

**What one sees:**

- From about 100 homes, lanes go back from the main street on both sides, and plots line them. The town has depth and a middle you can see.
- Lanes keep off steep and wet ground, as in the old town. In seed 1 the houses at the edge of the map in R3.d (the far end of a 700 m ribbon) are gone.
- Some lanes run out into the country with nobody on them (question 3), such as two to the east of seed 1 in 1300.
- Busy streets are now widened and paved by the commune: 46, 45 and 23 times. The pictures draw them wider.
- The town still has no bridge, market, church or hall, and only timber. Those come later in phase 4 and in phase 5.

## Who cut the lanes, and why

The commune ("households together", who would wait some 3 years) and the ruler (some 9) both hold the aim `frontage`. Which acts first follows from the draws of urgency. The commune cut 12, 17 and 5 lanes in seeds 1 to 3, and the ruler 8, 6 and 1 (by the count of task 4.1; a lane may be laid as several pieces of road). Nobody cut a lane against another. But nothing stops both from answering the same lack in one turn; it has not been seen to matter.

Five lanes of seed 1:

| Lane | Year | By | What decided where |
| --- | --- | --- | --- |
| 213 | 1145 | households together | Nearness on foot to the middle of the town: 67 of 100, average 3.5 |
| 336 | 1200 | ruler | Nearness on foot to the middle: 52 of 100, average 3.1 |
| 551 | 1260 | ruler | Nearness on foot to the middle: 27 of 100, average 2.6 |
| 595 | 1270 | households together | Nearness on foot to the middle: 22 of 100, average 2.4 |
| 1233 | 1405 | households together | Nearness on foot to the middle: 28 of 100, average 3.2 |

So a lane is cut where it is close to the middle, compared with other deep ground. Why one was wanted at all is the want: free places that would do had run short. `python -m townkit explain rivertown --seed 1 --id 213` tells both.

## What it cost

- **Speed:** a town of seed 2 now grows in 14 s, against 7 s before; the budget is 60 s.
- **Code:** `cut_lane.py` (484 lines) and `widen_street.py` (132). Counted again at the end of the phase (row 388).

## To run it again

```
python planning/reviews/r4a-lanes/lanes.py towns                 # new and old towns, to looks/r4a/
python planning/reviews/r4a-lanes/lanes.py towns --ribbon DIR    # the ribbons, from a checkout of commit 668bdc8 in DIR
python planning/reviews/r4a-lanes/lanes.py look
```
