# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ways over the railway: road viaducts and footbridges, with parapets, pillars and stairs. Heights: laser surface along the ways (measured once on 23 December); the footbridge deck 6.3 m over the ground.
build(name, S, N, H, O) -> walls, floors (outlines where our floor counts although the ground is not ours)"""
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import substring, unary_union
import kit
from kit import lin
ALC = [(-3346, -234, -5.72), (-3358, -244, -4.0), (-3370, -255, -2.5), (-3377, -262, -1.5), (-3388, -274, -.3), (-3397, -287, .6), (-3404, -301, 1.1), (-3409, -317, 1.), (-3411.5, -332, .5), (-3409.5, -347, -.35), (-3411, -363, -1.6), (-3412.5, -379, -2.9), (-3414, -395, -4.2), (-3415, -405, -4.95), (-3416, -421, -6.0)]
EAST = [(-3409.5, -347, -.35), (-3404, -332, .5), (-3400, -317, 1.), (-3393, -303, 1.05), (-3382, -291, .5), (-3370, -280, -.3), (-3357, -272, -1.5), (-3342, -264, -2.9), (-3336, -261, -3.5), (-3322, -253, -4.9), (-3314, -249, -5.68)]
INF = [(-2840, -300, -5.88), (-2825, -305, -4.95), (-2810, -310, -4.1), (-2795, -316, -3.2), (-2781, -324, -2.2), (-2768, -332, -1.2), (-2752, -337, -.2), (-2738, -332, .6), (-2728, -319, .9), (-2723, -304, .5), (-2718, -288, -.3), (-2713, -273, -1.2), (-2708, -258, -2.1), (-2704, -243, -3.1), (-2699, -227, -3.78)]
FOOT = [(-4161, -419, -.2), (-4160.2, -485, -.2)]
DEEP = {9.4: .75, 9.2: .75, 9.6: 1.35}          # width: depth. The decks are as wide as the simple city's own viaducts (far-2200); what hangs out below is taken away by hide.py: run it again after a change here
STEEL = (9.4, 9.2); RUST, DARK = lin('#9c5a33'), lin('#6a3425')          # the Alcantara viaduct is orange-brown steel on slender columns with an open railing (photos riverside-796, 801); Infante Santo: concrete, no photo of it found
ROADS = dict(alcantara=[(ALC, 9.4), (EAST, 9.2), (INF, 9.6)], rocha=[], junqueira=[])
def smooth(c, step=6.5):
    from scipy.interpolate import PchipInterpolator, make_interp_spline
    c = np.array(c, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]; t = np.linspace(0, s[-1], int(s[-1]/step) + 1); k = min(3, len(c) - 1); return np.c_[make_interp_spline(s, c[:, :2], k=k)(t), PchipInterpolator(s, c[:, 2])(t)]
def lines(N, l, w, lift, Z, others, one_way):          # lanes from the map: the ramps have two lanes one way, over the railway and on Infante Santo both ways. Edge lines, middle line, dirty gutter, joints over the columns
    h = .042 + lift; white, dirt, seam = lin('#b9b8b0'), lin('#5b5853'), lin('#33322f'); S0 = l.project(Point(-3409.5, -347))
    def strip(a, b, o, half, C, dz=0.):
        for q in kit.lines(substring(l, a, b).difference(others)): kit.sweep(N('paint'), kit.cut(q, 4.), [(o - half, h + dz), (o + half, h + dz)], Z, C)
    for e in (-1, 1): strip(0, l.length, e*(w/2 - .2), .17, dirt, -.004); strip(.5, l.length - .5, e*(w/2 - .55), .06, white)
    both = l.length if w == 9.6 else 0 if one_way else l.length - S0; solid = l.length - both          # the last part of the main ramp, south of the fork
    if both > 1: strip(max(.5, solid), l.length - .5, 0, .06, white)
    for k in np.arange(1, solid - 3, 8.): strip(k, k + 3, 0, .06, white)
    for k in np.arange(9, l.length - 1, 19.): strip(k - .05, k + .05, 0, w/2 - .05, seam, .004)
def steel_deck(S, N, l, c, w, Z, H, others, i, wall):          # far file: deck, fascia, top rail, columns; near file: lower rail, posts, girders, cross beams, caps
    C = c[:, :2]; kit.sweep(S('steel'), C, [(w/2, -.45), (-w/2, -.45)], Z, DARK)
    for o in (.27*w, -.27*w): kit.sweep(N('steel'), C, [(o + .17, -.45), (o + .17, -1.1), (o - .17, -1.1), (o - .17, -.45)], Z, DARK)
    for k in np.arange(1.6, l.length, 3.2): p, q = l.interpolate(k - .1), l.interpolate(k + .1); N('steel').box([p.x, p.y, float(Z(p.x, p.y)[0]) - .78], [q.x - p.x, q.y - p.y], (.16, w - .5, .33), DARK)
    P, t, n, _ = kit.frames(c)
    for side in (-1, 1):
        for q in kit.lines(LineString(P + n*side*w/2).difference(others.buffer(-.15))):
            p = kit.cut(q, 13.); z = Z(*p.T); g = H(*p.T); out = lambda a, b, d: [(d, a), (d, b)] if side < 0 else [(d, b), (d, a)]          # a face that looks away from the road
            kit.sweep(S('steel'), p, out(-.45, .14, 0), Z, RUST); kit.sweep(S('steel'), p, out(.14, .02, -side*.02), Z, RUST)
            for a, G in ((.44, N), (.92, S)): kit.sweep(G('steel'), p, out(a, a + .13, 0), Z, RUST); kit.sweep(G('steel'), p, out(a + .13, a, -side*.05), Z, RUST)
            for k in np.arange(.4, q.length - .2, 2.): a, b = q.interpolate(k), q.interpolate(k + .1); N('steel').box([a.x, a.y, float(Z(a.x, a.y)[0]) - .42], [b.x - a.x, b.y - a.y], (.13, .2, 1.5), RUST)
            for k in range(len(p) - 1): low = min(z[k], z[k + 1]) - 1.15; gr = min(g[k], g[k + 1]); wall(p[k], p[k + 1], (gr - 1 if low - gr < 2.1 else low), max(z[k], z[k + 1]) + 1.1)
    for k in np.arange(9, l.length, 19.):
        p, q = l.interpolate(k), l.interpolate(k + .5); z = float(Z(p.x, p.y)[0]); u = np.array([q.x - p.x, q.y - p.y]); u /= np.hypot(*u); v = np.array([-u[1], u[0]])
        if z - 1.3 - float(H(p.x, p.y)[0]) < 1.9 or (others.distance(p) < 1 and i): continue
        N('steel').box([p.x, p.y, z - 1.5], u, (.5, w*.72, .42), DARK)
        for e in (-1, 1): x, y = np.array([p.x, p.y]) + v*e*w*.27; g = float(H(x, y)[0]); S('steel').box([x, y, g - .5], u, (.42, .42, z - 1.05 - g + .5), DARK); r = np.array(Point(x, y).buffer(.42, quad_segs=1).exterior.coords); [wall(a, b, g - 1, g + 3) for a, b in zip(r, r[1:])]
def build(name, S, N, H, O):
    walls, floors, decks = [], [], [(smooth(c), w) for c, w in ROADS[name]]; shape = [LineString(c[:, :2]).buffer(w/2, cap_style='flat') for c, w in decks]
    for c, _ in decks:          # where a ramp ends on our ground it meets it
        for i, j in ((0, 1), (-1, -2)):
            if O.contains(Point(c[i, :2])): g = float(H(*c[i, :2])[0]); c[j, 2] += (g - c[i, 2])*.6; c[i, 2] = g - .01
    def wall(a, b, z0, z1): walls.extend([[*a, *b, z0, z1], [*b, *a, z0, z1]])
    for i, (c, w) in enumerate(decks):
        l = LineString(c[:, :2]); deep = DEEP.get(w); foot = w - 2.8*bool(deep); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]
        def Z(x, y): return np.interp([l.project(Point(p)) for p in np.c_[np.atleast_1d(x), np.atleast_1d(y)]], s, c[:, 2])
        lift = .012*i; kit.sweep(S('floor_asphalt'), c[:, :2], [(-w/2, .03 + lift), (w/2, .03 + lift)], Z, lin('#c4c4c2'), 4); lines(N, l, w, lift, Z, unary_union(shape[:i] or [Polygon()]), i == 1)
        if w in STEEL: steel_deck(S, N, l, c, w, Z, H, unary_union([q for j, q in enumerate(shape) if j != i]), i, wall); continue
        kit.sweep(S('wall'), c[:, :2], [(w/2, .02), (w/2, -deep), (-w/2, -deep), (-w/2, .02)] if deep else [(w/2, .02), (w/2, -1.05), (w/2 - 1.2, -1.3), (-w/2 + 1.2, -1.3), (-w/2, -1.05), (-w/2, .02)], Z, lin('#a19d92'), 4)
        others = unary_union([q for j, q in enumerate(shape) if j != i] or [Polygon()])
        for side in (-1, 1):
            P, t, n, _ = kit.frames(c); e = LineString(P + n*side*w/2)
            for q in kit.lines(e.difference(others.buffer(-.15))):
                p = kit.cut(q, 13.); up = [(-.02, 0.), (-.02, .85), (.26, .85), (.26, -(deep or 1.05))] if side*1 > 0 else [(-.26, -(deep or 1.05)), (-.26, .85), (.02, .85), (.02, 0.)]; kit.sweep(S('wall'), p, up, Z, lin('#b1ada1'), 4); z = Z(*p.T); g = H(*p.T)
                for k in range(len(p) - 1): low = min(z[k], z[k + 1]) - 1.3; gr = min(g[k], g[k + 1]); wall(p[k], p[k + 1], (gr - 1 if low - gr < 2.1 else low), max(z[k], z[k + 1]) + 1.1)
        for k in np.arange(9, l.length, 19.):
            p, q = l.interpolate(k), l.interpolate(k + .5); z = float(Z(p.x, p.y)[0]); g = float(H(p.x, p.y)[0])
            if z - 1.3 - g > 3 and not (others.distance(p) < 1 and i): S('wall').box([p.x, p.y, g - .5], [q.x - p.x, q.y - p.y], (.9, foot*.55, z - 1.25 - g + .5), lin('#a19d92')); r = np.array(LineString([(p.x - .1, p.y), (p.x + .1, p.y)]).buffer(foot*.22, quad_segs=1).exterior.coords); [wall(a, b, g - 1, g + 3) for a, b in zip(r, r[1:])]
    if name == 'junqueira':          # footbridge -4161: deck, railing, stairs down to both sides; steps drawn, a smooth hidden ramp for the feet
        (x0, y0, zd), (x1, y1, _) = FOOT; w = 2.4; Z = lambda x, y: np.full(np.shape(x), zd); L = np.array([(x0, y0), (x1, y1)]); steel, con = lin('#c3c6c4'), lin('#a8a59b'); P = kit.cut(LineString(L), 5); kit.sweep(S('floor_concrete'), P, [(-w/2, 0), (w/2, 0)], Z, lin('#8f8d86'), 4); kit.sweep(S('wall'), P, [(w/2, 0), (w/2, -.7), (-w/2, -.7), (-w/2, 0)], Z, con, 4)
        flights = [((x0, y0 + .0), (x0 + 14., y0 - 1.), 'n'), ((x1, y1 + 1.3), (x1 + 14., y1 + .6), 's'), ((-4160.4, -465.6), (-4146.4, -466.9), 'm')]; gaps = []
        def rail(a, b, za, zb):
            a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.hypot(*(b - a))/1.6)); A = np.array([*a, za]); B = np.array([*b, zb]); up = np.array([0, 0, 1.])
            for h in (.35, .7, 1.08): N('bars').rod(A + up*h, B + up*h, .025, steel, 4)
            for k in np.linspace(0, 1, n + 1): N('bars').rod(A + (B - A)*k, A + (B - A)*k + up*1.08, .03, steel, 4)
            wall(a, b, min(za, zb) - .5, max(za, zb) + 1.1)
        for a, b, _ in flights:
            a, b = np.array(a), np.array(b); u = (b - a)/np.hypot(*(b - a)); v = np.array([-u[1], u[0]]); a = a + u*w/2; g = float(H(*b)[0]) + .02; m = int(round((zd - g)/.17)); run = np.hypot(*(b - a)); W_ = 1.9
            q = [a + v*W_/2, a - v*W_/2, b - v*W_/2, b + v*W_/2]; S('floor_hidden').quad([*q[1], zd], [*q[2], g], [*q[3], g], [*q[0], zd], con)
            for k in range(m): p0, p1 = a + u*run*k/m, a + u*run*(k + 1)/m; z = zd - (zd - g)*(k + 1)/m; N('wall').quad([*(p0 - v*W_/2), z], [*(p1 - v*W_/2), z], [*(p1 + v*W_/2), z], [*(p0 + v*W_/2), z], con); N('wall').quad([*(p0 - v*W_/2), z], [*(p0 + v*W_/2), z], [*(p0 + v*W_/2), z + (zd - g)/m], [*(p0 - v*W_/2), z + (zd - g)/m], con)
            S('wall').quad([*q[1], zd - .5], [*q[0], zd - .5], [*q[3], g - .5], [*q[2], g - .5], con)
            for e in (1, -1): p0, p1 = a + v*e*W_/2, b + v*e*W_/2; o = [[*p0, zd - .5], [*p1, g - .5], [*p1, g + .02], [*p0, zd + .02]]; S('wall').quad(*(o if e < 0 else o[::-1]), con); rail(p0, p1, zd, g)
            gaps.append((a, u, v)); mid = a + u*run*.8; wall(mid + v, mid - v, g - 1, float(g + (zd - g)*.2 - .6))          # nobody creeps under the low end
            floors.append([[round(float(c), 2) for c in p] for p in (a + v*1.6 - u*w, a - v*1.6 - u*w, b - v*1.6 + u*.5, b + v*1.6 + u*.5)])
        t = (L[1] - L[0])/np.hypot(*(L[1] - L[0])); n = np.array([-t[1], t[0]]); D = LineString(L)
        for e in (1, -1):
            cuts = sorted(D.project(Point(a)) for a, u, v in gaps) if (gaps[0][1] @ n)*e > 0 else []; s = 0.
            for k in [*cuts, None]:
                f = D.length if k is None else k - .95
                if f - s > .3: rail(L[0] + t*s + n*e*w/2, L[0] + t*f + n*e*w/2, zd, zd)
                s = 0 if k is None else k + .95
        for p in L: rail(p + n*w/2, p - n*w/2, zd, zd)
        for y in (-423.5, -438.6, -455.5, -470, -483): x = x0 + (y - y0)*(x1 - x0)/(y1 - y0); g = float(H(x, y)[0]); S('wall').box([x, y, g - .5], t, (.7, 1.5, zd - .65 - g + .5), con); r = np.array(Point(x, y).buffer(.9, quad_segs=1).exterior.coords); [wall(a, b, g - 1, g + 3) for a, b in zip(r, r[1:])]
        shape.append(D.buffer(w/2 + .3, cap_style='square'))
    for q in shape: floors += [[[round(x, 2), round(y, 2)] for x, y in g.simplify(.1).exterior.coords[:-1]] for g in getattr(q, 'geoms', [q])]
    return walls, floors

def beam(soup, path, wide, col):          # box along points (middle, height); wide across (v), both upright ends open
    """path: [(point on the middle line (x, y, z), height)], v taken from the first two points on the map."""
    P = np.array([p for p, _ in path], float); h = np.array([k for _, k in path], float)/2; u = P[-1, :2] - P[0, :2]; u /= np.hypot(*u); v = np.array([-u[1], u[0], 0])*wide/2; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; m = np.c_[-t[:, 2:]*u, (t[:, :2] @ u)]
    R = [P + v + m*h[:, None], P - v + m*h[:, None], P - v - m*h[:, None], P + v - m*h[:, None]]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        for i in range(len(P) - 1): soup.quad(R[a][i], R[b][i], R[b][i + 1], R[a][i + 1], col)
def swing(S, N, H, ends):          # swing bridge over the mouth of Doca de Alcantara, closed; looks and proportions: riverside-569 (there swung open), pivot: OpenStreetMap 206187514
    a, b = np.asarray(ends, float); l = float(np.hypot(*(b - a))); u = (b - a)/l; v = np.array([-u[1], u[0]]); g = H(*np.array([a, b]).T); top = float(g.max()) + .38; orange, grey = lin('#c8552b'), lin('#b3b7b8'); walls = []
    Z = lambda x, y: np.interp((np.c_[np.atleast_1d(x), np.atleast_1d(y)] - a) @ u, [0, 5, l - 5, l], [g[0] + .02, top, top, g[1] + .02]); P = kit.cut(LineString([a, b]), 5); at = lambda s, e, z: [*(a + u*s + v*e), top + z]
    kit.sweep(S('floor_concrete'), P, [(-2.2, 0), (2.2, 0)], Z, lin('#77695a'), 1.5); mid = 14.
    for e in (-1, 1):
        w = e*2.5; beam(S('stone'), [(at(0, w, -.3), 1.), (at(9, w, -.45), .8), (at(mid, w, -.55), 1.1), (at(20, w, -.45), .8), (at(l - 12, w, -.45), .8), (at(l - 8, w, -.2), 1.3), (at(l, w, -.15), 1.5)], .5, orange)
        beam(S('stone'), [(at(47.5, w, 2.05), .5), (at(50, w, 1.1), 1.3), (at(52.5, w, .3), 1.2)], .5, orange); beam(S('stone'), [(at(.5, w, .3), 1.2), (at(1.8, w, 1.2), 1.2), (at(3., w, 2.1), .5)], .5, orange)          # where the arch springs from the beam
        beam(S('stone'), [(at(3., w, 2.1), .5), (at(6.2, w, 4.4), .55), (at(9., w, 5.55), .7), (at(mid, w, 5.95), .55), (at(20., w, 5.7), .7), (at(25., w, 4.9), .6), (at(36., w, 3.45), .5), (at(47.5, w, 2.05), .5)], .5, grey)
        for s, k in ((8.6, -1), (19.6, 1)): beam(S('stone'), [(at(mid + k*.7, w, -.1), 1.1), (at(mid + k*1.4, w, 1.2), .8)], .5, orange); beam(S('stone'), [(at(mid + k*1.4, w, 1.2), .8), (at((mid + k*1.4 + s)/2 + k*.3, w, 3.2), .5), (at(s, w, 5.4), .75)], .5, grey)
        for s in np.arange(1.5, l, 2.): N('bars').rod(at(s, e*2.15, 0), at(s, e*2.15, 1.1), .03, grey, 4)
        for h in (.12, .6, 1.1): N('bars').rod(at(1.5, e*2.15, h), at(l - 1, e*2.15, h), .025, grey, 4)
        p, q = a + v*e*2.15, b + v*e*2.15; walls += [[*p, *q, top - 1, top + 1.3], [*q, *p, top - 1, top + 1.3]]
    for s in (9., 20.): S('stone').box([*(a + u*s), top + 5.35], v, (5.4, .4, .45), grey)
    return walls
