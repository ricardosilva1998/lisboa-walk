# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds the park's main structure in plain code (step 2):      parts/parque/run.sh build.py
floor.glb   always there, also from 400 m: ground, water, houses, pavilion, greenhouses, pillars, flag, lamps, hedges in simple form ('light_' goes when part.glb stands)
part.glb    near: stairs, full hedges, the pavilion's fronts, balustrade, memorial
far.glb     the whole park in one mesh with colours only, and its trees, for far.js
data/walk.json   walls and posts; data/trees.json   trees for near.js
Shapes and pictures of the riverside kit (parts/alcantara/kit.py, glb.py, tex/) are used as they are."""
import json, pathlib, sys; from scipy import ndimage as nd
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.ops import polygonize
import draw; import ornament as orn; import land; from land import F, H, HERE, OUT, P, ROOT, STAIRS, T_Z, TERRACE, there, xy, su
sys.path.append(str(ROOT / 'parts/alcantara')); import glb, kit; from glb import Glb, TEX, noise; from kit import lin
class Soup(kit.Soup):                              # the kit's boxes have no underside: cornices and brackets seen from below would be open
    def box(s, c, u, size, C, turn=None): super().box(c, u, size, C, turn); (a, b, _, d), z = s.T[-1].reshape(-1, 3)[[0, 1, 2, 5]], np.array([0, 0, size[2]]); s.quad(d - z, b + (d - a) - z, b - z, a - z, C, [(0, 0), (1, 0), (1, 1), (0, 1)])
PILLAR = 21.                                       # metres of stone, +- 2.5 (STUDY.md): the one value to change
WREATH, SPIKE, POLE = 1.03, 1.9, 33.               # middle radius of the bronze ring, spike above it, flagpole
PILLARS = [(1751., u) for u in (-35.6, -32.9, 20.25, 22.95)]; FLAG = (1785., -6.)
MASTS = [(s, u) for s in (1211, 1263, 1308, 1366, 1411, 1470, 1515, 1574, 1619, 1678) for u in (-34.3, 26.9)]      # STUDY.md; at the cross walks 7 m beside their middle
ALONG, SIDE = (np.array([*np.subtract(xy(*a), xy(0, 0)), 0.]) for a in ((1, 0), (0, 1)))                     # along the avenue, to the right (east)
floor, near, walls, posts = {}, {}, [], []; S = lambda k: floor.setdefault(k, Soup()); N = lambda k: near.setdefault(k, Soup())
C = {k: lin(v) for k, v in dict(white='#e4e0d4', plaster='#dcc58c', tiles='#b5573b', blue='#4d6c9e', louvre='#33473c', stone='#cfc8b6', pale='#d8d0be', green='#5c7a34', bush='#2f4220', dark='#23282b', bronze='#5c5138', post='#c9c8c0', iron='#2c3a33').items()}
def pt(s, u, z): return np.array([*xy(s, u), z], float)
def turned(T): n = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); return np.where((n < 0)[:, None, None], T[:, ::-1], T)      # all faces up
def world(T): return np.concatenate([np.stack(xy(T[..., 0], T[..., 1]), -1), T[..., 2:]], -1)
def block(M, s0, s1, u0, u1, z0, z1, c): M.box(pt((s0 + s1) / 2, (u0 + u1) / 2, z0), ALONG, (s1 - s0, u1 - u0, z1 - z0), c)
CREAM = lin('#fffbf4')
def slabs(M, c, e, size, seed=0, tone=1.):        # a block of the pale limestone: every side shows the inside of one slab of tex/ashlar (4 x 16 slabs), no joint runs across it
    r = np.random.default_rng(seed); B = Soup(); B.box(c, e, size, 1.); T, _, U = B.get(); U = U.reshape(-1, 6, 2); U = U / np.maximum(U.max(1, keepdims=True), 1e-6) * [.21, .050] + np.c_[r.integers(0, 4, len(U)) / 4 + .02, r.integers(0, 16, len(U)) / 16 + .006][:, None]; M.add(T, np.array(CREAM) * tone * r.uniform(.93, 1.03), U.reshape(-1, 3, 2))
def ring(g, z0, z1, out=True):                     # nobody walks through the edge of the area g (in s, u); free side outside, or inside
    for p in shapely.get_parts(there(g)):
        for i, r in enumerate((p.exterior, *p.interiors)): q = np.array(shapely.geometry.polygon.orient(Polygon(r.simplify(.15)), -1 if out == (i == 0) else 1).exterior.coords)[:, :2]; walls.extend([*a, *b, z0, z1] for a, b in zip(q, q[1:]))
def bar(line, z0, z1): walls.extend(v for a, b in zip(line, line[1:]) for v in ([*a, *b, z0, z1], [*b, *a, z0, z1]))
def sheet(g, step, z):                             # triangles over the area g (s, u) with heights z(s, u), faces up
    s0, u0, s1, u1 = g.bounds; cells = [LineString([(s, u0 - 1), (s, u1 + 1)]) for s in np.arange(np.ceil(s0 / step) * step, s1, step)] + [LineString([(s0 - 1, u), (s1 + 1, u)]) for u in np.arange(np.ceil(u0 / step) * step, u1, step)]
    f = [q for q in polygonize(shapely.union_all([g.boundary, *cells], grid_size=.01)) if q.area > .01 and g.contains(q.representative_point())]; T = np.array([np.array(t.exterior.coords)[:3] for q in f for t in shapely.get_parts(shapely.constrained_delaunay_triangles(q))]); T = np.dstack([T, z(T[..., 0], T[..., 1])]); return T
# ---- ground
LOOK = dict(building=('grass', 3, '#8d8468'), bridge=('terrace', 4, '#c9c2b2'), terrace=('terrace', 4, '#f0e4d2'), basin=('water', 5, '#ffffff'), lake=('water', 5, '#ffffff'), pond=('water', 5, '#ffffff'), fountain=('water', 5, '#ffffff'), asphalt=('asphalt', 4, '#d4d4d4'), walk=('paving', 7.2, '#ffffff'), yard=('paving', 7.2, '#e9e4da'), stone=('paving', 7.2, '#d9d2c4'), gravel=('gravel', 2.4, '#b3a58c'), tennis=('gravel', 2.4, '#a9623f'), sand=('gravel', 2.4, '#d8c9a6'), lawn=('grass', 3, '#f2f4dc'), rock=('bank', 4.2, '#8f8778'), rough=('grass', 3, '#cdd3a8'), steps=('steps', 4, '#c9c2b2'))
def shade(T, c, seed, k=.10): p = T.reshape(-1, 3)[:, :2]; return np.clip(np.array(lin(c)) * (1 + k * noise(p, 38., seed) + k * .7 * noise(p, 9., seed + 1))[:, None], 0, 1).reshape(T.shape)
def ground(R, up, S):
    for i, (k, T) in enumerate(R.items()): f, tile, c = LOOK[k]; T = turned(world(T)); S('floor_' + f).add(T, shade(T, c, i, .16 if f == 'grass' else .08), T[..., :2] @ np.stack([ALONG[:2], SIDE[:2]], 1) / tile if tile else None)
    for (hi, lo), q in up: k_ = 1.7 if lo in ('lake', 'pond') else 4; q = world(q); l = np.linalg.norm(q[1, :2] - q[0, :2]); a = q[:2, :2] @ np.stack([ALONG[:2], SIDE[:2]], 1); a = a[:, np.abs(a[1] - a[0]).argmax()] / 3.6; S('ashlar').quad(*q, CREAM, [(a[0], q[0, 2] / 8), (a[1], q[1, 2] / 8), (a[1], q[2, 2] / 8), (a[0], q[3, 2] / 8)]) if hi == 'terrace' else S('bank' if lo in ('lake', 'pond') else 'stone').quad(*q, C['pale' if lo in ('basin', 'fountain') else 'stone'], [(0, q[0, 2] / k_), (l / k_, q[1, 2] / k_), (l / k_, q[2, 2] / k_), (0, q[3, 2] / k_)])
R, up = land.net(.9); ground(R, up, S); Z = land.zones(); print('ground', sum(map(len, R.values())))
NET = np.concatenate(list(R.values())); NET_ = shapely.STRtree(shapely.polygons(NET[..., :2]))
def H(s, u):                                       # height of the drawn ground, up to 0.9 m off the laser's: hedges, trees and the rest stand on it, not in it
    s, u = np.broadcast_arrays(np.asarray(s, float), np.asarray(u, float)); z = land.H(s, u).ravel(); i, k = NET_.query(shapely.points(s.ravel(), u.ravel()), predicate='intersects'); a, b, c = NET[k, 0], NET[k, 1], NET[k, 2]; x, y = s.ravel()[i], u.ravel()[i]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(np.abs(d) < 1e-9, 1e-9, d); p = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; q = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; z[i] = np.clip(p * a[:, 2] + q * b[:, 2] + (1 - p - q) * c[:, 2], NET[k, :, 2].min(1), NET[k, :, 2].max(1)); return z.reshape(s.shape)
for k, z in (('lake', land.LAKE), ('pond', land.POND), ('fountain', land.FOUNTAIN), ('basin', T_Z)): ring(Z[k], z - 1.5, z + 1.9)
for (hi, lo), q in up:                             # a fall one would not climb, seen from both sides; the terrace has a balustrade
    if (q[2:, 2] - q[1::-1, 2]).max() > .5 and lo not in ('lake', 'pond', 'fountain', 'basin'): q = world(q); bar(q[:2, :2].tolist(), float(q[:2, 2].min()) - .5, float(q[2:, 2].max()) + 1.1)
ring(Z['rock'].buffer(-.2), 40., 100.)
# an apron of earth under the edge, half a metre out and 35 cm down: closes the hairlines and slits against the simple city's coarse triangles
q = np.array([land.LINE.interpolate(d).coords[0] for d in sorted({*land.BD, *[land.LINE.project(Point(p)) for p in P['outline']]})]); q = np.r_[q, q[:1]]; ez = land.edge_z(*su(*q.T)); ccw = 1 if Polygon(q).exterior.is_ccw else -1
OUTWARD = [np.array([b[1] - a[1], a[0] - b[0]]) / max(np.hypot(*(b - a)), 1e-9) * ccw * .5 for a, b in zip(q, q[1:])]
for c, zc, o, w in zip(q[1:], ez[1:], OUTWARD, OUTWARD[1:] + OUTWARD[:1]):      # at corners that point outwards the strips leave a wedge open, the pale backdrop shone through (-354.5,1684.7)
    if (o[0] * w[1] - o[1] * w[0]) * ccw > .002: N('apron').add(turned(np.array([[[*c, zc - .002], [*(c + o), zc - .36], [*(c + w), zc - .36]], [[*(c + o), zc - .36], [*(c + w), zc - .36], [*(c + w * 2.4), zc - .55]], [[*(c + o), zc - .36], [*(c + w * 2.4), zc - .55], [*(c + o * 2.4), zc - .55]]])), lin('#7d7355'))
# where the simple city lies higher than our edge (its kerb's open end at that corner, 14 cm) an upright strip up to its ground, else one looks under its lawn
own = Polygon(q); at = np.arange(.05, land.LINE.length - .06, .1); m, e0, e1 = (np.array([land.LINE.interpolate(d).coords[0] for d in at + v]) for v in (0, -.05, .05)); t = (e1 - e0) / np.maximum(np.hypot(*(e1 - e0).T), 1e-9)[:, None]; n = np.c_[t[:, 1], -t[:, 0]] * ccw * .01
X = land.tiles.read(own.buffer(30).bounds)[0]; X = X[~shapely.contains_xy(own, *X.mean(1).T[:2])]; X = X[shapely.dwithin(land.LINE, shapely.polygons(X[..., :2]), 1)]; top = land.tiles.heights(X, m + n * 2); foot = land.edge_z(*su(*m.T)); high = np.isfinite(top) & (top - foot > .02) & (top - foot < .4)
for a, b, z in zip((e0 + n)[high], (e1 + n)[high], top[high]):
    za, zb = (float(v) for v in land.edge_z(*su(*np.array([a, b]).T))); T = np.array([[[*a, za - .03], [*b, zb - .03], [*b, z]], [[*a, za - .03], [*b, z], [*a, z]]]); N('apron').add(T if ccw < 0 else T[:, ::-1], lin('#7d7355'))
print('upright strips at the border', int(high.sum()))
for a, b, za, zb in zip(q, q[1:], ez, ez[1:]):
    l = np.hypot(*(b - a))
    if l > .02: o = np.array([b[1] - a[1], a[0] - b[0]]) / l * ccw * .5; T = turned(np.array([[[*a, za - .002], [*b, zb - .002], [*(b + o), zb - .36]], [[*a, za - .002], [*(b + o), zb - .36], [*(a + o), za - .36]]])); N('apron').add(T, lin('#7d7355')); T = turned(np.array([[[*(a + o), za - .36], [*(b + o), zb - .36], [*(b + o * 2.4), zb - .55]], [[*(a + o), za - .36], [*(b + o * 2.4), zb - .55], [*(a + o * 2.4), za - .55]]])); N('apron').add(T, lin('#7d7355'))
# ---- hedges
EVEN = nd.gaussian_filter(land.GRID, (4, 3)); even = lambda c: nd.map_coordinates(EVEN, (c - [land.S0, land.U0]).T, order=1, mode='nearest')      # clipped along a string: the tops do not follow every hollow
def picture(k, a, b, z0, z1, out):                 # one of the drawn doors, windows or tile pictures (draw.py) upright on a wall from a to b (s, u); out: (s, u) direction it is seen from
    A, B = pt(*a, 0), pt(*b, 0); l, t_, r_, b_ = draw.AT[k]
    if np.cross(B - A, [0, 0, 1.]) @ (ALONG * out[0] + SIDE * out[1]) < 0: A, B = B, A
    N('front').quad(A + [0, 0, z0], B + [0, 0, z0], B + [0, 0, z1], A + [0, 0, z1], (1, 1, 1), [(l, b_), (r_, b_), (r_, t_), (l, t_)])
def round_off(q, n=2):                             # Chaikin: corners of an open line become curves
    q = np.array(q, float)
    for _ in range(n): q = np.concatenate([q[:1], np.stack([q[:-1] * .75 + q[1:] * .25, q[:-1] * .25 + q[1:] * .75], 1).reshape(-1, 2), q[-1:]])
    return q
def cutout(M, shape, c, e, o, thick, col):         # flat ornament: shape (across, up) from c along e, standing out by thick towards o
    g = Polygon(shape).buffer(0); at = lambda v, k: c + e * v[0] + np.array([0, 0, v[1]]) + o * thick * k
    for f in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
        q = np.array(f.exterior.coords)[:3]
        for k, s in ((1, 1), (0, -1)): T = np.array([at(v, k) for v in q]); M.add([T if np.cross(T[1] - T[0], T[2] - T[0]) @ o * s > 0 else T[::-1]], col)
    q = np.array(shapely.geometry.polygon.orient(g).exterior.coords); flip = np.cross(e, [0, 0, 1.]) @ o < 0
    for a, b in zip(q, q[1:]): w = [at(a, 0), at(b, 0), at(b, 1), at(a, 1)]; M.quad(*(w if flip else w[::-1]), col)
SCREEN = []                                        # high hedges of our own: (line in s, u; height; half width)
def hedges(M, step, near):                         # near: bevelled, with leaves of one size on all sides (tex/hedge, 1 m)
    r = np.random.default_rng(3); L = [(g, 1. if t.get('height') == '1' else .7 if 'height' in t else .9, .45 if t.get('height') == '1' else .4) for t, g in F['hedge'].values()]
    for g, h, w in [*L, *SCREEN]:
        for q in shapely.get_parts((g if near else g.simplify(.3)).buffer(w, cap_style='flat', join_style='mitre').intersection(OUT)):
            if q.area < .2: continue
            c = np.array(shapely.geometry.polygon.orient(q.segmentize(.6 if near and h > 1.5 else step)).exterior.coords)[:-1]; n = len(c); d = np.roll(c, -1, 0) - c; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.c_[d[:, 1], -d[:, 0]]; o = o + np.roll(o, 1, 0); o /= np.maximum((o * o).sum(1), .5)[:, None] / 2 * 1.; wild = h > 1.5; z0, z1 = H(*c.T) - .15, np.clip(even(c), H(*c.T) - .06, H(*c.T) + .10) + h; run = np.r_[0, np.cumsum(np.linalg.norm(np.roll(c, -1, 0) - c, axis=1))]; z1 = z1 + near * (not wild) * (.030 * np.sin(run[:-1] * 1.9) + r.normal(0, .022, len(c))) + wild * (.09 * np.sin(run[:-1] * .5) + .05 * np.sin(run[:-1] * 1.7 + 1))
            e = np.zeros((n, 2)) if not near else o * (.06 * np.sin(run[:-1] * .8) + .03 * np.sin(run[:-1] * 2.1 + 2))[:, None] if wild else r.normal(0, .040, (n, 2));      # high: a slow wave; by chance each, the short pieces at a bend leaned over and one face shone alone (First look, 25 December)
            rows = [np.c_[c - o * .03, z0], np.c_[c + e, z1 - .07], np.c_[c - o * .06 + e, z1]] if near else [np.c_[c, z0], np.c_[c, z1]]; V = [0, h + .08, h + .17]
            for k in range(len(rows) - 1):
                a, b = rows[k], rows[k + 1]; A, B = np.roll(a, -1, 0), np.roll(b, -1, 0); T = np.concatenate([np.stack([a, A, B], 1), np.stack([a, B, b], 1)]); x, X = run[:-1], run[1:]; v, v_ = np.full(n, V[k]), np.full(n, V[k + 1]); U = np.concatenate([np.stack([np.c_[x, v], np.c_[X, v], np.c_[X, v_]], 1), np.stack([np.c_[x, v], np.c_[X, v_], np.c_[x, v_]], 1)])
                tone = np.where(T[..., 2:] < np.r_[z0, z0][:, None, None] + .3, .62, 1.) if k == 0 else 1.; tone = tone * (1 + .16 * wild * np.sin(T[..., :1] * 1.1 + T[..., 1:2] * 1.7)); M.add(turn_out(world(T)), np.broadcast_to(np.array(LEAF if near else C['bush']) * tone, T.shape), U[:, ::-1] * (1.35 if wild else 1.))
            top = Polygon(rows[-1][:, :2]).buffer(0); Z_ = {tuple(k): v for k, v in zip(rows[-1][:, :2].round(3), rows[-1][:, 2])}; T = np.array([np.array(k.exterior.coords)[:3, :2] for f in shapely.get_parts(top) for k in shapely.get_parts(shapely.constrained_delaunay_triangles(f))]); z = np.array([[Z_.get(tuple(v.round(3)), float(even(v[None])[0]) + h) for v in f] for f in T]); T = turned(world(np.dstack([T, z]))); M.add(T, np.array(LEAF) * 1.12 if near else C['green'], T[..., :2] @ np.stack([ALONG[:2], SIDE[:2]], 1))
            if near: ring(q, float(z0.min()) - .4, float(z1.max()))
LEAF = lin('#fffdf0')
def turn_out(T): return T[:, ::-1]                 # (s, u) is mirrored: an anticlockwise ring there runs clockwise in x, y
EDGE_ = OUT.exterior; ALLWAYS = unary_union([g for t, g in F['way'].values()] + [g for t, g in F['steps'].values()])
for a, b in (((-619., 2211.), (-479.4, 2165.3)), ((-657.5, 2223.3), (-625., 2213.))):      # north-east edge: the simple city ends there and its bare backdrop shows
    d0, d1 = sorted(EDGE_.project(Point(*map(float, su(*q)))) for q in (a, b)); g = shapely.ops.substring(EDGE_, d0, d1).simplify(1.); g = shapely.intersection(OUT.buffer(-1.9).exterior, g.buffer(4.)).difference(ALLWAYS.buffer(1.5)); SCREEN += [(shapely.simplify(q, .3), 2.1, .5) for q in shapely.get_parts(shapely.line_merge(g)) if q.length > 3]

for a, b in (((-619., 2211.), (-479.4, 2165.3)), ((-658.6, 2223.3), (-625., 2213.))):      # behind them the map ends: nobody gets onto the strip, nor off the lawn beside their ends
    d0, d1 = sorted(EDGE_.project(Point(*map(float, su(*q)))) for q in (a, b)); shut_ = shapely.ops.substring(EDGE_, d0, d1).buffer(2.3, cap_style='flat').intersection(OUT.buffer(.05)).difference(ALLWAYS.buffer(.25)).difference(ALLWAYS.buffer(2.2).intersection(Point(1769, 54).buffer(9)))
    for q in shapely.get_parts(shut_):
        if q.area > .5: ring(q, 40., 130.)
print('high hedges at the edge', [round(g.length) for g, *_ in SCREEN]); hedges(S('light_hedge'), 45., False); hedges(N('hedge'), .85, True)
# ---- terrace: balustrade along the front and both sides, basin, memorial
def balustrade(a, b, z, inn):                      # photo 327: rail 26 cm high of blocks 1.5 m long, wide block every 5 m, a pier between, pairs of round columns with a square post behind; inn: +-1, on which side of a -> b the terrace lies
    a = np.array(a, float); L = np.hypot(*(b - a)); d = (b - a) / L; e = ALONG * d[0] + SIDE * d[1]; v = np.array([-d[1], d[0]]) * inn; k = round(L / 5); P_ = L / k; at = lambda i, o=0.: pt(*(a + d * i + v * o), z)
    slabs(S('ashlar'), at(L / 2), e, (L + .5, .56, .11), 1)
    for i in range(n := round(L / 1.5)): slabs(S('ashlar'), at(L * (i + .5) / n) + [0, 0, .69], e, (L / n - .006, .50, .27), 7 * i + n)
    for i in range(k + 1):
        slabs(N('ashlar'), at(P_ * i, .03), e, (.48, .56, .975), 90 + i)
        if i == k: break
        slabs(N('ashlar'), at(P_ * (i + .5)) + [0, 0, .11], e, (.34, .46, .58), 190 + i, .98)
        for j, o in enumerate((.42, .78, 1.6, 2.)):
            for q in (P_ * i + o, P_ * (i + 1) - o): slabs(N('ashlar'), at(q + (.05 if q > P_ * (i + .5) else -.05), -.11) + [0, 0, .11], e, (.22, .22, .58), 9 * i + j, .97); N('ashlar').rod(at(q, .08) + [0, 0, .11], at(q, .08) + [0, 0, .69], .125, np.array(CREAM) * .98, 16)
    n = round(L / .6)
    for i in range(n): N('ashlar').box(at(L * (i + .5) / n, .43) - [0, 0, .05], e, (L / n - .008, .28, .062), np.array(lin('#8a4a3c')) * (1 + .12 * np.sin(i * 7.3)))      # strip of dark red stone at its foot
balustrade((1734.45, -35.), (1734.45, 22.4), T_Z, -1)
for u, o in ((-35., 1), (22.4, -1)): balustrade((1734.45, u), (1749.2, u), T_Z, o)
r = np.random.default_rng(25); core = there(F['memorial']['w663934565'][1])
for i in range(17):                                # broken blocks heaped up to 3 m
    t = r.uniform(0, 1); s, u = 1745.5 + r.normal(0, 2.), -6 + r.normal(0, 2.7); size = r.uniform((1.4, .9, .9), (3.4, 1.9, 2.3)) * (1.25 if i < 4 else 1); M = Soup(); M.box((0, 0, 0), (1, 0), size, C['stone']); T = np.concatenate(M.T); q, inv = np.unique(T.reshape(-1, 3).round(3), axis=0, return_inverse=True); q = q * r.uniform(.72, 1.12, q.shape); T = q[inv.ravel()].reshape(-1, 3, 3)
    a, b = r.uniform(0, 6.28), r.normal(0, .3); T = T @ np.array([[np.cos(b), 0, -np.sin(b)], [0, 1, 0], [np.sin(b), 0, np.cos(b)]]) @ np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); T += pt(np.clip(s, 1742, 1748), np.clip(u, -14, 2), T_Z - .2 + (.9 if i % 3 == 0 else 0)); S('stone').add(T, np.array(C['stone']) * r.uniform(.8, 1.05), T[..., [0, 2]] / 4)
# ---- edges: a low kerb of pale stone between grass and paving, rough stones round lake and pond
def kerb(line, w, up_, c, step, seed, rough=0.):   # stones of about step metres along a line in s, u, standing up_ over the ground
    r = np.random.default_rng(seed); M = N('kerb'); L = line.length; d = [0.]
    while d[-1] < L: d.append(d[-1] + step * r.uniform(1 - .3 * bool(rough), 1 + .3 * bool(rough)))
    d = sorted({round(min(v, L), 3) for v in d} | {round(float(line.project(Point(c))), 3) for c in line.coords[:-1]} | {round(L, 3)})      # every corner of the line is a joint
    P_ = np.array([line.interpolate(v).coords[0] for v in d]); z = H(*P_.T)
    for (a, b, za, zb) in zip(P_, P_[1:], z, z[1:]):
        v = b - a; l = np.hypot(*v)
        if l < .05: continue
        n = np.array([-v[1], v[0]]) / l * w / 2; h = up_ + r.uniform(-1, 1) * rough * .5 * up_; k = 1 + r.uniform(-1, 1) * rough; a, b = a + v / l * .004, b - v / l * .004; q = [pt(*(p + o * n * k), zz + (h if t_ else -.25)) for t_ in (0, 1) for p, o, zz in ((a, -1, za), (b, -1, zb), (b, 1, zb), (a, 1, za))]; q[4:] = [p + (np.array([*(e := (np.mean(q[4:], 0) - p)[:2]) / max(np.hypot(*e), 1e-6), 0]) * (.008 if rough else .0)) for p in q[4:]]; col = np.array(c) * r.uniform(.82, 1.08)
        for f in ((4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)): Q = np.array([q[i] for i in f]); x = np.cross(Q[1] - Q[0], Q[2] - Q[0]); Q = Q if x @ (Q.mean(0) - np.mean(q, 0)) > 0 else Q[::-1]; M.quad(*Q, col, [(0, 0), (l / 2, 0), (l / 2, .1), (0, .1)])
# 'rough' lies under everything
GRASS = unary_union([Z['lawn'], Z['rough'].difference(unary_union([v for k, v in Z.items() if k not in ('rough', 'lawn')]))]); HARD = unary_union([Z[k] for k in ('walk', 'yard', 'stone', 'asphalt')]).buffer(.04)
edges_ = [q.simplify(.06) for q in kit.lines(shapely.line_merge(GRASS.boundary.intersection(HARD))) if q.length > 1.2]; print('kerb', round(sum(q.length for q in edges_)), 'm')
for i, q in enumerate(edges_): kerb(q, .13, .045, lin('#c6c0b0'), 3.2, i)
big = max(shapely.get_parts(Z['lake']), key=lambda q: q.area); FORE = max(kit.lines(shapely.line_merge(big.exterior.intersection(HARD.buffer(.6)))), key=lambda q: q.length); r = np.random.default_rng(77)
for k in ('lake', 'pond'):                         # a thin low edge, closed joints, grass and weeds hanging over it (photo 101); none where the forecourt's parapet stands
    for q in shapely.get_parts(Z[k]):
        if q.area < 50: continue
        for i, e in enumerate((q.buffer(.12).exterior, *[Polygon(h).buffer(-.10).exterior for h in q.interiors])):
            for l in kit.lines(LineString(e.coords).difference(FORE.buffer(.5))):
                if l.length < .5: continue
                kerb(l, .20, .05, lin('#8a8372'), .9, 70 + i, .05)
                for d in np.arange(.1, l.length, .13):
                    if np.sin(d * .9 + i) + np.sin(d * .37) < r.uniform(-.9, .9): continue
                    a, b = (np.array(l.interpolate(v).coords[0]) for v in (d, min(d + .05, l.length))); v = (b - a) / max(np.hypot(*(b - a)), 1e-6); n = np.array([-v[1], v[0]]); n = n if not big.contains(Point(a + n * .5)) else -n; f = a + n * r.uniform(.06, .16); z = float(H(*(a + n * .3))); c = np.array(lin('#5f7a2c')) * r.uniform(.6, 1.15)
                    for _ in range(3): w = v * r.uniform(.012, .022); o = v * r.uniform(-.10, .10) - n * r.uniform(.02, .20); p = f + v * r.uniform(-.06, .06); T = np.array([[pt(*(p - w), z - .02), pt(*(p + w), z - .02), pt(*(p + o), z + r.uniform(.06, .15))]]); N('litter').add(T, c); N('litter').add(T[:, ::-1], c)
# ---- parapet of the forecourt over the lake (photo 101): plinth, short square posts with slots between, heavy rail
line = LineString(FORE.simplify(.08).coords[2:-1]); PZ = 74.15; assert shapely.intersection(big.exterior, line.buffer(2, cap_style='flat')).hausdorff_distance(line) < .5; print('parapet', round(line.length), 'm')      # without the short hooks at both ends; one level all along
into = 1 if big.contains(Point(np.array(line.interpolate(10).coords[0]) + (lambda v: np.array([-v[1], v[0]]) / np.hypot(*v) * .5)(np.subtract(line.interpolate(10.1).coords[0], line.interpolate(10).coords[0])))) else -1
q = np.array(line.segmentize(1.5).coords); d = np.diff(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]] * into; n = np.r_[n[:1], n[:-1] + n[1:], n[-1:]]; n /= (n * np.r_[np.c_[-d[:, 1], d[:, 0]] * into, (np.c_[-d[:, 1], d[:, 0]] * into)[-1:]]).sum(1)[:, None]      # n: towards the water, mitred at the corners
def wall_(o0, o1, h0, h1, tones):                  # a closed body along the line from o0 (land) to o1 (water), h0 to h1
    r = np.random.default_rng(8)
    for i, (a, b, na, nb) in enumerate(zip(q, q[1:], n, n[1:])):
        k = [pt(*(p + m_ * o), h) for p, m_ in ((a, na), (b, nb)) for o, h in ((o0, h0), (o1, h0), (o1, h1), (o0, h1))]; mid = np.mean(k, 0); u, v = r.integers(4) / 4 + .02, r.integers(16) / 16 + .006; t = r.uniform(.96, 1.03)
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), *([(0, 1, 2, 3)] if i == 0 else []), *([(4, 5, 6, 7)] if i == len(q) - 2 else [])):
            Q = np.array([k[x] for x in f]); w = np.array([(u, v), (u, v + .05), (u + .21, v + .05), (u + .21, v)]); c = np.array([np.array(CREAM) * (tones[0] if x[2] < (h0 + h1) / 2 else tones[1]) * t for x in Q])
            if np.cross(Q[1] - Q[0], Q[2] - Q[0]) @ (Q.mean(0) - mid) < 0: Q, w, c = Q[::-1], w[::-1], c[::-1]
            N('ashlar').T.append(Q[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 3)); N('ashlar').C.append(c[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 3)); N('ashlar').U.append(w[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 2))
wall_(-.28, .14, land.LAKE - .5, land.LAKE + .28, (.26, .34)); wall_(-.28, .14, land.LAKE + .28, PZ + .16, (.46, .66)); wall_(-.32, .16, PZ + .62, PZ + .86, (.70, .78))
for k, v in enumerate(np.arange(.15, line.length, .46)): a, b = (np.array(line.interpolate(x).coords[0]) for x in (v, min(v + .05, line.length))); e = (b - a) / max(np.hypot(*(b - a)), 1e-6); slabs(N('ashlar'), pt(*(a - np.array([-e[1], e[0]]) * into * .08), PZ + .16), ALONG * e[0] + SIDE * e[1], (.17, .30, .46), k % 9, .70)
# ---- pillars, wreaths, flag, lamps
def wreath(M, c, e, n=18, m=6):                    # bronze ring of n overlapping scales, green with traces of old gold (photo 324); outside 2.5 m
    o = np.cross(e, [0, 0, 1.]); b = np.arange(m) * 2 * np.pi / m; g, y = lin('#93a38c'), lin('#b08d4e'); q = np.array([[c + (WREATH + .20 * w * np.cos(k)) * (np.cos(x) * e + np.sin(x) * np.array([0, 0, 1.])) + .30 * w * np.sin(k) * o for k in b] for i in range(n) for x, w in ((2 * np.pi * i / n, 1.12), (2 * np.pi * (i + .93) / n, .84))])
    for i in range(2 * n):
        for j in range(m): M.quad(q[i, j], q[i, (j + 1) % m], q[(i + 1) % (2 * n), (j + 1) % m], q[(i + 1) % (2 * n), j], np.array(y if (i // 2 * 7 + j) % 5 == 0 else g) * (.55 if i % 2 else 1.))
for s, u in PILLARS:                               # one body of cream limestone, a little slimmer upwards: courses of half a metre, three slabs on the wide sides (photo 324)
    z = T_Z - .2; top = z + PILLAR; w = lambda h, a, b: pt(s + a * 1.35 * (1 - .10 * (h - z) / PILLAR), u + b * .65 * (1 - .10 * (h - z) / PILLAR), h); shift = int(abs(u) * 10) % 16 / 16
    for (a, b), (c, d), u0, u1 in (((-1, -1), (1, -1), 0, .75), ((1, -1), (1, 1), .75, 1), ((1, 1), (-1, 1), 0, .75), ((-1, 1), (-1, -1), .75, 1)):
        q = [w(z, a, b), w(z, c, d), w(top, c, d), w(top, a, b)]; f = [(u0, shift), (u1, shift), (u1, shift + PILLAR / 8), (u0, shift + PILLAR / 8)]; T = np.array([[q[0], q[2], q[1]], [q[0], q[3], q[2]]]); S('ashlar').add(T, CREAM, [[f[0], f[2], f[1]], [f[0], f[3], f[2]]])
    q = [w(top, a, b) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; S('ashlar').quad(*q, CREAM, [(.02, .01), (.2, .01), (.2, .05), (.02, .05)])
    for h in (top - .95, top - 1.45, top - 1.95):  # round holes: two beside each other on the wide sides, one on the narrow ones
        a = np.arange(12) * np.pi / 6; R_ = .215
        for across, o, f in ((1, -.26, 1), (1, .26, 1), (1, -.26, -1), (1, .26, -1), (0, 0, 1), (0, 0, -1)):
            q = np.array([w(h + R_ * np.sin(x), (o + R_ * np.cos(x)) / 1.23, f * 1.012) if across else w(h + R_ * np.sin(x), f * 1.006, R_ * np.cos(x) / .59) for x in a]); T = np.stack([np.repeat(q.mean(0)[None], 12, 0), q, np.roll(q, -1, 0)], 1); n_ = np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]) @ (SIDE if across else ALONG) * f; N('dark').add(T if n_ > 0 else T[:, ::-1], lin('#3b332a'))
    c = pt(s, u, top + WREATH + .42); wreath(N('bronze'), c, ALONG); wreath(S('light_wreath'), c, ALONG, 7, 4); g = lin('#7f927f'); N('bronze').rod(pt(s, u, top), c + [0, 0, WREATH + SPIKE], .035, g, 4, .015)
    foot = [pt(s, u, top + (.36 if i % 2 else 0)) + ALONG * (i - 3) * .15 for i in range(7)]; [N('bronze').rod(a, b, .028, g, 3) for a, b in zip(foot, foot[1:])]      # the zigzag it stands on
    ring(box(s - 1.4, u - .75, s + 1.4, u + .75), z - 1, z + 4)
z = float(H(*FLAG)); f0 = pt(*FLAG, z); S('post').rod(f0 - [0, 0, .3], f0 + [0, 0, POLE], .30, C['white'], 10, .12); S('bronze').rod(f0 + [0, 0, POLE], f0 + [0, 0, POLE + .4], .2, C['bronze'], 6, .05); posts.append([*f0[:2], .4, z - 1, z + 4])
cloth = Soup(); n, m, W_, H_ = 18, 8, 15., 10.; e = SIDE; g = lambda i, j: f0 + e * (.25 + W_ * i / n) + [0, 0, POLE - .4 - H_ * j / m]
for i in range(n):
    for j in range(m): cloth.quad(g(i, j + 1), g(i + 1, j + 1), g(i + 1, j), g(i, j), (1, 1, 1), [(i / n, (j + 1) / m), ((i + 1) / n, (j + 1) / m), ((i + 1) / n, j / m), (i / n, j / m)])
mast = Soup(); mast.box((0, 0, -.3), (1, 0), (.24, .24, 9.1), C['post']); mast.box((0, 0, 8.8), (1, 0), (.3, 1.45, 1.7), C['bronze'])      # only from afar: near stands mast_near
mast_near = Soup(); c_, iron, glass = lin('#d3d3cb'), lin('#3a2c26'), lin('#cfd3cc'); mast_near.box((0, 0, -.3), (1, 0), (.46, .46, .42), c_); mast_near.rod((0, 0, 0), (0, 0, 8.6), .135, c_, 8, .105); mast_near.rod((0, 0, 8.55), (0, 0, 8.75), .13, iron, 8, .13); mast_near.box((0, 0, 8.75), (0, 1), (1.42, .10, .08), iron)
for y_ in (-.56, 0., .56):
    mast_near.box((0, y_, 8.83), (1, 0), (.36, .36, .07), iron); mast_near.box((0, y_, 8.90), (1, 0), (.25, .25, 1.18), glass); mast_near.box((0, y_, 10.08), (1, 0), (.36, .36, .07), iron)
    for a in (-1, 1):
        for b in (-1, 1): mast_near.box((a * .155, y_ + b * .155, 8.90), (1, 0), (.045, .045, 1.18), iron)
        mast_near.box((a * .16, y_, 8.90), (1, 0), (.03, .03, 1.18), iron); mast_near.box((0, y_ + a * .16, 8.90), (1, 0), (.03, .03, 1.18), iron)
    mast_near.rod((0, y_, 10.15), (0, y_, 10.36), .11, iron, 8, .07); mast_near.rod((0, y_, 10.36), (0, y_, 10.68), .07, iron, 8, .19)
masts = [[*xy(s, u), float(H(s, u)), float(np.arctan2(ALONG[1], ALONG[0]))] for s, u in MASTS]; posts += [[x, y, .2, z - 1, z + 4] for x, y, z, _ in masts]
# ---- retaining walls and fences of the map
for i, (t, g) in F['retaining_wall'].items():
    if g.distance(TERRACE) < 2 or not OUT.contains(g.buffer(.2)): continue
    p = kit.cut(g.simplify(.15), 12.); f, d, nn, _ = kit.frames(p); a = np.array([H(*(f + nn * o).T) for o in (-2, -1, 0, 1, 2)]); hi, lo = a.max(0) + .12, a.min(0) - .5
    if (hi - lo).max() < 1.: continue
    q = np.c_[np.stack(xy(*f.T), -1)]
    for j in range(len(q) - 1): v = np.array([*(q[j + 1] - q[j]), 0]); l = np.linalg.norm(v); S('bank').box([*(q[j] + q[j + 1]) / 2, min(lo[j], lo[j + 1])], v / l, (l + .1, .4, max(hi[j], hi[j + 1]) - min(lo[j], lo[j + 1])), lin('#a79f8f'))
    bar(q[::max(1, len(q) - 1) if len(g.coords) == 2 else 1].tolist(), float(lo.min()) - 1, float(hi.max()) + 1.2)
XYH = lambda x, y: H(*su(x, y))
WAYS = unary_union([g for t, g in F['way'].values()]).buffer(1.5)      # a gate where a path goes through
for i, (t, g) in F['fence'].items():
    for q in kit.lines(there(g.intersection(OUT.buffer(-.3)).difference(WAYS))): p = kit.cut(q, 5.); kit.fence(N('net'), p, XYH, 1.2 if 'playground' in str(t) else 1.8); bar(p[:, :2].tolist(), float(XYH(*p[:, :2].T).min()) - 1, float(XYH(*p[:, :2].T).max()) + 1.8)
# ---- stairs
for _, g, w, n, z0, z1 in STAIRS:
    for i in range(n): a, b = (np.array(g.interpolate(g.length * k / n).coords[0]) for k in (i, i + 1)); e = np.array([*np.subtract(xy(*b), xy(*a)), 0]); l = np.linalg.norm(e); z = z0 + (z1 - z0) * (i + .5) / n; N('stone').box([*xy(*(a + b) / 2), z - .5], e / l, (l + .02, w, .5), np.array(C['stone']) * (1 - .07 * (i % 2)))
    if g.length > 9 and n > 9:                     # low walls beside the long ones
        for o in (-1, 1):
            q = kit.cut(there(g.offset_curve(o * (w / 2 + .2))), 2.5); t = np.linspace(0, 1, len(q)); hz = z0 + (z1 - z0) * (t if np.hypot(*(q[0] - xy(*g.coords[0]))) < np.hypot(*(q[-1] - xy(*g.coords[0]))) else 1 - t)
            for j in range(len(q) - 1): v = np.array([*(q[j + 1] - q[j]), hz[j + 1] - hz[j]]); kit.sweep(S('stone'), np.array([q[j], q[j + 1]]), [(-.17, -.9), (-.17, .45), (.17, .45), (.17, -.9)][::-1], lambda x, y, a=q[j], v=v: hz[j] + ((np.asarray(x) - a[0]) * v[0] + (np.asarray(y) - a[1]) * v[1]) / (v[0]**2 + v[1]**2) * v[2], C['stone'], 4)
            bar(q.tolist(), float(hz.min()) - 1, float(hz.max()) + .6)
# ---- houses
Lz = np.load(HERE / 'data/laser.npz'); ss, uu = np.meshgrid(np.arange(Lz['t'].shape[0]) + land.S0, np.arange(Lz['t'].shape[1]) + land.U0, indexing='ij'); WALL = ['#d9d2c0', '#cfc9bb', '#d3c6a6', '#c9ccc9', '#e0dccf']
def tall(g, q=60): m = shapely.contains_xy(g.buffer(-1 if g.area > 60 else 0), ss, uu); return float(np.percentile(Lz['t'][m], q)) if m.sum() > 2 else None
def foot(g): c = np.array(g.exterior.coords); h = H(*c.T); return float(h.min()), float(np.median(h))
def padel(S, N):
    a, c = -110.2, -74.6; g_ = lin('#6f8f78'); shells = [[(1366, 75.2), (1369, 77.6), (1373, 79.), (1378, 79.6), (1386, 78.9), (1395, 77.2), (1404.5, 75.3)], [(1405.5, 77.), (1408, 80.2), (1412, 81.3), (1417, 81.6), (1425, 80.6), (1434, 78.6), (1444, 75.9)]]
    for q in shells:
        d = np.r_[0, np.cumsum([np.hypot(x1 - x0, z1 - z0) for (x0, z0), (x1, z1) in zip(q, q[1:])])] / 1.12
        for (s0, z0), (s1, z1), d0, d1 in zip(q, q[1:], d, d[1:]):
            Q = [pt(s0, a, z0), pt(s1, a, z1), pt(s1, c, z1), pt(s0, c, z0)]; w = (c - a) / 1.12; T = turned(np.array([[Q[0], Q[1], Q[2]], [Q[0], Q[2], Q[3]]])); U = [[(0, d0), (0, d1), (w, d1)], [(0, d0), (w, d1), (w, d0)]]; S('panes').add(T, g_, U); N('panes').add(T[:, ::-1] - [0, 0, .28], np.array(g_) * .55, U)
            for u in (a, c): A, B_ = pt(s0, u, z0), pt(s1, u, z1); N('dark').quad(A - [0, 0, .45], B_ - [0, 0, .45], B_ + [0, 0, .05], A + [0, 0, .05], C['dark']); N('dark').quad(B_ - [0, 0, .45], A - [0, 0, .45], A + [0, 0, .05], B_ + [0, 0, .05], C['dark'])
        for s, z in (q[0], q[-1]): block(S('dark'), s - .14, s + .14, a, c, z - .75, z - .05, C['dark'])
        for s in np.linspace(q[0][0] + .3, q[-1][0] - .3, 5):
            for u in (a + .3, c - .3): z = float(H(s, u)); top = float(np.interp(s, *zip(*q))) - .2; block(S('dark'), s - .16, s + .16, u - .16, u + .16, z - .5, top, C['dark']); posts.append([*xy(s, u), .25, z - 1, z + 4])
    blue, line = lin('#2f6fb4'), lin('#e8ecec')
    for s in (1373, 1391, 1412, 1431):            # courts of 20 x 10 m behind glass and mesh
        for u in (-103.5, -92.4, -81.3):
            z = float(H([s - 5, s + 5, s, s], [u, u, u - 5, u + 5]).max()) + .10; block(N('plain'), s - 8, s + 8, u - 5, u + 5, z - 1.2, z, blue)
            for q in ((s - 5.6, s - 5.55, u - 5, u + 5), (s + 5.55, s + 5.6, u - 5, u + 5), (s - 5.6, s + 5.6, u - .03, u + .03)): block(N('plain'), *q, z, z + .006, line)
            block(N('net'), s - .02, s + .02, u - 5, u + 5, z, z + .92, C['dark']); ring(box(s - 8, u - 5, s + 8, u + 5), z - 2, z + 3)
            for x in (-8, 8):
                N('dark').rod(pt(s + x, u - 5, z + 2.93), pt(s + x, u + 5, z + 2.93), .04, C['dark'], 5)
                for y_ in (-5, -2.5, 0, 2.5, 5): N('dark').rod(pt(s + x, u + y_, z - .3), pt(s + x, u + y_, z + 3.8), .05, C['dark'], 5)
                N('glass').quad(pt(s + x, u - 5, z), pt(s + x, u + 5, z), pt(s + x, u + 5, z + 2.9), pt(s + x, u - 5, z + 2.9), lin('#5d7f86')); N('glass').quad(pt(s + x, u + 5, z), pt(s + x, u - 5, z), pt(s + x, u - 5, z + 2.9), pt(s + x, u + 5, z + 2.9), lin('#5d7f86'))
for i, (t, g) in F['house'].items():
    if i in ('w33527519', 'r13136455', *land.GLASS.values(), *land.NOT) or not OUT.contains(g.buffer(-.5)): continue
    if i == 'w230054012': padel(S, N); continue
    lo, mid = foot(g); top = tall(g) or lo + 3.5; top = max(min(top, lo + 7.5) if g.area < 160 else top, mid + 2.9)      # a small house under a tree: the laser saw the tree
    if t['building'] == 'roof':
        T = sheet(g, 50, lambda s, u: np.full(np.shape(s), mid + 3.4)); S('roof').add(turned(world(T)), C['pale']); S('roof').add(turned(world(T - [0, 0, .25]))[:, ::-1], C['pale']); feet = []      # posts stand on land, also where the roof reaches over the lake
        for c in g.buffer(-.4).exterior.coords[:-1]:
            dry = Z['lake'].buffer(.6); c = Point(c) if not dry.contains(Point(c)) else shapely.ops.nearest_points(dry.boundary, Point(c))[0]
            if all(c.distance(f) > 1.2 for f in feet): feet.append(c); S('post').rod(pt(c.x, c.y, float(H(c.x, c.y)) - .3), pt(c.x, c.y, mid + 3.3), .08, C['post'], 5)
        print('roof on posts', i, len(feet), 'of', len(g.exterior.coords) - 1, 'over water m2', round(g.intersection(Z['lake']).area, 1), 'of', round(g.area, 1), 'height over ground', [round(mid + 3.4 - float(H(f.x, f.y)), 1) for f in feet], [(round(f.x, 1), round(f.y, 1)) for f in feet]); continue
    kit.house(S('plaster'), N('glass'), S('roof'), N('door'), list(there(g.simplify(.3)).exterior.coords), lo, top, WALL[sum(map(ord, i)) % 5], '#aaa69c', 'Clube' in str(t)); ring(g, lo - 1, top)
    print('house', i, t.get('name', ''), 'floor', round(lo, 1), 'top', round(top, 1))
# ---- greenhouses: roofs as the laser has them (40th percentile round about: without the trees that hang over), sides down to the ground
from scipy import ndimage as nd
def roofz(g):                                      # the laser sees trees and holes: a gently curved sheet fitted through its middle heights, falling off round at the eaves (photo 103)
    m = shapely.contains_xy(g.buffer(-3), ss, uu) & (Lz['t'] - Lz['g'] > 2.5); a, b, h = ss[m].astype(float), uu[m].astype(float), Lz['t'][m].astype(float); s0, u0 = a.mean(), b.mean(); base = lambda s, u: np.stack([np.ones_like(s), (s - s0) / 50, (u - u0) / 50, ((s - s0) / 50) ** 2], -1); w = np.ones(len(h), bool)
    for _ in range(6): k = np.linalg.lstsq(base(a[w], b[w]), h[w], rcond=None)[0]; d = h - base(a, b) @ k; w = (d < 1.2) & (d > -2.5)
    edge = g.exterior; return lambda s, u: np.maximum(base(np.asarray(s, float), np.asarray(u, float)) @ k - 2.2 * np.clip(1 - shapely.distance(edge, shapely.points(s, u)) / 6, 0, 1) ** 2, H(s, u) + 2.3)
def SIGN(Q, g):                                    # does this side look out of g?
    a, b = np.array(Q[0][:2]), np.array(Q[1][:2]); n = np.array([b[1] - a[1], a[0] - b[0]]); m = (a + b) / 2 + n / (np.linalg.norm(n) + 1e-9) * .05; return not g.contains(Point(*map(float, su(*m))))
for k, i in land.GLASS.items():
    g = F['house'][i][1].simplify(.4).buffer(0); A = sheet(g.segmentize(8.), 8., roofz(g)); T = turned(world(A)); c = lin('#6f675b' if k == 'roof' else '#66726b'); m = 'slats' if k == 'roof' else 'panes'; S(m).add(T, c, T[..., :2] @ np.stack([ALONG[:2], SIDE[:2]], 1) / 3.4)
    B_ = {}                                        # the roof's own edges carry the sides: no gap under the eaves
    for q in A.round(2):
        for a, b in zip(q, np.roll(q, -1, 0)): B_.setdefault(frozenset((tuple(a[:2]), tuple(b[:2]))), []).append((a, b))
    for l in B_.values():
        if len(l) > 1: continue
        a, b = l[0]; d = np.linalg.norm(b - a) / 1.12; p_, q_ = (pt(*v[:2], 0) for v in (a, b)); lo = [min(float(H(*v[:2])) - 1.2, v[2] - .3) for v in (a, b)]; Q = [[*p_[:2], lo[0]], [*q_[:2], lo[1]], [*q_[:2], b[2]], [*p_[:2], a[2]]]; S(m).quad(*(Q if SIGN(Q, g) else [Q[1], Q[0], Q[3], Q[2]]), np.array(c) * .8, [(0, 0), (d, 0), (d, 3), (0, 3)])
ring(land.ESTUFA, 60., 100.)
s0, u0, s1, u1 = F['house']['r13136455'][1].bounds; z = float(H(s0, (u0 + u1) / 2)); M = S('ashlar')      # its entrance tower (photo 102): pale stone, dark entrance with a glass front, tiled hip roof with wide eaves
for i in range(14): slabs(M, pt((s0 + s1) / 2, (u0 + u1) / 2, z - .5 + i * .58), ALONG, (s1 - s0, u1 - u0, .58), 300 + i)
e = [(s0 - .7, u0 - .7), (s1 + .7, u0 - .7), (s1 + .7, u1 + .7), (s0 - .7, u1 + .7)]; m = [((s0 + s1) / 2, u0 + 2.), ((s0 + s1) / 2, u1 - 2.)]; zt = z - .5 + 14 * .58
for q in (((0, 3), (m[1], m[0])), ((3, 2), (m[1],)), ((2, 1), (m[0], m[1])), ((1, 0), (m[0],))): a, b = (pt(*e[k], zt - .1) for k in q[0]); v = [pt(*k, zt + 1.7) for k in q[1]]; T = [[a, b, v[0]]] + ([[a, v[0], v[1]]] if len(v) > 1 else []); l = np.linalg.norm(b - a) / 1.12; S('rooftile').add(turned(np.array(T)), C['tiles'], np.array([[(0, 0), (l, 0), (l / 2, 3)]] * len(T)))
S('ashlar').quad(*[pt(*k, zt - .1) for k in e], np.array(CREAM) * .6, [(.02, .01), (.2, .01), (.2, .05), (.02, .05)])
picture('gate', (s0 - .03, u0 + 1.2), (s0 - .03, u1 - .6), z, z + 3., (-1, 0))
# ---- Pavilhao Carlos Lopes: masses from the laser, fronts by photos 30 and 75
def pavilion(S, N):
    b = 78.8; w, y, W = S('yellow'), lin('#e6c98a'), lin('#dbd4c5'); K = N('carved'); B = lambda M, *q, c=W: block(M, *q[:4], b + q[4], b + q[5], c)
    def hip(s0, s1, u0, u1, z0, z1, ds, du):       # tiled roof with a flat or sharp top
        a = [pt(s, u, b + z0) for s, u in ((s0, u0), (s1, u0), (s1, u1), (s0, u1))][::-1]; t = [pt(s, u, b + z1) for s, u in ((s0 + ds, u0 + du), (s1 - ds, u0 + du), (s1 - ds, u1 - du), (s0 + ds, u1 - du))][::-1]
        for i in range(4): j = (i + 1) % 4; l = np.linalg.norm(a[j] - a[i]); S('rooftile').quad(a[i], a[j], t[j], t[i], C['tiles'], [(0, 0), (l / 1.12, 0), (l / 1.12, 5), (0, 5)])
        S('rooftile').quad(*t, C['tiles'], [(0, 0), (1, 0), (1, 1), (0, 1)])
    body = [(1438, 1452, 95, 107), (1504, 1518, 95, 107), (1438, 1452, 133, 145), (1504, 1518, 133, 145)]
    for s0, s1, u0, u1 in body: B(w, s0, s1, u0, u1, -.6, 10.6, c=y); B(S('stone'), s0 - .12, s1 + .12, u0 - .12, u1 + .12, -.6, 1.5); B(S('white'), s0 - .45, s1 + .45, u0 - .45, u1 + .45, 10.2, 10.9); B(S('white'), s0 - .1, s1 + .1, u0 - .1, u1 + .1, 10.9, 11.8); hip(s0 + .4, s1 - .4, u0 + .4, u1 - .4, 11.7, 15.4, 3., 3.)
    for s0, s1 in ((1452, 1466.6), (1489.4, 1504)): B(w, s0, s1, 104, 144.5, -.6, 11.2, c=y); B(S('white'), s0, s1, 103.7, 144.8, 10.9, 11.5); hip(s0 - 6, s1 + 6, 103.7, 144.8, 11.5, 13.8, 7, 8); B(w, s0, s1, 97.4, 104, -.6, 6.7, c=y); hip(s0, s1, 95.2, 104.2, 7.2, 9., 0., 4.4); B(S('white'), s0, s1, 95.1, 97.6, 6.5, 7.2); B(S('stone'), s0, s1, 95.2, 97.4, -.6, 1.1)
    for u0, u1 in ((107, 133),): B(w, 1440, 1452, u0, u1, -.6, 11.4, c=y); B(w, 1504, 1516, u0, u1, -.6, 11.4, c=y); hip(1440, 1452, u0, u1, 11.4, 13, 5.9, 1); hip(1504, 1516, u0, u1, 11.4, 13, 5.9, 1)
    # cross hall: eaves 14.5 m, ridge 21 m, as wide as the front with its two bays (laser)
    B(w, 1467., 1489., 98.6, 145, -.6, 14.5, c=y); B(S('white'), 1466.7, 1489.3, 98.4, 145.4, 14.2, 14.9)
    r0, r1, zr, zt = 1466.7, 1489.3, b + 14.9, b + 21.; m = (r0 + r1) / 2
    for a, q in ((r0, m), (m, r1)): z = (zr, zt) if a == r0 else (zt, zr); Q = [pt(a, 98.4, z[0]), pt(q, 98.4, z[1]), pt(q, 145, z[1]), pt(a, 145, z[0])]; S('rooftile').add(turned(np.array([[Q[0], Q[1], Q[2]], [Q[0], Q[2], Q[3]]])), C['tiles'], [[(0, 0), (0, 5), (40, 5)], [(0, 0), (40, 5), (40, 0)]])
    T = np.array([pt(r0, 98.5, zr), pt(r1, 98.5, zr), pt(m, 98.5, zt)]); w.add([T], y); w.add([T[::-1]], y)
    T = np.array([pt(r0, 144.9, zr), pt(r1, 144.9, zr), pt(m, 144.9, zt)]); w.add([T], y); w.add([T[::-1]], y)
    M = N('white'); D = N('dark'); mirror = lambda q: np.concatenate([q, (np.array(q) * [-1, 1])[::-1]]); out_ = -SIDE
    def urn(s, u, z, k=1.): q = pt(s, u, b + z); K.rod(q, q + [0, 0, .35 * k], .22 * k, W, 14, .2 * k); K.rod(q + [0, 0, .35 * k], q + [0, 0, .95 * k], .2 * k, W, 14, .46 * k); K.rod(q + [0, 0, .95 * k], q + [0, 0, .98 * k], .46 * k, W, 14, .5 * k); K.rod(q + [0, 0, .98 * k], q + [0, 0, 1.12 * k], .5 * k, W, 14, .5 * k); K.rod(q + [0, 0, 1.12 * k], q + [0, 0, 1.15 * k], .5 * k, W, 14, .34 * k); K.rod(q + [0, 0, 1.15 * k], q + [0, 0, 1.6 * k], .34 * k, W, 14, .05 * k)
    front = lambda strokes, x, u, z, depth=1., cell=.085, back=.16: orn.carve(K, strokes, pt(m + x, u, b + z), ALONG, out_, W, depth, cell, back)
    # ---- the front, photos 30 and 10: a tall middle 14.8 m wide between giant pilasters, a bay of 4 m with a tile picture on each side
    B(w, m - 7.3, m + 7.3, 94.9, 98.6, -.6, 15.6, c=y); B(S('stone'), m - 7.45, m + 7.45, 94.72, 95., -.6, 1.1)
    half = [(-6.1, 14.8), (-6.1, 16.1), *round_off([(-6.1, 16.1), (-5.1, 16.3), (-4.6, 17.), (-4.75, 17.7), (-5.45, 18.1)], 2)[1:], (-5.5, 18.75), *round_off([(-5.5, 18.75), (-4.5, 18.85), (-3.6, 19.3), (-2.9, 20.1), (-2., 20.75), (-1.45, 20.85)], 2)[1:], (-1.45, 21.3)]
    gable = Polygon(mirror(np.array(half))).buffer(0); inner = gable.buffer(-.55, join_style='mitre').union(box(-6.1, 14.8, 6.1, 15.4)).intersection(gable)
    def plate(g, u0, u1, c):                       # an upright plate of any outline (across, up), front at u0, back at u1
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
            T = np.array([pt(m + s, u0, b + z) for s, z in np.array(t.exterior.coords)[:3]]); T = T if np.cross(T[1] - T[0], T[2] - T[0]) @ SIDE < 0 else T[::-1]; S('white').add([T], c); S('white').add([T[::-1] + SIDE * (u1 - u0)], c)
        for q in shapely.get_parts(g):
            e = np.array(shapely.geometry.polygon.orient(q).exterior.coords)
            for p, q_ in zip(e, e[1:]): A, E = (pt(m + v[0], u0, b + v[1]) for v in (p, q_)); d = SIDE * (u1 - u0); S('white').quad(A, E, E + d, A + d, c); S('white').quad(A + d, E + d, E, A, c)
    plate(gable, 94.9, 95.9, y); plate(gable.difference(inner), 94.45, 95.95, W); front(orn.mirror(orn.volute(-5.0, 17.2, .55, 1.2, 1.5, -1) + orn.leaf(-4.1, 16.5, 1.9, .9)), 0, 94.8, 0)
    # the top piece: a scrolled frame round an oval window, a crown on it
    plate(Polygon(mirror(round_off([(-1.5, 21.), (-1.75, 21.6), (-1.25, 22.), (-1.2, 23.1), (-.8, 23.7), (0, 24.)], 2))), 94.6, 95.7, W); a = np.linspace(0, 2 * np.pi, 21)[:-1]; D.add(np.array([[q := pt(m, 94.56, b + 22.35), pt(m + .5 * np.cos(i), 94.56, b + 22.35 + .72 * np.sin(i)), pt(m + .5 * np.cos(j), 94.56, b + 22.35 + .72 * np.sin(j))][::(1 if (np.cross(ALONG, [0, 0, 1.]) @ out_) > 0 else -1)] for i, j in zip(a, np.roll(a, -1))]), lin('#2d3230'))
    ring_ = [orn.stroke(np.c_[.60 * np.cos(np.linspace(0, 6.3, 26)), 22.35 + .84 * np.sin(np.linspace(0, 6.3, 26))], .13), orn.stroke([(0, 22.1), (0, 22.55)], [.2, .14], .7)]
    front(ring_ + orn.mirror(orn.volute(-1.35, 21.5, .38, 0., 1.4, 1) + orn.volute(-.95, 23.35, .3, .5, 1.3, 1) + orn.leaf(-1.2, 22.0, 1.7, .9)) + orn.leaf(0, 23.5, np.pi / 2, 1.2, .55) + orn.mirror(orn.leaf(-.3, 23.5, 2.1, .85)), 0, 94.6, 0)
    # giant pilasters with leafy capitals, a cornice block and an urn each; nothing runs across between them
    for o in (-6.65, 6.65):
        x = m + o; B(M, x - .68, x + .68, 94.3, 95.3, -.6, 14.9); B(S('stone'), x - .8, x + .8, 94.18, 95.3, -.6, 1.1); B(M, x - .78, x + .78, 94.2, 95.3, 12.95, 13.15); front(orn.capital(1.75, 1.6), o, 94.3, 13.1)
        B(M, x - .85, x + .85, 94.12, 95.6, 14.7, 15.15); B(M, x - 1.05, x + 1.05, 93.92, 95.8, 15.15, 15.4); B(M, x - 1.2, x + 1.2, 93.75, 95.9, 15.4, 15.65); B(M, x - .62, x + .62, 94.35, 95.6, 15.65, 16.6); urn(x, 94.95, 16.6, 1.15)
    # portal: arched door with round columns, carved field over it
    picture('door', (m - 1.65, 94.86), (m + 1.65, 94.86), b + 1.1, b + 5.7, (0, -1)); B(M, m - 3.3, m - 1.75, 94.55, 95., 1.1, 7.1); B(M, m + 1.75, m + 3.3, 94.55, 95., 1.1, 7.1); B(M, m - 1.8, m + 1.8, 94.6, 95., 5.75, 7.1)
    for o in (-2.2, 2.2): q = pt(m + o, 94.25, b + 1.1); K.rod(q, q + [0, 0, .3], .36, W, 18, .30); K.rod(q + [0, 0, .3], q + [0, 0, 3.6], .28, W, 18, .24); K.rod(q + [0, 0, 3.6], q + [0, 0, 3.95], .24, W, 18, .4); B(M, m + o - .42, m + o + .42, 93.85, 94.6, 3.95, 4.3)
    front([orn.stroke(np.c_[2.05 * np.cos(np.linspace(0, np.pi, 22)), 4.35 + 1.75 * np.sin(np.linspace(0, np.pi, 22))], .17)] + orn.mirror(orn.leaf(-.45, 6.55, np.pi - .15, 1.3, .5) + orn.volute(-2.2, 6.55, .42, .4, 1.5, 1)) + [orn.stroke([(0, 6.3), (0, 6.75)], .34, .9)] + orn.leaf(0, 6.0, np.pi / 2, .8, .6), 0, 94.6, 0)
    # balcony: bowed in the middle, turned balusters, posts with urns, on four scrolled brackets
    bow = lambda x: 93.45 - .75 * np.sqrt(np.clip(1 - (x / 2.6) ** 2, 0, None)); X_ = np.linspace(-5.3, 5.3, 43)
    for z0, z1, o in ((7.1, 7.45, 0.), (8.42, 8.66, .1)):
        for x0, x1 in zip(X_, X_[1:]):
            u0, u1 = bow(x0) + o, bow(x1) + o; A, E, F_, G_ = pt(m + x0, u0, b), pt(m + x1, u1, b), pt(m + x1, 95. if o == 0 else u1 + .22, b), pt(m + x0, 95. if o == 0 else u0 + .22, b); lo, hi = np.array([0, 0, z0]), np.array([0, 0, z1]); T = turned(np.array([[A + hi, E + hi, F_ + hi], [A + hi, F_ + hi, G_ + hi]])); M.add(T, W); M.add(T[:, ::-1] - (hi - lo), np.array(W) * .8); q = [A + lo, E + lo, E + hi, A + hi]; M.quad(*(q if np.cross(q[1] - q[0], q[2] - q[0]) @ out_ > 0 else q[::-1]), W)
    for x in np.arange(-5.1, 5.15, .34):
        if min(abs(abs(x) - k) for k in (2.7, 5.1)) < .3: continue
        q = pt(m + x, bow(x) + .2, b + 7.45); K.rod(q, q + [0, 0, .42], .06, W, 8, .12); K.rod(q + [0, 0, .42], q + [0, 0, .98], .12, W, 8, .055)
    for x in (-5.1, -2.7, 2.7, 5.1): B(M, m + x - .26, m + x + .26, bow(x) - .05, bow(x) + .5, 7.45, 8.75); urn(m + x, bow(x) + .22, 8.75, .55)
    for x in (-4.6, -2.95, 2.95, 4.6):
        for k in range(6): d = 1.45 * (1 - (k / 6) ** 1.7); B(M, m + x - .3, m + x + .3, 94.95 - d, 95., 7.1 - .36 * (k + 1), 7.1 - .36 * k)
        front(orn.volute(0, 6.5, .34, 1.5, 1.4, 1) + orn.leaf(0, 6.2, -np.pi / 2, 1.3, .5), x, 93.62, 0, .8)
    # window over it and the coat of arms between its two figures under a broken pediment
    picture('window', (m - 1.3, 94.84), (m + 1.3, 94.84), b + 8., b + 12.3, (0, -1)); B(M, m - 1.5, m + 1.5, 94.6, 95., 12.2, 12.75)
    for o in (-1.65, 1.65): B(M, m + o - .32, m + o + .32, 94.5, 95., 7.45, 12.75); front(orn.moved(orn.capital(.85, .75), 0, 11.95) + orn.leaf(0, 11.7, -np.pi / 2, 1.9, .3), o, 94.5, 0)
    for o in (-1, 1): T = [pt(m + o * x, u, b + z) for u in (94.05, 95.) for x, z in ((2.75, 12.75), (1.1, 13.95), (1.0, 13.6), (2.75, 12.4))]; [M.quad(*(q if np.cross(q[1] - q[0], q[2] - q[0]) @ n_ > 0 else q[::-1]), W) for q, n_ in (((T[0], T[1], T[2], T[3]), out_), ((T[0], T[1], T[5], T[4]), np.array([0, 0, 1.])), ((T[3], T[2], T[6], T[7]), np.array([0, 0, -1.])), ((T[1], T[2], T[6], T[5]), -o * ALONG), ((T[0], T[3], T[7], T[4]), o * ALONG))]
    front(orn.mirror(orn.volute(-2.45, 13.3, .42, 0., 1.5, 1) + orn.leaf(-1.9, 13.3, 2.0, 1.5, .5) + orn.leaf(-1.1, 15.6, 2.2, 1.0, .5) + orn.volute(-.8, 16.1, .34, .6, 1.4, 1) + orn.leaf(-.2, 12.9, np.pi - .5, 1.5, .4)), 0, 94.75, 0)
    front([orn.stroke([(0, 14.1), (0, 15.2)], [.45, .72], .55), orn.stroke(np.c_[.80 * np.cos(np.linspace(0, 6.3, 26)), 14.8 + 1.02 * np.sin(np.linspace(0, 6.3, 26))], .13, 2.6)] + [orn.stroke([(-.62, 16.), (.62, 16.)], .16, 1.6)] + [s_ for x in (-.5, -.25, 0, .25, .5) for s_ in orn.leaf(x, 16.05, np.pi / 2 - x * .7, .62 + .2 * (x == 0), .5)], 0, 94.45, 0, back=.46)
    # bays beside it: tile picture between white frames, louvres, cornice and parapet, a steep red roof rising to the hall
    for o in (-1, 1):
        s0, s1 = sorted((m + o * 7.3, m + o * 11.2)); c = m + o * 8.95; B(w, s0, s1, 95.6, 98.6, -.6, 10.9, c=y); B(S('stone'), s0, s1 + .1 * (o > 0), 95.42, 95.7, -.6, 1.5); x = m + o * 10.75; B(M, x - .5, x + .5, 95.3, 95.8, 1.5, 10.); front(orn.capital(1.3, 1.25), o * 10.75, 95.3, 8.7)
        picture('azulejo', (c - 1.2, 95.52), (c + 1.2, 95.52), b + 1.75, b + 7.1, (0, -1)); [B(M, *q) for q in ((c - 1.42, c - 1.2, 95.45, 95.7, 1.5, 7.35), (c + 1.2, c + 1.42, 95.45, 95.7, 1.5, 7.35), (c - 1.42, c + 1.42, 95.4, 95.7, 7.1, 7.4), (c - 1.42, c + 1.42, 95.42, 95.7, 1.5, 1.75))]; [B(D, c + q - .52, c + q + .52, 95.54, 95.7, 8.1, 9.1, c=C['louvre']) for q in (-.6, .6)]
        lo, hi = min(s0, s1 - 4.2), s1; B(S('white'), s0 - .3 * (o < 0), s1 + .3 * (o > 0), 95.05, 98.6, 10., 10.35); B(S('white'), s0 - .5 * (o < 0), s1 + .5 * (o > 0), 94.8, 98.6, 10.35, 10.7); B(S('white'), s0 - .05, s1 + .05, 95.4, 95.8, 10.7, 11.75); B(M, x - .5, x + .5, 95.25, 95.95, 10.7, 12.); urn(x, 95.6, 12., .85)
        front(orn.volute(o * .9, .45, .5, np.pi / 2 - o * 1.1, 1.5, -o) + orn.leaf(-o * .6, .2, np.pi / 2 - o * .9, 1.1, .4), o * 8.6, 95.35, 11.2)
        a, d = (pt(q, 95.8, b + 11.6) for q in (s0, s1)); f, g_ = (pt(q, 98.5, b + 14.7) for q in (s0, s1)); S('rooftile').add(turned(np.array([[a, d, g_], [a, g_, f]])), C['tiles'], [[(0, 0), (3.5, 0), (3.5, 4)], [(0, 0), (3.5, 4), (0, 4)]]); e_ = s1 if o > 0 else s0; T = np.array([[pt(e_, 95.8, b + 11.6), pt(e_, 98.6, b + 11.6), pt(e_, 98.6, b + 14.7)]]); w.add(T, y); w.add(T[:, ::-1], y); B(w, s0, s1, 95.8, 98.6, 10.7, 11.6, c=y)
    # steps: nine, each with a nose that throws a line of shadow, between low side walls; pedestals of the two stone women
    for i in range(9):
        z, u, k = 1.1 - .19 * i, 94.5 - .36 * (i + 1), 3.4 + .13 * i; B(N('stone'), m - k, m + k, u, 94.6, -.7, z - .045, c=np.array(C['stone']) * .74); B(N('stone'), m - k - .02, m + k + .02, u - .035, 94.6, z - .045, z, c=np.array(C['stone']) * (1.05 if i % 2 else 1.))
        for o in (-1, 1): B(M, *sorted((m + o * (k + .02), m + o * (k + .5))), u, 94.7, -.7, z + .42)
    ring(box(m - 5.1, 91.2, m + 5.1, 95.), 77., 100.)
    for o in (-5.6, 5.6): B(M, m + o - .75, m + o + .75, 91.2, 92.7, -.4, .1); B(M, m + o - .62, m + o + .62, 91.33, 92.57, .1, 1.2); B(M, m + o - .78, m + o + .78, 91.17, 92.73, 1.2, 1.5)
    for s in (1452.6, 1455.4, 1458.2, 1461., 1495., 1497.8, 1500.6, 1503.4): q = pt(s, 91.2, float(H(s, 91.2))); M.rod(q, q + [0, 0, 8.6], .055, W, 7, .035); posts.append([*q[:2], .1, q[2] - 1, q[2] + 4])      # flagpoles, no flags
    def panel(s, u, a, h0, h1, wide, face):                                                                     # picture of tiles, louvres above, on a front that looks to -u, +u, -s or +s
        for k, (d, c, x, z0, z1) in enumerate(((.05, 'white', wide, h0, h1), (.09, 'blue', wide - .5, h0 + .25, h1 - .25), (.06, 'louvre', wide, 8.7, 9.7))):
            if h1 < h0 and k < 2: continue
            if c == 'blue': f = dict(w=((s - x / 2, u - d), (s + x / 2, u - d), (0, -1)), e=((s - x / 2, u + d), (s + x / 2, u + d), (0, 1)), s=((s - d, u - x / 2), (s - d, u + x / 2), (-1, 0)), n=((s + d, u - x / 2), (s + d, u + x / 2), (1, 0)))[face]; picture('azulejo', f[0], f[1], b + z0, b + z1, f[2]); continue
            q = dict(w=(s - x / 2, s + x / 2, u - d, u), e=(s - x / 2, s + x / 2, u, u + d), s=(s - d, s, u - x / 2, u + x / 2), n=(s, s + d, u - x / 2, u + x / 2))[face]; B(N('white' if c == 'white' else 'dark'), *q, z0, z1, c=C[c])
    for s0, s1, u0, u1 in body:
        for face, k in ((('w', 'e')[u0 > 100], 0), (('s', 'n')[s0 > 1480], 1)):
            L = (s1 - s0, u1 - u0)[k]; f = L / 14; e, o = ((ALONG, SIDE * (1 if face == 'e' else -1)) if not k else (SIDE, ALONG * (1 if face == 'n' else -1)))
            on = lambda x, d=0.: ((s0 + x, u0 - d if face == 'w' else u1 + d) if not k else (s0 - d if face == 's' else s1 + d, u0 + x)); out = (o @ ALONG, o @ SIDE)
            def flat(x0, x1, z0, z1, d, c=W, M=M): p, q = on(x0), on(x1, d); B(M, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), z0, z1, c=c)
            for x in (.7 * f, 4. * f, L - 4. * f, L - .7 * f):                                                 # pilasters with leafy capitals
                flat(x - .48, x + .48, 1.5, 10.2, .24); orn.carve(K, orn.capital(1.35, 1.25), pt(*on(x, .24), b + 8.75), e, o, W, 1., .095); flat(x - .7, x + .7, 9.95, 10.25, .5)
            x0, x1 = 4. * f + .5, L - 4. * f - .5; flat(x0, x1, 7.7, 8.1, .2); n = 3
            for i in range(n): a = x0 + .2 + (x1 - x0 - .2) * i / n; flat(a, a + (x1 - x0 - .2) / n - .2, 8.4, 9.5, .05, C['louvre'], D)
            if not k: picture('azulejo', on(x0 + .05, .07), on(x1 - .05, .07), b + 1.6, b + 7.7, out)
            else:
                c = L / 2; picture('side', on(c - 1.1, .1), on(c + 1.1, .1), b + 4., b + 7., out); flat(c - 1.45, c - 1.1, 3.7, 7.3, .16); flat(c + 1.1, c + 1.45, 3.7, 7.3, .16); flat(c - 1.6, c + 1.6, 7., 7.4, .26); flat(c - 1.6, c + 1.6, 3.6, 4., .26)
                for a_, b_, z0, z1 in ((c - 1.5, c + 1.5, 2., 2.14), (c - 1.5, c + 1.5, 3.1, 3.24), (c - 1.5, c - 1.36, 2., 3.2), (c + 1.36, c + 1.5, 2., 3.2)): flat(a_, b_, z0, z1, .09)
            for x0, x1 in ((.7 * f + .8, 4. * f - .8), (L - 4. * f + .8, L - .7 * f - .8)):                     # narrow fields: moulded frame with a head on top
                for q in ((x0, x1, 2., 2.16), (x0, x1, 6.7, 6.86), (x0, x0 + .16, 2., 6.8), (x1 - .16, x1, 2., 6.8)): flat(*q, .1)
                orn.carve(K, orn.head(0, .55, .95) + orn.mirror(orn.volute(-.5, 0., .24, 1., 1.3, 1)), pt(*on((x0 + x1) / 2, .02), b + 6.75), e, o, W, 1., .08); flat(x0 + .05, x1 - .05, 8.4, 9.5, .05, C['louvre'], D)
            c = ((s0 + s1) / 2, (u0 + u1) / 2); q = (c[0] - 3, c[0] + 3, *((u0 - .1, u0 + .5) if face == 'w' else (u1 - .5, u1 + .1))) if not k else (*((s0 - .1, s0 + .5) if face == 's' else (s1 - .5, s1 + .1)), c[1] - 3, c[1] + 3); e, o = ((ALONG, SIDE * (1 if face == 'e' else -1)) if not k else (SIDE, ALONG * (1 if face == 'n' else -1))); v = pt((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, b + 11.8); cutout(M, mirror(round_off([(-3.3, 0), (-3.4, .7), (-2.7, .8), (-2.2, 1.3), (-1.9, 2.2), (-1.1, 2.4), (-.6, 3.), (0, 3.2)])), v - o * .3, e, o, .6, W); orn.carve(K, orn.mirror(orn.volute(-2.75, .45, .42, 0., 1.5, 1) + orn.volute(-1.5, 1.75, .36, .5, 1.4, 1) + orn.leaf(-.3, .3, 2.3, 1.7, .45)) + orn.leaf(0, .4, np.pi / 2, 2., .5), v + o * .3, e, o, W, 1., .08); [urn((s0 + .3, s1 - .3)[a], (u0 + .3, u1 - .3)[c_], 11.8, .9) for a in (0, 1) for c_ in (0, 1)]
    for s0, s1 in ((1452, 1466.6), (1489.4, 1504)):                                                             # low colonnades with glass behind
        [picture('glazed', (s0 + .3 + i * 2, 97.3), (s0 + 2.3 + i * 2, 97.3), b + 1.1, b + 6.4, (0, -1)) for i in range(7)]
        for o in np.linspace(.9, s1 - s0 - .9, 7): q = pt(s0 + o, 95.8, b + 1.1); M.rod(q, q + [0, 0, 5.4], .33, W, 9, .28)
        for i in range(6): B(M, (s0 + s1) / 2 - 3, (s0 + s1) / 2 + 3, 95.2 - .36 * (i + 1), 95.3, -.6, 1.1 - .18 * i)
    for s in np.arange(1456, 1503, 6.5):                                                                         # back front
        if not 1465 < s < 1491: panel(s, 144.5, 0, 9, 1, 3.4, 'e'); picture('side', (s - 1.2, 144.56), (s + 1.2, 144.56), b + 2.2, b + 6.4, (0, 1))
    for u in np.arange(111, 131, 5.): picture('side', (1439.94, u - 1.2), (1439.94, u + 1.2), b + 2.2, b + 6.4, (-1, 0)); picture('side', (1516.06, u - 1.2), (1516.06, u + 1.2), b + 2.2, b + 6.4, (1, 0)); panel(1440, u, 0, 9, 1, 3., 's'); panel(1516, u, 0, 9, 1, 3., 'n')
pavilion(S, N); ring(box(1438, 95, 1518, 145), 77., 100.)
# ---- trees: the city's list, height from the laser, k...: small-objects' models of trees_lamps/trees_parque.glb, 9 m high; the rest shared street trees
TREES = dict(pine=13.4, olive=5.55, young=6.28, nettle=9.12, jacaranda=9.63, plane=16.2, kpine=9., kcasuarina=9., kcypress=9., kjudas=9., klime=9.); KIND = dict(Celtis='nettle', Jacaranda='jacaranda', Platanus='plane', Pinus='pine', Casuarina='kcasuarina', Cupressus='kcypress', Olea='olive', Prunus='young', Cercis='kjudas', Punica='olive', Pittosporum='olive', Quercus='plane', Aesculus='plane')
trees = {k: [] for k in TREES}; shut = unary_union([Z['building'], *[Z[k] for k in ('lake', 'pond', 'fountain', 'basin', 'steps', 'asphalt', 'tennis')]]).buffer(.4); shapely.prepare(shut); r = np.random.default_rng(4); gone = moved = 0; WAYS_ = unary_union([g for t, g in F['way'].values()])
for x, y, z, h, name in P['trees']:
    s, u = map(float, su(x, y))
    if shut.contains(Point(s, u)): gone += 1; continue
    k = KIND.get(name.split()[0], 'plane' if h > 13 else 'nettle' if h > 6.5 else 'young'); k = 'klime' if k == 'nettle' and h <= 9 else k; row = k == 'klime' and 1190 < s < 1735 and (27 < u < 62 or -70 < u < -34); h = min(max(h, np.interp(s, (1205, 1700), (5.6, 8.5)) * r.uniform(.94, 1.06) if row else 3.4), 24.); L = WAYS_.interpolate(WAYS_.project(Point(s, u))) if WAYS_.distance(Point(s, u)) < .95 else None      # a trunk on a path's middle line steps aside
    if L is not None: v = np.array([s - L.x, u - L.y]); l = np.hypot(*v); v = v / l if l > .05 else np.array([0., 1.]); s, u = L.x + v[0] * 1.1, L.y + v[1] * 1.1; x, y = (float(q) for q in xy(s, u)); moved += 1
    trees[k].append([round(x, 2), round(y, 2), round(float(H(s, u)) - .03, 2), int(r.integers(360)), round(h / TREES[k], 3), round(h, 1)])
# shortcut: a screen of our own, not in the city's list, along the north-east edge where the simple city ends and its bare backdrop shows; take it out when far's land there is good
at_ = [Point(*map(float, su(v[0], v[1]))) for l in trees.values() for v in l]; new = 0
for a, b in (((-619., 2211.), (-479.4, 2165.3)), ((-657.5, 2223.3), (-625., 2213.))):
    d0, d1 = sorted(land.LINE.project(Point(q)) for q in (a, b)); q = OUT.buffer(-3.4).exterior
    for d in np.arange(d0, d1, 1.6):
        c = q.interpolate(q.project(Point(*map(float, su(*land.LINE.interpolate(d).coords[0]))))); c = Point(c.x + r.uniform(-.6, .6) - 3.2 * (int(d / 1.6) % 2), c.y + r.uniform(-.6, .6))
        if WAYS_.distance(c) < 1.6 or shut.contains(c) or min(c.distance(v) for v in at_) < 3.2: continue
        x, y = map(float, xy(c.x, c.y)); h = float(r.uniform(8, 12.5)); k = ('nettle', 'jacaranda', 'nettle')[new % 3]; at_.append(c); new += 1; trees[k].append([round(x, 2), round(y, 2), round(float(H(c.x, c.y)) - .03, 2), int(r.integers(360)), round(h / TREES[k], 3), round(h, 1)])
ISLAND = (1638.7, -129.1)
def plant(k, c, h): x, y = map(float, xy(c.x, c.y)); at_.append(c); trees[k].append([round(x, 2), round(y, 2), round(float(H(c.x, c.y)) - .03, 2), int(r.integers(360)), round(h / TREES[k], 3), round(h, 1)])
free = lambda c, gap, way=1.6: OUT.buffer(-1).contains(c) and WAYS_.distance(c) > way and not shut.contains(c) and min(c.distance(v) for v in at_) > gap
# round the greenhouse and on the lake's island as in photos 102 and 103, not in the city's list; bushes: small-objects' leafy ball, drawn wide
bushes = []; bush = lambda c, w, h: (lambda h: bushes.append([*(round(float(v), 2) for v in xy(c.x, c.y)), round(float(H(c.x, c.y)) - .8 * h, 2), round(float(r.uniform(0, 6.28)), 2), round(w, 2), round(1.8 * h, 2)]))(min(h, .62 * w))
for g in (land.ESTUFA, *[F['house'][i][1] for i in ('w230054012', 'w243323396', 'w977446334', 'r13137985', 'r13137564', 'w246339032')]):
    line = g.buffer(3.2).exterior
    for d in np.arange(0, line.length, 1.9):
        c = line.interpolate(d); c = Point(c.x + r.uniform(-.7, .7), c.y + r.uniform(-.7, .7))
        if g is land.ESTUFA and c.x > 1700 and c.y > -140: continue
        if free(c, 3.6): plant(('nettle', 'olive', 'jacaranda', 'nettle', 'olive')[len(at_) % 5], c, float(r.uniform(6, 11.5)))
        elif free(c, .9, 1.9): [bush(Point(c.x + r.normal(0, .4), c.y + r.normal(0, .4)), r.uniform(1.8, 3.6), r.uniform(1.4, 3.2)) for _ in range(2)]
for g, *_ in SCREEN:                               # before the high hedge: low bushy trees, so that no wall stands there
    for d in np.arange(.8, g.length, 1.5):
        c = g.interpolate(d); v = np.array(OUT.centroid.coords[0]) - [c.x, c.y]; v = v / np.hypot(*v); c = Point(c.x + v[0] * r.uniform(1., 2.2), c.y + v[1] * r.uniform(1., 2.2))
        if free(c, 2.3, 1.5): plant('olive', c, float(r.uniform(3.4, 5.6)))
for q in shapely.get_parts(Z['lake']):
    for hole in q.interiors:
        g = Polygon(hole).buffer(-1.2); shapely.prepare(g)
        for s, u in r.uniform(g.bounds[:2], g.bounds[2:], (140, 2)):
            c = Point(s, u)
            if not g.contains(c) or c.distance(Point(ISLAND)) < 2.2: continue
            if min(c.distance(v) for v in at_) > 3.6 and g.buffer(-1.5).contains(c) and WAYS_.distance(c) > 1.6: plant(('jacaranda', 'nettle', 'olive')[len(at_) % 3], c, float(r.uniform(5, 8.5)))
            elif WAYS_.distance(c) > 1.9 and all(np.hypot(*np.subtract(xy(s, u), b[:2])) > 1.5 for b in bushes): [bush(Point(c.x + r.normal(0, .5), c.y + r.normal(0, .5)), r.uniform(1.7, 3.6), r.uniform(1., 2.3)) for _ in range(2)]
poplars = []                                       # slim, about twice as high as all else (photo 103); own list: the shared trees know only one scale for width and height
for a, b, h in ((1650.6, -128.6, 21.), (1653.2, -126.4, 18.), (1648.6, -125.4, 17.), (1645.4, -128.2, 15.)): c = Point(a, b); at_.append(c); x, y = map(float, xy(a, b)); poplars.append([round(x, 2), round(y, 2), round(float(H(a, b)) - .05, 2), round(float(r.uniform(0, 6.28)), 2), round(h * .21 / 3.0, 3), round(h / 8.5, 3)]); posts.append([x, y, .3, poplars[-1][2] - .5, poplars[-1][2] + 2.5])
line = land.ESTUFA.buffer(.9).exterior              # climbers and tall shrubs right before the long brown wall, on the lake's side
for d in np.arange(0, line.length, 1.25):
    c = line.interpolate(d)
    if Z['lake'].distance(c) > 30 or WAYS_.distance(c) < 1.5 or shut.buffer(-.4).contains(c) or not OUT.contains(c): continue
    w, h = r.uniform(1.8, 2.9), r.uniform(1.7, 3.3); bushes.append([*(round(float(v), 2) for v in xy(c.x, c.y)), round(float(H(c.x, c.y)) - .8 * h, 2), round(float(r.uniform(0, 6.28)), 2), round(w, 2), round(1.8 * h, 2)])
giant = []; q = max(shapely.get_parts(Z['lake']), key=lambda q: q.area); line = Polygon(q.exterior).buffer(1.9).exterior
for d in np.arange(0, line.length, 2.1):           # banks under the greenhouse and at both ends; the lawn side stays open
    c = line.interpolate(d); toward = land.ESTUFA.distance(c) < 34 or c.x > 1668
    if not toward or not free(c, .8, 1.7): continue
    if int(d / 2.1) % 4 == 0: giant.append([*(round(float(v), 2) for v in xy(c.x, c.y)), round(float(H(c.x, c.y)) - .1, 2), round(float(r.uniform(0, 6.28)), 2), round(float(r.uniform(.7, 1.15)), 2)])
    else: bush(c, float(r.uniform(1.6, 3.0)), float(r.uniform(1.0, 2.2)))
(HERE / 'data/giant.json').write_text(json.dumps(dict(strelitzia=[[*v, v[4]] for v in giant], poplar=poplars))); print('giant leaves', len(giant))
print('bushes', len(bushes), 'trees with ours', sum(map(len, trees.values()))); (HERE / 'data/bushes.json').write_text(json.dumps(bushes)); posts += [[x, y, round(w * .33, 2), z - 1, z + 2] for x, y, z, _, w, h in bushes]
np.savez_compressed(HERE / 'cache/crowns.npz', at=np.array([[x, y, z, h] for l in trees.values() for x, y, z, _, _, h in l]))
print('screen at the edge of the map', new)
print('trees', {k: len(v) for k, v in trees.items()}, 'left out on roads, water, roofs', gone, 'moved off a path', moved)
# ---- figures of the statues session (ORDERS.md, deliveries); origin under the foot, front +x
r = np.random.default_rng(31); pits = []; LEAVES = [lin(v) for v in ('#a8843a', '#8a6a30', '#b59a4c', '#6f5a2c', '#8f8a3e')]
for x, y, *_ in trees['klime'] + trees['nettle']:
    s, u = map(float, su(x, y))
    if not Z['walk'].contains(box(s - .8, u - .8, s + .8, u + .8)): continue
    pits.append((s, u)); q = np.array([(s - .62, u - .62), (s + .62, u - .62), (s + .62, u + .62), (s - .62, u + .62)]); q = np.c_[q, H(*q.T) + .025]; T = turned(world(np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]))); N('kerb').add(T, lin('#6a5a46'), T[..., :2] / 1.1); z = float(q[:, 2].mean())
    for a in ((s - .74, s + .74, u - .74, u - .62), (s - .74, s + .74, u + .62, u + .74), (s - .74, s - .62, u - .62, u + .62), (s + .62, s + .74, u - .62, u + .62)): block(N('kerb'), *a, z - .3, z + .022, np.array(lin('#b9b3a4')) * r.uniform(.9, 1.05))
    for _ in range(16):                            # leaves lie thickest in and round the pit
        d, a = abs(r.normal(0, 1.5)) + .25, r.uniform(0, 6.28); c = np.array([s + d * np.cos(a), u + d * np.sin(a)]); k, b = r.uniform(.035, .06), r.uniform(0, 6.28); zc = float(H(*c)) + .034; v = np.array([(np.cos(b), np.sin(b)), (-np.sin(b), np.cos(b))]) * k; Q = np.array([[*(c + v[0] * 1.5), zc], [*(c + v[1]), zc + .012], [*(c - v[0] * 1.5), zc], [*(c - v[1]), zc + .004]]); N('litter').add(turned(world(np.array([[Q[0], Q[1], Q[2]], [Q[0], Q[2], Q[3]]]))), LEAVES[r.integers(5)])
seat = Soup(); wood, iron = lin('#5a4230'), lin('#2a2c2a')      # double bench, back to back, on curved iron legs (photo 332); length along x
for o in (-1, 1):
    for k in range(4): seat.box((0, o * (.20 + .115 * k), .42 - .012 * k), (1, 0), (1.72, .10, .03), np.array(wood) * (1 + .1 * (k % 2)))
    for k in range(2): seat.box((0, o * .055 * (1 - k * .35), .62 + .13 * k), (1, 0), (1.72, .026, .11), np.array(wood) * (1.05 - .1 * k))
    for x in (-.68, .68):
        q = [np.array(v) for v in ((x, o * .67, -.08), (x, o * .56, .14), (x, o * .60, .28), (x, o * .54, .41), (x, o * .16, .41), (x, o * .09, .56), (x, o * .03, .84))]; [seat.rod(a - (b - a) / np.linalg.norm(b - a) * .012, b + (b - a) / np.linalg.norm(b - a) * .012, .022, iron, 4) for a, b in zip(q, q[1:])]; q = [np.array(v) for v in ((x, o * .16, .41), (x, o * .24, .22), (x, o * .11, -.08))]; [seat.rod(a - (b - a) / np.linalg.norm(b - a) * .012, b + (b - a) / np.linalg.norm(b - a) * .012, .020, iron, 4) for a, b in zip(q, q[1:])]
bin_ = Soup(); a = np.arange(14) * 2 * np.pi / 14; bin_.rod((0, 0, .04), (0, 0, .72), .155, np.array(iron) * .6, 10, .205)
for x in a: d = np.array([np.cos(x), np.sin(x), 0]); bin_.rod(d * .17 + [0, 0, .02], d * .225 + [0, 0, .76], .026, wood, 4)
bin_.rod((0, 0, .70), (0, 0, .77), .235, iron, 14, .235)
seats, bins = [], []; heading = float(np.arctan2(ALONG[1], ALONG[0])); rows = {}
for s, u in sorted(pits): rows.setdefault(min(rows, key=lambda k: abs(k - u)) if rows and min(abs(k - u) for k in rows) < 2.2 else u, []).append((s, u))
for n, q in enumerate(rows.values()):              # in the row, midway between two trees; every third gap a bench, beside every second bench a bin
    for i, ((s0, u0), (s1, u1)) in enumerate(zip(q, q[1:])):
        if (i + n) % 3 or not 4.2 < s1 - s0 < 16 or min(abs(s - (s0 + s1) / 2) for s, _ in MASTS) < 1.5: continue
        s, u = (s0 + s1) / 2, (u0 + u1) / 2
        if not Z['walk'].contains(box(s - 1.3, u - .8, s + 1.3, u + .8)): continue
        seats.append([*xy(s, u), min(float(H(s + a, u + o)) for a in (-.68, .68) for o in (-.6, .6)), heading + float(r.normal(0, .03))]); posts += [[*xy(s + o, u), .55, seats[-1][2] - 1, seats[-1][2] + 1.5] for o in (-.5, .5)]
        if len(seats) % 2: bins.append([*xy(s + 1.65, u), float(H(s + 1.65, u)), 0.]); posts.append([*bins[-1][:2], .25, bins[-1][2] - 1, bins[-1][2] + 1.5])
print('a bench at s u', [round(float(v), 1) for v in su(*seats[len(seats) // 2][:2])]); print('pits', len(pits), 'benches', len(seats), 'bins', len(bins))
FIG = {}; ISLANDS_ = [((1638.7, -129.1), -SIDE - ALONG), ((1586., -130.3), SIDE)]
def figure(name, s, u, z, look, k_=1., kind='standing_', place='figures_portal', coarse=0.):                   # look: direction in x, y it faces; a post keeps walkers off
    d = np.load(ROOT / f'parts/statues/cache/{kind}{name}.npz'); a = np.arctan2(look[1], look[0]); M = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); V = d['v'] * k_ @ M + pt(s, u, z)
    k = np.sort(np.unique(d['v'].round(3), axis=0, return_inverse=True)[1].reshape(-1)[d['f']], 1); _, i, n = np.unique(k, axis=0, return_inverse=True, return_counts=True); f = d['f'][n[i.ravel()] == 1]      # without faces that lie on each other back to back: no direction
    col = np.clip(d['col'] if 'col' in d else np.broadcast_to([.62, .58, .50], d['v'].shape), 0, 1)
    if coarse: q, i = np.unique(np.floor(V / coarse), axis=0, return_inverse=True); i = i.ravel(); n = np.bincount(i)[:, None]; mean_ = lambda a: np.stack([np.bincount(i, a[:, k]) for k in range(3)], 1) / n; V, col = mean_(V), mean_(col); f = i[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    FIG.setdefault(place, []).append((V[f], col[f])); print('figure', name, len(f))
figure('fruit', 1478 + 5.6, 91.95, 80.3, -SIDE); figure('sheaf', 1478 - 5.6, 91.95, 80.3, -SIDE); figure('sheaf', 1478 + 1.45, 94.3, 78.8 + 13.75, -SIDE, .85, place='figures_crest', coarse=.03); figure('fruit', 1478 - 1.45, 94.3, 78.8 + 13.75, -SIDE, .85, place='figures_crest', coarse=.03)      # on the pedestals beside the portal
for i, ((s, u), v) in enumerate(ISLANDS_): z = float(H(s, u)); block(N('stone'), s - .45, s + .45, u - .45, u + .45, z - .4, z + .45, C['pale']); figure(*(('nymph', s, u, z + .45, v, 1.35, '') if i else ('jug', s, u, z + .45, v)), place=f'figures_lake{i}'); posts.append([*xy(s, u), .6, z - 1, z + 3])      # the one on the small island sits (photo 101)
# ---- write
ROUGH = dict(water=.10, glass=.12, dark=.5, bronze=.5, panes=.25, tile=.3); PIC = dict(floor_water='water', front='front', hedge='hedge', floor_asphalt='asphalt', floor_paving='paving', floor_slabs='slabs', floor_terrace='terrace', ashlar='ashlar', floor_gravel='gravel', floor_grass='lawn', floor_bank='bank', floor_steps='concrete', stone='concrete', kerb='concrete', plaster='concrete', bank='bank', slats='ribs', panes='ribs', rooftile='ribs', net='fence')
OWN = {'water', 'front', 'hedge', 'flag', 'ashlar', 'terrace', 'lawn'}; tex = lambda k: HERE / 'tex' if k in OWN else TEX
def stones(name, w, h, nx, ny, joint, seed):       # slabs of pale limestone, each with its own tone, clouds and pores, thin dark joints
    from PIL import Image
    from scipy import ndimage as nd_
    r = np.random.default_rng(seed); cloud = sum(a * (lambda q: q / q.std())(nd_.gaussian_filter(r.normal(size=(h, w)), s, mode='wrap')) for s, a in ((40, .018), (12, .016), (3, .014), (.7, .016))); y, x = np.mgrid[:h, :w]; j, i = y * ny // h, x * nx // w
    v = 1 + r.normal(0, .022, (ny, nx))[j, i] + cloud; warm = r.normal(0, .022, (ny, nx))[j, i] + .010 * nd_.gaussian_filter(r.normal(size=(h, w)), 25, mode='wrap') * 60; stain = np.clip(nd_.gaussian_filter(r.normal(size=(h, w)), 9, mode='wrap') * 30 - 1.7, 0, 1) * .10
    gap = np.minimum(np.minimum(x % (w / nx), w / nx - x % (w / nx)), np.minimum(y % (h / ny), h / ny - y % (h / ny))) < joint; im = np.array([236, 227, 211]) * (v - stain)[..., None] * (1 + warm[..., None] * np.array([.35, -.15, -1.1])); im = np.where(gap[..., None], im * .52, im)
    (HERE / 'tex').mkdir(exist_ok=True); Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(HERE / f'tex/{name}_b.webp', quality=86)
stones('ashlar', 512, 1024, 4, 16, 1.0, 5); stones('terrace', 1024, 1024, 5, 5, 1.4, 6)      # 3.6 x 8 m; 4 x 4 m
(HERE / 'tex/lawn_b.webp').write_bytes((ROOT / 'parts/carmo/tex/grass_c.webp').read_bytes()); (HERE / 'tex/lawn_n.webp').write_bytes((ROOT / 'parts/carmo/tex/grass_n.webp').read_bytes())      # avenida's lawn: same picture, same 3 m, its lawn.js mows both
draw.front(HERE / 'tex'); draw.water(HERE / 'tex'); (HERE / 'tex/hedge_b.webp').write_bytes((ROOT / 'parts/trees_lamps/tex/hedge_c.webp').read_bytes())      # small-objects' leaves
def flag():                                        # the national flag, drawn at four times its size
    from PIL import Image, ImageDraw
    k = 4; w, h = 768 * k, 512 * k; im = Image.new('RGB', (w, h), (200, 30, 38)); d = ImageDraw.Draw(im); cx, cy = int(w * .4), h // 2; R = h // 4; d.rectangle([0, 0, cx, h], fill=(10, 95, 50)); Y = (247, 212, 38); t = R // 11
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=Y, width=t)
    for q in (.35, .75): d.ellipse([cx - R * q, cy - R, cx + R * q, cy + R], outline=Y, width=t)
    for q in (-.5, 0, .5): b = R * (1 - q * q) ** .5; d.line([cx - b, cy + q * R, cx + b, cy + q * R], fill=Y, width=t)
    d.line([cx - R * .75, cy + R * .66, cx + R * .75, cy - R * .66], fill=Y, width=t * 2)
    def shield(q, c): x, y = R * .62 * q, R * .72 * q; d.rectangle([cx - x, cy - y, cx + x, cy + y * .25], fill=c); d.pieslice([cx - x, cy - y * .5, cx + x, cy + y], 0, 180, fill=c)
    shield(1.12, (255, 255, 255)); shield(1.02, (200, 30, 38)); shield(.66, (255, 255, 255)); s = R * .085
    for x, y in ((0, 0), (-.24, 0), (.24, 0), (0, -.27), (0, .27)): d.rounded_rectangle([cx + x * R - s, cy + y * R - s * 1.2, cx + x * R + s, cy + y * R + s * 1.2], s * .6, fill=(20, 50, 130))
    for x, y in ((-.51, -.62), (0, -.64), (.51, -.62), (-.51, -.12), (.51, -.12), (-.36, .42), (.36, .42)): d.rectangle([cx + x * R - s * .7, cy + y * R - s * .8, cx + x * R + s * .7, cy + y * R + s * .8], fill=Y)
    (HERE / 'tex').mkdir(exist_ok=True); im.resize((768, 512), Image.LANCZOS).save(HERE / 'tex/flag_b.webp', quality=88)
SMOOTH = {'carved'}
ONE = dict(yellow='plain', white='plain', bronze='plain', post='plain', roof='plain', plaster='stone', rooftile='slats', panes='slats')      # fewer draws: same picture, colours in the corners
def write(parts, f):
    G = Glb(); m = {}
    for k, M in parts.items():
        if M.n: m.setdefault(ONE.get(k, k), Soup()).add(*M.get())
    parts = m; print(f, {k: M.n for k, M in parts.items()})
    for k, M in parts.items():
        if not M.n: continue
        T, c, uv = M.get(); glb.TEX = tex(PIC.get(k)); mat = G.material('parque_' + k, ROUGH.get(k.replace('floor_', ''), .9), PIC.get(k), mask=k == 'net'); at_s = np.asarray(su(*T.mean(1)[:, :2].T)[0]); piece = np.digitize(at_s, [1330, 1450, 1580, 1690]) if f == 'part.glb' and k in ('kerb', 'hedge', 'litter', 'ashlar') else np.zeros(len(T), int)
        for i in np.unique(piece): t_ = piece == i; G.mesh(k if not i else f'{k}_{i}', T[t_], c[t_], mat, uv[t_] if k in PIC else None, smooth=k in SMOOTH)
        glb.TEX = TEX
        if k == 'floor_water': G.J['materials'][G.mats['parque_floor_water']]['extensions'] = {'KHR_materials_specular': {'specularFactor': .7}}; G.J['extensionsUsed'].append('KHR_materials_specular')      # the page mirrors only the sky, no trees: milky without this
    if f == 'floor.glb': T, c, uv = mast.get(); G.mesh('masts', T, c, G.material('parque_light_mast', .6), at=masts); T, c, uv = cloth.get(); flag(); glb.TEX = HERE / 'tex'; G.mesh('flag', T, c, G.material('parque_flag', .85, 'flag', double=True), uv, smooth=True); glb.TEX = TEX
    if f == 'part.glb': T, c, uv = mast_near.get(); G.mesh('lamps', T, c, G.material('parque_lamp', .55), at=masts); T, c, uv = seat.get(); G.material('parque_seat', .8); part_ = np.digitize([float(su(*q[:2])[0]) for q in seats], [1330, 1450, 1580]); [G.mesh(f'benches_{i}', T, c, G.mats['parque_seat'], at=[q for q, k in zip(seats, part_) if k == i]) for i in np.unique(part_)]; T, c, uv = bin_.get(); G.mesh('bins', T, c, G.mats['parque_seat'], at=bins)
    if f == 'part.glb':      # ten times as large, shown at a tenth: glb.py joins corners within 1 cm, too coarse for folds and faces
        for k, l in FIG.items(): o = l[0][0][0, 0]; G.mesh(k, (np.concatenate([t for t, _ in l]) - o) * 10, np.concatenate([c for _, c in l]), G.material('parque_figure', .8) if 'parque_figure' not in G.mats else G.mats['parque_figure'], smooth=True, at=[[*o, 0, .1]])
    G.save(HERE / f)
from PIL import Image
GAIN = 1.35                                        # the lawn's picture is darker than the city's lawns: near.js, the same number
mean = lambda k: (GAIN if k == 'floor_grass' else 1) * (np.asarray(Image.open(tex(PIC[k]) / f'{PIC[k]}_b.webp').convert('RGB'), float).reshape(-1, 3) / 255).mean(0) ** 2.2 if k in PIC else np.ones(3)
solid = [k for k in floor if not k.startswith('floor_')]; light = {k: M for k, M in floor.items() if k.startswith('floor_')}; one = light['light_solid'] = Soup()      # from afar one mesh, the pictures' mean colour in the corners, no undersides, no faces under 0.35 m2 (ends of slabs, scrolls): 1 draw instead of 6; the textured pieces come with part.glb and near.js hides this one
for k in solid:
    T, c, uv = floor[k].get(); n_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(n_, axis=1); up = (n_[:, 2] > -.9 * A) & ((A > .7) | k.startswith('light_')); one.add(T[up], np.clip(c * mean(k), 0, 1)[up])
    if not k.startswith('light_'): N(k).add(T, c, uv)
write(light, 'floor.glb'); write(near, 'part.glb')
r2 = lambda q: [round(float(v), 2) for v in q]; (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=[r2(w) for w in walls], posts=[r2(p) for p in posts]))); (HERE / 'data/trees.json').write_text(json.dumps({k: v for k, v in trees.items() if v})); print('walls', len(walls), 'posts', len(posts))
# far: everything of floor.glb in one mesh, the pictures' mean colour in the corners; ground coarser
far = {}; FS = lambda k: far.setdefault(k, Soup()); ground(*land.net(1.2, 8, 32), FS); one = Soup()
for k, M in [*far.items(), *[(k, M) for k, M in floor.items() if not k.startswith('floor_') and k not in ('dark', 'stone', 'bank')], ('stone', floor['stone'])]: T, c, _ = M.get(); n_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = n_[:, 2] > -.9 * np.linalg.norm(n_, axis=1); one.add(T[up], np.broadcast_to([.075, .12, .14], c[up].shape) if k == 'floor_water' else np.clip(c[up] * mean(k), 0, 1))      # the shared still water, as near.js draws it
top = one.n
for s, u in MASTS: q = pt(s, u, float(H(s, u))); one.rod(q, q + [0, 0, 11], .13, C['post'], 3)
d = [f0 + SIDE * (.25 + W_ * k) for k in (0, .4, 1)]; hi, lo = POLE - .4, POLE - .4 - H_
for i, c in ((0, lin('#1f6b3a')), (1, lin('#b3242c'))): q = [d[i] + [0, 0, lo], d[i + 1] + [0, 0, lo], d[i + 1] + [0, 0, hi], d[i] + [0, 0, hi]]; one.quad(*q, c); one.quad(*q[::-1], c)
t = (1 + 5**.5) / 2; v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]) / np.hypot(1, t); f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
v = v * r.uniform(.8, 1.1, (12, 1)); crown = Soup(); T = v[np.array(f)] * [.40, .40, .40] + [0, 0, .58]; crown.add(T, np.array(lin('#46562c')) * (.55 + .75 * np.clip(T[..., 2:] - .25, 0, 1)))
G = Glb(); T, c, _ = one.get(); G.mesh('park', T, c, G.material('parque_far', .95)); T, c, _ = crown.get(); G.mesh('trees', T, c, G.material('parque_far_leaf', .95), smooth=True, at=[[x, y, z, np.radians(w), h] for l in trees.values() for x, y, z, w, _, h in l]); G.save(HERE / 'far.glb')
for f, q in (('floor', light), ('near', near), ('far', dict(one=one)), ('poles', dict(one=one))): np.savez_compressed(HERE / f'cache/{f}.npz', T=np.concatenate([M.get()[0] for k, M in q.items() if M.n]).astype('f4'), C=np.concatenate([M.get()[1] * (mean(k) if f != 'far' else 1) for k, M in q.items() if M.n]).astype('f4'), top=top, light=np.concatenate([np.full(M.n, k.startswith('light_') or k == 'floor_steps') for k, M in q.items() if M.n]), at=np.array(masts))      # for look.py
