# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk from the promenade to the deck and, over the gangways, to every pontoon? Floods walk.json in steps of 0.2 m (steps of at most 0.45 m up or down, 0.45 m clear of every wall, the walker of far/main.js).
uv run -q --with numpy python parts/docas/walk.check.py      (after near.py or sketch.py has written walk.json)"""
import collections, json, math, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; W = json.loads((HERE/'walk.json').read_text()); T = math.radians(5.7248); O = (-3778.63, -436.114); S, R = .2, .45
def row(x, y): dx, dy = x - O[0], y - O[1]; return dx*math.sin(T) - dy*math.cos(T), dx*math.cos(T) + dy*math.sin(T)          # out of the front, along the row
def cell(o, y): return round(o/S), round(y/S)
floors, blocked = collections.defaultdict(set), collections.defaultdict(list)
for f in W['floors']:
    P = np.array(f).reshape(4, 3); Q = np.array([row(*p[:2]) for p in P])
    for a, b, c in ((0, 1, 2), (0, 2, 3)):
        A, B, C = Q[a], Q[b], Q[c]; d = (B[0] - A[0])*(C[1] - A[1]) - (B[1] - A[1])*(C[0] - A[0])
        if abs(d) < 1e-6: continue
        lo, hi = np.minimum(np.minimum(A, B), C), np.maximum(np.maximum(A, B), C); g = np.stack(np.meshgrid(np.arange(math.ceil(lo[0]/S), hi[0]/S), np.arange(math.ceil(lo[1]/S), hi[1]/S), indexing='ij'), -1).reshape(-1, 2); p = g*S - A; v = (p[:, 0]*(C[1] - A[1]) - p[:, 1]*(C[0] - A[0]))/d; w = ((B[0] - A[0])*p[:, 1] - (B[1] - A[1])*p[:, 0])/d; ok = (v > -1e-6) & (w > -1e-6) & (v + w < 1 + 1e-6)
        for (i, j), z in zip(g[ok].tolist(), (P[a, 2] + v*(P[b, 2] - P[a, 2]) + w*(P[c, 2] - P[a, 2]))[ok]): floors[i, j].add(round(float(z), 2))
k = math.ceil(R/S)
for x0, y0, x1, y1, z0, z1 in W['walls']:
    a, b = np.array(row(x0, y0)), np.array(row(x1, y1))
    for t in np.linspace(0, 1, max(2, int(np.hypot(*(b - a))/.1) + 1)):
        o, y = a + (b - a)*t; i, j = cell(o, y)
        for di in range(-k, k + 1):
            for dj in range(-k, k + 1):
                if math.hypot((i + di)*S - o, (j + dj)*S - y) < R: blocked[i + di, j + dj].append((z0, z1))
free = lambda c, z: not any(a < z + 1.5 and b > z + .5 for a, b in blocked.get(c, ()))
start = cell(6.9, 48); todo = [(start, max(floors[start]))]; seen = {start: {todo[0][1]}}
while todo:
    (i, j), z = todo.pop()
    for n in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
        for h in floors.get(n, ()):
            if abs(h - z) <= .45 and h not in seen.get(n, ()) and free(n, h): seen.setdefault(n, set()).add(h); todo.append((n, h))
def reach(name, o, y, z): c = cell(o, y); near = any(abs(h - z) < .5 for di in range(-6, 7) for dj in range(-6, 7) for h in seen.get((c[0] + di, c[1] + dj), ())); print('ok     ' if near else 'MISSING', name); return near
import sys; from unittest.mock import MagicMock
for q in ('bpy', 'mathutils', 'mathutils.geometry', 'mathutils.bvhtree'): sys.modules[q] = MagicMock()
sys.path[:0] = [str(HERE), str(HERE.parent/'buildings')]; import build as B
good = [reach('deck', 12, 100, -6.6), reach('deck east', 12, 245, -6.6)] + [reach(f'pontoon {i}, {e}', *row(*(a*(1 - t) + b*t)), B.TOP) for i, (a, b, _) in enumerate(B.pontoons()[1]) for e, t in (('start', .08), ('middle', .5), ('end', .92))]
print(sum(good), 'of', len(good), '| cells reached', len(seen), 'of', len(floors)); sys.exit(not all(good))
