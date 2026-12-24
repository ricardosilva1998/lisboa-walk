# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""West group of the Marquês de Pombal monument in pale limestone: quarrymen with a loaded cart, a heavy work horse, the men in front of it.
cart(h), horse(h), front(h) -> Field, h = cell in metres. Frame: axis of the column 0, 0; x east, y north, z = 0 at the pedestal top (true 49.95). Joints read from photos 859, 856, 862 with measure/cams_west.json: the men are about 3.3 m tall, 1.95 times life.
At h = .010 start python with MallocLargeCache=0 in its environment: macOS otherwise keeps freed arrays and counts them, and cart passes 2 GB."""
import contextlib, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'king_jose')); sys.dont_write_bytecode = True
from horse import *
from people import person
from cloth import cloth, smooth
from groups import march, tress, small_hand
X, Z = A(1, 0, 0), A(0, 0, 1); f4 = np.float32
FACE = dict(nose=.9, big=1.06, bridge=.05, jaww=1.06, bone=.002, socket=.004, brow=.004, fold=.001, chin=.003, cord=.003); STRONG = (('upper', 1.20), ('fore', 1.18), ('thigh', 1.10), ('shin', 1.15), ('chest', 1.12), ('spine', 1.12))
sq = lambda f, u: (np.asarray(f, float) - np.asarray(u, float) * np.dot(f, u) / np.dot(u, u), np.asarray(u, float))      # front at right angles to up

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
def turned(u, v): u = unit(u); w = unit(np.cross(u, v)); return np.stack([u, np.cross(w, u), w], 1)      # axes along u, near v, and across both
def rough(F, lo, hi, amp, f0=14., f1=70., seed=0):
    """Pitted, worn skin on everything inside the box."""
    a = np.clip(((A(*lo) - F.lo) / F.h).astype(int), 0, F.n - 1); b = np.clip(((A(*hi) - F.lo) / F.h).astype(int), a + 1, F.n); g = np.random.default_rng(seed); W = [(unit(g.normal(size=3)) * f0 * (f1 / f0) ** (i / 23), g.uniform(0, 6.3)) for i in range(24)]
    for i in range(a[0], b[0]):
        d = F.d[i, a[1]:b[1], a[2]:b[2]]; near = np.abs(d) < .12
        if near.any(): j, l = np.nonzero(near); p = np.stack([np.full(len(j), F.ax[0][i]), F.ax[1][a[1] + j], F.ax[2][a[2] + l]], 1); d[near] += f4(amp) * sum(np.sin(p @ q + o) * (f0 / np.linalg.norm(q)) ** .55 for q, o in W).astype(f4) * .32
def barrel(F, a, b, r0, r1, k=.012):
    """Cask from a to b: r0 at the ends, r1 in the middle, two pairs of hoops, flat lids."""
    a, b = A(*a), A(*b); L = np.linalg.norm(b - a); d = (b - a) / L; m = (a + b) / 2; R = max(r0, r1) + .05
    def fn(X_, Y, Z_):
        x, y, z = X_ - f4(m[0]), Y - f4(m[1]), Z_ - f4(m[2]); t = x * f4(d[0]) + y * f4(d[1]) + z * f4(d[2]); r = np.sqrt(np.maximum(x * x + y * y + z * z - t * t, 0)); s = np.abs(t) / f4(L / 2); w = r1 - (r1 - r0) * s ** 2 + .013 * (np.clip((.10 - np.abs(s - .89)) / .03, 0, 1) + np.clip((.06 - np.abs(s - .42)) / .03, 0, 1)); e = np.maximum(r - w, np.abs(t) - L / 2)
        return np.maximum(e, -np.maximum(r - r0 + .045, L / 2 - .015 - np.abs(t))).astype(f4) * f4(.9)
    e = np.sqrt(1 - d * d) * R + np.abs(d) * L / 2 + .02; F.add((m - e, m + e, fn), k)
def rope(F, pts, r, pitch=.16, k=.004, n=6):
    """Three strands laid round a line."""
    p = spline(np.asarray(pts, float), n) if len(pts) > 2 else np.linspace(*np.asarray(pts, float), 12); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.arange(0, d[-1], pitch / 8); q = np.stack([np.interp(s, d, p[:, i]) for i in range(3)], 1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, (.31, .22, .92)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(t, u)
    for i in range(3): a = (s / pitch * 2 * np.pi + i * 2.094)[:, None]; F.add(tube(q + (u * np.cos(a) + v * np.sin(a)) * r * .60, r * .47, None, None, 1), k)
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
HILLS = [(-4.6, 2.2, .9, .40), (-3.6, 1.0, .9, .33), (-5.2, 2.9, .5, .10), (-3.6, 3.7, .7, .28), (-3.5, 5.0, .6, .10), (-4.7, -2.7, .55, .13), (-4.5, -.4, .6, .14), (-5.4, .6, .5, .06), (-3.4, -4.8, .7, .05), (-4.3, -3.4, .5, .07)]
def ground(F, lo, hi, joins=''):
    """Rough ground on the blocks between lo and hi (x, y), one surface for all pieces: it runs out into the pedestal top at a wandering edge; joins = the sides ('s', 'n') where it runs on into the next block."""
    g = np.random.default_rng(7); x, y = F.ax[0][:, None], F.ax[1][None]; z = .115 + sum(h * np.exp(-((x - a) ** 2 + (y - b) ** 2) / r ** 2) for a, b, r, h in HILLS) + 0 * x * y; w = 0 * z
    for i in range(26): f = 3 * 9 ** (i / 25); a, o = g.uniform(0, 6.28, 2); q = np.sin(f * (x * np.cos(a) + y * np.sin(a)) + o + 1.3 * np.sin(.6 * f * (y * np.cos(a) - x * np.sin(a)) + 2 * o)); z = z + .055 / f * q; w = w + .10 / f ** .8 * q      # w: the edge wanders in and out
    out = [x - lo[0], hi[0] - x] + [y - lo[1]] * ('s' not in joins) + [hi[1] - y] * ('n' not in joins); e = np.min(np.broadcast_arrays(*out), 0); inside = (x > lo[0]) & (x < hi[0]) & (y > lo[1]) & (y < hi[1]); t = np.sqrt(np.clip((e + w - .05) / .50, 0, 1)); z = np.where(inside, z * t - .05 * (1 - t), -9.); far = np.min(np.broadcast_arrays(x - lo[0], hi[0] - x, y - lo[1], hi[1] - y), 0)
    for i in range(F.n[0]): d = (F.ax[2][None] - z[i][:, None]) * f4(.75); F.d[i] = np.minimum(F.d[i], np.maximum(d, -np.maximum(far[i][:, None], -.3)).astype(f4))
def stone(F, c, r, seed, R=None, k=.02):
    """Broken lump: a ball cut by many planes, some deep."""
    g = np.random.default_rng(seed); N = g.normal(size=(34, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; o = g.uniform(.70, .98, 34); c, r = A(*c), np.broadcast_to(r, 3)
    def fn(X_, Y, Z_):
        d = f4(-9)
        for n, q in zip((N / r).astype(f4), o): d = np.maximum(d, (X_ - f4(c[0])) * n[0] + (Y - f4(c[1])) * n[1] + (Z_ - f4(c[2])) * n[2] - f4(q))
        return d * f4(r.min()) + f4(.010) * np.sin(23 * X_ + 9 * Y + f4(seed)) * np.sin(19 * Z_ - 13 * Y)
    F.add((c - r, c + r, fn), k)

# ---- people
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
            o = np.stack([np.sin(th) * np.sin(q), -np.sin(th) * np.cos(q) + .22 * np.cos(th), np.cos(th)], 1); o /= np.linalg.norm(o, axis=1)[:, None]; F.add(tube([H(x) for x in c + o * cap * (1 + .030 * lay + .03 * np.sin(np.pi * u)[:, None])], w * s * np.interp(u, [0, .3, .75, 1], [.5, 1, .9, .30]) * g.uniform(.75, 1.2), .0110 * s * np.interp(u, [0, .5, 1], [.6, 1, .45]), (R @ o.T).T, 3), .003)
def muscles(F, J, d, r=1., upper=True, k=.030):
    """What a sculptor stresses on a bare arm: shoulder cap, the two heads of the upper arm, the bundle over the elbow, tendons at the wrist, a vein."""
    s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); u, v = e - s, w - e; f = unit(unit(v) - unit(u) * (unit(u) @ unit(v)) + 1e-4 * A(0, 0, -1)); o = unit(np.cross(u, f)); m = (J('upperL') + J('upperR')) / 2; o = o if o @ (s - m) > 0 else -o; T = lambda q, w_, k=k: F.add(tube(q, np.asarray(w_) * r, None, None, 6), k)
    if upper: T([s - unit(u) * .05 + o * .02, s + u * .22 + o * .055, s + u * .50 + o * .040], [.085, .095, .025]); T([s + u * .28 + f * .035, s + u * .58 + f * .055, s + u * .92 + f * .030], [.04, .073, .025]); T([s + u * .22 - f * .040, s + u * .50 - f * .052, s + u * .88 - f * .030], [.045, .070, .028])
    T([s + u * .78 + o * .040, e + v * .10 + o * .052 + f * .015, e + v * .42 + o * .030, e + v * .70 + o * .012], [.022, .055, .042, .015]); T([e + v * .02 - o * .035 + f * .01, e + v * .28 - o * .036, e + v * .62 - o * .010], [.035, .050, .016]); T([e - unit(v) * .02 - f * .045, e + v * .06 - f * .040], [.030, .022], .02)
    T([e + v * .55 + o * .030, e + v * .80 + o * .034, w], [.010, .012, .008], .012)
def limbs(F, k=.008):
    for v, f in F.later: F.solid(v, f, k)
SLEEVE = ((.02, .9, .62, -.9, .050, .15), (.38, 1.9, .92, .3, .042, .13), (.55, -1.1, .98, -2.6, .040, .11)); LEG = ((.02, -.3, .60, 1.1, .034, .16), (.45, -1.5, .92, -.2, .030, .14)); BELOW = ((.44, 1.5, .60, -1.5, .045, .13), (.60, .9, .73, -2.0, .042, .10), (.69, 2.2, .86, -.9, .050, .11), (.85, .8, .94, -2.2, .035, .07))
def breeches(F, J, to=(1., 1.), r=.24, belt=.30, off=.025, sash=True, folds=(LEG, LEG), roll=True):
    """Plain heavy trousers from the belt over hips and thighs; to = where each leg ends (left, right): 1 at the knee, 2 at the ankle; folds per leg, angle 0 = over the knee; roll = turned-up edge."""
    hL, hR, sp = J('thighL'), J('thighR'), J('chest'); pv = (hL + hR) / 2; u = unit(sp - pv); s = r / .24; sheets(F, tube([pv + u * belt, pv + u * .10, pv - u * .12], np.array([.29, .355, .345]) * s, np.array([.23, .30, .29]) * s, unit(np.cross(hL - hR, u)), 4), .06)
    for d, h, t, q in (('L', hL, to[0], folds[0]), ('R', hR, to[1], folds[1])):
        kn, an = J('shin' + d), J('foot' + d); front = unit(kn - (h + an) / 2); line = [h - unit(kn - h) * .05, h + (kn - h) * .5] + ([h + (kn - h) * t] if t <= 1 else [kn, kn + (an - kn) * (t - 1) * .5, kn + (an - kn) * (t - 1)]); R = [r, r * .95, r * .85] if t <= 1 else [r, r * .95, r * .74, r * .62, r * .46]
        sheets(F, tube(line[:2], [r * .92, r * .80]), .06); garb(F, line, R, q, front, off, k=.02)
        if roll: cuff(F, line[-1] - unit(line[-1] - line[-2]) * .03, line[-1] - line[-2], r * .85, .042, .024, .02)
    if sash: cuff(F, pv + u * (belt - .01), u, .36 * s, .052, .026, .012)
def loose(F, J, to=(.92, .92), r=.255, belt=.30, folds=(LEG, LEG), seed=0):
    """Wide trousers of heavy work cloth that hang from a rope at the waist to the knee: hips, seat and both legs are one plain mass worked out apart from the body (nothing of it shows), a few slanting folds, an open hem. to and folds: left, right leg."""
    hL, hR = J('thighL'), J('thighR'); pv = (hL + hR) / 2; u = unit(J('chest') - pv); sd = unit(hL - hR); s = r / .255; fr = unit(np.cross(sd, u)); fr = fr if fr @ (J('shinL') + J('shinR') - 2 * pv) > 0 else -fr; legs = [(d, h, J('shin' + d), t, q) for d, h, t, q in (('L', hL, to[0], folds[0]), ('R', hR, to[1], folds[1]))]
    P = np.array([pv + u * .5, *(k for _, _, k, _, _ in legs)]); G, sl = window(F, P.min(0) - .62, P.max(0) + .62); T = lambda q, w, t, n, k: sheets(G, tube(q, w, t, n, 6), k)
    T([pv + u * belt, pv + u * .14, pv - fr * .02, pv - fr * .03 - u * .20], np.array([.31, .40, .44, .40]) * s, np.array([.27, .35, .37, .32]) * s, sd, .06)
    for _, h, k, t, _ in legs: T([h + u * .04, h + (k - h) * .35, h + (k - h) * t * .84], np.array([1.02, 1.0, .92]) * r, None, None, .16)
    G.d = blur(G.d, max(1, round(.035 / F.h))) - f4(.012); F.d[sl] = np.minimum(F.d[sl], G.d); del G
    for i, (d, h, k, t, q) in enumerate(legs): v = k - h; garb(F, [h + v * .06, h + v * .5, h + v * t], [r * 1.02, r * 1.08, r * 1.02], q, unit(k - (h + J('foot' + d)) / 2), .010, th=.020, hem=.020, k=.05, taut=30)
    for a0, a1, z0, z1, w in ((.5, 1.25, .26, -.16, .050), (-.5, -1.2, .27, -.10, .046), (1.5, 2.3, .27, -.20, .055), (-1.6, -2.5, .27, -.18, .055), (2.5, 3.3, .27, .02, .045), (3.9, 3.0, .25, -.24, .050), (.0, -.3, .27, .10, .036)):      # slanting folds that start under the rope
        t = np.linspace(0, 1, 6); a = a0 + (a1 - a0) * t; v = np.outer(np.sin(a), sd) + np.outer(np.cos(a), fr); q = march(F, pv + np.outer(z0 + (z1 - z0) * t, u) + v * .72, -v, .0); w_ = w * s * np.array([.7, 1, 1.1, 1, .8, .3]); n = np.cross(v, np.gradient(q, axis=0)); n /= np.linalg.norm(n, axis=1)[:, None]; F.add(tube(q - v * .012, w_, w_ * .62, v, 3), .045); F.add(tube(q + n * w * 1.25 + v * .012, w_ * .42, None, None, 3), .035, sub=True)
    a = np.linspace(0, 2 * np.pi, 27); c = pv + u * (belt - .035); v = np.outer(np.sin(a), sd) + np.outer(np.cos(a), fr); g = march(F, c + v * .62, -v, .012); rope(F, g, .030, .11); e = march(F, [c + fr * .6 + sd * .05], -fr, .02)[0]
    for x in (-.05, .06): F.add(tube([e, e + sd * x - u * .10 + fr * .02, e + sd * x * 1.4 - u * .24], [.026, .022, .014], None, None, 4), .008)      # its knot and two ends
def blur(d, n):
    """Mean over 2n + 1 cells along each axis."""
    for ax in range(3): c = np.cumsum(np.pad(d, [(n + 1, n) if i == ax else (0, 0) for i in range(3)], 'edge'), ax, dtype='f8'); m = d.shape[ax]; d = ((np.take(c, np.arange(2 * n + 1, m + 2 * n + 1), ax) - np.take(c, np.arange(m), ax)) / (2 * n + 1)).astype(f4)
    return d
def sleeve(F, J, d, t=1., r=.17, folds=SLEEVE, roll=True, off=.022):
    """Shirt sleeve from the shoulder; t = part of the upper arm it covers; angle 0 of its folds = outside of the elbow; roll = turned up in a thick edge."""
    s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); u = unit(e - s); a, b = s - u * .10, s + (e - s) * t; garb(F, [a - u * .04, a + (b - a) * .3, a + (b - a) * .65, b], [r * .60, r * 1.02, r * 1.04, r * .90], folds, e - (s + w) / 2, off, k=.02)
    if roll: cuff(F, b - u * .02, u, r * .95, .050, .030, .02, seed=ord(d))
def cart(h=.02):
    """Cart with its load, two men pushing, one behind it, the hooded man with a chest on his shoulder."""
    F = Field((-5.95, -.45, -.06), (-2.05, 5.75, 5.05), h); ground(F, (-5.88, .2), (-2.1, 3.30), 's'); ground(F, (-4.28, 3.0), (-2.1, 5.40), 's')
    for i, (x, y, z, r) in enumerate([(-4.75, 1.75, .62, .30), (-4.85, 1.35, .60, .24), (-4.9, 2.15, .50, .22), (-4.95, 1.0, .50, .26), (-4.6, 2.7, .5, .3), (-4.85, 1.55, .36, .26), (-4.3, 3.2, .5, .32), (-5.05, 1.2, .38, .17), (-4.95, 1.65, .42, .16), (-4.9, .95, .72, .15), (-4.75, 2.05, .70, .17), (-5.1, .62, .36, .20)]): stone(F, (x, y, z), (r, r * 1.2, r * .8), 40 + i)
    # the tub: sides lean in, plank joints, thick rim, iron ring
    u = unit(A(0, -1, .105)); R = np.stack([X, u, np.cross(X, u)], 1); R[:, 2] *= np.sign(R[2, 2]); C = A(-3.72, 2.25, 1.26); sheets(F, solid(C, (.86, 1.50, .56), R, .06, (-.16, -.28)), .01); up = R[:, 2]
    sheets(F, solid(C + up * .50, (.80, 1.46, .20), R, .02), .01, sub=True)
    for s, e, half in ((-X * .92, 0, (.075, 1.66, .085)), (X * .92, 0, (.075, 1.66, .085))): F.add(solid(C + s + up * .56, half, R, .05), .015)
    for s in (-1, 1): F.add(solid(C + u * 1.60 * s + up * .56, (.95, .07, .085), R, .05), .015)
    q = np.linspace(0, 2 * np.pi, 17); c = A(-4.60, 1.27, 1.50); F.add(tube(c + np.stack([-.03 + 0 * q, .115 * np.sin(q), .115 * np.cos(q) - .10], 1), .018), .004); F.add(solid(c + A(-.0, 0, .02), (.05, .03, .05), None, .01), .006)
    # barrels, a plank
    for a, b, r0, r1 in (((-4.66, 1.46, 2.66), (-4.36, 1.00, 2.76), .275, .33), ((-4.55, 1.10, 2.17), (-3.75, .45, 2.42), .24, .32), ((-4.50, 2.38, 2.52), (-3.85, 1.68, 2.74), .29, .37), ((-3.98, 2.72, 2.70), (-3.30, 1.98, 2.95), .24, .33), ((-4.60, .56, 2.36), (-4.0, .02, 2.52), .24, .31), ((-3.9, 2.9, 2.1), (-3.2, 2.2, 2.2), .27, .34), ((-3.8, 1.9, 2.1), (-3.2, 1.0, 2.2), .27, .34)): barrel(F, a, b, r0, r1)
    F.add(cone((-4.46, .16, 2.55), (-4.40, .30, 3.24), .19, .012, .35, A(1, .2, 0)), .01)
    # man in the sun hat, bent double, both fists on the rim
    with part(F, (-4.75, 2.8, -.06), (-2.85, 5.75, 3.15)) as G:
        b, W, J = man(G, (-3.98, 4.44, 1.82), (((-.05, -.80, -.45), (-.04, -.45, .80)), ((-.05, -.6, -.6), (-.12, -.64, .78)), ((-.05, -.5, -.8), (-.20, -.86, .52)), ((-.2, -.2, -1), (0, -1, .10)), ((-.62, -.10, -.72), (-.10, -1, .06))),
            {-1: ((-4.22, 3.98, 2.02), (-.6, .6, .1), (.1, -.25, -.8), (.6, -.2, -.1), (.9, 1.2, .8)), 1: ((-3.40, 3.88, 2.02), (.6, .6, .2), (0, -.3, -.8), (-.6, 0, 0), (.9, 1.2, .8))}, {-1: ((-4.02, 4.86, .46), (-.05, -1, .35), (0, -.85, -.50)), 1: ((-3.62, 5.38, .48), (0, -1, .1), (0, -.60, -.80))}, 2.06)
        loose(G, J, (.94, .96), .250, folds=(((.05, -.6, .85, .9, .045, .15), (.40, 2.4, .95, 1.5, .040, .13)), ((.05, .6, .80, -.9, .045, .15), (.35, -2.2, .95, -3.2, .042, .14)))); limbs(G); [muscles(G, J, d, 1.) for d in 'LR']; H = W(b.to('head', b.eye + A(0, .085, .045))); d = unit(A(-.62, -.10, -.72)); hu = unit(A(-.10, -1, .06) - d * .30)
        n = hu; e1 = unit(np.cross(n, d)); e2 = np.cross(n, e1); q = np.linspace(0, 2 * np.pi, 21)      # hat: a round crown, a soft brim, pushed back so that the face shows
        G.add(ell(H + n * .09, (.235, .255, .24), np.stack([e1, e2, n], 1)), .02); ring = lambda r, z, w: H + n * z + np.outer(np.sin(q), e1) * r + np.outer(np.cos(q), e2) * r * 1.1 + np.outer(w * np.sin(2 * q + .6), n); cloth(G, [ring(.20, .05, 0), ring(.29, .02, .01), ring(.37, -.03, .030)], .020, lines=[], ripple=.01, hem=.006, n=5, k=.01); G.add(tube(ring(.232, .06, 0), .030, .012, n, 2), .006)
    # man with his bare back to the street, one knee low
    with part(F, (-5.93, .75, -.06), (-4.1, 3.6, 3.1)) as G:
        b, W, J = man(G, (-5.02, 2.12, 1.40), (((.80, .50, 0), (0, -.45, .9)), ((.85, .40, -.1), (.03, -.68, .74)), ((.88, .35, -.2), (.12, -.62, .76)), ((.75, .50, -.4), (.35, .25, .8)), ((.62, .68, -.40), (.40, .30, .85))),
            {1: ((-4.72, 2.36, 1.98), (-.6, .3, -.5), (.35, .75, -.1), (.2, 0, -1), (.5, .7, .5)), -1: ((-4.60, 2.26, 1.92), (-.2, -1, -.4), (.4, .8, .1), (.2, 0, -1), (.5, .7, .5))}, {1: ((-5.10, 2.98, .48), (.55, .1, .35), (.15, .45, -.85)), -1: ((-5.40, 2.96, .36), (-.15, -.8, -.25), (.05, .75, -.65))}, 2.02)
        loose(G, J, (.94, .94), .255, folds=(((.05, .5, .85, -.8, .045, .15), (.40, 2.0, .95, 3.0, .040, .13)), ((.05, -.6, .80, .8, .045, .15), (.35, 2.6, .95, 1.7, .042, .14)))); limbs(G); hair(G, b, W, 21, 1.1, .4, 14, .034); [muscles(G, J, d, 1.1) for d in 'LR']
    # man behind the cart, leaning over the barrels
    with part(F, (-4.5, 1.8, .5), (-2.3, 4.2, 3.85)) as G:
        b, W, J = man(G, (-2.95, 2.52, 2.34), (((-.7, .3, -.2), (0, .30, .95)), ((-.6, .3, -.5), (-.1, .60, .78)), ((-.55, .2, -.7), (-.2, .84, .42)), ((-.4, 0, -.9), (-.3, .9, .1)), ((-.45, .10, -.85), (-.35, .85, .30))),
            {1: ((-3.62, 2.65, 2.98), (.1, -.4, .8), (-.7, .2, -.5), (0, 0, -1), (.5, .5, .5)), -1: ((-3.85, 3.35, 2.60), (-.2, 1, .1), (-.5, -.5, -.5), (0, 0, -1), (.5, .5, .5))}, {1: ((-2.95, 2.3, .75), (-1, 0, 0), (-1, 0, -.1)), -1: ((-3.0, 2.8, .75), (-1, 0, 0), (-1, 0, -.1))}); limbs(G); hair(G, b, W, 22, 1.05, -.4, 14, .034); [muscles(G, J, d, 1.) for d in 'LR']; lines(G, b, W, 1.1, 1.2)
    hooded(F); return F
def hooded(F):
    """A cowl hides brow and shoulders; the roped chest lies on his back and left shoulder; his left hand holds its upper edge, his right hand, across his breast, its lower side."""
    with part(F, (-4.75, -.45, 1.4), (-2.25, 2.6, 5.05)) as G:
        b, W, J = man(G, (-3.60, 1.06, 2.20), (((-.95, -.1, -.1), (-.1, 0, 1)), ((-.95, -.15, -.2), (-.18, 0, 1)), ((-.92, -.2, -.3), (-.25, -.02, .95)), ((-.9, -.2, -.5), (-.45, -.24, .8)), ((-.82, -.26, -.66), (-.57, -.02, .84))),
            {-1: ((-4.18, .36, 3.14), (-.45, .1, -1), (.12, -.20, 1), (1, .05, -.1), (.18, .22, .22)), 1: ((-3.02, .95, 3.72), (1, .5, -.2), (.15, .1, .9), (1, .1, .1), (.2, .3, .3))}, {1: ((-3.35, .9, .75), (-1, 0, 0), (-1, 0, -.1)), -1: ((-3.35, 1.4, .75), (-1, 0, 0), (-1, 0, -.1))}, edit=small_hand('R', 1.5)); b.bones = b.keep
        u, v = unit(A(.12, -.96, -.25)), unit(A(.52, -.18, .80)); R = turned(u, v); a, h, t = .79, .42, .32; c = A(-3.34, .92, 4.17); G.add(solid(c, (a, h, t), R, .05), .008); G.add(solid(c + R[:, 2] * .13, (a - .025, h + .005, .012), R, .01), .006)      # chest with the line of its lid
        for i in range(4): x = .10 + .072 * i; G.add(tube([c + R @ A(x, y, z) for y, z in ((h + .09, t - .25), (h + .035, t - .07), (h - .02, t + .035), (h - .15, t + .04 - .01 * i), (h - .22, t + .025))], [.050, .046, .040, .036, .026]), .010)      # fingers of his other hand over the upper edge
        for s in (-.02,): q = [c + R @ A(s, y, z) for y, z in ((-h, -t - .01), (-h, t + .01), (h, t + .01), (h, -t - .01), (-h, -t - .01))]; [rope(G, [i, j], .022, .10) for i, j in zip(q, q[1:])]
        for z in (t + .01, -t - .01): rope(G, [c + R @ A(.04 - a, 0, z), c + R @ A(a - .04, 0, z)], .022, .10)
        # cowl: rings from the peak round the face to the shoulders
        Hd = lambda *p: W(b.to('head', b.eye + A(*p))); a = np.linspace(-2.45, 2.45, 15)
        hood = [[Hd(np.sin(t) * w, y0 - np.cos(t) * 0 + dy, z0 + np.cos(t) * hh) for t in a] for y0, dy, w, z0, hh in ((-.030, 0, .100, .008, .094), (.022, 0, .124, .010, .136), (.09, 0, .130, .015, .172), (.15, 0, .112, .02, .160), (.20, 0, .070, .03, .12), (.225, 0, .015, .03, .03))]
        cloth(G, hood, .020, lines=[(.22, .30, .035, .10, 0), (.78, .68, .035, .11, 0)], flip=1, n=8, k=.012); G.add(tube([p for p in hood[0]], .032, .024, None, 3), .010); G.add(tube([Hd(0, .07, .12), Hd(0, .11, .17), Hd(0, .16, .205)], [.20, .14, .05]), .08)
        nk, sL, sR, ch = J('neck'), J('upperL'), J('upperR'), J('chest'); up = unit(nk - ch); fr = A(-.95, -.15, -.2); G.add(tube([sR + up * .02, nk + up * .02, sL + up * .02], [.17, .19, .17], [.16, .18, .16], None, 4), .06)
        garb(G, [nk + up * .14, nk - up * .10, ch - up * .05, J('pelvis'), J('pelvis') - Z * .7], [(.24, .26), (.50, .40), (.46, .40), (.47, .43), (.50, .46)], ((.15, .9, .9, .1, .06, .20), (.15, -1.0, .8, -.2, .05, .18), (.3, 2.2, .95, 1.2, .05, .2)), fr, .03, k=.02); limbs(G); lines(G, b, W, 1.2, 1.0)
        for d, r_ in (('R', .235), ('L', .20)):      # one wide sleeve each, from the shoulder over the elbow to the wrist
            s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); garb(G, [s, s + (e - s) * .55, e, e + (w - e) * .45, e + (w - e) * .86], [r_ * .8, r_ * 1.02, r_ * .98, r_ * .92, r_ * .78], ((.02, -.8, .42, .7, .055, .17), (.42, 2.3, .62, 3.9, .045, .10), (.55, 1.3, .98, .0, .050, .15)), e - (s + w) / 2, .03, k=.03, taut=12)
        garb(G, [nk + up * .18, nk + up * .04, nk - up * .14, nk - up * .34], [(.27, .15), (.40, .28), (.52, .38), (.48, .38)], ((.1, .3, .9, 1.1, .05, .17), (.1, -.4, .85, -1.2, .05, .17)), fr, hit=False, k=.03)      # the cowl's cape
        T = lambda q, w, k=.008, **kw: G.add(tube([Hd(*x) for x in q], np.asarray(w) * 1.95, None, None, 4), k, **kw)      # full beard in broad locks
        for x, l, w in ((0, .100, .028), (.022, .092, .026), (-.022, .096, .026), (.043, .074, .023), (-.043, .078, .023), (.060, .058, .019), (-.060, .060, .019)): T([(x, -.022 + 9 * x * x, -.066), (x * 1.05, -.046 + 9 * x * x, -.098), (x * .75, -.050 + 7 * x * x, -.075 - l * .7), (x * .5, -.040 + 6 * x * x, -.075 - l)], [w, w * 1.1, w * .8, w * .2])
        for x in (.011, -.011, .033, -.033): T([(x, -.066 + 9 * x * x, -.080), (x * .8, -.074 + 7 * x * x, -.125), (x * .5, -.060, -.160)], [.003, .006, .002], .004, sub=True)
        for x in (1, -1): T([(x * .004, -.040, -.050), (x * .022, -.034, -.056), (x * .036, -.018, -.076)], [.007, .009, .004], .004)

def horse(h=.02):
    """Heavy work horse stepping south, head low and turned a little to the street."""
    F = Field((-5.95, -4.85, -.06), (-3.0, 1.35, 3.45), h); ground(F, (-5.88, -3.30), (-2.95, .42), 'n'); xc = -4.93
    T = lambda p, w, t=None, n=None, k=.02, m=6, **kw: (sheets(F, tube(p, w, t, n, 14), k, **kw) if k > .1 else F.add(tube(p, w, t, n, m), k, **kw)); E = lambda c, r, k=.02, R=None, **kw: (sheets if k > .1 else Field.add)(F, ell(c, r, R), k, **kw)
    whole = F; F, sl = window(F, (-5.90, -4.60, .90), (-3.95, .80, 3.44))      # the trunk in its own box: T and E work on it until it is joined
    B = np.array([(.10, 2.22, .34, .30), (-.18, 2.16, .55, .52), (-.50, 2.10, .61, .60), (-1.0, 2.09, .59, .62), (-1.5, 2.08, .62, .63), (-2.05, 2.13, .75, .58), (-2.55, 2.17, .78, .54), (-2.95, 2.15, .54, .44)]); T(np.column_stack([np.full(len(B), xc), B[:, :2]]), B[:, 2], B[:, 3], X, .18)
    N = np.array([(xc, -2.35, 2.40, .66, .46), (-4.92, -2.85, 2.53, .62, .41), (-4.88, -3.30, 2.58, .57, .37), (-4.84, -3.74, 2.50, .50, .33), (-4.82, -4.00, 2.32, .39, .27)]); T(N[:, :3], N[:, 3], N[:, 4], X, .16)
    for d in (1, -1):
        s = lambda x, y, z: (xc + d * x, y, z); E(s(.30, -2.42, 2.12), (.22, .40, .62), .14); E(s(.24, -2.88, 1.85), (.24, .24, .34), .12); E(s(.28, -.28, 2.02), (.32, .50, .58), .16); E(s(.24, .02, 2.12), (.20, .26, .40), .12)
    E((xc, -2.25, 1.76), (.48, .75, .46), .14); E((xc, -1.10, 1.80), (.60, .95, .44), .18); T([(-5.24, -2.62, 2.15), (-5.33, -2.36, 1.75)], [.40, .36], [.20, .22], X, .12); calm(F, .022); whole.d[sl] = np.minimum(whole.d[sl], F.d); F = whole
    # legs: near fore back, off fore bent on its toe, near hind far back, off hind forward
    T([(-5.28, -2.42, 2.0), (-5.36, -2.18, 1.62)], [.42, .30], [.22, .21], X, .14); foreleg(F, (-5.36, -2.18, 1.62), (-5.42, -1.88, 1.06), (-5.45, -1.47, .47), (-5.47, -1.70, .15), X, 1.70, .06)
    T([(-4.62, -2.62, 1.98), (-4.62, -2.84, 1.66)], [.40, .31], [.22, .21], X, .14); foreleg(F, (-4.62, -2.80, 1.66), (-4.64, -3.10, 1.27), (-4.69, -2.74, .56), (-4.73, -3.00, .17), X, 1.70, .06, down=(0, .16, -1))
    T([(-5.25, -.22, 2.0), (-5.30, -.26, 1.62)], [.50, .36], [.25, .24], X, .14); hindleg(F, (-5.30, -.26, 1.64), (-5.34, .50, 1.12), (-5.36, .74, .50), (-5.38, .43, .15), X, 1.60, .07)
    T([(-4.60, -.30, 2.0), (-4.58, -.42, 1.60)], [.50, .36], [.25, .24], X, .14); hindleg(F, (-4.58, -.42, 1.62), (-4.56, .20, 1.10), (-4.58, -.14, .52), (-4.60, -.42, .24), X, 1.60, .07)
    for x, y, z in ((-5.47, -1.72, .19), (-4.73, -3.02, .21), (-5.38, .40, .19), (-4.60, -.44, .28)): E((x, y, z - .15), (.38, .46, .15), .10)      # the rock rises 4 cm over every sole
    # head on a copy, so that its upright ears can be left out; own ears point forward
    a0, n0 = A(-4.82, -4.02, 2.66), A(-5.10, -3.44, 1.45); left = unit(A(.95, .28, .10)); G, sl = window(F, (-5.9, -4.8, .9), (-3.9, -2.9, 3.4)); P, L = head(G, a0, n0, left, .0, .05, 1.35); ax = unit(n0 - a0); t = sum((g.reshape([-1 if i == j else 1 for j in range(3)]) - f4(a0[i])) * f4(ax[i]) for i, g in enumerate(G.ax)); G.d = np.maximum(G.d, -t - f4(.03)); q = np.maximum(f4(.10) - np.abs(F.d[sl] - G.d), 0); F.d[sl] = np.minimum(F.d[sl], G.d) - q * q * f4(2.5); del G, t, q
    f_ = unit(P(0, 1, 0) - P(0, 0, 0)); s_ = unit(P(0, 0, 1) - P(0, 0, 0)); T([P(.55, .15, 0), P(.85, .13, 0), P(1.12, .10, 0)], np.array([.16, .14, .15]) * L, np.array([.06, .06, .06]) * L, f_, .05); H_ = np.stack([ax, f_, s_], 1); E(P(.42, -.13, 0), np.array((.35, .275, .250)) * L, .06, H_); T([P(.62, -.16, 0), P(.9, -.12, 0), P(1.16, .0, 0)], np.array([.185, .180, .200]) * L, np.array([.14, .130, .150]) * L, f_, .05); [E(P(.46, -.13, d * .150), np.array((.21, .19, .075)) * L, .05, H_) for d in (1, -1)]      # broad Roman nose, deep jaw
    for d in (1, -1): e = [P(.02, .06, d * .19), P(.02, .18, d * .24), P(.01, .29, d * .26), P(-.02, .39, d * .245)] if d > 0 else [P(.0, .05, -.20), P(-.10, .15, -.27), P(-.20, .24, -.31), P(-.31, .32, -.31)]; q = unit(ax * (.55 if d > 0 else .25) + s_ * d * (.75 if d > 0 else .6) + f_ * (0 if d > 0 else .6)); T(e, np.array([.080, .092, .068, .010]) * L, np.array([.065, .056, .040, .010]) * L, q, .03); T([x + q * .045 * L for x in e[:1] + e[1:]], np.array([.03, .056, .040, .006]) * L, np.array([.02, .042, .030, .005]) * L, q, .010, sub=True)
    # muscles in big planes: a well-fed horse shows no ribs
    for d in (1, -1):
        s = lambda y, z, off=0.: march(F, [(xc + d * .95, y, z)], (-d, 0, 0))[0] + A(d * off, 0, 0); M_ = lambda q, w, off, k, **kw: T([s(*c, o * (.62 if np.ndim(off) == 0 and off < 0 else 1)) for c, o in zip(q, np.broadcast_to(off, len(q)))], np.array(w) * (1.1 if kw else 1), k=k * (1.1 if kw else .75), **kw)
        M_([(-2.35, 2.72), (-2.25, 2.35), (-2.42, 1.98)], [.10, .16, .10], -.085, .12); M_([(-2.02, 2.55), (-1.93, 2.20), (-2.02, 1.72)], [.01, .030, .012], [.018, .014, .02], .11, sub=True); M_([(-2.08, 2.12), (-2.14, 1.90), (-2.28, 1.66)], [.09, .14, .08], -.09, .10); M_([(-2.45, 2.12), (-2.42, 1.86), (-2.30, 1.56)], [.008, .022, .010], [.014, .012, .016], .08, sub=True)      # flat shoulder blade, upper arm, the hollow between
        M_([(-2.24, 1.58), (-2.12, 1.38), (-1.98, 1.20)] if d < 0 else [(-2.86, 1.58), (-2.98, 1.46), (-3.06, 1.36)], [.05, .075, .03], -.045, .05)
        M_([(-.62, 2.36), (-.68, 2.08), (-.62, 1.78)], [.03, .06, .03], .012, .12, sub=True); M_([(-.52, 2.56), (-.44, 2.48), (-.34, 2.50)], [.05, .08, .05], -.05, .09); M_([(-.12, 2.42), (-.22, 2.10), (-.30, 1.74)], [.10, .17, .10], -.11, .12)      # flank, hip bone, haunch
    T([(-5.34, -.55, 1.55), (-5.1, -.80, 1.50), (-4.95, -1.2, 1.50)], [.05, .06, .04], k=.10)      # fold of skin from the stifle to the belly
    T([(xc, -3.02, 2.0), (xc, -3.0, 1.75), (xc, -2.85, 1.48)], [.015, .035, .02], [.05, .07, .05], (0, 1, 0), .07, sub=True); [T([(xc + d * .22, -2.98, 1.92), (xc + d * .20, -2.96, 1.70), (xc + d * .24, -2.80, 1.52)], [.09, .13, .09], k=.09) for d in (1,)]      # breast
    # collar: stuffed roll, the hames before it, strap over it; ropes
    ring = [A(xc + x, y, z) for x, y, z in ((0, -2.48, 3.10), (-.30, -2.52, 2.98), (-.50, -2.60, 2.68), (-.57, -2.72, 2.32), (-.50, -2.90, 1.98), (-.28, -3.08, 1.78), (0, -3.14, 1.72), (.28, -3.08, 1.78), (.50, -2.90, 1.98), (.57, -2.72, 2.32), (.50, -2.60, 2.68), (.30, -2.52, 2.98), (0, -2.48, 3.10))]; c0 = A(xc, -2.78, 2.42); v = np.array([unit(p - c0) for p in ring]); q = march(F, np.array(ring) + v * .25, -v, .0); q = np.where((np.linalg.norm(q - c0, axis=1) > np.linalg.norm(np.array(ring) - c0, axis=1) * .8)[:, None], q, ring); av = A(0, -.93, -.37)
    T(q + v * .05 - av * .04, [.12] * 2 + [.170] * 3 + [.145] * 3 + [.170] * 3 + [.12] * 2, None, None, .012); T(q + v * .03 + av * .155, .058, k=.010); T(q + v * .17 + av * .06, .045, .055, v, .015, sub=True); T(q + v * .105 + av * .085, .026, .022, k=.008); T(q + v * .02 - av * .16, .045, .030, k=.012)
    T([q[0] + A(0, 0, .02), q[0] + A(-.02, .02, .16), q[0] + A(-.05, -.05, .20)], [.09, .07, .03], k=.03)
    kn = A(-5.62, -2.70, 2.06); rope(F, [kn + A(0, .06, -.01), (-5.70, -1.9, 1.95), (-5.70, -.9, 1.82), (-5.62, -.12, 1.72)], .054, .20); [T([kn + A(-.02, .10 * np.cos(a) * .8 + o, .10 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)], .034, k=.008) for o in (-.045, .03)]; T([kn + A(0, 0, .09), kn + A(.02, -.10, .02), kn + A(.08, -.17, -.10)], .034, k=.010); T([kn + A(.05, -.08, .02), kn + A(.09, -.03, .3), kn + A(.17, .06, .56)], .030, .016, X, .01)
    mane(F, P, L, f_, s_); bridle(F, P, L, f_, s_, ax)
    # tail, drawn together and turned in at its end
    tc = spline([(-4.95, .12, 2.62), (-4.97, .34, 2.46), (-5.02, .50, 2.12), (-5.07, .60, 1.75), (-5.10, .56, 1.42), (-5.16, .38, 1.24), (-5.22, .16, 1.28)], 5); u = np.linspace(0, 1, len(tc)); T(tc[::5], [.08, .12, .16, .18, .16, .11, .05], k=.03); g = np.random.default_rng(5)
    for i in range(10): a = i * 2.39996; rr = .72 + .25 * (i % 3) / 2; f = np.minimum(u * g.uniform(.85, 1.), 1); c = np.stack([np.interp(f, u, tc[:, j]) for j in range(3)], 1); w = np.interp(f, [0, .25, .6, .85, 1], [.08, .16, .21, .17, .08]) * rr; b_ = a + 1.1 * f + .3 * np.sin(8 * f); T(c + np.stack([np.cos(b_) * w, np.sin(b_) * w * .9, .25 * np.sin(b_) * w], 1), np.interp(f, [0, .2, .7, 1], [.035, .070, .070, .012]), k=.010, m=3)
    for f, t in (((-5.45, -1.47, .47), (-5.47, -1.70, .15)), ((-4.69, -2.74, .56), (-4.73, -3.00, .17)), ((-5.36, .74, .50), (-5.38, .43, .15)), ((-4.58, -.14, .52), (-4.60, -.42, .24))): fetlock(F, A(*f), A(*t))
    return F
def fetlock(F, f, t):
    """Long hair of a heavy horse from the back and sides of the fetlock over the hoof."""
    g = np.random.default_rng(int(abs(f[1]) * 1000)); fw = unit(A(t[0] - f[0], t[1] - f[1], 0)); sd = np.cross(Z, fw); g0 = t[2] - .02
    for i in range(9):
        a = np.pi + (i - 4) * .52 + g.uniform(-.12, .12); o = fw * np.cos(a) + sd * np.sin(a); b = A(f[0], f[1], 0) + fw * .06; lo = f[2] + (max(g0, .13) + .05 - f[2]) * g.uniform(.72, 1.0); q = [f + o * .105 + Z * .12, f * (1, 1, 0) + o * .165 + Z * (f[2] * .75 + lo * .25), b + o * .195 + Z * (f[2] * .3 + lo * .7), b + o * .205 + fw * .03 + Z * lo]; F.add(tube(q, [.045, .066, .056, .012], [.014, .020, .020, .010], o, 4), .010)
def mane(F, P, L, f_, s_):
    """Heavy locks from the crest over the street side of the neck, short ones on the other side, a forelock."""
    g = np.random.default_rng(8); crest = spline([(-4.93, -2.66, 3.06), (-4.91, -2.95, 3.11), (-4.88, -3.34, 3.10), (-4.85, -3.72, 2.96), (-4.83, -4.04, 2.68)], 8); u = np.linspace(0, 1, len(crest)); at = lambda s: A(*[np.interp(s, u, crest[:, i]) for i in range(3)])
    F.add(tube(crest[::4], [.05, .07, .08, .08, .07, .07, .06, .05, .05][:len(crest[::4])]), .04)
    todo = []
    for d, m, ln, w, lay in ((-1, 17, .98, .125, 0), (1, 15, .66, .110, 0), (-1, 16, .74, .115, 1), (1, 13, .42, .100, 1), (-1, 14, .48, .105, 2)):      # shingles: every layer covers the roots of the longer one below, all flow the same way
        for i in range(m):
            e = .19 + (i + .5 * (1 + lay % 2) + g.uniform(-.5, .5)) / (m + .5) * .76; c = at(e) + A(0, g.normal(0, .012), g.uniform(-.03, .01)); n = ln * g.uniform(.80, 1.15) * np.interp(e, [.1, .28, .5, .86], [.40, .85, 1.1, .66]); t = np.linspace(0, 1, 7); y, z = c[1] + n * (.50 * t - .13 * np.sin(np.pi * t) - .05 * np.sin(2 * np.pi * t)), c[2] + .02 - n * t ** 1.2 * .85
            q = march(F, np.stack([c[0] + d * (.04 + .95 * t ** .5), y, z], 1), (-d, 0, 0)); q[:, 0] = np.where(np.abs(q[:, 0] - c[0]) > .88, c[0] + d * .60, q[:, 0]) + d * (.006 + .010 * lay * (1 - .5 * t)); q[0] = c + A(d * .02, 0, .015 + .006 * lay); todo.append((q, w * g.uniform(.85, 1.3), (d, 0, .3), .012))
    for q in todo: lock(F, *q)      # laid only now: every lock was fitted to the bare neck
    todo = []
    for i, a in enumerate(np.linspace(-.17, .17, 11)): n = .50 - 6 * a * a + g.uniform(-.08, .05); b = a * .95 + g.uniform(-.02, .02); todo.append((march(F, np.array([P(-.12, .34, a * .6), P(.03, .45, a), P(.03 + n * .5, .52, b), P(.03 + n, .52, b * .8)]), -f_, .004 + .008 * (i % 2)), .080, f_, .012))
    for q in todo: lock(F, *q)      # forelock: fine strands down the forehead, fitted to it before any is laid
def lock(F, path, w, out, k=.008):
    """One broad flat lock of hair lying along path, thick at the root, pointed, with two carved grooves; out = away from the skin."""
    p = spline(path, 4); s = np.linspace(0, 1, len(p)); W = w * np.interp(s, [0, .35, .7, 1], [.35, 1, .80, .08]); out = unit(out); q = np.cross(np.gradient(p, axis=0), out); q /= np.linalg.norm(q, axis=1)[:, None]; F.add(tube(p, W, W * .13 + .006, out, 2), k)
    for o in (-.34, .22): j = slice(1, int(len(p) * .85)); F.add(tube((p + q * (W * o)[:, None] + out * (W * .12 + .006)[:, None])[j], np.interp(s, [0, .3, .8, 1], [.003, .007, .006, .002])[j], None, None, 2), .004, sub=True)
def bridle(F, P, L, f_, s_, ax):
    """Head-piece, brow band, cheek straps with buckles, square blinkers, noseband, bit ring."""
    I = lambda q: march(F, np.array([P(a, f * 1.9, s * 1.9) for a, f, s in q]), np.array([P(a, .02, 0) - P(a, f * 1.9, s * 1.9) for a, f, s in q]))
    def band(q, w, t=.024): p = I(q); n = F.grad(p); p = p + n * .008; F.add(tube(p, w, t, n, 3), .005); return p, n
    for d in (1, -1):
        p = band([(.10, .10, d * .16), (.12, -.02, d * .19), (.18, -.16, d * .19), (.28, -.28, d * .12)], .036); band([(.10, .16, d * .12), (.24, .12, d * .18), (.45, -.05, d * .20), (.68, -.10, d * .17), (.94, -.08, d * .14)], .036)
        q = band([(.92, -.16, d * .06), (.92, -.05, d * .13), (.90, .08, d * .14), (.89, .17, d * .11), (.88, .22, d * .05), (.88, .23, 0)], .055); band([(.22, .18, d * .16), (.21, .25, d * .13), (.20, .28, d * .06), (.20, .29, 0)], .036)
        c = I([(.48, .07, d * .2)])[0] + s_ * d * .10; o = unit(f_ - s_ * d * .40); R = np.stack([ax, o, np.cross(ax, o)], 1); F.add(solid(c, (.18, .145, .024), R, .022), .008); F.add(solid(c, (.145, .110, .034), R, .02), .008); [F.add(tube([I([(a, .03, d * .19)])[0], c + ax * (a - .50) * .8 - o * .06 - s_ * d * .025], .018), .01) for a in (.36, .62)]      # blinker, square, free of the head on two stays
        c = I([(1.00, -.05, d * .14)])[0] + s_ * d * .02; F.add(tube([c + (ax * np.cos(a) + f_ * np.sin(a)) * .062 for a in np.linspace(0, 2 * np.pi, 13)], .018), .004)
        n = I([(1.14, .10, d * .10), (1.19, .075, d * .13), (1.22, .03, d * .12)]); F.add(tube(n + s_ * d * .012, [.030, .036, .024]), .03); F.add(tube(n + s_ * d * .030, [.012, .030, .014]), .012, sub=True)      # nostril

def front(h=.02):
    """Man in hat, blouse and apron with a rope between his fists; a youth in a long apron behind him; a third man bent over them both, his arm across to the youth's hip; the stone table with a jar; a tub."""
    F = Field((-4.75, -6.0, -.06), (-1.45, -2.05, 3.95), h); ground(F, (-4.29, -5.36), (-1.65, -3.28), 'n')
    F.add(solid((-3.0, -3.42, .84), (.78, .45, .90), None, .025), .01); F.add(solid((-3.0, -3.42, 1.77), (.81, .48, .065), None, .02), .006); F.add(solid((-3.1, -3.92, .58), (.68, .30, .07), None, .03), .01)      # table of stone, step
    F.add(cone((-1.92, -4.62, .08), (-1.92, -4.62, .95), .23, .285, edge=.04), .02); F.add(cone((-1.92, -4.62, .90), (-1.92, -4.62, 1.0), .24, .245), .02, sub=True)
    p = A(-3.52, -3.62, 1.82); F.add(tube([p, p + Z * .10, p + Z * .20, p + Z * .27, p + Z * .38], [.10, .135, .12, .05, .045]), .008); F.add(ell(p + Z * .42, (.07, .07, .055)), .008)      # jar on the table
    for x, y, z in ((-4.02, -4.10, .03), (-2.94, -4.94, .02)): F.add(ell((x, y, z), (.24, .28, .13)), .06)      # the rock comes up to both feet of the man with the rope
    bent(F); youth(F); hatman(F); return F
def bent(F):
    """Third man: his back arches over the hatted man, his long bare left arm reaches down to the youth's hip."""
    with part(F, (-4.55, -5.6, .9), (-1.75, -2.06, 3.94)) as G:
        b, W, J = man(G, (-3.20, -2.90, 2.34), (((-.55, -.80, 0), (-.05, -.25, 1)), ((-.75, -.50, -.35), (-.10, -.62, .80)), (np.cross((.22, -.96, .62), (-.24, -.62, .75)), (-.24, -.62, .75)), ((-.5, -.5, -.8), (-.50, -.62, -.50)), ((.0, -.25, -.97), (-.45, -.85, .02))),
            {-1: ((-3.72, -3.72, 2.42), (-.9, .5, -.3), (.6, -.6, -.3), (.2, 0, -.8), (.5, .6, .5)), 1: ((-2.70, -5.10, 2.08), (.2, -1, .6), (.10, -.55, -.80), (-.6, .5, -.2), (.35, .45, .35), .05)}, {1: ((-3.0, -2.75, .7), (0, -1, 0), (0, -1, -.1)), -1: ((-3.4, -2.75, .7), (0, -1, 0), (0, -1, -.1))}, 2.06,
            dict(nose=1., big=1.10, bridge=.12, long=.004, cheekw=1.03, jaww=1.05, bone=.005, hollow=.006, socket=.006, brow=.006, fold=.002, chin=.005, cord=.004), (('upper', 1.48), ('fore', 1.42), ('chest', 1.12), ('spine', 1.12)), edit=lambda b: b.long.update({**{k + 'L': 1.40 for k in ('upper', 'upper2', 'fore', 'fore2')}, 'clavL': 2.6, 'clavR': 1.5, 'spine': 1.1}))
        nk, ch, pv, sL, sR = J('neck'), J('chest'), J('pelvis'), J('upperL'), J('upperR'); u = unit(nk - ch); back = unit(np.cross(sL - sR, u)); back = back if back[2] > 0 else -back; breeches(G, J, (.9, .9), .26, sash=False)
        sheets(G, tube([sR + back * .02, nk + back * .10 - u * .04, sL + back * .03], [.20, .24, .19], [.17, .21, .17], back, 6), .08); T_ = [(.26, .26), (.62, .40), (.58, .42), (.46, .40)]
        garb(G, [nk + u * .05, nk - u * .16, ch, pv + (ch - pv) * .1], T_, ((.05, 2.6, .8, 1.9, .06, .20), (.1, -2.7, .9, -1.9, .06, .22), (.35, 3.3, .98, 2.7, .045, .16), (.2, -.9, .9, -.3, .05, .18)), -back, k=.02); limbs(G); sleeve(G, J, 'R', 1.12, .215, SLEEVE + ((.70, 2.6, .92, 4.0, .04, .08),))
        s, e = sL, J('foreL'); d = unit(e - s); [cuff(G, s + d * x, d + back * y, .235, w, .045, .03, .015, i) for i, (x, y, w) in enumerate(((.02, .25, .070), (.10, -.1, .060), (.17, .2, .055)))]; muscles(G, J, 'L', 1.8); hair(G, b, W, 45, .92, .5, 14, .046); lines(G, b, W, 1.2, 1.4)
def youth(F):
    with part(F, (-3.4, -5.7, -.06), (-1.46, -3.4, 3.94)) as G:
        S = A(-.32, -.95, 0); b, W, J = man(G, (-2.58, -4.14, 1.98), ((S, (0, 0, 1)), (S, (-.03, .02, 1)), (S, (-.04, -.02, 1)), ((-.2, -.95, -.2), (-.05, -.40, .90)), ((-.10, -.86, -.62), (-.05, -.60, .78))),
            {1: ((-2.42, -4.68, 2.60), (.8, .1, -.7), (-.90, -.10, .12), (-.1, .95, 0), (.7, .8, .6)), -1: ((-3.0, -3.86, 2.06), (-.6, .6, 0), (0, -.2, -1), (.7, 0, 0), (.3, .4, .3))}, {1: ((-2.36, -4.40, .36), (.1, -1, 0), (.15, -1, -.25)), -1: ((-2.72, -4.36, .36), (-.2, -1, 0), (-.3, -1, -.25))}, 2.0,
            dict(nose=.75, big=.98, bridge=.05, cheekw=1.06, jaww=1.10, cheek=.006, socket=.004, brow=.003, chin=.002), (('upper', 1.10), ('fore', 1.10), ('chest', 1.05), ('neck', 1.08)), 1.22, edit=lambda b: b.long.update({'neck': .55}))
        for d in 'LR': kn, an = J('shin' + d), J('foot' + d); garb(G, [kn, (kn + an) / 2, an + (an - kn) * .04], [.20, .20, .20], ((.35, -1.2, .75, .9, .05, .13), (.7, 1.4, .95, -.6, .045, .10)), S, .05); ft = J('foot' + d); G.add(ell(ft + A(-.02, -.18, -.12), (.13, .26, .11)), .05)      # wide trousers, shoes
        c = lambda z, x=0., y=0.: A(-2.56 + x, -4.14 + y, z); G.add(tube([c(2.40), c(2.0), c(1.5)], [.30, .36, .36], [.22, .28, .28], (0, 1, 0)), .05)
        garb(G, [c(2.42), c(2.05), c(1.4, .05, -.02), c(.70, .16, -.06)], [(.37, .29), (.44, .37), (.56, .47), (.82, .64)], ((.10, .25, 1.12, .75, .095, .34), (.05, -.45, 1.12, -.75, .075, .30), (.22, 1.5, 1.12, 1.45, .085, .34)), S, hit=False, th=.018, hem=.014)      # three long folds from the waist to the hem
        a = np.linspace(0, 2 * np.pi, 15); [G.add(tube(march(G, np.stack([-2.56 + .6 * np.sin(a), -4.14 - .6 * np.cos(a), z + .04 * np.sin(a + 1)], 1), np.stack([-np.sin(a), np.cos(a), 0 * a], 1), .012), w, .024, None, 3), .010) for z, w in ((2.43, .050), (2.35, .034))]
        limbs(G); muscles(G, J, 'L', .85); hair(G, b, W, 51, 1.38, .9, 13, .036); lines(G, b, W, .8, .4)
def hatman(F):
    with part(F, (-4.74, -5.95, -.06), (-2.45, -3.3, 2.95)) as G:
        l, up_ = unit(A(.77, -.60, -.14)), unit(A(-.40, -.60, .70)); S = unit(A(-.62, -.78, 0)); fr = np.cross(l, up_); b, W, J = man(G, (-3.22, -4.25, 1.62), ((S + A(0, 0, -.1), (-.26, -.34, .90)), (S + A(0, 0, -.4), (-.38, -.54, .75)), (fr, up_), (S + A(0, 0, -1.), (-.58, -.72, .10)), ((-.60, -.45, -.66), (-.24, -.70, .66))),
            {-1: ((-4.06, -3.84, 1.68), (-.5, .6, .1), (.05, .02, -1), (.5, -.5, 0), (1.1, 1.3, .9)), 1: ((-3.24, -4.92, 1.50), (.9, -.3, .2), (-.75, .35, -.45), (-.2, .3, .9), (1.1, 1.3, .9))}, {-1: ((-4.04, -3.92, .26), (-.80, -.55, .1), (-.35, -.80, -.24)), 1: ((-2.96, -4.78, .28), (.05, -1, .1), (.10, -.95, -.25))}, 1.98,
            dict(nose=1., big=1.12, bridge=.10, cheekw=1.05, jaww=1.12, bone=.005, hollow=.004, socket=.005, brow=.005, fold=.002, chin=.006, cord=.004), edit=lambda b: b.long.update({'clavL': 1.35, 'clavR': 1.35}))
        breeches(G, J, (1.90, 1.90), .205, sash=False, roll=False, folds=(((.04, .9, .42, -.6, .040, .16),) + BELOW, ((.05, -.5, .50, .9, .035, .17), (.55, 2.2, .93, 3.3, .035, .10), (.72, 3.9, .92, 2.7, .030, .07))))
        for d in 'LR':      # trousers crumpled over the shin and tied above the ankle
            an, kn = J('foot' + d), J('shin' + d); u = unit(kn - an); q = np.linspace(0, 4 * np.pi, 25); e1 = unit(np.cross(u, X)); e2 = np.cross(u, e1); v = np.outer(np.sin(q), e1) + np.outer(np.cos(q), e2); G.add(tube(march(G, an + np.outer(np.linspace(.09, .15, 25), u) + v * .30, -v, .006), .022, .017, v, 2), .006)
        nk, ch, pv = J('neck'), J('chest'), J('pelvis'); u = unit(nk - ch); f = unit(np.cross(l, u)); sL, sR = J('upperL'), J('upperR'); G.add(tube([sR - f * .02, nk - u * .06 - f * .06, sL - f * .02], [.15, .20, .15], [.14, .17, .14], f, 6), .07)
        garb(G, [nk + u * .0, nk - u * .16, ch, pv + (ch - pv) * .62, pv + (ch - pv) * .36], [(.24, .24), (.58, .42), (.56, .47), (.50, .45), (.37, .34)], ((.06, .95, .98, .20, .055, .13), (.06, -1.0, .98, -.24, .055, .13), (.30, 1.5, 1.05, .60, .055, .13), (.32, -1.5, 1.05, -.62, .050, .12), (.2, 2.6, .9, 2.0, .05, .2), (.2, -2.7, .9, -2.1, .05, .2)), f, .045, k=.012, taut=25)
        v = [nk - u * .02 + f * .26, nk - u * .16 + f * .33, ch + (nk - ch) * .36 + f * .40]; G.add(tube(march(G, np.array(v) + f * .25, -f, 0), [.10, .070, .012], [.055, .045, .015], l, 5), .012, sub=True)      # shirt open to the breastbone
        for d in (1, -1): p = [nk + u * .05 + l * d * .17 + f * .02, nk - u * .06 + l * d * .16 + f * .28, ch + (nk - ch) * .52 + l * d * .08 + f * .40, ch + (nk - ch) * .28 + l * d * .01 + f * .42]; p = march(G, np.array(p) + f * .2, -f, .014); G.add(tube(p, [.06, .075, .055, .015], .020, f + l * d * .4, 4), .006)
        # apron: waist band, one sheet over belly and thighs
        w = pv + (ch - pv) * .34; a = np.linspace(-1.75, 1.75, 11); l0 = unit(A(l[0], l[1], 0)); rows = []
        for t in (0, .18, .40, .62, .84): c = w - Z * t + S * .04 * t; v = np.outer(np.sin(a), l0) + np.outer(np.cos(a), S); d = np.linalg.norm(march(G, c + v * .7, -v, .0) - c, axis=1); hang = .33 - .02 * t; d = np.where(d < .68, np.maximum(d, hang * (t > 0)), hang) + .03; d = np.convolve(np.pad(d, 1, 'edge'), (.25, .5, .25), 'valid'); g2 = c + v * d[:, None]; g2[:, 2] += .05 * t * np.abs(np.sin(a)) ** 3; rows.append(g2)
        cloth(G, rows, .020, lines=[(.30, .14, .035, .09, .1), (.72, .88, .035, .09, .1)], seed=65, flip=-1, n=14, hem=.012, k=.010)      # one heavy smooth sheet
        q = np.linspace(0, 2 * np.pi, 17); v = np.outer(np.sin(q), l0) + np.outer(np.cos(q), S); G.add(tube(march(G, w + v * .6, -v, .012), .026, .018, v, 3), .006); limbs(G); [sleeve(G, J, d, .86, .205) for d in 'RL']; [muscles(G, J, d, 1., False) for d in 'LR']; lines(G, b, W, 1.1, 1.2)
        # soft felt hat with a pinched crown; the cloth from its brim falls over neck and shoulders
        H = lambda *p: W(b.to('head', b.eye + A(*p))); R = b.rot_of('head'); q = np.linspace(0, 2 * np.pi, 19); T = lambda p, r, k, t=None, n=None, **kw: G.add(tube([H(*x) for x in p], r, t, n, 4), k, **kw)
        G.add(tube([H(0, .085, .030), H(.006, .092, .062), H(.024, .118, .098), H(.044, .150, .126), H(.052, .172, .132)], [.232, .214, .128, .058, .018], [.258, .236, .135, .055, .018], R[:, 1], 6, info=True), .03, disp=lambda X_, Y, Z_, U: (.020 * np.sin(4 * U[1] + 9 * U[0] + 1) + .012 * np.sin(7 * U[1] - 14 * U[0])).astype(f4))      # crumpled felt drawn up to a limp point that falls back over his left
        for p, w in (([(-.055, .015, .098), (-.010, .060, .112), (.026, .112, .122)], [.012, .034, .014]), ([(.075, .040, .080), (.050, .085, .108), (.040, .125, .126)], [.010, .028, .010]), ([(-.070, .110, .092), (-.020, .118, .118), (.020, .135, .128)], [.012, .030, .012])): T(p, w, .035, sub=True)      # dents where it was pinched
        q = np.linspace(-np.pi, np.pi, 41); over = smooth(.30, 1., np.maximum(np.sin(q), -1.1 * np.cos(q)))[:, None]      # over = where the brim runs on into the cloth on his left shoulder and nape
        ring = lambda m, y, z: np.array([H(np.sin(t) * m, y - np.cos(t) * m * 1.15 - max(-np.cos(t), 0) * (m - .100), z - .020 * np.cos(t) - .085 * max(-np.cos(t), 0) + .22 * (m - .108) * np.sin(3 * t + 1.2)) for t in q]); far = lambda k, m, o: np.array([k + l * np.sin(t) * m + f * np.cos(t) * o for t in q])
        rows = [ring(.110, .086, .064), ring(.134, .082, .030), ring(.152, .080, .024), ring(.162, .080, .040)]; wide = far(nk + u * .13, .53, .33); rows[1] = rows[1] * (1 - .35 * over) + wide * .35 * over; rows[2] = rows[2] * (1 - over) + (wide * .8 + rows[1] * .2) * over; rows[3] = rows[3] * (1 - over) + wide * over; cloth(G, rows, .022, lines=[], flip=-1, hem=.014, n=10, k=.014)
        q = np.linspace(1.0, 2 * np.pi - 1.45, 13); sh = [[H(np.sin(t) * .124, .085 - np.cos(t) * .142, .035) for t in q], far(nk + u * .15, .30, .27), far(nk + u * .06, .47, .33), far(nk - u * .10, .58, .39)]; cloth(G, sh, .022, lines=[(.22, .12, .055, .10, .1), (.55, .50, .045, .11, .2), (.80, .90, .055, .10, .1)], seed=67, hem=.020, n=14, k=.02)      # cloth over nape and shoulders
        # rope between the fists
        r, s = W(b.to('middle1R', b.bones['middle1R'][1])), W(b.to('middle1L', b.bones['middle1L'][1])); d = unit(s - r); q = r + (s - r) * np.linspace(0, 1, 9)[:, None]; m = march(G, q + S * .5, -S, .034); q = np.where((((m - q) @ S > 0) & (np.linalg.norm(m - q, axis=1) < .49))[:, None], m, q); q[[0, 1, -2, -1]] = r, r + (s - r) * .12, s - (s - r) * .12, s; rope(G, [r - d * .10, *q, s + d * .10], .034, .12); rope(G, [s + d * .06, s + d * .22 + A(0, .1, -.05), s + d * .30 + A(0, .15, -.32)], .030, .12)
