# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of square, garden and Calcada da Estrela by plain code: one net of cells over the whole outline, so that no two surfaces can leave a gap; kerbs, steps and pond edges stand where neighbours differ in height.
uv run -q --python 3.13 --with shapely --with numpy --with pillow --with rasterio --with pyproj --with scipy python parts/estrela/ground.py      -> floor.glb, data/walk.json, cache/floor.npz (about 40 s)"""
import sys; sys.path[:0] = ['tools']
import guard, json, math, os, pathlib, types, numpy as np, shapely
from shapely import Polygon, LineString, Point, unary_union as U
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
M = json.loads((HERE / 'data/map.json').read_text()); CH = json.loads((HERE / 'data/church.json').read_text()); CAL = json.loads((HERE / 'data/calcada.json').read_text())
OUT = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); L = lambda i: M['lines'][str(i)]['xy']; T_ = lambda i: M['lines'][i]['tags']
O, A, B = CH['origin'], CH['U'], CH['V']
def W(u, v): return (O[0] + A[0] * u + B[0] * v, O[1] + A[1] * u + B[1] * v)          # church frame to map
CELL, KERB, TERRACE, DOOR = 4., .12, 63.65, 64.30
# border with Sao Bento, agreed 23 December
BENTO = [(-1412.2, 317.2, 38.59), (-1414.8, 314.3, 38.44), (-1416.1, 312.9, 38.39), (-1417.4, 311.4, 38.33), (-1420, 308.55, 38.65), (-1421.09, 308.61, 38.74), (-1427, 306.5, 39.34), (-1432.8, 304.37, 39.82)]
def rounded(hu, v1, r, v0=-3.3): return Polygon([W(u, v) for u, v in Polygon([(-hu + r, v0), (hu - r, v0), (hu - r, v1 - r), (-hu + r, v1 - r)]).buffer(r, quad_segs=6).exterior.coords]) & Polygon([W(u, v) for u, v in ((-60, v0), (60, v0), (60, 60), (-60, 60))])
# surfaces -----------------------------------------------------------------
BLOCK = [Polygon(r[0], r[1:]) for r in M['areas']['r3241455']['rings']]; CHURCH = Polygon([W(u, v) for u, v in CH['outline']])
ROWS = {k: Polygon(p) for k, p in CAL['houses'].items()}; SMALL = {k: Polygon(M['areas'][k]['rings'][0][0]) for k in ('w587885179', 'w1293269967', 'w415289273', 'w412058424', 'w1302161150', 'w651566432', 'w415289271', 'w1560917423')}
BODY = U([Polygon(b.exterior) for b in BLOCK] + [CHURCH] + list(ROWS.values()) + list(SMALL.values())).buffer(0)
OLD = [Polygon(a['rings'][0][0]) for k, a in M['areas'].items() if 'building' in a['tags']]
PARK, BURRA = Polygon(L(23697561)), Polygon(L(412107418)); WATER = [Polygon(L(i)) for i in (160008714, 176070676, 215207938, 587885174, 1529641572)]
PLAY = U([Polygon(L(i)) for i in (1302161151, 1529641571)])
TRAM = [LineString(L(i)) for i in (149309275, 460588083, 183449016, 183449027, 28207961, 460529625, 460529626)]          # the last two: line 25 round the corner to Rua de Sao Jorge
WIDTH = dict(primary=3.4, secondary=3.3, tertiary=3.6, residential=5., service=3.4, primary_link=3.3, secondary_link=3.4, tertiary_link=3.4)
def roads():
    near = OUT.buffer(30); lines, area = [], []
    for i, l in M['lines'].items():
        t = l['tags']; h = t.get('highway')
        if h not in WIDTH or len(l['xy']) < 2: continue
        g = LineString(l['xy'])
        if not g.intersects(near): continue
        n = float(t.get('lanes') or 0); w = 8.4 if t.get('name') == 'Calçada da Estrela' else 7.2 if 'João de Deus' in t.get('name', '') else n * WIDTH[h] + .4 if n else WIDTH[h] * (1.6 if h == 'secondary' else 1)
        lines.append(g); area.append(g.buffer(w / 2 + .5))
    kerbs = U([LineString(l['xy']) for i, l in M['lines'].items() if l['tags'].get('barrier') == 'kerb' and LineString(l['xy']).intersects(near)]); mid = U(lines)
    r = U(area) - U(OLD).buffer(1.3, join_style='mitre') - PARK.buffer(1.5); parts = shapely.get_parts(shapely.polygonize(shapely.get_parts(U([r.boundary, kerbs]))))          # a road ends at the kerbs of the map where there are any
    r = U([p for p in parts if r.contains(p.representative_point()) and mid.intersection(p).length > max(1.2, .02 * p.area)]).buffer(.4).buffer(-.8).buffer(.4)
    isl = U([Polygon(L(i)) for i in (1150154823, 1150154824, 1150154825, 1150154826, 1565672002, 1565672003, 1293622018, 1293622019) if len(L(i)) > 3]); return (r - isl).simplify(.12)
ROAD = roads() - rounded(21.2, 18.6, 8.); FLIGHT1 = [rounded(18.8 - .36 * k, 16.4 - .36 * k, 7.) for k in range(5)]; FLIGHT2 = [rounded(16.3 - .4 * k, 10.4 - .4 * k, 5.) for k in range(5)]          # two flights of steps before the church, widest ring first (photo 460)
SETT = U([t.buffer(1.45) for t in TRAM]) - U([p.buffer(.5) for p in WATER])
foot = [LineString(l['xy']) for i, l in M['lines'].items() if l['tags'].get('highway') in ('footway', 'steps', 'path') and len(l['xy']) > 1]; PATH = (U([f.buffer(1.7) for f in foot if f.intersection(PARK).length > 2] + [SMALL['w415289273'].buffer(5.5), SMALL['w1293269967'].buffer(7), SMALL['w412058424'].buffer(3), SMALL['w1302161150'].buffer(5)]) & PARK).simplify(.15)
LAYERS = [('hole', BODY), *[(f'up{k}', FLIGHT2[k]) for k in (4, 3, 2, 1, 0)], *[(f'low{k}', FLIGHT1[k]) for k in (4, 3, 2, 1, 0)], *[(f'water{i}', w) for i, w in enumerate(WATER)], ('sett', SETT), ('road', ROAD), ('path', PATH), ('sand', PLAY & PARK), ('grass', U([PARK.buffer(-.6), BURRA]))]
def level(name, h):
    """Height of a surface over the plain ground h."""
    if name[:2] == 'up': return np.full_like(h, DOOR - .13 * (4 - int(name[2:])))
    if name[:3] == 'low': return np.maximum(TERRACE - .15 * (4 - int(name[3:])), h + KERB)
    if name[:5] == 'water': return np.full_like(h, POND[int(name[5:])])
    return h + (0. if name in ('road', 'sett') else KERB)
MAT = lambda n: 'stone' if n[:2] == 'up' or n[:3] == 'low' else 'water' if n[:5] == 'water' else dict(pave='paving', grass_bank='grass').get(n, n)
# heights ------------------------------------------------------------------
X0, Y0, X1, Y1 = [math.floor(v / 2) * 2 for v in OUT.buffer(14).bounds]; GX, GY = np.meshgrid(np.arange(X0, X1 + 1, 2.), np.arange(Y0, Y1 + 1, 2.))
def field():
    f = HERE / 'cache/ground.npz'
    if not f.exists():
        from height import height; g, s = height(GX.ravel(), GY.ravel()); np.savez_compressed(f, g=g.reshape(GX.shape).astype('f4'), s=s.reshape(GX.shape).astype('f4'))
    g = np.load(f)['g'].astype(float); no = shapely.contains_xy(U([BODY.buffer(1.5), FLIGHT1[0].buffer(2), U(OLD).buffer(1.)]), GX, GY) | np.isnan(g); i = distance_transform_edt(no, return_distances=False, return_indices=True); h = g[tuple(i)]          # under houses and the church steps: carried over from outside, then smoothed
    s = h.copy()
    for _ in range(60): q = gaussian_filter(s, 1.5); s = np.where(no, q, h)
    return gaussian_filter(s, .7)
def even(h, r=5., out=6.):
    """A carriageway has no waves: every point of it lies on the plane that fits the road around it best; eased out over the pavements. Without this the laser's bumps of 0.3 m made the tram rails wave."""
    way = ROAD | SETT; shapely.prepare(way); on = shapely.contains_xy(way, GX, GY); d = np.where(on, 0, shapely.distance(way, shapely.points(GX, GY))); mid = on & shapely.contains_xy(way.buffer(-2.6), GX, GY); P = np.c_[GX[mid], GY[mid]]; hp = h[mid]; tree = cKDTree(P); new = h.copy()          # not the outermost 2.6 m: there the blurred field already holds the ground beyond a wall, and pulled the avenue in the south down by up to .9 m under tram 25. Other margins, tried 25 December: cache/fit.py
    for i, j in np.argwhere(d < out):
        k = tree.query_ball_point((GX[i, j], GY[i, j]), 3 * r)
        if len(k) < 12: continue
        q = P[k] - (GX[i, j], GY[i, j]); w = np.exp(-(q ** 2).sum(1) / (4 * r * r)); new[i, j] = np.linalg.lstsq(np.c_[np.ones(len(k)), q] * w[:, None], hp[k] * w, rcond=None)[0][0]
    t = np.clip(1 - d / out, 0, 1); t = t * t * (3 - 2 * t); return h * (1 - t) + new * t
H = even(field()); hat = lambda x, y: map_coordinates(H, [(np.atleast_1d(y) - Y0) / 2, (np.atleast_1d(x) - X0) / 2], order=1, mode='nearest')
BANK = [float(np.median(hat(*np.array(w.exterior.segmentize(1.).coords).T))) for w in WATER]          # banks are level (photos 413, 447); the laser ground there is up to 1.3 m higher on one side: eased in over 10 m
for w, b in zip(WATER, BANK): t = np.clip(1.2 - shapely.distance(w, shapely.points(GX, GY)) / 10, 0, 1) * shapely.contains_xy(PARK.buffer(-1), GX, GY); t = t * t * (3 - 2 * t); H[:] = H * (1 - t) + b * t
POND = [round(float(np.min(hat(*np.array(w.exterior.segmentize(1.).coords).T))) - .15, 2) for w in WATER]
# a bank steeper than any road is no carriageway: the map's kerbs close it in with the ramp behind the tram loop, and it stood there as a heap of asphalt (review, 25 December)
_g = np.hypot(*np.gradient(H, 2.)); _on = (_g > .3) & shapely.contains_xy(ROAD, GX, GY); STEEP = U([Point(x, y).buffer(1.5, cap_style='square') for x, y in zip(GX[_on], GY[_on])] or [Polygon()]).buffer(1.5).buffer(-1.8); STEEP = U([p for p in shapely.get_parts(STEEP) if p.area > 15]) - SETT.buffer(.6)
LAYERS.insert([n for n, _ in LAYERS].index('road'), ('grass_bank', STEEP))
def city_at(P):
    """Height of the simple city's ground just outside our outline, nan where it has none."""
    sys.modules.setdefault('plan', types.SimpleNamespace(ROOT=ROOT, HERE=ROOT / 'parts/castle')); import importlib.util as il; sp = il.spec_from_file_location('castle_city', ROOT / 'parts/castle/city.py'); c = il.module_from_spec(sp); sp.loader.exec_module(c); x0, y0, x1, y1 = OUT.buffer(6).bounds; T, *_ = c.tiles(pathlib.Path(os.environ.get('CITY', ROOT)), x0, y0, x1, y1); T = T.astype(float)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .35 * np.linalg.norm(n, axis=1)]; return c.top(T, P)
def build():
    x0, y0, x1, y1 = OUT.bounds; grid = [LineString([(x, y0 - 1), (x, y1 + 1)]) for x in np.arange(math.floor(x0 / CELL) * CELL, x1 + CELL, CELL)] + [LineString([(x0 - 1, y), (x1 + 1, y)]) for y in np.arange(math.floor(y0 / CELL) * CELL, y1 + CELL, CELL)]
    done = Polygon(); lay = []
    for n, g in LAYERS: p = shapely.make_valid(shapely.set_precision((g & OUT) - done, .02)); lay.append((n, p)); done = shapely.set_precision(done | p, .02)
    net = shapely.set_precision(U([OUT.boundary, *[p.boundary for _, p in lay]]), .02); net = U([net, U(grid) & OUT], grid_size=.02); cells = np.array(shapely.get_parts(shapely.polygonize(shapely.get_parts(net)))); cells = cells[shapely.area(cells) > 2e-3]
    c = shapely.point_on_surface(cells); name = np.full(len(cells), 'pave', object); xy = shapely.get_coordinates(c); free = shapely.contains_xy(OUT, xy); cells, xy, name = cells[free], xy[free], name[free]
    for n, p in lay[::-1]: shapely.prepare(p); name[shapely.contains_xy(p, xy)] = n
    keep = name != 'hole'; cells, name = cells[keep], name[keep]
    # heights at the border: the simple city's, or the ones agreed with Sao Bento
    ring = OUT.exterior; S = np.arange(0, ring.length, .5); bp = np.array([ring.interpolate(s).coords[0] for s in S]); a = np.array([ring.interpolate(s + .05).coords[0] for s in S]) - np.array([ring.interpolate(s - .05).coords[0] for s in S]); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; nrm = np.c_[a[:, 1], -a[:, 0]]
    if not ring.is_ccw: nrm = -nrm
    cz = city_at(bp + nrm * .15); b = np.array(BENTO); line = LineString(b[:, :2]); q = shapely.points(bp); on = shapely.distance(line, q) < .3; bs = np.r_[0, np.cumsum(np.hypot(*np.diff(b[:, :2], axis=0).T))]; cz[on] = np.interp(shapely.line_locate_point(line, q[on]), bs, b[:, 2]); tree = shapely.STRtree(q); rail = shapely.distance(SETT, q); by = np.clip(rail / 2, 0, 1)          # beside the tram the pull to the city's height ends before the tracks: a hump of the simple city at (-1694, 468) lifted one rail by 11 cm
    def z(n, p):
        h = hat(p[:, 0], p[:, 1]); own = level(n, h); d = shapely.distance(ring, shapely.points(p))
        if n[:2] in ('up', 'lo', 'wa') or d.min() > 14: return own
        i = tree.nearest(shapely.points(p)); t = cz[i]; t = np.where(np.isnan(t) | (abs(t - own) > 4.5), own, t); far = np.maximum(5, 3 * abs(t - own)); far = far + (np.minimum(far, np.maximum(rail[i], .5)) - far) * by[i]; w = np.clip(1 - d / far, 0, 1); return own + (t - own) * w * w * (3 - 2 * w)
    faces, sides, edges = {}, [], {}
    for g, n in zip(cells, name):
        t = shapely.get_parts(shapely.constrained_delaunay_triangles(g)); 
        if not len(t): continue
        p = np.array([shapely.get_coordinates(q)[:3] for q in t]); d = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0]); p[d < 0] = p[d < 0][:, ::-1]; p = p[abs(d) > 1e-5]
        if not len(p): continue
        zz = z(n, p.reshape(-1, 2)).reshape(-1, 3); faces.setdefault(n, []).append(np.dstack([p, zz]))
        for r in [g.exterior, *g.interiors]:
            q = np.array(r.coords); zq = z(n, q); ccw = r.is_ccw == (r is g.exterior)          # inside on the left
            if (r is g.exterior and not r.is_ccw) or (r is not g.exterior and r.is_ccw): q, zq = q[::-1], zq[::-1]
            for a_, b_, za, zb in zip(q, q[1:], zq, zq[1:]): edges.setdefault((tuple(np.round(a_, 2)), tuple(np.round(b_, 2))), (za, zb, n))
    for (a_, b_), (za, zb, n) in edges.items():
        o = edges.get((b_, a_))
        if o is None: continue
        ya, yb = za - o[1], zb - o[0]
        if max(ya, yb) > .012:          # this side is higher: an upright face that looks at the neighbour
            la, lb = min(o[1], za), min(o[0], zb); k = 'stone' if 'stone' in (MAT(n), MAT(o[2])) else 'kerb'; P = [(*a_, la), (*b_, lb), (*b_, zb), (*a_, za)]; sides.append((k, [P[0], P[2], P[1]])); sides.append((k, [P[0], P[3], P[2]]))
    F = {}
    for n, t in faces.items(): F.setdefault(MAT(n), []).append(np.concatenate(t))
    for k in ('stone', 'kerb'):
        s = [t for q, t in sides if q == k]
        if s: F.setdefault(k, []).append(np.array(s))
    F = {k: np.concatenate(v) for k, v in F.items()}; ds = shapely.distance(ring, shapely.points(0, 0)); return F, (bp, cz)
# what stops a walker ------------------------------------------------------
def walk():
    walls, posts = [], []
    def ring(g, z0=-1., z1=9., out=True):          # free side on the left from a to b: outside a closed body that is clockwise
        for p in shapely.get_parts(g):
            q = list(p.exterior.coords); q = q if p.exterior.is_ccw != out else q[::-1]; h = hat([a[0] for a in q], [a[1] for a in q])
            for a, b, i, j in zip(q, q[1:], h, h[1:]): walls.append([*a[:2], *b[:2], round(float(min(i, j)) + z0, 2), round(float(max(i, j)) + z1, 2)])
    ring(BODY.simplify(.05)); [ring(w, -1, 1.6) for w in WATER]; gates = []
    for f in foot:          # railing of the garden, open where a path crosses it
        for g in shapely.get_parts(f & PARK.exterior):
            if g.geom_type == 'Point' and all(g.distance(q) > 6 for q in gates): gates.append(g)
    main = Point(W(0, 0)); m = min(gates, key=lambda g: g.distance(LineString([W(0, 25), W(0, 70)]))); rail = PARK.exterior - U([g.buffer(3.2 if g is m else 2.) for g in gates]); lines = []
    for l in shapely.get_parts(rail):
        l = shapely.segmentize(l.simplify(.05), 4.); q = np.array(l.coords); lines.append(np.round(np.c_[q, hat(*q.T) + KERB], 2).tolist())
        for a, b in zip(q, q[1:]): z = hat([a[0], b[0]], [a[1], b[1]]); walls.append([*a, *b, round(float(z.min()) - 1, 2), round(float(z.max()) + 2.4, 2)])
    ringb = rounded(19.9, 17.5, 7.6).exterior; s = [x for x in np.arange(2.6, ringb.length, 5.2)]
    for x in s:          # squat stone bollards round the steps, 5.2 m apart (photo 460)
        p = ringb.interpolate(x); v = (p.x - O[0]) * B[0] + (p.y - O[1]) * B[1]
        if v > 3 and OUT.contains(p) and not BODY.buffer(.6).contains(p): posts.append([round(p.x, 2), round(p.y, 2), .42, *(round(float(hat(p.x, p.y)[0]) + k, 2) for k in (0, 1.6))])
    return dict(walls=[[round(c, 2) for c in w] for w in walls], posts=posts, gates=[[round(g.x, 2), round(g.y, 2), g is m] for g in gates], rail=lines, ponds=POND)
LOOK = dict(road=('figueira/tex_ground/asphalt_b', 4., .9, (.95, .95, .95)), sett=('figueira/tex_ground/sett_b', (6.4, 3.2), .75, (.62, .62, .64)), paving=('figueira/tex_ground/white_b', .6, .8, (.86, .83, .77)), path=('carmo/tex/gravel_c', 3., .97, (.80, .62, .52)), sand=('carmo/tex/gravel_c', 3., .97, (.95, .85, .70)), grass=('panteao/tex/lawn', 3., .95, (.62, .60, .52)), stone=('panteao/tex/stone', 6., .75, (.80, .78, .74)), kerb=('carmo/tex/lime', 5., .85, (.80, .78, .74)), water=(None, 1, .08, (.018, .026, .020)))
def write(F):
    sys.path[:0] = [str(HERE.parent / 'panteao')]; import importlib.util as il; sp = il.spec_from_file_location('p_ground', HERE.parent / 'panteao/ground.py'); g = il.module_from_spec(sp); sp.loader.exec_module(g); noise = g.glb.noise; G = g.Glb(); n = 0; dirt = {}
    for k, T in F.items():
        pic, size, rough, tint = LOOK[k]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flat = abs(N[:, 2]) > .5 * np.linalg.norm(N, axis=1) + 1e-12; P = T[..., :2].reshape(-1, 2); w = (1 + .08 * noise(P, 14, 3) + .05 * noise(P, 5, 4)).reshape(T.shape[:2]); col = np.array(tint)[None, None] * w[..., None]
        if k == 'stone': col = col * np.where(flat, 1., .6)[:, None, None]
        side = np.where((abs(N[:, 0]) > abs(N[:, 1]))[:, None], T[..., 1], T[..., 0]); uv = np.where(flat[:, None, None], T[..., :2], np.stack([side, T[..., 2]], -1)) / size; pic = pic and pic.removesuffix('_b').removesuffix('_c'); nm = None
        if pic: f = HERE.parent / f'{pic}_c.webp'; pic = pic + '_b' if not f.exists() else pic
        n += put(G, g, k, T, col, rough, uv, pic); 
    G.save(HERE / 'floor.glb'); return n
def put(G, g, k, T, col, rough, uv, pic):
    """The shared writer looks for <name>_c; pictures that are called _b go in under that name."""
    if pic and pic.endswith('_b'):
        src = HERE.parent / f'{pic}.webp'; own = HERE / 'tex' / (pathlib.Path(pic).name[:-2] + '_c.webp'); own.parent.mkdir(exist_ok=True); own.write_bytes(src.read_bytes()); pic = f'estrela/tex/{own.name[:-7]}'
    return G.mesh('estrela_' + k, T, col, 'estrela_' + k, rough, uv if pic else None, pic, smooth=k in ('grass', 'path', 'road', 'sett', 'paving', 'sand'))
if __name__ == '__main__':
    F, (bp, cz) = build(); wk = walk(); (HERE / 'data/walk.json').write_text(json.dumps(wk)); np.savez_compressed(HERE / 'cache/floor.npz', **{k: v.astype('f4') for k, v in F.items()}); (HERE / 'data/road.json').write_text(json.dumps([[[[round(c, 2) for c in p] for p in r.coords] for r in [g.exterior, *g.interiors]] for g in shapely.get_parts((ROAD | SETT) & OUT) if g.geom_type == 'Polygon'])); n = write(F); up = np.concatenate([t for t in F.values()]); N = np.cross(up[:, 1] - up[:, 0], up[:, 2] - up[:, 0]); area = N[:, 2].sum() / 2
    # the seam: our height 3 cm inside the outline against the city's 15 cm outside
    sys.modules.setdefault('plan', types.SimpleNamespace(ROOT=ROOT, HERE=ROOT / 'parts/castle')); sys.path.append(str(ROOT / 'parts/castle')); import city; q = OUT.buffer(-.04).exterior; op = np.array([q.interpolate(q.project(Point(b))).coords[0] for b in bp]); oz = city.top(up[N[:, 2] > .1 * np.linalg.norm(N, axis=1)], op); e = oz - cz; ok = ~np.isnan(e); j = np.flatnonzero(ok)[np.argsort(-abs(e[ok]))]; print('seam: measured', int(ok.sum()), 'over 5 cm', int((abs(e[ok]) > .05).sum()), 'over 15 cm', int((abs(e[ok]) > .15).sum()), [(*np.round(bp[i]).astype(int).tolist(), round(float(e[i]), 2)) for i in j[:12]])
    want = (OUT - BODY).area; slope = np.hypot(N[:, 0], N[:, 1]) / np.maximum(abs(N[:, 2]), 1e-9); st = (slope > 1.2) & (slope < 1e3) & (np.linalg.norm(N, axis=1) > .05); print({k: len(v) for k, v in F.items()}, 'triangles', n, 'MB', round((HERE / 'floor.glb').stat().st_size / 1e6, 2)); print('area', round(area), 'of', round(want), '| too steep to walk:', int(st.sum()), [tuple(np.round(up[i].mean(0), 1)) for i in np.flatnonzero(st)[:8]], '| city missing at', int(np.isnan(cz).sum()), 'of', len(cz), '| gates', wk['gates'], '| walls', len(wk['walls']), 'posts', len(wk['posts']), 'ponds', POND)
    assert abs(area - want) < 25, 'hole or double ground'
