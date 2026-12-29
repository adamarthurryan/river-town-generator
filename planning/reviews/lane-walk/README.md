# Trial: lanes go where they were wanted, and the walk down them counts

A trial on the branch `claude/lane-walk-trial`. Every number comes from [measure.py](measure.py). "Before" is commit 9cfedc6. "After" is this branch.

## The issue

The commune or the ruler cuts a lane when too few free places suit those who seek a home nearly as well as the best ground behind the streets would (by less than the margin, 0.8 points). Two things were wrong with that comparison.

1. Ground behind was scored as if its lot stood at the front of the nearest street. The walk down the new lane was not counted, nor that nobody passes on a lane yet.
2. The cause measured the best place behind *as a home scores it*. The lane then chose its own place, by its own weights (nearness 3, and depth). It went elsewhere, or could not be cut at all.

**Seed 7, before, the lane of 1300 (by the ruler):** best free place 1.12; best ground behind 1.86, at (338, 398). So a lane was cut, but to (318, 318), where the lane's weights pointed. Its best lot scored 0.31 in the next turn. Nobody ever lived on it. The lanes of 1315, 1320, 1345 and 1355 were cut against the same place, still promised at 1.9. None got a home. With the lane weighing as a home does, the best place was behind the churchyard, every lane to it was given up, and the cause went on promising it each turn.

## What was changed

- **The walk** (agreed before): a place behind faces a street not there yet (`NEW_STREET`). Its walk starts at its middle and goes down that street to the front (`walking.walk_from`, read by `near.*` and `walk.*`).
- **The place measured is the place the lane goes to.** `CutLane.ranked` lists the places that could be tried, best first, as the lane weighs them (the options use it too). `CutLane.plan` lays out the line of a lane, or says why none can be cut; `carry_out` uses it, and gives up for the same reasons. `CutLane.goes_to(eyes)` takes the first place whose lane can be laid out: the place the lane will be cut to. The cause scores a lot there as the households would (`CutLane.offers`), and compares that with the free places. The margin is untouched.
- **Traffic:** a place facing `NEW_STREET` has no passers (it had 1, worth 0.28 to a home). A real lane gets almost none at its far end.
- **Flood**, found on the way: a lot at the end of a lane has its front at the end, beside its middle. It was read at the mouth, on the street. Where that street floods, every place behind it scored -2 for flood. So `flood` reads the middle twice for such places.

**Why `plan` and not a memory of give-ups.** The lead's thought was that the cause asks the lane for its best option. A cause sees only the ask and the outlook; it cannot try an act. But laying out a line needs only the ask, so the cause can see beforehand which lanes would be given up. That needs no memory between acts and covers every turn, not only the turn after a give-up. It is also what handover 3.4 asks of options: what cannot be done should be found before an act, not by one. Its cost: a few lines laid out each turn (no slower over 8 seeds).

## Before and after, seeds 1 to 8, to 1750

| Seed | Pieces of lane | Empty at the end | Homes | Half, nine in ten within, at ~175 homes | At the end | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 22 → 6 | 6 → 1 | 343 | 187, 378 m → 303, 461 m | 254, 452 m → 346, 542 m | 17.3 → 15.2 |
| 2 | 19 → 4 | 4 → 0 | 323 | 171, 390 m → 278, 435 m | 208, 433 m → 298, 469 m | 16.8 → 15.1 |
| 3 | 7 → 0 | 1 → 0 | 172 (end) | 160, 286 m → 217, 347 m | the same | 11.6 → 10.3 |
| 4 | 17 → 1 | 4 → 0 | 226 | 165, 333 m → 251, 404 m | 168, 355 m → 278, 443 m | 14.6 → 14.5 |
| 5 | 13 → 2 | 3 → 0 | 215 | 183, 306 m → 208, 325 m | 190, 337 m → 230, 372 m | 13.4 → 12.6 |
| 6 | 8 → 3 | 1 → 1 | 209 | 155, 327 m → 239, 408 m | 172, 344 m → 240, 439 m | 10.4 → 11.7 |
| 7 | 9 → 0 | 7 → 0 | 159 (end) | 188, 302 m → 211, 313 m | the same | 13.6 → 9.4 |
| 8 | 10 → 1 | 1 → 0 | 208 | 152, 290 m → 256, 418 m | 174, 317 m → 265, 429 m | 13.3 → 11.0 |

All: 105 pieces, 27 empty → 17 pieces, 2 empty. Homes do not change. Straight line from each plot's middle to the heart. Each town grown alone.

**The promise is now kept.** Lanes cut in seeds 1, 2 and 6: promised 0.67 to 1.50, their best lot in the next turn gave 0.73 to 1.54 (once less: 0.99 promised, 0.79 given). Nearly every lane that is cut is lived on.

**But the towns are ribbons again.** At 175 homes half live within 208 to 303 m (152 to 188 m before; 310 m in the ribbon before 4.1). Seen honestly, a lot at the end of a new lane suits a household less than a free place far along the street. In seed 2 in 1300, the place the lane would go to scores 0.55 for a home; the old promise was 2.0. The compact towns of R4.a came from that promise.

![Seed 1](seed-1.png)
![Seed 2](seed-2.png)
![Seed 4](seed-4.png)
![Seed 7](seed-7.png)

*Before on the left, after on the right, 1750, 1000 m round the heart.* Seeds 1, 2 and 4: the lanes round the heart are gone, and the main streets run out further (seed 1 to the east and north-east, seed 4 up the south-west road and across the river). Seed 7: no lanes; the empty stubs up the slope are gone, and the town is much the same.

## The margin

Seeds 1 to 8, after the mend. Only the margin of `frontage` differs (a scratch change; the pack keeps 0.8). Half within at ~175 homes is the mean of the six towns that reach 175; at the end, of all eight.

| Margin | Pieces of lane | Empty at the end | Half within at ~175 homes | Half within at the end |
| --- | --- | --- | --- | --- |
| 0 | 42 | 2 | 219 m (177 to 257) | 222 m |
| 0.4 | 27 | 3 | 241 m (179 to 289) | 246 m |
| **0.8** | 17 | 2 | 256 m (208 to 303) | 261 m |
| 1.2 | 9 | 0 | 254 m (219 to 303) | 263 m |
| *Before, 0.8* | *105* | *27* | *169 m (152 to 187)* | *189 m* |

![Seeds 1 and 2 at margins 0, 0.4, 0.8 and 1.2](margins.png)

*Seeds 1 (top) and 2 in 1750; margins 0, 0.4, 0.8 ("After") and 1.2, left to right.* A lower margin adds a few lanes round the heart (seed 1: 11 pieces at 0, 4 at 1.2), all lived on. Even at 0 the towns stay long along their roads.

**Recommendation: keep 0.8.** The margin is no longer what decides whether a town is compact. From 1.2 to 0 it moves half the homes by some 35 m, and no value brings back the towns of R4.a. Lowering it to make the pictures more compact would be tuning toward a picture. What decides it now is what a lane is taken to offer and when it is asked, below.

## What is still odd

1. **The end of a lane is its worst lot.** The cause scores the lot at the far end. The lots near its mouth are nearer the heart and have neighbours. A scratch trial scored the best lot along the laid-out line instead: 37 pieces, 3 empty, half within 215 m at 175 homes (148 to 259). Better, not as before. Not kept: it adds a rule of where lots stand to the cause.
2. **Those who seek a home have nearly always settled first.** Homes are wanted with a patience of 0.5 years, the commune's lane with 3. When the commune gets round to it, the newcomers have taken free places, and nobody seeks. In seed 2, by the commune or the ruler, a lane was wanted 84 times and tried 5 times.
3. **Walks once a turn.** Lots on a lane cut this turn read as off the street until the next turn (rows 376 and 377). Those who seek a home this turn settle elsewhere.

**For the user to decide:** keep this mend and look for compactness where it comes from (points 1 and 2, or households that weigh nearness more), or keep only the walk (the first trial: 54 pieces and 13 empty in seeds 1, 2, 4 and 7, as compact as before at the end).

```
python planning/reviews/lane-walk/measure.py grow CODE NAME SEED [--story] [--margin 0.4]   # one town
python planning/reviews/lane-walk/measure.py look                                          # the tables and the sheets
```
