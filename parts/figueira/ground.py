# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of Praça da Figueira and everything fixed on it: roads, tracks, pavements, the banded middle, king's terrace, stairs, ramps, rails, poles, wires -> ground.blend, ground.glb, floor.glb (light, for far), ground.json
python3 tools/slot.py blender -b --factory-startup -P parts/figueira/ground.py        (pictures first: ground_tex.py). Ends with the walk check.
One triangulation of the whole floor: neighbours share their border points, so there is no crack and no double layer. Metres, x east, y north, true z."""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]
from mesh import Mesh, box, tube, lathe
from seam import meet, X0 as SX0, X1 as SX1, Y as SY, WIDE
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0
rng = np.random.default_rng(1971); A = lambda *p: np.array(p, float); OSM = {w['id']: np.array(w['p'], float) for w in json.loads((HERE / 'data/osm.json').read_text())['ways']}; BUILT = [np.array(w['p'], float) for w in json.loads((HERE / 'data/osm.json').read_text())['ways'] if 'building' in w['tags'] and w['tags']['building'] != 'service' and w['id'] != 730445279]
KW, UP = .30, .11      # kerb stones' width, height of a pavement above the road
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- lines and polygons
def dense(p, step):
    p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, d[-1], max(2, round(d[-1] / step) + 1)); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
def chaikin(p, n=2):      # corners cut twice, ends kept
    p = np.asarray(p, float)
    for _ in range(n): q = np.stack([p[:-1] * .75 + p[1:] * .25, p[:-1] * .25 + p[1:] * .75], 1).reshape(-1, 2); p = np.r_[p[:1], q[1:-1], p[-1:]]
    return p
def rounded(p, n=2):      # the same for a closed outline
    p = np.asarray(p, float)[:-1]
    for _ in range(n): c = np.roll(p, -1, 0); p = np.stack([p * .75 + c * .25, p * .25 + c * .75], 1).reshape(-1, 2)
    return np.r_[p, p[:1]]
def pip(poly, p):
    p = np.asarray(p, float); poly = np.asarray(poly, float); r = np.zeros(len(p), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        k = (a[1] > p[:, 1]) != (b[1] > p[:, 1])
        if k.any(): r[k] ^= p[k, 0] < (b[0] - a[0]) * (p[k, 1] - a[1]) / (b[1] - a[1]) + a[0]
    return r
def offset(p, d, closed=True):      # to the left of the way it runs, mitred
    p = np.asarray(p, float); a, c = np.roll(p, 1, 0), np.roll(p, -1, 0)
    if not closed: a[0], c[-1] = 2 * p[0] - p[1], 2 * p[-1] - p[-2]
    n1, n2 = p - a, c - p; n1, n2 = (np.c_[-n[:, 1], n[:, 0]] / np.hypot(*n.T)[:, None] for n in (n1, n2)); h = n1 + n2; return p + h * (d / np.maximum((h * n1).sum(1), .35))[:, None]
def apart(lines, p, reach=1e9):      # distance of points to a set of open lines
    p = np.asarray(p, float); s = np.concatenate([np.c_[l[:-1], l[1:]] for l in lines]); d = np.full(len(p), 1e9)
    for i in range(0, len(p), 1500):
        q = p[i:i + 1500]; k = (s[:, [0, 2]].min(1) < q[:, 0].max() + reach) & (s[:, [0, 2]].max(1) > q[:, 0].min() - reach) & (s[:, [1, 3]].min(1) < q[:, 1].max() + reach) & (s[:, [1, 3]].max(1) > q[:, 1].min() - reach); t = s[k]
        if not len(t): continue
        e = t[:, 2:] - t[:, :2]; w = q[:, None] - t[None, :, :2]; u = np.clip((w * e).sum(2) / np.maximum((e * e).sum(1), 1e-12), 0, 1); d[i:i + 1500] = np.hypot(*(w - u[..., None] * e).transpose(2, 0, 1)).min(1)
    return d
def along(line, p, near):      # (distance run, distance to the left) of points p on the piece of the line nearest to `near`
    a, e = line[:-1], np.diff(line, axis=0); L = np.hypot(*e.T); s0 = np.r_[0, np.cumsum(L)][:-1]; u = e / L[:, None]; w = near[:, None] - a[None]; t = np.clip((w * u).sum(2), 0, L); k = np.hypot(*(w - t[..., None] * u).transpose(2, 0, 1)).argmin(1); q = p - a[k][:, None]; return s0[k][:, None] + (q * u[k][:, None]).sum(2), (q * np.c_[-u[k, 1], u[k, 0]][:, None]).sum(2)
closed = lambda p: np.r_[p, p[:1]]
def bend(p, x, dx, reach):      # Rua da Prata's own kerbs and rails at the seam (y -101.7): ours near x move dx there, fading out over reach metres to the north
    p = np.asarray(p, float).copy(); p[:, 0] += dx * (abs(p[:, 0] - x) < 5) * (1 - sm(0, reach, p[:, 1] - SY)); return p

# ---------- plan. Walls of the houses (houses.json, map), pushed .25 m into them; streets cut 12 to 15 m in
Y0, YA, YD, XE = -118., 15.5, 13.5, 199.5
DOMAIN = A((48, -102.9), (69.25, -103.25), (69.0, Y0), (76.45, Y0), (76.75, -103.35), (SX0, -103.61), (SX0, SY), (SX1, SY), (SX1, -104.1), (142.25, -104.35), (142.0, Y0), (148.6, Y0), (148.75, -104.45), (174.45, -104.95), (174.35, Y0), (185.35, Y0), (185.45, -105.05), (XE, -105.35),
           (XE, -91.3), (185.35, -91.05), (185.35, -12.25), (XE, -12.4), (XE, -4.95), (185.35, -4.15), (185.95, YD), (174.85, YD), (174.75, -3.05), (150.6, -1.75), (131, -.75), (111.2, .35), (90.2, 1.45), (78.05, 2.15), (78.75, YA), (71.13, YA), (70.85, 2.05), (48, 3.35), (48, -5.05), (70.75, -5.65), (68.95, -90.25), (48, -89.95))
def ring(*parts):      # parts: (points, kind, step); kind kerb, wall (covered by a wall) or out (outside the floor). Returns points and the kind of each edge, pavement on the left
    P, K = [], []
    for p, k, step in parts: q = dense((rounded if np.allclose(p[0], p[-1]) else chaikin)(p) if k == 'kerb' and len(p) > 2 else p, step) if step else A(*p); P.append(q[:-1]); K += [k] * (len(q) - 1)
    return np.concatenate(P), K
o = OSM; RW, RE = A((83.9, -69.9), (88.0, -69.9), (88.4, -45.5), (84.4, -45.4)), A((175.0, -70.9), (179.7, -70.6), (179.5, -47.2), (175.2, -47.2))      # the two car-park ramps, open to the south
nb = [(40, -93.4), (48, -93.52), (50, -93.72), *o[1096772831][(o[1096772831][:, 0] > 60) & (o[1096772831][:, 1] < -69)]]; nk = [tuple(q) for q in o[730443583]]; sb = [tuple(q) for q in o[1414307626] if q[1] > -109 and 68 < q[0]]
i0 = max(range(len(sb)), key=lambda i: sb[i][0]); sb = sb if sb[0][0] > sb[-1][0] else sb[::-1]; isle = lambda i: o[i][:-1] if ((o[i][:-1, 0] * np.roll(o[i][:-1, 1], -1) - np.roll(o[i][:-1, 0], -1) * o[i][:-1, 1]).sum() > 0) else o[i][:-1][::-1]
south = lambda q: tuple(q) if q[1] > -117 else None; ek = [tuple(q) for q in o[730443584]]; ek = ek if ek[0][1] > ek[-1][1] else ek[::-1]; e2 = [tuple(q) for q in o[730443590]]; ck = [tuple(q) for q in o[1304323349] if q[1] > -115]; ck = ck if ck[0][0] > ck[-1][0] else ck[::-1]; fk = [tuple(q) for q in o[1304323347] if q[1] > -104]; fk = fk if fk[0][0] > fk[-1][0] else fk[::-1]
PAVE = dict(
    west=ring((nb, 'kerb', .9), ([nb[-1], RW[3], RW[2]], 'wall', 0), ([RW[2], (88.9, -13), (89.1, -11.4), (90.4, -10.3), (92.4, -10.2), *nk[2:-2], (176.9, 30)], 'kerb', .9), ([(176.9, 30), (40, 30), (40, -93.4)], 'out', 0)),
    south=ring(([(106.5, -130), *sb, (66.3, -100.45), (62, -100.05), (55, -99.62), (48, -99.47), (40, -99.4)], 'kerb', .9), ([(40, -99.4), (40, -130), (106.5, -130)], 'out', 0)),
    mid=ring(([(176.1, -130), (176.1, -119.5), (176.1, -117.2), *ck, (112.9, -130)], 'kerb', .9), ([(112.9, -130), (176.1, -130)], 'out', 0)),
    east=ring(([(183.9, 30), *[q for q in ek if q[1] < 0]], 'kerb', .9), ([ek[-1], RE[2], RE[1]], 'wall', 0), ([tuple(RE[1]), *e2[1:]], 'kerb', .9), ([e2[-1], (e2[-1][0], 30), (183.9, 30)], 'out', 0)),
    far=ring(([*fk, (183.4, -130)], 'kerb', .9), ([(183.4, -130), (fk[0][0], -130), fk[0]], 'out', 0)),
    trees=ring((closed(isle(730443593)), 'kerb', .8)), bus=ring((closed(isle(1096772820)), 'kerb', .7)), lights=ring((closed(isle(1414307623)), 'kerb', .6)))
SQ = ring((A((97.7, -75), (146.1, -75)), 'kerb', 1.2), (A((146.1, -75), (146.1, -21.8)), 'kerb', 1.2), (A((146.1, -21.8), (143, -22.6), (128, -24.2), (102, -24.6), (98.6, -25.2), (97.8, -28), (97.7, -34)), 'kerb', 1.1), (A((97.7, -34), (97.7, -75)), 'kerb', 1.2))
LANE = ring((A((143.9, -130), (143.9, -106)), 'kerb', .9), (A((143.9, -106), (147.1, -106)), 'kerb', .9), (A((147.1, -106), (147.1, -130)), 'kerb', .9), (A((147.1, -130), (143.9, -130)), 'out', 0))      # Rua dos Douradores: its own road behind the pavement that runs across its mouth
PAVE['mid'] = (bend(PAVE['mid'][0], 114.1, 1.34, 5.), PAVE['mid'][1])
# ways out: far/ leaves its ground out up to our outline (data/edge.json, from edge.mjs: its heights along each way out). Our road, pavement and kerb lines run into its own over the last metres
EDGE = json.loads((HERE / 'data/edge.json').read_text()); GATES = []; WAYIN, KERBIN = 3., 5.
for w in EDGE['ways']:
    q = np.array(w['at']); ax = 0 if w['n'][0] else 1; s = q[:, 1 - ax]; k = np.argsort(s); q, s = q[k], s[k]; low = q[:, 2] < q[:, 2].min() + .06; paved = low.all()      # paved: level from wall to wall
    GATES.append(dict(name=w['name'], ax=ax, sg=w['n'][ax], at=q[0, ax], s=s, z=q[:, 2:], road=~low if paved else low, pave=low if paved else ~low, kerbs=[] if paved else [float(s[i] + s[i + 1]) / 2 for i in np.nonzero(low[1:] != low[:-1])[0]]))
def gate_kerbs(p):      # the points of a kerb line near a way out move to where far/'s kerb runs on
    p = np.asarray(p, float).copy(); q = np.roll(p, -1, 0)
    for g in GATES:
        ax, at = g['ax'], g['at']; k = np.nonzero((p[:, ax] - at) * (q[:, ax] - at) < 0)[0]; x = p[k, 1 - ax] + (q - p)[k, 1 - ax] * (at - p[k, ax]) / (q - p)[k, ax]
        for want in g['kerbs']:
            if len(x) and abs(x - want).min() < 1.5: own = x[abs(x - want).argmin()]; d = (at - p[:, ax]) * g['sg']; p[:, 1 - ax] += (want - own) * (abs(p[:, 1 - ax] - own) < 1.2) * (1 - sm(0, KERBIN, d)) * (d < KERBIN); print('kerb', g['name'], round(float(own), 2), '->', round(want, 2))
    return p
PAVE = {k: (gate_kerbs(p), kd) for k, (p, kd) in PAVE.items()}; LANE = (gate_kerbs(LANE[0]), LANE[1])
def gate(p, kind):      # weight (1 at the end of our floor, 0 from WAYIN metres before it) and far/'s height there; kind: road or pave
    p = np.asarray(p, float); w, z = np.zeros(len(p)), np.zeros(len(p))
    for g in GATES:
        d = (g['at'] - p[:, g['ax']]) * g['sg']; s = p[:, 1 - g['ax']]; k = (d < WAYIN) & (s > g['s'][0] - 1.5) & (s < g['s'][-1] + 1.5); m = g[kind] if g[kind].any() else g['pave']; w[k] = 1 - sm(0, WAYIN, d[k]); z[k] = np.interp(s[k], g['s'][m], g['z'][m, 0])
    return w, z
INNER = {k: offset(p, KW) for k, (p, _) in PAVE.items()}; SQI = offset(SQ[0], .5); LANEO = offset(LANE[0], KW)
WALLS = dict(rw=A(RW[1], RW[1] + (.3, 0), RW[2] + (.3, 0), RW[2]), re=A(RE[0] - (.3, 0), RE[0], RE[3], RE[3] - (.3, 0)))
KING = A((101, -69), (118.3, -69), (118.3, -51.6), (101, -51.6)); rect = lambda x0, y0, x1, y1: A((x0, y0), (x1, y0), (x1, y1), (x0, y1))
PITS = [(118.6, -74.2, 120.9, -69.6, 1), (134.7, -74.2, 136.9, -69.6, 1), (120.2, -60.3, 123.6, -58.6, 1), (131.2, -60.5, 135.3, -58.9, 1), (120.3, -53.0, 124.0, -51.75, 0)]      # light wells of the car park: low concrete kerb, black rails (last number); photos 20, 287, 37 laid flat
def frame(ox, oy, ang): c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); return lambda a, b: (ox + a * c - b * s, oy + a * s + b * c)
# stairs: middle of the open side, way down (degrees from east), length, width outside, lanes, side of the entry lane, height of the wall
STAIRS = dict(metro_west=(95.0, -3.05, 183.4, 8.3, 4.5, 1, 0, 1.0), metro_east=(157.7, -6.8, -2.8, 8.4, 4.3, 1, 0, 1.0), park_middle=(132.1, -34.3, 180, 5.6, 4.2, 2, -1, 1.15), park_west=(80.1, -79.6, 90, 4.7, 4.0, 2, -1, .9), park_east=(166.5, -82.9, 90, 5.0, 3.7, 2, 1, .9))
HOLES = [A(*[frame(x, y, g)(a, b) for a, b in ((0, -w / 2 + .1), (L - .1, -w / 2 + .1), (L - .1, w / 2 - .1), (0, w / 2 - .1))]) for x, y, g, L, w, *_ in STAIRS.values()] + [rect(a + .1, b + .1, c - .1, d - .1) for a, b, c, d, _ in PITS]

# ---------- height: laser on 2 m, smoothed by planes fitted round each point; pavements first lowered by their kerb, so kerbs stay sharp
Q = json.loads((HERE / 'data/heights.json').read_text())['floor']; Z = np.array([np.nan if v is None else v for v in Q['z']], float).reshape(-1, Q['nx']); GX, GY = np.meshgrid(Q['x0'] + 2. * np.arange(Z.shape[1]), Q['y0'] + 2. * np.arange(Z.shape[0])); G2 = np.c_[GX.ravel(), GY.ravel()]
def fit(z, ok, s):
    m = np.zeros((*z.shape, 3, 3)); r = np.zeros((*z.shape, 3)); n = int(3 * s / 2) + 1; z = np.where(ok, np.nan_to_num(z), 0); H, W = z.shape
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            w = math.exp(-2 * (i * i + j * j) / s ** 2); v = A(1, 2 * i, 2 * j); a = (slice(max(0, -j), H - max(0, j)), slice(max(0, -i), W - max(0, i))); b = (slice(max(0, j), H + min(0, j)), slice(max(0, i), W + min(0, i))); k = ok[b] * w; m[a] += k[..., None, None] * np.outer(v, v); r[a] += (k * z[b])[..., None] * v
    m += np.diag([1e-6, .05, .05]); return np.linalg.solve(m, r[..., None])[..., 0, 0]
def grid(g, p): u = np.clip((p[:, 0] - Q['x0']) / 2, 0, g.shape[1] - 1.001); v = np.clip((p[:, 1] - Q['y0']) / 2, 0, g.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
bad = np.zeros(len(G2), bool)
for q in BUILT: bad |= pip(q, G2) | (apart([closed(q)], G2) < .7)
for q in [RW, RE, KING, rect(176.8, -32.4, 179.8, -26.2), rect(78, -24.5, 81.3, -21.3), *HOLES]: bad |= pip(q, G2) | (apart([closed(q)], G2) < 1.6)
up = sum(pip(p, G2) for p in [*(v[0] for v in PAVE.values()), SQ[0]]) > 0; up &= ~pip(LANE[0], G2); ok = (~bad & ~np.isnan(Z.ravel())).reshape(Z.shape); lift = UP * up.reshape(Z.shape); ROAD = fit(Z - lift, ok, 3.); ok &= abs(Z - lift - ROAD) < .13; ROAD = fit(Z - lift, ok, 3.); LASER = fit(Z, ok, 2.4)
DROPS = [(120.2, -75, 2.6), (120.2, -87.7, 2.4), (120.2, -89.5, 2.4), (120.1, -96.5, 2.4), (143.3, -22.5, 2.4), (143.3, -17.4, 2.), (143.4, -14.4, 2.), (143.6, -11.5, 2.4), (104, -100.7, 2.2), (114.6, -100.8, 2.), (166.1, -97, 2.), (166.2, -90.2, 1.8), (168.7, -87.6, 1.8), (179.6, -88, 1.8), (185, -94.7, 2.), (186.1, -100.7, 1.8), (175.5, -102.9, 1.8), (183.5, -103.1, 1.8),
         (174.6, -8, 2.), (182.6, -8.2, 2.), (180.8, -14, 1.6), (145.5, -96.6, 2.6), (145.5, -106, 2.2)]      # lowered kerbs: crossings on the map, ways in
def ends(p):      # 0 where our floor ends in Rua Dom Antao de Almada, 1 from 3 m before it. The other ways out: gate()
    x, y = p.T; return sm(0, 3, np.where((y > 2.2) & (x < 80), YA - y, 9.))
def rossio(p): x, y = p.T; return np.maximum((1 - sm(48, 74, x)) * sm(-82, -89, y), (1 - sm(48, 62, x)) * ((x < 71) & (y > -6)))      # 1 at x 48, where Rossio's floor (road 0, pavement .12) ends
def zroad0(p): e, r = ends(p), rossio(p); return (grid(ROAD, p) * e + grid(LASER, p) * (1 - e)) * (1 - r)
def seam(p, z, road):      # up to the height of Rua da Prata's own floor (seam.py), kerb 0.12 there
    p = np.asarray(p, float); z = np.array(z, float); k = np.nonzero((p[:, 0] > SX0 - WIDE) & (p[:, 0] < SX1 + WIDE) & (p[:, 1] < SY + WIDE))[0]; z[k] = [meet(x, y, v, road) for (x, y), v in zip(p[k, :2].tolist(), z[k].tolist())]; return z
def gated(p, z, kind): w, far = gate(p, kind); return z * (1 - w) + far * w
zroad = lambda p: seam(p, gated(p, zroad0(p), 'road'), True)
def rise(p):
    d = np.zeros(len(p))
    for x, y, h in DROPS: d = np.maximum(d, 1 - sm(h - .4, h + 1.0, np.hypot(p[:, 0] - x, p[:, 1] - y)))
    return (UP + .01 * rossio(p)) * ends(p) * (1 - .86 * d)
zpave = lambda p: seam(p, gated(p, zroad0(p) + rise(p), 'pave'), False)
c = zpave(KING) + .35; KPLANE = np.linalg.lstsq(np.c_[KING, np.ones(4)], c, rcond=None)[0]; zking = lambda p: np.asarray(p) @ KPLANE[:2] + KPLANE[2]
def zramp(p): s = np.where(p[:, 0] < 130, p[:, 1] + 69.9, p[:, 1] + 70.8 - .06 * (p[:, 0] - 175)); f = .145 * (np.maximum(s, 0) - 1.2 * (1 - np.exp(-np.maximum(s, 0) / 1.2))); return zroad(p) - np.maximum(f, 0)

# ---------- tracks, lines of pale stones, gutter of slabs
def track(i, a=None):
    p = o[i]; q = [p[0]]; e = np.r_[2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]
    for k in range(1, len(p)):      # a smooth curve through the map's points
        p0, p1, p2, p3 = e[k - 1:k + 3]; n = max(2, int(np.hypot(*(p2 - p1)) / .45)); L = np.hypot(*(p2 - p1)); m1, m2 = ((p2 - p0) / max(np.hypot(*(p2 - p0)), .1) * L, (p3 - p1) / max(np.hypot(*(p3 - p1)), .1) * L); t = np.linspace(0, 1, n + 1)[1:, None]; q += list((2 * t ** 3 - 3 * t * t + 1) * p1 + (t ** 3 - 2 * t * t + t) * m1 + (3 * t * t - 2 * t ** 3) * p2 + (t ** 3 - t * t) * m2)
    q = np.array(q); s = q.copy()      # the map's points are rounded to .1 m and uneven: the curve through them has corners. Ironed out over about 2 m, ends and Rua da Prata's side of the seam kept
    for _ in range(40): s[1:-1] = (s[:-2] + 2 * s[1:-1] + s[2:]) / 4
    j = np.argmin(np.hypot(q[:, 0] - 112, q[:, 1] - SY))      # where a track crosses into Rua da Prata it stays on the street's rail
    if np.hypot(*(q[j] - (112, SY))) < 3: s += (q[j] - s[j]) * (1 - sm(0, 6, abs(s[:, 1] - SY)))[:, None]
    q = s; k = (q[:, 1] > Y0 - 3) & (q[:, 1] < YD + 3) & (q[:, 0] < XE + 3); return q[k]
TRACKS = [track(i) for i in (24221008, 98385805, 628933832, 460629534)]; TRACKS[0] = bend(TRACKS[0], 112.19, .137, 7.); TRACKS.append(dense(chaikin(A((179.2, -112.2), (179.34, -114), (179.5, -116), (179.6, -118.5), (179.7, -121)), 3), .45)); HEAD, LIP = .508, .393
GUTTER = dense(chaikin(A((152.6, -12.3), (153, -29), (153.7, -36.5), (154, -66), (153.4, -72), (150.6, -77.4), (145.5, -81), (139, -82.6), (130, -82.9), (120.4, -82.5), (112, -82.2), (105, -82))), 1.); GW = .6
DOTS = [dense(chaikin(A((157, -12.5), (156.9, -34.6), (157.5, -60), (157.1, -71), (155.6, -77.6), (152.3, -82), (148, -84.8), (143.3, -86.2), (138, -86.6), (131, -86.3), (127.5, -86.2))), .46), dense(chaikin(A((95, -89.3), (102.3, -87.9), (109.6, -85.9), (118, -86))), .46)]
BARS = [(119.7, -83.1, 119.7, -87.4, .24), (123.7, -83.2, 123.7, -87.4, .24), (126.1, -84.4, 126.1, -87.5, .48), (119.7, -89.8, 119.7, -96.2, .24), (123.7, -89.9, 123.7, -95.9, .24), (126.1, -90.0, 126.1, -96.0, .48), (141.6, -11.8, 141.6, -14.1, .24), (145.3, -11.9, 145.3, -14.1, .24), (141.6, -17.7, 141.6, -22.6, .24), (145.3, -17.9, 145.3, -21.7, .24),
        (164.8, -96.6, 164.8, -90.5, .24), (167.4, -96.8, 167.4, -90.6, .24), (176.1, -101.9, 183.2, -101.9, .48), (176.9, -104.4, 183.1, -104.4, .24), (176.2, -6.6, 182.9, -6.6, .24), (175.0, -9.7, 182.0, -9.7, .24), (184.4, -95.1, 184.4, -100.3, .24), (187.4, -95.2, 187.4, -100.4, .24), (169.2, -86.4, 179.3, -86.4, .24), (169.0, -89.0, 179.3, -89.0, .24)]
BUS = dict(B='1111010001100011111010001100011111 0'.replace(' ', ''), U='10001100011000110001100011000101110', S='01111100001000001110000010000111110'); WHITE = []      # (corner, along, across, stones u, stones v): inlaid pale setts
def white(c, a, b, nu, nv): WHITE.append((A(*c), A(*a), A(*b), nu, nv, *rng.integers(0, 8, 2)))
for l in DOTS:
    d = np.gradient(l, axis=0); d /= np.hypot(*d.T)[:, None]
    for p, t in zip(l, d): s = .115; n = A(-t[1], t[0]); white(p - (t + n) * s / 2, t * s, n * s, 1, 1)
for x0, y0, x1, y1, w in BARS: a = A(x1 - x0, y1 - y0); L = np.hypot(*a); n = A(-a[1], a[0]) / L * w; white(A(x0, y0) - n / 2, a, n, round(L / .12), round(w / .12))
for k, ch in enumerate('BUS'):      # read from the east, tops to the west (photo 20)
    for r in range(7):
        row = BUS[ch][r * 5:r * 5 + 5]; c = 0
        while c < 5:
            if row[c] == '1': n = len(row[c:]) - len(row[c:].lstrip('1')); white((127.2 + r * .3, -92.55 + k * .85 + c * .135), (.3, 0), (0, n * .135), 2, n); c += n
            else: c += 1
QUADS = np.array([[c, c + a, c + a + b, c + b] for c, a, b, *_ in WHITE])
IRON = [(x, y, .15, 0) for x in 100.9 + 4.35 * np.arange(11) for y in -73.4 + 4.35 * np.arange(12)]      # round lids where the bands cross
free = lambda x, y, r: not any(q[:, 0].min() - r < x < q[:, 0].max() + r and q[:, 1].min() - r < y < q[:, 1].max() + r for q in [KING, *HOLES]); IRON = [i for i in IRON if free(i[0], i[1], .35)]
GRATES = [(x, y) for x0, y0, nx, ny in ((132.5, -53.1, 6, 2), (119.9, -64.1, 4, 2), (131.2, -87.1, 1, 1), (98.6, -80.6, 1, 1), (140.2, -87.4, 1, 1), (152, -19.9, 1, 1), (147, -80.8, 1, 1), (92.4, -36, 1, 1), (90, -91.4, 1, 1), (173.6, -36, 1, 1), (173.7, -62, 1, 1), (181.4, -99.3, 1, 1), (108, -13.3, 1, 1), (131, -13.2, 1, 1), (165, -13.7, 1, 1)) for x in x0 + .6 * np.arange(nx) for y in y0 + .6 * np.arange(ny)]
rt = np.random.default_rng(1910)
def ragged(p, lo, hi):      # asphalt between the rails of a track and a hand's width to half a metre past them, its edge broken off unevenly (photo 88)
    p = dense(p, .3); w = lambda: np.clip(np.interp(np.arange(len(p)), np.arange(0, len(p) + 4, 4), rt.uniform(lo, hi, len(p) // 4 + 2)[:len(np.arange(0, len(p) + 4, 4))]) + rt.uniform(-.09, .09, len(p)), HEAD + .04, 2)[:, None]; n = offset(p, 1, False) - p; return np.r_[p - n * w(), (p + n * w())[::-1]]
part_ = lambda t, ax, a, b: t[(t[:, ax] > a) & (t[:, ax] < b)]; jag = lambda a, b, e, step=.4: dense(A(a, b), step) + np.r_[np.zeros((1, 2)), rt.uniform(-e, e, (len(dense(A(a, b), step)) - 2, 2)), np.zeros((1, 2))]
TAR = [ragged(part_(TRACKS[3], 1, -108.5, -92.2), .60, 1.0), ragged(part_(TRACKS[1], 0, 170.8, 184.2), .60, 1.05), np.r_[jag((176.3, -3.9), (184.6, -4.6), .16), A((184.6, 30), (176.3, 30))]]      # setts everywhere else. Photo 88: the crossing of the tracks; map (surface=asphalt): Rua Dom Duarte
def trench(a, b, w):      # asphalt over a pipe trench: a strip with a broken edge
    a, b = A(*a), A(*b); L = np.hypot(*(b - a)); u = (b - a) / L; n = A(-u[1], u[0]); t = np.arange(0, L + .2, .45)[:, None].clip(0, L); j = lambda: (w / 2 + rng.uniform(-.05, .05, len(t)))[:, None] * n; return np.r_[a + t * u - j(), (a + t * u + j())[::-1]]
TRENCH = [trench((88.2, -57.6), (97.9, -56.9), .75), trench((125.2, -16.9), (124.3, -24.6), .7), trench((154.2, -44.6), (160, -45.3), .8)]      # assumed: no photo shows them. Asphalt itself is real, photo 88
def patch(x0, y0, x1, y1):      # setts taken up and laid again: the edge jumps by whole stones
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; q = []
    for (a, b), (c_, d) in zip(c, c[1:] + c[:1]): s, e = sorted(rng.uniform(.2, .8, 2)); o = .22 * rng.integers(1, 3); n = (0, o * np.sign(c_ - a)) if b == d else (-o * np.sign(d - b), 0); f = lambda t, on: (a + (c_ - a) * t + n[0] * on, b + (d - b) * t + n[1] * on); q += [(a, b), f(s, 0), f(s, 1), f(e, 1), f(e, 0)]
    return np.array(q)
RELAID = [(patch(*b), A(*t), turned) for b, t, turned in (((90.4, -67.0, 94.3, -63.2), (.80, .80, .82), 1), ((103.6, -17.6, 108.8, -14.6), (1.12, 1.11, 1.07), 0), ((154.6, -57.4, 158.9, -53.6), (.80, .79, .77), 1), ((109.4, -81.3, 113.6, -78.0), (1.13, 1.11, 1.06), 0), ((130.6, -81.8, 136.9, -79.2), (.78, .78, .80), 0),
          ((171.7, -57.6, 174.3, -51.8), (1.11, 1.10, 1.07), 1), ((61.6, -98.4, 67.2, -95.2), (.80, .79, .78), 0), ((97.2, -82.0, 100.6, -79.2), (.84, .84, .85), 1), ((90.6, -31.4, 94.6, -28.6), (1.11, 1.10, 1.07), 0), ((147.6, -38.6, 152.4, -35.4), (1.12, 1.09, 1.04), 0))]      # places assumed: photos 20 and 37 show uneven fields, none with a sure outline
TARUP = np.r_[jag((XE + .4, -10.6), (187, -10.4), .05, .6), jag((187, -10.4), (187.1, -6.2), .14)[1:], jag((187.1, -6.2), (XE + .4, -6.4), .05, .6)[1:]]      # Rua João das Regras: asphalt (map), level with its pavements, a worn edge

# ---------- which stones run which way: 0 rows along x (traffic north to south), 1 rows along y
P33 = 3.4375; ROWS = np.array([0, 9, 18, 27]) * P33 / 33
def tooth(a, b, s=.2083):      # the seam between two directions steps from whole stone to whole stone
    a, b = A(*a), A(*b); n = max(1, int(np.abs(b - a).max() / s)); q = a + (b - a) * np.linspace(0, 1, n + 1)[:, None]; out = [q[0]]
    for p in q[1:]: out += [A(p[0], out[-1][1]), p]
    return np.array(out)
NS = [np.concatenate([tooth((97.9, -26), (89, -11)), A((80, -11), (80, -92), (84, -92)), tooth((84, -92), (97.6, -75.1))]), np.concatenate([tooth((146.2, -75), (160, -96.8)), A((160, -99), (174.5, -99.5)), tooth((174.5, -99.5), (186, -91)), A((186, -4.4), (174, -4.4), (157, -11)), tooth((157, -11), (146.2, -22))]), A((106, -101.5), (114.5, -101.5), (114.5, -130), (106, -130)), A((174.5, -101), (184, -101), (184, -130), (174.5, -130)), A((140, -104), (150, -104), (150, -130), (140, -130))]
northsouth = lambda p: (sum(pip(q, p) for q in NS) > 0) ^ (sum(pip(q, p) for q, _, t in RELAID if t) > 0)

# ---------- traffic: the lanes the cars, buses and trams really use (kerbs, stop lines and dots of the map; which way: photos 20, 37, 93). Pairs of wheels 1.64 m apart
WHEEL = .82; ln_ = lambda *p, step=1.7: dense(chaikin(A(*p), 3), step)
def sway(l, seed): s = np.arange(len(l)) * 1.7; r = np.random.default_rng(seed); e = np.minimum(1, np.minimum(np.arange(len(l)), np.arange(len(l))[::-1]) / 3); d = np.gradient(l, axis=0); n = np.c_[-d[:, 1], d[:, 0]] / np.hypot(*d.T)[:, None]; return l + n * (e * .13 * (np.sin(s / 5.3 + r.uniform(0, 6)) + np.sin(s / 2.9 + r.uniform(0, 6)) * .6))[:, None]
tram_ = lambda i: dense(TRACKS[i], 1.7); LANES = [(sway(ln_((93.2, -31), (93.6, -22.5), (99, -19.6), (112, -20.4), (128, -20.7), (146, -19.6), (152.8, -20.6), (155.3, -27), (155.5, -45), (155.6, -66), (154.6, -74), (151, -80), (145, -83.6), (137, -84.7), (122, -84.3), (108, -84), (98, -86), (88, -91), (80, -94.6), (72, -96.8), (60, -96.7), (47, -96.3)), 1), 1.), (sway(ln_((107, -84), (99, -83), (94, -79), (92, -71), (91.9, -55), (92.6, -40), (93.2, -30)), 2), .8),
    (sway(ln_((94.5, -20), (98, -14.8), (104, -12.8), (125, -12.9), (146, -13.2), (152, -15.5), (155, -21)), 3), .75), (sway(ln_((104, -20.3), (110, -21.9), (116, -22.4), (134, -21.9), (140, -20.9), (146, -19.9)), 4), .8), (tram_(0), .9), (tram_(3), .7)]
BRAKE = [(130, -84.5, 9), (130.5, -92.6, 9), (138.5, -13, 5), (138, -21, 6), (170.4, -82.5, 6), (125, -22.3, 9), (154.6, -73, 7), (96, -86.5, 5)]      # stop lines, bus stop, the tight corners: rubber
DRAINS = [(x, y) for x, y in GRATES if not (119 < x < 137 and -66 < y < -52)]
OIL = [(rng.uniform(a, b), rng.uniform(c, d), rng.uniform(.2, .62), rng.uniform(.45, .75)) for a, b, c, d, n in ((113, 139, -23.4, -20.6, 15), (147, 152.4, -70, -30, 26), (120, 145, -81.4, -76, 9), (94.6, 97, -46, -33, 5), (120, 140, -94.4, -90.6, 8), (90, 93.6, -72, -48, 4)) for _ in range(n)]      # bus stops and the taxi rank (dark spots: photo 20)

# ---------- points and lines for the triangulation
V, E = [], []; n_ = lambda: sum(map(len, V))
def line(p, loop=False): p = np.asarray(p, float); k = n_(); V.append(p); m = len(p); E.extend((k + i, k + (i + 1) % m) for i in range(m if loop else m - 1))
in_dom = lambda p: pip(DOMAIN, p); PO, PI = [v[0] for v in PAVE.values()], list(INNER.values()); FIXED = [closed(q) for q in [*PO, *PI, SQ[0], SQI, LANE[0], LANEO, *WALLS.values(), RW, RE, *HOLES, KING]]
def is_road(p): return in_dom(p) & ~(sum(pip(q, p) for q in [*PO, SQ[0], *WALLS.values()]) > 0) | pip(LANE[0], p) & in_dom(p)
def pieces(p, good, keep=.06):      # the stretches of a line that lie well inside a region
    p = np.asarray(p, float); g = good(p) & (apart(FIXED, p, 1) > keep); k = 0; m = (p[1:] + p[:-1]) / 2; m = good(m) & (apart(FIXED, m, 1) > keep)      # m: nor may a stretch cut a corner
    while k < len(p):
        if g[k]:
            j = k
            while j + 1 < len(p) and g[j + 1] and m[j]: j += 1
            if j > k: line(p[k:j + 1])
            k = j + 1
        else: k += 1
line(np.concatenate([dense([a, b], 1.1)[:-1] for a, b in zip(DOMAIN, np.roll(DOMAIN, -1, 0))]), True)
def lane_ends(P, K, I):      # where a kerb meets the end of the floor it gets a stone end exactly there, on both sides
    p, i, k = [], [], []
    for a, b, c, d, kd in zip(P, np.roll(P, -1, 0), I, np.roll(I, -1, 0), K):
        p.append(a); i.append(c); k.append(kd)
        if kd != 'kerb': continue
        ts = []
        for ax, v, lo, hi in ((1, SY, SX0, SX1), (1, Y0, 60, 190), (0, 48., -106, 10), (1, YD, 170, 190), (0, XE, -110, 0)):
            if (a[ax] - v) * (b[ax] - v) < 0:
                t = (v - a[ax]) / (b[ax] - a[ax]); q = a + (b - a) * t
                if lo < q[1 - ax] < hi: ts.append((t, ax, v))
        for t, ax, v in sorted(ts): q, r = a + (b - a) * t, c + (d - c) * t; q[ax] = r[ax] = v; p.append(q); i.append(r); k.append(kd)
    return np.array(p), np.array(i), k
RINGS = {}
for k, (p, kd) in [*PAVE.items(), ('square', SQ), ('lane', LANE)]: RINGS[k] = lane_ends(p, kd, INNER[k] if k in INNER else SQI if k == 'square' else LANEO); line(RINGS[k][0], True); line(RINGS[k][1], True)
KLINES = [closed(v[0]) for v in RINGS.values()]
for q in [*WALLS.values(), RW[:2], RE[:2], *HOLES, KING]: line(np.concatenate([dense([a, b], 1.1)[:-1] for a, b in zip(q, np.roll(q, -1, 0))]) if len(q) > 2 else dense(q, 1.), len(q) > 2)
for t in TRACKS:
    for d in (HEAD, LIP, -LIP, -HEAD): line(offset(t, d, False))
for d in (GW / 2, -GW / 2): pieces(offset(GUTTER, d, False), is_road)
for q in QUADS: line(q, True)
for x, y, r, _ in IRON: line([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.arange(12) * math.pi / 6], True)
for x, y in GRATES: line(rect(x, y, x + .6, y + .6), True)
for q in TAR: pieces(closed(q), is_road)
for q in [*TRENCH, *(r[0] for r in RELAID)]: pieces(np.concatenate([dense([a, b], .9)[:-1] for a, b in zip(q, np.roll(q, -1, 0))] + [q[:1]]), is_road)
line(TARUP)      # runs on past the end of the floor, so that the asphalt is cut off exactly there
for q in NS[:2]: pieces(q, is_road, .15)
BX, BY = 100.9 + 4.35 * np.arange(11), -73.4 + 4.35 * np.arange(12); HB, ST = .275, (4.35 - .55) / 3; inside_sq = lambda p: pip(SQI, p) & ~(sum(pip(q, p) for q in [KING, *HOLES]) > 0)
cuts = lambda c, lo, hi: np.unique(np.r_[lo, np.concatenate([c + HB + ST * i for i in range(4)]), c[0] - HB, c[0] - HB - ST, c[-1] + HB + ST, hi].round(4))
def bandline(f, a):      # an edge of a band, cut where the stones meet, up to the border of the square
    a = a[(a > a.min() - 1)]; p = np.array([f(v) for v in np.sort(np.r_[a, (a[1:] + a[:-1]) / 2])]); pieces(p, inside_sq, .02)
YS, XS = cuts(BY, -74.48, -24.6), cuts(BX, 98.22, 145.58); YS, XS = YS[(YS > -74.49) & (YS < -23)], XS[(XS > 98.2) & (XS < 145.6)]
for x in BX:
    for s in (-HB, HB): bandline(lambda v, x=x + s: (x, v), YS)
    for y in YS: pieces(A((x - HB, y), (x, y), (x + HB, y)), inside_sq, .02) if abs(((y + 73.4 + 2.175) % 4.35) - 2.175) >= HB - 1e-3 else None
for y in BY:
    for s in (-HB, HB): bandline(lambda v, y=y + s: (v, y), XS)
    for x in XS: pieces(A((x, y - HB), (x, y), (x, y + HB)), inside_sq, .02) if abs(((x - 100.9 + 2.175) % 4.35) - 2.175) >= HB - 1e-3 else None
busy = [np.r_[v, v[:1]] if len(v) > 2 else v for v in V]      # filling points keep away from every line
ns_, ew_ = lambda p: is_road(p) & northsouth(p), lambda p: is_road(p) & ~northsouth(p); far_ = lambda g: lambda p: g(p) & (apart(busy, p, 1.) > .24)
for n in range(int(Y0 / P33) - 1, int(YA / P33) + 1):      # rows of setts: one line about every metre, so that each strip can be shifted
    for r in ROWS:
        if Y0 < n * P33 + r < YA: x = np.arange(48.5, XE, 1.6) + .8 * (r > 0); pieces(np.c_[x, np.full(len(x), n * P33 + r)], far_(ns_), 0)
for n in range(int(-XE / P33) - 1, int(-48 / P33) + 1):
    for r in ROWS: x = -(n * P33 + r); y = np.arange(Y0 + .4, YA, 1.6) + .8 * (r > 0); 48 < x < XE and pieces(np.c_[np.full(len(y), x), y], far_(ew_), 0)
# lines that only carry wear: wheels of the lanes, the dirty strip along the kerbs, drains, oil. After `busy`, so the rows of setts run on through them
for l, _ in LANES:
    for o in (-WHEEL, WHEEL):
        for e in (-.36, 0, .36): pieces(offset(l, o + e, False), is_road, .1)
for q, _, _ in RINGS.values(): pieces(dense(closed(offset(q, -.5)), 1.5), lambda p: is_road(p) & (apart(KLINES, p, 1) > .3))
for x, y in DRAINS: pieces(dense(closed(rect(x - .3, y - .3, x + .9, y + .9)), .6), is_road)
for x, y, r, _ in OIL: q = np.array([(x, y), *((x + r * k * math.cos(t), y + r * k * math.sin(t)) for k, n in ((.5, 5), (1, 8)) for t in np.arange(n) * 2 * math.pi / n + k)]); V.append(q[is_road(q)])
gx, gy = np.meshgrid(np.arange(48.6, XE, 1.25), np.arange(Y0 + .6, YA, 1.25)); g = np.c_[(gx + .6 * (np.arange(gx.shape[0]) % 2)[:, None]).ravel(), gy.ravel()] + rng.uniform(-.2, .2, (gx.size, 2)); g = g[in_dom(g) & ~is_road(g)]; g = g[apart(busy, g, 1.) > .35]; g = g[~(sum(pip(q, g) for q in [KING, *HOLES]) > 0)]; V.append(g)
print('points', n_(), 'lines', len(E), flush=True)
P0 = np.concatenate(V); co, ed, fa, *_ = delaunay_2d_cdt([tuple(p) for p in P0], E, [], 0, 1e-4); co = np.array(co, float); fa = np.array(fa); print('triangulated', len(co), len(fa), flush=True)

# ---------- what each triangle is
T = co[fa]; area = .5 * ((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])); fa[area < 0] = fa[area < 0][:, ::-1]; keep = abs(area) > 1e-7; fa = fa[keep]; T = co[fa]; area = abs(area[keep]); M = T.mean(1); R = np.full(len(fa), 'none', dtype='U9')
road = is_road(M); R[road] = 'sett'
TONE = np.ones((len(fa), 3)); fixed_ = road & (sum(pip(q, M) for q in TRENCH) > 0)
for q, t, _ in RELAID: TONE[road & pip(q, M)] = t
for q in [*TAR, *TRENCH]: R[road & pip(q, M)] = 'asphalt'
TONE[fixed_] = .72
k = np.nonzero(road & (apart([GUTTER], M, 1) < GW / 2))[0]; R[k] = 'gutter'
for i, (c, a, b, *_) in enumerate(WHITE):      # small stones: only triangles near them are asked
    k = np.nonzero((abs(M[:, 0] - c[0] - (a + b)[0] / 2) < abs(a[0]) + abs(b[0]) + .01) & (abs(M[:, 1] - c[1] - (a + b)[1] / 2) < abs(a[1]) + abs(b[1]) + .01))[0]; k = k[pip(QUADS[i], M[k]) & road[k]]; R[k] = 'white'; 
rail = np.zeros(len(M), int) - 1
for i, t in enumerate(TRACKS): d = apart([t], M, 1.); k = road & (d > LIP) & (d < HEAD) & (rail < 0); rail[k] = i; R[k] = 'rail'
for q in (RW, RE): R[pip(q, M)] = 'ramp'
dom = in_dom(M); pav = np.zeros(len(M), bool); kerb = pav.copy()
for a, b in zip(PO, PI): i = pip(b, M); pav |= i; kerb |= pip(a, M) & ~i
lane, lanek = pip(LANE[0], M), pip(LANEO, M); pav &= ~lanek; kerb |= lanek & ~lane; R[pav & dom] = 'calcada'; R[pav & dom & pip(TARUP, M)] = 'tarup'
sq = pip(SQI, M); kerb |= pip(SQ[0], M) & ~sq; R[sq] = 'slab'; fx, fy = ((M[:, 0] - 100.9 + 2.175) % 4.35) - 2.175, ((M[:, 1] + 73.4 + 2.175) % 4.35) - 2.175; onx = (abs(fx) < HB) & (M[:, 0] > 100) & (M[:, 0] < 145); ony = (abs(fy) < HB) & (M[:, 1] < -25) & (M[:, 1] > -74); R[sq & onx] = 'bandx'; R[sq & ony & ~onx] = 'bandy'
ir = np.full(len(M), -1); pc = A(*[i[:2] for i in IRON]); d = np.hypot(M[:, None, 0] - pc[:, 0], M[:, None, 1] - pc[:, 1]); k = sq & (d.min(1) < .15); R[k] = 'lid'; ir[k] = d[k].argmin(1)
for i, (x, y) in enumerate(GRATES): k = (M[:, 0] > x) & (M[:, 0] < x + .6) & (M[:, 1] > y) & (M[:, 1] < y + .6) & (R != 'none'); R[k] = 'grate'; ir[k] = i
for q in [*HOLES, KING, *WALLS.values()]: R[pip(q, M)] = 'none'
R[kerb | ~dom] = 'none'
RAISED = ('calcada', 'tarup', 'slab', 'bandx', 'bandy', 'lid'); raised = np.isin(R, RAISED) | (R == 'grate') & sq

# ---------- wear: one colour a corner, multiplied into the picture
def field(seed, wl, n=22): r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); k = 2 * np.pi / (wl * r.uniform(.7, 1.6, n)); ph = r.uniform(0, 6.283, n); return lambda p: np.cos(p[:, :1] * k * np.cos(a) + p[:, 1:] * k * np.sin(a) + ph).sum(1) * math.sqrt(2 / n)
big, mid, small, hue = field(1, 14), field(2, 4.5), field(3, 1.8), field(4, 9); i = int(np.hypot(*(DOMAIN - (SX1, -104.1)).T).argmin()); WLINES = [np.roll(DOMAIN, -i, 0)[:-2]]; PALE = chaikin(A((92.8, -12.5), (98, -15.5), (106, -18.4), (118, -20.2), (127, -20.4)), 3)      # worn pale way of the buses, photo 93
grip = field(9, 11.); TREES_ = [A((77.7, -52), (77.7, -32)), A((161, -73), (161, -37))]      # rows of trees
def wear(p, what):
    n = .055 * big(p) + .045 * mid(p) + .035 * small(p); h = .012 * hue(p); dk = apart(KLINES, p, 2.); gut = np.exp(-(dk / .28) ** 2) * (.8 + .3 * small(p))
    if what == 'road':
        x, y = p.T; tr = np.minimum(apart(TRACKS, p, 3.), 9); near = np.exp(-(tr / 1.0) ** 2); drive, wheels = np.zeros(len(p)), np.zeros(len(p)); brake = sum(1 - sm(r * .45, r, np.hypot(x - a, y - b)) for a, b, r in BRAKE).clip(0, 1)
        for i, (l, k) in enumerate(LANES):
            s, d = (v[:, 0] for v in along(l, p[:, None], p)); out = np.minimum(s, np.hypot(*np.diff(l, axis=0).T).sum() - s); k = k * sm(-.5, 4, out); drive = np.maximum(drive, k * np.exp(-(d / 1.75) ** 4)); side = np.sign(d); f = grip(np.c_[s, 60. * i + 25 * side]); w = np.exp(-((abs(d) - WHEEL) / .23) ** 2) * k
            wheels = wheels + w * ((1 - brake) * np.clip(-.17 + .30 * f, -.50, .34) - brake * np.clip(.50 + .12 * f, .2, .6))      # darker with rubber, polished paler for a stretch
        silt = np.clip(.88 + .28 * mid(p + 77), .4, 1.4); gut = np.exp(-(dk / .72) ** 2) * silt; under = np.exp(-(apart(TREES_, p, 9) / 4.) ** 2) if len(TREES_) else 0
        v = .70 * (1 + .75 * n) * (1 - .15 * drive) * np.clip(1 + wheels, .38, 1.4) * (1 - .58 * np.minimum(gut, 1.25)) * (1 - .05 * near); warm = h + .075 * near + .035 * (1 - drive) + .10 * gut + .05 * under * (1 - drive)      # away from the wheels the joints hold brown dust, photo 20
        rank = sm(146, 147, x) * sm(153, 152, x) * sm(-74, -70, y) * sm(-24, -28, y) + sm(96, 100, x) * sm(146, 142, x) * sm(-80, -79, y) * sm(-75, -76, y); v = v * (1 - .10 * rank * np.clip(1 + .8 * mid(p[:, ::-1]), 0, 2))
        for a, b, r, k in OIL: d = np.hypot(x - a, y - b); j = d < 1.2 * r; v[j] *= 1 - k * np.exp(-(d[j] / (.62 * r)) ** 4)
        for a, b in DRAINS: d = np.maximum(abs(x - a - .3), abs(y - b - .3)) - .3; j = d < .5; v[j] *= 1 - .42 * np.exp(-(np.maximum(d[j], 0) / .2) ** 2)
        v = v * (1 + .26 * np.exp(-(apart([PALE], p, 3) / .55) ** 2) * np.clip(.8 + .5 * small(p), .2, 1.4))
        return np.clip(np.stack([v * (1 + warm), v, v * (1 - 1.3 * warm)], 1), .05, 1)
    dw = apart(WLINES, p, 2.); foot = np.exp(-(np.maximum(dw - .25, 0) / .35) ** 2); v = (.93 if what == 'pave' else .90) * (1 + n) * (1 - .22 * gut) * (1 - .28 * foot * (.8 + .4 * small(p)))
    if what == 'slab': v = .95 * (1 + .9 * n) * (1 - .12 * np.clip(mid(p + 40) - 1.6, 0, 1)); h = .3 * h
    if what == 'pave': h = h + .045      # a touch warmer: open shade under a blue sky takes the cream out
    return np.clip(np.stack([v * (1 + h), v, v * (1 - 1.8 * h)], 1), .05, 1)

# ---------- materials
def material(name, tex=None, nrm=None, rough=.9, metal=0., orm=None, colour=True):
    m = bpy.data.materials.new('figueira_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; m.use_backface_culling = True
    def img(f, cs): n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(HERE / f'tex_ground/{f}.webp'), check_existing=True); n.image.colorspace_settings.name = cs; return n.outputs[0]
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'wear'; out = at.outputs[0]
    if tex:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; c = [s for s in mx.inputs if s.type == 'RGBA']; nt.links.new(img(tex, 'sRGB'), c[0]); nt.links.new(at.outputs[0], c[1]); out = [s for s in mx.outputs if s.type == 'RGBA'][0]
    nt.links.new(out, b.inputs['Base Color'])
    if nrm: n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'UVMap'; nt.links.new(img(nrm, 'Non-Color'), n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    if orm: s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(img(orm, 'Non-Color'), s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    return m
MAT = dict(sett=material('floor_sett', 'sett_b', 'sett_n', .92), white=material('floor_sett_white', 'white_b', 'white_n', .88), rail=material('floor_sett_rail', 'rail_b', 'rail_n', orm='rail_r'), asphalt=material('floor_asphalt', 'asphalt_b', 'asphalt_n', .93), calcada=material('floor_calcada', 'field_b', 'field_n', .86), slab=material('floor_calcada_slab', 'slab_b', 'slab_n', .82),
           stone=material('floor_calcada_stone', 'stone_b', 'stone_n', .78), iron=material('floor_calcada_iron', 'iron_b', 'iron_n', .6, .4), steps=material('floor_steps', 'stone_b', 'stone_n', .85), walls=material('stone', 'stone_b', 'stone_n', .85), paint=material('paint', None, None, .52, .15), glass=material('glass', None, None, .08))
b = MAT['glass'].node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .32; MAT['glass'].surface_render_method = 'BLENDED'
COLL = bpy.data.collections.new('figueira_ground'); bpy.context.scene.collection.children.link(COLL); FLOOR = []
def build(name, mat, co3, tri, uv, col, floor=True, smooth=True):      # tri (n, 3); uv, col one a corner (n, 3, 2 or 3)
    used, inv = np.unique(tri, return_inverse=True); co3 = np.asarray(co3)[used]; tri = inv.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(co3.tolist(), [], tri.tolist()); mat != 'paint' and me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, np.float32).ravel()); lo, hi = co3[:, :2].min(0), co3[:, :2].max(0)
    if floor: me.uv_layers.new(name='lightmap').data.foreach_set('uv', ((co3[tri][:, :, :2] - lo) / (hi - lo).max()).astype(np.float32).ravel()); FLOOR.append((name, co3, tri))
    c = me.color_attributes.new('wear', 'BYTE_COLOR', 'CORNER'); me.color_attributes.active_color = c; c.data.foreach_set('color', np.concatenate([np.clip(col, 0, 1), np.ones((*np.shape(col)[:2], 1))], 2).astype(np.float32).ravel()); me.materials.append(MAT[mat]); me.shade_smooth() if smooth else me.shade_flat(); me.uv_layers.active_index = 0 if me.uv_layers else -1; ob = bpy.data.objects.new(name, me); COLL.objects.link(ob); return ob
z = zroad(co); zp = zpave(co); ZF = lambda k: np.c_[co, zp if k else z]
def cell(k): return np.stack([k % 4 / 4, .75 - k // 4 / 4], -1)      # lower left corner of worked stone k in its sheet
def stones_uv(u, v, k): return cell(k)[:, None] + np.stack([np.clip(u, 0, 1) / 4, np.clip(v, 0, 1) / 4], -1)

# aprons over the ways out: far/'s own ground begins up to half a metre further out, so our floor goes on 1.5 m at its height, just under it: road, kerb stones and pavement each on their own line
AP = {'sett': [], 'asphalt': [], 'calcada': []}; APSTONE = []      # triangles; quads of kerb stone
for g in GATES:
    ax, s0 = g['ax'], g['s']; xy = lambda s, d: A(s, g['at'] + g['sg'] * d) if ax else A(g['at'] + g['sg'] * d, s); cut_ = [p[1 - ax] for v in RINGS.values() for l in v[:2] for p in l if p[ax] == g['at'] and s0[0] < p[1 - ax] < s0[-1]] + [c for q in (TARUP, *TAR[2:]) for a, b in zip(q, np.roll(q, -1, 0)) if (a[ax] - g['at']) * (b[ax] - g['at']) < 0 and s0[0] < (c := float(a[1 - ax] + (b - a)[1 - ax] * (g['at'] - a[ax]) / (b - a)[ax])) < s0[-1]]; s = np.unique(np.r_[s0[~(abs(s0[:, None] - np.array([*cut_, 1e9])).min(1) < .04)], cut_].round(4)); out = [0, *EDGE['out']]
    hz = lambda kind, v, j: float((zroad if kind == 'road' else zpave)(xy(v, 0)[None])[0]) if j == 0 else float(np.interp(v, s0[g[kind]], g['z'][g[kind], j - 1])) - .015
    was = None
    for a, b in zip(s, s[1:]):
        m = xy((a + b) / 2, -.03)[None]; road_ = bool(is_road(m)[0]); top = not road_ and any(pip(v[0], m)[0] != pip(v[1], m)[0] for v in RINGS.values()); kind = 'road' if road_ else 'pave'; to = 'asphalt' if any(pip(q, m)[0] for q in (TAR if road_ else [TARUP])) else 'sett' if road_ else 'calcada'
        for j in range(3):
            c = np.array([(*xy(v, out[i]), hz(kind, v, i)) for v, i in ((a, j), (b, j), (b, j + 1), (a, j + 1))]); c = c if (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) > 0 else c[::-1]
            if top: APSTONE.append(c)
            else: AP[to] += [c[[0, 1, 2]], c[[0, 2, 3]]]
            if was is not None and was != kind:      # the upright face of the kerb, seen from the road
                c = np.array([(*xy(a, out[j]), hz('road', a, j) - .06), (*xy(a, out[j + 1]), hz('road', a, j + 1) - .06), (*xy(a, out[j + 1]), hz('pave', a, j + 1)), (*xy(a, out[j]), hz('pave', a, j))]); n = np.cross(c[1] - c[0], c[2] - c[0])[1 - ax]; APSTONE.append(c if (n > 0) == road_ else c[::-1])
        was = kind
AP = {k: np.array(v).reshape(-1, 3, 3) for k, v in AP.items()}
# road
k = R == 'sett'; f = fa[k]; p = co[f]; ns = northsouth(M[k]); along_, up_ = np.where(ns[:, None], p[..., 0], p[..., 1]), np.where(ns[:, None], p[..., 1], -p[..., 0]); m = up_.mean(1); n = np.floor(m / P33); strip = (n * 4 + np.searchsorted(ROWS, m - n * P33, 'right') + 4000 * ns + 1000).astype(int); shift = rng.uniform(0, 7.5, 12000)[strip]
wr = wear(co, 'road'); a = AP['sett']; pa = a[..., :2].reshape(-1, 2); na = northsouth(a[..., :2].mean(1))[:, None]
build('floor_sett', 'sett', np.r_[ZF(0), a.reshape(-1, 3)], np.r_[f, len(co) + np.arange(len(pa)).reshape(-1, 3)], np.r_[np.stack([(along_ + shift[:, None]) / 7.5, up_ / P33], -1), np.stack([np.where(na, a[..., 0], a[..., 1]) / 7.5, np.where(na, a[..., 1], -a[..., 0]) / P33], -1)], np.r_[wr[f] * TONE[k][:, None], wear(pa, 'road').reshape(-1, 3, 3)])
k = R == 'asphalt'; k2 = R == 'tarup'; f = np.r_[fa[k], fa[k2]]; zz = np.r_[z[fa[k]], zp[fa[k2]]]; a = AP['asphalt']; pa = np.r_[co[f], a[..., :2]]; build('floor_asphalt', 'asphalt', np.r_[np.c_[co[f].reshape(-1, 2), zz.ravel()], a.reshape(-1, 3)], np.arange(len(pa) * 3).reshape(-1, 3), pa / 3.4, np.clip(wear(pa.reshape(-1, 2), 'road').reshape(-1, 3, 3).mean(-1, keepdims=True) * 1.35 * np.r_[TONE[k], np.ones((len(pa) - k.sum(), 3))][:, None], 0, 1))
k = np.nonzero(R == 'ramp')[0]; f = fa[k]; zr = np.c_[co, z]; w = np.unique(f); zr[w, 2] = zramp(co[w]); build('floor_ramp', 'sett', zr, f, np.stack([co[f][..., 0] / 7.5, co[f][..., 1] / P33], -1), wr[f] * .9)
k = np.nonzero(R == 'white')[0]; f = fa[k]; own = np.full(len(k), -1)
for i, q in enumerate(QUADS): c = q.mean(0); j = np.nonzero((abs(M[k] - c) < np.ptp(q, axis=0) / 2 + .01).all(1))[0]; own[j[pip(q, M[k][j])]] = i
assert (own >= 0).all(); C = np.array([w[0] for w in WHITE])[own]; Aa, Bb = (np.array([w[i] for w in WHITE])[own] for i in (1, 2)); nu, nv, r0, r1 = (np.array([w[i] for w in WHITE])[own] for i in (3, 4, 5, 6)); q = co[f] - C[:, None]; u = (q * Aa[:, None]).sum(2) / (Aa ** 2).sum(1)[:, None]; v = (q * Bb[:, None]).sum(2) / (Bb ** 2).sum(1)[:, None]
build('floor_white', 'white', ZF(0), f, np.stack([(u * nu[:, None] + r0[:, None]) / 8, (v * nv[:, None] + r1[:, None]) / 8], -1), np.clip(wr[f] * 1.4 * (1 + .1 * small(M[k]))[:, None, None], 0, 1))
fs, us, cs = [], [], []
for i, t in enumerate(TRACKS): k = rail == i; k &= R == 'rail'; f = fa[k]; s, d = along(t, co[f], M[k]); fs.append(f); us.append(np.stack([(HEAD - abs(d)) / (HEAD - LIP), s], -1)); cs.append(np.full((*f.shape, 3), .95))
build('floor_rail', 'rail', ZF(0), np.concatenate(fs), np.concatenate(us), np.concatenate(cs))

# pavement, slabs, gutter
wp = wear(co, 'pave'); k = R == 'calcada'; f = fa[k]; a, b = field(7, 3.), field(8, 3.); c = AP['calcada'].reshape(-1, 3); cx = np.r_[co, c[:, :2]]; f = np.r_[f, len(co) + np.arange(len(c)).reshape(-1, 3)]; build('floor_calcada', 'calcada', np.r_[ZF(1), c], f, np.stack([(cx[:, 0] + .03 * a(cx)) / 7.2, (cx[:, 1] + .03 * b(cx)) / 7.2], -1)[f], np.r_[wp, wear(c[:, :2], 'pave')][f])
ws = wear(co, 'slab'); k, g = R == 'slab', R == 'gutter'; f, h = fa[k], fa[g]; r = co[f]; s, d = along(GUTTER, co[h], M[g]); build('floor_slab', 'slab', np.r_[ZF(1), ZF(0)], np.r_[f, h + len(co)], np.r_[np.stack([(r[..., 0] + r[..., 1]) / 5.0912, (r[..., 1] - r[..., 0]) / 5.0912], -1), np.stack([s / 3.6, (d + GW / 2) / 3.6], -1)], np.r_[ws[f], np.clip(ws[h] * .60, 0, 1)])
# bands: every stone its own piece of the sheet
S_co, S_f, S_uv, S_c = [ZF(1)], [], [], []; base = len(co)
def place(v, c):      # number of the stone along a band and the place on it: crossings are squares of .55, three stones between them
    t = (v - c + HB) / 4.35; n = np.floor(t); r = (t - n) * 4.35; return n, r
for what, ax in (('bandx', 1), ('bandy', 0)):
    k = np.nonzero(R == what)[0]; f = fa[k]; c0 = (100.9, -73.4)[ax]; n, r = place(M[k][:, ax], c0); j = np.where(r < 2 * HB, 0, 1 + np.minimum((r - 2 * HB) // ST, 2)).astype(int); s0 = c0 - HB + n * 4.35 + np.where(j == 0, 0, 2 * HB + (j - 1) * ST); ln = np.where(j == 0, 2 * HB, ST); o0 = (100.9, -73.4)[1 - ax]; row = np.round((M[k][:, 1 - ax] - o0) / 4.35); u = (co[f][..., ax] - s0[:, None]) / ln[:, None]; v = (co[f][..., 1 - ax] - (o0 + row * 4.35 - HB)[:, None]) / (2 * HB)
    idn = ((n + 50) * 4 + j + 997 * (row + 5) + 7919 * ax).astype(int) % 20000; r_ = np.random.default_rng(5); pinks = r_.random(20000) < np.where(r_.random(20000) < .6, .10, .42); kk = np.where(pinks, r_.integers(6, 11, 20000), r_.integers(0, 6, 20000))[idn]; tone = r_.uniform(.94, 1.2, 20000)[idn]; S_f.append(f); S_uv.append(stones_uv(u, v, kk)); S_c.append(np.clip(ws[f] * tone[:, None, None], 0, 1))
def quads(q, uv, col): global base; q = np.asarray(q, float).reshape(-1, 4, 3); n = len(q); S_co.append(q.reshape(-1, 3)); i = base + 4 * np.arange(n)[:, None]; S_f.append(np.concatenate([i + [0, 1, 2], i + [0, 2, 3]])); uv = np.asarray(uv); col = np.asarray(col); S_uv.append(np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])); S_c.append(np.concatenate([col[:, [0, 1, 2]], col[:, [0, 2, 3]]])); base += 4 * n
KERBSEG = []
for name, (p, i, kd) in RINGS.items():      # kerb stones: an upright face and a top, one stone an edge
    q, j = np.roll(p, -1, 0), np.roll(i, -1, 0); k = np.array([d == 'kerb' for d in kd]) & in_dom((p + q) / 2 * .98 + (i + j) / 2 * .02); p, q, i, j = p[k], q[k], i[k], j[k]; KERBSEG += [(name, a, b) for a, b in zip(p, q)] + [(name, a, b) for a, b in zip(i, j)]; n = len(p); up3 = lambda a: np.c_[a, zpave(a)]; lo3 = lambda a: np.c_[a, zroad(a) - .06]
    kk = rng.integers(11, 16, n) if name != 'square' else np.where(rng.random(n) < .3, rng.integers(6, 11, n), rng.integers(0, 6, n)); t = rng.uniform(.80, 1.02, n)[:, None, None] * (1 if name != 'square' else 1.04); one = np.ones((n, 1)); uv = lambda v0, v1: stones_uv(one * [0, 1, 1, 0], one * [v0, v0, v1, v1], kk); flip = rng.random(n) < .5
    top = np.stack([up3(p), up3(q), up3(j), up3(i)], 1); face = np.stack([lo3(p), lo3(q), up3(q), up3(p)], 1); quads(top, uv(.02, .98), np.ones((n, 4, 3)) * t * np.array([.93, .93, .97, .97])[:, None]); quads(face, uv(.08, .5), np.ones((n, 4, 3)) * t * np.array([.55, .55, .95, .95])[:, None])
if APSTONE: n = len(APSTONE); one = np.ones((n, 1)); quads(np.array(APSTONE), stones_uv(one * [0, 1, 1, 0], one * [.02, .02, .98, .98], rng.integers(11, 16, n)), np.ones((n, 4, 3)) * .86)
# king's terrace: border stones, pinkish slabs in broken rows, one step down all round
x0, y0, x1, y1 = 101, -69, 118.3, -51.6; q, cc, dd = [], [], []
def slab(a, b, c, d, pale): q.append([(a, b), (c, b), (c, d), (a, d)] if c - a >= d - b else [(c, b), (c, d), (a, d), (a, b)]); cc.append(rng.integers(0, 6) if rng.random() < pale else rng.integers(6, 11)); dd.append(rng.uniform(.84, 1.08))
for e in np.arange(12): L = (x1 - x0) / 12; slab(x0 + e * L, y0, x0 + (e + 1) * L, y0 + .42, .8); slab(x0 + e * L, y1 - .42, x0 + (e + 1) * L, y1, .8); L = (y1 - y0 - .84) / 12; slab(x0, y0 + .42 + e * L, x0 + .42, y0 + .42 + (e + 1) * L, .8); slab(x1 - .42, y0 + .42 + e * L, x1, y0 + .42 + (e + 1) * L, .8)
rows = 26; h = (y1 - y0 - .84) / rows
for r in range(rows):
    x = x0 + .42; end = x1 - .42
    while x < end - 1e-6: L = rng.uniform(.75, 1.25); L = end - x if end - x - L < .5 else L; slab(x, y0 + .42 + r * h, x + L, y0 + .42 + (r + 1) * h, .38); x += L
q = np.array(q); n = len(q); one = np.ones((n, 1)); quads(np.concatenate([q, zking(q)[..., None]], 2), stones_uv(one * [0, 1, 1, 0], one * [0, 0, 1, 1], np.array(cc)), np.clip(np.array(dd)[:, None, None] * wear(q.reshape(-1, 2), 'slab').reshape(n, 4, 3) * 1.02, 0, 1))
q = np.concatenate([np.stack([l[:-1], l[1:]], 1) for l in (dense([a, b], 1.44) for a, b in zip(KING, np.roll(KING, -1, 0)))]); n = len(q); a, b = q[:, 0], q[:, 1]; quads(np.stack([np.c_[a, zpave(a) - .08], np.c_[b, zpave(b) - .08], np.c_[b, zking(b)], np.c_[a, zking(a)]], 1), stones_uv(np.ones((n, 1)) * [0, 1, 1, 0], np.ones((n, 1)) * [0, 0, 1, 1], rng.integers(0, 6, n)), np.ones((n, 4, 3)) * rng.uniform(.72, .95, n)[:, None, None] * np.array([.7, .7, 1, 1])[:, None])
build('floor_stone', 'stone', np.concatenate(S_co), np.concatenate(S_f), np.concatenate(S_uv), np.concatenate(S_c)); bpy.data.objects['floor_stone'].data.shade_flat()
k, g = np.nonzero(R == 'lid')[0], np.nonzero(R == 'grate')[0]; f, h = fa[k], fa[g]; q = co[f] - pc[ir[k]][:, None]; w = co[h] - np.array(GRATES)[ir[g]][:, None]; w = w / .6; hz = np.where(sq[g], len(co), 0)[:, None]
build('floor_iron', 'iron', np.r_[ZF(0), ZF(1)], np.r_[f + len(co), h + hz], np.r_[np.stack([(q[..., 0] / .30 + .5) / 2, q[..., 1] / .30 + .5], -1), np.stack([.5 + np.clip(w[..., 0], .004, .996) / 2, w[..., 1]], -1)], np.full((len(f) + len(h), 3, 3), .95))

exec(compile((HERE / 'ground_things.py').read_text(), 'ground_things.py', 'exec'))      # stairs, walls, rails, poles, wires, lists

# ---------- checks: nothing missing, kerbs unbroken, every way out walkable
want = abs(.5 * (DOMAIN[:, 0] * np.roll(DOMAIN[:, 1], -1) - np.roll(DOMAIN[:, 0], -1) * DOMAIN[:, 1]).sum()); none = area[(R == 'none') & dom & ~kerb].sum(); hole = sum(abs(.5 * (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()) for q in [*HOLES, KING, *WALLS.values()]); print(f'floor {want:.0f} m2, triangles cover {area[dom].sum():.1f}, left open {none:.1f} for stairs, pits and terrace ({hole:.1f})'); assert abs(area[dom].sum() - want) < 1 and abs(none - hole) < 1
key = {tuple(np.round(p, 3)): i for i, p in enumerate(co)}; have = {tuple(sorted(e)) for e in np.r_[fa[:, :2], fa[:, 1:], fa[:, [2, 0]]].tolist()}; split = [(n, a.round(2).tolist()) for n, a, b in KERBSEG if tuple(sorted((key.get(tuple(np.round(a, 3)), -1), key.get(tuple(np.round(b, 3)), -2)))) not in have]; print('kerb edges', len(KERBSEG), 'cut by another line:', len(split), split[:12])
WAYS = dict(Betesga=[(108, -79), (84, -95), (70, -97), (48.03, -96.5)], Betesga_pavement=[(90, -80), (80, -86), (66, -92), (48.03, -91.6)], Amparo=[(96, -14), (85, -8), (71, -2), (48.03, -1)], Antao_de_Almada=[(96, -14), (85, -8), (74.5, 2), (74.9, 15.45)], Dom_Duarte=[(160, -18), (176, -11), (180, 0), (180, 13.45)], Joao_das_Regras=[(160, -18), (172, -14), (186, -8.5), (199.4, -8.8)], Condes_de_Monsanto=[(155, -86), (158, -93), (180, -97), (199.4, -98.5)],
            Fanqueiros=[(158, -93), (180, -97), (180, -117.95)], Douradores=[(141, -80), (146, -90), (145.5, -100), (145.5, -117.95)], Prata=[(108, -79), (110, -92), (109.5, SY + .02)], Correeiros=[(95, -90), (80, -99), (73, -103), (72.8, -117.95)], pavement_south=[(118, -101), (140, -101), (168, -101), (173, -102.5), (175.4, -104.2), (175.4, -107), (175.3, -117.9)], pavement_east=[(182, -93), (182.5, -60), (181, -30), (184.5, -6), (184.9, 13.4)], square=[(99, -40), (125, -45), (145, -30), (150, -20)])
tv, tf, n = [], [], 0
for _, c, t in FLOOR: tv.append(c); tf.append(t + n); n += len(c)
TREE = BVHTree.FromPolygons(np.concatenate(tv).tolist(), np.concatenate(tf).tolist()); failed = []
def ground(x, y): h = TREE.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1))); return h[0].z if h[0] else None
for name, w in WAYS.items():
    p = dense(np.r_[[(125, -46), (112, -47), (99.5, -47)] if w[0][0] < 100 else [(125, -46), (128, -62), (128, -76)], w], .05) if name != 'square' and 'pavement' not in name else dense(w, .05); h = [ground(*q) for q in p]; lost = [q.round(2).tolist() for q, v in zip(p, h) if v is None]; jump = [(p[i].round(2).tolist(), round(abs(h[i + 5] - h[i]), 3)) for i in range(len(p) - 5) if h[i] is not None and h[i + 5] is not None and abs(h[i + 5] - h[i]) > .13]; print(f'way {name:20} {len(p) * .05:5.0f} m  end z {h[-1] if h[-1] is None else round(h[-1], 3)}  holes {len(lost)} {lost[:3]}  jumps {len(jump)} {jump[:3]}'); failed += [name] if lost or jump else []
print('seam x 48:', {f'{y}': round(ground(48.01, y), 3) for y in (3, 0, -4.5, -90.5, -93, -93.8, -96.5, -99.2, -99.9, -102.3)}); print('seam y', SY, 'ours minus street, mm:', [round(1000 * (ground(x, SY + .005) - meet(x, SY, 0., 104.6 < x < 115.3))) for x in (94, 100, 104, 105, 109, 115, 116, 120, 125)]); print('WALK', 'FAILED ' + ', '.join(failed) if failed else 'OK')

# ---------- light floor, save
exec(compile((HERE / 'ground_light.py').read_text(), 'ground_light.py', 'exec')); LTREE_ways = [(n, sum(LTREE.ray_cast(Vector((*q, 9)), Vector((0, 0, -1)))[0] is None for q in dense(w, .05))) for n, w in WAYS.items()]; print('light floor, holes on the ways:', LTREE_ways); lost_, far_apart = compare(TREE, LTREE); save_light()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ground.blend'), relative_remap=True); bpy.ops.export_scene.gltf(filepath=str(HERE / 'ground.glb'), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_attributes=False, export_animations=False)
def slim(f):      # Blender writes corner colours as three floats and the lightmap place as two: one byte and two bytes a number do. Saves 1 MB
    b = f.read_bytes(); n = int.from_bytes(b[12:16], 'little'); j = json.loads(b[20:20 + n]); data = b[28 + n:]; views = [data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]
    for a, kind in {(p['attributes'][k], k) for m in j['meshes'] for p in m['primitives'] for k in ('COLOR_0', 'TEXCOORD_1') if k in p['attributes']}:
        c = j['accessors'][a]; assert c['componentType'] == 5126 and not c.get('byteOffset') and 'byteStride' not in j['bufferViews'][c['bufferView']] and sum(q.get('bufferView') == c['bufferView'] for q in j['accessors']) == 1, (kind, c); v = np.frombuffer(views[c['bufferView']], '<f4').reshape(c['count'], -1); assert v.min() > -1e-4 and v.max() < 1 + 1e-4, (kind, v.min(), v.max())
        if kind == 'COLOR_0': v = np.c_[v[:, :3], np.ones(len(v))]; c.update(componentType=5121, type='VEC4'); v = np.rint(v.clip(0, 1) * 255).astype('u1')
        else: c.update(componentType=5123); v = np.rint(v.clip(0, 1) * 65535).astype('<u2')
        c['normalized'] = True; c.pop('min', 0); c.pop('max', 0); views[c['bufferView']] = v.tobytes()
    out = b''
    for v, d in zip(j['bufferViews'], views): v['byteOffset'], v['byteLength'] = len(out), len(d); out += d + bytes(-len(d) % 4)
    j['buffers'][0]['byteLength'] = len(out); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); f.write_bytes(b'glTF' + (2).to_bytes(4, 'little') + (28 + len(t) + len(out)).to_bytes(4, 'little') + len(t).to_bytes(4, 'little') + b'JSON' + t + len(out).to_bytes(4, 'little') + b'BIN\0' + out)
slim(HERE / 'ground.glb')
tri = {ob.name: len(ob.data.loop_triangles) or ob.data.calc_loop_triangles() or len(ob.data.loop_triangles) for ob in COLL.objects}; mb = (HERE / 'ground.glb').stat().st_size / 1e6; print(tri); print('TOTAL', sum(tri.values()), 'triangles', len(tri), 'draw calls', round(mb, 2), 'MB'); assert sum(tri.values()) < 200000 and mb < 8 and len(tri) <= 40 and not failed and not any(n for _, n in LTREE_ways) and lost_ < 40 and far_apart < .02
