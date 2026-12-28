# Backlog: ideas beyond the next three sprints

Dec 27, 2026

Points that came up while planning sprints 1a to 1c and are not in any of them, and since Dec 28 what sprint 1a left open. Nothing here is decided. What is done says so. Cultures and sites have their own list in `more-cultures-and-sites.md`.

## Better stories

From the trial in `planning/what-makes-a-good-town.md`: most events are separate episodes, and medinas go quiet for centuries at the end.

- **Events that answer earlier events.** The harbours do this best: silting leads to a new landing or to decline. Candidates: after a plague, empty plots are bought up by one rich family or a new institution; after a fire, a rule that houses be of brick or stone; after the wall comes down, a fight over who builds on its ground.
- **Something for the quiet centuries.** The medina has four eras and seven events for 1100 years, and the last event cannot start after 1760. Changes of rule, new trade goods and new institutions would fill it, and all are context.
- **A context that asks a culture to build.** "War is coming" is context; whether that means a wall, a citadel or a tower on each house is culture. The context would raise a need such as `defence`, and the culture's own events would answer it. Events ask about the state of the town since sprint 1a, which is a first step.
- **Named people and families.** In Bukhara a rich resident who paid for a mosque gave a quarter its name and split it from its neighbour. A family that lasts several generations could tie together a house, a mosque and a street.
- **Telling whether an event visibly changed the town.** Unsolved. Counting records begun and ended around its date was too crude.

## Land that changes

*Done in sprint 1a:* a site can take ground, give ground and change how well it is reached, and the town deals with it (`rivertown/losses.py`). Only the coast does so yet. Next could be a river that shifts its course, a landslide, a pass closed by snow. Later, what people do to the land without meaning to: woods are cut, so the bay silts up or the slope slides. That would tie a town's growth to its own trouble.

## More flexible towns

- **What is under a town.** Quarries, wells, cellars, crypts and sinking ground, and whether the redesigned architecture could carry the dungeon: [underground-and-the-redesign.md](underground-and-the-redesign.md).
- **Two centres.** A Greek town has an agora and an acropolis; Alexandria had its harbour and its palaces. Today a town has one `heart`, and every household walks to it. Roles (sprint 1a, done) allow several features of one kind, but not two places that people walk to.
- **Plot forms that vary across the map.** Needed for a Greek grid beside an Egyptian town, or walls between quarters. Today the plot form belongs to the whole town at one time.
- **Grids fitted to a slope.** At Priene the grid was not turned: cross streets became stairs and the ground was terraced. That needs steps as a kind of street, and terraces.
- **Ground that rises** as buildings fall and are built over: the Ark of Bukhara stands on 20 m of its own debris, and Egyptian towns rose 0.2 to 0.6 m a century.
- **A town that moves.** After 1220 Samarkand and Merv were rebuilt beside their old sites. `succeed` lets a new people choose a new centre, so the pieces are partly there.
- **Institutions that grow in place.** Egyptian temples added courts along one axis for centuries. Today a compound is built once.
- **Water that is used up.** Shares in an oasis channel were property, sold and inherited, apart from land. No source ties them to where people built, so this would be for story, not for the plan.

## Known faults

From the handovers of sprint 1a. The towns they are in are listed in `tests/known.py`.

- **Streets with no gate** (`gate`). A wall opens no gate within 45 m of another, so the second street is walled up, though people still use it. Millcaster, Marsa as-Sarw, Ras al-Qasab, Stancester.
- **Houses with no way out** (`emptied`, `rerouted`, `abandoned`). A street that nobody lives on is given up, also where people further along have no other way out. The same happens when travellers find another way. Stancester, Millcaster, Aldcaster, Ras al-Qasab.
- **A lost bridge is not built again**, and the trade it drew is not taken back. Sprint 1b may answer this with its reasons to rebuild.
- **Streets through water after a planned wall.** If `wall_grid` builds a gate on a street that was lost, travellers may be led through the water to it.
- **Texts that speak of what a town never had.** A hamlet on a coast is asked to "Click the quay", and the storm's words speak of a quay too. The closing question of a scenario needs a second one for a small town, or a condition.
- **Two events called `decline`**, in the context `roman-west` and the site `harbour`. Romans on a coast are refused until one is renamed.
- **People who come later answer for older things.** Such as whether an old plot is too wide (task 3, the table in its handover).
- **A shut road still counts as busy** for `market_street`, which asks for the traffic of the first years.
- **Agents that do no better than chance** at one of their strong needs: churches, and the great mosque and the bathhouses of the medina, among others (`SENSELESS` in `tests/known.py`).
- **A town that empties can go on growing.** `dwindle` takes the households of its day, but what is still to come by `[growth]` comes all the same. Sprint 1b takes `dwindle` out.

## Checking and tools

- **Keys the loader does not check.** `docs/scenario-format.md`, section 3, marks the tables: the top of a scenario, `[map]`, `[growth]` but for `max_houses`, `[rock]`, the values of `[materials.*]`, extra lists in `[names]` and their length, and `when`, `yard`, `buys`, `facing`, `sway`, `scale` and `buildings` of a public building. A misspelt optional key there is passed over without a word. The guide's list of these keys comes from the scenario files, so a check would give it a better source too.

- A page that opens each viewer town and reports errors in the browser.
- Timing in the generator, and three small clean-ups that save time: `planning/sprint-testing-and-speed.md`, tasks 8 and 9.
