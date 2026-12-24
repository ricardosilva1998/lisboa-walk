# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures beside real photos, from the photo's own solved camera.
uv run -q --with numpy --with scipy --with pillow python parts/jeronimos/shots.py cams          writes cache/photo-views.json for view.mjs (--res 1800x1500 --out parts/jeronimos/cache/like)
uv run ... shots.py join            cuts them to the photo's frame: shots/<nn>-vs-photo<ref>.jpg (the render alone, CONTRACT.md); side by side with the photo only in cache/pairs/"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 3)[0] + '/tools'); import guard
import json, math, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import cams
ALL = json.loads((HERE / 'cams.json').read_text()); USE = ['1542', '013', '682', '597', '598', '359', '171', '683']; W, H = 1800, 1500
if sys.argv[1] == 'cams':
    out = {}; turn = lambda q: [float(q[0] * math.cos(cams.ANGLE) - q[1] * math.sin(cams.ANGLE)), float(q[0] * math.sin(cams.ANGLE) + q[1] * math.cos(cams.ANGLE)), float(q[2])]
    for n in USE:
        c = np.array(ALL[n]['cam'], float); s, d, f = cams.axes(c); e = [*map(float, cams.world(c[0], c[1])), float(c[2])]; g = turn(f)
        out['p' + n] = [e, [a + 10 * b for a, b in zip(e, g)], dict(right=turn(s), up=turn(-d), f=c[6], cx=c[7], cy=c[8], w=ALL[n]['w'], h=ALL[n]['h'])]
    (HERE / 'cache/photo-views.json').write_text(json.dumps(out, indent=1))
else:
    for k, n in enumerate(USE):
        a = Image.open(HERE / f'cache/like/p{n}.jpg'); w, h = ALL[n]['w'], ALL[n]['h']; q = min(W / w, H / h); x, y = (W - w * q) / 2, (H - h * q) / 2; a = a.crop((round(x), round(y), round(x + w * q), round(y + h * q))); b = Image.open(next((HERE.parents[1] / 'reference/refs').glob(f'jeronimos-{n}.*'))).convert('RGB'); s = 636 if h > w * .5 else 1280
        a.resize((1280, round(1280 * h / w)), Image.LANCZOS).save(HERE / f'shots/{k + 11}-vs-photo{n}.jpg', quality=88)
        a, b = [i.resize((s, round(s * h / w)), Image.LANCZOS) for i in (a, b)]; side = s < 700; o = Image.new('RGB', (1280, a.height) if side else (1280, 2 * a.height + 8)); o.paste(b, (0, 0)); o.paste(a, (644, 0) if side else (0, a.height + 8)); (HERE / 'cache/pairs').mkdir(exist_ok=True); o.save(HERE / f'cache/pairs/{n}.jpg', quality=88)
