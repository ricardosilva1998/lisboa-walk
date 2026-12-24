# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cloth, hair and feathers for the distance fields."""
import numpy as np
from people import sdf
tube, ell, unit, spline, smooth = sdf.tube, sdf.ell, sdf.unit, sdf.spline, sdf.smooth
A = lambda *p: np.array(p, float)

def cloth(F, rows, th=.022, folds=7, amp=.05, width=.055, seed=0, start=.35, sway=.04, hem=.012, flip=1, k=.012, n=14, lines=None, edge=.35, ripple=0., crush=0., creases=14):
    """A sheet through rows of guide points (rows[0] = where the cloth is held, rows[-1] = its lower hem). Folds are born between the top and `start`, each at its own height, and widen on the way down;
    lines = explicit [(v at the top, v at the hem, height, width, u where it is born)] instead of `folds` random ones. flip = -1 puts the fold ridges on the other side. ripple waves the hem; crush = height of short slanting creases all over it."""
    g = np.asarray(rows, float); g = np.stack([spline(g[:, j], n) for j in range(g.shape[1])], 1); g = np.stack([spline(r, n) for r in g]); m, l = g.shape[:2]; u, v = np.linspace(0, 1, m)[:, None], np.linspace(0, 1, l)[None]; r = np.random.default_rng(seed)
    if lines is None: c = (np.arange(folds) + .5 + r.uniform(-.28, .28, folds)) / folds; lines = [(q, np.clip(q + r.normal(0, .035), .02, .98), amp * r.uniform(.55, 1.25), width * r.uniform(.7, 1.35), r.uniform(0, start)) for q in c]
    h = np.zeros((m, l))
    for a, b, H, w, u0 in lines:
        c = a + (b - a) * u + sway * np.sin(2.6 * u * r.uniform(.6, 1.4) + r.uniform(0, 6.3)) * u; W = w * (.55 + .75 * u); s = smooth(u0, u0 + .4, u); q = (v - c) / W; q = np.where(q > 0, q * 1.35, q * .85); h += H * s * (np.exp(-q * q) - .42 * np.exp(-((np.abs(q) - 1.9) / .8) ** 2))      # a ridge steeper on one side with a trough beside it
    if ripple: h += ripple * smooth(.45, 1, u) * np.sin(2 * np.pi * (v * r.uniform(2.4, 3.4) + r.random()) + 2 * np.sin(5 * v))
    if crush:
        q = np.random.default_rng(seed + 100)      # its own dice: the folds of the other cloths stay as they are
        for _ in range(creases): a = q.normal(0, .7); du_, dv_ = u - q.uniform(.12, .95), v - q.uniform(.04, .96); x = du_ * np.cos(a) + dv_ * np.sin(a); y = dv_ * np.cos(a) - du_ * np.sin(a) + .25 * x * x * q.choice((-1, 1)); w = q.uniform(.030, .060); y = np.where(y > 0, y * 1.5, y * .8) / w; h += crush * q.uniform(.5, 1.2) * np.exp(-(x / q.uniform(.15, .32)) ** 2) * (np.exp(-y * y) - .5 * np.exp(-((np.abs(y) - 1.8) / .8) ** 2)) * smooth(0, .12, u)
    du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1); nr = np.cross(dv, du); nr /= np.linalg.norm(nr, axis=2, keepdims=True) + 1e-9; nr *= flip; p = g + nr * h[..., None]
    du, dv = np.gradient(p, axis=0), np.gradient(p, axis=1); nn = np.cross(dv, du); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9; t = th * (1 - edge * smooth(.9, 1, np.abs(2 * v - 1))) + hem * smooth(.965, .985, u) * np.ones_like(v); a, b = p + nn * t[..., None], p - nn * t[..., None]
    V = np.vstack([a.reshape(-1, 3), b.reshape(-1, 3)]); i = np.arange(m * l).reshape(m, l); N = m * l; q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); f = [q[:, [0, 1, 2]], q[:, [0, 2, 3]], q[:, [2, 1, 0]] + N, q[:, [3, 2, 0]] + N]
    ring = np.r_[i[0, :], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:-1]]; nx = np.roll(ring, -1); f += [np.stack([nx, ring, ring + N], 1), np.stack([nx, ring + N, nx + N], 1)]; F.solid(V, np.vstack(f), k, band=.045); return p

def curls(F, pts, r, seed, turns=1.6, thick=.36, k=.006, out=None):
    """Snail curls (wigs, hair): one coil at every point, its axis pointing outwards."""
    R = np.random.default_rng(seed)
    for i, p in enumerate(np.asarray(pts, float)):
        ax = unit((out[i] if out is not None else R.normal(size=3)) + R.normal(0, .25, 3)); a = unit(np.cross(ax, R.normal(size=3))); b = np.cross(ax, a); q = r * R.uniform(.75, 1.2); t = np.linspace(0, turns * 2 * np.pi, 13); s = np.linspace(1, .22, 13)
        F.add(tube(p + (a * np.cos(t)[:, None] + b * np.sin(t)[:, None]) * (q * s)[:, None] + ax * (np.linspace(-.3, .5, 13) * q)[:, None], q * thick * np.linspace(.75, 1, 13), None, None, 2), k)

def feather(F, line, w, n, seed=0, k=.012, barbs=26, t=.3):
    """Ostrich feather or wing quill: a flat curling blade with a shaft and slanting barbs."""
    s = np.linspace(0, 1, len(line)); W = w * np.interp(s, [0, .12, .6, .92, 1], [.35, .8, 1, .8, .25]); F.add(tube(line, W, W * t, n, info=True), k, disp=lambda X, Y, Z, U: w * (.045 * np.sin(U[0] * barbs * 5 * np.pi - np.abs(np.sin(U[1])) * 5 + seed) + .11 * np.sin(U[0] * barbs * 1.3 + 2 * U[1] + seed)) * np.minimum(np.abs(np.sin(U[1])) * 2, 1)); F.add(tube(line, w * .10, w * .10, n), .006)

def quill(F, a, b, w, n, bend=0., t=.018, k=.006, barbs=9.):
    """One broad wing feather from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); sd = unit(np.cross(d, n)); q = np.linspace(0, 1, 6); p = a + d * q[:, None] + sd * (bend * L * np.sin(np.pi * q / 2) ** 2)[:, None]
    F.add(tube(p, w * np.interp(q, [0, .25, .75, .93, 1], [.8, 1, 1, .8, .4]), t, n, 3, info=True), k, disp=lambda X, Y, Z, U: .0025 * np.sin(U[0] / L * barbs * 4 * np.pi - np.abs(np.sin(U[1])) * 5)); F.add(tube(p, .009, .011 + t * .9, n, 3), .005)

def skirt(F, rings, a0=0., folds=16, amp=.05, width=.030, seed=0, rise=None, **kw):
    """Cloth all the way round a body: rings = [(centre, half width x, half width y)] from the belt down; a0 = angle where its ends overlap; rise = (angle, height): the hem is drawn up there."""
    t = np.linspace(0, 2 * np.pi * 1.03, 12) + a0; rows = [np.asarray(c, float) + np.stack([rx * np.sin(t), -ry * np.cos(t), 0 * t], 1) for c, rx, ry in rings]
    if rise:
        for i, r in enumerate(rows): up = (i / (len(rows) - 1)) ** 1.5 * np.clip(np.cos(t - rise[0]), 0, 1) ** 1.5; c = np.asarray(rings[i][0], float); r[:, :2] = c[:2] + (r[:, :2] - c[:2]) * (1 - .30 * up)[:, None]; r[:, 2] += rise[1] * up
    return cloth(F, rows, folds=folds, amp=amp, width=width, seed=seed, flip=-1, n=10, **kw)
def wrap(F, rows, off=.02, **kw):
    """Cloth laid on what is there: the guide points are pulled to the surface first; a point given with a 4th number keeps that distance instead."""
    out = []
    for r in rows: q = np.array([p[:3] for p in r], float); o = [p[3] if len(p) > 3 else off for p in r]; h = F.hug(q, 0., None); g = F.grad(h); near = np.linalg.norm(h - q, axis=1) < .16; out.append(np.where(near[:, None], h + g * np.array(o)[:, None], q))
    return cloth(F, out, **kw)

def wing(F, root, wrist, tip, nrm, w=.10, trail=(0, 0, -1), n=(8, 7), k=.006, seed=0, fan=.20):
    """Bird wing: arm from root to wrist, long feathers fanning from the wrist to the tip, shorter ones along the arm hanging towards trail, and rows of coverts over them. nrm = outer side."""
    r = np.random.default_rng(seed); root, wrist, tip = (np.asarray(p, float) for p in (root, wrist, tip)); nr = unit(nrm); tr = unit(np.asarray(trail, float)); L = np.linalg.norm(tip - wrist); d = unit(tip - wrist)
    for i in range(n[0]): f = i / (n[0] - 1); u = unit(d + tr * f * fan); a = wrist + (root - wrist) * f * .55; quill(F, a - nr * (.030 - .008 * (i % 2)), a + u * L * (1 - .42 * f ** 1.2) + nr * r.normal(0, .008), w * 1.45, nr, bend=-.05, t=.016, k=k)
    for i in range(n[1]): f = (i + 1) / n[1]; a = wrist + (root - wrist) * f; quill(F, a - nr * (.030 - .008 * (i % 2)), a + unit(tr * (.35 + .5 * f) + d * (1.1 - f)) * L * (.66 - .16 * f), w * 1.35, nr, t=.016, k=k)
    for lay, (ln, m) in enumerate(((.46, 8), (.29, 9), (.17, 10))):
        for i in range(m): f = i / (m - 1); a = wrist + (root - wrist) * f + nr * (.004 + .018 * lay); u = unit(d * (1.05 - f) ** .8 + tr * (.10 + .8 * f)); quill(F, a, a + u * L * ln * (1 - .2 * f), w * (.95 - .12 * lay), nr, t=.014, k=k, barbs=4)
    F.add(tube([root, (root + wrist) / 2 + d * .04, wrist + d * .02], [w * .8, w * .75, w * .55], [.06, .055, .045], nr), .02)
