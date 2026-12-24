# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of the Panteão: platform, podium with its steps, west stairs, wall and grass strip. Heights from the laser scan (cache/scan.npz; made again with tools/height.py).
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/panteao/floor.py [--map x.png]     -> cache/floor.npz for ground.py, data/walk.json and place.json for near.js"""
import json, math, os, pathlib, sys, types
import numpy as np, shapely
from scipy.ndimage import gaussian_filter, distance_transform_edt
from shapely import LineString, Polygon, Point, box as cell, constrained_delaunay_triangles as cdt
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
g_ = types.ModuleType('mathutils.geometry'); g_.tessellate_polygon = None; m_ = types.ModuleType('mathutils'); m_.Vector = tuple; m_.geometry = g_
for n, m in {'bpy': types.ModuleType('bpy'), 'mathutils': m_, 'mathutils.geometry': g_}.items(): sys.modules.setdefault(n, m)
import shape
CX, CY, A = shape.PLACE; CO, SI = math.cos(math.radians(A)), math.sin(math.radians(A))
def W(u, v): return (CX + u * CO - v * SI, CY + u * SI + v * CO)
OUT = [(1194.95, -275.0), (1192.9, -276.4), (1194.4, -285.6), (1197.1, -287.1), (1198.67, -294.78), (1201.5, -303), (1205, -311.5), (1212, -313), (1230, -313), (1245, -312), (1258, -310), (1270, -307), (1282, -303.5), (1290, -299), (1295, -292), (1296.5, -283), (1296, -270), (1294, -258), (1292, -247), (1288, -238), (1282, -233.5), (1273.5, -235.5), (1250, -239.6), (1213.8, -245.6), (1214.5, -253.6), (1199, -257.5), (1194, -261.5)]          # sent to far, 23 December, 11:35; 16:00: 2 m further out before the wide stair, where the city's pavement had a hump of 80 cm
# edge of the platform, counterclockwise from the stairs in the south-west; the last points lie on the border in the north, where platform and street are level
EDGE = [(1204.5, -293.4), (1206.5, -295.9), (1210, -299.4), (1214.5, -302.8), (1220, -305.7), (1226, -307.8), (1232, -308.9), (1239, -308.9), (1246, -307.8), (1254, -306.0), (1262, -304.1), (1270, -302.1), (1278, -300.0), (1284, -298.0), (1288.5, -295.0), (1291.4, -291.0), (1292.8, -286.0), (1293.2, -280.0), (1292.9, -272.0), (1291.8, -263.0), (1290.4, -254.5)]
APRON = Polygon([(1194.95, -275.0), (1192.9, -276.4), (1194.4, -285.6), (1197.1, -287.1), (1198.67, -294.78), (1200.2, -298.), (1202.2, -297.6), (1202., -275.)])      # paved ground at the foot of the stair, not lawn
T0, T1 = np.array([1201.2, -277.2]), np.array([1204.4, -292.9])     # upper edge of the wide west stair (scan; photos 121, 156, 205)
WEST = [(1205.4, -255.9), (1202.6, -261.0), (1201.2, -265.5), (1200.6, -270.0), (1200.7, -274.5), (1201.05, -276.7)]          # low white wall above the lawn, north to south
PODIUM = [(-38.3, 0), (-38.0, 4), (-37.0, 8), (-35.4, 10.6), (-33.2, 12.0), (-31.6, 13.4), (-30.4, 15.6), (-28.6, 17.8), (-25.8, 18.9), (-22.3, 19.2)]
RISE, TREAD, STEPS = .15, .36, 7; TOP = shape.PODIUM
def smoothline(p, n=4):
    """Rounded by cutting corners, ends kept."""
    p = np.array(p, float)
    for _ in range(n - 2): q = np.empty((2 * len(p) - 2, 2)); q[::2] = .75 * p[:-1] + .25 * p[1:]; q[1::2] = .25 * p[:-1] + .75 * p[1:]; p = np.vstack([p[:1], q, p[-1:]])
    return p
d = np.load(HERE / 'cache/scan.npz'); gx, gy, G = d['x'], d['y'], d['g'].astype(float); flip = gy[0] > gy[-1]
if flip: gy, G = gy[::-1], G[::-1]
def look(a, x, y):
    i, j = np.clip((np.asarray(x) - gx[0]) / .5, 0, len(gx) - 1.001), np.clip((np.asarray(y) - gy[0]) / .5, 0, len(gy) - 1.001); p, q = i.astype(int), j.astype(int); s, t = i - p, j - q
    return a[q, p] * (1 - s) * (1 - t) + a[q, p + 1] * s * (1 - t) + a[q + 1, p] * (1 - s) * t + a[q + 1, p + 1] * s * t
def calm(mask, r):
    """The scan smoothed inside a mask only, and carried on beyond its edge."""
    i = distance_transform_edt(~mask, return_distances=False, return_indices=True); f = G[tuple(i)]; w = mask + .02; return gaussian_filter(f * w, r) / gaussian_filter(w.astype(float), r)
XX, YY = np.meshgrid(gx, gy); inside = lambda p: shapely.contains_xy(p, XX, YY)
church = Polygon([W(*p) for p in shape.LINE]); out = Polygon(OUT); assert church.is_valid and out.is_valid
half = smoothline(PODIUM); pod = Polygon([W(u, -v) for u, v in half[::-1]] + [W(u, v) for u, v in half[1:]] + [W(-15, 19.2), W(-15, -19.2)])
rings = [pod.buffer(TREAD * i, join_style=1, quad_segs=3).simplify(.025) for i in range(STEPS)]
ledge = smoothline(EDGE, 4); west = smoothline(WEST, 4)
north = [(1289.6, -247.5), (1288, -238), (1282, -233.5), (1273.5, -235.5), (1250, -239.6), (1213.8, -245.6), (1214.5, -253.6), (1205.4, -255.9)]
plat = Polygon([*map(tuple, ledge), *north[:-1], *map(tuple, west), tuple(T0), tuple(T1)]).intersection(out); assert plat.is_valid and plat.geom_type == 'Polygon', plat.geom_type
P = calm(inside(plat.buffer(-1.2).difference(church.buffer(1.5)).difference(rings[-1].buffer(1.))), 5.); L = calm(inside(out.buffer(25).difference(plat.buffer(1.6))), 2.5)
hp = lambda x, y: look(P, x, y); foot = STEPS * RISE; hl = lambda x, y: look(L, x, y)
F, walls = {}, []
def add(kind, tri): F.setdefault(kind, []).append(np.asarray(tri, float).reshape(-1, 3, 3))
def sheet(poly, z, kind, grid=2.):
    """Triangles of an area over a height function; cut along a grid so that they follow the ground."""
    x0, y0, x1, y1 = poly.bounds; shapely.prepare(poly)
    for x in np.arange(math.floor(x0 / grid) * grid, x1, grid):
        for y in np.arange(math.floor(y0 / grid) * grid, y1, grid):
            c = cell(x, y, x + grid, y + grid)
            if not poly.intersects(c): continue
            q = c if poly.contains(c) else poly.intersection(c)
            for part in getattr(q, 'geoms', [q]):
                if part.geom_type != 'Polygon' or part.area < 1e-4: continue
                for t in cdt(part).geoms: p = np.array(t.exterior.coords)[:3, :2]; s = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0]); p = p if s > 0 else p[::-1]; add(kind, np.c_[p, z(p[:, 0], p[:, 1])])
def face(line, lo, hi, kind, closed=False):
    """Upright strip along a line, seen from its right side; lo and hi: heights or functions."""
    p = np.asarray(line, float); p = np.vstack([p, p[:1]]) if closed else p; f = lambda h: h(p[:, 0], p[:, 1]) if callable(h) else np.broadcast_to(np.asarray(h, float), len(p)); a, b = f(lo), f(hi)
    for i in range(len(p) - 1): q = [(*p[i], a[i]), (*p[i + 1], a[i + 1]), (*p[i + 1], b[i + 1]), (*p[i], b[i])]; add(kind, [q[0], q[1], q[2], q[0], q[2], q[3]])
def off(line, r):
    """The line moved to its right by r."""
    p = np.asarray(line, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return p + r * np.c_[t[:, 1], -t[:, 0]]
def band(a, za, b, zb, kind):
    a, b = np.asarray(a, float), np.asarray(b, float); za, zb = np.broadcast_to(za, len(a)), np.broadcast_to(zb, len(b))
    for i in range(len(a) - 1): q = [(*b[i], zb[i]), (*b[i + 1], zb[i + 1]), (*a[i + 1], za[i + 1]), (*a[i], za[i])]; add(kind, [q[0], q[1], q[2], q[0], q[2], q[3]])

def seam():
    """Along our border the ground takes the height of the simple city beside it (far/tiles), so that both meet; the change fades out over 2.5 m. Without the city's piece "east" yet: the scan alone."""
    sys.path.insert(0, str(ROOT / 'parts/castle')); import city
    T, K, _ = city.tiles(pathlib.Path(os.environ.get('CITY', ROOT)), 1185, -325, 1305, -225); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .3 * np.linalg.norm(n, axis=1)]
    ring_ = np.array(out.exterior.segmentize(.5).coords)[:-1]; q = ring_ + .0; h = np.full(len(q), np.nan)
    for i, (x, y) in enumerate(q):
        t = T[(T[:, :, 0].min(1) <= x) & (T[:, :, 0].max(1) >= x) & (T[:, :, 1].min(1) <= y) & (T[:, :, 1].max(1) >= y)]
        if not len(t): continue
        a, b, c = t[:, 0], t[:, 1], t[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / D; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / D; k = (u > -1e-3) & (v > -1e-3) & (u + v < 1.001)
        if k.any(): h[i] = (a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[k].max()
    known = np.isfinite(h); ok = known & (abs(h - look(G, *q.T)) < 1.); print(f'city ground beside {known.mean():.0%} of our border, {ok.sum() / max(known.sum(), 1):.0%} of it within 1 m of the scan and used'); assert known.mean() > .9, 'far/ has no ground on this hill now: nothing written, the fitted ground stays'; return ring_[ok], h[ok]
BORDER, CITY = seam()
from scipy.spatial import cKDTree
TREE = cKDTree(BORDER) if len(BORDER) else None
def meet(f):
    def g(x, y):
        z = f(x, y)
        if TREE is None: return z
        p = np.c_[np.ravel(x), np.ravel(y)]; d, i = TREE.query(p, k=2); w = 1 / (d + 1e-6); w /= w.sum(1)[:, None]; b = BORDER[i]; e = CITY[i] - np.stack([f(b[:, k, 0], b[:, k, 1]) for k in (0, 1)], 1); t = np.clip(1 - d[:, 0] / 2.5, 0, 1); return z + ((e * w).sum(1) * t * t * (3 - 2 * t)).reshape(np.shape(z))
    return g
hole = church.buffer(-.9)
sheet(rings[0].difference(hole), lambda x, y: np.full(len(x), TOP), 'podium', 9.)
for i in range(1, STEPS + 1):                                    # podium steps; the lowest riser goes down into the platform, which is not level
    z = TOP - i * RISE; r = rings[i - 1].difference(church.buffer(-.4)); line = np.array(r.exterior.coords)[::-1][:, :2] if not r.exterior.is_ccw else np.array(r.exterior.coords)[:, :2]
    face(line, z + RISE - .05, z + RISE, 'step'); r2 = r.buffer(-.035).simplify(.02); l2 = np.array(r2.exterior.coords)[:, :2]; l2 = l2 if r2.exterior.is_ccw else l2[::-1]; face(l2, z - (.02 if i < STEPS else .6), z + RISE - .05, 'step')
    if i < STEPS: sheet(rings[i].difference(rings[i - 1]).difference(church.buffer(-.4)), lambda x, y: np.full(len(x), z), 'step', 60.)
sheet(plat.difference(rings[-1].buffer(-.15)).difference(hole), meet(hp), 'platform', 2.5)
# retaining wall with its coping: from the south-west stairs round to where the street comes up to the platform
COPE, WIDE = .30, .55
zt = hp(ledge[:, 0], ledge[:, 1]); inner, outer = off(ledge, -WIDE + .08), off(ledge, .08); top = zt + COPE
band(inner, top, outer, top, 'coping'); face(ledge, lambda x, y: hl(*off(ledge, 1.).T) - .5, top - .1, 'wall'); face(outer, top - .22, top, 'coping'); band(outer, top - .22, ledge, top - .22, 'coping'); face(inner[::-1], zt[::-1] - .1, top[::-1], 'coping')
# where no wall stands (west, north-east) the lower ground rises to the platform's edge
open_ = LineString([tuple(ledge[-1]), (1290.0, -251.), *north[:2]]); shapely.prepare(open_)
def zl(x, y): t = np.clip(1 - shapely.distance(open_, shapely.points(x, y)) / 1.6, 0, 1); t = t * t * (3 - 2 * t); return hl(x, y) * (1 - t) + hp(x, y) * t
low = out.difference(plat.buffer(.001))
e_ = (T1 - T0) / math.dist(T0, T1); d_ = np.array([e_[1], -e_[0]]); d_ = d_ if d_[0] < 0 else -d_; WIDTH = math.dist(T0, T1); GO, NS = .35, 17; END = GO * NS + .04; at = lambda s, t: tuple(T0 + d_ * s + e_ * t); side = .55
za = float(hp(*(T0 + T1) / 2)); foot_ = [float(meet(hl)(*at(END, t))) for t in np.linspace(0, WIDTH, 41)]
def street(x, y): return np.interp((np.asarray(x) - T0[0]) * e_[0] + (np.asarray(y) - T0[1]) * e_[1], np.linspace(0, WIDTH, 41), foot_)          # the lowest steps run out into the sloping street
RISER = (za - min(foot_) - .14) / NS
print('stair riser', round(RISER, 3), round(WIDTH, 1), 'm wide, top', round(za, 2), 'foot', np.round(foot_, 2)[::20])
for i in range(NS):
    z = za - RISER * (i + 1); s0, s1 = GO * i, GO * (i + 1) if i < NS - 1 else END; q = Polygon([at(s0 - .06, 0), at(s1, 0), at(s1, WIDTH), at(s0 - .06, WIDTH)]); deep = z < max(foot_) + .02
    sheet(q, (lambda x, y: np.maximum(z, street(x, y))) if deep else (lambda x, y: np.full(len(x), z)), 'stair', .8 if deep else 9.)
    l = np.array([at(s0 - .035, t) for t in np.linspace(0, WIDTH, 2 if not deep else 21)]); face(l, z - (.3 if deep else .02), z + RISER - .055, 'stair'); face(l + d_ * .035, z + RISER - .055, z + RISER, 'stair')
deep0 = GO * next(i for i in range(NS) if za - RISER * (i + 1) < max(foot_) + .02); sheet(Polygon([at(deep0, 0), at(END, 0), at(END, WIDTH), at(deep0, WIDTH)]), lambda x, y: street(x, y) - .03, 'stair', .8)      # one slab under the lowest steps: no sky through the hair cracks between them
l = np.array([at(END, t) for t in np.linspace(0, WIDTH, 41)]); face(l, lambda x, y: street(x, y) - .4, lambda x, y: street(x, y), 'stair'); face(l[::-1], lambda x, y: street(x, y) - .4, lambda x, y: street(x, y), 'stair')      # skirt where stone and paving meet, seen from both sides
l = np.array([at(0, t) for t in np.linspace(0, WIDTH, 12)]); band(l[::-1] + d_ * .0, za, l[::-1] - d_ * .45, hp(*(l[::-1] - d_ * .45).T), 'stair')          # upper landing stone, so that the uneven platform meets the level first step
low = low.difference(Polygon([at(-.6, -side), at(END - .05, -side), at(END - .05, 0), at(END, 0), at(END, WIDTH), at(END - .05, WIDTH), at(END - .05, WIDTH + side), at(-.6, WIDTH + side)]))
for t0, t1, zf in ((-side, 0, foot_[0]), (WIDTH, WIDTH + side, foot_[-1])):     # sloping side walls with a block at the foot
    prof = [(-1., za + .36), (.1, za + .36), (END - 1.25, zf + .92), (END - .05, zf + .92)]
    for (s0, a0), (s1, a1) in zip(prof, prof[1:]):
        band([at(s0, t0), at(s1, t0)][::-1], [a1, a0], [at(s0, t1), at(s1, t1)][::-1], [a1, a0], 'curb'); lo = min(zf, 29.) - 1.
        for t, r in ((t0, -1), (t1, 1)):
            q = [(*at(s0, t), lo), (*at(s1, t), lo), (*at(s1, t), a1), (*at(s0, t), a0)]; q = q[::r]; add('curb', [q[0], q[1], q[2], q[0], q[2], q[3]])
    q = [(*at(END - .05, t0), lo), (*at(END - .05, t1), lo), (*at(END - .05, t1), zf + .92), (*at(END - .05, t0), zf + .92)][::-1]; add('curb', [q[0], q[1], q[2], q[0], q[2], q[3]]); q = [(*at(-1., t0), lo), (*at(-1., t1), lo), (*at(-1., t1), za + .36), (*at(-1., t0), za + .36)]; add('curb', [q[0], q[1], q[2], q[0], q[2], q[3]])
sheet(low.difference(APRON), meet(zl), 'grass'); sheet(low.intersection(APRON), meet(zl), 'platform', 1.)
rim = LineString(west)      # the low white wall
for r in getattr(rim, 'geoms', [rim]):
    r = np.array(r.segmentize(1.5).coords)
    if len(r) < 2: continue
    zt_ = hp(*r.T); i_, o_ = off(r, -.32), r; h = zt_ + .24; band(i_, h, o_, h, 'curb'); face(o_, np.minimum(zt_ - .3, hl(*off(r, .8).T) - .4), h, 'curb'); face(i_[::-1], zt_[::-1] - .1, h[::-1], 'curb'); KERB = globals().setdefault('KERB', []); KERB.append((i_, o_, zt_))
def wall(line, z0, z1):
    """What one bumps into; the free side lies on the left from a to b."""
    for a, b, p, q in zip(line, line[1:], z0, z1): walls.append([*np.round(a, 3), *np.round(b, 3), round(float(p), 2), round(float(q), 2)])
c = [W(*p) for p in shape.LINE][::-1]; c.append(c[0]); wall(c, [30.] * len(c), [60.] * len(c))
wall(inner, zt - .5, zt + 1.2); wall(outer[::-1], hl(*off(ledge, 1.).T)[::-1] - 1, top[::-1])
for i_, o_, z_ in KERB: wall(i_, z_ - .5, z_ + .9); wall(o_[::-1], z_[::-1] - 2, z_[::-1] + .9)
for t in (-side / 2, WIDTH + side / 2): b_ = [at(-1., t), at(END, t)]; [wall(q, [27.5] * 2, [za + 1.] * 2) for q in ([at(-1., t - side / 2), at(END, t - side / 2)], [at(END, t + side / 2), at(-1., t + side / 2)])]
lamps = [(x, y, float(hp(x, y))) for x, y in (at(-1.4, -side / 2), at(-1.4, WIDTH + side / 2), (1213.5, -301.0), (1226.8, -307.0), (1246.0, -306.4), (1266.0, -301.6), (1290.6, -289.2), (1290.6, -266.0), (1212.4, -255.4))]          # photos a304, 156, 205, by eye against the church
posts = [[round(x, 2), round(y, 2), .2, round(z - 1, 2), round(z + 5, 2)] for x, y, z in lamps]
if __name__ == '__main__':
    k = {n: np.concatenate(t) for n, t in F.items()}; c = k['step'][:, :, :2].mean(1); k['step'] = k['step'][~shapely.contains_xy(church.buffer(-.15), c[:, 0], c[:, 1])]; print({n: len(t) for n, t in k.items()}, 'walls', len(walls)); (HERE / 'data').mkdir(exist_ok=True)
    for n, t in k.items(): s = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); assert np.isfinite(t).all() and (n in ('wall', 'coping', 'step', 'curb', 'stair') or (s[:, 2] > 0).all()), n
    v = np.concatenate([k['platform'], k['grass']]).reshape(-1, 3); q = shapely.distance(out.exterior, shapely.points(v[:, :2])) < 1e-6
    if TREE is not None: d, i = TREE.query(v[q][:, :2]); print('step to the city along the border, cm: worst', (abs(v[q][:, 2] - CITY[i])[d < .3] * 100).max().round(1), 'at', v[q][d < .3][abs(v[q][:, 2] - CITY[i])[d < .3].argmax()].round(1))
    e = np.concatenate([np.stack([t[:, a], t[:, b]], 1) for t in (k['platform'], k['grass']) for a, b in ((0, 1), (1, 2), (2, 0))]); on = lambda p: shapely.distance(out.exterior, shapely.points(p)) < 1e-6; e = e[on(e[:, 0, :2]) & on(e[:, 1, :2]) & on(e[:, :, :2].mean(1))]; a, b = e[:, 0], e[:, 1]; low_ = [0, 0, .5]      # skirt: half a metre down along our border, no sky where the city's edge lies a few centimetres lower
    k['platform'] = np.concatenate([k['platform'], np.stack([a, a - low_, b - low_], 1), np.stack([a, b - low_, b], 1)]); print('skirt', len(e), 'edges', round(float(np.linalg.norm(a - b, axis=1).sum())), 'of', round(out.length), 'm')
    np.savez(HERE / 'cache/floor.npz', **{n: t.astype('f4') for n, t in k.items()}); (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=walls, posts=posts, lamps=lamps)))
    (HERE / 'place.json').write_text(json.dumps(dict(name='Panteão Nacional', add='addPanteao', outline=OUT, hide=[], noCars=[[list(p) for p in np.round(plat.exterior.coords, 2).tolist()]])))
    print('platform', hp(*np.array(plat.exterior.coords).T).round(2)[::6]); r = hp(XX, YY) - G; q = inside(plat.buffer(-1.2).difference(church.buffer(1.5)).difference(rings[-1].buffer(1.))); print('platform against the scan, cm', (np.percentile(r[q], [1, 5, 50, 95, 99]) * 100).round(1)); q = inside(low.buffer(-1.)); print('grass against the scan, cm', (np.percentile((hl(XX, YY) - G)[q], [1, 5, 50, 95, 99]) * 100).round(1))
    if '--map' in sys.argv:
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (1100, 900), 'white'); D = ImageDraw.Draw(im); T = lambda p: ((p[0] - 1190) * 10, (-228 - p[1]) * 10); col = dict(podium=(235, 225, 205), step=(200, 180, 150), platform=(190, 190, 185), coping=(240, 120, 60), wall=(90, 80, 70), grass=(130, 170, 100), stair=(235, 215, 160), curb=(250, 170, 60),  stairs=(230, 200, 90))
        for n, t in k.items(): [D.polygon([T(p) for p in q], fill=col[n], outline=(150, 150, 150)) for q in t]
        for w in walls: D.line([T(w[:2]), T(w[2:4])], fill=(200, 0, 0), width=2)
        im.save(sys.argv[sys.argv.index('--map') + 1])
