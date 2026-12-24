# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tools for the upper part of the station: flat pierced stone cut from a drawn outline, twisted cords with real grooves, turned corners. Used by station_top*.py."""
from station_base import *          # noqa: F403
from station_base import FAR, K, L, Mesh, math, np, paint
from shapes import height
from kit import loft, pane, skirt
relief = paint.relief
E0, E1 = -.17, END + .17                                 # the wall's two corners: half a metre outside the axes of the end piers
A0, A1 = X(80), END - X(80)                              # those axes
SOOT, HOLLOW = (.68, .64, .58), (.86, .83, .78)
RNG = np.random.default_rng(1890)
class Cut:
    """Stone slab with holes, drawn as distances (negative = stone) on a fine raster; its outline becomes clean polygons."""
    def __init__(s, y0, y1, z0, z1, px=.012): s.px, s.lim = px, (y0, y1, z0, z1); s.y, s.z = np.arange(y0 - 2 * px, y1 + 2.5 * px, px), np.arange(z0 - 2 * px, z1 + 2.5 * px, px); s.Y, s.Z = np.meshgrid(s.y, s.z, indexing='ij'); s.d = np.full(s.Y.shape, 9.)
    def add(s, *d): s.d = np.minimum.reduce([s.d, *d]); return s
    def sub(s, *d): s.d = np.maximum.reduce([s.d, *[-q for q in d]]); return s
    def disc(s, y, z, a, b=None): b = b or a; return (np.hypot((s.Y - y) / a, (s.Z - z) / b) - 1) * min(a, b)
    def ring(s, y, z, r, w): return np.abs(np.hypot(s.Y - y, s.Z - z) - r) - w
    def box(s, y0, y1, z0, z1): return np.maximum(np.abs(s.Y - (y0 + y1) / 2) - (y1 - y0) / 2, np.abs(s.Z - (z0 + z1) / 2) - (z1 - z0) / 2)
    def line(s, pts, w, n=0):
        """Ribbon of half width w (or one width per point) along points; n > 0 rounds the line."""
        p = np.asarray(pts, float); w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(w)), np.atleast_1d(w))
        if n: w = np.interp(np.arange((len(p) - 1) * n + 1) / n, np.arange(len(p)), w); p = relief.smooth(p, n)
        d = np.full(s.Y.shape, 9.)
        for a, b, u, v in zip(p, p[1:], w, w[1:]): e = b - a; t = np.clip(((s.Y - a[0]) * e[0] + (s.Z - a[1]) * e[1]) / (e @ e + 1e-12), 0, 1); d = np.minimum(d, np.hypot(s.Y - a[0] - t * e[0], s.Z - a[1] - t * e[1]) - u - (v - u) * t)
        return d
    def loops(s, eps):
        """Closed outlines with the stone on their left."""
        d = np.maximum(s.d, s.box(*s.lim)); q = d < 0; nx = {}; c = q[:-1, :-1].astype(int) + q[1:, :-1] + q[1:, 1:] + q[:-1, 1:]
        for i, j in zip(*np.nonzero((c > 0) & (c < 4))):
            v = [q[i, j], q[i + 1, j], q[i + 1, j + 1], q[i, j + 1]]; e = [(i, j, 0), (i + 1, j, 1), (i, j + 1, 0), (i, j, 1)]
            for k in range(4):
                if v[k] and not v[(k + 1) % 4]:
                    g = k
                    while True:
                        g = (g - 1) % 4
                        if v[g] != v[(g + 1) % 4]: break
                    nx[e[k]] = e[g]
        def at(e): i, j, k = e; a, b = d[i, j], d[i + 1 - k, j + k]; t = a / (a - b); return (s.y[i] + t * s.px * (1 - k), s.z[j] + t * s.px * k)
        r = []
        while nx:
            e = next(iter(nx)); l = []
            while e in nx: l.append(at(e)); e = nx.pop(e)
            if len(l) > 5: l = thin(np.array(l), eps); len(l) > 2 and r.append(l)
        return r
def thin(p, eps):
    """Fewer points on a closed line, never further than eps from it."""
    def go(a, b):
        if b - a < 2: return []
        u, v = p[a % n], p[b % n]; e = v - u; q = p[np.arange(a + 1, b) % n] - u; l = np.hypot(*e); d = np.abs(q[:, 0] * e[1] - q[:, 1] * e[0]) / l if l > 1e-9 else np.hypot(*q.T); k = int(d.argmax())
        return [] if d[k] < eps else go(a, a + 1 + k) + [a + 1 + k] + go(a + 1 + k, b)
    n = len(p); a = int(p[:, 0].argmin()); b = a + int(np.hypot(*(np.roll(p, -a, 0) - p[a]).T).argmax()); return p[np.array([a] + go(a, b) + [b] + go(b, a + n)) % n]
def cut(m, c, o0, o1, eps=.006, b=.012, rim=0., deep=.025, back=True, seam=False, tint=(1, 1, 1), low=HOLLOW, mat='dressed'):
    """The slab from o0 to o1 with softened edges. rim: a raised border that wide, the field inside it lies deeper. seam: the pattern goes on in the next slab, so no border there."""
    lo, hi, _, _ = c.lim; area = lambda p: (p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)).sum() / 2
    def move(p, d):
        q = K.inset(p, d)
        if seam: g = (np.abs(p[:, 0] - lo) < .003) | (np.abs(p[:, 0] - hi) < .003); q[g, 0] = p[g, 0]
        return q
    front, rear = [], []
    for p in c.loops(eps):
        R = [(o0, p, tint), (o1 - b, p, tint), (o1, move(p, b), tint)] + ([(o1, move(p, b + rim), tint), (o1 - deep, move(p, b + rim + .006), low)] if rim else []); n = len(p); F = []
        for k in range(len(R) - 1):
            for i in range(n):
                j = (i + 1) % n
                if seam and abs(p[i, 0] - p[j, 0]) < .003 and min(abs(p[i, 0] - lo), abs(p[i, 0] - hi)) < .003: continue
                F.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i])
        m.add([(o, *q) for o, r, _ in R for q in r], F, mat, tint=[t for _, r, t in R for q in r]); front.append((area(p), R[-1][1])); rear.append(p)
    inside = lambda q, p: sum((a[1] > q[1]) != (d[1] > q[1]) and q[0] < (d[0] - a[0]) * (q[1] - a[1]) / (d[1] - a[1]) + a[0] for a, d in zip(p, np.roll(p, -1, 0))) % 2 == 1
    for a, p, r in [(a, p, r) for (a, p), r in zip(front, rear) if a > 0]:
        h = [(q, g) for (e, q), g in zip(front, rear) if e < 0 and inside(g[0], r)]; pane(m, p, [q for q, _ in h], o1 - (deep if rim else 0), mat, low if rim else tint); back and pane(m, r, [g for _, g in h], o0, mat, tint, True)
def cord(m, pts, r, pitch, starts=2, k=3, groove=.26, back=None, turn=1, bend=.7, up=None, tint=(1, 1, 1)):
    """Twisted stone cord with cut grooves along 3D points; the faces run along the strands. pitch: distance between grooves; r may change along the line. k: 2 = strand with one ridge, 3 = rounder. back: direction in which nobody sees it, faces there are left out. bend: angle per face round the cord."""
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; R = np.interp(s, np.linspace(0, s[-1], np.size(r)), np.atleast_1d(r)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    up = np.array(up if up is not None else (0, 0, 1.) if abs(t[:, 2]).mean() < .8 else (1., 0, 0), float); half = math.pi if back is None else 1.75; n = max(L(3, 2), math.ceil(2 * half / max(bend, .55))); mid = lambda a, c: 0. if back is None else np.arctan2(-(c @ np.asarray(back, float)), -(a @ np.asarray(back, float)))
    A = np.linspace(-half, half, n + 1); x = np.array([0, .5, 1.] if k == 2 else [0, .22, .78, 1.]); g = np.array([1 - groove, 1.05, 1 - groove] if k == 2 else [1 - groove, 1., 1., 1 - groove]); w = turn * pitch * starts / math.tau; e = math.ceil(half * abs(w) / pitch); N = max(1, round(s[-1] / pitch)); pitch = s[-1] / N; c_ = len(x)
    u = np.clip((np.arange(-e, N + e)[:, None, None] + x[None, :, None]) * pitch + w * A[None, None], 0, s[-1]); G = np.broadcast_to(g[None, :, None], u.shape); q = [np.interp(u, s, p[:, i]) for i in range(3)]; P = np.stack(q, -1); T = np.stack([np.interp(u, s, t[:, i]) for i in range(3)], -1); T /= np.linalg.norm(T, axis=-1)[..., None] + 1e-9
    a = np.cross(up, T); a /= np.linalg.norm(a, axis=-1)[..., None] + 1e-9; c = np.cross(T, a); B = A[None, None] + mid(a, c); V = P + (np.interp(u, s, R) * G)[..., None] * (np.cos(B)[..., None] * a + np.sin(B)[..., None] * c); F = []; id_ = lambda i, j, l: (i * c_ + j) * (n + 1) + l
    for i in range(u.shape[0]):
        for j in range(c_ - 1):
            for l in range(n):
                h = u[i, j, l], u[i, j, l + 1], u[i, j + 1, l + 1], u[i, j + 1, l]
                if abs(h[0] - h[3]) + abs(h[1] - h[2]) > 1e-6: F.append([id_(i, j, l), id_(i, j, l + 1), id_(i, j + 1, l + 1), id_(i, j + 1, l)])
    m.add(V.reshape(-1, 3).tolist(), F, 'dressed', True, [SOOT if h < .9 else tint for h in G.ravel()])
def toned(m, rings, tones, mat, tint, top, arris=.012):
    """Faceted block: every side keeps its own flat tone and a crisp, slightly paler edge. rings = [(z, [(o, y)...])...], tones = one per side; as many sides as tones."""
    n = len(rings[0][1]); k = len(tones); P = np.array([r for _, r in rings], float); H = [z for z, _ in rings]; long = [H[i + 1] - H[i] > .9 for i in range(len(H) - 1)]
    for j in range(k):
        a, b = P[:, j], P[:, (j + 1) % n]; d = (b - a) / (np.linalg.norm(b - a, axis=1)[:, None] + 1e-9); c = tuple(t * tones[j] for t in tint); m.add([(*q, z) for g in (a, b) for q, z in zip(g, H)], [[i, len(H) + i, len(H) + i + 1, i + 1] for i in range(len(H) - 1) if not (arris and long[i])], mat, tint=c)
        for i in [i for i in range(len(H) - 1) if arris and long[i]]:
            u, v = a[i:i + 2] + d[i:i + 2] * arris, b[i:i + 2] - d[i:i + 2] * arris; w = P[i:i + 2, (j + 2) % n] - b[i:i + 2]; w = b[i:i + 2] + w / (np.linalg.norm(w, axis=1)[:, None] + 1e-9) * arris; z = H[i], H[i + 1]; last = k < n and j == k - 1; v = b[i:i + 2] if last else v; u = a[i:i + 2] if k < n and j == 0 else u
            m.add([(*q, h) for g in (u, v) for q, h in zip(g, z)], [[0, 2, 3, 1]], mat, tint=c); last or m.add([(*q, h) for g in (v, w) for q, h in zip(g, z)], [[0, 2, 3, 1]], mat, tint=tuple(min(1.12, t * 1.08) for t in tint))
    if top: m.add([(*q, H[-1]) for q in P[-1]], [list(range(n))], mat, tint=tint)
def octa(m, o, y, prof, mat='ashlar', tint=(1, 1, 1)):
    """Eight-sided shaft, one side to the street: prof = [(half its breadth, z)...]; closed on top, the foot stands on something."""
    w = (np.arange(8) + .5) * math.tau / 8; toned(m, [(z, [(o + a / .9239 * math.cos(t), y + a / .9239 * math.sin(t)) for t in w]) for a, z in prof], [.95, .90, .86, .84, .88, .93, .98, 1.03], mat, tint, True)
def stack(m, rings, mat='ashlar', tint=(1, 1, 1)):
    """Block of changing plan: [(z, [(o, y)... from the left end round the front to the right end])...]; its sides are toned like those of octa()."""
    n = len(rings[0][1]); p = rings[0][1]; tone = lambda a, b: 1.02 if abs(a[0] - b[0]) < .02 else .97 if a[1] < b[1] and b[0] > a[0] else .92; toned(m, rings, [tone(p[j], p[j + 1]) for j in range(n - 1)], mat, tint, True)
def age(m, z0=Z(481)):
    """Weather: grey on everything above z0, streaked and uneven, and on whatever looks up to the rain (photos 412 and 539)."""
    if FAR: return m
    v = np.array(m.v, float); n = np.zeros_like(v); own = [i for f, k in zip(m.f, m.m) if k in ('dressed', 'ashlar', 'carved') for i in f]
    for f in m.f:
        a, b, c = v[f[0]], v[f[1]], v[f[2]]; q = np.cross(b - a, c - a); n[f] += q / (np.linalg.norm(q) + 1e-12)
    up = np.clip(n[:, 2] / (np.linalg.norm(n, axis=1) + 1e-9), 0, 1); o, y, z = v.T; s = np.sin(y * 1.9 + 2.1 * np.sin(y * .7)) * .5 + np.sin(y * 5.3 + z * .8 + o) * .3 + np.sin(y * 11.7 - z * 2.3 + 3 * o) * .2; high = np.clip((z - z0) / .5, 0, 1)
    k = (1 - high * (.20 + .06 * s)) * (1 - up * (.20 + .06 * s)); g = 1 - k; T = np.array(m.t, float); r = np.unique(own); T[r] *= np.c_[k, k * (1 + .01 * g), k * (1 + .06 * g)][r]; m.t = [tuple(a) for a in T.tolist()]; return m
def slope(m, o0, o1, y0, y1, z0, z1, mat='dressed'): run(m, [(o0, z0), (o1, z0), (o0, z1)], y0, y1, mat, step=99)
def plate(m, line, o0, o1, mat='dressed', b=.012, tint=(1, 1, 1)):
    """Upright slice with softened front edges; unlike prism() its outline (counterclockwise) may be hollow."""
    p = np.array(line, float); q = K.inset(p, b); n = len(p); m.add([(o, *c) for o, u in ((o0, p), (o1 - b, p), (o1, q)) for c in u], [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(2) for i in range(n)], mat, tint=tint); pane(m, q.tolist(), [], o1, mat, tint)
def gable(m, o0, o1, y, w, z0, z1, zt, b=.012, mat='dressed'):
    """Little post with a curved pointed top."""
    h = zt - z1; plate(m, [(y - w / 2, z0), (y + w / 2, z0), (y + w / 2, z1), (y + w * .26, z1 + h * .32), (y + w * .08, z1 + h * .66), (y, zt), (y - w * .08, z1 + h * .66), (y - w * .26, z1 + h * .32), (y - w / 2, z1)], o0, o1, mat, b)
def dots(m, o, pts, r=.022, h=.8, mat='dressed'):
    """Small cut points on a face."""
    for y, z in pts: m.add([(o, y - r, z), (o, y, z - r), (o, y + r, z), (o, y, z + r), (o + r * h, y, z)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], mat)
def stamp(m, name, y, z, size, o, rot=0., n=16, amp=1., mirror=False, lean=0., thick=0.):
    """Ornament of the carving sheet, sampled softly so that coarse meshes stay round; thick draws its rim that far back, for pieces that stand before something."""
    if FAR: n = 3
    u0, v0, w = paint.MOTIF[name]; v0 += paint.ROW['motifs'][0]; d = w / n; e = np.arange(-1, 2) * d * (.3 if n < 24 else .2); I = np.stack(np.meshgrid(np.arange(n + 1.), np.arange(n + 1.), indexing='ij'), -1).reshape(-1, 2); lim = .012 * size
    def at(q): a, b = np.asarray(q, float).reshape(-1, 2).T * d; return sum(height(np.clip(u0 + a + g, u0 + .003, u0 + w - .003), np.clip(v0 + b + k, v0 + .003, v0 + w - .003)) for g in e for k in e) / 9 * size / w * amp * ((a > .004) & (a < w - .004) & (b > .004) & (b < w - .004))
    h = at(I); G = I.copy(); inn = h > lim; f = [[i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1] for i in range(n) for j in range(n)]; f = [k for k in f if inn[k].any()]; T = np.linspace(0, 1, 9)[:, None]
    for k in sorted({i for q in f for i in q if not inn[i]}):                # draw the rim in to where the carving really ends
        r = [i for i in range(len(I)) if inn[i] and abs(I[i] - I[k]).max() < 1.5]; r = [I[i] + (I[k] - I[i]) * T[max(np.nonzero(at(I[i] + (I[k] - I[i]) * T) > lim)[0].max(), 1)] for i in r]; G[k] = np.mean(r, 0)
    h = np.where(inn, h, -max(thick, .006)); a, b = G.T / n - .5; c, k, g = math.cos(rot), math.sin(rot), -1 if mirror else 1; Y, Z_ = (g * a * c - b * k) * size, (g * a * k + b * c) * size; O = o + lean * (b + .5) * size; uv = list(zip(((u0 + G[:, 0] * d) / paint.W).tolist(), ((v0 + G[:, 1] * d) / paint.H).tolist()))
    m.add(np.c_[O + h, y + Y, z + Z_].tolist(), [x[::g] for x in f], 'carved', True, uv=uv)
def fleur(m, y, z, s, o=0., h=.04):
    """Small three-leaved flower standing on its foot (y, z)."""
    for a, l, w in ((0, 1., .24), (.95, .62, .2), (-.95, .62, .2)): c, k = math.cos(a), math.sin(a); f = lambda u, v: (y + s * (u * k + v * c), z + s * (.28 + u * c - v * k)); m.add([(o - .005, *f(-.05, 0)), (o + h * .5, *f(l * .38, w)), (o - .005, *f(l * .75, 0)), (o + h * .5, *f(l * .38, -w)), (o + h, *f(l * .36, 0))], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'dressed')
    box(m, o - .01, o + h * .6, y - s * .06, y + s * .06, z, z + s * .3, 'dressed', 0)
def drop(m, test):
    """Leave out the faces whose corners pass the test."""
    keep = [i for i, f in enumerate(m.f) if not test([m.v[a] for a in f])]; m.uv = {k: m.uv[i] for k, i in enumerate(keep) if i in m.uv}; m.f, m.m, m.s = [[a[i] for i in keep] for a in (m.f, m.m, m.s)]; return m
def clamp(m, lo, hi):
    """Push a piece back between two planes, where it meets its mirror image; faces that vanish are dropped."""
    m.v = [(o, min(max(y, lo), hi), z) for o, y, z in m.v]; return drop(m, lambda q: all(y <= lo + 1e-6 for _, y, _ in q) or all(y >= hi - 1e-6 for _, y, _ in q))
def moulding(m, path, sec, joints=0., mat='dressed', tint=(1, 1, 1)):
    """Mouldings along a line as one open skin: sec = [(r outside the line, o)...] from the outer foot over the front to the inner foot. joints: a thin dark joint about every so many metres, or a list of places in metres along the line."""
    p = np.asarray(path, float); g = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; e = np.diff(p, axis=0); e /= np.hypot(*e.T)[:, None]; h = np.ones(len(p)); h[1:-1] = 1 / np.maximum((t[1:-1] * e[1:]).sum(1), .5); q = np.c_[t[:, 1], -t[:, 0]] * h[:, None]; cuts = [] if FAR else joints if np.ndim(joints) else [(i + .5) * g[-1] / round(g[-1] / joints) for i in range(round(g[-1] / joints))] if joints else []
    c = np.asarray(sec, float); w = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; k = len(c); S = sorted([*g, *[a for u in cuts for a in (u - .004, u + .004)]]); P = np.c_[np.interp(S, g, p[:, 0]), np.interp(S, g, p[:, 1])]; Q = np.c_[np.interp(S, g, q[:, 0]), np.interp(S, g, q[:, 1])]; dark = [any(a < u < b for u in cuts) for a, b in zip(S, S[1:])]
    for on, col in ((False, tint), (True, tuple(.66 * a for a in tint))):
        r = [i for i, d in enumerate(dark) if d == on]
        if r: keep = sorted({a for i in r for a in (i, i + 1)}); at = {a: x for x, a in enumerate(keep)}; m.add([(o, *(P[i] + Q[i] * b)) for i in keep for b, o in c], [[at[i] * k + a, at[i + 1] * k + a, at[i + 1] * k + a + 1, at[i] * k + a + 1] for i in r for a in range(k - 1)], mat, tint=col, uv=[(w[a] / 2.4, S[i] / 2.4) for i in keep for a in range(k)])
def leaf(m, a, d, l, o, h, w=.8, tint=1.):
    """One curled leaf with five round lobes, l long, from its foot a in direction d (unit vector on the wall): raised edge, sunk rib, dark cut notches."""
    n = (-d[1], d[0]); half = [(.14, -.38, .8, 1.), (.32, -.47, 1., 1.03), (.44, -.23, .12, .42), (.58, -.42, .95, 1.03), (.76, -.38, 1., 1.03), (.82, -.17, .25, .52), (1.02, -.10, .85, 1.03)]; e = len(half)
    V = [(0, 0, .3, .7)] + half + [(u, -v, c, t) for u, v, c, t in half[::-1]] + [(.34, 0, .55, .92), (.72, 0, .62, .96)]; p, q = 2 * e + 1, 2 * e + 2; r = [p] * 3 + [q] * (2 * e - 5) + [p] * 3
    m.add([(o + h * c, a[0] + l * (d[0] * u + n[0] * v * w), a[1] + l * (d[1] * u + n[1] * v * w)) for u, v, c, _ in V], [[k, (k + 1) % p, r[k]] for k in range(p)] + [[3, q, p], [p - 3, p, q]], 'dressed', True, [(t * tint, t * tint * (.94 + .06 * min(t, 1)), t * tint * (.84 + .16 * min(t, 1))) for *_, t in V])
def wreath(m, path, r0, r1, o, h=.05, step=.135):
    """Band of lobed leaves between r0 and r1 outside a line, one every step, rising from the inner and the outer edge in turn, each a fifth over the next (photo 412)."""
    if FAR: return
    p, s = resample(path, step); q = outward(p); w = r1 - r0
    for i in range(len(p) - 1):
        d = (p[i + 1] - p[i]) / np.hypot(*(p[i + 1] - p[i])); g = 1 if i % 2 else -1; f = RNG.uniform(.92, 1.08); e = d * .60 + q[i] * .80 * g; leaf(m, p[i] - d * step * .1 + q[i] * (r0 + .01 if g > 0 else r1 - .01), e / np.hypot(*e), w * 1.12 * f, o, h * f, .92)
def net(m, o, y, z0, z1, r, deep=.02, k=8):
    """Upper half of a carved column: sunk diamonds between crossing ribs, only the half that can be seen."""
    n = max(1, round((z1 - z0) / .17)); h = (z1 - z0) / n; e = math.tau / k; A = lambda a: a * e; P = lambda a, z, q: (o + q * math.cos(A(a)), y + q * math.sin(A(a)), min(max(z, z0), z1)); rim = (1.03, 1.03, 1.03)
    for i in range(2 * n + 1):
        z = z0 + i * h / 2
        for a in np.arange(-2, 2.6) + (i % 2) * .5:
            if abs(a) > 2.1: continue
            c = [P(a, z - h / 2, r), P(a + .5, z, r), P(a, z + h / 2, r), P(a - .5, z, r)]; m.add(c + [P(a, z, r - deep * 1.25)], [[j, (j + 1) % 4, 4] for j in range(4)], 'dressed', tint=[rim] * 4 + [(.56, .52, .46)])
def turned(m, q, left):
    """Put a piece drawn at the left front corner (y = 0 at the wall's edge, rising along the front) on the short side round that corner."""
    f = lambda o, y, z: (-y, E0 - o, z) if left else (-y, E1 + o, z); a = Mesh(); a.join(q); a.v = [f(*v) for v in q.v]
    if left: a.f = [g[::-1] for g in a.f]; a.uv = {i: u[::-1] for i, u in a.uv.items()}
    m.join(a)
def corners(m, q):
    """The same piece at both corners, on the front and on the side: q is drawn from the corner (y = 0)."""
    m.join(q, (0, E0, 0)); m.join(q, (0, E1, 0), mirror=True); turned(m, q, True); turned(m, q, False)
def split(m, axis, values):
    """Cut every face along planes, so that tints can change there."""
    for c in values:
        r = Mesh(); r.v, r.t = list(m.v), list(m.t); new = {}
        def mid(i, j):
            k = (min(i, j), max(i, j))
            if k not in new: a, b = m.v[k[0]], m.v[k[1]]; t = (c - a[axis]) / (b[axis] - a[axis]); new[k] = len(r.v), t; r.v.append(tuple(p + (q - p) * t for p, q in zip(a, b))); r.t.append(tuple(p + (q - p) * t for p, q in zip(m.t[k[0]], m.t[k[1]])))
            n, t = new[k]; return n, t if i < j else 1 - t
        for x, (f, mat, sm) in enumerate(zip(m.f, m.m, m.s)):
            h = [m.v[i][axis] - c for i in f]; uv = m.uv.get(x)
            if min(h) > -1e-6 or max(h) < 1e-6: parts = [(f, uv)]
            else:
                A, B = ([], []), ([], [])
                for a in range(len(f)):
                    b = (a + 1) % len(f)
                    for S, g in ((A, 1), (B, -1)):
                        if h[a] * g >= 0: S[0].append(f[a]); uv and S[1].append(uv[a])
                    if h[a] * h[b] < 0:
                        n, t = mid(f[a], f[b]); u = tuple(p + (q - p) * t for p, q in zip(uv[a], uv[b])) if uv else None
                        for S in (A, B): S[0].append(n); uv and S[1].append(u)
                parts = [(S[0], S[1] if uv else None) for S in (A, B) if len(S[0]) > 2]
            for g, u in parts:
                if u: r.uv[len(r.f)] = u
                r.f.append(g); r.m.append(mat); r.s.append(sm)
        m.v, m.t, m.f, m.m, m.s, m.uv = r.v, r.t, r.f, r.m, r.s, r.uv
    return m
