# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground of Praça do Príncipe Real: kerbs, paths and beds from the map, heights from the laser, as triangles -> data/floor.json, place.json, cache/base.wkt, cache/ground.png
uv run -q --with numpy --with scipy --with "shapely>=2.1" --with triangle --with pillow python parts/principe_real/ground.py [--pictures]
--pictures draws data/slabs, sand and cover (.webp) anew; asphalt is Avenida's, stones, sett and plaster are São Roque's, lawn is Parque's (tex/lawn_b, lawn_n) (all drawn by code)
After the model of parts/sao_roque/ground.py: every region has its own height, and where two neighbours differ the edge between them becomes an upright face by itself. At the border every region runs into the simple city's own height."""
import json, pathlib, shutil, sys
import numpy as np, shapely, triangle
from scipy import ndimage as nd
from shapely import LineString, Polygon, Point
from shapely.ops import unary_union as union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; WAYS = json.loads((HERE / 'data/map.json').read_text()); W = {w['id']: w for w in WAYS['ways']}; P_ = {k: w['line'] for k, w in W.items()}
def pictures():
    from PIL import Image, ImageDraw
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(7); D = HERE / 'data'; save = lambda n, a, q=82: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(D / n, quality=q); smooth = lambda s, n=1024: (lambda g: g / g.std())(nd.gaussian_filter(rng.normal(size=(n, n)), s, mode='wrap'))
    for a, b in (('avenida/tex/asphalt', 'asphalt'), ('sao_roque/data/stones', 'stones'), ('sao_roque/data/sett', 'sett')): [shutil.copyfile(ROOT / f'parts/{a}_{k}.webp', D / f'{b}_{k}.webp') for k in 'cn']
    shutil.copyfile(ROOT / 'parts/sao_roque/data/wall_c.webp', D / 'wall_c.webp')
    n, m = 1024, 3.; k = 7; g = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + .5 + rng.uniform(-.38, .38, (k * k, 2))) / k * n; many = np.concatenate([g + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)])      # irregular slabs: cells round scattered points, 3 x 3 m
    y, x = np.mgrid[:n, :n]; w = 9.; q = np.stack([x + w * smooth(22), y + w * smooth(22)], -1); d, i = cKDTree(many).query(q, k=2); a, b = many[i[..., 0]], many[i[..., 1]]; edge = np.abs(((q - (a + b) / 2) * (b - a)).sum(-1)) / np.linalg.norm(b - a, axis=-1); i = i[..., 0] % (k * k)      # pixels to the joint
    up = np.clip((edge - 3) / 7, 0, 1); up = up * up * (3 - 2 * up); tone = rng.uniform(.80, 1.12, k * k)[i]; warm = rng.uniform(-.02, .03, k * k)[i]; body = 150 * tone * (1 + .05 * smooth(1.2) + .05 * smooth(6) + .06 * smooth(40)); joint = 84 * (1 + .12 * smooth(1.5)); c = np.stack([body * (1 + warm), body, body * (.985 - warm)], -1) * up[..., None] + np.stack([joint, joint * .95, joint * .86], -1) * (1 - up[..., None]); h = up * (1 + .10 * smooth(9)) + .03 * smooth(2); gy, gx = np.gradient(h * 3.2, axis=(0, 1)); save('slabs_c.webp', c * (1 - .16 * np.clip(gx + gy, -1, 1))[..., None]); v = np.stack([-gx, gy, np.ones_like(h)], -1); save('slabs_n.webp', (v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5) * 255)
    f = 1 + .045 * smooth(.8) + .03 * smooth(4) + .05 * smooth(30) + .06 * smooth(110); c = np.stack([196 * f, 181 * f, 154 * f], -1); im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)      # compacted sand with grit and a few dry leaves, 4 x 4 m
    for _ in range(5200): px, py, e, t = *rng.uniform(0, n, 2), rng.uniform(.5, 1.7), rng.uniform(.55, 1.2); d.ellipse((px - e, py - e, px + e, py + e), fill=tuple(int(min(255, v * t)) for v in (176, 166, 148)))
    for _ in range(130): px, py = rng.uniform(8, n - 8, 2); u = rng.uniform(0, 6.3); e = rng.uniform(4, 8); d.polygon([(px + e * np.cos(u), py + e * np.sin(u)), (px + e * .4 * np.cos(u + 1.6), py + e * .4 * np.sin(u + 1.6)), (px - e * np.cos(u), py - e * np.sin(u)), (px + e * .4 * np.cos(u - 1.6), py + e * .4 * np.sin(u - 1.6))], fill=[(134, 98, 58), (150, 118, 72), (112, 84, 54)][rng.integers(3)])
    im.save(D / 'sand_c.webp', quality=80)
    im = Image.new('RGB', (n, n), (44, 38, 27)); d = ImageDraw.Draw(im); layers = 26000; bare = smooth(70)      # ground cover: small leaves over dark earth, lighter towards the top, 2.5 x 2.5 m
    for j in range(layers):
        px, py = rng.uniform(0, n, 2)
        if rng.random() < np.clip(bare[int(py), int(px)] * .5 - .3, 0, .8): continue
        u, e, t = rng.uniform(0, 6.3), rng.uniform(5, 11), .45 + .65 * j / layers + rng.uniform(-.14, .14); col = tuple(int(np.clip(v * t, 0, 255)) for v in [(78, 102, 48), (92, 112, 50), (66, 92, 50), (108, 116, 60)][rng.integers(4)])
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -12 < px + ox < n + 12 and -12 < py + oy < n + 12: X, Y = px + ox, py + oy; d.polygon([(X + e * np.cos(u), Y + e * np.sin(u)), (X + e * .42 * np.cos(u + 1.5), Y + e * .42 * np.sin(u + 1.5)), (X - e * np.cos(u), Y - e * np.sin(u)), (X + e * .42 * np.cos(u - 1.5), Y + e * .42 * np.sin(u - 1.5))], fill=col)
    im.save(D / 'cover_c.webp', quality=78); print({p.name: p.stat().st_size // 1000 for p in D.glob('*.webp')}, 'kB')
if '--pictures' in sys.argv: pictures()
AT = np.array([-680., 510.]); KERB, EDGE, BED, FADE = .10, .09, .09, 5.      # floor.json counts in centimetres from AT; a bed's stone edge and its earth above the path; metres from the border over which our heights run into the city's
CEDAR, FIG, MONUMENT, POND = Point(-661.6, 499.1), Point(-690.7, 549.1), Point(-644, 487.6), Polygon(P_[494505293])
# ---------- what is ours: cut by hand, 6 to 9 m into each side street, Rua Dom Pedro V to (-555, 440); through a house the line may run anywhere, HOUSES are replaced whole
G = Polygon([(-555.2, 440.4), (-564.7, 427.8), (-575.6, 435.7), (-576.3, 436.1), (-577.3, 435.9), (-578, 435.4), (-578.4, 434.6), (-588.3, 438.6), (-597, 446), (-606, 452), (-612, 453), (-630, 453), (-650, 452), (-652.5, 437), (-655.6, 434.5), (-668, 442), (-670, 427), (-677, 424), (-681.5, 434), (-698, 424), (-711, 417), (-713.1, 420.1), (-716.8, 418.05), (-725.3, 428.7), (-727, 436), (-737.1, 444.9), (-743.7, 453), (-745, 460), (-757, 478), (-763.8, 491.8), (-768.4, 497.4), (-774, 500), (-778.4, 509.6), (-770.5, 516), (-751.6, 543.7), (-750.5, 546.5), (-751.6, 549.3), (-759.8, 557.5), (-745.5, 571.6), (-746.4, 573.4), (-742.2, 577.2), (-740.6, 576), (-721.7, 594.7), (-718, 603), (-722.5, 612.9), (-728.5, 619.03), (-721.6, 625.5), (-710.2, 634.2), (-700, 627), (-660, 580), (-653, 573), (-637, 570), (-630.9, 560.5), (-624.7, 553.9), (-618, 550), (-608, 528), (-600, 512), (-590, 500), (-582.6, 495.9), (-579, 490.3), (-580, 480), (-582, 467), (-578.6, 463), (-562, 449)])
HOUSES = [96494611, 96494525, 96494508, 96494629, 96753816, 96753813, 96753849, 96494536, 96494528, 1227214578, 1227214579, 96494635, 96494656, 96494555, 96494548, 96494500, 96494552, 96494606, 96494504, 96494597, 96494618, 96494535, 97482309, 97482176, 97482260, 96494505]
SHUT = [LineString([(-763.8, 491.8), (-768.4, 497.4)]), LineString([(-778.4, 509.6), (-770.5, 516), (-751.6, 543.7), (-750.5, 546.5), (-751.6, 549.3), (-759.8, 557.5), (-745.5, 571.6), (-746.1, 572.9)]), LineString([(-741.6, 576.9), (-740.6, 576), (-721.7, 594.7)])]      # garden wall between two palaces and the retaining wall of the west terrace: railing, nobody walks out
shut = shapely.MultiLineString(SHUT)
SMALL = {565877633, 565877640, 1409362031, 1412917820}      # kiosks, monument, a wall: not houses
def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .02]
SOLID = union([Polygon(w['line']).buffer(.05, join_style='mitre') for k, w in W.items() if 'building' in w['tags'] and k not in SMALL and len(w['line']) > 3 and w['tags'].get('layer', '0')[0] != '-']).buffer(-.05, join_style='mitre').simplify(.03); SOLID = union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 6]) for q in polys(SOLID)])      # light wells stay closed
PASSAGE = Polygon([(-581.5, 465.05), (-580.45, 463.3), (-576.47, 469.1), (-578.13, 470.2)])      # Arco do Evaristo: an open arch through the blue corner house (photo 116), 2 m wide; walls, arches and ceiling: near.js
SOLID = SOLID.difference(PASSAGE.buffer(.02, join_style='mitre')); G = union([G, PASSAGE])
# ---------- the simple city's ground
m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'].astype(float), m['K']; NAME = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; b = G.buffer(9).bounds; c = X[:, :, :2].mean(1); q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); X, K = X[q], K[q]; up = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2] > 1e-4; X, K = X[up], K[up]
TREE = shapely.STRtree(shapely.polygons(X[:, :, :2])); FLOOR = np.array([NAME[k] not in ('block', 'stone') for k in K])
def city(x, y):
    z = [float(np.linalg.solve(np.vstack([T[:, :2].T, np.ones(3)]), [x, y, 1]) @ T[:, 2]) for T in X[[i for i in TREE.query(Point(x, y), 'intersects') if FLOOR[i]]]]; return max(z) if z else None
# ---------- kerbs: closed rings of the map; open lines are closed behind the houses
line = lambda k, *more: Polygon([*P_[k], *more]).buffer(0); garden = line(1306039354); isles = [line(k) for k in (1274883162, 1306039351, 1306039352)]
blocks = union([line(1306039350), line(1286077740), line(1286077741), garden, line(1306043122), *isles, line(1274712323, (-600, 600), (-700, 720)), Polygon([*P_[1274883168], *P_[1274883160][1:], (-560, 520)]).buffer(0), Polygon([*P_[1274883167], *P_[1274883166][:10], (-470, 430), (-560, 480), (-577.9, 490.8)]).buffer(0), line(1306039349, (-600, 360)), line(1274712309), Polygon(P_[96494628]).buffer(1.6)])
base = max(polys(G.difference(SOLID)), key=lambda p: p.area); base = base.difference(POND); road = base.difference(blocks); walk = base.intersection(blocks); slow = Polygon([(-790, 400), (-640, 400), (-622, 478), (-655, 466), (-705, 446), (-756, 506), (-712, 582), (-705, 592), (-760, 600)])      # west and south roads: setts along the kerbs
# ---------- the garden: paths where the map has them, beds in between
RESERVOIR = {803506867, 803506868, 803506869, 803653051}      # the closed way down under the basin: it left a patch of sand that led nowhere
park = Polygon(P_[160122832]).buffer(0).intersection(garden).difference(POND); foot = [k for k, w in W.items() if w['tags'].get('highway') in ('footway', 'path', 'pedestrian') and w['tags'].get('footway') not in ('sidewalk', 'crossing') and len(w['line']) > 1 and k not in RESERVOIR and LineString(w['line']).intersection(park).length > 1.5]
paths = union([LineString(P_[k]).buffer(1.5, quad_segs=3) for k in foot]).intersection(park).simplify(.05); play = Polygon(P_[565877651]).buffer(0); slab = union([CEDAR.buffer(14, quad_segs=9), MONUMENT.buffer(6.5, quad_segs=6)]).intersection(park); rim = POND.buffer(1.6).difference(POND)
bed = park.difference(union([paths, play, slab, rim])).buffer(-.5, quad_segs=2).buffer(.5, quad_segs=2).simplify(.07); bed = union([p for p in polys(bed) if p.area > 6]); terrace = union([line(1306043122), line(1286077741)]).intersection(base)
pits = union([Point(p['at']).buffer(.75) for p in WAYS['points'] if p['tags'].get('natural') == 'tree' and terrace.contains(Point(p['at']))]).intersection(terrace)
# ---------- regions, the later ones win: (label, material, lift, shape)
R = [('road', 'asphalt', 0, road), ('sett', 'sett', 0, road.intersection(blocks.buffer(.9)).intersection(slow)), ('pave', 'calcada', KERB, walk), ('kerb', 'kerb', KERB, road.buffer(.28).difference(road).intersection(walk)), ('sand', 'sand', KERB, park), ('slab', 'slabs', KERB, slab), ('edge', 'edge', KERB + EDGE, bed), ('bed', 'grass', KERB + BED, bed.buffer(-.11, join_style='mitre')), ('pit', 'soil', KERB - .02, union([pits, CEDAR.buffer(3.3)]))]
# ---------- heights
L = np.load(HERE / 'data/scan.npz'); x0, _, y0, _ = L['box']; Z, S = L['ground'].astype(float), L['surface'].astype(float); gx, gy = np.meshgrid(x0 + np.arange(Z.shape[1]), y0 + np.arange(Z.shape[0]))
def field(shape, back, sigma):      # the laser smoothed inside one shape only, so that walls stay sharp
    w = (shapely.contains_xy(shape.buffer(-back), gx, gy) & np.isfinite(Z)).astype(float); near, wide = [nd.gaussian_filter(np.nan_to_num(Z) * w, s) / np.maximum(nd.gaussian_filter(w, s), 1e-12) for s in (sigma, 9)]; k = np.clip(nd.gaussian_filter(w, sigma) * 20, 0, 1); return near * k + wide * (1 - k)
H = field(union([base, POND]).difference(shut.buffer(4)), .6, 1.8) - .04; sample = lambda x, y, f=H: float(nd.map_coordinates(f, [[y - y0], [x - x0]], order=1, mode='nearest')[0])      # .04: half a kerb, the laser sees road and pavement as one
border = [np.array(s.coords) for s in polys(base)[0].exterior.difference(SOLID.buffer(.06)).geoms if s.length > .3]; Q = []
for s in border:
    for d in np.arange(0, LineString(s).length + .1, .2):
        p = np.array(LineString(s).interpolate(d).coords[0]); u = LineString(s); a, e = np.array(u.interpolate(max(d - .05, 0)).coords[0]), np.array(u.interpolate(d + .05).coords[0]); n = np.array([a[1] - e[1], e[0] - a[0]]) / max(np.hypot(*(e - a)), 1e-9); z = next((v for o in (.02, -.02, .15, -.15) if (v := city(*(p + n * o))) is not None), None)
        if z is not None and shut.distance(Point(p)) > .3 and abs(z - sample(*p) - KERB / 2) < .8: Q.append((*p, z))
Q = np.array(Q); near = lambda x, y: (lambda d: (d.min(), Q[d.argmin()]))(np.hypot(Q[:, 0] - x, Q[:, 1] - y)); cache = {}
edge_ = walk.boundary
def height(r, x, y):
    k = (round(x, 3), round(y, 3), R[r][2] > 0)
    if k not in cache:
        d, q = near(x, y)
        if d < .11 and edge_.distance(Point(x, y)) < .02: c = Q[np.hypot(Q[:, 0] - x, Q[:, 1] - y) < d + .1]; q = c[c[:, 2].argmax() if R[r][2] > 0 else c[:, 2].argmin()] if np.ptp(c[:, 2]) > .07 else q      # where our own kerb meets one of the city: the road takes the low side, the pavement the high one
        cache[k] = sample(x, y), max(0, 1 - max(0, d - .11) / FADE), q[2] - sample(q[0], q[1])
    z, w, gap = cache[k]; return z + R[r][2] + w * (gap - R[r][2])
# ---------- triangles: every region's edge is an edge of the net
ways = [LineString(r) for *_, s in R for p in polys(s.intersection(base)) for r in [p.exterior.coords, *[h.coords for h in p.interiors]]] + [shapely.segmentize(LineString(s), .5) for s in border]; grid = shapely.unary_union([shapely.set_precision(w, .01) for w in ways]); grid = shapely.segmentize(shapely.unary_union(shapely.set_precision(grid, .01)), 4)
pts, segs = {}, set()
for g in getattr(grid, 'geoms', [grid]):
    i = [pts.setdefault((round(x, 2), round(y, 2)), len(pts)) for x, y in g.coords]; segs |= {(min(a, b), max(a, b)) for a, b in zip(i, i[1:]) if a != b}
bx = base.bounds; inner = [(float(x), float(y)) for x in np.arange(bx[0], bx[2], 4) for y in np.arange(bx[1], bx[3], 4)]; inner = [p for p in inner if base.contains(Point(p)) and grid.distance(Point(p)) > .9]
t = triangle.triangulate(dict(vertices=np.array(list(pts) + inner), segments=np.array(sorted(segs))), 'p'); P, F = t['vertices'], t['triangles']; e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; F = np.where((e1[:, 0] * e2[:, 1] > e1[:, 1] * e2[:, 0])[:, None], F, F[:, ::-1]); mid = P[F].mean(1)
who = np.full(len(F), -1); mine = shapely.contains_xy(base.buffer(.004), mid[:, 0], mid[:, 1])
for i, (*_, s) in enumerate(R): who[shapely.contains_xy(s.buffer(.004), mid[:, 0], mid[:, 1]) & mine] = i
assert not (mine & (who < 0) & (np.abs(np.cross(np.c_[e1, e1[:, 0] * 0], np.c_[e2, e2[:, 0] * 0])[:, 2]) > .02)).any(), 'floor without a region'
out, seen = {}, {}
def corner(mat, x, y, z):
    o = out.setdefault(mat, dict(v=[], f=[])); key = (mat, round(x, 2), round(y, 2), round(z, 3))
    if key not in seen: seen[key] = len(o['v']) // 3; o['v'] += [round((x - AT[0]) * 100), round((y - AT[1]) * 100), round(z * 100, 1)]
    return seen[key]
sides, walls, opened, fence = {}, [], [], []; num = lambda *v: [round(float(x), 2) for x in v]
for f, r in zip(F, who):
    if r < 0: continue
    k = [corner(R[r][1], *P[i], height(r, *P[i])) for i in f]; out[R[r][1]]['f'] += k
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): sides[a, b] = r
def face(mat, a, b, top, foot):      # upright face, seen with a on the left
    q = [corner(mat, *a, foot[0]), corner(mat, *b, foot[1]), corner(mat, *b, top[1]), corner(mat, *a, top[0])]; out[mat]['f'] += [q[0], q[1], q[2], q[0], q[2], q[3]]
worst, step = [], 0
for (i, j), r in sides.items():
    o = sides.get((j, i), -1); a, b = P[i], P[j]; me = [height(r, *a), height(r, *b)]
    if o >= 0:
        ot = [height(o, *a), height(o, *b)]; d = max(ot[0] - me[0], ot[1] - me[1]); step = max(step, d)
        if d > .035: face('edge' if 'edge' in (R[r][1], R[o][1]) else 'kerb', b, a, ot[::-1], me[::-1])
        continue
    n = np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a)); h = (a + b) / 2
    if POND.buffer(.1).contains(Point(h)): walls.append(num(*a, *b, min(me) - 1, max(me) + 1.2)); continue
    if SOLID.buffer(.25).contains(Point(h + n * .3)): walls.append(num(*a, *b, min(me) - 1, max(me) + 20)); continue
    z = [next((v for s in (.02, .15, .4, .8) if (v := city(*(p + n * s))) is not None), None) for p in (a, b)]; none = None in z; z = [m0 if v is None else v for v, m0 in zip(z, me)]; d = max(me[0] - z[0], me[1] - z[1])
    deep = 6 if none and shut.distance(Point(h)) < .1 else .4      # the city has no ground beside the terrace: its wall goes far down, else the sky shows under it from the street below
    if d > .35 or shut.distance(Point(h)) < .1: face('wall', a, b, me, [min(z[0], me[0]) - deep, min(z[1], me[1]) - deep]); walls.append(num(*a, *b, min(me) - .3, max(me) + 1.1)); fence.append(num(*a, me[0], *b, me[1]))
    elif min(me[0] - z[0], me[1] - z[1]) < -.35: walls.append(num(*a, *b, min(me) - 1, max(z) + .2))
    else: opened.append(num(*a, *b)); u = np.array([-n[1], n[0]]); worst += [(min(abs(m0 - v) for v in (city(*(p + n * .02 + u * o)) for o in (-.12, 0, .12)) if v is not None), *p) for m0, p in zip(me, (a, b)) if any(city(*(p + n * .02 + u * o)) is not None for o in (-.12, 0, .12))]      # on a kerb of the city both its heights count
# ---------- rails and paint lie 1.2 cm on the road
def strip(mat, p, q, half, lift=.012):
    p, q = np.array(p), np.array(q); n = np.array([p[1] - q[1], q[0] - p[0]]) / max(np.hypot(*(q - p)), 1e-6) * half; i = [corner(mat, *c, height(0, *c) + lift) for c in (p - n, q - n, q + n, p + n)]; out[mat]['f'] += [i[0], i[1], i[2], i[0], i[2], i[3]]
rails = []
for w in WAYS['ways']:
    if w['tags'].get('railway') != 'tram': continue
    for l in getattr(LineString(w['line']).intersection(road), 'geoms', [LineString(w['line']).intersection(road)]):
        if l.is_empty or l.geom_type != 'LineString' or l.length < .5: continue
        for off in (-.45, .45):
            c = np.array(shapely.segmentize(l, 3).parallel_offset(off, join_style='mitre').coords)
            for a, b in zip(c, c[1:]): strip('rail', a, b, .035)
roads = [LineString(w['line']) for w in WAYS['ways'] if w['tags'].get('highway') in ('residential', 'tertiary', 'secondary', 'unclassified', 'living_street', 'primary')]; zebras, done = [], []
for p in WAYS['points']:
    if p['tags'].get('highway') != 'crossing' or not road.contains(Point(p['at'])): continue
    c = np.array(p['at']); l = min(roads, key=lambda r: r.distance(Point(c))); s = l.project(Point(c)); a, b = [np.array(l.interpolate(s + d).coords[0]) for d in (-1.5, 1.5)]; u = (b - a) / np.hypot(*(b - a)); v = np.array([-u[1], u[0]])
    if any(np.hypot(*(c - z)) < 5 and abs(np.dot(c - z, u)) < 3 for z in zebras): continue
    zebras.append(c); reach = LineString([c - v * 11, c + v * 11]).intersection(road.buffer(-.25)); reach = min(getattr(reach, 'geoms', [reach]), key=lambda g: g.distance(Point(c))); s0, s1 = sorted(np.dot(np.array(q) - c, v) for q in reach.coords[::len(reach.coords) - 1])
    for d in np.arange(s0 + .25, s1 - .2, 1.):
        bar = LineString([c + v * d - u * 1.8, c + v * d + u * 1.8]).buffer(.26)
        if any(bar.distance(o) < .3 for q, o in done if q is not c): continue      # two crossings meet at a corner
        done.append((c, bar)); [strip('paint', c + v * d + u * k, c + v * d + u * (k + 1.2), .25, .009) for k in (-1.8, -.6, .6) if road.contains(LineString([c + v * d + u * k, c + v * d + u * (k + 1.2)]).buffer(.26))]
# ---------- trees: tops of the crowns in the laser; every trunk stands in a bed or in a pit of the terrace
high = nd.gaussian_filter(np.nan_to_num(S - Z), 1.); green = union([garden, terrace.difference(SOLID.buffer(2))]); top = (nd.maximum_filter(high, 7) == high) & (high > 4) & shapely.contains_xy(green, gx, gy); trees = []
free = union([bed.buffer(-.5), pits]); known = [p for p in WAYS['points'] if p['tags'].get('natural') == 'tree']
for k in known:
    p = Point(k['at']); q = shapely.ops.nearest_points(free, p)[0]; h = float(high[(np.hypot(gx - p.x, gy - p.y) < 3)].max()); t = k['tags']
    if green.contains(p) and q.distance(p) < 3 and p.distance(CEDAR) > 6 and p.distance(FIG) > 4 and h > 2: trees.append([*num(q.x, q.y, sample(q.x, q.y) + KERB, h), t.get('genus') or t.get('species') or t.get('leaf_cycle') or ''])
for j, i in sorted(zip(*np.nonzero(top)), key=lambda q: -high[q]):
    p = Point(float(gx[j, i]), float(gy[j, i]))
    if p.distance(CEDAR) < 14.5 or p.distance(FIG) < 8: continue
    q = shapely.ops.nearest_points(free, p)[0]
    if q.distance(p) > 5 or any(np.hypot(q.x - t[0], q.y - t[1]) < 4.5 for t in trees): continue
    trees.append([*num(q.x, q.y, sample(q.x, q.y) + KERB, high[j, i]), ''])
# dark posts on the kerb of the small island and round the corner of Rua do Século (photos 99, 116), .45 m inside the stone
posts = []; clear = union([Point(*z).buffer(3.6) for z in zebras] + [LineString(w['line']).buffer(1.2) for w in WAYS['ways'] if w['tags'].get('footway') == 'crossing'])
for ring in (isles[0], line(1306039349, (-600, 360))):
    l = ring.buffer(-.45).exterior
    for d in np.arange(0, l.length, 1.9):
        p = l.interpolate(d)
        if walk.contains(p) and road.distance(p) < .6 and SOLID.distance(p) > 1 and not clear.contains(p) and near(p.x, p.y)[0] > 1: posts.append(num(p.x, p.y, sample(p.x, p.y) + KERB))
ours = union([G, *[Polygon(P_[k]).buffer(.02) for k in HOUSES]]).buffer(.05, join_style='mitre').buffer(-.05, join_style='mitre'); ours = max(polys(ours), key=lambda p: p.area); outline = [num(*p) for p in shapely.simplify(ours, .02).exterior.coords[:-1]]
beds = [num(*p) for p in ((float(x + .5 * np.sin(7 * x + y)), float(y + .5 * np.sin(5 * y + 3 * x))) for x in np.arange(-756, -612, 1.3) for y in np.arange(444, 596, 1.3)) if bed.buffer(-.45).contains(Point(p))]
lost = polys(Polygon(outline).difference(union([base, POND, SOLID, *[Polygon(P_[k]) for k in HOUSES]]).buffer(.12))); print('ground of nobody:', [(round(p.area, 1), *num(*p.centroid.coords[0])) for p in lost]); assert sum(p.area for p in lost) < .5, 'holes inside our outline'
(HERE / 'cache/base.wkt').write_text(base.wkt); level = lambda p: round(sample(*p) + KERB, 2)
(HERE / 'data/floor.json').write_text(json.dumps(dict(at=AT.tolist(), mesh=out, walls=walls, open=opened, fence=fence, trees=trees, posts=posts, shrubs=[[*p, round(sample(*p) + KERB + BED, 2)] for p in beds], pond=[num(*p) for p in POND.exterior.coords[:-1]], level=dict(pond=level((-690, 503)), cedar=level((CEDAR.x, CEDAR.y)), fig=level((FIG.x, FIG.y)), kiosks=[level((-619, 487)), level((-702, 588))], monument=level((-644, 487.6)))), separators=(',', ':')))
# how far the next path is from every point of the beds, for the worn grass at their edge (near.js): one pixel .3 m, white = 2.4 m or more
from PIL import Image
wx0, wy0, wn = -760., 440., 512; X_, Y_ = np.meshgrid(wx0 + (np.arange(wn) + .5) * .3, wy0 + (np.arange(wn) + .5) * .3); far = nd.distance_transform_edt(shapely.contains_xy(bed, X_, Y_)) * .3; Image.fromarray(np.uint8(np.clip(far / 2.4, 0, 1) * 255)[::-1]).save(HERE / 'data/worn.webp', lossless=True)
(HERE / 'place.json').write_text(json.dumps(dict(name='Praça do Príncipe Real', add='addPrincipeReal', outline=outline), ensure_ascii=False))
worst.sort(reverse=True); print({k: len(o['f']) // 3 for k, o in out.items()}, 'walls', len(walls), 'open', len(opened), 'railing', len(fence), 'trees', len(trees), 'zebras', len(zebras), 'posts', len(posts), 'shrubs', len(beds), (HERE / 'data/floor.json').stat().st_size // 1000, 'kB')
print('highest step', round(step, 3), '| border against the city:', len(worst), 'corners, over 5 cm:', sum(w[0] > .05 for w in worst), [num(*w) for w in worst[:8]]); print('garden: beds', round(bed.area), 'paths', round(paths.area), 'm2; tree heights', sorted(t[3] for t in trees)[::-4], [t[4] for t in trees if t[4]])
# ---------- picture
from PIL import Image, ImageDraw
s = 8; x1, y1, x2, y2 = G.bounds; im = Image.new('RGB', (int((x2 - x1 + 20) * s), int((y2 - y1 + 20) * s)), 'white'); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - x1 + 10) * s, (y2 + 10 - p[1]) * s); C = dict(asphalt='#777', sett='#998', calcada='#ddd3bd', kerb='#aaa', sand='#e2c890', slabs='#b9b9b4', edge='#fff', grass='#7fb356', soil='#754', paint='#fff', rail='#222', wall='#a55')
d.polygon([at(p) for p in outline], fill='#edd', outline='#f0f')
for mat, o in out.items():
    v = np.array(o['v'], float).reshape(-1, 3) / 100
    for f in np.array(o['f']).reshape(-1, 3): d.polygon([at(v[i, :2] + AT) for i in f], fill=C[mat])
for ax, ay, bx_, by, *_ in walls: d.line([at((ax, ay)), at((bx_, by))], fill='#c00', width=2)
for ax, ay, bx_, by in opened: d.line([at((ax, ay)), at((bx_, by))], fill='#00f', width=4)
for x, y, z, h, _ in trees: u, v = at((x, y)); d.ellipse((u - 6, v - 6, u + 6, v + 6), outline='#060', width=2); d.text((u + 7, v), f'{h:.0f}', fill='#040')
for x, y, z in posts: u, v = at((x, y)); d.ellipse((u - 2, v - 2, u + 2, v + 2), fill='#000')
for f, r in list(zip(F, who))[::60]: r >= 0 and d.text(at(P[f].mean(0)), f'{height(r, *P[f].mean(0)):.1f}', fill='#006')
im.save(HERE / 'cache/ground.png')
assert step < .125 and not any(w[0] > .05 for w in worst), 'steps or border'
