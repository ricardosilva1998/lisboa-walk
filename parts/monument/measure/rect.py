# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Straighten a solved photo onto a plane or a drum, with a measuring grid.
rect.py photo out plane:y0[:turn] u0 u1 z0 z1 [px per metre] [grid]     upright plane at distance y0 in front of the axis, turned by `turn` degrees (0 = south side, 90 = east)
rect.py photo out drum:r a0 a1 z0 z1 [px per metre] [grid]              drum of radius r, angles in degrees (0 = south, + towards east); u = angle"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, json, numpy as np
sys.path.insert(0, '.'); sys.dont_write_bytecode = True
import ov
from camfit import cam, proj
from PIL import Image, ImageDraw
n, out, kind = sys.argv[1:4]; u0, u1, z0, z1 = map(float, sys.argv[4:8]); k = float(sys.argv[8]) if len(sys.argv) > 8 else 300; g = float(sys.argv[9]) if len(sys.argv) > 9 else .1
im = np.asarray(Image.open(ov.REF + n + '.jpg').convert('RGB')).astype(float); c = cam(np.array(ov.CAMS[n]), ov.size(n)); t = kind.split(':'); drum = t[0] == 'drum'; r = float(t[1]); s = r * np.pi / 180 if drum else 1.
W, H = int((u1 - u0) * s * k), int((z1 - z0) * k); U, Z = np.meshgrid(u0 + (np.arange(W) + .5) / k / s, z1 - (np.arange(H) + .5) / k)
def world(U, Z):
    if drum: a = np.radians(U - 90); return np.column_stack([r * np.cos(a), r * np.sin(a), Z])
    a = np.radians(float(t[2]) if len(t) > 2 else 0); return np.column_stack([U * np.cos(a) + r * np.sin(a), U * np.sin(a) - r * np.cos(a), Z])
p = proj(c, world(U.ravel(), Z.ravel())); x = np.clip(p[:, 0], 0, im.shape[1] - 1.01); y = np.clip(p[:, 1], 0, im.shape[0] - 1.01); i, j = x.astype(int), y.astype(int); fx, fy = (x - i)[:, None], (y - j)[:, None]
o = (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy; q = Image.fromarray(o.reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(q)
if g > 0:
    gu = g if not drum else 15.
    for v in np.arange(np.ceil(u0 / gu) * gu, u1, gu): X = (v - u0) * s * k; d.line([(X, 0), (X, H)], fill=(255, 0, 0)); d.text((X + 2, 2), f'{v:g}'[:6], fill=(255, 0, 0))
    for v in np.arange(np.ceil(z0 / g) * g, z1, g): Y = (z1 - v) * k; d.line([(0, Y), (W, Y)], fill=(255, 0, 0)); d.text((2, Y + 1), f'{v:.2f}', fill=(255, 0, 0))
q.save(out, quality=93); print(q.size)
