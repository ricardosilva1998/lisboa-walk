# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground of the Palácio da Ajuda: palace axes, heights, walls, stairs, zones, triangle net.   sh parts/ajuda/run.sh land.py -> cache/site_*.png (heights, zones, obstacles) and the self-check
z(x, y, near) is laser ground, smoothed but not across walls. Every wall on the map is a break line: beside it the height of 3 m further out on the same side counts, so terraces stay flat and walls upright. PATCH overrides it: stairs (walked as ramps), passages, courtyard."""
import sys; ROOT = '.'; sys.path[:0] = [ROOT + '/tools', ROOT + '/far', ROOT + '/parts/ajuda']; import guard
import json, pathlib, numpy as np, osm, shapely
from shapely import LineString, Point, Polygon, box
from shapely.ops import unary_union
from scipy import ndimage
HERE = pathlib.Path(__file__).resolve().parent; OX, OY, A_, B_ = -5037.8, 860.2, .277, .9609
def W(u, v): u, v = np.asarray(u, float), np.asarray(v, float); return OX + u * A_ - v * B_, OY + u * B_ + v * A_      # palace axes -> our metres
def UV(x, y): x, y = np.asarray(x) - OX, np.asarray(y) - OY; return x * A_ + y * B_, -x * B_ + y * A_
def rect(u0, u1, v0, v1): return Polygon([W(u0, v0), W(u1, v0), W(u1, v1), W(u0, v1)])
FC = 79.0                                                    # floor of forecourt, passages and courtyard
UC, STEP, ARCH = 64.65, 6.2, 4.3                             # middle axis, distance and width of the three arches
nodes, P, ids, T, L, A = osm.load('west'); O = Polygon(json.loads((HERE / 'place.json').read_text())['outline'])
PALACE = Polygon(max(A['r6053715'][1].geoms, key=lambda q: q.area).exterior if hasattr(A['r6053715'][1], 'geoms') else A['r6053715'][1].exterior)
GALO = A['w196292365'][1]
HOUSES = {k: (t, max(getattr(p, 'geoms', [p]), key=lambda q: q.area)) for k, (t, p) in A.items() if 'building' in t and O.contains(p.centroid) and k not in ('r6053715', 'w196292365') and p.area > 12 and t.get('building') not in ('roof',) and not PALACE.buffer(1).contains(p.centroid)}
COURT = rect(45.2, 84.4, 40.6, 90.05)
# --- heights -------------------------------------------------------------------------------------------------------------
X0, X1, Y0, Y1 = -5500, -4840, 765, 1100
def scan():
    f = HERE / 'cache/scan_wide.npz'
    if not f.exists():
        from height import height
        x, y = np.meshgrid(np.arange(X0, X1 + 1.), np.arange(Y0, Y1 + 1.)); g, s = height(x.ravel(), y.ravel()); np.savez_compressed(f, ground=g.reshape(x.shape).astype('f4'), top=s.reshape(x.shape).astype('f4'))
    return np.load(f)
G0, TOP = (scan()[k].astype(float) for k in ('ground', 'top'))
def smooth(g, r=4, far=2., step=.55):      # mean of the neighbours that lie at about the same height
    n, d = np.zeros_like(g), np.zeros_like(g)
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            q = np.roll(np.roll(g, i, 0), j, 1); w = np.exp(-(i * i + j * j) / (2 * far ** 2) - ((q - g) / step) ** 2 / 2); n += w * q; d += w
    return n / d
G = smooth(smooth(np.where(np.isnan(G0), np.nanmedian(G0), G0)))
def raw(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return ndimage.map_coordinates(G, [np.atleast_1d(y) - Y0, np.atleast_1d(x) - X0], order=1, mode='nearest').reshape(x.shape)
# --- stairs and other floors that are not laser ground: name -> (polygon, height function) ---------------------------------
SC, SE, SN = np.array([-5319.45, 897.05]), np.array([.9574, -.2887]), np.array([.2887, .9574])      # great stair of the garden: s along the terrace wall, t towards the hill
def ST(x, y): d = np.stack([np.asarray(x) - SC[0], np.asarray(y) - SC[1]], -1); return d @ SE, d @ SN
def st(s, t): return SC[0] + SE[0] * s + SN[0] * t, SC[1] + SE[1] * s + SN[1] * t
_x, _y = np.meshgrid(np.arange(X0, X1 + 1.), np.arange(Y0, Y1 + 1.)); _s, _t = ST(_x, _y); _m = np.abs(_s) < 15      # the laser's heights of the stair itself do not belong to the ground beside it
G = np.where(_m & (_t > -11) & (_t < 2.95), raw(*st(np.clip(_s, -15, 15), -11.)) , np.where(_m & (_t >= 2.95) & (_t < 6.5), raw(*st(np.clip(_s, -15, 15), 6.5)), G))
LOW, HIGH = float(raw(*st(0, -9))), float(raw(*st(0, 6.5)))
def great(x, y):      # flight up to the middle landing, two flights along the wall, landings at the ends, two flights back to the middle
    s, t = ST(x, y); a = np.abs(s); h = (HIGH - LOW) / 3; low = LOW + h * np.clip((t + 6.64) / 3.64, 0, 1) + h * np.clip((a - 1.95) / 3.9, 0, 1); up = LOW + 2 * h + h * np.clip((5.85 - a) / 3.95, 0, 1); return np.where(t < 0, low, up)
def flight(i, width, grow=.0, z=None):
    """A straight stair of the map as a ramp between the ground at its two ends."""
    p = np.array(L[i].coords); a, b = p[0], p[-1]; d = (b - a) / np.hypot(*(b - a)); a, b = a - d * grow, b + d * grow; n = np.array([-d[1], d[0]]) * width / 2; za, zb = z or (float(raw(*(a - d * 2.5))), float(raw(*(b + d * 2.5)))); l = np.hypot(*(b - a))
    return Polygon([a - n, b - n, b + n, a + n]), lambda x, y: za + (zb - za) * np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / l, 0, 1), (a, b, za, zb, width)
FLIGHTS = {'garden west': flight(632833528, 2.6), 'garden east': flight(633011711, 2.6, .4), 'garden gate': flight(633015299, 3.), 'greenhouse': flight(633009131, 2.2), 'largo': flight(832959266, 3., .3), 'damas west': flight(1148579424, 1.6), 'damas east': flight(888686404, 1.6)}
_w = np.stack(UV(*np.array(L[1361925147].coords).T), 1)[::-1]      # the broad stair up to the museum's square: three flights between the wing and the retaining wall, heights from the laser
MUSEUM = Polygon([W(-.6, 112.66), W(19.95, 112.66), W(19.95, np.interp(19.95, *_w.T) - .25), W(-.2, np.interp(-.2, *_w.T) - .25), W(-.6, 122.)]); MU = np.array([(.5, 72.5), (5., 74.7), (8., 74.9), (13.5, 77.2), (14.5, 77.3), (19., 79.45)])
DOOR_W = float(raw(*W(UC, 112.5)))                           # ground before the arches of the west wing
lane = lambda k, v0, v1, g=0.: rect(UC + k * STEP - ARCH / 2 - g, UC + k * STEP + ARCH / 2 + g, v0, v1)
PATCH = {'court': (COURT, lambda x, y: np.full(np.shape(x), FC)), 'hall': (unary_union([rect(53.9, 75.4, 1.0, 14.0)] + [lane(k, v0, v1, g) for k in (-1, 0, 1) for v0, v1, g in ((-.25, 1.01, 0), (13.99, 40.65, 0))]), lambda x, y: np.full(np.shape(x), FC)),
         'west hall': (unary_union([lane(k, 90., 108.4) for k in (-1, 0, 1)]), lambda x, y: FC + (DOOR_W - FC) * np.clip((UV(x, y)[1] - 92) / 15, 0, 1)),
         'great stair': (unary_union([Polygon([st(*q) for q in ((-2.05, -6.64), (2.05, -6.64), (2.05, -3), (8.4, -3), (8.9, 0), (8.9, 2.95), (-8.9, 2.95), (-8.9, 0), (-8.4, -3), (-2.05, -3))])]), great), 'museum': (MUSEUM, lambda x, y: np.interp(UV(x, y)[0], *MU.T)), **{k: v[:2] for k, v in FLIGHTS.items()}}
STAIRS = unary_union([g for k, (g, h) in PATCH.items() if k not in ('court', 'hall', 'west hall')]); INSIDE = unary_union([PATCH[k][0] for k in ('court', 'hall', 'west hall')])
# --- walls: line, height of its top above the higher side -----------------------------------------------------------------
FEET = unary_union([l for i, l in L.items() if T.get(i, {}).get('highway') in ('footway', 'path', 'service', 'steps', 'pedestrian') and l.intersects(O)])
GATES = unary_union([q.buffer(1.6) for i, l in L.items() if T.get(i, {}).get('barrier') in ('wall', 'retaining_wall') and l.intersects(O) for q in shapely.get_parts(l.intersection(FEET)) if q.geom_type == 'Point'])      # a mapped path through a wall: a gate, 3.2 m wide
DAMAS = {888686401, 888686402, 888686407, 888686398}         # high walls round the hill side
WALLS = {i: (g, 2.3 if i in DAMAS else 1.05) for i, l in L.items() if T.get(i, {}).get('barrier') in ('wall', 'retaining_wall') and l.intersects(O.buffer(.6)) and i not in (579539786, 633012609, 633012613, 633012614) and not (g := l.intersection(O.buffer(.4)).difference(STAIRS.buffer(.02)).difference(PALACE.buffer(.4)).difference(GATES)).is_empty and g.length > 2.5}
SIDE = O.exterior.intersection(box(-5169, 895, -5148, 951))      # west edge of the Calcada: a retaining wall the laser smears over 3 m
WALLS['calcada'] = (SIDE.intersection(box(-5169, 903, -5148, 933.5)), 1.05)
BUILT = unary_union([PALACE, GALO] + [p for t, p in HOUSES.values()])
BREAKS = [q for g, _ in WALLS.values() for q in getattr(g, 'geoms', [g])]; BR = np.array([*BREAKS, SIDE], object); TREE = shapely.STRtree(BR); EDGE = [PALACE.exterior, GALO.exterior]; KEEP = 3.
def apart(x, y, mx=None, my=None):
    """Moves points away from walls, 3 m on their own side. mx, my: the middle of the triangle they belong to, which says the side for points on the wall itself."""
    x, y = np.array(x, float), np.array(y, float); mx, my = (x, y) if mx is None else (mx, my)
    for _ in range(3):
        p = shapely.points(x, y); i, k = TREE.query(p, predicate='dwithin', distance=KEEP - .01)
        if not len(i): break
        l = BR[k]; d = shapely.distance(p[i], l); o = np.lexsort((d, i)); i, l, d = i[o], l[o], d[o]; f = np.r_[True, i[1:] != i[:-1]]; i, l, d = i[f], l[f], d[f]
        w = shapely.line_interpolate_point(l, shapely.line_locate_point(l, p[i])); wx, wy = shapely.get_x(w), shapely.get_y(w); ax, ay = x[i] - wx, y[i] - wy; on = d < .3; q = shapely.points(np.asarray(mx)[i], np.asarray(my)[i]); w2 = shapely.line_interpolate_point(l, shapely.line_locate_point(l, q))
        ax, ay = np.where(on, np.asarray(mx)[i] - shapely.get_x(w2), ax), np.where(on, np.asarray(my)[i] - shapely.get_y(w2), ay); n = np.hypot(ax, ay) + 1e-9; x[i], y[i] = wx + ax / n * KEEP, wy + ay / n * KEEP
    for e in EDGE:      # the laser mixes a palace's foot with its roof: ground 2.5 m before the wall counts
        p = shapely.points(x, y); d = shapely.distance(p, e); i = np.nonzero((d < 2.5) | shapely.contains(Polygon(e), p))[0]
        if len(i): w = shapely.line_interpolate_point(e, shapely.line_locate_point(e, p[i])); c = Polygon(e).buffer(2.5).exterior; q = shapely.line_interpolate_point(c, shapely.line_locate_point(c, w)); x[i], y[i] = shapely.get_x(q), shapely.get_y(q)
    return x, y
PORCH = [(W(UC, -.2), FC), (W(UC - 6, -.2), FC), (W(UC + 6, -.2), FC), (W(UC, 108.4), DOOR_W), (W(UC - 6, 108.4), DOOR_W), (W(UC + 6, 108.4), DOOR_W)]
def city():
    """Ground of the simple city round us as the walk shows it: triangles (n, 3, 3) out of far/tiles. Not far/cache/mesh.npz: that is the far session's last trial, which may never go in."""
    f, src = HERE / 'cache/city_ground.npy', pathlib.Path(ROOT) / 'far/data/index.json'
    if not f.exists() or f.stat().st_mtime < src.stat().st_mtime:
        import importlib.util; m = importlib.util.spec_from_file_location('city_tiles', ROOT + '/parts/cais_do_sodre/tiles.py'); t = importlib.util.module_from_spec(m); m.loader.exec_module(t); q = t.read((X0 - 20, Y0 - 20, X1 + 20, Y1 + 20))[0]
        c = q.mean(1); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); s = np.linalg.norm(n, axis=1); np.save(f, q[(np.abs(n[:, 2]) > .6 * s) & (c[:, 0] > X0 - 20) & (c[:, 0] < X1 + 20) & (c[:, 1] > Y0 - 20) & (c[:, 1] < Y1 + 20)])
    return np.load(f)
CT = city(); CTREE = shapely.STRtree(shapely.polygons(CT[..., :2]))
def town(x, y, near):
    """Height of the simple city's floor at points, the one nearest to `near`; nan where there is none."""
    x, y, near = (np.atleast_1d(np.asarray(a, float)) for a in (x, y, near)); out = np.full(len(x), np.nan); i, t = CTREE.query(shapely.points(x, y), predicate='intersects'); a, b, c = CT[t, 0], CT[t, 1], CT[t, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); ok = np.abs(D) > 1e-9; i, a, b, c, D = i[ok], a[ok], b[ok], c[ok], D[ok]
    rx, ry = x[i] - a[:, 0], y[i] - a[:, 1]; u = (rx * (c[:, 1] - a[:, 1]) - ry * (c[:, 0] - a[:, 0])) / D; v = ((b[:, 0] - a[:, 0]) * ry - (b[:, 1] - a[:, 1]) * rx) / D; h = a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2])
    for k, q in zip(i, h):
        if np.isnan(out[k]) or abs(q - near[k]) < abs(out[k] - near[k]): out[k] = q
    return out
# --- the border: open where neither a wall nor a house stands on it --------------------------------------------------------
SHUT = unary_union([l.buffer(1.) for i, l in L.items() if T.get(i, {}).get('barrier') in ('wall', 'retaining_wall') and l.distance(O.exterior) < 1.5] + [p.buffer(1.) for t, p in A.values() if 'building' in t and p.distance(O.exterior) < 1.5] + [WALLS['calcada'][0].buffer(1.)])
def border():
    """[(a, b, open)] round the outline, counter-clockwise."""
    ring = shapely.get_coordinates(shapely.segmentize(shapely.geometry.polygon.orient(O, 1.).exterior, 4.)); out = []
    for a, b in zip(ring, ring[1:]): m = (a + b) / 2; z = float(raw(*m)); q = (b - a) / (np.hypot(*(b - a)) + 1e-9); c, c1 = town(*np.array([m, m + 1.2 * np.array([q[1], -q[0]])]).T, [z, z]); out.append((tuple(a), tuple(b), not SHUT.contains(Point(m)) and not np.isnan(c + c1) and abs(c - z) < 1.6))
    return out
BORDER = border(); OPEN = [(a, b) for a, b, o in BORDER if o]; OPENS = unary_union([LineString(s) for s in OPEN]); RIM = np.array([shapely.get_coordinates(shapely.segmentize(LineString(s), 1.))[:-1] for s in OPEN], object); RIM = np.concatenate([r for r in RIM]).astype(float); RIMZ = town(*RIM.T, raw(*RIM.T)); RIMZ = np.where(np.isnan(RIMZ), raw(*RIM.T), RIMZ)
from scipy.spatial import cKDTree; RK = cKDTree(RIM)
def z(x, y, mx=None, my=None):
    x, y = np.asarray(x, float), np.asarray(y, float); s = x.shape; x, y = x.ravel(), y.ravel(); m = (None, None) if mx is None else (np.asarray(mx, float).ravel(), np.asarray(my, float).ravel()); h = raw(*apart(x, y, *m))
    for (px, py), t in PORCH: w = np.clip(1.6 - np.hypot(x - px, y - py) / 5, 0, 1); w = w * w * (3 - 2 * w); h = h + (t - h) * w
    d, k = RK.query(np.c_[x, y]); w = np.clip(1 - d / 8, 0, 1); w = w * w * (3 - 2 * w); dz = RIMZ[k] - h; h = h + np.where(np.abs(dz) < 2, dz * w, 0)      # to the simple city's floor over the last 8 m
    return h.reshape(s)
# --- zones: what lies where, first wins ------------------------------------------------------------------------------------
GARDEN = A['r8800175'][1]
def ways(kinds, inside=None): return [(i, l.intersection(O)) for i, l in L.items() if T.get(i, {}).get('highway') in kinds and l.intersects(O) and (inside is None or l.centroid.within(inside))]
CALCADA = unary_union([L[i] for i in (628706439, 183184352)]); RING = (-4951.6, 901.1)
def zones(fine):
    """[(name, polygon, material, raise)]"""
    road = CALCADA.buffer(3.7, cap_style='flat').intersection(O); damas = Polygon([(-5139, 1083), (-5141, 1019), (-5127, 1016), (-5122.4, 1036), (-5029, 1009), (-5026, 1031), (-5077, 1047)])
    set_ = unary_union([l.buffer(3.3 if T[i]['highway'] == 'residential' else 2.4) for i, l in ways(('residential', 'service')) if not l.within(GARDEN.buffer(3)) and l.distance(damas) > 1 and l.centroid.x > -5110] + [Point(RING).buffer(13.).difference(Point(RING).buffer(6.4)), rect(UC - 9.5, UC + 8.5, -60, -9)]).difference(BUILT.buffer(1.4)).difference(STAIRS).intersection(O); wing = unary_union([rect(20, 125, 108, 125), rect(-10, 24, 112, 125)]).intersection(O).difference(road.buffer(.1))
    foot = unary_union([l.buffer(1.4) for i, l in ways(('footway', 'pedestrian', 'steps')) if not l.within(GARDEN.buffer(2))]).intersection(O); front = rect(-1, 129, -9, 2.4).intersection(O); pave = unary_union([road.buffer(2.6), set_.buffer(1.9)]).intersection(O).difference(unary_union([road, set_, rect(UC - 13, UC + 13, -58, -9)]))      # the approach is as wide as the portico and has no pavements (photo 18)
    stripes = unary_union([rect(UC - .5 + 1.3 * i - .325, UC - .5 + 1.3 * i + .325, -58, -33) for i in range(-6, 7)]).intersection(set_)
    q = [('stairs', STAIRS, 'aj_stone', 0.), ('court', COURT, 'aj_court', 0.), ('halls', INSIDE, 'aj_flag', 0.), ('statue', Point(RING).buffer(5.2), 'aj_stone', 0.)]
    q += beds() if fine else [('beds', unary_union([hedges(), *[g for n, g, m, up in beds() if n != 'water']]).buffer(1.2).buffer(-1.2).simplify(.8), 'aj_grass', 0.)]
    earth = unary_union([GARDEN.buffer(.5), Polygon([(-5232, 779), (-5205, 795), (-5176, 850), (-5164, 880), (-5177, 893), (-5197, 908), (-5222, 905), (-5230, 850)]).difference(road.buffer(2.7)), damas]).intersection(O)
    return [(n, g.buffer(0), m, up) for n, g, m, up in q + [('road', road, 'aj_road', -.08), *([('stripe', stripes, 'aj_field', -.08)] if fine else []), ('sett', set_, 'aj_sett', -.08), ('pave', pave.difference(earth), 'aj_field', 0.), ('front', front, 'aj_field', 0.), ('wing', wing, 'aj_field', 0.), ('parking', Polygon([(-4944, 1034), (-4960, 937), (-4906, 912), (-4902, 912), (-4884, 996), (-4891, 1028)]).intersection(O), 'aj_park', 0.), ('foot', foot.difference(earth), 'aj_field', 0.), ('earth', earth, 'aj_earth', 0.), ('lawn', O, 'aj_grass', 0.)] if not g.is_empty]
def hedges():
    """Clipped box of the map as one shape: lines 0.7 m wide, solid areas as they are."""
    out = []
    for i, l in L.items():
        t = T.get(i, {})
        if t.get('barrier') != 'hedge' or not l.intersects(O): continue
        out.append(Polygon(l.coords).buffer(0) if t.get('area') == 'yes' and l.is_ring else l.buffer(.35, cap_style='flat', join_style='mitre'))
    g = unary_union(out).intersection(O.buffer(-.4)).difference(unary_union([BUILT.buffer(.3), STAIRS.buffer(.4), INSIDE])).difference(unary_union(BREAKS).buffer(.4)); g = shapely.set_precision(g.simplify(.06), .01); return unary_union([p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .3])
def beds():
    soil, green, water = [], [], []
    for k, (t, p) in A.items():
        if not p.intersects(O) or 'building' in t or not O.contains(p.centroid) or p.area > 2500: continue
        if t.get('natural') == 'water': water.append(p)
        elif t.get('landuse') in ('grass', 'meadow'): green.append(p)
        elif t.get('barrier') == 'hedge' or t.get('leisure') == 'garden' or t.get('natural') in ('heath', 'scrub'): soil.append(p)
    f = lambda q: shapely.set_precision(unary_union(q).intersection(O.buffer(-.4)).difference(STAIRS.buffer(.3)).difference(BUILT.buffer(.2)).buffer(0).simplify(.08), .01); return [('water', f(water), 'aj_water', -.02), ('grassbed', f(green), 'aj_grass', .03), ('bed', f(soil), 'aj_soil', .03)]
# --- the net ----------------------------------------------------------------------------------------------------------------
FLOOR = O.difference(unary_union([PALACE.difference(INSIDE), GALO] + [p for t, p in HOUSES.values()])); FLOOR = unary_union([q for q in getattr(FLOOR, 'geoms', [FLOOR]) if q.area > 3])
def net(fine):
    """Triangles over the whole floor, cut at zones, walls and stairs -> P (n, 3, 3), material index, zones, drops [(a, b, low, high)]"""
    import triangle
    Z = zones(fine); grid = 3. if fine else 9.; tol = .05 if fine else .2; lines = unary_union([FLOOR.boundary, *[q[1].boundary for q in Z], *[g.boundary for g, _ in PATCH.values()], *BREAKS, LineString([st(-8.9, 0), st(8.9, 0)]), *[LineString([st(s, a), st(s, b)]) for s in (-5.85, -1.95, 1.95, 5.85) for a, b in ((-3, 0), (0, 2.95))], LineString([st(-1.95, -3), st(1.95, -3)]), *[LineString([W(u, 112), W(u, 126)]).intersection(MUSEUM) for u in MU[:, 0]]])
    lines = shapely.set_precision(lines.intersection(O.buffer(.01)), .02).simplify(tol); lines = shapely.segmentize(unary_union(lines), 2.5 if fine else 8.); lines = shapely.MultiLineString([q for q in shapely.get_parts(lines) if q.geom_type == 'LineString'])
    c, i = shapely.get_coordinates(shapely.get_parts(lines), return_index=True); S = np.stack([c[:-1], c[1:]], 1)[i[1:] == i[:-1]]; v, I = np.unique(np.round(S.reshape(-1, 2), 2), axis=0, return_inverse=True); I = I.reshape(-1, 2); I = I[I[:, 0] != I[:, 1]]; x0, y0, x1, y1 = O.bounds
    Q = np.stack(np.meshgrid(np.arange(x0, x1, grid), np.arange(y0, y1, grid)), -1).reshape(-1, 2); Q = Q[shapely.contains_xy(FLOOR, *Q.T)]; Q = Q[shapely.distance(lines, shapely.points(Q)) > grid * .35]
    r = triangle.triangulate(dict(vertices=np.r_[v, Q], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; m = v[f].mean(1); ok = shapely.contains_xy(FLOOR, *m.T); f = f[ok]; e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; a2 = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; f = np.where((a2 < 0)[:, None], f[:, ::-1], f)[np.abs(a2) > 1e-4]; q = v[f]; m = q.mean(1)
    k = np.full(len(f), len(Z) - 1)
    for j in range(len(Z) - 1, -1, -1): shapely.prepare(Z[j][1]); k[shapely.contains_xy(Z[j][1], *m.T)] = j
    h = z(q[..., 0], q[..., 1], np.repeat(m[:, :1], 3, 1), np.repeat(m[:, 1:], 3, 1)); up = np.array([a[3] * fine for a in Z])[k]; inside = np.zeros(len(f), bool)
    for g, fn in PATCH.values(): t = shapely.contains_xy(g, *m.T); h[t] = fn(q[t][..., 0], q[t][..., 1]); inside |= t
    e, drop = {}, []
    for t, a in enumerate(f):
        for s in range(3): e[(a[s], a[(s + 1) % 3])] = (t, s)
    # corners at one point share their mean height unless a wall (or the side of a stair) lies between them
    pairs = np.array([(t, s, *e[(b, a)]) for (a, b), (t, s) in e.items() if a < b and (b, a) in e]); t, s, t2, s2 = pairs.T; same = shapely.distance(shapely.points((v[f[t, s]] + v[f[t, (s + 1) % 3]]) / 2), unary_union(BREAKS)) > .06; patch = inside[t] | inside[t2]; L_ = []
    for c, c2 in ((s, (s2 + 1) % 3), ((s + 1) % 3, s2)): ok = np.where(patch, np.abs(h[t, c] - h[t2, c2]) < .25, same); L_.append(np.stack([t * 3 + c, t2 * 3 + c2], 1)[ok])
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    i, j = np.concatenate(L_).T; n, g = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(h.size, h.size)), False); h = (np.bincount(g, h.ravel()) / np.bincount(g))[g].reshape(h.shape); h += np.where(inside, 0, up)[:, None]
    for (a, b), (t, s) in e.items():      # t is the higher side
        o = e.get((b, a))
        if o is None: continue
        ha, hb, lb, la = h[t][s], h[t][(s + 1) % 3], h[o[0]][o[1]], h[o[0]][(o[1] + 1) % 3]
        if ha - la + hb - lb > (.012 if fine else .2): drop.append((*v[a], *v[b], max(ha, la), max(hb, lb), min(la, ha), min(lb, hb), k[t]))
    return np.concatenate([q, h[..., None]], -1), k, Z, np.array(drop)
if __name__ == '__main__':
    print('garden stair', round(LOW, 2), round(HIGH, 2), 'west door', round(DOOR_W, 2)); [print(f'{k:12} {f[2][2]:.2f} -> {f[2][3]:.2f}, {np.hypot(*(f[2][1] - f[2][0])):.1f} m') for k, f in FLIGHTS.items()]; print('border', round(sum(np.hypot(*np.subtract(a, b)) for a, b, _ in BORDER)), 'm, open', round(sum(np.hypot(*np.subtract(a, b)) for a, b in OPEN)))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
    COL = dict(aj_stone='#d9d4c5', aj_court='#5a5c52', aj_flag='#b9b4a6', aj_road='#77777a', aj_sett='#a39c8f', aj_field='#dcd6c8', aj_earth='#e3c9a4', aj_park='#8d8a84', aj_grass='#8aa05c', aj_soil='#8b6d4e', aj_water='#5b8fb0')
    for fine in (False, True):
        p, k, Z, D = net(fine); print('fine' if fine else 'light', len(p), 'triangles; z', p[..., 2].min().round(1), p[..., 2].max().round(1), '; drops over .25 m:', int((((D[:, 4] - D[:, 6]) + (D[:, 5] - D[:, 7])) / 2 > .25).sum()))
        f, a = plt.subplots(2, 1, figsize=(26, 26)); hill = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); hill /= np.linalg.norm(hill, axis=1)[:, None]; sh = np.clip(hill @ np.array([-.5, .5, .7]) , 0, 1)
        a[0].add_collection(PolyCollection(p[..., :2], facecolors=[COL[Z[j][2]] for j in k], edgecolors='#0003', linewidths=.15)); a[1].add_collection(PolyCollection(p[..., :2], array=p[..., 2].mean(1), cmap='turbo', edgecolors='none')); big = D[((D[:, 4] - D[:, 6]) + (D[:, 5] - D[:, 7])) / 2 > .25]; [a[0].plot(d[[0, 2]], d[[1, 3]], 'r', lw=1.2) for d in big]; [a[0].plot(*zip(*s), 'b', lw=2) for s in OPEN]
        for q in a: q.set_xlim(*O.bounds[::2]); q.set_ylim(*O.bounds[1::2]); q.set_aspect('equal'); q.grid(alpha=.2)
        f.tight_layout(); f.savefig(HERE / f"cache/site_{'fine' if fine else 'light'}.png", dpi=62); plt.close(f)
