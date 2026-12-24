# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Second half of flat.mjs: triangles seen straight on, sun from the upper left, as a picture."""
import json, sys
import numpy as np
from PIL import Image
C = dict(render=(222, 216, 200), plaster=(232, 216, 200), cream=(239, 232, 210), stone=(216, 210, 196), clay=(190, 110, 80), door=(40, 60, 45), wood=(96, 52, 42), glass=(70, 78, 88), white=(240, 240, 235), dark=(30, 30, 30), pale=(170, 172, 170), iron=(40, 55, 45), green=(50, 90, 60), hedge=(80, 120, 50), moss=(80, 72, 58), rock=(110, 100, 88), rough=(180, 172, 155), water=(50, 80, 85), band=(70, 72, 78), bowl=(205, 196, 176), grey=(150, 152, 152), tin=(105, 118, 128))
d = json.load(open(sys.argv[1])); R = np.array(d['rows'], float); T = R[:, 1:].reshape(-1, 3, 3); lo, hi = T[..., :2].min((0, 1)) - .5, T[..., :2].max((0, 1)) + .5; K = 45
W, H = ((hi - lo) * K).astype(int); depth = np.full((H, W), -1e9); im = np.full((H, W, 3), (150, 180, 215), np.uint8)
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; sun = np.array([-.45, .6, .66])
for t, m, k in zip(T, R[:, 0].astype(int), n):
    if k[2] <= .001: continue
    q = np.stack([(t[:, 0] - lo[0]) * K, (hi[1] - t[:, 1]) * K], 1); a, b = np.maximum(np.floor(q.min(0)), 0).astype(int), np.minimum(np.ceil(q.max(0)) + 1, (W, H)).astype(int)
    x, y = np.meshgrid(np.arange(a[0], b[0]) + .5, np.arange(a[1], b[1]) + .5); D = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
    if abs(D) < 1e-9: continue
    u = ((q[1, 1] - q[2, 1]) * (x - q[2, 0]) + (q[2, 0] - q[1, 0]) * (y - q[2, 1])) / D; v = ((q[2, 1] - q[0, 1]) * (x - q[2, 0]) + (q[0, 0] - q[2, 0]) * (y - q[2, 1])) / D; w = 1 - u - v
    z = u * t[0, 2] + v * t[1, 2] + w * t[2, 2]; s = depth[a[1]:b[1], a[0]:b[0]]; ok = (u >= 0) & (v >= 0) & (w >= 0) & (z > s); s[ok] = z[ok]; im[a[1]:b[1], a[0]:b[0]][ok] = np.clip(np.array(C.get(d['names'][m], (200, 0, 200))) * (.55 + .5 * max(0, k @ sun)), 0, 255)
# soft shade under everything that stands out
for dx, dy in ((3, 4), (6, 9), (10, 15)):
    over = np.roll(depth, (dy, dx), (0, 1)) - depth; im[(over > .04 * dy) & (depth > -1e8) & (over < 50)] = (im[(over > .04 * dy) & (depth > -1e8) & (over < 50)] * .82).astype(np.uint8)
Image.fromarray(im).save(sys.argv[2]); print(W, H, sys.argv[2])
