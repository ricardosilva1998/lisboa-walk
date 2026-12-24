# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground from close by: steps with stone edges, quay border, old rail lines, rough stone slope, ramp wall, boundary wall, lamps. Lines and heights come from quay.py."""
from common import *
import maat, quay as Q
from quay import P0, WATER, YARD, QU, PATH, EDGE, ROAD, line, first, last, level, ramp, cols, NODES, N, RISE, skinfoot, fence, _w, _e
from maat_near import bar, tone
DU = NODES
def field(m, U, lo, hi, z, mat, cell=2.2, k=1., seed=0):
    """Ground between two lines, in pieces small enough for soft stains and unevenness."""
    w = max(abs(hi(u) - lo(u)) for u in U); n = max(1, round(w / cell)); P = np.array([[(u, lo(u) + (hi(u) - lo(u)) * i / n, z(u) if callable(z) else z) for u in U] for i in range(n + 1)]); x, y = P[..., 0], P[..., 1]
    s = np.sin(x * .31 + 1.7 * np.sin(y * .23 + seed)) * np.sin(y * .37 + 1.3 * np.sin(x * .17)) ; P[1:-1, 1:-1, 2] += .012 * s[1:-1, 1:-1]; t = k * (1 + .07 * s); grid(m, P, mat, np.stack([t, t * .995, t * .985], -1).reshape(-1, 3), True)
def wear(x, y):
    """Swell and colour of the yard's setts: darker ground with patches worn pale and sandy."""
    s = np.sin(x * .31 + 1.7 * np.sin(y * .23)) * np.sin(y * .37 + 1.3 * np.sin(x * .17)); w = np.clip(np.sin(x * .19 + 2 * np.sin(y * .13 + 1)) * np.sin(y * .27 + 1.6 * np.sin(x * .11)) + .35 * np.sin(x * .9 + y * .7) * np.sin(y * 1.1 - x * .4) - .25, 0, 1); k = 1 + .10 * s
    return s, np.stack([k + .75 * w, k + .66 * w, k + .52 * w], -1)
def worn(m, U, lo, hi, z):
    """Darker setts of the yard with patches worn pale and sandy (photos 165, 180, 220)."""
    n = 24; P = np.array([[(u, lo(u) + (hi(u) - lo(u)) * i / n, z(u)) for u in U] for i in range(n + 1)]); s, t = wear(P[..., 0], P[..., 1]); P[1:-1, 1:-1, 2] += .012 * s[1:-1, 1:-1]
    grid(m, P, 'calcada_yard', t.reshape(-1, 3), True)
def stepline(m, U, f, g, z0, z1, row, tread='calcada', low="step", band=.17, dirt=1.):
    """One step along the line f: upright face, rounded edge, stone band, then paving as far as g."""
    wide = lambda u: band * float(np.clip((z1(u) - z0(u)) / .07, .7, 1))          # where a step sinks into the paving its stone runs out in a point (photo 062)
    p = np.array([[(u, f(u), z0(u)), (u, f(u), max(z0(u), z1(u) - .014)), (u, f(u) + .014, z1(u)), (u, min(f(u) + wide(u), g(u)), z1(u))] for u in U]).transpose(1, 0, 2); o = (row * 7 % 8) * .4; r = np.random.default_rng(row); c = r.random() * 3.2; h = [p[:, :, 2].max(0) - p[i, :, 2] for i in range(2)]; x = np.array(U) + c
    uv = np.stack([np.c_[x, o + .395 - h[0]], np.c_[x, o + .395 - h[1]], np.c_[x, o + .4 + 0 * x + .012], np.c_[x, o + .4 + .012 + (p[3, :, 1] - p[2, :, 1]) * .97]]) / 3.2; t = np.array([.80, .95, 1.05, 1.0]); tint = (np.array([(a, a * .98, a * .95) for a in t])[:, None] * np.broadcast_to(dirt, (len(U), 3))).reshape(-1, 3); grid(m, p, low, tint, False, uv=uv)
    if tread: field(m, U, lambda u: min(f(u) + wide(u), g(u)), g, z1, tread, 1.2, seed=row)
def steps(m):
    line = lambda i: (lambda u: first(u) + (last(u) - first(u)) * i / (N - 1)); end = lambda u: skinfoot(u) + (.3 if u < 148 else .55 if u < 199 else 9 if u < 211 else .6)
    for i in range(N):
        f = line(i); g = line(i + 1) if i + 1 < N else end; A, B = _w(P0 + RISE * (i + 1)), _e(P0 + RISE * i); U = [max(A, 84), *[u for u in cols(84, 256) if max(A, 84) + 1e-3 < u < B - 1e-3], B]
        top = i + 1 == N; stepline(m, U, f, g, lambda u: level(i, u), lambda u: level(i + 1, u), i, None if top else 'calcada')
        for c, d, mat in ((84, A, 'step'), (B, 256, 'calcada')) + (((A, 203, 'step'), (203, B, 'calcada')) if top else ()):               # ramp in the west, sinking plaza in the east: no step here
            U = NODES[(NODES > c + 1e-6) & (NODES < d - 1e-6)]
            if d - c > .01: field(m, [c, *U, d], (lambda u: f(u) + .168 * float(np.clip((level(i + 1, u) - level(i, u)) / .07, .12, 1))) if top and c == A else f, g, lambda u: level(i + 1, u), mat, 1.5)
    field(m, cols(116.3, 152), lambda u: first(u) - float(np.interp(u, [116.3, 138, 152], [1.3, .95, .02])), first, lambda u: level(0, u) + .012, 'border', 1.5)          # smooth strip along the foot of the steps (photo 084)
    U = cols(79.5, 116.3); w = lambda u: float(np.interp(u, [79.5, 90, 100, 116.3], [-9.2, -6.6, -4.2, -.9])); t = lambda u: float(np.interp(u, [79.5, 116.3], [-3.9, -5.85])); field(m, U, w, first, ramp, 'step', 1.5)
    field(m, cols(79.5, 84.2), first, lambda u: float(maat.lip([u])[0][1]) + .12, lambda u: ramp(u) - .004, 'step', 1.5)                     # landing where the ramp meets the tip of the roof
    s = Mesh(); n = 4.7; pane(s, [(0, P0 - .1), (n, P0 - .1), (n, -3.95), (0, -3.95)], [], 0, 'border'); box(s, -.3, .0, 0, n, -3.95, -2.95, 'border', .015, back=True); stand(m, s, (79.5, -4.5), (79.5, -9.2))                       # its end, with a parapet towards the station
    J = np.arange(79.5, 116.3, 1.6); r = np.random.default_rng(9)
    for a in J:                                                                # ramp wall of smooth pale stones, 1.6 m long
        b = min(a + 1.6, 116.3); a += .003; b -= .003; c = tone(r, .05)[0]; q = [(a, w(a)), (b, w(b))]; f = lambda d, h: [(u, v + d, h(u) if callable(h) else h) for u, v in q]; P = [f(-.15, P0 - .1), f(-.15, lambda u: t(u) - .012), f(-.138, t), f(.138, t), f(.15, lambda u: t(u) - .012), f(.15, P0 - .1)]; grid(m, np.array(P), 'border', c, False); m.add([q_[1] for q_ in P], [list(range(6))[::-1]], 'border', tint=c); m.add([q_[0] for q_ in P], [list(range(6))], 'border', tint=c)
    h = np.array([(u, w(u) + .22, max(ramp(u) + .9, t(u) - .25)) for u in np.linspace(80, 116, 40)]); tube(m, h, .021, 'rail', n=6, caps=True); [tube(m, [p + (0, -.08, -.05), p + (0, 0, -.05), p], .009, 'rail', n=5) for p in h[1::3]]
    L_ = along([(u, skinfoot(u) - .75, 0) for u in np.linspace(118, 197, 60)], 3.1)                               # round lights let into the slabs along the wall (photo 077)
    for u, v, _ in L_: z = level(N, u); ring = lambda q, h: [(u + q * math.cos(a), v + q * math.sin(a), z + h) for a in np.arange(12) * math.tau / 12]; m.add(ring(.135, .003), [list(range(12))], 'rail'); m.add(ring(.105, .006), [list(range(12))], 'iron')
LINES = [(3.7, .10), (4.3, .075), (4.56, .075), (5.9, .07), (6.24, .07)]                      # old crane rails: distance from the quay edge, width (photos 062 and 092, scaled to the laser's first step)
def quay(m):
    U = NODES; back = lambda u: fence(u) if u < 74 else np.interp(u, [74, 79.5, 90, 100, 116.3], [-12.4, -9.1, -6.5, -4.1, -.8]) if u < 116.3 else first(u); r = np.random.default_rng(2); P = np.array([[(u, (q := QU(u) + 1.55) + (back(u) - q) * i / 9, P0 + ((YARD if u <= 79.6 else P0) - P0) * i / 9) for u in U] for i in range(10)]); x, y = P[..., 0], P[..., 1]
    s = np.sin(x * .29 + 1.7 * np.sin(y * .21)) * np.sin(y * .41 + 1.3 * np.sin(x * .19)); P[1:-1, 1:-1, 2] += .014 * s[1:-1, 1:-1]; k = 1 + .08 * s; grid(m, P, 'calcada', np.stack([k, k, k * .985], -1).reshape(-1, 3), True)
    for i, (d0, d1) in enumerate(((0, .78), (.784, 1.55))):                    # two rows of big slabs along the edge
        for a in np.arange(-114 + i * .7, 300, 1.45):
            u = np.array([a + .004, min(a + 1.446, 300)]); q = np.array([QU(v) for v in u]); z = P0 + .012 + r.normal(0, .003); c = tone(r, .09)[0]; v = [(u[0], q[0] + d0 + .01, z), (u[1], q[1] + d0 + .01, z), (u[1], q[1] + d1 - .004, z), (u[0], q[0] + d1 - .004, z)]; m.add(v + [(a_, b_ - (.01 if j < 2 else -.002), z - .02) for j, (a_, b_, _) in enumerate(v)], [[0, 1, 2, 3], [4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3]], 'border', tint=c); u.size
    for k, (d, w) in enumerate(LINES):                                          # each line is one row of dark stones let into the paving
        c = np.cumsum(r.uniform(.22, .36, 1900)) - 114; c = c[c < 300]; v = np.array([QU(u) for u in c]) + d; ok = (v[:-1] < np.array([back(u) for u in c[:-1]]) - .2) ; a_, b_ = np.c_[c[:-1], v[:-1]][ok], np.c_[c[1:], v[1:]][ok]; e = w * r.uniform(.47, .53, (len(a_), 2)); f = r.normal(0, .004, len(a_)); z = np.full(len(a_), P0 + .024)
        P = np.stack([np.c_[a_[:, 0], a_[:, 1] + f - e[:, 0], z], np.c_[b_[:, 0], b_[:, 1] + f - e[:, 1], z], np.c_[b_[:, 0], b_[:, 1] + f + e[:, 1], z], np.c_[a_[:, 0], a_[:, 1] + f + e[:, 0], z]], 1).reshape(-1, 3); m.add(P.tolist(), [[i, i + 1, i + 2, i + 3] for i in range(0, len(P), 4)], 'basalt', tint=np.repeat(r.uniform(1.6, 3.4, (len(a_), 1)) * [1, .98, .93], 4, 0))
    K, a, b = 9, 118, 245; h = 3.55 / K; u_ = cols(a, b)
    for i in range(12):                                                        # stone steps into the river, green and black near the water
        o = lambda d: (lambda u: QU(u) - d); z = P0 - h * i; k = np.interp(i, [0, 4, 5, 6, 7, 8, 12], [1, .9, .78, .5, .14, .08, .06]) * (np.array([1, 1, 1]) if i < 6 else np.array([.85, 1, .62])); u_ = np.linspace(a, b, 260); g_ = np.random.default_rng(70 + i); wet = np.clip(np.sin(u_ * .37 + i * 2.1) + .7 * np.sin(u_ * 1.3 + i) + g_.normal(0, .08, len(u_)), 0, 1)[:, None]; k = k * (1 - wet * (.5 if i >= 6 else 0) * np.array([1.15, .8, 1.25])) * g_.uniform(.82, 1.12, (len(u_), 1)); stepline(m, u_, o(.92 * (i + 1)), o(.92 * i), lambda u: z - 2 * h, lambda u: z - h, i + 3, None, 'step' if i < 6 else 'wetstep', 1.2, k)
    U_ = np.linspace(a, b, 420); Q_ = np.array([QU(v) for v in U_]); g_ = np.random.default_rng(91); ph = g_.uniform(0, 6, (7, 3))
    for i, green, up in ((4, (.62, .72, .34), .45), (5, (.34, .52, .10), .6), (6, (.20, .34, .06), 1), (7, (.07, .12, .03), 1), (8, (.05, .07, .025), 1)):      # tide: thin pale green above, dark and wet below; each patch fades into the stone behind it
        z = P0 - h * (i + 1) + .005; d = .92 * (i + 1); n = sum(np.sin(U_ * f + q) / f ** .35 for f, q in zip((.21, .77, 2.3), ph[i - 4])); w = (.10 + .08 * (i - 4)) * up * np.clip(1 + .5 * n, .15, 1.8)
        base = np.interp(i, [0, 4, 5, 6, 7, 8, 12], [1, .9, .78, .5, .14, .08, .06]) * (np.array([1, 1, 1]) if i < 6 else np.array([.85, 1, .62])); mix = np.clip(.75 + .2 * n, .3, 1)[:, None]; t = np.array(green) * mix + base * (1 - mix)
        grid(m, [np.c_[U_, Q_ - d + w, np.full(len(U_), z)], np.c_[U_, Q_ - d - .006, np.full(len(U_), z)], np.c_[U_, Q_ - d - .008, z - .16 - 0 * U_]], 'wetstep', np.concatenate([np.tile(base, (len(U_), 1)), t, t * .8]), False, True)
    stepline(m, u_, o_ := (lambda u: QU(u)), lambda u: QU(u) + .02, lambda u: P0 - h, lambda u: P0 + .01, 2, None, band=.02); prof = [(0, P0), (3, -7.9), (5.6, -8.9), (7.5, -9.7), (9.3, -10.5), (12, WATER)]
    for u, s in ((a, 1), (b, -1)):
        for q, w in (([(d, z) for d, z in prof], s), ([(.92 * j, P0 - h * n) for i in range(12) for j, n in ((i, i), (i, i + 1))] + [(11.04, WATER)], -s)): m.add([(u, QU(u) + .3, WATER), (u, QU(u) + .3, P0), *[(u, QU(u) - d, z) for d, z in q]], [list(range(len(q) + 2))[::w]], 'step', tint=(.8, .78, .75))
    D = np.linspace(0, 12, 40); Z = np.interp(D, *zip(*prof)); g = np.random.default_rng(5)
    for lo, hi in ((-114, a), (b, 300)):                                       # slope of flat slabs: dry and nearly white above, then an unbroken band of the tide, brown green, moss in places, black weed at the water (photos 012, 020, 171)
        X = np.linspace(lo, hi, round((hi - lo) / .6) + 1); ns = g.normal(0, .016, (len(D), len(X))); ns[0] = 0; ns[:, [0, -1]] = 0; wave = lambda *q: sum(np.sin(X * f_ + p_) for f_, p_ in q) / len(q); tide = Z[:, None] + .10 * wave((.31, 0), (.83, 2), (1.9, 1)) + g.normal(0, .11, ns.shape) + .07 * np.sin(X * 4.3 + D[:, None] * 5) * np.sin(X * 1.7 - D[:, None] * 2)
        C = np.stack([np.interp(tide, [-10.1, -9.8, -9.62, -9.4, -9., -8.3, -8.14, -7.9], q) for q in ([.040, .050, .085, .22, .33, .43, .80, 1.03], [.032, .040, .072, .195, .275, .36, .76, 1.01], [.024, .028, .045, .11, .16, .225, .68, .97])], -1); moss = (np.interp(tide, [-9.65, -9.5, -9.25, -8.75], [0, 1, 1, 0]) * np.clip(1.5 * wave((.17, 1), (.41, 0), (1.1, 3)) + .35, 0, 1))[..., None]; C = C * (1 - .8 * moss) + np.array([.12, .18, .035]) * .8 * moss
        P = np.array([[(u, QU(u) - d, z) for u in X] for d, z in zip(D, Z)]); P[..., 2] += ns; grid(m, P[::-1], 'rock', C[::-1].reshape(-1, 3), True)
def railing(m, a, b, z0, z1, gap=.13, mat='sash', ring=True, foot=0.):
    """Iron fence between two points of the plan, with a row of small arches under its upper bar (photo 222)."""
    a, b = np.array(a, float), np.array(b, float); n = max(2, round(math.dist(a, b) / gap)); d = (b - a) / n; e = d / np.hypot(*d); at = lambda t, z: np.array([*(a + d * t), z]); up = lambda t: z0 + foot * t / n
    for i in range(n + 1): bar(m, at(i, up(i)), at(i, z1 + foot * i / n + (.06 if i % 2 else 0)), [*(e * .009), 0], [-e[1] * .009, e[0] * .009, 0], mat, caps=True)
    for z in (.10, z1 - z0 - .04) + ((z1 - z0 - .2,) if ring else ()): bar(m, at(0, up(0) + z), at(n, up(n) + z), [0, 0, .014], [-e[1] * .011, e[0] * .011, 0], mat, caps=True)
    if ring: [tube(m, [at(i + q, z1 - .19 + .13 * math.sin(math.pi * q)) for q in (0, .2, .5, .8, 1)], .007, mat, n=4) for i in range(n)]
def leaf(m, a, b, z0, z1, bars=0.):
    """Sheet metal leaf of a gate with raised panels; bars: height of its open upper part (photos 222, 223)."""
    s = Mesh(); n = math.dist(a, b); y = z1 - bars; g = (.80, .84, .90); box(s, -.02, .02, .02, n - .02, z0, y, 'sash', back=True, tint=g); k = 1 if bars else 2
    for f in (1, -1):
        for i in range(k):
            for p, q in ((z0 + .1, z0 + (y - z0) * .36), (z0 + (y - z0) * .42, y - .1)):
                c, e = n * i / k + .11, n * (i + 1) / k - .11; [box(s, *sorted((f * .02, f * .034)), c0, c1, h0, h1, 'sash', back=True, tint=(.9, .95, 1)) for c0, c1, h0, h1 in ((c, e, p, p + .035), (c, e, q - .035, q), (c, c + .035, p + .036, q - .036), (e - .035, e, p + .036, q - .036))]
    stand(m, s, a, b)
    if bars: railing(m, a, b, y, z1, .13)
    else: railing(m, a, b, y - .1, y + .17, .13, ring=False)
def cap(s, o, y, z, w, d, tall=False):
    """Flat stepped slab on a pier: the widest course lies in the middle (photos 220, 221)."""
    for k, (g, h0, h1) in enumerate(((.05, 0, .06), (.12, .06, .17), (.05, .17, .225)) if not tall else ((.05, 0, .07), (.11, .07, .16), (.18, .16, .31), (.10, .31, .37), (.0, .37, .43))): box(s, o - w - g, o + w + g, y - d - g, y + d + g, z + h0, z + h1, 'white', .012, back=True, tint=(1, 1, 1.02))
def fencewall(m):
    """Boundary wall along the promenade (photos 218, 220 to 223): white foot, brick, cream panels in painted frames, brick teeth over them, white band, one more course of brick, flat caps. o > 0 is the river side."""
    r = np.random.default_rng(12); B, T, W0, W1 = -6.04, -3.86, -4.10, -3.985; low = (1.02, 1.01, 1.)
    def bay(s, y0, y1, k):
        """Wall between two piers with k panels."""
        n = y1 - y0; w = (n - .19 - .36 * (k - 1)) / k; P = [y0 + .095 + i * (w + .36) for i in range(k)]; box(s, -.22, .22, y0, y1, YARD - .15, B, 'white', .02, back=True, tint=low)
        holes = [[(a, -5.88), (a + w, -5.88), (a + w, -4.34), (a, -4.34)] for a in P]
        for f in (1, -1):
            pane(s, [(y0, B), (y1, B), (y1, W0), (y0, W0)], holes, f * .17, 'brick', flip=f < 0)
            for a in P:
                b = a + w; q = holes[P.index(a)]; e = [(b, -5.88, a, -5.88), (b, -4.34, b, -5.88), (a, -4.34, b, -4.34), (a, -5.88, a, -4.34)]; [s.add([(f * .17, u, v), (f * .17, c, d), (f * .14, c, d), (f * .14, u, v)], [[0, 1, 2, 3][::-f]], 'brick2') for u, v, c, d in e]
                y, z, h = .10, .10, .11; corner = lambda cy, cz, t0: [(cy + h * math.cos(t0 + t), cz + h * math.sin(t0 + t)) for t in np.linspace(0, -math.pi / 2, 4)]; c = [*corner(a + y, -5.88 + z, math.pi / 2), *corner(b - y, -5.88 + z, math.pi), *corner(b - y, -4.34 - z, -math.pi / 2), *corner(a + y, -4.34 - z, 0)]          # corners cut out in quarter circles
                pane(s, q, [c], f * .14, 'white', (1.03, 1.02, 1.), flip=f < 0); t = Mesh(); prism(t, c, 0, .022, 'cream_wall', .006, tone(r, .02)[0]); t.v = [(f * (o + .1401), v, z_) for o, v, z_ in t.v]; t.f = [g[::f] for g in t.f]; s.join(t)
                m_ = max(3, round(w / .28)); g = w / m_
                if f > 0:                                                      # teeth of brick hang over the frame, each on a wider one
                    for i in range(m_): c0 = a + g * (i + .5); box(s, .141, .20, c0 - .055, c0 + .055, -4.43, -4.335, 'brick2'); box(s, .17, .215, c0 - .105, c0 + .105, -4.334, -4.255, 'brick')
        box(s, -.205, .23, y0, y1, -4.17, W0, 'brick2', back=True); lip_ = [(-.245, W0), (.265, W0), (.265, W0 + .05), (.17, W1), (-.15, W1), (-.245, W0 + .05), (-.245, W0)]; run(s, lip_, y0, y1, 'white', (1, 1, 1.02), 1e9); box(s, -.13, .15, y0, y1, W1, T, 'brick', back=True)
    end = lambda s, y: box(s, -.165, .165, y, y + .02, B, W0, 'brick', back=True)          # closes a wall that ends against a house
    def pier(s, y, d=.25, tall=False):
        w = .24 if not tall else .36; top = -3.80 if not tall else -3.46; box(s, -w - .05, w + .05, y - d - .05, y + d + .05, YARD - .15, B + .02, 'white', .02, back=True, tint=low); box(s, -w, w, y - d, y + d, B + .02, W0, 'brick', back=True); box(s, -w - .05, w + .05, y - d - .035, y + d + .035, W0, W1, 'white', .012, back=True); box(s, -w, w, y - d, y + d, W1, top, 'brick', back=True); cap(s, 0, y, top, w, d, tall)
        if tall: [box(s, *sorted((f * w, f * (w + .035))), y - .11, y + .11, -4.42, top, 'white', back=True) for f in (1, -1)]          # white cross on the gate piers
    def low_bay(s, y0, y1):
        """Low wall with an iron fence on it before the smallest building (photo 222)."""
        box(s, -.22, .22, y0, y1, YARD - .15, B, 'white', .02, back=True, tint=low); box(s, -.17, .17, y0, y1, B, -5.42, 'brick', back=True); box(s, -.24, .24, y0, y1, -5.42, -5.31, 'white', .02, back=True); k = max(2, round((y1 - y0) / 1.25)); g = (y1 - y0) / k; [box(s, .17, .182, y0 + g * i + .16, y0 + g * (i + 1) - .16, -5.88, -5.56, 'cream_wall') for i in range(k)]
    S_ = math.hypot(1, .196); at = lambda u: (u, fence(u))
    def part(a, b, marks):
        """marks: (u, 'p' pier or 't' tall pier); between them (panels) or 'f' fence, 'g' small gate."""
        s = Mesh(); Y = lambda u: (u - a) * S_; edge = None
        for q in marks:
            if isinstance(q, tuple): u, kind = q; half = dict(p=.25, t=.38)[kind]; pier(s, Y(u), half, kind == 't'); lo = Y(u) - half; hi = Y(u) + half
            if not isinstance(q, tuple): between = q; continue
            if edge is not None:
                if between == 'f': low_bay(s, edge, lo); railing(m, at(a + (edge + .03) / S_), at(a + (lo - .03) / S_), -5.31, -4.06)
                elif between == 'g': mid = (edge + lo) / 2; [leaf(m, at(a + (x + .02) / S_), at(a + (y - .02) / S_), YARD + .04, -4.1, 1.25) for x, y in ((edge, mid), (mid, lo))]
                else: bay(s, edge, lo, between)
            edge = hi
        return s, Y, edge
    s, Y, _ = part(3.9, 46.4, [(5.72, 'p'), *sum([[2, (5.72 + 3.655 * i, 'p')] for i in range(1, 11)], []), 2, (45.95, 't')]); bay(s, 0, Y(5.72) - .25, 1); end(s, 0); stand(m, s, at(3.9), at(46.4))
    s, *_ = part(50.2, 69.8, [(50.6, 't'), 1, (53.2, 'p'), 2, (56.9, 'p'), 'f', (59.7, 'p'), 'g', (61.6, 'p'), 'f', (65.4, 'p'), 2, (69.4, 't')]); stand(m, s, at(50.2), at(69.8))
    s, *_ = part(73.2, 74, [(73.65, 't')]); stand(m, s, at(73.2), at(74))
    for a, b in ((46.36, 50.19), (69.81, 73.24)): c = (a + b) / 2; [leaf(m, at(x), at(y), YARD + .05, -4.2) for x, y in ((a, c - .01), (c + .01, b))]
    s, Y, e = part(-18, -13.1, [(-17.75, 'p')]); bay(s, e, Y(-13.1), 2); stand(m, s, at(-18), at(-13.1)); s = Mesh(); n = math.dist(at(-8.5), at(-4.2)); bay(s, 0, n, 2); end(s, n - .02); stand(m, s, at(-8.5), at(-4.2))
    for u in (-12.74, -8.86):                                                  # striped piers of the way in, with a white block between the bricks and a lamp frame on top (photos 012, 186)
        s = Mesh(); box(s, -.42, .42, -.42, .42, YARD - .15, B, 'white', .02, back=True, tint=low); z = B
        for j, h in enumerate((.42, .22, .42, .22, .42, .22, .42)): k = .36 if j % 2 == 0 else .375; box(s, -k, k, -k, k, z, z + h, 'white' if j % 2 else 'brick', .008 if j % 2 else 0, back=True); z += h
        cap(s, 0, 0, z, .36, .36, True); [tube(s, [(x, y, z + .42), (0, 0, z + 1.25), (0, 0, z + 1.6)], .011, 'steel', n=5) for x, y in ((-.2, 0), (.2, 0), (0, .2))]; v = fence(u); stand(m, s, (u, v), (u + 1, v + .196))
    for s_, u0 in ((1, -12.34), (-1, -9.26)):                                  # its two leaves stand open, turned inwards
        a = np.array([u0, fence(u0) + .1]); d = np.array([.12 * s_, 1]); d /= np.hypot(*d); railing(m, a, a + d * 1.6, YARD + .1, YARD + 2.35, .11, 'iron', False)
def yard(m):
    """Forecourt, garden path, pavement up to its kerb at ROAD(u); the avenue there is parts/belem_river's."""
    A = HGT['north']; zg = line((74, YARD), (84, P0)); U = np.array(sorted({*np.linspace(-114, 74, 95), -52, -50, 38, 52})); worn(m, U, fence, EDGE, lambda u: YARD); plate(m, [(74, fence(74)), (79.5, -9.1), (79.5, -4.6), *A[:9], (84, EDGE(84)), (74, EDGE(74))], YARD, 'calcada_yard')
    V = np.array(sorted({*np.linspace(-114, 84, 90), *(-90, -50, -35, 4, 38, 74)})); field(m, V, EDGE, lambda u: ROAD(u) - .16, zg, 'calcada', 2.4, .97); ends = np.r_[V, np.linspace(84, 111, 12)[1:]]
    for a, b in zip(ends, ends[1:]): c = tone(RND, .08)[0]; k = lambda d, h: [(u, ROAD(u) - d, zg(u) + h) for u in (a, b)]; grid(m, [k(.16, -.02), k(.16, .012), k(.012, .012), k(0, 0), k(0, -.3)][::-1], 'greystone', c, False, True)
    plate(m, [(111, 68), *[(u, ROAD(u)) for u in ends[::-1] if 84 <= u < 111], (84, 55), *A[9:], (251, 37.2), (256, 37.2), (256, first(256)), (300, first(300)), (300, 68)], P0, 'calcada', (.94, .94, .93)); fencewall(m)
    for u in np.arange(-88, 74, 32.): lamp(m, u, fence(u) - .85, P0)
    for u in (-97, -71, -46, -27, 12, 36, 66, 96): litter(m, u, QU(u) + 2.3, P0)          # black bins along the river side (photos 088, 139)
def square(m):
    """The square between the halls and the river wall (photos 165, 201, 217): stains and worn ways on the setts, bands and patterned paving, the old wagon rails, jointed stone benches, kerbed beds."""
    r = np.random.default_rng(31); Z = YARD + .016
    U, V = np.arange(-46, -1.9, .55), np.arange(-23.5, 7.6, .55); x, y = np.meshgrid(U, V); sw, t = wear(x, y)
    def noise(step):                                                            # soft value noise, 0..1
        g = r.random((int(32 / step) + 3, int(46 / step) + 3)); a, b = (x + 46) / step, (y + 23.5) / step; i, j = a.astype(int), b.astype(int); f, h = a - i, b - j
        return g[j, i] * (1 - f) * (1 - h) + g[j, i + 1] * f * (1 - h) + g[j + 1, i] * (1 - f) * h + g[j + 1, i + 1] * f * h
    stain = np.clip((.6 * noise(2.6) + .4 * noise(1.1) - .56) * 4.5, 0, 1); spot = np.clip((noise(.8) - .76) * 6, 0, 1); way = np.zeros_like(x)
    for line in (((-10, -26), (-12.5, -19), (-15, -9), (-13, 0), (-10.5, 5)), ((-45, -9), (-30, -8.5), (-15, -9)), ((-15, -9), (-6, -10.5))):          # where people walk: gate, stairs, ticket doors
        for (a, b), (c, d) in zip(line, line[1:]):
            q = np.clip(((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1); way = np.maximum(way, np.clip(1.5 - np.hypot(x - a - q * (c - a), y - b - q * (d - b)) / (1.1 + .5 * noise(3.)), 0, 1))
    edge = np.clip(np.minimum(np.minimum(x + 46, -2 - x), np.minimum(y + 23.5, 7.5 - y)) / 2.5, 0, 1); f = 1 + edge * (-.34 * stain - .28 * spot + .42 * way * (.6 + .4 * noise(.9)) + .12 * (noise(1.4) - .5))
    grid(m, np.stack([x, y, YARD + .008 + .012 * sw], -1), 'calcada_yard', (t * f[..., None] * np.stack([np.ones_like(f), 1 - .02 * stain, 1 - .06 * stain], -1)).reshape(-1, 3), True)
    def slabs(u0, u1, v0, v1, a, b, cols, z=Z + .012, shift=0.):               # a band of separate slabs a x b with open joints
        for j, v in enumerate(np.arange(v0, v1 - .01, b)):
            for i, u in enumerate(np.arange(u0 - shift * (j % 2), u1 - .01, a)):
                p, q, c, d = max(u, u0) + .012, min(u + a, u1) - .012, v + .012, min(v + b, v1) - .012
                if q - p > .1: k = r.uniform(.8, 1.08) * (1 - .25 * (r.random() > .9)); m.add([(p, c, z), (q, c, z), (q, d, z), (p, d, z)], [[0, 1, 2, 3]], 'border', tint=tuple(k * np.array(cols[(i + j * 2) % len(cols)])))
    pink, ochre, grey, pale = (1.0, .74, .66), (1.02, .86, .55), (.62, .63, .65), (1.05, 1.02, .95)
    slabs(-44, -3, -15.9, -13.5, .9, .6, (pink, pale, pink), shift=.45); slabs(-37, -35.4, -23.5, 7, .8, .5, (pale,), shift=.4); slabs(-12.4, -10.8, -23.5, 5.5, .8, .5, (pale,), shift=.4)
    for i, u in enumerate(np.arange(-31., -15.2, 1.6)):                         # patterned paving by the ticket tower: diamonds cut in halves (photos 201, 217)
        for j, v in enumerate(np.arange(-22.4, -17.2, 1.6)):
            c = (u + .8, v + .8); q = [(u, v), (u + 1.6, v), (u + 1.6, v + 1.6), (u, v + 1.6)]; z = Z + .014
            for k in range(4):
                tri = np.array([q[k], q[(k + 1) % 4], c]); tri = tri + (tri.mean(0) - tri) * .025; m.add([(*p, z) for p in tri], [[0, 1, 2]], 'border', tint=tuple(r.uniform(.82, 1.02) * np.array((pink, ochre, grey, pale)[((i + j) % 2) * 2 + k % 2])))
    def rails(pts, gauge=.6):                                                   # narrow wagon rails let into the setts, rusty, each with its groove
        p = np.array(pts, float)
        for (a, b) in zip(p, p[1:]):
            d = (b - a) / np.linalg.norm(b - a); e = np.array([-d[1], d[0]])
            for side in (-gauge / 2, gauge / 2):
                for off, w, z, mat, tn in ((0, .028, Z + .028, 'iron', (5.5, 3.6, 2.4)), (-.05 * np.sign(side), .02, Z + .018, 'iron', (.5, .5, .5))):
                    o = e * (side + off); m.add([(*(a + o - e * w), z), (*(b + o - e * w), z), (*(b + o + e * w), z), (*(a + o + e * w), z)], [[0, 1, 2, 3]], mat, tint=tn)
    rails([(-44, -2.4), (-24, -2.4), (-18, -1.9), (-13, -.6), (-9.5, 2.5), (-9, 5)]); rails([(-27, -12.8), (-27, -5), (-26.4, -2.4)]); rails([(-27, -12.8), (-27.2, -18)])
    for u, v in ((-27, -12.8), (-44, -2.4)): box(m, u - .7, u + .7, v - .55, v + .55, YARD, Z + .02, 'iron', .006, tint=(2.4, 2.0, 1.7))          # turning plates
    for u, v in ((-39, -10), (-24, -16.8), (-15.5, -12), (-33, 4), (-19, 2)):    # drain grates
        box(m, u - .32, u + .32, v - .22, v + .22, YARD, Z + .022, 'iron', .006, tint=(1.6, 1.6, 1.6)); [box(m, u - .27 + i * .09, u - .23 + i * .09, v - .18, v + .18, Z + .022, Z + .026, 'iron', tint=(.25, .25, .25)) for i in range(7)]
    for u, v, a, b in Q.BLOCKS:                                                 # benches: two or three stones with joints, rounded edges, set back on a dark foot
        n = 3 if a > 3.5 else 2; c = [u - a / 2, *[u - a / 2 + a * (i + r.uniform(-.06, .06)) / n for i in range(1, n)], u + a / 2]
        box(m, u - a / 2 + .09, u + a / 2 - .09, v - b / 2 + .09, v + b / 2 - .09, YARD - .05, YARD + .09, 'greystone', tint=(.22, .21, .2))
        for p, q in zip(c, c[1:]):
            k = tone(r, .09)[0]; box(m, p + .008, q - .008, v - b / 2, v + b / 2, YARD + .09, YARD + .45, 'border', .045, back=True, tint=k)
            for side in (-1, 1):                                               # rain streaks and damp at the foot of each long face
                y_ = v + side * (b / 2 + .002); X = np.linspace(p + .06, q - .06, 9); h = YARD + .15 + r.uniform(0, .13, 9)
                grid(m, [[(X[i], y_, YARD + .13) for i in range(9)], [(X[i], y_, h[i]) for i in range(9)]], 'border', tuple(.62 * np.array(k)), False, side > 0)
    for u, v, a, b in Q.SQUARE_BEDS:
        grid(m, [[(x_, y_, YARD + .07) for x_ in (u - a / 2, u + a / 2)] for y_ in (v - b / 2, v + b / 2)], 'soil')
        for along, fix, L_, horiz in ((u - a / 2 - .14, v - b / 2 - .14, a + .14, True), (u - a / 2, v + b / 2, a + .14, True), (v - b / 2, u - a / 2 - .14, b + .14, False), (v - b / 2 - .14, u + a / 2, b + .14, False)):
            c = np.linspace(along, along + L_, max(2, round(L_ / .85)) + 1)
            for p, q in zip(c, c[1:]): box(m, *((p + .006, q - .006, fix, fix + .14) if horiz else (fix, fix + .14, p + .006, q - .006)), YARD - .05, YARD + .16, 'greystone', .022, back=True, tint=tone(r, .14)[0])
def beds(m):
    """Garden behind the station as photo 156 shows it: slab path, shrub beds, white wall towards the pavement, gravel, and the bank with the ramp up to the roof; the lawn in the west. green.py plants it."""
    r = np.random.default_rng(21)
    for k, l in Q.BEDS.items():
        for u0, u1, lo, hi in l:
            U = np.linspace(u0, u1, max(3, round((u1 - u0) / 1.6) + 1)); field(m, U, lo, hi, YARD + (.05 if k == 'grass' else .06), k, 1.6, 1., 3)
            if k == 'soil':
                q = Q.bed(u0, u1, lo, hi, 3.)
                for p, e in zip(q, q[1:] + q[:1]): n = math.dist(p, e); s = Mesh(); box(s, -.05, .05, .003, n - .003, YARD - .1, YARD + .12, 'greystone', .01, back=True); stand(m, s, p, e)
    for i in range(3):                                                         # path: slabs of pinkish and grey stone in three rows
        c = -113 + i * .4
        while c < 51.2: e = min(c + r.uniform(.8, 1.35), 51.6); y = lambda u, d: (u, PATH(u) - .84 + .56 * (i + d), YARD + .065); k = r.uniform(.82, 1.04); m.add([y(c + .005, .01), y(e - .005, .01), y(e - .005, .99), y(c + .005, .99)], [[0, 1, 2, 3]], 'border', tint=(k, k * r.uniform(.88, .97), k * r.uniform(.82, .95))); c = e
    for d, f in ((-.9, 1), (.86, -1)):                                         # its kerbs
        for a in np.arange(-113, 51, 2.): p, e = ((u, PATH(u) + d + .02) for u in (a + .004, a + 1.996)); s = Mesh(); box(s, -.03, .03, 0, math.dist(p, e), YARD - .1, YARD + .075, 'greystone', back=True); stand(m, s, p, e)
    rise = Q.BANK; way = lambda u: float(np.interp(u, [52.3, 60, 68, 77.4, 80], [48.25, 47.65, 46.95, 46.1, 45.85]))
    W = lambda u: max(YARD + .45, rise(u) + .1 if u > 57.5 else -99)           # white wall: low along the beds, then it holds the bank
    for a, b in ((-51.9, 38), (46, 87.6)):
        U = np.linspace(a, b, round((b - a) / 2.5) + 1)
        for p, e in zip(U, U[1:]): e_, p_ = e - .003, p + .003; P = [[(u, EDGE(u) + d, z(u)) for u in (p_, e_)] for d, z in ((-.24, lambda u: YARD - .1), (-.24, W), (.24, W), (.24, lambda u: YARD - .3))]; c = tone(r, .025)[0]; grid(m, P, 'lime_', c, False); [m.add([q[i] for q in P], [[0, 1, 2, 3][::s]], 'lime_', tint=c) for i, s in ((0, 1), (1, -1))]
    line_ = np.array([(u, way(u), rise(u)) for u in np.linspace(52.3, 79, 28)]); ribbon(m, line_, [(-.95, -3), (.95, -3), (.95, .13), (.83, .13), (.83, 0), (-.83, 0), (-.83, .13), (-.95, .13)], 'border', (.97, .95, .93))          # ramp with kerbs: it ends on the edge of the roof
    for f in (-1, 1): [railing(m, (a, way(a) + f * .89), (b, way(b) + f * .89), rise(a) + .13, rise(a) + 1.05, .14, 'sash', False, rise(b) - rise(a)) for a, b in zip(np.linspace(53, 76.6, 10), np.linspace(53, 76.6, 10)[1:])]
    out_ = lambda v: float(np.interp(v, [45, 46, 55, 57.5], [78.6, 77.5, 83.8, 87.4])) + .1          # face of the museum's tongue
    G = np.zeros((9, 24, 3))
    for i in range(9):
        for j in range(24):
            u = 80.
            for _ in range(8): v = way(u) + .9 + (EDGE(u) - .2 - way(u) - .9) * i / 8; u = 57.4 + (out_(v) - 57.4) * j / 23
            G[i, j] = u, v, rise(min(u, 77)) - .1 + (.05 * math.sin(u * 1.7 + v) if 0 < i < 8 else 0)
    k = 1 + .12 * np.sin(G[..., 0] * .9) * np.sin(G[..., 1] * 1.1); d = np.clip(np.sin(G[..., 0] * .55 + 1.5 * np.sin(G[..., 1] * .8)), 0, 1); grid(m, G, 'soil', np.stack([k * (1.75 - .75 * d), k * (2.05 - .45 * d), k * (1.75 - .85 * d)], -1).reshape(-1, 3), True)          # dry earth with green in it; m.add(np.r_[G[:, 0], G[:, 0] * (1, 1, 0) + (0, 0, YARD)].tolist(), [[i, i + 1, i + 10, i + 9] for i in range(8)], 'soil')
    U = np.linspace(53.6, 57.3, 4); P = np.array([[(u, 49.25 + (EDGE(u) - .24 - 49.25) * i / 3, YARD + .05) for u in U] for i in range(4)]); grid(m, P, 'calcada', (1.18, 1.17, 1.14), False, uv=P[..., :2] * .9)          # white gravel at its foot
    for u, v in ((-54, -26), (-46, -20), (-54, -8), (-24, -20), (-24, -27), (-99, -25)): m.add([(u + a, v + b, (YARD if v > fence(u) else P0) + .022) for a, b in ((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))], [[0, 1, 2, 3]], 'soil')          # pits of the young trees
    for u, v in Q.PITS: m.add([(u + a, v + b, YARD + .022) for a, b in ((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))], [[0, 1, 2, 3]], 'soil')
def litter(m, u, v, z): lathe(m, [(.16, 0), (.2, .05), (.23, .82), (.26, .86), (.26, .92), (.19, .93), (.19, .86), (.0, .84)], (u, v, z), 'iron', n=12)
def lamp(m, u, v, z):
    """Grey steel post close to the wall, its flat oval head reaching out over the promenade (photo 218)."""
    lathe(m, [(.17, 0), (.17, .02), (.075, .03), (.07, 1.1), (.045, 5.9), (.0, 5.92)], (u, v, z), 'sash', n=10); ball(m, (u, v - .22, z + 5.95), (.15, .36, .075), 'lamp', 12, 7)
def bridge(m):
    """White steel footbridge (photos 099, 133): smooth belly, thick parapets with ribs and a flat coping, steel handrail, worn resin floor; its end rests on an abutment."""
    c = np.array(HGT['bridge'], float); z = np.array([maat.roof(*c[0]) + .05, *Q.BRIDGE_Z]); q = np.c_[c, z]; f = table(np.c_[np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))], q]); w = 1.95; J = np.linspace(0, Q.BRIDGE, 30); r = np.random.default_rng(3)
    side = [(w, 0), (w, 1.02), (w + .27, 1.02), (w + .34, .1), (w + .22, -.22), (w - .15, -.50), (1.2, -.80), (.6, -.97)]; sec = [(-a, b) for a, b in side] + [(0, -1.03)] + side[::-1]          # open towards the floor, so nothing lies double under it
    for a, b in zip(J, J[1:]):                                                 # plates meet without a gap; each has its own tone
        p = f(np.linspace(a, b, 6)); n = -np.array([left(f(np.array([s - .2, s, s + .2])))[1] for s in np.linspace(a, b, 6)]); grid(m, [[(x[0] + o * k[0], x[1] + o * k[1], x[2] + h) for x, k in zip(p, n)] for o, h in sec], 'steelwhite', tone(r, .02)[0], False)
    S_ = np.linspace(0, Q.BRIDGE, 225); p = f(S_); n = -np.array([left(f(np.array([s - .2, s, s + .2])))[1] for s in S_]); O = np.array([-1, -.95, -.86, -.45, 0, .45, .86, .95, 1]) * w; P = np.array([np.c_[p[:, :2] + n * o, p[:, 2]] for o in O]); x, y = P[..., 0], P[..., 1]; k = (1 + .07 * np.sin(x * .8 + 2 * np.sin(y * .5)) * np.sin(y * .9) + .05 * np.sin(x * 2.3) * np.sin(y * 2.9)) * np.array([.62, .74, .96, 1, .97, 1, .96, .74, .62])[:, None]; grid(m, P[::-1], 'ochre', np.stack([k, k, k], -1)[::-1].reshape(-1, 3), True)
    for s in np.arange(2.9, Q.BRIDGE - .3, 2.9): a, b = f(np.array([s - .02, s + .02])); k = -left(f(np.array([s - .2, s, s + .2])))[1]; e = [np.r_[x[:2] + k * o, x[2] + .006] for x in (a, b) for o in (w - .02, -w + .02)]; m.add(e, [[0, 2, 3, 1]], 'ochre', tint=(.55, .53, .5))          # joints of the floor
    for e in (-1, 1):
        h = np.c_[p[:, :2] + n * e * (w - .13), p[:, 2] + .80]; tube(m, h[2:-2], .028, 'rail', n=7, caps=True); [(tube(m, [x_ + np.r_[0 * k_, -.015], x_ + np.r_[k_ * e * .05, -.09], x_ + np.r_[k_ * e * .12, -.09]], .011, 'rail', n=5), tube(m, [x_ + np.r_[k_ * e * .11, -.09], x_ + np.r_[k_ * e * .135, -.09]], .045, 'rail', n=8, caps=True)) for x_, k_ in zip(h[4:-4:3], n[4:-4:3])]; [tube(m, np.c_[p[2:-2:3, :2] + n[2:-2:3] * e * (w - .004), p[2:-2:3, 2] + z_], .007, 'greypaint', n=4) for z_ in (.12, .52)]
        for x_, k_ in zip(p[3:-2:2], n[3:-2:2]): d = np.array([-k_[1], k_[0], 0]) * .012; b = np.r_[x_[:2] + k_ * e * (w - .012), x_[2]]; bar(m, b + (0, 0, .06), b + np.r_[-k_ * e * .024, .9], d, np.r_[k_ * e * .012, 0], 'steelwhite')          # ribs
    for s in (36, 74): x = f(s); k = left(f(np.array([s - 1, s, s + 1])))[1]; a = np.arange(16) * math.tau / 16; P = [np.c_[x[0] + k[0] * .85 * np.cos(a) * t - k[1] * .26 * np.sin(a) * t, x[1] + k[1] * .85 * np.cos(a) * t + k[0] * .26 * np.sin(a) * t, np.full(16, h)] for h, t in ((-7.1, .8), (x[2] - 1.6, .85), (x[2] - .8, 1.5))]; grid(m, [np.r_[q, q[:1]] for q in P], 'steelwhite')
    e = f(np.array([Q.BRIDGE]))[0]; d = f(np.array([Q.BRIDGE]))[0] - f(np.array([Q.BRIDGE - 1]))[0]; d = np.r_[d[:2] / np.hypot(*d[:2])]; k = np.array([d[1], -d[0]]); a, b = e[:2] - d * 1.6, e[:2] + d * 1.1; s = Mesh(); zt = e[2]
    box(s, -2.75, 2.75, 0, 2.7, -8., zt - 1.06, 'concrete', .04, back=True); box(s, -2.75, 2.75, 1.62, 2.7, zt - 1.06, zt + 1.12, 'concrete', .04, back=True); stand(m, s, a, b)          # abutment: the hill's street beyond it belongs to the city
def jetties(m):
    """Coal jetties, rotten and heavy: pale worn edge beams, dark leaning piles with a crust of weed, thick crossed braces (photos 012, 139, 149); the third carries the cooling water pipes."""
    r = np.random.default_rng(31); dark = lambda k=1.: tuple(k * r.uniform(.7, 1.35) * np.array([1, r.uniform(.9, 1.), r.uniform(.8, .98)]))
    for no, (a, b, w, z, h) in enumerate(Q.JETTIES):
        s = Mesh(); n = math.dist(a, b); w /= 2; Y = np.linspace(.4, n - .4, max(3, round(n / 3.1) + 1)); X = np.linspace(-w + .3, w - .3, max(3, round(2 * w / 2.9) + 1)); foot = lambda y: max(WATER, -7.4 - y * .42) if no in (0, 2, 3) else WATER
        U = np.linspace(-w + .05, w - .05, 9); D = np.array([[(u, y, z - .03 + r.normal(0, .012)) for y in np.linspace(0, n, max(5, round(n / 1.4)))] for u in U]); c = 1 + r.normal(0, .10, D.shape[:2]); grid(s, D[::-1], 'concrete', (np.stack([c, c * .95, c * .86], -1)[::-1] * .72).reshape(-1, 3), True); s.add([(-w, 0, z - h * .55), (w, 0, z - h * .55), (w, n, z - h * .55), (-w, n, z - h * .55)], [[3, 2, 1, 0]], 'jetty')
        for p, q, along_ in ((-w, w, 0), (0, n, 1)):                           # edge beams in worn lengths
            L_ = np.linspace(p, q, max(2, round((q - p) / 2.3) + 1))
            for e in (0, 1):
                for u, v in zip(L_, L_[1:]):
                    j, t_, g = r.uniform(-.012, .012), r.uniform(-.03, .015), r.uniform(.30, .72); o = ((-w if e == 0 else w - .42) + j, (-w + .42 if e == 0 else w) + j); f = ((-.02 if e == 0 else n - .42) + j, (.40 if e == 0 else n) + j); lo_ = z - h * r.uniform(.92, 1.)
                    box(s, *((*o, u + .01, v - .01) if along_ else (u + .45 * (u == p) + .01, v - .45 * (v == q) - .01, *f)), lo_, z + t_, 'concrete', back=True, tint=(g, g * .9, g * .76))
        P = {}
        for i, x in enumerate(X):
            for j, y in enumerate(Y):
                k = .21 + r.uniform(0, .05); edge = i in (0, len(X) - 1) or j == len(Y) - 1 or j == 0; t, l = np.array([x, y, z - h * (.9 if edge else .55)]), np.array([x + r.normal(0, .07), y + r.normal(0, .07), min(foot(y), z - h) - .3]); P[i, j] = t, l; g = dark(); bar(s, l, t, (k, 0, 0), (0, k, 0), 'jetty', g, True); lo_ = min(max(-9.0 + r.uniform(-.25, .25), l[2] + .1), z - 1.2); q = lambda z_: t + (l - t) * (t[2] - z_) / (t[2] - l[2])
                if lo_ > -10: bar(s, l, q(lo_), (k + .05, 0, 0), (0, k + .05, 0), 'jetty', (.42, .36, .30), True)
        side = [[(0, j), (0, j + 1)] for j in range(len(Y) - 1)] + [[(len(X) - 1, j), (len(X) - 1, j + 1)] for j in range(len(Y) - 1)] + [[(i, len(Y) - 1), (i + 1, len(Y) - 1)] for i in range(len(X) - 1)]
        for e in range(len(side)):
            (i, j), (i2, j2) = side[e]; front = j == j2; off = np.array([0, .3, 0]) if front else np.array([-.3 if i == 0 else .3, 0, 0]); A_, B_ = P[i, j], P[i2, j2]; at = lambda q, z_: q[0] + (q[1] - q[0]) * (q[0][2] - z_) / (q[0][2] - q[1][2]) + off; lo_, hi_ = max(-9.6, foot(max(A_[0][1], B_[0][1])) + .3), z - h - .32
            if hi_ - lo_ < .8: continue
            for p, q, k in ((at(A_, lo_), at(B_, hi_), 0), (at(A_, hi_), at(B_, lo_), .13)):
                if r.random() < .9: t = off / .3 * k; d = (q - p) / np.linalg.norm(q - p); y_ = np.cross(d, off / .3); bar(s, p + t, q + t, y_ * .19, off / .3 * .062, 'jetty', dark(2.2 if r.random() < .5 else 1.), True)          # braces: some washed pale
            bar(s, at(A_, lo_ - .1), at(B_, lo_ - .1), (0, 0, .24), off / .3 * .16, 'jetty', (.34, .29, .25), True)
        if no == 2: railing(s, (-w + .1, .35), (w - .1, .35), z - .02, z + 1.15, .16, 'steel', False)          # closed to walkers (photo 139)
        if no == 3:                                                            # three white pipes, each on saddles, ending one behind the other (photos 012, 127)
            for x, e in ((-2.9, .97), (0, .90), (2.9, .82)): y = np.array([-1.2, 1.5, *np.linspace(3, n * e, 7)]); k0 = len(s.v); tube(s, [(x, v, z + .92) for v in np.r_[y[:2], np.linspace(3, n * e, 90)]], .84, 'steelwhite', n=16, caps=True); rust(s, k0, y[2:], z + .92); [lathe_ring(s, x, v, z + .92) for v in y[2:]]; runs(s, x, y[2:], z + .92); [box(s, x - .8, x + .8, v - .16, v + .16, z - .02, z + .34, 'concrete', back=True, tint=(.6, .57, .5)) for v in y[2:-1:2]]
        stand(m, s, a, b)
def rust(s, k0, joints, zc):
    """Dirt under a pipe, rust running down from its flanges and a few seams (photo 139)."""
    P = np.array(s.v[k0:], float); h = np.clip((P[:, 2] - zc) / .84, -1, 1); d = np.abs(P[:, 1:2] - joints[None, :]).min(1); r = np.random.default_rng(int(abs(P[0, 0]) * 7)); n = r.random(len(P))
    w = np.clip((np.sin(P[:, 1] * 2.3 + P[:, 0] * 3) * np.sin(P[:, 1] * .9 + h * 2) - .55) * 1.6, 0, 1)[:, None] * .5; base = np.array([.90, .91, .89]) * (1 - .34 * np.clip(.4 - h, 0, 1))[:, None] * (.92 + .1 * n)[:, None]
    s.t[k0:] = [tuple(c) for c in base * (1 - w) + np.array([.46, .25, .12]) * w]
def runs(s, x, joints, zc):
    """Sharp rust: a thin line on both sides of every flange, narrow streaks running down from it, one seam along the pipe (photo 139)."""
    r = np.random.default_rng(int(abs(x) * 10) + 3); at = lambda a, y, R=.846: (x + R * math.cos(a), y, zc + R * math.sin(a)); col = lambda: tuple(np.array([.36, .17, .07]) * r.uniform(.7, 1.3))
    for v in joints:
        for side in (-1, 1): tube(s, [(x, v + side * .055, zc), (x, v + side * .085, zc)], .846, 'steelwhite', n=18, tint=col())
        for _ in range(9):
            a0 = r.uniform(-.2, math.pi + .2); a1 = a0 + (-1 if math.cos(a0) > 0 else 1) * r.uniform(.25, 1.1); y = v + r.choice((-1, 1)) * r.uniform(.07, .2); w = r.uniform(.008, .028); A = np.linspace(a0, a1, 6)
            q = [at(a, y - w * (1 - i / 6)) for i, a in enumerate(A)] + [at(a, y + w * (1 - i / 6)) for i, a in enumerate(A)]; s.add(q, [f for i in range(5) for f in ([i, i + 1, i + 7, i + 6], [i + 6, i + 7, i + 1, i])], 'steelwhite', False, col())
    for a, b in zip(joints, joints[1:]):
        for c in np.arange(a + .1, b - .5, .7): d, e = c + r.uniform(.15, .55), r.uniform(.006, .022); s.add([at(.64 - e, c), at(.64 - e * .3, d), at(.64 + e * .3, d), at(.64 + e, c)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'steelwhite', False, col())
def lathe_ring(s, x, y, z):
    """Flange of a pipe that runs along y."""
    tube(s, [(x, y - .05, z), (x, y - .049, z), (x, y + .049, z), (x, y + .05, z)], [.85, .90, .90, .85], 'steelwhite', n=18, tint=(.85, .86, .85))
PIECES = (jetties, steps, quay, yard, square, beds, bridge)
def all_(m): [f(m) for f in PIECES]
