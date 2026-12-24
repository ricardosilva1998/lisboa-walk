# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""North and east side of the Marquês de Pombal monument: Minerva in front of the porch (bronze) and the farm group with the ox at the plough (pale limestone).
minerva(h): her own frame, soles at 0, 0, 0, facing north; place her at (0, 6.9, 48.7): in photo 707 she is 3.7 m to the crest and stands lower and nearer than the porch columns' feet.
ox(h), reapers(h) (south end), north_end(h) -> Field, h = cell in metres. Frame: axis of the column 0, 0; x east, y north, z true height; pedestal top 49.95.
Read from photos 697 and 719 (south end) and 707 (north end, published MIRRORED: see measure/fit_east.py). No photo shows the group from the east: the ox's flank, his harness and the plough's lower part are guesses.
Start python with MallocLargeCache=0."""
import contextlib, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'king_jose')); sys.dont_write_bytecode = True
from horse import *
from people import person, sdf
from cloth import cloth, curls, smooth
from groups import march, waves, eyes, tress
X, Z = A(1, 0, 0), A(0, 0, 1); f4 = np.float32
FACE = dict(nose=.9, big=1.06, bridge=.05, jaww=1.06, bone=.002, socket=.004, brow=.004, fold=.001, chin=.003, cord=.003); STRONG = (('upper', 1.20), ('fore', 1.18), ('thigh', 1.10), ('shin', 1.15), ('chest', 1.12), ('spine', 1.12))
frame = sdf.frame; sq = lambda f, u: (np.asarray(f, float) - np.asarray(u, float) * np.dot(f, u) / np.dot(u, u), np.asarray(u, float))      # front at right angles to up
CALM = dict(nose=.75, big=1.02, bridge=.03, jaww=1.02, socket=.002, brow=.002, chin=.002)
SOFT = {**CALM, 'jaww': .95, 'cheekw': .98, 'chin': .003, 'nose': .6, 'big': .92, 'low': .003, 'socket': 0, 'brow': 0}; YOUNG = {**CALM, 'jaww': 1., 'nose': .7, 'big': .96, 'socket': 0, 'brow': 0}; OLD = {**FACE, 'socket': .002, 'brow': .001, 'big': 1.}
SLEEVE = ((.02, .9, .62, -.9, .050, .15), (.38, 1.9, .92, .3, .042, .13), (.55, -1.1, .98, -2.6, .040, .11)); LEG = ((.02, -.3, .60, 1.1, .034, .16), (.45, -1.5, .92, -.2, .030, .14)); BELOW = ((.44, 1.5, .60, -1.5, .045, .13), (.60, .9, .73, -2.0, .042, .10), (.69, 2.2, .86, -.9, .050, .11), (.85, .8, .94, -2.2, .035, .07))

# ---- tools (the same as in south.py and west.py)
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

def garb(F, line, R, folds=(), front=X, off=.02, hit=True, th=.016, hem=.012, k=.014, taut=6):
    """Heavy cloth round a limb or trunk: taut planes and a few decided folds. line = its middle from the upper edge to the hem, R = radius at each point, or (across, to the front).
    folds = (part of the line, angle, part of the line, angle, height, width): a crest from one point to the other, a long plane on one side, a steep drop with a groove on the other. Angle 0 = front, pi/2 = left of a figure hanging down."""
    line = np.asarray(line, float); p = spline(line, 10) if len(line) > 2 else np.linspace(*line, 11); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = d[-1]; m = max(8, int(L / .018)); S = np.linspace(0, L, m); C = np.stack([np.interp(S, d, p[:, i]) for i in range(3)], 1); W = np.array([np.broadcast_to(r, 2) for r in R], float); W = np.stack([np.interp(S / L, np.linspace(0, 1, len(W)), W[:, i]) for i in range(2)], 1); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]
    e1 = np.asarray(front, float) - D * (D @ front)[:, None]; e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(e1, D); fan = lambda a: np.cos(a)[None, :, None] * e1[:, None] * W[:, None, 1:] + np.sin(a)[None, :, None] * e2[:, None] * W[:, None, :1]
    a = np.arange(24) / 24 * 2 * np.pi; v = fan(a); r = np.linalg.norm(v, axis=2); u = v / r[..., None]
    if hit: c = np.broadcast_to(C[:, None], v.shape); h = march(F, (c + v * 1.3).reshape(-1, 3), -v.reshape(-1, 3)).reshape(v.shape); q = np.linalg.norm(h - c, axis=2); r = np.where((q < r * 1.3 - 1e-6) & (((h - c) * u).sum(2) > 0), q + off, r)
    for _ in range(taut): r = np.maximum(r, .25 * np.roll(r, 1, 1) + .5 * r + .25 * np.roll(r, -1, 1)); e = np.vstack([r[:1], r, r[-1:]]); r = np.maximum(r, .25 * e[:-2] + .5 * r + .25 * e[2:])
    a = np.linspace(-np.pi, np.pi, max(72, int(2 * np.pi * W.mean() / .018))); r = np.stack([np.interp(a % (2 * np.pi), np.arange(25) / 24 * 2 * np.pi, np.r_[q, q[0]]) for q in r])
    for _ in range(3): q = np.pad(r[:, :-1], ((0, 0), (1, 1)), 'wrap'); q = .25 * q[:, :-2] + .5 * q[:, 1:-1] + .25 * q[:, 2:]; r = np.c_[q, q[:, :1]]
    r = r + relief(S[:, None], a[None], folds, L, lambda t: np.interp(t, S / L, W.mean(1))); v = fan(a); v /= np.linalg.norm(v, axis=2)[..., None]; g = C[:, None] + v * r[..., None]; return cloth(F, np.concatenate([g, g[:, 1:2]], 1), th, lines=[], flip=-1, n=1, hem=hem, k=k)
def relief(S, a, folds, L, rad):
    """Height of the folds of garb() at S metres along the cloth, angle a."""
    up = dn = 0 * S * a
    for t0, a0, t1, a1, H, W in folds:
        rm = rad((t0 + t1) / 2); dx, dy = (t1 - t0) * L, (a1 - a0) * rm; l = np.hypot(dx, dy)
        for w in (-1, 0, 1):
            x, y = S - t0 * L, (a + 2 * np.pi * w - a0) * rm; f = np.clip((x * dx + y * dy) / l ** 2, 0, 1); q = ((y * dx - x * dy) / l - .10 * l * np.sin(np.pi * f)) / W; c = np.clip(1 + q, 0, 1); h = H * smooth(0, .28, f) * smooth(0, .28, 1 - f) * np.where(q < 0, .6 * c + .4 * c * c * (3 - 2 * c), np.exp(-(q / .30) ** 2) - .45 * np.exp(-((q - .62) / .26) ** 2) * smooth(0, .4, q)); up = np.maximum(up, h); dn = np.minimum(dn, h)
    return up + dn * .6
def cuff(F, c, u, r, w=.030, t=.022, tilt=0., k=.008, seed=0):
    """Turned-up edge or roll of cloth laid round a limb at c."""
    q = np.linspace(0, 2 * np.pi, 21); u = unit(u); e1 = unit(np.cross(u, (.3, .2, .9))); e2 = np.cross(u, e1); v = np.outer(np.sin(q), e1) + np.outer(np.cos(q), e2); g = c + np.outer(tilt * np.sin(q + seed), u); h = march(F, g + v * r * 1.4, -v); near = np.linalg.norm(h - g, axis=1) < r * 1.4 - 1e-6; F.add(tube(np.where(near[:, None], h + v * t * .3, g + v * r), w * (1 + .15 * np.sin(2 * q + seed)), t, v, 3), k)
def breeches(F, J, to=(1., 1.), r=.24, belt=.30, off=.025, sash=True, folds=(LEG, LEG), roll=True):
    """Plain heavy trousers from the belt over hips and thighs; to = where each leg ends (left, right): 1 at the knee, 2 at the ankle; folds per leg, angle 0 = over the knee; roll = turned-up edge."""
    hL, hR, sp = J('thighL'), J('thighR'), J('chest'); pv = (hL + hR) / 2; u = unit(sp - pv); s = r / .24; sheets(F, tube([pv + u * belt, pv + u * .10, pv - u * .12], np.array([.29, .355, .345]) * s, np.array([.23, .30, .29]) * s, unit(np.cross(hL - hR, u)), 4), .06)
    for d, h, t, q in (('L', hL, to[0], folds[0]), ('R', hR, to[1], folds[1])):
        kn, an = J('shin' + d), J('foot' + d); front = unit(kn - (h + an) / 2); line = [h - unit(kn - h) * .05, h + (kn - h) * .5] + ([h + (kn - h) * t] if t <= 1 else [kn, kn + (an - kn) * (t - 1) * .5, kn + (an - kn) * (t - 1)]); R = [r, r * .95, r * .85] if t <= 1 else [r, r * .95, r * .74, r * .62, r * .46]
        sheets(F, tube(line[:2], [r * .92, r * .80]), .06); garb(F, line, R, q, front, off, k=.02)
        if roll: cuff(F, line[-1] - unit(line[-1] - line[-2]) * .03, line[-1] - line[-2], r * .85, .042, .024, .02)
    if sash: cuff(F, pv + u * (belt - .01), u, .36 * s, .052, .026, .012)
def sleeve(F, J, d, t=1., r=.17, folds=SLEEVE, roll=True, off=.022):
    """Shirt sleeve from the shoulder; t = part of the upper arm it covers; angle 0 of its folds = outside of the elbow; roll = turned up in a thick edge."""
    s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); u = unit(e - s); a, b = s - u * .10, s + (e - s) * t; garb(F, [a - u * .04, a + (b - a) * .3, a + (b - a) * .65, b], [r * .60, r * 1.02, r * 1.04, r * .90], folds, e - (s + w) / 2, off, k=.02)
    if roll: cuff(F, b - u * .02, u, r * .95, .050, .030, .02, seed=ord(d))
def rope(F, pts, r, pitch=.16, k=.004, n=6):
    """Three strands laid round a line."""
    p = spline(np.asarray(pts, float), n) if len(pts) > 2 else np.linspace(*np.asarray(pts, float), 12); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.arange(0, d[-1], pitch / 8); q = np.stack([np.interp(s, d, p[:, i]) for i in range(3)], 1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, (.31, .22, .92)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(t, u)
    for i in range(3): a = (s / pitch * 2 * np.pi + i * 2.094)[:, None]; F.add(tube(q + (u * np.cos(a) + v * np.sin(a)) * r * .60, r * .47, None, None, 1), k)
TOP = 49.95; HILLS = [(5.2, 2.3, .8, .20), (4.4, -.3, 1.0, .26), (3.6, -2.6, .8, .30), (2.7, -3.6, .6, .26), (5.2, -2.0, .8, .12), (3.0, 3.6, .8, .20), (3.7, 1.0, .9, .30), (3.6, -4.6, .5, .08)]
def level(x, y):
    """Height of the ground: one surface over the middle block (x to 5.88, y to 3.30) and the end blocks (x 1.65 to 4.29, y to 5.36), the west group's pedestal mirrored; it runs out into the pedestal top at a wandering edge."""
    g = np.random.default_rng(7); x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); z = .115 + sum(h * np.exp(-((x - a) ** 2 + (y - b) ** 2) / r ** 2) for a, b, r, h in HILLS); w = 0 * z
    for i in range(26): f = 3 * 9 ** (i / 25); a, o = g.uniform(0, 6.28, 2); q = np.sin(f * (x * np.cos(a) + y * np.sin(a)) + o + 1.3 * np.sin(.6 * f * (y * np.cos(a) - x * np.sin(a)) + 2 * o)); z = z + .055 / f * q; w = w + .10 / f ** .8 * q      # w: the edge wanders in and out
    v = np.abs(y); e = np.maximum(np.minimum(5.88 - x, 3.30 - v), np.minimum(np.minimum(4.29 - x, x - 1.65), 5.36 - v)); t = np.sqrt(np.clip((e + w - .05) / .50, 0, 1)); return TOP + z * t - .05 * (1 - t)
def ground(F, lo, hi):
    """The part of the ground between lo and hi (x, y)."""
    x, y = F.ax[0][:, None], F.ax[1][None]; z = level(x, y); far = np.min(np.broadcast_arrays(x - lo[0], hi[0] - x, y - lo[1], hi[1] - y), 0)
    for i in range(F.n[0]): d = (F.ax[2][None] - z[i][:, None]) * f4(.75); F.d[i] = np.minimum(F.d[i], np.maximum(d, -np.maximum(far[i][:, None], -.3)).astype(f4))
def blouse(G, J, f, folds, r=1., off=.045, down=.36, top=.02, hit=True):
    """Loose shirt from the neck to the belt."""
    nk, ch, pv = J('neck'), J('chest'), J('pelvis'); u = unit(nk - ch); l = unit(np.cross(u, f)); sL, sR = J('upperL'), J('upperR'); G.add(tube([sR - f * .02, nk - u * .06, sL - f * .02], [.14, .18, .14], [.13, .16, .13], f, 6), .07)
    garb(G, [nk + u * top, nk - u * .16, ch, pv + (ch - pv) * .62, pv + (ch - pv) * down], [(.20 * r, .20 * r), (.50 * r, .38 * r), (.50 * r, .42 * r), (.42 * r, .38 * r), (.36 * r, .33 * r)], folds, f, off, hit, k=.02, taut=22)
def dress(G, J, f, folds, skirt, r=1., top=.02, down=.30, soft=.035):
    """Blouse and skirt as one thick, loose mass worked out apart from the body and evened, so that nothing of body, arms or thin cloth edges shows; skirt = (profile, folds) of column()."""
    Q, sl = window(G, G.lo, G.lo + (G.n - 1) * G.h); nk, ch, pv = J('neck'), J('chest'), J('pelvis'); u = unit(nk - ch); Q.add(tube([nk + u * top, nk - u * .16, ch, pv + (ch - pv) * .62, pv + (ch - pv) * down], np.array([.20, .49, .49, .41, .36]) * r, np.array([.20, .37, .42, .38, .33]) * r, f, 8), .02); blouse(Q, J, f, folds, r, down=down, top=top, hit=False); column(Q, *skirt, .06, 2.2)
    l = unit(np.cross(u, f))
    for a, b_, w in ((.36, .10, .050), (.20, .02, .036), (-.33, -.13, .048), (-.17, -.05, .034)): p = march(Q, [nk + (pv - nk) * z + l * (a + (b_ - a) * z / .72) * r + f * .75 for z in (.16, .32, .50, .66, .78)], -f, -.004); Q.add(tube(p, np.array([.3, .9, 1, .8, .3]) * w, None, None, 6), .06, sub=True)      # shallow folds from the shoulders to the belt
    Q.d = blur(np.minimum(Q.d, .25), max(1, round(soft / G.h))); h = np.maximum(f4(.03) - np.abs(G.d[sl] - Q.d), 0); G.d[sl] = np.minimum(G.d[sl], Q.d) - h * h / f4(.12)
def lady(G, scale, hip, dirs, arms, legs, face=CALM, big=1., long={}):
    """Woman's body without anything to be seen under the clothes; arms = {side: (wrist, elbow pole, hand, palm, curl)}."""
    a = {d: dict(wrist=w, pole=p, hand=unit(h), palm=q, curl=c, thumb=(.5, .5), girdle=(g or [.4])[0]) for d, (w, p, h, q, c, *g) in arms.items()}
    M, b, W = person('female', scale, hip, *[sq(*u) for u in dirs], a, legs, face, (('upper', 1.18), ('fore', 1.15)), big, lambda q: (q.soften(.55), q.long.update(long))); [G.solid(v, f, .006) for v, f in M]; return b, W, lambda n: W(b.head_of(n))

# ---- Minerva
def minerva(h=.025):
    """Standing at rest, the right hand high on the spear, a flat-topped shield on the left arm, face turned to her left; crested helmet, breastplate with a scalloped collar, robe to the ground."""
    F = Field((-1.05, -.75, 0), (1.10, .85, 5.90), h); N = A(0, 1, 0); T = lambda q, w, t=None, n=None, k=.02, **kw: F.add(tube(q, w, t, n, 8), k, **kw); fd = unit(A(-.24, 1, -.05))
    b, W, J = lady(F, 1.97, (0, -.05, 1.76), ((N, (.03, 0, 1)), (N, (0, -.03, 1)), (N, (-.02, .0, 1)), (A(-.25, 1, 0), (0, .08, 1)), (fd, (0, 0, 1))),
        {-1: ((.76, .10, 3.62), (1, -.10, -.5), (-.10, .12, 1), (-.75, .5, .1), (1.5, 1.7, 1.4), .6), 1: ((-.56, .34, 1.98), (-.7, -.6, -.3), (-.1, 1, .05), (.9, 0, .2), (1.2, 1.4, 1.1), .15)},
        {-1: (A(.17, -.02, .20), A(.1, 1, 0), A(.25, 1, -.25)), 1: (A(-.24, .10, .20), A(-.2, 1, 0), A(-.35, 1, -.25))}, big=1.12, long={'upperR': 1.25, 'foreR': 1.2})
    # breastplate: a smooth shell over the trunk, cut at the armholes and in a low curve over the hips
    i, j = int(1.58 / h), int(2.74 / h); B = F.d[:, :, i:j]; x, y, z = F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None, i:j]; G, _ = window(F, (F.lo[0], F.lo[1], F.ax[2][i]), (F.ax[0][-1] + h, F.ax[1][-1] + h, F.ax[2][j - 1] + h))      # one cell more: rounding must not lose the last layer
    column(G, [(2.72, -.01, -.03, .13, .13), (2.58, 0, -.02, .28, .20), (2.46, 0, .02, .385, .28), (2.24, 0, .06, .400, .365), (2.02, 0, .03, .355, .315), (1.86, 0, .0, .365, .295), (1.70, 0, -.01, .435, .335), (1.58, 0, -.01, .46, .35)], [], .05, 2.25); m = min(G.d.shape[2], B.shape[2]); z, B, G.d = z[..., :m], B[:, :, :m], G.d[:, :, :m]
    edge = 1.78 - .12 * np.exp(-(x / .24) ** 2); D = np.maximum(G.d, edge - z); rim = np.maximum(np.maximum(G.d - f4(.022), np.abs(z - edge - .03) - f4(.030)), -G.d - f4(.03)); low = 2.32 + .8 * x * x; cape = np.maximum(np.maximum(G.d - f4(.030), low - z) * f4(.8), -G.d - f4(.04))      # breastplate, its border, the scalloped collar (aegis) over it
    q = np.maximum(f4(.02) - np.abs(B - D), 0); F.d[:, :, i:i + m] = np.minimum(np.minimum(np.minimum(B, D) - q * q * f4(12.5), rim), cape).astype(f4); del G, D, rim, q, cape
    on = lambda p, d=-N, off=0.: march(F, np.asarray(p, float), d, off)
    c = on([(0, .8, 2.35)])[0]; F.add(ell(c, (.085, .045, .095)), .02); F.add(tube([c + A(np.sin(q) * .082, .012, np.cos(q) * .092) for q in np.linspace(0, 2 * np.pi, 21)], .013), .008)      # plain round clasp on the collar
    for j_, z0 in enumerate((2.37, 2.46, 2.55)): a = (np.arange(-4, 5) + .5 * (j_ % 2)) * .082; a = a[np.abs(a) > .09 - .04 * j_]; q = on(np.stack([a, 0 * a + .8, z0 + .8 * a * a], 1), off=.004); q = q[q[:, 1] < .6]; [F.add(ell(m, (.046, .016, .052), frame(F.grad(m[None])[0], Z)), .004) for m in q]      # large scales on the collar only
    # robe: long heavy folds from under the breastplate to the ground; front = pi
    column(F, [(1.80, 0, -.02, .42, .32), (1.62, 0, -.02, .48, .37), (1.20, .0, .0, .53, .41), (.75, -.01, .02, .56, .45), (.35, -.02, .03, .61, .49), (.04, -.04, .05, .68, .55)], [(2.35, 2.05, .120, .19, .0), (2.95, 2.75, .070, .15, .15), (3.75, 3.95, .125, .19, .0), (1.65, 1.35, .10, .25, .0), (4.75, 5.0, .10, .25, .0), (.7, .6, .10, .28, .0), (-.3, -.3, .10, .28, .0)], .03, 2.2)
    T([J('thighL') + N * .02, J('shinL') + N * .10, J('shinL') + A(-.02, .06, -.45)], [.20, .18, .11], k=.14)      # the free knee under the cloth
    for d in (-1, 1): p = A(-d * .19 - .03, .50, .055); F.add(ell(p, (.10, .19, .075)), .03)      # tips of the shoes
    sleeve(F, J, 'L', 1.0, .175, ((.05, 0, .95, 1.4, .050, .14), (.10, 2.6, .9, 3.8, .050, .14)), False); sleeve(F, J, 'R', .80, .180, ((.05, 0, .95, 1.4, .055, .15), (.10, 2.6, .9, 3.8, .055, .15)), True); muscles(F, J, 'R', 1.05, False)
    # cloak hanging behind from the shoulders
    cloth(F, [[(.38, -.06, 2.54), (.22, -.23, 2.62), (-.22, -.23, 2.62), (-.38, -.06, 2.54)], [(.50, -.18, 2.06), (.28, -.36, 2.10), (-.28, -.36, 2.10), (-.50, -.18, 2.06)], [(.54, -.26, 1.3), (.28, -.44, 1.3), (-.28, -.44, 1.3), (-.54, -.24, 1.3)], [(.62, -.34, .30), (.30, -.60, .24), (-.30, -.60, .24), (-.64, -.30, .30)]], lines=[(.22, .14, .11, .12, -.2), (.52, .60, .12, .13, -.1), (.82, .88, .10, .11, -.2)], sway=.01, th=.03, flip=-1, k=.03)
    # helmet: pushed back Attic shape with a brim over the brow, neck guard, tall crest from the brow to the nape
    s = 1.97 * 1.12; R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); visage(F, b, W, .35); F.add(ell(H((0, .092, .046)), A(.086, .110, .096) * s, R), .008)
    br = [H((np.sin(q) * .088, .084 - .112 * np.cos(q), .034 + .034 * np.cos(q))) for q in np.linspace(-1.9, 1.9, 15)]; T(br, .013 * s, .0085 * s, None, .012); T([H((0, -.029, .062)), H((0, -.020, .100)), H((0, .0, .128))], [.030, .020, .012], k=.02); [T([H((d * .080, .055, .030)), H((d * .078, .046, -.015)), H((d * .066, .040, -.055))], [.075, .080, .030], [.022, .022, .014], R[:, 0], .02) for d in (1, -1)]      # brim with its peak, cheek guards
    T([H((np.sin(q) * .088, .100 + .108 * np.cos(q) * 1., -.035)) for q in np.linspace(-1.2, 1.2, 9)], .07 * s / 2, .014 * s, None, .03)
    cr = [H(p) for p in ((0, -.044, .128), (0, -.012, .172), (0, .070, .196), (0, .160, .172), (0, .222, .090), (0, .228, -.010), (0, .200, -.120))]; T(cr, A(.012, .019, .022, .022, .021, .018, .010) * s, A(.026, .042, .050, .050, .044, .034, .014) * s, [unit(p - H((0, .085, .03))) for p in cr], .010); T([H((0, -.022, .112)), H((0, .07, .146)), H((0, .17, .118)), H((0, .205, .03))], .012 * s, .016 * s, R[:, 2], .015)      # crest from the brow over the crown to the nape, on its ridge
    for q in np.linspace(.5, 5.4, 15): i0 = int(q); p = np.array(cr[i0]) * (1 - q + i0) + np.array(cr[i0 + 1]) * (q - i0); o = unit(p - H((0, .085, .03))); [T([p + R[:, 0] * d * .040 - o * .06, p + R[:, 0] * d * .044 + o * .07], .006, k=.012, sub=True) for d in (1, -1)]
    for i, (x0, y0) in enumerate(((-.06, .17), (.0, .185), (.06, .17))): tress(F, [H((x0, y0, -.03)), H((x0 * 1.1, y0 + .01, -.12)), H((x0 * 1.3, y0 + .02, -.24))], .09, 40 + i, 3, R @ A(0, 1, 0), .02)
    # spear and shield
    lo, up = A(.45, .30, .0), A(.875, .02, 5.55); ax = unit(up - lo); hd = J('handR') + (J('handR') - J('foreR')) * .16 - X * .065; P = lambda t: lo + (up - lo) * t; tt = (hd - lo) @ ax; sh = hd - (lo + ax * tt); lo2, up2 = lo + sh, up + sh; T([lo2, up2], .030, k=.004)
    T([up2 - ax * .30, up2 - ax * .22, up2 - ax * .12], [.030, .046, .034], k=.006); T([up2 - ax * .14, up2 + ax * .02, up2 + ax * .28], [.030, .075, .004], [.028, .020, .004], N, .004); T([lo2 + ax * .02, lo2 + ax * .12], [.012, .034], k=.004)
    nr = unit(A(-.90, .42, .02)); e = unit(np.cross(nr, Z)); e3 = np.cross(e, nr); c = A(-.57, .22, 2.27); Rs = np.stack([e, e3, nr], 1)
    def shield(X_, Y, Z_): x, y, z = [(X_ - f4(c[0])) * f4(r[0]) + (Y - f4(c[1])) * f4(r[1]) + (Z_ - f4(c[2])) * f4(r[2]) for r in (e, e3 * np.sign(e3[2]), nr)]; w = .37 * np.sqrt(np.clip(1 - np.clip((-.05 - y) / .56, 0, 1) ** 2.2, .0005, 1)); o = np.maximum(np.maximum(np.abs(x) - w, y - .58), -.62 - y); dome = .10 - .45 * x * x; return np.maximum(o * .8, np.abs(z - dome) - .022 - .025 * smooth(-.09, -.06, o)).astype(f4)
    F.add((c - .75, c + .75, shield), .008); F.add(ell(c + nr * .12, (.15, .17, .05), Rs), .03); F.add(tube([c + nr * .105 + e * np.sin(q) * .235 + e3 * np.cos(q) * .30 for q in np.linspace(0, 2 * np.pi, 25)], .020), .015)      # a boss in a plain ring
    F.add(solid((0, .02, .0), (.74, .66, .05), edge=.02), .01); return F

# ---- the ox
def trunk(F, prof, xc, k=.02):
    """Body lying along y: prof = (y, top, belly, half width, height of the widest place 0..1); a roof-like back, flat sides."""
    p = spline(np.asarray(prof, float), 10); q = p[:, 3].max() + .05; lo, hi = A(xc - q, p[0, 0], p[:, 2].min() - .05), A(xc + q, p[-1, 0], p[:, 1].max() + .05)
    def fn(X_, Y, Z_):
        t, b, w, m = (np.interp(Y, p[:, 0], p[:, i]).astype(f4) for i in (1, 2, 3, 4)); m = b + (t - b) * m; a = np.abs(X_ - f4(xc)) / w; up = np.maximum(Z_ - m, 0) / (t - m); dn = np.maximum(m - Z_, 0) / (m - b)
        d = ((a ** f4(2.5) + up ** f4(2.3) + dn ** f4(2.9)) ** f4(.38) - 1) * np.minimum(w, (t - b) / 2) * f4(.9); e = np.maximum(f4(lo[1]) - Y, Y - f4(hi[1])) + f4(.14); return np.maximum(np.maximum(d, e - f4(.14)), np.sqrt(np.maximum(d + f4(.14), 0) ** 2 + np.maximum(e, 0) ** 2) - f4(.14)).astype(f4)
    sheets(F, (lo, hi, fn), k)
def ox_leg(F, a, n, f, t, hind, r=1.):
    """Leg of an ox: a = elbow or stifle, n = knee or hock, f = fetlock, t = middle of the toes' ground edge; the toes point north. Flat planes on the joints, a cord behind the cannon, two claws and the small claws behind."""
    a, n, f, t = (A(*p) for p in (a, n, f, t)); u, c = unit(n - a), unit(f - n); g = np.cross(X, c); g = g if g[1] < 0 else -g; T = lambda p, w, th, k=.05: F.add(tube(p, np.array(w) * r, np.array(th) * r, X, 10), k); R = np.stack([X, -g, np.cross(X, -g)], 1)
    if hind:
        T([a, a + (n - a) * .4, a + (n - a) * .75, n - u * .03], [.38, .27, .165, .14], [.24, .185, .125, .105], .10); T([a + (n - a) * .30 + g * .20, a + (n - a) * .7 + g * .175, n - c * .10 + g * .155], [.07, .045, .055], [.06, .045, .055], .06)
        F.add(solid(n, A(.105, .135, .17) * r, R, .05), .06); F.add(ell(n - c * .10 + g * .15, A(.060, .070, .085) * r), .05); T([n - g * .10 - u * .16, n - g * .115, n - g * .09 + c * .14], [.03, .035, .02], [.05, .06, .04], .05)
    else:
        T([a, a + (n - a) * .35, a + (n - a) * .75, n], [.30, .235, .150, .125], [.21, .175, .125, .11], .08); F.add(solid(n, A(.118, .120, .155) * r, R, .045), .06); F.add(ell(n + g * .10 - c * .06, A(.06, .05, .08) * r), .05)
    T([n + c * .08, (n + f) / 2, f - c * .03], [.105, .088, .098], [.092, .080, .092]); T([n + c * .10 + g * .095, (n + f) / 2 + g * .092, f + g * .085], [.036, .032, .042], [.050, .044, .058], .02); F.add(ell(f, A(.115, .115, .115) * r), .05)
    top = t + A(0, -.20, .20); T([f, (f + top) / 2 + A(0, .02, 0), top], [.095, .095, .12], [.10, .105, .135], .04)
    for d in (1, -1):
        F.add(solid(t + A(d * .080, -.165, .10), (.073, .135, .135), None, .045, (.10, .30)), .008); F.add(tube([f + A(d * .075, 0, 0) + g * .11 - Z * .03, f + A(d * .085, 0, 0) + g * .15 - Z * .11], [.042, .018]), .015)
        F.add(tube([t + A(d * .015, -.055, .205), t + A(d * .10, -.075, .205), t + A(d * .135, -.19, .195)], [.014, .017, .012]), .03)      # claw, small claw, edge of the skin over the horn
    F.add(tube([t + A(0, .02, .0), t + A(0, -.05, .15), t + A(0, -.13, .24)], [.022, .020, .008], None, None, 4), .012, sub=True)
def dewlap(F, x0=5.01):
    """The heavy apron of skin from the throat to between the forelegs: thin and wavy at its lower edge, thick where it joins neck and brisket, with hanging folds."""
    e = spline(A([.45, 51.16], [.80, 50.98], [1.15, 50.84], [1.50, 50.80], [1.78, 50.94], [1.98, 51.22], [2.12, 51.58]), 8)
    def fn(X_, Y, Z_):
        lo = np.interp(Y, e[:, 0], e[:, 1]).astype(f4) + f4(.022) * np.sin(f4(11) * Y); t = np.clip((Z_ - lo) / f4(.62), 0, 1); w = f4(.045) + f4(.20) * t ** f4(1.4); free = 1 - t; q = f4(15) * Y + f4(5) * Z_ + 1; x = X_ - f4(x0) - f4(.030) * free * np.sin(f4(7) * Y + 2)
        return (np.maximum(np.maximum(np.abs(x) - w - f4(.034) * np.sin(q) * np.minimum(t * 4, 1), np.maximum(lo - Z_, Z_ - f4(51.95))), np.maximum(f4(.45) - Y, Y - f4(2.10))) * f4(.72)).astype(f4)
    F.add((A(x0 - .40, .35, 50.70), A(x0 + .40, 2.20, 52.0), fn), .10)
def ox(h=.025):
    """Heavy working ox in a slow pulling step north, head low, a neck yoke tied with straps; two ropes run back to the plough, whose grips the woman behind him holds."""
    F = Field((3.93, -3.44, 49.88), (6.0, 3.34, 53.10), h); ground(F, (3.95, -3.32), (5.92, 3.32)); xc = 4.98; T = lambda p, w, t=None, n=None, k=.02, m=8, **kw: (sheets(F, tube(p, w, t, n, m), k, **kw) if k > .1 else F.add(tube(p, w, t, n, m), k, **kw)); E = lambda c, r, k=.02, R=None, **kw: F.add(ell(c, r, R), k, **kw)
    trunk(F, [(-2.24, 52.30, 51.60, .32, .60), (-2.0, 52.58, 51.46, .49, .60), (-1.6, 52.74, 51.36, .61, .60), (-1.05, 52.71, 51.30, .66, .56), (-.5, 52.61, 51.15, .68, .44), (.1, 52.60, 51.03, .75, .40), (.6, 52.68, 51.04, .73, .42), (1.05, 52.82, 51.12, .60, .44), (1.45, 52.70, 51.26, .48, .46), (1.72, 52.50, 51.46, .34, .5)], xc)
    T([(xc, 1.05, 52.24), (5.00, 1.50, 52.20), (5.03, 1.92, 51.98)], [.50, .45, .37], [.36, .31, .27], X, .16); T([(xc, 1.20, 51.42), (5.0, 1.55, 51.32), (5.03, 1.80, 51.42), (5.05, 2.02, 51.60)], [.26, .30, .24, .10], [.20, .085, .065, .05], X, .10)      # neck and dewlap
    for d in (1, -1):
        s = lambda x, y, z: (xc + d * x, y, z)
        T([s(.32, -1.62, 52.18), s(.40, -1.58, 51.80), s(.43, -1.42, 51.48)], [.38, .44, .35], [.20, .25, .20], X, .14); T([s(.42, 1.02, 52.10), s(.46, .98, 51.72), s(.42, .90, 51.42)], [.30, .36, .32], [.17, .23, .22], X, .14)      # thigh, shoulder with the upper arm
        E(s(.90, -.72, 52.18), (.34, .27, .34), .14, sub=True); T([s(.82, -.90, 52.10), s(.84, -.96, 51.86), s(.82, -.90, 51.62)], [.05, .08, .05], k=.18, sub=True)      # hollow flank; the thigh stands free of it
        T([s(.46, -1.05, 51.60), s(.42, -.74, 51.38), s(.30, -.22, 51.18)], [.17, .15, .07], k=.22)      # fold of skin from the stifle to the belly
        T([s(.80, .60, 52.42), s(.82, .50, 51.98), s(.78, .56, 51.52)], [.05, .115, .06], k=.13, sub=True)      # furrow behind the shoulder
    T([(xc, -1.15, 51.36), (xc, -.60, 51.12), (xc + .02, -.10, 50.97), (xc, .45, 51.00), (xc, 1.0, 51.06)], [.10, .15, .17, .15, .10], [.07, .10, .11, .09, .07], X, .13)      # loose skin along the middle of the belly
    calm(F, .024, 50.9)
    dewlap(F)
    for d in (1, -1):
        s = lambda x, y, z: (xc + d * x, y, z); on = lambda y, z, off=0.: march(F, [(xc + d * .98, y, z)], (-d, 0, 0))[0] + A(d * off, 0, 0); M_ = lambda q, w, off, k, **kw: T([on(y, z, off) for y, z in q], w, k=k, **kw)
        E(s(.52, -1.10, 52.45), (.16, .20, .125), .11); E(s(.21, -2.08, 52.31), (.10, .15, .12), .12); T([s(.53, -1.10, 52.46), s(.36, -1.5, 52.50), s(.24, -2.05, 52.36)], [.07, .06, .06], k=.14)      # hook, pin bone and the edge between them
        M_([(1.06, 52.66), (1.12, 52.30), (1.30, 51.96)], [.16, .20, .13], -.115, .07); M_([(1.02, 52.62), (1.16, 52.30), (1.34, 51.98)], [.020, .036, .030], .0, .06); E(on(1.36, 51.88, -.05), (.13, .15, .15), .10)      # shoulder blade, its ridge, the point of the shoulder
        M_([(1.24, 51.80), (1.04, 51.66), (.80, 51.56)], [.11, .16, .10], -.085, .09);      # upper arm
        for q, w in (([(1.26, 52.40), (1.40, 52.06), (1.32, 51.66), (1.16, 51.34)], .080), ([(1.50, 52.44), (1.64, 52.06), (1.54, 51.62), (1.36, 51.24)], .075), ([(1.72, 52.34), (1.83, 52.02), (1.73, 51.64), (1.56, 51.24)], .065)): M_(q, [w * .4, w, w, w * .4], -.022, .07); M_([(y + .105, z) for y, z in q], [w * .25, w * .62, w * .62, w * .25], .012, .05, sub=True)      # loose skin hanging in broad rolls from the neck down into the dewlap
        [M_([(y0, 52.28), (y0 - .07, 51.95), (y0 - .02, 51.64)], [.055, .110, .055], .094, .05, sub=True) for y0 in (.26, .0, -.26)]      # ribs just felt: shallow hollows between them
        [M_(q, [.04, .11, .11, .04], .088, .06, sub=True) for q in ([(-.66, 51.98), (-.50, 51.70), (-.24, 51.46), (.06, 51.32)], [(-.36, 51.92), (-.18, 51.66), (.06, 51.46), (.30, 51.34)], [(-.88, 52.02), (-.80, 51.74), (-.62, 51.48), (-.36, 51.28)])]      # the hide sags in long shallow folds from the flank to the belly
    T([(xc, -2.06, 52.52), (xc, -1.6, 52.74), (xc, -1.0, 52.72), (xc, -.2, 52.60), (xc, .6, 52.68), (xc, 1.0, 52.80), (xc, 1.3, 52.74)], [.07, .055, .05, .05, .06, .09, .06], k=.12)      # sacrum, back, withers
    # legs: near = east. Near fore pushes back, off fore steps out; near hind far back, off hind under the belly
    foot = lambda x, y, up=0.: A(x, y, level(x, y - .15) + .005 + up); ox_leg(F, (5.44, .84, 51.48), (5.46, .66, 50.94), (5.48, .36, 50.42), foot(5.49, .66), False); ox_leg(F, (4.52, 1.02, 51.48), (4.50, 1.46, 51.02), (4.50, 1.36, 50.50), foot(4.50, 1.64), False)
    ox_leg(F, (5.44, -1.50, 51.52), (5.48, -2.12, 51.04), (5.50, -2.36, 50.42), foot(5.51, -2.06), True); ox_leg(F, (4.52, -1.30, 51.52), (4.50, -1.68, 51.02), (4.48, -1.50, 50.44), foot(4.48, -1.18), True)
    for d, (sy, sz, hy, hz) in ((1, (-1.50, 51.52, -2.12, 51.04)), (-1, (-1.30, 51.52, -1.68, 51.02))):      # what must lie over trunk and legs together
        on = lambda y, z, off=0.: march(F, [(xc + d * .98, y, z)], (-d, 0, 0))[0] + A(d * off, 0, 0); M_ = lambda q, w, off, k, **kw: T([on(y, z, off) for y, z in q], w, k=k, **kw)
        M_([(-1.70, 52.30), (-1.82, 51.95), ((sy + hy) / 2 - .16, 51.55), (hy + .06, hz + .24)], [.03, .100, .085, .030], .045, .07, sub=True); M_([(-1.42, 52.28), (-1.50, 51.95), (sy - .04, 51.62)], [.09, .15, .09], -.075, .09)      # the long muscle of the thigh and the groove behind it down to the hock
        E(on(sy + .06, sz + .02, -.05), (.09, .12, .13), .07)      # knee cap
        q = A(xc + d * .50, 0, 0); T([q + A(0, hy - .17, hz + .04), q + A(0, hy - .08, hz + .22), q + A(0, (sy + hy) / 2 - .06, sz - .10)], [.050, .040, .08], k=.05)      # sinew over the hock
        ey = .84 if d > 0 else 1.02; [M_([(ey - .24 - i * .13, 51.78 - i * .06), (ey - .20 - i * .10, 51.50 - i * .05), (ey - .06 - i * .10, 51.32 - i * .03)], [.02, .085, .05], .040 + .015 * i, .05, sub=True) for i in (0, 1)]; M_([(ey - .30, 51.72), (ey - .26, 51.48), (ey - .13, 51.30)], [.03, .07, .05], -.035, .06)      # two folds of skin between foreleg and belly
    # head: broad brow, long flat face, square wet muzzle
    pl, mz = A(5.03, 2.00, 52.02), A(5.10, 2.62, 50.92); a = unit(mz - pl); l = unit(np.cross(a, unit(A(0, -1, -.6)))); l = l if l[0] > 0 else -l; f = np.cross(a, l); f = f if f[1] > 0 else -f; L = np.linalg.norm(mz - pl); P = lambda u, v, w: pl + a * u * L + f * v + l * w; R = np.stack([l, f, a], 1); S = np.stack([l, f, a], 1)
    F.add(solid(P(.20, -.04, 0), (.275, .185, .30), S, .09, (.02, 0)), .06); F.add(solid(P(.56, -.03, 0), (.215, .165, .34), S, .08, (.13, .06)), .10); T([P(.30, -.12, 0), P(.60, -.13, 0), P(.86, -.07, 0)], [.20, .165, .15], [.18, .14, .11], f, .08); T([P(-.05, .03, -.24), P(-.09, .06, 0), P(-.05, .03, .24)], [.10, .125, .10], k=.06)
    F.add(solid(P(.945, .0, 0), (.200, .150, .125), S, .115), .08)
    for d in (1, -1):
        E(P(.30, .11, d * .225), (.055, .055, .13), .05, R); e = march(F, [P(.335, .055, d * .60)], -l * d)[0]; o = l * d; E(e + o * .005, (.030, .050, .066), .02, R, sub=True); E(e - o * .012, .046, .004); T([e + a * x_ + f * y_ + o * z_ for x_, y_, z_ in ((-.075, -.018, .0), (-.04, .036, .022), (.01, .046, .030), (.075, .0, .006))], [.012, .021, .023, .010], k=.008); T([e + a * x_ + f * y_ + o * z_ for x_, y_, z_ in ((-.07, -.025, .0), (-.01, -.046, .018), (.05, -.034, .014), (.08, -.004, .0))], [.008, .015, .015, .008], k=.008); E(P(.46, .13, d * .17), (.05, .05, .15), .07, R, sub=True); E(P(.42, -.15, d * .16), (.07, .14, .20), .06, R)
        nz = march(F, [P(u_, v_ * 2.2, d * w_ * 2.2) for u_, v_, w_ in ((.97, .12, .07), (.985, .085, .14), (.95, .02, .19))], [P(.95, 0, 0) - P(.95, v_ * 2.2, d * w_ * 2.2) for v_, w_ in ((.12, .07), (.085, .14), (.02, .19))]); T(nz, [.012, .038, .012], k=.03, sub=True); T(nz - a * .062, [.014, .026, .014], k=.03); T([P(1.06, -.080, 0), P(1.03, -.085, d * .10), P(.95, -.085, d * .190), P(.84, -.085, d * .200)], [.012, .016, .018, .008], k=.016, sub=True)
        T([P(.10, -.08, d * .25), P(.15, -.10, d * .42), P(.25, -.10, d * .56)], [.06, .115, .014], [.040, .042, .012], unit(f + a * -.5), .02); T([P(.10, -.04, d * .28), P(.15, -.05, d * .42), P(.22, -.06, d * .50)], [.02, .055, .012], k=.02, sub=True)      # ear, below the horn
        T([P(-.04, .02, d * .20), P(-.02, .05, d * .42), P(-.08, .17, d * (.62 + .02 * d)), P(-.24, .30, d * (.68 + .06 * d)), P(-.40, .34, d * (.63 + .07 * d))], [.120, .112, .090, .058, .016], k=.02); T([P(-.05, .02 + .125 * np.cos(q), d * .27 + .0) + a * .125 * np.sin(q) for q in np.linspace(0, 2 * np.pi, 11)], .030, k=.02)      # horn and the thick ring at its root
    curls(F, [P(u, .142 + .06 * min(u + .05, .1) + g_, w) for u, g_ in ((-.06, 0), (.07, .01)) for w in (-.16, -.055, .055, .16)] + [P(.19, .140, w) for w in (-.09, .02)], .085, 3, 1.4, .42, .022, out=[f] * 10)
    # yoke: a hewn beam on the neck, pads, two bows, straps wound round it; ropes back to the plough
    V_ = A(0, 1, 0); T([(4.18, 1.54, 52.46), (4.45, 1.54, 52.62), (4.72, 1.54, 52.76), (5.0, 1.54, 52.80), (5.28, 1.54, 52.76), (5.55, 1.54, 52.62), (5.82, 1.54, 52.46)], [.10, .13, .12, .15, .12, .13, .10], [.11, .12, .12, .13, .12, .12, .11], V_, .012); [T([(x_, 1.54 + .125 * np.cos(q), z_ + .125 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 13)], .040, .028, X, .006) for x_, z_ in ((4.60, 52.68), (4.69, 52.72), (5.31, 52.72), (5.40, 52.68))]
    q = np.linspace(-2.35, 2.35, 17); v = np.stack([np.sin(q), 0 * q, -np.cos(q)], 1); b_ = march(F, A(5.0, 1.50, 52.0) + v * (.75, 1, 1.05), -v, .02); b_[2:-2] = (b_[:-4] + b_[1:-3] + b_[2:-2] + b_[3:-1] + b_[4:]) / 5; T(b_, .062, .036, v, .008)
    for d, end in ((1, (5.38, -2.66, 51.60)), (-1, (4.52, -2.66, 51.60))):
        q = [A(xc + d * .70, 1.40, 52.46), A(xc + d * .80, .80, 52.24), A(xc + d * .82, -.1, 52.02), A(xc + d * .80, -1.0, 51.85), A(xc + d * .80, -1.8, 51.72)]; w = march(F, np.array(q[1:]) + A(d * .12, 0, 0), (-d, 0, 0), .045); w[:, 0] = np.where(np.abs(w[:, 0] - xc) < .5, np.array(q[1:])[:, 0], w[:, 0]); rope(F, [q[0], *w, end], .052, .19); T([(xc + d * .70, 1.54 + .13 * np.cos(q_), 52.50 + .13 * np.sin(q_)) for q_ in np.linspace(0, 2 * np.pi, 13)], .042, k=.008)
    # plough: a post with a cross bar, two grips, its beam and share in the ground
    F.add(solid((4.98, -2.70, 50.72), (.17, .075, .92), np.stack([X, unit(A(0, 1, .12)), unit(A(0, -.12, 1))], 1), .025), .01); F.add(solid((5.24, -2.72, 50.75), (.055, .06, .80), None, .02), .01); T([(4.42, -2.78, 51.62), (4.92, -2.78, 51.62), (5.44, -2.78, 51.62)], [.065, .075, .065], k=.01); T([(4.60, -2.76, 51.62), (4.68, -3.08, 51.72), (4.74, -3.32, 51.84)], [.065, .055, .050], k=.02); T([(5.0, -2.70, 50.45), (4.98, -2.1, 50.34), (4.97, -1.5, 50.40)], [.11, .11, .09], [.085, .085, .08], X, .02); F.add(solid((4.98, -2.42, 50.18), (.16, .45, .15), np.stack([X, unit(A(0, 1, -.15)), unit(A(0, .15, 1))], 1), .04, (.25, .5)), .03)
    T([(xc, -2.10, 52.48), (5.00, -2.29, 52.36), (5.03, -2.33, 51.9), (5.07, -2.27, 51.40)], [.11, .085, .066, .060], k=.05); [T([(5.07 + .02 * i, -2.27, 51.45), (5.08 + .07 * i, -2.32 - .02 * (i == 0), 51.14), (5.05 + .04 * i, -2.28, 50.84)], [.05, .078, .015], k=.012) for i in (-1, 0, 1)]
    rough(F, (3.95, -3.32, 49.9), (5.9, 3.3, 50.5), .006, 8, 40, 4); return F

# ---- corn and baskets
def sheaf(F, foot, tie, top, r, seed, bow=(0, 0, -1), n=34):
    """Bound corn as one carved mass: broad bundles of stalks that run together, over the band a full head of large ears all falling towards bow."""
    g = np.random.default_rng(seed); foot, tie, top = A(*foot), A(*tie), A(*top); u, v = unit(top - tie), unit(tie - foot); e1 = unit(np.cross(u, (.3, .8, .1))); e2 = np.cross(u, e1); L = np.linalg.norm(top - tie); F.add(tube([foot + (tie - foot) * .28, foot + (tie - foot) * .5, tie, tie + (top - tie) * .5], [r * .72, r * .70, r * .56, r * .80]), .03)
    for i in range(15): q = i / 15 * 2 * np.pi + g.uniform(-.12, .12); o = e1 * np.cos(q) + e2 * np.sin(q); w = r * g.uniform(.13, .24); t = e1 * -np.sin(q) + e2 * np.cos(q); F.add(tube([foot + o * r * .82 + t * r * g.uniform(-.1, .1) - v * g.uniform(-.05, .08), foot + (tie - foot) * .5 + o * r * .70, tie + o * r * .52, tie + u * L * .45 + o * r * .78], [w * 1.25, w * 1.15, w * .8, w], w * .45, o, 5), .012)
    c = tie + u * L * .60; F.add(ell(c, (r * 1.0, r * 1.0, L * .52), np.stack([e1, e2, u], 1)), .10); bow = np.asarray(bow, float)
    for i in range(n):      # from below upwards, each ear lying on the ones before
        q, t = i * 2.39996 + g.uniform(-.15, .15), np.interp(i / n, [0, 1], [-.50, .97]); o = (e1 * np.cos(q) + e2 * np.sin(q)) * np.sqrt(1 - t * t) + u * t; m = march(F, [c + o * r * 2.2], -o)[0]; d = unit(bow * .9 + o * .25 + g.normal(0, .07, 3)); d = unit(d - o * (d @ o)); ln = r * g.uniform(.42, .52); p = march(F, np.array([m + d * ln * z for z in (-1., -.2, .6, 1.2)]) + o * .3, -o)
        if np.linalg.norm(np.diff(p, axis=0), axis=1).max() > ln * 1.5: continue      # it would hang over a gap
        x = np.cross(d, o); w = r * .150; F.add(tube(p + o * np.array([[-.01], [.018], [.018], [-.004]]), np.array([.45, 1, .85, .2]) * w, np.array([.3, .62, .55, .2]) * w, o, 5), .010); a = p[1] + o * (.018 + .55 * w); [F.add(tube([a + d * z * ln + x * .95 * w * k_, a + d * (z + .30) * ln + o * .012], .0095, None, None, 2), .012, sub=True) for z in (-.35, .05, .45) for k_ in (1, -1)]
    cuff(F, tie, u, r * .62, r * .15, r * .10)
def visage(F, b, W, old=0.):
    """Minerva's face: calm broad stone face carved over the body's own: full oval, straight nose, blank eyes under heavy lids, closed mouth; old = 0 to 1 cheek furrows and lines on the brow. Nothing thinner than a cell of .01 m can carry."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; R = b.rot_of('head'); H = lambda x, y, z: W(b.to('head', A(x, y, z) + b.eye)); E = lambda c, r, k=.012, **kw: F.add(ell(H(*c), A(*r) * s, R), k * s, **kw); T = lambda p, w, k=.014, **kw: F.add(tube(p, np.asarray(w) * s, None, None, 4), k * s, **kw)
    fy = np.linspace(-.075, .07, 120); sk = lambda x, z, o=0.: H(x, fy[np.argmax(F.at(np.array([H(x, y, z) for y in fy])) < 0)] - o, z); C = lambda p, w, k=.006: T(p, w, k, sub=True); ex = .0335; zn, zm = -.045, -.0735
    E((0, -.066, zm), (.036, .038, .030), .012, sub=True); E((0, .038, .040), (.064, .060, .058), .015); E((0, .000, zm + .004), (.030, .0235, .028), .020); E((0, .022, -.045), (.052, .047, .046), .02); E((0, -.008, -.0980), (.026, .024, .018), .020)      # forehead, lower face, chin
    for d in (1, -1): E((d * .036, .012, -.032), (.024, .029, .024), .02); E((d * ex, -.019, .000), (.0240, .0140, .0180), .012, sub=True); T([sk(d * .010, .0205), sk(d * .024, .0245), sk(d * .040, .0225), sk(d * .054, .012)], [.0035, .0055, .0050, .0030], .014)      # cheekbone, eye hollow, brow
    T([H(0, -.013, .014), H(0, -.023, -.006), H(0, -.036, zn + .012), H(0, -.038, zn + .003)], [.0068, .0070, .0092, .0104], .008); [E((d * .0115, -.0250, zn + .001), (.0068, .0105, .0068), .004) for d in (1, -1)]      # straight nose and its wings
    for d in (1, -1):
        q = np.linspace(-1, 1, 9); arc = lambda z0, z1, o=0.: [H(d * ex + .0215 * x, .0030 - (.0165 + o) * np.cos(1.05 * x), z0 + z1 * (1 - x * x) - d * .0015 * x) for x in q]; e = np.array([.15, .6, .95, 1, 1, 1, .95, .6, .15]); E((d * ex, .0040, -.0005), (.0190, .0175, .0165), .002)
        T(arc(.0015, .0105, .0018), .0040 * e, .002); T(arc(-.0060, -.0080, .0002), .0032 * e, .003); C(arc(.0000, .0055, .0030), .0022 * e, .002); C(arc(.0080, .0115, .002), .0030 * e, .004)      # both lids, the shadow under the upper one, the crease over it
        C([sk(d * .0175, zn), sk(d * .0250, zn - .012), sk(d * .0300, zn - .028)], np.array([.0022, .0032, .0016]) * (.15 + old), .012)
    T([sk(-.0190, zm + .0025), sk(-.009, zm + .0055), sk(0, zm + .0046), sk(.009, zm + .0055), sk(.0190, zm + .0025)], [.0018, .0042, .0040, .0042, .0018], .012); T([sk(-.0150, zm - .0060, -.002), sk(0, zm - .0080, -.0025), sk(.0150, zm - .0060, -.002)], [.0024, .0054, .0024], .018)
    C([sk(-.0225, zm + .0045), sk(-.012, zm + .0004), sk(0, zm - .0010), sk(.012, zm + .0004), sk(.0225, zm + .0045)], [.0014, .0020, .0020, .0020, .0014], .004); C([sk(-.012, zm - .0185), sk(0, zm - .0190), sk(.012, zm - .0185)], .0016, .016)      # closed mouth, the hollow over the chin
    for z in (.038, .052) if old > .4 else (): C([sk(-.028, z - .002), sk(0, z), sk(.028, z - .002)], [.0012, .0022, .0012], .010)
def quiet(F, b, W, old=0.):
    """Calm face: the body's own soft forms with resting lids over a blank ball and a closed mouth; old = shallow furrows beside the mouth and on the brow."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; H = lambda p: W(b.to('head', np.asarray(p, float))); T = lambda q, w, k, **kw: F.add(tube(q, np.asarray(w) * s, None, None, 3), k * s, **kw); u = np.linspace(-1, 1, 7); e_ = np.array([.3, .7, 1, 1, 1, .7, .3]); R = b.rot_of('head')
    for e in b.eyec: arc = lambda y, z0, z1: [H(e + A(q * .0185, y + .006 * q * q, z0 + z1 * (1 - q * q))) for q in u]; F.add(ell(H(e + A(0, .0005, 0)), A(.0165, .0140, .0120) * s, R), .002 * s); T(arc(-.0125, .000, .0062), .0034 * e_, .002); T(arc(-.0115, -.0015, -.0070), .0022 * e_, .003)      # ball, upper and lower lid
    on = lambda q: march(F, [H(A(x, b.eye[1] - .07, z)) for x, z in q], R @ A(0, 1, 0)); lz = b.lips[2] + .0045; T(on([(-.0250, lz + .0065), (-.013, lz + .0012), (0, lz - .0006), (.013, lz + .0012), (.0250, lz + .0065)]), [.0016, .0020, .0018, .0020, .0016], .004, sub=True)      # where the lips meet, its ends a little up
    if old:
        for d in (1, -1): T(on([(d * .020, lz + .030), (d * .029, lz + .012), (d * .032, lz - .004)]), np.array([.0015, .0026, .0012]) * old, .010, sub=True)
        for z in (.040, .052): T(on([(-.028, b.eye[2] + z), (0, b.eye[2] + z + .002), (.028, b.eye[2] + z)]), np.array([.0010, .0018, .0010]) * old, .008, sub=True)
def crop(F, b, W, seed, fringe=1.40, sweep=.5, n=15):
    """Short thick hair: a closed cap down to a normal hairline and broad flat locks lying on it, combed to one side. Call it after visage()."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); c = A(0, .088, .046); cap = A(.081, .102, .092); g = np.random.default_rng(seed); F.add(ell(H(c + A(0, .012, .008)), cap * s, R), .004)
    for lay, m, t0, t1 in ((0, n, .45, 1.), (1, n - 3, .10, .74), (2, n // 2, 0, .42)):
        for i in range(m):
            a = (i + .5 * lay) / m * 2 * np.pi + g.uniform(-.08, .08); f = np.cos(a); end = np.interp(f, [-1, -.2, .15, .6, 1], [2.25, 2.0, 1.66, fringe + .05, fringe]) * g.uniform(.94, 1.06); u = np.linspace(0, 1, 9); th = end * (t0 + (t1 - t0) * u) + .02; q = a + sweep * (u - .4) * (1 + .5 * f) + .10 * np.sin(5 * u + g.uniform(0, 6))
            o = np.stack([np.sin(th) * np.sin(q), -np.sin(th) * np.cos(q), np.cos(th)], 1); p = np.array([H(x) for x in c + o * cap * 1.9]); w = np.array([unit(x) for x in (R @ o.T).T]); p = march(F, p, -w, -.002 * s); F.add(tube(p, .0190 * s * np.interp(u, [0, .3, .75, 1], [.5, 1, .9, .25]) * g.uniform(.8, 1.15), .0085 * s * np.interp(u, [0, .5, 1], [.6, 1, .5]), w, 3), .004)
def scarf(G, b, W, s, seed=0, tail=1.):
    """Head cloth close to the skull, its turned edge lying on brow and cheeks, tied low at the nape with two broad ends. Call it after visage()."""
    s = s * b.big; R = b.rot_of('head'); H = lambda x, y, z: W(b.to('head', A(x, y, z) + b.eye)); T = lambda q, w, t, n, k=.02, **kw: G.add(tube([H(*x) for x in q], np.array(w) * s, np.array(t) * s, n, 6), k, **kw); G.add(ell(H(0, .098, .044), A(.088, .108, .096) * s, R), .01); G.add(ell(H(0, .150, -.020), A(.074, .062, .082) * s, R), .06); [G.add(ell(H(d * .066, .098, -.030), A(.026, .050, .060) * s, R), .03) for d in (1, -1)]; T([(0, .150, -.06), (0, .150, -.13)], [.05, .07], [.045, .03], R[:, 1], .04)
    e = np.array([(-.062, .098, -.080), (-.078, .066, -.040), (-.077, .038, .010), (-.058, .010, .056), (0, -.012, .076), (.058, .010, .056), (.077, .038, .010), (.078, .066, -.040), (.062, .098, -.080)]); n = [H(*q) - H(0, .09, .0) for q in e]; G.add(tube(np.array([H(*q) for q in e]), .017 * s, .0085 * s, n, 6), .012); G.add(tube(np.array([H(x * 1.02, y + .040, z + .012) for x, y, z in e[1:-1]]), .010 * s, .006 * s, n[1:-1], 6), .03)      # turned edge, a soft fold behind it
    T([(0, .185, -.085), (0, .205, -.10)], [.034, .030], [.026, .024], R[:, 1], .015); [T([(0, .195, -.095), (d * .035, .21, -.15), (d * .05, .19, -.15 - .10 * tail)], [.016, .040, .034], [.012, .014, .010], R[:, 1], .012) for d in (1, -1)]
    [T([(d * .070, .075, -.05), (d * .050, .14, -.06), (d * .012, .195, -.09)], [.003, .009, .004], [.004, .008, .004], R[:, 0], .02, sub=True) for d in (1, -1)]
def apron(G, c, way, z, half, seed, lines=[(.22, .34, .040, .09, .05), (.72, .58, .050, .10, .15)]):
    """Apron laid on the skirt: way = angle it faces (0 = south, pi/2 = east), z = its heights from belt to hem, half = its half angle at the belt and at the hem."""
    rows = []
    for i, q in enumerate(z): t = i / (len(z) - 1); a = way + np.linspace(-1, 1, 7) * (half[0] + (half[1] - half[0]) * t); v = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); rows.append(march(G, A(c[0], c[1], q) + v * (.62 + .5 * t) - Z * (.05 * t * np.cos(np.linspace(-1.5, 1.5, 7)))[:, None], -v, .022))
    rows = np.array(rows)
    for _ in range(2): m = (rows - A(c[0], c[1], 0)); r = np.linalg.norm(m[..., :2], axis=2); k = r.copy(); k[:, 1:-1] = np.maximum(r[:, 1:-1], (r[:, :-2] + r[:, 2:]) / 2); rows[..., :2] = A(c[0], c[1]) + m[..., :2] * (k / r)[..., None]      # it spans the hollows
    cloth(G, rows, .020, lines=lines, sway=.01, hem=.014, seed=seed, flip=-1, n=8, k=.010)

def basket(F, c, r0, r1, H, seed, lean=(0, 0, 1)):
    """Big basket: calm broad withies, a smooth round rim, heaped with one mass of big overlapping leaves; c = middle of its bottom, lean = its axis."""
    c, u = A(*c), unit(lean); x = unit(np.cross((0, 1, 0), u)); y = np.cross(u, x); lo, hi, fn = cone(c, c + u * H, r0, r1, edge=.03); q = np.linspace(0, 2 * np.pi, 41); v = np.outer(np.cos(q), x) + np.outer(np.sin(q), y); g = np.random.default_rng(seed)
    def weave(X_, Y, Z_): d = [X_ - f4(c[0]), Y - f4(c[1]), Z_ - f4(c[2])]; t, a, b = (sum(i * f4(j) for i, j in zip(d, w)) for w in (u, x, y)); n = np.arctan2(b, a); row = t / f4(.145) + f4(.06) * np.sin(3 * n + 1); return fn(X_, Y, Z_) - f4(.026) * np.sqrt(np.abs(np.sin(np.pi * row))) * (f4(.55) + f4(.45) * np.sin(6 * n + np.pi / 2 * np.floor(row)) ** 2)      # broad withies over and under twelve stakes
    F.add((lo - .04, hi + .04, weave), .015); [F.add(tube(c + u * z + v * r, w), .02) for z, r, w in ((.04, r0, .050), (H - .01, r1 + .02, .080))]
    t = c + u * (H - .02); F.add(ell(t, (r1 * .98, r1 * .98, .30), np.stack([x, y, u], 1)), .02)
    for k_, n, tilt in ((.80, 9, .0), (.50, 7, .010)):      # three rings of leaves, each lying on the one below
        for i in range(n):
            a = (i + .5 * (n == 6)) / n * 2 * np.pi + g.uniform(-.15, .15); o = x * np.cos(a) + y * np.sin(a); s_ = np.cross(u, o) * g.uniform(-.06, .06); p = np.array([t + o * r1 * (k_ - .26) + u * .6, t + o * r1 * k_ + s_ + u * .6, t + o * r1 * (k_ + .24) + s_ * 2.2 + u * .6]); m = march(F, p, -u, .010) + u * np.array([0, .035 + tilt, .0])[:, None]; F.add(tube(m, [.09, .185, .035], [.035, .045, .022], unit(u + o * .5), 6), .012); F.add(tube(m + unit(u + o * .5) * .045, [.004, .014, .004], None, None, 4), .012, sub=True)
    for i in range(5): q_ = i * 2.4; F.add(ell(t + (x * np.cos(q_) + y * np.sin(q_)) * r1 * .20 * i ** .5 + u * (.36 - .025 * i), .13 - .008 * i), .02)      # round fruit in the middle

# ---- south end
def countrywoman(F):
    """Country woman of the south end: short curled hair, free neck, fitted blouse, belted waist, short overskirt over a wide pleated skirt; she leans, a big basket on her right shoulder held by the raised arm, the left hand back at the grip of the plough."""
    with part(F, (2.40, -5.05, 49.9), (5.28, -2.95, 54.20)) as G:      # the woman
        S = A(.05, -1, 0); c = A(3.71, -3.90, 0); b, W, J = lady(G, 1.95, (3.70, -3.90, 51.57), ((S, (.03, 0, 1)), (S, (.08, .03, 1)), (A(.15, -1, .08), (.08, .04, 1)), (A(.30, -1, 0), (.42, -.08, 1)), (A(.42, -1, -.08), (.24, -.04, 1))),
            {-1: ((2.91, -4.07, 53.10), (-.6, -1, -.5), (.10, .10, 1), (1, .8, 0), (.12, .2, .15), .9), 1: ((4.60, -3.46, 51.74), (.9, -.2, -.3), (.5, .8, .35), (-.1, -.5, -.9), (1.3, 1.5, 1.2), .3)}, {-1: (A(3.50, -4.05, 50.20), A(0, -1, 0), A(-.2, -1, -.2)), 1: (A(3.78, -4.00, 50.20), A(0, -1, 0), A(.25, -1, -.2))}, SOFT, 1.06, long={'neck': .85, 'upperL': 1.1, 'foreL': 1.1})
        dress(G, J, S, (),      # fitted blouse, narrow waist, a wide skirt in uneven pleats that flares to just above the ground
              ([(52.06, 3.71, -3.90, .24, .21), (51.90, 3.71, -3.90, .26, .23), (51.50, 3.69, -3.92, .46, .42), (50.85, 3.64, -3.95, .63, .59), (50.12, 3.60, -3.97, .74, .68)], [(a_, a_ + e_, H_, w_, s_) for a_, e_, H_, w_, s_ in ((-2.65, -.10, .085, .12, .25), (-1.95, .05, .070, .10, .15), (-1.40, -.06, .095, .13, .30), (-.85, .04, .075, .10, .20), (-.38, -.03, .090, .12, .12), (.10, .05, .070, .11, .28), (.52, -.04, .095, .13, .18), (1.00, .06, .075, .10, .30), (1.50, .0, .090, .12, .15), (2.05, .08, .070, .11, .25), (2.75, -.05, .085, .13, .2))]), .72, -.07, soft=.02); [sleeve(G, J, d, .85, .150, ((.05, .9, .75, -.9, .050, .16), (.40, 2.0, .98, .2, .045, .14)), True) for d in 'LR']
        column(G, [(52.02, 3.71, -3.90, .25, .22), (51.84, 3.71, -3.91, .40, .36), (51.55, 3.69, -3.92, .54, .50)], [(-2.3, -2.4, .055, .14, .0), (-1.2, -1.1, .070, .16, .0), (-.3, -.35, .055, .13, .0), (.6, .7, .070, .15, .0), (1.5, 1.45, .055, .14, .0), (2.5, 2.6, .060, .15, .0)], .02); belted(G, c, 51.99, .036, .020)      # short overskirt gathered at the hips
        nk = J('neck'); u_ = unit(nk - J('chest')); cuff(G, nk - u_ * .15 + S * .03, u_ - S * .35, .25, .034, .016, .0)      # round neckline, the neck free
        quiet(G, b, W); crop(G, b, W, 12, 1.30, .3); s = 1.95 * b.big; R = b.rot_of('head'); H = lambda q: W(b.to('head', np.asarray(q, float) + b.eye)); g = np.random.default_rng(12)      # short curled hair
        o = np.array([(np.sin(t) * np.sin(a), -np.sin(t) * np.cos(a), np.cos(t)) for t, n_ in ((.35, 5), (.80, 9), (1.22, 11), (1.62, 11), (1.98, 9)) for a in np.arange(n_) / n_ * 2 * np.pi + g.uniform(0, 6) if not (-np.sin(t) * np.cos(a) < -.25 and t > 1.0)]); curls(G, [H(A(0, .090, .046) + q * A(.083, .104, .094)) for q in o], .027 * s, 13, 1.5, .40, .006, out=[R @ q for q in o])
        sheaf(G, (3.00, -4.80, 50.14), (3.00, -4.80, 50.98), (2.98, -4.80, 51.70), .27, 31, (-.45, -.6, -.6), 26)      # a sheaf standing between the two
        G.add(tube([(3.46, -3.82, 52.62), (3.40, -3.70, 52.72)], [.20, .28], [.16, .22], (0, 1, .3)), .06); basket(G, (3.38, -3.56, 52.58), .34, .48, .80, 43, (-.04, .06, 1))      # the big basket on her right shoulder, against her head
        [G.add(tube([(3.62 + d * .22, -4.46, 50.16), (3.62 + d * .26, -4.78, 50.13)], [.11, .10], [.09, .07], Z), .03) for d in (1, -1)]; G.add(tube([(3.62, -3.97, 49.95), (3.62, -3.97, 50.35)], [.50, .46]), .05)      # shoes; the stone goes on under the skirt
def reapers(h=.025):
    """A man in a straw hat bows to a big sheaf that he clasps with his right arm, his left reaches to a sheaf between them; beside him a country woman with short curled hair, fitted blouse, belted waist and wide pleated skirt, leaning, a big basket on her right shoulder held by the raised arm, her left hand back on the grip of the plough."""
    F = Field((1.60, -5.42, 49.88), (5.32, -2.60, 54.25), h); ground(F, (1.62, -5.40), (3.97, -2.60)); ground(F, (3.95, -5.40), (4.32, -3.28))
    countrywoman(F)
    with part(F, (1.62, -5.30, 49.9), (3.60, -2.95, 53.30)) as G:      # the man
        S = unit(A(.55, -.84, 0)); l = unit(np.cross(Z, S)); b, W, J = man(G, (2.36, -3.72, 51.34), ((S + A(0, 0, -.25), (.10, -.12, 1)), (S + A(0, 0, -.4), (.22, -.32, .92)), (S + A(0, 0, -.7), (.36, -.52, .78)), (S + A(0, 0, -.8), (.40, -.62, .62)), (S + A(.15, 0, -.55), (.26, -.42, .88))),
            {-1: ((2.20, -5.00, 51.30), (-1, -.1, .1), (.75, -.35, -.35), (.1, .9, -.1), (.5, .6, .45), .7), 1: ((2.94, -4.72, 51.72), (.8, .3, -.8), (.55, -.25, .65), (.6, .5, -.4), (.5, .6, .45), .5)}, {-1: ((2.02, -3.90, 50.30), (-.1, -1, 0), (-.1, -1, -.2)), 1: ((2.68, -4.30, 50.26), (.65, -.9, .2), (.45, -1, -.2))}, 1.95, OLD, big=1.12, edit=lambda b: b.long.update({'neck': .55}))
        ch, nk, pv = J('chest'), J('neck'), J('pelvis'); bk = -unit(np.cross(l, unit(nk - pv))); bk = bk if bk[2] > 0 else -bk; G.add(tube([pv + bk * .02, pv + (nk - pv) * .35 + bk * .15, pv + (nk - pv) * .72 + bk * .17, nk + bk * .03], [.34, .44, .47, .26], [.26, .30, .28, .17], bk, 10), .08)      # one broad curve from the hips to the nape
        breeches(G, J, (1.90, 1.90), .220, sash=False, roll=True); blouse(G, J, S, ((.10, 2.5, .95, 1.5, .070, .24), (.22, -2.6, .95, -1.5, .070, .24), (.12, .9, .97, .2, .06, .17), (.14, -.9, .97, -.2, .06, .17)), 1.08, down=.25); cuff(G, pv + (ch - pv) * .12, ch - pv, .40, .085, .036, .012); limbs(G); [sleeve(G, J, d, .92, .185, ((.05, .9, .75, -.9, .065, .18), (.40, 2.0, .98, .2, .055, .15))) for d in 'LR']; [muscles(G, J, d, .95, False) for d in 'LR']
        quiet(G, b, W, .8); crop(G, b, W, 5); R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); s = 1.95 * 1.12      # straw hat: round crown, one broad limp brim
        G.add(ell(H((0, .092, .090)), A(.092, .110, .080) * s, R), .02); q = np.linspace(0, 2 * np.pi, 33); o = np.stack([np.sin(q), -np.cos(q)], 1); dr = .010 - .022 * np.cos(2 * q) - .006 * np.cos(q)
        G.add(tube([H((o_[0] * .132, .088 + o_[1] * .150, .064 + z_)) for o_, z_ in zip(o, dr)], .050 * s, .0115 * s, [R @ unit(A(o_[0] * (.35 - 5 * z_), o_[1] * (.35 - 5 * z_), 1)) for o_, z_ in zip(o, dr)], 4), .03); G.add(tube([H((o_[0] * .097, .092 + o_[1] * .115, .080)) for o_ in o], .015 * s, .008 * s, [R @ A(*o_, 0) for o_ in o], 3), .010)
        sheaf(G, (2.14, -4.64, 50.10), (2.16, -4.68, 50.74), (2.20, -4.70, 51.52), .39, 32, (-.1, -.75, -.7), 36); G.add(tube([(2.16, -3.62, 49.95), (2.26, -3.66, 50.95)], [.40, .28]), .1)
    stone(F, (3.02, -3.6, 50.05), (.45, .35, .36), 80, k=.08); stone(F, (2.20, -3.50, 50.30), (.46, .36, .56), 81, k=.08)
    rough(F, (1.62, -5.4, 49.9), (4.3, -2.6, 50.35), .006, 8, 40, 4); return F

# ---- north end
def belted(G, c, z, r=.055, t=.034):
    """A band laid round the waist at height z."""
    q = np.linspace(0, 2 * np.pi, 25); v = np.stack([np.sin(q), -np.cos(q), 0 * q], 1); G.add(tube(march(G, A(c[0], c[1], z) + v * .9, -v, .0), r, t, v, 4), .012)
def carrier(F):
    """Broad peasant woman under a full basket on neck and shoulders: head pressed forward, right arm up round the basket, the left hand on her hip band."""
    with part(F, (2.95, 1.00, 49.9), (5.28, 3.45, 54.58)) as G:
        N = A(0, 1, 0); c = A(4.00, 2.22, 0); b, W, J = lady(G, 1.93, (4.02, 2.16, 51.60), ((N, (-.02, .02, 1)), (N, (-.03, .14, 1)), (N, (.02, .32, 1)), (N, (.03, .95, .80)), (A(.22, 1, -.22), (.03, .24, 1))),
            {-1: ((4.52, 2.34, 53.28), (1, .55, -.35), (-.30, -.15, 1), (-1, -.3, -.2), (.12, .2, .15), .9), 1: ((3.74, 2.78, 52.06), (-1, .1, -.2), (.95, .15, -.35), (.1, -1, 0), (.5, .7, .5), .4)}, {-1: (A(4.24, 2.50, 50.26), A(.1, 1, 0), A(.2, 1, -.3)), 1: (A(3.80, 2.20, 50.26), A(0, 1, 0), A(-.15, 1, -.3))}, SOFT, 1.04, long={'neck': .60, 'clavL': 1.15, 'clavR': 1.15, 'upperR': 1.1, 'foreR': 1.1})
        dress(G, J, N, (),
              ([(52.04, 4.00, 2.20, .34, .30), (51.82, 4.00, 2.22, .46, .40), (51.4, 4.00, 2.25, .55, .48), (50.85, 3.99, 2.30, .61, .55), (50.18, 3.97, 2.36, .67, .63)], [(2.15, 1.70, .135, .24, -.2), (3.60, 4.15, .150, .26, -.2), (1.45, 1.15, .085, .15, .2), (4.75, 5.0, .10, .26, .0), (.6, .5, .10, .30, .0), (-.4, -.5, .10, .30, .0)]), 1.04, -.09); [sleeve(G, J, d, t, .180, ((.05, .9, .75, -.9, .075, .20), (.40, 2.0, .98, .2, .065, .17))) for d, t in (('L', 1.05), ('R', 1.0))]
        apron(G, c, np.pi, (51.96, 51.6, 51.1, 50.62), (.80, .72), 4, [(.86, .62, .085, .13, -.1), (.80, .22, .080, .12, .05), (.10, .06, .055, .09, .1)]); belted(G, c, 51.98)
        cuff(G, J('neck') - Z * .10 - N * .02, unit(J('neck') - J('chest')), .25, .100, .042, .03); quiet(G, b, W); scarf(G, b, W, 1.93, tail=.4); G.add(tube([(4.0, 2.25, 49.95), (3.98, 2.3, 50.7)], [.50, .44]), .05)
        G.add(tube([(4.02, 2.08, 52.36), (3.98, 1.94, 52.66), (3.96, 1.86, 53.00)], [.30, .35, .36], [.18, .27, .32], (0, 1, .3)), .08); basket(G, (3.97, 1.84, 52.92), .39, .48, .92, 41, (.02, .07, 1))
        for d in (1, -1): G.add(tube([(3.99 + d * .20, 2.75, 50.20), (3.99 + d * .25, 3.02, 50.15)], [.11, .10], [.09, .07], Z), .03)      # tips of the shoes
def farmhand(F):
    """Young farm worker standing at ease: shirt with an open collar and rolled sleeves, waistcoat, sash, trousers to the ankle; right hand on the carrier's shoulder, the left on the shaft of a hoe."""
    with part(F, (2.45, 2.20, 49.9), (4.15, 4.20, 53.90)) as G:
        S = unit(A(.22, 1, 0)); b, W, J = man(G, (3.14, 3.18, 51.62), ((S, (.03, 0, 1)), (S, (0, -.03, 1)), (S, (-.02, .02, 1)), (S, (0, .12, 1)), (A(.50, 1, -.16), (.02, .10, 1))),
            {-1: ((3.72, 2.66, 52.78), (.45, .25, -1), (.55, -.70, .10), (.1, -.1, -1), (.25, .35, .3), .4), 1: ((3.47, 3.62, 51.98), (-.8, .2, -.7), (.90, .35, .15), (.3, -.9, 0), (1.1, 1.3, .9), .3)}, {-1: ((3.40, 3.24, 50.34), (.25, 1, 0), (.30, 1, -.2)), 1: ((2.95, 3.40, 50.32), (.0, 1, .1), (-.05, 1, -.2))}, 1.95, YOUNG, big=1.05, edit=lambda b: b.long.update(clavL=1.14, clavR=1.14))
        breeches(G, J, (1.94, 1.94), .225, sash=False, folds=(((.05, .9, .50, -.7, .045, .17), (.52, -1.3, .90, .7, .050, .14)), ((.05, -.8, .52, .8, .045, .17), (.55, 1.2, .93, -.8, .050, .14))))
        nk, ch, pv = J('neck'), J('chest'), J('pelvis'); u = unit(nk - ch); l = unit(np.cross(u, S)); f = S; blouse(G, J, f, ((.10, .9, .98, .25, .055, .17), (.12, -.9, .98, -.25, .055, .17), (.3, 2.6, .9, 2.0, .05, .2)), 1.02, down=.25)
        on = lambda q, o=0.: march(G, np.array(q) + f * .35, -f, o); G.add(tube(on([nk - u * .02 + f * .2, nk - u * .16 + f * .2, ch + (nk - ch) * .40 + f * .2]), [.085, .060, .010], [.050, .040, .015], l, 5), .012, sub=True)      # shirt open at the throat
        for d in (1, -1): G.add(tube(np.array([nk + u * .06 + l * d * .15 - f * .02, *on([nk - u * .05 + l * d * .13, ch + (nk - ch) * .60 + l * d * .10, ch + (nk - ch) * .36 + l * d * .02], .012)]), [.055, .070, .060, .014], .020, f + l * d * .4, 4), .008)      # collar
        a = np.linspace(.34, 2 * np.pi - .34, 25); rows = []; top = (J('upperL') + J('upperR')) / 2
        for t in (.02, .22, .48, .76, 1.): m = top + u * .03 + (pv + (ch - pv) * .02 - top) * t; w_ = np.outer(np.sin(a * (1 - .10 * t) + .10 * t * np.pi), l) + np.outer(np.cos(a * (1 - .10 * t) + .10 * t * np.pi), f); rows.append(march(G, m + w_ * .75, -w_, .030))
        cloth(G, np.array(rows), .024, lines=[(.12, .20, .045, .06, .3), (.88, .80, .045, .06, .3), (.42, .50, .05, .10, .2)], sway=.01, hem=.016, seed=9, flip=-1, n=10, k=.008)      # waistcoat, open in front
        cuff(G, pv + (ch - pv) * .10, u, .40, .070, .022, .012); limbs(G); [sleeve(G, J, d, .90, .165, ((.05, .9, .75, -.9, .060, .18), (.40, 2.0, .98, .2, .055, .15))) for d in 'LR']; [muscles(G, J, d, .9, False) for d in 'LR']; [sheets(G, tube([J('thigh' + d), J('thigh' + d) * .5 + J('shin' + d) * .5, J('shin' + d), J('shin' + d) * .5 + J('foot' + d) * .5, J('foot' + d) + Z * .12], [.225, .215, .180, .165, .135], None, None, 6), .06) for d in 'LR']; quiet(G, b, W); crop(G, b, W, 8)
        g_ = (J('handL') + W(b.to('middle1L', b.bones['middle1L'][1]))) / 2; ft = A(3.78, 3.94, 50.16); ax = unit(g_ + A(.03, .03, 0) - ft); G.add(tube([ft, ft + ax * 2.32], [.050, .044]), .006); G.add(solid(ft + A(.12, .06, .06), (.15, .10, .035), frame(unit(A(.3, 1, -.3)), Z), .02), .02)      # hoe, its blade on the ground; shaft and hand stand a hand's width east of his face and end under the chin, so that from below it never crosses the mouth
        G.add(tube([(3.15, 3.06, 49.95), (3.15, 3.00, 50.60), (3.15, 2.93, 51.3)], [.26, .20, .16], [.18, .14, .12], A(0, 1, 0), 4), .10)      # stone left behind the legs
def cloaked(F):
    """Woman wrapped in one long cloak: a full hood over her head, the edges gathered in her fist at the breast and falling from there; between them the skirt."""
    with part(F, (1.72, 2.85, 49.9), (3.62, 5.05, 54.0)) as G:
        N = A(0, 1, 0); c = A(2.62, 3.92, -.05); b, W, J = lady(G, 1.98, c + Z * 51.66, ((N, (0, 0, 1)), (N, (0, .02, 1)), (N, (.03, .03, 1)), (A(.2, 1, 0), (.03, .12, 1)), (A(.45, 1, -.20), (.03, .12, 1))), {-1: ((2.72, 4.42, 52.18), (1, -.1, -.6), (-.85, .3, .3), (0, -1, .1), (1.3, 1.5, 1.2)), 1: ((2.52, 4.12, 51.80), (-1, -.1, -.5), (.7, .1, -.2), (0, -1, .1), (.9, 1.1, .8))}, {-1: (A(2.86, 3.98, 50.24), N, A(.2, 1, -.2)), 1: (A(2.42, 4.05, 50.24), N, A(-.2, 1, -.2))}, SOFT, 1.06)
        column(G, [(52.92, 2.64, 3.88, .22, .19), (52.66, 2.64, 3.88, .47, .31), (52.2, 2.63, 3.92, .58, .39), (51.5, 2.63, 3.95, .60, .44), (50.8, 2.64, 3.97, .63, .49), (50.06, 2.64, 4.00, .70, .58)], [(2.05, 1.85, .150, .28, .05), (1.35, 1.0, .100, .18, .2), (4.15, 4.35, .160, .30, .05), (4.85, 5.2, .090, .17, .25), (.1, .1, .10, .36, .0)], .05, 2.2); G.add(tube([(2.64, 3.95, 49.95), (2.64, 3.95, 50.45)], [.52, .48], [.42, .42], N), .05)
        on = lambda p, o=0.: march(G, np.array(p, float), -N, o); fist = A(2.62, 4.66, 52.20)
        cut = on([fist - Z * .22, (2.63, 4.66, 51.5), (2.66, 4.66, 50.8), (2.68, 4.66, 50.05)]); G.add(tube(cut + N * .02, [.03, .13, .20, .27], [.05, .10, .13, .15], N, 8), .02, sub=True); [G.add(tube(cut + A(x, -.075, 0), [.02, .045, .065, .085], None, None, 6), .02) for x in (-.02, .09)]      # the skirt lies deeper between the two edges
        for d, r in ((-1, (.05, .075, .085, .095)), (1, (.05, .065, .075, .080))): e = on([fist - Z * .12 + X * d * .03, (2.63 + d * .15, 4.66, 51.5), (2.66 + d * .23, 4.66, 50.8), (2.68 + d * .31, 4.66, 50.08)]); G.add(tube(e, r, np.array(r) * .6, N, 8), .025)      # turned edges
        G.add(ell((2.63, 3.98, 52.46), (.42, .29, .30)), .12); g_ = (J('handR') + W(b.to('middle1R', b.bones['middle1R'][1]))) / 2 - N * .03; G.add(ell(g_, .085), .04); [G.add(tube(q, w, None, None, 6), .04) for q, w in (([(2.60, 4.22, 52.56), (2.57, 4.34, 52.42), g_ + Z * .03], [.02, .055, .045]), ([g_ - Z * .02, g_ + A(.03, -.07, -.20), (2.63, 4.34, 51.80)], [.050, .080, .05]))]; G.add(tube([(3.06, 3.98, 52.62), (3.14, 4.16, 52.30), (3.02, 4.34, 52.12), (2.88, 4.42, 52.14)], [.15, .19, .17, .11], [.13, .15, .13, .09], None, 8), .10); G.add(tube([(3.04, 4.34, 52.06), (3.03, 4.32, 51.80), (3.06, 4.26, 51.40)], [.17, .13, .03], [.09, .07, .02], N, 8), .08)      # the cloak lies as one broad plane over breast and forearm and hangs from the arm
        for q, w in (([(2.60, 4.7, 52.32), (2.42, 4.7, 52.46), (2.28, 4.7, 52.72)], [.015, .034, .012]), ([(2.66, 4.7, 52.36), (2.64, 4.7, 52.52), (2.60, 4.7, 52.70)], [.012, .028, .010]), ([(2.74, 4.7, 52.32), (2.88, 4.7, 52.46), (2.98, 4.7, 52.68)], [.015, .032, .012]), ([(2.50, 4.7, 52.10), (2.34, 4.7, 51.92), (2.20, 4.7, 51.55)], [.015, .034, .012])): G.add(tube(on(q), w, None, None, 8), .05, sub=True)      # shallow folds that run to the fist
        cuff(G, J('handR') + (J('foreR') - J('handR')) * .16, J('foreR') - J('handR'), .115, .050, .030, .01)
        quiet(G, b, W); s = 1.98 * b.big; R = b.rot_of('head'); H = lambda x, y, z: W(b.to('head', A(x, y, z) + b.eye)); Q, sl = window(G, H(0, .05, 0) - .75, H(0, .05, 0) + .75); T = lambda p, w, t, k=.04, n=R[:, 1], **kw: Q.add(tube([H(*x) for x in p], np.array(w) * s, np.array(t) * s, n, 8), k, **kw)
        Q.add(ell(H(0, .095, .046), A(.102, .122, .112) * s, R), .01); T([(0, .090, .00), (0, .095, -.08), (0, .095, -.17), (0, .090, -.24)], [.098, .105, .140, .20], [.095, .090, .105, .12], .05); T([(0, .160, .080), (0, .205, .020), (0, .205, -.09), (0, .180, -.20)], [.045, .070, .085, .12], [.03, .045, .045, .05], .05)      # hood: a loose mass round the skull, open before the whole face
        Q.add(ell(H(0, -.052, -.014), A(.073, .100, .102) * s, R), .012, sub=True); Q.add(ell(H(0, -.045, -.115), A(.048, .080, .060) * s, R), .03, sub=True)
        e = [(-.046, .012, -.135), (-.078, .022, -.070), (-.084, .016, .005), (-.063, -.002, .068), (0, -.016, .098), (.063, -.002, .068), (.084, .016, .005), (.078, .022, -.070), (.046, .012, -.135)]; T(e, [.012, .016, .017, .018, .018, .018, .017, .016, .012], .011, .02, [H(*q) - H(0, .09, 0) for q in e])      # its turned edge, behind the cheeks and over the brow
        for d in (1, -1): G.add(tube([H(*q) for q in ((0, .000, .078), (d * .036, .006, .062), (d * .062, .026, .024), (d * .068, .050, -.030))], np.array([.012, .020, .018, .010]) * s, np.array([.008, .011, .010, .008]) * s, [H(*q) - H(0, .09, 0) for q in ((0, 0, .078), (d * .036, .006, .062), (d * .062, .026, .024), (d * .068, .050, -.030))], 6), .010)      # parted hair under it
        G.d[sl] = np.minimum(G.d[sl], Q.d); [G.add(ell((2.68 + d * .14, 4.62, 50.12), (.10, .20, .085)), .03) for d in (1, -1)]
def north_end(h=.025):
    """A broad peasant woman bowed under a full basket, a young farm worker with a hoe who steadies her, and beside the porch a woman in a long hooded cloak."""
    F = Field((1.60, .98, 49.88), (5.30, 5.42, 54.60), h); ground(F, (1.62, 1.10), (3.97, 5.40)); ground(F, (3.95, 3.28), (4.32, 5.40)); carrier(F); farmhand(F); cloaked(F); rough(F, (1.62, 1.1, 49.9), (4.3, 5.4, 50.35), .006, 8, 40, 4); return F
