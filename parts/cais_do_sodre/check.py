# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Checks the ground: no gap between two surfaces, no hole, no step at the border to the simple city.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/check.py      (reads cache/ground.npz, ends with an error when something is wrong)"""
import json, sys
import numpy as np, shapely
from shapely.geometry import Polygon
import plan
G = np.load(plan.HERE / 'cache/ground.npz'); T, K, N = G['T0'].astype(float), G['K0'], [str(k) for k in G['kinds']]; out = plan.region()[0]
gap = plan.gaps(T, {w: G[w] for w in G.files if w.startswith('wall_')}, plan.buildings(), .02)
for t, k in (('T0', 'K0'), ('T', 'K')): n = np.cross(G[t][:, 1] - G[t][:, 0], G[t][:, 2] - G[t][:, 0])[:, 2]; assert not ((n < -1e-6) & (G[k] != N.index('stone'))).any(), 'ground that looks down'
print(len(gap), 'gaps', round(sum(float(np.hypot(*(b - a)[:2])) for i, a, b, za, zb in gap), 1), 'm'); [print('  ', a.round(1).tolist(), b.round(1).tolist(), N[K[i]], 'other side', round(za, 2), round(zb, 2)) for i, a, b, za, zb in gap[:25]]
U = shapely.union_all([plan.SLOPE, Polygon(plan.DOCK), plan.SAND, plan.RING, Polygon(plan.TRIANGLE), plan.HALL, *plan.buildings().values()]).buffer(.05)      # built by other scripts, or a house stands there
M = np.load(plan.ROOT / 'far/cache/mesh.npz'); X = M['X'].astype(float); b = out.bounds; m = X.mean(1); q = (m[:, 0] > b[0] - 40) & (m[:, 0] < b[2] + 40) & (m[:, 1] > b[1] - 40) & (m[:, 1] < b[3] + 40); X = X[q]; e_ = X[:, 1:] - X[:, :1]
dry = (M['K'][q] != json.loads((plan.ROOT / 'far/data/index.json').read_text())['kinds'].index('pool')) & (abs(np.cross(e_[:, 0], e_[:, 1])[:, 2]) > 1e-6)
land = shapely.union_all(shapely.polygons(X[dry][:, :, :2]).tolist(), grid_size=.001); lost = []      # where the simple city has ground and no water
for t in ('T0', 'T'):
    q = G[t].astype(float); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2]; h = out.intersection(land).difference(shapely.union_all(shapely.polygons(q[abs(n) > 1e-6][:, :, :2]).tolist(), grid_size=.001)).difference(U).buffer(-.03).buffer(.03); lost += [g for g in getattr(h, 'geoms', [h]) if g.area > .3]
print(len(lost), 'holes in the ground', *[(round(g.area, 1), [round(v) for v in g.centroid.coords[0]]) for g in lost[:20]])
square = Polygon(json.loads((plan.HERE.parent / 'comercio/place.json').read_text())['outline']).buffer(.2)      # plan.meet_square() looks after that border
mine, theirs = plan.Floor(T), plan.Floor(X); e = out.exterior; bad = []; shapely.prepare(out)
for d in np.arange(0, e.length, .5):
    a, u = (np.array(e.interpolate(d + v).coords[0]) for v in (0, .05)); u = (u - a) / max(np.hypot(*(u - a)), 1e-9); w = np.array([-u[1], u[0]]) * .04; w = w if out.contains(shapely.Point(a + w)) else -w
    if plan.SAND.buffer(1).contains(shapely.Point(a)) or square.contains(shapely.Point(a)): continue      # beach: Praça do Comércio's own floor lies on the other side, not the simple city's plate
    i, o = mine.at(a + w), theirs.at(a - w)
    if i and o and (g := min((abs(p - q), p - q) for p in i for q in o))[0] > .15: bad.append((*a.round(1).tolist(), round(g[1], 2)))
print(len(bad), 'steps higher than a kerb at the border, every half metre'); print(*bad[:60]); sys.exit(bool(gap or bad or lost))
