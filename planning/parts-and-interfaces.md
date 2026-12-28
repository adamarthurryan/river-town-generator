# How the parts talk to each other

Dec 27, 2026. A design note for sprint 1a. Built: contexts, events that ask about the town, cultures with forms and traditions (tasks 6 to 8), trade routes (task 9), all three reports, ground gained, ground lost and access changed, and nature that does not choose (task 11). Not built: channels, how many people are looking for a place, the weight of rule and safety (sprints 1b and 1c), and any site that changes a ford or a road. How to write the files is in `docs/scenario-format.md`.

## The idea

Site, context and culture never name each other's contents. Each talks to the **town**, through a small set of things every part can do. The town is what they share: the ground, what stands on it, who lives there, and what has happened.

| A part can | Site | Context | Culture |
| --- | --- | --- | --- |
| **Offer** (what others may rely on) | Climate, sea, river, channels, a ford, a landing | Routes, and roughly how safe and how rich the times are | Kinds of building, trades, roles |
| **Tell** (numbers about a place or a date) | Height, slope, flooding, distance to water | Weight of each route, trade volume, how many people are looking for a place, the weight of rule | What its buildings give off, such as nuisance |
| **Do** (change the town) | Take ground, give ground, flood it, make access better or worse | Bring or take people, trade and danger | Build, clear, enclose, settle, leave |
| **Answer** (conditions on the town) | "There is a quay to strand" | "The walls stand" | "We lost our walls"; "ships no longer reach us" |

An answer asks about the **state of the town**, never for an event in another file by name. So nothing can be missing when parts are combined in a new way.

## What is always there, and what is special

| Level | What | Examples |
| --- | --- | --- |
| **Always there** | Every site has it; code may ask without checking | Height, slope, flooding, walking cost, distance to water (which may be infinite), rock, climate, ways in from outside |
| **Worked out by the town** | The same everywhere, from the site and what people built | Walking distance to the heart, traffic, density, land value |
| **Given off** | By whatever a culture's agents have built | Nuisance, sanctity |
| **Offered** | Only some sites have it; anything that uses it says so, and is refused elsewhere | Sea and landing, river and ford, channels |

So travel distance belongs to the town and nuisance to the culture; neither is the site's. In the code these are `FIELDS`, `emits`, `offers` and `only=`. The same order for *changes* came with task 11, below.

## The worked example: the sea moves

**Before task 11.** `harbour.toml` held the events, but the code was in `shore.py`. `drown` did everything: it picked the ground, moved the water, closed streets and houses, cut the wall, found a new landing and mended the roads. `Town.run` asked every turn whether there was a sea, and `events.py` had a condition, `port_below`, that only a coast could use.

**Now.** The site changes itself and reports what changed. The town deals with the result without knowing why.

| Report | What it holds | What the town does |
| --- | --- | --- |
| Ground lost | The area, and the words for why | Closes what stood there, cuts the wall, rejoins streets, rehouses or loses people |
| Ground gained | The area, and when it will be dry | Lets it be settled once dry |
| Access changed | Which way in, and how good it is, 0 to 1 | Traffic by that way rises or falls |

The town needs more than "the terrain changed", for two reasons:

- **Access.** A harbour that silts up destroys nothing. It matters because ships can't come. The same report covers a ford that shifts, a pass blocked by snow, or a road into the desert that sand has closed.
- **The story.** The record must say "taken by the sea". The site sends the words; the town copies them and does not act on them.

The payoff is reuse. A river that shifts its course, a landslide or sand over an oasis garden would need only the site's half.

## Who moves the ground

| Cause | Part | Example |
| --- | --- | --- |
| Nature, whatever people do | Site | Silting, storms, a spring that weakens, an earthquake |
| People, on purpose | Culture asks, site answers | A quay with ground filled in behind it; a new channel. The site says whether it can be done, and changes itself |
| People, without meaning to | Site answers the state of the town | Woods are cut, so the bay silts faster. Not modelled |

**Nature does not choose its victims.** Before task 11 it did: the sea looked for the stretch of shore with the *most houses*, and spared the heart, the market and the hall. Now the land draws a stretch by its own state, how open and how low it is, and reports it lost. What the town then does about a lost market is in `cause-and-effect.md`.

## A culture has a core and forms

A culture is not the same everywhere. The river-town people on a coast have fishers, merchants and shipwrights, and their tanners want something else. Before task 8 that was written by hand in `harbour.toml`, for one pairing.

- **Core:** what these people do anywhere.
- **Forms:** changes that apply where the land offers something: `[on.sea]`, `[on.channels]`, `[on.dry]`. They are laid over the core, by the same rules as other parts. They are tied to what the land offers, not to a site's name, so a new coast gets them for free.
- **Lands it knows.** A culture lists the offers and climates it has been written for. Another pairing gives a warning, not an error: north-west Europeans at an oasis are odd, but a people out of place can be a good story.
- **Order:** traditions, core, forms, then the scenario's own changes, which are few now.

Climate is the site's (`[site] climate`). It was in the culture, so the same valley turned dry when Maghrebis lived there. What people plant and what they call it stay with the culture.

## Keep it small

- This is a way to declare and check, not a framework. Plain functions and tables will do.
- Add a report or an offer when a second user needs it. The sea is the first user and the oasis the second. Do not design for a third.
- If a part has to know what kind of thing another part is, the line is in the wrong place.
