# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The stonework one can touch: kerb, paving, side walls, steps and terrace, every stone a piece of its own with worn edges and a dark joint behind it (photos 19, 22: courses of 0.41 m, kerb stones of 1.2 m, steps in lengths of about 2 m).
masonry() -> {name: (verts, faces, uv per corner in tiles, tint per corner)}; tinted() gives loose bodies (pillars, urns) the same uv and tint."""
import numpy as np, sys
sys.dont_write_bytecode = True
import model as M
from paint import noise, ss
TILE = 2.4; GAP, BEV = .0022, .006
DARK = np.array([.20, .18, .15])

class Bag:
    def __init__(s): s.v, s.f, s.uv, s.c, s.n = [], [], [], [], 0
    def add(s, v, f, uv, c): s.v.append(v); s.f += [tuple(int(i) + s.n for i in q) for q in f]; s.uv += [uv[list(q)] for q in f]; s.c.append(np.repeat(c, [len(q) for q in f], 0) if len(c) == len(f) else np.concatenate([c[list(q)] for q in f])); s.n += len(v)
    def out(s): return np.concatenate(s.v), s.f, np.concatenate(s.uv), np.concatenate(s.c)

def tint(p, n, tone, dirty=1.):
    """Colour of age at a point: rain-washed walls stay pale; ledges, corners and the foot are grey-brown; every stone a little different."""
    p = np.asarray(p, 'f4'); a, b = noise(p, .9, 3, 41), noise(p, .22, 3, 42); up = ss(.6, .95, n[:, 2]); down = ss(-.3, -.9, n[:, 2]); foot = ss(-6.02, -6.45, p[:, 2] + .05 * a)
    k = (1 + tone + .035 * a + .025 * b)[:, None] * np.ones(3); d = np.clip(.45 * down + .50 * foot + .10 * ss(.8, 2., a + .6 * b) * (1 - up), 0, .36) * dirty; g = .10 * up * np.clip(1 + .3 * a + .4 * b, 0, 2) * dirty; return np.clip(k * (1 - d[:, None] * np.array([.94, 1., 1.10])) * (1 - g[:, None] * np.array([.80, 1., 1.25])), .02, 1)      # flat places greyer, a little warm against the blue sky light

def path(P):
    """Points along a line and the direction out of the wall at each (to the right of the walking direction), mitred at corners."""
    P = np.asarray(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1], (n[1:] + n[:-1]) / 2, n[-1:]]); m /= (m * m).sum(1, keepdims=True); return P, m, np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

def lay(B, line, prof, size, seed, skip=(), tone=.05, dirty=1., grain=0., bev=BEV, seam=0., v0=None, wear=0.):
    """Stones along a line: prof = [(how far behind the face, z)] from bottom to top and back; size = (shortest, longest); skip: places without a joint nearby; seam: darker next to the joints; v0: height of the profile that sits at 0.4 of the picture (steps have their own, 1.2 m high)."""
    r = np.random.default_rng(seed); P, N, L = path(line); at = lambda s: np.column_stack([np.interp(s, L, P[:, k]) for k in (0, 1)] + [np.interp(s, L, N[:, k]) for k in (0, 1)]); prof = np.array(prof, float); fine = [prof[0]]
    for a, b in zip(prof, prof[1:]): n = max(1, int(np.ceil(np.linalg.norm(b - a) / .60))); fine += [a + (b - a) * (i + 1) / n for i in range(n)]
    q = np.array(fine); m = len(q); w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g = np.gradient(q, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); inn = np.stack([g[:, 1], -g[:, 0]], 1)      # into the stone, across the profile
    cuts = [0.]
    while L[-1] - cuts[-1] > size[1]:
        x = cuts[-1] + r.uniform(*size)
        if L[-1] - x < size[0] * .6: break
        for k in skip: x = x + .3 if 0 <= x - k < .3 else x - .3 if -.3 < x - k < 0 else x
        cuts.append(x)
    cuts.append(L[-1])
    def body(s, sets, col, o):
        c = at(s); v = np.concatenate([np.column_stack([c[i, 0] - c[i, 2] * e[:, 0], c[i, 1] - c[i, 3] * e[:, 0], e[:, 1]]) for i, e in enumerate(sets)]); v += (noise(v, .33, 2, 77) * wear * ss(.05, .0, np.tile(q[:, 0], len(s))) * -1)[:, None] * np.array([0, 0, 1.]) if wear else 0; n = len(s); uv = np.concatenate([np.column_stack([np.full(m, x), w]) for x in s]) / TILE + o; uv = uv if v0 is None else np.column_stack([uv[:, 0], np.tile(.4 + (w - w[np.abs(q[:, 1] - v0).argmin()]) / 1.2, n)])
        f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]
        fn = np.array([np.cross(v[a[2]] - v[a[0]], v[a[3]] - v[a[1]]) for a in f]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; co = v[np.array(f)].reshape(-1, 3); B.add(v, f, uv, np.zeros((len(f), 3))); B.c[-1] = col(co, np.repeat(fn, 4, 0), np.repeat(s, m)[np.array(f)].ravel())
    for a, b in zip(cuts, cuts[1:]):
        a, b = a + GAP * r.choice((.6, 1, 1.8, 2.6)), b - GAP * r.choice((.6, 1, 1.4)); mid = np.linspace(a + bev, b - bev, max(2, int((b - a) / .48) + 1)); mid = np.unique(np.r_[mid, [a + .05, b - .05] if seam else [], [x for x in L if a + .02 < x < b - .02 and len(skip)]]); s = np.r_[a, mid, b]; t = np.clip(r.normal(0, tone * .8), -tone * 1.6, tone * 1.3) * .75; hue = 1 + np.clip(r.normal(0, .018), -.03, .04) * np.array([.6, 0, -1.4]) * (tone > .05); dz = r.normal(0, .0015) * np.array([0, 1.]); low = q + inn * bev
        body(s, [low + dz] + [q + dz] * len(mid) + [low + dz], lambda p, n, x: np.clip((tint(p, n, t, dirty) - grain) * hue * (1 - seam * ss(.045, .0, np.minimum(x - a, b - x)))[:, None], .02, 1), r.uniform(0, 1, 2))
    s = np.linspace(0, L[-1], max(3, int(L[-1] / .50) + 1)); s = np.unique(np.r_[s, L[1:-1]]) if len(skip) else s; body(s, [q + inn * .011] * len(s), lambda p, n, x: np.full((len(p), 3), 1.) * DARK, r.uniform(0, 1, 2))      # mortar behind the joints

def masonry():
    F, T = M.FOOT, M.FLOOR; out = {}; ring = lambda a, d, n=140: M.oval((a[0] - d, a[1] - d), np.linspace(0, 2 * np.pi, n))      # anticlockwise: the outside is on the right
    B = Bag(); lay(B, ring(M.KERB, 0), [(.0, M.STREET + .1), (0, F - .030), (.004, F - .014), (.013, F - .004), (.030, F), (.55, F)], (.62, 1.0), 1, tone=.07, seam=.07, bev=.004); out['kerb'] = B.out()
    B = Bag()
    for i, (d0, d1) in enumerate(((.55, 1.28), (1.28, 2.05), (2.05, 3.10))): lay(B, ring(M.KERB, d0), [(.0, F - .012), (.002, F - .002), (.006, F), (.05, F), (d1 - d0 - .05, F), (d1 - d0 - .008, F)], (.9, 1.6), 10 + i, tone=.07, dirty=1.3, grain=.08, bev=.002, seam=.10)
    out['paving'] = B.out(); B = Bag(); an = lambda p: np.arctan2(p[1], p[0]); W1, W2, w1, w2 = (6.915, 3.645), (3.86, 6.115), (4.75, 2.33), (2.93, 4.375)
    for k, (sx, sy) in enumerate(M.quarters()):
        m = np.array([sx, sy]); arc = M.oval(M.WALL, np.linspace(an(W1), an(W2), 21)); lines = np.vstack([[w1], arc, [w2]]) * m; lines = lines if sx * sy > 0 else lines[::-1]; P_, N_, _ = path(lines); lines = P_ + N_ * .075; arc = lines[1:-1] if sx * sy > 0 else lines[1:-1][::-1]; ends = lines[[0, -1]] if sx * sy > 0 else lines[[-1, 0]]; L = path(lines)[2]      # the wall stands 7 cm out from the pillars' feet (photo 22)
        for j in range(3): z0, z1 = F + .415 * j, F + .415 * (j + 1); lay(B, lines, [(.0, z0 - (.1 if j == 0 else -GAP)), (0, z1 - .006), (.005, z1 - GAP if j < 2 else z1), *([(.12, z1)] if j == 2 else [])], (.85, 1.3), 100 + 10 * k + j, skip=(L[1], L[-2]), tone=.09, seam=.06)
        inn = np.linspace(*ends, 21); v = np.vstack([np.column_stack([a, np.full(21, T - .003)]) for a in (inn, inn * .5 + arc * .5, arc * .987)]); f = [(i * 21 + j, i * 21 + j + 1, (i + 1) * 21 + j + 1, (i + 1) * 21 + j) for i in range(2) for j in range(20)]; f = f if sx * sy < 0 else [q[::-1] for q in f]
        c = v[np.array(f)].reshape(-1, 3); B.add(v, f, v[:, :2] / TILE, np.zeros((len(f), 3))); B.c[-1] = tint(c, np.tile((0, 0, 1.), (len(c), 1)), -.05, 1.3)
    out['walls'] = B.out(); B = Bag()
    for side, lim in ((0, .50), (1, .60), (2, .50), (3, .60)):
        for i in range(6):
            q = i / 5; a = (5.62 + (M.WALL[0] - .06 - 5.62) * q, 4.93 + (M.WALL[1] - .06 - 4.93) * q); z = T - .2075 * i; lo = F - .1 if i == 5 else z - .2075 - .01
            nose = [(.052, lo), (.050, z - .074), (.032, z - .062), (.010, z - .053), (.0, z - .026), (.007, z - .007), (.030, z), (.62, z)]; lay(B, M.oval(a, np.linspace(-lim - .06, lim + .06, 41) + side * np.pi / 2), nose, (1.4, 2.4), 200 + 10 * side + i, tone=.05, dirty=.6, v0=z - .026, wear=.004)
    out['steps'] = B.out(); B = Bag()
    for i, (a, d) in enumerate((((5.10, 4.42), .85), ((4.25, 3.57), .85), ((3.40, 2.72), .95))): lay(B, M.oval(a, np.linspace(0, 2 * np.pi, 90)), [(.0, T - .012), (.004, T - .002), (.05, T - .001), (d - .05, T - .001), (d - .008, T - .001)], (.9, 1.5), 300 + i, tone=.06, dirty=1.3, grain=.08, bev=.003, seam=.10)
    out['terrace'] = B.out(); return out

def tinted(parts, seed=0):
    """Loose bodies [(verts, faces)] with box uv and tint."""
    B = Bag(); r = np.random.default_rng(seed)
    for v, f in parts:
        v = np.asarray(v, float); o = r.uniform(0, 1, 2)
        for q in f:
            p = v[list(q)]; n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(q) - 1)); n = n / (np.linalg.norm(n) + 1e-12); k = int(np.abs(n).argmax()); uv = p[:, [1, 2]] if k == 0 else p[:, [0, 2]] if k == 1 else p[:, :2]; B.v.append(p); B.f.append(tuple(range(B.n, B.n + len(q)))); B.uv.append(uv / TILE + o); B.n += len(q)
            bowl = np.interp(p[:, 2], [-1.918, -1.905, -1.865, -1.80, -1.745, -1.722], [.088, .112, .150, .178, .190, .196]); cup = ss(.014, .002, np.hypot(p[:, 0], p[:, 1]) - bowl) * ss(-1.925, -1.90, p[:, 2]) * ss(-1.715, -1.735, p[:, 2])
            under = ss(-3.4, -2.62, p[:, 2]) * ss(-2.50, -2.56, p[:, 2]); B.c.append(tint(p, np.tile(n, (len(q), 1)), 0., 1.3) * (1 - .27 * under)[:, None] * (1 - .22 * cup)[:, None])
    return B.out()

if __name__ == '__main__':      # self-check: faces look out of the wall or up, joints are where they belong
    for k, (v, f, uv, c) in masonry().items():
        n = np.array([np.cross(v[q[2]] - v[q[0]], v[q[3]] - v[q[1]]) for q in f]); mid = np.array([v[list(q)].mean(0) for q in f]); a = np.linalg.norm(n, axis=1) / 2; up = n[:, 2] / (2 * a + 1e-12); assert len(uv) == len(c) == sum(map(len, f)); assert (up[a > .02] > -.98).all() and (up > .9).any(), k
        out_ = (n[:, :2] * mid[:, :2]).sum(1); w = np.abs(up) < .3; print(k, len(f) * 2, 'triangles', round(a.sum(), 1), 'm2, outward', round(float((out_[w] > 0).mean()) if w.any() else 1, 3), 'tint', c.mean(0).round(2), v.min(0).round(2), v.max(0).round(2)); assert k == 'walls' or not w.any() or (out_[w] > 0).mean() > .8, k
