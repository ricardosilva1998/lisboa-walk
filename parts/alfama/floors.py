# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every floor of the place -> cache/floors.npz (read by floor_build.py) and data/kerbs.json.   $U parts/alfama/floors.py
Streets: the simple city's own triangles whose middle lies inside our outline (so no gap at the border), cut out where the terraces lie. Terraces: flat, laid out by zones.py, fitted to the street where they meet it."""
import json, sys
import numpy as np, shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from study import HERE, ROOT, scan, at
import zones as Z, lines
sys.path.insert(1, str(ROOT / 'parts/castle'))
KIND = dict(asphalt='sett', sett='sett', tram='sett', lane='sett', rail='sett', tram_up='sett', ballast='sett', square='cubes', pavement='cubes', path='cubes', steps='step', stone='kerb', block='yard', green='soil', quay='kerb', pool='cubes')
SIZE = dict(sett=4, cubes=3, brick=2, lioz=2.4, kerb=1.2, yard=3, soil=3, black=3, white=3, step=2.4, steel=1, groove=1, skirt=1.2, slab=4.8, square=3, flag=7., blocks=3.2)
def city():
    from city import tiles; from study import CITY; ground = lambda *box: tiles(CITY, *box)      # castle's ground() knows only its own hill
    O = json.loads((HERE / 'data/outline.json').read_text())['outline']; p = np.array(O); T, K, _ = ground(*p.min(0) - 2, *p.max(0) + 2); c = T.mean(1); m = shapely.contains_xy(Polygon(O), c[:, 0], c[:, 1]); return Polygon(O), T[m], K[m], T, K
def area2(T): return (T[:, 1, 0] - T[:, 0, 0])*(T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1])*(T[:, 2, 0] - T[:, 0, 0])
def plane(t):
    a = t[0]; n = np.cross(t[1] - a, t[2] - a); return lambda x, y: a[2] - (n[0]*(x - a[0]) + n[1]*(y - a[1]))/n[2]
def tri(poly, step=0., line=()):
    """Triangles (n, 3, 2) of a polygon with holes, with inner points every `step` metres."""
    out = []
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type != 'Polygon' or g.area < 1e-3: continue
        if step:
            g = shapely.segmentize(g, step); x0, y0, x1, y1 = g.bounds; X, Y = np.meshgrid(np.arange(x0 + step/2, x1, step), np.arange(y0 + step/2, y1, step)); ok = shapely.contains_xy(g.buffer(-step*.45), X, Y); P = np.c_[X[ok], Y[ok]]
            if len(P): cell = shapely.box(P[:, 0] - step/2, P[:, 1] - step/2, P[:, 0] + step/2, P[:, 1] + step/2); parts = [g.difference(unary_union(cell))] + list(cell)
            else: parts = [g]
        else: parts = [g]
        for q in parts:
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type == 'Polygon' and r.area > 1e-5: out += [np.array(t.exterior.coords)[:3, :2] for t in shapely.constrained_delaunay_triangles(r).geoms]
    T = np.array(out).reshape(-1, 3, 2); flip = area2(T) < 0; T[flip] = T[flip][:, ::-1]; return T
class Floor:
    def __init__(s): s.T, s.M, s.U = [], [], []
    def add(s, T, mat, uv=None): T = np.asarray(T, float).reshape(-1, 3, 3); s.T.append(T); s.M += [mat]*len(T); s.U.append(np.full((len(T), 3, 2), np.nan) if uv is None else np.asarray(uv, float).reshape(-1, 3, 2))
def split(T, K, most):
    """Halve every edge longer than `most`: the rule looks at the edge alone, so neighbours stay joined."""
    for _ in range(6):
        L = np.linalg.norm(T - np.roll(T, -1, 1), axis=2); k = L.argmax(1); m = L.max(1) > most
        if not m.any(): break
        t = T[m]; i = np.arange(len(t)); a, b, c = t[i, k[m]], t[i, (k[m] + 1) % 3], t[i, (k[m] + 2) % 3]; h = (a + b)/2; T = np.concatenate([T[~m], np.stack([a, h, c], 1), np.stack([h, b, c], 1)]); K = np.concatenate([K[~m], K[m], K[m]])
    return T, K
def terraces():
    U = lambda *p: unary_union([Polygon(q) for q in p]); r = lambda g, d: g.buffer(-d).buffer(2*d).buffer(-d)
    paths = unary_union([LineString(p).buffer(1.15) for p in Z.PATHS] + [Point(Z.ROUND[0]).buffer(Z.ROUND[1] + 1.0)]); garden = Polygon(Z.GARDEN); edge = LineString([(674.0, -482.1), (688.2, -470.5), (703.1, -463.1)]); walk = edge.buffer(4.3); church = LineString([(669, -458.5), (678.2, -454.5), (680.2, -457.6), (695.5, -449.1)]).buffer(1.7)
    beds = [r(g, .35).simplify(.03) for g in garden.buffer(-.7).difference(unary_union([paths, walk, church])).geoms]; beds = [g for g in beds if g.area > 2]; hub = Point(Z.ROUND[0]).buffer(Z.ROUND[1] - 1.0); beds.append(hub)
    return garden, beds, walk.intersection(garden)
def cathedral():
    """Landing (z 15.12), steps and porch of the Se, after the lines of its own steps (se.py) and the laser. slope(): just under the treads, so that one can walk up."""
    from place import world, local
    import ast; T0, T1 = (ast.literal_eval(next(l for l in (HERE / 'se.py').read_text().splitlines() if l.startswith(n + ' = '))[5:]) for n in ('T0', 'T1'))      # se.py itself loads only inside Blender
    w = lambda p: Polygon([world(*q) for q in p]); a, b = np.array(T0), np.array(T1); q = np.linspace(0, 1, 10)[:, None, None]; fan = np.concatenate(a*(1 - q) + b*q); from scipy.interpolate import LinearNDInterpolator
    a0 = a + (.2, 0); f = LinearNDInterpolator(np.r_[a0 + (.1, 0), fan], np.r_[np.full(len(a), 15.09), np.repeat(np.linspace(15.12, 13.70, 10), len(a)) - .18])      # the landing ends .2 m behind the first edge, under the slab of the steps
    def slope(x, y): return np.nan_to_num(f(np.stack(local(np.asarray(x), np.asarray(y)), -1)), nan=0.)
    return w([*a0, (1.1, 15.0)]), w([*a0, *T1[::-1]]), w([(.9, -2.6), (9.3, -2.6), (9.3, 7.), (.9, 7.)]), slope
ROAD = ['sett', 'tram', 'lane', 'asphalt']; PAVE = ['pavement', 'square', 'block', 'green', 'path', 'yard']
def surface(area, degree, reach=None):
    """Smooth surface through the laser's ground in a polygon -> f(x, y). `reach`: outside this polygon the value of its nearest point (near walls the laser's ground climbs)."""
    x0, y0, x1, y1 = area.bounds; g = np.stack(np.meshgrid(np.arange(x0, x1, .5), np.arange(y0, y1, .5)), -1).reshape(-1, 2); g = g[shapely.contains_xy(area, *g.T)]; z = at(scan('ground'), *g.T); g, z = g[np.isfinite(z)], z[np.isfinite(z)]; cx, cy = g.mean(0)
    f = lambda x, y: np.stack([((np.asarray(x) - cx)/20)**i*((np.asarray(y) - cy)/20)**j for i in range(degree + 1) for j in range(degree + 1 - i)], -1); k = np.ones(len(g), bool)
    for _ in range(12): c = np.linalg.lstsq(f(*g[k].T), z[k], rcond=None)[0]; r = np.abs(z - f(*g.T) @ c); k = r < max(.12, 2.5*np.median(r))
    assert k.mean() > .7 and np.median(r[k]) < .06, 'the laser no longer fits'; reach = reach or area
    def value(x, y): p = shapely.points(np.c_[np.ravel(x), np.ravel(y)]); q = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(reach, p), 0)); return (f(*q.T) @ c).reshape(np.shape(x))
    return value
def joined(T, K, inner, fit):
    """Height of the pavement in a zone: at the kerb the road plus 12 cm, at the pavement beside the zone as high as that, from 2.3 m on `fit`."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lying = np.abs(n[:, 2]) > .5*np.linalg.norm(n, axis=1); m = T.mean(1); road = np.isin(K, ROAD); P = shapely.polygons(T[:, :, :2]); by = lying & (shapely.distance(P, inner) < 8); by[by] &= np.abs(T[by][:, :, 2] - fit(T[by][:, :, 0], T[by][:, :, 1])).max(1) < 1.6
    G = [(lines.Height(T[q]), unary_union(P[q].tolist()), up) for q, up in ((by & road, .12), (by & ~road & ~shapely.contains_xy(inner, m[:, 0], m[:, 1]), 0.)) if q.any()]
    def near(H, q):                                                                          # height of the nearest triangle: a point on an edge can fall just outside all of them by rounding
        j = H.tree.nearest(shapely.points(q)); return H.T[j, 0, 2] + H.a[j]*(q[:, 0] - H.T[j, 0, 0]) + H.b[j]*(q[:, 1] - H.T[j, 0, 1])
    def height(x, y):
        p = shapely.points(np.c_[np.ravel(x), np.ravel(y)]); d = np.stack([shapely.distance(u, p) for _, u, _ in G]); g = np.stack([near(H, shapely.get_coordinates(shapely.get_point(shapely.shortest_line(u, p), 0))) + up for H, u, up in G]); i = d.argmin(0); j = np.arange(len(p)); t = np.clip(d[i, j]/2.3, 0, 1); z = fit(np.ravel(x), np.ravel(y)); g = g[i, j]; return (g + (z - g)*t*t*(3 - 2*t)).reshape(np.shape(x))
    return G, height
def mouths(T, K):
    """Where a lane meets the street the simple city keeps the lane at pavement height, with a kerb across it: here the lane runs down to the street within 2.5 m and that kerb goes."""
    key = lambda p: (round(float(p[0])*50), round(float(p[1])*50)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lying = (np.abs(n[:, 2]) > .5*np.linalg.norm(n, axis=1)) & (np.abs(n[:, 2]) > 1e-4); E = {}
    for t, k in zip(T[lying & np.isin(K, ROAD)], K[lying & np.isin(K, ROAD)]):
        for i in range(3): a, b = t[i], t[(i + 1) % 3]; E.setdefault(frozenset((key(a), key(b))), []).append((k == 'lane', a, b))
    M = [sorted(e, key=lambda q: q[0]) for e in E.values() if len(e) == 2 and e[0][0] != e[1][0]]; M = [(s[1:], l[1:]) for s, l in M if .03 < np.mean([l[1][2], l[2][2]]) - np.mean([s[1][2], s[2][2]]) < .2]
    if not M: return T, K
    L = unary_union([LineString([a[:2], b[:2]]) for (a, b), _ in M]); low = {key(p): p[2] for s, _ in M for p in s}; P = np.array([(*p[:2], p[2] - low[key(p)]) for _, l in M for p in l]); lane = K == 'lane'; v = T[lane].reshape(-1, 3); d = shapely.distance(L, shapely.points(v[:, :2])); t = np.clip(1 - d/2.5, 0, 1)
    v[:, 2] -= P[cKDTree(P[:, :2]).query(v[:, :2])[1], 2]*t*t*(3 - 2*t); T = T.copy(); T[lane] = v.reshape(-1, 3, 3); gone = (K == 'stone') & shapely.contains_xy(shapely.line_merge(L).buffer(.3, cap_style='flat'), *T.mean(1)[:, :2].T); print('lane mouths', len(getattr(shapely.line_merge(L), 'geoms', [L])), 'kerb faces taken away', gone.sum()); return T[~gone], K[~gone]
def level_road(T, K):
    """The street beside the square before the Se on the laser's height, fading out towards the rest of the street."""
    R_ = Polygon(Z.SQUARE_ROAD); W = LineString(Z.WALL); g = R_.difference(W.buffer(1.5)).intersection(Polygon([(341, -586), (349, -585), (353, -594), (357, -600), (353, -606), (349.5, -606), (345, -599)])); fit = surface(g.buffer(1.), 2); e = R_.exterior
    m = np.isin(K, ROAD) & shapely.contains_xy(R_, *T.mean(1)[:, :2].T); m[m] = np.abs(T[m][:, :, 2] - fit(T[m][:, :, 0], T[m][:, :, 1])).max(1) < 1.2; T = T.copy(); v = T[m]; w = np.clip(shapely.distance(e, shapely.points(v[:, :, :2].reshape(-1, 2))).reshape(-1, 3)*shapely.contains_xy(R_, v[:, :, 0], v[:, :, 1])/3., 0, 1); w = w*w*(3 - 2*w); d = w*(fit(v[:, :, 0], v[:, :, 1]) - v[:, :, 2]); v[:, :, 2] += d; T[m] = v; print('street by the square moved by up to', round(float(np.abs(d).max()), 2), 'm'); return T
def saudade(T, K):
    """The tip where Rua da Saudade meets Rua Augusto Rosa on the laser's height (the city is up to 70 cm above it) -> triangles, height of the bank laid anew (zones.SAUDADE_BANK): above the wall as high as the pavement beside it, below it as high as the strip of pavement left along the kerb, towards the side street as high as that."""
    R_ = Polygon(Z.SAUDADE_RIM + [(531.5, -566.9)]); rim = LineString(Z.SAUDADE_RIM); T = T.copy(); m = shapely.contains_xy(R_, *T.mean(1)[:, :2].T) | shapely.contains_xy(R_, T[:, :, 0], T[:, :, 1]).any(1); v = T[m]; q = v[:, :, :2].reshape(-1, 2); g = np.nanmean([at(scan('ground'), q[:, 0] + dx, q[:, 1] + dy) for dx, dy in ((0, 0), (.6, 0), (-.6, 0), (0, .6), (0, -.6))], 0)
    w = np.clip(shapely.distance(rim, shapely.points(q))/2, 0, 1)*shapely.contains_xy(R_, *q.T); w = w*w*(3 - 2*w); d = np.clip(g - v[:, :, 2].reshape(-1), -1, .15)*w; road = np.isin(K[m], ROAD).repeat(3)
    v[:, :, 2] += np.where(np.isfinite(d), d, 0).reshape(-1, 3); T[m] = v; print('tip of Rua da Saudade moved by', np.round([d[road].min(), d[road].max()], 2))
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .5*np.linalg.norm(n, axis=1) + 1e-9; c = T.mean(1); box = lie & (c[:, 0] > 518) & (c[:, 0] < 545) & (c[:, 1] > -575) & (c[:, 1] < -555); B = Polygon(Z.SAUDADE_BANK); W = LineString(Z.SAUDADE_WALL)
    kinds = lambda k, on: box & np.isin(K, k) & on; road = T[kinds(ROAD, c[:, 1] < -567.2)]; side = T[kinds(ROAD, (c[:, 1] > -566.9) & (c[:, 0] > 532.5))]; walk = T[kinds(['pavement'], (c[:, 1] > -564.6) & ~shapely.contains_xy(B, c[:, 0], c[:, 1]))]
    def beside(t):
        H, u = lines.Height(t), shapely.polygons(t[:, :, :2])
        def f(q): p = shapely.points(q); tree = shapely.STRtree(u); j = tree.nearest(p); o = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(u[j], p), 0)); return H.T[j, 0, 2] + H.a[j]*(o[:, 0] - H.T[j, 0, 0]) + H.b[j]*(o[:, 1] - H.T[j, 0, 1]), shapely.distance(u[j], p) + .02
        return f
    strip = T[kinds(['pavement'], (c[:, 1] < -566.4) & (c[:, 0] > 524) & (c[:, 0] < 538) & (c[:, 1] > -568.5) & ~shapely.contains_xy(B, c[:, 0], c[:, 1]))]; lo, si, up = beside(strip), beside(side), beside(walk); above = B.intersection(Polygon([*Z.SAUDADE_WALL, (534.5, -563), (525, -562)])); below = B.difference(above)
    edge = LineString(Z.SAUDADE_KERB); on = lambda l, q: shapely.get_coordinates(shapely.get_point(shapely.shortest_line(l, shapely.points(q)), 0)); xs = np.linspace(525.1, 533.75, 18); ys = np.interp(xs, (525.1, 530.5, 533.75), (-563.35, -563.9, -564.35)); rim_z = np.where(xs < 530.4, up(np.c_[xs, ys])[0], si(np.c_[xs, ys])[0] + .1); rim_z = np.minimum.accumulate(rim_z)      # the terrace falls with the street beside it
    def low(x, y): q = np.c_[np.ravel(x), np.ravel(y)]; a, da = lo(q); b, db = si(on(edge, q))[0], shapely.distance(edge, shapely.points(q)) + .02; return (a/da**2 + (b + .02)/db**2).__truediv__(1/da**2 + 1/db**2).reshape(np.shape(x))
    def high(x, y): return np.interp(x, xs, rim_z)
    return T, B, above, high, below, low
def joints(Tall, Kall, O, T, M):
    """Streets of the simple city round Chao da Feira: our setts and cubes 1.5 cm over them (they met ours in another colour along a jagged line), a flush band of stone where that ends, a kerb stone on the bare kerbs -> triangles, uv, material (part of the cover: only the near version). Not west of x 486.5: castle's ground."""
    from route import along
    c = Tall.mean(1); inside = shapely.contains_xy(O, *c[:, :2].T); mine = ~inside & (c[:, 0] > 486.5) & (c[:, 0] < 606) & (c[:, 1] > -412) & (c[:, 1] < -345.6) & np.isin(Kall, ROAD + ['pavement', 'square', 'path']) & (np.abs(np.cross(Tall[:, 1] - Tall[:, 0], Tall[:, 2] - Tall[:, 0])[:, 2]) > 1e-3); here = (c[:, 0] > 465) & (c[:, 0] < 625) & (c[:, 1] > -430) & (c[:, 1] < -335); walk = ['pavement', 'square', 'path']; E, out, us = {}, [], []
    lie = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-3; H = lines.Height(np.concatenate([T[lie & np.isin(M, ('sett', 'cubes'))], Tall[here & ~inside & np.isin(Kall, ROAD + walk)]]))
    def band(a, b, o0, o1, lift):
        if np.hypot(*(b - a)) < .5: return
        t, u = lines.ribbon(*lines.even([a, b], .7), o0, o1, H, lift); out.append(t); us.append(u)
    for i in np.flatnonzero(here & np.isin(Kall, ROAD + walk)):
        q = np.round(Tall[i][:, :2], 2) + 0.
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault(frozenset((tuple(q[a]), tuple(q[b]))), []).append(i)
    for e, v in E.items():
        ours = inside | mine
        if len(e) == 2 and len(v) == 2 and ours[v[0]] != ours[v[1]] and (Kall[v[0]] in ROAD) == (Kall[v[1]] in ROAD):
            a, b = np.array(sorted(e))
            if min(a[1], b[1]) < -345.6: band(a, b, -.18, .18, .03)      # not along the castle's wall
    up = shapely.STRtree(shapely.polygons(Tall[here & np.isin(Kall, walk)][:, :, :2])); done = set()
    for t in Tall[here & ~inside & (Kall == 'stone')]:
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            a, b = np.round(t[i][:2], 2) + 0., np.round(t[j][:2], 2) + 0.; key = frozenset((tuple(a), tuple(b)))
            if len(key) < 2 or key in done or t[k][2] > min(t[i][2], t[j][2]): continue      # the upper edge of an upright face
            done.add(key); d = (b - a)/np.hypot(*(b - a)); m = (a + b)/2
            for s in (-1, 1):
                if len(up.query(Point(*(m + np.array([-d[1], d[0]])*s*.15)), 'intersects')): band(a, b, *sorted((0, s*.30)), .03)
    P, K_ = Tall[mine] + (0, 0, .015), np.where(np.isin(Kall[mine], ROAD), 'sett', 'cubes'); flat = np.abs(np.cross(Tall[:, 1] - Tall[:, 0], Tall[:, 2] - Tall[:, 0])[:, 2]) > 1e-3; top = np.flatnonzero(here & ~inside & (Kall == 'stone') & flat); near = shapely.union_all(shapely.polygons(Tall[mine][:, :, :2])).buffer(.35); top = top[shapely.contains_xy(near, *c[top, :2].T)]; P = np.concatenate([P, Tall[top] + (0, 0, .015)]); K_ = np.r_[K_, np.full(len(top), 'kerb')]; print('bare kerb tops covered', len(top))      # wedges the .30 m bands leave open
    uv = P[:, :, :2].copy(); m = K_ == 'sett'; uv[m] = along(uv[m]); n = sum(map(len, out)); print('joints', n, 'triangles, paving laid over the city', len(P))
    return np.concatenate([*out, P]), np.concatenate([*[u/SIZE['kerb'] for u in us], uv/np.array([SIZE[k] for k in K_])[:, None, None]]), np.r_[np.full(n, 'kerb'), K_]
def platform(T, K, O):
    """The square behind the retaining wall (zones.WALL) -> where we lay it, height(x, y) for all of it, the whole zone, the laser surface alone. Height: at the kerb the road plus 12 cm, from 2.3 m on a smooth surface through the laser points (3 cm off); the city's pavement in the zone gets the same height, so there is no seam. The city's terrain falls away 5 m before the wall."""
    W = LineString(Z.WALL); A = Polygon([*Z.WALL, (353, -608.6), (350.5, -600.6), (324.5, -574.4), (315.7, -566.3), (313.2, -564.0)]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    c = T.mean(1); steep = T[(np.abs(n[:, 2]) < .5*np.linalg.norm(n, axis=1)) & (np.ptp(T[:, :, 2], axis=1) > .6) & (c[:, 0] < 353) & (c[:, 1] < -563)]
    inner = Polygon([*Z.WALL, (345.4, -604.4), (353, -608.6), (357, -585), (330, -570), (315, -561)]); A = unary_union([A, *[p for p in map(Polygon, steep[:, :, :2]) if p.area > .05]]).intersection(inner).intersection(O).buffer(1).buffer(-1).intersection(inner)
    g = np.stack(np.meshgrid(np.arange(303, 347, .5), np.arange(-606, -562, .5)), -1).reshape(-1, 2); q = shapely.points(g); g = g[shapely.contains(A, q) & (shapely.distance(q, W) > .8) & (shapely.distance(q, LineString([(340, -601.1), (345.4, -604.6)])) > 1.2)]; z = at(scan('ground'), *g.T)
    f = lambda x, y: np.stack([((np.asarray(x) - 325)/20)**i*((np.asarray(y) + 585)/20)**j for i in range(4) for j in range(4 - i)], -1); k = np.ones(len(g), bool)
    for _ in range(12): c = np.linalg.lstsq(f(*g[k].T), z[k], rcond=None)[0]; r = np.abs(z - f(*g.T) @ c); k = r < max(.12, 2.5*np.median(r))
    assert k.mean() > .7 and np.median(r[k]) < .06, 'the laser no longer fits'; fit = lambda x, y: f(x, y) @ c
    G, height = joined(T, K, inner, fit)
    A = inner.intersection(O).difference(unary_union([u.buffer(2.5) for _, u, _ in G])).union(unary_union([p for p in map(Polygon, steep[:, :, :2]) if p.area > .05]).intersection(inner)).difference(G[0][1]).buffer(.6).buffer(-.6).intersection(inner).difference(G[0][1].buffer(.35))
    side = inner.difference(G[0][1].buffer(.05)); side = max(getattr(side, 'geoms', [side]), key=lambda g: g.buffer(.1).intersection(W).length); return A.intersection(side), height, side, fit      # only our side of the road: beyond it the surface is a guess
def covers(t, p, zz):
    """Which of two heights in the step zz = (low, high) at the point p the standing triangle `t` covers. A kerb face is two triangles: each covers part."""
    e = max(((0, 1), (1, 2), (2, 0)), key=lambda e: np.hypot(*(t[e[0]] - t[e[1]])[:2])); o = t[e[0], :2]; d = t[e[1], :2] - o; d /= np.linalg.norm(d); face = Polygon(np.c_[(t[:, :2] - o) @ d, t[:, 2]]).buffer(.015); s = float((p - o) @ d)
    return np.array([face.intersects(Point(s, z)) for z in (zz[0] + .2*(zz[1] - zz[0]), zz[0] + .8*(zz[1] - zz[0]))])
def skirts(T, M, city, O, kerbs):
    """Stone face under every open edge that has lower ground beside it (terrace against street, our floor against the city's): without it one looks under the floor. `city`: its triangles outside the outline. Near version only. `kerbs`: polygon where even a kerb's height gets its face."""
    nz = lambda t: (lambda n: np.abs(n[:, 2])/(np.linalg.norm(n, axis=1) + 1e-12))(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); lying = nz(T) > .5; mine = lying & ~np.isin(M, ['steel', 'groove', 'white'])
    A = np.concatenate([T[mine], city[nz(city) > .5]]); ours = np.arange(len(A)) < mine.sum(); up = np.concatenate([T[~lying], city[nz(city) <= .5]]); up = up[np.linalg.norm(np.cross(up[:, 1] - up[:, 0], up[:, 2] - up[:, 0]), axis=1) > 2e-3]      # faces that were pressed flat close nothing
    H = lines.Height(A); wall = shapely.STRtree(shapely.linestrings([(t[i][:2], t[j][:2]) for t in up for i, j in [max(((0, 1), (1, 2), (2, 0)), key=lambda e: np.hypot(*(t[e[0]] - t[e[1]])[:2]))]]))
    a = A[:, [0, 1, 2]].reshape(-1, 3); b = A[:, [1, 2, 0]].reshape(-1, 3); c = A[:, [2, 0, 1]].reshape(-1, 3); who = np.repeat(ours, 3); ra, rb = np.round(a, 2) + 0., np.round(b, 2) + 0.; low = (ra[:, 0] < rb[:, 0]) | ((ra[:, 0] == rb[:, 0]) & (ra[:, 1] < rb[:, 1])); key = np.where(low[:, None], np.c_[ra, rb], np.c_[rb, ra])
    _, ix, count = np.unique(key, axis=0, return_inverse=True, return_counts=True); d = b - a; L = np.hypot(d[:, 0], d[:, 1]); e = np.flatnonzero((count[ix.ravel()] == 1) & (L > .03)); a, b, c, d, who = a[e], b[e], c[e], d[e], who[e]
    n = np.c_[d[:, 1], -d[:, 0]]/np.hypot(d[:, 0], d[:, 1])[:, None]; n *= np.where(((c - a)[:, :2]*n).sum(1) > 0, -1, 1)[:, None]; q = [a + d*t for t in (.1, .5, .9)]; h = np.stack([H(p[:, :2] + n*.05) for p in q], 1); gap = np.stack([p[:, 2] for p in q], 1) - h; mid = q[1][:, :2] + n*.05
    onroad = np.zeros(len(mid), bool); onroad[shapely.STRtree(shapely.polygons(T[lying & np.isin(M, ROAD)][:, :, :2])).query(shapely.points(mid), predicate='intersects')[0]] = True      # a pavement edge over the road gets its face from 4 cm: else one sees under it
    ok = (np.nanmax(np.where(np.isfinite(gap), gap, -9), axis=1) > np.where(shapely.contains_xy(kerbs, *mid.T) | onroad, .04, .14)) & (who | shapely.contains_xy(O, *mid.T)); i = np.flatnonzero(ok); i = i[onroad[i] | (np.nanmax(np.where(np.isfinite(gap[i]), gap[i], -9), axis=1) > .14)]; hit = wall.query(shapely.points(q[1][i, :2]), predicate='dwithin', distance=.05); closed = np.zeros((len(i), 2), bool)
    for x, y in zip(*hit): closed[x] |= covers(up[y], q[1][i[x], :2], (np.nanmin(h[i[x]]), q[1][i[x], 2]))
    i = i[~closed.all(1)]; foot = np.nanmin(h[i], axis=1) - .05; p, r = a[i].copy(), b[i].copy(); swap = ((r - p)[:, 0]*n[i, 1] - (r - p)[:, 1]*n[i, 0]) > 0; p[swap], r[swap] = r[swap].copy(), p[swap].copy(); p0, r0 = p.copy(), r.copy(); p0[:, 2] = np.minimum(foot, p[:, 2]); r0[:, 2] = np.minimum(foot, r[:, 2])
    out = np.concatenate([np.stack([p0, r0, r], 1), np.stack([p0, r, p], 1)]); low = (p[:, 2] - foot) < .4; print('skirts', len(i), 'edges, kerbs', int(low.sum()), 'highest', round(float((p[:, 2] - foot).max()), 1), 'm'); return out, np.tile(np.where(low & shapely.contains_xy(kerbs, *mid[i].T), 'kerb', 'skirt'), 2)
def forecourt(T, lay, F):
    """Court, stair and terrace edge at Largo do Limoeiro (zones.COURT, FLIGHT) instead of the simple city's bank."""
    c = Polygon(Z.COURT); f = Z.FLIGHT; x0, x1, y0, y1, lo, hi, n = (f[k] for k in ('x0', 'x1', 'y0', 'y1', 'low', 'high', 'steps')); r, g = (hi - lo)/n, (x1 - x0)/n
    up = shapely.unary_union([shapely.box(x1, y0 - .05, 640, y1), shapely.box(600, -580, 640, y0)]).intersection(c); low = c.difference(up).difference(shapely.box(x0, y0 - .05, x1, y1))
    t = T[np.abs(area2(T)) > 1e-3]; H = lines.Height(t[shapely.distance(shapely.polygons(t[:, :, :2]), c) < 3]); rim = LineString([Z.COURT[1], Z.COURT[2], Z.COURT[3]])      # the open side, where the pavement goes on
    def z(x, y):
        p = shapely.points(np.c_[np.ravel(x), np.ravel(y)]); q = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(rim, p), 0)); h = np.nanmean([H(q + e) for e in ((0, .05), (0, 0), (-.05, 0))], 0); k = np.clip(1 - shapely.distance(rim, p)/2.5, 0, 1); k = k*k*(3 - 2*k); s = Z.z_court(np.ravel(x), np.ravel(y)); return (s + np.where(np.isfinite(h), h - s, 0)*k).reshape(np.shape(x))
    lay(low, z, 'cubes', .8); lay(up, hi, 'cubes', 1.5); w = y1 - y0
    for i in range(n):
        a, b, h = x0 + g*i, x0 + g*(i + 1), lo + r*(i + 1); uv = lambda q: np.array(q) + (i*.37, i*g)
        F.add([[(a, y0, h), (b, y0, h), (b, y1, h)], [(a, y0, h), (b, y1, h), (a, y1, h)]], 'step', uv([((0, 0), (0, g), (w, g)), ((0, 0), (w, g), (w, 0))]))
        F.add([[(a, y0, h), (a, y1, h), (a, y1, h - r - .02)], [(a, y0, h), (a, y1, h - r - .02), (a, y0, h - r - .02)]], 'step', uv([((0, .17), (w, .17), (w, 0)), ((0, .17), (w, 0), (0, 0))]))
    print('forecourt', round(low.area), 'm2,', n, 'steps of', round(r, 3), 'by', round(g, 3))
def passage(lay, F, H):
    """Floor of the passage under the roof terrace and the stairs behind it (zones.PASSAGE, PASSAGE_STEPS)."""
    p, q = Z.PASSAGE, Z.PASSAGE_STEPS; a, b = np.array(p['west']), np.array(p['east']); d = b - a; L = np.hypot(*d); d /= L; s = lambda x, y: (np.asarray(x) - a[0])*d[0] + (np.asarray(y) - a[1])*d[1]
    lay(LineString([a - d*1.5, b + d*.5]).buffer(p['half'], cap_style='flat').intersection(unary_union([Polygon(Z.MIRADOURO).buffer(.12), Point(b).buffer(1.4)])), lambda x, y: np.interp(s(x, y), [0, L], p['z']), 'slab', 1.)
    line = LineString(q['line']); end = float(H(np.array([line.coords[-1]]))[0]); assert abs(end - q['z'][-1]) < .12, ('the yard at the foot of the passage stairs', end)
    lines.stairs([(q['line'], q['n'], q['width'])], lambda c: np.interp(shapely.line_locate_point(line, shapely.points(c)), q['s'], [*q['z'][:-1], end]), F.add, even_rise=True); print('passage stairs down to', round(end, 2))
def yard():
    """Height of the yard behind the passage and of the lane beside it: smooth through zones.YARD_Z."""
    from scipy.interpolate import RBFInterpolator
    p = np.array(Z.YARD_Z); f = RBFInterpolator(p[:, :2], p[:, 2], smoothing=.02, kernel='thin_plate_spline'); return lambda x, y: f(np.c_[np.ravel(x), np.ravel(y)]).reshape(np.shape(x))
def beside_passage(F, HT):
    """Stairs of Rua Norberto de Araujo along the roof terrace, with a level landing before the mouth of the passage: without it they ran across the opening."""
    P = LineString(Z.NORBERTO); m = P.project(Point(Z.PASSAGE['west'])); s1, s2, z = m - 1.5, m + 1.5, Z.PASSAGE['z'][0]; S = np.arange(0, P.length + .01, .25); old = HT(np.array([P.interpolate(s).coords[0] for s in S])); ok = np.isfinite(old); old = np.minimum.accumulate(np.interp(S, S[ok], old[ok])); at_ = lambda s: np.interp(s, S, old)
    new = lambda s: np.where(s < s1, z + (at_(s) - at_(s1))*(old[0] - z)/(old[0] - at_(s1)), np.where(s > s2, z + (at_(s) - at_(s2))*(old[-1] - z)/(old[-1] - at_(s2)), z)); along_ = lambda q: shapely.line_locate_point(P, shapely.points(q)); cut = shapely.ops.substring
    wall = Polygon(Z.MIRADOURO); side = P.buffer(3.4, cap_style='flat').difference(wall)
    for t in F.T:      # the ground beside the stairs goes up and down with them
        v = t.reshape(-1, 3); k = shapely.contains_xy(side, *v[:, :2].T) & (v[:, 2] < 44.5); s_ = along_(v[k, :2]); v[k, 2] += (new(s_) - at_(s_))*np.clip((3.4 - shapely.distance(P, shapely.points(v[k, :2])))/1.8, 0, 1)
    L = cut(P, s1, s2); area = unary_union([L.buffer(1.3, cap_style='flat', join_style='mitre'), L.buffer(2.6, single_sided=True, join_style='mitre')]).difference(wall.buffer(-.02))
    for a, b in ((0, s1), (s2, P.length)): g = cut(P, a, b); lines.stairs([(list(g.coords), max(2, round(float(new(a) - new(b))/.165)), 2.6)], lambda q: new(along_(q)), F.add, even_rise=True)
    q = tri(area, 1.); F.add(np.dstack([q, np.full(q.shape[:2], z)]), 'slab'); print('landing before the passage', round(area.area, 1), 'm2; stairs', round(float(old[0]), 2), '->', z, '->', round(float(old[-1]), 2), 'was', round(float(at_(s1)), 2), round(float(at_(s2)), 2))
def even_bank(T, M):
    """The soil between the steps of Rua Norberto de Araujo and the garden's wall (zones.STEPS_BED): an even bank that rises from the steps, instead of the city's heaps; the strip beside the steps lies level with them."""
    a, b = (np.array(q) for q in Z.STEPS_EDGE[:2]); L = np.hypot(*(b - a)); d = (b - a)/L; n = np.array([d[1], -d[0]]); q = T[:, :, :2] - a; s, o = q @ d, q @ n; c, e = s.mean(1), o.mean(1)      # o: metres from the edge into the bed
    tread = (M == 'step') & (c > -1) & (c < L + 1) & (e < -.3) & (e > -4) & (np.abs(area2(T)) > 1e-3); assert tread.sum() > 20, 'no steps beside the bed'
    f = np.polyfit(c[tread], T[tread][:, :, 2].mean(1), 2); most = np.polyval(f, np.clip(s, 0, L)) + .10 + .42*np.clip(o, 0, None) + 1.6*np.clip(1.5 - s, 0, None)
    lying = np.isin(M, ['cubes', 'kerb', 'yard', 'soil']) & (c > -.5) & (c < L + 1.5) & (e > -2.2) & (e < 7) & (T[:, :, 2].max(1) < 42); soft = np.isin(M, ['cubes', 'kerb', 'yard', 'soil'])[:, None] & (s > -3) & (s < L + 1.5) & (o > -1.6) & (o < 7.5) & (T[:, :, 2] < 42.4); T = T.copy(); T[:, :, 2] = np.where(soft, np.minimum(T[:, :, 2], most), T[:, :, 2]); M = M.astype(object); M[lying & (M == 'kerb')] = np.where(e[lying & (M == 'kerb')] > 0, 'yard', 'cubes')
    k = (s > 2) & (s < L) & (o > -1) & (o < 6) & soft; assert (T[:, :, 2] - most)[k].max() < 1e-6, 'the heaps are still there'      # lowered by corner, not by triangle: neighbours stay joined
    print('bank beside the steps:', int(lying.sum()), 'triangles'); return T, M.astype(str)
def fradique(T, M):
    """Floor of the covered way to Patio de Dom Fradique: one even slope between the heights at both mouths instead of the hill under the house, all of it paved."""
    W, E = (np.array(Z.FRADIQUE[k]) for k in ('west', 'east')); L = np.hypot(*(E - W)); d = (E - W)/L; n = np.array([-d[1], d[0]]); q = T[:, :, :2] - W; s, o = q @ d, q @ n; side = np.linspace(-1.3, 1.3, 7)
    lying = np.abs(area2(T)) > 1e-3; near = T[lying & (np.abs(o) < 4).any(1) & (s > -3).any(1) & (s < L + 3).any(1)]; H = lines.Height(near); ends = [H(W + d*e + n*side[:, None]) for e in (.1, L - .1)]; assert np.isfinite(ends).all(), 'no floor at a mouth of the covered way'
    k = (s > .1) & (s < L - .1) & (np.abs(o) < 3.2); T = T.copy(); z0, z1 = (np.interp(o, side, e) for e in ends); T[:, :, 2] = np.where(k, z0 + (z1 - z0)*s/L, T[:, :, 2])
    c, e = s.mean(1), o.mean(1); M = M.astype(object); M[(c > -.5) & (c < L + 1.6) & (np.abs(e) < 3) & np.isin(M, ['cubes', 'kerb', 'yard', 'soil'])] = 'cubes'; b = Polygon(Z.STEPS_BED); m = T.mean(1); M[(np.hypot(m[:, 0] - 705, m[:, 1] + 462) < 2.6) & ~shapely.contains_xy(b.buffer(-.1), m[:, 0], m[:, 1]) & np.isin(M, ['yard', 'kerb']) & (m[:, 2] < 34)] = 'cubes'; print('covered way', L.round(1), 'm long, fall', round(float((z0 - z1).mean()), 2)); return T, M.astype(str)
def main():
    O, T, K, Tall, Kall = city(); T = level_road(T, K); T, K = mouths(T, K); T, bank, terrace, terrace_z, below, below_z = saudade(T, K); F = Floor(); bay, west, gap = Polygon(Z.BAY), Polygon(Z.WEST), Polygon(Z.STEPS_GAP); m_ = shapely.contains_xy(shapely.union_all([bay.buffer(.15), west, Polygon(Z.SQUARE_ROAD).buffer(-1)]), *T.mean(1)[:, :2].T) & (K == 'stone'); T, K = T[~m_], K[~m_]      # kerb faces there are made anew by skirts()
    built = unary_union([Polygon(w['p']).buffer(0) for w in json.loads((HERE / 'data/osm.json').read_text())['ways'] if 'building' in w['tags'] and len(w['p']) > 3] + [Polygon(r_).buffer(0) for w in json.loads((HERE / 'data/osm.json').read_text())['areas'] if 'building' in w['tags'] for r_ in w['p']]).buffer(-.3)
    c = T.mean(1); near_street = unary_union(shapely.polygons(T[np.isin(K, ROAD)][:, :, :2]).tolist()).buffer(12); K = np.where((K == 'yard') & ~shapely.contains_xy(built, c[:, 0], c[:, 1]) & shapely.contains_xy(near_street, c[:, 0], c[:, 1]), 'path', K)      # strips between house and pavement are paved
    up = np.abs(area2(T))/(np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) + 1e-12); far_w = lambda y0: west.intersection(Polygon([(600, -500), (700, -500), (700, y0), (600, y0)])); west_fit = surface(far_w(-361.5).buffer(-1.6), 2)
    z_ = [Polygon(p) for p in (Z.POOL_GARDEN, Z.GARDEN, Z.CAFE_ROOF, Z.PORTAS, Z.MIRADOURO, Z.LOWER, Z.RAMP, Z.CAFE_LOW)]; helena = Polygon(Z.HELENA).difference(unary_union(z_)); down = LineString(Z.PASSAGE_STEPS['line']).buffer(Z.PASSAGE_STEPS['width']/2, cap_style='flat').difference(Polygon(Z.MIRADOURO)); lane = Polygon(Z.YARD).difference(unary_union([*z_, helena, down])); way_n = LineString(Z.NORBERTO); norberto = unary_union([way_n.buffer(1.29, cap_style='flat', join_style='mitre'), way_n.buffer(1.9, single_sided=True, join_style='mitre')]).difference(unary_union(z_)); wedge = Polygon([Z.beside(0, 0), Z.beside(45.4, 0), (690.4, -357.4)]).difference(unary_union(z_)); own = unary_union([p.buffer(.03) for p in (*z_, helena, lane, down, norberto, wedge)]).buffer(-.03)
    landing, stairs, porch, slope = cathedral(); plat, plat_z, square, plat_fit = platform(T, K, O); plat = plat.difference(unary_union([landing, stairs])); court = Polygon(Z.COURT); own = unary_union([own, helena, lane, norberto, wedge, down, landing, stairs, porch, plat, bay, court, bank]); K = np.where((K == 'block') & shapely.contains_xy(Polygon(Z.FORECOURT), *T.mean(1)[:, :2].T), 'path', K); flats = T[(area2(T) > 1e-4) & (up > .5) & np.isin(K, list(KIND))]; H0 = lines.Height(flats[shapely.intersects(shapely.polygons(flats[:, :, :2]), stairs.union(landing).buffer(2))])
    P = shapely.polygons(T[:, :, :2]); flat = area2(T) > 1e-4; near = shapely.intersects(P, own); inside = shapely.contains_properly(own, P); keep = ~near; cut = near & ~inside; print('city triangles', len(T), 'inside the terraces', inside.sum(), 'cut', cut.sum())
    S, Q = [T[keep]], [K[keep]]
    for i in np.flatnonzero(cut):
        if not flat[i]:                                                                       # upright: kerbs and walls stay when their middle is outside
            if not own.contains(Point(T[i, :, :2].mean(0))): S.append(T[i][None]); Q.append(K[i:i+1])
            continue
        q = tri(P[i].difference(own)); f = plane(T[i])
        if len(q): S.append(np.dstack([q, f(q[..., 0], q[..., 1])])); Q.append(np.repeat(K[i], len(q)))
    T, K = np.concatenate(S), np.concatenate(Q); d_ = lambda g: shapely.distance(shapely.points(T.mean(1)[:, :2]), g)
    K = np.where((K == 'steps') & (d_(way_n) < 3.4), 'path', K)      # the simple city's strip of steps is wider than the real stairs
    hung = (d_(Point(700.4, -430.3)) < 1.6) & (T[:, :, 2].max(1) > 42) & (T[:, :, 2].min(1) < 40); T[hung, :, 2] = np.where(T[hung][:, :, 2] > 40, T[hung][:, :, 2].min(1)[:, None], T[hung][:, :, 2]); print('ground pulled off the wall corner below Portas do Sol', int(hung.sum()))
    up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = up/(np.linalg.norm(up, axis=1)[:, None] + 1e-12); steep = np.abs(n[:, 2]) < .5
    _, west_z = joined(T, K, west, west_fit); foot = 43.38; head = float(lines.Height(T[(np.abs(n[:, 2]) > .5)])([(662.2, -348.8)])[0]); gap_z = lambda x, y: foot + (head - foot)*np.clip(((np.asarray(x) - 668.9)*-.57 + (np.asarray(y) + 358.1)*.82)/11.4, 0, 1)
    street = np.isin(K, ['sett', 'tram', 'lane', 'asphalt', 'pavement', 'square', 'path', 'steps']) & ~steep; Ts, Ks = split(T[street], K[street], 3.); T, K, steep = np.concatenate([T[~street], Ts]), np.concatenate([K[~street], Ks]), np.r_[steep[~street], np.zeros(len(Ts), bool)]
    def even_out(t, k):                                                                      # pavement before the Se and west of the tram at Portas do Sol: our height instead of the city's
        t = t.copy(); lying = np.isin(k, PAVE) & (np.abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2]) > 1e-4); c = t.mean(1)
        m = lying & (k != 'yard') & shapely.contains_xy(shapely.box(358, -607, 381, -598), c[:, 0], c[:, 1]); v = t[m]; v[:, :, 2] = np.minimum(v[:, :, 2], 13.74 + .2*np.maximum(0, v[:, :, 0] - 375)); t[m] = v      # pavement south of the Se: level as the laser has it, the garden ends in a low stone edge (skirts)
        for zone, z in ((square, plat_z), (west, west_z), (gap, gap_z)): m = lying & shapely.contains_xy(zone, c[:, 0], c[:, 1]) | (zone is gap) & (k == 'steps') & shapely.contains_xy(zone.buffer(1.5), c[:, 0], c[:, 1]); v = t[m]; v[:, :, 2] = z(v[:, :, 0], v[:, :, 1]); t[m] = v
        return t
    T, Ts = even_out(T, K), even_out(Ts, Ks)
    c = T.mean(1); corner = (c[:, 0] > 640) & (c[:, 0] < 668) & (c[:, 1] > -497) & (c[:, 1] < -455)          # slips of yard and green beside the pool terrace are paved
    bend = lambda t, k: np.isin(k, ['green', 'block', 'yard']) & shapely.contains_xy(shapely.box(630, -524.5, 642, -508), *t.mean(1)[:, :2].T); corner |= bend(T, K); Ks = np.where(bend(Ts, Ks), 'pavement', Ks)      # beside the road below Santa Luzia: paved, so that the kerb runs on
    steep &= ~shapely.contains_xy(Polygon(Z.STEPS_BED).buffer(.1), *T.mean(1)[:, :2].T); F.add(T, ''); F.M = [('kerb' if s else 'cubes' if q and k in ('green', 'block', 'yard') else KIND[k]) for k, s, q in zip(K, steep, corner)]
    # heights of the street just outside a terrace
    B = Ts[:, :, :].reshape(-1, 3); tree = cKDTree(B[:, :2])
    def meet(z, reach=2.5):
        """Height function that leaves the terrace level z and arrives at the street where the two are less than 0.7 m apart."""
        def f(x, y):
            z0 = z(x, y) if callable(z) else np.full(np.shape(x), float(z)); d, i = tree.query(np.c_[np.ravel(x), np.ravel(y)], k=3); w = 1/(d + .01)**2; s = ((B[i, 2]*w).sum(1)/w.sum(1)).reshape(np.shape(x)); d = d[:, 0].reshape(np.shape(x)); t = np.clip(1 - d/reach, 0, 1); t = t*t*(3 - 2*t); return np.where(np.abs(s - z0) < .7, z0 + (s - z0)*t, z0)
        return f
    def lay(poly, z, mat, step=2.): q = tri(poly, step); F.add(np.dstack([q, z(q[..., 0], q[..., 1]) if callable(z) else np.full(q.shape[:2], float(z))]), mat)
    old = lambda x, y: H0(np.c_[np.ravel(x), np.ravel(y)]).reshape(np.shape(x))
    from place import local
    def on_landing(x, y): v = local(np.asarray(x), np.asarray(y))[1]; t = np.clip((v - 12)/3, 0, 1); t = t*t*(3 - 2*t); h = old(x, y); return 15.12 + np.where(np.isfinite(h), h - 15.12, 0)*t
    forecourt(T, lay, F)
    lay(plat, plat_z, 'cubes', .9); w_ = LineString(Z.WALL).segmentize(2.)
    (HERE / 'data/wall.json').write_text(json.dumps([[round(float(v), 3) for v in (x, y, plat_fit(x, y), np.nanmin([at(scan('ground'), x + dx, y + dy) for dx in (-2, 0, 2) for dy in (-2, 0, 2)]))] for x, y in w_.coords])); print('platform', round(plat.area), 'm2')
    lay(terrace, terrace_z, 'cubes', .9); lay(below, below_z, 'cubes', .6)
    (HERE / 'data/wall_saudade.json').write_text(json.dumps([[round(float(v), 3) for v in (x, y, terrace_z(x, y), below_z(x, y - .4))] for x, y in LineString(Z.SAUDADE_WALL).segmentize(1.5).coords]))
    def on_stairs(x, y):                                                                    # under the treads; the street's own height only at the lowest edge and where the ground really rises over the steps (north end)
        s_ = slope(x, y); h = np.fmax(old(x, y), s_); q = (15.12 - s_ - .18)/1.42; k = np.maximum(np.clip((h - s_ - .30)/.25, 0, 1), np.clip((q - .9)/.1, 0, 1)); return s_ + k*(h - s_)
    lay(bay, west_z, 'cubes', 1.2); lay(landing, on_landing, 'flag', 1.5); lay(stairs, on_stairs, 'flag', .8); lay(porch, lambda x, y: 15.05 + np.clip(local(np.asarray(x), np.asarray(y))[0] - 6.95, 0, 1.79)*.18/.255, 'lioz', .6)      # under the seven steps to the door
    pg, gd, cr, po, mi, lo, ra, cl = z_; garden, beds, walk = terraces()
    basin = Polygon(Z.POOL).buffer(.02); perg = LineString([(663.0, -491.4), (654.6, -509.6)]).buffer(3.4).intersection(pg); green = pg.intersection(Polygon([(630, -510.5), (660, -507.0), (660, -530), (630, -530)])).difference(perg); h_ = meet(Z.Z_POOL); lw = LineString(Z.LOW_WALL); h = lambda x, y: Z.Z_POOL + (h_(x, y) - Z.Z_POOL)*np.clip(shapely.distance(lw, shapely.points(x, y))/3 - .15, 0, 1)      # flat behind the low wall
    lay(pg.difference(unary_union([basin, green])), h, 'cubes'); lay(green, h, 'soil')
    rim = unary_union([b.buffer(.14, join_style='mitre') for b in beds]); band = unary_union([b.buffer(.62) for b in beds]).difference(unary_union([b.buffer(.46) for b in beds])).intersection(garden).difference(walk); h = meet(Z.Z_GARDEN)
    lay(walk.difference(rim), h, 'brick'); lay(band.difference(rim), h, 'black', 0); lay(garden.difference(unary_union([walk, rim, band])), h, 'cubes'); lay(cr.difference(garden), Z.Z_GARDEN + .03, 'cubes')
    for b in beds: lay(b.buffer(-.02), Z.Z_GARDEN + .06, 'soil')
    lay(po, meet(Z.z_portas), 'square'); lay(mi, Z.Z_MIRA, 'slab'); hl = meet(Z.Z_LOWER); ra_ = unary_union([ra, wedge]); lay(lo.difference(ra), lambda x, y: Z.Z_LOWER + (hl(x, y) - Z.Z_LOWER)*np.clip(shapely.distance(ra_, shapely.points(x, y))/3 - .3, 0, 1), 'slab'); low = cl.difference(unary_union([pg, cr, garden])); beside = Ts[shapely.intersects(shapely.polygons(Ts[:, :, :2]), low.buffer(.3)) & (np.abs(Ts[:, :, 2] - 42.2).max(1) < 1.7)]; side = unary_union(shapely.polygons(beside[:, :, :2]).tolist()); HS = lines.Height(beside)
    def join(x, y):                                                                         # z 42.2, at the pavement exactly as high as the pavement
        p = shapely.points(np.c_[np.ravel(x), np.ravel(y)]); on = shapely.get_point(shapely.shortest_line(side, p), 0); s_ = HS(shapely.get_coordinates(on)); s_ = np.where(np.isfinite(s_), s_, 42.2); t = np.clip(1 - shapely.distance(side, p)/3., 0, 1); return (42.2 + (s_ - 42.2)*t*t*(3 - 2*t)).reshape(np.shape(x))
    lay(low, join, 'cubes', .75)
    a, b = np.array((688.5, -357.5)), np.array((711.5, -402.0)); d = (b - a)/np.hypot(*(b - a))
    ramp = lambda x, y: np.interp((x - a[0])*d[0] + (y - a[1])*d[1], [0, 4, 12, 26, 38, 44, 60], [43.05, 42.9, 41.2, 38.7, 36.75, 36.55, 36.5]); lay(ra, ramp, 'slab', 1.5); hz = np.array(Z.HELENA_Z); lay(helena, lambda x, y: np.interp(y, *hz.T), 'cubes', .5); yz = yard(); lay(lane, yz, 'cubes', .5)
    f_ = Z.FLIGHT_LOW; W_, B_ = f_['length'], f_['width']; flight = Polygon([Z.beside(0, 0), Z.beside(W_, 0), Z.beside(W_, B_), Z.beside(0, B_)]); foot_ = Polygon([Z.beside(W_, 0), Z.beside(45.4, 0), Z.beside(W_, B_)]); lay(foot_.intersection(wedge), Z.Z_LOWER, 'slab', 1.5); lay(wedge.difference(unary_union([flight, foot_])), ramp, 'slab', 1.)
    D = json.loads((HERE / 'data/osm.json').read_text()); H = lines.Height(Ts); HT = lines.Height(np.concatenate([t for t in F.T])[(lambda t: np.abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2]) > 1e-3)(np.concatenate(F.T))])
    lines.rails(O, H, D, F.add); lines.kerbs(Ts, np.array([KIND[k] for k in Ks]), F.add, H); lines.zebras(H, F.add); HN = lines.Height(np.concatenate(F.T)[(lambda t: np.abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2]) > 1e-3)(np.concatenate(F.T))]); [F.add(*(lambda t, u: (t, 'kerb', u))(*lines.ribbon(*lines.even(k_, .7), -.34, -.02, HN, .018))) for k_ in (Z.KERB_WEST[::-1], Z.KERB_EAST, Z.SAUDADE_KERB)]
    beside_passage(F, lines.Height(Tall[(np.abs(area2(Tall)) > 1e-3) & np.isin(Kall, ROAD + ['pavement', 'square', 'path', 'steps'])])); ways = [([(664.0, -452.8), (668.0, -457.0)], 5, 2.6), ([(660.2, -469.2), (663.4, -468.9)], 9, 2.2), ([(662.2, -348.8), (668.7, -357.9)], None, 2.0)]; lines.stairs(ways, HT, F.add)
    passage(lay, F, lambda q: yz(q[:, 0], q[:, 1]))
    top_ = float(np.nanmean(HT(np.array([Z.beside(-.3, o) for o in (.6, 1.3, 2.)])))); line_ = [Z.beside(0, B_/2), Z.beside(W_, B_/2)]; lines.stairs([(line_, f_['steps'], B_ - .02)], lambda q: np.interp(np.hypot(*(q - np.array(line_[0])).T), [0, W_], [top_, Z.Z_LOWER]), F.add); print('stairs to the cafe terrace from', round(top_, 2))
    p, q = (np.array(v) for v in Z.POOL_STEPS); e = np.array((-.49, -.872)); top = float(np.nanmean(HT(np.array([p - e*.25, q - e*.25])))); n = max(3, round((top - Z.Z_POOL)/.17)); r = (top - Z.Z_POOL)/n; print('pool steps', n, 'of', round(r, 3), 'from', round(top, 2))
    def face(v, out):                                                                       # four corners, seen from the side `out`
        v = np.array(v, float); v = v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), out) > 0 else v[::-1]; F.add([v[[0, 1, 2]], v[[0, 2, 3]]], 'step')
    for i in range(n):
        a, b, z1 = p + e*.33*i, q + e*.33*i, top - r*i; z0 = z1 - r; face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (*e, 0))
        if i < n - 1: c, f = b + e*.33, a + e*.33; face([(*a, z0), (*b, z0), (*c, z0), (*f, z0)], (0, 0, 1)); face([(*b, Z.Z_POOL - .05), (*c, Z.Z_POOL - .05), (*c, z0), (*b, z0)], (*(q - p), 0)); face([(*a, Z.Z_POOL - .05), (*f, Z.Z_POOL - .05), (*f, z0), (*a, z0)], (*(p - q), 0))
    T = np.concatenate(F.T); M = np.array(F.M); s = area2(T); own_uv = np.concatenate(F.U); has = np.isfinite(own_uv[:, 0, 0]); bad = (M != 'kerb') & (M != 'step') & ~has & (s < 0); T[bad] = T[bad][:, ::-1]
    near_ = np.isin(M, ['cubes', 'kerb', 'yard'])[:, None]
    for x_, y_, r_, most in ((667.3, -359.3, 4.5, 43.38), (666.2, -408.9, 1.8, 42.72)): T[:, :, 2] = np.where(near_ & (np.hypot(T[:, :, 0] - x_, T[:, :, 1] - y_) < r_), np.minimum(T[:, :, 2], most), T[:, :, 2])      # no hump against the shop front (round 2, R10)
    sv_ = T[np.isin(M, ['sett'])].reshape(-1, 3); d_, j_ = cKDTree(sv_[:, :2]).query(T[:, :, :2].reshape(-1, 2)); v_ = T.reshape(-1, 3)
    hump = np.repeat(np.isin(M, ['cubes', 'kerb']), 3) & (np.hypot(v_[:, 0] - 451, v_[:, 1] + 567.5) < 6); v_[hump, 2] = np.minimum(v_[hump, 2], sv_[j_[hump], 2] + .24); T = v_.reshape(-1, 3, 3)      # nor in Rua Augusto Rosa
    v_ = T.reshape(-1, 3); d2, j2 = cKDTree(sv_[:, :2]).query(v_[:, :2])
    feira = np.repeat(np.isin(M, ['cubes', 'kerb']), 3) & (v_[:, 0] > 541.5) & (v_[:, 0] < 555) & (v_[:, 1] > -359.2) & (v_[:, 1] < -352) & (d2 < 4); t_ = np.clip((555 - v_[feira, 0])/4, 0, 1); r_ = np.unique(sv_[(np.abs(sv_[:, 0] - 548) < 10) & (np.abs(sv_[:, 1] + 356) < 8)].round(2), axis=0); w_ = 1/(np.hypot(v_[feira, None, 0] - r_[None, :, 0], v_[feira, None, 1] - r_[None, :, 1]) + .02)**4; v_[feira, 2] += (w_ @ r_[:, 2]/w_.sum(1) + .12 - v_[feira, 2])*t_*t_*(3 - 2*t_); print('pavement at Chao da Feira follows the road', int(feira.sum()))      # it stood level and folded down a metre before a door
    bend = np.repeat(np.isin(M, ['cubes', 'kerb']), 3) & (np.abs(v_[:, 0] - 636) < 5) & (np.abs(v_[:, 1] + 516) < 9) & (d2 < 2.5) & (v_[:, 2] < 40); v_[bend, 2] = sv_[j2[bend], 2] + .12      # the strip under Santa Luzia's wall: an even kerb (round 3)
    foot_ = np.repeat(np.isin(M, ['cubes', 'kerb', 'soil', 'yard']), 3) & (v_[:, 0] > 630) & (v_[:, 0] < 646) & (v_[:, 1] > -526) & (v_[:, 1] < -492) & (d2 < 5.5) & (v_[:, 2] < 41); v_[foot_, 2] = np.minimum(v_[foot_, 2], sv_[j2[foot_], 2] + .12); M = M.astype(object); M[(M == 'soil') & foot_.reshape(-1, 3).any(1)] = 'yard'; M = M.astype(str)
    T = v_.reshape(-1, 3, 3); up_ = np.abs(area2(T)) > 1e-4; W_ = shapely.box(633, -525, 640, -510); hole_ = W_.difference(shapely.union_all(shapely.polygons(T[up_][:, :, :2])).buffer(.002)).buffer(-.01).buffer(.03)
    for g_ in getattr(hole_, 'geoms', [hole_]):
        if .02 < g_.area < 2.5 and g_.distance(W_.exterior) > .1:
            t_ = tri(g_); z_ = sv_[cKDTree(sv_[:, :2]).query(t_.reshape(-1, 2))[1], 2] + .11; t_ = np.c_[t_.reshape(-1, 2), z_].reshape(-1, 3, 3); T = np.concatenate([T, t_]); M = np.r_[M, ['cubes']*len(t_)]; own_uv = np.concatenate([own_uv, np.full((len(t_), 3, 2), np.nan)]); has = np.r_[has, np.zeros(len(t_), bool)]
    # the lane stair beside Rua Augusto Rosa (Patio do Aljube): treads cut out of its own outline, so none can stand out over the pavement or the road (round 5)
    ax_ = LineString([(438.9, -572.4), (439.5, -570.4), (443.0, -560.4)]); c_ = T.mean(1); st_ = np.flatnonzero((M == 'step') & (shapely.distance(shapely.points(c_[:, :2]), ax_) < 3.5)); assert len(st_), 'the lane stair is gone: look at the simple city'
    P_ = T[st_].reshape(-1, 3); at_ = lambda q: shapely.line_locate_point(ax_, shapely.points(q)); s_ = at_(P_[:, :2]); g_ = np.arange(0, ax_.length + .1, .1); z_ = np.maximum.accumulate(np.array([np.average(P_[:, 2], weights=np.exp(-((s_ - g) / .5)**2) + 1e-9) for g in g_])); lo_, hi_ = P_[:, 2].min(), P_[:, 2].max(); N_ = max(3, round(float(hi_ - lo_)/.17)); r_ = (hi_ - lo_)/N_
    e_ = [0.]
    for i_ in range(1, N_): e_.append(max(e_[-1] + .24, float(np.interp(lo_ + r_*i_, z_, g_))))
    e_ = np.array(e_); e_ = e_*min(1, (ax_.length - .3)/e_[-1]); own_ = unary_union(shapely.polygons(T[st_][np.abs(area2(T[st_])) > 1e-4][:, :, :2]).tolist()).buffer(.01); new, W_ = [], 12.
    def across(s): a, b = (np.array(ax_.interpolate(np.clip(s + d, 0, ax_.length)).coords[0]) for d in (-.6, .6)); t = (b - a)/np.linalg.norm(b - a); return np.array(ax_.interpolate(s).coords[0]), t, np.array((-t[1], t[0]))
    def past(s): o, t, n = across(s); return Polygon([o - n*W_, o + n*W_, o + n*W_ + t*40, o - n*W_ + t*40])      # everything uphill of this place
    rest = own_
    for i_ in range(N_):
        z1 = lo_ + r_*(i_ + 1); up_ = rest.intersection(past(e_[i_ + 1])) if i_ + 1 < N_ else Polygon(); band_ = rest.difference(up_); rest = up_
        for g in getattr(band_, 'geoms', [band_]):
            if g.geom_type != 'Polygon' or g.area < .004: continue
            t_ = tri(g); new += np.dstack([t_, np.full(t_.shape[:2], z1)]).tolist()
            for ring in (shapely.geometry.polygon.orient(g).exterior, *shapely.geometry.polygon.orient(g).interiors):
                q = np.array(ring.coords)[:, :2]
                for a, b in zip(q, q[1:]): z0 = max(lo_ - .15, z1 - 1.5); A_, B_, C_, D_ = (*a, z0), (*b, z0), (*b, z1), (*a, z1); new += [[A_, B_, C_], [A_, C_, D_]]
    new = np.array(new, float); C_ = T.mean(1); keep = ~((M == 'kerb') & (np.hypot(C_[:, 0] - 441, C_[:, 1] + 570) < 3.2) & (C_[:, 2] > 23.25)); keep[st_] = False; T = np.concatenate([T[keep], new]); M = np.r_[M[keep], ['step']*len(new)]; own_uv = np.concatenate([own_uv[keep], np.full((len(new), 3, 2), np.nan)]); has = np.r_[has[keep], np.zeros(len(new), bool)]; print('lane stair', N_, 'treads, rise', round(float(r_), 3), 'depth', np.diff(e_).min().round(2), 'to', np.diff(e_).max().round(2), 'area', round(own_.area, 1))
    T, M = even_bank(*fradique(T, M))
    Fa, Fm = skirts(T, M, Tall[~shapely.contains_xy(O.buffer(0), *Tall.mean(1)[:, :2].T) & (shapely.distance(shapely.points(Tall.mean(1)[:, :2]), O) < 12)], O, unary_union([west.buffer(1), square.buffer(1), Polygon(Z.SQUARE_ROAD), LineString(Z.KERB_EAST).buffer(1.5), bank.buffer(.6)]))
    walled = unary_union([LineString([*Z.MIRADOURO[:], Z.MIRADOURO[0]]), LineString([Z.PORTAS[i] for i in (0, 1, 2, 3, 4, 5, 6)]), LineString([Z.LOWER[i] for i in (0, 1, 2, 3)]), LineString([(690.2, -469.5), Z.GARDEN[0], (696.2, -450.4)])]).buffer(.5); within_ = lambda g: shapely.contains_xy(g, *Fa.reshape(-1, 3)[:, :2].T).reshape(-1, 3).all(1); has_wall = within_(walled) & (Fa[:, :, 2].max(1) > 42.4) | within_(unary_union([LineString([Z.PORTAS[i] for i in (0, 1, 2, 3, 4, 5, 6)]).buffer(1.75), LineString([q[:2] for q in Z.YARD_WALL]).buffer(.7), down.boundary.buffer(.1)])) | (np.abs(Fa[:, :, 1] + 406.3).max(1) < .1) & (np.abs(Fa[:, :, 0] - 708.6).max(1) < 1.2); print('no stone face where view.py portas() has a wall', int(has_wall.sum())); Fa, Fm = Fa[~has_wall], Fm[~has_wall]      # two walls in one plane, and one across the passage
    T = np.concatenate([T, Fa]); M = np.r_[M, Fm]; has = np.r_[has, np.zeros(len(Fa), bool)]; own_uv = np.concatenate([own_uv, np.full((len(Fa), 3, 2), np.nan)])
    from route import along                                                                   # street coordinates, so that the setts lie across the street
    uv = T[:, :, :2].copy(); m = M == 'sett'; uv[m] = along(uv[m])
    W, U = T[m][:, :, :2], uv[m]; Wm, Um = W.mean(1, keepdims=True), U.mean(1, keepdims=True); W, U = W - Wm, U - Um; a_, sv, b_ = np.linalg.svd(np.swapaxes(W, 1, 2) @ U); R_ = a_ @ b_      # where two streets meet the stones would be sheared:
    bad = np.abs(U - W @ R_).max((1, 2)) > .12; q = uv[m]; q[bad] = (W @ R_ + Um)[bad]; uv[m] = q; print('setts laid straight', int(bad.sum()), 'of', len(bad))      # those triangles are turned as a whole, not stretched
    m = M == 'flag'; uv[m] = np.stack(local(uv[m][:, :, 0], uv[m][:, :, 1]), -1); up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.abs(up/(np.linalg.norm(up, axis=1)[:, None] + 1e-12)); w = n[:, 2] < .5; uv[w] = np.where((n[w][:, 0] > n[w][:, 1])[:, None, None], T[w][:, :, [1, 2]], T[w][:, :, [0, 2]]); uv[has] = own_uv[has]; uv /= np.array([SIZE[k] for k in M])[:, None, None]
    # the city's bare ground just outside our border, beside the street and at both mouths of the covered way to Patio de Dom Fradique: our paving lies 3 cm over it (round 3; only build.py reads this)
    road_v = cKDTree(T[M == 'sett'].reshape(-1, 3)[:, :2]); c_ = Tall[(np.isin(Kall, ['block', 'yard']) | (Kall == 'path') & shapely.contains_xy(shapely.box(611.4, -352.5, 618, -343), *Tall.mean(1)[:, :2].T)) & ~shapely.contains_xy(O.buffer(-3.).union(bank.buffer(.5)), *Tall.mean(1)[:, :2].T) & ~shapely.intersects(shapely.polygons(Tall[:, :, :2]), bank.buffer(-.1))]
    n_ = np.cross(c_[:, 1] - c_[:, 0], c_[:, 2] - c_[:, 0]); c_ = c_[np.abs(n_[:, 2]) > .8*np.linalg.norm(n_, axis=1)]; c_, _ = split(c_, np.zeros(len(c_)), 3.)
    q_ = c_.mean(1)[:, :2]; c_ = c_[(road_v.query(q_)[0] < 14) | shapely.contains_xy(shapely.union_all([shapely.box(584, -357.5, 592, -351.5), shapely.box(611.4, -352.5, 618, -343)]), *q_.T)] + (0, 0, .03); s_ = area2(c_) < 0; c_[s_] = c_[s_][:, ::-1]
    # raw city ground seen from our street (round 4: bank at st_down, slope at st_long, stone walls at st_hill): our own paving and masonry 4 cm over it
    k_ = np.full(len(c_), 'cubes', dtype='<U8'); u_ = c_[:, :, :2]/SIZE['cubes']; m_ = Tall.mean(1)
    for x0, x1, y0, y1, kinds in ((538, 562, -566, -545, ('block', 'yard', 'green')),):
        e_ = (m_[:, 0] > x0) & (m_[:, 0] < x1) & (m_[:, 1] > y0) & (m_[:, 1] < y1) & ~shapely.contains_xy(O, *m_[:, :2].T) & (True if kinds is None else np.isin(Kall, kinds))
        t_, _ = split(Tall[e_], np.zeros(e_.sum()), 3.); n_ = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); n_ /= np.linalg.norm(n_, axis=1)[:, None] + 1e-12; flat_ = np.abs(n_[:, 2]) > .8
        n_[flat_ & (n_[:, 2] < 0)] *= -1; t_ = t_ + .04*n_[:, None, :]; down_ = flat_ & (area2(t_) < 0); t_[down_] = t_[down_][:, ::-1]
        side_ = np.abs(n_[:, 0]) > np.abs(n_[:, 1]); w_ = np.stack([np.where(side_[:, None], t_[:, :, 1], t_[:, :, 0]), t_[:, :, 2]], -1)/SIZE['blocks']
        c_ = np.concatenate([c_, t_]); k_ = np.r_[k_, np.where(flat_, 'cubes', 'hedge')]; u_ = np.concatenate([u_, np.where(flat_[:, None, None], t_[:, :, :2]/SIZE['cubes'], w_*SIZE['blocks']/.6)])
    # pavement up to the castle's wall `moura` (st_hill): our border runs 0.9 m before it
    foot_ = tri(shapely.box(505.4, -345.02, 546, -343.6), .6); edge_ = lines.Height(T[M == 'cubes'])(np.c_[foot_[..., 0].ravel(), np.full(foot_[..., 0].size, -345.15)]); city_ = lines.Height(Tall[np.abs(np.cross(Tall[:, 1] - Tall[:, 0], Tall[:, 2] - Tall[:, 0])[:, 2]) > 1e-3])(foot_[..., :2].reshape(-1, 2))
    edge_ = np.where(np.isfinite(edge_), edge_, np.interp(foot_[..., 0].ravel(), foot_[..., 0].ravel()[np.isfinite(edge_)][(o_ := np.argsort(foot_[..., 0].ravel()[np.isfinite(edge_)]))], edge_[np.isfinite(edge_)][o_])); z_ = np.where(np.isfinite(city_) & (city_ < edge_ + .5) & (foot_[..., 1].ravel() > -344.9), np.maximum(edge_, city_ + .04), edge_)
    m_ = c_.mean(1); old_ = (m_[:, 0] > 505.4) & (m_[:, 0] < 546) & (m_[:, 1] > -345.2) & (m_[:, 1] < -343) & (k_ == 'cubes'); f_ = np.dstack([foot_, z_.reshape(foot_.shape[:2])]); c_, k_, u_ = np.concatenate([c_[~old_], f_]), np.r_[k_[~old_], np.full(len(f_), 'cubes')], np.concatenate([u_[~old_], foot_[..., :2]/SIZE['cubes']]); print('foot of the castle wall', len(f_), 'triangles, above our pavement at most', round(float((z_ - edge_).max()), 2), 'm')
    j_, ju_, jk_ = joints(Tall, Kall, O, T, M); s_ = area2(j_) < 0; j_[s_], ju_[s_] = j_[s_][:, ::-1], ju_[s_][:, ::-1]; c_, k_, u_ = np.concatenate([c_, j_]), np.r_[k_, jk_], np.concatenate([u_, ju_])
    out_ = ~shapely.contains_xy(Polygon(Z.YARD).buffer(.6), *c_.mean(1)[:, :2].T); c_, u_, k_ = c_[out_], u_[out_], k_[out_]      # the yard and its lane are ours: a scrap of the city's stuck in the wall
    np.savez_compressed(HERE / 'cache/cover.npz', T=c_.astype('f4'), uv=u_.astype('f4'), K=k_); print('cover', len(c_), 'triangles', int((k_ == 'hedge').sum()), 'planted')
    np.savez_compressed(HERE / 'cache/floors.npz', T=T.astype('f4'), M=M, uv=uv.astype('f4')); (HERE / 'data/beds.json').write_text(json.dumps([[[round(x, 2), round(y, 2)] for x, y in b.exterior.coords] for b in beds]))
    print('floor', len(T), {k: int((M == k).sum()) for k in np.unique(M)})
    # checks: covered without holes, border as in the city
    c = unary_union(shapely.polygons(T[~w][:, :, :2]).tolist()); hole = O.buffer(-1.5).difference(c.buffer(.02)).difference(basin).difference(rim.difference(unary_union(beds)))
    m = ~shapely.contains_xy(O, *Tall.mean(1)[:, :2].T); hole = hole.difference(unary_union(shapely.polygons(Tall[m][:, :, :2]).tolist()).buffer(.02))                          # what stays with the city
    print('uncovered inside the outline', round(hole.area, 1), 'm2', [(round(g.representative_point().x), round(g.representative_point().y), round(g.area, 1)) for g in getattr(hole, 'geoms', [hole]) if g.area > .3][:12])
if __name__ == '__main__': main()
