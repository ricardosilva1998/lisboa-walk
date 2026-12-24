# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our western edge for parts/santos -> data/border-west.json. Run again after plan.py.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/border.west.py"""
import json
import numpy as np, shapely
import plan, tiles
G = np.load(plan.HERE / 'cache/ground.npz'); T, K, N = G['T0'].astype(float), G['K0'], [str(k) for k in G['kinds']]; o = plan.filled(); C = tiles.read(o.buffer(20).bounds)[0].astype(float)
f = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-6; P = shapely.polygons(T[f][:, :, :2]); tree, kf = shapely.STRtree(P), K[f]; e = o.exterior; rows = []
for d in np.arange(0, e.length, 1.):
    p = np.array(e.interpolate(d).coords[0])
    if p[0] > -740: continue
    u = np.array(e.interpolate(d + .05).coords[0]) - p; w = np.array([-u[1], u[0]]) / max(np.hypot(*u), 1e-9) * .05; w = w if o.contains(shapely.Point(p + w)) else -w
    a, b = tiles.heights(T, [p + w])[0], tiles.heights(C, [p - w])[0]; i = tree.query(shapely.Point(p + w), predicate='within'); rows.append([*p.round(2).tolist(), None if np.isnan(a) else round(a, 3), None if np.isnan(b) else round(b, 3), N[kf[i[0]]] if len(i) else None])
line = lambda n: json.loads((plan.HERE.parent / n / 'place.json').read_text())['outline']
r = [q for q in np.split(G['rails'], G['cuts'][:-1]) if len(q) and q[:, 0].min() < -740]
(plan.HERE / 'data/border-west.json').write_text(json.dumps(dict(
    note='Project metres: x east, y north, z up. outline: our whole edge without the small notches that keep simple houses. border: every metre of it west of x -740: x, y, our height just inside, height of the simple city just outside, our paving; null = no ground there (house, water). platforms, ferry: also ours, being built, outlines may still grow a little. rails: tram rails that reach this part.',
    outline=[[round(v, 2) for v in p] for p in e.simplify(.02).coords[:-1]], border=rows, platforms=line('cais_platforms'), ferry=line('cais_ferry'), rails=[q.round(2).tolist() for q in r]), separators=(',', ':')))
z = [(q[2] - q[3]) for q in rows if q[2] is not None and q[3] is not None]; print(len(rows), 'points, x', min(q[0] for q in rows), 'to', max(q[0] for q in rows), 'y', min(q[1] for q in rows), 'to', max(q[1] for q in rows), 'height difference to the simple city median', round(float(np.median(np.abs(z))), 3), 'max', round(max(map(abs, z)), 2), 'without our ground', sum(q[2] is None for q in rows), 'rails', len(r))
for n in ('cais_platforms', 'cais_ferry'): g = shapely.Polygon(line(n)); print(n, [round(v) for v in g.bounds], 'inside ours', round(g.intersection(o).area / g.area, 2))
