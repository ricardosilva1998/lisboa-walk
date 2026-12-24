# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rough pictures and triangle count of build.py's geometry (seconds): uv run -q --with numpy --with pillow python parts/quay/preview.py OUT.png. Back faces are left out, so a part that is inside out shows as a gap."""
import sys, pathlib
import numpy as np
from PIL import Image
src = (pathlib.Path(__file__).parent / 'build.py').read_text(); PARTS = []; EAST = 'quay_east' in sys.argv; OUT = sys.argv[1]; sys.argv = ['x', 'quay_east' if EAST else 'quay']
src = src[:src.index("out = HERE")].replace("    def build(s, name, mat, smooth=False):", "    def build(s, name, mat, smooth=False):\n        PARTS_.append((name, s)); n = sum(len(f) - 2 for f in s.f); print(name, n); return n")
exec(compile(src, 'build.py', 'exec'), {'__file__': str(pathlib.Path(__file__).parent / 'build.py'), 'PARTS_': PARTS, '__name__': 'x'})
BASE = dict(floor=(.62, .6, .56), wall=(.7, .67, .6), coping=(.7, .68, .62), slope=(.55, .52, .45), pontoons=(.6, .5, .4))
V, T, C = [], [], []; k = 0
for n, m in PARTS:
    b = np.array(BASE.get(n, (1, 1, 1))); V += m.v; C += [b * c[:3] for c in m.c]; T += [(f[0] + k, f[i] + k, f[i + 1] + k) for f in m.f for i in range(1, len(f) - 1)]; k += len(m.v)
W0 = [(-3000, -3000, -10), (3000, -3000, -10), (3000, 3000, -10), (-3000, 3000, -10)]
V, T, C = np.array(V), np.array(T), np.array(C); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
def shot(eye, look, fov, w=900, h=500):
    eye, look = np.array(eye, float), np.array(look, float); f = look - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); s = h / 2 / np.tan(np.radians(fov / 2)); q = V - eye; d = q @ f; P = np.stack([w / 2 + s * (q @ r) / np.maximum(d, .05), h / 2 - s * (q @ u) / np.maximum(d, .05)], 1)
    yy, xx = np.mgrid[:h, :w]; ray = f + r * ((xx - w / 2) / s)[..., None] + u * ((h / 2 - yy) / s)[..., None]; t = np.where(ray[..., 2] < 0, (-10 - eye[2]) / np.minimum(ray[..., 2], -1e-9), 1e9); Z = 1 / t; im = np.where((t < 1e8)[..., None], (.12, .24, .27), (.6, .72, .85))
    for i in np.flatnonzero((d[T].min(1) > .1) & (((eye - V[T[:, 0]]) * N).sum(1) > 0)):
        a, b, c = P[T[i]]; x0, x1 = int(max(0, min(a[0], b[0], c[0]))), int(min(w - 1, max(a[0], b[0], c[0]) + 1)); y0, y1 = int(max(0, min(a[1], b[1], c[1]))), int(min(h - 1, max(a[1], b[1], c[1]) + 1)); D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if x1 < x0 or y1 < y0 or abs(D) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); l0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / D; l1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / D; l2 = 1 - l0 - l1; z = l0 / d[T[i, 0]] + l1 / d[T[i, 1]] + l2 / d[T[i, 2]]; o = (l0 >= 0) & (l1 >= 0) & (l2 >= 0) & (z > Z[y0:y1 + 1, x0:x1 + 1])
        Z[y0:y1 + 1, x0:x1 + 1][o] = z[o]; im[y0:y1 + 1, x0:x1 + 1][o] = C[T[i]].mean(0) * (.45 + .55 * max(0, N[i] @ (-.5, -.55, .67)))
    return (np.clip(im, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8)
S = [((465, -826, -4.9), (560, -900, -8), 62), ((415, -833, -4.9), (500, -880, -8), 55), ((150, -915, -5.2), (215, -945, -8.5), 65), ((365, -960, 6), (345, -905, -8), 60), ((90, -990, 25), (200, -920, -8), 60), ((440, -780, 60), (520, -870, -8), 62)]
if EAST: S = [((760, -873, -5), (900, -832, -7), 60), ((720, -915, -6), (800, -868, -8), 60), ((1620, -430, -5), (1640, -380, -8), 60), ((1600, -470, 12), (1660, -380, -8), 60), ((650, -930, 60), (1000, -800, -8), 60), ((1700, -370, 5), (1620, -400, -8), 60)]
Image.fromarray(np.vstack([np.hstack([shot(*S[i]), shot(*S[i + 1])]) for i in (0, 2, 4)])).save(OUT)
