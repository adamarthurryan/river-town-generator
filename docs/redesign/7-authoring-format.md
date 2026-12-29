# 7. The format, when the author is a language model

Dec 28, 2026. The user: *it is not a goal that non-programmers can write cultures or scenarios. It will be the LLM that writes them. The format should be what is clearest and most efficient for an LLM to work with.*

*Built (tasks 3.9 to 3.11): `townkit.author` and the commands `check`, `describe`, `try`, `look`, `explain` and `grow`. The hamlet in `tests/author/hamlet.py` is the pattern. What is said here of them is as built.*

This changes one part of the recommendation. The model stays (the foundation; actors, processes and the times). **How a pack is written down changes: it is Python, not TOML.** Not free-form Python, as direction C feared, but Python used to *describe*: typed constructors with names, checked the moment they are called.

## Why Python and not TOML, for this author

| | TOML | Described in Python |
| --- | --- | --- |
| Getting the syntax right | Deep nesting is easy to get wrong: `[[events.do]]` inside `[[events]]`, dotted keys, inline tables that may not span lines | The language a model writes most surely |
| Finding out what may be written | A guide of 1,200 lines, held to the loader by a test | The constructor's own signature and docstring, one `grep` away. The code is the reference |
| Being told what is wrong | Only at load, by hand-written checks | Three times: the type checker (before running), the constructor (with the line of the pack file), the composer (capabilities, words) |
| Keeping one thing in one place | A tanner is spread over `[agents.tanner]`, `[agents.tanner.needs]`, `[on.river.agents.tanner]` and `[texts]` | One call holds its numbers, its words and its reasons |
| Putting parts together | Rules to hold in the head: what lies over what, `before =`, `[on.sea]`, `[[then]]` with `changes` | `import`, `if site.has(SHORE)`, the order of the lines |
| Needing logic | Not possible; a new key and a change to the loader | A class in the same pack |
| Reading it back | Good | As good, if the style below is kept |

A model does not tire of syntax and does not need a format that is kind to the eye. It needs to be **told exactly, and at once, when it is wrong**, and to **find the truth in one place**. Both are easier in typed code.

## What direction C got wrong, and how this avoids it

| Fear | Answer |
| --- | --- |
| A program can do anything | A pack may import `townkit.author` and other packs, and nothing else. Only a site, which makes a land out of maps and shapes, may import numpy and shapely as well, and dataclasses for a feature of its own (a `Channel` that builds on `Flow`, 5b.2). A capability that more than one pack reads and none owns, such as `CHANNEL`, is in `packs/lands.py`. A test reads the syntax tree and holds it, as `test_structure.py` does today |
| The second line silently wins | `Culture.add()` refuses a name that is there. To change something, say so: see "Changes on top" |
| A function cannot be shown in a report | Conditions are small objects that print: `above('threat', 0.5) & at_least(households, 90)`. A plain function is allowed, with a line of text that says what it asks |
| Weaker checks than the loader's | The checks are the same ones, moved into the constructors, and they name the line in the pack |
| It invites tuning a town by code | The description is still plain numbers, and `townkit describe` prints a pack as a table. Logic is in classes with names, not in the description |

## What the format must do for a model

1. **One place for the truth.** `townkit/author/` holds every word of the vocabulary, each with its types, units, range and one line of meaning. No second list is kept by hand. `python -m townkit describe` prints it: fields, projects with their parameters, capabilities.
2. **Errors that can be acted on without reading anything else.** Each says what is wrong, where (file and line of the pack), what is valid, and the nearest match:

   ```
   packs/cultures/northwest_europe.py:41: the actor 'northwest_europe.household', the aim 'home.tanner': the field
   'flow.bellow' is not known. Did you mean 'flow.below'? But that needs 'feature.flow' (water that runs one way),
   which the site 'harbour' does not have. Leave it out, or weigh it only `if site.has(FLOW):`. Fields here: ...
   ```

   The line is the one on which the call begins that made the thing. If a function of another pack made it, the line that called this one is named too. All mistakes are told at once: a constructor that refuses writes it down and goes on, while `check` runs.
3. **Locality.** A thing's numbers, words and reasons are in the call that makes it. Nothing about a tanner is anywhere but in `Craft('tanner', ...)`.
4. **Little to read.** A culture fits in a few hundred lines, with no table repeated. Defaults are stated in the vocabulary, so a pack writes only what differs.
5. **A loop that is fast and speaks in text.** A model cannot glance at a map. So:

   | Command | Gives | Takes |
   | --- | --- | --- |
   | `python -m townkit check <scenario>` | Types, ranges, imports, capabilities, words, ways in. A condition that nobody reads is told in a note, which is no mistake | Some 1 s |
   | `python -m townkit describe` | The vocabulary | At once |
   | `python -m townkit try <scenario> [--seeds 1-3] [--until year]` | Warnings that hold for any town, and then facts, a column for each seed: who came, what was done for each want, what came to nothing and why, how often each measure decided, what fell, how often each sentence was given and which never | The time of the towns |
   | `python -m townkit look <scenario> [--seed n] [--year y] [--field name] [--close]` | A PNG of the town, or of a field over its land, which a model can open and read, with metres along the edges and a key. `--close` has the ids of the plots | A town's time |
   | `python -m townkit explain <scenario> [--seed n] (--at east,south or --id n) [--year y]` | Why this thing is here: its life, the want, and the place that was taken beside the next best and the average, by field, with the score and what set it apart | A town's time |
   | `python -m townkit grow <scenario> [--seed n] [--year y] [--out file]` | The whole town as a file for the viewers. Without `--out` it goes into `web/grown/`, with pages that open the towns there | A town's time |

   The last four run `check` first, and stop with what it says. `try`, `look` and `explain` take `--as tanner`, to see where a craft would live that nobody has yet. A scenario is given by its name, or by a path inside the project. Each grows the town anew, for the same seed gives the same town, and nothing that is read here can be out of date. They end with 0 if all is well, 1 if something is wrong with the scenario or a seed gives no town, and 2 if what was typed cannot be answered. Still to come in `try`: the rules (they are in `tests/rules.py`, which `townkit` may not lean on, and read a saved file), and actors against chance (4.10).
6. **Guesses and sources are part of the format.** `guess(0.035)` marks a number with no source. `source(0.035, 'ideas/research/medina-research.md, tanneries')` ties one to its note. `townkit describe --guesses` lists them. "Research first; mark guesses as guesses" becomes something the tools can see. A marked number can be reckoned with, and what comes of it keeps the mark: a culture's sourced `serves` and a guessed chance give a patience `guess(5) / (chance * serves)` that is a guess (after 4.9b). `float(...)` takes the plain number.
7. **A pattern to copy.** One small culture, complete and commented, that the tests grow. A model writes better from a good example than from a specification.
8. **The same seed, the same town**, so that a change to a pack can be judged with `tools/compare.py`. Chances go by name, so a pack that gets another name grows another town.

## What a culture looks like

A sketch. The names will move; the shape is the point. Actors, aims, crafts, causes and the reasons of a project are as built in tasks 3.3, 3.4 and 3.7: each is whole when it is made, by keyword, and does not change after that.

```python
"""North-west Europe: timber towns on long plots along the street.
Research: ideas/settlement-generator.md."""
from townkit.author import (CROSSING, FLOW, LANDING, POWER, Aim, BackToField, Body, BuildHouse, CompoundBuilding, Craft, Culture, CutLane,
                            Draws, Emission, Enclose, FrontHouse, Farmland, Given, Hall, Stronghold, FillYard, Households, JoinPlots, LandValue, Material, Split, Strips, TakePlot,
                            TakeDown, TearDown, Told, TownName, Wall, WidenStreet, WorkYard, above, at_least, below, busy_streets, few_free_places, gone_for, guess, households, never_gone, nobody_uses, none_stands, stands, stood_for)
from packs.traditions import waterside
from . import projects                                   # what only this culture does


STRIPS = Strips(width=(7, 12.5), depth=(28, 44))           # one form, for all who settle here
WALKING = Walking(errands=(                                 # where they go each day, and how often: the traffic
    Errand(to=HEART), Errand(to=TRADE, often=guess(0.5)), Errand(to=FAITH, often=guess(0.15)),
))                                                          # one for all of a people, as the plot form
TIMBER = Material(name='timber', lasts=(45, 130), left=(10, 60), burns=True)   # years: kept up, and left
STONE = Material(name='stone', pull='material.stone.pull', rich=4, rock='stone', carry=120, imported=0.06,
                 lasts=(140, 320))                          # the context's eras give its pull
MATERIALS = (TIMBER, STONE)                                 # each made once: the culture and each house share it
HOUSE = BuildHouse(form=FrontHouse(), materials=MATERIALS, max_floors='building.max_floors', walking=WALKING,
                   fill_yard=FillYard(material=TIMBER, because='The yard is built over'), because='Built again',
                   split=Split(wider_than=guess(10.4), because='Split in two as rents rose'),   # heirs near the heart
                   join=JoinPlots(up_to=guess(24), rate='plot.merge_rate', empty=guess(0.012),  # heirs, by the times;
                                  because='A neighbour bought the empty plot', joined='Two plots joined'))  # neighbours
TANNERY = BuildHouse(form=FrontHouse(), materials=MATERIALS, use='tannery', walking=WALKING,
                     work_yard=WorkYard(use='tan yard', material=TIMBER, because='The tanner needs room to work'),
                     because='The tannery is built again')      # the work yard goes up with the house


def culture(site: Site) -> Culture:
    c = Culture(
        name='northwest_europe',                           # the keys of its reasons begin with it
        materials=MATERIALS,
        worn='Worn out',
        walking=WALKING,
        land_value=LandValue(needs={'centrality': 1.0, 'traffic': 0.2, 'nuisance': -0.5}),   # the field `land_value`
        maps={'land_value': 'Land value', 'nuisance': 'Nuisance'},   # what the viewer may colour the town by
        town_name=TownName(parts=(('Harrow', 'Mill', 'Stan'),          # one piece of each, drawn by the seed
                                  ('ford', 'bridge') if site.has(CROSSING) else ('ton', 'ham'))),
        farmland=Farmland(planted='strips', dry='Ploughed strips', wet='Water meadow'),   # what is grown round it
    )

    of_tanner = {'water': 2.4, 'near.trade': 1.5, 'steepness': -9.0}
    if site.has(FLOW):                                  # a form for the land is an `if`
        of_tanner['flow.below'] = 1.2
    if site.has(LANDING):                               # a coast, where boats come in
        of_tanner['landing'] = -1.2
        waterside.add_to(c)                               # a tradition is a function
    tanner = Craft(
        name='tanner', title='Tanner', share=guess(0.035),
        emits=(Emission(name='nuisance', measures='Stench of work nearby', strength=0.6, reach=45),),
        home=TakePlot(form=STRIPS, house=TANNERY, needs=of_tanner,
                      only_where={'water': guess(0.2)},       # what they cannot do without: no place is an option without it
                      because='Hides need water, and the smell keeps other people away'),
    )

    home = TakePlot(
        form=STRIPS, house=HOUSE,
        needs={'near.heart': 4.0, 'steepness': -9.0, 'flood': -3.0, 'traffic': 0.4},
        lean={'land_value': 1.2, 'nuisance': -2.0},              # the rich add these, the poor take them away
        because='A place to live',                                # if nothing set the place apart. Else what decided is told
    )
    c.add(Households(name='household', title='household', crafts=(tanner,), home=home,
                     bidders=guess(3)))                     # who bid against the heirs when a house is worn out

    lane = CutLane(needs={'near.heart': guess(3.0)}, because='A lane into the backland')
    widen = WidenStreet(widths=(2.6, 4.4, 6.2, 8), walking=WALKING,
                        because='So many passed that the street was widened')
    back = BackToField(because='Nobody built here', left='Left empty', streets=guess(55), plots=guess(90))
    c.add(Body(name='commune', title='households together', aims=(
        Aim(name='frontage', project=lane, when=few_free_places(home, lane), patience=guess(3)),
        Aim(name='paving', project=widen, when=busy_streets(widen), patience=guess(2)),
        Aim(name='fields', project=back, when=nobody_uses(back), patience=guess(8)),   # streets nobody uses
    )))

    c.add(Body(name='ruler', title='ruler', aims=(
        Aim(name='frontage', project=lane, when=few_free_places(home, lane), patience=guess(9)),
        Aim(
            name='wall', patience=guess(125),                     # years they would go on without it
            project=Enclose(takes_in=guess(0.84), material='stone', title='Town wall', each=guess(3),
                            gate='{place} Gate', closed='The town is walled',
                            closed_note='It has {gates} gates. {inside}% of the houses are inside.'),
            when=above('wall.worth', 0.5) & at_least(households, 90) & none_stands(Wall),
            given=Given(earliest=1220, spread=80, odds=guess(0.78), because='The old date'),
        ),
        Aim(name='unwall', project=TakeDown(because='Cannon', draws=Draws(households=95, per_year=1.1)),
            when=below('wall.worth', 0.5) & stands(Wall), patience=guess(62)),
        Aim(
            name='seat', patience=guess(42),
            project=Stronghold(title='The hall', away=guess((85, 220)), centre_of=(POWER,),
                               buildings=(CompoundBuilding(use='keep', material='stone', floors=3,
                                                           parts=((-9, -6, 16, 14),), years=guess(8)),),
                               draws=Draws(households=guess(35), per_year=guess(0.4))),
            when=at_least(households, guess(10)) & none_stands(Hall),
            given=Given(earliest=1060, spread=50, odds=guess(0.93), because='When lords built here is not known'),
        ),
    )))
    return c
```

**Great works** (5.1) are long projects: each is begun in one act and built in parts, each in its years, and
counts only when it is whole (`none_stands` asks only for finished things). The old events are wants of the
body that made them, with the old date given (`Given(earliest, spread, odds)`: `odds` is the share of towns
in which it is wanted at all) and a cause that waits for the town (`at_least(households, 28)`). A stronghold
(`Stronghold`) takes a ring on high ground near the heart and lays a way up; an open market place
(`OpenSquare`) widens the street at the heart, with a street round it; a bridge (`BuildBridge`) goes up an
arch at a time at a crossing over water, and then nobody waits there and those who go over it come more
often (`traffic`). Each may say how many more households live in the town once it stands
(`draws=Draws(households=..., per_year=...)`), the old `attract`.

**A town wall** (5.2, `Enclose`) goes round the houses nearest the heart on foot, `takes_in` of them, and up
a stretch at a time (`stretch` metres in `each` years), each with a gate for each main street that crosses it
(`gate='{place} Gate'`, named after where the road leads) and a postern for the others. It counts only when
it is closed: `none_stands(Wall)` and the fields `wall.inside` and `wall.outside` (`fields=WALL_FIELDS`). A
street laid through it later opens a postern at once; `OpenGate`, with `ungated_streets`, is the standing
want for any crossing that is left. `TakeDown` ends the wall and lays a ring street on its line (the field
`ring`). `TearDown` ends it and lays nothing: a conqueror's (5.9b), who is an actor of the culture and reads
the context's condition `army`: `above('army', 0.5) & stood_for(Wall, 25) & never_gone(Wall)`. A first wall
asks `never_gone(Wall)` too, and a wall built again after one was lost asks `gone_for(Wall, 40)`.

**A coast** (5.6, 5.7, 5.9). A site with a landing (`Landing`, a feature of the ground) provides `LANDING`; a culture asks `site.has(LANDING)` for its forms by the sea, and the field `landing` weighs nearness to it. What nature does there is a process of the site, which sees the ground only: `harbour.Coast(processes=(harbour.Silting(earliest=1240, latest=1560), harbour.SeaTakesLand(earliest=1230, latest=1680)))`. When each may begin is the scenario's to say. The landing follows the shore as it moves, and what stood on ground the sea took ends. The merchants want a quay, as great works are wanted:

```python
quay = BuildQuay(because='Ships can lie alongside', draws=Draws(households=guess(70), per_year=guess(0.5)))
c.add(Body(name='merchants', title='the merchants', aims=(
    Aim(name='quay', project=quay, when=at_least(households, guess(25)) & no_quay_serves(), patience=guess(47.5),
        given=Given(earliest=1090, spread=70, odds=guess(0.95), because='The old date')),
)))
```

It is a works: its front goes up a stretch at a time (`stretch` metres in `each` years), and only with the last is the water behind filled in, its street laid, and does it serve. One aim gives the first quay and a new one whenever none serves (silt left it dry, or the sea took it); only the first draws. **Places overseas** are named by the travellers, `Wayfarers(..., overseas=('Varrenholm', 'Lisk'))`, and weighed by the context, `Context(..., overseas=(1.2, 2.4))`, as `nearby`. Those who come by water come ashore at the landing in use, the quay that ships reach, and come as often as the access by water lets them. Where nobody may build along a quay, `BuildQuay(..., plots=False)`. A waterfront that moves out, a new quay further out that buries the old one, is `BuildQuay(..., in_front=True, out=guess((32, 46)))`, wanted once a quay has stood a while: `stood_for(Quay, guess(60)) & never_gone(Quay)`. A wall that runs on along the shore and closes, with a gate to the landing, is `Enclose(..., sea_gate='Bab al-Bahr', at_least=guess(0.6))` (5.10).

**What is told** (5.3). Every act that changes the town is told in the log by the words of whoever did it: a project's `told`, `note` and `short` (the mark on the time line). A process of the site or a shock of the context is told only if it has a `Telling`, the words of the old event, with those for when it hit nothing:

```python
told=Telling(title='The sea takes part of the town', note='Houses it takes, ground and all: {lost}.',
             title_none='The sea takes a strip of shore', note_none='No house stood there.', short='Land lost',
             closing='Part of this town lies under the sea. Can you tell where the shore was cut?')
```

A process may quote `lost` (houses and shops it took) and `metres` (how far the shore moved in); a shock `households` (how many went or came), `before` (how many there were) and `percent`. `every_time=False` tells only the first, as silt that begins to settle. The **closing question** is that of the last act told that has one (`closing` of a `Telling`, of `Enclose` and `TakeDown`, `closing_again` of `BuildQuay`), or else the scenario's `closing`, or the culture's. One that hit nothing asks nothing. A compound's mark is minor, and gives way to the others on the time line. Which part an act is from (culture, site or context) is known by who did it, and the viewer says so.

**Households lost at one blow** (5.5). A context's shock, as the old `depopulate`: it comes once at most, in its years, to a town of `least` households, in a share `odds` of towns, so often a year. Who is hit goes by `exposure`, fields of a home with weights, and `evenly`, what every home counts besides; the context names what makes a home exposed, and common code looks up who that is. Their houses stand empty; what becomes of them is the culture's (wear, `JoinPlots.empty`, `BackToField.plots`). Fewer come after: the curve of arrivals is lower by those lost and those still to come, made up over `recover` years but for the share `lasting`:

```python
PLAGUE = Depopulation(name='plague', title='the plague', because='Sickness came up the road with the traders',
    earliest=1340, latest=1600, least=80, odds=guess(0.58), each_year=guess(0.0082), share=guess((0.25, 0.5)),
    exposure={'density': guess(0.6), 'flood': guess(0.4)}, evenly=guess(0.75),
    recover=guess((80.0, 160.0)), lasting=guess((0.0, 0.9)), told=Telling(title='Plague', note='...'))
context = Context(..., shocks=(PLAGUE, Arrivals(...)))
```
**Fire, storm and earthquake** (5.4). A fire is the culture's, for how well their houses burn is their own: `Culture(..., harms=(Fire(earliest=1200, latest=1720, houses=guess(100), weighs={'density': guess(1.0), 'fire_risk': guess(0.3)}),))`. It is handed what is built and a score of each house by `weighs`, and nothing of people; it begins among the likeliest, spreads with the wind, and stops at water and at a closed wall. A storm and an earthquake are nature, processes of the site that see the ground only: `harbour.Storm(earliest=1180, latest=1700)` in the coast's `processes`, and the dry valley's `river.EARTHQUAKE`, whose years a scenario sets with `changed(river.dry_valley(), river.EARTHQUAKE, earliest=1522, latest=1760)`. What gives way first is a word that the blow names and a material has: `Material(..., burns=True)`, `Material(..., weak=True)`. Who loses a house to a blow keeps the plot, and builds again after `Households(rebuild=...)` years, choosing what gave way less by the material's `after_loss`. Each is told by its `Telling` (`Fire(..., told=Telling(title='The great fire', note='Houses it takes: {lost}.', ...))`). A blow of nature may take people too: a `Harm` with `takes`, a map of the chance that whoever has a home in a cell is lost, as the storm's surge drowns some on the lowest shore; its telling may quote `gone`, how many.

**After a loss** (5.8). Nothing in a pack says "after the sea". What follows a loss is wants that are always there, and every people has them without writing them: a way out from a house, and a way to a yard or a hall (`way_to_yard`), that no street reaches; a home only where a street leads out; travellers who find no way round go through the plots; a heart that is lost is found again, which is told (`FindHeart(told_again=..., note_again='It lies {metres} m from where it was.')`); a market place opened again has its own words (`OpenSquare(told_again=..., note_again=...)`). A culture may say what share of those whose plot the ground took leave for good: `Households(gone_for_good=guess((0.3, 0.8)))`, the old `drown.leave`, drawn for each loss. The town is that many smaller for good.

**Compounds and kinds of centre** (4.3b, and after 4.9b). A body founds a compound when households are unserved by its kind of centre: `unserved(mosque, serves=source(115, ...), reach=guess(400))`, the first of `centre_of`. A pack may make kinds of its own, `CentreKind("centre.baths", "a bathhouse")`: people walk to them and are unserved by them, but they have no field. One for the whole town is `unserved(great_mosque, most=1)`: wanted as the town grows, by `serves` households, until one stands.

**Small shops** (task 4.7) are let by whoever laid them out, to the trade that bids most for each, while it has fewer than its share. A row of them along the busy streets near the heart is a market; a compound may have them round its yard (`FoundCompound(shops=Booths())`). The Maghreb's suq would read:

```python
SHOP_TRADES = (
    ShopTrade(name='bookseller', use="bookseller's shop", share=guess(0.1), needs={'near.faith': guess(4.0)},
              because='Scholars and readers come to the great mosque'),
    ShopTrade(name='shoemaker', use="shoemaker's shop", share=guess(0.25), needs={'traffic': guess(0.6)},
              because='Slippers sell to everyone who passes'),
)
suq = ShopStreet(title='Suq', form=COURTYARDS, reach=guess(105), centre_of=(TRADE,), walking=WALKING,
                 because='Rents from shops pay for the mosque')
let = LetShops(trades=SHOP_TRADES, materials=MATERIALS, because='The shop goes to who bids most')
c.add(Body(name='waqf', title='the endowment of the great mosque', aims=(
    Aim(name='suq', project=suq, when=at_least(households, 60) & none_stands(Market), patience=guess(62),
        given=Given(earliest=920, spread=80, odds=guess(0.95), because='The old date')),
    Aim(name='letting', project=let, when=empty_shops(let), patience=guess(0.5)),
)))
```

And a scenario:

```python
from townkit.author import MapSize, Scenario
from packs.contexts import medieval_europe
from packs.cultures import northwest_europe
from packs.sites import river

scenario = Scenario(
    name='River town',
    size=MapSize(width=1500, height=1100, cell=5),
    site=river.green_valley(),
    context=medieval_europe.context,
    peoples=(northwest_europe.culture,),
    first=1000, last=1750, turn=5,
)
```

The last line has the defaults, and may be left out. `peoples` holds functions, since a culture depends on the site. There is one so far; several come with the towns that have more than one people.

**Trade on the roads** is the context's: `Context(..., trade='trade')` names one of its conditions, which multiplies all who pass on the roads, whichever way they come. It swells the traffic in the streets, and so what is paved and what land is worth; it wears no new road. A route's own `condition` says how many come by that one route.

**Lists are tuples.** What a constructor was given cannot change behind its back.

**A name on the command line** is that of a file in `packs/scenarios/`, which holds one `scenario`. A path or a module with dots will do too. In code, a pack is imported.

## Changes on top

A change names the thing itself, imported from the pack that made it. What a function made is found by its class and its name.

```python
def culture(site: Site) -> Culture:                        # in a scenario, or in a culture that varies another
    c = northwest_europe.culture(site)
    c.change(northwest_europe.TIMBER, lasts=(60, 140))
    c.change(c.find(Craft, 'tanner'), title='Tanner by the river')
    return c


context = changed(medieval_europe.context, medieval_europe.TRADE, before=0.5)
```

It changes wherever the thing is used, and what the packs hold stays as it was. The new numbers are checked as the first were, when `check` runs. The type checker finds that a part is not there (`TIMBR`), but not a wrong keyword.

## Who finds which mistake

| | The type checker | `check` |
| --- | --- | --- |
| Wrong keyword, missing argument, wrong type, a name or a pack that cannot be imported, a missing `return` | Yes | Yes, with the nearest name |
| A keyword of a change; a number out of range; a name inside a text (field, material, condition, a word in braces); a name used twice; a need that the site cannot answer; a sentence that nobody reads; two plot forms; too few names; a route with no way in; an import that a pack may not make | No | Yes |
| A number that is allowed and makes no sense; a sentence that is not true; a condition that never comes about | No | No. That is for `try`, `look` and a reader |

## Where the line lies for logic of its own

`townkit.author` holds what describes, and what a site needs to make a land. It has no world and no transaction, so a pack cannot write a project or a view with it. The first that must is a project of a culture (task 4.8), and then a view (5.5). They get a second module, `townkit.author.making`. It is kept apart so that a pack that only describes neither sees nor needs it.

**`making`, as built in 4.8.** It holds the bases (`Project`, `Case`, `Options`, `Chosen`, `Cause`, `Lack`, `Places`, `View`; `Field` and `CutLane` are in `townkit.author`) and what these are handed (`Transaction`, `Ask`, `Ground`, `Reason`), the kinds a project makes (`Road`, `Plot`, `Building`...), the bases a pack is likely to build on (`PlotForm`, `Frame`, `InATown`, `Target`), and a few helpers for maps and shapes. A culture may not import numpy or shapely, so whatever it needs of these is a named helper here: `numbers`, `rows_of`, `distance_to_lines`, `clear_of` (which places keep some metres from things of some kinds), `facing_streets`, `nearest_of`. Its docstring shows how a project, a cause, a field and a view are written. The first pack to use it is `packs/cultures/maghreb/dead_ends.py`: the project `DeadEnd` (a `CutLane` that ends blind, laid out by the households, and that a closing lot ends) and the field `privacy`. A culture hands in a field of its own by `Culture(fields=(Privacy(),))`.

```python
from townkit.author import CutLane, guess, param
from townkit.author.making import Frame, PlotForm, Road


class DeadEnd(CutLane):
    """A lane that ends blind, laid out by the households who will live on it, and owned by them."""

    longest: float = param(guess(62), "metres", "the longest a dead end may be")

    def may_join(self, road: Road) -> bool:        # a hook of `CutLane`: which streets it may begin from
        return road.closed < self.branches

    def frames_on(self, form: PlotForm, line, rng) -> list[Frame]:   # its lots, and one that closes it
        return form.frames_along(line.reverse(), rng, self.setback, blind=True)
```

**What had to change in `common/` to let it in** (the kernel and `model/` were not opened): a road may say how near plots stand to it (`Road.setback`, `Road.keep`); a plot form lays frames along any line (`PlotForm.frames_along`, with a setback and whether the line ends blind); `CutLane` has two hooks (`frames_on`, `may_join`); a house form may place its door (`HouseForm.door`); a culture may bring fields (`Culture.fields`). Each is a hook with a default that leaves other towns as they were. Since the simplification before phase 5, `CutLane` builds on `LaysWay` (`common/lay_way.py`), what every way laid to a street shares, and has a third hook, `cut_along`, for how the lane is laid once its line is planned: `DeadEnd` lays one street, owned, round the plots, and no longer writes `carry_out`. That a culture cannot import numpy is met by helpers in `making`, which grows by one name when a pack needs one; whether that stays small is to be seen in 4.9 and 5.5.

## Rules of style, for packs

- A pack *describes*. Its top-level function builds and returns one object, and does nothing else: no reading of files, no clock, no random draws.
- Logic goes in a class (a project, a process, a field), in its own file in the pack, with a docstring that says what it does and what it needs.
- One statement to a line. Full names. Keyword arguments for every number.
- A number has a unit in the vocabulary, not in a comment. A number without a source is a `guess()`.
- Words that go on records are written where the thing is described.
