# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Inside of the long line 15 tram for who rides in it: python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/tram15/build.py -- [--fast] [--relight: light of the last bake]
Frame while building: that of articulado.py (nose -y, z up over the rail, x > 0 left, middle of the car y = 0); soup.write of tram 28 turns it. An end is built with y outwards, d: side opposite the doors, and turned round for the front.
Writes inside.glb (nodes of the three bodies, pivots at the joints) and inside.json"""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; VEH = HERE.parents[1]; CACHE = VEH / 'cache/inside/tram15'; sys.path[:0] = [str(HERE), str(HERE.parent / 'tram28'), str(VEH)]
import kit, soup as S, split, pictures as X
from kit import rbox, tube, lathe, unit
from surf import fillet
A = split.module(); Y_MID, Y_END, JOINT, BOGIE = A.Y_MID, A.Y_END, A.JOINT, A.BOGIE
LOW, HIGH, POD, STEP, TOP, IN = .362, .626, .64, .494, 2.598, -.056      # floors, underside of the ceiling, depth of the wall behind the skin
TINT = dict(cream=('plain', (.73, .715, .665)), low=('plain', (.54, .525, .485)), cove=('plain', (.79, .775, .73)), grey=('plain', (.36, .365, .355)), pod=('plain', (.27, .275, .27)), dark=('plain', (.10, .103, .108)), black=('plain', (.030, .030, .032)), fold=('plain', (.25, .253, .26)), yellow=('plain', (.88, .57, .030)), shell=('plain', (.62, .62, .59)), red=('plain', (.55, .03, .02)), leather=('plain', (.030, .032, .040)), steel=('metal', (.48, .475, .46)), perf=('perf', (1, 1, 1)), rib=('rib', (1, 1, 1)), floor=('floor', (1, 1, 1)), cloth=('cloth', (1, 1, 1)), note=('note', (1, 1, 1)))
MEAN = dict(plain=.90, metal=.78, perf=.52, rib=.25, floor=.20, cloth=.045, note=.35)      # brightness of the bands, for the light that they throw back
SEAT = iter(range(999))
class Mesh(kit.Mesh):
    """uv: metres on the band of the material; none given (nan): from above, the side or the front, face by face"""
    def add(s, v, f, mat, n=None, uv=None, **k):
        v = np.asarray(v, float).reshape(-1, 3)
        if n is None: v, f, n, _ = kit.facet(v, f)
        return super().add(v, f, mat, n, np.full((len(v), 2), np.nan) if uv is None else uv, **k)

# ---------- small things
def box(M, x, y, z, mat, r=0.): x, y, z = map(sorted, (x, y, z)); M.put(rbox((x[1] - x[0], y[1] - y[0], z[1] - z[0]), r, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)), mat)
def rod(M, p, r, mat, k=8): M.put(tube(np.asarray(p, float), r, k), mat)
def quad(M, p, mat, n, uv=None): M.add(p, [(0, 1, 2, 3)], mat, np.tile(np.asarray(n, float), (4, 1)), uv)
def flat(M, x0, x1, y0, y1, z, mat, up=1): quad(M, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, up))
def sign(M, name, c, w, right, up, h=None, off=.0025):
    """A sign of the sheet round the point c; its height follows from its picture"""
    *_, a, b = X.REG[name]; h = h or w * b / a; r, t = unit(np.asarray(right, float)), unit(np.asarray(up, float)); n = np.cross(r, t); c = np.asarray(c, float) + n * off; assert abs(n[1]) > .8 or n @ (-c[0], 0, 1.6 - c[2]) > 0, (name, c, n); M.add(np.array([c - r * w / 2 - t * h / 2, c + r * w / 2 - t * h / 2, c + r * w / 2 + t * h / 2, c - r * w / 2 + t * h / 2]), [(0, 1, 2, 3)], 'note', np.tile(n, (4, 1)), [X.place(name, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))])
def disc(M, c, r, n, mat, h=.004, k=8): v, f, _ = lathe([(0, h), (r * .8, h), (r, 0)], k, axis=int(np.abs(n).argmax())); v = v * (1 if sum(n) > 0 else -1); M.add(v, f, mat, at=c)
def pole(M, x, y, z0, z1=TOP, r=.017, stop=0): 
    rod(M, [(x, y, z0), (x, y, z1)], r, 'yellow', 10)
    for z, s in ((z0, 1), (z1, -1)): rod(M, [(x, y, z), (x, y, z + s * .012)], r + .016, 'black' if s < 0 else 'steel', 10)
    if stop: box(M, (x - .028, x + .028), (y - .026, y + .026), (z0 + 1.05, z0 + 1.17), 'yellow', .006); [sign(M, 'button', (x, y + s * .026, z0 + 1.115), .044, (-s, 0, 0), (0, 0, 1)) for s in (-1, 1)]
def rail(M, x, y0, y1, z=2.15): rod(M, [(x, y0, TOP), (x, y0, z + .05), (x, y0 + np.sign(y1 - y0) * .05, z), (x, y1 - np.sign(y1 - y0) * .05, z), (x, y1, z + .05), (x, y1, TOP)], .0145, 'yellow', 8); [rod(M, [(x, y, TOP), (x, y, TOP - .010)], .028, 'black', 8) for y in (y0, y1)]
def cloth(a):
    """Places on the cloth for a cushion: its length along the band, so that nothing is mirrored, and every cushion another shift, turn and side"""
    k = next(SEAT); q = a - (a.min(0) + a.max(0)) / 2; W = X.N / X.BAND['cloth'][2]; return np.c_[k * .618034 % 1 * W + q[:, 1] * (1, -1)[k % 2], .21 + (k * .37 % 1 - .5) * .035 + q[:, 0] * (1, -1)[k // 2 % 2]]
def slab(M, P, rings, mat, R, at, shut=False):
    """Outline P (x, z) laid out in rings (inset, y): the seat shells and their cushions. The first ring faces back, the last is closed"""
    e = unit(np.roll(P, -1, 0) - P); no = np.stack([e[:, 1], -e[:, 0]], -1); m = unit(no + np.roll(no, 1, 0)); k = len(P); v = np.vstack([np.c_[(P - m * i)[:, 0], np.full(k, y), (P - m * i)[:, 1]] for i, y in rings]); c = len(rings) - 1; f = [q[::-1] for q in kit.quads(len(rings), k, 2)] + [(c * k, c * k + i, c * k + i + 1) for i in range(1, k - 1)] + [(0, i + 1, i) for i in range(1, k - 1)] * shut; q = v[list(f[0])]; f = f if np.cross(q[1] - q[0], q[2] - q[0]) @ np.r_[m[0][0], 0, m[0][1]] > 0 else [g[::-1] for g in f]; a = v[:, [0, 2]]; uv = cloth(a) if mat == 'cloth' else (a - a.min(0)) * .42 + .01; v, f, n, uv = kit.facet(v, f, 64, uv); M.add(v, f, mat, n, uv, R=R, at=at)
def seat(M, x, y, z, s, foot=True):
    """Pale shell, blue cloth with the net of lines, steel hoop on the back; the passenger looks along s"""
    turn = np.diag([s, s, 1.]) if s > 0 else np.diag([-1., -1, 1]); tilt = kit.rot('X', 7.5); lay = kit.rot('X', 90); B = fillet(np.array([(-.205, -.30), (.205, -.30), (.205, .33), (-.205, .33)]), [.022, .022, .042, .042], 4); C = fillet(np.array([(-.21, -.23), (.21, -.23), (.21, .19), (-.21, .19)]), [.022, .022, .045, .045], 4); at = np.array([x, y, z])
    back, pan = np.array([0, -.235, .735]), np.array([0, 0, .425])      # built looking to +y
    slab(M, B, [(.030, -.026), (.004, -.018), (0, .006), (.006, .013), (.022, .010)][1:], 'shell', turn @ tilt, at + turn @ back, True); slab(M, B * (.90, .925), [(0, .006), (.004, .028), (.04, .039)], 'cloth', turn @ tilt, at + turn @ back)
    flip = np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]]); slab(M, C, [(.05, -.045), (.006, -.020), (0, -.004), (.006, .004), (.022, .002)], 'shell', turn @ flip, at + turn @ pan); slab(M, C * (.90, .90), [(0, 0), (.004, .024), (.04, .036)], 'cloth', turn @ flip, at + turn @ pan)
    if foot: box(M, (x - .13, x + .13), (y - .15, y + .12), (z, z + .39), 'pod')
    F = lambda a, b, c: at + turn @ (back + tilt @ np.array([a, b, c])); rod(M, [F(-.078, -.008, .32)] + [F(-.078 * math.cos(w), -.012, .385 + .078 * math.sin(w)) for w in np.linspace(0, np.pi, 8)] + [F(.078, -.008, .32)], .0115, 'steel', 6)

# ---------- shell of the room, y from the joint outwards
COVE = np.array([(.815, 2.590), (.900, 2.575), (1.100, 2.475), (1.130, 2.452), (1.146, 2.430)])
def wide(y): return 1. if y <= 10.36 else (min(1.162, A.on(y, 2.46)[0, 0] - .03) / 1.162)
def cove(y): c = COVE.copy(); w = wide(y); c[:, 0] = .815 + (c[:, 0] - .815) * (1.146 * w - .815) / .331; return np.c_[c[:, 0], np.full(len(c), y), c[:, 1]]
def ceiling(M, y0, y1, lamps=True, step=1.22):
    """As in the photo: holes in the middle, ribbed air strip, lamp strip, and a sloping panel down to the windows; joints between the pieces"""
    Y = np.linspace(y0, y1, max(1, round((y1 - y0) / step)) + 1); g = .003
    for s in (-1, 1): quad(M, [(0, y0, 2.604), (s * .84, y0, 2.604), (s * .84, y1, 2.604), (0, y1, 2.604)], 'black', (0, 0, -1))
    for i, (a, b) in enumerate(zip(Y, Y[1:])):
        flat(M, -.535, .535, a + g, b - g, TOP, 'perf', -1)
        if lamps and i % 3 == 1:      # flap with a frame and four catches
            c, w = (a + b) / 2, .34; [box(M, x, y, (TOP - .005, TOP), 'cove') for x, y in (((-.36, .36), (c - w - .02, c - w)), ((-.36, .36), (c + w, c + w + .02)), ((-.36, -.34), (c - w, c + w)), ((.34, .36), (c - w, c + w)))]; [disc(M, (x, y, TOP - .005), .011, (0, 0, -1), 'steel') for x in (-.35, .35) for y in (c - .25, c + .25)]
        for s in (-1, 1):
            q = lambda x0, x1, z, m, uv=None: quad(M, [(s * x0, a + g, z), (s * x1, a + g, z), (s * x1, b - g, z), (s * x0, b - g, z)], m, (0, 0, -1), uv)
            q(.540, .560, TOP - .004, 'cove'); q(.562, .622, TOP + .002, 'rib', [(a, .001), (a, .047), (b, .047), (b, .001)]); q(.624, .640, TOP - .006, 'cove'); quad(M, [(s * .640, a, TOP - .006), (s * .640, a, TOP + .005), (s * .640, b, TOP + .005), (s * .640, b, TOP - .006)], 'cove', (s, 0, 0))
            if lamps: quad(M, [(s * .642, a + .012, TOP + .001), (s * .795, a + .012, TOP + .001), (s * .795, b - .012, TOP + .001), (s * .642, b - .012, TOP + .001)], 'lamp_inside', (0, 0, -1), [(0, .02), (0, .98), (1, .98), (1, .02)])
            else: q(.642, .795, TOP + .001, 'cove')
            q(.797, .815, 2.590, 'cove')
            K = np.linspace(a, b, 2 if b <= 10.4 else 7); P = np.array([cove(y) for y in K]) * (s, 1, 1); t = unit(np.gradient(COVE, axis=0)); n = np.c_[-np.abs(t[:, 1]), 0 * t[:, 0], -np.abs(t[:, 0])] * (s, 1, 1); M.add(P.reshape(-1, 3), kit.quads(len(K), 5), 'cove', np.tile(n, (len(K), 1))); P = np.array([cove(y) for y in (a - .0015, a + .0015)]) * (s, 1, 1) + n * .0012; M.add(P.reshape(-1, 3), kit.quads(2, 5), 'dark', np.tile(n, (2, 1)))
            if b < 10.4: [disc(M, (s * x, y, 2.575 - (x - .9) * .5), .008, (0, 0, -1), 'steel', .005, 6) for x in (.925, 1.075) for y in (a + .05, b - .05)]
def lining(M, q, y0, y1, wins, doors=(), joint=True):
    """Wall on side q with its windows (rubber round them), a rail under the glass and a heating duct along the floor"""
    o = Mesh(); H = [(a + .02, b - .02) for a, b in wins]; ys = sorted({y0, y1, *(v for w in wins for v in (max(w[0] - .002, y0), w[1] + .002)), *(v for w in doors for v in w)}); Z = A.rows(LOW - .01, 1.189, 2.4355, 2.440); E = [(a - .022 if y0 < a else a, b + .022) for a, b in H]; inn = lambda y, z: any(a < y < b and 1.189 < z < 2.4355 for a, b in E) or any(a < y < b for a, b in doors)
    A.grid(o, ys, Z, lambda y, z: 'low' if z < 1.15 else 'cream', IN, back=True, skip=inn)
    for a, b in H: A.grid(o, [a - .022, a, b, b + .022] if y0 < a else [a, b, b + .022], A.rows(1.189, 1.211, 2.428, 2.4355), lambda *k: 'black', IN - .0035, back=True, skip=lambda y, z: a < y < b and 1.211 < z < 2.428)
    solid = [y0] + sorted(v for w in doors for v in w) + [y1]
    for a, b in zip(solid[::2], solid[1::2]):
        if b - a > .25: A.grid(o, [a, b], [1.128, 1.150], lambda *k: 'grey', IN - .008, back=True); A.grid(o, [a, b], [1.150, 1.151], lambda *k: 'grey', IN - .008, back=True)
    for w, v in zip(wins, wins[1:]):      # joint of the panels in the middle of a window post
        y = (w[1] + v[0]) / 2
        if not any(a < y < b for a, b in doors): A.grid(o, [y - .002, y + .002], [1.189, 2.4355], lambda *k: 'black', IN - .001, back=True)
    M.join(o, mirror=q < 0)
def portal(M, y, n):
    """Folds round the way through at the end of a body, seen along -n (n: 1 or -1 along y), and the white bar with the dot sign over it"""
    y = y + n * .004; p = [(-.80, LOW - .01), (-.80, 2.36), (.80, 2.36), (.80, LOW - .01)]; o = [(-1.16, LOW - .01), (-1.16, 2.62), (1.16, 2.62), (1.16, LOW - .01)]; [quad(M, [(a[0], y, a[1]), (b[0], y, b[1]), (d[0], y, d[1]), (c[0], y, c[1])], 'black', (0, n, 0)) for a, b, c, d in zip(p, p[1:], o, o[1:])]; N = 7
    for i in range(N):
        t = i / (N - 1); x, z, r = .80 + .022 + .315 * t, 2.36 + .016 + .20 * t, .05 + .10 * t; P = fillet(np.array([(-x, .30), (-x, z), (x, z), (x, .30)]), [0, r, r, 0], 6); P[:, 1] = np.maximum(P[:, 1], LOW - .01); e = unit(np.gradient(P, axis=0)); m = np.stack([-e[:, 1], e[:, 0]], -1); w = np.where(np.abs(m[:, 0]) > .5, .026, .018); a = np.linspace(0, np.pi, 6); V = np.array([np.c_[P[:, 0] + m[:, 0] * w * math.cos(k), np.full(len(P), y + n * .040 * math.sin(k)), P[:, 1] + m[:, 1] * w * math.cos(k)] for k in a]); q = np.array([np.c_[m[:, 0] * math.cos(k), np.full(len(P), n * math.sin(k)), m[:, 1] * math.cos(k)] for k in a]); M.add(V.reshape(-1, 3), kit.quads(6, len(P)), 'fold', q.reshape(-1, 3))
    b = y + n * .045; box(M, (-.66, .66), (b, b + n * .075), (2.452, TOP), 'shell', .012); sign(M, 'led', (0, b + n * .075, 2.524), 1.16, (-n, 0, 0), (0, 0, 1), .088)
def seams(M, z, ys, steel=None):
    """Welded joints between the sheets of the floor; at the end of a body the steel strip of photo 1"""
    [flat(M, -1.10, 1.10, y - .003, y + .003, z + .0025, 'dark') for y in ys]
    if steel: flat(M, -1.10, 1.10, steel - .012, steel + .012, z + .0025, 'steel')
def high(M, d):
    """Floor over the bogie of an end: one step in the aisle, seats two and two"""
    e = .30; flat(M, -e, e, 7.66, 7.92, STEP, 'floor')
    for x0, x1, y, z0, z1 in ((-e, e, 7.66, LOW, STEP), (-e, e, 7.92, STEP, HIGH), (e, 1.15, 7.72, LOW, HIGH), (-1.15, -e, 7.72, LOW, HIGH)): quad(M, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], 'pod', (0, -1, 0)); box(M, (x0, x1), (y - .004, y + .030), (z1 - .024, z1 + .003), 'yellow', .003)
    for s in (-1, 1): quad(M, [(s * e, 7.66, LOW), (s * e, 7.92, LOW), (s * e, 7.92, HIGH), (s * e, 7.66, HIGH)], 'pod', (-s, 0, 0)); quad(M, [(s * e, 7.66, LOW), (s * e, 7.72, LOW), (s * e, 7.72, STEP), (s * e, 7.66, STEP)], 'pod', (s, 0, 0))
    for y, s in ((8.15, -1), (8.98, 1), (9.83, -1)): [seat(M, x, y, HIGH, s) for x in (-.925, -.50, .50, .925)]
def machine(M, d):
    """Yellow ticket machine beside the first door, its sign above it"""
    x0, x1 = -d * .76, -d * 1.13; box(M, (x0, x1), (2.44, 2.76), (LOW + .10, 1.62), 'yellow', .014); box(M, (x0 - d * .03, x1), (2.46, 2.74), (LOW, LOW + .10), 'dark'); sign(M, 'machine', (x0, 2.60, 1.36), .25, (0, d, 0), (0, 0, 1)); box(M, (x0, x0 + d * .012), (2.50, 2.70), (.80, .98), 'dark', .004); rod(M, [(x0 + d * .03, 2.80, LOW), (x0 + d * .03, 2.80, 1.74), (x0, 2.80, 1.80), (x1, 2.80, 1.80)], .0145, 'yellow')
    c = -d * .95; box(M, (c - .15, c + .15), (2.60, 2.62), (1.86, 2.28), 'yellow', .006); [sign(M, 'tickets', (c, 2.61 + s * .010, 2.07), .285, (-s, 0, 0), (0, 0, 1), .40) for s in (-1, 1)]; [rod(M, [(c + a, 2.61, 2.27), (c + a, 2.61, 2.58)], .008, 'steel', 6) for a in (-.11, .11)]
def end(front):
    d = -1 if front else 1; M = Mesh(); far = 10.34 if front else 11.36; edge = 10.573
    flat(M, -1.15, 1.15, Y_END, 7.72, LOW, 'floor'); [flat(M, a, b, 7.72, 10.40, HIGH, 'floor') for a, b in ((-1.15, -.30), (.30, 1.15))]; flat(M, -.30, .30, 7.92, 10.40, HIGH, 'floor'); flat(M, -.93, .93, 10.40, 11.60, HIGH, 'dark' if front else 'floor'); ceiling(M, Y_END, 10.36); ceiling(M, 10.36, 11.36, False, .5)
    for q in (-1, 1): right = q == -d; lining(M, q, Y_END, edge, A.WINDOWS[-1 if right else 1], A.DOORS if right else ())
    portal(M, Y_END, 1); high(M, d); seams(M, LOW, (3.60, 5.23, 6.85), Y_END + .035); seams(M, HIGH, (9.40,))
    for i, y in enumerate((2.95, 3.75, 4.62, 5.42, 6.35, 7.15)): [seat(M, d * x, y, LOW, 1 if i % 2 == 0 else -1) for x in (.925, .50)]
    for y, s in ((4.87, 1), (5.59, -1)): seat(M, -d * .925, y, LOW, s)
    box(M, (d * 1.085, d * 1.15), (Y_END + .06, 7.72), (LOW, LOW + .15), 'grey', .012)      # duct of the heating
    X0 = -d * .62; [pole(M, X0, y, LOW, stop=i % 2 == 0) for i, y in enumerate((2.86, 4.47, 5.99, 7.66 - .06))]; rail(M, X0, 2.96, 7.50); pole(M, d * .27, 4.19, LOW, stop=1); rail(M, d * .30, 2.80, 7.40)
    pole(M, -d * .275, 8.57, HIGH); pole(M, d * .275, 9.40, HIGH, stop=1); rail(M, -d * .34, 7.95, 10.15, 2.30); rail(M, d * .34, 7.95, 10.15, 2.30)
    for y, s in ((4.47, 1), (5.99, -1)):      # screens between door and seat: panel below, glass above, yellow tube round it
        a, b = -d * .66, -d * 1.125; box(M, (a, b), (y - .012, y + .012), (LOW + .06, 1.14), 'grey', .006); quad(M, [(a, y, 1.16), (b, y, 1.16), (b, y, 1.86), (a, y, 1.86)], 'glass_inside', (0, s, 0)); rod(M, [(X0, y, 1.15), (b, y, 1.15)], .013, 'yellow'); rod(M, [(X0, y, 1.87), (b, y, 1.87)], .013, 'yellow')
    for i, (a, b) in enumerate(A.DOORS):      # over the doors a box with the plan of the line; beside them bars and notices; before them the yellow field
        P = lambda x, y, z: (-d * x, y, z); y0, y1 = a - .03, b + .03; quad(M, [P(.822, y0, 2.592), P(1.005, y0, 2.456), P(1.005, y1, 2.456), P(.822, y1, 2.592)], 'cove', (d * .596, 0, -.803)); quad(M, [P(1.005, y0, 2.456), P(1.15, y0, 2.456), P(1.15, y1, 2.456), P(1.005, y1, 2.456)], 'cove', (0, 0, -1)); [quad(M, [P(.822, y, 2.592), P(1.005, y, 2.456), P(1.15, y, 2.456), P(1.15, y, 2.592)], 'cove', (0, s, 0)) for y, s in ((y0, -1), (y1, 1))]; r = np.array([0, d * 1., 0]); u = np.array([d * .183, 0, .136]); c = np.array([-d * .9135, (a + b) / 2, 2.524]); sign(M, 'route', c, 1.30, r, u, .152); sign(M, 'exit', c + (0, d * .735, 0), .12, r, u) if i else None
        for y, s in ((a - .055, -1), (b + .055, 1)): rod(M, [(-d * 1.135, y, 1.02), (-d * 1.075, y, 1.06), (-d * 1.075, y, 1.84), (-d * 1.135, y, 1.88)], .012, 'yellow')
        sign(M, 'step', (-d * .975, (a + b) / 2, LOW), b - a, (0, d, 0), (-d, 0, 0), .30); sign(M, 'doors', (-d * (1.2 + IN - .001), b + .115, 1.60), .11, r, (0, 0, 1)); sign(M, 'hammer', (-d * (1.2 + IN - .001), b + .115, 1.98), .075, r, (0, 0, 1))
    sign(M, 'priority', (d * (1.2 + IN - .001), 4.452, 1.98), .10, (0, -d, 0), (0, 0, 1)); sign(M, 'nosmoke', (d * (1.2 + IN - .001), 6.0, 2.10), .13, (0, -d, 0), (0, 0, 1)); sign(M, 'hammer', (d * (1.2 + IN - .001), 7.71, 2.0), .085, (0, -d, 0), (0, 0, 1))
    slope = lambda s, y, n, w: sign(M, n, (s * 1.0, y, 2.525), w, (0, -s, 0), (-s * .2, 0, .1)); slope(d, 3.6, 'poster', .29); slope(d, 6.9, 'poster2', .29); slope(-d, 8.75, 'rules', .28); slope(d, 9.55, 'poster', .29); slope(d, 5.2, 'rules', .28); slope(-d, 5.22, 'poster2', .29)
    v, f, _ = lathe([(.070, 0), (.070, -.018), (.062, -.022), (.052, -.050), (.030, -.068)], 14, axis=2); M.add(np.r_[v, [(0, 0, -.074)]], f, 'black', at=(.18, 5.25, TOP)); disc(M, (.18, 5.25, TOP - .066), .032, (0, 0, -1), 'black', .008, 14)      # camera
    if front: machine(M, d); cab(M)
    else:
        x0, x1 = -d * .80, -d * 1.13; box(M, (x0, x1), (2.44, 2.76), (LOW, 1.30), 'grey', .02); box(M, (x0 - d * .06, x1), (2.48, 2.72), (1.30, 1.46), 'pod', .02); sign(M, 'rules', (x0, 2.60, 1.02), .27, (0, d, 0), (0, 0, 1)); rod(M, [(x0 + d * .04, 2.80, LOW), (x0 + d * .04, 2.80, 1.50), (x1, 2.80, 1.82)], .0145, 'yellow'); tail(M)
    return M
def tail(M):
    """Rear end: bench of three before the rear window, pale lining round it"""
    seats = [seat(M, x, 11.20, HIGH + .06, -1, False) for x in (-.46, 0, .46)]; box(M, (-.74, .74), (11.02, 11.60), (HIGH, HIGH + .46), 'pod', .01); box(M, (-.86, .86), (11.50, 11.66), (HIGH, 1.44), 'low', .015); box(M, (-.84, .84), (11.46, 11.70), (1.432, 1.462), 'grey', .008)
    [pole(M, x, 10.55, HIGH, stop=1) for x in (-.62, .62)]; keep, A.back = A.back, lambda o, T, mat, dd: found.append((T, mat)); found = []; o = Mesh()
    try: A.nose(A.Mesh(), False)
    finally: A.back = keep
    for T, mat in found:
        if mat != 'dash': continue
        v, n = T.v[0], T.n[0]; f = [q for q in T.f if max(q) < len(v)]; o.add(v - n * .018, [q for q in f if v[list(q), 2].max() < 2.62 and v[list(q), 2].min() > .62], 'cream', -n)
    M.join(o).join(o, mirror=True)
def cab(M):
    """Wall behind the driver and what shows through its panes; places as in articulado.inside()"""
    y0, y1 = 10.34, 10.37; box(M, (-1.13, 1.13), (y0, y1), (HIGH, 1.30), 'cream'); box(M, (-1.14, 1.14), (y0, y1), (2.30, 2.60), 'cream'); [box(M, (x - .025, x + .025), (y0 - .006, y1 + .006), (1.30, 2.30), 'black', .004) for x in (-1.115, -.36, .36, 1.115)]; box(M, (-1.13, 1.13), (y0 - .006, y1 + .006), (1.285, 1.325), 'black', .004); box(M, (.385, 1.09), (y0, y1), (1.32, 2.30), 'cream'); [quad(M, [(a, y0 + .015, 1.32), (b, y0 + .015, 1.32), (b, y0 + .015, 2.30), (a, y0 + .015, 2.30)], 'glass_inside', (0, -1, 0)) for a, b in ((-1.09, -.385), (-.335, .335))]
    [box(M, (x - .003, x + .003), (y0 - .003, y0 + .01), (HIGH + .02, 1.285), 'black') for x in (-.36, .36)]; rod(M, [(.29, y0, 1.18), (.29, y0 - .05, 1.18), (.19, y0 - .05, 1.18)], .010, 'steel', 6); sign(M, 'rules', (.74, y0, 1.86), .42, (1, 0, 0), (0, 0, 1)); sign(M, 'nosmoke', (.74, y0, 1.56), .20, (1, 0, 0), (0, 0, 1)); sign(M, 'exit', (0, y0, 2.40), .20, (1, 0, 0), (0, 0, 1)); sign(M, 'poster', (-.74, y0, 1.03), .42, (1, 0, 0), (0, 0, 1))
    q = np.array([(11.70, .90), (11.70, 1.10), (11.56, 1.17), (11.36, 1.40), (11.26, 1.50), (11.14, 1.55), (11.02, 1.54), (10.97, 1.46), (11.02, 1.20), (11.10, .90)])[::-1]; k = len(q); x = np.interp(q[:, 1], [1.1, 1.5], [.84, .74]); v = np.r_[np.c_[x, q], np.c_[-x, q]]; M.add(v, [(a, (a + 1) % k, k + (a + 1) % k, k + a) for a in range(k)] + [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))], 'dark'); u = (0, -.05, .26)
    sign(M, 'desk', (-.30, 10.990, 1.34), .56, (1, 0, 0), u, off=.006); sign(M, 'dial', (.12, 10.990, 1.34), .185, (1, 0, 0), u, off=.006); sign(M, 'screen', (.50, 10.990, 1.34), .27, (1, 0, 0), u, off=.006); box(M, (-.78, .78), (11.08, 11.60), (HIGH, .95), 'dark', .02); rod(M, [(.62, 10.98, 1.20), (.62, 10.86, 1.24), (.62, 10.84, 1.32)], [.012, .012, .022], 'black', 8)
    X0 = .12; box(M, (X0 - .16, X0 + .16), (10.60, 10.86), (HIGH, .98), 'pod', .02)
    for size, at in (((.50, .48, .12), (X0, 10.76, 1.04)), ((.48, .12, .66), (X0, 10.52, 1.38)), ((.28, .09, .18), (X0, 10.50, 1.80))): M.put(kit.pillow(size, 4, 4, at), 'leather')
    rod(M, [(-.88, 10.45, .82), (-.88, 10.45, 1.18), (-.88, 10.45, 1.22)], [.055, .055, .025], 'red', 12); box(M, (-.905, -.855), (10.42, 10.48), (1.215, 1.27), 'black', .006)
def middle():
    M = Mesh(); W = [(0, 1.565)]; o = Mesh(); L = Mesh()
    for q in (-1, 1): lining(L, q, 0, Y_MID, W)
    M.join(L).join(L, A.FLIP); ceiling(M, -Y_MID, Y_MID); [portal(M, s * Y_MID, -s) for s in (-1, 1)]; seams(M, LOW, (0,)); flat(M, -1.15, 1.15, -Y_MID, Y_MID, LOW, 'floor')
    for s in (-1, 1):      # floor plate that turns in the joint, with its steel ring
        c = (0, s * JOINT, LOW + .004); a = np.linspace(0, 2 * np.pi, 37)[:-1]; r = .845; v = np.c_[np.cos(a) * r, np.sin(a) * r, 0 * a] + c; M.add(v, [(0, i, i + 1) for i in range(1, 35)], 'floor', np.tile([0, 0, 1.], (36, 1)))
        for r0, r1, z in ((.795, .815, .0006), (.62, .626, .0006)): e = np.r_[np.c_[np.cos(a) * r0, np.sin(a) * r0, 0 * a + z], np.c_[np.cos(a) * r1, np.sin(a) * r1, 0 * a + z]] + c; M.add(e, kit.quads(2, 36, 2), 'steel' if r1 > .8 else 'dark', np.tile([0, 0, 1.], (72, 1)))
        box(M, (s * .285, s * 1.15), (-1.40, 1.40), (LOW, POD), 'pod', .01); box(M, (s * .280, s * .305), (-1.40, 1.40), (POD - .022, POD + .002), 'yellow', .003)
        for y, f in ((-1.13, 1), (-.31, -1), (.31, 1), (1.13, -1)): [seat(M, s * x, y, POD, f) for x in (.50, .925)]
        pole(M, s * .27, s * .72, LOW, stop=1); rail(M, s * .34, -1.60, 1.60)
        sign(M, ('poster', 'poster2')[s > 0], (s * 1.0, s * .55, 2.525), .29, (0, -s, 0), (-s * .2, 0, .1)); sign(M, 'rules', (s * 1.0, -s * .75, 2.525), .28, (0, -s, 0), (-s * .2, 0, .1)); sign(M, 'hammer', (s * (1.2 + IN - .001), s * 1.67, 1.98), .085, (0, -s, 0), (0, 0, 1)); sign(M, 'priority', (s * (1.2 + IN - .001), -s * 1.67, 1.98), .10, (0, -s, 0), (0, 0, 1))
    return M

# ---------- triangles, light, file
def pieces(M, L=.36):
    """Corners of all triangles by band: every face cut where its band of the sheet ends (there it goes back, mirrored, so no seam shows) and into lengths the light needs"""
    V, N, U = (np.concatenate(a) for a in (M.v, M.n, M.uv)); out = {}
    def cut(P, k, w):
        """Convex pieces cut at every whole multiple of w of column k"""
        done = []
        for p in P:
            a, b = p[:, k].min(), p[:, k].max(); g = np.arange(math.floor(a / w + 1e-6) + 1, math.ceil(b / w - 1e-6)) * w
            for c in g:
                x = p[:, k] - c; lo, hi = [], []
                for i in range(len(p)):
                    j = (i + 1) % len(p)
                    if x[i] <= 0: lo.append(p[i])
                    if x[i] >= 0: hi.append(p[i])
                    if x[i] * x[j] < 0: q = p[i] + (p[j] - p[i]) * (x[i] / (x[i] - x[j])); lo.append(q); hi.append(q)
                if len(lo) > 2: done.append(np.array(lo))
                p = np.array(hi)
                if len(p) < 3: break
            if len(p) > 2: done.append(p)
        return done
    for f, m in zip(M.f, M.m):
        q = list(f); p, n, u = V[q], N[q], U[q]
        if m in ('lamp_inside', 'glass_inside'): band, tint, P = m, (1, 1, 1), [np.c_[p, n, np.nan_to_num(u)]]
        else:
            band, tint = TINT[m]
            if m == 'note': P = [np.c_[p, n, u]]
            else:
                if np.isnan(u).any(): a = int(np.abs(n.mean(0)).argmax()); u = p[:, [(1, 2), (0, 2), (1, 0)][a]]
                y, h, px = X.BAND[band]; H = (h - 2 * X.PAD) / px; P = cut([np.c_[p, n, u]], 7, H); P = cut(P, 6, L) if np.ptp(u[:, 0]) > L * 1.2 else P; P = [c.copy() for c in P]
                for c in P: k = math.floor(c[:, 7].mean() / H); t = c[:, 7] / H - k; t = np.clip(1 - t if k % 2 else t, 0, 1); c[:, 7] = 1 - (y + X.PAD + t * (h - 2 * X.PAD)) / X.N; c[:, 6] *= px / X.N
        O = out.setdefault(band, [[], [], [], []])
        for c in P: i = [j for k in range(1, len(c) - 1) for j in (0, k, k + 1)]; c = c[i]; O[0].append(c[:, :3]); O[1].append(unit(c[:, 3:6])); O[2].append(c[:, 6:8]); O[3].append(np.tile(np.asarray(tint, float), (len(c), 1)))
    return {m: [np.concatenate(a) for a in O] for m, O in out.items()}
def outer():
    """What stands round the room: the body without its old inside, street and houses"""
    out = []; seen = []; A.pantograph = lambda *a: None; keep, kit.empty = kit.empty, lambda *a: None
    class Any(str):
        def __setitem__(s, *a): pass
    A.finish = lambda M, name, *a, **k: seen.append((name, M)) or Any(name); A.build(None, 0); kit.empty = keep; col = dict(yellow=(.60, .36, .02), white=(.62, .61, .57), grey=(.22, .22, .22), wall=(.6, .57, .48), fold=(.06, .06, .06))
    for name, M in seen:
        if any(q in name for q in ('wheel', 'bogie', 'brand', 'wiper', 'mirror')): continue
        by = {}; [by.setdefault(col.get(m.rstrip('+'), (.05, .05, .05)), []).extend((f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)) for f, m in zip(M.f, M.m) if m[0] != '~' and m.rstrip('+') not in ('glass', 'glass_screen', 'inner', 'lens', 'note', 'text', 'blind') and m[:4] not in ('lamp', 'sign')]; V = np.concatenate(M.v); out += [(V, f, c) for c, f in by.items()]
    out.append((np.array([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)]), [(0, 1, 2), (0, 2, 3)], (.30, .29, .27))); [out.append((np.array([(s * 9, -60, 0), (s * 9, 60, 0), (s * 9, 60, 12), (s * 9, -60, 12)]), [(0, 1, 2), (0, 2, 3)], (.42, .38, .32))) for s in (-1, 1)]; return out
def worn(band, w):
    """Dirt no repeating picture can give: dark floor edges and a walked path, grey lower walls"""
    p, n, c = w[0], w[1], w[3].copy(); r = np.random.default_rng(5); K = r.normal(0, 1, (24, 3)) * 4; k = np.cos(p @ K.T + r.uniform(0, 6.3, 24)).sum(1) / 24 ** .5 * 1.41
    if band == 'floor': aisle = np.exp(-(p[:, 0] / .40) ** 4); drag = np.cos(p @ (K * (1, .12, 1)).T + r.uniform(0, 6.3, 24)).sum(1) / 24 ** .5 * 1.41; c *= ((.74 + .34 * aisle) * (1 + .05 * drag))[:, None] * (1 + (1 - aisle)[:, None] * (.03, 0, -.05))
    if band == 'plain': low = np.clip((.62 - p[:, 2]) / .25, 0, 1) * (np.abs(p[:, 1]) < 7.7); c *= ((1 + .035 * k) * (1 - .28 * low))[:, None]
    if band == 'cloth': c *= (1 + .09 * k)[:, None]
    w[3] = np.clip(c, 0, 1.6)
def lift(band, w, curve=.42, hue=.12):
    """As in tram 28: the walk has one exposure, set for the street, so the dark parts come up; hidden corners take the light of their neighbours"""
    e, t = w[5].copy(), w[4]; bad = e.mean(1) < .002
    for _ in range(12):
        s, k = np.zeros_like(e), np.zeros(len(e))
        for a in range(3):
            for b in ((a + 1) % 3, (a + 2) % 3): g = ~bad[t[:, b]]; np.add.at(s, t[g, a], e[t[g, b]]); np.add.at(k, t[g, a], 1)
        q = bad & (k > 0)
        if not q.any(): break
        e[q] = s[q] / k[q, None]; bad &= ~q
    v = np.maximum(e.mean(1, keepdims=True), 1e-4); up = (w[0][:, 2:] > 2.45) & (w[1][:, 2:] < -.2); x = np.where(up, np.clip(.95 * (v / .5) ** .22, .42, 1), np.clip(.95 * (v / .5) ** curve, .07, .92)); h = np.where(up, 0, hue); x = x * (1 - h + h * e / v); w[5] = x * np.minimum(1, S.AO / np.maximum((w[3] * x).max(1, keepdims=True), 1e-6))
def materials():
    t = lambda n: dict(index='@' + n)
    return dict(skin=dict(pbrMetallicRoughness=dict(baseColorTexture=t('skin_c'), metallicRoughnessTexture=t('skin_orm')), occlusionTexture=t('skin_orm'), normalTexture=t('skin_n')), lamp_inside=dict(emissiveFactor=[0, 0, 0], emissiveTexture=t('lamp_c'), extras=dict(lit_strength=1), pbrMetallicRoughness=dict(baseColorFactor=[.34, .34, .31, 1], roughnessFactor=.5, metallicFactor=0)),
        glass_inside=dict(alphaMode='BLEND', doubleSided=True, extensions=dict(KHR_materials_ior=dict(ior=1.5)), pbrMetallicRoughness=dict(baseColorFactor=[.30, .33, .33, .07], roughnessFactor=.05, metallicFactor=0)))
BODY = dict(front=(1, (0, -JOINT, 0)), middle=(None, (0, 0, 0)), rear=(1, (0, JOINT, 0)))
def shape():
    """The three bodies welded, band by band: {(body, band): [points, normals, uv, tint, triangles]}"""
    F = Mesh().join(end(True), A.FLIP); return {(b, k): w for b, M in (('front', F), ('middle', middle()), ('rear', end(False))) for k, w in S.weld(pieces(M)).items()}
def light(W, samples):
    L = {}; n = 0
    for (b, k), w in W.items():
        if k == 'glass_inside': continue
        L[k if k == 'lamp_inside' else f'{b} {k}'] = [*w[:3], w[3] * MEAN.get(k, 1), w[4]] if k != 'lamp_inside' or k not in L else [np.concatenate([L[k][i], w[i]]) for i in range(4)] + [np.vstack([L[k][4], w[4] + len(L[k][0])])]
    S.bake(L, outer(), lamps=1.2, samples=samples); return {k: w[5] for k, w in L.items() if len(w) > 5}
def groups(W):
    out = []
    for b, (_, at) in BODY.items():
        P = {}
        for (q, k), w in W.items():
            if q != b: continue
            m = k if k in ('lamp_inside', 'glass_inside') else 'skin'; w = w if len(w) > 5 else [*w, np.full_like(w[3], .25)]; o = P.get(m); P[m] = list(w) if o is None else [np.concatenate([o[i], w[i]]) for i in range(4)] + [np.vstack([o[4], w[4] + len(o[0])]), np.concatenate([o[5], w[5]])]
        out.append((f'articulado_{b}_0', None, at, {m: P[m] for m in ('skin', 'lamp_inside', 'glass_inside') if m in P}))
    return out
def seats():
    """Places for the visitor, best first; three.js frame round the middle of the car: x right, y over the rail, z back"""
    sit = lambda x, y, z, s, turn, body: dict(eye=[round(-x * .955, 3), round(z + 1.20, 3), round(y + s * .06, 3)], turn=turn, stand=False, body=f'articulado_{body}_0'); up = lambda x, z, y, turn, body: dict(eye=[x, round(z + 1.62, 3), y], turn=turn, stand=True, body=f'articulado_{body}_0')      # s: way the passenger looks along y (front: -1)
    return dict(seats=[sit(.925, -8.98, HIGH, -1, 24, 'front'), sit(.925, -4.62, LOW, -1, 45, 'front'), sit(-.925, -8.98, HIGH, -1, -45, 'front'), sit(.925, -.31, POD, -1, 45, 'middle'), sit(.925, 8.15, HIGH, -1, 45, 'rear'), sit(0, 11.20, HIGH + .06, -1, 0, 'rear'), up(0, HIGH, -9.95, 0, 'front'), up(.10, LOW, -3.3, 12, 'front'), up(0, LOW, 0, 0, 'middle'), up(.10, LOW, 5.2, 0, 'rear')],
        doors=[dict(at=a, side='right', leaves=[f'articulado_door_{n}{i}_{k}_0' for k in (1, 2)]) for a, n, i in ((3.603, 'front', 1), (6.852, 'front', 2), (-3.603, 'rear', 1), (-6.852, 'rear', 2))],
        walk=[[*b, f'articulado_{n}_0'] for b, n in (([-.12, -10.05, .12, -7.92], 'front'), ([-.12, -7.92, .12, -7.55], 'front'), ([-.10, -7.55, .45, -2.067], 'front'), ([.45, -7.45, .95, -6.25], 'front'), ([.45, -4.20, .95, -3.00], 'front'), ([-.12, -2.067, .12, 2.067], 'middle'), ([-.10, 2.067, .45, 7.55], 'rear'), ([-.12, 7.55, .12, 7.92], 'rear'), ([.45, 3.00, .95, 4.20], 'rear'), ([.45, 6.25, .95, 7.45], 'rear'), ([-.12, 7.92, .12, 10.30], 'rear'))],
        floors=[[-12, HIGH], [-7.92, STEP], [-7.66, LOW], [7.66, STEP], [7.92, HIGH]], joints=[-JOINT, JOINT], bogie=BOGIE, hide=['articulado_inside_front_0', 'articulado_inside_middle_0', 'articulado_inside_rear_0'], glass=['l15_glass', 'l15_glass_screen', 'glass_inside'], bodies=[f'articulado_{b}_0' for b in BODY])
def main():
    CACHE.mkdir(parents=True, exist_ok=True); W = shape(); (HERE / 'inside.json').write_text(json.dumps(seats(), indent=1)); keep = CACHE / 'light.npz'
    if '--raw' not in sys.argv:
        if '--relight' not in sys.argv: np.savez(keep, **light(W, 40 if '--fast' in sys.argv else 200))
        L = np.load(keep)
        for (b, k), w in W.items():
            if f'{b} {k}' in L: e = L[f'{b} {k}']; assert len(e) == len(w[0]), 'shape changed since the last bake'; w.append(e); worn(k, w); lift(k, w)
    tris, calls = S.write((CACHE / 'raw.glb') if '--raw' in sys.argv else HERE / 'inside.glb', groups(W), materials(), HERE / 'tex'); print({f'{b} {k}': len(w[4]) for (b, k), w in W.items()}); assert tris <= 150000 and calls <= 12, (tris, calls)
if __name__ == '__main__': main()
