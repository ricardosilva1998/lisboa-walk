# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground of the Miradouro de Santa Catarina: plan.py's surfaces with heights from the laser, stairs step by step, walls -> data/floor.json, place.json, cache/base.wkt, cache/ground.png
uv run -q --with numpy --with scipy --with "shapely>=2.1" --with triangle --with pillow --with rasterio --with pyproj --with trimesh python parts/santa_catarina/ground.py       (about 30 s, no Blender)
After the model of parts/principe_real/ground.py: every region has its own height, and where two neighbours differ the edge between them becomes an upright face by itself. Heights are planes fitted to laser cells that can be seen from the point: a cell behind a retaining wall never counts. At an open border the ground runs into the neighbour's own height (Bica's floor.glb, else the simple city)."""
import json, math, pathlib, sys
import numpy as np, shapely, triangle, trimesh
from scipy.spatial import cKDTree
from shapely import LineString, Point, Polygon
from shapely.ops import unary_union as union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import plan
p = plan.build(); S = plan.surfaces(p); PLAN = json.loads((HERE / 'data/plan.json').read_text())
AT = np.array([-790., -180.]); KERB, FADE = .08, 5.      # floor.json counts in centimetres from AT; metres from an open border over which our heights run into the neighbour's
polys = lambda g, least=.02: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > least]
num = lambda *v: [round(float(x), 2) for x in v]
OURS = sorted({f['id'].split('_')[0] for f in PLAN['houses']}); HOMES = {k: p['homes'][k] for k in OURS}; SOLID = union(list(p['homes'].values()))
WALL = {k: LineString(l) for k, (l, _) in plan.WALLS.items()}; EDGE, UPPER, FENCE = WALL['edge of the esplanade'], WALL['upper square over kiosk and lane'], WALL['garden of the Pharmacy Museum']
base = max(polys(shapely.set_precision(p['region'], .01)), key=lambda q: q.area); kind = lambda *k: union([g for _, q, g in S if q in k]).buffer(.005)

# ---------- heights: a plane fitted to the laser cells near a point, none from behind a wall
x0, y0, x1, y1 = plan.BOX; Z = plan.laser()[2].astype(float); gx, gy = np.meshgrid(x0 + np.arange(Z.shape[1]) * .5, y0 + np.arange(Z.shape[0]) * .5)
FRONT = {f['id']: LineString([f['a'], f['b']]) for f in PLAN['houses']}; smear = union([FRONT['w272456332_0'].buffer(4.6), LineString([(-735.1, -178.8), (-746.4, -185.5)]).buffer(3.2), *[FRONT[k].buffer(3.2) for k in ('w271452806_1', 'w271452807_0', 'w476387977_0', 'w476387977_1')], FRONT['w290237678_1'].buffer(6)])      # along these fronts the laser's ground runs up or down into the house by .7 to 2 m
barrier = union([EDGE, UPPER]); seen = shapely.contains_xy(base.buffer(-.6).difference(smear), gx, gy) & (shapely.distance(shapely.points(gx, gy), barrier) > 1.1); C = np.c_[gx[seen], gy[seen], Z[seen]]; CELLS = [C, cKDTree(C[:, :2])]; shapely.prepare(barrier); known = {}
shapely.prepare(smear)
def fit(x, y):
    C, tree, stiff = CELLS[0], CELLS[1], 2. if shapely.intersects_xy(smear, x, y) else .02
    for r, s in ((3.5, 1.1), (9, 3.)):
        i = np.array(tree.query_ball_point((x, y), r), int)
        if len(i): i = i[~shapely.intersects(barrier, shapely.linestrings(np.stack([np.broadcast_to((x, y), (len(i), 2)), C[i, :2]], 1)))]
        if len(i) >= 14: break
    else: return float(tree.data.shape[0] and C[tree.query((x, y))[1], 2])
    d = C[i, :2] - (x, y); w = np.exp(-(d ** 2).sum(1) / (2 * s * s)) + 1e-9; A = np.c_[np.ones(len(i)), d]; return float(np.linalg.solve((A * w[:, None]).T @ A + np.diag([0, stiff, stiff]) * w.sum(), (A * w[:, None]).T @ C[i, 2])[0])
def sample(x, y):
    k = (round(x, 2), round(y, 2))
    if k not in known: known[k] = fit(*k) - KERB / 2
    return known[k]

# ---------- what stands on the other side of an open border
def flat(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return T[np.abs(n[:, 2]) > .3 * np.linalg.norm(n, axis=1) + 1e-6]
m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'].astype(float), m['K']; NAME = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; b = base.buffer(9).bounds; c = X[:, :, :2].mean(1); q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]) & ~np.isin(K, [NAME.index('block'), NAME.index('stone')]); CITY = flat(X[q])
g = trimesh.load(ROOT / 'parts/bica/floor.glb', process=False); BICA = flat(np.concatenate([(lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1))(trimesh.transform_points(o.vertices, g.graph.get(n)[0])[o.faces]) for n in g.graph.nodes_geometry for o in [g.geometry[g.graph.get(n)[1]]] if o.visual.material.name.startswith('bica_floor')]))
class Net:
    def __init__(s, T): s.T = T; s.t = shapely.STRtree(shapely.polygons(T[:, :, :2]))
    def __call__(s, x, y): z = [float(np.linalg.solve(np.vstack([T[:, :2].T, np.ones(3)]), [x, y, 1]) @ T[:, 2]) for T in s.T[s.t.query(Point(x, y), 'intersects')]]; return max(z) if z else None
THEIRS = union(shapely.set_precision(shapely.polygons(BICA[:, :, :2]), .01)); CITY, BICA = Net(CITY), Net(BICA); bica = p['bica']; lines = {k: LineString(l) for k, (l, _) in plan.BORDERS.items()}
def side(a, b):      # what a stretch of our edge looks onto, a to b with our ground on the left
    a, b = np.array(a), np.array(b); n = np.array([b[1] - a[1], a[0] - b[0]]) / max(np.hypot(*(b - a)), 1e-9); h = (a + b) / 2; q = Point(h + n * .3); h = Point(h)
    if SOLID.buffer(.02).contains(q) or SOLID.distance(h) < .06: return 'house', n
    if THEIRS.distance(q) < .1: return 'bica', n
    if bica.contains(q): return 'house', n
    if any(l.distance(h) < .2 for l in lines.values()): return 'city', n
    if FENCE.distance(h) < .5: return 'museum', n
    return ('edge' if EDGE.distance(h) < 2.5 or terrace.distance(h) < .1 else 'yard'), n
GATES = [FENCE.interpolate(FENCE.project(Point(q))) for q in ((-803.2, -192.6), (-791.2, -200.4))]      # photo 16: two gates 6.3 m to each side of the palace's axis
terrace = kind('slab', 'green'); strip = bica.buffer(.05).difference(union([THEIRS, SOLID])).intersection(base.buffer(1.5)).buffer(-.02).buffer(.03)      # Bica's houses stand up to .6 m inside its outline and nobody has paved that: we pave up to their walls
base = max(polys(shapely.set_precision(union([base, *polys(strip, .1)]).buffer(.02).buffer(-.02), .01)), key=lambda q: q.area)
ring = list(base.exterior.coords)      # corners at both ends of each gate, so that the low wall can stop there
for g in GATES:
    for k in (-1.35, 1.35): q = base.exterior.interpolate(base.exterior.project(g) + k); i = min(range(len(ring) - 1), key=lambda i: LineString(ring[i:i + 2]).distance(q)); ring.insert(i + 1, (q.x, q.y))
base = Polygon(ring, base.interiors)
def over(a, n): net = {'bica': BICA, 'city': CITY}; return lambda s: next((v for o in (.02, .1, .25) if (v := net[s](*(np.array(a) + n * o))) is not None), None)
Q = []
for k, ring in enumerate([base.exterior, *base.interiors]):      # not `ring is base.exterior`: shapely makes a new object every time, the edge was walked backwards until 24 December
    ring = np.array(shapely.segmentize(ring if ring.is_ccw == (k == 0) else ring.reverse(), .25).coords)
    for a, b in zip(ring, ring[1:]):
        s, n = side(a, b); h = (a + b) / 2
        if s in ('bica', 'city') and (z := over(h, n)(s)) is not None: Q.append((*h, z, z - sample(*h) - KERB / 2))
Q = np.array(Q); far_off = [num(*q) for q in Q if abs(q[3]) > .5]; print('open border', len(Q), 'points, neighbour against laser: middle', round(float(np.median(np.abs(Q[:, 3]))), 2), 'worst', round(float(np.abs(Q[:, 3]).max()), 2), 'over .5 m:', len(far_off), far_off[::6][:8])
QT = cKDTree(Q[:, :2])
def street(x, y, lift=KERB):
    d, i = QT.query((x, y)); w = max(0, 1 - max(0, d - .15) / FADE); z = sample(x, y); z = z + lift + w * (Q[i, 2] - sample(Q[i, 0], Q[i, 1]) - lift) if w else z + lift
    for l, level in HEADS:      # the street comes level to the head and foot of a stair
        d = l.distance(Point(x, y))
        if d < 2.5: t = 1 - d / 2.5; z += t * t * (3 - 2 * t) * (1 - w) * (level - z)      # but the neighbour's ground comes first, else a ledge of 40 cm beside the stair
    return z

# ---------- stairs: risers where the climb of the laser passes the middle of each step
STEPS, RAILS, rest, ENDS, HEADS = [], [], [], [], []
for name, (i, half, count, s0, s1) in plan.STAIRS.items():
    g = p['piece'].get(name)
    if g is None or g.area < 3: continue
    l = p['line'](i, s0, s1); c = np.array(l.coords); a = c[0]; u = c[-1] - a; L = np.hypot(*u); u /= L; at = lambda s: a + u * s; along = lambda q: (np.array(q) - a) @ u
    if name.startswith('Terrace'):
        up = name.endswith('lane'); lo, hi = (.3, .3 + 7 * .36) if up else (.8, .8 + 17 * .36); zs = (street(*at(lo - .3), 0), 36.7) if up else (36.7, plan.LEVEL['esplanade'](at(hi)[1])); n = count; cut = lo + (np.arange(n) + .0) * .36; ends = [g.intersection(Polygon([at(s) + np.array([-u[1], u[0]]) * k for s, k in ((e0, -9), (e1, -9), (e1, 9), (e0, 9))])) for e0, e1 in ((-9, lo), (cut[-1], 99))]
        rest += [('sett' if up else 'kiosk platform', ends[0]), ('kiosk platform' if up else 'esplanade', ends[1])]
    else:
        ss = np.arange(0, L + .01, .1); ok = np.array([g.buffer(-.3).distance(Point(at(s))) < .05 for s in ss]); z = np.array([sample(*at(s)) if o else np.nan for s, o in zip(ss, ok)]); down = np.nanmedian(z[-15:] if ok[-15:].any() else z) < np.nanmedian(z[:15]); inside = ss[ok]; w = 8
        steep = np.array([ok[max(0, k - w)] and ok[min(len(ss) - 1, k + w)] and abs(z[min(len(ss) - 1, k + w)] - z[max(0, k - w)]) > .13 * (min(len(ss) - 1, k + w) - max(0, k - w)) * .1 for k in range(len(ss))]); r = ss[steep]; lo, hi = max(inside[0] + .4, r.min()), min(inside[-1] - .4, r.max()); zs = street(*at(lo), KERB / 2), street(*at(hi), KERB / 2); fall = abs(zs[0] - zs[1]); n = count if count and abs(fall / count - .17) < .03 else round(fall / .17)
        t = (ss >= lo) & (ss <= hi) & ok; q = np.abs(z[t] - z[t][0]); q = np.maximum.accumulate(q) + np.arange(t.sum()) * 1e-6; q = q / q[-1] * n; cut = np.interp(np.arange(n) + .5, q, ss[t])
        for k in range(1, n): cut[k] = max(cut[k], cut[k - 1] + .27)
        for k in range(n - 2, -1, -1): cut[k] = min(cut[k], cut[k + 1] - .27, hi)
    v = np.array([-u[1], u[0]]); rise = (zs[1] - zs[0]) / n
    if not name.startswith('Terrace'): ENDS += [(LineString([at(s) - v * 9, at(s) + v * 9]).intersection(g.buffer(.1)), z) for s, z in ((cut[0], zs[0]), (cut[-1], zs[1]))]
    for k in range(n - 1): STEPS.append((name, g.intersection(Polygon([at(cut[k]) - v * 9, at(cut[k + 1]) - v * 9, at(cut[k + 1]) + v * 9, at(cut[k]) + v * 9])), zs[0] + rise * (k + 1)))
    if not name.startswith('Terrace') and 'Sequeiro' not in name: q = [(cut[0] - .3, zs[0]), *[(cut[k], zs[0] + rise * (k + 1)) for k in range(0, n, 6)], (cut[-1] + .3, zs[1])]; off = {'Escadinhas da Travessa de Santa Catarina': 1.25, 'Travessa da Laranjeira': -.62}.get(name, 0); RAILS.append([num(*(at(s) + v * off), z) for s, z in q])      # off: from the map's line to the middle between the walls; on the line the first post stood in the walker's way (tools/waysout.mjs, 24 December)
    print(f'{name}: {n} steps of {abs(rise):.3f}, {cut[0]:.1f} to {cut[-1]:.1f} of {L:.1f} m, z {zs[0]:.2f} to {zs[1]:.2f}, narrowest tread {np.diff(cut).min():.2f}')

treads = union([g for _, g, _ in STEPS]).buffer(.3); C = C[~shapely.contains_xy(treads, C[:, 0], C[:, 1])]; CELLS[:] = [C, cKDTree(C[:, :2])]; known.clear(); HEADS += ENDS      # a street beside a stair does not follow it down

# ---------- regions, the later ones win: (material, height)
road = kind('sett').buffer(.25).buffer(-.5).buffer(.25).intersection(base); green = kind('green'); slabs = {n: union([g for m, k, g in S if m == n and k == 'slab']).buffer(.005) for n in ('kiosk platform', 'esplanade', 'terrace, rest')}; slabs['esplanade'] = slabs['esplanade'].union(slabs.pop('terrace, rest'))
for n, g in rest:
    if n in slabs: slabs[n] = slabs[n].union(g)
    else: road = road.union(g)
road = road.simplify(.07); kerb = road.buffer(.25, quad_segs=1, join_style='mitre', mitre_limit=1.5)
upper = union([g for n, k, g in S if n == 'Rua de Santa Catarina, upper square' and k == 'pavement']); ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t))); level = lambda n: lambda x, y: (lambda z, w: z + w * (street(x, y, 0) - z) if w else z)(plan.LEVEL[n](y), ease((y + 204) / 6) if n == 'esplanade' and x < -840 else 0)      # its north end runs into the street
R = [('calcada', street, base), ('cubes', street, upper), ('sett', lambda x, y: street(x, y, 0), road), ('kerb', street, kerb.difference(road).difference(union([green, *slabs.values()]).buffer(.3))), *[('slabs', level(n), g) for n, g in slabs.items()], ('grass', street, green), *[('stair', (lambda z: lambda x, y: z)(z), g) for _, g, z in STEPS]]
R = [(m, h, g.intersection(base)) for m, h, g in R]; GREEN = next(i for i, r in enumerate(R) if r[0] == 'grass'); FIRST = len(R) - len(STEPS)
memo = {}
def height(r, x, y):
    k = (r if r > 2 else r, round(x, 3), round(y, 3))
    if k not in memo: memo[k] = R[r][1](x, y)
    return memo[k]

# ---------- triangles: every region's edge is an edge of the net
ways = [LineString(r) for *_, s in R for q in polys(s) for r in [q.exterior.coords, *[h.coords for h in q.interiors]]]; grid = shapely.unary_union(ways, grid_size=.02); grid = shapely.unary_union(shapely.segmentize(grid, 3.), grid_size=.02); pts, segs = {}, set()
for g in getattr(grid, 'geoms', [grid]):
    i = [pts.setdefault((round(x, 2), round(y, 2)), len(pts)) for x, y in g.coords]; segs |= {(min(a, b), max(a, b)) for a, b in zip(i, i[1:]) if a != b}
bx = base.bounds; inner = [(float(x), float(y)) for x in np.arange(bx[0], bx[2], 3.) for y in np.arange(bx[1], bx[3], 3.)]; inner = [q for q in inner if base.contains(Point(q)) and grid.distance(Point(q)) > .7]
t = triangle.triangulate(dict(vertices=np.array(list(pts) + inner), segments=np.array(sorted(segs))), 'p'); P, F = t['vertices'], t['triangles']; cross = lambda F: (lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = np.where((cross(F) > 0)[:, None], F, F[:, ::-1]); mid = P[F].mean(1); who = np.full(len(F), -1); mine = shapely.contains_xy(base.buffer(.004), mid[:, 0], mid[:, 1])
for i, (*_, s) in enumerate(R): who[shapely.contains_xy(s.buffer(.004), mid[:, 0], mid[:, 1]) & mine] = i
out, have = {}, {}
def corner(mat, x, y, z):
    o = out.setdefault(mat, dict(v=[], f=[])); key = (mat, round(x, 2), round(y, 2), round(z, 3))
    if key not in have: have[key] = len(o['v']) // 3; o['v'] += [round((x - AT[0]) * 100), round((y - AT[1]) * 100), round(z * 100, 1)]
    return have[key]
def face(mat, a, b, top, foot): q = [corner(mat, *a, foot[0]), corner(mat, *b, foot[1]), corner(mat, *b, top[1]), corner(mat, *a, top[0])]; out[mat]['f'] += [q[0], q[1], q[2], q[0], q[2], q[3]]      # upright, seen with a on the left
def lid(mat, a, b, n, za, zb, w=.24): c, d = np.array(b) + n * w, np.array(a) + n * w; q = [corner(mat, *a, za), corner(mat, *d, za), corner(mat, *c, zb), corner(mat, *b, zb)]; out[mat]['f'] += [q[0], q[1], q[2], q[0], q[2], q[3]]
# tall, below: beside a stair only above .6 m, because the street leans across its head and the last step is higher at one end
sides, walls, opened, fence, bars, iron, rope, worst, STEEP, high, ends = {}, [], [], [], [], [], [], [], [], 0, {}
for f, r in zip(F, who):
    if r < 0: continue
    k = [corner(R[r][0], *P[i], height(r, *P[i])) for i in f]; out[R[r][0]]['f'] += k
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): sides[a, b] = r
for (i, j), r in sides.items():
    o = sides.get((j, i), -1); a, b = P[i], P[j]; me = [height(r, *a), height(r, *b)]
    if o >= 0:
        ot = [height(o, *a), height(o, *b)]; d = max(ot[0] - me[0], ot[1] - me[1])
        if (r == GREEN) != (o == GREEN) and r < o: (rope if R[r][0] == 'slabs' or R[o][0] == 'slabs' or 'stair' in (R[r][0], R[o][0]) else bars).append(num(*a, max(me[0], ot[0]), *b, max(me[1], ot[1]))); walls.append(num(*a, *b, min(*me, *ot) - .3, max(*me, *ot) + .9))
        if d < .02: continue
        tall = d > (.6 if 'stair' in (R[r][0], R[o][0]) else .35); face('wall' if tall else 'stair' if max(r, o) >= FIRST else 'kerb', b, a, ot[::-1], me[::-1])
        if tall and GREEN not in (r, o): walls.append(num(*a, *b, min(me) - .3, max(ot) + 1.1)); (bars if 'slabs' in (R[r][0], R[o][0]) and 'stair' not in (R[r][0], R[o][0]) else fence).append(num(*a, ot[0], *b, ot[1]))
        elif not tall:
            high = max(high, 0 if (r >= FIRST) != (o >= FIRST) else d)      # the side of a flight is no step to walk; its head and foot: near.check.mjs
            if d > .2: STEEP.append((d, (a + b) / 2))
        continue
    s, n = side(a, b)
    if s == 'house': walls.append(num(*a, *b, min(me) - 1, max(me) + 20)); continue
    if s in ('bica', 'city'):
        opened.append(num(*a, *b)); lid('kerb', a, b, n, me[0] - .03, me[1] - .03, .3); u = np.array([-n[1], n[0]])
        for q, z in zip((a, b), me):
            v = [w for k in (-.12, 0, .12) if (w := over(q + u * k, n)(s)) is not None]
            if v: worst.append((min(abs(z - w) for w in v), *q))
        continue
    if s == 'edge':      # the terrace's retaining wall, down into the simple city's ground
        z = [min([v for d in (.05, .5, 1.2, 2.) if (v := CITY(*(q + n * d))) is not None], default=e - 6) for q, e in zip((a, b), me)]; face('wall', a, b, me, [min(v, e) - .5 for v, e in zip(z, me)]); walls.append(num(*a, *b, min(me) - .3, max(me) + 1.3)); bars.append(num(*a, me[0], *b, me[1])); continue
    if s == 'museum' and min(g.distance(Point((a + b) / 2)) for g in GATES) < 1.35: walls.append(num(*a, *b, min(me) - 1, max(me) + 3)); continue
    h = 1. if s == 'museum' else 2.7; top = [me[0] + h, me[1] + h]; face('wall', b, a, top[::-1], [me[1] - .2, me[0] - .2]); lid('wall', a, b, n, *top); face('wall', a + n * .24, b + n * .24, top, [me[0] - 1, me[1] - 1]); walls.append(num(*a, *b, min(me) - 1, max(top) + 2))
    for q, c, d, z, e in ((a, a, a + n * .24, top[0], me[0]), (b, b + n * .24, b, top[1], me[1])): ends.setdefault(tuple(num(*q)), []).append((c, d, z, e))
    if s == 'museum': iron.append(num(*(a + n * .12), top[0], *(b + n * .12), top[1]))
for l in ends.values():      # a wall that ends in the open shows its end, not its hollow inside
    l.sort(key=lambda q: -q[2]); c, d, z, e = l[0]; foot = e - 1 if len(l) == 1 else l[1][2]
    if z - foot > .03: face('wall', c, d, [z, z], [foot, foot])      # also where the next piece is lower

# ---------- the garden of the museum and closed yards: ground nobody walks on, but the simple city has none inside our outline
whole = union([base, *HOMES.values(), plan.SHUT[0].difference(SOLID)]).buffer(.05, join_style='mitre').buffer(-.05, join_style='mitre'); whole = max(polys(whole), key=lambda q: q.area); outer = Polygon(whole.exterior); yards = [q.buffer(.02, join_style='mitre') for q in polys(outer.difference(union([base, *HOMES.values()])), .3)]; print('yards', [(round(q.area), *num(*q.centroid.coords[0])) for q in yards])
RIM = np.array([(x, y, sample(x, y) + KERB) for x, y in [q for r in (base.exterior, *base.interiors) for q in shapely.get_coordinates(shapely.segmentize(r, 1)) if min(y.distance(Point(q)) for y in yards) < 1]])      # their heights run between those of the streets round them: the laser smears the houses into them
for q in yards:
    r = shapely.segmentize(shapely.simplify(q, .05), 3); n0, sg, v = 0, [], []
    for ring in [r.exterior, *r.interiors]: c = np.array(ring.coords)[:-1]; sg += [(n0 + k, n0 + (k + 1) % len(c)) for k in range(len(c))]; v += c.tolist(); n0 += len(c)
    t = triangle.triangulate(dict(vertices=np.array(v), segments=np.array(sg)), 'pq20a12'); V, T = t['vertices'], t['triangles']; z = [float((lambda d: (d * RIM[:, 2]).sum() / d.sum())(1 / ((RIM[:, :2] - w) ** 2).sum(1).clip(.04) ** 1.5)) for w in V]
    for f in T:
        if r.buffer(.01).contains(Point(V[f].mean(0))): a, b, c = V[f]; f = f if np.cross(np.r_[b - a, 0], np.r_[c - a, 0])[2] > 0 else f[::-1]; out['grass' if q.area > 60 else 'calcada']['f'] += [corner('grass' if q.area > 60 else 'calcada', *V[i], z[i]) for i in f]

# ---------- files, picture, check
outline = [num(*q) for q in shapely.simplify(outer, .02).exterior.coords[:-1]]; (HERE / 'cache').mkdir(exist_ok=True); (HERE / 'cache/base.wkt').write_text(base.wkt)
posts = []; keep = union([q[1] for q in STEPS] + [green, *slabs.values(), *[g.buffer(1.7) for g in GATES]]).buffer(1.2); calm = Polygon([(-822, -231), (-822, -168), (-806, -168), (-800, -150), (-660, -90), (-660, -170), (-700, -190), (-770, -235)]); almada = union([g for n, _, g in S if 'Almada' in n or 'lane' in n]).buffer(1)
for q in polys(road.buffer(.42)):      # iron posts on the kerb (photos 16, 18, 56, 57)
    for l in [q.exterior, *q.interiors]:
        for d in np.arange(.5, l.length, 1.9):
            h = l.interpolate(d)
            if base.contains(h) and calm.contains(h) and SOLID.distance(h) > .95 and not keep.contains(h) and not almada.contains(h) and base.exterior.distance(h) > .5 and not any(math.hypot(h.x - o[0], h.y - o[1]) < 1.7 for o in posts): posts.append(num(h.x, h.y, street(h.x, h.y)))
rng = np.random.default_rng(3); bed = green.intersection(base).buffer(-.35); bx = bed.bounds; dots = rng.uniform(bx[:2], bx[2:], (9000, 2)); dots = dots[shapely.contains_xy(bed, dots[:, 0], dots[:, 1]) & (np.hypot(dots[:, 0] + 826, dots[:, 1] + 227.2) > 1.9)]; shrubs = []
for q in dots:
    if len(shrubs) < 900 and all(math.hypot(q[0] - o[0], q[1] - o[1]) > .55 for o in shrubs): shrubs.append(num(*q, street(*q)))
trees = [num(t['x'], t['y'], sample(t['x'], t['y']) if base.contains(Point(t['x'], t['y'])) else t['z'], t['height'], t['crown']) + [t.get('kind', '')] for t in PLAN['trees']]
(HERE / 'data/floor.json').write_text(json.dumps(dict(at=AT.tolist(), mesh=out, walls=walls, open=opened, fence=fence, iron=iron, rope=rope, bars=bars, rails=RAILS, posts=posts, shrubs=shrubs, gates=[num(g.x, g.y, sample(g.x, g.y) + KERB) for g in GATES], trees=trees), ensure_ascii=False, separators=(',', ':'))); (HERE / 'place.json').write_text(json.dumps(dict(name='Miradouro de Santa Catarina', add='addSantaCatarina', outline=outline), ensure_ascii=False))
worst.sort(reverse=True); print({k: len(o['f']) // 3 for k, o in out.items()}, 'walls', len(walls), 'open', len(opened), 'railing', len(fence), 'iron', len(iron), 'rope', len(rope), 'bars', len(bars), 'posts', len(posts), 'shrubs', len(shrubs), (HERE / 'data/floor.json').stat().st_size // 1000, 'kB'); print('highest step', round(high, 3), '| border:', len(worst), 'corners, over 5 cm:', sum(w[0] > .05 for w in worst), [num(*w) for w in worst[:10]])
from PIL import Image, ImageDraw
s = 9; x1, y1, x2, y2 = outer.bounds; im = Image.new('RGB', (int((x2 - x1 + 20) * s), int((y2 - y1 + 20) * s)), 'white'); d = ImageDraw.Draw(im); at = lambda q: ((q[0] - x1 + 10) * s, (y2 + 10 - q[1]) * s); COL = dict(sett='#889', calcada='#ddd3bd', cubes='#c9bfae', kerb='#666', slabs='#c5cad0', grass='#7fb356', stair='#e58b3c', wall='#a55'); d.polygon([at(q) for q in outline], fill='#edd', outline='#f0f')
for mat, o in out.items():
    v = np.array(o['v'], float).reshape(-1, 3) / 100
    for f in np.array(o['f']).reshape(-1, 3): d.polygon([at(v[i, :2] + AT) for i in f], fill=COL[mat])
for l, col, w in ((walls, '#c00', 1), (opened, '#00f', 4), (fence, '#80f', 4), (iron, '#080', 4), (rope, '#fb0', 3)):
    for q in l: e = (q[0], q[1], q[2], q[3]) if l in (walls, opened) else (q[0], q[1], q[3], q[4]); d.line([at(e[:2]), at(e[2:])], fill=col, width=w)
for f, r in list(zip(F, who))[::25]: r >= 0 and d.text(at(P[f].mean(0)), f'{height(r, *P[f].mean(0)):.1f}', fill='#006')
im.save(HERE / 'cache/ground.png'); print('worst per place', {n: (sum(w[0] > .05 for w in worst if l.distance(Point(w[1:])) < 1), round(max([w[0] for w in worst if l.distance(Point(w[1:])) < 1], default=0), 2)) for n, l in {**lines, **{k: LineString(v['line']) for k, v in PLAN['borders'].items() if k[:4] == 'bica'}}.items()}); print('BICA', [(round(w[0], 2), *num(*w[1:])) for w in worst if w[0] > .15][:14]); print('steps over .2', sorted((num(d, *q) for d, q in STEEP), reverse=True)[::3][:14]); assert (who[mine] >= 0).all() and high < .36 and not [w for w in worst if w[0] > .24 and LineString([(-747, -185), (-740, -192)]).distance(Point(w[1:])) > 3.5], 'steps, border or a floor without a region'; print('ok')
