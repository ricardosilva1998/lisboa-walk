# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palace beside the market: Instituto Central da Assistência Nacional aos Tuberculosos, 1906, today a government office (OSM w96358435, which was a plain pink house in the simple city).
Photos cache/h/iacnt-6 to 16; measures from iacnt-12, scaled by the 17.3 m of its short front. Guessed: the north end and the number of side windows behind the trees.
A front is drawn as (o out of the wall, y to the right, h up from the pavement). Not built: garden wall and green gate on its west side."""
import math
import numpy as np
from base import *
from base import K
Z0 = FLOOR = -6.68
C = [(-716.09, -599.16), (-699.76, -604.87), (-687.41, -569.65), (-703.80, -564.01)]                    # the house on its left: south-west corner first
FLOOR_AT = [(-740, -630), (-670, -630), (-670, -545), (-740, -545)]
WALLS = [(*b, *a, Z0 - .5, Z0 + 7.) for a, b in zip(C, C[1:] + C[:1])]
STONE, PALE, LOW, GROOVE, CREAM, SLATE, WOOD = (1.12, 1.07, .98), (1.16, 1.11, 1.02), (.98, .94, .87), (.42, .39, .35), (.90, .83, .70), (.62, .66, .74), (.115, .055, .030)
R, W, LONG = 1.6, math.dist(C[0], C[1]), math.dist(C[1], C[2]); BELT, SILL, CORN, EAVE, TOP = 6.4, 7.9, 13.3, 14.3, 17.
rect = lambda y0, y1, z0, z1: [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
def path(d=0., r=R, n=None):
    """Plan line round the house, d further out; the two corners to the avenue are round."""
    p = [np.array(c) for c in C]; o = []
    for i in range(4):
        a, b, c = p[i - 1], p[i], p[(i + 1) % 4]; u, v = (a - b) / math.dist(a, b), (c - b) / math.dist(b, c)
        if i < 2 and r: m = b + (u + v) * r; k = n or L(9, 4); w = [math.atan2(*(-q)[::-1]) for q in (v, u)]; o += [tuple(m + (r + d) * np.array((math.cos(t), math.sin(t)))) for t in np.linspace(w[0], w[0] + ((w[1] - w[0] + math.pi) % math.tau - math.pi), k)]
        else: o.append(tuple(b - (u + v) * d))
    return o
def grooves(m, y0, y1, z0, z1, o=.004):
    if not FAR: [m.add([(o, *q) for q in rect(y0, y1, z, z + .028)], [[0, 1, 2, 3]], 'stone', tint=GROOVE) for z in np.arange(z0, z1, .46)]
def window(m, y, z0, z1, w=.95, shut=True, d=-.30):
    """One tall window in its hole: reveal, white frame, glass or a white roller blind."""
    a, b = y - w / 2, y + w / 2
    if FAR: m.add([(.01, *q) for q in rect(a, b, z0, z1)], [[0, 1, 2, 3]], 'paint' if shut else 'glass', tint=(.74, .74, .71)); return
    for q in (((0, a, z0), (0, a, z1), (d, a, z1), (d, a, z0)), ((0, b, z1), (0, b, z0), (d, b, z0), (d, b, z1)), ((0, a, z1), (0, b, z1), (d, b, z1), (d, a, z1)), ((0, b, z0), (0, a, z0), (d, a, z0), (d, b, z0))): m.add(q, [[0, 1, 2, 3]], 'stone', tint=LOW)
    if shut:
        m.add([(d + .1, *q) for q in rect(a, b, z0, z1 - .22)], [[0, 1, 2, 3]], 'paint', tint=(.80, .80, .77)); box(m, d + .06, d + .16, a, b, z1 - .24, z1, 'paint', tint=(.62, .60, .56))
        if not FAR: [m.add([(d + .103, *q) for q in rect(a, b, z, z + .014)], [[0, 1, 2, 3]], 'paint', tint=(.50, .50, .48)) for z in np.arange(z0 + .1, z1 - .25, .20)]
    else:
        m.add([(d, *q) for q in rect(a, b, z0, z1)], [[0, 1, 2, 3]], 'glass')
        if not FAR: [box(m, d, d + .06, *q, 'paint', tint=(.78, .78, .75)) for q in ((a, a + .07, z0, z1), (b - .07, b, z0, z1), (y - .04, y + .04, z0, z1), (a, b, z0, z0 + .09), (a, b, z1 - .07, z1), (a, b, z1 - .85, z1 - .78))]
def dressed(m, y, ws, z0, z1, hood=True):
    """Surround of one window or a pair: jambs, sill on two blocks, lintel and a moulded hood."""
    a, b = y - ws / 2, y + ws / 2
    if FAR: hood and box(m, 0, .25, a - .42, b + .42, z1 + .28, z1 + .52, 'stone', tint=PALE); return
    for c in (a - .11, b + .11): box(m, 0, .07, c - .11, c + .11, z0, z1 + .1, 'stone', tint=PALE)
    box(m, 0, .07, a - .22, b + .22, z1, z1 + .28, 'stone', tint=PALE); box(m, 0, .17, a - .32, b + .32, z0 - .15, z0, 'stone', tint=PALE)
    if hood: box(m, 0, .16, a - .32, b + .32, z1 + .28, z1 + .40, 'stone', tint=PALE); box(m, 0, .30, a - .42, b + .42, z1 + .40, z1 + .52, 'stone', b=.03, tint=PALE)
    if not FAR: [box(m, 0, .14, c - .09, c + .09, z0 - .36, z0 - .15, 'stone', tint=STONE) for c in (a, b)]
def pilaster(m, y, w=.42):
    """Shallow strip on the upper floor with a hanging garland and two scrolled blocks under the cornice."""
    if FAR: return
    box(m, 0, .10, y - w / 2, y + w / 2, BELT + .3, 12.6, 'stone', tint=PALE); box(m, 0, .16, y - w / 2 - .06, y + w / 2 + .06, 11.35, 11.6, 'stone', tint=PALE)
    for q in (-.17, .17): box(m, 0, .34, y + q - .11, y + q + .11, 12.95, CORN + .02, 'stone', b=.05, tint=PALE); box(m, 0, .22, y + q - .11, y + q + .11, 12.55, 12.95, 'stone', tint=PALE)
    if not FAR: [K.ball(m, (.12, y + .05 * math.sin(i * 2.1), 11.15 - .19 * i), .13 - .008 * i, 'stone', 5, 3, tint=STONE) for i in range(8)]
def shut(i): return i * 7 % 5 != 1
def side(l, axes, r0=0., r1=0., seed=0):
    """A long or back front: plain windows on both floors. r0, r1: rounded ends."""
    def f(m):
        H = [rect(y - .475, y + .475, *z) for y in axes for z in ((2.3, 4.95), (SILL, 10.8))]; E = (lambda h: [] if FAR else h); pane(m, rect(r0, l - r1, 0, BELT), E(H[::2]), 0, 'stone', STONE); pane(m, rect(r0, l - r1, BELT, EAVE), E(H[1::2]), 0, 'plaster', CREAM)
        for i, y in enumerate(axes): [(window(m, y, *z, shut=shut(i + j + seed)), dressed(m, y, .95, *z)) for j, z in enumerate(((2.3, 4.95), (SILL, 10.8)))]
        e = [r0, *[v for y in axes for v in (y - .75, y + .75)], l - r1]; [grooves(m, a, b, 1.2, BELT - .1) for a, b in zip(e[::2], e[1::2]) if b - a > .1]
        for y in ([(a + b) / 2 for a, b in zip(axes, axes[1:])][1::3]) + [r0 + .35, l - r1 - .35]: pilaster(m, y)
        if not FAR: [tube(m, [(.10, y, .3), (.10, y, 12.9)], .055, 'paint', 7, tint=(.70, .64, .46)) for y in (axes[2] - 1.25, axes[-2] - 1.25) if len(axes) > 5]
    return f
def front(m):
    """The short front to the avenue: two pairs of windows, between them a tall arched recess with door, balcony and round-headed window, gable over it."""
    c = W / 2; g = 5.45; niche = [(c + 1.6, .5)] + arc(c - 1.6, c + 1.6, 9.9, 1.6, L(18, 8))[::-1] + [(c - 1.6, .5)]; pairs = [y for s in (-g, g) for y in (c + s - .62, c + s + .62)]
    H = [rect(y - .475, y + .475, *z) for y in pairs for z in ((2.3, 4.95), (SILL, 10.8))]; d = -.55
    pane(m, rect(R, W - R, 0, EAVE), [*([] if FAR else H), niche], 0, 'stone', STONE)
    for i, y in enumerate(pairs): [window(m, y, *z, shut=True) for z in ((2.3, 4.95), (SILL, 10.8))]
    for s in (-g, g): [dressed(m, c + s, 2.19, *z) for z in ((2.3, 4.95), (SILL, 10.8))]
    q = niche[::-1]; strip(m, [(0, *p) for p in q], [(d, *p) for p in q], 'stone', tint=LOW)
    door = rect(c - .95, c + .95, .5, 4.35); head = [(c + .98, 7.1)] + arc(c - .98, c + .98, 9.9, .98, L(14, 6))[::-1] + [(c - .98, 7.1)]; pane(m, niche, [door, head], d, 'stone', PALE)
    # window over the balcony
    pane(m, head, [], d - .22, 'glass'); h = head[::-1]; strip(m, [(d, *p) for p in h], [(d - .22, *p) for p in h], 'stone', tint=LOW)
    if not FAR:
        for y in (-.93, 0, .93): box(m, d - .22, d - .15, c + y - .045, c + y + .045, 7.1, 9.9 + (.95 if y == 0 else .15), 'paint', tint=(.8, .8, .77))
        box(m, d - .22, d - .15, c - .95, c + .95, 9.6, 9.72, 'paint', tint=(.8, .8, .77)); tube(m, [(d - .17, *p) for p in head[1:-1]], .05, 'paint', 6, tint=(.8, .8, .77))
    # brown double door with a pattern of raised panels
    for s in (-1, 1):
        a, b = sorted((c + s * .02, c + s * .95)); box(m, d - .25, d - .16, a, b, .5, 4.35, 'paint', tint=WOOD)
        if not FAR: [panel(m, d - .16, a + .12, b - .12, z0, z1, .05, 'paint', tuple(k * 1.25 for k in WOOD)) for z0, z1 in ((.72, 1.55), (1.72, 2.85), (3.0, 4.12))]
    m.add([(d, c - .95, .5), (d, c - .95, 4.35), (d - .25, c - .95, 4.35), (d - .25, c - .95, .5), (d, c + .95, 4.35), (d, c + .95, .5), (d - .25, c + .95, .5), (d - .25, c + .95, 4.35)], [[0, 1, 2, 3], [4, 5, 6, 7], [1, 4, 7, 2]], 'stone', tint=LOW); box(m, d, d + .10, c - 1.25, c + 1.25, 4.5, 5.75, 'stone', b=.03, tint=PALE)
    for i in range(3): box(m, d - .25, .95 - .32 * i, c - 1.9 + .1 * i, c + 1.9 - .1 * i, 0 if i == 0 else .167 * i, .167 * (i + 1), 'stone', b=.015, tint=(1.05, .92, .72))
    # moulding round the recess, keystone shield
    o = lambda k: [(c + (y - c) * (1.6 + k) / 1.6, z if z <= 9.9 else 9.9 + (z - 9.9) * (1.6 + k) / 1.6) for y, z in q]
    for k0, k1, t in ((.0, .22, .10), (.22, .55, .20)): a, b = o(k0), o(k1); strip(m, [(t, *p) for p in a], [(t, *p) for p in b], 'stone', tint=PALE); strip(m, [(t, *p) for p in b], [(0, *p) for p in b], 'stone', tint=STONE); strip(m, [(0, *p) for p in a], [(t, *p) for p in a], 'stone', tint=STONE)
    crest = [(0, -.75), (.34, -.52), (.46, -.1), (.42, .38), (.18, .50), (0, .44)]; crest = [(c + y, 12.3 + z) for y, z in crest + [(-y, z) for y, z in crest[-2:0:-1]]]; prism(m, crest, 0, .34, 'stone', b=.12, tint=PALE)
    if not FAR:      # shield with crown and rolled leaves
        for k in (-1, 1): tube(m, [(.20, c + k * (.50 + .16 * math.sin(t * 1.5) + .10 * t), 11.7 + .42 * t) for t in np.linspace(0, 3, 10)], [.05, .09, .12, .12, .10, .09, .10, .12, .10, .05], 'stone', 7, tint=STONE); tube(m, [(.18, c + k * (.15 + .22 * t), 11.55 - .10 * math.sin(t * 2.2)) for t in np.linspace(0, 2.4, 7)], [.05, .08, .09, .08, .07, .06, .03], 'stone', 6, tint=STONE)
        box(m, 0, .30, c - .32, c + .32, 12.84, 12.97, 'stone', b=.03, tint=PALE); [K.ball(m, (.18, c + y, 13.04), .09, 'stone', 7, 5, tint=PALE) for y in (-.26, -.09, .09, .26)]
    # balcony: slab on three brackets, balusters between two square posts
    box(m, d, .75, c - 2.05, c + 2.05, 6.62, 6.95, 'stone', b=.05, tint=PALE); box(m, .45, .72, c - 1.45, c + 1.45, 7.72, 7.9, 'stone', b=.03, back=True, tint=PALE)
    for s in (-1.75, 1.75): box(m, .1, .75, c + s - .30, c + s + .30, 6.95, 7.95, 'stone', b=.04, tint=PALE)
    for s in (-1.6, 0, 1.6): box(m, 0 if s else d, .55 if s else .62, c + s - .17, c + s + .17, 5.75, 6.62, 'stone', b=.14, tint=STONE)
    for y in np.linspace(c - 1.3, c + 1.3, L(13, 5)): lathe(m, [(.05, 0), (.05, .06), (.035, .10), (.085, .30), (.04, .55), (.05, .62), (.05, .77)], (.58, y, 6.95), 'stone', L(7, 4), PALE)
    # gable: two sloping mouldings over the cornice
    for s in (-1, 1):
        a, b = (c + s * 3.75, EAVE - .35), (c, 15.55); k = [a, b, (b[0], b[1] - .55), (a[0] - s * 1.55, a[1])]; prism(m, k if s < 0 else k[::-1], 0, .62, 'stone', b=.05, tint=PALE); u = [(a[0] + s * .25, a[1]), (b[0], b[1] + .17), b, a]; prism(m, u[::-1] if s < 0 else u, 0, .82, 'stone', b=.04, tint=PALE)
    prism(m, [(c - 3.2, CORN), (c + 3.2, CORN), (c, 15.4)], -.6, .12, 'stone', tint=STONE)
    for y in (c - 7.35 + .15, c - g + 1.9, c + g - 1.9, c + 7.35 - .15): pilaster(m, y)
    for a, b in ((R, c - g - 1.4), (c - g + 1.4, c - 2.2), (c + 2.2, c + g - 1.4), (c + g + 1.4, W - R)): grooves(m, a, b, 1.2, BELT - .1)
def body(m):
    """Round corners, plinth, belt, cornice: mouldings that run round the house."""
    up = lambda prof: [(o, Z0 + z) for o, z in prof]; p = path(); n = L(9, 4)
    for q in (p[:n], p[n:2 * n]):
        strip(m, [(x, y, Z0) for x, y in q], [(x, y, Z0 + EAVE) for x, y in q], 'stone', smooth=True, tint=STONE)
        if not FAR: [skirt(m, q, up([(0, z), (.004, z), (.004, z + .028), (0, z + .028)]), 'stone', GROOVE) for z in np.arange(1.2, SILL + .8, .46)]
    for prof, t in (([(0, BELT), (.12, BELT + .05), (.12, BELT + .24), (.05, BELT + .32), (0, BELT + .32)], PALE), ([(0, 12.3), (.08, 12.34), (.08, 12.48), (0, 12.52)], PALE), ([(0, CORN - .1), (.18, CORN), (.22, CORN + .2), (.62, CORN + .34), (.70, CORN + .62), (.78, CORN + .72), (.78, CORN + .82), (0, EAVE)], PALE)): skirt(m, p, up(prof), 'stone', t, closed=True)
    # plinth, open at the steps
    a, b = np.array(C[0]), np.array(C[1]); u = (b - a) / W; s = [tuple(a + u * (W / 2 + k * 1.95)) for k in (1, -1)]; i = next(i for i in range(len(p)) if i >= n - 1); ring = [s[0], *p[n:], *p[:n], s[1]]; skirt(m, ring, up([(0, -.6), (.16, -.6), (.16, .78), (.10, .9), (0, .9)]), 'stone', LOW)
def roof(m):
    """Slate mansard with stone dormers, a rounded lead edge and a flat top."""
    q = lambda d, z: [(x, y, Z0 + z) for x, y in path(-d, 0)]; close = lambda p: p + p[:1]
    strip(m, close(q(-.05, EAVE - .02)), close(q(.45, EAVE + .02)), 'stone', tint=LOW); strip(m, close(q(.45, EAVE)), close(q(.45, EAVE + .45)), 'stone', tint=PALE); strip(m, close(q(.45, EAVE + .45)), close(q(1.05, TOP)), 'black', tint=SLATE)
    skirt(m, [p[:2] for p in q(1.05, 0)], [(0, Z0 + TOP - .05), (.16, Z0 + TOP), (.18, Z0 + TOP + .16), (.06, Z0 + TOP + .28), (-.1, Z0 + TOP + .28)], 'concrete', (.30, .31, .32), closed=True); m.add(q(1.1, TOP + .27), [[0, 1, 2, 3]], 'concrete', tint=(.42, .42, .41))
    for x in (.3, .7): a = np.array(C[1]) + (np.array(C[2]) - C[1]) * x; b = np.array(C[0]) + (np.array(C[3]) - C[0]) * x; c = a * .5 + b * .5; m.add([(c[0] + i * .55, c[1] + j * .9, Z0 + z) for z in (TOP + .2, TOP + 1.7) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], 'plaster', tint=CREAM)
def dormer(m, y, closed_):
    a, b, z0, z1 = y - .85, y + .85, EAVE + .2, 16.15; o = -.42; k = [(b, z0)] + arc(a, b, z1, .22, L(8, 3))[::-1] + [(a, z0)]; h = rect(y - .5, y + .5, z0 + .28, z1 - .12)
    pane(m, k, [h], o, 'stone', PALE); r = k[::-1]; strip(m, [(o, *p) for p in r], [(-1.6, *p) for p in r], 'stone', tint=STONE); t = Mesh(); window(t, y, z0 + .28, z1 - .12, 1., closed_, -.16); m.join(t, (o, 0, 0))
    e = arc(a - .12, b + .12, z1 + .02, .26, L(8, 3)); strip(m, [(o + .16, *p) for p in e], [(o + .16, p[0], p[1] + .13) for p in e], 'stone', tint=PALE); strip(m, [(o + .16, p[0], p[1] + .13) for p in e], [(-1.6, p[0], p[1] + .13) for p in e], 'stone', tint=LOW); strip(m, [(o, *p) for p in e], [(o + .16, *p) for p in e], 'stone', tint=LOW)
EAST = [2.9 + 3.72 * i for i in range(9)] + [36.1]
def on(a, b, *fs):
    def g(m):
        s = Mesh(); [f(s) for f in fs]; s.v = [(o, y, z + Z0) for o, y, z in s.v]; stand(m, s, a, b)
    return g
SOOT = ((4.9, BELT, .20), (11.2, CORN, .26), (.9, 2.2, .14))
def worn(b, name, *fns, bands=SOOT, z=Z0, cell=2., clouds=True):
    """A wall with the light wear of its neighbours: soot under the ledges (bands above the pavement: from, to, strength), damp foot, soft clouds."""
    from station import age, carmo
    ob = b.piece(name, *fns, weather=FAR)
    if not FAR: age(ob, cell, [(z + lo, z + hi, g) for lo, hi, g in bands]); clouds and carmo.weather(ob, 0)
def pieces(b):
    back = [W * (i + .5) / 4 for i in range(4)]; west = [LONG - y for y in EAST]
    worn(b, 'palace_front', on(C[0], C[1], front, *[lambda s, y=y, k=k: dormer(s, y, k) for y, k in ((W / 2 - 5.45, False), (W / 2, True), (W / 2 + 5.45, True))])); b.piece('palace_body', body); b.piece('palace_roof', roof, cell=4.)
    dorm = lambda ax: [lambda s, y=y, i=i: dormer(s, y, i % 3 != 1) for i, y in enumerate(ax[1::2])]
    worn(b, 'palace_east', on(C[1], C[2], side(LONG, EAST, R, 0, 1), *dorm(EAST))); worn(b, 'palace_west', on(C[3], C[0], side(LONG, west[::-1], 0, R, 3), *dorm(west[::-1]))); worn(b, 'palace_north', on(C[2], C[3], side(W, back, seed=2)))
