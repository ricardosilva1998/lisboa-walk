# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 59-61, the low cream corner house with the Leitaria Baiana, left of the yellow house, as in 2022. Measures, sources, guesses: no61.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no61.py -- --shot photo,front,corner,close --ev .6        no61.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -39.70 + o), y = s - 22.11 (northwards, to the right seen from the avenue; the corner with Travessa da Gloria is at y = 0), z up. The side is drawn in its own frame (side): t = metres from its west end, c = metres from the corner."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('no61', 'west', 22.11, 39.70); iron('no61')
E, FOOT, END = 11.60, 8.2, (-17.40, -1.23); N_ = math.hypot(*END); PATH = [END, (0, 0), (0, E)]; X = lambda c: N_ - c
CREAM, LIME, SASH, EDGE, TILE, BLACK, CLOTH = (.60, .545, .385), (.555, .525, .455), (.74, .74, .71), (.030, .042, .038), (.30, .115, .068), (.02, .021, .022), (.66, .66, .65); S = dict(tint=LIME)
C, SC = (2.32, 4.95, 7.57, 10.18), (1.95, 4.75, 7.30, 10.20, 12.95, 15.60)                     # middles of the windows, front and side
F1, F2, SLAB, LINTEL, HEAD, EAVE = (13.14, 15.90, 15.36), (17.52, 19.32, 18.82), (12.86, 13.13), (11.93, 12.20), 11.95, 20.62
SHOP = (1.15, 11.25); LOW = ((2.35, 2.5, 1), (5.2, 1.15, 0), (7.6, 1.25, 0), (10.4, 1.7, 1), (13.3, 1.25, 0), (15.7, 1.1, 0))                                  # side, ground floor: c, width, shop window
WORN = weather(61, CREAM, (.635, .60, .47), (.27, .25, .205), 11.6, [LINTEL[0], SLAB[0], 17.3, 20.0])
def side(m, draw): return on(m, END, (0, 0), draw)
def foot(c): return pav(.0 - .07 * c - 1., -c) + .03                                             # pavement beside the side front
def wall(m):
    def f(t, x0, x1, holes):
        if FAR: pane(t, rect((x0 + x1) / 2, x1 - x0, FOOT, 20.1), [], 0, 'plain', CREAM); return
        for a, b in ((FOOT, SLAB[1]), (SLAB[1], 20.1)): pane(t, rect((x0 + x1) / 2, x1 - x0, a, b), [h for h in holes if a <= h[0][1] < b], 0, 'plain', CREAM)
        wear(t, CREAM, WORN, .8)
    f(m, 0, E, [rect(sum(SHOP) / 2, SHOP[1] - SHOP[0], pav(5) + .02, HEAD)] + [rect(c, 1.2, *q[:2]) for q in (F1, F2) for c in C])
    side(m, lambda t, n: f(t, 0, n, [rect(X(c), w, foot(c), 11.55) for c, w, _ in LOW] + [rect(X(c), 1.15, *q) for q in ((14.06, F1[1]), F2[:2]) for c in SC]))
def window(t, c, w, z0, z1, zt, door):
    q = rect(c, w, z0, z1)
    if FAR: pane(t, rect(c, w + .40, z0 - (0 if door else .18), z1 + .2), [], .012, 'stone', LIME); shut(t, c, w, z0, z1, 0, SASH, zt); return
    ring(t, q, rect(c, w + .42, z0 - (0 if door else .19), z1 + .21), 0, .045, **S); reveal(t, q, -.13, LIME); glass(t, q, -.13, k=.9); border(t, q, -.13, .055, .10, EDGE)
    bar(t, -.13, -.05, c - w / 2 + .05, c + w / 2 - .05, zt - .05, zt + .05, 'paint', SASH); a, b = c - w / 2 + .05, c + w / 2 - .05; [bar(t, -.13, -.06, *p, zt + .05, z1 - .05, 'paint', SASH) for p in ((a, a + .05), (b - .05, b))]; bar(t, -.13, -.06, a, b, z1 - .10, z1 - .05, 'paint', SASH)
    leaves(t, c, w - .11, z0 + .03, zt - .04, -.13, SASH, (.62, .81) if door else (.5,), .055, .11, .62 if door else .08, .055)
    if door:                                                                       # white cast panel in the foot of each leaf
        for s in (-1, 1):
            for i in range(5): y = c + s * (.10 + .085 * i); bar(t, -.09, -.066, y - .014, y + .014, z0 + .12, z0 + .56, 'paint', (.80, .80, .77)); bar(t, -.0885, -.0815, y + .014, y + .071, z0 + .12, z0 + .56, 'paint', (.42, .43, .42))
def windows(m):
    [window(m, c, 1.2, *F1, True) for c in C]; [window(m, c, 1.2, *F2, False) for c in C]
    def f(t, n): [window(t, X(c), 1.15, 14.06, F1[1], F1[2], False) for c in SC]; [window(t, X(c), 1.15, *F2, False) for c in SC]
    side(m, f)
def stone(m):
    """Corner strips, ledges, cornice, all round the corner."""
    a, b = SLAB; moulding(m, PATH, [(0, a - .10), (.10, a - .08), (.16, a), (.40, a + .06), (.42, a + .10), (.42, b - .02), (0, b)] if not FAR else [(0, a - .1), (.42, a + .06), (.42, b), (0, b)], tint=mul(LIME, .86))
    a, b = LINTEL; moulding(m, PATH, [(0, a), (.10, a + .02), (.10, b - .07), (.15, b - .05), (.15, b), (0, b + .03)] if not FAR else [(0, a), (.12, a), (.12, b), (0, b)], tint=mul(LIME, .92))
    u = np.array(END) / N_
    for p in ([tuple(u * .75), (0, 0), (0, 1.12)],):
        zs = [FOOT, 11.0, LINTEL[0], *np.linspace(SLAB[1], 19.55, L(5, 2)), 20.0]
        for a, b in zip(zs, zs[1:]):
            if a < SLAB[0] < b: continue
            moulding(m, p, [(0, a), (.05, a), (.05, b), (0, b)], tint=mul(LIME, (.80 if a < 12 else 1) * (1 + (0 if FAR else RND.uniform(-.05, .05)))))
        moulding(m, p, [(.05, 19.50), (.10, 19.53), (.10, 19.60), (.05, 19.62)] if not FAR else [(.05, 19.5), (.1, 19.6)], **S)
    for a, b in ((11.27, E),): bar(m, 0, .05, a, b, FOOT, LINTEL[0], tint=mul(LIME, .82))
    z = 19.93; moulding(m, PATH, [(0, z), (.05, z + .02), (.05, z + .12), (.09, z + .20), (.17, z + .33), (.29, z + .43), (.29, z + .50), (.34, z + .54), (.34, z + .66), (.0, z + .67)] if not FAR else [(0, z), (.06, z + .12), (.34, z + .5), (.34, z + .66), (0, z + .67)], tint=(.585, .565, .485))
    if FAR: return
    e = sorted((X(c) - w / 2 - .06, X(c) + w / 2 + .06) for c, w, _ in LOW); x = [0, *[q for p in e for q in p], X(.75)]
    side(m, lambda t, n: [bar(t, 0, .05, a, b, FOOT, foot(X((a + b) / 2)) + .75, tint=mul(LIME, .74), b=.01) for a, b in zip(x[::2], x[1::2])])
def tiles(m, poly, step=.24, tint=TILE):
    """Convex sloping face (o, y, z), counterclockwise seen from above, with rolls of clay tiles down its slope."""
    P_ = np.array(poly, float); n = np.cross(P_[1] - P_[0], P_[2] - P_[0]); n /= np.linalg.norm(n); assert n[2] > .1, 'roof face lies upside down'
    m.add([tuple(p) for p in P_], [[0, i, i + 1] for i in range(1, len(P_) - 1)], 'matt', tint=mul(tint, .62 if not FAR else .9))
    if FAR: return
    d = np.array([n[0], n[1]]) / np.hypot(n[0], n[1]); e = np.array([-d[1], d[0]]); q = P_[:, :2] @ e; r = P_[:, :2] @ d
    for s in np.arange(q.min() + step / 2, q.max(), step):
        h = [r[i] + (r[j] - r[i]) * (s - q[i]) / (q[j] - q[i]) for i in range(len(q)) for j in [(i + 1) % len(q)] if (q[i] - s) * (q[j] - s) < 0]
        if len(h) < 2 or max(h) - min(h) < .1: continue
        k = max(1, round((max(h) - min(h)) / 1.6)); pts = [(*(d * w + e * s), P_[0][2] - ((d * w + e * s - P_[0][:2]) @ n[:2]) / n[2] + .012) for w in np.linspace(max(h), min(h), k + 1)]; tube(m, pts, step * .30, 'matt', 6, True, mul(tint, RND.uniform(.75, 1.25)), up=tuple(e) + (0,))
K1, K2 = .6115, .687; top = lambda o, y: min(EAVE + K1 * (.34 - o), EAVE + K2 * (y - .0707 * o + .34)); DO, D0, D1, DZ = -.5, 3.2, 9.3, 23.60
def roof(m):
    """Tiled hip roof, long attic towards the side street, wide dormer with two doors in front."""
    A, B, R1, R2, C1 = (.34, -.34, EAVE), (.34, E, EAVE), (-6.75, 6.2, 24.96), (-17.4, 5.5, 24.96), (-5.5, E, EAVE + K1 * 5.84); z = lambda o: EAVE + K1 * (.34 - o); dy = lambda o: 11.6 + .0923 * o
    cut = lambda y, a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y); h0, h1 = cut(D0, A, R1), cut(D1, C1, R1)
    tiles(m, [A, (.34, D0, EAVE), (*h0, z(h0[0]))]); tiles(m, [(.34, D1, EAVE), B, C1, (*h1, z(h1[0]))]); tiles(m, [(.34, D0, EAVE), (.34, D1, EAVE), (.05, D1, z(.05)), (.05, D0, z(.05))]); tiles(m, [(-4.3, D0, z(-4.3)), (-4.3, D1, z(-4.3)), (*h1, z(h1[0])), R1, *([(*h0, z(h0[0]))] if h0[0] < -4.3 else [])])
    plate(m, [(-.55, D0), (.06, D0), (.06, D1), (-.55, D1)], 20.76, 'stone', mul(LIME, .7)); tiles(m, [(-17.4, -1.57, EAVE), A, R1, R2]); tiles(m, [(-17.4, 9.99, 24.15), R2, R1, C1])
    a, b = (-17.4, -.33), (-5.2, .53); d = np.array(b) - a; ln = float(np.hypot(*d))                                                       # attic box, 0.9 m behind the side wall
    def box_(t, n):
        w = [rect(x, .95, 21.75, 23.2) for x in np.arange(1.4, n - .8, 2.55)]; pane(t, rect(n / 2, n, 21.0, 23.75), [] if FAR else w, 0, 'plain', (.40, .27, .19))
        for q in w:
            if FAR: pane(t, q, [], .02, 'glass'); continue
            hole(t, q, 0, -.1, tint=LIME); glass(t, q, -.1); border(t, q, -.1, .06, .05, SASH)
        bar(t, 0, .22, -.1, n + .15, 23.68, 23.80, 'paint', (.50, .50, .47), True)
    on(m, a, b, box_); on(m, b, (-5.2, 4.7), lambda t, n: pane(t, [(0, 21.), (n, 21.), (n, 23.8 + .33 * n), (0, 23.8)], [], 0, 'plain', (.40, .27, .19))); tiles(m, [(-17.4, -.52, 23.80), (-5.0, .36, 23.80), (-5.0, 5.0, 25.04), (-17.4, 4.2, 25.04)])
    # dormer
    w = [rect(c, 1.1, 20.78, 22.66) for c in C[1:3]]; mid, wd = (D0 + D1) / 2, D1 - D0; t = Mesh(); pane(t, rect(mid, wd, 20.7, DZ), [] if FAR else w, DO, 'plain', CREAM)
    for y, s in ((D0, 1), (D1, -1)): t.add([(-4.6, y, 20.7), (DO, y, 20.7), (DO, y, DZ), (-4.6, y, DZ)], [[0, 1, 2, 3][::s]], 'plain', tint=mul(CREAM, .94))
    wear(t, CREAM, weather(62, CREAM, (.62, .59, .47), (.33, .31, .26), 20.8, [DZ]), .8); m.join(t)
    q = Mesh(); [window(q, c, 1.1, 20.78, 22.66, 22.22, True) for c in C[1:3]]; q.v = [(o + DO, y, z_) for o, y, z_ in q.v]; m.join(q)
    moulding(m, [(-4.6, D0), (DO, D0), (DO, D1), (-4.6, D1)], [(0, DZ - .34), (.05, DZ - .32), (.07, DZ - .20), (.18, DZ - .08), (.26, DZ - .05), (.26, DZ + .02), (0, DZ + .03)] if not FAR else [(0, DZ - .34), (.26, DZ - .05), (.26, DZ + .02)], tint=(.585, .565, .485))
    e, z0, zr = .27, DZ + .03, 24.75; f0, f1 = DO + e, -7.; r0 = (-2.9, mid, zr); tiles(m, [(f0, D0 - e, z0), (f0, D1 + e, z0), r0]); tiles(m, [(f1, D0 - e, z0), (f0, D0 - e, z0), r0, (f1, mid, zr)]); tiles(m, [(f0, D1 + e, z0), (f1, D1 + e, z0), (f1, mid, zr), r0])
    bar(m, -9.6, -9.0, 3.4, 4.3, 23.5, 26.2, 'plain', (.50, .46, .37), True); FAR or bar(m, -9.7, -8.9, 3.3, 4.4, 26.2, 26.32, 'stone', LIME, True)
    m.add([(END[0], E - 2, FOOT), (END[0], END[1], FOOT), (END[0], END[1], EAVE), (END[0], E - 2, 24.1)], [[0, 1, 2, 3]], 'plain', tint=mul(CREAM, .8)); m.add([(0, E, FOOT), (END[0], E - 1., FOOT), (END[0], E - 1., 24.1), (-5.5, E, 24.1), (0, E, 20.6)], [[0, 1, 2, 3, 4]], 'plain', tint=mul(CREAM, .8))
def rails(m):
    """Rails of the four balconies and of the dormer (an object of their own: houses.seen looks through it)."""
    if FAR: return
    for c in C: a, b = c - 1.14, c + 1.10; panel(m, a, b, SLAB[1] + .01, .84, .36, 1.2, EDGE); [__import__('houses3').side(m, y, 0, .36, SLAB[1] + .01, .84, EDGE) for y in (a, b)]
    a, b = 3.72, 8.78; panel(m, a, b, 20.78, .80, .04, 1.2, EDGE); [__import__('houses3').side(m, y, DO, .04, 20.78, .80, EDGE) for y in (a, b)]
    [tube(m, [(-.35, y, z), (-.35, y + 1.55, z)], .014, 'paint', 4, True, EDGE) for y in (D1 + .1,) for z in (21.45, 21.75)]
AW = (.44, 12.70, 1.62, 11.44, 11.20)                                                              # awning: back edge (out, height), front edge (out, height), foot of the hanging strip
def awning(m):
    o0, z0, o1, z1, z2 = AW; a, b = 1.05, 11.35; k = L(9, 2)
    for i in range(k - 1):                                                       # cloth in lengths, each a little different, with a slight sag
        y0, y1 = (a + (b - a) * (i + j) / (k - 1) for j in (0, 1)); c = mul(CLOTH, 1 if FAR else RND.uniform(.975, 1.02)); g = ((o0, z0), ((o0 + o1) / 2, (z0 + z1) / 2 - .035), (o1, z1)) if not FAR else ((o0, z0), (o1, z1))
        for (p, r), (q, s) in zip(g, g[1:]): m.add([(q, y0, s), (q, y1, s), (p, y1, r), (p, y0, r)], [[0, 1, 2, 3]], 'matt', tint=[mul(c, .84), mul(c, .84), mul(c, .97), mul(c, .97)] if s == z1 else [mul(c, .97), mul(c, .97), mul(c, .88), mul(c, .88)]); FAR or m.add([(q, y0, s - .008), (q, y1, s - .008), (p, y1, r - .008), (p, y0, r - .008)], [[3, 2, 1, 0]], 'matt', tint=mul(c, .8))
    bar(m, o1 - .012, o1 + .004, a, b, z2, z1 + .012, 'matt', mul(CLOTH, .92), True)
    if FAR: return
    tube(m, [(o1 - .03, a, z1 - .01), (o1 - .03, b, z1 - .01)], .026, 'paint', 6, True, (.6, .6, .6)); bar(m, .02, .46, a, b, 12.70, 12.80, 'paint', (.62, .62, .60), True)
    for y in (a + .3, 4.6, 7.8, b - .3): tube(m, [(.12, y, 12.15), (.85, y + .02, 11.72), (o1 - .05, y, z1 - .03)], .017, 'paint', 5, True, (.6, .6, .6))
def cafe(m):
    """Glass front under the awning and the lit room behind it. shortcut: no pane in front, so no reflection; needs a clear glass material shared by the houses."""
    a, b = SHOP; z0 = pav(5) + .02; z1 = HEAD; o = -.32; q = rect((a + b) / 2, b - a, z0, z1); posts = np.linspace(a, b, 6)
    if FAR: pane(m, q, [], .02, 'paint', (.16, .12, .085)); [bar(m, .02, .05, y - .05, y + .05, z0, z1, 'paint', BLACK) for y in posts[1:-1]]; bar(m, .02, .05, a, b, z0, z0 + .5, 'paint', (.10, .10, .10)); return
    r = np.random.default_rng(6); hole(m, q, 0, o, tint=mul(LIME, .7)); border(m, q, o, .06, .07, BLACK); bar(m, o, o + .06, a, b, 11.42, 11.48, 'paint', BLACK); bar(m, -.5, .06, a, b, FOOT, z0 + .004, tint=mul(LIME, .7))
    for i, y in enumerate(posts[1:-1]): bar(m, o, o + .07, y - .035, y + .035, z0, z1, 'paint', BLACK, True)
    for i, (p, w) in enumerate(zip(posts, posts[1:])): i in (1, 3) or bar(m, o - .03, o + .05, p, w, z0, z0 + .52, 'paint', (.11, .115, .115), True)
    room = len(m.v)
    d, up, lo = -4.6, (.90, .79, .60), (.50, .40, .27); g0, g1 = a - .05, b - .02; m.add([(d, g0, z0), (d, g1, z0), (d, g1, z1), (d, g0, z1)], [[0, 1, 2, 3]], 'paint', tint=[lo, lo, up, up]); [on(m, p, w, lambda t, n: t.add([(0, 0, z0), (0, n, z0), (0, n, z1), (0, 0, z1)], [[0, 1, 2, 3]], 'paint', tint=[mul(lo, .8)] * 2 + [mul(up, .8)] * 2)) for p, w in (((o, g0), (d, g0)), ((d, g1), (o, g1)))]
    p = [(d, g0), (o, g0), (o, g1), (d, g1)]; plate(m, p, z0, 'paint', (.30, .24, .18)); plate(m, p, z1, 'paint', (.60, .56, .48), down=True); [plate(m, [(x - .06, y), (x + .06, y), (x + .06, y + 1.5), (x - .06, y + 1.5)], z1 - .015, 'bulb', down=True) for x in (-1.3, -3.2) for y in np.arange(g0 + .5, g1 - 1.5, 2.1)]
    bar(m, -3.1, -2.4, 3.4, 10.4, z0, z0 + 1.02, 'paint', (.30, .17, .09), True); bar(m, -3.15, -2.33, 3.35, 10.45, z0 + 1.02, z0 + 1.07, 'paint', (.62, .60, .56), True)          # counter, cakes, shelves with bottles and boxes
    P_ = ((.62, .38, .12), (.70, .52, .25), (.45, .22, .08), (.74, .66, .50), (.50, .10, .07)); [ball(m, (x, y + r.uniform(-.03, .03), z0 + 1.11), (.07, .075, .05), 'matt', 7, 4, mul(P_[int(r.integers(5))], r.uniform(.8, 1.15))) for y in np.arange(3.7, 7.2, .2) for x in (-2.55, -2.78)]
    [bar(m, x, y_, 3.6, 7.3, z_, z_ + .02, 'metal', (.6, .6, .6), True) for x, y_, z_ in ((-2.95, -2.42, z0 + 1.42),)]
    G = ((.10, .16, .07), (.30, .13, .04), (.55, .48, .30), (.42, .06, .04), (.60, .58, .52), (.08, .10, .17), (.55, .36, .08))
    for z in (1.25, 1.62, 1.99, 2.36):
        bar(m, d, d + .30, 2.2, 10.9, z0 + z - .03, z0 + z, 'paint', (.33, .20, .11), True); bar(m, d + .27, d + .295, 2.3, 10.8, z0 + z - .055, z0 + z - .032, 'paint', (.9, .8, .6), True); y = 2.3
        while y < 10.8:
            k = G[int(r.integers(7))]
            for _ in range(int(r.integers(2, 6))):
                if y > 10.8: break
                if r.random() < .6: tube(m, [(d + .16, y, z0 + z), (d + .16, y, z0 + z + .19), (d + .16, y, z0 + z + .24), (d + .16, y, z0 + z + .31)], [.040, .040, .015, .015], 'matt', 6, True, mul(k, r.uniform(.8, 1.2))); y += .095
                else: bar(m, d + .06, d + .26, y - .03, y + .13, z0 + z, z0 + z + r.uniform(.12, .26), 'matt', mul(k, r.uniform(.8, 1.2)), True); y += .20
            y += .06
    for y in (1.9, 3.9, 9.6): tube(m, [(-1.25, y, z0 + .02), (-1.25, y, z0 + .72)], .03, 'metal', 6, tint=(.5, .5, .5)); tube(m, [(-1.25, y, z0 + .72), (-1.25, y, z0 + .75)], .33, 'paint', 14, True, (.62, .60, .55)); [bar(m, -1.25 - .18, -1.25 + .18, y + s * .62 - .18, y + s * .62 + .18, z0 + .43, z0 + .46, 'paint', (.42, .07, .04), True) for s in (-1, 1)]; [tube(m, [(-1.25 + i, y + s * .62 + j, z0), (-1.25 + i, y + s * .62 + j, z0 + (.85 if j * s > 0 else .43))], .011, 'metal', 4, tint=(.5, .5, .5)) for s in (-1, 1) for i in (-.16, .16) for j in (-.16, .16)]
    for y in (4.2, 5.4, 6.6, 7.8, 9.0): tube(m, [(-2.75, y, z0 + 2.05), (-2.75, y, z1)], .008, 'paint', 4, tint=BLACK); lathe(m, [(.15, 0), (.12, .09), (.03, .16), (.012, .20)], (-2.75, y, z0 + 1.93), 'paint', 10, (.10, .06, .04)); ball(m, (-2.75, y, z0 + 1.94), (.135, .135, .05), 'bulb', 10, 5)
    for y, h, k in ((posts[0] + .45, .42, (.40, .16, .10)), (posts[2] + .40, .42, (.24, .28, .20)), (posts[2] + .80, .30, (.45, .36, .20)), (posts[4] + 1.6, .42, (.16, .20, .27))): bar(m, o - .02, o - .01, y - .15, y + .15, z0 + 1.05, z0 + 1.05 + h, 'matt', (.60, .58, .52), True); bar(m, o - .012, o - .006, y - .12, y + .12, z0 + 1.05 + h * .42, z0 + 1.02 + h, 'matt', k)          # price lists without words
    m.t[room:] = [tuple(.30 * (.55 * c + .45 * sum(t) / 3) for c in t) for t in m.t[room:]]      # by day the shop lies in the shade of its awning (photo re-08)
def lower(m):
    """Doors and shop windows of the side street."""
    def f(t, n):
        for c, w, s in LOW:
            z0 = foot(c); q = rect(X(c), w, z0, 11.55); y = X(c)
            if FAR: pane(t, q, [], .02, 'glass' if s else 'paint', ONE if s else (.055, .075, .065)); continue
            ring(t, q, rect(y, w + .30, FOOT, 11.70), 0, .04, tint=mul(LIME, .88)); reveal(t, q, -.22, mul(LIME, .85))
            if s: glass(t, q, -.22, (1, 2)); border(t, q, -.22, .07, .07, BLACK); bar(t, -.22, -.12, y - w / 2, y + w / 2, z0, z0 + .5, 'paint', (.11, .115, .115)); bar(t, -.22, -.15, y - w / 2, y + w / 2, 10.98, 11.05, 'paint', BLACK); bar(t, -.22, -.15, y - .03, y + .03, z0, 11.0, 'paint', BLACK)
            else:
                g = (.050, .075, .062); pane(t, q, [], -.22, 'paint', mul(g, .8)); glass(t, rect(y, w - .16, 11.10, 11.47), -.21, (0, 1)); [bar(t, -.22, -.17, y + e * w / 4 - w / 4 + .02, y + e * w / 4 + w / 4 - .02, z0 + .02, 11.02, 'paint', g, b=.01) for e in (-1, 1)]; [bar(t, -.17, -.15, y + e * w / 4 - w / 4 + .12, y + e * w / 4 + w / 4 - .12, z0 + p, z0 + r, 'paint', mul(g, 1.15), b=.012) for e in (-1, 1) for p, r in ((.2, .75), (.88, 1.75))]
            bar(t, -.3, .08, y - w / 2, y + w / 2, FOOT, z0 + .005, tint=mul(LIME, .75))
    side(m, f)
def cooler(t, y, z, w=.84, h=.60):
    """Air conditioner on brackets."""
    bar(t, .08, .38, y - w / 2, y + w / 2, z, z + h, 'paint', (.60, .60, .57), True, b=.02); [bar(t, 0, .36, y + s * w * .3 - .02, y + s * w * .3 + .02, z - .05, z, 'paint', (.45, .45, .43)) for s in (-1, 1)]; c = y - w * .14
    p = lambda r, n=16: [(c + r * math.cos(a), z + h / 2 + r * math.sin(a)) for a in np.arange(n) * 2 * PI / n]; pane(t, p(.225), [], .384, 'paint', (.035, .035, .035)); ring(t, p(.225), p(.25), .38, .392, 'paint', (.50, .50, .47))
    for a in np.arange(3) * 2 * PI / 3 + y: t.add([(.386, c + math.cos(a + u) * r, z + h / 2 + math.sin(a + u) * r) for u, r in ((0, .03), (-.15, .19), (.55, .20))], [[0, 1, 2]], 'paint', tint=(.16, .16, .155))
    for q in np.linspace(-.18, .18, 9): e = math.sqrt(.225 ** 2 - q * q); bar(t, .388, .394, c - e, c + e, z + h / 2 + q - .004, z + h / 2 + q + .004, 'paint', (.42, .42, .40))
def things(m):
    if FAR: return
    [cooler(m, y, 14.08) for y in (6.24, 8.86)]; side(m, lambda t, n: [cooler(t, X(c), 13.32, .8, .56) for c in (3.35, 6.0)])
    tube(m, [(.09, 11.36, 12.3), (.09, 11.36, 19.9)], .05, 'paint', 8, tint=mul(CREAM, .85)); tube(m, [(.10, 11.38, FOOT), (.10, 11.38, 12.4)], .045, 'paint', 8, tint=(.10, .105, .10)); side(m, lambda t, n: tube(t, [(.09, X(.95), FOOT), (.09, X(.95), 19.95)], .05, 'paint', 8, tint=mul(CREAM, .8)))
    r = np.random.default_rng(3); y = np.linspace(.2, 11.3, 24); tube(m, [(.44, a, 12.93 - .05 * abs(math.sin(a * 1.3)) + r.uniform(-.01, .01)) for a in y], .011, 'paint', 4, tint=BLACK); tube(m, [(.44, .9, 12.9), (.12, .95, 12.75), (.11, .75, 12.45), (.11, .35, 12.3)], .012, 'paint', 4, tint=BLACK)
    side(m, lambda t, n: (tube(t, [(0, X(3.6), 15.05), (.75, X(3.6), 15.0)], .016, 'paint', 5, True, BLACK), bar(t, .05, .5, X(12.) - 1.6, X(12.) + 1.6, 12.24, 12.28, 'paint', (.3, .3, .3), True)))
def names(m):
    """Words on the awning; without them a blank white awning stays."""
    if FAR: return
    INK = (.05, .052, .055); o = AW[2] + .008; lettering(m, 'LEITARIA BAIANA PASTELARIA', 5.9, 11.265, 2.9, o, 'Arial.ttf', INK, 1.1); [lettering(m, 'TOFA', y, 11.26, .42, o, 'Arial Bold.ttf', INK) for y in (1.6, 10.85)]
def stains(m):
    def f(t, x0, x1, cs, z): runs(t, .008, x0, x1, 19.95, .7); runs(t, .008, x0, x1, SLAB[0] - .08, .45); [runs(t, .010 + .001 * i, c + s * .72 - w, c + s * .72 + w, a, RND.uniform(.9, 1.6)) for a in z for i, c in enumerate(cs) for s in (-1, 1) for w in [RND.uniform(.13, .28)]]
    f(m, 1.13, 11.28, C, (17.33,)); side(m, lambda t, n: f(t, 0, X(.76), [X(c) for c in SC], (17.33, 13.87))); runs(m, .425, 0, E, SLAB[1] - .02, .2)
    for z in (19.45, 15.5, 12.8): runs(m, .056, .02, 1.1, z, 1.7); side(m, lambda t, n: runs(t, .056, X(.73), X(.02), z, 1.7))

PARTS = dict(wall=[wall], windows=[windows], stone=[stone], roof=[roof], rails=[rails], shop=[awning, cafe, lower], things=[things], runs=[stains]); FARPARTS = dict(far=[wall, windows, stone, roof, awning, cafe, lower]); BRANDS = dict(baiana=[names])
CAMS = dict(front=((23., 6., 10.8), (0, 5.8, 16.2), 28), corner=((15., -13., 10.7), (-3., 3.0, 15.6), 25), close=((6.8, 4.6, 10.7), (0, 6.2, 12.6), 22), roofs=((30., -14., 24.), (-4., 3., 18.), 34))
PHOTOS = dict(photo=(45.515, -1.914, 9.207, .340, .199, -.046, 1838.386, 1280, 960), photo2=(22.915, 25.703, 11.382, -.034, .113, .010, 986.561, 1920, 1283)); BLOCKS = [(-20, -.3, E + .02, E + 20, 6, 25.6, (.62, .47, .12)), (-20, .2, -36, -8.5, 6, 32., (.60, .58, .53)), (-30, -20, -3, 20, 6, 22, (.5, .48, .4))]
EYES = ((3., 3., 10.7), (3., 9., 10.7), (12., 6., 10.7), (4., -3., 10.7), (15., -13., 10.7), (22., 25., 11.), (50., 6., 11.), (30., -14., 24.), (40., 10., 34.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 11.5, 9.3, 24.))
