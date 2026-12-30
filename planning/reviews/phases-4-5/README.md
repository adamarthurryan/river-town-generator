# Phases 4, 5 and 5b: notes and questions for the user

The user asked on Dec 29, 2026 for as much as can be done of phases 4, 5 and 5b without stopping, and to review it all at once at the end. This page gathers, task by task, what the user should look at, what was decided on the way that is theirs to confirm or undo, and the questions that waited.

Decisions taken on the way are marked **taken, to confirm**. Each says what was chosen, why, and what the other way would have been.

## Answered (Dec 30, 2026)

The user: 1. no speed limit (row 394); 2. row 385 dropped, causes need only be logical (row 395); 3. row 388 dropped (row 396); 4. the river towns stand (row 397); 5. explained in chat (who an actor belongs to only says which part's file it is written in and is told as from). The smaller "taken, to confirm" items stand unless the user says otherwise.

## Start here (the lead, at the end of phase 5)

Phases 4, 5 and 5b are done. In seeds 1 to 8 of the four scenarios (`rivertown`, `harbour`, `medina`, `medina_harbour`) the town rules find nothing, with no list of known faults. So do the oasis medinas, seeds 1 to 8. The towns end a little smaller than the old ones with events (medians 352/428, 353/392, 406/471, 419/434). The same events come in about as many towns.

Pictures to look at first:
- `medina-harbour-5.10-seed4.png`
- `rivertown-5.10-seed1.png`
- `harbour-5.10-seed8.png`
- `conquest-medina-1.png`
- `oasis-medina-1.png`
- `plague-rivertown-2.png`
- `fire-river-2-1400-before-after.png`
- `after-a-loss-2.png`

The batch pages are `planning/reports/now/<scenario>-new.html`, beside `<scenario>.html`.

The questions that matter most. All of them are below too, task by task, with some 75 smaller decisions marked "taken, to confirm".

1. **Speed.** The limit is 60 s a town.
   - The medina takes 41 to 75 s.
   - The oasis medina takes 70 to 80 s on five of eight seeds.
   - The harbour medina takes 54 to 107 s.

   Three speed passes changed no town and gained little. No one place costs much: lanes and dead ends weighed against free places, paths and walks. Raise the limit, or allow a larger change? The larger change would keep lane plans while nothing near them changes, and have dead ends plan fewer lanes that cut into plots (see "Faster after 5.9b" in `planning/build-log/phase-5.md`).
2. **Row 385, what the times and blows may see.** Three places lean on its letter:
   - the times read `drawn`, how many more households what stands draws (5.1);
   - the plague reads it too (5.5);
   - the fire weighs `density` and `fire_risk`, which come from where homes and smiths stand (5.4).

   Confirm, or say what they should see instead. The old harbour's `decline` waits on the same question (5.10, proposal).
3. **The size of the code (row 388).** 1.67 times what it replaced, code only, and 2.06 with the packs, by the count of the end of phase 5. At the end of phase 4 it was 1.95 and 2.21, by a formula now stale. The lead went on past the line (end of phase 4).
4. **The shape of the river towns.** They have far fewer lanes than the old (10 to 18 % of street length, against 45 to 49 %), and grow arms along the roads. Two things do not change this:
   - The market (5.1) comes late, about 1190 to 1260, and does not pull the town together.
   - The wall (5.2) makes the towns less compact. The ground inside it stays mostly empty while houses string out beyond the gates. Why is not yet known.

   The research's missing behaviours are proposed, not built: building in the market place, plots near it split as they rise in worth, and streets laid out by a lord.
5. **Who owns an actor.** The conqueror is the culture's (5.9b), and the army is a condition of the context. The plague, fire and storm are the context's and the site's, as before.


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

### 5.1 Great works, as given wants

- Pictures: `rivertown-5.1-seed1.png` (best: river town seed 1 in 1750, with the hall on the hill to the east, its way up, the market place at the heart and the bridge), `rivertown-5.1-seed1-1300.png` and `-1300-close.png` (the same in 1300: the market place squeezed in beside Trinity Church, and the bridge on the line of the ford), and `medina-5.1-seed1.png` (the suq's shops along the main street by the great mosque, the kasbah to the south-west, the bridge). Numbers: `great_works.py` in this folder lays each works beside the old event, seed for seed.
- **What was ported.** North-west Europe: the ruler's hall (a ring on high ground, a way up, a keep, a hall and stables), the market place (the street at the heart widened into a square, with a street round it inside) and the bridge. The Maghreb: the suq (the old `ShopStreet` of 4.7, held by the endowment of the great mosque, with the five old shop trades), the governor's kasbah and the ruler's bridge. Each is a want of the body that made it, with the old date given, the old odds, the old number of households to wait for, and a patience of 5 / the old chance in a turn. The wall is 5.2.
- **Great works go up in parts.** A keep takes 8 years (Orford, 1165 to 1173, as commonly cited; not read here), the great hall 2, the stables 1. A kasbah of earth: 3, 2 and 1 (guesses). A bridge: 1.7 years an arch, at an arch every 10 m (Old London Bridge, 19 arches in 33 years; a guess for a small town). Nothing of a works counts until it is whole. A river bridge here takes about five years, so it stands in the turn it is begun; a hall takes 15 years, over three turns.
- **What a work draws.** The old `attract` (more households, so many a year from the event, up to a number) is `draws=Draws(households, per_year)` on each work. The towns end near the old ones with events: river 523, 505, 356 (old 492, 579, 372); medina 565, 548, 343 (old 524, 499, 509). Before 5.1 they were about 340, 320, 170 and 395, 380, 250.
- **Event for event** (seeds 1 to 3; the old first). The dates differ, as each draw is by name and the old and new use other chances. River: hall 1080/1110, 1065/1025, 1030/1395; market none/1260, 1125/1190, 1125/1190; bridge 1215/1240, 1190/1130, 1190/1290. Medina: suq 960/1005, 955/1025, 980/none; kasbah 975/1245, none/970, 995/1125; bridge 1085/1155, 1060/1380, 1060/1125. The places are alike: halls 150 to 220 m from the heart (old 170 to 215), market places at the heart (5 to 6 m; old 4 to 5), kasbahs 190 to 260 m (old 130 to 145: the new one is weighed by height, and the highest dry ground is far), bridges at the ford. One medina has no suq and one old one no kasbah: the old odds (0.95, 0.8) said no.
- **The market and phase 4's finding.** It does not change it. The new river towns have lanes on 10 to 18 % of their street length (7 % at the end of phase 4; the old towns with events 45 to 49 %), and seed 1 still has its long arms (nine homes in ten within 558 m of the heart; old 466). The market place opens at the heart late (1190 to 1260), when the arms are there, and adds nothing to what a place is worth by itself: the households it draws settle by the same scores. Not tuned toward.
- **Taken, to confirm: the times see one more number, against the letter of row 385.** `Measures.drawn` (how many more households would live here because of what stands) is handed to the times, so that `Arrivals` counts them in. It is a number, and no place. No other shock reads it. The other way is to leave the old `attract` out: the towns would end a third smaller than the old ones with events. For you.
- **Taken, to confirm:** `Given(odds=...)`, the share of towns in which a work is wanted at all, drawn apart from the date so that the odds move no date. A small change to `model/actors.py`.
- **Taken, to confirm:** the market place has a street round it, inside its edge, so that plots face it. The old one only cleared the ground.
- **Taken, to confirm:** a new bridge takes the wait off its crossing for walkers, and those travellers whose road goes over the water near it come more often, by its `traffic`, on all of their way. The old one multiplied every traveller on the roads within 60 m of the ford.
- **Taken, to confirm:** the way up to a hall is never given back to field, while the hall stands.
- **Mended on the way:** a street that a dead end just laid hangs from went back to the groves before anybody lived on the dead end, and the houses built on it in the next turn had no way out (the rule `ways_out`, medina seed 1 in 1295). A street is now kept if another street needs it to lead out, and this is asked again when it ends.
- **Weighed, not done: value from a busy point (4.5's proposal).** It does not follow plainly from the market. The research says rents in Hull fell from a crossroads between the market and the quays, not from the market place as such. Here the market place is at the heart, so value from it would be value from the heart again; and the busy point is a point of most traffic, which land value already weighs (0.2). It needs a field of its own: proposed.
- **Proposed, not done:**
  - Building in the market place (Thame 1221, 18 shops from 1251; Alnwick; Ludlow): stalls that become shops, then houses, on the market's ground. A project of the households, or of the ruler who lets the stalls.
  - Plots near the market split within a generation when what they are worth rises (Coventry, about 80 of 260 by 1280), not only when the house is worn out.
  - Shops for north-west Europe: front rooms on the main street, and rows in the market place as at Thame and Ludlow. With the first proposal, a `ShopStreet` in the culture.
  - A field for a busy point, the crossroads of most traffic, for land value.
- **Odd:**
  - In river seed 1 Trinity Church (1240) took ground at the heart before the market (1260), so the square is small and wedged against the churchyard. In the old towns the market came first, about 1125. The new market waits for 28 households and its patience; the new towns are small early.
  - `try medina` takes 67, 85 and 37 s, over the 60 s limit for two seeds. It was 51, 43 and 32 s; the towns are 40 % larger, and what costs most is still the dead end and the lane looking for what is lacked. Not mended here.
  - A suq lets its shops again and again: in medina seed 2, 470 lettings and 700 tries given up because the shop was let since. It costs little time.
  - The kept small towns are larger (seed 2 has 149 households in 1200, against 71), so a kept file may be 150 KB (was 100).
  - `describe` grew by about 750 words (three projects, `Draws`, `none_stands`, `LongProject`). The limit went from 7600 to 8400.

### Faster after 5.1

- No town changed (byte for byte: medina and rivertown seeds 1 to 3, the dead-end town seeds 1 and 2). The cost of a planned lane keeps the cells of each plot it goes round, and where a lane may not end is a view. `try medina`: 71, 86, 42 s before and 66, 79, 37 s after, on a shared machine; still over 60 s for seeds 1 and 2. The plan's note "Faster after 5.1" says what could go next.

### 5.2 The town wall

- Pictures: `rivertown-5.2-seed1-1300.png` (best: river town seed 1 in 1300, the wall closed in 1210 round the town on the heart's side, with the hall inside), `rivertown-5.2-seed1.png` and `-close.png` (the same in 1750: the inside full, and the town grown along the roads beyond the gates), `rivertown-5.2-seed9-1600.png` and `rivertown-5.2-seed9.png` (seed 9, walled 1475; in 1750 the wall is gone and its line is a street with houses along it), `medina-5.2-seed2.png` and `-close.png` (a wall of earth round the core, the suq and the kasbah). Numbers: `walls.py` in this folder lays each wall beside the old one, seed for seed.
- **What was ported.** The old `enclose`: the same line round the houses nearest the heart on foot, with its numbers; its gates, named after the place each road leads to, and posterns; what households weigh of a wall (`wall.inside`, `wall.outside`, `ring`, with the old weights); the wall coming down when cannon make it useless, and the ring street on its line, which draws 95 more households. North-west Europe: stone, from 1220. The Maghreb: rammed earth, from 1070, gates "Bab ...". Each is a want of the ruler, with the old date, odds, households and a patience of 5 / the old chance.
- **The wall goes up a stretch at a time:** some 150 m in 3 years (stone) or 1.5 years (earth). A wall of 1 km takes 20 years in stone. Each stretch clears the plots under it and opens its gates. It is a wall, for the town and for those who would live inside, only when the last stretch is up; but a stretch is in the way of walkers from the year it is built.
- **Event for event** (old first): river seed 1 walled 1280, down 1615 / 1190 to 1210, standing; seed 2 1180, down 1635 / 1180 to 1200, standing; seed 3 none / 1420 to 1450; seed 9 1290, standing / 1445 to 1475, down 1620. Medina: 1115 / 1120 to 1125; 1040 / 1070 to 1075; none / 1110 to 1115. Lengths and gates are alike (about 1 km, two or three gates). The old walls had 1 to 6 posterns later, for lanes; the new have none: lanes go round.
- **Does the wall make the river towns more compact? No, less.** Half the homes within 357, 357 and 238 m of the heart, against 265, 295 and 243 without the wall; in the medina 184, 265, 155 against 181, 177, 138. The wall goes round the town of about 1200, which is full by 1300. After that no lane crosses it, and a walk from outside goes round to a gate, so newcomers settle along the roads beyond the gates. In seed 1 only a fifth of the homes are inside in 1750. Suburbs beyond the gates are historical (Gloucester), but a town four fifths outside its wall is a lot. Not tuned toward.
- **Taken, to confirm:** whoever lays a street through a wall opens a postern in the same act. The rule asks for a gate at the end of every turn, and a want waits a turn; medina seed 2 broke the rule once before this. The standing want (`OpenGate`) is still there, for any crossing that is left, and was never wanted in the towns of seeds 1 to 3.
- **Taken, to confirm:** a stretch that is up is in the way of walkers and of ways, though the wall is not closed. The plan left this open.
- **Taken, to confirm:** a lane or a way out may cross a wall at 300 a metre (the old cost of a link), and a walker at 4000; the way up to a hall may not.
- **Taken, to confirm:** the Maghreb's ruler is in every medina now, for the wall; before, he came only for a bridge at a crossing.
- **Taken, to confirm:** the old latest year of a wall (1450, 1200) is not ported: a want has no last year, and the patience holds it near the old dates.
- **Proposed, not done:**
  - A second ring of houses inside: lots behind the streets inside the wall, as in the old towns, where lanes were cut 1.7 times as gladly inside as out. Here the inside fills only as far as lanes reach, and lanes are weighed by the lots they open (row 393), so this would be a weight on `wall.inside` for the lane, not a new rule.
  - The wall made larger, or a second wall round the suburbs, when most homes are outside (Florence, Cologne). Today one wall, ever.
- **Odd:**
  - In seeds 1 to 3 of the river town the wall never comes down: the odds of `unwall` (0.75) said no for each, by chance. Seed 9 shows it.
  - The medina's wall takes in the kasbah and the hill round it, which is too steep to build on, so it encloses much empty ground.
  - `try medina` takes 62.8, 59.2 and 36.3 s: a little over the limit for seed 1.
  - `describe` grew by some 670 words (three projects and three causes, and many texts, for a wall names its gates). The limit went from 8400 to 9100.
  - A kept small town may be 160 KB (was 150): seed 2 is walled by 1200.
- **The lead, on 5.2:** in river seed 1 at 1750 the ground inside the wall between the market and the hall is still mostly empty, while houses string out along the roads beyond the gates. In the old towns the ground inside a wall filled in. Why lanes are not cut inside the wall is not yet known: to look at with the next lane or wall task, not tuned here.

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

### The harbour merged, and the quay as a works

- Pictures: `harbour-merged-1-1400.png` (best: the small harbour town, seed 1, in 1400, with the hall to the north, the market place at the heart, the wall round the core, and the quay by the market) and `harbour-merged-1-1400-close.png` (close: the first quay, of 1170, left inland by silt, and the second, of 1380, on the new shore).
- 5.6, 5.7 and 5.9 came from a branch made before 5.1 and 5.2, and are merged in. The harbour town now has the ruler's great works and wall: 522, 504 and 354 households (337, 315, 168 before). The rules find nothing. 39, 41 and 19 s.
- **The quay is a works now**, as 5.1 asked: its front goes up 40 m at a time, each stretch in 1.5 years, and only with the last is the water filled in and does it serve. Both numbers are guesses: nothing was read on how long a town quay took.
- **Taken, to confirm:** the old odds of a quay (0.95) hold for the merchants' one aim, so in one town in twenty there is never a quay, not even after silt. The old `new_landing` had odds of its own (0.65).
- **Taken, to confirm:** the first quay draws 70 more households (the old `attract`); a later one none, as before.
- A quay's street crosses a wall only by a postern, opened as it is laid. In seeds 1 and 2 the wall ends short of the water, and no quay street crosses it.
- **Odd:** a quay that silt left dry still stands, and still draws.

### 5b The oasis site

Tasks 5b.1 to 5b.4, on the branch `claude/oasis-5b`, one commit each. 5b.5 (a town on it) is not done. The handovers are "Handover, 5b.1" to "5b.4" in `planning/build-log/phase-5.md`; they number the places where the site contract was not enough (1 to 13).

- Pictures: `oasis-land.png` (best: seeds 1 to 3 side by side: the plain, the higher ground on one side, the wadi, two outlets with their flow, the channels that fan out from each, their gardens and tails, the ways in and the start), `oasis-nature.png` (the land alone, seeds 1 to 3 in rows, in 800, 1100, 1400, 1650 and 1900: the gardens shrink from the bottom where an outlet fails, and sand comes in drifts from one low edge) and `oasis-years-2.png` (seed 2 with a Maghreb town, every 100 years). Drawn by `oasis_land.py` in this folder. `look` draws channels now, as thin lines of water.
- **What it is.** A dry plain falling gently from higher ground on one side; the outlets of one or two qanats at the foot, 6 to 18 L/s each (the research: 10 to 15 L/s for a village); maybe a wadi across it. From each outlet 2 to 4 channels fan out downhill, and each waters 1.4 ha a litre a second (sourced) from the outlet down, until its water is used up: 20 to 25 ha of gardens on a map of 165 ha. Fields: `upstream`, `water.drawn`, `garden`. Processes: `WaterWeakens` and `SandComes`; their numbers are guesses, marked.
- **The kernel and `model/` were not opened.** What changed outside the packs: `GroundChange` exported from `townkit.author` (one name); a site may import `dataclasses`; `look` draws flows that meet no water; and `WearRoad.by_the_draw` in `common/wear_road.py` (below).
- **Taken, to confirm: `WearRoad.by_the_draw`.** On a plain with no ford and no river, the travellers' tracks never met near the outlet, and no town began (seeds 1 to 3). With it, every way goes by the place that draws people, as caravans go by water. Off by default; the test scenario sets it when the site has `CHANNEL`. River towns are the same. The other way is for the site to give ways in that meet at the outlet, which would be the site steering the travellers.
- **Taken, to confirm:** `CHANNEL` lives in `packs/lands.py`, a pack of capabilities that no single site owns, so that a culture may ask `site.has(CHANNEL)` without importing a site (which it may not).
- **Taken, to confirm:** outlets and channels are features; the wadi is not (it is only lower, stony ground, as a dry valley is). Gardens are a shape on each channel, not a map of the ground, so that a channel, its water and its gardens change together.
- **Taken, to confirm:** a garden is not land that people own or use: it is ground the site keeps watered. A house may stand in it, and the garden stays as it was (finding 7).
- **For you: `water` is open water.** Two fields of one name are refused, so the oasis cannot give its own `water`. The Maghreb tanners and dyers want `water` and never find a home in an oasis town. A culture must name `water.drawn` when the site has `CHANNEL` (5b.5), or the ground must learn of drawn water.
- **Proposed, not done:**
  - People dig a channel further, or a new one, when the water falls; they dig out a channel that sand chokes. Both are the town's, with a want of the body that holds the water.
  - A culture keeps off its gardens (the field `garden`), and builds a ksar between two channels. 5b.5.
  - The saved file and the viewer show channels and gardens (finding 8).
- **Odd:**
  - In seed 2 the long channel of the larger outlet has a bare stretch near its head, where the ground is higher than its water, and its gardens begin below that.
  - `tests/test_tools.py::test_a_page_for_new_towns` fails on this branch before any change of mine; not mended. (It was mended on the main line in 5.2, and the merge keeps that.)
  - `describe` does not list a site's own fields (finding 5).

### The oasis merged

- 5b.1 to 5b.4 came from a branch made before 5.2 and the harbour, and are merged in. The travellers' road takes both: it comes ashore where a quay is, and on the oasis plain it goes by the water (`by_the_draw`). No kept town changed.

### 5.3 Told acts

- Picture: `viewer-5.3-told.png` (best). The viewer page of a new town, the harbour town seed 2 with the sea forced to take its landing, in 1400: "The sea takes part of the town. Houses it takes, ground and all: 43. The shore there now lies up to 110 m further in." Resting the pointer on it says it is from the site. On the time line the first church's mark gave way to the market and the wall, and "Land lost" moved below "New quay".
- Ported: the old words of an event (title, the words when nothing was hit, note with facts, the mark on the time line, the closing question), the compounds' minor marks, and which part of the scenario an event is from. The viewer was not changed: the saved file now has what the old one had.
- What nature and the times do was never told before. Now a process or a shock with a `Telling` is: silting (once), the sea taking land (with its words for no house hit). The new fire, storm, earthquake and plague can use it.
- The closing question is the last one of what happened (the wall, the wall down, a new quay, the sea taking land), or else the scenario's, or the culture's. The kept river towns now end with the culture's question, or with the wall's.
- **Taken, to confirm:** a process tells how many houses and shops it took (`lost`), not the old list ("3 houses and a street"), which needs English words for plurals in code.
- **Taken, to confirm:** which part an event is from goes by who did it: people are the culture's, nature the site's, the times the context's. Nothing is the scenario's yet.
- Mended: a new quay said "It stands 0 m from the old landing". It now says how far it is from the old quay.
- **Left undone:** the culture's layers (stone, brick, upper floors) are not in the file, and the eras have no note; the oasis processes are not told (the old had none); the first question of one people after another (phase 6).
- **Odd:** in the forced harbour town, "A market is chartered" is told twice (1190 and 1405): the sea took the first market place, and the ruler laid out another. It reads as if the charter came twice. 5.8 may want other words for a market place built again.

### 5.4 Fire, storm and earthquake

- Pictures, made by `harms.py` in this folder:
  - `fire-river-2-1400-before-after.png` (best): the river town, seed 2, close round the scar, in 1395 and in 1400, with a fire forced in 1400 (`--forced 1400`; none came by chance in seed 2). 86 houses fell, 70 of them timber and 16 stone. The scar is the orange outline. The fire took the core inside the wall, round the market and the church, and spread to the east along the main street. It did not cross the river or the wall. Stone houses stand here and there inside it: stone falls at 0.55 of timber's chance.
  - `fire-river-2-1430-rebuilt.png`: the same in 1430. All 86 households built again on their plots, half of them within 5 years and the last after 55. They built 36 of stone, 38 of timber and 12 of brick: timber is chosen half as gladly on a plot whose house burned (`after_loss` 0.5).
  - `earthquake-medina-3-1605.png`: the medina, seed 3, in 1600 and 1605. The earthquake brought down 60 houses all over the town, 31 of them of earth (earth is `weak`; others fall at 0.3 of the force). It struck more on the slopes at the edge.
- The old towns and the new, event by event (seeds 1 to 3; the old from `generate.py`, the new from `try` and `harms.py`). Houses that fell:

  | Town | Old | New |
  | --- | --- | --- |
  | river town 1 | fire 1425: 71 | fire 1575: 68 (29 timber); all 68 built again |
  | river town 2 | fire 1685: 96 | none (forced in 1400: 86; all built again) |
  | river town 3 | none | fire 1310: 35 (31 timber); all built again |
  | medina 1 | earthquake 1540: 59 | none |
  | medina 2 | earthquake 1580: 63 | none |
  | medina 3 | none | earthquake 1605: 60 (31 earth); 57 built again |
  | harbour 1 (old Brammouth; new small harbour town) | fire 1415: 66 | fire 1575: 68 (16 timber); 65 built again |
  | harbour 2 | storm 1235: 20; fire 1685: 85 | storm 1385: 11 |
  | harbour 3 | storm 1370: 18 | fire 1310: 53 (47 timber); 52 built again |

  The sizes are alike: a fire takes 35 to 86 houses, an earthquake about 60, a storm 11 to 20. The years and which towns are struck differ, as they must: the draws are new. Old and new have about as many blows (8 and 7, with the earthquake's odds of 0.6). Half the households build again within 5 to 10 years, as the old chance of 0.35 a turn gave.
- `try`, seeds 1 to 3, the rules find nothing in any:
  - rivertown: 527, 508, 356 households; 45, 63, 43 s (three runs at once).
  - medina: 565, 547, 337; 102, 91, 41 s at once. Alone, seed 1 takes 60.1 s, as after 5.2 (62.8).
  - harbour town: 522, 502, 355; 66, 73, 29 s at once.
- **Taken, to confirm:** a household rebuilds after a time of its culture's (`Households.rebuild`: 11.6 years in north-west Europe, the old fire's 0.35 a turn; 14.0 in the Maghreb, the old earthquake's 0.3), whatever the blow. So after a storm the harbour's households rebuild at the fire's rate, not the old storm's 0.25.
- **Taken, to confirm:** the storm's level is derived. The old storm took 8 to 15% of the houses, which a process cannot see; the level on the ground (0.3 to 0.45 of exposure) was measured on seed 2 at 1235, where it reaches 11% and 4% of the houses.
- **Taken, to confirm:** the fire sees two fields, `density` and `fire_risk`, as a score for each piece (`OnFabric.weighs`), and the ground inside a closed wall. It sees no people. This is near the line of row 385, for the fields come from where homes and smiths are; the other way was to hand it the use of each house.
- **Taken, to confirm:** the fire's `houses` (100) counts houses; the old counted households.
- **Taken, to confirm:** `after_loss` holds for whoever builds on a plot whose last house a blow brought down, not only for the household that lived there.
- **Taken, to confirm:** a rebuilt house's reason is the house project's ("Built again on the same plot"), not "Rebuilt after the great fire". The fallen house says why it fell, and the new one replaces it.
- **Taken, to confirm:** the scar is a `Damage` record round the plots that lost houses, less compounds, and it ends after 25 years (storm 20), "Built over again, or grown over". It stands in the saved file.
- **Left undone:**
  - The storm's drowned households (the old `depopulate`): for 5.5 or 5.8.
  - Ways round, a new heart or a centre after a blow: 5.8.
  - Salvage is ported (`materials.salvage`, from `Ruin` and `OldWall` records), but nothing makes those records yet: phase 6. The old `rob` (stone carried off) is not ported.
- **Odd:**
  - The fire does not cross a wall that is open at its gates: the ground inside a closed wall is one side, the rest the other. A fire outside the wall stays outside, which is right for a stone wall and a suburb of timber.
  - `describe` grew by about 470 words (9982, from 9513); the limit went from 9600 to 10100.
  - The kept small towns are the same: they end in 1200, before the fire's first year.

### 5.5 Plague, and households that leave

- Picture: `plague-rivertown-2.png` in this folder (best; also in `looks/`), made by `plague.py --picture rivertown 2` in this folder. Three panels: 1380, before; 1385, the plague, with the 164 plots it emptied in magenta (their houses grey: they stand empty); 1445, those still empty in magenta, and plots bought by a neighbour since in blue. It hits the crowded streets near St Peter's and the low arm along the west bank hardest. Sixty years on, half are still empty; along the river many have been joined to the plot next door.
- Ported: the old plague of both contexts, as a shock of the times (`Depopulation`), with the old numbers. Households are lost, their houses stand empty, and fewer come for decades. What becomes of the empty plots is the culture's (4.6): neighbours buy them, the commune gives them back to field after 90 years, newcomers take the rest. Now these have work: in rivertown seed 2, 53 plots bought empty and 45 given back to field.
- One plague in three towns of each scenario, as in the old (rivertown 2, medina 2 and 3, harbour town 2; old: seed 3 of each). It took 20 to 41 % of households (old 33 to 40 %). The town rules find nothing.
- **Taken, to confirm:** who is hit goes by crowding and by ground that floods, as the old data said (crowding only, in the Maghreb). Not by traffic or nearness to the landing: nothing in the old data or the research says so. The crowded third is hit some 1.3 to 1.5 times as often as the least crowded; homes on flood land in the river town about twice as often.
- **Taken, to confirm:** the old random `taste` is its mean, a part of the chance that every home has (`evenly`), so that no home is safe.
- **Taken, to confirm:** the curve of arrivals is lowered by the loss on average, not by the count that fell, for a shock decides before it is carried out.
- **Left undone:** the harbour's decline when ships can no longer reach it needs the access by water, which the times may not see (row 385). Proposed: a condition of the context, or merchants who leave (5.10, phase 7). The storm's emptied homes belong to 5.4.
- **For you:** row 385 says the times see only how many households there are. The plague is lowered by `drawn` too (as 5.1 added), to count those still to come.
- **Odd:** half the emptied plots stand empty for 60 years, and by 1750 the town has 348 households, against 508 without the plague, for `lasting` may keep up to 0.9 of the loss for ever. That is the old number.
- Mended: a courtyard plot that failed in the medina after the plague (a speck in a buffer).


### 5.4 merged

- 5.4 came from a branch made before 5.3 and 5.5, and is merged in. Both sides are kept where they met.
- The fire, the storm and the earthquake now have their old words in the log ("The great fire", "A storm surge", "An earthquake"), with the words for when nothing was hit. The old data gave none of them a closing question.
- The storm takes people too, as the old one did after it: those whose home is lowest by the shore are drowned, or go and never come back, and their houses stand empty. In the harbour town of seed 2 it wrecks 35 buildings and takes 19 households.
- **Taken, to confirm:** the storm's chance to take a household where it reaches is derived (0.15 to 0.7), so that it takes 1 to 5% of the town on average, as the old one did. A storm does not see the households, so it cannot take a share of them.
- **Left undone:** fewer come to the town for decades after a storm (the old `recover`): a process may not shift the times.

### Faster after 5.5

- The medina grows in 53 s for seeds 1 and 2 (60 and 62 before), under the 60 s limit; rivertown and the harbour town some 2 s faster. No town changed, byte for byte. See "Faster after 5.5" in `planning/build-log/phase-5.md`.

### 5.8 The wants after a loss

- Picture: `after-a-loss-2.png` in this folder (best; also in `looks/`), made by `after_a_loss.py --picture 2` in this folder. The forced harbour town of seed 2: the sea takes 110 m round the landing in 1400. Left, 1395: the market place, St Peter's and the quay by the water. Right, 1410: the bite outlined in orange; the heart moved 60 m west and a new market place stands beside the hall, opened again in 1405; the travellers' new road, in red, goes round the hall to the street south of the bite. `after-a-loss-1.png` (in `looks/`): seed 1, where no way round was left, and the travellers wore a short road through four houses and a plot just east of the new heart (in red); the market place comes again only in 1440.
- Ported: what `rivertown/losses.py` did after a loss, as wants that are always there. Nothing in the code says "after the sea". A newcomer takes a home only where one can walk out of the town. A yard or a hall that no street leading out reaches gets a way from the households, or is given up. Travellers with no way round go through plots, never through a yard or a wall. A quay is not built on ground lost the same year. The heart and the market place are found again, and the log says so ("The middle of the town moves", "A new market place is laid out"; before, the market was told twice in the same words).
- The old faults `gate`, `emptied`, `rerouted` and `abandoned` have nowhere left to come from: a street through a wall opens a postern (5.2); no street goes back to field if a house, a yard or a hall hangs on it; the travellers never end a road.
- In the forced town, seeds 1 to 3: the rules found a plot with no way out (seed 1) and a quay and houses on lost ground (seed 3) before; now nothing. Seed 1 grows in 42 s instead of 58: the travellers no longer give up every turn. The ordinary towns: rivertown and medina are the same; the harbour town of seed 2 has one household fewer. `compare.py --new`: the kept towns are the same.
- **Taken, to confirm:** of those whose plot the ground took, 30 to 80 % leave and never come back (the old `drown.leave`), drawn for each loss: 34 of 41, 17 of 34 and 7 of 30 in the forced towns. The rest want a home again, as before. It is a number of the culture's households (`Households.gone_for_good`), not of the sea, for whether people stay is the people's.
- **Taken, to confirm:** those who leave for good lower what the times draw, so the curve of arrivals does not fill their places again. The plague's dead are made up over decades; these are not.
- **Taken, to confirm:** when no way round is left, the travellers wear a road through plots and houses at 12 times the cost (the old `travel`), and what lies under it ends. They never go through a yard, a hall or a wall.
- **Taken, to confirm:** a yard or a hall cut off is looked after by the households of the town together, as a house is, not by the body that owns it; with no way to it, it is given up with what stands on it.
- **Taken, to confirm:** a newcomer does not take a free plot or lot from which no street leads out. Before, they took the plot that a household had left for want of a way out.
- **Left undone:** seeds 1 to 8 of the four scenarios, and batch reports beside the old towns (the "done when" of 5.8); only seeds 1 to 3 were grown. A wall that the sea cut still counts as a wall (the old `holds`). A works that the sea cut is reshaped, not ended.
- **Odd:** a second market place draws households from nought again, as the first did. In the forced towns no yard was cut off, so `way_to_yard` is tried only on a world made by hand. The medina is as fast as before: grown alone, before and after in turn, 54.2 and 53.6 s for seeds 1 and 2 against 54.4 and 53.3. In `try` seed 1 took 55 to 60 s; the machine is noisy.

### 5.9b The conqueror

- Picture: `conquest-medina-1.png` in this folder (best; also in `looks/`), made by `conquest.py --picture medina 1` in this folder. Medina seed 1. Top left, 1265: the first wall, closed in 1125, round the town west of the river. Top right, 1270: a conqueror has torn it down; its line is in red, and 42 % of the houses were already outside. Bottom left, 1335: the ruler has built the walls again, 1264 m, round more of the town, outside the old line. Bottom right, 1900: the town has grown over the old line.
- Ported: the old `conquest` and the Maghreb's `rewall`, with the old numbers and words. The context says only that an army is about (`army`, 1 from about 1145 to 1300). The conqueror is an actor of the culture: he tears down a wall that has stood 25 years while the army is about ("The town held out against a siege, and this is its punishment"). Nothing is laid on the line. After 40 years without walls the ruler builds them again, round 94 % of the houses.
- Medina seeds 1 to 8: walls torn down in 4 of 8 new towns (1215 to 1270), against 2 of 8 old ones (in the old, only 4 had walls). Built again in 2 new towns and 1 old. In seed 2 no line will do for 94 % of the houses, so the ruler never builds again. The rules find nothing. Rivertown and the kept towns are the same.
- **Taken, to confirm:** the conqueror is an actor of the culture, there from the first year, and the army a condition of the context. So the viewer says the conquest is the culture's; the old file said the context's.
- **Taken, to confirm:** whether a town holds out (the old odds, one in two) is the conqueror's, as a date that is given, and not the army's. The army is marked on the time line of every medina.
- **Taken, to confirm:** he comes once. Walls built after a conquest are his dynasty's own, so he leaves them. The old event came once because events did.
- **Taken, to confirm:** a wall has stood from when it was closed, not from its first stretch.
- **Proposal:** a speed pass before 5.10. Medina seeds 1 and 2 now take 63 and 67 s alone (were 56 and 54). Each failed try at a second wall costs 0.7 s, in buffering some 470 plots; and an open town cuts twice the dead ends, with more walking to work out.
- **Left undone:** the second wall by the sea (`at_least` 0.6, a sea gate), for `medina_harbour` in 5.10. A wall that the sea cut counts as lost, so no conqueror would come to it.
- **Odd:** the open town of seed 2 ends with 561 households, against 550 with its wall.

### 5b.5 A medina on the oasis

- Picture: `oasis-medina-1.png` in this folder (best), made by `python -m townkit look tests/packs/oasis_town.py --seed 1`. The medina of seed 1 in 1900, 505 households: the walled town round its heart west of the wadi, at the top of one outlet's channel, and a long street east over the wadi through the channels of the other outlet. The houses of crafts (blue) stand by the channels, most of them below the heart. `oasis-medina-1-garden.png`: the same, over the field `garden`: the town is built over the top of the western gardens, and its east street crosses the eastern ones. `oasis-medina-4-close.png`: seed 4 round the heart; tanners' and dyers' courts by the one channel that runs east from the heart.
- What it is: the Maghreb pack and its context as they stand, on the oasis, for the medina's years (800 to 1900). The town rules find nothing in seeds 1 to 8. 263 to 505 households; tanners 8 to 15 and dyers 5 to 10 in each (none before).
- **Taken, to confirm: the field `water` reads every flow.** A channel is too narrow for the map of open water, so the field of every town now takes the nearer of open water and the line of a flow. On a river that line lies in the water, and river towns are the same. So tanners and dyers find the channels by the field they use by a river, and go down them by `flow.below`. The oasis's own `water.drawn` is gone. No culture's word is in the code, and the Maghreb pack does not name the oasis.
- Among the homes where a tanner may live, the tanners rank 0.48 to 0.82 down the water (a half by chance; 0.69 on average); in the river medina 0.57 to 0.75. They stand below the heart along the channels, near the town, not at the far tails: the pack's tanners weigh the walk to the heart far more than `flow.below` (8 against 0.7), on a river too.
- **For you:** the common code takes a flow to be a barrier as well (finding 14): a kasbah stays on the heart's side of every channel. A river is water and a barrier; a channel is water only. Not mended; a kasbah stands in 6 towns of 8.
- **For you:** nobody weighs the gardens or the top of the water (finding 15). Houses cover 0.3 to 3.0 ha of gardens, and when the water weakens the tanners stay where the channel was. That is a culture of the oasis, phase 8.
- What the oasis taught the site contract, mended and not, is in `docs/redesign/1-foundation.md`, section 1.9. The diff of `kernel`, `ground` and `model` for phase 5b is empty.
- **Odd:** the oasis medina takes 48 to 80 s (78.6 s alone for seed 8), over the 60 s limit in five seeds. Its map is 20 % larger than the medina's; the dead end and the lanes cost most, the field `water` 0.7 s. In seeds 3 and 6 there is no market and there are no shops, as before. The dead end sometimes finds the nearest street 10,000 m of going away, likely a wall in the way; not looked into.
- `compare.py --new`: the kept river towns are the same, but for the words of one tanner's cause in rivertown 1 ("Nearness to water", was "to open water"), written again.

### Faster after 5.9b

- **For you:** a speed pass changed no town (nine towns the same, byte for byte) and gained only 0 to 4 s. Medina seed 2 still takes 66 to 69 s, seed 1 58 to 67 s, and the oasis medina 70 and 80 s in seeds 1 and 2: over the 60 s limit. No one place is large; what would help is in `planning/build-log/phase-5.md`, "Faster after 5.9b". Raise the limit, or let a larger change to lanes be done?

### 5.10 The packs whole

- Pictures in this folder, one for each scenario, the best town, made by `python -m townkit look <scenario> --seed N --out ...`:
  - `medina-harbour-5.10-seed4.png` (best of all), and `medina-harbour-5.10-seed4-close.png` round the heart. The harbour medina of seed 4 in 1900, 429 households: the walled town on the slope above the bay, the quay along the water with nobody's plots on it, the suq's market and shops running up from it, the customs house, the arsenal and the funduq of foreigners by the harbour, and the sea gate in the wall by the landing. Fishers and shipwrights live along the shore roads to east and west.
  - `harbour-5.10-seed8.png`. The harbour town of seed 8 in 1750, 361 households: the first quay of 1105 was buried by a new waterfront in 1210, and a second quay came in 1400; the market place and St Michael's just above it, the wall of 1555 round the town on the slope.
  - `medina-5.10-seed1.png` and `rivertown-5.10-seed1.png`: the same towns as before 5.10.
- Ported: the two missing scenarios, `harbour` and `medina_harbour`, from the old files; the Maghreb's forms on a coast (crafts, centre kinds, the customs house, the arsenal, the funduq of foreigners, the quay, the wall and rewall with a sea gate, the founding words, names overseas); the waterfront that moves out, north-west Europe's `reclaim`. How, in "Handover, 5.10" of `planning/build-log/phase-5.md`.
- **Seeds 1 to 8 of each: the town rules find nothing in any of the 32.** Rivertown and the medina are the same files, byte for byte, as before 5.10. `compare.py --new`: the kept towns are the same.
- New (8 towns) against the old with events (8 towns), medians, from the saved files. Road metres are the length of all streets and roads.

  | | rivertown new | old | medina new | old | harbour new | old | harbour medina new | old |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | households | 352 (219–527) | 428 (248–580) | 406 (308–565) | 471 (332–525) | 353 (184–500) | 392 (284–551) | 419 (326–565) | 434 (330–493) |
  | sea merchants | – | – | – | – | 18 | 18 | 14 | 10 |
  | fishers | – | – | – | – | 16 | 16 | 18 | 18 |
  | shipwrights | – | – | – | – | 4 | 4 | 5 | 4 |
  | tanners | 12 | 15 | 12 | 14 | 12 | 14 | 12 | 13 |
  | compounds | 3 | 3 | 9 | 10 | 3 | 3 | 13 | 14 |
  | quays (all that stood) | – | – | – | – | 2 | 2 | 2 | 1 |
  | road, m | 5100 | 8670 | 5300 | 6950 | 5100 | 7460 | 5280 | 6490 |
  | seconds | 20–30 | 16–40 | 41–75 | 50–67 | 24–46 | 23–33 | 54–107 | 58–74 |

  Events in how many towns of 8, new / old. Rivertown: hall 8/8, bridge 8/8, church 8/8, market 6/7, wall 5/4, fire 5/4, plague 4/4. Medina: mosque, funduq and baths 8/8, wall 8/4, bridge 7/8, plague 7/5, suq 6/8, kasbah 6/6, walls down 4/2, earthquake 3/5, new walls 2/1. Harbour: hall, quay and church 8/8, market 6/7, silting 6/4, new front 5/4, fire 5/4, wall 4/3, storm 4/5, plague 4/4, new quay 4/1, land lost 1/1, decline 0/3. Harbour medina: mosque, baths, quay, customs, funduq, arsenal and foreigners 8/8, wall 7/4, plague 7/5, suq 6/8, kasbah 6/6, earthquake 5/5, storm 5/6, walls down 4/2, new walls 3/0, silting 3/4, new quay 3/2, land lost 2/1, decline 0/4. The sea wall has its Bab al-Bahr in all 7 walled harbour medinas.
- Batch pages: `planning/reports/now/<scenario>-new.html` beside `<scenario>.html`, the old with events. `--quiet` is not made again: the new towns now have their events.
- **A market lost to the sea:** never by chance in the 32 (the sea takes ground in 3 towns, before any market stood there). In the forced town of 5.8, seeds 1 to 3, the heart moves 36, 100 and 98 m and a market place is found again; the rules find nothing.
- The count of the code: 1.67 times what it replaced, code only, and 2.06 with the packs, against the whole old generator less what has no counterpart yet, and without the oasis (`code_count.py`, its phase-5 section). By the phase-4 formula, whose list of what was ported is stale, 2.67 and 3.48.
- **Taken, to confirm:** the Maghreb's quay is one aim of the ruler, given about 930 when 40 households live there and no quay serves, and again when the one that served is lost or the landing moves more than 220 m. The old file had a first quay, a `new_landing` and a `rebuilt_quay` of the governor.
- **Taken, to confirm:** north-west Europe's waterfront moves out once (`never_gone(Quay)`: a town whose quay was ever lost or buried does not); the old event's latest year is not ported. It came in 5 of 8 harbour towns, from 1210 to 1635.
- **Taken, to confirm:** those who come by water step onto a street that runs within a few metres of the landing, at its nearer end, so their road joins the others. Before, they began a few metres inland, which behind a quay fell inside a plot.
- **Taken, to confirm:** the way through the sea wall nearest the landing in use is the sea gate if it lies within 60 m of the water (`AlongTheShore.landing`, a guess); a postern there becomes a gate. The old second rule, the next gate within 120 m of the landing, is not ported.
- **Taken, to confirm:** the sea wall keeps the yards within 9 m of the water out, and takes in those beyond; the shape of the line has eleven numbers of `AlongTheShore`, each a guess, after the old shut wall.
- **Proposal:** the old harbour's `decline` (trade falls away when the landing silts or the sea takes the quay; in 3 of 8 old harbours and 4 of 8 old harbour medinas). It needs the times to see access by water, which row 385 keeps from them. It could be a want of the sea merchants to leave, of the culture, when no quay serves. Not ported.
- **Proposal:** a speed pass for the harbour medina before phase 6: 54 to 107 s, two at once, over the limit in seven of eight. In `try`, the shops the waqf would let fail some 1000 times, rooms over streets some 750, dead ends that would cut a plot 37, each a try in vain.
- **Odd:** households are fewer than in the old towns with events by 4 to 18 % (medians), the most in rivertown. Roads are 25 to 40 % shorter, as at the end of phase 4 (fewer lanes).
- **Odd:** in harbour seed 3 the hall comes only in 1395, and in seed 7 there is no market at all. In harbour medina seed 3 there is no suq and no wall is ever raised.
- **Odd:** in the harbour medina of seed 4 the funduq of foreigners and the customs house stand round the market by the quay, so close that their names overlap in the picture.
