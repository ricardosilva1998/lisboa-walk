# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground nobody draws: the simple city hides a whole triangle when its middle lies in a place's outline; what sticks out of all outlines is a hole one looks through. Every such piece along our border becomes ours, 6 mm under its old level. After place.py; again when a neighbour's outline changes.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/slivers.py  -> cache/slivers.npz"""
import json, os, pathlib, sys
import numpy as np, shapely
from shapely import Polygon, unary_union
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'cais_do_sodre'), str(HERE.parents[1] / 'far')]
import tiles
if os.environ.get('CITY'): tiles.FAR = pathlib.Path(os.environ['CITY']).resolve(); tiles.INDEX = json.loads((tiles.FAR / 'data/index.json').read_text()); tiles.S = tiles.INDEX['tile']      # another simple city than the one in far/: r32 keeps the old one, CITY=far/cache/before-2120
KINDS = tiles.INDEX["kinds"]
G = np.load(HERE / 'cache/ground.npz')['T'].astype(float); G = G[np.abs(np.cross(G[:, 1] - G[:, 0], G[:, 2] - G[:, 0])[:, 2]) > 2e-3]
read = lambda k: Polygon(json.loads((HERE.parent / k / 'place.json').read_text())['outline']).buffer(0); own = read('alecrim'); all_ = unary_union([own, *map(read, ('cais_do_sodre', 'chiado', 'bica'))])
X, K, M, _ = tiles.read(own.buffer(5).bounds); X = X.astype(float); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); flat = np.abs(n[:, 2]) > 2e-3; X, K, n = X[flat], K[flat], n[flat]; P = shapely.polygons(X[:, :, :2])
gone = shapely.contains(all_, shapely.centroid(P)) & (K != KINDS.index('block')); T, kinds = [], []
for i in np.flatnonzero(gone & shapely.intersects(P, own.buffer(1.5)) & ~shapely.contains(all_, P)):
    for g in shapely.get_parts(P[i].difference(all_)):
        if g.geom_type != 'Polygon' or g.area < 2e-4: continue
        z = lambda q: X[i, 0, 2] - (n[i, 0] * (q[0] - X[i, 0, 0]) + n[i, 1] * (q[1] - X[i, 0, 1])) / n[i, 2] - .006
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g.buffer(.03, join_style='mitre'))): t = shapely.geometry.polygon.orient(t); T.append([(*q, z(q)) for q in t.exterior.coords[:3]]); kinds.append(K[i])
T = np.array(T); v = T.reshape(-1, 3); B = own.exterior; at = shapely.points(v[:, :2]); q = shapely.get_coordinates(shapely.line_interpolate_point(B, shapely.line_locate_point(B, at))); near = np.hypot(*(q - v[:, :2]).T) < .6
GP = shapely.polygons(G[:, :, :2]); j = shapely.STRtree(GP).nearest(at); gn = np.cross(G[j, 1] - G[j, 0], G[j, 2] - G[j, 0]); c = shapely.get_coordinates(shapely.shortest_line(GP[j], at))[::2]      # our nearest triangle, not the height at a point: on the border line itself there often is none, and the piece kept Bica's old cellar level, 3.6 m up (23 December)
ours = G[j, 0, 2] - ((c - G[j, 0, :2]) * gn[:, :2]).sum(1) / gn[:, 2] - .006; wrong = near & (np.abs(ours - v[:, 2]) > .12); v[wrong, 2] = ours[wrong]      # where place.py moved our ground (lift station, seams) the old level is wrong
for x, y, r, down in ((-770, -365.7, 1.5, .03), (-535.9, -533.4, 1.1, .11), (-465.3, -270.6, 3.6, .05)):      # holes inside the outlines, found by tools/zonecheck.py and in `h_top`: wedges in the road at Largo do Chiado; Bica draws no ground before its corner house, and beside Cais do Sodré's kerb a crack of 7 cm. The old ground lies under them, lower than the floors
    disc = shapely.Point(x, y).buffer(r, 6)
    for i in np.flatnonzero(shapely.intersects(P, disc) & (K != KINDS.index('block'))):
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(P[i].intersection(disc))):
            if t.area < 1e-4: continue
            t = shapely.geometry.polygon.orient(t); T = np.concatenate([T, [[(*q, X[i, 0, 2] - (n[i, 0] * (q[0] - X[i, 0, 0]) + n[i, 1] * (q[1] - X[i, 0, 1])) / n[i, 2] - down) for q in t.exterior.coords[:3]]]]); kinds.append(K[i])
# The wedge of footway between our kerb corner, Cais do Sodré and house w96321720 was the simple city's: brown, and lower than our edge, so one saw white through the joint. Ours now: 1 cm over the old ground, and since that lies 4 cm above our edge, a slope of 30 cm down into our pavement: a flat edge there left a slit one looks through from the street (picture of 21:56)
disc = shapely.Point(-534.5, -535.1).buffer(2.3, 8).difference(read('cais_do_sodre').buffer(-.1)); wedge = disc.difference(own); slope = disc.intersection(own).difference(own.buffer(-.3)); OLD = shapely.STRtree(P)
def level(q):
    o = shapely.Point(q); i = OLD.nearest(o); old = X[i, 0, 2] - (n[i, 0] * (q[0] - X[i, 0, 0]) + n[i, 1] * (q[1] - X[i, 0, 1])) / n[i, 2] + .012; j = shapely.STRtree(GP).nearest(o); e = shapely.get_coordinates(shapely.shortest_line(GP[j], o))[0]; g = np.cross(G[j, 1] - G[j, 0], G[j, 2] - G[j, 0]); mine = G[j, 0, 2] - ((e - G[j, 0, :2]) * g[:2]).sum() / g[2]
    if own.buffer(-1e-6).contains(o): f = min(1, B.distance(o) / .3); return f * (mine - .008) + (1 - f) * max(old, mine + .002)
    w = max(0, 1 - GP[j].distance(o) / .8); return max(old, w * (mine + .002) + (1 - w) * old)
for g in (p for area in (wedge, slope) for p in shapely.get_parts(area.intersection(unary_union(P[K != KINDS.index('block')]).buffer(.05)))):
    for c in (shapely.box(x, y, x + .4, y + .4) for x in np.arange(-537, -532, .4) for y in np.arange(-537.6, -532, .4)):
        for h in shapely.get_parts(g.intersection(c)):
            for t in shapely.get_parts(shapely.constrained_delaunay_triangles(h)) if h.geom_type == 'Polygon' and h.area > 1e-4 else []: t = shapely.geometry.polygon.orient(t); T = np.concatenate([T, [[(*q, level(q)) for q in t.exterior.coords[:3]]]]); kinds.append(KINDS.index('pavement'))
a = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) / 2; np.savez_compressed(HERE / 'cache/slivers.npz', T=T, K=np.array(kinds)); print('slivers', len(T), 'triangles', round(a.sum(), 1), 'm2', {KINDS[k]: kinds.count(k) for k in set(kinds)})
if '--list' in sys.argv:
    O = G
    for g in sorted(shapely.get_parts(unary_union(shapely.polygons(T[:, :, :2])).buffer(.02)), key=lambda g: -g.area)[:25]:
        c = np.array(g.centroid.coords[0]); q = np.array(B.interpolate(B.project(g.centroid)).coords[0]); z = tiles.heights(O, np.array([q]))[0]; j = np.argmin(np.hypot(*(T[:, :, :2].mean(1) - c).T)); print(round(g.area, 2), c.round(1), 'length', round(g.length / 2, 1), 'level', T[j, 0, 2].round(2), 'ours', round(float(z), 2), 'away', round(g.distance(own), 2))
