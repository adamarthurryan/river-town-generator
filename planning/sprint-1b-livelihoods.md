# Sprint 1b: what a town lives on

Dec 27, 2026. Status: planned, nothing built yet. Comes after `sprint-1a-cultures-as-parts.md` and before `sprint-1c-caravan-city.md`. The reasoning is in `cause-and-effect.md`.

## Goal

A town grows when it has a living to offer **and** people outside are looking for one. When a livelihood ends, people leave; when something is destroyed, it is rebuilt only if there is still a reason and someone to pay. Some towns fail, and that is a history like any other.

No new culture or site. The five scenarios that exist are the test.

## Where things stand today

- `Town.run` works out a `goal` each turn: `5 + base / (1 + exp(-(t - mid) / width))`, plus `booms`, minus `slumps`. `base` is drawn from `max_houses`, once for each people.
- `attract` adds a boom that never ends. In the river town: hall 35 households, market 80, bridge 70, and 95 when the wall comes down. In the medina: suq 80, kasbah 30, bridge 60.
- `depopulate` and `dwindle` add slumps with a recovery set beforehand.
- A market is made by an event. Events happen once, but what has the role `trade` is founded again by its event, 10 years or more after it was lost (`events.again`). Compounds such as churches are founded again when enough households are without one.
- Compounds never wear out, and every lived-in house that is destroyed is rebuilt.
- Since 1a, task 11: nature does not wait for houses, a town that ends small is kept, and a market, a hall, a quay or part of a wall can be lost. A lost market comes back whether trade passes or not, and what it drew stays. A lost hall or bridge does not come back.

## What it needs from sprint 1a

| From 1a | Used for |
| --- | --- |
| Tests, small towns, report, comparison (1, 2) | Balance can only be judged on batches |
| People object, roles (3, 5) | A livelihood belongs to a feature, whatever it is called |
| Context (6, 7) | Trade and rule come from outside |
| The site moves its own ground (11) | A market or hall can be lost, and access can change |

Routes (1a: 9) help but are not needed: without them, all trade shares `trade.volume`.

## Tasks

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 1 | Research note: towns that shrank or were given up | M | |
| 2 | Livelihoods in place of the growth curve | L | 1 |
| 3 | People leave when a livelihood ends | M | 2 |
| 4 | Rebuild, move or give up | L | 2 |
| 5 | Upkeep of public buildings | M | 4 |
| 6 | Disasters by cause | M | 4 |
| 7 | How a town ends, in the record and the viewer | M | 3 |
| 8 | Balance, on batches of seeds | M | 2 to 7 |

If time runs short, drop 5, then the repeated disasters in 6. Tasks 2 to 4 are the core.

### 1. Research note

`ideas/research/failed-towns-research.md`, marked like the others. Short: enough to set numbers and avoid invented history.

- What share of new towns failed or stayed villages, in north-west Europe above all, and why
- After a fire, storm or sack: how fast houses, markets and public buildings came back, and who paid
- After plague: how many plots stayed empty, for how long, and how far people leaving the country refilled the towns
- Capitals: how they grew while others shrank, and what happened when the court left
- Ports that lost their harbour: did they empty or shrink?
- Medinas and Roman towns that shrank inside their walls
- What became of the ground

*Done when* each question has an answer with a source, or is marked not found.

### 2. Livelihoods in place of the growth curve

A **livelihood** supports a number of households while its conditions hold. Their sum is the town's **room**. How fast that room fills, or whether people come beyond it, depends on the **pressure** of people outside, which is context (`cause-and-effect.md`).

| Livelihood | Households it supports | Depends on | Declared by |
| --- | --- | --- | --- |
| Fields | A number for the land | Good ground on the map; at an oasis, the flow of water | Site |
| Passing trade | A number times the trade | Traffic through the town, access by ford, road or sea | Context |
| Market | As today's boom, times the trade | The market stands, and trade passes | Culture |
| Seat of rule | As today's boom, times the weight of rule | The hall stands, and a ruler wants it | Culture; the weight from context |
| Serving the others | A share of the rest | The rest | Town |

- Data: a table on whatever makes it, such as `supports = { houses = 80, by = "trade" }` on the market event. It replaces `attract`.
- **Pressure sets the pace.** The number who arrive each turn is the room left, times `people.pressure`. `[growth]` loses its middle year, so a culture can move to another period.
- **Beyond the room.** Under high pressure more come than the town supports. They take the poorest places, and plots split sooner. Today's `press` (households against the town's size) already drives splitting and yards, and can carry this.
- **The context's settings:** `people.pressure`, `trade.volume`, `rule.weight` and `safety`, 1 by default, changed by layers as trade is now. Start with pressure, trade and rule; add safety only if a scenario needs it.
- **A capital** is a layer or event of the context with `odds`, which raises `rule.weight` and pressure for as long as it lasts. Losing that rank is an event too.
- **Luck stays.** Two towns with the same livelihoods should still differ. Draw a multiplier per livelihood from the seed and its id.
- **Start by matching.** First choose numbers that give roughly today's sizes when nothing goes wrong. Only then let livelihoods end.
- The town's records say what it lived on, and the viewer shows it by year.

*Done when* no scenario uses `[growth] mid` or `attract`, and undisturbed towns come out about as large as before, over ten seeds of each scenario.

### 3. People leave when a livelihood ends

- When the goal falls below the number of households, some leave each turn, at a rate (*guess*: over 20 to 60 years). Those who go first are the ones who lived by what was lost: shopkeepers by the market, fishers by the shore, then the poor.
- Empty plots use what `depopulate` already has: houses fall, neighbours buy, ground goes back to field.
- A small new event, or a new livelihood, can turn it round. A town with room to spare and cheap plots may even draw a new trade (*guess*).
- `depopulate` keeps deaths, and loses its recovery time and its lasting share. After a plague the livelihoods are still there, so there is room; but the plague's layer in the context also lowers `people.pressure`, for a century or more (*guess*), so the town may stay half empty.
- `dwindle` goes. The Roman town empties because trade, rule and pressure all fall in its context. This is the hardest case: the hand-over needs the town to be nearly empty. If it does not always empty, let `succeed` ask how many are left, which it can already do.

*Done when* the same small town, after the same loss, recovers under high pressure and does not under low; one that loses its market and its trade shrinks, one that loses only its market comes back, and the Roman grid still hands over on most seeds.

### 4. Rebuild, move or give up

When something is destroyed, its owner decides. The number of people looking for a place counts here too: with many, somebody will take over a burnt plot its owner gives up. Checked every few years:

| Reason still there? | Can pay? | Result |
| --- | --- | --- |
| Yes | Yes | Rebuilt here, or on the best site now |
| Yes | No | A gap; asked again later |
| No | Either | Given up; the ground is free |

- **Houses:** the household's `means` decide. The poor may sell to a neighbour or leave. Today all rebuild.
- **Markets:** any open ground will do, so a market is back within years. It may come back on another street, which then becomes the busy one.
- **Halls:** one ruler's choice, with a chance that they prefer a seat elsewhere (*guess*).
- **Churches and mosques:** those who used them pay, so they return if enough households remain.
- **Walls:** mended only if walls are still worth having (`wall.worth`, 1a).
- **How it is written:** a rule on the thing in data (`rebuilt = { by = "users", odds = ... }`), and one piece of code for all of them. Events that founded a thing become something that can be done again.
- The record says who decided and why: "Not rebuilt: the road goes round by the new bridge."

*Done when* in small towns a market destroyed with trade passing returns, one without trade does not, and each case is in the record with its reason.

### 5. Upkeep of public buildings

A public building needs its users. If they fall below a share of what it was founded for, it is neglected, then closed, and may be put to another use before it falls. Two parishes may join. Roofs and floors need renewal even in good times: log it only when someone changes the building.

*Done when* a shrunken town has fewer churches than it had, and one of them became something else.

### 6. Disasters by cause

- **Any building can be hit.** `damage` looks at compounds, market, hall and wall as well as houses, by what they are made of and where they stand.
- **Chance, not thresholds.** `houses = 100` on `fire` becomes a chance that rises with how crowded the town is and how much of it is timber. The same for plague, with crowding and trade.
- **Nature may repeat.** An event can say `again = 80`, the fewest years before it may come back. Try fire, storm and earthquake.
- **Two at once.** Let natural events happen in the same turn as others. Keep one *decision* a turn for people.

*Done when* some towns burn twice, some timber churches burn, and a brick or stone town burns less often than a timber one.

### 7. How a town ends

- A word for each town: growing, steady, shrunken, village, deserted. Worked out from the number of households over time.
- The closing question fits it: "This town was given up about 1480. What did it live on?"
- **After the end.** Ruins, lanes under grass, fields over plots. `past.py` does this for the Roman grid; make it work without a next people. The run goes on to the last year, cheaply, because nobody is there.
- One or two failed towns join the viewer.

*Done when* a deserted town opens in the viewer and still has something to read.

### 8. Balance, on batches of seeds

Numbers here feed on each other, so tune last, with everything in place.

- Run 20 seeds of each scenario and put them in the report beside one from before the sprint.
- Change only the context, with the same seeds, and see that towns end differently.
- Look for: every kind of end somewhere; towns that recover as well as towns that don't; more events that follow from others; fewer quiet centuries in the medina.
- The research gives a rough idea of how many should fail. It is a check on sense, not a target to hit.
- If towns got duller, look for a missing cause. Do not put the steering back.

*Done when* a person has looked at all five reports and says the towns are better.

## Tests that stay

- A livelihood counts only while its conditions hold
- With no pressure from outside, an empty town does not fill
- A town that loses everything but its fields ends no smaller than the fields support, and no larger than a village
- Nothing destroyed is rebuilt without a reason in the record
- Sense, against chance (1a: 10) still passes
- The rules hold in shrunken and deserted towns too

## Open decisions

1. Should viewer towns be chosen again? Most will change a great deal. *Suggested: yes, at the end, with one or two failures among them.*
2. How should means work for a town as a whole? *Suggested: not at all in this sprint. Use the users' number and means, and no town purse.*
3. Should trade pick between this town and its neighbours? *Suggested: no. Regional maps are out of scope; the context says how much trade comes.*

## Left out

- A town purse, taxes and debts
- Neighbouring towns that compete, or take in those who leave
- Named families who rise and fall (`ideas/backlog.md`)
- Harm people do to the land without meaning to

## Risks

- **Everyone dies, or nobody.** Losses that feed themselves tip easily. Match today's sizes first, then switch on one kind of loss at a time.
- **The Roman hand-over** relies on a planned emptying. Try it early in task 3, not last.
- **Judging takes longer than running.** A batch of 30 towns took about five minutes on four processors, but someone has to look at them.
- **Hard to explain.** If a reader can't see why a town shrank, the record needs a better reason, not the model a new rule.
