# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shape of the bowl: two swept stands, their steps, and the ground round them. Used by build.py. Metres of the project; s runs round a stand (one unit = one block between two stairs), d outward from the pitch."""
import json, pathlib
import numpy as np, shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union
P = pathlib.Path(__file__).resolve().parent
OSM = {w['id']: w['pts'] for w in json.loads((P/'data/osm.json').read_text())['ways']}
FIELD, D = 27.3, 40.4          # level of the grass; depth of the big stand
class Stand:
    """I and Q: inner and outer edge at the knots s."""
    def __init__(o, s, I, Q, depth): o.s, o.I, o.Q, o.depth, o.S = np.array(s, float), np.array(I, float), np.array(Q, float), depth, int(round(s[-1]))
    def at(o, s, d):
        s = np.asarray(s, float); g = lambda A: np.stack([np.interp(s, o.s, A[:, 0]), np.interp(s, o.s, A[:, 1])], -1)
        a, b = g(o.I), g(o.Q); return a + (b - a)*(np.asarray(d, float)[..., None] if np.ndim(d) else d)/o.depth
    def pt(o, s, d, z): p = o.at(s, d); return np.concatenate([p, np.broadcast_to(np.asarray(z, float)[..., None] if np.ndim(z) else np.float64(z), p.shape[:-1] + (1,))], -1)
    def knots(o, a, b): return np.unique(np.r_[a, o.s[(o.s > a + 1e-6) & (o.s < b - 1e-6)], b])
    def speed(o, s, d): return np.linalg.norm(o.at(np.asarray(s) + .02, d) - o.at(np.asarray(s) - .02, d), axis=-1)/.04          # metres per unit of s
    def out(o, s): v = o.at(s, o.depth) - o.at(s, 0); return v/np.linalg.norm(v, axis=-1, keepdims=True)
    def outline(o): return Polygon(np.r_[o.I, o.Q[::-1]]).buffer(0)
def cut(c, u, poly):          # nearest and farthest crossing of a ray with an outline
    g = LineString([np.add(c, np.multiply(u, 20)), np.add(c, np.multiply(u, 130))]).intersection(poly); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.length); q = np.array(g.coords); q = q[np.argsort(np.hypot(*(q - c).T))]; return q[0], q[-1]
def big():
    poly = Polygon(OSM[1266496434]).buffer(0); s, I, Q = [], [], []
    def ray(k, c, u): a, b = cut(np.array(c, float), np.array(u, float), poly); s.append(k); I.append(a); Q.append(b)
    for k in range(9): ray(1 + k, (-6047, 603 + 97*k/8), (1, 0))                                          # east side, south to north
    for k in range(1, 30): a = np.radians(180*k/30); ray(9 + k/2, (-6048, 700), (np.cos(a), np.sin(a)))     # north end
    for k in range(9): ray(24 + k, (-6047, 700 - 97*k/8), (-1, 0))                                         # west side, north to south
    e0, e1, w0, w1 = map(np.array, ((-5999.8, 592.7), (-5961.1, 582.6), (-6092.1, 591.), (-6130.6, 579.6)))          # the slanted ends
    s = [0, .5] + s + [32.5, 33]; I = [e0, (e0 + I[0])/2] + I + [(w0 + I[-1])/2, w0]; Q = [e1, (e1 + Q[0])/2] + Q + [(w1 + Q[-1])/2, w1]; return Stand(s, I, Q, D)
def low():
    poly = Polygon(OSM[1266496435]).buffer(0); s, I, Q = [], [], []
    for k in range(23): a = np.radians(198.5 + (344.8 - 198.5)*k/22); p, q = cut(np.array((-6046., 602.)), np.array((np.cos(a), np.sin(a))), poly); s.append(k/2); I.append(p); Q.append(q)
    return Stand(s, I, Q, 12.)
# rows: (d0, d1, z). Laser: z 27.4 at the foot, 30.5 at d 11, columns' foot 38.5; rows counted on photo 10
LOWER = [(1.4 + 1.1*i, 2.5 + 1.1*i, 27.35 + .34*(i + 1)) for i in range(9)]
UPPER = [(14.5 + 1.1*i, 15.6 + 1.1*i, 31.7 + .43*i) for i in range(16)]
WALK, BACK = LOWER[-1][2], 38.5
SOUTH = [(.9 + 1.*i, 1.9 + 1.*i, 27.35 + .33*(i + 1)) for i in range(8)]
TOP = SOUTH[-1][2]
def city():
    """The simple city's ground whose middle is ours: triangles, kinds."""
    N = np.load(P/'cache/city.npz'); T, K = N['T'].astype(float), N['K'].astype(str); A = Polygon(json.loads((P/'place.json').read_text())['outline']); c = T.mean(1); return T, K, shapely.contains_xy(A, c[:, 0], c[:, 1]), A
class Surface:
    """Height of a set of triangles; the highest where several meet."""
    def __init__(o, T): q = shapely.polygons(T[:, :, :2]); k = shapely.area(q) > 1e-5; o.T = T[k]; n = np.cross(o.T[:, 1] - o.T[:, 0], o.T[:, 2] - o.T[:, 0]); o.n = n; o.tree = shapely.STRtree(q[k])
    def __call__(o, p):
        p = np.atleast_2d(np.asarray(p, float))[:, :2]; i, j = o.tree.query(shapely.points(p), 'dwithin', .03); a, n = o.T[j, 0], o.n[j]; z = np.full(len(p), -1e9); np.maximum.at(z, i, a[:, 2] - ((p[i] - a[:, :2])*n[:, :2]).sum(1)/n[:, 2]); z[z < -1e8] = np.nan; return z
def pieces(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 1e-4]
def mesh2(poly):          # polygon -> flat triangles (n, 3, 2), counterclockwise
    out = []
    for q in pieces(poly):
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            c = np.array(t.exterior.coords)[:3]; u, v = c[1] - c[0], c[2] - c[0]; out.append(c if u[0]*v[1] - u[1]*v[0] > 0 else c[::-1])
    return np.array(out).reshape(-1, 3, 2)
def cells(poly, w):
    x0, y0, x1, y1 = poly.bounds; shapely.prepare(poly); out = []
    for x in np.arange(np.floor(x0/w)*w, x1, w):
        for y in np.arange(np.floor(y0/w)*w, y1, w):
            b = shapely.box(x, y, x + w, y + w)
            if poly.intersects(b): out.append(mesh2(poly.intersection(b)))
    return np.concatenate([o for o in out if len(o)])
CARS = Polygon([(-6050, 540), (-6035, 541), (-6020.9, 544.9), (-6005.4, 553.5), (-5995.6, 562.3), (-5988, 556), (-5992, 540), (-6010, 533), (-6050, 530)])          # car park of 2022, photos 6, 19, 28: +-5 m
def level(T, K, road):
    """Two spots where the laser saw something on the ground: the traffic island before the stand (a heap of 0.7 m, seen in the page 23 December), and the city's low wall across the gate of the avenue."""
    q = T.reshape(-1, 3); k = np.repeat(K, 3); x, y = q[:, 0], q[:, 1]; soft = lambda v, a, b, r: np.clip(np.minimum(v - a, b - v)/r, 0, 1)
    w = np.minimum(soft(x, -5944.5, -5928.5, 1.5), soft(y, 561, 586, 3)); m = w > 0; key = np.round(q[m, :2]/.02).astype(int); _, at = np.unique(key, axis=0, return_inverse=True); at = at.ravel(); lo, hi = np.full(at.max() + 1, 1e9), np.full(at.max() + 1, -1e9); s = k[m] == 'stone'; np.minimum.at(lo, at[s], q[m, 2][s]); np.maximum.at(hi, at[s], q[m, 2][s]); foot = (k[m] == 'asphalt') | (k[m] == 'stone') & (hi - lo > .04)[at] & (q[m, 2] < (lo + .03)[at])
    a, b = (road(np.c_[np.full(m.sum(), v), y[m]]) for v in (-5946., -5927.5)); t = a + (b - a)*(x[m] + 5946)/18.5 + np.where(foot, 0, np.where(k[m] == 'stone', .15, .12)); q[m, 2] += np.where(np.isfinite(t), (t - q[m, 2])*w[m], 0)
    walk = Surface(q.reshape(-1, 3, 3)); w = np.minimum(soft(y, 668.5, 681.5, 1.5), (x > -5952) & (x < -5944)); m = w > 0; f = walk(np.c_[np.full(m.sum(), -5944.), y[m]]); q[m, 2] += ((BACK + (f - BACK)*np.clip((x[m] + 5947.4)/3.4, 0, 1)) - q[m, 2])*w[m]          # a slope of 4 m from the footway to the gate
    m = (x > -5946) & (x < -5926) & (y > 558) & (y < 592) & (k == 'pavement'); top = Surface(q.reshape(-1, 3, 3)[K == 'stone'])(q[m, :2]); q[m, 2] = np.fmin(q[m, 2], top - .07)          # a kerb runs straight over 15 m, the paving has points between: keep them under it
    return q.reshape(-1, 3, 3)
def ground(big_, low_):
    """Everything of ours that is not a stand: the city's streets outside the works, new ground inside them.
    returns {kind: triangles}, the edge of the works with both heights, and the surface function."""
    T, K, mine, A = city(); road = Surface(T[K == 'asphalt'])
    for _ in range(2):          # small triangles in the gate to the avenue, or its slope does not meet our ground in one line
        g = (T[:, :, 0].max(1) > -5953) & (T[:, :, 0].min(1) < -5943.5) & (T[:, :, 1].max(1) > 667) & (T[:, :, 1].min(1) < 683) & (np.hypot(*(T - np.roll(T, 1, 1))[:, :, :2].transpose(2, 0, 1)).max(1) > 3)
        a, b, c = T[g].transpose(1, 0, 2); d, e, f = (a + b)/2, (b + c)/2, (c + a)/2; T = np.concatenate([T[~g], *(np.stack(x, 1) for x in ((a, d, f), (d, b, e), (f, e, c), (d, e, f)))]); K, mine = (np.concatenate([v[~g], *[v[g]]*4]) for v in (K, mine))
    m = T.mean(1); K = np.where((m[:, 0] > -5953) & (m[:, 0] < -5945.5) & (m[:, 1] > 669.5) & (m[:, 1] < 680.5) & np.isin(K, ['green', 'block', 'stone']), 'pavement', K)          # no strip of grass and no kerb across the gate
    # north footway of Avenida do Restelo: the laser saw the building site of 2024, heaps and pits. Level it with the road beside it
    q = T.reshape(-1, 3); m = (q[:, 0] > -6133) & (q[:, 0] < -6034) & (q[:, 1] > 496) & (q[:, 1] < 530) & np.repeat(np.isin(K, ['pavement', 'block', 'green', 'path', 'steps', 'stone']), 3); a = T[K == 'asphalt'].reshape(-1, 3); a = a[(a[:, 0] > -6145) & (a[:, 0] < -6020) & (a[:, 1] > 494) & (a[:, 1] < 520)]; near = a[shapely.STRtree(shapely.points(a[:, :2])).nearest(shapely.points(q[m, :2]))]; far_ = np.hypot(*(q[m, :2] - near[:, :2]).T); low_kerb = np.repeat(K == 'stone', 3)[m] & (far_ < .3) & (q[m, 2] < near[:, 2] + .06); edge_ = np.clip(np.minimum(q[m, 0] + 6133, -6034 - q[m, 0])/6, 0, 1); q[m, 2] = np.where(low_kerb, q[m, 2], q[m, 2]*(1 - edge_) + (near[:, 2] + .12 + .02*far_)*edge_); T = q.reshape(-1, 3, 3)
    T = level(T, K, road)
    every = Surface(T); B, L = big_.outline(), low_.outline(); bowl = Polygon(unary_union([B, L]).buffer(4, join_style='mitre').buffer(-4, join_style='mitre').exterior).buffer(0)
    street = unary_union([q.buffer(.02, join_style='mitre') for q in shapely.polygons(T[np.isin(K, ['asphalt', 'pavement', 'stone'])][:, :, :2]) if q.area > 1e-4]).buffer(-1.3).buffer(1.3, join_style='mitre')          # without the narrow paths of 2024
    street = unary_union([q for q in pieces(street) if q.area > 3000]); half = lambda x0, y0, x1, y1: shapely.box(x0, y0, x1, y1)
    works = unary_union([bowl.buffer(3), bowl.intersection(half(-6200, 715, -5900, 900)).buffer(7), bowl.intersection(half(-6000, 575, -5900, 716)).buffer(14), Polygon([(-6131, 582), (-6131, 512), (-6060, 510), (-6000, 520), (-5960, 545), (-5950, 575), (-5990, 600)])]).difference(street).union(half(-5964, 671.5, -5948, 680.5)).intersection(A)          # the whole width of the gate to the avenue is ours
    works = max(pieces(works.buffer(-.6).buffer(.6, join_style='mitre')), key=lambda q: q.area); works = Polygon(works.exterior).simplify(.15)
    # the city outside the works
    out = {}; keep = T[mine], K[mine]; shapely.prepare(works); add = lambda k, t: out.setdefault(k, []).append(t)
    kinds = dict(asphalt='asphalt', pavement='pavement', stone='kerb', steps='steps', path='pavement', green='grass', block='grass')
    for t, k in zip(*keep):
        q = Polygon(t[:, :2]); k = kinds.get(k, 'pavement')
        if q.area < 1e-4:
            if not works.contains(Point(t[:, :2].mean(0))): add(k, t[None])
        elif not works.intersects(q): add(k, t[None])
        elif not works.contains(q):
            f = mesh2(q.difference(works)); n = np.cross(t[1] - t[0], t[2] - t[0])
            if len(f): add(k, np.concatenate([f, (t[0, 2] - ((f - t[0, :2])*n[:2]).sum(-1)/n[2])[..., None]], -1))
    # new ground: heights on a 2 m grid, soft skin between what is known
    x0, y0, x1, y1 = works.bounds; gx, gy = np.arange(np.floor(x0/2)*2 - 4, x1 + 5, 2.), np.arange(np.floor(y0/2)*2 - 4, y1 + 5, 2.); X, Y = np.meshgrid(gx, gy); q = np.c_[X.ravel(), Y.ravel()]; Z = every(q).reshape(X.shape); inw = shapely.contains_xy(works, X, Y); inb = shapely.contains_xy(bowl, X, Y); edge = LineString(works.exterior.coords)
    s = edge.project(shapely.points(q)); near = shapely.get_coordinates(edge.interpolate(s)); ez = every(near).reshape(X.shape); known = ~inw & ~np.isnan(Z); rand = shapely.distance(shapely.points(q), edge).reshape(X.shape) < 6          # the grid points just outside carry our height too, or a wall becomes a slope
    moat = (inw | rand) & ~inb & (Y > 600); Z[moat] = np.minimum(BACK, ez[moat]); Z[moat & (X > -5990) & (Y > 668) & (Y < 684)] = BACK; known |= moat
    c = inw & ~inb & shapely.contains_xy(CARS, X, Y); Z[c] = 23.; known |= c
    gate = [(-5987.5, 583.5), (-6104, 584.5)]          # level ways out beside the low stand
    for g in gate: c = np.hypot(X - g[0], Y - g[1]) < 4; Z[c] = 27.35; known |= c
    wall = inw & ~inb & ~known & (shapely.distance(shapely.points(q), L).reshape(X.shape) < 5) & (X < -6052) & (X > -6096); Z[wall] = np.interp(X[wall], [-6096, -6085, -6052], [25.6, 24.6, 23.2]); known |= wall
    bank = (inw & ~known | rand & ~inw) & (Y < 526) & (X < -6052) & (X > -6127); Z[bank] = ez[bank] + 2.2; known |= bank          # garden bank behind a rough wall, photo 28
    free = ~known; Z[free & np.isnan(Z)] = 25.; Z[free] = np.where(np.isnan(Z[free]), 25., Z[free]); ok = ~(inb & ~known); Z[np.isnan(Z)] = 25.
    for _ in range(1500):
        w = np.pad(ok.astype(float), 1); v = np.pad(np.where(ok, Z, 0.), 1); n = w[:-2, 1:-1] + w[2:, 1:-1] + w[1:-1, :-2] + w[1:-1, 2:]; m = (v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:])/np.maximum(n, 1); Z = np.where(free & ok & (n > 0), m, Z)
    def new(p):
        p = np.asarray(p, float); f, g = (p[..., 0] - gx[0])/2, (p[..., 1] - gy[0])/2; i, j = f.astype(int), g.astype(int); u, v = f - i, g - j; W = lambda a, b: np.where(ok[b, a], 1., 1e-6); r = 0; n = 0
        for a, b, w in ((i, j, (1-u)*(1-v)), (i+1, j, u*(1-v)), (i, j+1, (1-u)*v), (i+1, j+1, u*v)): r = r + Z[b, a]*w*W(a, b); n = n + w*W(a, b)
        return r/n
    raw = new
    def new(p):
        p = np.asarray(p, float); z = np.array(raw(p)); q = p.reshape(-1, p.shape[-1])[:, :2]; i = np.flatnonzero(shapely.distance(shapely.points(q), edge) < .03); c = every(q[i]); f = z.reshape(-1); k = np.abs(c - f[i]) < .35; f[i[k]] = c[k]; return f.reshape(z.shape)
    fresh = works.difference(unary_union([bowl, B, L])); cars = fresh.intersection(CARS); yard = fresh.difference(CARS).intersection(unary_union([Point(-5982.5, 551).buffer(15), LineString([(-5987, 584), (-5975, 566), (-5962, 552)]).buffer(4)]))          # round the old petrol station, and the way to the south-east gate
    for k, g in (('asphalt', cars), ('grass', fresh.difference(CARS).intersection(half(-6131, 500, -6052, 578))), ('asphalt', yard), ('grass', half(-6052, 500, -5940, 566).intersection(fresh).difference(CARS).difference(yard)), ('pavement', fresh.difference(CARS).difference(half(-6131, 500, -6052, 578)).difference(half(-6052, 500, -5940, 566)).difference(yard))): f = cells(g, 4.); add(k, np.concatenate([f, new(f)[..., None]], -1))
    # edge of the works: same height as the city where they are close, a wall where they are not
    rim = np.array(edge.segmentize(3.).coords); hi, lo = every(rim), new(rim); hi = np.where(np.isnan(hi), lo, hi); close = np.abs(hi - lo) < .35; rim = np.c_[rim, lo, hi, close]
    ring = shapely.STRtree(shapely.points(rim[:, :2]))
    out = {k: np.concatenate(v) for k, v in out.items()}
    return out, rim, every, new, works, bowl
