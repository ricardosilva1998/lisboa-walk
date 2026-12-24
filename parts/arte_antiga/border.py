# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground 5 cm inside the outline against what stands 5 cm outside, every half metre: the simple city's triangles, or a neighbour's floor.glb. Also looks for holes in our floor.   run.sh ../arte_antiga/border.py <place> [neighbour ...]"""
import json, pathlib, sys
import numpy as np, shapely
P = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(P / 'alcantara'), str(P / 'cais_do_sodre')]
from quick import load; import tiles
def tops(F, q, under=1e9):          # from alcantara/town.py: highest triangle over every point, nan where there is none
    k = shapely.STRtree(shapely.polygons(F[..., :2])); a, i = k.query(shapely.points(q), 'intersects'); T = F[i]; u, v, w = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], q[a] - T[:, 0, :2]; d = u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]; ok = np.abs(d) > 1e-9; d = np.where(ok, d, 1.)
    z = T[:, 0, 2] + (w[:, 0]*v[:, 1] - w[:, 1]*v[:, 0])/d*u[:, 2] + (u[:, 0]*w[:, 1] - u[:, 1]*w[:, 0])/d*v[:, 2]; r = np.full(len(q), -np.inf); np.maximum.at(r, a[ok], z[ok]); return np.where(np.isfinite(r), r, np.nan)
floor = lambda n: np.concatenate([T for k, T, _ in load(P / n / 'floor.glb') if k.startswith('riv_floor_')])
n, *near = sys.argv[1:]; O = shapely.geometry.polygon.orient(shapely.Polygon(json.loads((P / n / 'place.json').read_text())['outline'])); F = floor(n); e = O.exterior; k = np.arange(.25, e.length, .5); a, b = (np.array([e.interpolate(v + h).coords[0] for v in k]) for h in (-.05, .05)); u = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-9)[:, None]; o = np.c_[u[:, 1], -u[:, 0]] * .05; m = (a + b) / 2
G = tiles.read(O.buffer(30).bounds)[0]; mid = shapely.contains_xy(O, *G.mean(1)[:, :2].T); us = tops(F, m - o); them = tops(G[~mid], m + o); who = np.full(len(m), 'simple city', object)
for q in near: h = tops(floor(q), m + o); g = np.isfinite(h); them[g] = h[g]; who[g] = q
for q in ('simple city', *near):
    d = us - them; g = (who == q) & np.isfinite(d); w = np.argsort(-np.abs(np.where(g, d, 0))); print(f'{n} | {q}: {g.sum() / 2:.0f} m, over 5 cm on {(np.abs(d[g]) > .05).sum() / 2:.0f} m, over 25 cm on {(np.abs(d[g]) > .25).sum() / 2:.0f} m; highest', [(round(float(d[i]), 2), round(m[i, 0]), round(m[i, 1])) for i in w[:4]])
print('our floor missing at the outline:', int(np.isnan(us).sum()) / 2, 'm (houses on the line count too); nothing outside:', int(np.isnan(them).sum()) / 2, 'm')
if len(us):
    d = us - them; bad = np.flatnonzero(np.abs(d) > .05); runs = np.split(bad, np.flatnonzero(np.diff(bad) > 3) + 1)
    for r in sorted(runs, key=lambda r: -len(r))[:14]:
        if len(r): i = r[len(r) // 2]; print(f'   {len(r) / 2:.0f} m near {m[i, 0]:.0f},{m[i, 1]:.0f}: ours {us[i]:.2f}, theirs {them[i]:.2f}, worst {d[r][np.abs(d[r]).argmax()]:.2f}')
