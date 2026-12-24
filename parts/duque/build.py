# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Calçada do Duque: outline, ground between the flights, walls, house bodies, house fronts. The steps themselves come from the stairs kit in near.js. No Blender, half a minute:
uv run -q --with numpy --with shapely --with scipy --with pillow python -W ignore parts/duque/build.py      (first study.py, once)
-> place.json, floor.glb (light, carries the walking), part.glb, data/houses.json (rows.js), data/walls.json, data/stairs.json, data/things.json; check: node parts/duque/near.check.mjs"""
import json, math, sys, types; import numpy as np, shapely
from pathlib import Path; from shapely.geometry import LineString, Point, Polygon, box; from shapely.ops import unary_union
W = Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True
st = types.ModuleType('study'); st.HERE, st.ROOT, st.X0, st.X1, st.Y0, st.Y1 = W, R, -350, -90, -60, 100; st.CITY = R / 'parts/baixa_cross/cache/site2200'; sys.modules['study'] = st      # CITY: links to the project, far -> the city of r33 (NOTES.md)
sys.path[:0] = [str(R / 'parts/crucifixo'), str(R / 'parts/alfama'), str(R / 'parts/baixa_cross'), str(W)]; import place as C, simple, lines, duque as D; from rim import rim
big = lambda g: max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
F, (GT, GK) = C.feet(), simple.ground(); up = np.abs(np.cross(GT[:, 1] - GT[:, 0], GT[:, 2] - GT[:, 0])[:, 2]) > 1e-6; city_ = lines.Height(GT[up])
def city(x, y): v = float(city_([(x, y)])[0]); return v if math.isfinite(v) else float(D.laser(x, y))      # the simple city's ground: what lies beyond our border
O = D.outline(); up_ = GT[up]; tile_ = shapely.polygons(up_[:, :, :2]); mid_ = shapely.points(up_.mean(1)[:, :2]); REACH = shapely.intersects(tile_, D.APRON.buffer(-.02)) & ~shapely.contains(O, mid_) & (shapely.area(shapely.intersection(tile_, D.APRON)) > .1); REST = unary_union(tile_[REACH]).difference(O)      # triangles of an uncut city that would stay although they reach into our footway: ours as a whole
O = Polygon(big(unary_union([O, REST.buffer(.004, join_style='mitre')])).exterior); NEAR = unary_union([D.APRON, REST])
def rest(o): m = shapely.contains(o, mid_) & (shapely.distance(NEAR, mid_) < .3); return unary_union(shapely.make_valid(tile_[m])).difference(o)      # what the page takes away with a triangle whose middle is ours, although it lies beyond our border
for _ in range(4):      # the footway takes these rests in, else there are holes along its edge (1.2 m2, 24 December)
    g = rest(O)
    if g.area < 1e-3: break
    REST = unary_union([REST, g]); O = Polygon(big(unary_union([O, g.buffer(.004, join_style='mitre')])).exterior)
assert rest(O).area < .01, rest(O).area

# ---------- heights: a flight climbs evenly; the ground between two flights runs from the upper edge of one to the lower edge of the next
ends = [(LineString([f[0]['l'], f[0]['r']]), f[0]['z'], LineString([f[-1]['l'], f[-1]['r']]), f[-1]['z']) for f in D.FLIGHTS]
TOP = LineString([(D.TOP_X, 5), (D.TOP_X, 20)]); steps = unary_union(D.QUADS); level = [g for g in D.street.difference(steps.buffer(.001)).intersection(O).geoms if g.area > .5]
PAIRS = [(ends[i][2], ends[i][3], ends[i + 1][0], ends[i + 1][1]) for i in range(len(ends) - 1)]
def mix(p, la, za, lb, zb): a, b = la.distance(p), lb.distance(p); return (za * b + zb * a) / (a + b or 1)
def on_level(i, p):      # i: number of the piece of ground, foot to top
    if i == 0: return on_foot(p)
    if i == len(ends): z = city(D.TOP_X - .15, min(16., max(11.6, p.y))); return mix(p, ends[-1][2], ends[-1][3], TOP, z)
    return mix(p, *PAIRS[i - 1])
order = sorted(level, key=lambda g: D.AXIS.project(g.representative_point())); assert len(order) == len(D.FLIGHTS) + 1, [round(g.area, 1) for g in order]
def on_street(x, y):      # height anywhere in the street, on steps the slope through their edges
    p = Point(x, y); k = [(q.distance(p), a, b) for q, (a, b) in zip(D.QUADS, [(a, b) for f in D.FLIGHTS for a, b in zip(f, f[1:])])]; d, a, b = min(k, key=lambda t: t[0]); i = min(range(len(order)), key=lambda i: order[i].distance(p))
    return on_level(i, p) if order[i].distance(p) < d else mix(p, LineString([a['l'], a['r']]), a['z'], LineString([b['l'], b['r']]), b['z'])
def in_slot(s, x, y):      # side street: from our ground at its mouth to the city's at our border
    m = LineString([s.exterior.coords[0], s.exterior.coords[3]]); f = LineString([s.exterior.coords[1], s.exterior.coords[2]]); p = Point(x, y); q = m.interpolate(m.project(p)); t = m.distance(p) / (m.distance(p) + f.distance(p) or 1); t = t * t * (3 - 2 * t); return (1 - t) * (on_street(q.x, q.y) + city(x, y) - city(q.x, q.y)) + t * city(x, y)
KERB_N = LineString([(-150.69, 9.91), (-149.9, 10.18)])      # there the simple city's narrow pavement lies at 13.17, 22 cm over ours
def before_bar(x, y): z, d = 12.7 + .032 * max(0, y - 2), KERB_N.distance(Point(x, y)) / 1.2; return z + (13.12 - z) * max(0, 1 - d)      # the simple city's road beside it: 12.64 at y 2, 12.98 at y 10; ours lies 2 to 3 cm higher, its big triangles run on under ours
FOOT_ = Polygon(big(unary_union([order[0].buffer(.001), D.APRON.buffer(.001), REST.buffer(.004, join_style='mitre')])).exterior); FOOT_ = big(unary_union([FOOT_, O.intersection(FOOT_.buffer(.4)).difference(unary_union([D.street, *[D.house(h) for h in D.HOUSES]]))]).difference(D.FOOTWAY).intersection(O)); LEFTOVER = unary_union(tile_[shapely.intersects(tile_, FOOT_.buffer(-.02)) & ~shapely.contains(O, mid_)]).buffer(.05)      # LEFTOVER: slivers of an uncut city that still reach in
OUTER = big(shapely.line_merge(FOOT_.exterior.difference(unary_union([ends[0][0], LineString(D.LEFT[:2]), LineString(D.RIGHT[:2])]).buffer(.06))))
def low_edge(q): return before_bar(q.x, q.y) if D.FOOTWAY.distance(q) < .02 else city(q.x, q.y)
RIM = [(l.interpolate(t), h) for l, h in ((ends[0][0], ends[0][1]), (OUTER, None)) for t in np.arange(.025, l.length, .05)]; RIM_XY = np.array([(q.x, q.y) for q, _ in RIM]); RIM_Z = np.array([low_edge(q) if h is None else h for q, h in RIM])
def on_foot(p):      # one even footway from the lowest step, level all along, down to the ground around it: every point of both edges counts, the near ones most. Until 24 December it followed the simple city's ridge and buried the first steps under a heap (review)
    a, b = ends[0][0].distance(p), OUTER.distance(p)
    if b < .02: return low_edge(OUTER.interpolate(OUTER.project(p)))
    if a < .02: return ends[0][1]
    w = 1 / ((RIM_XY - (p.x, p.y)) ** 2).sum(1); z = float(w @ RIM_Z / w.sum()); return max(z, city(p.x, p.y) + .02) if a > .3 and LEFTOVER.contains(p) else z
def Z(x, y):
    p = Point(x, y)
    if FOOT_.buffer(.02).contains(p) and D.street.distance(p) > .02 and D.FOOTWAY.distance(p) > .02: return on_foot(p)
    if D.FOOTWAY.buffer(.05).contains(p): return before_bar(x, y)
    if D.NOTCH.contains(p): return on_street(x, y)
    s = min(D.SLOTS, key=p.distance)
    if D.street.distance(p) < .35 and s.distance(p) > .02: return on_street(x, y)
    return in_slot(s, x, y) if s.distance(p) < .5 else city(x, y)

# ---------- ground
def tiles(g, z, step=1.25):      # a region as triangles, each corner at the height z(x, y)
    out, (x0, y0, x1, y1) = [], g.bounds
    for x in np.arange(math.floor(x0 / step) * step, x1, step):
        for y in np.arange(math.floor(y0 / step) * step, y1, step):
            c = g.intersection(box(x, y, x + step, y + step))
            for q in getattr(c, 'geoms', [c]):
                if q.geom_type == 'Polygon' and q.area > 1e-4: out += [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms]
    seen = {}; T = np.array([[[*p[:2], seen.setdefault((round(p[0], 3), round(p[1], 3)), None) or seen.__setitem__((round(p[0], 3), round(p[1], 3)), z(p[0], p[1])) or seen[round(p[0], 3), round(p[1], 3)]] for p in t] for t in out]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < 0; T[n] = T[n][:, ::-1]; return T
SETT = {3, 4, 5}      # dark setts: cafe landing before the red school and the wide one above it (photos 1356, 1357); the rest pale limestone (1343, 1345)
def ground():
    T, K = [], []
    for i, g in enumerate(order):
        if i == 0: continue      # part of the foot below
        t = tiles(g, lambda x, y: on_level(i, Point(x, y))); T.append(t); K.append(np.full(len(t), 'sett' if i in SETT else 'cubes'))
    for s in D.SLOTS: g = unary_union([s, LineString(s.exterior.coords[1:3]).buffer(.4, cap_style='flat')]).difference(D.street).intersection(O); t = tiles(g, lambda x, y: in_slot(s, x, y)); T.append(t); K.append(np.full(len(t), 'sett'))
    t = tiles(D.FOOTWAY.intersection(O), before_bar, .5); T.append(t); K.append(np.full(len(t), 'sett'))      # dark cobbles up to the bar (photo 1160)
    t = tiles(D.NOTCH.difference(D.street).intersection(O), on_street, .5); T.append(t); K.append(np.full(len(t), 'sett'))
    t = tiles(FOOT_, lambda x, y: on_foot(Point(x, y)), .4); T.append(t); K.append(np.full(len(t), 'cubes'))
    t, k = C.clip(D.garden.intersection(O), GT, GK); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m = np.abs(n[:, 2]) > .3 * np.linalg.norm(n, axis=1) + 1e-9; t = t[m]; f = n[m][:, 2] < 0; t[f] = t[f][:, ::-1]; T.append(t); K.append(np.full(len(t), 'cubes'))
    line = [q for q in shapely.segmentize(shapely.geometry.polygon.orient(O).exterior, .4).coords]; near = unary_union([FOOT_, D.FOOTWAY]).buffer(.5); solid = unary_union([D.house(h) for h in D.HOUSES] + [D.BAR]).buffer(.1); floor_ = lines.Height(np.concatenate(T)); inner = O.buffer(-.02); down = []
    for a, b in zip(line, line[1:]):      # a stone edge 35 cm deep where the foot meets the road: one looked under the paving (review, 24 December)
        m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if not near.contains(m) or solid.contains(m): continue
        q = [shapely.ops.nearest_points(inner, Point(v))[0] for v in (a, b)]; za, zb = (float(v) for v in floor_([(v.x, v.y) for v in q]))
        if math.isfinite(za + zb): A, B, C_, D_ = (*a, za - .35), (*b, zb - .35), (*b, zb), (*a, za); down += [[A, B, C_], [A, C_, D_]]
    assert len(down) > 40; T.append(np.array(down)); K.append(np.full(len(down), 'kerb')); return T, K

# ---------- walls: everything that is no house. Linear colours; the walls specialist dresses them later
CREAM = (.70, .66, .56); RED, WHITE, STONE, GREEN, WINE, GLASS = (.27, .062, .042), (.72, .69, .61), (.52, .48, .40), (.012, .035, .022), (.26, .018, .022), (.03, .035, .04)
S, SC, SW, BLOCK = [], [], [], []      # triangles, colours, plaster (gets the wear of parts/walls) or not, lines to bump into
def tri(P, c): P = np.asarray(P, float); S.extend(P[[0, i - 1, i]] for i in range(2, len(P))); SC.extend([c] * (len(P) - 2)); SW.extend([c in (RED, WHITE, WINE, CREAM)] * (len(P) - 2))
def quad(a, b, z, c, out=0.):      # upright rectangle from a to b seen from its left-hand side... z = (low a, low b, high b, high a)
    l = math.dist(a, b); n = ((b[1] - a[1]) / l * out, -(b[0] - a[0]) / l * out); a, b = (a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]); tri([(*a, z[0]), (*b, z[1]), (*b, z[2]), (*a, z[3])], c)
def stop(a, b, z0, z1, thick):      # the walker feels a line only within 5 cm: lines every 9 cm through the wall
    l = math.dist(a, b); n = max(1, math.ceil(thick / .09))
    for i in range(n + 1): u = ((b[1] - a[1]) / l * thick * i / n, -(b[0] - a[0]) / l * thick * i / n); BLOCK.append([a[0] + u[0], a[1] + u[1], b[0] + u[0], b[1] + u[1], z0, z1])
def wall(P, top, colour, foot, back, thick=.36, cope=.13, band=None, bandc=None, solid=True):      # P: line, the street on its LEFT; top, foot, back(x, y): heights; band: height of the white foot
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b); n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); A, B = [(p[0] + n[0] * thick, p[1] + n[1] * thick) for p in (a, b)]; ta, tb = top(*a), top(*b); fa, fb = foot(*a) - .6, foot(*b) - .6; ba, bb = min(back(*A), fa + .5) - .6, min(back(*B), fb + .5) - .6; ca, cb = ta - cope, tb - cope
        tri([(*b, fb), (*a, fa), (*a, ca), (*b, cb)], colour); tri([(*A, ba), (*B, bb), (*B, cb), (*A, ca)], colour)
        o = .025; p = [(a[0] - n[0] * o, a[1] - n[1] * o), (b[0] - n[0] * o, b[1] - n[1] * o), (B[0] + n[0] * o, B[1] + n[1] * o), (A[0] + n[0] * o, A[1] + n[1] * o)]      # coping
        tri([(*p[1], cb), (*p[0], ca), (*p[0], ta), (*p[1], tb)], STONE); tri([(*p[3], ca), (*p[2], cb), (*p[2], tb), (*p[3], ta)], STONE); tri([(*p[0], ta), (*p[3], ta), (*p[2], tb), (*p[1], tb)], STONE); tri([(*p[0], ca), (*p[1], cb), (*p[2], cb), (*p[3], ca)], STONE)
        if band: h = lambda q: foot(*q) + band; e = .03; q0, q1 = (a[0] - n[0] * e, a[1] - n[1] * e), (b[0] - n[0] * e, b[1] - n[1] * e); tri([(*q1, fb), (*q0, fa), (*q0, h(a)), (*q1, h(b))], bandc or WHITE); tri([(*q1, h(b)), (*q0, h(a)), (*a, h(a)), (*b, h(b))], bandc or WHITE)
        solid and stop(a, b, min(fa, fb, ba, bb), max(ta, tb) + .2, thick)
def cut(P, step=.8): return [tuple(p) for a, b in zip(P, P[1:]) for p in np.linspace(a, b, max(2, math.ceil(math.dist(a, b) / step) + 1))[:-1]] + [tuple(P[-1])]
def panel(line, s, w, z0, h, frame, fill):      # door or window on a wall: stone frame, dark leaf. line: seen with the wall on the right, s along it
    L = LineString(line); a, b = L.interpolate(s - w / 2), L.interpolate(s + w / 2); a, b = (b.x, b.y), (a.x, a.y); quad(a, b, (z0, z0, z0 + h, z0 + h), fill, .045); l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); f = .17
    q = lambda t: (a[0] + u[0] * t, a[1] + u[1] * t)
    for t0, t1, lo, hi in ((-f, 0, z0, z0 + h + f), (l, l + f, z0, z0 + h + f), (0, l, z0 + h, z0 + h + f)): quad(q(t0), q(t1), (lo, lo, hi, hi), frame, .075)
def post(x, y, z, h=1.15, r=.17): POSTS.append([round(x, 2), round(y, 2), r, round(z - .2, 2), round(z + h, 2)])      # to bump into; the stone posts, trees and rings are drawn by parts/trees_lamps/duque_things.glb
POSTS = []
def body(rows, c):      # two outlines with the same points, convex: every face turned outwards
    A, B = np.array(rows, float); mid = np.concatenate([A, B]).mean(0)
    for P in [A, B, *(np.array([A[i - 1], A[i], B[i], B[i - 1]]) for i in range(len(A)))]: n = np.cross(P[1] - P[0], P[2] - P[0]) if len(P) == 4 else np.cross(P[1:] - P[0], np.roll(P[1:], -1, 0) - P[0])[:-1].sum(0); tri(P if n @ (P.mean(0) - mid) > 0 else P[::-1], c)
def pier(a, b, z):      # foot of the parapet (photos 1355, 1351): whitewashed block with round corners, on it the parapet's coping as a roll. a: end of the parapet, b: its next point, z: ground there
    l = math.dist(a, b); d = ((a[0] - b[0]) / l, (a[1] - b[1]) / l); at = lambda s, w: (a[0] + d[0] * s - d[1] * w, a[1] + d[1] * s + d[0] * w)      # s: out over the end, w: away from the stairs; the parapet lies at w 0 to .36
    k = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)]; W0, W1, R = .18 - .47, .18 + .47, .26
    ring = [at(-.35, W0)] + [at(.62 - R + R * u, W0 + R - R * v) for u, v in k[::-1]] + [at(.62 - R + R * u, W1 - R + R * v) for u, v in k] + [at(-.35, W1)]
    body([[(*p, q) for p in ring] for q in (z - .7, z + .74)], WHITE)
    side = [(-.45, z + .72), (.2, z + .72)] + [(.2 + .21 * math.cos(t), z + .93 + .21 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)[1:]] + [(-.45, z + 1.14)]      # the roll, seen from the side
    body([[(*at(s, w), q) for s, q in side] for w in (W0 + .1, W1 - .1)], STONE)
    stop(at(.5, -.2), at(-.35, -.2), z - .7, z + 1.3, .76)
def bar(a, b):      # front of the low bar (photos 1351, 1348, 1355; no name on it): t along it from the pier's end, z height, o out of the wall
    l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); at = lambda t, o: (a[0] + d[0] * t + d[1] * o, a[1] + d[1] * t - d[0] * o); ROOM, WARM, BLOCKS, PALE, YELLOW = (.42, .27, .13), (.62, .45, .26), (.31, .06, .065), (.60, .56, .48), (.62, .42, .06)
    def slab(t0, t1, z0, z1, o0, o1, c): ring = [at(t0, o0), at(t1, o0), at(t1, o1), at(t0, o1)]; body([[(*p, z) for p in ring] for z in (z0, z1)], c)
    holes = [(1.02 + .5 * i, 1.32 + .5 * i, 13.75, 14.7) for i in range(3)] + [(2.75, 3.7, 12.6, 15.05), (4.2, l - .25, 13.3, 14.95)]; ts = sorted({0., l, *(v for h in holes for v in h[:2])})
    for t0, t1 in zip(ts, ts[1:]):      # the wall, 30 cm thick, in strips around the openings
        h = next((h for h in holes if h[0] <= t0 and t1 <= h[1]), None)
        for z0, z1 in ([(12.2, 15.8)] if h is None else [(12.2, h[2]), (h[3], 15.8)]): slab(t0, t1, z0, z1, -.3, 0, WINE)
    for i, (t0, t1, z0, z1) in enumerate(holes):
        f, out = (.2, .07) if i == 3 else (.08, .05); slab(t0 - f, t0, z0, z1 + f, 0, out, PALE); slab(t1, t1 + f, z0, z1 + f, 0, out, PALE); slab(t0, t1, z1, z1 + f, 0, out, PALE); i == 3 or slab(t0 - f, t1 + f, z0 - .08, z0, 0, out + .03, PALE)      # stone frame
        quad(at(t0, 0), at(t1, 0), (z0, z0, z1, z1), GLASS if i < 3 else ROOM, -.26)
        if i > 2:      # bars before the lit room, goods and bottles without names behind the big window
            quad(at(t0, 0), at(t1, 0), (z1 - .75, z1 - .75, z1, z1), WARM, -.25)
            for x in ((t0 + .03, (t0 + t1) / 2, t1 - .03) if i == 4 else (t0 + .04, t1 - .04)): slab(x - .035, x + .035, z0, z1, -.2, -.15, GREEN)
            for z in ((z0 + .04, z1 - .04) if i == 4 else (z0 + .45, z0 + 2.0, z1 - .04)): slab(t0, t1, z - .04, z + .04, -.2, -.15, GREEN)
            if i == 3: slab(t0 + .07, t1 - .07, z0, z0 + .42, -.21, -.17, GREEN); slab(t0 + .12, t0 + .16, z0 + .85, z0 + 1.25, -.15, -.1, PALE)
            else:
                for z in (z0 + .35, z0 + .8): slab(t0 + .08, t1 - .08, z, z + .03, -.25, -.22, PALE); [slab(x, x + .07, z + .03, z + .03 + h, -.25, -.22, c) for x, h, c in zip(np.arange(t0 + .15, t1 - .2, .13), (.24, .28, .2, .28, .24, .3, .2, .26, .24, .28), ((.03, .07, .04), (.16, .05, .02), (.30, .22, .08)) * 4)]
    for t0, t1 in ((.9, 2.55), (3.9, l)): slab(t0, t1, 12.2, 13.02, 0, .10, PALE); slab(t0, t1, 13.02, 13.12, 0, .05, PALE)      # stone base
    k = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)]
    for i in range(6): z = 12.6 + .42 * i; R = .5; ring = [at(-.02, -.3)] + [at(-.02 + R - R * u, .12 - R + R * v) for u, v in k] + [at(.82, .12), at(.82, -.3)]; body([[(*p, q) for p in ring] for q in (z, z + .405)], tuple(c * (1.1 if i % 2 else .92) for c in BLOCKS))      # lower left part: big blocks round the corner
    body([[(*p, q) for p in [at(-.06, -.3), at(-.06, .02), at(.3, .17), at(.87, .17), at(.87, -.3)]] for q in (15.12, 15.24)], PALE)
    slab(-.02, l + .02, 15.42, 15.49, 0, .05, YELLOW); slab(-.05, l + .05, 15.49, 15.66, 0, .16, WINE); slab(-.08, l + .08, 15.66, 15.95, -.3, .26, WINE); [slab(t, t + .2, 15.1, 15.42, 0, .2, PALE) for t in (1.1, 1.75)]      # cornice, two corbels
def walls():
    r = D.RIGHT; f = lambda x, y: on_street(x, y); low = lambda x, y: min(city(x, y), f(x, y))
    wall(cut([r[0], r[1], r[2]]), lambda x, y: f(x, y) + 1.0, WHITE, f, lambda x, y: 12.3, cope=.18)      # parapet over the road, with its pier (photos 1355, 1351)
    pier(r[0], r[1], f(*r[0]))
    bend = (-160.6, 14.67); wall(cut([r[2], r[3], bend]), lambda x, y: 21.75, WHITE, f, low)      # white gable of the shed
    s0 = LineString([bend, r[4], r[5]]); K = [(0, 21.9), (3.4, 22.1), (4.4, 22.75), (7.6, 22.9), (8.6, 23.9), (12.5, 24.2), (14.8, 25.0), (16.5, 26.5), (18.0, 28.7), (18.9, 30.3), (20.6, 30.75), (30, 30.75)]; k = np.array(K)      # laser along the wall; swinging edge: photos 1340, 1345, 1389
    red = cut([bend, r[4], r[5]], .4); wall(red, lambda x, y: float(np.interp(s0.project(Point(x, y)), *k.T)), RED, f, low, band=.55)
    wall(cut([r[5], r[6]]), lambda x, y: 30.8, RED, f, city, band=.75); wall(cut([r[6], r[7], D.CORNER]), lambda x, y: 33.6, RED, f, city, band=.75)      # under the court behind
    edge = [(-197.95, 54.), (-198.55, 39.5), (-198.45, 36.1), (-196.45, 35.2), r[6]]; wall(cut(edge), lambda x, y: 33.6, RED, lambda x, y: min(city(x, y), 30.), lambda x, y: 28., solid=False)      # the court's east side: it stood as a thin slab with sky behind (review, 24 December); laser 33.6, photos 1356, 1383
    for t in shapely.constrained_delaunay_triangles(Polygon([*edge, r[7], D.CORNER, (-199.9, 54.)])).geoms: q = shapely.geometry.polygon.orient(t).exterior.coords[:3]; tri([(*p[:2], 33.57) for p in q], STONE)
    lift = lambda q: (q[0] + .014, q[1] - .048); wall(cut([lift(r[10]), lift(r[11])]), lambda x, y: 42.6, CREAM, f, city, cope=.22, band=.8, bandc=(.34, .31, .27))      # house 96527803: calm wall with a stone foot, 60 cm below the steps; it stood as bare streaked boards with a hole at its foot
    for m, w, h in ((s0.length - 1.0, 1.0, 2.1), (s0.length - 2.75, 1.4, 2.35)): p = s0.interpolate(m); panel(s0, m, w, f(p.x, p.y) + .06, h, WHITE, GREEN)      # the two green doors, numbers 14 and 16
    g = LineString([r[7], r[8]]); m = g.project(Point(-215.75, 38.66)); p = g.interpolate(m); P = cut([(p.x, p.y), r[8], r[9]]); wall(P, lambda x, y: max(35.0, f(x, y) + 2.3), RED, f, city, band=.95)      # garden wall beside the wide steps and the landing (1357)
    # low red bar under the parapet: its roof is a terrace (1348, 1351)
    ring = [(-149.12, 4.32), (-150.69, 9.91)]; q = list(D.BAR.exterior.coords)[:-1]; tri([(*p, 15.8) for p in q[::-1]], STONE) if D.BAR.exterior.is_ccw is False else tri([(*p, 15.8) for p in q], STONE); quad(r[1], ring[0], (12.2, 12.2, 15.95, 15.95), WINE); bar(*ring); stop(ring[1], ring[0], 11.5, 16.9, .18)
    l, q = D.across(76.3, D.ESE); [post(*(w := (l[0] + (q[0] - l[0]) * t, l[1] + (q[1] - l[1]) * t)), on_street(*w)) for t in (.2, .5, .8)]
    for y in (34.6, 36.9, 39.2, 41.5, 43.8): post(-234.75, y, 35.6)
    for q in ((-235.96, 42.15), (-235.96, 35.12)): post(*q, 35.6, 2., .8)

# ---------- houses
Y, W_ = dict(plaster='e6d49c'), dict(plaster='e9e3d2', joinery='white')
LOOK = {96301737: dict(plaster='e9dfb4', joinery='white'), 96301764: dict(plaster='e9e2cc', joinery='white', bal=2), 96301747: dict(plaster='e2cb8f', joinery='white', bal=1), 96301770: dict(plaster='dcbb7c', joinery='white'), 96301789: dict(plaster='dba892', joinery='white', age='patches'), 96301730: dict(plaster='e8d299', joinery='white'),
        96527794: dict(plaster='e4d6a0', joinery='white', age='streaks'), 96527796: dict(plaster='e8dcc0'), 96527820: dict(plaster='e6d6a4', joinery='white'), 96527816: dict(plaster='ece6d6', joinery='white'), 96527824: dict(plaster='e7dcbc', joinery='green', bal=1), 289598377: dict(plaster='ebe6d8', joinery='green', bal=1), 96527813: dict(plaster='e8e0cc', joinery='white', bal=1),
        96527804: dict(plaster='ded8cc', joinery='white'), 96527838: dict(plaster='d9dedc', tiles=[2, '9fb4bd'], joinery='green', bal=1), 96527800: dict(plaster='e8c566', joinery='green', bal=1, balustrade=1), 96301765: dict(plaster='8a4238', joinery='white', school=1), 96301731: dict(plaster='ddd8c8', joinery='white', quiet=1), 96527803: dict(plaster='e6e0d0', garden=1), 1068931570: dict(plaster='ebe7dc', joinery='white', quiet=1)}
TOPS = {96301770: 33., 96301789: 35.8, 96527794: 50., 96301765: 53.6, 96301730: 39.6, 1068931570: 20.6}      # eaves where the laser's low tenth hits a yard or a wall; the rest: that tenth
CAFE = {96301747: 1, 96301770: 1, 96301789: 1, 96301730: 1, 96527794: 1, 96527824: 1, 289598377: 1, 96527813: 1, 96527804: 1}      # cafes and small shops as plain fronts, no names
def houses():
    solid = {int(i): D.house(i) for i, w in D.MAP.items() if 'building' in w['tags'] and len(w['p']) > 3}; ways = unary_union([LineString(w['p']) for w in D.MAP.values() if 'highway' in w['tags'] and w['tags'].get('tunnel') != 'yes']); open_ = unary_union([D.street, *D.SLOTS, D.garden]); out, mine = [], {}
    for h in D.HOUSES:
        look = dict(LOOK[h]); quiet, school, bal, flat = look.pop('quiet', 0), look.pop('school', 0), look.pop('bal', 0), look.pop('garden', 0); top = TOPS.get(h, D.MAP[str(h)]['roof'][0]); p = list(shapely.geometry.polygon.orient(solid[h]).exterior.coords); others = unary_union([g for i, g in solid.items() if i != h]); mine[h] = []
        if flat: continue
        front = []
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L); see = [Point(a[0] + (b[0] - a[0]) * t + n[0] * 1.2, a[1] + (b[1] - a[1]) * t + n[1] * 1.2) for t in (.2, .5, .8)]
            front.append(L > 1.6 and not (h == 1068931570 and min(a[1], b[1]) > 12.5 and max(a[0], b[0]) < -157) and not (h == 1068931570 and a[0] < -159) and not any(others.contains(q) for q in see) and (bool(school and L > 5) or any(open_.contains(q) for q in see) or ways.distance(see[1]) < 5.5))
        for k, (a, b) in enumerate(zip(p, p[1:])):
            if not front[k]: continue
            a, b = np.array(a), np.array(b); L = float(np.hypot(*(b - a))); n = np.array([b[1] - a[1], a[0] - b[0]]) / L; z = lambda t: Z(*(a + (b - a) * t + n * .3)); slope = abs(z(1) - z(0)) / L; parts = max(1, math.ceil(L / 6.6)) if slope > .12 else max(1, math.ceil(L / 14)); mine[h].append((a, b))
            for i in range(parts):
                l = L / parts; zz = [round(z((i + t) / parts), 2) for t in np.linspace(.02, .98, 7)]; lo, hi = min(zz), max(zz); base = round(max((lo + hi) / 2, hi - 1.), 2); step = 3.35 if school else 3.0 if quiet else 3.15
                if school: rows_ = [top - 1.1 - 3.75 * (j + 1) + .9 for j in range(3) if top - 1.1 - 3.75 * (j + 1) > hi + 1.6][::-1]; band = max(3.0, rows_[0] - 1.0 - base) if rows_ else 3.
                else: rows_ = [q for j in range(9) if (q := top - .75 - step * (j + 1)) > hi + 2.75][::-1]
                f = dict(id=f'{h}_{k}{"abcdefghij"[i]}', a=(a + (b - a) * i / parts).round(3).tolist(), b=(a + (b - a) * (i + 1) / parts).round(3).tolist(), z=zz, base=base, top=round(top, 2), corner=[i == 0 and front[k - 1], i == parts - 1 and front[(k + 1) % (len(p) - 1)]], deep=4, wear=.55, ground='plaster', **look)
                f['bays'] = bays = [round((j + .5) * l / c, 2) for c in [max(1, round(l / (3.4 if school else 2.7)))] for j in range(c)]; w = l / len(bays); f['roof'] = 'mansard' if h == 96527800 else 'tile'
                if rows_:
                    f['band'] = round(rows_[0] - base - (.95 if school else .05), 2); f['floors'] = [[round(q - base + (0 if school else .75 if quiet or j == len(rows_) - 1 or w < 2.05 else .12), 2), 'bra' if school else 're' if quiet or j == len(rows_) - 1 or w < 2.05 else 'fr', None if school or quiet or j == len(rows_) - 1 or w < 2.05 else 'c' if j + 1 == bal else 'e', 'bars'] for j, q in enumerate(rows_)]
                    room = f['band'] - (hi - base) - .75; m = len(bays) // 2; ht = round(min(2.9, room), 2); shop = (h in CAFE) and any(D.street.buffer(.5).contains(Point(a + (b - a) * t + n * .8)) for t in (.3, .7))
                    f['shops'] = [] if school else [[y, round(min(1.05 if j == m else (1.5 if shop else .95), w - .75), 2), ht if j == m or shop else round(min(ht, 2.1), 2), 'house' if j == m and not (shop and i % 2) else ('cafe', 'cakes', 'display')[(i + j) % 3] if shop else 'shutter'] for j, y in enumerate(bays) if w > 1.45]
                    if not school and not f['shops']: f['shops'] = [[round(l / 2, 2), round(min(1.0, l - .8), 2), round(min(ht, 2.4), 2), 'house']]
                else: f.update(floors=[], ac=0, band=round(top - base - .8, 2), shops=[[round(l / 2, 2), round(min(1.0, l - .8), 2), round(min(2.2, top - hi - 1.), 2), 'house']])
                if h == 1068931570 and a[0] > -156.3 and b[1] > a[1] and a[1] > 10: f['shops'] = []      # photo 1160: towards the car park a blank white wall, windows only above
                out.append(f)
    roofed = {int(r['id'][1:]) for r in json.loads((W / 'data/roofs.json').read_text())}      # these bring walls and roof of their own (parts/roofs)
    for h in D.HOUSES:      # bodies: the simple city's own, a bit lower, without the walls our fronts replace
        t, kind = F[f'w{h}'][1:3]; t = t.astype(float).copy(); keep = np.ones(len(t), bool); top = TOPS.get(h, D.MAP[str(h)]['roof'][0])
        for a, b in mine[h]: L = np.hypot(*(b - a)); d = (b - a) / L; q, s = (t[:, :, :2] - a) @ [d[1], -d[0]], (t[:, :, :2] - a) @ d; keep &= ~((np.abs(q) < .7).all(1) & (kind == 0) & (s.mean(1) > -.5) & (s.mean(1) < L + .5))
        t[:, :, 2] -= .9 if mine[h] else 0; lift = np.maximum(t[:, :, 2] - top - 1.6, 0)
        t[:, :, 2] -= lift; hx = LOOK[h]['plaster']; c = [(int(hx[i:i + 2], 16) / 255) ** 2.2 * .9 for i in (0, 2, 4)]; keep &= h not in roofed; S.extend(t[keep]); SC.extend(np.where((kind == 1)[:, None], (.33, .125, .07), np.where((kind == 2)[:, None], (.38, .36, .33), c))[keep]); SW.extend((kind == 0)[keep])
        r = shapely.geometry.polygon.orient(big(F[f'w{h}'][0]).simplify(.12)).exterior.coords; w = t[kind == 0].reshape(-1, 3); BLOCK.extend([*b, *a, float(w[:, 2].min()) - 1, float(w[:, 2].max())] for a, b in zip(r, r[1:]))
    return out
LAMPS = [(96301764, .6), (96301770, .5), (96301730, .15), (96301730, .9), (96527794, .5), (96527820, .5), (289598377, .3), (96527804, .5)]
def things(fr):      # lanterns on the house walls, café tables on the landing before the school and above the upper flight (photos 1356, 1343); [piece, x, y, z, turn]
    out, rnd = [], np.random.default_rng(5)
    for h, t in LAMPS:
        q = [f for f in fr if f['id'].startswith(f'{h}_') and D.street.buffer(.6).contains(Point((np.array(f['a']) + f['b']) / 2))]; f = q[min(len(q) - 1, int(t * len(q)))]; (ax, ay), (bx, by) = f['a'], f['b']; L = math.dist(f['a'], f['b']); u = (.12 if len(q) > 1 else t) * L; x, y = ax + (bx - ax) * u / L, ay + (by - ay) * u / L; out.append(['lamp', x, y, Z(x + (by - ay) / L * .4, y - (bx - ax) / L * .4) + 4.6, math.atan2(ax - bx, by - ay)])
    for kinds, spots, turn in ((('parasol_white', 'table_checked', 'chair_dark_red'), [(-207.9, 32.9), (-211.3, 34.4), (-214.6, 35.9)], math.radians(155)), (('parasol_white', 'table_black', 'chair_black'), [(-284.4, 19.35), (-281.9, 20.1)], math.radians(196))):
        for x, y in spots:
            out.append([kinds[0], x, y, on_street(x, y), 0.])
            for s in (-1, 1):
                X, Y_ = x + math.cos(turn) * .85 * s, y + math.sin(turn) * .85 * s; out.append([kinds[1], X, Y_, on_street(X, Y_), turn])
                for e in (-1, 1): u, v = X - math.sin(turn) * .68 * e, Y_ + math.cos(turn) * .68 * e; out.append([kinds[2], u, v, on_street(u, v), turn + (math.pi if e > 0 else 0) + rnd.uniform(-.2, .2)])
    return [[k, *(round(float(a), 3) for a in v)] for k, *v in out]
if __name__ == '__main__':
    (W / 'data').mkdir(exist_ok=True); odd = [h for h in D.HOUSES if not O.contains(Point(F[f'w{h}'][1].reshape(-1, 3)[:, :2].mean(0)))]
    (W / 'place.json').write_text(json.dumps(dict(name='Calçada do Duque', add='addDuque', outline=[[round(x, 2), round(y, 2)] for x, y in O.exterior.coords[:-1]], hide=[[[round(x, 1), round(y, 1)] for x, y in big(F[f'w{h}'][0]).convex_hull.buffer(-.2).exterior.coords[:-1]] for h in odd], files=['ground/basalt', 'ground/pale', 'ground/kerb', 'ground/worn', 'trees_lamps/duque_things', 'props/cafe_baixa'], noCars=[]), ensure_ascii=False) + '\n')
    T, K = ground(); t, k = rim(O, *C.skirt(O, (GT, GK)), only=Polygon(json.loads((R / 'parts/sao_roque/place.json').read_text())['outline'])); T.append(t); K.append(k); T, K = np.concatenate(T), np.concatenate(K).astype('U8'); np.savez_compressed(W / 'cache/floors.npz', T=T.astype('f4'), M=K, uv=(T[:, :, :2] / 3).astype('f4'))
    walls(); fr = houses(); np.savez_compressed(W / 'cache/shell.npz', T=np.array(S).astype('f4'), C=np.array(SC).astype('f4'), W=np.array(SW))
    J = lambda n, d: (W / f'data/{n}.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    J('houses', fr); J('walls', dict(walls=[[round(float(v), 2) for v in w] for w in BLOCK], posts=POSTS)); J('things', things(fr)); J('stairs', D.FLIGHTS)
    C.H = W; src = (R / 'parts/baixa_cross/glb.py').read_text().replace('crucifixo_', 'duque_'); one = "tri['shell'] = g.mesh('duque_shell', S['T'].astype(float), c, 'duque_shell', .9)"; assert one in src; src = src.replace(one, "[g.mesh(f'duque_{n}', S['T'][w].astype(float), c[w], f'duque_{n}', r) for n, w, r in (('shell', ~S['W'], .9), *((f'plaster_{i}', S['W'] & (np.digitize(-S['T'].mean(1)[:, 0], (205, 234)) == i), 1.) for i in range(3)))]"); g = dict(__name__='glb', __file__=str(R / 'parts/crucifixo/glb.py')); exec(compile(src, 'glb.py', 'exec'), g); g['main']()
    print('outline', round(O.area), 'm2; middle outside:', odd, '; fronts', len(fr), '; not covered:', round(O.difference(unary_union([D.street, D.garden, D.BAR, D.FOOTWAY, D.APRON, REST, D.NOTCH, *D.SLOTS, *[D.house(h) for h in D.HOUSES]]).buffer(.05)).area, 1), 'm2 (thickness of the walls)')
