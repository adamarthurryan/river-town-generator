"""Layers: things that hold for a while and change how the town builds, such as a technique or a market in land.
Each has a start, perhaps an end, and the settings it changes. The code asks for a setting's value at a date,
and never for the date itself."""
import zlib
import numpy as np

NEEDED = {'id', 'title', 'start'}; KEYS = NEEDED | {'kind', 'marks', 'full', 'end', 'spread', 'sets'}


def flat(d, at=''):
    """Nested tables as one, with dotted names: {'plot': {'merge_rate': 0}} gives {'plot.merge_rate': 0}."""
    out = {}
    for k, v in d.items(): out.update(flat(v, f'{at}{k}.') if isinstance(v, dict) else {at + k: v})
    return out


def age(l): return l['start'], l['id']
def holds(l, t): return l['start'] <= t and ('end' not in l or t < l['end'])


class Layers:
    """Layers as they reach one town. Each arrives up to `spread` years early or late, in whole turns,
    drawn from the seed and its own id only: adding, removing or moving a layer leaves the others alone."""
    def __init__(self, settings, layers, seed, step, more=()):
        self.base = flat(settings); self.all = {}
        for l in layers:
            by = step * round(np.random.default_rng([seed, 7, zlib.crc32(l['id'].encode()), *more]).uniform(-1, 1) * l.get('spread', 0) / step)
            self.all[l['id']] = {**l, 'sets': flat(l.get('sets', {})), **{k: l[k] + by for k in ('start', 'full', 'end') if k in l}}
        self.order = sorted(self.all.values(), key=age)          # a later layer goes over an earlier one

    def holds(self, id, t): return holds(self.all[id], t)

    def value(self, name, t, *others):
        """A setting at a date: its default, changed by each layer that holds, here or in `others`. A number moves evenly from `start` to `full`."""
        v = self.base[name]
        for l in sorted((l for o in (self, *others) for l in o.order if name in l['sets'] and holds(l, t)), key=age):
            to = l['sets'][name]; v = v + (to - v) * min(1, (t - l['start']) / (l['full'] - l['start'])) if 'full' in l else to
        return v


def check(sc, known):
    """Stop on anything misspelt or missing, before the town is grown. `known` are the settings there are (`mechanisms.neutral`)."""
    base = flat(sc.get('settings', {})); ids = set()
    def unknown(where, names):
        for k in names:
            if k not in known: raise ValueError(f'{where} an unknown setting "{k}"; the settings are: {", ".join(sorted(known))}')
    def numbers(where, sets):
        for k, v in sets.items():
            if type(v) not in (int, float): raise ValueError(f'{where} sets "{k}" to {v!r}, which is not a number')
    unknown('[settings] has', base)
    numbers('[settings]', base)
    for l in sc.get('layers', []):
        if missing := NEEDED - set(l): raise ValueError(f'layer "{l.get("id", "?")}" has no {", ".join(sorted(missing))}')
        name = f'layer "{l["id"]}"'
        if odd := set(l) - KEYS - {'part'}: raise ValueError(f'{name} has an unknown key "{sorted(odd)[0]}"; the keys are: {", ".join(sorted(KEYS))}')
        if l['id'] in ids: raise ValueError(f'{name} is there twice')
        ids.add(l['id']); sets = flat(l.get('sets', {})); unknown(f'{name} sets', sets)
        numbers(name, sets)
        if not l['start'] < l.get('full', l['start'] + 1): raise ValueError(f'{name} is full before it starts')
        if not l.get('full', l['start']) < l.get('end', float('inf')): raise ValueError(f'{name} ends before it is there')
