# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does any ground stand in the doorways? Along every street front (each .25 m, 3 to 25 cm behind the wall) the highest ground against the pavement 40 cm before it. Exit code 1 = more than 12 cm.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/martim_moniz/doors.py [other ground.npz]"""
import json, pathlib, sys, numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; g = np.load(sys.argv[1] if len(sys.argv) > 1 else HERE / 'cache/ground.npz'); t = g['V'][g['F']]; flat = shapely.polygons(t[:, :, :2]); ok = shapely.area(flat) > 1e-7; t = t[ok]; tree = shapely.STRtree(flat[ok])
def top(p):
    i, j = tree.query(shapely.points(p), 'intersects'); a, b, c = t[j, 0], t[j, 1], t[j, 2]; u, v, w = (b - a)[:, :2], (c - a)[:, :2], p[i] - a[:, :2]; d = u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]; s = (w[:, 0]*v[:, 1] - w[:, 1]*v[:, 0])/d; r = (u[:, 0]*w[:, 1] - u[:, 1]*w[:, 0])/d
    z = np.full(len(p), -99.); np.maximum.at(z, i, a[:, 2] + s*(b - a)[:, 2] + r*(c - a)[:, 2]); return z
bad = []; n = 0
P = [(f['id'], np.array(f['a']), np.array(f['b'])) for f in json.loads((HERE / 'data/houses.json').read_text())] + [('Salão Lisboa', np.array([361.8, 72.7]), np.array([352.3, 60.7]))]
for name, a, b in P:
    L = np.linalg.norm(b - a); d = (b - a)/L; o = np.array([d[1], -d[0]]); s = np.arange(.4, L - .4, .25)[:, None]; q = a + d*s; out = top(q + o*.4); m = np.max([top(q - o*e) for e in (.03, .06, .1, .15, .25)], 0) - out; m = m[out > -90]; n += len(m)
    if (m > .12).any(): bad.append((round(float(m.max()), 2), f'{(m > .12).mean():.0%}', name, *q[len(q)//2].round(0).tolist()))
print(len(P), 'fronts,', n, 'points; ground standing in the doorway:', len(bad)); [print('  ', *b) for b in sorted(bad, reverse=True)[:25]]; sys.exit(bool(bad))
