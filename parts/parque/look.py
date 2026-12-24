# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small pictures of the built park without Blender or a browser: flat colours, sun, no shadows, trees as plain crowns; for shape and position only.
parts/parque/run.sh look.py <out.jpg> <far|near|bare> s,u,height over ground  s,u,height (looked at)  [focal length in mm, 28]"""
import json, sys
import numpy as np
from PIL import Image
from land import H, HERE, xy
W, HI = 1100, 620; SUN = np.array([-.62, -.25, .74]); SUN = SUN / np.linalg.norm(SUN)
def scene(kind):
    q = [(f, np.load(HERE / f'cache/{f}.npz')) for f in (('far',) if kind == 'far' else ('floor', 'near', 'poles'))]; T, C = (np.concatenate([d[k][int(d['top']):] if f == 'poles' else d[k][~d['light']] if f != 'far' else d[k] for f, d in q]) for k in 'TC')
    if kind == 'bare': return T, C
    at = np.load(HERE / 'cache/crowns.npz')['at']; a = np.arange(7) * 2 * np.pi / 7; prof = [(.02, .24), (.30, .32), (.40, .58), (.26, .86), (.0, 1.)]; ring = np.array([[(r * np.cos(x), r * np.sin(x), z) for x in a] for r, z in prof]); t = []
    for i in range(4):
        for j in range(7): k = (j + 1) % 7; t += [[ring[i, j], ring[i, k], ring[i + 1, k]], [ring[i, j], ring[i + 1, k], ring[i + 1, j]]]
    t += [[(.02, 0, 0), (-.02, .02, 0), (0, 0, .3)], [(0, .02, 0), (0, -.02, 0), (0, 0, .3)]]; t = np.array(t); X = (t[None] * at[:, None, None, 3:4] + at[:, None, None, :3]).reshape(-1, 3, 3); c = np.tile(np.where(np.arange(len(t)) < 56, 1, 0)[None], (len(at), 1)).ravel()[:, None, None] * np.array([.055, .085, .025]) + .02
    return np.concatenate([T, X]), np.concatenate([C, np.broadcast_to(c, X.shape)])
def draw(T, C, eye, to, mm):
    f = to - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); M = np.stack([r, np.cross(r, f), f]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1) + 1e-9; n /= l[:, None]; face = ((eye - T[:, 0]) * n).sum(1) > 0; T, C, n = T[face], C[face].mean(1), n[face]
    col = C * (.35 + .25 * n[:, 2:] + 1.1 * np.clip(n @ SUN, 0, 1)[:, None]); V = (T - eye) @ M.T; k = V[..., 2] > .3; todo = [(v, c) for v, c in zip(V[k.all(1)], col[k.all(1)])]
    for v, c, q in zip(V[k.any(1) & ~k.all(1)], col[k.any(1) & ~k.all(1)], k[k.any(1) & ~k.all(1)]):          # cut at the near plane
        p = []
        for i in range(3):
            a, b = v[i], v[(i + 1) % 3]
            if q[i]: p.append(a)
            if q[i] != q[(i + 1) % 3]: p.append(a + (b - a) * (.3 - a[2]) / (b[2] - a[2]))
        todo += [(np.array([p[0], p[i], p[i + 1]]), c) for i in range(1, len(p) - 1)]
    im = np.zeros((HI, W, 3)); im[:] = np.linspace(0, 1, HI)[:, None, None] * [.25, .18, .05] + [.33, .50, .80]; Z = np.full((HI, W), 0.); F = mm / 36 * W
    for v, c in todo:
        x, y, w = W / 2 + F * v[:, 0] / v[:, 2], HI / 2 - F * v[:, 1] / v[:, 2], 1 / v[:, 2]; x0, x1, y0, y1 = max(int(np.ceil(x.min() - .5)), 0), min(int(x.max() + .5), W - 1), max(int(np.ceil(y.min() - .5)), 0), min(int(y.max() + .5), HI - 1)
        if x0 > x1 or y0 > y1: continue
        d = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if abs(d) < 1e-9: continue
        X, Y = np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)[:, None]; b = ((X - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (Y - y[0])) / d; g = ((x[1] - x[0]) * (Y - y[0]) - (X - x[0]) * (y[1] - y[0])) / d; z = w[0] + b * (w[1] - w[0]) + g * (w[2] - w[0]); S = Z[y0:y1 + 1, x0:x1 + 1]; m = (b >= 0) & (g >= 0) & (b + g <= 1) & (z > S)
        if m.any(): S[m] = z[m]; h = np.exp(-1 / z[m] / 2500)[:, None]; im[y0:y1 + 1, x0:x1 + 1][m] = c * h + np.array([.45, .55, .70]) * (1 - h)
    return Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1'))
if __name__ == '__main__':
    a = sys.argv; T, C = scene(a[2]); p = [np.array([*xy(s, u), float(H(s, u)) + h]) for s, u, h in (map(float, q.split(',')) for q in a[3:5])]; draw(T, C, p[0], p[1], float(a[5]) if len(a) > 5 else 28.).save(a[1], quality=88)
