# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every floor of the place -> cache/floors.npz (T triangles, M material, uv), read by build.py and rows.py.   $U parts/cebolas/floors.py
Streets: the simple city's own triangles inside our outline (no gap at the border). The square of 2018 south of Rua da Alfandega (a tilted plane, a sunken yard, two stairs, car park stair and ramp): own surface from the laser, cut into them."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from scipy import ndimage as nd
from study import HERE, X0, Y0, STEP, scan, at
from simple import ground
import passages
O = json.loads((HERE / 'data/osm.json').read_text()); WAY = {w['id']: Polygon(w['p']) for w in O['ways'] if w['closed']}; REL = {str(r['id']): r['p'] for r in O['areas']}
OUT = Polygon(json.loads((HERE / 'data/outline.json').read_text())['outline']); HOUSES = unary_union([p.buffer(0) for k, p in WAY.items() if f'w{k}' in json.loads((HERE / 'data/outline.json').read_text())['houses']])
GAP = Polygon([(159.7, -653.9), (169.27, -656.65), (166.4, -662), (166.0, -785.), (159.7, -785.)]); HOUSES = HOUSES.union(GAP); STUB = Polygon([(159.7, -653.6), (169.4, -656.45), (169.4, -652.), (159.7, -652.)]); BUILT = HOUSES.union(Polygon(REL['r1388352'][0]).buffer(0)).difference(STUB)      # on the map the ministry runs on here; comercio's model ends at x 159.7, ours began at 166
# ---- the square, from laser profiles (docs in NOTES.md)
INPI, OLD = WAY[983756108].buffer(0), unary_union([WAY[96595218], WAY[96595221]]).buffer(0)      # office with the round corner, low old hall
HOLE = Polygon([(335.1, -756.1), (352.7, -757.7), (352.6, -764.4), (335.1, -763.0)])             # car park stair; the hole itself
PIT = Polygon([(337.2, -758.6), (351.5, -759.9), (351.3, -763.2), (337.0, -762.0)])
RAMP = Polygon([(323.6, -775.4), (326.7, -775.8), (325.6, -797.9), (322.4, -797.5)])
YARD = Polygon([(389.4, -763.0), (392.8, -763.0), (392.8, -761.4), (410.1, -762.3), (418.0, -760.8), (430.2, -763.5), (441.0, -764.0), (441.0, -758.6), (447.0, -758.6), (448.1, -764.8), (441.6, -766.1), (391.9, -776.5)])
STAIR_W, STAIR_E = Polygon([(389.4, -763.0), (392.8, -763.0), (392.8, -770.4), (390.8, -770.4)]), Polygon([(441.0, -752.2), (447.25, -752.2), (447.05, -760.2), (441.0, -760.2)])
SQ = Polygon([(322.4, -702.6), (335.5, -706.4), (376.6, -718.5), (384.9, -721.0), (382.5, -728.9), (389.2, -762.9), (391.9, -776.5), (441.6, -766.1), (448.1, -764.8), (447.0, -758.6), (447.6, -739.2), (470, -745.5), (500, -753.2), (500, -770.6), (395.0, -791.9), (326.6, -805.6), (326.0, -798.2), (316.0, -797.2), (319.8, -733.4), (321.6, -726.4)])
STAIR_E = STAIR_E.difference(INPI); STAIR_E = max(getattr(STAIR_E, 'geoms', [STAIR_E]), key=lambda g: g.area); BANK = Polygon([(409.5, -752), (418, -752), (418, -760.8), (410.1, -762.3), (409.5, -762.3)]).difference(unary_union([INPI, OLD]))      # end of the lane between hall and office, above the yard
YARD = YARD.difference(unary_union([INPI, OLD])); YARD = max(getattr(YARD, 'geoms', [YARD]), key=lambda g: g.area)
SQ = SQ.union(unary_union([SQ, YARD, STAIR_W]).buffer(.25, join_style=2).buffer(-.25, join_style=2).difference(unary_union([YARD, STAIR_W])).intersection(box(388, -777, 393, -763)))      # no strip of old ground left between the lawn and the yard's west wall
LAWN = unary_union([Polygon(REL['r13218833'][0], REL['r13218833'][1:]), WAY[852790300].buffer(0), WAY[702182562].buffer(0)]); PLAY = unary_union([WAY[702182573], WAY[702182572], WAY[983756113]])
G = scan('ground').astype(float)
def smooth(mask, s=3.):
    yy, xx = np.mgrid[0:G.shape[0], 0:G.shape[1]]; m = shapely.contains_xy(mask, X0 + xx*STEP, Y0 + yy*STEP).astype(float); g = np.where(np.isnan(G), 0, G); a, b = nd.gaussian_filter(g*m, s), nd.gaussian_filter(m, s); z = np.where(b > 1e-3, a/np.maximum(b, 1e-9), np.nan); i = nd.distance_transform_edt(np.isnan(z), return_distances=False, return_indices=True); return z[tuple(i)]
FLAT = smooth(SQ.difference(unary_union([HOLE.buffer(1), RAMP.buffer(.8)])).buffer(-.9))
EDGE = json.loads((HERE.parents[0] / 'river/quay/edge.json').read_text())['dock']['border']; DOCK = LineString([q[:2] for q in EDGE])
# neighbours with their own floor cut exactly at the line: there we cut too. Elsewhere the simple city goes on, which drops whole triangles by their middle point
EXACT = unary_union([LineString([(500, -690), (500, -830)]), DOCK, LineString([(357.9, -871.4), (343.1, -859), (330, -855), (330, -812), (161, -806), (138, -806)]), LineString([(166, -644.22), (177, -647.6), (183, -649.27), (183, -647.37), (212.8, -656.2), (213, -657.6)])]).buffer(.06)
T0, K0 = ground(); c = T0.mean(1); own = shapely.contains_xy(OUT, c[:, 0], c[:, 1]); tri0 = shapely.polygons(T0[:, :, :2]); own |= shapely.intersects(tri0, OUT) & shapely.intersects(tri0, EXACT); own &= T0[:, :, 2].min(1) > -7.6; T0, K0 = T0[own], K0[own]; CUT = unary_union([SQ, YARD, STAIR_E, STAIR_W]).buffer(0)
up0 = np.abs(np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0])); up0 = up0[:, 2] > .3*np.linalg.norm(up0, axis=1) + 1e-12; TREE0 = shapely.STRtree([Polygon(t[:, :2]) for t in T0[up0]]); TU = T0[up0]
def plane(t, x, y): a, b, c = t; k = np.linalg.solve(np.array([[b[0]-a[0], c[0]-a[0]], [b[1]-a[1], c[1]-a[1]]]), np.array([x - a[0], y - a[1]])); return a[2] + k[0]*(b[2]-a[2]) + k[1]*(c[2]-a[2])
def city(x, y):
    p = Point(x, y); i = TREE0.query(p, 'intersects'); i = [j for j in i if TREE0.geometries[j].area > 1e-5] or [TREE0.nearest(p)]; return max(plane(TU[j], x, y) if TREE0.geometries[j].area > 1e-5 else TU[j][:, 2].mean() for j in i)
SOFT = LineString([(322.4, -702.6), (335.5, -706.4), (376.6, -718.5), (384.9, -721.0)]), LineString([(447.6, -752), (447.6, -739.2), (470, -745.5), (500, -753.2), (500, -770.6)])      # here people walk on into the street: our surface runs up to the city's
def square_z(x, y):
    z = float(at(FLAT, x, y)); p = Point(x, y)
    for s in SOFT:
        d = s.distance(p)
        if d < 5: q = s.interpolate(s.project(p)); q = (q.x, q.y) if q.x < 499.9 else (499.9, q.y); z += (1 - d/5)*(city(*q) - float(at(FLAT, *q)))
    return z
def dock_z(x, y, z):
    """The last 5 m before the river team's line come down (or up) to their paving."""
    p = Point(x, y); d = DOCK.distance(p)
    if d >= 5: return z
    l = DOCK.project(p); at_ = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(EDGE)[:, :2], axis=0).T))]; return z + (1 - d/5)*min(1, CORNER.distance(p)/1.)*(float(np.interp(l, at_, np.array(EDGE)[:, 2])) - z)
CORNER = LineString([(330, -812), (330, -855), (343.1, -859), (357.9, -871.4)])      # line shared with sul_sueste: we follow their edge (their laser heights; agreed 23 December, they do not follow ours), over 4 m
_f = HERE.parent / 'sul_sueste/cache/ground.npz'; SUL = np.load(_f)['edge'] if _f.exists() else np.zeros((0, 3)); SUL = SUL[[CORNER.distance(Point(*q[:2])) < .02 for q in SUL]] if len(SUL) else SUL
def corner_z(x, y, z):
    p = Point(x, y); d = CORNER.distance(p)
    if d >= 4 or not len(SUL): return z
    q = CORNER.interpolate(CORNER.project(p)); r = np.hypot(SUL[:, 0] - q.x, SUL[:, 1] - q.y); i = np.argsort(r)[:2]; w = 1/(r[i] + 1e-6); return z + (1 - d/4)*(float((SUL[i, 2]*w).sum()/w.sum()) - z)
PEAK = unary_union([Point(*SUL[i, :2]).buffer(1.5) for i in range(1, len(SUL) - 1) if abs(SUL[i, 2] - (SUL[i - 1, 2] + SUL[i + 1, 2])/2) > .1 and math.dist(SUL[i - 1, :2], SUL[i + 1, :2]) < 6])      # single high or low points of their edge: small pieces round them, or our floor cuts across
RAILS = LineString([(168.7, -643.9), (165.5, -645.4), (161.9, -646.1)]).buffer(1., cap_style=2).union(Polygon([(165.5, -645.4), (168.7, -643.9), (170.2, -643.9), (170.2, -647), (165.5, -647)])).intersection(OUT); LOW = -6.27      # corner of Fanqueiros: the tram runs over the pavement's edge, so the roadway reaches 1 m to its north and the pavement's tip south of it is gone
def yard_z(x, y): return -9.15 - .35*min(max((x - 395)/45, 0), 1)
T, M = [], []
def add(poly, z, mat, cell=4.):
    """A polygon as a floor: cut into cells, each cell triangulated, so that heights follow the ground."""
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type != 'Polygon' or g.area < 1e-3: continue
        a, b, c, d = g.bounds
        for i in range(math.floor(a/cell), math.ceil(c/cell)):
            for j in range(math.floor(b/cell), math.ceil(d/cell)):
                q = g.intersection(box(i*cell, j*cell, (i + 1)*cell, (j + 1)*cell))
                for r in getattr(q, 'geoms', [q]):
                    if r.geom_type != 'Polygon' or r.area < 1e-4: continue
                    for t in shapely.constrained_delaunay_triangles(r).geoms:
                        p = shapely.geometry.polygon.orient(t).exterior.coords[:3]; T.append([[x, y, z(x, y)] for x, y in p]); M.append(mat)
def wall(a, b, z0, z1, mat):      # vertical, seen from the left of a -> b
    a0, b0, a1, b1 = [*a, z0(*a)], [*b, z0(*b)], [*a, z1(*a)], [*b, z1(*b)]; T.extend([[a0, b1, b0], [a0, a1, b1]]); M.extend([mat]*2)
def edge(line, z0, z1, mat, step=4.):
    n = max(1, math.ceil(line.length/step)); p = [line.interpolate(i/n, normalized=True).coords[0] for i in range(n + 1)]; [wall(p[i], p[i + 1], z0, z1, mat) for i in range(n)]
FLIGHTS = []      # first and last piece of each flight
def stairs(poly, a, b, za, zb, mat='step', deep=10.):
    """Steps from a to b (middle line), across the whole polygon; treads flat, risers closed."""
    n = round(abs(zb - za)/.165); a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([-d[1], d[0]]); first = len(T)
    for i in range(n):
        q = [a + d*L*i/n + o*deep, a + d*L*(i + 1)/n + o*deep, a + d*L*(i + 1)/n - o*deep, a + d*L*i/n - o*deep]; g = poly.intersection(Polygon(q)); z = za + (zb - za)*(i + 1)/n; add(g, lambda x, y: z, mat, 50.); r = poly.intersection(LineString([a + d*L*i/n + o*deep, a + d*L*i/n - o*deep]))
        if i and r.geom_type == 'LineString' and r.length > .1: p, q = r.coords[0], r.coords[-1]; z0 = z - (zb - za)/n; lo, hi = min(z, z0), max(z, z0); p, q = (p, q) if zb < za else (q, p); wall(p, q, lambda x, y: lo, lambda x, y: hi, mat)
    FLIGHTS.append((first, len(T)))
def close(region, seg=.5):
    """Upright walls wherever two floors of ours meet at different heights inside region: seen from the lower side, a little deeper than the lower floor. Nothing on the other side and no house there: counted as open."""
    A = np.array(T, float); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); flat = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; A, own = A[flat], np.nonzero(flat)[0]; flight = np.full(len(T), -1); [flight.__setitem__(slice(*f), k) for k, f in enumerate(FLIGHTS)]; flight = flight[own]; P = shapely.polygons(A[:, :, :2]); tree = shapely.STRtree(P); prep = shapely.prepared.prep(region); built = unary_union([BUILT, INPI, OLD]).buffer(.25); open_, k = [], 0
    for i in tree.query(region, 'intersects'):
        c = shapely.geometry.polygon.orient(P[i]).exterior.coords
        for a, b in zip(c, c[1:]):
            L = math.dist(a, b)
            if L < .02: continue
            o = ((b[1] - a[1])/L, (a[0] - b[0])/L); m = max(1, math.ceil(L/seg)); Q = [(a[0] + (b[0] - a[0])*j/m, a[1] + (b[1] - a[1])*j/m) for j in range(m + 1)]; run = []
            for p, q in zip(Q, Q[1:]):
                for far in (.02, .06, .15, .4):      # past hairline slivers
                    s = Point((p[0] + q[0])/2 + o[0]*far, (p[1] + q[1])/2 + o[1]*far); j = [j for j in tree.query(s, 'intersects') if j != i and P[j].area > 1e-5]
                    if j: break
                if not prep.contains(s): continue
                if not j: built.contains(s) or not OUT.buffer(-.05).contains(s) or open_.append((round(s.x, 1), round(s.y, 1))); continue
                j = max(j, key=lambda j: plane(A[j], s.x, s.y))
                if run and run[-1][2] == j and run[-1][1] == p: run[-1][1] = q
                else: run.append([p, q, j])
            for p, q, j in run:      # one wall as long as the same floor lies beside it
                if flight[i] == flight[j] >= 0: continue      # stairs() closes its own risers, but not the one to the landing
                up, low = (lambda x, y, t=A[i]: plane(t, x, y)), (lambda x, y, t=A[j]: plane(t, x, y))
                if max(up(*p) - low(*p), up(*q) - low(*q)) > .004: wall(q, p, lambda x, y: min(low(x, y), up(x, y)) - .2, up, 'wallstone'); k += 1
    print('walls between heights:', k, 'open:', sorted(set(open_))[:40]); return open_
def dock_edges():
    """Our border on the river team's line, piece by piece, for near.js, which lays a coping from our edge to the ground beyond. side: which hand of a -> b is the water; z: our edge where nothing is found."""
    l = shapely.line_merge(OUT.boundary.intersection(DOCK.buffer(.05))); l = max(getattr(l, 'geoms', [l]), key=lambda g: g.length).simplify(.03); c = [[round(v, 2) for v in q] for q in l.coords]
    e = [[*p, *q] for p, q in zip(c, c[1:]) if math.dist(p, q) > .1]; a, b, x, y = max(e, key=lambda q: math.dist(q[:2], q[2:])); L = math.dist((a, b), (x, y)); wet = OUT.contains(Point((a + x)/2 + (y - b)/L*.3, (b + y)/2 + (a - x)/L*.3))
    return dict(edges=e, side=-1 if wet else 1, z=-6.74)
def main():
    names = dict(asphalt='asphalt', sett='sett', lane='sett', tram='sett', tram_up='sett', stone='kerb', pavement='cubes', path='cubes', square='granite', green='soil', steps='step', block='yard', pool='yard'); raised = []
    PASSES = unary_union([Polygon(p['c']) for p in passages.PASS.values()]); CUT = unary_union([globals()['CUT'], BUILT.buffer(-.3, join_style=2).simplify(.2).difference(PASSES)]); cut = shapely.prepared.prep(CUT)      # no street inside the houses: shop rooms are open to the eye
    for t, k in zip(T0, K0):
        p = Polygon(t[:, :2]); k = names[str(k)]
        if t[:, 2].max() > LOW + .05 and p.distance(RAILS) < 1.5:
            if p.area > 1e-6: g = p.intersection(OUT); add(g.intersection(RAILS), lambda x, y: LOW, 'sett'); add(g.difference(RAILS), lambda x, y, t=t: plane(t, x, y), k, 1000.); raised.append(g); continue
            l = shapely.MultiPoint(t[:, :2]).convex_hull      # an upright kerb: a line from above
            if l.intersection(RAILS.buffer(.05)).length > .5*l.length or not OUT.buffer(.02).contains(l.centroid): continue
        if p.area > 1e-6 and p.intersects(EXACT):
            inside = OUT.contains(Point(*p.centroid.coords[0])); q = p.intersection(OUT) if not inside else p.difference(p.difference(OUT).intersection(EXACT.buffer(12))) if not OUT.contains(p) else p; q = q.difference(CUT); far_ = q.difference(unary_union([DOCK.buffer(6), CORNER.buffer(5)])); z = lambda x, y, t=t: plane(t, x, y); add(far_, z, k, 1000.); f = lambda x, y: corner_z(x, y, dock_z(x, y, z(x, y))); add(q.intersection(DOCK.buffer(6)).difference(CORNER.buffer(5)), f, k, 6.); add(q.intersection(CORNER.buffer(5)).difference(PEAK), f, k, 3.); add(q.intersection(CORNER.buffer(5)).intersection(PEAK), f, k, .75); continue
        if p.area > 1e-6 and min(p.distance(DOCK), p.distance(CORNER) + 1) < 5: q = p.difference(CUT); f = lambda x, y, t=t: corner_z(x, y, dock_z(x, y, plane(t, x, y))); add(q.difference(CORNER.buffer(4)), f, k, 6.); add(q.intersection(CORNER.buffer(4)).difference(PEAK), f, k, 3.); add(q.intersection(CORNER.buffer(4)).intersection(PEAK), f, k, .75); continue
        if p.area > 1e-6 and p.intersects(PASSES) and p.intersection(PASSES).area > 1e-4: add(p.difference(PASSES).difference(CUT), lambda x, y, t=t: plane(t, x, y), k, 1000.); continue
        if p.area < 1e-6:
            if not CUT.contains(p.centroid if p.length else Point(*t[0, :2])): T.append(t.tolist()); M.append(k)
        elif not cut.intersects(p): T.append(t.tolist()); M.append(k)
        elif not cut.contains(p): add(p.difference(CUT), lambda x, y, t=t: plane(t, x, y), k, 1000.)
    ring = shapely.geometry.polygon.orient(RAILS).exterior.coords; high = unary_union(raised).difference(RAILS).buffer(-.01).buffer(.012)      # its new kerb, only where pavement is left beside it
    for a, b in zip(ring, ring[1:]):
        for g in getattr(q := LineString([a, b]).intersection(high), 'geoms', [q]):
            if g.geom_type == 'LineString' and g.length > .05: c = g.coords if np.dot(np.subtract(g.coords[-1], g.coords[0]), np.subtract(b, a)) > 0 else g.coords[::-1]; edge(LineString(c), lambda x, y: LOW, lambda x, y: LOW + .13, 'kerb')
    edge(LineString([(177, -647.6), (166.2, -644.28)]), lambda x, y: LOW - .05, lambda x, y: LOW + .015, 'sett')      # Fanqueiros' road lies 1 to 2 cm higher: no light under its edge
    passages.floor(lambda p, k: (T.append([list(map(float, q)) for q in p]), M.append(k)), lambda a, b, z0, z1: wall(a, b, lambda x, y: z0, lambda x, y: z1, 'step'))
    top = SQ.intersection(OUT).difference(unary_union([PIT, RAMP, YARD, STAIR_E, STAIR_W, INPI, OLD])); add(top.difference(LAWN), square_z, 'square'); add(top.intersection(LAWN.difference(PLAY)), square_z, 'soil'); add(top.intersection(LAWN.intersection(PLAY)), square_z, 'square')
    add(YARD.difference(unary_union([STAIR_E, STAIR_W])), yard_z, 'square')
    head = lambda y, *xs: float(np.mean([city(x, y) for x in xs])); stairs(STAIR_W, (391, -763.0), (391, -770.4), head(-762.8, 389.8, 391, 392.4), yard_z(391, -770)); stairs(STAIR_E, (445, -752.2), (445, -760.2), head(-752., 441.4, 443, 445, 446.8), yard_z(445, -760))
    stairs(PIT, (336.9, -760.3), (351.7, -761.7), square_z(337, -760), -9.2); add(RAMP, lambda x, y: -6.5 - 1.45*min(max((-797.5 - y)/-21.5, 0), 1), 'sett', 2.)
    skirt = shapely.geometry.polygon.orient(SQ).exterior; n = int(skirt.length/2.)
    for i in range(n):      # 40 cm down along the whole border: closes hair cracks against the city's triangles
        a, b = (skirt.interpolate(j/n, normalized=True).coords[0] for j in (i, i + 1)); wall(b, a, lambda x, y: square_z(x, y) - (1.9 if y < -804.6 + .2*(x - 326.6) else .9), square_z, 'wallstone')
    have = unary_union([Polygon(q) for q in np.array(T, float)[:, :, :2] if Polygon(q).area > 1e-5]).buffer(.01); miss = OUT.difference(unary_union([have, BUILT, INPI, OLD])).buffer(-.02).buffer(.02)
    V = np.array(T, float).reshape(-1, 3); low = lambda x, y: float(V[np.argmin((V[:, 0] - x)**2 + (V[:, 1] - y)**2), 2]); bank = miss.intersection(BANK); add(bank, city, 'yard'); rest = miss.difference(bank.buffer(.02))      # slivers at house walls: on with the floor next to them
    print('lane end', round(bank.area, 1), 'm2, slivers', round(rest.area, 2), 'm2, widest', round(max((2*g.area/g.length for g in getattr(rest, 'geoms', [rest]) if g.area > .02), default=0), 2)); add(rest, low, 'sett', 50.)
    crack = box(440.5, -753, 448.5, -748).difference(unary_union([Polygon(q) for q in np.array(T, float)[:, :, :2] if Polygon(q).area > 1e-5] + [INPI, OLD])).buffer(.006); add(crack, low, 'granite', 50.)      # hair crack above the east stair
    left = close(unary_union([SQ, YARD, STAIR_E, STAIR_W, RAMP, PIT, BANK]).buffer(.5)); assert not left, 'floor ends in the air'      # round the holes, the yard, the stairs
    A = np.array(T, float); K = np.array(M, dtype='<U10'); m = A.mean(1); K[((K == 'yard') | (K == 'sett') & (A[:, :, 2].min(1) > -6.22)) & (m[:, 0] < 170) & (m[:, 1] > -657) & shapely.contains_xy(STUB.buffer(.3), m[:, 0], m[:, 1])] = 'cubes'      # pavement before the ministry's west end
    K[(K == 'cubes') & (A[:, :, 1].mean(1) < -.2*(A[:, :, 0].mean(1) - 330) - 822) | (K == 'granite') & (A[:, :, 1].mean(1) < -807 + .2*(A[:, :, 0].mean(1) - 326.6)) & (A[:, :, 0].mean(1) > 330)] = 'sett'      # dock front: basalt setts, as terreiro_do_trigo goes on
    K[(K == 'asphalt') & (A[:, :, 1].mean(1) > -.29*(A[:, :, 0].mean(1) - 322) - 706) & (A[:, :, 0].mean(1) < 480)] = 'sett'; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-6; A, K, n = A[ok], K[ok], n[ok]/L[ok][:, None]; down = n[:, 2] < -.3; A[down] = A[down][:, ::-1]
    way = np.array([1, -.275])/np.hypot(1, .275); e = np.array([-way[1], way[0]]); p = A[:, :, :2]; uv = np.stack([p @ way, p @ e], -1); flat = np.abs(n[:, 2]) > .3; side = np.c_[-n[:, 1], n[:, 0]]; side /= np.maximum(np.linalg.norm(side, axis=1), 1e-9)[:, None]; uv[~flat] = np.stack([np.einsum('nkj,nj->nk', p, side), A[:, :, 2]], -1)[~flat]
    road = K == 'sett'; uv[road & flat] = uv[road & flat][:, :, ::-1]      # rows run across a road, along the square
    inner = RAILS.buffer(-.05); left = [i for i in np.nonzero(A[:, :, 2].max(1) > LOW + .06)[0] if (g := shapely.MultiPoint(A[i, :, :2]).convex_hull).distance(inner) == 0]; assert not left, ('something still stands in the road by the rails', A[left[:3]].round(2).tolist())
    (HERE / 'data/open.json').write_text(json.dumps(dock_edges()) + '\n')
    np.savez_compressed(HERE / 'cache/floors.npz', T=A.astype('f4'), M=K, uv=uv.astype('f4')); import collections; print(len(A), 'triangles', dict(collections.Counter(K.tolist())))
if __name__ == '__main__': main()
