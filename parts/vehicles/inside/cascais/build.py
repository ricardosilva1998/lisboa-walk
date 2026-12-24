# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Inside of the Cascais line train for somebody who rides: inside.glb, inside.json. Car 3 (the trailer) in full after the photos 11, 12, 13 of cache/train, cars 2 and 4 simple, as seen through the end doors. What is guessed stands in NOTES.md.
    python3 tools/slot.py uv run --with numpy --with pillow --with scipy --with shapely --with trimesh --with embreex python parts/vehicles/inside/cascais/build.py [quick]
Frame of a car, as in train.py: x right, y forward, z up from the rail, origin in the middle of the car. One side is built for x > 0 and turned round for the other, so no lettering is mirrored."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.append(str(HERE.parent / 'ferry')); import tex_in as X, inkit as K, ferry as F
from shapely.geometry import Polygon, box
F.X = X; Mesh, bx, tube, lathe, plate, at, torus, beam, rrect = F.Mesh, F.bx, F.tube, F.lathe, F.plate, F.at, F.torus, F.beam, F.rrect
FL, LN, OLD, CREST = 1.261, 1.447, 1.455, 3.465      # floor, my wall, the present wall 8 mm behind it, middle of the ceiling
LEN = dict(cab=19.25, motor=19.0, trailer=19.0); DOORS = dict(cab=((2.50, 8.55, 16.95),) * 2, motor=((2.30, 8.30, 16.70), (2.30, 10.70, 16.70))); DOORS['trailer'] = DOORS['motor']; GAP, PANE = .52, (2.115, 2.865)      # as train.py
SLOPE = [(.62, 3.445), (.84, 3.42), (1.08, 3.36), (1.25, 3.27), (1.38, 3.14), (LN, 2.985)]
RNG = np.random.default_rng(12); PAPERS = [0]
def unit(n): return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def wind(P, T, N): T = np.asarray(T, int); c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return np.where(((c * N[T].sum(1)).sum(1) < 0)[:, None], T[:, ::-1], T)
def quad(m, P, reg='white', want=None, r=(0, 0, 1, 1), mat='skin', cut=.62):
    """four corners, left foot first, round; r: part of the field; cut small, so that the baked light has corners"""
    P = np.asarray(P, float); a, b = [max(1, math.ceil(max(math.dist(P[i], P[j]), math.dist(P[k], P[l])) / cut)) for i, j, k, l in ((0, 1, 3, 2), (0, 3, 1, 2))]; u, v = [q.ravel() for q in np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1))]; w = lambda q: q[:, None]
    k = np.arange((a + 1) * (b + 1)).reshape(b + 1, a + 1); T = np.concatenate([np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:]], -1).reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 3)]); V = P[0] * w((1 - u) * (1 - v)) + P[1] * w(u * (1 - v)) + P[2] * w(u * v) + P[3] * w((1 - u) * v); U = at(reg, r[0] + (r[2] - r[0]) * u, r[1] + (r[3] - r[1]) * v) if reg in X.REG else reg
    fn = np.cross(P[1] - P[0], P[2] - P[0]); fn = fn / np.linalg.norm(fn); fn = -fn if want is not None and fn @ np.asarray(want, float) < 0 else fn; N = np.tile(fn, (len(V), 1)); F.keep(m, V, wind(V, T, N), U, mat, N)
def cross(m, s, d, x0, x1, h0, h1, reg, r=(0, 0, 1, 1), **k):
    """upright board across the car; d: +1 looks forward, -1 looks back"""
    a, b = (x1, x0) if d > 0 else (x0, x1); quad(m, [(a, s, h0), (b, s, h0), (b, s, h1), (a, s, h1)], reg, (0, d, 0), r, **k)
def along(m, x, d, s0, s1, h0, h1, reg, r=(0, 0, 1, 1), **k):
    a, b = (s0, s1) if d > 0 else (s1, s0); quad(m, [(x, a, h0), (x, b, h0), (x, b, h1), (x, a, h1)], reg, (d, 0, 0), r, **k)
def ring(m, hole, f, nrm, prof, uv, mat='skin'):
    """frame round a hole, smooth round the corners: prof [(outwards in the wall, out of the wall)]"""
    P = np.array(hole.exterior.coords)[:-1]; d = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); n = np.c_[d[:, 1], -d[:, 0]]; n = np.where((((P - P.mean(0)) * n).sum(1) < 0)[:, None], -n, n); L = []; k = len(P); i = np.arange(k); j = (i + 1) % k; nrm = np.broadcast_to(np.asarray(nrm, float), (k, 3))
    for a, b in prof: q = P + n * a; L.append(np.asarray(f(q[:, 0], q[:, 1])) + nrm * b)
    e = unit(f(P[:, 0] + n[:, 0] * .01, P[:, 1] + n[:, 1] * .01) - f(P[:, 0], P[:, 1]))
    for u, (a, b) in enumerate(zip(prof, prof[1:])): V = np.r_[L[u], L[u + 1]]; N = unit(nrm * (a[0] - b[0]) + e * (b[1] - a[1])); N = np.r_[N, N]; F.keep(m, V, wind(V, np.r_[np.c_[i, j, k + j], np.c_[i, k + j, k + i]], N), uv, mat, N)
def run(m, prof, a, b, reg, want, cut=1.11, seed=0):
    """profile [(x, z)] drawn along the car in pieces of `cut` metres; a field shows once a piece"""
    p = np.array(prof, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(1, round((b - a) / cut)); e = np.linspace(a, b, n + 1)
    for i, (y0, y1) in enumerate(zip(e, e[1:])): G = np.array([[(x, y, z) for x, z in p] for y in (y0, y1)]); m.grid(G, at(reg.format((i + seed) % 2), np.tile(L / max(L[-1], 1.10), 2), np.repeat([0., 1.], len(p))) if '{' in reg or reg in X.REG else reg, 'skin', want=want)
def put(m, o, M=np.eye(3), t=(0, 0, 0)):
    """o into m, turned by M, moved by t"""
    v, f, mt, n, uv = o.out(); F.keep(m, v @ np.asarray(M, float).T + t, f, uv, 'skin', n @ np.asarray(M, float).T); m.m[-len(f):] = list(mt)
def pieces(kind, s): L = LEN[kind]; c = sorted(s * (L / 2 - d) for d in DOORS[kind][s < 0]); e = .61; ends = [-L / 2, *(v for q in c for v in (q - e, q + e)), L / 2]; return [(a, b, (i > 0, i < len(c))) for i, (a, b) in enumerate(zip(ends[::2], ends[1::2]))], c
def bays(a, b, ends): a, b = a + (.52 if ends[0] else .10), b - (.52 if ends[1] else .10); n = max(1, round((b - a) / 1.42)); w = (b - a + .14) / n; return [(a + i * w, a + (i + 1) * w - .14) for i in range(n)] if b - a > .35 else []
# ---------- a seat: grey shell, patterned cloth in two cushions with a dark piping, blue loop at the corner beside the aisle, one armrest there
lean = lambda z: -.17 * (np.asarray(z, float) - .45)
SHELL = np.array([(1.125, .148, .010), (1.118, .160, .030), (1.085, .180, .046), (1.02, .207, .055), (.93, .214, .058), (.80, .216, .072), (.68, .217, .094), (.56, .217, .078), (.46, .216, .084), (.40, .212, .060), (.365, .200, .015)])      # height, half width, depth of the hump behind
PAN = np.array([(.02, .355, .47), (.16, .340, .462), (.30, .345, .466), (.40, .372, .468), (.452, .415, .452)])      # forward, underside, rim of the side
BACKC = np.array([(1.100, .128, .008), (1.088, .144, .022), (1.02, .183, .034), (.90, .191, .040), (.76, .192, .036), (.64, .193, .040), (.54, .193, .034), (.475, .192, .014)])      # height, half width, how thick
PANC = np.array([(.035, .468, .190), (.10, .470, .193), (.22, .466, .195), (.33, .478, .196), (.41, .480, .194), (.448, .466, .190), (.462, .440, .186)])      # forward, height, half width
def seat(m, x, y, d, aisle, red=False, arm=True):
    """foot of the back at (x, y) on the floor; d: looks along +y or -y; aisle: sign of x where the aisle is"""
    y = y + RNG.normal(0, .004); a = aisle * d; put3 = lambda P: np.asarray(P, float) * (d, d, 1) + (x, y, FL); c = 2 if red else int(RNG.integers(0, 2)); g = int(RNG.integers(0, 2)); sh = np.array([-1, -1, -.955, -.80, -.42, 0, .42, .80, .955, 1, 1])
    def sheet(P, ref, reg, u, v):
        n, k = P.shape[:2]; i = np.arange(n * k).reshape(n, k); T = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)).reshape(-1, 3)); N = np.where(((N * ref).sum(1) < 0)[:, None], -N, N) * (d, d, 1); V = put3(P.reshape(-1, 3)); F.keep(m, V, wind(V, T, N), at(reg, u, v) if reg in X.REG else reg, 'skin', N)
    fy = lambda z: float(lean(z)) + .012      # front face of the shell
    G = np.array([[(w * q, fy(z) - [0, .018, .045, .058, .058 + .35 * t, .058 + .5 * t, .058 + .35 * t, .058, .045, .018, 0][j] * min(1, t / .05) - .0 * q, z) for j, q in enumerate(sh)] for z, w, t in SHELL]); G[0, :, 1] = fy(SHELL[0][0]); xx = G[..., 0].ravel(); sheet(G, np.c_[xx * 4, np.full(len(xx), -.6), np.repeat([6.] + [.2] * (len(G) - 2) + [-1.5], 11)], f'shell{g}', .5 + xx / .47, 1 - (1.125 - G[..., 2].ravel()) / .80)
    H = np.array([[(w * q, yy, max(un, rim - [0, .05, .09, .11, .115, .12, .115, .11, .09, .05, 0][j] * 1.6) if abs(q) > .9 else un) for j, q in enumerate(sh)] for (yy, un, rim), w in zip(PAN, (.216, .218, .218, .214, .200))]); H[:, 0, 2] = H[:, -1, 2] = PAN[:, 2]; H[:, 1, 2] = H[:, -2, 2] = PAN[:, 2] - .035; H[:, 2, 2] = H[:, -3, 2] = PAN[:, 1] + .015; H = np.concatenate([G[-1:], H]); xx = H[..., 0].ravel(); sheet(H, np.c_[xx * 6, np.repeat([-.5, 0, 0, 0, .4, 1.5], 11), np.full(len(xx), -.7)], f'shell{1 - g}', .5 + xx / .47, .30 - H[..., 1].ravel() * .5)
    # rims towards the cloth: one flat band of shell, one dark piping
    bw = lambda z: np.interp(np.minimum(z, 1.1), BACKC[::-1, 0], BACKC[::-1, 1]); Zs = SHELL[1:9, 0]
    for sg in (-1, 1):
        o = np.array([(sg * w, fy(z), z) for z, w, _ in SHELL[1:9]]); i = np.array([(sg * (bw(z) - .006), fy(min(z, 1.1)) + .0005, min(z, 1.1)) for z in Zs]); p, q = [np.array([(sg * (b - e), fy(z) + y_, z) for z, b, _ in BACKC]) for e, y_ in ((0, .0016), (.008, .007))]; m.grid(np.stack([put3(o), put3(i)], 1), 'shelledge', want=(0, d, 0)); m.grid(np.stack([put3(p), put3(q)], 1), 'piping', want=(0, d, 0))
        m.add(put3([(sg * .216, fy(.46), .46), (sg * .216, .02, .47), (sg * .212, fy(.40), .40)]), [(0, 1, 2)], 'shelledge', want=(sg * d, 0, 0))
    m.add(put3([(-.148, fy(1.125), 1.125), (.148, fy(1.125), 1.125), (.160, fy(1.118), 1.118), (bw(1.1) - .006, fy(1.1) + .0005, 1.1), (.006 - bw(1.1), fy(1.1) + .0005, 1.1), (-.160, fy(1.118), 1.118)]), [(0, 1, 3), (0, 3, 4), (1, 2, 3), (0, 4, 5)], 'shelledge', want=(0, d, 0)); m.add(put3([(-.216, fy(.5) + .001, .50), (.216, fy(.5) + .001, .50), (.216, .05, .43), (-.216, .05, .43)]), [(0, 1, 2), (0, 2, 3)], 'piping', want=(0, d, .3))
    q7 = np.array([-1, -.94, -.6, 0, .6, .94, 1]); B = np.array([[(w * q * .965, fy(z) + (t * [0.1, .75, 1, .88, 1, .75, .1][j]) + .004, z) for j, q in enumerate(q7)] for z, w, t in BACKC]); m.grid(np.stack([put3(B[0]), put3([(x_, fy(1.1), 1.1) for x_ in B[0, :, 0]])], 1), 'piping', want=(0, 0, 1)); xx = B[..., 0].ravel(); sheet(B, np.c_[xx * 5, np.full(len(xx), 1.), np.repeat([3.] + [.1] * 7, 7)], f'cloth{c}', .5 + xx / .42, 1 - (1.10 - B[..., 2].ravel()) / .71)
    C = np.array([[(w * q, yy, z - [.030, .008, 0, .008, 0, .008, .030][j]) for j, q in enumerate(q7)] for yy, z, w in PANC]); xx = C[..., 0].ravel(); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PANC[:, :2], axis=0), axis=1))]; sheet(C, np.c_[xx * 5, np.repeat([0, 0, 0, 0, .5, 2, 4.], 7), np.full(len(xx), 1.)], f'pan{c}', .5 + xx / .42, 1 - np.repeat(L, 7) / .434)
    for sg in (-1, 1): m.grid(np.stack([put3([(sg * w, yy, r) for (yy, _, r), w in zip(PAN, (.216, .218, .218, .214, .200))]), put3([(sg * np.interp(yy, PANC[:, 0], PANC[:, 2]), yy, np.interp(yy, PANC[:, 0], PANC[:, 1]) - .026) for yy, _, _ in PAN])], 1), 'shelledge', want=(0, 0, 1))
    m.add(put3(H[-1]), [(0, k, k + 1) for k in range(1, 10)], 'shelledge', want=(0, d, 0))
    # the loop: an oval ring of blue plastic, slanting over the cut corner
    k = np.linspace(-.80, math.pi + .35, 15); e1, e2 = np.array([.90, 0, -.436]), np.array([.436, 0, .90]); o = np.array([.146, 0, 1.098]); P = np.array([o + .118 * math.cos(t) * e1 + .080 * math.sin(t) * e2 for t in k]); P[:, 1] = [fy(z) - .019 for z in P[:, 2]]; P = P * (a, 1, 1); tube(m, put3(P), .0128, 'blue', 8, False)
    if arm:
        w = .029; P = np.array([(-.035, .500), (.150, .655), (.360, .668), (.372, .430)]); X0 = a * .222
        for (p, q), (t, h) in zip(zip(P, P[1:]), ((.040, .020), (.034, .022), (.038, .020))): beam(m, put3((X0, *p)), put3((X0, *q)), w * 1.5 if h == .022 else w, t if h != .022 else .026, 'shelledge')
        n = put3([(X0, .135, .684), (X0, .372, .698)]); beam(m, n[0], n[1], .046, .016, 'bluepad')
def pedestal(m, x, y, d, wall):
    """one steel post under a pair, a beam from it to the wall"""
    s0, s1 = sorted((y + d * .13, y + d * .235))
    for f, args in ((cross, (s1, 1, x - .05, x + .05)), (cross, (s0, -1, x - .05, x + .05)), (along, (x + .05, 1, s0, s1)), (along, (x - .05, -1, s0, s1))): f(m, *args, FL, FL + .345, 'legsteel')
    bx(m, x - .075, x + .075, s0 - .02, s1 + .02, FL, FL + .008, 'steel', skip='b'); bx(m, *sorted((x, wall)), y + d * .18 - .03, y + d * .18 + .03, FL + .285, FL + .345, 'steel', skip='tr')
def farseat(m, x, y, d, aisle, red=False):
    """for the neighbour cars: ten faces"""
    c = 2 if red else int(RNG.integers(0, 2)); q = lambda P: [(x + a, y + d * b, FL + z) for a, b, z in P]; w = .21
    quad(m, q([(-w, .03, .45), (w, .03, .45), (w * .93, -.08, 1.0), (-w * .93, -.08, 1.0)]), f'cloth{c}', (0, d, .2), (0, 0, 1, .85), cut=2); quad(m, q([(-w * .93, -.08, 1.0), (w * .93, -.08, 1.0), (.13, -.10, 1.12), (-.13, -.10, 1.12)]), f'cloth{c}', (0, d, .2), (0, .85, 1, 1), cut=2); quad(m, q([(-w, .45, .46), (w, .45, .46), (w, .03, .47), (-w, .03, .47)]), f'pan{c}', (0, 0, 1), cut=2)
    quad(m, q([(-w, -.08, .36), (w, -.08, .36), (w * .95, -.16, 1.0), (-w * .95, -.16, 1.0)]), 'shell0', (0, -d, 0), (0, 0, 1, .84), cut=2); quad(m, q([(-w * .95, -.16, 1.0), (w * .95, -.16, 1.0), (.13, -.11, 1.12), (-.13, -.11, 1.12)]), 'shell0', (0, -d, .2), (0, .84, 1, 1), cut=2); quad(m, q([(-w, -.08, .36), (w, -.08, .36), (w, .45, .40), (-w, .45, .40)]), 'farshell', (0, 0, -1), cut=2); quad(m, q([(-w, .45, .40), (w, .45, .40), (w, .45, .46), (-w, .45, .46)]), 'farshell', (0, d, 0), cut=2)
    for s in (-1, 1): quad(m, q([(s * w, -.08, .36), (s * w, .45, .40), (s * w, .45, .46), (s * w, .02, .47)]), 'farshell', (s, 0, 0), cut=2); quad(m, q([(s * w, -.08, .36), (s * w, .03, .45), (s * w * .94, -.08, 1.0), (s * w * .94, -.16, 1.0)]), 'farshell', (s, 0, 0), cut=2)
    bx(m, x + aisle * .1 - .05, x + aisle * .1 + .05, *sorted((y + d * .13, y + d * .23)), FL, FL + .38, 'steel', skip='bt'); P = [(x + aisle * (.128 + .1 * math.cos(t)), y - d * .12, FL + 1.10 + .06 * math.sin(t)) for t in np.linspace(0, math.tau, 9)]; tube(m, P, .011, 'blue', 4, False)
# ---------- one side, x > 0, from the wall by the floor to the middle of the ceiling
wallf = lambda x: (lambda h, z: np.c_[np.full(len(np.atleast_1d(h)), x), h, z])
def side(kind, s, far):
    o = Mesh(); L = LEN[kind]; y0, y1 = -L / 2 + .06, L / 2 - (1.50 if kind == 'cab' else .06); h0, h1 = sorted((s * y0, s * y1)); P, C = pieces(kind, s); inw = (-1, 0, 0)
    P = [(max(a, h0), min(b, h1), e) for a, b, e in P if min(b, h1) - max(a, h0) > .05]
    down = lambda p: np.tile([0, 0, -1.], (len(p), 1)); lo = lambda p: np.tile([-.6, 0, -1.], (len(p), 1)); run(o, SLOPE, h0, h1, 'ceils{}', lo, seed=s > 0); run(o, [(.555, 3.465), (.558, 3.445), (.62, 3.445)], h0, h1, 'navystrip', down, 1.6); run(o, [(.612, 3.4445), (.628, 3.4435)], h0, h1, 'chrome', down, 3.2)
    # floor under the seats, by the doors a more worn piece
    n = round((h1 - h0) / 1.11); e = np.linspace(h0, h1, n + 1)
    for i, (a, b) in enumerate(zip(e, e[1:])): dr = any(abs((a + b) / 2 - c) < .75 for c in C); u = (0, 1) if RNG.random() < .5 else (1, 0); quad(o, [(.345, a, FL - .0008), (LN, a, FL - .0008), (LN, b, FL - .0008), (.345, b, FL - .0008)], 'floor2' if dr else 'floor0', (0, 0, 1), (u[0], 0, u[1], 1), cut=.62 if far else .36)
    # tubes, close behind each other, a grey collar between
    n = round((h1 - h0) / .62); e = np.linspace(h0 + .02, h1 - .02, n + 1); r = .027
    for a, b in zip(e, e[1:]):
        k = np.linspace(-.25 * math.pi, 1.25 * math.pi, 5 if far else 8); g = np.array([[(.90 - r * math.cos(t), y, 3.384 - r * math.sin(t)) for t in k] for y in (a + .012, b - .012)]); o.grid(g, np.zeros((2 * len(k), 2)), 'lamp_inside', want=lambda p: p - np.c_[np.full(len(p), .90), p[:, 1], np.full(len(p), 3.384)])
        if not far: lathe(o, [(.012, -.0125), (.031, -.0125), (.031, .0125), (.012, .0125)], (.90, b, 3.386), (0, 1, 0), 'collar', 9)
    for a, b, ends in P:
        W = bays(*next((p, q, w) for p, q, w in pieces(kind, s)[0] if abs((max(p, h0) + min(q, h1)) - a - b) < 1e-6)); a_, b_ = a + (.055 * -1 if ends[0] else 0), b + (.055 if ends[1] else 0); mids = [(u[1] + v[0]) / 2 for u, v in zip(W, W[1:])]; cells = list(zip([a_, *mids], [*mids, b_])); W = [w for w in W if w[1] < h1]
        for i, (u, v) in enumerate(cells):
            g = (i + (s > 0)) % 2; along(o, LN, -1, u, v, FL + .22, 2.10, f'panel{g}', (0, 0, min(1, (v - u) / 1.57), 1)); holes = [rrect(w0, w1, *PANE, .035) for w0, w1 in W if u < (w0 + w1) / 2 < v]
            plate(o, box(u, 2.10, v, 2.90), holes, wallf(LN), lambda h, z, u=u, g=g: at(f'panel{g}', np.clip((h - u) / 1.57, 0, 1), .18 + (z - 2.10) / .97), inw, .7, .8)
            for hole in holes:
                if far: ring(o, hole, wallf(LN), inw, ((0, 0), (0, -.05)), 'gasket'); continue
                ring(o, hole, wallf(LN), inw, ((.014, .001), (.010, .006), (0, .006), (-.004, .001), (-.004, -.028)), 'gasket'); p = hole.buffer(-.003); x0, z0, x1, z1 = p.bounds; plate(o, p, [], wallf(LN + .027), lambda h, z: np.c_[.02 + .46 * (h - x0) / (x1 - x0), .02 + .96 * (z - z0) / (z1 - z0)], inw, 9, 9, 'inside_glass')
            if i and not far: along(o, LN - .003, -1, u - .012, u + .012, FL + .22, 2.10, 'frame', cut=.9)
        for q in mids:      # white post between two panes, standing proud, over the joint
            w = .055; k = int(RNG.random() < .22)
            if far: along(o, LN - .012, -1, q - w, q + w, 2.10, 2.90, 'post0'); continue
            G = [(LN, q + w), (LN - .018, q + w - .003), (LN - .026, q + w - .013), (LN - .026, q - w + .013), (LN - .018, q - w + .003), (LN, q - w)]; U = [0, .06, .16, .84, .94, 1]; Z = np.linspace(2.105, 2.885, 3); o.grid(np.array([[(x, h, z) for x, h in G] for z in Z]), at(f'post{k}', np.tile(U, 3), np.repeat((Z - 2.105) / .87, 6)), 'skin', want=lambda p, q=q: np.c_[np.full(len(p), -1.), (p[:, 1] - q) * 6, 0 * p[:, 0]])
        run(o, [(LN - .001, 2.900), (LN - .008, 2.897), (LN - .010, 2.892), (LN - .010, 2.990), (LN, 2.996)][2:], a_, b_, 'blue', lambda p: np.tile([-1., 0, 0], (len(p), 1)), 1.6); bx(o, LN - .024, LN, a_, b_, 2.070, 2.096, 'blue', skip='rfa' if not (ends[0] or ends[1]) else 'r')      # band under the ceiling, sill
        Z = [(1.392, FL), (1.392, FL + .215), (1.402, FL + .228), (LN, FL + .228)]; run(o, Z[:2], a_, b_, 'skirting' if far else 'heater', lambda p: np.tile([-1., 0, 0], (len(p), 1)), 1.57) if far else [along(o, 1.392, -1, u, v, FL + .012, FL + .215, 'heater', cut=.8) for u, v in zip(np.linspace(a_, b_, max(1, round((b_ - a_) / 1.5)) + 1), np.linspace(a_, b_, max(1, round((b_ - a_) / 1.5)) + 1)[1:])]; run(o, Z[1:], a_, b_, 'frame', lambda p: np.tile([-.5, 0, 1.], (len(p), 1)), 1.6)
        for h, sg, q in ((a_, -1, ends[0]), (b_, 1, ends[1])):
            if q: cross(o, h, sg, 1.392, LN, FL, FL + .228, 'frame'); quad(o, [(LN, h, FL), (OLD + .012, h, FL), (OLD + .012, h, 2.95), (LN, h, 2.95)], 'white', (0, sg, 0))
        # luggage rack: green glass on blue brackets, a steel rail in front
        r0, r1 = a + (.05 if ends[0] else .10), b - (.05 if ends[1] else .10); z = 2.915
        if far: quad(o, [(1.06, r0, z), (LN, r0, z), (LN, r1, z), (1.06, r1, z)], 'greenedge', (0, 0, -1)); along(o, 1.06, -1, r0, r1, z - .02, z + .02, 'steel', cut=2)
        else:
            quad(o, [(1.075, r0, z), (LN - .02, r0, z), (LN - .02, r1, z), (1.075, r1, z)], 'x', (0, 0, -1), mat='inside_glass') if False else plate(o, box(1.075, r0, LN - .02, r1), [], lambda x, h: np.c_[x, h, np.full(len(x), z)], lambda x, h: np.c_[.52 + .46 * (x - 1.075) / .36, .02 + .96 * (h - r0) / (r1 - r0)], (0, 0, -1), 2, 2, 'inside_glass'); [along(o, 1.075 - k * .0004, -k, r0, r1, z - .004, z + .004, 'greenedge', cut=2) for k in (1, -1)]
            tube(o, [(1.058, r0, z + .020), (1.058, r1, z + .020)], .013, 'chrome', 9)
            for h in sorted({*[round(v, 3) for v in mids], round(r0 + .05, 3), round(r1 - .05, 3)}):
                # a shallow blue tray under the glass, wide at the rail, rounded in front
                U = np.array([(1.047, .10, .006), (1.052, .135, .020), (1.075, .160, .030), (1.16, .165, .042), (1.30, .150, .060), (LN - .008, .135, .078)]); q = np.array([-1, -1, -.93, 0, .93, 1, 1]); e = np.array([0, .7, 1, 1, 1, .7, 0]); g = np.array([[(x, h + w * a, z - .006 - (y_ - .006) * b) for a, b in zip(q, e)] for x, w, y_ in U]); o.grid(g, 'blue', want=lambda p, h=h: np.c_[np.full(len(p), -.5), (p[:, 1] - h) * 5, np.full(len(p), -.8)]); o.add([(1.047, h - .10, z - .006), (1.047, h + .10, z - .006), (1.052, h + .135, z + .004), (1.052, h - .135, z + .004)], [(0, 1, 2), (0, 2, 3)], 'blue', want=(-1, 0, .1))
        # seats: the first half looks one way, the second half the other, so that two rows face each other
        u, v = a + (.18 if ends[0] else .05), b - (.18 if ends[1] else .05); m = int((v - u + .06) / .80); t = (v - u - .80 * m) / 2
        for i in range(m):
            d = 1 if i < m / 2 else -1; h = u + t + .80 * i + .40 - d * .19; red = (m == 1) or (ends[1] and i == m - 1 and m > 6)
            if far: [farseat(o, x, h, d, -1, red) for x in (1.195, .745)]; continue
            [seat(o, x, h, d, -1, red, x < 1) for x in (1.195, .745)]; pedestal(o, .72, h, d, 1.40)
        for h, q, f in ((a, ends[0], 1), (b, ends[1], -1)):
            if q: screen(o, h + f * .05, f, far)
    for i, c in enumerate(C):
        if not h0 < c < h1: continue
        hood(o, c, far)
        if not far:
            quad(o, [(LN - .16, c - .555, FL + .0015), (OLD + .02, c - .555, FL + .0015), (OLD + .02, c + .555, FL + .0015), (LN - .16, c + .555, FL + .0015)], 'tread', (0, 0, 1)); bx(o, LN - .164, LN - .155, c - .56, c + .56, FL, FL + .004, 'chrome', skip='b')
            for f in (-1, 1):      # beside the leaves: button in its steel plate, notices, the handle for danger
                h = c + f * .592; bx(o, LN - .006, LN + .001, h - .026, h + .026, FL + 1.02, FL + 1.20, 'steel', skip='r'); lathe(o, [(.020, 0), (.017, .012), (0, .014)], (LN - .006, h, FL + 1.14), (-1, 0, 0), 'button', 14); lathe(o, [(.008, 0), (0, .003)], (LN - .006, h, FL + 1.06), (-1, 0, 0), 'lens', 8)
            h = c + .80; bx(o, LN - .055, LN + .001, h - .06, h + .06, FL + 1.42, FL + 1.52, 'white', skip='r'); along(o, LN - .0565, -1, h - .055, h + .055, FL + 1.43, FL + 1.51, 'pull'); tube(o, [(LN - .06, h - .04, FL + 1.415), (LN - .085, h - .03, FL + 1.36), (LN - .085, h + .03, FL + 1.36), (LN - .06, h + .04, FL + 1.415)], .006, 'red', 6)
            along(o, LN - .0015, -1, c - .90, c - .79, FL + 1.24, FL + 1.35, 'hammer' if i % 2 else 'priority')
    return o
ARC = [(1.447, 2.965)] + [(.655 + .78 * math.cos(t) ** .85, 2.33 + .60 * math.sin(t)) for t in np.linspace(1.42, 0.0, 12) if False] + [(1.36, 2.955), (1.24, 2.925), (1.12, 2.875), (1.00, 2.80), (.90, 2.715), (.82, 2.615), (.765, 2.51), (.735, 2.40), (.725, 2.30)]
def screen(o, h, f, far):
    """green glass between door and seats: a quarter of a round above, a straight piece below, cream box with blue handles and a post at the aisle"""
    gl = Polygon(ARC + [(.725, 2.235), (LN, 2.235)]); low = box(.655, FL + .14, LN - .058, 2.175)
    if far: [plate(o, p, [], lambda x, z, f_=f_: np.c_[x, np.full(len(x), h + f_ * .004), z], 'farscreen', (0, f_, 0), 9, 9) for p in (gl, low) for f_ in (1, -1)]; bx(o, .53, .72, h - .035, h + .035, 2.17, 2.31, 'creamdark'); tube(o, [(.60, h, FL), (.60, h, 3.45)], .017, 'chrome', 6, False); return
    for p in (gl, low): x0, z0, x1, z1 = p.bounds; plate(o, p, [], lambda x, z: np.c_[x, np.full(len(x), h), z], lambda x, z: np.c_[.52 + .46 * (x - x0) / (x1 - x0), .02 + .96 * (z - z0) / (z1 - z0)], (0, f, 0), 9, 9, 'inside_glass')
    tube(o, [(x, h, z) for x, z in ARC], .0045, 'greenedge', 5, False); bx(o, .60, LN, h - .017, h + .017, 2.175, 2.235, 'cream'); bx(o, .655, LN - .055, h - .012, h + .012, FL + .115, FL + .145, 'frame')
    P = rrect(.525, .735, 2.150, 2.315, .02); e = .042; [plate(o, P, [], lambda x, z, k=k: np.c_[x, np.full(len(x), h + k * e), z], 'cream', (0, k, 0), 9, 9) for k in (1, -1)]; ring(o, P, lambda x, z: np.c_[x, np.full(len(x), h), z], (0, 1, 0), ((0, -e), (0, e)), 'cream')
    ring(o, P, lambda x, z: np.c_[x, np.full(len(x), h), z], (0, 1, 0), ((.0006, -.003), (.0006, .003)), 'slot')
    tube(o, [(.600, h, FL), (.600, h, 3.4455)], .0175, 'chrome', 10, False); [lathe(o, [(.040, 0), (.040, .006), (.0175, .014)], (.600, h, z), (0, 0, k), 'steel', 12) for z, k in ((FL, 1), (3.4447, -1))]
    for k in (1, -1): y = h + k * .060; tube(o, [(.700, h + k * .040, 2.215), (.700, y, 2.222), (.700, y + k * .010, 2.26), (.698, y + k * .014, 2.38), (.700, y + k * .010, 2.50), (.700, y, 2.538), (.700, h + k * .002, 2.548)], .0125, 'blue', 8)
    b0, b1 = sorted((h - f * .02, h - f * .20)); bx(o, .675, .935, b0, b1, FL + .02, FL + .42, 'steel', skip='b', faces=dict(l='legsteel', r='legsteel', a='legsteel', f='legsteel')); bx(o, .690, .920, b0 + .02, b1 - .02, FL + .4195, FL + .4215, 'slot', skip='b')      # bin on the side of the door
    # papers on both sides of the glass, 4 mm before it, their backs white
    i = (0, 1, 3, 2, 1, 0, 3)[PAPERS[0] % 7]; PAPERS[0] += 1; H = []
    if i < 3: H.append((1.13, 2.36, .285, .373, ('poster0', 'poster1', 'poster0')[i]))
    if i != 1: H.append((1.36 if i < 3 else 1.24, 2.44, .115, .153, ('rules', 'rules2')[i % 2]))
    for x, z, w, t, r in H: [cross(o, h + k * .0009, k, x - w / 2, x + w / 2, z, z + t, r, cut=.3) for k in (1, -1)]
def hood(o, c, far):
    """rounded box over the door: plan of the line, loudspeaker, lamp"""
    G = np.array([(LN, 2.900), (1.330, 2.894), (1.255, 2.905), (1.212, 2.940), (1.196, 2.995), (1.205, 3.090), (1.222, 3.200), (1.236, 3.278)]); e = .665; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=1))]; i0 = 2
    want = lambda p: np.c_[np.full(len(p), -1.), 0 * p[:, 0], np.where(p[:, 2] < 2.96, -1.2, .0)]; o.grid(np.array([[(x, y, z) for x, z in G[:i0 + 1]] for y in np.linspace(c - e, c + e, 3)]), 'cream', want=want); l = (L[i0:] - L[i0]) / (L[-1] - L[i0]); y = np.linspace(c + e, c - e, 4); o.grid(np.array([[(x, q, z) for x, z in G[i0:]] for q in y]), at('device', np.repeat(np.linspace(0, 1, 4), len(l)), np.tile(l, 4)), 'skin', want=want)
    P = Polygon([*G, (1.30, 3.235), (1.38, 3.14), (LN, 2.985)]); [plate(o, P, [], lambda x, z, k=k: np.c_[x, np.full(len(x), c + k * e), z], 'cream', (0, k, 0), 9, 9) for k in (1, -1)]
    if not far: [tube(o, [(x + .0, c + k * (e + .0005), z) for x, z in G[1:]], .003, 'collar', 4, False) for k in (1, -1)]
# ---------- ends: wall, door, display; the bellows behind
def end(m, y, d, far, swing=None):
    """wall at y that looks along d; swing: angle of the leaf, None: no leaf. In the neighbours only the end that looks at us has a passage"""
    top = 3.215; w = .40; roof = Polygon([(w, FL), (LN, FL), (LN, 2.985), *[(x, z) for x, z in SLOPE[::-1]][1:], (.555, 3.465), (w, 3.465)]); f = lambda x, z: np.c_[x, np.full(len(x), y), z]
    for s in (1, -1): plate(m, Polygon([(s * x, z) for x, z in roof.exterior.coords]), [], f, lambda x, z, s=s: at('endwall', np.clip((s * x - w) / 1.05, 0, 1), np.clip((z - FL) / 2.21, 0, 1)), (0, d, 0), .55, .6); bx(m, *sorted((s * (w + .02), s * (LN - .01))), *sorted((y, y + d * .012)), FL, FL + .10, 'skirting', skip='b')
    cross(m, y, d, -w, w, top, 3.465, 'endwall', (.1, .8, .8, 1)); cross(m, y + d * .031, d, -.44, .44, 3.262, 3.372, 'led'); bx(m, -.47, .47, *sorted((y, y + d * .030)), 3.245, 3.390, 'slot'); D = lambda a, b, o_: sorted((y + d * a, y + d * b))
    P = [(-w, FL), (-w, top), (w, top), (w, FL)]
    for a, b in zip(P, P[1:]): V = [(a[0], y + d * .02, a[1]), (b[0], y + d * .02, b[1]), (b[0], y - d * .064, b[1]), (a[0], y - d * .064, a[1])]; n = (0, 0, -1) if a[1] == b[1] else (-np.sign(a[0]), 0, 0); quad(m, V, 'frame', n)
    for a0, a1, z0, z1 in ((-w - .045, -w, FL, top + .045), (w, w + .045, FL, top + .045), (-w, w, top, top + .045)): cross(m, y + d * .02, d, a0, a1, z0, z1, 'frame')
    for q, s in ((w + .045, 1), (-w - .045, -1)): along(m, q, s, *D(0, .02, 0), FL, top + .045, 'frame')
    quad(m, [(-w, y + d * .06, FL + .002), (w, y + d * .06, FL + .002), (w, y - d * .06, FL + .002), (-w, y - d * .06, FL + .002)], 'tread', (0, 0, 1))
    # behind: outer face of this end, floor plate, half of the bellows
    q = y - d * .062; o_ = Polygon([(-.56, FL - .02), (.56, FL - .02), (.56, 3.30), (-.56, 3.30)]); plate(m, o_, [box(-w, FL - .02, w, top)], lambda x, z: np.c_[x, np.full(len(x), q), z], 'under', (0, -d, 0), 9, 9); quad(m, [(-.54, q, FL + .001), (.54, q, FL + .001), (.54, q - d * .262, FL + .001), (-.54, q - d * .262, FL + .001)], 'tread', (0, 0, 1))
    k = 7; e = [(.52 + (i % 2) * .035, q - d * .262 * i / (k - 1)) for i in range(k)]
    for (a, u), (b, v) in zip(e, e[1:]):
        for s in (1, -1): quad(m, [(s * a, u, FL - .02), (s * b, v, FL - .02), (s * b, v, 2.76 + b), (s * a, u, 2.76 + a)], 'bellows', (-s, 0, 0), cut=1.2)
        quad(m, [(-a, u, 2.76 + a), (a, u, 2.76 + a), (b, v, 2.76 + b), (-b, v, 2.76 + b)], 'bellows', (0, 0, -1), cut=1.2)
    if swing is not None:
        o = Mesh(); W, H = .79, top - FL - .012; P = box(0, 0, W, H); hole = rrect(.17, .60, 1.00, 1.66, .10); t = .018
        for k in (1, -1): fk = lambda u, v, k=k: np.c_[u, np.full(len(u), k * t), v]; plate(o, P, [hole], fk, lambda u, v, k=k: at('door', u / W if k < 0 else 1 - u / W, v / H), (0, k, 0), .5, .6); ring(o, hole, fk, (0, k, 0), ((.028, 0), (.024, .006), (.004, .006), (0, 0), (-.004, -.016)), 'gasket')
        x0, z0, x1, z1 = hole.bounds; plate(o, hole, [], lambda u, v: np.c_[u, 0 * u, v], lambda u, v: np.c_[.02 + .46 * (u - x0) / (x1 - x0), .02 + .96 * (v - z0) / (z1 - z0)], (0, 1, 0), 9, 9, 'inside_glass'); [quad(o, [(u, -t, 0), (u, t, 0), (u, t, H), (u, -t, H)], 'frame', (n, 0, 0)) for u, n in ((0, -1), (W, 1))]; quad(o, [(0, -t, H), (W, -t, H), (W, t, H), (0, t, H)], 'frame', (0, 0, 1)); quad(o, [(0, -t, 0), (W, -t, 0), (W, t, 0), (0, t, 0)], 'frame', (0, 0, -1))
        for k in (1, -1): bx(o, W - .085, W - .035, *sorted((k * t, k * (t + .005))), .90, 1.10, 'steel'); tube(o, [(W - .06, k * t, 1.03), (W - .06, k * (t + .045), 1.03), (W - .15, k * (t + .050), 1.03)], .009, 'chrome', 8); [lathe(o, [(.012, -.05), (.012, .05)], (-.004, k * t, z), (0, 0, 1), 'steel', 8) for z in (.25, 1.0, 1.75)]
        c, s = math.cos(swing), math.sin(swing); put(m, o, np.array([[c, -s * d, 0], [s * d, c, 0], [0, 0, 1]]), (-w + .005, y - d * .012 + d * .02 * (swing > 0), FL + .008))
def car(kind, far):
    m = Mesh(); L = LEN[kind]; y0, y1 = -L / 2 + .06, L / 2 - (1.50 if kind == 'cab' else .06)
    for s in (1, -1): put(m, side(kind, s, far), np.diag([s, s, 1]))
    n = round((y1 - y0) / 1.11); e = np.linspace(y0, y1, n + 1)
    for i, (a, b) in enumerate(zip(e, e[1:])):
        u = (0, .64) if RNG.random() < .5 else (.98, .34); quad(m, [(-.35, a, FL), (.35, a, FL), (.35, b, FL), (-.35, b, FL)], 'floor1', (0, 0, 1), (u[0], 0, u[1], 1), cut=.62 if far else .36); quad(m, [(-.555, a, CREST), (.555, a, CREST), (.555, b, CREST), (-.555, b, CREST)], f'ceilc{i % 2}', (0, 0, -1), (0, i % 3 % 2, 1, 1 - i % 3 % 2))
        if far: continue
        if i % 3 == 1: c = (a + b) / 2; bx(m, -.50, .50, c - .13, c + .13, CREST - .006, CREST, 'collar', skip='t'); quad(m, [(-.48, c - .115, CREST - .0065), (.48, c - .115, CREST - .0065), (.48, c + .115, CREST - .0065), (-.48, c + .115, CREST - .0065)], 'vent', (0, 0, -1))
        if i % 4 == 3: c = a + .3; bx(m, -.06, .06, c - .05, c + .05, CREST - .045, CREST, 'cream', skip='t'); lathe(m, [(.034, 0), (.030, .034), (.020, .052), (0, .058)], (0, c, CREST - .040), (0, 0, -1), 'lens', 14)
    if far: end(m, y0, 1, True); q = y1; plate(m, Polygon([(-LN, FL), (LN, FL), (LN, 2.985), *SLOPE[::-1][1:], (.555, CREST), (-.555, CREST), *[(-x, z) for x, z in SLOPE]]), [], lambda x, z: np.c_[x, np.full(len(x), q), z], lambda x, z: at('endwall', np.clip(np.abs(x) / 1.05 * .9, 0, 1), np.clip((z - FL) / 2.21, 0, 1)), (0, -1, 0), .7, .7); cross(m, q - .006, -1, -.38, .38, FL, 3.20, 'door'); return m
    end(m, y1, -1, False, math.radians(68)); end(m, y0, 1, False, 0.)
    for y, d in ((y1, -1), (y0, 1)):
        for x, z, w, h, r in ((.93, 2.42, .30, .19, 'poster2'), (.93, 2.74, .15, .177, 'pram'), (-.92, 2.45, .16, .213, 'rules'), (-1.14, 2.45, .16, .213, 'rules2')): x *= -d; cross(m, y + d * .004, d, x - w / 2 * 1.35, x + w / 2 * 1.35, z, z + h * 1.35 if r == 'poster2' else z + h, r, cut=.5) if r == 'poster2' else cross(m, y + d * .003, d, x - w / 2, x + w / 2, z, z + h, r, cut=.3)
        for x in (-.52, .52): tube(m, [(x, y + d * .03, 1.95), (x, y + d * .075, 1.97), (x, y + d * .075, 2.60), (x, y + d * .03, 2.62)], .012, 'blue', 8)
    return m
def halves(m):
    """the right side and the rest as two meshes: under 65,536 corners each, a triangle costs 6 bytes instead of 12"""
    A, B, k, t = Mesh(), Mesh(), len(m.v[0]), len(m.f[0])
    for q, a, d in ((A, slice(0, 1), 0), (B, slice(1, None), k)): q.v, q.n, q.uv, q.f = m.v[a], m.n[a], m.uv[a], [f - d for f in m.f[a]]; q.k = sum(map(len, q.v))
    A.m, B.m = m.m[:t], m.m[t:]; return (A, slice(0, k)), (B, slice(k, None))
PLACE = dict(body_2_0=(0, 9.5 + GAP + 9.5), body_3_0=(0, 0.), body_4_0=(1, -(9.5 + GAP + 19.25 / 2)))      # turned round or not, middle of the car ahead of the middle of car 3
SKY = lambda d: np.where(d[:, 2:] > 0, np.array([.74, .87, 1.02]) * (1.15 - .35 * np.clip(d[:, 2:], 0, 1)), np.array([.24, .23, .21]))      # track, walls and trees below the horizon
def albedo(m):
    from PIL import Image; C = np.asarray(Image.open(HERE / 'tex/inside_c.webp').convert('RGB').resize((512, 512), Image.BOX), np.float32) / 255; C = C ** 2.2; v, f, mt, n, uv = m.out(); q = uv[f].mean(1); a = C[np.clip(((1 - q[:, 1]) * 512).astype(int), 0, 511), np.clip((q[:, 0] * 512).astype(int), 0, 511)]; a[mt != 'skin'] = .7; return a
def share(E, ref): r = E.mean(1) / ref; return .12 + .88 * r / (r + .22)      # as in the ferry: only the page's sky light is dimmed, never the sun
def places():
    e = lambda x, y, h: [round(x, 3), round(FL + h, 3), round(-y, 3)]; g = lambda kind, s: pieces(kind, s)
    seats = SEATS(e); C = {s: pieces('trailer', s)[1] for s in (1, -1)}; doors = [dict(at=round(s * c, 2), side='right' if s > 0 else 'left') for s in (1, -1) for c in C[s]]
    walk = [[-.28, -8.30, .28, 9.05]] + [[*sorted((s * .2, s * 1.0))[:1], round(-s * c - .25, 2), sorted((s * .2, s * 1.0))[1], round(-s * c + .25, 2)] for s in (1, -1) for c in C[s]]
    return dict(car='body_3_0', cars={k: dict(z=round(-y, 3), turned=bool(t)) for k, (t, y) in PLACE.items()}, seats=seats, doors=doors, walk=walk, floors=[[-99, FL]], glass=['train_glass'], hide=['room_2_0', 'room_3_0', 'room_4_0'], file='out/train.glb', skin=[[-1.6, .9, -9.95], [1.6, 3.75, 9.95]], note='All places in the frame of body_3_0: x right, y up from the rail, z back. Each top node of inside.glb hangs on the node of the same name, so the three cars bend apart in curves. room_*_0 do not exist in the present file yet: split.py shows the cut in train.py. cars: where they stand on a straight track, for tests only.')
def SEATS(e):
    P = {s: pieces('trailer', s)[0] for s in (1, -1)}; row = lambda s, k, i: (lambda a, b, n, m: s * (a + (.18 if n[0] else .05) + ((b - a - (.18 if n[0] else .05) - (.18 if n[1] else .05)) - .8 * m) / 2 + .8 * i + .40))(*P[s][k], int((P[s][k][1] - P[s][k][0] - (.18 if P[s][k][2][0] else .05) - (.18 if P[s][k][2][1] else .05) + .06) / .8))
    sit = lambda x, s, k, i, d, turn: dict(eye=e(x, row(s, k, i) - d * .19 + d * .13, 1.20), turn=turn, stand=False)      # d: way the seat looks, along the car's y
    return [sit(1.10, 1, 1, 3, 1, 10), sit(1.10, 1, 1, 1, 1, 8), sit(-1.10, -1, 1, 5, 1, -10), sit(-.745, -1, 1, 6, 1, 12), sit(1.10, 1, 1, 6, -1, 150), sit(-1.10, -1, 2, 1, -1, 205), dict(eye=e(.05, -6.1, 1.62), turn=4, stand=True), dict(eye=e(.62, 1.2, 1.62), turn=-60, stand=True)]
if __name__ == '__main__':
    M = {k: car(kind, far) for k, kind, far in (('body_3_0', 'trailer', False), ('body_2_0', 'motor', True), ('body_4_0', 'cab', True))}; whole = Mesh()
    for k, m in M.items(): t, y = PLACE[k]; put(whole, m, np.diag([-1, -1, 1]) if t else np.eye(3), (0, y, 0)); print(k, m.tris(), 'triangles', len(m.out()[0]), 'corners', flush=True)
    v, f, mt, n, uv = whole.out(); assert np.isfinite(v).all() and np.isfinite(n).all() and np.isfinite(uv).all(); E = K.bake(v, f, n, albedo(whole), mt == 'inside_glass', mt == 'lamp_inside', SKY, 48 if 'quick' in sys.argv else 192, lamp=2.2); mt = None
    field = lambda reg: np.any([(uv[:, 0] * X.W >= x) & (uv[:, 0] * X.W <= x + w) & ((1 - uv[:, 1]) * X.H >= y) & ((1 - uv[:, 1]) * X.H <= y + h) for x, y, w, h in [X.REG[q] for q in X.REG if q.startswith(reg)]], 0); near = np.arange(len(v)) < len(M['body_3_0'].out()[0]); ref = np.median(E[near & field('ceils')].mean(1)); S_ = share(E, ref)
    for r in ('ceils', 'ceilc', 'floor', 'panel', 'shell', 'cloth', 'pan', 'endwall'): ok = near & field(r); print(r, 'light', np.percentile(E[ok].mean(1), (5, 50, 95)).round(3), 'share', np.percentile(S_[ok], (5, 50, 95)).round(2))
    G, k0 = [], 0
    for k, m in M.items(): l = len(m.out()[0]); s = S_[k0:k0 + l]; k0 += l; n_ = k.replace('body', 'inside'); G.append((k, None, None, [(n_, m, s)] if l < 50000 else [(n_ + h, q, s[a]) for h, (q, a) in zip(('', '_left'), halves(m))]))
    tri, draws = K.write(HERE / 'inside.glb', G, X.S, HERE / 'tex', 'inside', .12, 'inside_glass'); (HERE / 'inside.json').write_text(json.dumps(places(), indent=1)); assert tri <= 150000 and draws <= 12 and (HERE / 'inside.glb').stat().st_size <= 3.5e6, 'over the budget'
