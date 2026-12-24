# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run -q --with numpy --with pillow --with shapely python parts/calcada_square/kit/test.py"""
import math, numpy as np
from PIL import Image
from shapely import Point, Polygon, box
import kit
for n, (t, x, y, w, h) in kit.CELLS.items():
    W, H = kit.TILES[t][:2]; assert x - w / 2 >= -1e-6 and x + w / 2 <= W + 1e-6 and y - h / 2 >= -1e-6 and y + h / 2 <= H + 1e-6, n
    q, uv = kit.cell(n, 7, -3, 1.1); assert np.allclose(uv(q), [((x + a * w / 2) / W, (y + b * h / 2) / H) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), n
black, cells = kit.marques(3, 4, .3); P = [Polygon(kit.cell(*c)[0]) for c in cells]; assert len(P) == 25
assert black.is_valid and all(p.intersection(black).area < .01 for p in P), 'a line runs under an ornament'
assert all(a.intersection(b).area < .01 for i, a in enumerate(P) for b in P[:i]), 'two ornaments overlap'
a = box(-25, -22, 35, 20); g = kit.municipio(0, 0, .01, a); assert g.is_valid and .40 < g.area / a.buffer(-.9).difference(Point(0, 0).buffer(6.75)).area < .60 and a.buffer(-.89).contains(g)
for n, (W, H, w, h) in {**kit.TILES, 'star': (10, 7, 2048, 2048)}.items():
    for s in 'cnr': im = np.asarray(Image.open(kit.HERE / f'{n}_{s}.webp').convert('RGB'), float); assert im.shape[1] / im.shape[0] == w / h, n; e = np.abs(im[:, 0] - im[:, -1]).mean(); i = np.abs(im[:, 0] - im[:, 1]).mean(); assert e < i * 1.6 + 6, (n, s, 'seam', e, i)
print('kit ok')
