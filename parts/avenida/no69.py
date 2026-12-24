# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 69, the red corner house with the COS shop, as in 2022. Measures, sources, guesses: no69.md. Shared tools and options: houses.py, houses2.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no69.py -- --shot photo,front,corner --ev .6        no69.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -40.2 + o), y = s - 53.58 (northwards, to the right seen from the avenue; the corner is at y = E), z up. The north side is drawn in its own frame (side): t = metres from the corner."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses2 import *
from houses3 import weather, wear
start('no69', 'west', 53.58, 40.2); iron('no69')
E, FOOT, END = 13.23, 9.0, (-17.45, 15.16); N_ = math.hypot(END[0], END[1] - E); PATH = [(0, 0), (0, E), END]
RED, LIME, TRIM, SASH, BLACK, PLATE = (.315, .034, .031), (.60, .575, .53), (.70, .68, .63), (.74, .73, .69), (.014, .015, .018), (.40, .39, .37); S = dict(tint=LIME); D = dict(mat='paint', tint=TRIM)
C, W = (2.55, 6.60, 10.62), (1.0, 1.3, 1.0)                                                       # front: middles and widths of the openings
SC = (2.15, 5.30, 8.60, 11.90, 15.20)                                                             # side; the first two from a photo
FL = [(14.83, 17.57, .15, 17.33, 18.00), (18.95, 21.40, .15, 21.10, 21.77), (23.00, 25.05, .15, 24.87, 25.50), (26.75, 28.85, .15, 28.57, 29.20)]     # foot, spring and rise of the opening; white line: height and height of its corners
BANDS = (14.13, 18.18, 21.98, 25.80); PIERS = ((0, .49), (12.46, E)); SP, SE = .69, N_ - .55
WORN = weather(69, RED, (.52, .185, .155), (.135, .070, .056), 10.6, [*BANDS, 29.7])
def side(m, draw): return on(m, (0, E), END, draw)
def frame(t, c, w, z0, zs, rise, sill):
    """Stone frame with a bent head: outer flat, inner step, scrolled keystone; its opening stays free."""
    q = segment(c, w, z0, zs, rise); g = segment(c, w + .40, z0 - sill, zs + .19, rise + .02)
    if FAR: pane(t, g, [], .04, 'stone', LIME); return q
    i = segment(c, w + .20, z0 - sill * .5, zs + .09, rise + .01); ring(t, i, g, 0, .07, **S); ring(t, q, i, 0, .035, tint=mul(LIME, .97)); hole(t, q, .035, -.16, **S); console(t, c, .17, zs + rise - .02, zs + rise + .27, .05, .17, LIME, zs < 22); return q
def white(t, c, h, zl, zc): return [(c - h, zl), (c - h, zc), *[(c + h * q, zc + .17 * (1 - q * q)) for q in np.linspace(-1, 1, L(11, 4))[1:-1]], (c + h, zc), (c + h, zl)]
def window(t, c, w, f):
    z0, zs, rise, _, _ = f; q = frame(t, c, w, z0, zs, rise, .20); zt = zs - .30
    if FAR: pane(t, q, [], .05, 'paint', SASH); [face(t, .06, c + s * w / 4 - w * .17, c + s * w / 4 + w * .17, z0 + .75, zt - .08, 'glass') for s in (-1, 1)]; face(t, .06, c - w * .4, c + w * .4, zt + .08, zs + .02, 'glass'); face(t, .07, c - w / 2, c + w / 2, z0, z0 + .66, 'paint', (.10, .10, .10)); return
    o = -.16; glass(t, q, o, k=.85); border(t, q, o, .075, .08, SASH); bar(t, o, o + .085, c - w / 2, c + w / 2, zt - .055, zt + .055, 'paint', SASH); leaves(t, c, w - .13, z0 + .05, zt - .04, o, SASH, (), .065, .14, .12, .06)
    tube(t, [(.0, c, z0 - .30), (.07, c, z0 - .30), (.075, c, z0 - .37)], .024, 'paint', 7, True, (.55, .54, .50))
def rails(m):
    """Rails in the openings (an object of their own: houses.seen looks through it)."""
    if FAR: return
    def f(t, cs, ws): [rail(t, c, w, f[0]) for f in FL for c, w in zip(cs, ws)]
    f(m, C, W); side(m, lambda t, n: f(t, SC, (1.,) * 5))
def rail(t, c, w, z0):
    a, b = c - w / 2 + .01, c + w / 2 - .01; r = .02; t.add([(r, a, z0 + .02), (r, b, z0 + .02), (r, b, z0 + .66), (r, a, z0 + .66)], [[0, 1, 2, 3]], 'lace', tint=ONE, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); bar(t, r - .025, r + .025, a, b, z0 + .645, z0 + .69, 'paint', IRON); [tube(t, [(r, y, z0), (r, y, z0 + .66)], .011, 'paint', 4, tint=IRON) for y in (a + .02, b - .02)]
def storeys(t, cs, ws, x0, x1, foot):
    """Red plaster from x0 to x1 with everything on it."""
    ds = [(1.83 if w > 1.1 else .98) for w in ws]; doors = [segment(c, d, foot(c), 13.44, .14) for c, d in zip(cs, ds)]
    if FAR: pane(t, [(x0, FOOT), (x1, FOOT), (x1, 30.), (x0, 30.)], [], 0, 'plain', RED)
    else:
        pane(t, [(x0, FOOT), (x1, FOOT), (x1, 14.2), (x0, 14.2)], doors, 0, 'plain', RED)
        for k, f in enumerate(FL): pane(t, [(x0, BANDS[k] + .07), (x1, BANDS[k] + .07), (x1, (*BANDS, 29.95)[k + 1] + .07), (x0, (*BANDS, 29.95)[k + 1] + .07)], [segment(c, w, *f[:3]) for c, w in zip(cs, ws)], 0, 'plain', mul(RED, RND.uniform(.95, 1.05)))
    for f in [(0, 0, 0, 13.25, 13.90), *FL]: band(t, [(x0, f[3]), *[p for c, w in zip(cs, ws) for p in white(t, c, (.97 if w < 1.1 else 1.11 if f[0] else 1.33), f[3], f[4])], (x1, f[3])], .065, .045, **D)
    band(t, [(x0, 29.62), (x1, 29.62)], .06, .045, **D); [window(t, c, w, f) for f in FL for c, w in zip(cs, ws)]; [shop(t, c, d, foot(c), i, w > 1.1) for i, (c, d, w) in enumerate(zip(cs, ds, ws))]
    e = [x0, *[q for c, d in zip(cs, ds) for q in (c - d / 2 - .2, c + d / 2 + .2)], x1]
    wear(t, RED, WORN, 1.05)
    for a, b in zip(e[::2], e[1::2]): bar(t, 0, .05, a, b, FOOT, 10.70, tint=mul(LIME, .80), b=.012); joints(t, .051, a, b, (9.55, 10.12), (), LIME, .007, 1.1)
def room(t, c, w, z0, z1, wide):
    """Lit room behind a shop door: pale back wall, light strips and lamps, clothes on a rail, a shelf, in the wide one a table. shortcut: no pane in front, so no reflection; needs a clear glass material shared by the houses."""
    a, b, o, d = c - w / 2 - .28, c + w / 2 + .28, -.30, -2.5 if wide else -1.78; R_ = np.random.default_rng(int(c * 100)); up, lo = (.86, .78, .66), (.50, .44, .36)
    t.add([(d, a, z0), (d, b, z0), (d, b, z1), (d, a, z1)], [[0, 1, 2, 3]], 'paint', tint=[lo, lo, up, up]); [on(t, p, q, lambda x, n: x.add([(0, 0, z0), (0, n, z0), (0, n, z1), (0, 0, z1)], [[0, 1, 2, 3]], 'paint', tint=[mul(lo, .85)] * 2 + [mul(up, .85)] * 2)) for p, q in (((o, a), (d, a)), ((d, b), (o, b)))]
    p = [(d, a), (o, a), (o, b), (d, b)]; plate(t, p, z0, 'paint', (.30, .235, .17)); plate(t, p, z1, 'paint', (.62, .59, .54), down=True); [plate(t, [(x - .05, a + .2), (x + .05, a + .2), (x + .05, b - .2), (x - .05, b - .2)], z1 - .015, 'bulb', down=True) for x in np.linspace(o - .5, d + .3, 3 if wide else 2)]
    for y, h in (((-.55, 2.05), (0, 2.2), (.55, 2.05)) if wide else ((.12, 2.1),)): tube(t, [(-1.15, c + y, z0 + h + .1), (-1.15, c + y, z1)], .008, 'paint', 4, tint=BLACK); ball(t, (-1.15, c + y, z0 + h), (.085,) * 3, 'bulb', 10, 7)
    C_ = ((.030, .035, .055), (.55, .49, .40), (.10, .10, .10), (.33, .22, .13), (.62, .60, .56), (.16, .19, .14), (.24, .055, .045), (.20, .25, .33)); x = d + .38; bar(t, x - .015, x + .015, a + .12, b - .12, z0 + 1.62, z0 + 1.65, 'metal', (.5, .5, .5), True); bar(t, d, d + .36, a + .05, b - .05, z0 + 2.02, z0 + 2.06, 'paint', (.42, .30, .19), True)
    y = a + .16; k = 0
    while y < b - .16:
        if R_.random() < .30: k = int(R_.integers(8))
        if R_.random() > .10: bar(t, x - .21, x + .21, y, y + .07, z0 + 1.60 - R_.uniform(.62, 1.15), z0 + 1.60, 'matt', mul(C_[k], R_.uniform(.8, 1.2)), True)
        y += .105
    for y in np.arange(a + .22, b - .2, .30): h = R_.uniform(.07, .24); bar(t, d + .06, d + .32, y - .11, y + .11, z0 + 2.06, z0 + 2.06 + h, 'matt', mul(C_[int(R_.integers(8))], 1.1), True)
    if wide:
        bar(t, -1.75, -1.05, c - .55, c + .55, z0 + .74, z0 + .79, 'paint', (.42, .30, .19), True); [bar(t, u - .02, u + .02, c + s * .50 - .02, c + s * .50 + .02, z0, z0 + .74, 'paint', BLACK, True) for u in (-1.70, -1.10) for s in (-1, 1)]; [bar(t, u - .14, u + .14, c + y - .12, c + y + .12, z0 + .79, z0 + .79 + R_.uniform(.06, .20), 'matt', C_[int(R_.integers(8))], True) for u in (-1.58, -1.22) for y in (-.36, 0, .36)]
def shop(t, c, w, z0, i, wide):
    """Shop door or window: thin black frame, a stone-grey panel over the glass, the glass."""
    z = 12.83; q = frame(t, c, w, z0, 13.44, .14, z0 - FOOT)
    if FAR: pane(t, q, [], .05, 'paint', (.27, .225, .17)); face(t, .06, c - w / 2, c + w / 2, z, 13.46, 'paint', PLATE); return
    o = -.30; hole(t, q, -.16, o, 'paint', BLACK); room(t, c, w, z0, z, wide); border(t, rect(c, w, z0, z), o, .045, .07, BLACK); bar(t, o, -.18, c - w / 2, c + w / 2, z - .10, z, 'paint', BLACK); bar(t, -.40, .03, c - w / 2, c + w / 2, FOOT, z0 + .015, tint=mul(LIME, .85))
    pane(t, segment(c, w, z, 13.44, .14), [], -.17, 'paint', PLATE if i else (.05, .045, .04))
    if not wide and i: bar(t, o, o + .06, c - .03, c + .03, z0, z, 'paint', BLACK); tube(t, [(o + .06, c + .09, z0 + .95), (o + .11, c + .09, z0 + .97), (o + .11, c + .09, z0 + 1.45), (o + .06, c + .09, z0 + 1.47)], .013, 'metal', 6, tint=(.5, .5, .5), up=(0, 1, 0))
def front(m): storeys(m, C, W, PIERS[0][1], PIERS[1][0], lambda y: pav(y) + .04)
def flank(m): side(m, lambda t, n: storeys(t, SC, (1.,) * 5, SP, SE, lambda y: 10.10 + .035 * y))
def strips():
    """Plan lines of the stone strips: left end, corner, far end of the side."""
    u = np.array(END) - (0, E); u /= np.hypot(*u); f = lambda t: tuple(np.array([0, E]) + u * t); return ([(0, 0), (0, PIERS[0][1])], [(0, PIERS[1][0]), (0, E), f(SP)], [f(SE), END])
BAND = [(0, 0), (.03, .01), (.03, .10), (.07, .15), (.07, .21), (.13, .27), (.13, .36), (0, .40)] if not FAR else [(0, 0), (.13, .27), (.13, .36), (0, .40)]
def stone(m):
    for p in strips():
        z = [FOOT, 10.70, *[q for b in BANDS for q in (b, b + .40)], 29.9]
        for a, b in zip([FOOT, 10.70, *[q + .40 for q in BANDS]], [10.70, *BANDS, 29.9]):
            o = .10 if a == FOOT else .055; h = np.linspace(a, b, L(max(1, round((b - a) / .8)), 1) + 1)
            for f, g in zip(h, h[1:]): moulding(m, p, [(0, f), (o, f), (o, g), (0, g)], tint=mul(LIME, 1 + (0 if FAR else RND.uniform(-.04, .04))))
            if not FAR and a > FOOT: d = .025; moulding(m, p, [(o, a + .02), (o + d, a + .02), (o + d, a + .16), (o, a + .19)], **S); moulding(m, p, [(o, b - .16), (o + d, b - .13), (o + d, b)], **S)
        for b in BANDS: moulding(m, p, [(o + .06 * (o > 0) + (0 if o else 0), b + z_) for o, z_ in BAND], tint=TRIM)
    for b in BANDS: moulding(m, PATH, [(o, b + z) for o, z in BAND], tint=TRIM, caps=False)
def crown(m):
    """Cornice, balustrade, zinc roof with bent-headed dormers."""
    p = [(0, 29.72), (.05, 29.74), (.05, 29.84), (.12, 29.90), (.16, 30.00), (.32, 30.06), (.32, 30.16), (.38, 30.20), (.38, 30.26), (-.9, 30.30)]; moulding(m, PATH, p if not FAR else [p[0], p[3], p[5], p[8], p[9]], tint=TRIM); z0, z1 = 30.28, 31.18; IN = [(-.02, 0), (-.02, E - .02), END]
    def run_(t, a, b, posts):
        bar(t, -.26, .02, a, b, z0, z0 + .13, tint=TRIM, back=True); bar(t, -.28, .04, a, b, z1 - .12, z1, tint=TRIM, back=True, b=.01); bar(t, -.26, .02, a, b, z1 - .12, z1 - .119, tint=TRIM)
        for y in posts: bar(t, -.27, .03, y - .2, y + .2, z0 + .12, z1 - .1, tint=TRIM, back=True)
        for y0, y1 in zip(posts, posts[1:]):
            g = (y0 + .2, y1 - .2)
            if FAR: face(t, -.10, *g, z0 + .13, z1 - .12, tint=mul(TRIM, .55)); continue
            k = round((g[1] - g[0]) / .215)
            for j in range(k): lathe(t, [(.062, 0), (.034, .08), (.066, .24), (.030, .50), (.058, .57), (.058, .651)], (-.12, g[0] + (j + .5) * (g[1] - g[0]) / k, z0 + .13), 'stone', 5, TRIM)
    run_(m, 0, E, (.2, 4.58, 8.61, E - .2)); side(m, lambda t, n: run_(t, .25, n, (.2, 3.72, 6.95, 10.25, 13.55, n - .2)))
    R = [(-1.0, 30.3), (-1.45, 33.35), (-2.6, 34.7)]; moulding(m, PATH, R, 'matt', ZINC, False); seams(m, PATH, R, .60); k = 1.93 / 17.45; back = END[0] - .6
    plate(m, [(-2.6, 0), (-2.6, E - 2.35), (END[0], E - 2.6 + 17.45 * k), (back, 0)], 34.7, 'matt', ZINC); bar(m, -13.5, -4.2, 1.6, 9.6, 34.6, 36.4, 'matt', (.42, .41, .39), True)       # upper block: from the laser only
    G = (.56, .53, .48); m.add([(back, 0, FOOT), (0, 0, FOOT), (0, 0, 30.2), (-1.0, 0, 30.3), (-1.45, 0, 33.35), (-2.6, 0, 34.7), (back, 0, 34.7)], [[0, 1, 2, 3, 4, 5, 6]], 'plain', tint=G); m.add([(END[0], END[1], FOOT), (back, 0, FOOT), (back, 0, 34.7), (END[0], END[1] - 2.6, 34.7), (END[0], END[1], 30.3)], [[0, 1, 2, 3, 4]], 'plain', tint=G)
    def row(t, cs): [dormer(t, c, 1.55, 30.3, 33.05, 1.08, 2.6, (1.05, 31.0, 32.75), TRIM, .22, SASH, 'paint') for c in cs]
    row(m, C); side(m, lambda t, n: row(t, SC))
def small(m):
    if FAR: return
    bar(m, .05, .07, .62, 1.62, 10.14, 10.46, 'paint', (.34, .35, .34), b=.004); bar(m, 0, .02, 11.62, 11.80, 10.86, 11.06, 'paint', (.5, .5, .48)); side(m, lambda t, n: bar(t, 0, .025, .80, 1.42, 12.75, 13.12, b=.006, tint=(.66, .65, .61)))
def blank(m): side(m, lambda t, n: (bar(t, .06, .86, .28, .34, 12.42, 13.10, 'paint', (.72, .72, .70), True), FAR or [bar(t, 0, .1, .29, .33, z, z + .03, 'paint', BLACK) for z in (12.55, 12.95)]))
def names(m):
    """COS over the doors and on the small square sign round the corner; the blank plates and sign belong to the house."""
    if FAR: return
    INK = (.045, .042, .038); [lettering(m, 'COS', y, 13.06, k, -.155, 'Arial.ttf', INK, 1.25) for y, k in ((C[1] - .12, .98), (C[2], .56))]; side(m, lambda t, n: [lettering(t, 'COS', c, 13.08, .56, -.155, 'Arial.ttf', INK, 1.25) for c in SC[:3]]); lettering(m, 'COS', E + .47, 12.70, .52, -.262, 'Arial.ttf', INK, 1.2)
def stains(m):
    def f(t, x0, x1): [(runs(t, .008, x0, x1, b, .5), runs(t, .134, x0, x1, b + .36, .12)) for b in BANDS]; runs(t, .008, x0, x1, 29.7, .6); runs(t, .054, x0, x1, 10.68, .5)
    def g(t, cs, foot):                                                            # long streaks below both ends of every sill, dirt on the foot
        for k, q in enumerate(FL):
            for c in cs:
                for s in (-1, 1): w = RND.uniform(.14, .32); runs(t, .011 + .001 * RND.integers(3), c + s * .62 - w, c + s * .62 + w, BANDS[k] + .01, RND.uniform(1.0, 1.9))
    g(m, C, 0); side(m, lambda t, n: (g(t, SC, 0), runs(t, .057, SP, SE, 10.6, .8))); runs(m, .057, PIERS[0][1], PIERS[1][0], 10.6, .9); f(m, PIERS[0][1], PIERS[1][0]); side(m, lambda t, n: f(t, SP, SE)); [(runs(m, .060, a, b, z, 1.5)) for a, b in PIERS for z in (29.7, 21.9, 14.0)]; side(m, lambda t, n: [runs(t, .060, 0, SP, z, 1.5) for z in (29.7, 21.9, 14.0)])

PARTS = dict(front=[front], side=[flank], rails=[rails], stone=[stone], crown=[crown], things=[small, blank], runs=[stains]); FARPARTS = dict(far=[front, flank, stone, crown, blank]); BRANDS = dict(cos=[names])
CAMS = dict(front=((26., 6.6, 11.3), (0, 6.6, 21.), 26), corner=((20., 31., 11.3), (-3., 9.5, 20.5), 25), close=((6.5, 6.2, 11.4), (0, 6.8, 13.2), 22), up=((9., 9., 11.3), (0, 7., 19.), 24))
PHOTOS = dict(photo=(34.8248, -8.4082, 10.1893, 0.0364, 0.0923, 0.0031, 1386.8591, 1920, 1283), photo2=(31.5465, 48.3259, 11.8372, -1.1866, 0.0413, 0.0128, 1519.7382, 1920, 1440)); BLOCKS = [(-20, -.1, -20, -.05, 6, 27.3, (.60, .42, .02)), (-22, -1., 20.5, 40, 6, 30., (.62, .60, .56))]
EYES = ((3., 3., 11.5), (3., 11., 11.5), (12., 6., 11.5), (3., 19., 11.6), (15., 28., 11.5), (22., -12., 11.5), (50., 6., 12.), (30., 30., 34.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 13.1, 10., 34.))
