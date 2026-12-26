"""Grow river towns and write them to web/.
   python generate.py 3              one town
   python generate.py 3 --river 170  the same hills with the river moved 170 m
   python generate.py 3 --reroll     try the next seeds until a history passes its checks"""
import argparse, os
from rivertown.town import Town, Reject
from rivertown.export import export

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('seed', type=int); a.add_argument('--river', type=float, default=0); a.add_argument('--reroll', action='store_true')
a.add_argument('--out'); a.add_argument('--note', default='')
a = a.parse_args(); seed = a.seed
while True:
    try: T = Town(seed, a.river).run(); break
    except Reject as why:
        print(f'seed {seed} rejected: {why}')
        if not a.reroll: raise SystemExit(1)
        seed += 1
os.makedirs('web', exist_ok=True)
out = a.out or f'web/town-{seed}' + (f'-river{a.river:+.0f}' if a.river else '') + '.json'
n = export(T, out, a.note)
print(f'{T.name} (seed {seed}): {len(T.plots)} plots, {n} records -> {out}')
for l in T.log: print(f"  {l['year']}  {l['title']}. {l['note']}")
