"""Grows towns for the tools, as `generate.py` does, and reads them as rows. The tools look only at the rows and at the scenario as it is loaded, never at the
`Town` object, so its insides may change. Only `tests/sense.py` takes the `Town` itself (`town`), because it asks what the agents of a town are asked."""
import json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from rivertown import scenario
from rivertown.export import export
from rivertown.town import Reject, Town


def path(name): return os.path.join(ROOT, 'scenarios', f'{name}.toml')


def town(name, seed, options=None, change=None):
    """A grown town and no reason; or no town, and why this history is thrown away. `change` may alter the loaded scenario first."""
    options = options or {}; sc = scenario.load(path(name))
    if change: change(sc)
    try: return Town(seed, options.get('river', 0), sc, options.get('tilt')).run(), None
    except Reject as why: return None, str(why)


def grow(name, seed, options=None, note=''):
    """The text of the file `generate.py` would write, and no reason; or no text, and why this history is thrown away."""
    options = {k: float(v) for k, v in (options or {}).items()}; T, why = town(name, seed, options)
    if T is None: return None, why
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'town.json'); export(T, out, note, dict(scenario=name, options=options)); return read(out), None


def read(file):
    with open(file) as f: return f.read()


def people(meta, year):
    """Which people held the town, 0 for the first. An event that hands the town on belongs to the people before."""
    return sum(p['start'] < year for p in meta.get('peoples', [])[1:])


def houses(rows):
    """Households at the end: plots that stand, with somebody on them."""
    return sum(e['kind'] == 'plot' and e.get('end') is None and not any(b is None for _, b in e.get('empty', [])) for e in rows)
