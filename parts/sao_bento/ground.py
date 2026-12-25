# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground: map surfaces with heights from the laser, stairs step by step, walls to bump into -> data/floor.json, cache/ground.png
uv run -q --python 3.13 --with numpy --with scipy --with "shapely>=2.1" --with triangle --with pillow python parts/sao_bento/ground.py       (after scan.py, export.py, outline.py; no Blender)
After the model of parts/santa_catarina/ground.py: every region has its own height; where two neighbours differ, the edge between them becomes an upright face by itself. A height is a plane fitted to the laser cells one can see from the point: a cell behind a retaining wall never counts. At an open border the ground runs into the neighbour's height (Estrela: the agreed points, else the simple city)."""
import sys; sys.path.insert(0, 'tools'); import guard
import gzip, json, math, os, pathlib, struct, numpy as np, shapely, triangle
from scipy.spatial import cKDTree
from shapely import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union as union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import outline as O
from palace import D, U, V, VEST, UV, world      # the palace's own axes and the vestibule
M = json.loads((HERE / 'data/map.json').read_text()); L = {k: LineString(v['xy']) for k, v in M['lines'].items() if len(v['xy']) > 1}; TAG = {k: v['tags'] for k, v in M['lines'].items()}
AT = np.array([-1240., 260.]); KERB, FADE = .10, 5.
polys = lambda g, least=.02: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > least]
num = lambda *v: [round(float(x), 2) for x in v]
ring = lambda i: next(Polygon(M['areas'][k + i]['rings'][0][0]).buffer(0) for k in 'wr' if k + i in M['areas'])
outer = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); HOUSES = {i: O.area(i).buffer(0) for i in O.HOUSES}
quad = lambda u0, u1, v0, v1: Polygon([world(u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
vest = quad(*VEST); PALACE = O.area('6456903').buffer(0).difference(vest); SOLID = union([*HOUSES.values(), PALACE])
base = union([outer.buffer(-.005).difference(SOLID.buffer(.01, join_style='mitre')), vest]); base = [q for q in polys(shapely.set_precision(base, .01), 1.)]
yards = [q for q in base if q.area < 1500]; base = max(base, key=lambda q: q.area)      # courts between the houses: closed, plain
(HERE / 'cache/base.wkt').write_text(base.wkt); print('open ground', round(base.area), 'm2, courts', [round(q.area) for q in yards])

# ---------- surfaces
LAWN_ = union([ring('1191918651'), ring('1191918652'), ring('1527150058')])
kerbs = [L[k] for k, t in TAG.items() if t.get('barrier') == 'kerb' and k in L]
EXTRA = [[(-1374.8, 275.2), (-1366, 268.5), (-1345, 251.6), (-1335.8, 243)], [(-1378, 283.8), (-1377, 280)], [(-1333, 232), (-1327, 224.5), (-1318, 216), (-1303.5, 201.8), (-1283, 180), (-1279, 172), (-1277.5, 163), (-1279.5, 156.5), (-1281.2, 153)],      # kerbs the map leaves out: garden side of Calçada da Estrela and round the corner to Rua das Francesinhas
    [(-1163.4, 294), (-1161.8, 330), (-1160.4, 380), (-1159.6, 433.5)]]      # north square along Rua de São Bento
net = [*kerbs, *[LineString(e) for e in EXTRA]]; edges_ = union([base.exterior, *[LineString(h) for h in base.interiors], LAWN_.boundary]); ties = []
for i, k in enumerate(net):      # kerbs that end a few metres before the next line are led on to it
    if k.is_ring or not k.intersects(base): continue
    rest = union([edges_, *net[:i], *net[i + 1:]])
    for q in (k.coords[0], k.coords[-1]):
        q = Point(q); near = shapely.shortest_line(q, rest)
        if .01 < near.length < 9: ties.append(near)
        elif near.length >= 9: print('kerb ends free', num(q.x, q.y, near.length))
MAIN = {'secondary': 5.2, 'tertiary': 5.2, 'residential': 4.6}; road = []
cells = list(polygonize(union([base.exterior, *[LineString(h) for h in base.interiors], *net, *ties, *[ring(i).exterior for i in ('1191918651', '1191918652')], ring('1527150058').exterior])))
for k, t in TAG.items():
    if k in L and t.get('highway') in MAIN and not t.get('tunnel'):
        near = L[k].buffer(MAIN[t['highway']] + (2.5 if t['highway'] != 'residential' else 0), cap_style='flat'); near = near.union(L[k].buffer(2.5))
        road.append((t.get('surface') == 'sett', union([c.intersection(near) for c in cells if c.intersection(L[k]).length > 1.])))
islands = union([Polygon(L[k]) for k in ('1279775005', '1279775006', '1286790673', '1286790674', '1286790675')]); tidy = lambda g, r=.3: g.buffer(-r).buffer(2 * r).buffer(-r)
TRACK = union([L[k].buffer(1.45) for k in ('149309275', '460588083')]).buffer(.6).buffer(-.6); setts = tidy(union([g for s, g in road if s])).union(TRACK).difference(islands).intersection(base); asphalt = tidy(union([g for s, g in road if not s] + [TRACK])).difference(islands).difference(setts).intersection(base); roads = union([setts, asphalt])
STEPS0 = ring('1566046408').union(quad(-15, 15.3, 0, 5.2)); BIG = ring('1527150058'); LAWN = union([ring('1191918651'), ring('1191918652')]).difference(BIG)
front = union([ring('1566046468'), quad(-66.5, 64.8, -19, 1.2)]).difference(union([STEPS0, BIG, LAWN])); behind = Polygon([(-1348.6, 266.1), (-1412, 317.3), (-1300, 420), (-1240, 370), (-1268.9, 346.2), (-1255, 362)]).convex_hull      # not used outside our outline
WALLED = LineString([*L['475523824'].coords, world(-64.9, 5.0)]);      # its last piece is the closed gate beside the palace's corner
garden_behind = quad(-140, 66, 70, 150).union(quad(-140, -64.6, -3, 150)).intersection(base).difference(front).difference(ring('307659634'))      # not Jardim das Francesinhas, or its paths lie under lawn (25 December). Between palace, railing and the back line: seen, not walked
loop = union([L[k].buffer(4.2) for k in ('652900654',) if k in L]).intersection(garden_behind)
square = union([ring('59530136'), L['160008724'].buffer(5), L['242716800'].buffer(5), quad(64.2, 74, 6, 118)]).intersection(base).difference(roads)
def pit(line, w=3.3): return line.buffer(w, cap_style='flat')
PITS = [LineString([(-1213.4, 336.7), (-1230.2, 352.7)]), LineString([(-1200.2, 324.3), (-1184.6, 309.4)])]; pits = union([pit(l) for l in PITS])
slabs = quad(64.2, 71, 54, 70).union(quad(70, 90, 57, 67)).difference(pits)
park = ring('307659634').intersection(base).difference(roads); paths = union([L[k].buffer(1.2) for k, t in TAG.items() if k in L and t.get('highway') == 'footway' and park.buffer(1).contains(L[k])] + [ring('771546750').buffer(2.2), Point(-1329.9, 172.5).buffer(5.5)]).intersection(park)
beds = union([ring(i) for i in ('1562058742',) if 'w' + i in M['areas']] or [Polygon()])

# ---------- heights
z = np.load(HERE / 'cache/scan.npz')['ground'].astype(float); gx, gy = np.meshgrid(np.arange(-1440, -1079.), np.arange(80, 461.))
lines = [L[k] for k, t in TAG.items() if k in L and t.get('barrier') in ('wall', 'retaining_wall') and L[k].distance(base) < 1]; barrier = union([*lines, BIG.boundary, pits.boundary, LAWN.boundary, LineString([world(u, 71) for u in (-140, 64)])])
FL = [('stair ' + k, L[k], w) for k, w in (('771546751', 1.8), ('771546754', 1.8), ('771546755', 1.8), ('771546758', 2.6), ('771546761', 1.8), ('1506968878', 2.4), ('1566046476', 2.4))]
# the long garden stair and its head: a landing, then two short flights round a wall up to Rua Miguel Lupi (map way 771546766); heights from the laser
loop_ = lambda s, o: (-1380.2 - .824 * s - .567 * o, 186.8 - .567 * s + .824 * o); FIXED = {'long': (20.40, 25.30), 'loop a': (25.30, 27.15), 'loop b': (27.15, 29.0)}
FL += [('long', LineString([(-1378.0, 175.5), (-1384.2, 181.8)]), 1.8), ('loop a', LineString([loop_(4.5, -.75), loop_(.4, -.75)]), .7), ('loop b', LineString([loop_(.4, .75), loop_(4.5, .75)]), .7)]
blur = union([union([l.buffer(.7) for l in lines]), pits.buffer(.8), BIG.buffer(.5), STEPS0.buffer(.5), SOLID.buffer(.8), *[l.buffer(w + .2, cap_style='flat') for _, l, w in FL]])
ok = shapely.contains_xy(union([base, *yards]).difference(blur), gx, gy) | shapely.contains_xy(outer.buffer(6).difference(outer.buffer(1)).difference(SOLID), gx, gy); C = np.c_[gx[ok], gy[ok], z[ok]]; TREE = cKDTree(C[:, :2]); shapely.prepare(barrier); known = {}
def fit(x, y):
    for r, s in ((3.6, 1.3), (8, 3.), (16, 6.)):
        i = np.array(TREE.query_ball_point((x, y), r), int)
        if len(i): i = i[~shapely.intersects(barrier, shapely.linestrings(np.stack([np.broadcast_to((x, y), (len(i), 2)), C[i, :2]], 1)))]
        if len(i) >= 8: break
    else: return float(C[TREE.query((x, y))[1], 2])
    d = C[i, :2] - (x, y); w = np.exp(-(d ** 2).sum(1) / (2 * s * s)) + 1e-9; A = np.c_[np.ones(len(i)), d]; return float(np.linalg.solve((A * w[:, None]).T @ A + np.diag([0, .03, .03]) * w.sum(), (A * w[:, None]).T @ C[i, 2])[0])
def sample(x, y):
    k = (round(x, 2), round(y, 2))
    if k not in known: known[k] = fit(*k)
    return known[k]
# the simple city's ground as the page loads it, after parts/bica/tiles.py; not far/cache/mesh.npz, that belongs to the last build that ran. FAR=far/cache/next/far for a build not online yet
CITY = ROOT / os.environ.get('FAR', 'far'); IX = json.loads((CITY / 'data/index.json').read_text()); S = IX['tile']; b = base.buffer(9).bounds; T, K = [], []
for name, x, y, *_ in IX['tiles']:
    if x + S < b[0] or x > b[2] or y + S < b[1] or y > b[3]: continue
    raw = gzip.decompress((CITY / f'tiles/{name}.tile').read_bytes()); h, = struct.unpack('<I', raw[:4]); n = json.loads(raw[4:4 + h])['n']; o = 4 + h
    p = np.frombuffer(raw, '<u2', 4 * n, o).reshape(-1, 4); kind = np.frombuffer(raw, 'u1', n, o + 10 * n); i = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', offset=o + 12 * n).reshape(-1, 3).astype(int)
    T.append(np.c_[p[:, 0] * .01 + x - S / 2, p[:, 1] * .01 + y - S / 2, p[:, 2] * .004 - 20][i]); K.append(kind[i[:, 0]])
T, K = np.concatenate(T), np.concatenate(K); c = T.mean(1); k = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k &= np.abs(n[:, 2]) > .3 * np.linalg.norm(n, axis=1) + 1e-6
YARD = np.isin(K, [IX['kinds'].index(q) for q in ('block', 'stone')]); sets = [(t, shapely.STRtree(shapely.polygons(t[:, :, :2]))) for t in (T[k & ~YARD], T[k & YARD])]
def city(x, y, yard=False):      # yard: the ground between houses, only where there is no street
    T, tree = sets[yard]; q = [float(np.linalg.solve(np.vstack([t[:, :2].T, np.ones(3)]), [x, y, 1]) @ t[:, 2]) for t in T[tree.query(Point(x, y), 'intersects')]]; return max(q) if q else None
AGREED = np.array(O.AGREED['Calçada da Estrela, up to the Basílica']); EST = LineString(AGREED[:, :2]); run = np.r_[0, np.cumsum(np.hypot(*np.diff(AGREED[:, :2], axis=0).T))]
WEST = shapely.MultiLineString([[(-1392, 177.5), (-1334, 120)], [(-1302.5, 115.8), (-1313, 107)]])      # open where it is level: the garden's edge to the university, the corner to Rua das Francesinhas
WAYS = {n: LineString([a, b]) for n, (a, b, _) in O.WAYS.items()}
def side(a, b):      # what a stretch of our edge looks onto, a to b with our ground on the left
    a, b = np.array(a), np.array(b); n = np.array([b[1] - a[1], a[0] - b[0]]) / max(np.hypot(*(b - a)), 1e-9); h = Point((a + b) / 2)
    if vest.buffer(.05).contains(h) and not quad(VEST[0] + .1, VEST[1] - .1, -.5, .5).contains(h): return 'house', n
    if SOLID.distance(h) < .06: return 'house', n
    if EST.distance(h) < .1: return 'estrela', n
    return ('way' if any(l.distance(h) < .7 for l in WAYS.values()) else 'edge'), n
def theirs(a, n, s):
    if s == 'estrela': return float(np.interp(EST.project(Point(a)), run, AGREED[:, 2]))
    if s == 'way' and abs(a[1] - 433) < .1 and a[0] > -1148.3: a = np.array([-1148.4, a[1]])      # Rua de São Bento, north: our last metre lies under the city's corner house, whose ground climbs; the long edge to it stood 20 cm above the pavement
    return next((v for yard in (False, True)[:1 + (s == 'way')] for o in (.05, .15, .3, .6) if (v := city(*(np.array(a) + n * o), yard)) is not None), None)      # beside a way a yard counts too, else the laser's slope next to it bleeds into the street
Q = []
for r in [base.exterior, *base.interiors]:
    r = np.array(shapely.segmentize(r if r.is_ccw == (r is base.exterior) else r.reverse(), .5).coords)
    for a, b in zip(r, r[1:]):
        s, n = side(a, b); h = (a + b) / 2
        if s != 'house' and (t := theirs(h, n, s)) is not None: Q.append((*h, t, t - sample(*h), s != 'edge'))
Q = np.array(Q); q = Q[(Q[:, 4] > 0) | (np.abs(Q[:, 3]) < .8)]; QT = cKDTree(q[:, :2]); print('open border', len(Q), 'points; ways, neighbour against laser: middle', *num(np.median(np.abs(Q[Q[:, 4] > 0, 3])), np.abs(Q[Q[:, 4] > 0, 3]).max()))
shapely.prepare(roads); HEADS = [(STEPS0.exterior, 18.12, 3., garden_behind)]
def street(x, y, lift=None):
    if lift is None: lift = 0
    d, i = QT.query((x, y)); w = max(0, 1 - max(0, d - .1) / FADE); t = sample(x, y); t = t + lift + w * (q[i, 3] - lift) if w else t + lift
    for l, level, reach, _ in HEADS:
        d = l.distance(Point(x, y))
        if d < reach: k = 1 - d / reach; t += k * k * (3 - 2 * k) * (level - t)
    return t
high_ = lambda x, y: street(x, y, KERB)

# ---------- stairs
STEPS = []      # (polygon, height)
strip = lambda g, v0, v1, w=30: g.intersection(quad(-w, w, v0, v1))
v, top = -43.35, 10.06
for a, b, n, z1 in ((-43.0, -40.5, 8, 11.10), (-39.0, -33.3, 17, 13.29), (-31.75, -26.1, 17, 15.50), (-24.35, -18.95, 17, 17.69)):      # laser: flights of 8 + 17 + 17 + 17 = the map's 59 steps
    tread = (b - a) / (n - 1)
    for k in range(n):
        v0 = a + k * tread; e = v0 + tread if k < n - 1 else {-40.5: -39.0, -33.3: -31.75, -26.1: -24.35, -18.95: -18.95 + 2.2}[b]; g = strip(BIG.union(quad(-15.45, 15.9, -19.3, -16.7)), v0, e); STEPS.append((g, top + (z1 - top) * (k + 1) / n))
        if b == -40.5: pass
    top = z1
low = [s for s, _ in STEPS[:8]]; ext = BIG.intersection(quad(-20, 20, -44, -37.8))      # the lowest flight runs round its two ends in curves
for k in range(8): d = .36 * k; ringed = ext.union(quad(-16.8, 16.3, -39, -34)).buffer(-d, quad_segs=8).intersection(ext); STEPS[k] = (ringed.difference(quad(-20, 20, -39., -37)) if k == 7 else ringed, STEPS[k][1])
STEPS[7] = (STEPS[7][0].union(quad(-13.4, 12.5, -40.6, -39.)).intersection(BIG), 11.10)
inset = lambda d: Polygon([world(*q) for q in ((-22.6 + d, 20), (-22.6 + d, -2.2 + .42 * d), (-17.6 + .42 * d, -7.25 + d), (18.2 - .42 * d, -7.25 + d), (22.65 - d, -2.3 + .42 * d), (22.65 - d, 20))]); P0 = STEPS0.difference(SOLID)
for k in range(10): STEPS.append((inset(.44 * k).intersection(P0), 18.12 + .175 * (k + 1)))      # ten steps round three sides of the portico
for k in range(5): STEPS.append((quad(-12.9, 12.9, -1. + .5 * k, 5.2).intersection(union([P0, vest])), 19.87 + .186 * (k + 1)))
STEPS.append((vest.difference(quad(-30, 30, -5, 1.)), 20.80)); BIGN = len(STEPS); RAILS = []
for name, l, w in FL:
    a, b = np.array(l.coords[0]), np.array(l.coords[-1]); u = (b - a) / math.dist(a, b); n = np.array([-u[1], u[0]]); mid = [np.median([sample(*(p + n * k)) for k in (-w * .5, 0, w * .5)]) for p in (a - u * .6, b + u * .6)]
    if name in FIXED: mid = list(FIXED[name])
    if mid[0] > mid[1]: a, b, u, mid = b, a, -u, mid[::-1]
    N = max(2, round((mid[1] - mid[0]) / .16)); ln = math.dist(a, b); print(name, N, 'steps', *num(*mid, ln)); body = union([base, *yards])
    if mid[1] - mid[0] < .3: continue
    HEADS += [(LineString([a - n * w, a + n * w]), mid[0], 1.6, None), (LineString([b - n * w, b + n * w]), mid[1], 1.6, None)]
    for k in range(N): STEPS.append((Polygon([a + u * ln * (k + .5) / N - n * w, b - n * w, b + n * w, a + u * ln * (k + .5) / N + n * w]).intersection(body), mid[0] + (mid[1] - mid[0]) * (k + 1) / N))
STEPS += [(Polygon([loop_(4.32, -2.3), loop_(8.2, -2.3), loop_(8.2, -.05), loop_(4.32, -.05)]).intersection(base), 25.30), (Polygon([loop_(-1.4, -1.45), loop_(.58, -1.45), loop_(.58, 1.45), loop_(-1.4, 1.45)]).intersection(base), 27.15)]
def ramp(l, lo=None):
    a, b = np.array(l.coords[0]), np.array(l.coords[-1]); u = (b - a) / math.dist(a, b); ln = math.dist(a, b); near = [zz for x, y, zz in zip(gx.ravel(), gy.ravel(), z.ravel()) if l.buffer(1.2).contains(Point(x, y)) and l.project(Point(x, y)) < 4]; z0 = float(np.median(near)); z1 = sample(*(b + u * 1.5))
    print('car park ramp', *num(z0, z1), 'over', round(ln, 1), 'm'); HEADS.append((LineString([b - np.array([-u[1], u[0]]) * 3.3, b + np.array([-u[1], u[0]]) * 3.3]), z1, 2., None))
    return lambda x, y: z0 + (z1 - z0) * min(1, max(0, (np.array([x, y]) - a) @ u / ln))
RAMP = [ramp(l) for l in PITS]

# ---------- regions, the later ones win: (material, height)
# retaining walls and the walls round the lawns: a strip of its own height, .4 over the higher side, so that both sides keep their level up to it
GATES = union([l.buffer(w + .1, cap_style='flat').union(Point(l.coords[0]).buffer(w)).union(Point(l.coords[-1]).buffer(w)) for _, l, w in FL] + [pits.buffer(.3)])
held = union([*lines, *[g.exterior for g in polys(LAWN)]]).intersection(base).difference(GATES)
held = [shapely.simplify(g, .05) for g in getattr(shapely.line_merge(held), 'geoms', [shapely.line_merge(held)]) if g.length > .8]; HELD = union(held)
def ridge(l, step=2., sides=(-.9, .9)):      # the wall's top along its line: higher side every 2 m, single outliers taken out, then smoothed; steps in the ground stay
    t = np.linspace(0, l.length, max(2, round(l.length / step) + 1)); z = []
    for d in t: a, b = (np.array(l.interpolate(np.clip(d + e, 0, l.length)).coords[0]) for e in (-.4, .4)); u = (b - a) / max(1e-9, math.dist(a, b)); m = (a + b) / 2; n = np.array([-u[1], u[0]]); z.append(max(sample(*(m + n * s)) for s in sides))
    z = np.array(z); k = lambda f, q: np.array([f(q[max(0, i - 2):i + 3]) for i in range(len(q))]); return t, k(np.mean, k(np.median, z)) if len(z) > 4 else z
STREET = lambda l: dict(sides=(-.9,) if l.coords[0][0] < l.coords[-1][0] else (.9,)) if l.centroid.distance(L['475523824']) < .5 else {}      # along Calçada da Estrela the wall follows the street, not the bank behind it
TOPS = [ridge(l, **STREET(l)) for l in held]
def rim(x, y): p = Point(x, y); k = int(np.argmin(shapely.distance(held, p))); return float(np.interp(held[k].project(p), *TOPS[k])) + .4
pave = base; kerb = roads.buffer(.22, quad_segs=1, join_style='mitre', mitre_limit=1.5).difference(roads).difference(union([front, garden_behind]).buffer(-.5)).intersection(base)
grass = [LAWN.intersection(base), park.difference(paths), garden_behind.difference(loop), islands.buffer(-.4).intersection(Polygon()), ring('59530136').buffer(-1.5).intersection(base).difference(union([slabs.buffer(.4), pits.buffer(1)]))]
R = [('calcada', high_, pave), ('sett', street, front.union(loop)), ('sett', street, square.intersection(base)), ('gravel', high_, ring('59530136').difference(union([L['160008724'].buffer(4.5), L['242716800'].buffer(4.5), pits.buffer(1), slabs])).difference(roads).intersection(square)), ('gravel', high_, paths), ('grass', high_, union(grass[:3])), ('slabs', high_, slabs.intersection(base)), ('kerb', high_, kerb), *[('calcada', (lambda h: lambda x, y: h)(h), Point(world(u, v)).buffer(5.).difference(union([LAWN, BIG]))) for u, v, h in ((-20.4, -38.5, 10.14), (20.6, -38.5, 10.14), (-20.4, -19.4, 17.72), (20.7, -19.4, 17.72))],      # round bays of the four lamps: level
    ('road_sett', street, setts), ('asphalt', street, asphalt), *[('asphalt', f, pit(l)) for f, l in zip(RAMP, PITS)], ('wall', rim, HELD.buffer(.2, cap_style='flat', join_style='mitre', mitre_limit=1.5)), *[('slabs' if k == BIGN - 1 else 'stair', (lambda h: lambda x, y: h)(h), g) for k, (g, h) in enumerate(STEPS)]]
R = [(m, h, shapely.set_precision(g.intersection(base).buffer(.004), .01)) for m, h, g in R]; FIRST = len(R) - len(STEPS); GREEN = [i for i, r in enumerate(R) if r[0] == 'grass']; INNER = garden_behind; memo = {}
# ---------- triangles: every region's edge is an edge of the net
def net(R, FIRST, light=False):
    memo.clear()
    def height(r, x, y):
        k = (0 if R[r][1] is high_ else 1 if R[r][1] is street else r + 2, round(x, 3), round(y, 3))
        if k not in memo: memo[k] = R[r][1](x, y)
        return memo[k]
    ways = [LineString(r) for *_, s in R for g in polys(s) for r in [g.exterior.coords, *[h.coords for h in g.interiors]]]; ways = [w.simplify(.25 if light else .05) for w in ways]; seams = LineString(AGREED[:, :2])
    if not light: ways.append(LineString([(-1148.35, 432.4), (-1148.35, 433.2)]).intersection(base))      # a corner where the city's house begins: see theirs()
    grid = shapely.unary_union(ways, grid_size=.02); grid = shapely.unary_union(shapely.segmentize(grid, 12. if light else 5.), grid_size=.02); pts, segs = {}, set()
    for g in getattr(grid, 'geoms', [grid]):
        i = [pts.setdefault((round(x, 2), round(y, 2)), len(pts)) for x, y in g.coords]; segs |= {(min(a, b), max(a, b)) for a, b in zip(i, i[1:]) if a != b}
    bx = base.bounds; shapely.prepare(base); near = shapely.STRtree(list(getattr(grid, 'geoms', [grid]))); s = 11. if light else 4.; inner = [(float(x), float(y)) for x in np.arange(bx[0], bx[2], s) for y in np.arange(bx[1], bx[3], s) if shapely.contains_xy(base, x, y)]; far = near.query_nearest(shapely.points(inner), return_distance=True, all_matches=False)[1]; inner = [p for p, d in zip(inner, far) if d > s / 4]
    t = triangle.triangulate(dict(vertices=np.array(list(pts) + inner), segments=np.array(sorted(segs))), 'p'); P, F = t['vertices'], t['triangles']; e = lambda i, j: P[F[:, j]] - P[F[:, i]]; cr = e(0, 1)[:, 0] * e(0, 2)[:, 1] - e(0, 1)[:, 1] * e(0, 2)[:, 0]; F = np.where((cr > 0)[:, None], F, F[:, ::-1]); mid = P[F].mean(1); who = np.full(len(F), -1); mine = shapely.contains_xy(base.buffer(.004), mid[:, 0], mid[:, 1]) & (np.abs(cr) > 1e-5)
    for i, (*_, s) in enumerate(R): who[shapely.contains_xy(s, mid[:, 0], mid[:, 1]) & mine] = i      # no buffer here: GEOS turns a thin strip with .004 m into nothing
    out, have = {}, {}
    def corner(mat, x, y, z):
        o = out.setdefault(mat, dict(v=[], f=[])); key = (mat, round(x, 2), round(y, 2), round(z, 3))
        if key not in have: have[key] = len(o['v']) // 3; o['v'] += [round((x - AT[0]) * 100), round((y - AT[1]) * 100), round(z * 100, 1)]
        return have[key]
    def face(mat, a, b, top, foot): k = [corner(mat, *a, foot[0]), corner(mat, *b, foot[1]), corner(mat, *b, top[1]), corner(mat, *a, top[0])]; out[mat]['f'] += [k[0], k[1], k[2], k[0], k[2], k[3]]      # upright, seen with a on the left
    # the strip starts at our edge and dives under the neighbour's, in our own ground's look; where the neighbour is higher an upright face closes the gap. Level and 3 cm lower it left a slit, a white line across every street (25 December)
    def lid(mat, a, b, n, za, zb, w=.3, out_=None): c, d = np.array(b) + n * w, np.array(a) + n * w; oa, ob = out_ or (za, zb); k = [corner(mat, *a, za), corner(mat, *d, oa), corner(mat, *c, ob), corner(mat, *b, zb)]; out[mat]['f'] += [k[0], k[1], k[2], k[0], k[2], k[3]]
    sides, walls, opened, edge, worst, jumps, shut = {}, [], [], [], [], [], []
    shapely.prepare(INNER)
    for f, r in zip(F, who):
        if r < 0: continue
        k = [corner(R[r][0], *P[i], height(r, *P[i])) for i in f]; out[R[r][0]]['f'] += k
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): sides[a, b] = r
    for (i, j), r in sides.items():
        o = sides.get((j, i), -1); a, b = P[i], P[j]; me = [height(r, *a), height(r, *b)]
        if o >= 0:
            if o == r: continue
            ot = [height(o, *a), height(o, *b)]; d = max(ot[0] - me[0], ot[1] - me[1])
            if d < .02: continue
            steps = max(r, o) >= FIRST; tall = d > (.6 if steps else .35); face('wall' if tall else 'stair' if steps else 'calcada' if light else 'kerb', b, a, ot[::-1], me[::-1])
            if d > .36 or rim in (R[r][1], R[o][1]): walls.append(num(*a, *b, min(me) - .3, max(ot) + 1.0)); walls.append(num(*b, *a, min(me) - .3, max(ot) + 1.0)); edge.append(num(*a, ot[0], *b, ot[1]))
            elif d > .24: jumps.append((d, *num(*(a + b) / 2)))
            continue
        s, n = side(a, b)
        if s == 'house': walls.append(num(*a, *b, min(me) - 1, max(me) + 20)); continue
        other = [theirs(p, n, s) for p in (a, b)]
        if None in other: other = [e if v is None else v for e, v in zip(me, other)]
        if max(abs(e - v) for e, v in zip(me, other)) < (9 if s != 'edge' else .35 if WEST.distance(Point((a + b) / 2)) < 1 else -1): opened.append(num(*a, *b)); lid(R[r][0], a, b, n, *(me if not light else [e - .03 for e in me]), out_=[min(e, v) - .03 for e, v in zip(me, other)]); light or max(v - e for e, v in zip(me, other)) < .01 or face(R[r][0], b, a, [max(e, v) for e, v in zip(me, other)][::-1], me[::-1]); s != 'edge' and worst.extend((abs(e - v), *p) for e, v, p in zip(me, other, (a, b))); continue
        if max(abs(e - v) for e, v in zip(me, other)) < .35 and R[r][0] not in ('grass', 'wall'): shut.append(num(*a, *b, *me, *other))
        lo = [min(e, v) - .6 for e, v in zip(me, other)]; hi = [max(e, v + .9) for e, v in zip(me, other)]      # a fall or a bank at our edge: a wall with a parapet
        face('wall', b, a, hi[::-1], me[::-1]); face('wall', a + n * .3, b + n * .3, hi, lo); lid('wall', a, b, n, *hi); walls.append(num(*a, *b, min(me) - 1, max(hi) + 1.5))
    print('a wall between two level sides, is a street shut there?', sum(math.hypot(q[2] - q[0], q[3] - q[1]) for q in shut).__round__(1), 'm', *shut, sep='\n  ')
    print('closed edge without a neighbour in level:', sum(1 for (i, j) in sides if (j, i) not in sides and side(P[i], P[j])[0] == 'edge'), 'sides')
    for q0 in yards:      # courts: plain, a little below the houses' feet, nobody gets in
        r = shapely.segmentize(shapely.simplify(q0, .05), 3); vv, sg = [], []
        for g in [r.exterior, *r.interiors]: c = np.array(g.coords)[:-1]; n0 = len(vv); sg += [(n0 + k, n0 + (k + 1) % len(c)) for k in range(len(c))]; vv += c.tolist()
        t = triangle.triangulate(dict(vertices=np.array(vv), segments=np.array(sg)), 'pq20a12'); A = t['vertices']
        for f in t['triangles']:
            if r.buffer(.01).contains(Point(A[f].mean(0))): a, b, c = A[f]; f = f if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0 else f[::-1]; k = [corner('calcada', *A[i], sample(*A[i])) for i in f]; out['calcada']['f'] += k
    return out, walls, opened, edge, worst, jumps, F, who, P, height
out, walls, opened, edge, worst, jumps, F, who, P, height = net(R, FIRST)
# from afar: no kerbs, no islands' edges, four steps in one
flat = [(m, street if h is high_ else h, g) for m, h, g in R[:FIRST] if m != 'kerb']; coarse = []
for a, b, n in ((0, 7, 4), (8, 58, 5), (59, 68, 5), (69, 74, 6), (75, len(STEPS), 5)):
    for k in range(a, min(b + 1, len(STEPS)), n): some = STEPS[k:min(k + n, b + 1, len(STEPS))]; coarse.append(('stair', (lambda h: lambda x, y: h)(some[-1][1]), shapely.set_precision(union([g for g, _ in some]).buffer(.01), .02)))
print('from afar:'); ALIKE = dict(kerb='calcada', slabs='calcada', road_sett='sett'); far_floor = net([(ALIKE.get(m, m), h, g) for m, h, g in [*flat, *coarse]], len(flat), True)[0]
w0 = WALLED.intersection(outer.buffer(.5)); railing = []      # low wall and railing along Calçada da Estrela
for g in getattr(w0, 'geoms', [w0]):
    c = np.array(shapely.segmentize(g, 2.5).coords); zs = np.interp([g.project(Point(p)) for p in c], *ridge(g, sides=(-.9,))); railing.append([num(*p, z_) for p, z_ in zip(c, zs)])
    for a, b in zip(c, c[1:]): za = sample(*a); walls += [num(*a, *b, za - 4, za + 6), num(*b, *a, za - 4, za + 6)]
tr = [(t[1][0][0], t[1][0][1], t[0].get('ESPECIE_VA') or '') for t in M['city-trees']] + [(x, y, 'map') for x, y, t in M['nodes'] if t.get('natural') == 'tree']; top = np.load(HERE / 'cache/scan.npz')['top']; trees = []
for x, y, kind in tr:
    if base.contains(Point(x, y)) and not roads.contains(Point(x, y)) and not any(math.hypot(x - o[0], y - o[1]) < 2 for o in trees): i, j = round(y - 80), round(x + 1440); h = float(np.nanmax(top[i - 2:i + 3, j - 2:j + 3])) - sample(x, y); trees.append(num(x, y, high_(x, y), min(22, max(4.5, h if h < 26 else 9))) + [kind])
rails = [[num(*p, street(*p)) for p in shapely.segmentize(g, 2.).coords] for k in ('149309275', '460588083') for w in [L[k].intersection(outer)] for g in getattr(w, 'geoms', [w]) if g.length > 1]
(HERE / 'data/floor.json').write_text(json.dumps(dict(at=AT.tolist(), mesh=out, far=far_floor, walls=walls, open=opened, edge=edge, railing=railing, trees=trees, rails=rails, pits=[[num(*p) for p in l.coords] for l in PITS]), ensure_ascii=False, separators=(',', ':')))
worst.sort(reverse=True); jumps.sort(reverse=True); print({k: len(o['f']) // 3 for k, o in out.items()}, 'far', {k: len(o['f']) // 3 for k, o in far_floor.items()}, 'walls', len(walls), 'open', len(opened), 'trees', len(trees), (HERE / 'data/floor.json').stat().st_size // 1000, 'kB')
print('ways: corners off by more than 5 cm:', sum(w[0] > .05 for w in worst), 'of', len(worst), [num(*w) for w in worst[:4]], '| steps of .24 to .36:', len(jumps), jumps[:8])
from PIL import Image, ImageDraw
s = 5; x1, y1, x2, y2 = outer.bounds; im = Image.new('RGB', (int((x2 - x1 + 20) * s), int((y2 - y1 + 20) * s)), 'white'); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - x1 + 10) * s, (y2 + 10 - p[1]) * s); COL = dict(sett='#b9b0a0', road_sett='#778', asphalt='#556', calcada='#ddd3bd', kerb='#333', slabs='#c5cad0', grass='#7fb356', gravel='#d9bd84', stair='#e58b3c', wall='#a55')
for h in HOUSES.values(): d.polygon([at(p) for p in h.exterior.coords], fill='#f6dcb8')
for g in polys(PALACE): d.polygon([at(p) for p in g.exterior.coords], fill='#e9b0a8')
for mat, o in out.items():
    vv = np.array(o['v'], float).reshape(-1, 3) / 100
    for f in np.array(o['f']).reshape(-1, 3): d.polygon([at(vv[i, :2] + AT) for i in f], fill=COL[mat])
for l, col, w in ((walls, '#c00', 1), (opened, '#00f', 3)):
    for p in l: d.line([at(p[:2]), at(p[2:4])], fill=col, width=w)
for x, y, *_ in trees: a, b = at((x, y)); d.ellipse([a - 5, b - 5, a + 5, b + 5], fill='#063')
for f, r in list(zip(F, who))[::23]: r >= 0 and d.text(at(P[f].mean(0)), f'{height(r, *P[f].mean(0)):.1f}', fill='#006')
im.save(HERE / 'cache/ground.png'); print('ok')
