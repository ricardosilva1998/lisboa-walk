# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Edges of our house rows that look onto our ground and have no front in data/houses.json (the street rule of parts/chiado/fronts.py drops an edge more than 11 m from a mapped street).
uv run -q --with "numpy<2.3" --with shapely --with scipy --with pyproj --with rasterio python -W ignore parts/cais_do_sodre/fronts.check.py"""
import json, math, sys, pathlib, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import houses, plan
B = plan.buildings(); R = json.loads((HERE / 'data/houses.json').read_text()); rows = json.loads((HERE / 'cache/rows.json').read_text()); G = np.load(HERE / 'cache/ground.npz'); N = [str(k) for k in G['kinds']]; tr = shapely.STRtree(shapely.polygons(G['T'][:, :, :2].astype(float)))
have = shapely.union_all([LineString([f['a'], f['b']]) for f in R]).buffer(.6); allb = shapely.union_all([g.buffer(-.02) for g in B.values()]); bad = 0
free = shapely.box(*plan.region()[0].bounds).difference(shapely.union_all([g.buffer(.6) for g in B.values()])); street = max(getattr(free, 'geoms', [free]), key=lambda g: g.area)      # light wells are no street
for h in rows:
    g = B[h]; g = shapely.geometry.polygon.orient(g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area)); c = list(g.exterior.coords)
    for a, b in zip(c, c[1:]):
        L = math.dist(a, b)
        if L < .5: continue
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); out = 0
        for t in np.arange(.25, L, .5):
            p = Point(a[0] + d[0] * t, a[1] + d[1] * t); q = Point(p.x + d[1] * .8, p.y - d[0] * .8)
            if not have.contains(p) and not allb.contains(q) and street.distance(q) < .5 and any(N[G['K'][i]] != 'block' for i in tr.query(q, predicate='intersects')): out += .5
        if out >= 1: bad += 1; print(h, 'open %.1f of %.1f m' % (out, L), [round(v, 1) for v in (*a, *b)])
print('open edges', bad)
