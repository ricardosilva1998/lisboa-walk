# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cafe terraces before the yellow house, its neighbours and the pale tiled house (a1358 a1360 a1354) -> data/terraces.json: copies of the shared parasol, tables and chairs for near.js.   $U parts/cebolas/terraces.py      (after floors.py, rows.py, place_trees.py, build.py)"""
import json, math
import numpy as np, shapely
from study import HERE
F = np.load(HERE / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M'].astype(str); P = shapely.polygons(T[:, :, :2]); tree = shapely.STRtree(P); J = lambda n: json.loads((HERE / f'data/{n}.json').read_text())
FRONTS = {'w96628611_0': 5., 'w96628666_0': 5., 'w96628632_0': 5., 'w96628654_1': 5., 'w96628630_0': 5.2}; OUT, GAP = 1.75, 3.9      # metres from wall to the poles: a free way of 3 m stays along the doors
SET = [('table', .9, .7, 0), ('chair', 1.5, .7, 1.6), ('chair', .3, .9, -1.4), ('table', -.8, -.8, 0), ('chair', -1.4, -.7, -1.5), ('chair', -.2, -.9, 1.7)]      # as on Largo do Chiado
def ground(x, y):
    p = shapely.Point(x, y)
    for i in tree.query(p, 'intersects'):
        a, b, c = T[i]; n = np.cross(b - a, c - a)
        if abs(n[2]) > 1e-4: return a[2] - ((x - a[0])*n[0] + (y - a[1])*n[1])/n[2], M[i]
near = [(t['x'], t['y'], 1.2) for t in J('trees_placed')] + [(p[0], p[1], .9) for p in J('solid')['posts']]; spots, posts = [], []
for f in J('houses'):
    if f['id'] not in FRONTS: continue
    a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); turn = math.atan2(d[1], d[0]); n = int(L/GAP)
    for i in range(n):
        q = a + d*(L/2 + (i - (n - 1)/2)*GAP) + o*FRONTS[f['id']]; g = ground(*q)
        if not g or g[1] != 'granite' or any(math.dist(q, p[:2]) < OUT + p[2] for p in near) or any(math.dist(q, p[1:3]) < GAP - .6 for p in spots if p[0] == 'parasol'): continue
        spots.append(['parasol', *(round(float(v), 2) for v in (*q, g[0])), round(turn, 3)]); posts.append([*spots[-1][1:3], .25, round(g[0] - .2, 2), round(g[0] + 2.4, 2)])
        for name, u, v, r in SET:
            p = q + d*u + o*v; z, _ = ground(*p); assert abs(z - g[0]) < .06, (f['id'], p, 'the ground is not level'); spots.append([name, *(round(float(w), 2) for w in (*p, z)), round(turn + r + math.pi, 3)])
            if name == 'table': posts.append([*spots[-1][1:3], .7, round(z - .2, 2), round(z + 1., 2)])
assert spots, 'no terrace found a place'; (HERE / 'data/terraces.json').write_text(json.dumps(dict(spots=spots, posts=posts), separators=(',', ':'))); print(sum(s[0] == 'parasol' for s in spots), 'parasols')
