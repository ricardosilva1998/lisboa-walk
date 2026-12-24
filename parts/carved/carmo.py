# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carving for the ruins of the Carmo: frame of the Manueline twin window in the apse wall, leaves of the pier capitals and of the portal's capitals, finial over the front portal.
Measured on photos 298 and 269 (window; scale: the two lights, 2.22 m over all), 357 (pier capitals; shaft .54 m), 210 (portal; block under the finial .60 m). Plain numpy, frame as in carved.py: o out of the wall, y right, z up.
Meant for one stored copy each: the pier capital goes into the shape of the pier that build.py places many times."""
import math
import numpy as np
import carved as C
from carved import Piece, PI, TAU

PALE, STREAK, WARM, TOP = (1., 1., 1.), (.87, .84, .76), (.74, .67, .54), (.93, .84, .68)          # tints: they multiply the picture of 'dressed' in parts/carmo (.62, .57, .47), so white means its plain stone
_k = lambda tint: dict(mat='dressed', tint=tint)
polar = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)


def _done(m, lift=1.):
    """Last step of every piece: tones lifted (below 1 = lighter hollows), and one place on the 2.2 m stone picture for each point. Without it the build gives every face its own, and the points of rounded stone are stored three times."""
    m.t = [tuple(c ** lift for c in t) for t in m.t]; U = [((y + .8 * o) / 2.2, (z + .3 * o) / 2.2) for o, y, z in m.v]; m.uv = {i: [U[k] for k in f] for i, f in enumerate(m.f)}; return m
def _strip(m, at, n, lod, seed, wide=.30, deep=.13):
    """Pierced leaf work along a line: at(t, s) gives (y, z) for t 0..1 along it and s -1..1 across. A stem in waves, a curled leaf and a berry in every bend, dark ground between them."""
    g = np.random.default_rng(seed); k = 6 if lod == 0 else 3; T = np.linspace(0, 1, n * k + 1); P = [at(t, .55 * math.sin(t * n * PI)) for t in T]
    if lod == 2: return m
    C.sweep(m, P, [(-.022, .02, .3), (-.016, deep * .75), (.016, deep * .75), (.022, .02, .3)])
    for i in range(n):
        t, s = (i + .5) / n, 1 if i % 2 == 0 else -1; d = .5 / n
        for a, b, e, w in ((-.9, .75, -.55, .62), (.9, .75, -.55, .62), (0., .4, -.95, .55)) if lod == 0 else ((-.6, .5, -.8, .75),): p, q, r_ = at(t + a * d, s * b), at(t + a * d * .5, 0), at(t + a * d * .1, s * e); C.leaf(m, [(deep * .4, *p), (deep * g.uniform(1.05, 1.35), *q), (deep * .45, *r_)], (1, 0, 0), wide * w, 1, tip=False, tone=g.uniform(.85, 1))
        if lod == 0: C.knob(m, (deep * .85, *at(t, s * .62)), wide * .13, 5, 3)
    return m
def _boss(m, y, z, r, lod, seed):
    """Round cluster of leaves on a corner."""
    if lod == 2: return C.knob(m, (.06, y, z), (r * .8, r, r), 6, 4, .8)
    C.knob(m, (.04, y, z), (r * .75, r * .8, r * .8), 7, 4, .4); g = np.random.default_rng(seed)
    for i in range(6 if lod == 0 else 4): a = TAU * i / (6 if lod == 0 else 4) + g.uniform(-.2, .2); e = (math.cos(a), math.sin(a)); C.leaf(m, [(r * .85, y + e[0] * r * .1, z + e[1] * r * .1), (r * .95, y + e[0] * r * .6, z + e[1] * r * .6), (r * .35, y + e[0] * r * 1.08, z + e[1] * r * 1.08)], (1, 0, 0), r * .85, 1, tip=False, tone=g.uniform(.8, 1))
    return m
def _shaft(m, y, z0, z1, r, n, o=0., rings=(), tone=1.):
    """Round shaft that stands free of the wall by a third; thicker rings at the heights rings."""
    a = np.linspace(-PI * .62, PI * .62, n + 1); pr = [(r, z0)] + [q for z in sorted(rings) for q in ((r, z - .05), (r * 1.35, z - .035), (r * 1.45, z), (r * 1.35, z + .035), (r, z + .05))] + [(r, z1)]
    return C.grid(m, [[(o + q * math.cos(w), y + q * math.sin(w), z) for w in a] for q, z in pr], (1, 0, 0), tone * (.62 + .38 * np.cos(a * .8)))
def _curl(m, pts, wide, thick, side, tone=1., n=6):
    """Leaf that stands up and rolls over, closed all round, along pts (3D, foot to tip); widest two thirds up, hollow along its middle, dark underneath."""
    P = C.curve(pts, 3); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, 1, n); P = np.stack([np.interp(u * s[-1], s, P[:, i]) for i in range(3)], 1); T = C.unit(np.gradient(P, axis=0)); S = np.asarray(side, float); N = np.cross(S, T); w = wide / 2 * np.array([np.interp(q, (0, .3, .65, .9, 1), (.55, .7, 1, .85, .35)) for q in u]); h = thick * np.array([np.interp(q, (0, .7, 1), (.8, 1, .5)) for q in u])
    Q = np.stack([P + S * (w * a)[:, None] + N * (h * b)[:, None] for a, b in ((-1, 0), (-.5, 1), (0, .45), (.5, 1), (1, 0), (0, -1), (-1, 0))], 1); mid = (P[1:] + P[:-1])[:, None] / 2; g = np.array([.75, 1, .6, 1, .75, .35, .75]) * np.linspace(.65, 1, n)[:, None] * tone
    C.grid(m, Q, lambda c: c - mid, g); return m.add(Q[-1][:6], [[0, 1, 2, 3, 4, 5]], g[-1][:6])
def window(lod=0):
    """Frame of the twin window: y 0 between the lights, z 0 on the sill (34.95 in parts/carmo/east.py). Each light 1.02 m wide from .09 to 1.11, straight to z 2.35, round to 2.90. 4.3 m wide, from z -.95 to 3.85. The opening itself, its glass and its reveal stay with the wall."""
    m = Piece(**_k(PALE)); n = (8, 5, 3)[lod]; N = (14, 8, 5)[lod]; c, zs = .60, 2.35
    def light(R, k=1.):          # line over one light, from its inner to its outer foot
        a = np.linspace(0, PI, N + 1); return lambda sg: [(sg * (c - R * math.cos(w)), zs + (R + .04 * k) * math.sin(w)) for w in a]
    for sg in (-1, 1):
        L = light(.53)(sg); C.sweep(m, L if sg < 0 else L, [(r * (-1 if sg > 0 else 1), o, t) for r, o, t in ((-.02, 0, .5), (-.02, .16, 1), (.03, .20, 1), (.08, .15, .7), (.10, .04, .4))][::(1 if sg < 0 else -1)])          # roll round the light
        # leaf arch over it, cut off where it meets the middle and the shafts
        at = lambda t, s, sg=sg: (sg * (c - (.82 + .19 * s) * math.cos(.62 + t * 2.30)), zs + (.82 + .19 * s) * math.sin(.62 + t * 2.30) * 1.02); T = np.linspace(0, 1, N + 1)
        C.grid(m, [[(.03, *at(t, s)) for t in T] for s in (-1.15, 1.0)], (1, 0, 0), .34, False); C.grid(m, [[(o, *at(t, s)) for t in T] for s, o in ((.92, .03), (.95, .17), (1.12, .20), (1.30, .16), (1.34, 0))], (1, 0, .3), np.array([.4, 1, 1, .9, .5])[:, None]); _strip(m, at, 6, lod, 3 + sg, .30, .15)
        # straight leaf strip beside the light, in blocks
        side = lambda t, s, sg=sg: (sg * (1.52 + .15 * s), .02 + t * 2.62); C.grid(m, [[(.03, sg * y, z) for z in (.0, 2.70)] for y in (1.32, 1.72)], (1, 0, 0), .34, False); _strip(m, side, 9, lod, 7 + sg, .27, .15)
        for y in (1.335, 1.705): C.block(m, 0, .10, sg * y - .02, sg * y + .02, 0, 2.70, .8)
        for z in (.90, 1.80) if lod < 2 else (): C.block(m, 0, .13, *sorted((sg * 1.32, sg * 1.72)), z - .03, z + .03, .9)
        # shafts: thin one at the light, stout one outside with its finial
        _shaft(m, sg * 1.21, 0, 2.28, .075, n, .05, (.45, 1.02) if lod < 2 else ()); m.join(C.capital('tuscan', .075, .16, lod=max(lod, 1), **_k(PALE)), (.05, sg * 1.21, 2.22))
        _shaft(m, sg * 1.89, .45, 2.62, .145, n + 2, .05, (.50, 2.58)); m.join(_pinnacle(lod), (.05, sg * 1.89, 2.60))
        if lod == 0:          # square studs in rows on the stout shaft
            for i in range(9):
                for w in (-.75, 0, .75): o, y, z = .05 + .145 * math.cos(w), sg * 1.89 + .145 * math.sin(w), .68 + i * .215 + (.10 if w else 0); m.add([(o - .01, y - .025, z), (o - .01, y, z - .03), (o - .01, y + .025, z), (o - .01, y, z + .03), (o + .03, y, z)], [[1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 4]])
        C.block(m, 0, .20, *sorted((sg * 1.70, sg * 2.08)), .02, .45, .5); _boss(m, sg * 1.89, .24, .22, lod, 11 + sg); C.block(m, 0, .16, *sorted((sg * 1.14, sg * 2.14)), -.50, .02, .5)
        for y, z, r in ((1.95, -.24, .23), (1.52, -.22, .20), (1.98, -.72, .24), (1.48, -.74, .20)): _boss(m, sg * y, z, r, lod, int(100 * y))
    _shaft(m, 0, .16, 2.05, .07, n, .06); [m.join(q, p) for q, p in ((C.base('attic', .07, .16, lod=max(1, lod), **_k(PALE)), (.06, 0, 0)), (C.capital('corinthian', .07, .34, lod=1 if lod == 0 else 2, **_k(PALE)), (.06, 0, 2.03)))]
    # boss where the arches meet: pointed shield in a roll
    b = [(0, 2.42), (.20, 2.72), (.29, 3.02), (.17, 3.24), (0, 3.46), (-.17, 3.24), (-.29, 3.02), (-.20, 2.72)]; C.sweep(m, C.curve(b + b[:1], (3, 2, 1)[lod])[:-1], [(-.09, .10, .5), (-.06, .24), (0, .28), (.05, .22), (.06, 0, .5)], True); m.add([(.12, y * .8, 2.98 + (z - 2.98) * .8) for y, z in b] + [(.24, 0, 2.98)], [[i, (i + 1) % 8, 8] for i in range(8)], [.55] * 8 + [1], True)
    if lod < 2: [C.leaf(m, [(.12, s * .10, 2.62), (.24, s * .16, 2.50), (.12, s * .10, 2.36)], (1, 0, 0), .16, 1, tip=False) for s in (-1, 1)]
    # sill with a carved front, fat leafy roll under it
    C.block(m, 0, .22, -1.14, 1.14, -.09, 0); C.block(m, 0, .10, -1.14, 1.14, -.50, -.09, .55); _strip(m, lambda t, s: (-1.10 + 2.2 * t, -.30 + .13 * s), 11, max(lod, 1), 21, .22, .14)
    a = np.linspace(-PI / 2, PI / 2, n + 1); C.grid(m, [[(.05 + .20 * math.cos(w), y, -.71 + .19 * math.sin(w)) for w in a] for y in (-1.26, 1.26)], (1, 0, 0), .45 + .45 * (np.sin(a) > -.2))
    if lod == 0:
        for i in range(17): y = -1.2 + i * .15; C.leaf(m, [(.18, y, -.86), (.29, y + .03, -.72), (.20, y + .06, -.56)], (1, 0, 0), .16, 1, tip=False, tone=.85 if i % 2 else 1)
    C.block(m, 0, .12, -1.30, 1.30, -.95, -.88, .5); return _done(m, .6)
def _pinnacle(lod):
    """Free end of the stout shaft: a fluted stump and a great leaf that curls forward; 1.2 m high."""
    m = Piece(**_k(PALE)); C.turned(m, [(.10, 0), (.12, .06), (.10, .12), (.10, .52), (.17, .58), (.19, .64), (.12, .70), (.13, .98), (.06, 1.10)], (10, 7, 5)[lod], (.7, 1, .7, .7, 1, 1, .6, .8, 1))
    if lod < 2:
        for a in (0, 1.35, -1.35): _curl(m, [polar(a, .10, .62), polar(a, .17, .86), polar(a, .24, 1.10), polar(a, .33, 1.14), polar(a, .34, 1.02)], .27, .035, polar(a + PI / 2, 1, 0), n=7 if lod == 0 else 5)
        for a in (-.8, .8) if lod == 0 else (): C.leaf(m, [polar(a, .10, .14), polar(a, .16, .34), polar(a, .13, .52)], (math.cos(a), math.sin(a), 0), .15, 1, tip=False)
    return m
def pier_leaves(r=.27, lod=0, turn=0., wide=250, seed=1):
    """Bell of one shaft of a nave pier with its curled leaves: foot at z 0 on the neck ring, .62 m high, for the shaft radius r. Only wide degrees of it round the direction turn; the rest is inside the pier. Neck ring and eight-sided top stay as they are."""
    m = Piece(**_k(STREAK)); g = np.random.default_rng(seed); W = math.radians(wide); k = 8 * wide / 360; n = round(k * (4 if lod == 0 else 2 if lod == 1 else 1)); a = math.radians(turn) + np.linspace(-W / 2, W / 2, n + 1); f = np.abs(np.cos((a - math.radians(turn)) * 4)) ** .7 if lod < 2 else np.ones(n + 1); streak = np.repeat(g.uniform(.50, 1., n // 2 + 1), 2)[:n + 1]
    prof = ((0, 0, .8), (.0, .10, .7), (.015, .30, .8), (.05, .46, .95), (.095, .56, 1), (.10, .60, .9), (.02, .62, .5)) if lod < 2 else ((0, 0, .7), (.03, .35, .8), (.10, .62, .8)); C.grid(m, [[polar(w, r + d + .028 * q * (z < .55) , z) for w, q in zip(a, f)] for d, z, _ in prof], lambda c: c * (1, 1, 0), np.array([[t * (.42 + .58 * q) * s for q, s in zip(f, streak)] for _, _, t in prof]))
    if lod == 2: return _done(m)
    for i in range(round(k)):
        w = math.radians(turn) - W / 2 + (i + .5) * W / round(k); t = g.uniform(.6, 1.0); _curl(m, [polar(w, r + .01, .06), polar(w, r + .05, .20), polar(w, r + .10, .32), polar(w, r + .175, .33), polar(w, r + .19, .24)], .15, .026, polar(w + PI / 2, 1, 0), t, 7 if lod == 0 else 5)
        if lod == 0: v = w + W / round(k) / 2; C.leaf(m, [polar(v, r + .015, .06), polar(v, r + .055, .13), polar(v, r + .06, .21)], (math.cos(v), math.sin(v), 0), .12, 1, tip=False, tone=g.uniform(.45, .9))
    return _done(m)
def portal_leaves(q=.105, lod=0, turn=0., seed=1):
    """Leaves of one capital of the front portal, on its bell of parts/carmo/west.py (shaft radius q, foot at 33.17): two rows with deep holes between them, the front 220 degrees round +o, turned by turn; .40 m high."""
    m = Piece(**_k(WARM)); g = np.random.default_rng(seed); T = math.radians(turn)
    if lod == 2: a = T + np.radians(np.linspace(-105, 105, 5)); return _done(C.grid(m, [[polar(w, q + d, z) for w in a] for d, z in ((.02, .05), (.13, .40))], lambda c: c * (1, 1, 0), .6))
    for z, d, n, h, wd in ((.05, .02, 4 if q < .08 else 5, .19, .11), (.21, .05, 3 if q < .08 else 4, .19, .13)):
        for i in range(n): a = T + math.radians(-105 + 210 * (i + .5) / n) + g.uniform(-.08, .08); _curl(m, [polar(a, q + d - .01, z), polar(a, q + d + .035, z + h * .5), polar(a, q + d + .08, z + h * .95), polar(a, q + d + .115, z + h * .65)], wd, .018, polar(a + PI / 2, 1, 0), g.uniform(.5, 1.), 5)
        if lod == 0: [C.knob(m, polar(a, q + d + .06, z + h * .5), .022, 5, 3, .8) for a in T + np.radians(-105 + 210 * np.arange(1, n) / n)]
    return _done(m)
def finial(lod=0):
    """Finial over the front portal: square neck, bulb of hanging leaves, bud; .64 m wide like its block, .97 m high, middle of its foot at (0, 0) on the block (42.22 in parts/carmo/west.py)."""
    m = Piece(**_k(TOP)); C.block(m, -.15, .15, -.15, .15, 0, .24, .8); n = (24, 12, 6)[lod]; k = .77
    C.turned(m, [(r * k, z) for r, z in ((.18, .13), (.30, .17), (.335, .28), (.34, .42), (.32, .56), (.22, .71), (.08, .78))], n, (.3, .4, .5, .6, .65, .8, .9))
    if lod == 2: return _done(m)
    for i in range(9): a = TAU * i / 9; C.leaf(m, [polar(a, r * k, z) for r, z in ((.06, .78), (.24, .74), (.355, .54), (.365, .34), (.29, .15))], (math.cos(a), math.sin(a), .5), .245 * k, lod, 3, fold=.34, ragged=.2, tip=False, back=True, blunt=.3, tone=.86 if i % 2 else 1)
    for i in range(4): a = TAU * (i + .5) / 4; _curl(m, [polar(a, r * k, z) for r, z in ((.05, .74), (.10, .85), (.19, .88), (.23, .79))], .12, .018, polar(a + PI / 2, 1, 0), .9, 5)
    return _done(m.join(C.bud(.22, .055, 6, lod=1, **_k(TOP)), (0, 0, .75)))
PIECES = dict(window=window, pier_leaves=lambda lod=0: pier_leaves(lod=lod, wide=360), portal_leaves=lambda lod=0: portal_leaves(lod=lod), finial=finial)
MOST = dict(window=(10680, 4820, 1460), pier_leaves=(1150, 640, 40), portal_leaves=(640, 500, 10), finial=(2030, 730, 100))          # triangles allowed near, middle, far: look.py --check
