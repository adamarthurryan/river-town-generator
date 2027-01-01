# Cause and effect: towns that can fail

Dec 27, 2026. A note on the concept. It was written beside the old code and still names some of its words.

## The rule

Things happen for their own reasons, and the town lives with the result. Nothing is steered towards a good story or away from a bad end. A town that fails is a history like any other.

- **From outside** (nature, trade, rule): it happens when its own causes say so, whether or not anyone is there to suffer.
- **From inside** (building, moving, leaving): people do it because of the state of the town, not because of the year.

## What happens if the market or the hall is destroyed?

**Today: little.** Since task 11 a market or a hall can be lost with its ground. The market is founded again 10 years later or more, whether trade passes or not. The hall stays lost. The households they drew remain either way. Churches are founded again, because their number is counted against the households.

**After: it depends on why it was there.** Two questions, asked every few years:

1. *Is the reason still there?* Does trade still pass; does a ruler still want this place?
2. *Can someone pay?* The builder, or those who lived by it.

| Reason | Means | What happens |
| --- | --- | --- |
| Yes | Yes | Rebuilt, on the spot if the ground is there, or on the best site now. A market needs only open ground, so it is back soon |
| Yes | No | A gap for years. Those who lived by it begin to leave |
| No | Either | Not rebuilt. The ground is built over, and the town shrinks to what else it lives on |

A market and a hall differ. A market is a habit of meeting, and comes back wherever trade passes, perhaps on another street, which then becomes the busy one. A hall is one ruler's choice: a ruler with a seat elsewhere may let it go, and the town lives on.

## What a town lives on

A town's size is the sum of its livelihoods, in place of a curve:

| Livelihood | Lasts while | Holder |
| --- | --- | --- |
| Fields around it | The land is good | Site |
| Water | It flows | Site |
| Trade by road or sea | The route is busy and the way in is open | Context, and the site's access |
| Market | It stands and trade passes | Culture |
| Seat of rule, shrine, garrison | It stands and is wanted | Culture, context |
| Serving the others | The others do | Town |

- Each supports a number of households. When one falls, its households leave over years, not at once.
- The last row makes failure possible: fewer people support fewer trades, so a loss can feed itself.
- Fields are the floor. Most failed towns end as villages, not as nothing. Some livelihoods, such as trade at an oasis with little water, have hardly any floor.
- `booms` and `slumps` in `Town.run` already add and take households. The change is that each belongs to something that can end.

## Whether there are people to come

What a town lives on is only half of it. The other half is the world outside, which is context:

- **Room** is how many households the livelihoods support.
- **Pressure** is how many people outside are looking for a place.

| | Much pressure | Little pressure |
| --- | --- | --- |
| **Room to spare** | Fills fast; losses are made good within years | Stays half empty, though there is a living to be made. After a plague |
| **No room** | People come anyway: plots split, back yards fill, rents rise, the poor crowd in. A capital | Shrinks quietly |

So the same loss can end differently. A fire in a crowded century is rebuilt at once; the same fire after a plague leaves gaps for good.

What the context sets, each changing over the years:

| Setting | Meaning | Example |
| --- | --- | --- |
| `people.pressure` | How many are looking for a place | Falls for generations after a plague, because the countryside lost people too |
| `trade.volume`, routes | How much trade passes | A closed road |
| `rule.weight` | How much rulers put into towns like this one: officials, garrisons, building | Rome withdraws; a town is made a capital |
| `safety` | Whether people dare to live here, or crowd behind walls | War |

The Roman town shows them together: trade fails, rule withdraws, and few people are looking for a town to live in. No single one need empty it.

A plague is therefore two things: deaths in the town, and lower pressure outside. A capital is a town with a weight of its own: the context says that some towns get one, and when, and the seed says whether this is one.

## Failed towns

Two things are kept apart, which `Reject` used to mix (built):

| | Examples | Do |
| --- | --- | --- |
| **The generator failed** | No dry ground to start on; a lane through open water | Reject, and fix the cause |
| **The town failed** | It ends as 20 houses, or ruins | Keep it, and say how it ended |

- Each town gets a word for its end: growing, steady, shrunken, village, deserted.
- `--reroll` rerolls only the first kind. `--at-least N` is for anyone who wants a big town (built).
- The report counts how each batch ended. That is something to look at, not a target.
- The viewer needs something to show after the end: ruins, lanes going to grass, fields over plots. `past.py` can do most of this.

## Risks

- **Everyone dies, or nobody.** Losses that feed themselves tip easily. The livelihoods' numbers have to be tried on batches of seeds, and will be guesses.
- **Duller towns.** The steering was put there to make good towns. Compare reports before and after. If towns get duller, look for a missing cause and do not put the steering back.
- **No records of how many towns failed** have been looked up. A short research note on deserted and shrunken towns is the first task of sprint 1b.
