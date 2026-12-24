# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Inside of the 12 m bus as inside.glb, plain numpy, no Blender. Frame of out/bus12.glb: x right, y over the road, z = s - 6.03 (s: metres back from the nose, used in here).
    python3 tools/slot.py uv run --with numpy --with shapely --with mapbox-earcut --with trimesh --with embreex python parts/vehicles/inside/bus12/build.py [--fast]
Pictures: tex_in.py. Shapes come from bus.py's own tools (box, tube, sheet, leaf ...), which read this atlas through B.X. --fast: 48 rays instead of 384. bus18/build.py uses the pieces from here."""
import sys, pathlib; HERE = pathlib.Path(__file__).resolve().parent; VEH = HERE.parents[1]; sys.path[:0] = [str(VEH.parents[1] / 'tools'), str(VEH), str(HERE)]; import guard
import importlib.util, json, subprocess, numpy as np, shapely
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
import bus as B, tex_in as X
BUS = B.X.BUS; B.X = X      # bus.py now paints with our atlas
V, Mesh, box, tube, grid, sheet, rrect, tile = B.V, B.Mesh, B.box, B.tube, B.grid, B.sheet, B.rrect, B.tile
UP, DOWN = lambda P: V(0, 1, 0), lambda P: V(0, -1, 0)

# ---------------------------------------------------------------- tools
def dice(m, L):
    """Splits every edge longer than L in the middle, again and again: the baked light needs corners. An edge is cut the same way from both its sides, so no gaps"""
    o = Mesh()
    for T, N, U, M in zip(m.T, m.N, m.U, m.M):
        for _ in range(9):
            e = np.linalg.norm(T - np.roll(T, -1, 1), axis=2) > L      # edges 01, 12, 20
            if not e.any(): break
            R = [[a[~e.any(1)] for a in (T, N, U, M)]]; k = e.sum(1)
            for r in range(3):
                sh = lambda a: np.roll(a, -r, 1); E = np.roll(e, -r, 1); mid = lambda a, i, j: (a[:, i] + a[:, j]) / 2
                for w, F in ((np.flatnonzero((k == 1) & E[:, 0]), ((0, 3, 2), (3, 1, 2))), (np.flatnonzero((k == 2) & E[:, 0] & E[:, 1]), ((0, 3, 2), (3, 4, 2), (3, 1, 4))), (np.flatnonzero(k == 3) if r == 0 else [], ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)))):
                    if not len(w): continue
                    q = []
                    for a in (T, N, U): a = sh(a)[w]; q.append(np.stack([a[:, 0], a[:, 1], a[:, 2], mid(a, 0, 1), mid(a, 1, 2), mid(a, 2, 0)], 1))
                    R += [[a[:, list(f)] for a in q] + [M[w]] for f in F]
            T, N, U, M = (np.concatenate(a) for a in zip(*R))
        N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); o.T.append(T); o.N.append(N); o.U.append(U); o.M.append(M)
    return o
COARSE = 2.
def put(m, q, L=.16, f=None, mirror=False): m.join(dice(q, L * COARSE), f, mirror)
def lay(m, g, f, name, out, step=.6, mat='parts'):
    """Large flat piece in tiles of the picture"""
    if g.is_empty: return
    x0, y0, x1, y1 = g.bounds; sheet(m, g, f, None, mat, us=np.arange(x0 + step, x1, step), vs=np.arange(y0 + step, y1, step), out=out, name=name)
side_at = lambda x: (lambda q: np.stack([0 * q[..., 0] + x, q[..., 1], q[..., 0]], -1))
cross_at = lambda s: (lambda q: np.stack([q[..., 0], q[..., 1], 0 * q[..., 0] + s], -1))
floor_at = lambda y: (lambda q: np.stack([q[..., 0], 0 * q[..., 0] + y, q[..., 1]], -1))
def ring(p): r = np.array(p.exterior.coords)[:-1]; return r if p.exterior.is_ccw else r[::-1]
def bridge(m, a, fa, b, fb, name, look, mat='parts'):
    """Band between two outlines with the same number of corners on two surfaces; look: a point it faces"""
    P = np.stack([np.vstack([fa(a), fa(a[:1])]), np.vstack([fb(b), fb(b[:1])])]); t = np.gradient(P[0], axis=0); w = P[1] - P[0]; n = np.cross(t, w); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n *= np.sign((n * (V(*look) - P[0])).sum(1).mean()); grid(m, P, np.stack([n, n]), name, mat=mat)
def strip(m, prof, s0, s1, name, side=1, look=None, long=False):
    """Profile (x, y) pulled along the bus from s0 to s1; faces the point look (x, y)"""
    p = np.array(prof, float); p[:, 0] *= side; d = np.gradient(p, axis=0); n = np.stack([d[:, 1], -d[:, 0]], -1); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.sign((n * (V(*look) * (side, 1) - p)).sum()); P = np.array([[(x, y, s) for x, y in p] for s in (s0, s1)]); uv = None
    if long: x, y, w, h = X.PARTS[name]; v = np.linspace(0, 1, len(p)); S_ = np.arange(s0, s1, .4); S_ = np.r_[S_, s1]; P = np.array([[(a, b, s) for a, b in p] for s in S_]); uv = np.stack(np.broadcast_arrays((x + 4 + (np.arange(len(S_)) % 2)[:, None] * (w - 8.)) / X.PW, (y + 3 + v[None] * (h - 6)) / X.PH), -1)
    grid(m, P, np.broadcast_to(np.c_[n, 0 * n[:, :1]], P.shape), name, uv=uv)
def spline(p, n):
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; o = []
    for u in np.linspace(0, l[-1], n): i = min(np.searchsorted(l, u, 'right') - 1, len(p) - 2); t = (u - l[i]) / (l[i + 1] - l[i]); a, b, c, d = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def pad(m, g, f, prof, front, side_, back=None):
    """Cushion or box with rounded edges: outline g on the plane f(x) -> (points -> places), prof: rows (how far in, how far off), from the back edge to the face"""
    R_ = [ring(g if i == 0 else g.buffer(-i, join_style=2)) for i, _ in prof]; n = len(R_[0]); assert all(len(r) == n for r in R_), [len(r) for r in R_]; P = np.array([np.vstack([f(o)(r), f(o)(r[:1])]) for r, (_, o) in zip(R_, prof)]); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N *= np.sign((N * (P - P.mean((0, 1)))).sum()); N[:, -1] = N[:, 0] = (N[:, -1] + N[:, 0]) / 2; N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); grid(m, P, N, side_)
    up = f(1.)(np.zeros((1, 2)))[0] - f(0.)(np.zeros((1, 2)))[0]; sheet(m, Polygon(R_[-1]), f(prof[-1][1]), None, 'parts', out=lambda P: up, name=front); back and sheet(m, Polygon(R_[0]), f(prof[0][1]), None, 'parts', out=lambda P: -up, name=back)
def tubes(q, k=0., span=2.4, y0=0., mid=None):
    """Pictures of steel tubes by place: mid (x, s) an upright one, height over y0 counts (dull where hands hold it); None: a rail that is held everywhere"""
    x, y, w, h = X.PARTS['steel']
    for i, T in enumerate(q.T):
        if mid: a = np.abs(np.arctan2(T[..., 0] - mid[0], T[..., 2] - mid[1])) / np.pi; v = np.clip((T[..., 1] - y0) / span, 0, 1)
        else: a = B.fold(T[..., 0] * 7 + T[..., 1] * 9, 1.); v = .42 + .24 * B.fold(T[..., 2] * .9 + k, 1.)
        q.U[i] = np.stack([(x + 4 + a * (w - 8)) / X.PW, (y + h - 4 - v * (h - 8)) / X.PH], -1)
    return q
def by_place(m, g, f, name, px, y0, out, u=0, v=1, foot=None, step=.6):
    """Large flat piece whose picture runs on without a seam (mirrored at its ends): u, v the axes of g; foot(u): height that is the lower edge of the picture"""
    x, y, w, h = X.PARTS[name]; W_, H_ = (w - 6) / px, (h - 6) / px; x0, a0, x1, a1 = g.bounds; cu = [k * W_ for k in range(int(x0 // W_), int(x1 // W_) + 2)]; cv = [y0 + k * H_ for k in range(-40, 40)] if foot is None else []
    q = Mesh(); fu = lambda t: np.stack([(x + 3 + B.fold(t[..., 0], W_) * px) / X.PW, (y + h - 3 - (B.fold(t[..., 1] - y0, H_) if foot is None else np.clip(t[..., 1] - foot, 0, H_)) * px) / X.PH], -1); sheet(q, g, f, fu, 'parts', us=cu, vs=cv, out=out); m.join(q)
def quad(m, a, b, c, d, name, to, mat='parts', uv=None):
    """bus.py's quad turns the corners of a face that looks the wrong way but not its picture: turn both"""
    a, b, c, d = V(*a), V(*b), V(*c), V(*d)
    if uv is not None and np.cross(b - a, c - a) @ V(*to) < 0: a, b, c, d, uv = d, c, b, a, uv[::-1]
    B.quad(m, a, b, c, d, name, to, mat, uv)
def label(m, name, f, u0, v0, u1, v1, out, turn=False):
    """Printed thing: from the lower left to the upper right corner as the reader sees it, f(u, v) -> place"""
    P = lambda a, b: [f(np.array(q, float)) for q in ((a, v0), (b, v0), (b, v1), (a, v1))]; c = P(u0, u1)
    if np.cross(c[1] - c[0], c[2] - c[0]) @ V(*out) < 0: c = P(u1, u0)      # left and right mixed up: it would read as in a mirror
    quad(m, *c, name, out, uv=X_pic(name, [(0, 0), (1, 0), (1, 1), (0, 1)]))
def X_pic(name, st): return B.picture(name, np.array(st, float))
def film(name, T, a, b, px=480.):
    """Place in the glass picture of see-through triangles: a, b the two directions of the pane"""
    x, y, w, h = X.GLASS[name]; q = np.stack([T @ V(*a), -(T @ V(*b))], -1) * px; lo = q.min((0, 1)); e = np.maximum(q.max((0, 1)) - lo, 1e-6); k = np.minimum(1, (V(w, h) - 6) / e) if name == 'film' else (V(w, h) - 6) / e; q = (q - lo) * k + 3 + B.rng.uniform(0, 1, 2) * np.maximum(V(w, h) - 6 - e * k, 0); return (q + (x, y)) / (X.GW, X.GH)
def pane(m, g, f, a, b, out, name='film', both=False):
    """Glass: g on the surface f, seen from the side out looks to; both: from both sides"""
    for o in (out, -V(*out)) if both else (out,):
        q = Mesh(); sheet(q, g, f, lambda t: t, 'glass_inside', out=lambda P, o=o: V(*o)); T = np.concatenate(q.T); m.add(T, film(name, T, a, b), 'glass_inside', np.concatenate(q.N))

# ---------------------------------------------------------------- pieces
def seat(m, x, y, s, look=1, cloth='cloth0', handle='handle', arm=0, wide=.44, leg=True, head=False, flip=False):
    """Moulded shell with cloth and a loop to hold on to. x middle, y floor under the feet, s the rear of the back rest; look 1 to the front, -1 to the back"""
    q = Mesh(); n = 15; p = spline([(-.445, .375), (-.450, .405), (-.425, .438), (-.36, .452), (-.22, .440), (-.09, .430), (-.045, .448), (-.020, .50), (.0, .60), (.020, .74), (.052, .90), (.060, .945)], n); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([-d[:, 1], d[:, 0]], -1)      # nn: towards who sits there
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = l / l[-1]; h = wide / 2 - .012; w = h * (1 - .10 * np.clip((.10 - t) / .10, 0, 1) ** 2 - .16 * np.clip((t - .72) / .28, 0, 1) ** 2); end = np.minimum(1, np.minimum(t, 1 - t) / .05 + .12)
    u = np.linspace(-1, 1, 9); cup = lambda u: .016 * np.abs(u) ** 2.6 + .003 * np.cos(u * np.pi) * 0
    at = lambda i, a, o: V(a, p[i, 1] + nn[i, 1] * o, p[i, 0] + nn[i, 0] * o)      # a across, o off the middle face
    G = np.array([[at(i, a * w[i], cup(a) * end[i]) for a in u] for i in range(n)]); x0, y0, W_, H_ = X.PARTS[cloth]; uv = np.stack(np.broadcast_arrays((x0 + W_ / 2 + (1 if not flip else -1) * u[None] * w[:, None] * 940) / X.PW, (y0 + H_ - 3 - t[:, None] * (H_ - 6)) / X.PH), -1)
    def norm(G, ref): N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); return N * np.sign((N * ref).sum())
    grid(q, G, norm(G, V(0, 1, -1)), uv=uv)
    for sg in (-1, 1): e = [(0, cup(1)), (.004, cup(1) - .003), (.013, cup(1) - .001), (.016, .004), (.013, -.020), (0., -.032)]; E = np.array([[at(i, sg * (w[i] + a), o * end[i]) for a, o in e] for i in range(n)]); grid(q, E, norm(E, V(sg, 0, 0)), 'shell')
    K = np.array([[at(i, a * w[i], -.032 * end[i] - .006 * (1 - a * a) * end[i]) for a in (-1, -.5, 0, .5, 1)] for i in range(n)]); grid(q, K, norm(K, V(0, -1, 1)), 'shell')
    for i in (0, n - 1): A = np.array([G[i][::2], K[i]]); grid(q, A, np.broadcast_to(V(0, -d[0, 1], -d[0, 0]) if i == 0 else V(0, d[-1, 1], d[-1, 0]), A.shape), 'shell')
    # hold: a band across the top of the back and an arch over it
    top, dr = p[-1], d[-1]; c = lambda a, up, o: V(a, top[1] + dr[1] * up + nn[-1, 1] * o, top[0] + dr[0] * up + nn[-1, 0] * o); W2 = w[-1] + .016
    if handle:
        A = np.array([[c(a, -.052 - .012 * (1 - (a / W2) ** 2), .012 + .010), c(a, -.046, .024), c(a, .008, .021), c(a, .016, .006), c(a, .010, -.022), c(a, -.05, -.030), c(a, -.062, -.026)] for a in W2 * np.array([-1, -.97, -.86, -.5, 0, .5, .86, .97, 1])]); mid_ = A.mean(1, keepdims=True); A = mid_ + (A - mid_) * np.array([.30, .72, 1, 1, 1, 1, 1, .72, .30])[:, None, None]; N = np.gradient(A, axis=1); N = np.cross(N, V(1, 0, 0)); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N * (A - A.mean((0, 1)))).sum()); grid(q, A, N, handle)
        for sg in (-1, 1): r = A[0 if sg < 0 else -1]; T = np.array([[r.mean(0), r[i], r[i + 1]] for i in range(6)]); T = T if np.cross(T[2, 1] - T[2, 0], T[2, 2] - T[2, 0])[0] * sg > 0 else T[:, ::-1]; q.add(T, tile(handle, T), 'parts')
        a = np.linspace(0, np.pi, 17); tube(q, [tuple(c(-(W2 - .014) * np.sign(np.cos(b)) * abs(np.cos(b)) ** .75, -.01 + .105 * np.sin(b) ** .8, -.004)) for b in a], .0145, handle, 8, cap=False)
    if head: A = q; box(A, (-.13, .13), (1.02, 1.24), (.050, .125), 'dark', .03); [tube(A, [(k, .92, .075), (k, 1.05, .085)], .008, 'steel', 6) for k in (-.06, .06)]
    if arm: tube(q, [(arm * (w[9] + .028), .66, -.01), (arm * (w[9] + .030), .67, -.10), (arm * (w[9] + .030), .655, -.27), (arm * (w[9] + .028), .645, -.31)], .019, handle, 8, bend=.05); box(q, sorted((arm * (w[9] + .008), arm * (w[9] + .036))), (.63, .70), (-.045, .015), handle, .012)
    if leg: box(q, (-.16, .16), (.355, .405), (-.31, -.25), 'clamp', .008); box(q, (-.16, .16), (.355, .400), (-.13, -.08), 'clamp', .008)
    m.join(q, (lambda P, n=False: P * (1, 1, 1) if n else P + V(x, y, s)) if look == 1 else (lambda P, n=False: P * (-1, 1, -1) if n else P * (-1, 1, -1) + V(x, y, s)))
def legs(m, x, y, s, look, w=.05, h=.37):
    """Pedestal under the seats: a plate with a foot"""
    a = s - look * .20; box(m, (x - w / 2, x + w / 2), (y, y + h), (a - .075, a + .075), 'shell', .012, skip='y-'); box(m, (x - .06, x + .06), (y, y + .012), (a - .10, a + .10), 'alu', .004, skip='y-')
def pair(m, x, y, s, look=1, cloth=('cloth0', 'cloth1'), handle='handle', leg=True, arm=False, post=0.):
    """Two seats beside each other, x: middle of the window seat (its sign tells the side)"""
    sg = np.sign(x); i = x - sg * .455; seat(m, x, y, s, look, cloth[0], handle); seat(m, i, y, s, look, cloth[1], handle, arm=-sg * look if arm else 0, flip=True)
    if leg: q = Mesh(); a = s - look * .28; tube(q, [(sg * 1.19, y + .36, a), (i - sg * .16, y + .36, a)], .022, 'steel', 8); legs(q, i, y, s, look); put(m, q, .3)
    if post: pole(m, i - sg * .235, s + look * .055, y, post)
def clamp(m, p, a='y', r=.028):
    h = V(.026, .026, .026); h[dict(x=0, y=1, s=2)[a]] = .038; box(m, *[(p[i] - h[i], p[i] + h[i]) for i in range(3)], 'clamp', .010)
def pole(m, x, s, y0, y1, stop=None, r=.0175):
    """Upright tube; stop: (height, direction in degrees, 0 looks to the back) of a button box"""
    q = Mesh(); tube(q, [(x, y0, s), (x, y1, s)], r, 'steel', 12, cap=False); put(m, tubes(q, y0=YF if y0 < 1 else y0 - 1.1, mid=(x, s)), .5); [box(m, (x - .032, x + .032), (y - .008, y + .008), (s - .032, s + .032), 'clamp', .006) for y in (y0 + .006, y1 - .006)]
    if stop: button(m, x, stop[0], s, stop[1])
def button(m, x, y, s, turn=0.):
    q = Mesh(); pad(q, rrect(-.037, -.075, .037, .075, .020, 3), lambda o: cross_at(o), [(.010, -.032), (.002, -.027), (0, -.018), (0, .020), (.003, .029), (.010, .034)], 'yellow', 'yellow', 'yellow'); label(q, 'stopb', lambda t: V(t[0], t[1], .0348), -.0265, -.060, .0265, .060, (0, 0, 1)); m.join(q, B.move((x, y, s), turn))
def loop(m, x, y, s, r):
    """Strap with a three-cornered hold; r: how it hangs askew"""
    q = Mesh(); box(q, (-.017, .017), (-.030, .026), (-.022, .022), 'plastic', .008); box(q, (-.013, .013), (-.115, -.03), (-.004, .004), 'plastic'); tube(q, [(0, -.112, 0), (0, -.135, -.024), (0, -.222, -.066), (0, -.238, -.048), (0, -.238, .048), (0, -.222, .066), (0, -.135, .024), (0, -.112, 0)], .0095, 'plastic', 6, cap=False); a, b = np.radians(r[0]), np.radians(r[1])
    R1, R2 = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]), np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); M_ = R1 @ R2; m.join(q, lambda P, n=False: P @ M_.T if n else P @ M_.T + V(x, y, s))
def rail(m, x, y, s0, s1, top, loops=(), n=0):
    """Tube under the ceiling with both ends bent up to it, hangers, straps"""
    q = Mesh(); tube(q, [(x, top, s0), (x, y, s0 + .10), (x, y, s1 - .10), (x, top, s1)], .0165, 'steel', 10, cap=False, bend=.16); put(m, tubes(q, s0), .5); r = np.random.default_rng(int(s0 * 100) + n)
    for s in np.arange(s0 + 1.5, s1 - .9, 1.6): tube(m, [(x, y, s), (x, top, s)], .012, 'steel', 8, cap=False); clamp(m, (x, y, s), 's')
    [loop(m, x, y, s, (r.normal(0, 9), r.normal(0, 22))) for s in loops]
def screen(m, s, x0, x1, y, top, frost=True, h=1.10, post=True):
    """Screen beside a door: frame of tubes, frosted glass, black padded bar; x0 aisle, x1 wall"""
    sg = np.sign(x1 - x0); a, b = y + .16, y + h; q = Mesh(); post and pole(m, x0, s, y, top); tube(q, [(x0, b, s), (x1 + sg * .05, b, s)] if post else [(x0, y, s), (x0, b, s), (x1 + sg * .05, b, s)], .017, 'steel', 10, cap=False, bend=.10); tube(q, [(x0, a, s), (x1 + sg * .05, a, s)], .017, 'steel', 10, cap=False); tube(q, [(x0 + sg * .03, y + .72, s - .03), (x1 + sg * .03, y + .72, s - .03)], .024, 'rubber', 10); put(m, q, .4); [clamp(m, (x0, z, s), 'y') for z in ((a, b, y + .72) if post else (a,))]
    pane(m, rrect(min(x0, x1) + .03, a + .03, max(x0, x1) - .005, b - .03, .03), cross_at(s), (1, 0, 0), (0, 1, 0), (0, 0, 1), 'frost' if frost else 'film', True); e = rrect(min(x0, x1) + .03, a + .03, max(x0, x1) - .005, b - .03, .03); sheet(m, e.difference(e.buffer(-.004)), cross_at(s), None, 'parts', out=lambda P: V(0, 0, 1), name='lens'); sheet(m, e.difference(e.buffer(-.004)), cross_at(s), None, 'parts', out=lambda P: V(0, 0, -1), name='lens')
def window(m, side, H, xf, name='frame', mid=None):
    """Moulded frame, black rubber and pane in a side wall. H: opening (s0, y0, s1, y1), xf: the face of the frame, from the middle"""
    s0, y0, s1, y1 = H; n = 4 if y1 - y0 > .5 else 2; k = lambda d, r: ring(rrect(s0 + d, y0 + d, s1 - d, y1 - d, min(r, (y1 - y0) / 2 - d - .004), n)); f = lambda x: side_at(side * x); c = (0, (y0 + y1) / 2, (s0 + s1) / 2)
    bridge(m, k(-.030, .105), f(xf), k(-.020, .096), f(xf + .004), name, c); bridge(m, k(-.020, .096), f(xf + .004), k(.0, .078), f(xf + .040), name, c); bridge(m, k(0., .078), f(xf + .040), k(.007, .072), f(xf + .034), 'seal', c); bridge(m, k(.007, .072), f(xf + .034), k(.024, .056), f(xf + .038), 'seal', c); bridge(m, k(.024, .056), f(xf + .038), k(.027, .054), f(xf + .062), 'seal', c)
    pane(m, rrect(s0 + .022, y0 + .022, s1 - .022, y1 - .022, .05, 3), f(xf + .058), (0, 0, -side), (0, 1, 0), (-side, 0, 0)); return Polygon(k(-.030, .105))
def cove(m, side, s0, s1, xw, yw, xl, yl, name='dark', cuts=(), lamp=True, vents=()):
    """Sloping cover between wall and light strip, in lengths with a gap, then the strip in its aluminium edge"""
    p = spline([(xw, yw), (xw - .03, yw + .020), (xw - .12, yw + .045), ((xw + xl) / 2, (yw + yl) / 2 + .030), (xl + .055, yl - .012), (xl, yl)], 7); S = [s0, *[c for c in cuts if s0 + .2 < c < s1 - .2], s1]; q = Mesh()
    for a, b in zip(S, S[1:]): strip(q, p, a + .003, b - .003, name, side, (0, 1.3))
    put(m, (lambda z: (strip(z, p + (.004, .008), s0, s1, 'gap', side, (0, 1.3)), z)[1])(Mesh()), 9.); strip(q, [(xl, yl), (xl - .004, yl - .010), (xl - .014, yl - .010), (xl - .016, yl + .012)], s0, s1, 'alu', side, (xl - .008, 1.3)); strip(q, [(xl - .112, yl + .012), (xl - .114, yl - .010), (xl - .124, yl - .010), (xl - .130, yl + .010)], s0, s1, 'alu', side, (xl - .12, 1.3)); put(m, q, .22)
    if lamp:
        x = xl - .064; n = max(1, round((s1 - s0) / 1.2)); q = Mesh(); a = np.linspace(-1, 1, 5); P = np.array([[(side * (x + .051 * k), yl + .012 - .016 * (1 - k * k), s) for k in a] for s in (s0, s1)]); grid(q, P, np.broadcast_to([(side * k * .5, -1, 0) for k in a] / np.linalg.norm([(k * .5, 1, 0) for k in a], axis=1)[:, None], P.shape), 'white', mat='lamp_inside'); put(m, q, .6); [box(m, sorted((side * (x - .05), side * (x + .05))), (yl - .012, yl + .012), (s - .010, s + .010), 'alu', skip='y+') for s in np.linspace(s0, s1, n + 1)]
    a, b = p[2], p[4]; e = (b - a) / np.linalg.norm(b - a); nrm = V(e[1], -e[0]); nrm *= np.sign(nrm @ (V(0, 1.3) - a)); return lambda u, v, o=.004: V(side * (a + e * v + nrm * o)[0], (a + e * v + nrm * o)[1], u), V(side * nrm[0], nrm[1], 0)      # place on the cover: u along the bus, v up the slope from its middle
def boxed(m, x, y, s, name='plinth', edge=True):
    """Covered box on the floor (wheel arch, step) with worn aluminium along its upper edge towards the aisle"""
    q = Mesh(); (x0, x1), (s0, s1) = sorted(x), sorted(s); i = min(x, key=abs); go = lambda g, f, *n: by_place(q, g, f, name, 400., 0, lambda P: V(*n)); go(rect(x0, s0, x1, s1), floor_at(y[1]), 0, 1, 0); [go(rect(x0, y[0], x1, y[1]), cross_at(c), 0, 0, k) for c, k in ((s0, -1), (s1, 1))]; go(rect(s0, y[0], s1, y[1]), side_at(i), -np.sign(sum(x)), 0, 0); put(m, q, .16)
    if edge: i = min(x, key=abs); e = Mesh(); sg = np.sign(np.sum(x)); box(e, sorted((i - sg * .003, i + sg * .028)), (y[1] - .026, y[1] + .003), (min(s) - .003, max(s) + .003), 'alu', .003); [box(e, sorted((i, x[0] + x[1] - i)), (y[1] - .024, y[1] + .003), sorted((c - k * .003, c + k * .026)), 'alu', .003) for c, k in ((min(s), 1), (max(s), -1))]; [box(e, sorted((i - sg * .003, i + sg * .024)), (y[0], y[1] - .02), sorted((c - k * .003, c + k * .024)), 'alu', .003) for c, k in ((min(s), 1), (max(s), -1))]; put(m, e, .4)
def edge(m, x0, x1, y, s, deep=.05, look=-1):
    """Yellow ribbed step edge across the way"""
    f = Mesh(); P = floor_at(y + .004); g = rect(x0, min(s, s - look * deep), x1, max(s, s - look * deep)); u, v, w, h = X.PARTS['tread']
    for a in np.arange(x0, x1 - 1e-6, .7): b = min(a + .7, x1); q = [(a, s + look * .003, 0), (b, s + look * .003, 0), (b, s - look * deep, 1), (a, s - look * deep, 1)]; quad(f, *[V(c, y + .004, d) for c, d, _ in q], 'tread', (0, 1, 0), uv=[((u + 3 + (c - a) * 1000) / X.PW, (v + 3 + t * (h - 6)) / X.PH) for c, _, t in q]); q2 = [(a, y + .004, 0), (b, y + .004, 0), (b, y - .035, .8), (a, y - .035, .8)]; quad(f, *[V(c, d, s + look * .003) for c, d, _ in q2], 'tread', (0, 0, look), uv=[((u + 3 + (c - a) * 1000) / X.PW, (v + 3 + t * (h - 6)) / X.PH) for c, _, t in q2])
    put(m, f, .2)
def door_leaves(O, doors, top, i0=1, y0=.367, par=None, glass=(.18, 2.06), panes=True):
    """The folding leaves, same pivots, names and way of opening as in the outer file, but with clear glass, thicker frames and a hand rail"""
    for i, (s0, s1) in enumerate(doors, i0):
        L, H = (s1 - s0) / 2 - .006, top - y0 - .006
        for n, s, front in (('a', s0 + .004, True), ('b', s1 - .004, False)):
            q = Mesh(); k = 1 if front else -1; g = rect(0, 0, L, H); hole = rrect(.050, glass[0], L - .055, glass[1], .05, 4) if panes else rrect(.066, glass[0] + .004, L - .079, glass[1] - .004, .05, 4); f = lambda x: (lambda t: np.stack([0 * t[..., 0] + x, t[..., 1], t[..., 0] * k], -1)); fr = g.difference(hole); IN, OU = (-1, 0, 0), (1, 0, 0)
            sheet(q, fr, f(-.036), None, 'parts', out=lambda P: V(*IN), name='dark'); sheet(q, fr, f(0), None, 'parts', out=lambda P: V(*OU), name='dark'); r, r2 = ring(hole), ring(hole.buffer(-.016, quad_segs=4)); c = (-.018, H / 2, k * L / 2); bridge(q, r, f(-.036), r, f(-.016), 'seal', c)
            if len(r) == len(r2): bridge(q, r, f(-.026), r2, f(-.022), 'seal', (-1, H / 2, k * L / 2))
            bridge(q, r, f(0), r, f(-.020), 'seal', c); panes and pane(q, hole, f(-.018), (0, 0, 1), (0, 1, 0), OU, both=True); e = ring(g); cc = V(-.018, H / 2, k * L / 2); P = np.stack([np.vstack([f(0)(e), f(0)(e[:1])]), np.vstack([f(-.036)(e), f(-.036)(e[:1])])])
            for j in range(4): a, b, c1, d1 = P[0, j], P[0, j + 1], P[1, j + 1], P[1, j]; quad(q, a, b, c1, d1, 'rubber', tuple((a + b) / 2 - cc))
            box(q, (-.046, .008), (.0, H), sorted((k * (L - .022), k * (L + .004))), 'rubber', .006); tube(q, [(-.036, 1.50, k * .055), (-.088, 1.47, k * .075), (-.088, 1.02, k * .10), (-.088, .62, k * (L - .13)), (-.036, .58, k * (L - .11))], .015, 'steel', 9, bend=.06); d = Mesh(); put(d, q, .25, B.move((.036, 0, 0))); O[f'door{i}_{n}'] = (d, V(1.210, y0, s), par, dict(open_degrees=-86 if front else 86))
def extinguisher(m, x, y, s):
    q = Mesh(); a = np.linspace(0, 2 * np.pi, 15); r = [(0, .062), (.02, .066), (.36, .066), (.40, .050), (.425, .022), (.45, .018)]; P = np.array([[(x + k * np.cos(t), y + h, s + k * np.sin(t)) for t in a] for h, k in r]); grid(q, P, np.array([[(np.cos(t), .15 if h < .37 else .8, np.sin(t)) for t in a] for h, k in r]) / 1.05, 'red'); box(q, (x - .02, x + .02), (y + .445, y + .50), (s - .05, s + .05), 'plastic', .008); tube(q, [(x, y + .46, s + .04), (x + .075, y + .40, s + .05), (x + .080, y + .12, s + .03)], .008, 'plastic', 6, bend=.05); label(q, 'phone', lambda t: V(x + t[0], y + t[1], s + .0672), -.030, .16, .030, .22, (0, 0, 1)); box(q, (x - .075, x + .075), (y + .25, y + .27), (s - .072, s + .070), 'plastic'); m.join(q)
def driver(m, b, x, y, s1, top):
    """Driver's place from behind: platform, dashboard under the windscreen, wheel, empty seat, half door with the ticket plate, wall behind"""
    boxed(m, (-1.19, -.12), (.36, y), (.42, s1), edge=False); f = b.end('nose', -.09); a = b.arc('nose', 1.13); t = np.linspace(-a, float(b.arc('nose', 1.10)), 19); q = Mesh(); A = f(np.stack([t, 0 * t + 1.12], -1)); R_ = np.clip((A[:, 0] - .05) / .35, 0, 1); R_ = R_ * R_ * (3 - 2 * R_); z = .56 - .20 * R_; Q = [f(np.stack([t, 0 * t + 1.04], -1)), A]
    for h, d in ((1.155, .30), (1.160, .75), (1.135, .97), (1.08, 1.0), (.62, .93)): P = A.copy(); P[:, 2] = A[:, 2] + (z - A[:, 2]) * d; P[:, 1] = h; Q.append(P)
    Q = np.array(Q); N = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N *= np.sign(N[2:5, :, 1].sum()); grid(q, Q, N, 'dark'); lay(q, rect(-1.2, .36, 1.2, .66), cross_at(.44), 'dark', lambda P: V(0, 0, 1)); put(m, q, .2)
    q = Mesh(); P = lambda u, v: V(x + u, 1.135 + .150 * v, .655 - .125 * v); box(q, (x - .30, x + .30), (1.08, 1.20), (.46, .60), 'dark', .03); T = [P(-.27, -.2), P(.27, -.2), P(.27, 1.), P(-.27, 1.)]; quad(q, *T, 'dash', (0, .6, .8), uv=X_pic('dash', [(0, 0), (1, 0), (1, 1), (0, 1)])); bk = [p - V(0, .012, .016) for p in T]; [quad(q, T[i], T[(i + 1) % 4], bk[(i + 1) % 4] - V(0, .05, .06), bk[i] - V(0, .05, .06), 'dark', tuple((T[i] + T[(i + 1) % 4]) / 2 - sum(T) / 4)) for i in range(4)]; put(m, q, .2)
    w = Mesh(); t = np.arange(33) / 32 * 2 * np.pi; tube(w, [(.235 * np.cos(i), 0, .235 * np.sin(i)) for i in t], .0155, 'plastic', 9, cap=False); tube(w, [(0, .012, 0), (0, -.42, 0)], .030, 'plastic', 8); box(w, (-.075, .075), (-.02, .022), (-.05, .06), 'dark', .012); [box(w, (-.012, .012), (-.012, .008), (.05, .225), 'dark', .004) for _ in (0,)]; [w.join((lambda q_: (box(q_, (-.016, .016), (-.010, .008), (.04, .228), 'dark', .005), q_)[1])(Mesh()), B.move((0, 0, 0), a_)) for a_ in (75, -75)]; m.join(w, B.move((x, 1.215, .86), rx=28))
    seat(m, x, y + .03, 1.66, cloth='cloth1', handle=None, wide=.52, leg=False, head=True); box(m, (x - .20, x + .20), (y, y + .36), (1.27, 1.62), 'plastic', .03, skip='y-'); [box(m, (x + k * .29 - .03, x + k * .29 + .03), (y + .62, y + .68), (1.32, 1.60), 'dark', .018) for k in (-1, 1)]; tube(m, [(-1.13, 1.95, 1.72), (-1.09, 1.60, 1.70), (-.93, 1.10, 1.62)], .016, 'plastic', 5)
    # half door to the aisle with money plate and card reader, driver's computer
    q = Mesh(); box(q, (-.165, -.115), (y, 1.22), (.98, s1 - .02), 'dark', .014, skip='y-'); box(q, (-.30, -.06), (y - .15, 1.155), (.58, .97), 'dark', .03, skip='y-'); box(q, (-.29, -.07), (1.155, 1.175), (.60, .95), 'alu', .006); box(q, (-.31, -.13), (1.18, 1.36), (.66, .72), 'plastic', .012); quad(q, V(-.295, 1.20, .7215), V(-.145, 1.20, .7215), V(-.145, 1.34, .7215), V(-.295, 1.34, .7215), 'screen', (0, 0, 1)); tube(q, [(-.12, 1.22, s1 - .05), (-.12, 1.22, 1.0)], .014, 'steel', 8); m.join(q)
    # wall behind the driver: panel, dark glass over it, a frame
    q = Mesh(); x1 = -.115; box(q, (-1.195, x1), (.36, 1.46), (s1, s1 + .035), 'dark', .008, skip='y-'); [box(q, (-1.195, x1), (h - .016, h + .016), (s1 - .002, s1 + .037), 'dark', .006) for h in (1.475, top - .12)]; box(q, (x1 - .03, x1), (1.46, top), (s1 - .002, s1 + .037), 'dark', .006); put(m, q, .25); g = rect(-1.19, 1.49, x1 - .03, top - .13); pane(m, g, cross_at(s1 + .018), (1, 0, 0), (0, 1, 0), (0, 0, 1), 'tint', True)
def nose(m, b, scr, y1, name='dark'):
    """Frame round the windscreen seen from inside, rubber, pane, sun blind"""
    A = b.A('nose'); sp = b.splits('nose'); f = b.end('nose', -.055); G = rect(-A, .33, A, y1); q = Mesh(); sheet(q, G.difference(scr), f, None, 'parts', us=sp, vs=np.arange(.6, 2.7, .3), out=lambda P: V(0, 0, 1), name=name); i = scr.buffer(-.022); sheet(q, scr.buffer(.02).difference(i), b.end('nose', -.058), None, 'parts', us=sp, out=lambda P: V(0, 0, 1), name='seal'); m.join(q); g = Mesh(); sheet(g, scr, b.end('nose', -.030), lambda t: t, 'glass_inside', us=sp, out=lambda P: V(0, 0, 1)); T = np.concatenate(g.T); m.add(T, film('film', T, (1, 0, 0), (0, 1, 0), 430.), 'glass_inside', np.concatenate(g.N))

# ---------------------------------------------------------------- the 12 m bus
YF, YR, STEP, WALL, FACE = .362, .622, 7.62, 1.196, 1.166      # floors, where the step is, wall and window frame from the middle
CX, CY = .735, 2.700      # inner end of the sloping cover, height of the light strips
def seam(m, x0, s0, x1, s1, y):
    """Welded joint of the floor covering, a dark line 4 mm wide"""
    lay(m, rect(x0 - .002, s0 - .002, x1 + .002, s1 + .002), floor_at(y + .0012), 'dark2', UP)
def reader(m, x, y, s, t): q = Mesh(); box(q, (-.062, .062), (-.090, .100), (-.030, .040), 'yellow', .016); label(q, 'valid', lambda p: V(p[0], p[1], .0412), -.045, -.073, .045, .083, (0, 0, 1)); m.join(q, B.move((x, y, s), t))
def folded(m, s):
    """Seat folded up against the left wall at the wheelchair place"""
    q = Mesh(); box(q, (-WALL, -1.075), (YF + .38, YF + .82), (s - .21, s + .21), 'shell', .03, skip='x-'); box(q, (-1.078, -1.055), (YF + .42, YF + .79), (s - .185, s + .185), 'dark', .012, skip='x-'); y0, y1 = YF + .432, YF + .778; quad(q, (-1.0545, y0, s + .173), (-1.0545, y0, s - .173), (-1.0545, y1, s - .173), (-1.0545, y1, s + .173), 'cloth0', (1, 0, 0), uv=X_pic('cloth0', [(.05, .55), (.95, .55), (.95, .99), (.05, .99)])); put(m, q, .2)
def hammer(m, side, s):
    q = Mesh(); X0 = side * (FACE - .001); box(q, sorted((X0, X0 - side * .022)), (1.86, 2.10), (s - .030, s + .030), 'plastic', .008); box(q, sorted((X0 - side * .02, X0 - side * .038)), (1.88, 2.03), (s - .011, s + .011), 'red', .006); box(q, sorted((X0 - side * .016, X0 - side * .046)), (2.02, 2.065), (s - .028, s + .028), 'red', .008); m.join(q)
def camera(m, s, T):
    """Camera under a dark half ball"""
    q = Mesh(); a = np.linspace(0, 2 * np.pi, 17); c = np.linspace(0, np.pi / 2, 6); D = np.array([[(np.cos(t) * np.cos(e), -np.sin(e), np.sin(t) * np.cos(e)) for t in a] for e in c]); grid(q, D * .052 + V(0, T - .012, s), D, 'screen'); a2 = np.array([[(k * np.cos(t), y, k * np.sin(t) + s) for t in a] for k, y in ((.078, T + .012), (.076, T - .012), (.052, T - .014))]); grid(q, a2, np.broadcast_to(V(0, -1, 0), a2.shape), 'white'); m.join(q)

def shell_12(m):
    b = B.shell12(); ax = BUS[12]['axles']; doors = [(.45, 1.83), (6.03, 7.40)]; TOP = 2.53; seams = {1: [1.90, 3.40, 4.82, 5.97, 7.47, 8.10, 9.58, 11.07, 11.90], -1: [1.95, 3.40, 4.82, 6.20, 7.47, 8.10, 9.58, 11.07, 11.90]}; belt = lambda s: float(np.interp(s, [.44, 8, 12], [1.257, 1.252, 1.217])); S1 = 11.80; F = {}
    for side in (1, -1):
        f, OUTW = side_at(side * FACE), (-side, 0, 0); holes = []; q = Mesh()
        for i, (a, c) in enumerate(zip(seams[side], seams[side][1:])):
            if side == 1 and i == 3 or a > 11.: continue
            y0 = max(belt(a), belt(c)) + .035; holes += [window(q, side, (a + .035, y0, c - .035, 2.272), FACE), window(q, side, (a + .045, 2.352, c - .045, 2.518), FACE, 'seal')]
            box(q, sorted((side * (FACE + .02), side * (FACE - .012))), (2.300, 2.324), (a + .03, c - .03), 'plastic', .008, skip='x+' if side > 0 else 'x-'); box(q, sorted((side * (FACE + .03), side * (FACE - .004))), (2.41, 2.445), ((a + c) / 2 - .05, (a + c) / 2 + .05), 'plastic', .008)
        if side == -1: holes += [window(q, side, H, FACE, 'dark') for H in ((.52, 1.20, 1.17, 2.50), (1.23, 1.34, 1.86, 2.50))]
        put(m, q, .2); D = unary_union([rect(s0, 0, s1, TOP) for s0, s1 in doors]) if side == 1 else Polygon(); q = Mesh(); split = 2.04 if side == -1 else 0
        band = rect(.36, 1.16, S1 + .02, 2.56).difference(D).difference(unary_union(holes)); lay(q, band.intersection(rect(split, 0, 20, 9)), f, 'frame', lambda P: V(*OUTW)); split and lay(q, band.intersection(rect(0, 0, split, 9)), f, 'dark', lambda P: V(*OUTW))
        for s0, s1 in ([(1.86, 6.0), (7.43, S1)] if side == 1 else [(2.06, S1)]): strip(q, [(FACE, 1.205), (FACE - .012, 1.202), (FACE - .022, 1.190), (FACE - .024, 1.172), (FACE - .016, 1.152), (FACE + .004, 1.140), (WALL + .003, 1.136)], s0, s1, 'ledge', side, (FACE - .3, 1.18), True)
        w = rect(.36, .30, S1 + .02, 1.17).difference(D); [by_place(q, w.intersection(rect(c0, 0, c1, 9)), side_at(side * WALL), 'wall', 500., 0, lambda P: V(*OUTW), foot=y) for c0, c1, y in ((0, STEP, YF), (STEP, 20, YR))]
        for a in seams[side][1:-1]:
            if not any(d[0] - .1 < a < d[1] + .1 for d in doors) or side == -1: box(q, sorted((side * (WALL - .004), side * (WALL + .01))), (.40, 1.15), (a - .011, a + .011), 'alu', .002, skip='x+' if side > 0 else 'x-')
        for s0, s1, y in ([(1.86, 6.0, YF), (7.43, STEP, YF), (STEP, S1, YR)] if side == 1 else [(2.06, STEP, YF), (STEP, S1, YR)]): strip(q, [(WALL - .001, y + .13), (WALL - .005, y + .125), (WALL - .006, y + .05), (WALL - .022, y + .015), (WALL - .055, y + .002)], s0, s1, 'dark', side, (0, y + .5))
        put(m, q, .16); cuts = [2.0, 3.4, 4.82, 6.2, 7.47, 9.0, 10.4]; F[side] = cove(m, side, .50, S1, FACE + .001, 2.545, CX, CY, 'cove', cuts)
    # doors: reveal, cover over the leaves, sill
    for s0, s1 in doors:
        q = Mesh(); [quad(q, V(FACE, YF, s), V(1.25, YF, s), V(1.25, TOP, s), V(FACE, TOP, s), 'dark', (0, 0, k)) for s, k in ((s0, 1), (s1, -1))]; quad(q, V(FACE, TOP, s0), V(1.25, TOP, s0), V(1.25, TOP, s1), V(FACE, TOP, s1), 'dark', (0, -1, 0)); box(q, (1.00, FACE + .01), (2.405, 2.60), (s0 - .06, s1 + .06), 'shell', .02, skip='x+'); box(q, (1.17, 1.262), (.335, YF + .001), (s0, s1), 'alu'); [box(q, (1.165, 1.19), (YF, 2.40), (s - .02, s + .02), 'rubber', .006) for s in (s0 - .015, s1 + .015)]; put(m, q, .18)
        label(m, 'door', lambda t: V(.9985, t[1], t[0]), s1 - .40, 2.445, s1 - .10, 2.555, (-1, 0, 0)); label(m, 'exit', lambda t: V(.9985, t[1], t[0]), s0 + .04, 2.46, s0 + .36, 2.545, (-1, 0, 0))
    # floor and its step, covers
    ax0, ax1 = ax; q = Mesh(); G = rect(-WALL - .004, .42, WALL + .004, STEP); mat = unary_union([rect(.42, s0 + .02, 1.17, s1 - .02) for s0, s1 in doors]); by_place(q, G.difference(mat.buffer(-.03, join_style=2)), floor_at(YF), 'floor', 600., 0, UP); by_place(q, rect(-WALL - .004, STEP, WALL + .004, S1 + .02), floor_at(YR), 'floor', 600., 0, UP); lay(q, rect(-WALL, YF, WALL, YR), cross_at(STEP), 'plinth', lambda P: V(0, 0, -1)); put(m, q, .11)
    [seam(m, *a) for a in ((.13, .45, .13, STEP, YF), (.13, STEP, .13, 11.1, YR), (-1.1, 4.02, 1.1, 4.02, YF), (-1.1, 6.02, .42, 6.02, YF), (-1.1, 9.75, 1.1, 9.75, YR))]
    for s0, s1 in doors:      # yellow ground in the doors
        for a in np.arange(.42, 1.16, .125): u, v, w, h = X.PARTS['tread']; q = Mesh(); c = min(a + .125, 1.17); [quad(q, V(a, YF + .003, d), V(c, YF + .003, d), V(c, YF + .003, e), V(a, YF + .003, e), 'tread', (0, 1, 0), uv=[((u + 3 + k * 690) / X.PW, (v + 3 + t * (h - 6)) / X.PH) for k, t in ((0, 0), (0, 1), (1, 1), (1, 0))]) for e, d in ((s0 + .02, (s0 + s1) / 2), ((s0 + s1) / 2, s1 - .02))]; put(m, q, .15)
    edge(m, -.40, .40, YR, STEP)
    for s, x in ((5.0, 0), (9.95, 0)): q = Mesh(); y = YF if s < STEP else YR; e = rrect(x - .20, s - .28, x + .20, s + .28, .03); sheet(q, e.difference(e.buffer(-.014)), floor_at(y + .002), None, 'parts', out=UP, name='alu'); [sheet(q, shapely.Point(x + i, s + j).buffer(.016, quad_segs=3), floor_at(y + .0025), None, 'parts', out=UP, name='gap') for i in (-.16, .16) for j in (-.24, .24)]; m.join(q)
    # wheel boxes with their foot steps; the rear ones carry both seats
    for sg in (1, -1): boxed(m, (sg * .58, sg * WALL), (YF, 1.115), (ax0 - .645, ax0 + .645)); boxed(m, (sg * .60, sg * WALL), (YF, .735), (1.975 if sg > 0 else 2.075, ax0 - .640)); boxed(m, (sg * .60, sg * WALL), (YF, .735), (ax0 + .640, 3.78)); boxed(m, (sg * .40, sg * WALL), (YR, 1.10), (ax1 - .62, ax1 + .62)); boxed(m, (sg * .32, sg * WALL), (YR, .735), (7.70, ax1 - .615)); boxed(m, (sg * .32, sg * WALL), (YR, .735), (ax1 + .615, 9.62))
    # ceiling, hatches, air return, back wall
    q = Mesh(); xi = CX - .130; lay(q, rect(-xi - .012, .45, xi + .012, S1 + .01), lambda t: np.stack([t[..., 0], CY + .010 + .020 * (1 - (t[..., 0] / xi) ** 2), t[..., 1]], -1), 'ceiling', DOWN, .58); put(m, q, .2)
    for s in (1.55, 10.0): q = Mesh(); box(q, (-.36, .36), (CY - .012, CY + .03), (s - .33, s + .33), 'shell', .012, skip='y+'); label(q, 'hatch', lambda t: V(t[0], CY - .0135, t[1]), -.33, s + .30, .33, s - .30, (0, -1, 0)); tube(q, [(-.13, CY - .012, s - .20), (-.13, CY - .055, s - .20), (.13, CY - .055, s - .20), (.13, CY - .012, s - .20)], .011, 'red', 8, bend=.03); m.join(q)
    for s in (4.55, 5.35): q = Mesh(); [(box(q, sorted((x0, x0 + .40)), (CY - .006, CY + .03), (s - .24, s + .24), 'white', .008, skip='y+'), label(q, 'vent', lambda t: V(t[0], CY - .0075, t[1]), x0 + .015, s + .22, x0 + .385, s - .22, (0, -1, 0))) for x0 in (-.45, .05)]; put(m, q, .2)
    q = Mesh(); W = rrect(-.98, 1.74, .98, 2.46, .10, 4); g = rect(-FACE - .03, .60, FACE + .03, CY + .04); lay(q, g.difference(W), cross_at(S1), 'wall', lambda P: V(0, 0, -1)); e, e2 = ring(W), ring(W.buffer(-.03, quad_segs=4)); bridge(q, e, cross_at(S1), e, cross_at(S1 + .05), 'seal', (0, 2.1, S1)); sheet(q, W.buffer(.015).difference(W.buffer(-.03)), cross_at(S1 + .05), None, 'parts', out=lambda P: V(0, 0, -1), name='seal'); pane(q, W.buffer(-.012), cross_at(S1 + .052), (1, 0, 0), (0, 1, 0), (0, 0, -1), 'tint'); put(m, q, .2)
    return b, ax, doors, TOP, S1, F
def body_12():
    m = Mesh(); b, ax, doors, TOP, S1, F = shell_12(m); T = CY + .012; r = np.random.default_rng(12)
    A = b.A('nose'); nose(m, b, rrect(-(A - .075), 1.165, A - .075, 2.14, .05), 2.72); driver(m, b, -.70, .56, 2.03, 2.56)
    q = Mesh(); box(q, (-1.13, 1.13), (2.20, 2.76), (.24, .50), 'dark', .02); box(q, (-.60, .60), (2.34, 2.58), (.49, .545), 'plastic', .014); put(m, q, .22); st = [(0, 1), (1, 1), (1, 0), (0, 0)]; quad(m, V(-.52, 2.395, .5465), V(.52, 2.395, .5465), V(.52, 2.525, .5465), V(-.52, 2.525, .5465), 'screen', (0, 0, 1), 'sign_next', st); label(m, 'nosmoke', lambda t: V(t[0], t[1], .5015), .70, 2.40, .82, 2.52, (0, 0, 1)); label(m, 'phone', lambda t: V(t[0], t[1], .5015), .86, 2.40, 1.04, 2.52, (0, 0, 1))
    m.join((lambda q: (box(q, (-.09, .09), (-.06, .06), (-.02, .012), 'plastic', .014), quad(q, V(-.078, -.048, .0125), V(.078, -.048, .0125), V(.078, .048, .0125), V(-.078, .048, .0125), 'mirror', (0, 0, 1)), q)[2])(Mesh()), B.move((-.10, 2.13, .42), -18, 12)); tube(m, [(-.10, 2.16, .40), (-.10, 2.22, .36)], .008, 'plastic', 6)
    # seats: over the front wheels back to back, a group behind them, room for wheelchair and pram on the left, the rear
    P0 = .735; RED = 'handle'; seat(m, .905, P0, 2.70, 1, 'cloth0', RED); seat(m, .905, P0, 2.83, -1, 'cloth1', RED); seat(m, -.905, P0, 2.72, 1, 'cloth1', RED); seat(m, -.905, P0, 2.83, -1, 'cloth0', RED)
    pr = ('cloth2', 'cloth2'); pair(m, .955, YF, 4.42, cloth=pr, handle='handle2', arm=True, post=T); pair(m, .955, YF, 5.14); pair(m, .955, YF, 5.82, post=0); pair(m, -.955, YF, 4.42, cloth=pr, handle='handle2', arm=True); pair(m, -.955, YF, 5.14, cloth=('cloth1', 'cloth0'), post=T)
    for sg in (1, -1): c = ('cloth0', 'cloth1') if sg > 0 else ('cloth1', 'cloth0'); pair(m, sg * .955, P0, 8.60, 1, c, leg=False, post=T if sg > 0 else 0); pair(m, sg * .955, P0, 8.73, -1, c[::-1], leg=False, post=T if sg < 0 else 0); pair(m, sg * .955, YR, 10.20, 1, c, post=0 if sg > 0 else T); pair(m, sg * .955, YR, 10.92, 1, c[::-1], arm=sg > 0, post=T if sg > 0 else 0)
    boxed(m, (-WALL, WALL), (YR, .80), (11.12, S1 + .01), edge=False); [seat(m, x, .735, 11.70, 1, 'cloth0' if i % 2 else 'cloth1', RED, leg=False, flip=i > 2) for i, x in enumerate((-.92, -.46, 0, .46, .92))]; edge(m, -.30, .30, .80, 11.12)
    # wheelchair place: board, two seats folded up at the wall, grab rail, sign on the floor
    q = Mesh(); xb = -.66; bo = lambda d: Polygon([(xb - .20 + d, YF + .40 + d), (xb + .20 - d, YF + .40 + d), (xb + .20 - d, YF + .85), (xb + .145 - d, YF + 1.30 - d), (xb - .145 + d, YF + 1.30 - d), (xb - .20 + d, YF + .85)]).buffer(-.05, join_style=2).buffer(.05, quad_segs=3); g = bo(0); K = lambda o: cross_at(5.32 + o); pad(q, g, K, [(.014, -.018), (.003, -.012), (0, 0), (.004, .016), (.016, .026)], 'cloth2', 'dark', 'dark'); w_ = Mesh(); face_ = Polygon(ring(g.buffer(-.016, join_style=2))); x_, y_, W_, H_ = X.PARTS['cloth2']; sheet(w_, face_, K(.0265), lambda t: np.stack([(x_ + W_ / 2 + (t[..., 0] - xb) * 940) / X.PW, (y_ + H_ - 4 - (t[..., 1] - YF - .40) * 960) / X.PH], -1), 'parts', out=lambda P: V(0, 0, 1)); m.join(w_); [box(q, (xb - .10, xb + .10), (y - .015, y + .015), (5.285, 5.305), 'dark', .006) for y in (YF + .55, YF + 1.05)]; tube(q, [(xb, YF, 5.275), (xb, YF + 1.24, 5.275), (-1.19, YF + 1.24, 5.275)], .0175, 'steel', 10, cap=False, bend=.08); label(q, 'chair', lambda t: V(t[0], YF + .003, t[1]), -.96, 6.72, -.50, 6.26, (0, 1, 0)); put(m, q, .25)
    for s in (6.55, 7.05): folded(m, s)
    q = Mesh(); tube(q, [(-1.19, 1.075, 5.45), (-1.10, 1.075, 5.45), (-1.10, 1.075, 7.38), (-1.19, 1.075, 7.38)], .0165, 'steel', 10, bend=.05); put(m, q, .4); button(m, -1.16, 1.42 - .30, 5.62, 90)
    # screens, uprights, rails with loops
    screen(m, 1.90, .60, 1.15, YF, T, h=1.20, post=False); screen(m, 5.93, .56, 1.15, YF, T, h=1.12); screen(m, 7.50, .56, 1.15, YF, T, h=1.12); button(m, .56, 1.66, 5.93, 200); button(m, .56, 1.66, 7.50, 0)
    pole(m, -.115 - .02, 2.09, 1.46, T, (1.75, 0)); pole(m, -.53, 7.45, YF, T, (1.68, 180)); pole(m, -.30, 6.0, YF, T, (1.62, 30)); pole(m, .50, 3.62, YF, T, (1.70, 0)); pole(m, -.50, 3.62, YF, T, (1.70, 20)); [button(m, sg * x, y, s, t) for sg, x, y, s, t in ((1, .265, 1.72, 4.475, 0), (-1, .265, 1.72, 5.195, 0), (1, .265, 2.0, 8.655, 0), (-1, .265, 1.85, 10.255, 0), (1, .265, 1.85, 10.975, 0))]
    L = lambda *a: [s for x, n, d in a for s in (x + d * np.arange(n))]; rail(m, .47, 2.27, 2.35, 5.85, T, L((2.9, 4, .11), (4.75, 3, .12)), 1); rail(m, -.47, 2.27, 2.35, 7.55, T, L((3.25, 3, .12), (4.55, 3, .11), (6.15, 4, .11)), 2); rail(m, .47, 2.27, 7.62, 11.2, T, L((9.3, 3, .12),), 3); rail(m, -.47, 2.27, 7.85, 11.2, T, L((8.2, 3, .12), (9.55, 3, .11)), 4)
    # card readers beside both doors, extinguisher, hammers, cameras, loudspeakers, papers
    reader(m, .60, 1.34, 1.87, 180); [label(m, n_, lambda t: V(t[0], t[1], 2.0665), x_ - .105, .98, x_ + .105, 1.282, (0, 0, 1)) for n_, x_ in (('poster1', -.94), ('poster2', -.68))]; reader(m, .56, 1.42, 5.955, 0); extinguisher(m, -.24, .38, 2.16)
    for side, ss in ((1, (3.40, 9.58)), (-1, (4.82, 8.10, 11.07))):
        for s in ss: hammer(m, side, s)
    st = lambda side, name, s0, y0, w, h, x=0.: label(m, name, lambda t: V(side * (FACE - .0015 + x), t[1], s0 + side * t[0]), -w / 2, y0, w / 2, y0 + h, (-side, 0, 0))
    [st(1, 'exit', s, 2.18, .26, .068, .057) for s in (2.65, 8.84)]; [st(-1, 'exit', s, 2.18, .26, .068, .057) for s in (4.11, 8.84)]; [st(k, 'keep', s, 2.283, .24, .060, -.012) for k, s in ((-1, 5.5), (1, 10.3), (-1, 10.3), (1, 4.11))]; [st(k, 'prior', 3.99, 1.03, .27, .098, .0305 - .002) for k in (1, -1)]
    (fr, nr), (fl, nl) = F[1], F[-1]; put_ = lambda side, name, s, w, h, v=.06: label(m, name, lambda t: (fr if side > 0 else fl)(s + side * t[0], t[1]), -w / 2, v - h / 2, w / 2, v + h / 2, tuple(nr if side > 0 else nl))
    put_(1, 'line', 4.10, 1.10, .125); put_(-1, 'line', 7.0, 1.10, .125); put_(1, 'line', 8.6, 1.10, .125); [put_(k, n, s, .150, .215) for k, n, s in ((-1, 'poster1', 2.75), (-1, 'poster2', 3.0), (-1, 'poster1', 5.35), (1, 'poster2', 3.10), (1, 'poster1', 9.95), (-1, 'poster2', 9.75), (-1, 'poster1', 9.95))]; [put_(k, 'speaker', s, .17, .17) for k, s in ((1, 2.35), (-1, 4.35), (1, 5.4), (-1, 8.35), (1, 10.8))]; put_(1, 'nosmoke', 2.65, .12, .12); put_(-1, 'phone', 6.05, .18, .137)
    for s in (3.0, 7.9): camera(m, s, T)
    O = {'body': (m, V(0, 0, 6.03), None, {})}; door_leaves(O, doors, TOP); return O

# ---------------------------------------------------------------- light and file
CLEAR = ('glass_inside',)
ALB = None
def albedo(U, M):
    """Mean colour of every triangle, from the atlas"""
    global ALB
    if ALB is None: from PIL import Image; a = np.asarray(Image.open(TEX / 'in_c.webp').convert('RGB').resize((512, 512), Image.BOX), float) / 255; ALB = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    c = U.mean(1); return np.where(np.isin(M, ('parts',))[:, None], ALB[np.clip((c[:, 1] * 512).astype(int), 0, 511), np.clip((c[:, 0] * 512).astype(int), 0, 511)], .5)
def bake(O, K=384, lamp=.55):
    """Light at every corner as a share of open sky (0..1) and its colour: daylight through the panes and the lamps, with three bounces off the real colours. Rays that leave without crossing a pane are gaps in the shell: counted and printed"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    A = {n: placed(O, n) for n in O}; T, N, U, M = (np.concatenate([A[n][i] for n in A]) for i in range(4)); so = ~np.isin(M, CLEAR); idx = np.flatnonzero(so); ray = lambda S: RayMeshIntersector(trimesh.Trimesh(S.reshape(-1, 3), np.arange(S.size // 3).reshape(-1, 3), process=False)); R, G = ray(T[so]), ray(T[~so]); alb = albedo(U, M)[idx]; em = np.where(M[idx] == 'lamp_inside', lamp, 0.)[:, None]
    c = T.mean(1, keepdims=True); P = (T * .97 + c * .03).reshape(-1, 3); Q = N.reshape(-1, 3); _, i, j = np.unique(np.round(np.c_[P * 100, Q * 5]), axis=0, return_index=True, return_inverse=True); j = j.ravel(); p, q = P[i], Q[i]; two = np.isin(M, CLEAR).repeat(3)[i]
    k = np.arange(K) + .5; ph, z = k * np.pi * (3 - 5 ** .5), np.sqrt(1 - k / K); D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], -1); hit = np.empty((len(p), K), 'i4'); E0 = np.zeros((len(p), 3)); leak = []; a = np.where(np.abs(q[:, :1]) > .9, V(0, 1, 0), V(1, 0, 0)); t = np.cross(a, q); t /= np.linalg.norm(t, axis=1, keepdims=True); bt = np.cross(q, t); sky = V(.92, .98, 1.08); gnd = V(1.06, 1.0, .90)
    for a in range(0, len(p), 4000):
        s = slice(a, a + 4000); n = len(p[s]); d = np.einsum('kc,ncd->nkd', D, np.stack([t[s], bt[s], q[s]], 1)); o = np.repeat(p[s] + q[s] * 3e-3, K, 0); d = d.reshape(-1, 3); h = R.intersects_first(o, d); free = h < 0; up = d[free, 1]; L = np.where(up > .42, 1., np.where(up > 0, .72, .58))[:, None] * np.where(up[:, None] > .1, sky, gnd) * .95; e = np.zeros((n * K, 3)); e[free] = L; E0[s] = e.reshape(n, K, 3).mean(1); hit[s] = h.reshape(n, K); f = np.flatnonzero(free)[::23]; g = ~G.intersects_any(o[f], d[f]); leak += [np.c_[o[f][g], d[f][g]]]
    leak = np.concatenate(leak); print('rays that find a gap:', len(leak)); np.save(CACHE / 'leak.npy', leak); E = E0.copy(); tri = j.reshape(-1, 3)[idx]
    for _ in range(4):
        B_ = E[tri].mean(1) * alb + em; F = np.empty_like(E)
        for a in range(0, len(p), 8000): h = hit[a:a + 8000]; F[a:a + 8000] = (B_[np.maximum(h, 0)] * (h >= 0)[..., None]).mean(1)
        E = E0 + F
    print('light: middle %.3f, floor %.3f, 5 %% below %.3f, 5 %% over %.3f' % (np.median(E), np.median(E[(q[:, 1] > .9) & (p[:, 1] < .7)]), *np.percentile(E, (5, 95)))); E = E[j].reshape(-1, 3, 3); o = {}; a = 0
    for n in A: l = len(A[n][0]); o[n] = E[a:a + l]; a += l
    return o
def placed(O, n):
    m, p, par, _ = O[n]; T, N, U, M = m.all(); return (T + p if n[:4] == 'door' else T), N, U, M
def dirt(T, N, floors):
    """Darker along the edges of the floor and low on walls, a paler worn way in the middle, stains; multiplies the colour"""
    r = np.random.default_rng(4); k = r.normal(size=(9, 3)) * r.uniform(2, 14, 9)[:, None]; n = np.sin(T @ k.T + r.uniform(0, 6.3, 9)).sum(-1) / 2.1; up = N[..., 1] > .8; y = np.min([np.where(T[..., 1] > f - .02, T[..., 1] - f, 9) for f in floors], 0); on = up & (y < .02); x = np.abs(T[..., 0]); a = np.where(on, .10 + .22 * np.clip((x - .32) / .55, 0, 1) + .05 * n, 0); low = ~up & (y < .45); a = np.where(low, np.clip(.26 * np.exp(-np.maximum(y, 0) / .12) * (1 + .3 * n), 0, .5), a); return 1 - np.clip(a, 0, .6)[..., None] * V(.86, .94, 1.08)
MATS = dict(parts='in', glass_inside='glass_c', lamp_inside=None, sign_next='next_c')
def write(path, O, half, floors, K, z0=None):
    p = importlib.util.spec_from_file_location('aglb', VEH.parent / 'alcantara/glb.py'); G = importlib.util.module_from_spec(p); p.loader.exec_module(G); G.TEX = TEX; g = G.Glb(); J = g.J; mats = {}; E = bake(O, K); draws = tris = 0; ids = {}; kids = {}
    def mat(n):
        if n not in mats:
            m = dict(name='inside' if n == 'parts' else n); q = m['pbrMetallicRoughness'] = dict(metallicFactor=0, roughnessFactor=.4); m['occlusionTexture'] = dict(index=g.picture('ramp'), texCoord=1)
            if n == 'parts': q.update(metallicFactor=1, roughnessFactor=1, baseColorTexture=dict(index=g.picture('in_c')), metallicRoughnessTexture=dict(index=g.picture('in_orm'))); m['normalTexture'] = dict(index=g.picture('in_n'))
            if n == 'glass_inside': q.update(baseColorTexture=dict(index=g.picture('glass_c')), roughnessFactor=.08); m['alphaMode'] = 'BLEND'
            if n == 'lamp_inside': q['baseColorFactor'] = [.62, .62, .58, 1]; m.update(emissiveFactor=[1, .95, .86], extras=dict(lit_strength=1.))
            if n == 'sign_next': i = dict(index=g.picture(NEXT)); q['baseColorTexture'] = i; m.update(emissiveTexture=i, emissiveFactor=[.8] * 3, extras=dict(lit_strength=.8))
            J['materials'].append(m); mats[n] = len(J['materials']) - 1
        return mats[n]
    J['samplers'] = [dict(wrapS=33071, wrapT=33071, magFilter=9729, minFilter=9987)]
    for n, (m, pv, par, ud) in O.items():
        T, N, U, M = m.all(); W = placed(O, n)[0]; T = T if n[:4] == 'door' else T - pv; e = E[n]; lum = e @ V(.25, .6, .15); tint = np.clip(e / np.maximum(e.max(-1, keepdims=True), 1e-4), .75, 1); prim = []; col = np.clip(tint * dirt(W, N, floors), 0, 1)
        for a in sorted(set(M)):
            w = M == a; c = col[w] if a == 'parts' else np.ones_like(col[w]) ; R = np.c_[np.round(T[w].reshape(-1, 3), 4), np.round(N[w].reshape(-1, 3) * 127), np.round(np.clip(U[w].reshape(-1, 2), 0, 1) * 65535), np.round(c.reshape(-1, 3) * 255), np.round(np.clip(lum[w].reshape(-1), 0, 1) * 4095) * 16]; V_, ix = np.unique(R, axis=0, return_inverse=True); f = V_[:, :3].astype('f4'); k = len(V_)
            at = dict(POSITION=g.acc(f, 'VEC3', 5126, min=f.min(0).tolist(), max=f.max(0).tolist()), NORMAL=g.acc(np.c_[V_[:, 3:6], np.zeros(k)].astype('i1'), 'VEC3', 5120, 4, normalized=True), TEXCOORD_0=g.acc(V_[:, 6:8].astype('u2'), 'VEC2', 5123, normalized=True), TEXCOORD_1=g.acc(np.c_[V_[:, 11], np.full(k, 32768)].astype('u2'), 'VEC2', 5123, normalized=True))
            if a == 'parts': at['COLOR_0'] = g.acc(np.c_[V_[:, 8:11], np.full(k, 255)].astype('u1'), 'VEC4', 5121, normalized=True)
            big = k > 65535; prim.append(dict(attributes=at, indices=g.acc(ix.ravel().astype('u4' if big else 'u2'), 'SCALAR', 5125 if big else 5123), material=mat(a))); draws += 1; tris += int(w.sum())
        J['meshes'].append(dict(name=f'in_{n}', primitives=prim)); J['nodes'].append(dict(name=f'in_{n}', mesh=len(J['meshes']) - 1)); t = pv - (O[par][1] if par else V(0, 0, half)); J['nodes'].append(dict(name=f'{n}_0', children=[len(J['nodes']) - 1], translation=[round(float(v), 4) for v in t], **(dict(extras=ud) if ud else {}))); ids[n] = len(J['nodes']) - 1; kids.setdefault(par, []).append(ids[n])
    for a in kids:
        if a: J['nodes'][ids[a]]['children'] += kids[a]
        else: J['scenes'][0]['nodes'] += kids[a]
    raw = CACHE / 'raw.glb'; raw.parent.mkdir(parents=True, exist_ok=True); g.save(raw); subprocess.run([str(VEH.parent.parent / 'node_modules/.bin/gltf-transform'), 'meshopt', str(raw), str(path), '--level', 'medium'], check=True, capture_output=True); print(path.name, tris, 'triangles', draws, 'draws', path.stat().st_size // 1024, 'KB', {n: sum(map(len, O[n][0].T)) for n in O}); return tris, draws
TEX, CACHE, NEXT = HERE / 'tex', VEH / 'cache/inside/bus12', 'next_c'
def info():
    z = lambda s: round(s - 6.03, 3); e = lambda x, y, s, t, st=False: dict(eye=[x, y, z(s)], turn=t, stand=st)
    return dict(seats=[e(.90, 1.94, 2.50, -8), e(-.90, 1.56, 4.92, 12), e(.90, 1.56, 5.60, -10), e(-.90, 1.82, 9.98, 14), e(0, 1.93, 11.45, 0), e(.05, 1.98, 6.70, 25, True), e(-.80, 1.98, 6.45, 60, True), e(.18, 1.98, 2.35, 0, True)],
                doors=[dict(at=round(6.03 - 6.715, 3), side='right', leaves=['door2_a_0', 'door2_b_0']), dict(at=round(6.03 - 1.14, 3), side='right', leaves=['door1_a_0', 'door1_b_0'])],
                walk=[[-.05, z(.60), .55, z(1.95)], [-.25, z(1.8), .25, z(11.0)], [-.45, z(5.5), .50, z(7.5)], [.40, z(.55), 1.10, z(1.75)], [.40, z(6.1), 1.10, z(7.3)]], floors=[[z(.42), .362], [z(7.62), .622]], hide=HIDE, bodies=['body_0'])
HIDE = ['inside_0', *[f'door{i}_{n}_0_{k}' for i in (1, 2) for n in 'ab' for k in (1, 2)]]      # inside_0: the old inside, once bus.py gives it a node of its own (NOTES.md); the leaves are replaced by better ones
if __name__ == '__main__':
    O = body_12(); json.dump(info(), open(HERE / 'inside.json', 'w'), indent=1); write(HERE / 'inside.glb', O, 6.03, (YF, YR), 48 if '--fast' in sys.argv else 384)
