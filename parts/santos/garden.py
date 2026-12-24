# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Jardim de Santos: iron fence with four gates (line and 3 m from OpenStreetMap), sandy paths round a middle circle, benches. Paths and benches are by rule, no photo yet.     ./run.sh garden.py checks itself."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import study
from study import HERE
import floors, halt, things, trees
from floors import OUT, WAY, river
from kit import Model, beam
from street import drape
F = Polygon(WAY[159992191]['p']); MID = np.array((-1476., -305.)); IRON = (.05, .075, .06); SAND = (.95, .84, .66)
GATES = [np.array(F.exterior.interpolate(F.exterior.project(Point(p))).coords[0]) for p in trees.GATES]
TREES = [t for v in json.loads((HERE / 'data/trees.json').read_text()).values() for t in v if F.buffer(4).contains(Point(t[:2]))]
z = lambda x, y: (floors.height(x, y) or (float(floors.H(x, y)[0]),))[0]
def paths():
    pits = shapely.union_all([Point(t[:2]).buffer(.9, 6) for t in TREES]); loop = F.buffer(-8).exterior.buffer(1.3); arms = [LineString([g + (g - MID)*.02, MID]).buffer(1.6, cap_style='flat') for g in GATES]
    return shapely.union_all([loop, Point(*MID).buffer(7), *arms]).intersection(F).difference(pits).intersection(OUT.buffer(-.1)).buffer(-.05).buffer(.05)
def build(m, both):
    open_ = shapely.union_all([Point(*g).buffer(1.8) for g in GATES]); line = shapely.line_merge(F.exterior.difference(open_).intersection(OUT.buffer(-.3))); P = paths()
    for q in river.lines(line):
        c = river.cut(q, 4); h = [z(*p) for p in c]; both(c, -9, -3)
        for a, b, za, zb in zip(c, c[1:], h, h[1:]): beam(m, 'plain', (*a, za + .2), (*b, zb + .2), .2, (.50, .47, .42), 4); halt.rail(m, [(*a, za + .3), (*b, zb + .3)], None, .14, 2.3, IRON)
    for g in GATES:
        i = F.exterior.project(Point(*g))
        for s in (-1.8, 1.8):
            c = F.exterior.interpolate((i + s) % F.exterior.length).coords[0]
            if OUT.buffer(-.3).contains(Point(*c)): beam(m, 'plain', (*c, z(*c) - .1), (*c, z(*c) + 2.9), .16, (.50, .47, .42), 4)
    drape(m, 'floor_gravel', P, .015, SAND, ('green', 'path', 'square', 'paving', 'yard', 'sett')); r = np.random.default_rng(5); ring = F.buffer(-9.9).exterior; n = 0
    for s in np.arange(6, ring.length, 13.):
        p, q = (np.array(ring.interpolate(s + e).coords[0]) for e in (0, .5)); u = (q - p)/np.hypot(*(q - p)); v = np.array([-u[1], u[0]]); v = v if P.distance(Point(*(p + v))) < P.distance(Point(*(p - v))) else -v
        if min(np.hypot(p[0] - t[0], p[1] - t[1]) for t in TREES) < 1.6 or not OUT.buffer(-1).contains(Point(*p)) or P.buffer(-.5).contains(Point(*p)): continue
        things.bench(m, np.array((*p, z(*p))), np.array((*u, 0)), np.array((*v, 0)), r); n += 1
    return n
if __name__ == '__main__':
    W = []; m = Model(); n = build(m, lambda c, a, b: W.append(LineString(c))); k = shapely.union_all(W); assert n >= 6, n
    for g in GATES: assert k.distance(Point(*g)) > 1.5
    for t in TREES: assert not paths().buffer(-.05).contains(Point(t[:2])), t
    print('garden fine', n, 'benches', sum(len(np.concatenate(p[0])) if isinstance(p, tuple) else 0 for p in m.p.values()), round(paths().area), 'm2 paths')
