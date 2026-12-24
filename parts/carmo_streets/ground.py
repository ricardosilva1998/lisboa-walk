# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floor of Rua do Carmo: heights, surfaces, patterns -> cache/floor.npz (triangles for build.py), data/walk.json, cache/plan.jpg.
python3 tools/slot.py is not needed (0.5 GB, 20 s): uv run -q --with numpy --with shapely --with pillow --with scipy python parts/carmo_streets/ground.py
Other scripts here use: sp(xy) -> s uphill, off (+ = east); at(s, off) -> xy; pave(xy), sett(xy) -> height."""
import json, math, pathlib
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
L = json.loads((HERE / 'layout.json').read_text())['rua_do_carmo']
AXIS = np.array(L['axis'], float)
KERB, LANE, START = .30, 2.7, 13.0      # kerb stones, half of the setts' width, where the setts begin (photos 43 and 149, +-2 m)
MOUTH = .13                             # Rossio's paving is built flat at 0.12; ours lies 1 cm above the sheet parts/calcada_square lays down to x -58
FLAT = .45                              # Rossio really lies at -0.33 where it is built at 0.12. The foot of our street is lowered by the same, so that the doors of parts/west (T, Y) fit. 0 once Rossio follows the laser

# ---------- along the street
_seg = np.diff(AXIS, axis=0); _len = np.hypot(*_seg.T); _u = _seg / _len[:, None]; _s0 = np.r_[0, np.cumsum(_len)[:-1]]
def sp(p):
    """Metres uphill along the axis and metres to its east; before the start and after the end the axis goes straight on."""
    p = np.asarray(p, float).reshape(-1, 2); d = p[:, None] - AXIS[:-1]; t = (d * _u).sum(-1); lo = np.r_[-1e9, np.zeros(len(_len) - 1)]; hi = np.r_[_len[:-1], 1e9]; c = np.clip(t, lo, hi)
    q = AXIS[:-1] + _u * c[..., None]; k = np.hypot(*(p[:, None] - q).transpose(2, 0, 1)).argmin(1); i = np.arange(len(p)); v = d[i, k]
    return np.c_[_s0[k] + c[i, k], _u[k, 0] * v[:, 1] - _u[k, 1] * v[:, 0]]
def at(s, off):
    k = int(np.clip(np.searchsorted(_s0, s, 'right') - 1, 0, len(_s0) - 1)); u = _u[k]; q = AXIS[k] + u * (s - _s0[k]); return (q[0] - u[1] * off, q[1] + u[0] * off)

# ---------- heights
_g = np.array(L['ground']); _ss = np.arange(-60, 260, 1.); _z = np.interp(_ss, _g[:, 0], _g[:, 1]); _z[_ss > 205] = _g[-1, 1] + .02 * (_ss[_ss > 205] - 205)
_z = np.convolve(np.pad(_z, 3, 'edge'), np.array([1, 3, 5, 6, 5, 3, 1]) / 24, 'valid')
_low = FLAT * (1 - (lambda t: t * t * (3 - 2 * t))(np.clip((_ss - 8) / 27, 0, 1))); _z = _z - _low; _z = np.where(_ss < 0, MOUTH - .3, _z)
_z = MOUTH - .03 + np.logaddexp(0, (_z - MOUTH + .03) / .06) * .06                      # never below Rossio, soft bend
road = lambda s: np.interp(s, _ss, _z)
_F = json.loads((ROOT / 'parts/chiado/data/field.json').read_text()); _fz = np.array(_F['z'])
def chiado(p):
    x, y = (np.asarray(p, float).reshape(-1, 2) - (_F['x0'], _F['y0'])).T; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; q = lambda j, i: _fz[np.clip(j, 0, _fz.shape[0] - 1), np.clip(i, 0, _fz.shape[1] - 1)]
    return (q(j, i) * (1 - a) + q(j, i + 1) * a) * (1 - b) + (q(j + 1, i) * (1 - a) + q(j + 1, i + 1) * a) * b
_C = json.loads((ROOT / 'parts/chiado/data/outline.json').read_text()); SEAM = LineString([(-122.9, -283.82), (-121.85, -280.73), (-121.45, -280.5), (-113.1, -284.01), (-113.0, -284.4)])
_lift = lambda u, v: (-58.4 + u * math.cos(math.radians(-1.7)) - v * math.sin(math.radians(-1.7)), -177.5 + u * math.sin(math.radians(-1.7)) + v * math.cos(math.radians(-1.7)))      # tower frame of parts/lift/build.py -> x, y
FLIGHTS = [(Polygon([_lift(u, v) for u, v in ((a, v0), (-9., v0), (-9., v1), (a, v1))]), z) for a, v0, v1, z in ((-19.13, 2.10, 4.80, 5.77), (-21.28, -4.45, -2.10, 6.10))]      # the lift's two flights of steps (parts/lift): where they lie and the height of their top tread, which our pavement meets level and overlaps by 2 cm. Between them the pavement is ours
LAND = unary_union([f for f, _ in FLIGHTS])
NORTH = LineString([(-69.6, -88.7), (-77.6, -88.7)])      # open towards Rua 1º de Dezembro: the simple city's ground
_city = None
def city(p):
    global _city
    if _city is None:
        X = np.load(ROOT / 'far/cache/mesh.npz')['X']; c = X.mean(1); X = X[(np.abs(c[:, 0] + 73) < 12) & (np.abs(c[:, 1] + 86) < 12)]; _city = X[X[:, :, 2].max(1) < 2]
    from glb import height; return height(_city, p)
ease = lambda d, r: (lambda t: t * t * (3 - 2 * t))(np.clip(1 - d / r, 0, 1))
def level(p, rise):
    """rise: how high above the setts, as a function of s and off"""
    p = np.asarray(p, float).reshape(-1, 2); so = sp(p); s, off = so.T; q = shapely.points(p); z = road(s) + rise(s, off)
    d = shapely.distance(q, SEAM); w = ease(d, 9.); z = z * (1 - w)
    if (w > 0).any(): z[w > 0] += (w * (chiado(p) - _step(rise)))[w > 0]
    for f, top in FLIGHTS: w = ease(shapely.distance(q, f), 3.2) * (np.abs(s - 86) < 14); z = z * (1 - w) + w * top      # the setts too: the southern landing reaches 2 m into the street
    if rise is not _sett:
        d = shapely.distance(q, NORTH); w = ease(d, 4.) * (s < 20)
        if (w > 1e-4).any(): g = np.array([float(city([v])[0]) for v in np.c_[np.clip(p[w > 1e-4, 0], -77.5, -69.7), np.full((w > 1e-4).sum(), -88.72)]]); z[w > 1e-4] = z[w > 1e-4] * (1 - w[w > 1e-4]) + w[w > 1e-4] * g
    return z
_wet = lambda s: np.clip((s - 7) / 7, 0, 1)
_sett = lambda s, off: .030 * _wet(s) * (1 - np.clip(np.abs(off) / LANE, 0, 1) ** 2) + .03 * (1 - _wet(s))
_pave = lambda s, off: .03 + .018 * np.clip(np.abs(off) - LANE, 0, 3) * _wet(s)
_step = lambda rise: .11 if rise is _sett else 0.
sett = lambda p: level(p, _sett); pave = lambda p: level(p, _pave)

# ---------- outlines
EAST = [h['front'] for h in L['east']]; WEST = [h['front'] for h in L['west']]
east = [tuple(EAST[0][0])] + [tuple(q) for h in EAST for q in h]; east = east[:-1] + [(-102.2, -252.6), (-112.8, -285.0)]
west = [(-62.8, -101.35), (-65.4, -108.75), (-63.75, -108.75)] + [tuple(q) for h in WEST for q in h][1:]
def floor():
    f = unary_union([Polygon([(-46.7, -88.65), (-46.7, -101.2), (-51.1, -101.1), (-62.8, -101.35), (-77.6, -101.3), (-77.6, -88.65)]), Polygon(east + west[::-1])]).buffer(.01)
    theirs = Polygon(_C['floor']).buffer(0); f = f.difference(theirs).difference(LAND).buffer(0); f = max(getattr(f, 'geoms', [f]), key=lambda g: g.area); return Polygon(f.exterior)
def half(s, side):      # the setts widen to meet Chiado's kerbs
    end = {1: 3.75, -1: 3.93}[side]; return LANE + (end - LANE) * ease(np.maximum(196.0 - s, 0), 9.)
def lane(extra=0., s0=START):
    S = np.arange(s0, 214, 1.); return Polygon([at(s, half(s, 1) + extra) for s in S] + [at(s, -half(s, -1) - extra) for s in S[::-1]]).buffer(0)
ring = lambda pts, w: Polygon(pts).buffer(w / 2, join_style='mitre').difference(Polygon(pts).buffer(-w / 2, join_style='mitre'))
OVAL = (-59.0, -95.0)
def pattern(area):
    """Dark stones at the mouth (photo 53): a band, a net of diagonal lines with a star in every mesh, an oval with a diamond and scrolls."""
    turn = math.degrees(math.atan2(_u[0][1], _u[0][0])); O = np.array(OVAL); inner = area.buffer(-.95, join_style='mitre'); band = inner.difference(inner.buffer(-.30, join_style='mitre')); field = inner.buffer(-.36)
    a, b = 1.45, 1.0; local = []      # half diagonals of a mesh, along and across the street
    for i in range(-26, 27):
        for sgn in (1, -1): local.append(LineString([(-34 * a, sgn * -34 * b + 2 * i * b), (34 * a, sgn * 34 * b + 2 * i * b)]).buffer(.04, cap_style="flat"))
    star = Polygon([(r * math.cos(k * math.pi / 5), r * math.sin(k * math.pi / 5)) for k in range(10) for r in [(.21, .085)[k % 2]]])
    for i in range(-28, 29):
        for j in range(-28, 29):
            if (i + j) % 2: local.append(affinity.translate(star, i * a, j * b))
    put = lambda g: affinity.translate(affinity.rotate(g, turn, origin=(0, 0)), *O)
    disc = affinity.scale(Point(0, 0).buffer(1, 24), 3.0, 4.0); hoop = disc.difference(affinity.scale(Point(0, 0).buffer(1, 24), 2.72, 3.72)); dia = lambda r, w: ring([(r * .62, 0), (0, r), (-r * .62, 0), (0, -r)], w)
    def curl(x, y, k, m):      # a scroll: thin arc that rolls up
        t = np.linspace(0, 1, 26); r = .52 * (1 - .78 * t); q = [(x + k * rr * math.cos(4.6 * tt), y + m * (.62 * tt + rr * math.sin(4.6 * tt))) for tt, rr in zip(t, r)]; return LineString(q).buffer(.05, 4)
    wavy = LineString([((1.25 + .16 * math.cos(4 * t)) * math.cos(t) * .95, (1.9 + .30 * math.cos(4 * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)]).buffer(.085)
    orn = unary_union([hoop, dia(.62, .10), dia(1.05, .13), wavy] + [curl(x * 1.85, y * .55, x, y) for x in (1, -1) for y in (1, -1)] + [curl(x * .55, y * 2.55, x, y) for x in (1, -1) for y in (1, -1)])
    return unary_union([band, put(unary_union(local)).intersection(field).difference(put(disc.buffer(.10))), put(orn)]).intersection(area).buffer(0)

def tris(area, h, cell=2.):
    """Cuts a surface into squares, so that it follows the ground, and lifts its corners."""
    if area.is_empty: return np.zeros((0, 3, 3))
    x0, y0, x1, y1 = area.bounds; out = []; shapely.prepare(area)
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
            b = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
            if not area.intersects(b): continue
            for q in shapely.get_parts(shapely.intersection(area, b, grid_size=1e-4)):
                if q.geom_type == 'Polygon' and q.area > 1e-5: out += [np.array((t.exterior if t.exterior.is_ccw else t.exterior.reverse()).coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms]
    p = np.array(out).reshape(-1, 2); return np.c_[p, h(p)].reshape(-1, 3, 3)

def main():
    F = floor(); road_ = lane().intersection(F); stone = lane(KERB, START - KERB).intersection(F).difference(road_); rest = F.difference(road_).difference(stone).buffer(0)
    mouth = F.difference(Polygon([at(START - .3, 9), at(START - .3, -9), at(240, -9), at(240, 9)])).buffer(-.01).buffer(.01); mouth = max(getattr(mouth, 'geoms', [mouth]), key=lambda g: g.area)
    # the carpet starts where Rossio's own stones stop and ends before the setts; along the houses a plain margin
    carpet = mouth.intersection(Polygon([(-52.6, -80), (-52.6, -120), (-80, -120), (-80, -80)])); dark = pattern(carpet).intersection(rest); light = rest.difference(dark)
    T = dict(light=tris(light, pave), dark=tris(dark, pave), kerb=tris(stone, pave), sett=tris(road_, sett))
    # upright faces of the kerb, towards the setts; the slabs' rounded edge ends 1.5 cm below their top
    face = []
    for g in getattr(road_, 'geoms', [road_]):
        r = np.array(shapely.segmentize(g.exterior, 1.5).coords); r = r if g.exterior.is_ccw else r[::-1]
        for a, b in zip(r, r[1:]):
            m = Point((a + b) / 2)
            if F.exterior.distance(m) < .05: continue
            (a1, b1), (a0, b0) = pave([a, b]) - .015, sett([a, b]) - .06; A, B, C, D = (*a, a0), (*b, b0), (*b, b1), (*a, a1); face += [[A, C, B], [A, D, C]]
    # Rua Garrett: a flap 30 cm wide goes on under Chiado's floor, so that no crack opens along the border
    q = np.array(shapely.segmentize(SEAM, .5).coords); out = np.array((-.36, -.93)) * .30
    for a, b in zip(q, q[1:]):
        if a[0] > b[0]: a, b = b, a
        h = sett if abs(sp([(a + b) / 2])[0, 1]) < 3.7 else pave; (a1, b1), (a0, b0) = h([a, b]) - .006, h([a, b]) - .05; a_, b_ = a + out, b + out; A, B, C, D = (*b_, b0), (*a_, a0), (*a, a1), (*b, b1); face += [[A, C, B], [A, D, C]]
    # beside the lift's steps the pavement stays level while they go down: its bare edge gets a wall
    r = np.array(shapely.segmentize(F.exterior, .5).coords); r = r if F.exterior.is_ccw else r[::-1]
    for a, b in zip(r, r[1:]):
        if LAND.distance(Point((a + b) / 2)) < .02: (a1, b1) = pave([a, b]) - .008; A, B, C, D = (*a, a1 - .7), (*b, b1 - .7), (*b, b1), (*a, a1); face += [[B, C, A], [A, C, D]]
    T['face'] = np.array(face)
    simple = lambda g: g.simplify(.04)      # the light pavement lies 4 cm over the setts' long edges (not over their ends, that is a ridge across the street), or simplifying opens a slit there
    T['far_light'], T['far_sett'], T['far_dark'] = tris(simple(F.difference(lane(-.04, START + .02))), pave, 2.), tris(road_, sett, 2.), tris(simple(dark.buffer(-.06).buffer(.06)), lambda p: pave(p) + .012, 4.)
    walls = lambda pts: [[*a, *b] for a, b in zip(pts, pts[1:])]
    # free side on the left from a to b: east fronts run downhill, west fronts uphill
    W = []; down = lambda pts: walls(pts[::-1]); pe = lambda q: W.append((*q[:4], float(road(sp([q[:2]])[0, 0])) - 1.2, float(road(sp([q[:2]])[0, 0])) + 16))
    n = next(i for i, q in enumerate(east) if q == (-75.1, -172.2)); lower, upper = east[1:n + 1], east[n + 1:]
    w4 = LineString([h['front'] for h in L['west'] if h['name'].startswith('W4')][0]); mine = [q for q in walls(west) if max(w4.distance(Point(q[:2])), w4.distance(Point(q[2:]))) > .1]      # at W4 the simple city's own house keeps people out
    for q in down(lower) + down(upper) + mine + [(-77.3, -178.7, -76.0, -174.9)]: pe(q) if math.dist(q[:2], q[2:]) > .01 else None
    # iron in the floor: [x, y, along x, along y, z, slope x, slope y, kind]; drains along the lower side of each kerb, places estimated from 63 and 149
    iron = []
    def put(s, off, kind, h):
        p = np.array(at(s, off)); u = np.array(at(s + .1, off)) - np.array(at(s - .1, off)); u /= np.hypot(*u); z, zx, zy = h([p, p + (.3, 0), p + (0, .3)]); iron.append([round(float(v), 4) for v in (*p, *u, z, (zx - z) / .3, (zy - z) / .3)] + [kind])
    for s_ in range(24, 200, 22): put(s_, LANE - .27, 'drain', sett); put(s_ + 9, -LANE + .27, 'drain', sett)
    for s_, o in ((19, .6), (43, -.9), (66, .4), (71.5, -.7), (97, 1.1), (118, -.3), (141, .8), (163, -1.0), (186, .2)): put(s_, o, 'cover', sett)
    put(47.6, -3.62, 'lid', pave); put(93, 3.6, 'lid', pave); put(150, -3.6, 'lid', pave)
    f, g = np.array([h['front'] for h in L['west'] if h['name'].startswith('W3')][0]); w3 = [[x, round(float(pave([f + (g - f) * (50.5 - x - 35.0) / 45.8 + (.35, -.12)])[0]), 3)] for x in np.arange(-30, 15.6, .5).tolist()]      # floor along the arcade, x as in arcade.py
    (HERE / 'data/walk.json').write_text(json.dumps(dict(iron=iron, w3=w3, walls=[[round(v, 2) for v in q] for q in W], posts=[], floor=[[round(v, 2) for v in q] for q in F.exterior.simplify(.02).coords[:-1]], open=dict(rossio=[[-46.7, -101.2], [-46.7, -88.65]], city=[list(q) for q in NORTH.coords], chiado=[list(q) for q in SEAM.coords], lift=[[list(q) for q in f.exterior.coords[:-1]] for f, _ in FLIGHTS]))))
    # soil: distance to the houses and to the kerb
    line = unary_union([LineString(east), LineString(west), LineString([(-46.7, -88.65), (-69.6, -88.65)])]); ke = road_.boundary
    for k in ('light', 'dark', 'sett', 'kerb'): q = shapely.points(T[k][..., :2].reshape(-1, 2)); T[k + '_wall'] = shapely.distance(q, line).reshape(-1, 3).astype('f4'); T[k + '_edge'] = shapely.distance(q, ke).reshape(-1, 3).astype('f4')
    for k in [k for k in T if T[k].ndim == 3]: q = sp(T[k][..., :2].reshape(-1, 2)); T[k + '_so'] = q.reshape(-1, 3, 2).astype('f4')
    np.savez_compressed(HERE / 'cache/floor.npz', **T); print({k: len(v) for k, v in T.items() if v.ndim == 3 and v.shape[2] == 3}, 'area', round(F.area), 'road', round(road_.area))
    from PIL import Image, ImageDraw
    K = 6; x0, y1 = -125, -86; im = Image.new('RGB', (82 * K, 202 * K), (120, 110, 100)); d = ImageDraw.Draw(im)
    for k, c in (('light', (222, 208, 180)), ('kerb', (245, 240, 225)), ('sett', (92, 94, 98)), ('dark', (50, 50, 56))):
        for t in T[k]: d.polygon([((x - x0) * K, (y1 - y) * K) for x, y, _ in t], fill=c)
    im.save(HERE / 'cache/plan.jpg', quality=92); a = np.concatenate([T[k].reshape(-1, 3) for k in ('light', 'dark', 'sett', 'kerb')]); assert np.isfinite(a).all(); print('z', a[:, 2].min().round(2), a[:, 2].max().round(2), 's 0 10 14 20 30 50 90 150 199:', road(np.array([0, 10, 14, 20, 30, 50, 90, 150, 199])).round(2))
if __name__ == '__main__': main()
