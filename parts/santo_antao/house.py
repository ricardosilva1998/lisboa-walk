# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Casa do Alentejo, inside: hall, twenty steps, Moorish courtyard with the walk behind its arches. Frame of the house: u along the front from (8.1, 251.5), v inwards, z. After photos 381, 384, 386, 391, 392, 444 (STUDY.md); looking only.
Sides of the courtyard are drawn once: x along the side, y outwards from the middle, z above the courtyard floor."""
import math
import numpy as np, shapely, shapely.affinity
from shapely import box as rect
import plan
from base import ROOT, Frame, Soup, lin
F = Frame(*plan.AL); CU, CV = (float(q) for q in F.local(plan.COURT)); H, OUT, Z0 = plan.COURT_HALF, 7., plan.COURT_Z
ZH, HALL, STAIR, INNER = .97, (9.55, 13.35), (4., 9.7), 1.52      # threshold = top of sao_domingos' two steps; HALL half a metre right of the door, so that the stair does not end in front of a pier; INNER: the agreed border line behind the front
GATE, N, CEIL = 10.9, 20, 8.6; STEP, STREET = (-.62, 0.), .635      # their two steps before the door, as a ramp to walk on (a floors area of place.json), from the street's height
GLASS_Z, APEX = 17.7, 20.3; ZS, BAND, UP = 2.25, 4.45, 4.8; ARCH_TOP = Z0 + 4.; LOFT = 4.35; RAISE = .45; T = .38
MARBLE, BASE, STUCCO, STUCCO2, RED, ROSE, STRIP, CREAM, GREY, WOOD, GOLD = lin('8d927f'), lin('26282a'), lin('a8794c'), lin('93603c'), lin('8a4632'), lin('b98a68'), lin('b9a983'), lin('e6cfa0'), lin('8c8467'), lin('2e2019'), lin('b5985e')
FLOOR, FLOOR2, TILE, TILE2, STONE, HALLW, IRON = lin('8c3b26'), lin('cfc8b8'), lin('566c80'), lin('d9d6c8'), lin('b9b09c'), lin('ead9b4'), lin('1d1d1f')
TURN = dict(V=(0, 1), U=(1, 0), v=(0, -1), u=(-1, 0)); HIGH = ('V', 'U')      # HIGH: the two sides whose walk lies three steps higher
def side(k):
    e = np.array(TURN[k], float); x = np.array([e[1], -e[0]])
    return lambda q: np.concatenate([np.array([CU, CV]) + q[..., :1] * x + q[..., 1:2] * e, q[..., 2:] + Z0], -1)
def shoe(cx, a, r, zs, lobes=0, n=5):
    """Horseshoe arch from right to left; a: half width where it springs, r: radius. lobes: scalloped edge."""
    zc = zs + math.sqrt(r * r - a * a); w0 = -math.asin((zc - zs) / r); k = n * lobes or 28; t = np.arange(k + 1) / k; w = w0 + t * (math.pi - 2 * w0); q = r - (.075 - .075 * np.sqrt(np.abs(np.sin(math.pi * lobes * t))) if lobes else 0 * t); p = [(cx + d * math.cos(o), zc + d * math.sin(o)) for d, o in zip(q, w)]; return [(p[0][0], zs), *p, (p[-1][0], zs)] if lobes else p      # the lobes end above the springing line: straight down to the capital
def hole(p, down=3.): return shapely.Polygon(p + [(p[-1][0], p[-1][1] - down), (p[0][0], p[0][1] - down)]).buffer(0)
def soffit(s, mat, p, y0, y1, rgb):
    m = np.mean(p, 0)
    for a, b in zip(p, p[1:]): s.faces(mat, [[(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]], rgb, (m[0] - (a[0] + b[0]) / 2, 0, m[1] - (a[1] + b[1]) / 2))
def mould(s, mat, prof, rgb, h=H):
    """Moulding round the courtyard, one side of it, mitred: prof [(how far it stands out, z)...] from bottom to top."""
    for (d0, z0), (d1, z1) in zip(prof, prof[1:]): a, b = h - d0, h - d1; P = np.array([(-a, a, z0), (a, a, z0), (b, b, z1), (-b, b, z1)]); s.add(mat, [P[[0, 1, 2]], P[[0, 2, 3]]], rgb)
RING, PIER = lin('8f5b40'), lin('a5674a')      # piers plain (photos 381, 444)
def column(s, x, y, z0, z1, r, rgb=MARBLE, cap=GOLD, mat='sa_gloss', n=12):
    b, c = min(.3, r * 1.6), min(.32, r * 2.2); s.lathe(mat, [(r * 1.5, 0), (r * 1.5, b * .5), (r * 1.15, b), (r, b)], (x, y, z0), BASE, n); s.lathe(*(('sa_marble', [(r, b), (r * .9, z1 - z0 - c)], (x, y, z0), WHITE) if rgb is MARBLE else (mat, [(r, b), (r * .9, z1 - z0 - c)], (x, y, z0), rgb)), n); s.lathe('sa_wall', [(r * .95, z1 - z0 - c), (r * 1.1, z1 - z0 - c * .9), (r * 1.1, z1 - z0 - c * .6), (r * 1.75, z1 - z0 - .03), (r * 1.75, z1 - z0)], (x, y, z0), cap, n)
def lantern(s, x, y, z, h=.34, r=.10, drop=.5):
    s.lathe('sa_lamp', [(.02, 0), (r, h * .2), (r, h * .75), (.03, h)], (x, y, z), lin('ffb35c'), 6); s.lathe('sa_metal', [(r * 1.25, h * .72), (r * .9, h * .85), (.02, h * 1.15)], (x, y, z), IRON, 6); s.lathe('sa_metal', [(.01, -.06), (r * .7, h * .02), (r * 1.15, h * .2)], (x, y, z), IRON, 6); s.bar('sa_metal', (x, y, z + h), (x, y, z + h + drop), .008, IRON)
    for i in range(6): w = math.tau * i / 6; s.bar('sa_metal', (x + r * 1.04 * math.cos(w), y + r * 1.04 * math.sin(w), z + h * .18), (x + r * 1.04 * math.cos(w), y + r * 1.04 * math.sin(w), z + h * .78), .007, IRON)
ARCHES = [(0., 1.05, 1.2, 17), (-2.835, .765, .89, 13), (2.835, .765, .89, 13)]
def arcade():
    s = Soup(); holes = [shoe(c, a, r, ZS, n) for c, a, r, n in ARCHES]; w = rect(-H, ZS, H, BAND).difference(shapely.union_all([hole(p) for p in holes]))
    for y, to in ((H, (0, -1, 0)), (H + T, (0, 1, 0))): s.plate('sa_carved_stars', w, lambda x, z, y=y: (x, y, z), WHITE, to)      # sa_carved_...: plaster patterns of parts/carved (near.js), plain white here
    for p, (c, a, r, n) in zip(holes, ARCHES):
        soffit(s, 'sa_wall', p, H, H + T, STUCCO); rim = shoe(c, a, r + .09, ZS, 0); rim = [(x, max(z, ZS)) for x, z in rim]; s.plate('sa_wall', hole(rim, .001).difference(hole(p)).intersection(rect(-H, ZS, H, BAND)), lambda x, z: (x, H - .012, z), RING, (0, -1, 0))
        for g in (-1, 1): x = c + g * (a + .15); column(s, x, H + T / 2, 0, ZS - .16, .095); s.box('sa_wall', x - .15, x + .15, H - .03, H + T + .03, ZS - .16, ZS, GOLD)
    for x in (-1.55, 1.55):
        s.box('sa_wall', x - .22, x + .22, H, H + T, 0, ZS, PIER, 'zZ'); y = H - .19; column(s, x, y, 0, 2.62, .145); s.box('sa_wall', x - .24, x + .24, y - .2, H, 2.62, 2.92, GOLD); s.box('sa_wall', x - .27, x + .27, y - .23, H, 2.92, 2.98, STRIP)
        for g in (-1, 1): column(s, x + g * .17, y - .08, 2.98, BAND, .045, n=8)
        lantern(s, x, y - .02, 3.4, .36, .10, .62)
    for g in (-1, 1): s.box('sa_wall', *sorted((g * 3.9, g * H)), H, H + T, 0, ZS, PIER, 'zZ')
    s.box('sa_wall', H, H + T, H, H + T, 0, ZS, PIER, 'zZ'); s.box('sa_carved_stars', H, H + T, H, H + T, ZS, LOFT, WHITE, 'zZ')
    mould(s, 'sa_wall', [(0, BAND), (.20, BAND + .03), (.24, BAND + .10), (.24, UP - .05), (.20, UP), (0, UP)], GREY)
    for i in range(27): c = -3.75 + i * .2885; s.plate('sa_wall', shapely.Point(c, BAND + .19).buffer(.085, 1), lambda x, z: (x, H - .245, z), STRIP, (0, -1, 0))
    return s
WHITE = np.ones(3); BAYS = [(0., .72, .50), (-2.835, .60, .42), (2.835, .60, .42)]
def upper():
    s = Soup(); top = 13.3; w = rect(-H, UP, H, 9.).difference(shapely.union_all([rect(c - a, UP, c + a, 7.2) for c, _, a in BAYS])); s.plate('sa_wall', w, lambda x, z: (x, H, z), ROSE, (0, -1, 0)); s.plate('sa_wall', rect(-H, 9., H, 11.), lambda x, z: (x, H, z), CREAM, (0, -1, 0))
    for x, h in ((-1.55, .172), (1.55, .172), (-H + .12, .12), (H - .12, .12)): s.box('sa_wall', x - h, x + h, H - .035, H, UP, 8.6, STRIP, 'vVzZ'); s.faces('sa_carved_vine', [[(x - h, H - .035, UP), (x + h, H - .035, UP), (x + h, H - .035, 8.6), (x - h, H - .035, 8.6)]], WHITE, (0, -1, 0)); [s.box('sa_wall', x + g * h - .02, x + g * h + .02, H - .05, H, UP, 8.6, CREAM, 'VzZ') for g in (-1, 1)]
    mould(s, 'sa_wall', [(0, 8.55), (.05, 8.58)], STRIP); mould(s, 'sa_carved_band', [(.05, 8.58), (.05, 9.0)], WHITE); mould(s, 'sa_wall', [(.05, 9.0), (.09, 9.02), (.09, 9.08), (0, 9.1)], STRIP); mould(s, 'sa_wall', [(0, 10.85), (.07, 10.9), (.07, 11.0), (.03, 11.02), (.03, 11.12), (.26, 11.42), (.26, 11.6), (.45, 11.75), (.70, 12.15), (.70, 12.3), (.90, 12.42), (.90, 12.62), (0, 12.75), (0, top)], GOLD * .85)
    for i in range(30): c = (i - 14.5) * .262; s.box('sa_wall', c - .075, c + .075, H - .24, H - .02, 11.12, 11.42, GOLD, 'VZ')
    for c, b, a in BAYS:
        p = shoe(c, a * .94, a * 1.02, 7.2, 0 if c == 0 else 9); s.plate('sa_carved_net', rect(c - a - .24, 7.2, c + a + .24, 8.5).difference(hole(p, .3)), lambda x, z: (x, H - .05, z), WHITE, (0, -1, 0)); soffit(s, 'sa_wall', p, H - .05, H + .0, STRIP); s.plate('sa_carved_lozenge', hole(p, .001).intersection(rect(-H, 7.2, H, 9)), lambda x, z: (x, H - .012, z), WHITE, (0, -1, 0))
        for g in (-1, 1):
            s.box('sa_wall', *sorted((c + g * (a + .2), c + g * (a + .24))), H - .05, H, UP, 7.2, CREAM, 'VzZ'); s.faces('sa_wall', [[(c + g * a, H, UP), (c + g * a, H + .3, UP), (c + g * a, H + .3, 7.2), (c + g * a, H, 7.2)]], RED, (-g, 0, 0)); column(s, c + g * (a + .02), H - .07, UP, 7.2, .062, lin('7d2a20'), GOLD, n=8)
            s.bar('sa_wood', (c + g * a * .5, H + .2, UP), (c + g * a * .5, H + .2, 7.2), .025, WOOD); s.bar('sa_wood', (c + g * (a - .03), H + .2, UP), (c + g * (a - .03), H + .2, 7.2), .035, WOOD)
        s.faces('sa_wall', [[(c - a, H, 7.2), (c + a, H, 7.2), (c + a, H + .3, 7.2), (c - a, H + .3, 7.2)]], RED, (0, 0, -1)); [s.faces('sa_wall', [[(c + a * x0, H + .23, z0), (c + a * x1, H + .23, z0), (c + a * x1, H + .23, z1), (c + a * x0, H + .23, z1)]], lin(h), (0, -1, 0)) for x0, x1, z0, z1, h in ((-1, -.62, UP, 7.2, 'd9cdb0'), (.62, 1, UP, 7.2, 'd9cdb0'), (-.62, .62, UP, 5.7, '4a3a2c'), (-.62, .62, 5.7, 6.75, '9c8660'), (-.62, .62, 6.75, 7.2, 'c9b48a'))]; s.bar('sa_wood', (c, H + .2, UP), (c, H + .2, 7.2), .03, WOOD); [s.bar('sa_wood', (c - a, H + .2, z), (c + a, H + .2, z), .022, WOOD) for z in (5.55, 6.5)]
        y, z0, z1 = H - .42, UP + .06, 5.72; s.box('sa_wood', c - b, c + b, H - .46, H, UP - .02, UP + .05, WOOD)
        for z, r in ((z0, .022), (z1, .035), (z1 - .14, .016)): s.bar('sa_wood', (c - b, y, z), (c + b, y, z), r, WOOD); [s.bar('sa_wood', (c + g * b, y, z), (c + g * b, H, z), r, WOOD) for g in (-1, 1)]
        k = 5 if c == 0 else 4; d = 2 * b / k; h = z1 - .14 - z0
        for i in range(k + 1): s.bar('sa_wood', (c - b + i * d, y, z0), (c - b + i * d, y, z1), .02 if 0 < i < k else .035, WOOD, (0, 1, 0))
        for i in range(k):      # stars of crossed bars
            m, e, q = c - b + (i + .5) * d, d / 2, (z0 + z1 - .14) / 2
            for g in (-1, 1): s.bar('sa_wood', (m - e, y, q - g * h / 2), (m + e, y, q + g * h / 2), .014, WOOD, (0, 1, 0)); s.bar('sa_wood', (m + g * e, y, q), (m, y, q + h * .28), .014, WOOD, (0, 1, 0)); s.bar('sa_wood', (m + g * e, y, q), (m, y, q - h * .28), .014, WOOD, (0, 1, 0))
    return s
def glass():
    """Glass pyramid with iron ribs, one of its four sides."""
    s = Soup(); a, z, t = H, GLASS_Z - Z0, APEX - Z0; s.faces('sa_glass', [[(-a, a, z), (a, a, z), (0, 0, t)]], lin('dfe6e4'), (0, .5, 1)); P = lambda x, k: (x, a * (1 - k), z + (t - z) * k); s.bar('sa_metal', P(-a, 0), P(0, 1), .05, lin('b9b3a0')); s.bar('sa_metal', P(-a, 0), P(a, 0), .05, lin('b9b3a0')); s.bar('sa_metal', P(-a * .45, .55), P(a * .45, .55), .035, lin('b9b3a0'))
    for i in range(-8, 9): x = i * .47; k = 1 - abs(x) / a; k > .05 and s.bar('sa_metal', P(x, 0), P(x, k), .014, lin('6b675c'))
    return s
def squares(s, area, z, step, h, rgb, turn=False, mat='sa_floor'):
    """Small squares set into a floor or wall: area is a polygon in (x, y), z(x, y) puts them in space."""
    x0, y0, x1, y1 = area.bounds; r = area.buffer(-h * 1.2); o = [(1, 0), (0, 1), (-1, 0), (0, -1)] if turn else [(1, 1), (-1, 1), (-1, -1), (1, -1)]; X, Y = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step)); k = shapely.contains_xy(r, X, Y); Q = [[z(x + a * h, y + b * h) for a, b in o] for x, y in zip(X[k], Y[k])]
    return Q
def raised(x=0): return shapely.union_all([rect(CU + H + T, CV - H, CU + OUT, CV + OUT), rect(CU - H, CV + H + T, CU + OUT, CV + OUT), rect(CU - OUT, CV + H + T, CU - H, CV + OUT)])
def floors(s):
    """What one sees of the floors (what one walks on: walking())."""
    put = lambda z: lambda x, y: (x, y, z); all_ = rect(CU - OUT, CV - OUT, CU + OUT, CV + OUT); up = raised(); low = all_.difference(up); ped = rect(CU - 1.15, CV - 1.15, CU + 1.15, CV + 1.15); court = rect(CU - H, CV - H, CU + H, CV + H); line = lambda g, a=.10: g.difference(g.buffer(-a, join_style=2)); ring = court.buffer(-.55, join_style=2)
    pale = shapely.union_all([line(ped), line(ring)]); s.plate('sa_floor', low.difference(pale), put(Z0), FLOOR, (0, 0, 1)); s.plate('sa_floor', pale, put(Z0), lin('9aa39a'), (0, 0, 1)); s.plate('sa_floor', up, put(Z0 + RAISE), FLOOR, (0, 0, 1))
    for g, z in ((ring.buffer(-.1).difference(ped), Z0), (court.difference(ring), Z0), (low.difference(court.buffer(T, join_style=2)), Z0), (up, Z0 + RAISE)):
        for p in getattr(g, 'geoms', [g]): s.faces('sa_floor', squares(s, p, put(z + .003), .30, .045, FLOOR2), FLOOR2, (0, 0, 1))
    for k in HIGH:      # three steps in the middle arch, a tiled low wall under the two others
        f = side(k); q = Soup()
        for i in range(3): q.box('sa_wall', -1.05, 1.05, H - .45 + .3 * i, H + T, 0, .15 * (i + 1) - .035, TILE, 'zV'); q.box('sa_wall', -1.07, 1.07, H - .47 + .3 * i, H + T + .001 * i, .15 * (i + 1) - .035, .15 * (i + 1), STONE, 'z')
        for x0, x1 in ((-3.9, -1.05), (1.05, 3.9)): q.box('sa_wall', x0, x1, H - .06, H + T, 0, RAISE - .05, TILE, 'zV'); q.box('sa_wall', x0, x1, H - .1, H + T + .01, RAISE - .05, RAISE, STONE, 'z'); q.faces('sa_wall', squares(q, rect(x0, .02, x1, RAISE - .06), lambda x, z: (x, H - .063, z), .17, .055, TILE2, True), TILE2, (0, -1, 0))
        for x in (-1.55, 1.55): q.box('sa_wall', x - .3, x + .3, H - .45, H, 0, RAISE - .05, TILE, 'zV'); q.box('sa_wall', x - .33, x + .33, H - .48, H, RAISE - .05, RAISE, STONE, 'zV'); q.faces('sa_wall', squares(q, rect(x - .28, .02, x + .28, RAISE - .06), lambda a, z: (a, H - .453, z), .17, .055, TILE2, True), TILE2, (0, -1, 0))
        s.take(q, f)
    q = Soup()      # and three where the flat walk meets the raised one, at its two ends
    for i in range(3):
        for a, b in (((CU + H + T, CU + OUT), CV - H - .6 + .3 * i), ((CU - OUT, CU - H), CV + H + T - .6 + .3 * i)): q.box('sa_wall', *a, b, (CV - H if a[0] > CU else CV + H + T) + .01, Z0, Z0 + .15 * (i + 1), STONE, 'zV')
    s.take(q)
def outer(s):
    """Outer walls of the walk: tiles, zigzag, dark red-brown plaster; coloured windows on two sides, the arch from the stair in front, doors on the fourth."""
    for k in TURN:
        f = side(k); q = Soup(); z0 = RAISE if k in HIGH else 0; w = rect(-OUT, 0, OUT, LOFT); cut = [];
        if k == 'v': m = CU - (HALL[0] + HALL[1]) / 2; p = shoe(m, 1.35, 1.42, 2.3); cut = [hole(p)]; soffit(q, 'sa_wall', p, OUT, OUT + .19, STUCCO); [q.faces('sa_wall', [[(m + g * 1.35, OUT, 0), (m + g * 1.35, OUT + .19, 0), (m + g * 1.35, OUT + .19, 2.3), (m + g * 1.35, OUT, 2.3)]], RED, (-g, 0, 0)) for g in (-1, 1)]
        w = w.difference(shapely.union_all(cut)) if cut else w; at = lambda y: lambda x, z: (x, y, z)
        # stars and zigzag border come from parts/walls (near.js, DRESS): plain white here, from the floor of that side up
        for a, b, c in ((0, z0, TILE), (z0, z0 + 1.5, (1, 1, 1)), (z0 + 1.5, z0 + 1.7, lin('20262c')), (z0 + 1.7, z0 + 1.95, STRIP), (z0 + 1.95, LOFT, WHITE)): q.plate('sa_carved_stars' if b == LOFT else 'sa_wall' if a > z0 else 'sa_gloss' if b == z0 else 'sa_tiles_high' if z0 else 'sa_tiles', w.intersection(rect(-OUT, a, OUT, b)), at(OUT), c, (0, -1, 0)) if b > a else None
        if k in HIGH:
            for x in (-2.835, 0, 2.835):
                p = [(x + .3 * math.cos(o), 3.98 + .3 * math.sin(o)) for o in np.linspace(0, math.tau, 17)[:-1]]
                q.box('sa_wall', x - .56, x + .56, OUT - .05, OUT, 2.2, 3.62, lin('cfc7b4'), 'V'); q.plate('sa_wall', shapely.Polygon(p).buffer(.07), at(OUT - .05), lin('cfc7b4'), (0, -1, 0)); q.plate('sa_colour', shapely.Polygon(p), at(OUT - .055), (1, 1, 1), (0, -1, 0)); q.faces('sa_colour', [[(x - .48, OUT - .055, 2.28), (x + .48, OUT - .055, 2.28), (x + .48, OUT - .055, 3.55), (x - .48, OUT - .055, 3.55)]], (1, 1, 1), (0, -1, 0))      # bare panes: rose and window come from parts/windows/leadlight.js
        if k == 'u':
            for x, a in ((-2.835, .6), (0., .85), (2.835, .6)):
                p = shoe(x, a, a * 1.06, 2.15); q.plate('sa_wall', hole(shoe(x, a + .12, a * 1.06 + .13, 2.15)).intersection(rect(-9, 0, 9, 9)), at(OUT - .03), GOLD, (0, -1, 0)); q.plate('sa_wood', hole(p).intersection(rect(-9, 0, 9, 9)), at(OUT - .04), WOOD, (0, -1, 0)); [q.box('sa_wood', *sorted((x + g * .06, x + g * (a - .1))), OUT - .07, OUT - .04, z, z + h, WOOD * 1.8, 'V') for g in (-1, 1) for z, h in ((.2, .75), (1.1, .9))]
                r = [(x + .3 * math.cos(o), 2.62 + .3 * math.sin(o)) for o in np.linspace(0, math.tau, 13)[:-1]]; q.plate('sa_colour', shapely.Polygon(r), at(OUT - .06), (1, 1, 1), (0, -1, 0))
        s.take(q, f)
    s.plate('sa_wall', rect(CU - OUT, CV - OUT, CU + OUT, CV + OUT).difference(rect(CU - H - T, CV - H - T, CU + H + T, CV + H + T)), lambda x, y: (x, y, Z0 + LOFT), RED * .8, (0, 0, -1))
def hall(s):
    u0, u1 = HALL; g = (GATE - .86, GATE + .86); m = (u0 + u1) / 2; end = CV - OUT - .19; put = lambda u: lambda v, z: (u, v, z)
    for u, to in ((u0, (1, 0, 0)), (u1, (-1, 0, 0))):
        s.plate('sa_wall', rect(INNER, ZH - .3, end, CEIL), put(u), HALLW, to); j = u + to[0] * .003; z = np.arange(ZH + .45, CEIL, .45)
        for i, a in enumerate(z): s.faces('sa_wall', [[(j, INNER, a), (j, end, a), (j, end, a + .012), (j, INNER, a + .012)]] + [[(j, b, a), (j, b + .012, a), (j, b + .012, min(a + .45, CEIL)), (j, b, min(a + .45, CEIL))] for b in np.arange(INNER + .4 + .5 * (i % 2), end, 1.)], HALLW * .45, to)
    w = rect(u0, ZH - .3, u1, CEIL); s.plate('sa_wall', w.difference(rect(g[0], ZH - 1, g[1], 3.4)), lambda u, z: (u, INNER, z), HALLW, (0, 1, 0)); [s.faces('sa_wall', [[(u, .9, ZH), (u, INNER, ZH), (u, INNER, 3.4), (u, .9, 3.4)]], HALLW * .8, (d, 0, 0)) for u, d in ((g[0], 1), (g[1], -1))]; s.faces('sa_wall', [[(g[0], .62, 3.4), (g[1], .62, 3.4), (g[1], INNER, 3.4), (g[0], INNER, 3.4)]], HALLW * .8, (0, 0, -1))
    p = shoe(m, 1.35, 1.42, Z0 + 2.3); s.plate('sa_wall', rect(u0, Z0 - .2, u1, CEIL).difference(hole(p)), lambda u, z: (u, end, z), HALLW, (0, -1, 0)); s.faces('sa_wall', [[(u0, INNER, CEIL), (u1, INNER, CEIL), (u1, end, CEIL), (u0, end, CEIL)]], CREAM, (0, 0, -1))
    # the window over the porch: daylight from the street through white and red glass
    s.box('sa_wall', GATE - .85, GATE + .85, INNER, INNER + .06, 5.35, 7.0, lin('d8cdb0'), 'v'); s.faces('sa_pane', [[(GATE - .7, INNER + .065, 5.5), (GATE + .7, INNER + .065, 5.5), (GATE + .7, INNER + .065, 6.85), (GATE - .7, INNER + .065, 6.85)]], lin('f2ecd8'), (0, 1, 0))
    for i in range(8): s.bar('sa_metal', (GATE - .7 + i * .2, INNER + .075, 5.5), (GATE - .7 + i * .2, INNER + .075, 6.85), .008, IRON); i % 2 and s.faces('sa_pane_red', [[(GATE - .7 + i * .2 - .05, INNER + .07, z), (GATE - .7 + i * .2 + .05, INNER + .07, z), (GATE - .7 + i * .2 + .05, INNER + .07, z + .16), (GATE - .7 + i * .2 - .05, INNER + .07, z + .16)] for z in np.arange(5.56, 6.7, .27)], lin('b8322a'), (0, 1, 0))
    # floor of the hall, cream and ochre tiles
    for i in range(round((u1 - u0) / .38)):
        for j in range(9): a, b = u0 + i * .38, .9 + j * .345; (b > INNER - .01 or g[0] - .2 < a < g[1]) and s.faces('sa_floor', [[(a, b, ZH), (a + .38, b, ZH), (a + .38, b + .345, ZH), (a, b + .345, ZH)]], lin('cdb68e') if (i + j) % 2 else lin('a9683f'), (0, 0, 1))
    r, t = (Z0 - ZH) / N, (STAIR[1] - STAIR[0]) / (N - 1)
    for i in range(N):
        v, z = STAIR[0] + i * t, ZH + (i + 1) * r; deep = t + .03 if i < N - 1 else CV - OUT - v; s.faces('sa_floor', [[(u0, v, z - r), (u1, v, z - r), (u1, v, z), (u0, v, z)]], STONE * .75, (0, -1, 0)); s.faces('sa_floor', [[(u0, v - .025, z), (u1, v - .025, z), (u1, v + deep, z), (u0, v + deep, z)]], STONE, (0, 0, 1)); s.faces('sa_floor', [[(u0, v - .025, z - .035), (u1, v - .025, z - .035), (u1, v - .025, z), (u0, v - .025, z)]], STONE * .9, (0, -1, 0))
        for a, b in ((u0 + .12, m - .55), (m + .55, u1 - .12)): s.faces('sa_floor', [[(a, v + .02, z + .003), (b, v + .02, z + .003), (b, v + .07, z + .003), (a, v + .07, z + .003)]], lin('2a2622'), (0, 0, 1))
    k = (Z0 - ZH) / (STAIR[1] - STAIR[0])
    for u, d in ((u0, 1), (u1, -1)):
        s.bar('sa_metal', (u + d * .09, STAIR[0] - .1, ZH + .95), (u + d * .09, STAIR[1] - .3, Z0 + .8), .022, GOLD); x = u + d * .22; s.box('sa_lamp', x - .08, x + .08, 6.32, 6.48, 5.02, 5.3, lin('ffc070')); s.lathe('sa_metal', [(.15, 0), (.04, .16)], (x, 6.4, 5.3), IRON, 4, True); s.bar('sa_metal', (u, 6.4, 5.42), (x, 6.4, 5.42), .012, IRON)
    s.lathe('sa_lamp', [(.03, 0), (.15, .16), (.17, .34), (.08, .46)], (m, 4.2, 5.3), lin('ffc070'), 10); s.bar('sa_metal', (m, 4.2, 5.76), (m, 4.2, CEIL), .012, IRON)
    porch(s)
def leads():
    """Lead lines of one pane, 1 wide and 1 high, after photo 386: long hexagons round two small discs. -> (line pieces, [(piece of glass, its colour)])"""
    half = [[(.12, 0), (.12, 1)], [(.5, 1), (.31, .90), (.12, .96)], [(0, .88), (.12, .88)], [(.31, .90), (.31, .77), (.12, .70)], [(0, .70), (.12, .70)], [(.31, .77), (.5, .72)], [(.12, .56), (.31, .50), (.31, .34)], [(0, .5), (.12, .5)], [(.31, .5), (.31, .77)], [(.31, .34), (.12, .27)], [(0, .30), (.12, .30)], [(.31, .34), (.5, .29)], [(.31, .34), (.31, .11), (.12, .05)], [(.31, .11), (.5, 0)], [(0, .12), (.12, .12)], [(.5, 1), (.5, .72)], [(.5, .29), (.5, 0)]]
    L = [shapely.LineString(l) for l in half] + [shapely.LineString([(1 - x, y) for x, y in l]) for l in half] + [shapely.affinity.scale(shapely.Point(.5, y).buffer(1, 3), .075, .038).exterior for y in (.66, .35)]; net = shapely.union_all([*L, rect(0, 0, 1, 1).exterior]); C = [lin(h) for h in ('b9dca0', 'eef2dc', '6fb277', 'e3edcf', '4f9a62', 'd3e6a8')]
    return [np.array(q.coords) for q in getattr(net, 'geoms', [net])], [(g, C[0] if g.area < .02 and (g.centroid.x < .12 or g.centroid.x > .88) else C[(round(g.area * 700) + round(abs(g.centroid.x - .5) * 40) + round(g.centroid.y * 9)) % 6]) for g in shapely.polygonize([*getattr(net, 'geoms', [net])]).geoms]
def porch(s):
    """Wind porch inside the street door (photo 386): green leaded glass in a dark frame with corner posts and a hood, open on its right side. The glass glows (paint.js): daylight behind it seen from the stair, the lamps of the hall seen from the door."""
    c, a, b, v0, v1, z1 = GATE, .98, .52, INNER, 2.95, ZH + 2.55; P = [(c - a, v0), (c - a, 2.05), (c - b, v1), (c + b, v1), (c + a, 2.05), (c + a, v0)]; lines, panes = leads()
    def panel(p, q, hall):      # hall: which side looks into the hall, +1 left of p -> q
        p, q = np.array(p), np.array(q); l = math.dist(p, q); d = (q - p) / l; n = np.array([-d[1], d[0]]); f = lambda T: np.concatenate([p + T[..., :1] * d + T[..., 1:2] * n, T[..., 2:] + ZH], -1); r = Soup(); x0, x1, y0, y1 = .07, l - .07, .86, 2.36; at = lambda x, y, o: (x0 + x * (x1 - x0), o, y0 + y * (y1 - y0))
        for k in ((0, l, 0, y0), (0, l, y1, 2.55), (0, x0, y0, y1), (x1, l, y0, y1)): r.box('sa_wood', k[0], k[1], -.03, .03, k[2], k[3], WOOD)
        for g in (-1, 1): r.box('sa_wood', x0 + .05, x1 - .05, *sorted((g * .03, g * .042)), .14, y0 - .12, WOOD * 1.7, 'v' if g > 0 else 'V')
        for g, rgb in panes: [r.plate('sa_stained', g, lambda x, y: at(x, y, .006 * o), rgb * (1. if o == hall else .55), (0, o, 0)) for o in (-1, 1)]
        for k in lines: [r.bar('sa_metal', p0 - e, p1 + e, .009, IRON, (0, 1, 0)) for p0, p1 in ((np.array(at(*u, 0)), np.array(at(*w, 0))) for u, w in zip(k, k[1:])) for e in [(p1 - p0) / np.linalg.norm(p1 - p0) * .005]]      # a little longer: no gap at the bends
        s.take(r, f)
    [panel(P[i], P[i + 1], 1) for i in (0, 1, 2, 4)]; panel(P[4], (P[4][0] + .86, P[4][1] - .34), 1)      # the open leaf stands against the right wall
    for x, y in P[1:5]: s.box('sa_wood', x - .045, x + .045, y - .045, y + .045, ZH, z1, WOOD, 'zZ')
    def off(o):      # the porch's outline moved out by o, mitred
        N = [np.array([-(q[1] - p[1]), q[0] - p[0]]) / math.dist(p, q) for p, q in zip(P, P[1:])]; M = [N[0], *[(m + n) / (1 + m @ n) for m, n in zip(N, N[1:])], N[-1]]; return [np.array(p) + m * o for p, m in zip(P, M)]
    prof = [('sa_wood', WOOD, -.05, z1 + .1), ('sa_wood', WOOD, -.05, z1 - .17), ('sa_wood', WOOD, .05, z1 - .17), ('sa_wood', WOOD, .05, z1 - .08), ('sa_wood', WOOD, .13, z1 + .03), ('sa_wood', WOOD, .13, z1 + .12), ('sa_wall', CREAM, .06, z1 + .12), ('sa_wall', CREAM, .06, z1 + .52)]
    for (_, _, o0, a0), (m, rgb, o1, a1) in zip(prof, prof[1:]):
        A, B = off(o0), off(o1)
        for i in range(5): n = np.array([-(P[i + 1][1] - P[i][1]), P[i + 1][0] - P[i][0]]) / math.dist(P[i], P[i + 1]); up = o0 - o1 if a1 == a0 else 0; s.faces(m, [[(*A[i], a0), (*A[i + 1], a0), (*B[i + 1], a1), (*B[i], a1)]], rgb, (0, 0, up) if up else (*n * (a1 - a0), o0 - o1))
    s.plate('sa_wall', shapely.Polygon(off(.06)), lambda x, y: (x, y, z1 + .52), CREAM * .8, (0, 0, 1)); s.plate('sa_wood', shapely.Polygon(P), lambda x, y: (x, y, ZH + 2.5), WOOD, (0, 0, -1))
PALMS = [(-3.05, 2.9), (3.05, 2.55), (2.9, -3.05), (-3.05, -2.7)]      # only their posts: the palms are parts/trees_lamps/palms_santo_antao.glb (street_small.py copies this list), near.js loads them
def things(s):
    at = (CU, CV, Z0); P = [(.97, 0), (.97, .10), (.92, .12), (.92, .30), (.99, .36), (.99, .44), (.90, .47), (.80, .44), (.76, .30), (.70, .14)]; s.lathe('sa_wall', P, at, lin('c9bda0'), 40); s.lathe('sa_gloss', [(.77, .33), (.01, .331)], at, lin('5c7f80'), 40); s.lathe('sa_wall', [(.26, .2), (.2, .3), (.13, .42), (.13, .55), (.2, .62), (.4, .74), (.42, .80), (.36, .80), (.10, .70), (.01, .70)], at, lin('c9bda0'), 24)
    p = (CU - .1, CV + 5.9, Z0 + RAISE); s.box('sa_gloss', p[0] - .25, p[0] + .25, p[1] - .25, p[1] + .25, p[2], p[2] + 1.05, BASE)
    d = np.load(ROOT / 'parts/statues/cache/angel_house.npz'); v = d['v'].astype(float); v = np.stack([v[:, 1], -v[:, 0], v[:, 2]], 1) + [p[0], p[1], p[2] + 1.05]; s.add('sa_figure', v[d['f']], d['col'][d['f']])      # winged figure from parts/statues (angel_house.py), its front to the courtyard
    for x in (2.835, -2.835): c = CU + x; s.box('sa_wood', c - .7, c + .7, CV + 6.35, CV + 6.8, Z0 + RAISE + .38, Z0 + RAISE + .46, WOOD); s.box('sa_wood', c - .7, c + .7, CV + 6.78, CV + 6.86, Z0 + RAISE + .46, Z0 + RAISE + 1.15, WOOD); [s.box('sa_wood', c + g * .62 - .04, c + g * .62 + .04, CV + 6.38, CV + 6.8, Z0 + RAISE, Z0 + RAISE + .7, WOOD) for g in (-1, 1)]
    for x, y in ((-3.1, -3.1), (3.1, -3.1), (3.1, 3.1), (-3.1, 3.1)): lantern(s, CU + x, CV + y, Z0 + 9.2, .62, .22, 2.6)
def inside():
    s = Soup(); one = arcade(); one.take(upper()); [s.take(one, side(k)) for k in TURN]; hall(s); outer(s); floors(s); things(s); g = Soup(); q = glass(); [g.take(q, side(k)) for k in TURN]; return s, g
def walking(z=0):
    """The smooth floor one walks on: [(name, corners)], stairs as ramps; and the walls and posts in the way."""
    A = []; c = lambda x0, x1, y0, y1, a, b=None, d=None: [(x0, y0, a), (x1, y0, a if b is None or d == 'y' else b), (x1, y1, a if b is None else b), (x0, y1, a if b is None or d == 'x' else b)]; X, Y = lambda x: CU + x, lambda y: CV + y; u0, u1 = HALL; e = STAIR[0] - .15
    A += [('steps', c(GATE - .86, GATE + .86, *STEP, STREET, ZH, 'y')), ('calcada', c(GATE - .86, GATE + .86, 0., INNER, ZH)), ('calcada', c(u0, u1, INNER, e, ZH)), ('steps', c(u0, u1, e, STAIR[1], ZH, Z0, 'y')), ('calcada', c(u0, u1, STAIR[1], Y(-OUT), Z0)), ('calcada', c(X(-OUT), X(OUT), Y(-OUT), Y(-H - .75), Z0)), ('calcada', c(X(-OUT), X(H + T), Y(-H - .75), Y(H), Z0))]
    A += [('steps', c(X(H + T), X(OUT), Y(-H - .75), Y(-H), Z0, Z0 + RAISE, 'y')), ('steps', c(X(-OUT), X(-H), Y(H + T - .75), Y(H + T), Z0, Z0 + RAISE, 'y')), ('steps', c(X(-1.05), X(1.05), Y(H - .45), Y(H + .3), Z0, Z0 + RAISE, 'y')), ('steps', c(X(H - .45), X(H + .3), Y(-1.05), Y(1.05), Z0, Z0 + RAISE, 'x')), ('calcada', c(X(H + .3), X(OUT), Y(-H), Y(OUT), Z0 + RAISE)), ('calcada', c(X(-OUT), X(H + .3), Y(H + .3), Y(OUT), Z0 + RAISE))]
    W, P = [], []; wall = lambda a, b, free, z0=Z0 - .2, h=3.: W.append((a, b, free, z0, z0 + h)); mid = (GATE, 2.4); m = (u0 + u1) / 2; end = Y(-OUT)
    wall((GATE - .86, 0), (GATE - .86, INNER), mid, ZH - .2); wall((GATE + .86, 0), (GATE + .86, INNER), mid, ZH - .2); wall((u0, INNER), (GATE - .86, INNER), (m, 5), ZH - .2); wall((GATE + .86, INNER), (u1, INNER), (m, 5), ZH - .2); wall((u0, INNER), (u0, end), (m, 5), ZH - .2, 7.); wall((u1, INNER), (u1, end), (m, 5), ZH - .2, 7.)
    for a, b in (((GATE - .98, INNER), (GATE - .98, 2.05)), ((GATE - .98, 2.05), (GATE - .52, 2.95)), ((GATE - .52, 2.95), (GATE + .52, 2.95)), ((GATE + .98, INNER), (GATE + .98, 2.05))): wall(a, b, mid, ZH - .2); wall(a, b, (2 * (a[0] + b[0]) / 2 - mid[0], a[1] + b[1] - mid[1]), ZH - .2)
    C = (CU, CV); wall((X(-OUT), end), (m - 1.35, end), C); wall((m + 1.35, end), (X(OUT), end), C); wall((X(OUT), end), (X(OUT), Y(OUT)), C); wall((X(OUT), Y(OUT)), (X(-OUT), Y(OUT)), C); wall((X(-OUT), Y(OUT)), (X(-OUT), end), C)
    for k in TURN:
        f = side(k); w = lambda x, y: tuple(float(q) for q in f(np.array([x, y, 0.]))[:2])
        for x in (-1.55, 1.55): P.append((*w(x, H + .08), .42, Z0 - .2, Z0 + 3))
        for x in (-3.75, -1.2, 1.2, 3.75): P.append((*w(x, H + T / 2), .16, Z0 - .2, Z0 + 3))
        if k in HIGH:
            for g in (-1, 1): a, b = w(g * 1.05, H - .06), w(g * (H + T), H - .06); wall(a, b, C, Z0 - .2, 1.3); a, b = w(g * 1.05, H + T), w(g * (H + T), H + T); wall(a, b, w(g * 2, OUT), Z0 - .2, 1.3)
    P += [(CU, CV, 1.0, Z0, Z0 + .8)] + [(CU + x, CV + y, .3, Z0, Z0 + 2) for x, y in PALMS] + [(CU - .1, CV + 5.9, .36, Z0, Z0 + 2.5)] + [(CU + x + d, CV + 6.6, .3, Z0, Z0 + 1.5) for x in (2.835, -2.835) for d in (-.45, 0, .45)]
    return A, W, P
