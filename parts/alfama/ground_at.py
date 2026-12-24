# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the simple city's ground looks like in a box: kinds, ways, steep faces.   $U parts/alfama/ground_at.py x0 x1 y0 y1"""
import collections, json, sys
import numpy as np, shapely
from study import HERE, ROOT, scan, at
sys.path.insert(1, str(ROOT / 'parts/castle'))
from city import tiles; from study import CITY; ground = lambda *box: tiles(CITY, *box)
x0, x1, y0, y1 = map(float, sys.argv[1:5]); T, K, W = ground(x0, y0, x1, y1); O = shapely.Polygon(json.loads((HERE / 'data/outline.json').read_text())['outline'])
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1) / 2; up = np.abs(n[:, 2]) / (2 * a + 1e-12); c = T.mean(1); ours = shapely.contains_xy(O, c[:, 0], c[:, 1]); rows = collections.defaultdict(lambda: [0, 0., 9e9, -9e9])
for k, w, o, u, s, t in zip(K, W, ours, up, a, T): r = rows[(k, str(w), 'ours' if o else 'city', 'flat' if u > .8 else 'bank' if u > .3 else 'wall')]; r[0] += 1; r[1] += s; r[2] = min(r[2], t[:, 2].min()); r[3] = max(r[3], t[:, 2].max())
for k, r in sorted(rows.items(), key=lambda q: -q[1][1]): print(*k, '| n', r[0], 'm2', round(r[1], 1), 'z', round(r[2], 1), round(r[3], 1))
gx, gy = np.meshgrid(np.arange(x0, x1, 4), np.arange(y1, y0, -4)); print('laser ground, columns x', gx[0].astype(int).tolist())
for r in range(len(gy)): print(int(gy[r, 0]), np.round(at(scan('ground'), gx[r], gy[r]), 1).tolist())
