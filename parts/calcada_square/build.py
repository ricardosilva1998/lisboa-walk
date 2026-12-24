# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paving of the rest of Rossio round the accepted corner (parts/calcada): the wave field, the pavements before all four rows, their kerbs.
blender -b --factory-startup -P parts/calcada_square/build.py [-- --tex] [--loose]   (run corner.py first; --tex remakes the textures, --loose skips the light map check, --out new writes the worn paving (wear.py) to cache/new/ and leaves the live files alone)
Everything the corner can already do is run from its own build.py (base.py). Two levels: laid stones with joints and wear near the walking lines, single flat slabs elsewhere."""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils.geometry import delaunay_2d_cdt
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
import base, tex
G = base.load(); G['HERE'] = HERE; stones = G['stones']; smooth = stones.smooth
REPAIRS = [(27.2, -95.0, 1.7, 1.1, .3, 1.05), (31.4, -98.6, 1.3, 1.9, -.4, .88), (19.5, -94.5, 2.3, .9, -.1, .92), (11.6, -89.7, 1.8, 1.3, .15, 1.06), (-9.4, -89.9, 1.5, 1.2, .5, .9), (38.1, -82.4, 1.5, 1.1, .2, .9), (37.6, -80.6, .9, .9, .7, 1.05)]      # patches where the stones were taken up and laid again in another direction: x, y, sides, turn, tone (estimate)
if '--tex' in arg or len(list((HERE / 'tex').glob('*.webp'))) < 22: tex.main(stones)
S = json.loads((HERE / 'seam.json').read_text()); NF = json.loads((HERE.parent.parent / 'layout.json').read_text())['fountain_north']; rng = G['rng'] = np.random.default_rng(2022)
G['JOINTS'] = []; coll = G['coll'] = bpy.data.collections.new('calcada_square'); bpy.context.scene.collection.children.link(coll); report = G['report']
Z0, KW, KO, KI, KS, PX0, PX1, FX, FY, W_u, W_v, XS, offset, inside, waves = (G[k] for k in 'Z0 KW KO KI KS PX0 PX1 FX FY W_u W_v XS offset inside waves'.split())
A = lambda *p: np.array(p, float)

# ---------- lines on the ground, all with the paving on their left. OSM = kerb ways 696491835 (square), 1096772831 (north and east), 1304323353 (south), moved nowhere unless said
def dense(p, step=.5):
    p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], max(2, round(d[-1] / step) + 1)); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]


def soft(p, r=1.1):      # map corners rounded over about r metres, ends kept
    q = dense(p, .25); n = int(3 * r / .25); w = np.exp(-.5 * (np.arange(-n, n + 1) * .25 / r) ** 2); w /= w.sum(); e = np.r_[2 * q[0] - q[n:0:-1], q, 2 * q[-1] - q[-2:-n - 2:-1]].reshape(-1, 2)
    return dense(np.stack([np.convolve(e[:, i], w, 'valid') for i in (0, 1)], 1), .5)


G['corner_rim'] = G['RIM']; near_y = G['RIM'][1:-1]                         # the corner's rounded south side, then the straight east side and the north arc of the map way
NORTH = soft([(23.2, 45), (23.2, 57.9), (22.9, 60.6), (21.8, 63.8), (20.5, 66.0), (18.7, 67.8), (16.9, 69.1), (15.4, 69.8), (13.7, 70.5), (11.4, 71.0), (9.1, 71.1), (-9.5, 70.9), (-11.1, 70.8), (-12.8, 70.3), (-14.8, 69.6), (-17.4, 67.9), (-18.6, 66.8), (-20.1, 64.8), (-21.1, 62.9), (-21.7, 61.2), (-22.3, 58.1), (-22.4, 54.9), (-22.4, 45)], .8)
RIM = G['RIM'] = np.concatenate([[(-22.4, 0.)], near_y, dense([near_y[-1], (23.2, 45)], 5)[1:-1], NORTH, dense([(-22.4, 45), (-22.4, 0)], 5)[1:]])
G['SY1'] = 1e9
WEST = soft([(-33.4, -77.99), (-33.4, 82.5), (-34.2, 86), (-37, 88.4), (-41, 89.2), (-58, 89.2)])                         # estimate north of y 82: the road part stops there too
SOUTHWEST = soft([(-39., -104), (-38.6, -97), (-37.6, -88), (-35.2, -81.6), (-33.4, -79.6), (-33.4, -78)], 1.4)          # Rua Aurea's west kerb; estimate between the map's x -38.9 at y -101 and the corner's end
EAST = soft([(-34.2, 105), (-33.4, 100), (-32.8, 97.8), (-25.6, 91.6), (-23.5, 90.2), (-21.3, 88.8), (-17.2, 86.9), (-14.0, 85.6), (-11.1, 84.8), (-8.7, 84.3), (-5.5, 84.0), (15.2, 84.1), (17.0, 84.0), (18.8, 83.8), (20.9, 83.3), (23.2, 82.5), (25.1, 81.6), (26.6, 80.8), (27.8, 80.0), (28.8, 79.2), (30.1, 78.0),
             (31.5, 76.0), (33.1, 72.9), (34.6, 69.6), (35.2, 65.4), (34.7, -1.0), (34.1, -77.7), (34.2, -79.3), (34.5, -81.0), (35.1, -82.9), (36.1, -85.3), (37.4, -87.4), (39.3, -89.5), (40.8, -90.9), (42.8, -92.1), (44.7, -92.8), (47.2, -93.5), (49.9, -93.7), (62, -93.9)])
SOUTH = soft([(62, -99.7), (44, -99.4), (40, -98.9), (36.8, -98.1), (32.5, -95.6), (29.2, -92.4), (27.1, -89.5), (26.7, -88.7), (25.6, -86.9), (24.9, -85.4), (23.9, -82.2), (23.5, -80.9), (23.0, -80.3), (22.4, -80.4), (20.3, -81.5), (18.1, -82.3), (15.9, -82.7), (13.2, -82.8), (.9, -82.7), (-10.6, -82.5), (-12.6, -82.3)], .7)
SOUTH_W = soft([(-29.21, -84.), (-30.3, -88.2), (-30.7, -89.9), (-31.6, -94), (-32.1, -97.1), (-32.2, -103)])
turn = int(np.nonzero(SOUTH[:, 1] > -88.7)[0][0]); wide = int(np.nonzero(SOUTH[:, 0] < 38.7)[0][0])                   # photo 82: from the crossing of Rua Augusta on the kerb is broad and turns west (radius 2.6 m); a lane of larger setts runs in there, its own kerb almost level with the road
BEND = A(*[(SOUTH[turn, 0] - 2.25 + 2.6 * math.cos(t), -90 + 2.6 * math.sin(t)) for t in np.linspace(math.pi / 6, math.pi / 2, 9)]); EDGE, EW = np.r_[SOUTH[wide:turn], BEND, dense([BEND[-1], (-24, -87.4)])[1:]], .8
tuck = offset(SOUTH, KW - .02); nose = int(np.hypot(*(tuck - (21.2, -81.49)).T).argmin()); ISLE, IW = soft([(19.5, -83.9), (22.4, -83.9), (23.0, -83.2), (23.0, -82.5), (22.4, -82.0), tuple(tuck[nose])], .3), .18
KERBS = dict(west=WEST, southwest=SOUTHWEST, east=EAST, south=SOUTH, south_w=SOUTH_W)
xk = lambda y: np.interp(y, [-77.7, -1., 65.4], [34.1, 34.7, 35.2]); xw = lambda y: np.interp(y, [-90.2, -4.8, 3.2, 88.7], [47.8, 48.4, 48.4, 49.1]); wall = lambda x: -101.71 + .0175 * x - .1      # east kerb and east wall over y, south wall over x
EY0, EY1, EYS = -77., 64., -88.; WY0, WY1 = G['FINE_Y'], 82.
DROPS = [(-33.4, -.1, 2.8, .085), (34.7, -1., 2.8, .085), (18.2, -82.2, 5.1, .085), (36.8, -98.1, 2.8, .085), (39.3, -89.5, 2.8, .085), (-17.2, 86.9, 2.8, .085), (-32.1, -97.1, 2.8, .085), (24.6, 81.8, 8., .085), (-17.4, 67.9, 2.8, .045), (23.2, -.8, 2.8, .045), (-22.4, -.1, 2.8, .045)]      # x, y, half length, depth. Map: kerbs where people cross; the long one: taxi rank (325); the last three on the square

# ---------- ground kept exactly level: trees, stairs, stands (x, y, half size beyond PIT)
way = lambda key: [point(l) for l in (HERE.parent.parent / 'reference/osm-local.txt').read_text().splitlines() if l.startswith('N ') and key in l]
point = lambda l: [float(v) for v in l[l.rindex('(') + 1:l.rindex(')')].split(',')]
have = [tuple(t) for t in G['TREES']]; G['TREES'] += [t for t in way("'natural': 'tree'") if min(math.hypot(t[0] - a, t[1] - b) for a, b in have) > 1.5]
G['PLANTED'] = list(G['TREES']); G['TREES'] += [[19.4, -65.5], [12., -84.8], [35.6, -64.6], [35.6, -63.2], [35., -50.], [35.1, -46.], [38.9, -6.3], [41.7, 6.9], [19., -86.5], [-3., -101.65]] + [[x, -84.8] for x in np.arange(4., 13, 1.6)]   # parts/street/NOTES.md
METRO = [(38.85, -17.55, 41.95, -7.15), (38.85, 7.65, 41.95, 14.95)]                                                       # stair holes: x0, y0, x1, y1; the inner edges of parts/street, 5 cm further under its walls


def apart(line, x, y, reach=1e9):
    """Distance to a line of points."""
    x, y = np.ravel(x), np.ravel(y); d = np.full(len(x), 1e9)
    for a, b in zip(line[:-1], line[1:]):
        k = np.nonzero((x > min(a[0], b[0]) - reach) & (x < max(a[0], b[0]) + reach) & (y > min(a[1], b[1]) - reach) & (y < max(a[1], b[1]) + reach))[0] if reach < 1e8 else slice(None)
        e = b - a; t = np.clip(((x[k] - a[0]) * e[0] + (y[k] - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1); d[k] = np.minimum(d[k], np.hypot(x[k] - a[0] - t * e[0], y[k] - a[1] - t * e[1]))
    return d


WALK = [A((36.7, -101), (27, -88), (16, -82.7), (15.7, -74.8), (-20, -73), (-33.4, -75.8), (-45, -60), (-46, -45)), A((15.7, -74.8), (12, -60), (11, -40), (4, -12))]       # Rua Augusta to Cafe Nicola and to the monument
walked = lambda x, y: np.minimum(*(apart(w, x, y) for w in WALK)); FINE, MID, LAID = 12., 25., 8.      # metres from a walking line: fine ground, medium ground, stones with joints and wear
old_low, old_height, old_tone = G['lowered'], G['height'], G['tone']


def lowered(x, y):
    """The corner's dropped kerb, let up again south of it, and the other crossings: 8.5 cm down over 3 m of kerb, 1.2 m ramps."""
    x, y = np.asarray(x, float), np.asarray(y, float); z = old_low(x, y) * np.clip((y + 80.4) / 1.2, 0, 1); fx, fy = np.ravel(x), np.ravel(y); add = np.zeros(len(fx))
    for cx, cy, half, deep in DROPS:
        k = np.hypot(fx - cx, fy - cy) < half + 3.2
        if k.any(): l, w = min([(l, KW) for l in KERBS.values()] + [(RIM, KS)], key=lambda q: apart(q[0], [cx], [cy])[0]); d = apart(l, fx[k], fy[k]); s = np.sqrt(np.maximum((fx[k] - cx) ** 2 + (fy[k] - cy) ** 2 - d ** 2, 0)); add[k] = np.maximum(add[k], deep * np.clip((half - s) / 1.2, 0, 1) * np.clip((w + 1.2 - d) / 1.2, 0, 1))
    if lowered.lane: add = np.maximum(add, .085 * smooth(19.8, 21., fx))      # the kerb between lane and road
    return np.maximum(z, add.reshape(np.shape(x)))


lowered.lane = False


def height(x, y):
    """The corner's relief everywhere, level along kerbs, walls, stairs, trees and where another part's floor begins."""
    x, y = np.asarray(x, float), np.asarray(y, float); sq = (x > -24) & (x < 24.5) & (y > -76) & (y < 72); w = x < -30; e = np.full(np.size(x), 9.)
    if (~sq).any():
        for l, k in [(l, KW) for l in KERBS.values()] + [(EDGE, EW), (ISLE, IW)]: e = np.minimum(e, apart(l, x, y, 3) - k)
        for tx, ty in G['TREES']: e = np.minimum(e, np.maximum(abs(x.ravel() - tx), abs(y.ravel() - ty)) - G['PIT'] - .3)
        for a, b, c, d in METRO: e = np.minimum(e, np.maximum(np.maximum(a - x, x - c), np.maximum(b - y, y - d)).ravel())
        for l in (dense([(-28.92, -83.95), (-12.52, -82.8)], 4), A((29, -101.4), (62, -101.4)), A((-31, wall(-31)), (29.7, wall(29.7))), A((47.8, -90.2), (48.4, -4.8), (48.4, 3.2), (49.1, 88.7)), A((-30, 99.6), (35.9, 99.6))): e = np.minimum(e, apart(l, x, y, 3))
        e = e.reshape(x.shape); e = np.where(w, np.minimum(e, x - PX0 - 1), e)
    flat = Z0 + (.0072 * G['W_big'](x, y) + .0026 * G['W_mid'](x, y)) * smooth(0, 1.1, np.reshape(e, x.shape)) - lowered(x, y)
    return np.where(sq, old_height(x, y), flat) if sq.any() else flat


def tone(x, y, square):
    """The corner's wear; on the new pavements dirt gathers along their own kerbs and walls."""
    x, y = np.asarray(x, float), np.asarray(y, float); sq = (x > -24) & (x < 24.5) & (y > -76) & (y < 72); w = (x < -30) & (y > -78.5) & (y < WY1 + .1); out = np.ones((len(x), 4))
    if sq.any(): out[sq] = old_tone(x[sq], y[sq], True); r = np.hypot(x[sq] - NF['centre'][0], y[sq] - NF['centre'][1]) - NF['basin_outer_radius']; out[sq, :3] *= (1 - .32 * np.exp(-np.maximum(r, 0) / .12) - .12 * np.exp(-np.maximum(r, 0) / .8))[:, None]
    if w.any(): out[w] = old_tone(x[w], y[w], False)
    o = ~(sq | w)
    if o.any():
        a, b = x[o], y[o]; v = .90 + .040 * G['T_big'](a, b) + .045 * G['T_mid'](a, b) + .034 * G['T_small'](a, b); h = .011 * G['T_hue'](a, b); v = v - .06 * smooth(1.35, 2.4, G['T_mid'](a + 40, b) + .5 * G['T_small'](a, b + 40)); d = walked(a, b); v = v + .05 * np.exp(-(d / 1.6) ** 2) - .05 * np.exp(-((d - 5) / 2.2) ** 2) * (1 + G['T_small'](a + 20, b))      # paler where people walk, dirtier beside it
        for l in KERBS.values(): v = v - .14 * np.exp(-np.maximum(apart(l, a, b, 2) - KW, 0) / .14)
        v = np.clip(v, .38, 1); out[o, :3] = np.clip(np.stack([v * (1 + h), v, v * (1 - 1.5 * h)], 1), 0, 1)
    return out


G.update(lowered=lowered, height=height, tone=tone); mats = {t: G['material'](f'calcada_{t}', t) for t in ('wave', 'plain', 'field', 'lioz', 'kerb', 'grate', 'steel')}; G['LIOZ'], G['KERB'] = mats['lioz'], mats['kerb']
TILE = 20.; GROUND = []      # outlines of all small-stone paving, for the litter


def tiled(name, co, fa, uv, col, mat, own_lm=None, flat=False):
    """One mesh for every 20 m square of ground, so far ones can be left out or simplified."""
    co, uv, col, fa = np.asarray(co), np.asarray(uv), np.asarray(col), [tuple(f) for f in fa]; lm = co[:, :2] if own_lm is None else np.asarray(own_lm)
    c = np.array([co[list(f), :2].mean(0) for f in fa]); key = [tuple(k) for k in np.floor(c / TILE).astype(int)]
    for k in sorted(set(key)):
        f = [f for f, q in zip(fa, key) if q == k]; used = np.unique([i for g in f for i in g]); new = np.full(len(co), -1); new[used] = np.arange(len(used))
        G['mesh'](f'{name}_{k[0]}_{k[1]}'.replace('-', 'm'), co[used], [[new[i] for i in g] for g in f], uv[used], G['norm01'](lm[used]), col[used], mat, flat)


def real(co, fa):
    """Without the zero-width triangles that lie along straight edges: they stand upright and spoil the shading round them."""
    return [f for f in fa if abs((co[f[1]][0] - co[f[0]][0]) * (co[f[2]][1] - co[f[0]][1]) - (co[f[1]][1] - co[f[0]][1]) * (co[f[2]][0] - co[f[0]][0])) > 2e-4]


def area(name, outer, mat, uv, holes=(), keep=(), warp=None, z=None, dark=1., even=False, near=(.5, 1., 2.)):
    """Paving filled with triangles, finer near the walking lines. outer and holes: outlines; keep: points (x, y, z) that must be corners, taken from the neighbour; warp: from drawing to place."""
    at = warp or (lambda x, y: (x, y)); outer = np.asarray(outer, float); q = []
    for a, b in zip(outer, np.roll(outer, -1, 0)): m = np.array(at(*((a + b) / 2)[:, None])).T; g = near[0] * 1.2 if walked(*m.T)[0] < MID else 1.5; q.append(dense([a, b], g)[:-1])
    ring = np.concatenate(q)
    if len(keep):      # on the seam the neighbour's corners replace ours
        k = np.asarray(keep)[:, :2]; bad = np.array([(np.hypot(*(k - p).T) < 1e-3).any() for p in ring]); close = np.array([np.hypot(*(k - p).T).min() < .25 and not b for p, b in zip(ring, bad)]) & np.array([apart(k, [p[0]], [p[1]])[0] < 2e-3 for p in ring]); ring = ring[~(bad | close)]
    pts, edges = [], []
    def loop(p): n = sum(map(len, pts)); pts.append(p); edges.extend((n + i, n + (i + 1) % len(p)) for i in range(len(p)))
    if len(keep): ring = weave(ring, np.asarray(keep)[:, :2], outer)
    loop(ring)
    for h in holes: loop(np.asarray(h) if len(h) > 20 else np.concatenate([dense([a, b], .6)[:-1] for a, b in zip(h, np.roll(h, -1, 0))]))      # a curve is shared point by point with what fills it
    lo, hi = outer.min(0), outer.max(0); i, j = np.meshgrid(np.arange(math.floor(lo[0] / near[0]), math.ceil(hi[0] / near[0]) + 1), np.arange(math.floor(lo[1] / near[0]), math.ceil(hi[1] / near[0]) + 1)); i, j = i.ravel(), j.ravel(); g = np.c_[i, j] * near[0] + .01
    d = walked(*at(g[:, 0], g[:, 1])); every = np.where(d < FINE, 1, np.where(d < MID, round(near[1] / near[0]), round(near[2] / near[0]))); g = g[(i % every == 0) & (j % every == 0)]; every = every[(i % every == 0) & (j % every == 0)] * near[0]
    ok = inside(outer, g)
    for l in [np.r_[outer, outer[:1]]] + [np.r_[h, h[:1]] for h in holes]: ok &= apart(l, *g.T) > .4 * every
    pts.append(g[ok]); co, _, fa, *_ = delaunay_2d_cdt([tuple(p) for p in np.concatenate(pts)], edges, [], 0, 1e-5); co = np.array(co); mid = np.array([co[list(f)].mean(0) for f in fa]); good = inside(outer, mid)
    for h in holes: good &= ~inside(np.asarray(h), mid)
    fa = real(co, [tuple(f) for f, k in zip(fa, good) if k]); X, Y = at(co[:, 0], co[:, 1]); H = height(X, Y) if z is None else z(X, Y) if callable(z) else np.full(len(X), z)
    if z is None or callable(z):
        for l, w in [(l, KW) for l in KERBS.values()] + [(EDGE, EW), (ISLE, IW)]: H = H - .012 * (apart(l, X, Y, 2) < w - .01)      # what runs on under a kerb lies clearly below its top
    if len(keep):
        k = np.asarray(keep)
        for n, p in enumerate(co): e = np.hypot(k[:, 0] - p[0], k[:, 1] - p[1]); H[n] = k[e.argmin(), 2] if e.min() < 1e-3 else H[n]
    i, j, k = fa[0]
    if (X[j] - X[i]) * (Y[k] - Y[i]) < (Y[j] - Y[i]) * (X[k] - X[i]): fa = [f[::-1] for f in fa]
    if z is None or callable(z): GROUND.append((np.array(at(*outer.T)).T, [np.array(at(*np.asarray(h).T)).T for h in holes]))
    c = np.full((len(X), 4), (.92, .92, .92, 1)) if even else tone(X, Y, None); c[:, :3] *= dark; tiled(name, np.c_[X, Y, H], fa, uv(co[:, 0], co[:, 1]), c, mat)


def weave(ring, k, outer):
    """Puts the neighbour's points into an outline, each on the side it lies on."""
    s = lambda p: min(((np.linalg.norm(p - a - t * (b - a)), i + t) for i, (a, b) in enumerate(zip(outer, np.roll(outer, -1, 0))) for t in [np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)]))[1]
    p = np.r_[ring, k]; return p[np.argsort([s(q) for q in p], kind='stable')]


field_uv = lambda x, y: np.c_[(x + .02 * W_u(x, y)) / 7.2, (y + .02 * W_v(x, y)) / 7.2]
strip_uv = lambda x0, u0, v0: lambda x, y: np.c_[(x - x0 + u0 + .02 * W_u(x, y)) / 7.2, (y + v0 + .02 * W_v(x, y)) / 7.2]      # as the corner lays its strips
rect = lambda x0, y0, x1, y1: A((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def course(line, d, w, drop, s0=0., s1=None):
    """Kerb stones along a line from s0 to s1; short on bends. As the corner's course(), with lengths by place."""
    c = offset(line, d); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; P = lambda t: np.array([np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])]); s1 = s[-1] if s1 is None else s1; at = [s0]
    while at[-1] < s1 - 1e-6:
        t = at[-1]; u, v, m = P(t), P(min(t + 1, s[-1])), P(min(t + 2, s[-1])); a, b = v - u, m - v; bend = abs(a[0] * b[1] - a[1] * b[0]) > .015; a, b = P(min(t + .2, s[-1])) - u, P(min(t + .6, s[-1])) - P(min(t + .4, s[-1])); sharp = abs(a[0] * b[1] - a[1] * b[0]) / .04
        ln = .2 if sharp > .35 and w < .3 else rng.uniform(.35, .5) if sharp > .1 else rng.uniform(.55, 1.05 if bend else 1.7) if walked([u[0]], [u[1]])[0] < MID else rng.uniform(1., 1.3) if bend else rng.uniform(1.3, 2.4)
        at.append(s1 if s1 - t - ln < .6 else t + ln)
    p = np.array([P(t) for t in at]); a = np.diff(p, axis=0); ln = np.linalg.norm(a, axis=1); a /= ln[:, None]; ang = np.unwrap(np.arctan2(a[:, 1], a[:, 0])); half = np.r_[0, np.tan(np.diff(ang) / 2), 0]
    return [(tuple(p[i]), tuple(a[i]), ln[i], (-a[i, 1], a[i, 0]), w, drop, half[i], -half[i + 1]) for i in range(len(a))]


def laid(name, items, **k):
    """slabs() of the corner, worn stones near the walking lines and plain ones elsewhere, 20 m squares apart."""
    if not items: return
    m = np.array([(i[0][0] + i[1][0] * i[2] / 2, i[0][1] + i[1][1] * i[2] / 2) for i in items]); close = walked(*m.T) < LAID; key = [(bool(c), *q) for c, q in zip(close, np.floor(m / TILE).astype(int).tolist())]; free = dict(FINE_Y=G['FINE_Y'], CORNER_X=G['CORNER_X'])
    for q in sorted(set(key)): G['FINE_Y'] = G['CORNER_X'] = 1e9 if q[0] else -1e9; G['slabs'](f'{name}_{q[1]}_{q[2]}{"" if q[0] else "_far"}'.replace('-', 'm'), [i for i, r in zip(items, key) if r == q], **k)
    G.update(free)


def flags(name, items, tint, calm):
    """Slabs of a far belt: one flat face each 8 mm apart. items: (corner, along, length, across, width)."""
    co, uv, col, fa = [], [], [], []
    for (ox, oy), (ax, ay), ln, (bx, by), w in items:
        k = len(co); j = .004; u, v = rng.uniform(0, 1, 2); q = calm(ox, oy); c = rng.uniform(.74 + .12 * q, 1.12 - .09 * q) * (1 - (rng.random() ** 1.3 * (1 - .75 * q) + .43 * .75 * q) * np.array([0, .09, .17])) * tint; z = rng.uniform(-.0012, .0012)
        for s, t in ((j, j), (ln - j, j), (ln - j, w - j), (j, w - j)): co.append((ox + ax * s + bx * t, oy + ay * s + by * t, z)); uv.append((u + s / 2.4, v + t / 2.4)); col.append((*c, 1))
        fa.append((k, k + 1, k + 2, k + 3) if ax * by - ay * bx > 0 else (k + 3, k + 2, k + 1, k))
    co, col = np.array(co), np.array(col); col[:, :3] *= .62 + .42 * tone(co[:, 0], co[:, 1], None)[:, 1:2]; co[:, 2] += height(co[:, 0], co[:, 1]); tiled(name, co, fa, uv, np.clip(col, 0, 1), mats['lioz'], flat=True)


def rows(y0, y1, a, b, tint, name, at=None, turn=None, calm=lambda x, y: 1.):
    """Belt along a wall: courses run from the wall line a(y) to b(y), joints staggered (295). Drawn along y; at and turn put points and directions elsewhere. A dark bed 3 cm down shows in the joints. calm 1: slabs of one belt differ in brightness more than in colour (1000); 0: as mixed as the corner's."""
    out = []; y = y0
    while y < y1 - 1e-6:
        w = rng.uniform(.58, .64); w = y1 - y if y1 - y - w < .4 else w; x, end = a(y), b(y); sg = np.sign(end - x); first = True
        while abs(end - x) > 1e-6:
            left = abs(end - x); ln = left if left < 1.2 else rng.uniform(.6, 1.05) * (rng.uniform(.5, 1) if first else 1); first = False; out.append(((x, y), (sg, 0.), ln, (0., 1.), w)); x += sg * ln
        y += w
    bed = A(*[(a(y), y) for y in np.linspace(y0, y1, 9)], *[(b(y), y) for y in np.linspace(y1, y0, 9)])
    if at: out = [(at(*o), turn(*p), ln, turn(*q), w) for o, p, ln, q, w in out]; bed = A(*[at(*p) for p in bed])
    close = walked(*np.array([o[0] for o in out]).T) < LAID; G.update(HUE=lambda p: p * .25 + .43 * .75, SPREAD=(.86, 1.03)); laid(name, [(*o, 0) for o, c in zip(out, close) if c], tint=tint); G.update(HUE=lambda p: p, SPREAD=(.74, 1.12)); flags(name + '_flat', [o for o, c in zip(out, close) if not c], np.array(tint), calm); area(name + '_bed', bed, mats['field'], field_uv, z=Z0 - .03, dark=.3, near=(2., 4., 8.))


def patches(x0, x1):
    """Builds the repaired spots between x0 and x1 and gives their outlines, to be left out of the paving round them."""
    out = []
    for n, (x, y, a, b, t, k) in enumerate(REPAIRS):
        if x0 < x < x1: c, s = math.cos(t), math.sin(t); p = A(*[(x + u * a / 2 * c - v * b / 2 * s, y + u * a / 2 * s + v * b / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); out.append(p); c, s = math.cos(t + .75), math.sin(t + .75); area(f'calcada_repair{n}', p, mats['field'], lambda x, y: field_uv(x * c + y * s + 2.1 * n, y * c - x * s), dark=k)
    return out


# ---------- the square
sq = np.array(S['square']); inner = offset(RIM, KS - .02)[:-1]


ARC = soft([(1.1, -20.7), (2.1, -22.3), (2.7, -23.1), (5.1, -24.9), (7.9, -25.9), (10.8, -25.9), (13.7, -25.0), (16.1, -23.2), (17.8, -20.8), (18.5, -18.7), (18.6, -16.0), (18.0, -13.4), (16.6, -11.0), (14.6, -9.2), (12.1, -8.0), (9.4, -7.6)], .6)      # map way 542126931: pale stones round a steel grating, straight edge towards the monument (179, 219)


def waves_field():
    """Like area(), but one side is the ragged edge of the corner's own mesh."""
    on = sq[:, 3] > 0; p = np.roll(sq, -int(np.nonzero(~on)[0][0]), 0); on = p[:, 3] > 0; k = np.nonzero(on)[0]; run = max(np.split(k, np.nonzero(np.diff(k) > 1)[0] + 1), key=len); run = p[run]      # the corner's loop is counterclockwise, ours runs back
    run = run[::-1]; near_ = lambda p: np.hypot(*(inner - p).T).argmin(); i, j = near_(run[-1, :2]), near_(run[0, :2])
    arc = inner[i:j + 1] if i < j else np.r_[inner[i:], inner[:j + 1]]; arc = arc[(np.hypot(*(arc - run[-1, :2]).T) > .15) & (np.hypot(*(arc - run[0, :2]).T) > .15)]; arc = np.concatenate([dense([a, b], .6 if walked([a[0]], [a[1]])[0] < MID else 1.5)[:-1] for a, b in zip(arc[:-1], arc[1:])] + [arc[-1:]])
    outer = np.r_[run[:, :2], arc]; pts = [outer]; n = len(outer); edges = [(a, (a + 1) % n) for a in range(n)]; st = .5
    a, b = np.meshgrid(np.arange(-46, 48), np.arange(-152, 146)); a, b = a.ravel(), b.ravel(); g = np.c_[a, b] * st + .01; w = walked(*g.T); ev = np.where(w < FINE, 1, np.where(w < MID, 2, 4)); m = (a % ev == 0) & (b % ev == 0); g, ev = g[m], ev[m]
    t = np.arange(96) * math.pi / 48; edge_ = [np.array(i[0]) for i in rim] + [ARC[-1]]; cut = [np.concatenate([dense([a, b], .5)[:-1] for a, b in zip(edge_, edge_[1:] + edge_[:1])]), np.array(NF['centre']) + (NF['basin_outer_radius'] - .03) * np.c_[np.cos(t), np.sin(t)]]      # the grating and the north basin, whose wall reaches below the paving
    clear = lambda p: inside(outer, p) & ~inside(cut[0], p) & ~inside(cut[1], p); m = clear(g)
    for l in (outer, *cut): m &= apart(np.r_[l, l[:1]], *g.T) > .4 * ev * st
    g = g[m]
    for l in cut: n = len(pts[0]); pts[0] = np.r_[pts[0], l]; edges += [(n + a, n + (a + 1) % len(l)) for a in range(len(l))]
    co, _, fa, *_ = delaunay_2d_cdt([tuple(p) for p in np.r_[pts[0], g]], edges, [], 0, 1e-6); co = np.array(co); mid = np.array([co[list(f)].mean(0) for f in fa]); fa = real(co, [tuple(f) for f, q in zip(fa, clear(mid)) if q])
    GROUND.append((outer, cut)); x, y = co.T; z = height(x, y) - .005 * (G['inset'](x, y) < KS - .01)
    for q in run: e = np.hypot(x - q[0], y - q[1]); z[e.argmin()] = q[2]; assert e.min() < 1e-4
    tiled('calcada_square', np.c_[x, y, z], fa, G['wave_uv'](x, y), tone(x, y, True), mats['wave'])


rim = course(ARC, 0, .5, 0); waves_field(); drop = Z0 + .06; STEP = G['STEP']; G['TREES'] += [[x, y] for x, y in ARC[::3]]
side_ = ARC[-1] - ARC[0]; lean_ = lambda i: (side_ @ i[1]) / (side_ @ i[3]); rim[0], rim[-1] = (*rim[0][:6], lean_(rim[0]), rim[0][7]), (*rim[-1][:6], rim[-1][6], lean_(rim[-1])); ends = [ARC[0] + .5 * (np.array(rim[0][3]) + lean_(rim[0]) * np.array(rim[0][1])), ARC[-1] + .5 * (np.array(rim[-1][3]) + lean_(rim[-1]) * np.array(rim[-1][1]))]      # both ends lie on the straight side
laid('calcada_grating_rim', rim, tint=(.95, .92, .88)); area('calcada_grating', np.array([ends[0], *[np.array(i[0]) + .5 * (np.array(i[3]) + i[6] * np.array(i[1])) for i in rim[1:]], ends[1]]), mats['steel'], lambda x, y: np.c_[x, y / 2], even=True, near=(1., 2., 4.)); GROUND.pop()
for nm, line, d, w, dr, lift in (('calcada_kerb_square', RIM, 0, KO + .05, drop - STEP, -STEP), ('calcada_kerb_square_inner', RIM, KO, KI, STEP + .03, 0.)):
    # the loop is cut open where the corner's stones begin and end: measured along the corner's own line, found again on ours
    old = offset(G['corner_rim'], d); o = np.r_[0, np.cumsum(np.linalg.norm(np.diff(old, axis=0), axis=1))]; P0, P1 = [np.array([np.interp(t, o, old[:, 0]), np.interp(t, o, old[:, 1])]) for t in S[nm]]
    c = offset(RIM, d); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    def where(p): e = np.diff(c, axis=0); t = np.clip(((p - c[:-1]) * e).sum(1) / np.maximum((e ** 2).sum(1), 1e-12), 0, 1); i = np.linalg.norm(p - c[:-1] - t[:, None] * e, axis=1).argmin(); return s[i] + t[i] * (s[i + 1] - s[i])
    a, b = where(P1), where(P0); laid(nm, course(RIM, d, w, dr, a) + course(RIM, d, w, dr, 0., b), follow=False, lift=lift)

# ---------- west pavement, north of the corner: the same strips up to the end of the row
N, E = (0., 1.), (1., 0.)
strips = {'a': (2.9, 1.7), 'b': (4.6, 4.9), 'c': (0., 0.)}
for k, (u0, v0) in strips.items(): x0, x1 = XS[k]; area(f'calcada_west_{k}', rect(x0, WY0, x1 + (.02 if k == 'c' else 0), WY1), mats['plain'], strip_uv(x0, u0, v0), keep=S[f'calcada_pavement_{k}'])
d0, d1 = XS['drain']; grate_uv = lambda x, y: np.c_[y / .6, (x - d0) / .3]; area('calcada_west_drain', rect(d0, WY0, d1, WY1), mats['grate'], grate_uv, keep=S['calcada_drain'], near=(.6, 2.4, 6.))


def run(a, b, lo, hi):
    out = []; t = a
    while t < b - 1e-6: ln = rng.uniform(lo, hi); ln = b - t if b - t - ln < lo * .6 else ln; out.append((t, ln)); t += ln
    return out


def strip(x0, x1, y0, y1): return [((x0, t), N, ln, E, x1 - x0, 0) for t, ln in run(y0, y1, .8, 1.7)]      # slab strip along y


PINK = (.87, .82, .81)
laid('calcada_west_strips', strip(*XS['s1'], S['calcada_slabs_strips'][0], WY1) + strip(*XS['s2'], S['calcada_slabs_strips'][1], WY1), tint=PINK, side='skirt')
rows(S['calcada_slabs_facade'], WY1, lambda y: XS['face'], lambda y: d0, (.66, .65, .64), 'calcada_west_belt', calm=lambda x, y: smooth(-26.6, -8., y))      # from the corner's mix to an even belt
w0 = S['calcada_kerb_west']; laid('calcada_kerb_west', course(WEST, 0, KW, drop, w0 + 77.99), follow=False, tint=(.88, .95, 1.04))
end = offset(WEST, KW); end = end[(end[:, 1] > WY1 + .3)]; end = end[end[:, 0] > -57.9]
area('calcada_west_end', np.r_[[(XS['face'], WY1), (PX1 - KW + .02, WY1)], end, [(-57.9, 86.7), (XS['face'], 86.7)]], mats['field'], field_uv)
area('calcada_west_street', rect(-58, -4.2, XS['face'], 4.), mats['field'], field_uv)                                      # mouth of Calcada do Carmo
# south of the corner, round the west kerb of Rua Aurea
end = offset(SOUTHWEST, KW - .02); low = sorted([q for n in ('calcada_pavement_a', 'calcada_pavement_b', 'calcada_pavement_c', 'calcada_drain') for q in S[n + '_south']])
area('calcada_southwest', np.r_[[(-58., -103.9), (end[0, 0], -103.9)], end[(end[:, 1] > -103.8) & (end[:, 1] < -78.1)], [(PX1 - KW + .02, -78.), (XS['face'], -78.), (XS['face'], -88.7), (-58., -88.7)]], mats['field'], field_uv, keep=low)
laid('calcada_kerb_southwest', course(SOUTHWEST, 0, KW, drop), follow=False, tint=(.88, .95, 1.04))

# ---------- east pavement: the west one mirrored (photos 188, 186), measured from its own kerb and wall
E_ = lambda x, y: (xk(y) + PX1 - x, y); face = lambda y: PX1 - (xw(y) - xk(y)) - .05


def notched(r, stairs, right):
    """A strip with the stair holes cut out of its right or left side."""
    x = r[1][0] if right else r[0][0]; cut = [q for m in (stairs if right else stairs[::-1]) for u in [PX1 + xk((m[1] + m[3]) / 2)] for q in ([(x, m[1]), (u - m[2], m[1]), (u - m[2], m[3]), (x, m[3])] if right else [(x, m[3]), (u - m[0], m[3]), (u - m[0], m[1]), (x, m[1])])]
    return np.array([*r[:2], *cut, *r[2:]] if right else [*r, *cut], float)


gap = [(-20., -5.8), (6.4, 17.2)]; free = [(EYS, gap[0][0]), (gap[0][1], gap[1][0]), (gap[1][1], EY1)]
for k, (u0, v0) in strips.items():
    x0, x1 = XS[k]      # the dashes end by the star, the strips run on to the bend (188, 186)
    for n, (y0, y1) in enumerate(dict(a=[(EYS, EY1)], b=free, c=[(EY0, -20.), (20., EY1), (-20., 20.)] if 'new' in arg else [(EY0, EY1)])[k]):      # beside the metro stairs lie plain stones, no dashes (018); 188 and 186 show dashes only at the south end
        plain_ = k == 'c' and n == 2; area(f'calcada_east_{k}{n or ""}', notched(rect(x0, y0, x1 + (.02 if k == 'c' else 0), y1), METRO if k == 'c' and (plain_ or 'new' not in arg) else [], 0), mats['field' if plain_ else 'plain'], field_uv if plain_ else strip_uv(x0, u0, v0), warp=E_)
s1, s2 = XS['s1'], XS['s2']; lean = (.6 / 76.7, 1.)
laid('calcada_east_strips', [((xk(y) + PX1 - x, y), lean, ln, (-1., 0.), w, 0) for a, b in free for q in (s1, s2) for (x, y), _, ln, _, w, _ in strip(*q, a, b)], tint=PINK, side='skirt')
for n, ((y0, y1), m) in enumerate(zip(gap, METRO)): area(f'calcada_east_stairs{n}', notched(rect(s1[0], y0, s2[1], y1), [m], 1), mats['field'], field_uv, warp=E_)
area('calcada_east_drain', rect(d0, EYS, d1, EY1), mats['grate'], grate_uv, warp=E_, near=(.6, 2.4, 6.))
rows(EYS, 88.7, face, lambda y: d0, (.66, .65, .64), 'calcada_east_belt', E_, lambda a, b: (-a, b))
inner = offset(EAST, KW - .02); k = int(np.nonzero((inner[:, 0] > 30) & (inner[:, 1] < EY1))[0][0]); m = int(np.nonzero((inner[:, 0] > 30) & (inner[:, 1] < EY0))[0][0]); side = lambda x, y: E_(x, y); INK = np.array([.125, .135, .155])
disc = lambda r: A(*[(23 + r * math.cos(t), 87.5 + r * math.sin(t)) for t in np.arange(64) * math.pi / 32]); RINGS = (3.5, 2.9, 2.3, 1.7, 1.1, .5)      # black rings before the theatre (303, 325); radii read off 303
TAXI = A((25.6, 82.4), (28.4, 80.7), (30.9, 78.7), (31.9, 79.2), (33.3, 80.9), (43, 94), (47.5, 100), (38.2, 100), (33., 95), (29.6, 90.4), (27.9, 87.2))      # where the taxis stand, between two rows of half balls: larger setts (325)
area('calcada_north', np.r_[inner[:k], [side(PX1 - KW + .02, EY1), side(d0, EY1), side(d0, 88.7), (49.15, 88.7), (58, 88.7), (58, 104), (35.9, 104), (35.9, 99.6), (31.6, 99.6), (31.6, 94.6), (-28.2, 94.6), (-28.2, 99.65), (-30, 99.65), (-30, 105)]], mats['field'], field_uv, holes=[disc(RINGS[0]), TAXI])
area('calcada_taxi', TAXI, mats['field'], lambda x, y: field_uv(x, y) / 1.7, dark=np.array([.88, .88, .87]))
for n, r in enumerate(RINGS): area(f'calcada_ring{n}', disc(r), mats['field'], field_uv, holes=[disc(RINGS[n + 1])] if n < 5 else (), dark=1. if n % 2 else INK)
rows(-28.2, 31.6, lambda x: 99.6, lambda x: 94.6, (.80, .76, .73), 'calcada_north_belt', lambda a, b: (b, a), lambda a, b: (b, a))      # wide pinkish slabs at the theatre's foot (303)
area('calcada_southeast', np.r_[[side(PX1 - KW + .02, EY0)], inner[m:], [(62, -90.2), (47.85, -90.2), (xw(EYS) + .05, EYS), side(s2[1], EYS), side(s2[1], EY0)]], mats['field'], field_uv, holes=patches(34, 40))
area('calcada_amparo', rect(48.47, -4.8, 60, 3.2), mats['field'], field_uv)                                                 # mouth of Rua do Amparo
laid('calcada_kerb_east', course(EAST, 0, KW, drop), follow=False, tint=(.88, .95, 1.04))

# ---------- south pavement (photo 1000): slabs along the houses, small stones, a double strip of slabs along the row. Rua Augusta's own floor starts at y -101.4
BAND = (-92.2, -91.36)
a, b = tuck, offset(SOUTH_W, KW - .02); b = b[(b[:, 1] < -84.1) & (b[:, 1] > -102.8)]; edge = offset(EDGE, EW - .02); low = lambda x, y: .085 * smooth(19.8, 22., x)      # the lane sinks towards the road east of the docks and the bin, which stand at 0.12
isle = offset(ISLE, IW - .02)
area('calcada_island', np.r_[isle, a[nose:], [(-12.6, -82.74), (-24, -83.54), (-24, -83.9), (19.5, -83.9)]], mats['field'], field_uv)
laid('calcada_kerb_isle', course(ISLE, 0, IW, .14), follow=False, tint=(.86, .88, .90))
c = SOUTH[turn, 0] - 2.25; side_a = dense(a[turn - 1:nose + 1], .05); side_a = side_a[int(np.nonzero(np.hypot(side_a[:, 0] - c, side_a[:, 1] + 90) > 2.55)[0][0]):]; under = offset(EDGE, .05); arc = dense(under[len(SOUTH[wide:turn]):], .05); arc = arc[apart(SOUTH, *arc.T) > KW - .02]      # the lane runs a little under both kerbs
area('calcada_lane', np.r_[side_a[::6], side_a[-1:], offset(ISLE, .05)[::-1], [(-24, -83.9)], arc[::-6], arc[:1]], mats['field'], lambda x, y: field_uv(x, y) / 1.8, dark=np.array([.86, .85, .84]), z=lambda x, y: np.minimum(height(x, y), Z0 + .004) - np.maximum(low(x, y) - lowered(x, y), 0))
laid('calcada_kerb_edge', course(EDGE, 0, EW, drop), follow=False, tint=(.90, .93, .98))
# before the arch two bands of slabs run from the houses to the lane; four rows of dashes west of them (1000)
BANDS = [(-4.05, -2.1), (3.2, 5.15)]; reach = [(BAND[0], 27.75), ((BAND[0] + BAND[1]) / 2, 27.45)]; PARTS = [(-96.7, BAND[0]), (BAND[1], -88.21)]; dashed = rect(-28.4, -96.7, BANDS[0][0], BAND[0])
area('calcada_south', np.r_[a[:wide + 1], edge, [(-24, -83.54), (-28.8, -83.88)], b, [(b[-1, 0], -102.9), (-28.4, -102.9), (-28.4, -96.7), (29.65, -96.7), (29.65, -101.4), (43.25, -101.4), (43.25, -102.9), (62, -102.9)]], mats['field'], field_uv, holes=[rect(-29.9, y, x, y + .42) for y, x in reach] + [rect(x0, y0, x1, y1) for x0, x1 in BANDS for y0, y1 in PARTS] + [dashed] + patches(-30, 34))
area('calcada_dashes', dashed, mats['plain'], lambda x, y: np.c_[y + 96.1 + .02 * W_u(x, y), -x + .02 * W_v(x, y)] / 7.2)
laid('calcada_south_strip', [((t, y), E, ln, N, .42, 0) for y, x in reach for t, ln in run(-29.9, x, .8, 1.7)] + [((x0 + n * w, t), N, ln, E, w, 0) for x0, x1 in BANDS for w in [(x1 - x0) / 2] for n in (0, 1) for q in PARTS for t, ln in run(*q, .8, 1.5)], tint=PINK, side='skirt')
rows(-28.4, 29.65, wall, lambda x: -96.7, (.66, .65, .64), 'calcada_south_belt', lambda a, b: (b, a), lambda a, b: (b, a))
area('calcada_arch', rect(-1.15, -113, 2.25, wall(0)), mats['field'], field_uv)                                            # through the arch towards Rua dos Sapateiros
along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(SOUTH, axis=0), axis=1))]; laid('calcada_kerb_south', course(SOUTH, 0, KW, drop, 0., along[wide]), follow=False, tint=(.88, .95, 1.04)); laid('calcada_kerb_south_w', course(SOUTH_W, 0, KW, drop), follow=False, tint=(.88, .95, 1.04))
lowered.lane = True; laid('calcada_kerb_lane', course(SOUTH, 0, KW, drop, along[turn] + .35), follow=False, tint=(.88, .95, 1.04)); lowered.lane = False

# ---------- stone balls: 0.85 across, and half-sunk ones that keep cars off (1000, 303, 306, 325)
def ball(name, rad):
    n, m = (28, 15) if rad > .4 else (16, 8); t, u = np.meshgrid(np.linspace(0, math.pi, m), np.arange(n + 1) / n); t, u = t.ravel(), u.ravel(); a = u * 2 * math.pi; co = np.c_[np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)] * rad
    f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)]; f = [tuple(dict.fromkeys(q)) for q in f]; c = np.ones((len(co), 4)); c[:, :3] = (np.array([.74, .72, .68]) * (1 - .35 * smooth(.35, 1, -np.cos(t)))[:, None]); return G['mesh'](name, co, f, np.c_[u * 6.3 * rad, t * rad] / 2.4, np.c_[u, t / math.pi] * .99 + .005, c, mats['lioz'])


for kind, rad, up, at in (('ball', .425, .40, [(3.95, -92.9), (-3.3, -92.6), (25.5, 97.), (18.0, 85.5)]),
                          ('half_ball', .24, .03, [(-2.65, -99.2), (-2.65, -97.7), (-2.75, -96.3), (-2.9, -95.1), (-3., -93.9)] + [(21.15, 83.95), (22.8, 83.5)] + [(23 + 4.3 * math.cos(q), 87.5 + 4.3 * math.sin(q)) for q in (-1.25, -.72, -.2, .32)] + [(28.9 + .72 * k, 89.9 + .98 * k) for k in range(4)] + [(32.6 + .85 * k, 80.4 + 1.15 * k) for k in range(12)])):
    ob = ball(f'calcada_{kind}', rad); ob.location = (*at[0], Z0 + up); report[ob.name] *= len(at)
    for n, q in enumerate(at[1:]): c = ob.copy(); c.name = f'{ob.name}_{n}'; c.location = (*q, Z0 + up); c.rotation_euler.z = 1.7 * n; coll.objects.link(c)

# ---------- under the four large balls: three small blocks of brown stone that hold each one, and the dark round its foot (303)
def soft_dark():      # vertex colour and its alpha, no picture; 'decal' in the name: the page lays it on the ground without flicker
    m = bpy.data.materials.new('calcada_decal_foot'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Color'
    nt.links.new(c.outputs[0], b.inputs['Base Color']); nt.links.new(c.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 1.; m.surface_render_method = 'BLENDED'; return m


def feet(at, turns=(.5, 2.6, 4.7), rings=((0, .85), (.13, .85), (.22, .6), (.34, .25), (.50, 0)), n=24):
    co, fa, uv, col = [], [], [], []; dc, df, dk = [], [], []; level = lambda p: np.c_[p[:, :2], p[:, 2] + height(p[:, 0], p[:, 1])]      # the square is not flat; height() starts from Z0 already
    for j, (x, y) in enumerate(at):
        for q in turns:
            c, s = math.cos(q + .9 * j), math.sin(q + .9 * j); k = len(co)
            for r, w, z in ((.23, .05, 0), (.34, .055, 0), (.23, .05, .075), (.33, .05, .125)):      # inner and outer edge, below and on top; the ball hides the inner one
                for e in (-1, 1): co.append((x + r * c - e * w * s, y + r * s + e * w * c, -.02 + z + (.02 if z else 0))); uv.append((.4 + e * w, z + r)); col.append((.40, .30, .20, 1))
            fa += [tuple(k + i for i in f) for f in ((2, 3, 7, 6), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3))]
        k = len(dc)
        for r, a in rings:
            for i in range(n): t = 2 * math.pi * i / n; dc.append((x + r * math.cos(t), y + r * math.sin(t), .008)); dk.append((.03, .027, .022, a))
        df += [(k + g * n + i, k + (g + 1) * n + i, k + (g + 1) * n + (i + 1) % n, k + g * n + (i + 1) % n) for g in range(1, len(rings) - 1) for i in range(n)] + [tuple(k + n + i for i in range(n))]
    co, dc = level(np.array(co)), level(np.array(dc)); assert abs(dc[:, 2] - Z0).max() < .06, 'the feet of the balls are off the ground'; G['mesh']('calcada_ball_feet', co, fa, np.array(uv), None, np.array(col), mats['lioz'], True); G['mesh']('calcada_ball_dark', dc, df, None, None, np.array(dk), soft_dark())


feet([(3.95, -92.9), (-3.3, -92.6), (25.5, 97.), (18.0, 85.5)])

# ---------- what lies on the stones near the walking lines: as in the corner, only there
def on_paving(x, y): p = np.c_[x, y]; ok = np.zeros(len(p), bool); [ok.__ior__(inside(o, p) & ~np.any([inside(h, p) for h in hs] or [np.zeros(len(p), bool)], 0)) for o, hs in GROUND]; return ok


def litter(n, kind, r0, r1):
    x, y = rng.uniform(-35, 50, n), rng.uniform(-104, 4, n); ok = (walked(x, y) < FINE + 3) & (rng.random(n) < smooth(-1.4, 1.2, G['T_mid'](x, y + 20))); x, y = x[ok], y[ok]; ok = on_paving(x, y); return [(a, b, rng.uniform(r0, r1), kind) for a, b in zip(x[ok], y[ok])]


def close_by(line, side, wide=1):      # the stretches of a line that people pass
    q = G['ribbon'](line, .5); k = np.nonzero(walked(*q.T) < FINE + 1)[0]; return [(q[g], side, wide) for g in np.split(k, np.nonzero(np.diff(k) > 1)[0] + 1) if len(g) > 2]


seams = [e for l in (offset(EAST, KW), offset(SOUTH, KW)[turn + 4:], edge, offset(ARC, .5)) for e in close_by(l, 1)] + close_by(ARC, -1) + close_by(A((-29.9, BAND[0]), (27.6, BAND[0])), -1) + close_by(A((-29.9, BAND[1]), (27.6, BAND[1])), 1)
old = offset(G['corner_rim'], KS); seams += [e for e in close_by(offset(RIM, KS), 1) if e[0][:, 0].min() > 15.9]
G['blots']('calcada_blots', litter(8000, 'gum', .010, .025) + litter(700, 'drop', .02, .05) + litter(900, 'leaf', .028, .048), seams + [(G['ribbon'](j, 1.), 0, rng.uniform(.5, 1.7)) for j in G['JOINTS'] if rng.random() < .8], [])

NEW = 'new' in arg; OUT = HERE / 'cache/new' if NEW else HERE; OUT.mkdir(parents=True, exist_ok=True)
if NEW: import wear; wear.finish(G, coll, False, ARC); G['HERE'] = HERE
if '--loose' not in arg:
    for ob in {o.data: o for o in coll.objects if 'lightmap' in o.data.uv_layers}.values(): k = G['overlaps'](ob); assert k == 0, (ob.name, k)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'part.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=str(OUT / 'part.glb'), export_format='GLB', export_image_format='AUTO', export_yup=True, export_apply=False, export_vertex_color='MATERIAL', export_cameras=False, export_lights=False, export_attributes=NEW)
if NEW: wear.shine()
total = {}
for n, t in report.items(): q = n.split('_m')[0].rstrip('_0123456789'); total[q] = total.get(q, 0) + t
print(total, len(report), 'meshes, triangles', sum(report.values()), 'GLB %.1f MB' % ((OUT / 'part.glb').stat().st_size / 1e6)); assert (OUT / 'part.glb').stat().st_size < 13e6, 'over budget'
