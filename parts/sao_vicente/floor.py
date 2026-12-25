# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of São Vicente: church terrace, its fanned stairs, square, street through the arch, strips round the monastery. Heights from the laser scan (cache/ground.npz, made by --scan with tools/height.py), lines from the open map.
uv run -q --python 3.13 --with rasterio --with pyproj --with numpy python parts/sao_vicente/floor.py --scan      once
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/sao_vicente/floor.py [--map x.png]     -> cache/floor.npz for build.py, data/walk.json and place.json. Helpers after parts/panteao/floor.py."""
import json, math, pathlib, sys, types
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
BOX = (890., 1100., -300., -150.)
if '--scan' in sys.argv:
    sys.path.insert(0, str(ROOT / 'tools')); from height import height
    x, y = np.arange(BOX[0], BOX[1], .5), np.arange(BOX[2], BOX[3], .5); X, Y = np.meshgrid(x, y); g, s = height(X.ravel(), Y.ravel()); np.savez_compressed(HERE / 'cache/ground.npz', x=x, y=y, g=g.reshape(X.shape), s=s.reshape(X.shape)); print('scan', X.shape); raise SystemExit
import shapely
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree
from shapely import LineString, Polygon, box as cell, constrained_delaunay_triangles as cdt
g_ = types.ModuleType('mathutils.geometry'); g_.tessellate_polygon = None; m_ = types.ModuleType('mathutils'); m_.Vector = tuple; m_.geometry = g_
for n, m in {'bpy': types.ModuleType('bpy'), 'mathutils': m_, 'mathutils.geometry': g_}.items(): sys.modules.setdefault(n, m)
import shape
CX, CY, A = shape.PLACE; CO, SI = math.cos(math.radians(A)), math.sin(math.radians(A))
W = lambda u, v: (CX + u * CO - v * SI, CY + u * SI + v * CO); PW = lambda q: Polygon([W(*p) for p in q])
OUT = [(-67.3, -26.2), (-67.9, -22.0), (-81.2, -24.2), (-81.7, -22.3), (-87.6, 3.2), (-87.2, 6.), (-86.2, 21.3), (-53.4, 22.8), (-44., 22.7), (-19.5, 22.6), (27.2, 22.3), (35.2, 21.7), (49.8, 24.7), (51.2, 26.1), (54.6, 26.8), (55., 22.), (70., 23.), (69.8, -30.), (70., -60.), (-47.6, -60.), (-47.6, -26.8), (-58.4, -26.8)]
TERRACE = [(-46.6, -26.2), (-46.6, 16.4), (-52., 16.4), (-52.3, 7.6), (-50.4, 7.6), (-50.4, -6.8), (-52.2, -6.8), (-52., -14.9), (-50.4, -14.9), (-50.2, -26.2)]
FAN = [(-57.5, 7.6), (-59.2, 6.9), (-60.6, 4.6), (-61.5, .5), (-60.6, -3.7), (-59.2, -6.1), (-57.5, -6.8)]      # foot of the great stairs: straight sides, rounded front (slope from the laser)
SIDE = [(-58.2, -23.8), (-58.2, -17.2)]                          # foot of the south stairs, top at u -50.3
HOUSE = [(shape.U0, shape.VN), (shape.U0, shape.S0), (shape.E1, shape.S0), (shape.E1, 15.4), (54.2, 15.4), (54.2, 15.4), (shape.U1, 15.4), (shape.U1, 15.4), (shape.U1, shape.VN - .6), (-37.4, shape.VN - .6), (-37.4, shape.VN)]
KERB_N = [(-86.4, 19.3), (-85., 19.3), (-55.3, 20.9), (-44., 21.2), (30., 20.9), (49.6, 22.8)]; KERB_S = [(-86.6, 13.6), (-70., 14.6), (-54., 17.4), (-47., 17.9), (30., 16.9), (49.6, 17.), (70., 18.)]      # kerbs of Arco Grande de Cima
d = np.load(HERE / 'cache/ground.npz'); gx, gy, G = d['x'], d['y'], d['g'].astype(float)
def look(a, x, y):
    i, j = np.clip((np.asarray(x) - gx[0]) / .5, 0, len(gx) - 1.001), np.clip((np.asarray(y) - gy[0]) / .5, 0, len(gy) - 1.001); p, q = i.astype(int), j.astype(int); s, t = i - p, j - q
    return a[q, p] * (1 - s) * (1 - t) + a[q, p + 1] * s * (1 - t) + a[q + 1, p] * (1 - s) * t + a[q + 1, p + 1] * s * t
def calm(mask, r):
    i = distance_transform_edt(~mask, return_distances=False, return_indices=True); f = G[tuple(i)]; w = mask + .02; return gaussian_filter(f * w, r) / gaussian_filter(w.astype(float), r)
XX, YY = np.meshgrid(gx, gy); inside = lambda p: shapely.contains_xy(p, XX, YY)
out, house, ter = PW(OUT), PW(HOUSE), PW(TERRACE); assert out.is_valid and house.is_valid and ter.is_valid
fan = PW([(-50.4, 7.6), *FAN, (-50.4, -6.8)]); side = PW([(-50.3, SIDE[1][1]), (-50.3, SIDE[0][1]), SIDE[0], SIDE[1]]); street = out.buffer(-1.3).difference(PW([(-58, 21.2), (56, 21.2), (56, 40), (-58, 40)])); L = calm(inside(street.difference(house.buffer(1.2)).difference(ter.buffer(1.5)).difference(fan.buffer(.6)).difference(side.buffer(.8))), 1.8); hl = lambda x, y: look(L, x, y)
F, walls = {}, []
def add(kind, tri): F.setdefault(kind, []).append(np.asarray(tri, float).reshape(-1, 3, 3))
def sheet(poly, z, kind, grid=3.):
    x0, y0, x1, y1 = poly.bounds; shapely.prepare(poly); z = z if callable(z) else (lambda h: lambda x, y: np.full(len(x), h))(z)
    for x in np.arange(math.floor(x0 / grid) * grid, x1, grid):
        for y in np.arange(math.floor(y0 / grid) * grid, y1, grid):
            c = cell(x, y, x + grid, y + grid)
            if not poly.intersects(c): continue
            q = c if poly.contains(c) else poly.intersection(c)
            for part in getattr(q, 'geoms', [q]):
                if part.geom_type != 'Polygon' or part.area < 1e-4: continue
                for t in cdt(part).geoms: p = np.array(t.exterior.coords)[:3, :2]; s = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0]); p = p if s > 0 else p[::-1]; add(kind, np.c_[p, z(p[:, 0], p[:, 1])])
def face(line, lo, hi, kind):
    """Upright strip along a line, seen from its right side; lo and hi: heights or functions."""
    p = np.asarray(line, float); f = lambda h: h(p[:, 0], p[:, 1]) if callable(h) else np.broadcast_to(np.asarray(h, float), len(p)); a, b = f(lo), f(hi)
    for i in range(len(p) - 1): q = [(*p[i], a[i]), (*p[i + 1], a[i + 1]), (*p[i + 1], b[i + 1]), (*p[i], b[i])]; add(kind, [q[0], q[1], q[2], q[0], q[2], q[3]])
def seam():
    """Along our border the ground takes the height of the simple city beside it; the change fades out over 3 m. Where the two differ by more than half a metre a retaining wall stands instead (see drop)."""
    sys.path.insert(0, str(ROOT / 'parts/castle')); import city, os
    x0, y0, x1, y1 = out.bounds; T, K, _ = city.tiles(pathlib.Path(os.environ.get('CITY', ROOT)), x0 - 8, y0 - 8, x1 + 8, y1 + 8); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .3 * np.linalg.norm(n, axis=1)]; ring = np.array(out.exterior.segmentize(.1).coords)[:-1]; h = np.full(len(ring), np.nan)
    for i, (x, y) in enumerate(ring):
        t = T[(T[:, :, 0].min(1) <= x) & (T[:, :, 0].max(1) >= x) & (T[:, :, 1].min(1) <= y) & (T[:, :, 1].max(1) >= y)]
        if not len(t): continue
        a, b, c = t[:, 0], t[:, 1], t[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / D; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / D; k = (u > -1e-3) & (v > -1e-3) & (u + v < 1.001)
        if k.any(): h[i] = (a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[k].max()
    ok = np.isfinite(h); print(f'city ground beside {ok.mean():.0%} of our border'); return ring[ok], h[ok]
BORDER, CITY = seam(); TREE = cKDTree(BORDER) if len(BORDER) else None
def meet(f):
    def g(x, y):
        z = f(x, y)
        if TREE is None: return z
        p = np.c_[np.ravel(x), np.ravel(y)]; d, i = TREE.query(p, k=2); w = 1 / (d + 1e-6); w /= w.sum(1)[:, None]; b = BORDER[i]; e = CITY[i] - np.stack([f(b[:, k, 0], b[:, k, 1]) for k in (0, 1)], 1); e = e * np.clip((1.0 - abs(e)) / .3, 0, 1); t = np.clip(1 - d[:, 0] / 3., 0, 1); return z + ((e * w).sum(1) * t * t * (3 - 2 * t)).reshape(np.shape(z))
    return g
gr = meet(hl); TOP = shape.FLOOR
def smooth(line, n=2):
    p = np.array(line, float)
    for _ in range(n): q = np.empty((2 * len(p) - 2, 2)); q[::2] = .75 * p[:-1] + .25 * p[1:]; q[1::2] = .25 * p[:-1] + .75 * p[1:]; p = np.vstack([p[:1], q, p[-1:]])
    return p
def stairs(foot, top, n):
    """Steps from a foot line on the ground up to a top line at the terrace; both seen from below run left to right. Every tread lies level, the lowest riser follows the ground."""
    foot, top = np.array([W(*p) for p in foot]), np.array([W(*p) for p in top]); z0 = float(np.median(gr(*foot.T))); h = (TOP - z0) / n; at = lambda k: foot + (top - foot) * k / (n - 1); print('stairs', n, 'steps of', round(h, 3), 'foot', round(z0, 2), 'ground there', gr(*foot.T).min().round(2), gr(*foot.T).max().round(2), 'tread', np.round(np.linalg.norm(top - foot, axis=1).min() / (n - 1), 2), np.round(np.linalg.norm(top - foot, axis=1).max() / (n - 1), 2))
    for k in range(n):
        l, z = at(k), z0 + h * (k + 1); face(l, (lambda x, y: gr(x, y) - .3) if k == 0 else z - h - .01, z, 'step')
        if k < n - 1:
            r = at(k + 1)
            for i in range(len(l) - 1): q = [(*l[i], z), (*l[i + 1], z), (*r[i + 1], z), (*r[i], z)]; add('step', [q[0], q[1], q[2], q[0], q[2], q[3]])
    for e, s in ((0, 1), (-1, -1)):                              # cheeks: the sides down to the ground
        for k in range(n - 1): p, q = at(k)[e], at(k + 1)[e]; face([p, q][::-s], z0 - 1.5, z0 + h * (k + 1), 'curb')
    return foot, top
def along(line, m):
    """The line resampled to m points, evenly."""
    q = LineString(line); return [tuple(q.interpolate(t, normalized=True).coords[0]) for t in np.linspace(0, 1, m)]
f1 = along(smooth(FAN), 17); t1 = along([(-50.4, 7.6), (-50.4, -6.8)], 17); FOOT1, TOP1 = stairs(f1, t1, 24)
f2 = along([SIDE[1], SIDE[0]], 3); t2 = along([(-50.3, SIDE[1][1]), (-50.3, SIDE[0][1])], 3); FOOT2, TOP2 = stairs(f2, t2, 22)
st1, st2 = Polygon([*map(tuple, FOOT1), *map(tuple, TOP1[::-1])]).buffer(0), Polygon([*map(tuple, FOOT2), *map(tuple, TOP2[::-1])]).buffer(0)
sheet(ter.difference(house.buffer(-.5)), TOP, 'terrace', 4.)
low = out.difference(shapely.union_all([ter, st1, st2, house.buffer(-.5)]).buffer(.001))
kn, ks = [W(*p) for p in KERB_N], [W(*p) for p in KERB_S]; road = Polygon([*ks, *[W(70., 23.), W(55., 22.4)], *kn[::-1]]).intersection(low); assert road.is_valid
largo = PW([(-90, -30), (-47, -30), (-47, 17.9), (-54, 17.4), (-70, 14.6), (-90, 13.4)]).intersection(low).difference(road)
rest = low.difference(road).difference(largo); walk = rest.difference(PW([(-60, -70), (80, -70), (80, 15.), (62, 15.), (62, -50), (-60, -50)])); yard = rest.difference(walk)
K = .11; rz = lambda x, y: gr(x, y) - np.minimum(K, .2 * shapely.distance(out.exterior, shapely.points(x, y)))      # the road lies a kerb lower, level with the city at the border
sheet(road, rz, 'road'); sheet(largo, gr, 'cubes'); sheet(walk, gr, 'cubes'); sheet(yard, gr, 'yard')
edge = road.exterior.intersection(shapely.union_all([largo, walk]).buffer(.01))
for l in getattr(shapely.line_merge(edge), 'geoms', [shapely.line_merge(edge)]):
    l = np.array(l.segmentize(2.).coords); mid = l[len(l) // 2]; dd = l[min(len(l) // 2 + 1, len(l) - 1)] - l[len(l) // 2 - 1]; left = shapely.contains_xy(road, *(mid + .1 * np.array([-dd[1], dd[0]]) / np.hypot(*dd))); l = l[::-1] if left else l
    face(l, lambda x, y: rz(x, y) - .02, lambda x, y: gr(x, y) + .001, 'curb')
def wall(line, z0, z1): [walls.append([*np.round(a, 3).tolist(), *np.round(b, 3).tolist(), round(float(p), 2), round(float(q), 2)]) for a, b, p, q in zip(line, line[1:], z0, z1)]
def barrier(line, z0, z1): line = [tuple(p) for p in line]; n = len(line); wall(line, [z0] * n, [z1] * n); wall(line[::-1], [z0] * n, [z1] * n)
def thick(line, lo, hi, t=.45, kind='wall'):
    """Free-standing wall, its middle on the line: both faces, ends and a coping."""
    l = LineString([W(*p) for p in line]).segmentize(3.); c = np.array(l.coords); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; h = hi(*c.T) if callable(hi) else np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(hi)), hi) if isinstance(hi, (list, tuple)) else np.full(len(c), float(hi)); b = lo(*c.T) if callable(lo) else np.full(len(c), float(lo))
    a, e = c + n * t / 2, c - n * t / 2
    def strip(p, q, zp, zq, k):
        for i in range(len(p) - 1): f = [(*p[i], zp[i]), (*p[i + 1], zp[i + 1]), (*q[i + 1], zq[i + 1]), (*q[i], zq[i])]; add(k, [f[0], f[1], f[2], f[0], f[2], f[3]])
    strip(e, e, b, h, kind); strip(a[::-1], a[::-1], b[::-1], h[::-1], kind); [strip(np.array([p, q]), np.array([p, q]), [b[i]] * 2, [h[i] + .12] * 2, kind) for p, q, i in ((a[0], e[0], 0), (e[-1], a[-1], -1))]
    A, E = c + n * (t / 2 + .05), c - n * (t / 2 + .05); strip(E, A, h + .12, h + .12, 'curb'); strip(A, E, h, h, 'curb'); strip(E, E, h, h + .12, 'curb'); strip(A[::-1], A[::-1], h[::-1], h[::-1] + .12, 'curb'); barrier(c, float(b.min()) - 1, float(h.max()) + .1)
def drop():
    """Stone face between our ground and the city's where they do not meet."""
    ring = np.vstack([BORDER, BORDER[:1]])[::10]; city = np.r_[CITY, CITY[:1]][::10]; ours = np.minimum(gr(*ring.T), rz(*ring.T)); d = city - ours
    on = shapely.distance(road, shapely.points(ring)) < .02; Q = np.concatenate(F['cubes'] + F['yard']); tree = shapely.STRtree(shapely.polygons(Q[:, :, :2]))
    def lies(p):      # height of the paving as built: straight between corners 3 m apart, so up to 15 cm above gr() in a hollow
        t = Q[tree.nearest(shapely.points(p))]; n = np.cross(t[1] - t[0], t[2] - t[0]); return t[0, 2] - ((p - t[0, :2]) @ n[:2]) / n[2]
    laid = np.array([lies(p) for p in ring])
    for i in range(len(ring) - 1):
        if max(abs(d[i]), abs(d[i + 1])) < .12 and np.linalg.norm(ring[i + 1] - ring[i]) <= 2.2 and not (on[i] and on[i + 1]) and max(laid[i] - city[i], laid[i + 1] - city[i + 1]) > .02:      # a kerb face down into the city's ground, or the paving hangs in the air there
            p = ring[[i, i + 1]]; e = p[1] - p[0]; p = p[::-1] if shapely.contains_xy(out, *(p.mean(0) + .1 * np.array([e[1], -e[0]]))) else p; z = laid[[i, i + 1]] if np.allclose(p[0], ring[i]) else laid[[i + 1, i]]; face(p, z - .45, z + .001, 'curb')
        if max(abs(d[i]), abs(d[i + 1])) < .12 or np.linalg.norm(ring[i + 1] - ring[i]) > 2.2: continue
        for o in (1, -1): p, q = (ring[[i, i + 1]][::o], np.array([[ours[i], city[i]], [ours[i + 1], city[i + 1]]])[::o]); face(p, q.min(1) - .1, np.maximum(q.max(1), laid[[i, i + 1]][::o]) if not (on[i] and on[i + 1]) else q.max(1), 'wall')
def apron():
    """A hand's width of our ground under the city's edge: without it the seam showed as a white line across the road."""
    ring = np.vstack([BORDER, BORDER[:1]])[::5]; city = np.r_[CITY, CITY[:1]][::5]; ours = rz(*ring.T); on = shapely.distance(road, shapely.points(ring)) < .02
    for i in range(len(ring) - 1):
        p, q = ring[i], ring[i + 1]; L = np.linalg.norm(q - p)
        if not (on[i] and on[i + 1]) or L > 1.2 or L < 1e-6 or max(abs(city - ours)[i:i + 2]) > .12: continue
        n = np.array([q[1] - p[1], p[0] - q[0]]) / L; n = n if not shapely.contains_xy(out, *((p + q) / 2 + n * .1)) else -n; a, b = float(ours[i]), float(ours[i + 1])
        for e, z in (((p - n * .05, q - n * .05, q + n * .12, p + n * .12), (a - .012, b - .012, b - .03, a - .03)), ((p, q, q + n * .02, p + n * .02), (a, b, b - .3, a - .3))):      # flat under the city's edge, and down where ours lies higher
            f = [(*c, h) for c, h in zip(e, z)]; u, v = e[1] - e[0], e[2] - e[0]; f = f if u[0] * v[1] > u[1] * v[0] else f[::-1]; add('road', [f[0], f[1], f[2], f[0], f[2], f[3]])
# faces and parapets of the terrace: solid stone, free side = lower ground
EDGES = [[(-46.6, 16.4), (-52., 16.4), (-52.3, 7.6), (-50.4, 7.6)], [(-50.4, -6.8), (-52.2, -6.8), (-52., -14.9), (-50.4, -14.9), (-50.35, -17.2)], [(-50.2, -23.8), (-50.2, -26.2), (-46.6, -26.2)]]
if __name__ == '__main__':
    for e in EDGES:
        l = np.array(LineString([W(*p) for p in e]).segmentize(3.).coords); face(l, lambda x, y: gr(x, y) - .4, TOP, 'wall'); barrier(l, 52., TOP + 1.)
    h = [W(*p) for p in HOUSE][::-1]; h.append(h[0]); wall(h, [48.] * len(h), [74.] * len(h))
    for e in (0, -1): barrier([FOOT1[e], TOP1[e]], 50., TOP + 1.); barrier([FOOT2[e], TOP2[e]], 50., TOP + 1.)
    back = lambda p: ((p[0] - CX) * CO + (p[1] - CY) * SI, -(p[0] - CX) * SI + (p[1] - CY) * CO)
    for f, t in ((FOOT1[0], TOP1[0]), (FOOT1[-1], TOP1[-1]), (FOOT2[0], TOP2[0]), (FOOT2[-1], TOP2[-1])):      # sloping side walls of both stairs with a level piece at the foot (photos 64, 343)
        f, t = np.array(back(f)), np.array(back(t)); d = (f - t) / np.linalg.norm(f - t); z0 = float(gr(*W(*f))); n = int(np.linalg.norm(t - f) / 1.); thick([tuple(f + d * .5), tuple(f)], z0 - .4, z0 + .75, .4, 'white'); thick([tuple(f), tuple(t)], z0 - .4, [z0 + .75, TOP + .62], .4, 'white')
    thick([(-45.9, -26.45), (-58.2, -26.45)], lambda x, y: gr(x, y) - .4, 60.2, .45, 'white')      # white wall between terrace and garden (photo 163)
    drop(); apron(); near_city = lambda x, y: CITY[TREE.query(np.c_[x, y])[1]] - .3; one = lambda x, y: gr(x, y) + 1.
    thick([(-81., -23.9), (-81.45, -22.2), (-87.2, 2.8), (-87.0, 5.8)], near_city, one); thick([(69.7, -43.6), (69.7, -59.7), (61., -59.7)], near_city, one)      # parapets above the tram street and at the garden's south-east corner
    garden = lambda x, y: np.maximum(look(gaussian_filter(np.maximum(G, 40), 2), *(np.array([x, y]) + 2.2 * np.array([[-SI], [CO]]))) + .9, gr(x, y) + 2.); line_ = np.array([W(-43.8, 22.5), W(27.2, 22.1)]); far_ = lambda x, y: (np.array([x, y]).T - line_[0]) @ (line_[1] - line_[0]) / np.hypot(*(line_[1] - line_[0])); s_ = np.linspace(0, 71, 40); x_ = line_[0] + s_[:, None] * (line_[1] - line_[0]) / 71.; k_ = np.polyfit(s_, garden(*x_.T), 1); top_ = lambda x, y: np.polyval(k_, far_(x, y))      # one even slope (photo panteao-118); the scan alone made a wavy top
    thick([(-43.8, 22.5), (-19.5, 22.4), (27.2, 22.1)], lambda x, y: gr(x, y) - .3, top_, .5, 'rubble')      # garden wall north of the street, its top from the scan
    barrier([W(-67.9, -22.), W(-81.2, -24.2)], 45., 60.); barrier([W(*p) for p in [(27.2, 22.2), (35.2, 21.6), (49.8, 24.6)]], 50., 60.); [barrier([W(a, 15.4), W(a, 17.6)], 50., 62.) or barrier([W(a, 24.2), W(a, 26.4)], 50., 62.) for a in (49.8, 54.2)]; [barrier([W(49.8, v), W(54.2, v)], 50., 62.) for v in (17.6, 24.2)]; barrier([W(-86.2, 21.3), W(-53.4, 22.8)], 48., 62.)
    q = np.array(LineString([(u, v - .4) for u, v in KERB_S[3:6]]).segmentize(2.2).coords); posts = [[round(float(c), 3) for c in (x, y, .07, z, z + .95)] for x, y in (W(*p) for p in q) for z in gr(np.array([x]), np.array([y]))]      # iron bollards along the kerb beside the church (photo panteao-118)
    k = {n: np.concatenate(t) for n, t in F.items()}; print({n: len(t) for n, t in k.items()}, 'walls', len(walls)); (HERE / 'data').mkdir(exist_ok=True)
    for n, t in k.items(): s = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); assert np.isfinite(t).all() and (n in ('wall', 'step', 'curb', 'white', 'rubble') or (s[:, 2] > 0).all()), n
    s = np.cross(k['step'][:, 1] - k['step'][:, 0], k['step'][:, 2] - k['step'][:, 0]); print('treads upside down', int((s[:, 2] < -1e-6).sum()))
    if TREE is not None: v = np.concatenate([k[n] for n in ('road', 'cubes', 'yard')]).reshape(-1, 3); q = v[shapely.distance(out.exterior, shapely.points(v[:, :2])) < 1e-6]; e, i = TREE.query(q[:, :2]); e = e < .3; q, i = q[e], i[e]; w = abs(q[:, 2] - CITY[i]) * 100; w = np.where(w > 100, 0, w); print('step to the city, cm: median', np.median(w).round(1), 'worst', [(*q[i].round(1).tolist(), float(w[i].round(1))) for i in np.argsort(-w)[:8]])
    np.savez(HERE / 'cache/floor_new.npz', **{n: t.astype('f4') for n, t in k.items()}); (HERE / 'cache/floor_new.npz').replace(HERE / 'cache/floor.npz'); (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=walls, posts=posts)))
    (HERE / 'place.json').write_text(json.dumps(dict(name='São Vicente de Fora', add='addSaoVicente', outline=np.round([W(*p) for p in OUT], 2).tolist(), hide=[], noCars=[np.round(np.array(shapely.union_all([largo, st1, st2, ter]).buffer(.05).convex_hull.exterior.coords), 2).tolist()])))
    r = hl(XX, YY) - G; q = inside(low.buffer(-1.5)); print('ground against the scan, cm', (np.percentile(r[q], [1, 5, 50, 95, 99]) * 100).round(1))
    if '--map' in sys.argv:
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (1500, 1100), 'white'); D = ImageDraw.Draw(im); T = lambda p: ((p[0] - 910) * 8.6, (-165 - p[1]) * 8.6); col = dict(terrace=(235, 225, 205), step=(200, 180, 150), cubes=(190, 190, 185), road=(120, 120, 125), wall=(90, 80, 70), yard=(150, 170, 120), curb=(250, 170, 60), white=(255, 90, 90), rubble=(160, 120, 60))
        for n, t in k.items(): [D.polygon([T(p) for p in q], fill=col[n], outline=(110, 110, 110)) for q in t]
        for w in walls: D.line([T(w[:2]), T(w[2:4])], fill=(200, 0, 0), width=2)
        im.save(sys.argv[sys.argv.index('--map') + 1])
