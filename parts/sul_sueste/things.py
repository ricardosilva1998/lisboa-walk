# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Loose things on the forecourt and the quay: disc lamps, slatted benches, bins, metro lift, stair parapets, vent shafts, pontoon entrances, café tables (photos 1222, 1223, 26, 28, 396)."""
from base import *
from ground import z
DARK = (.030, .034, .040); BUNDLE = {}
def zz(x, y): return float(z([(x, y)], False)[0])
def lamp(heads, h):
    def f(m):
        n = L(10, 5); tube(m, [(0, 0, 0), (0, 0, h)], .055, 'paint', n, tint=DARK); tube(m, [(0, 0, 0), (0, 0, .9)], .075, 'paint', n, tint=DARK)
        for s in heads:
            c = (s * .52, 0, h - .02); w = np.arange(L(20, 8)) * math.tau / L(20, 8); P = lambda r, e: [(c[0] + r * math.cos(a), r * math.sin(a), c[2] + e) for a in w]; k = len(w); m.add(P(.32, .05) + P(.34, .02) + P(.34, -.03) + P(.30, -.05), [[i + j * k, (i + 1) % k + j * k, (i + 1) % k + (j - 1) * k, i + (j - 1) * k] for j in (1, 2, 3) for i in range(k)] + [list(range(k))], 'paint', tint=DARK); m.add(P(.30, -.045), [list(range(k))[::-1]], 'paint', tint=(.8, .78, .70)); box(m, *sorted((0, c[0])), -.03, .03, h - .05, h, 'paint', 0, True, tint=DARK)
    return f
def bench(m):
    """Brown slats on two bent iron feet, 1.8 long along x, back at +y."""
    B_ = (.23, .125, .065)
    for i in range(6): y = -.24 + i * .085; box(m, -.9, .9, y, y + .06, .42, .45, 'planks', 0, True, tint=(1.3, .95, .75))
    for i in range(5): h = .52 + i * .085; y = .28 + i * .025; box(m, -.9, .9, y, y + .028, h, h + .062, 'planks', 0, True, tint=(1.3, .95, .75))
    for x in (-.62, .62): tube(m, [(x, -.20, 0), (x, -.24, .40), (x, .24, .40), (x, .40, .92)], .022, 'iron', 5); tube(m, [(x, .30, 0), (x, .24, .40)], .022, 'iron', 5)
def bin_(m):
    lathe(m, [(.20, 0), (.23, .03), (.24, .78), (.22, .80), (.10, .80)], (0, 0, 0), 'paint', L(18, 7), DARK); [box(m, x - .012, x + .012, -.012, .012, .78, .98, 'paint', 0, True, tint=DARK) for x in (-.2, .2)]; lathe(m, [(.25, .97), (.25, 1.0), (.12, 1.05), (.01, 1.06)], (0, 0, 0), 'paint', L(18, 7), DARK)
def chair(m):
    c = (.36, .42, .37); [tube(m, [(x, y, 0), (x * .95, y * .9, .44)], .011, 'paint', 4, tint=c) for x in (-.21, .21) for y in (-.20, .20)]; [box(m, -.21, .21, -.20 + i * .075, -.145 + i * .075, .44, .455, 'paint', 0, True, tint=c) for i in range(6)]; tube(m, [(-.21, .20, .44), (-.21, .28, .86), (.21, .28, .86), (.21, .20, .44)], .012, 'paint', 4, tint=c); [box(m, -.17 + i * .085, -.13 + i * .085, .225, .275, .50, .85, 'paint', 0, True, tint=c) for i in range(5)]
def table(m): lathe(m, [(.21, 0), (.21, .02), (.03, .04), (.03, .70), (.34, .71), (.35, .73), (.01, .735)], (0, 0, 0), 'paint', L(18, 7), (.42, .47, .43))
def pot(m):
    lathe(m, [(.20, 0), (.27, .45), (.28, .50), (.24, .50), (.22, .44), (.01, .44)], (0, 0, 0), 'paint', L(16, 7), (.05, .22, .25)); R_ = np.random.default_rng(3)
    for i in range(L(150, 20)): a, b, r = R_.uniform(0, math.tau), R_.uniform(-.7, 1.4), R_.uniform(.20, .36); c = np.array((r * math.cos(a) * math.cos(b), r * math.sin(a) * math.cos(b), .92 + .42 * math.sin(b))); d = R_.normal(size=3) * .07; e = R_.normal(size=3) * .05; g = R_.uniform(.7, 1.3); m.add([tuple(c - d), tuple(c + e), tuple(c + d), tuple(c - e)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=(.05 * g, .12 * g, .03 * g))
def lift(m):
    """Metro lift: glass box with a red edge, no sign."""
    r = [tuple(p) for p in D['metro']['lift']][:4]; r = ccw([r[0], r[1], r[2], r[3]]); g = zz(198, -845)
    for a, b in zip(r, r[1:] + r[:1]):
        for q in (0, 1): m.add([(*a, g), (*b, g), (*b, g + 3.2), (*a, g + 3.2)], [[0, 1, 2, 3][::1 - 2 * q]], L('clearglass', 'glass')); 
        for h in (0, 1.1, 3.2): tube(m, [(*a, g + h), (*b, g + h)], .04, 'iron', 4)
        tube(m, [(*a, g), (*a, g + 3.4)], .05, 'iron', 4)
    plate(m, r, g + 3.45, 'paint', (.35, .03, .03)); plate(m, r, g + 3.3, 'paint', (.3, .3, .3)); [m.add([(*a, g + 3.25), (*b, g + 3.25), (*b, g + 3.45), (*a, g + 3.45)], [[0, 1, 2, 3]], 'paint', tint=(.45, .03, .03)) for a, b in zip(r, r[1:] + r[:1])]
def metro(m):
    """Two stairs down to the metro, closed by a dark gate at the landing: parapets of pale stone, first flight visible. The holes are only as deep as one sees."""
    for ring_, a, b in ((D['metro']['stair_west']['walls'], None, None), ([(276.0, -857.0), (263.0, -857.0), (263.0, -863.5), (276.0, -863.5)], None, None)):
        for p, q in zip(ring_, ring_[1:]):
            s = Mesh(); l = math.dist(p, q); g = zz(*p) - G0; box(s, -.15, .15, 0, l, g - .05, g + 1.05, 'stone', L(.015, 0), True, tint=(.98, .96, .90)); face(m, s, p, q)
    for shaft in D['metro']['shafts']: r = ccw(shaft); g = zz(*r[0]); plate(m, r, g + .55, 'metal'); [m.add([(*a, g - .1), (*b, g - .1), (*b, g + .55), (*a, g + .55)], [[0, 1, 2, 3]], 'stone', tint=(.95, .93, .88)) for a, b in zip(r, r[1:] + r[:1])]
def flights(m):
    """The metro stairs' first flight, 14 steps down, then a passage with dark side walls to a shut iron gate. 2.24 m deep: the river's sheet lies lower."""
    from ground import HOLES
    for A, B_, C, D_ in HOLES:
        A, B_, C, D_ = (np.array(p) for p in (A, B_, C, D_)); l, wd = math.dist(A, B_), math.dist(A, D_); u, w = (B_ - A) / l, (D_ - A) / wd; g = min(zz(*A), zz(*D_)); P = lambda x, y, h: (*(A + u * x + w * y), g + h); n, rise, run = 14, .16, .30; deep = -n * rise; end = .35 + run * (n - 1)
        def q(a, b, c, d, mat, t, to):      # to: the side it is seen from
            v = np.array([P(*a), P(*b), P(*c), P(*d)]); k = np.cross(v[1] - v[0], v[2] - v[0]) @ (np.array([*(u * to[0] + w * to[1]), to[2]])); m.add([tuple(p) for p in v], [[0, 1, 2, 3] if k > 0 else [3, 2, 1, 0]], mat, tint=t)
        S, up = (.92, .89, .82), (0, 0, 1); q((-.12, 0, .01), (.35, 0, .01), (.35, wd, .01), (-.12, wd, .01), 'stone', S, up)
        if not FAR: q((.28, 0, .013), (.33, 0, .013), (.33, wd, .013), (.28, wd, .013), 'paint', (.05, .05, .05), up)
        if FAR: q((.35, 0, 0), (end, 0, deep), (end, wd, deep), (.35, wd, 0), 'stone', S, up)
        else:
            for i in range(n):
                x = .35 + run * i; t = tuple(c * (1 - .035 * i) for c in S); q((x, 0, -rise * i), (x, wd, -rise * i), (x, wd, -rise * (i + 1)), (x, 0, -rise * (i + 1)), 'stone', tuple(c * .8 for c in t), (-1, 0, 0))
                if i < n - 1: q((x, 0, -rise * (i + 1)), (x + run, 0, -rise * (i + 1)), (x + run, wd, -rise * (i + 1)), (x, wd, -rise * (i + 1)), 'stone', t, up); q((x + run - .07, 0, -rise * (i + 1) + .003), (x + run - .02, 0, -rise * (i + 1) + .003), (x + run - .02, wd, -rise * (i + 1) + .003), (x + run - .07, wd, -rise * (i + 1) + .003), 'paint', (.05, .05, .05), up)
        q((end, 0, deep), (l, 0, deep), (l, wd, deep), (end, wd, deep), 'stone', (.42, .40, .37), up)
        for y, to in ((0, 1), (wd, -1)): q((0, y, deep), (l, y, deep), (l, y, .02), (0, y, .02), 'stone', (.72, .70, .65), (0, to, 0))
        q((l, 0, deep), (l, wd, deep), (l, wd, .02), (l, 0, .02), 'stone', (.6, .58, .54), (-1, 0, 0)); s = Mesh(); h = g + deep - G0; c = wd / 2; box(s, .01, .02, c - 2, c + 2, h, h + 2.1, 'paint', 0, tint=(.012, .012, .014))
        if not FAR: [box(s, .04, .07, y - .012, y + .012, h, h + 2.05, 'iron', 0, True) for y in np.arange(c - 1.95, c + 2, .13)]; [box(s, .03, .08, c - 2, c + 2, h + k, h + k + .06, 'iron', 0, True) for k in (.05, 1.0, 2.04)]
        face(m, s, B_, C)
def entrance(m):
    """White entrance walls of pontoons 1 and 2, black number, glass gates of 1 m (shut)."""
    for (x, y), n in ((D['gates']['cais_a'], '1'), (D['gates']['cais_b'], '2')):
        s = Mesh(); box(s, -.20, .20, -3.0, -.9, 0, 2.6, 'plaster', L(.02, 0), True, tint=WHITE); box(s, -.03, .03, -.9, 2.2, .05, 1.05, 'iron', 0, True)
        if not FAR:
            from mesh import text
            text(s, n, -1.95, .75, 1.7, .21, 'paint', 'DIN Condensed Bold.ttf', tint=(.02, .02, .022))
        face(m, s, (x + 1.0, y), (x, y))
LAMPS = [(164.7, -866.8, 0), (184.5, -862.6, 0), (200.1, -862.0, 0), (215.5, -862.2, 0), (230.9, -862.4, 0), (246.0, -861.8, 0), (261.0, -861.4, 0), (291.0, -860.5, 0), (306.0, -860.0, 0), (201.7, -835.9, 0), (215.5, -835.7, 0), (150.0, -874.0, 45), (138.0, -862.0, 20), (133.0, -905.0, 0), (155.0, -912.5, 0), (180.0, -914.5, 0), (203.0, -914.0, 0)]
BINS = [(170.3, -872.8, 0), (187.2, -907.6, 0), (210.4, -906.6, 0), (232.0, -868.9, 0), (192.0, -862.4, 0)]
BENCHES = [(185.5 + 5.1 * i, -863.6, 182) for i in range(6)]
SEATS = [(168.5 + 3.4 * i, -908.0 - (i % 2) * .5, 40 * i) for i in range(6)] + [(152.5 + 3.0 * i, -901.5 - 2.6 * j, 33 * i + 50 * j) for i in range(3) for j in range(2)]
def pieces(b):
    P = lambda a: [(x, y, zz(x, y), w) for x, y, w in a]; kw = dict(weather=False); b.copies('lamp_two', lamp((-1, 1), 4.2), P(LAMPS), **kw); b.copies('forecourt_bench', bench, P(BENCHES), **kw); b.copies('bin', bin_, P(BINS), **kw)
    b.piece('metro', metro, flights, lift); b.piece('entrances', entrance)
    if FAR: return
    b.copies('cafe_table', table, P(SEATS), **kw); c = [(x + .62 * math.cos(math.radians(w + 180 * k)), y + .62 * math.sin(math.radians(w + 180 * k)), w + 180 * k - 90) for x, y, w in SEATS for k in (0, 1)]; b.copies('cafe_chair', chair, P(c), **kw); b.copies('cafe_pot', pot, P([(166.3 + 3.6 * i, -906.9, 60 * i) for i in range(4)]), **kw)
