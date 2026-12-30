# Sprint 1c: an oasis, the Silk Road, and a caravan city

Dec 27, 2026. Status: planned, nothing built yet. The research is done. Comes after `sprint-1a-cultures-as-parts.md` and `sprint-1b-livelihoods.md`.

## Goal

Prove the new parts with a new place, a new period and a new people.

- An **oasis** site, where water is a budget and the town stands beside its gardens.
- A **Silk Road** context, whose roads open and close over fourteen centuries.
- A **Central Asian** culture whose unit is the quarter.
- Together, a **caravan city** that grows when the roads are busy and shrinks when they are not.
- If there is time: a Saharan ksar, and two peoples in one town at once.

Research: `ideas/research/oasis-caravan-research.md` and `ideas/research/central-asia-research.md`. Each figure below is from one of them unless marked *guess*. Keep that mark in the data files.

## What it needs from sprints 1a and 1b

From 1b: livelihoods, so that the city shrinks when its road closes and an oasis can hold only what its water feeds. A caravanserai closes when nobody comes, by the same rule as any public building. From 1a:

| From 1a | Used for |
| --- | --- |
| Context (6) | The Silk Road |
| People object (3) | Two peoples in one town |
| Roles (5) | Bazaar, citadel |
| `yard_material` (4) | Sheds that are not timber |
| Tradition `islamic-town` (8) | The Central Asian culture |
| Routes (9) | Roads that open and close. Built, but no context has any yet |
| Forms of a culture (8) | What each people does where water comes in channels |
| The site moves its own ground (11) | Gardens that die, sand, a road that closes |
| Tests, small towns, report (1, 2, 10) | Every task here |

The land and gardens of task 1 need only the tests, and can start early with the Maghreb culture. Task 2 needs the site to report its own changes.

## Tasks

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 1 | The oasis site | L | 1a: 1 |
| 2 | Water that weakens, and other events of the site | M | 1; 1a: 11 |
| 3 | The Silk Road context | M | 1a: 6, 9 |
| 4 | The Central Asian culture, from parts that exist | M | 1a: 4, 5, 8 |
| 5 | Quarters | L | 4 |
| 6 | The caravan city scenario | M | 1 to 5 |
| 7 | The Saharan ksar scenario | S | 1, 2 |
| 8 | Two peoples in one town (stretch) | L | 5, 6 |

If time runs short, drop 8, then 7, then the sand and flood in 2.

### 1. The oasis site

A new kind, `Oasis`, in `rivertown/land.py`, and `scenarios/sites/oasis.toml`.

**What a trial showed.** A throwaway `Oasis` (a tilted dry plain with no open water, or with a 24 m pool) was run with today's medina culture on seven seeds, after its river-only needs and its bridge were taken out.

| Finding | What to do |
| --- | --- |
| Six of seven seeds grew whole towns of about 280 to 460 households, with walls, suq and mosques, both with and without a pool. `to_water` and `away` can be infinite without harm | The earlier worry that `Land` assumes open water is mostly settled |
| One seed was rejected: no track passed within 260 m of the water. In the others the heart lay 38 to 234 m from it | **Tracks must come to the water.** On a river the ford draws them. Here, route every pair of places by way of the outlet, as sea trade already goes by way of the landing in `roads.tracks`. Caravans go where the water is |
| Tanners and the map of `downstream` need a river; the medina's bridge needs a ford | Since 1a these are in the culture's form `[on.river]`, so an oasis does not get them. Give the form for channels its own needs; see "Tanners" below |
| About 40 to 60% of the map was wooded | Desert has no woods. Let the site say how much, 0 here |
| Saving and viewing such a town was not tried | Check `export.py` early: it draws water only for sites that offer `river` or `sea` |

**The land.** A plain with a gentle tilt and low ridges, and higher ground on one side. Water comes out at the foot of the higher ground, from one or two outlets (*guess*: qanat lines or springs). Channels run downhill from there. A dry wadi may cross the map.

**The gardens.** They lie below the outlet, down the channels, over an area set by the flow:

- 1 L/s keeps about 1 to 2 ha of palms. One qanat gives about 3 to 15 L/s.
- A map of 1.5 km a side is 225 ha. A flow of 20 to 60 L/s gives 20 to 120 ha of gardens, which fits (*our arithmetic*).
- A town of ten thousand would need a few hundred L/s, far more garden than the map holds. So the gardens go on past the edge, or the town is smaller. Start with the smaller town.

**Two questions about water, kept apart.** `to_water` stays "distance to open water", for banks and flooding. The field `water` (what tanners and dyers want) should mean "water you can draw", so on this site it reads distance to a channel or pool.

**New fields**, offered only by sites with channels:

| Field | Value | Used for |
| --- | --- | --- |
| `garden` | 1 inside, falling off at the edge | Agents avoid building there (*guess*: no source gives this motive) |
| `upstream` | 1 at the outlet, falling along the channels | The rich want the top of the water (documented for Iran) |

**Tanners, and other thirsty trades.** Tanning takes much water, so an oasis should have fewer tanners than a river town. Probably not none: the Tafilalt and Ghadames are remembered as known for leather, but our notes do not cover tanning and this has not been checked.

- Give tanners a smaller `share` in the culture's form for channels, `[on.channels]`, so every oasis gets it.
- They want the *tail* of the channels, where used water runs out: a negative weight on `upstream`, in place of `downstream`. The same goes for dyers, more weakly.
- When the flow falls, the tail dries first, so tanners should be among the first to go. That gives task 2 another link.
- All of this is a *guess* until sourced. Look up tanning at oases before setting the share, and whether hides were tanned there or carried away raw.

**Where the town starts:** at the outlet or on a rise beside the gardens. The heart is then found by the usual rule.

**Size.** The flow sets how many households the fields support (the `fields` livelihood of sprint 1b), and a ceiling on all of them, because everyone drinks. The step from hectares to households is a *guess*: no figure was found.

**What it offers:** `channels`, a dry climate, and ways in for the caravan roads. It reports gardens lost, sand gained and roads closed in the same three reports as the sea (`parts-and-interfaces.md`). If they don't fit, change the reports, not the town.

**Records and viewer.** Channels and gardens are records with dates, so they can shrink. The viewer needs a colour and a layer switch for each.

*Done when* the Maghreb culture on this site grows a compact town beside mostly unbuilt gardens on most seeds, the heart is near the outlet, and the richest plots lie nearer the top of the water than chance.

### 2. Water that weakens, and other events of the site

| Event | How | Basis |
| --- | --- | --- |
| The flow falls | Slowly, over decades. The lowest gardens die first, and the ceiling on households falls with them | El Meghier, Loulan, the Garamantes. The odds are a *guess* |
| Someone digs a new channel | An answer to the first event: some of the flow returns, and gardens grow along a new line | Galleries were extended for a share of the water. That it answers a decline is a *guess* |
| A flash flood | Rare. It runs down the wadi and wrecks the lowest houses. The existing `damage` verb may be enough | Ghardaïa 2008, Shali 1926. No frequency found |
| Sand | Creeps in where gardens are given up | Dunhuang, Mhamid. Speeds are weak |

The first two are one linked story, which is what most of today's events lack.

*Done when* a small oasis whose flow halves loses its lower gardens first and then some of its households.

### 3. The Silk Road context

`contexts/silk-road.toml`, 500 to 1900. Routes: `east` and `west` strong, `north` (the steppe) and `south` (India) minor. **All weights are guesses**; no source splits the trade.

| Years | What happens | Effect |
| --- | --- | --- |
| 500 to 750 | Sogdian trade at its height | East and west busy |
| 755 to 763 on | Tang China withdraws from the west | East falls |
| 819 to 999 | The Samanids | West and north recover |
| 1220 | The Mongol sack | Event: `damage` and `depopulate`; it needs no wall, and a wall does not help |
| about 1250 to 1340 | The Mongol peace | All roads at their busiest |
| 1340s | The roads close, then plague | East falls; event `plague`. Whether plague came by the Silk Road is disputed, so do not say that it did |
| 1370 on | Timur | West recovers; craftsmen arrive (`attract`) |
| 1465 on | The Ming limit trade | East falls |
| 1500 on | The sea route | A long decline |
| 1860s on | Russia takes the towns | Walls come down in some |

- Give each period its pressure and weight of rule as well as its trade: low pressure after 1220 and the 1340s, high rule when Timur makes a town his capital (1370).
- Layers change routes; events change the town. An event may wait for a layer.
- A closed road should lead to something. With roles, a caravanserai can close when trade is low, and its ground be built over. That is the chain to aim for: road closes, inns empty, ground is reused.
- Look for something in each century from 1500 to 1900, the stretch where medinas go quiet.

*Done when* it loads with two different cultures, and the busiest street follows the busiest road of the time.

### 4. The Central Asian culture, from parts that exist

`cultures/transoxiana.toml`, using `islamic-town`. First only what today's mechanisms can do.

| Setting | Value | Basis |
| --- | --- | --- |
| Mosque | 1 to 50 houses | About 220 quarters of 40 to 70 houses |
| Madrasa (new compound) | 1 to 110 | 1848 count, *our arithmetic* |
| Caravanserai | 1 to 290, wants the bazaar | The same. Among the bazaars; at the gates was not found |
| Bath | 1 to 700 | The same |
| Streets | About 3 m or less | Extract only |
| Plots, share of dead ends | From the Maghreb | *Guess*: nothing found |
| Houses | Earth on timber frames | Documented |
| Mosques, madrasas, baths, domes | Fired brick | Documented |
| Citadel | `stronghold`, with `apart` and `enclosed` | Ark of Bukhara |
| Bazaar | `market_street`, then a domed building where it crosses another street | The dome needs a small new verb |

- With 400 houses, a mosque to 50 and a madrasa to 110 give about 8 mosques, 4 madrasas and 2 caravanserais. Check that they fit before tuning.
- Do not write a teahouse into each quarter: Bukhara had none.
- Compare with the Maghreb plot settings now. If much is the same, take out a `courtyard-house` tradition.
- Names need care. Many words in the note are marked unverified; use those marked with a star, and list the rest.

*Done when* the file holds only what differs from its tradition, and every number is traced to the note or marked as a guess.

### 5. Quarters

The best source of stories in the research, and new. In Bukhara a quarter was one street with its lanes, about 50 houses and one mosque. When a rich resident paid for a second mosque, the houses round it slowly became a new quarter, named after it.

A first version, in a new `rivertown/quarters.py`:

- A compound agent with `quarter = true` makes a quarter. Each household belongs to the one whose mosque is nearest **on foot**, not in a straight line. Membership is worked out, not stored, except when it changes.
- **Splitting.** When a quarter passes a size (*guess*: 100 to 150 houses), its richest household may pay for a second mosque inside it. The trigger is the size of *that quarter*, not of the town, which is what `Town.act` counts today.
- **Records.** Each quarter has a name, a founder, and the quarter it split from. The viewer can colour by quarter and show how one became four.
- **Pools.** A small compound founded with a mosque, for one quarter or several, often beside it. On the oasis site it wants a channel. About half the quarters get one (*guess*).
- **Gates** across a quarter's street, now and then: only if simple.
- **Pull.** Households may prefer their own quarter's mosque over the heart. Leave this out at first: everyone walks to one heart, and changing that is a larger step.

*Done when* most quarters hold 30 to 100 houses, some towns show a quarter that split more than once, and the record says who caused it.

### 6. The caravan city scenario

`scenarios/caravan-city.toml`: oasis, `transoxiana`, `silk-road`.

- Founding words, the map size, a citadel on the rise beside the water.
- Growth. Today a town grows along one curve with a middle year (`growth.mid`), and booms and slumps add to it. Fourteen centuries of rise and fall need more: let trade push the goal up and down. Livelihoods (sprint 1b) do this: most of this city lives on passing trade and little on fields. A caravan city that dies when its road closes is a good result.
- A sack may leave few people. `succeed` lets newcomers choose a new centre, so a town that moves, as at Samarkand, may be possible with parts that exist. Try it as a `[[then]]`; leave it out if it needs new code.
- Run the report on 10 seeds, look at the towns, choose one or two for the viewers.
- Watch the time: 280 turns against 220 for a medina. A trial oasis medina took 30 to 70 s with four running at once.

*Done when* it grows on most seeds, a closed road shows as a decline you can see, and the report shows fewer quiet centuries than the medina's.

### 7. The Saharan ksar scenario

`scenarios/saharan-ksar.toml`: the same oasis with the Maghreb culture and a small `trans-saharan` context: opening in the 700s, a peak about 1050 to 1150, Mali and Songhai 1325 to 1591, the blow of 1591, a slow decline. A smaller town, walled, with rooms over the lanes as at Ghadames.

*Done when* it needs no Python, and looks like a different place from the caravan city.

### 8. Two peoples in one town (stretch)

A scenario lists peoples who live **with** the first: `[[with]]`, each a culture, a `share` of newcomers, an optional first year, and `changes`.

- A newcomer belongs to a people, drawn by share, and scores places by that people's needs.
- A new field, `kin`, counts one's own people nearby, so quarters can form without being drawn on the map.
- Each people founds its own compounds, counted against its own households.
- Streets, lanes, plot form, materials and context are shared, and come from the first people.
- Who bought the plot, and from which people, is in the record.

Candidates: a Jewish quarter in Bukhara (from about 1600; the source says Jews were made to live apart, so say so and do not present it as choice), or Indian merchants, who lived in caravanserais and not in quarters. Write about either with care.

*Done when* a second people of 15% has a quarter and a place of worship of its own on most seeds, and with `kin` set to 0 it does not.

## Open decisions

1. Should this map be larger than 1.5 km, to hold gardens? *Suggested: no. Larger maps are slower; try the smaller town first.*
2. Is it one people from 500 to 1900, or Sogdians and then an Islamic town? *Suggested: begin the first version about 800. Little was found about Sogdian streets, and mosques cannot come before the Arab conquest.* The context still covers the whole span.
3. How much of the city lives on trade, and how much on its fields? Settle by looking at the report.

## Left out

- Water shares that households own and trade
- Walls between quarters, and a plot form for each people
- Quarters that people walk to instead of the heart
- Nomads, the slave trade, summer houses in the gardens, modern pumping

## Risks

- **Quarters and the oasis are the two real pieces of new code.** Build each in a small town first.
- **Many numbers are guesses**, and much of the research rests on Wikipedia and search extracts. Keep the marks.
- **A sketch of a real place can misrepresent it.** The towns are invented; the text in the viewer should not claim more than the notes do.
- **The caravan city may look like a medina with other names.** Compare them side by side. If they can't be told apart, quarters and gardens are not doing enough.
