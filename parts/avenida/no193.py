# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 193 (191 on the map), the small cream palace with the corner tower, as in 2022. Measures, sources, guesses: no193.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no193.py -- --shot photo,photo2,front,close --ev .6        no193.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -42.63 + o), y = s - 587.15 (northwards, to the right seen from the avenue), z up. Every wall is drawn flat and then stood on its plan line (WALLS): t = metres from its left end seen from outside."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('no193', 'west', 587.15, 42.63)
S0, C0, C1, C2, N1 = (-18.93, -.12), (0, 0), (0, 15.09), (-3.83, 18.80), (-19.10, 18.70); BACK = tuple((np.array(S0) + N1) / 2)
WALLS = dict(south=(S0, C0), front=(C0, C1), corner=(C1, C2), north=(C2, N1)); LEN = {k: math.dist(*w) for k, w in WALLS.items()}; PATH = [S0, C0, C1, C2, N1]; ROUND = [BACK, *PATH, BACK]
M_, NM, CM = 7.62, 7.72, LEN['corner'] / 2; FOOT, TOP = 27.6, 39.45
CREAM, LIME, SLATE, IRON_, SASH, OAK, PIPE = (.665, .570, .345), (.580, .540, .455), (.058, .050, .046), (.016, .016, .017), (.73, .72, .67), (.095, .050, .028), (.47, .455, .40); S = dict(tint=LIME)
WORN = weather(193, CREAM, (.680, .620, .445), (.31, .265, .18), 31.2, [34.7, 38.75, 39.3]); WORNL = weather(195, LIME, (.62, .59, .52), (.30, .27, .215), 28.5, [30.6])
n_ = lambda a, b: (np.array(b, float) - a) / math.dist(a, b); D = n_(C1, C2); OUT = np.array((D[1], -D[0]))                       # along the cut corner, and out of it
TW = [tuple(np.array(C1) + D * a - OUT * b) for a, b in ((.32, 5.1), (.32, .30), (5.12, .30), (5.12, 5.1))]; TB = tuple((np.array(TW[0]) + TW[3]) / 2); TWR = [TB, *TW, TB]      # tower: a square standing on the cut corner
assert abs(np.linalg.det([D, -OUT]) - 1) < 1e-6 and abs(math.dist(TW[1], TW[2]) - 4.80) < 1e-6, 'tower plan is wrong'
def wall_(m, k, f): return on(m, *WALLS[k], f)
def pave(k, t): a, b = (np.array(p, float) for p in WALLS[k]); p = a + n_(a, b) * t + np.array((n_(a, b)[1], -n_(a, b)[0])) * .6; return pav(p[1], p[0])
def oval(c, z, w, h, n=None): n = n or L(24, 10); return [(c + w / 2 * math.cos(a), z + h / 2 * math.sin(a)) for a in np.linspace(0, 2 * PI, n + 1)[:-1]]
# openings: middle, width, foot, springing, kind (b round head, s bent head, r straight)
TWIN = [(c + s * .56, .86, 31.52, 33.56, 's') for c in (M_ - 4.55, M_ + 4.55) for s in (-1, 1)]; ARC = [(M_ + s * 1.725, .97, 31.52, 33.56, 'b') for s in (-1, 0, 1)]
UP = [(M_ + s * 4.52, 1.0, 36.06, 37.38, 'b') for s in (-1, 1)]; PAIR = [(M_ + .05 + s * 1.02, .95, 35.44, 37.37, 'b') for s in (-1, 1)]
NLOW = [(3.12, 1.05, 31.52, 34.0, 'r'), (12.35, 1.05, 31.52, 34.0, 'r')]; NARC = [(NM + s * .72, .95, 31.52, 33.55, 'b') for s in (-1, 1)]; NUP = [(c, .95, 36.06, 37.45, 'b') for c in (3.12, 12.35)]; NPAIR = [(NM + s * .72, .95, 35.44, 37.40, 'b') for s in (-1, 1)]
DOOR, OVER = (CM, 1.50, 29.87, 33.40, 'r'), (CM, 1.10, 35.44, 38.42, 'r'); SOUTH = [(t, 1.05, a, b, 'r') for t in (3.6, 8.2, 12.6, 16.6) for a, b in ((31.6, 33.9), (36.06, 38.2))]
HOLES = dict(south=SOUTH, front=TWIN + ARC + UP + PAIR, corner=[DOOR, OVER], north=NLOW + NARC + NUP + NPAIR); VENTS = dict(front=[(c, .90, 29.0, 29.82) for c in (2.32, 3.45, 11.55, 12.68)], north=[(3.2, 1.05, 29.72, 30.25), (12.5, 1.05, 30.22, 30.45)], south=[], corner=[])
def line_(q, g=0.):
    c, w, a, b, k = q; w += 2 * g; return bow(c, w, a - g * 0, b) if k == 'b' else segment(c, w, a, b, .17 + g * .5) if k == 's' else rect(c, w, a, b + g)
def walls(m):
    for k in WALLS:
        def f(t, n):
            if FAR: face(t, 0, 0, n, FOOT, 30.9, tint=LIME); face(t, 0, 0, n, 30.9, TOP, 'plain', CREAM); return
            low = [line_(q) for q in HOLES[k] if q[2] < 30.9]; vents = [rect(*q) for q in VENTS[k]]
            pane(t, [(0, FOOT), (n, FOOT), (n, 30.9), *([(DOOR[0] + .75, 30.9), (DOOR[0] + .75, 29.87), (DOOR[0] - .75, 29.87), (DOOR[0] - .75, 30.9)] if low else []), (0, 30.9)], vents, 0, 'plain', LIME); wear(t, LIME, WORNL, .6); hs = [line_(q) for q in HOLES[k] if q[2] > 30.9]
            pane(t, [(0, 30.9), *([(DOOR[0] - .75, 30.9), (DOOR[0] - .75, 33.4), (DOOR[0] + .75, 33.4), (DOOR[0] + .75, 30.9)] if low else []), (n, 30.9), (n, 35.), (0, 35.)], [h for h in hs if h[0][1] < 35], 0, 'plain', CREAM); pane(t, [(0, 35.), (n, 35.), (n, TOP), (0, TOP)], [h for h in hs if h[0][1] > 35], 0, 'plain', CREAM); wear(t, CREAM, WORN, .7)
            grooves(t, 0, 0, n, np.arange(28.6, 30.6, .5), [(c - w / 2, c + w / 2, a - .1, b + .1) for c, w, a, b in VENTS[k]] + ([(DOOR[0] - 1.1, DOOR[0] + 1.1, 28, 31)] if low else []), LIME, .009, 1.35, .80)
            for v, (c, w, a, b) in zip(vents, VENTS[k]): hole(t, v, 0, -.12, tint=mul(LIME, .7)); pane(t, v, [], -.12, 'paint', (.012,) * 3); [bar(t, -.09, -.07, c + w * (i / 9 - .5) - .012, c + w * (i / 9 - .5) + .012, a, b, 'paint', IRON_) for i in range(1, 9)]; [bar(t, -.075, -.06, c - w / 2, c + w / 2, z - .012, z + .012, 'paint', IRON_) for z in np.linspace(a, b, 5)[1:-1]]
        wall_(m, k, f)
    m.add([(*N1, FOOT), (*S0, FOOT), (*S0, TOP), (*N1, TOP)], [[0, 1, 2, 3]], 'plain', tint=mul(CREAM, .85))
def courses(m):
    """Mouldings all round, corner strips, downpipes."""
    prof = [(0, 30.60), (.05, 30.62), (.14, 30.72), (.14, 30.81), (.05, 30.92), (.05, 31.30), (.13, 31.37), (.13, 31.46), (0, 31.50)]; p = np.array(C1) + D * (DOOR[0] - .98), np.array(C1) + D * (DOOR[0] + .98)
    for q in ([S0, C0, C1, tuple(p[0])], [tuple(p[1]), C2, N1]): moulding(m, q, prof if not FAR else [(0, 30.6), (.14, 30.75), (.05, 30.92), (.13, 31.46), (0, 31.5)], tint=mul(LIME, .97))
    moulding(m, PATH, [(0, 34.70), (.05, 34.72), (.05, 34.94), (.16, 35.04), (.16, 35.11), (.04, 35.16), (.04, 35.40), (0, 35.42)] if not FAR else [(0, 34.7), (.16, 35.04), (.04, 35.16), (0, 35.42)], tint=mul(LIME, .97)); FAR or moulding(m, PATH, [(0, 38.74), (.06, 38.77), (.06, 38.84), (0, 38.87)], **S)
    moulding(m, ROUND, [(0, 39.16), (.07, 39.18), (.10, 39.30), (.40, 39.38), (.50, 39.48), (.50, 39.60), (.60, 39.70), (.60, 39.79), (.52, 39.80), (-.60, 39.90)] if not FAR else [(0, 39.16), (.50, 39.45), (.60, 39.79), (-.6, 39.9)], tint=mul(LIME, .72), caps=False)
    a = lambda k, t: tuple(np.array(WALLS[k][0]) + n_(*WALLS[k]) * t); n = LEN['north']
    for q in ([a('south', LEN['south'] - .9), C0, a('front', 1.22)], [a('front', 13.92), C1, a('corner', .84)], [a('corner', 4.44), C2, a('north', 1.15)], [a('north', n - 1.1), N1]):
        for z0, z1 in ((31.5, 34.70), (35.42, 38.74)): moulding(m, q, [(0, z0), (.07, z0), (.07, z1), (0, z1)], **S)
        FAR or moulding(m, q, [(0, FOOT), (.06, FOOT), (.06, 30.60), (0, 30.6)], **S); FAR or moulding(m, q, [(.07, 38.5), (.10, 38.53), (.10, 38.6), (.07, 38.62)], **S)
        if FAR: continue
        for z0, z1 in ((31.5, 34.7), (35.42, 38.5)): moulding(m, q, [(.072, z) for z in (z0, z1)], tint=LIME, caps=False); [moulding(m, q, [(.0745, z - .005), (.0745, z + .005)], tint=mul(LIME, .5), caps=False) for z in np.arange(z0 + .55, z1 - .1, .55)]
    if FAR: return
    for k, t in (('front', 1.38), ('front', 13.76), ('north', 1.32), ('north', n - 1.3)):
        def f(q, _, t=t, k=k): z = pave(k, t) - .05; tube(q, [(.12, t, z), (.12, t, 30.45), (.24, t, 30.65), (.24, t, 31.45), (.12, t, 31.65), (.12, t, 34.55), (.25, t, 34.8), (.25, t, 35.4), (.13, t, 35.6), (.13, t, 38.9)], .055, 'paint', 8, tint=PIPE); lathe(q, [(.06, 0), (.09, .08), (.08, .16), (.14, .24), (.14, .30)], (.13, t, 38.9), 'paint', 9, PIPE); [lathe(q, [(.055, 0), (.07, .02), (.07, .07), (.055, .09)], (.12, t, h), 'paint', 8, PIPE) for h in (29.6, 32.2, 33.8, 36.4, 37.9)]
        wall_(m, k, f)
    for k, ts in (('front', (.28, .95, 14.15, 14.8)), ('corner', (.3, .68, 4.6, 4.98)), ('north', (.3, .85))): wall_(m, k, lambda q, _: [console(q, t, .16, 38.87, 39.32, .02, .40, LIME, False) for t in ts])
def scroll(t, c, z, w, h, o, tint):
    """Carved leaf scrolls either side of a bud."""
    for s in (-1, 1):
        p = [(o + .012, c + s * (w * .06 + w * .30 * u), z + h * .32 * math.sin(u * 4.4)) for u in np.linspace(0, 1, 8)]; e = p[-1]; r = h * .24; p += [(o + .012, e[1] + s * r * (1 - k) * math.sin(a), e[2] + r * (1 - k) * (1 - math.cos(a)) * .9) for k, a in zip(np.linspace(.0, .7, 9)[1:], np.linspace(0, 5.6, 9)[1:])]
        tube(t, p, [.026] * 8 + [.022] * 8, 'stone', 5, tint=tint)
        for u in (.25, .5, .75, 1.): y = c + s * (w * .06 + w * .30 * u); b = z + h * .32 * math.sin(u * 4.4); [ball(t, (o + .006, y + s * .03, b + q * h * .17), (.022, w * .035, h * .11), 'stone', 6, 4, tint) for q in (-1, 1)]
    ball(t, (o + .01, c, z), (.035, h * .16, h * .30), 'stone', 7, 5, tint)
def shell(t, c, z, r, tint=LIME, o=.04): FAR or [ball(t, (o, c + r * .55 * math.sin(a), z + r * .55 * math.cos(a)), (.03, r * .14 + r * .3 * abs(math.sin(a)), r * .14 + r * .32 * math.cos(a)), 'stone', 6, 4, tint) for a in np.linspace(-1.35, 1.35, 5)]
def fluted(t, c, w, z0, z1, o, tint=LIME):
    bar(t, 0, o, c - w / 2, c + w / 2, z0, z1, tint=tint, b=.01); bar(t, 0, o + .04, c - w / 2 - .035, c + w / 2 + .035, z1 - .07, z1, tint=tint); FAR or [face(t, o + .002, c + w * k - .012, c + w * k + .012, z0 + .06, z1 - .12, tint=mul(tint, .5)) for k in (-.3, -.1, .1, .3)]
def pillar(t, c, w, z0, z1, o, cap=.8, tint=LIME):
    if FAR: face(t, o, c - w / 2, c + w / 2, z0, z1, tint=tint); return
    bar(t, 0, o, c - w / 2, c + w / 2, z0, z1 - cap, tint=tint, b=.008); bar(t, 0, o + .03, c - w / 2 - .03, c + w / 2 + .03, z0, z0 + .16, tint=tint); bar(t, 0, o + .03, c - w / 2 - .03, c + w / 2 + .03, z1 - cap - .06, z1 - cap, tint=tint); fluted(t, c, w, z1 - cap, z1, o, tint)
def surround(t, qs, a, b, z0, z1, o=.05):
    """Stone field round one or more openings, and their inner faces."""
    if FAR: face(t, .012, a, b, z0, z1, tint=LIME)
    else: slab(t, rect((a + b) / 2, b - a, z0, z1), [line_((c, w, max(p, z0 + .004), q, k)) for c, w, p, q, k in qs], 0, o, 'stone', LIME, back=False)
def arches(t, qs, o, r=.13):
    if FAR: return
    for c, w, _, zs, k in qs: p = bow(c, w + 2 * r, zs, zs)[0:]; i = bow(c, w, zs, zs); n = len(p); t.add([(o, *q) for q in i] + [(o + .045, *q) for q in i] + [(o + .045, *q) for q in p] + [(o, *q) for q in p], [[j * n + e, (j + 1) * n + e, (j + 1) * n + e + 1, j * n + e + 1] for j in range(3) for e in range(n - 1)], 'stone', tint=LIME)
def casement(t, q, sash=SASH, deep=-.24, zt=None, room=False):
    c, w, a, b, k = q; h = line_(q); top = max(z for _, z in h); zt = zt or (b - .12 if k != 'r' else b - .55)
    if FAR: pane(t, h, [], .025, 'paint', sash); [face(t, .035, c + s * w / 4 - w * .17, c + s * w / 4 + w * .17, a + .1, zt - .05, 'paint' if room else 'glass', (.21, .17, .115) if room else STONE) for s in (-1, 1)]; pane(t, line_((c, w * .8, zt + .06, b, k)) if k != 'r' else rect(c, w * .8, zt + .06, b - .08), [], .035, 'glass'); return
    hole(t, h, .0, deep, tint=mul(LIME, .97))
    if room: border(t, h, deep, .065, .07, sash); leaves(t, c, w - .11, a + .03, zt - .04, deep, sash, (), .055, .11, .10, .055); bar(t, deep, deep + .085, c - w / 2, c + w / 2, zt - .045, zt + .045, 'paint', sash)
    else: shut(t, c, w, a, top, deep, sash, zt, (), .12, h, .9)
def pierced(t, a, b, z0, z1, o, n, cross=False):
    """Stone panel cut through: a row of rings, or of crosses with leaf-shaped holes."""
    if FAR: face(t, o, a, b, z0, z1, tint=mul(LIME, .62)); return
    w = (b - a) / n; h = z1 - z0; hs = []
    for i in range(n):
        c, z = a + w * (i + .5), (z0 + z1) / 2
        if cross: hs += [oval(c + math.cos(e) * w * .27, z + math.sin(e) * h * .27, w * (.42 if j % 2 == 0 else .25), h * (.27 if j % 2 == 0 else .42), 8) for j, e in enumerate(np.arange(4) * PI / 2)]
        else: hs += [oval(c, z, w * .66, h * .72, 14)]; hs += [oval(a + w * i, z + s * h * .33, w * .20, h * .20, 6) for s in (-1, 1)] if i else []
    slab(t, rect((a + b) / 2, b - a, z0, z1), hs, o - .10, o, 'stone', mul(LIME, .95))
def balcony(t, a, b, o, posts, n, cross=False, solid=False, cons=(), con=(34.42, 35.02)):
    k = mul(LIME, .80); ledge(t, a, b, o - .1, [(0, 35.0), (.03, 35.10), (.10, 35.16), (.10, 35.24), (.18, 35.30), (.18, 35.40), (.10, 35.43)] if not FAR else [(0, 35.), (.18, 35.3), (.1, 35.43)], tint=k); z0, z1 = 35.43, 36.10
    def row(q, a, b, ps, w=.26):
        bar(q, -.16, .02, a, b, z0, z0 + .07, tint=k, back=True); bar(q, -.18, .04, a - .02, b + .02, z1 - .11, z1, tint=mul(LIME, .72), back=True, b=.01); [bar(q, -.15, .0, p - w / 2, p + w / 2, z0 + .07, z1 - .11, back=True, **S) for p in ps]; [bar(q, -.12, -.04, x + w / 2, y - w / 2, z0 + .07, z1 - .11, tint=mul(LIME, .8), back=True) if solid else pierced(q, x + w / 2, y - w / 2, z0 + .07, z1 - .11, -.03, n, cross) for x, y in zip(ps, ps[1:])]
    on(t, (o, a), (o, b), lambda q, w: row(q, 0, w, [x - a for x in posts])); [on(t, *e, lambda q, w: (bar(q, -.18, .04, 0, w, z1 - .11, z1, tint=mul(LIME, .72), back=True), bar(q, -.12, -.03, 0, w - .15, z0, z1 - .11, tint=k, back=True) if solid or FAR else pierced(q, .02, w - .15, z0 + .02, z1 - .11, -.03, 1, cross))) for e in (((0, a), (o, a)), ((o, b), (0, b)))]
    [console(t, c, .22, *con, .05, o * .86, mul(LIME, .85)) for c in cons]
def front(m):
    def f(t, n):
        for c in (M_ - 4.55, M_ + 4.55):                                          # two lights under a broken gable
            qs = [q for q in TWIN if abs(q[0] - c) < 1]; surround(t, qs, c - 1.17, c + 1.17, 31.5, 34.02); [casement(t, q, zt=33.36, room=True) for q in qs]
            for s in (-1, 1): pillar(t, c + s * 1.13, .15, 31.5, 34.16, .09, .4); p = [(c + s * (1.27 - .97 * u), 34.20 + .40 * math.sin(u * 1.45)) for u in np.linspace(0, 1, L(9, 3))]; [band(t, p[::s and -s], w, e, 'stone', mul(LIME, k)) for w, e, k in ((.13, .11, 1.), (.06, .19, .9))]; FAR or [band(t, [(q[0] + y, q[3] + z + .10) for y, z in ((-.46, -.02), (-.25, .13), (0, .17), (.25, .13), (.46, -.02))], .07, .10, 'stone', LIME) for q in qs]
            if not FAR:
                bar(t, 0, .13, c - .07, c + .07, 31.5, 31.78, **S); lathe(t, [(.055, 0), (.075, .05), (.045, .12), (.06, .5), (.05, 1.05), (.075, 1.12), (.05, 1.2)], (.09, c, 31.78), 'stone', 8, LIME); bar(t, 0, .16, c - .09, c + .09, 33.0, 33.28, b=.02, **S); lathe(t, [(.03, 0), (.10, .12), (.05, .2), (.09, .32), (.07, .7), (.12, .82), (.08, .9), (.09, 1.12)], (.09, c, 33.28), 'stone', 8, LIME); ball(t, (.13, c, 34.60), (.115, .105, .15), 'stone', 10, 8, LIME); ball(t, (.09, c, 34.68), (.12, .15, .11), 'stone', 9, 6, mul(LIME, .92)); [tube(t, [(.05, c + s * .12, 34.0), (.06, c + s * .26, 34.12), (.06, c + s * .30, 34.30), (.05, c + s * .20, 34.36)], .03, 'stone', 5, tint=LIME) for s in (-1, 1)]
        surround(t, ARC, M_ - 2.75, M_ + 2.75, 31.5, 34.70, .04); [casement(t, q, zt=33.40, room=True) for q in ARC]; arches(t, ARC, .04); P4 = [M_ + 1.725 * k for k in (-1.5, -.5, .5, 1.5)]
        [pillar(t, c, .27, 31.5, 34.34, .13, .84) for c in P4]; FAR or [scroll(t, q[0], 34.50, 1.25, .28, .05, mul(LIME, .95)) for q in ARC]; balcony(t, M_ - 2.92, M_ + 2.92, .85, [M_ - 2.76, M_ - .92, M_ + .92, M_ + 2.76], 4, cons=P4)
        c = M_ + .05; surround(t, PAIR, c - 2.02, c + 2.02, 35.42, 38.22); [casement(t, q, zt=37.24) for q in PAIR]; arches(t, PAIR, .05); [pillar(t, c + 1.86 * k, .26, 35.42, 37.42, .11, .1) for k in (-1, 0, 1)]; [console(t, c + 1.86 * k, .20, 37.44, 38.22, .05, .46, LIME) for k in (-1, 0, 1)]; pediment(t, c, 3.62, 38.20, .58, .50, LIME, base=.14); shell(t, c, 39.04, .26, o=.42); FAR or scroll(t, c, 38.52, 1.9, .22, .06, LIME)
        for q in UP:
            c = q[0]; casement(t, q, zt=37.26); FAR or (ring(t, line_(q)[1:-1], line_(q, .17)[1:-1], 0, .055, **S), shell(t, c, 38.12, .24)); hoodmould(t, c, 1.72, 35.90, .17, .13, LIME); bar(t, 0, .035, c - .78, c + .78, 35.42, 35.92, **S); FAR or scroll(t, c, 35.66, 1.35, .40, .035, LIME)
        if not FAR:
            for z, g in ((33.36, [(M_ - 5.85, M_ - 3.25), (M_ - 2.75, M_ + 2.75), (M_ + 3.25, M_ + 5.85)]), (37.30, [(M_ - 5.2, M_ - 3.84), (M_ - 1.97, M_ + 2.07), (M_ + 3.84, M_ + 5.2)])):
                x = 1.22
                for a, b in g + [(13.92, 14)]: a - x > .05 and moulding(t, [(0, x), (0, a)], [(0, z - .05), (.035, z - .035), (.035, z + .02), (.05, z + .04), (0, z + .06)], **S); x = b
    wall_(m, 'front', f)
def corner(m):
    def f(t, n):
        c = CM; q = line_(DOOR)
        if FAR: pane(t, q, [], .015, 'paint', OAK); face(t, .02, c - .72, c + .72, 32.45, 33.36, 'paint', IRON_)
        else:
            hole(t, q, 0, -.38, foot=False, **S); face(t, -.38, c - .75, c + .75, 29.87, 33.4, 'paint', OAK); bar(t, -.38, -.30, c - .75, c + .75, 32.36, 32.50, 'paint', OAK); bar(t, -.38, -.31, c - .035, c + .035, 29.87, 32.36, 'paint', mul(OAK, 1.15)); face(t, -.375, c - .72, c + .72, 32.5, 33.38, 'paint', (.012, .012, .012)); [tube(t, [(-.34, c + k * .20 + .085 * math.cos(a), 32.94 + .36 * math.sin(a)) for a in np.linspace(0, 2 * PI, 13)], .012, 'paint', 4, tint=IRON_) for k in (-3, -2, -1, 0, 1, 2, 3)]
            for s in (-1, 1):
                y = c + s * .39
                for a, b in ((30.02, 30.62), (30.70, 31.62), (31.70, 32.26)): K_ = panel; __import__('kit').panel(t, -.38, y - .28, y + .28, a, b, .05, 'paint', mul(OAK, 1.1))
            ball(t, (-.27, c + .09, 31.0), (.035,) * 3, 'metal', 8, 6, BRASS)
        for i in range(4): bar(t, -.38, .12 + .29 * i, c - .95 - .27 * i, c + .95 + .27 * i, FOOT if i == 3 or FAR else 28.9, 29.87 - .205 * i, tint=mul(LIME, .92), b=.015)
        for s in (-1, 1):
            e = c + s * 1.30; pillar(t, e, .42, 31.5, 34.36, .13, .72); bar(t, 0, .19, e - .27, e + .27, FOOT, 30.62, **S); bar(t, 0, .17, e - .25, e + .25, 30.62, 31.5, **S); bar(t, 0, .12, c + s * .93 - .16, c + s * .93 + .16, 29.6, 33.5, **S); FAR or [face(t, .172, e + k * .05 - .014, e + k * .05 + .014, 31.40, 31.47, tint=mul(LIME, .4)) for k in range(-3, 4)]; FAR or bar(t, .06, .085, c + s * 2.18 - .27, c + s * 2.18 + .27, 31.72, 32.14, tint=mul(LIME, 1.1), b=.008)
        hoodmould(t, c, 2.15, 33.50, .22, .16, LIME)
        for s in (-1, 1): p = [(c + s * 1.17, 33.72), (c + s * .30, 34.22)]; [band(t, p[::-s], w, o, 'stone', LIME) for w, o in ((.13, .12), (.06, .22))]
        FAR or (ball(t, (.10, c, 34.0), (.10, .25, .34), 'stone', 12, 8, LIME), ring(t, oval(c, 34.0, .42, .58), oval(c, 34.0, .62, .80), .05, .15, **S), [tube(t, [(.10, c + s * .28, 33.75), (.13, c + s * .40, 33.95), (.12, c + s * .30, 34.15), (.10, c + s * .36, 34.32)], .04, 'stone', 5, tint=LIME) for s in (-1, 1)])
        balcony(t, c - 1.72, c + 1.72, .82, [c - 1.57, c + 1.57], 4, True, cons=(c - 1.36, c, c + 1.36)); surround(t, [OVER], c - .78, c + .78, 35.42, 38.66); casement(t, OVER, zt=37.84)
        for s in (-1, 1): bar(t, 0, .10, c + s * .84 - .10, c + s * .84 + .10, 35.42, 37.75, **S); console(t, c + s * .84, .19, 37.72, 38.62, .05, .26, LIME, False)
        pediment(t, c, 2.1, 38.62, .34, .32, LIME, base=.13); FAR or tube(t, [(.60, c + .32, 35.2), (1.35, c + .38, 40.2)], [.055, .035], 'paint', 8, True, (.72, .72, .70))
    wall_(m, 'corner', f)
def north(m):
    def f(t, n):
        for q in NLOW: c = q[0]; surround(t, [q], c - .72, c + .72, 31.5, 34.2); casement(t, q, zt=33.42); hoodmould(t, c, 1.35, 34.2, .13, .11, LIME); FAR or (ball(t, (.06, c, 34.52), (.07, .16, .17), 'stone', 9, 6, LIME), [tube(t, [(.04, c + s * .10, 34.62), (.05, c + s * .28, 34.55), (.04, c + s * .33, 34.4)], .035, 'stone', 5, tint=LIME) for s in (-1, 1)])
        a, b = NM - 1.72, NM + 1.72; surround(t, NARC, a, b, 31.5, 34.7); [casement(t, q, zt=33.40) for q in NARC]; arches(t, NARC, .05); pillar(t, NM, .20, 31.5, 33.6, .1, .3)
        for i, z in enumerate(np.arange(31.5, 34.2, .30)): FAR or [bar(t, .05, .12, *sorted((e, e + s * (.42 if i % 2 else .30))), z + .015, z + .285, b=.012, **S) for e, s in ((a, 1), (b, -1))]
        balcony(t, NM - 2.0, NM + 2.0, .80, [NM - 1.84, NM, NM + 1.84], 1, solid=True, cons=(a + .15, b - .15)); surround(t, NPAIR, NM - 1.6, NM + 1.6, 35.42, 38.22); [casement(t, q, zt=37.26) for q in NPAIR]; arches(t, NPAIR, .05); [pillar(t, NM + 1.44 * k, .24, 35.42, 37.42, .11, .1) for k in (-1, 0, 1)]; [console(t, NM + 1.44 * k, .2, 37.44, 38.22, .05, .46, LIME, False) for k in (-1, 1)]; pediment(t, NM, 3.3, 38.2, .5, .5, LIME, base=.14); shell(t, NM, 38.98, .28, o=.42)
        for q in NUP: c = q[0]; casement(t, q, zt=37.32); FAR or (ring(t, line_(q)[1:-1], line_(q, .16)[1:-1], 0, .055, **S), shell(t, c, 38.15, .22), scroll(t, c, 35.66, 1.2, .38, .035, LIME)); hoodmould(t, c, 1.6, 35.90, .17, .13, LIME); bar(t, 0, .035, c - .72, c + .72, 35.42, 35.92, **S)
    wall_(m, 'north', f)
def south(m):
    def f(t, n):
        for q in SOUTH: c, w, a, b, _ = q; FAR or slab(t, rect(c, w + .36, a - .1, b + .18), [rect(c, w, a, b)], 0, .05, 'stone', LIME, back=False); casement(t, q); FAR or bar(t, 0, .12, c - w / 2 - .22, c + w / 2 + .22, a - .16, a, **S)
    wall_(m, 'south', f)
TILE = lambda prof, n: [q for a, b in zip(prof, prof[1:]) for k in range(n) for q in ((a[0] + (b[0] - a[0]) * k / n + .035, a[1] + (b[1] - a[1]) * k / n), (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n - .004))]      # courses of slates, every one standing a little over the next
def inset_(path, r):
    p = np.array(path[1:-1], float); e = np.array([n_(a, b) for a, b in zip(p, np.roll(p, -1, 0))]); e = np.c_[e[:, 1], -e[:, 0]]; g = np.roll(e, 1, 0); return [tuple(a + (u + v) / (1 + u @ v) * r) for a, u, v in zip(p, g, e)]
MAN = [(-.30, 39.88), (-1.55, 41.25), (-3.0, 42.35)]
def eye(t, c, z, w, h, d, back, tint=SLATE):
    """Round window in the roof under a zinc hood."""
    if FAR: slab(t, oval(c, z, w, h, 6), [], -back, -d, 'matt', tint, back=False); pane(t, oval(c, z, w * .66, h * .60, 6), [], -d + .02, 'paint', (.35, .35, .34)); return
    i = oval(c, z, w * .72, h * .66); slab(t, oval(c, z, w, h), [i], -back, -d, 'matt', tint, back=False); ring(t, oval(c, z, w * .80, h * .76), oval(c, z, w * 1.04, h * 1.05), -d, -d + .07, 'matt', mul(tint, .8)); hole(t, i, -d, -d - .12, 'matt', mul(tint, .7)); glass(t, i, -d - .12); border(t, i, -d - .12, .07, .06, SASH); bar(t, -d - .12, -d - .05, c - .035, c + .035, z - h * .32, z + h * .32, 'paint', SASH); ball(t, (-d, c, z + h * .55), (.06, .13, .08), 'matt', 7, 5, tint)
def roof(m):
    moulding(m, ROUND, TILE(MAN, 7) if not FAR else MAN, 'matt', SLATE, False); r, z = MAN[-1]; I = inset_(ROUND, r); R1, R2 = (-10.6, 7.6, 44.9), (-10.6, 10.2, 44.9); near = [R1 if p[1] < 9 else R2 for p in I]
    for p, q, a, b in zip(I, I[1:] + I[:1], near, near[1:] + near[:1]): v = [(*p, z), (*q, z), b] + ([a] if a != b else []); m.add(v, [list(range(len(v)))], 'matt', tint=mul(SLATE, 1.25))
    if not FAR:
        moulding(m, [*[tuple((np.array(I[0]) + I[-1]) / 2)], *I, tuple((np.array(I[0]) + I[-1]) / 2)], [(-.02, z - .05), (.09, z - .02), (.09, z + .08), (-.1, z + .10)], 'matt', mul(SLATE, .75), False)
        for p, q in zip(PATH[1:3], I[1:3]): tube(m, [(p[0] - .3, p[1] + (.1 if p[1] < 1 else -.1), 39.95), (*q, z + .06)], .06, 'matt', 6, tint=mul(SLATE, .75))
    for k, cs, mid in (('front', (M_ - 3., M_ + 3.), M_ - .1), ('north', (3.0, 12.3), NM)):
        def f(t, n):
            [eye(t, c, 40.92, 1.62, 1.22, .74, 2.4) for c in cs]; dormer(t, mid, 1.35, 40.05, 41.95, .62, 2.6, (.92, 40.22, 41.62), SLATE, .16, SASH)
            FAR or (bar(t, -1.2, -.50, mid - .76, mid + .76, 41.88, 41.97, 'matt', mul(SLATE, .8), True), ball(t, (-.6, mid, 42.05), (.10, .34, .16), 'matt', 9, 6, SLATE))
        wall_(m, k, f)
    for p in (I[1], I[2]): FAR or lathe(m, [(.09, 0), (.12, .10), (.05, .22), (.05, .45), (.13, .60), (.05, .75), (.09, .95), (.03, 1.1), (.05, 1.25), (.01, 1.6)], (*p, z + .05), 'matt', 8, IRON_)
def tower(m):
    A = (39.6, 45.0); stone_ = lambda t, n: [bar(t, 0, .035, *q, 39.75, 44.42, **S) for q in ((0, .80), (n - .80, n))]
    for i, (a, b) in enumerate(zip(TW, TW[1:] + TW[:1])):
        def f(t, n):
            c = n / 2; q = [(c, 1.08, 40.62, 42.45, 'b')] if i == 1 else []; e = oval(c, 41.95, 1.0, 1.75) if i in (0, 2) else None; hs = [line_(x) for x in q] + ([e] if e else [])
            pane(t, rect(c, n, *A), hs if not FAR else [], 0, 'plain', CREAM); wear(t, CREAM, WORN2, .7); stone_(t, n)
            if i == 3: return
            if q: FAR or ring(t, hs[0], line_(q[0], .20), 0, .06, **S); casement(t, q[0], zt=42.28); hoodmould(t, c, 1.85, 40.46, .15, .12, LIME); bar(t, 0, .06, c - .80, c + .80, 39.85, 40.48, **S); FAR or scroll(t, c, 40.17, 1.3, .40, .06, LIME)
            else:
                if FAR: pane(t, e, [], .02, 'glass')
                else: hole(t, e, 0, -.2, **S); ring(t, e, oval(c, 41.95, 1.34, 2.10), 0, .06, **S); glass(t, e, -.2); border(t, e, -.2, .06, .06, SASH); bar(t, -.2, -.13, c - .46, c + .46, 41.85, 41.95, 'paint', SASH)
            for s in (-1, 1): console(t, c + s * .92, .20, 42.15, 43.55, .0, .58, LIME, False); FAR or bar(t, 0, .09, c + s * .92 - .11, c + s * .92 + .11, 41.75, 42.2, **S)
            pediment(t, c, 2.1, 43.55, .42, .62, LIME, base=.14); FAR or ball(t, (.12, c, 43.36), (.13, .11, .20), 'stone', 8, 6, LIME)
        on(m, a, b, f)
    moulding(m, TWR, [(0, 44.36), (.05, 44.38), (.05, 44.48), (.02, 44.5), (.02, 44.82), (.10, 44.88), (.24, 44.98), (.24, 45.10), (.30, 45.16), (.30, 45.22), (-.25, 45.30)] if not FAR else [(0, 44.7), (.26, 44.98), (.30, 45.22), (-.25, 45.3)], tint=mul(LIME, .95), caps=False)
    pr = [(-.05, 45.26), (-.58, 45.95), (-1.02, 47.6), (-1.48, 49.60)]; moulding(m, TWR, TILE(pr, 6) if not FAR else pr, 'matt', SLATE, False); I = inset_(TWR, pr[-1][0]); plate(m, [tuple(p) for p in I], 49.60, 'matt', SLATE); moulding(m, [tuple((np.array(I[0]) + I[-1]) / 2), *I, tuple((np.array(I[0]) + I[-1]) / 2)], [(-.02, 49.48), (.10, 49.52), (.10, 49.66), (-.1, 49.67)], 'matt', IRON_, False)
    for i, (a, b) in enumerate(zip(TW, TW[1:] + TW[:1])):
        def f(t, n):
            c = n / 2; half = [(2.50, 45.24), (2.50, 45.75), (2.64, 46.10), (2.38, 46.30), (2.16, 46.02), (1.96, 45.78), (1.52, 45.74)]; arc_ = [(1.32 * math.cos(x), 45.62 + 1.02 * math.sin(x)) for x in np.linspace(.1, PI / 2, L(8, 3))]; line = [(c + y, z) for y, z in half + arc_] + [(c - y, z) for y, z in (half + arc_)[::-1][1:]]
            slab(t, line, [], -.02, .16, 'matt', IRON_)
            if FAR: return
            band(t, [(y, z) for y, z in line[::-1]], .10, .25, 'matt', mul(IRON_, 1.5)); ball(t, (.16, c, 45.42), (.10, .24, .20), 'matt', 10, 6, mul(IRON_, 1.8))
            for x in np.linspace(.18, PI - .18, 11): tube(t, [(.18, c + .26 * math.cos(x), 45.42 + .22 * math.sin(x)), (.20, c + 1.0 * math.cos(x), 45.50 + .86 * math.sin(x))], [.02, .055], 'matt', 5, True, mul(IRON_, 2.2))
            lathe(t, [(.05, 0), (.10, .06), (.04, .14), (.13, .32), (.05, .42), (.08, .50), (.01, .62)], (.10, c, 46.62), 'matt', 7, IRON_); eye(t, c, 48.45, .78, .95, 1.10, 1.9, IRON_)
        on(m, a, b, f)
    for p, q in zip(inset_(TWR, .12), I): FAR or lathe(m, [(.12, 0), (.16, .2), (.07, .35), (.12, .5), (.04, .62), (.06, .75), (.01, .95)], (*p, 45.75), 'matt', 7, IRON_); lathe(m, [(.05, 0), (.05, .7), (.10, .78), (.04, .9), (.10, 1.12), (.03, 1.3), (.05, 1.42), (.01, 1.85)] if not FAR else [(.07, 0), (.01, 1.85)], (*q, 49.64), 'matt', L(8, 3), IRON_)
def lowered(m):
    """The two photos put the top of the tower a little lower than the first reading."""
    t = Mesh(); tower(t); t.v = [(o, y, z - .22 * min(1, max(0, (z - 40) / 4))) for o, y, z in t.v]; m.join(t)
WORN2 = weather(194, CREAM, (.690, .640, .480), (.42, .38, .28), 39.8, [44.4, 43.6])
def rooms(m):
    """Ground floor behind the avenue windows: a clothes shop, lit. shortcut: no pane in front, so no reflection; needs a clear glass material shared by the houses."""
    if FAR: return
    r = np.random.default_rng(193); T_ = ((.07, .075, .09), (.50, .45, .37), (.20, .13, .085), (.17, .18, .16), (.60, .58, .54))
    def f(t, n):
        for a, b, cs in ((M_ - 5.75, M_ - 3.35, [q[0] for q in TWIN[:2]]), (M_ - 2.5, M_ + 2.5, [q[0] for q in ARC]), (M_ + 3.35, M_ + 5.75, [q[0] for q in TWIN[2:]])):
            o, d, z0, z1 = -.245, -1.55, 31.35, 34.45; up, lo = (.90, .80, .62), (.62, .51, .36); t.add([(d, a, z0), (d, b, z0), (d, b, z1), (d, a, z1)], [[0, 1, 2, 3]], 'paint', tint=[lo, lo, up, up]); [on(t, p, q, lambda x, w: x.add([(0, 0, z0), (0, w, z0), (0, w, z1), (0, 0, z1)], [[0, 1, 2, 3]], 'paint', tint=[mul(lo, .8)] * 2 + [mul(up, .8)] * 2)) for p, q in (((o, a), (d, a)), ((d, b), (o, b)))]
            p = [(d, a), (o, a), (o, b), (d, b)]; plate(t, p, z0, 'paint', (.26, .18, .11)); plate(t, p, z1, 'paint', (.60, .57, .52), down=True); [plate(t, [(d + e - .05, c - .3), (d + e + .05, c - .3), (d + e + .05, c + .3), (d + e - .05, c + .3)], z1 - .012, 'bulb', down=True) for c in cs for e in (.18, .95)]
            for z in (32.05, 32.62, 33.19): bar(t, d + .02, d + .34, a + .12, b - .12, z - .025, z, 'paint', (.30, .19, .11), True); [bar(t, d + .05, d + .30, y - .13, y + .13, z, z + r.uniform(.05, .20), 'matt', T_[int(r.integers(5))], True) for y in np.arange(a + .35, b - .25, .36)]
            for c in cs:                                                          # tailor's dummy without a head
                k, e = T_[int(r.integers(5))], T_[int(r.integers(5))]; q, y, z = d + .85, c + .16, z0; lathe(t, [(.17, 0), (.17, .02), (.018, .03), (.018, .7)], (q, y, z), 'metal', 9, (.4, .4, .4)); v = len(t.v); lathe(t, [(.215, .62), (.20, .85), (.165, 1.0), (.135, 1.13), (.17, 1.32), (.185, 1.43), (.11, 1.52), (.045, 1.56), (.04, 1.63), (.001, 1.65)], (q, y, z), 'matt', 12, k); t.v[v:] = [(q + (u - q) * .62, s, h) for u, s, h in t.v[v:]]; [tube(t, [(q, y + s * .165, z + 1.41), (q + .02, y + s * .235, z + 1.12), (q + .10, y + s * .215, z + .88)], [.055, .045, .035], 'matt', 6, True, k) for s in (-1, 1)]; tube(t, [(q + .115 * math.cos(s), y + .19 * math.sin(s), z + .97) for s in np.linspace(2 * PI, 0, 13)], .018, 'matt', 4, tint=e)
    wall_(m, 'front', f)
def rails(m):
    """All ironwork: feet of the ground floor windows, eaves, crown of the tower."""
    if FAR: return
    def low(qs): return lambda t, n: [railing(t, [(-.06, c - w / 2), (-.06, c + w / 2)], 31.53, .20, 1) for c, w, *_ in qs]
    wall_(m, 'front', low(TWIN + ARC)); wall_(m, 'north', low(NLOW + NARC))
    for q in ([(.32, .3), (.32, 15.1)], [tuple(np.array(C2) + (.3, .35)), (-18.8, 19.05)]):
        n = math.dist(*q); a, b = map(np.array, q); [tube(m, [(*p, z) for p in q], .017, 'paint', 5, tint=IRON_) for z in (40.18, 40.52)]; [tube(m, [(*(a + (b - a) * k), 39.75), (*(a + (b - a) * k), 40.52)], .017, 'paint', 5, tint=IRON_) for k in np.linspace(0, 1, round(n / 2) + 1)]
    I = inset_(TWR, -1.44); [railing(m, [p, q], 49.44, .62, 0) for p, q in zip(I, I[1:] + I[:1])]
def stains(m):
    def f(t, n, k):
        runs(t, .009, .0, n, 34.68, .8); runs(t, .009, 0, n, 38.72, .5); runs(t, .147, 0, n, 30.72, .05); runs(t, .009, 0, n, 30.58, 1.5)
        for c, w, a, b, _ in HOLES[k]: a > 36 and [runs(t, .055, c + s * .74 - .16, c + s * .74 + .16, 35.40, .55) for s in (-1, 1)]
    [wall_(m, k, lambda t, n: f(t, n, k)) for k in ('south', 'front', 'north')]
    [on(m, a, b, lambda t, n: runs(t, .04, 0, n, 44.12, 1.2)) for a, b in zip(TW, TW[1:])]; wall_(m, 'front', lambda t, n: runs(t, .955, M_ - 2.9, M_ + 2.9, 35.98, .5))
def plates(m): wall_(m, 'corner', lambda t, n: [bar(t, .13, .155, CM + s * 1.30 - .17, CM + s * 1.30 + .17, 32.05, 32.35, 'metal', (.27, .20, .085), b=.006) for s in (-1, 1)] if not FAR else None)
def names(m): FAR or wall_(m, 'corner', lambda t, n: [lettering(t, w, CM + s * 1.30, z, .27, .158, 'Arial.ttf', (.02, .018, .015), 1.05) for s in (-1, 1) for w, z in (('MASSIMO', 32.215), ('DUTTI', 32.10))])

def even(f):
    """The clean stone of this house: the plaster picture in place of the stone one, which is too cloudy for it."""
    def g(m): t = Mesh(); f(t); t.m = ['plain' if a == 'stone' else a for a in t.m]; m.join(t)
    g.__name__ = f.__name__; return g
PARTS = dict(wall=[walls], courses=[courses], front=[front], corner=[corner], north=[north], south=[south], roof=[roof], tower=[lowered], rooms=[rooms], plates=[plates], rails=[rails], runs=[stains]); PARTS = {k: [even(f) for f in v] for k, v in PARTS.items()}; FARPARTS = dict(far=[walls, courses, front, corner, north, south, roof, lowered]); BRANDS = dict(massimo_dutti=[names])
CAMS = dict(front=((30., 10., 30.2), (-2, 9., 38.6), 23), close=((8., 14., 30.6), (-1., 15.5, 33.6), 24), roofs=((45., -25., 55.), (-6., 9., 40.), 32), north=((8., 36., 31.), (-8., 18., 37.), 26))
PHOTOS = dict(photo=(34.9194, 22.0197, 31.0433, -.2707, .0298, -.01, 3367.58, 1920, 3413), photo2=(40.7665, 44.154, 31.8085, -.5353, .1062, -.0192, 1344.59, 1618, 974)); BLOCKS = [(-26, .1, -20, -2.8, 26, 41.5, (.42, .20, .12)), (-60, -24, -10, 14, 26, 50, (.6, .59, .56))]
EYES = ((3., 3., 29.9), (3., 10., 29.9), (6., 17., 30.2), (14., 8., 30), (30., 22., 31.), (4., 27., 31.), (3., -2., 29.9), (60., -20., 55.), (50., 30., 32.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 19., 29.3, 50.))
