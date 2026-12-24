# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 102, corner of Rua das Pretas: the red jeweller's house with the green ribbon, as in 2022. Measures, sources, guesses: no102.md. Shared tools and options: houses.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no102.py -- --shot photo,front,avenue        no102.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = 49.05 - o), y = 136.3 - s (southwards, to the right seen from the avenue; y = 0 is the corner), z up. The side front along Rua das Pretas is drawn in its own frame (on): t = metres from its far end to the corner."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses import *
start('no102', 'east', 136.3, 49.05)
E, FOOT, SIDE = 9.25, 7.9, (-6.23, -.25); N_ = math.hypot(*SIDE); K_ = SIDE[1] / SIDE[0]
RED, LIME, FRAME, SASH, BLACK, GREEN = (.175, .014, .022), (.60, .555, .46), (.014, .016, .016), (.74, .74, .72), (.018, .019, .021), (.006, .27, .075); S = dict(tint=LIME)
MID, CS = (2.25, 4.93, 7.62), (1.72, 4.50)                                   # middles of the windows, front and side
FL = [(12.56, 15.38, 1.18), (16.44, 19.18, 1.16), (20.49, 22.88, 1.12)]      # foot and head of the openings, width
LEDGE = [(0, 15.80), (.05, 15.82), (.05, 15.92), (.14, 15.98), (.22, 16.10), (.26, 16.16), (.50, 16.18), (.55, 16.22), (.55, 16.36), (.52, 16.40), (0, 16.42)]; UP = (0, 4.05, 7.47)       # floor slab on its mouldings; the two higher ones
def side(m, draw): return on(m, SIDE, (0, 0), draw)
def around(d): return [(SIDE[0], SIDE[1] - d), (d, -d + d * K_ * 0), (d, E)]
def window(t, c, w, z0, z1, k):
    q, g = rect(c, w, z0, z1), rect(c, w + .50, z0, z1 + .25)
    if FAR: pane(t, g, [], .05, 'stone', LIME); face(t, .06, c - w / 2, c + w / 2, z0, z1, 'paint', SASH); [face(t, .07, c + s * w / 4 - .19, c + s * w / 4 + .19, z0 + .5, z1 - .62, 'glass') for s in (-1, 1)]; face(t, .07, c - .45, c + .45, z1 - .44, z1 - .1, 'glass'); return
    ring(t, q, g, -.02, .05, **S); hole(t, q, .05, -.20, **S); bar(t, 0, .10, c - w / 2 - .29, c + w / 2 + .29, z1 + .25, z1 + .32, b=.015, **S); o = -.20; zt = z1 - .52
    glass(t, rect(c, w, z0, zt), o, k); glass(t, rect(c, w, zt, z1), o, k, .5); border(t, q, o, .07, .09, FRAME); bar(t, o, o + .09, c - w / 2, c + w / 2, zt - .04, zt + .04, 'paint', FRAME); leaves(t, c, w - .14, z0 + .05, zt - .04, o, SASH, (), .07, .13, .30, .05); border(t, rect(c, w - .14, zt + .04, z1 - .07), o, .055, .05, SASH)
    tube(t, [(.10, c - .93, z1 + .16), (.10, c - .66, z1 + .16)], .010, 'paint', 4, tint=IRON); tube(t, [(.10, c + .66, z1 + .16), (.10, c + .93, z1 + .16)], .010, 'paint', 4, tint=IRON)
def wall(t, n, cs, low, cut):
    """One front of red plaster; low: openings of the ground floor, cut: ends of the red (the corner stones stand beside it)."""
    if FAR: pane(t, [(0, FOOT), (n, FOOT), (n, 23.4), (0, 23.4)], [], 0, 'plain', RED)
    else:
        for z0, z1, h in ((FOOT, 12.5, low), (12.4, 16.0, [rect(c, FL[0][2], FL[0][0], FL[0][1]) for c in cs]), (15.9, 20.0, [rect(c, FL[1][2], FL[1][0], FL[1][1]) for c in cs]), (19.9, 23.4, [rect(c, FL[2][2], FL[2][0], FL[2][1]) for c in cs])): pane(t, [(0, z0), (n, z0), (n, z1), (0, z1)], h, 0, 'plain', mul(RED, RND.uniform(.95, 1.03)))
    for z0, z1, w in FL: [window(t, c, w, z0, z1, None) for c in cs]
def front(m):
    wall(m, E, MID, [rect(2.30, 1.28, 9.80, 11.58), rect(5.03, 1.76, 8.95, 11.60), rect(7.83, 1.28, 9.80, 11.58)], 0); side(m, lambda t, n: wall(t, n, CS, [rect(1.53, 1.24, 8.80, 11.40), rect(4.48, 1.30, 9.84, 11.48)], 0))
def corner(m):
    """Stone corner: broad up to the first slab, narrower above, a capital under every slab."""
    def pier(o, a, b, z0, z1, cap):
        p = [(-b, -b * K_ - .0), (0, 0), (0, a)]; e = [(q[0], q[1]) for q in p]; z = np.linspace(z0, z1, L(max(2, round((z1 - z0) / .62)), 1) + 1)
        for u, v in zip(z, z[1:]): moulding(m, e, [(0, u), (o, u), (o, v), (0, v)] if u == z[0] or FAR else [(o, u), (o, v)], tint=mul(LIME, 1 + (0 if FAR else RND.uniform(-.06, .06))))
        FAR or [moulding(m, e, [(o, q - .006), (o + .002, q - .006), (o + .002, q + .006), (o, q + .006)], tint=mul(LIME, .5)) for q in z[1:-1]]
        FAR or moulding(m, e, [(o, z1 - .02), (o + .04, z1), (o + .04, z1 + .07), (o + .015, z1 + .09), (o + .015, z1 + cap - .16), (o + .07, z1 + cap - .08), (o + .07, z1 + cap), (0, z1 + cap)], **S)
    pier(.09, 1.12, .52, FOOT, 15.36, .46); pier(.07, .66, .36, 16.4, 19.52, .36); pier(.07, .66, .36, 20.45, 22.98, .32)
def ledges(m):
    for d in UP: q = [(a, z + d) for a, z in LEDGE]; moulding(m, around(0), q if not FAR else [q[0], q[5], q[7], q[8], q[10]], **S)
    for c in MID: slab_(m, c - 1.17, c + 1.17)
    side(m, lambda t, n: slab_(t, .06, n - .60))
def slab_(m, a, b):
    o, z = .42, 12.56; p = [(0, a), (o, a), (o, b), (0, b)]; moulding(m, p, [(-.05, z - .25), (0, z - .20), (0, z)] if FAR else [(-.10, z - .27), (-.04, z - .25), (-.02, z - .18), (0, z - .16), (0, z - .02), (-.02, z)], **S, caps=False); plate(m, p, z, **S); plate(m, [(0, a + .08), (o - .08, a + .08), (o - .08, b - .08), (0, b - .08)], z - .26, tint=mul(LIME, .75), down=True)
def rails(m):
    for z in (16.40, 20.45, 23.87): d = .47; railing(m, [*around(d), (0, E)][:4], z + .05, .90, 1, RED if z < 23 else BLACK, [(d, -d), (d, E)]); FAR or [tube(m, [(*q, z - .02), (*q, z + .97)], .016, 'paint', 4, tint=IRON) for q in [(d, y) for y in np.arange(1.2, E - .5, 1.33)] + [(x, x * K_ - d) for x in (-1.2, -2.6, -4., -5.4)]]
    r = lambda t, a, b: railing(t, [(0, a), (.37, a), (.37, b), (0, b)], 12.61, .90, 1, RED, [(.37, a), (.37, b)]); [r(m, c - 1.11, c + 1.11) for c in MID]; side(m, lambda t, n: r(t, .12, n - .66))
def ground(m):
    def framed(t, c, w, z0, z1, deep=.22): q = rect(c, w, z0, z1); g = rect(c, w + .46, z0 - (.0 if z0 < 9.3 else .02), z1 + .20); FAR and (pane(t, g, [], .05, 'stone', LIME), pane(t, q, [], .06, 'glass')); FAR or ring(t, q, g, -.02, .05, **S); FAR or hole(t, q, .05, -deep, **S)
    def shopwindow(t, c, w, z0, z1):
        framed(t, c, w, z0, z1); o = -.22
        if FAR: return
        glass(t, rect(c, w, z0, z1), o, (2, 2), .5); border(t, rect(c, w, z0, z1), o, .05, .06, BLACK)
        slab(t, rect(c + .05, .52, z0 + .36, z0 + 1.10), [rect(c + .05, .42, z0 + .41, z0 + 1.05)], o, o + .03, 'metal', BRASS, back=False); face(t, o + .008, c - .16, c + .26, z0 + .41, z0 + 1.05, 'matt', (.36, .15, .10)); face(t, o + .012, c - .02, c + .12, z0 + .50, z0 + .80, 'metal', BRASS); face(t, o + .01, c - .12, c + .22, z0 + 1.28, z0 + 1.52, 'metal', mul(BRASS, .7)); lathe(t, [(0, -.03), (.03, -.02), (.03, .0)], (o + .05, c + .05, z0 + 1.02), 'bulb', 8)
    shopwindow(m, 2.30, 1.28, 9.80, 11.58); shopwindow(m, 7.83, 1.28, 9.80, 11.58); side(m, lambda t, n: shopwindow(t, 4.48, 1.30, 9.84, 11.48))
    c, w = 5.03, 1.76; framed(m, c, w, 8.95, 11.60, .30); o = -.30; FAR or glass(m, rect(c, w, 8.95, 11.60), o, (1, 2), .9); bar(m, -.35, .14, c - w / 2 - .24, c + w / 2 + .24, FOOT, 8.98, **S); CH = (.56, .55, .52)
    if not FAR:
        border(m, rect(c, w, 8.98, 11.60), o, .09, .08, CH, 'metal'); [slab(m, rect(c + s * .40, .77, 9.02, 11.5), [rect(c + s * .40, .63, 9.24, 11.42)], o, o + .05, 'metal', CH, back=False) for s in (-1, 1)]; [tube(m, [(o + .05, c + s * .09, 10.0), (o + .12, c + s * .09, 10.03), (o + .12, c + s * .09, 10.72), (o + .05, c + s * .09, 10.75)], .018, 'metal', 6, tint=BRASS, up=(0, 1, 0)) for s in (-1, 1)]
    def entry(t, n):
        framed(t, 1.53, 1.24, 8.80, 11.40, .30); face(t, -.30 if not FAR else .07, .91, 2.15, 8.80, 11.40, 'paint', (.33, .33, .31)); bar(t, -.34, .10, .70, 2.36, FOOT, 8.93, **S)
        if not FAR: [slab(t, rect(1.53 + s * .31, .50, a, b), [rect(1.53 + s * .31, .40, a + .05, b - .05)], -.30, -.275, 'paint', (.36, .36, .34), back=False) for s in (-1, 1) for a, b in ((9.1, 9.8), (9.95, 11.2))]; bar(t, -.30, -.265, 1.51, 1.55, 8.93, 11.4, 'paint', (.36, .36, .34)); bar(t, .05, .065, 1.40, 1.66, 11.44, 11.56, 'paint', (.65, .65, .62))
    side(m, entry)
    for a, b in ((1.12, 3.90), (6.16, E)): bar(m, 0, .06, a, b, FOOT, 9.58, b=.02, **S)
    side(m, lambda t, n: [bar(t, 0, .06, a, b, FOOT, 9.58, b=.02, **S) for a, b in ((0, .68), (2.38, n - .5))])
def awning(m):
    a, b = 1.20, 9.16; q = [(.05, 12.22), (1.18, 11.80), (1.20, 11.52)]
    for d, f in ((0, 1), (-.012, -1)): v = [(o + d * .3, y, z + d) for o, z in q for y in (a, b)]; m.add(v, [[2, 3, 1, 0][::f], [4, 5, 3, 2][::f]], 'matt', tint=BLACK if f > 0 else mul(BLACK, .7))
    if FAR: return
    bar(m, 1.16, 1.215, a, b, 11.79, 11.86, 'paint', (.62, .62, .60)); bar(m, 0, .14, a, b, 12.14, 12.26, 'paint', BLACK); [m.add([(o, y + s * .004, z) for o, z in [*q, (.05, 12.1)]], [[0, 1, 2, 3][::s]], 'matt', tint=BLACK) for y in (a, b) for s in (-1, 1)]
    for y in (a + .25, 3.8, 6.4, b - .25): tube(m, [(.08, y, 12.12), (.62, y + .16, 11.86), (1.15, y, 11.80)], .016, 'paint', 5, tint=(.5, .5, .48))
def signs(m):
    if FAR: return
    bar(m, .09, .115, .40, 1.05, 13.28, 13.68, b=.008, tint=(.62, .60, .55)); [lettering(m, s, .725, z, w, .118, 'Times New Roman.ttf', (.10, .10, .11)) for s, z, w in (('AVENIDA', 13.56, .36), ('DA', 13.47, .08), ('LIBERDADE', 13.35, .52))]
    side(m, lambda t, n: (bar(t, .09, .115, n - .44, n - .06, 13.22, 13.72, b=.008, tint=(.62, .60, .55)), [lettering(t, s, n - .25, z, w, .118, 'Times New Roman.ttf', (.10, .10, .11)) for s, z, w in (('RUA', 13.58, .14), ('DAS', 13.45, .13), ('PRETAS', 13.31, .28))]))
def attic(m):
    """Mansard of black corrugated sheet with round-headed dormers, a low roof over it."""
    z0, z1 = 23.86, 26.0; lo = [(SIDE[0], SIDE[1] + .55), (-.55, .55), (-.55, E)]; hi = [(SIDE[0], SIDE[1] + 1.02), (-1.02, 1.02), (-1.02, E)]
    m.add([(*p, z0) for p in lo] + [(*p, z1) for p in hi], [[0, 1, 4, 3], [1, 2, 5, 4]], 'paint', tint=BLACK); plate(m, [(-6.23, -.25), (0, 0), (0, E), (-1., E), (-1., 1.), (-6.23, 1.)], z0 + .02, tint=(.3, .29, .26))
    moulding(m, hi, [(0, z1 - .05), (.10, z1 - .03), (.10, z1 + .06), (-.05, z1 + .10)], 'paint', BLACK); T = (.30, .12, .07); m.add([(*hi[0], z1 + .1), (*hi[1], z1 + .1), (*hi[2], z1 + .1), (-6.6, E, 27.6), (-6.6, 3.2, 27.6), (-6.23, 3.2, 27.5)], [[1, 2, 3, 4], [0, 1, 4, 5]], 'plain', tint=T)
    m.add([(-6.6, .5, z0), (-6.6, E, z0), (-6.6, E, 27.6), (-6.6, .5, 25.6)], [[3, 2, 1, 0]], 'plain', tint=LIME); m.add([(-6.6, E - .01, 23.), (-.4, E - .01, 23.), (-1., E - .01, 25.6), (-6.6, E - .01, 27.6)], [[3, 2, 1, 0]], 'plain', tint=LIME)
    if not FAR:
        for a, b, c, d in ((lo[1], lo[2], hi[1], hi[2]), (lo[0], lo[1], hi[0], hi[1])):
            n = round(math.dist(a, b) / .15)
            for i in range(1, n): f = i / n; p = np.array(a) * (1 - f) + np.array(b) * f; g = math.dist(a, b) * f; q = p + np.array(c) - np.array(a) if a != lo[1] else np.array([-1.02, max(p[1], 1.02)]); u = 1 if a != lo[1] or p[1] > 1.02 else (p[1] - .55) / .47; e = np.array([p[0], p[1]]); h = np.array([-.55 - .47 * u, p[1]]) if a == lo[1] else np.array([min(p[0], -.55 - .0), p[1] + .47]) if p[0] < -1.02 else np.array([p[0], p[1] + (-.55 - p[0]) * 1.]); z = z0 + (z1 - z0) * (u if a == lo[1] else 1 if p[0] < -1.02 else (-.55 - p[0]) / .47); z > z0 + .1 and tube(m, [(*e, z0), (*h, z)], .020, 'paint', 4, tint=mul(BLACK, RND.uniform(.8, 1.6)))
    def dormer(t, c):
        a, b, zs = c - .50, c + .50, 25.80; h = segment(c, 1.0, z0, zs, .20)
        slab(t, h, [rect(c, .80, z0 + .08, zs - .04)] if not FAR else [], -1.5, -.42, 'paint', BLACK, back=False); w = rect(c, .80, z0 + .08, zs - .04)
        if FAR: face(t, -.41, c - .38, c + .38, z0 + .1, zs - .05, 'paint', SASH); [face(t, -.40, c + s * .18 - .11, c + s * .18 + .11, z0 + .3, zs - .15, 'glass') for s in (-1, 1)]; return
        hole(t, w, -.42, -.52, 'paint', BLACK); glass(t, w, -.52); leaves(t, c, .80, z0 + .08, zs - .04, -.52, SASH, (.42,), .07, .12, .22, .06); r = segment(c, 1.12, zs - .06, zs - .02, .23)[1:-1]; slab(t, ccw([*r, *[(y, z + .07) for y, z in r[::-1]]]), (), -1.5, -.34, 'paint', BLACK, back=False)
    [dormer(m, c) for c in MID]; side(m, lambda t, n: [dormer(t, c) for c in (1.75, 4.30)])
def stains(m):
    for d in UP: runs(m, .006, 1.2 if not d else .7, E, 15.8 + d, .7); side(m, lambda t, n: runs(t, .006, 0, n - .5, 15.8 + d, .7)); runs(m, .553, 0, E, 16.36 + d, .16)
    runs(m, .066, 1.2, 3.8, 9.56, .5); runs(m, .066, 6.2, E, 9.56, .5); runs(m, .096, 0, 1.1, 15.3, 1.6); runs(m, .096, 0, 1.1, 9.4, .7)
def ribbon(m):
    """The green ribbon tied round the house: thin cloth with folds, front and back."""
    def cloth(P):      # grid of points (rows, columns, 3); drawn from both sides
        P = np.asarray(P, float); a, b = P.shape[:2]; f = [[i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j] for i in range(a - 1) for j in range(b - 1)]; n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9
        t = mul(GREEN, 1); m.add((P + n * .008).reshape(-1, 3).tolist(), f, 'matt', True, t); m.add((P - n * .008).reshape(-1, 3).tolist(), [q[::-1] for q in f], 'matt', True, mul(t, .8))
    a, b = L(40, 1), L(10, 1); z = np.linspace(12.50, 24.86, a + 1); w = np.linspace(-1, 1, b + 1); y0 = 2.33 - .10 * (z - 12.5) / 12.4
    cloth([[(.60 + (0 if FAR else .012 * math.sin(3 * v + z_ * 2.1) + .008 * math.sin(9 * v + z_)) - .10 * (z_ < 13.4), y + .43 * v, z_) for v in w] for z_, y in zip(z, y0)])
    path = around(.62); s = [np.linspace(path[0], path[1], L(16, 1) + 1)[:-1], np.linspace(path[1], path[2], L(26, 1) + 1)]; p = np.vstack(s); g = np.linspace(-1, 1, L(6, 1) + 1)
    cloth([[(q[0] + (0 if FAR else .010 * math.sin(i * 1.7 + v * 2) * (0 < i < len(p) - 1)), q[1], 16.90 + .43 * v) for i, q in enumerate(p)] for v in g])
    c = np.array([.70, 2.30, 16.90]); u = np.linspace(0, 1, L(17, 4)); v = np.linspace(-1, 1, L(7, 2))
    for k in (45, 135, 225, 315):
        d = np.array([0, math.cos(math.radians(k)), math.sin(math.radians(k))]); e = np.array([0, -d[2], d[1]]); r = 1.38 * np.sin(PI * u) ** .75; out = -.03 + .60 * u + .16 * np.sin(PI * u) - .45 * u ** 4
        cloth([[c + d * (R_ * (1 + .10 * h * h)) + e * h * (.27 + .22 * R_ / 1.38) + np.array([O_ + .05 * h * h, 0, 0]) for R_, O_ in zip(r, out)] for h in v])
    q = [(2.30, 16.42), (2.78, 16.90), (2.30, 17.38), (1.82, 16.90)]; K.prism(m, q, .62, 1.18, 'matt', 0 if FAR else .09, GREEN)
def lettering_(m):
    lettering(m, 'Maria João Bahia', 2.75, 11.60, 1.95, 1.206, 'Times New Roman.ttf', SASH); lettering(m, 'PORTUGUESE JEWELRY DESIGNER', 7.35, 11.61, 2.30, 1.206, 'Times New Roman.ttf', SASH)
    for z0, z1, w in FL:
        for c in MID: [lettering(m, s, c + .29, z1 - .98 - .12 * i, k, -.194, 'Times New Roman.ttf', SASH) for i, (s, k) in enumerate((('Maria', .29), ('João', .23), ('Bahia', .27)))]; lettering(m, 'B', c - .29, z1 - 1.32, .10, -.194, 'Times New Roman Italic.ttf', SASH); FAR or [tube(m, [(-.194, c - .29 + x, z1 - 1.18), (-.194, c - .29 + x * 1.5, z1 - 1.02)], .012, 'paint', 4, tint=SASH) for x in (-.08, -.04, 0, .04, .08)]

PARTS = dict(front=[front], stone=[corner, ledges], rails=[rails], ground=[ground, awning, signs], attic=[attic], runs=[stains]); FARPARTS = dict(far=[front, corner, ledges, rails, ground, awning, attic]); BRANDS = dict(ribbon=[ribbon], names=[lettering_])
CAMS = dict(front=((24., 4.6, 10.6), (0, 4.4, 16.8), 32), avenue=((13., -13., 10.6), (-1., 3., 16.6), 28), close=((5., 6.4, 10.5), (0, 4.6, 12.2), 22), door=((3.6, 3.4, 10.5), (0, 5.4, 10.4), 24))
PHOTOS = dict(photo=(32.572, -8.319, 12.484, .321, .128, .010, 3262.3, 1280, 1596)); BLOCKS = [(-12, -.1, E + .02, E + 14, 6, 32., (.55, .54, .50)), (-16, -6.25, -.3, 9.3, 6, 28., (.35, .42, .36))]
EYES = ((3., 3., 10.4), (3., 8., 10.4), (12., 5., 10.5), (4., -7., 10.4), (20., -14., 10.5), (18., 16., 10.5), (50., 4., 11.), (30., -20., 27.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 9.1, 9.2, 26.))
