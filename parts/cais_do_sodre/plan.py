# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of this part, cut out of the simple city's surface so that the edges meet without a step.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/plan.py      -> cache/ground.npz (triangles, kind of each) and place.json (outline with the kept simple houses left out)"""
import functools, json, math, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, nearest_points
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'far'))
OUT = [(-66,-818.8),(-91.5,-818.8),(-91.5,-806),(-119,-803),(-119,-756),(-196,-750),(-228,-756),(-228,-733),(-306,-716),(-306,-674),(-338,-674),(-366,-727),(-387,-718),(-389,-708),(-417,-708),(-417,-655),(-440,-645),(-440,-633),
    (-508,-633),(-508,-588),(-528,-572),(-541,-560),(-533,-541),(-536,-533),(-549,-531),(-551,-541),(-560,-545),(-609,-503),(-618,-514),(-628,-512),(-645,-518),(-668,-542),(-712,-500),(-728,-487),(-785,-469),(-812,-476),(-834,-576),(-838,-605),(-742,-640),(-763,-697),(-767,-752),(-739,-756),
    (-741,-790),(-672,-797),(-672,-822),(-465,-822),(-465,-847),(-66,-847)]
OURS = {'w285355889', 'w636432783', 'w636444743', 'w39729235', 'w708571908', 'c4901012001001'}          # buildings we model: station with its two halls, market, the three-cornered house (TRIANGLE; the simple city has it under the council's number) and the piece of Rua do Alecrim between its two arches, which the map calls a building. Houses in cache/rows.json are built by houses.py; the others inside keep their simple house
# the street trees beyond the west end of the pink street: plain crowns of the simple city, seen down its middle; hidden, and ours stand there (places.py): x, y, z, scale
ROW = [(-646.88, -513.69, -6.80, 1.0), (-650.98, -510.22, -6.78, 1.06), (-654.8, -506.95, -6.78, 1.2), (-657.95, -503.44, -6.76, 1.14), (-662.06, -499.59, -6.74, 1.2), (-666.02, -496.08, -6.73, 1.16), (-669.54, -492.74, -6.71, 1.14), (-673.16, -489.65, -6.62, 1.08), (-677.02, -486.12, -6.61, 1.02)]
HIDE = [[[x - .15, y - .15], [x + .15, y - .15], [x + .15, y + .15], [x - .15, y + .15]] for x, y in [q[:2] for q in ROW]]      # the lamp at (-110.2, -756.7) is hidden by ribeira_das_naus
TAKEN = ('w96321717', 'w96358489', 'w96358435', 'w285337618', 'w285337619', 'w285337622', 'r9423896', 'r3282334', 'w678738096', 'w678738097', 'w678738098', 'w689516036', 'w96321684', 'w96321686')      # simple houses built here since 25 December: hidden by a spot at their middle, so the outline and the cut of the city stay
def hidden():
    """Writes only "hide" of place.json: run alone (--hide) after a change of TAKEN or after far/tiles/*.house were built again."""
    import tiles
    M = tiles.read(Polygon(OUT).buffer(90).bounds)[2]; f = HERE / 'place.json'; d = json.loads(f.read_text()); spots = [p for k in TAKEN for p in M[k]]; d['hide'] = HIDE + [[[round(x + i, 2), round(y + j, 2)] for i, j in ((-.15, -.15), (.15, -.15), (.15, .15), (-.15, .15))] for x, y in spots]; f.write_text(json.dumps(d, ensure_ascii=False)); print('hidden', len(d['hide']), spots)
def buildings():
    from osm import load
    A = load()[-1]; return {k: g for k, (t, g) in A.items() if 'building' in t and g.intersects(Polygon(OUT))}
@functools.cache
def region():
    """OUT, widened to whole triangles of the simple city: the page hides its ground triangle by triangle, by their middles, so only this border leaves neither a hole nor double ground. -> polygon, {simple house: its middles}"""
    import tiles
    o = Polygon(OUT); X, K, M, top = tiles.read(o.buffer(90).bounds); P = shapely.make_valid(shapely.polygons(X[:, :, :2])); m = X[:, :, :2].mean(1); flat = shapely.area(P) > 1e-3; S = flat & (shapely.contains_xy(o, *m.T) | (shapely.area(shapely.intersection(P, o)) > 2))
    R = unary_union([o, unary_union(P[S]).buffer(.02, join_style='mitre')]).buffer(-.02, join_style='mitre'); R = Polygon(max(getattr(R, 'geoms', [R]), key=lambda g: g.area).exterior); hid = flat & shapely.contains_xy(R, *m.T)
    hole = unary_union(P[hid]).difference(R).area; twice = shapely.area(shapely.intersection(P[flat & ~hid], R)).sum(); print('border: ground missing outside', round(hole, 1), 'm2, twice inside', round(twice, 1), 'm2'); assert hole < 5 and twice < 150
    c = Polygon(json.loads((HERE.parent / 'comercio/place.json').read_text())['outline']); R = R.difference(c.buffer(.001, join_style='mitre')); R = Polygon(max(getattr(R, 'geoms', [R]), key=lambda g: g.area).exterior); print('left to Praça do Comércio', R.intersection(c).area)      # it lays its own floor there and hides the simple ground: ours lay 10 to 28 cm above it on 160 m2
    return R, M
SLOPE = Polygon([(-430,-822.6),(-180,-822.6),(-180,-860),(-430,-860)])                   # the planked slope into the river, rebuilt in ground.py
DOCK = [(-342.0,-786.0),(-341.4,-775.5),(-335.6,-759.8),(-325.4,-740.4),(-315.2,-717.7),(-310.5,-704.7),(-309.6,-696.9),(-310.6,-689.6),(-313.0,-684.6),(-316.7,-687.2),(-321.3,-688.9),(-325.8,-693.2),(-334.3,-706.8),(-350.2,-743.7),(-356.9,-760.4),(-363.0,-770.9),(-368.8,-777.4)]    # dry dock, inner edge of the rim (OSM w678721536)
RING = Polygon([(-179.3, -805.4), (-123.8, -805.4), (-123.8, -759.9), (-130.3, -759.9), (-130.3, -756.), (-172.3, -756.), (-172.3, -759.2), (-178., -759.2)])      # small dock beside the ministry, same as its water in ground.py
DUKE = Polygon([(-621,-668),(-612,-634),(-576,-634),(-572,-676),(-600,-672)])          # the island with the statue
HALL = Polygon([(-660.9 + (.5 * 30.427 + y) * -.4338 + o * .9010, -705.9 + (.5 * 30.427 + y) * .9010 + o * .4338) for o, y in ((-.9, -8.5), (-.9, 8.5), (-10.4, 8.5), (-10.4, -8.5))])         # the hall behind the station's open doors has its own floor (station.py)
OPEN = True                                                                                 # True: parts/cais_platforms brings its own floors for tracks and concourse (after release 6)
W = lambda s, t: (-757 - .9425 * s + .334 * t, -662 + .334 * s + .9425 * t)                  # station frame (PLATFORMS.md): metres west from the head of the tracks, metres across
RAILS = Polygon([W(*p) for p in [(-10, 24.95), (0, 24.95), (250, 24.95), (250, -14.), (207.4, -26.15), (170.8, -30.95), (146.5, -31.85), (130, -32.15), (-2, -32.15), (-10, -32.15)]]); NAVE = Polygon([W(*p) for p in [(-71.8, -5.8), (-86.3, -20.2), (-81.1, -25.5), (-71.2, -26.1), (-9.9, -26.1), (-9.9, -5.8)]])      # platforms, tracks and concourse: parts/cais_platforms has its own floors there
STATION_Z = Polygon([(-741,-641),(-672,-652),(-640,-672),(-628,-690),(-650,-752),(-668,-748),(-662,-706),(-684,-680)])         # zigzag floor round the station's front
# Rua do Alecrim climbs on a ramp, 8.5 m wide, over Pink Street and Rua de São Paulo, with a low lane on either side (laser, 50 cm). The simple city's grid smears these heights, so this knot is made anew.
RAMP_W = [(-583.0,-620.0),(-577.0,-603.5),(-572.9,-595.9),(-569.5,-588.1),(-571.1,-586.3),(-566.4,-574.1),(-559.9,-559.5),(-558.9,-562.5),(-554.2,-552.1),(-555.4,-551.4),(-549.6,-534.5),(-552,-522)]
RAMP_E = [(-575.0,-622.6),(-569.0,-609.0),(-565.6,-599.4),(-562.5,-591.8),(-560.7,-592.8),(-550.5,-567.5),(-551.9,-568.2),(-547.6,-558.2),(-545.5,-559.8),(-537.4,-542.0),(-528,-548),(-526,-522)]
RAMP_S = [0, 10, 17, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 95, 105, 110, 116]; RAMP_Z = [-5.2, -4.62, -4.42, -4.2, -3.6, -2.85, -2.2, -1.65, -1.2, -.72, -.1, .5, 1.05, 1.6, 2.1, 2.5, 2.78, 2.86, 3.0, 3.12, 3.2]     # metres along the axis from (-580, -640), height
AX0, AX = np.array([-580., -640.]), np.array([39., 120.]) / np.hypot(39, 120)
ramp_z = lambda xy: np.interp((np.asarray(xy) - AX0) @ AX, RAMP_S, RAMP_Z)
TRIANGLE = [(-560.2,-592.4),(-550.7,-568.6),(-524.0,-592.2)]                              # corner house between the two streets and the ramp; the map has no outline for it
KNOT = Polygon([(-595,-632),(-560,-632),(-560,-604),(-540,-604),(-540,-588),(-528,-578),(-528,-570),(-545,-552),(-530,-535),(-552,-526),(-580,-528),(-582,-545),(-600,-572)])
SAND = Polygon([(-180,-819.3),(-145,-819.3),(-130,-820.3),(-115,-821.2),(-85,-821.6),(-72,-823),(-66,-823.9),(-60,-823.9),(-60,-861),(-180,-861)])      # the beach below the quay wall
def beach():
    """Heights of the beach out of the laser scan, smoothed over 1.5 m, the way parts/comercio/floor.py sand() does it, so that both meet at x -66. The scan ends at the water (-10.3); from there it runs on down, 9 cm a metre."""
    sys.path.insert(0, str(ROOT / 'tools')); from height import height; from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
    x, y = np.arange(-179, -39.9, .5), np.arange(-815, -870.1, -.5); X, Y = np.meshgrid(x, y); g = height(X.ravel(), Y.ravel())[0].reshape(X.shape); low = shapely.contains_xy(SAND.union(box(-180, -875, -60, -855)).buffer(-.7), X, Y) | (X > -66) & (Y < -825); wet = low & (Y < -820) & ~(g > -10.15); ok = low & np.isfinite(g) & ~wet & (g < -7.6)
    i = distance_transform_edt(~ok, return_indices=True)[1]; z = np.where(ok, g, g[tuple(i)]); z = np.where(wet, np.minimum(z, -10.15) - .045 * distance_transform_edt(wet), z); z = gaussian_filter(z, 3)
    return lambda p: map_coordinates(z, [(y[0] - np.asarray(p)[:, 1]) * 2, (np.asarray(p)[:, 0] - x[0]) * 2], order=1, mode='nearest')
def fresh(poly, kind, zf, step=2.5):
    """Flat triangles over a new surface."""
    A = []; b = poly.bounds
    for x in np.arange(np.floor(b[0] / step) * step, b[2], step):
        for y in np.arange(np.floor(b[1] / step) * step, b[3], step):
            g = poly.intersection(box(x, y, x + step, y + step))
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type == 'Polygon' and q.area > 1e-4: A += [np.array(t.exterior.coords)[:3, :2] for t in shapely.constrained_delaunay_triangles(q).geoms if t.area > 1e-6]
    A = np.array(A); return np.dstack([A, zf(A.reshape(-1, 2)).reshape(-1, 3)]), np.full(len(A), kind, np.int16)
def knot(T, K, k, B):
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    sys.path.insert(0, str(ROOT / 'tools')); from height import height
    ramp = Polygon(RAMP_W + RAMP_E[::-1]); zone = KNOT.intersection(Polygon(OUT)); solid = unary_union([g for n, g in B.items() if n != 'w708571908'] + [Polygon(TRIANGLE)]); assert ramp.is_valid
    low = zone.difference(solid.buffer(.02)).difference(ramp.difference(unary_union([Polygon(a) for a in ARCHES]).buffer(.05))); top = zone.intersection(ramp).difference(solid)
    x, y = np.meshgrid(np.arange(-606, -520, 1.), np.arange(-636, -520, 1.)); xy = np.c_[x.ravel(), y.ravel()]; good = shapely.contains_xy(KNOT.buffer(4).difference(solid.buffer(.6)).difference(ramp.buffer(1.6)), xy[:, 0], xy[:, 1]); xy = xy[good]; z = height(*xy.T)[0]; q = np.isfinite(z) & (z < -4.); xy, z = xy[q], z[q]
    d = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1)); z = np.array([np.median(z[r < 2.6]) for r in d]); lin, nea = LinearNDInterpolator(xy, z), NearestNDInterpolator(xy, z); zl = lambda p: np.where(np.isfinite(v := lin(p)), v, nea(p))
    old = (T.copy(), K.copy()); T, K = split(T, K, zone.difference(solid)); add = []
    edge = zone.exterior; F = shapely.STRtree(shapely.polygons(old[0][:, :, :2])); fl = np.abs(np.cross(old[0][:, 1] - old[0][:, 0], old[0][:, 2] - old[0][:, 0])[:, 2]) > 1e-5
    def base(p):
        r = [np.linalg.solve(np.c_[old[0][i][:, :2], np.ones(3)], old[0][i][:, 2]) @ [*p, 1] for i in F.query(Point(p), predicate='dwithin', distance=.05) if fl[i]]; return min(r) if r else np.nan
    def zlow(p):                                                    # runs into the old surface over the last 3 m, so nothing steps
        r = zl(p); d = shapely.distance(edge, shapely.points(p)); near = np.flatnonzero(d < 3)
        for i in near:
            e = np.array(edge.interpolate(edge.project(Point(p[i]))).coords[0]); b = base(e)
            if np.isfinite(b) and abs(b - r[i]) < .8: w = d[i] / 3; r[i] = r[i] * w + (b + zl(p[i:i + 1])[0] - zl(e[None])[0]) * (1 - w)
        foot = LineString([RAMP_W[0], RAMP_E[0]]); d = shapely.distance(foot, shapely.points(p))      # the square meets the foot of the ramp
        for i in np.flatnonzero(d < 4): e = np.array(foot.interpolate(foot.project(Point(p[i]))).coords[0]); w = d[i] / 4; r[i] = r[i] * w + ramp_z(e[None])[0] * (1 - w)
        return r
    paulo = LineString([(-515,-594),(-613,-508)]); sp = low.intersection(paulo.buffer(3.1)).intersection(box(-590,-590,-520,-520)); add += [fresh(sp, k('tram'), zlow), fresh(low.difference(sp), k('square'), zlow)]
    axis = LineString([AX0, AX0 + AX * 126]); road = top.intersection(axis.buffer(2.9)); kerb = top.intersection(axis.buffer(3.12)).difference(road); walk = top.difference(axis.buffer(3.12)); lift0 = lambda p: ramp_z(p) + .12 * np.clip(((p - AX0) @ AX - 20) / 6, 0, 1) * np.clip((116 - (p - AX0) @ AX) / 4, 0, 1)
    rim = Polygon(OUT).exterior
    def join(z):                                                    # the ramp runs into the simple city's street over the last 6 m
        def f(p):
            p = np.asarray(p, float); v = z(p); d = shapely.distance(rim, shapely.points(p))
            for i in np.flatnonzero(d < 6):
                e = np.array(rim.interpolate(rim.project(Point(p[i]))).coords[0]); b_ = [o for o in theirs.at(e) if abs(o - v[i]) < 1.2]
                if b_: v[i] += (1 - d[i] / 6) * (min(b_, key=lambda o: abs(o - v[i])) - z(e[None])[0])
            return v
        return f
    theirs = Floor((M := np.load(ROOT / 'far/cache/mesh.npz')['X'].astype(float))[np.hypot(*(M.mean(1)[:, :2] - (-543, -545)).T) < 60]); ramp_, lift = join(ramp_z), join(lift0)
    add += [fresh(road, k('sett'), ramp_), fresh(kerb, k('stone'), lift), fresh(walk, k('pavement'), lift)]
    for g in getattr(road, 'geoms', [road]):                        # kerb faces
        c = np.array(g.exterior.segmentize(2.).coords)[:, :2]
        for a, b in zip(c, c[1:]):
            m = Point((a + b) / 2)
            if abs(axis.distance(m) - 2.9) < .05: za, zb = ramp_(np.array([a, b])); ha, hb = lift(np.array([a, b])); add.append((np.array([[(*a, za), (*b, zb), (*b, hb)], [(*a, za), (*b, hb), (*a, ha)]])[:, ::-1], np.full(2, k('stone'), np.int16)))
    foot = lambda P: np.array([(*p, zlow(np.array([p]))[0]) for p in P]); wall = {}
    for n_, l in (('w', RAMP_W[:3]), ('w2', RAMP_W[4:7]), ('e', RAMP_E[:3]), ('e2', RAMP_E[4:6])): p = np.array(LineString(l).segmentize(1.5).coords); wall['wall_' + n_] = np.c_[foot(p), ramp_z(p)]
    return np.concatenate([T] + [a for a, _ in add]), np.concatenate([K] + [b for _, b in add]), wall
ARCHES = [[(-569.5,-588.1),(-562.5,-591.8),(-565.6,-599.4),(-572.9,-595.9)], [(-558.9,-562.5),(-554.2,-552.1),(-547.6,-558.2),(-551.9,-568.2)]]           # over Pink Street, over Rua de São Paulo (OSM w654531338, w757664466)
PINK = [(-536.0,-596.4),(-552.0,-596.7),(-561.0,-596.6),(-567.5,-593.6),(-574.2,-588.8),(-600.5,-565.0),(-641.3,-527.3)]
def trim(T, K, out):
    """Upright kerb faces that run over the border end at it."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]; bad = np.flatnonzero((np.abs(n) <= 1e-7) & ~shapely.covers(out.buffer(.02), shapely.multipoints(T[:, :, :2].reshape(-1, 2), indices=np.repeat(np.arange(len(T)), 3)))); A, B = [np.delete(T, bad, 0)], [np.delete(K, bad)]
    for i in bad:
        t = T[i].astype(float); d = max((t[j] - t[k] for j in range(3) for k in range(3)), key=lambda v: np.hypot(*v[:2])); l = np.hypot(*d[:2]); u = d[:2] / l; o = t[0, :2]; s = (t[:, :2] - o) @ u; g = LineString([o + u * s.min(), o + u * s.max()]).intersection(out); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.length)
        if g.length < .02: continue
        lo, hi = sorted((np.array(p) - o) @ u for p in (g.coords[0], g.coords[-1])); q = list(np.c_[s, t[:, 2]])
        for lim, sg in ((lo, 1), (hi, -1)):
            r = []
            for a, b in zip(q, q[1:] + q[:1]):
                ia, ib = sg * (a[0] - lim) >= -1e-9, sg * (b[0] - lim) >= -1e-9
                if ia: r.append(a)
                if ia != ib: f = (lim - a[0]) / (b[0] - a[0]); r.append(a + (b - a) * f)
            q = r
        v = [[*(o + u * a), z] for a, z in q]; A.append(np.array([[v[0], v[j], v[j + 1]] for j in range(1, len(v) - 1)], T.dtype).reshape(-1, 3, 3)); B.append(np.full(max(0, len(v) - 2), K[i], K.dtype))
    return np.concatenate(A), np.concatenate(B)
class Floor:
    """Heights of the flat triangles at a point (several where streets lie over each other)."""
    def __init__(s, T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s.i = np.flatnonzero(np.abs(n[:, 2]) > 1e-6); s.T = T[s.i]; s.tree = shapely.STRtree(shapely.polygons(s.T[:, :, :2]))
    def at(s, p): return [float(np.linalg.solve(np.c_[s.T[i][:, :2], np.ones(3)], s.T[i][:, 2]) @ [*p[:2], 1]) for i in s.tree.query(Point(p[:2]), predicate='within')]
def gaps(T, walls, B, least=.006):
    """Edges where the ground beyond lies more than 6 mm (one sees the sky through it) higher or lower and no upright face closes the step: (triangle, a, b, height beyond at a, at b)."""
    f = Floor(T); up = np.delete(T, f.i, 0); tree = shapely.STRtree([shapely.MultiPoint(t[:, :2]).convex_hull for t in up]); out = region()[0]; ends = {}
    skip = unary_union([LineString(w[:, :2]) for w in walls.values()] + [Polygon(a).exterior for a in ARCHES] + [SAND.exterior]).buffer(.25).union(unary_union([*B.values(), Polygon(TRIANGLE)]).buffer(.3)); shapely.prepare(skip); r = []      # pink.py closes the first, houses stand on the second
    for i, t in enumerate(np.round(f.T, 2)):
        for j, k in ((0, 1), (1, 2), (2, 0)): ends.setdefault(tuple(sorted((tuple(t[j]), tuple(t[k])))), []).append(i)
    for (a, b), who in ends.items():
        a, b = np.array(a), np.array(b); l = np.hypot(*(b - a)[:2]); m = (a + b) / 2
        if len(who) > 1 or l < .05 or out.exterior.distance(Point(m)) < .3 or skip.contains(Point(m)): continue
        s = np.array([-(b - a)[1], (b - a)[0]]) / l; s = -s if s @ (f.T[who[0]].mean(0) - m)[:2] > 0 else s; near = lambda p: min(f.at(p[:2] + s * .02), key=lambda v: abs(v - p[2]), default=None); z = near(m)
        if z is None or abs(z - m[2]) < least: continue
        h = [v for i in tree.query(Point(m), predicate='dwithin', distance=.06) for v in up[i][:, 2]]
        if h and max(h) >= max(m[2], z) - .05 and min(h) <= min(m[2], z) + .05: continue
        u, v = near(a * .75 + b * .25), near(a * .25 + b * .75); u, v = z if u is None else u, z if v is None else v; r.append((f.i[who[0]], a, b, 1.5 * u - .5 * v, 1.5 * v - .5 * u))
    return r
def upright(T, K, k):
    """All flat faces look up, except the undersides of arches: faces that share corners and look both ways are shaded wrong."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); d = (n[:, 2] < -1e-7) & (K != k('stone')); T[d] = T[d][:, ::-1]; return T
def plinths(T, X, houses):
    """Simple houses that stay beside the new low streets: their walls end at the old, higher ground. A stone base from the new ground up to there."""
    new, old, r = Floor(T), Floor(X), []
    for g in houses:
        c = np.array(shapely.geometry.polygon.orient(g).exterior.segmentize(1.).coords)[:, :2]
        for a, b in zip(c, c[1:]):
            u = (b - a) / np.hypot(*(b - a)); w = np.array([u[1], -u[0]]); f = lambda p, F: F.at(p + w * .06)
            if not KNOT.buffer(1).contains(Point((a + b) / 2)): continue
            h = [(min(l), max(o)) for p in (a + u * .02, b - u * .02) for l, o in [(f(p, new), f(p, old) + old.at(p - w * .06))] if l and o]
            if len(h) < 2 or max(o - l for l, o in h) < .01 or max(o - l for l, o in h) > 3: continue
            (la, oa), (lb, ob) = h; a, b = a + w * .015, b + w * .015; q = [*a, la - .1], [*b, lb - .1], [*b, max(lb, ob) + .25], [*a, max(la, oa) + .25]; r += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return np.array(r, float).reshape(-1, 3, 3)
def split(T, K, zone, new=None):
    """Cut the flat triangles along a zone. new None: the zone's part goes away; else its part gets the kind new."""
    shapely.prepare(zone); P = shapely.polygons(T[:, :, :2]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flat = np.abs(n[:, 2]) > 1e-7; mid = shapely.contains_xy(zone, *T[:, :, :2].mean(1).T); inn = np.where(flat, shapely.contains(zone, P), mid); cut = flat & ~inn & shapely.intersects(zone, P)
    A, B = [T[~inn & ~cut]], [K[~inn & ~cut]]
    if new is not None: A.append(T[inn]); B.append(np.full(inn.sum(), new, K.dtype))
    for i in np.flatnonzero(cut):
        c = np.linalg.solve(np.c_[T[i, :, :2], np.ones(3)], T[i, :, 2])
        for g, k in ((P[i].difference(zone), K[i]), (P[i].intersection(zone), new)):
            if k is None: continue
            for p in getattr(g, 'geoms', [g]):
                if p.geom_type != 'Polygon' or p.area < 1e-5: continue
                for t in shapely.constrained_delaunay_triangles(p).geoms:
                    v = np.array(t.exterior.coords)[:3]
                    if t.area > 1e-6: A.append(np.c_[v[:, :2], np.c_[v[:, :2], np.ones(3)] @ c][None]); B.append(np.array([k], K.dtype))
    return np.concatenate(A), np.concatenate(B)
FRONT, ALONG, AWAY = np.array((-667.5, -692.2)), np.array((-.43383, .90100)), np.array((.90100, .43383))       # middle of the station's front, along it to the north, out to the square
def zigzag():
    """Dark zigzag bands of the station floor, measured in photo c336 laid flat (cache/paving-336-plan.jpg): bands every 3.35 m, the first 8.38 m from the wall, one wave 2.2 m long and 1.08 m deep, .48 m wide; thin lines beside them, none before the first; diamonds of 30 cm between."""
    R, FIRST, W, A = 3.35, 8.38, 1.1, .54; at = lambda u, v: FRONT + ALONG * u + AWAY * v; S = []; line = lambda v, w, s: LineString([at(j * W, v + s * A * (-1 if j % 2 else 1)) for j in range(-54, 55)]).buffer(w / 2, cap_style='flat', join_style='mitre')
    for k in range(12):
        s = -1 if k % 2 else 1; v = FIRST + k * R; S += [line(v, .48, s), line(v + .83, .14, s)] + ([line(v - .83, .14, s)] if k else [])
        S += [Polygon([at(j * W + x, v + R / 2 + y) for x, y in ((-.17, 0), (0, -.17), (.17, 0), (0, .17))]) for j in range(-54, 55) if (j % 2 == 0) == (s < 0)]
    return unary_union(S)
def cut(T, K, zone): I, O = split(T, K, box(-2000, -2000, 2000, 2000).difference(zone)), split(T, K, zone); return np.concatenate([I[0], O[0]]), np.concatenate([I[1], O[1]])      # new edges along the zone, nothing goes away
def square_floor():
    F = np.load(HERE.parent / 'comercio/cache/floor.npz'); end = np.cumsum(F['f']); assert end[-1] == len(F['i']); return F['v'].astype(float)[[(F['i'][a], F['i'][j], F['i'][j + 1]) for a, b in zip(end - F['f'], end) for j in range(a + 1, b - 1)]]
def meet_square(T, K):
    """Praça do Comércio's river road lies a kerb lower than our promenade: over the last 6 m ours slopes down to it, so no step runs across the road at x -91.5. Along the quay wall and the houses it stays as it was."""
    import tiles
    Q = square_floor()
    y = np.arange(-818.5, -804.4, .5); theirs, ours = tiles.heights(Q, np.c_[np.full(len(y), -90.9), y]), tiles.heights(T, np.c_[np.full(len(y), -91.6), y]); gap = theirs - ours; assert np.isfinite(gap).all() and np.abs(gap).max() < .3, gap
    for x in (-97.5, -95.5, -93.5): T, K = cut(T, K, box(x, -818.8, -91, -804))
    for a in (-817.3, -814, -811, -808, -805.5): T, K = cut(T, K, box(-97.5, a, -91, -804))
    T = T.copy(); c = T[:, :, :2].mean(1); q = shapely.contains_xy(box(-97.5, -818.8, -91, -804), *c.T); v = T[q]; u = np.clip((v[..., 0] + 97.5) / 6, 0, 1); side = np.clip((v[..., 1] + 818.8) / 1.5, 0, 1) * np.clip((-804 - v[..., 1]) / 1.5, 0, 1)
    T[q, :, 2] += np.interp(v[..., 1], y, gap) * u * u * (3 - 2 * u) * side; print('meets the square', q.sum(), 'triangles, gap was', gap.round(2).tolist()); return T, K
# parts/comercio/near.js knows our place by its floor height at (-78.7, -819.3), now -7.51: tell that session before it changes
def meet_kerb(T, K):
    """The same along the river road's kerb (y -818.8, x -97.5 to -66): our promenade falls to the square's kerb over its last 2 m, and to its floor over the last 6 m before x -66. Run after meet_square; `plan.py --kerb` does only this, on the ground that is there."""
    import tiles
    Q = square_floor(); x, y = np.arange(-91.4, -66.1, .5), np.arange(-823.4, -818.8, .5); at = lambda F, X, Y: tiles.heights(F, np.c_[np.broadcast_to(X, np.shape(X + Y)), np.broadcast_to(Y, np.shape(X + Y))])
    gap, end = at(Q, x, -818.78) - at(T, x, -818.83), at(Q, -65.9, y) - at(T, -66.05, y); assert np.abs(np.r_[gap, end]).max() < .3, (gap, end)       # NaN fails too
    for a in np.arange(-97.5, -66, 1.5): T, K = cut(T, K, box(a, -820.8, a + 1.5, -817.3))
    for a in (-820.8, -820.1, -819.4, -818.8, -818.1): T, K = cut(T, K, box(-97.5, a, -66, -817.3))
    for a in (-72, -70.5, -69, -67.5): T, K = cut(T, K, box(a, -823.9, -66, -818.8))
    for a in (-823.4, -822.4, -821.6): T, K = cut(T, K, box(-72, a, -66, -818.8))
    X, Y = T[..., 0], T[..., 1]; smooth = lambda v: (v := np.clip(v, 0, 1)) * v * (3 - 2 * v)
    kerb = np.interp(X, x, gap) * smooth((X + 97.5) / 6) * np.where(Y < -818.8, smooth((Y + 820.8) / 2), np.clip((-817.3 - Y) / 1.5, 0, 1)); w = smooth((X + 72) / 6)
    T = T.copy(); T[..., 2] += (kerb * (1 - w) + np.interp(Y, np.r_[-823.9, y, -817.3], np.r_[0, end, 0]) * w) * (X < -65.99); print('meets the kerb, gap was', gap.min().round(2), 'to', gap.max().round(2)); return T, K
def foot(T, K):
    """The scan smears the station's steps into the paving, which then stood over the top step. In front of the middle: the level 4 m out, falling a little more to the north (three risers in photo c15), blended out to the sides and at 6 m."""
    for v in np.arange(-1, 7.6, 1.2): T, K = cut(T, K, Polygon([FRONT + ALONG * u + AWAY * q for u, q in ((-13, v), (13, v), (13, v + 1.2), (-13, v + 1.2))]))
    for u in np.arange(-13, 13, 1.3): T, K = cut(T, K, Polygon([FRONT + ALONG * a + AWAY * q for a, q in ((u, -3), (u + 1.3, -3), (u + 1.3, 7.4), (u, 7.4))]))
    p = T[:, :, :2] - FRONT; u, v = p @ ALONG, p @ AWAY; w = np.clip((12.5 - np.abs(u)) / 3.5, 0, 1) * np.clip((6.6 - v) / 3, 0, 1) * np.clip((v + 3) / 1.5, 0, 1); want = np.minimum(T[:, :, 2], np.interp(u, [-9, 9], [-6.72, -6.62])); T = T.copy(); T[:, :, 2] += w * (want - T[:, :, 2]); return T, K
def sill(T, K, b):
    """The market's doors stand at one level (-7.15, market.py); the scan's ground rises beside them. Down to that level at the walls, back to the scan 5 m out."""
    for a in (.3, 1.5, 2.7, 3.9, 5.2): T, K = cut(T, K, b.buffer(a))
    d = shapely.distance(b, shapely.points(T[:, :, :2])); w = np.clip((5.2 - d) / 3.7, 0, 1); T = T.copy(); T[:, :, 2] += w * (np.minimum(T[:, :, 2], -7.13) - T[:, :, 2]); return T, K
def whole(g, zone): return unary_union([p for p in g.intersection(zone).geoms if p.area > 3.5 or p.distance(zone.boundary) > .02])      # without the cut-off ends at the border of the zone
def main():
    out, middles = region(); assert out.is_valid
    M = np.load(ROOT / 'far/cache/mesh.npz'); X, K = M['X'], M['K'].astype(np.int16); kinds = json.loads((ROOT / 'far/data/index.json').read_text())['kinds'] + ['black', 'slabs', 'road', 'pink', 'knots', 'sand', 'pit']; k = kinds.index
    b = out.bounds; q = (X[:, :, 0].max(1) > b[0]) & (X[:, :, 0].min(1) < b[2]) & (X[:, :, 1].max(1) > b[1]) & (X[:, :, 1].min(1) < b[3]); X, K = X[q].astype(np.float64), K[q]
    everywhere = shapely.box(b[0] - 99, b[1] - 99, b[2] + 99, b[3] + 99); T, K = trim(*split(X, K, everywhere.difference(out)), out)
    pool = [i for i in np.flatnonzero(K == k('pool'))]; g = unary_union(shapely.polygons(T[pool][:, :, :2])); assert g.intersection(RING).area > .9 * RING.area and g.difference(RING.buffer(.3)).area < 5; basin = RING; T, K = split(np.delete(T, pool, 0), np.delete(K, pool), RING)      # straight walls: the simple city's edge has teeth of 1.4 m            # the river session makes the water
    for z in (SLOPE, Polygon(DOCK), SAND): T, K = split(T, K, z)
    shore = SAND.intersection(out.union(box(-180, -861, -66, -840))); Ts, Ks = fresh(shore, k('sand'), beach(), 3.); T, K = np.concatenate([T, Ts]), np.concatenate([K, Ks])
    B = buildings(); T, K, walls = knot(T, K, k, B); rows = json.loads(f.read_text()) if (f := HERE / 'cache/rows.json').exists() else []      # houses.py builds these
    inside = unary_union([g for n_, g in B.items() if n_ in rows] + [Polygon(TRIANGLE), HALL, *[RAILS, NAVE] * OPEN] + [g for n_, g in B.items() if n_ != 'w708571908' and g.intersects(KNOT)]); T, K = split(T, K, inside)      # no ground under the houses: it showed through the shop windows, which stand about 20 cm deep in the wall. Exactly to the wall: a strip left inside has the height of the yard and floats in the openings
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = np.abs(n[:, 2]) <= 1e-6; gone = up & shapely.contains_xy(inside, *T[:, :, :2].mean(1).T); T, K = T[~gone], K[~gone]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); down = (n[:, 2] < -1e-6) & (K != k('stone')); T[down] = T[down][:, ::-1]
    c = T.mean(1); K[(K == k('square')) & (c[:, 1] < -738) & (c[:, 0] > -465)] = k('slabs'); K[(K == k('quay')) & (c[:, 0] > -680)] = k('slabs')
    small = unary_union([g for g in B.values() if g.area < 60 and g.centroid.y < -738 and g.centroid.x > -465]); K[(K == k('block')) & shapely.contains_xy(small, c[:, 0], c[:, 1])] = k('slabs')      # a pumping station under the promenade: nothing stands there
    line = np.array(PINK)
    for _ in range(3): line = np.concatenate([line[:1], np.stack([line[:-1] * .75 + line[1:] * .25, line[:-1] * .25 + line[1:] * .75], 1).reshape(-1, 2), line[-1:]])        # corners rounded
    street = LineString(line).buffer(2.6, cap_style='flat')
    lowest = T[:, :, 2].max(1) < -5.2; q = lowest & np.isin(K, [k('square'), k('pavement'), k('asphalt')]); T1, K1 = split(T[q], K[q], street, k('pink')); T1, K1 = split(T1, K1, street.buffer(.16).difference(street), k('stone')); T, K = np.concatenate([T[~q], T1]), np.concatenate([K[~q], K1])
    c = T.mean(1); q = ((K == k('square')) | (K == k('pavement')) & (np.hypot(c[:, 0] + 594.4, c[:, 1] + 656) < 7)) & shapely.contains_xy(DUKE, c[:, 0], c[:, 1]); isle = unary_union(shapely.polygons(T[q][:, :, :2])).buffer(.02).buffer(-.02); isle = Polygon(max(getattr(isle, 'geoms', [isle]), key=lambda g: g.area).exterior);      # the city's own patch under the pedestal is floor too, else the border bands run round it and show beside the slab
    assert 700 < isle.area < 1200, isle.area
    T1, K1 = split(T[q], K[q], isle.buffer(-1.7), k('knots')); T1, K1 = split(T1, K1, unary_union([isle.buffer(-a).difference(isle.buffer(-b)) for a, b in ((.55, .72), (.9, 1.07), (1.25, 1.7))]), k('black')); T, K = np.concatenate([T[~q], T1]), np.concatenate([K[~q], K1]); c = T.mean(1)
    T, K = foot(T, K); T, K = sill(T, K, B['w39729235'])
    T, K = meet_kerb(*meet_square(T, K))
    for f in ('comercio', 'chiado', 'carmo_streets'):               # over a neighbour's floor ours only fills the hole while they are not loaded: 2 cm lower
        q = shapely.make_valid(Polygon(json.loads((ROOT / f'parts/{f}/place.json').read_text())['outline'])); n = shapely.contains_xy(q.difference(Polygon(OUT)), *T[:, :, :2].mean(1).T); T[n, :, 2] -= .02; print('under', f, int(n.sum()), 'triangles')
    for up in (False, True):                                        # a stone face from the higher ground down to the lower; second round: what only the lower side sees
        face = [q for i, a, b, za, zb in gaps(T, walls, B) if up or za < a[2] or zb < b[2] for z in [(za, zb) if up else np.minimum((za, zb), (a[2], b[2]))] for q in ([a, [*a[:2], z[0]], [*b[:2], z[1]]], [a, [*b[:2], z[1]], b])]; print('gaps closed', len(face) // 2)
        T, K = np.concatenate([T, np.array([[np.array(p, float) for p in q] for q in face]).reshape(-1, 3, 3)]), np.concatenate([K, np.full(len(face), k('stone'), K.dtype)])
    r = plinths(T, X, [g for n_, g in B.items() if n_ != 'w708571908' and n_ not in rows and g.intersects(KNOT) and g.geom_type == 'Polygon']); print('house bases', len(r) // 2); T, K = np.concatenate([T, r]), np.concatenate([K, np.full(len(r), k('stone'), K.dtype)])
    c = T.mean(1)
    T = upright(T, K, k); plain = (T.copy(), K.copy()); trees = json.loads(f.read_text()).get('tipuana', []) if (f := HERE / 'data/places.json').exists() else []
    q = np.isin(K, [k('square'), k('pavement')]) & shapely.contains_xy(STATION_Z.buffer(3), c[:, 0], c[:, 1])
    here = unary_union(shapely.polygons(T[q][:, :, :2])).buffer(1.1).buffer(-1.1); here = next(g for g in getattr(here, 'geoms', [here]) if g.contains(Point(FRONT + AWAY * 12))).intersection(STATION_Z)      # not on the far side of the roads
    T2, K2 = split(T[q], K[q], whole(zigzag(), here), k('black'))
    for x, y, *_ in trees:                                           # trees stand in a frame of smooth slabs, 3 m, with an open pit of 1.7 m (same photo)
        for size, kind in ((1.5, 'stone'), (.85, 'pit')):
            if STATION_Z.contains(Point(x, y)): T2, K2 = split(T2, K2, Polygon([np.array((x, y)) + size * (a * ALONG + b * AWAY) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), k(kind))
    T, K = np.concatenate([T[~q], T2]), np.concatenate([K[~q], K2]); T = upright(T, K, k)
    from osm import load
    A = load(); lines = [np.array(p.coords) for w, g in A[-2].items() if A[-3].get(w, {}).get('railway') == 'tram' for h in [g.intersection(out)] for p in getattr(h, 'geoms', [h]) if p.length > 1]
    tops = np.flatnonzero(np.cross(plain[0][:, 1] - plain[0][:, 0], plain[0][:, 2] - plain[0][:, 0])[:, 2] > 1e-6); P = shapely.polygons(plain[0][tops][:, :, :2]); tree = shapely.STRtree(P)
    def top(xy, low=False):
        """Highest ground at each point."""
        pick = np.fmin if low else np.fmax; r = np.full(len(xy), np.nan); i, j = tree.query(shapely.points(xy), predicate='dwithin', distance=.06)
        for a_, t in zip(i, tops[j]):
            v = plain[0][t]
            if abs(np.cross(v[1] - v[0], v[2] - v[0])[2]) > 1e-5: r[a_] = pick(r[a_], np.linalg.solve(np.c_[v[:, :2], np.ones(3)], v[:, 2]) @ [*xy[a_], 1])
        return r
    rails = []
    for l in lines:
        g = LineString(l); s = np.linspace(0, g.length, max(2, round(g.length / 1.5) + 1)); p = np.array([g.interpolate(t).coords[0] for t in s]); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; m = np.c_[-t[:, 1], t[:, 0]]
        for o in (-.45, .45): r = p + m * o; z = top(r, True); ok = np.isfinite(z); ok.any() and rails.append(np.c_[r, z][ok])      # under the arch: the street, not the deck
    edge = lambda pts, step: np.array([LineString(pts).interpolate(t).coords[0] for t in np.arange(0, LineString(pts).length, step)])
    dock = edge(DOCK, 1.5); zd = top(np.array([p + (p - np.array(Polygon(DOCK).centroid.coords[0])) * .02 for p in dock])); sl = np.c_[np.arange(-430, -179.9, 2.), np.full(126, -822.55)]
    U = unary_union([p for p, q in zip(P, plain[1][tops]) if p.is_valid and q != k('sand')]).buffer(.01); coast = []; river = LineString([(-672,-822),(-465,-822),(-465,-847),(-66,-847)])
    for g in getattr(U, 'geoms', [U]):                             # natural edge of the ground towards the river: gets a quay wall
        for u, v in zip(g.exterior.coords, g.exterior.coords[1:]):
            m = Point((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
            if m.y < -790 and m.x > -672.5 and not out.exterior.distance(m) < .3 and not SLOPE.buffer(.3).contains(m) and not Polygon(DOCK).buffer(1).contains(m): coast.append((*u, *v))
    ring = np.array(shapely.segmentize(basin, 2.).exterior.coords)[::1 if basin.exterior.is_ccw else -1]; print('basin', ring.round(1).tolist()); coast += [(*u, *v) for u, v in zip(ring[1:], ring[:-1])]
    coast = np.array(coast); cz = np.c_[top(coast[:, :2]), top(coast[:, 2:])]; print('rails', len(rails), 'coast', len(coast), 'without height', np.isnan(cz).sum(), 'dock', np.isnan(zd).sum())
    t = plain[0][plain[1] == k('sand')]; deep = unary_union(shapely.polygons(t[t[:, :, 2].min(1) < -10.15][:, :, :2])).buffer(.02).simplify(.2); shore = []       # where the sand goes under the water: walk.py puts a wall there (Blender has no shapely)
    for g in getattr(deep, 'geoms', [deep]):
        e = np.array(g.exterior.coords)[::-1 if g.exterior.is_ccw else 1]; shore += [(*a, *b) for a, b in zip(e, e[1:]) if SAND.exterior.distance(box(*np.minimum(a, b), *np.maximum(a, b)).centroid) > .3 and max(a[1], b[1]) > -845 and (a[0] + b[0]) / 2 < -66.2]
    (HERE / 'cache').mkdir(exist_ok=True); np.savez_compressed(HERE / 'cache/ground.npz', T=T, K=K, T0=plain[0], K0=plain[1], kinds=np.array(kinds), dock=np.c_[dock, zd], slope=np.c_[sl, top(sl + [0, .1])], coast=coast, cz=cz, shore=np.array(shore), rails=np.concatenate(rails), **walls, cuts=np.cumsum([len(r) for r in rails]))
    assert (K == k('pink')).sum() > 50 and (K == k('knots')).sum() > 50
    print('ground', len(plain[0]), 'with patterns', len(T), {kinds[i]: int((K == i).sum()) for i in np.unique(K)}, 'area', round(out.area))
    outline(out, middles, rows)
def notched(out, middles, rows):
    """(points of the outline with its notches, houses kept). Run it alone (--outline) whenever far/tiles/*.house were built again: the houses' middles move, and a notch that misses its house makes it vanish."""
    keep = {n_: q for n_, q in middles.items() if n_ not in OURS and n_ not in rows}; line = out; kept = []                 # a simple house that stays: a notch of 30 cm at its middle, joined to the edge by a slit of 4 mm, for the page takes only one line per outline
    for n_, q in keep.items():
        for p in q:
            if out.contains(Point(p)): kept.append(n_); h = Point(p).buffer(.15, cap_style='square'); line = line.difference(h); a, c = nearest_points(line.exterior, h); line = line.difference(LineString([a, c]).buffer(.002, cap_style='square'))
    region_ = max(getattr(line, 'geoms', [line]), key=lambda g: g.area); assert not list(region_.interiors), len(region_.interiors)
    for t in (.02, .01, 0):                               # as few points as the slits allow
        line = [[round(x, 3), round(y, 3)] for x, y in region_.exterior.simplify(t).coords[:-1]]
        if Polygon(line).is_valid and all(Polygon(line).contains(Point(p)) == (out.contains(Point(p)) and n_ not in keep) for n_, q in middles.items() for p in q): break
    else: raise ValueError('outline crosses itself')
    return line, sorted(set(kept))
def outline(out, middles, rows):
    line, kept = notched(out, middles, rows)
    (HERE / 'place.json').write_text(json.dumps(dict(name='Cais do Sodré', add='addCaisDoSodre', outline=line, hide=HIDE, noCars=[], files=[f'ground/{n}' for n in ('square', 'kerb', 'asphalt', 'paint', 'rail')] + ['trees_lamps/cais_things', 'trees_lamps/cais_bikes'] + [f'cais_do_sodre/{n}' for n in ('far', 'floor', 'trees_far', 'part', 'trees_near', 'small')]), ensure_ascii=False)); print('outline', len(line), 'points, kept houses', kept); hidden()
def filled():
    """the outline without its notches"""
    o = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); g = o.buffer(.01, join_style='mitre').buffer(-.01, join_style='mitre'); g = Polygon(max(getattr(g, 'geoms', [g]), key=lambda q: q.area).exterior); assert g.area - o.area < 9; return g
def notches():
    """Only new notches: the edge stays the one the built ground has."""
    import tiles
    g = filled()
    outline(g, tiles.read(g.buffer(90).bounds)[2], json.loads((HERE / 'cache/rows.json').read_text()))
def meet_sand(T, K):
    """Our beach lay 12 cm over Praça do Comércio's beside its quay wall (x -66, y -824.4 to -827.5): down to it over the last 3 m. `plan.py --sand` does only this, on the ground that is there."""
    import tiles
    k = [str(n) for n in np.load(HERE / 'cache/ground.npz')['kinds']].index('sand'); Q, y = square_floor(), np.arange(-828.4, -824.39, .5); at = lambda F, x: tiles.heights(F, np.c_[np.full(len(y), x), y]); gap = at(Q, -65.94) - at(T, -66.05); assert np.abs(gap).max() < .2, gap       # NaN fails too
    for a in (-69, -68, -67): T, K = cut(T, K, box(a, -829, a + 1, -823.2))
    for a in (-829, -828, -827, -826, -825, -824.4): T, K = cut(T, K, box(-69, a, -66, -823.2))
    X, Y = T[..., 0], T[..., 1]; w = np.clip((X + 69) / 3, 0, 1); w = w * w * (3 - 2 * w); T = T.copy()
    T[..., 2] += np.interp(Y, np.r_[-829, y, -823.8, -823.2], np.r_[0, gap, gap[-1], 0]) * w * (X < -65.99) * (K == k)[:, None]; print('sand meets the square, gap was', gap.round(2).tolist()); return T, K
def rooms():
    """What parts/cais_platforms (tracks, concourse, entrance hall) and parts/cais_ferry lay themselves -> (their outlines, those with their extra floors)."""
    J = [json.loads((HERE.parent / f / 'place.json').read_text()) for f in ('cais_platforms', 'cais_ferry')]; v = [Polygon(q).buffer(0) for j in J for q in j['floors']]; o = unary_union([Polygon(j['outline']).buffer(0) for j in J])
    lap = Polygon(J[1]['floors'][0]).exterior.buffer(.07).intersection(box(-762.5, -754, -757.5, -751)); v = [q.difference(lap) for q in v]; o = o.difference(lap)      # in the terminal's door their floor begins 5 cm behind their own outline: ours reaches 7 cm in, or nobody gets over the strip without ground
    return o.difference(unary_union(v).buffer(.07, join_style='mitre')), unary_union([o, RAILS, NAVE, *v])
def meet_rooms(T, K):
    """Our ground away under the platforms, the concourse and the river terminal; before the terminal's doors down to its floor (13 cm) over the last 3 m. `plan.py --rooms` does only this, on the ground that is there, and takes both out of the outline. Needs OPEN = True and the open station.py."""
    from glbfloor import floor_of
    N = [str(n) for n in np.load(HERE / 'cache/ground.npz')['kinds']]; T, K = split(T, K, rooms()[1]); c = T.mean(1); K = np.where(np.isin(K, [N.index('quay'), N.index('block')]) & shapely.contains_xy(box(-768, -754.5, -738, -725), c[:, 0], c[:, 1]), N.index('square'), K).astype(K.dtype)      # before the terminal: small cream stones (photos 27, 141, 197), not the quay's grey ones
    F, e = Floor(floor_of(HERE.parent / 'cais_ferry/floor.glb')), Polygon(json.loads((HERE.parent / 'cais_ferry/place.json').read_text())['floors'][0])
    side = e.exterior; S = []; ours = Floor(T)
    for d in np.arange(0, side.length, .25):
        a, u = (np.array(side.interpolate(d + v).coords[0]) for v in (0, .05)); u = (u - a) / np.hypot(*(u - a)); w = np.array([-u[1], u[0]]); w = w if e.contains(Point(a + w * .05)) else -w
        i, c = F.at(a + w * .08), ours.at(a - w * .08)
        if len(i) and len(c): S.append((*a, min((q - p for q in i for p in c), key=abs)))
    S = np.array(S); assert len(S) > 20 and np.abs(S[:, 2]).max() < .3, S; zone = shapely.union_all(shapely.points(S[:, :2])).buffer(3).simplify(.05)
    for r in (.75, 1.5, 2.25): T, K = cut(T, K, zone.buffer(-r).simplify(.05))
    x0, y0, x1, y1 = zone.bounds
    for t in np.arange(0, x1 - x0, 2.): T, K = cut(T, K, zone.intersection(box(x0 + t, y0, x0 + t + 2, y1)))
    q = np.flatnonzero(shapely.intersects(zone, shapely.points(T[..., :2])).any(1)); D = np.hypot(T[q][:, :, None, 0] - S[:, 0], T[q][:, :, None, 1] - S[:, 1]); w = np.clip(1 - D.min(2) / 3, 0, 1); T = T.copy(); T[q, :, 2] += S[D.argmin(2), 2] * w * w * (3 - 2 * w)
    print('rooms: ground cut out, terminal door', len(S), 'points, gap', S[:, 2].min().round(2), 'to', S[:, 2].max().round(2)); return T, K
def meet_table(T, K):
    """Before the terminal the old island's kerb, a ridge of 12 cm, goes: between the two pavements the road runs on evenly, it is one raised table of stone there (photo 24)."""
    N = [str(n) for n in np.load(HERE / 'cache/ground.npz')['kinds']]; a = N.index('asphalt'); area = Polygon([(-756, -718.9), (-748, -721.8), (-741, -724.4), (-733, -727.8), (-731.5, -728.6), (-735.4, -738.3), (-741, -737.2), (-748, -735.5), (-756, -732.6)])
    for t in np.arange(-756, -731, 4.): T, K = cut(T, K, area.intersection(box(t, -740, t + 4, -717)))
    T = T.astype(float); inside = shapely.contains_xy(area.buffer(.01), T[..., 0], T[..., 1]); f = lambda P: np.stack([np.ones(P.shape[:-1]), *(u := (P[..., 0] + 744) / 12, w := (P[..., 1] + 728) / 8), u * u, u * w, w * w], -1)
    q = T[(K == a) & inside.all(1)].reshape(-1, 3).astype(float); c = np.linalg.lstsq(f(q), q[:, 2], rcond=None)[0]; assert len(q) > 20 and np.abs(f(q) @ c - q[:, 2]).max() < .06, np.abs(f(q) @ c - q[:, 2]).max()
    even = f(T) @ c; high = inside & (T[..., 2] > even + .035); print('table: points brought down', int(high.sum()), 'by up to', (T[..., 2] - even)[high].max().round(3) if high.any() else 0); T = T.copy(); T[..., 2] = np.where(high, even, T[..., 2]); K = np.where(high.any(1) & inside.all(1), a, K).astype(K.dtype)
    ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-6; return T[ok], K[ok]      # the kerb's upright faces have no height left
def give_rooms():
    import tiles
    kerb(meet_rooms); kerb(meet_table); g = filled().difference(rooms()[0].buffer(.001, join_style='mitre')); g = Polygon(max(getattr(g, 'geoms', [g]), key=lambda q: q.area).exterior); outline(g, tiles.read(g.buffer(90).bounds)[2], json.loads((HERE / 'cache/rows.json').read_text())); print('outline', round(g.area), 'm2, over the two neighbours', round(g.intersection(rooms()[0]).area, 2))
def meet_city(T, K, least=.15, wide=3.):
    """Where our edge lies open (no house on it) and the simple city now stands more than `least` higher or lower: ours runs to its height over the last `wide` metres. `plan.py --city` does only this, on the ground that is there: for tiles built again after ours."""
    import tiles
    o = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); square = Polygon(json.loads((HERE.parent / 'comercio/place.json').read_text())['outline']).buffer(.2)
    ours, city, e, houses, S = Floor(T), Floor(tiles.read(o.buffer(60).bounds)[0]), o.exterior, unary_union(list(buildings().values())), []
    for d in np.arange(0, e.length, .5):
        a, u = (np.array(e.interpolate(d + v).coords[0]) for v in (0, .05)); u = (u - a) / max(np.hypot(*(u - a)), 1e-9); w = np.array([-u[1], u[0]]); w = w if o.contains(Point(a + w * .04)) else -w
        i, c = [float(z) for z in ours.at(a + w * .04)], [float(z) for z in city.at(a - w * .04)]
        if i and c and not square.contains(Point(a)) and not any(houses.contains(Point(a + w * q)) for q in (-.3, .3)): S.append((d, *a, min((q - p for p in i for q in c), key=abs)))
    S = np.array(S); bad = S[np.abs(S[:, 3]) > least]
    if not len(bad): print('meets the city: nothing to do'); return T, K
    along = np.abs(S[:, None, 0] - bad[None, :, 0]).min(1); q = along < 4; S, along = S[q], along[q]; gap = S[:, 3] * np.clip((4 - along) / 3, 0, 1); zone = shapely.union_all(shapely.points(S[:, 1:3])).buffer(wide).simplify(.05)
    T, K = cut(T, K, zone.buffer(-wide / 2).simplify(.1))
    for g in getattr(zone, 'geoms', [zone]):
        x0, y0, x1, y1 = g.bounds
        for t in np.arange(0, max(x1 - x0, y1 - y0), 3.): T, K = cut(T, K, g.intersection(box(x0 + t, y0, x0 + t + 3, y1) if x1 - x0 > y1 - y0 else box(x0, y0 + t, x1, y0 + t + 3)))
    q = np.flatnonzero(shapely.intersects(zone, shapely.points(T[..., :2])).any(1)); D = np.hypot(T[q][:, :, None, 0] - S[:, 1], T[q][:, :, None, 1] - S[:, 2]); w = np.clip(1 - D.min(2) / wide, 0, 1)
    T = T.copy(); T[q, :, 2] += gap[D.argmin(2)] * w * w * (3 - 2 * w); print('meets the city:', len(bad), 'open points were over', least, '| triangles', len(q), '| gap', bad[:, 3].min().round(2), 'to', bad[:, 3].max().round(2)); return T, K
def kerb(meet=meet_kerb):      # the ground of the last run stays, the simple city may have changed since
    f = HERE / 'cache/ground.npz'; G = dict(np.load(f)); k = [str(n) for n in G['kinds']].index
    for t, i in ('T', 'K'), ('T0', 'K0'): G[t], G[i] = meet(G[t], G[i]); G[t] = upright(G[t], G[i], k)      # cut() turns faces over
    np.savez_compressed(f, **G)
def exits():
    """The two side ways out of the concourse (parts/cais_platforms/pf_exits.py has their floors): our ground goes there, and the heights along both thresholds are written down for it. May run twice."""
    import tiles
    f = HERE / 'cache/ground.npz'; G = dict(np.load(f)); at = lambda p, q, l: np.array(p) + (np.array(q) - p) * (l / math.dist(p, q)); S = dict(north=[(-34.04, 4.44), (-24.22, 3.89)], south=[(-33.9, -42.945), (-20.2, -42.99)]); inner = dict(north=-5.75, south=-26.05); out = {}
    for n, (a, b) in S.items():
        a, b = at(a, b, -.12), at(b, a, -.12); z = shapely.Polygon([W(*q) for q in (a, b, (b[0], inner[n]), (a[0], inner[n]))]); u = np.linspace(0, 1, 15); d = .03 if n == 'north' else -.03; L = a + np.outer(u, b - a); h = tiles.heights(G['T'].astype(float), np.array([W(s, t + d) for s, t in L])); assert np.isfinite(h).all(), (n, h)
        out[n] = [[round(float(q), 4) for q in (*l, k)] for l, k in zip(L, h)]
        for t, i in ('T', 'K'), ('T0', 'K0'): G[t], G[i] = split(G[t], G[i], z)
        print(n, 'threshold', h.min().round(3), h.max().round(3))
    k = [str(n) for n in G['kinds']].index
    for t, i in ('T', 'K'), ('T0', 'K0'): G[t] = upright(G[t], G[i], k)
    np.savez_compressed(f, **G); (HERE.parent / 'cais_platforms/data/exits.json').write_text(json.dumps(out))
if __name__ == '__main__': hidden() if '--hide' in sys.argv else exits() if '--exits' in sys.argv else notches() if '--outline' in sys.argv else kerb() if '--kerb' in sys.argv else kerb(meet_city) if '--city' in sys.argv else kerb(meet_sand) if '--sand' in sys.argv else give_rooms() if '--rooms' in sys.argv else main()
