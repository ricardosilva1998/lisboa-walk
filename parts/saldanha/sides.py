# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Street sides of the houses in data/plan.json: every run of wall that looks onto our free ground, left to right seen from the street, with the pavement's height along it and the roof's height behind it (laser, cache/grid.npz).
Writes data/sides.json. uv run -q --with numpy --with shapely python parts/saldanha/sides.py [-v]"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely import Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent
JOIN = 62      # degrees: a sharper corner than this still belongs to the same run (round and cut corners); a right angle too, the kit mitres it
def main():
    d = np.load(HERE / 'cache/grid.npz'); G, S = d['g'], d['s']; at = lambda g, p: g[np.clip(np.rint(np.atleast_2d(p)[:, 1] - 1420).astype(int), 0, g.shape[0] - 1), np.clip(np.rint(np.atleast_2d(p)[:, 0] + 420).astype(int), 0, g.shape[1] - 1)]
    P = json.loads((HERE / 'data/plan.json').read_text()); own = {k: Polygon(v['ring']) for k, v in P['own'].items()}; out = Polygon(P['outline']); near = shapely.union_all(list(own.values())); free = out - near.buffer(.05); free = max(getattr(free, 'geoms', [free]), key=lambda g: g.area); res = {}
    for name, q in own.items():
        r = np.array(shapely.geometry.polygon.orient(q, 1).exterior.simplify(.06).coords[:-1]); n = len(r); street = []
        for i in range(n):
            a, b = r[i], r[(i + 1) % n]; L = math.dist(a, b); t = (b - a) / L; m = (a + b) / 2 + np.array([t[1], -t[0]]) * 1.0; street.append(free.distance(Point(m)) < .3)
        runs, i0 = [], next((i for i in range(n) if street[i] and not street[i - 1]), 0 if any(street) else None)
        if i0 is None: print(name, 'no street side'); continue
        run = None
        for k in range(n):
            i = (i0 + k) % n
            if street[i]: run = run or [r[i]]; run.append(r[(i + 1) % n])
            elif run: runs.append(run); run = None
        if run: runs.append(run)
        rows = []
        for run in runs:
            p = np.array(run); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; L = s[-1]
            if L < 2: continue
            T = np.linspace(0, L, max(3, int(L / 2) + 1)); Q = np.c_[np.interp(T, s, p[:, 0]), np.interp(T, s, p[:, 1])]; j = np.clip(np.searchsorted(s, T, 'right') - 1, 0, len(p) - 2); t = np.diff(p, axis=0)[j]; t /= np.hypot(*t.T)[:, None]; N = np.c_[t[:, 1], -t[:, 0]]
            z = at(G, Q + N * 1.6); z = np.convolve(np.pad(z, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); prof = [round(float(np.median(at(S, Q[1:-1] - N[1:-1] * o))), 1) for o in (1.5, 3, 5, 8, 12)]
            turn = [round(math.degrees(math.atan2(*(lambda u, v: (u[0] * v[1] - u[1] * v[0], u @ v))(p[i + 1] - p[i], p[i + 2] - p[i + 1])))) for i in range(len(p) - 2)]
            rows.append(dict(pts=[[round(float(a), 2), round(float(b), 2)] for a, b in p], len=round(float(L), 1), z=[round(float(v), 2) for v in z], roof=prof))
            if '-v' in sys.argv: print(name, 'len', round(L, 1), 'foot', round(float(z.min()), 1), round(float(z.max()), 1), 'roof 1.5/3/5/8/12 m in:', [round(v - float(np.median(z)), 1) for v in prof], 'parts', [round(float(v), 1) for v in np.diff(s)], 'turns', turn)
        res[name] = rows
    (HERE / 'data/sides.json').write_text(json.dumps(res)); print(len(res), 'houses,', sum(map(len, res.values())), 'sides,', round(sum(r['len'] for v in res.values() for r in v)), 'm')
if __name__ == '__main__': main()
