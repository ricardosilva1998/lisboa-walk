# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Levels and widths along the axis, from the laser scan: s metres from the start point, free width between houses, ground at the middle and 12 m to each side.
uv run -q --with numpy --with rasterio --with pyproj python parts/saldanha/measure.py      (tools/height.py opens every tile per call, so the whole area is read once and kept in cache/grid.npz, 1 m)"""
import math, sys, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'tools')); GRID = HERE / 'cache/grid.npz'
X0, X1, Y0, Y1 = -420, 700, 1420, 3420
LINES = {'Fontes Pereira de Melo': ((-330, 1600), (175, 2195)), 'República': ((258, 2330), (480, 3183))}     # start, end, project metres; middles by eye from shots/01-plan.jpg

def grid():
    if not GRID.exists():
        from height import height
        x, y = np.meshgrid(np.arange(X0, X1, 1.), np.arange(Y0, Y1, 1.)); g, s = (a.reshape(x.shape).astype(np.float32) for a in height(x.ravel(), y.ravel())); np.savez(GRID, g=g, s=s)
    d = np.load(GRID); return d['g'], d['s']
G, S = grid()
def height(x, y): i, j = np.rint(np.asarray(y) - Y0).astype(int), np.rint(np.asarray(x) - X0).astype(int); return G[i, j], S[i, j]

def walls(p, n, reach=60, tall=7.5):
    """First thing over 7.5 m on each side that stays tall and even for 6 m: a house rather than a tree crown."""
    out = []
    for e in (-1, 1):
        d = np.arange(4, reach, 1.); g, s = height(p[0] + e * d * n[0], p[1] + e * d * n[1]); h = s - g
        run = [i for i in range(len(d) - 6) if (h[i:i + 6] > tall).all() and np.std(h[i:i + 6]) < 3]; out.append(d[run[0]] if run else np.nan)
    return out
if __name__ == '__main__':
    assert np.isfinite(G).mean() > .97, 'holes in the scan'
    for name, (a, b) in LINES.items():
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); t = (b - a) / L; n = np.array([t[1], -t[0]]); print(f'\n{name}: {L:.0f} m, bearing {(341.9 + math.degrees(math.atan2(t[0], t[1]))) % 360:.0f}')
        for s in np.arange(0, L + 1, 50):
            p = a + s * t; w = walls(p, n); z = height(np.array([p[0], p[0] - 12 * n[0], p[0] + 12 * n[0]]), np.array([p[1], p[1] - 12 * n[1], p[1] + 12 * n[1]]))[0]
            print(f's {s:4.0f}  ({p[0]:6.0f},{p[1]:6.0f})  z {z[0]:6.2f}  left {z[1]:6.2f} right {z[2]:6.2f}   free left {w[0]:4.0f} right {w[1]:4.0f}')
    x, y = np.meshgrid(np.arange(190, 291, 10.), np.arange(2210, 2331, 10.)); g = height(x, y)[0]
    print('\nsquare, ground z; columns x', x[0].astype(int)); [print(int(y[i, 0]), np.round(g[i], 1)) for i in range(len(y) - 1, -1, -1)]
    x, y = np.meshgrid(np.arange(225, 262, 1.), np.arange(2240, 2290, 1.)); g, s = height(x, y); h = s - g; i = np.unravel_index(np.nanargmax(h), h.shape); print('\nhighest thing inside the circle (statue?):', x[i], y[i], 'ground', round(float(g[i]), 2), 'top', round(float(s[i]), 2))
