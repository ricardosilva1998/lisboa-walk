# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground: the simple city's own triangles inside the outline, cut along the real pavings -> cache/floors.npz (T triangles, M material).   $U floors.py
Same surface, so the border fits to the millimetre. Only the fountain's basin is dug out (photo 8: 1.2 m below the pavement)."""
import json, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from kit import tri
from study import HERE
import simple
O = json.loads((HERE / 'data/osm.json').read_text()); PLACE = json.loads((HERE / 'data/outline.json').read_text()); OUT = Polygon(PLACE['outline']); W = {w['id']: w for w in O['ways']}
BASE = dict(asphalt='asphalt', lane='sett', sett='sett', path='calcada', pavement='calcada', square='basalt', quay='slab', green='lawn', block='yard', stone='kerb', steps='kerb', pool='water')
def way(end): k = [w for i, w in W.items() if str(i).endswith(str(end))]; assert len(k) == 1, (end, [w['id'] for w in k]); return k[0]['p']
BASIN = Polygon([(667.9, -702.9), (687.4, -694.1), (688.6, -696.8), (669.1, -705.6)]); BASIN_Z = -8.0      # in front of the fountain, 2.95 m wide
ROAD = LineString([(500, -788), (590, -768), (690, -736), (762, -703), (841, -672), (902, -645), (1100, -598)])
sys.path.insert(0, str(HERE.parents[0] / 'ground/orders')); import trigo_stairs as STAIRS      # covered stairs up to the higher street, delivered by the ground team (ORDERS.md)
DOCK = Polygon(way(4159)).buffer(0); SHELL = Polygon([(1008.24, -735.76), (987.73, -684.01), (889.27, -723.04), (909.76, -774.91)]); DOCK_Z = -6.85; GALLERY = LineString([(743, -853), (1018, -772), (1115.3, -709.7), (1230, -635)])      # the old dock keeps its upright stone wall (photo 67); the simple city lets the ground slide into the water
def dock(T):
    """New level rim round the dock, 6 m wide, meeting the old surface; walls and bed down to -12. The river session fills it (their water stands at -10)."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); T, n = T[ok], n[ok]; tree = shapely.STRtree([Polygon(t[:, :2]) for t in T]); hole = DOCK.buffer(6, join_style='mitre'); rim = shapely.segmentize(hole.difference(DOCK), 2.); edge = DOCK.exterior
    def z(x, y):
        p = Point(x, y)
        if edge.distance(p) < .3: return DOCK_Z
        i = tree.query(p, 'intersects'); return max([T[k][0, 2] - (n[k][0]*(x - T[k][0, 0]) + n[k][1]*(y - T[k][0, 1]))/n[k][2] for k in i], default=DOCK_Z)
    t, m = [], []
    for q in tri(rim): t.append(np.c_[q, [z(*v) for v in q]]); m.append('basalt')
    quad = lambda a, b, z0, z1, k: (t.extend([np.array([(*a, z0), (*b, z0), (*b, z1)]), np.array([(*a, z0), (*b, z1), (*a, z1)])]), m.extend([k, k]))
    c = np.array(shapely.geometry.polygon.orient(DOCK).exterior.coords); o = np.array(shapely.segmentize(shapely.geometry.polygon.orient(hole), 2.).exterior.coords)
    for a, b in zip(c, c[1:]): quad(b, a, -12., DOCK_Z, 'blocks')
    for a, b in zip(o, o[1:]): t.extend([np.array([(*a, z(*a) - .25), (*b, z(*b) - .25), (*b, z(*b))]), np.array([(*a, z(*a) - .25), (*b, z(*b)), (*a, z(*a))])]); m.extend(['kerb', 'kerb'])      # hides hair cracks at the seam
    for q in tri(DOCK): t.append(np.c_[q, [-12.]*3]); m.append('blocks')
    return hole, t, m
PARK = Polygon([(500.3, -733), (520.6, -733), (521.2, -740), (522.6, -751), (524.2, -762), (501.5, -762)]); RAMPS = [((509.85, -737.84, -6.66), (513.01, -753.61, -9.1)), ((518.38, -752.62, -6.66), (515.22, -736.85, -9.1))]; HALF = 2.2      # car park under Campo das Cebolas: map 702182563 and ...64, depths from the laser; the simple city smears them into a pit
def ramps(T):
    """Level paving with two sloped lanes in it; walls and tunnel mouths stand in marks.py."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); T, n = T[ok], n[ok]; tree = shapely.STRtree(shapely.polygons(T[:, :, :2])); lanes = [LineString([a[:2], b[:2]]).buffer(HALF, cap_style='flat') for a, b in RAMPS]; edge = shapely.segmentize(PARK, 1.5); t, m = [], []
    def z(x, y):
        if edge.exterior.distance(Point(x, y)) > .01: return -6.66
        i = tree.query(Point(x, y), 'intersects'); return max([T[k][0, 2] - (n[k][0]*(x - T[k][0, 0]) + n[k][1]*(y - T[k][0, 1]))/n[k][2] for k in i], default=-6.66)
    inner = PARK.buffer(-1.2, join_style='mitre')
    for p in (edge.difference(inner), inner.difference(unary_union(lanes))):
        for q in tri(p): t.append(np.c_[q, [z(*v) for v in q]]); m.append('basalt')
    for (a, b), l in zip(RAMPS, lanes):
        a, b = np.array(a), np.array(b); d = (b - a)[:2]; L2 = d @ d
        for q in tri(l): t.append(np.c_[q, a[2] + (q - a[:2]) @ d/L2*(b[2] - a[2])]); m.append('asphalt')
    return t, m
EDGE = json.loads((HERE.parents[0] / 'river/quay/edge.json').read_text()); LINES = [EDGE[k]['border'] for k in ('dock', 'mole_east', 'cruise')]; LINES.append([p for l in LINES[:2] for p in l if p[:2] in ([650.15, -851.27], [674.28, -853.35])]); assert len(LINES[3]) == 2; FILLED = [0.]      # the last line joins dock and mole across the foot of the east mole (river session)
def quay():      # the part of our outline that is the river session's line
    l = shapely.union_all([LineString([p[:2] for p in l]) for l in LINES]).buffer(.05); return OUT.exterior.intersection(l)
def level(xy):
    """Paving height on the river's line nearest to each point."""
    s = [(np.array(a), np.array(b)) for l in LINES for a, b in zip(l, l[1:])]; best = np.full(len(xy), 1e9); z = np.zeros(len(xy))
    for a, b in s: d = b[:2] - a[:2]; t = np.clip((xy - a[:2]) @ d/(d @ d), 0, 1); e = np.linalg.norm(xy - a[:2] - t[:, None]*d, axis=1); n = e < best; best[n] = e[n]; z[n] = (a[2] + t*(b[2] - a[2]))[n]
    return z
def stairs(t, m):
    """STAIRS.floor lays its strip back only from x 500 on: what lies west of that stays out of its hands."""
    west, east, W_ = box(480, -740, 500, -700), box(500, -740, 520, -700), ([], []); E_ = ([], [])
    for q, k in zip(t, m):
        if q[:, 0].min() >= 500 or not -740 < q[:, 1].mean() < -700: E_[0].append(q); E_[1].append(k); continue
        n = np.cross(q[1] - q[0], q[2] - q[0]); p = Polygon(q[:, :2])
        if q[:, 0].max() <= 500 or abs(n[2]) < .05*np.linalg.norm(n): W_[0].append(q); W_[1].append(k); continue
        for side, to in ((west, W_), (east, E_)):
            for v in tri(p.intersection(side)): to[0].append(np.array([[x, y, q[0, 2] - (n[0]*(x - q[0, 0]) + n[1]*(y - q[0, 1]))/n[2]] for x, y in v])); to[1].append(k)
    a, b = STAIRS.floor(*E_); return a + W_[0], b + W_[1]
DIP = box(496, -727.5, 516, -714)
def corner(t, m):
    """The heap the laser smeared before house 96595169 comes down to the square, west of x 501.3, and meets Campo das Cebolas; the stairs' upright faces look at whoever walks up."""
    c = Polygon(json.loads((HERE.parents[0] / 'cebolas/place.json').read_text())['outline']).exterior.intersection(box(480, -728, 498.0, -722.05)); A, D, O_ = STAIRS.A, STAIRS.D, STAIRS.OUT; zone = Polygon([A - D*4 - O_*.1, A + D*4.2 - O_*.1, A + D*4.2 + O_*5, A - D*4 + O_*5]).difference(Polygon(STAIRS.P.PASS['Postigo do Lavradio']['c'])); way = Polygon(STAIRS.P.PASS['Postigo do Lavradio']['c']).buffer(.05); inside = Polygon([A, A + D*17, A + D*17 - O_*5, A - O_*5]).difference(way); T, M = list(t), list(m); t.clear(); m.clear()
    def give(q, k, n=5):
        if n and max(np.hypot(*(q[i] - q[i - 1])[:2]) for i in range(3)) > .7: i = max(range(3), key=lambda i: np.hypot(*(q[i] - q[i - 1])[:2])); p = (q[i] + q[i - 1])/2; e = q[(i + 1) % 3]; give(np.array([p, q[i], e]), k, n - 1); give(np.array([q[i - 1], p, e]), k, n - 1); return
        t.append(q); m.append(k)
    def lower(q, k):
        if not Polygon(q[:, :2]).intersects(zone) or q[:, 2].max() < -6.49: t.append(q); m.append(k); return
        i = len(t); give(np.array(q, float), k, 9)
        for j in range(i, len(t)):
            for v in t[j]:
                if zone.buffer(.01).contains(Point(v[:2])): v[2] += min(0., -6.5 - v[2])*min(1., c.distance(Point(v[:2]))/.8)
    for q, k in zip(T, M):
        n = np.cross(q[1] - q[0], q[2] - q[0]); p = Polygon(q[:, :2]) if abs(n[2]) > .05*np.linalg.norm(n) else None
        if p is None: t.append(q[::-1] if n[:2] @ O_ < 0 and way.contains(Point(q[:, :2].mean(0))) else q); m.append(k); continue
        if q[:, 2].max() > -6.55 and p.intersection(inside).area > 1e-4:      # the bank must not show through the shop windows: flat under the house, cut once, not in small pieces
            h = lambda x, y: q[0, 2] - (n[0]*(x - q[0, 0]) + n[1]*(y - q[0, 1]))/n[2]
            for v in tri(p.intersection(inside)): t.append(np.array([[x, y, -6.55] for x, y in v])); m.append(k)
            rest = [np.array([[x, y, h(x, y)] for x, y in v]) for v in tri(p.difference(inside))]
        else: rest = [q]
        for q in rest: lower(q, k)
    B = shapely.union_all([Polygon(q[:, :2]) for q, k in zip(t, m) if k == 'basalt' and Polygon(q[:, :2]).intersects(DIP) and Polygon(q[:, :2]).area > 1e-6], grid_size=.001)      # the laser's trough of 10 cm in the pavement before the house, filled up to 6 cm
    old = list(zip(t, m)); t.clear(); m.clear()
    for q, k in old:
        if k != 'basalt' or not Polygon(q[:, :2]).intersects(DIP) or q[:, 2].min() > -6.545: t.append(q); m.append(k); continue
        i = len(t); give(np.array(q, float), k, 9)
        for j in range(i, len(t)):
            for v in t[j]: p = Point(v[:2]); v[2] += max(0., -6.545 - v[2])*min(1., B.boundary.distance(p)/.6, DIP.exterior.distance(p)/2.5)*DIP.contains(p)
def fill(miss, t, m):
    """Ground the simple city does not have (east of about x 1080), from the laser."""
    from scipy.ndimage import median_filter; from study import scan, at
    g = median_filter(np.nan_to_num(scan('ground'), nan=-6.7), 9); tree = shapely.STRtree([Polygon(q[:, :2]) for q in t]); n0 = len(t)
    def z(x, y):
        for i in tree.query(Point(x, y).buffer(.05), 'intersects'):
            q = t[i]; n = np.cross(q[1] - q[0], q[2] - q[0])
            if abs(n[2]) > .05*np.linalg.norm(n) and m[i] != 'kerb': return q[0, 2] - (n[0]*(x - q[0, 0]) + n[1]*(y - q[0, 1]))/n[2]
        return float(np.clip(at(g, x, y), -7.4, -5.5))
    new = []
    for p in getattr(miss, 'geoms', [miss]):
        if p.geom_type != 'Polygon' or p.area < .3: continue
        x0, y0, x1, y1 = p.bounds
        for cx in np.arange(x0 // 4*4, x1, 4):
            for cy in np.arange(y0 // 4*4, y1, 4):
                for q in getattr(c := p.intersection(box(cx, cy, cx + 4, cy + 4)), 'geoms', [c]):
                    if q.geom_type == 'Polygon' and q.area > .01: FILLED[0] += q.area; new += [np.c_[k, [z(*v) for v in k]] for k in tri(q)]
    t.extend(new); m.extend(['slab' if Point(k.mean(0)[:2]).distance(LineString([p[:2] for p in LINES[2]])) < 45 else 'basalt' for k in new]); print('filled from the laser:', round(FILLED[0]), 'm2 in', len(t) - n0, 'triangles, z', *(np.array(new)[..., 2].min().round(2), np.array(new)[..., 2].max().round(2)) if new else '')
def kerb():
    """Line one metre beyond the river road's south kerb: everything north of it stays asphalt, the promenade starts behind it."""
    T, K = simple.ground(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1); road = shapely.STRtree(shapely.polygons(T[up & np.isin(K, ['asphalt', 'lane'])][:, :, :2])); out = []
    for s in np.arange(0, ROAD.length, 4.):
        p, q = (np.array(ROAD.interpolate(v).coords[0]) for v in (max(s - 3, 0), min(s + 3, ROAD.length))); d = (q - p)/np.hypot(*(q - p)); o = np.array([d[1], -d[0]]); p = np.array(ROAD.interpolate(s).coords[0])
        w = next((k for k in np.arange(1, 14.5, .25) if not len(road.query(Point(*(p + o*k)), 'intersects'))), None); out.append([p, o, w])
    at = [i for i, q in enumerate(out) if q[2] is not None]; w = np.interp(range(len(out)), at, [out[i][2] for i in at]); print('road, middle to south kerb:', w.min(), w.max(), len(out) - len(at), 'openings bridged')
    return [tuple(p + o*(v + 1)) for (p, o, _), v in zip(out, w)]
def zones():
    """(polygon, base kinds it changes, new material), first match wins."""
    cyc = unary_union([LineString(way(k)).buffer(1.45, cap_style='flat') for k in (678703066, 906947635)]); south = Polygon([*kerb(), (1160, -606), (1160, -900), (500, -900)])
    chaf = Polygon([(830, -560), (896, -560), (896, -600), (830, -600)]); trigo = Polygon([(695, -655), (725, -655), (725, -688), (695, -688)])
    return [(cyc, {'square', 'pavement', 'asphalt', 'quay', 'sett', 'stone'}, 'cycle'), (south, {'asphalt', 'sett'}, 'basalt'), (chaf, {'square'}, 'sett'), (trigo, {'square'}, 'calcada'), (LineString([(740, -854), (1018, -772), (1075, -736)]).buffer(5), {'stone'}, 'slab')]
def main():
    T, K = simple.ground()      # above -4 m south of y -735 or along the gallery: the city's own block of the raised walkway, which marks.py models
    c = T.mean(1); flat = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > .05*np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); QUAY = quay(); s = np.where(flat, shapely.intersects(shapely.polygons(T[:, :, :2]), OUT), shapely.contains_xy(OUT, c[:, 0], c[:, 1]) & (shapely.distance(shapely.points(c[:, :2]), QUAY) > 3)) & ~(((c[:, 1] < -735) | (shapely.distance(shapely.points(c[:, :2]), GALLERY) < 12)) & (c[:, 2] > -4)); T, K = T[s], K[s]; hole, dt, dm = dock(T); pt, pm = ramps(T); dt += pt; dm += pm; hole = hole.union(PARK); Z = zones(); assert all(z.is_valid for z, *_ in Z); basin = BASIN.union(hole); S = OUT.difference(basin); shapely.prepare(S); t_out, m_out = [], []
    def give(t, m):
        if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 2e-4: t_out.append(t); m_out.append(m)
    for t, k in zip(T, K):
        n = np.cross(t[1] - t[0], t[2] - t[0]); up = abs(n[2]) > .05*np.linalg.norm(n); p = Polygon(t[:, :2]); m = BASE[k]
        if not up and hole.intersects(p): continue
        if not up: give(t, 'kerb' if k != 'quay' else 'blocks'); continue
        hit = [(z, m2) for z, ks, m2 in Z if k in ks and z.intersects(p)]
        if not hit and S.contains(p): give(t, m); continue
        a = n[0]/n[2], n[1]/n[2]; h = lambda x, y: t[0, 2] - a[0]*(x - t[0, 0]) - a[1]*(y - t[0, 1]); rest = shapely.union_all([g for g in shapely.get_parts(p.intersection(S)) if g.area > 1e-9])
        for z, m2 in hit + [(rest, m)]:
            part = rest.intersection(z); rest = shapely.union_all([g for g in shapely.get_parts(rest.difference(z)) if g.area > 1e-9])      # surfaces only: a line left over stops the next cut
            for q in tri(part): give(np.c_[q, [h(*v) for v in q]], m2)
    fill(OUT.difference(shapely.union_all([Polygon(t[:, :2]) for t, m in zip(t_out, m_out) if m != 'kerb' or abs(np.cross(t[1] - t[0], t[2] - t[0])[2]) > 1e-6], grid_size=.001)).difference(basin.buffer(.05)), t_out, m_out)
    cut = np.array(t_out); t_out += dt; m_out += dm; t_out, m_out = stairs(t_out, m_out); corner(t_out, m_out); old = T; T, M = np.array(t_out), np.array(m_out); q = T.reshape(-1, 3); d = shapely.distance(shapely.points(q[:, :2]), QUAY); i = d < 3; q[i, 2] += (level(q[i, :2]) - q[i, 2])*(1 - d[i]/3); np.savez_compressed(HERE / 'cache/floors.npz', T=T.astype('f4'), M=M)
    a = lambda k: np.linalg.norm(np.cross(T[M == k][:, 1] - T[M == k][:, 0], T[M == k][:, 2] - T[M == k][:, 0]), axis=1).sum()/2; print(len(T), {k: (int((M == k).sum()), round(a(k))) for k in sorted(set(M))})
    area = lambda A: shapely.area(shapely.polygons(A[:, :, :2])); n = np.cross(old[:, 1] - old[:, 0], old[:, 2] - old[:, 0]); up = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); want = shapely.area(shapely.intersection(shapely.polygons(old[up][:, :, :2]), S)).sum() + FILLED[0]; n = np.cross(cut[:, 1] - cut[:, 0], cut[:, 2] - cut[:, 0]); got = area(cut[np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1)]).sum(); print('plan area', round(got), 'of', round(want)); assert abs(got - want) < 20, 'ground lost'
_F = None
def height(x, y, top=1e9):
    """Highest of our floors at a point, None outside."""
    global _F
    if _F is None: d = np.load(HERE / 'cache/floors.npz'); T, M = d['T'].astype(float), d['M']; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); T, M, n = T[ok], M[ok], n[ok]; _F = T, M, n, shapely.STRtree([Polygon(t[:, :2]) for t in T])
    T, M, n, tree = _F; z = [(T[i][0, 2] - (n[i][0]*(x - T[i][0, 0]) + n[i][1]*(y - T[i][0, 1]))/n[i][2], M[i]) for i in tree.query(Point(x, y), 'intersects')]; z = [q for q in z if q[0] <= top]; return max(z) if z else None
if __name__ == '__main__':
    main(); print('at the fountain', height(675, -706), 'museum', height(870, -590), 'promenade', height(800, -715), 'terminal plaza', height(860, -720))
