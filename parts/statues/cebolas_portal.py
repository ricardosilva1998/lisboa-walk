# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Figures for the portal of the church at Campo das Cebolas (photos ceb-c973, c974): `mantle`, the relief over the doors, a crowned woman whose cloak is held by angels over two rows of robed people; `saint1` to `saint3`, niche figures.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/cebolas_portal.py [look] [mantle|saints]    (0.8 GB, may run outside the queue; needs cache/standing_*.npz)    -> cache/cebolas_<name>{,_far}.npz (v, f, n, col linear); look: pictures only
Metres, front towards +x, +y to the viewer's right, z up. mantle: origin = middle of the lower edge on the wall, flat back at x 0, 3.6 m wide. saints: 1.25 m high, origin = middle under the foot."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
from albuquerque import tool, finish, rid, stone
from estrela_relief import angel, done
from sdf import Field, V
import arch_out as O
F = np.float32
def load(who): d = np.load(HERE / f'cache/standing_{who}.npz'); v = d['v'].astype(float); return np.stack([v[:, 1], -v[:, 0], v[:, 2]], 1), d['f'].astype(int)
def person(f, who, at, high, turn, deep=.80, hair=1.):
    """One of our robed figures without its foot plate, sunk into the relief; returns the top of the head."""
    v, t = load(who); v = v * high / v[:, 2].max(); c, s = math.cos(turn), math.sin(turn); v = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]); v[:, 1] *= deep; v = v + V(*at); f.solid(v, t, .006, .04); q = v[v[:, 2] > v[:, 2].max() - .06 * high]; p = V(*q.mean(0)[:2], v[:, 2].max()); T, e = tool(f); k = high / 1.8
    if who == 'shawl': return p
    d = V(s, -c, 0) * V(1, deep, 1); w = V(c, s, 0); m = p - V(0, 0, .135 * k)      # full hair round the face and a rolled collar: from below narrow heads and smooth breasts read wrong
    for a in (-1, 1): T([tuple(m + V(0, 0, .11 * k) + w * a * .05 * k - d * .03 * k), tuple(m + w * a * .108 * k - d * .02 * k + V(0, 0, .02 * k)), tuple(m + w * a * .115 * k - d * .035 * k - V(0, 0, .10 * k)), tuple(m + w * a * .10 * k - d * .05 * k - V(0, 0, .20 * k))], np.array([.048, .046, .046, .030]) * k * hair, k=.008, n=8, fold=lambda X, Y, Z, U: -F(.018 * k) * rid(U[0] * 38 / k * .5 + U[1]))
    e(tuple(m - d * .055 * k + V(0, 0, .02 * k)), (.125 * k * hair, .115 * k * hair, .150 * k * hair), .008)
    e(tuple(m + d * .030 * k - V(0, 0, .015 * k)), (.082 * k, .082 * k, .112 * k), .010); T([tuple(m + d * .108 * k + V(0, 0, .030 * k)), tuple(m + d * .132 * k - V(0, 0, .022 * k))], [.011 * k, .017 * k], k=.006)      # face and nose
    for a in (-1, 1): e(tuple(m + d * .118 * k + w * a * .036 * k + V(0, 0, .018 * k)), (.020 * k, .020 * k, .013 * k), .006, True)      # eye hollows
    e(tuple(m + d * .118 * k - V(0, 0, .060 * k)), (.026 * k, .016 * k, .006 * k), .004, True)
    T([tuple(m + w * a * k + d * b * k - V(0, 0, h * k)) for a, b, h in ((-.17, .0, .19), (-.09, .09, .27), (0, .115, .31), (.09, .09, .27), (.17, .0, .19))], np.array([.042] * 5) * k, np.array([.030] * 5) * k, .008, 10, fold=lambda X, Y, Z, U: -F(.018 * k) * rid(U[1] * 2 + U[0] * 14)); return p
def small_angel(f, t, who, at, lean, turn, size, s):
    """estrela_relief's angel with its feathers drawn to its own size, spread behind the head."""
    angel(f, t, who, at, lean, turn, size, ()); h = 1.8 * size; r = V(*at) + V(math.sin(lean) * h * .74, .085, math.cos(lean) * h * .74)
    for q in (-1, 1):
        for i in range(6): a = .55 + .22 * i; L = h * (.66 - .060 * i); u = V(q * math.sin(a), 0, math.cos(a)); t([tuple(r + u * h * .06), tuple(r + u * L * .6 + V(0, -.020, 0)), tuple(r + u * L + V(0, 0, -.03))], [h * .030, h * .055, h * .030], [.022, .026, .014], .004, 8)
def crown(t, e, p, r, points=7):
    t([(p[0] + r * math.cos(a), p[1] + r * .85 * math.sin(a), p[2] - .028) for a in np.linspace(0, 6.284, 13)], [.013] * 13, [.022] * 13, .004, 3)
    for i in range(points): a = 6.283 * i / points; t([(p[0] + r * math.cos(a), p[1] + r * .85 * math.sin(a), p[2] - .02), (p[0] + r * 1.12 * math.cos(a), p[1] + r * .95 * math.sin(a), p[2] + .055)], [.018, .010], k=.004)
def mantle(vox=.0092):
    f = Field((-1.88, -.46, -.02), (1.88, .03, 2.44), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
    ground = np.maximum(np.maximum(np.abs(X) - F(1.80), -Y - F(.022)), np.maximum(-Z, np.hypot(X, Z - F(.42)) - F(1.98))); f.d = np.minimum(f.d, ground).astype(F)
    back = ('raised_f', 'reader', 'shawl'); front = ('mother_f', 'reader', 'shawl', 'mother_f')
    for s in (-1, 1):
        for i, x in enumerate((.60, 1.00, 1.40)): p = person(f, back[(i + (s > 0)) % 3] if i else 'reader', (s * x, -.085, .10), .98 - .03 * i, -s * .45, .7); i == 1 and crown(t, e, p, .062)
        for i, x in enumerate((.43, .81, 1.21, 1.61)):
            p = person(f, front[(i + (s > 0)) % 4], (s * x, -.205, 0), 1.00 - .035 * i, -s * (.75 - .08 * i)); 
            if i == 0 and s > 0: crown(t, e, p, .066)
            if i == 1 and s < 0: t([tuple(p - V(0, 0, .05)), tuple(p + V(0, 0, .03)), tuple(p + V(0, 0, .12))], [.066, .070, .012], [.050, .044, .014], .006, 6)      # bishop's hat
    e((0, -.20, .05), (.25, .20, .075), .01); e((0, -.20, .13), (.21, .17, .045), .008)      # she stands on a round stone
    p = person(f, 'mother_f', (0, -.235, .13), 1.20, 0., .85, 1.1); crown(t, e, p, .080, 9)
    ax = np.abs(X); z0 = np.interp(ax[:, 0, 0], [0, .10, .40, .62, .82, 1.02, 1.22, 1.45, 1.66, 1.78, 1.88], [1.33, 1.34, 1.235, 1.225, 1.255, 1.185, 1.165, 1.20, 1.14, 1.16, 1.16]).astype(F)[:, None, None]; z0 = z0 + F(.016) * np.sin(ax * 31 + 2 * np.sin(ax * 7))
    lip = F(.33) + F(.022) * np.sin(ax * 19) - F(.13) * np.clip(ax - F(1.35), 0, 1); roof = np.maximum(np.abs(Z - z0 + F(.10) * (-Y)) - F(.019), np.maximum(-Y - lip, ax - F(1.80))); hang = np.maximum(np.abs(-Y - lip + F(.014)) - F(.017), np.maximum(np.maximum(Z - z0, z0 - F(.105) - F(.030) * np.sin(ax * 24 + 1.) - Z), ax - F(1.80))); clear = F(.10) - ax      # the cloak as a thin roof with a hanging, waving edge
    c = np.maximum(np.minimum(roof, hang), clear) * F(.75); h = np.maximum(F(.010) - np.abs(f.d - c), 0); f.d = (np.minimum(f.d, c) - h * h * F(25)).astype(F)
    drop = lambda X, Y, Z, U: -F(.022) * rid(X * 13 + 1.1 * np.sin(Z * 9)) - F(.008) * rid(X * 31 - Z * 8)
    for s in (-1, 1):
        S = lambda *P: [(s * x, y, z) for x, y, z in P]
        t(S((1.76, -.09, 1.12), (1.79, -.10, .75), (1.77, -.08, .32)), [.05, .065, .03], [.045, .05, .025], .015, 12, fold=drop)      # its end hanging down outside
        t(S((.10, -.10, 1.20), (.23, -.17, .85), (.20, -.17, .45)), [.075, .085, .04], [.05, .05, .03], .02, 12, fold=drop)
        for x, z, lean, size, who in ((.38, 1.25, .10, .350, 'raised_f'), (.94, 1.12, .26, .330, 'mother_f')): small_angel(f, t, who, (s * x, -.13, z), s * lean, -s * .3, size, s)
    f.d = np.maximum(f.d, np.where(Z > F(1.0), np.hypot(X, Z - F(.42)) - F(2.0), F(-1))).astype(F); f.d = np.maximum(f.d, -Z).astype(F); return done(f, Y)
def saint(who, high=1.25): v, t = load(who); return v * high / v[:, 2].max(), t
if __name__ == '__main__':
    look = 'look' in sys.argv; every = not {'mantle', 'saints'} & set(sys.argv)
    if every or 'mantle' in sys.argv: finish('cebolas_mantle', [(*mantle(), 15000, 1100)], look, 1., stone, ((V(.5, -9, -1.5), V(0, 0, 1.02), 3.7), (V(-5, -6, -1.2), V(0, 0, 1.02), 3.4), (V(.3, -5, -.2), V(-.35, 0, 1.05), 1.7)))
    if every or 'saints' in sys.argv:
        for i, who in enumerate(('raised', 'reader', 'sheaf')):
            v, t = saint(who); P = []; used = O.main_pieces(v, t, .002)[:2]; finish(f'cebolas_saint{i + 1}', [(*used, 2600, 220)], look, 1., stone, ((V(.8, -6, -.8), V(0, 0, .63), 1.45), (V(-5, -3, .2), V(0, 0, .63), 1.45)))
