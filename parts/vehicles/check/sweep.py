# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --with trimesh --with shapely --with numpy python parts/vehicles/check/sweep.py : room the running tram needs on the tracks of Rua da Prata, against kerb and posts"""
import json, numpy as np, trimesh
from shapely.geometry import MultiPoint, Point, Polygon, LineString
from shapely import affinity; from shapely.ops import unary_union
d = json.load(open('city/data/rua-da-prata.json')); road = Polygon(d['road']['outline']).buffer(0)
s = trimesh.load('parts/vehicles/tram.glb', process=False); v = np.vstack([trimesh.transform_points(s.geometry[g].vertices, T) for T, g in (s.graph[n] for n in s.graph.nodes_geometry)])
print('tram x', v[:, 0].min().round(3), v[:, 0].max().round(3), 'z', v[:, 2].min().round(3), v[:, 2].max().round(3))
def hull(lo, hi): q = v[(v[:, 1] > lo) & (v[:, 1] < hi)]; return MultiPoint(np.c_[q[:, 0], -q[:, 2]]).convex_hull      # x right, y ahead
(ax, ay), (bx, by) = d['axis']; lx = lambda y: ax + (bx - ax) * (y - ay) / (by - ay)      # as posts in city/road.js
POSTS = [[round(lx(m - 2.7) + k + e * (1.05 if abs(m + 494.2) < 1 else .55), 2), round(m - 2.7, 2)] for m in d['road']['crossings'] for k, e in zip(d['road']['kerbs'], (-1, 1))]
low, high = hull(.05, 3.3), hull(.05, .6); A = 1.981 / 2
for name in ('prata_from_conceicao', 'prata_from_south', 'conceicao_west', 'conceicao_east'):
    L = LineString([p[:2] for p in d['tracks'][name]]); best = []; swept = []
    for t in np.arange(2, L.length - .1, .25):
        f = np.array(L.interpolate(t).coords[0]); r = np.array(L.interpolate(t - 1.981).coords[0]); u = (f - r) / np.hypot(*(f - r)); a = np.degrees(np.arctan2(u[1], u[0])) - 90; m = (f + r) / 2
        if not (12 < m[0] < 144 and m[1] < -110): continue      # the outline ends there
        P = [affinity.translate(affinity.rotate(h, a, origin=(0, 0)), *m) for h in (low, high)]; swept.append(P[0])
        o = [c for c in P[0].exterior.coords if not road.contains(Point(c))]; q = [c for c in P[1].exterior.coords if not road.contains(Point(c))]
        best.append((max((road.exterior.distance(Point(c)) for c in o), default=0), max((road.exterior.distance(Point(c)) for c in q), default=0), *m.round(1)))
    S = unary_union(swept); print(name, round(L.length), 'm; over the kerb, body:', [round(float(x), 2) for x in max(best)], 'steps and lifeguard:', [round(float(x), 2) for x in max(best, key=lambda b: b[1])])
    print('   distance to posts', sorted((round(S.distance(Point(p)), 2), p) for p in d['masts'] + [d['stop']] + POSTS)[:4])
