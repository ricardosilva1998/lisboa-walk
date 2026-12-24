# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of the lanes -> cache/floors.npz (T triangles, M material, uv), as parts/alfama/floors.py makes it.   $U parts/alfama_core/floors.py
The simple city's own triangles inside our outline (no gap at the border); every stairway of the map gets real steps."""
import json, os, pathlib, sys
os.environ['PLACE'] = 'alfama_core'; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'alfama')); sys.dont_write_bytecode = True
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
from collections import Counter
from study import HERE
import floors as A, lines
KIND = {**A.KIND, 'lane': 'cubes', 'sett': 'cubes', 'steps': 'cubes'}                                                              # a lane is paved from wall to wall: no pavement, no kerb; the city's sloping 'steps' too, real steps are laid on top
def church_steps():
    """Steps before São Miguel, from miguel.py itself (it loads only inside Blender): outline, and per step its front and back edge and height, world metres."""
    import math; s = (HERE / 'miguel.py').read_text(); a = s.index('N, RISE, Z0 = '); g = dict(math=math, np=np, W=18.71, PW=3.95, MID=.14); assert 'W, C = 18.71' in s and '\nPW = 3.95' in s and ', MID = 16.93, 18.15, .14' in s, 'miguel.py has other measures'; exec(s[a:s.index('\ndef stair(m)')], g)
    f = s[s.index('FRAME = ('):]; (ox, oy), turn = eval(f[f.index('('):f.index(';')]); c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn)); w = lambda p: (ox + p[0]*c - p[1]*d, oy + p[0]*d + p[1]*c)
    return Polygon([w(p) for p in g['STAIR']]).buffer(0), [([w(p) for p in g['edge'](k)], [w(p) for p in g['edge'](k - 1)] if k else [w(p) for p in ((1.9, .1), (11.6, .1), (14.76, .1))], g['Z0'] - g['RISE']*k - .03) for k in range(g['N'])]
LEDGE = Polygon([(700.4, -463), (700.4, -467.5), (699.6, -468.1), (692.6, -471.2), (684, -478.7), (684, -466)])      # garden behind the first house, 2.4 m above the lane: a wall between them, not a slope
DIP = Polygon([(700.4, -463), (706.8, -463), (706.8, -470.4), (700.4, -470.4)])                             # the laser saw a hollow of 1 m here; photo 362 shows a level lane at the foot of the stairs
STAIR = LineString([(716.26, -541.11), (707.42, -529.99), (692.27, -513.25)])                              # Escadinhas de São Miguel and the stair of Largo da Cantina: no terrace edge nearer than 1.5 m
GALERIA = Polygon([(698.3, -511), (698, -512.6), (696.9, -513.3), (695.2, -513.3), (694.57, -514), (696.29, -515.9), (702, -515.9), (703, -513), (703, -511)])      # four terraces the laser sees with sharp edges: beside the small house, level at 17.2 m, as far as the long stair
CANTINA = Polygon([(696, -517.5), (697, -520), (703.4, -526.2), (704.6, -525.2), (706.4, -523.6), (709.8, -522.2), (711.9, -520), (712.4, -517.3), (711.2, -516.8), (709, -512.5), (704, -512)]).difference(STAIR.buffer(1.5)).difference(GALERIA)      # before the stair, level at 14.0 m, 2.5 m over
ROW = Polygon([(712.4, -517.3), (711.9, -520), (709.8, -522.2), (706.4, -523.6), (704.95, -525.5), (708.3, -529.2), (711, -525.6), (712.2, -524.3), (714.6, -522), (717.1, -519.9), (719.1, -517.6), (719.2, -515), (712.4, -515)])      # the footway at 11.5 m before the row of houses, 2 m over the lane, on to the landing of the stairs as the map draws it
CANAS = Polygon([(690, -546), (702.2, -546), (701.8, -536.6), (702.7, -535.3), (704.5, -534.2), (707, -532.6), (707.6, -531.4), (706.9, -529.5), (697, -535), (690, -541)])      # and the end of Beco das Canas at 13.5 m, 5.5 m over the yard
TERRACES = [LEDGE, GALERIA, CANTINA, ROW, CANAS]
WALLS = [None, LineString([(698, -512.6), (696.9, -513.3), (695.2, -513.3), (694.57, -514), (696.29, -515.9), (702, -515.9)]), CANTINA.exterior.intersection(shapely.box(702.3, -527, 712.5, -517.2)), LineString([(708.3, -529.2), (711, -525.6), (712.2, -524.3), (714.6, -522), (717.1, -519.9), (719.1, -517.6), (719.2, -515)]), LineString([(702.2, -546), (701.8, -536.6), (702.7, -535.3), (704.5, -534.2), (705.6, -533.5)])]
BARS = shapely.union_all([LEDGE.exterior, *WALLS[1:]]); FREE = shapely.union_all(WALLS[1:]).buffer(1.2)
OPEN = {-1: CANTINA.exterior.difference(shapely.union_all([FREE, ROW.buffer(.01)])), -2: shapely.union_all([GALERIA.exterior, ROW.exterior, CANAS.exterior]).difference(shapely.union_all([FREE, CANTINA.buffer(.01)]))}; WITHOUT = {-1: [LEDGE], -2: [LEDGE, CANTINA], 0: TERRACES}      # where a terrace has no wall, both sides run into each other
def ledge(T, K):
    """The triangles cut along the terraces; on which of them each lies (0 none, 1 LEDGE ...)."""
    for L in TERRACES:
        P = shapely.polygons(T[:, :, :2]); cut = np.flatnonzero(shapely.intersects(P, L.exterior) & (np.abs(A.area2(T)) > 1e-4)); keep = np.ones(len(T), bool); keep[cut] = False; more, kind = [T[keep]], [K[keep]]
        for i in cut:
            f = A.plane(T[i])
            for q in (A.tri(P[i].intersection(L)), A.tri(P[i].difference(L))):
                if len(q): more.append(np.dstack([q, f(q[..., 0], q[..., 1])])); kind.append(np.full(len(q), K[i]))
        T, K = np.concatenate(more), np.concatenate(kind); thin = np.abs(A.area2(T)) < .005*np.linalg.norm(T - np.roll(T, -1, 1), axis=2).max(1); T, K = T[~thin], K[~thin]      # a sliver would have a corner on its own edge for ever
    return T, K
def on_terrace(c): out = np.zeros(len(c), int); [out.__setitem__(shapely.contains_xy(L, *c[:, :2].T), i) for i, L in enumerate(TERRACES, 1)]; return out
def wall(T, side, built):
    """Upright faces along the terraces, from the lane up; a parapet on the open ones where one could fall more than 0.7 m."""
    out, done = [], []
    for k, L in enumerate(TERRACES, 1):
        on, ring = side == k, L.exterior; near = lambda p: shapely.dwithin(shapely.points(p[:, :2]), ring, .003); low = T[~on].reshape(-1, 3); at = {tuple(np.round(v[:2], 2)): v[2] for v in low[near(low)]}; a, b = T[on].reshape(-1, 3), np.roll(T[on], -1, 1).reshape(-1, 3); m = near(a) & near(b) & near((a + b)/2)
        for u, v in zip(a[m], b[m]):
            lo = [at.get(tuple(np.round(p[:2], 2))) for p in (u, v)]; mid = shapely.Point((u + v)[:2]/2)
            if None in lo or np.hypot(*(u - v)[:2]) < .01 or any(mid.distance(r) < .003 for r in done): continue      # shared with a terrace before: its wall stands there
            c, d = np.r_[u[:2], lo[0]], np.r_[v[:2], lo[1]]; drop = min(u[2] - c[2], v[2] - d[2])
            if k > 1 and drop > .7 and not built.contains(mid):
                h, e = np.array([0, 0, .85]), (v - u)[:2]/np.hypot(*(v - u)[:2]); i = np.array([-e[1], e[0], 0])*.28; i = i if L.contains(shapely.Point(((u + v)/2 + i*.2)[:2])) else -i; p, q = u + h, v + h      # outer face up to p q, a cap, the inner face, both ends
                out += [(p, c, d), (p, d, q), (p, q, q + i), (p, q + i, p + i), (p + i, q + i, v + i), (p + i, v + i, u + i), (p, p + i, u + i), (p, u + i, u), (q, v, v + i), (q, v + i, q + i)]
            else: out += [(u, c, d), (u, d, v)]
        done.append(ring)
    return np.array(out)
def footway(T, side):
    """ROW, south-west end: one even plane from 11.5 m at the houses to 11.15 m at the landing; the laser sees only a slope from the footway down to the lane there."""
    T = T.copy(); m = np.repeat(side == 4, 3); v = T.reshape(-1, 3); a, b = np.array((712, -522.)), np.array((707.9, -529.2)); s = np.clip(((v[:, :2] - a) @ (b - a))/((b - a) @ (b - a)), 0, 1); t = np.clip((713.5 - v[:, 0])/2.5, 0, 1)*m; v[:, 2] += (11.5 - .35*s - v[:, 2])*t*t*(3 - 2*t); return T
def level(T, side, ways):
    """The ground beside a stair (not on GALERIA, 2: there the stairs show their stone sides) as high as the stair, from 0.5 m past its edge going over to the slope: no cobbles through the treads. Beco das Canas is a stair from the house to the parapet."""
    flat = np.abs(A.area2(T)) > 1e-4; H = lines.Height(T[flat]); T = T.copy(); v = T.reshape(-1, 3); of = np.repeat(side, 3); cs = np.repeat(T.mean(1)[:, :2], 3, 0); p = shapely.points(v[:, :2])
    for w, _, width in ways:
        l = LineString(w); d = shapely.distance(l, p); m = np.flatnonzero((d < width/2 + 5) & (of != 2)); s = shapely.line_locate_point(l, p[m]); o = shapely.get_coordinates(shapely.line_interpolate_point(l, s)); z = H(o); ok = np.isfinite(z) & ~shapely.intersects(shapely.linestrings(np.stack([v[m, :2] + (cs[m] - v[m, :2])*.01, o], 1)), BARS); m, z, s, o = m[ok], z[ok], s[ok], o[ok]
        a = np.array(l.interpolate(.5).coords[0]) - l.coords[0]; b = np.array(l.interpolate(l.length - .5).coords[0]) - l.coords[-1]; q = v[m, :2] - o; past = np.where(s < .001, -(q @ a)/.5, np.where(s > l.length - .001, -(q @ b)/.5, 0)); wide = np.where(of[m] == 5, 5, np.where(of[m] == 4, 1., 1. if width > 5 else 2.8))
        t = np.clip((width/2 + wide - d[m])/(wide - .5), 0, 1)*np.clip(1 - past/(.8 if width > 5 else 2), 0, 1); v[m, 2] += (z - v[m, 2])*t*t*(3 - 2*t)
    return T
def garden_steps(H, F, n=12, a=(704.7, -466.1), b=(700.36, -466.1), half=.85):
    """Up to the garden: the way on to the west must stay open."""
    lo, hi = H(np.array([a]))[0], H(np.array([[b[0] - .4, b[1]]]))[0]; x = np.linspace(a[0], b[0], n + 1); z = lo + (hi - lo)*np.arange(1, n + 1)/n; y0, y1 = a[1] - half, a[1] + half; assert 1.2 < hi - lo < 2.6, (lo, hi)
    for i in range(n):
        p, q, h, u = x[i], x[i+1], z[i], z[i] - (hi - lo)/n; g = p - q; face = lambda *c: np.array([(c[0], c[1], c[2]), (c[0], c[2], c[3])]); uv = lambda w, h: np.array([((0, 0), (w, 0), (w, h)), ((0, 0), (w, h), (0, h))])
        F(face((p, y0, h), (p, y1, h), (q, y1, h), (q, y0, h)), 'step', uv(2*half, g) + i*.37); F(face((p, y1, u - .02), (p, y0, u - .02), (p, y0, h), (p, y1, h))[:, ::-1], 'step', uv(2*half, h - u)[:, ::-1] + i*.37)
        for y, d in ((y0, -1), (y1, 1)): F(face((p, y, lo - .6), (q, y, lo - .6), (q, y, h), (p, y, h))[:, ::d], 'step', uv(g, h - lo + .6)[:, ::d] + i*.37)
def laser(T, O, built, steps, on=None):
    """on: which terrace each triangle lies on; each terrace and the rest keep to the laser points of their own side (-1: as if there were only LEDGE, -2: LEDGE and CANTINA), 1.5 m off the walls.   Heights from the laser instead of the simple city's coarse triangles, which stand in false cliffs here; the last 3 m to our border go over to the city's own height."""
    from scipy import ndimage as nd
    import study as S
    if isinstance(on, np.ndarray):
        T = T.copy()
        for k in np.unique(on):
            m = on == k; t = laser(T[m], O, built, steps, int(k))
            for way, line in OPEN.items() if k != 1 else (): w = np.clip(1 - shapely.distance(shapely.points(t[:, :, :2]), line)/2.5, 0, 1); w = w*w*(3 - 2*w); t[:, :, 2] += (laser(T[m], O, built, steps, way)[:, :, 2] - t[:, :, 2])*w
            T[m] = t
        return T
    up = Polygon(json.loads((HERE.parent / 'alfama/data/outline.json').read_text())['outline']).buffer(.1)
    G = S.scan('ground'); x = np.arange(S.X0 + .125, S.X1, .25); y = np.arange(S.Y0 + .125, S.Y1, .25); X, Y = np.meshgrid(x, y); Z = S.at(G, X.ravel(), Y.ravel()).reshape(X.shape); ok = np.isfinite(Z) & ~shapely.contains_xy(built.buffer(.45), X, Y) & ~shapely.contains_xy(steps.buffer(.2), X, Y) & ~shapely.contains_xy(up.buffer(.6), X, Y) & (shapely.contains_xy(TERRACES[on - 1].buffer(-.7).difference(shapely.union_all(WALLS[1:]).buffer(1.5)), X, Y) if on and on > 0 else ~shapely.contains_xy(shapely.union_all([L.buffer(.9) for L in WITHOUT[min(on or 0, 0)]] + ([shapely.union_all(WALLS[1:]).buffer(1.5)] if on != -1 else [])), X, Y))      # not the terrace 11 m higher
    if not on or on < 0: m = shapely.contains_xy(DIP.buffer(.4), X, Y); lane = (x > 707.4) & (x < 709.4); Z[m] = np.broadcast_to(np.nanmedian(Z[:, lane], 1)[:, None], Z.shape)[m]; ok = ok | m
    out = np.full(Z.shape, np.nan)
    X0, Y0, z0 = X - X.mean(), Y - Y.mean(), np.where(ok, Z, 0)
    for r in (3.2, 5, 12, 40):                                                                  # a small tilted plane through what the laser sees round each point, 80 cm wide, wider under the houses: a mean would bend the slope along every wall
        g = lambda a: nd.gaussian_filter(np.where(ok, a, 0.), r)/w; w = np.maximum(nd.gaussian_filter(ok.astype(float), r), 1e-9); mx, my, mz = g(X0), g(Y0), g(z0); e = .1*(r*.25)**2; xx, yy, xy = g(X0*X0) - mx*mx + e, g(Y0*Y0) - my*my + e, g(X0*Y0) - mx*my; xz, yz = g(X0*z0) - mx*mz, g(Y0*z0) - my*mz; d = xx*yy - xy*xy
        m = np.isnan(out) & (w > .12); out[m] = (mz + np.clip((xz*yy - yz*xy)/d, -.6, .6)*(X0 - mx) + np.clip((yz*xx - xz*xy)/d, -.6, .6)*(Y0 - my))[m]
    v = T.reshape(-1, 3).copy(); i, j = np.clip(((v[:, 1] - y[0])/.25), 0, len(y) - 1.01), np.clip(((v[:, 0] - x[0])/.25), 0, len(x) - 1.01); seen = np.isfinite(out); new = nd.map_coordinates(out[tuple(nd.distance_transform_edt(~seen, return_distances=False, return_indices=True))], [i, j], order=1); has = np.ones(len(v), bool) if on and on > 0 else seen[np.round(i).astype(int), np.round(j).astype(int)]
    edge = O.exterior.difference(up).union(O.exterior.intersection(shapely.box(704, -465, 710, -460)))      # below the terrace wall of Santa Luzia the ground stays down; only at the way up to Portas do Sol do the two meet
    if not on or on < 0:                                                                        # beside the way up, at the foot of the terrace wall, the city's height jumps by 0.8 m within a metre: a bank. There the laser's height, lifted as much as at the way up
        q = np.hypot(*(v[:, :2] - (703.9, -463.2)).T); m = shapely.contains_xy(DIP.buffer(1.5), *v[:, :2].T) & ((v[:, 0] < 704) | (v[:, 0] < 707) & (shapely.distance(shapely.points(v[:, :2]), edge) > .25)); v[m, 2] = new[m] + (v[:, 2] - new)[q.argmin()]
    t = np.clip(shapely.distance(shapely.points(v[:, :2]), edge)/3, 0, 1); t = t*t*(3 - 2*t)*has; v[:, 2] += (new - v[:, 2])*t; print('laser moves the ground by', np.round(np.percentile(np.abs((new - T.reshape(-1, 3)[:, 2])*t), [50, 90, 99]), 2)); return v.reshape(-1, 3, 3)
BROAD = LineString([(693.6, -493.65), (689.3, -490.7)]), 6.4                                          # head of Calçadinha da Figueira: the map draws a narrow stair in the middle of a bank of 3.3 m; one broad stair from the corner house to the wall instead
ESCADA = LineString([(706.25, -530.92), (715.09, -542.04)]), 5.2                                     # Escadinhas de São Miguel, lower flight: the ground beside it falls as steeply as the stair, a bank of cobbles; so the stair goes from wall to lane (the map's line lies at its right edge)
def street_ends(l, ways, half=1.7):
    """The map leads side stairs to the middle of the street they come from: cut back to its edge there, or steps and handrail stand across the lane."""
    from shapely.geometry import Point
    if l.distance(Point(693.5, -492.8)) < .01 and l.length < 5: return BROAD[0]
    if l.distance(Point(711.84, -535.55)) < .05: return ESCADA[0]
    for w in ways:
        if w['tags'].get('highway') in (None, 'steps') or w['tags'].get('area') or len(w['p']) < 2: continue
        s = LineString(w['p'])
        for e in (l.coords[0], l.coords[-1]):
            if s.distance(Point(e)) < .1 and min(np.hypot(e[0] - q[0], e[1] - q[1]) for q in (s.coords[0], s.coords[-1])) > 1.5: l = max(getattr(c := l.difference(Point(e).buffer(half)), 'geoms', [c]), key=lambda g: g.length)
    return l
def joined(T, K):
    """No corner of one triangle in the middle of a neighbour's edge: once the laser moves the corners, a black slit would open there."""
    for _ in range(20):
        a, b = T.reshape(-1, 3), np.roll(T, -1, 1).reshape(-1, 3); V = np.unique(np.round(a, 3), axis=0); e, v = shapely.STRtree(shapely.points(V[:, :2])).query(shapely.linestrings(np.stack([a[:, :2], b[:, :2]], 1)), predicate='dwithin', distance=.004)
        d, w = b[e] - a[e], V[v] - a[e]; L = (d[:, :2]**2).sum(1); f = (w[:, :2]*d[:, :2]).sum(1)/np.maximum(L, 1e-9); m = (np.minimum(f, 1 - f)*np.sqrt(L) > .01) & (np.abs(w[:, 2] - f*d[:, 2]) < .03); e, v, f = e[m], v[m], f[m]
        if not len(e): break
        o = np.argsort(np.abs(f - .5)); e, v = e[o], v[o]; _, i = np.unique(e//3, return_index=True); e, v = e[i], v[i]; q, k = e//3, e % 3; t = T[q]; n = np.arange(len(q)); A_, B_, C_ = t[n, k], t[n, (k + 1) % 3], t[n, (k + 2) % 3]; keep = np.ones(len(T), bool); keep[q] = False
        T, K = np.concatenate([T[keep], np.stack([A_, V[v], C_], 1), np.stack([V[v], B_, C_], 1)]), np.r_[K[keep], K[q], K[q]]
    print('corners in the middle of an edge, left', len(e), np.round(V[v[:4]], 3).tolist() if len(e) else ''); return T, K
def main():
    O, T, K, Tall, Kall = A.city(); print('kinds', Counter(K.tolist()), len(T), 'triangles')
    from simple import houses
    mine = set(json.loads((HERE / 'data/outline.json').read_text())['houses']); built = shapely.union_all([shapely.union_all(shapely.polygons(t[:, :, :2][np.abs(A.area2(t)) > .02])) for k, (t, *_) in houses().items() if k in mine]).buffer(-.3)
    c = T.mean(1); road = T[np.isin(K, ['asphalt', 'tram'])]; lane = T[np.isin(K, ['lane', 'sett'])]; D_ = lambda t: shapely.distance(shapely.union_all(shapely.polygons(t[:, :, :2])[np.abs(A.area2(t)) > 1e-4]), shapely.points(c[:, :2])) if len(t) else np.full(len(c), 99.); no = (K == 'stone') & (D_(lane) < .6) & (D_(road) > .3); T, K = T[~no], K[~no]; print('lane kerbs taken away', no.sum())
    T, K = ledge(T, K); F = A.Floor(); T, K = joined(*A.split(*A.split(T, K, .95), .95)); c = T.mean(1); deep = shapely.contains_xy(built.buffer(-1.2), c[:, 0], c[:, 1]); T, K, c = T[~deep], K[~deep], c[~deep]      # nobody sees the ground deep under a house
    D = json.loads((HERE / 'data/osm.json').read_text()); ways = []
    for w in D['ways']:
        if w['tags'].get('highway') != 'steps' or len(w['p']) < 2: continue
        l = LineString(w['p']); c = street_ends(l, D['ways']).intersection(O)
        for g in getattr(c, 'geoms', [c]):
            if g.geom_type == 'LineString' and g.length > 1: ways.append((list(g.coords), round(int(w['tags']['step_count'])*g.length/l.length) if w['tags'].get('step_count', '').isdigit() else None, next((b for a, b in (BROAD, ESCADA) if c.equals(a)), float(w['tags'].get('width', '2') or 2))))
    c = T.mean(1); side = on_terrace(c); steps, treads = church_steps(); T = level(footway(laser(T, O, built, steps, side), side), side, ways); W = wall(T, side, built); flat = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-4; T, K, c = T[flat], K[flat], c[flat]; K = np.where(np.isin(K, ['block', 'yard']) & ~shapely.contains_xy(built, c[:, 0], c[:, 1]), 'path', K)      # lanes and yards between the houses are paved
    P = shapely.polygons(T[:, :, :2]); hit = shapely.intersects(P, steps); keep, more, kind = ~hit, [], []                                             # the ground ends at the church's steps
    for i in np.flatnonzero(hit & (np.abs(A.area2(T)) > 1e-4)):
        q = A.tri(P[i].difference(steps)); f = A.plane(T[i])
        if len(q): more.append(np.dstack([q, f(q[..., 0], q[..., 1])])); kind += [K[i]]*len(q)
    T, K = np.concatenate([T[keep], *more]), np.r_[K[keep], kind]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); steep = np.abs(n[:, 2]) < .5*np.linalg.norm(n, axis=1); F.add(T, ''); F.M = ['kerb' if s else KIND[k] for k, s in zip(K, steep)]; F.add(W, 'skirt')
    lying = ~steep & (np.abs(A.area2(T)) > 1e-4); H = lines.Height(T[lying]); lines.kerbs(T[lying], np.array([KIND[k] for k in K[lying]]), F.add, H)
    garden_steps(H, F.add)
    for a, b, z in treads:                                                                      # what one walks on, 3 cm under the stones of miguel.glb; no upright faces, they would lie in the same plane as its own and flicker
        for i in (0, 1): F.add([[(*a[i], z), (*a[i+1], z), (*b[i+1], z)], [(*a[i], z), (*b[i+1], z), (*b[i], z)]], 'step', np.zeros((2, 3, 2)))
    print(len(ways), 'stairs'); lines.stairs(ways, H, F.add, even_rise=True, trim=True)
    T = np.concatenate(F.T); M = np.array(F.M); uv = np.concatenate(F.U); has = np.isfinite(uv[:, 0, 0]); flip = (M != 'kerb') & (M != 'step') & ~has & (A.area2(T) < 0); T[flip] = T[flip][:, ::-1]
    out = ~shapely.contains_xy(O, *Tall.mean(1)[:, :2].T) & (shapely.distance(shapely.points(Tall.mean(1)[:, :2]), O) < 12); Fa, Fm = A.skirts(T, M, Tall[out], O, Polygon()); T = np.concatenate([T, Fa]); M = np.r_[M, Fm]; has = np.r_[has, np.zeros(len(Fa), bool)]; uv = np.concatenate([uv, np.full((len(Fa), 3, 2), np.nan)])
    q = T[:, :, :2].copy(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.abs(n/(np.linalg.norm(n, axis=1)[:, None] + 1e-12)); w = n[:, 2] < .5; q[w] = np.where((n[w][:, 0] > n[w][:, 1])[:, None, None], T[w][:, :, [1, 2]], T[w][:, :, [0, 2]]); q[has] = uv[has]; q /= np.array([A.SIZE[k] for k in M])[:, None, None]
    np.savez_compressed(HERE / 'cache/floors.npz', T=T.astype('f4'), M=M, uv=q.astype('f4')); print('floor', len(T), dict(Counter(M.tolist())))
if __name__ == '__main__': main()
