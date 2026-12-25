# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Three old port warehouses at Cais do Gás, beside the ferry terminal (OSM w285337618, 619, 622): brick between dark timbers, low gables with a raised middle, today small places to eat. Photo c22 (May 2025), heights scaled by the people in it.
Guessed: the river side (same gable, plain) and the long sides. Trade words only, no real names. Fronts are drawn as (o out, y right, h up)."""
import math
import numpy as np
from base import *
from base import K
Z0 = FLOOR = -7.35
H = [((-698.45, -750.65), (-709.01, -747.77), (-711.49, -773.83), (-700.71, -774.78)), ((-709.01, -747.77), (-720.27, -745.36), (-723.04, -773.14), (-711.49, -773.83)), ((-720.27, -745.36), (-730.11, -742.52), (-733.31, -772.30), (-723.04, -773.14))]      # street side left to right as seen from the street, then the river side
FLOOR_AT = [(-760, -790), (-670, -790), (-670, -710), (-760, -710)]
WALLS = [(*b, *a, Z0 - .5, Z0 + 5.) for a, b in ((H[0][1], H[0][0]), (H[1][1], H[1][0]), (H[2][1], H[2][0]), (H[2][2], H[2][1]), (H[2][3], H[2][2]), (H[1][3], H[1][2]), (H[0][3], H[0][2]), (H[0][0], H[0][3]))]
EAVE, RIDGE, MON0, MON1, MW = 4.0, 6.7, 6.95, 7.75, 1.45                      # eave, where the two slopes would meet, eave and ridge of the raised middle, half its width
BEAM, DOOR, STEEL = (.050, .036, .028), (.075, .032, .024), (.20, .21, .22); BRICKS = ((1.35, 1.05, .85), (1.2, .92, .78), (1.45, 1.0, .80))
rect = lambda y0, y1, z0, z1: [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
slope = lambda y, w: EAVE + (RIDGE - EAVE) * (1 - abs(y - w / 2) / (w / 2))
FRONTS = [('shop:PETISCOS:c8961c', 'grille', 'door', 'glass'), ('grille', 'door', 'door', 'brick'), ('brick', 'vent', 'cafe:CAFÉ DO RIO:14161a', 'window')]
def beam(m, o, a, b, k=.10, out_=.06):
    """Timber along the wall from a to b, both (y, h)."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / math.dist(a, b); n = np.array((-d[1], d[0])) * k; prism(m, K_ccw([a - n, b - n, b + n, a + n]), o, o + out_, 'paint', tint=BEAM)
def K_ccw(p): p = [tuple(q) for q in p]; return p if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p[::-1]
def bay(m, kind, a, b, seed):
    """What stands in one bay between two posts, from the pavement to the rail at 3.2 m."""
    c, w = (a + b) / 2, b - a - .24; k, *more = kind.split(':'); r = np.random.default_rng(seed)
    if k == 'door':
        box(m, 0, .05, a + .12, b - .12, .02, 3.1, 'paint', tint=DOOR)
        if not FAR: [box(m, .05, .058, y, y + .015, .05, 3.08, 'paint', tint=(.02, .012, .01)) for y in np.arange(a + .3, b - .2, .22)]; box(m, .05, .07, c - .015, c + .015, .05, 3.08, 'paint', tint=(.012, .01, .01)); box(m, .05, .12, c + .08, c + .12, 1.0, 1.35, 'metal')
    elif k == 'grille':
        m.add([(.02, *q) for q in rect(c - .8, c + .8, .95, 2.75)], [[0, 1, 2, 3]], 'glass'); [box(m, 0, .07, *q, 'paint', tint=BEAM) for q in ((c - .9, c - .8, .85, 2.85), (c + .8, c + .9, .85, 2.85), (c - .8, c + .8, .85, .95), (c - .8, c + .8, 2.75, 2.85))]
        if not FAR: [box(m, .05, .075, c + y - .012, c + y + .012, .95, 2.75, 'iron') for y in np.arange(-.7, .75, .14)]; [box(m, .05, .08, c - .8, c + .8, z, z + .03, 'iron') for z in (1.3, 1.85, 2.4)]
    elif k in ('shop', 'cafe'):
        word, colour = more; col = tuple((int(colour[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)); d = -.9
        for q, t in (([(0, c - w / 2, .05), (0, c - w / 2, 2.6), (d, c - w / 2, 2.6), (d, c - w / 2, .05)], .5), ([(0, c + w / 2, 2.6), (0, c + w / 2, .05), (d, c + w / 2, .05), (d, c + w / 2, 2.6)], .5), ([(0, c - w / 2, .05), (d, c - w / 2, .05), (d, c + w / 2, .05), (0, c + w / 2, .05)], .3), ([(0, c - w / 2, 2.6), (0, c + w / 2, 2.6), (d, c + w / 2, 2.6), (d, c - w / 2, 2.6)], .4)): m.add(q, [[0, 1, 2, 3]], 'paint', tint=(.5 * t, .42 * t, .33 * t))
        m.add([(d, *q) for q in rect(c - w / 2, c + w / 2, .05, 2.6)], [[0, 1, 2, 3]], 'paint', tint=(.20, .13, .08)); box(m, d + .3, d + .62, c - w / 2 + .1, c + w / 2 - .75, .05, 1.08, 'paint', tint=(.12, .06, .035)); box(m, d + .26, d + .68, c - w / 2 + .05, c + w / 2 - .7, 1.08, 1.13, 'paint', tint=(.45, .43, .40))
        if not FAR:
            for z in (1.55, 1.95, 2.3): box(m, d, d + .2, c - w / 2 + .15, c + w / 2 - .15, z, z + .03, 'paint', tint=(.25, .15, .09)); [lathe(m, [(.035, 0), (.035, .17), (.012, .22), (.012, .28)], (d + .1, y, z + .03), 'gloss', 6, [(.03, .10, .04), (.20, .09, .02), (.32, .30, .24), (.25, .02, .02)][r.integers(4)]) for y in np.arange(c - w / 2 + .25, c + w / 2 - .2, .13)]
        box(m, .02, .10, a + .1, b - .1, 2.62, 3.14, 'paint', tint=col); FAR or K.text(m, word, c, 2.76, min(.24, 1.5 * w / len(word) * .9), .104, 'paint', 'Georgia Bold.ttf', tint=(.85, .83, .78))
        if k == 'shop':
            v = [(.08, a + .1, 2.62), (.08, b - .1, 2.62), (1.15, b - .1, 2.12), (1.15, a + .1, 2.12), (1.15, b - .1, 1.92), (1.15, a + .1, 1.92)]; m.add(v, [[0, 3, 2, 1], [3, 5, 4, 2], [0, 1, 2, 3], [3, 2, 4, 5]], 'paint', tint=col)
    elif k in ('window', 'glass'):
        q = rect(c - .55, c + .55, 1.0, 2.6) if k == 'window' else rect(c - w / 2, c + w / 2, .1, 3.1); m.add([(.02, *p) for p in q], [[0, 1, 2, 3]], 'glass'); y0, y1, z0, z1 = q[0][0], q[1][0], q[0][1], q[2][1]; [box(m, 0, .06, *p, 'paint', tint=STEEL) for p in ((y0, y0 + .06, z0, z1), (y1 - .06, y1, z0, z1), (y0, y1, z0, z0 + .07), (y0, y1, z1 - .06, z1), (c - .03, c + .03, z0, z1))]
    elif k == 'vent' and not FAR: box(m, 0, .02, c - .55, c + .35, 2.35, 2.75, 'dark'); [box(m, .02, .035, c - .53, c + .33, z, z + .02, 'iron') for z in np.arange(2.38, 2.74, .06)]; box(m, 0, .05, c - .8, c - .1, .25, 1.0, 'paint', tint=(.52, .54, .55)); box(m, 0, .05, c, c + .55, .25, 1.1, 'paint', tint=(.50, .52, .53))
def gable(kinds, seed, plain=False):
    def f(m, w):
        c = w / 2; t = BRICKS[seed]; out_ = [(0, -.4), (w, -.4), (w, EAVE), (c + MW, slope(c + MW, w)), (c - MW, slope(c - MW, w)), (0, EAVE)]; p = [w * i / 4 for i in range(5)]; H_ = [rect(a + .12, b - .12, .05, 2.6) for a, b, k in zip(p, p[1:], kinds) if k.startswith(('shop', 'cafe'))] if not plain else []
        pane(m, out_, H_, 0, 'brick', t); zc = slope(c + MW, w); pane(m, [(c - MW, zc), (c + MW, zc), (c + MW, MON0), (c, MON1), (c - MW, MON0)], [], -.02, 'paint', (.035, .028, .023))
        if not FAR:      # upright slats of the raised middle, a small window under it
            [box(m, -.02, .02, y, y + .03, zc, MON0 + (MON1 - MON0) * (1 - abs(y - c) / MW), 'paint', tint=BEAM) for y in np.arange(c - MW + .1, c + MW - .05, .13)]
            for y in (c + .32, c + 1.02): m.add([(.02, *q) for q in rect(y - .28, y + .28, 4.45, 5.25)], [[0, 1, 2, 3]], 'glass'); [box(m, 0, .06, *q, 'paint', tint=STEEL) for q in ((y - .33, y - .27, 4.4, 5.3), (y + .27, y + .33, 4.4, 5.3), (y - .3, y + .3, 4.4, 4.46), (y - .3, y + .3, 5.24, 5.3))]
        for y in p: y = min(max(y, .09), w - .09); beam(m, 0, (y, -.4), (y, slope(y, w) - .05 if abs(y - c) > .1 else MON1 - .15), .09)
        beam(m, 0, (0, 3.2), (w, 3.2)); a = (4.3 - EAVE) / (RIDGE - EAVE) * c; beam(m, 0, (a, 4.3), (w - a, 4.3), .08); beam(m, 0, (0, EAVE - .1), (c, RIDGE - .1), .11); beam(m, 0, (c, RIDGE - .1), (w, EAVE - .1), .11); beam(m, 0, (c - MW, zc), (c - MW, MON0)); beam(m, 0, (c + MW, zc), (c + MW, MON0))
        [bay(m, 'brick' if plain and i != 1 else 'door' if plain else k, a_, b_, seed * 10 + i) for i, (a_, b_, k) in enumerate(zip(p, p[1:], kinds))]
        if not plain and not FAR: tube(m, [(.10, .1, .1), (.10, .1, EAVE)], .05, 'paint', 7, tint=(.45, .46, .46))
    return f
def on(a, b, f):
    def g(m): s = Mesh(); f(s, math.dist(a, b)); s.v = [(o, y, z + Z0) for o, y, z in s.v]; stand(m, s, a, b)
    return g
def roof(h):
    """Tiled slopes with dark verges over both gables, raised middle with slats along its sides."""
    A, B, C_, D_ = (np.array(p) for p in h)
    def g(m):
        u = (B - A) / math.dist(A, B); v = ((C_ + D_) / 2 - (A + B) / 2); l = math.hypot(*v); v /= l; w = math.dist(A, B); at = lambda y, x, z: (*(A + u * y + v * x + (D_ - A - v * l) * 0), Z0 + z); c = w / 2; x0, x1 = -.65, l + .5; zc = slope(c + MW, w)
        for s in (-1, 1):
            e = c + s * (c + .05); f = c + s * MW; ze = EAVE + .06; k = [at(e, x0, ze), at(e, x1, ze), at(f, x1, zc + .1), at(f, x0, zc + .1)]; m.add(k if s < 0 else k[::-1], [[0, 1, 2, 3][::-1]], 'tile', tint=(.72, .58, .50)); m.add([(x, y, z - .12) for x, y, z in k], [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], 'paint', tint=BEAM)
            q = [at(f, x0 + .1, zc), at(f, x1 - .1, zc), at(f, x1 - .1, MON0), at(f, x0 + .1, MON0)]; m.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=(.035, .028, .023))
            g_ = c + s * (MW + .35); zz = MON0 - .16; k = [at(g_, x0 - .1, zz), at(g_, x1 + .1, zz), at(c, x1 + .1, MON1 + .08), at(c, x0 - .1, MON1 + .08)]; m.add(k if s < 0 else k[::-1], [[0, 1, 2, 3][::-1]], 'tile', tint=(.72, .58, .50)); m.add([(x, y, z - .10) for x, y, z in k], [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], 'paint', tint=BEAM)
            for x in (x0, x1):      # verge boards
                for a, b, za, zb, xx in ((e, f, ze, zc + .1, x), (g_, c, zz, MON1 + .08, x + (-.1 if x == x0 else .1))):
                    r = [at(a, xx, za - .22), at(b, xx, zb - .22), at(b, xx, zb + .05), at(a, xx, za + .05)]; m.add(r, [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=BEAM)
            r = [at(e, x0, ze - .14), at(e, x1, ze - .14), at(e, x1, ze + .02), at(e, x0, ze + .02)]; m.add(r, [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=(.33, .33, .32))
            if not FAR: [K.tube(m, [at(c + s * k_, 0, slope(c + k_, w) - .35), at(c + s * k_, x0 + .1, slope(c + k_, w) - .06)], .05, 'paint', 4, tint=BEAM) for k_ in (2.4, 4.2)]
    return g
def long_(m, w):
    """Long side: brick with posts, a few small windows."""
    m.add([(0, *q) for q in rect(0, w, -.4, EAVE)], [[0, 1, 2, 3]], 'brick', tint=BRICKS[1]); n = 8
    for i in range(n + 1): y = min(max(w * i / n, .1), w - .1); beam(m, 0, (y, -.4), (y, EAVE), .09)
    beam(m, 0, (0, 3.2), (w, 3.2)); beam(m, 0, (0, EAVE - .1), (w, EAVE - .1)); [bay(m, 'grille' if i % 3 == 1 else 'window' if i % 3 == 2 else 'brick', w * i / n, w * (i + 1) / n, i) for i in range(n)]
def chimney(m): lathe(m, [(.16, 0), (.16, .9), (.30, 1.0), (.30, 1.35), (.2, 1.4), (0, 1.42)], (*((np.array(H[1][1]) * .97 + np.array(H[1][2]) * .03)), Z0 + EAVE - .1), 'metal', L(12, 6))
def pieces(b):
    for i, h in enumerate(H): b.piece(f'ware_front_{i}', on(h[0], h[1], gable(FRONTS[i], i))); b.piece(f'ware_back_{i}', on(h[2], h[3], gable(('brick',) * 4, i, True))); b.piece(f'ware_roof_{i}', roof(h), cell=3.)
    b.piece('ware_sides', on(H[2][1], H[2][2], long_), on(H[0][3], H[0][0], long_), chimney)
