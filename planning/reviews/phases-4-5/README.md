# Phases 4, 5 and 5b: notes and questions for the user

The user asked on Dec 29, 2026 for as much as can be done of phases 4, 5 and 5b without stopping, and to review it all at once at the end. This page gathers, task by task, what the user should look at, what was decided on the way that is theirs to confirm or undo, and the questions that waited.

Decisions taken on the way are marked **taken, to confirm**. Each says what was chosen, why, and what the other way would have been.

## Before 4.5

- **Lanes cut by a craft for itself** keep a margin of 0.8 (`Craft.way_margin`), while lanes for homes have 0 (row 393). The same reasoning may hold for both. To look at with the crafts in 4.9.
- **The weights a lane chooses its place by** (`near.heart` and depth) do not weigh steepness, and were set in 4.1 as guesses. To look at with the research.
- **Missing behaviour, from the research** (the user agreed): plots on the main street split, building in the market place, and a lord or council who lays out a whole street at once. They belong to 4.5, 4.6 and 5.1.

## Task by task

### 4.5 Land value, the lean of rich and poor, a plot changing hands

- Picture: `looks/river-town-1-1500-land_value.png` (in the chat). Land is dearest along the long east street to St Mary's. The heart is middling: tanners stand by the river next to it and give off nuisance, and its ground floods.
- Rich and poor sort by land value about as strongly as in the old towns, or more (means against land value +0.68 to +0.71; without the lean and the bidders, about 0). The richest fifth live a median 113 to 262 m from the heart, the poorer half 245 to 358 m.
- **Taken, to confirm:** `traffic` in land value is 0.2, not the old 0.1. It is set from the research (Gloucester and Hull), and marked a guess with its working in the pack.
- **Proposed, not done:** value falling as a power of distance, measured from a busy point (the market and the crossroads, 5.1), not by nearness on foot to the heart. Plots near the market split along the street (4.6).
- **Odd, not looked into:** lanes cut for homes fell in seed 1 from 11 to 4 with this task (seed 2: 8 to 7, seed 3: 2 to 3).
- Some 625, 623 and 293 plots changed hands over 750 years in seeds 1 to 3. Only a worn house is bid for. Heirs who are outbid leave the town, as in the old code.

### 4.6 Plots split and joined, empty plots, streets and plots that go back to field

- Picture: `looks/split-join-1-1750.png` (in the chat), made by `split_join.py --picture 1 1750` in this folder. Halves of split plots are gold, joined plots blue. Halves lie near the heart, east of the river, and along the long east street. Joined plots are all over, more on the west bank and the arms.
- Ported from the old generator, with its numbers. Over seeds 1 to 8: 25 to 55 plots split, 51 to 102 joined when a house was worn out (old towns: 30 to 56, and 95 to 145). One lane went back to field (seed 6, cut 1175, nobody built on it, gone 1240). Nobody lives on 0 of 41 pieces of lane at the end. The town rules found nothing.
- **Taken, to confirm:** splitting and joining are the heirs' choice in the act in which they build again, not projects of their own. Split comes first, then joining, then the bids of 4.5, as in the old order.
- **Taken, to confirm:** on a split the heirs keep one half and a newcomer takes the other. The old code made two new households. Both halves must be 60 m2 or more, or the plot is not split.
- **Taken, to confirm:** who lived next door sells and leaves the town, as in the old code. Heirs of any means buy, and pay nothing.
- **Taken, to confirm:** a road that travellers wore is given up too, once nobody takes it, nobody walks it and nobody lives on it. The old code kept every such road. None went in seeds 1 to 8.
- **Taken, to confirm:** the chance that a neighbour buys an empty plot (0.012 a year), and the 90 years after which an empty plot goes back to open ground, were the plague's. They are now the culture's and the commune's, whatever emptied the plot. The commune gives ground back to field.
- **Proposed, not done:** split plots near the market as their value rises (5.1), within a generation, not only when the house is worn out. In 1300 only 2 and 8 of some 100 plots near the heart are halves (seeds 1 and 2); at Coventry some 80 of 260 burgages were divided by 1280. Also: only a richer household buys the plot next door, and perhaps not far out.
- **Odd:** no plot stands empty in these towns, so empty plots are never bought or given up. They wait for the plague (phase 5). Wide joined plots far out on the arms.

### 4.7 Small shops, markets, and the trades that bid for them

- Picture: `looks/shops-2-1500.png`, made by `shops.py --picture 2 1500` in this folder. **It is a demonstration, not the river town:** the old north-west European data has no shops, so the Maghreb's suq and its five trades are laid on it, with nearness to the great mosque read as nearness to a church. The street from the crossing past the heart to St Peter's is lined with shops. Booksellers, perfumers and cloth sellers stand by the church, coppersmiths at the far end away from it, shoemakers where the traffic is.
- Ported from the old generator: the market street, booths round a yard, and the letting of each shop to the trade that bids most while it is short of its share. Each trade gets its share exactly (seed 2: 12, 21, 31, 29 and 23 of 116). Shops wear out and are let again. The town rules find nothing.
- The river town itself is unchanged: no shops, the same kept towns.
- **Taken, to confirm:** whoever laid out the shops lets them, as an aim of its own (`letting`), and is the maker of each shop, as in the old file. The row of shops is a project of the body that wants rents; when and why it is laid out is left to 5.1 (the suq is an event).
- **Taken, to confirm:** the north-west European pack gets no shops, for the old data has none. That is a port, not a finding about towns.
- **Proposed, not done:** shops for the north-west European town, from the research: shops in the front rooms on the main street, and rows of shops built into the market place, as at Thame from 1221 (18 shops from 1251) and Ludlow. Gloucester's rentals show that shops as such paid no more than houses: the street paid. This belongs with the market of 5.1, as "building in the market place", which the user agreed is missing.
- **Odd:** shops laid out in a turn are let in the next, for nobody wanted to let them when people looked round. The old let them at once.

### 4.8 Courtyard plots, and dead ends in a pack of their own

- Pictures: `looks/dead-ends-1-1250-close.png` (best) and `looks/dead-ends-1-1250-privacy-close.png`, made by `python -m townkit look tests/packs/dead_end_town.py --seed 1 --close` (and `--field privacy`). **It is a small scenario, not the Maghreb pack**, which comes in 4.9: courtyard houses on the green valley, with the old Maghreb numbers. Dead ends are drawn dark and narrow. They branch off the streets west of the heart, some off another dead end, and most end against a plot that closes them. Each house is built round a court. Privacy is high down the dead ends and nought on the busy street.
- Ported from the old generator: the courtyard plot form (lots wall to wall, a lot that closes a dead end, scraps taken in, split from front to back), the house round a court with its door away from the doors across the way, the dead end (`nook`, `cut(closed=True)`) and the field `privacy`.
- **The first aim holds, with five small hooks.** The dead end is one file in the pack, `packs/cultures/maghreb/dead_ends.py` (about 200 lines), against switches all through the old `town.py`. To let it in, `common/` and `author/` gained: how near plots stand to a road (`Road.setback`, `keep`), frames along any line, two hooks of the lane project (`frames_on`, `may_join`), a door placed by the house form, and fields that a culture brings. The kernel and `model/` were not opened. A culture may not import numpy or shapely, so `townkit.author.making` has a few helpers for maps and shapes in their place.
- Measured, seeds 1 to 3: 83 to 87 % of lanes behind the streets end blind (old share 0.82); 45 to 48 % of homes are on a dead end (old medinas 46 %); 3.7 to 4.2 homes to a dead end (old 4.2). The town rules find nothing; 16 to 28 s a town. Rivertown is unchanged.
- **Taken, to confirm:** the dead end is laid out by the households who will live on it, as an aim of theirs, when free places will not do as well as its lots. The research says they were owned in common by them. The old share of dead ends was a draw; here it comes from the two actors: households who lay out dead ends, and the commune that cuts lanes through.
- **Taken, to confirm:** the courtyard form is in `common/`, as the plan's layout says, for the Roman culture has courtyard houses too. Only the dead end and privacy are in the Maghreb pack.
- **Left out:** the rule that a new door on a dead end needs the consent of all who own it, and that a door may move towards its mouth but not deeper. The research note marks it as having no source (`ideas/research/medina-research.md`).
- **Odd:** most dead ends that are tried give up because they would cut into a plot (49 to 390 a town); the cost goes round lived-on plots but not empty ones, as the old did. On a whole map, seed 2 still grows along its roads, with dead ends in the pockets between; the courtyard houses alone do not make a compact medina. Whether the Maghreb's own numbers for nearness to the heart do (4.9) is to be seen.

### 4.9a North-west Europe in full, trade on the roads, the name of a town

- Pictures: `looks/trade-2-1750-traffic.png` (best), made by `python -m townkit look rivertown --seed 2 --field traffic`. The roads out of town are nearly as busy as the middle, and houses stand along them for a kilometre. And `looks/crafts-1-1500-close.png` (`--seed 1 --year 1500 --close`): tanners, dyers and smiths in blue by the river next to the heart, with their work yards behind.
- Ported from the old data: the dyer and the smith, the work yard each craft builds with its house, the founding told at a ford, the name of a town, and what is grown round it. The context's trade now swells the traffic on the roads, as the old `trade.volume` did. The town rules find nothing; 17 to 26 s a town.
- Numbers are made by `packs_49.py` in this folder (seeds 1 to 8, with and without trade).
- **Taken, to confirm:** the dyer may live only near the water (`only_where`, as the tanner): cloth is rinsed there.
- **Taken, to confirm:** a craft's own lane has a margin of 0, as homes' lanes (row 393). The cause measures the same offer, so a margin counted the walk and the empty street twice. Craft lanes are few either way: 5 pieces in eight towns.
- **Taken, to confirm:** trade multiplies the travellers on every road (to about 3.1 by 1750), and not the walks of households. It wears no new road, as in the old.
- **A finding: trade makes the arms longer.** With it, streets are widened as often as in the old towns (70 to 103 times, old 76 to 96; without it 27 to 50). But the roads out of town get three times the travellers, and homes weigh traffic. Half the homes at 1750 live a median 216 m from the heart with trade, 199 m without. The commune cuts 27 pieces of lane in eight towns with trade, 46 without. It is the old rule and number, so it stays. It belongs with row 393 and the market (5.1).
- **A finding: the rich drift from the heart.** Means against distance from the heart, at 1750: +0.13, -0.16, -0.45 (after 4.5: -0.13, -0.29, -0.48). Without trade, seeds 1 and 2: +0.02, -0.07. Dyers and smiths give off nuisance by the river near the heart, and the rich avoid it; trade makes the arms dear. In seed 1 the rich live further out than the poor (337 m against 180 m). The old towns' floors fall with distance.
- **Proposed, not done:** measure again the weight of traffic in land value (0.2, set in 4.5 from towns without trade). With trade the same working would give less. Best done with the market (5.1) and value from a busy point.
- Left to phase 5: events, walls and what households weigh of them, fire. Left to 5.6: the tradition `waterside`, whose crafts weigh `landing` of the harbour. The dry valley needed nothing more.
- **Odd:** three of eight towns are called Aldhythe. The old lists have twelve first pieces and four last ones at a river.

### 4.11 A way out, the first want that is always there

- Picture: `looks/ways-out-1-1750.png`, made by `ways_out.py rivertown --picture 1 1750 --floods` in this folder. **It is the river town with floods that take pieces of the bank by the ford**, which the old town had not; their numbers are made up, to try the want in a whole town. The river has grown wide by the ford. The three ways out that households laid are red: on the west bank by the ford, and south of it on the east bank.
- Ported from the old generator: after a loss, "households together" laid a street from what was cut off to the rest of the town, and a house with no street within 14 m was given up. Here the want is asked every turn, whatever cut the house off.
- Today's towns lose no way out: the rule `ways_out` found nothing before and nothing after, in seeds 1 to 8 of the river town and of the small town of dead ends. No way was laid, and the towns are the same.
- With the floods, seeds 1 to 8: without the want, 51 houses in four towns had no way out (44 in seed 1). With it, none; eight ways were laid, and two households left where none could be.
- **Taken, to confirm:** the household that is cut off lays the way, not the commune ("households together" in the old). Where no way can be laid (over water, or more than 300 m of level going) it leaves the town, as the old code gave up the house.
- **Taken, to confirm:** every people's households have this want, and no pack can leave it out or change its words. So nothing new is written in a pack.
- **Taken, to confirm:** the commune does not give a street back to field if it is somebody's only way out. Otherwise the house would wait a turn for its way, and the rule counts that. It is also the old fault `abandoned`.
- **Found, not mended:** a flood whose piece meets the water along a line stops the town, in `townkit/ground/ground.py` (`GroundChange._from`). Seeds 2 and 8 with floods did. The script leaves such floods out. It is a one-line mend outside this task.
- Left for 5.8: churches and halls cut off from the streets. Nobody lays a way to them yet, though the rule asks it.

### 4.9b The Maghreb pack, by two authors

- Pictures: `planning/reviews/phases-4-5/maghreb-second-1-1900-close.png` (kept) and `maghreb-first-2-1900-close.png`. Both show courtyard houses on dead ends, the great mosque, quarter mosques, hammams and funduqs near the heart, and crafts by the ford and on the bridge road.
- **Taken, to confirm: the second author's pack is kept.** The two are alike in towns (homes 395/381/248 and 397/380/252; on a dead end 36 to 46% and 38 to 45%; the rules find nothing in either). The first had to leave out the ruler's lanes and the rooms over lanes to stay under 60 s. The second kept them, and made `cut_lane.compare` keep one answer for each home and lane (at most 8), not only the last: the same towns, byte for byte, and faster.
- **Where both stumbled, so the format is at fault:**
  - A number marked `guess()` cannot be used in a sum (`TypeError: ... 'float' and 'Marked'`). Neither could work out a patience from a sourced "how many each serves". `describe` does not mention `Marked`.
  - `unserved` and kinds of centre: `describe` gives no unit or meaning for `serves` and `reach`, and does not say a pack may make a kind of centre of its own. Both made kinds for the great mosque and the baths, by trial. "One for the whole town" needs odd numbers (serves 100000).
  - Time: nothing tells an author what a project costs. Towns of 400 homes take 52 to 59 s, at the edge of the 60 s limit.
- **Where only the first stumbled** (so `describe` or a message is at fault): what a want costs, and the error "a centre of no kind", which does not say what to do.
- **Only the second:** a culture in a package's `__init__.py` is not listed by `describe`, and the packs' own lines count against the word limit of `describe` (it stands at 7498 of 7500).
- **Odd, for both:** fewer homes on dead ends than in the old medinas without events (36 to 46%, against 67 to 72%). The old newcomers tried up to three dead ends a turn; here a want acts once a turn, and 90 to 210 tries a town give up because the lane would cut into a plot.
- The logs: `maghreb-log-first.md`, `maghreb-log-second.md`.
- The first author's pack is kept for comparison in `planning/reviews/phases-4-5/maghreb-first-pack/` (not imported).
- **Over the time limit:** after merging with 4.11, medina seed 1 takes 62 s, against the limit of 60. A pass on speed is due before phase 5 (the lead).
- **A fault found by 4.11, not mended yet:** `GroundChange._from` (`townkit/ground/ground.py`) fails with "Overlay input is mixed-dimension" when sunk ground meets the water along a line. Due with 5.7, which changes ground.

### 4.10 Sense against chance, for the new generator

- No picture: the tool is `python tests/sense.py rivertown 1-8 --new` (and `medina`). The old command is unchanged, and judges the old towns as before.
- **Taken, to confirm: the new towns are judged when the choice is made, not at the end.** The new projects keep no list of free places, but a `Watcher` sees every choice with all that was left to choose from, and the fields at each as they were weighed. So chance is the same as in the old tool: any place left that day. Then nothing of the agent's own doing has to be taken out. What is lost: what the town did round a place later is not seen. Reading the saved file would not do: it keeps no list of what was left, and only two fields as coarse maps.
- **Taken, to confirm:** households are judged too, among the places left that day. The old tool left them out. Where they weigh land value by their means, each choice is read in the direction of its own weight.
- Verdicts over seeds 1 to 8 (old towns with their events, as `known.py` was made; the new have none yet):

| Agent | river, old | river, new | medina, old | medina, new |
| --- | --- | --- | --- | --- |
| household | not judged | yes | not judged | yes |
| tanner | yes | yes | yes | yes |
| dyer | yes | yes | yes | yes |
| smith | yes | yes | yes | yes |
| church | unclear | unclear | | |
| great mosque | | | no | no |
| mosque | | | yes | **no** |
| hammam | | | no | no |
| funduq | | | yes | **no** |
| bookseller, cloth seller, coppersmith, shoemaker | | | yes | no shops yet |
| perfumer | | | unclear | no shops yet |

- **So phase 4's "no worse verdict" is not met, for the mosque and the funduq.** The reason found: a compound chooses among few sites (1 to 37, half the time 10 or fewer), and the column `price`, the points paid for houses it must buy, decides half the choices (12 of 23 in medina seeds 1 to 3; the fields decide 8, taste 1, and 2 had one site). The cheap site, where nobody lives, is away from the heart and from the people. The old compounds chose among all free places along the streets and paid no price. With so few sites, chance is hard to beat at all, and a town of one great mosque with 1 to 3 sites tells nothing. The packs were not changed. Listed in `tests/known.py` as `SENSELESS_NEW`, checked both ways by `pytest --full`.
- **Proposed, not done:** that the price of houses weigh less than the fields, or that compounds be offered more sites (sites that need more houses bought). Either is a change of the pack or of `FoundCompound`, for the user or the lead. Also: sense in `try`, as the plan's note says (left out, for another agent works on `townkit/author/`).
- **Odd:** over three seeds the river church does beat chance in the new towns (sanctity, chance 0.0003); over eight it is unclear, as in the old. Smiths stand on wetter ground than chance in both generators, pulled by the walk to the heart. Homes beat chance most by the walk to the heart, and in the river town by flood and land value as well.
- `--dull` (the control) is for the old generator only.

### After 4.9b: the format, and speed

- No picture: no town changed. Medina seeds 1 to 3 and river seeds 1 to 3 are the same files, byte for byte, before and after; `tools/compare.py --new` says the kept towns are the same.
- **Speed.** Seconds of `try`, before and after: medina 58.9, 54.4, 40.0 and now 46.3, 45.7, 31.7; rivertown 25.8, 24.8, 16.9 and now 21.5, 20.2, 14.1. Four changes, each in one place: what is left of each free lot is kept until what cuts it changes (`Cuts`, `common/plot_form.py`); the ways to a kind of centre are kept while the cost of walking and the starts are the same; the turn no longer asks every want whether it still holds before going on with works, only those that are works; and the kernel's `protect` skips records at once. The medina is under the limit again, by 14 s.
- **Taken, to confirm: a marked number can be reckoned with, and keeps its mark.** `guess(5) / (chance * serves)` is a guess; of two sources, both are kept. Chosen over a named way to take the value (`.value`), for then a tradition can work out a patience from a culture's sourced numbers, and the tools still see it as a guess. `float(...)` takes the plain number.
- **Taken, to confirm: `unserved(..., most=1)` is one for the whole town.** It is wanted as the town grows, in so many `serves`, until one stands. The medina still writes `serves=100000` and a reach of 5000 m, so that its towns stayed the same here. It can move to `most=1` when its towns may change.
- `try` now ends with "Seconds spent, the 12 that cost most": each want, seeing what is lacked and doing it, and the parts of the turn. In the medina most goes to looking round (9 s of 46), to the two lanes seeing what is lacked (the dead end and the commune's lane, 11 s together: each plans the lane it would cut), and to finding homes (5 s).
- `describe` explains `unserved`, `serves`, `reach` and `most`, says a pack may make a kind of centre and how `centre_of` and `unserved` use it, lists a pack that is a folder, and says that a culture hands a tradition its regional numbers by keyword. The packs are no longer counted against its word limit (7,471 of 7,600 without them). "A centre of no kind" says what to do.
- **Not mended, for the next review** (from the two logs):
  - The plot form is handed again to each `TakePlot` and `FoundCompound` (both logs). The house of a craft repeats the house of a household. Something a culture holds once would do.
  - Fewer homes on dead ends than in the old medinas (36 to 46%, against 67 to 72%). A cause could ask for several dead ends a turn (`Lack.times`, as the old newcomers tried three), but `few_free_places` does not say it (both logs).
  - `try` lists the `because` of every project among "sentences never given", for it is said only when nothing set a place apart, which never happens (first log).
  - "Given up: the dead end would cut into a plot", 90 to 210 times a town, does not say that the next place was tried (second log).
  - A tradition reads whether the culture has a field (`privacy`) by its name (second log). The material of a compound is a name, `"brick"`, while houses take the `Material` (second log). The maker of a dead end is "household", where the old said "the households on it" (second log).
  - How to try a variant of a scenario, with `changed(...)`, is shown nowhere (first log). What `enough` and `margin` of `few_free_places` do to how often dead ends are cut is not said in numbers (first log).
- **Odd:** the costliest single view left is the walk to each kind of centre, worked out anew for each of five kinds whenever a street is added (some 18 ms each). If phase 5 adds kinds, it grows with them.

### The end of phase 4

- Pictures: `end4-rivertown-batch.png` and `end4-medina-batch.png` (the eight towns of each, old without events on the left, new on the right), and `end4-river-1-old-new.png` (best: seed 1 of the river town, old and new). The pages are `planning/reports/now/rivertown-quiet.html` beside `rivertown-new.html`, and the same for `medina`. The old towns are grown with no events by the new `report.py --quiet`. Numbers: `end_of_phase_4.py` in this folder.
- **Alike in kind:** the size of plots (river 348 and 358 m2, medina 128 and 125), materials over time (river at 1750 brick 47 %, stone 30 and 31 %; medina brick 72 and 70 %), floors, how far half the homes live from the heart (river 225 and 213 m, medina 132 and 129), and the rich on dear land (floors against land value +0.36 and +0.40; medina +0.29 and +0.25).
- **Not alike:**
  - The new river towns have far fewer lanes: 7 % of the street length, against 34 % in the old. Many old lanes have nobody on them, but the old towns fill in behind the heart, where the new ones grow long arms on the roads. The picture of seed 1 shows it. It is the finding of row 393, made larger by trade (4.9a), and belongs with the market (5.1).
  - In the new river towns land value follows the long streets, so the rich sort by value as before but hardly by distance from the heart (-0.08, against -0.20).
  - In the old medinas land value does not fall from the heart (+0.02), and floors rise outwards. In the new it falls clearly (-0.56).
  - The new river towns' crafts gather at the crossing. The old ones stand along the streets by the water.
- `ways_out` finds nothing in any of the 16 new towns. The other rules find nothing either.
- **Sense: every agent beats chance now, in both scenarios.** The new compound was a true port of the old `found`: the same lots, the best tried first, the same price for houses bought. What differed was the judge. 4.10 set a compound beside the few sites it had laid out (1 to 37), which were the best by its fields already. The old tool set it beside every lot along the streets, and so does the new one now. No town changed. Over seeds 1 to 8 the mosque, funduq, great mosque, hammam and the river church all say yes; the old towns said no for the great mosque and the hammam, and unclear for the church. `tests/known.py` lists none.
- **Taken, to confirm:** a compound is judged against every lot along the streets, built on or not, with the fields as they were when it chose. That is the old tool's chance, read at the moment of choice as 4.10 decided.
- **The count of the code says stop.** What the towns need (ground, model, common) is 31,235 parts; with the packs, 35,403. What it replaced of the old is 15,983. That is 1.95 times without the packs and 2.22 with them. R3.d counted the packs in, so by row 388 the line is crossed. Kernel (5,672) and author tools (9,954) are apart. Script: `code_count.py` in this folder.
- **For you to decide: what to do about the size.** Done now, with no town changed: one `largest` in place of seven copies. What could still go, roughly:
  - Three ways to lay a road, each with its own cost map and plan: the lane (`cut_lane`, 2,197 parts), the way out (`way_out`, 1,021) and the travellers' road (`wear_road`, 947). One shared way to plan a road could save perhaps 600 to 900 parts. The wall's gates and the ring street (5.2) would be a fourth.
  - `shops.py` (1,892) is used by no pack yet; the suq is phase 5.
  - The packs (4,168) are Python that does the work of the old TOML files, which the old count does not hold.
  - **Recommended:** go on with phase 5, and make one way to plan a road as the first task of 5.2, before the wall adds a fourth. Count again at the end of phase 5. The other way is to stop now and merge the three before 5.1.
- **Odd:** the report's time line named a pack's second church by its reason key ("Northwest europe.parish.worship.told again"). It shows the title now.

### Simplified before phase 5

- The stop that the count asked for, held by the lead before 5.1. **No town changed:** `rivertown` and `medina` seeds 1 to 3, and the dead-end town seeds 1 and 2, are the same byte for byte; `compare.py --new` says the same.
- **One way to lay a way.** The lane and the way out now build on one base, `LaysWay` in `townkit/common/lay_way.py`. It holds what they shared: their common numbers, the cost of a metre over the ground and round what stands, the cheapest end, the line back, and laying the way with the plots under it cut back. Each keeps only what is its own. The dead end of the Maghreb pack writes only how it is laid, by a new hook (`cut_along`), and no longer copies `carry_out`. The travellers' road shares what stands in the way and how a line is laid; its cost and its line are its own, for it goes between two places outside, over the roads there are.
- **It saved little.** The count is 35,403 to 35,326 parts with the packs: **2.22 to 2.21 times** what it replaced (1.95 without the packs, before and after). The three ways were 6,144 parts and are 6,067. The page above guessed 600 to 900. The three looked alike, but each begins, ends and costs in its own way, and the shared parts (the ground's cost, cutting plots back, laying a line) were in one place already.
- **No other repetition worth taking out.** Two scripts looked for like statements and like functions; they found data (numbers declared, the crafts of two cultures), not logic written twice. No dead code but kinds kept for phase 5. `shops.py` is left for 5.1.
- `try`, seconds, before and after, on the same machine: river 23.6, 24.3, 15.1 and 23.0, 20.5, 14.3; medina 50.7, 43.1, 32.6 and 50.6, 43.1, 32.4. The rules find nothing.
- **For you to decide: the size.** The line of row 388 is still crossed, by a tenth. What is large is not repeated: households, causes, crafts and compounds, and the packs, which do the work of the old TOML files. **Recommended:** accept about 2.2 times as the price of the model, go on with phase 5, and count again at its end. The wall (5.2) should build on `LaysWay`, so that it adds no fourth way.
- No picture: nothing in the towns changed.
- **Taken, to confirm (the lead): phase 5 goes on although the count stays over the line of row 388.** Without the packs the code is 1.95 times what it replaced, under the line; with them 2.21. The packs take the place of the old TOML data, and the merge found no logic written twice. The user may instead want to stop here and simplify further. The count is made again at the end of phase 5.

### 5.6 The harbour site

- Pictures: `harbour-lands.png` in this folder (best), made by `harbour_lands.py`. Seeds 1 to 3: the old harbour land on the left, the new in the middle (darker blue is deeper sea; yellow the landing, red the start, white and grey the ways in by sea and by land), and on the right the new after 160 years of silt and one strip taken by the sea, both forced. The old and the new land are the same. Silt lays a pale band of new ground along the whole shore, widest in the sheltered bays, and the landing follows the shore out. The strip the sea took is outlined in red.
- And `harbour-town-2-1600-close.png` in this folder, made by `python -m townkit look tests/packs/harbour_town.py --seed 2 --close`: the small town at its landing. Fishers, shipwrights and merchants (blue) line the shore, and plots stand on the marsh the silt left.
- Ported from the old generator: the coast, its bed, shelter, the landing and the start, silting and the sea taking land, now processes of the site that see the ground only. The land is the same to the last bit, for both old harbour scenarios and seeds 1 to 8. And the tradition `waterside`, and the old `[on.sea]` of north-west Europe.
- The small town, seeds 1 to 3, to 1600: 338, 316 and 169 households; 17, 16 and 8 merchants, 15, 14 and 8 fishers, 4, 4 and 2 shipwrights. The rules find nothing. 26, 28 and 11 s. Silt came in seeds 1 and 2 (from 1270 and 1285): 5.2 and 4.7 ha of new ground, and the landing moved 42 and 49 m out. The sea took no land in these three (odds 0.2).
- **Taken, to confirm:** the landing is a feature of the ground, and it follows the shore as it moves. A quay (5.9) will fix where ships come in.
- **Taken, to confirm:** silting and the sea taking land are on the site by default, with the old odds, and may begin in any year. When they may begin (`earliest`, `latest`) is the scenario's, as the old events' years were. The small town gives the old harbour's years.
- **Taken, to confirm:** the sea takes land once on a coast, as the old event did. The research says Dunwich lost land many times; `most` can say so.
- **Taken, to confirm:** the culture's fishers and shipwrights cut their own lanes with a margin of 0, as its other crafts (4.9a), not the old 0.8.
- **Left undone:** places overseas, their names and their weight by sea (5.9); the field `exposed` and the storm (5.4); the sea in the saved file, so the web viewer shows no water on a coast yet (5.7 or 5.10). The merchants' bids are the old `buys`.
- **Odd:** the silt band is as wide along the open coast as a fifth of the rise allows, which in 160 years is some 30 m. The old silt did the same. The town's heart stays by the first landing as the shore moves away from it.


### 5.7 Ground gained and lost

- Picture: `sea-took-the-landing-2.png` in this folder (best). The small harbour town, seed 2, close up, in 1395 (left) and 1400 (right), with the sea forced to take all within 110 m of the landing in 1400. Made by `sea_took_the_landing.py` here, with `townkit look`. The houses, plots, streets and church on that ground are gone; plots on its edge keep what is left of them. The heart is found again on the main street. Below the bite three plots are left on a piece of street that no longer reaches the town: those are for 5.8. The two halves are framed on their hearts, so they do not line up.
- What stood on ground that is now water ends, by the process, for its reason ("A storm tide took the shore by the landing in one night"). This was there since 3.5. New here: the sea as records, drawn anew each time the shore moves, and the depth of its bed as the old row `depth`, so the web viewer can show the coast of each year; and the year new ground dries (silt: 60 years on). The river towns are the same.
- Forced on seeds 1 to 3: some 60 houses, 35 plots, 3 or 4 streets, the church and the heart lost in each. The rules find 3 plots with no way out (seed 2), and nothing else. No walls, so no `gate`. The real small town, seeds 1 to 3: the rules find nothing; 26, 26 and 11 s.
- **Taken, to confirm:** the sea is records, as in the old file, made by "the sea" when the town begins and replaced at each move of the shore. The other way was rows outside the records, which the viewer does not read.
- **Taken, to confirm:** pieces of new ground under 120 m2 and of lost ground under 40 m2 are not recorded, as in the old generator.
- **Odd:** the ways in by sea come ashore at the site's first start. When the sea takes that, travellers try and give up every turn, and seed 1 took 54 s of its 60. For 5.8 or 5.9: they should come in at the landing, which moves with the shore.
- **Odd:** the sea shifts every id by one, and the small harbour town grows a little otherwise (334 households in seed 1, from 338). Something orders or names by id.
- **Not done:** I have not opened the viewer in a browser; the rows are those the old harbour files had.

### 5.9 The quay, and trade by sea

- Picture: `quay-1-1600-close.png` in this folder (best), made by `python -m townkit look tests/packs/harbour_town.py --seed 1 --close`. Quays are the black lines. The merchants built the first in 1155; silt left it dry inland (the line at x 920), and they built a second on the new shore in 1355 (x 945). The street of the first is now a street inland. Merchants (blue) line both.
- Ported: the old quay, as a want of the merchants with its date given (1090 give or take 70, once there are 25 households); the landing in use, which is the quay that ships reach, or else where boats land; access by each way in (old `shore.access`); places overseas with their names and weights. Those who come by sea come ashore at the landing in use, and wear a way from there when it moves.
- The small harbour town, seeds 1 to 3: 2, 2 and 1 quays. Access by water 0.41 to 0.44 before a quay, 0.71 to 0.89 after. The rules find nothing. 28.4, 28.3 and 13.1 s. Numbers: `quays.py` in this folder. The river towns are the same.
- With the sea forced to take the landing (`sea_took_the_landing.py`): seeds 2 and 3 no longer give up each turn. Seed 1 still does, for land pairs: the sea cut the road to Corran, and plots and water close every way round. That is for 5.8. 44 s against 54.
- **Taken, to confirm:** a quay that silt left dry stays standing as a record, and serves no ships. The old generator ended it ("The quay is left dry").
- **Taken, to confirm:** one want gives the first quay, and a new one whenever none serves, with one patience (47.5 years). The old had three events: `quay`, `new_landing` and `rebuilt_quay`.
- **Taken, to confirm:** access counts in how many come from a place, so a silted harbour has fewer travellers on its roads, and less traffic in its streets. The old counted it in the traffic only.
- **Taken, to confirm:** the weight of a place overseas is the context's (`overseas`), not the site's: it is the world outside.
- **Left undone:** the old `reclaim` (a second quay further out, with made ground); the `decline` event that reads access; the quay as a works in steps (5.1).
- **Odd:** `look` writes the name of a place overseas where its people first came ashore ("Tarrow" in the picture), not at the landing in use.
