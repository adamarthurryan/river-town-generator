"""Problems the rules find in today's towns, by the id of the record at fault. They are faults of the generator, not of the rules: do not loosen a rule to be
rid of one. A problem that is not listed fails the tests. So does one that is listed and no longer there: take it off, and look at why it went.

Saved towns are named as in web/, grown ones as "scenario seed". What is behind each kind is in `causes`."""

causes = dict(
    gate='raise_wall opens no gate within 45 m of another, so the second street is walled up, and people still use it',
    emptied='past.empty_streets gives up a street nobody lives on, also where people further along have no other way out',
    rerouted='past.wear gives up a track when travellers take another way, also where houses stand on it, and names the nearest street as theirs, however far',
    abandoned='Town.abandon gives up a lane nobody lives on, also where another street or a compound has no other way out')

KNOWN = {
    'marlhaven': {'gates_in_walls': [699]},                                    # gate: the lane meets the wall twice, 18 m apart, and has one gate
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


def differences(town, rule, problems):
    """What the list does not say about the problems one rule found in one town, as lines of text."""
    problems = list(problems); listed = set(KNOWN.get(town, {}).get(rule, [])); return [f'new: {p.year} {p.text}' for p in problems if p.id not in listed] + [f'listed in known.py but gone: record {i}' for i in sorted(listed - {p.id for p in problems})]
