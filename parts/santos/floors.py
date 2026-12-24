# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of the whole place -> cache/floors.npz (one net: T triangles, K zone; kerbs; skirt), cache/plan.png.     ./run.sh floors.py
Shapes of roads and pavements come from the loaded simple city (so they run on over our border), heights from the laser, within 4 m of a land border from the loaded tiles."""
import functools, importlib.util, json, sys
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from study import HERE, ROOT, X0, X1, Y0, Y1, at, scan
import kit, outline, quay
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
river = _load('river_kit', ROOT / 'parts/alcantara/kit.py'); tiles = _load('city_tiles', ROOT / 'parts/cais_do_sodre/tiles.py')      # river_kit: ground net, rails, fence, mast (Alcântara session)
T5 = ROOT / 'parts/alcantara/tex'; pic = lambda n: (T5 / f'{n}_b.webp', T5 / f'{n}_n.webp')      # small copies, shared pictures of the riverside
kit.MATS.update(floor_road=((1, 1, 1), .93, *pic('asphalt'), 4), floor_paving=((1, 1, 1), .85, HERE / 'tex/cubes5_c.webp', HERE / 'tex/cubes5_n.webp', 3), coping5=((1, 1, 1), .8, HERE / 'tex/coping5_c.webp', HERE / 'tex/coping5_n.webp', 2.6), floor_sett=((1, 1, 1), .8, *pic('cobble'), 3.), floor_yard=((1, 1, 1), .92, *pic('concrete'), 4), floor_green=((1, 1, 1), .95, pic('grass')[0], None, 7.3), floor_gravel=((1, 1, 1), .95, pic('gravel')[0], None, 2.4), floor_track=((1, 1, 1), .95, *pic('track'), 1), floor_bank=((1, 1, 1), .85, *pic('bank'), 4.2),
    fence=((1, 1, 1), .6, T5 / 'fence_b.webp', None, 1, 'both', .35), wallplain=((1, 1, 1), .9, *pic('concrete'), 4), steel=((1, 1, 1), .5, None, None, 1))
KINDS = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; O = json.loads((HERE / 'data/osm.json').read_text()); WAY = {w['id']: w for w in O['ways']}; OUT = Polygon(json.loads((HERE / 'data/outline.json').read_text()))
L = quay.edge(); BAND = 18.      # quay.py's own strip along the straight quay
RAISED = dict(paving=.12, square=.12, green=.14, path=.02, sett=.0, yard=.05, ballast=-.12); WATER = LineString([(-1604, -542), (-1262, -574.3), (-1098, -587), (-1070.4, -611), (-1066.9, -614.5), (-1031.2, -635), (-1008, -668), (-943, -729), (-918.5, -750.6)])
SLOPE = [((-1021.2, -624.7), (-1030.9, -634.2)), ((-995.42, -650.96), (-1005.1, -660.6)), ((-989.34, -656.93), (-999.2, -666.4)), ((-933.51, -714.23), (-943.1, -723.6)), ((-931.25, -716.58), (-941.0, -726.0)), ((-908.56, -739.75), (-918.3, -749.4))]      # top and foot
RAIL = [w for w in O['ways'] if w['tags'].get('railway') == 'rail' and OUT.intersects(LineString(w['p']))]; TRAM = [w for w in O['ways'] if w['tags'].get('railway') == 'tram' and OUT.intersects(LineString(w['p']))]
WHOLE = {i: Polygon(WAY[i]['p']).buffer(0) for i in (98434729, 1101397915)}; PLATFORM = {i: WHOLE[i].intersection(box(x, -500, -1300, -300)) for i, x in ((98434729, -1600.5), (1101397915, -1592.5))}      # both run on 100 m over Rocha's ground, whose fence stands there: cut square before the border
HOUSE = {w['id']: Polygon(w['p']).buffer(0) for w in O['ways'] if 'building' in w['tags'] and w['closed'] and w['tags']['building'] != 'roof' and OUT.contains(Polygon(w['p']).buffer(0).representative_point())}; HOUSE |= {int(k): Polygon(v).buffer(0) for k, v in json.loads((HERE / 'data/extra.json').read_text()).items()}
PITS = [(-1062, -492, -968, -392), (-935, -500, -885, -440), (-1345, -545, -1262, -500), (-1346, -346, -1329, -320), (-1317, -347, -1307, -328), (-1340, -492, -1322, -455)]      # sunken courts, car park ramps, halls: laid flat
FENCE = Polygon(WAY[996203678]['p']).buffer(0)      # round the monument on Praça Dom Luís: laid flat at -6.15, its foot
ROOFS = unary_union([Polygon(w['p']).buffer(0) for w in O['ways'] if 'building' in w['tags'] and w['closed'] and len(w['p']) > 3] + list(HOUSE.values()))
@functools.cache
def field():      # laser ground without what stands on it: under roofs, bridges and piles the height comes from the streets round them
    from scipy.ndimage import gaussian_filter, grey_opening, median_filter
    g = scan('ground').astype(float); x, y = np.meshgrid(np.arange(X0, X1 + .1), np.arange(Y0, Y1 + .1)); land = OUT.buffer(6).difference(Polygon([*WATER.coords, (-900, -800), (-1604, -800)]).buffer(3.5)); ok = shapely.contains_xy(land, x.ravel(), y.ravel()).reshape(x.shape) & np.isfinite(g) & (g > -8.3)
    ok &= ~shapely.contains_xy(unary_union([ROOFS.buffer(1.5)] + [p.buffer(1.5) for p in WHOLE.values()] + [box(*b) for b in PITS] + outline.flat()), x, y)
    for r, up in ((41, .9), (21, .5)): low = grey_opening(np.where(ok, g, fill(g, ok)), size=(r, r)); ok &= g < low + up      # narrower than r metres and higher than up: no ground
    return gaussian_filter(median_filter(fill(g, ok), 5), 1.8)
def fill(g, ok):      # smooth over the gaps, from near first, then from ever wider round them
    from scipy.ndimage import gaussian_filter
    out, w = np.where(ok, g, 0.), ok.astype(float); done = ok.copy()
    for s in (2, 5, 12, 30, 80): v, k = gaussian_filter(np.where(ok, g, 0.), s), gaussian_filter(w, s); n = ~done & (k > .08); out[n] = v[n]/k[n]; done |= n
    out[~done] = np.median(g[ok]); return out
def band(x, y, L=L):      # metres from the quay edge, along it; only where the straight quay runs: past its ends the strip fades out within 8 m
    p = np.c_[np.ravel(x), np.ravel(y)].astype(float); best = np.full(len(p), 1e9); side = np.zeros(len(p)); out = best.copy(); s = np.zeros(len(p))
    for a, d, l, s0 in zip(L.p[:, :2], L.d, L.l, L.s):
        q = p - a; t = np.clip(q@d, 0, l); o = q@np.array([-d[1], d[0]]); e = np.hypot(q@d - t, o); n = (e < best - 1e-9) | ((e < best + 1e-9) & (np.abs(o) > np.abs(side))); past = np.where((s0 + t <= 0) | (s0 + t >= L.L - 1e-6), np.abs(q@d - t), 0)
        best[n], side[n], s[n] = e[n], o[n], s0 + t[n]; out[n] = np.where(past > .01, np.maximum(o, BAND + past), np.where(o < 0, -e, e))[n]      # at a bend the nearest point is the corner: real distance, side by the edge it lies further from
    return out, s
CORNER = [(-1098, -587), (-1070.4, -611), (-1066.9, -614.5), (-1058.7, -606.8), (-1031.2, -635), (-1021.5, -625.2)]
@functools.cache
def bent():      # the quay round the restaurant corner, its top from the ground 5 m behind it
    l = quay.Line(np.c_[CORNER, np.zeros(6)]); s = np.union1d(quay.steps(0, l.L, 6), l.s); z = at(field(), *l(s, 5.)[:, :2].T); z[0] = L.p[-1, 2]; return quay.Line(np.c_[l(s)[:, :2], np.convolve(np.pad(z, 2, 'edge'), np.ones(5)/5, 'valid')])
_R = json.loads((ROOT / 'parts/vehicles/rail.json').read_text()); _UP = LineString(np.array(_R['up'])[:, :2]); TRACKS = unary_union([LineString(w['p']) for w in RAIL])
def bed(x, y): return np.interp(shapely.line_locate_point(_UP, shapely.points(x, y)), np.arange(len(_R['z']['up']))*20., _R['z']['up']) - .2      # ground under the ballast, shared by all riverside places and the train (parts/vehicles/track.py)
def H(x, y):
    x, y = np.ravel(x).astype(float), np.ravel(y).astype(float); h = at(field(), x, y); o, s = band(x, y); k = np.clip((o - BAND)/8, 0, 1); h = h*k + np.interp(s, L.s, L.p[:, 2])*(1 - k); B = bent(); o, s = band(x, y, B); d = shapely.distance(LineString(B.p[:, :2]), shapely.points(x, y)); k = np.clip((d - 3)/9, 0, 1); h = h*k + np.interp(s, B.s, B.p[:, 2])*(1 - k); k = np.clip((shapely.distance(FENCE, shapely.points(x, y)) - .3)/7, 0, 1); h = h*k - (6.15 + RAISED['green'])*(1 - k); k = np.clip((shapely.distance(TRACKS, shapely.points(x, y)) - 2.4)/2.2, 0, 1); return h*k + bed(x, y)*(1 - k)
def zones():
    X, K, *_ = tiles.read(OUT.buffer(8).bounds); a = np.abs(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2])/2; k = a > 1e-3; X, K = X[k], K[k]; c = X.mean(1); k = shapely.contains_xy(OUT.buffer(8), c[:, 0], c[:, 1]); X, K = X[k], K[k]; P = shapely.polygons(X[:, :, :2])
    kind = {n: shapely.union_all(P[K == i], grid_size=.01) for i, n in enumerate(KINDS) if (K == i).any()}; u = lambda *n: unary_union([kind[q] for q in n if q in kind]); strip = lambda ws, r: unary_union([LineString(w['p']).buffer(r, cap_style='flat') for w in ws])
    z = dict(house=unary_union([p.intersection(p.simplify(.4)) for i, p in HOUSE.items() if i != 1286260824] + list(PLATFORM.values())), ballast=u('rail', 'ballast').buffer(1.2).buffer(-1.0).union(strip(RAIL, 2.3)), road=u('asphalt', 'tram', 'lane').buffer(.02), sett=u('sett', 'tram_up'), paving=u('pavement', 'steps', 'stone'), square=u('square').union(Polygon(WAY[1286260824]['p'])), green=u('green'), path=u('path')); z = {n: g.union(FENCE) if n == 'green' else g.difference(FENCE) for n, g in z.items()}; left = ours().difference(quayland()); out = {}
    for n, g in z.items(): g = shapely.set_precision(g.intersection(left), .01); g = unary_union([q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .4]); out[n] = g; left = left.difference(g)
    out['yard'] = left; return out, X
def shore(): return LineString([*map(tuple, L.p[:, :2]), *CORNER[1:]])      # front edge of all our upright quays, west to east, land on the left
def sea(): l = shore(); return l.buffer(-14, single_sided=True, join_style='mitre').union(l.buffer(.45, cap_style='flat', join_style='mitre'))      # nothing is paved here: water, and the front half of the coping
def ours():      # the ground we lay: our outline, but up to the coping and not over it (the outline follows the simple city's triangles there)
    return unary_union([OUT, LineString(CORNER).buffer(9, single_sided=True, join_style='mitre')]).difference(sea())
def quayland():      # what quay.py and slope() lay themselves
    s = np.arange(-1, L.L + .6, .5).clip(0, L.L); a = L(np.unique(s), -8.)[:, :2]; b = L(np.unique(s), BAND)[:, :2]; return Polygon([*a, *b[::-1]]).buffer(0).union(slope_area())
def slope_area(): p = SLOPE; return Polygon([p[0][0], p[-1][0], *[(q[1][0] - 6, q[1][1] - 6) for q in (p[-1], p[0])]]).union(Polygon([(-1031, -634), (-1019.17, -626.69), (-1025, -650)]))
def main():
    Z, X = zones(); land = unary_union([g for g in Z.values()]).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre'); land = max(getattr(land, 'geoms', [land]), key=lambda q: q.area); land = Polygon(land.exterior); res, _ = river.ground(Z, land, H, lambda k, x, y: np.full(len(x), RAISED.get(k, 0.)), 26.)
    line = OUT.exterior.difference(unary_union([WATER.buffer(2.5), LineString(CORNER).buffer(6)])); T = np.concatenate(list(res.values())); K = np.concatenate([np.full(len(t), k) for k, t in res.items()])
    q = T.reshape(-1, 3); B, dz = rim(line, Z, X); d, i = B.query(q[:, :2], 24); w = 1/(d + .02)**3; v = (dz[i]*w).sum(1)/w.sum(1); on = ((shapely.distance(TRACKS, shapely.points(q[:, :2])) - 2.4)/2.2).clip(0, 1)*((shapely.distance(FENCE, shapely.points(q[:, :2])) - .3)/3).clip(0, 1); q[:, 2] += on*v*(1 - d[:, 0]/np.clip(np.abs(v)*10, 8, 20)).clip(0, 1); print('border: tiles against ours, metres', np.percentile(np.abs(dz), [50, 95, 100]).round(2))
    k = kerbs(T); T = np.concatenate([T, k]); K = np.r_[K, np.full(len(k), 'kerb')]
    # skirt under our own edge along the border: half a metre down, and up to the simple city where that lies higher
    _, (a, b, z) = pairs(T[K != 'kerb']); k = (shapely.distance(line, shapely.points((a + b)/2)) < .3) & (np.hypot(*(b - a).T) > .02); a, b, z = a[k], b[k], z[k]; e = []
    for p, q, (zp, zq), tp, tq in zip(a, b, z, tiles.heights(X, a), tiles.heights(X, b)):
        up = lambda own, t: max(own, t - .01) if np.isfinite(t) and t - own < 1 else own; A, B, C, D = (*p, up(zp, tp)), (*q, up(zq, tq)), (*q, zq - .5), (*p, zp - .5); e += [[C, B, A], [D, C, A]] + ([[A, B, C], [A, C, D]] if A[2] > zp or B[2] > zq else [])      # the inner side only where it stands above our ground
    T = np.concatenate([T, np.array(e)]); K = np.r_[K, np.full(len(e), 'skirt')]; np.savez_compressed(HERE / 'cache/floors.npz', T=T.astype('f4'), K=K); print({k: (int((K == k).sum()), round(Z[k].area) if k in Z else 0) for k in dict.fromkeys(K)}, 'land', round(land.area), 'm2')
def pairs(T):      # inner edges of the net: ends a, b (n, 2) and their heights on the left and on the right triangle; and the edges with one triangle only
    q = np.round(T[:, :, :2], 2); a = q.reshape(-1, 2); b = np.roll(q, -1, 1).reshape(-1, 2); za = T[:, :, 2].ravel(); zb = np.roll(T[:, :, 2], -1, 1).ravel(); _, i = np.unique(np.r_[a, b], axis=0, return_inverse=True); i = i.ravel(); u, v = i[:len(a)], i[len(a):]; N = i.max() + 1
    key, back = u*N + v, v*N + u; o = np.argsort(key); j = o[np.searchsorted(key[o], back).clip(0, len(o) - 1)]; two = key[j] == back; k = two & (u < v); return (a[k], b[k], np.c_[za, zb][k], np.c_[zb, za][j[k]]), (a[~two], b[~two], np.c_[za, zb][~two])
def kerbs(T):      # an upright face wherever two triangles meet at different heights, looking to the lower one
    (a, b, l, r), _ = pairs(T); out = []
    for lo, hi, p, q, flip in ((l, r, b, a, 1), (r, l, a, b, 0)):      # lower on the left of a -> b: seen from there b, a
        k = ((hi - lo) > .004).any(1); lo, hi, p, q = lo[k], np.maximum(hi, lo)[k], p[k], q[k]
        if flip: lo, hi = lo[:, ::-1], hi[:, ::-1]
        A, B, C, D = np.c_[p, lo[:, 0]], np.c_[q, lo[:, 1]], np.c_[q, hi[:, 1]], np.c_[p, hi[:, 0]]; out += [np.stack([A, B, C], 1), np.stack([A, C, D], 1)]
    t = np.concatenate(out); return t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-5]
def rim(line, Z, X):      # along the land border, every metre: what the simple city lies higher than our ground there; under its houses taken from beside them
    from scipy.ndimage import median_filter
    from scipy.spatial import cKDTree
    roofs = unary_union([Polygon(r) for r in json.loads((HERE / 'data/kept_houses.json').read_text())]); P, D = [], []; pre = [(shapely.prepare(g := z.buffer(.05)), g, RAISED.get(k, 0.))[1:] for k, z in Z.items()]
    for l in river.lines(shapely.line_merge(line) if hasattr(line, 'geoms') else line):
        t = np.arange(0, l.length, 1.); p = shapely.get_coordinates(shapely.line_interpolate_point(l, t)); up = np.zeros(len(p))
        for g, u in pre: up[shapely.contains_xy(g, *p.T)] = u
        v = tiles.heights(X, p) - H(*p.T) - up; ok = np.isfinite(v) & ~shapely.contains_xy(roofs, *p.T)
        if ok.sum() > 2: v = np.interp(t, t[ok], v[ok]); P.append(p); D.append(np.convolve(np.pad(median_filter(v, 5, mode='nearest'), 1, 'edge'), np.ones(3)/3, 'valid'))
    P, D = np.concatenate(P), np.concatenate(D); L_ = np.array(json.loads((HERE / 'data/line.json').read_text())); d, i = cKDTree(L_[:, :2]).query(P); k = d < 1; D[k] = L_[i[k], 2]      # where Rocha and Cais do Sodré begin the heights stay as agreed (23 December, 14:33), whatever the simple city under them does
    return cKDTree(P), D
def north(x, y):      # on the town side of the railway
    P = np.array(WAY[478296897]['p']); P = P[np.argsort(P[:, 0])]; return np.asarray(y) > np.interp(x, P[:, 0], P[:, 1])
def floor():
    f = np.load(HERE / 'cache/floors.npz'); return f['T'].astype(float), f['K']
@functools.cache
def _up(): T, K = floor(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = (n[:, 2] > 1e-6) & (K != 'skirt') & (K != 'house'); return T[k], K[k], shapely.STRtree(shapely.polygons(T[k][:, :, :2]))
def height(x, y):      # (z, zone) of our ground, None outside
    T, K, tree = _up(); i = tree.query(shapely.points(x, y), 'intersects')
    if not len(i): o, s = band([x], [y]); return (float(np.interp(s[0], L.s, L.p[:, 2])), 'quay') if 0 <= o[0] <= BAND + .5 else None
    a, b, c = T[i[0]]; n = np.cross(b - a, c - a); return float(a[2] - (n[0]*(x - a[0]) + n[1]*(y - a[1]))/n[2]), str(K[i[0]])
COL = dict(house='#a8552f', ballast='#6c5a48', road='#77787c', sett='#9a9aa8', paving='#e2d8c0', square='#d0b8e0', green='#7fa050', path='#c0a070', yard='#c4c2ba', kerb='k', skirt='r')
if __name__ == '__main__':
    assert abs(H(-945, -654)[0] + 7.4) < .25 and abs(H(-1400, -555)[0] + 6.7) < .1, 'pier road low, quay level'
    main(); import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
    T, K = floor(); f, a = plt.subplots(figsize=(24, 14)); a.set_facecolor('#8fb4c8'); a.add_collection(PolyCollection(T[:, :, :2], facecolors=[COL[k] for k in K], lw=0)); a.set_xlim(X0, X1); a.set_ylim(Y0, Y1); a.set_aspect('equal'); f.tight_layout(); f.savefig(HERE / 'cache/plan.png', dpi=75); print(height(-1200, -480), height(-1500, -350), height(-1400, -555), height(-900, -720))
