# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Worn white bay lines for a car park, for any place's build.py.     from bays import bays
bays(height, area, aisles, ok=('asphalt',)) -> [(four corners [x, y, z], (r, g, b))], flat strips 7 mm above the floor, to be drawn as quads of plain paint.
height(x, y) -> (z, kind) or None, as in floors.py; area: outline of the car park; aisles: the lines cars drive on. Bays stand square to the aisle on both sides where a whole bay fits: inside the area, off every aisle, on asphalt.
Self-check: uv run -q --with numpy --with shapely python parts/ground/bays.py"""
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

def bays(height, area, aisles, ok=('asphalt',), lane=5.6, deep=4.8, wide=2.5, line=.10, wear=.35, seed=4):
    area = Polygon(area).buffer(.3); R = np.random.default_rng(seed); out = []; taken = []
    drive = unary_union([LineString(a).buffer(lane/2 - .05, cap_style='flat', join_style='mitre') for a in aisles])
    def strip(p, q):
        n = max(1, round(np.hypot(*(q - p))/.6)); d = (q - p)/n; o = np.array((-d[1], d[0]))/np.hypot(*d)*line/2
        for i in range(n):      # in pieces: worn away here, grey there
            if R.random() < wear*.5: continue
            a, b = p + d*i, p + d*(i + 1); c = [a - o, b - o, b + o, a + o]; z = [height(*v) for v in c]
            if all(h and h[1] in ok for h in z): s = .60 - wear*R.random()*.7; out.append(([(float(v[0]), float(v[1]), float(h[0]) + .007) for v, h in zip(c, z)], (s, s, s*.96)))
    for a in aisles:
        for p, q in zip(np.array(a, float)[:-1], np.array(a, float)[1:]):
            L = np.hypot(*(q - p)); d = (q - p)/max(L, 1e-9)
            for side in (1, -1):
                o = np.array((-d[1], d[0]))*side; last = -1
                for i in range(int(L//wide)):
                    u = p + d*(i*wide + (L % wide)/2) + o*lane/2; c = [u, u + d*wide, u + d*wide + o*deep, u + o*deep]; b = Polygon(c)
                    if not area.contains(b) or b.intersects(drive) or any(b.intersection(t).area > .05 for t in taken) or not all((h := height(*v)) and h[1] in ok for v in [*c, b.centroid.coords[0]]): continue
                    taken.append(b)
                    if last != i - 1: strip(c[0], c[3])
                    strip(c[1], c[2]); last = i
    return out, len(taken)

if __name__ == '__main__':
    quads, n = bays(lambda x, y: (1., 'grass' if x > 40 else 'asphalt'), [(0, 0), (50, 0), (50, 16), (0, 16)], [[(0, 8), (50, 8)]])
    assert n == 32, n      # 16 on each side up to the grass
    assert all(x <= 40.001 and abs(y - 8) >= 2.79 and abs(z - 1.007) < 1e-6 for q, _ in quads for x, y, z in q) and 150 < len(quads) < 34*8; print('BAYS OK', n, 'bays', len(quads)*2, 'triangles')
