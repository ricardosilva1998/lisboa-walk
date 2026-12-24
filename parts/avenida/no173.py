# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 173, the tall pale stone house with the round glass bay, left of the Cinema Sao Jorge, as in 2022. Measures, sources, guesses: no173.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no173.py -- --shot photo,front,corner,close --ev .6        no173.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -41.60 + o), y = s - 392.69 (northwards, to the right seen from the avenue; the round bay ends and the straight front begins at y = 0), z up. Front: t = y. Side wall: t from its west end, X(c) = c metres from the corner. Round bay: t along the line 'v' from its west end, V(c) = c metres before the corner."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('no173', 'west', 392.69, 41.60); iron('heritage')
E, FOOT, W_ = 18.66, 19.0, (-15.62, -.21); M_ = 9.31; SL = math.hypot(*W_); X = lambda c: SL - c
def rounded(p, k):
    for _ in range(k): p = [p[0]] + [tuple(a * (1 - q) + b * q for a, b in zip(u, v)) for u, v in zip(p, p[1:]) for q in (.25, .75)] + [p[-1]]
    return p
VL = float(line('v', rounded([(-5.33, -7.77), (-3.23, -5.80), (-1.73, -3.88), (-.60, -2.11), (0, 0)], L(2, 1)))[-1]); V = lambda c: VL - c
STONE_, CREAM, TILE_, SASH, FRAME, SHUT, SLATE, CLAY, BLACK, OAK = (.585, .570, .520), (.615, .575, .455), (.455, .465, .395), (.72, .72, .69), (.050, .055, .062), (.62, .625, .625), (.062, .068, .082), (.36, .15, .085), (.013, .013, .015), (.19, .085, .035); S = dict(tint=STONE_)
C5 = (1.67, 4.65, 13.96, 16.93); C3 = (M_ - 1.84, M_, M_ + 1.84); CS = (C5[0], C5[1], *C3, C5[2], C5[3]); W = 1.18; SC = (2.3, 5.6, 9.0, 12.6)                 # middles of the windows: outer pairs, middle three; side wall, from the corner
F = [(25.28, 28.02), (29.12, 31.80), (33.02, 35.50), (36.84, 39.30)]; SLABS = (25.05, 28.95, 32.82, 36.62); SILL2 = 29.62; TOP = 40.0                                 # doors of the four floors, undersides of the balconies
ARCH = [(1.67, 1.90, 23.45, .95), (4.65, 1.90, 23.45, .95), (M_, 2.80, 23.10, .82), (13.96, 1.90, 23.45, .95), (16.93, 1.72, 23.35, .86)]                              # shop openings: middle, width, springing, rise
VA = [(1.75, 1.70, 23.2, .85), (4.55, 1.70, 23.2, .85), (7.35, 1.70, 23.2, .85)]; COL = (M_ - 3.18, M_ + 3.18); PIL = (3.16, 15.46)
WORN = weather(173, CREAM, (.655, .630, .545), (.33, .30, .24), 20.6, [25.0, 28.9, 32.8, 36.6, 39.9]); WORNL = weather(175, STONE_, (.63, .615, .57), (.33, .31, .265), 20.0, [24.9]); WORNS = weather(174, TILE_, (.52, .53, .47), (.27, .27, .23), 25.2, [28.9, 32.8, 36.6, 39.9])
def side(m, f): return on(m, W_, (0, 0), f)
def bay(m, f): t = Mesh(); f(t); return round_(m, 'v', t_join(t)) if t.v else m
def t_join(t): return lambda x: x.join(t)
P1 = tuple(spot('v', V(4.4))); P2 = (-6.3, W_[1] * 6.3 / 15.62)                                          # end of the glass bay on the round line; where its straight back wall meets the side wall
assert .3 < P1[0] + 3 < 2 and -5 < P1[1] < -3, P1
def back(m, f): return on(m, P2, P1, f)
def dome(c, w, z0, zs, r, n=None): n = n or L(16, 6); return [(c + w / 2, z0)] + [(c + w / 2 * math.cos(a), zs + r * math.sin(a)) for a in np.linspace(0, PI, n + 1)] + [(c - w / 2, z0)]
def walk(t): return pav(t) + .03
def vwalk(t): a, b = spot('v', t, .6); z = pav(b, a); return (z if 18.8 < z < 21 else 19.62) + .03                      # no pavement height on the map close to the neighbour
def walls(m):
    if FAR: face(m, 0, 0, E, FOOT, 25.05, tint=STONE_); face(m, 0, 0, E, 25.05, TOP, 'plain', CREAM)
    else:
        pane(m, rect(E / 2, E, FOOT, 25.05), [dome(c, w, walk(c), zs, r) for c, w, zs, r in ARCH], 0, 'plain', STONE_); wear(m, STONE_, WORNL, .6); t = Mesh()
        for j, (a, b) in enumerate(F): pane(t, rect(E / 2, E, (25.05, 28.9, 32.8, 36.6)[j], (28.9, 32.8, 36.6, TOP)[j]), [rect(c, W, SILL2 if j == 1 and c in (C3[0], C3[2]) else a, b) for c in CS], 0, 'plain', CREAM)
        wear(t, CREAM, WORN, .8); m.join(t); gaps = [(c - w / 2 - .3, c + w / 2 + .3, FOOT, zs + .2) for c, w, zs, r in ARCH] + [(c - w * .36, c + w * .36, zs, zs + r + .32) for c, w, zs, r in ARCH] + [(M_ - 2.9, M_ + 2.9, FOOT, 24.9)]; grooves(m, 0, 0, E, np.arange(20.5, 24.9, .47), gaps, STONE_, .016, 1.25, .5)
    def f(t, n):
        if FAR: face(t, 0, 0, n, 24.5, TOP, 'plain', TILE_); return
        pane(t, rect(n / 2, n, 24.5, TOP), [rect(X(c), W, a, b) for c in SC for a, b in F if not (c < 6 and a < 36)], 0, 'plain', TILE_); wear(t, TILE_, WORNS, 1.)
    side(m, f); q = [(-15.62, -.21), (-12.04, -2.81), (-5.33, -7.77)]
    for a, b in zip(q, q[1:]): on(m, a, b, lambda t, n: face(t, 0, 0, n, FOOT, 25.3, 'plain', mul(TILE_, .9)))
    m.add([(0, E, 24.), (-15.62, E, 24.), (-15.62, E, TOP), (0, E, TOP)], [[0, 1, 2, 3]], 'plain', tint=mul(STONE_, .8)); m.add([(-15.62, E, FOOT), (*W_, FOOT), (*W_, TOP), (-15.62, E, TOP)], [[0, 1, 2, 3]], 'plain', tint=mul(STONE_, .8))
def window(t, c, z0, z1, w=W, o=0., sash=SASH, tint=STONE_, drop=None):
    """French window behind a roller shutter that hangs down part of the way, in a flat stone frame."""
    d = drop if drop is not None else float(np.random.default_rng(int(abs(c) * 100 + z0 * 7)).choice((.22, .30, .42, .55, .75, 1., 1.), p=(.18, .2, .16, .12, .1, .12, .12))); s = z1 - .16 - (z1 - z0 - .2) * d; q = rect(c, w, z0, z1)
    if FAR: face(t, .02, c - w / 2 - .17, c + w / 2 + .17, z0, z1 + .17, tint=tint); face(t, .03, c - w / 2, c + w / 2, z0, z1, 'paint', FRAME if d < .9 else SHUT); face(t, .045, c - w / 2 + .05, c + w / 2 - .05, s, z1, 'paint', SHUT); return
    slab(t, rect(c, w + .34, z0, z1 + .17), [rect(c, w, z0 + .003, z1)], 0, .045, 'stone', tint, back=False); hole(t, q, 0, -.24, tint=tint); bar(t, -.24, -.03, c - w / 2, c + w / 2, z1 - .19, z1, 'paint', (.70, .70, .68), b=.01); [bar(t, -.24, -.05, c + e * (w / 2 - .02) - .022, c + e * (w / 2 - .02) + .022, z0, z1 - .19, 'paint', FRAME) for e in (-1, 1)]
    if d < .97: shut(t, c, w - .06, z0, z1 - .1, -.24, sash, None, (.36,), .32)
    n = max(3, round((z1 - .19 - s) / .055)); p = [q_ for i in range(n) for q_ in ((-.105, s + (z1 - .19 - s) * i / n), (-.085, s + (z1 - .19 - s) * (i + .85) / n))]; k = len(p)
    t.add([(o_, y, z) for y in (c - w / 2 + .04, c + w / 2 - .04) for o_, z in p], [[i, k + i, k + i + 1, i + 1] for i in range(k - 1)], 'paint', tint=SHUT); bar(t, -.12, -.07, c - w / 2 + .04, c + w / 2 - .04, s - .05, s, 'paint', (.5, .5, .5), True)
def windows(m):
    for j, (a, b) in enumerate(F):
        for c in CS:
            low = j == 1 and c in (C3[0], C3[2]); window(m, c, SILL2 if low else a, b); 
            if low: bar(m, 0, .13, c - W / 2 - .22, c + W / 2 + .22, SILL2 - .12, SILL2 + .005, b=.012, **S)
            if j in (0, 2) and not FAR: bar(m, 0, .13, c - .82, c + .82, b + .30, b + .40, b=.015, **S); bar(m, 0, .07, c - .76, c + .76, b + .23, b + .30, **S)
    side(m, lambda t, n: [window(t, X(c), a, b, tint=mul(STONE_, .75)) for c in SC for a, b in F if not (c < 6 and a < 36)])
def shelf(t, a, b, o, z, cs, h=.17, con=.30, tint=STONE_):
    """Balcony slab with a rounded edge on scrolled brackets."""
    if FAR: bar(t, 0, o, a, b, z, z + h, tint=tint); return
    ledge(t, a, b, o - .07, [(0, z), (.04, z + .03), (.04, z + h * .45), (.08, z + h * .6), (.08, z + h - .02), (.05, z + h)], tint=tint); [console(t, c, .17, z - con, z, .02, o * .72, tint, False) for c in cs]
def ledges(m):
    """Mouldings, balconies, pilasters, columns, balustrades of the front."""
    k = mul(STONE_, .95); p = [W_, (0, 0), (0, E)]
    moulding(m, [(0, 0), (0, E)], [(0, 24.92), (.05, 24.94), (.05, 25.03), (.14, 25.10), (.14, 25.20), (0, 25.26)] if not FAR else [(0, 24.92), (.14, 25.1), (0, 25.26)], tint=k)
    for a, b, o in ((32.55, 32.95, .16), (36.40, 36.72, .12)): moulding(m, p, [(0, a), (.04, a + .02), (.04, a + .14), (o, b - .12), (o, b - .02), (0, b)] if not FAR else [(0, a), (o, b - .1), (0, b)], tint=k)
    FAR or moulding(m, p, [(0, 39.50), (.05, 39.53), (.05, 39.60), (0, 39.63)], **S); moulding(m, p, [(0, 39.92), (.06, 39.94), (.09, 40.04), (.28, 40.12), (.38, 40.22), (.38, 40.33), (.44, 40.40), (.44, 40.46), (-.5, 40.50)] if not FAR else [(0, 39.92), (.4, 40.25), (.44, 40.46), (-.5, 40.5)], tint=mul(STONE_, .90))
    for j, zs in ((0, SLABS[0]), (1, SLABS[1])): [shelf(m, c - 1.02, c + 1.02, .58, zs, (c - .7, c + .7) if j else (c - .7, c, c + .7)) for c in ((*C5, M_) if j else C5)]
    for a, b, cs in ((.82, 5.55, C5[:2]), (6.62, 12.0, C3), (13.07, 17.85, C5[2:])): shelf(m, a, b, .62, SLABS[2], [c + e * .68 for c in cs for e in (-1, 1)])
    shelf(m, .45, 18.2, .62, SLABS[3], [c + e * .68 for c in CS for e in (-1, 1)]); shelf(m, COL[0] + .3, COL[1] - .3, .60, SLABS[0], [c + e * .62 for c in C3 for e in (-1, 1)])
    a, b = COL[0] + .32, COL[1] - .32; ps = [a + .16, M_ - .92, M_ + .92, b - .16]; z0, z1 = 25.22, 26.20                                            # stone balustrade of the middle window group
    bar(m, .32, .58, a, b, z0, z0 + .14, back=True, **S); bar(m, .29, .61, a, b, z1 - .14, z1, back=True, b=.012, **S); [bar(m, .33, .57, y - .17, y + .17, z0 + .14, z1 - .14, back=True, **S) for y in ps]
    for y0, y1 in zip(ps, ps[1:]): FAR and face(m, .45, y0, y1, z0, z1, tint=mul(STONE_, .6)); n = 6; [pots(m, y0 + .17 + (y1 - y0 - .34) * (i + .5) / n, .45, z0 + .14, z1 - .14, .085, STONE_, 7) for i in range(n)]
    for c in (*PIL, .42, E - .42):                                                 # flat giant pilasters
        w = .74 if c in PIL else .80; bar(m, 0, .07, c - w / 2, c + w / 2, 25.26, 31.45, **S); [bar(m, 0, .07, c - w / 2 + .04, c + w / 2 - .04, *q, **S) for q in ((32.95, 36.42), (36.8, 39.92))]
        moulding(m, [(0, c - w / 2), (.07, c - w / 2), (.07, c + w / 2), (0, c + w / 2)], [(0, 31.45), (.05, 31.47), (.05, 31.54), (.01, 31.56), (.01, 31.72), (.06, 31.80), (.10, 31.86), (.10, 31.95), (.13, 32.02), (.13, 32.10), (0, 32.12)] if not FAR else [(0, 31.45), (.13, 32.1), (0, 32.12)], **S)
    for c in COL:                                                                  # columns with a bracket below and a post on top
        bar(m, 0, .66, c - .34, c + .34, 25.08, 25.30, b=.015, **S); bar(m, 0, .64, c - .30, c + .30, 25.30, 26.45, b=.01, **S); bar(m, 0, .10, c - .36, c + .36, 26.45, 32.55, **S); lathe(m, [(.285, 0), (.285, .08), (.26, .11), (.28, .18), (.255, .24), (.245, .30), (.245, 1.6), (.205, 4.55), (.235, 4.60), (.205, 4.64), (.205, 4.76)] if not FAR else [(.29, 0), (.25, .3), (.21, 4.76)], (.34, c, 26.45), 'stone', L(18, 6), STONE_)
        bar(m, .06, .62, c - .29, c + .29, 31.38, 31.47, b=.01, **S); bar(m, 0, .60, c - .27, c + .27, 31.47, 32.10, **S); moulding(m, [(0, c - .27), (.60, c - .27), (.60, c + .27), (0, c + .27)], [(0, 32.10), (.06, 32.14), (.06, 32.24), (.02, 32.26), (.02, 32.5), (.12, 32.66), (.12, 32.82), (.04, 32.96), (-.05, 32.97)] if not FAR else [(0, 32.1), (.12, 32.7), (-.05, 32.97)], **S)
        bar(m, .02, .58, c - .24, c + .24, 32.95, 33.85, b=.01, **S); bar(m, .0, .62, c - .29, c + .29, 33.85, 33.98, b=.015, **S); FAR or lathe(m, [(.08, 0), (.06, .05), (.13, .13), (.15, .22), (.12, .32), (.01, .37)], (.31, c, 33.98), 'stone', 12, STONE_); bar(m, 0, .54, c - .27, c + .27, 24.72, 25.08, **S); console(m, c, .46, 23.55, 24.72, .02, .48, STONE_)
        if FAR: continue
        for e in (-1, 1):
            tube(m, [(q, c + e * .22, 31.30) for q in (.08, .60)], .10, 'stone', 10, True, STONE_); tube(m, [(.605, c + e * .22 + .055 * math.cos(a), 31.30 + .055 * math.sin(a)) for a in np.linspace(0, 6.2, 9)], .012, 'stone', 4, tint=mul(STONE_, .8))
        [ball(m, (.57, c + y, 31.18), (.05, .07, .07), 'stone', 7, 5, STONE_) for y in (-.09, .09)]; [ball(m, (.52, c + .11 * e, 24.9), (.07, .10, .12), 'stone', 8, 6, STONE_) for e in (-1, 1)]
    if not FAR:
        for c in (C3[0], C3[2]):                                                   # carved discs between the first two floors
            slab(m, oval_(c, 28.98, .36), [], 0, .06, 'stone', STONE_, back=False); band(m, [(c - 1.05, 28.86), (c - .62, 28.86), *[(c + .47 * math.cos(a), 28.98 + .47 * math.sin(a)) for a in np.linspace(PI - .1, .1, 11)], (c + .62, 28.86), (c + 1.05, 28.86)], .10, .06, 'stone', STONE_)
        bar(m, 0, .09, M_ - 2.75, M_ + 2.75, 28.30, 28.40, b=.015, **S)
        for y in (M_ - 2.55, M_ - .92, M_ + .92, M_ + 2.55): border(m, rect(y, .34, 29.9, 31.6), 0, .05, .03, STONE_, 'stone')
def oval_(c, z, r, n=20): return [(c + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * PI, n + 1)[:-1]]
def roof(m):
    """Balustrade with urns, stone dormer in the middle, slate slope with dormers, tile roof with the lantern."""
    z0, z1 = 40.48, 41.14; po = [.36, 3.22, 6.12]; po += [2 * M_ - y for y in po[::-1]]; o = .22
    balustrade(m, .02, M_ - 1.95, o, z0, z1, po[:3], .46, .23, STONE_, .10, .12, .24); balustrade(m, M_ + 1.95, E - .02, o, z0, z1, po[3:], .46, .23, STONE_, .10, .12, .24)
    for a, b in ((po[2], M_ - 1.4), (M_ + 1.4, po[3])): bar(m, -.05, .20, a, b, z0, z1 - .12, back=True, **S)
    [urn(m, y, .10, z1, .92) for y in po]
    c, w = M_, 2.86; q = rect(c, 1.18, 40.56, 42.72); slab(m, rect(c, w, 40.4, 43.38), [q] if not FAR else [], -1.7, .10, 'stone', STONE_, back=False); window(m, c, 40.56, 42.72, drop=.42) if FAR else None                                     # dormer
    if not FAR: t = Mesh(); window(t, c, 40.56, 42.72, drop=.42); t.v = [(a + .1, b, d) for a, b, d in t.v]; m.join(t)
    for e in (-1, 1): bar(m, .1, .17, c + e * 1.10 - .22, c + e * 1.10 + .22, 40.5, 43.2, **S); v = [(c + e * 1.42, 40.6), (c + e * 1.98, 40.6), (c + e * 2.02, 41.05), (c + e * 1.82, 41.32), (c + e * 1.62, 41.45), (c + e * 1.52, 41.8), (c + e * 1.42, 42.3)]; slab(m, v, [], -.18, .08, 'stone', STONE_)
    ledge(m, c - w / 2, c + w / 2, .10, [(0, 43.12), (.05, 43.15), (.05, 43.32), (.18, 43.42), (.25, 43.50), (.25, 43.62), (0, 43.66)] if not FAR else [(0, 43.12), (.25, 43.5), (0, 43.66)], tint=mul(STONE_, .95)); a_ = [(c + 1.66 * math.sin(a) / math.sin(.86), 43.62 + (math.cos(a) - math.cos(.86)) / (1 - math.cos(.86)) * .80) for a in np.linspace(.86, -.86, L(15, 4))]
    slab(m, a_, [], -1.5, .16, 'stone', STONE_, back=False); FAR or band(m, a_[::-1], .15, .34, 'stone', STONE_); FAR or on(m, (.0, 0), (.0, 1), lambda t, n: band(t, [(y, z + .07) for y, z in a_[::-1]], .08, .40, 'stone', mul(STONE_, .92))); urn(m, c, .05, 44.42, 1.05); shelf(m, c - 1.25, c + 1.25, .72, 40.26, (c - .92, c + .92), .22, .42)
    pr = [(-.42, 40.5), (-.75, 41.9), (-1.10, 43.10)]; n = 7; prof = pr if FAR else [v for a, b in zip(pr, pr[1:]) for i in range(n) for v in ((a[0] + (b[0] - a[0]) * i / n + .022, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n - .004))]
    for a, b in ((0, M_ - 1.42), (M_ + 1.42, E)): moulding(m, ([W_, (0, 0), (0, b)] if a == 0 else [(0, a), (0, E)]), prof, 'matt', SLATE, False); moulding(m, ([W_, (0, 0), (0, b)] if a == 0 else [(0, a), (0, E)]), [(-1.12, 43.04), (-.95, 43.06), (-.88, 43.16), (-.90, 43.30), (-1.0, 43.38), (-1.3, 43.42)] if not FAR else [(-1.1, 43.05), (-.88, 43.2), (-1.3, 43.42)], 'matt', mul(SLATE, .8), False)
    def dorm(t, c, d):
        dormer(t, c, 1.62, 40.7, 42.98, d, 2.0, (1.16, 40.95, 42.72), mul(SLATE, .75), 0, SASH)
        if FAR: face(t, -d + .04, c - .55, c + .55, 41.2, 42.7, 'paint', SHUT); return
        bar(t, -d - .09, -d - .01, c - .53, c + .53, 41.45, 42.68, 'paint', SHUT); p = [(c - .95, 42.92), (c + .95, 42.92), (c + .95, 43.0), (c, 43.26), (c - .95, 43.0)]; slab(t, p, [], -1.5, -d + .14, 'matt', mul(SLATE, .7), back=False)
    [dorm(m, c, .42) for c in (M_ - 7.35, M_ - 4.62, M_ + 4.45, M_ + 7.35)]; side(m, lambda t, n: [dorm(t, X(c), .42) for c in SC])
    a, b, c_, d = (-1.28, 1.15), (-1.28, E), (-15.6, E), (-15.6, 1.0); r0, r1 = (-8.4, 6.5, 46.3), (-8.4, E, 46.3); z = 43.40
    m.add([(*a, z), (*b, z), r1, r0], [[0, 1, 2, 3]], 'matt', tint=CLAY); m.add([(*d, z), (*a, z), r0], [[0, 1, 2]], 'matt', tint=CLAY); m.add([(*c_, z), (*d, z), r0, r1], [[0, 1, 2, 3]], 'matt', tint=CLAY); m.add([(-15.6, E, TOP), (-.4, E, TOP), (-1.1, E, z), (-15.6, E, z)], [[0, 3, 2, 1]], 'plain', tint=STONE_); m.add([(*b, z), (*c_, z), r1], [[0, 1, 2]], 'plain', tint=STONE_); m.add([(-15.62, E, TOP), (*W_, TOP), (*d, z), (-15.6, E, z)], [[0, 1, 2, 3]], 'plain', tint=STONE_)
    if not FAR:
        for i in range(44): y = 1.4 + i * .39; k = (y - 1.15) / 5.35; e = np.array((-1.28 - 7.12 * min(1, k), y, z + 2.9 * min(1, k))); tube(m, [(-1.28, y, z + .02), tuple(e)], .05, 'matt', 4, tint=mul(CLAY, 1.08))
    bar(m, -10.4, -7.4, 14.6, 17.7, 44.6, 47.1, 'matt', mul(SLATE, .9), True); p = [(-10.6, 14.4), (-7.2, 14.4), (-7.2, 17.9), (-10.6, 17.9)]; plate(m, p, 47.08, 'matt', SLATE, True); [m.add([(*u, 47.1), (*v, 47.1), (-8.9, 16.15, 47.85)], [[0, 1, 2]], 'matt', tint=CLAY) for u, v in zip(p[::1], p[1:] + p[:1])]
def glassbay(m):
    """Three storeys of glass between slim columns on the round corner, over the rusticated ground floor and its terrace."""
    st = [(25.25, 26.15, 28.30, 28.95), (28.95, 29.12, 32.02, 32.72), (32.72, 32.90, 35.52, 36.25)]
    def storeys(t, a, b, us, pier):
        for j, (z0, s, h, z1) in enumerate(st):
            wi = [((p + q) / 2, q - p - .24) for p, q in zip(us, us[1:])]
            if FAR: face(t, 0, a, b, z0, z1, tint=STONE_); [face(t, .02, c - w / 2, c + w / 2, s, h, 'glass') for c, w in wi]; continue
            pane(t, rect((a + b) / 2, b - a, z0, z1), [rect(c, w, s, h) for c, w in wi], 0, 'stone', STONE_)
            for c, w in wi:
                q = rect(c, w, s, h); zt = h - .62; hole(t, q, 0, -.16, **S); n = 4
                for i in range(n): glass(t, rect(c + w * ((i + .5) / n - .5), w / n, s, h), -.16)
                for x in np.linspace(c - w / 2, c + w / 2, 4): bar(t, -.16, -.08, x - .035, x + .035, s, h, 'paint', SASH)
                for z in (s + .05, zt, h - .05): bar(t, -.16, -.075, c - w / 2, c + w / 2, z - .045, z + .045, 'paint', SASH)
                [bar(t, -.16, -.10, c - w / 2, c + w / 2, z - .015, z + .015, 'paint', SASH) for z in (s + (zt - s) * .36, s + (zt - s) * .68)]
                j or border(t, rect(c, w - .1, z0 + .22, s - .16), 0, .04, .03, STONE_, 'stone')
            for x in us: lathe(t, [(.115, 0), (.115, .5), (.135, .54), (.10, .60), (.09, .66), (.085, h - s - .30), (.10, h - s - .28), (.085, h - s - .24), (.10, h - s - .18), (.14, h - s - .04), (.14, h - s)], (.06, x, s), 'stone', 9, STONE_); bar(t, 0, .20, x - .14, x + .14, h, h + .10, **S)
            bar(t, 0, .16, us[0] - .16, us[-1] + .16, s - .13, s, **S); bar(t, 0, .10, us[0] - .16, us[-1] + .16, h + .10, h + .34, **S)
        if pier: bar(t, 0, .07, pier - .24, pier + .24, 25.25, 36.25, **S)
    bay(m, lambda t: storeys(t, V(4.4), VL, [V(3.70), V(2.0), V(.28)], V(4.12))); n = math.dist(P1, P2); back(m, lambda t, _: storeys(t, 0, n, [.45, (n - .2) / 2, n - .75], n - .28))
    top = [P2, *[tuple(spot('v', t)) for t in [V(4.4), *[q for q in LINE['v'][1] if V(4.4) + .05 < q < VL - .05], VL]]]; plate(m, top, 36.36, 'matt', (.40, .39, .36))
    for a, b, o in ((28.42, 28.98, .20), (32.14, 32.74, .20), (35.70, 36.38, .26)): moulding(m, top, [(0, a), (.05, a + .02), (.05, a + .2), (o * .6, a + .28), (o, a + .36), (o, b - .06), (o - .03, b), (-.1, b + .01)] if not FAR else [(0, a), (o, a + .36), (o, b), (-.1, b)], tint=mul(STONE_, .88), caps=False)
    p = spot('v', V(4.15), -.2); bar(m, p[0] - .22, p[0] + .22, p[1] - .22, p[1] + .22, 36.36, 37.35, back=True, b=.012, **S); bar(m, p[0] - .27, p[0] + .27, p[1] - .27, p[1] + .27, 37.35, 37.45, back=True, b=.012, **S); lathe(m, [(.07, 0), (.06, .05), (.15, .14), (.18, .25), (.14, .37), (.01, .43)], (*p, 37.45), 'stone', L(12, 5), STONE_)
    def low(t):                                                                    # ground floor
        if FAR: face(t, 0, 0, VL, FOOT, 25.25, tint=STONE_); return
        pane(t, rect(VL / 2, VL, FOOT, 25.25), [dome(c, w, vwalk(c), zs, r) for c, w, zs, r in VA], 0, 'plain', STONE_); wear(t, STONE_, WORNL, .6); grooves(t, 0, 0, VL, np.arange(20.5, 24.9, .47), [(c - w / 2 - .3, c + w / 2 + .3, FOOT, zs + .2) for c, w, zs, r in VA] + [(c - w * .36, c + w * .36, zs, zs + r + .3) for c, w, zs, r in VA], STONE_, .016, 1.25, .5)
    bay(m, low); g = [tuple(spot('v', q)) for q in LINE['v'][1]]; plate(m, [W_, (-12.04, -2.81), *g], 25.27, 'matt', (.33, .31, .27)); moulding(m, g, [(0, 24.86), (.05, 24.88), (.05, 25.0), (.18, 25.1), (.18, 25.22), (.0, 25.29)] if not FAR else [(0, 24.86), (.18, 25.1), (0, 25.29)], tint=mul(STONE_, .92), caps=False)
    bay(m, lambda t: balustrade(t, .05, V(4.45), .02, 25.27, 26.18, [.25, (V(4.45) + .3) / 2, V(4.45) - .2], .4, .24, STONE_))
def shops(m):
    """Arches with black hoods, lit rooms, the wooden door on the right."""
    r = np.random.default_rng(173); CL = ((.035, .04, .06), (.42, .36, .27), (.09, .09, .10), (.55, .54, .50), (.12, .10, .085))
    def room(t, c, w, z0, z1, deep, kind):
        a, b, o, d = c - w / 2 - .02, c + w / 2 + .02, -.30, -.30 - deep; up, lo = (.85, .75, .60), (.55, .46, .34); t.add([(d, a, z0), (d, b, z0), (d, b, z1), (d, a, z1)], [[0, 1, 2, 3]], 'paint', tint=[lo, lo, up, up]); [on(t, p, q, lambda x, n: x.add([(0, 0, z0), (0, n, z0), (0, n, z1), (0, 0, z1)], [[0, 1, 2, 3]], 'paint', tint=[mul(lo, .8)] * 2 + [mul(up, .8)] * 2)) for p, q in (((o, a), (d, a)), ((d, b), (o, b)))]
        p = [(d, a), (o, a), (o, b), (d, b)]; plate(t, p, z0, 'paint', (.25, .20, .15)); plate(t, p, z1, 'paint', (.55, .52, .47), down=True); [plate(t, [(e - .045, a + .15), (e + .045, a + .15), (e + .045, b - .15), (e - .045, b - .15)], z1 - .012, 'bulb', down=True) for e in ((d + .3, -.55) if deep > 1.2 else (d + .3,))]
        for z in (.75, 1.25, 1.75): bar(t, d + .02, d + .32, a + .14, b - .14, z0 + z - .025, z0 + z, 'paint', (.10, .075, .055), True); [bar(t, d + .05, d + .28, y - .12, y + .12, z0 + z, z0 + z + r.uniform(.05, .20), 'matt', CL[int(r.integers(5))], True) for y in np.arange(a + .33, b - .25, .34)]
        for y in ((c - .45, c + .42) if kind == 'window' else (c - w * .34, c + w * .34)):                              # tailor's dummy without a head: jacket, trousers
            k = CL[int(r.integers(5))]; q = -.85; z = z0 + (.18 if kind == 'window' else .0); lathe(t, [(.19, 0), (.19, .02), (.016, .03), (.016, .3)], (q, y, z), 'metal', 9, (.4, .4, .4)); [tube(t, [(q, y + s * .085, z + .06), (q, y + s * .09, z + .45), (q, y + s * .09, z + .86)], [.062, .072, .09], 'matt', 7, True, mul(k, .8)) for s in (-1, 1)]; v = len(t.v); lathe(t, [(.20, .74), (.195, .92), (.17, 1.05), (.20, 1.28), (.215, 1.40), (.13, 1.50), (.05, 1.54), (.045, 1.60), (.001, 1.62)], (q, y, z), 'matt', 12, k); t.v[v:] = [(q + (u - q) * .62, s, h) for u, s, h in t.v[v:]]; [tube(t, [(q, y + s * .19, z + 1.40), (q + .02, y + s * .26, z + 1.12), (q + .10, y + s * .235, z + .86)], [.06, .05, .037], 'matt', 6, True, k) for s in (-1, 1)]; bar(t, q + .118, q + .124, y - .035, y + .035, z + 1.05, z + 1.46, 'matt', (.60, .60, .58))
        if kind == 'window': bar(t, d + .02, -.32, a + .03, b - .03, z0, z0 + .16, 'paint', (.05, .045, .04), True)
        else: bar(t, d + .8, d + 1.35, c - .7, c + .7, z0, z0 + 1., 'paint', (.10, .07, .05), True)
    def one(t, c, w, zs, rise, foot, kind):
        q = dome(c, w, foot, zs, rise); n = L(12, 4); arc = lambda k: [(c + (w / 2 + k) * math.cos(a), zs + (rise + k) * math.sin(a)) for a in np.linspace(PI, 0, 2 * n + 1)]
        if FAR:
            pane(t, q, [], .02, 'paint', OAK if kind == 'door' else (.13, .105, .08)); kind == 'door' or pane(t, [(c + w / 2, zs - .35), *[p for p in arc(0)[::-1]], (c - w / 2, zs - .35)], [], .06, 'matt', BLACK); return
        hole(t, q, 0, -.30, foot=False, **S); i, o = arc(.0), arc(.24); k = len(i); t.add([(.0, *p) for p in o] + [(.05, *p) for p in o] + [(.05, *p) for p in i] + [(0, *p) for p in i], [[j * k + e, j * k + e + 1, (j + 1) * k + e + 1, (j + 1) * k + e][::-1] for j in range(3) for e in range(k - 1)], 'stone', tint=STONE_)
        [bar(t, 0, .05, *sorted((c + s * w / 2, c + s * (w / 2 + .24))), foot - .1, zs, **S) for s in (-1, 1)]; [bar(t, 0, .09, *sorted((c + s * (w / 2 - .0), c + s * (w / 2 + .28))), zs - .12, zs, **S) for s in (-1, 1)]; bar(t, -.4, .03, c - w / 2, c + w / 2, FOOT + .5, foot + .02, tint=mul(STONE_, .75))
        if kind == 'door':
            pane(t, q, [], -.28, 'paint', OAK); bar(t, -.28, -.18, c - w / 2, c + w / 2, zs - .20, zs - .02, 'paint', mul(OAK, .8)); pane(t, [(c + w / 2 - .08, zs), *[(c + (w / 2 - .08) * math.cos(a), zs + (rise - .08) * math.sin(a)) for a in np.linspace(0.02, PI - .02, 15)], (c - w / 2 + .08, zs)], [], -.27, 'paint', (.02, .016, .014)); [tube(t, [(-.25, c, zs), (-.25, c + (w / 2 - .1) * math.cos(a), zs + (rise - .1) * math.sin(a))], .014, 'paint', 4, tint=BLACK) for a in np.linspace(.4, PI - .4, 6)]
            bar(t, -.28, -.21, c - .03, c + .03, foot, zs - .2, 'paint', mul(OAK, 1.2)); h = zs - .25 - foot; [__import__('kit').panel(t, -.28, *sorted((c + s * .09, c + s * (w / 2 - .09))), foot + h * a, foot + h * b, .05, 'paint', mul(OAK, 1.1)) for s in (-1, 1) for a, b in ((.03, .28), (.32, .68), (.72, .97))]; ball(t, (-.18, c + .10, foot + 1.1), (.035,) * 3, 'metal', 8, 6, BRASS); return
        border(t, rect(c, w, foot, zs), -.30, .05, .07, BLACK); room(t, c, w, foot, zs - .02, 2.6 if kind == 'way' else 1.15, kind)
        if kind == 'way': [bar(t, -.30, -.24, c + s * .75 - .03, c + s * .75 + .03, foot, zs - .3, 'paint', BLACK, True) for s in (-1, 1)]
        G = [[(x, *p) for p in [(c + (w / 2 - .01) * math.cos(a) * g, zs + (rise - .01) * math.sin(a) * g) for a in np.linspace(PI, 0, 17)]] for g, x in ((1, -.02), (.985, .14), (.93, .30), (.80, .46), (.62, .56))]; low = [(.56, c + (w / 2 - .01) * math.cos(a) * 1., zs - .02 - .0) for a in np.linspace(PI, 0, 17)]      # hood: ribs of a quarter dome over the arch
        R = [[(.62 * math.sin(b), c + (w / 2 - .01) * math.cos(a), zs - .05 + (rise + .03) * math.sin(a) * math.cos(b)) for a in np.linspace(PI, 0, 17)] for b in np.linspace(0, PI / 2, 7)]; j_ = len(R[0]); t.add([p for l in R for p in l], [[u * j_ + e, (u + 1) * j_ + e, (u + 1) * j_ + e + 1, u * j_ + e + 1] for u in range(6) for e in range(j_ - 1)], 'matt', True, BLACK)
        on(t, (0, c - w / 2 + .01), (.62, c - w / 2 + .01), lambda x, n: bar(x, -.01, .0, 0, n, zs - .33, zs - .04, 'matt', BLACK, True)); on(t, (.62, c + w / 2 - .01), (0, c + w / 2 - .01), lambda x, n: bar(x, -.01, 0, 0, n, zs - .33, zs - .04, 'matt', BLACK, True)); bar(t, .61, .62, c - w / 2 + .01, c + w / 2 - .01, zs - .33, zs - .04, 'matt', BLACK, True)
    for i, (c, w, zs, rise) in enumerate(ARCH): one(m, c, w, zs, rise, walk(c), 'door' if i == 4 else 'way' if i == 2 else 'window')
    bay(m, lambda t: [one(t, c, w, zs, rise, vwalk(c), 'window') for c, w, zs, rise in VA])
    if FAR: return
    for e in (-1, 1):                                                              # flat pillars and panels beside the entrance
        for y, w in ((1.72, .26), (2.42, .74), ): bar(m, 0, .09, M_ + e * y - w / 2, M_ + e * y + w / 2, 19.6, 24.12, b=.01, **S); bar(m, 0, .15, M_ + e * y - w / 2 - .04, M_ + e * y + w / 2 + .04, 24.0, 24.14, b=.01, **S); bar(m, 0, .15, M_ + e * y - w / 2 - .04, M_ + e * y + w / 2 + .04, 19.6, 20.75, **S)
        border(m, rect(M_ + e * 2.42, .46, 21.1, 23.7), .09, .05, .03, STONE_, 'stone')
    bar(m, 0, .19, M_ - 2.82, M_ + 2.82, 24.14, 24.36, b=.015, **S); console(m, M_, .30, 23.80, 24.30, .05, .20, STONE_)
def pipes(m):
    if FAR: return
    for y in (.06, E - .10): z = pav(y) - .05; tube(m, [(.10, y, z), (.10, y, 24.7), (.24, y, 24.95), (.24, y, 25.3), (.10, y, 25.5), (.10, y, 32.3), (.26, y, 32.6), (.26, y, 33.), (.10, y, 33.2), (.10, y, 36.2), (.22, y, 36.4), (.22, y, 36.8), (.10, y, 37.), (.10, y, 39.4)], .05, 'paint', 7, tint=(.13, .14, .15)); lathe(m, [(.05, 0), (.11, .16), (.11, .34)], (.10, y, 39.4), 'paint', 8, (.13, .14, .15))
    for y in PIL: bar(m, .07, .22, y - .09, y + .09, 29.2, 29.62, 'paint', (.38, .39, .40), b=.01)      # flood lamps on the pilasters
def rails(m):
    """All ironwork of the balconies."""
    if FAR:
        def far(t, a, b, z, h, o): face(t, o, a, b, z, z + h, 'paint', (.21, .205, .19))
    else:
        def far(t, a, b, z, h, o): railing(t, [(0, a), (o, a), (o, b), (0, b)], z, h, 0)
    def belly(t, c, w, z, h, o):
        """Rail that swells out towards its foot."""
        if FAR: far(t, c - w / 2, c + w / 2, z, h, o); return
        p = np.array([(.02, c - w / 2), (o * .55, c - w / 2), (o * .9, c - w / 2 + .06), (o, c - w / 2 + .20), (o, c - .3), (o, c + .3), (o, c + w / 2 - .20), (o * .9, c + w / 2 - .06), (o * .55, c + w / 2), (.02, c + w / 2)]); d = np.diff(p, axis=0); s = np.r_[0, np.cumsum(np.hypot(*d.T))]; d /= np.hypot(*d.T)[:, None]; e = np.c_[d[:, 1], -d[:, 0]]; q = np.array([e[0]] + [(a + b) / np.linalg.norm(a + b) for a, b in zip(e, e[1:])] + [e[-1]]); q[0] = q[-1] = 0
        f = [(0, 0), (.09, .10), (.13, .25), (.10, .42), (.03, .62), (0, .80), (.01, 1.)]; n = len(p); t.add([(*(a + b * r), z + h * k) for r, k in f for a, b in zip(p, q)], [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(f) - 1) for j in range(n - 1)], 'lace', True, ONE, [(a / 1.8, .504 + k * .492) for _, k in f for a in s])
        tube(t, [(*a, z + h + .012) for a in p], .021, 'paint', 6, tint=IRON); tube(t, [(*(a + b * .0), z + .015) for a, b in zip(p, q)], .016, 'paint', 4, tint=IRON); [tube(t, [(*(p[j] + q[j] * r), z + h * k) for r, k in f], .013, 'paint', 4, tint=IRON) for j in (1, 3, 6, 8)]
    for j, z in enumerate((25.22, 29.12)): [belly(m, c, 2.0, z, .95, .55) for c in ((*C5, M_) if j else C5)]
    belly(m, M_, 2.40, 40.48, .92, .68)
    for a, b in ((.86, 5.51), (6.66, 11.96), (13.11, 17.81)): far(m, a, b, 32.99, .95, .58)
    far(m, .5, 18.15, 36.79, .97, .58); FAR or [railing(m, [(.02, c - .57), (.02, c + .57)], SILL2 + .02, .34, 1) for c in (C3[0], C3[2])]
    def f(t, n):
        for z, a, b in ((28.95, 6.6, 14.2), (32.80, 6.6, 14.2), (36.62, .8, 14.2)): far(t, X(b), X(a), z + .12, .95, .78)
        FAR or railing(t, [(.30, .1), (.30, n - .1)], 40.5, .9, 0)
    side(m, f)
    if not FAR: q = [tuple(spot('v', t, -.05)) for t in [V(3.9), *[u for u in LINE['v'][1] if V(3.85) < u < VL - .05], VL]]; railing(m, q, 36.40, .92, 0); railing(m, [(P2[0], P2[1] - .1), (P1[0] + .1, P1[1] + .25)], 36.40, .92, 0); [bay(m, lambda t: [railing(t, [(.03, V(c + .73)), (.03, V(c - .73))], z, .88, 0) for c in (2.85, 1.14)]) for z in (29.14, 32.92)]
def decks(m):
    def f(t, n):
        for z, a, b in ((28.95, 6.6, 14.2), (32.80, 6.6, 14.2), (36.62, .8, 14.2)):
            bar(t, 0, .82, X(b), X(a), z, z + .12, tint=mul(STONE_, .8)); FAR or [tube(t, [(.03, X(c), z - .62), (.10, X(c), z - .36), (.32, X(c), z - .14), (.70, X(c), z - .03)], .022, 'paint', 5, tint=IRON) for c in np.arange(a + .3, b, 1.7)]
    side(m, f)
def stains(m):
    for z, h in ((24.9, .7), (32.5, .5), (36.38, .6), (39.48, .7)): runs(m, .009, 0, E, z, h)
    runs(m, .445, 0, E, 40.44, .16); [runs(m, .010, a, b, 24.98, 1.1) for a, b in ((2.8, 3.5), (6., 6.4), (12.3, 12.9), (15.1, 15.8))]
    for c in CS: [runs(m, .012, c + e * .80 - .15, c + e * .80 + .15, z, 1.) for z in (28.6, 32.4) for e in (-1, 1)]
    def f(t, n): [runs(t, .011, 0, n, z, 1.1) for z in (39.48, 36.38, 32.5)]
    side(m, f); bay(m, lambda t: (runs(t, .012, 0, VL, 24.84, .9), runs(t, .012, V(4.4), VL, 35.68, .22), runs(t, .105, V(4.4), VL, 28.40, .2)))
def sign(m): FAR or bar(m, .70, .74, M_ - 3.52, M_ + 3.62, 36.02, 36.56, 'paint', (.035, .037, .045), True); FAR or bar(m, .0, .05, ARCH[4][0] - .86, ARCH[4][0] + .86, 23.36, 23.58, 'matt', BLACK, True)
def boss(m):
    [lettering(m, 'BOSS', c, zs - .28, .66, .626, 'Arial Bold.ttf', (.80, .80, .78), 1.05) for c, w, zs, r in ARCH[:4]]; FAR or bay(m, lambda t: [lettering(t, 'BOSS', c, zs - .28, .60, .626, 'Arial Bold.ttf', (.80, .80, .78), 1.05) for c, w, zs, r in VA])
def school(m): lettering(m, 'CAMBRIDGE SCHOOL', M_ + .05, 36.10, 6.9, .748, 'Arial Bold.ttf', (.13, .19, .52), 1.1); lettering(m, 'CAMBRIDGE SCHOOL', ARCH[4][0], 23.415, 1.42, .058, 'Arial Bold.ttf', (.78, .78, .76), 1.05)

def even(f):
    """The clean stone of this house: the plaster picture in place of the stone one, which is too cloudy for it."""
    def g(m): t = Mesh(); f(t); t.m = ['plain' if a == 'stone' else a for a in t.m]; m.join(t)
    g.__name__ = f.__name__; return g
PARTS = dict(wall=[walls], windows=[windows], ledges=[ledges, decks], roof=[roof], bay=[glassbay], shops=[shops], pipes=[pipes, sign], rails=[rails], runs=[stains]); PARTS = {k: [even(f) for f in v] for k, v in PARTS.items()}; FARPARTS = dict(far=[walls, windows, ledges, decks, roof, glassbay, shops, rails]); BRANDS = dict(boss=[boss], cambridge=[school])
CAMS = dict(front=((36., 8., 21.8), (0, 8., 32.5), 24), corner=((15., -17., 21.4), (-3., 2., 30.5), 22), close=((8.5, 1.5, 21.6), (0, 5.8, 24.2), 22), roofs=((55., -30., 55.), (-6., 8., 34.), 32))
PHOTOS = dict(photo=(47.5383, -2.0172, 22.1458, .4865, .1745, -.0179, 1416.57, 1618, 1077)); BLOCKS = [(-22, -.05, E + .03, E + 40, 18, 46.8, (.58, .55, .44)), (-18., -6., -20., -8., 18, 25., (.55, .52, .45))]
EYES = ((3., 3., 21.8), (3., 14., 22.2), (8., 9., 22.), (14., -8., 21.6), (3., -6., 21.6), (36., 8., 22.), (60., -40., 50.), (50., 25., 26.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(-5., 18.6, 20.9, 46.))
