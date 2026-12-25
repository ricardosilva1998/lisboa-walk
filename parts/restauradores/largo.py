# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Largo do Duque do Cadaval with Rua 1º de Dezembro (y 5 to 82): its ground (added to the square's floor by floor.py), street things (square.py), and the built edges: retaining wall under the Calçada do Carmo, arcade block with its deck and red steel roof, the station's south side -> largo.glb, largo_far.glb.
uv run -q --with numpy --with shapely --with scipy --with triangle --with pillow --with mapbox_earcut python largo.py      after square.py; once with --laser --with rasterio --with pyproj for cache/largo_laser.npz
Read from photos 584 to 587 (from the deck), 1396, 1160, 1300, 509 and the laser. A front is drawn as o = out of the wall, u = to the right seen from outside, z = up."""
import functools, json, math, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import LineString, Polygon, box as rect_, unary_union
import floor, plan
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KERB = floor.KERB
SEAM = json.loads((HERE.parent / 'carmo_streets/data/seams.json').read_text()); A = json.loads((HERE / 'data/map.json').read_text())['areas']; ring = lambda k: Polygon(A[k]['ring'])
FOOT = [p[:2] for p in SEAM['Restauradores: foot of the wall at Largo do Duque do Cadaval']]; BACK = [p[:2] for p in SEAM['Restauradores: road of Calcada do Carmo behind their wall']]      # foot of the retaining wall; the line 1.5 m behind it where our strip ends
WALL = FOOT[2:]; FACE = [(-128.4, 47.7), (-130.9, 60.8), (-129.5, 64.), (-128., 66.), (-126.5, 69.), (-124.5, 72.), (-122.3, 74.37)]      # the arcade's front, laser
SOUTH = [(-123.07, 74.21), (-105.39, 77.91), (-99.93, 79.55)]                                # the station's side up to where station.py goes on
ROOF = ring('w96530642'); O0, E0 = np.array([-128.38, 47.74]), np.array([-.9764, -.2159]); F0 = np.array([.2159, -.9764]) * -1; ef = lambda e, f: tuple(O0 + E0 * e + F0 * f)      # e: metres west along the roof's south edge, f: metres in from it
PASS = (2.17, 19.07, 7.); DECK, LINTEL = 15.55, 14.7                                       # the opening for the road's turn: from, to, depth (BORDERS.md of carmo_streets)
ZONE = Polygon([(-69.45, 5), (-69.45, 82), (-89.3, 82), (-89.3, 84), (-105.3, 79.), (-122.3, 75.5), *FACE[::-1], *WALL[::-1], FOOT[1], FOOT[0], (-98.46, 5.), (-76.3, 5.)])
STAIR = [(-105.3, 77.75), (-109.75, 76.85), (-109.15, 74.05), (-104.7, 74.95)]             # beside the station: foot at the first and last corner (map way 1337271034)
BED = Polygon([(-108.9, 14.), (-107.3, 14.), (-107.9, 45.5), (-109.5, 45.5)])              # planter along the parking lane (photo 587)
BLOCK = 'w96293783 w96293787 w96293797 w96293801'.split()
L1 = LineString(WALL[-3:]); D1 = np.array([-.2022, .9793]); N1 = np.array([.9793, .2022]); by = lambda s, n: tuple(np.array(WALL[-3]) + D1 * s + N1 * n)      # s: metres north along the wall's straight part, n: metres out of it
graded = lambda x, y: __import__('gloria').graded(np.asarray(x, float), np.asarray(y, float))
def laser():
    f = HERE / 'cache/largo_laser.npz'
    if '--laser' in sys.argv:
        import glob; sys.path.insert(0, str(ROOT / 'tools')); import height as h
        real = glob.glob; h.glob.glob = lambda p: real(p) if '50cm' in p else []; x, y = np.meshgrid(np.arange(-140, -66 + .1, .5), np.arange(0, 90.1, .5)); np.savez_compressed(f, g=h.height(x.ravel(), y.ravel())[0].reshape(x.shape))
    return np.load(f)['g']
@functools.cache
def region(own):
    """Largo and street; own: the square's floor."""
    return max(shapely.get_parts(ZONE.difference(unary_union([own, *map(ring, [*BLOCK, 'w96530649', 'w95408980', 'w96151193', 'w96151194', 'w96151195', 'r9696045']), Polygon(STAIR), BED]))), key=lambda g: g.area)
@functools.cache
def field(own):
    """Road level every half metre: the laser's ground, calmed over the Largo's own points only, led to the simple city's level at the open edges."""
    z = laser(); x, y = np.meshgrid(np.arange(-140, -66 + .1, .5), np.arange(0, 90.1, .5)); P = shapely.points(x, y); R = unary_union([region(own), Polygon(STAIR), BED]); ok = shapely.contains_xy(R.buffer(-1.), x, y).astype(float); out = np.full(z.shape, np.nan)
    for s in (3, 6, 12, 40): n = nd.gaussian_filter(ok, s); out = np.where(np.isnan(out) & (n > .1), nd.gaussian_filter(np.where(ok > 0, z, 0), s) / np.maximum(n, 1e-9), out)
    out = np.where(np.isnan(out), graded(x, y), out) - .06; seam = shapely.MultiLineString([[(-76.3, 5), (-69.45, 5)], [FOOT[0], FOOT[1], FOOT[2]], [(-89.3, 82), (-69.45, 82)]]); k = np.clip((shapely.distance(seam, P) - .6) / 6, 0, 1); k = k * k * (3 - 2 * k); return graded(x, y) * (1 - k) + out * k
def level(own):
    a = field(own)
    def f(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return nd.map_coordinates(a, [y.ravel() / .5, (x.ravel() + 140) / .5], order=1, mode='nearest').reshape(x.shape)
    return f
def onto(line, x, y):
    """The simple city's level at the nearest point of a line: our strips end there without a step."""
    l = LineString(line); q = shapely.line_interpolate_point(l, shapely.line_locate_point(l, shapely.points(x, y))); return graded(shapely.get_x(q), shapely.get_y(q))
def decked(x, y):
    p = np.stack([np.asarray(x) - O0[0], np.asarray(y) - O0[1]], -1); e, f = p @ E0, p @ F0; k = np.clip((e - 20.) / 1.5, 0, 1) * (1 - np.clip((f - .4) / 5, 0, 1)); return DECK + k * (onto(ROOF.exterior.coords[1:9], x, y) - DECK)
LOW = Polygon([*FACE, (-134.03, 71.25), (-131.3, 61.52)])
def pieces(own):
    """[(outline, road level as a function)]: Largo and street, strip behind the wall, passage under the deck, deck."""
    e0, e1, d = PASS; return [(region(own), level(own)), (Polygon([*WALL, *BACK[::-1]]).buffer(0), lambda x, y: onto(BACK, x, y)), (ROOF.intersection(Polygon([ef(e0, -1), ef(e1, -1), ef(e1, d), ef(e0, d)])), lambda x, y: onto([ef(e0, 0), ef(e1, 0)], x, y)), (max(shapely.get_parts(unary_union([ROOF, LOW]).buffer(.02).buffer(-.02)), key=lambda g: g.area), decked)]
def outline(own): return unary_union([ZONE, *[g for g, _ in pieces(own)[1:]]])
@functools.cache
def setts():
    m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'], m['K']; c = X.mean(1); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); k = [plan.KINDS.index(q) for q in ('asphalt', 'sett', 'tram', 'lane')]
    ok = (c[:, 0] > -175) & (c[:, 0] < -60) & (c[:, 1] > -5) & (c[:, 1] < 90) & (np.abs(n[:, 2]) > .3 * np.linalg.norm(n, axis=1)) & np.isin(K, k); return unary_union(shapely.buffer(shapely.polygons(X[ok][..., :2]), .01)).buffer(-.01)
def raised(own): return region(own).difference(setts())
def ground(own, light=False):
    """Triangles in the form of cache/floor.npz. Road where the simple city has it; the rest is pavement, .12 higher as there."""
    import triangle; out = []; LAB = floor.L
    over = [] if light else [('slab', Polygon([by(-1, 3.2), by(29, 3.2), by(29, 7.2), by(-1, 7.2)])), ('slab', Polygon([(-109.6, 13), (-108.9, 13), (-109.5, 46.4), (-107.9, 46.4), (-107.9, 47.6), (-110.4, 47.6)])), ('dark', Polygon([(-114.1, 52.), (-110.2, 52.), (-110.1, 56.6), (-114., 56.6)])), ('dark', Polygon([(-117.2, 47.5), (-116.2, 47.5), (-114.9, 55.), (-115.9, 55.)]))]
    for n, (g, high) in enumerate(pieces(own)):                                            # the city's roads run under the deck, not over it
        road = setts().intersection(g if n < 3 else g.intersection(Polygon([ef(20.5, -2), ef(33, -2), ef(33, 30), ef(20.5, 30)]))).buffer(-.1).buffer(.1); road = unary_union([q for q in shapely.get_parts(road) if q.area > 3]); road = road.convex_hull.intersection(g) if n == 3 else road; pave = g.difference(road);      # the deck's road ends blind: without the teeth of the city's triangles
        lay = [(k, q.intersection(pave)) for k, q in over if n == 0] + ([] if light else [('kerb', road.buffer(.3).intersection(pave).buffer(0))])
        lines = shapely.segmentize(shapely.set_precision(unary_union([g.boundary, road.boundary, *[q.boundary for _, q in lay]]).simplify(.03), .01), .5 if n == 3 else 1); c, i = shapely.get_coordinates(shapely.get_parts(lines), return_index=True); S = np.stack([c[:-1], c[1:]], 1)[i[1:] == i[:-1]]; q = np.all(np.abs(S[..., 1] - 5) < .02, 1); M = S.mean(1, keepdims=True); S = np.concatenate([S[~q], np.concatenate([S[q, :1], M[q]], 1), np.concatenate([M[q], S[q, 1:]], 1)])      # half as long on the seam with Carmo at y 5: the street bends there within a metre
        V, I = np.unique(np.round(S.reshape(-1, 2), 3), axis=0, return_inverse=True); I = I.reshape(-1, 2); I = I[I[:, 0] != I[:, 1]]; x0, y0, x1, y1 = g.bounds; step = 5 if light else 4.; G = np.stack(np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)), -1).reshape(-1, 2); G = G[shapely.contains_xy(g.buffer(-.4), *G.T)]
        r = triangle.triangulate(dict(vertices=np.r_[V, G], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; c = v[f].mean(1); ok = shapely.contains_xy(g, *c.T); f, c = f[ok], c[ok]; e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; f = np.where((e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0)[:, None], f[:, ::-1], f)
        up = shapely.contains_xy(pave, *c.T); k = np.where(up, LAB['field'], LAB['sett'])
        for a, q in lay: k[shapely.contains_xy(q, *c.T)] = LAB[a]
        z0 = high(*v.T); e = .5; slope = np.stack([high(v[:, 0] + e, v[:, 1]) - high(v[:, 0] - e, v[:, 1]), high(v[:, 0], v[:, 1] + e) - high(v[:, 0], v[:, 1] - e)], -1); edges = {(a, b): t for t, q in enumerate(f) for a, b in zip(q, np.roll(q, -1))}; W = []
        for (a, b), t in edges.items():                                                    # kerb faces
            o = edges.get((b, a))
            if up[t] and o is not None and not up[o]: W.append([[*v[a], z0[a] + KERB], [*v[a], z0[a]], [*v[b], z0[b]], [*v[b], z0[b] + KERB]])
        q = v[f]; size = np.select([k == LAB['field'], k == LAB['dark'], k == LAB['slab']], [3., 3., 4.8], 2.)[:, None, None]; uv = q / size; m = k == LAB['slab']; uv[m] = np.stack([q[m] @ N1, q[m] @ D1], -1) / 4.8
        out.append(dict(xy=q, z=z0[f] + KERB * up[:, None], k=k, uv=uv, slope=slope[f], walls=np.array(W).reshape(-1, 4, 3), wk=np.full(len(W), LAB['kerb'])))
    return {k: np.concatenate([o[k] for o in out]) for k in out[0]}
def check(own):
    """Our ground against the simple city's along every open edge: as its mesh lies now, and as it will lie once far/build.py has cut it along our outline (then every corner on the line has the height of graded)."""
    m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'], m['K']; c = X.mean(1); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ok = (c[:, 0] > -175) & (c[:, 0] < -55) & (c[:, 1] > -20) & (c[:, 1] < 100) & (np.abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1)); X = X[ok]; T = shapely.STRtree(shapely.polygons(X[..., :2]))
    d = ground(own); U = shapely.STRtree(shapely.polygons(d['xy'])); Z = np.dstack([d['xy'], d['z']]); worst, cut, S = {}, {}, setts()
    def at(t, X, p, near):
        z = []
        for i in t.query(shapely.Point(p), 'intersects'):
            a, b, c = X[i]; M = np.array([b[:2] - a[:2], c[:2] - a[:2]]).T
            if abs(np.linalg.det(M)) > 1e-6: u, v = np.linalg.solve(M, np.array(p) - a[:2]); z.append(a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]))
        return min(z, key=lambda q: abs(q - near)) if z else None
    for name, line, inward in (('street, y 5', [(-76.1, 5.), (-69.8, 5.)], (0, .06)), ('mouth of the Largo', FOOT[:3], None), ('behind the wall', BACK, None), ('passage', [ef(2.4, 0), ef(18.8, 0)], None), ('deck', [ef(21.6, 0), ef(31, 0)], None)):
        l = LineString(line)
        for s in np.arange(.3, l.length - .3, .5):
            a, b = (np.array(l.interpolate(s + q).coords[0]) for q in (-.05, .05)); t = (b - a) / np.linalg.norm(b - a); r = np.array([-t[1], t[0]]) * .06; p = np.array(l.interpolate(s).coords[0]); near = 15.5 if name == 'deck' else 9.3 if name == 'passage' else float(graded(*p[:, None])[0])
            for g in (1, -1):
                o, w = at(U, Z, p + r * g, near), at(T, X, p - r * g, near)
                q = p + r * g / 6; e = at(U, Z, q, near)      # 1 cm inside
                if e is not None and shapely.contains_xy(outline(own), *(p + r * g)) and S.boundary.distance(shapely.Point(p)) > .4: cut.setdefault(name, []).append(abs(e - float(graded(*q[:, None])[0]) - KERB * (not shapely.contains_xy(S, *q))))
                if o is not None and w is not None and shapely.contains_xy(outline(own), *(p + r * g)) and not shapely.contains_xy(outline(own), *(p - r * g)): worst.setdefault(name, []).append((round(abs(o - w), 3), *np.round(p, 1)))
    for k, v in worst.items(): v.sort(); print('seam', k, len(v), 'points, median', v[len(v) // 2][0], 'worst', *v[-3:])
    print('after far/ is built again, at most', {k: round(max(v), 3) for k, v in cut.items()}); assert max(map(max, cut.values())) < .02; return worst
# ---------------------------------------------------------------- street things: shapes into largo.glb, so they come and go with it; the rest into things.json
def tops(own):
    f, up = level(own), raised(own); shapely.prepare(up); return lambda p: float(f(*p)) + KERB * bool(shapely.contains_xy(up, *p))
def trees():
    """Horse chestnuts along the plank walk, half grown (photo 1396; laser: tops 3 to 3.5 m over the Largo in 2024, 5 m drawn): x, y, z, size."""
    own = plan.plan()['region']; t = tops(own); return [[*np.round(by(s, 5.2), 2).tolist(), round(t(by(s, 5.2)), 2), .36 + .03 * (i % 3)] for i, s in enumerate((3., 8.5, 14., 19.5, 25.))]
def furniture():
    """-> shapes, how many of their faces the far version keeps, floor to walk on, walls, posts, stock places, café pieces."""
    from shapes import Mesh, box, tube
    own = plan.plan()['region']; f, t = level(own), tops(own); m, go, W, P = Mesh(), Mesh(), [], []; r = np.random.default_rng(1160)
    a, b, c, d = (np.array(q) for q in STAIR); lo, hi = f(*((a + d) / 2)) + 0., f(*((b + c) / 2)) + KERB; lo, hi = float(lo), float(hi); n = round((hi - lo) / .16); at = lambda k: (a + (b - a) * k, d + (c - d) * k)
    for i in range(n):
        (p, q), (u, v), z = at(i / n), at((i + 1) / n), lo + (hi - lo) * (i + 1) / n; m.add([(*q, z - .3), (*p, z - .3), (*p, z), (*q, z)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'block'); m.add([(*q, z), (*p, z), (*u, z), (*v, z)], [[0, 1, 2, 3]], 'block')
    go.add([(*d, lo), (*a, lo), (*b, hi), (*c, hi)], [[0, 1, 2, 3]], 'stone'); g = (d - a) / np.linalg.norm(d - a) * .3; top = lambda k: lo + (hi - lo) * k + .35      # the cheek towards the Largo
    p, q = d, c; m.add([(*p, lo - .6), (*q, lo - .6), (*q, top(1)), (*p, top(0)), (*(p + g), lo - .6), (*(q + g), lo - .6), (*(q + g), top(1)), (*(p + g), top(0))], [[0, 3, 2, 1], [4, 5, 6, 7], [3, 7, 6, 2], [0, 4, 7, 3], [1, 2, 6, 5], [1, 2, 3, 0], [7, 6, 5, 4], [2, 6, 7, 3]], 'block'); W.append([*(p + g / 2), *(q + g / 2), lo - 2, hi + 1])
    rail = [(*(p + g / 2 + (q - p) * k), top(k) + h) for h in (.75,) for k in (0, 1)]; tube(m, rail, .025, 'black', 6); [tube(m, [(*(p + g / 2 + (q - p) * k), top(k) - .05), (*(p + g / 2 + (q - p) * k), top(k) + .75)], .02, 'black', 5) for k in (0, .5, 1)]
    e = np.array(BED.exterior.coords)[:-1]; e = e if BED.exterior.is_ccw else e[::-1]; inn = np.array(BED.buffer(-.28, join_style='mitre').exterior.coords)[:-1]; inn = np.array([inn[np.hypot(*(inn - p).T).argmin()] for p in e])      # planter: stone edge, earth, stakes with cut-back saplings
    for i in range(4):
        cuts = np.linspace(0, 1, 13 if np.linalg.norm(e[(i + 1) % 4] - e[i]) > 5 else 2); A_, B_, C_, D_ = e[i], e[(i + 1) % 4], inn[i], inn[(i + 1) % 4]
        for k0, k1 in zip(cuts, cuts[1:]):
            p, q, u, v = A_ + (B_ - A_) * k0, A_ + (B_ - A_) * k1, C_ + (D_ - C_) * k0, C_ + (D_ - C_) * k1; zp, zq = float(f(*p)) + .52, float(f(*q)) + .52
            m.add([(*p, zp - .9), (*q, zq - .9), (*q, zq), (*p, zp)], [[0, 1, 2, 3]], 'block'); m.add([(*p, zp), (*q, zq), (*v, zq), (*u, zp)], [[0, 1, 2, 3]], 'block'); m.add([(*v, zq - .4), (*u, zp - .4), (*u, zp), (*v, zq)], [[0, 1, 2, 3]], 'block')
        W.append([*A_, *B_, float(f(*A_)) - 2, float(f(*A_)) + 1.2])
    ys = np.linspace(14.3, 45.2, 15); side = lambda y, w: (np.interp(y, (14, 45.5), (-108.9 + .28 + w, -109.5 + .28 + w)), y)
    for y0, y1 in zip(ys, ys[1:]): z0, z1 = (float(f(*side(y, .5))) + .40 for y in (y0, y1)); m.add([(*side(y0, -.02), z0), (*side(y0, 1.06), z0), (*side(y1, 1.06), z1), (*side(y1, -.02), z1)], [[0, 1, 2, 3]], 'soil')
    solid = len(m.f)                                                                      # from far away: stair and planter only
    for y in np.arange(16, 45, 2.6):
        x = side(y, .52)[0]; z = float(f(x, y)) + .38; h = r.uniform(1.7, 2.6); tube(m, [(x, y, z), (x + r.normal(0, .06), y, z + h * .5), (x + r.normal(0, .1), y + r.normal(0, .1), z + h)], [.055, .05, .035], 'bark', 6)
        for a_ in r.uniform(0, math.tau, 5): q = z + h * r.uniform(.72, 1.); tube(m, [(x, y, q), (x + .28 * math.cos(a_), y + .28 * math.sin(a_), q + .12), (x + .42 * math.cos(a_), y + .42 * math.sin(a_), q + .45)], [.03, .024, .01], 'bark', 4)
        for g_ in (-.3, .3): tube(m, [(x, y + g_, z), (x, y + g_, z + 1.35)], .03, 'board', 5)
        tube(m, [(x, y - .3, z + 1.2), (x, y + .3, z + 1.2)], .025, 'board', 4)
    for s in np.arange(-.5, 28.5, .2):                                                    # plank walk under the trees
        q = [by(s, 4.35), by(s, 6.1), by(s + .18, 6.1), by(s + .18, 4.35)]; z = [t(p) + .03 for p in q]; m.add([(*p, h) for p, h in zip(q, z)], [[0, 1, 2, 3]], 'board')
    line = raised(own).buffer(-.35).boundary                                              # thin posts along the parking lane
    for y in np.arange(9., 68, 2.4):
        c = LineString([(-107.2, y), (-104., y)]).intersection(line); c = [q for q in shapely.get_parts(c) if q.geom_type == 'Point']
        if c: x = max(q.x for q in c); z = t((x, y)); tube(m, [(x, y, z - .05), (x, y, z + .92)], .045, 'black', 7, True); P.append([round(x, 2), round(y, 2), .06])
    def lantern(p, z):
        from mesh import lathe
        lathe(m, [(.17, -.05), (.17, .12), (.11, .2), (.10, .7), (.13, .74), (.065, .85), (.05, 3.35), (.09, 3.4), (.03, 3.46)], (*p, z), 'black', 10); lathe(m, [(.10, 3.5), (.19, 3.98)], (*p, z), 'lamp', 6); lathe(m, [(.22, 3.98), (.20, 4.04), (.08, 4.2), (.05, 4.3), (.01, 4.38)], (*p, z), 'black', 6); P.append([round(p[0], 2), round(p[1], 2), .16])
    for s in (4., 15., 26.): p = by(s, -.95); lantern(p, float(onto(BACK, [p[0]], [p[1]])[0]) + KERB)
    lantern((-103.0, 72.4), t((-103.0, 72.4))) if raised(own).contains(shapely.Point(-103., 72.4)) else None
    S = dict(block=[[*np.round(q, 2).tolist(), round(t(q), 3), round(math.degrees(math.atan2(D1[1], D1[0])) + 90, 1)] for q in (by(-3.2, 5.2), by(1., 7.0), by(11.2, 7.), by(22.2, 7.), by(28.6, 5.4))], bollard=[])
    west = raised(own).buffer(-.35).boundary
    for y in np.arange(9., 67, 2.6):
        c = [q for q in shapely.get_parts(LineString([(-76.3, y), (-72.5, y)]).intersection(west)) if q.geom_type == 'Point']
        if c: x = max(q.x for q in c); S['bollard'].append([round(x, 2), round(y, 2), round(t((x, y)), 3), 0.])
    hexa = lambda h: [round(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4, 3) for i in (0, 2, 4)]; cafe = []; a0 = math.atan2(D1[1], D1[0])
    def put(k, p, a, c='ffffff'): cafe.append([k, round(p[0], 2), round(p[1], 2), round(t(p), 3), round(a, 3), hexa(c)])
    for s in (6.2, 11.6, 17.0, 22.4):
        q = by(s, 2.4); put('parasol', q, a0, 'd8d0bc'); P.append([round(q[0], 2), round(q[1], 2), .12])
        for ds, n_ in ((-1.1, 1.8), (1.1, 1.9), (-1.2, 7.9), (1.2, 8.)):
            q = by(s + ds, n_); a_ = a0 + r.normal(0, .05); put('table', q, a_); P.append([round(q[0], 2), round(q[1], 2), .42])
            for g_ in (-1, 1): put('chair', np.array(q) + np.array([math.cos(a_ + math.pi / 2), math.sin(a_ + math.pi / 2)]) * g_ * r.uniform(.6, .72), a_ + (math.pi if g_ > 0 else 0) + r.normal(0, .2), '2b2d30')
    # what one bumps into: the wall with its railing, the arcade, the passage's three sides, the deck's edge, the closed west end
    zb = lambda p: float(onto(BACK, [p[0]], [p[1]])[0])
    for a, b in zip(WALL, WALL[1:]): W.append([*a, *b, 2., max(zb(a), zb(b)) + 1.2])
    W.append([*WALL[0], *BACK[0], 3., zb(WALL[0]) + 1.2]); e0, e1, d = PASS; q = [ef(e0, 0), ef(e0, d), ef(e1, d), ef(e1, 0)]; W += [[*u, *v, 5., LINTEL] for u, v in zip(q, q[1:])]; W += [[*ef(0, 0), *q[0], 3., LINTEL], [*q[3], *ef(20.3, 0), 5., LINTEL]]
    W += [[*a, *b, -2., 17.2] for a, b in zip(FACE, FACE[1:])] + [[*ef(0, .1), *ef(20.3, .1), LINTEL, 17.2], [*ef(31.7, -.3), *ROOF.exterior.coords[10], 10., 30.]]; W.append([-122.3, 74.37, -134.03, 71.25, 3., 30.])
    P += [[*np.round(ef(e, .45), 2).tolist(), .2, DECK - .3, 24.] for e in COLS]; return m, solid, go, W + [[c, d, a, b, z0, z1] for a, b, c, d, z0, z1 in W], P, S, cafe
COLS = (1.7, 9.2, 16.7, 24.2, 31.)
# ---------------------------------------------------------------- the built edges
ST = 'station_dressed'
LOOKS = dict(ashlar=dict(c=HERE / 'tex/flank_c.webp', n=HERE / 'tex/flank_n.webp', rough=.8), dressed=dict(c=HERE / f'tex/{ST}_c.webp', n=HERE / f'tex/{ST}_n.webp', rough=.75), lime=dict(c=HERE / 'tex/largo_lime_c.webp', rough=.92), plaster=dict(c=HERE / 'tex/largo_yellow_c.webp', rough=.92),
             wine=dict(col=(.060, .010, .013), rough=.5), black=dict(col=(.03, .032, .034), rough=.5), sheet=dict(col=(.27, .28, .26), rough=.6), cover=dict(col=(.30, .27, .24), rough=.75), dark=dict(col=(.030, .030, .030), rough=.8), glass=dict(col=(.030, .036, .040), rough=.08), cloth=dict(col=(.50, .47, .40), rough=.9))
def paint():
    """Whitewash with run-off, patches and a dirty foot (photos 1160, 1396); the yellow plaster of the house's low wing. u repeats every 12 m, v is the height of the wall."""
    from PIL import Image; r = np.random.default_rng(1160); h, w = 512, 1024
    def cloud(sy, sx, seed): return (lambda a: (a - a.mean()) / a.std())(nd.gaussian_filter(np.random.default_rng(seed).normal(size=(h, w)), (sy, sx), mode=('nearest', 'wrap')))
    v = np.linspace(1, 0, h)[:, None]; run = np.clip(cloud(60, 1.6, 1) * .5 + cloud(30, 5, 2) * .5, 0, None) * np.clip(v * 1.6 - .2, 0, 1); foot = np.clip((.22 + .06 * cloud(4, 30, 3) - v) / .22, 0, 1); spot = np.clip(cloud(16, 20, 4) - 1.1, 0, 1); fine = cloud(1.2, 1.2, 5) * .012 + cloud(12, 18, 6) * .02
    for name, base, dirt in (('lime', (.80, .78, .73), (.40, .36, .30)), ('yellow', (.80, .68, .42), (.42, .34, .22))):
        k = np.clip(run * .34 + foot * .45 + spot * .30, 0, .8)[..., None]; c = np.array(base) * (1 - k) + np.array(dirt) * k; c = c * (1 + fine[..., None]); s = np.where(c > .0031308, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055, c * 12.92); Image.fromarray((s * 255).clip(0, 255).astype('u1')).save(HERE / f'tex/largo_{name}_c.webp', quality=88)
def build(far=False):
    """-> items for glb.save."""
    import dry, kit, square      # noqa: F401  (dry: stand-ins for Blender's modules)
    from shapes import Mesh, box, tube, slab, pane, sweep, ogive, run as run_
    run = lambda *a: run_(*a, step=99)
    from mesh import lathe
    kit.FAR = far; own = plan.plan()['region']; f = level(own); M = Mesh(); few = lambda a, b: b if far else a
    def put(src, a, b):
        a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); n = np.array([d[1], -d[0]]); q = Mesh(); q.join(src); q.v = [(a[0] + d[0] * u + n[0] * o, a[1] + d[1] * u + n[1] * o, z) for o, u, z in src.v]; M.join(q)
    def bar(p, q, w, h, mat, up=(0, 0, 1)):                                                # square bar between two points in the city
        p, q = np.array(p, float), np.array(q, float); t = (q - p) / np.linalg.norm(q - p); s = np.cross(t, up); s = s / np.linalg.norm(s) if np.linalg.norm(s) > .01 else np.array([1., 0, 0]); u = np.cross(s, t); c = [s * a * w / 2 + u * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; M.add([p + k for k in c] + [q + k for k in c], [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4][::-1] for i in range(4)], mat)
    arch = lambda c, w, z0, zs, g=0.: ogive(c, w, z0, zs, zs + w / 2, few(9, 3), g)
    ROLL = [(0, -.62), (.05, -.02), (.05, .10), (.13, .15), (.20, .10), (.23, .02), (.28, .07), (.34, .09), (.39, .0)] if not far else [(0, -.62), (.05, .1), (.34, .09), (.39, 0)]; ROLL = ROLL[::-1]      # round mouldings of the arcade (photo 584)
    def window(m, h, c, w, z0, zs, bars=True, deep=.66, mat='wine', curtain=False):        # red frame, fanlight, dark pane
        pane(m, h, [], -deep, 'glass')
        if curtain and not far: m.add([(-deep + .004, c - w * .46, z0 + .1), (-deep + .004, c + w * .46, z0 + .1), (-deep + .004, c + w * .46, zs - .1), (-deep + .004, c - w * .46, zs - .1)], [[0, 1, 2, 3]], 'cloth')
        o0, o1 = -deep, -deep + .08; t = .07
        for u in ((c - w / 2, c - w / 2 + t), (c + w / 2 - t, c + w / 2), (c - t / 2, c + t / 2)): box(m, o0, o1, *u, z0, zs, mat)
        for z in (z0, zs - t / 2) + ((z0 + (zs - z0) * .5,) if bars else ()): box(m, o0, o1, c - w / 2, c + w / 2, z, z + t, mat)
        if not far:
            sweep(m, arch(c, w, zs, zs, -.005)[1:-1], [(-.08, o0), (0, o0), (0, o1), (-.08, o1)], mat); [tube(m, [(o1 - .02, c, zs), (o1 - .02, c + w * .48 * math.cos(a), zs + w * .48 * math.sin(a))], .018, mat, 4) for a in np.linspace(0, math.pi, 7)[1:-1]]; tube(m, [(o1 - .02, c + w * .24 * math.cos(a), zs + w * .24 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .016, mat, 4)
    def big(m, c, w, z0, zs, sill=True, jamb=True):
        h = arch(c, w, z0, zs); sweep(m, arch(c, w, zs - (.1 if not jamb else 0), zs)[1:-1] if not jamb else h, ROLL, 'dressed', smooth=not far, size=2.4)
        if not sill: m.add([(-.68, c - w / 2, z0), (.02, c - w / 2, z0), (.02, c + w / 2, z0), (-.68, c + w / 2, z0)], [[0, 1, 2, 3]], 'dressed')      # threshold: the ground ends at the wall's face
        if sill: box(m, -.62, .16, c - w / 2 - .42, c + w / 2 + .42, z0 - .16, z0, 'dressed')
        if not far:
            for g in (-1, 1): lathe(m, [(.03, -.30), (.10, -.16), (.17, 0.), (.19, .05), (.12, .09), (.02, .1)], (.06, c + g * (w / 2 + .22), zs - .05), 'dressed', 8)      # knob where the arch springs
        return h
    STRING = [(0, 8.1), (.10, 8.2), (.16, 8.42), (.30, 8.55), (.30, 8.70), (.0, 8.95)]; LEDGE = [(0, 15.2), (.10, 15.28), (.14, 15.42), (.34, 15.56), (.36, 15.66), (.05, 16.0), (0, 16.05)]; TOP = [(0, 21.6), (.12, 21.75), (.18, 22.0), (.42, 22.2), (.44, 22.35), (.1, 22.6)]
    def front(a, b, lower, upper, top, low, extra=None):                                  # stone front with two rows of arches: [(middle, width, foot, springing)]
        m = Mesh(); l = math.dist(a, b); H = []
        for row, sill in ((lower, False), (upper, True)):
            for q in row: h = big(m, *q, sill=sill); window(m, h, *q, bars=not sill, curtain=sill and q[1] > 1.3); H.append(h)
        extra and extra(m, H); slab(m, [(0, low), (l, low), (l, top), (0, top)], H, -.3, 0, 'ashlar', edge='dressed', back=False); run(m, STRING, 0, l, 'dressed'); run(m, LEDGE, 0, l, 'dressed'); return m
    z0 = lambda p: float(f(*p)) + KERB
    # arcade under the deck, and its low parapet
    def parapet(m, l): box(m, -.40, .0, 0, l, 15.5, 16.62, 'ashlar'); run(m, [(-.5, 16.55), (.10, 16.55), (.12, 16.66), (-.2, 16.86), (-.5, 16.8)], 0, l, 'dressed'); box(m, -.41, -.40, 0, l, 15.4, 16.6, 'ashlar', back=True)
    for i, (a, b) in enumerate(zip(FACE, FACE[1:])):
        l = math.dist(a, b); g = min(z0(np.array(a) + (np.array(b) - a) * t + [.4, 0]) for t in (.1, .5, .9)); m = front(a, b, [(u, 2.1, g + .02, 6.0) for u in (2.5, 6.7, 10.9)] if i == 0 else [(l / 2, 1.25, g + .02, 6.0)], [(u, 1.9, 9.75, 12.4) for u in (2.5, 6.7, 10.9)] if i == 0 else [(l / 2, 1.1, 9.75, 12.3)], 15.6, 3.); parapet(m, l)
        if i == 0:
            for u in (.32, 4.6, 8.8, 13.0): box(m, 0, .22, u - .3, u + .3, 3., 8.1, 'dressed', .05); box(m, 0, .34, u - .38, u + .38, 3., g + .7, 'dressed', .08)
        put(m, a, b)
    # the station's side up to station.py's corner section
    def ogee(m, H):
        def add(c, w, a, b):
            H.append(h := [(c + w / 2, a), (c + w / 2, b), (c - w / 2, b), (c - w / 2, a)]); pane(m, h, [], -.34, 'glass'); [box(m, -.34, -.26, *u, a, b, 'wine') for u in ((c - w / 2, c - w / 2 + .07), (c + w / 2 - .07, c + w / 2), (c - .04, c + .04))]; [box(m, -.34, -.26, c - w / 2, c + w / 2, z, z + .07, 'wine') for z in (a, b - .07, b - .6)]; e = w / 2 + .12; H_ = [(c + e, a + .9), (c + e, b + .02), (c + e * .72, b + .36), (c + e * .30, b + .46), (c + .04, b + .85), (c - .04, b + .85), (c - e * .30, b + .46), (c - e * .72, b + .36), (c - e, b + .02), (c - e, a + .9)]
            sweep(m, H_, [(.2, 0), (.17, .12), (.08, .16), (0, .10), (0, 0)], 'dressed', size=2.4); sweep(m, h, [(.10, 0), (.10, .04), (0, .04), (0, -.3)], 'dressed', size=2.4); box(m, -.3, .14, c - w / 2 - .2, c + w / 2 + .2, a - .12, a, 'dressed')
        for q in ogee.at: add(*q)
    rows = [([(3.5, 2.1, 0, 6.0), (8.0, 2.1, 0, 6.0), (12.5, 2.1, 0, 6.2)], [(3.5, 2.1, 9.75, 12.4), (8.0, 2.1, 9.75, 12.4), (12.5, 2.1, 9.75, 12.4)], [(3.5, 1.3, 16.35, 19.2), (8.0, 1.15, 17., 19.2), (12.5, 1.15, 17., 19.2), (16.7, 1.15, 17., 19.2)]), ([(2.6, 1.0, 0, 5.6)], [(2.6, 1.05, 9.9, 12.2)], [(2.6, 1.0, 17., 19.2)])]
    for (a, b), (lo, hi, tp) in zip(zip(SOUTH, SOUTH[1:]), rows):
        l = math.dist(a, b); ogee.at = tp; q = lambda u: z0(np.array(a) + (np.array(b) - a) * u / l + [.1, -.5]); lo = [(u, w, (max if u < 11 else min)(q(u - .5), q(u + .5)) + .02, zs) for u, w, _, zs in lo]
        if b == SOUTH[2]: lo = [(u, w, 4.0, zs) for u, w, _, zs in lo]                      # a window over the falling street, not a door
        m = front(a, b, lo, hi, 23.6, .2, ogee); run(m, TOP, 0, l, 'dressed'); run(m, [(-.45, 23.5), (.08, 23.5), (.1, 23.62), (-.2, 23.8), (-.45, 23.75)], 0, l, 'dressed'); box(m, -.4, -.02, 0, l, 22.6, 23.55, 'ashlar', back=True); put(m, a, b)
    # retaining wall: whitewash over a stone foot, arches where it is high enough, coping, red railing
    zb = lambda p: float(onto(BACK, [p[0]], [p[1]])[0]) + KERB
    def railing(p, q, zp, zq):
        n = max(1, round(math.dist(p, q) / 1.65)); at = lambda k, h: (*(np.array(p) + (np.array(q) - p) * k), zp + (zq - zp) * k + h)
        for h in (.08, .98): bar(at(0, h), at(1, h), .05, .05, 'wine')
        for i in range(n + 1): bar(at(i / n, -.05), at(i / n, 1.06), .055, .055, 'wine')
        if not far:
            for i in range(n):
                a, b = i / n, (i + 1) / n; bar(at(a, .08), at(b, .98), .03, .03, 'wine'); bar(at(a, .98), at(b, .08), .03, .03, 'wine'); c = np.array(at((a + b) / 2, .53)); t = np.array([*(np.array(q) - p), 0]) / math.dist(p, q); s = [c + t * .11 * math.cos(k) + np.array([0, 0, .11 * math.sin(k)]) for k in np.arange(7) * math.tau / 6]; [bar(u, v, .03, .03, 'wine') for u, v in zip(s, s[1:])]
    for i, (a, b) in enumerate(zip(WALL, WALL[1:])):
        m = Mesh(); l = math.dist(a, b); ta, tb = zb(a) + .06, zb(b) + .06; low = min(z0(np.array(p) + N1 * .5) for p in (a, b)) - .8; hgt = lambda u: ta + (tb - ta) * u / l; H = []
        for u, w in ([(l - 1.75, 2.4), (l - 5.6, 2.3), (l - 9.3, 2.1), (l - 12.8, 1.9)] if l > 14 else []):
            g = z0(np.array(a) + (np.array(b) - a) * u / l + N1 * .4); zs = min(hgt(u) - .75 - w / 2, 6.4); h = big(m, u, w, g + .02, zs, sill=False); window(m, h, u, w, g + .02, zs, mat='black'); H.append(h); [box(m, 0, .16, u + e * (w / 2 + .32) - .2, u + e * (w / 2 + .32) + .2, g - .3, zs - .1, 'dressed', .04) for e in (-1, 1)]
        if l > 14: u = 1.2; g = z0(np.array(a) + (np.array(b) - a) * u / l + N1 * .4); h = [(u + .4, g + .3), (u + .4, g + 1.9), (u - .4, g + 1.9), (u - .4, g + .3)]; H.append(h); pane(m, h, [], -.12, 'wine')      # the small iron door (photo 1160: green)
        slab(m, [(0, low), (l, low), (l, tb), (0, ta)], H, -.3, 0, 'lime', edge='dressed', back=False)
        cut = sorted((h[-1][0] - .55, h[0][0] + .55) for h in H); u0 = 0.
        for c, d in [*cut, (l, l)]:
            if c > u0 + .05: g0, g1 = (z0(np.array(a) + (np.array(b) - a) * np.clip(u, .2, l - .2) / l + N1 * .4) + .5 for u in (u0, c)); m.add([(.06, u0, low), (.06, c, low), (.06, c, g1), (.06, u0, g0), (0, u0, g0 + .04), (0, c, g1 + .04)], [[0, 1, 2, 3], [3, 2, 5, 4]], 'dressed')
            u0 = d
        C = [(-.46, 0), (.10, 0), (.12, .10), (.06, .16), (-.46, .16)]; m.add([(o, 0, ta + h - .02) for o, h in C] + [(o, l, tb + h - .02) for o, h in C], [[k, k + 5, (k + 1) % 5 + 5, (k + 1) % 5] for k in range(5)] + [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]], 'dressed'); put(m, a, b)
        n = np.array([(b[1] - a[1]) / l, -(b[0] - a[0]) / l]) * -.2; railing(tuple(a + n), tuple(b + n), ta + .14, tb + .14)
    a, b = np.array(WALL[0]), np.array(BACK[0]); M.add([(*a, 2.8), (*b, 2.8), (*b, zb(a) + .2), (*a, zb(a) + .2)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'lime'); railing(tuple(a), tuple(b), zb(a) + .12, zb(a) + .12)
    # south side under the deck: beam over the road's turn, piers, the passage behind it
    e0, e1, d = PASS; m = Mesh(); X = 31.7; q = lambda e: X - e      # the front runs from west to east: u = 31.7 - e
    slab(m, [(q(20.4), 5.), (q(0), 5.), (q(0), 15.6), (q(20.4), 15.6)], [[(q(e0), 5.01), (q(e0), LINTEL), (q(e1), LINTEL), (q(e1), 5.01)]], -.5, 0, 'ashlar', edge='dressed', back=False); run(m, LEDGE, q(20.4), q(0), 'dressed'); box(m, -.4, 0, q(20.4), q(0), 15.55, 15.95, 'dressed', back=True); put(m, ef(X, 0), ef(0, 0)); railing(ef(20.3, .2), ef(.2, .2), 15.95, 15.95)
    c = [(*ef(e, g), z) for z in (4., LINTEL) for e, g in ((e0, 0), (e0, d), (e1, d), (e1, 0))]; M.add(c, [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3]], 'lime'); M.add(c[4:], [[0, 3, 2, 1]], 'sheet')
    # deck: the red steel roof on five posts (photos 584, 586): ribbed sheet, lattice girders along the eaves and gables
    ridge, eave = 27.7, 23.7; zr = lambda g: eave + (ridge - eave) * (1 - abs(g - 12.) / 12.2); P3 = lambda e, g, h=0.: (*ef(e, g), zr(g) + h); x0, x1 = 1.4, 31.9
    for g0, g1 in ((-.5, 12.), (12., 24.3)):
        M.add([P3(x0, g0), P3(x1, g0), P3(x1, g1), P3(x0, g1)], [[0, 3, 2, 1], [0, 1, 2, 3]], 'cover'); M.add([P3(x0, g0, -.10), P3(x1, g0, -.10), P3(x1, g1, -.10), P3(x0, g1, -.10)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'sheet')
        for e in ([] if far else np.arange(x0 + .4, x1, .8)): bar(P3(e, g0, -.13), P3(e, g1, -.13), .10, .05, 'sheet')
        for t in (.05, .35, .65, .95): g = g0 + (g1 - g0) * t; bar(P3(x0, g, -.25), P3(x1, g, -.25), .12, .2, 'wine')
    def lattice(p, q, low, n, h=1.35):                                                     # p, q: ends of the upper chord; low(t): height of the lower one under it
        p, q = np.array(p), np.array(q); at = lambda t, u: p + (q - p) * t - np.array([0, 0, low(t) * u])
        bar(at(0, 0), at(1, 0), .16, .16, 'wine'); bar(at(0, 1), at(1, 1), .14, .14, 'wine')
        for i in range(n): a, b = i / n, (i + 1) / n; bar(at(a, 0), at(b, 1), .06, .06, 'wine'); bar(at(a, 1), at(b, 0), .06, .06, 'wine')
        [bar(at(t, 0), at(t, 1), .10, .10, 'wine') for t in (0, .5, 1)]
    for g in (-.2, 24.): lattice(P3(x0, g, -.2), P3(x1, g, -.2), lambda t: 1.35, few(20, 4))
    for e in (x0 + .1, 9.2, 16.7, 24.2, x1 - .1): lattice(P3(e, -.2, -.3), P3(e, 12., -.3), lambda t: 1.3, few(8, 2)); lattice(P3(e, 12., -.3), P3(e, 24., -.3), lambda t: 1.3, few(8, 2))
    for e in COLS:
        for g in (.45, 23.6):
            p = ef(e, g); tube(M, [(*p, DECK - .1), (*p, DECK + .5)], .19, 'wine', few(10, 5)); tube(M, [(*p, DECK + .5), (*p, zr(g) - 1.4)], .13, 'wine', few(10, 5)); tube(M, [(*p, zr(g) - 2.), (*p, zr(g) - 1.5)], [.13, .24], 'wine', few(10, 5))
            for s in (-1, 1):
                if not far and x0 < e + s * 1.5 < x1: tube(M, [(*ef(e + s * 1.5 * (1 - math.cos(a)), g), zr(g) - 3.1 + 1.6 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)], .05, 'wine', 5)
    # west end of the deck: plain wall of the houses behind (nothing to see there on any photo)
    a, b = ef(31.9, -.3), tuple(ROOF.exterior.coords[10]); M.add([(*b, 14.), (*a, 14.), (*a, 24.), (*b, 24.)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'lime')
    # low wing in front of the block's middle houses: louvres, air conditioners (photos 584, 587)
    a, b = (-98.25, 48.8), (-98.33, 21.7); m = Mesh(); l = math.dist(a, b); T = 5.75; slab(m, [(0, 1.8), (l, 1.8), (l, T), (0, T)], [], -.3, 0, 'plaster', back=False); m.add([(0, 0, T), (0, l, T), (-3.2, l, T), (-3.2, 0, T)], [[0, 1, 2, 3]], 'cover'); run(m, [(0, T - .1), (.1, T - .08), (.12, T + .05), (-.25, T + .1)], 0, l, 'dressed')
    for u0, u1 in ((9.5, 11.6), (11.8, 14.), (14.2, 16.4), (16.6, 18.8), (19., 21.)): box(m, .0, .04, u0, u1, 4.35, 4.85, 'dark')
    box(m, .0, .05, .4, 8.6, 3.1, 5.3, 'sheet'); box(m, 0, .05, 22.6, 23.7, 2.9, 5.0, 'dark')
    for u in (6.5, 8.6, 12.3, 15.2, 19.): box(m, -1.5, -1.0, u - .5, u + .5, T, T + .8, 'sheet', .02, True)
    put(m, a, b); q, solid, *_ = furniture()
    if far: q.f, q.m, q.s, q.uv = q.f[:solid], q.m[:solid], q.s[:solid], {k: v for k, v in q.uv.items() if k < solid}
    M.join(q); M.v = [tuple(map(float, p)) for p in M.v]; square.SIZE.update(ashlar=7.2, dressed=2.4, lime=12., plaster=12.); I = square.items(M, 'largo')
    s = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(WALL, WALL[1:])])]; line = LineString(WALL)
    for i in I:                                                                           # wash and plaster: along the wall, and foot to top
        if i['mat'] in ('lime', 'plaster'):
            P = i['P']; x, y = P[..., 0], P[..., 1]; u = shapely.line_locate_point(line, shapely.points(x, y)) if i['mat'] == 'lime' else y; near = shapely.distance(line, shapely.points(x, y)) < .8; g = f(x.ravel(), y.ravel()).reshape(x.shape); hi = np.where(near, onto(BACK, x.ravel(), y.ravel()).reshape(x.shape) + .2, LINTEL if i['mat'] == 'lime' else 5.8); g = np.where(near | (i['mat'] == 'plaster'), g, 9.)
            i['uv'] = np.stack([np.where(near | (i['mat'] == 'plaster'), u, x + y) / 12, np.clip((P[..., 2] - g) / np.maximum(hi - g, .3), .01, .99)], -1)
    return I
if __name__ == '__main__':
    if '--laser' in sys.argv: laser(); sys.exit()
    own = plan.plan()['region']; w = check(own); bad = {k: v[-1] for k, v in w.items() if v[int(len(v) * .9)][0] > .02}; print('over 2 cm:', bad)
    if '--paint' in sys.argv or not (HERE / 'tex/largo_lime_c.webp').exists(): paint()
    from glb import save; from square import LOOK, small; LOOKS.update({k: LOOK[k] for k in ('block', 'soil', 'board', 'lamp')}, bark=dict(col=(.10, .085, .07), rough=.95))
    for far in (False, True): save(HERE / f"largo{'_far' * far}.glb", build(far), small(LOOKS, 256) if far else LOOKS)
