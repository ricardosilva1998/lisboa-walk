# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""South side of the Marquês de Pombal monument in pale limestone: the woman "Lisbon" on her slab, the carved ship's bow, the sea god with his horses (west), the ruin of the earthquake (east).
woman(h), hull(h), gods(h), ruin(h) -> Field, h = cell in metres. Frame: axis of the column 0, 0; x east, y north, z true height. Points read from photos 697, 866, 862 with measure/cams_south.json (the ship's front is about 60 pixels a metre in 697).
Start python with MallocLargeCache=0, see py."""
import contextlib, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent.parent / 'king_jose')]; sys.dont_write_bytecode = True
from horse import *
from people import person
from cloth import cloth, curls
from groups import march, waves, eyes, tress, small_hand
smooth = sdf.smooth; X, Z = A(1, 0, 0), A(0, 0, 1); f4 = np.float32
FACE = dict(nose=.9, big=1.06, bridge=.05, jaww=1.06, bone=.002, socket=.004, brow=.004, fold=.001, chin=.003, cord=.003); STRONG = (('upper', 1.20), ('fore', 1.18), ('thigh', 1.10), ('shin', 1.15), ('chest', 1.12), ('spine', 1.12))
sq = lambda f, u: (np.asarray(f, float) - np.asarray(u, float) * np.dot(f, u) / np.dot(u, u), np.asarray(u, float))      # front at right angles to up
CALM = dict(nose=.75, big=1.02, bridge=.03, jaww=1.02, socket=.002, brow=.002, chin=.002)

# ---- tools
@contextlib.contextmanager
def part(F, lo, hi):
    """An empty window of F, joined to it at the end: a figure costs the memory of its own box only and its cloth meets nothing but the figure."""
    G, sl = window(F, lo, hi); yield G; F.d[sl] = np.minimum(F.d[sl], G.d)
def window(F, lo, hi):
    """(empty field, its place in F.d) for one box of F."""
    a = np.clip(((np.asarray(lo, float) - F.lo) / F.h).astype(int), 0, F.n - 2); b = np.clip(((np.asarray(hi, float) - F.lo) / F.h).astype(int) + 1, a + 2, F.n); sl = tuple(slice(i, j) for i, j in zip(a, b)); G = object.__new__(Boxed); G.h, G.lo, G.n, G.ax, G.d = F.h, F.lo + a * F.h, b - a, [g[s] for g, s in zip(F.ax, sl)], np.full(b - a, 1, f4); return G, sl
class Boxed(Field):
    """Field that works a closed mesh out in the box round it only."""
    def solid(s, v, f, k=.01, band=.05): v = np.asarray(v, float); G, sl = window(s, v.min(0) - .08, v.max(0) + .08); Field.solid(G, v, f, 1e-4, band); d = s.d[sl]; h = np.maximum(f4(k) - np.abs(d - G.d), 0); s.d[sl] = np.minimum(d, G.d) - h * h / f4(4 * k); return s
def sheets(F, prim, k, n=60, **kw):
    """F.add for large shapes, n layers of cells at a time: the same result in a fraction of the memory."""
    for i in range(0, F.n[1], n): G = object.__new__(Field); s = slice(i, min(i + n, F.n[1])); G.h, G.lo, G.n, G.ax, G.d = F.h, F.lo + A(0, i * F.h, 0), np.array([F.n[0], s.stop - i, F.n[2]]), [F.ax[0], F.ax[1][s], F.ax[2]], F.d[:, s]; G.add(prim, k, **kw)
def solid(c, half, R=None, edge=.02, taper=(0, 0)):
    """Block with rounded edges, half sizes along the columns of R; taper = how much narrower it gets per metre along its third axis (first, second axis)."""
    R = np.eye(3) if R is None else np.asarray(R, float); c, r = A(*c), A(*half); e = (np.abs(R) * (r + .02)).sum(1) + abs(max(taper, key=abs)) * r[2]
    def fn(X_, Y, Z_):
        x, y, z = X_ - f4(c[0]), Y - f4(c[1]), Z_ - f4(c[2]); q = [x * f4(R[0, i]) + y * f4(R[1, i]) + z * f4(R[2, i]) for i in range(3)]; d = [np.abs(q[0]) - f4(r[0]) + q[2] * f4(taper[0]) + f4(edge), np.abs(q[1]) - f4(r[1]) + q[2] * f4(taper[1]) + f4(edge), np.abs(q[2]) - f4(r[2] - edge)]
        return np.minimum(np.maximum(np.maximum(d[0], d[1]), d[2]), 0) + np.sqrt(sum(np.maximum(i, 0) ** 2 for i in d)) - f4(edge)
    return c - e, c + e, fn
def rough(F, lo, hi, amp, f0=14., f1=70., seed=0):
    """Pitted, worn skin on everything inside the box."""
    a = np.clip(((A(*lo) - F.lo) / F.h).astype(int), 0, F.n - 1); b = np.clip(((A(*hi) - F.lo) / F.h).astype(int), a + 1, F.n); g = np.random.default_rng(seed); W = [(unit(g.normal(size=3)) * f0 * (f1 / f0) ** (i / 23), g.uniform(0, 6.3)) for i in range(24)]
    for i in range(a[0], b[0]):
        d = F.d[i, a[1]:b[1], a[2]:b[2]]; near = np.abs(d) < .12
        if near.any(): j, l = np.nonzero(near); p = np.stack([np.full(len(j), F.ax[0][i]), F.ax[1][a[1] + j], F.ax[2][a[2] + l]], 1); d[near] += f4(amp) * sum(np.sin(p @ q + o) * (f0 / np.linalg.norm(q)) ** .55 for q, o in W).astype(f4) * .32
def cut(seed, folds, amp, width, slant=.10, start=.3):
    """Carved folds for cloth(): slanting ridges, each with a sharp groove along its steep side; every second one forks on the way down."""
    r = np.random.default_rng(seed + 500); out = []; g = 1 / folds
    for i in range(folds):
        a = (i + .5 + r.uniform(-.25, .25)) * g; b = a + slant * r.uniform(.6, 1.3); H, w, u0 = amp * r.uniform(.7, 1.3), min(width, .30 * g) * r.uniform(.8, 1.3), r.uniform(-.3, start); out += [(a, b, H, w, u0), (a + w * 1.5, b + w * 1.7, -H * .75, w * .42, u0)]
        if i % 2: c = a + .55 * g; out += [(c, b + w * 2.6, H * .6, w * .6, r.uniform(.25, .5)), (c - w, b + w * 1.7, -H * .4, w * .35, .4)]
    return out
def tubecloth(F, line, R, off=.02, a0=0., n=16, m=7, hit=True, seed=0, slant=.10, crumple=None, **kw):
    """Cloth round a limb or a trunk, its folds from cut(). line = its middle from the upper edge to the hem, R = radius at each point (or (x, y) pairs along the two cross axes) where the cloth hangs if nothing is met; it lies off metres over what is there.
    crumple = (folds along the line, height, part of the line where they begin): sharp slanting folds across it, as where a sleeve is pushed up."""
    if crumple: m, n, kw['fine'] = max(m, int(crumple[0] * 7)), 26, 4
    p = spline(np.asarray(line, float), 6) if len(line) > 2 else np.linspace(*np.asarray(line, float), 7); s = np.linspace(0, 1, len(p)); R = np.array([np.broadcast_to(r, 2) for r in R], float); q = np.linspace(0, 1, m); C = np.stack([np.interp(q, s, p[:, i]) for i in range(3)], 1); W = np.stack([np.interp(q, np.linspace(0, 1, len(R)), R[:, i]) for i in range(2)], 1); D = np.gradient(C, axis=0); a = np.linspace(0, 2 * np.pi, n, endpoint=False) + a0; rows = []
    C_ = []; e1 = unit(np.cross((0, 1, 0), D[0])) if abs(unit(D[0])[1]) < .9 else X
    for c, w, d in zip(C, W, D):
        d = unit(d); e1 = unit(e1 - d * (e1 @ d)); e2 = np.cross(d, e1); v = np.outer(np.sin(a), e1) * w[0] + np.outer(np.cos(a), e2) * w[1]; g = c + v
        if hit: h = march(F, g + v * .25, -v); near = np.linalg.norm(h - c, axis=1) < np.linalg.norm(v, axis=1) * 1.25 - 1e-6; g = np.where(near[:, None], h + v / np.linalg.norm(v, axis=1)[:, None] * off, g)
        rows.append(np.linalg.norm(g - c, axis=1)); C_.append((c, v / np.linalg.norm(v, axis=1)[:, None]))
    r = np.array(rows)
    for _ in range(2): r = np.maximum(r, .25 * np.roll(r, 1, 1) + .5 * r + .25 * np.roll(r, -1, 1)); e = np.vstack([r[:1], r, r[-1:]]); r = np.maximum(r, .25 * e[:-2] + .5 * r + .25 * e[2:])      # cloth spans hollows
    if crumple:
        o = np.random.default_rng(seed + 9).uniform(0, 6.28, 4); t = np.linspace(0, 1, m)[:, None]; ph = np.pi * crumple[0] * (t + .02 * np.sin(9 * t + o[3])) + .75 * np.sin(a + o[0]) + .45 * np.sin(2 * a + o[1]); r = r + crumple[1] * smooth(crumple[2] - .1, crumple[2] + .1, t) * (1 - np.abs(np.sin(ph)) ** .8) * (.35 + .65 * np.clip(.5 + .8 * np.cos(a + o[2] + 2.2 * np.floor(ph / np.pi + .5)), 0, 1))
    g = np.stack([c + v * q[:, None] for (c, v), q in zip(C_, r)]); return cloth(F, np.concatenate([g, g[:, :1], g[:, :1] + (g[:, 1:2] - g[:, :1]) * .4], 1), seed=seed, flip=-1, n=kw.pop('fine', 14), lines=kw.pop('lines', None) or cut(seed, kw.pop('folds', 7), kw.pop('amp', .05), kw.pop('width', .05), slant, kw.pop('start', .35)), **{k: v for k, v in kw.items() if k not in ('folds', 'amp', 'width', 'start', 'crush', 'creases')})
def bundle(F, line, wide, tall, arc, pleats, deep, seed, twist=.5, out=X, **kw):
    """Crumpled cloth gathered at line[0] and blown open along line: its section is an arch (half width wide, height tall at each point, arc = its two end angles, 0 = up) in deep round pleats of unequal size that slant by twist and die or are born on the way, so that they cross."""
    r = np.random.default_rng(seed); p = np.asarray(line, float); d = np.gradient(p, axis=0); m = len(p); u = np.linspace(0, 1, m); e = np.cumsum(np.r_[0, r.uniform(.55, 1.5, pleats)]); e = e / e[-1]; q = np.linspace(0, 1, 6 * pleats + 1); j = np.clip(np.searchsorted(e, q, 'right') - 1, 0, pleats - 1); f = (q - e[j]) / (e[j + 1] - e[j]); H = np.stack([np.interp(u, [0, .5, 1], r.uniform(.45, 1.35, 3)) for _ in range(pleats)], 1); rows = []
    for i in range(m):
        t = unit(d[i]); e1 = unit(np.asarray(out, float) - t * (t @ np.asarray(out, float))); e2 = np.cross(t, e1); e2 = e2 * np.sign(e2[2] + 1e-9); a = arc[0] + (arc[1] - arc[0]) * q + twist * (u[i] - .3) * np.sin(np.pi * q); g = deep * np.interp(u[i], [0, .35, 1], [.5, .85, 1.]) * H[i, j] * (np.sin(np.pi * f) ** .55 - .60)
        rows.append(p[i] + np.outer(np.sin(a) * (wide[i] + g), e1) + np.outer(np.cos(a) * (tall[i] + g), e2))
    return cloth(F, rows, **{**dict(lines=[], th=.024, hem=.012, n=3, k=.012), **kw})
def stone(F, c, r, seed, R=None, k=.02): F.add(broken(c, r, seed), k)
def broken(c, r, seed):
    """Broken lump: a ball cut by many planes, some deep."""
    g = np.random.default_rng(seed); N = g.normal(size=(34, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; o = g.uniform(.70, .98, 34); c, r = A(*c), np.broadcast_to(r, 3)
    def fn(X_, Y, Z_):
        d = f4(-9)
        for n, q in zip((N / r).astype(f4), o): d = np.maximum(d, (X_ - f4(c[0])) * n[0] + (Y - f4(c[1])) * n[1] + (Z_ - f4(c[2])) * n[2] - f4(q))
        return d * f4(r.min()) + f4(.010) * np.sin(23 * X_ + 9 * Y + f4(seed)) * np.sin(19 * Z_ - 13 * Y)
    return c - r, c + r, fn
def man(F, hip, dirs, arms, legs, scale=1.95, face=FACE, fat=STRONG, big=1.18, k=.008, edit=None):
    """arms: {side: (wrist, elbow pole, hand direction, palm, curl, part of its swing that the shoulder follows: .4)}, legs: {side: (ankle, knee pole, toe direction)}; side 1 = his left. dirs: (front, up) of pelvis, spine, chest, neck, head.
    F gets the body without its arms; dress the trunk, then call limbs(F) and dress the arms."""
    d_, l_ = [sq(*u) for u in dirs], {d: (a, A(*p), A(*t)) for d, (a, p, t) in legs.items()}; side = unit(np.cross(d_[2][1], -np.asarray(d_[2][0]))) * -1; side = side if side @ np.cross(d_[2][0], d_[2][1]) > 0 else -side
    M, b, W = person('male', scale, hip, *d_, {d: dict(wrist=A(*hip) + unit(d_[2][1]) * .4 * scale + side * d * 1.4, pole=-A(*d_[2][1]), hand=side * d, palm=-unit(d_[2][1]), curl=(0, 0, 0), thumb=(.3, .3), girdle=.1) for d in arms}, l_, face, fat, big)
    a, c = (W(b.head_of('upper' + t)) for t in 'LR'); m, half = (a + c) / 2, np.linalg.norm(a - c) / 2 + .03; F.solid(*M[0], k); t = sum((g.reshape([-1 if i == j else 1 for j in range(3)]) - f4(m[i])) * f4(side[i]) for i, g in enumerate(F.ax)); u_ = unit(d_[2][1]); q = sum((g.reshape([-1 if i == j else 1 for j in range(3)]) - f4(m[i])) * f4(u_[i]) for i, g in enumerate(F.ax)); F.d = np.maximum(F.d, np.minimum(np.abs(t) - f4(half), q + f4(.28 * scale)))
    ar = {d: dict(wrist=w, pole=A(*p), hand=unit(h), palm=q, curl=c, thumb=(.5, .5), girdle=(g or [.4])[0]) for d, (w, p, h, q, c, *g) in arms.items()}; F.later, b, W = person('male', scale, hip, *d_, ar, l_, face, fat, big, edit); return b, W, lambda n: W(b.head_of(n))
def lines(F, b, W, brow=1., old=1.):
    """The carver's lines in a face: brow bars, both lids, a drilled pupil, the mouth, the furrow from the nose, folds on the forehead (old)."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))); R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float))); lip = b.lips[2] + .0055; ey = b.eye[1]
    on = lambda q, off=0.: march(F, [H(A(x, ey - .07, z)) for x, z in q], R @ A(0, 1, 0), off)
    for d in (1, -1):
        e = b.eyec[0] if b.eyec[0][0] * d > 0 else b.eyec[1]; T = lambda q, r, off=0., k=.006, **kw: F.add(tube(on([(d * x, z) for x, z in q], off), np.asarray(r) * s, None, None, 3), k, **kw); z = e[2]; x = abs(e[0])
        T([(x - .020, z + .0175), (x - .004, z + .0235), (x + .012, z + .0205), (x + .022, z + .010)], np.array([.0040, .0055, .0045, .0020]) * brow, .003, .012)
        T([(x - .017, z - .001), (x - .008, z + .0068), (x + .004, z + .0075), (x + .018, z - .002)], [.0014, .0021, .0021, .0014], .001, .003); T([(x - .015, z - .003), (x, z - .0082), (x + .016, z - .003)], [.0010, .0016, .0010], .001, .003); T([(x - .017, z + .0125), (x + .002, z + .0155), (x + .020, z + .006)], [.0012, .0022, .0012], 0, .005, sub=True)
        F.add(ell(on([(d * x, z - .0005)])[0], .0034 * s), .002, sub=True); T([(.017, lip + .030), (.025, lip + .014), (.031, lip - .006)], np.array([.0020, .0028, .0012]) * old, 0, .008, sub=True)
    F.add(tube(on([(-.024, lip - .001), (-.010, lip + .0015), (0, lip), (.010, lip + .0015), (.024, lip - .001)]), np.array([.0012, .0020, .0018, .0020, .0012]) * s, None, None, 3), .004, sub=True); F.add(tube(on([(-.014, lip - .0155), (0, lip - .0175), (.014, lip - .0155)]), np.array([.002, .0035, .002]) * s, None, None, 3), .010, sub=True)
    if old > 1: [F.add(tube(on([(-.030, z), (0, z + .003), (.028, z)]), np.array([.0008, .0018, .0008]) * s, None, None, 3), .006, sub=True) for z in (b.eye[2] + .036, b.eye[2] + .046)]
def hair(F, b, W, seed, fringe=1.05, sweep=.35, n=24, w=.0200):
    """Straight hair cut in flat, pointed locks that lie close and comb to one side; fringe = how far it comes down over the forehead (radians from the crown)."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))); R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); c = A(0, .088, .046); cap = A(.080, .099, .094) * b.big ** .5; g = np.random.default_rng(seed); F.add(ell(H(c), cap * s * .96, R), .012)
    for lay, m, t0, t1 in ((0, n, .30, 1.), (1, n - 4, .02, .76), (2, n // 2, 0, .45)):
        for i in range(m):
            a = (i + .5 * lay) / m * 2 * np.pi + g.uniform(-.09, .09); f = np.cos(a); end = np.interp(f, [-1, -.2, .25, .6, 1], [2.35, 2.15, 1.62, fringe + .10, fringe]) * g.uniform(.86, 1.10); u = np.linspace(0, 1, 9); th = end * (t0 + (t1 - t0) * u) + .02; q = a + sweep * (u - .5) * (1 + .5 * f) + g.normal(0, .05) * u
            o = np.stack([np.sin(th) * np.sin(q), -np.sin(th) * np.cos(q) + .22 * np.cos(th), np.cos(th)], 1); o /= np.linalg.norm(o, axis=1)[:, None]; F.add(tube([H(x) for x in c + o * cap * (1 + .030 * lay + .03 * np.sin(np.pi * u)[:, None])], w * s * np.interp(u, [0, .3, .7, 1], [.5, 1, .85, .10]) * g.uniform(.75, 1.2), .0085 * s * np.interp(u, [0, .5, 1], [.6, 1, .45]), (R @ o.T).T, 3), .003)
def limbs(F, k=.008):
    for v, f in F.later: F.solid(v, f, k)
def muscles(F, J, d, r=1., upper=True, k=.030):
    """What a sculptor stresses on a bare arm: shoulder cap, the two heads of the upper arm, the bundle over the elbow, tendons at the wrist, a vein."""
    s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); u, v = e - s, w - e; f = unit(unit(v) - unit(u) * (unit(u) @ unit(v)) + 1e-4 * A(0, 0, -1)); o = unit(np.cross(u, f)); m = (J('upperL') + J('upperR')) / 2; o = o if o @ (s - m) > 0 else -o; T = lambda q, w_, k=k: F.add(tube(q, np.asarray(w_) * r, None, None, 6), k)
    if upper: T([s - unit(u) * .05 + o * .02, s + u * .22 + o * .055, s + u * .50 + o * .040], [.085, .095, .025]); T([s + u * .28 + f * .035, s + u * .58 + f * .055, s + u * .92 + f * .030], [.04, .073, .025]); T([s + u * .22 - f * .040, s + u * .50 - f * .052, s + u * .88 - f * .030], [.045, .070, .028])
    T([s + u * .78 + o * .040, e + v * .10 + o * .052 + f * .015, e + v * .42 + o * .030, e + v * .70 + o * .012], [.022, .055, .042, .015]); T([e + v * .02 - o * .035 + f * .01, e + v * .28 - o * .036, e + v * .62 - o * .010], [.035, .050, .016]); T([e - unit(v) * .02 - f * .045, e + v * .06 - f * .040], [.030, .022], .02)
    T([e + v * .55 + o * .030, e + v * .80 + o * .034, w], [.010, .012, .008], .012)
def ridges(a, s, folds):
    """Height of carved folds at angle a, s = 0 at the top to 1 at the hem. folds: (angle at the top, at the hem, height, half width, where it is born); steep on one side, with a sharp groove beside it."""
    h = 0
    for a0, a1, H, w, s0 in folds: q = (np.mod(a - a0 - (a1 - a0) * s ** 1.3 + np.pi, 2 * np.pi) - np.pi) / (w * (.6 + .6 * s)); q = np.where(q > 0, q * 1.7, q * .8); h = h + H * smooth(s0, s0 + .35, s) * (np.exp(-q * q) - .55 * np.exp(-((q - 1.9) / .7) ** 2))
    return h
def column(F, prof, folds, k=.03, power=2.3):
    """Solid of cloth round an upright line: prof = (z, x, y, half width x, half width y) from the top down; folds as in ridges. Angle 0 is south, pi/2 east."""
    q = np.asarray(prof, float)[::-1]; zf = np.linspace(q[0, 0], q[-1, 0], 80); p = spline(q, 8); i = np.argsort(p[:, 0]); p = p[i]; lo, hi = A((q[:, 1] - q[:, 3]).min() - .2, (q[:, 2] - q[:, 4]).min() - .2, q[0, 0]), A((q[:, 1] + q[:, 3]).max() + .2, (q[:, 2] + q[:, 4]).max() + .2, q[-1, 0])
    def fn(X_, Y, Z_):
        cx, cy, rx, ry = (np.interp(Z_, p[:, 0], p[:, j]).astype(f4) for j in (1, 2, 3, 4)); x, y = X_ - cx, Y - cy; s = np.clip((hi[2] - Z_) / (hi[2] - lo[2]), 0, 1); a = np.arctan2(x, -y); r = np.sqrt(x * x + y * y) + 1e-6; R = ((np.abs(np.sin(a)) / rx) ** power + (np.abs(np.cos(a)) / ry) ** power) ** (-1 / power)
        return (np.maximum((r - R - ridges(a, s, folds)) * .72, np.maximum(Z_ - hi[2], lo[2] - Z_))).astype(f4)
    sheets(F, (lo, hi, fn), k)
def blur(d, n):
    """Mean over 2n + 1 cells along each axis."""
    for ax in range(3): c = np.cumsum(np.pad(d, [(n + 1, n) if i == ax else (0, 0) for i in range(3)], 'edge'), ax, dtype='f8'); m = d.shape[ax]; d = ((np.take(c, np.arange(2 * n + 1, m + 2 * n + 1), ax) - np.take(c, np.arange(m), ax)) / (2 * n + 1)).astype(f4)
    return d

# ---- the woman
# ---- the ship and what lies round it
CX_, SEA = -.05, 45.95      # middle of the bow; floor under the group
def sea(F, lo, hi, amp=1.):
    """Rocks and waves along the foot between lo and hi (x, y): one height field in monument coordinates, so neighbours join; crests lean south."""
    g = np.random.default_rng(12); x, y = F.ax[0][:, None], F.ax[1][None]; w = .10 * np.sin(1.9 * x + 1.) + .06 * np.sin(4.3 * x + 2 * y); q = (y + w) * 7.5; z = 46.60 + .10 * np.sin(1.3 * x + .7 * y) + amp * (.11 * (1 - np.abs(np.sin(q / 2 + .35 * np.sin(q)))) ** 1.5 * (1 + .6 * np.sin(2.7 * x)))
    for i in range(16): f = 4 * 10 ** (i / 15); a, o = g.uniform(0, 6.28, 2); z = z + .026 / f ** .7 * np.sin(f * (x * np.cos(a) + y * np.sin(a)) + o + 1.3 * np.sin(.6 * f * (y * np.cos(a) - x * np.sin(a)) + 2 * o))
    e = np.min(np.broadcast_arrays(x - lo[0], hi[0] - x, y - lo[1], hi[1] - y), 0); z = np.minimum(z, 46.05 + .9 * np.sqrt(np.maximum(e, 0)))
    for i in range(F.n[0]): d = np.maximum((F.ax[2][None] - z[i][:, None]) * f4(.72), -e[i][:, None]).astype(f4); F.d[i] = np.minimum(F.d[i], d)
YS = A(-11.27, -11.24, -11.16, -10.98, -10.7, -10.3, -9.8, -9.2, -8.6, -7.0)
def beam(y): return np.interp(y, *spline(np.stack([YS, A(.02, .22, .45, .70, .96, 1.22, 1.46, 1.66, 1.78, 1.84)], 1), 8).T)      # half width at the ornament band: a blunt bow
_line = lambda x, z: spline(np.stack([A(*x), A(*z)], 1), 8).T
RAIL = _line((.0, .22, .36, .48, .58, .70, .84, 1.00, 1.18, 1.38, 1.60, 1.90), (48.74, 48.78, 48.93, 49.12, 49.24, 49.25, 49.14, 49.02, 48.93, 48.90, 48.95, 49.06))      # height of the top edge over the half width: one soft sweep up to the shoulders of the bust, then down before her
LOW = _line((.0, .27, .30, .36, .46, .60, .80, 1.10, 1.90), (48.90, 48.52, 48.28, 48.02, 47.84, 47.74, 47.70, 47.69, 47.72))      # lower edge of the ornament band: level, then up along the stem
def side(q): return np.interp(q, *_line((-1.9, -1.2, -.80, -.50, -.28, -.12, -.03, .03, .25, .60, .95, 1.4), (.09, .10, .13, .22, .38, .62, .90, .985, .985, .925, .935, 1.03)))      # share of the half width, q metres above the band's lower edge: wine-glass foot, then a shell that opens again to the rail
SWELL = A((-1.6, 0), (-1.15, .16), (-.75, .42), (-.40, .72), (-.10, .92), (.10, .98), (.24, .95), (.34, .86), (.42, .75), (.48, .65), (.53, .55), (.58, .44), (.64, .33), (.72, .22), (.84, .12), (1.0, 0))
BREAK = A((-1.6, 0), (-1.10, .20), (-.70, .52), (-.32, .86), (.05, 1.06), (.36, 1.08), (.62, .95), (.74, .74), (.68, .55), (.54, .50), (.48, .62), (.40, .74), (.22, .74), (.08, .54), (.16, .20), (.55, 0))      # section of a wave (forward, up): its lip curls over a hollow
def roller(F, line, r, seed=0, lean=(0, -1, 0), k=.05, back=1., ends=(.10, .93), curl=(.35, 1.15)):
    """A rolling wave along line (points on the ground), 1.6 r high: a long streaked back, a crest that curls over towards lean, more of it from one end to the other (curl), its lip torn in tongues of foam. ends = part of a half sine its height follows; back = length of its back."""
    p = spline(np.asarray(line, float), 14); n = len(p); u = np.linspace(0, 1, n); g = np.random.default_rng(seed); e = np.sin(np.pi * np.linspace(*ends, n)) ** .7 * r * 1.6 * (1 + .05 * np.sin(7 * u + seed)); L = unit(A(lean[0], lean[1], 0)); c = np.clip(np.linspace(*curl, n) + .12 * np.sin(9 * u + seed), 0, 1); V = []; w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / r; o = g.uniform(0, 6.28, 4)
    for i in range(n):
        q = spline(SWELL * (1 - c[i]) + BREAK * c[i], 4); s_ = np.linspace(0, 1, len(q)); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nr = np.stack([-d[:, 1], d[:, 0]], 1); ph = 2.6 * w[i] + 2.2 * s_ + .5 * np.sin(1.1 * w[i] + o[0]); f = .060 * (np.abs(np.sin(ph)) ** .6 - .6) + .035 * (np.abs(np.sin(2.7 * ph + o[1])) ** .6 - .6); lip = np.exp(-((s_ - .55) / .09) ** 2)
        q = q + nr * (f * smooth(.04, .25, s_) * (1 - smooth(.88, 1, s_)))[:, None] + A(.8, -.6) * (lip * (.05 * np.sin(4.2 * w[i] + o[2]) + .06 * np.sin(9.7 * w[i] + o[3])))[:, None]; q = q * np.where(q[:, :1] < 0, (back, 1), (1, 1)); V.append(p[i] + np.outer(q[:, 0] * e[i], L) + np.outer(q[:, 1] * e[i], Z))
    V = np.array(V); V = np.concatenate([V, V[:, [-1, 0]] - Z * .3], 1); m = V.shape[1]; I = np.arange(n * m).reshape(n, m); J_ = np.roll(I, -1, 1); a, b, c_, d = I[:-1], J_[:-1], J_[1:], I[1:]; T = [np.stack([a, b, c_], -1).reshape(-1, 3), np.stack([a, c_, d], -1).reshape(-1, 3)]
    N = n * m; T += [np.stack([I[0], J_[0], np.full(m, N)], 1)[:, ::-1], np.stack([I[-1], J_[-1], np.full(m, N + 1)], 1)]; j = [m - 2, 26, 8]; v = np.vstack([V.reshape(-1, 3), V[0, j].mean(0), V[-1, j].mean(0)]); T = np.vstack(T); x = v[T] - v.mean(0); T = T if np.einsum('ij,ij->i', x[:, 0], np.cross(x[:, 1], x[:, 2])).sum() > 0 else T[:, ::-1]; Boxed.solid(F, v, T, k * .5)
def flame(F, root, way, fall, l, w, out, curl=1., k=.010):
    """One broad lock of a wild mane: it springs from root along way, is thrown over towards fall, its pointed tip curls up again; two carved grooves."""
    root, way, fall, out = A(*root), unit(way), unit(fall), unit(out); p = spline([root - way * .06, root + way * l * .28, root + (way * .42 + fall * .30) * l, root + (way * .30 + fall * .68) * l, root + (way * (.30 + .22 * curl) + fall * .98) * l], 5); s = np.linspace(0, 1, len(p)); W = w * np.interp(s, [0, .3, .7, 1], [.8, 1, .70, .06]); d = np.gradient(p, axis=0); q = np.cross(d, out); q /= np.linalg.norm(q, axis=1)[:, None]; F.add(tube(p, W, W * .42 + .006, out, 2), k); j = slice(2, int(len(p) * .85))
    for o in (-.32, .30): F.add(tube((p + q * (W * o)[:, None] + out * (W * .36 + .008)[:, None])[j], np.interp(s, [0, .3, .8, 1], [.006, w * .14, w * .10, .003])[j], None, None, 2), .008, sub=True)
def hull(h=.025):
    """Bow of a carved galley: a wide shell with three overlapping planks under its rail, which sweeps up to the shoulders of a crowned bust on the stem; a scroll band, the arms of Portugal on her shield."""
    F = Field((-2.20, -11.80, 45.93), (2.10, -6.95, 50.30), h); T = lambda q, w, t=None, n=None, k=.02, G=F, **kw: G.add(tube(q, w, t, n, 6), k, **kw); E = lambda c, r, k=.02, R=None, G=F, **kw: G.add(ell(c, r, R), k, **kw)
    yy = np.r_[np.linspace(-11.27, -11.1, 200), np.linspace(-11.09, -6.9, 400)]; by_ = beam(yy); u_ = np.r_[0, np.cumsum(np.hypot(np.diff(yy), np.diff(by_)))]; X_ = np.abs(F.ax[0] - CX_)[:, None]; z = F.ax[2][None]; gx = np.linspace(0, 6, 601); n_ = np.stack([-np.gradient(yy, u_), np.gradient(by_, u_)]) * -1; front = np.interp(z, *_line((46.0, 46.5, 47.0, 47.5, 48.0, 48.7), (-10.8, -10.7, -10.8, -11.02, -11.20, -11.24)))
    e = np.stack([np.interp(np.linspace(.3, u_[-1], 260), u_, np.interp(by_, *LOW)), np.linspace(.3, u_[-1], 260)], 1); es = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; et = np.gradient(e, axis=0); et /= np.linalg.norm(et, axis=1)[:, None]      # the band's lower edge, unrolled: (z, u)
    for j, y in enumerate(F.ax[1]):
        c = np.hypot(gx[:, None] - by_, y - yy); i = np.argmin(c, 1); nx, ny = n_[0][i], n_[1][i]; sd = (gx - by_[i]) * nx + (y - yy[i]) * ny; xb = np.minimum(X_ + 0 * z, 5.9)      # nearest point of the plan curve, for this y
        for _ in range(3): B = np.interp(xb, gx, by_[i]); q0 = z - np.interp(B, *LOW); tz = side(q0); xb = np.minimum(X_ / tz, 5.9)
        B, u, nx, ny = (np.interp(xb, gx, w[i]) for w in (by_, u_, n_[0], n_[1])); dt = np.gradient(side(np.linspace(-2, 3, 501)), .01); d = np.interp(xb, gx, sd) / np.sqrt((nx / tz) ** 2 * (1 + (xb * np.interp(q0, np.linspace(-2, 3, 501), dt)) ** 2) + ny ** 2 + 1e-6); g = np.interp(B, *RAIL); r = 0 * d
        t = g - .02 - z; top = 0      # planks, each lapping over the next: thickest at its lower edge
        for i, w in enumerate((.27, .20, .17)): f = (t - top) / w; r = r + np.where((f > 0) & (f <= 1), (.060 - .008 * i) * (.55 + .45 * np.clip(f, 0, 1)) * np.sqrt(np.clip((1 - f) / .10, 0, 1)), 0) * (1 if i == 0 else smooth(1.72, 1.50, B)); top += w
        r = r + .035 * np.exp(-((t - .05) / .05) ** 4)
        m = np.full(d.shape, 9.); s = 0 * d; k = (np.abs(d) < .2) & (q0 > -.3) & (z < 49.2); zk, uk = np.broadcast_to(z, d.shape)[k], u[k]
        for a in range(0, len(zk), 20000): w = slice(a, a + 20000); i = np.argmin((zk[w, None] - e[:, 0]) ** 2 + (uk[w, None] - e[:, 1]) ** 2, 1); mk = ((zk[w] - e[i, 0]) * et[i, 1] - (uk[w] - e[i, 1]) * et[i, 0]) / .40; j_ = np.nonzero(k.ravel())[0][w]; m.ravel()[j_] = mk; s.ravel()[j_] = es[i]
        on = smooth(.25, .33, B)      # m = 0 to 1 across the band, s along it
        r = r + on * (.030 * np.exp(-((m - .5) / .56) ** 8) + .030 * np.exp(-((m - 1.0) / .07) ** 4) + .045 * np.exp(-((m + .02) / .09) ** 4) * (.70 + .30 * np.cos(s * 2 * np.pi / .072)) + .022 * np.exp(-((m - .13) / .035) ** 4))
        p = (np.mod(s, .25) - .125) / .125; q = (m - .57) * 2.75; R = np.hypot(p, q); a = np.arctan2(q, p); v = np.where((m > .16) & (m < .95), np.exp(-(((R - .62 - .050 * a) / .13) ** 2)) * (1 - .85 * np.exp(-((a - .4) / .35) ** 2)) + np.exp(-(R / .20) ** 2) + .8 * np.exp(-(((q + .75 * p - .85) / .11) ** 2)) * (p > .35), 0); r = r + on * .034 * v
        d = np.maximum(d - r, z - g); d = np.where(B > .55, np.maximum(d, -np.maximum(d + .20 + r, 48.70 - z)), d); F.d[:, j] = np.maximum(d, np.maximum(front - y, y + 7.02)).astype(f4)      # hollow above the deck
    # stem: a slab as wide as the shield that narrows to the rocks, its front softly hollowed
    zs, ws = _line((46.0, 46.45, 46.9, 47.2, 47.55, 47.9, 48.7), (.24, .15, .15, .19, .29, .335, .335)); zf, yf = _line((46.0, 46.5, 47.0, 47.5, 48.0, 48.7), (-11.05, -10.92, -10.98, -11.14, -11.30, -11.36))
    def stem(x, y, z): w = np.interp(z, zs, ws).astype(f4); p = np.abs(x - CX_) / w; return (.85 * np.maximum(np.maximum((p - 1) * w, np.interp(z, zf, yf) + .055 * np.exp(-(p / .55) ** 2) + .05 * p ** 6 - y), np.maximum(y + 10.2, z - 48.75))).astype(f4)
    sheets(F, (A(-.55, -11.5, 45.95), A(.45, -10.1, 48.8), stem), .10)
    # one tall breaker on each side carries the hull, highest under its outer edge, its hollow face to the street; a low one runs before it
    for s, x in ((1, .92), (-1, -.92)):
        sheets(F, tube([(x + .10 * s, -9.10, 47.90), (x, -9.10, 47.40), (x, -9.15, 46.90), (x, -9.2, 46.3)], [.40, .44, .55, .62], [.34, .34, .40, .5], (0, 1, 0), 6, info=True), .10, disp=lambda X_, Y, Z_, U: .045 * np.sin(4 * U[1] + 3.2 * s * U[0] + s))
        for q, r, e, c in (([(-.66, -9.72, 46.38), (-.22, -9.74, 46.42), (.22, -9.62, 46.44), (.50 + .3 * (s > 0), -9.38, 46.44)], .56, (.09, .66), (.80, 1.12)), ([(-.70, -10.55, 46.36), (-.20, -10.50, 46.38), (.35, -10.36, 46.38), (.85, -10.05, 46.36)], .25, (.12, .85), (.6, 1.1))):
            roller(F, [(x + s * x_, y, z) for x_, y, z in q], r, int(60 * r) + s, (.30 * s, -1, 0), back=.6, ends=e, curl=c)
    roller(F, [(-1.15, -10.92, 46.40), (-.45, -11.14, 46.40), (.25, -11.12, 46.40), (.85, -10.90, 46.38)], .19, 2)
    for s in (1, -1):
        c = lambda x, y, z: (CX_ + s * x, y, z); yr = lambda b: np.interp(b, by_, yy)
        # corner post with its hook
        T([c(1.74, -8.80, 48.95), c(1.77, -8.80, 49.10), c(1.84, -8.80, 49.18), c(1.90, -8.80, 49.17)], [.08, .07, .05, .02], [.14, .11, .08, .04], (0, 1, 0), .04)
        def flap(x, y, z, s=s): p = s * (x - CX_); f = np.mod((z - 47.72) / .31, 1); return (.9 * np.maximum(np.maximum(p - (1.80 + .17 * (49.0 - z) / 1.28) - .02 * (1 - f), 1.2 - p), np.maximum(np.maximum(-9.12 - .05 * (1 - f) - y, y + 8.5), np.maximum(47.72 - z, z - 49.0)))).astype(f4)
        F.add((A(-2.1, -9.3, 47.6), A(2.0, -8.4, 49.1), flap), .015)
    # crowned bust: shoulders and upper arms free of the hull, a pleated gown to the neck, her hands on the edges of the shield
    with part(F, (-.95, -11.80, 48.30), (.85, -10.55, 50.30)) as G:
        k = lambda d: dict(wrist=(CX_ + d * .335, -11.43, 48.62), pole=(d, .5, -.1), hand=(-d * .08, -.05, -1), palm=(-d, .1, 0), curl=(.5, .6, .4), thumb=(.3, .3), girdle=.3); M, b, W = person('female', 2.12, (CX_, -11.10, 48.16), *[sq(*q) for q in (((0, -1, 0), (0, -.05, 1)), ((.03, -1, 0), (0, -.05, 1)), ((.07, -1, 0), (0, -.05, 1)), ((.16, -1, 0), (.02, -.06, 1)), ((.26, -1, -.04), (.04, 0, 1)))], {1: k(1), -1: k(-1)}, {d: (A(CX_ + d * .2, -11.0, 46.5), A(0, -1, 0), A(0, -1, 0)) for d in (1, -1)}, CALM, (('upper', 1.35), ('fore', 1.30)), 1.10, lambda q: q.soften(.8)); x0, y0, z0 = G.ax[0][:, None, None], G.ax[1][None, :, None], G.ax[2][None, None]
        for v, f in M: G.solid(v, f, .006)
        column(G, [(49.29, CX_, -11.12, .27, .15), (49.20, CX_, -11.14, .44, .21), (49.05, CX_, -11.14, .50, .25), (48.80, CX_, -11.13, .47, .27), (48.40, CX_, -11.12, .44, .27)], [(a, a * 1.25, .016, .085, -.4) for a in np.linspace(-.85, .85, 7)] + [(a, a, .012, .10, -.4) for a in (-1.25, 1.25, 2.3, 3.14, -2.3)], .025); G.d = np.maximum(G.d, 48.42 - z0)      # gown: loose, pleated, to the neck
        waves(G, b, W, 4, .004); eyes(G, b, W); H = lambda *p: W(b.to('head', A(*p) + b.eye)); E(H(0, .07, .135), (.13, .13, .11), .02, None, G)
        for s in (1, -1): T([H(0, -.01, .080), H(s * .045, -.03, .095), H(s * .085, -.03, .125), H(s * .105, -.02, .165)], [.05, .065, .05, .012], .028, (0, -1, .2), .012, G); T([H(s * .070, .03, .02), H(s * .085, .045, -.05), H(s * .080, .04, -.12)], [.06, .075, .04], k=.02, G=G)
        E(H(0, -.02, .085), (.05, .05, .05), .01, None, G)
    # shield: small, bent round the stem, its lower edge a half circle
    yp = lambda p: -11.415 + .55 * p * p
    def plate(x, y, z): p = np.abs(x - CX_); t = np.maximum(np.maximum(p - .26, z - 48.98), np.where(z < 48.52, np.hypot(p, 48.52 - z) - .26, -1.)); q = np.maximum(t, np.abs(y - yp(p)) - .045); return np.where(t > -.04, q, np.maximum(q, yp(p) - .022 - y)).astype(f4)      # raised border
    F.add((A(-.40, -11.55, 48.2), A(.30, -11.25, 49.05), plate), .008)
    for x, z in ((0, 48.66), (-.085, 48.66), (.085, 48.66), (0, 48.76), (0, 48.56)): E((CX_ + x, yp(x) - .035, z), (.034, .030, .042), .006)
    for x, z in ((-.17, 48.87), (0, 48.89), (.17, 48.87), (-.19, 48.68), (.19, 48.68), (-.15, 48.47), (.15, 48.47)): F.add(solid((CX_ + x, yp(x) - .03, z), (.024, .028, .030), None, .008), .004)
    sea(F, (-1.75, -11.55), (1.75, -7.0)); return F

def loins(F, J, to, seed, r, belt, folds=8, amp=.04, off=.025):
    """Cloth over the hips and down both thighs of a figure; to = the part of the left and right thigh it covers."""
    hL, hR = J('thighL'), J('thighR'); pv = (hL + hR) / 2; u = unit(J('chest') - pv); s = r / .24; sheets(F, tube([pv + u * belt, pv + u * .10, pv - u * .12], A(.28, .33, .32) * s, A(.21, .27, .26) * s, unit(np.cross(hL - hR, u)), 4), .06)
    for i, (d, h_, t) in enumerate((('L', hL, to[0]), ('R', hR, to[1]))):
        v = J('shin' + d) - h_; line = [h_ - unit(v) * .05, h_ + v * .5, h_ + v * t]; sheets(F, tube(line[:2], [r * .92, r * .80]), .06); tubecloth(F, line, [r, r * .95, r * .85], off, seed=seed + i, folds=folds, amp=amp, width=.026, start=.3, th=.016, hem=.012, m=9, sway=.10, k=.014)
    tubecloth(F, [pv + u * belt, pv + u * .05, pv - u * .16], [.36 * s, .40 * s, .40 * s], off, seed=seed + 7, folds=9, amp=amp, width=.03, start=.2, th=.015, hem=0, k=.03, m=6)
def beard(F, b, W, seed):
    """Long wet locks from jaw and chin, longest in the middle."""
    g = np.random.default_rng(seed); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); R = b.rot_of('head')
    for i, a in enumerate(np.r_[np.linspace(-1.3, 1.3, 9), np.linspace(-.9, .9, 6)]): z = -.062 - .045 * np.cos(a) + .012 * (i > 8); y = .052 - (.070 + .012 * (i > 8)) * np.cos(a); l = .055 + .075 * np.cos(a) ** 2 * g.uniform(.8, 1.15); w = .02 * g.choice((-1, 1)); tress(F, [H(A(np.sin(a) * .066, y + .012, z + .01)), H(A(np.sin(a) * .076 + w, y - .012, z - l * .4)), H(A(np.sin(a) * .066 - w * .6, y - .006, z - l * .75)), H(A(np.sin(a) * .050 + w * .5, y - .016, z - l))], .072, seed + i, 3, R @ A(0, -1, 0), .03)
def old_man(F, b, W, J):
    """Head of the sea god, to be read from 8 to 60 m: hollow eyes under a heavy brow, strong nose, parted lips, a moustache that runs into a full beard, flat wet locks thrown every way."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; R = b.rot_of('head'); H = lambda x, y, z: W(b.to('head', A(x, y, z) + b.eye)); E = lambda c, r, k=.010, **kw: F.add(ell(H(*c), A(*r) * s, R), k * s, **kw); T = lambda q, w, k=.008, t=None, n=None, **kw: F.add(tube([H(*x) for x in q], np.asarray(w) * s, None if t is None else np.asarray(t) * s, n, 5), k * s, **kw); g = np.random.default_rng(5); out = R @ A(0, -1, 0)
    nk = J('neck'); F.add(tube([nk + (J('chest') - nk) * .25, nk * .45 + H(0, .12, -.02) * .55, H(0, .10, .0)], [.27, .23, .21], None, None, 6), .10)      # bull's neck
    for d in (1, -1):
        E((d * .036, -.012, -.001), (.021, .017, .0135), .008, sub=True); E((d * .034, .006, -.002), (.0165, .0165, .0135), .002)      # hollow and ball of the eye
        T([(d * .017, -.006, .001), (d * .027, -.014, .0085), (d * .041, -.013, .0085), (d * .054, -.002, .000)], [.0025, .0045, .0045, .0025], .003); T([(d * .019, -.006, -.006), (d * .034, -.011, -.0125), (d * .052, -.002, -.005)], [.002, .0036, .002], .003); E((d * .034, -.0135, -.001), (.0042, .005, .0050), .002, sub=True)      # lids, drilled pupil
        T([(d * .007, -.018, .020), (d * .022, -.027, .0245), (d * .042, -.017, .029), (d * .058, .004, .018)], [.007, .0105, .0085, .003], .010); E((d * .044, -.004, -.036), (.019, .018, .014), .015); E((d * .043, -.013, -.062), (.014, .013, .018), .015, sub=True)      # brow drawn up and out, cheekbone, sunken cheek
    T([(0, -.012, .022), (0, -.021, .004), (0, -.032, -.020), (0, -.039, -.038), (0, -.030, -.046)], [.0090, .0100, .0115, .0125, .0090], .010); E((0, -.020, -.034), (.013, .018, .016), .010); [E((d * .0130, -.024, -.040), (.0080, .012, .0080), .005) for d in (1, -1)]      # nose
    T([(-.030, -.024, .046), (0, -.029, .043), (.030, -.024, .046)], [.001, .0030, .001], .006, sub=True); T([(-.034, -.020, .058), (0, -.026, .055), (.034, -.020, .058)], [.001, .0028, .001], .006, sub=True)      # lines on the forehead
    E((0, .000, -.108), (.056, .040, .050), .015); E((0, -.026, -.0745), (.018, .014, .0062), .003, sub=True); T([(-.014, -.031, -.0845), (0, -.036, -.0865), (.014, -.031, -.0845)], [.003, .0055, .003], .004)      # mass of the beard, open mouth, lower lip
    for d in (1, -1): T([(d * .003, -.043, -.060), (d * .020, -.040, -.066), (d * .036, -.031, -.084), (d * .043, -.026, -.108), (d * .037, -.030, -.124)], [.006, .0115, .0105, .0075, .002], .004)      # moustache
    for lay, n, r0, r1 in ((0, 11, .055, .135), (1, 8, .048, .110)):      # beard: broad wavy locks from cheek and chin, unequal, bent by the water
        for i in range(n):
            a = np.interp(i, [0, n - 1], [-1.45, 1.45]) + g.uniform(-.08, .08); c = np.cos(a); l = (r0 + (r1 - r0) * c ** 1.2) * g.uniform(.82, 1.12); w = g.uniform(-.016, .016); x0, y0, z0 = np.sin(a) * (.066 - .012 * lay), .030 - (.062 + .010 * lay) * c, -.040 - (.048 + .012 * lay) * c
            T([(x0, y0, z0), (x0 * 1.10 + w, y0 - .010, z0 - l * .33), (x0 * .92 - w * .6, y0 - .008, z0 - l * .68), (x0 * .72 + w * 1.4, y0 - .014, z0 - l)], np.array([.010, .0145, .0115, .0022]) * g.uniform(.85, 1.15), .003, np.array([.007, .0100, .0085, .002]), out)
    waves(F, b, W, 5, .010); c = A(0, .088, .048); cap = A(.081, .100, .094); m = 64      # hair: wavy locks over a closed cap, on them loose hooked tufts of unequal size, thickest round the brow
    for i in range(m):
        th = np.arccos(np.clip(.96 - 1.42 * (i + .5) / m, -1, 1)); q = i * 2.39996 + g.uniform(-.3, .3); lim = np.interp(np.cos(q), [-1, -.2, .3, .7, 1], [2.3, 2.0, 1.55, 1.22, 1.16])
        if th > lim: continue
        L = g.uniform(.045, .080); bend = g.choice((-1, 1)) * g.uniform(1.4, 3.0); w0 = g.uniform(-.8, .8); o = A(np.sin(th) * np.sin(q), -np.sin(th) * np.cos(q), np.cos(th)); e = -unit(np.cross(np.cross(o, (0, .15, 1)), o) + 1e-6); v = np.cross(o, e); x = np.zeros(3); P = []
        for u in np.linspace(0, 1, 6): P.append(o + x); k_ = w0 + bend * u; x = x + (e * np.cos(k_) + v * np.sin(k_)) * L / 5 / .092
        P = np.array(P); P /= np.linalg.norm(P, axis=1)[:, None]; tress(F, [H(*y) for y in c + P * cap * (1 + np.array([.03, .07, .10, .11, .12, .15]))[:, None]], .0135 * s * g.uniform(.8, 1.25), i, 3, R @ o, .01)
def gods(h=.025):
    """West of the ship: a sea god on all fours in the waves, his staff in the outstretched right hand, a cloth over his hips, and two sea horses."""
    F = Field((-6.55, -10.55, 45.93), (-1.15, -6.60, 48.95), h); T = lambda q, w, t=None, n=None, k=.02, G=F, **kw: G.add(tube(q, w, t, n, 6), k, **kw); s_ = 2.95
    def reach(b): small_hand('R', 1.22)(b); b.long.update({'upperR': 1.24, 'foreR': 1.24, 'neck': 5.0})      # his right arm with the staff; a long bowed neck, hidden by hair and beard
    with part(F, (-6.55, -9.95, 46.3), (-1.15, -6.62, 48.95)) as G:
        dirs = [((-.05, -.35, -1), (-1, -.05, .30)), ((-.02, -.35, -1), (-1, -.05, .34)), ((-.2, -.45, -1), (-.80, -.36, -.50)), ((.4, -.6, -.5), (.95, -.40, -.66)), ((-.14, -.80, -.55), (.16, -.64, .74))]      # the shoulders sink below the arch of the back, the head hangs before the chest and looks out from under its brow
        b, W, J = man(G, (-2.40, -7.62, 48.06), dirs, {1: ((-3.92, -8.58, 46.92), (-1, -.3, .1), (.0, -.35, -1), (.7, .2, -.3), (.3, .3, .3), .3), -1: ((-5.98, -7.79, 48.27), (-.1, .3, -.9), (-1, -.05, .1), (.2, -.9, -.3), (1.1, 1.3, .8), .6)},
            {1: (A(-1.45, -7.75, 46.75), (-.7, -.4, -.6), (1, 0, -.2)), -1: (A(-1.40, -7.10, 46.75), (-.7, -.1, -.6), (1, 0, -.2))}, s_, fat=(('upper', 1.62), ('fore', 1.52), ('thigh', 1.15), ('chest', 1.55), ('spine', 1.50)), big=1.30, edit=reach); b.bones = b.keep
        loins(G, J, (.5, .8), 21, .34, .22, 6, .05, .03); limbs(G)
        for d in 'LR': muscles(G, J, d, 1.35)
        # the back: spine groove, shoulder blades, ribs, a strip of cloth over the shoulder
        up = A(0, 0, 1); c = [J('chest') * (1 - q) + J('neck') * q for q in (-.3, 0, .35, .7)]; G.add(tube(march(G, [p + up * .7 for p in c], -up, .0), .035, None, None, 6), .07, sub=True)
        for d in 'LR': p = J('upper' + d); m = J('chest') * .35 + p * .65; q = march(G, [m + up * .8, (m * .5 + p * .5) + up * .8], -up, -.05); T(q, [.24, .17], [.12, .10], up, .12, G)
        old_man(G, b, W, J)
        q = [A(x, y, 49.4) for x, y in ((-3.34, -7.98), (-3.28, -7.86), (-3.18, -7.72), (-3.06, -7.58), (-2.92, -7.44))]; p = [march(G, np.array(q) + A(.075 * (i - 1.5), .03 * np.sin(i * 2), 0), -up, .02 + .015 * (i % 2)) for i in range(4)]
        for i in range(4): T(p[i], [.03, .055, .06, .05, .015], [.03, .045, .045, .04, .012], up, .012, G)
    T([(-6.18, -7.80, 48.62), (-6.02, -7.86, 48.27), (-5.00, -8.32, 46.50)], [.055, .06, .065], k=.01)      # staff
    # sea horses: the near one heads for the ship, seen from its right: a deep neck in a strong arch, the head tucked in to the chest; the far one rises behind the staff
    for poll, nose, left, neck, w, wide, seed in (((-1.80, -9.42, 47.30), (-1.95, -9.34, 46.36), (.4, .9, .0), [(-2.80, -8.75, 46.30), (-2.66, -8.84, 46.85), (-2.42, -9.03, 47.28), (-2.06, -9.26, 47.44)], (.56, .50, .43, .36), 1.5, 3), ((-4.60, -8.45, 47.36), (-5.01, -8.80, 46.86), (.6, -.8, .1), [(-4.30, -8.05, 46.34), (-4.27, -8.05, 46.79), (-4.35, -8.17, 47.19), (-4.51, -8.33, 47.38)], (.46, .42, .35, .26), 1.6, 4)):
        lo, hi = np.min([poll, nose, *neck], 0) - .9, np.max([poll, nose, *neck], 0) + .8; g = np.random.default_rng(seed)
        with part(F, lo, hi) as G:
            T(neck, w, np.array(w) * (.74 if seed == 4 else .52), left, .08, G); P, l = head(G, poll, nose, left, .022, .06, wide); L = unit(left); a = unit(np.array(nose) - poll); f = unit(P(0, 1, 0) - P(0, 0, 0)); H_ = np.stack([a, f, L], 1)
            for d in (1, -1): G.add(ell(P(.40, -.12, d * .13), np.array((.27, .25, .10)) * l, H_), .05 * l); T([P(.70, .03, d * .13), P(.90, .02, d * .12)], [.05 * l, .04 * l], k=.05 * l, G=G); T([P(*q) for q in ((1.04, .06, d * .125), (1.10, .13, d * .135), (1.19, .12, d * .12), (1.22, .04, d * .105))], np.array([.03, .042, .042, .025]) * l, k=.02 * l, G=G); G.add(ell(P(1.145, .055, d * .172), np.array((.055, .040, .045)) * l, H_), .012 * l, sub=True)      # heavy jaw, blown nostrils
            G.add(ell(P(1.08, -.12, 0), np.array((.13, .08, .13)) * l, H_), .05 * l); z = w[3] / .40
            p = spline(np.array(neck[1:] + [poll]), 6); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; o = np.cross(d, L); o = o * np.sign(o[-1] @ (np.array(poll) - nose) + 1e-9); r = np.interp(np.linspace(0, 1, len(p)), [0, .5, 1], [w[1], w[2], w[3]]) * .93
            for i in range(15):      # mane: one comb of short pointed tufts rooted in the crest, each leaning back over the next
                j = min(len(p) - 1, int((i + .5) / 15 * len(p))); m = g.uniform(.85, 1.15) * z; root = p[j] + o[j] * r[j] * .98; way = unit(o[j] - d[j] * .8); T([root - way * .10 * m, root + way * .12 * m, root + (way - d[j] * .3) * .29 * m], [.13 * m, .12 * m, .02 * m], [.07 * m, .06 * m, .02 * m], L, .02 * z, G)
            for j, e in ((-1, .13), (0, .19), (1, .15)): flame(G, P(-.04, .12, j * .06), f * .7 - a * .5, a + L * j * .5, e * l * 1.5, .060 * l * 1.3, f, .8)      # forelock
            for d in (1, -1): n = unit(f * .8 + L * d * .5); q = [P(.02, .02, d * .12), P(-.10, .05, d * .165), P(-.24, .08, d * .185), P(-.38, .13, d * .15)]; T(q, np.array([.085, .100, .070, .008]) * l, np.array([.065, .060, .040, .008]) * l, n, .03 * l, G); T([x + n * .045 * l for x in q], np.array([.02, .062, .042, .005]) * l, np.array([.02, .045, .030, .005]) * l, n, .01, G, sub=True)      # ears pricked
    # their front legs beat the water: one knee thrown up beside the head, the other leg going down into the breaker
    T([(-3.10, -8.75, 46.35), (-2.88, -8.98, 46.48), (-2.70, -9.18, 46.54)], [.46, .38, .26], k=.12)
    foreleg(F, (-2.78, -9.25, 46.60), (-2.38, -9.58, 46.78), (-2.28, -9.68, 46.46), (-2.16, -9.76, 46.28), (.4, .9, 0), 1.5); foreleg(F, (-2.62, -8.80, 46.60), (-2.12, -8.95, 46.90), (-1.94, -9.00, 46.56), (-1.79, -9.06, 46.36), (.4, .9, 0), 1.35)
    for c, r, sd in (((-2.75, -7.40, 46.85), (1.35, .80, .85), 81), ((-1.75, -8.05, 46.75), (.65, .75, .80), 82), ((-4.15, -7.55, 46.65), (.90, .75, .45), 83)): stone(F, c, r, sd, k=.12)      # rock under his body
    sea(F, (-5.6, -10.3), (-1.2, -6.65), .8)
    for i, (q, r) in enumerate((([(-5.35, -9.15, 46.52), (-4.75, -9.62, 46.56), (-4.0, -9.72, 46.55), (-3.35, -9.45, 46.52)], .30), ([(-3.75, -9.78, 46.46), (-2.95, -9.96, 46.48), (-2.2, -9.94, 46.44)], .22), ([(-5.15, -8.35, 46.58), (-4.55, -8.72, 46.60), (-3.95, -8.95, 46.58)], .28))): roller(F, q, r, i, (-.2, -1, 0))      # breakers
    return F

# ---- the ruin
def ruin(h=.025):
    """East of the ship: a broken cornice falls on a crouching man who holds it with his back; another lies under it among the stones."""
    F = Field((1.15, -10.45, 45.93), (4.75, -6.60, 49.0), h); T = lambda q, w, t=None, n=None, k=.02, G=F, **kw: G.add(tube(q, w, t, n, 6), k, **kw); sea(F, (1.2, -10.2), (4.6, -6.65), .5)
    # temple cornice, thrown over: crown moulding, dentils, bed moulding, architrave; torn off at both ends
    u = unit(A(.97, -.06, .25)); v = unit(A(-.12, .88, .44)); v = unit(v - u * (v @ u)); n = np.cross(u, v); n = n if n[2] > 0 else -n; R = np.stack([u, v, n], 1); at = lambda a, b, c: A(3.26, -8.85, 48.28) + R @ A(a, b, c)
    with part(F, (2.2, -9.9, 47.2), (4.5, -7.9, 49.0)) as G:
        for (a, b, c), r in (((0, .05, .05), (.74, .42, .09)), ((0, -.38, .06), (.78, .10, .075)), ((0, -.31, -.05), (.76, .10, .045)), ((.02, .02, -.18), (.72, .30, .14)), ((.02, -.20, -.36), (.72, .12, .045)), ((.02, .02, -.48), (.70, .28, .10)), ((0, .12, .15), (.60, .10, .03))): G.add(solid(at(a, b, c), r, R, .012), .008)
        for x in np.linspace(-.64, .68, 9): G.add(solid(at(x, -.32, -.19), (.048, .085, .095), R, .008), .004)
        for q, r, sd in ((at(-.82, -.1, -.35), (.20, .5, .32), 51), (at(.86, -.2, .10), (.18, .30, .26), 52), (at(.80, .2, -.5), (.24, .4, .26), 53)): G.add(broken(q, r, sd), .01, sub=True)
    stone(F, (2.32, -8.10, 47.98), (.85, .80, .30), 31, sdf.frame(unit(A(-.3, -1, .1)), unit(A(-.35, .2, 1)))); stone(F, (3.95, -8.1, 48.05), (.35, .5, .28), 37)      # the rest of the same block
    for c, r, sd in (((1.62, -8.9, 47.0), (.50, .60, .70), 42), ((4.22, -8.7, 47.2), (.30, .55, .85), 43), ((2.45, -8.0, 47.0), (.7, .5, .6), 44), ((3.9, -9.6, 46.70), (.45, .36, .24), 45), ((2.85, -9.80, 46.62), (.5, .32, .20), 46)): stone(F, c, r, sd)
    q = sdf.frame(unit(A(-.25, -1, .25)), unit(A(-.42, .1, 1))); F.add(solid((2.08, -9.55, 47.08), (.27, .15, .50), q, .02), .01)      # a slab with worn scales leans on them
    for i in range(6):
        for j in range(4): F.add(ell(A(2.08, -9.55, 47.08) + q @ A(-.19 + .125 * j + .06 * (i % 2) - .03, -.148, -.40 + .155 * i), (.062, .012, .070), q), .012)
    with part(F, (2.3, -10.3, 46.4), (4.7, -7.3, 48.4)) as G:      # the man who bears it
        b, W, J = man(G, (3.82, -8.35, 47.30), [((-.1, -.75, -.65), (-.10, -.65, .75)), ((-.1, -.65, -.75), (-.12, -.75, .65)), ((-.1, -.50, -.85), (-.12, -.85, .50)), ((-.2, -.3, -1), (-.2, -1, -.1)), ((-.3, -.2, -1), (-.15, -1, -.35))],
            {1: ((4.02, -9.42, 47.18), (.6, -.3, .5), (-.1, -.3, -1), (-.2, 1, -.2), (.3, .3, .3), .3), -1: ((3.05, -9.25, 47.72), (-.6, -.5, -.6), (.1, .3, 1), (0, .6, .5), (.4, .5, .3), .4)}, {-1: (A(2.72, -9.55, 46.88), (-.5, -.7, .7), (-1, -.3, -.1)), 1: (A(3.62, -8.95, 46.75), (.2, -.8, .5), (0, -1, -.1))}, 1.95)
        loins(G, J, (.65, .65), 31, .245, .22, 7); limbs(G); [muscles(G, J, d, 1.) for d in 'LR']; lines(G, b, W); hair(G, b, W, 9)
    with part(F, (1.4, -9.7, 46.3), (4.4, -7.4, 48.0)) as G:       # the one who lies under it
        b, W, J = man(G, (2.95, -8.62, 47.40), [((-.1, -.2, -1), (-1, -.05, .10)), ((-.1, -.2, -1), (-1, -.05, .0)), ((-.1, -.25, -1), (-1, -.10, -.12)), ((-.2, -.2, -1), (-1, -.3, -.3)), ((-.3, -.8, -.6), (-1, -.1, -.3))],
            {1: ((1.95, -9.35, 46.85), (.3, -1, .2), (-1, -.2, -.1), (0, 0, -1), (.4, .4, .4), .3), -1: ((1.75, -8.4, 46.9), (0, 1, .2), (-1, 0, -.1), (0, 0, -1), (.4, .4, .4), .3)}, {1: (A(3.75, -8.5, 46.80), (-.2, -.3, -1), (1, 0, -.1)), -1: (A(3.8, -8.1, 46.85), (0, 0, -1), (1, 0, -.1))}, 1.75)
        loins(G, J, (.8, .8), 33, .20, .24, 6, .025); limbs(G); hair(G, b, W, 10)
    return F
