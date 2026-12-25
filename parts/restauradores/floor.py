# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The floor of the place as triangles: cache/floor.npz (for square.py), cache/height.npz (road level every half metre) and data/floor.json (trees, stairs, crossings, outline).
Method and names from parts/avenida/ground.py, here straight in x, y.
uv run -q --with numpy --with shapely --with scipy --with triangle --with pillow python parts/restauradores/floor.py"""
import json, math, pathlib, sys
import numpy as np, shapely, triangle
from scipy import ndimage as nd
from shapely import LineString, Point, Polygon, box, unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from plan import MIDDLE, parts, plan
KERB, STEP, X0, Y0, X1, Y1 = .12, .5, -218, 78, 36, 408
LABELS = 'asphalt sett field maze dark kerb wide pit ring paint grass ribbon ship slab'.split(); L = {n: i for i, n in enumerate(LABELS)}; LOW = [L[k] for k in ('asphalt', 'sett', 'paint')]
AXIS = np.array([-.2858, .9583]); SIDE = np.array([.9583, .2858])          # along the square to the north-west, and to its right
FX, FY = -4352, -2304                                                       # corner of the simple city's grid, checked in main() against far/ground.py
# openings in the floor: middle line from the top step down, half width, depth below the pavement at the end, kind
OPEN = dict(metro_nw=([(-140.6, 203.99), (-137.71, 200.49), (-134.31, 196.83)], 1.3, 3.4), metro_ne=([(-87.53, 197.64), (-82.85, 204.44)], 1.55, 3.4), metro_e=([(-79.3, 210.63), (-78.65, 212.59), (-78.11, 214.53), (-77.45, 217.59), (-77.11, 220.43)], 1.35, 3.4),
            metro_w=([(-151.9, 231.0), (-153.9, 223.0)], 1.3, 3.4), metro_s=([(-116.9, 188.1), (-124.4, 191.0)], 1.35, 3.4), parque=([(-104.01, 334.49), (-101.36, 325.32)], 1.0, 3.2), ramp=([(-87.6, 261.3), (-79.67, 236.1)], 2.15, 3.3), metro_a=([(-185.2, 373.6), (-183.3, 366.9)], 1.4, 3.4), metro_b=([(-169.4, 378.2), (-167.4, 371.4)], 1.4, 3.4), ramp_n=([(-126.0, 373.6), (-129.4, 385.8)], 1.95, 3.0))
SHIP = Polygon([(-136.8 + (AXIS * a + SIDE * b)[0], 185.5 + (AXIS * a + SIDE * b)[1]) for a, b in ((-3.5, -3.5), (-3.5, 3.5), (3.5, 3.5), (3.5, -3.5))])      # the emblem in front of The Boulevard, read towards the houses (photo 36)
def graded(x, y):
    global _g
    # Heights of 23 December, 14:27, cut to our place: houses, trees and the Avenida's join stand on them, a newer simple city moves single places up to 28 cm. To go over to the newest: delete data/city.npz, build the whole chain in NOTES.md, tell the Avenida
    if '_g' not in globals(): old = HERE / 'data/city.npz'; _g = [np.load(old)[n] for n in ('z', 'x0', 'y0')] if old.exists() else [np.load(ROOT / 'far/cache/graded.npz')['z'], FX, FY]
    fx, fy = np.asarray(x) - _g[1], np.asarray(y) - _g[2]; i, j = fx.astype(int), fy.astype(int); p, q = fx - i, fy - j; a = _g[0]
    return (a[j, i] * (1 - p) + a[j, i + 1] * p) * (1 - q) + (a[j + 1, i] * (1 - p) + a[j + 1, i + 1] * p) * q
def corner():
    import subprocess; return tuple(map(int, subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, "far"); import ground as g; print(g.X0, g.Y0)'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()))
def hole(k): p, w, _ = OPEN[k]; return LineString(p).buffer(w, cap_style='flat', join_style='mitre')
ROSSIO = LineString([(-58, 88.6), (-58, 105.02), (-34.17, 105.02), (-34.17, 123.35), (-30.1, 123.35)])       # Rossio's road lies at z 0 here
# The terrace in front of the east houses ends in a retaining wall above Rua do Jardim do Regedor (map: way 96874735) with a stair at the blue house (laser): two grounds side by side
WALL = [(-91., 190.4), (-86.8, 191.7), (-77.6, 194.6), (-75.2, 196.), (-70.4, 198.6), (-67.6, 200.2)]; STAIR = [(-67.6, 200.2), (-60., 204.5), (-61.54, 209.75), (-70.2, 204.8)]
UPPER = Polygon([(-93., 189.8), *WALL, STAIR[3], STAIR[2], (-56., 212.), (-56., 226.), (-93., 226.)]); ZONE = Polygon([(-93., 182.), (-50., 182.), (-50., 226.), (-93., 226.)])
def two_grounds(p, x, y, z):
    """z -> [street side, terrace side]: equal outside ZONE, each calmed from the laser on its own side."""
    from scan import at, read as laser
    G = at(laser('ground'), x, y); far = lambda g, d: ~shapely.contains_xy(g.buffer(d), x, y); clear = far(unary_union([hole(k) for k in OPEN]), 1.5) & far(p['houses'], .8) & far(Polygon(STAIR), 1.) & ~np.isnan(G); w = np.clip(shapely.distance(ZONE.exterior, shapely.points(x, y)) / 5, 0, 1) * shapely.contains_xy(ZONE, x, y) * np.clip((shapely.distance(p['region'].exterior.difference(p['houses'].buffer(1.2)), shapely.points(x, y)) - .5) / 3, 0, 1); up = shapely.contains_xy(UPPER.buffer(-1.2), x, y); low = far(UPPER, 1.); out = []
    for side in (low, up):
        ok = (side & clear & (w > 0)).astype(float); f = np.full(z.shape, np.nan)
        for s in (4, 8, 16, 40): n = nd.gaussian_filter(ok, s); f = np.where(np.isnan(f) & (n > .12), nd.gaussian_filter(np.where(ok > 0, G, 0), s) / np.maximum(n, 1e-9), f)
        f = nd.gaussian_filter(np.where(np.isnan(f), z, f), 3) - KERB * .7; out.append(z * (1 - w) + f * w)      # the laser saw the pavement, z is the road level
    k = np.clip((x + 91) / 6, 0, 1); mid = (out[0] + out[1]) / 2; out = [mid + (o - mid) * np.where(w > 0, k, 1) for o in out]
    top = LineString(STAIR[2:]); d = np.clip(1 - (shapely.distance(top, shapely.points(x, y)) - .6) / 6, 0, 1); d = d * d * (3 - 2 * d) * (w > 0); out[1] += (float(np.mean(grid(out[1])(*np.array(top.coords).T))) - out[1]) * d; return out      # the terrace is level along the top of the stair
SEAMS = [(np.array(v), 0 if 'theatre' in k or 'Condes' in k else KERB) for k, v in json.load(open(HERE.parent / 'sao_domingos/data/seams.json')).items() if k.startswith('Restauradores')]      # finished ground agreed with Sao Domingos; ours is pavement there except at the first and last
def meet(x, y, z):
    """Leads the ground over 14 m to the heights agreed at the side streets."""
    f = grid(z); z = z.copy()
    for v, up in SEAMS:
        d = shapely.distance(LineString(v[:, :2]), shapely.points(x, y)); k = np.clip(1 - (d - .5) / 14, 0, 1); k = k * k * (3 - 2 * k); a, b = v[0, :2], v[-1, :2]; s = np.clip(((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1]) / ((b - a) @ (b - a)), 0, 1); z += k * np.interp(s, np.linspace(0, 1, len(v)), v[:, 2] - up - f(*v[:, :2].T))
    return z
LANES = box(-58, 222, 10, 410)      # the side streets east of the square
def heights(p):
    """Road level: the simple city's, calmed inside, carried over the openings, and led to Rossio's level along Rossio's edge."""
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP), indexing='ij'); z = graded(x, y); bad = shapely.contains_xy(unary_union([hole(k).buffer(5) for k in OPEN] + [p['houses'].buffer(1.5)]), x, y); from scan import at, read as laser; G = at(laser('ground'), x, y); bad |= np.isnan(G) | (np.abs(z - G) > .6)      # the simple city dips into the stairs and climbs the houses
    ok = (~bad).astype(float); full = np.full(z.shape, np.nan)
    for s in (12, 24, 48, 96): n = nd.gaussian_filter(ok, s); full = np.where(np.isnan(full) & (n > .08), nd.gaussian_filter(np.where(bad, 0, z), s) / np.maximum(n, 1e-9), full)      # calmed over 6 m; wider where there is little to go by
    full = nd.gaussian_filter(np.where(np.isnan(full), np.nanmedian(full), full), 5); wide, fill = full, full
    inside = shapely.contains_xy(p['region'], x, y); out = p['region'].exterior.difference(p['houses'].buffer(1.2)); d = shapely.distance(out, shapely.points(x, y)); w = np.clip((d - .5) / 9, 0, 1); soft = nd.gaussian_filter(np.where(bad, 1., 0.), 3) * np.clip((d - .5) / 4, 0, 1); near = np.where(bad, fill, z); near = nd.gaussian_filter(near, 1.5) * np.minimum(1, 2 * soft) + near * (1 - np.minimum(1, 2 * soft)); z = near + (wide - near) * w
    own = (inside & ~shapely.contains_xy(p['houses'].buffer(.2), x, y) & ~(np.isnan(G) | (np.abs(graded(x, y) - G) > .35))).astype(float); src = np.where(own > 0, graded(x, y), 0)      # a lane is levelled from its own ground only: the 6 m mean above reaches through the houses to the terrace behind them
    lane = np.full(z.shape, np.nan)
    for s in (3, 6, 12, 24): n = nd.gaussian_filter(own, s); lane = np.where(np.isnan(lane) & (n > .12), nd.gaussian_filter(src, s) / np.maximum(n, 1e-9), lane)
    k = np.clip(np.minimum(x + 58, y - 222) / 10, 0, 1); k = np.where(np.isnan(lane), 0, k * k * (3 - 2 * k)); z = z * (1 - k) + np.nan_to_num(lane) * k
    e = shapely.distance(LineString([(-58, 86.7), (-67, 86.7)]), shapely.points(x, y)); k = np.clip(1 - (e - .6) / 4, 0, 1); z = np.where((y > 86) & (x > -72), z * (1 - k * k * (3 - 2 * k)), z)      # the west houses' shop floors lie at .14
    r = shapely.distance(unary_union([ROSSIO, p['turn'].intersection(box(-58, 80, -30, 100))]), shapely.points(x, y)); k = np.clip(1 - (r - .3) / 14, 0, 1); k = k * k * (3 - 2 * k); return two_grounds(p, x, y, meet(x, y, z * (1 - k)))
def grid(a):
    def f(x, y): i, j = np.clip((np.asarray(x) - X0) / STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(y) - Y0) / STEP, 0, a.shape[1] - 1.001); I, J = i.astype(int), j.astype(int); p, q = i - I, j - J; return a[I, J] * (1 - p) * (1 - q) + a[I + 1, J] * p * (1 - q) + a[I, J + 1] * (1 - p) * q + a[I + 1, J + 1] * p * q
    return f
ZEBRA = [[(-141.2, 211.9), (-121.7, 217.6)], [(-99.2, 224.2), (-82.6, 229.8)], [(-101.3, 348), (-137.9, 338.4)], [(-150.8, 334.6), (-179.8, 326)], [(-115.9, 187.6), (-91.1, 185.8)]]      # between the map's lowered kerbs
def crossings(p):
    """Zebra crossings of the map: (line over the roadway, half width)."""
    out = []
    for v in [*[dict(tags=dict(footway='crossing', crossing='zebra'), pts=[(a[0] - (b[0] - a[0]) * .05, a[1] - (b[1] - a[1]) * .05), (b[0] + (b[0] - a[0]) * .05, b[1] + (b[1] - a[1]) * .05)]) for a, b in ZEBRA], *p['M']['lines'].values()]:
        t = v['tags']
        if t.get('footway') != 'crossing' and t.get('highway') != 'crossing' or 'crossing' not in t: continue
        for q in shapely.get_parts(LineString(v['pts']).intersection(p['road'])):
            if q.geom_type == 'LineString' and 3.5 < q.length < 30 and not any(q.centroid.distance(o.centroid) < 3 for o, _ in out): out.append((q, 1.9))
    return out
def stripes(p, C):
    """White paint: zebras, lane lines, stop lines."""
    out = []; clear = unary_union([q.buffer(w + 2.4, cap_style='flat') for q, w in C])
    for q, w in C:
        n = max(3, round(q.length / 1.0)); a, b = map(np.array, (q.coords[0], q.coords[-1])); d = (b - a) / q.length; m = np.array([-d[1], d[0]])
        for i in range(n): c = a + (b - a) * (i + .5) / n; out.append(Polygon([c - d * .25 - m * w, c + d * .25 - m * w, c + d * .25 + m * w, c - d * .25 + m * w]))
    lanes = []; o = np.array([-125., 269.])        # each roadway is cut across every 8 m; a dash sits on every lane border
    for s in np.arange(-64, 84, 8.):
        c = o + AXIS * s; cut = LineString([c - SIDE * 60, c + SIDE * 60]).intersection(p['road'])
        for q in shapely.get_parts(cut):
            if q.geom_type != 'LineString' or not 5.4 < q.length < 19: continue
            n = max(2, round(q.length / 3.4)); a, b = map(np.array, (q.coords[0], q.coords[-1]))
            for i in range(1, n): c = a + (b - a) * i / n; lanes.append(Polygon([c - AXIS * 1.5 - SIDE * .06, c + AXIS * 1.5 - SIDE * .06, c + AXIS * 1.5 + SIDE * .06, c - AXIS * 1.5 + SIDE * .06]))
    def sign(c, d, what):                          # arrows and the word BUS, drawn long because drivers see them flat; d = driving direction
        s = np.array([d[1], -d[0]]); at = lambda u, v: tuple(c + s * u + d * v); line = lambda *q: LineString([at(*w) for w in q]).buffer(.075, cap_style='flat', join_style='mitre')
        if what == 'arrow': return [Polygon([at(*w) for w in ((-.08, -2.5), (.08, -2.5), (.08, .4), (.38, .4), (0, 2.5), (-.38, .4), (-.08, .4))])]
        B = lambda x: [line((x, 0), (x, 2.4), (x + .42, 2.4), (x + .42, 1.35), (x, 1.25)), line((x + .42, 1.3), (x + .42, 0), (x, 0))]; U = lambda x: [line((x, 2.4), (x, 0), (x + .45, 0), (x + .45, 2.4))]; S = lambda x: [line((x + .45, 2.3), (x, 2.3), (x, 1.25), (x + .45, 1.15), (x + .45, .07), (x, .07))]; return [*B(-.95), *U(-.22), *S(.52)]
    signs = []
    for s, what in ((-22, 'arrow'), (34, 'arrow'), (12, 'BUS')):
        c = o + AXIS * s
        for q in shapely.get_parts(LineString([c - SIDE * 60, c + SIDE * 60]).intersection(p['road'])):
            if q.geom_type != 'LineString' or not 3 < q.length < 19: continue
            n = max(1, round(q.length / 3.4)); a, b = map(np.array, (q.coords[0], q.coords[-1])); side = (np.array(q.centroid.coords[0]) - o) @ SIDE; d = AXIS if side > 0 else -AXIS
            if (n < 3) != (what == 'BUS'): continue      # the narrow outer lane is the bus lane
            signs += [g for i in range(n) for g in sign(a + (b - a) * (i + .5) / n, d, what)]
    signs = [g for g in signs if not g.intersects(clear)]; print('arrows and letters', len(signs)); lanes = [q for q in lanes if not any(q.distance(g) < .05 for g in signs)] + signs
    return unary_union([*out, *[q for q in lanes if not q.intersects(clear)]]).intersection(p['road'].buffer(-.1))
def circle(x, y, r, n=14): return Polygon([(x + r * math.cos(a), y + r * math.sin(a)) for a in (np.arange(n) + .5) * math.tau / n])
def trees(p):
    """Three of the map's trees behind the theatre, and the row in front of the east houses (photos 118, 120: about every 9 m), which the map lacks."""
    T = [(x, y) for x, y, t in p['M']['nodes'] if t.get('natural') == 'tree' and p['up'].buffer(-.5).contains(Point(x, y)) and not any(hole(k).buffer(1.).contains(Point(x, y)) for k in OPEN)]; a, b = np.array([-68.5, 233.]), np.array([-96.9, 331.]); n = 12; free = p['up'].buffer(-.9).difference(unary_union([hole(k).buffer(1.2) for k in OPEN]))
    return T + [tuple(map(float, q)) for i in range(n) if free.contains(Point(q := a + (b - a) * i / (n - 1) - SIDE * 4.2))]
ENDS = unary_union([Polygon([np.array([-125., 269.]) + AXIS * a + SIDE * b for a, b in ((s, -40), (s, 40), (e, 40), (e, -40))]) for s, e in ((-90, -47.5), (62.5, 110))])      # both ends of the obelisk's island are plain pale slabs (photos 162, 189, 878)
def layers(p, C, T):
    up, road, mid = p['up'], p['road'], p['middle']; rest = up.difference(mid.buffer(.05)); near = lambda w: unary_union([road, p['beside']]).buffer(w, join_style='mitre', mitre_limit=1.5)      # without the limit pointed corners grow spikes metres long (dark stubs at y 405)
    gaps = [g for g in shapely.get_parts(p['region'].difference(unary_union([road, up]).buffer(.01))) if g.boundary.intersection(road.buffer(.1)).length > .5 * g.length]; road = unary_union([road, *(g.buffer(.02) for g in gaps)])      # slivers the map leaves free in the roadway
    pits = [(circle(x, y, .95), circle(x, y, .78)) for x, y in T]
    isles = unary_union([g for g in shapely.get_parts(up) if g.centroid.y > 352 and g.area > 150 and g.distance(p['houses']) > 6])      # the first garden strips of the avenue: its looped ribbons (photo 274)
    beds = unary_union([p['green'].intersection(up).buffer(.7).difference(p['green'].buffer(.2)), *[circle(x, y, 1.65, 28).difference(circle(x, y, 1.1, 28)) for x, y in T]])      # north strip: a dark ring round each bed, a broad band along the kerb
    band_ = unary_union([near(.95).difference(near(.42)), beds]).intersection(isles)
    return [('asphalt', road.difference(p['sett'])), ('sett', p['sett']), ('field', up), ('ribbon', isles), ('dark', band_), ('ship', SHIP), ('maze', mid), ('slab', mid.intersection(ENDS)), ('dark', mid.intersection(near(.95))), ('wide', mid.intersection(near(.62))), ('grass', G := p['green'].difference(unary_union([hole(k).buffer(.6) for k in OPEN]))), ('kerb', unary_union([rest.intersection(near(.34)), G.buffer(.16).difference(G)]).intersection(up)), ('ring', unary_union([a for a, _ in pits])), ('pit', unary_union([b for _, b in pits])), ('paint', stripes(p, C))]
def segments(g): c, i = shapely.get_coordinates(shapely.get_parts(g), return_index=True); m = i[1:] == i[:-1]; return np.stack([c[:-1][m], c[1:][m]], 1)
def main(light=False):
    """light: the same ground with fewer kinds of surface and bigger triangles, for the version seen from far away -> cache/floor_light.npz."""
    global FX, FY
    FX, FY = corner(); p = plan(); H = heights(p); hs = [grid(a) for a in H]; h = lambda x, y: np.where(shapely.contains_xy(UPPER, x, y), hs[1](x, y), hs[0](x, y)); C = crossings(p); T = trees(p); holes = unary_union([*[hole(k) for k in OPEN], Polygon(STAIR)]); area = p['region'] if light else p['region'].difference(holes); Lay = [(n, shapely.set_precision(g, .01)) for n, g in layers(p, C, T) if not g.is_empty and not (light and n in ('dark', 'wide', 'ring', 'pit', 'paint', 'ribbon', 'ship'))]
    lines = unary_union([area.boundary, LineString(WALL).intersection(area), *[g.boundary.intersection(area.buffer(.01)) for _, g in Lay]]); lines = shapely.segmentize(shapely.set_precision(lines.simplify(.12) if light else lines, .01), 9 if light else 4); lines = unary_union([lines, *[LineString([(x, 404.6), (x, 405)]) for x in (-194.66, -190.67, -190.11, -190.04, -189.17, -188.57)]]); S = segments(lines); q = np.unique(np.round(S.reshape(-1, 2), 3), axis=0, return_inverse=True); V, I = q[0], q[1].reshape(-1, 2); I = I[I[:, 0] != I[:, 1]]      # short stubs: corners on the Avenida's border where the ground dips
    gx, gy = np.meshgrid(np.arange(X0, X1, G := 9 if light else 3.5), np.arange(Y0, Y1, G), indexing='ij'); G = np.c_[gx.ravel(), gy.ravel()]; tree = shapely.STRtree(shapely.linestrings(V[I])); near = np.zeros(len(G), bool); near[tree.query(shapely.points(G), 'dwithin', 1.)[0]] = True; G = G[shapely.contains_xy(area, *G.T) & ~near]
    r = triangle.triangulate(dict(vertices=np.r_[V, G], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; c = v[f].mean(1); e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; a2 = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; f = np.where((a2 < 0)[:, None], f[:, ::-1], f); ok = shapely.contains_xy(area, *c.T) & (np.abs(a2) > 1e-6); f, c = f[ok], c[ok]; k = np.full(len(f), -1)
    for n, g in Lay:
        for part in shapely.get_parts(g): shapely.prepare(part); a, b, d, e = part.bounds; m = np.flatnonzero((c[:, 0] >= a) & (c[:, 0] <= d) & (c[:, 1] >= b) & (c[:, 1] <= e)); k[m[shapely.contains_xy(part, *c[m].T)]] = L[n]
    print('no label', (k < 0).sum()); k[k < 0] = L['field']
    mid = unary_union([q.buffer(w, cap_style='square') for q, w in C]); shapely.prepare(mid); drop = np.clip(1 - shapely.distance(mid, shapely.points(v)) / 1.3, 0, 1)       # lowered kerbs at the crossings
    low = unary_union([LineString(q[:, :2]) for q, up_ in SEAMS if not up_]); flush = np.clip(1.1 - shapely.distance(low, shapely.points(v)) / 1.5, 0, 1)      # where Sao Domingos' level lanes begin the pavement runs down to them
    top = shapely.contains_xy(UPPER, *c.T); base = np.where(top[:, None], hs[1](*v.T)[f], hs[0](*v.T)[f]); lift = np.zeros((len(f), 3)); up = ~np.isin(k, LOW); lift[up] = KERB - np.maximum(.10 * drop, KERB * flush)[f[up]]; lift[k == L['pit']] -= .035; lift[k == L['grass']] -= .03; x_, y_ = v[f][..., 0], v[f][..., 1]; lift += .02 * np.clip((x_ + 60) / 2, 0, 1) * np.clip((90.6 - y_) / 1.2, 0, 1) * (shapely.contains_xy(p['turn'], *c.T) & up)[:, None]; z = base + lift      # over the end of Rossio's pavement and its kerb (z .13)
    import gloria; street = gloria.area(p['region']); near = np.clip(1 - shapely.distance(street, shapely.points(v)) / 5, 0, 1); z += near[f] * np.clip(graded(*v.T)[f] - base, -.15, .15)      # into the Calçada da Glória without a step: our road level runs into the simple city's, kerbs stay
    E = np.sort(np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2), 1); owner = np.repeat(np.arange(len(f)), 3); o = np.lexsort((E[:, 1], E[:, 0])); E, ow = E[o], owner[o]; same = np.flatnonzero((E[1:] == E[:-1]).all(1)); W, WM = [], []
    for i in same:                                  # upright faces where two neighbours differ in height
        t, q = ow[i], ow[i + 1]
        if k[t] == k[q] and top[t] == top[q]: continue
        a, b = E[i]; za, zb = (dict(zip(f[x], z[x])) for x in (t, q)); da, db = za[a] - zb[a], za[b] - zb[b]
        if max(abs(da), abs(db)) < .004: continue
        if da + db < 0: t, q, za, zb = q, t, zb, za
        j = list(f[t]).index(a); a, b = (a, b) if f[t][(j + 1) % 3] == b else (b, a); W.append([[*v[a], za[a]], [*v[a], zb[a]], [*v[b], zb[b]], [*v[b], za[b]]]); WM.append(k[t] if k[t] in (L['wide'], L['ring']) else L['kerb'])
    lone = np.ones(len(E), bool); lone[same] = lone[same + 1] = False; lone = np.flatnonzero(lone); mid_ = v[E[lone]].mean(1); lone = lone[(mid_[:, 0] > -58) & (shapely.distance(p['turn'].exterior, shapely.points(mid_)) < .02) & (mid_[:, 1] > 86.7)]      # the corner's outer edge stands on Rossio's road and pavement: its own upright faces
    for i in lone:
        t = ow[i]; a, b = E[i]; j = list(f[t]).index(a); a, b = (a, b) if f[t][(j + 1) % 3] == b else (b, a); zt = dict(zip(f[t], z[t])); W.append([[*v[a], zt[a]], [*v[a], zt[a] - .17], [*v[b], zt[b] - .17], [*v[b], zt[b]]]); WM.append(L['kerb'])
    n = {}; W, WM = np.array(W), np.array(WM); q = v[f]; uv = q.copy(); size = dict(asphalt=6, sett=4, field=3, dark=3, kerb=2, wide=2, ring=2, pit=2, paint=2, grass=4, ribbon=7, ship=7, slab=4.8)
    for a, b in size.items(): uv[k == L[a]] /= b
    from paving import TILE
    m = k == L['ship']; o = np.array(SHIP.centroid.coords[0]); uv[m] = np.stack([(q[m] - o) @ AXIS, (q[m] - o) @ SIDE], -1) / 7 + .5
    m = k == L['ribbon']; o = np.array([-125., 405.]); uv[m] = np.stack([(q[m] - o) @ AXIS, (q[m] - o) @ SIDE], -1) / 7      # the fields lie along the kerb
    m = k == L['slab']; uv[m] = np.stack([q[m] @ SIDE, q[m] @ AXIS], -1) / 4.8
    m = k == L['maze']; o = np.array([-125., 269.]); uv[m] = np.stack([(q[m] - o) @ SIDE / TILE[0], (q[m] - o) @ AXIS / TILE[1]], -1)
    m = np.isin(k, [L['kerb'], L['wide']]); line = list(shapely.get_parts(unary_union([p['road'], p['beside']]).boundary)); t = shapely.STRtree(line); at = t.query_nearest(shapely.points(c[m]), all_matches=False)[1]; Q = q[m]; o = np.empty(Q.shape)     # kerb stones run along the edge
    line = [LineString(g.coords) if g.geom_type == 'LineString' else g for g in line]
    for j in np.unique(at):
        i = np.flatnonzero(at == j); pt = shapely.points(Q[i]); a = shapely.line_locate_point(line[j], pt); half = shapely.line_locate_point(line[j], shapely.points(c[m][i]))[:, None]; ln = line[j].length; a = np.where(a - half > ln / 2, a - ln, np.where(half - a > ln / 2, a + ln, a)); o[i] = np.stack([a / 2, shapely.distance(line[j], pt) / 2], -1)
    uv[m] = o; e = .5; sl = [np.stack([(g(v[:, 0] + e, v[:, 1]) - g(v[:, 0] - e, v[:, 1])) / 2 / e, (g(v[:, 0], v[:, 1] + e) - g(v[:, 0], v[:, 1] - e)) / 2 / e], -1)[f] for g in hs]; sl = np.where(top[:, None, None], sl[1], sl[0])
    g = gloria.ground(p['region'], light); q, z, k, uv, sl, W, WM = (np.concatenate([a.reshape(-1, *g[n].shape[1:]), g[n]]) for a, n in ((q, 'xy'), (z, 'z'), (k, 'k'), (uv, 'uv'), (sl, 'slope'), (W, 'walls'), (WM, 'wk')))
    import largo; g = largo.ground(p['region'], light); q, z, k, uv, sl, W, WM = (np.concatenate([a.reshape(-1, *g[n].shape[1:]), g[n]]) for a, n in ((q, 'xy'), (z, 'z'), (k, 'k'), (uv, 'uv'), (sl, 'slope'), (W, 'walls'), (WM, 'wk')))
    np.savez_compressed(HERE / f"cache/floor{'_light' * light}.npz", xy=q, z=z, k=k, uv=uv, slope=sl, walls=W, wk=WM, labels=LABELS); np.savez_compressed(HERE / 'cache/height.npz', z=np.array(H, 'f4'), upper=np.array(UPPER.exterior.coords), wall=WALL, stair=STAIR, corner=[X0, Y0, STEP])
    if light: return print('light', len(f), 'triangles', 2 * len(W), 'walls')
    edge = shapely.get_coordinates(shapely.segmentize(p['region'].exterior, 2)); far = [g for g in edge if ROSSIO.distance(Point(g)) > 14.5 and all(LineString(v[:, :2]).distance(Point(g)) > 15 for v, _ in SEAMS) and p['houses'].distance(Point(g)) > 1.5 and p['turn'].distance(Point(g)) > .1]; far = np.array(far); d = np.abs(h(*far.T) - graded(*far.T))
    json.dump(dict(trees=[[round(x, 2), round(y, 2), round(float(h(x, y)) + KERB, 2)] for x, y in T] + largo.trees(), crossings=[[*q.coords[0], *q.coords[-1], w] for q, w in C], open={k: dict(line=a, half=b, deep=c) for k, (a, b, c) in OPEN.items()}, outline=[[round(x, 2), round(y, 2)] for x, y in unary_union([p['region'].buffer(.02), street.buffer(.02), largo.outline(p['region']).buffer(.02)]).buffer(-.02).simplify(.05).exterior.coords]), open(HERE / 'data/floor.json', 'w'))
    print('triangles', len(f), 'walls', 2 * len(W), 'trees', len(T), 'crossings', len(C), {n: int((k == i).sum()) for n, i in L.items()}); print('off the simple city at the open edge, at most', d.max().round(3), 'steepest', np.abs(sl).max().round(3)); assert d.max() < .05, far[d.argmax()]; e = max(np.abs(h(*v[:, :2].T) + up - v[:, 2]).max() for v, up in SEAMS); print('off the seam with Sao Domingos, at most', e.round(3)); assert e < .05
    if '--draw' in sys.argv:
        from PIL import Image, ImageDraw
        s = 6; im = Image.new('RGB', ((X1 - X0) * s, (Y1 - Y0) * s), 'white'); d = ImageDraw.Draw(im); col = dict(asphalt='#666', sett='#988070', field='#e6dcc4', maze='#a99', dark='#333', kerb='#c96', wide='#fff', pit='#630', ring='#0a0', paint='#fff', grass='#4a4', ribbon='#cc8', ship='#88c', slab='#fe8')
        for a, b in zip(q, k): d.polygon([((x - X0) * s, (Y1 - y) * s) for x, y in a], fill=col[LABELS[b]])
        for w in W: d.line([((x - X0) * s, (Y1 - y) * s) for x, y in (w[0][:2], w[3][:2])], fill='#00f')
        im.save(HERE / 'cache/floor.png')
    for n, (x, y) in dict(station_s=(-84.5, 84.5), station_mid=(-90.5, 105.8), station_n=(-96.9, 127.3), theatre_w=(-35.5, 112), theatre_n=(0, 130), obelisk=(-125, 262), eden=(-157, 232), foz_n=(-189, 333), condes=(-70, 362)).items(): print(n, 'mine', round(float(h(x, y)), 2), 'simple city', round(float(graded(np.array([x]), np.array([y]))[0]), 2))
if __name__ == '__main__': main(); main(True)
