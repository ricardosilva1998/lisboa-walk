# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The map plan over the laser heights, cache/plan.png (6 px per metre). uv run -q --with numpy --with pillow python parts/municipio/draw.py"""
import json, pathlib, numpy as np
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; d = np.load(H / 'cache/laser.npz'); s, g, x, y = d['s'], d['g'], d['x'], d['y']; K = 6
hh = np.nan_to_num(s - g); im = np.stack([np.clip(60 + hh * 8, 0, 255)] * 3, -1); gy, gx = np.gradient(np.nan_to_num(s)); im = np.clip(im * np.clip(1 - .15 * (gx + gy), .5, 1.4)[..., None], 0, 255).astype('u1')
im = Image.fromarray(im).resize((len(x) * K // 2, len(y) * K // 2), 0); D = ImageDraw.Draw(im); P = lambda p: ((p[0] - x[0]) * K, (y[0] - p[1]) * K)
for i, t, L in json.loads((H / 'cache/plan.json').read_text()):
    c = (255, 90, 60) if 'building' in t or 'building:part' in t else (90, 200, 255) if 'highway' in t else (255, 230, 60) if 'railway' in t else (90, 255, 90) if t.get('natural') or t.get('barrier') or t.get('amenity') else (200, 120, 255)
    for l in L:
        if len(l) > 1: D.line([P(p) for p in l], fill=c, width=2)
        else: D.ellipse([*(v - 3 for v in P(l[0])), *(v + 3 for v in P(l[0]))], outline=c)
    if ('building' in t) and L and L[0]: q = np.mean(L[0], 0); D.text(P(q), i[-5:] + ' ' + t.get('name', '')[:22], fill=(255, 255, 0))
for a in range(int(x[0]), int(x[-1]) + 1, 10): D.line([P((a, y[0])), (P((a, y[0]))[0], 8 if a % 50 else 20)], fill=(0, 255, 0)); a % 50 == 0 and D.text((P((a, y[0]))[0], 20), str(a), fill=(0, 255, 0))
for a in range(int(y[-1]), int(y[0]) + 1, 10): D.line([(0, P((x[0], a))[1]), (8 if a % 50 else 20, P((x[0], a))[1])], fill=(0, 255, 0)); a % 50 == 0 and D.text((22, P((x[0], a))[1]), str(a), fill=(0, 255, 0))
im.save(H / 'cache/plan.png'); print(im.size)
