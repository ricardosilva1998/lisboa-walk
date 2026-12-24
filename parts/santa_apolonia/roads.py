# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Road, pavements and car park south and west of the museum, as before the tunnel works of 2024 (photos 230, 63, 234, 167): the laser and today's map show the building site. One calm surface through the heights at its edges; used by floors.py (ground) and things.py (white lines).
Where the kerbs run is read from the photos by eye: +- 2 m."""
import numpy as np, shapely
from scipy.interpolate import LinearNDInterpolator
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import Delaunay, cKDTree
from shapely import LineString, Point, Polygon
from kit import tri
A, B, D = np.array((1193.73, -534.25)), np.array((1269.53, -484.99)), np.array((1167.92, -492.46)); KERB, FOOT = .12, -6.6      # museum's corners; its pavements lie at -6.6
def side(a, b): u = (b - a) / np.linalg.norm(b - a); v = np.array((u[1], -u[0])); return lambda t, o: tuple(a + u * t + v * o)
S, W = side(A, B), side(D, A)      # along the south and the west front, o metres out of it
MAIN = [(1152, -539.5), (1160, -542), (1172, -547), (1186, -549.3), (1197, -546.3), S(10, 12.75), S(40, 12.75), S(76, 12.75), (1274, -496.8)]
WAYS = [(MAIN, 6.75), ([(1272.5, -481), (1280, -491)], 3.6), ([W(17, 17), (1156, -523), (1147, -533)], 3.), ([W(34, 12), W(44, 9), S(0, 10)], 3.)]
BEND = Polygon([(1268, -505), (1288, -485), (1299.5, -460), (1297.5, -460), (1289, -472), (1281, -482), (1274, -487), (1266, -494)])      # to the station, narrowing into the lane that is there
PARK = Polygon([W(12, 8), W(38, 8), W(38, 21), W(12, 21)]).buffer(-2).buffer(2)
HAND = Polygon([(1139, -511), (1139, -494), (1172, -490), (1190, -515), (1198, -526), (1262, -484), (1270, -481), (1278, -491), (1283.5, -492), (1262, -531), (1250, -537.5), (1235, -541), (1215, -552), (1195, -563.5), (1180, -571), (1166, -573), (1160, -566), (1155, -550), (1152, -538.5), (1131, -532.5), (1131, -519)])
def curve(p): return shapely.segmentize(LineString(p), 2) if len(p) < 3 else LineString(_round(np.array(p, float)))
def _round(p):
    for _ in range(3): q = p[:-1] * .75 + p[1:] * .25; r = p[:-1] * .25 + p[1:] * .75; p = np.r_[p[:1], np.stack([q, r], 1).reshape(-1, 2), p[-1:]]
    return p
def lines():
    """White paint: (points, width, dashed)."""
    c = curve(MAIN); rows = [(c.offset_curve(3.3), .14, True), (c.offset_curve(-.1), .14, True), (c.offset_curve(-3.4), .16, False)]
    return rows + [(LineString([W(t, a), W(t, b)]), .1, False) for t in np.arange(14, 37, 2.45) for a, b in ((8.15, 12.6), (16.4, 20.85))]
def lay(T, K, up, museum):
    """T, K, up: the city's triangles, their kinds, which face up. -> region R that this ground takes over, [(triangle, material, seen from far)]"""
    near = up & (shapely.distance(shapely.points(T[..., :2].mean(1)), HAND) < 60); X, kind = T[near], K[near]; P = shapely.make_valid(shapely.polygons(X[..., :2])); tar = kind == 'asphalt'; old = shapely.union_all(P[tar], grid_size=.001)
    new = shapely.union_all([PARK, BEND, *(curve(p).buffer(w, cap_style='flat') for p, w in WAYS)]); road = shapely.union_all([new, old.intersection(HAND.buffer(8))]).buffer(1.6).buffer(-1.6).intersection(new.buffer(4))
    grab = lambda g, least=1e-5: shapely.union_all([q for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > least]); inside = museum.buffer(-.8)
    R = grab(shapely.union_all([HAND, road.buffer(1)]).difference(inside).intersection(shapely.union_all(P[~tar], grid_size=.001)).difference(old)); paved = grab(R.difference(road), .3); paved = grab(paved.buffer(-.03).buffer(.031, join_style='mitre').intersection(paved), .3); road = grab(R.difference(paved))      # splinters between old and new asphalt become road
    n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); level = lambda i, x, y: X[i][0, 2] - (n[i][0] * (x - X[i][0, 0]) + n[i][1] * (y - X[i][0, 1])) / n[i][2]; tree = shapely.STRtree(P); out = shapely.area(shapely.difference(P, R)) > .02
    edge = np.unique(np.round(np.concatenate([shapely.get_coordinates(shapely.segmentize(r, 1.5)) for r in shapely.get_rings(shapely.get_parts(R))]), 3), axis=0); z = np.full(len(edge), np.nan)
    for k, (x, y) in enumerate(edge):
        hit = tree.query(Point(x, y), 'dwithin', distance=.06); t = [level(i, x, y) for i in hit if tar[i]]; p = [level(i, x, y) for i in hit if not tar[i] and out[i] and kind[i] != 'stone']
        if museum.buffer(.3).contains(Point(x, y)): continue
        z[k] = min(t) if t else max(p) - KERB if p else np.nan
    pins = np.array([*(S(t, o) for t in np.arange(0, 88, 3) for o in (.4, 4.)), *(W(t, o) for t in np.arange(6, 49, 3) for o in (.4, 4.5))]); x0, y0, x1, y1 = R.bounds; grid = np.stack(np.meshgrid(np.arange(x0, x1, 3), np.arange(y0, y1, 3)), -1).reshape(-1, 2)
    keep = shapely.contains_xy(R.buffer(-1.2), *grid.T) & (shapely.distance(shapely.multipoints(pins), shapely.points(grid)) > 1.5); pins = pins[shapely.contains_xy(R.buffer(-.3), *pins.T)]; q = np.r_[edge, pins, grid[keep]]; z = np.r_[z, np.full(len(pins), FOOT - KERB), np.full(keep.sum(), np.nan)]; mesh = Delaunay(q)
    s = mesh.simplices; e = np.unique(np.sort(np.concatenate([s[:, [0, 1]], s[:, [1, 2]], s[:, [2, 0]]]), 1), axis=0); e = e[np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) < 12]; w = 1 / np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1); G = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(q),) * 2).tocsr(); L = (diags(np.asarray(G.sum(1)).ravel()) - G).tocsr(); f = np.isnan(z); z[f] = spsolve(L[f][:, f].tocsc(), -L[f][:, ~f] @ z[~f]); at = LinearNDInterpolator(mesh, z)
    made = []; cells = shapely.polygons(q[s]); ctree = shapely.STRtree(cells)
    def plane(i, c, dz): a, b, c_ = np.c_[q[s[i]], z[s[i]]]; m = np.cross(b - a, c_ - a); return np.c_[c, a[2] - ((c - a[:2]) @ m[:2]) / m[2] + dz]
    def spread(g, dz, m, far):
        for i in ctree.query(g, 'intersects'): made.extend((plane(i, v, dz), m, far) for v in tri(cells[i].intersection(g)))
    spread(road, 0, 'asphalt', True); spread(paved, KERB, 'calcada', True); tarred = shapely.union_all([road, old]); rim = shapely.line_merge(paved.boundary.intersection(tarred.buffer(.03))); rim = [g for g in shapely.get_parts(rim) if g.geom_type == 'LineString' and g.length > .1]; spread(paved.intersection(shapely.union_all([g.buffer(.22) for g in rim])), KERB + .008, 'kerb', False)
    for g in rim:
        c = shapely.get_coordinates(shapely.segmentize(g, 1.5)); h = at(c); h = np.where(np.isnan(h), z[cKDTree(q).query(c)[1]], h)      # on the outer edge rounding can put a point just outside
        for a, b, i, j in zip(c, c[1:], h, h[1:]):
            d = b - a; o = np.array((d[1], -d[0])) / max(np.linalg.norm(d), 1e-9)
            if paved.contains(Point(*((a + b) / 2 + o * .05))): a, b, i, j = b, a, j, i      # face looks to the road
            p = (*a, i - .05), (*b, j - .05), (*b, j + KERB + .008), (*a, i + KERB + .008); made += [(np.array(p[:3]), 'kerb', False), (np.array((p[0], p[2], p[3])), 'kerb', False)]
    slope = max(abs(z[a] - z[b]) / np.linalg.norm(q[a] - q[b]) for a, b in e if R.contains(Point(*(q[a] + q[b]) / 2))); print('museum roads:', round(road.area), 'm2 road,', round(paved.area), 'm2 paving, heights', np.round((np.nanmin(z), np.nanmax(z)), 2), 'steepest', round(float(slope), 2)); return R, made
