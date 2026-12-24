# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground: which surface lies where (map kerbs), how high (laser), and the stone patterns (photos 216 250 251 252 253 816). About 20 s:
uv run -q --with numpy --with scipy --with shapely --with pillow python parts/chiado/floor.py   -> data/field.json (heights, 1 m grid), data/outline.json, cache/floor.npz (triangles for build.py), shots/02-floor-plan.jpg"""
import json, math, pathlib, sys
import numpy as np, shapely, shapely.ops
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = ROOT / 'parts/chiado'
M = json.loads((HERE / 'data/map.json').read_text()); W = M['ways']; way = lambda k: [tuple(q) for q in W[str(k)]['p']]; cut = lambda k: [q for q in way(k) if -510 < q[0] < -100 and -345 < q[1] < -185]
# streets we pave: this line, minus every house. Where it crosses a street the simple city takes over (NOTES.md, Borders)
HULL = [(-113,-284),(-125,-279),(-149,-279),(-151.5,-262.5),(-161,-261.5),(-163,-272),(-279,-258),(-285.5,-243),(-293,-241.3),(-300,-250),(-330,-245),(-336,-220.5),(-345,-217),(-359,-210),(-380,-194.5),(-397,-190.5),(-400,-200),(-425,-194),(-432,-191),(-436,-200),(-460,-192),(-466,-190),(-483,-196),(-492,-196.5),(-492,-206),(-488,-215),(-492,-235),(-499,-241.5),(-499,-250),(-480,-252),(-471,-270),(-461,-271),(-450,-265),(-435,-280),(-442,-295.5),(-448,-309.2),(-436,-313.5),(-420,-300),(-385,-285),(-378.6,-294.7),(-368,-296),(-355,-290),(-345.5,-298),(-335.9,-297.5),(-325,-285),(-307.1,-306),(-299,-306),(-285,-300),(-269,-299),(-262,-298),(-240,-295),(-203,-306),(-189,-306),(-180,-300),(-146,-305),(-126.3,-312),(-115,-312),(-113.5,-299)]
CUTS = [((-121.5,-284),(-113,-284)),((-151.5,-262.5),(-161,-261.5)),((-285.5,-243),(-293,-241.3)),((-336,-220.5),(-345,-217)),((-383,-195),(-399,-196)),((-425.8,-193.6),(-432,-191.8)),((-456.7,-190.5),(-484,-196)),((-492,-196.5),(-492,-206)),((-499,-241.5),(-499,-250)),((-471,-270),(-461.5,-270.6)),((-448,-309.2),(-436,-313.5)),((-378.6,-294.7),(-368,-296)),((-345.5,-298),(-335.9,-297.5)),((-307.1,-306),(-299,-306)),((-269,-299),(-262,-298)),((-200.3,-306),(-189,-306)),((-126.3,-312),(-115,-312))]
houses = {k: Polygon(w['p']).buffer(0) for k, w in W.items() if 'building' in w['tags'] and len(w['p']) > 3 and w['p'][0] == w['p'][-1] and w['tags']['building'] not in ('roof', 'kiosk') and k not in ('717797505', '1579742360') and w['tags'].get('layer', '0')[0] != '-'}
built = unary_union(list(houses.values())).buffer(.02)
free = Polygon(HULL).buffer(0).difference(built); free = max(free.geoms, key=lambda g: g.area) if free.geom_type != 'Polygon' else free
free = free.buffer(-.4).buffer(.4).intersection(free); free = max(free.geoms, key=lambda g: g.area) if free.geom_type != 'Polygon' else free

# ---- raised pavements, from the kerb lines
loop = lambda *p: Polygon([q for a in p for q in a]).buffer(0)
raised = unary_union([
    loop([(-122.6, -345)], cut(1266306474), [(-189.6, -345)]), loop(cut(1266306476), [(-121, -270), (-121, -186), (-164, -186)]), loop(cut(1266306478)), loop([(-196.4, -345)], cut(1266306475), cut(1266306473), [(-306.2, -345)]),
    loop(cut(1266306477)), loop([(-343, -294.7), (-353, -345)], cut(1266306517)[3:], [(-384, -345)]), loop(cut(1266306485)), loop(way(1266306527)[:1], cut(1266306527), [(-345, -240), (-360, -186)]), loop(cut(1266306516), [(-398, -180), (-432, -180)]), loop(cut(1266306514), [(-432, -180), (-461, -180)]), loop(cut(1266306509)), loop(way(97306179)), loop(way(1266306499)), loop(way(1266306515)),
    loop([(-401.2, -251.6), (-390.4, -260.0), (-370, -269.3), (-367.4, -271.0), (-366.9, -273.5), (-377.6, -297)], [(-440, -340), (-470, -387), (-472, -387)], cut(1266306504)[::-1]),      # before Encarnação: the map has this kerb only in part, the rest is drawn 3.5 m before the front (photo 249)
    box(-113.9, -345, -100, -270), loop([(-500, -253.5), (-500, -247.8), (-470, -248.6), (-466, -250.6), (-466, -254), (-470, -256)])]).intersection(free).buffer(0)
raised = unary_union([g for g in getattr(raised, 'geoms', [raised]) if g.area > 3]); road = free.difference(raised)
road = unary_union([g for g in getattr(road, 'geoms', [road]) if g.area > 6]); raised = free.difference(road)

# ---- heights: laser, only where no house stands, smoothed over 2 m; at the cuts it runs into the simple city's ground
G = json.loads((HERE / 'data/ground.json').read_text()); lx = G['x0'] + 2 * np.arange(G['nx']); ly = G['y0'] + 2 * np.arange(G['ny']); z = np.array(G['z']); gx, gy = np.meshgrid(lx, ly)
mouth = Polygon(way(97362306)).buffer(1.2) if len(way(97362306)) > 3 else Point(0, 0).buffer(.1); ramp = LineString(way(1234495065)).buffer(2.5); step = Point(-450.4, -229.2).buffer(6.2)
clear = shapely.contains_xy(shapely.difference(free.buffer(2.5).union(unary_union([LineString(w['p']).buffer(5) for w in W.values() if w['tags'].get('highway') and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags']])).difference(built.buffer(.3)), unary_union([mouth, ramp, step])), gx, gy) & np.isfinite(z)
# Camões is a terrace: along its south side a wall drops up to 1.8 m to the street (laser, map way 1266306507), so there are two height fields, equal further than 8 m from the wall
EDGE = LineString([(-480, -229.6)] + way(1266306507) + [(-414, -239.0)]); TOP = max(shapely.ops.split(Polygon(way(97306179)).buffer(0), EDGE).geoms, key=lambda g: g.area)
RIM = unary_union([TOP.exterior.difference(EDGE.buffer(.25)), Point(-416.1, -240.1)])      # with the wall's east end: here the square is level with the street: the drop fades out over 4.5 m
def surface(use):
    fine = lambda s: gaussian_filter(np.where(use, z, 0), s) / np.maximum(gaussian_filter(use * 1., s), 1e-9)
    use = use & (np.abs(np.where(use, z, 0) - fine(3.)) < .45); near, mid, far_ = fine(.9), fine(3.), fine(9.); w1, w2 = (np.clip(gaussian_filter(use * 1., s) * k, 0, 1) for s, k in ((.9, 3), (3., 6)))
    return RegularGridInterpolator((ly, lx), (near * w1 + mid * (1 - w1)) * w2 + far_ * (1 - w2), bounds_error=False, fill_value=None)
at = lambda g: shapely.contains_xy(g, gx, gy); both, low, high = surface(clear), surface(clear & ~at(TOP.buffer(.6))), surface(clear & at(TOP.buffer(-.6)))
def laser(q, top):
    d = shapely.distance(shapely.points(q[:, ::-1]), EDGE); t = np.maximum(np.clip((d - 3) / 5, 0, 1), np.clip(1 - shapely.distance(shapely.points(q[:, ::-1]), RIM) / 4.5, 0, 1)); t = t * t * (3 - 2 * t); return both(q) * t + (high if top else low)(q) * (1 - t)
D = np.load(ROOT / 'far/cache/mesh.npz'); X = D['X']; c = X.mean(1); inb = (c[:, 0] > -530) & (c[:, 0] < -90) & (c[:, 1] > -360) & (c[:, 1] < -170); X = X[inb]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); flat = np.abs(n[:, 2]) > .8 * np.linalg.norm(n, axis=1); V = np.unique(X[flat].reshape(-1, 3).round(2), axis=0); city = LinearNDInterpolator(V[:, :2], V[:, 2]); open_edge = free.exterior.difference(built.buffer(.6)); cuts = unary_union([g for g in getattr(open_edge, 'geoms', [open_edge]) if g.length > 1.2]); shapely.prepare(cuts)      # our edge where the simple city's street goes on
def height(p, top=False):      # pavement level; the road lies .11 lower
    p = np.asarray(p, float).reshape(-1, 2); h = laser(p[:, ::-1], top); d = shapely.distance(shapely.points(p), cuts); t = np.clip(1 - d / 5, 0, 1); t = t * t * (3 - 2 * t); s = d < 5
    if s.any(): v = city(p[s]); v = np.where(np.isfinite(v), v, h[s]); h[s] = h[s] * (1 - t[s]) + (v + .0) * t[s]
    return h
KERB = .11
x1, y1 = np.arange(-520, -104, 1.), np.arange(-335, -184, 1.); gx1, gy1 = np.meshgrid(x1, y1); grid = [height(np.c_[gx1.ravel(), gy1.ravel()], t).reshape(gx1.shape) for t in (False, True)]; field = [RegularGridInterpolator((y1, x1), g, bounds_error=False, fill_value=None) for g in grid]; Hf = lambda p, top=False: field[top](np.asarray(p)[:, 1::-1])
# what is still missing at the edge (its streets have kerbs of their own), measured every 25 cm in the tiles the page shows, runs out over 5 m
sys.path.insert(0, str(ROOT / 'parts/cais_do_sodre')); import tiles
Q = tiles.read(free.buffer(5).bounds)[0]; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); Q, n = Q[np.abs(n[:, 2]) > 1e-3], n[np.abs(n[:, 2]) > 1e-3]
rim_ = np.array([g.interpolate(t).coords[0] for g in getattr(cuts, 'geoms', [cuts]) for t in np.arange(.05, g.length, .25)]); i, j = shapely.STRtree(shapely.polygons(Q[..., :2])).query(shapely.points(rim_), predicate='intersects'); theirs = np.full(len(rim_), np.nan)
theirs[i] = Q[j, 0, 2] - ((rim_[i] - Q[j, 0, :2]) * n[j, :2]).sum(1) / n[j, 2]; lack = theirs - (Hf(rim_) - KERB * (shapely.distance(shapely.points(rim_), road) < .02)); good = np.isfinite(lack) & (np.abs(lack) < .6); rim_, lack = rim_[good], lack[good]; print('edge: missing', np.percentile(lack, [0, 10, 50, 90, 100]).round(3).tolist(), 'points', len(lack)); near_rim = cKDTree(rim_)
def seam(p): d, k = near_rim.query(np.asarray(p)[:, :2], 3); w = 1 / (d + .02) ** 2; t = np.clip(1 - d[:, 0] / 5, 0, 1); return (lack[k] * w).sum(1) / w.sum(1) * t * t * (3 - 2 * t)
H = lambda p, top=False: Hf(p, top) + seam(p); grid = [g + seam(np.c_[gx1.ravel(), gy1.ravel()]).reshape(g.shape) for g in grid]
(HERE / 'data/field.json').write_text(json.dumps(dict(x0=-520, y0=-335, step=1, nx=len(x1), ny=len(y1), z=grid[0].round(3).tolist(), high=grid[1].round(3).tolist(), top=[[round(v, 2) for v in q] for q in TOP.exterior.coords[:-1]]), separators=(',', ':')))

# ---- patterns in dark stone, drawn flat in metres
band = lambda pts, w: LineString(pts).buffer(w / 2, cap_style='flat', join_style='mitre')
def motif():      # one scroll of the arabesque band, 1.1 m long and 1 m wide (photos 216, 245, 250): an open ring round a mushroom
    ring = lambda r0, r1, a0, a1, c: Polygon([(c[0] + r1 * math.cos(t), c[1] + r1 * math.sin(t)) for t in np.linspace(a0, a1, 14)] + [(c[0] + r0 * math.cos(t), c[1] + r0 * math.sin(t)) for t in np.linspace(a1, a0, 14)])
    a = ring(.37, .47, -.75, math.pi + .75, (.55, .47)); hat = ring(.10, .23, 0, math.pi, (.55, .55)); stem = Polygon([(.50, .66), (.60, .66), (.63, .20), (.47, .20)]); return unary_union([a, hat, stem, Point(.39, .52).buffer(.065, 6), Point(.71, .52).buffer(.065, 6), ring(.02, .10, math.pi, 2 * math.pi, (.55, .2))])
MOTIF = motif()
def arabesque(a, b, w=1.15):      # a band from a to b, the open side of the scrolls on its left
    L = math.dist(a, b); n = max(1, round(L / 1.1 / (w / 1.15))); s = L / n / 1.1; g = [affinity.translate(affinity.scale(MOTIF, s, w / 1.0 * .86, origin=(0, 0)), i * 1.1 * s, .08) for i in range(n)] + [box(0, 0, L, .07), box(0, w - .07, L, w)]
    return affinity.translate(affinity.rotate(unary_union(g), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), origin=(0, 0)), *a)
def net(area, turn, cell=.92, w=.085):      # photo 252: thin lines crossing at a slant, a small flower on every crossing
    x0, y0, x1_, y1_ = area.bounds; c = ((x0 + x1_) / 2, (y0 + y1_) / 2); R = math.hypot(x1_ - x0, y1_ - y0) / 2 + 2; n = int(R / cell) + 1; lines = [box(-R, i * cell - w / 2, R, i * cell + w / 2) for i in range(-n, n + 1)] + [box(i * cell - w / 2, -R, i * cell + w / 2, R) for i in range(-n, n + 1)]
    place = lambda g: affinity.translate(affinity.rotate(g, turn, origin=(0, 0)), *c); inner = affinity.rotate(affinity.translate(area, -c[0], -c[1]), -turn, origin=(0, 0)).buffer(.3)
    flower = unary_union([affinity.rotate(affinity.scale(Point(.105, 0).buffer(.05, 3), 1.2, .75), k * 60 + 30, origin=(0, 0)) for k in range(6)]); dots = [affinity.translate(flower, i * cell, j * cell) for i in range(-n, n + 1) for j in range(-n, n + 1) if inner.contains(Point(i * cell, j * cell))]
    return place(unary_union(lines).intersection(inner).union(unary_union(dots))).intersection(area)
west = Polygon([(-296.5, -240), (-298.5, -270.7), (-301.5, -290), (-330, -290), (-345, -278), (-356, -266), (-350, -250), (-335, -240)]).intersection(raised)      # the part without cars, Serpa Pinto to Largo do Chiado
isle = loop(way(97306179)).intersection(raised); edge = isle.buffer(-1.4); C = np.array((-450.4, -229.2)); along = math.atan2(2.5, -20.5)
dark = [net(g.buffer(-.05), 38) for g in getattr(raised.difference(west.buffer(.05)).difference(isle), 'geoms', []) if g.bounds[2] > -297 and g.bounds[0] > -308]
fronts_n = [(-310.3, -260.3), (-349.7, -255.4)]; fronts_s = [(-300.7, -274.9), (-327.6, -271.5)]
off = lambda p, q, d: [(x - (q[1] - p[1]) / math.dist(p, q) * d, y + (q[0] - p[0]) / math.dist(p, q) * d) for x, y in (p, q)]
scroll = [arabesque(*off(*fronts_n, 2.55)[::1]), arabesque(*off(*fronts_s[::-1], 2.55)[::1])]      # along both rows, 1.4 m off the houses
for t in np.arange(0, 1.01, 1 / 6): n_ = np.array(fronts_n[0]) * (1 - t) + np.array(fronts_n[1]) * t; s_ = n_ + np.array((-1.62, -13.2)); u = (s_ - n_) / np.linalg.norm(s_ - n_); scroll.append(arabesque(tuple(n_ + u * 2.6), tuple(s_ - u * 2.4), 1.9 if abs(t - 1 / 3) < .01 else 1.15))      # across the street; the one under Pessoa is wider (245, 272)
def figure(c, turn, s):      # the dark figures of Camões' island (812): two curls back to back and a bead, about 2 s long; few corners, it is paid in triangles
    arc = lambda cx, cy, r, a0, a1: [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a1, 7)]
    half = LineString([(0, -.55 * s), *arc(.5 * s, .2 * s, .5 * s, math.pi, -.35), (.55 * s, .12 * s)]).buffer(.15 * s, quad_segs=1, join_style='mitre', mitre_limit=1.5)
    g = unary_union([half, affinity.scale(half, -1, 1, origin=(0, 0)), Point(0, -.8 * s).buffer(.2 * s, quad_segs=2)]).simplify(.03)
    return affinity.translate(affinity.rotate(g, turn, origin=(0, 0)), *c)
def field_of(room, origin, angle, step, s):      # figures in rows along `angle`, every second one turned round; only whole ones, inside `room`
    u = np.array((math.cos(angle), math.sin(angle))); v = np.array((-u[1], u[0])); out = []
    for i in range(-16, 17):
        for j in range(-16, 17):
            g = figure(tuple(origin + u * i * step + v * j * step), math.degrees(angle) + 180 * ((i + j) % 2), s)
            if room.contains(g): out.append(g)
    return out
def ogee(room, origin, angle, L=2.9, H=5.2, w=.26):      # Largo do Chiado (253): one continuous ornament, waves in opposite step along `angle` that meet in pointed ovals, a bead in each
    u = np.array((math.cos(angle), math.sin(angle))); v = np.array((-u[1], u[0])); at = lambda a, b: origin + u * a + v * b; out = []; t = np.arange(-40, 40.1, H / 8)
    for j in range(-10, 11):
        out.append(band([at(a, j * L + (-1) ** j * L / 2 * math.sin(math.pi * a / H)) for a in t], w))
        for i in range(-8, 9): out.append(Point(at((i + .5) * H, (j + .5) * L)).buffer(.3 if (i + j) % 2 else .13, quad_segs=1 if (i + j) % 2 else 2))
    return [unary_union(out).intersection(room), room.difference(room.buffer(-.2))]
def boat(c, turn, a=4.4, h=1.55):      # in front of the statue (253): a pointed oval, scrolls on a middle line
    R = (a * a + h * h) / (2 * h); shape = Point(0, h - R).buffer(R, 96).intersection(Point(0, R - h).buffer(R, 96)); ring = shape.difference(shape.buffer(-.16)); inner = shape.buffer(-.34)
    return affinity.translate(affinity.rotate(unary_union([ring, inner.difference(inner.buffer(-.07)), arabesque((-a * .62, -.62), (a * .62, -.62), 1.25).intersection(inner)]), turn, origin=(0, 0)), *c)
medal = boat((-353.4, -265.4), -58); scroll = [g.difference(medal.convex_hull.buffer(.25)) for g in scroll] + [medal]
dark.append(unary_union(scroll).intersection(unary_union([west, medal.convex_hull]).intersection(raised.buffer(-.4))))
open_floor = west.intersection(raised.buffer(-.6)).difference(unary_union(scroll).buffer(.3)).difference(Point(-353.3, -269.6).buffer(3.2)).difference(Polygon([(-343.5, -273), (-337, -278.5), (-330, -270), (-336.5, -264.5)]))      # not on the statue or round the metro
dark += ogee(open_floor, np.array((-353.0, -262.0)), math.atan2(4.9, -39.4))
rings = lambda r, w: Polygon([(C[0] + (r + w / 2) / math.cos(math.pi / 8) * math.cos(along + (k + .5) * math.pi / 4), C[1] + (r + w / 2) / math.cos(math.pi / 8) * math.sin(along + (k + .5) * math.pi / 4)) for k in range(8)]).difference(Polygon([(C[0] + (r - w / 2) / math.cos(math.pi / 8) * math.cos(along + (k + .5) * math.pi / 4), C[1] + (r - w / 2) / math.cos(math.pi / 8) * math.sin(along + (k + .5) * math.pi / 4)) for k in range(8)]))
star = [rings(6.6, .55), rings(9.6, .5), rings(11.0, .5), rings(15.2, .5), rings(16.4, .7)]; ray = lambda a, r0, r1, o, w: band([(C[0] + r0 * math.cos(a) - o * math.sin(a), C[1] + r0 * math.sin(a) + o * math.cos(a)), (C[0] + r1 * math.cos(a) - o * math.sin(a), C[1] + r1 * math.sin(a) + o * math.cos(a))], w)      # Camões (811, 816): frames round the monument, three bars towards every side, scrolls in the fields between
for k in range(8):
    a = along + k * math.pi / 4; star += [ray(a, 6.6, 9.6, 0, .8), ray(a, 6.6, 9.0, .95, .4), ray(a, 6.6, 9.0, -.95, .4)] + [ray(a, 11.0, 15.2, o, .5) for o in (-1.6, 1.6)]; b = a + math.pi / 8; q0, q1 = [(C[0] + 13.6 * math.cos(b + e) , C[1] + 13.6 * math.sin(b + e)) for e in (.2, -.2)]; star.append(arabesque(q0, q1, 2.0))
rim = isle.buffer(-.75).difference(isle.buffer(-1.0)); star += [rim]; u_ = np.array((math.cos(along), math.sin(along))); v_ = np.array((-u_[1], u_[0]))      # outside the frames: broad bands both ways across the whole square, a figure in every field (812)
grid_ = [band([C + u_ * k - v_ * 30, C + u_ * k + v_ * 30], .8) for k in np.arange(-33, 34, 6.0)] + [band([C - u_ * 40 + v_ * k, C + u_ * 40 + v_ * k], .8) for k in np.arange(-21, 22, 6.0)]
outside = isle.buffer(-.9).difference(rings(16.4, .7).convex_hull.buffer(.1)); star += [g.intersection(outside) for g in grid_] + field_of(outside.difference(unary_union(grid_).buffer(.35)), C + u_ * 3 + v_ * 3, along, 6.0, 1.5)
dark.append(unary_union(star).difference(Point(C).buffer(6.0)).intersection(isle))
lines = raised.difference(isle).difference(west).buffer(-.55); lines = lines.difference(lines.buffer(-.16)); dark.append(lines.intersection(unary_union([g for g in getattr(raised, 'geoms', [raised]) if g.bounds[2] <= -297 or g.bounds[0] <= -308]).difference(isle)).difference(Point(-353.3, -269.6).buffer(2.6)))      # all other pavements: one dark line along the edge
dark = unary_union([d for d in dark if not d.is_empty]).buffer(0)

# ---- kerb stones, tram rails, zebra crossings
kerb = raised.buffer(0).difference(raised.buffer(-.28)).intersection(road.buffer(.29)); # RAMP: car park under Camões, 1 in 7 down to the west
RAMP = [(-433.2, -217.0), (-433.0, -213.7), (-452.5, -210.1), (-453.1, -213.4)]; pit = Polygon(RAMP); STAIR = np.array([(-342.2, -273.2), (-337.3, -277.2), (-331.8, -270.5), (-332.7, -269.1), (-333.8, -268.0), (-335.2, -267.1), (-336.6, -266.5)]); into = (STAIR[6] - STAIR[0]) / math.dist(STAIR[6], STAIR[0]); side = np.array([into[1], -into[0]]); at = STAIR[:2].mean(0) - into; half = abs((STAIR[1] - STAIR[:2].mean(0)) @ side)      # HOLE of monuments.py, b_metro
metro = Polygon([at - side * half, at + side * half, *STAIR[2:]]); assert metro.is_valid; hole = metro.union(pit); dark = dark.difference(kerb).difference(hole); light = raised.difference(kerb).difference(dark).difference(hole)
rails = []; JOIN = json.loads((HERE / 'data/seam_carlos.json').read_text()); C_ = np.array(JOIN['track']); U_ = np.array(JOIN['dir']) / np.linalg.norm(JOIN['dir'])
apron = np.load(HERE / 'cache/border.npz')['sett']; apron = apron[np.linalg.norm(apron.mean(1)[:, :2] - C_, axis=1) < 2.5]; apron = unary_union([Polygon(q) for q in apron[..., :2]]).buffer(.004).buffer(-.004)      # walk.py's strip at our border: cobbles in an asphalt street, and the rails stopped before it. Here it becomes asphalt with rails; build.py leaves those cobbles out
def joined(g):      # one rail: its last 5 m bend into Sao Carlos' line and end where its rails begin. Their steel and groove together are 12 cm wide with the middle 42.5 cm from the track's: ours comes from 45 cm
    if g.distance(Point(C_)) > 1: return g
    V_ = np.array([U_[1], -U_[0]]); c = shapely.get_coordinates(g); near = np.argmin(np.linalg.norm(c - C_, axis=1)); E = C_ + V_ * .425 * np.sign((c[near] - C_) @ V_); f = shapely.get_coordinates(shapely.segmentize(g, .5)); far_ = c[(c - C_) @ U_ >= 6]; f = f[(f - C_) @ U_ < 6]
    first = np.linalg.norm(c[0] - C_) < np.linalg.norm(c[-1] - C_); c = np.concatenate([f, far_] if first else [far_, f]); s = (c - C_) @ U_; t = np.clip(1 - s / 5, 0, 1); t = (t * t * (3 - 2 * t))[:, None]; c = (c * (1 - t) + (E + s[:, None] * U_) * t)[s > .05]; return LineString([E, *c] if first else [*c, E])
for k, w in W.items():
    if w['tags'].get('railway') == 'tram' and 'tunnel' not in w['tags']:
        l = LineString(w['p']).intersection(free)
        for g in getattr(l, 'geoms', [l]):
            if g.length > 1: rails += [joined(g.offset_curve(o)).buffer(.055, cap_style='flat') for o in (-.45, .45)]
rails = unary_union(rails).intersection(unary_union([free, apron.buffer(.12)])); groove = rails.buffer(-.036) if not rails.is_empty else rails; zebra = []
for (x, y), d, n in (((-261.3, -278.3), (-.99, .13), 7), ((-182.6, -282.9), (-.99, .13), 8), ((-146.4, -287.5), (-.99, .13), 7), ((-152.5, -281.5), (-.15, -.99), 6), ((-482.2, -231.9), (.1, .99), 7), ((-118.2, -284.7), (-.99, .1), 8)):      # white stones in the setts: (middle, direction of the bars' row, how many)
    for i in range(n): m = (i - (n - 1) / 2) * 1.0; zebra.append(band([(x + d[0] * m - d[1] * 1.6, y + d[1] * m + d[0] * 1.6), (x + d[0] * m + d[1] * 1.6, y + d[1] * m - d[0] * 1.6)], .5))
zebra = unary_union(zebra).intersection(road).difference(rails); light = light.difference(rails); dark = dark.difference(rails); kerb = kerb.difference(rails); setts = road.difference(rails).difference(zebra)
drive = lambda *kinds: unary_union([LineString(w['p']).buffer(9 if 'asphalt' in kinds else 5, cap_style='flat') for w in W.values() if w['tags'].get('surface') in kinds and w['tags'].get('highway') in ('residential', 'tertiary', 'secondary', 'tertiary_link', 'pedestrian') and len(w['p']) > 1])      # asphalt as mapped (Alecrim, Loreto, Serpa Pinto ...); at crossings the setts win
black = drive('asphalt').difference(drive('sett')).buffer(-.6).buffer(.6); asphalt = unary_union([setts.intersection(black), apron.difference(rails)]); setts = setts.difference(black)
# ---- triangles: every surface cut into a 2 m grid (it follows the hill), its corners lifted
def clip(g, *b):
    try: return shapely.make_valid(shapely.clip_by_rect(g, *b))
    except shapely.errors.GEOSException: return g.intersection(box(*b))      # the fast cut fails on some thin rings
def tris(area, drop, cell=2., top=None):
    if area.is_empty: return np.zeros((0, 3, 3))
    if top is None: return np.concatenate([tris(area.difference(TOP), drop, cell, False), tris(area.intersection(TOP), drop, cell, True)])
    out = []
    def split(g, i0, i1, j0, j1):      # halves again and again: cutting the whole pattern with every small square took minutes
        if g.is_empty: return
        if i1 - i0 > 1 or j1 - j0 > 1:
            if i1 - i0 >= j1 - j0: m = (i0 + i1) // 2; parts = ((i0, m, j0, j1), (m, i1, j0, j1))
            else: m = (j0 + j1) // 2; parts = ((i0, i1, j0, m), (i0, i1, m, j1))
            for a, b, c, d in parts: split(clip(g, a * cell, c * cell, b * cell, d * cell), a, b, c, d)
            return
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > 1e-5:
                for t in shapely.constrained_delaunay_triangles(q).geoms: out.append(shapely.get_coordinates(t.exterior if t.exterior.is_ccw else t.exterior.reverse())[:3])
    x0, y0, x1_, y1_ = area.bounds; split(area, math.floor(x0 / cell), math.ceil(x1_ / cell), math.floor(y0 / cell), math.ceil(y1_ / cell))
    p = np.array(out).reshape(-1, 2); return np.c_[p, H(p, top) - drop].reshape(-1, 3, 3)
def walls(area, top, bottom):      # upright faces of the kerb, only towards the road
    out = []; near = road.buffer(.02); shapely.prepare(near)
    for g in getattr(area, 'geoms', [area]):
        for r in [g.exterior, *g.interiors]:
            q = shapely.get_coordinates(shapely.segmentize(LineString(r.coords), 1.5)); q = q if r.is_ccw else q[::-1]
            if r is not g.exterior: q = q[::-1]
            for a, b in zip(q, q[1:]):
                if near.contains(Point((a + b) / 2)) and shapely.distance(Point((a + b) / 2), free.exterior) > .05: (ha, hb) = H(np.array([a, b])); A, B, C_, D_ = (*a, ha - bottom), (*b, hb - bottom), (*b, hb - top), (*a, ha - top); out += [[A, B, C_], [A, C_, D_]]
    return np.array(out).reshape(-1, 3, 3)
stones = [[q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 1e-6] for g in (light, dark)]; thin = list(shapely.coverage_simplify(stones[0] + stones[1], .02, simplify_boundary=False)); light, dark = unary_union(thin[:len(stones[0])]), unary_union(thin[len(stones[0]):])      # 158,000 triangles become 93,000; no gaps, no edge moves more than one stone (5 cm)
T = dict(light=tris(light, 0), dark=tris(dark, 0), kerb=np.concatenate([tris(kerb, -.005), walls(raised, -.005, KERB + .1)]), sett=tris(setts, KERB), asphalt=tris(asphalt, KERB), zebra=tris(zebra, KERB), rail=tris(rails.difference(groove), KERB - .004), groove=tris(groove, KERB + .002))      # no deeper: at a flat angle you look past a 4 cm slit's bottom into nothing
def ramp_tris():
    e0, e1, w1, w0 = (np.array(q) for q in RAMP); out = []; ze, n = float(H(((e0 + e1) / 2)[None])[0]), 10; z = lambda t: ze - 2.9 * (t * t * (3 - 2 * t) * .35 + t * .65); P = lambda t, v: (e0 * (1 - v) + e1 * v) * (1 - t) + (w0 * (1 - v) + w1 * v) * t
    for i in range(n):
        for v0, v1 in ((0, .5), (.5, 1)): t0, t1 = i / n, (i + 1) / n; A, B, C_, D_ = ((*P(t, v), z(t)) for t, v in ((t0, v1), (t1, v1), (t1, v0), (t0, v0))); out += [[A, B, C_], [A, C_, D_]]
    return np.array(out)
def ramp_walls():      # two sides and the dark mouth, 0.02 above the paving's edge
    e0, e1, w1, w0 = (np.array(q) for q in RAMP); out = []
    for a, b in ((w0, e0), (e1, w1), (w1, w0)):
        for i in range(8): p, q = a + (b - a) * i / 8, a + (b - a) * (i + 1) / 8; hp, hq = H(np.array([p, q])); A, B, C_, D_ = (*p, hp - 3.4), (*q, hq - 3.4), (*q, hq), (*p, hp); out += [[A, B, C_], [A, C_, D_]]
    return np.array(out)
def mouth():      # the metro stair begins 1 m before its walls: the paving's cut edge beside and before those first steps, else you look under the paving
    out = []; l, r = at - side * half, at + side * half
    for a, b in ((l, l + into), (r + into, r), (r, l)): (ha, hb) = H(np.array([a, b])); A, B, C_, D_ = (*a, ha - .7), (*b, hb - .7), (*b, hb), (*a, ha); out += [[A, B, C_], [A, C_, D_]]
    return np.array(out)
T['kerb'] = np.concatenate([T['kerb'], mouth()]); T['sett'] = np.concatenate([T['sett'], ramp_tris()]); T['wall'] = ramp_walls()
def terrace_wall():      # face, soiled at its foot, and a coping 16 cm high that stands out 9 cm
    q = shapely.get_coordinates(shapely.segmentize(EDGE.intersection(TOP.buffer(.05)), 1.)); out = []; d = np.gradient(q, axis=0); n = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; n = n if TOP.contains(Point(q[len(q) // 2] + n[len(q) // 2] * .5)) else -n; ground = H(q); lo, hi = ground - .3, np.maximum(H(q, True), ground) + .16; body = [np.minimum(ground + v, hi - .16) for v in (.02, .25, .8)]
    f, b = q - n * .09, q + n * .4; rows = [np.c_[q, lo], *(np.c_[q, z] for z in body), np.c_[q, hi - .16], np.c_[f, hi - .16], np.c_[f, hi], np.c_[b, hi], np.c_[b, hi - .3]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; uv = []; face = 4; shade = []; tone = [(.50, .50), (.50, .72), (.72, .93), (.97, .84), (.60, .72), (1.16, 1.20), (1.20, 1.10), (1.10, .9)]; over = [None] * face + [np.full(len(q), v) for v in (.05, .08, .20, .52, .56)]      # picture: metres along the wall and up it; the coping stays inside one course (0 to .6), so only its upright joints show
    for k, (u, v) in enumerate(zip(rows, rows[1:])):
        for i in range(len(q) - 1): A, B, C_, D_ = u[i], u[i + 1], v[i + 1], v[i]; a, b, c, e = [(s[j], rows[m][j, 2] if k < face else over[m][j]) for m, j in ((k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i))]; f = d[len(q) // 2, 0] > 0; out += [[A, B, C_], [A, C_, D_]] if f else [[B, A, D_], [B, D_, C_]]; uv += [[a, b, c], [a, c, e]] if f else [[b, a, e], [b, e, c]]; g, h = tone[k]; shade += [[g, g, h], [g, h, h]] if f else [[g, g, h], [g, h, h]]
    return np.array(out), q, H(q), H(q, True), np.array(uv), np.array(shade)
T['wall2'], q, lo_, hi_, T['wall2_uv'], T['wall2_shade'] = terrace_wall(); print('terrace drop along the wall', (hi_ - lo_)[::6].round(2).tolist())
# ---- which way the rows of setts run (across the street), shade at walls and kerbs, and the far version
roads = [(LineString(w['p']), w['p']) for w in W.values() if w['tags'].get('highway') in ('residential', 'tertiary', 'secondary', 'primary', 'unclassified', 'pedestrian', 'living_street', 'service') and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags'] and w['p'][0] != w['p'][-1] and LineString(w['p']).intersects(free)]
seg = [(LineString([p, q]), math.atan2(q[1] - p[1], q[0] - p[0])) for _, l in roads for p, q in zip(l, l[1:]) if math.dist(p, q) > 4]; tree = shapely.STRtree([g for g, _ in seg]); turn = np.array([t for _, t in seg])
T['sett_turn'] = turn[tree.nearest(shapely.points(T['sett'][:, :, :2].mean(1)))]; shapely.prepare(built); line = road.boundary; shapely.prepare(line)
for k in ('light', 'dark', 'sett', 'asphalt', 'kerb'): p = shapely.points(T[k][..., :2].reshape(-1, 2)); T[k + '_wall'] = shapely.distance(p, built).astype(np.float32).reshape(-1, 3); T[k + '_edge'] = shapely.distance(p, line).astype(np.float32).reshape(-1, 3)
simple = lambda g: g.simplify(.15); T['far_light'] = np.concatenate([tris(simple(raised.difference(hole)), 0, 5.), walls(raised.simplify(.15), 0, KERB + .1)]); T['far_sett'] = np.concatenate([tris(simple(road.difference(black)), KERB, 5.), ramp_tris()]); T['far_asphalt'] = np.concatenate([tris(simple(road.intersection(black)), KERB, 5.), tris(apron, KERB, 5.)]); T['apron'] = np.array(apron.buffer(.02).bounds); T['far_dark'] = tris(rim, -.012, 8.); T['far_wall'] = np.concatenate([T['wall2'], T['wall']])
np.savez_compressed(HERE / 'cache/floor.npz', **T); area = unary_union([free] + [h for k, h in houses.items() if h.representative_point().within(Polygon(HULL).buffer(12)) and h.buffer(.3).intersects(free)]); area = area.buffer(.6).buffer(-.6); area = max(getattr(area, 'geoms', [area]), key=lambda g: g.area)
(HERE / 'data/outline.json').write_text(json.dumps(dict(wall=[[round(float(v), 2) for v in (*a, b, c)] for a, b, c in zip(q, lo_, hi_)], floor=[[round(v, 2) for v in q] for q in free.exterior.simplify(.05).coords[:-1]], holes=[[[round(v, 2) for v in q] for q in r.coords[:-1]] for r in free.interiors], raised=[[[[round(v, 2) for v in q] for q in r.simplify(.03).coords[:-1]] for r in (g.exterior, *g.interiors)] for g in getattr(raised, 'geoms', [raised])], cuts=CUTS)))
from PIL import Image, ImageDraw
K = 5; im = Image.new('RGB', (400 * K, 135 * K), (120, 110, 100)); d = ImageDraw.Draw(im); P = lambda q: ((q[0] + 508) * K, (-184 - q[1]) * K)
for name, col in (('sett', (92, 94, 98)), ('asphalt', (62, 62, 64)), ('light', (222, 208, 180)), ('dark', (50, 50, 56)), ('kerb', (245, 240, 225)), ('zebra', (255, 255, 255)), ('rail', (255, 0, 160)), ('groove', (255, 0, 160))):
    for t in T[name]: d.polygon([P(q) for q in t], fill=col)
im.save(HERE / 'shots/02-floor-plan.jpg', quality=90)
s = np.concatenate([t.reshape(-1, 3) for t in T.values() if t.ndim == 3 and len(t)]); e = shapely.points([p for a, b in CUTS for p in np.linspace(a, b, 6)]); print({k: len(v) for k, v in T.items()}, 'area', round(free.area), 'raised', round(raised.area), 'z', s[:, 2].min().round(2), s[:, 2].max().round(2)); assert np.isfinite(s).all()
