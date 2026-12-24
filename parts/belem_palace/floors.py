# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground -> cache/floors.npz (T triangles, M material).   ../belem_river/run.sh ../belem_palace/floors.py
The simple city's own triangles, cut at our outline, so the border fits. Beside retaining walls its heights are smeared over 5 to 8 m: there the street side takes the height further out, and the sunken museum square a smooth surface through the laser points.
On top: the garden and its terrace, stairs and ramp of the museum square, the folded ramp to the footbridge of belem-river."""
import sys; sys.path[:0] = ['tools']; import guard
import json, math, pathlib
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
OUT = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); S = json.loads((HERE / 'data/shapes.json').read_text()); HOUSES = json.loads((HERE / 'data/plots.json').read_text())
KINDS = 'asphalt sett tram rail ballast tram_up steps lane square pavement path green block quay pool stone'.split()
BASE = dict(asphalt='asphalt', sett='sett', lane='asphalt', rail='asphalt', ballast='asphalt', square='calcada', pavement='calcada', path='calcada', green='lawn', block='calcada', quay='calcada', stone='kerb', steps='calcada', tram='tram', tram_up='tram', pool='water')
ring = lambda k: Polygon(S[k]['rings'][0]).buffer(0)
MUSEUM = ring('r5363219').buffer(-1)      # floats: one walks under it
PARK = ring('w19647778').buffer(1.5)      # Jardim Afonso de Albuquerque: its paths are reddish sand
# the garden wall on the street, west to east, and what stands behind it
FRONT = [(-5663.8, -70.5), (-5658, -71.4), (-5614.6, -78.5), (-5607.4, -80.2), (-5567.4, -90.2), (-5561.9, -91.5), (-5538.7, -93.6), (-5518.9, -95.8)]
WEST = [(-5662.8, -66.1), (-5652.1, -15.2), (-5638.6, -16.8)]
TERRACE = [Polygon([(-5658, -71.4), (-5614.6, -78.5), (-5613.8, -73), (-5657.4, -67.1)]), Polygon([(-5607.4, -80.2), (-5567.4, -90.2), (-5565.4, -81.9), (-5562.1, -80.2), (-5606, -74.2)])]; TERRACE_Z = -2.5
GARDEN = ring('r15475181').difference(shapely.union_all(TERRACE + [ring('r15475186'), ring('r15475184')])).buffer(-.02).buffer(.02); GARDEN = max(getattr(GARDEN, 'geoms', [GARDEN]), key=lambda g: g.area); GARDEN_Z = 2.0
BAY = Polygon([(-5614.6, -78.5), (-5607.4, -80.2), (-5606, -74.2), (-5613.8, -73)])      # the fountain bay
LODGE = Polygon([(-5663.8, -70.5), (-5658, -71.4), (-5657.4, -67.1), (-5662.8, -66.1)])
BUILT = ['w138027267', 'r15475183', 'r15475185', 'r15482506', 'r15482507', 'r15482508', 'r15482509', 'r15482569', 'r15482600', 'r15482599', 'r15482568', 'r15482597', 'r15475184', 'r15482423', 'r15482424', 'r15475186']
# museum square: the sunken part, its walls in the north (retaining), stairs and ramp up to the street
N1 = [(-5503.5, -125.7), (-5498.8, -126.4), (-5468.1, -131.2), (-5468.5, -132.9), (-5460.2, -134.6), (-5461.8, -145.6), (-5453, -146.9), (-5454.4, -155.5)]
N2 = [(-5451.1, -147.2), (-5452.4, -155.9), (-5453.9, -165.7), (-5448.4, -165), (-5445.2, -166.1), (-5414.2, -176.6)]
N3 = [(-5446.1, -168.7), (-5414.8, -178.9), (-5409.5, -180.7), (-5403.9, -173.6), (-5379.5, -177.7), (-5380.8, -186.7), (-5370.8, -189.6), (-5361.5, -192.4)]
N4 = [(-5371.4, -191.8), (-5362, -194.3), (-5364, -201.6), (-5352.4, -208.1), (-5355.3, -217.4), (-5354.4, -222.5), (-5346, -226.3)]
STAIR_A = ((-5453.4, -155.7), (-5452.05, -147.05)); STAIR_B = ((-5371.1, -190.7), (-5361.75, -193.35)); SLOPE = ((-5446.6, -166.9), (-5413.6, -178))      # low end, high end
RET = [LineString(l) for l in (N1, N2, N3, N4)]; MUS = Polygon(N1 + [(-5453.4, -155.7), N2[1], N2[2], N2[3], (-5447.2, -166.9)] + N3[:-1] + [(-5371.1, -190.7)] + N4 + [(-5340, -280), (-5520, -245), (-5513, -160), (-5507, -124)]).buffer(0)
# folded ramp in the annex: three legs, map ways 1454137070 and 733760763; it ends on the deck of belem-river's footbridge
BRIDGE_END = (-5512, -170.7, -1.90); LEGS = [(-5503.9, -126.6), (-5505, -135.2), (-5509.7, -165.9), (-5503.5, -166.9), (-5498.8, -134.8), (-5506, -133.7), (-5512, -170.7)]; RAMP_W = 2.6
def normal(t): return np.cross(t[..., 1, :] - t[..., 0, :], t[..., 2, :] - t[..., 0, :])
def step(t): t = min(max(t, 0), 1); return t*t*(3 - 2*t)
_c = np.load(HERE / 'cache/city.npz'); T0, K0 = _c['T'].astype(float), np.array(KINDS)[_c['K']]
_k = (K0 == 'stone') & (T0[..., 2].max(1) > -5.35) & (np.abs(T0[..., 0].mean(1) + 5511) < 19) & (T0[..., 1].mean(1) < -124); T0, K0 = T0[~_k], K0[~_k]      # the city's own simple footbridge and ramp
_k = (np.abs(T0[..., 0].mean(1) + 5505) < 14) & (T0[..., 1].mean(1) < -126) & (T0[..., 2].max(1) > -3.5); T0, K0 = T0[~_k], K0[~_k]
_k = (K0 == 'stone') & shapely.dwithin(shapely.points(T0[..., :2].mean(1)), shapely.union_all(RET), 1.); T0, K0 = T0[~_k], K0[~_k]      # the city's own crowns of the walls that we build ourselves: paving climbed onto them
class Field:
    """Height of the city's ground at a point: the highest of the flat triangles over it."""
    def __init__(s, T): n = normal(T); ok = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); s.T, s.n = T[ok], n[ok]; s.t = shapely.STRtree(shapely.polygons(s.T[:, :, :2]))
    def __call__(s, x, y):
        i = s.t.query(Point(x, y), 'intersects')
        if not len(i): i = s.t.query_nearest(Point(x, y))
        t, n = s.T[i], s.n[i]; return float(np.max(t[:, 0, 2] - (n[:, 0]*(x - t[:, 0, 0]) + n[:, 1]*(y - t[:, 0, 1]))/n[:, 2]))
city = Field(T0)
def _fit():
    """Smooth surface of the museum square through the laser points away from walls: z = q(x, y) of second degree."""
    g = np.load(HERE / 'cache/scan.npz')['ground']; x, y = np.meshgrid(np.arange(-5780, -5299.9), np.arange(-260, 160.1)); far = shapely.union_all(RET).buffer(3); m = shapely.contains_xy(MUS.intersection(OUT).difference(far), x, y); x, y, z = x[m], y[m], g[m]; f = lambda x, y: np.stack([np.ones_like(x), (x + 5440)/50, (y + 200)/50, ((x + 5440)/50)**2, (x + 5440)*(y + 200)/2500, ((y + 200)/50)**2], -1); ok = np.isfinite(z) & (z < -5.6)
    for _ in range(4): k = np.linalg.lstsq(f(x[ok], y[ok]), z[ok], rcond=None)[0]; r = z - f(x, y) @ k; ok = np.isfinite(z) & (np.abs(r) < .22)
    print('museum square: smooth surface, middle error', round(float(np.median(np.abs(r[ok]))), 3), 'm,', round(100*ok.mean()), '% of the points kept'); return lambda x, y: float(f(np.array(x, float), np.array(y, float)) @ k)
_q = None
def square(x, y):
    global _q; _q = _q or _fit(); return _q(x, y)
EDGE = MUS.boundary.difference(shapely.union_all(RET + [Point(p) for p in (STAIR_A[0], STAIR_B[0], SLOPE[0])]).buffer(.4)).difference(shapely.union_all([Point(p).buffer(3) for p in (STAIR_A[0], STAIR_B[0], SLOPE[0])])); STREET = LineString(FRONT); COURT = LineString(WEST[:2]); LOW = [(STREET, 5.), (COURT, 4.)]
HILL = shapely.union_all(RET); RIM = OUT.exterior
def away(l, p, c, reach):
    """p moved off the line l, to the side where c lies, until it is `reach` from it."""
    a = l.interpolate(l.project(Point(p))); v = np.array(c) - np.array(l.interpolate(l.project(Point(c))).coords[0]); v /= np.linalg.norm(v) + 1e-9; return a.x + v[0]*reach, a.y + v[1]*reach
def ground(x, y, c=None):
    """Height at (x, y) for a triangle whose middle is c: at a wall the two sides differ."""
    c = c or (x, y); p, q = Point(x, y), Point(c)
    if BAY.dwithin(p, .02) or BAY.covers(q): return ground(-5611.3, -80.5)      # level with the street: the city's ground climbs to the terrace and stood in the fountain niche
    z = city(x, y); w = z
    if MUS.covers(q): w = square(x, y) + (z - square(x, y))*(1 - step(EDGE.distance(p)/8)) if EDGE.distance(p) < 8 else square(x, y)
    elif (d := HILL.distance(p)) < 4 and HILL.distance(q) < 6: far = city(*away(HILL if HILL.geom_type == 'LineString' else min(HILL.geoms, key=p.distance), (x, y), c, 4.)); w = z + (min(max(z, far), far + .2) - z)*(1 - step((d - 2)/2))      # not under the wall's foot, not over its crown: both stand in the city's ground
    else:
        for l, reach in LOW:
            if (d := l.distance(p)) < reach and not GARDEN.contains(q): w = min(z, city(*away(l, (x, y), (c[0], c[1] - 2) if l is STREET and l.distance(q) < .6 else c, reach)))      # the rim under the wall belongs to the street
    r = RIM.distance(p)
    return z + (w - z)*step(r/3) if r < 3 else w
def tri(poly):
    out = []
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type != 'Polygon' or g.area < 1e-4: continue
        for t in shapely.constrained_delaunay_triangles(g).geoms: q = np.array(t.exterior.coords)[:3]; out.append(q if np.cross([*(q[1] - q[0]), 0], [*(q[2] - q[0]), 0])[2] > 0 else q[::-1])
    return out
def ribbon(pts, w):
    """Strip along pts (x, y, z), level across, corners mitred -> triangles, left edge, right edge."""
    P = np.array(pts, float); d = np.diff(P[:, :2], axis=0); d /= np.hypot(*d.T)[:, None]; o = np.c_[-d[:, 1], d[:, 0]]; m = np.r_[o[:1], (o[:-1] + o[1:])/np.maximum(1 + (o[:-1]*o[1:]).sum(1), .5)[:, None], o[-1:]]; L, R = np.c_[P[:, :2] + m*w/2, P[:, 2]], np.c_[P[:, :2] - m*w/2, P[:, 2]]; t = []
    for a, b, c, e in zip(R, R[1:], L[1:], L): t += [(a, b, c), (a, c, e)]
    return np.array(t), L, R
def legs():
    """The folded ramp as (x, y, z) from the street to the footbridge: even fall over its whole length, landings at the turns level."""
    p = np.array(LEGS); d = np.hypot(*np.diff(p, axis=0).T); z0 = ground(*LEGS[0]) + .02; flat = np.array([1, 0, 1, 0, 1, 0]); fall = d*(1 - flat); z = z0 + np.r_[0, np.cumsum(fall)]/fall.sum()*(BRIDGE_END[2] - z0); return [(*q, float(h)) for q, h in zip(LEGS, z)]
def strip(a, b, w): d = np.subtract(b, a)/math.dist(a, b); o = np.array((-d[1], d[0]))*w/2; return Polygon([a - o, b - o, b + o, a + o])
def ways():
    """Stairs and ramp of the museum square: name -> (low end, high end, width)."""
    return {n: ((*a, square(*a) + .01), (*b, ground(*(np.array(b) + np.subtract(b, a)/math.dist(a, b)*.8)) + .01), w) for n, (a, b), w in (('stair_a', STAIR_A, 1.9), ('stair_b', STAIR_B, 1.9), ('slope', SLOPE, 2.3))}      # the top meets the ground just beyond it
def seal(T, M):
    """Upright stone where two of our surfaces meet at different heights and nothing stands between: no slit shows the sky."""
    n = normal(T); up = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); U, nu = T[up], n[up]; tree = shapely.STRtree(shapely.polygons(U[:, :, :2])); a = U.reshape(-1, 3); b = U[:, (1, 2, 0)].reshape(-1, 3); c = np.repeat(U.mean(1), 3, 0); d = b - a; L = np.hypot(d[:, 0], d[:, 1]); o = np.c_[d[:, 1], -d[:, 0]]/np.maximum(L, 1e-9)[:, None]; o *= np.where(((c - a)[:, :2]*o).sum(1) > 0, -1, 1)[:, None]
    def below(p):      # highest surface at p, nan where there is none
        i, j = tree.query(shapely.points(p), 'intersects'); z = U[j, 0, 2] - (nu[j, 0]*(p[i, 0] - U[j, 0, 0]) + nu[j, 1]*(p[i, 1] - U[j, 0, 1]))/nu[j, 2]; r = np.full(len(p), -np.inf); np.maximum.at(r, i, z); return np.where(np.isfinite(r), r, np.nan)
    e = [below(a[:, :2] + d[:, :2]*t + o*.012) for t in (.04, .5, .96)]; top = [a[:, 2] + d[:, 2]*t for t in (.04, .5, .96)]; gap = np.max([np.nan_to_num(h - z) for h, z in zip(top, e)], axis=0); ok = (L > .03) & (gap > .012) & np.isfinite(e).all(0) & ~np.repeat(np.isin(M[up], ('deck', 'steps')), 3)
    s = T[~up]; far = np.array([max(((0, 1), (1, 2), (0, 2)), key=lambda k: np.hypot(*(q[k[0]] - q[k[1]])[:2])) for q in s]); w = np.arange(len(s)); st = shapely.STRtree(shapely.linestrings(np.stack([s[w, far[:, 0], :2], s[w, far[:, 1], :2]], 1))); i, j = st.query(shapely.points(a[:, :2] + d[:, :2]*.5), 'dwithin', distance=.03); lo, hi = np.full(len(a), np.inf), np.full(len(a), -np.inf); np.minimum.at(lo, i, s[j, :, 2].min(1)); np.maximum.at(hi, i, s[j, :, 2].max(1)); ok = np.flatnonzero(ok & ~((lo < e[1] + .02) & (hi > top[1] - .02))); out = []
    for i in ok: z0, z1 = e[0][i], e[2][i]; q = [(*a[i, :2], z0 - .02), (*b[i, :2], z1 - .02), tuple(b[i]), tuple(a[i])]; out += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    print('slits closed:', len(ok), 'edges,', round(float(L[ok].sum())), 'm; higher than 30 cm:', int((gap[ok] > .3).sum())); return np.array(out)
def main():
    # the ground runs on under every building: map outlines are larger than what we draw, cutting them out left 585 m2 of holes
    W = ways(); cut = shapely.union_all([strip(a[:2], b[:2], w + .1) for a, b, w in W.values()]); built = LODGE.buffer(-.3); own = shapely.union_all(TERRACE + [GARDEN]); land = OUT.difference(shapely.union_all([cut, built, own], grid_size=.001)); shapely.prepare(land)
    n = normal(T0); up = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); c = T0.mean(1); s = np.where(up, shapely.intersects(shapely.polygons(T0[:, :, :2]), land), shapely.contains_xy(land, c[:, 0], c[:, 1])); near = shapely.union_all([HILL, STREET, COURT]).buffer(9).union(MUS); fine = shapely.union_all([HILL, STREET, COURT]).buffer(8).union(EDGE.buffer(9)); parts = [MUS, *[p for p in shapely.get_parts(shapely.union_all([STREET, COURT]).buffer(6))]]; t_out, m_out = [], []
    def give(t, m):
        if np.linalg.norm(normal(t)) > 2e-4: t_out.append(t); m_out.append(m)
    for t, k, u in zip(T0[s], K0[s], up[s]):
        m = BASE[k]; mid = t.mean(0)
        if not u:      # kerbs move with the ground below them
            if MUS.contains(Point(mid[:2])) and k in ('stone', 'steps') or k == 'steps' and near.contains(Point(mid[:2])): continue
            q = t.copy(); q[:, 2] += [ground(x, y, tuple(mid[:2])) - city(x, y) if near.contains(Point(x, y)) else 0 for x, y, z in t]; give(q, m); continue
        p = Polygon(t[:, :2]); p = p if land.contains(p) else p.intersection(land); nz = normal(t); plane = lambda x, y: t[0, 2] - (nz[0]*(x - t[0, 0]) + nz[1]*(y - t[0, 1]))/nz[2]
        if m in ('calcada',) and k in ('path',) and PARK.contains(Point(mid[:2])): m = 'sand'
        for zone in (True, False):
            q = p.intersection(MUS) if zone else p.difference(MUS); m2 = ('dark' if m in ('calcada', 'kerb', 'lawn') and k != 'green' else m) if zone else m
            if q.is_empty: continue
            if not near.intersects(q): [give(np.c_[r, [plane(*v) for v in r]], m2) for r in tri(q)]; continue
            g = 2.5 if fine.intersects(q) else 8.; x0, y0, x1, y1 = q.bounds
            for a in np.arange(x0//g*g, x1, g):
                for b in np.arange(y0//g*g, y1, g):
                    for r in tri(q.intersection(box(a, b, a + g, b + g))): c2 = tuple(r.mean(0)); give(np.c_[r, [ground(*v, c2) for v in r]], m2)
    for g, z, m in [(t, TERRACE_Z, 'sand') for t in TERRACE] + [(GARDEN, GARDEN_Z, 'lawn')]:
        for r in tri(g.intersection(OUT)): give(np.c_[r, [z]*3], m)
    for n, (a, b, w) in W.items(): [give(t, 'steps' if 'stair' in n else 'dark') for t in ribbon([a, b], w + .1)[0]]
    [give(t, 'deck') for t in ribbon(legs(), RAMP_W)[0]]
    T, M = np.array(t_out), np.array(m_out); q = seal(T, M); T, M = np.concatenate([T, q]), np.r_[M, ['seam']*len(q)]; np.savez_compressed(HERE / 'cache/floors.npz', T=T.astype('f4'), M=M); a = np.linalg.norm(normal(T), axis=1)/2; print(len(T), {k: (int((M == k).sum()), round(a[M == k].sum())) for k in sorted(set(M))})
    f = np.abs(normal(T)[:, 2])/2; g = shapely.union_all(shapely.polygons(T[f > 1e-4][:, :, :2]), grid_size=.005).union(built); hole = OUT.buffer(-.05).difference(g.buffer(.03)).buffer(-.02); print('holes', round(hole.area, 2), 'm2', [(tuple(np.round(q.centroid.coords[0], 1)), round(q.area, 2)) for q in getattr(hole, 'geoms', [hole]) if q.area > .2][:20])
_F = None
def height(x, y, top=1e9):
    """(z, material) of our highest floor not above top; None outside."""
    global _F
    if _F is None: d = np.load(HERE / 'cache/floors.npz'); T, M = d['T'].astype(float), d['M']; n = normal(T); ok = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); T, M, n = T[ok], M[ok], n[ok]; _F = T, M, n, shapely.STRtree(shapely.polygons(T[:, :, :2]))
    T, M, n, tree = _F; z = [(float(T[i, 0, 2] - (n[i, 0]*(x - T[i, 0, 0]) + n[i, 1]*(y - T[i, 0, 1]))/n[i, 2]), str(M[i])) for i in tree.query(Point(x, y), 'intersects')]; z = [q for q in z if q[0] <= top]; return max(z) if z else None
if __name__ == '__main__': main()
