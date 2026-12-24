# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick top view of cache/floor.npz: sh parts/estrela/cache/run.sh plot.py [x0 y0 x1 y1]     -> cache/top.jpg"""
import sys, json, pathlib, numpy as np
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; b = [float(a) for a in sys.argv[1:5]] or [-1835, 295, -1405, 755]; S = 1500 / max(b[2] - b[0], b[3] - b[1]); im = Image.new('RGB', (int((b[2] - b[0]) * S), int((b[3] - b[1]) * S)), (255, 0, 255)); d = ImageDraw.Draw(im, 'RGBA')
C = dict(road=(105, 105, 110), sett=(60, 60, 66), paving=(225, 218, 200), path=(170, 125, 95), sand=(225, 195, 140), grass=(110, 150, 80), stone=(190, 190, 205), kerb=(40, 40, 40), water=(50, 90, 140)); w = json.loads((HERE / 'data/walk.json').read_text()); q = lambda x, y: ((x - b[0]) * S, (b[3] - y) * S)
F = np.load(HERE / 'cache/floor.npz')
for k in F.files:
    for t in F[k]:
        if k in ('kerb',) or abs(np.cross(t[1] - t[0], t[2] - t[0])[2]) < 1e-6: d.line([q(*p[:2]) for p in t], fill=(40, 40, 40, 255), width=1); continue
        n = np.cross(t[1] - t[0], t[2] - t[0]); n = n / np.linalg.norm(n); s = min(1.15, max(.5, .55 + .5 * n @ (-.5, .5, .75))); d.polygon([q(*p[:2]) for p in t], fill=tuple(int(min(255, c * s)) for c in C[k]))
for a in w['walls']: d.line([q(*a[:2]), q(*a[2:4])], fill=(220, 30, 30, 255), width=2)
for p in w['posts']: x, y = q(*p[:2]); r = max(2, p[2] * S); d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 0, 200, 255))
im.save(HERE / 'cache/top.jpg', quality=85)
