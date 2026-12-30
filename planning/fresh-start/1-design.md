# A fresh start: the design

Dec 30, 2026. **A proposal, for the user to read. Nothing here is decided or built.** Phase 6 waits until it has been read (row 399).

It is written from the first ideas (`ideas/settlement-generator.md`, `dungeon-generator.md`, `generalizing-the-generator.md`) and from what was learned while building. Past decisions were set aside while it was written. They are checked against it in [2-decisions.md](2-decisions.md).

## In short

- The first idea was: **many people redraw the same maps for centuries, often against each other, and the plan keeps the traces.**
- The maps, the dates and the traces were built, and built well. **"Against each other" was not.** The first loop had five steps. Step 3, "settle conflicts by power, money, law and custom", exists only in patches.
- Two more things follow from that gap. Open ground belongs to nobody, so nobody lays it out, sells it or refuses it. And a town's size comes from a curve, because nothing in the town earns a living.
- So the new design adds three things to the middle of the model: **holdings** (who has the ground), **claims** (who wants it, and how it is settled) and **livings** (why anyone is here).
- It should be tried on one river town, early and small, before anything else is built on it.

## 1. What the first ideas asked for, and what came of it

| The first ideas said | Today |
| --- | --- |
| Everything is dated, has a maker and a cause, and is never erased | **Done**, and the best part of the project |
| Agents score places by fields, and meet only through the maps | **Done** |
| Traffic is the main feedback | **Done** |
| A culture, a site and an era are parts that combine | **Done** |
| Rock, water and coast shape the town | **Mostly done.** Resources that bring a living (salt, ore, mills, quarries) are not |
| Groups propose changes, and conflicts are settled by power, money, law and custom | **In patches.** A church or a craft buys houses, heirs are outbid, a stronghold clears its ring. Otherwise whoever acts first has the ground |
| Buy, take, petition or creep, and the culture says which works | **Not built** as a general rule |
| Lords, bishops, developers; two seeds that fuse into one town | **Not built.** One heart, one people |
| Decline, booms, abandonment | **Partly.** The size is a curve (`common/arrivals.py` says so itself: "This is steering") |
| Someone who sees only the final map can find the oldest part and guess where the wall stood | **Never tried on a person** |
| Moving the river gives a clearly different town | Not measured in the new generator |
| Detail on demand: floor plans, made when someone looks | **Not built** |
| Sections beside plans; in-world maps with an author, wrong in useful ways | **Not built** |
| "What is the game here?" | **Never answered** |

## 2. What building it taught

**To keep:**

1. *Chance belongs to a name.* One change does not shuffle the whole town, so changes can be judged.
2. *A change is done whole or not at all.*
3. *Nature does not choose.* It strikes, and people respond to what is left. No code says "after the sea".
4. *A reason is a measurement*, not a compliment: "length of walk: 58, average 190".
5. *Research changes the design.* The note on medieval towns overturned what we took a centre to be.
6. *Look at the maps.* A tanner on a hill passed every test.

**To do otherwise:**

1. **The hard question was put off.** What a town lives on, and why its great works come, were left to phase 7 of 9. By then six phases would have been balanced around a curve and a list of dates.
2. **The old generator became the goal.** Phases were done when towns were "alike in kind" to the old ones. The old ones were never shown to be right.
3. **Weights hide what was meant.** A tanner is seven numbers. No source gives a weight, so each pack is tuned after the fact.
4. **Breadth came before one good town.** There are four scenarios and three sites. The first of them, the river town, is still the weakest.

### The river town, as evidence

`planning/reviews/phases-4-5/rivertown-5.10-seed1.png` shows the 527 homes of seed 1 in 1750. They stand in single rows along the roads, to the edges of the map, over a kilometre from end to end. The wall holds a fifth of the homes, and much of the ground in it is empty.

Real towns did grow along roads, and their backs did stay open for centuries. So arms alone are not the fault. What the research calls wrong is a main street with free frontage near the market while the arms grow. It names what is missing: plots by the market split within a generation, building in the market place, and whole streets laid out at once by a lord or a council.

All three are things done **by whoever holds the ground, for rent**. The model has no such person. The Maghreb town looks far better, and it is the one whose pack has a rule about who may cut a lane and who lives on it.

*This is a reading of the evidence, not a proof. The trial in section 7 is there to test it.*

## 3. The idea

> **A town is an argument over ground, kept up for centuries. The map is what each side got.**

Everything in the model is one of five things.

| | What it is | Examples |
| --- | --- | --- |
| **Ground** | The land and what nature does to it | Rock, river, flood, silt |
| **Holding** | A piece of ground, who holds it, from whom, and on what terms | The lord's field, a burgage plot, a churchyard, the common street |
| **Living** | A reason to be here that feeds so many households, and can end | Fields, passing trade, a market, a quay, a garrison, serving the others |
| **Group** | People who act as one, with interests, means, and a say over some ground | Households, a lord, the commune, a parish, tanners |
| **The times** | What comes from outside, with the dates of history | Plague, trade, an army, cannon |

Buildings, streets and walls are what groups make on holdings.

### Holdings: the memory of the town

- **All ground is held by somebody from the first year**, if only as a lord's field or a common.
- A holding outlives its buildings, and often its holder. This is why old lines survive: the first ideas say that streets and property lines outlast the houses.
- Splitting, joining, selling, granting and seizing are all changes of holding. Today they are separate mechanisms.
- A street is ground held in common. That is why a household can only creep into it, while a ruler can cut through.

### Livings: why anyone is here

- A living supports a number of households while its cause lasts. The town has **room** while its livings support more than live there.
- The times say how many people outside are looking for a place: **pressure**.
- Room and pressure together replace the curve. The four cases are already worked out in `planning/cause-and-effect.md`.
- Great works follow. A market comes because trade passes and somebody gains from the tolls. A wall comes because there is something to lose, a threat, and somebody to pay.

### Interests, in plain units

A pack says what a group **must** have, and what other wishes are **worth**, in minutes of walk:

> *Tanners must be within 60 m of running water. Being downstream is worth six minutes. They would like to be near the market.*

A person can check that against a source. Nobody can check `"flow.below": 1.2`. This is version A of `docs/redesign/8-intent-packs.md`, and this design takes it over as it stands.

A second unit is needed for what is paid: a year's labour of one household. How the two compare is a guess for each group, stated once.

## 4. One turn

The loop of the first ideas, with step 3 put back.

1. **Outside.** The times set conditions and bring blows. Nature moves the ground. Neither looks at who is hit.
2. **Read.** Every group looks at the same town: walks, traffic, rents, stench, danger.
3. **Propose.** Each group with an interest worth its cost puts forward a claim: this ground, for this, at this worth, by these means. A household claims one plot. A lord may claim a field for a whole street of plots.
4. **Settle.** A claim on ground nobody else wants or holds goes ahead. That is most of them. The rest are settled (below).
5. **Redraw.** Each claim that stands is carried out whole, with its date, maker, cause, what it replaced, **and who lost by it**.
6. **Count.** Livings are counted again. Households come, stay, crowd in or leave.

### Settling a claim

Two questions, in order:

1. **Who has a say here?** The holder, whoever they hold it from, and whoever has power over it.
2. **By which means?**

| Means | Who | How it is settled | What it leaves |
| --- | --- | --- | --- |
| **Buy or rent** | Anyone who can pay | The holder agrees if the price beats what the ground is worth to them | Joined plots, dear streets |
| **Ask** | Anyone | Whoever has the say weighs what they gain | Stalls in the market place, a founded street |
| **Take** | A lord, a commune, an army | Goes ahead if they have the power. The cost is what they pay in goodwill or force | A straight street through a tangle |
| **Creep** | Households | A little each time, unless somebody with a say objects | Narrowed lanes, rooms over alleys |

The culture says which means exist, who has which say, and what custom forbids. **Then the difference between two cultures is mostly one of law**, which is what the first ideas said: whether the street cuts through the houses, or bends around them.

If nobody will give way, the claim fails, and the group tries its next best place. That a street bends round a stubborn abbey needs no code of its own.

## 5. One history, by hand

A check that the parts are enough. Nothing in it was grown, and the years are only for show.

1. **1000.** A ford. The lord holds both banks; the village holds its strips from the lord. Livings: fields for 20 households, and a few who serve travellers.
2. **1120.** Trade passes. The lord would gain tolls, and lays out a market place with 40 plots on the field by the ford. *A field held by one person became a street in one act.* People looking for a place take the plots nearest the market first.
3. **1180.** The plots by the market are worth more halved than whole. Holders split them and let the halves. Traders ask the lord for leave to build in the market place, and he gives it for rent.
4. **1230.** The market shrinks, and the parish church beside it wants a larger yard. It cannot pay the shopkeepers. It buys two poor plots behind instead, so the yard has a crooked corner. *The record says who would not sell.*
5. **1290.** An army is about. The commune wants a wall. The abbey will not have it across its garden, and the commune has no power there. The wall bends.
6. **1349.** Plague. A third die, and pressure falls outside too. Rents fall, back plots are given up, and rich neighbours buy next door.
7. **1500.** Cannon. The wall is worth nothing, and its ground is the commune's. The commune lets it for rent. *Plots on the line of the wall follow its bend round a garden that is long gone.*

Today's model has pieces of this: a church buys plots up to a price, a wall goes round a yard it would cut, plague empties plots. Each is its own rule in its own project. What it cannot do is episode 2 (a field laid out for rent), episode 3 (leave asked and given) or any refusal by a holder. Here all seven come from the same three things: a holder, a claim and a living.

## 6. What it leaves out, for now

- **Floor plans, sections and maps drawn by people in the town.** They were in the first ideas and are still good. Holdings make the last one easier, for a tax map is a map of holdings. They come after one good town.
- **The dungeon.** The five things would serve it, with rock as ground and a gallery as a holding. That is a thought, not a plan.
- **A general space of rooms, caverns and buildings** (version B of `8-intent-packs.md`). It should wait for a second real user.
- **More cultures and sites.**

## 7. The trial

One scenario: **the river town, 1000 to 1500, seeds 1 to 8.** Three livings (fields, passing trade, serving the others) and four groups (households, a lord, the parish, the commune). No curve, and no date for anything people do.

**It has worked if:**

| Test | How it is judged |
| --- | --- |
| Frontage near the market is taken, and split, before the arms grow long | Measured, against Gloucester, Thame and Coventry in the research note |
| Most of the ground inside a wall was built on at some time | Measured |
| With no trade the place stays a village; with trade it does not | Two batches |
| Moving the river gives a clearly different town | Two batches, looked at |
| **Someone who sees only the final map can point to the oldest part and guess where the wall stood** | The user, or better a friend, on five maps, with chance as the control |
| At least one contest can be told from the records of each town | Read, not counted |

**It has failed if** the towns still string out along the roads, or if holdings need so many special rules that they are no simpler than what they replace. Either would be worth knowing before phase 6 and not after phase 9.

Two rules from today still hold. Nothing is tuned towards a story. And the test on a reader is a check, never a number to push up.

### Order, if it is taken up

1. Holdings on the hand-made test world. No town yet.
2. Settling, with buy and ask only.
3. Livings in place of the curve.
4. A lord who lays out streets, and holders who split and let.
5. Look at eight towns. **Stop here and decide.**
6. Then take and creep, the wall and its end, and the wishes in plain units.

## 8. What of today's code would fit

Not decided here. This is only so that the cost can be judged.

| Would fit nearly as it is | Would change | Would go |
| --- | --- | --- |
| The kernel: records, acts, history, chance by name | The turn: propose and settle, in place of first come first served | The curve of arrivals |
| The ground, the sites and what nature does | Actors gain means and a say | Dates given for what people do |
| The geometry: plots, lanes, walls, quays | Plots, streets and yards become kinds of holding | The old generator as the measure |
| `check`, `try`, `look`, `explain`, the town rules, the viewer | Packs: wishes in plain units, and law | |

So this looks like **a new middle for `townkit/`, not a third generator.** That is a judgement from reading. Step 1 of the trial would show whether it holds.

## 9. Questions for you

1. **Is the diagnosis right?** Is the argument over ground what you missed in the towns, or is it something else?
2. **What is this for?** The first ideas asked whether one explores the finished place, reads its maps, or steers its history. That was never answered, and it decides what comes after one good town. *My suggestion: reading a place through its maps. It is the closest to the first ideas, and it needs what is already strong.*
3. **Should the reader's test come back?** Today the rule is that a readable history is welcome but emergent. *My suggestion: yes, as a check with a person, and still never as a target.*
