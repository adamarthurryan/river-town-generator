"""Grow river towns and write them to web/.
   python generate.py 3              one town
   python generate.py 3 --river 170  the same hills with the river moved 170 m
   python generate.py 3 --tilt 90    the same land, with its rock layers rising towards the east
   python generate.py 3 --at-least 200           stop, and write nothing, if fewer than 200 households live there at the end
   python generate.py 3 --at-least 200 --reroll  try the next seeds until a town is that large. Without --at-least it goes on only where the generator failed
   python generate.py 3 --scenario scenarios/rivertown.toml   read map, dates, rules, names and events from a file"""
import argparse, os, warnings
from rivertown.town import Town, Reject
from rivertown.export import export
from rivertown import scenario

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('seed', type=int); a.add_argument('--river', type=float, default=0, help='metres to move the river, where there is one'); a.add_argument('--reroll', action='store_true', help='try the next seed if the generator fails, or the town is smaller than --at-least')
a.add_argument('--tilt', type=float, help='compass bearing the rock layers rise towards, degrees (default: drawn from the seed)')
a.add_argument('--at-least', type=int, default=0, metavar='N', help='fewest households at the end (default: any number, for a town may fail)')
a.add_argument('--out'); a.add_argument('--note', default='')
a.add_argument('--scenario', default=scenario.DEFAULT, help='scenario TOML file (default: scenarios/rivertown.toml; also medina, harbour and medina-harbour there)')
a = a.parse_args(); seed = a.seed
warnings.formatwarning = lambda text, *a, **k: f'Note: {text}\n'          # such as people on a land they do not know
try: sc = scenario.load(a.scenario)
except ValueError as why: raise SystemExit(f'{a.scenario}: {why}')
if a.river and sc['site']['kind'] != 'river': raise SystemExit(f'{a.scenario}: there is no river to move')
while True:
    try:
        T = Town(seed, a.river, sc, a.tilt).run(); why = f'{T.name} has {T.households} households at the end, fewer than {a.at_least}'
        if T.households >= a.at_least: break
    except Reject as failed: why = f'the generator failed: {failed}'
    print(f'seed {seed}: {why}', flush=True)
    if not a.reroll: raise SystemExit(1)
    seed += 1
os.makedirs('web', exist_ok=True)
out = a.out or f'web/town-{seed}' + (f'-river{a.river:+.0f}' if a.river else '') + (f'-tilt{a.tilt:.0f}' if a.tilt is not None else '') + '.json'
options = {k: v for k, v in (('river', a.river or None), ('tilt', a.tilt)) if v is not None}
n = export(T, out, a.note, dict(scenario=os.path.splitext(os.path.basename(a.scenario))[0], options=options))
print(f'{T.name} (seed {seed}): {T.households} households at the end, {n} records -> {out}')
for l in T.log: print(f"  {l['year']}  {l['title']}. {l['note']}")
