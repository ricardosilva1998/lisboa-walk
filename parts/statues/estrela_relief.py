# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two reliefs for the front of the Basílica da Estrela: `door`, rays round a heart, clouds and robed angels over the middle door (2.6 x 4.5 m); `star`, rays in an oval with scrolls and garlands in the pediment (5.2 x 2.5 m). Photo estrela-460; seen from 20 m and more, so big forms only.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/estrela_relief.py [look] [door|star]    (1 GB, may run outside the queue)    -> cache/estrela_<name>{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle of the lower edge on the wall, flat back at x 0, front towards +x, +y to the viewer's right, z up."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
from albuquerque import tool, finish, rid, stone
from sdf import Field, V
import arch_out as O
F = np.float32
def done(f, Y, small=.004): f.d = np.maximum(f.d, Y).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), small)[:2]
def rays(t, c, n, r0, r1, w, seed, squash=1.):
    g = np.random.default_rng(seed)
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n; r = r1 * (1 - .22 * (i % 2)) * g.uniform(.94, 1.04); u, k = math.cos(a), math.sin(a) * squash
        for j in (-1, 0, 1): b = a + j * .055; t([(c[0] + r0 * math.cos(b), -.05, c[1] + r0 * math.sin(b) * squash), (c[0] + r * (1 - .07 * abs(j)) * math.cos(b), -.09, c[1] + r * (1 - .07 * abs(j)) * math.sin(b) * squash)], [w * .6, w], [.045, .055], .006, 4)
def angel(f, t, who, at, lean, turn, size, wings):
    """Robed angel: one of our own standing women (closed near form), sunk a little into the wall, with wings of layered feathers. at = middle of her feet."""
    d = np.load(HERE / f'cache/standing_{who}.npz'); v = d['v'].astype(float) * size; v = np.stack([v[:, 1], -v[:, 0], v[:, 2]], 1); c, q = math.cos(turn), math.sin(turn); v = v @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]]); v[:, 1] *= .80; c, q = math.cos(lean), math.sin(lean); M = np.array([[c, 0, -q], [0, 1, 0], [q, 0, c]]); f.solid(v @ M + V(*at), d['f'], .010, .05); h = v[:, 2].max(); r = V(0, .10, h * .74) @ M + V(*at)
    c, q = math.cos(turn), math.sin(turn); N = np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]]); w = lambda *P: [tuple((V(*p) * (h / 1.82) @ N * (1, .80, 1)) @ M + V(*at)) for p in P]; k = h / 1.82; cl = lambda X, Y, Z, U: -F(.022) * rid(U[1] * 2 + U[0] * 5)
    t(w((.17, -.03, 1.40), (.09, -.13, 1.30), (-.02, -.17, 1.18), (-.15, -.11, 1.04)), np.array([.075, .085, .085, .070]) * k, np.array([.034, .036, .036, .032]) * k, .015, 12, fold=cl)      # sash of cloth across the breast
    t(w((-.17, -.01, 1.41), (-.09, -.11, 1.36), (.0, -.135, 1.325), (.09, -.11, 1.36), (.17, -.01, 1.41)), np.array([.040] * 5) * k, np.array([.028] * 5) * k, .012, 12, fold=cl)      # collar
    for s in wings:
        for layer, (n, L0, w) in enumerate(((8, .66, .062), (6, .42, .055))):
            for i in range(n): a = .30 + (1.75 / n) * i; L = L0 * (1 - .06 * i) * h / 1.35; u = V(s * math.sin(a), 0, math.cos(a)); b = r + V(s * .06, -.02 - .05 * layer, 0); t([tuple(b + u * .08), tuple(b + u * L * .62 + V(0, -.05, 0)), tuple(b + u * L + V(0, -.01, -.03))], [w * .8, w * 1.15, w * .75], [.028, .030, .016], .006, 8)
def puffs(e, L, amp=.012):
    for x, z, r, y in L: e((x, -y, z), (r, r * .60, r * .84), .02, disp=lambda X, Y, Z, U: -F(amp) * rid(X * 30 + Z * 22))
def clouds(t, e, L):
    """Flat bank of cloud with carved curls: on each lump a band winds outwards from its middle."""
    for m, (x, z, r, y) in enumerate(L):
        q = (-1) ** m; e((x, -y * .55, z), (r * 1.12, y * .62, r * .82), .05); K = np.linspace(0, 1, 15); a = q * (K * 7.6 + m * 1.9)
        t([(x + r * (.10 + .84 * k) * math.cos(b), -y * (1.16 - .50 * k ** 2), z + r * .76 * (.10 + .84 * k) * math.sin(b)) for k, b in zip(K, a)], r * (.085 + .115 * K), r * (.085 + .115 * K), .022, 3)
def door(vox=.0125):
    f = Field((-1.45, -.62, -.05), (1.45, .03, 4.65), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; g = np.random.default_rng(8)
    slab = np.maximum(np.maximum(np.abs(X) - F(1.06), np.abs(Z - F(2.30)) - F(2.20)), -Y - F(.03)); f.d = np.minimum(f.d, slab).astype(F); c = (0, 3.55)
    rays(t, c, 18, .42, 1.02, .060, 4)
    for i in range(13): x = (i - 6) / 6; t([(x * .22, -.05, 3.15), (x * .52, -.10, 2.55), (x * .86, -.07, 1.95 + .10 * (i % 2))], [.026, .050, .056], [.030, .045, .035], .008, 6)      # beam falling down on the group
    for i in range(12): a = 2 * math.pi * i / 12 + .2; R = .43 + .05 * (i % 3); puffs(e, [(c[0] + R * math.cos(a), c[1] + R * math.sin(a), .125 + .02 * (i % 2), .09)], .016)
    for x, z in ((-.30, 3.98), (.02, 4.06), (.33, 3.95), (-.44, 3.38), (.45, 3.42), (.0, 3.06)):      # winged heads in the cloud ring
        e((x, -.19, z), (.080, .080, .092), .01); e((x, -.165, z + .03), (.098, .085, .085), .01, disp=lambda X, Y, Z, U: np.where(Y < -.225, F(.05), -F(.014) * rid(X * 45 + 1.4 * np.sin(Z * 40))))
        for s in (-1, 1): t([(x + s * .06, -.12, z - .05), (x + s * .16, -.13, z - .02), (x + s * .22, -.10, z + .06)], [.045, .055, .02], [.02, .02, .012], .01, 8)
    for s in (-1, 1): e((s * .062, -.15, 3.60), (.080, .055, .080), .02)
    t([(0, -.15, 3.57), (0, -.15, 3.43)], [.100, .015], [.055, .02], .03)      # the heart
    angel(f, t, 'raised_f', (.62, -.22, .62), .04, .45, 1.02, (-1, 1)); angel(f, t, 'mother_f', (-1.02, -.20, .50), .36, -.45, .98, (-1,)); angel(f, t, 'jug', (.02, -.30, .16), -.12, .35, .86, (1,))
    clouds(t, e, [(-1.02, 1.08, .30, .20), (-.80, .66, .36, .34), (-.36, .34, .36, .44), (.14, .24, .34, .48), (.56, .44, .36, .42), (.92, .80, .34, .32), (1.12, 1.22, .24, .16), (-1.14, 1.44, .22, .12), (-.10, .62, .28, .50), (.30, .76, .26, .44), (-.48, .92, .24, .40), (.70, 1.04, .22, .38), (-.10, .04, .20, .22), (-1.12, .50, .30, .40)])
    return done(f, Y)
def star(vox=.0115):
    f = Field((-2.75, -.42, -.05), (2.75, .02, 2.62), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; g = np.random.default_rng(5); c = (0, 1.18)
    f.d = np.minimum(f.d, np.maximum(np.sqrt((X / F(.66)) ** 2 + ((Z - F(c[1])) / F(.54)) ** 2) - 1, -Y - F(.03)) * F(.5)).astype(F); rays(t, c, 16, .06, .56, .050, 2, .80)
    for s in (-1, 1): t([(s * .20, -.13, .92), (s * .02, -.15, 1.52)], [.045, .045], [.05, .05], .006, 4)
    t([(-.17, -.14, 1.02), (.17, -.14, 1.02)], [.035] * 2, [.045] * 2, .006, 4)      # the sign in its middle
    t([(.70 * math.cos(a), -.10, c[1] + .58 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)], [.065] * 25, k=.01, n=4); t([(.80 * math.cos(a), -.06, c[1] + .67 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)], [.035] * 25, k=.01, n=4)
    def flower(x, z, r, y=.13):
        a = g.uniform(0, 6.28); e((x, -y, z), (r, r * .60, r), .012, disp=lambda X, Y, Z, U: -F(r * .30) * rid(np.arctan2(Z - F(z), X - F(x)) * 2.5 + a) - F(r * .16) * rid(np.hypot(X - F(x), Z - F(z)) * 3.4 / r)); e((x, -y - r * .50, z), (r * .26, r * .22, r * .26), .006)
    def leaf(p, q, w): p, q = V(*p), V(*q); t([tuple(p), tuple((p + q) / 2 + V(0, -.05, .02)), tuple(q)], [w * .5, w, w * .15], [.028, .034, .014], .010, 8, fold=lambda X, Y, Z, U: -F(w * .28) * rid(U[1] * 1.5 + U[0] * 12))
    for s in (-1, 1):
        S = lambda *P: [(s * x, y, z) for x, y, z in P]
        t(S((.30, -.10, 1.93), (.62, -.15, 1.98), (.90, -.16, 1.70), (.96, -.15, 1.30), (.86, -.14, .90), (.62, -.12, .66)), [.05, .095, .110, .100, .085, .05], [.05, .070, .080, .075, .065, .04], .02, 12, fold=lambda X, Y, Z, U: -F(.030) * rid(U[1] * 2))      # big C scroll with its two curls
        for (x, z), q in (((.40, 1.80), 1), ((.66, .62), -1)): t([(s * (x + .13 * (1 - k / 9) * math.cos(q * 5.2 * k / 9 + 1.6)), -.15 - .008 * k, z + .13 * (1 - k / 9) * math.sin(q * 5.2 * k / 9 + 1.6)) for k in range(9)], np.linspace(.050, .026, 9), k=.008, n=4)
        P = np.array([(1.02, 1.62), (1.18, 1.30), (1.32, 1.02), (1.55, .78), (1.80, .60), (2.05, .44), (2.30, .30), (2.52, .16)]); K = np.linspace(0, 7, 15)
        for i, k in enumerate(K):
            x, z = np.interp(k, range(8), P[:, 0]), np.interp(k, range(8), P[:, 1]); r = .150 - .060 * k / 7; flower(s * x, z, r * (1.1 if i % 3 == 0 else .85), .12 + .04 * (i % 2))
            for j in (-1, 1): a = j * 1.2 + .7 + .5 * g.uniform(-1, 1); leaf((s * x, -.07, z), (s * (x + .24 * math.sin(a) * (1 - k / 14)), -.08, z + .24 * math.cos(a) * (1 - k / 14)), .060)
        for i in range(5): a = .35 + .33 * i; leaf((s * .16, -.10, .42), (s * (.16 + .75 * math.sin(a) * (1 - .06 * i)), -.10, .30 + .34 * math.cos(a) + .05), .075)      # feathered leaves under the oval
        flower(s * .36, 2.02, .13); flower(s * .60, 1.92 + .06, .10); leaf((s * .3, -.1, 2.1), (s * .52, -.1, 2.28), .05)
    for i in range(16): a = 2 * math.pi * i / 16; leaf((.07 * math.cos(a), -.14, 2.18 + .07 * math.sin(a)), (.28 * math.cos(a), -.17, 2.18 + .28 * math.sin(a)), .050)
    e((0, -.16, 2.18), (.115, .080, .115), .01, disp=lambda X, Y, Z, U: -F(.012) * rid(X * 60) * rid(Z * 60))      # sunflower on top
    for i in range(7): a = (i - 3) * .42; leaf((0, -.12, .42), (.36 * math.sin(a), -.15, .42 - .34 * math.cos(a)), .065)
    flower(0, .46, .13, .16); return done(f, Y, .002)
if __name__ == '__main__':
    look = 'look' in sys.argv
    for n, fn, m, mf, h, w in (('door', door, 18000, 1600, 4.5, 4.9), ('star', star, 11000, 1200, 2.5, 5.7)):
        if any(a in ('door', 'star') for a in sys.argv[1:]) and n not in sys.argv: continue
        finish('estrela_' + n, [(*fn(), m, mf)], look, 1., stone, ((V(1.5, -14, -4), V(0, 0, h / 2), w), (V(-9, -8, 0), V(0, 0, h / 2), w)))
