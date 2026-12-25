# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Parked cars along the kerbs (photos 22, 24, 67, 116) -> data/cars.json for parts/sapateiros_south/cars.js: [x, y, z, dx, dy, slope, colour]. After ground.py.
uv run -q --with numpy --with "shapely>=2.1" python parts/principe_real/cars.py"""
import json, pathlib, random
import numpy as np, shapely
from shapely import Point, LineString, Polygon
H = pathlib.Path(__file__).resolve().parent; F = json.loads((H / 'data/floor.json').read_text()); W = json.loads((H / 'data/map.json').read_text())['ways']; G = Polygon(json.loads((H / 'place.json').read_text())['outline'])
tri = lambda k: (np.array(F['mesh'][k]['v']).reshape(-1, 3) / 100 + [*F['at'], 0])[np.array(F['mesh'][k]['f']).reshape(-1, 3)]
T = np.concatenate([tri('asphalt'), tri('sett')]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .7 * np.linalg.norm(n, axis=1)]; ROAD = shapely.union_all(shapely.polygons(T[:, :, :2])).buffer(.02); TREE = shapely.STRtree(shapely.polygons(T[:, :, :2]))
def z(x, y): i = TREE.nearest(Point(x, y)); t = T[i]; return float(np.linalg.solve(np.c_[t[:, :2], np.ones(3)], t[:, 2]) @ [x, y, 1])
tram = shapely.union_all([LineString(w['line']) for w in W if w['tags'].get('railway') == 'tram']); foot = shapely.union_all([LineString(w['line']) for w in W if w['tags'].get('highway') in ('footway', 'path', 'service') and len(w['line']) > 1]); zebra = shapely.union_all(shapely.polygons(tri('paint')[:, :, :2]))
STREETS = {23686194: 'both', 23686138: 'both', 314329959: 'both', 681543282: 'both', 27293691: 'both', 683877091: 'both', 224269135: 'both', 23686134: 'both', 145216394: 'both'}
def kerb(p, m):      # metres from the middle line to the kerb on this side
    hit = LineString([p, p + m * 12]).difference(ROAD); return 12. if hit.is_empty else Point(p).distance(hit)
out, r = [], random.Random(7); COLOURS = ['silver', 'white', 'grey', 'black', 'black', 'blue', 'red', 'silver', 'white']
for k in STREETS:
    l = LineString(next(w['line'] for w in W if w['id'] == k)).simplify(.4)
    for side in (1, -1):      # +1: right of the line, driving along it
        s = 1.
        while s < l.length - 1:
            a, b = [np.array(l.interpolate(s + d).coords[0]) for d in (-.8, .8)]; u = (b - a) / np.hypot(*(b - a)); m = np.array([u[1], -u[0]]) * side; p = (a + b) / 2; ds = [kerb(p + u * t, m) for t in (-2.6, -1.3, 0, 1.3, 2.6)]; c = p + m * (ds[2] - 1.04); s += .4
            box = LineString([c - u * 2.3, c + u * 2.3]).buffer(1.0, cap_style='flat')
            if max(ds) > 9 or max(ds) - min(ds) > .5 or ds[2] < 2.7 or ds[2] + kerb(p, -m) < (5.4 if side > 0 else 7.6) or not G.buffer(-1.5).contains(box) or not ROAD.buffer(.25).contains(box): continue
            if tram.distance(Point(c)) < 2.35 or foot.distance(box) < .5 or zebra.distance(box) < 3.2 or any(box.distance(q) < .7 for q, _ in out): continue
            if r.random() < .40: s += r.uniform(4, 9); continue
            t = u * side; h = [z(*(c + t * e)) for e in (-1.25, 1.25)]; colour = r.choice([q for q in COLOURS if not out or q != out[-1][1][6]]); out.append((box, [round(float(c[0]), 2), round(float(c[1]), 2), round(sum(h) / 2, 3), round(float(t[0]), 4), round(float(t[1]), 4), round((h[1] - h[0]) / 2.5, 4), colour])); s += 4.6 + r.uniform(0, .6)
(H / 'data/cars.json').write_text(json.dumps([c for _, c in out], separators=(',', ':'))); print(len(out), 'cars', [tuple(round(v) for v in c[:2]) for _, c in out])
