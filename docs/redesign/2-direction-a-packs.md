# 2. Direction A: kernel and packs

**Keep today's model. Let a culture or a site bring code as well as data.**

## The idea

The turn stays as it is: nature, ageing, one event, compounds, a growth goal, settling, lanes. But each step that may differ between cultures becomes a **place to plug in**, with a small contract. The kernel ships a default for each. A pack may name another, from its own code.

A **pack** is a folder:

```
packs/northwest-europe/
    culture.toml        numbers, words, names, events: as today
    lanes.py            the strategies this culture brings
    forms.py
packs/harbour/
    site.toml
    site.py             the Harbour class, its fields, its verbs (quay, silt, drown)
```

What is in the kernel today because *somebody* needed it moves to the pack that needs it. `shore.py` goes to the harbour pack, `plan.py` to the Roman one, `past.py` to a pack of its own that a scenario with `[[then]]` uses.

## The places to plug in

| Place | Contract | Default | Others |
| --- | --- | --- | --- |
| `site` | Makes the ground, its features and ways in; `turn()` gives reports | | `river`, `harbour`, `oasis` |
| `field` | Places in, one number each out | The built-in fields | A pack's own |
| `plot_form` | Cuts a street edge into slots; shapes a house | | `strips`, `courtyards` |
| `settle` | Who of the newcomers takes which free place | Trades first, then richest first | By kin; by lot |
| `lane` | Where the next lane goes, who makes it, and whether it is closed | Deepest ground behind the streets | `dead_ends`, `planned_only` |
| `centre` | Where the heart is, and when it moves | Busiest dry point by the start | |
| `growth` | How many households are wanted this turn | The logistic curve | `livelihoods` (sprint 1b) |
| `material` | What a house is built of | Pull, supply and means | |
| `verb`, `condition` | As today | | |

In data, a strategy is a name and its numbers:

```toml
[lanes]
strategy = "through"
gap = 44
makers = { household = "under 60 plots", ruler = 0.25, "households together" = 0.75 }
```

## The five cases

**1. The tanner.** As today. `needs = { water = 2.4, downstream = 1.2 }`.

**2. Who cuts a lane.** The line `'ruler' if rng.random() < .25` leaves `town.py`. The strategy `through` reads `makers` from its table. The Maghreb names `strategy = "dead_ends"`, which is its own file and has its own makers (the neighbours). A people without a ruler leaves the ruler out.

**3. The wall.** As today: an event of the culture, with the verb `enclose`. The verb moves to a pack of walls that both cultures use.

**4. The storm.** As today: an event of the site with the verb `damage`. With the foundation's features, the site's own `turn()` could do it without an event.

**5. The oasis.** A site pack with `site.py`: the land, the channels as features, the fields `upstream` and `drawn_water`, the verbs for water that weakens. Nothing in the kernel changes, if the features of 1.6 are there.

## For and against

**For**

- The shortest road. Each plug is one refactoring, and `compare.py` can show that the towns did not change.
- Every culture file that exists keeps working.
- It answers the plain complaint: culture logic no longer sits in shared code.

**Against**

- **The plugs are where yesterday's cultures differed.** The next culture will differ somewhere else, and there will be no plug there. Each one found means opening the kernel again. The list above already has nine, and nothing says it is complete.
- **Strategies cannot be mixed.** Two lane strategies cannot both be at work in one town, unless a third is written that calls both. Two peoples in one town (sprint 1c, the stretch) want exactly that.
- **The model is still three models.** Households and compounds choose places by score. Events happen by date and chance. Growth follows a curve. They meet in one loop but share no idea, so there is no single answer to "why did this happen". The logic does not show through, because there is not one.
- **It keeps the limits of the model**: one heart, steered growth, one event in a turn.

A is a good *first half* of B. It is a poor place to stop.
