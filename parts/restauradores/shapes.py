# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes on top of the Carmo kit: carved bands, shafts and patches whose heights come from the sheet of paint.py, stepped buttresses, twisted cones.
A front is drawn as o = out of the wall, y = to the right seen from the street, z = up."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import place      # ours, before other parts' folders join: theirs have a place.py too, and Carmo's rewrites its data when it is loaded
[sys.path.insert(1, str(HERE.parent / p)) for p in ('buildings', 'carmo')]
from kit import FAR, L, Mesh, box, run, prism, tube, lathe, ball, strip, inset, slab, pane, sweep, ogive, loft          # noqa: F401
import paint
A = None
def height(u, v):
    """Carving height at sheet position (metres), the sheet repeats along u."""
    global A
    if A is None: A = paint.carving()
    return A[np.clip((np.asarray(v) / paint.PX).astype(int), 0, 1023), (np.asarray(u) / paint.PX).astype(int) % 2048]
def resample(path, step):
    p = np.asarray(path, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(1, round(s[-1] / step)); q = np.linspace(0, s[-1], n + 1); return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], q
def outward(p):
    """Direction away from the opening for a line that runs counterclockwise round it."""
    e = np.gradient(np.asarray(p, float), axis=0); e /= np.hypot(*e.T)[:, None] + 1e-9; return np.c_[e[:, 1], -e[:, 0]]
def off(path, r): p = np.asarray(path, float); return p + outward(p) * r
def grid(m, P, uv, n, k, mat='carved', tint=(1, 1, 1), keep=None):
    f = [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(n - 1) for j in range(k - 1)]
    if keep is not None: f = [q for q in f if keep[q].max() > .004]
    m.add(P, f, mat, True, tint, uv=uv)
def band(m, path, r0, r1, o, row, amp=1., nc=12, step=.03, tint=(1, 1, 1), shift=0., clip=None):
    """Carved strip that follows a line, from r0 to r1 outside it."""
    if FAR: nc, step = 1, .45
    y0, h = paint.ROW[row]; p, s = resample(path, step); q = outward(p); t = np.linspace(0, 1, nc + 1); u = s + shift; V = y0 + h * np.clip(t, .004, .996); U, VV = np.meshgrid(u, V, indexing='ij'); Z = height(U, VV) * amp
    R = r0 + (r1 - r0) * t; Y = p[:, :1] + q[:, :1] * R; X = p[:, 1:] + q[:, 1:] * R
    if clip: Y = clip(Y, X)
    grid(m, [(o + a, b, c) for a, b, c in zip(Z.ravel(), Y.ravel(), X.ravel())], [(a / paint.W, b / paint.H) for a, b in zip(U.ravel(), VV.ravel())], len(s), nc + 1, tint=tint)
def shaft(m, o, y, z0, z1, r, row='twist', amp=1., n=14, step=.035, tint=(1, 1, 1)):
    """Round carved column."""
    if FAR: return tube(m, [(o, y, z0), (o, y, z1)], r, 'dressed', 5, tint=tint)
    v0, h = paint.ROW[row]; k = max(1, round(math.tau * r / h)); zs = np.linspace(z0, z1, max(2, round((z1 - z0) / step))); P, uv = [], []
    for z in zs:
        for i in range(n + 1):
            w = i / n; v = v0 + h * min(max((w * k) % 1 if i < n else 1, .004), .996); a = -math.pi + w * math.tau; q = r + float(height(z - z0, v)) * amp; P.append((o + q * math.cos(a), y + q * math.sin(a), z)); uv.append(((z - z0) / paint.W, v / paint.H))
    m.add(P, [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(len(zs) - 1) for j in range(n)], 'carved', True, tint, uv=uv)
def rope(m, pts, r, n=7, tint=(1, 1, 1), up=None):
    """Twisted cord along 3D points; the strands are in the picture."""
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = max(2, min(400, round(s[-1] / L(.25, 1.2)))) if len(p) == 2 else len(p)
    if len(p) == 2: q = np.linspace(0, 1, k)[:, None]; p = p[0] + (p[1] - p[0]) * q; s = s[-1] * q[:, 0]
    if FAR: return tube(m, p, r, 'dressed', 4, tint=tint)
    a = Mesh(); tube(a, p, r, 'carved', n, tint=tint, up=up); v0, h = paint.ROW['rope']; w = max(1, round(math.tau * r / h)); f = a.f; P, uv, F = [], [], []
    for i in range(k):
        for j in range(n + 1): P.append(a.v[i * n + j % n]); x = (j / n * w) % 1 if j < n else 1; uv.append((s[i] / (r * 14) * .124 * 4 / paint.W, (v0 + h * min(max(x, .01), .99)) / paint.H))
    F = [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(k - 1) for j in range(n)]; m.add(P, F, 'carved', True, tint, uv=uv)
def patch(m, name, y, z, size, o, rot=0., n=16, amp=1., tint=(1, 1, 1), lean=0., mirror=False):
    """One ornament of the sheet, centre (y, z); empty parts are left out. lean tilts its top away from the wall."""
    if FAR: n = 3
    u0, v0, s = paint.MOTIF[name]; v0 += paint.ROW['motifs'][0]; t = np.linspace(0, 1, n + 1); U, V = np.meshgrid(u0 + s * t, v0 + s * t, indexing='ij'); H = np.maximum.reduce([height(U + a, V + b) for a in (0, s / n / 2) for b in (0, s / n / 2)]) * size / s * amp
    c, k = math.cos(rot), math.sin(rot); g = -1 if mirror else 1; P, uv = [], []
    for a, b, h, uu, vv in zip(U.ravel(), V.ravel(), H.ravel(), U.ravel(), V.ravel()):
        a, b = (a - u0) / s - .5, (b - v0) / s - .5; Y, Z = (g * a * c - b * k) * size, (g * a * k + b * c) * size; P.append((o + h + lean * (b + .5) * size, y + Y, z + Z)); uv.append((uu / paint.W, vv / paint.H))
    f = [[i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1][::g] for i in range(n) for j in range(n)]; keep = H.ravel(); m.add(P, [q for q in f if keep[q].max() > .004], 'carved', True, tint, uv=uv)
def levels(m, y, prof, c=.18, mat='dressed', tint=(1, 1, 1), o=0.):
    """Upright block against the wall with bevelled corners: prof = [(z, width, depth)...] from bottom to top."""
    P = []
    for z, w, d in prof: a = min(c, w * .3, d * .6); P += [(o - .02, y - w / 2, z), (o + d - a, y - w / 2, z), (o + d, y - w / 2 + a, z), (o + d, y + w / 2 - a, z), (o + d - a, y + w / 2, z), (o - .02, y + w / 2, z)]
    n = len(prof); m.add(P, [[i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j] for i in range(n - 1) for j in range(5)], mat, tint=tint); m.add(P[-6:], [list(range(6))], mat, tint=tint); m.add(P[:6], [list(range(6))[::-1]], mat, tint=tint)
def cone(m, o, y, z0, z1, r, turns=2.5, n=12, k=26, mat='dressed', tint=(1, 1, 1)):
    """Twisted spike."""
    n, k = L(n, 5), L(k, 2); P = [(o + q * math.cos(a), y + q * math.sin(a), z0 + (z1 - z0) * t) for t in np.linspace(0, 1, k) for a in np.arange(n) * math.tau / n for q in [r * (1 - t * .97) * (1 + L(.11, 0) * math.cos(2 * a + t * turns * math.tau * 1.2))]]
    m.add(P, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)], mat, True, tint)
def spin(m, o, y, prof, mat='dressed', n=12, tint=(1, 1, 1)):
    """Turned piece with crisp edges: the profile is cut wherever it bends by more than 30 degrees."""
    if FAR: return lathe(m, prof, (o, y, 0), mat, 5, tint)
    p = np.asarray(prof, float); w = np.unwrap(np.arctan2(*np.diff(p, axis=0).T[::-1])); i0 = 0
    for i in range(1, len(p)):
        if i == len(p) - 1 or abs(w[i] - w[i - 1]) > .52: lathe(m, p[i0:i + 1], (o, y, 0), mat, n, tint); i0 = i
def tudor(c, w, z0, zs, za, n=8, g=0., k=.48):
    """Low pointed opening, counterclockwise from the lower right corner; g widens it. ogive() cannot be lower than half its width."""
    a, h = w / 2 + g, za - zs + g; t = np.linspace(0, math.pi / 2, n + 1); y, z = a * np.cos(t), zs + h * ((1 - k) * np.sin(t) + k * t * 2 / math.pi)
    return [(c + a, z0)] + [(c + p, q) for p, q in zip(y, z)] + [(c - p, q) for p, q in zip(y[-2::-1], z[-2::-1])] + [(c - a, z0)]
def circle(y, z, r, n=16, a0=0., a1=math.tau): return [(y + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(a0, a1, L(n, max(5, n // 3)) + 1)]
def bar(m, pts, r, mat, o, n=5): tube(m, [(o, *p) for p in pts], r, mat, L(n, 3), up=(1, 0, 0))
