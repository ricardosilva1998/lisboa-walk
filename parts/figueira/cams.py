# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Solves the cameras of the reference photos from known corners (map, laser) and flattens the photo onto the floor or a front, to read measures off it.
uv run -q --with numpy --with scipy --with pillow python parts/figueira/cams.py solve [photo..]        residuals in pixels
... floor <photo> x0 x1 y0 y1 z px_per_m          ... wall <photo> ax ay bx by z0 z1 px_per_m      -> cache/m/*.jpg with a metre grid"""
import json, pathlib, sys
import numpy as np
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; REF = HERE / 'cache/refs'; OUT = HERE / 'cache/m'
# photo: (start x, y, z, heading in degrees clockwise from north, pitch, 35 mm focal length), [(px, py, x, y, z)]
P = json.loads((HERE / 'data/points.json').read_text())
def rot(h, p, r):
    h, p, r = map(np.radians, (h, p, r)); f = np.array([np.sin(h) * np.cos(p), np.cos(h) * np.cos(p), np.sin(p)]); s = np.array([np.cos(h), -np.sin(h), 0]); u = np.cross(s, f); return np.array([s * np.cos(r) + u * np.sin(r), u * np.cos(r) - s * np.sin(r), f])
def project(c, X, size):
    q = (np.asarray(X, float) - c[:3]) @ rot(*c[3:6]).T; f = c[6] / 36 * max(size); return np.c_[size[0] / 2 + f * q[:, 0] / q[:, 2], size[1] / 2 + (c[7] * size[1] if len(c) > 7 else 0) - f * q[:, 1] / q[:, 2]], q[:, 2]
def solve(k):
    size = Image.open(REF / f'figueira-{k}.jpg').size; q = np.array(P[k]['points'], float); s = P[k]['start']; x0 = np.array([*s[:5], 0, s[5]], float)
    if 'eye' in P[k]:      # picture straightened by its author: eye height known, lens shifted up or down
        r = least_squares(lambda c: np.r_[((project(c, q[:, 2:], size)[0] - q[:, :2]) / 4).ravel(), c[5] / 3, (c[2] - P[k]['eye']) * 20], [*x0, 0], x_scale=[5, 5, 2, 5, 3, 1, 4, .1]); return r.x, size, project(r.x, q[:, 2:], size)[0] - q[:, :2]
    r = least_squares(lambda c: np.r_[((project(c, q[:, 2:], size)[0] - q[:, :2]) / 4).ravel(), c[5] / 3], x0, loss='soft_l1', x_scale=[5, 5, 2, 5, 3, 1, 4]); return r.x, size, project(r.x, q[:, 2:], size)[0] - q[:, :2]
def flat(k, corner, right, up, w, h, s, name, label):      # the photo laid onto the plane corner + a * right + b * up, w x h metres, s pixels a metre
    c, size, _ = solve(k); im = np.asarray(Image.open(REF / f'figueira-{k}.jpg').convert('RGB')); a, b = np.meshgrid((np.arange(int(w * s)) + .5) / s, h - (np.arange(int(h * s)) + .5) / s); X = corner + a[..., None] * right + b[..., None] * up; p, d = project(c, X.reshape(-1, 3), size); p = p.reshape(*a.shape, 2); ok = (d.reshape(a.shape) > .3) & (p >= 0).all(-1) & (p[..., 0] < size[0] - 1) & (p[..., 1] < size[1] - 1)
    out = np.zeros((*a.shape, 3), np.uint8); i = p[ok].astype(int); out[ok] = im[i[:, 1], i[:, 0]]; pic = Image.fromarray(out); D = ImageDraw.Draw(pic); u0, v0 = label
    for m in range(int(np.ceil(u0)), int(u0 + w) + 1): x = (m - u0) * s; D.line([(x, pic.height - (14 if m % 5 == 0 else 6)), (x, pic.height)], fill=(255, 0, 0)); m % 5 == 0 and D.text((x + 2, pic.height - 14), str(m), fill=(255, 0, 0))
    for m in range(int(np.ceil(v0)), int(v0 + h) + 1): y = pic.height - (m - v0) * s; D.line([(0, y), (14 if m % 5 == 0 else 6, y)], fill=(255, 0, 0)); m % 5 == 0 and D.text((16, y - 5), str(m), fill=(255, 0, 0))
    OUT.mkdir(parents=True, exist_ok=True); pic.save(OUT / f'{name}.jpg', quality=90); print(OUT / f'{name}.jpg', pic.size)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'solve':
        for k in a[1:] or P: c, size, r = solve(k); print(k, 'pos', c[:3].round(1), 'heading', c[3].round(1) % 360, 'pitch', c[4].round(1), 'roll', c[5].round(1), 'mm', c[6].round(1), 'shift', c[7:].round(3), '| off', ' '.join(f'{int(u)},{int(v)}' for u, v in r))
    elif a[0] == 'save': (HERE / 'data/cams.json').write_text(json.dumps({k: dict(cam=[round(float(v), 4) for v in c], size=z) for k in P for c, z, _ in [solve(k)]}))      # for shot.py
    elif a[0] == 'floor': x0, x1, y0, y1, z, s = map(float, a[2:8]); flat(a[1], np.array([x0, y0, z]), np.array([1., 0, 0]), np.array([0, 1., 0]), x1 - x0, y1 - y0, s, f'floor-{a[1]}', (x0, y0))
    else: ax, ay, bx, by, z0, z1, s = map(float, a[2:9]); u = np.array([bx - ax, by - ay, 0]); L = np.hypot(*u[:2]); flat(a[1], np.array([ax, ay, z0]), u / L, np.array([0, 0, 1.]), L, z1 - z0, s, f'wall-{a[1]}-{ax:.0f}-{ay:.0f}', (0, z0))
