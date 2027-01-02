# The engine and the scenarios

Jan 2, 2027. Raised by the user on a voice call and in what they said after it. **Not decided.** The call is written from a record that was machine-heard and not checked. Points marked *suggested* came from the voice assistant, with what the user said back.

## The points

- **The bottom three layers are fixed.** Fundamentals, maps and simulation. *The voice assistant called these the engine.*
- **Above them are scenarios.** The upper layers describe the different scenarios. They are modules that can be run through the simulation.
- **What is in a scenario.** For a town, the user named:
  - the cultural values;
  - the size of the map;
  - maybe ideas about the particular geography of the map;
  - the code for the different agents;
  - the code that makes the models of their different kinds of building;
  - the making of the first terrain.
- **The split inside a scenario is about reuse.** *Suggested:* do not force a split yet. A scenario could be a bundle of parts. The split matters only for reuse, so let a second scenario show what two cultures really share. The user agreed.
- **Parts should plug in separately.** The user wants to mix and match. The making of terrain should be its own pluggable module, apart from building styles, economic values and the specifications of agents.
- **Terrain needs only the maps layer.** The making of terrain probably uses just the maps layer, and not the simulation layer. The user said so after the call, with "probably".
- **This is not a fundamental part of the architecture.** The split inside a scenario is only how the code is laid out. (Heard as "how the codes are experienced"; the coordinator's reading.)

## The fourth layer: what is measured

This is the layer just above simulation. It was called the town model before. The user tried the name "economy" and is not sure of it.

- **Much of it is calculated from the maps.** The user's examples, given loosely:
  - the supply of wood, from forest cover;
  - labour, from the number of buildings;
  - some measure of trade, from buildings to do with trade.
- **Some things build up.** Not every value is worked out afresh. Some carry over from turn to turn, such as wealth.
- **It could hold cultural values too.** Such as nearness to a church. The user called this not a great example. The thought is a desirability layer calculated from the map, which sways what agents choose: an agent prefers a building site of high desirability.
- **Measured and valued.** *Suggested:* the fourth layer is what is measured: flows of resources, stocks, and ingredient layers such as distance to a church or to water. These are shared facts about the town. The culture layer is what is valued: each culture's agents weigh the ingredients in their own way. The user: that makes sense.
- *Suggested, not answered:* flows and stocks. A flow is calculated from the map. A stock builds up. With a clock of events no global tick is needed: a stock is its rate times the time gone by, settled when someone looks.

The user then moved to the wider frame above, where the split among the upper layers is a matter of reuse. So how firm the line between "measured" and "valued" is stays open.

## Open

- The name of the fourth layer.
- Which parts of a scenario are pluggable, and what each must give the others.
- Whether "measured" and "valued" are two layers, or two parts of one scenario.
