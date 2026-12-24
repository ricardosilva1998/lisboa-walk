# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground of the place: outlines painted over each other, each with its own height field, cut into triangles -> cache/ground.npz (V, F, M, UV, T) and cache/walls.json.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/martim_moniz/ground.py [picture]
Street layout: the simple city's (far/cache/mesh.npz). Heights: the laser (study.py), smoothed inside each kind of ground only, so walls stay sharp; the last 6 m before the
outline run over to the simple city's own height, so that there is no step."""
import json, math, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import Polygon, LineString, Point, MultiPolygon, box as sbox
from shapely.ops import unary_union as union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import study, place
from place import world, local, floor, STEPS1, STEPS2
P = json.loads((HERE / 'place.json').read_text()); OUT = Polygon(P.get('ground', P['outline'])); OSM = json.loads((HERE / 'data/osm.json').read_text()); WAY = {w['id']: w for w in OSM['ways']}
poly = lambda i: Polygon(WAY[i]['p']).buffer(0)
rect = lambda s0, s1, v0, v1: Polygon(world([s0, s1, s1, s0], [v0, v0, v1, v1]))
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1e-3] if not g.is_empty else []
def only(g): return MultiPolygon(polys(g))

# ---------- the simple city's own ground: layout and, along the border, height
m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'].astype(float), m['K']; KINDS = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']
c = X[:, :, :2].mean(1); b = OUT.buffer(12).bounds; q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); X, K = X[q], K[q]
n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); q = n[:, 2] > 1e-4; X, K = X[q], K[q]
kind = {k: only(union([p.buffer(.004, join_style='mitre') for p in shapely.polygons(X[K == i][:, :, :2])]).buffer(-.004, join_style='mitre').intersection(OUT)) for i, k in enumerate(KINDS) if (K == i).any()}
tree = shapely.STRtree(shapely.polygons(X[:, :, :2]))
def city(x, y):
    """Height of the simple city's ground."""
    z = np.full(len(x), np.nan); i, j = tree.query(shapely.points(x, y), 'dwithin', .02); a, b, d = X[j, 0], X[j, 1], X[j, 2]; D = (b[:, 0]-a[:, 0])*(d[:, 1]-a[:, 1]) - (b[:, 1]-a[:, 1])*(d[:, 0]-a[:, 0])
    u = ((x[i]-a[:, 0])*(d[:, 1]-a[:, 1]) - (y[i]-a[:, 1])*(d[:, 0]-a[:, 0]))/D; w = ((b[:, 0]-a[:, 0])*(y[i]-a[:, 1]) - (b[:, 1]-a[:, 1])*(x[i]-a[:, 0]))/D
    ok = (u > -.02) & (w > -.02) & (u + w < 1.02); z[i[ok]] = (a[:, 2]*(1-u-w) + b[:, 2]*u + d[:, 2]*w)[ok]; return z

# ---------- height fields
SCAN = study.scan('ground').astype(float); gx, gy = np.meshgrid(np.arange(study.X0, study.X1 + .1, study.STEP), np.arange(study.Y0, study.Y1 + .1, study.STEP))
EDGE = OUT.exterior; shapely.prepare(OUT)
PITS = union([rect(-9, 16, -32.6, -29.1), rect(66.8, 105.3, 41.5, 45.1)]).buffer(1.)
class Field:
    """Laser heights inside one outline, smoothed over about r metres and carried on beyond its edge."""
    def __init__(s, area, r, blend=True):
        area = area.difference(PITS) if blend else area      # the car ramps must not pull the pavement down
        inside = shapely.contains_xy(area.buffer(-.35), gx, gy); inside = inside if inside.any() else shapely.contains_xy(area.buffer(.4), gx, gy)
        med = nd.median_filter(SCAN, 5); w = (inside & (abs(SCAN - med) < .35)).astype(float); z = np.zeros_like(SCAN); have = np.zeros(z.shape, bool)
        for k in (r, 2*r, 5*r, 14*r, 60.):
            g = nd.gaussian_filter(w, k / study.STEP, truncate=3); v = nd.gaussian_filter(w * SCAN, k / study.STEP, truncate=3); new = ~have & (g > (.12 if k == r else .02)); z[new] = v[new] / g[new]; have |= new
        s.z, s.blend = z, blend
    def __call__(s, x, y):
        z = study.at(s.z, x, y)
        if s.blend:
            d = shapely.distance(EDGE, shapely.points(x, y)); near = d < 6
            if near.any(): f = city(x[near], y[near]); f = np.where(np.isnan(f), z[near], f); t = np.clip(d[near] / 6, 0, 1); t = t*t*(3 - 2*t); z[near] = f + (z[near] - f) * t
        return z
flat = lambda h: lambda x, y: np.full(len(x), float(h))
def paved(x, y): return floor(local(np.stack([x, y], -1))[:, 0])

# ---------- what lies where, later ones on top
LAWN = [w['id'] for w in OSM['ways'] if 440540200 <= w['id'] <= 440540216]; lawns = union([poly(i) for i in LAWN]); ISLAND = lawns.convex_hull.union(rect(-9, 125, -25.6, 31.4))
star, pool, jets = poly(663315959), poly(663315958), poly(663315957); hut = [i for i in WAY if i in (1241462343, 1241462344, 1241462345)]
RAMPS = {'south': rect(-9, 16, -32.6, -29.1), 'north': rect(66.8, 105.3, 41.5, 45.1)}
road2 = union([kind[k] for k in ('asphalt', 'tram') if k in kind]); hard = union([kind[k] for k in ('asphalt', 'tram', 'sett', 'tram_up', 'rail') if k in kind])
rails = [LineString(w['p']) for w in OSM['ways'] if w['tags'].get('railway') == 'tram']
plaza = Polygon([(318, 52), (331, 56), (336.4, 61.6), (345.2, 54.4), (348, 58), (347.8, 62), (353.8, 62.4), (361.8, 72.9), (376, 66), (392, 88), (440, 150), (462, 186), (440, 208), (425, 205), (385, 160), (350, 118), (330, 78)]).difference(hard)       # between the ring road and Rua da Mouraria, round the chapel
stairs = {}
for w in OSM['ways']:
    if w['tags'].get('highway') == 'steps' and w['tags'].get('conveying') is None and 'steps' in kind:
        for g in polys(kind['steps'].intersection(LineString(w['p']).buffer(5, cap_style='flat'))):
            if g.area > 25: stairs[w['id']] = (LineString(w['p']), g)
# lanes the map draws as a line only: 3 m of paving, not through houses
houses_ = union([Polygon(w['p']).buffer(0) for w in OSM['ways'] if 'building' in w['tags'] and w['closed'] and len(w['p']) > 3 and w['tags']['building'] not in ('roof', 'kiosk')])
thin = union([LineString(w['p']).buffer(1.5) for w in OSM['ways'] if len(w['p']) > 1 and w['tags'].get('highway') in ('footway', 'path', 'pedestrian', 'steps', 'living_street') and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags'] and w['tags'].get('indoor') != 'yes' and w['tags'].get('level', '0') == '0' and w['tags'].get('conveying') is None])
thin = only(thin.difference(houses_).difference(union([g for k, g in kind.items() if k != 'block']).buffer(.01)).difference(plaza)); print('lanes only drawn as lines:', round(thin.intersection(OUT).area), 'm2')
walk = only(union([kind[k] for k in ('pavement', 'square', 'path', 'lane', 'pool', 'rail') if k in kind] + [plaza, thin]).difference(hard).difference(ISLAND).intersection(OUT))
R, W, Y = Field(hard, 1.6), Field(union([walk, kind['steps']]), .9), Field(union([kind['block'], kind.get('green', Point(0, 0))]).difference(plaza), 1.2)
# right of Salao Lisboa the laser smears the wall below Beco do Cascalho into a slope: level pavement up to the wall, the lane 2.7 m higher behind it, the stairs between wall and Salao (15)
flight97 = stairs.pop(97498843); SO, SU, SR = np.array([353.67, 65.55]), np.array([-.555, -.832]), np.array([.832, -.555]); sq = lambda a0, a1, l0, l1: Polygon([SO + SU*a + SR*l for a, l in ((a0, l0), (a1, l0), (a1, l1), (a0, l1))]); RUN = 4.74      # first flight: foot, up, to its right
UP1 = sq(0, RUN, -2.56, 1.76).difference(houses_); UP2 = only(flight97[1].difference(UP1)); FOOT = LineString([SO, SO + SU*RUN]); climb = lambda x, y: 4.0 + 2.65*np.clip(((x - SO[0])*SU[0] + (y - SO[1])*SU[1])/RUN, 0, 1)
HIGH = union([Polygon([(340.3, 58.2), (343.8, 62.45), (349.4, 63.7), (348.9, 63.03), (350.9, 61.7), (352.3, 60.7), (349.4, 57.3), (348, 50), (338, 50)]), UP2]).difference(UP1); SMEAR = Polygon([(337.2, 60.8), (340, 65.6), (347, 66.9), (356, 67.2), (356, 65), (353, 60), (347.6, 59.6), (343.2, 56.2), (341, 54)])
W_, streets_ = W, union([walk, kind['steps']]); WLOW, WHIGH = Field(streets_.difference(union([SMEAR, HIGH, UP1])), .9), Field(streets_.difference(SMEAR).difference(sbox(325, 60.5, 360, 90)), .9); FLAT = SMEAR.difference(HIGH)
def W(x, y):
    p = shapely.points(x, y); inn = lambda g: shapely.intersects(g, p); return np.where(inn(UP1.buffer(.02)), climb(x, y), np.where(inn(HIGH.buffer(.02)), WHIGH(x, y), np.where(inn(FLAT), WLOW(x, y), W_(x, y))))
near_road = lambda x, y: shapely.distance(shapely.points(x, y), hard)
def pave(x, y):
    """Pavement: 7 to 16 cm above the road beside it."""
    z, r = W(x, y), R(x, y); d = near_road(x, y); t = np.clip(1 - d / 2.2, 0, 1); inner = np.clip(shapely.distance(EDGE, shapely.points(x, y)) / 6, 0, 1); return z + (r + np.clip(z - r, .07, .15) - z) * t * inner
def green(x, y):
    """Lawns and the paths through them: laser, level with the floor where they touch it."""
    p = np.stack([x, y], -1); z = G(x, y); s, v = local(p).T; d = shapely.distance(shapely.points(x, y), FLOOR); t = np.clip(d / 2.5, 0, 1); return paved(x, y) + (z - paved(x, y)) * t*t*(3 - 2*t)
def cross(x, y):
    p = np.stack([x, y], -1); z = C(x, y); d = shapely.distance(shapely.points(x, y), FLOOR); t = np.clip(d / 1.5, 0, 1); return paved(x, y) + (z - paved(x, y)) * t
VIEW = 'view' in sys.argv; LIGHT = VIEW or 'light' in sys.argv      # view.npz: the floor as seen from afar, coarser. floor.glb: carries the walking and is all you see from afar; stairs are ramps through the middle of the steps, no kerbs
LAYER = []      # (material, outline, height, name)
def lay(mat, area, h, name=''): area = only(area.intersection(OUT)); area.is_empty or LAYER.append((mat, area, h, name))
lay('yard', OUT, Y, 'yard'); lay('grass', kind.get('green', Point(0, 0)).difference(ISLAND.buffer(2)), Y, 'hill grass')
lay('calcada', walk, pave, 'pavement'); lay('asphalt', union([kind[k] for k in ('asphalt', 'tram') if k in kind]), R, 'road'); lay('sett', union([kind[k] for k in ('sett', 'tram_up') if k in kind]), R, 'sett road')
lay('sett', only(kind['lane'].difference(ISLAND)), pave, 'lane')
# the bank behind Salao Lisboa: a garden between old walls and, 8 m higher, the terrace of the next houses; the wall between them stands where map and laser have it (way 98307941; photo 15)
GARDEN = Polygon([(368.2, 54), (372.5, 48.4), (373.6, 45.8), (378.8, 42.4), (384.9, 58), (374.4, 64.9)]).difference(houses_); TERRACE = Polygon([(384.9, 58), (378.8, 42.4), (382.5, 38.5), (385.6, 37.6), (391, 36), (391, 54.3), (389, 55.5)]).difference(houses_)
for a in (GARDEN, TERRACE): lay('hill', a, Field(a.buffer(-1.3), 1.4), 'hill grass')
kerb = hard.buffer(.24, join_style='mitre').difference(hard).intersection(union([walk, plaza])); lay('kerb', only(kerb), pave, 'kerb')
# rails: two of 6 cm with the groove inside, 90 cm apart
for sgn in (-1, 1):
    for d, wd, mat in ((.45, .06, 'rail'), (.40, .04, 'groove')):
        lay(mat, union([l.offset_curve(sgn * d).buffer(wd / 2, cap_style='flat') for l in rails]).intersection(hard), R, 'tracks')
# street stairs: treads level, risers about 16 cm, a stone edge on each
RAILS, STEPS = [], []
def flight(line, area, name):
    L = line.length; t = np.linspace(0, L, max(8, int(L / .25))); xy = np.array([line.interpolate(a).coords[0] for a in t]); z = nd.gaussian_filter1d(W(*xy.T), 5, mode='nearest')
    if z[0] > z[-1]: xy, z = xy[::-1], z[::-1]
    g = np.gradient(z, t); go = np.flatnonzero(g > .13); a, b = (go[0], go[-1] + 1) if len(go) > 3 else (0, len(z)); xy, z = xy[a:b], np.maximum.accumulate(z[a:b]); t = t[a:b] - t[a]; L = t[-1]
    lo, hi = W(*xy[[0, -1]].T); z = np.maximum.accumulate(z + (lo - z[0])*np.clip(1 - t/2.5, 0, 1) + (hi - z[-1])*np.clip(1 - (L - t)/2.5, 0, 1))      # smoothing must not end it below the street
    rise = z[-1] - z[0]; n = max(1, round(rise / .16)); h = rise / n; cut = np.array([np.interp(z[0] + h * (k + .5), z, t) for k in range(n)])
    if area.area/L > 5.5 and n > 20:      # the broad stairs between the white blocks: flights of about 13 steps, a landing of 1.6 m after each, a steel rail up the middle (184, 239)
        m = round(n/13)
        for q in np.array_split(np.arange(n), m)[:-1]: a0 = cut[q[0]]; a1 = cut[q[-1] + 1]; cut[q] = a0 + (cut[q] - a0)*(a1 - a0 - 1.6)/(a1 - a0)
        way = lambda s: [float(np.interp(s, t, c)) for c in xy.T]; s = np.arange(cut[0], cut[-1], 1.9); RAILS.append([[*map(lambda v: round(v, 2), way(v)), round(float(z[0] + h*np.searchsorted(cut, v)), 2)] for v in s])
    cut = list(cut)
    if rise < .5: return
    d = np.stack([nd.gaussian_filter1d(np.gradient(c, t), 6, mode='nearest') for c in xy.T], -1); d /= np.linalg.norm(d, axis=1)[:, None]      # the steps turn with the stair
    def across(a): q = np.clip(a, 0, L); u = np.array([np.interp(q, t, d[:, c]) for c in (0, 1)]); u /= np.linalg.norm(u); o = np.array([np.interp(q, t, xy[:, c]) for c in (0, 1)]) + u*(a - q); return o - np.array([-u[1], u[0]])*4.5, o + np.array([-u[1], u[0]])*4.5
    across_dir = lambda a: np.array([np.interp(np.clip(a, 0, L), t, d[:, c]) for c in (0, 1)])
    bar = lambda a, b: shapely.MultiPoint([*across(a), *across(b)]).convex_hull.intersection(area)
    if LIGHT:
        way = LineString(xy); P_ = [(cut[0], z[0] + h*.5)]      # through the middle of every riser, level on the landings, so the feet stay on the steps you see
        for k in range(1, n):
            a, b = cut[k-1], cut[k]
            if b - a > .7: P_ += [(a + .15, z[0] + h*k), (b - .15, z[0] + h*k)]
            P_.append((b, z[0] + h*(k + .5)))
        P_ = np.array(P_); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]; s = s*L/s[-1]; at_ = lambda x, y: np.interp(shapely.line_locate_point(way, shapely.points(x, y))*L/way.length, *P_.T); stop = [cut[0]]
        for k in range(1, len(P_)):
            if k == len(P_) - 1 or P_[k, 0] - stop[-1] > 1.8 or P_[k, 1] == P_[k-1, 1] or k + 1 < len(P_) and P_[k+1, 1] == P_[k, 1]: stop.append(P_[k, 0])
        lay('calcada', bar(-9., cut[0]), pave, name); lay('calcada', bar(cut[-1], L + 9.), pave, name)
        for a, b in zip(stop, stop[1:]): lay('calcada', bar(a, b), at_, name)
        return
    ends = [-9.] + cut + [L + 9.]
    for k in range(n + 1):
        a, b = ends[k], ends[k + 1]
        if b - a < .05: continue
        top = z[0] + h * k; lay('calcada', bar(a, b), flat(top) if 0 < k < n else pave, name)
        if k:      # dark joint at the foot of every riser, drawn by water.py
            for s in getattr(LineString(across(a)).intersection(area), 'geoms', [LineString(across(a)).intersection(area)]): s.length > .3 and s.geom_type == 'LineString' and STEPS.append([*np.round([*s.coords[0], *s.coords[-1]], 3).tolist(), round(float(top - h), 3), *np.round(-across_dir(a)*.012, 4).tolist()])
        if k: lay('tread', bar(a, min(a + .32, b)), flat(top) if k < n else pave, name)
for i, (l, g) in stairs.items(): flight(l, g, f'stair {i}')
flight(FOOT, UP1, 'stair 97498843'); flight(LineString(flight97[0].coords[1:]), UP2, 'stair 97498843')
# low stone walls across the lawns beside those stairs
for i in (242482417, 242482903, 242482904, 242482905):
    if i not in stairs or VIEW: continue
    l = stairs[i][0]
    for f in (.36, .68):
        o, e = (np.array(l.interpolate(q, normalized=True).coords[0]) for q in (f, f + .01)); e = (e - o)/np.linalg.norm(e - o); e = np.array([-e[1], e[0]])
        for w in polys(LineString([o - e*24, o + e*24]).buffer(.17, cap_style='flat').intersection(kind.get('green', Point(0, 0)).difference(ISLAND.buffer(2)))):
            if w.area > .8 and w.distance(l) < 9: c = np.array(w.exterior.coords); lay('lioz', w, flat(float(Y(*c.T).max()) + .32), 'terrace wall')
# paint on the road: zebra crossings across the nearest street line, broken lines in the middle of the ring road
drive = [(w['tags']['highway'], LineString(w['p'])) for w in OSM['ways'] if len(w['p']) > 1 and w['tags'].get('highway') in ('primary', 'secondary', 'tertiary', 'residential')]; zebra = []
for nd_ in OSM['nodes']:
    if nd_['tags'].get('highway') != 'crossing' or not OUT.contains(Point(nd_['p'])): continue
    o = Point(nd_['p']); l = min((l for _, l in drive), key=o.distance)
    if o.distance(l) > 5: continue
    t = l.project(o); d = np.subtract(l.interpolate(t + 1).coords[0], l.interpolate(t - 1).coords[0]); d /= np.linalg.norm(d); e = np.array([-d[1], d[0]]); o = np.array(o.coords[0])
    bars = [Polygon([o + e*k - d*1.6, o + e*(k + .5) - d*1.6, o + e*(k + .5) + d*1.6, o + e*k + d*1.6]) for k in np.arange(-7.25, 7, 1.)]; near = Point(o).buffer(9); near = max(polys(near.intersection(road2.buffer(-.2))) or [Polygon()], key=lambda g: g.area if g.distance(Point(o)) < .5 else 0); zebra.append(union([b for b in bars if near.contains(b)]))
zebra = union(zebra); lines = []
for h, l in drive:
    if h == 'residential': continue
    for a in np.arange(2, l.length - 3, 6.): lines.append(shapely.ops.substring(l, a, a + 2.4).buffer(.06, cap_style='flat'))
tracks = union([l.buffer(.8) for l in rails]); lay('white', only(union([zebra, union(lines).difference(zebra.buffer(2.5))]).intersection(road2).difference(tracks)), R, 'road paint')
lay('calcadac', plaza.difference(union([UP1, UP2])), pave, 'pavement')      # warm cream paving before the chapel (153)
# inside the houses the ground is as high as the pavement before the nearest street front: the laser knows nothing indoors, and its guess filled doorways (Salao Lisboa: 1 m)
OPEN = union([walk, plaza, hard, *[g for _, g in stairs.values()], UP1, UP2]).buffer(.6); FRONTS = shapely.line_merge(houses_.boundary.intersection(OPEN)); shapely.prepare(OPEN); IN = [g for g in polys(houses_.buffer(-.08)) if g.distance(FRONTS) < .2] + polys(houses_.intersection(FRONTS.buffer(.3)))      # right up to the front: the 8 cm left out stood as a wall in the doors
def indoors(x, y):      # the lowest pavement 1 m round the nearest point of a front: right at the walls the laser is up to 40 cm too high
    q = shapely.get_coordinates(shapely.line_interpolate_point(FRONTS, shapely.line_locate_point(FRONTS, shapely.points(np.c_[x, y])))); a = np.arange(12)*np.pi/6; o = q[:, None] + np.stack([np.cos(a), np.sin(a)], -1); u, v = o[..., 0].ravel(), o[..., 1].ravel()
    z = np.where(shapely.contains_xy(houses_, u, v), np.inf, pave(u, v)).reshape(-1, 12).min(1); return np.minimum(np.where(np.isfinite(z), z, pave(*q.T)) - .02, Y(x, y))
lay('yard', plaza.intersection(houses_.buffer(-.08)) if LIGHT else union(IN), pave if LIGHT else indoors, 'indoors')      # and no street paving behind the shop windows
# dark bands in the calçada of Rua da Mouraria (photos 153, 860, 871): two snaking pairs and a chain of loops before the chapel's front
M0, M1 = np.array([358., 76.]), np.array([426., 157.]); dm = (M1 - M0) / np.linalg.norm(M1 - M0); em = np.array([-dm[1], dm[0]]); t = np.arange(-16, np.linalg.norm(M1 - M0) - 2, .35); bands = []
def snake(a, o, R=7.):
    """Point a metres along the street, o beside its middle; before the pharmacy the pair turns to the square and runs on to the kerb."""
    if a >= 3: return M0 + dm*a + em*o
    th = min((3 - a)/R, math.pi/2); return M0 + dm*3 + em*R - (dm*math.sin(th) + em*math.cos(th))*(R - o) + em*max(0, 3 - a - R*math.pi/2)
for off, ph in ((1.5, 0), (-2.6, 2.2)):
    for w in (0, .55): bands.append(LineString([snake(a, off + w*1.3 + 1.15*np.sin(a / 1.75 + ph) + .5*np.sin(a / 4.1)) for a in t]).buffer(.21))
C0, C1 = np.array([367.2, 113.8]), np.array([374.7, 107.1]); cd = (C1 - C0)/np.linalg.norm(C1 - C0); cn = np.array([cd[1], -cd[0]])      # the small square before the chapel: waves across all of it that swell and curl up
street = union(bands).buffer(.9); bands, main_ = [], bands      # the waves stop short of the ones along the street
for r in range(6):
    s = np.arange(-9, 20, .3); base = 3.4 + 2.5*r; ph = r*1.9; w = [C0 + cd*a + cn*(base + .62*np.sin(a/1.55 + ph)) for a in s]
    for k in range(len(s) - 1): bands.append(LineString(w[k:k+2]).buffer(.19 + .16*abs(np.sin(s[k]/3.1 + ph)), quad_segs=1))
    for a in np.arange((np.pi*(.5 + (r % 2)) - ph)*1.55 - 40, 20, 2*np.pi*1.55):
        if a < -8: continue
        q = np.linspace(0, 7.6, 26); u = .78 - .078*q; sg = -1 if r % 2 else 1; m = C0 + cd*(a + .1) + cn*(base + 1.42*sg)
        bands.append(LineString([m + cd*(v*np.sin(b)) - cn*(v*np.cos(b))*sg for v, b in zip(u, q)]).buffer(.19))
bands = main_ + [union(bands).difference(street)]; lay('basalt', only(union(bands).intersection(union([walk, plaza]).buffer(-.5))), pave, 'dark bands')
# the stone wall below Beco do Cascalho, breast high above the lane, sloping down beside the stairs
lay('lioz', LineString([(340.3, 58.2), (343.8, 62.45), (349.5, 63.72)]).buffer(.18, cap_style='flat', join_style='mitre').difference(UP1).difference(houses_), lambda x, y: WHIGH(x, y) + .95, 'lane wall'); lay('lioz', sq(-.12, RUN, -2.9, -2.56), lambda x, y: climb(x, y) + .95, 'lane wall')
# the island: lawns, paths, floor on two levels, platform
disc = Point(world(146.5, 2.6)).buffer(26); inner = rect(-14, 125, -19, 24.3)
FLOOR = only(union([inner, disc, Point(world(-6, 2.7)).buffer(21.8)]).difference(lawns).intersection(ISLAND)); shapely.prepare(FLOOR)
G, C = Field(lawns.difference(PITS), .7, False), Field(ISLAND.difference(PITS).difference(lawns.buffer(.3)).difference(FLOOR.buffer(-3)), .7, False)
lay('slab', ISLAND.difference(FLOOR), cross, 'paths'); lay('grass', lawns, green, 'lawn'); lay('slab', FLOOR, paved, 'floor'); lay('slabf', FLOOR.intersection(rect(-40, 24.6, -40, 40)), paved, 'floor')
for v0, v1 in ((-18.4, -3.2), (9.2, 23.6)): lay('sett', rect(24.6, 27.6, v0, v1).intersection(FLOOR), paved, 'floor')      # dark cobbles behind the wall (239, 273)
rng = np.random.default_rng(5); bare = []      # bare sandy earth worn into the lawns (15, 283)
for g_ in polys(lawns):
    x0, y0, x1, y1 = g_.bounds
    for _ in range(int(g_.area/45) + 2):
        o = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1)]); a = np.linspace(0, math.tau, 13)[:-1]; R_ = rng.uniform(.7, 2.6); bare.append(Polygon(o + np.c_[np.cos(a), np.sin(a)]*(R_*rng.uniform(.55, 1.35, 12))[:, None]).buffer(0))
lay('dirt', union(bare).intersection(lawns.buffer(-.25)), green, 'lawn')
rim = lawns.buffer(.16, join_style='mitre').difference(lawns).intersection(FLOOR); lay('kerb', only(rim), lambda x, y: paved(x, y) + .10, 'lawn edge')
z0 = floor(STEPS1[0]); a, b = STEPS1; w = (b - a) / 3; bar = lambda a, b: rect(a, b, -19, 24.3).intersection(FLOOR)
for k in range(3): lay('tread', bar(a + k*w, a + (k+1)*w + (0 if k < 2 else .1)), flat(z0 + .14 * (k + 1)), 'steps 1')
a, b = STEPS2; z0 = float(floor(a)); h = (float(floor(b)) - z0) / 3
for k in range(3): lay('tread', bar(a + k, a + k + 1), flat(z0 + h * (k + 1)), 'steps 2')
drain = [rect(30.2, 121.5, 2.55, 2.95), *[rect(s - .2, s + .2, 2.95, 20) for s in (52., 98.)]]; lay('band', union([d.buffer(.2, join_style='mitre') for d in drain]).intersection(FLOOR), paved, 'drain')
for s in (33.2, 43.2, 48.2, 58.2, 63.2, 73.2, 78.2, 88.2, 93.2, 103.2, 108.2):
    for v in (-15.2, -5.2, 10.3, 20.3): lay('earth', rect(s - 1, s + 1, v - 1, v + 1), lambda x, y: paved(x, y) - .04, 'bed')
for s in (-7, -2.3, 2.3, 7, 11.7):
    for v in (-16., 21.3): lay('earth', Point(world(s, v)).buffer(.75, 6), lambda x, y: paved(x, y) - .04, 'bed')
half = only(jets.intersection(rect(-14, .3, -14, 14))); lay('grating', half, paved, 'jet field')
chan = rect(.3, 16.6, 1.25, 2.85); lay('lioz', chan.buffer(.22, join_style='mitre'), lambda x, y: paved(x, y) + .02, 'channel edge'); lay('basin', chan, lambda x, y: paved(x, y) - .30, 'channel')
wall_pool = rect(16.5, 21.5, -16.3, 21.7); lay('lioz', wall_pool.buffer(.25, join_style='mitre'), lambda x, y: paved(x, y) + .02, 'pool edge'); lay('basin', wall_pool, flat(3.30), 'wall pool')
lay('lioz', star.buffer(.42, join_style='mitre'), flat(6.84 + .42), 'star rim'); lay('basinpale', star, flat(6.66), 'star pool')
# metro stairs: from the pavement down to a closed gate, 16 cm a step (map: ways 898593443, 444, 448, 451; last point is the top)
METRO = []
for i in (898593443, 898593444, 898593448, 898593451):
    lo, hi = (np.array(p) for p in WAY[i]['p']); L = np.linalg.norm(lo - hi); d = (lo - hi) / L; e = np.array([-d[1], d[0]]); z0 = float(pave(*[np.array([c]) for c in hi])[0]); n = int((L - 1.2) / .30); quad_ = lambda a, b, w: Polygon([hi + d*a - e*w, hi + d*b - e*w, hi + d*b + e*w, hi + d*a + e*w])
    if quad_(0, L, 1.3).intersection(hard).area > .5 or not OUT.contains(quad_(0, L, 1.6)): print('metro stair', i, 'left out: in the road'); continue
    lay('lioz', quad_(-.0, L + .25, 1.55), lambda x, y: pave(x, y) + .02, 'metro rim')
    for k in range(n): lay('tread', quad_(k*.30, (k + 1)*.30 + (1.2 if k == n - 1 else 0), 1.3), flat(z0 - .165*(k + 1)), 'metro')
    METRO.append([*hi.tolist(), *d.tolist(), round(L, 2), round(z0, 2), round(z0 - .165*n, 2)])
for n_, r in RAMPS.items(): lay('concrete', r, Field(r, .8, False), 'ramp ' + n_)

BRIDGE = lambda x, y: np.interp(local(np.stack([x, y], -1))[:, 0], [14.9, 23.2], [float(floor(15.)) + .26, float(floor(23.2)) + .10])
if LIGHT: LAYER = [l for l in LAYER if l[0] not in ('rail', 'groove', 'white', 'basalt', 'grating', 'earth', 'kerb', 'dirt') and l[3] not in ('lawn edge', 'channel edge', 'pool edge')] + [('concrete', rect(14.9, 23.2, a, b), BRIDGE, 'bridge') for a, b in ((-2.45, .35), (6.05, 8.65))]      # water.py draws them, the floor only carries
# scraps of courtyard that nothing covers, between lanes, stairs and pavement: pavement as well, or they stand there as blocks up to 1 m high
rest = OUT.difference(union([a for m_, a, _, n_ in LAYER if n_ != 'yard']).union(houses_)); near_ = lambda g: g.distance(walk) < .3 or g.distance(hard) < .3
left = [g for g in [*polys(rest.buffer(-.05)), *polys(rest.difference(rest.buffer(-.3, join_style='mitre').buffer(.35, join_style='mitre')))] if g.area < 80 and near_(g)]; LAYER.insert(1, ('calcada', only(union([g.buffer(.12, join_style='mitre') for g in left]).intersection(OUT).difference(houses_)), pave, 'scraps')); print('scraps, now pavement:', [(round(g.area), round(g.centroid.x), round(g.centroid.y)) for g in left if g.area > 2])
# ---------- disjoint pieces, cut into cells of 2 m and triangles
def main():
    over, part = Polygon(), []
    for mat, area, h, name in reversed(LAYER):
        g = only(shapely.set_precision(area.difference(over), .002)); over = over.union(area)
        for p in polys(g): part.append((mat, p, h, name))
    if LIGHT:      # fewer corners, neighbours stay together
        part = [(m_, p.simplify(.02), h, n_) for m_, p, h, n_ in part]; g = shapely.coverage_simplify(np.array([p for _, p, _, _ in part]), 2. if VIEW else .05, simplify_boundary=False); part = [(m_, q, h, n_) for (m_, _, h, n_), a in zip(part, g) for q in polys(a.buffer(0)) if q.area > .05]
    gap = OUT.buffer(-.05).difference(union([p.buffer(.01) for _, p, _, _ in part])); print('left bare:', round(gap.area, 2), 'm2', [(round(q.centroid.x), round(q.centroid.y), round(q.area, 2)) for q in sorted(polys(gap), key=lambda q: -q.area)[:6]])
    V, F, M, T, N, walls = [], [], [], [], [], []; nv = 0; look = shapely.STRtree([p for _, p, _, _ in part])
    def height(k, xy): return np.asarray(part[k][2](xy[:, 0], xy[:, 1]), float)
    for k, (mat, p, h, name) in enumerate(part):
        x0, y0, x1, y1 = p.bounds; step = 18. if VIEW else 3. if LIGHT and mat == 'yard' else 2. if mat != 'tread' else 6.
        cells = [sbox(x, y, x + step, y + step) for x in np.arange(math.floor(x0 / step) * step, x1, step) for y in np.arange(math.floor(y0 / step) * step, y1, step)]
        bits = [p] if len(cells) == 1 else polys(MultiPolygon([q for g in shapely.intersection(np.array(cells), p) for q in polys(g)]))
        tri = [t for t in shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(bits))) if t.area > 1e-6]
        if not tri: continue
        co = np.array([shapely.get_coordinates(t)[:3] for t in tri]); a = co[:, 1] - co[:, 0]; b = co[:, 2] - co[:, 0]; cw = a[:, 0]*b[:, 1] - a[:, 1]*b[:, 0] < 0; co[cw] = co[cw][:, ::-1]
        u, inv = np.unique(co.reshape(-1, 2).round(3), axis=0, return_inverse=True); f = inv.reshape(-1, 3); z = height(k, u); V.append(np.c_[u, z]); F.append(f + nv); M += [mat] * len(f); N += [name] * len(f)
        # upright faces: free edges of this piece against whatever lies beside it, drawn by the higher one
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); d = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); _, i, cnt = np.unique(e, axis=0, return_index=True, return_counts=True); d = d[i[cnt == 1]]; nv += len(u)
        d = d[np.linalg.norm(u[d[:, 1]] - u[d[:, 0]], axis=1) > 2e-3]; A, B, zA, zB = u[d[:, 0]], u[d[:, 1]], z[d[:, 0]], z[d[:, 1]]
        out = np.stack([(B - A)[:, 1], (A - B)[:, 0]], -1); out /= np.linalg.norm(out, axis=1)[:, None]; near = [set() for _ in A]      # an edge along several neighbours is judged in pieces of half a metre
        for q in (.08, .3, .7, .92):
            for i, j in zip(*look.query(shapely.points(A + (B - A)*q + out*.012), 'intersects')): j == k or near[i].add(j)
        n = np.array([1 if len(a) < 2 else max(1, math.ceil(l / (6. if VIEW else 3. if LIGHT else .5))) for a, l in zip(near, np.linalg.norm(B - A, axis=1))], int); w = np.repeat(np.arange(len(A)), n); q0 = np.concatenate([np.arange(m)/m for m in n]) if len(n) else np.zeros(0); q1 = q0 + 1/n[w]
        A, B, zA, zB = A[w] + (B - A)[w]*q0[:, None], A[w] + (B - A)[w]*q1[:, None], zA[w] + (zB - zA)[w]*q0, zA[w] + (zB - zA)[w]*q1; t = B - A; L = np.linalg.norm(t, axis=1); t /= L[:, None]; mid = (A + B) / 2 + np.c_[t[:, 1], -t[:, 0]] * .012; i, j = look.query(shapely.points(mid), 'intersects')
        for o in np.unique(j):
            if o == k: continue
            q = i[j == o]; za, zb = zA[q], zB[q]; oa, ob = height(o, A[q]), height(o, B[q]); up = (np.maximum(za - oa, zb - ob) > (.5 if VIEW else .25 if LIGHT else .006))
            for r, a0, b0, a1, b1 in zip(q[up], za[up], zb[up], oa[up], ob[up]):
                a1, b1 = min(a1, a0) - .02, min(b1, b0) - .02; tall = max(a0 - a1, b0 - b1); fm = {'tread': 'riser', 'slab': 'lioz', 'slabf': 'lioz', 'kerb': 'kerb', 'calcada': 'kerb', 'lioz': 'lioz', 'hill': 'rubble'}.get(mat, 'lioz' if name in ('lawn', 'paths') else 'concrete')
                if tall > .6 and mat not in ('lioz',): fm = 'lioz' if part[o][3] == 'metro' else 'lioz' if name in ('lawn', 'paths', 'pavement', 'floor') else 'concrete' if 'ramp' in part[o][3] else 'rubble'
                V.append(np.array([(*A[r], a1), (*B[r], b1), (*B[r], b0), (*A[r], a0)])); F.append(np.array([[0, 1, 2], [0, 2, 3]]) + nv); nv += 4; M += [fm] * 2; N += [name + ' side'] * 2
                if tall > .45 and part[o][3] != 'indoors': walls.append([*A[r].round(3).tolist(), *B[r].round(3).tolist(), round(float(min(a1, b1)), 2), round(float(max(a0, b0)), 2), name])      # free side (the lower ground) on the right of A -> B; near.js turns them
    V, F = np.concatenate(V), np.concatenate(F); mats = sorted(set(M)); names = sorted(set(N)); np.savez_compressed(HERE / f"cache/{'view' if VIEW else 'floor' if LIGHT else 'ground'}.npz", V=V, F=F, M=np.array([mats.index(a) for a in M]), N=np.array([names.index(a) for a in N]), mats=mats, names=names)
    LIGHT or (HERE / 'cache/walls.json').write_text(json.dumps(walls)); area = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2; M = np.array(M)
    print(len(part), 'pieces', len(F), 'triangles', len(walls), 'wall edges'); [print(f'{a:10} {(M == a).sum():6} {area[M == a].sum():8.0f} m2') for a in mats]
def plan():
    """What water.py needs but cannot work out inside Blender (no shapely there): pool cells, tram wires in stretches, places for the poles -> cache/plan.json"""
    cells = []
    for p, z in ((wall_pool, 3.80), (star, 6.95)):
        x0, y0, x1, y1 = p.bounds
        for g in polys(MultiPolygon([q for x in np.arange(x0, x1, 3.) for y in np.arange(y0, y1, 3.) for q in polys(p.intersection(sbox(x, y, x + 3, y + 3)))])): cells.append([[round(a, 3), round(b, 3), z] for a, b in shapely.geometry.polygon.orient(g).exterior.coords[:-1]])
    houses = union([Polygon(w['p']).buffer(.3) for w in OSM['ways'] if 'building' in w['tags'] and len(w['p']) > 3]); wires, poles = [], []; shapely.prepare(hard); shapely.prepare(houses)
    for l in rails:
        l = l.intersection(OUT.buffer(-1))
        for l in getattr(l, 'geoms', [l]):
            if l.geom_type != 'LineString' or l.length < 4: continue
            wires.append([[round(c, 2) for c in l.interpolate(a).coords[0]] for a in np.linspace(0, l.length, int(l.length / 2.5) + 2)])
            for a in np.arange(6, l.length, 27.):
                q, e = (np.array(l.interpolate(b).coords[0]) for b in (a, min(l.length, a + .5))); d = (e - q) / (np.linalg.norm(e - q) + 1e-9); k = np.array([d[1], -d[0]])
                best = next((c for r in np.arange(1.8, 11, .4) for s in (1, -1) if not hard.intersects(Point(c := q + k*s*r).buffer(.45)) and not houses.intersects(Point(c).buffer(.3)) and OUT.contains(Point(c))), None)
                if best is not None and all(np.linalg.norm(best - o) > 14 for o, _ in poles): poles.append((best, q))
    (HERE / 'cache/plan.json').write_text(json.dumps(dict(metro=METRO, rails=RAILS, steps=STEPS, star=[list(c) for c in shapely.geometry.polygon.orient(star).exterior.coords[:-1]], cells=cells, wires=wires, poles=[[c.round(2).tolist(), q.round(2).tolist()] for c, q in poles]))); print(len(cells), 'water cells', len(wires), 'wires', len(poles), 'poles')
if __name__ == '__main__': 'plan' in sys.argv or main(); LIGHT or plan()      # the light versions know no single steps: they emptied the list of step joints
