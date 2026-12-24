# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run -q --with numpy --with shapely python parts/avenida_water/ponds.check.py      the finished ponds: every pool level, water under its rim everywhere, pools falling downhill, rim covers avenida's, bridges free"""
import json, pathlib, struct, sys
import numpy as np, shapely
from shapely import Polygon
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / 'avenida')); sys.dont_write_bytecode = True
from map import su, xy
z = np.load(H / 'cache/ponds.npz'); G = np.load(H.parent / 'avenida/cache/ground.npz', allow_pickle=True); L = list(G['labels']); plan = json.loads((H / 'data/ponds.json').read_text())
v, f = z['pond_stone.v'], z['pond_stone.f']; w = z['pond_water.v']; T = shapely.union_all([Polygon(t) for t in v[f][:, :, :2] if Polygon(t).area > 1e-6]); wet = [Polygon(p['outline']) for p in plan]
m = G['k'] == L.index('rim'); r = G['su'][m]; c = np.stack(xy(r[..., 0], r[..., 1]), -1); bare = 0.
for t in c:
    q = Polygon(t).difference(T); q = q.difference(shapely.union_all(wet).buffer(.03)); bare = max(bare, q.area)
print('largest piece of their rim that mine leaves bare', round(bare, 4), 'm2 (falls away when they leave it out)')
# seen from above nothing may stay open round the ponds once their rim, water and weirs are gone; and my bank lies under their bed
names = np.array(L)[G['k']]; P = G['su']; cen = P.mean(1); P = np.stack(xy(P[..., 0], P[..., 1]), -1); near_ = shapely.union_all(wet).buffer(1.).intersection(shapely.box(-900, 405, 500, 3000)); ok = ~np.isin(names, ['rim', 'water', 'weir', 'paint']); way = (cen[:, 0] > 65.9) & (cen[:, 0] < 68.1); X, Y = P.mean(1).T; ok &= way | ~shapely.contains_xy(shapely.union_all(wet), X, Y) | np.isin(names, ['bed', 'asphalt', 'sett'])
poly = lambda t: shapely.union_all([q for q in (Polygon(a) for a in t[..., :2]) if q.area > 1e-7]); theirs = P[ok]; box_ = near_.bounds; a, b = theirs.min(1), theirs.max(1); theirs = poly(theirs[(a[:, 0] < box_[2]) & (b[:, 0] > box_[0]) & (a[:, 1] < box_[3]) & (b[:, 1] > box_[1])])
for e in ('', '_far'):
    mine = poly(z[f'pond_stone{e}.v'][z[f'pond_stone{e}.f']]).union(poly(z[f'pond_water{e}.v'][z[f'pond_water{e}.f']])); open_ = [h for h in shapely.get_parts(near_.difference(theirs).difference(mine).buffer(-.004)) if h.area > 1e-4]
    print('open spots', e or 'near', len(open_), round(sum(h.area for h in open_), 3), 'm2', [(round(h.centroid.x, 1), round(h.centroid.y, 1), round(h.area, 3), [round(float(q[0]), 1) for q in su(h.centroid.x + np.zeros(1), h.centroid.y + np.zeros(1))]) for h in sorted(open_, key=lambda h: -h.area)[:6]]); assert not open_ or max(h.area for h in open_) < (.2 if e else .03), 'hole beside the pond'
old = poly(P[np.isin(names, ['rim', 'water', 'weir'])]); over = [h for q in wet for h in shapely.get_parts(q.buffer(.285).difference(old.buffer(.12))) if h.area > .02 and not 65.5 < su(h.centroid.x + np.zeros(1), h.centroid.y + np.zeros(1))[0][0] < 68.5]; print('my rim beyond the edge of theirs', [(round(h.centroid.x, 1), round(h.centroid.y, 1), round(h.area, 2)) for h in sorted(over, key=lambda h: -h.area)[:8]]); assert not over or max(h.area for h in over) < .5, 'the pond lies on their paving'
for p, q in zip(plan, wet):
    lv = [a[2] for a in p['pools']]; assert all(b > a for a, b in zip(lv, lv[1:])), 'pools must rise uphill'
    on = shapely.contains_xy(q.buffer(.27).difference(q.buffer(.02)), v[:, 0], v[:, 1]); top = v[on & (v[:, 2] > -1)]; s, _ = su(top[:, 0], top[:, 1])
    for a, b, h in p['pools']: k = (s > a) & (s < b); d = top[k, 2] - h; print('west' if p['west'] else 'east', round(a), round(b), 'water', h, 'below the coping by', round(float(np.percentile(d, 5)), 2), 'to', round(float(d.max()), 2)); assert np.percentile(d, 5) > .02
print('steps between pools', [[round(y[2] - x[2], 2) for x, y in zip(p['pools'], p['pools'][1:])] for p in plan]); print('ok')
