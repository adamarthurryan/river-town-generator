"""Problems the rules find in today's towns, by the id of the record at fault. They are faults of the generator, not of the rules: do not loosen a rule to be
rid of one. A problem that is not listed fails the tests. So does one that is listed and no longer there: take it off, and look at why it went.

Saved towns are named as in web/, grown ones as "scenario seed". What is behind each kind is in `causes`."""

causes = dict(
    gate='raise_wall opens no gate within 45 m of another, so the second street is walled up, and people still use it',
    emptied='past.empty_streets gives up a street nobody lives on, also where people further along have no other way out',
    rerouted='past.wear gives up a track when travellers take another way, also where houses stand on it, and names the nearest street as theirs, however far',
    abandoned='Town.abandon gives up a lane nobody lives on, also where another street or a compound has no other way out')

KNOWN = {
    'marsa-as-sarw': {'gates_in_walls': [1178]},                               # gate: 41 m from one
    'millcaster': {'gates_in_walls': [1633, 1698, 1750], 'ways_out': [160]},   # gate; emptied
    'ras-al-qasab': {'gates_in_walls': [385], 'ways_out': [246]},              # gate: the lane meets the wall twice, 17 m apart, and has one gate; abandoned: the way up to the kasbah
    'stancester': {'gates_in_walls': [1745], 'ways_out': [267, 291, 308, 333, 348, 365, 369, 375, 387, 393, 418, 489, 496]},          # gate; emptied
    'aldcaster': {'ways_out': [431]},                                          # abandoned: the amphitheatre

    'medina 2': {'gates_in_walls': [504]},                                     # gate
    'medina-harbour 1': {'gates_in_walls': [8, 143, 145, 789, 1246, 1541, 1566, 1601, 1771]},                                         # gate; 8 is a main road
    'medina-harbour 2': {'gates_in_walls': [379, 625]},                        # gate
    'roman-grid 1': {'ways_out': [168, 172, 258, 353]},                        # emptied, in the year the tracks change as well
    'roman-grid 2': {'ways_out': [239, 267, 286, 275, 279, 288, 323, 344, 379, 385, 398]},                                            # emptied the first three; rerouted when the wall went up
    'roman-grid 3': {'ways_out': [295, 407, 461]},                             # rerouted when the wall went up; abandoned: 461, a compound
}

# Agents that stand no better than chance where their strong needs want them, over seeds 1 to 3 of a scenario (`sense.py`). One that is not listed fails the tests, and so does one
# that is listed and now clearly beats chance. In between, nothing is said: three towns are few. These are findings about the generator, so do not change a need to be rid of one.
SENSELESS = {
    'rivertown': {'church': 'churches would keep apart (sanctity), but nearness and density hold them in the middle, and free places taken at random lie apart anyway'},
    'harbour': {'church': 'as in the river town'},
    'medina': {'hammam': 'bathhouses would keep apart (bathing), but nearness and density bring them together',
               'great_mosque': 'one in a town. It goes to the heart, on flood land or not, though flood pulls more than nearness does',
               'perfumer': 'booksellers and cloth sellers bid for the same shops by the great mosque. Over eight towns it leans the right way, not clearly'},
    'medina-harbour': {'hammam': 'as in the medina. Over eight towns it does beat chance, on density',
                       'bookseller': 'some 10 shops in a town, and in town 2 others took those by the great mosque. Over eight towns it does beat chance'},
    'roman-grid': {'church': 'as in the river town'},
}

# The same for the new generator, by its scenarios in packs/scenarios/ (`sense.py --new`). Its fields are read when a place is chosen, and chance is what was left that day.
SENSELESS_NEW = {
    'medina': {'funduq': 'a compound chooses among 1 to 37 sites, and the price of the houses it must buy decides most choices, not its fields. The old chose among all free places',
               'mosque': 'as the funduq. Density and sanctity pull against each other too, as in the old towns',
               'hammam': 'as the funduq. The old one did no better either',
               'great_mosque': 'one in a town, chosen among 1 to 3 sites, by price. The old one did no better either'},
}


def senseless(scenario, rows, new=False):
    """What the list does not say about the agents of a batch, as lines of text. `new`: a scenario of the new generator."""
    from sense import verdicts
    found = verdicts(rows); listed = (SENSELESS_NEW if new else SENSELESS).get(scenario, {})
    return [f'new: {a} does no better than chance' for a, v in found.items() if v == 'no' and a not in listed] + [f'listed in known.py, but {a} {"beats chance" if a in found else "has no place in these towns"}' for a in listed if found.get(a, 'yes') == 'yes']


def differences(town, rule, problems):
    """What the list does not say about the problems one rule found in one town, as lines of text."""
    problems = list(problems); listed = set(KNOWN.get(town, {}).get(rule, [])); return [f'new: {p.year} {p.text}' for p in problems if p.id not in listed] + [f'listed in known.py but gone: record {i}' for i in sorted(listed - {p.id for p in problems})]
