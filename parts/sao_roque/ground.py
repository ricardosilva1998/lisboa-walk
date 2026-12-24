# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground of São Roque and São Pedro de Alcântara: regions from the map and the simple city's street layout, heights from the laser (laser.py), as triangles -> data/floor.json, place.json, cache/ground.png
uv run -q --with numpy --with scipy --with "shapely>=2.1" --with triangle --with pillow python parts/sao_roque/ground.py
Every region has its own height. Where two neighbours differ, the edge between them becomes an upright face by itself: kerb, stair riser or garden wall, and above 35 cm also a line nobody walks through."""
import json, pathlib
import numpy as np, shapely, triangle
from scipy import ndimage as nd
from shapely import LineString, Polygon, Point
from shapely.ops import unary_union as union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; MAP = json.loads((HERE / 'data/map.json').read_text()); W = {k: w['p'] for k, w in MAP['ways'].items()}
AT = np.array([-350., 180.])      # floor.json counts in centimetres from here
KERB = .10
# ---------- what is ours: G is cut by hand, streets end 6 m inside the side streets of the Bairro Alto (agreed with the chiado session); HOUSES are replaced whole
G = Polygon([(-368, 6), (-302.5, 6), (-302.5, 60), (-335, 80), (-350, 120), (-358, 150), (-369.6, 157), (-372.2, 178), (-372.6, 186.4), (-368.4, 187.4), (-345, 214.6), (-327, 238.4), (-320.7, 246.8), (-331.5, 338.7), (-339.5, 344.7), (-351.1, 342.9), (-361.7, 341.3), (-386.1, 337.6), (-393, 342), (-412, 353), (-412, 312), (-407, 306), (-403, 277), (-389, 186), (-382, 150), (-375, 95), (-368, 45)])
HOUSES = {k: w for k, w in MAP['ways'].items() if 'building' in w['tags'] and k[-6:] in {'527827', '527789', '527832', '527793', '662953', '662974', '662984', '662971', '099516', '390101', '494637', '390102', '494542', '494533', '494622', '494510', '027072', '472248', '301784', '301749', '301804', '301711', '527792', '527802', '494639', '494616', '494509'}}
SOLID = union([Polygon(w['p']).buffer(.05, join_style='mitre') for k, w in MAP['ways'].items() if 'building' in w['tags'] and k[-6:] not in ('518140', '944652', '057572')]).buffer(-.05, join_style='mitre').simplify(.03)      # not the kiosk, the fountain and the shed north of the garden
def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .02]
# ---------- the simple city's streets
m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'].astype(float), m['K']; NAME = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; b = G.buffer(9).bounds; c = X[:, :, :2].mean(1); q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); X, K = X[q], K[q]; up = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2] > 1e-4; X, K = X[up], K[up]
TREE = shapely.STRtree(shapely.polygons(X[:, :, :2])); FLOOR = np.array([NAME[k] not in ('block', 'stone') for k in K])
def city(x, y):      # height of the simple city's street there
    z = [(lambda w: float(w @ T[:, 2]))(np.linalg.solve(np.vstack([T[:, :2].T, np.ones(3)]), [x, y, 1])) for T in X[[i for i in TREE.query(Point(x, y), 'intersects') if FLOOR[i]]]]; return max(z) if z else None
ROAD = {'asphalt', 'sett', 'tram', 'rail', 'ballast', 'tram_up'}; road = union([shapely.Polygon(t[:, :2]).buffer(.05) for t, k in zip(X, K) if NAME[k] in ROAD]).buffer(.3).buffer(-.35).simplify(.06).intersection(G)
# steps before the church: a platform some 7 m deep with slanted corners and six steps round it (laser, photos 1166, 1184, 920). (sideways, forward) in metres from the left corner of the front
CA, CU = np.array([-358., 68.2]), np.array([20.9, -5.6]) / np.hypot(20.9, 5.6); CO = np.array([CU[1], -CU[0]]); front = lambda u, d: CA + CU * u + CO * d; SILL, STEP, TREAD = 52.8, .17, .36
TOP = [(1.9, -.3), (1.9, 2.6), (5.6, 7.1), (13.9, 7.1), (18.3, 3.2), (18.3, -.3)]
def rim(w):      # the platform's edge moved w metres outwards; its ends stay at the front
    q = [np.array(p) for p in TOP]; n = [np.array([a[1] - b[1], b[0] - a[0]]) / np.hypot(*(b - a)) for a, b in zip(q, q[1:])]; mid = [p + (m + o) * w / (1 + m @ o) for p, m, o in zip(q[1:], n, n[1:])]; return [q[0] + n[0] * w, *mid, q[-1] + n[-1] * w]
apron = lambda k: Polygon([front(*p) for p in rim(k * TREAD)])
road = max(polys(road.difference(apron(6).buffer(.35, join_style='mitre'))), key=lambda p: p.area) if len(polys(road)) == 1 else road.difference(apron(6).buffer(.35, join_style='mitre'))      # the simple city's road runs under the steps
# ---------- the garden
line = lambda k: W[k]; low = Polygon([(-338.6, 237.5), (-337.1, 237.6), (-327, 238.4), (-320.7, 246.8), (-331.5, 338.7), (-339.5, 344.7), (-351.1, 342.9), (-353.4, 338.7), (-353, 335.1), (-344.9, 268.8), (-341.7, 242.6), (-341.0, 237.2)]).buffer(0)
park = Polygon(W['40705509']).buffer(0); tri = Polygon([(-345, 214.6), (-327, 238.4), (-337.1, 237.6), (-341, 237.2), (-346.8, 236.8)]); upper = park.difference(low).difference(tri)
grass = union([Polygon(w['p']).buffer(0) for w in MAP['ways'].values() if w['tags'].get('landuse') == 'grass']).intersection(low)
def strips(a, b, half, n):      # n treads from a (top) to b, 2 * half wide
    a, b = np.array(a), np.array(b); u = (b - a) / np.hypot(*(b - a)); v = np.array([-u[1], u[0]]) * half; p = [a + (b - a) * i / n for i in range(n + 1)]; return [Polygon([p[i] - v, p[i] + v, p[i + 1] + v, p[i + 1] - v]) for i in range(n)]
STAIRS = [strips((-340.6, 242.0), (-341.9, 252.5), 1.15, 27), strips((-352.0, 338.2), (-350.75, 327.0), 1.35, 34)]
stairs = [union(s).buffer(.01) for s in STAIRS]; land = [Polygon([(-341.7, 242.6), (-341.0, 237.2), (-338.6, 237.5), (-339.4, 242.0)]), Polygon([(-353.4, 338.7), (-351.1, 342.9), (-350.6, 337.4), (-353.4, 337.4)])]      # landings at the head of the stairs belong to the upper terrace
# ---------- regions, the later ones win: (label, material, height group, lift, shape)
base = max(polys(G.difference(SOLID)), key=lambda p: p.area); walk = base.difference(road); R = [('pave', 'calcada', 0, KERB, walk), ('road', 'sett', 0, 0, road.difference(SOLID)), ('kerb', 'kerb', 0, KERB, road.buffer(.28).difference(road).intersection(walk)), ('upper', 'garden', 3, KERB, upper), ('low', 'path', 1, 0, low), ('grass', 'grass', 1, .05, grass), ('tri', 'grass', 2, 0, tri)]
R += [('land', 'garden', None, (i, -1), l) for i, l in enumerate(land)]; first = len(R); [R.append((f'stair{i}_{k}', 'stair', None, (i, k), p)) for i, s in enumerate(STAIRS) for k, p in enumerate(s)]
R += [(f'church{k}', 'stair', None, ('z', SILL - k * STEP), apron(k)) for k in range(6, -1, -1)]
# ---------- heights
L = np.load(HERE / 'cache/laser.npz'); Z, (x0, y0) = L['ground'].astype(float), L['at']; gx, gy = np.meshgrid(x0 + .5 * np.arange(Z.shape[1]), y0 + .5 * np.arange(Z.shape[0])); inside = lambda g: shapely.contains_xy(g, gx, gy); lowish = union([low, tri])
def field(shape, back, sigma):      # the laser smoothed inside one shape only, `back` metres from its edge, so that walls stay sharp
    w = (inside(shape.buffer(-back)) & np.isfinite(Z)).astype(float); near, wide = [nd.gaussian_filter(np.nan_to_num(Z) * w, s) / np.maximum(nd.gaussian_filter(w, s), 1e-12) for s in (sigma, 16)]; k = np.clip(nd.gaussian_filter(w, sigma) * 20, 0, 1); return near * k + wide * (1 - k)
ground0 = union([base, G.buffer(3).difference(G).difference(SOLID)]).difference(lowish.buffer(.7)).difference(apron(6).buffer(1)); high = upper.intersection(shapely.box(-420, 284, -300, 360))      # north of y 284 the street climbs behind a wall, the garden stays flat (laser: 59.9 up to the wall; photos 634, 721)
H = [field(ground0.difference(high.buffer(2.6)).difference(shapely.box(-388.5, 337.2, -340, 360)), .5, 3), field(low.difference(union([*stairs, *land]).buffer(1)), 1.2, 4), field(tri, .8, 4)]; rise = np.clip((gy - 284) / 6, 0, 1); H.append(H[0] * (1 - rise) + field(ground0.intersection(upper), 2.5, 3) * rise)
sample = lambda f, x, y: float(nd.map_coordinates(f, [[(y - y0) * 2], [(x - x0) * 2]], order=1, mode='nearest')[0])
ENDS = [(sample(H[0], -342.5, 240) + KERB, sample(H[1], -342, 254)), (sample(H[3], -354.2, 340) + KERB, sample(H[1], -350.5, 325.5))]; N = [len(s) for s in STAIRS]
def height(r, x, y):
    _, _, g, lift, _ = R[r]
    if g is None and lift[0] == 'z': return max(lift[1], sample(H[0], x, y) + KERB)
    if g is None: i, k = lift; a, e = ENDS[i]; return a + (e - a) * (k + 1) / (N[i] + 1)
    if g == 0 and y > 336.5 and x > -385: g = 3      # slivers of paving along the garden's north wall
    return sample(H[g], x, y) + lift
# ---------- triangles: every region's edge is an edge of the net
ways = [LineString(r) for *_, s in R for p in polys(s.intersection(G) if s is not G else s) for r in [p.exterior.coords, *[h.coords for h in p.interiors]]]; grid = shapely.unary_union([shapely.set_precision(w, .01) for w in ways]); grid = shapely.segmentize(shapely.unary_union(shapely.set_precision(grid, .01)), 4)
pts, segs = {}, set()
for g in getattr(grid, 'geoms', [grid]):
    if G.exterior.buffer(.02).contains(g): g = shapely.segmentize(g, 1.5)      # near.js bends only the corners to the neighbour's ground
    i = [pts.setdefault((round(x, 2), round(y, 2)), len(pts)) for x, y in g.coords]; segs |= {(min(a, b), max(a, b)) for a, b in zip(i, i[1:]) if a != b}
gridpts = [p for p in ((float(x), float(y)) for x in np.arange(-412, -300, 5) for y in np.arange(6, 352, 5)) if base.contains(Point(p)) and grid.distance(Point(p)) > 1.2]
t = triangle.triangulate(dict(vertices=np.array(list(pts) + gridpts), segments=np.array(sorted(segs))), 'p'); P, F = t['vertices'], t['triangles']; e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; F = np.where((e1[:, 0] * e2[:, 1] > e1[:, 1] * e2[:, 0])[:, None], F, F[:, ::-1]); mid = P[F].mean(1)
who = np.full(len(F), -1); shape = [union(polys(s.intersection(G))) if polys(s.intersection(G)) else Polygon() for *_, s in R]
for i, s in enumerate(shape): who[shapely.contains_xy(s.buffer(.004), mid[:, 0], mid[:, 1]) & shapely.contains_xy(base, mid[:, 0], mid[:, 1])] = i
out, seen = {}, {}
def corner(mat, x, y, z):
    o = out.setdefault(mat, dict(v=[], f=[])); key = (mat, round(x, 2), round(y, 2), round(z, 3))
    if key not in seen: seen[key] = len(o['v']) // 3; o['v'] += [round((x - AT[0]) * 100), round((y - AT[1]) * 100), round(z * 100)]
    return seen[key]
sides, walls, opened, fence = {}, [], [], []; NORTH = LineString([(-385.5, 337.6), (-351.3, 342.8)]), LineString([(-351.3, 342.8), (-339.6, 344.6)])      # garden.js, garden wall: behind it the edge is not bent to the city, that made heaps of paving
for f, r in zip(F, who):
    if r < 0: continue
    out.setdefault(R[r][1], dict(v=[], f=[]))['f'] += [corner(R[r][1], *P[i], height(r, *P[i])) for i in f]
for f, r in zip(F, who):
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): sides[a, b] = r
def face(mat, a, b, top, foot):      # upright face, seen with a on the left
    q = [corner(mat, *a, foot[0]), corner(mat, *b, foot[1]), corner(mat, *b, top[1]), corner(mat, *a, top[0])]; out[mat]['f'] += [q[0], q[1], q[2], q[0], q[2], q[3]]
num = lambda *v: [round(float(x), 2) for x in v]
for (i, j), r in sides.items():
    if r < 0: continue
    o = sides.get((j, i), -1); a, b = P[i], P[j]; me = [height(r, *a), height(r, *b)]
    if o >= 0:
        ot = [height(o, *a), height(o, *b)]; d = max(ot[0] - me[0], ot[1] - me[1])
        if d > .012: face('stair' if 'stair' in (R[r][1], R[o][1]) and d < .3 else 'kerb' if d < .3 else 'wall', b, a, ot[::-1], me[::-1])
        if d > .35: walls.append(num(*a, *b, min(me) - .5, max(ot) + .2))
        if -min(ot[0] - me[0], ot[1] - me[1]) > .35: walls.append(num(*a, *b, min(me) - .3, max(me) + 1.1)); fence.append(num(*a, me[0], *b, me[1]))
        continue
    n = np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a)); h = (a + b) / 2
    if SOLID.buffer(.25).contains(Point(h + n * .3)): walls.append(num(*a, *b, min(me) - 1, max(me) + 20)); continue
    z = [next((v for s in (.05, .3, .8) if (v := city(*(p + n * s))) is not None), None) for p in (a, b)]; z = [m0 if v is None else v for v, m0 in zip(z, me)]; d = max(me[0] - z[0], me[1] - z[1])
    if d > .35: face('wall', a, b, me, [min(z[0], me[0]) - .4, min(z[1], me[1]) - .4]); walls.append(num(*a, *b, min(me) - .3, max(me) + 1.1)); fence.append(num(*a, me[0], *b, me[1]))
    elif min(me[0] - z[0], me[1] - z[1]) < -1: walls.append(num(*a, *b, min(me) - 1, max(z) + .2))
    elif not (NORTH[0].distance(Point(h)) < .6 or NORTH[1].distance(Point(h)) < .6): opened.append(num(*a, *b))
# ---------- for the feet: stairs are slopes
ramps = []
for i, s in enumerate(STAIRS):
    c0, c1 = np.array(s[0].exterior.coords), np.array(s[-1].exterior.coords); a, e = ENDS[i]; q = [(*c0[0], a), (*c0[1], a), (*c1[2], e), (*c1[3], e)]; s1 = [q[0], q[1], q[2]], [q[0], q[2], q[3]]; ramps += [[num(*p) for p in t] for t in s1]
low3 = lambda p: (*p, sample(H[0], *p) + KERB); top3 = lambda p: (*p, max(SILL, low3(p)[2])); up2 = lambda t: [num(*p) for p in t]; IN, OUT = rim(0), rim(7 * TREAD)
for a0, a1, b0, b1 in zip(IN, IN[1:], OUT, OUT[1:]):      # in pieces: the square falls from left to right
    m = max(1, round(float(np.hypot(*np.subtract(a1, a0))) / 2.5)); at = lambda p, q, t: front(*(np.array(p) + (np.array(q) - p) * t))
    for t, u in ((k / m, (k + 1) / m) for k in range(m)): a, b, c, d = at(b0, b1, t), at(b0, b1, u), at(a0, a1, u), at(a0, a1, t); ramps += [up2((low3(a), low3(b), top3(c))), up2((low3(a), top3(c), top3(d)))]
ramps += [up2([top3(front(*p)) for p in (IN[0], a, b)]) for a, b in zip(IN[1:], IN[2:])]
rails = []
for k, w in MAP['ways'].items():
    if w['tags'].get('railway') != 'tram': continue
    p = LineString(w['p']).intersection(G)
    for l in getattr(p, 'geoms', [p]):
        if l.is_empty or l.geom_type != 'LineString': continue
        for off in (-.45, .45):
            q = np.array(shapely.segmentize(l, 3).parallel_offset(off, join_style='mitre').coords)
            for a, b in zip(q, q[1:]):
                n = np.array([a[1] - b[1], b[0] - a[0]]) / max(np.hypot(*(b - a)), 1e-6) * .035; z = [sample(H[0], *a) + .012, sample(H[0], *b) + .012]; i = [corner('rail', *(a - n), z[0]), corner('rail', *(b - n), z[1]), corner('rail', *(b + n), z[1]), corner('rail', *(a + n), z[0])]; out['rail']['f'] += [i[0], i[1], i[2], i[0], i[2], i[3]]
trees = [num(x, y, sample(H[1] if lowish.contains(Point(x, y)) else H[3] if upper.contains(Point(x, y)) else H[0], x, y)) for x, y, t in MAP['points'] if t.get('natural') == 'tree' and G.contains(Point(x, y)) and not SOLID.contains(Point(x, y))]
kerb = road.buffer(.62).exterior if road.geom_type == 'Polygon' else max(polys(road), key=lambda p: p.area).buffer(.62).exterior; bollards = [num(q.x, q.y) for q in (kerb.interpolate(k * 1.7) for k in range(int(kerb.length / 1.7))) if -358 < q.x < -300 and 12 < q.y < 62 and base.buffer(-.4).contains(q) and not apron(6).buffer(.3).contains(q) and Polygon([(-358, 62), (-337, 58), (-306, 50), (-304, 14), (-352, 12)]).contains(q)]
mine = union([G, *[Polygon(w['p']).buffer(.02) for w in HOUSES.values()]]).buffer(.05, join_style='mitre').buffer(-.05, join_style='mitre'); mine = max(polys(mine), key=lambda p: p.area); outline = [num(*p) for p in shapely.simplify(mine, .05).exterior.coords[:-1]]
(HERE / 'cache/base.wkt').write_text(base.wkt)
(HERE / 'data/floor.json').write_text(json.dumps(dict(at=AT.tolist(), mesh=out, ramps=ramps, walls=walls, open=opened, trees=trees, fence=fence, largo=[[num(*q) for q in p.exterior.coords] for p in polys(union([s for n, *_, s in R if n == 'pave']).difference(road.buffer(.6)).difference(apron(6).buffer(.3)).intersection(shapely.box(-360, 6, -300, 68)))], bollards=bollards, lawns=[[num(*q) for q in w['p']] for w in MAP['ways'].values() if w['tags'].get('landuse') == 'grass' and low.contains(Polygon(w['p']).centroid)]), separators=(',', ':')))
(HERE / 'place.json').write_text(json.dumps(dict(name='Largo Trindade Coelho e São Pedro de Alcântara', add='addSaoRoque', outline=outline), ensure_ascii=False))
print({k: len(o['f']) // 3 for k, o in out.items()}, 'walls', len(walls), 'open', len(opened), 'trees', len(trees), 'stairs', [num(a, e, (a - e) / (n + 1)) for (a, e), n in zip(ENDS, N)], (HERE / 'data/floor.json').stat().st_size // 1000, 'kB')
worst = max(max(abs(height(r, *P[i]) - height(r, *P[j])) / max(np.hypot(*(P[i] - P[j])), .5) for i, j in ((f[0], f[1]), (f[1], f[2]))) for f, r in zip(F, who) if r >= 0 and R[r][2] is not None); print('landing against terrace', [num(e[0] - sample(H[3], *p) - KERB) for e, ps in zip(ENDS, ([(-341.7, 242), (-341.2, 238)], [(-353.6, 338.5), (-351.6, 342.5), (-352.5, 342.6)])) for p in ps]); print('steepest floor', round(worst, 2)); assert all(.10 < (a - e) / (n + 1) < .20 for (a, e), n in zip(ENDS, N)), 'stair risers'
# ---------- picture
from PIL import Image, ImageDraw
S = 7; x1, y1, x2, y2 = G.bounds; im = Image.new('RGB', (int((x2 - x1 + 30) * S), int((y2 - y1 + 10) * S)), 'white'); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - x1 + 15) * S, (y2 + 5 - p[1]) * S); C = dict(calcada='#ddd3bd', sett='#777', kerb='#aaa', garden='#eac98f', path='#d8b070', grass='#7fb356', stair='#58c')
d.polygon([at(p) for p in outline], fill='#ddd', outline='#f0f')
for f, r in zip(F, who): r >= 0 and d.polygon([at(P[i]) for i in f], fill=C[R[r][1]], outline='#0002' if False else None)
for ax, ay, bx, by, *_ in walls: d.line([at((ax, ay)), at((bx, by))], fill='#c00', width=2)
for ax, ay, bx, by in opened: d.line([at((ax, ay)), at((bx, by))], fill='#00f', width=3)
for x, y, z in trees: u, v = at((x, y)); d.ellipse((u - 5, v - 5, u + 5, v + 5), outline='#060')
for f, r in list(zip(F, who))[::40]: r >= 0 and d.text(at(P[f].mean(0)), f'{height(r, *P[f].mean(0)):.1f}', fill='#000')
im.save(HERE / 'cache/ground.png')
