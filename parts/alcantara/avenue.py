# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Junqueira: the stored map lacks Avenida da India between x -5012 and -4546 and Avenida de Brasilia between -4977 and -4248 (grass lay there until 25 December). The simple city has both: its asphalt and pavement inside our line -> data/city_ground.json, read by land.zones().
Also fills the teeth that snap() left in our outline at the mouth of the street beside the Cordoaria and at x -4864 (data/outlines.json; the city needs a cut along the new line).      CITY=far/cache/next/far-r36 ./run.sh avenue.py"""
import json, os, sys, numpy as np, shapely, land
from shapely.geometry import Polygon
f = land.HERE/'data/outlines.json'; J = json.loads(f.read_text()); P = [tuple(p) for p in J['junqueira'][:-1]]
north = lambda p: land.RAILWAY.exterior.distance(shapely.Point(p)) if not land.RAILWAY.contains(shapely.Point(p)) else -1
O = Polygon(P); done = '--ground' in sys.argv          # --ground: the outline stays as it is, only data/city_ground.json
for a, b in () if done else ((-4866., -4838.), (-4580., -4497.)):          # stretches with teeth: only their upper corners stay
    c = sorted({p for p in P if a < p[0] < b and north(p) > 0}); up = [p for i, p in enumerate(c) if not any(q[0] <= p[0] <= r[0] and q != r and p[1] < q[1] + (r[1] - q[1])*(p[0] - q[0])/(r[0] - q[0] or 1) - .8 for q in c for r in c if q[0] < r[0])]
    print('kept of', len(c), [tuple(round(v, 1) for v in p) for p in up]); O = O.union(Polygon([*up, (up[-1][0], up[-1][1] - 14), (up[0][0], up[0][1] - 14)]).intersection(Polygon([*up, (up[-1][0], -500), (up[0][0], -500)])).buffer(.02, join_style='mitre'))
if not done: O = O.buffer(-.01, join_style='mitre').buffer(.01, join_style='mitre') if O.geom_type == 'Polygon' else max(O.geoms, key=lambda g: g.area); assert O.is_valid and O.geom_type == 'Polygon', O.geom_type
if not done: O = O.union(land.CORNER)          # taken in on 25 December: the simple city's street is brown there, the photos (cordoaria-016, 026) show grey asphalt
for n in () if done else ('maat', 'belem_river', 'docas', 'cordoaria'): O = O.difference(land.their(n))
if not done: O = max(getattr(O, 'geoms', [O]), key=lambda g: g.area); O = Polygon(O.exterior).simplify(.02)
print('outline', round(Polygon(P).area), '->', round(O.area), 'm2,', len(P), '->', len(O.exterior.coords) - 1, 'corners')
if not done: J['junqueira'] = [[round(a, 2), round(b, 2)] for a, b in O.exterior.coords]; f.write_text(json.dumps(J))
t = land._load('city_tiles', land.P/'cais_do_sodre/tiles.py'); t.FAR = land.P.parent/os.environ.get('CITY', 'far'); t.INDEX = json.loads((t.FAR/'data/index.json').read_text())
X, K = t.read(O.bounds)[:2]; N = t.INDEX['kinds']; q = shapely.polygons(X[:, :, :2]); ok = shapely.area(q) > 1e-3
out = {k: json.loads(shapely.to_geojson(shapely.union_all(q[ok & (K == N.index(n))], grid_size=.01).buffer(.06, join_style='mitre').buffer(-.06, join_style='mitre').intersection(O).simplify(.03))) for k, n in (('road', 'asphalt'), ('paving', 'pavement'))}
a = shapely.union_all([p for p, k in zip(q, ok & (K == N.index('asphalt'))) if k], grid_size=.01).difference(shapely.union_all([O.buffer(.03), *(land.their(n).buffer(1) for n in ('maat', 'belem_river', 'docas'))])).buffer(-.6).buffer(.6)
out['mouth'] = json.loads(shapely.to_geojson(O.exterior.intersection(a.buffer(.5))))          # where a street of the city meets us: build.py goes over to its tone
(land.HERE/'data/city_ground.json').write_text(json.dumps(out)); print({k: round(shapely.from_geojson(json.dumps(v)).area) for k, v in out.items()}, 'm2')
