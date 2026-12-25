# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of the park: one height field, the surfaces and the net over them, all in the avenue's (s, u) (map.py there; mirrored against x, y).
H(s, u) -> ground height; zones() -> {kind: area}; level(kind, s, u) -> height of a surface; net() -> {kind: triangles (n, 3, 3) in s, u, z}, upright faces between surfaces of different height.
Heights: laser.npz, smoothed; at the border exactly those of the avenue (border.mjs) and of the simple city's triangles, blended in over 12 m."""
import functools, json, pathlib, re, sys
import numpy as np, shapely
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.ops import polygonize
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'parts/avenida'), str(ROOT / 'parts/cais_do_sodre')]
import guard, tiles
from map import su, xy
P = json.loads((HERE / 'data/plan.json').read_text()); S0, U0 = 1120, -290
back = lambda g: shapely.transform(g, lambda p: np.c_[su(*p.T)]); there = lambda g: shapely.transform(g, lambda p: np.c_[xy(*p.T)])
def shape(q): return unary_union([back(Polygon(s['ring'], s['holes'])).buffer(0) if 'ring' in s else back(LineString(s['line'])) for s in q['shape']])
F = {k: {q['id']: (q['tags'], shape(q)) for q in v} for k, v in P.items() if k not in ('outline', 'border', 'trees')}
OUT = back(Polygon(P['outline'])).buffer(0); LAKE, POND, FOUNTAIN = 72.9, 87.9, 73.5
TERRACE, T_Z = box(1734.2, -35.2, 1752.2, 22.6), 92.15; BASIN = box(1740., -18.2, 1749.85, 5.65)      # BASIN: the memorial's water, 10 x 24 m
NOT = ('w168883153', 'w168883154', 'r13137564')                # the pillars' plots; the hall under the west walk
GLASS = dict(roof='r13136475', dry='r13136746', warm='r13136747'); ESTUFA = unary_union([F['house'][i][1] for i in (*GLASS.values(), 'r13136455')]).buffer(.3).buffer(-.3)
# ---- border heights
def border():
    ring = np.array(P['outline'] + P['outline'][:1], float); line = LineString(ring); X, *_ = tiles.read(Polygon(ring).buffer(30).bounds); c = X.mean(1); own = Polygon(ring); shapely.prepare(own); V = X[~shapely.contains_xy(own, *c.T[:2])].reshape(-1, 3); tree = cKDTree(V[:, :2]); A = np.array(json.loads((HERE / 'data/border_avenida.json').read_text()))
    r = np.hypot(*(A[:, :2] - [-569.9, 1551.8]).T); A[:, 2] -= .085 * np.clip(1 - (r / 2.6) ** 2, 0, 1)      # avenida's floor drops 10 cm right behind the line there
    G = np.load(HERE / 'data/laser.npz')['g']; near = cKDTree(A[:, :2]).query(ring[:-1])[0] < 1.5; at = [(line.project(Point(p)), z) for *p, z in A]; miss = 0
    for p, a in zip(ring[:-1], near):
        if a: continue
        s, u = np.round(su(*p)).astype(int); g = G[s - S0, u - U0]; z = [v for v in V[tree.query_ball_point(p, .06), 2] if abs(v - g) < 2.5]      # tunnels lie under the streets too
        if z: at.append((line.project(Point(p)), float(np.median(z))))
        else: miss += 1
    flat = X[~shapely.contains_xy(own, *c.T[:2])]; flat = flat[shapely.dwithin(line, shapely.polygons(flat[..., :2]), 1)]; d = np.arange(.25, line.length, .5); p, q = (np.array([line.interpolate(v).coords[0] for v in d + o]) for o in (0, .05)); t = (q - p) / np.linalg.norm(q - p, axis=1)[:, None]; o = p + np.sign(own.exterior.is_ccw - .5) * np.c_[t[:, 1], -t[:, 0]] * .12      # and between the corners, 12 cm outside: what lies on top there
    z = tiles.heights(flat, o); s, u = np.round(su(*p.T)).astype(int); ok = np.isfinite(z) & (np.abs(z - G[s - S0, u - U0]) < 6) & (cKDTree(A[:, :2]).query(p)[0] > 2) & ~shapely.contains_xy(own, *o.T); at = [(a, b) for a, b in at if (cKDTree(A[:, :2]).query(line.interpolate(a).coords[0])[0] < .1) or not ok.any() or np.abs(d[ok] - a).min() > .2] + list(zip(d[ok], z[ok]))
    (HERE / 'data/border_city.json').write_text(json.dumps(np.c_[p, z][ok].round(3).tolist())); at = np.array(sorted(at)); keep = np.array(LineString(at).simplify(.03).coords)[:, 0]; at = at[np.isin(at[:, 0], keep)]; print('border: heights at', len(at), 'points, corners without one', miss); return line, at[:, 0], at[:, 1]
LINE, BD, BZ = border(); EDGE = OUT.exterior
def edge_z(s, u): d = np.array([LINE.project(Point(p)) for p in np.c_[xy(s, u)]]); return np.interp(d, BD, BZ, period=LINE.length)
# ---- height field
def field():
    g = np.load(HERE / 'data/laser.npz')['g'].astype(float); si, ui = np.meshgrid(np.arange(g.shape[0]) + S0, np.arange(g.shape[1]) + U0, indexing='ij'); m = shapely.contains_xy(TERRACE.buffer(1.6, join_style='mitre'), si, ui)
    g = g[tuple(nd.distance_transform_edt(m, return_distances=False, return_indices=True))]; a = nd.gaussian_filter(nd.median_filter(g, 3), 1.1); b = nd.gaussian_filter(g, (5, 2.)); c = nd.gaussian_filter(g, 3.5)
    band = shapely.contains_xy(unary_union([F['area']['r9226142'][1], box(1205, -34, 1733, 26)]).intersection(box(1190, -57, 1733, 48)).buffer(1), si, ui); yard = shapely.contains_xy(F['area']['r17467320'][1].buffer(2), si, ui); w, y = (nd.gaussian_filter(q.astype(float), 1.5) for q in (band, yard)); h = a * (1 - w) + b * w; h = h * (1 - y) + c * y
    d = np.arange(0, LINE.length, 2.); q = np.array([LINE.interpolate(v).coords[0] for v in d]); q = np.c_[su(*q.T)]; off = np.interp(d, BD, BZ, period=LINE.length) - nd.map_coordinates(h, (q - [S0, U0]).T, order=1, mode='nearest'); print('border against laser: median', np.median(off).round(2), 'worst', np.percentile(off, [1, 99]).round(2))
    r, i = cKDTree(q).query(np.c_[si.ravel(), ui.ravel()], k=6); k = 1 / (r + .5) ** 2; o = (off[i] * k).sum(1) / k.sum(1); t = np.clip(1 - r[:, 0] / 12, 0, 1); return h + (o * t * t * (3 - 2 * t)).reshape(h.shape)
GRID = field()
def H(s, u): s, u = np.broadcast_arrays(np.asarray(s, float), np.asarray(u, float)); return nd.map_coordinates(GRID, np.stack([s.ravel() - S0, u.ravel() - U0]), order=1, mode='nearest').reshape(s.shape)
# ---- surfaces
WIDE = dict(footway=2.4, path=1.8, pedestrian=5., service=4.4, residential=7., living_street=5., cycleway=1.8); STONE = ('sett', 'paving_stones', 'cobblestone', 'concrete', 'concrete:plates')
def stairs():
    """[(id, line, width, steps, z at its start, z at its end)]"""
    out = []
    for i, (t, g) in F['steps'].items():
        if t.get('covered') or t.get('layer') or not OUT.contains(g) or ESTUFA.buffer(2).intersects(g): continue
        a, b = g.coords[0], g.coords[-1]; z = [T_Z if TERRACE.contains(Point(p)) else float(H(*p)) for p in (a, b)]
        if abs(z[1] - z[0]) < .4: continue                    # no steps left in the ground: a path
        w = 4. if g.length > 14 else 5. if TERRACE.intersects(g) else 2.6; n = max(2, round(abs(z[1] - z[0]) / .16)); out.append((i, g, w, n, *z))
    return out
STAIRS = stairs()
@functools.cache
def zones():
    area = lambda *k: unary_union([F['area'][i][1] for i in k]); Z = {}
    Z['building'] = unary_union([ESTUFA, *[g for i, (t, g) in F['house'].items() if t['building'] != 'roof' and i not in NOT]]); Z['steps'] = unary_union([g.buffer(w / 2, cap_style='flat') for _, g, w, *_ in STAIRS])
    lake = F['water']['r3277149'][1].difference(ESTUFA); Z['bridge'] = unary_union([F['way'][i][1].buffer(1.1, cap_style='flat') for i in ('w242427418', 'w242427420')]).intersection(lake.buffer(.6)); Z['basin'] = BASIN; Z['terrace'] = TERRACE; Z['lake'] = lake.difference(Z['bridge']); Z['pond'] = F['water']['r3705577'][1]; Z['fountain'] = F['water']['w663926783'][1]
    way = {k: [] for k in ('asphalt', 'stone', 'gravel')}
    for t, g in F['way'].values():
        if t.get('covered'): continue
        f = t.get('surface') or ''; k = 'asphalt' if f == 'asphalt' or not f and t['highway'] in ('service', 'residential', 'living_street') else 'stone' if f in STONE else 'gravel'; way[k].append(g.buffer(WIDE[t['highway']] / 2, cap_style='round', quad_segs=2))
    Z['asphalt'] = unary_union([area('w1194682711', 'w1194682712', 'w1194682713', 'w1194682714', 'w663926782', 'w729975154'), *way['asphalt']]).difference(F['area']['r9226142'][1].difference(box(1740, -300, 1900, 300))).union(area('w1194682711', 'w1194682712', 'w1194682713', 'w1194682714'))
    Z['walk'] = area('r9226142', 'w1194682708'); Z['yard'] = area('r17467320', 'w168872961', 'w236039401', 'r13136454'); Z['stone'] = unary_union(way['stone'] + [area('w223522482')]); Z['gravel'] = unary_union(way['gravel'])
    mouth = box(1120, -95, 1150, -60); wedge = unary_union([Z['asphalt'], Z['stone']]).intersection(mouth); Z['asphalt'] = Z['asphalt'].difference(mouth); Z['stone'] = Z['stone'].union(wedge.buffer(.6).intersection(OUT).intersection(mouth))      # way in from the Marques: 10 m2 of asphalt lay there between kerbs and led nowhere (First look, 25 December); cobbles up to the line, no kerb across
    beside = box(1120, -185, 1195, -60); Z['asphalt'] = Z['asphalt'].difference(beside).union(Z['asphalt'].intersection(beside).intersection(OUT).buffer(-.2, join_style='mitre').buffer(.2, join_style='mitre'))      # the same path runs just outside the line there: slivers of 7 cm tipped over
    Z['tennis'] = F['play']['w168883701'][1]; Z['sand'] = unary_union([F['play'][i][1] for i in ('w977393145', 'w1412179656')])
    Z['lawn'] = unary_union([F['green'][i][1] for i in ('w1194682715', 'w1194682716', 'w1194682717', 'w1194682718', 'r16158578')]).union(box(1205, -33, 1734.2, 25).difference(unary_union([Z['walk'], Z['asphalt']]))); used = unary_union([v.buffer(.8) for k, v in Z.items()]).union(unary_union([EDGE.buffer(1.5)]))
    gs, gu = np.gradient(GRID); steep = nd.binary_opening(np.hypot(gs, gu) > .8, iterations=1); i = np.argwhere(steep); rock = unary_union(shapely.box(i[:, 0] + S0 - .5, i[:, 1] + U0 - .5, i[:, 0] + S0 + .5, i[:, 1] + U0 + .5)).buffer(1.2).buffer(-.9).simplify(.7).difference(used).buffer(-.2).buffer(.2); Z['rock'] = unary_union([q for q in shapely.get_parts(rock) if q.area > 12])
    Z['rough'] = OUT; done, out = [], {}
    for k, g in Z.items(): out[k] = shapely.set_precision(g.intersection(OUT).simplify(.12), .01)
    return out
def level(kind, s, u):
    if kind == 'terrace': return np.full(np.shape(s), T_Z)
    if kind in ('basin', 'lake', 'pond', 'fountain'): return np.full(np.shape(s), dict(basin=T_Z - .12, lake=LAKE, pond=POND, fountain=FOUNTAIN)[kind])
    if kind == 'bridge': return np.maximum(H(s, u), LAKE + .3)
    if kind == 'steps':
        p = shapely.points(np.atleast_1d(s), np.atleast_1d(u)); g = np.array([q[1] for q in STAIRS]); i = shapely.STRtree(g).nearest(p); t = shapely.line_locate_point(g[i], p) / shapely.length(g[i]); z = np.array([q[4:6] for q in STAIRS])[i]; return z[:, 0] * (1 - t) + z[:, 1] * t
    return H(s, u)
def net(fine=.6, small=8, large=32):
    """One net over all surfaces: shared corners, no cracks (after ground() in parts/alcantara/kit.py). Cells from large to small metres, divided where the ground bends by more than fine."""
    Z = zones(); lines, todo = [], [(s, u, large) for s in range(1120, 1880, large) for u in range(-288, 288, large)]; shapely.prepare(OUT)
    while todo:
        s, u, l = todo.pop(); q = box(s, u, s + l, u + l)
        if not OUT.intersects(q): continue
        a = np.linspace(0, 1, 5 if l > 2 else 3); p, r = np.meshgrid(a, a, indexing='ij'); h = H(s + p * l, u + r * l); flat = (h[0, 0] * (1 - p) + h[-1, 0] * p) * (1 - r) + (h[0, -1] * (1 - p) + h[-1, -1] * p) * r
        if (l > small and abs(h - flat).max() > fine) or (2 < l <= small and small <= 8 and abs(h - flat).max() > .25 and EDGE.distance(q) < 1): todo += [(s + i * l // 2, u + j * l // 2, l // 2) for i in (0, 1) for j in (0, 1)]
        else: lines.append(q.exterior)
    ring = [LINE.interpolate(d).coords[0] for d in sorted({*BD, *[LINE.project(Point(p)) for p in P['outline']]})]; edge = LineString(np.c_[su(*np.array(ring + ring[:1]).T)]); net_ = shapely.union_all([edge, *lines, *[g.boundary for g in Z.values()]], grid_size=.01); faces = np.array([f for f in polygonize(net_) if f.area > 2e-4]); pts = np.array([f.representative_point().coords[0] for f in faces]); room = shapely.contains_xy(OUT, *pts.T); faces, pts = faces[room], pts[room]; kind = np.full(len(faces), '', object)
    for k, g in Z.items(): kind[(kind == '') & shapely.contains_xy(g, *pts.T)] = k
    kind[kind == ''] = 'rough'; out, edges = {k: [] for k in Z}, {}
    for f, k in zip(faces, kind):
        for r in (f.exterior, *f.interiors):
            c = [tuple(np.round(p, 2)) for p in r.coords]
            for a, b in zip(c, c[1:]): edges.setdefault((min(a, b), max(a, b)), []).append((k, f))
        out[k] += [np.array(q.exterior.coords)[:3] for q in shapely.get_parts(shapely.constrained_delaunay_triangles(f))]
    shapely.prepare(EDGE)
    def z(k, s, u):
        h = np.array(level(k, s, u), float); on = shapely.dwithin(EDGE, shapely.points(s, u), .03)
        if on.any(): h[on] = edge_z(s[on], u[on])
        near = shapely.dwithin(EDGE, shapely.points(s, u), 1.) & ~on if k not in ('lake', 'pond', 'fountain', 'basin', 'steps') else on & False
        if near.any(): e, t = edge_z(s[near], u[near]), shapely.distance(EDGE, shapely.points(s[near], u[near])); t = t * t * (3 - 2 * t); h[near] = np.where(np.abs(e - h[near]) < .6, e * (1 - t) + h[near] * t, h[near])      # the last metre runs into the edge: a corner 4 cm inside it lay 32 cm too low
        return h
    res = {}
    for k, v in out.items():
        if v: a = np.array(v); res[k] = np.c_[a.reshape(-1, 2), z(k, *a.reshape(-1, 2).T)].reshape(-1, 3, 3)
    have, want = sum(np.abs(np.linalg.det(t[:, 1:, :2] - t[:, :1, :2])).sum() / 2 for t in res.values()), OUT.area; assert abs(have - want) < .002 * want, (have, want)
    up = []; pair = [(a, b, l) for (a, b), l in edges.items() if len(l) == 2 and l[0][0] != l[1][0]]
    for a, b, l in pair:
        s, u = np.array([a, b]).T; h = [np.maximum(H(s, u), LAKE + 1.2) if k == 'building' and {'lake', 'pond'} & {l[0][0], l[1][0]} else z(k, s, u) for k, _ in l]; i = int((h[1] - h[0]).sum() > 0); hi, lo = h[i], h[1 - i]
        if (hi - lo).max() < .02: continue
        n = np.array([a[1] - b[1], b[0] - a[0]]) / np.hypot(b[0] - a[0], b[1] - a[1]) * .004; c = np.add(a, b) / 2; p, q = (0, 1) if l[i][1].distance(Point(c - n)) < l[i][1].distance(Point(c + n)) else (1, 0); up.append(((l[i][0], l[1 - i][0]), np.array([[s[p], u[p], lo[p]], [s[q], u[q], lo[q]], [s[q], u[q], hi[q]], [s[p], u[p], hi[p]]])))      # in x, y the free side looks to the lower face ((s, u) is mirrored)
    return res, up
if __name__ == '__main__':
    for i, g, w, n, a, b in STAIRS: print('steps', i, np.round(g.centroid.coords[0], 0), 'length', round(g.length, 1), 'heights', round(a, 2), round(b, 2), 'steps', n)
    Z = zones(); print({k: round(g.area) for k, g in Z.items()}); R, up = net(); print({k: len(v) for k, v in R.items()}, 'sum', sum(map(len, R.values())), 'upright', len(up))
    import collections; c = collections.Counter(); [c.update({k: 1}) for k, _ in up]; print(c); print('highest upright', sorted([(round(float((q[2:, 2] - q[1::-1, 2]).max()), 2), k, np.round(q[0, :2]).tolist()) for k, q in up], key=lambda t: -t[0])[:14])
