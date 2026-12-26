# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floor of the piece: outline, kerbs (plan.py), heights from the laser, border heights from the city's own tiles -> data/floor.json, place.json, cache/ground.png
uv run -q --with numpy --with scipy --with "shapely>=2.1" --with triangle --with pillow python parts/jose_c/ground.py      (after study.py)
After parts/principe_real/ground.py: every region has its own lift, and where two neighbours differ the edge becomes an upright face."""
import json, sys
import numpy as np, shapely, triangle
from scipy import ndimage as nd
from shapely import LineString, Polygon, Point
import plan
from plan import HERE, OUTLINE, PLOT, RING, ROAD, SOLID
from cityground import tiles
AT = np.array([-115., 650.]); KERB, FADE = .11, 4.
G = Polygon(OUTLINE); polys = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .02]; num = lambda *v: [round(float(x), 2) for x in v]
plot = Polygon(PLOT).buffer(-.02); inside = SOLID.union(Polygon(PLOT).buffer(.05))
base = max(polys(G.difference(inside.buffer(-.0))), key=lambda p: p.area); base = shapely.simplify(base.buffer(.12, join_style='mitre').intersection(G), .01)      # 12 cm under the fronts: no gap at the walls
road = base.intersection(ROAD); walk = base.difference(ROAD)
X, K = tiles(*(np.array(G.bounds) + [-9, -9, 9, 9])); TREE = shapely.STRtree(shapely.polygons(X[:, :, :2])); HIGH = np.array([k in ('pavement', 'stone', 'block') for k in K])
def city(x, y, kind=None):      # kind True: pavement side, False: road
    z = [float(np.linalg.solve(np.vstack([X[i][:, :2].T, np.ones(3)]), [x, y, 1]) @ X[i][:, 2]) for i in TREE.query(Point(x, y), 'intersects') if K[i] != 'stone' and (kind is None or HIGH[i] == kind)]; return max(z) if z else None
L = np.load(HERE / 'data/scan.npz'); st = float(L['step']); x0, y0 = map(float, (L['box'][0], L['box'][2])); Z = L['ground'].astype(float); gx, gy = np.meshgrid(x0 + st * np.arange(Z.shape[1]), y0 + st * np.arange(Z.shape[0]))
w = (shapely.contains_xy(G.buffer(12).difference(SOLID.buffer(.7)), gx, gy) & np.isfinite(Z)).astype(float); ok = shapely.contains_xy(base.buffer(4), gx, gy); w *= ok; assert np.isfinite(Z).any()
near_, wide = [nd.gaussian_filter(np.nan_to_num(Z) * w, s / st) / np.maximum(nd.gaussian_filter(w, s / st), 1e-12) for s in (2., 6)]; k = np.clip(nd.gaussian_filter(w, 2. / st) * 20, 0, 1); H = near_ * k + wide * (1 - k) - KERB / 2
sample = lambda x, y: float(nd.map_coordinates(H, [[(y - y0) / st], [(x - x0) / st]], order=1, mode='nearest')[0])
arms = road.difference(Polygon([plan.PRET_S[0], plan.WEST_N[0], *plan.WEST_N[1:], (-131, 698), (-120, 698), *plan.EAST_N[1:], plan.EAST_S[0], *plan.EAST_S[1:], (-94, 604), (-101, 602), *plan.WEST_S]).buffer(0))      # the rows of setts lie across each street
R = [('road', 'sett', 0, road), ('arms', 'sett_arm', 0, arms), ('pave', 'calcada', KERB, walk), ('kerb', 'kerb', KERB, ROAD.buffer(.17).difference(ROAD).intersection(walk))]
border = [np.array(s.coords) for s in getattr(base.exterior.difference(SOLID.buffer(.2)).difference(Polygon(PLOT).buffer(.2)), 'geoms', [])]; border = [s for s in border if LineString(s).length > .3 and G.exterior.distance(LineString(s).interpolate(.5, normalized=True)) < .02]
Q = {True: [], False: []}
for s in border:
    u = LineString(s)
    for d in np.arange(0, u.length + .1, .2):
        p = np.array(u.interpolate(d).coords[0])
        for high in (True, False):
            z = next((v for o in (0, .05, .15, .3) for a in (0, 1.57, 3.14, 4.71) if (v := city(p[0] + o * np.cos(a), p[1] + o * np.sin(a), high)) is not None), None)
            if z is not None: Q[high].append((*p, z))
Q = {h: np.array(v) for h, v in Q.items()}; cache = {}
def height(r, x, y):
    high = R[r][2] > 0; key = (round(x, 3), round(y, 3), high)
    if key not in cache:
        q = Q[high]; d = np.hypot(q[:, 0] - x, q[:, 1] - y); i = d.argmin(); fade = max(0, 1 - max(0, d[i] - .1) / FADE); fade = fade * fade * (3 - 2 * fade); own = sample(x, y) + R[r][2]; cache[key] = own + fade * (q[i, 2] - sample(*q[i, :2]) - R[r][2])
    return cache[key]
# ---------- triangles: every region's edge is an edge of the net
ways = [LineString(r) for *_, s in R for p in polys(s) for r in [p.exterior.coords, *[h.coords for h in p.interiors]]]; ways += [LineString(s) for s in border]; grid = shapely.unary_union([shapely.set_precision(v, .01) for v in ways]); grid = shapely.segmentize(shapely.unary_union(shapely.set_precision(grid, .01)), 1.5)
pts, segs = {}, set()
for g in getattr(grid, 'geoms', [grid]):
    i = [pts.setdefault((round(x, 2), round(y, 2)), len(pts)) for x, y in g.coords]; segs |= {(min(a, b), max(a, b)) for a, b in zip(i, i[1:]) if a != b}
bx = base.bounds; inner = [(float(x), float(y)) for x in np.arange(bx[0], bx[2], 1.5) for y in np.arange(bx[1], bx[3], 1.5)]; inner = [p for p in inner if base.contains(Point(p)) and grid.distance(Point(p)) > .5]
t = triangle.triangulate(dict(vertices=np.array(list(pts) + inner), segments=np.array(sorted(segs))), 'p'); P, F = t['vertices'], t['triangles']; e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; F = np.where((e1[:, 0] * e2[:, 1] > e1[:, 1] * e2[:, 0])[:, None], F, F[:, ::-1]); mid = P[F].mean(1)
who = np.full(len(F), -1); mine = shapely.contains_xy(base.buffer(.004), mid[:, 0], mid[:, 1])
for i, (*_, s) in enumerate(R): who[shapely.contains_xy(s.buffer(.004), mid[:, 0], mid[:, 1]) & mine] = i
size = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; assert not (mine & (who < 0) & (size > .02)).any(), 'floor without a region'
out, seen = {}, {}
def corner(mat, x, y, z):
    o = out.setdefault(mat, dict(v=[], f=[])); key = (mat, round(x, 2), round(y, 2), round(z, 3))
    if key not in seen: seen[key] = len(o['v']) // 3; o['v'] += [round((x - AT[0]) * 100), round((y - AT[1]) * 100), round(z * 100, 1)]
    return seen[key]
sides, opened, worst, step = {}, [], [], []
for f, r in zip(F, who):
    if r < 0: continue
    out.setdefault(R[r][1], dict(v=[], f=[])); q = [corner(R[r][1], *P[i], height(r, *P[i])) for i in f]; out[R[r][1]]['f'] += q
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): sides[a, b] = r
def face(mat, a, b, top, foot):
    q = [corner(mat, *a, foot[0]), corner(mat, *b, foot[1]), corner(mat, *b, top[1]), corner(mat, *a, top[0])]; out[mat]['f'] += [q[0], q[1], q[2], q[0], q[2], q[3]]
for (i, j), r in sides.items():
    o = sides.get((j, i), -1); a, b = P[i], P[j]; me = [height(r, *a), height(r, *b)]
    if o >= 0:
        ot = [height(o, *a), height(o, *b)]; d = max(ot[0] - me[0], ot[1] - me[1]); step.append((d, *num(*a)))
        if d > .02: face('kerb', b, a, ot[::-1], me[::-1])
    elif G.exterior.distance(Point((a + b) / 2)) < .02 and SOLID.distance(Point((a + b) / 2)) > .1: opened.append(num(*a, *b)); worst += [(min(abs(z - v) for v in (city(p[0] + e * np.cos(c), p[1] + e * np.sin(c), h) for h in (True, False) for e in (0, .1, .3) for c in (0, 1.57, 3.14, 4.71)) if v is not None), *p) for z, p in zip(me, (a, b)) if city(*p) is not None]
# ---------- small white stones as the middle line of both side streets and stop lines (photos 03, 04)
def strip(mat, p, q, half, lift=.006):
    p, q = np.array(p), np.array(q); n = np.array([p[1] - q[1], q[0] - p[0]]) / max(np.hypot(*(q - p)), 1e-6) * half; i = [corner(mat, *c, height(0, *c) + lift) for c in (p - n, q - n, q + n, p + n)]; out[mat]['f'] += [i[0], i[1], i[2], i[0], i[2], i[3]]
half = lambda a, b: (np.array(a) + b) / 2
for a, b in ((half(plan.P_S, plan.P_N), half(plan.PRET_S[0], plan.PRET_N[1])), (half(plan.T_S, plan.T_N), half(plan.TELH_S[1], plan.TELH_N[0]))):
    n = np.hypot(*(b - a)); u = (b - a) / n
    for d in np.arange(.4, n - 2.2, .9): strip('mark', a + u * d, a + u * (d + .3), .05)
line = lambda p, q: [strip('mark', np.array(p) + (np.array(q) - p) * s, np.array(p) + (np.array(q) - p) * (s + .06), .06) for s in np.arange(.06, .92, .1)]
line((-124.0, 652.4), (-123.2, 649.8)); line((-109.9, 652.0), (-111.5, 654.6)); line((-122.2, 660.6), (-118.4, 661.6))
# ---------- joints between the kerb stones, one a metre: on top and down the face, 3 mm clear
HI = next(i for i, r in enumerate(R) if r[2] > 0); LO = next(i for i, r in enumerate(R) if r[2] <= 0)
KV = np.array(out['kerb']['v'], float).reshape(-1, 3) / 100 + [*AT, 0]; KT = KV[np.array(out['kerb']['f']).reshape(-1, 3)]
def on_kerb(x, y):      # height of the finished kerb stones: their triangles are long, height() alone would be up to 1 cm beside them
    a, e, f = KT[:, 0], KT[:, 1] - KT[:, 0], KT[:, 2] - KT[:, 0]; D = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; ok = abs(D) > 1e-4; D = np.where(ok, D, 1); dx, dy = x - a[:, 0], y - a[:, 1]; u, v = (dx * f[:, 1] - dy * f[:, 0]) / D, (dy * e[:, 0] - dx * e[:, 1]) / D
    z = (a[:, 2] + u * e[:, 2] + v * f[:, 2])[ok & (u > -.03) & (v > -.03) & (u + v < 1.03)]; return z.max() if len(z) else height(HI, x, y)
rim = ROAD.exterior; inward = 1 if rim.is_ccw else -1; joints = 0
for d in np.arange(.5, rim.length, 1.):
    p, a, b = (np.array(rim.interpolate(v % rim.length).coords[0]) for v in (d, d - .1, d + .1)); u = (b - a) / np.hypot(*(b - a)); n = np.array([u[1], -u[0]]) * inward      # n: from the road to the pavement
    if not base.buffer(-.1).contains(LineString([p - n * .05, p + n * .2])): continue
    e, q = u * .007, p + n * .165; z = [on_kerb(*p) + .006, on_kerb(*q) + .006]; f = p - n * .004; foot = height(LO, *p); joints += 1
    for four in (((*(p - e), z[0]), (*(q - e), z[1]), (*(q + e), z[1]), (*(p + e), z[0])), ((*(f + e), foot), (*(f - e), foot), (*(f - e), z[0]), (*(f + e), z[0]))):
        i = [corner('joint', *c) for c in four]; m = np.cross(np.subtract(four[1], four[0]), np.subtract(four[2], four[0])); i = i if (m[2] > 1e-6 or abs(m[2]) < 1e-6 and m[:2] @ n < 0) else i[::-1]; out['joint']['f'] += [i[0], i[1], i[2], i[0], i[2], i[3]]
# ---------- the plot behind its wall: rubble ground, nobody walks there
b0, b1 = np.array(OUTLINE[22]), np.array(OUTLINE[21]); back = [b0 + (b1 - b0) * k for k in np.linspace(0, 1, 23)]; hill = [next((z for o in (.04, .15, .4, .8) if (z := city(p[0] + o, p[1] + .2 * o)) is not None), None) for p in back]; known = [k for k, z in enumerate(hill) if z is not None]; hill = np.interp(range(23), known, [hill[k] for k in known])      # the back edge lies on the city's garden
ring = [list(PLOT[0]), *[p.round(2).tolist() for p in back], *map(list, PLOT[3:])]; bed = [round(float(z), 2) for z in (sample(-106.3, 628) + .1, *hill, sample(-109, 638) + .3, sample(-109, 638) + .1)]; zof = {tuple(p): z for p, z in zip(map(tuple, ring), bed)}
for tri in shapely.constrained_delaunay_triangles(Polygon(ring)).geoms:
    c = list(tri.exterior.coords)[:3]; c = c if tri.exterior.is_ccw else c[::-1]; out.setdefault('earth', dict(v=[], f=[])); q = [corner('earth', *p, zof[round(p[0], 2), round(p[1], 2)]) for p in c]; out['earth']['f'] += q
print('plot', bed)
level = {k: [round(sample(*p) + KERB, 2) for p in r] for k, (r, _) in RING.items()}
json.dump(dict(at=AT.tolist(), mesh=out, open=opened, plot=[[PLOT[0], PLOT[4]], min(bed)]), open(HERE / 'data/floor.json', 'w'), separators=(',', ':'))
json.dump(dict(name='Rua de São José', add='addJoseC', outline=OUTLINE), open(HERE / 'place.json', 'w'), ensure_ascii=False)
np.savez_compressed(HERE / 'cache/height.npz', H=H, at=[x0, y0, st])      # for houses.py
worst.sort(reverse=True); print(joints, 'kerb joints', {k: len(o['f']) // 3 for k, o in out.items()}, 'open', len(opened), 'highest step', round(max(step)[0], 3), max(step)[1:], 'border over 5 cm', sum(q[0] > .05 for q in worst), [num(*q) for q in worst[:6]]); g = np.gradient(H, st); print('kB', (HERE / 'data/floor.json').stat().st_size // 1000)
from PIL import Image, ImageDraw
s = 14; bx1, by1, bx2, by2 = G.bounds; im = Image.new('RGB', (int((bx2 - bx1 + 6) * s), int((by2 - by1 + 6) * s)), 'white'); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - bx1 + 3) * s, (by2 + 3 - p[1]) * s); C = dict(sett='#998', sett_arm='#aa9', calcada='#ddd3bd', kerb='#666', earth='#a86', mark='#fff', joint='#000')
for r, _ in RING.values(): d.polygon([at(p) for p in r], fill='#fdd', outline='#a00')
for mat, o in out.items():
    v = np.array(o['v'], float).reshape(-1, 3) / 100
    for f in np.array(o['f']).reshape(-1, 3): d.polygon([at(v[i, :2] + AT) for i in f], fill=C[mat])
for ax, ay, cx, cy in opened: d.line([at((ax, ay)), at((cx, cy))], fill='#00f', width=4)
for f, r in list(zip(F, who))[::25]: r >= 0 and d.text(at(P[f].mean(0)), f'{height(r, *P[f].mean(0)):.2f}', fill='#006')
d.line([at(p) for p in OUTLINE + OUTLINE[:1]], fill='#f0f'); im.save(HERE / 'cache/ground.png')
assert max(step)[0] < .17 and not any(q[0] > .05 for q in worst), 'steps or border'
