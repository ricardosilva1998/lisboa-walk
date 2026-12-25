# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground -> cache/floors.npz (T triangles, M material).   ./run.sh floors.py
Inland the simple city's own triangles, cut at our outline (so the border fits to the millimetre), bent to the neighbours' floors at MAAT, CCB and Padrao and to the crest of the bank.
Bank of the river and of the dock: profile of parts/maat (its west end is our east end). On top: concrete heads, slipway, platforms, footbridge with stairs and ramp, ferry pier."""
import sys; sys.path[:0] = ['tools']; import guard
import json, math
import numpy as np, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from study import HERE, ROOT
sys.path.append(str(ROOT / 'parts/terreiro_do_trigo'))
from kit import tri
from neigh import field
from outline import A, BRIDGE, PONTOON, ROAD, maat
import osm
OUT = Polygon(json.loads((HERE / 'data/outline.json').read_text())); line = osm.line
KINDS = 'asphalt sett tram rail ballast tram_up steps lane square pavement path green block quay pool stone'.split()
BASE = dict(asphalt='asphalt', sett='sett', lane='asphalt', rail='ballast', ballast='ballast', square='calcada', pavement='calcada', path='calcada', green='lawn', block='calcada', quay='concrete', stone='kerb', steps='calcada', tram='asphalt', tram_up='asphalt', pool='calcada')
# crest of the bank (x, y, z, width of the slope): laser, 5 m inland of the map's coastline at the river, 3.5 m in the dock
CREST = [(-5376.18, -424.24, -6.64, 1), (-5400, -421.6, -6.86, 1), (-5465, -416, -6.9, 1), (-5543, -409.2, -6.95, 1), (-5607, -403.2, -7.0, 1), (-5668, -398, -7.0, 1), (-5800, -386.5, -7.02, 1), (-5930, -375.3, -6.97, 1), (-5986, -370.3, -7.05, 1), (-5989.8, -367.2, -7.08, .95), (-5991.2, -363, -7.08, .9), (-5990, -357.5, -7.06, .8), (-5985.5, -353.8, -7.05, .7), (-5976, -351.6, -6.95, .6), (-5959, -353.2, -6.92, .6), (-5923.6, -357, -6.86, .6), (-5921.3, -341, -6.86, .6), (-5917.6, -300, -6.75, .6), (-5913.6, -256.8, -6.85, .6), (-5930, -255.4, -6.85, .6), (-5989, -250.5, -6.8, .6)]
CREST2 = [(-6018.4, -247.0, -6.85, .6), (-6040, -244.9, -6.88, .6)]
PROFILE = [(0, 0), (.6, -.24), (3, -1.25), (5.6, -2.25), (7.5, -3.05), (9.3, -3.85), (12, -4.85)]      # distance outward, depth below the crest: parts/maat/quay.py
FUEL = Polygon([(-5989, -250.5), (-5989, -260.9), (-6010.6, -259), (-6010.9, -257.6), (-6019.2, -256.9), (-6018.4, -247)])      # quay with an upright wall under the filling station
HEADS = [([(-5607.4, -402.9), (-5608.2, -416), (-5595.2, -417.2), (-5594, -404.1)], -6.95), ([(-5543.3, -409), (-5544.1, -420), (-5531.5, -421.2), (-5530.6, -410.1)], -6.93), ([(-5478, -414.6), (-5478.9, -426.9), (-5466, -428.1), (-5464.8, -415.8)], -6.9)]      # concrete blocks of the landing stages, map
GANGWAY = (-5537.56, -420.6), (-5539.2, -434.6)      # begins at the outer edge of its concrete block, level with it
SLIP = [([(-5916, -339.6), (-5955, -336.2+-3.8)], 2.4), ([(-5917, -347.4), (-5955.6, -346.2)], 2.4)]
WATERSIDE = Polygon([(-5360, -424.7)] + [c[:2] for c in CREST] + [(-5989, -260.9), (-6010.6, -259), (-6010.9, -257.6), (-6019.2, -256.9)] + [c[:2] for c in CREST2] + [(-6060, -243), (-6060, -470), (-5360, -470)])
LAND = OUT.difference(WATERSIDE)
north, south = line(98486693), line(437655512)
PLAT_N = Polygon(north).buffer(0); PLAT_S = Polygon([(-5514.6, -273.9)] + [p for p in south[4:5]] + south[:3] + [south[3], (-5514.8, -271.3)]).convex_hull; PLAT_Z = -5.68      # laser -5.5 to -5.8; the south one reaches 4 m further west, where the stair lands
DECK = [(-5512, -170.7, -1.9), (-5521.8, -234.2, -.8), (-5525.7, -258.6, -.38), (-5527.4, -269.8, -.38), (-5531.7, -296.2, -.38)]; DECK_W = 4.
RAMP = [(-5531.7, -296.2), (-5539.5, -345.6), (-5531.6, -346.9), (-5524.8, -304.3), (-5528.6, -303.8), (-5534.7, -343.8)]; RAMP_W = 2.6
STAIRS = dict(north=((-5523.7, -259.05), (-5508.9, -262.2), PLAT_Z, 2.3), south=((-5525.4, -270.3), (-5511.5, -273.35), PLAT_Z, 2.3), car_park=((-5529.7, -296.55), (-5512.3, -299.2), None, 2.6))
ROUND = [(round(float(x), 2), round(float(y), 2)) for x, y in line(733760768)][:-1]
C = np.load(HERE / 'cache/city.npz'); N = np.load(HERE / 'cache/neigh.npz'); T0, K0 = C['T'].astype(float), np.array(KINDS)[C['K']]
raised = (K0 == 'stone') & (T0[..., 2].max(1) > -5.9) & (np.abs(T0[..., 0].mean(1) + 5525) < 40) & (T0[..., 1].mean(1) > -350); T0, K0 = T0[~raised], K0[~raised]      # the city's own simple footbridge
def normal(t): return np.cross(t[..., 1, :] - t[..., 0, :], t[..., 2, :] - t[..., 0, :])
def plane(t, x, y): n = normal(t); return t[0, 2] - (n[0]*(x - t[0, 0]) + n[1]*(y - t[0, 1]))/n[2]
city, _maat, ccb = field(np.where((normal(T0)[:, 2] < 0)[:, None, None], T0[:, ::-1], T0)), field(N['maat'].astype(float)), field(N['ccb'].astype(float))
_g = json.loads((ROOT / 'parts/padrao/walk.json').read_text())['grid']; _p = np.array(_g['cm']).reshape(_g['ny'], _g['nx'])/100
def padrao(x, y): i, j = min(max((y - _g['y0'])/_g['step'], 0), _g['ny'] - 1.001), min(max((x - _g['x0'])/_g['step'], 0), _g['nx'] - 1.001); k, l = int(i), int(j); u, v = i - k, j - l; return _p[k, l]*(1-u)*(1-v) + _p[k+1, l]*u*(1-v) + _p[k, l+1]*(1-u)*v + _p[k+1, l+1]*u*v
def step(t): t = min(max(t, 0), 1); return t*t*(3 - 2*t)
class Bend:
    """Moves heights near a line so that they meet a wanted height on it; fades out over `reach` metres."""
    def __init__(s, pts, want, have, reach, soft=True):
        l = LineString(pts); s.l, s.reach = l, reach; s.at = np.arange(0, l.length + .5, 1.); d = []
        for a in s.at: p = l.interpolate(min(a, l.length)); w, h = want(p.x, p.y, a), have(p.x, p.y); d.append(w - h if np.isfinite(w - h) else np.nan)
        d = np.array(d); ok = np.isfinite(d); assert ok.any(), pts[0]; s.d = np.interp(s.at, s.at[ok], d[ok]); s.d = np.convolve(np.pad(s.d, 2, 'edge'), np.ones(5)/5, 'valid') if soft and reach > 6 else s.d
    def __call__(s, x, y):
        p = Point(x, y); e = s.l.distance(p); return 0 if e >= s.reach else (1 - step(e/s.reach))*float(np.interp(s.l.project(p), s.at, s.d))
def below(f): return lambda x, y: f(x, y, -5) if f is not padrao else f(x, y)
def crest_z(l): c = np.array(l); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]; return lambda x, y, a: float(np.interp(a, s, c[:, 2]))
CAPS = [((-5915, -288, -5842, -372), -6.62), ((-5842, -262, -5722, -380), -6.6), ((-5700, -270, -5598, -396), -6.38), ((-5420, -300, -5345, -345), -4.4), ((-4990, -404, -4915, -450), -6.62)]      # hall roof, stage and hut that the laser took for ground
def cap(x, y): return min([z for (x0, y1, x1, y0), z in CAPS if x0 < x < x1 and y0 < y < y1], default=9)
near_city = lambda x, y: min(city(x, y, -3.5), cap(x, y)); B = [Bend([c[:2] for c in l], crest_z(l), near_city, 11) for l in (CREST, CREST2)]; f1 = lambda x, y: sum(b(x, y) for b in B)
W_LINE = [maat(-114, v) for v in np.linspace(-59.5, 44.6, 40)]; R_LINE = [maat(*q) for q in ROAD]; inside = lambda x, y: (x + .05, y - .25)      # a hand's breadth into their floor
# CCB does not stand yet, so our edge at x -6012 keeps the simple city's height. When it comes, put this first in B2's last place again: Bend([(-6012, -197.4), (-6012, -234.5)], lambda x, y, a: ccb(x - .15, y, -5), lambda x, y: near_city(x + .15, y), 6)
B2 = [Bend(W_LINE, lambda x, y, a: _maat(x + .25, y + .05, -5), lambda x, y: near_city(x - .1, y) + f1(x - .1, y), 16, soft=False), Bend([(p[0] + .02, p[1] + .35) for p in R_LINE], lambda x, y, a: _maat(x, y - .5, -5) - (.13 if x < -5124 else .02), lambda x, y: near_city(x, y) + f1(x, y), 2.6), Bend([(-6040, -232.4), (-6040, -244.8)], lambda x, y, a: padrao(x, y), lambda x, y: near_city(x + .1, y) + f1(x + .1, y), 6)]
def shift(x, y): return f1(x, y) + max((b(x, y) for b in B2), key=abs)
way = line
UNDER = Polygon([(-5528, -297), (-5521, -302), (-5528, -350), (-5543, -348), (-5536, -297)])      # below the footbridge's long ramp
STATION = Polygon([(-5556, -392), (-5514, -396), (-5513, -384), (-5555, -380)]).buffer(9)      # round the river station all is small paving (photo 1780)
def zones():
    """(polygon, kinds it changes, new material); first match wins."""
    path = lambda e, w: LineString(way(e)).buffer(w, cap_style='flat'); paved = {'block', 'pavement', 'square', 'path'}
    cyc = shapely.union_all([path(e, 1.6) for e in (1393245850, 1393245854, 907266404, 528941681, 507133712)]); garden = shapely.union_all([path(e, 1.25) for e in (702184281, 702184282, 702184283)])
    missas = Polygon(line(418053203)); c = np.array(missas.minimum_rotated_rectangle.exterior.coords)[:4]; e = [c[1] - c[0], c[2] - c[1]]; u, v = (e if np.hypot(*e[0]) > np.hypot(*e[1]) else e[::-1]); o = c[0] if np.allclose(e[0], u) else c[1]; L, W = np.hypot(*u), np.hypot(*v); u, v = u/L, v/W; o = missas.centroid.coords[0] - u*L/2 - v*W/2
    st = [LineString([o + v*a, o + v*a + u*L]).buffer(.3, cap_style='flat') for m in np.linspace(8, W - 8, 5) for a in (m - 1.6, m, m + 1.6)] + [LineString([o + u*a, o + u*a + v*W]).buffer(.3, cap_style='flat') for a in np.linspace(8, L - 8, 7)]
    dock = LineString([(-5905, -256), (-5914, -362)]).buffer(9, cap_style='flat')
    return [(shapely.union_all(st).intersection(missas), {'square', 'green', 'block'}, 'basalt'), (cyc, paved, 'cycle'), (garden, {'green'}, 'path'), (dock, {'lane'}, 'concrete')]
def ribbon(pts, w, n=1.5):
    """Triangles of a strip along pts (x, y, z): level across, corners mitred."""
    P = np.array(pts, float); d = np.diff(P[:, :2], axis=0); d /= np.hypot(*d.T)[:, None]; o = np.c_[-d[:, 1], d[:, 0]]; m = np.r_[o[:1], (o[:-1] + o[1:])/(1 + (o[:-1]*o[1:]).sum(1))[:, None], o[-1:]]; L, R = np.c_[P[:, :2] + m*w/2, P[:, 2]], np.c_[P[:, :2] - m*w/2, P[:, 2]]; t = []
    for a, b, c, e in zip(R, R[1:], L[1:], L): t += [(a, b, c), (a, c, e)]
    return np.array(t), L, R
def fall(pts, z0, z1): s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pts), axis=0).T))]; return [(*p, z0 + (z1 - z0)*q/s[-1]) for p, q in zip(pts, s)]
def bank(l, first=None, last=None):
    """Corners by distance outward: (rows of the profile, corners, 3)."""
    c = np.array(l, float); P = c[:, :2]; d = np.diff(P, axis=0); d /= np.hypot(*d.T)[:, None]; o = np.c_[-d[:, 1], d[:, 0]]; m = np.r_[o[:1], (o[:-1] + o[1:])/(1 + (o[:-1]*o[1:]).sum(1))[:, None], o[-1:]]
    for i, v in ((0, first), (-1, last)):
        if v is not None: v = np.array(v, float); m[i] = v/(v @ o[i])
    return np.stack([np.c_[P + m*c[:, 3:]*a, c[:, 2] + z] for a, z in PROFILE])
def bank_strips(l, first, last, size):
    G = bank(l, first, last)
    for i in range(len(l) - 1):
        n = max(1, round(math.dist(l[i][:2], l[i + 1][:2])/size)); w = np.linspace(0, 1, n + 1)[None, :, None]; yield G[:, i][:, None]*(1 - w) + G[:, i + 1][:, None]*w      # (rows, along, 3)
ENDS = [((-math.sin(A), -math.cos(A)), (0, -1)), ((0, -1), (0, -1))]
def main():
    c = T0.mean(1); n = normal(T0); up = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); L2 = LAND.difference(shapely.union_all([PLAT_N, PLAT_S])); shapely.prepare(L2); s = np.where(up, shapely.intersects(shapely.polygons(T0[:, :, :2]), L2), shapely.contains_xy(L2, c[:, 0], c[:, 1])); Z = zones(); t_out, m_out, k_out = [], [], []
    edge = shapely.union_all([LineString([q[:2] for q in l]) for l in (CREST, CREST2)] + [LineString(W_LINE), LineString(R_LINE), LineString([(-6012, -197), (-6012, -235)]), LineString([(-6040, -232), (-6040, -245)])]).buffer(18); shapely.prepare(edge)
    def give(t, m):
        if np.linalg.norm(normal(t)) > 2e-4: t = t.copy(); t[:, 2] = [min(z, cap(x, y)) for x, y, z in t]; t[:, 2] += [shift(*p[:2]) for p in t]; t_out.append(t); m_out.append(m)
    for t, k, u in zip(T0[s], K0[s], up[s]):
        if u and t[:, 2].max() > -6.15 and Polygon(t[:, :2]).intersects(UNDER): continue      # lumps the city's footbridge left under ours: filled level below
        if t[:, 2].max() > -3.5 and cap(*t[0, :2]) == 9: continue      # a roof or the city's own footbridge, not ground; "miss" below fills it
        m = 'lawn' if k == 'block' and -5400 < t[0, 0] < -5375 and t[0, 1] > -340 else BASE[k]
        if not u: give(t, m); continue
        p = Polygon(t[:, :2]); rest = p if L2.contains(p) else p.intersection(L2); hit = [(z, m2) for z, ks, m2 in Z if k in ks and z.intersects(p)]
        for z, m2 in hit + [(None, m)]:
            part = rest if z is None else rest.intersection(z); rest = rest if z is None else rest.difference(z)
            if edge.intersects(part):      # finer where heights bend
                x0, y0, x1, y1 = part.bounds; g = 6.
                cells = [part.intersection(box(a, b, a + g, b + g)) for a in np.arange(x0 // g*g, x1, g) for b in np.arange(y0 // g*g, y1, g)] if part.area > 4 else [part]
            else: cells = [part]
            for q in cells:
                for r in tri(q): give(np.c_[r, [plane(t, *v) for v in r]], m2)
    V = np.concatenate([t for t, m in zip(t_out, m_out) if m != 'kerb']); V = V[(V[:, 2] < -6.15) & (V[:, 2] > -7) & shapely.contains_xy(UNDER.buffer(8), V[:, 0], V[:, 1])]; k = np.linalg.lstsq(np.c_[V[:, :2] - V[0, :2], np.ones(len(V))], V[:, 2], rcond=None)[0]; o = V[0, :2].copy()
    gap = shapely.intersection(L2, UNDER.buffer(6)).difference(shapely.union_all([Polygon(t[:, :2]) for t in t_out if abs(normal(t)[2]) > 1e-6], grid_size=.001)).buffer(-.03).buffer(.05); gap = shapely.union_all([g for g in getattr(gap, 'geoms', [gap]) if g.intersects(UNDER)])
    for r in (r for g in getattr(gap, 'geoms', [gap]) for a in range(-5555, -5510, 5) for b in range(-360, -285, 5) for r in tri(g.intersection(box(a, b, a + 5, b + 5)))): t_out.append(np.c_[r, (r - o) @ k[:2] + k[2]]); m_out.append('concrete')
    # what the city's footbridge had covered: heights of the ground around it
    F = shapely.union_all([Polygon(t[:, :2]) for t in t_out if abs(normal(t)[2]) > 1e-6], grid_size=.001); miss = L2.difference(F.buffer(.02)).buffer(-.05).buffer(.09); miss = shapely.intersection(miss, L2); V = np.concatenate([t for t, m in zip(t_out, m_out) if m not in ('kerb',)]); own = np.repeat([m for m in m_out if m != 'kerb'], 3); tree = cKDTree(V[:, :2]); filled = 0; road = shapely.union_all([Polygon(t[:, :2]) for t, k in zip(T0, K0) if k in ('asphalt', 'rail', 'ballast') and abs(normal(t)[2]) > 1e-3 and abs(t[0, 0] + 5525) < 60], grid_size=.001).buffer(2.2).buffer(-2.2)
    for g in getattr(miss, 'geoms', [miss]):
        if g.geom_type != 'Polygon' or g.area < .02: continue
        filled += g.area
        for part, m in ((g.intersection(road), None), (g.difference(road), 'calcada')):
            x0, y0, x1, y1 = part.bounds if not part.is_empty else (0, 0, 0, 0)
            for a in np.arange(x0 // 5*5, x1, 5):
                for b in np.arange(y0 // 5*5, y1, 5):
                    for r in tri(part.intersection(box(a, b, a + 5, b + 5))):
                        d, i = tree.query(r, 6); w = 1/(d + .05)**2; z = (V[i, 2]*w).sum(1)/w.sum(1); mm = m or own[tree.query(r.mean(0), 1)[1]]; t_out.append(np.c_[r, z]); m_out.append(mm if mm in ('asphalt', 'ballast', 'calcada') else 'calcada')
    print('filled under the footbridge and in cracks', round(filled, 1), 'm2')
    quad = lambda a, b, c_, d, m: (t_out.extend([np.array([a, b, c_]), np.array([a, c_, d])]), m_out.extend([m, m]))
    def upright(ring, z, z0, m):
        r = np.array(shapely.geometry.polygon.orient(Polygon(ring)).exterior.coords); zz = z if callable(z) else lambda *_: z
        for a, b in zip(r, r[1:]): quad((*a, z0), (*b, z0), (*b, zz(*b)), (*a, zz(*a)), m)
    up = [t for t in t_out if abs(normal(t)[2]) > 1e-4]; tree_ = shapely.STRtree(shapely.polygons(np.array(up)[:, :, :2])); closed = []
    def over(x, y): z = [plane(up[i], x, y) for i in tree_.query(Point(x, y), 'intersects')]; z = [v for v in z if v < -5.9]; return max(z) if z else None
    for (l, (a, b)) in zip((CREST, CREST2), ENDS):
        for G in bank_strips(l, a, b, 12.):
            for i in range(len(G) - 1):
                for j in range(G.shape[1] - 1): quad(G[i, j + 1], G[i, j], G[i + 1, j], G[i + 1, j + 1], 'edge' if i == 0 else 'bank')
        r = LineString([q[:2] for q in l]); cz = crest_z(l)      # skirt behind the edge hides hair cracks
        for a in np.arange(0, r.length, 1.):      # paving above the crest: an upright face closes the gap towards the river
            b = min(a + 1, r.length); p, q = r.interpolate(a), r.interpolate(b); s = np.array((q.x - p.x, q.y - p.y))/max(b - a, 1e-6); o = np.array((-s[1], s[0]))*.06; o = -o if WATERSIDE.contains(Point(p.x + o[0]*9, p.y + o[1]*9)) else o; hs = [over(v.x + o[0], v.y + o[1]) for v in (p, q)]; cs = [cz(0, 0, v) for v in (a, b)]
            if None in hs or max(h - c for h, c in zip(hs, cs)) < .004 or max(h - c for h, c in zip(hs, cs)) > .3: continue
            k = [(p.x, p.y, cs[0] - .02), (q.x, q.y, cs[1] - .02), (q.x, q.y, max(hs[1], cs[1])), (p.x, p.y, max(hs[0], cs[0]))]; quad(*k, 'kerb'); quad(*k[::-1], 'kerb'); closed.append(max(h - c for h, c in zip(hs, cs)))
        for a in np.arange(0, r.length, 6): b = min(a + 6, r.length); p, q = r.interpolate(a), r.interpolate(b); quad((p.x, p.y, cz(0, 0, a) - .3), (q.x, q.y, cz(0, 0, b) - .3), (q.x, q.y, cz(0, 0, b)), (p.x, p.y, cz(0, 0, a)), 'kerb')
    print('upright faces at the crest', len(closed), 'highest', round(max(closed, default=0), 3))
    for ring, z in HEADS + [([p for p in FUEL.exterior.coords[:-1]], None)]:
        zz = z if z is not None else lambda x, y: -6.85
        if z is not None:
            for r in tri(Polygon(ring)): t_out.append(np.c_[r, [zz + .004]*3]); m_out.append('slab')
        upright(ring, zz, -12., 'blocks')
    for l, w in SLIP: r, *_ = ribbon(fall(l, -6.8, -10.8), w); t_out.extend(r); m_out.extend(['slab']*len(r)); [quad((*p[:2], p[2] - .35), (*q[:2], q[2] - .35), q, p, 'blocks') for e in _ for p, q in zip(e, e[1:])]
    g0 = ground0
    for P, ends in ((PLAT_N, (-5531.5, -5336)), (PLAT_S, (-5514.6, -5254.))):      # platforms with a ramp at each end
        foot = -6.5 if P is PLAT_N else -6.64; z = lambda x, y: PLAT_Z if P is PLAT_S and x < -5400 else foot + (PLAT_Z - foot)*min(1, max(0, min(x - ends[0], ends[1] - x)/9))
        x0, y0, x1, y1 = P.bounds
        for a in np.r_[x0, ends[0] + 9, np.arange(-5516, ends[1] - 9, 24), ends[1] - 9, ends[1]]:
            b = min([v for v in np.r_[ends[0] + 9, np.arange(-5516, ends[1] - 9, 24), ends[1] - 9, ends[1], x1] if v > a + .01], default=x1)
            for r in tri(P.intersection(box(a, y0, b, y1))): t_out.append(np.c_[r, [z(*v) for v in r]]); m_out.append('platform')
        r = shapely.segmentize(Polygon([p for p in P.exterior.coords]), 9); upright(r, z, -6.95, 'blocks')
    for p, q in zip(R_LINE, R_LINE[1:-1]):      # face under the edge of MAAT's pavement: their light version ends there without a kerb
        d = np.subtract(q, p); o = np.array((d[1], -d[0]))/np.hypot(*d)*.015
        for i in range(8): a, b = p + d*i/8 + o, p + d*(i + 1)/8 + o; za, zb = (_maat(v[0], v[1] - .4, -5) for v in (a, b)); k = [(*a, za - .3), (*b, zb - .3), (*b, zb - .012), (*a, za - .012)]; quad(*k, 'kerb'); quad(*k[::-1], 'kerb')
    quad((-5377.2, -423.7, -6.675), (-5368.6, -423.7, -6.675), (-5368.6, -422.4, -6.675), (-5377.2, -422.4, -6.675), 'calcada')      # MAAT's south-west corner is open there, the river showed through (24 December); build.py's strip under the border does not go round the corner
    def walkway(l, w, m='deck', thick=.0): r, L, R = ribbon(l, w); t_out.extend(r); m_out.extend([m]*len(r)); return L, R
    walkway(DECK, DECK_W); walkway(ramp(g0), RAMP_W)
    for k, l in stairs(g0).items(): walkway(l, STAIRS[k][3], 'steps')
    walkway(round_stair(g0), 2.0, 'steps'); walkway([(*GANGWAY[0], -6.93), (*GANGWAY[1], -9.32)], 3.2, 'deck')
    for r in tri(Polygon([p for p in PONTOON if p[1] < -430])): t_out.append(np.c_[r, [-9.32]*3]); m_out.append('deck')
    T, M = np.array(t_out), np.array(m_out); c = T.mean(1); M[(M == 'concrete') & shapely.contains_xy(STATION, c[:, 0], c[:, 1])] = 'calcada'; np.savez_compressed(HERE / 'cache/floors.npz', T=T.astype('f4'), M=M); a = np.linalg.norm(normal(T), axis=1)/2; print(len(T), {k: (int((M == k).sum()), round(a[M == k].sum())) for k in sorted(set(M))})
    f = np.abs(normal(T)[:, 2])/2; g = shapely.union_all(shapely.polygons(T[(f > 1e-4)][:, :, :2]), grid_size=.005); hole = OUT.buffer(-.05).difference(g.buffer(.03)).buffer(-.02); print('holes', round(hole.area, 2), 'm2', [(tuple(np.round(q.centroid.coords[0], 1)), round(q.area, 2)) for q in getattr(hole, 'geoms', [hole]) if q.area > .3][:20])
def ground0(x, y): z = near_city(x, y); return z if np.isfinite(z) else -6.5
def ramp(g): return fall(RAMP, DECK[-1][2], -6.31)      # foot on the levelled ground (UNDER): the city's own ground has a lump of 60 cm there
def stairs(g): return {k: [(*a, DECK[-1][2]), (*b, z if z is not None else g(*b) + .02)] for k, (a, b, z, w) in STAIRS.items()}
def round_stair(g): return fall(ROUND, -.8, g(*ROUND[-1]) + .02)
_F = None
def height(x, y, top=1e9):
    """(z, material) of our highest floor not above top; None outside."""
    global _F
    if _F is None: d = np.load(HERE / 'cache/floors.npz'); T, M = d['T'].astype(float), d['M']; n = normal(T); ok = np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1); T, M = T[ok], M[ok]; _F = T, M, shapely.STRtree(shapely.polygons(T[:, :, :2]))
    T, M, tree = _F; z = [(plane(T[i], x, y), str(M[i])) for i in tree.query(Point(x, y), 'intersects')]; z = [q for q in z if q[0] <= top]; return max(z) if z else None
if __name__ == '__main__': main()
