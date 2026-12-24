# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Nothing of our station shell may stand in the halls of parts/cais_platforms: rays up through the concourse and west through the hall's window, against part.glb.
uv run -q --with numpy python parts/cais_do_sodre/lid.check.py"""
import pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from glbfloor import tris
X = np.concatenate([t for m, t in tris(str(HERE / 'part.glb'), lambda m: True)]).astype(float); X = X[(X[..., 0].max(1) > -800) & (X[..., 0].min(1) < -650) & (X[..., 1].max(1) > -720) & (X[..., 1].min(1) < -630)]
A, E, G = X[:, 0], X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; W = lambda s, t, z: np.array((-757 - .9425 * s + .334 * t, -662 + .334 * s + .9425 * t, z)); F = lambda o, y, z: np.array((-667.5 + .901 * o - .43383 * y, -692.2 + .43383 * o + .901 * y, z))
def hits(o, d):
    p = np.cross(d, G); det = (E * p).sum(1); ok = np.abs(det) > 1e-12; i = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - A; u = (s * p).sum(1) * i; q = np.cross(s, E); v = (q @ d) * i; t = (G * q).sum(1) * i; m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .01); return np.sort(t[m])
bad = 0
for s in range(-60, -14, 6):
    for t in (-22, -16, -10, -7):
        h = hits(W(s, t, -4.7), np.array((0, 0, 1.))); h = h[h < 6.7]
        if len(h): bad += 1; print('over the concourse at s, t', s, t, 'z', (h - 4.7).round(2)[:3])
for y in (-6.5, -3, .4, 3, 6.5):
    for z in [z for z in (-.4, .8, 1.6, 2.4, 2.6) if z < 3.2 - 16.56 + (16.56 ** 2 - y * y) ** .5]:      # below the window's arch (HEAD in pf_vest.py)
        h = hits(F(-20.3, y, z), np.array((-.901, -.43383, 0))); h = h[h < 1.2]; bad += len(h) > 0; len(h) and print('before the window at y, z', y, z, h.round(2)[:2])
print('in the way:', bad)
