"""Grows towns for the tools, as `generate.py` does, and reads them as rows. The tools look only at the rows and at the scenario as it is loaded, never at the
`Town` object, so its insides may change. Only `tests/sense.py` takes the `Town` itself (`town`), because it asks what the agents of a town are asked.

The new generator's towns come from `new_town`, with a scenario in packs/scenarios/, and `pack` tells the report what such a scenario has, in the shape of one
that is loaded. The rest of the tools read both kinds of file alike."""
import json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from rivertown import scenario
from rivertown.export import export
from rivertown.town import Reject, Town


def path(name): return os.path.join(ROOT, 'scenarios', f'{name}.toml')


def town(name, seed, options=None, change=None):
    """A grown town and no reason; or no town, and why the generator failed. `change` may alter the loaded scenario first."""
    options = options or {}; sc = scenario.load(path(name))
    if change: change(sc)
    try: return Town(seed, options.get('river', 0), sc, options.get('tilt')).run(), None
    except Reject as why: return None, str(why)


def quiet(sc):
    """Changes a loaded scenario: no events, of any people, as the new generator has none yet (the end of phase 4 lays such towns beside the new ones)."""
    for p in (sc, *sc.get('then', [])): p['events'] = []


def grow(name, seed, options=None, note='', change=None):
    """The text of the file `generate.py` would write, and no reason; or no text, and why the generator failed. `change` may alter the loaded scenario first."""
    options = {k: float(v) for k, v in (options or {}).items()}; T, why = town(name, seed, options, change)
    if T is None: return None, why
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'town.json'); export(T, out, note, dict(scenario=name, options=options)); return read(out), None


def pack_path(name): return os.path.join(ROOT, 'packs', 'scenarios', f'{name}.py')


def new_town(name, seed, until=None, left_out=()):
    """The text of the file `python -m townkit grow --out` would write, and no reason; or no text, and why. `until` is the last year, and `left_out` kinds of
    row, as in the towns that tests/packs/grown/ keeps."""
    from townkit.author.growing import NotGrownError, sound_scenario
    from townkit.author.grown import town_text
    try: return town_text(sound_scenario(name), seed, until, left_out), None
    except NotGrownError as why: return None, str(why)


def pack(name):
    """A scenario of the new generator as the report reads one that is loaded: its name, and the eras of its context. It has no events and no foundings yet."""
    from townkit.author.check import load, module_of
    sc = load(module_of(name)); eras = [e.title for c in sc.context.conditions for e in getattr(c, 'eras', ())]
    return dict(name=sc.name, file=f'packs/scenarios/{name}.py', events=[], agents={}, layers=[dict(id=t, title=t) for t in eras])


def read(file):
    with open(file) as f: return f.read()


def people(meta, year):
    """Which people held the town, 0 for the first. An event that hands the town on belongs to the people before."""
    return sum(p['start'] < year for p in meta.get('peoples', [])[1:])


def houses(rows):
    """Households at the end: plots that stand, with somebody on them."""
    return sum(e['kind'] == 'plot' and e.get('end') is None and not any(b is None for _, b in e.get('empty', [])) for e in rows)
