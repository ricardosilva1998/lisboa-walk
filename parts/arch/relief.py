# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ornament over both arches as a height picture (metres out of the wall), drawn with strokes from the straightened photos. No photo pixels. 1 pixel = PX metres; u -5.36..5.36, z 16.2..29.0."""
import functools, math, random, numpy as np
U0, U1, Z0, Z1 = -5.36, 5.36, 16.2, 29.0
class Pic:
    def __init__(s, px): s.px = px; s.w, s.h = round((U1 - U0) / px), round((Z1 - Z0) / px); s.H = np.zeros((s.h, s.w), np.float32); s.u = U0 + (np.arange(s.w) + .5) * px; s.z = Z0 + (np.arange(s.h) + .5) * px
    def win(s, u0, u1, z0, z1):
        a, b = np.clip([int((u0 - U0) / s.px), int((u1 - U0) / s.px) + 2], 0, s.w); c, d = np.clip([int((z0 - Z0) / s.px), int((z1 - Z0) / s.px) + 2], 0, s.h); return np.s_[c:d, a:b], s.u[None, a:b], s.z[c:d, None]
    def top(s, S, h, near=None):
        """Adds a shape; near: mask round it where older shapes are cut back, so that it stands free with a dark line about it."""
        if near is not None: s.H[S] = np.where(near, s.H[S] * .3, s.H[S])
        s.H[S] = np.maximum(s.H[S], h)
    def blob(s, u, z, a, b, h, rot=0., base=0., flat=.5):
        """Rounded lump; flat < 1 makes the flanks steeper."""
        r = max(a, b); S, X, Y = s.win(u - r, u + r, z - r, z + r); c, k = math.cos(rot), math.sin(rot); x, y = X - u, Y - z; q = ((x * c + y * k) / a) ** 2 + ((y * c - x * k) / b) ** 2; s.top(S, np.where(q < 1, base + h * np.maximum(1 - q, 0) ** flat, 0))
    def stroke(s, pts, w, h, base=0., n=None, groove=0., cut=0.):
        """Round ridge along a smooth line; w and h may be lists (along the line). groove: a hollow along the middle, as in a long leaf."""
        P = smooth(pts, n or 10); t = np.linspace(0, 1, len(P)); at = lambda q: np.interp(t, np.linspace(0, 1, len(np.atleast_1d(q))), np.atleast_1d(q)); W, G = at(w), at(h)
        r = W.max() + cut; S, X, Y = s.win(P[:, 0].min() - r, P[:, 0].max() + r, P[:, 1].min() - r, P[:, 1].max() + r); near = np.full(np.broadcast_shapes(X.shape, Y.shape), 9., np.float32); hi = np.zeros_like(near)
        for a, b, wa, wb, ga, gb in zip(P, P[1:], W, W[1:], G, G[1:]):
            d = b - a; q = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1); e = np.hypot(X - a[0] - q * d[0], Y - a[1] - q * d[1]) / np.maximum(wa + (wb - wa) * q, 1e-3); k = e < near; near[k] = e[k]; hi[k] = (ga + (gb - ga) * q)[k]
        s.top(S, np.where(near < 1, base + hi * (np.sqrt(np.maximum(1 - near ** 2, 0)) - groove * np.exp(-(near / .35) ** 2)), 0), near < 1 + cut / W.max() if cut else None)
    def leaf(s, u, z, ang, L, w, h, base=0., lift=.25, wide=.8, cut=0.):
        """Leaf from its foot (u, z) in direction ang: raised edges, sunk rib. lift: how much higher the tip is than the foot; wide > 1 puts the widest place near the tip."""
        r = L + cut; S, X, Y = s.win(u - r, u + r, z - r, z + r); c, k = math.cos(ang), math.sin(ang); x = ((X - u) * c + (Y - z) * k) / L; y = np.abs((Y - z) * c - (X - u) * k) / w
        e = np.sin(np.pi * np.clip(x, 0, 1) ** wide); q = y / np.maximum(e, 1e-3); s.top(S, np.where((x > 0) & (x < 1) & (q < 1), base + h * np.sqrt(np.maximum(1 - q ** 4, 0)) * (.62 + .38 * np.minimum(q * 1.6, 1)) * (1 - lift + lift * x), 0), (x > .1) & (x < 1 + cut / L) & (y < e + cut / w) if cut else None)
    def bud(s, u, z, ang, L, w, h, base=0.):
        """Plump bud or grain from its foot: round across, widest before the middle, its pointed tip lifted."""
        S, X, Y = s.win(u - L, u + L, z - L, z + L); c, k = math.cos(ang), math.sin(ang); x = ((X - u) * c + (Y - z) * k) / L; q = np.abs((Y - z) * c - (X - u) * k) / w / np.maximum(np.sin(np.pi * np.clip(x, 0, 1) ** .85) ** .65, 1e-3)
        s.top(S, np.where((x > 0) & (x < 1) & (q < 1), base + h * (.40 + .60 * np.sqrt(np.maximum(1 - q ** 2, 0))) * (.70 + .30 * x), 0))
    def oak(s, u, z, ang, L, h, base=0., cut=.05):
        """Oak leaf from its foot: a spine with three pairs of round lobes and one at the end, each a small dome curling up, and a sunk rib."""
        r = L * 1.1 + cut; S, X, Y = s.win(u - r, u + r, z - r, z + r); c, k = math.cos(ang), math.sin(ang); x = ((X - u) * c + (Y - z) * k) / L; v = ((Y - z) * c - (X - u) * k) / L; y = np.abs(v); q = np.full(x.shape, 9.)
        for x0, y0, a, b, t in ((.50, 0, .50, .17, 0), (.30, .15, .17, .10, 1.1), (.56, .23, .20, .125, .9), (.80, .16, .17, .11, .6), (.92, 0, .15, .14, 0)): m, n = math.cos(t), math.sin(t); q = np.minimum(q, np.hypot(((x - x0) * m + (y - y0) * n) / a, ((y - y0) * m - (x - x0) * n) / b))
        s.top(S, np.where(q < 1, base + h * np.maximum(1 - q ** 3, 0) ** .5 * (.55 + 1.2 * y + .25 * x) - h * .25 * np.exp(-(y / .05) ** 2) * (x < .85), 0), q < 1 + cut / L / .12 if cut else None)
    def flower(s, u, z, r, h, n=5, base=0., cut=.04):
        s.stroke([(u, z), (u + .01, z)], r * .8, h * .3, base, 1, cut=r * .2 + cut)
        for i in range(n): s.leaf(u, z, i * math.tau / n + .3, r, r * 2.3 / n, h, base, .45, 1.7)
        s.blob(u, z, r * .24, r * .24, h * 1.05, base=base)
    def rose(s, u, z, r, h, base=0.):
        """Open rose from the front: outer petals, a ring, a bud."""
        for i in range(5): s.blob(u + r * .55 * math.cos(i * 1.257 + u), z + r * .55 * math.sin(i * 1.257 + u), r * .52, r * .52, h * .7, base=base, flat=.4)
        S, X, Y = s.win(u - r, u + r, z - r, z + r); q = np.hypot(X - u, Y - z) / r; s.H[S] = np.where(q < .66, base + h * (.62 + .38 * np.cos(q * 14)) * (1.1 - .5 * q), s.H[S])
def smooth(p, n):
    p = np.asarray(p, float)
    if len(p) < 3: return np.linspace(p[0], p[-1], n + 1)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]
    return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])
zt = lambda z: 28.85 + (z - 29.1) * 1.1          # heights below are read from the straightened photo 407, whose scale is a tenth short (checked with 488)
def garland(p, line, w, h, base=.04):
    """Rope of plump buds that overlap like scales, two and three across in turn, from its top end down: every tip stands above the foot of the next. w: half width along the line."""
    L = smooth(line, 14); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; w = np.interp(d / d[-1], np.linspace(0, 1, len(w)), w); w = w * .84; p.stroke(L, w * .8, h * .35, base, n=1, cut=.10); s, k = 0., 0
    while s < d[-1] - .05:
        c, e = ([np.interp(x, d, L[:, i]) for i in (0, 1)] for x in (s, s + .06)); a = math.atan2(e[1] - c[1], e[0] - c[0]); b = np.interp(s, d, w)
        for g in ((-.98, .98, 0) if k % 2 else (-.52, .52)): p.bud(c[0] - math.sin(a) * b * g, c[1] + math.cos(a) * b * g, a + g * .16, b * 1.75, b * .44, h * math.sqrt(1 - (.8 * g) ** 2), base)
        s += .02 + b * .72; k += 1
def branch(p, q, w, leaves, seed=0, base=.04, h=.16):
    """Knotted oak branch along q; leaves: (u, z, length) of their middles; each hangs on a stalk from the nearest place of the stem."""
    R = random.Random(seed); L = smooth(q, 8)
    for u, z, l in leaves:
        c = L[np.argmin(np.hypot(L[:, 0] - u, L[:, 1] - z))]; a = math.atan2(z - c[1], u - c[0]); f = (u - math.cos(a) * l * .5, z - math.sin(a) * l * .5); p.oak(*f, a + R.uniform(-.3, .3), l * .92, h, base); p.stroke([c, f], [.028, .02], h * .8, base, n=2); p.blob(*c, w * 1.2, w * 1.1, h * 1.05, base=base)
    w *= .85; p.stroke(L, [w * x * R.uniform(.80, 1.22) for x in np.linspace(1.1, .7, len(L))], h * 1.1, base, n=1, cut=.03)
Q = lambda *q: [((1108 - x) / 200, 22.15 + (1225 - y) * .00595) for x, y in q]          # read from the left shoulder of photo 385, cut out at 375, 490 and four times enlarged
def half(p):
    """Right half; the picture is mirrored afterwards. Places read from photo 1402, which looks almost straight at the wall."""
    F = lambda q, w, h=(.08, .17, .24, .24, .10), g=.3: p.stroke(q, w, h, groove=g, cut=.035)
    # sheaf of long blades: up from the spandrel, over, and hooked down onto the arch
    # sheaf of thin stalks, the ground layer: out of the corner of the spandrel up to the garland
    for k in range(9): F(Q((24 + 2 * k, 1800), (45 + 9 * k, 1640), (130 + 9 * k, 1480), (280 + 8 * k, 1270), (425 + 6 * k, 1050), (520 + 6 * k, 880)), [.02, .030, .036, .042, .04, .03], (.05, .10, .14, .16, .15, .10), .1)
    A = lambda q: [(r * math.cos(math.radians(a)), 16.8 + r * math.sin(math.radians(a))) for a, r in q]          # angle and distance round the middle of the arch
    p.stroke(A(((20, 5.9), (30, 6.19), (40, 6.46), (47, 6.59), (55, 6.68), (62, 6.73), (71, 6.64), (76, 6.52), (81, 6.55))), [.05, .08, .12, .16, .19, .20, .17, .10, .012], [.12, .20, .26, .30, .32, .32, .30, .24, .10], groove=.35, cut=.04)
    for i, d in enumerate((-.45, .45)): p.stroke(A([(a, r + d * .17) for a, r in ((40, 6.44), (47, 6.59), (55, 6.68), (62, 6.73), (71, 6.64), (76, 6.53))]), .022, [.28, .33, .35, .35, .33, .26])          # two sharp ribs along it
    for k, a in enumerate((77, 68, 62, 57.5, 53.5, 49, 44.5, 41, 37.5, 34, 30.5, 27)):          # one after the other curls over and hooks onto the moulding, each before the last
        q = [(a + .6, 5.34), (a - .9, 5.60), (a - 4, 5.80), (a - 9, 5.92), (a - 18, 6.0 - .012 * k), (min(a - 27, 22), 5.86 - .02 * k), (12, 5.6 - .02 * k)]; p.stroke(A([v for v in q if v[0] > 11]), [.012, .085, .125, .105, .07, .05, .04], [.10, .24, .31, .28, .24, .20, .16], groove=.4, cut=.045)
    for k in range(4): F([(3.72 - .05 * k, 22.75), (3.28 - .10 * k, 23.45), (2.98 - .13 * k, 24.2), (2.92 - .11 * k, 24.9)], [.03, .055, .075, .08], (.06, .15, .17, .14))
    # wing
    F([(3.97, 25.05), (3.57, 25.22), (3.22, 25.0), (3.10, 24.5)], [.01, .08, .09, .06], (.05, .16, .17, .1)); F([(3.98, 25.82), (3.58, 26.0), (3.22, 25.70), (3.03, 25.15), (3.02, 24.5)], [.01, .10, .11, .10, .06], (.05, .20, .20, .16, .1))
    for q, w in (([(2.93, 24.8), (3.10, 25.75), (3.57, 26.3), (4.12, 26.47), (4.62, 26.78)], .12), ([(2.82, 24.9), (2.92, 25.7), (3.25, 26.4), (3.83, 26.86), (4.45, 27.02), (5.02, 27.45)], .14), ([(2.70, 25.3), (2.80, 26.1), (3.08, 26.75), (3.55, 27.2), (4.17, 27.46), (4.78, 27.72), (5.2, 28.38)], .16), ([(2.62, 26.0), (2.72, 26.75), (3.03, 27.35), (3.55, 27.78), (4.03, 28.02), (4.36, 28.52)], .15)): F(q, [w * .5, w * .8, w, w * 1.05, w * .85, .015])
    F([(2.50, 26.5), (2.52, 27.3), (2.28, 27.80), (1.98, 27.92), (1.62, 27.80)], [.05, .07, .09, .08, .01], (.08, .14, .18, .16, .06)); F([(2.58, 26.5), (2.70, 27.2), (2.95, 27.75), (2.90, 28.12), (2.68, 28.26), (2.40, 28.08)], [.06, .09, .12, .11, .09, .01], (.08, .16, .18, .18, .16, .06))
    for u, z, a in ((3.62, 27.50, .55), (3.62, 26.98, .5), (3.38, 26.38, .55)):
        p.blob(u, z, .27, .14, .20, a, .06)
        for g in (-1, 1, 0): p.leaf(u - .25 * math.cos(a), z - .25 * math.sin(a), a + g * .22, .54, .085, .32 - .03 * abs(g), .04, cut=0 if g else .02)
    for u, z in ((3.16, 27.62), (3.12, 27.06), (3.02, 26.52), (2.52, 27.36)): p.stroke([(u - .12, z - .2), (u, z)], .035, .2, n=2, cut=.03); p.blob(u, z, .125, .125, .34, flat=.6)
    p.flower(3.28, 28.12, .31, .33, 6); p.flower(2.66, 27.84, .28, .33, 6)
    # oak branches in front of it (places read from photo 385, enlarged)
    def B(line, w, leaves, seed, base=.10): branch(p, Q(*line), w, [(*Q((x, y))[0], l) for x, y, l in leaves], seed, base)
    branch(p, [(3.42, 24.45), (3.50, 25.0), (3.42, 25.45), (3.52, 25.85)], .05, [(3.82, 24.82, .40), (3.80, 25.45, .40), (3.16, 25.35, .34), (3.70, 25.15, .30)], 8, .04, .18)
    B([(260, 1215), (365, 1178), (450, 1190), (560, 1196), (690, 1190), (770, 1160), (806, 1120)], .062, [(300, 1275, .42), (435, 1245, .40), (512, 1262, .44), (605, 1240, .36), (725, 1238, .40), (820, 1215, .42), (550, 1135, .44), (690, 1142, .38), (765, 1085, .40)], 1, .14)
    B([(368, 1175), (372, 1110), (335, 1030), (298, 955)], .055, [(275, 1035, .40), (355, 985, .42), (440, 1065, .40), (545, 1048, .36), (270, 965, .32)], 2, .12)
    B([(590, 890), (640, 905), (685, 945), (745, 1012)], .055, [(640, 850, .38), (712, 895, .40), (640, 985, .44), (775, 990, .44), (815, 1015, .36), (570, 960, .30)], 4)
    B([(48, 1235), (92, 1330), (98, 1432), (62, 1480), (30, 1560)], .058, [(118, 1235, .44), (62, 1385, .42), (38, 1500, .40), (112, 1505, .42), (150, 1320, .36), (60, 1290, .32)], 3, .12)
    B([(96, 1436), (190, 1428), (290, 1442), (368, 1436)], .055, [(190, 1500, .42), (245, 1378, .42), (385, 1370, .42), (300, 1385, .32), (330, 1492, .30), (205, 1230, .46)], 5, .13)
    # garland: from a twig down in a U and up along the shield; a straight one hangs outside it
    p.stroke([(5.25, 26.36), (4.78, 26.20), (4.25, 26.26), (3.88, 26.06)], [.02, .06, .07, .05], .20, .03, cut=.03); p.oak(3.98, 26.2, 1.7, .42, .2, .06)
    c = [(2.62 * math.cos(a), 25.42 + 2.62 * math.sin(a)) for a in np.radians((62, 48, 34, 20, 6))]; garland(p, [*c, (2.66, 24.98), (2.92, 24.48), (3.40, 24.22)], [.09, .13, .17, .20, .22, .22], .28); garland(p, [(4.32, 26.32), (4.24, 25.7), (4.12, 25.0), (3.86, 24.48), (3.44, 24.22)], [.13, .19, .22, .22], .28); p.flower(3.42, 24.20, .19, .36, 6, .04)
    garland(p, [(4.62, 26.32), (4.66, 25.0), (4.66, 22.85)], [.13, .19, .23, .25, .22], .28); p.blob(4.48, 26.32, .22, .13, .32)
def cartouche(p, clock):
    S, X, Y = p.win(-2.8, 2.8, 22.5, 28.5); c = 25.42; a = np.arctan2(Y - c, X); e = np.hypot(X / 2.44, (Y - c) / 2.44) if clock else np.hypot(X / 2.28, (Y - c) / 2.36); q = np.hypot(X / 1.80, (Y - 25.2) / 1.80) if clock else np.hypot(X / 1.68, (Y - c + .12) / 1.74); low = Y < c - 1.45; gone = Y < c - 1.30 - .25 * np.cos(X)
    wave = np.sin(a * 34 + .5 * np.sin(a * 9)); fold = np.clip((e - .74) / .2, 0, 1); rim = .915 + .022 * wave; dish = np.where((e < 1) & (q > 1) & ~gone, np.where(e < rim, .04 + .16 * np.clip((e - .70) / .22, 0, 1) ** 1.6 + fold * (.055 * wave - .05 * np.abs(np.sin(a * 17 + .25 * np.sin(a * 9))) ** 6), .02), 0); p.top(S, dish.astype(np.float32))
    p.top(S, np.where((np.abs(e - 1) < .055) & ~low, .26 * np.sqrt(np.maximum(1 - ((e - 1) / .055) ** 2, 0)), 0)); p.top(S, np.where(np.abs(q - 1) < .05, .27 * np.sqrt(np.maximum(1 - ((q - 1) / .05) ** 2, 0)), 0)); p.top(S, np.where(q < 1, .12, 0))
    for g in (-1, 1):
        t = np.linspace(0, 2.2 * math.tau, 40); r = .34 * (1 - .8 * t / t[-1]); x_, z_ = (1.98, 24.02) if clock else (1.68, zt(25.05)); p.blob(g * x_, z_, .40, .40, .16, flat=.2); p.stroke(np.c_[g * (x_ + r * np.cos(t - .6)), z_ + r * np.sin(t - .6)], [.07, .035], [.34, .40], n=1); p.stroke([(g * 1.95, zt(24.75)), (g * 1.45, zt(24.55)), (g * 1.0, zt(24.5))], [.10, .06], .2, groove=.3)
    d = 0 if clock else .14                                                # roses under it, sprays of leaves on both sides
    for g in (-1, 1):
        for a, l, u, z in ((-.05, .52, .92, 23.34), (-.45, .55, .85, 23.18), (-.9, .52, .74, 23.02), (-1.35, .45, .62, 22.95)): p.leaf(g * u, z + d, a if g > 0 else math.pi - a, l, .085, .20, .03, cut=.03)
        for a, l, u, z in ((.10, .50, .98, 23.42), (-.25, .56, 1.0, 23.26), (-.7, .60, .92, 23.06), (-1.15, .55, .66, 22.86), (-1.7, .45, .56, 22.80)): p.leaf(g * u, z + d, a if g > 0 else math.pi - a, l, .10, .22, .03, cut=.03)
        for u, z, r in ((1.12, 23.44, .11), (.96, 23.24, .12), (.74, 22.98, .13), (.55, 22.84, .12), (.40, 22.98, .15), (.13, 22.98, .14), (.88, 23.42, .14), (.66, 23.24, .17), (.38, 23.24, .19), (.13, 23.26, .17)): p.rose(g * u, z + d, r, .30, .22)
    if clock:
        p.H[S] = np.where(q < 1.0, .16, p.H[S]); r = np.hypot(X, Y - 25.2); p.top(S, np.where(np.abs(r - 1.80) < .045, .29, 0).astype(np.float32))
        plumes(p, 27.35, 2, 1.45, .42, .115)
        for g in (-1, 1): t = np.linspace(0, 2 * math.tau, 36); r = .42 * (1 - .8 * t / t[-1]); p.blob(g * .80, 27.36, .46, .46, .22, flat=.2); p.stroke(np.c_[g * (.80 + r * np.cos(t + 2)), 27.36 + r * np.sin(t + 2)], [.09, .04], [.40, .46], n=1); p.stroke([(g * 1.1, 27.68), (g * 1.6, 27.36), (g * 2.05, 26.8), (g * 2.36, 26.0), (g * 2.42, 25.2), (g * 2.28, 24.5)], [.12, .10, .09, .08, .08, .07], .32, groove=.3)
        return
    plumes(p, zt(27.65), 3, 1.6, .30, .10); [p.flower(g * .72, zt(27.72), .34, .26, 10, .04) for g in (-1, 1)]
    raised(p, mantle, .10); raised(p, shield, .16); raised(p, crown, .24)          # three plates, one before the other: they stand well out of the dish (photos 385, 89)
def raised(p, draw, base, cut=.05):
    """Draws a piece by itself and sets it on a plate `base` thick; round it older shapes are cut back, so that a dark line runs about it."""
    k = Pic(p.px); draw(k); on = k.H > 0; p.H = np.where(on, k.H + base, np.where(soft(on.astype(np.float32), round(cut / 2 / p.px)) > .03, p.H * .45, p.H))
def shield(p):
    """Portugal: seven small castles round an inner shield with five little ones; scrolled leaves carry it."""
    S, X, Y = p.win(-1, 1, 24, 26.5); w = np.abs(X); body = lambda i: (w < .80 - i) & (Y < 26.24 - i) & (Y > 24.62 + i - .28 * np.clip(1 - w / .5, 0, 1) - .10 * np.clip((w - .55) / .25, 0, 1) ** 2 * -1); p.top(S, np.where(body(0), .15, 0)); p.H[S] = np.where(body(.055), .085 + .012 * np.sin(X * 105), p.H[S])
    s2 = lambda i: (w < .37 - i) & (Y < 25.82 - i) & (Y > 24.92 + i - .17 * np.clip(1 - w / .22, 0, 1)); p.top(S, np.where(s2(0), .17, 0)); p.H[S] = np.where(s2(.03), .13, p.H[S])
    for u, z in ((-.56, 25.98), (0, 25.98), (.56, 25.98), (-.56, 25.38), (.56, 25.38), (-.56, 24.80), (.56, 24.80)):
        for a, b, c, h in ((.115, -.12, -.05, .17), (.060, -.05, .075, .18), (.085, .065, .115, .20)): p.top(p.win(u - a, u + a, z + b, z + c)[0], h)
        p.H[p.win(u - .018, u + .018, z - .12, z - .03)[0]] = .06
    for u, z in ((0, 25.63), (0, 25.40), (0, 25.15), (-.21, 25.40), (.21, 25.40)): p.blob(u, z, .062, .078, .06, base=.13, flat=.25)
    for g in (-1, 1):
        G = lambda *q: [(g * u, z) for u, z in q]; p.stroke(G((.76, 25.05), (.88, 24.82), (.80, 24.50), (.55, 24.38), (.28, 24.22), (.05, 24.10)), [.03, .065, .08, .075, .07, .05], .17, groove=.3, cut=.02); p.blob(g * .77, 25.05, .075, .075, .22); p.blob(g * .82, 24.36, .085, .085, .22)
        for u, z, a, l in ((.62, 24.34, -1.9, .26), (.40, 24.26, -1.3, .26), (.22, 24.16, -2.1, .24), (.86, 24.7, .1, .2)): p.leaf(g * u, z, a if g > 0 else math.pi - a, l, .07, .17)
        t = np.linspace(0, 1.5 * math.tau, 24); r = .11 * (1 - .75 * t / t[-1]); p.stroke(np.c_[g * (.30 + r * np.cos(t)), 24.06 + r * np.sin(t)], .03, .18, n=1)
def mantle(p):
    """Ermine cloak: swags from the crown to a knot on either side, from there it falls in heavy folds with a lace hem."""
    for g in (-1, 1):
        G = lambda *q: [(g * u, z) for u, z in q]
        p.stroke(G((1.15, 26.45), (1.16, 25.6), (1.17, 24.62)), [.13, .26, .27, .25], .15, n=6, cut=.05)
        for k in range(5): x = (k - 2) / 2; p.stroke(G((1.18 + .05 * x, 26.45), (1.15 + .17 * x, 25.95), (1.15 + .25 * x, 25.42)), [.045, .07, .075], .26 - .03 * abs(x), n=6)
        for k in range(7): p.blob(g * (.90 + .085 * k), 25.50 - .03 * math.sin(k / 6 * math.pi), .052, .06, .30)
        for z, h in ((25.30, .26), (25.02, .24), (24.74, .22)): p.stroke(G((.90, z - .10), (1.02, z + .02), (1.16, z - .10), (1.30, z + .02), (1.43, z - .08)), [.05, .075, .06, .075, .05], h, cut=.035)
        p.stroke(G((1.10, 26.42), (.74, 26.24), (.38, 26.36), (.05, 26.64)), [.08, .13, .12, .06], .25, groove=.25, cut=.03); p.stroke(G((1.00, 26.42), (.72, 26.32), (.42, 26.44), (.14, 26.66)), .035, .27)
        for q in np.linspace(.10, .9, 9): p.blob(g * (1.06 - .98 * q), 26.40 - .30 * math.sin(math.pi * q ** .8) ** .8 + .20 * q ** 3, .055, .05, .25)
        p.rose(g * 1.20, 26.60, .25, .34); p.stroke(G((.98, 26.60), (.84, 26.78), (.76, 26.62), (.96, 26.54)), .035, .22, cut=.02); p.stroke(G((1.42, 26.5), (1.52, 26.25), (1.54, 25.98)), .03, .16); p.blob(g * 1.55, 25.86, .07, .11, .20)
def crown(p):
    """Cap, band with stones, five flowers on it, arches with pearls, orb and cross."""
    f = lambda q, w, h, **k: p.stroke(q, w, h, **k); f([(-.22, 26.88), (.22, 26.88)], .46, .10, n=2)
    for g in (-1, 1):
        for q in ([(.60, 26.80), (.68, 27.08), (.42, 27.34), (0, 27.30)], [(.23, 26.80), (.27, 27.08), (.17, 27.28), (0, 27.32)]): q = [(g * u, z) for u, z in q]; f(q, .062, .17, cut=.03)
        for c in ((.665, 26.97), (.62, 27.17), (.47, 27.31), (.28, 27.35)): p.blob(g * c[0], c[1], .055, .055, .23)
    f([(-.54, 26.62), (0, 26.50), (.54, 26.62)], .17, .22, cut=.05); f([(-.60, 26.75), (0, 26.63), (.60, 26.75)], .045, .28); f([(-.46, 26.46), (0, 26.34), (.46, 26.46)], .05, .28)
    for i in range(-2, 3): u = i * .21; p.blob(u, 26.50 + .38 * u * u, .075, .05, .07, base=.21); u = i * .30; z = 26.80 + .33 * u * u; [p.blob(u + x + i * .02, z + y, a, a, .30) for x, y, a in ((-.075, 0, .06), (.075, 0, .06), (0, .10, .075))]
    p.blob(0, 27.44, .15, .15, .28); f([(0, 27.54), (0, 27.90)], .05, .24, n=2, cut=.04); f([(-.13, 27.76), (.13, 27.76)], .05, .24, n=2, cut=.03)
def plumes(p, z, n, L, t, w):
    """Palmette of 2 n + 1 plumes with curled tips over the shield."""
    for i in sorted(range(-n, n + 1), key=lambda i: -abs(i)): a = i * t; l = L * (1 - .035 * i * i * 3 / n); q = [(i * .05, z), (i * .05 + math.sin(a * .6) * l * .5, z + l * .52), (i * .05 + math.sin(a * .85) * l * .92, z + math.cos(a * .85) * l * .92)]; p.stroke(q, [w * .5, w, w * 1.25], [.22, .28, .34], groove=.35, cut=.04); [p.blob(q[2][0] + x * w * 1.1, q[2][1] - .02, w * .85, w * 1.15, .40, -a) for x in (-.62, .62)]
@functools.lru_cache(None)
def picture(clock, px=.01):
    """Height picture, row 0 at the bottom, u from left to right as seen from the south. The arch opening (up to the outer edge of its moulding) stays 0."""
    p = Pic(px); half(p); p.H = np.maximum(p.H, p.H[:, ::-1]); cartouche(p, clock); U, Z = np.meshgrid(p.u, p.z); p.H = np.where(U < 0, p.H[:, ::-1], p.H)
    p.H *= 1.25; edge = np.clip(np.minimum((U1 - np.abs(U)) / .04, 1), 0, 1); r = np.hypot(U, np.maximum(Z - 16.8, 0)); return p.H * edge * np.clip((r - 5.33) / .05, 0, 1), p.u, p.z
@functools.lru_cache(None)
def console():
    """Front of the keystones: a scroll rolled forward under a small panel, below it an acanthus leaf that unrolls down to a second curl; metres out of the block; u -.5..5, z 21..23."""
    p = Pic(.01); f = lambda *a, **k: p.stroke(*a, **k)
    def roll(z, r, w, h, n):                                               # leaf edge curled over a roller, its lobes hanging in front
        f([(.1 - w, z), (w - .1, z)], r, h * .8, n=2, cut=.03)
        for i in range(n): x = (i / (n - 1) * 2 - 1) * w; f([(x * .86, z + r * .7), (x, z), (x * 1.03, z - r * (.85 - .35 * (x / w) ** 2))], [w / (n - 1) * k for k in (.85, 1.05, 1.0)], [h * .72, h, h * .9], n=4)
    for g in (-1, 1):
        f([(g * .45, 22.95), (g * .45, 21.1)], .05, .13, n=2); p.leaf(g * .06, 22.80, 0 if g > 0 else math.pi, .36, .09, .14)
        for j, z in enumerate((22.16, 21.92, 21.70)): f([(g * .06, z + .10), (g * .20, z + .07), (g * .33, z - .05), (g * .31, z - .17)], [.07, .12, .115, .05], [.17, .22 + .02 * j, .25 + .02 * j, .15], groove=.25, cut=.02)
        f([(g * .055, 22.3), (g * .06, 21.9), (g * .11, 21.45)], [.045, .055, .065], [.18, .22, .27])
    f([(0, 22.3), (0, 21.8), (0, 21.4)], [.27, .36, .40], [.15, .18, .21])
    p.blob(0, 22.84, .05, .06, .2); p.blob(0, 22.72, .05, .06, .2); roll(22.50, .17, .33, .31, 5); roll(21.32, .15, .31, .30, 5)
    u, z = (p.u > -.5) & (p.u < .5), (p.z > 21.1) & (p.z < 22.95); p.H = np.where(p.u < 0, p.H[:, ::-1], p.H); return p.H[np.ix_(z, u)], p.u[u], p.z[z]
def soft(H, r):
    """Blurred over r pixels to each side."""
    k = np.exp(-.5 * (np.arange(-2 * r, 2 * r + 1) / r) ** 2); k /= k.sum(); f = lambda a: np.convolve(np.pad(a, 2 * r, mode='edge'), k, 'valid')
    return np.apply_along_axis(f, 0, np.apply_along_axis(f, 1, H))
def carve(H, px, reach=.045, round_=.012):
    """Height picture -> (metres out of the wall, shift along u, shift along z) for the points of a grid. A plain height picture has straight walls behind every leaf, and who stands below sees hardly anything else: they hung down like icicles. So a thin leaf that lies alone stands out 12 cm at most, crowded carving 23, the arms (broad plates) 38; and the foot of every wall is drawn in under its leaf, like a chisel does it."""
    z, u = (np.arange(n) * px for n in H.shape); ease = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1)); crowd = soft((H > .03).astype(np.float32), round(.13 / px)); arms = np.hypot(u[None] + U0, z[:, None] + Z0 - 25.6); most = .12 + .11 * ease((crowd - .45) / .45); most += (.38 - most) * ease((2.0 - arms) / .3)
    O = soft(most * (1 - np.exp(-H / most)), max(1, round(round_ / px))); B = soft(O, max(1, round(reach / px))); gz, gx = np.gradient(B, px); d = np.minimum(np.maximum(B - O, 0) * 1.5, .075) / (np.hypot(gx, gz) + .15); return O, gx * d, gz * d
def shade(H, px, soft=0.):
    """Preview: late sun from the upper left with cast shade; soft: blur in metres, about what the coarse mesh keeps."""
    if soft: k = np.exp(-.5 * (np.arange(-9, 10) * px / soft * 2) ** 2); k /= k.sum(); H = np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, H, k, 'same'), k, 'same')
    gz, gx = np.gradient(H, px); L = np.array([-.52, .52, .68]); lit = np.maximum((-gx * L[0] - gz * L[1] + L[2]) / np.sqrt(1 + gx ** 2 + gz ** 2), 0); P = np.pad(H, 80)
    for i in range(1, int(.6 / px)): lit *= P[80 + i:80 + i + H.shape[0], 80 - i:80 - i + H.shape[1]] - i * px * L[2] / .52 < H + .004
    return (np.clip(.40 + .60 * lit, 0, 1)[::-1] * 235).astype(np.uint8)
if __name__ == '__main__':
    import sys; from PIL import Image
    for c in (0, 1, 2):
        H, px = (console()[0], .01) if c == 2 else (carve(picture(bool(c), .01)[0], .01)[0], .01)
        for n, r in (('', 0), ('_soft', .04)): im = Image.fromarray(shade(H, px, r)); im.save(f'{sys.argv[1]}/relief{c}{n}.png'); im.resize((400, round(400 * im.height / im.width)), 1).save(f'{sys.argv[1]}/relief{c}{n}_400.png')
