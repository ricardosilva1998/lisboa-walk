# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture on the laser scan, and ground heights along the streets.
uv run -q --with rasterio --with pyproj --with pillow python parts/sao_roque/study.py      -> shots/01-plan.jpg, data/ground.json (2 m grid)"""
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = ROOT / 'parts/sao_roque'; sys.path.insert(0, str(ROOT / 'tools'))
from height import height
X0, X1, Y0, Y1, K = -430, -270, -20, 370, 6      # K: pixels per metre
x, y = np.meshgrid(np.arange(X0, X1, 1.), np.arange(Y1, Y0, -1.)); g, s = (a.reshape(x.shape) for a in height(x.ravel(), y.ravel()))
gx, gy = np.meshgrid(np.arange(X0, X1 + 1, 2.), np.arange(Y0, Y1 + 1, 2.)); gz = height(gx.ravel(), gy.ravel())[0].reshape(gx.shape)
(HERE / 'data/ground.json').write_text(json.dumps(dict(x0=X0, y0=Y0, step=2, nx=gx.shape[1], ny=gx.shape[0], z=np.round(gz, 2).tolist())))
h = np.clip((s - g) / 30, 0, 1); im = Image.fromarray((60 + 170 * h).astype(np.uint8)).resize((x.shape[1] * K, x.shape[0] * K)).convert('RGB'); d = ImageDraw.Draw(im); P = lambda p: ((p[0] - X0) * K, (Y1 - p[1]) * K)
M = json.loads((HERE / 'data/map.json').read_text())
for k, w in M['ways'].items():
    t, p = w['tags'], list(map(P, w['p']))
    if t.get('layer', '0').startswith('-') or 'tunnel' in t: continue
    if 'building' in t: d.line(p, fill=(255, 210, 60), width=2); q = np.mean(w['p'][:-1], 0); X0 < q[0] < X1 and Y0 < q[1] < Y1 and d.text(P(q), k[-6:], fill=(255, 90, 60))
    elif t.get('railway') == 'tram': d.line(p, fill=(255, 0, 200), width=2)
    elif t.get('barrier') == 'kerb': d.line(p, fill=(90, 220, 255), width=1)
for a, b, t in M['points']:
    if t.get('natural') == 'tree': u, v = P((a, b)); d.ellipse((u - 8, v - 8, u + 8, v + 8), outline=(60, 255, 60), width=2)
for v in range(X0, X1, 50): d.text(P((v, Y1)), str(v), fill='white')
for v in range(Y0 + 5, Y1, 20): d.text(P((X0, v)), str(v), fill='white')
im.save(HERE / 'shots/01-plan.jpg', quality=88); print(im.size)
for name, a, b in (('Garrett', (-121, -291), (-350, -262)), ('Chiado', (-350, -262), (-412, -238)), ('Camoes', (-412, -232), (-484, -224)), ('Alecrim', (-418, -258), (-440, -310)), ('Ivens', (-193, -283), (-203, -340)), ('Serpa S', (-296, -270), (-305, -320)), ('Serpa N', (-300, -262), (-290, -215)), ('Sacramento', (-150, -283), (-160, -235))):
    t = np.linspace(0, 1, 13); q = np.outer(1 - t, a) + np.outer(t, b); print(name, np.round(height(q[:, 0], q[:, 1])[0], 1).tolist())
for name, a, b in (('Misericordia-Pedro', (-355, -5), (-385, 345)), ('Largo', (-355, 40), (-305, 40)), ('Upper terrace', (-372, 200), (-366, 335)), ('Lower terrace', (-345, 215), (-342, 335)), ('Gloria', (-372, 195), (-300, 210))):
    t = np.linspace(0, 1, 15); q = np.outer(1 - t, a) + np.outer(t, b); print(name, np.round(height(q[:, 0], q[:, 1])[0], 1).tolist())
