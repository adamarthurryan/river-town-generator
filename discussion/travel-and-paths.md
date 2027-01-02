# Roads, paths and the cost of travel

Jan 2, 2027. Raised by the user on a voice call and in what they said after it. **Not decided.** The call is written from a record that was machine-heard and not checked. Points marked *suggested* came from the voice assistant, with what the user said back.

## The question

At what level does the architecture know of roads and paths? That regions are connected seems fundamental. "Road" seems too particular.

## Two examples

- **A village.** Roads pass through it to the edges of the map. Lanes are built off them, and houses on the lanes. Roads grow and change; some are made and some abandoned. How near two points are goes by the roads, because the cheapest way is most often along them.
- **A dug-out complex.** Dwarves dig chambers under the ground. There is no road. The way between chambers comes from the shape of the open spaces.

A third was named in passing: a palace or large building that is built bit by bit.

## The points

- **Roads are not first-class.** *Suggested:* both examples are a cost of travel across space. A road makes crossing cheap. A chamber is open space, and rock cannot be crossed. "Road" is only a scenario's kind of feature. The user: that is what they were thinking. Making roads more first-class risks ruling out the cavern or the palace.
- **Pathfinding lives low down.** In fundamentals or in maps. *Suggested:* fundamentals has the algorithms; maps has the cost of travel and the distances worked out from it.
- **The scenario says what things cost; maps answers the questions.** The scenario gives the local cost of travel. Maps, with the algorithms of fundamentals, turns that into distance maps, or into something that can answer "how far is it from A to B?"
- **No single centre.** Agents will not measure everything from one point. There will be several such points. In general agents want the distance from A to B.
- **Nearest-something layers.** Agents may also want the distance to the nearest running water, or to the nearest dwelling. These would be map layers.
- **Near and far can both be wanted.** An agent may want privacy, and so a least distance. It may want closeness, and so prefer a small distance.

## Grid or shapes

The user's doubts about a grid of costs:

- **Thin things need fine cells.** A wall cannot be crossed, but a point close on one side and a point close on the other must both be reachable. A road may be only a line. The grid must be fine enough for both.
- **Fine cells cost more to work out.** And a big field does not need a cost on every pixel.
- So a vector form may make sense.

*Suggested:*

- The cost grid has no reference point; each cell says only how hard that spot is to cross. A distance field from one source, or a route between two points, is worked out from it. Going out and around a star shape comes out of that working.
- If agents ask for many routes from point to point, maps could also work out a network of junctions and links, and search that.
- A vector answer is a navigation mesh: open space cut into polygons, a wall as an exact edge, roads as links. A middle way is a quadtree, fine near walls and coarse in fields.
- Maps could promise only the questions, "cost from A to B" and "distance to the nearest water", and hide the form. Then a plain grid can come first and be changed later. The user did not answer this directly.
- The scenario says what things cost, not the form. Maps builds the cost map in whatever form it uses.
- A scenario could register a recipe at setup: a calculated layer, the layers it reads, and a function that works it out for a region.

## The user's question

Something is still not clear, or not spelled out. The scenario gives the local cost of travel at each point or feature. It needs a way to describe that and hand it to the maps layer. **What is that representation?**

## Ground, way and barrier

Suggested by the coordinator in answer to the question. The user: it makes sense, as the way to give the local cost of travel to pathfinding. **Not decided.**

The scenario does not hand over a cost map. It hands over a rule, written as code: given a feature of one of its layers, say what part it plays in travel. Three parts may be enough.

- **Ground.** An area with a cost for each unit of distance crossed. A field, a marsh, the floor of a chamber.
- **Way.** A line that is travelled along, with a width and a cost for each unit of distance. A road, a lane, a corridor.
- **Barrier.** A line or an area that cannot be crossed. A wall, a building, solid rock. A gate is a gap in it.

With the rule goes a default for where there is no feature: open ground for the village, barrier for the dug-out complex.

Where features lie over each other something must say which wins. One plain rule: a barrier wins, then a way, then ground.

Maps then builds what it likes from these: a grid, a mesh, a network. The three parts say what the shapes mean, which a bare cost on each cell does not. A wall with no thickness stays a wall, and a road with no area stays a road.

## How a change passes through

Said by the user on the call and after it. **Not decided.**

The scenario could define a function. It takes the stack of map layers and works out ground, way and barrier from it. Because it is a function on maps, it can work on a part of the map only.

The chain, as the user pictures it:

1. Something changes in a small part of the map. The changed region is sent out as an event to those that subscribe.
2. The working-out of local travel cost is one of them. It reads the changed region and updates that region of the local travel cost map.
3. The local travel cost map sends out its own changed region.
4. Distance and pathfinding, in the maps layer, subscribe to that, and update their distances.

**The last step is not local.** *The voice assistant:* a small change of cost can shift distances far off; a new road shortens journeys across the whole map. The user: the local change to the map makes only a local change to the local costs. It is the distance and pathfinding algorithm that has the wisdom and the data structures to answer it. The change may reach distant parts of the map, or it may not. There should be an efficient algorithm for this, of as low a complexity as can be had.

So the changed region that distance sends on may be much larger than the one it was given.

**The representation must suit the algorithm.** The user: whatever representation the scenario gives, make sure it is a good one for D* Lite and Lifelong Planning A*.

*From the coordinator's memory, not checked against a source:*

- Both algorithms work on a graph of nodes and links, each link with a cost. They are told which links changed cost, and repair only what that touches. A grid is one such graph; a mesh or a network of roads is another.
- So ground, way and barrier need not suit them directly. Maps must be able to turn ground, way and barrier into such a graph, and turn a changed region into a list of changed links.
- Each keeps its state for one search: Lifelong Planning A* for one start and one goal, D* Lite for one goal and a start that moves. Neither answers "from any A to any B" by itself. Many reference points would mean one search kept for each, and that has a cost.

## Open

- Which algorithm and data structure repair distances well after a local change of cost. D* Lite and Lifelong Planning A* were named in [map layers](map-layers.md); not looked into. Whether they serve A-to-B answers, and not only distance from one source, is not known.

- Whether three parts are enough. One-way travel, slopes and bridges are not covered.
- Whether cost is the same for every agent, or differs by who travels.
- Grid, mesh or network, and whether maps can truly hide the choice.
- Whether pathfinding is in fundamentals, in maps, or split.
- How dear it is to keep A-to-B answers up to date as the map changes. See [map layers](map-layers.md).
