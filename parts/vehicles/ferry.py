# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The orange cacilheiro (class Campolide, Dafundo, Madragoa, Seixalense, Sintrense, 1981), three levels, written straight to out/ferry.glb without Blender. Measures and running it: FERRY.md
    uv run --with numpy --with pillow python parts/vehicles/tex_ferry.py        first, once
    uv run --with numpy --with scipy --with shapely --with trimesh --with embreex python parts/vehicles/ferry.py        builds, checks, writes out/ferry.glb and cache/ferry/work/*.pkl for look.py
Boat's own frame: x starboard, s forward from amidships, h up; the boat floats with its bow up by TRIM. In the file: x, h, -s, turned by the trim under the node trim_<level>."""
import json, math, pathlib, pickle, struct, sys
import numpy as np, shapely
from shapely.geometry import Polygon, box
from scipy.interpolate import PchipInterpolator as Pc
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import tex_ferry as X
WORK = HERE / 'cache/ferry/work'
HW, BEND, SB = 3.46, .0095, -.05                                    # half width of the walls amidships; they bend inwards towards the bow
LOD = [0]
def Q(*v): return v[LOD[0]]
def side(s): return HW - BEND * np.maximum(0, np.asarray(s, float) - SB) ** 2
UPB, FLOOR, CEIL, ROOF, BRIDGE = 2.84, .95, 2.76, 4.76, 3.80        # upper deck, main deck, ceiling below, roof, bridge deck
STEP = 5.80
class Mesh:
    def __init__(s): s.v, s.n, s.uv, s.f, s.m, s.k = [], [], [], [], [], 0
    def add(s, V, F, uv, mat='skin', N=None, want=None):
        """V (n,3), F triangles, uv (n,2) or a cell's name; N normals, else flat. want: a function point -> direction the face should look to, or a direction"""
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, int).reshape(-1, 3)
        if not len(F): return
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); a = np.linalg.norm(fn, axis=1); ok = a > 1e-9; F, fn = F[ok], fn[ok] / a[ok, None]
        if want is not None: w = want(V[F].mean(1)) if callable(want) else np.broadcast_to(np.asarray(want, float), fn.shape); fl = (fn * w).sum(1) < 0; F = np.where(fl[:, None], F[:, ::-1], F); fn = np.where(fl[:, None], -fn, fn)
        if isinstance(uv, str): uv = np.tile(X.cell(uv), (len(V), 1))
        uv = np.asarray(uv, float)
        if N is None: V, uv, N, F = V[F].reshape(-1, 3), uv[F].reshape(-1, 2), np.repeat(fn, 3, 0), np.arange(3 * len(F)).reshape(-1, 3)
        else:
            N = np.asarray(N, float); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); sg = np.zeros(len(V)); np.add.at(sg, F.ravel(), np.repeat((N[F].sum(1) * fn).sum(1), 3)); N = np.where(sg[:, None] < 0, -N, N)
        s.v.append(V); s.n.append(N); s.uv.append(uv); s.f.append(F + s.k); s.m += [mat] * len(F); s.k += len(V)
    def grid(s, P, uv, mat='skin', want=None, closed=False, smooth=True):
        """P (a, b, 3) points; smooth normals over the sheet"""
        P = np.asarray(P, float); a, b = P.shape[:2]; i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; N = None
        if smooth:
            du = np.gradient(P, axis=0) if a > 1 else 0; dv = np.gradient(P, axis=1)
            if closed: du[0] = du[-1] = (P[1] - P[-2]) / 2
            N = np.cross(du, dv).reshape(-1, 3); bad = np.linalg.norm(N, axis=1) < 1e-10; N[bad] = (0, 0, 1)
            if want is not None: w = want(P.reshape(-1, 3)) if callable(want) else np.broadcast_to(np.asarray(want, float), N.shape); N = np.where(((N * w).sum(1) < 0)[:, None], -N, N)
        s.add(P.reshape(-1, 3), F, uv if isinstance(uv, str) else np.asarray(uv, float).reshape(-1, 2), mat, N, want if want is not None else None)
        if N is not None and want is None: pass
    def tris(s): return sum(map(len, s.f))
    def out(s): return np.concatenate(s.v), np.concatenate(s.f), np.array(s.m), np.concatenate(s.n), np.concatenate(s.uv)
def at(name, u, v):
    """uv in the big picture: u, v 0..1 inside a field, v up"""
    x, y, w, h = X.REG[name]; e = .8; return np.stack([(x + e + np.clip(u, 0, 1) * (w - 2 * e)) / X.W, 1 - (y + e + (1 - np.clip(v, 0, 1)) * (h - 2 * e)) / X.H], -1)
def uside(s, h): return at('side', (np.asarray(s) - X.S0) / (X.S1 - X.S0), (np.asarray(h) - X.H0) / (X.H1 - X.H0))
# ---------- simple bodies
def tube(m, P, r, uv='black', n=8, caps=True, mat='skin'):
    P = np.asarray(P, float); n = max(3, Q(n, max(3, n // 2), 3)); r = np.broadcast_to(np.asarray(r, float), len(P)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); R = []
    for i, t in enumerate(T): a = a - t * (a @ t); a /= np.linalg.norm(a); R.append((a, np.cross(t, a)))
    w = np.linspace(0, math.tau, n + 1); ring = np.array([[p + q * (math.cos(k) * e + math.sin(k) * f) for k in w] for p, q, (e, f) in zip(P, r, R)]); nn = np.array([[math.cos(k) * e + math.sin(k) * f for k in w] for e, f in R]).reshape(-1, 3)
    i = np.arange(ring.shape[0] * (n + 1)).reshape(-1, n + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; V = ring.reshape(-1, 3); w_ = lambda c: None
    if isinstance(uv, str) and uv == 'rope': L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv = at('rope', np.repeat((L / 1.1) % 1.0, n + 1), np.tile(np.linspace(0, 1, n + 1), len(P)))
    s = np.sign((np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * nn[F].sum(1)).sum(1)); F = np.where(s[:, None] < 0, F[:, ::-1], F); keep(m, V, F, uv, mat, nn)
    if caps: [m.add(ring[k][:-1], [(0, j, j + 1) for j in range(1, n - 1)], uv if isinstance(uv, str) else uv[:n], mat, want=T[k] * d) for k, d in ((0, -1), (-1, 1))]
def keep(m, V, F, uv, mat, N):
    if isinstance(uv, str): uv = np.tile(X.cell(uv), (len(V), 1))
    m.v.append(V); m.n.append(N); m.uv.append(np.asarray(uv, float)); m.f.append(np.asarray(F) + m.k); m.m += [mat] * len(F); m.k += len(V)
def bx(m, x0, x1, s0, s1, h0, h1, uv='white', mat='skin', skip='', faces=None):
    """Box; skip: letters of the faces left out (l r = -x +x, a f = aft front, b t). faces: {letter: field}"""
    c = np.array([(x0 + x1) / 2, (s0 + s1) / 2, (h0 + h1) / 2])
    for k, P in dict(l=[(x0, s0, h0), (x0, s1, h0), (x0, s1, h1), (x0, s0, h1)], r=[(x1, s0, h0), (x1, s1, h0), (x1, s1, h1), (x1, s0, h1)], a=[(x0, s0, h0), (x1, s0, h0), (x1, s0, h1), (x0, s0, h1)], f=[(x0, s1, h0), (x1, s1, h0), (x1, s1, h1), (x0, s1, h1)], b=[(x0, s0, h0), (x1, s0, h0), (x1, s1, h0), (x0, s1, h0)], t=[(x0, s0, h1), (x1, s0, h1), (x1, s1, h1), (x0, s1, h1)]).items():
        if k in skip: continue
        P = np.array(P); fld = (faces or {}).get(k); m.add(P, [(0, 1, 2), (0, 2, 3)], at(fld, np.array([0, 1, 1, 0.]), np.array([0, 0, 1, 1.])) if fld else uv, mat, want=P.mean(0) - c)
def beam(m, a, b, w, t, uv='white', up=(0, 0, 1), mat='skin'):
    """Square bar from a to b, w wide, t high"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); x = np.cross(d, up if abs(d @ np.array(up)) < .98 else (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(x, d); c = [i * x * w / 2 + j * y * t / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; V = np.array([p + q for p in (a, b) for q in c]); mid = V.mean(0); m.add(V, [t_ for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)) for t_ in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))], uv, mat, want=lambda c_: c_ - mid)
def torus(m, c, ax, R, r, field, n=28, k=10):
    n, k = Q(n, 14, 8), Q(k, 6, 4); ax = np.array(ax, float) / np.linalg.norm(ax); e = np.cross(ax, (0, 0, 1)); e /= np.linalg.norm(e); f = np.cross(ax, e); a, b = np.linspace(0, math.tau, n + 1), np.linspace(0, math.tau, k + 1); A, B = np.meshgrid(a, b, indexing='ij'); ra = np.cos(A)[..., None] * e + np.sin(A)[..., None] * f; r1, r2 = r if isinstance(r, tuple) else (r, r); P = np.array(c, float) + ra * (R + r1 * np.cos(B)[..., None]) + ax * (r2 * np.sin(B))[..., None]; N = ra * (np.cos(B) / r1)[..., None] + ax * (np.sin(B) / r2)[..., None]
    i = np.arange((n + 1) * (k + 1)).reshape(n + 1, k + 1); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; V, N = P.reshape(-1, 3), N.reshape(-1, 3); s = (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * N[F].sum(1)).sum(1); F = np.where(s[:, None] < 0, F[:, ::-1], F); keep(m, V, F, field if field in X.CELL else at(field, (A / math.tau * (2 if field == 'tyre' else 1)).ravel() % 1.00001, (B / math.tau % 1.00001).ravel()), 'skin', N)
def lathe(m, prof, c, ax, uv, n=20, mat='skin', half=None):
    """Turned body: prof [(radius, along the axis)]; uv a cell or field (around, along)"""
    n = Q(n, max(6, n // 2), 6); ax = np.array(ax, float) / np.linalg.norm(ax); e = np.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0)); e /= np.linalg.norm(e); f = np.cross(ax, e); a = np.linspace(0, math.tau, n + 1); p = np.array(prof, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L /= L[-1]
    P = np.array([[np.array(c) + ax * z + r * (math.cos(k) * e + math.sin(k) * f) for k in a] for r, z in p])
    for i in range(len(p) - 1):
        d = p[i + 1] - p[i]; nn = np.array([(math.cos(k) * e + math.sin(k) * f) * d[1] - ax * d[0] for k in a]); V = np.r_[P[i], P[i + 1]]; F = [t for j in range(n) for t in ((j, j + 1, n + 2 + j), (j, n + 2 + j, n + 1 + j))]; u = uv if isinstance(uv, str) and uv in X.CELL else at(uv, np.r_[np.full(n + 1, L[i]), np.full(n + 1, L[i + 1])], np.tile(np.linspace(0, 1, n + 1), 2)); F = np.array(F); s = (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * np.r_[nn, nn][F].sum(1)).sum(1); a_ = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); F = np.where(s[:, None] < 0, F[:, ::-1], F)[a_ > 1e-9]; N = np.r_[nn, nn]; keep(m, V, F, u, mat, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9))
# ---------- plates with holes, laid on a curved wall
def rrect(a, b, c, d, r=.09): return box(a + r, c + r, b - r, d - r).buffer(r, quad_segs=Q(5, 2, 1))
def soft(P, r=.08): return Polygon(P).buffer(-r).buffer(r, quad_segs=Q(5, 2, 1))
def plate(m, poly, holes, f, uv, want, du=.6, dv=.5, mat='skin'):
    """poly minus holes in (u, v), cut into cells so that it follows the bend; f(u, v) -> points, uv(u, v)"""
    for h in holes: poly = poly.difference(h)
    a, c, b, d = poly.bounds; U = np.linspace(a, b, max(2, math.ceil((b - a) / (du * Q(1, 1.7, 4))) + 1)); Vv = np.linspace(c, d, max(2, math.ceil((d - c) / (dv * Q(1, 2, 9))) + 1)); shapely.prepare(poly); T = []
    for i in range(len(U) - 1):
        for j in range(len(Vv) - 1):
            q = box(U[i], Vv[j], U[i + 1], Vv[j + 1])
            if poly.contains_properly(q): T += [[(U[i], Vv[j]), (U[i + 1], Vv[j]), (U[i + 1], Vv[j + 1])], [(U[i], Vv[j]), (U[i + 1], Vv[j + 1]), (U[i], Vv[j + 1])]]; continue
            q = poly.intersection(q)
            for g in getattr(q, 'geoms', [q]):
                if g.geom_type == 'Polygon' and g.area > 1e-7: T += [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]
    T = np.array(T).reshape(-1, 2).round(6); P, i = np.unique(T, axis=0, return_inverse=True); p = np.asarray(f(P[:, 0], P[:, 1]), float); e = 1e-3; N = np.cross(np.asarray(f(P[:, 0] + e, P[:, 1])) - p, np.asarray(f(P[:, 0], P[:, 1] + e)) - p); w = want(p) if callable(want) else np.broadcast_to(np.asarray(want, float), p.shape); N = np.where(((N * w).sum(1) < 0)[:, None], -N, N); N /= np.linalg.norm(N, axis=1, keepdims=True)
    F = i.reshape(-1, 3); s = (np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]) * N[F].sum(1)).sum(1); F = np.where(s[:, None] < 0, F[:, ::-1], F); keep(m, p, F, uv if isinstance(uv, str) else uv(P[:, 0], P[:, 1]), mat, N)
def ring_(m, hole, f, nrm, prof, uv='frame'):
    """A frame round a hole: prof [(outwards in the wall, out of the wall)], from the wall over the rim to the glass; it looks outwards and into the hole"""
    P = np.array(hole.exterior.coords)[:-1]; d = np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); n = np.c_[d[:, 1], -d[:, 0]]; c = P.mean(0); n = np.where((((P - c) * n).sum(1) < 0)[:, None], -n, n); L = []
    for a, b in prof: q = P + n * a; p = np.asarray(f(q[:, 0], q[:, 1])); L.append(p + nrm(p) * b)
    k = len(P)
    for a, b in zip(range(len(prof)), range(1, len(prof))):
        V = np.r_[L[a], L[b]]; F = [t for i in range(k) for t in ((i, (i + 1) % k, k + (i + 1) % k), (i, k + (i + 1) % k, k + i))]; da, db = prof[b][0] - prof[a][0], prof[b][1] - prof[a][1]; c3 = L[0].mean(0)
        nr = nrm(V); ou = V - c3; ou -= nr * (ou * nr).sum(1)[:, None]; ou /= np.maximum(np.linalg.norm(ou, axis=1, keepdims=True), 1e-9); m.add(V, F, uv, want=lambda q, da=da, db=db, c3=c3: nrm(q) * (-da) + (lambda o: o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9))(q - c3 - nrm(q) * ((q - c3) * nrm(q)).sum(1)[:, None]) * db)
def window(m, hole, f, nrm, bar=.52, frame='frame', lining=.115):
    """Rim, glass 2 cm in, one cross bar; the rim runs in as far as the lining"""
    ring_(m, hole, f, nrm, Q(((.042, 0.), (.036, .013), (.004, .013), (-.012, -.022), (-.012, -lining)), ((.042, 0.), (.02, .013), (-.012, -.022), (-.012, -lining)), ((.04, .0), (-.01, -.02))), frame)
    g = hole.buffer(-.0125) if LOD[0] < 2 else hole; a, c, b, d = g.bounds; F = lambda u, v: (lambda p: p - nrm(p) * .022)(np.asarray(f(u, v))); plate(m, g, [], F, 'glassfar', nrm, 9, 9, 'ferry_glass')
    if bar and LOD[0] < 2:
        z = c + bar * (d - c); u = np.linspace(a + .003, b - .003, 2); p = np.asarray(f(u, np.full(2, z))); n = nrm(p); p = p - n * .012; beam(m, p[0], p[1], .030, .034, 'alu')
OUT = {1: lambda p: np.c_[np.ones(len(p)), np.maximum(0, p[:, 1] - SB) * 2 * BEND, np.zeros(len(p))] / np.sqrt(1 + (np.maximum(0, p[:, 1] - SB) * 2 * BEND) ** 2)[:, None], -1: lambda p: np.c_[-np.ones(len(p)), np.maximum(0, p[:, 1] - SB) * 2 * BEND, np.zeros(len(p))] / np.sqrt(1 + (np.maximum(0, p[:, 1] - SB) * 2 * BEND) ** 2)[:, None]}
def wall(k, off=0.): return lambda s, h: np.c_[k * (side(s) + off), s, h]
# ---------- hull
def raked(h): return np.interp(h, [-1.1, -.27, 1.21, 2.30], [12.85, 13.33, 14.12, 14.60]), np.interp(h, [-1.1, 0, .9], [-13.9, -14.30, -14.52])      # stem, transom
N_RAIL = Pc([9.9, 11.0, 12.1, 13.0, 13.6, 13.95, 14.08, 14.12], [2.52, 2.24, 1.80, 1.26, .78, .40, .17, 0]); N_TOP = Pc([9.9, 11.2, 12.4, 13.4, 14.0, 14.40, 14.55, 14.60], [2.52, 2.24, 1.75, 1.18, .72, .32, .13, 0]); H_TOP = Pc([9.9, 11.2, 12.4, 13.3, 14.6], [1.87, 1.93, 2.05, 2.15, 2.30]); H_RAIL = Pc([-14.6, 6, 9.9, 12, 14.12], [.98, .98, 1.02, 1.09, 1.21])
WL = Pc([0, .08, .5, .68, .78, .87, .94, .98, 1], [3.25, 3.33, 3.36, 3.12, 2.60, 1.75, .92, .33, 0]); BOT = Pc([0, .08, .5, .66, .78, .87, .95, 1], [2.65, 2.95, 3.05, 2.65, 1.80, 1.0, .33, 0])
def deck_half(s): return np.where(s < 9.9, side(np.minimum(s, 9.9)), N_RAIL(np.clip(s, 9.9, 14.12)))
def hull(m):
    n = Q(64, 34, 16); u = np.r_[np.linspace(0, .80, n // 2), 1 - .20 * (np.linspace(1, 0, n - n // 2 + 1)[1:]) ** 1.6]; lev = Q((1, .72, .45, .2, -.02, -.3, -.7, -1.1), (1, .5, 0, -.5, -1.1), (1, .1, -1.1)); hb = -1.1
    for k in (1, -1):
        G, T = [], []
        for l in lev:
            top = l == 1; se = np.array([raked(H_RAIL(9.9) if top else l)[0], raked(l if not top else .9)[1]]); s = se[1] + u * (se[0] - se[1])
            if top: s = -14.52 + u * (14.12 + 14.52); h = H_RAIL(s) - .02; b = deck_half(s)
            else:
                h = np.full(n, l); w0 = WL(u); t = np.interp(l, [-1.1, 0], [0, 1]); bb = BOT(u) + (w0 - BOT(u)) * t ** .6; s1 = -14.52 + u * 28.64; f = np.clip(l / .96, 0, 1); b = bb * (1 - f) + deck_half(s1) * f if l > 0 else bb
            G.append(np.c_[k * b, s, h]); T.append(uside(s, h))
        m.grid(np.array(G), np.array(T), want=lambda p, k=k: np.c_[np.full(len(p), k), np.maximum(0, p[:, 1] - 6) * .25, np.zeros(len(p))], smooth=True); B = G[-1]
        if k == 1: Bs = B
    P = np.stack([Bs, B]); m.grid(P, np.stack([uside(Bs[:, 1], Bs[:, 2])] * 2), want=(0, 0, -1), smooth=False)      # closed bottom
    L = Q(9, 5, 3); xs = np.linspace(-1, 1, L); hh = np.array(Q((.96, .5, 0, -.5, -1.1), (.96, 0, -1.1), (.96, -1.1))); G = []; T = []
    for h in hh: b = float(np.interp(h, [-1.1, 0, .96], [2.65, 3.25, HW])); s = raked(h)[1]; G.append(np.c_[xs * b, np.full(L, s), np.full(L, h)]); T.append(at('stern', (xs * b + 3.56) / 7.12, np.full(L, (h + 1.) / 3.93)))
    m.grid(np.array(G), np.array(T), want=(0, -1, 0))
def rail_path(k):
    s = np.r_[np.linspace(-14.55, 0, Q(10, 5, 2)), np.linspace(0, 9.9, Q(12, 6, 3))[1:], np.linspace(9.9, 14.12, Q(26, 12, 6))[1:]]; b = deck_half(s); d = np.gradient(np.c_[b, s], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[d[:, 1], -d[:, 0]]; n = np.where((n[:, :1] < 0) & (s[:, None] < 14), -n, n); n[-1] = (0, 1); return np.c_[k * b, s, H_RAIL(s) - .125], np.c_[k * n[:, 0], n[:, 1], 0 * s]
def rails(m):
    """Half-round black fender all round"""
    a = np.linspace(-math.pi / 2, math.pi / 2, Q(9, 5, 3)); c = np.cos(a) * .165, np.sin(a) * .125
    for k in (1, -1):
        P, n = rail_path(k); G = P[:, None] + n[:, None] * c[0][None, :, None] + np.array([0, 0, 1.]) * c[1][None, :, None]; m.grid(G, 'rail', want=lambda p, k=k: np.c_[np.where(p[:, 1] < 13.9, k * 1., 0), np.where(p[:, 1] < 10, 0, 1.), np.zeros(len(p))])
        if LOD[0] == 0: m.add(np.r_[[P[0]], G[0]], [(0, j, j + 1) for j in range(1, len(a))], 'rail', want=(0, -1, 0))
    x = np.linspace(-HW - .10, HW + .10, 5); G = np.stack([np.stack([x, np.full(5, -14.53 - q), np.full(5, .855 + z)], -1) for q, z in zip(*c)], 1); m.grid(G, 'rail', want=(0, -1, 0)); [m.add(np.r_[[(q[0][0], -14.53, .855)], q], [(0, j, j + 1) for j in range(1, len(a))], 'rail', want=(d, 0, 0)) for q, d in ((G[0], -1), (G[-1], 1))]
def bulwark(m):
    n = Q(30, 14, 7); u = 1 - np.linspace(1, 0, n) ** 1.7; s0, s1 = 9.9 + u * (14.12 - 9.9), 9.9 + u * (14.6 - 9.9); lo, hi = np.c_[N_RAIL(s0), s0, H_RAIL(s0) - .03], np.c_[N_TOP(s1), s1, H_TOP(s1)]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(hi[:, :2], axis=0).T))]
    for k in (1, -1):
        w = np.linspace(0, 1, Q(5, 3, 2)); G = np.array([(lo * (1 - t) + hi * t) * (k, 1, 1) for t in w]); T = np.array([at('bow', L / 5.38, (g[:, 2] - 1.0) / 1.45) for g in G]); out = lambda p, k=k: np.c_[k * np.maximum(.02, 14.8 - p[:, 1]), np.maximum(0, p[:, 1] - 9) * .4, 0 * p[:, 0]]; m.grid(G, T, want=out)
        d = np.gradient(hi[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; q = np.c_[-d[:, 1], d[:, 0]]; q = np.where((q[:, :1] > 0), -q, q); q[-1] = (0, -1); I = hi.copy(); I[:, :2] += q * .07; I[:, 0] = np.maximum(I[:, 0], 0); I2 = lo.copy(); I2[:, :2] += q * .07; I2[:, 0] = np.maximum(I2[:, 0], 0); I2[:, 2] = 1.12; m.grid(np.array([I * (k, 1, 1), I2 * (k, 1, 1)]), 'green', want=lambda p: -out(p)); m.grid(np.array([hi * (k, 1, 1), I * (k, 1, 1)]), 'black', want=(0, 0, 1), smooth=False)
        if LOD[0] == 0:
            tube(m, (hi + (0, 0, .012)) * (k, 1, 1), .028, 'black', 6)
            for i in np.linspace(3, n - 6, 7).astype(int): a, b = I[i], I2[i]; c = a + np.r_[q[i] * .22, 0]; c2 = b + np.r_[q[i] * .30, 0]; m.add(np.array([a, b, c2, a + np.r_[q[i] * .06, 0]]) * (k, 1, 1), [(0, 1, 2), (0, 2, 3)], 'green', want=(0, 1, 0)); m.add(np.array([a, b, c2, a + np.r_[q[i] * .06, 0]]) * (k, 1, 1) - (0, .002, 0), [(0, 1, 2), (0, 2, 3)], 'green', want=(0, -1, 0))
    s = np.linspace(9.0, 14.05, Q(12, 8, 5)); b = np.where(s < 9.9, 2.52, N_RAIL(np.clip(s, 9.9, 14.12))) - .03; G = np.stack([np.stack([b * t, s, 1.12 + 0 * s], -1) for t in np.linspace(-1, 1, Q(9, 5, 3))]); m.grid(G, at('deck', (G[..., 1] - 9) / 5.1, G[..., 0] / 5.1 + .5), want=(0, 0, 1))
# ---------- house
def outline(): return Polygon([(-14.52, .93), (9.9, .93), (9.9, 1.87), (9.66, 3.88), (STEP, 3.86), (STEP, ROOF), (-11.17, ROOF), (-12.06, UPB), (-13.94, UPB), (-14.52, X.ORANGE)])
AFTWIN = [(-14.27, 1.76), (-13.27, 1.76), (-13.30, 2.56), (-13.83, 2.56)]; RECESS = (-14.38, -13.55, 1.03, 1.44)
def win(q, lo, hi): return rrect(q[0], q[1], lo, hi)
def walls(m):
    far = LOD[0] == 2; W = [win(q, X.UB, X.UT) for q in X.WIN_U] + [win(q, X.LB, X.LT) for q in X.WIN_L]; aw = soft(AFTWIN); D = [rrect(a, b, .93 - .2, X.DOOR_TOP, .14).intersection(box(a, .955, b, 9)) for a, b in X.DOORS.values()]; S0, S1, SZ0, SZ1 = X.SLIDE; rec = box(RECESS[0], RECESS[2], RECESS[1], RECESS[3])
    for k in (1, -1):
        sl = box(S0 + .04, SZ0 + .04, S1 - .04, SZ1 - .04); plate(m, outline(), ([] if far else W + [aw, rec, sl]) + D, wall(k), uside, OUT[k]); f = wall(k)
        if far:
            for w in W + [win(X.SLIDEWIN[:2], *X.SLIDEWIN[2:])]: a, c, b, d = w.bounds; plate(m, box(a, c, b, d), [], wall(k, .012), 'glassfar', OUT[k], 9, 9)
            plate(m, Polygon(AFTWIN), [], wall(k, .012), 'glassfar', OUT[k], 9, 9); continue
        for w in W: window(m, w, f, OUT[k])
        window(m, aw, f, OUT[k], 0, 'black')
        # the sliding door of the upper deck: a plate 3 cm proud, a hood over its track, a drip rail under it
        g = wall(k, .032); hole = win(X.SLIDEWIN[:2], *X.SLIDEWIN[2:]); plate(m, box(S0, SZ0, S1, SZ1), [hole], g, lambda s, h: at('slide', (s - S0) / (S1 - S0), (h - SZ0) / (SZ1 - SZ0)), OUT[k]); window(m, hole, g, OUT[k], 0, 'black', .12); c = [(S0, SZ0), (S1, SZ0), (S1, SZ1), (S0, SZ1)]
        for (a, b), (c_, d) in zip(c, c[1:] + c[:1]): V = np.r_[f(np.array([a, c_]), np.array([b, d])), g(np.array([a, c_]), np.array([b, d]))]; m.add(V, [(0, 1, 3), (0, 3, 2)], 'white', want=np.array([0, (a + c_) / 2 - (S0 + S1) / 2, 0 if a == c_ else ((b + d) / 2 - 3.6) * 9]))
        X0 = side(-2.) ; [bx(m, *sorted((k * (X0 - .01), k * (X0 + .11))), -3.35, -.52, 4.50, 4.56, 'dirtywhite'), bx(m, *sorted((k * (X0 + .085), k * (X0 + .11))), -3.35, -.52, 4.42, 4.50, 'dirtywhite'), bx(m, *sorted((k * (X0 - .01), k * (X0 + .06))), -3.30, -.55, 2.66, 2.71, 'dirtywhite')]
        for a, b in ((-13.2, -8.48), (-4.93, 3.55), (7.2, 9.8)):      # black rubbing strip between white and orange
            s = np.linspace(a, b, max(2, int((b - a) / .8))); P = f(s, np.full(len(s), X.ORANGE + .015)); tube(m, P + OUT[k](P) * .012, .020, 'black', 6)
        # recess with two bollards in the stern quarter
        a, b, c0, d = RECESS; x1 = k * HW; x0 = k * (HW - .42); mid = np.array([(x0 + x1) / 2, (a + b) / 2, (c0 + d) / 2]); bx(m, *sorted((x0, x1)), a, b, c0, d, 'orange', skip='lrafbt'); 
        for P in ([(x0, a, c0), (x0, b, c0), (x0, b, d), (x0, a, d)], [(x0, a, c0), (x1, a, c0), (x1, a, d), (x0, a, d)], [(x0, b, c0), (x1, b, c0), (x1, b, d), (x0, b, d)], [(x0, a, c0), (x1, a, c0), (x1, b, c0), (x0, b, c0)], [(x0, a, d), (x1, a, d), (x1, b, d), (x0, b, d)]): P = np.array(P); m.add(P, [(0, 1, 2), (0, 2, 3)], 'orange', want=mid - P.mean(0))
        for s in (-14.16, -13.86): lathe(m, [(.065, 0), (.06, .02), (.06, .24), (.085, .25), (.085, .28), (0, .29)], (k * (HW - .16), s, c0), (0, 0, 1), 'steel', 12)
def vestibules(m):
    """The two recesses on each side where one boards: floor, ceiling, back wall with door way and life ring, bollards, black rail"""
    for k in (1, -1):
        for nme, (a, b) in X.DOORS.items():
            fw = nme == 'front'; xi = 2.12; so = lambda s: side(np.asarray(s, float)); way = (a + .12, a + 1.55) if fw else (b - 1.55, b - .12)      # the way in lies behind the ramp
            s = np.linspace(a, b, 5); [m.add(np.r_[np.c_[k * so(s), s, np.full(5, z)], np.c_[np.full(5, k * xi), s, np.full(5, z)]], [t for i in range(4) for t in ((i, i + 1, 6 + i), (i, 6 + i, 5 + i))], at(fl, np.r_[s, s] % 1, np.r_[np.zeros(5), np.ones(5) * .5]) if fl != 'dirtywhite' else fl, want=(0, 0, d)) for z, d, fl in ((.955, 1, 'floor'), (X.DOOR_TOP, -1, 'dirtywhite'))]
            for q, d in ((a, 1), (b, -1)): P = np.array([(k * float(so(q)), q, .955), (k * xi, q, .955), (k * xi, q, 2.75), (k * float(so(q)), q, 2.75)]); m.add(P, [(0, 1, 2), (0, 2, 3)], at('bulk', np.array([.1, .5, .5, .1]), np.array([.03, .03, .97, .97])), want=(0, d, 0))
            hole = box(way[0], .955, way[1], 2.62); hw = [rrect(c, c + .30, 1.72, 2.42, .04) for c in ((way[1] + .32, way[1] + .78) if fw else (way[0] - 1.08, way[0] - .62))]; F = lambda s, h: np.c_[np.full(len(s), k * xi), s, h]; plate(m, box(a, .955, b, 2.75), [hole] + (hw if LOD[0] < 2 else []), F, lambda s, h: at('bulk', (s - a) / 6.5 + .1, (h - .9) / 1.9), (k, 0, 0))
            if LOD[0] < 2: [window(m, w, F, lambda p: np.tile([k * 1., 0, 0], (len(p), 1)), 0, 'white', .05) for w in hw]; m.add(F(np.array([hw[0].bounds[0] - .1, hw[1].bounds[2] + .1] * 2)[[0, 1, 3, 2]], np.array([1.6, 1.6, 2.55, 2.55])) - (k * .07, 0, 0), [(0, 1, 2), (0, 2, 3)], 'dark', want=(k, 0, 0))
            m.add(F(np.array([way[0], way[1], way[1], way[0]]), np.array([.955, .955, 2.62, 2.62])) - (k * .9, 0, 0), [(0, 1, 2), (0, 2, 3)], 'dark', want=(k, 0, 0))      # it is dark inside
            for q, d in ((way[0], 1), (way[1], -1)): m.add(np.array([(k * xi, q, .955), (k * (xi - .9), q, .955), (k * (xi - .9), q, 2.62), (k * xi, q, 2.62)]), [(0, 1, 2), (0, 2, 3)], 'yellow', want=(0, d, 0))
            for z, d, c in ((.955, 1, 'green'), (2.62, -1, 'dark')): m.add(np.array([(k * xi, way[0], z), (k * (xi - .9), way[0], z), (k * (xi - .9), way[1], z), (k * xi, way[1], z)]), [(0, 1, 2), (0, 2, 3)], c, want=(0, 0, d))
            if LOD[0] == 2: continue
            for q in (a, b): bx(m, *sorted((k * (float(so(q)) - .03), k * (float(so(q)) + .008))), q - .02, q + .02, .96, 2.60, 'white')
            r0, r1 = (way[1] + .10, b) if fw else (a, way[0] - .10); e = lambda s, z: (k * (float(so(s)) - .06), s, z)
            tube(m, [e(r0, 1.95), e((r0 + r1) / 2, 1.95), e(r1, 1.95)], .030, 'black', 8); tube(m, [e(r0, 1.45), e((r0 + r1) / 2, 1.45), e(r1, 1.45)], .016, 'black', 6); [tube(m, [e(q, .955), e(q, 1.95)], .028, 'black', 8) for q in (r0, r0 + .55 * (r1 - r0))]
            c = (r0 + r1) / 2 + (.25 if fw else -.2); bx(m, *sorted((k * (float(so(c)) - .62), k * (float(so(c)) - .24))), c - .30, c + .30, .955, 1.12, 'black'); [lathe(m, [(.075, 0), (.07, .02), (.07, .30), (.095, .31), (.095, .35), (0, .36)], (k * (float(so(c)) - .43), c + q, 1.12), (0, 0, 1), 'black', 14) for q in (-.17, .17)]
            torus(m, (k * (xi + .06), (way[1] + .62) if fw else (way[0] - .72), 1.60), (1, 0, 0), .30, (.075, .055), 'ring', 28, 10)
            P = [(k * (float(so(c)) - .43), c - .17 + .13 * math.cos(t), 1.17 + .025 * t / 3) for t in np.linspace(0, 12.5, Q(40, 12, 3))]; tube(m, P, .02, 'rope', 6)
            if LOD[0] == 0: bx(m, *sorted((k * 2.5, k * 2.75)), (a + b) / 2 - .55, (a + b) / 2 + .55, 2.69, 2.745, 'grey'); bx(m, *sorted((k * 2.55, k * 2.70)), (a + b) / 2 - .5, (a + b) / 2 + .5, 2.675, 2.692, 'lampwhite', 'lamp_inside')
RAMP = dict(front=(3.72, 5.25), aft=(-6.55, -5.02))
def ramp(k, nme):
    """Boarding ramp: stands upright as a gate, turns about its foot (own origin) and lies on the pontoon when open. Orange outside, grey tread inside, black lip"""
    m = Mesh(); a, b = RAMP[nme]; w = (b - a) / 2; t = .05; H = .92; c = (a + b) / 2; sl = 2 * BEND * max(0, c - SB) * k
    bx(m, *sorted((0, k * t)), -w, w, -.10, H, 'orange', faces={('r' if k > 0 else 'l'): 'gate', ('l' if k > 0 else 'r'): 'gatein'})
    if LOD[0] < 2:
        for s in np.linspace(-w + .03, w - .03, 4): bx(m, *sorted((k * t, k * (t + .045))), s - .02, s + .02, -.08, H - .02, 'orange')
        for z in (.35, H - .03): bx(m, *sorted((k * t, k * (t + .040))), -w + .01, w - .01, z - .02, z + .02, 'orange')
        [tube(m, [(k * .03, s - .09, .0), (k * .03, s + .09, .0)], .035, 'black', 8) for s in (-w + .25, w - .25)]
    beam(m, (k * .085, -w - .03, H + .08), (k * .085, w + .03, H + .08), .23, .014, 'black', up=(-k, 0, 1))
    return m, (k * (float(side(c)) + .035), c, 1.08), sl
def roofs(m):
    """Upper roof, lower aft roof, bridge deck, the walls between them"""
    def deck(s0, s1, z, field, inset=0., n=8, x=None):
        s = np.linspace(s0, s1, Q(n, 5, 2)); G = np.stack([np.stack([t * (side(s) - inset), s, z + .05 * (1 - t * t) + 0 * s], -1) for t in np.linspace(-1, 1, Q(9, 5, 3))]); m.grid(G, at(field, (G[..., 1] - s0) / (s1 - s0), G[..., 0] / 7 + .5), want=(0, 0, 1))
    deck(-11.17, STEP, ROOF - .0, 'roof', n=20); deck(-13.94, -11.9, UPB, 'aftdeck'); deck(STEP - .02, 9.66, BRIDGE, 'deck')
    x = np.linspace(-1, 1, Q(9, 5, 3)); cam = .05 * (1 - x * x)
    lo, hi = np.c_[x * HW, np.full(len(x), -12.06), UPB + cam - .01], np.c_[x * HW, np.full(len(x), -11.17), ROOF + cam]; w = np.linspace(0, 1, Q(5, 3, 2)); G = np.array([lo * (1 - t) + hi * t for t in w]); m.grid(G, at('uaft', (G[..., 0] + 3.56) / 7.12, (G[..., 2] - 2.78) / 2.11), want=(0, -1, 0))
    lo, hi = np.c_[x * HW, np.full(len(x), -14.52), np.full(len(x), .92)], np.c_[x * HW, np.full(len(x), -14.52), np.full(len(x), X.ORANGE)]; hi2 = np.c_[x * HW, np.full(len(x), -13.94), UPB + cam]
    m.grid(np.array([lo, (lo + hi) / 2, hi]), np.array([at('stern', (q[:, 0] + 3.56) / 7.12, (q[:, 2] + 1.) / 3.93) for q in (lo, (lo + hi) / 2, hi)]), want=(0, -1, 0))
    F = lambda u, v: np.c_[u * HW / 3.46, -14.52 + v * .58, X.ORANGE + v * (UPB - X.ORANGE) + .05 * (1 - (u / 3.46) ** 2) * v]; nrm = lambda p: np.tile(np.array([0, -1.22, .58]) / math.hypot(1.22, .58), (len(p), 1)); W = [soft([(c - .52, .10), (c + .52, .10), (c + .46, .82), (c - .46, .82)], .07) for c in (-1.42, -.22, .98)]
    plate(m, box(-3.46, 0, 3.46, 1), W, F, lambda u, v: at('stern', (u + 3.56) / 7.12, (X.ORANGE + v * 1.22 + 1.) / 3.93), nrm, .8, .5); [window(m, w, F, nrm, .66 if LOD[0] == 0 else 0, 'black') for w in W]
    if LOD[0] < 2: G_ = lambda u, v: F(u, v) - nrm(np.zeros((len(u), 3))) * .09; plate(m, box(-3.40, .02, 3.40, .97), W, G_, 'yellow', lambda p: -nrm(p), 1.2, 1); m.add(np.array([(-3.4, -14.42, FLOOR), (3.4, -14.42, FLOOR), (3.4, -14.42, 1.62), (-3.4, -14.42, 1.62)]), [(0, 1, 2), (0, 2, 3)], 'yellow', want=(0, 1, 0))
    tube(m, [(-3.3, -14.50, 1.70), (3.3, -14.50, 1.70)], .022, 'black', 6)
    a = STEP; b = float(side(a)); m.grid(np.array([np.c_[x * b, np.full(len(x), a), np.full(len(x), BRIDGE)], np.c_[x * b, np.full(len(x), a), ROOF + cam]]), 'dirtywhite', want=(0, 1, 0), smooth=False)
    for k in (1, -1): plate(m, Polygon([(STEP, 3.79), (9.64, 3.79), (9.64, 3.879), (STEP, 3.859)]), [], wall(k, -.03), 'white', lambda p, k=k: -OUT[k](p), 1, 1); s = np.linspace(STEP, 9.66, 6); z = 3.86 + (s - STEP) * .02 / 3.86; m.grid(np.array([np.c_[k * (side(s) - o), s, z] for o in (0, .03)]), 'white', want=(0, 0, 1), smooth=False)
    if LOD[0] == 0:
        for k in (1, -1): s = np.linspace(-11.15, STEP - .02, 20); tube(m, np.c_[k * (side(s) - .015), s, np.full(20, ROOF + .01)], .022, 'green', 6)
FW = lambda h: np.interp(h, [1.1, 1.87, 3.88], [2.52, 2.52, 2.566]); FS = lambda h: 9.90 - np.maximum(0, np.asarray(h) - 1.87) * .12; FB = lambda h: .85 - (np.asarray(h) - 1.87) * .16
def front_pt(a, h): h = np.asarray(h, float); return np.c_[a * FW(h), FS(h) + FB(h) * (1 - np.asarray(a) ** 2), h + .05 * (1 - np.asarray(a) ** 2) * (h > 3.8)]
def front(m):
    a = np.linspace(-1, 1, Q(21, 11, 7)); G = np.array([front_pt(a, np.full(len(a), h)) for h in Q((1.10, 1.6, 2.2, 2.8, 3.4, 3.88), (1.10, 2.4, 3.88), (1.1, 3.88))]); m.grid(G, at('front', G[..., 0] / 5.38 + .5, (G[..., 2] - 1.6) / 2.4), want=(0, 1, 0))
    b = np.linspace(-1, 1, Q(21, 11, 7)); P = front_pt(b, np.full(len(b), 3.88)); I = P * (1, 1, 0) + (0, 0, BRIDGE + .02); I[:, 1] -= .06; m.grid(np.array([P, I]), 'white', want=(0, -1, .5), smooth=False); q = np.c_[b * side(9.6), np.full(len(b), 9.6), np.full(len(b), BRIDGE + .02)]; m.grid(np.array([I, q]), 'green', want=(0, 0, 1), smooth=False)
    if LOD[0] == 2: return
    first = len(m.m); m.small = lambda: slice(first, last)
    f = lambda x, h, o=0.: front_pt(np.array([x / 2.55]), np.array([h]))[0] + (0, o, 0)
    for x in (-1.39, -1.03): tube(m, [f(x, h, .12) for h in (1.12, 2.0, 3.0, 3.75)], .020, 'black', 6); tube(m, [f(x, 2.55, .02), f(x, 2.55, .14), f(x, 3.2, .14), f(x, 3.9, .16), f(x, 4.62, .16), f(x, 4.76, .08), f(x, 4.72, -.10), f(x, 4.62, -.20)] if x > -1.2 else [f(x - .06, 2.55, .02), f(x - .06, 2.55, .14), f(x - .06, 3.9, .16), f(x - .06, 4.62, .16), f(x - .06, 4.76, .08), f(x - .06, 4.72, -.1), f(x - .06, 4.62, -.2)], .022, 'black', 8)
    for h in np.arange(1.35, 3.8, .28): tube(m, [f(-1.39, h, .12), f(-1.03, h, .12)], .014, 'black', 6, False)
    for x, h in ((1.86, 3.56), (-1.87, 3.56)): lathe(m, [(.045, 0), (.045, .10), (.085, .14), (.085, .20), (.0, .21)], f(x, h, -.01), (0, 1, 0), 'white', 14)
    for x in (.98, -.01, -.88): p = f(x, 3.47); bx(m, x - .06, x + .06, p[1] - .02, p[1] + .10, 3.36, 3.58, 'dirtywhite')
    p = f(.36, 3.1); bx(m, .27, .45, p[1], p[1] + .28, 3.05, 3.16, 'dirtywhite'); lathe(m, [(0, 0), (.10, 0), (.06, .08), (.05, .20), (.03, .24)], (.36, p[1] + .13, 2.80), (0, 0, 1), 'steel', 14); bx(m, -.09, .05, f(0, 3.1)[1] - .02, f(0, 3.1)[1] + .10, 3.05, 3.18, 'black')
    for x in (-2.3, -1.9, .12, .56, 1.0, 1.4, 1.8, 2.15): tube(m, [f(x, 1.62, -.10), f(x, 1.62, .05), f(x, 1.86, .05), f(x, 1.86, -.10)], .010, 'dirtywhite', 5, False)
    P = f(.95, 1.5, .065); m.add(np.array([(1.2, P[1] + .1, 1.13), (1.85, P[1] - .05, 1.13), (1.85, P[1] - .25, 2.15), (1.2, P[1] - .1, 2.15)]), [(0, 1, 2), (0, 2, 3)], 'dirtywhite', want=(0, 1, 0)); m.add(np.array([(1.2, P[1] + .098, 1.13), (1.85, P[1] - .052, 1.13), (1.85, P[1] - .252, 2.15), (1.2, P[1] - .102, 2.15)]), [(0, 1, 2), (0, 2, 3)], 'dirtywhite', want=(0, -1, 0)); last = len(m.m)      # a hatch cover leaning on the wall
def foredeck(m):
    if LOD[0] == 2: return
    for x in (1.55, -1.58): lathe(m, [(.12, 0), (.11, .02), (.105, .95), (.125, .96), (.125, 1.0), (0, 1.01)], (x, 11.5, 1.12), (0, 0, 1), 'black', 16); tube(m, [(x - .24, 11.5, 1.85), (x + .24, 11.5, 1.85)], .02, 'black', 8)
    for x in (.42, -.45):      # fairleads: two horns on a foot
        z = float(H_TOP(14.0)); bx(m, x - .17, x + .17, 13.92, 14.08, z - .02, z + .03, 'black'); [tube(m, [(x + d * .15, 14.0, z + .02), (x + d * .17, 14.0, z + .10), (x + d * .10, 14.0, z + .15), (x + d * .05, 14.0, z + .14)], [.035, .03, .024, .016], 'black', 8) for d in (1, -1)]
    lathe(m, [(0, -.38), (.17, -.38), (.17, -.33), (.09, -.31), (.09, .31), (.17, .33), (.17, .38), (0, .38)], (0, 12.3, 1.62), (1, 0, 0), 'green', 18); [bx(m, x - .05, x + .05, 12.1, 12.5, 1.12, 1.66, 'green') for x in (-.5, .5)]; tube(m, [(-.5, 12.3, 1.62), (.5, 12.3, 1.62)], .05, 'green', 8); bx(m, .55, .95, 12.05, 12.5, 1.12, 1.6, 'green')
    [lathe(m, [(.07, 0), (.07, .45), (.12, .55), (.14, .62), (.0, .63)], (x, s, 1.12), (0, 0, 1), 'green', 14) for x, s in ((1.0, 10.95), (-.4, 13.1))]; tube(m, [(0, 14.42, 2.25), (0, 14.60, 3.15)], [.03, .02], 'post', 8)
    P = [(1.0 + .32 * math.cos(t), 12.7 + .28 * math.sin(t), 1.15 + .012 * t) for t in np.linspace(0, 21, Q(60, 16, 3))]; tube(m, P, .022, 'rope', 6)
def railing(m, P, z0=BRIDGE + .02, hs=(.31, .60), top=.92, step=1.05, foot=None):
    """White posts and bars, black top rail"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at_ = lambda t: np.array([np.interp(t, L, P[:, i]) for i in range(2)]).T; n = max(2, round(L[-1] / step) + 1)
    for h, r, c in [(h, .013, 'post') for h in hs] + [(top, .021, 'black')]: tube(m, np.c_[P[:, :2], np.full(len(P), z0 + h)], r, c, 6 if h != top else 8)
    for t in np.linspace(0, L[-1], n): x, s = at_(t); tube(m, [(x, s, z0 - .02), (x, s, z0 + top)], .017, 'post', 6, False)
def bridge_rails(m):
    if LOD[0] == 2: return
    for k in (1, -1): s = np.linspace(STEP + .02, 9.55, Q(12, 6, 2)); railing(m, np.c_[k * (side(s) - .04), s])
    f = lambda x0, x1: np.array([front_pt(np.array([x / 2.55]), np.array([3.88]))[0][:2] - (0, .04) for x in np.linspace(x0, x1, Q(12, 6, 3))]); railing(m, f(2.5, -.98)); railing(m, f(-1.48, -2.5))
    for k in (1, -1):
        for s in (6.55, 7.62): torus(m, (k * (float(side(s)) - .13), s, BRIDGE + .50), (1, 0, 0), .30, (.075, .055), 'ring'); [beam(m, (k * (float(side(s)) - .13), s, BRIDGE + .50), (k * (float(side(s)) - .13), s + .33 * math.sin(t), BRIDGE + .5 + .33 * math.cos(t)), .03, .07, 'white') for t in (0, 2.1, 4.2)] if LOD[0] == 0 else 0
        b = float(side(8.7)); tube(m, [(k * (b - .04), 8.7, 4.74), (k * (b + .55), 8.95, 4.95), (k * (b + .55), 8.95, 5.08)], .016, 'black', 6); bx(m, *sorted((k * (b + .47), k * (b + .63))), 8.92, 8.97, 4.98, 5.34, 'black')      # rear mirror
# ---------- wheelhouse: a wall unrolled along t from the aft starboard edge round the front to port
def wh_plan():
    P = [(2.25, 5.0), (2.25, 8.72)] + [(1.80 + .45 * math.cos(a), 8.72 + .36 * math.sin(a)) for a in np.linspace(.2, 1.35, Q(7, 4, 2))] + [(x, 9.10 - .10 * (x / 1.72) ** 2) for x in np.linspace(1.62, 0, Q(6, 3, 2))]; P = np.array(P); return np.r_[P, (P * (-1, 1))[:-1][::-1]]
def wheelhouse(m):
    P = wh_plan(); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; tot = L[-1]; mid = tot / 2; lean = lambda s, h: .40 * (h - 4.88) * np.clip((s - 8.0) / 1.0, 0, 1)
    def f(t, h, off=0.): x, s = np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1]); e = .02; d = np.c_[np.interp(t + e, L, P[:, 0]) - np.interp(t - e, L, P[:, 0]), np.interp(t + e, L, P[:, 1]) - np.interp(t - e, L, P[:, 1])]; d /= np.linalg.norm(d, axis=1)[:, None]; return np.c_[x + d[:, 1] * off, s - d[:, 0] * off + lean(s, h), h]
    def nrm(p): a = np.clip((p[:, 1] - lean(p[:, 1], p[:, 2]) - 8.6) / .5, 0, 1); f_ = np.abs(p[:, 0]) < 1.7; n = np.c_[np.sign(p[:, 0]) * np.where(f_, .06 * np.abs(p[:, 0]), 1 - .75 * a), np.where(f_, 1, .9 * a), np.where(f_, -.35, -.2 * a)]; return n / np.linalg.norm(n, axis=1)[:, None]
    T = lambda s: s - 5.0; fx = lambda x: float(np.interp(-x, -P[:, 0][(P[:, 1] > 8.98)], L[P[:, 1] > 8.98])); poly = Polygon([(0.02, ROOF), (.78, 5.80), (.78, 5.80), (tot - .78, 5.80), (tot - .02, ROOF), (tot - .79, ROOF), (tot - .79, BRIDGE), (.79, BRIDGE), (.79, ROOF)]); H = []
    sd = [(5.88, 6.90, 4.78, 5.48), (8.24, 9.02 - .3 + .02, 4.79, 5.50)]
    for a, b, c, d in sd: q = rrect(T(a), T(b), c, d, .05); H += [q, shapely.affinity.scale(q, -1, 1, origin=(mid, 0))]
    for a, b in ((1.50, .64), (.44, -.44), (-.64, -1.50)): H.append(rrect(fx(a), fx(b), 4.90, 5.58, .05))
    door = [rrect(T(7.14), T(8.04), BRIDGE + .06, 5.56, .05)]; door.append(shapely.affinity.scale(door[0], -1, 1, origin=(mid, 0))); uv = lambda t, h: np.where((np.minimum(t, tot - t) < 4.0)[:, None], at('whside', np.minimum(t, tot - t) / 4.9, (h - 3.75) / 2.3), at('whfront', (t - 4.0) / (tot - 8.0), (h - 3.75) / 2.3))
    if LOD[0] == 2: plate(m, poly, [], f, uv, nrm, .06, .4); [plate(m, box(*h.bounds), [], lambda t, h_: f(t, h_, .012), 'glassfar', nrm, 9, 9) for h in H + [rrect(T(7.2), T(7.98), 4.7, 5.5), rrect(tot - T(7.98), tot - T(7.2), 4.7, 5.5)]]
    else:
        plate(m, poly, H + door, f, uv, nrm, .15, .4); [window(m, h, f, nrm, 0, 'black', .05) for h in H]; inner = lambda t, h: f(t, h, -.05); plate(m, poly.buffer(-.01), H + door, inner, 'cream', lambda p: -nrm(p), .15, .8)
        for q in door:
            a, c, b, d = q.bounds; g = rrect(a + .10, b - .10, 4.70, d - .08, .04); n2 = lambda p: np.c_[np.sign(p[:, 0]), 0 * p[:, 0], 0 * p[:, 0]]; plate(m, q, [g], lambda t, h: f(t, h, -.045), 'brown', n2); window(m, g, lambda t, h: f(t, h, -.045), n2, 0, 'black', .02); plate(m, q, [g], lambda t, h: f(t, h, -.06), 'brown', lambda p: -n2(p), 9, 9); ring_(m, q, f, n2, ((.03, 0), (.03, .012), (0, .012), (0, -.05)), 'black'); 
    for z, s0, s1, u in ((0, 0, 0, 0),):      # aft wall, leaning, with two windows
        F = lambda x, v: np.c_[x, 5.02 + v * .76, ROOF + v * 1.04]; n3 = lambda p: np.tile(np.array([0, -1.04, .76]) / 1.288, (len(p), 1)); W = [rrect(c - .42, c + .42, .28, .82, .05) for c in (-1.3, 1.3)]; plate(m, box(-2.25, 0, 2.25, 1), W if LOD[0] < 2 else [], F, 'orange', n3); [window(m, w, F, n3, 0, 'black', .075) for w in W] if LOD[0] < 2 else 0; plate(m, box(-2.18, .02, 2.18, 1), W, lambda x, v: F(x, v) + np.array([0, .05, -.04]), 'cream', lambda p: -n3(p)) if LOD[0] < 2 else 0; m.add(np.array([(-2.2, 5.7, 5.755), (2.2, 5.7, 5.755), (2.2, 9.1, 5.755), (-2.2, 9.1, 5.755)]), [(0, 1, 2), (0, 2, 3)], 'cream', want=(0, 0, -1)) if LOD[0] < 2 else 0
    # roof: a slab with a visor, edges a little lower in front
    O = [(2.34, 5.62), (2.36, 8.60), (1.98, 9.22), (1.0, 9.47), (0, 9.54)]; O = np.array(O + [(-x, s) for x, s in O[:-1]][::-1]); top = lambda s: 5.98 - .02 * (s - 5.6); n = len(O)
    for z, d, c in ((0, 1, 'whroof'), (-.17, -1, 'orange')): V = np.c_[O, top(O[:, 1]) + z]; V = np.r_[V, [(0, 7.6, top(7.6) + z + (.05 if d > 0 else 0))]]; m.add(V, [(i, (i + 1) % n, n) for i in range(n)], at(c, (V[:, 1] - 5.6) / 4.5, V[:, 0] / 5 + .5) if c == 'whroof' else c, want=(0, 0, d))
    V = np.r_[np.c_[O, top(O[:, 1])], np.c_[O, top(O[:, 1]) - .17]]; m.add(V, [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))], 'orange', want=lambda p: p * (1, 1, 0) - (0, 7.6, 0))
    for k, c in ((1, 'greenlamp'), (-1, 'redlamp')): bx(m, *sorted((k * 2.36, k * 2.44)), 5.85, 6.95, 5.68, 6.08, 'black'); bx(m, *sorted((k * 2.44, k * 2.62)), 5.85, 5.90, 5.68, 6.08, 'black'); lathe(m, [(0, -.09), (.07, -.09), (.07, .09), (0, .09)], (k * 2.51, 5.965, 5.88), (0, 0, 1), c, 12, 'lamp_starboard' if k > 0 else 'lamp_port')
    if LOD[0] < 2:
        bx(m, -1.5, 1.5, 8.40, 8.76, 4.50, 4.72, 'dark'); bx(m, -.5, .5, 8.3, 8.6, 3.85, 4.80, 'canvas'); tube(m, [(0, 7.7, 3.85), (0, 7.7, 5.0)], .05, 'dark', 8); bx(m, -.25, .25, 7.5, 7.95, 4.3, 4.42, 'dark'); bx(m, -.25, .25, 7.45, 7.55, 4.4, 5.05, 'dark'); m.add(np.array([(-2.2, 5.8, BRIDGE + .04), (2.2, 5.8, BRIDGE + .04), (2.2, 9.0, BRIDGE + .04), (-2.2, 9.0, BRIDGE + .04)]), [(0, 1, 2), (0, 2, 3)], 'dark', want=(0, 0, 1)); m.add(np.array([(-2.2, 5.8, BRIDGE), (2.2, 5.8, BRIDGE), (2.2, 5.8, ROOF), (-2.2, 5.8, ROOF)]), [(0, 1, 2), (0, 2, 3)], 'cream', want=(0, 1, 0)); m.add(np.array([(-2.2, 5.1, ROOF + .01), (2.2, 5.1, ROOF + .01), (2.2, 5.8, ROOF + .01), (-2.2, 5.8, ROOF + .01)]), [(0, 1, 2), (0, 2, 3)], 'cream', want=(0, 0, 1))
        for x in (1.07, 0, -1.07): p = f(np.array([fx(x)]), np.array([5.66]))[0]; bx(m, x - .32, x + .32, p[1] - .02, p[1] + .06, 5.61, 5.70, 'dirtywhite')      # wiper boxes
# ---------- roof gear
def masts(m):
    top = 5.97; tube(m, [(0, 6.10, top - .05), (0, 6.05, 7.2), (0, 5.98, 8.5), (0, 5.88, 9.84)], [.155, .125, .09, .05], 'white', 14); tube(m, [(0, 5.86, 9.8), (0, 5.72, 10.89)], [.016, .008], 'white', 6)
    if LOD[0] == 2: beam(m, (0, 5.9, 8.3), (0, 7.15, 8.45), .4, .24, 'white'); return
    V = np.array([(-.36, 5.9, 8.26), (.36, 5.9, 8.26), (.26, 7.25, 8.34), (-.26, 7.25, 8.34), (-.05, 6.0, 7.92), (.05, 6.0, 7.92)]); m.add(V, [(0, 1, 2), (0, 2, 3)], 'white', want=(0, 0, 1)); m.add(V, [(3, 2, 5), (3, 5, 4)], 'dirtywhite', want=(0, 0, -1)); m.add(V, [(0, 3, 4)], 'white', want=(-1, 0, 0)); m.add(V, [(1, 2, 5)], 'white', want=(1, 0, 0)); m.add(V, [(0, 4, 5), (0, 5, 1)], 'white', want=(0, -1, 0))
    tube(m, [(-.85, 5.95, 8.26), (.85, 5.95, 8.26)], .025, 'white', 8); lathe(m, [(.0, .0), (.17, .0), (.19, .06), (.17, .15), (.06, .19), (.05, .24), (0, .24)], (0, 7.02, 8.33), (0, 0, 1), 'white', 18)
    tube(m, [(0, 6.05, 7.55), (0, 7.1, 7.55)], .018, 'white', 6); tube(m, [(0, 6.15, 7.0), (0, 6.75, 7.55)], .014, 'white', 6); lathe(m, [(.02, 0), (.03, .15), (.09, .26), (.0, .22)], (0, 6.2, 8.02), (0, 1, 0), 'black', 12)
    for x, s, h in ((0, 6.20, 9.45), (-.50, 5.92, 9.02), (-.50, 6.03, 7.28), (0, 5.72, 8.95)):      # lanterns on brackets
        beam(m, (0, 5.93, h - .13), (x, s, h - .11), .05, .03, 'white'); lathe(m, [(0, -.10), (.075, -.10), (.075, -.07), (.0, -.07)], (x, s, h), (0, 0, 1), 'black', 12); lathe(m, [(.055, -.07), (.055, .07)], (x, s, h), (0, 0, 1), 'redlamp' if x else 'lens', 12, 'lamp_mast' if not x else 'skin'); lathe(m, [(.08, .07), (.08, .09), (0, .13)], (x, s, h), (0, 0, 1), 'black', 12); lathe(m, [(0, .0699), (.08, .07)], (x, s, h), (0, 0, 1), 'black', 12)
    if LOD[0] == 0: [tube(m, [(-q, a, h), (q, a, h)], .011, 'white', 5) for h in np.arange(6.3, 9.7, .31) for a in [np.interp(h, [5.92, 7.2, 8.5, 9.84], [6.10, 6.05, 5.98, 5.88])] for q in [np.interp(h, [5.92, 9.84], [.23, .13])]]
    lathe(m, [(.12, 0), (.09, .1), (.06, .85), (.05, .95)], (1.02, 8.5, 5.93), (0, 0, 1), 'white', 14); c = np.array([1.02, 8.5, 7.22]); lathe(m, [(0, -.20), (.17, -.19), (.23, -.12), (.24, .20), (.22, .21)], c, (0, 1, 0), 'white', 22); lathe(m, [(.22, .21), (.21, .10), (.12, .03), (0, .0)], c, (0, 1, 0), 'lens', 22, 'lamp_search'); [tube(m, [c + (0, 0, -.42), c + (d * .25, 0, -.25), c + (d * .247, 0, .02)], .014, 'white', 6) for d in (1, -1)]
    r = np.random.default_rng(3); a, b = np.meshgrid(np.linspace(0, math.tau, Q(19, 10, 5)), np.linspace(0, 1, Q(8, 5, 3)), indexing='ij'); w = 1 + .06 * np.sin(5 * a + 3 * b) + .04 * np.sin(9 * a - 4 * b); R_ = .24 * np.sqrt(np.maximum(0, 1 - (b * 1.0) ** 3.2)) * w; G = np.stack([-.35 + R_ * np.cos(a), 8.6 + R_ * np.sin(a), 5.93 + .56 * b], -1); m.grid(G, 'canvas', want=lambda p: p - (-.35, 8.6, 6.1))      # compass under its cover
    for x in (.55, -.95): tube(m, [(x, 6.6, 5.9), (x, 6.6, 6.22), (x, 6.75, 6.30), (x, 6.88, 6.18), (x, 6.88, 5.9)], .018, 'black', 6)
    for a, b in (((.05, 7.2, 8.32), (0, 14.40, 2.30)), ((0, 5.9, 8.26), (0, -7.15, 6.70)), ((.3, 6.0, 8.26), (2.1, 5.7, 5.95)), ((-.3, 6.0, 8.26), (-2.1, 5.7, 5.95)), ((.3, 6.4, 8.27), (1.7, 8.9, 5.93)), ((-.3, 6.4, 8.27), (-1.7, 8.9, 5.93))): a, b = np.array(a), np.array(b); t = np.linspace(0, 1, Q(12, 5, 2))[:, None]; tube(m, a * (1 - t) + b * t - np.c_[0 * t, 0 * t, 4 * t * (1 - t)] * (.14 if abs((b - a)[1]) > 9 else .02), .009, 'wire', 4, False)
    for x, s, h0, h1 in ((2.2, 5.9, 5.95, 7.9), (-2.2, 6.1, 5.95, 7.3), (3.1, -11.0, 4.76, 5.25)): tube(m, [(x, s, h0), (x, s, h1)], [.014, .007], 'white', 5)
def funnel(m):
    lo = [(-10.10, .47), (-9.7, .55), (-6.75, .55), (-6.35, .50), (-6.23, .30)]; hi = [(-9.85, .42), (-9.5, .47), (-6.95, .47), (-6.6, .43), (-6.47, .26)]; z = np.array(Q((4.74, 5.2, 5.7, 6.12), (4.74, 6.12), (4.74, 6.12)))
    for k in (1, -1):
        G = np.array([[(k * (a[1] + (b[1] - a[1]) * t), a[0] + (b[0] - a[0]) * t, 4.74 + 1.38 * t) for a, b in zip(lo, hi)] for t in (z - 4.74) / 1.38]); m.grid(G, at('funnel', (G[..., 1] + 10.1) / 3.87, (G[..., 2] - 4.70) / 1.45), want=lambda p, k=k: np.c_[np.full(len(p), k), np.where(p[:, 1] > -6.7, 1., 0), 0 * p[:, 0]], smooth=False)
    for (a, b), d in (((lo[0], hi[0]), -1), ((lo[-1], hi[-1]), 1)): V = np.array([(-a[1], a[0], 4.74), (a[1], a[0], 4.74), (b[1], b[0], 6.12), (-b[1], b[0], 6.12)]); m.add(V, [(0, 1, 2), (0, 2, 3)], at('funnelend', np.array([0, 1, 1, 0.]), np.array([.03, .03, .98, .98])), want=(0, d, 0))
    C = np.array([(-9.90, 6.10, .46), (-10.35, 6.27, .40), (-8.75, 6.66, .32), (-7.15, 6.74, .30), (-6.42, 6.12, .30)])      # black cap: a beak aft
    V = np.r_[C[:, [2, 0, 1]], C[:, [2, 0, 1]] * (-1, 1, 1), [(.51, -9.5, 6.11), (.51, -6.95, 6.11), (-.51, -9.5, 6.11), (-.51, -6.95, 6.11)]]; c = np.array([0, -8.3, 6.3]); m.add(V, [(0, 1, 10), (1, 2, 10), (10, 2, 3), (10, 3, 11), (11, 3, 4), (5, 6, 12), (6, 7, 12), (12, 7, 8), (12, 8, 13), (13, 8, 9), (1, 2, 7), (1, 7, 6), (2, 3, 8), (2, 8, 7), (3, 4, 9), (3, 9, 8), (0, 1, 6), (0, 6, 5), (0, 10, 12), (0, 12, 5), (10, 11, 13), (10, 13, 12), (11, 4, 9), (11, 9, 13)], 'rail', want=lambda p: (p - c) * (1.5, .5, 1.5)); lathe(m, [(.14, -.1), (.14, .08), (.10, .13), (0, .14)], (0, -8.0, 6.72), (0, 0, 1), 'black', 14)
    if LOD[0] == 0: [bx(m, x - .09, x + .09, -10.02, -9.84, 5.92, 6.08, 'dirtywhite') for x in (.28, -.28)]
def raft(m, c, ax, stand):
    L, r = .74, .345; prof = [(0, -L), (r * .55, -L + .01), (r * .86, -L + .07), (r, -L + .17), (r, L - .17), (r * .86, L - .07), (r * .55, L - .01), (0, L)]; lathe(m, prof if LOD[0] < 2 else [(0, -L), (r, -L), (r, L), (0, L)], c, ax, 'raft', 20); c = np.array(c, float); ax = np.array(ax, float); y = np.array([ax[1], ax[0], 0])
    if LOD[0] == 2: beam(m, c - (0, 0, stand + .05), c - (0, 0, r - .03), .5, .5, 'alu', up=(0, 1, 0)); return
    if LOD[0] == 0: [torus(m, c + ax * q, ax, r + .004, .014, 'steel', 22, 4) for q in (-.42, -.14, .14, .42)]
    for q in (-.36, .36): beam(m, c + ax * q + y * .33 - (0, 0, r - .10), c + ax * q - y * .33 - (0, 0, r - .10), .05, .05, 'alu'); [beam(m, c + ax * q + y * d * .31 - (0, 0, r - .10), c + ax * q + y * d * .36 - (0, 0, stand), .05, .05, 'alu') for d in (1, -1)]; [beam(m, c + ax * q + y * d * .33 - (0, 0, r - .10), c + ax * q + y * d * .40 - (0, 0, -.06), .045, .03, 'alu') for d in (1, -1)]
    [beam(m, c - ax * .5 + y * d * .36 - (0, 0, stand - .03), c + ax * .5 + y * d * .36 - (0, 0, stand - .03), .05, .05, 'alu') for d in (1, -1)]
def gear(m):
    raft(m, (2.15, -2.55, ROOF + .70), (0, 1, 0), .68); raft(m, (-2.15, -1.2, ROOF + .70), (0, 1, 0), .68); [raft(m, (x, -12.92, UPB + .80), (1, 0, 0), .78) for x in (2.25, -2.25)]
    if LOD[0] == 2: bx(m, 1.08, 1.12, -11.0, -9.3, 5.05, 5.36, 'black'); bx(m, -1.12, -1.08, -11., -9.3, 5.05, 5.36, 'black'); [bx(m, x - .02, x + .02, -10.2, -10.1, 4.74, 5.06, 'steel', skip='bt') for x in (1.1, -1.1)]
    else:
        for k in (1, -1): bx(m, *sorted((k * 1.08, k * 1.12)), -11.0, -9.3, 5.05, 5.36, 'black'); [tube(m, [(k * 1.10, s, 4.76), (k * 1.10, s, 5.06)], .022, 'steel', 6) for s in (-10.8, -10.15, -9.5)]
        for x in (-.24, .24): tube(m, [(x, -11.62, 3.95), (x, -11.75, 4.02), (x, -11.42, 4.9), (x, -11.20, 5.55), (x, -11.05, 5.72), (x, -10.85, 5.62), (x, -10.72, 4.78)], .022, 'black', 8)
        for h in np.arange(3.05, 4.75, .27): s = -12.06 + (h - UPB) / 1.92 * .89 - .09; tube(m, [(-.24, s + .08, h), (-.24, s, h), (.24, s, h), (.24, s + .08, h)], .013, 'black', 6)
        for x, z in ((2.55, 3.72), (-2.45, 3.72)): torus(m, (x, -11.71, z), (0, .905, -.42), .30, (.075, .055), 'ring')
        for x in (-2.0, .1, 1.9): bx(m, x - .16, x + .16, -11.33, -11.20, 4.52, 4.62, 'dirtywhite')
        for x in (-1.0, 0, 1.2): lathe(m, [(.045, 0), (.045, .10), (.08, .14), (.08, .2), (0, .21)], (x, -14.0, 2.72), (0, -1, 0), 'white', 12)
        [tube(m, [(k * 2.9, s, 4.76), (k * 2.9, s, 5.05), (k * 2.9, s + .10, 5.16), (k * 2.9, s + .2, 5.05), (k * 2.9, s + .2, 4.97)], .035, 'white', 10) for k, s in ((1, -.3), (-1, 3.9), (1, -5.6), (-1, -5.4))]
        lathe(m, [(.10, 0), (.10, .05), (.07, .06), (.07, .20), (.10, .21), (.10, .24), (0, .26)], (-.12, -14.02, 2.86), (0, 0, 1), 'black', 14)
    tube(m, [(0, -13.98, 2.86), (0, -14.98, 5.27)], [.035, .02], 'post', 8)
    T = [-14.36, -9.3, -4.5, -.5, 2.95, 7.95, 10.15]
    for k in (1, -1):
        for i, s in enumerate(T):
            b = float(deck_half(np.array(s))); a = 2 * BEND * max(0, s - SB) if s < 9.9 else .30; n = np.array([k, a, 0]) / math.hypot(1, a); c = np.array([k * b, s, .60 + .03 * (i % 3)]) + n * .295; torus(m, c, n + (0, .05 * ((i * 7) % 3 - 1), .06), .315, (.115, .115), 'tyre', 26, 10)
            if LOD[0] < 2: e = np.array([k * b, s + .16 * (-1) ** i, 1.40]) + n * .03; P = [e, e * .5 + (c + (0, 0, .43)) * .5 + n * .06, c + (0, 0, .44) + n * .08, c + (0, 0, .30) + n * .13, c + (0, 0, .18), c + (0, 0, .30) - n * .13, c + (0, 0, .43) - n * .06, e + (0, .05, -.02)]; tube(m, P, .017, 'rope', 6); torus(m, e, (0, 1, 0), .045, .012, 'steel', 10, 6)
# ---------- inside, seen through the windows only
def inside(m):
    if LOD[0] == 2: return
    W = [win(q, X.UB, X.UT) for q in X.WIN_U] + [win(X.SLIDEWIN[:2], *X.SLIDEWIN[2:])]; Lo = [win(q, X.LB, X.LT) for q in X.WIN_L]; gb = lambda q: q.buffer(-.012); uvw = lambda s, h: at('wall', (s / 3.6) % 1, .5 + 0 * s)
    for k in (1, -1):
        g = lambda s, h, k=k: (lambda p: p - OUT[k](p) * .09)(wall(k)(s, h)); inn = lambda p, k=k: -OUT[k](p); plate(m, box(-11.10, 2.95, 5.70, 4.70), [gb(w) for w in W], g, 'yellow', inn, 1.2, 1); aw = soft(AFTWIN); plate(m, Polygon([(-14.42, 1.50), (-13.20, 1.50), (-13.20, CEIL), (-13.88, CEIL), (-14.42, 1.68)]), [gb(aw)], g, 'yellow', inn, 1.2, 1)
        for a, b in ((-13.20, X.DOORS['aft'][0] - .02), (X.DOORS['aft'][1] + .02, X.DOORS['front'][0] - .02), (X.DOORS['front'][1] + .02, 9.75)): plate(m, box(a, FLOOR, b, CEIL), [gb(w) for w in Lo], g, 'yellow', inn, 1.2, 1)
    flat = lambda s0, s1, z, d, fld, w=None: m.add(np.array([(-float(side(s0)) + .09, s0, z), (float(side(s0)) - .09, s0, z), (float(side(s1)) - .09, s1, z), (-float(side(s1)) + .09, s1, z)]), [(0, 1, 2), (0, 2, 3)], at(fld, np.array([0, 0, 1, 1.]), np.array([0, 1, 1, 0.])), want=(0, 0, d))
    for a, b in zip(np.linspace(-11.10, 5.7, 6), np.linspace(-11.10, 5.7, 6)[1:]): flat(a, b, 2.95, 1, 'floor'); flat(a, b, 4.70, -1, 'ceiling')
    flat(-14.45, -13.9, FLOOR, 1, 'floor'); [bx(m, *sorted((k * 2.98, k * 3.40)), -14.43, -13.42, FLOOR, 1.52, 'yellow', skip='ab' + 'lr'[k > 0]) for k in (1, -1)]
    for a, b in ((-13.9, -11.5), (-11.5, -8.43), (-4.98, -.5), (-.5, 3.61), (7.14, 9.75)): flat(a, b, FLOOR, 1, 'floor'); flat(a, b, CEIL, -1, 'ceiling')
    for s, d, z0, z1 in ((-11.10, 1, 2.95, 4.70), (5.70, -1, 2.95, 4.70), (-8.43, -1, FLOOR, CEIL), (-4.98, 1, FLOOR, CEIL), (3.61, -1, FLOOR, CEIL), (7.14, 1, FLOOR, CEIL), (9.78, -1, FLOOR, CEIL)): b = float(side(s)) - .09; m.add(np.array([(-b, s, z0), (b, s, z0), (b, s, z1), (-b, s, z1)]), [(0, 1, 2), (0, 2, 3)], at('wall', np.array([0, 1, 1, 0.]), np.array([0, 0, 1, 1.])), want=(0, d, 0))
    def seat(x, s, z):
        w = .21; V = np.array([(-w, 0, .40), (w, 0, .40), (w, -.09, .80), (.75 * w, -.115, .97), (-.75 * w, -.115, .97), (-w, -.09, .80)]) + (x, s, z); u = (V[:, 0] - x) / (2 * w) + .5; v = (V[:, 2] - z - .40) / .57; uv = at('seat', u, v); F = [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)]; m.add(V, F, uv, want=(0, -1, 0)); m.add(V + (0, .045, 0), F, 'seatorange', want=(0, 1, 0)); E = V + (0, .045, 0); m.add(np.r_[V, E], [t for i, j in ((1, 2), (2, 3), (3, 4), (4, 5), (5, 0)) for t in ((i, j, 6 + j), (i, 6 + j, 6 + i))], 'grey', want=lambda p: (p - (x, s, z + .6)) * (1, 0, 1)); bx(m, x - w, x + w, s + .03, s + .42, z + .36, z + .42, 'seatorange', skip='b')
        if LOD[0] == 0: bx(m, x - .16, x + .16, s + .17, s + .22, z, z + .415, 'grey', skip='bt')
        else: L_ = np.array([(x - .16, s + .2, z), (x + .16, s + .2, z), (x + .16, s + .2, z + .415), (x - .16, s + .2, z + .415)]); [m.add(L_, [(0, 1, 2), (0, 2, 3)], 'grey', want=(0, d, 0)) for d in (1, -1)]
    r = np.random.default_rng(4); xs = (-2.95, -2.48, -1.75, -1.28, 1.28, 1.75, 2.48, 2.95) if LOD[0] else (-2.95, -2.48, -1.75, -1.28, -.23, .23, 1.28, 1.75, 2.48, 2.95)
    for z, rows in ((2.95, np.arange(-10.45, 5.0, .86)), (FLOOR, np.r_[np.arange(-13.0, -8.9, .86), np.arange(-4.5, 3.1, .86), np.arange(7.5, 9.2, .86)])):
        for s in rows:
            for x in xs[::Q(1, 2, 1)] if LOD[0] else xs:
                if abs(x) < float(side(s)) - .34: seat(x, s, z)
    for z, S in ((4.70, np.arange(-10, 5, 2.6)), (CEIL, (-12.5, -10., -3.2, -.6, 1.9, 8.4))):
        for s in S: bx(m, -.62, .62, s - .06, s + .06, z - .06, z - .005, 'lampwhite', 'lamp_inside', skip='t')
    for s in (-9.5, -6, -2.5, 1, 4): [tube(m, [(x, s, 2.95), (x, s, 4.7)], .028, 'brown', 6, False) for x in (-1.02, 1.02)]
# ---------- separate things
def decal(m, f, nrm, a, b, c, d, rect, size, mat, off=.006, flip=False, nu=6):
    """Picture rect (x, y, w, h of size) on the wall f, u from a to b, v from c to d"""
    off += Q(0, .006, .05); u = np.linspace(0, 1, Q(nu, max(2, nu - 1), nu)); x, y, w, h = rect; G = np.array([(lambda p: p + nrm(p) * off)(np.asarray(f(a + (b - a) * u, np.full(len(u), v)))) for v in (c, d)]); t = 1 - u if flip else u; uv = np.array([np.c_[(x + t * w) / size[0], np.full(len(u), 1 - (y + (h if i == 0 else 0)) / size[1])] for i in range(2)]); m.grid(G, uv, mat, want=nrm)
def bowf(k):
    s1 = np.linspace(9.9, 14.6, 200); hi = np.c_[N_TOP(s1), s1]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(hi, axis=0).T))]
    def f(a, v): s = np.interp(a, L, s1); t = v; u = (s - 9.9) / 4.7; lo = np.c_[N_RAIL(9.9 + u * 4.22), 9.9 + u * 4.22, H_RAIL(9.9 + u * 4.22) - .03]; up = np.c_[N_TOP(s), s, H_TOP(s)]; return (lo * (1 - t)[:, None] + up * t[:, None]) * (k, 1, 1)
    def n(p): e = 1e-3; b = np.interp(p[:, 1], s1, hi[:, 0]); d = (np.interp(p[:, 1] + e, s1, hi[:, 0]) - np.interp(p[:, 1] - e, s1, hi[:, 0])) / 2 / e; q = np.c_[np.full(len(p), k), -d, 0 * b]; return q / np.linalg.norm(q, axis=1)[:, None]
    return f, n
def names():
    m = Mesh(); T, S = X.TEXT, (1024, 512)
    for k in (1, -1): f, n = bowf(k); decal(m, f, n, 2.05, 3.95, .56, .80, T['name'], S, 'ferry_text', .012, k < 0); decal(m, f, n, 2.45, 3.60, .30, .48, T['number'], S, 'ferry_text', .012, k < 0); decal(m, lambda s, h: np.c_[np.full(len(s), k * 1.12), s, h], lambda p: np.tile([k * 1., 0, 0], (len(p), 1)), -10.96, -9.34, 5.08, 5.33, T['board'], S, 'ferry_text', .004, k < 0, 2)
    g = lambda x, h: np.c_[x, np.full(len(x), -14.52), h]; b = lambda p: np.tile([0, -1., 0], (len(p), 1)); decal(m, g, b, -1.15, .75, 1.27, 1.52, T['name'], S, 'ferry_text', .006, False, 2); decal(m, g, b, -.60, .20, 1.05, 1.22, T['port'], S, 'ferry_text', .006, False, 2); return m
def brand():
    m = Mesh(); T, S = X.BRAND, (512, 256)
    for k in (1, -1): f = wall(k); decal(m, f, OUT[k], 7.05, 8.85, 2.98, 3.62, T['mark'], S, 'ferry_brand', .006, k < 0); decal(m, f, OUT[k], 7.15, 8.75, 2.80, 2.93, T['line'], S, 'ferry_brand', .006, k < 0); g = lambda s, h: np.c_[k * (.55 - .058 * (h - 4.74)), s, h]; decal(m, g, lambda p: np.tile([k * 1., 0, .05], (len(p), 1)), -9.66, -8.56, 5.18, 5.64, T['mark'], S, 'ferry_brand', .008, k < 0, 2)
    return m
def radar(): m = Mesh(); bx(m, -.74, .74, -.055, .055, .0, .10, 'white'); lathe(m, [(.05, -.03), (.05, .0)], (0, 0, 0), (0, 0, 1), 'white', 10); return m
def flag():
    m = Mesh(); n = Q(12, 6, 2); u = np.linspace(0, 1, n)
    for a, b, c in ((0, .4, 'flaggreen'), (.4, 1, 'flagred')):
        t = a + (b - a) * u; G = np.array([np.c_[.055 * np.sin(7 * t + v) * t ** .7 + .10 * t, -t * .78 - .02, -.16 * t - v * .56] for v in np.linspace(0, 1, Q(5, 3, 2))]); [m.grid(G + (d * .0015, 0, 0), c, want=(d, 0, 0)) for d in (1, -1)]
    q = np.array([(.085 + d_ * .02, -.33 + .11 * math.cos(w), -.33 + .11 * math.sin(w)) for d_ in (1,) for w in np.linspace(0, math.tau, 10)[:-1]]); g = lambda y, z: .055 * np.sin(7 * y / .78 + z / .56) * (y / .78) ** .7 + .10 * y / .78
    for d in (1, -1): V = q.copy(); V[:, 0] = g(-V[:, 1], -(V[:, 2] + .16 * -V[:, 1] / .78)) + d * .006; m.add(V, [(0, i, i + 1) for i in range(1, 8)], 'flagyellow', want=(d, 0, 0))
    return m
# ---------- build
def build(lod):
    """-> list of objects: name, place, turn about the upright axis, mesh, user data"""
    LOD[0] = lod; m = Mesh(); hull(m); rails(m); bulwark(m); walls(m); vestibules(m); roofs(m); front(m); foredeck(m); bridge_rails(m); wheelhouse(m); masts(m); funnel(m); gear(m); inside(m); O = []
    parts = []
    for k, sd in ((1, 'right'), (-1, 'left')):
        for nme in ('front', 'aft'):
            q, p, sl = ramp(k, nme); parts.append((f'door_{sd}_{nme}_{lod}', p, -math.atan(sl), q, dict(open_degrees=-k * 82., axis='z', width=1.53)))
    parts += [(f'radar_{lod}', (0, 7.02, 8.60), .5, radar(), {}), (f'flag_{lod}', (0, -14.93, 5.20), 0., flag(), {})]
    if lod == 2:      # nothing moves far away: all in one
        for _, p, a, q, _ in parts: v, f, mt, n, uv = q.out(); c, s = math.cos(a), math.sin(a); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); keep(m, v @ R.T + p, f, uv, 'skin', n @ R.T)
        m.m = ['skin' if a.startswith('lamp') or a == 'ferry_glass' else a for a in m.m]; parts = []
    return [(f'body_{lod}', (0, 0, 0), 0., m, {})] + parts + [(f'name_{lod}', (0, 0, 0), 0., names(), {}), (f'brand_ttsl_{lod}', (0, 0, 0), 0., brand(), {})]
def world(o): _, p, a, m, _ = o; v, f, mt, n, uv = m.out(); c, s = math.cos(a), math.sin(a); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); return v @ R.T + p, f, mt, n @ R.T, uv
def shade(O, lod):
    """Share of the sky each corner sees (glass lets it through), rays 6 m long: baked into the corner colours, because the page knows no shade indoors and under ledges"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    V, F, k = [], [], 0
    for o in O:
        if o[0].split('_')[0] not in ('body', 'door'): continue
        v, f, mt, n, uv = world(o); on = mt != 'ferry_glass'; V.append(v)
        if hasattr(o[3], 'small'): on[o[3].small()] = False      # small things on the front wall would smear over its big faces
        F.append(f[on] + k); k += len(v)
    R = RayMeshIntersector(trimesh.Trimesh(np.concatenate(V), np.concatenate(F), process=False)); r = np.random.default_rng(2); K = (40, 32, 24)[lod]; res = []
    d = r.normal(size=(K, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    for o in O:
        v, f, mt, n, uv = world(o); c = np.zeros((len(v), 3)); c[f[:, 0]] += 0; mid = np.zeros((len(v), 3)); cnt = np.zeros(len(v)); [np.add.at(mid, f[:, j], v[f].mean(1)) for j in range(3)]; [np.add.at(cnt, f[:, j], 1) for j in range(3)]; d_ = mid / np.maximum(cnt, 1)[:, None] - v; l_ = np.linalg.norm(d_, axis=1, keepdims=True); q = v + d_ * np.minimum(.06 / np.maximum(l_, 1e-9), .3) + n * .05; a = np.zeros(len(v))
        for e in d: w = n + e * .97; w /= np.linalg.norm(w, axis=1)[:, None]; t, ry, pt = [], [], []; hit = R.intersects_first(q, w) >= 0; sky = np.clip(.35 + w[:, 2] * 1.2, .42, 1.); a += np.where(hit, 0, sky) / K
        res.append(np.clip(a / .72, 0, 1))
    return res
def glb(L, path):
    """L: {level: (objects, shades)} -> file"""
    import alcantara_glb as A
    g = A.Glb(); J = g.J; J['nodes'], J['scenes'][0]['nodes'] = [], []; mats = {}
    def pic(n): return g.picture(n)
    def mat(n):
        if n in mats: return mats[n]
        S = dict(skin=lambda: dict(name='ferry_skin', pbrMetallicRoughness=dict(baseColorTexture=dict(index=pic('ferry_c')), metallicRoughnessTexture=dict(index=pic('ferry_orm'))), normalTexture=dict(index=pic('ferry_n'), scale=X.SLOPE)), ferry_glass=lambda: dict(name='ferry_glass', alphaMode='BLEND', pbrMetallicRoughness=dict(baseColorFactor=[.012, .015, .015, .55], roughnessFactor=.05, metallicFactor=0.)),
                 ferry_text=lambda: dict(name='ferry_text', alphaMode='MASK', alphaCutoff=.42, pbrMetallicRoughness=dict(baseColorTexture=dict(index=pic('ferry_text_c')), roughnessFactor=.5, metallicFactor=0.)), ferry_brand=lambda: dict(name='ferry_brand', alphaMode='MASK', alphaCutoff=.42, pbrMetallicRoughness=dict(baseColorTexture=dict(index=pic('ferry_brand_c')), roughnessFactor=.45, metallicFactor=0.)))
        lamp = dict(lamp_starboard=(.006, .10, .05), lamp_port=(.20, .008, .008), lamp_mast=(.35, .33, .28), lamp_search=(.20, .21, .22), lamp_inside=(.70, .70, .66)); d = S[n]() if n in S else dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*lamp[n], 1], roughnessFactor=.25, metallicFactor=0.), emissiveFactor=dict(lamp_inside=[1, .93, .80], lamp_starboard=[.05, 1, .35], lamp_port=[1, .04, .03]).get(n, [1, .95, .85]), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=0)), extras=dict(lit_strength=dict(lamp_inside=1.2, lamp_search=8, lamp_mast=5).get(n, 4))); n in lamp and 'KHR_materials_emissive_strength' not in J['extensionsUsed'] and J['extensionsUsed'].append('KHR_materials_emissive_strength'); J['materials'].append(d); mats[n] = len(J['materials']) - 1; return mats[n]
    node = lambda **k: (J['nodes'].append(k), len(J['nodes']) - 1)[1]; tab = {}
    for lod, (O, sh) in L.items():
        kids, tri, draws = [], 0, 0
        for (name, p, a, m, ex), s in zip(O, sh):
            v, f, mt, n, uv = m.out(); pr = []
            for t in sorted(set(mt)):
                F = f[mt == t]; i, inv = np.unique(F, return_inverse=True); q = np.c_[np.round(A.turn(v[i]), 4), np.round(A.turn(n[i]) * 127), np.round(uv[i], 6), np.round(s[i] * 255)]; U, j = np.unique(q, axis=0, return_inverse=True); ix = j.ravel()[inv].reshape(-1, 3); ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 0] != ix[:, 2])]; col = U[:, 8:9]; big = len(U) > 65535
                at_ = dict(POSITION=g.acc(U[:, :3].astype('f4'), 'VEC3', 5126, min=U[:, :3].astype('f4').min(0).tolist(), max=U[:, :3].astype('f4').max(0).tolist()), NORMAL=g.acc(np.c_[U[:, 3:6], np.zeros(len(U))].astype('i1'), 'VEC3', 5120, 4, normalized=True))
                if t in ('skin', 'ferry_text', 'ferry_brand'): at_['TEXCOORD_0'] = g.acc(np.c_[U[:, 6], 1 - U[:, 7]].astype('f4'), 'VEC2', 5126)
                if t in ('skin',): at_['COLOR_0'] = g.acc(np.c_[np.repeat(col, 3, 1), np.full(len(U), 255)].astype('u1'), 'VEC4', 5121, normalized=True)
                pr.append(dict(attributes=at_, indices=g.acc(ix.reshape(-1).astype('u4' if big else 'u2'), 'SCALAR', 5125 if big else 5123), material=mat(t))); tri += len(ix); draws += 1
            J['meshes'].append(dict(name=name, primitives=pr)); nd = dict(name=name, mesh=len(J['meshes']) - 1)
            if any(p): nd['translation'] = [p[0], p[2], -p[1]]
            if a: nd['rotation'] = [0, math.sin(a / 2), 0, math.cos(a / 2)]
            if ex: nd['extras'] = ex
            kids.append(node(**nd))
        t = math.atan(X.TRIM); tr = node(name=f'trim_{lod}', children=kids, rotation=[math.sin(t / 2), 0, 0, math.cos(t / 2)]); J['scenes'][0]['nodes'].append(node(name=f'ferry_LOD{lod}', children=[tr])); tab[lod] = (tri, draws)
    g.drawn = sum(t for t, _ in tab.values()); path.parent.mkdir(exist_ok=True); g.save(path); print('level: triangles, draw calls', tab); return tab
if __name__ == '__main__':
    import importlib.util; sp = importlib.util.spec_from_file_location('alcantara_glb', HERE.parent / 'alcantara/glb.py'); A = importlib.util.module_from_spec(sp); sys.modules['alcantara_glb'] = A; sp.loader.exec_module(A); A.TEX = HERE / 'tex'; WORK.mkdir(parents=True, exist_ok=True); L = {}
    for lod in [int(a) for a in sys.argv[1:] if a.isdigit()] or [0, 1, 2]:
        O = build(lod); sh = shade(O, lod); sh = [.12 + .88 * np.clip(s, 0, 1) ** .6 if o[0][:4] in ('body', 'door') else np.ones(len(s)) for o, s in zip(O, sh)]; L[lod] = (O, sh); W = {o[0]: (*world(o), s) for o, s in zip(O, sh)}; pickle.dump(W, open(WORK / f'dry{lod}.pkl', 'wb')); assert all(np.isfinite(w[0]).all() and np.isfinite(w[3]).all() for w in W.values()); print('level', lod, {n: len(w[1]) for n, w in W.items()}, flush=True)
    if len(L) == 3: glb(L, HERE / 'out/ferry.glb')
