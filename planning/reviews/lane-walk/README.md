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

## Third trial: a lane judged by its plots

The user asked for two things together, and nothing else: judge a lane by the plots along it, and measure the margin again. No cut-off, no change of weights or patience, no lanes laid ahead of need.

### What was changed

- **The lots of the planned lane.** `CutLane.goes_to` now gives the place and the laid-out line. `CutLane.lots_on` lays the plot form's `lots_along` on that line, keeps those that what stands now leaves free (plots, kept works, streets, water, yards), and reads them as the fields will once the lane stands: each faces a street not there yet (`NEW_STREET`), its front where the lane joins a street (the nearer end, if the lane goes through), and the walk from its middle to there is counted, in a straight line. Nobody passes. Neighbours are the homes that stand now; nobody lives on the lane yet.
- **What the lane offers** (`CutLane.offers`): the average score of its best lots, as many as seek a home (all its lots if they are fewer; one at least). Why this and not the best lot alone: each who seeks takes one lot, so this is what the lane gives *them*. The best lot alone is often a corner by the mouth, and would promise one good place to ten households. The far end alone, as before, is the lane's worst lot. `few_free_places` passes the number who seek a home; `better_behind` the number of the craft who seek.
- The lots are drawn from a generator seeded by where the lane begins. They are a measure and no thing; the lane's own lots are drawn from its pieces once it stands. No new number was needed.
- Tests: `test_a_lane_is_measured_by_the_best_of_its_lots_as_many_as_seek`, `test_lots_that_stand_on_plots_are_not_offered`; two tests follow the new `goes_to`.

### The numbers

Seeds 1 to 8, to 1750. Mean, and the range over the towns. "At ~175 homes" is over the six towns that reach 175 (seeds 3 and 7 do not). Seconds: the margin runs were grown four at a time, so they are only rough. The pack keeps 0.8; the other margins were a scratch change (`measure.py grow ... --margin`).

| Towns | Pieces of lane (by seed) | Empty at the end | Half within, at ~175 homes | Nine in ten within, at ~175 | Half within, at the end | Nine in ten, at the end | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Before the trials (9cfedc6) | 105 (22, 19, 7, 17, 13, 8, 9, 10) | 27 | 169 m (152 to 187) | 337 m (290 to 390) | 189 m (160 to 254) | 353 m (286 to 452) | 13.9 |
| Second trial (1b6a473), 0.8 | 17 (6, 4, 0, 1, 2, 3, 0, 1) | 2 | 256 m (208 to 303) | 408 m (325 to 461) | 261 m (211 to 346) | 419 m (313 to 542) | 12.5 |
| **Judged by its plots, 0** | 58 (13, 8, 2, 11, 4, 6, 3, 11) | 2 | **184 m (148 to 221)** | 349 m (290 to 412) | 200 m (163 to 261) | 367 m (288 to 465) | 14.1 |
| **Judged by its plots, 0.4** | 37 (8, 10, 2, 1, 1, 6, 2, 7) | 1 | 240 m (183 to 289) | 390 m (325 to 453) | 228 m (170 to 312) | 392 m (306 to 513) | 14.3 |
| **Judged by its plots, 0.8** | 17 (8, 2, 0, 1, 1, 0, 3, 2) | 2 | 256 m (219 to 303) | 414 m (344 to 461) | 259 m (184 to 330) | 415 m (306 to 516) | 13.8 |
| Old generator, seeds 1 to 3 | | | 168 to 189 m | | | | |

Half within at ~175 homes, seed by seed: at 0, 221, 208, (192), 176, 193, 155, (188), 148 m; at 0.8, 303, 259, (217), 250, 219, 252, (184), 256 m.

**At 0.8 the change does almost nothing**: the same 17 pieces and 256 m. **At 0 it does much**: 58 pieces, 2 empty, half the homes within 184 m at 175 homes, near the towns before the trials and the old generator. Nearly every lane is still lived on (seed 2 at 0.8: one lane in 1210, promised 1.64, its best lot gave 2.77 the next turn, 22 homes ever). The kept small towns (to 1200) are unchanged.

### Pictures

![Seeds 1 and 2 in 1750](judged.png)

*Seeds 1 (top) and 2 in 1750. Left to right: before the trials, the second trial, and judged by its plots at margins 0, 0.4 and 0.8. 1000 m round the heart.*

- **Margin 0.** Seed 1: a knot of lanes east and north-east of the heart, behind Trinity Church, all lived on. Seed 2: lanes fill in north of the heart, round St Mary's. But the long arms stay: in seed 1 the street east to St Mary's and the arm north-east; in seed 2 the arms south along the river and south-east to Grayholt. The middle is filled, the ribbons are not shorter.
- **Margin 0.4.** Seed 1: a ring of lanes south-east of the heart. Seed 2: lanes north of the heart, as at 0. Fewer elsewhere.
- **Margin 0.8.** Like the second trial: seed 2 has 2 pieces, and both towns are their main roads.

![Seed 1 in 1300](judged-1300.png)

*Seed 1 in 1300, at 175 homes, in the same order.* Before the trials: 9 pieces round the heart. Second trial and 0.8: no lane, all homes on the road east. At 0: 5 pieces, a crescent of lanes beside the heart, as early as before. At 0.4: one.

### Seed 2, 1290: what a lane would offer against the ribbon

The town differs from the second trial by 1290, so plot 626 is not there. Like it: households 618 to 622 took places 425 to 448 m out at the east end. At the start of the turn 5 seek a home.

| | near.heart | walk.heart | traffic | neighbours | steepness | Score, fields only |
| --- | --- | --- | --- | --- | --- | --- |
| Ribbon, household 620, 448 m out | +0.10 | −1.10 | +0.81 | +0.44 | 0 | 0.24 (0.41 with its taste) |
| The lane it would cut, best lot, 117 m out | +1.07 | −0.35 | 0 | 0 | −0.46 | 0.25 |
| The same lane, best 5 lots, average | +0.93 | −0.40 | 0 | 0 | −0.44 | **0.09** (the offer) |
| Another option of the lane (the 6th), best lot, 138 m out | +1.17 | −0.32 | 0 | +0.44 | −0.29 | 0.99 (best 5: 0.49) |

- The lane lots near the heart lead by about 1.7 on nearness and the walk. The ribbon leads by 1.25 on traffic and neighbours. The lane chosen also lies on steep ground (−0.44), so its lots are no better than the far end of the ribbon.
- So 107 of 626 free places "will do" at 0.8 (they need only score −0.71). Even at margin 0, 4 places score 0.09 or more, against 3.8 wanted: no lane.
- **The lane chooses its place by its own weights** (`near.heart` 3, and depth), and not by steepness. It picks steep ground behind the heart that homes do not want, with 6 lots, while another place it could reach would give 0.49 over five lots. The cause now measures honestly what the lane would give; the lane is not cut where it would give most. Its weights are pack data, so they were not changed.

### What it does to the towns

- Judging a lane by its lots is more honest than its far end, and it is what the cause means. With the margin at 0.8 it changes nothing that shows.
- The margin now decides. With the walk, the lack of passers and the lots all counted, the margin no longer has to make up for anything the offer leaves out. What is left of its meaning is "what it is worth not to have to cut a lane". 0.8 points is about as much as the whole lead of the walk and nearness at 450 m.
- Even at 0 the towns keep their long arms. The middle fills in behind the streets; the ends of the roads still grow, for there a lot has passers and neighbours, and its loss on the walk is about made up by them.

### Recommendation

- **Keep the plots-judged lane** (this commit). It is the right measure. It costs about a second a town, roughly measured.
- **The margin is for the user.** My advice: 0, or near it. With an honest offer, a margin on top of it counts what the lane costs a second time. At 0 the towns come back to 184 m at 175 homes, near 168 to 189 m of the old generator, and almost every lane is lived on. It is not tuning toward a picture so much as removing a number whose reason went away; but it is a judgement, and the pack keeps 0.8 until the user decides.
- **A finding about the design.** Neither nearness nor the walk holds a town together by itself. The ends of the main roads stay as good as the best lot of a new lane, for traffic and neighbours weigh about as much as the walk saves. The old generator's towns were held by its market and by lanes that came early. Here, at any margin, the arms grow. What would hold them is not in this trial: a market (task 4.7), lanes the lane itself places where homes want them (its weights, which are culture data and need research), or lanes laid ahead of need (ruled out for now).

```
python planning/reviews/lane-walk/measure.py grow . j0.8 SEED --margin 0.8 [--story]   # one town of this trial
python planning/reviews/lane-walk/measure.py look3                                     # the table and the sheets
```
