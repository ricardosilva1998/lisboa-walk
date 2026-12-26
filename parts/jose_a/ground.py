# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground of the piece: setts, pavements, kerbs as triangles, heights from the laser -> data/floor.json, place.json, cache/ground.png
uv run -q --with numpy --with scipy --with "shapely>=2.1" --with triangle --with pillow python parts/jose_a/ground.py
Shortened from parts/principe_real/ground.py: every region has its own height, an upright kerb face where two neighbours differ, and at the border every region runs into the simple city's own height."""
import json, sys
import numpy as np, shapely, triangle
from scipy import ndimage as nd
from shapely import LineString, Point, Polygon
from shapely.ops import unary_union as union
import facts as F
HERE, ROOT = F.HERE, F.ROOT; AT = np.array([-155., 765.]); KERB, STONE, FADE = .10, .26, 4.      # floor.json counts in centimetres from AT; width of the kerb stones; metres over which our heights run into the city's
polys = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .001]; num = lambda *v: [round(float(x), 2) for x in v]
G = Polygon(F.G); SOLID = union([Polygon(h['p']).buffer(.06, join_style='mitre') for h in F.H.values()]).buffer(-.06, join_style='mitre')
base = max(polys(G.buffer(.02, join_style='mitre').difference(SOLID)), key=lambda p: p.area); base = base.buffer(-.1, join_style='mitre').buffer(.1, join_style='mitre'); rest = [p for p in polys(G.difference(union([SOLID, base]).buffer(.12))) if p.area > .3]
# ---------- where the kerbs run: wall lines of both sides, a pavement of the width the photos show in front of each
W = LineString([(-142.3, 717.7), (-144.1, 721.9), (-150.8, 737.6), (-156.2, 750.5), (-160.9, 763.2), (-163.7, 772.5), (-167, 782.3), (-168.3, 791.9), (-171.1, 811.6), (-172, 818)]); S_ = LineString([(-133, 716.2), (-138.7, 729.9), (-142.9, 740.3), (-145.2, 745.1), (-149.6, 754.2), (-152.2, 759.6)]); N_ = LineString([(-154.2, 762.3), (-156.9, 767.8), (-161.3, 781.4), (-162.3, 788.6), (-165.4, 811.6), (-166.2, 818)])
LS, LN = LineString([(-152.2, 759.6), (-137.1, 768.9)]), LineString([(-154.2, 762.3), (-139, 771.7)])      # Rua do Carriao, south and north wall
wide = lambda l, w: l.buffer(w, cap_style='flat', join_style='round', quad_segs=4)
FLARE = Polygon([(-145, 720.5), (-141, 722.2), (-141.7, 723.66), (-143.1, 725.2), (-144.9, 727.6), (-146.41, 730.5), (-147.8, 730)])      # the west pavement widens to the kerb of the street further south, before the first parked car
part = lambda l, f: LineString([p for p in shapely.segmentize(l, 1).coords if f(p[1])]); pave = union([FLARE, wide(W, 1.08), *[wide(part(W, lambda y: y < 757 + k), 1.25 - .017 * k) for k in range(10)], wide(S_, 1.3), wide(N_, 1.05), *[wide(part(N_, lambda y: y > 795 + k), 1.06 + .017 * k) for k in range(10)], wide(LS, .62), wide(LN, .55), Point(-152.2, 759.6).buffer(1.0), Point(-154.2, 762.3).buffer(.8)]); pave = pave.buffer(-.3).buffer(.3).buffer(.5, quad_segs=4).buffer(-.5, quad_segs=4).simplify(.02)      # both corners of the lane rounded
walk = base.intersection(pave); road = base.difference(pave)
lines = lambda g: [l for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString']; stones = road.buffer(STONE).difference(road).intersection(walk); edge = shapely.line_merge(shapely.MultiLineString(lines(road.boundary.intersection(walk.buffer(.02)))))
def across(l, d): a, b, c = [np.array(l.interpolate(v).coords[0]) for v in (d - .05, d + .05, d)]; n = np.array([a[1] - b[1], b[0] - a[0]]) / np.hypot(*(b - a)) * (STONE + .1); return LineString([c - n, c + n]).buffer(.012, cap_style='flat')
joints = union([across(l, d) for l in lines(edge) for d in np.arange(.6, l.length - .3, 1.05)]).intersection(stones)      # kerb stones of a good metre
R = [('sett', 0, road), ('calcada', KERB, walk), ('kerb', KERB, stones), ('joint', KERB, joints)]
# ---------- the simple city's ground
NORTH = 800      # there hiding tears holes into the cut city right at the border: our pavement is lifted onto those triangles instead
m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'], m['K']; NAME = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; b = G.buffer(80).bounds; c = X[:, :, :2].mean(1); q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); X, K = X[q].astype(float), K[q]; up = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2] > 1e-4; SIDE = X[~up]; X, K = X[up], K[up]
TREE = shapely.STRtree(shapely.polygons(X[:, :, :2])); FLOOR = np.array([NAME[k] not in ('block', 'stone') for k in K])
def city(x, y):
    z = [float(np.linalg.solve(np.vstack([T[:, :2].T, np.ones(3)]), [x, y, 1]) @ T[:, 2]) for T in X[[i for i in TREE.query(Point(x, y), 'intersects') if FLOOR[i]]]]; return max(z) if z else None
T2 = shapely.polygons(X[:, :, :2]); mid_ = X[:, :, :2].mean(1); inside = shapely.contains_xy(G, mid_[:, 0], mid_[:, 1]); cut = [i for i in range(len(X)) if T2[i].intersects(G) and not G.covers(T2[i])]
UPRIGHT = [m[:2] for t in SIDE for m in [t.mean(0)] if m[1] < NORTH and not G.contains(Point(m[:2])) and LineString(t[[0, 1, 2, 0], :2]).intersection(base).length > .3]      # its kerb faces that run in over our floor
def plane(i, x, y): return float(np.linalg.solve(np.vstack([X[i][:, :2].T, np.ones(3)]), [x, y, 1]) @ X[i][:, 2])
HIDE = [i for i in cut if mid_[i][1] < NORTH and not inside[i] and T2[i].intersection(G).area > .15 and T2[i].intersection(base).area > (.002 if NAME[K[i]] == 'block' else .08)]; inside[HIDE] = True      # whole triangles of the uncut city that reach in over our floor: place.json hides them by a 2 cm square (a release cuts it out: smaller than any check or foot sees) on their middle, the apron below stands in outside the outline
TIP = {'w': 218, 'e': 219}; TIP = {k: next(i for i in cut if NAME[K[i]] == 'pavement' and mid_[i][1] >= NORTH and T2[i].intersection(base).area > 1 and (mid_[i][0] < -168.3) == (k == 'w')) for k in TIP}      # the city's pavement triangle of either side
def lifted(z, x, y): t = np.clip((y - 797.5) / 5, 0, 1); return z + t * t * (3 - 2 * t) * min(.082, max(z, plane(TIP['w' if x < -167.9 else 'e'], x, y) + .022) - z) * min(1, max(0, 812 - y) / 1.5 + .25)      # our pavement runs up onto its plane over 5 m
# ---------- heights: the laser smoothed inside the street only
L = np.load(HERE / 'data/scan.npz'); x0, _, y0, _ = L['box']; Z = L['ground'].astype(float); gx, gy = np.meshgrid(x0 + np.arange(Z.shape[1]) / 2, y0 + np.arange(Z.shape[0]) / 2)
near_ = union([base, wide(LineString([(-153.2, 761), (-128, 776.5)]), 1.6), wide(LineString([(r[1], r[2]) for r in F.MID]), 3.4)]); w = (shapely.contains_xy(near_.buffer(-.5), gx, gy) & np.isfinite(Z)).astype(float); fine, far = [nd.gaussian_filter(np.nan_to_num(Z) * w, s) / np.maximum(nd.gaussian_filter(w, s), 1e-12) for s in (2.6, 12)]; k = np.clip(nd.gaussian_filter(w, 2.6) * 20, 0, 1); H = fine * k + far * (1 - k) - .05      # .05: half a kerb, the laser sees road and pavement as one
sample = lambda x, y: float(nd.map_coordinates(H, [[(y - y0) * 2], [(x - x0) * 2]], order=1, mode='nearest')[0])
print('laser against the table, middle of the street:', [round(sample(r[1], r[2]) + .05 - r[3], 2) for r in F.MID])
free = base.exterior.difference(SOLID.buffer(.08)); free = shapely.line_merge(free) if free.geom_type != 'LineString' else free; border = [np.array(s.coords) for s in lines(free) if s.length > .3]; Q = []
for s in border:
    u = LineString(s)
    for d in np.arange(0, u.length + .1, .2):
        p, a, e = [np.array(u.interpolate(v).coords[0]) for v in (d, max(d - .05, 0), d + .05)]; n = np.array([a[1] - e[1], e[0] - a[0]]) / max(np.hypot(*(e - a)), 1e-9); z = next((v for o in (.04, -.04, .15, -.15) if (v := city(*(p + n * o))) is not None), None)
        if z is not None and abs(z - sample(*p) - .05) < .8: Q.append((*p, z))
Q = np.array(Q); SIDE_ = [np.array([g.distance(Point(q[:2])) < .02 for q in Q]) for g in (road, walk)]      # which border points lie on our road, which on our pavement: each follows its own kind, else the road climbs beside a pavement of the city
for up_ in (0, 1): t_ = SIDE_[up_]; SIDE_[up_] = np.array([t_[i] and not any(t_[j] and np.hypot(*(Q[i, :2] - Q[j, :2])) < .7 and (Q[i, 2] - Q[j, 2]) * (1 - 2 * up_) > .05 for j in range(len(Q))) for i in range(len(Q))])      # and at the kerb itself, where both meet, the point of the other height does not count
def near(x, y, up): d = np.hypot(Q[:, 0] - x, Q[:, 1] - y); d = np.where(SIDE_[up], d, 1e3); return d.min(), Q[d.argmin()]
cache = {}; edge_ = walk.boundary
print('border:', [(num(*s[0]), num(*s[-1])) for s in border], 'city minus ours', [(num(*q), round(q[2] - sample(*q[:2]), 2)) for q in Q[::6]])
def height(r, x, y):
    k = (round(x, 3), round(y, 3), R[r][1] > 0)
    if k not in cache:
        d, q = near(x, y, int(R[r][1] > 0))
        if d < .11 and edge_.distance(Point(x, y)) < .02: c = Q[np.hypot(Q[:, 0] - x, Q[:, 1] - y) < d + .1]; q = c[c[:, 2].argmax() if R[r][1] > 0 else c[:, 2].argmin()] if np.ptp(c[:, 2]) > .07 else q      # our kerb meets one of the city: the road takes the low side, the pavement the high one
        cache[k] = sample(x, y), max(0, 1 - max(0, d - .11) / FADE), q[2] - sample(q[0], q[1])
    z, w, gap = cache[k]; z += R[r][1] + w * (gap - R[r][1]); return lifted(z, x, y) if R[r][1] else z + .35 * (lifted(z + KERB, x, y) - z - KERB)      # the road rises a third with it, else the kerb gets 20 cm high
# ---------- triangles
ways = [LineString(r) for *_, s in R for p in polys(s.intersection(base)) for r in [p.exterior.coords, *[h.coords for h in p.interiors]]] + [shapely.segmentize(LineString(s), .5) for s in border]; grid = shapely.unary_union([shapely.set_precision(w, .01) for w in ways]); grid = shapely.segmentize(shapely.unary_union(shapely.set_precision(grid, .01)), 2)
pts, segs = {}, set()
for g in getattr(grid, 'geoms', [grid]):
    i = [pts.setdefault((round(x, 2), round(y, 2)), len(pts)) for x, y in g.coords]; segs |= {(min(a, b), max(a, b)) for a, b in zip(i, i[1:]) if a != b}
bx = base.bounds; inner = [(float(x), float(y)) for x in np.arange(bx[0], bx[2], 1.5) for y in np.arange(bx[1], bx[3], 1.5)]; inner = [p for p in inner if base.contains(Point(p)) and grid.distance(Point(p)) > .4]
t = triangle.triangulate(dict(vertices=np.array(list(pts) + inner), segments=np.array(sorted(segs))), 'p'); P, T = t['vertices'], t['triangles']; e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; T = np.where((e1[:, 0] * e2[:, 1] > e1[:, 1] * e2[:, 0])[:, None], T, T[:, ::-1]); mid = P[T].mean(1)
who = np.full(len(T), -1); mine = shapely.contains_xy(base.buffer(.004), mid[:, 0], mid[:, 1])
for i, (*_, s) in enumerate(R): who[shapely.contains_xy(s.buffer(.004), mid[:, 0], mid[:, 1]) & mine] = i
for i in np.flatnonzero((who < 0) & mine): who[i] = min(range(len(R)), key=lambda r: R[r][2].distance(Point(mid[i])))      # a hair between two surfaces goes to the nearer one
out, seen = {}, {}
def corner(mat, x, y, z):
    o = out.setdefault(mat, dict(v=[], f=[])); key = (mat, round(x, 2), round(y, 2), round(z, 3))
    if key not in seen: seen[key] = len(o['v']) // 3; o['v'] += [round((x - AT[0]) * 100), round((y - AT[1]) * 100), round(z * 100, 1)]
    return seen[key]
sides, walls, opened, worst, step, tall = {}, [], [], [], 0, (0,)
for f, r in zip(T, who):
    if r < 0: continue
    k = [corner(R[r][0], *P[i], height(r, *P[i])) for i in f]; out[R[r][0]]['f'] += k
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): sides[a, b] = r
for (i, j), r in sides.items():
    o = sides.get((j, i), -1); a, b = P[i], P[j]; me = [height(r, *a), height(r, *b)]
    if o >= 0:
        ot = [height(o, *a), height(o, *b)]; d = max(ot[0] - me[0], ot[1] - me[1]); step = max(step, d); tall = max(tall, (round(float(d), 3), *num(*a)))
        if d > .005: k_ = 'joint' if R[o][0] == 'joint' else 'kerb'; q = [corner(k_, *b, me[1]), corner(k_, *a, me[0]), corner(k_, *a, ot[0]), corner(k_, *b, ot[1])]; out[k_]['f'] += [q[0], q[1], q[2], q[0], q[2], q[3]]
        continue
    n = np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a)); h = (a + b) / 2
    if SOLID.buffer(.1).contains(Point(h + n * .15)): walls.append(num(*a, *b, min(me) - 1, max(me) + 20)); continue
    if base.exterior.distance(Point(h)) < .1: opened.append(num(*a, *b)); u = np.array([-n[1], n[0]]); worst += [(min(abs(m0 - v) for v in (city(*(p + n * .04 + u * o)) for o in (-.5, -.3, -.12, 0, .12, .3, .5)) if v is not None), *p) for m0, p in zip(me, (a, b)) if any(city(*(p + n * .04 + u * o)) is not None for o in (-.5, -.3, -.12, 0, .12, .3, .5))]
    # a skirt below the edge, so that no crack shows the sky; also inside the floor, where a triangle without area leaves an edge alone
    k_ = 'sett' if R[r][0] == 'sett' else 'kerb'; q = [corner(k_, *a, me[0] - .3), corner(k_, *b, me[1] - .3), corner(k_, *b, me[1] - .004), corner(k_, *a, me[0] - .004)]; out[k_]['f'] += [q[0], q[1], q[2], q[0], q[2], q[3]]
# the simple city drops a triangle whole when its middle lies inside our outline (a release cuts them first, far/cutlines.py): what is then missing outside it, 1.5 cm lower, so that it vanishes under the cut city
apron = 0
for i in cut:
    if not inside[i] or NAME[K[i]] in ('block', 'stone') and i not in HIDE: continue
    for g in polys(T2[i].difference(G.buffer(-.01))):
        kind = 'far_' + ('block' if NAME[K[i]] == 'block' else 'kerb' if NAME[K[i]] == 'stone' else 'sett' if NAME[K[i]] in ('sett', 'asphalt', 'lane') else 'calcada'); o_ = out.setdefault(kind, dict(v=[], f=[])); apron += g.area
        for t_ in shapely.get_parts(shapely.constrained_delaunay_triangles(g)): o_['f'] += [corner(kind, x, y, plane(i, x, y) - .015) for x, y in list(shapely.geometry.polygon.orient(t_).exterior.coords)[:3]]
        for ring in (g.exterior, *g.interiors):      # sides down from the city's own height, seen from both sides, or the sky shows through where kerb or road next to it lies lower or higher
            for a, b in zip(ring.coords, ring.coords[1:]): q = [corner(kind, *p, plane(i, *p) - d) for p, d in ((a, .001), (b, .001), (b, .17), (a, .17))]; o_['f'] += [q[k] for k in (0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0)]
        for j in TREE.query(g.buffer(.02), 'intersects'):      # a whole triangle of the city beside it that lies higher: its kerb face went with the dropped one
            if not FLOOR[j] or inside[j]: continue
            for l in lines(T2[j].exterior.intersection(g.buffer(.06))):
                for a, b in zip(l.coords, l.coords[1:]):
                    if np.hypot(a[0] - b[0], a[1] - b[1]) > .1 and plane(j, *a) - plane(i, *a) > .03: k_ = 'far_kerb'; out.setdefault(k_, dict(v=[], f=[])); q = [corner(k_, *p, plane(j, *p) - d) for p, d in ((a, .002), (b, .002), (b, .22), (a, .22))]; out[k_]['f'] += [q[k] for k in (0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0)]
print('apron', round(apron, 1), 'm2')
(HERE / 'data/floor.json').write_text(json.dumps(dict(at=AT.tolist(), mesh=out, walls=walls, open=opened, line=[r[1:3] for r in F.MID], lane=[[-153.2, 761], [-138, 770.3]], posts=[]), separators=(',', ':')))
(HERE / 'place.json').write_text(json.dumps(dict(name='Rua de São José, north piece', add='addJoseA', outline=F.G, hide=[[num(x + u, y + v) for u, v in ((-.01, -.01), (.01, -.01), (.01, .01), (-.01, .01))] for x, y in [*mid_[HIDE], *UPRIGHT]]), ensure_ascii=False))
worst.sort(reverse=True); print({k: len(o['f']) // 3 for k, o in out.items()}, 'walls', len(walls), 'open', len(opened), 'step', round(step, 3), 'at', tall); print('border corners', len(worst), 'over 5 cm', [num(*w) for w in worst if w[0] > .05][:9]); print('outline without house or street:', [(round(p.area, 1), num(*p.centroid.coords[0])) for p in rest], 'open sides', opened)
for name, l in (('west', W), ('south-east', S_), ('north-east', N_)): print(name, 'kerb', [[num(*p) for p in g.simplify(.03).coords] for g in lines(shapely.line_merge(shapely.MultiLineString(lines(road.boundary.intersection(wide(l, 1.6))))))])
from PIL import Image, ImageDraw
s = 14; x1, y1, x2, y2 = base.bounds; im = Image.new('RGB', (int((x2 - x1 + 4) * s), int((y2 - y1 + 4) * s)), 'white'); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - x1 + 2) * s, (y2 + 2 - p[1]) * s); C = dict(sett='#667', calcada='#ddd3bd', kerb='#aa9', joint='#000', far_sett='#99b', far_calcada='#eec', far_kerb='#888', far_block='#a86')
for mat, o in out.items():
    v = np.array(o['v'], float).reshape(-1, 3) / 100
    for f in np.array(o['f']).reshape(-1, 3): d.polygon([at(v[i, :2] + AT) for i in f], fill=C[mat], outline='#999')
for ax, ay, bx_, by, *_ in walls: d.line([at((ax, ay)), at((bx_, by))], fill='#c00', width=3)
for ax, ay, bx_, by in opened: d.line([at((ax, ay)), at((bx_, by))], fill='#00f', width=4)
for r in F.MID: d.text(at(r[1:3]), f'{height(0, *r[1:3]):.2f} / {r[3]}', fill='#ff0')
im.save(HERE / 'cache/ground.png')
assert step < .185 and not any(w[0] > .05 for w in worst), 'steps or border'
