# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Inside of the old orange ferry for somebody who rides: inside.glb, inside.json. Upper saloon after two photos (2013, 2017), lower deck, stairs and boarding places by the same hand; what is guessed stands in NOTES.md.
    python3 tools/slot.py uv run --with numpy --with pillow --with scipy --with shapely --with trimesh --with embreex python parts/vehicles/inside/ferry/build.py [quick]
Boat's own frame, as in ferry.py: x starboard, s forward from amidships, h up from the water. While somebody rides, the present body_0 is hidden: this file closes on its own."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import inkit as K; import guard, tex_in as X, tex_ferry as TF, ferry as F
import shapely; from shapely.geometry import Polygon, box
F.X = X; X.S0, X.S1, X.H0, X.H1, X.DOORS, X.DOOR_TOP, X.TRIM = TF.S0, TF.S1, TF.H0, TF.H1, TF.DOORS, TF.DOOR_TOP, TF.TRIM
Mesh, bx, tube, lathe, plate, at, side = F.Mesh, F.bx, F.tube, F.lathe, F.plate, F.at, F.side
UF, UC, LF, LC, IN = 2.80, 4.69, .955, 2.70, .09           # floors and ceilings, the inner wall lies 9 cm inside the skin
TOP, FRONT, AFT, POST = 4.44, 5.70, -11.10, 1.72           # where the cove begins, ends of the upper saloon, posts and beams
STAIR, CASE = (-.76, .76, 2.35, 4.55), (-1.0, 1.0, -10.1, -6.1)
inner = lambda s: side(s) - IN
RNG = np.random.default_rng(7)
def quad(m, P, reg='white', want=None, r=(0, 0, 1, 1), mat='skin'):
    """four corners, left foot first, round; r: part of the field"""
    P = np.asarray(P, float); a, b = [max(1, math.ceil(max(math.dist(P[i], P[j]), math.dist(P[k], P[l])) / .62)) for i, j, k, l in ((0, 1, 3, 2), (0, 3, 1, 2))]; u, v = [q.ravel() for q in np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1))]; w = lambda q: q[:, None]      # cut small, so that the baked light has corners
    k = np.arange((a + 1) * (b + 1)).reshape(b + 1, a + 1); T = np.concatenate([np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:]], -1).reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 3)]); V = P[0] * w((1 - u) * (1 - v)) + P[1] * w(u * (1 - v)) + P[2] * w(u * v) + P[3] * w((1 - u) * v); U = at(reg, r[0] + (r[2] - r[0]) * u, r[1] + (r[3] - r[1]) * v) if reg in X.REG else reg
    fn = np.cross(P[1] - P[0], P[2] - P[0]); fn = fn / np.linalg.norm(fn); fn = -fn if want is not None and fn @ np.asarray(want, float) < 0 else fn; N = np.tile(fn, (len(V), 1)); F.keep(m, V, wind(V, T, N), U, mat, N)
def cross(m, s, d, x0, x1, h0, h1, reg, r=(0, 0, 1, 1)):
    """upright board across the boat; d: +1 looks forward, -1 looks aft"""
    a, b = (x1, x0) if d > 0 else (x0, x1); quad(m, [(a, s, h0), (b, s, h0), (b, s, h1), (a, s, h1)], reg, (0, d, 0), r)
def along(m, x, d, s0, s1, h0, h1, reg, r=(0, 0, 1, 1)):
    a, b = (s0, s1) if d > 0 else (s1, s0); quad(m, [(x, a, h0), (x, b, h0), (x, b, h1), (x, a, h1)], reg, (d, 0, 0), r)
def screws(m, P, n, r=.0065):
    """flat heads, six sides, 1.5 mm proud"""
    n = np.asarray(n, float); n /= np.linalg.norm(n); e = np.cross(n, (0, 0, 1)); e = e / np.linalg.norm(e) if np.linalg.norm(e) > .1 else np.array([1., 0, 0]); f = np.cross(n, e)
    for p in P: V = np.r_[[p + n * .003], [p + n * .0012 + r * (math.cos(a) * e + math.sin(a) * f) for a in np.linspace(0, math.tau, 6, endpoint=False)]]; m.add(V, [(0, i + 1, (i + 1) % 6 + 1) for i in range(6)], 'screw', want=n)
# ---------- seat: two shells of plastic, grey behind and orange in front, a hand hole through both
GREY = np.array([(1.031, .140, .110, .046), (1.030, .146, .116, .022), (1.020, .151, .120, .007), (.985, .155, .122, 0), (.920, .164, .124, 0), (.895, .177, .136, 0), (.865, .196, .150, 0), (.80, .206, .154, 0), (.62, .214, .156, 0), (.46, .224, .160, 0), (.36, .228, .160, .004), (.305, .222, .155, .018)])      # height, half width, half width of the flat middle, depth
ORANGE = np.array([(.040, 1.020, .146, .110), (.062, 1.0255, .150, .116), (.078, 1.012, .152, .120), (.080, .985, .155, .122), (.080, .920, .164, .124), (.084, .895, .176, .126), (.088, .865, .196, .126), (.096, .74, .210, .126), (.092, .55, .222, .126), (.078, .445, .228, .126), (.118, .408, .230, .126), (.205, .392, .232, .126), (.345, .402, .232, .126), (.418, .396, .226, .126), (.442, .372, .218, .126), (.440, .335, .210, .126)]); ORANGE[:9, 0] += -.13 * (ORANGE[:9, 1] - .30)      # forward, height, half width, half width of the hollow
DISH = np.array([0, 0, 0, 0, 0, .004, .010, .020, .020, .020, .020, .020, .018, .008, 0, 0])
lean = lambda h: -.13 * (np.asarray(h) - .30)
def seat(m, x, s, z, d=1, far=False, mark=None):
    """back foot at (x, s, z); d: looks forward (1) or aft (-1); far: fewer triangles, for the lower deck; mark: number of the scribbled plate"""
    x, s, tone = x + RNG.normal(0, .004), s + RNG.normal(0, .008), int(RNG.integers(0, 4)); g_, o_ = (GREY[[0, 2, 3, 4, 6, 8, 11]], [0, 2, 3, 4, 6, 8, 9, 11, 13, 15]) if far else (GREY, list(range(16))); hole = 2 if far else 3; put = lambda P: np.asarray(P, float) * (d, d, 1) + (x, s, z)
    def sheet(G, ref, uv, reg):
        a, b = G.shape[:2]; k = np.arange(a * b).reshape(a, b); T = [t for u in range(a - 1) for q in range(b - 1) if not (u == hole and q == b // 2 - 1) for t in ((k[u, q], k[u + 1, q], k[u + 1, q + 1]), (k[u, q], k[u + 1, q + 1], k[u, q + 1]))]
        N = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)).reshape(-1, 3)); N = np.where(((N * ref).sum(1) < 0)[:, None], -N, N) * (d, d, 1); P = put(G.reshape(-1, 3)); F.keep(m, P, wind(P, T, N), at(reg, *uv), 'skin', N)
    G = np.array([[(q * o, lean(h) + max(e, y), h) for q, o, y in ((-1, w, .046), (-1, w - .004, .020), (-1, max(w - .020, c + .008), .005), (-1, c, 0), (1, c, 0), (1, max(w - .020, c + .008), .005), (1, w - .004, .020), (1, w, .046))] for h, w, c, e in g_]); fx = G[..., 0].ravel()
    sheet(G, np.c_[fx * 3, np.full(len(fx), -1.), np.repeat([9., 9.] + [0.] * (len(G) - 2), 8)], (fx / .47 + .5, 1 - (1.031 - G[..., 2].ravel()) / .80), f'back{tone}')
    O, Q = ORANGE[o_], DISH[o_]; D = unit(np.gradient(O[:, :2], axis=0)); nn = np.c_[-D[:, 1], D[:, 0]]; nn = np.where((nn[:, :1] * 1. + nn[:, 1:] * 1. < 0), -nn, nn); thick = np.r_[.25, .6, [max(1., (y - lean(h) - .030) / .047) if h > .5 else 1. for y, h, _, _ in O[2:]]]; back = nn.copy(); back[:2] = nn[3]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O[:, :2], axis=0), axis=1))]; L /= L[-1]
    G2 = np.array([[(q * o, *(O[j, :2] + back[j] * t * thick[j] - nn[j] * e)) for q, o, t, e in ((-1, w - .005, -.047, 0), (-1, w + .008, -.032, 0), (-1, w + .008, -.014, 0), (-1, w - .010, 0, 0), (-1, c, 0, Q[j]), (1, c, 0, Q[j]), (1, w - .010, 0, 0), (1, w + .008, -.014, 0), (1, w + .008, -.032, 0), (1, w - .005, -.047, 0))] for j, (_, _, w, c) in enumerate(O)]); G2[0] = np.c_[np.clip(G2[0, :, 0], G[0, 0, 0], G[0, -1, 0]), np.tile(G[0, 0, 1:], (10, 1))]; fx = G2[..., 0].ravel(); sd = np.tile([2, 2, 1, .3, 0, 0, .3, 1, 2, 2], len(O)) * np.sign(fx)
    sheet(G2, np.c_[sd, np.repeat(nn, 10, 0)], (np.clip(fx / .49 + .5, 0, 1), 1 - np.repeat(L, 10)), f'front{tone}')
    b_ = [G[hole, 3], G[hole, 4], G[hole + 1, 4], G[hole + 1, 3]]; f_ = [G2[hole, 4], G2[hole, 5], G2[hole + 1, 5], G2[hole + 1, 4]]; mid = put(np.mean(b_ + f_, 0))
    for u in range(4): m.add(put([b_[u], b_[(u + 1) % 4], f_[(u + 1) % 4], f_[u]]), [(0, 1, 2), (0, 2, 3)], f'seatorange{tone}', want=lambda p, mid=mid: mid - p)
    # from below: the shell's lower edge, the pan, its lip; the corner beside the crease
    n = next(j for j in range(len(O)) if O[j, 1] < .43); E = [[G[-1, 0], G[-1, -1]]] + [[G2[j, 0], G2[j, 9]] for j in range(n, len(O))]
    for (a, b), (c, e) in zip(E, E[1:]): m.add(put([a, b, e, c]), [(0, 1, 2), (0, 2, 3)], f'seatorange{tone}', want=(0, 0, -1))
    m.add(put(G2[-1]), [(0, u, u + 1) for u in range(1, 9)], f'seatorange{tone}', want=(0, 0, -1))
    for q, r, sg in ((0, 0, -1), (-1, 9, 1)): V = put(np.r_[[G[-1, q]], [G[-3, q]], G2[n - 2:n + 2, r]]); m.add(V, [(0, u, u + 1) for u in range(1, len(V) - 1)], f'seatorange{tone}', want=(sg * d, 0, 0))
    if not far:      # a coloured dot on most backs, a scribbled plate on a few
        i = int(RNG.integers(0, 4)); A = np.linspace(0, math.tau, 14, endpoint=False); hh = .866 + .0125 * np.sin(A)
        if i: m.add(put(np.c_[.0125 * np.cos(A), lean(hh) - .0012, hh]), [(0, u, u + 1) for u in range(1, 13)], ('dotyellow', 'dotblue', 'dotred')[i - 1], want=(0, -d, 0))
        if mark is not None: m.add(put([(w * k, lean(h) - .002, h) for w, k, h in ((.146, -1, .487), (.146, 1, .487), (.116, 1, .826), (.116, -1, .826))]), [(0, 1, 2), (0, 2, 3)], at(f'mark{mark}', np.array([0, 1, 1, 0.]), np.array([0, 0, 1, 1.])), want=(0, -d, 0))
    q = sorted((s + d * .17, s + d * .21)); bx(m, x - .15, x + .15, *q, z + .27, z + .345, 'leg', skip='t'); [bx(m, x + g - .015, x + g + .015, *q, z, z + .28, 'leg', skip='tb') for g in (-.13, .13)]
    if not far: q = sorted((s + d * .09, s + d * .29)); [bx(m, x + g - .025, x + g + .025, *q, z, z + .008, 'leg', skip='b') for g in (-.13, .13)]
def unit(n): return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def wind(P, T, N):
    """triangles turned so that they look where their normals look"""
    T = np.asarray(T, int); c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return np.where(((c * N[T].sum(1)).sum(1) < 0)[:, None], T[:, ::-1], T)
# ---------- side walls
def ring(m, hole, f, nrm, prof, uv):
    """as ferry.py's ring_, but smooth round the corners: a third of the corners, no facets"""
    P = np.array(hole.exterior.coords)[:-1]; d = np.roll(P, -1, 0) - np.roll(P, 1, 0); d = unit(d); n = np.c_[d[:, 1], -d[:, 0]]; n = np.where((((P - P.mean(0)) * n).sum(1) < 0)[:, None], -n, n); L = []; k = len(P); i = np.arange(k); j = (i + 1) % k
    for a, b in prof: q = P + n * a; p = np.asarray(f(q[:, 0], q[:, 1])); L.append(p + nrm(p) * b)
    e = f(P[:, 0] + n[:, 0] * .01, P[:, 1] + n[:, 1] * .01) - f(P[:, 0], P[:, 1]); e = unit(e)
    for u, (a, b) in enumerate(zip(prof, prof[1:])): V = np.r_[L[u], L[u + 1]]; N = unit(nrm(L[u]) * (a[0] - b[0]) + e * (b[1] - a[1])); N = np.r_[N, N]; F.keep(m, V, wind(V, np.r_[np.c_[i, j, k + j], np.c_[i, k + j, k + i]], N), uv, 'skin', N)
def window(m, k, g, q, lo, hi, slide=False):
    """seen from inside: white metal band with screws, deep reveal, rubber, pane, the round bar half way up with its catches"""
    a, b = q; hole = F.rrect(a, b, lo, hi); n = lambda p: -F.OUT[k](p); ring(m, hole, g, n, ((.082, 0), (.078, .005), (.072, .006)), 'aluedge'); ring(m, hole, g, n, ((.072, .006), (.007, .006)), 'aluwhite'); ring(m, hole, g, n, ((.007, .006), (0, 0)), 'aluedge'); ring(m, hole, g, n, ((0, 0), (0, -.045)), 'aluwhite'); ring(m, hole, g, n, ((0, -.045), (-.008, -.040), (-.020, -.042), (-.024, -.055)), 'gasket')
    pane = hole.buffer(-.020); a0, c0, b0, d0 = pane.bounds; out = lambda s, h: (lambda p: p - n(p) * .052)(g(s, h)); plate(m, pane, [], out, lambda s, h: np.c_[(s - a0) / (b0 - a0), (h - c0) / (d0 - c0)], n, 9, 9, 'ferry_glass')
    P = g(np.r_[np.full(4, a - .045), np.full(4, b + .045), np.linspace(a + .12, b - .12, 4), np.linspace(a + .12, b - .12, 4)], np.r_[np.tile([lo + .08, lo + .34, lo + .42, hi - .08], 2), np.full(4, lo - .045), np.full(4, hi + .045)]); screws(m, P + n(P) * .004, n(P)[0])
    if slide: return
    z = lo + .52 * (hi - lo); e = g(np.array([a + .004, b - .004]), np.full(2, z)); e = e - n(e) * .022; tube(m, e, .0125, 'aluband', 10, False); [lathe(m, [(.0125, 0), (.023, .001), (.023, .020), (.0125, .024)], p, v, 'steel', 12) for p, v in ((e[0], e[1] - e[0]), (e[1], e[0] - e[1]))]; tube(m, e + (0, 0, .0145) - n(e) * .016, .005, 'gasket', 4, False)
def saloon_side(m, k, segs, h0, h1, floor):
    """segs: [(from, to, window or None, lo, hi)]"""
    g = F.wall(k, -IN); n = lambda p: -F.OUT[k](p)
    for i, (a, b, w, lo, hi) in enumerate(segs):
        holes = [F.rrect(*w, lo, hi).buffer(.004)] if w else []; plate(m, box(a, h0, b, h1), holes, g, lambda s, h: at(f'segment{i % 2}', (s - a) / (b - a), (h - h0) / (h1 - h0) if h1 - h0 > 1 else (h - h0) / 1.65), n, .8, 1.7)
        if w: window(m, k, g, w, lo, hi)
        P = g(np.array([a, b]), np.full(2, floor + .05)); F.beam(m, *(P + n(P) * .008), .016, .10, 'skirting')
def cove(m, k, s0, s1, h0, h1, far=False):
    """from the wall round to the ceiling, with the dark pipe under it"""
    r = h1 - h0; A = np.linspace(0, math.pi / 2, 5); S = np.linspace(s0, s1, max(2, round((s1 - s0) / 1.4) + 1))
    for a, b in zip(S, S[1:]):
        q = np.linspace(a, b, 2 if b < 0 else 3); G = np.array([np.c_[k * (inner(q) - r * (1 - math.cos(t)) * 1.15), q, np.full(len(q), h0 + r * math.sin(t))] for t in A]); m.grid(G, at('cove', np.tile((q - a) / (b - a), (5, 1)), np.linspace(0, 1, 5)[:, None] * np.ones((1, len(q)))), want=lambda p: np.c_[np.full(len(p), -k), 0 * p[:, 0], -1 + 0 * p[:, 0]])
    q = np.linspace(s0 + .02, s1 - .02, 7); tube(m, np.c_[k * (inner(q) - .03), q, np.full(7, h0 + .035)], .016, 'lac', 6, False); q = np.linspace(s0, s1, 7); tube(m, np.c_[k * (inner(q) - .055), q, np.full(7, h0 + .085)], .009, 'lilac', 5, False)
    return
def ceiling(m, s0, s1, h, off, holes=()):
    """boards of about 1.1 x .93 m between the beams, a last one up to the cove"""
    n = max(1, round((s1 - s0) / .93)); S = np.linspace(s0, s1, n + 1); X_ = [-POST, -.57, .57, POST]
    for i, (a, b) in enumerate(zip(S, S[1:])):
        for j in range(-1, 4):
            x0, x1 = ((X_[j], X_[j + 1]), (X_[j], X_[j + 1])) if 0 <= j < 3 else ((-inner(a) + off, -POST), (-inner(b) + off, -POST)) if j < 0 else ((POST, inner(a) - off), (POST, inner(b) - off))
            B_ = Polygon([(x0[0], a), (x0[1], a), (x1[1], b), (x1[0], b)]); cut = [box(q[0], q[2], q[1], q[3]) for q in holes if box(q[0], q[2], q[1], q[3]).intersection(B_).area > 1e-6]
            if cut:
                for q in cut: B_ = B_.difference(q)
                f = f'ceil{RNG.integers(0, 3)}'
                for g in getattr(B_, 'geoms', [B_]):
                    if g.geom_type == 'Polygon' and g.area > 1e-4: T = np.array([list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]).reshape(-1, 2); m.add(np.c_[T, np.full(len(T), h)], np.arange(len(T)).reshape(-1, 3), at(f, (T[:, 0] - min(x0[0], x1[0])) / (max(x0[1], x1[1]) - min(x0[0], x1[0])), (T[:, 1] - a) / (b - a)), want=(0, 0, -1))
                continue
            t = RNG.integers(0, 2) * 1.; quad(m, [(x0[0], a, h), (x0[1], a, h), (x1[1], b, h), (x1[0], b, h)], f'ceil{RNG.integers(0, 3)}', (0, 0, -1), (t, 0, 1 - t, 1))
def lamp(m, x, s, h, L=1.2):
    """tube lamp across the boat: metal tray and a bowed milky cover"""
    w = L / 2; bx(m, x - w - .02, x + w + .02, s - .075, s + .075, h - .030, h, 'housing', skip='t'); y = np.array([-.062, -.045, 0, .045, .062]); z = np.array([-.030, -.058, -.068, -.058, -.030]); G = np.array([[(x + d * w, s + a, h + b) for d in (-1, 1)] for a, b in zip(y, z)]); m.grid(G, 'lampwhite', 'lamp_inside', want=(0, 0, -1))
    for d in (-1, 1): V = np.array([(x + d * w, s + a, h + b) for a, b in zip(y, z)]); m.add(V, [(0, i, i + 1) for i in range(1, 4)], 'housing', want=(d, 0, 0))
def post(m, x, s, h0, h1, r=.025): tube(m, [(x, s, h0), (x, s, h1)], r, 'post', 12, False); lathe(m, [(.055, 0), (.052, .008), (.030, .014), (.026, .03)], (x, s, h0), (0, 0, 1), 'lac', 10); lathe(m, [(.045, 0), (.043, .008), (.026, .012)], (x, s, h1), (0, 0, -1), 'lac', 10)
def floor(m, s0, s1, h, half, holes=(), kind=lambda x, s: 0, cell_=1.12):
    P = Polygon([(-float(half(s0)), s0), (float(half(s0)), s0), *[(float(half(q)), q) for q in np.linspace(s0, s1, 6)[1:]], *[(-float(half(q)), q) for q in np.linspace(s1, s0, 6)[:-1]]])
    for q in holes: P = P.difference(box(q[0], q[2], q[1], q[3]))
    e = cell_ / 3
    for i in range(-12, 12):
        for j in range(math.floor(s0 / e), math.ceil(s1 / e)):
            c = P.intersection(box(i * e, j * e, (i + 1) * e, (j + 1) * e))
            for g in getattr(c, 'geoms', [c]):
                if g.geom_type != 'Polygon' or g.area < 1e-4: continue
                T = np.array([list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]).reshape(-1, 2); m.add(np.c_[T, np.full(len(T), h)], np.arange(len(T)).reshape(-1, 3), at(f'floor{kind((i // 3 + .5) * cell_, (j // 3 + .5) * cell_)}', T[:, 0] / cell_ - i // 3, T[:, 1] / cell_ - j // 3), want=(0, 0, 1))
def board(m, s, d, x0, x1, h0, h1, reg, th=.012, edge='aluband'):
    """a notice with thickness on a wall across the boat"""
    cross(m, s + d * th, d, x0, x1, h0, h1, reg); q = sorted((s, s + d * th)); bx(m, x0, x1, *q, h0, h1, edge, skip='af')
def hanging(m, s, x0, x1, h0, h1, reg, top):
    for d in (1, -1): cross(m, s + d * .008, d, x0, x1, h0, h1, reg)
    bx(m, x0, x1, s - .008, s + .008, h0, h1, 'lac', skip='af'); [tube(m, [(x, s, h1), (x, s, top)], .003, 'steel', 4, False) for x in (x0 + .05, x1 - .05)]
def extinguisher(m, x, s, h, d):
    """on a wall that looks along +-s"""
    y = s + d * .095; lathe(m, [(.0, 0), (.070, .0), (.078, .015), (.078, .36), (.060, .42), (.022, .45), (.022, .48), (0, .48)], (x, y, h), (0, 0, 1), 'extinguisher', 16); tube(m, [(x, y, h + .47), (x + .05, y, h + .53), (x - .09, y + d * .01, h + .54)], .010, 'black', 6); tube(m, [(x + .02, y, h + .47), (x + .11, y + d * .01, h + .42), (x + .115, y + d * .01, h + .18), (x + .09, y, h + .08)], .009, 'black', 6); bx(m, x - .03, x + .03, *sorted((s, y)), h + .28, h + .31, 'steel')
# ---------- upper saloon
def upper(m, chairs):
    W = sorted(TF.WIN_U); segs = []
    for i, w in enumerate(W): a = AFT if i == 0 else (W[i - 1][1] + w[0]) / 2; b = FRONT if i == len(W) - 1 else (w[1] + W[i + 1][0]) / 2; segs.append((a if i != 6 else -.59, b if i != 5 else -2.72, w, X_UB, X_UT))
    for k in (1, -1):
        saloon_side(m, k, segs, UF, TOP, UF); cove(m, k, AFT, FRONT, TOP, UC)
        # the sliding door: its leaf lies a little deeper, brown frame, handles, a notice over it
        g, s0, s1 = F.wall(k, -IN + .03), -2.72, -.59; n = lambda p: -F.OUT[k](p); hole = F.rrect(*TF.SLIDEWIN[:2], 3.53, 4.30); plate(m, box(s0, UF, s1, TOP), [hole.buffer(.004)], g, lambda s, h: at('laminate', (s - s0) / 2.13, (h - UF) / 1.87), n, .8, 1.7); window(m, k, g, TF.SLIDEWIN[:2], 3.53, 4.30, True)
        for a in (s0, s1): bx(m, *sorted((k * (inner(a) - .012), k * (inner(a) + .035))), a - .025, a + .025, UF, TOP, 'lac', skip='b')
        x = float(inner(-1.6)); bx(m, *sorted((k * (x - .012), k * (x + .035))), s0, s1, TOP - .05, TOP, 'lac'); along(m, k * (x + .02), -k, -2.55, -2.05, 3.98, 4.28, 'stop'); tube(m, [(k * (x + .03), -1.95, 3.45), (k * (x - .02), -1.95, 3.47), (k * (x - .02), -1.95, 3.73), (k * (x + .03), -1.95, 3.75)], .010, 'steel', 6)
        # beam over the posts with worn warning stripes
        bx(m, *sorted((k * (POST - .05), k * (POST + .05))), AFT, FRONT, 4.605, UC, 'beam', skip='taf')
        for s in np.arange(AFT + .5, FRONT - .6, 1.55): along(m, k * (POST - .0515), -k, s, s + .52, 4.61, 4.645, 'hazard'); along(m, k * (POST + .0515), k, s, s + .52, 4.61, 4.645, 'hazard')
        for s in (-9.1, -6.1, -3.1, -.1, 2.9): post(m, k * POST, s, UF, 4.605)
        post(m, k * .84, STAIR[2] - .03, UF, UC)
        for s in (4.1, 1.0, -4.2, -7.3, -10.0): lamp(m, k * 2.42, s, UC, .98)
        bx(m, *sorted((k * (POST - .035), k * (POST + .035))), FRONT - .09, FRONT, 4.42, 4.605, 'lac')
    [lamp(m, 0, s, UC) for s in (5.05, 3.05, 1.25, -.75, -2.75, -4.75)]
    ceiling(m, AFT, FRONT, UC, .27, [CASE]); floor(m, AFT, FRONT, UF, lambda s: inner(s) + .02, [STAIR, CASE], lambda x, s: 1 if 1.1 < abs(x) < 2.3 or abs(x) < 1.2 and 1. < s < 2.4 else 0)
    # wall in front: yellow boards, door to the bridge, plan, case for papers, notices (photo of 2017)
    h0, b = UF, float(inner(FRONT)); E = [-b, -1.95, -.38, .30, 1.36, b]
    for i, (a, c) in enumerate(zip(E, E[1:])): cross(m, FRONT, -1, a, c, h0, UC, 'door' if i == 2 else 'panel')
    bx(m, -.40, -.375, FRONT - .02, FRONT, h0, UC, 'aluband', skip='f'); bx(m, .295, .32, FRONT - .02, FRONT, h0, UC, 'aluband', skip='f'); tube(m, [(-.26, FRONT, 3.79), (-.26, FRONT - .045, 3.79), (-.14, FRONT - .05, 3.775)], .009, 'steel', 6); lathe(m, [(.024, 0), (.022, .008), (0, .008)], (-.26, FRONT, 3.79), (0, -1, 0), 'steel', 10); bx(m, -b, b, FRONT - .015, FRONT, UF, UF + .10, 'skirting', skip='fb')
    board(m, FRONT, -1, -1.27, -.55, 4.03, 4.64, 'plan', .006); board(m, FRONT, -1, .40, 1.32, 3.96, 4.66, 'board', .05, 'lac'); board(m, FRONT, -1, 1.46, 1.70, 4.36, 4.50, 'keep', .003); board(m, FRONT, -1, -1.72, -1.48, 4.36, 4.50, 'stop', .003); board(m, FRONT, -1, -2.32, -2.02, 4.10, 4.52, 'poster0', .003); board(m, FRONT, -1, 2.05, 2.35, 4.10, 4.52, 'poster1', .003)
    # stairwell: low grey-green boards on three sides, the opening looks aft
    x0, x1, s0, s1 = STAIR; H = UF + .95
    for k in (1, -1):
        a, c = k * x1, k * (x1 + .035); [along(m, x, d, q, q + 1.1, UF, H, 'stairs') for x, d in ((a, -k), (c, k)) for q in (s0, s0 + 1.1)]; bx(m, *sorted((a, c)), s0, s1 + .035, H - .002, H + .010, 'wood', skip='b'); bx(m, *sorted((a - k * .006, c + k * .006)), s0 - .012, s0 + .055, UF, H + .004, 'worn', skip='b')
        tube(m, [(k * .70, s0 + .05, UF + .86), (k * .70, s0 + .25, UF + .86), (k * .70, s1 + .05, LF + 1.05), (k * .70, s1 + .32, LF + .98)], .019, 'post', 10); [tube(m, [(k * .76, s, h), (k * .70, s, h)], .008, 'steel', 5, False) for s, h in ((s0 + .4, UF + .73), (s0 + 1.2, UF + .12), (s1 - .2, LF + 1.05))]
    [cross(m, s, d, -x1, x1, UF, H, 'stairs') for s, d in ((s1, -1), (s1 + .035, 1))]; bx(m, -x1 - .035, x1 + .035, s1, s1 + .035, H - .002, H + .010, 'wood', skip='b'); board(m, s1, -1, -.14, .14, UF + .72, UF + .88, 'keep', .003)
    # the deck below is closed: two chains across the opening, a small sign on the upper one
    for h, sag in ((.86, .10), (.50, .13)):
        n = 41; q = np.linspace(-1, 1, n); C = np.c_[q * (x1 - .012), np.full(n, s0 + .02), UF + h - sag * (1 - q ** 2)]
        for i in range(n - 1):
            a, b = C[i], C[i + 1]; e = unit((b - a)[None])[0]; f = np.array([0., 1, 0]) if i % 2 else np.cross(e, (0, 1, 0)); L = math.dist(a, b) / 2 + .005; tube(m, [(a + b) / 2 + e * L * p + f * .0095 * r for p, r in ((-1, 0), (-.6, 1), (.6, 1), (1, 0), (.6, -1), (-.6, -1), (-1, 0))], .0032, 'chain', 4, False)
    hanging(m, s0 + .02, -.12, .12, UF + .60, UF + .74, 'closed', UF + .76)
    hanging(m, 1.75, -.35, .35, 4.485, 4.67, 'vests', UC); hanging(m, 2.95, -.27, .27, 4.50, 4.65, 'exit', UC); hanging(m, 4.75, -.085, .085, 4.44, 4.665, 'hose', UC)
    # funnel casing, orange boards from floor to ceiling
    x0, x1, s0, s1 = CASE; [cross(m, s, d, a, a + 1., UF, UC, 'laminate') for s, d in ((s1, 1), (s0, -1)) for a in (-1., 0.)]; [along(m, k * x1, k, a, a + 1., UF, UC, 'laminate') for k in (1, -1) for a in (-10.1, -9.1, -8.1, -7.1)]; [bx(m, *sorted((k * (x1 - .01), k * (x1 + .012))), s - .012, s + .012, UF, UC, 'aluband', skip='tb') for k in (1, -1) for s in (s0, s1)]
    for k in (1, -1): along(m, k * (x1 + .003), k, -8.95, -8.35, 3.95, 4.45, 'grille'); bx(m, *sorted((k * x1, k * (x1 + .015))), s0, s1, UF, UF + .10, 'skirting', skip='b' + 'rl'[k > 0])
    extinguisher(m, .62, CASE[3], UF + .75, 1); board(m, CASE[3], 1, .54, .70, 4.18, 4.39, 'hose', .002); board(m, CASE[3], 1, -.75, -.45, 3.95, 4.37, 'poster1', .003)
    # wall behind, with the chests for the big life jackets
    b = float(inner(AFT)); E = np.linspace(-b, b, 7); [cross(m, AFT, 1, a, c, UF, UC, 'panel') for a, c in zip(E, E[1:])]
    for c in (-2.0, 0, 2.0): bx(m, c - .62, c + .62, AFT, AFT + .42, UF, UF + .60, 'orange', skip='bf'); cross(m, AFT + .42, 1, c - .62, c + .62, UF, UF + .60, 'box'); bx(m, c - .64, c + .64, AFT, AFT + .45, UF + .60, UF + .63, 'orange', skip='')
    # seats: rows 1.5 m apart, three at each window, five in the middle (photos: 2-3 beside the pane, 5 in the middle row)
    marks = {(1, -1, 1): 0, (2, 1, 0): 1, (3, 0, 1): 2, (4, -1, 0): 3, (5, 1, 2): 4, (6, 0, 3): 5, (6, -1, 1): 6, (8, 1, 1): 7, (9, -1, 2): 8}      # row, side, place: each scribble once
    for i, s in enumerate((4.75, 3.25, 1.75, .25, -1.25, -2.75, -4.25, -5.75, -7.25, -8.75, -10.15)):
        for k in (1, -1):
            for j in range(3 if s < 4 else 2):
                back = s == 3.25 and k > 0; seat(chairs, k * (float(inner(s + .2)) - .27 - .505 * j), s + (.42 if back else 0), UF, -1 if back else 1, mark=marks.get((i, k, j)))
        for j, x in enumerate((-1.13, -.62, .62, 1.13) if i == 0 else (-1.02, -.51, 0, .51, 1.02) if -6 < s < 1 else ()): seat(chairs, x, s, UF, mark=marks.get((i, 0, j)))
X_UB, X_UT = TF.UB, TF.UT
# ---------- lower deck
SALOON = False      # the lower saloon is a guess: left out behind closed doors until the upper one is accepted (main, 24 December)
def lower(m):
    D = TF.DOORS; HALL = 2.07; bw = lambda s: float(inner(s)); WL = TF.WIN_L
    def bulk(s, d, gaps, reg='panel', b=None, mid=False):
        """wall across the boat, open where people pass"""
        b = b or bw(s); q = box(-b, LF, b, LC)
        plate(m, q, [box(a, LF - .1, c, LF + 1.70) for a, c in gaps] + ([box(-.795, 0, .795, 9)] if mid else []), lambda x, h: np.c_[x, np.full(len(x), s), h], lambda x, h: at(reg, .04 + .95 * np.abs(((x + b) / 1.06) % 2 - 1), (h - LF) / 1.87), (0, d, 0), 1.06, 9)
        for a, c in gaps: bx(m, a - .03, a, *sorted((s, s + d * .012)), LF, LF + 1.73, 'lac', skip='b'); bx(m, c, c + .03, *sorted((s, s + d * .012)), LF, LF + 1.73, 'lac', skip='b'); bx(m, a - .03, c + .03, *sorted((s, s + d * .012)), LF + 1.70, LF + 1.73, 'lac')
    def lining(gaps, s0, s1):
        """the thickness of a wall one walks through, s0 to s1"""
        for a, c in gaps: along(m, a, 1, s0, s1, LF, LF + 1.70, 'yellow'); along(m, c, -1, s0, s1, LF, LF + 1.70, 'yellow'); quad(m, [(a, s0, LF + 1.70), (c, s0, LF + 1.70), (c, s1, LF + 1.70), (a, s1, LF + 1.70)], 'lac', (0, 0, -1)); quad(m, [(a, s0, LF), (c, s0, LF), (c, s1, LF), (a, s1, LF)], 'worn', (0, 0, 1))
    FACE = STAIR[2] - .04; pass_ = [(-1.95, -1.05), (1.05, 1.95)]; f0, f1, a0, a1 = D['front'][0], D['front'][1], D['aft'][0], D['aft'][1]
    rooms = [(-13.2, a0 - .03, [q for q in WL if q[1] < a0]), (a1 + .03, f0 - .03, [q for q in WL if a1 < q[0] < f0]), (f1 + .03, 9.72, [q for q in WL if q[0] > f1])]
    for r, (s0, s1, W) in enumerate(rooms if SALOON else ()):
        W = sorted(W); segs = [(s0 if i == 0 else (W[i - 1][1] + w[0]) / 2, s1 if i == len(W) - 1 else (w[1] + W[i + 1][0]) / 2, w, TF.LB, TF.LT) for i, w in enumerate(W)]
        for k in (1, -1): saloon_side(m, k, segs, LF, LC - .13, LF); cove(m, k, s0, s1, LC - .13, LC)
        ceiling(m, s0, s1, LC, .14, [(-.795, .795, FACE, 9)] if r == 1 else []); floor(m, s0, s1, LF, inner, [], lambda x, s: 1 if 1.0 < abs(x) < 2. else 0)
        for s in np.arange(s0 + .9, s1 - .2, 2.1): [lamp(m, x, s, LC, .98) for x in ((-2.3, 0, 2.3) if abs(s) < 5 else (-2., 2.) if s < 0 else (0,))]
        for k in (1, -1):
            for s in (np.arange(s0 + 1.35, s1 - 1, 3.) if r < 2 else ()): post(m, k * 1.72, s, LF, LC)
    if SALOON: bulk(rooms[0][0], 1, []); bulk(rooms[0][1], -1, pass_); bulk(rooms[1][0], 1, pass_); bulk(rooms[1][1], -1, pass_, mid=True); bulk(rooms[2][0], 1, pass_); bulk(rooms[2][1], -1, [])
    # the two halls between the boarding places; walls beside them with the way out
    for nme, (a, b) in D.items():
        fw = nme == 'front'; way = (a + .12, a + 1.55) if fw else (b - 1.55, b - .12); hw = [F.rrect(c, c + .30, 1.72, 2.42, .04) for c in ((way[1] + .32, way[1] + .78) if fw else (way[0] - 1.08, way[0] - .62))]
        for d, s in ((1, a), (-1, b)):
            bulk(s, d, pass_ if SALOON else [], b=HALL, mid=fw and d > 0)
            if not SALOON: [(board(m, s, d, x - .42, x + .42, LF, LF + 1.68, 'door', .02, 'lac'), board(m, s + d * .02, d, x - .13, x + .13, LF + 1.22, LF + 1.37, 'closed', .003)) for x in (-1.5, 1.5)]
        if SALOON: [lining(pass_, *q) for q in (((a - .03, a), (b, b + .03)))]
        for k in (1, -1):
            f = lambda s, h: np.c_[np.full(len(s), k * HALL), s, h]; plate(m, box(a, LF, b, LC), [box(way[0], LF - .1, way[1], 2.62)] + hw, f, lambda s, h: at('panel', .04 + .95 * np.abs(((s - a) / 1.15) % 2 - 1), (h - LF) / 1.87), (-k, 0, 0), 1.15, 9)
            for s, d in ((way[0], 1), (way[1], -1)): quad(m, [(k * HALL, s, LF), (k * 2.12, s, LF), (k * 2.12, s, 2.62), (k * HALL, s, 2.62)], 'yellow', (0, d, 0)); bx(m, *sorted((k * (HALL - .012), k * HALL)), *sorted((s, s - d * .05)), LF, 2.66, 'lac', skip='b')
            quad(m, [(k * HALL, way[0], 2.62), (k * 2.12, way[0], 2.62), (k * 2.12, way[1], 2.62), (k * HALL, way[1], 2.62)], 'lac', (0, 0, -1)); quad(m, [(k * HALL, way[0], LF), (k * 2.12, way[0], LF), (k * 2.12, way[1], LF), (k * HALL, way[1], LF)], 'worn', (0, 0, 1)); bx(m, *sorted((k * (HALL - .012), k * HALL)), way[0] - .05, way[1] + .05, 2.62, 2.67, 'lac')
            for w in hw: F.ring_(m, w, f, lambda p: np.tile([-k * 1., 0, 0], (len(p), 1)), ((.035, 0), (.03, .008), (0, .004), (0, -.05)), 'lac')
            s = way[1] + .55 if fw else way[0] - .85; along(m, k * (HALL - .003), -k, *sorted((s + .78, s + 1.02)), 2.2, 2.34, 'keep')
        floor(m, a, b, LF, lambda s: 0 * s + HALL, [], lambda x, s: 2); ceiling_hall(m, a, b, HALL, fw)
    # stairs down from the upper saloon, closed underneath
    x1, s0, s1 = STAIR[1], STAIR[2], STAIR[3]; n = 9; run = (s1 + .25 - s0) / (n - 1); rise = (UF - LF) / n
    for i in range(n - 1): s, h = s0 + i * run, UF - (i + 1) * rise; quad(m, [(-x1, s, h), (x1, s, h), (x1, s + run + .02, h), (-x1, s + run + .02, h)], 'tread', (0, 0, 1), (0, 1, 1, 0)); cross(m, s + (.001 if i else -.002), 1, -x1, x1, h, h + rise, 'stairgrey'); bx(m, -x1, x1, s + run, s + run + .02, h - .03, h - .0005, 'worn', skip='ab')
    cross(m, s0 + (n - 1) * run, 1, -x1, x1, LF, LF + rise, 'stairgrey'); e = s0 + (n - 1) * run
    for k in (1, -1):
        for d, x in ((-k, k * x1), (k, k * (x1 + .035))): V = np.array([(x, s0, UF), (x, s0, UF - 2 * rise), (x, e, LF), (x, e, LF + .95), (x, s1, UF)] if d == -k else [(x, FACE, LF), (x, e, LF), (x, e, LF + .95), (x, s1, UF), (x, FACE, UF)]); m.add(V, [(0, i, i + 1) for i in range(1, len(V) - 1)], 'stairgrey', want=(d, 0, 0))
        F.beam(m, (k * (x1 + .0175), e, LF + .95), (k * (x1 + .0175), s1, UF), .045, .02, 'wood'); bx(m, *sorted((k * x1, k * (x1 + .035))), e - .001, e + .012, LF, LF + .96, 'worn', skip='ab')
        along(m, k * (x1 - .003), -k, s0, s1, LC - .02, UF, 'lilac')
    cross(m, s1, -1, -x1, x1, LC, UF, 'lilac')
    if not SALOON: return
    [cross(m, FACE, -1, a, a + .795, LF, LC, 'panel') for a in (-.795, 0)]
    for k in (1, -1): along(m, k * 1., k, CASE[2] + 1.7, CASE[3], LF, LC, 'laminate')
    cross(m, CASE[3], 1, -1., 1., LF, LC, 'laminate'); board(m, FACE, -1, -.62, -.10, 1.95, 2.40, 'plan', .006); board(m, FACE, -1, .15, .55, 2.2, 2.33, 'exit', .006)
    # seats
    for s in (.95, -.55, -2.05, -3.55):
        for k in (1, -1): [seat(m, k * (bw(s + .2) - .27 - .505 * j), s, LF, 1, True) for j in range(2)]
        [seat(m, x, s, LF, 1, True) for x in (-.51, 0, .51)]
    for s in (-12.6, -11.1, -9.6): [seat(m, k * (bw(s) - .27 - .505 * j), s, LF, 1, True) for k in (1, -1) for j in range(3)]
    for x in (-.77, -.26, .26, .77): seat(m, x, 9.35, LF, -1, True)
    for k in (1, -1): bx(m, *sorted((k * (bw(2.6) - .46), k * (bw(2.6) - .01))), 2.2, 3.4, LF, LF + .55, 'orange', skip='b'); along(m, k * (bw(2.6) - .463), -k, 2.2, 3.4, LF, LF + .55, 'box')
def ceiling_hall(m, a, b, half, fw):
    """painted plates, open over the stairs, pipes under them"""
    for s in np.linspace(a, b, 4)[:-1]:
        for x0, x1 in ((-half, -.80), (-.80, .80), (.80, half)):
            c = (b - a) / 3; s0 = max(s, STAIR[3]) if fw and x0 == -.80 else s
            if s0 < s + c: quad(m, [(x0, s0, LC), (x1, s0, LC), (x1, s + c, LC), (x0, s + c, LC)], 'steel', (0, 0, -1))
    for x, r, c in ((1.62, .030, 'dirtywhite'), (1.71, .018, 'red'), (-1.64, .024, 'dirtywhite'), (-1.55, .012, 'lac')): tube(m, [(x, a, LC - .06), (x, b, LC - .06)], r, c, 8, False); [bx(m, x - .05, x + .05, s - .012, s + .012, LC - .06, LC, 'steel', skip='t') for s in (a + .5, (a + b) / 2, b - .5)]
    [lamp(m, x, (a + b) / 2 + .55, LC, .7) for x in (-1.2, 1.2)]; [hanging(m, b - .7, x - .28, x + .28, LC - .27, LC - .12, 'exit', LC) for x in (-1.45, 1.45)]
def outside(m):
    """The places where one boards and stands in the wind: ferry.py's own, without its dark dummies behind, and the rail of the hull below"""
    q = Mesh(); F.LOD[0] = 0; F.vestibules(q); v, f, mt, n, uv = q.out(); mid = np.abs(v[f][:, :, 0]).mean(1); ok = (mid > 2.115) & (np.abs(v[f][:, :, 0]).min(1) > 2.05) & (mt != 'ferry_glass'); F.keep(m, v, f[ok], uv, 'skin', n); m.m[-ok.sum():] = list(mt[ok]); F.rails(m); [quad(m, [(k * (float(side(a)) - .002), a, .95), (k * (float(side(b)) - .002), b, .95), (k * (float(side(b)) - .002), b, .985), (k * (float(side(a)) - .002), a, .985)], 'rail', (-k, 0, 0)) for k in (1, -1) for a, b in TF.DOORS.values()]
# ---------- where one sits, stands and walks
def places():
    t = math.atan(TF.TRIM); c, s_ = math.cos(t), math.sin(t); up = lambda x, s, h: [round(q, 3) for q in (x, h * c + s * s_, h * s_ - s * c)]      # the bow lies higher: from the boat's own frame to that of the file
    sit = lambda x, s, z, turn: dict(eye=up(x, s + .17, z + 1.13), turn=turn, stand=False); u = lambda s: float(inner(s + .2)) - .27
    seats = [sit(-u(1.75), 1.75, UF, 24), sit(u(1.75), 1.75, UF, -24), dict(eye=up(-2.72, 5.97, LF + 1.48), turn=48, stand=True), dict(eye=up(2.72, 5.97, LF + 1.48), turn=-48, stand=True), sit(.51, -1.25, UF, 4), sit(-u(-7.25), -7.25, UF, 14), dict(eye=up(1.34, 1.30, UF + 1.62), turn=2, stand=True)]
    # where people walk about (ride.js): x, z of the file. Aisles 25 cm clear of seats and walls, 19 in the strip that leads past the poles (walk.py checks); the cross aisles lead to the windows
    walk = [r for k in (1, -1) for r in ([1.64, -5.1, 1.86, -4.0], [1.12, -4.3, 2.84, -4.0], [1.12, -4.3, 1.44, -.9], [1.12, -2.5, 2.96, -2.4], [1.46, -1.3, 1.50, 10.3], [1.50, -1.3, 1.56, -.15], [1.50, .5, 1.56, 2.85], [1.50, 3.5, 1.56, 5.85], [1.50, 9.5, 1.56, 10.3], [1.28, 6.5, 3.04, 6.6], [1.28, 7.7, 3.04, 8.1], [1.28, 9.46, 3.04, 9.54], [1.28, 6.4, 1.56, 8.9]) for r in ([r[0], r[1], r[2], r[3]] if k > 0 else [-r[2], r[1], -r[0], r[3]],)] + [[-3.0, -1.3, 3.0, -.9], [-3.04, .5, 3.04, .6], [-3.04, 1.7, 3.04, 2.1], [-3.04, 3.5, 3.04, 3.6], [-3.04, 4.7, 3.04, 5.1]]
    floors = [[round(z, 2), round(up(0, -z - .25, UF)[1], 3)] for z in np.arange(-5.5, 10.5, .5)]      # the boat lies bow up: 2 cm a metre, in steps the eye does not notice
    rail = [[round(q, 3) for q in (x0, -b_, x1, -a_, up(0, (a_ + b_) / 2, LF)[1])] for a_, b_ in ((5.32, 6.82), (-8.11, -6.6)) for x0, x1 in ((-2.95, -2.35), (2.35, 2.95))]
    doors = [dict(at=round(sum(F.RAMP[n]) / 2, 2), side=sd) for n in ('front', 'aft') for sd in ('right', 'left')]
    return dict(seats=seats, doors=doors, walk=walk, hide=['body_0', 'name_0', 'brand_ttsl_0', 'radar_0', 'flag_0'], bodies=['ferry_inside'], file='out/ferry.glb', skin=[[-3.9, .0, -14.8], [3.9, 6.2, 14.8]], floors=floors, rail=rail, note='walk: x0, z0, x1, z1 of the upper saloon, all connected; floors: from which z on the floor is how high. The stairs are closed with chains. doors: the gates one gets on by, on the lower deck. rail: the places behind them (x0, z0, x1, z1, height of the floor), not connected with walk: only for the standing seats 2 and 3')
SKY = lambda d: np.where(d[:, 2:] > 0, np.array([.74, .87, 1.02]) * (1.15 - .35 * np.clip(d[:, 2:], 0, 1)), np.array([.17, .22, .22]) + np.array([.50, .58, .66]) * np.exp(np.minimum(d[:, 2:], 0) / .22))      # the river mirrors the sky, most of all far out: that light reaches the ceiling
def albedo(m):
    from PIL import Image; C = np.asarray(Image.open(HERE / 'tex/inside_c.webp').convert('RGB').resize((512, 512), Image.BOX), np.float32) / 255; C = C ** 2.2; v, f, mt, n, uv = m.out(); q = uv[f].mean(1); a = C[np.clip(((1 - q[:, 1]) * 512).astype(int), 0, 511), np.clip((q[:, 0] * 512).astype(int), 0, 511)]; a[mt != 'skin'] = .7; return a
def whole(*M):
    """meshes as one, for the light"""
    q = Mesh()
    for m in M: v, f, mt, n, uv = m.out(); F.keep(q, v, f, uv, 'skin', n); q.m[-len(f):] = list(mt)
    return q
def share(E, ref):
    """light at a corner -> how much of the page's sky light it keeps; ref: the light at a middling place of the ceiling, which shall keep .84 of it. The eye gets used to a room, so half dark stays readable; only the sky is dimmed, never the sun"""
    r = E.mean(1) / ref; return .12 + .88 * r / (r + .22)
if __name__ == '__main__':
    up, chairs, lo = Mesh(), Mesh(), Mesh(); upper(up, chairs); lower(lo); outside(lo); m = whole(up, chairs, lo); v, f, mt, n, uv = m.out(); print('upper', up.tris(), 'seats', chairs.tris(), 'below', lo.tris(), 'corners', len(v), flush=True); assert np.isfinite(v).all() and np.isfinite(n).all() and np.isfinite(uv).all()
    E = K.bake(v, f, n, albedo(m), mt == 'ferry_glass', mt == 'lamp_inside', SKY, 48 if 'quick' in sys.argv else 256); k = len(up.out()[0]); k2 = k + len(chairs.out()[0]); field = lambda a, reg: np.any([(uv[a, 0] * X.W >= x) & (uv[a, 0] * X.W <= x + w) & ((1 - uv[a, 1]) * X.H >= y) & ((1 - uv[a, 1]) * X.H <= y + h) for x, y, w, h in [X.REG[q] for q in X.REG if q.startswith(reg)]], 0); ref = np.median(E[:k][field(slice(0, k), 'ceil')].mean(1)); S_ = share(E, ref)
    for nme, a, reg in (('ceiling above', slice(0, k), 'ceil'), ('floor above', slice(0, k), 'floor'), ('seat backs', slice(k, k2), 'back'), ('walls above', slice(0, k), 'segment')): ok = field(a, reg); print(nme, 'light', np.percentile(E[a][ok].mean(1), (5, 50, 95)).round(3), 'share', np.percentile(S_[a][ok], (5, 50, 95)).round(2))
    t = math.atan(TF.TRIM); tri, draws = K.write(HERE / 'inside.glb', [('ferry_inside', None, [math.sin(t / 2), 0, 0, math.cos(t / 2)], [('inside_upper', up, S_[:k]), ('inside_seats', chairs, S_[k:k2]), ('inside_below', lo, S_[k2:])])], X.S, HERE / 'tex', 'inside', .12, 'inside_glass'); (HERE / 'inside.json').write_text(json.dumps(places(), indent=1)); assert tri <= 150000 and draws <= 12 and (HERE / 'inside.glb').stat().st_size <= 3.5e6, 'over the budget'
