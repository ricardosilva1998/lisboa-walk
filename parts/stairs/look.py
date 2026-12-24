# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Drawing of shapes without browser or Blender, to judge form only (flat tones, own small rasteriser): uv run -q --with numpy --with pillow python parts/stairs/look.py <shapes.json> <out.png> x,y,z x,y,z mm"""
import json, sys
import numpy as np
from PIL import Image
f, out, pos, to, mm = sys.argv[1:6]; pos, to = (np.array([float(v) for v in q.split(',')]) for q in (pos, to)); W, H = 1500, 1000; s = json.load(open(f))
d = to - pos; d /= np.linalg.norm(d); r = np.cross(d, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, d); F = float(mm) / 36 * W; Z = np.full((H, W), 1e9); I = np.ones((H, W, 3)) * (.62, .74, .88); SUN = np.array((-.5, -.45, .74)); SUN /= np.linalg.norm(SUN)
C = dict(stone=(.86, .82, .74), side=(.74, .70, .62), wall=(.78, .73, .64), paving=(.70, .69, .66), iron=(.10, .14, .12), bar=(.10, .14, .12), ground=(.55, .54, .50))
for name, p in s['parts'].items():
    if name in ('veil', 'lace'): continue
    P = np.array(p['pos']).reshape(-1, 3); K = np.array(p['col']).reshape(-1, 3); N = np.array(p['nor']).reshape(-1, 3); T = np.array(p['idx']).reshape(-1, 3); q = P - pos; c = np.c_[q @ r, q @ u, q @ d]
    for t in T:
        a = c[t]; n = N[t[0]]
        if a[:, 2].min() < .15 or (pos - P[t[0]]) @ n <= 0: continue
        x, y = W / 2 + F * a[:, 0] / a[:, 2], H / 2 - F * a[:, 1] / a[:, 2]; x0, x1, y0, y1 = max(0, int(x.min())), min(W - 1, int(x.max()) + 1), max(0, int(y.min())), min(H - 1, int(y.max()) + 1); D = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if x0 > x1 or y0 > y1 or abs(D) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); l = ((y[1] - y[2]) * (X - x[2]) + (x[2] - x[1]) * (Y - y[2])) / D; m = ((y[2] - y[0]) * (X - x[2]) + (x[0] - x[2]) * (Y - y[2])) / D; o = 1 - l - m; iz = l / a[0, 2] + m / a[1, 2] + o / a[2, 2]; z = 1 / np.where(iz > 1e-9, iz, 1e-9); ok = (l >= 0) & (m >= 0) & (o >= 0) & (z < Z[y0:y1 + 1, x0:x1 + 1])
        if not ok.any(): continue
        k = (l[..., None] * K[t[0]] / a[0, 2] + m[..., None] * K[t[1]] / a[1, 2] + o[..., None] * K[t[2]] / a[2, 2]) * z[..., None]; Z[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]; I[y0:y1 + 1, x0:x1 + 1][ok] = (k * C[name] * (.45 + .6 * max(0, n @ SUN)))[ok]
Image.fromarray((np.clip(I, 0, 1) ** .8 * 255).astype('uint8')).resize((W * 2 // 3, H * 2 // 3), Image.LANCZOS).save(out)
