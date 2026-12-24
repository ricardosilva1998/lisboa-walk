# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bulging marble pedestal of the fountain before the Arte Antiga museum: square with cut corners, four lion masks; the woman with the child (`standing.py mother`) stands on it. Photos arte_antiga-1, 8.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/arte_fountain.py [look]    (light, outside the queue)    -> cache/arte_fountain{,_far}.npz (v, f, n, col linear): pedestal, masks and figures in one piece
Metres; origin = middle of its foot, front towards +x, z up. Pedestal 3.0 m high, 2.35 m across the bulge, 4.9 m with the woman (heights read from two photos, so a guess of about 10 %)."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O
from albuquerque import stone
from sdf import V
# height, half width of the side; sharp = edge that keeps its two normals
PROFILE = [(0, 1.02, 1), (.20, 1.02, 1), (.20, .94, 1), (.27, .84, 0), (.36, .70, 0), (.50, .60, 0), (.64, .60, 0), (.72, .66, 1), (.76, .74, 1), (.84, .90, 0), (.95, 1.05, 0), (1.08, 1.145, 0), (1.22, 1.175, 0), (1.36, 1.165, 0), (1.46, 1.12, 1), (1.50, 1.16, 1), (1.56, 1.14, 1), (1.60, 1.04, 1), (1.68, .86, 0), (1.80, .72, 0), (1.98, .615, 0), (2.20, .565, 0), (2.40, .565, 0), (2.50, .58, 1), (2.54, .66, 1), (2.60, .76, 0), (2.68, .82, 1), (2.76, .82, 1), (2.80, .74, 1), (2.88, .60, 0), (3.0, .53, 1), (3.0, 0, 1)]
def body(fine):
    P = PROFILE if fine else [p for i, p in enumerate(PROFILE) if i % 2 == 0 or i > len(PROFILE) - 3]; v, f, n = [], [], []; cut = .30      # cut corners: a third of the side
    ring = [(1, -(1 - cut)), (1, 1 - cut), (1 - cut, 1), (-(1 - cut), 1), (-1, 1 - cut), (-1, -(1 - cut)), (-(1 - cut), -1), (1 - cut, -1)]
    for k in range(8):
        a, b = (np.array(ring[(k + j) % 8]) for j in (0, 1)); m = 5 if fine and k % 2 == 0 else 2; out = (a + b) / np.linalg.norm(a + b); bow = .035 if k % 2 == 0 else -.05      # sides swell a little, corners are hollow
        rows = [[*((a + (b - a) * t) * w + out * bow * w * 4 * t * (1 - t)), z] for z, w, _ in P for t in np.linspace(0, 1, m)]; R = np.array(rows).reshape(len(P), m, 3)
        for i in range(len(P) - 1):
            for j in range(m - 1):
                q = np.array([R[i, j], R[i, j + 1], R[i + 1, j + 1], R[i + 1, j]]); o = len(v); v.extend(q); f.extend([(o, o + 1, o + 2), (o, o + 2, o + 3)])
        n = n
    v, f = np.array(v), np.array(f); area = lambda t: np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); f = f[area(v[f]) > 1e-9]; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None]
    key = np.round(v, 4); _, idx = np.unique(key, axis=0, return_inverse=True); idx = idx.ravel(); at = [[] for _ in range(idx.max() + 1)]
    for t, tri in enumerate(f):
        for c in tri: at[idx[c]].append(t)
    vv = v[f].reshape(-1, 3); nn = np.array([(lambda N: N / np.linalg.norm(N))(sum(fn[u] for u in at[idx[c]] if fn[u] @ fn[t] > .80)) for t, tri in enumerate(f) for c in tri]); return vv, np.arange(len(vv)).reshape(-1, 3), nn
def whole(far):
    v, f, n = body(not far); a = np.clip(.35 * (np.abs(v[:, 2] - .55) < .18) + .30 * (np.abs(v[:, 2] - 1.6) < .06), 0, 1); w = np.stack([v[:, 1], -v[:, 0], v[:, 2]], 1); P = [(v, f, n, (stone(v, n, a) / 255) ** 2.2)]
    d = np.load(HERE / f"cache/lionhead{'_far' if far else ''}.npz"); lv = d['v'].astype(float); lv = (lv - V(0, 0, (lv[:, 2].min() + lv[:, 2].max()) / 2)) * .40; lf, i = d['f'].astype(int), None
    if not far: lv, lf, i = O.reduce(lv, lf, 1500)
    ln = d['n'] if i is None else d['n'][i]; lc = d['col'] if i is None else d['col'][i]; lc = lc * (P[0][3].mean(0) / lc.mean(0)) * .9
    for k in range(4): c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]); P.append(((lv * (.75, 1, 1) + V(1.165, 0, 1.24)) @ M, lf, ln @ M, lc))
    d = np.load(HERE / f"cache/standing_mother{'_far' if far else ''}.npz"); P.append((d['v'].astype(float) + V(0, 0, 2.98), d['f'].astype(int), d['n'], d['col'])); o = np.cumsum([0] + [len(p[0]) for p in P])
    return np.concatenate([p[0] for p in P]), np.concatenate([p[1] + k for p, k in zip(P, o)]), np.concatenate([p[2] for p in P]), np.concatenate([p[3] for p in P])
if __name__ == '__main__':
    LK = HERE / 'cache/albu_look'
    for far in (0, 1):
        v, f, n, c = whole(far); t = v[f]; print('arte_fountain', 'far' if far else 'near', len(f), v.min(0).round(2), v.max(0).round(2), 'outward', float((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * t.mean(1) * (1, 1, 0)).sum()) > 0)
        if 'look' not in sys.argv: np.savez_compressed(HERE / f"cache/arte_fountain{'_far' if far else ''}.npz", v=v.astype('f4'), f=f.astype('i4'), n=n.astype('f4'), col=c.astype('f4'))
        w = lambda p: np.stack([p[:, 1], -p[:, 0], p[:, 2]], 1)
        for j, eye in enumerate((V(3, -9, 1.5), V(-7, 6, 2.2))): O.picture(LK / f'arte_fountain{2 * far + j}.png', w(v), f, eye, V(0, 0, 2.45), 5.4, 900, .75, w(n), np.clip(c, 1e-4, 1) ** (1 / 2.2) * 255)
