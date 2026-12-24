# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ferns and ivy of the grottoes as bent cards with one cut-out picture (leaf.webp): left a fern frond, right an ivy patch.
python: import with parts/fountain on the path (geo.save_tex, geo.fbm)."""
import math
import numpy as np
C = lambda *c: np.array(c, 'f4'); ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
U = {'fern': (0, 1 / 3), 'ivy': (1 / 3, 1)}

def picture(H=512, seed=3):
    """Linear colour and cut-out, H x 1.5 H."""
    rng = np.random.default_rng(seed); W = 3 * H // 2; col = np.zeros((H, W, 3), 'f4'); col[:] = C(.055, .13, .022); a = np.zeros((H, W), 'f4'); q = H // 2; y = 1 - (np.arange(H)[:, None] + .5) / H; x = (np.arange(q)[None] + .5) / q * 2 - 1
    half = .86 * np.minimum(ss(0, .10, y) * .55 + .45 * ss(0, .35, y), ss(1.0, .55, y) * .92 + .08); k = 30; ph = (y - .16 * np.abs(x)) * k + .5 * (x > 0); t = np.abs(x) / np.maximum(half, 1e-3); w = .44 * np.sqrt(np.clip(1 - t ** 3, 0, 1))      # sword fern (257): one stem, thirty narrow leaflets a side, pointing a little up
    d = np.abs(ph % 1 - .5); a[:, :q] = np.maximum((d < w) * (t < 1), np.abs(x) < .035) * (y < .985); tone = rng.uniform(.75, 1.3, k + 8)[np.clip(np.floor(ph).astype(int) + 3, 0, k + 7)]; col[:, :q] = C(.095, .19, .026) * (tone * (1 - .45 * ss(.12, 0, d)) * (1.15 - .4 * ss(.5, 0, y)))[..., None]; col[:, :q][np.abs(np.broadcast_to(x, (H, q))) < .035] = C(.12, .10, .035)
    X, Y = np.meshgrid((np.arange(H) + .5) / H * 2 - 1, y[:, 0] * 2 - 1); I, A = col[:, q:q + H], a[:, q:q + H]
    for i in range(150):      # ivy: five-lobed leaves lying over each other like tiles, thinner towards the edge of the patch
        r = math.sqrt(rng.random()) * .84; g = rng.uniform(0, 6.283); s = rng.uniform(.10, .19) * (1.15 - .4 * r); u, v = X - r * math.cos(g), Y - r * math.sin(g); o = rng.normal(0, .7); u, v = (u * math.cos(o) + v * math.sin(o)) / s, (v * math.cos(o) - u * math.sin(o)) / s; th, R = np.arctan2(u, -v), np.hypot(u, v)
        lob = np.max([h * np.clip(1 - (np.abs(th - c) / e) ** 1.4, 0, 1) for c, h, e in ((0, 1.0, .85), (1.05, .82, .75), (-1.05, .82, .75), (2.0, .62, .8), (-2.0, .62, .8))], 0); m = R < np.maximum(lob, .45); A[m] = 1
        vein = np.min([np.abs(np.sin(th - c)) * R + 9 * (np.cos(th - c) < 0) for c in (0, 1.05, -1.05)], 0); b = C(.036, .10, .016) * rng.uniform(.6, 1.75); c = np.repeat(b[None], m.sum(), 0) * (1.1 - .35 * R[m])[:, None] + C(.05, .07, .025) * ss(.045, .01, vein[m])[:, None]; I[m] = c
        e = (R < lob * 1.22) & ~m & (A > 0); I[e] *= .72      # shade it throws on the leaves below
    return np.dstack([col, a])

def strip(root, way, up, L, wide, kind, bend, segs=3, tint=(1, 1, 1)):
    """One leaf from root: starts along way, hangs over by bend (radians) towards the ground, wide metres across."""
    way, up = way / np.linalg.norm(way), np.asarray(up, float); side = np.cross(way, up); side /= np.linalg.norm(side) + 1e-9; nrm = np.cross(side, way); p, P = np.asarray(root, float), []
    for i in range(segs + 1): a = bend * i / segs; P.append(p); p = p + (way * math.cos(a) - nrm * math.sin(a)) * L / segs
    P = np.array(P); u0, u1 = U[kind]; j = np.arange(segs); n = segs + 1; T = np.linspace(.004, .996, n)
    return dict(v=np.vstack([P - side * wide / 2, P + side * wide / 2]), f=np.stack([j, n + j, n + j + 1, j + 1], 1), uv=np.stack([np.column_stack([np.full(segs, uu), T[j + o]]) for uu, o in ((u0 + .002, 0), (u1 - .002, 0), (u1 - .002, 1), (u0 + .002, 1))], 1), col=np.column_stack([np.tile(np.clip(tint, 0, 1), (2 * n, 1)), np.ones(2 * n)]))
def fern(p, g, rng, size):
    out = []; n = int(rng.integers(6, 9)); a0 = rng.uniform(0, 6.283)
    for i in range(n):
        a = a0 + i / n * 6.283 + rng.normal(0, .2); d = np.array([math.cos(a), math.sin(a), 0]) * .75 + g * np.array([.7, .7, 0]) + [0, 0, rng.uniform(.7, 1.6)]; L = size * rng.uniform(.8, 1.4); t = rng.uniform(.65, 1.) * np.array([rng.uniform(.8, 1.), 1, rng.uniform(.7, 1)]); out.append(strip(p - g * .03, d, (0, 0, 1), L, L * .21, 'fern', rng.uniform(.7, 1.7), 3, t))
    return out
def ivy(p, f, rng, size):
    """A patch that lies on the stone: 3 x 3 points pulled onto the rock, 2 to 5 cm off it."""
    g = f.grad(p[None])[0]; a = np.cross(g, [0, 0, 1.]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(a, g); t = np.linspace(-1, 1, 3); r = rng.normal(0, .5); a, b = a * math.cos(r) + b * math.sin(r), b * math.cos(r) - a * math.sin(r)
    q = np.array([p + g * .05 + (a * x + b * y) * size / 2 for y in t for x in t]); q = f.hug(q, .035, it=20) + rng.uniform(0, .09, (9, 1)) * g + rng.normal(0, .015, (9, 3)); k = np.array([[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 7, 6], [4, 5, 8, 7]]); u0, u1 = U['ivy']; uv = np.array([[u0 + (u1 - u0) * (.002 + .996 * (x + 1) / 2), .002 + .996 * (y + 1) / 2] for y in t for x in t]); s = rng.uniform(.6, 1.)
    return dict(v=q, f=k, uv=uv[k], col=np.column_stack([np.tile([s * rng.uniform(.85, 1), s, s * .9], (9, 1)), np.ones(9)]))
def plants(name, f, v, rng, ferns=62, patches=130):
    import grotto
    p, g = grotto.ground_plants(name, f, v, rng); out = []
    low = p[:, 2] < 2.3; q = p[low]
    for i in grotto.spaced(q, .20, patches): out.append(ivy(q[i], f, rng, rng.uniform(.5, .95)))
    for i in grotto.spaced(p, .27, ferns): out += fern(p[i], g[i], rng, rng.uniform(.42, .72))
    return out
