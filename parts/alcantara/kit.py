# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared pieces of the riverside: ground, quay, rock bank, railway, fences, plain houses. Everything returns arrays: T (n, 3, 3) metres, C (n, 3) linear colour, UV (n, 3, 2).
For other parts: from kit import sweep, box, quad, rails, fence, masts      (parts/alcantara on sys.path, run through parts/alcantara/run.sh)"""
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import polygonize, unary_union
lin = lambda h: tuple((np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)])/255)**2.2)
class Soup:
    """Triangles of one material."""
    def __init__(s): s.T, s.C, s.U = [], [], []
    def add(s, T, C, U=None):
        T = np.asarray(T, float).reshape(-1, 3, 3)
        if not len(T): return
        C = np.asarray(C, float); C = np.broadcast_to(C[:, None] if C.ndim == 2 else C, T.shape); s.T.append(T); s.C.append(C); s.U.append(np.zeros((len(T), 3, 2)) if U is None else np.asarray(U, float).reshape(-1, 3, 2))
    def quad(s, a, b, c, d, C, U=None): s.add([[a, b, c], [a, c, d]], C, None if U is None else [[U[0], U[1], U[2]], [U[0], U[2], U[3]]])
    def box(s, c, u, size, C, turn=None):      # c middle of the foot, u direction along the length, size length, width, height
        u = np.array([*u[:2], 0.])/np.hypot(*u[:2]); v = np.array([-u[1], u[0], 0]); w = np.array([0, 0, 1.]); c = np.asarray(c, float); l, b, h = np.array(size)/2
        k = [c + i*l*u + j*b*v + m*w for m in (0, 2*h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j, q in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))): a, e = (size[0], size[1])[j % 2]/1.12, (size[1] if j == 4 else size[2])/1.12; s.quad(*[k[i] for i in q], C, [(0, 0), (a, 0), (a, e), (0, e)])          # picture ribs: 1.12 m
    def rod(s, a, b, r, C, n=5, r2=None):
        a, b = np.asarray(a, float), np.asarray(b, float); w = (b - a)/np.linalg.norm(b - a); u = np.cross(w, [0, 0, 1] if abs(w[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(w, u); t = np.arange(n + 1)*2*np.pi/n; ring = np.cos(t)[:, None]*u + np.sin(t)[:, None]*v; A, B = a + ring*r, b + ring*(r if r2 is None else r2)
        for i in range(n): s.quad(A[i], A[i + 1], B[i + 1], B[i], C)
    @property
    def n(s): return sum(map(len, s.T))
    def get(s): return np.concatenate(s.T), np.concatenate(s.C), np.concatenate(s.U)
def frames(P):      # points, unit direction and unit left normal at each point of a line, length so far
    P = np.asarray(P, float)[:, :2]; d = np.diff(P, axis=0); L = np.linalg.norm(d, axis=1); d /= L[:, None]; t = np.r_[d[:1], d[:-1] + d[1:], d[-1:]]; t /= np.linalg.norm(t, axis=1)[:, None]; return P, t, np.c_[-t[:, 1], t[:, 0]], np.r_[0, np.cumsum(L)]
def cut(g, step):      # a line with points at most every step metres and at its own corners
    s = np.unique(np.round(np.r_[np.arange(0, g.length, step), [g.project(Point(p)) for p in g.coords], g.length], 2)); s = s[np.r_[True, np.diff(s) > .25]]; return np.array([g.interpolate(x).coords[0][:2] for x in s])
def lines(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > .3]
def sweep(soup, P, prof, H, C, tile=None, dz=0., us=None):
    """Profile [(left offset, height over the ground), ...] along a line; a profile from the right (-) to the left (+) shows upwards, one from below to above shows to the right. tile: metres of one picture; us: picture's u at each profile point."""
    P, t, n, s = frames(P); z = H(P[:, 0], P[:, 1]) + dz; R = np.stack([np.c_[P + n*o, z + h] for o, h in prof], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(prof, float), axis=0), axis=1))] if us is None else np.array(us)
    a, b, c, d = R[:-1, :-1], R[1:, :-1], R[1:, 1:], R[:-1, 1:]; T = np.concatenate([np.stack([a, b, c], 2), np.stack([a, c, d], 2)]).reshape(-1, 3, 3)
    S = np.broadcast_to(s[:, None], R.shape[:2]); Q = np.broadcast_to(L[None], R.shape[:2]); u = np.stack([Q if us is not None else Q/(tile or 1), S/(tile or 1)], -1); a, b, c, d = u[:-1, :-1], u[1:, :-1], u[1:, 1:], u[:-1, 1:]; soup.add(T, C, np.concatenate([np.stack([a, b, c], 2), np.stack([a, c, d], 2)]).reshape(-1, 3, 2))
def ground(zones, land, H, z=lambda k, x, y: 0., step=12., keep=.01, seam=None, every=4., pins=()):
    """One net over all zones: shared corners, no cracks. Returns {zone: (T, kind of neighbour edges)}, and the kerbs between zones of different height. seam: where our edge follows a neighbour's height, with a point every so many metres. pins: more lines whose corners get their true height (feet of ramps)."""
    x0, y0, x1, y1 = land.bounds; grid = [LineString([(x, y0 - 1), (x, y1 + 1)]) for x in np.arange(np.ceil(x0/step)*step, x1, step)] + [LineString([(x0 - 1, y), (x1 + 1, y)]) for y in np.arange(np.ceil(y0/step)*step, y1, step)]
    Z = {k: shapely.set_precision(g.simplify(.08), .01) for k, g in zones.items() if not g.is_empty}; big = land.buffer(1); net = shapely.union_all([shapely.set_precision(land, .01).boundary, *[g.boundary for g in Z.values()], *([shapely.segmentize(b.intersection(seam), every) for b in (land.boundary, *(g.boundary for g in Z.values())) if b is not None] if seam else []), *pins, *shapely.intersection(np.array(grid), big)], grid_size=.01); faces = [f for f in polygonize(net) if f.area > 2e-4]
    # the point that says what a face is lies in its thick part: in a thin tail along a house it would count as the house
    thick = lambda f: next(g for g in (f.buffer(-.1), f.buffer(-.02), f) if not g.is_empty); pts = np.array([thick(f).representative_point().coords[0] for f in faces]); kind = np.full(len(faces), '', object); inside = shapely.contains_xy(land, *pts.T); out = {k: [] for k in Z}; edges = {}
    for k, g in Z.items(): kind[inside & shapely.contains_xy(g.buffer(.02), *pts.T) & (kind == '')] = k
    rest = [i for i in range(len(faces)) if inside[i] and kind[i] == '']; name = list(Z)
    if rest: tree = shapely.STRtree(list(Z.values())); near = tree.nearest(shapely.points(pts[rest])); kind[rest] = [name[i] for i in near]
    for f, k in zip(faces, kind):
        if not k: continue
        o = shapely.geometry.polygon.orient(f)
        for r in (o.exterior, *o.interiors):          # the area lies on the left of its own edge: kept for the kerbs
            c = [tuple(np.round(p, 2)) for p in r.coords]
            for a, b in zip(c, c[1:]): edges.setdefault((min(a, b), max(a, b)), []).append((k, a < b))
        for q in shapely.constrained_delaunay_triangles(f).geoms: c = np.array(q.exterior.coords)[:3]; out[k].append(c if (c[1, 0] - c[0, 0])*(c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1])*(c[2, 0] - c[0, 0]) > 0 else c[::-1])
    res = {}
    for k, v in out.items():
        if v: a = np.array(v); res[k] = np.concatenate([a, (H(a[..., 0].ravel(), a[..., 1].ravel()) + z(k, a[..., 0].ravel(), a[..., 1].ravel())).reshape(*a.shape[:2], 1)], 2)
    area = lambda T: float(np.abs(np.linalg.det(T[:, 1:, :2] - T[:, :1, :2])).sum()/2); have, want = sum(map(area, res.values())), land.area; assert abs(have - want) < .002*want, f'ground covers {have:.0f} of {want:.0f} m2: ' + str({k: (round(area(T)), round(Z[k].area)) for k, T in res.items()})
    kerb = []
    for (a, b), l in edges.items():
        if len(l) == 2 and l[0][0] != l[1][0]:
            x, y = np.array([a, b]).T; h0, h1 = (H(x, y) + z(k, x, y) for k, _ in l); up = 0 if (h0 - h1).sum() > 0 else 1; hi, lo = (h0, h1) if up == 0 else (h1, h0)
            if (hi - lo).max() < .02: continue
            left = l[up][1]; p, q = (0, 1) if left else (1, 0)      # the free side looks to the lower face
            A, B, Cc, D = [x[p], y[p], lo[p]], [x[q], y[q], lo[q]], [x[q], y[q], hi[q]], [x[p], y[p], hi[p]]; kerb += [[A, B, Cc], [A, Cc, D]]
    return res, np.array(kerb).reshape(-1, 3, 3)
def rails(ballast, iron, P, H, i=0):
    """One track: ballast with sleepers as a ribbon (picture track), two rails."""
    sweep(ballast, P, [(2.15, -.12), (1.75, .06 + i*.004), (-1.75, .06 + i*.004), (-2.15, -.12)][::-1], H, (1., 1., 1.), 3.6, us=[1.1, .986, .014, -.1][::-1])
    for o in (-.834, .834): sweep(iron, P, [(o - .035, .04), (o - .035, .2), (o + .035, .2), (o + .035, .04)], H, lin('#7d6a5c'))
def fence(net, P, H, h=1.9, dz=0.):      # one skin, picture fence: 2.5 m wide, 1.9 m high, posts and rails drawn
    P, t, n, s = frames(P); z = H(P[:, 0], P[:, 1]) + dz
    for i in range(len(P) - 1): a, b = P[i], P[i + 1]; net.quad([*a, z[i] - .05], [*b, z[i + 1] - .05], [*b, z[i + 1] + h], [*a, z[i] + h], (1, 1, 1), [(s[i]/2.5, 1), (s[i + 1]/2.5, 1), (s[i + 1]/2.5, 0), (s[i]/2.5, 0)])
def house(S, G, R, D, ring, g, top, wall, roof='#b9b4a8', shed=False, floors=None, half=.7, crown=None, near=None, tile=4., trim=None, gable=False):
    """Plain house on a footprint: walls S, glass G, roof R, doors D. g ground, top eaves. Windows by rule: 3.4 m apart, one row a floor; a shed has gates and a strip of high windows. crown: glass of a top floor that is all glass. near(material) -> Soup: a shed gets pillars, foot, eaves band and gate frames there. tile: metres of the wall picture; trim: colour of pillars and eaves band, also for a house; gable: tiled roof for a house."""
    P = Polygon(ring).simplify(.25); P = shapely.geometry.polygon.orient(P); c = np.array(P.exterior.coords)[:, :2]; h = top - g; n = floors or max(1, round(h/3.7)); W, F = lin(wall), .045
    for a, b in zip(c, c[1:]):
        L = np.hypot(*(b - a)); u = (b - a)/max(L, 1e-6); o = np.array([u[1], -u[0]]); S.quad([*a, g - .8], [*b, g - .8], [*b, top], [*a, top], W, [(0, 0), (L/tile, 0), (L/tile, h/tile), (0, h/tile)])
        if L < 2.6: continue
        def pane(M, s0, s1, z0, z1, col): p, q = a + u*s0 + o*F, a + u*s1 + o*F; M.quad([*p, z0], [*q, z0], [*q, z1], [*p, z1], col)
        if shed:
            m = max(1, int(L//11)); w = L/m
            for i in range(m):
                if w > 6: p, q, t = a + u*(w*(i + .5) - 2.1) + o*F, a + u*(w*(i + .5) + 2.1) + o*F, min(4.2, h*.7); D.quad([*p, g], [*q, g], [*q, g + t], [*p, g + t], lin('#5d6b72') if i % 3 else lin('#7b4a3a'), [(0, 0), (4.2/1.12, 0), (4.2/1.12, t/1.12), (0, t/1.12)])
                if h > 5.6: pane(G, w*i + .8, w*(i + 1) - .8, top - 1.3, top - .5, lin('#2a3238'))
            if near:
                at = lambda s, z, out=0.: [*(a + u*s + o*out), z]; dark, pale = lin('#8d877b'), lin(trim) if trim else tuple(np.array(W)*.86); B = near('plaster')
                for s in np.linspace(.25, L - .25, m + 1): B.box(at(s, g - .8), u, (.5, .28, h + .8), lin(trim) if trim else W)          # .14 out of the wall
                B.box(at(L/2, top - .32), u, (L + .3, .4, .36), pale); cut = [0., *[w*(i + .5) + e for i in range(m) if w > 6 for e in (-2.3, 2.3)], L]
                for s0, s1 in zip(cut[::2], cut[1::2]): B.box(at((s0 + s1)/2, g - .8), u, (s1 - s0, .16, 1.3), dark)
                for i in range(m if w > 6 else 0):
                    t = min(4.2, h*.7); x = w*(i + .5); near('steel').box(at(x, g + t), u, (4.7, .5, .16), lin('#5a5f61'))
                    for e in (-2.2, 2.2): near('steel').box(at(x + e, g - .3), u, (.2, .24, t + .3), lin('#5a5f61'))
        else:
            m = max(1, int(L//3.4)); w = L/m
            if near and trim:
                for s in np.linspace(.22, L - .22, m + 1): near('plaster').box([*(a + u*s), g - .8], u, (.44, .24, h + .8), lin(trim))
                near('plaster').box([*((a + b)/2), top - .5], u, (L + .3, .5, .54), lin(trim))
            for f in range(n):
                z = g + h/n*f
                if crown and f == n - 1: [pane(crown, w*i + .1, w*(i + 1) - .1, z + .3, top - .45, lin('#262d33')) for i in range(m)]; continue
                for i in range(m): pane(G, w*(i + .5) - half, w*(i + .5) + half, z + .95, z + min(2.65, h/n - .5), lin('#262d33'))
    flat = [q.exterior.coords[:3] for q in shapely.constrained_delaunay_triangles(P).geoms]; rect = P.minimum_rotated_rectangle
    if shed and P.area/rect.area > .86 or gable:
        q = np.array(rect.exterior.coords)[:4]; q = q if np.hypot(*(q[1] - q[0])) > np.hypot(*(q[2] - q[1])) else np.roll(q, -1, 0); wd = np.hypot(*(q[2] - q[1])); m0, m1 = (q[0] + q[3])/2, (q[1] + q[2])/2; r = top + min(wd*.16, 2.6); q3 = [np.array([*p, top]) for p in q]; M0, M1 = np.array([*m0, r]), np.array([*m1, r]); up = Polygon(q).exterior.is_ccw; C = lin(roof)
        for t in ([q3[0], q3[1], M1], [q3[0], M1, M0], [q3[2], q3[3], M0], [q3[2], M0, M1]): R.add([t if up else t[::-1]], C)
        for t in ([q3[1], q3[2], M1], [q3[3], q3[0], M0]): S.add([t if up else t[::-1]], W)
    else:
        for t in flat: t = np.array(t)[:, :2]; k = (t[1, 0] - t[0, 0])*(t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1])*(t[2, 0] - t[0, 0]) > 0; R.add([np.c_[t if k else t[::-1], [top - .35]*3]], lin(roof))
        i = P.buffer(-.3, join_style='mitre')
        if i.geom_type == 'Polygon' and not i.is_empty:      # parapet
            for q in shapely.constrained_delaunay_triangles(P.difference(i)).geoms: t = np.array(q.exterior.coords)[:3, :2]; k = (t[1, 0] - t[0, 0])*(t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1])*(t[2, 0] - t[0, 0]) > 0; S.add([np.c_[t if k else t[::-1], [top]*3]], W)
            e = np.array(shapely.geometry.polygon.orient(i, -1).exterior.coords)[:, :2]
            for a, b in zip(e, e[1:]): S.quad([*a, top - .35], [*b, top - .35], [*b, top], [*a, top], W)
