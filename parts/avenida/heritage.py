# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Hotel Heritage, Avenida da Liberdade 28, corner of the lane to Largo da Anunciada: the blue house with 4 and 7 windows in a row, as in 2022. Measures, sources, guesses: heritage.md. Shared tools and options: houses.py, houses2.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/heritage.py -- --shot photo,front,corner        heritage.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = 50.05 - o), y = 7.57 - s (southwards, to the right seen from the avenue; the corner is at y = E), z up. The side front is drawn in its own frame (side): t = metres from the corner."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses2 import *
start('heritage', 'east', 7.57, 50.05); iron('heritage')
E, FOOT, END = 13.45, 6.9, (-22.44, 15.14); N_ = math.hypot(END[0], END[1] - E); LOWSTONE = (.50, .44, .39); PATH = [(0, 0), (0, E), END]
UP, LOW, LIME, SASH, BLACK, GREY = (.170, .272, .362), (.028, .138, .240), (.60, .545, .49), (.76, .76, .75), (.014, .015, .022), (.36, .37, .38); S = dict(tint=LIME)
C, SC, W = (1.28, 4.41, 7.53, 10.70), [2.55 + 2.83 * k for k in range(7)], 1.34            # middles of the windows, front and side
PIER, SPIER, SEND = 12.40, 1.0, 21.45                                                        # where the corner stones begin (front, side) and the end stones of the side
FL = [(13.05, 16.17, 12.80, 13.48), (17.65, 20.50, 17.35, 18.05), (21.85, 24.60, 21.58, 22.30), (25.92, 28.65, 25.62, 26.35)]     # foot and head of the openings, stone band
HEAD = [(16.50, 1.02, .27), (20.80, .98, .22), (24.93, .98, .22), None]                      # little cornices: foot, half width, how far out
BALC = [((0, 1, 2, 3), tuple(range(7))), ((1, 2), (1, 3, 5)), ((), (2, 3, 4)), ((1, 2), (0, 3, 6))]        # which windows have a balcony; the others a rail in the opening
DOOR = (1, 3); RAIL = (1.02, .95, .90, .84)                                              # height of the iron over each floor
def side(m, draw): return on(m, (0, E), END, draw)
def ears(c, z0, z1, a, b, n, top):
    """Stone frame: half width a, from height n up b (the ears), head at top."""
    r = [(c + a, z0), (c + a, n - .12), (c + b, n), (c + b, top), (c - b, top), (c - b, n), (c - a, n - .12), (c - a, z0)]; return r if b > a else [r[0], (c + a, top), (c - a, top), r[-1]]
def window(t, c, k, balcony):
    z0, z1, b0, b1 = FL[k]; q = rect(c, W, z0, z1); g = ears(c, z0, z1, .92, 1.0, z1 - .62, z1 + .34) if k < 3 else rect(c, 1.84, z0, z1 + .22)
    if FAR: pane(t, g, [], .05, 'stone', LIME); face(t, .06, c - W / 2, c + W / 2, z0, z1, 'paint', BLACK); [face(t, .07, c + s * .29 - .26, c + s * .29 + .26, z0 + .05, z1 - .1, 'paint', mul(SASH, .5)) for s in (-1, 1)]
    else:
        ring(t, q, g, -.02, .05, **S); hole(t, q, .05, -.15, **S); glass(t, q, -.15, k=.85); border(t, q, -.15, .085, .11, BLACK); leaves(t, c, W - .17, z0 + .02, z1 - .085, -.15, SASH, (.2, .4, .6, .8), .07, .17, .11, .06); bar(t, -.09, -.075, c - .008, c + .008, z0 + .05, z1 - .12, 'paint', mul(SASH, .35))
    if HEAD[k]:
        z, a, o = HEAD[k]; h = .28 if k == 0 else .20; ledge(t, c - a, c + a, .05, [(0, z), (.05, z + .03), (.06, z + h * .3), (o * .55, z + h * .5), (o * .9, z + h * .62), (o * .9, z + h * .78), (o, z + h * .82), (o, z + h)] if not FAR else [(0, z), (o, z + h)], **S)
        FAR or bar(t, 0, .10, c - a - .02, c + a + .02, z + h, z + h + .06, b=.02, tint=mul(LIME, .8))
    if not balcony: return
    a, b = c - 1.24, c + 1.24; o = .46; p = [(0, a), (o, a), (o, b), (0, b)]; h = .26 if k == 0 else .42; i = .06 if k == 0 else .26
    moulding(t, p, [(-i, z0 - h), (0, z0 - .22), (0, z0)] if FAR else [(-i, z0 - h), (-.015, z0 - .235), (0, z0 - .215), (0, z0 - .015), (-.015, z0)], tint=LIME, caps=False); e = 0 if FAR else .015; plate(t, [(0, a + e), (o - e, a + e), (o - e, b - e), (0, b - e)], z0, **S); plate(t, [(0, a + i), (o - i, a + i), (o - i, b - i), (0, b - i)], z0 - h, tint=mul(LIME, .75), down=True)
def iron_(t, c, k, balcony):
    """Balcony rail or the rail in the opening (an object of its own: houses.seen looks through it)."""
    z0, o = FL[k][0], .46; a, b = c - 1.24, c + 1.24
    if not balcony: railing(t, [(.045, c - W / 2 + .02), (.045, c + W / 2 - .02)] if not FAR else [(.09, c - .65), (.09, c + .65)], z0 + .02, RAIL[k] - .02, 1 if k > 1 else 0, (.10, .11, .12)); return
    q = .05; r = [(0, a + q), (o - q, a + q), (o - q, b - q), (0, b - q)]; railing(t, r, z0 + .05, RAIL[k] - .05, 0 if k < 2 else 1, UP, [r[1], r[2]])
    if not FAR: [tube(t, [(o - q, c + s * .62, z0), (o - q, c + s * .62, z0 + RAIL[k])], .016, 'paint', 4, tint=IRON) for s in (-1, 1)]
def storeys(t, n, cs, x0, x1, side_):
    """Blue plaster with its stone bands from x0 to x1, and the windows of the four floors."""
    if FAR: pane(t, [(x0, 12.8), (x1, 12.8), (x1, 29.5), (x0, 29.5)], [], 0, 'plain', UP); pane(t, [(x0, FOOT), (x1, FOOT), (x1, 12.8), (x0, 12.8)], [], 0, 'plain', LOW)
    for k, (z0, z1, b0, b1) in enumerate(FL):
        top = FL[k + 1][2] if k < 3 else 29.5
        if FAR: face(t, .03, x0, x1, b0, b1, **S)
        else:
            pane(t, [(x0, b0), (x1, b0), (x1, top), (x0, top)], [rect(c, W, z0, z1) for c in cs], 0, 'plain', mul(UP, RND.uniform(.97, 1.03))); bar(t, 0, .032, x0, x1, b0, z0, **S); e = [x0, *[q for c in cs for q in (c - W / 2 - .03, c + W / 2 + .03)], x1]
            for a, b in zip(e[::2], e[1::2]): bar(t, 0, .03, a, b, z0, b1, tint=mul(LIME, RND.uniform(.95, 1.04)))
        for i, c in enumerate(cs): window(t, c, k, i in BALC[k][side_])
    ground(t, cs, x0, x1, side_)
def ground(t, cs, x0, x1, side_):
    z0 = 7.46 if not side_ else 7.40; zd, zt, zh = 10.62, 10.94, 12.18; d = DOOR[side_]; holes = []; arch = segment(cs[d], 2.40, zt, 12.12, .27)
    for i, c in enumerate(cs):
        if i == d: continue
        q, r = rect(c, W, z0, zd), rect(c, W, zt, zh); g = rect(c, 1.84, FOOT, zh + .26); holes += [q, r]
        if FAR: pane(t, g, [], .05, 'stone', LIME); [(pane(t, h, [], .06, 'paint', mul(SASH, .7)), [face(t, .07, c + s * .3 - .20, c + s * .3 + .20, h[0][1] + .15, h[1][1] - .15, 'glass') for s in (-1, 1)]) for h in (q, r)]; continue
        pane(t, g, [q, r], .05, 'stone', LOWSTONE); ring_(t, g)
        for h in (q, r): hole(t, h, .05, -.13, **S); glass(t, h, -.13, k=.75); border(t, h, -.13, .075, .11, BLACK); leaves(t, c, W - .15, h[0][1] + .03, h[1][1] - .075, -.13, SASH, (), .075, .22 if h is q else .15, .10, .06)
        [tube(t, [(-.03, c + s * (W / 2 - .055), z), (.03, c + s * (W / 2 - .055), z)], .022, 'paint', 6, True, BLACK) for s in (-1, 1) for z in (z0 + .5, z0 + 1.6, z0 + 2.7)]
    c = cs[d]; q = rect(c, 2.26, z0, zd); g = [(c + 1.32, FOOT), (c + 1.32, 11.36), (c + 1.45, 11.48), (c + 1.45, 12.42), (c + 1.34, 12.46), (c + 1.20, 12.68), (c - 1.20, 12.68), (c - 1.34, 12.46), (c - 1.45, 12.42), (c - 1.45, 11.48), (c - 1.32, 11.36), (c - 1.32, FOOT)]; holes += [q, arch]; BRONZE = (.085, .078, .072)
    if FAR: pane(t, g, [], .05, 'stone', LIME); pane(t, q, [], .06, 'glass'); pane(t, arch, [], .06, 'glass')
    else:
        pane(t, g, [q, arch], .05, 'stone', LOWSTONE); ring_(t, g); hole(t, q, .05, -.45, **S); hole(t, arch, .05, -.13, **S); glass(t, arch, -.13, (1, 2), .8); border(t, arch, -.13, .08, .12, BLACK); border(t, [tuple(p) for p in K.inset(ccw(arch), .08)], -.13, .055, .06, SASH)
        glass(t, q, -.45, (2, 1), .8); border(t, q, -.45, .07, .08, BRONZE)
        for a, b in ((c - 1.06, c - .02), (c + .02, c + 1.06)): slab(t, rect((a + b) / 2, b - a, z0 + .02, zd - .07), [rect((a + b) / 2, b - a - .15, z0 + .12, zd - .16)], -.45, -.38, 'paint', BRONZE, back=False)
        [tube(t, [(-.38, c + s * .13, 8.35), (-.32, c + s * .13, 8.38), (-.32, c + s * .13, 9.35), (-.38, c + s * .13, 9.38)], .017, 'metal', 6, tint=GREY, up=(0, 1, 0)) for s in (-1, 1)]; bar(t, -.45, .06, c - 1.13, c + 1.13, FOOT, z0 + .02, **S)
    if not FAR:
        pane(t, [(x0, FOOT), (x1, FOOT), (x1, 12.82), (x0, 12.82)], holes, 0, 'plain', LOW)
    e = [x0, *[q for i, c in enumerate(cs) for q in ((c - .92, c + .92) if i != d else (c - 1.32, c + 1.32))], x1]
    for a, b in zip(e[::2], e[1::2]):
        if b - a > .02: bar(t, 0, .06, a, b, FOOT, 8.33, tint=LOWSTONE, b=.015); FAR or joints(t, .061, a, b, (7.86,), (), LIME, .008)
    if side_ and not FAR: [bar(t, 0, .03, a, b, 10.64, 10.90, **S) for a, b in zip(e[::2], e[1::2])]                 # the lane has a stone band between the doors and the lights over them
def ring_(t, g):
    """Edges of a stone frame that stands 5 cm out."""
    g = ccw(g); n = len(g); t.add([(0., *q) for q in g] + [(.05, *q) for q in g], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'stone', tint=LIME)
def front(m): storeys(m, E, C, 0, PIER, 0)
def rails(m):
    f = lambda t, cs, side_: [iron_(t, c, k, i in BALC[k][side_]) for k in range(4) for i, c in enumerate(cs)]; f(m, C, 0); side(m, lambda t, n: f(t, SC, 1))
def flank(m): side(m, lambda t, n: storeys(t, n, SC, SPIER, SEND, 1))
def corner(m):
    """Stones of the corner, in courses, thicker below the second floor; the plain strip at the far end of the side."""
    u = np.array(END) - (0, E); u /= np.hypot(*u); far = lambda t: tuple(np.array([0, E]) + u * t); p = [(0, PIER), (0, E), far(SPIER)]; q = [far(SEND), END]
    for path in (p, q):
        for o, a, b in ((.10, FOOT, 17.36), (.07, 17.36, 28.90)):
            z = np.linspace(a, b, L(max(1, round((b - a) / .78)), 1) + 1)
            for i, (f, g) in enumerate(zip(z, z[1:])): moulding(m, path, [(0, f), (o, f), (o, g), (0, g)], tint=mul(LIME, 1 + (0 if FAR else RND.uniform(-.05, .05))))
            FAR or [moulding(m, path, [(o, h - .004), (o + .0015, h - .004), (o + .0015, h + .004), (o, h + .004)], tint=mul(LIME, .55), caps=False) for h in z[1:-1]]
        FAR or moulding(m, path, [(.07, 17.36), (.13, 17.38), (.13, 17.46), (.09, 17.52), (.07, 17.52)], **S); moulding(m, path, [(0, 28.90), (.14, 28.94), (.14, 29.04), (.09, 29.07), (.09, 29.5), (0, 29.5)], **S); FAR or moulding(m, path, [(0, FOOT), (.15, FOOT), (.15, 8.25), (.10, 8.33)], **S)
def crown(m):
    p = [(0, 29.36), (.05, 29.38), (.05, 29.50), (.11, 29.55), (.15, 29.66), (.27, 29.74), (.42, 29.78), (.42, 29.90), (.48, 29.94), (.50, 30.01), (.50, 30.05), (-.25, 30.13)]; moulding(m, PATH, p if not FAR else [p[0], p[4], p[6], p[10], p[11]], tint=mul(LIME, .97))
ROOF = [(-.25, 30.08), (-1.0, 33.25), (-.97, 33.32), (-1.85, 34.15)]
def roof(m):
    moulding(m, PATH, ROOF if not FAR else [ROOF[0], ROOF[1], ROOF[3]], 'matt', ZINC, False); seams(m, PATH, ROOF, .56)
    FAR or moulding(m, PATH, [(-.96, 33.20), (-.90, 33.24), (-.90, 33.33), (-1.0, 33.36)], 'matt', mul(ZINC, .9), False); k = 1.69 / 22.44; b = -21.; plate(m, [(-1.85, 0), (-1.85, E - 1.72), (END[0], E - 1.85 + 22.44 * k), (END[0] - .6, 0)], 34.15, 'matt', ZINC)
    P_ = (.42, .41, .39); bar(m, -17., -4.5, .3, 9.4, 34.1, 35.9, 'matt', P_, True)                                      # plant rooms: from the laser only
    G = (.55, .53, .49); m.add([(END[0], END[1], FOOT), (END[0] - 1.6, 0, FOOT), (END[0] - 1.6, 0, 34.15), (END[0], END[1] - 1.85, 34.15), (END[0], END[1], 30.05)], [[0, 1, 2, 3, 4]], 'plain', tint=G)
    m.add([(0, .001, 30.0), (-1.0, .001, 33.25), (-1.85, .001, 34.15), (-24, .001, 34.15), (-24, .001, 28.)], [[0, 1, 2, 3, 4][::-1]], 'plain', tint=G)
    def row(t, cs):
        for c in cs: dormer(t, c, 1.72, 30.1, 31.42, .16, .9, (1.36, 30.42, 31.26), mul(ZINC, .95)); dormer(t, c, 1.95, 33.25, 34.55, .98, 3.2, (1.34, 33.52, 34.34), ZINC); bar(t, -3.2, -.90, c - 1.03, c + 1.03, 34.55, 34.62, 'matt', mul(ZINC, .85))
    row(m, C); side(m, lambda t, n: row(t, SC))
def lamps(m):
    if FAR: return
    for y in (2.72, 5.90, 9.10): bar(m, 0, .16, y - .04, y + .04, 12.62, 12.72, 'paint', GREY); lathe(m, [(0, -.30), (.11, -.30), (.13, -.29), (.13, .29), (.11, .30), (0, .30)], (.24, y, 12.70), 'metal', 16, (.45, .46, .47))
def pots(m):
    """The two tall boxes with ivy beside the door."""
    if FAR: return
    for y in (2.72, 6.12):
        z = pav(y) - .02; bar(m, .16, .62, y - .36, y + .36, z, z + 1.32, 'matt', (.045, .024, .018), True, .012)
        for i in range(900):
            a, r = RND.uniform(0, math.tau), RND.uniform(.55, 1.) ** .5; h = RND.uniform(-.38, .36); w = 1 if h > -.1 else .9; c = np.array([.39 + .34 * r * w * math.cos(a), y + .50 * r * w * math.sin(a), z + 1.36 + h * (1.15 - .5 * r)]); n = np.array([math.cos(a), math.sin(a), RND.uniform(.1, 1.2)]) + RND.normal(size=3) * .35; n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.)); u /= np.linalg.norm(u); v = np.cross(n, u); g = RND.uniform(.020, .042); t = mul((.050, .095, .024), RND.uniform(.35, 1.5))
            q = [tuple(c + u * g), tuple(c + v * g * 1.2), tuple(c - u * g), tuple(c - v * g * 1.2)]; m.add(q, [[0, 1, 2, 3]], 'matt', tint=t); m.add([tuple(np.array(e) - n * .002) for e in q], [[3, 2, 1, 0]], 'matt', tint=mul(t, .7))
def plates(m):
    """Street name on the corner stones, house number, fire sign."""
    if FAR: return
    INK = (.10, .10, .11); bar(m, .10, .125, 12.52, 13.14, 10.08, 10.55, b=.006, tint=(.64, .62, .58)); [lettering(m, s, 12.83, z, w, .1265, 'Times New Roman.ttf', INK) for s, z, w in (('AVENIDA', 10.41, .32), ('DA', 10.28, .09), ('LIBERDADE', 10.15, .44))]
    c = C[1]; bar(m, .05, .062, c - .02, c + .18, 10.70, 10.86, 'paint', (.02, .035, .12)); lettering(m, '28', c + .08, 10.735, .12, .0635, 'Arial Bold.ttf'); bar(m, 0, .012, .02, .17, 9.22, 9.42, 'paint', (.62, .03, .03))
def blanks(m):
    """Blades on both sides of the corner and the two plaques beside the door, without words."""
    BR = (.055, .022, .018)
    def blade(t, c): bar(t, .17, .62, c - .035, c + .035, 10.72, 13.08, 'paint', BR, True); FAR or [tube(t, [(.05, c, z), (.2, c, z)], .018, 'paint', 6, tint=BR) for z in (11.0, 12.8)]
    blade(m, 12.98); side(m, lambda t, n: blade(t, .62)); FAR or [bar(m, 0, .03, y - .26, y + .26, 9.60, 9.96, 'metal', (.33, .31, .28), b=.005) for y in (2.56, 6.10)]
def names(m):
    """The hotel's name on the blades and plaques."""
    if FAR: return
    def blade(t, c):
        for s, l, w, a in (('HERITAGE', .27, 1.05, 12.05), ('AV LIBERDADE', .45, 1.62, 12.05), ('HOTEL', .36, .30, 10.92)):
            q = Mesh(); lettering(q, s, 0, 0, w, 0); t.join(moved(q, lambda o, y, z: (l + .06 - z, c - .037, a + y))); t.join(moved(q, lambda o, y, z: (.79 - l - .06 + z, c + .037, a + y)))
    blade(m, 12.98); side(m, lambda t, n: blade(t, .62))
    for y in (2.56, 6.10): [lettering(m, s, y, z, k, .0315, 'Times New Roman.ttf', (.03, .03, .03)) for s, z, k in (('HERITAGE', 9.80, .36), ('AV. LIBERDADE', 9.745, .30), ('HOTEL', 9.67, .24))]
def moved(q, f): t = Mesh(); t.join(q); t.v = [f(*v) for v in q.v]; return t
def stains(m):
    def f(t, x0, x1, cs, side_):
        for k, (z0, z1, b0, b1) in enumerate(FL): runs(t, .034, x0, x1, b1 - .02, .55); runs(t, .006, x0, x1, b0 - .01, .45); [runs(t, .463, c - 1.2, c + 1.2, z0 - .02, .22) for i, c in enumerate(cs) if i in BALC[k][side_]]
        runs(t, .006, x0, x1, 29.34, .8); runs(t, .064, x0, x1, 8.31, .7)
    f(m, 0, PIER, C, 0); side(m, lambda t, n: f(t, SPIER, SEND, SC, 1)); runs(m, .104, PIER, E, 17.3, 1.6); runs(m, .074, PIER, E, 28.9, 1.6); side(m, lambda t, n: (runs(t, .104, 0, SPIER, 17.3, 1.6), runs(t, .074, 0, SPIER, 28.9, 1.6)))

PARTS = dict(front=[front], side=[flank], rails=[rails], stone=[corner, crown], roof=[roof], things=[lamps, pots, plates, blanks], runs=[stains]); FARPARTS = dict(far=[front, flank, rails, corner, crown, roof, blanks]); BRANDS = dict(names=[names])
CAMS = dict(front=((22., 6.2, 9.0), (0, 6.6, 18.4), 24), corner=((15., 30., 8.9), (-4., 10., 18.6), 22), close=((6.5, 4.6, 9.1), (0, 4.9, 11.2), 22), up=((9., 8., 9.0), (0, 7.5, 17.), 24))
q_ = lambda f, w, h: (*map(float, f), w, h)
PHOTOS = dict(photo=q_((16.846, 9.965, 9.129, -.193, .385, -.020, 2175.6), 1920, 2560), photo2=q_((14.288, 31.255, 10.298, -.876, .296, .012, 2226.0), 1920, 2560), photo3=q_((23.056, 25.974, 9.605, -.537, .226, -.011, 1879.7), 1920, 1440)); BLOCKS = [(-20, -.1, -30, -.05, 6, 33., (.55, .52, .47)), (-20, -.3, 26., 40, 6, 26., (.55, .54, .50))]
EYES = ((3., 3., 9.1), (3., 11., 9.1), (12., 6., 9.2), (4., 22., 9.1), (15., 30., 9.1), (22., -12., 9.4), (50., 6., 10.), (30., 30., 34.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 13.3, 7.6, 34.))
