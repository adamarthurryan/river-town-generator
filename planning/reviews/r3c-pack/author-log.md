# Log of the first pack author

0. SETUP. The worktree was made from origin/main (e249b53): no townkit/, no packs/, no tests/author/hamlet.py.
   Message: `/usr/local/bin/python: No module named townkit`. I looked at `git worktree list` and `git branch -vv`
   (branch heads only) and fast-forwarded my worktree's own branch to 43263a9. No commit made.
1. CHECK, round 1. All three files written from `describe` and hamlet.py before any check. `Nothing is wrong.` pyright `0 errors`.
   Ruff: 4 x `E501 Line too long (1xx > 110)`, mended by shorter text and `ruff format`. Enough to mend at once,
   but `describe` does not name the line length.
2. OPEN QUESTION. The old data has a condition `trade` (to 4.0) and no routes. `describe` says a Route's weight is multiplied by its
   `condition`, but never whether `trade` does anything by name for the other travellers. Written; to be tested by taking it out.
3. OPEN QUESTION. A Dated condition that nothing reads (wall.worth, land_market). `check` says nothing about it. Kept to see.
   `describe` does not say whether condition names may have a dot. No complaint.
4. OPEN QUESTION. guess or source? The culture file of the old generator names no provenance at all (the task says it tells which are
   guesses; only the context file does). A `source(3.2, "scenarios/cultures/northwest-europe.toml")` would dress a guess as a source. Used guess,
   and named the file in the head of the module.
5. OPEN QUESTION. Old `max_houses` is a total; `Growth.most` is "how many MORE there are in the end", on top of `first`. Same numbers used.
6. OPEN QUESTION. The unit of old `distance = -10` is not in the old file; `walk.*` is in hours. hamlet.py also has -10, so taken as the same.
7. SAID TWICE. `material="timber"`, `because=`, `form=FrontHouse()`, and the needs steepness, flood, walk for each TakePlot.
8. NOT SAYABLE, culture: town names (town_a/b), how a big plot splits or two join, lanes, ring street, inside/outside a wall, bidders, nuisance
   and emits, land value (a field made of fields), share/stays/lane/yard of a trade, dyer and smith (sayable, not asked for),
   church, hall, market, wall, fire, bridge, stone and brick by means and by rock, eras of technique, floors, fields round the town, map layers,
   closing texts, `on.sea`. Context: plague (Shock has only Arrivals, though `exposure` is explained as "for a toll"), `marks` of an era.
9. GUESSED FROM. `StripS`/`Strips.width` default has no `(guess)` in describe while hamlet guesses it. Not clear why it differs.
10. TRY, round 1. Answers 2 and 3: "nobody reads the condition 'trade': no route, shock, aim, project or field" (same for land_market and wall.worth).
    Clear and enough, but it could be told without growing a town, so it belongs in `check`, which said "Nothing is wrong."
    "nobody has the craft 'tanner'. Its wants and its sentences are left out below": clear.
11. TRY, round 1. Fallback "Room for one more house along the street" for 329 of 343 homes in seed 1. "Frontage on a busy street",
    "Level ground to build on" never given.
12. EXPLAIN, round 1. The fallback was my gap: "`walk.heart` set it apart most, with a lead of 1.71. `because_of` has no sentence for that.
    So it has the general sentence". Enough to mend at once. I had copied hamlet.py, which also weighs walk.heart without a sentence.
    WORD GUESSED WRONG: I took near.heart as the main pull and walk.heart as its tail. near.heart is 0 beyond a few minutes; half of the land
    has 0. `describe` says "0 far from it" and not how far. The field picture showed it.
13. OPEN QUESTION. `flood` runs from 0 to 2 (front and middle). The old file does not say if its flood ran to 1 or 2, so -1.1 may weigh other than before.
    Seed 3: the first homes stand at flood 2.0 (-1.98) because near.heart (+2.24) and walk.heart (+1.52) win. The heart is on wet ground there.
14. SENTENCE NOT TRUE EVERYWHERE. "There was room here" (copied from the hamlet) is no fact of the shock. "the middle of the town" is said in 1000 of
    12 houses. Changed to "They came to find a living" and "where travellers stop".
15. DROPPED land_market: 0.22 is a rate inside a mechanism of the old generator, not a condition of the times. trade and wall.worth stay, as things
    true of the times, with their two warnings.
16. TRY and LOOK cannot show a craft that nobody takes. To see the tanner I needed a scratch scenario in which all households seek a home as tanners do.
17. CHECK, round 2 (after the sentences): `Nothing is wrong.` All later runs of try, look and explain check too, and were clean.
18. MISTAKE by a misleading message. I gave a full path to a file in the scratch folder. Help says "the name of a file in packs/scenarios/, or a path". Told:
    "the scenario '/tmp/.../author/all_tanners.py' is not known. Known: rivertown. Each is a file in packs/scenarios/
    1 mistake. There may be more: nothing after the last could be looked at. Mend and check again."
    The file exists. Nothing says what kind of path is allowed. Not enough to mend it.
19. TRY, round 2. walk.heart sentence now for 63 to 110 homes. Fallback still 266 of 343 in seed 1: right, as those are far out and have
    nothing true to boast of. But see plot 1019 in seed 1: walk.heart led (+1.31) and was not true (0.10 h); traffic came second (+0.53) at 3.42 of 5,
    which IS true, and yet the general sentence was given. The strongest TRUE reason would tell more.
20. TRIAL OF THE TANNER (scratch scenario, all seek homes as tanners, copied into packs/scenarios for the time being). With the old numbers, tanners settle on a hill
    600 m from the river, seeds 1 and 2: plot 286, `water` 0, `flow.below` 0.80, sentence "Downstream, where the smell and the foul water trouble few".
    WORD GUESSED WRONG: flow.below is "how far down running water", and I read it as a place on the bank. It is 1 on dry hills far off too. Neither
    `check` nor `try` warned. A sum of weights cannot say "must be by water, and then rather downstream". Only the weights could be moved.
21. Seed 3: all of the first homes on ground that floods, with dry ground 100 m on. The heart is there too (`wet` -1.56 lost to passing, away, bluff).
22. "Hides need water" is a law, not a fact of the place. Reworded.
23. In six runs over 14 seeds the traffic and steepness sentences never came: walk.heart always leads. They may come on steeper land or with routes.
24. One run of explain/look made a connection to cdn.jsdelivr.net, which the proxy refused. Nothing failed by it. I did not look into it.
25. After water 5.0: no tanner far from the river in the pictures of seeds 1 and 2 to 1100. The downstream sentence never comes in seeds 1 to 6.
26. After flood -2.0: the hamlet of seed 3 stands on dry land, but the heart stays alone in the wet meadow, 100 m off. Homes and heart weigh floods by
    two names, `flood` (0 to 2) and `wet` (0 or 1); mending one shows the fault in the other.
27. FindHeart `wet` -2.2 to -4.0: the heart of seed 3 moves to dry ground, and the homes with it. Seeds 1, 2 and 4 to 8 keep their heart.
28. Dropped the two sentences that never came in 14 seeds (traffic, steepness). The weights stay.
29. LEFT ODD, not mended: villages are ribbons up to 700 m long, for there are no lanes, so a mature town cannot fill in behind the street;
    houses at the map's edge; no household ever goes without a home or leaves; 1500 rebuildings "on the same plot" and nothing else happens after 1600.
30. WHAT I WOULD CHANGE: (a) `check` names conditions that nobody reads; (b) the sentence goes to the strongest reason that is true;
    (c) a way to say "only if": a least value for one field, for the tanner's water; (d) `describe` gives how far `near.*` and `water` reach in metres,
    and says that flow.below also counts far from the water; (e) `try` can put a craft that nobody has into a town, as my scratch scenario did;
    (f) `describe` says what `trade` does without a route (nothing), and `check` takes a path outside the project, or says that it does not.
