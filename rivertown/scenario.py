"""A scenario is one TOML file holding everything about a town that is data, not code:
map size, dates, growth, plots, materials, names and the event list."""
import os, tomllib

DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scenarios', 'rivertown.toml')


def load(path=None):
    with open(path or DEFAULT, 'rb') as f:
        return tomllib.load(f)
