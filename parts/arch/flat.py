# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Straighten a photo onto an upright plane of the arch, in metres, to read sizes. Output goes to a scratch folder, never into the project.
uv run -q --with numpy --with pillow python parts/arch/flat.py <photo file> <camera name> <v of the plane, or u=...> u0,u1,z0,z1 <pixels per metre> <out.jpg>"""
import json, pathlib, sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from solve import proj
f, cam, v, box, k, out = sys.argv[1:7]; C = json.loads((pathlib.Path(__file__).parent / 'cams.json').read_text())[cam]; u0, u1, z0, z1 = map(float, box.split(',')); k = float(k)
im = np.asarray(Image.open(f).convert('RGB')).astype(float); assert im.shape[1] == C['size'][0], im.shape
W, H = int((u1 - u0) * k), int((z1 - z0) * k); U, Z = np.meshgrid(u0 + (np.arange(W) + .5) / k, z1 - (np.arange(H) + .5) / k); back = cam[0] == '1'
if v.startswith('u='): X = np.c_[np.full(U.size, float(v[2:])), U.ravel(), Z.ravel()]; flip = float(v[2:]) > 0
else: X = np.c_[(-U if back else U).ravel(), np.full(U.size, float(v)), Z.ravel()]      # north side: drawn as seen, so left is east (+u)
p = proj(C['cam'], X, C['size']) - .5; x, y = np.clip(p[:, 0], 0, im.shape[1] - 1.01), np.clip(p[:, 1], 0, im.shape[0] - 1.01); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]
o = (im[j, i] * (1 - a) + im[j, i + 1] * a) * (1 - b) + (im[j + 1, i] * (1 - a) + im[j + 1, i + 1] * a) * b; o = Image.fromarray(o.reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(o)
st = 1 if k < 150 else .5
for t in np.arange(np.ceil(u0 / st) * st, u1, st): d.line([((t - u0) * k, 0), ((t - u0) * k, H)], fill=(255, 0, 0), width=1); d.text(((t - u0) * k + 2, 1), f'{t:g}', fill=(255, 0, 0))
for t in np.arange(np.ceil(z0 / st) * st, z1, st): d.line([(0, (z1 - t) * k), (W, (z1 - t) * k)], fill=(0, 0, 255), width=1); d.text((1, (z1 - t) * k + 1), f'{t:g}', fill=(0, 0, 255))
o.save(out, quality=90)
