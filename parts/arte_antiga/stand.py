# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Main structure of arte_antiga, necessidades, congressos, in plain code: ground in levels with cliff walls and exact steps, plain houses, walk walls, trees. The place itself (levels, streets, landmarks) is <place>/site.py.
run.sh ../arte_antiga/stand.py <place>   -> <place>/floor.glb (always there), part.glb (near only), data/walk.json, trees.json, railing.json; prints triangles, draws, drops
Ground: site.levels = [(name, polygon, height, surface or None)], first one wins; height = 'laser', 'edge' (what lies beside our outline), a number, or f(x, y). Where two levels meet the wall between them comes by itself, and so does the walk wall when the drop is over 0.32 m."""
import importlib.util, json, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; P = HERE.parent; sys.path[:0] = [str(HERE), str(P / 'alcantara')]
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import area
from kit import Soup, frames, lin, sweep
from glb import Glb, noise
def module(n, f): s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
ccw = lambda P: shapely.geometry.polygon.orient(P)
def flat(P):      # triangles of a polygon, seen from above
    out = []
    for q in polys(P):
        for t in shapely.constrained_delaunay_triangles(q).geoms: c = np.array(t.exterior.coords)[:3, :2]; out.append(c if (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) > 0 else c[::-1])
    return np.array(out).reshape(-1, 3, 2)
turn = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
RAISE = dict(paving=.09, grass=.09, gravel=.09); SOFT = 8.      # metres over which our ground goes over into the neighbour's height
LOOK = dict(asphalt=('asphalt', 4, '#d4d4d4'), sett=('cobble', 3, '#b9b4a8'), paving=('paving', 7.2, '#ffffff'), grass=('grass', 7.3, '#c8c4a4'), gravel=('gravel', 2.4, '#b48f72'), concrete=('concrete', 4, '#aaa598'), steps=('concrete', 4, '#c4beae'), yard=('yard', 16, '#a3a19a'), slabs=('slabs', 4, '#d8d2c2'))
MAT = dict(cliff=('plaster', .93), block=('slabs', .9), kerb=('concrete', .9), plaster=('plaster', .92), stone=('concrete', .85), glass=(None, .18), shopglass=(None, .12), door=(None, .6), tiles=(None, .85), roof=(None, .9), bars=(None, .6), iron=(None, .5), rail=(None, .8), leaf=(None, .95), metal=('ribs', .6), statue=(None, .85), white=('plaster', .8), stonework=('concrete', .85), standin=('concrete', .85), pergola=('concrete', .9), carved=(None, .85), canopy=('concrete', .9), sheet=('ribs', .6), hallglass=(None, .12), tall_glass=(None, .12))
class Stand:
    def __init__(s, name):
        s.name = name; s.D = P / name; s.J = json.loads((s.D / 'place.json').read_text()); s.O = Polygon(s.J['outline']).buffer(0); (s.W, s.T, s.R), s.g, s.s = area.load(name); s.b = area.BOX[name]
        s.houses = {h['id']: h for h in json.loads((s.D / 'data/bodies.json').read_text())}; s.feet = {k: Polygon(h['ring']).buffer(0) for k, h in s.houses.items()}; s.extra = []; s.soup, s.more, s.walls, s.copies, s.objects, s.fine = {}, {}, [], [], [], []; s.levels, s.surfaces, s.reach, s.avoid, s.own, s.wall_of, s.joins = [], [], {}, Polygon(), {}, {}, []
        s.X, s.Y = np.meshgrid(np.arange(s.b[0], s.b[2] + .1), np.arange(s.b[1], s.b[3] + .1)); s._f, s._d = {}, {}
    S = lambda s, k: s.soup.setdefault(k, Soup()); N = lambda s, k: s.more.setdefault(k, Soup())
    way = lambda s, i: [tuple(p) for p in s.W[i]['pts']]; line = lambda s, i: LineString(s.W[i]['pts'])
    def top(s, x, y): return area.sample(s.name, s.s, x, y)
    # heights
    def border(s):
        """Height our edge has to meet, every metre: the neighbour's file where a place is, else the simple city's triangles (CITY=<folder>: a coming one, as far/cache/next/far-2200)."""
        city = module('city_tiles', P / 'cais_do_sodre/tiles.py'); city.FAR = pathlib.Path(os.environ.get('CITY', city.FAR)); city.INDEX = json.loads((city.FAR / 'data/index.json').read_text()); F = city.read(s.O.buffer(40).bounds)[0]; F = F[np.abs(turn(F[:, 1, :2] - F[:, 0, :2], F[:, 2, :2] - F[:, 0, :2])) > 1e-3]; e = ccw(s.O).exterior; k = np.unique(np.r_[np.arange(0, e.length, .25), [e.project(Point(p)) for p in e.coords[:-1]]]); q = np.array([e.interpolate(v).coords[0] for v in k]); z = np.full(len(q), np.nan)
        tree = shapely.STRtree(shapely.polygons(F[..., :2])); a, i = tree.query(shapely.points(q), 'dwithin', distance=.03); T = F[i]; u, v, w = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], q[a] - T[:, 0, :2]; d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; h = T[:, 0, 2] + (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / d * u[:, 2] + (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / d * v[:, 2]
        out = ~shapely.contains_xy(s.O, *F.mean(1)[i, :2].T)      # the triangles that stay
        for j in range(len(q)): m = (a == j) & out; z[j] = np.median(h[m]) if m.any() else np.nan
        # height 5 cm outside the outline: where the city has a small step of its own right there, nothing else closes the side
        g = F[~shapely.contains_xy(s.O, *F.mean(1)[:, :2].T)]; t = np.array([np.subtract(e.interpolate(min(v + .05, e.length)).coords[0], e.interpolate(max(v - .05, 0)).coords[0]) for v in k]); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; p = q + np.c_[t[:, 1], -t[:, 0]] * .05
        a2, i2 = shapely.STRtree(shapely.polygons(g[..., :2])).query(shapely.points(p), 'intersects'); T = g[i2]; u, v, w = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], p[a2] - T[:, 0, :2]; d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; h2 = T[:, 0, 2] + (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / d * u[:, 2] + (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / d * v[:, 2]; far = np.full(len(q), -np.inf); np.maximum.at(far, a2, h2)
        for n in s.next: r = np.array(json.loads((P / n / 'data/edge_north.json').read_text())); from_ = shapely.distance(shapely.points(q)[:, None], shapely.points(r[None, :, :2])); m = LineString(r[:, :2]).buffer(.1).contains(shapely.points(q)) & (from_.min(1) < 1.2); z[m] = r[from_.argmin(1)[m], 2]; far[m] = z[m]
        ok = np.isfinite(z); far = np.where(np.isfinite(far), far, z); s.edge = np.c_[q, z][ok]; s.beyond = far[ok]; print('edge', len(q), 'points, without height', int((~ok).sum()))
    def field(s, n, poly):
        if n not in s._f:
            p = s.cut[n].intersection(s.reach.get(n, s.O)); m = shapely.contains_xy(p.buffer(-.9), s.X, s.Y) & ~shapely.contains_xy(s.built.buffer(1.1).union(s.avoid), s.X, s.Y) & np.isfinite(s.g)
            if m.sum() < 4: m = shapely.contains_xy(p, s.X, s.Y)
            i = distance_transform_edt(~m, return_distances=False, return_indices=True); g = np.where(m, s.g, s.g[tuple(i)]); w = gaussian_filter(m * 1. + 1e-3, 1.3); s._f[n] = gaussian_filter(np.where(m, g, g) * (m + 1e-3), 1.3) / w
        return s._f[n]
    def base(s, n, x, y):
        h = s.height[n]
        if callable(h): return np.asarray(h(x, y), float) * np.ones(len(x))
        if h == 'edge': i = np.hypot(s.edge[:, 0] - np.reshape(x, (-1, 1)), s.edge[:, 1] - np.reshape(y, (-1, 1))).argmin(1); return s.edge[i, 2]
        if h != 'laser': return np.full(len(x), float(h))
        return map_coordinates(s.field(n, s.area[n]), [y - s.b[1], x - s.b[0]], order=1, mode='nearest')
    def z(s, key, x, y):
        n, k = key.split('|'); x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); h = s.base(n, x, y) + (RAISE.get(k, 0.) if n in s.raised else 0.)
        if key not in s._d:
            from scipy.spatial import cKDTree
            e = s.edge[shapely.distance(s.cut[n], shapely.points(s.edge[:, :2])) < .03]
            for a, b, line in s.joins:      # level a goes over into level b along an open line
                if a == n: q = shapely.segmentize(LineString(line), 1.); q = np.array(q.coords)[:, :2]; e = np.r_[e, np.c_[q, s.base(b, *q.T) + (RAISE['paving'] if b in s.raised else 0)]]
            s._d[key] = (cKDTree(e[:, :2]), e[:, 2] - s.base(n, *e[:, :2].T) - (RAISE.get(k, 0.) if n in s.raised else 0.)) if len(e) else None
        if s._d[key] is None or not callable(s.height[n]) and s.height[n] not in ('laser', 'edge'): return h
        t, d = s._d[key]; r, i = t.query(np.c_[x, y], k=min(6, len(d))); r, i = r.reshape(len(x), -1), i.reshape(len(x), -1); w = 1 / np.maximum(r, 1e-3)**2; return h + (d[i] * w).sum(1) / w.sum(1) * np.clip(1 - (r[:, 0] - .15) / SOFT, 0, 1)**1.5
    def at(s, x, y):      # height of the ground at one point, outside the houses
        p = Point(x, y)
        for k, g in s.Z.items():
            if k != 'building' and g.distance(p) < 1e-6: return float(s.z(k, x, y)[0])
        k = min((k for k in s.Z if k != 'building'), key=lambda k: s.Z[k].distance(p)); return float(s.z(k, x, y)[0])
    # ground
    def ground(s, step=5.):
        s.built = unary_union([*s.feet.values(), *s.extra]).buffer(.05).buffer(-.05); s.area, s.height, s.cut, left, Z = {}, {}, {}, s.O, {}; s.Z = Z; foot = s.built.buffer(-.3, join_style='mitre').intersection(s.O)
        Z['building'] = foot; left = left.difference(foot)
        only = lambda g: shapely.MultiPolygon(polys(g)); I, D_, U = (lambda a, b: only(shapely.intersection(only(a), only(b), grid_size=.001))), (lambda a, b: only(shapely.difference(only(a), only(b), grid_size=.001))), (lambda a, b: only(shapely.union(only(a), only(b), grid_size=.001))); thin = lambda q, r: q.buffer(-r, join_style='mitre').buffer(r, join_style='mitre'); left = shapely.set_precision(left, .001)
        for n, g, h, k in s.levels:
            q = I(thin(I(g.buffer(0), left), .02), left); s.area[n], s.height[n], s.cut[n] = g, h, q; left = D_(left, q)
            if q.is_empty: continue
            if k: Z[f'{n}|{k}'] = q; continue
            for kind, a in s.surfaces: c = I(thin(I(a, q), .05), q); q = D_(q, c); Z[f'{n}|{kind}'] = U(Z.get(f'{n}|{kind}', Polygon()), c)
            r = f'{n}|{s.rest.get(n, "paving")}'; Z[r] = U(Z.get(r, Polygon()), q)
        assert left.area < 5, f'{left.area:.0f} m2 belong to no level, near {left.representative_point()}'
        s.border(); land = shapely.set_precision(s.O, .01); x0, y0, x1, y1 = land.bounds; grid = [LineString([(x, y0 - 1), (x, y1 + 1)]) for x in np.arange(x0 // step * step, x1, step)] + [LineString([(x0 - 1, y), (x1 + 1, y)]) for y in np.arange(y0 // step * step, y1, step)]
        for k in list(Z): Z[k] = shapely.set_precision(unary_union(polys(Z[k])).simplify(.03), .01); Z[k].is_empty and Z.pop(k)
        edgepts = shapely.segmentize(land.boundary, 2.); fine = unary_union([g for k, g in Z.items() if s.height.get(k.split('|')[0]) == 'laser' or k == 'building']); net = shapely.union_all([edgepts, *[shapely.segmentize(g.boundary, 3.) if s.height.get(k.split('|')[0]) in ('laser', 'edge') else g.boundary for k, g in Z.items()], *shapely.intersection(np.array(grid), fine)], grid_size=.01); F = [f for f in polygonize(net) if f.area > 2e-4]
        pts = np.array([f.representative_point().coords[0] for f in F]); kind = np.full(len(F), '', object); inside = shapely.contains_xy(land, *pts.T)
        for k, g in Z.items(): kind[inside & (kind == '') & shapely.contains_xy(g.buffer(.005), *pts.T)] = k
        rest = np.flatnonzero(inside & (kind == '')); names = list(Z)
        if len(rest): kind[rest] = [names[i] for i in shapely.STRtree(list(Z.values())).nearest(shapely.points(pts[rest]))]
        tri, edges = {}, {}
        for f, k in zip(F, kind):
            if not k: continue
            o = ccw(f)
            for r in (o.exterior, *o.interiors):
                c = [tuple(np.round(p, 2)) for p in r.coords]
                for a, b in zip(c, c[1:]): edges.setdefault((min(a, b), max(a, b)), []).append((k, a < b))
            if k != 'building': tri.setdefault(k, []).append(flat(f))
        have = 0
        for i, (k, v) in enumerate(tri.items()):
            t = np.concatenate(v); T = np.dstack([t, s.z(k, t[..., 0].ravel(), t[..., 1].ravel()).reshape(t.shape[:2])]); have += np.abs(turn(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])).sum() / 2; tex, tile, c = LOOK[k.split('|')[1]]; p = t.reshape(-1, 2); s.S('floor_' + tex).add(T, (np.array(lin(c)) * (1 + .10 * noise(p, 38., i) + .07 * noise(p, 9., i + 1))[:, None]).reshape(T.shape), t / tile)
        want = land.difference(Z['building']).area; assert abs(have - want) < .004 * want, (have, want)
        s.drops = []; s.rail = []; s.closed = []; rim = cKDTree(s.edge[:, :2])
        for (a, b), l in edges.items():
            if len(l) == 2 and l[0][0] != l[1][0] and 'building' in (l[0][0], l[1][0]):      # ground higher than the roof of the house below it: the cliff goes on behind the house
                k, on = l[l[0][0] == 'building']; x, y = np.array([a, b] if on else [b, a]).T; h = s.z(k, x, y); i = min(s.feet, key=lambda i: s.feet[i].distance(Point(x.mean(), y.mean())))
                if h.max() > s.houses[i]['eaves'] - 1: L = np.hypot(*np.diff([x, y]))[0]; t = (x[0] + y[0]) / 4; d = h.min() - 14; s.S('cliff').quad([x[0], y[0], d], [x[1], y[1], d], [x[1], y[1], h[1]], [x[0], y[0], h[0]], lin('#ddd2b4'), [(t, d / 4), (t + L / 4, d / 4), (t + L / 4, h[1] / 4), (t, h[0] / 4)])
                continue
            if len(l) == 1 and l[0][0] != 'building':      # the outline: where our ground does not meet the one outside, a strip closes the side, or one looks under the world
                k, on = l[0]; X = np.linspace(*((a, b) if on else (b, a)), 1 + int(np.ceil(np.hypot(*np.subtract(b, a)) / .3))); X = np.c_[X, np.linspace(*s.z(k, *X[[0, -1]].T), len(X))]      # pieces of 30 cm: ours is straight from corner to corner, the ground outside bends between them
                for x, y, h in ((np.array(c).T) for c in zip(X, X[1:])):
                    i = rim.query(np.c_[x, y])[1]; e, f = s.edge[i, 2], s.beyond[i]; e = np.where(f - e > .3, e, f); e = np.where(np.abs(e - h) > np.abs(s.edge[i, 2] - h), e, s.edge[i, 2])      # over 30 cm up it is a wall of the city's own
                    if np.hypot(*(s.edge[i, :2] - np.c_[x, y]).T).max() < .3 and np.abs(h - e).max() > .02:
                        p, q = (0, 1) if (h - e).sum() > 0 else (1, 0); lo, hi = np.minimum(h, e) - .03, np.maximum(h, e); t = (x[p] + y[p]) / 4; L = np.hypot(*np.diff([x, y]))[0]; m, c = ('cliff', '#ddd2b4') if (hi - lo).max() > 1.2 else ('kerb', '#b9b5aa')
                        s.S(m).quad([x[p], y[p], lo[p]], [x[q], y[q], lo[q]], [x[q], y[q], hi[q]], [x[p], y[p], hi[p]], lin(c), [(t, lo[p] / 4), (t + L / 4, lo[q] / 4), (t + L / 4, hi[q] / 4), (t, hi[p] / 4)]); s.closed.append((round(float(np.abs(h - e).max()), 2), round(float(x[0]), 1), round(float(y[0]), 1)))
                continue
            if len(l) != 2 or l[0][0] == l[1][0]: continue
            x, y = np.array([a, b]).T; h = [s.z(k, x, y) for k, _ in l]; up = 0 if (h[0] - h[1]).sum() > 0 else 1; hi, lo = h[up], h[1 - up]; d = (hi - lo).max()
            if d < .015: continue
            p, q = (0, 1) if l[up][1] else (1, 0); A, B, C, D = ([x[p], y[p], lo[p]], [x[q], y[q], lo[q]], [x[q], y[q], hi[q]], [x[p], y[p], hi[p]]); ku, kl = l[up][0], l[1 - up][0]; L = np.hypot(*np.diff([x, y]))[0]
            m = s.wall_of.get(ku.split('|')[0]) or s.wall_of.get(kl.split('|')[0]) or ('cliff' if d > 1.2 else 'kerb'); m, c = m if type(m) is tuple else (m, dict(cliff='#ddd2b4', block='#cfc8b6', kerb='#b9b5aa')[m]); t = (x[p] + y[p]) / 4; s.S(m).quad(A, B, C, D, lin(c), [(t, lo[p] / 4), (t + L / 4, lo[q] / 4), (t + L / 4, hi[q] / 4), (t, hi[p] / 4)])
            if d > .32: s.walls += [[x[q], y[q], x[p], y[p], lo.min() - 1, hi.max() - .05], [x[p], y[p], x[q], y[q], hi.min() - .3, hi.max() + 1.2]]; s.drops.append((d, x.mean(), y.mean()))      # below: free side is the lower one; above: a parapet
            if d > .7 and ku.split('|')[1] in ('paving', 'steps', 'sett', 'slabs', 'gravel') and 'st' not in kl[:2]: s.rail.append(((x[p], y[p], hi[p]), (x[q], y[q], hi[q]), ku))
        print(len(s.closed), 'open sides at the outline closed, highest', sorted(s.closed, reverse=True)[:5])
        return s
    # houses
    def lowest(s, P): q = shapely.segmentize(P.buffer(.4, join_style='mitre').exterior, 2.); return min(s.at(*p) for p in q.coords)
    def body(s, ring, eaves, wall, foot=None, mat='plaster', tex=4.):
        """Walls of a house up to the eaves; ring: corners, or a polygon with courts."""
        P = ccw(ring if hasattr(ring, 'interiors') else Polygon(ring)); W = lin(wall); g = foot if foot is not None else s.lowest(P) - 1.
        for q in (P.exterior, *P.interiors):
            c = np.array(q.coords)[:, :2]
            for a, b in zip(c, c[1:]): L = np.hypot(*(b - a)); s.S(mat).quad([*a, g], [*b, g], [*b, eaves], [*a, eaves], W, [(0, g / tex), (L / tex, g / tex), (L / tex, eaves / tex), (0, eaves / tex)])
        return P
    def front(s, a, b, colour='#cfc8b8'):
        """Tools for one wall from a to b (free side on the right): slab(x0, x1, z0, z1, d) = stone standing out by d; pane(x0, x1, z0, z1, material, colour, out); at(x, out, z)."""
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); u = (b - a) / L; o = np.array([u[1], -u[0]]); st = lin(colour); at = lambda x, d, z: [*(a + u * x + o * d), z]
        def slab(x0, x1, z0, z1, d, base=0., col=None, mat='stone', near=False): M = (s.N if near else s.S)(mat); c = lin(col) if col else st; M.box(at((x0 + x1) / 2, base + d / 2, z0), u, (x1 - x0, d, z1 - z0), c); M.quad(at(x0, base, z0), at(x1, base, z0), at(x1, base + d, z0), at(x0, base + d, z0), c)
        return L, u, o, slab, lambda x0, x1, z0, z1, mat, col, out=.05: s.pane(s.S(mat), a, u, o, x0, x1, z0, z1, lin(col), out), at
    def carved(s, make, zero, u, fine=0):
        """Piece of parts/carved, make(lod), at zero with its right side along u: the plain version in floor.glb as riv_carved (near.js hides it near by), the fine one in part.glb, rounded faces apart from flat ones."""
        u = np.asarray(u, float) / np.hypot(*u); o = np.array([u[1], -u[0]])
        for lod, near in ((2, False), (fine, True)):
            m = make(lod); v, t, c = m.tris(); T = np.c_[np.asarray(zero[:2]) + v[:, :1] * o + v[:, 1:2] * u, v[:, 2] + zero[2]][t]; C = c[t]; k = np.repeat(np.array(m.s, bool), [len(f) - 2 for f in m.f])
            if near: s.N('stonework').add(T[~k], C[~k]); s.fine.append((T[k], C[k]))
            else: s.S('carved').add(T, C)
    def figure(s, name, zero, look, size=1.):
        """Figure of parts/statues/cache at zero, looking along look: plain one in floor.glb as riv_carved (hidden near by), fine one in part.glb."""
        o = np.asarray(look, float) / np.hypot(*look)
        for e in ('_far', ''):
            z = np.load(P / f'statues/cache/{name}{e}.npz'); v = z['v'].astype(float) * size; T = np.c_[np.asarray(zero[:2]) + v[:, :1] * o + v[:, 1:2] * np.array([-o[1], o[0]]), v[:, 2] + zero[2]][z['f']]; C = z['col'].astype(float)[z['f']]
            if e: s.S('carved').add(T, C)
            else: s.fine.append((T, C))
    def lay(s, q):      # height of the drawn floor at points q (n, 2), after ground(); nan where none lies
        T = np.concatenate([v.get()[0] for k, v in s.soup.items() if k.startswith('floor_') and v.n]); a, i = shapely.STRtree(shapely.polygons(T[..., :2])).query(shapely.points(q), 'intersects'); T = T[i]; u, v, w = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], q[a] - T[:, 0, :2]
        d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; ok = np.abs(d) > 1e-9; a, T, u, v, w, d = a[ok], T[ok], u[ok], v[ok], w[ok], d[ok]; z = T[:, 0, 2] + (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / d * u[:, 2] + (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / d * v[:, 2]
        out = np.full(len(q), -np.inf); np.maximum.at(out, a, z); return np.where(np.isfinite(out), out, np.nan)
    def barrier(s, line, h, colour, thick=.3, mat='plaster'):      # free-standing wall, stops the walk on both sides
        for a, b in zip(line, line[1:]):
            n = max(1, int(np.hypot(b[0] - a[0], b[1] - a[1]) // 4)); q = [np.array(a) + (np.array(b) - a) * i / n for i in range(n + 1)]
            for c, d in zip(q, q[1:]): u = (d - c) / np.hypot(*(d - c)); z = [s.at(*c), s.at(*d)]; s.S(mat).box([*(c + d) / 2, min(z) - .5], u, (np.hypot(*(d - c)), thick, max(z) - min(z) + h + .5), lin(colour)) if mat else None; s.walls += [[*c, *d, min(z) - .6, max(z) + h], [*d, *c, min(z) - .6, max(z) + h]]
    def hip(s, P, eaves, top, colour='#a8512f', out=.35, mat='tiles', steep=None, stop=None):
        """Tiled roof with the same slope on every side: rings drawn inwards. steep: rise over run, else from the laser top. stop: flat above that height."""
        P = P.buffer(out, join_style='mitre').simplify(.15); D = shapely.maximum_inscribed_circle(P).length; m = steep or float(np.clip((top - eaves) / max(D, 1.), .15, .8)); D = min(D, (stop - eaves) / m) if stop else D; M = s.S(mat); C = np.array(lin(colour)); prev, h = P, 0.
        for d in [*np.linspace(0, D * .97, max(4, int(D / 1.1)) + 1)[1:]]:
            q = P.buffer(-d, join_style='mitre', mitre_limit=3); q = q if not q.is_empty else Polygon(); ring = prev.difference(q); t = flat(ring)
            if len(t): T = np.dstack([t, eaves + np.where(shapely.distance(prev.boundary, shapely.points(t)) < .002, h, d) * m]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); M.add(T, C * (1 + .05 * noise(T.mean(1)[:, :2], 7., 3))[:, None], T[..., :2] / 2)
            prev, h = q, d
            if q.is_empty: break
        if not prev.is_empty: t = flat(prev); M.add(np.dstack([t, np.full(t.shape[:2], eaves + h * m)]), C, t / 2)
        i = P.buffer(-out - .02, join_style='mitre'); t = flat(P.difference(i))[:, ::-1]; s.S('stone').add(np.dstack([t, np.full(t.shape[:2], eaves - .02)]), lin('#b5ad9b'), t / 4)
        for q in (ccw(P).exterior, *ccw(P).interiors):
            c = np.array(q.coords)[:, :2]
            for a, b in zip(c, c[1:]): s.S('stone').quad([*a, eaves - .02], [*b, eaves - .02], [*b, eaves + .06], [*a, eaves + .06], lin('#a08a78'))
    def free(s, a, b, own=None):      # does this side of a house look into the open?
        L = np.hypot(*(b - a)); u = (b - a) / max(L, 1e-9); o = np.array([u[1], -u[0]]); q = [(a + b) / 2 + o * .7, a + u * L * .2 + o * .7, b - u * L * .2 + o * .7]; return sum(not s.built.contains(Point(p)) for p in q) >= 2
    def pane(s, M, a, u, o, x0, x1, z0, z1, col, out=.03): p, q = a + u * x0 + o * out, a + u * x1 + o * out; M.quad([*p, z0], [*q, z0], [*q, z1], [*p, z1], col, [(0, 0), ((x1 - x0) / 2, 0), ((x1 - x0) / 2, (z1 - z0) / 2), (0, (z1 - z0) / 2)])
    def windows(s, P, eaves, storey=3.35, bay=3.1, w=1.15, h=1.75, top=.95, doors=True, stone='#c9c2b2'):
        """Rows of windows from the eaves down; the lowest row that touches the ground gets doors."""
        G, S_, D, B = s.S('glass'), s.S('stone'), s.S('door'), s.N('bars'); P = ccw(P); k = 0
        for a, b in [e for q in (P.exterior, *P.interiors) for c in [np.array(q.coords)[:, :2]] for e in zip(c, c[1:])]:
            L = np.hypot(*(b - a))
            if L < 2.4 or not s.free(a, b): continue
            u = (b - a) / L; o = np.array([u[1], -u[0]]); n = max(1, int(L // bay)); W = L / n; g = [s.at(*(a + u * W * (i + .5) + o * .8)) for i in range(n)]
            for i in range(n):
                m = W * (i + .5); z = eaves - top
                while z - h > g[i] + .75: s.pane(S_, a, u, o, m - w / 2 - .16, m + w / 2 + .16, z - h - .16, z + .2, lin(stone), .025); s.pane(G, a, u, o, m - w / 2, m + w / 2, z - h, z, lin('#262d33'), .05); z -= storey
                if doors and z - g[i] > 2.1: d = (i + k) % 3 == 1; s.pane(S_, a, u, o, m - w / 2 - .2, m + w / 2 + .2, g[i] - .6 if d else z - min(h, z - g[i] - .5) - .12, z + .2, lin(stone), .025); s.pane(D if d else G, a, u, o, m - w / 2, m + w / 2, g[i] - .5 if d else z - min(h, z - g[i] - .5), z, lin(['#31483e', '#5a3a2a', '#3c4650'][k % 3]) if d else lin('#262d33'), .05)
            for z0, z1, q in ((eaves - .42, eaves - .02, .16),): p0, p1 = a + o * q, b + o * q; S_.quad([*p0, z0], [*p1, z0], [*p1, z1], [*p0, z1], lin(stone)); S_.quad([*b, z0], [*a, z0], [*p0, z0], [*p1, z0], lin(stone))      # cornice with its underside
            k += 1
    def plain(s, colours, flat_ids=()):
        for j, (i, h) in enumerate(s.houses.items()):
            if h['own'] or i in s.own: continue
            P = s.feet[i].simplify(.2); wall = colours.get(i) or ['#e6dfcf', '#d9cfb8', '#e9e4da', '#dcc7a0', '#d8b9a6', '#e3d8bf'][j % 6]; e = max(h['eaves'], (h['middle'] or 0) - 1.5); P = s.body(P.exterior.coords, e, wall); s.windows(P, e)
            if i in flat_ids or P.area < 40 or h['top'] - e < .8: t = flat(P); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], e - .02)]), lin('#a49c8f'), t / 4)
            else: s.hip(P, e, h['top'])
    def solid(s):      # walk walls round every house
        for q in polys(s.built.simplify(.08)):
            for r in (shapely.geometry.polygon.orient(q, -1).exterior, *shapely.geometry.polygon.orient(q, -1).interiors):
                c = np.array(r.coords)[:, :2]
                for a, b in zip(c, c[1:]):
                    if s.O.buffer(.5).intersects(LineString([a, b])): u = (b - a) / max(np.hypot(*(b - a)), 1e-9); h = [s.at(*(p + np.array([-u[1], u[0]]) * .4)) for p in (a, b, (a + b) / 2)]; s.walls.append([*a, *b, min(h) - 1.5, max(h) + 5])
    def railing(s, colour='#20372c', step=2., real=lambda x, y, z: False):
        """Stand-in for the iron railing on every open edge: stone coping, posts, two bars. data/railing.json: the lines for the stairs team. real: where their railing stands already (both ends), there only the coping."""
        out = []
        for a, b, k in s.rail:
            a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)[:2])
            if L < .05: continue
            out.append([[round(float(v), 2) for v in a], [round(float(v), 2) for v in b]]); u = (b - a) / L; n = np.array([-u[1], u[0], 0]) * .12; B = s.N('bars'); up = np.array([0, 0, 1.]); C = lin('#c9c1ad'); K = s.S('stone'); p, q = a + n, b + n; K.quad(a - n + up * .1, b - n + up * .1, q + n + up * .1, p + n + up * .1, C); K.quad(a - n, b - n, b - n + up * .1, a - n + up * .1, C); K.quad(q + n, p + n, p + n + up * .1, q + n + up * .1, C); K.quad(a - n, a, b, b - n, C)      # last: the underside of the part that sticks out, or one sees the sky through it from the street
            if '|steps' in k: K.quad(b - n, q + n, q + n + up * .1, b - n + up * .1, C); K.quad(p + n, a - n, a - n + up * .1, p + n + up * .1, C)      # on steps the ends show
            if real(*out[-1][0]) and real(*out[-1][1]): continue
            for h, w in ((.32, .02), (1.02, .03)): B.rod(a + n * .6 + up * h, b + n * .6 + up * h, w, lin(colour), 4)
            for t in np.arange(0, L, step if L > .8 else 9): B.rod(a + n * .6 + u * t, a + n * .6 + u * t + up * 1.05, .022, lin(colour), 4)
        (s.D / 'data/railing.json').write_text(json.dumps(out)); print(len(out), 'pieces of railing,', round(sum(np.hypot(*(np.subtract(b, a))[:2]) for a, b in out)), 'm')
    def flight(s, name, region, a, b, z0, z1, n, kind='steps'):
        """n steps of the same height from height z0 at a to z1 at b, cut out of a region; one level a step, height of the step itself."""
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); u = (b - a) / L; v = np.array([-u[1], u[0]]) * 40; out = []
        for i in range(n):
            t0, t1 = L * i / n if i else -40, L * (i + 1) / n if i < n - 1 else 40; q = Polygon([a + u * t0 - v, a + u * t1 - v, a + u * t1 + v, a + u * t0 + v]).intersection(region); out.append((f'st{name}{i}', q, z0 + (z1 - z0) * (i + 1) / n, kind))
        return out
    def trees(s, skip=Polygon(), kinds=None, more=()):
        TREES = {'olive': 5.55, 'young': 6.28, 'nettle': 9.12, 'jacaranda': 9.63, 'plane': 16.2, 'pine': 13.4, 'palm': 14.5}; r = np.random.default_rng(8); out = {}; road = unary_union([g for k, g in s.Z.items() if k.split('|')[-1] in ('asphalt', 'sett') or k.startswith('st')]).buffer(-.6); path = unary_union([g for k, g in s.Z.items() if k.endswith('|gravel')]).buffer(.6)
        for x, y, _, t in [*json.loads((s.D / 'data/tree_tops.json').read_text()), *more]:
            p = Point(x, y); h = t
            if not s.O.contains(p) or h < 2.6 or s.built.buffer(1.).contains(p) or skip.contains(p) or road.contains(p): continue
            if path.contains(p): p = path.boundary.interpolate(path.boundary.project(p)); x, y = p.x, p.y      # beside the path, not on it
            k = kinds(x, y, h) if kinds else None; k = k or (r.choice(['olive', 'young']) if h < 6.5 else r.choice(['nettle', 'jacaranda']) if h < 11 else r.choice(['plane', 'jacaranda'], p=[.7, .3])); out.setdefault(str(k), []).append([round(float(x), 1), round(float(y), 1), round(s.at(x, y) + .02, 2), round(r.uniform(0, 360)), round(min(h, 24) * 1.05 / TREES[k], 2), round(min(h, 24), 1)])
        (s.D / 'data/trees.json').write_text(json.dumps(out)); print({k: len(v) for k, v in out.items()}, 'trees')
    def save(s):
        if s.fine: s.objects.append(('carved', *(np.concatenate(q) for q in zip(*s.fine)), None, None, 'part'))
        for o, (name, T, C, U, tex, where) in enumerate(s.objects):      # thin folds, both faces within 1 cm, cancel each other's rounded shading in glb.py: they stay flat
            if tex: continue
            C = np.broadcast_to(C, T.shape); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-7; T, C, n = T[ok], C[ok], n[ok]
            while True:
                q, i = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True); a = np.zeros((len(q), 3)); np.add.at(a, i.ravel(), np.repeat(n, 3, 0)); thin = (np.linalg.norm(a, axis=1) < 1e-9)[i.ravel()].reshape(-1, 3).any(1)
                if not thin.any(): break
                (s.N('stonework') if where == 'part' else s.S('carved')).add(T[thin], C[thin]); T, C, n = T[~thin], C[~thin], n[~thin]
            s.objects[o] = (name, T, C, U, tex, where)
        for k, v in s.soup.items():
            if k.startswith('floor_') and v.n: T = v.get()[0]; bad = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < -1e-3; assert not bad.any(), (k, int(bad.sum()), T[bad][0])
        def write(soup, f, objects=()):
            G = Glb()
            for k, v in soup.items():
                if v.n: tex, rough = (k[6:], .93) if k.startswith('floor_') else MAT[k]; T, C, U = v.get(); G.mesh(k, T, C, G.material('riv_' + k, rough, tex, metal=.4 if k == 'iron' else 0), U if tex else None)
            for n, T, C, U, tex in objects: G.mesh(n, T, C, G.material('riv_' + ('sign_' + n if tex else 'statue'), .85, tex, mask=bool(tex)), U, smooth=tex is None)
            G.save(s.D / f)
        write(s.soup, 'floor.glb', [o[:5] for o in s.objects if o[5] == 'floor']); write(s.more, 'part.glb', [o[:5] for o in s.objects if o[5] == 'part']); (s.D / 'data/walk.json').write_text(json.dumps([[round(float(x), 2) for x in w] for w in s.walls], separators=(',', ':')))
        s.drops.sort(reverse=True); print(len(s.walls), 'walk walls; highest drops', [(round(float(d), 1), round(float(x)), round(float(y))) for d, x, y in s.drops[:6]]); print({k: v.n for k, v in {**s.soup, **{'near ' + k: v for k, v in s.more.items()}}.items()})
if __name__ == '__main__':
    sys.modules['stand'] = sys.modules['__main__']; name = sys.argv[1]; module('site_' + name, P / name / 'site.py').build(Stand(name)).save()
