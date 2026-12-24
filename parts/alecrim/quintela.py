# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Largo do Barão de Quintela: the low iron fence round the garden (photos 1402, 1438). Palms and pines stand in data/places.json. The monument is not built: docs/polish/alecrim.md."""
import json
from base import *
F = json.loads((HERE / 'data/fence.json').read_text()); WALLS, POSTS = [], []
def fence(m):
    if FAR: return
    ir = 'iron'
    for h, r in ((.12, .012), (.52, .014)): tube(m, [(x, y, z + h) for x, y, z in F], r, ir, 4)
    for (ax, ay, az), (bx, by, bz) in zip(F, F[1:]):
        n = max(2, round(math.dist((ax, ay), (bx, by)) / .15)); tube(m, [(ax, ay, az - .1), (ax, ay, az + .66)], .022, ir, 5, True)
        for i in range(1, n): t = i / n; x, y, z = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t; tube(m, [(x, y, z + .05), (x, y, z + .60)], .008, ir, 3)
GAP = (-454.9, -355.2, 21.14), (-464.2, -375.2, 19.36)      # between Palácio Quintela and the next house down the street
def wall(m):
    """Plain garden wall with a gate; no photo shows this gap. The garden behind it belongs to parts/sao_carlos."""
    a, b = map(np.array, GAP); u = (b - a)[:2] / math.dist(a[:2], b[:2]); back = np.array([-u[1], u[0]]); n = 1 if FAR else 9
    def slab(t0, t1, out, deep, lo, hi, mat, tint):
        v = [(*(p[:2] + back * d), p[2] + h) for p in (a + (b - a) * t0, a + (b - a) * t1) for d, h in ((-out, lo), (-out, hi), (deep, hi), (deep, lo))]
        m.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 3, 2, 1], [4, 5, 6, 7]], mat, tint=tint)
    for i in range(n): slab(i / n, (i + 1) / n, 0, .38, -.4, 3.2, 'plaster', (.86, .80, .66)); slab(i / n, (i + 1) / n, .07, .45, 3.2, 3.36, 'stone', (1, 1, 1)); slab(i / n, (i + 1) / n, .03, .3, -.4, .55, 'stone', (.9, .9, .88))
    if not FAR: slab(.44, .60, .09, .2, -.2, 2.95, 'stone', (1, 1, 1)); slab(.453, .587, .11, .2, .02, 2.72, 'paint', (.035, .10, .07)); slab(.5195, .5205, .125, .2, .02, 2.72, 'dark', (1, 1, 1))
def pieces(b):
    b.piece('garden_wall', wall, cell=1.2, lightmap=False); (ax, ay, az), (bx, by, bz) = GAP; WALLS.append((ax, ay, bx, by, bz - .4, az + 3.3)); WALLS.append((bx, by, ax, ay, bz - .4, az + 3.3))
    b.piece('garden_fence', fence, cell=0, weather=False, lightmap=False)
    for (ax, ay, az), (bx, by, bz) in zip(F, F[1:]): w = (min(az, bz) - .1, max(az, bz) + .65); WALLS.extend(((ax, ay, bx, by, *w), (bx, by, ax, ay, *w)))
