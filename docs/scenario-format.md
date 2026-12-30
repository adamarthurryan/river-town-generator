# The scenario format

This guide is for whoever writes a new culture, context, site or scenario. It needs no Python. How the generator works inside is in [how-the-old-generator-works.md](how-the-old-generator-works.md). This guide and that one go with the old generator in phase 9; the new generator is in [how-it-works.md](how-it-works.md).

The files are [TOML](https://toml.io). Lengths are in metres, times in years, and a *turn* is one step of the clock, five years in all scenarios so far.

1. [How a scenario is put together](#1-how-a-scenario-is-put-together)
2. [A small culture, complete](#2-a-small-culture-complete)
3. [Every table and key](#3-every-table-and-key)
4. [Words and settings](#4-words-and-settings)
5. [Fields: what an agent can read about a place](#5-fields-what-an-agent-can-read-about-a-place)
6. [Events](#6-events)
7. [Roles](#7-roles)
8. [Forms of plot](#8-forms-of-plot)
9. [Checks that will stop you](#9-checks-that-will-stop-you)

`tests/test_guide.py` compares the tables here with what the loader knows. If you add a key, a verb or a word to the code, add it here.

---

## 1. How a scenario is put together

A **scenario** is a file in `scenarios/`. It names three parts, and lays its own changes on top.

- A **site** is the land, and what nature does. It holds no people.
- A **culture** is a people: how they build, what they want, what they call things.
- A **context** is the first and last year, and what comes from outside whoever lives there: trade, rule, war, plague.

Not sure where something goes? Ask three questions.

1. Would it happen to another people in the same place and time? Then it is context, or site if nature does it.
2. Does it depend on how these people build, or on what they want? Then it is culture.
3. Would two cultures write it the same way? Then it can be a **tradition**, a file that several cultures use.

What is about one town alone goes in the scenario: the map size, the name, and dates that belong to this pair of land and people.

### What each file may hold

Anything else is refused by name.

| File | In | May hold |
| --- | --- | --- |
| scenario | `scenarios/` | Any table, except `culture`, `tradition`, `uses` and `on`. Only a scenario can have `parts`, `map`, `name`, `people` and `then` |
| site | `scenarios/sites/` | `site`, `rock`, `traffic`, `layers`, `events` |
| context | `scenarios/contexts/` | `context`, `time`, `layers`, `events`, `routes` |
| culture | `scenarios/cultures/` | `culture`, `uses`, `on`, `closing`, `growth`, `plots`, `streets`, `lanes`, `agents`, `land_value`, `maps`, `settings`, `layers`, `traffic`, `materials`, `country`, `texts`, `names`, `events` |
| tradition | `scenarios/traditions/` | `tradition`, `closing`, `growth`, `plots`, `streets`, `lanes`, `agents`, `land_value`, `maps`, `settings`, `layers`, `traffic`, `materials`, `country`, `texts`, `names`, `events` |
| form | a culture, as `[on.<land>]` | `uses`, `closing`, `growth`, `plots`, `streets`, `lanes`, `agents`, `land_value`, `maps`, `settings`, `layers`, `traffic`, `materials`, `country`, `texts`, `names`, `events` |

A part need not be complete. Only the whole is checked for what is missing. A context may be left out if the scenario has a `[time]` of its own. A scenario without `[parts]` must hold everything itself.

### What wins over what

Later ones go over earlier ones:

1. the traditions a culture `uses`
2. the culture itself, its **core**
3. for each form that applies: the traditions that form uses, then the form
4. the site
5. the context
6. the scenario

When one is laid over another:

- **Tables** combine key by key. A table changes only the keys it names.
- **Any other value**, and any plain list, takes the place of the old one. A list is never added to. So `buildings`, `do`, `roles`, a list of names and the whole list of `[[maps]]` are replaced whole.
- **Events, layers and routes** combine one by one, by `id`. An `id` that is there already is changed. A new `id` is added at the end, or in front of the one named in `before`.
- **A new agent** may have `before` too, with the name of another agent.

**Overlaps.** The site, the culture and the context may not set the same thing. Neither may two traditions, nor two forms that both apply. Two parts may share a table if they set different keys in it: `[traffic]` has one key from the site and one from the culture. A culture may change any detail of a tradition it uses, a form any detail of the core, and a scenario anything.

**Whose it is.** The loader notes which part each event and layer came from. One that the scenario only changes stays with its own part. One that it adds is the scenario's, but a route is always the context's. What a tradition or a form holds counts as the culture's.

**Naming each other.** An event may name another event or layer (`after`, `layer`) only if both come from the same part. Across parts, it asks about the state of the town ([conditions](#conditions-that-ask-about-the-town)). So any culture can be put on any site in any context.

### Forms: what a people does on some lands only

A culture may hold tables `[on.<land>]`. Each applies only where the land offers that, and holds anything a culture may hold but another form: `[on.sea.agents.fisher]`, `[[on.river.events]]`. What depends on one town or one coast is no form, and goes in the scenario.

| Land | Offered by |
| --- | --- |
| `river` | A site of the kind "river" |
| `sea` | A site of the kind "harbour" |
| `green` | A site with that `climate` |
| `dry` | A site with that `climate` |

The scenario may change the climate, and that counts before the forms are chosen.

### Later peoples

A scenario may list who comes after the first people, in order, as `[[then]]`. Each is a scenario file made for the same kind of site, or a culture file. `changes` go on top, and are the place for whatever comes of the meeting of the two.

- An event with the verb `succeed` hands the town on. There must be one such event for each `[[then]]`, in the scenario of each people but the last.
- From then on the plots, agents, words, layers and events of the culture are the next people's, by their own dates. A culture has its forms for this land.
- Land, streets, houses, ruins and records stay. So do the map and the first and last year of the first scenario.
- What comes from outside goes on, and its events do not happen again. That is so for the site always, and for the context unless the entry names another `context`, or its scenario file has another. `changes` may not touch what goes on.
- Newcomers need words for what the people before them built, and `yard_material` if those had strips. If they name no place overseas, a coast needs `sea` in their `[names]`.

---

## 2. A small culture, complete

Two files. The people are invented, and every number is a guess. Save the first as `scenarios/cultures/moorland.toml`:

```toml
# scenarios/cultures/moorland.toml
# Culture: moorland people, made for the years 1000 to 1750. Invented. Every number is a guess.
closing = "Which house is the oldest? Switch on “Colour by age” to check."

[culture]
lands = ["river", "green"]

[growth]
max_houses = [60, 140]
mid = 1250
width = 70

[plots]
form = "strips"
width = [9, 14]
depth = [22, 34]
join_up_to = 26
yard_material = "turf"

[streets]
setback = 4.0
keep = 3.4
cut = 3.2
widths = [2.6, 4, 5.5, 7]

[lanes]
gap = 40
deepest = 75
farthest = 120
shortest = 30
bend = 3
bank = 30

# ---- everybody without a trade
[agents.household]
few_rich = 2.0
bidders = 2

[agents.household.needs]
nearness = 3.2
distance = -10.0
steepness = -9.0
flood = -1.2
taste = 0.6

[agents.household.lean]
land_value = 0.8
smoke = -0.6            # a field that the potters give off

# ---- a trade
[agents.potter]
project = "plot"
share = 0.05
title = "Potter"
use = "pottery"
yard = "kiln"
cause = "There is room for a kiln, and a road to take the pots away"
stays = 1.0
emits = { smoke = { strength = 0.5, reach = 40 } }

[agents.potter.needs]
traffic = 0.6
density = -0.8
nearness = 1.8
steepness = -8.0
flood = -1.0

# ---- a public building
[agents.chapel]
project = "compound"
maker = "the households"
title = "A chapel is built"
title_again = "Another chapel is built"
short = "Chapel"
cause = "The nearest church is a day's walk away"
names = "chapel"
when = { chance = 0.002, serves = 90 }
yard = { width = [22, 28], depth = [22, 28] }
buys = { most = 2, price = 0.4, why = "Given up for the chapel" }
emits = { holiness = { strength = 1.0, reach = 120 } }
facing = 90

[agents.chapel.needs]
nearness = 2.5
density = 1.5
steepness = -8.0
flood = -2.0
holiness = -4.0         # not close to another chapel

[[agents.chapel.buildings]]
use = "chapel"
material = "stone"
parts = [[0, 0, 12, 7], [7.5, 0, 4, 5]]

# ---- what makes land dear
[land_value]
smooth = 25
needs = { centrality = 1.0, flood = -0.1, smoke = -0.4 }

[[maps]]
field = "land_value"
title = "Land value"
range = [-2, 2]
low = "Cheap land"
high = "Dear land"

# ---- what they build with
[settings]
material.turf.pull = 1.0
material.stone.pull = 0.1

[materials.turf]
life = [30, 70]

[materials.stone]
rich = 3.0
rock = "stone"
carry = 150
imported = 0.05
life = [120, 300]

[[layers]]
id = "stonework"
title = "More people build in stone"
marks = "Stone houses go up near the outcrops."
start = 1300
full = 1600
spread = 50
sets = { material.stone.pull = 1.0 }

# ---- how things look, and what they are called
[traffic]
through_weight = 1.0

[country]
fields = "strips"
dry_title = "Oats and barley"
wet_title = "Hay meadow"

[texts]
founded = "A few houses where tracks meet"
founded_note = "There is shelter here from the wind."
track = "The easiest way between places further off"
plot_first = "A dry spot near the first houses"
plot_busy = "Frontage on a busy street"
plot_market = "Room close to the fair"
lane = "A way in to land behind the houses"
lane_cut = "A new lane was cut through"

[names]
town_a = ["Heather", "Raven", "Stone", "Whin"]
town_b = ["by", "law", "moor"]
place = ["Coldwell", "Harfield", "Longrigg", "Netherton", "Overbeck", "Skelwith", "Thornhope", "Winterburn"]
chapel = ["Chapel on the Moor", "Chapel by the Well", "Chapel of the Shepherds"]

# ---- what may happen
[[events]]
id = "fair"
maker = "the households"
title = "A fair is held"
short = "Fair"
cause = "Shepherds from three valleys meet here to sell wool"
note = "The street is widened to make room for the sheep."
closing = "Where was the fair held? Look for the street that widens."
[events.when]
earliest = 1100
spread = 50
houses = 20
chance = 0.1
[[events.do]]
verb = "open_square"
title = "Fair ground"
roles = ["enclosed", "trade"]
length = [40, 60]
width = [18, 26]
why = "Cleared for the fair"
[[events.do]]
verb = "attract"
houses = 40
per_year = 0.4

# ---- what they do at a river only
[on.river.texts]
founded = "A few houses at the ford"
```

And the second as `scenarios/moorland.toml`:

```toml
# scenarios/moorland.toml
# Moorland people at a river, 1000 to 1750.
name = "Moorland town"

[parts]
site = "sites/river.toml"
culture = "cultures/moorland.toml"
context = "contexts/medieval-europe.toml"

[map]
width = 1100
height = 1100
cell = 5
```

Then grow a town:

    python generate.py 1 --scenario scenarios/moorland.toml

To see it, add its file to `TOWNS` near the top of the script in `web/index.html`, and open the viewer. `python tools/report.py moorland 1-8` puts eight towns on one page.

**Where to go from here.**

- *Weights come first.* A place scores the sum of weight x field ([section 5](#5-fields-what-an-agent-can-read-about-a-place)), and the best free place goes first. Only the proportions between an agent's needs matter to where it goes. But a household settles only where its `needs` add up to 0.95 or more, or to -0.2 or more in a turn when the good places have run out. If a town stays tiny, look there first: something like `nearness` has to be well above 1.
- *Then size.* `[growth]` gives the size a town heads for, and events add to it with `attract`.
- *Then lanes.* If `gap` is much more than the depth of a plot, blocks keep an empty middle.
- *Add a wall* by copying the event `wall` of north-west Europe. The loader then asks for the words a wall needs.
- *Write down* what is known, and from where, in a note in `ideas/`, and mark guesses as guesses.

---

## 3. Every table and key

In the column **Needed**, *yes* means that something stops without it, and *no* is followed by what happens when it is left out. A **range** is `[least, most]`; each town, plot or building draws from it evenly. A **share** or a **chance** runs from 0 to 1. A **text** is shown to the reader.

**Not checked** above a table means that the loader does not notice a misspelt or missing key there. A misspelt optional key is passed over in silence, and a missing one may stop the town halfway with a Python error. Look twice at those.

### The top of a scenario

Not checked, except `[parts]` and `[[then]]`. A misspelt table at the top of a scenario is passed over too; in any other file it is refused.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `name` | no | text | What this kind of town is called |
| `people` | no: the `name` | text | What the key of the map calls the first people. For a scenario with a `[[then]]` |
| `closing` | no: no question | text | A question to the reader at the end year, unless an event that happened has its own. The scenario's goes over the culture's |

### `[parts]`

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `site` | yes | path | The file of the site, seen from this file |
| `culture` | yes | path | The file of the culture |
| `context` | no: the scenario needs a `[time]` | path | The file of the context |

### `[map]`

In the scenario. Not checked.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `width` | yes | metres, whole | West to east. 1100 to 1500 so far |
| `height` | yes | metres, whole | North to south |
| `cell` | yes | metres, whole | The grid on which land and walking are worked out. 5 for wide streets, 4 for narrow ones. Smaller is slower |

### `[[then]]`

In the scenario, one for each people who come later ([above](#later-peoples)).

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `scenario` | this or `culture` | path | A whole scenario for the same kind of site |
| `culture` | this or `scenario` | path | A culture file, put on this site |
| `context` | no: that of the scenario file, or else the one there is | path | Another context, which begins with these people |
| `people` | no: the `name` of their scenario | text | What the key of the map calls them |
| `changes` | no | tables | Laid on top, as a scenario goes over its parts: `[then.changes.names]`, `[[then.changes.events]]` |

### `[site]`

In a site. A scenario may change single keys, such as the climate.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `kind` | yes | "river" or "harbour" | The recipe for the land. "river" is a valley with one river, and the town starts at the best place to cross. "harbour" is a coast with a bay and headlands, and it starts at the best place to land |
| `water` | yes | text | What the open water is called: "the river" |
| `climate` | yes | "green" or "dry" | The colour of open ground, and which forms of a culture apply |
| `places` | harbour only: yes | whole number | How many places ships come from. No more than there are names in `sea` |
| `weight` | harbour only: yes | range | Trade with each of those. A place inland has 0.5 to 1.6 |
| `drains` | harbour only: yes | years | Until ground the sea has left is dry enough to build on |

### `[rock]`

In a site. Not checked.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `tilt` | yes | metres per metre | How much the layers rise across the map. The direction comes from the seed, or from `--tilt` |
| `layers` | yes | list | The rock from the bottom up, as `[[rock.layers]]` |

### `[[rock.layers]]`

Not checked.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `id` | yes | text | Its name, as the reader sees it |
| `top` | yes, but for the last | metres above the water | The height of its upper surface at the middle of the map |
| `stone` | no: none | 0 to 1 | How good its building stone is |
| `clay` | no: none | 0 to 1 | How good its clay is for brick |

Any other property works in the same way, if a material names it in `rock`.

### `[traffic]`

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `through_weight` | yes | number | In the culture. How much traffic from outside counts against local walkers when a street is graded. 1 so far |
| `ford_wait` | river only: yes | metres | In the site. How much walking it costs to cross the ford, until there is a bridge |

### `[context]`

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `title` | yes | text | What this period is. For whoever reads the file |

### `[time]`

In the context. A scenario may change single keys.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `start` | yes | year, whole | The first year |
| `end` | yes | year, whole | The last year |
| `step` | yes | years, whole | One turn. All chances "each turn" were chosen for 5 |

### `[[routes]]`

In a context. A trade route comes to the edge of the map and takes the free place there that lies furthest to its side. It gives that place its weight and its name. If there are more routes than places, the last ones are not there.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `id` | yes | text | For the setting `route.<id>.weight`, with which a layer changes the trade on it. 0 shuts it |
| `title` | yes | text | What the route is |
| `weight` | yes | number or range | How much trade it carries. Places that no route takes weigh 0.5 to 1.6 |
| `side` | yes | "north", "east", "south", "west" or "any" | Which edge of the map it wants |
| `names` | yes | list of texts | What the place it comes from may be called. The town takes one |

### `[culture]`

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `lands` | no: no warning | list of [lands](#forms-what-a-people-does-on-some-lands-only) | The lands these people were written for. On any other the loader gives a warning and goes on |

Before all tables, a culture or a form may have `uses`, a list of traditions by their paths from this file: `uses = ["../traditions/islamic-town.toml"]`.

### `[tradition]`

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `title` | yes | text | What it holds. For whoever reads the file |

### `[growth]`

In a culture. Not checked. The town heads for 5 households plus `size / (1 + exp((mid - year) / width))`, and events add to that or take from it.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `max_houses` | yes | range of households | The size when growth levels off. Each town draws its own |
| `mid` | yes | year | When growth is fastest, and half of it is done |
| `width` | yes | years, above 0 | Larger spreads the growth over a longer time. About nine tenths of it happens within 3 x `width` before and after `mid` |

### `[plots]`

In a culture. The two forms are compared in [section 8](#8-forms-of-plot).

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `form` | yes | "strips" or "courtyards" | The kind of plot |
| `width` | yes | range, metres | Along the street |
| `depth` | yes | range, metres | From front to back |
| `join_up_to` | yes | metres | Two plots may be joined if together they are no wider. 0 for never |
| `split_over` | no: no plot is split | metres | A wider plot, near the middle of a full town, may be split in two when its house wears out |
| `yard_material` | with "strips", and after a people who had them | a material | What buildings in back yards are made of |
| `court` | "courtyards" only: yes | range of shares | The court's part of the plot |
| `wing` | "courtyards" only: yes | metres | From the outer wall to the court, at least. A plot too small for that has no court |
| `fill` | "courtyards" only: yes | metres | Gaps up to this wide beside a new plot are taken into it |
| `doors` | "courtyards" only: yes | metres | How far people like their door to be from facing another |

### `[streets]`

In a culture.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `setback` | yes | metres | From the middle of a street to the house fronts |
| `keep` | yes | metres | Nothing is built closer to the middle than this. A little less than `setback` |
| `cut` | yes | metres | What a new street clears on each side |
| `widths` | yes | four numbers, metres | As drawn, from the quietest lane to the busiest street |

### `[lanes]`

In a culture. A lane is made when a town runs out of good frontage.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `gap` | yes | metres | Only ground at least this far from any street needs a lane. About one plot deep, or somewhat more |
| `deepest` | yes | metres | Ground further off is no more wanted than ground at this distance |
| `farthest` | yes | metres | How far from a street a trade will open a lane of its own |
| `shortest` | yes | metres | The shortest lane worth making |
| `bend` | yes | number | How much the bends are smoothed. Less makes a more crooked lane |
| `bank` | yes | metres | Room to leave between a lane and the water |
| `closed` | no: no dead ends | table | How dead ends are laid out, below |
| `old` | no: 1 | number | Only for people who come after others. What clearing an old street counts against making a new lane: 1.4 wins against ground wanted 1.4 times as much |

### `[lanes.closed]`

Several households lay out a dead end together, when a home there suits them better than the free places left. That takes a need for `privacy`, or there will be few.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `share` | yes | share | Of the lanes laid out this way, how many are closed. The rest run on to another street if there is one |
| `setback` | yes | metres | As for streets |
| `keep` | yes | metres | As for streets |
| `longest` | yes | metres | The longest dead end |
| `room` | yes | metres | Free ground needed round the far end |
| `bid` | yes | score | How much better the new place must score |
| `branches` | yes | whole number | 1 for dead ends off streets only, 2 if one may branch off another |
| `title` | yes | text | What the reader sees it called |
| `maker` | yes | text | Who made it |
| `cause` | yes | text | Why |

### `[agents.household]`

In a culture. It is everybody without a trade. Each household has **means**, from 0 to 1, which decide what its house is made of and how high it is. The richest choose a place first.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `needs` | yes | field = weight | What all of them look for in a place |
| `lean` | yes, may be empty | field = weight | Added in full for the richest, turned round for the poorest, and nothing for one in the middle. So the rich pay for dear land, and the poor go where it is cheap |
| `few_rich` | yes | number, 0 or more | The means are a random number to this power. 1 gives as many rich as poor, more gives fewer rich |
| `bidders` | yes | whole number | When a house wears out, so many newcomers bid for the plot against the heirs |

### A trade: `project = "plot"`

An agent `[agents.<name>]` in a culture. Its people are households that take one plot each, but look for other things.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `project` | yes | "plot" | Makes it a trade |
| `share` | yes | share | Of the town's households. All trades together no more than 1 |
| `title` | yes | text | What one of them is called |
| `cause` | yes | text | Why they come to a place |
| `use` | yes | text | What the house is called: "smithy" |
| `stays` | yes | score | When the house wears out, the household moves only if another place scores this much better. 9 is for good |
| `needs` | yes | field = weight | What they look for |
| `yard` | no: none | text | What the building behind the house is called. It goes up at once. Not with "courtyards" |
| `emits` | no: nothing | table | Fields it gives off, [below](#emits-what-an-agent-gives-off) |
| `lane` | no: never | score | They open a lane to ground no street reaches, if that scores this much better than any free place |
| `buys` | no: never | table | It may buy out a household, [below](#buys-of-a-trade) |

### `buys` of a trade

It may buy the plot of a household that is poorer and has no trade. The seller looks for another place, or leaves.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `price` | yes | score | It buys where the plot scores so much better than any free place |
| `why` | yes | text | Written on the house that is pulled down |
| `moved` | yes | text | Written on the seller's new home |

### `emits`: what an agent gives off

Each entry is a **field** of its own, by a name you choose: `emits = { nuisance = { strength = 0.6, reach = 45 } }`. Any agent may then read it, and `[land_value]` and `[[maps]]` too. Several sources add up. An agent that dislikes its own field keeps its distance from others of its kind.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `strength` | yes | number | On the spot |
| `reach` | yes | metres, above 0 | Where it has fallen to about a third |

### A public building: `project = "compound"`

An agent `[agents.<name>]` in a culture. It takes one large plot, puts its buildings on it, and keeps the rest open. The keys are checked, but not what is inside `when`, `yard`, `buys` and `buildings`.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `project` | yes | "compound" | Makes it a public building |
| `maker` | yes | text | Who made it: "the parish" |
| `title` | yes | text | For the log: "A church is founded" |
| `cause` | yes | text | Why |
| `when` | yes | table | How often one is founded, below |
| `buildings` | yes | list | What stands on it, below |
| `needs` | yes | field = weight | What it looks for in a place |
| `title_again` | no: `title` | text | For the second and later ones |
| `cause_again` | no: `cause` | text | For the second and later ones |
| `short` | no: no label | text | Label on the time slider for the first one |
| `names` | no: the agent's own name | name of a list | The list in `[names]` each one takes its name from |
| `yard` | no: the ground is cut round the buildings | table | Its plot, below. Without one, it stands with a corner on the street |
| `ground` | no: "green" | "green" or "paved" | How the viewer draws the open ground |
| `buys` | no: builds on free ground only | table | Plots it may buy and clear, below |
| `emits` | no: nothing | table | As for a trade |
| `facing` | no: away from the street | degrees | The compass bearing its buildings point to: 90 is east |
| `sway` | no: 0 | degrees | Give or take so much |
| `scale` | no: 1 | range | The size of the buildings against the figures given |
| `roles` | no: none | list of [roles](#7-roles) | What it is to the rest of the town |
| `shops` | with the role `shops` | table | Small shops round the inside of its yard, below |

### `when` of a public building

Not checked. Each turn, the chance of founding one is `chance` x (households - `serves` x how many there are).

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `chance` | yes | number | For each household without one. 0.001 is one turn in ten with 100 such households |
| `serves` | yes | households | How many each one serves. 100000 gives one for the town |

### `yard` of a public building

Not checked.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `width` | yes | range, metres | Along the street |
| `depth` | yes | range, metres | Away from it |

### `buys` of a public building

Not checked.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `most` | no: 0 | whole number | How many plots it may buy at most. Empty ones count too |
| `price` | no: 0 | score | What each plot with people on it takes off the score of the site |
| `why` | yes | text | Written on what is cleared |

### `shops` of a public building

It needs the role `shops` and a `yard`. Agents with `project = "shop"` rent them.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `front` | yes | range, metres | The width of a shop |
| `depth` | yes | range, metres | From front to back |

### `buildings`

A list, `[[agents.<name>.buildings]]`. The verbs `stronghold` and `lay_grid` take the same. Not checked for a public building; for a verb, `use`, `material` and `parts` are.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `use` | yes | text | What it is: "church" |
| `material` | yes | a material | What it is made of. These people must know it |
| `parts` | this or `ring` | list of `[along, across, length, breadth]` | Boxes that together make the building, in metres. First the middle of the box, from the middle of the yard, then its size. *Along* is the way the buildings point, and *across* is to the right of that |
| `ring` | no: `parts` | `[length, breadth, thickness]` | An oval with an open middle, in place of `parts`. Not for a verb |
| `floors` | no: 1 | whole number | How high it is |

### A shop: `project = "shop"`

An agent `[agents.<name>]` in a culture. A trade that rents the small shops of whatever has the role `shops`. Each shop goes to the trade that it suits best, while that trade wants another.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `project` | yes | "shop" | Makes it a trade of the shops |
| `share` | yes | share | Of all the shops in the town. All such trades together no more than 1 |
| `title` | yes | text | What one of them is called |
| `use` | yes | text | What the shop is called |
| `cause` | yes | text | Why it is here |
| `needs` | yes | field = weight | What it looks for |

### `[land_value]`

In a culture. The result is the field `land_value`.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `needs` | yes | field = weight | What makes land dear. Not `land_value` itself, and not `taste` |
| `smooth` | yes | metres | A street shares its name: the sum is smoothed over this distance |

### `[[maps]]`

In a culture. Fields that the viewer can colour the town by. The list may be left out.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `field` | yes | a [field](#5-fields-what-an-agent-can-read-about-a-place) | Any but `taste` |
| `title` | yes | text | What the reader sees it called |
| `range` | yes | range | Where the colours start and end |
| `low` | yes | text | What the low end means: "Cheap land" |
| `high` | yes | text | What the high end means |

### `[settings]`

In a culture. The values of [the settings](#settings) when no layer says otherwise. One material at least needs a pull from the start.

### `[[layers]]`

In a culture, a site, a context or a scenario. A layer is something that holds for a while: a technique, a custom, a market in land.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `id` | yes | text | Its name for other files, and for the draw of its date |
| `title` | yes | text | What arrives |
| `start` | yes | year | The usual first year |
| `marks` | no | text | What it leaves to see |
| `kind` | no | text | A label only: "technology" or "economy" |
| `spread` | no: 0 | years | Each town gets all its years up to this much earlier or later. Keep it well under the gap to a layer that should come before |
| `full` | no: at once | year | Settings move evenly to their new values from `start` until then |
| `end` | no: it lasts | year | After this the layer changes nothing |
| `sets` | no: nothing | setting = number | `sets = { trade.volume = 2.4 }`. Where two layers set the same one, the later start goes on top, whichever part they are from |

### `[materials.<name>]`

In a culture. Not checked, but that no other keys are there. Each new house takes one material, with chances in proportion to its pull at that date x the supply at the plot x (1 + `rich` x the household's means).

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `life` | yes | range, years | How long a house of it stands before it is pulled down |
| `rich` | no: 0 | number | Extra pull for those who can pay |
| `rock` | no: always to be had | "stone" or "clay" | The property of a rock layer it is made from. A building of such a material leaves a ruin |
| `carry` | with `rock` | metres | Of level carting that cut the supply to about a third |
| `imported` | with `rock` | 0 to 1 | The least supply, brought in however far the rock is |
| `after_loss` | with a property that some `damage` names | number | Multiplies the pull when people rebuild after a loss this material could not stand up to |

Any other key must be true or false. It is a property of your own naming, such as `burns = true` or `weak = true`, and the parameter `always` of the verb `damage` can name it.

### `[country]`

In a culture. The country round the town, as drawn.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `fields` | yes | "strips" or "trees" | How they are drawn |
| `dry_title` | yes | text | What is grown on dry land |
| `wet_title` | yes | text | What is grown on wet land |

### `[names]`

In a culture. Any list a public building asks for by `names` goes here too. The loader looks only for the first three. A list with too few names stops the town.

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `town_a` | yes | list of texts | The first half of the town's name. The halves are joined as they are, so put a space at the end if you want one |
| `town_b` | yes | list of texts | The second half |
| `place` | yes | list of texts | Places outside, at the edge of the map. At least 6 for a river and 4 for a coast |
| `sea` | on a coast | list of texts | Places overseas. At least as many as `places` of the site |

---

## 4. Words and settings

A culture gives the words for what happens in its towns, in `[texts]`, and the settings that change with the times. Each belongs to a **mechanism**, a part of the generator. A mechanism is on when the data turns it on, and only then are its words needed. Words for what is off may stay.

### What each mechanism asks for

| Mechanism | On when | Words | Settings |
| --- | --- | --- | --- |
| every town | always | `plot_first`, `plot_busy`, `lane`, `lane_cut` | `trade.volume`, `building.max_floors` |
| the founding of a town | these are the first people | `founded`, `founded_note`, `track` | |
| splitting plots | `[plots]` has `split_over` | `split` | |
| joining plots | its setting is not 0, or a layer changes it | | `plot.merge_rate` |
| rooms over lanes | the same | `cover`, `cover_use` | `lane.cover_rate` |
| dead ends | there is a `[lanes.closed]` | `plot_closed` * | |
| a place to trade | something has the role `trade` | `plot_market` * | |
| trades that open a lane | a trade has `lane` | `lane_trade` | |
| gates opened later | the word `gate_later` is given | `gate_later`, `postern` | |
| old streets used again | the word `lane_old` is given | `lane_old` | |
| the verb `enclose` | an event uses it | `gate`, `gate_cause`, `postern`, `postern_cause`, `plot_outside` * | `wall.worth` |
| the verb `wall_grid` | an event uses it | `gate`, `gate_cause`, `postern`, `postern_cause`, `plot_outside` * | `wall.worth` |
| the verb `wall_street` | an event uses it | `plot_ring` * | |

Words with a * are read as long as the thing stands. People who come later need them too, if anybody before them had the mechanism.

### Words

All go in `[texts]`. The first of those that begin with "plot" that fits is written on a household's plot, as its reason.

| Word | What it is written on |
| --- | --- |
| `founded` | The first entry of the log: "A few houses at the ford" |
| `founded_note` | The note to it |
| `track` | The roads that were there before the town |
| `plot_outside` | A plot outside a standing wall |
| `plot_ring` | A plot on the street that took the line of a wall |
| `plot_busy` | A plot on a busy street |
| `plot_closed` | A plot on a dead end |
| `plot_market` | Any other plot, while there is a place to trade |
| `plot_first` | Any other plot |
| `split` | A plot split in two |
| `lane` | A new lane |
| `lane_trade` | A lane opened by a trade. `{trade}` is filled in |
| `lane_cut` | Whatever a new lane takes away |
| `lane_old` | An old street cleared and used again. For people who come after others. With this word they do that, and without it they never do |
| `gate` | The name of a gate. `{place}` is where the road leads: "{place} Gate" |
| `gate_cause` | Why there is a gate |
| `postern` | The name of a small gate |
| `postern_cause` | Why there is a small gate |
| `gate_later` | A small gate that a new lane needed. With this word a lane that crosses a standing wall gets one, and without it never |
| `cover` | Why a room was built over a lane |
| `cover_use` | What such a room is called |

No other text of `[texts]` may quote anything in braces.

### Settings

Write them with dots: `building.max_floors = 2`. One that is left out has the value in the second column, and then has no effect until a layer changes it.

| Setting | Left out | Meaning |
| --- | --- | --- |
| `trade.volume` | 1 | Traffic from outside, against that of the first year |
| `building.max_floors` | 1 | 1, 2 or 3. Richer households use them more often |
| `plot.merge_rate` | 0 | The chance that a household joins its plot to the next when its house wears out |
| `lane.cover_rate` | 0 | The chance each turn, in a full town, that a household builds a room over the lane |
| `wall.worth` | 1 | What a wall is worth to those who have one. Only events ask for it, with `below` |
| `material.<name>.pull` | 0 | How much households want a material. Only the proportions count |
| `route.<id>.weight` | 1 | Trade on one route of the context, against its own weight. 0 shuts it |

---

## 5. Fields: what an agent can read about a place

A field is a number for each place. An agent's `needs` give each field a weight. A place scores the sum of weight x field, and the best place goes first. A negative weight keeps the agent away. So a field that runs from 0 to 1 needs a larger weight than one that runs to 10 to count as much: that is why `distance`, in hours, has weights of -8 and more.

| Field | Runs | Meaning |
| --- | --- | --- |
| `nearness` | 0 to 1 | 1 at the heart of the town, fading with the walk. It is a third at some 120 m in a hamlet, and at some 200 m in a town of 400 households |
| `centrality` | 0 to 1 | The same, but a third at 260 m in any town |
| `distance` | 0 to about 0.3 | The walk to the heart, in hours. 240 m is 0.05 |
| `traffic` | 0 to about 4 | How many pass in front, on a log scale: the first passers-by matter most |
| `privacy` | 0 to 1 | 1 far down a dead end where few pass, 0 on a street. 0 everywhere where nobody lays out dead ends |
| `steepness` | 0 to about 0.3 | Slope beyond 0.06, which costs a builder nothing. 0.1 is a slope of 16 in 100 |
| `flood` | 0, 1 or 2 | 0 on dry land, 1 if the street front or the house site floods, 2 if both do |
| `water` | 0 to 1 | 1 on the bank or the shore, a third at 40 m |
| `downstream` | -1 to 1 | **River only.** 0 beside the heart, 1 from 200 m below it, -1 from 200 m above |
| `landing` | 0 to 1 | **Sea only.** 1 where ships come in, a third at 90 m |
| `exposed` | 0 to 1 | **Sea only.** How far a high sea would reach: 1 on the lowest ground by the shore |
| `land_value` | -2 to 2 | 0 for the town's average plot, 1 where land is much dearer, -1 where it is much cheaper |
| `neighbours` | 0 to 3 | Plots within 26 m, counted up to 3 |
| `density` | 0 to about 1.5 | Households within 100 m. 1 is 50 of them |
| `ring_street` | 0 or 1 | 1 on the street that took the line of a wall |
| `inside_wall` | 0 or 1 | 1 inside a standing wall |
| `outside_wall` | 0 or 1 | 1 outside a standing wall. 0 everywhere when there is none |
| `taste` | 0 to 1 | At random, fixed for each place: whatever else people like about it |
| `ruins` | 0 to 1 | Building stone to be had from ruins within some 60 m. 0 if nobody lived here before |
| `old_street` | 0 or 1 | 1 on a street that took the line of an older people's street |
| `old_wall` | 0 to 1 | Inside a wall that nobody keeps up, the share of it that stands. 0 outside |

Whatever an agent `emits` is a field as well, under the name you gave it. It may not have the name of one in the table.

---

## 6. Events

An event is a `[[events]]` entry in a culture, a site, a context or a scenario. Each happens at most once, and none has to. Each turn the list is gone through in order, and the first event whose conditions all hold, and whose chance comes up, happens. Agents found public buildings only in turns without an event.

There is one list: first the culture's events, then the site's, the context's and the scenario's, but for `before`.

An event draws from the seed and its own `id`. So adding, removing or moving one leaves what is drawn for the others alone. When they happen may still shift by a turn or so, because an event that happens takes the turn.

What has the role `trade` may be founded again by its event, 10 years or more after it was lost. Nothing else happens twice.

### An event

| Key | Needed | Value | Meaning |
| --- | --- | --- | --- |
| `id` | yes | text | Its name for other files, and for its draws |
| `maker` | yes | text | Who does it: "ruler". Use "accident" for what nobody does |
| `title` | yes | text | For the log |
| `cause` | yes | text | Why, written on all that it makes |
| `when` | yes, may be empty | table | When it may happen, below: `[events.when]` |
| `do` | yes | list | What it does, in order, below: `[[events.do]]` |
| `note` | no: no note | text | What the log says about it. It may quote facts that its verbs give: "It has {gates} gates." |
| `title_none` | no: the `title` | text | The title if the town lost nothing by it |
| `note_none` | no: the `note` | text | The note if the town lost nothing by it. It may quote facts too |
| `short` | no: no label | text | Label on the time slider |
| `closing` | no: none | text | A question to the reader at the end year, if this happened and hit something. If several did, the last to happen asks |

### When it may happen

All that are given must hold.

| Condition | Left out | Value | Holds when |
| --- | --- | --- | --- |
| `earliest` | any year | year | It is this year or later |
| `latest` | any year | year | It is this year or earlier |
| `spread` | 0 | years | Not a condition. Each town has `earliest` and `latest` up to so much earlier or later |
| `houses` | 0 | households | At least so many live here. For what people do: nature does not wait for a town to be there |
| `layer` | none | an `id` | This layer of the same part holds now |
| `after` | none | an `id` | This event of the same part has happened |
| `gap` | 0 | years | With `after`: at least so long ago |
| `odds` | 1 | share, above 0 | Of all towns, the share in which it can happen at all |
| `chance` | 1 | chance, above 0 | It comes up. Drawn each turn when all the rest holds |

### Conditions that ask about the town

They also go in `when`. An event of any part may use them, whoever brought that state about.

| Condition | Needs | Value | Holds when |
| --- | --- | --- | --- |
| `walled_for` | | years | A wall has been standing for so long or longer. 0: one stands. One left in pieces counts, from when it was first built |
| `unwalled_for` | | years | These people had a wall, and have been without one for so long or longer |
| `below` | | setting = number | Every setting named is below its number now: `below = { wall.worth = 0.5 }` |
| `access_below` | | way = number | By every way in that is named, people reach the town worse than this now: `access_below = { sea = 0.6 }`. Every site has "road", which is always 1 today. A coast has "sea": 1 at a quay with deep water beside it, 0.6 at most without a quay, and near 0 when the sea is far off |
| `quay_dry_for` | sea | years | The last quay was left dry when the sea drew back, so long ago or longer |
| `quay_lost_for` | sea | years | The sea took the ground of the last quay, so long ago or longer |

### Verbs

Each entry of `do` has a `verb`, and the parameters of that verb. If the town has no place for the first verb, the event does not happen this turn, and may try again. A later verb that cannot be done is left out.

These parameters mean the same everywhere: `title` names what is made, `way` is the reason written on a new street, `why` is written on whatever goes to make room, and `named` is what later records call the event.

A verb or a parameter that needs a river or a sea is refused on a site without one.

### Kinds of parameter

| Kind | What to write |
| --- | --- |
| `number` | A number |
| `count` | A whole number, 1 or more |
| `range` | Two numbers, `[least, most]` |
| `text` | A text, not empty |
| `material` | The name of a material these people have |
| `property` | A property that some material of these people has, such as "burns". For an event of a site or a context any name will do, since they cannot know the people |
| `weights` | Fields with a weight each, as in an agent's `needs`: `{ density = 0.6, taste = 1.5 }` |
| `roles` | A list of [roles](#7-roles) |
| `buildings` | A list as [above](#buildings), with `use`, `material` and `parts` each |

### `stronghold`

A ruler's seat, on the highest good ground near the heart, on the same side of the water, with a road up to it. It takes the land without paying. It is a landmark, and can have the roles `apart`, `enclosed` and `trade`.

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "The hall" |
| `away` | `range` | yes | Metres from the heart |
| `radius` | `range` | yes | Metres from its middle to its corners |
| `corners` | `number` | no: 10 | 10 makes a ring, 4 a square yard |
| `buildings` | `buildings` | yes | Measured from the middle of the ring |
| `way` | `text` | yes | The road up to it |
| `why` | `text` | yes | |
| `roles` | `roles` | no: none | |
| `most` | `count` | no: 1 | How many landmarks of its kind may stand at a time |

### `open_square`

The street at the heart is widened into an open place. A second one goes to another busy street. It is a landmark, and can have the roles `enclosed` and `trade`.

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "Market place" |
| `length` | `range` | yes | Metres along the street |
| `width` | `range` | yes | Metres across |
| `why` | `text` | yes | |
| `roles` | `roles` | no: none | |
| `most` | `count` | no: 1 | How many may stand at a time, together with those of `market_street`: both are markets |

### `market_street`

The busier streets near the heart are lined with small shops, in the front rooms of the houses. Agents with `project = "shop"` rent them; without any, they stay empty. It is a landmark, must have the role `shops`, and can have `enclosed` and `trade`.

Facts: `shops` (how many).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "Suq" |
| `reach` | `number` | yes | How far from the heart it goes, in metres on foot |
| `front` | `range` | yes | Metres, the width of a shop |
| `depth` | `range` | yes | Metres, from front to back |
| `why` | `text` | yes | |
| `roles` | `roles` | yes | `shops` at least |
| `most` | `count` | no: 1 | As for `open_square` |

### `bridge`

A bridge takes the place of the ford. Needs a river.

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "Bridge" |
| `traffic` | `number` | yes | Multiplies the traffic from outside on the roads that meet there |

### `enclose`

A wall round the nearest houses on the heart's side of the water, with a gate where a road goes through. It stops short of the water.

Facts: `gates` (how many), `inside` (percent of the houses), `mended` (the text below, or nothing).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "Town wall" |
| `material` | `material` | yes | |
| `takes_in` | `number` | yes | The share of the houses it goes round |
| `at_least` | `number` | no: as `takes_in` | Where no line fits, it may take in fewer, down to this share |
| `why` | `text` | yes | |
| `sea_gate` | `text` | no: open to the water | Needs a sea. The wall runs on along the shore, and the gate nearest the landing has this name |
| `repair` | `number` | no: always built new | Where an older people's wall is left, what a metre of it counts against a new one. It is mended if that is less work for each house inside |
| `mended` | `text` | no: nothing | What the note may quote if the old wall was mended |

### `unenclose`

The wall and its gates are pulled down. There must be one.

Facts: `outside` (percent of the houses that were outside).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `why` | `text` | yes | |

### `wall_street`

A street is laid on the line of a wall that is gone.

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `cause` | `text` | yes | Why there is a street |
| `why` | `text` | yes | |

### `attract`

More households want to live here, for good.

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `houses` | `number` | yes | How many in the end |
| `per_year` | `number` | yes | How many come in a year, until then |

### `damage`

Houses are destroyed. With `where`, those that score highest on some fields. Without it, from a crowded spot outwards and furthest downwind, as far as the river or a wall. Owners build again on their plots.

Facts: `lost` ("12 houses"), `none` (true if no house was hit; for `title_none` and `note_none`, not to be quoted).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "Burned in the great fire" |
| `named` | `text` | yes | "the great fire" |
| `share` | `range` | yes | Of the houses, how many it reaches |
| `where` | `weights` | no: it spreads | Reaches the houses that score highest |
| `least` | `number` | no: any score | With `where`: only houses that score at least so much |
| `starts` | `weights` | no: a crowded spot | Without `where`: it starts at one of the 25 houses that score highest |
| `always` | `property` | no: none | Houses of a material with this property all go, if it reaches them |
| `others` | `number` | yes | Of the rest that it reaches, the share that go |
| `scar` | `number` | yes | Years its mark can be seen |
| `rebuild` | `number` | yes | The chance each turn that an owner builds again |

### `depopulate`

Households are lost, and their houses stand empty. The town makes up the loss in time.

Facts: `emptied` ("90 of 300 houses"), `percent` (the same as a share of 100), `gone` (the text below, if anybody left).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `named` | `text` | yes | "the plague" |
| `share` | `range` | yes | Of the households, how many go |
| `where` | `weights` | yes | Those that score highest go. `taste` makes it chance |
| `least` | `number` | no: any score | Only those that score at least so much |
| `decay` | `range` | yes | Years until an empty house falls |
| `joined` | `number` | yes | The chance each turn that a neighbour buys an empty plot |
| `lapse` | `number` | no: never | Years until an empty plot goes back to open ground |
| `recover` | `range` | yes | Years over which the town makes up the loss |
| `lasting` | `range` | no: 0 | The share of the loss that it never makes up |
| `gone` | `text` | no: nothing | What the note may quote, if anybody left |

### `quay`

A quay on the shore, with the water behind it filled in and a street along it. Trade by sea then goes from there. It goes in front of the quay there is; or else at the best place to land. Needs a sea.

Facts: `metres` (beyond the shore), `moved` (metres from the last landing).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "Quay" |
| `length` | `range` | yes | Metres along the shore |
| `out` | `range` | yes | Metres beyond the shore |
| `within` | `number` | no: 60 | Where there is no quay: how far from the landing in use it may go, in metres |
| `ground` | `text` | no: any place | Names the ground that was filled in. With it, there must be a quay to move out from |
| `plots` | `number` | no: 1 | 0 if nobody may build along it |
| `way` | `text` | yes | The street along it |
| `why` | `text` | yes | |

### `silt`

The harbour begins to silt up. The bed rises, most in still water, and the shore moves out. A quay that ends up more than 12 m from the water is left dry. Needs a sea.

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | Names the new ground |
| `metres` | `range` | yes | How much the bed rises at most |
| `years` | `range` | yes | Over how long |
| `stranded` | `text` | yes | For the log, when a quay is left dry |
| `stranded_note` | `text` | yes | The note to that |

### `drown`

The sea takes a strip of shore for good, with all that stands there. The land says where: anywhere along the coast, and likelier where it is low and open to the sea. It knows nothing of the town, so there may be nobody there. Needs a sea.

Facts: `lost` ("12 houses, the quay and part of the town wall"), `metres` (how far the sea came in), `cut` (the text below, if a road was cut), `none` (true if the town lost nothing; for `title_none` and `note_none`, not to be quoted).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | Names the lost ground |
| `length` | `range` | yes | Metres along the shore |
| `width` | `range` | yes | Metres inland |
| `leave` | `range` | yes | Of those who lose their home, the share who never come back |
| `why` | `text` | yes | Written on all that went with it |
| `left` | `text` | yes | Written on what remains of a street or a wall |
| `way` | `text` | yes | Streets laid to join what was cut off |
| `cut` | `text` | no: nothing | What the note may quote, if a road was cut |

### `lay_grid`

A town laid out in one act: a grid of streets, where the ground is good, with public buildings by the middle. Its main street runs from the crossing or the landing straight through. Use it before anybody lives there.

Facts: `blocks` (how many), `name` (of the town).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `along` | `text` | yes | What the main street follows: "water" for the way in from the water, "road" for the busiest road, "slope" for the slope. Not checked: anything else counts as the slope |
| `turn` | `number` | no: 20 | Degrees it may be turned from that |
| `blocks` | `range` | yes | How many, each way |
| `long` | `range` | yes | Metres between the streets, one way |
| `short` | `range` | yes | Metres between the streets, the other way |
| `back` | `range` | yes | Metres from the water to the first block |
| `steepest` | `number` | no: 0.16 | Steeper ground is not good ground. Neither is wet ground. A block without good ground is left out |
| `least` | `number` | no: 0.6 | There is no plan if a smaller share of the ground is good |
| `clear` | `number` | no: 0 | Metres round it that stay free, for a wall |
| `main` | `text` | yes | Names the two main streets |
| `title` | `text` | yes | Names the others |
| `way` | `text` | yes | |
| `centre` | `buildings` | no: none | Public buildings on the block by the crossing. *Along* is the way the main street runs |
| `centre_title` | `text` | no: "Public buildings" | "Forum" |
| `centre_ground` | `text` | no: "paved" | "paved" or "green" |

A plan starts its main streets at the widest of `widths`, and the others at the second.

### `wall_grid`

A wall round a town that was laid out with `lay_grid`, with gates only where the main streets go out.

Facts: `gates` (how many), `inside` (percent of the houses).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `title` | `text` | yes | "Town wall" |
| `material` | `material` | yes | |
| `out` | `number` | yes | Metres beyond the plan. Keep `clear` of `lay_grid` larger |
| `why` | `text` | yes | |

### `dwindle`

People leave year by year until few are left, and nobody comes in their place. But growth that is still to come by `[growth]` comes all the same, so use it when the town has all but stopped growing. If fewer than 12 households stay, the wall, the bridge and the public buildings are given up. What is left lasts for a time drawn from the ranges, times one draw of `luck` for the town.

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `named` | `text` | yes | "the end of the Roman town" |
| `years` | `range` | yes | Over how long they leave |
| `keep` | `range` | yes | How many households stay |
| `where` | `weights` | yes | Those that score highest go first |
| `decay` | `range` | yes | Years until an empty house falls |
| `lapse` | `range` | yes | Years after that until its plot is open ground |
| `houses` | `range` | yes | Years the ruin of a house lasts. Only a material with `rock` leaves one |
| `public` | `range` | yes | The same for public buildings |
| `walls` | `range` | yes | Years the pieces of the town wall last |
| `streets` | `range` | yes | Years the line of a planned street can be followed |
| `paving` | `range` | yes | How hard an old street is to walk, against open ground at 1 |
| `luck` | `range` | no: 1 | Multiplies all these lengths of time |

### `succeed`

The next people in the list of `[[then]]` take the town over ([later peoples](#later-peoples)).

Facts: `name` (of the town), `old` (the name before), `left` (households that were still there).

| Parameter | Kind | Needed | Meaning |
| --- | --- | --- | --- |
| `settled` | `number` | yes | With fewer households left than this, the newcomers choose a middle of their own |
| `centre` | `weights` | no: none | What they weigh then, beside roads and dry level ground |

---

## 7. Roles

A role says what a thing is to the rest of the town. A public building may have any, and a landmark those named with its verb.

| Role | Meaning |
| --- | --- |
| `apart` | Lanes keep 52 m away from its middle |
| `enclosed` | A new wall takes it in, unless it is more than 130 m from the houses to be walled |
| `shops` | It holds small shops, which trades rent |
| `trade` | People come there to trade, and it is closed when nobody does. If it is lost, its event may found it again. Needs the word `plot_market` |

---

## 8. Forms of plot

| Form | What it is | What goes with it |
| --- | --- | --- |
| `strips` | Long plots that hang from a street: a house on the front, and a yard behind that may be built over. Rows have gaps now and then | `yard_material`. A trade may have a `yard`. Plots some 7 to 14 m wide and 22 to 44 m deep; `gap` of the lanes about as much as the depth |
| `courtyards` | Compact plots, wall to wall, with a house round an open court. A plot takes in the scraps of ground beside it, so blocks fill to the core | `court`, `wing`, `fill` and `doors`. No trade may have a `yard`. Dead ends (`[lanes.closed]`) suit it, and narrow streets |

---

## 9. Checks that will stop you

The loader reads everything before a town is grown, and stops at the first thing wrong. It says which file or entry, and lists what would have been right. What it does not check is marked in [section 3](#3-every-table-and-key).

`python generate.py 1 --scenario ...` shows the message. In the table, … stands for a name from your file.

| Message | What it means |
| --- | --- |
| "… has an unknown key …" | A misspelt key, or one that belongs in another table |
| "…, which belongs to a …" | The table is in the wrong kind of file ([what each may hold](#what-each-file-may-hold)) |
| "… and … both set …; neither may replace what the other says" | Two parts, two traditions or two forms overlap. Leave it in one of them, or move it to what is laid over both |
| "… and … both hold the …" | The same, for two events, layers or routes with one `id` |
| "… should go before …, which is not there" | `before` names something that these parts do not have |
| "… is there already, so it cannot be put before another" | You are changing an entry, not adding one. Take `before` out |
| "a scenario may not have …" | `on`, `uses` and the like go in the file of a culture |
| "… has no […], so it is not a …" | The path names another kind of file: a site file has a `[site]`, a context a `[context]`, a tradition a `[tradition]` |
| "[texts] has no …, needed for …" | Something that is on needs this word ([mechanisms](#what-each-mechanism-asks-for)). Give the word, or turn that off |
| "[settings] gives no material a pull" | Give `material.<name>.pull` a number above 0 for one material, so that there is something to build with |
| "… needs an unknown field …" | Not one of the [fields](#5-fields-what-an-agent-can-read-about-a-place), and no agent `emits` it |
| "…, which needs a …; the site … has none" | A field, a verb or a condition for a river on a coast, or the other way round. Put it in a form: `[on.river]` or `[on.sea]` |
| "an agent emits a built-in field" | Choose another name for what it gives off |
| "… add up to more than 1" | The `share` of all trades, or of all shops |
| "… waits for an unknown …" | `after` or `layer` names something that is nowhere |
| "An event may name only what is in its own part; let it ask about the town" | Use a [condition about the town](#conditions-that-ask-about-the-town) in place of `after` or `layer` |
| "… quotes an unknown fact …" | The `note` may quote only the facts of the verbs of that event |
| "… needs … for …, not …" | A value of the wrong kind; the message says which kind it wants, and what it got. For `always`: no material of this culture has that property |
| "… cannot have the role …" | See the text above the verb |
| "there is no [time], the first and last year" | Name a context in `[parts]` |
| "[site] needs a whole number for "places"" | On a coast: give enough names of places overseas, in `sea` of `[names]` |
| "there must be a [[then]] for each such event" | One event with `succeed` for each later people, and none for the last |
| "… touch the …, which carries on from the people before" | `changes` may not alter what comes from outside. Change it in the first scenario |

One check only warns, and the town grows all the same: "… has not been written for land like this". It means that the site offers something that is not in `lands`.

Two things stop a town while it grows. "the generator failed: a lane crosses open water", or a word about dry ground, is bad luck with that seed: try another, or use `--reroll`. An error in Python, such as `KeyError: 'life'`, most often means that a key is missing in a table that is marked as not checked.
