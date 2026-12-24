# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quay edge, pieces 1 and 2: the Doca da Marinha with its two moles, the ferry station's edge with bank and six piers -> data/dock.json for build.py. Lines from parts/river/quay/edge.json, heights from the laser scan.
uv run -q --with shapely --with rasterio --with pyproj --with numpy --with scipy python parts/quay/plan.py"""
import glob, json, pathlib, sys
import numpy as np
from scipy.ndimage import median_filter, map_coordinates
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
from height import height
E = json.load(open(ROOT / 'parts/river/quay/edge.json')); xy = lambda l: [p[:2] for p in l]; near = lambda l, p: min(range(len(l)), key=lambda i: np.hypot(l[i][0] - p[0], l[i][1] - p[1]))
X0, X1, Y0, Y1, S = 95, 710, -965, -780, .5
X, Y = np.meshgrid(np.arange(X0, X1, S), np.arange(Y0, Y1, S)); top = np.nan_to_num(height(X.ravel(), Y.ravel())[1].reshape(X.shape), nan=-10.3)
flat = np.where((top > -7.6) & (top < -6.2), top, np.nan); fill = np.nanmedian(flat)
def smooth(a):      # paving: 3 m median of what is paving, holes (houses, water) from further round
    for n in (7, 25, 61):
        b = np.array(a); k = np.isnan(b); w = np.where(k, 0, b); from scipy.ndimage import uniform_filter; c = uniform_filter((~k).astype(float), n); m = uniform_filter(w, n) / np.maximum(c, 1e-9); a = np.where(k & (c > .02), m, b)
    return uniform_filter(median_filter(np.where(np.isnan(a), fill, a), 5), 5)
Z = smooth(flat); look = lambda a, x, y: map_coordinates(a, [(np.atleast_1d(y) - Y0) / S, (np.atleast_1d(x) - X0) / S], order=1, mode='nearest')
D, W, M = E['dock']['edge'], E['mole_west']['edge'], E['mole_east']['edge']
i0, i1, i2 = near(D, (357.9, -871.4)), near(D, (638.1, -801.1)), near(W, (461.9, -898))
border = [p for p in E['dock']['border'] if p[1] > -871.5 and p[0] > 354.8]; j = near(M, (674, -856.3)); mb = E['mole_east']['border']; jb = near(mb, (674.3, -853.4))
BORDERS = [LineString(xy(border)), LineString([border[-1][:2], mb[jb][:2], *[p[:2] for p in mb[jb + 1:]]])]; BZ = [[p[2] if p[0] > 372 else -6.75 for p in border], [border[-1][2], *[p[2] for p in mb[jb:]]]]
def z(x, y):
    h = float(look(Z, x, y)[0]); p = Point(x, y)
    for l, v in zip(BORDERS, BZ):      # on the border exactly the heights the neighbours have, 2.5 m further out the laser
        d = l.distance(p)
        if d < 2.5: s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(l.coords), axis=0).T))]; h += (float(np.interp(l.project(p), s, v)) - h) * (1 - d / 2.5)
    return round(h, 3)
# ferry station: up to the line agreed with nicola (their ground ends there); T = the wall's top edge, from the laser. Where their building stands over the bank (x > 270) the wall is the line itself
NIC = [(109.1, -825.2, -6.8), (111.5, -923.5, -6.8), (120, -920, -6.9), (136, -920, -6.9), (148, -920, -7.1), (208, -920, -7.1), (222, -920, -6.9), (270, -920, -6.9), (290, -918.4, -6.9), (304, -917, -6.9), (316, -916.5, -6.9), (328, -915.6, -6.9), (335, -915.3, -6.9), (338.5, -911.5, -6.9), (350, -910.5, -7.1)]
T = [(108.5, -926.5), (127, -926), (134, -925), (192, -925), (200, -922.7), (226, -922.4), (236, -921), (262, -921), (270, -920.02), (290, -918.42), (304, -917.02), (316, -916.52), (328, -915.62), (335.02, -915.32), (338.52, -911.52), (350.2, -910.52)]
BORDERS += [LineString(xy(NIC)), LineString([(106.1, -825.2), NIC[0][:2]])]; BZ += [[p[2] for p in NIC], [-6.79, NIC[0][2]]]; SUL = [(350, -910.5, -7.1), (350.8, -908.1, -7.12), (351.6, -905.7, -7.07), (352.4, -903.2, -6.92), (353.3, -900.8, -6.9), (354.9, -896, -6.86), (356.9, -879.6, -6.83), (357.4, -875.5, -6.75), (357.9, -871.4, -6.9)]; BORDERS.append(LineString(xy(SUL))); BZ.append([p[2] for p in SUL])      # SUL: east side of the station's ground, heights read from their floor.glb of 13:22; second line: the 3 m between Comércio's quay wall and the station's ground
station = Polygon([(106.1, -825.2), *T, *xy(NIC)[::-1]]).buffer(0)
strip = Polygon(xy(D[i0:]) + [p[:2] for p in border[::-1]]).buffer(0)
east = Polygon(xy(M) + [mb[-1][:2], *[p[:2] for p in mb[jb:-1][::-1]], border[-1][:2]]).buffer(0)
west = Polygon(xy(W) + xy(D[1:i0 + 1])).buffer(0)
# the rocky banks: rows across the line every 2 m, heights from the laser; o = metres inland of the map's line
def bank(line, o0, o1, step=2.):
    l = LineString(line); n = round(l.length / step); O = np.arange(o0, o1 + .1, 1.); rows = []
    for i in range(n + 1):
        t = l.length * i / n; a, b = l.interpolate(max(0, t - 3)), l.interpolate(min(l.length, t + 3)); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); inn = np.array([-d[1], d[0]]); p = np.array(l.interpolate(t).coords[0])
        q = p + inn * O[:, None]; h = np.minimum(look(top, q[:, 0], q[:, 1]), -6.6); h = np.maximum.accumulate(h); h[h < -10.15] = -10.3 - .35 * np.arange((h < -10.15).sum())[::-1]; rows.append([[round(float(v), 2) for v in (*a_, z_)] for a_, z_ in zip(q, h)])
    return rows
b1 = bank(xy(W[:i2 + 1]), -5, 14)
def crest(rows, lim=-7.45): return [next((p for p in r if p[2] > lim), r[-1]) for r in rows]      # where the bank meets the paving
c1 = [p[:2] for p in crest(b1)]; c1 = LineString(c1).simplify(.6)
westtop = west.difference(Polygon([*c1.coords, *xy(W[:i2 + 1])[::-1]]).buffer(.01)); westtop = max(getattr(westtop, 'geoms', [westtop]), key=lambda g: g.area)
l = LineString(T); b3 = []      # below its wall: rocks from the laser, never higher than the foot of the wall
for d in np.arange(20, l.length + .1, 3.):
    a = np.array(l.interpolate(d).coords[0]); q = a - np.array([0, 1.]) * np.arange(-.1, 12, 1.)[:, None]; h = np.minimum.accumulate(np.minimum(look(top, q[:, 0], q[:, 1]), -8.45)); k = h < -10.15; h[k] = -10.3 - .35 * np.arange(k.sum()); b3.append([[round(float(v), 2) for v in (*a_, z_)] for a_, z_ in zip(q[::-1], h[::-1])])
# a built edge is level: the laser's dips beside it (water seen past the edge) go out with a median over about 40 m; the borders keep their agreed heights
from scipy.ndimage import uniform_filter1d
LINES = [[(106.1, -825.2), *T], xy(W[i2:]) + xy(D[1:i1 + 1]), xy(M)]; level = []
for l in LINES: l = LineString(LineString(l).segmentize(4).coords); level.append((l, uniform_filter1d(median_filter(np.array([z(x, y) for x, y in l.coords]), 11, mode='nearest'), 3, mode='nearest')))
BORDERS[:0], BZ[:0] = [l for l, _ in level], [v for _, v in level]
# the moles' tops are level across: lamps, loungers and people in the laser made lumps up to 28 cm (review, 23 December), so there the height is the median 9 m around
MOLES = unary_union([station, strip, east, westtop]).intersection(unary_union([box(364, -920, 500, -879), box(530, -890, 652, -845)])).buffer(-.6); grid = np.stack(np.meshgrid(np.arange(364, 652.), np.arange(-920, -845.)), -1).reshape(-1, 2); grid = grid[[MOLES.contains(Point(p)) for p in grid]]; qz = look(Z, grid[:, 0], grid[:, 1]); MOLES = MOLES.buffer(1.5); look_ = look
def look(a, x, y): return np.array([np.median(qz[np.hypot(*(grid - (x, y)).T) < 9])]) if a is Z and np.ndim(x) == 0 and MOLES.contains(Point(x, y)) else look_(a, x, y)
STEEP = LineString([(357.9, -871.4), (355.77, -869.61)])      # the ferry station's floor rises 40 cm along the last metre of this short border: a point every 35 cm, so that edge.js can follow it (else a step of 21 cm)
def close(c): return [p for a, b in zip(c, c[1:]) for p in (LineString([a, b]).segmentize(.35).coords[:-1] if max(STEEP.distance(Point(a)), STEEP.distance(Point(b))) < .06 else [a])]
floor = unary_union([station, strip, east, westtop]).difference(Polygon([*xy(SUL), (340, -871.4), (340, -910.4)])).buffer(.02).buffer(-.02).difference(Polygon([*STEEP.coords, (353, -868), (353, -872)])); cells = []      # last cut: a corner of our paving lay 20 cm above the station's
for g in getattr(floor, 'geoms', [floor]):
    x0, y0, x1, y1 = g.bounds
    for a in np.arange(np.floor(x0 / 4) * 4, x1, 4):
        for b in np.arange(np.floor(y0 / 4) * 4, y1, 4):
            c = g.intersection(box(a, b, a + 4, b + 4))
            for q in getattr(c, 'geoms', [c]):
                if q.geom_type == 'Polygon' and q.area > .002: assert not q.interiors; cells.append([[round(x, 3), round(y, 3), z(x, y)] for x, y in close(orient(q).exterior.coords)])
walls = [[[x, y, z(x, y)] for x, y in LineString(l).segmentize(4).coords] for l in ([(106.1, -825.2), *T], xy(W[i2:]) + xy(D[1:i1 + 1]), xy(M))]; slope = [[x, y, z(x, y)] for x, y in LineString(xy(D[i1:])).segmentize(4).coords]
# the ferry's six landings, from the map's outlines: way across (start, end, width, roof over its first metres), pontoon (middle line, half width), its longer outer rim
LANDINGS = [dict(way=w, body=b, rim=r_) for w, b, r_ in (
    ([(110.0, -922.7), (87.9, -922.7), 3.4, 0], [(84.8, -925.7), (84.7, -895.6), 3.1], None), ([(131.4, -924.6), (123, -950), 3.6, 0], [(93.2, -954.7), (127.7, -952.4), 2.6], [(89.2, -958.7), (133, -956), 1.2]),
    ([(167.3, -924.9), (168.6, -947), 4.4, 0], [(152.7, -951.9), (188.3, -949.6), 3.4], [(148, -956.4), (192.6, -953.6), 1]), ([(229.7, -921.8), (231, -943.5), 5.6, 7], [(213.7, -948), (248.5, -946.1), 3.5], [(208.8, -952.9), (253.7, -950.4), 1]),
    ([(289.8, -918.4), (291, -940.3), 5.6, 9], [(273.8, -944.8), (308.7, -942.9), 3.5], [(269.2, -949.6), (314, -947.3), 1]), ([(332.2, -915.4), (342.5, -938.3), 3.4, 0], [(334.1, -942.4), (368.6, -940.6), 3.6], [(326, -947.2), (378, -944.8), .8]))]
nodes = {}; piers = []
B = np.radians(341.9)
def metres(la, lo): e, n = (lo + 9.13937) * 111320 * np.cos(np.radians(38.713798)), (la - 38.713798) * 111000; return float(e * np.cos(B) - n * np.sin(B)), float(e * np.sin(B) + n * np.cos(B))
for f in glob.glob(str(ROOT / 'far/cache/osm-*.json')):
    for e in json.load(open(f))['elements']:
        if e['type'] == 'node' and 'lat' in e: nodes[e['id']] = (e['lat'], e['lon'])
        elif e['type'] == 'way' and (e.get('tags') or {}).get('man_made') == 'pier' and 1046903846 <= e['id'] <= 1046903851: piers.append(e)
piers = {e['id']: [[round(v, 2) for v in metres(*nodes[n])] for n in e['nodes']] for e in piers}
outline = [*[list(p[:2]) for p in NIC], [354.9, -896], [357.9, -871.4], [355.77, -869.61], *[[round(a, 2), round(b, 2)] for a, b in xy(border)[1:]], *[[round(a, 2), round(b, 2)] for a, b in xy(mb[jb:])], [686, -906], [470, -915], [385, -930], [379, -950], [240, -958], [133, -961], [80, -961], [80, -894], [106, -894], [106.1, -825.2]]
assert Polygon(outline).is_valid and not Polygon(outline).contains(Point(361.5, -854.5))      # the house over the dock's corner is not ours, but the paving in front of it is: a straight line here left it to the simple city's ground, 1.8 m lower
(HERE / 'data/dock.json').write_text(json.dumps(dict(cells=cells, walls=walls, banks=[b1, b3], slope=slope, piers=piers, landings=LANDINGS, outline=outline)))
print(len(cells), 'floor cells', f'{floor.area:.0f} m2', 'z', min(p[2] for c in cells for p in c), max(p[2] for c in cells for p in c), '; walls', [f'{LineString(xy(w)).length:.0f} m' for w in walls], '; banks', [len(b) for b in (b1, b3)], '; piers', {k: len(v) for k, v in piers.items()}); print('bank rows', [p[2] for p in b1[20]], [p[2] for p in b3[60]]); print('crest', [round(LineString(xy(W[:i2 + 1])).distance(Point(p))) for p in c1.coords])
# nobody falls in: a line .75 m inside the water's edge, along the rocks at the edge of the paving; free side (left) is the land
edge = [*[LineString([p[:2] for p in w]) for w in walls], LineString(xy(D[i1:])), c1]; land = [l.offset_curve(o) for l, o in zip(edge, (.3, .75, .75, .75, .3))]
W_ = [[*map(lambda v: round(v, 2), (*a, *b)), -9, -5.4] for l in land for g in getattr(l, 'geoms', [l]) for a, b in zip(g.simplify(.05).coords, g.simplify(.05).coords[1:])]
W_ += [[*a[2:4], *b[:2], -9, -5.4] for a in W_ for b in W_ if a is not b and .05 < np.hypot(a[2] - b[0], a[3] - b[1]) < 3 and not any(c is not a and np.hypot(a[2] - c[0], a[3] - c[1]) <= .05 for c in W_)]      # no way through where two lines meet
(HERE / 'data/walk.json').write_text(json.dumps(dict(walls=W_))); print(len(W_), 'walls')
(HERE / 'place.json').write_text(json.dumps(dict(name='Cais: Sul e Sueste to Doca da Marinha', add='addQuay', outline=outline, hide=[], noCars=[outline])) + '\n')
