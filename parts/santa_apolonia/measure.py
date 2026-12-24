# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The laser scan round the station on a 1 m grid -> cache/grid.npz, with profiles through station and museum.
uv run -q --with numpy --with rasterio --with pyproj --with pillow --with shapely python parts/santa_apolonia/measure.py      12 s the first time"""
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'tools')); GRID = HERE / 'cache/grid.npz'
X0, X1, Y0, Y1 = 1040, 1700, -760, -260
def grid():
    if not GRID.exists():
        from height import height
        x, y = np.meshgrid(np.arange(X0, X1, 1.), np.arange(Y0, Y1, 1.)); g, s = (a.reshape(x.shape).astype(np.float32) for a in height(x.ravel(), y.ravel())); np.savez(GRID, g=g, s=s)
    d = np.load(GRID); return d['g'], d['s']
G, S = grid()
def at(grid, x, y): return grid[np.rint(np.asarray(y) - Y0).astype(int), np.rint(np.asarray(x) - X0).astype(int)]
if __name__ == '__main__':
    print('holes', round(float(np.isnan(G).mean()), 3)); city = json.loads((HERE / 'data/city.json').read_text())
    H = {h['id']: h for h in city['houses']}
    for name, i in (('station', '2901704023001'), ('museum', '3600903001001')):
        r = np.array(H[i]['ring']); print(name, 'outline', [[round(v, 1) for v in p] for p in H[i]['ring']])
        L = [(np.hypot(*(b - a)), a, b) for a, b in zip(r, r[1:])]; n, a, b = max(L, key=lambda q: q[0]); t = (b - a) / n; u = np.array([-t[1], t[0]]); c = r[:-1].mean(0); u = u if u @ (c - a) > 0 else -u
        w = float(((r - a) @ u).max()); print('  longest side', round(float(n), 1), a, b, 'depth', round(w, 1))
        for f in (.1, .3, .5, .7, .9): q = a + t * n * f; d = np.arange(-6, w + 7, 3.); print(f'  across at {f:.0%}', ' '.join(f'{v:.0f}' for v in at(S, q[0] + u[0] * d, q[1] + u[1] * d)))
    k = 3; h = np.clip((S + 8) * 7 + 10, 0, 255); h[np.isnan(h)] = 0; im = Image.fromarray(h[::-1].astype(np.uint8)).resize((k * h.shape[1], k * h.shape[0])).convert('RGB'); D = ImageDraw.Draw(im); P = lambda p: ((p[0] - X0) * k, (Y1 - p[1]) * k)
    for q in city['houses']: D.line([P(p) for p in q['ring']], fill=(255, 170, 60))
    for l in city['levels']: D.line([P(p) for p in l['line']], fill=(80, 200, 255))
    n = json.loads((ROOT / 'parts/terreiro_do_trigo/data/outline.json').read_text()); D.line([P(p) for p in n['outline']], fill=(255, 40, 40), width=4)
    for x in range(1100, X1, 100): D.text((P((x, 0))[0], 4), str(x), fill='yellow')
    for y in range(-600, Y1, 100): D.text((4, P((0, y))[1]), str(y), fill='yellow')
    im.save(HERE / 'shots/02-border.jpg', quality=85); print('neighbour outline x to', max(p[0] for p in n['outline']))
