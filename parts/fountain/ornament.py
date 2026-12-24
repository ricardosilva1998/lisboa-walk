# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cast ornament of the central bronze, as height functions shared by the mesh (arch.py) and the normal map (tex.py)."""
import numpy as np
from geo import fbm
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# heights in metres. x runs -1..1 across one face of an octagon (or one turn of a round part), y 0..1 up the band
_fol = []
def foliage(x, y, sc=1.):
    """Busy stems-and-leaves relief 0..1, mirrored about x = 0."""
    if not _fol: n = fbm(512, 512, 2.3, 81, lo=5); _fol.append(np.clip(1 - np.abs(n) / 1.1, 0, 1) ** 2 * ss(-.6, .4, fbm(512, 512, 2., 82, lo=3)))
    return _fol[0][(y * 140 * sc).astype(int) % 512, (np.abs(x) * 140 * sc).astype(int) % 512]
cell = lambda x, n: (lambda c: (c - np.floor(c)) * 2 - 1)((x + 1) / 2 * n)
def o_scrolls(x, y, n=2, wd=.07):
    c = (x + 1) / 2 * n; k = np.floor(c); cx = (c - k) * 2 - 1; cy = (y * 2 - 1) * np.where(k % 2 == 0, 1, -1) * .85; rho, phi = np.hypot(cx, cy) + 1e-6, np.arctan2(cy, cx); best = rho * 0 + 9
    for m in range(3): best = np.minimum(best, np.abs(rho - .85 * np.exp(-.28 * (phi + np.pi + 2 * np.pi * m))))
    return .008 * np.maximum(np.exp(-(best / wd) ** 2) * (rho < .95), .75 * foliage(cx * .5, cy * .5 + .5, 1.2)) * ss(0, .08, y) * ss(1, .92, y)
def o_leaves(x, y, n):
    cx = cell(x, n); wd = np.sin(np.pi * np.clip(y, 0, 1) ** .8) ** .7 * .95 + 1e-3; q = np.clip(np.abs(cx) / wd, 0, 1)
    return np.where(q < 1, .010 * np.sqrt(1 - q * q) * (.75 + .25 * np.cos(q * 9)) * (.4 + .6 * y) - .003 * np.exp(-(cx / .07) ** 2), 0)
def o_eggs(x, y, n): cx, cy = cell(x, n), y * 2 - 1; return .007 * np.sqrt(np.clip(1 - (cx / .62) ** 2 - (cy / .85) ** 2, 0, 1)) + .004 * np.exp(-((np.abs(cx) - 1) / .12) ** 2) * (1 - y)
def o_flutes(x, y, n): return -.006 * np.sqrt(np.clip(1 - (cell(x, n) / .75) ** 2, 0, 1)) * ss(0, .1, y) * ss(1, .9, y)
def o_under(x, y):
    """Underside of the big bowl: a rib at each corner, a framed panel, scrolls either side of a palmette."""
    rib = .018 * ss(.86, .95, np.abs(x)); e = np.minimum(.86 - np.abs(x), np.minimum(y, 1 - y) * 2.2); m = np.abs(x) * 2 - .9; rho, phi = np.hypot(x, (y - .12) * 1.6), np.arctan2(x, (y - .12) * 1.6)
    palm = np.sqrt(np.clip(1 - (rho / .42) ** 2, 0, 1)) * (.5 + .5 * np.abs(np.cos(phi * 4.5))) * (np.abs(phi) < 1.5)
    return rib + .004 * ss(.03, .07, e) * ss(.16, .1, e) + np.where(e > .16, np.maximum(o_scrolls(m, y, 1) * 1.9, .017 * palm) - .004, 0)
def oval(x, y, n=7):
    c = (x + 1) / 2 * n; cx, cy = (c - np.floor(c)) * 2 - 1, y * 2 - 1; return 1 - (cx / .84) ** 2 - (cy / .86) ** 2, cx, cy
def o_band(x, y):
    """The sloping band under the big bowl's lip: large ovals close together, sunk, each with an open shell standing in it, leaf sprays between them and a bead along both edges (111, 231)."""
    ov, cx, cy = oval(x, y); rho, phi = np.hypot(cx * 1.05, cy + .75), np.arctan2(cx, cy + .75)
    shell = np.sqrt(np.clip(1 - (rho / 1.45) ** 2, 0, 1)) * (.25 + .75 * np.abs(np.cos(phi * 4.2))) * (np.abs(phi) < 1.1); spray = foliage(np.abs(cx) * .5, y, 1.1) * ss(.0, -.35, ov)
    return np.where(ov > 0, -.022 * ss(0, .25, ov) + .017 * shell, .005 * np.exp(-((ov + .1) / .09) ** 2) + .006 * spray) + .006 * ss(.10, .04, np.minimum(y, 1 - y))
def o_scales(u, y, n=56, rows=4):
    """Small overlapping leaves cast all over the big bowl's lip (111); u is one turn, each leaf about 6 cm."""
    r = y * rows; h = 0 * (u + y)
    for k in (0, 1):      # this row and the tips of the one above it
        j = np.floor(r) + k; c = u * n * 4 + .5 * (j % 2); cx = (c - np.floor(c)) * 2 - 1; t = np.clip((j + 1 - r) / 1.6, 0, 1); w = np.sqrt(np.clip(1 - t ** 2.2, 1e-4, 1)); q = np.abs(cx) / w
        h = np.where(q < 1, .007 * np.sqrt(np.clip(1 - q * q, 0, 1)) * (.35 + .65 * t) + .0012 * np.cos(q * 8) - .0015 * np.exp(-(cx / .12) ** 2) + .002 * t, h)
    return h
def o_palms(x, y, n):
    """Open shells in round frames, side by side, leaf sprays between them: the lower body of the upper bowl (1292, 171)."""
    cx, cy = cell(x, n), y * 2 - 1; ov = 1 - (cx / .9) ** 2 - (cy / .95) ** 2; rho, phi = np.hypot(cx, cy + .9), np.arctan2(cx, cy + .9); shell = np.sqrt(np.clip(1 - (rho / 1.45) ** 2, 0, 1)) * (.25 + .75 * np.abs(np.cos(phi * 4.5))) * (np.abs(phi) < 1.2)
    return np.where(ov > 0, -.010 * ss(0, .25, ov) + .014 * shell, .006 * np.exp(-((ov + .08) / .1) ** 2) + .005 * foliage(np.abs(cx) * .5, y, 1.2))
def o_ribs(u, y, n=64):
    """Fine ribs of the upper bowl, swept sideways like those of a shell (231)."""
    return .012 * np.abs(np.cos(np.pi * n * (u + .035 * y * y))) ** .7 * ss(0, .06, y) * ss(1, .94, y)
def o_pier(u, y, tall):
    """One face of the squarish pier: a fluted pilaster at each side, a sunk panel with foliage between them."""
    e = (u * 4 % 1 - .5) * 90; x = np.tan(np.radians(e)) / .668; f = np.abs(x) < 1; pil = ss(.60, .64, np.abs(x)); q = np.minimum(.6 - np.abs(x), np.minimum(y, 1 - y) * tall)
    return np.where(f, .010 * pil - .008 * ss(.05, 0, np.abs(np.abs(x) - .81)) * ss(.03, .06, np.minimum(y, 1 - y)) * pil + np.where(q > .06, -.006 + .009 * foliage(np.clip(x, -1, 1), y * tall, .8), .004 * ss(0, .03, q)), 0)
# (part, lowest z, highest z, ornament(face x, turn 0..1, y), also modelled in the mesh): heights above the paving, see arch.py
ORN = [('shaft', 1.42, 2.46, lambda x, u, y: o_pier(u, y, 3.), 0), ('shaft', 2.545, 2.615, lambda x, u, y: o_eggs(u * 2 - 1, y, 48), 0), ('shaft', 2.70, 2.80, lambda x, u, y: o_leaves(u * 2 - 1, y, 40) * .6, 0),
       ('shaft', 3.07, 3.27, lambda x, u, y: o_scrolls(x, y, 2, .13) * 2.2, 0), ('bowl', 3.33, 3.43, lambda x, u, y: o_eggs(x, y, 6), 0), ('bowl', 3.475, 3.572, lambda x, u, y: o_under(x, y), 1), ('bowl', 3.602, 3.704, lambda x, u, y: o_band(x, y), 0),
       ('bowl', 3.735, 3.905, lambda x, u, y: o_scales(u, y), 0),
       ('upper', 4.62, 5.60, lambda x, u, y: o_leaves(u * 2 - 1, (y * 3) % 1, 6) * .8, 0), ('upper', 6.02, 6.20, lambda x, u, y: o_palms(u * 2 - 1, y, 14), 0),
       ('upper', 6.218, 6.345, lambda x, u, y: o_ribs(u, y), 0), ('upper', 6.376, 6.450, lambda x, u, y: o_eggs(u * 2 - 1, y, 64), 0), ('finial', 7.06, 7.33, lambda x, u, y: o_leaves(u * 2 - 1, 1 - y, 12), 0)]

def height(name, U, z, outer, face, mesh=False):
    """Ornament height in metres for part `name` on a grid: U (1, w) turns, z (n, 1) heights, outer / face (n, 1) flags (outside of the profile, octagonal)."""
    a = (2 * np.pi * U + np.pi / 8) % (np.pi / 4) - np.pi / 8; xf = np.tan(a) / np.tan(np.pi / 8); h = np.zeros((len(z), U.shape[1]), 'f4')
    for part, z0, z1, fn, geom in ORN:
        m = (outer & (z >= z0) & (z < z1))[:, 0]
        if part == name and m.any() and (geom or not mesh): h[m] = fn(xf if face[m].all() else U * 2 - 1, U, (z[m] - z0) / (z1 - z0))
    return h
