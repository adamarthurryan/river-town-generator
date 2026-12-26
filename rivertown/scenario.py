"""A scenario is one TOML file holding everything about a town that is data, not code:
map size, dates, growth, plots, agents, settings and the layers that change them, materials, names and the event list."""
import os, tomllib
from . import events, fields, layers

DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scenarios', 'rivertown.toml')


def load(path=None):
    with open(path or DEFAULT, 'rb') as f:
        sc = tomllib.load(f)
    sc.setdefault('events', []); fields.check(sc['agents'])
    for name, a in sc['agents'].items():
        if a.get('project', 'compound') != 'compound': raise ValueError(f'agent "{name}" has an unknown project "{a["project"]}"; the only one is "compound"')
    layers.check(sc)
    events.check(sc)
    return sc
