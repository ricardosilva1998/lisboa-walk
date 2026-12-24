# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Seams: no hole inside our border, nothing of ours over the exact lines, heights against the neighbours.   $U parts/cebolas/seam_check.py   Exit code 1 on a fault."""
import json, sys
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
import floors as F, passages
f = np.load(F.HERE / 'cache/floors.npz'); T, M = f['T'].astype(float), f['M'].astype(str); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[(np.abs(n[:, 2]) > .03*np.linalg.norm(n, axis=1)) & (M != 'wallstone')]; bad = 0
def height(tri, tree, x, y):
    z = [F.plane(tri[i], x, y) for i in tree.query(Point(x, y), 'intersects') if tree.geometries[i].area > 1e-5]; return max(z) if z else None
P = shapely.polygons(T[:, :, :2]); tree = shapely.STRtree(P); have = unary_union(shapely.make_valid(P)).buffer(.012)
hole = F.OUT.difference(unary_union([have, F.BUILT.buffer(.05), F.INPI.buffer(.05), F.OLD.buffer(.05)])).buffer(-.03).buffer(.03)
for g in getattr(hole, 'geoms', [hole]):
    if g.area > .02: bad += 1; print('HOLE', round(g.area, 2), 'm2 at', [round(v, 1) for v in g.representative_point().coords[0]])
over = have.difference(F.OUT.buffer(.03)); names = ('terreiro_do_trigo', 'sul_sueste', 'quay')
for k in names:
    p = Polygon(json.loads((F.HERE.parent / k / 'place.json').read_text())['outline']).buffer(0); a = over.intersection(p).area; bad += a > .3; print(k, 'covered by our floor beyond the line:', round(a, 2), 'm2')
d = []
for s in np.arange(1, F.DOCK.length, 1.):
    q = F.DOCK.interpolate(s)
    if q.distance(F.OUT) > .01 or q.distance(F.CORNER) < 1.5: continue      # where three seams meet the last metre slopes
    z = height(T, tree, *q.coords[0]) ; w = np.interp(s, np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(F.EDGE)[:, :2], axis=0).T))], np.array(F.EDGE)[:, 2])
    if z is not None: d.append(abs(z - w))
print('river line:', len(d), 'points, largest step', round(max(d), 3)); bad += max(d) > .05
d = []
sul = F.HERE.parent / 'sul_sueste/cache/ground.npz'
for x, y, h in np.load(sul)['edge'] if sul.exists() else ():      # sul_sueste's own edge points
    if Point(x, y).distance(F.CORNER) < .02 and F.DOCK.distance(Point(x, y)) > 1:
        z = [F.plane(T[i], x, y) for i in tree.query(Point(x, y).buffer(.03), 'intersects') if tree.geometries[i].area > 1e-4]; d += [(round(float(min(abs(v - h) for v in z)), 3), round(float(x), 1), round(float(y), 1))] if z else []
print('sul_sueste from x 330 on:', len(d), 'points, largest steps', sorted(d)[-3:]); bad += bool(d) and max(d)[0] > .1
try:
    t = np.load(F.HERE.parent / 'terreiro_do_trigo/cache/floors.npz'); t = t['T'].astype(float); t = t[t[:, :, 0].min(1) < 502]; m = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); t = t[np.abs(m[:, 2]) > .3*np.linalg.norm(m, axis=1)]; tt = shapely.STRtree(shapely.polygons(t[:, :, :2])); e = []
    for y in np.arange(-822, -704, .5):
        a, b = height(T, tree, 499.97, y), height(t, tt, 500.03, y)
        if a is not None and b is not None: e.append((round(abs(a - b), 3), round(float(y), 1), round(a, 2), round(b, 2)))
    print('terreiro_do_trigo at x 500:', len(e), 'points, largest steps', sorted(e)[-4:]); bad += max(e)[0] > .1
except FileNotFoundError: print('terreiro_do_trigo has no floors.npz here')
sys.exit(bool(bad))
