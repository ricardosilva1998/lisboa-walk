# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Measures São Vicente de Fora in the laser scan and the map: plan picture and heights (docs/city/sao-vicente.md).
uv run -q --python 3.13 --with rasterio --with pyproj --with shapely --with pillow --with numpy python parts/sao_vicente/study.py [x0 x1 y0 y1 step out.png]"""
import sys; sys.path[:0] = ['tools', 'far']
import guard, pathlib, numpy as np
from height import height
from PIL import Image, ImageDraw
import osm
HERE = pathlib.Path(__file__).resolve().parent
def grid(x0, x1, y0, y1, s): X, Y = np.meshgrid(np.arange(x0, x1, s), np.arange(y1, y0, -s)); g, t = height(X.ravel(), Y.ravel()); return g.reshape(X.shape), t.reshape(X.shape)
if __name__ == '__main__':
    a = sys.argv[1:]; x0, x1, y0, y1, s = map(float, a[:5]) if len(a) >= 5 else (860, 1120, -330, -60, .5); g, t = grid(x0, x1, y0, y1, s); np.savez_compressed(HERE / 'cache/grid.npz', g=g, t=t, box=[x0, x1, y0, y1, s])
    k = 1000 / g.shape[1]; lo, hi = np.nanmin(g), np.nanpercentile(t, 99.9); c = np.clip((t - lo) / (hi - lo), 0, 1); dy, dx = np.gradient(t, s); sh = np.clip(.75 + .35 * (dx * -.7 + dy * -.7) / np.sqrt(1 + dx ** 2 + dy ** 2), .2, 1.2)
    im = Image.fromarray((np.stack([np.interp(c, [0, .35, .7, 1], v) for v in ([40, 90, 235, 255], [70, 150, 200, 255], [120, 90, 90, 255])], -1) * sh[..., None]).clip(0, 255).astype(np.uint8)).resize((1000, int(g.shape[0] * k)), 0); d = ImageDraw.Draw(im); P = lambda x, y: ((x - x0) / s * k, (y1 - y) / s * k)
    _, _, _, T, L, A = osm.load('osm')
    for i, l in L.items():
        w = T.get(i, {}); q = np.array(l.coords); m = q.mean(0)
        if not (x0 < m[0] < x1 and y0 < m[1] < y1): continue
        if {'building', 'building:part', 'highway', 'barrier', 'historic'} & w.keys(): d.line([P(*p) for p in q], fill=(255, 255, 0) if 'highway' in w else (0, 0, 0), width=2)
        if {'name', 'amenity', 'historic', 'tourism'} & w.keys() or w.get('highway') == 'steps': print(i, {a: b for a, b in w.items() if a in ('name', 'building', 'amenity', 'historic', 'highway', 'height', 'tourism', 'building:levels')}, 'mid', np.round(m, 1), len(q))
    for i, (w, g_) in A.items():
        if i[0] == 'r' and x0 < g_.centroid.x < x1 and y0 < g_.centroid.y < y1: print(i, w, g_.wkt[:900])
    for v in range(int(x0 // 20 + 1) * 20, int(x1), 20): d.line([P(v, y0), P(v, y1)], fill=(90, 90, 90)); d.text(P(v, y1), str(v), fill=(255, 255, 255))
    for v in range(int(y0 // 20 + 1) * 20, int(y1), 20): d.line([P(x0, v), P(x1, v)], fill=(90, 90, 90)); d.text(P(x0, v), str(v), fill=(255, 255, 255))
    im.save(a[5] if len(a) > 5 else HERE / 'cache/plan.png')
