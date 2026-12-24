# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The light far version: the south bank from the laser scan, base and figure, one coloured mesh. No Blender.
uv run -q --with rasterio --with pyproj --with scipy --with scikit-image --with pillow --with fast-simplification --with "shapely>=2.1" python parts/cristo_rei/far.py
Writes far.bin: 4 counts (corners, indices, trees, bytes of the picture), corners xyz from the foot of the figure's axis at sea-of-Rossio height 0, colours, indices, trees (place, height, width, kind), the bank's picture as webp. Axes as in three.js."""
import json, math, pathlib, struct, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent.parent/'tools')]
import numpy as np, shapely, shapely.affinity
from fast_simplification import simplify
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator
from scipy.ndimage import binary_dilation, gaussian_filter, map_coordinates
import around as A, figure
from shape import *
srgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
TREES = 2800
rng = np.random.default_rng(7)
blur = lambda shape, s: (lambda n: (n - n.mean())/n.std())(gaussian_filter(rng.standard_normal(shape), s))

EYES = [(-365, 1932, 4), (600, 2300, 10), (-1300, 2200, 4), (1500, 1600, 4), (-243, 300, 62), (-300, 1500, 70), (150, 1100, 3)]                               # Alcântara, the hills behind it, Belém, the river, the bridge: what they see gets the triangles
STEP, BOX = 1.25, (-5085, -3475, -2435, -2396)                                                                                                             # the bank's picture: metres per dot, project metres it covers

def bank(target=9300):
    """The ground, its picture, the houses and the places of trees and bushes, from the laser scan. Trees and houses that nobody on the river's side sees are only in the picture."""
    xs, ys = np.arange(BOX[0], BOX[2], 5.), np.arange(BOX[1], BOX[3], 5.); x, y = np.meshgrid(xs, ys); area = shapely.Polygon(BANK); pts = shapely.points(x, y); inside = shapely.contains(area, pts)
    A.R = 1430; ha, hx, hy, hg, hs, _ = A.grids(); hs = np.where(np.hypot(hx, hy) < 24, hg, hs); polys = [p for p in A.houses(hx, hy, hg, hs, ha)[3] if area.contains(shapely.affinity.translate(p.centroid, *CENTRE))]
    built = A.mask([list(p.exterior.coords) for p in polys], ha, 2); cx, cy = CENTRE
    def look(X, Y): i = ((Y - cy - ha[0])/2, (X - cx - ha[0])/2); return [map_coordinates(q, i, order=1, mode='nearest') for q in (hg, hs, built.astype(float))]
    g, s, b = look(x, y); g[~inside] = -10; s[~inside] = -10
    r = np.hypot(x - cx, y - cy); road = abs(x + 4107.6 - .1452*(y + 2623.8)) < 28; up = np.where((r < 22) | road | (b > .2), 0, np.clip(s - g, 0, 14))          # without the monument and the bridge
    d = shapely.distance(shapely.LineString(BANK), pts)                                                                                                    # its land edges meet the made-up land behind them
    o = json.loads((HERE.parent.parent/'far/data/outside.json').read_text()); P = np.array(o['points']).reshape(-1, 3); k = np.hypot(P[:, 0] + 3800, P[:, 1] + 2870) < 5000
    w = np.where(road, figure.smooth(8, 60, d), figure.smooth(8, 200, d)); w = np.where(y > -2560, np.maximum(w, figure.smooth(-2560, -2530, y)), w)
    back = np.minimum(LinearNDInterpolator(P[k, :2], P[k, 2])(x, y), g + 15); z = np.where(g < -8.8, -13, gaussian_filter((g + up*.45)*w + (back - 1.5)*(1 - w), .6))
    n = len(xs); i = np.arange(len(ys)*n).reshape(len(ys), n); a, b_, e, f = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]; q = [inside[:-1, :-1], inside[1:, 1:], inside[:-1, 1:], inside[1:, :-1]]
    ok = np.logical_and.reduce(q) & (np.maximum.reduce([z[:-1, :-1], z[1:, 1:], z[:-1, 1:], z[1:, :-1]]) > -12.9)
    t = np.vstack([np.stack([a[ok], b_[ok], e[ok]], 1), np.stack([a[ok], e[ok], f[ok]], 1)]); u, t = np.unique(t, return_inverse=True); v = np.stack([x, y, z], -1).reshape(-1, 3)[u]
    v, t = simplify(v.astype(np.float32) - np.float32([*CENTRE, 0]), t.reshape(-1, 3), target_count=target)
    def seen(X, Y, Z):
        """Points in metres from the monument that some eye sees over the land and trees."""
        got = np.zeros(len(X), bool); k = np.linspace(.004, .75, 190)[:, None]
        for ex, ey, ez in EYES: px, py = X + (ex - X)*k, Y + (ey - Y)*k; got |= (map_coordinates(hs, ((py - ha[0])/2, (px - ha[0])/2), order=1, cval=-13)*(np.hypot(px - X, py - Y) > 14) - 99*(np.hypot(px - X, py - Y) <= 14) < Z + (ez - Z)*k).all(0)
        return got
    # houses: walls and a hipped or flat roof
    F = Faces(); level = RegularGridInterpolator((ys - cy, xs - cx), z, bounds_error=False, fill_value=None); c = np.array([p.centroid.coords[0] for p in polys]); m = [A.mask([list(p.exterior.coords)], ha) for p in polys]; tall = np.array([np.percentile(hs[q], 60) if q.any() else -99 for q in m]); see = seen(c[:, 0], c[:, 1], tall + 1); many = 0
    order = sorted(np.nonzero(see)[0], key=lambda i: -polys[i].area*(1.5 if c[i][1] > 0 else 1)*min(tall[i] - level(c[i][::-1])[0], 25))
    for i in order[:150]:
        q = np.array(polys[i].minimum_rotated_rectangle.exterior.coords)[:4]; q = q if np.hypot(*(q[1] - q[0])) > np.hypot(*(q[2] - q[1])) else np.roll(q, -1, 0); foot = min(level(p[::-1])[0] for p in q) - .5; L, W = np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[1])); red = W < 16; mid = q.mean(0); u_ = (q[1] - q[0])/L
        top = max(tall[i] - (1 if red else 0), max(level(p[::-1])[0] for p in q) + 2.2); wall = srgb(rng.choice(['d9d4c8', 'cfc6b6', 'd8ccb4', 'c4b8a4', 'e0dcd2'])); tile = srgb(rng.choice(['9c5a42', 'a8634a', '8d5240'])) if red else srgb('a7a29a'); many += 1
        for j in range(4): p0, p1 = q[j], q[(j + 1) % 4]; F.quad((*p0, foot), (*p1, foot), (*p1, top), (*p0, top), wall, (*((p0 + p1)/2 - mid), 0))
        if red: e0, e1 = ((*(mid + s_*u_*(L/2 - W*.4)), top + min(W*.3, 3)) for s_ in (-1, 1)); q3 = [(*p, top) for p in q]; F.quad(q3[0], q3[1], e1, e0, tile, (*((q[0] + q[1])/2 - mid), 5)); F.quad(q3[2], q3[3], e0, e1, tile, (*((q[2] + q[3])/2 - mid), 5)); F.tri(q3[1], q3[2], e1, tile, (*u_, 1)); F.tri(q3[3], q3[0], e0, tile, (*-u_, 1))
        else: F.quad(*[(*p, top) for p in q], tile, (0, 0, 1))
    # trees and bushes: tops in the scan, and scrub on the slopes
    T = A.trees(hx, hy, hg, hs, binary_dilation(built, iterations=1), ha); T = np.stack([T[:, 0], T[:, 1], T[:, 3], T[:, 4]*rng.uniform(2.3, 3.4, len(T)), T[:, 5]], 1); slope = np.hypot(*np.gradient(gaussian_filter(hg, 1), 2.)); N = 26000; X, Y = rng.uniform(ha[0], -ha[0], N), rng.uniform(-150, 420, N); near = lambda q, X, Y: q[tuple(np.clip(np.rint((np.stack([Y, X]) - ha[0])/2).astype(int), 0, len(ha) - 1))]
    sl, zz = near(slope, X, Y), near(hg, X, Y); wild = (sl > np.where(zz > 55, .13, .28)) & (sl < 1.5) & (zz > -7) & (near(hs - hg, X, Y) < 2.5) & ~near(binary_dilation(built, iterations=2), X, Y); X, Y = X[wild], Y[wild]; h = rng.gamma(4., .55, len(X)) + 1.1; T = np.vstack([T, np.stack([X, Y, h, h*rng.uniform(2., 5.2, len(X)), np.full(len(X), 3.)], 1)])
    T = T[area.buffer(-6).contains(shapely.points(T[:, 0] + cx, T[:, 1] + cy)) & (abs(T[:, 0] + cx + 4107.6 - .1452*(T[:, 1] + cy + 2623.8)) > 30) & (np.hypot(T[:, 0], T[:, 1]) > 30)]; base = level(T[:, 1::-1]); up_ = level(T[:, 1::-1] + (6, 0)) - level(T[:, 1::-1] - (6, 0)); T = np.column_stack([T, base]); T = T[(base > -8) & seen(T[:, 0], T[:, 1], base + T[:, 2] + .5)]; print(len(T), 'trees and bushes seen')
    edge = seen(T[:, 0], T[:, 1], T[:, 5] - 3); keep = np.argsort(-(T[:, 2]*T[:, 3]*rng.uniform(.4, 1.6, len(T)) + 25*~edge))[:TREES]; T = T[keep]
    return v, t, (np.array(F.v), np.array(F.c), many), T, paint(look, area)

def paint(look, area):
    """The bank from above, row 0 in the south: scrub, dry grass, bare rock in layers on the steep parts, crowns, roads and roofs, with the small shades of the laser's heights."""
    import io; from PIL import Image
    x, y = np.meshgrid(np.arange(BOX[0], BOX[2], STEP) + STEP/2, np.arange(BOX[1], BOX[3], STEP) + STEP/2); g, s, b = look(x, y); up = np.clip(s - g, 0, None); wide, mid, fine, tiny = (blur(x.shape, v/STEP) for v in (45, 12, 3.4, 1.2)); so = lambda v, lo, hi: (lambda t: t*t*(3 - 2*t))(np.clip((v - lo)/(hi - lo), 0, 1))[..., None]
    gx, gy = np.gradient(gaussian_filter(g, 1.6), STEP)[::-1]; slope = np.hypot(gx, gy); mix = lambda c, d, t: c*(1 - t) + (srgb(d) if isinstance(d, str) else d)*t; c = np.zeros((*x.shape, 3)) + srgb('857c55')
    c = mix(c, '6b6c40', so(mid*.6 + wide*.6, -.6, .9)); c = mix(c, '9a8a66', so(mid*.8 - wide*.4 + fine*.3, .9, 1.7)); scrub = mix(np.zeros_like(c) + srgb('4a4f2d'), '363f25', so(fine + mid*.4, -.4, .9)); scrub = mix(scrub, '6c6340', so(mid*.8 + fine*.5 - wide*.3, .7, 1.6)*.75)          # dark scrub with dry patches
    c = mix(c, scrub, so(slope + .08*mid + .03*wide, .14, .34))
    band = np.sin((g + 1.6*mid*.6 + .9*wide)*1.05) + .55*np.sin(g*2.7 + 1.3*mid); rock = mix(np.zeros_like(c) + srgb('a8946c'), 'c6b48c', so(band, -.2, 1.1)); rock = mix(rock, '7d6c50', so(-band + .5*fine, .5, 1.5)); rock = rock*(1 + .08*tiny + .06*fine)[..., None]                                                    # yellow sandstone and grey marl in layers
    low = np.exp(-((g - 14)/13)**2)*.22; bare = so(slope + low + .16*mid + .10*fine + .08*wide, .92, 1.18)*(1 - so(up, 2.2, 4)); c = mix(c, rock, bare*.93)
    leaf = mix(np.zeros_like(c) + srgb('3a4627'), '4f5a30', so(mid*.7 + fine*.8, -.4, 1.2)); c = mix(c, leaf, so(up, .8, 2.2)*(1 - so(b, .2, .5)))
    px, py = x - CENTRE[0], y - CENTRE[1]; line = lambda L, w_: shapely.contains_xy(shapely.LineString(L).buffer(w_), px, py).astype(float); way = np.max([line(L, w_/2) for w_, L in A.ROADS], 0); way = np.maximum(way, shapely.contains_xy(shapely.Polygon(A.MOTORWAY), px, py)); c = mix(c, '7d7a76', gaussian_filter(way, .7)[..., None]*.9); c = mix(c, 'a39c8c', gaussian_filter(shapely.contains_xy(shapely.Polygon(A.PLAZA), px, py).astype(float), .7)[..., None])
    town = gaussian_filter((b > .5).astype(float), 11/STEP); c = mix(c, '8f897d', so(town + .02*fine, .13, .22)*so(-slope, -.3, -.16)*(1 - so(up, .8, 2))*.85); c = mix(c, '8a8272', so(b, .3, .8)); c = mix(c, '9a5f49', so(b, .7, .95)*so(-slope, -.4, -.25)*so(mid*.5 + wide*.6, -.7, -.3)*.9)
    quay = so(-g, 6.2, 7.0)*so(-slope, -.6, -.3); c = mix(c, '9b9382', quay*(1 - so(up, .8, 2))); c = mix(c, '6d6757', so(-g + .3*fine, 8.3, 9.0))                                                                 # the quay, wet stones at the water
    sun = np.array([-.62, -.35, .70]); lit = lambda h: (lambda a_, b_: (-a_*sun[0] - b_*sun[1] + sun[2])/np.sqrt(1 + a_*a_ + b_*b_))(*np.gradient(h, STEP)[::-1]); small = np.clip(lit(gaussian_filter(np.where(b > .1, g, s), .7)) - lit(gaussian_filter(g, 4)), -.5, .4); hollow = np.clip((gaussian_filter(s, 5) - s)*(b < .1), 0, 5)
    c = c*(1 + .75*small - .045*hollow)[..., None]*(1 + .05*fine + .04*tiny)[..., None]; out = io.BytesIO(); im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); im.save(HERE/'cache/bank.png'); im.save(out, 'webp', quality=72, method=6); return out.getvalue()

class Faces:
    def __init__(s): s.v, s.c = [], []
    def quad(s, a, b, c, d, col, out):
        """out: a direction on the side it is seen from."""
        if np.dot(np.cross(np.subtract(c, a), np.subtract(d, b)), out) < 0: b, d = d, b
        s.v += [a, b, c, a, c, d]; s.c += [col]*6
    def tri(s, a, b, c, col, out): s.v += [a, b, c] if np.dot(np.cross(np.subtract(b, a), np.subtract(c, a)), out) > 0 else [a, c, b]; s.c += [col]*3
    def box(s, x0, y0, z0, x1, y1, z1, col, top=None, slope=0):
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; k = [(x0 + slope, y0 + slope), (x1 - slope, y0 + slope), (x1 - slope, y1 - slope), (x0 + slope, y1 - slope)]
        for i in range(4): j = (i + 1) % 4; s.quad((*q[i], z0), (*q[j], z0), (*k[j], z1), (*k[i], z1), col, (q[i][0] + q[j][0] - x0 - x1, q[i][1] + q[j][1] - y0 - y1, 0))
        s.quad(*[(*p, z1) for p in k], col if top is None else top, (0, 0, 1))
def base():
    f = Faces(); stone, dark, panel, marble = srgb('b3aa99'), srgb('958c7c'), srgb('8d6f58'), srgb('cfc9bd'); spring = ARCH - GATE; arc = [(GATE*math.cos(a), spring + GATE*math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    rows = np.linspace(FOOT - .8, spring, 13)
    for k in range(4):
        ca, sa = math.cos(k*math.pi/2), math.sin(k*math.pi/2); R = lambda x, y, z: (x*ca - y*sa, x*sa + y*ca, z); shade = lambda c: c*(1 + .012*rng.standard_normal())
        for z0, z1 in zip(rows, rows[1:]):
            for s in (1, -1):                                                   # outer wall beside the opening, then the inner wall of the pillar
                h0, h1 = half(z0), half(z1)
                for a, b in ((0, .4), (.4, .75), (.75, 1)):
                    p = [(s*(GATE + (h0 - GATE)*a), h0, z0), (s*(GATE + (h0 - GATE)*b), h0, z0), (s*(GATE + (h1 - GATE)*b), h1, z1), (s*(GATE + (h1 - GATE)*a), h1, z1)]; f.quad(*[R(*q) for q in p], shade(stone), R(0, 1, 0))
                f.quad(*[R(*q) for q in ((s*GATE, GATE, z0), (s*GATE, h0, z0), (s*GATE, h1, z1), (s*GATE, GATE, z1))], shade(dark), R(-s, 0, 0))
        for (x0, z0), (x1, z1) in zip(arc, arc[1:]):                             # over the arch and its vault up to the diagonal of the crossing
            f.quad(*[R(*q) for q in ((x0, half(z0), z0), (x1, half(z1), z1), (x1, half(TOP), TOP), (x0, half(TOP), TOP))], shade(stone), R(0, 1, 0))
            f.quad(*[R(*q) for q in ((x0, abs(x0), z0), (x0, half(z0), z0), (x1, half(z1), z1), (x1, abs(x1), z1))], dark*.8, R(-x0 - x1, 0, -.1))
        for s in (1, -1): f.quad(*[R(*q) for q in ((s*GATE, half(spring), spring), (s*half(spring), half(spring), spring), (s*SLIM, SLIM, TOP), (s*GATE, SLIM, TOP))], shade(stone), R(0, 1, 0))
        y = half(CHAPEL) - .7
        for z0, z1, c, yy in ((FOOT - .8, DOOR, marble, y + .3), (DOOR, CHAPEL, panel, y)): f.quad(*[R(*q) for q in ((GATE, yy, z0), (-GATE, yy, z0), (-GATE, yy, z1), (GATE, yy, z1))], c, R(0, 1, 0))
        f.quad(*[R(*q) for q in ((GATE, y, CHAPEL), (-GATE, y, CHAPEL), (-GATE, 0, CHAPEL), (GATE, 0, CHAPEL))], dark, (0, 0, 1))
    for k in range(4):                                                        # the platform's railing: thicker than in life, or it is gone across the river
        ca, sa = math.cos(k*math.pi/2), math.sin(k*math.pi/2); put = lambda x0, x1, z0, z1: f.box(*(min(v) for v in zip(*((x*ca - y*sa, x*sa + y*ca) for x in (x0, x1) for y in (SLIM - .2, SLIM)))), z0, *(max(v) for v in zip(*((x*ca - y*sa, x*sa + y*ca) for x in (x0, x1) for y in (SLIM - .2, SLIM)))), z1, srgb('6e7072'))
        put(-SLIM, SLIM, TOP + 1.7, TOP + 1.95); [put(x - .1, x + .1, TOP, TOP + 1.7) for x in np.linspace(-SLIM + .1, SLIM - .1, 9)]
    e = SLIM; f.quad(*[(x*SLIM, y*SLIM, FLOOR) for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1))], srgb('a99b8b'), (0, 0, 1))
    tile = srgb('8f8f78')
    for x0, y0, x1, y1 in ((-e, e - .4, e, e), (-e, -e, e, -e + .4), (-e, -e + .4, -e + .4, e - .4), (e - .4, -e + .4, e, e - .4)): f.box(x0, y0, FLOOR, x1, y1, TOP + .004, tile, srgb('c9c1b2'))
    f.box(-3.65, -3.65, FLOOR, 3.65, 3.65, TABLE - .4, tile, slope=.35); f.box(-4.33, -4.33, TABLE - .4, 4.33, 4.33, TABLE, srgb('55534f'), srgb('b3aa99'))
    v = np.array(f.v); return v, np.arange(len(v)).reshape(-1, 3), np.array(f.c)

def body():
    """The figure stands on the shallow dome of the table, its hem hides the joint."""
    V, T, C = [], [], []; n = 0; want = dict(robe=2400, belt=300, blouse=2600, heart=800, cuffs=500, hands=1500, head=3400)
    for name, v, t in [m for m in figure.shapes(.1) if m[0] != 'heart'] + list(figure.shapes(.14, ('heart',))):      # the loose rays get few enough triangles only from a coarser grid
        v, t = simplify(v.astype(np.float32), t.astype(np.int32), target_count=want[name]); edge = np.linalg.norm(v[t][:, 0] - v[t][:, 1], axis=1)
        c = srgb('a99d8a')*(1 + .05*np.sin(v[:, 2:3]*5.2) + .04*rng.standard_normal((len(v), 1))); V.append(v + (0, 0, TOP)); T.append(t + n); C.append(c); n += len(v)
    return np.vstack(V), np.vstack(T), np.vstack(C)

def main():
    c, s = math.cos(TURN), math.sin(TURN); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); V, T, C, W = [], [], [], []; n = 0
    land, tris, (hv, hc, many), trees, photo = bank()
    for name, (v, t, col), flag in (('bank', (land, tris, np.zeros((len(land), 3))), 255), (f'{many} houses', (hv, np.arange(len(hv)).reshape(-1, 3), hc), 128), ('base', base(), 0), ('figure', body(), 0)):      # the 4th colour byte: 255 the bank with its picture, 128 houses
        print(name, len(t), 'triangles'); V.append(v if flag else v@M.T); T.append(t + n); C.append(col); n += len(v); W.append(np.full(len(v), flag, np.uint8))
    V, T, C = np.vstack(V), np.vstack(T), np.vstack(C); assert len(T) + 2*len(trees) <= 30000 and np.isfinite(V).all() and np.isfinite(trees).all(), len(T)
    top = V[:, 2].max(); assert abs(top - 208.3) < .6, top
    C = np.hstack([np.clip(C, 0, 255), np.concatenate(W)[:, None]]).astype(np.uint8); out = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype('<f4'); tr = np.hstack([out(trees[:, [0, 1, 5]]), trees[:, 2:5].astype('<f4')])
    (HERE/'far.bin').write_bytes(struct.pack('<4I', len(V), 3*len(T), len(tr), len(photo)) + out(V).tobytes() + C.tobytes() + T.astype('<u4').tobytes() + tr.tobytes() + photo); print('far.bin', len(T), 'triangles and', len(tr), 'trees,', round((HERE/'far.bin').stat().st_size/1e6, 2), 'MB, picture', len(photo)//1000, 'kB, top', round(float(top), 1))
if __name__ == '__main__': main()
