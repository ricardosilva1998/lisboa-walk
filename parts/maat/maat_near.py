# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The MAAT from close by: folded tiles, moulding in pieces, sloping edge slabs, stepped roof, railings, sunken way in, passage and glass front. Shapes come from maat.py."""
from common import *
import maat
from maat import lip, foot, rim, sill, east, roof, inside, delaunay_2d_cdt, Vector
UP = np.array([0, 0, 1.])
def unit(a): a = np.asarray(a, float); return a / (np.linalg.norm(a, axis=-1)[..., None] + 1e-12)
def flat(n): return np.c_[n, np.zeros(len(n))]
def tone(r, k, n=1): return [tuple(np.full(3, 1 + r.uniform(-k, k)))] * n
def bar(m, p, q, a, b, mat, tint=(1, 1, 1), caps=False):
    """Square bar from p to q; a, b: half its width and depth as vectors."""
    p, q, a, b = (np.asarray(x, float) for x in (p, q, a, b)); s = 1 if np.dot(np.cross(a, b), q - p) > 0 else -1; c = [(-1, -1), (1, -1), (1, 1), (-1, 1)][::s]
    return m.add([w + a * i + b * j for w in (p, q) for i, j in c], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + ([[3, 2, 1, 0], [4, 5, 6, 7]] if caps else []), mat, tint=tint)
def tiling(m, P, mat, W=.38, length=.65, seed=1, back=True, gap=.006, spread=.045, shade=None, relief=1.):
    """Thin staggered rectangles on a sheet of points (rows x columns, strips run down the rows)."""
    P = np.asarray(P, float); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[len(P) // 2], axis=0), axis=1))]; n = max(1, round(a[-1] / W)); W = a[-1] / n; r = np.random.default_rng(seed); off = r.uniform(-.1, .1, n) + np.arange(n) % 2 * .5; high = np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).max()
    lay(m, P, a, [([(k * W, s), (k * W + W, s), (k * W + W, s + length), (k * W, s + length)], None) for k in range(n) for s in length * (np.arange(-2, int(high / length) + 2) + off[k])], mat, r, back, gap, spread, shade, relief)
LEAN = [(80, 78), (110, 69), (125, 65), (145, 68), (170, 90), (195, 108), (225, 110), (240, 101), (251, 97)]          # angle between the lip and the strips at lip place u: they lean towards the middle of the building (photos 043, 084, 092)
W, LONG, ZIG = .27, .425, .084
def scales(m, P, u, s0=0., seed=1, back=True, at=None):
    """The white tiles: leaning strips 27 cm wide, cut every 44 cm by a line that zigzags, so the tiles are trapezoids; every second one has a corner folded up (photos 017, 043, 193). u: lip place of each column, s0: how far below the lip the sheet starts. Neighbouring sheets fit together."""
    a = arc(u) if at is None else at; K = np.arange(int(a[0] / PITCH) - 25, int(a[-1] / PITCH) + 26); A = np.radians(np.interp(arcu((K + .5) * PITCH), *zip(*LEAN))); cot, D = dict(zip(K, 1 / np.tan(A))), dict(zip(K, np.interp(K * PITCH, _S, _D))); r = np.random.default_rng(seed); high = np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).max(); T = []
    X = lambda k, s: k * PITCH - (s + s0) * cot[k]; cut = lambda k, j: LONG * j + D[k] + ZIG * (1 - 2 * ((j + k) % 2)) - s0
    for k in K[:-1]:
        for j in range(int((s0 - D[k]) / LONG) - 2, int((high + s0 - D[k]) / LONG) + 3):
            p = [(X(n, z), z) for n, z in ((k, cut(k, j)), (k + 1, cut(k + 1, j)), (k + 1, cut(k + 1, j + 1)), (k, cut(k, j + 1)))]
            if max(q[0] for q in p) > a[0] and min(q[0] for q in p) < a[-1]: T.append((p, 2 if (k + j) % 2 else None))
    lay(m, P, a, T, 'tiles', r, back, .008, .12, relief=.7)
def arc(u): return np.interp(u, _U, _S)
def arcu(s): return np.interp(s, _S, _U)
_U = np.linspace(79.5, 251, 700); _S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(lip(_U), axis=0), axis=1))]; PITCH = W * 1.05; _D = np.r_[0, np.cumsum(np.cos(np.radians(np.interp(_U, *zip(*LEAN))))[1:] * np.diff(_S))]          # _D: the cuts stay square to the strips on average
def clip(p, side):
    """Part of the polygon p on the side a x + b y >= c."""
    a, b, c = side; o = []; f = [a * x + b * y - c for x, y in p]
    for i in range(len(p)):
        q, z = p[i - 1], p[i]; e, g = f[i - 1], f[i]
        if (e >= 0) != (g >= 0): t = e / (e - g); o.append((q[0] + (z[0] - q[0]) * t, q[1] + (z[1] - q[1]) * t))
        if g >= 0: o.append(z)
    return o
def lay(m, P, a, tiles, mat, r, back, gap, spread, shade=None, relief=1.):
    """Real tiles on the sheet P. tiles: corners (metres along a, metres down the sheet) and the corner that is folded up; what hangs over the sheet's border is cut off. shade: how much light a point gets, 0..1."""
    P = np.asarray(P, float); R, C = P.shape[:2]; Nn = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); S = np.r_[np.zeros((1, C)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), axis=0)]; end = lambda x: float(np.interp(x, a, S[-1])); Q = []
    if back: k = max(1, C // 160); grid(m, (P - Nn * .03)[:, np.unique(np.r_[0:C:k, C - 1])], 'joint', smooth=True, flip=True)
    for p, up in tiles:
        x0, x1 = max(min(q[0] for q in p), a[0]), min(max(q[0] for q in p), a[-1]); y0, y1 = min(q[1] for q in p), max(q[1] for q in p); whole = x0 > a[0] and x1 < a[-1] and y0 > 0 and y1 < min(end(x0), end(x1))
        if not whole:
            if x1 - x0 < .01 or y1 < 0 or y0 > max(end(x0), end(x1)): continue
            e0, e1 = end(x0), end(x1); k = (e1 - e0) / (x1 - x0)
            for side in ((1, 0, a[0]), (-1, 0, -a[-1]), (0, 1, 0), (k, -1, k * x0 - e0)): p = clip(p, side) if len(p) > 2 else p
            p = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > .012]; up = None
            if len(p) < 3 or abs(sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))) < .006: continue
        Q.append((p, up))
    flat_ = np.array([q for p, _ in Q for q in p]); x = np.interp(flat_[:, 0], a, np.arange(C)); i = np.minimum(x.astype(int), C - 2); f = (x - i)[:, None]; X, N = np.zeros((2, len(flat_), 3))
    for c in np.unique(i):                                                      # point and normal of every corner, between its two columns
        w = i == c
        for e, g in ((c, 1 - f[w]), (c + 1, f[w])): t = np.interp(flat_[w, 1], S[:, e], np.arange(R)); b = np.minimum(t.astype(int), R - 2); t = (t - b)[:, None]; X[w] += g * (P[b, e] * (1 - t) + P[b + 1, e] * t); N[w] += g * (Nn[b, e] * (1 - t) + Nn[b + 1, e] * t)
    o = 0
    for q, up in Q:
        n = len(q); p, nn = X[o:o + n], N[o:o + n]; q = flat_[o:o + n]; o += n; e = unit(np.roll(p, -1, 0) - p); b = np.roll(e, 1, 0); edge = np.array([any(abs(q[y, 0] - x) + abs(q[(y + 1) % n, 0] - x) < 1e-6 for x in (a[0], a[-1])) for y in range(n)]); into = lambda d: (e * np.roll(d, 1)[:, None] - b * d[:, None]) / np.maximum(np.linalg.norm(np.cross(b, e), axis=1), .4)[:, None]; ins, one = into(np.where(edge, 0, r.uniform(.9, 1.1, n))) * gap, into(np.where(edge, 0, 1.)); h = .012 + r.normal(0, .0036, n) * relief + (q - q.mean(0)) @ r.normal(0, .014, 2) * relief
        if up is not None: h[up] += (.022 if mat == 'tiles' else .036) * r.uniform(.75, 1.15)
        b_ = lambda x, y: p + ins + one * x + nn * (h[:, None] - y); v = np.r_[p + ins - nn * .032, b_(0, .010 * relief), b_(.003 * relief, .003 * relief), b_(.010 * relief, 0)]; w = (q - q.min(0)) / 2.4; w += r.random(2) * (1 - w.max(0)).clip(0); t = tone(r, spread)[0]          # inside 0..1, so the glb stores it in half the bytes
        if shade: t = tuple(np.array(t) * shade(p.mean(0)))
        m.add(v[3 * n:], [[0, 3, 1], [1, 3, 2]] if n == 4 else [[0, b + 1, b] for b in range(1, n - 1)], mat, tint=t, uv=w); m.add(v, [[b + y, n + b + y, n + b + (y + 1) % n, b + (y + 1) % n] for b in (2 * n, n, 0) for y in range(n)], mat, True, t, np.r_[w, w, w, w]); m.t[-4 * n:] = [tuple(k * x for x in t) for k in (.2, .8, 1.12, 1.) for _ in range(n)]           # edges rounded over 1 cm, smooth; bright rim, dark down in the joint
        if mat == 'tiles':          # what stays of a tile from far: its own tone and the slope of light over it (photos 043, 062)
            f = (q[:, 1] - q[:, 1].min()) / max(np.ptp(q[:, 1]), 1e-6); f = (.82 + .30 * f) * (.86 if up is not None else 1.) * (.82 if r.random() < .12 else 1.) * .97
            m.t[-5 * n:] = [tuple(x * f[i % n] for x in c) for i, c in enumerate(m.t[-5 * n:])]
def wall(m, a, b, z0, z1, mat='lip', W=.8, length=2.2, n=12, seed=3, back=True):
    """Upright wall of big thin slabs from a to b (it looks to the right of that way); z0, z1 functions of 0..1 along it."""
    t = np.linspace(0, 1, n + 1); a, b = np.array(a, float), np.array(b, float); xy = a + (b - a) * t[:, None]; P = np.stack([np.c_[xy, [z1(q) * (1 - w) + z0(q) * w for q in t]] for w in np.linspace(0, 1, 4)]); tiling(m, P[::-1].transpose(1, 0, 2), mat, W, length, seed=seed, back=back, gap=.004)
def rail(m, p, h=1.08, bars=.095, post=2.1):
    """Railing of slanted steel bars, their slant drifting along the way, with thin posts and a round shiny handrail (photos 015, 016, 078, 082)."""
    p = along(p, .3); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; at = lambda x: np.array([np.interp(x, s, p[:, i]) for i in range(3)])
    for x in np.arange(.05, s[-1] - .4, bars): a, b = at(x) + (0, 0, .06), at(x + .36 + .1 * math.sin(x / 9)) + (0, 0, h); t = unit((b - a) * (1, 1, 0)); bar(m, a, b, t * .005, np.cross(UP, t) * .011, 'rail')
    for x in np.r_[np.arange(0, s[-1] - 1, post), s[-1]]: a = at(x); tube(m, [a - UP * .02, a + UP * h], .016, 'rail', n=6)
    e0, e1 = unit((p[0] - p[1]) * (1, 1, 0)), unit((p[-1] - p[-2]) * (1, 1, 0)); tube(m, np.r_[[p[0] + e0 * .4, p[0] + e0 * .36 + UP * h * .6, p[0] + e0 * .22 + UP * h * .93], p + UP * (h + .015), [p[-1] + e1 * .22 + UP * h * .93, p[-1] + e1 * .36 + UP * h * .6, p[-1] + e1 * .4]], .028, 'inox', n=10, caps=True); ribbon(m, p + UP * .05, [(-.02, 0), (.02, 0), (.02, .012), (-.02, .012)], 'rail')
def fence(m, p, h=1.0, post=1.6):
    """Low railing: flat dark posts, six wires, pale handrail (photo 069)."""
    p = along(p, .8); n = left(p); q = along(p, post); t = left(q); [bar(m, a, a + UP * h, (*(k * .02), 0), np.cross(UP, (*k, 0)) * .008, 'iron') for a, k in zip(q, t)]; [tube(m, p + UP * z, .007, 'rail', n=4) for z in np.linspace(.14, h - .13, 6)]; ribbon(m, p + UP * h, [(-.035, 0), (.035, 0), (.035, .014), (-.035, .014)], 'inox')
def glasswall(m, lo, hi, pitch=1.5, door=None, pale=0, mat='glass'):
    """Glass between two lines of points, dark frames; door: height of a cross bar; pale: share of panes with a pale film (photo 092)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(lo[:, :2], axis=0), axis=1))]; n = flat(left(lo)); f = lambda P, x: np.array([np.interp(x, s, P[:, i]) for i in range(3)]); J = np.linspace(0, s[-1], max(2, round(s[-1] / pitch) + 1)); r = np.random.default_rng(len(J))
    for x, y in zip(J, J[1:]): k = r.normal(0, .006, 2); grid(m, [[f(hi, x) + f(n, x) * k[0], f(hi, y) + f(n, y) * k[1]], [f(lo, x), f(lo, y)]], *(('pane', tuple(np.full(3, r.uniform(.25, 1)))) if r.random() < pale else (mat,)), smooth=False, flip=True)          # every pane stands a little differently, so each mirrors another bit of sky
    for x in J:
        a, b, w = f(lo, x), f(hi, x), unit(f(n, x))
        if b[2] - a[2] > .12: bar(m, a - w * .03, b - w * .03, np.cross(w, UP) * .025, w * .06, 'iron')
    for P, d in ((lo, .04), (hi, -.04)): ribbon(m, P + UP * d - n * .03, [(-.05, -.04), (.07, -.04), (.07, .04), (-.05, .04)], 'iron')
    if door: ribbon(m, lo + UP * door - n * .03, [(-.04, -.03), (.06, -.03), (.06, .03), (-.04, .03)], 'iron')
def skin(m):
    S = maat.skin(None)
    deep = np.linalg.norm(np.diff(S['over'][:, 0], axis=0), axis=1).sum()
    for i, (k, a, b, s0) in enumerate((('west', 79.5, 148, 0), ('over', 148, 210, 0), ('sill', 148, 210, deep), ('east', 210, 251, 0))): scales(m, S[k], np.linspace(a, b, S[k].shape[1]), s0, 20 + i)
    for p in (S['west'][-1], S['sill'][-1], S['east'][-1]): q = np.c_[p[:, :2] + left(p) * .1, p[:, 2]]; grid(m, np.stack([q + (0, 0, .1), q - (0, 0, .75)]), 'joint', smooth=False, flip=True)
def hall(m, o, g, G):
    """What shows through the glass: a simple lit room, pale back wall with doorways, white columns and rows of lamps."""
    n = left(g); d = 5. * np.clip((o - 147) / 9, .1, 1) * np.clip((205 - o) / 9, 0, 1); at = lambda p, k: p + np.c_[n * (d * k)[:, None], np.zeros(len(p))]; lo = at(g, 1.); hi = at(G, 1.); hi[:, 2] = np.maximum(G[:, 2] - .15, lo[:, 2] + .02); r = np.random.default_rng(8)
    for i in range(len(o) - 1):                                             # back wall in bays of different tones, every few a dark way through
        k = (i // 6) % 5; t = (.35,) * 3 if k == 3 else (tone(np.random.default_rng(i // 6), .18)[0])
        grid(m, [[hi[i], hi[i + 1]], [lo[i], lo[i + 1]]], 'ceil', t, False, True)
    grid(m, np.stack([g - (0, 0, .01), lo]), 'ceil', (.55, .52, .48), False); grid(m, np.stack([G - (0, 0, .02), hi]), 'ceil', (.9, .9, .9), False, True)
    for i in range(8, len(o) - 8, 11):
        p = at(g, .45)[i]; top = at(G, .45)[i][2]
        if d[i] > 2.5 and top - p[2] > .8: tube(m, [p, (p[0], p[1], top - .05)], .13, 'ceil', n=10)
    for k in (.3, .7):
        q = at(G, k) - (0, 0, .13)
        for i in range(3, len(o) - 4, 5):
            if d[i] > 2. and i % 15 == 3: ribbon(m, q[i:i + 2], [(-.07, -.03), (.07, -.03), (.07, 0), (-.07, 0)], 'bulb')
OPEN = 148.      # until 25 December 157: from the promenade the sky stood in the western third of the opening (photo 028: dark glass up to the tip); the glimpse of the station through it (photos 016, 062) is given up for that
FL = -4.65                                                                    # floor of the passage = top of the front steps
def opening(m):
    """The way in: a bowl of long narrow tiles that starts behind the low wall in the west and runs over the opening (photos 016, 061, 193), white ceiling, glass, low wall that ends like a ship's bow (photo 084)."""
    o = np.linspace(148, 210, 125); R = rim(o); n = left(R); d = 4.0 * np.interp(o, [195, 210], [1, .62]); I = R + np.c_[n * d[:, None], .25 * np.sin(np.clip((o - 148) / 62, 0, 1) * math.pi)]; I[:, 2] = np.maximum(I[:, 2], np.interp(o, [184, 196, 210], [-6, -1.1, -1.5]))
    w = I[np.searchsorted(o, 172)]; west = table([(148, 158.6, 16.4, -3.6), (152, 159.1, 16.5, -2.3), (156, 160.6, 16.6, -.9), (160, 163.3, 16.7, .12), (164, 167.2, 16.9, .62), (168, 170.6, 17.3, .84), (172, *w)]); k = o < 172; I[k] = west(o[k])
    c = (R + I) / 2 + np.c_[np.zeros((len(o), 2)), np.full(len(o), .3)] + np.exp(-((o - 148) / 9) ** 2)[:, None] * (-1.1, 1.0, .5); t = np.linspace(0, 1, 9)[:, None, None]; P = (1 - t) ** 2 * R + 2 * t * (1 - t) * c + t * t * I
    dim = lambda q: (lambda e: np.array([1, .95, .87]) * (.15 + .85 * math.exp(-e / 1.7)))(np.hypot(*(R[:, :2] - q[:2]).T).min())          # less and browner light the deeper in (photos 092, 193)
    k0 = np.searchsorted(o, OPEN)          # bowl, ceiling, glass and hall from here on
    tiling(m, P[:, k0:][::-1].transpose(1, 0, 2), 'reveal', .21, .75, seed=31, gap=.003, spread=.05, shade=dim, relief=.3)
    s = sill(o); ns = left(s); shelf = 1.5 * np.clip((o - 149) / 8, 0, 1); fl = np.c_[s[:, :2] + ns * shelf[:, None], s[:, 2] + .004]; back = np.c_[s[:, :2] + ns * 3.3, s[:, 2]]; g = np.stack([np.interp(np.interp(o, [148, 165, 210], [159.5, 169, 210]), o, back[:, i]) for i in range(3)], -1)          # the glass starts where the bowl ends
    G = g.copy(); G[:, 2] = np.maximum(table([(148, -2.15), (153, -.5), (158, .5), (164, 1.15), (171, 1.5), (180, 1.45), (190, 1.0), (198, .25), (205, -.7), (210, -1.2)])(o)[:, 0], g[:, 2] + .02)
    G[:, 2] = np.maximum(np.minimum(G[:, 2], np.where(o < 172, I[:, 2] - .12, 9)), g[:, 2] + .02)          # in the west the glass goes to the bowl's edge and closes in a point with it
    q = np.linspace(0, 1, 11)[:, None, None]; e = (I + G) / 2 + (0, 0, .42); C_ = (1 - q) ** 2 * I + 2 * q * (1 - q) * e + q * q * G; deep = .95 - .68 * q[:, 0, 0] ** .8; grid(m, C_[:, k0:], 'ceil', np.repeat(np.stack([deep, deep * 1.012, deep * 1.035], -1), len(o) - k0, 0), flip=True); glasswall(m, g[k0:], G[k0:], 1.55, None, mat='clear'); hall(m, o[k0:], g[k0:], G[k0:])
    L1 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s[:, :2], axis=0), axis=1))]; uv = lambda a: np.stack([np.c_[L1, np.zeros(len(o))], np.c_[L1, a]]) / 3.; grid(m, np.stack([s + (0, 0, .004), fl]), 'marble', smooth=False, uv=uv(shelf)); grid(m, np.stack([fl - (0, 0, .006), back]), 'floor', tint=(.6, .58, .55), smooth=False)
    ribbon(m, s + (0, 0, .0), [(-.02, -.03), (.03, -.03), (.03, .012), (-.02, .012)], 'lip', smooth=True)                                                  # white edge of the low wall
    p, f0 = s[-1], foot(210.); t0 = unit(f0 - foot(209.))[:2]; n0 = np.array([-t0[1], t0[0]]); x = np.linspace(0, 1, 14)[:, None]          # the low wall's end leans out at the top and turns into the passage in one sweep
    def bow(w): a = p[:2] * (1 - w) + f0[:2] * w; h = 1.1 + 2.3 * (1 - w) ** 1.7; return np.c_[(1 - x) ** 2 * a + 2 * x * (1 - x) * (a + t0 * h) + x * x * (a + t0 * h * .92 + n0 * 4.), np.full(len(x), p[2] * (1 - w) + f0[2] * w)]
    W = np.stack([bow(w) for w in np.linspace(0, 1, 7)]); T = W[0] + (0, 0, .004); a = arc(210.) + np.r_[0, np.cumsum(np.linalg.norm(np.diff(W[3], axis=0), axis=1))]; scales(m, W, arcu(a), 0, 33, at=a); e = W[-1]; e = np.c_[e[:, :2] + left(e) * .1, e[:, 2]]; grid(m, np.stack([e + (0, 0, .1), e - (0, 0, .4)]), 'joint', smooth=False, flip=True)
    m.add([*T, (*g[-1][:2], p[2] + .004), (*(p[:2] + ns[-1] * 1.), p[2] + .004)], [list(range(len(T) + 2))], 'marble'); ribbon(m, T, [(-.02, -.03), (.03, -.03), (.03, .012), (-.02, .012)], 'lip')
    u = np.linspace(170, 198.5, 60); h = np.array([(a, np.interp(a, foot(o)[:, 0], foot(o)[:, 1]), FL) for a in u]); h -= np.c_[left(h) * .42, np.zeros(60)]; tube(m, h + UP * .92, .02, 'iron', n=8, caps=True); [bar(m, a - UP * .02, a + UP * .92, (.022, 0, 0), (0, .006, 0), 'iron') for a in along(h, 1.6)]          # black handrail in front of the low wall (photos 060, 084)
    q = np.linspace(0, 1, 9)[:, None]; A = P[:, -1]; c = (I[-1] + G[-1]) / 2 + (0, 0, .3); B = (1 - q) ** 2 * I[-1] + 2 * q * (1 - q) * c + q * q * G[-1]; low = lambda P: np.c_[P[:, :2], np.full(len(P), FL)]       # end of the passage: white wall, then glass doors
    grid(m, np.stack([A, low(A)])[:, ::-1], 'ceil', smooth=False, flip=True); glasswall(m, low(B)[::-1], B[::-1], 1.25, 2.45, pale=.6); m.add([(*foot(198.)[:2], FL), (*R[-1][:2], FL), *low(A)[1:], *low(B)[1:]], [list(range(2 + 8 + 8))], 'floor')
    y = np.array([foot(204.)[:2] + n0 * 1.6 + t0 * 3.2 + n0 * z for z in (-3., 2.6)]); q = np.c_[along(y, .5), np.full(len(along(y, .5)), FL + .006)]; ribbon(m, q, [(-.11, 0), (.11, 0), (.11, .004), (-.11, .004)], 'iron')      # slot drain
def cut(line, step):
    """Points of a 3D line at evenly spaced joints, as index function."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; n = round(s[-1] / step); return np.linspace(0, s[-1], n + 1), lambda x: np.stack([np.interp(x, s, line[:, i]) for i in range(line.shape[1])], -1)
def width(u): return np.interp(u, [80, 84, 94, 190, 206, 226, 250.9], [.9, 1.3, 2.7, 2.7, 3.8, 3.5, .8])
def pieces(): p = lip(np.linspace(80.5, 250.93, 700)); return cut(np.c_[p, left(p)], 1.25)
def outer():
    """Outer edge of the border slabs: the roof's paving starts exactly there."""
    J, at = pieces(); q = at(np.array([x for a, b in zip(J, J[1:]) for x in (a, (a + b) / 2)] + [J[-1]])); q = q[(q[:, 0] > 82) & (q[:, 0] < 250)]; return [tuple(x) for x in q[:, :2] + unit(q[:, 3:]) * width(q[:, 0])[:, None]]
def edge(m):
    """Slim round moulding rolling over the lip, black gap, band of big smooth slabs, second gap before the paving; joints every 1.25 m (photos 015, 016)."""
    J, at = pieces(); s = np.arange(0, J[-1] + .3, .3); q = at(s); r = np.random.default_rng(5); F = np.linspace(0, 1, 9); W = width(q[:, 0]); n = unit(q[:, 3:]); Z = np.array([[roof(*(e[:2] + k * w * f)) for f in F] for e, k, w in zip(q, n, W)])
    k = np.exp(-.5 * (np.arange(-30, 31) * .3 / 2.6) ** 2); k /= k.sum(); line = np.convolve(np.pad(q[:, 2], 30, mode='edge'), k, 'valid'); Z = np.stack([np.convolve(np.pad(c, 30, mode='edge'), k, 'valid') for c in (Z - q[:, 2:3]).T], -1)          # the laser grid's bumps smoothed along the way: real slabs lie in one sweep
    def top(x, d): e = at(np.array([x]))[0]; k = unit(e[3:]); w = float(width(e[0])); f = d / w * 8; i = min(int(f), 7); z = np.array([np.interp(x, s, Z[:, i]), np.interp(x, s, Z[:, i + 1])]); g = min(1, max(0, (250.6 - e[0]) / 7)); q = e[:2] + k * d; return (*q, (e[2] + z[0] * (1 - f + i) + z[1] * (f - i) + .035 + .05 * min(1, d / 2.9)) * g + (roof(*q) + .006) * (1 - g))
    for a, b in zip(J, J[1:]):
        X = np.linspace(a + .017, b - .017, 4); Q = at(X); tint = tone(r, .1)[0]; rr = .12 * np.clip((251.5 - Q[:, 0]) / 7, .12, 1) * np.clip((Q[:, 0] - 79.5) / 3, .3, 1); w = width(Q[:, 0]); mid = np.where(w > 1.6, .86, w * .5); w_ = np.linspace(-.75, math.pi * .96, 10)
        roll = [[(*(e[:2] - unit(e[3:]) * (R * math.sin(t))), top(x, 0)[2] - R + R * math.cos(t)) for e, x, R in zip(Q, X, rr)] for t in w_[w_ > 0]]; flat_ = [[top(x, f * h) for x, h in zip(X, mid)] for f in (1, .97, .5, .02)]; down = [[(p[0], p[1], p[2] - .06) for p in flat_[0]]]
        G = np.array(down + flat_ + roll); grid(m, G[::-1], 'lip', tint)
        for i, e in ((0, 1), (-1, 0)): c = [tuple(p) for p in G[:, i]]; low = [(p[0], p[1], p[2] - .05) for p in c]; k = len(c); m.add(c + low, [[y, y + 1, k + y + 1, k + y][::1 if e else -1] for y in range(k - 1)], 'lip', tint=tuple(.7 * v for v in tint))          # sides in the joints
        B = np.array([[top(x, h + (o - h) * f + (.03 if not f else -.09 if f == 1 else 0)) for x, h, o in zip(X, mid, w)] for f in (0, .5, 1)]); grid(m, B, 'border', tuple(np.array(tint) * r.uniform(.85, 1.08)))
        c = np.array([*B[0], *B[1:, -1], *B[2][-2::-1], B[1, 0]]); k = len(c); m.add([*c, *(c - (0, 0, .07))], [[y, (y + 1) % k, k + (y + 1) % k, k + y][::-1] for y in range(k)], 'border', tint=(.7, .7, .7))
        X = np.linspace(a, b, 3); grid(m, np.array([[np.array(top(x, h)) - (0, 0, .055) for x, h in zip(X, width(at(X)[:, 0]) * f)] for f in (0, .3, .6, 1)]), 'joint'); grid(m, np.array([[np.array(top(x, float(width(at(np.array([x]))[0][0])) + f)) * (1, 1, 0) + (0, 0, roof(*top(x, float(width(at(np.array([x]))[0][0])) + f)[:2]) - .045) for x in X] for f in (-.14, .3)]), 'joint')
        e = at(X); grid(m, np.array([[(*(q[:2] - unit(q[3:]) * (R * .8 * math.sin(t))), top(x, 0)[2] - R + R * .8 * math.cos(t)) for q, x, R in zip(e, X, np.interp(e[:, 0], [79.5, 82.5, 244, 251], [.036, .12, .12, .015]))] for t in np.linspace(-.75, math.pi * .96, 6)])[::-1], 'joint')
PATHS = [[(112, 46), (140, 36), (165, 30), (185, 27), (205, 37), (225, 45), (252, 43)], [(80, -4), (100, 12), (118, 26), (140, 36)]]; LINE = np.concatenate([along(p, .5) for p in PATHS]); LIP = maat.LIPLINE[:, :2]; NTH = along(np.array(maat.NORTH), .5); H = .32
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def weight(u, v):
    """How much the roof is stepped here: nothing along the smooth way over the hill, full at its sides (photos 075, 110, 129)."""
    d = lambda L_: np.hypot(L_[:, 0] - u, L_[:, 1] - v).min(); pit = max(121 - u, u - 146, 10 - v, v - 17.5); return 0. if inside(maat.LAWN, u, v) or u < 128 else float(ss(3, 11, d(LINE)) * ss(4.3, np.interp(u, [186, 197], [11, 5.6]), d(LIP)) * ss(1., 2.6, d(NTH)) * ss(.2, 1.4, pit) * ss(128, 142, u) * (1 - ss(3.9, 4.7, roof(u, v))))
def roof_mesh(m):
    out, lawn, br = maat.outline(), [tuple(p) for p in along(maat.LAWN + maat.LAWN[:1], 1.)][:-1], outer(); pts = list(out); E = [(i, (i + 1) % len(out)) for i in range(len(out))]
    for ring, closed in ((lawn, True), (br, False), ([tuple(p) for p in along(maat.PIT + maat.PIT[:1], 1.5)][:-1], True)): k = len(pts); pts += ring; E += [(k + i, k + (i + 1) % len(ring)) for i in range(len(ring) - (not closed))]
    gu, gv = np.arange(118, 253, 1.1), np.arange(4, 66, 1.1); Z, W = (np.array([[f(a, b) for a in gu] for b in gv]) for f in (roof, weight)); num = {}
    def cross(i, j, k):
        """Point where height k * H crosses the grid edge i-j."""
        key = (min(i, j), max(i, j), k)
        if key not in num: a, b = Z[key[0]], Z[key[1]]; t = (k * H - a) / (b - a); num[key] = len(pts); pts.append(tuple(np.array([gu[key[0][1]], gv[key[0][0]]]) * (1 - t) + np.array([gu[key[1][1]], gv[key[1][0]]]) * t))
        return num[key]
    for j in range(len(gv) - 1):
        for i in range(len(gu) - 1):
            if max(W[j, i], W[j + 1, i + 1]) < .02 or not inside(out, gu[i] + .5, gv[j] + .5): continue
            for tri in (((j, i), (j, i + 1), (j + 1, i + 1)), ((j, i), (j + 1, i + 1), (j + 1, i))):
                z = [Z[t] for t in tri]
                for k in range(math.ceil(min(z) / H + 1e-9), math.floor(max(z) / H - 1e-9) + 1): c = [cross(tri[a], tri[b], k) for a, b in ((0, 1), (1, 2), (2, 0)) if (z[a] < k * H) != (z[b] < k * H)]; len(c) == 2 and E.append(tuple(c))
    P = np.array(pts); g = [(a, b) for a in np.arange(80, 251, 1.7) for b in np.arange(-6, 66, 1.7) if inside(out, a, b) and np.min(np.hypot(P[:, 0] - a, P[:, 1] - b)) > .8]; v, _, F, *_ = delaunay_2d_cdt([Vector(p) for p in pts + g], E, [], 0, 1e-4)
    V = np.array([(q.x, q.y) for q in v]); zv, wv = np.array([roof(*q) for q in V]), np.array([weight(*q) for q in V]); T, seen, band = {}, {}, br + [tuple(p[:2]) for p in lip(np.linspace(250, 82, 85))]
    def put(i, k): c = (k + .5) * H; return (*V[i], zv[i] + wv[i] * (c + .12 * (zv[i] - c) - zv[i]))
    for f in F:
        c = V[list(f)].mean(0)
        if not inside(out, *c) or inside(maat.PIT, *c) or inside(band, *c): continue
        a, b, d = V[list(f)]; f = list(f) if (b - a)[0] * (d - a)[1] - (b - a)[1] * (d - a)[0] > 0 else list(f)[::-1]; k = math.floor(zv[f].mean() / H); mat = 'grass' if inside(maat.LAWN, *c) else 'slabs'; T.setdefault(mat, []).append([(i, k) for i in f])
        for a, b in zip(f, f[1:] + f[:1]): seen[a, b] = k
    for mat, f in T.items(): used = list(dict.fromkeys(q for t in f for q in t)); at = {q: n for n, q in enumerate(used)}; m.add([put(*q) for q in used], [[at[q] for q in t] for t in f], mat, True)
    for (a, b), k in seen.items():                                             # upright faces of the steps
        o = seen.get((b, a), k)
        if o < k and max(wv[a], wv[b]) > .01: m.add([put(a, o), put(b, o), put(b, k), put(a, k)], [[0, 1, 2, 3]], 'riser')
def floor(u): return float(np.interp(u, [121.5, 144.5, 149.6], [roof(121.5, 14.6) - .02, -2.05, -2.15]))
def pit(m):
    """Sunken way in on the roof (photo 015)."""
    (a, b, c, d) = maat.PIT; f = lambda p, q: (lambda t: roof(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) + .02, lambda t: floor(p[0] + (q[0] - p[0]) * t)); u1 = 149.6; b2, c2 = (u1, b[1] + .6), (u1, c[1] - .6); w = np.linspace(0, 1, 6); grid(m, np.stack([[(a[0] - .35, a[1] - .1 + (d[1] - a[1] + .2) * t, roof(a[0] - .35, a[1] - .1 + (d[1] - a[1] + .2) * t) - .02) for t in w], [(a[0] + .5, a[1] + (d[1] - a[1]) * t, roof(a[0] + .5, a[1] + (d[1] - a[1]) * t) - .025) for t in w], [(b[0], b[1] + (c[1] - b[1]) * t, floor(b[0])) for t in w]]), 'slabs', smooth=False, flip=True); m.add([(*b, floor(b[0])), (*b2, floor(u1)), (*c2, floor(u1)), (*c, floor(c[0]))], [[0, 1, 2, 3]], 'slabs')          # starts a little under the roof's paving, so nothing gapes
    for p, q in ((d, c), (b, a)):
        z1, z0 = f(p, q); wall(m, p, q, lambda t: min(z0(t), z1(t)) - .3, z1, n=16, seed=int(p[1])); p, q = np.array(p[:2], float), np.array(q[:2], float); t = (q - p) / np.hypot(*(q - p)); o = np.array([-t[1], t[0]]); o = o if o @ (p - (np.array(a[:2]) + np.array(c[:2])) / 2) > 0 else -o          # ledge under the roof's ragged edge
        L_ = [[(*(p + (q - p) * k + o * e), roof(*(p + (q - p) * k + o * e)) - .03) for k in np.linspace(0, 1, 16)] for e in (0, .7)]; grid(m, np.array(L_), 'slabs', smooth=False, flip=(t[0] * o[1] - t[1] * o[0]) < 0)
    zc = (roof(*b) + roof(*c)) / 2 - .4; lo, sl = .35, lambda p, q, z: (lambda t: z + (lo - z) * t)
    for p, q, s in ((c, c2, 0), (b2, b, 1)): wall(m, p, q, lambda t: floor(p[0] + (q[0] - p[0]) * t), (lambda t: lo + (zc - lo) * t) if s else (lambda t: zc + (lo - zc) * t), n=6, seed=8 + s)
    P = np.stack([[(*(np.array(p) * (1 - t) + np.array(q) * t), zc + (lo - zc) * t) for p, q in ((c, c2), (b, b2))] for t in np.linspace(0, 1, 7)]); P = np.stack([P[:, 0] * (1 - x) + P[:, 1] * x for x in np.linspace(0, 1, 7)], 1); tiling(m, P, 'reveal', .42, 1.3, seed=41)
    m.add([(*c, zc), (*b, zc), (*b, roof(*b) + .05), (*c, roof(*c) + .05)], [[0, 1, 2, 3]], 'lip'); e = along([(*b2, floor(u1)), (*c2, floor(u1))], .5); glasswall(m, e, e * (1, 1, 0) + (0, 0, lo), 1.1, 2.15)
def rails(m):
    on = lambda P, z=.05: np.array([(u, v, roof(u, v) + z) for u, v in P]); u = np.linspace(147, 250, 120); p = lip(u); off = np.interp(u, [147, 184, 206, 232, 250], [.55, .55, 4.5, 6.5, 5.5]); l = p[:, :2] + left(p) * off[:, None]; (a, b, c, d) = maat.PIT; k = np.linspace(0, 1, 16)[:, None]
    rail(m, on(np.r_[np.array([(d[0] + 2, d[1] + .25)]) * (1 - k) + np.array([(c[0] + .3, c[1] + .25)]) * k, np.array([(b[0] + .3, b[1])]), l], .1)); br = along(np.array(HGT['bridge']), .5)
    q = [x for x in along([maat.LAWN[i] for i in (11, *range(12, 20))], .8) if np.hypot(*(br - x).T).min() > 2.6]; cutat = int(np.argmax(np.hypot(*np.diff(q, axis=0).T))) + 1; [fence(m, on(x, 0)) for x in (q[:cutat], q[cutat:])]; e = along(np.array(maat.NORTH), .8); i = left(e); e = (e - i * .7)[(e[:, 0] > 190) & (e[:, 0] < 251)]; rail(m, on(e, 0))
def north(m):
    """City side: grey steel boards under a white band."""
    q = along(np.array(maat.NORTH), .45); q = q[q[:, 0] < 251.1]; z = np.array([roof(a, b) for a, b in q]); nn = left(q); low = np.where(q[:, 1] > 48, -7.0, -6.45); O = lambda d, h: np.c_[q + nn * d, h]; grid(m, np.stack([O(-.45, z - .1), O(-.45, z + .16), O(.12, z + .16), O(.12, z - .55), O(0, z - .55)]), 'lip', smooth=False); r = np.random.default_rng(4); top = z - .54
    for i in range(len(q) - 1):
        if min(top[i], top[i + 1]) - max(low[i], low[i + 1]) < .05: continue
        t = tone(r, .05)[0]; a, b, n = q[i], q[i + 1], nn[i]; f = lambda p, d, h: (*(p + n * d), h); e = (b - a) * .06; s = [(a, .0), (a + e, .045), (b - e, .045), (b, 0)]; hi = lambda j: top[i] if j < 2 else top[i + 1]; m.add([f(p, d, hi(j)) for j, (p, d) in enumerate(s)] + [f(p, d, low[i]) for p, d in s], [[j, j + 1, 5 + j, 4 + j] for j in range(3)], 'panel', tint=t)
PIECES = (skin, opening, edge, roof_mesh, maat.end, pit, rails, north)
def all_(m): [f(m) for f in PIECES]
