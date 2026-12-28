"""Draws the pictures in docs/how-it-works.md from one sample town: the river town scenario, seed 2.
   pip install matplotlib
   python docs/figures.py           writes docs/images/*.png (takes about a minute)
The town is grown once. A few of the generator's working maps are copied out while it runs, and the town itself is drawn
from its records, filtered by year, as any reader of the exported file would."""
import os, sys
import numpy as np, shapely
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource, ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from rivertown import fields, scenario
from rivertown.town import Town

SEED = 2
OUT = os.path.join(ROOT, 'docs', 'images')
MAT = {'timber': '#a8743f', 'stone': '#8d8d8d', 'brick': '#b5452f'}
seen = {}                       # working maps copied out of the run, by name


# ---- copy working state out of the run, without changing it
def watch():
    settle, cut = Town.settle, Town.cut
    def settle_(T, want, low=.95):
        if T.t >= 1150 and low > .9 and 'slots' not in seen:
            T.find_centres(); free = [s for s in T.free() if 'q' in s]
            sc = fields.score(T, T.people.agents['household']['needs'], free)
            seen['slots'] = dict(t=T.t, at=np.array([s['c'] for s in free]), score=sc, far=T.far.copy(), low=low)
        return settle(T, want, low)
    def cut_(T, r, c, cause, closed=False):
        n = len(T.roads); ok = cut(T, r, c, cause, closed)
        if ok and 1240 <= T.t and 'lane' not in seen:
            seen['lane'] = dict(t=T.t, target=((c + .5) * T.land.C, (r + .5) * T.land.C), road_d=T.road_d.copy(), new=[e['geom'] for e in T.roads[n:]])
        return ok
    Town.settle, Town.cut = settle_, cut_
    appraise = fields.appraise
    def appraise_(T):
        appraise(T)
        if T.t == 1500:
            _, _, at = fields.ground(T); k = max(1, round(fields.GRID / T.land.C)); s = slice(k // 2, None, k)
            shape = T.land.XX[s, s].shape; seen['value'] = (T.value.copy(), fields.weigh(T, {'nuisance': 1}, at).reshape(shape), k * T.land.C)
    fields.appraise = appraise_


# ---- drawing
def alive(e, y): return e['start'] <= y and (e['end'] is None or e['end'] > y) and not (e['end'] is not None and e['end'] <= e['start'])

def grade(r, y): return [g for t, g in r['grade'] if t <= y][-1]

def poly(ax, g, **kw):
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.is_empty: continue
        x, y = p.exterior.xy; ax.fill(x, y, **kw)
        for h in p.interiors: x, y = h.xy; ax.fill(x, y, color=kw.get('bg', '#eef0e4'), lw=0, zorder=kw.get('zorder', 1) + .01)

def line(ax, g, **kw):
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'LineString': x, y = q.xy; ax.plot(x, y, solid_capstyle='round', **kw)

def frame(ax, T, box=None):
    L = T.land; ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    x0, y0, x1, y1 = box or (0, 0, L.W, L.H); ax.set_xlim(x0, x1); ax.set_ylim(y1, y0)
    for s in ax.spines.values(): s.set_color('#999')

def ground(ax, T, shade=True):
    L = T.land; ext = (0, L.W, L.H, 0)
    if shade:
        ls = LightSource(azdeg=315, altdeg=40); ax.imshow(ls.hillshade(L.h, vert_exag=4, dx=L.C, dy=L.C), cmap='gray', extent=ext, vmin=-.3, vmax=1.3, alpha=.35, zorder=0)
    else: ax.set_facecolor('#eef0e4')
    ax.imshow(np.where(L.flood & ~L.water_mask, 1, np.nan), cmap=ListedColormap(['#cfe0c4']), extent=ext, alpha=.8, zorder=.1)
    ax.contour(L.XX, L.YY, np.where(L.water_mask, np.nan, L.h), levels=np.arange(4, L.h.max(), 4), colors='#8a8a70', linewidths=.35, alpha=.6, zorder=.2)
    poly(ax, L.water_poly, color='#9cc3dd', lw=0, zorder=.3)

def town(ax, T, y, box, plots=True, materials=True):
    """The town as it stands in year y, drawn from its records."""
    W = T.people.streets['widths']; f = [e for e in T.f if alive(e, y)]; tb = shapely.box(*box).buffer(60)
    near = lambda e: e['geom'].intersects(tb)
    ground(ax, T, shade=False)
    for e in f:
        if not near(e): continue
        k = e['kind']
        if k == 'compound': poly(ax, e['geom'], color='#dfe6c8', ec='#7d8a5a', lw=.6, zorder=2)
        elif k == 'hall': poly(ax, e['geom'], color='#e2dcc8', ec='#6b604a', lw=1, zorder=2)
        elif k == 'market': poly(ax, e['geom'], color='#efe2b8', ec='#b59a52', lw=.6, zorder=2.4)
        elif k == 'plot' and plots: poly(ax, e['geom'], color='#f7f6ee', ec='#b9b6a3', lw=.35, zorder=2)
        elif k == 'damage': poly(ax, e['geom'], color='none', ec='#d0341c', lw=1.3, ls='--', zorder=6)
    for e in f:
        if e['kind'] == 'road' and near(e): poly(ax, e['geom'].buffer(W[grade(e, y)] / 2), color='#c9bea4', lw=0, zorder=3)
    for e in f:
        if e['kind'] == 'building' and near(e):
            c = MAT.get(e['material'], '#777') if materials else '#6d6a60'
            poly(ax, e['geom'], color=c, ec='#3a3630', lw=.25, zorder=4)
        elif e['kind'] == 'wall': line(ax, e['geom'], color='#3b3328', lw=2.6, zorder=5)
        elif e['kind'] in ('gate', 'postern'): ax.plot(*e['geom'].coords[0], marker='s', ms=5 if e['kind'] == 'gate' else 3, color='#f2e9d0', mec='#3b3328', zorder=5.5)
        elif e['kind'] == 'bridge': line(ax, e['geom'], color='#6b604a', lw=3.5, zorder=5)
    frame(ax, T, box)
    ax.set_title(str(y), fontsize=11, loc='left')

def crop(T, r=430, cx=None):
    x, y = cx if cx is not None else T.heart; return (x - r * 1.25, y - r, x + r * 1.25, y + r)

def save(fig, name):
    os.makedirs(OUT, exist_ok=True); fig.savefig(os.path.join(OUT, name), dpi=110, bbox_inches='tight', facecolor='white'); plt.close(fig); print('wrote', name)


# ---- the pictures
def fig_land(T):
    L = T.land; fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    ground(ax[0], T); ax[0].plot(*L.ford, 'o', ms=8, mfc='none', mec='k', mew=1.5); ax[0].annotate('ford', L.ford, (10, 10), textcoords='offset points')
    ax[0].plot(*L.bluff, '^', ms=8, color='k'); ax[0].annotate('bluff', L.bluff, (10, -4), textcoords='offset points'); frame(ax[0], T); ax[0].set_title('Height, river and flood land', loc='left')
    cols = ['#d9b38c', '#e7e3cf', '#c9a27a']; ax[1].imshow(L.rock, cmap=ListedColormap(cols[:len(L.layers)]), extent=(0, L.W, L.H, 0), interpolation='nearest')
    poly(ax[1], L.water_poly, color='#9cc3dd', lw=0, zorder=2); ax[1].contour(L.XX, L.YY, L.h, levels=np.arange(4, L.h.max(), 4), colors='k', linewidths=.25, alpha=.3)
    ax[1].legend(handles=[Patch(color=c, label=l['id']) for c, l in zip(cols, L.layers)], loc='lower left', fontsize=8); frame(ax[1], T); ax[1].set_title('Rock at the surface', loc='left')
    save(fig, 'land.png')

def fig_tracks(T):
    fig, ax = plt.subplots(figsize=(8, 6)); ground(ax, T)
    tr = [r for r in T.roads if r['through']]; top = max(r['through'] for r in tr)
    for r in tr: line(ax, r['geom'], color='#5b3a1e', lw=.6 + 4 * r['through'] / top, zorder=3)
    for d in T.dests:
        ax.plot(*d['at'], 'o', color='#5b3a1e', ms=6, zorder=4)
        ax.annotate(f"{d['name']} ({d['weight']:.1f})", d['at'], (0, -14 if d['at'][1] < 50 else 9), textcoords='offset points', ha='center', fontsize=8, bbox=dict(fc='white', ec='none', alpha=.7, pad=1))
    ax.plot(*T.heart, '*', ms=16, color='#d0341c', mec='k', zorder=5); ax.annotate('heart', T.heart, (10, -10), textcoords='offset points', fontsize=9)
    frame(ax, T); ax.set_title('Outside places, the tracks between them, and the heart', loc='left', pad=10); save(fig, 'tracks.png')

def fig_score(T):
    S = seen['slots']; t = S['t']; box = crop(T, 330); fig, ax = plt.subplots(1, 2, figsize=(14, 5.4)); L = T.land
    im = ax[0].imshow(np.minimum(S['far'], 900), cmap='viridis_r', extent=(0, L.W, L.H, 0)); poly(ax[0], L.water_poly, color='#9cc3dd', lw=0)
    ax[0].contour(L.XX, L.YY, S['far'], levels=np.arange(100, 900, 100), colors='w', linewidths=.4, alpha=.7)
    fig.colorbar(im, ax=ax[0], fraction=.04, label='metres on foot to the heart'); frame(ax[0], T, box); ax[0].set_title(f'Walking distance to the heart, {t}', loc='left')
    town(ax[1], T, t, box, materials=False); sc = S['score']; lo = max(sc.min(), -6); k = np.argsort(sc)
    pts = ax[1].scatter(*S['at'][k].T, c=np.clip(sc[k], lo, None), cmap='magma', s=14, ec='k', lw=.2, zorder=6, vmin=lo)
    cb = fig.colorbar(pts, ax=ax[1], fraction=.04, label='household score'); cb.ax.axhline(S['low'], color='c', lw=2)
    ax[1].set_title(f'Free plot slots, scored for a new household, {t}', loc='left'); save(fig, 'score.png')

def fig_growth(T):
    years = [1050, 1150, 1250, 1450, 1650, 1750]; fig, axs = plt.subplots(2, 3, figsize=(15, 8.6)); box = crop(T, 380, T.heart + [60, 40])
    for ax, y in zip(axs.flat, years): town(ax, T, y, box)
    fig.legend(handles=[Patch(color=c, label=m) for m, c in MAT.items()] + [Patch(color='#c9bea4', label='street'), Patch(color='#efe2b8', label='market'), Patch(color='#dfe6c8', label='church or hall yard'),
               Line2D([], [], color='#3b3328', lw=2.6, label='wall')], loc='lower center', ncol=8, fontsize=9, frameon=False)
    fig.subplots_adjust(wspace=.03, hspace=.1, bottom=.05); save(fig, 'growth.png')

def fig_lane(T):
    s = seen['lane']; L = T.land; box = crop(T, 260, s['target']); fig, ax = plt.subplots(1, 2, figsize=(13, 5.2))
    N = T.people.lanes; d = np.where(L.water_mask, np.nan, s['road_d'])
    im = ax[0].imshow(d, cmap='YlOrBr', extent=(0, L.W, L.H, 0), vmax=150); ax[0].contour(L.XX, L.YY, s['road_d'], levels=[N['gap']], colors='k', linewidths=.8, linestyles='--')
    ax[0].plot(*s['target'], 'X', ms=11, color='#d0341c', mec='k'); fig.colorbar(im, ax=ax[0], fraction=.04, label='metres to the nearest street')
    frame(ax[0], T, box); ax[0].set_title(f"Ground no street reaches, {s['t']} (dashed: {N['gap']} m)", loc='left')
    town(ax[1], T, s['t'] + 30, box); [line(ax[1], g, color='#d0341c', lw=1.4, zorder=6) for g in s['new']]; ax[1].plot(*s['target'], 'X', ms=11, color='#d0341c', mec='k', zorder=7)
    ax[1].set_title(f"The lane cut there (red), and the town {s['t'] + 30}", loc='left'); save(fig, 'lane.png')

def fig_fields(T):
    v, nu, g = seen['value']; L = T.land; box = crop(T, 430); fig, ax = plt.subplots(1, 2, figsize=(14, 5.6)); ext = (0, v.shape[1] * g, v.shape[0] * g, 0)
    for a, m, cm, lab, vr in ((ax[0], v, 'RdYlGn_r', 'land value (0 = average plot)', (-2, 2)), (ax[1], nu, 'Purples', 'nuisance', (0, 1.2))):
        town(a, T, 1500, box, materials=False); im = a.imshow(m, cmap=cm, extent=ext, alpha=.6, vmin=vr[0], vmax=vr[1], zorder=3.5); fig.colorbar(im, ax=a, fraction=.04, label=lab)
    for e in T.f:
        if e['kind'] == 'building' and alive(e, 1500) and e.get('trade'): ax[1].plot(*e['geom'].centroid.coords[0], 'o', ms=5, color={'tanner': '#1b7837', 'dyer': '#2166ac', 'smith': '#000'}[e['trade']], zorder=6)
    ax[1].legend(handles=[Line2D([], [], marker='o', ls='', color=c, label=t) for t, c in (('tanner', '#1b7837'), ('dyer', '#2166ac'), ('smith', '#000'))], loc='lower left', fontsize=8)
    ax[0].set_title('Land value, 1500', loc='left'); ax[1].set_title('Nuisance from the trades, 1500', loc='left'); save(fig, 'fields.png')

def fig_events(T):
    wall = next(e for e in T.f if e['kind'] == 'wall'); fire = next(l for l in T.log if l.get('id') == 'fire'); dmg = next(e for e in T.f if e['kind'] == 'damage')
    c = np.array(dmg['geom'].centroid.coords[0]); fig, axs = plt.subplots(2, 2, figsize=(13, 10)); box = crop(T, 470); fb = crop(T, 190, c)
    town(axs[0, 0], T, wall['end'] - 5, box); town(axs[0, 1], T, wall['end'] + 40, box)
    axs[0, 0].set_title(f"{wall['end'] - 5}: the wall stands", loc='left'); axs[0, 1].set_title(f"{wall['end'] + 40}: a ring street on its line", loc='left')
    t = fire['year']; town(axs[1, 0], T, t, fb); town(axs[1, 1], T, min(t + 45, T.time['end']), fb)
    poly(axs[1, 1], dmg['geom'], color='none', ec='#d0341c', lw=1.3, ls='--', zorder=6)
    axs[1, 0].set_title(f'{t}: the great fire (dashed: burnt)', loc='left'); axs[1, 1].set_title(f'{min(t + 45, T.time["end"])}: rebuilt, more in brick and stone', loc='left')
    fig.subplots_adjust(wspace=.04, hspace=.12); save(fig, 'events.png')

def fig_materials(T):
    L = T.land; box = crop(T, 470); fig, ax = plt.subplots(1, 2, figsize=(14, 5.6))
    cols = ['#d9b38c', '#e7e3cf', '#c9a27a']; ax[0].imshow(L.rock, cmap=ListedColormap(cols[:len(L.layers)]), extent=(0, L.W, L.H, 0), interpolation='nearest')
    poly(ax[0], L.water_poly, color='#9cc3dd', lw=0)
    for e in T.f:
        if e['kind'] == 'building' and alive(e, 1750): poly(ax[0], e['geom'], color=MAT.get(e['material'], '#777'), lw=0, zorder=3)
    ax[0].legend(handles=[Patch(color=c, label=l['id']) for c, l in zip(cols, L.layers)] + [Patch(color=c, label=m) for m, c in MAT.items()], loc='lower left', fontsize=8, ncol=2)
    frame(ax[0], T, box); ax[0].set_title('Houses standing in 1750, on the rock', loc='left')
    years = np.arange(1000, 1751, 10); n = {m: [] for m in MAT}
    for y in years:
        hs = [e['material'] for e in T.f if e['kind'] == 'building' and e['maker'] == 'household' and e.get('use') != 'workshop or store' and alive(e, y)]
        for m in MAT: n[m].append(hs.count(m))
    ax[1].stackplot(years, *[n[m] for m in MAT], colors=list(MAT.values()), labels=list(MAT)); ax[1].legend(loc='upper left'); ax[1].set_xlim(1000, 1750)
    ax[1].set_title('Houses standing, by material', loc='left'); ax[1].set_xlabel('year')
    for l in T.people.layers.order:
        if l['id'] in ('masonry', 'brickmaking'): ax[1].axvline(l['start'], color='k', lw=.6, ls=':'); ax[1].annotate(l['title'], (l['start'], ax[1].get_ylim()[1] * .6), rotation=90, fontsize=7, ha='right', va='top')
    save(fig, 'materials.png')


if __name__ == '__main__':
    watch(); T = Town(SEED, sc=scenario.load(os.path.join(ROOT, 'scenarios', 'rivertown.toml')))
    fig_land(T); fig_tracks(T)
    T.run(); print(T.name, len(T.plots), 'plots'); [print(' ', l['year'], l['title']) for l in T.log if not l.get('minor')]
    fig_score(T); fig_growth(T); fig_lane(T); fig_fields(T); fig_events(T); fig_materials(T)
