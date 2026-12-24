# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights along the square's fronts and over its floor. uv run -q --with rasterio --with pyproj python parts/figueira/heights.py -> data/heights.json
All points go through one call of tools/height.py: every call opens and reads all tiles again."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'tools'))
from height import height
# fronts: corner points as seen from the square, from left to right; the scan is read along lines behind the wall
F = dict(north=[(71.1, 1.8), (77.8, 1.9), (90.2, 1.2), (111.2, .1), (131, -1), (150.6, -2), (175, -3.3)], east=[(185.1, -4.4), (185.1, -12), (185.1, -27.7), (185.1, -61.4), (185.1, -78.3), (185.1, -91.3)],
         south=[(174.7, -104.7), (161.6, -104.5), (148.5, -104.2), (142.5, -104.1), (128.4, -103.9), (115.5, -103.7), (102.3, -103.5), (76.5, -103.1), (69.5, -103), (55.2, -102.7)], west=[(69.2, -90.5), (71, -5.4)])
DEEP = (.8, 1.5, 2.5, 4, 5.5, 7, 9, 11); asked, where = [], {}
def ask(key, q): where[key] = (sum(map(len, asked)), len(q)); asked.append(np.asarray(q, float))
for side, p in F.items():
    for a, b in zip(p, p[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); u = (b - a) / L; n = np.array([-u[1], u[0]]); s = np.outer(np.arange(1, L - .5, 1.), u) + a      # n: into the house
        for d in DEEP: ask((side, *a, *b, d), s + n * d)
        ask((side, *a, *b, 'g'), s - n * 2)
X, Y = np.meshgrid(np.arange(44, 226, 2.), np.arange(-150, 41, 2.)); ask('floor', np.c_[X.ravel(), Y.ravel()])
K = np.stack(np.meshgrid(np.arange(98, 121, .5), np.arange(-72, -48, .5)), -1).reshape(-1, 2); ask('king', K)
q = np.concatenate(asked); G, S = height(q[:, 0], q[:, 1]); of = lambda A, k: A[where[k][0]:where[k][0] + where[k][1]]; r2 = lambda v: None if np.isnan(v) else round(float(v), 2)
out = {}
for side, p in F.items():
    for a, b in zip(p, p[1:]):
        g = of(G, (side, *map(float, a), *map(float, b), 'g')); r = {d: [r2(np.nanpercentile(of(S, (side, *map(float, a), *map(float, b), d)), k)) for k in (20, 50, 90)] for d in DEEP}
        out[f'{side} {a} {b}'] = dict(ground=[r2(g[0]), r2(g[-1])], roof=r); print(side, a, b, 'ground', r2(g[0]), r2(g[-1]), '|', ' '.join(f'{d}:{v[1]:.1f}' for d, v in r.items()), '| max', max(v[2] for v in r.values()))
Z = of(G, 'floor').reshape(X.shape); out['floor'] = dict(x0=44, y0=-150, step=2, nx=X.shape[1], z=[r2(v) for v in Z.ravel()])
for y in (30, 4, -4, -14, -30, -50, -70, -84, -94, -100, -120, -140): print(y, ' '.join(f'{Z[(y + 150) // 2, (x - 44) // 2]:6.2f}' for x in range(48, 224, 12)))
g, s = of(G, 'king'), of(S, 'king'); m = s - g > 1.2; print('king top', np.nanmax(s), K[np.nanargmax(s)], 'raised', K[m].min(0), K[m].max(0))
(HERE / 'data/heights.json').write_text(json.dumps(out, separators=(',', ':')))
