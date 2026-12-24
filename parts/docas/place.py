# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline of the docks for the walk (/city/) into place.json, from hide.json and map.json, and apron.json. The page hides the simple ground by whole triangles, by their middles (lesson of parts/cais_do_sodre/plan.py), so the
outline is widened to whole triangles, and what they lose outside our own floor comes back as apron.json: the same triangles, cut at our edge. Run it again after every rebuild of the simple city (far/).
uv run -q --with numpy --with scipy --with shapely --with rasterio --with pyproj python parts/docas/place.py"""
import json, math, pathlib, sys
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1]/'tools'), str(HERE.parent/'cais_do_sodre')]
from height import height
from shapely.geometry import Polygon
T = math.radians(5.7248); xy = lambda o, u: (-3778.63 + u*math.cos(T) + o*math.sin(T), -436.114 + u*math.sin(T) - o*math.cos(T))
M = json.load(open(HERE/'map.json')); strip = Polygon(json.load(open(HERE/'hide.json'))['areas'][0]['outline']); q = np.array(M['quay']); i0, i1 = (next(i for i, p in enumerate(q) if abs(p[0] - x) < .3 and p[1] < -560) for x in (-3535.9, -3789.5))
# houses and promenade: the back slants behind the glass gables, there the ground of the city goes on
row = Polygon([xy(*p) for p in ((8.6, 20.6), (8.6, -6), (-.2, -6), (-.2, 1.3), (-14.6, 1.3), (-14.6, 221), (-12.6, 227.6), (-6.6, 248.5), (-.2, 248.6), (-.2, 262), (11, 262))])
W = json.load(open(HERE/'walk.json')); floor = [(Polygon([f[i:i + 2] for i in range(0, 12, 3)]), f) for f in W['floors']]
land = [g.buffer(0) for g, f in floor if min(f[2::3]) > -7.6]        # all our paving: where the edge lay inside it, the city's ground flickered through the bricks (mole)
out = shapely.union_all([strip, row, Polygon(q[i0:i1 + 1]).buffer(.5), *land]).buffer(.2).buffer(-.2); out = Polygon(out.exterior).simplify(.05)
# what we really cover: `row` reaches past the end of the paving, and cutting the city's ground there left a strip of nothing at both ends
houses = Polygon([xy(*p) for p in ((.3, 1.3), (-14.6, 1.3), (-14.6, 221), (-12.6, 227.6), (-6.6, 248.5), (.3, 248.6))]); cover = shapely.union_all([strip, houses, Polygon(q[i0:i1 + 1]).buffer(.5), *land]).buffer(.2).buffer(-.2); cover = Polygon(cover.exterior)
def z(p):
    best = None
    for g, f in floor:
        if g.distance(p) < .02: a, b, c = (np.array(f[i:i + 3]) for i in (0, 3, 6)); n = np.cross(b - a, c - a); h = a[2] - (n[0]*(p.x - a[0]) + n[1]*(p.y - a[1]))/n[2]; best = h if best is None else max(best, h)
    return best
edge = []
for s in np.arange(0, out.exterior.length, 1.5):                 # every 1.5 m along the edge: our floor just inside, the laser 1.5 m outside
    a, b = (np.array(out.exterior.interpolate(s + d).coords[0]) for d in (0, .05)); n = np.array(((b - a)[1], -(b - a)[0])); n /= np.linalg.norm(n); n *= -1 if out.contains(shapely.Point(a + n*.3)) else 1; edge.append((s, *(a + n*1.5), z(shapely.Point(a - n*.35))))
G = height(np.array([e[1] for e in edge]), np.array([e[2] for e in edge]))[0]; bad = [(round(s), None if h is None else round(h - float(g), 2)) for (s, _, _, h), g in zip(edge, G) if g > -8.5]
known = np.array([d for _, d in bad if d is not None]); print('edge', round(out.exterior.length), 'm, on land', len(bad), 'points, with our floor', len(known), 'step to the laser: middle', np.median(known).round(2), 'worst', known.min(), known.max(), '| over 0.3 m at', [b for b in bad if b[1] is not None and abs(b[1]) > .3])
# whole triangles of the simple city
import tiles
from shapely.ops import unary_union
def across(b):
    """Fourth number of every corner, in the order of tiles.read(): where the rails lie."""
    W_ = []
    for i, x, y, *_ in tiles.INDEX['tiles']:
        if x > b[2] or x + tiles.S < b[0] or y > b[3] or y + tiles.S < b[1]: continue
        raw, h, o = tiles._open(tiles.FAR/f'tiles/{i}.tile'); n = h['n']; W_.append(np.frombuffer(raw, np.uint16, 4*n, o).reshape(-1, 4)[:, 3][np.frombuffer(raw, np.uint32 if n > 65535 else np.uint16, offset=o + 12*n)].reshape(-1, 3)/65535)
    return np.concatenate(W_)
area = out.buffer(90).bounds; X, KIND, M, _ = tiles.read(area); SIDE = across(area); assert len(SIDE) == len(X); P = shapely.make_valid(shapely.polygons(X[:, :, :2])); m = X[:, :, :2].mean(1); flat = shapely.area(P) > 1e-3; S = flat & (shapely.contains_xy(out, *m.T) | (shapely.area(shapely.intersection(P, out.buffer(4))) > .5))
R = unary_union([out, unary_union(P[S]).buffer(.02, join_style='mitre')]).buffer(-.02, join_style='mitre'); R = Polygon(max(getattr(R, 'geoms', [R]), key=lambda g: g.area).exterior)
ours = {f'w{i}' for i in range(765305458, 765305481)}; mids = {w.lstrip('w'): v for w, v in M.items()}; stay = [(w, q) for w, v in mids.items() if 'w' + w not in ours for q in v if R.contains(shapely.Point(q))]; print('simple houses of others inside', stay, '| ours not hidden', [w for w in ours if w[1:] in mids and not all(R.contains(shapely.Point(q)) for q in mids[w[1:]])], 'found', sum(w[1:] in mids for w in ours))
hid = flat & shapely.contains_xy(R, *m.T); hole = unary_union(P[hid]).difference(R).area; twice = shapely.area(shapely.intersection(P[flat & ~hid], R)).sum(); print('border: ground missing outside', round(hole, 1), 'm2, twice inside', round(twice, 1), 'm2'); assert hole < 5 and twice < 50
def above(faces):
    """Highest surface of these [outline, corners] at a point."""
    tree = shapely.STRtree([g for g, _ in faces])
    def level(p):
        best = None
        for i in tree.query(p.buffer(.02), 'intersects'):
            t = faces[i][1]; n = np.cross(t[1] - t[0], t[2] - t[0])
            if abs(n[2]) > 1e-4: h = t[0][2] - (n[0]*(p.x - t[0][0]) + n[1]*(p.y - t[0][1]))/n[2]; best = h if best is None else max(best, h)
        return best
    return level
# the simple ground is up to a metre off the laser: it bends, from its own height at the far end of the hidden triangles to ours along the paving
ring = shapely.segmentize(cover.exterior, .8); C = np.array(ring.coords); C = C if ring.is_ccw else C[::-1]; level = above([(shapely.Polygon(t[:, :2]), t) for t in X[flat]]); mids_ = (C[1:] + C[:-1])/2; N = (C[1:] - C[:-1])[:, ::-1]*(1, -1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
hs = [(z(shapely.Point(p - n*.06)), level(shapely.Point(p + n*.06))) for p, n in zip(mids_, N)]; lift = np.array([0. if None in h else h[0] - h[1] for h in hs])
from scipy.spatial import cKDTree
near_ = cKDTree(mids_); border = shapely.boundary(unary_union(P[hid]).buffer(.01))
def bend(p):
    d, i = near_.query(p, k=4); a = shapely.distance(shapely.points(p), border); w = 1/(d + .05); return float((lift[i]*w).sum()/w.sum()*max(0., a - .02)/(max(0., a - .02) + max(0., d[0] - .4) + 1e-6))
A = []                                                           # [x, y, z three times, kind, across three times]
for t, k, g, side in zip(X[hid], KIND[hid], P[hid], SIDE[hid]):
    rest = g.difference(cover); n = np.cross(t[1] - t[0], t[2] - t[0])
    for part in getattr(rest, 'geoms', [rest]):
        if part.area < .02: continue
        for q in shapely.constrained_delaunay_triangles(shapely.segmentize(part, 1.5)).geoms:
            c = np.array(q.exterior.coords)[:3]; c = c if (c[1] - c[0])[0]*(c[2] - c[0])[1] > (c[1] - c[0])[1]*(c[2] - c[0])[0] else c[::-1]; z_ = t[0][2] - ((c - t[0][:2]) @ n[:2])/n[2] + [bend(q_) for q_ in c]; A.append([*(round(float(v), 3) for a, h in zip(c, z_) for v in (*a, h)), int(k), *(round(float(v), 5) for v in side @ np.linalg.solve(np.c_[t[:, :2], np.ones(3)].T, np.c_[c, np.ones(3)].T))])
gap = out.difference(cover).difference(unary_union([shapely.Polygon(np.reshape(a[:9], (3, 3))[:, :2]).buffer(.02) for a in A])).area; print('neither our floor nor the city\'s', round(gap, 1), 'm2'); assert gap < 5
# where a step is still left a stone closes it, seen from both sides
level = above([(shapely.Polygon(t[:, :2]), t) for t in X[flat & ~hid]] + [(shapely.Polygon(np.reshape(a[:9], (3, 3))[:, :2]), np.reshape(a[:9], (3, 3))) for a in A]); steps = []; 
for a, b in zip(C, C[1:]):
    d = b - a; L = math.hypot(*d); 
    if L < .02: continue
    n = np.array((d[1], -d[0]))/L; hi = []
    for t in (.02, .98): p = a + d*t; hi += [(z(shapely.Point(p - n*.06)), level(shapely.Point(p + n*.06)))]
    if any(None in h for h in hi) or max(abs(u - v) for u, v in hi) < .03: continue
    steps.append((max((u - v for u, v in hi), key=abs), *a)); q = [(*a, hi[0][0]), (*b, hi[1][0]), (*b, hi[1][1]), (*a, hi[0][1])]
    for t in ((0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)): A.append([*(round(float(v), 3) for k in t for v in q[k]), 15, 0, 0, 0])
W_ = np.array([v[0] for v in steps]); print('kerb', len(steps), 'pieces, lower outside to', W_.max().round(2), 'higher outside to', W_.min().round(2), '| over .3 m at o, u', [(round(float(v), 2), *(round(float(k)) for k in ((x + 3778.63)*math.sin(T) - (y + 436.114)*math.cos(T), (x + 3778.63)*math.cos(T) + (y + 436.114)*math.sin(T)))) for v, x, y in steps if abs(v) > .3])
(HERE/'apron.json').write_text(json.dumps(A, separators=(',', ':'))); print('apron', len(A), 'triangles, kinds', sorted({a[9] for a in A}), round(sum(shapely.Polygon(np.reshape(a[:9], (3, 3))[:, :2]).area for a in A)), 'm2')
R = R.simplify(.02)
rows = [[round(a, 2) for a in p] for p in R.exterior.coords[:-1]]; print(len(rows), 'corners', round(R.area), 'm2'); json.dump({'name': 'Doca de Santo Amaro', 'add': 'addDocas', 'outline': rows, 'hide': [], 'noCars': [rows], 'files': ['boats/boats']}, open(HERE/'place.json', 'w'), ensure_ascii=False)
