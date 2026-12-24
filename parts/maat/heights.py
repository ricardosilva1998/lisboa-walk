# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Smooth roof heights and step lines from the laser, for build.py. Writes heights.json.
uv run -q --with numpy --with scipy python parts/maat/heights.py"""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scan
from lip import at, smooth, level, GR, SF
NORTH = [(83.5, -3.), (90, 1.5), (96, 8.2), (98.5, 18), (97, 27), (92, 36), (84, 43), (77.5, 46), (84, 55), (90, 59), (105, 60.5), (120, 62), (150, 64), (175, 63.5), (190, 62), (200, 60), (212, 57), (225, 53), (237, 49), (247, 45.6), (251.4, 45), (251.2, 36.5)]      # the roof's edge away from the river, west to east
BRIDGE = [(112, 45), (100, 50), (90, 55.5), (80, 62.5), (70, 72), (63, 83), (56, 93), (52, 101), (49, 110), (47, 120), (45.5, 128)]           # centre line of the footbridge
def inside(poly, x, y):
    p = np.asarray(poly, float); q = np.roll(p, -1, 0); c = np.zeros(np.shape(x), bool)
    for (x0, y0), (x1, y1) in zip(p, q): c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
    return c
def distance(line, x, y):
    p = np.asarray(line, float); d = np.full(np.shape(x), 1e9)
    for a, b in zip(p, p[1:]): t = np.clip(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1])))
    return d
if __name__ == '__main__':
    J = json.loads((scan.HERE / 'curves.json').read_text()); lip = [p[:2] for p in J['lip'] if p[0] > 85]; poly = lip + NORTH[::-1]; u, v = np.meshgrid(scan.U[::2], scan.V[::2]); s = SF[::2, ::2]; g = GR[::2, ::2]
    ok = inside(poly, u, v) & (distance(poly + poly[:1], u, v) > 2.6) & ~((u > 121) & (u < 147) & (v > 9) & (v < 19)) & (distance(BRIDGE, u, v) > 4.5)
    pu, pv, pz = u[ok], v[ok], s[ok]; gu, gv = np.arange(72, 257, 2.), np.arange(-10, 69, 2.); R = np.zeros((len(gv), len(gu)))
    for j, b in enumerate(gv):
        for i, a in enumerate(gu):
            if not (inside(poly, a, b) or distance(poly + poly[:1], a, b) < 4): R[j, i] = np.nan; continue
            for h in (2.5, 4, 7, 14):
                w = np.exp(-((pu - a) ** 2 + (pv - b) ** 2) / (2 * h * h)); 
                if w.sum() > 12: break
            z = pz; A = np.c_[np.ones(len(pu)), pu - a, pv - b]
            for _ in range(3): M = A.T * w; c = np.linalg.solve(M @ A + np.diag([0, .5, .5]), M @ z); w = w / (1 + ((z - A @ c) / .25) ** 2)            # railings, people and plants weigh less
            R[j, i] = c[0]
    F = {f'{z}': np.round(level(z, 90, 228), 2).tolist() for z in (-6.45, -4.9)}
    e = pz - np.array([R[min(len(gv) - 1, int((b + 10) / 2)), min(len(gu) - 1, int((a - 72) / 2))] for a, b in zip(pu, pv)]); print('roof against laser: median', np.round(np.median(e), 2), 'middle 90 %', np.round(np.percentile(e, [5, 95]), 2)); assert abs(np.median(e)) < .1
    (scan.HERE / 'heights.json').write_text(json.dumps(dict(u0=72, v0=-10, step=2, bridge=BRIDGE, roof=np.where(np.isnan(R), None, np.round(R, 2)).tolist(), north=NORTH, steps=F)))
    for z, l in F.items(): print(z, l[::8])
    for j in range(0, len(gv), 4): print(int(gv[j]), ' '.join('  .  ' if np.isnan(q) else f'{q:5.1f}' for q in R[j, ::5]))
