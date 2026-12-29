# The Maghreb pack: the log of the second author

Dec 29, 2026. Task 4.9b, by the author who may read the code. Brief: `maghreb-brief.md`.

## What was written

- `packs/cultures/maghreb/__init__.py`: the culture. Courtyard houses of earth, stone and brick; the household
  with its lean, its dead ends (`dead_ends.py`, as it was) and three crafts (tanner, dyer, blacksmith); the
  commune, which cuts lanes through, widens streets and gives up streets nobody uses; land value; names,
  farmland and the words of the founding.
- `packs/traditions/islamic_town.py`: the congregational mosque, neighbourhood mosques, bathhouses and funduqs,
  each founded by a body (`townspeople`, `quarter`, `endowment`). Three kinds of centre of its own
  (`centre.friday`, `centre.baths`, `centre.inn`) and four emissions (`congregation`, `sanctity`, `bathing`,
  `lodging`). The culture gives what is of its region: how many each serves, the bearing of mosques, the names.
- `packs/contexts/medieval_maghreb.py`: trade (to 2.4 from 950 to 1300), the pull of earth, stone and brick,
  floors, rooms over lanes, the merge rate, growth.
- `packs/scenarios/medina.py`: the dry valley, 1100 by 800 m in cells of 4 m, 800 to 1900.
- `townkit/common/cut_lane.py`: `compare` keeps what it found for each home and lane, not only the last one.
  Why: below, round 1 of `try`.

Left out, as the brief says: the suq and its five shop trades, the kasbah, the walls, the bridge, the plague,
the conquest, the earthquake, the harbour. So `inside_wall` and `outside_wall` of the household, and `weak` and
`after_loss` of earth, are not here either.

**A note on fairness.** My first `try` wrote to a file in the scratchpad that the two authors share. Another
run wrote into the same file, and I saw some lines of a town of the other author (sentence keys such as
`commune.gardens` and `quarter.daily_prayer`) before I noticed. I took nothing from it, and moved my files to
a folder of my own. The words of my `BackToField` were written after that ("went back to the groves"); I chose
them so as not to copy what I had seen.

## What was unclear in `describe` or the example, and what did I guess?

- **How a tradition gets the numbers of its region.** `describe` says a tradition is `add_to(c, site)`. The old
  tradition left `serves`, `facing`, `sway` and the names to the culture. I gave `add_to` keyword arguments for
  them. Nothing says whether that is the intended shape.
- **Where what builders learn belongs.** The old Maghreb had the pulls of materials, floors, the cover rate and
  growth in the culture. North-west Europe moved them to its context in 4.4. I did the same.
- **How an old chance becomes a patience.** `describe` says nothing of it. The handover of 4.3b does: patience
  is 5 / (chance x serves) years. I used it for all four compounds.
- **"One for the whole town."** The old great mosque had `serves = 100000`. Here that needs `serves` 100000,
  a `reach` beyond the map (5000 m) and a patience of 0.0125 years, to keep the old chance of 0.004 a household
  in a turn. All three numbers look odd. A first-time reader would not find them.
- **A centre of one's own.** The great mosque must not count as served by a neighbourhood mosque, so it needs a
  kind of its own. `describe` lists five kinds "for `Errand(to=...)`", and does not say that a pack may make
  one, nor that `centre_of` and `unserved` use them. `CentreKind` is in the vocabulary, and the docstring of
  `common/centres.py` says a pack may declare kinds. I made three.
- **Who counts as served by the great mosque.** The research counts "one place of prayer to 114 houses", the
  great mosque among them. So the great mosque is also `FAITH`, and serves the quarter round it. The old
  counted only neighbourhood mosques against `serves`. A guess, and a small change.
- **The suq.** The brief leaves it to phase 5. The handover of 4.7 proposed `at_least(households, 60) &
  none_stands(Market)`, but `none_stands` and `Market` are not in the vocabulary. So I left out the shop trades
  too: without a suq nobody would rent from them.

## Which word meant something else than I took it for? What showed it?

- **`guess(...)`** is not a number. It is a marked value that a parameter unpacks. Multiplying two failed:
  `packs/traditions/islamic_town.py:84: TypeError: unsupported operand type(s) for *: 'float' and 'Marked'`.
  `check` showed it on the first run.
- **The ruler of the old lanes.** The old generator cut all lanes behind the streets by one rule, and wrote
  "ruler" as the maker of one in four. North-west Europe has a ruler with a want of his own beside the
  commune. I first copied that, then read `rivertown/town.py` (line 769) and took the ruler out. It changed
  little: the commune cut as many more lanes (17 + 6 before, 22 after, in seed 1).
- **The maker of a dead end.** The record names the actor's title, so a dead end is made by "household", where
  the old file said "the households on it". The maker cannot be worded for one project.
- **`Growth.most`** is how many come on top of `first`, so seed 1 ends with 395 households and not 390.

## What could not be said, and what did I do instead?

- **Arithmetic across packs.** The tradition cannot work out a patience from the culture's `serves`, for both
  are marked. The tradition now holds the patiences as guesses (36, 32 and 33 years), with the sum in a
  comment, worked out for the Maghreb's `serves`. A culture that serves otherwise gets the same patience, which
  then means: so long when a whole centre's worth of households is unserved.
- **A field that only some cultures have.** The old great mosque and funduq kept away from quiet lanes by
  `privacy`, which is the Maghreb's own field. The tradition weighs it only if the culture has it:
  `any(field.name == "privacy" for field in c.fields)`. It works, but the tradition reads the culture.
- **A word for the land.** The old river form said "A dry spot near the crossing" for a home. `HOME` is made
  at the top of the file, because the dead end and the lane are made of it, so a word that depends on the site
  would mean making all three inside `culture(site)`. Left out; the sentence is never given anyway.
- **Dead ends tried three times a turn.** The old newcomers tried up to three. A want acts once a turn here
  (handover of 4.8). A cause could say `Lack(times=...)`, but `few_free_places` does not, and the count of
  seekers is not in `making`. Not mended: the towns have fewer homes on dead ends than the old (below).

## Which messages were enough to mend a fault at once, and which were not?

- Enough: `ruff`'s `E501 Line too long (111 > 110)` and `I001 Import block is un-sorted`.
- Enough for me, not for a blind author: `packs/traditions/islamic_town.py:84: TypeError: unsupported operand
  type(s) for *: 'float' and 'Marked'`. It names the line, but `Marked` is nowhere in `describe`.
- Not enough: `try` said `household.dead_end, given up: the dead end would cut into a plot` 99 to 165 times a
  town. It says what, not why the next place was not taken instead (it is: the loop tries the next option),
  nor how many turns ended without a dead end.
- Not a message at all: `describe` lists the packs by the first line of each file. `packs/cultures/maghreb` is
  a package, and its `__init__.py` is not listed, so the culture is missing from "The packs there are". And
  the list counts against the word limit of `describe` (`tests/author/test_describe.py`, under 7500): with my
  three packs it came to 7526. I cut their first lines to short sentences, and it is 7498. The next pack will
  pass the limit whatever it says.

## What did I say twice?

- The plot form: to the culture's houses, to the dead end and lane (through `HOME`), and to `add_to`, for the
  compounds.
- Each era that set two numbers in the old data is written twice, once in each condition: brick (the pulls of
  earth and brick) and the floors (floors and the cover rate).
- `cuts="Cut back for a new lane"` on both the dead end and the lane.
- The material of the compounds is a name, `"brick"`, while houses are given the `Material` itself.

## How many rounds of `check` and of `try`, and what changed after each?

`check`: four runs. The first stopped at the `Marked` sum. Then clean, and clean after each change.

`try`: three rounds.

1. Seed 1 only. Sensible, but 65.5 s to grow, over the limit of 60. A profile showed 29 s in
   `cut_lane.compare`: the households' dead end and the commune's lane share one home, with two lanes, and the
   crafts' own lanes are two more. `compare` kept only the last answer, so each threw out the other's. **The
   change to `common/`:** it keeps one for each home and lane, at most eight. The town is the same byte for
   byte. Any people with more than one kind of lane needs it: the Maghreb has four, north-west Europe three.
2. Seeds 1 to 3: 56.7, 52.8 and 38.1 s. The town rules found nothing. Homes on a dead end 39% in seed 1, against
   67 to 72% in the old towns without events. I took the ruler out (above).
3. Seeds 1 to 3 again: 56.6, 52.5 and 38.7 s, nothing found by the rules. Dead ends did not gain: the commune
   cut the lanes the ruler had cut. Left so.

What `look` and `explain` showed: a compact town on one bank, with the congregational mosque, funduqs and a
bath along the street by the river, and neighbourhood mosques further in. Land is dearest by the great mosque
(`congregation` 0.5 in land value) and cheapest at the crossing, where the crafts work. The row of blue houses
on the far bank of seed 1 are smiths: `explain` says `traffic` set them apart (3.16 against 2.44 on average),
"mules pass here to be shod". Tanners and dyers stand on the flood plain: the old data gave them no weight for
flood, and I kept it. The houses stand looser than in the old towns, for the old plots took in more ground
each time they were rebuilt, which 4.8 did not port.

## What would I change first?

1. Let a tradition be given numbers by the culture and still mark them: arithmetic on `guess`, or a tradition
   that is handed a patience. Today the sum moves into a comment.
2. Dead ends as many as the old: a cause that says how many dead ends are wanted in a turn (`Lack.times`), up
   to three, as the old newcomers tried.
3. `describe`: list a package's `__init__.py`, and count the packs apart from the word limit of the vocabulary.

## The towns, seeds 1 to 3, at 1900

New: `try medina --seeds 1-3`, and the saved files measured at 1900. Old: `scenarios/medina.toml`, grown by
`rivertown/` with its events (as in `web/`), and without them. Homes are standing plots with a house; crafts
are tanners / dyers / smiths.

| Seed | Homes | On a dead end | Crafts | Seconds | Rules |
| --- | --- | --- | --- | --- | --- |
| 1 | 395 | 36% (42 dead ends) | 12 / 8 / 8 | 56.6 | nothing |
| 2 | 381 | 44% (45) | 11 / 8 / 8 | 52.5 | nothing |
| 3 | 248 | 46% (32) | 7 / 5 / 5 | 38.7 | nothing |
| old 1, no events | 351 | 67% (56) | 11 / 7 / 7 | 49.3 | nothing |
| old 2, no events | 359 | 72% (56) | 11 / 7 / 7 | 49.7 | nothing |
| old 3, no events | 346 | 72% (59) | 10 / 7 / 7 | 44.4 | nothing |
| old 1, with events | 524 | 52% (71) | 16 / 10 / 10 | 86.2 | nothing |
| old 2, with events | 499 | 68% (87) | 15 / 10 / 10 | 87.8 | a road through the wall without a gate |
| old 3, with events | 509 | 57% (67) | 15 / 10 / 10 | 79.1 | nothing |

Alike in kind: houses of brick / earth / stone at 1900 69/18/14, 70/18/13, 77/16/6 (old without events about
75/18/7); floors 1/2/3 about 50/32/18% (old 48/33/19%); 6 to 9 compounds, the congregational mosque from 835 to
915 (old 840 to 880); half the homes within 115 to 159 m of the heart (old 135 to 166 m); 16 to 47 rooms over
lanes (old 30 to 35). The research's own table has 46% of homes on a dead end, for the medinas of Dec 2026; the
old generator gives more now. The share here is at the low end, for the reason under "could not be said".
