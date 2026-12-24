# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Straight-down view of the square's paving out of one photo, to read the pattern. uv run -q --with numpy --with pillow python parts/municipio/rectify.py <name>. Looking only; nothing of a photo goes into the model.
Upright photos: the camera is level, its picture shifted. Marks: picture column -> place on the map; rows: (column, row, place, height above the paving)."""
import math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parents[2]
SHOTS = {   # start: x, y, looking (radians), focal length in pixels, row of the horizon, eye height
 '856': dict(start=(-162, -633, 2.4, 1100, 800, 1.7), marks=[(745, None, -222.73, -593.5, 0), (395, None, -222.73, -611.7, 0), (965, None, -222.5, -576.4, 0), (1160, 522, -207.3, -577, 18.9), (1160, 868, -207.3, -577, 0)]),
 '787': dict(start=(-215, -614, 0, 1500, 1000, 1.7), marks=[]),
}
def project(c, X, Y, h):
    x, y, a, f, hr, e = c; dx, dy = X - x, Y - y; z = dx * math.cos(a) + dy * math.sin(a); r = dx * math.sin(a) - dy * math.cos(a); return f * r / z, hr - f * (h - e) / z
def solve(s, w):
    c = np.array(s['start'], float); rows = s['marks']
    def err(c):
        out = []
        for col, row, X, Y, h in rows:
            u, v = project(c, X, Y, h); out.append(u + w / 2 - col)
            if row is not None: out.append(v - row)
        return np.array([*out, (c[5] - 1.65) * 200])
    lam = 1.
    for _ in range(400):
        e = err(c); J = np.stack([(err(c + d) - e) / d.sum() for d in np.diag([.01, .01, 1e-4, .5, .5, .01])], 1); n = c - np.linalg.solve(J.T @ J + lam * np.diag((J.T @ J).diagonal() + 1e-6), J.T @ e)
        if (err(n) ** 2).sum() < (e ** 2).sum(): c, lam = n, lam * .5
        else: lam *= 3
        if lam > 1e12: break
    return c, err(c)
def top(name, c, box=(-226, -150, -640, -576), k=16):
    im = np.asarray(Image.open(ROOT / f'reference/refs/mun-{name}.jpg').convert('RGB')); x0, x1, y0, y1 = box; X, Y = np.meshgrid(np.arange(x0, x1, 1 / k), np.arange(y1, y0, -1 / k)); x, y, a, f, hr, e = c
    z = (X - x) * math.cos(a) + (Y - y) * math.sin(a); r = (X - x) * math.sin(a) - (Y - y) * math.cos(a); ok = z > 1; u = np.where(ok, f * r / np.where(ok, z, 1) + im.shape[1] / 2, -1); v = np.where(ok, hr + f * e / np.where(ok, z, 1), -1); ok &= (u >= 0) & (v >= 0) & (u < im.shape[1] - 1) & (v < im.shape[0] - 1); o = np.zeros((*X.shape, 3), np.uint8); o[ok] = im[v[ok].astype(int), u[ok].astype(int)]; return Image.fromarray(o)
if __name__ == '__main__':
    n = sys.argv[1]; w = Image.open(ROOT / f'reference/refs/mun-{n}.jpg').width; c, e = solve(SHOTS[n], w); print(c.round(3).tolist(), 'errors', e.round(1).tolist()); top(n, c).save(sys.argv[2], quality=92)
