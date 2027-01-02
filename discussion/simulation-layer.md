# The simulation layer, and what belongs in it

Jan 2, 2027. Raised by the user on a voice call. **Not decided.** Written from the record of the call, which was machine-heard and not checked. Points marked *suggested* came from the voice assistant, with what the user said back.

The simulation layer is the third of the software [layers](layers.md), above fundamentals and maps.

## The crux

- **The bottom layers are low risk.** Maps and geometry are a matter of technical work. The risk there is only in doing it well.
- **The simulation layer is the crux of the project.** It must be general.
- **It may come out too thin.** If it is so general that it says nothing, everything is pushed up into the layers above. Then there are in effect no layers, and the idea of layers breaks down.
- **So the top layers need to be made clear.** A robust understanding of the simulation layer is the key.
- **Concrete examples are needed.** They should sketch where each thing goes among the layers and how it all relates.
- *Suggested, not answered:* a test. The simulation layer earns its place if it owns the rules that nothing above can break.

## Projects belong in the simulation layer

The user: if there is such a thing as a project, the concept has to be part of the simulation layer. This adds to the project point in [agents and time](agents-and-time.md). Whether there are projects at all is still open there.

*Suggested, not answered:* a project is a claim on a region of the map, an owner, a measure of progress, and a course of life: active, stalled, abandoned or complete. The town model only says what kinds of project there are and what they cost.

## Resources: the abstract idea belongs there too

The user asked whether labour belongs in the simulation layer, and other resources.

*Suggested:* split it.

- The mechanism is in the simulation layer. A resource is a quantity that can be held, spent by projects, and never overspent. The engine holds that rule.
- Which resources there are, such as labour, stone or money, belongs to the town model.
- How they are shared out belongs to the town model or the culture.
- A test: would a quite different simulation, such as a forest, still need the concept?

The user agreed: the simulation layer handles the abstract concept of resources.

## Resources: pools, holders, and the map

Later on the same call.

- **Not an inventory.** One picture: wood is gathered, so it leaves the map, is held by an agent, and is spent on an action. The user feels this is not the right direction. Resources should be more abstract.
- **A pool, or held by agents, or both.** There could be a global pool of a resource. There could be resources held by single agents. Both may exist.
- **Accounts.** *Suggested:* every resource sits in an account. An account belongs to an agent or to the town as a whole. The map feeds accounts through calculated layers, so forest cover sets a supply of timber and nobody gathers logs. The user: that makes sense; a resource can be calculated from the map.
- **What the simulation layer does.** It has the notion of a resource. It checks that resources are to hand and takes them away when spent. How much there is of each is worked out in the layer above. See [scenarios](scenarios.md).

## An example: a cathedral, traced through the layers

*Walked through by the voice assistant at the user's asking. The user answered only the question at the end.*

1. **Fundamentals.** The polygon of the footprint. The test of overlap that says the site is free.
2. **Maps.** The footprint is a feature in the buildings layer. The layer gives out a change region, and distance and desirability repair themselves around it.
3. **Simulation.** The church sits on the clock of events. It wakes, reads the map and proposes "claim this site", then later "work a year". The engine applies each atomically.
4. **The town model.** It knows what a cathedral is: what labour it costs, and who may build on whose land.
5. **Culture.** Why this church wants one, where, and ahead of what.

The question it raised was where the project belongs. The user's answer is above.

## What the simulation layer holds so far

As the voice assistant summed it up: agents, the clock of events, atomic actions, claims, projects, abstract resources. Of these the user has placed projects and abstract resources there. The rest are from the earlier notes, and none is decided.

## Open

- More examples traced through the layers, and a second kind of simulation to test the boundary.
- What else the simulation layer must own so that it is not too thin.
- Whether a resource is spent only by projects, or by single actions too.
