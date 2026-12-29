# Phases 4, 5 and 5b: notes and questions for the user

The user asked on Dec 29, 2026 for as much as can be done of phases 4, 5 and 5b without stopping, and to review it all at once at the end. This page gathers, task by task, what the user should look at, what was decided on the way that is theirs to confirm or undo, and the questions that waited.

Decisions taken on the way are marked **taken, to confirm**. Each says what was chosen, why, and what the other way would have been.

## Before 4.5

- **Lanes cut by a craft for itself** keep a margin of 0.8 (`Craft.way_margin`), while lanes for homes have 0 (row 393). The same reasoning may hold for both. To look at with the crafts in 4.9.
- **The weights a lane chooses its place by** (`near.heart` and depth) do not weigh steepness, and were set in 4.1 as guesses. To look at with the research.
- **Missing behaviour, from the research** (the user agreed): plots on the main street split, building in the market place, and a lord or council who lays out a whole street at once. They belong to 4.5, 4.6 and 5.1.

## Task by task

### 4.5 Land value, the lean of rich and poor, a plot changing hands

- Picture: `looks/river-town-1-1500-land_value.png` (in the chat). Land is dearest along the long east street to St Mary's. The heart is middling: tanners stand by the river next to it and give off nuisance, and its ground floods.
- Rich and poor sort by land value about as strongly as in the old towns, or more (means against land value +0.68 to +0.71; without the lean and the bidders, about 0). The richest fifth live a median 113 to 262 m from the heart, the poorer half 245 to 358 m.
- **Taken, to confirm:** `traffic` in land value is 0.2, not the old 0.1. It is set from the research (Gloucester and Hull), and marked a guess with its working in the pack.
- **Proposed, not done:** value falling as a power of distance, measured from a busy point (the market and the crossroads, 5.1), not by nearness on foot to the heart. Plots near the market split along the street (4.6).
- **Odd, not looked into:** lanes cut for homes fell in seed 1 from 11 to 4 with this task (seed 2: 8 to 7, seed 3: 2 to 3).
- Some 625, 623 and 293 plots changed hands over 750 years in seeds 1 to 3. Only a worn house is bid for. Heirs who are outbid leave the town, as in the old code.
