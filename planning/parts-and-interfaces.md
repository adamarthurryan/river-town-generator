# How the parts talk to each other

Dec 27, 2026. A design note for sprint 1a. Nothing is built.

## The idea

Site, context and culture never name each other's contents. Each talks to the **town**, through a small set of things every part can do. The town is what they share: the ground, what stands on it, who lives there, and what has happened.

| A part can | Site | Context | Culture |
| --- | --- | --- | --- |
| **Offer** (what others may rely on) | Climate, sea, river, channels, a ford, a landing | Routes, and roughly how safe and how rich the times are | Kinds of building, trades, roles |
| **Tell** (numbers about a place or a date) | Height, slope, flooding, distance to water | Weight of each route, trade volume | What its buildings give off, such as nuisance |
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

So travel distance belongs to the town and nuisance to the culture; neither is the site's. This is close to today's code: `FIELDS`, `emits`, `offers` and `only=` already make three of these four levels. What is missing is the same order for *changes*.

## The worked example: the sea moves

**Today.** `harbour.toml` holds the events, but the code is in `shore.py`. `drown` does everything: it picks the ground, moves the water, closes streets and houses, cuts the wall, finds a new landing and mends the roads. `Town.run` asks every turn whether there is a sea, and `events.py` has a condition, `port_below`, that only a coast can use.

**After.** The site changes itself and reports what changed. The town deals with the result without knowing why.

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

**One catch.** Nature is not quite independent today. `bites` looks for the stretch of shore where the sea would take the *most houses*, at least five, and spares the heart, the market and the hall. That is a storyteller's choice made by the sea. After the split the two halves are apart: the site offers pieces of shore it could take, by how exposed they are; an event may say which offer to take, such as one that costs at least five houses. Keeping the drama is fine. It should be visible in the event, and not hidden in the sea.

## A culture has a core and forms

A culture is not the same everywhere. The river-town people on a coast have fishers, merchants and shipwrights, and their tanners want something else. Today that is written by hand in `harbour.toml`, for one pairing.

- **Core:** what these people do anywhere.
- **Forms:** changes that apply where the land offers something: `[on.sea]`, `[on.channels]`, `[on.dry]`. They are laid over the core, by the same rules as other parts. They are tied to what the land offers, not to a site's name, so a new coast gets them for free.
- **Lands it knows.** A culture lists the offers and climates it has been written for. Another pairing gives a warning, not an error: north-west Europeans at an oasis are odd, but a people out of place can be a good story.
- **Order:** core, then forms, then the scenario's own changes, which should become few.

Climate moves to the site. Today `[country] ground` (green or dry) is in the culture, so the same valley turns dry when Maghrebis live there. What people plant and what they call it stay with the culture.

## Keep it small

- This is a way to declare and check, not a framework. Plain functions and tables will do.
- Add a report or an offer when a second user needs it. The sea is the first user and the oasis the second. Do not design for a third.
- If a part has to know what kind of thing another part is, the line is in the wrong place.
