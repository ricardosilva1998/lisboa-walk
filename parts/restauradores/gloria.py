# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The foot of the Calçada da Glória, up past the first bend: its ground (added to the square's floor by floor.py) and the tracks, wires, poles and lower stop (square.py).
s = metres up the street from the foot of the tracks, u = metres to the left of it looking uphill (u < 0: the north side, where the stop is).
The ground beyond our square is flush with the simple city's (same height model, no kerb), so no edge has a step. No car yet: the lower one stands on the north track (u = -.68), s 2 to 10.5; keep that free."""
import functools, pathlib
import numpy as np, shapely
from shapely import LineString, Polygon, unary_union
import floor, plan
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
AXIS = np.array([(-193.8, 337.9), (-222.9, 326.9), (-238.7, 319.5), (-241.6, 317.1), (-249.4, 306.2), (-256., 296.7)])      # between the map's two tracks (ways 1378927509/10)
LINE = LineString(AXIS); END = LINE.length; TRACKS = (-.68, .68)
def at(s, u=0.):
    a, b = (np.array(LINE.interpolate(float(np.clip(v, 0, END))).coords[0]) for v in (s - .4, s + .4)); t = (b - a) / np.linalg.norm(b - a)
    return np.array(LINE.interpolate(float(s)).coords[0]) + np.array([-t[1], t[0]]) * u
def graded(x, y):
    if not hasattr(floor, '_corner'): floor.FX, floor.FY = floor._corner = floor.corner()
    return floor.graded(x, y)
@functools.cache
def area(region):
    """The street between the simple city's house blocks, outside the square's own floor."""
    m = np.load(ROOT / 'far/cache/mesh.npz'); X = m['X'][m['K'] == 12][..., :2]; c = X.mean(1); X = X[(c[:, 0] > -285) & (c[:, 0] < -180) & (c[:, 1] > 270) & (c[:, 1] < 360)]
    blocks = unary_union(shapely.buffer(shapely.polygons(X), .01))
    g = LINE.buffer(6, cap_style='flat').difference(blocks.buffer(-.4)).difference(region)
    return max(shapely.get_parts(g), key=lambda q: q.area)
def surfaces():
    """The simple city's street surface here; what is not road is its pavement, .12 higher (far/build.py)."""
    m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'], m['K']; c = X.mean(1); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); names = plan.KINDS
    ok = (c[:, 0] > -285) & (c[:, 0] < -180) & (c[:, 1] > 270) & (c[:, 1] < 360) & (np.abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1)) & np.isin(K, [names.index(k) for k in ('asphalt', 'sett', 'tram', 'rail', 'tram_up', 'lane')])
    return unary_union(shapely.buffer(shapely.polygons(X[ok][..., :2]), .01)).buffer(-.01)
def ground(region, light=False):
    """Triangles in the form of cache/floor.npz: calçada road and pavements where the simple city has them, a band of setts under the tracks, kerb stones."""
    import triangle
    g = area(region); road = surfaces().intersection(g); pave = g.difference(road)
    lay = [('sett', LINE.buffer(1.7, cap_style='flat').intersection(road))] + ([] if light else [('kerb', road.buffer(.2).intersection(pave))])
    lines = shapely.segmentize(shapely.set_precision(unary_union([g.boundary, road.boundary, *[q.boundary for _, q in lay]]).simplify(.04), .01), 4 if light else 1.2); c, i = shapely.get_coordinates(shapely.get_parts(lines), return_index=True)
    S = np.stack([c[:-1], c[1:]], 1)[i[1:] == i[:-1]]; V, I = np.unique(np.round(S.reshape(-1, 2), 3), axis=0, return_inverse=True); I = I.reshape(-1, 2); I = I[I[:, 0] != I[:, 1]]
    x0, y0, x1, y1 = g.bounds; step = 4 if light else 1.5; G = np.stack(np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)), -1).reshape(-1, 2); G = G[shapely.contains_xy(g.buffer(-.4), *G.T)]
    r = triangle.triangulate(dict(vertices=np.r_[V, G], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; c = v[f].mean(1); ok = shapely.contains_xy(g, *c.T); f, c = f[ok], c[ok]
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; a2 = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; f = np.where((a2 < 0)[:, None], f[:, ::-1], f)
    k = np.full(len(f), floor.L['field'])
    for n, q in lay: k[shapely.contains_xy(q, *c.T)] = floor.L[n]
    up = shapely.contains_xy(pave, *c.T); q = v[f]; z0 = graded(*v.T); z = z0[f] + floor.KERB * up[:, None]; e = .5
    slope = np.stack([graded(v[:, 0] + e, v[:, 1]) - graded(v[:, 0] - e, v[:, 1]), graded(v[:, 0], v[:, 1] + e) - graded(v[:, 0], v[:, 1] - e)], -1) / (2 * e)
    edges = {(a, b): t for t, tri in enumerate(f) for a, b in zip(tri, np.roll(tri, -1))}; W = []      # upright kerb faces: each edge of a raised triangle whose neighbour is road
    for (a, b), t in edges.items():
        o = edges.get((b, a))
        if up[t] and o is not None and not up[o]: W.append([[*v[a], z0[a] + floor.KERB], [*v[a], z0[a]], [*v[b], z0[b]], [*v[b], z0[b] + floor.KERB]])
    return dict(xy=q, z=z, k=k, uv=q / np.where(k == floor.L['field'], 3., 2.)[:, None, None], slope=slope[f], walls=np.array(W).reshape(-1, 4, 3), wk=np.full(len(W), floor.L['kerb']))
def furniture():
    """Tracks, grate, wires, poles, the stop's shelter and the railing -> (shape, sign, walls, posts). Heights from the floor as built (cache/floor.npz)."""
    from shapes import Mesh, box, tube
    d = np.load(HERE / 'cache/floor.npz'); tree = shapely.STRtree(shapely.polygons(d['xy']))
    def top(p):
        i = tree.query_nearest(shapely.Point(p))[0]; a, b, c = d['xy'][i]; u, v = np.linalg.solve(np.array([b - a, c - a]).T, p - a); z = d['z'][i]; return float(z[0] + u * (z[1] - z[0]) + v * (z[2] - z[0]))
    m, W, P = Mesh(), [], []; P3 = lambda s, u, h=0.: (*at(s, u), top(at(s, u)) + h)
    def strip(u0, u1, mat, h, s0=0., s1=END, step=.5):
        cuts = np.linspace(s0, s1, max(2, int((s1 - s0) / step) + 1))
        for a, b in zip(cuts, cuts[1:]): m.add([P3(a, u0, h), P3(b, u0, h), P3(b, u1, h), P3(a, u1, h)], [[0, 1, 2, 3]], mat)      # u0 < u1: seen from above
    for c in TRACKS:
        strip(c - .022, c + .022, 'dark', .012)                                                       # cable slot
        for g in (-.11, .11): strip(c + g - .02, c + g + .02, 'black', .013)                          # its two steel lips
        for g in (-.45, .45): strip(c + g - .035, c + g + .035, 'black', .016); strip(c + g - .012, c + g + .012, 'steel', .018); strip(c + g - np.sign(g) * .09, c + g - np.sign(g) * .035, 'dark', .011) if g > 0 else strip(c + g + .035, c + g + .09, 'dark', .011)
    strip(-1.35, 1.35, 'dark', .02, 1.1, 1.55)                                                        # the drain grate across both tracks at the foot
    for s in np.arange(1.14, 1.55, .09): strip(-1.33, 1.33, 'black', .023, s, s + .025)
    spans = [(3., -1), (17., 1), (32., 1), (47., -1), (61., 1), (74., -1)]                           # s, the pole's side; the wire runs on to the wall opposite
    for s, g in spans:
        foot = at(s, g * 3.25); z = top(foot); tube(m, [(*foot, z - .1), (*foot, z + 6.3)], .065, 'black', 8); tube(m, [(*foot, z - .05), (*foot, z + .9)], .11, 'black', 8); P.append([*foot, .12])
        tube(m, [(*foot, z + 6.15), P3(s, -g * 3.6, 6.)], .008, 'black', 3)
        for c in TRACKS: tube(m, [P3(s, c, 5.45), P3(s, c, 6.05)], .008, 'black', 3)
    for c in TRACKS:
        stops = [0.] + [s for s, _ in spans] + [END]; [tube(m, [P3(a, c, 5.45), P3(b, c, 5.45)], .009, 'black', 3) for a, b in zip(stops, stops[1:])]
    # the lower stop on the north pavement (photo "Lisboa 16 04 39"): dark curved canopy on two posts, glass behind
    a, b = 4.2, 9.2
    for s in (a + .2, b - .2): tube(m, [P3(s, -2.85, -.05), P3(s, -2.85, 2.45)], .05, 'black', 8); P.append([*at(s, -2.85), .08])
    roof = [(-2.35, 2.42), (-2.7, 2.62), (-3.15, 2.70), (-3.6, 2.62), (-3.9, 2.45)]
    for (u0, h0), (u1, h1) in zip(roof, roof[1:]): q = [P3(a, u0, h0), P3(b, u0, h0), P3(b, u1, h1), P3(a, u1, h1)]; m.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], 'black')
    for s in (a, b): [tube(m, [P3(s, u0, h0), P3(s, u1, h1)], .03, 'black', 5) for (u0, h0), (u1, h1) in zip(roof, roof[1:])]
    m.add([P3(a, -3.8, .15), P3(b, -3.8, .15), P3(b, -3.8, 2.2), P3(a, -3.8, 2.2)], [[0, 1, 2, 3]], 'pane'); [tube(m, [P3(s, -3.8, -.05), P3(s, -3.8, 2.45)], .03, 'black', 6) for s in np.linspace(a, b, 4)]
    W.append([*at(a, -3.8), *at(b, -3.8), top(at(b, -3.8)) - 2, top(at(b, -3.8)) + 2.4])
    # railing along the south pavement
    cuts = np.arange(5., 22.1, 1.7)
    for s in cuts: tube(m, [P3(s, 2.05, -.05), P3(s, 2.05, .98)], .03, 'black', 6)
    for s0, s1 in zip(cuts, cuts[1:]):
        for h in (.55, .93): tube(m, [P3(s0, 2.05, h), P3(s1, 2.05, h)], .024, 'black', 5)
        W.append([*at(s0, 2.05), *at(s1, 2.05), top(at(s1, 2.05)) - 2, top(at(s0, 2.05)) + 1.])
    # the stop's sign on its post, read from below and from above (tex/lift_c.webp, signs.py)
    s, u = 10.2, -2.75; z = top(at(s, u)); tube(m, [(*at(s, u), z - .05), (*at(s, u), z + 2.05)], .04, 'black', 8); P.append([*at(s, u), .1])
    U, V = (300 / 1024, 620 / 1024), (1 - 370 / 512, 1 - 10 / 512); Q, T = [], []
    for ds, u0, u1 in ((-.045, .30, -.30), (.045, -.30, .30)):      # u0 is the reader's left
        q = [(*at(s + ds, u + u0), z + 2.05), (*at(s + ds, u + u1), z + 2.05), (*at(s + ds, u + u1), z + 2.72), (*at(s + ds, u + u0), z + 2.72)]; t = [(U[0], V[0]), (U[1], V[0]), (U[1], V[1]), (U[0], V[1])]
        Q += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; T += [[t[0], t[1], t[2]], [t[0], t[2], t[3]]]
    Q = np.array(Q); n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]
    return m, dict(name='things_lift_sign', mat='lift_sign', P=Q, N=np.repeat(n[:, None], 3, 1), uv=np.array(T)), W, P
