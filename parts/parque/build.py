# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds the park's main structure in plain code (step 2):      parts/parque/run.sh build.py
floor.glb   always there, also from 400 m: ground, water, houses, pavilion, greenhouses, pillars, flag, lamps, hedges in simple form ('light_' goes when part.glb stands)
part.glb    near: stairs, full hedges, the pavilion's fronts, balustrade, memorial
far.glb     the whole park in one mesh with colours only, and its trees, for far.js
data/walk.json   walls and posts; data/trees.json   trees for near.js
Shapes and pictures of the riverside kit (parts/alcantara/kit.py, glb.py, tex/) are used as they are."""
import json, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.ops import polygonize
import land; from land import F, H, HERE, OUT, P, ROOT, STAIRS, T_Z, TERRACE, there, xy, su
sys.path.append(str(ROOT / 'parts/alcantara')); import glb, kit; from glb import Glb, TEX, noise; from kit import Soup, lin
PILLAR = 21.                                       # metres of stone, +- 2.5 (STUDY.md): the one value to change
WREATH, SPIKE, POLE = 1.3, 1.6, 33.                # radius of the bronze ring, spike above it, flagpole
PILLARS = [(1751., u) for u in (-35.6, -32.9, 20.25, 22.95)]; FLAG = (1785., -6.)
MASTS = [(s, u) for s in (1211, 1263, 1308, 1366, 1411, 1470, 1515, 1574, 1619, 1678) for u in (-34.3, 26.9)]      # STUDY.md; at the cross walks 7 m beside their middle
ALONG, SIDE = (np.array([*np.subtract(xy(*a), xy(0, 0)), 0.]) for a in ((1, 0), (0, 1)))                     # along the avenue, to the right (east)
floor, near, walls, posts = {}, {}, [], []; S = lambda k: floor.setdefault(k, Soup()); N = lambda k: near.setdefault(k, Soup())
C = {k: lin(v) for k, v in dict(white='#e4e0d4', plaster='#dcc58c', tiles='#b5573b', blue='#4d6c9e', louvre='#33473c', stone='#cfc8b6', pale='#d8d0be', green='#5c7a34', bush='#2f4220', dark='#23282b', bronze='#5c5138', post='#c9c8c0', iron='#2c3a33').items()}
def pt(s, u, z): return np.array([*xy(s, u), z], float)
def turned(T): n = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); return np.where((n < 0)[:, None, None], T[:, ::-1], T)      # all faces up
def world(T): return np.concatenate([np.stack(xy(T[..., 0], T[..., 1]), -1), T[..., 2:]], -1)
def block(M, s0, s1, u0, u1, z0, z1, c): M.box(pt((s0 + s1) / 2, (u0 + u1) / 2, z0), ALONG, (s1 - s0, u1 - u0, z1 - z0), c)
def ring(g, z0, z1, out=True):                     # nobody walks through the edge of the area g (in s, u); free side outside, or inside
    for p in shapely.get_parts(there(g)):
        for i, r in enumerate((p.exterior, *p.interiors)): q = np.array(shapely.geometry.polygon.orient(Polygon(r.simplify(.15)), -1 if out == (i == 0) else 1).exterior.coords)[:, :2]; walls.extend([*a, *b, z0, z1] for a, b in zip(q, q[1:]))
def bar(line, z0, z1): walls.extend(v for a, b in zip(line, line[1:]) for v in ([*a, *b, z0, z1], [*b, *a, z0, z1]))
def sheet(g, step, z):                             # triangles over the area g (s, u) with heights z(s, u), faces up
    s0, u0, s1, u1 = g.bounds; cells = [LineString([(s, u0 - 1), (s, u1 + 1)]) for s in np.arange(np.ceil(s0 / step) * step, s1, step)] + [LineString([(s0 - 1, u), (s1 + 1, u)]) for u in np.arange(np.ceil(u0 / step) * step, u1, step)]
    f = [q for q in polygonize(shapely.union_all([g.boundary, *cells], grid_size=.01)) if q.area > .01 and g.contains(q.representative_point())]; T = np.array([np.array(t.exterior.coords)[:3] for q in f for t in shapely.get_parts(shapely.constrained_delaunay_triangles(q))]); T = np.dstack([T, z(T[..., 0], T[..., 1])]); return T
# ---- ground
LOOK = dict(building=('grass', 7.3, '#8d8468'), bridge=('slabs', 4, '#c9c2b2'), terrace=('slabs', 4, '#dccfc0'), basin=('water', 0, '#4d5a50'), lake=('water', 0, '#3d4a3a'), pond=('water', 0, '#44524a'), fountain=('water', 0, '#4d5a50'), asphalt=('asphalt', 4, '#d4d4d4'), walk=('paving', 7.2, '#ffffff'), yard=('paving', 7.2, '#e9e4da'), stone=('paving', 7.2, '#d9d2c4'), gravel=('gravel', 2.4, '#b3a58c'), tennis=('gravel', 2.4, '#a9623f'), sand=('gravel', 2.4, '#d8c9a6'), lawn=('grass', 7.3, '#f2f4dc'), rock=('bank', 4.2, '#8f8778'), rough=('grass', 7.3, '#cdd3a8'), steps=('steps', 4, '#c9c2b2'))
def shade(T, c, seed, k=.10): p = T.reshape(-1, 3)[:, :2]; return np.clip(np.array(lin(c)) * (1 + k * noise(p, 38., seed) + k * .7 * noise(p, 9., seed + 1))[:, None], 0, 1).reshape(T.shape)
def ground(R, up, S):
    for i, (k, T) in enumerate(R.items()): f, tile, c = LOOK[k]; T = turned(world(T)); S('floor_' + f).add(T, shade(T, c, i, .16 if f == 'grass' else .08), T[..., :2] @ np.stack([ALONG[:2], SIDE[:2]], 1) / tile if tile else None)
    for (hi, lo), q in up: q = world(q); l = np.linalg.norm(q[1, :2] - q[0, :2]); S('bank' if lo in ('lake', 'pond') else 'stone').quad(*q, C['pale' if hi == 'terrace' or lo in ('basin', 'fountain') else 'stone'], [(0, q[0, 2] / 4), (l / 4, q[1, 2] / 4), (l / 4, q[2, 2] / 4), (0, q[3, 2] / 4)])
R, up = land.net(); ground(R, up, S); Z = land.zones(); print('ground', sum(map(len, R.values())))
for k, z in (('lake', land.LAKE), ('pond', land.POND), ('fountain', land.FOUNTAIN), ('basin', T_Z)): ring(Z[k], z - 1.5, z + 1.9)
for (hi, lo), q in up:                             # a fall one would not climb, seen from both sides; the terrace has a balustrade
    if (q[2:, 2] - q[1::-1, 2]).max() > .5 and lo not in ('lake', 'pond', 'fountain', 'basin'): q = world(q); bar(q[:2, :2].tolist(), float(q[:2, 2].min()) - .5, float(q[2:, 2].max()) + 1.1)
ring(Z['rock'].buffer(-.2), 40., 100.)
# an apron of earth under the edge, half a metre out and 35 cm down: closes the hairlines and slits against the simple city's coarse triangles
q = np.array([land.LINE.interpolate(d).coords[0] for d in sorted({*land.BD, *[land.LINE.project(Point(p)) for p in P['outline']]})]); q = np.r_[q, q[:1]]; ez = land.edge_z(*su(*q.T)); ccw = 1 if Polygon(q).exterior.is_ccw else -1
for a, b, za, zb in zip(q, q[1:], ez, ez[1:]):
    l = np.hypot(*(b - a))
    if l > .02: o = np.array([b[1] - a[1], a[0] - b[0]]) / l * ccw * .5; T = turned(np.array([[[*a, za - .01], [*b, zb - .01], [*(b + o), zb - .36]], [[*a, za - .01], [*(b + o), zb - .36], [*(a + o), za - .36]]])); N('apron').add(T, lin('#7d7355'))
# ---- hedges
def hedges(M, step, rough, base=.0):
    r = np.random.default_rng(3)
    for i, (t, g) in F['hedge'].items():
        h = 1. if t.get('height') == '1' else .7 if 'height' in t else .9; w = .45 if h == 1. else .4; p = g.buffer(w, cap_style='flat', join_style='mitre').intersection(OUT)
        for q in shapely.get_parts(p):
            c = np.array(shapely.geometry.polygon.orient(q.segmentize(step)).exterior.coords)[:-1]; z = H(*c.T); j = r.normal(0, rough, (2, len(c), 2)); e = r.normal(0, rough, len(c)); lo, hi = np.c_[c + j[0] * .6, z - .15 - base], np.c_[c + j[1], z + h + e]
            for a in range(len(c)): b = (a + 1) % len(c); tone = 1 + .25 * r.normal() * (rough > 0); M.add(turn_out(world(np.array([[lo[a], lo[b], hi[b]], [lo[a], hi[b], hi[a]]]))), np.array(C['bush'])[None] * np.array([.62, 1.])[:, None] * tone)
            up_ = {tuple(k): v for k, v in zip(c.round(3), hi)}; T = [[up_[tuple(np.round(v, 3))] for v in np.array(k.exterior.coords)[:3]] for k in shapely.get_parts(shapely.constrained_delaunay_triangles(q.segmentize(step)))]; T = turned(world(np.array(T))); M.add(T, np.clip(np.array(C['green']) * (1 + .22 * r.normal(size=(len(T), 1)) * (rough > 0)), 0, 1))
            if rough > 0: ring(q, float(z.min()) - .5, float(z.max()) + h)
def turn_out(T): return T[:, ::-1]                 # (s, u) is mirrored: an anticlockwise ring there runs clockwise in x, y
hedges(S('light_hedge'), 14., 0.); hedges(N('hedge'), 1.2, .035)
# ---- terrace: balustrade along the front and both sides, basin, memorial
def balustrade(a, b, z):
    L = np.hypot(b[0] - a[0], b[1] - a[1]); d = (np.array(b) - a) / L; e = ALONG * d[0] + SIDE * d[1]; m = pt((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z); S('stone').box(m + [0, 0, .82], e, (L, .42, .2), C['pale']); S('stone').box(m, e, (L, .40, .14), C['pale'])
    k = max(1, round(L / 4.6)); [N('stone').box(pt(*(np.array(a) + d * L * i / k), z), e, (.42, .42, .84), C['pale']) for i in range(k + 1)]
    for i in np.arange(.75, L - .5, 1.15):
        for o in (-.13, .13): q = pt(*(np.array(a) + d * (i + o)), z); N('stone').rod(q + [0, 0, .12], q + [0, 0, .84], .085, C['pale'], 6)
balustrade((1734.45, -35.), (1734.45, 22.4), T_Z)
for u in (-35., 22.4): balustrade((1734.45, u), (1749.2, u), T_Z)
r = np.random.default_rng(25); core = there(F['memorial']['w663934565'][1])
for i in range(17):                                # broken blocks heaped up to 3 m
    t = r.uniform(0, 1); s, u = 1745.5 + r.normal(0, 2.), -6 + r.normal(0, 2.7); size = r.uniform((1.4, .9, .9), (3.4, 1.9, 2.3)) * (1.25 if i < 4 else 1); M = Soup(); M.box((0, 0, 0), (1, 0), size, C['stone']); T = np.concatenate(M.T); q, inv = np.unique(T.reshape(-1, 3).round(3), axis=0, return_inverse=True); q = q * r.uniform(.72, 1.12, q.shape); T = q[inv.ravel()].reshape(-1, 3, 3)
    a, b = r.uniform(0, 6.28), r.normal(0, .3); T = T @ np.array([[np.cos(b), 0, -np.sin(b)], [0, 1, 0], [np.sin(b), 0, np.cos(b)]]) @ np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); T += pt(np.clip(s, 1742, 1748), np.clip(u, -14, 2), T_Z - .2 + (.9 if i % 3 == 0 else 0)); S('stone').add(T, np.array(C['stone']) * r.uniform(.8, 1.05), T[..., [0, 2]] / 4)
# ---- pillars, wreaths, flag, lamps
def torus(M, c, R_, r_, e, col, n=16, m=5):        # ring standing upright, e: direction in its plane
    a = np.arange(n) * 2 * np.pi / n; b = np.arange(m) * 2 * np.pi / m; o = np.cross(e, [0, 0, 1.]); q = np.array([[c + (R_ + r_ * np.cos(y)) * (np.cos(x) * e + np.sin(x) * np.array([0, 0, 1.])) + r_ * np.sin(y) * o for y in b] for x in a])
    for i in range(n):
        for j in range(m): M.quad(q[i, j], q[i, (j + 1) % m], q[(i + 1) % n, (j + 1) % m], q[(i + 1) % n, j], col)
for s, u in PILLARS:
    z = T_Z - .2; n = round(PILLAR / 1.5)
    for i in range(n):                             # courses of stone with a visible joint, a little slimmer upwards
        k = 1 - .10 * i / n; a, b = z + PILLAR * i / n, z + PILLAR * (i + 1) / n; block(S('stone'), s - 1.35 * k, s + 1.35 * k, u - .65 * k, u + .65 * k, a, b - .035, np.array(C['pale']) * (1 - .06 * (i % 3))); block(S('stone'), s - 1.31 * k, s + 1.31 * k, u - .61 * k, u + .61 * k, b - .036, b, np.array(C['pale']) * .55)
    top = z + PILLAR
    for h in (top - 2.2, top - 1.6, top - 1.0):
        for o in (-.3, .3):
            for e in (-1, 1): block(N('dark'), s + e * 1.235 - .01, s + e * 1.235 + .01, u + o - .1, u + o + .1, h, h + .2, C['dark'])
    c = pt(s, u, top + WREATH + .25); torus(S('bronze'), c, WREATH, .17, ALONG, C['bronze']); S('bronze').rod(pt(s, u, top), pt(s, u, top + .4), .14, C['bronze'], 6); S('bronze').rod(c + [0, 0, WREATH], c + [0, 0, WREATH + SPIKE], .06, C['bronze'], 4, .015)
    ring(box(s - 1.4, u - .75, s + 1.4, u + .75), z - 1, z + 4)
z = float(H(*FLAG)); f0 = pt(*FLAG, z); S('post').rod(f0 - [0, 0, .3], f0 + [0, 0, POLE], .30, C['white'], 10, .12); S('bronze').rod(f0 + [0, 0, POLE], f0 + [0, 0, POLE + .4], .2, C['bronze'], 6, .05); posts.append([*f0[:2], .4, z - 1, z + 4])
cloth = Soup(); n, m, W_, H_ = 24, 12, 15., 10.; e = SIDE; g = lambda i, j: f0 + e * (.25 + W_ * i / n) + [0, 0, POLE - .4 - H_ * j / m]
for i in range(n):
    for j in range(m): cloth.quad(g(i, j + 1), g(i + 1, j + 1), g(i + 1, j), g(i, j), (1, 1, 1), [(i / n, (j + 1) / m), ((i + 1) / n, (j + 1) / m), ((i + 1) / n, j / m), (i / n, j / m)])
mast = Soup(); mast.box((0, 0, -.3), (1, 0), (.24, .24, 9.9), C['post']); mast.box((0, 0, 9.35), (1, 0), (.16, 1.25, .1), C['post']); mast.box((0, 0, 10.75), (1, 0), (.16, 1.25, .08), C['post'])
for o in (-.46, 0, .46): mast.rod((0, o, 9.3), (0, o, 11.), .17, C['bronze'], 7)
masts = [[*xy(s, u), float(H(s, u)), float(np.arctan2(ALONG[1], ALONG[0]))] for s, u in MASTS]; posts += [[x, y, .2, z - 1, z + 4] for x, y, z, _ in masts]
# ---- retaining walls and fences of the map
for i, (t, g) in F['retaining_wall'].items():
    if g.distance(TERRACE) < 2 or not OUT.contains(g.buffer(.2)): continue
    p = kit.cut(g.simplify(.15), 6.); f, d, nn, _ = kit.frames(p); a = np.array([H(*(f + nn * o).T) for o in (-2, -1, 0, 1, 2)]); hi, lo = a.max(0) + .12, a.min(0) - .5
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
for i, (t, g) in F['house'].items():
    if i in ('w33527519', *land.GLASS.values(), *land.NOT) or not OUT.contains(g.buffer(-.5)): continue
    lo, mid = foot(g); top = tall(g) or lo + 3.5; top = max(min(top, lo + 7.5) if g.area < 160 else top, mid + 2.9)      # a small house under a tree: the laser saw the tree
    if t['building'] == 'roof': T = sheet(g, 50, lambda s, u: np.full(np.shape(s), mid + 3.4)); S('roof').add(turned(world(T)), C['pale']); S('roof').add(turned(world(T - [0, 0, .25]))[:, ::-1], C['pale']); [S('post').rod(pt(*c, mid - .3), pt(*c, mid + 3.3), .08, C['post'], 5) for c in g.buffer(-.4).exterior.coords[:-1]]; continue
    kit.house(S('plaster'), N('glass'), S('roof'), N('door'), list(there(g.simplify(.3)).exterior.coords), lo, top, WALL[sum(map(ord, i)) % 5], '#aaa69c', 'Clube' in str(t)); ring(g, lo - 1, top)
    print('house', i, t.get('name', ''), 'floor', round(lo, 1), 'top', round(top, 1))
# ---- greenhouses: roofs as the laser has them (40th percentile round about: without the trees that hang over), sides down to the ground
from scipy import ndimage as nd
SMOOTH = nd.gaussian_filter(nd.percentile_filter(np.maximum(Lz['t'], Lz['g'] + 2.5).astype(float), 40, 9), 3.5); roofz = lambda s, u: nd.map_coordinates(SMOOTH, np.stack([np.ravel(s) - land.S0, np.ravel(u) - land.U0]), order=1).reshape(np.shape(s))
def SIGN(Q, g):                                    # does this side look out of g?
    a, b = np.array(Q[0][:2]), np.array(Q[1][:2]); n = np.array([b[1] - a[1], a[0] - b[0]]); m = (a + b) / 2 + n / (np.linalg.norm(n) + 1e-9) * .05; return not g.contains(Point(*map(float, su(*m))))
for k, i in land.GLASS.items():
    g = F['house'][i][1].simplify(.4).buffer(0); A = sheet(g.segmentize(8.), 8., roofz); T = turned(world(A)); c = lin('#8b8375' if k == 'roof' else '#a9bab4'); m = 'slats' if k == 'roof' else 'panes'; S(m).add(T, c, T[..., :2] @ np.stack([ALONG[:2], SIDE[:2]], 1) / 1.12)
    B_ = {}                                        # the roof's own edges carry the sides: no gap under the eaves
    for q in A.round(2):
        for a, b in zip(q, np.roll(q, -1, 0)): B_.setdefault(frozenset((tuple(a[:2]), tuple(b[:2]))), []).append((a, b))
    for l in B_.values():
        if len(l) > 1: continue
        a, b = l[0]; d = np.linalg.norm(b - a) / 1.12; p_, q_ = (pt(*v[:2], 0) for v in (a, b)); lo = [min(float(H(*v[:2])) - 1.2, v[2] - .3) for v in (a, b)]; Q = [[*p_[:2], lo[0]], [*q_[:2], lo[1]], [*q_[:2], b[2]], [*p_[:2], a[2]]]; S(m).quad(*(Q if SIGN(Q, g) else [Q[1], Q[0], Q[3], Q[2]]), np.array(c) * .8, [(0, 0), (d, 0), (d, 3), (0, 3)])
ring(land.ESTUFA, 60., 100.)
# ---- Pavilhao Carlos Lopes: masses from the laser, fronts by photos 30 and 75
def pavilion(S, N):
    b = 78.8; w, y, W = S('plaster'), C['plaster'], C['white']; B = lambda M, *q, c=W: block(M, *q[:4], b + q[4], b + q[5], c)
    def hip(s0, s1, u0, u1, z0, z1, ds, du):       # tiled roof with a flat or sharp top
        a = [pt(s, u, b + z0) for s, u in ((s0, u0), (s1, u0), (s1, u1), (s0, u1))][::-1]; t = [pt(s, u, b + z1) for s, u in ((s0 + ds, u0 + du), (s1 - ds, u0 + du), (s1 - ds, u1 - du), (s0 + ds, u1 - du))][::-1]
        for i in range(4): j = (i + 1) % 4; l = np.linalg.norm(a[j] - a[i]); S('rooftile').quad(a[i], a[j], t[j], t[i], C['tiles'], [(0, 0), (l / 1.12, 0), (l / 1.12, 5), (0, 5)])
        S('rooftile').quad(*t, C['tiles'], [(0, 0), (1, 0), (1, 1), (0, 1)])
    body = [(1438, 1452, 95, 107), (1504, 1518, 95, 107), (1438, 1452, 133, 145), (1504, 1518, 133, 145)]
    for s0, s1, u0, u1 in body: B(w, s0, s1, u0, u1, -.6, 10.6, c=y); B(S('stone'), s0 - .12, s1 + .12, u0 - .12, u1 + .12, -.6, 1.5); B(S('stone'), s0 - .45, s1 + .45, u0 - .45, u1 + .45, 10.2, 10.9); B(S('stone'), s0 - .1, s1 + .1, u0 - .1, u1 + .1, 10.9, 11.8); hip(s0 + .4, s1 - .4, u0 + .4, u1 - .4, 11.7, 15.4, 3., 3.)
    for s0, s1 in ((1452, 1466.6), (1489.4, 1504)): B(w, s0, s1, 104, 144.5, -.6, 11.2, c=y); B(S('stone'), s0, s1, 103.7, 144.8, 10.9, 11.5); hip(s0 - 6, s1 + 6, 103.7, 144.8, 11.5, 13.8, 7, 8); B(w, s0, s1, 97.4, 104, -.6, 6.7, c=y); hip(s0, s1, 95.2, 104.2, 7.2, 9., 0., 4.4); B(S('stone'), s0, s1, 95.1, 97.6, 6.5, 7.2); B(S('stone'), s0, s1, 95.2, 97.4, -.6, 1.1)
    for u0, u1 in ((107, 133),): B(w, 1440, 1452, u0, u1, -.6, 11.4, c=y); B(w, 1504, 1516, u0, u1, -.6, 11.4, c=y); hip(1440, 1452, u0, u1, 11.4, 13, 5.9, 1); hip(1504, 1516, u0, u1, 11.4, 13, 5.9, 1)
    B(w, 1466.6, 1489.4, 95, 145, -.6, 15.2, c=y); B(S('stone'), 1466.2, 1489.8, 95.3, 145.4, 14.9, 15.6)          # cross hall
    r0, r1, zr, zt = 1466.4, 1489.6, b + 15.6, b + 22.; m = (r0 + r1) / 2
    for a, q in ((r0, m), (m, r1)): z = (zr, zt) if a == r0 else (zt, zr); Q = [pt(a, 96, z[0]), pt(q, 96, z[1]), pt(q, 145, z[1]), pt(a, 145, z[0])]; S('rooftile').add(turned(np.array([[Q[0], Q[1], Q[2]], [Q[0], Q[2], Q[3]]])), C['tiles'], [[(0, 0), (0, 5), (40, 5)], [(0, 0), (40, 5), (40, 0)]])
    T = np.array([pt(r0, 144.9, zr), pt(r1, 144.9, zr), pt(m, 144.9, zt)]); w.add([T], y); w.add([T[::-1]], y)
    gable = [(-9.4, 15.2), (-9.4, 16.2), (-7.4, 17.), (-6.6, 18.8), (-4.6, 20.6), (-2.4, 21.6), (-1.9, 23.2), (0, 24.), (1.9, 23.2), (2.4, 21.6), (4.6, 20.6), (6.6, 18.8), (7.4, 17.), (9.4, 16.2), (9.4, 15.2)]          # the curved west gable
    for lift, u, c in ((0., 94.6, W), (-.9, 94.3, y)):
        g = Polygon([(s * (1 + lift * .05), z + lift * (z > 15.3)) for s, z in gable]).buffer(0)
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)): q = np.array(t.exterior.coords)[:3]; T = np.array([pt(m + s, u, b + z) for s, z in q]); n = np.cross(T[1] - T[0], T[2] - T[0]); S('plaster').add([T if n @ SIDE < 0 else T[::-1]], c); S('plaster').add([(T if n @ SIDE > 0 else T[::-1]) + SIDE * (96. - u)], c)
        e = np.array(shapely.geometry.polygon.orient(g).exterior.coords)
        for p, q in zip(e, e[1:]): A, D = (pt(m + v[0], u, b + v[1]) for v in (p, q)); S('plaster').quad(A, D, D + SIDE * (96. - u), A + SIDE * (96. - u), W); S('plaster').quad(A + SIDE * (96. - u), D + SIDE * (96. - u), D, A, W)
    B(S('stone'), m - .5, m + .5, 94.5, 95.6, 24, 26.2); M = N('stone'); D = N('dark')
    for o in (-8.6, 8.6): B(M, m + o - .9, m + o + .9, 94.2, 95.4, -.6, 15.2)                                   # giant pilasters
    B(M, m - 9.6, m + 9.6, 94.1, 95.4, 14.6, 15.4); B(M, m - 3.4, m + 3.4, 94.4, 95.2, -.6, 7.4); B(D, m - 2., m + 2., 94.3, 94.45, 1.1, 5.9, c=C['dark']); B(M, m - 4.4, m + 4.4, 93.1, 95., 7.3, 7.7); B(M, m - 4.4, m + 4.4, 93.1, 93.4, 8.5, 8.75); B(D, m - 1.5, m + 1.5, 94.5, 94.9, 8., 13.2, c=C['dark'])
    for o in np.arange(-4.2, 4.3, .7): B(M, m + o - .09, m + o + .09, 93.15, 93.35, 7.7, 8.5)
    B(M, m - 2., m + 2., 94.35, 94.9, 15.8, 19.2)                                                             # coat of arms, rough
    for i in range(7): B(M, m - 4.6, m + 4.6, 92.2 - .36 * i, 94.6, -.6, 1.1 - .157 * i)
    for o in (-5.6, 5.6): B(M, m + o - .75, m + o + .75, 91.2, 92.7, -.4, 1.5)                                    # pedestals of the two stone women (statues)
    def panel(s, u, a, h0, h1, wide, face):                                                                     # picture of tiles, louvres above, on a front that looks to -u, +u, -s or +s
        for k, (d, c, x, z0, z1) in enumerate(((.05, 'white', wide, h0, h1), (.09, 'blue', wide - .5, h0 + .25, h1 - .25), (.06, 'louvre', wide, 8.7, 9.7))):
            if h1 < h0 and k < 2: continue
            q = dict(w=(s - x / 2, s + x / 2, u - d, u), e=(s - x / 2, s + x / 2, u, u + d), s=(s - d, s, u - x / 2, u + x / 2), n=(s, s + d, u - x / 2, u + x / 2))[face]; B(N('tile' if c == 'blue' else 'stone' if c == 'white' else 'dark'), *q, z0, z1, c=C[c])
    for s0, s1, u0, u1 in body:
        for face, k in ((('w', 'e')[u0 > 100], 0), (('s', 'n')[s0 > 1480], 1)):
            L = (s1 - s0, u1 - u0)[k]
            for o in np.linspace(.6, L - .6, 4):                                                                # pilasters
                q = (s0 + o - .45, s0 + o + .45, *((u0 - .22, u0) if face == 'w' else (u1, u1 + .22))) if not k else (*((s0 - .22, s0) if face == 's' else (s1, s1 + .22)), u0 + o - .45, u0 + o + .45); B(M, *q, 1.5, 10.2)
            panel(*(((s0 + s1) / 2, u0 if face == 'w' else u1) if not k else (s0 if face == 's' else s1, (u0 + u1) / 2)), 0, 2.6, 7.9, 3.3, face)
            c = ((s0 + s1) / 2, (u0 + u1) / 2); q = (c[0] - 3, c[0] + 3, *((u0 - .1, u0 + .5) if face == 'w' else (u1 - .5, u1 + .1))) if not k else (*((s0 - .1, s0 + .5) if face == 's' else (s1 - .5, s1 + .1)), c[1] - 3, c[1] + 3); B(M, *q, 11.8, 13.6); h = (q[0] + 1.4, q[1] - 1.4, q[2], q[3]) if not k else (q[0], q[1], q[2] + 1.4, q[3] - 1.4); B(M, *h, 13.6, 14.8)
    for s0, s1 in ((1452, 1466.6), (1489.4, 1504)):                                                             # low colonnades with glass behind
        B(N('glass'), s0 + .3, s1 - .3, 97.3, 97.41, 1.2, 6.3, c=C['dark'])
        for o in np.linspace(.9, s1 - s0 - .9, 7): q = pt(s0 + o, 95.8, b + 1.1); M.rod(q, q + [0, 0, 5.4], .33, W, 9, .28)
        for i in range(6): B(M, (s0 + s1) / 2 - 3, (s0 + s1) / 2 + 3, 95.2 - .36 * (i + 1), 95.3, -.6, 1.1 - .18 * i)
    for s in np.arange(1456, 1503, 6.5):                                                                         # back front
        if not 1465 < s < 1491: panel(s, 144.5, 0, 9, 1, 3.4, 'e'); B(D, s - 1.2, s + 1.2, 144.5, 144.56, 2.2, 6.4, c=C['dark'])
    for u in np.arange(111, 131, 5.): B(D, 1439.94, 1440, u - 1.1, u + 1.1, 2.2, 6.4, c=C['dark']); B(D, 1516, 1516.06, u - 1.1, u + 1.1, 2.2, 6.4, c=C['dark']); panel(1440, u, 0, 9, 1, 3., 's'); panel(1516, u, 0, 9, 1, 3., 'n')
pavilion(S, N); ring(box(1438, 95, 1518, 145), 77., 100.)
# ---- trees: the city's list, height from the laser, k...: small-objects' models of trees_lamps/trees_parque.glb, 9 m high; the rest shared street trees
TREES = dict(olive=5.55, young=6.28, nettle=9.12, jacaranda=9.63, plane=16.2, kpine=9., kcasuarina=9., kcypress=9., kjudas=9., klime=9.); KIND = dict(Celtis='nettle', Jacaranda='jacaranda', Platanus='plane', Pinus='kpine', Casuarina='kcasuarina', Cupressus='kcypress', Olea='olive', Prunus='young', Cercis='kjudas', Punica='olive', Pittosporum='olive', Quercus='plane', Aesculus='plane')
trees = {k: [] for k in TREES}; shut = unary_union([Z['building'], *[Z[k] for k in ('lake', 'pond', 'fountain', 'basin', 'steps', 'asphalt', 'tennis')]]).buffer(.4); shapely.prepare(shut); r = np.random.default_rng(4); gone = moved = 0; WAYS_ = unary_union([g for t, g in F['way'].values()])
for x, y, z, h, name in P['trees']:
    s, u = map(float, su(x, y))
    if shut.contains(Point(s, u)): gone += 1; continue
    k = KIND.get(name.split()[0], 'plane' if h > 13 else 'nettle' if h > 6.5 else 'young'); k = 'klime' if k == 'nettle' and h <= 9 else k; h = min(max(h, 5.6 if k == 'nettle' else 3.4), 24.); L = WAYS_.interpolate(WAYS_.project(Point(s, u))) if WAYS_.distance(Point(s, u)) < .95 else None      # a trunk on a path's middle line steps aside
    if L is not None: v = np.array([s - L.x, u - L.y]); l = np.hypot(*v); v = v / l if l > .05 else np.array([0., 1.]); s, u = L.x + v[0] * 1.1, L.y + v[1] * 1.1; x, y = (float(q) for q in xy(s, u)); moved += 1
    trees[k].append([round(x, 2), round(y, 2), round(float(H(s, u)) - .03, 2), int(r.integers(360)), round(h / TREES[k], 3), round(h, 1)])
# shortcut: a screen of our own, not in the city's list, along the north-east edge where the simple city ends and its bare backdrop shows; take it out when far's land there is good
at_ = [Point(*map(float, su(v[0], v[1]))) for l in trees.values() for v in l]; new = 0
for a, b in (((-570.8, 2195.), (-479.4, 2165.3)), ((-657.5, 2223.3), (-625., 2213.))):
    d0, d1 = sorted(land.LINE.project(Point(q)) for q in (a, b)); q = OUT.buffer(-3.2).exterior
    for d in np.arange(d0, d1, 5.5):
        c = q.interpolate(q.project(Point(*map(float, su(*land.LINE.interpolate(d).coords[0]))))); c = Point(c.x + r.uniform(-.6, .6), c.y + r.uniform(-.6, .6))
        if WAYS_.distance(c) < 1.6 or shut.contains(c) or min(c.distance(v) for v in at_) < 3.5: continue
        x, y = map(float, xy(c.x, c.y)); h = float(r.uniform(8, 12.5)); k = ('nettle', 'jacaranda', 'nettle')[new % 3]; at_.append(c); new += 1; trees[k].append([round(x, 2), round(y, 2), round(float(H(c.x, c.y)) - .03, 2), int(r.integers(360)), round(h / TREES[k], 3), round(h, 1)])
np.savez_compressed(HERE / 'cache/crowns.npz', at=np.array([[x, y, z, h] for l in trees.values() for x, y, z, _, _, h in l]))
print('screen at the edge of the map', new)
print('trees', {k: len(v) for k, v in trees.items()}, 'left out on roads, water, roofs', gone, 'moved off a path', moved)
# ---- figures of the statues session (ORDERS.md, deliveries); origin under the foot, front +x
FIG = {}; ISLANDS = [((1638.7, -129.1), -SIDE - ALONG), ((1586., -130.3), SIDE)]
def figure(name, s, u, z, look):                   # look: direction in x, y it faces; a post keeps walkers off
    d = np.load(ROOT / f'parts/statues/cache/standing_{name}.npz'); a = np.arctan2(look[1], look[0]); M = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); V = d['v'] @ M + pt(s, u, z)
    k = np.sort(np.unique(d['v'].round(3), axis=0, return_inverse=True)[1].reshape(-1)[d['f']], 1); _, i, n = np.unique(k, axis=0, return_inverse=True, return_counts=True); f = d['f'][n[i.ravel()] == 1]      # without faces that lie on each other back to back: no direction
    FIG.setdefault('T', []).append(V[f]); FIG.setdefault('c', []).append(np.clip(d['col'][f], 0, 1))
figure('fruit', 1478 + 5.6, 91.95, 80.3, -SIDE); figure('sheaf', 1478 - 5.6, 91.95, 80.3, -SIDE)      # on the pedestals beside the portal
for (s, u), v in ISLANDS: z = float(H(s, u)); block(N('stone'), s - .45, s + .45, u - .45, u + .45, z - .4, z + .6, C['pale']); figure('jug', s, u, z + .6, v); posts.append([*xy(s, u), .6, z - 1, z + 3])
# ---- write
ROUGH = dict(water=.08, glass=.12, dark=.5, bronze=.5, panes=.25, tile=.3); PIC = dict(floor_asphalt='asphalt', floor_paving='paving', floor_slabs='slabs', floor_gravel='gravel', floor_grass='grass', floor_bank='bank', floor_steps='concrete', stone='concrete', plaster='concrete', bank='bank', slats='ribs', panes='ribs', rooftile='ribs', net='fence')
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
ONE = dict(bronze='plain', post='plain', roof='plain', plaster='stone', rooftile='slats')      # fewer draws: same picture, colours in the corners
def write(parts, f):
    G = Glb(); m = {}
    for k, M in parts.items():
        if M.n: m.setdefault(ONE.get(k, k), Soup()).add(*M.get())
    parts = m; print(f, {k: M.n for k, M in parts.items()})
    for k, M in parts.items():
        if M.n: T, c, uv = M.get(); G.mesh(k, T, c, G.material('parque_' + k, ROUGH.get(k.replace('floor_', ''), .9), PIC.get(k), mask=k == 'net'), uv if k in PIC else None)
    if f == 'floor.glb': T, c, uv = mast.get(); G.mesh('masts', T, c, G.material('parque_light_mast', .6), at=masts); T, c, uv = cloth.get(); flag(); glb.TEX = HERE / 'tex'; G.mesh('flag', T, c, G.material('parque_flag', .85, 'flag', double=True), uv, smooth=True); glb.TEX = TEX
    if f == 'part.glb': o = pt(1478, 0, 0); G.mesh('figures', (np.concatenate(FIG['T']) - o) * 10, np.concatenate(FIG['c']), G.material('parque_figure', .8), smooth=True, at=[[*o, 0, .1]])      # ten times as large, shown at a tenth: glb.py joins corners within 1 cm, too coarse for folds and faces
    G.save(HERE / f)
write(floor, 'floor.glb'); write({k: M for k, M in near.items() if k != 'hedge'}, 'part.glb')      # the near hedges come from small-objects (near.js); ours give the walls and look.py's pictures
r2 = lambda q: [round(float(v), 2) for v in q]; (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=[r2(w) for w in walls], posts=[r2(p) for p in posts]))); (HERE / 'data/trees.json').write_text(json.dumps({k: v for k, v in trees.items() if v})); print('walls', len(walls), 'posts', len(posts))
# far: everything of floor.glb in one mesh, the pictures' mean colour in the corners; ground coarser
from PIL import Image
GAIN = 1.35                                        # the lawn's picture is darker than the city's lawns: near.js, the same number
mean = lambda k: (GAIN if k == 'floor_grass' else 1) * (np.asarray(Image.open(TEX / f'{PIC[k]}_b.webp').convert('RGB'), float).reshape(-1, 3) / 255).mean(0) ** 2.2 if k in PIC else np.ones(3)
far = {}; FS = lambda k: far.setdefault(k, Soup()); ground(*land.net(1.2, 8, 32), FS); one = Soup()
for k, M in [*far.items(), *[(k, M) for k, M in floor.items() if not k.startswith('floor_') and k not in ('dark', 'stone', 'bank')], ('stone', floor['stone'])]: T, c, _ = M.get(); one.add(T, np.clip(c * mean(k), 0, 1))
top = one.n
for s, u in MASTS: q = pt(s, u, float(H(s, u))); one.rod(q, q + [0, 0, 11], .13, C['post'], 3)
d = [f0 + SIDE * (.25 + W_ * k) for k in (0, .4, 1)]; hi, lo = POLE - .4, POLE - .4 - H_
for i, c in ((0, lin('#1f6b3a')), (1, lin('#b3242c'))): q = [d[i] + [0, 0, lo], d[i + 1] + [0, 0, lo], d[i + 1] + [0, 0, hi], d[i] + [0, 0, hi]]; one.quad(*q, c); one.quad(*q[::-1], c)
t = (1 + 5**.5) / 2; v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]) / np.hypot(1, t); f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
v = v * r.uniform(.8, 1.1, (12, 1)); crown = Soup(); T = v[np.array(f)] * [.40, .40, .40] + [0, 0, .58]; crown.add(T, np.array(lin('#46562c')) * (.55 + .75 * np.clip(T[..., 2:] - .25, 0, 1)))
G = Glb(); T, c, _ = one.get(); G.mesh('park', T, c, G.material('parque_far', .95)); T, c, _ = crown.get(); G.mesh('trees', T, c, G.material('parque_far_leaf', .95), smooth=True, at=[[x, y, z, np.radians(w), h] for l in trees.values() for x, y, z, w, _, h in l]); G.save(HERE / 'far.glb')
for f, q in (('floor', floor), ('near', near), ('far', dict(one=one)), ('poles', dict(one=one))): np.savez_compressed(HERE / f'cache/{f}.npz', T=np.concatenate([M.get()[0] for k, M in q.items() if M.n]).astype('f4'), C=np.concatenate([M.get()[1] * (mean(k) if f != 'far' else 1) for k, M in q.items() if M.n]).astype('f4'), top=top, light=np.concatenate([np.full(M.n, k.startswith('light_') or k == 'floor_steps') for k, M in q.items() if M.n]), at=np.array(masts))      # for look.py
