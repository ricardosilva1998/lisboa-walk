# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two fronts everybody knows, by hand but without Blender: the lions' bank (Edifício dos Leões, map way 689733366) and Grandella's lower front with 13 m of its side (96321689) -> hand.glb (near), hand_far.glb.
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/aurea_south/hand.py      Checks itself: closed pieces face outward, size, triangles.
Sources: photos baixa-grid 221, 240, 269 (bank, straight on) and 326 (Grandella), heights set to the laser (bank's attic 17.5, Grandella's flat roof 24.7). Banks' and shops' names are left out.
Local frame of a front: s along it, left to right seen from the street; d out of the wall; z above the front's foot. Metres."""
import io, json, math, pathlib, sys; import numpy as np, shapely; from PIL import Image; from shapely.geometry import Polygon, box; from shapely.geometry.polygon import orient
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True
STONE, SHADE, PINK, GREEN, DARK, ZINC = (.86, .82, .75), (.62, .58, .52), (.74, .50, .43), (.035, .075, .06), (.02, .02, .02), (.20, .215, .22)      # linear
def ashlar():      # limestone in courses of 45 cm, 3.6 m a picture
    n = 1024; r = np.random.default_rng(5); y, x = np.mgrid[0:n, 0:n] / n * 3.6; row = (y / .45).astype(int); sh = (row % 2) * .6; col = ((x + sh) % 3.6 / 1.2).astype(int); t = r.normal(0, .028, (8, 3, 1)) + r.normal(0, .006, (8, 3, 1)) * [1, 0, -1.4]; f = np.zeros((n, n))
    for k in (3, 7, 15, 40, 90): g = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.exp(-(np.add.outer(np.fft.fftfreq(n, 1 / n)**2, np.fft.fftfreq(n, 1 / n)**2)) / k**2)).real; f += g / g.std() * (.5 if k < 20 else .35)
    e = np.minimum.reduce([(y % .45), .45 - y % .45, (x + sh) % 1.2, 1.2 - (x + sh) % 1.2]); joint = np.clip(1 - e / .006, 0, 1); pits = np.clip((f - 2.1) * 1.4, 0, 1)
    c = np.array([.80, .775, .725]) * (1 + .035 * f[..., None] + t[row, col]) * (1 - .42 * joint[..., None]) * (1 - .22 * pits[..., None]); h = f * .0006 - joint * .004 - pits * .002; gy, gx = np.gradient(h, 3.6 / n); q = np.dstack([-gx, gy, np.ones_like(h)]); q /= np.linalg.norm(q, axis=2, keepdims=True)
    (W / 'tex').mkdir(exist_ok=True); Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(W / 'tex/ashlar_b.webp', quality=82); Image.fromarray(((q * .5 + .5) * 255).astype('u1')).save(W / 'tex/ashlar_n.webp', quality=80)
def turn(p, q): return p[..., 0] * q[..., 1] - p[..., 1] * q[..., 0]
class Front:
    def __init__(s, a, b, z, near): s.a, s.b, s.z, s.near = np.array(a, float), np.array(b, float), z, near; s.L = math.dist(a, b); s.u = (s.b - s.a) / s.L; s.n = np.array((s.u[1], -s.u[0])); s.k = 1.; s.out = []; s.corner = 0      # -1: this front turns a corner at its left end and fills it, 1: at its right end, mitred only
    def put(s, T, mat, c, smooth=False, closed=True, cell=None):
        T = np.asarray(T, float).reshape(-1, 3, 3); L = T.copy(); L[..., 2] *= s.k; P = np.empty_like(L); P[..., :2] = s.a + L[..., :1] * s.u + L[..., 1:2] * s.n; P[..., 2] = s.z + L[..., 2]
        if closed: o = P.mean((0, 1)); v = np.einsum('ij,ij->i', P[:, 0] - o, np.cross(P[:, 1] - o, P[:, 2] - o)).sum(); assert abs(v) > 1e-9, 'a piece without volume'; P, L = (P, L) if v > 0 else (P[:, ::-1], L[:, ::-1])
        n = np.abs(np.cross(L[:, 1] - L[:, 0], L[:, 2] - L[:, 0])); m = n.argmax(1); uv = np.where((m == 1)[:, None, None], L[..., [0, 2]], np.where((m == 0)[:, None, None], L[..., [1, 2]], L[..., [0, 1]])) / 3.6; uv[..., 1] *= -1
        if cell is not None: q = L[..., [0, 2]]; lo, hi = q.min((0, 1)), q.max((0, 1)); uv = (q - lo) / (hi - lo); i, j = cell; uv = np.stack([(i + .02 + .96 * uv[..., 0]) / 4, (j + .97 - .95 * uv[..., 1]) / 3], -1)
        s.out.append((mat, smooth, P, uv, np.broadcast_to(np.asarray(c, float), P.shape)))
    def box(s, s0, s1, d0, d1, z0, z1, mat='stone', c=STONE): s0 -= max(d1, 0) if s.corner < 0 and s0 < .11 else 0; v = np.array([(x, y, z) for x in (s0, s1) for y in (d0, d1) for z in (z0, z1)]); s.put(v[[[0, 1, 3], [0, 3, 2], [4, 7, 5], [4, 6, 7], [0, 5, 1], [0, 4, 5], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]], mat, c)
    def plate(s, g, d1, d0, mat='stone', c=STONE, back=False):      # a shape (s, z) from depth d0 out to d1, openings with their reveals
        for p in getattr(g, 'geoms', [g]):
            p = orient(p); t = np.array([np.array(q.exterior.coords)[:3] for q in shapely.constrained_delaunay_triangles(p).geoms]); lay = lambda d: np.dstack([t[..., 0], np.full(t.shape[:2], d), t[..., 1]]); a = turn(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) < 0; f = lay(d1); f[a] = f[a][:, ::-1]; T = [*f]      # seen from the street: right x up points out
            if back: T += [q[::-1] for q in (lambda b: (b.__setitem__(a, b[a][:, ::-1]), b)[1])(lay(d0))]
            for r in (p.exterior, *p.interiors):
                q = np.array(r.coords)
                for (x0, z0), (x1, z1) in zip(q, q[1:]): T += [[(x0, d1, z0), (x0, d0, z0), (x1, d0, z1)], [(x0, d1, z0), (x1, d0, z1), (x1, d1, z1)]]
            s.put(T, mat, c, closed=False)
    def mould(s, prof, s0, s1, mat='stone', c=STONE):      # outline (d, z) drawn along the front
        p = orient(Polygon(prof)); q = np.array(p.exterior.coords); T = []; ends = [np.array(g.exterior.coords)[:3] for g in shapely.constrained_delaunay_triangles(p).geoms]
        for (d0, z0), (d1, z1) in zip(q, q[1:]): T += [[(s0, d0, z0), (s1, d0, z0), (s1, d1, z1)], [(s0, d0, z0), (s1, d1, z1), (s0, d1, z1)]]
        for t in ends: t = t if turn(t[1] - t[0], t[2] - t[0]) > 0 else t[::-1]; T += [[(s0, d, z) for d, z in t][::-1], [(s1, d, z) for d, z in t]]
        T = np.array(T); m = np.clip(T[..., 1], 0, None); T[..., 0] += np.where((T[..., 0] == s0) & (s0 < .01) & (s.corner < 0), -m, 0) + np.where((T[..., 0] == s1) & (s1 > s.L - .01) & (s.corner > 0), m, 0); s.put(T, mat, c)
    def lathe(s, x, d, prof, n=16, arc=(-math.pi, math.pi), wave=(0, 0), stretch=(1, 1), mat='stone', c=STONE):
        n = n if s.near else min(8, max(5, n // 3)); prof = prof if s.near or len(prof) < 5 else [*prof[:-1:2], prof[-1]]; th = np.linspace(*arc, n + 1); g = np.array([[(x + stretch[0] * r * (1 + (wave[0] * math.cos(wave[1] * t) if s.near else 0)) * math.sin(t), d + stretch[1] * r * (1 + (wave[0] * math.cos(wave[1] * t) if s.near else 0)) * math.cos(t), z) for t in th] for r, z in prof]); T = []
        for i in range(len(prof) - 1):
            for j in range(n): a, b, e, f = g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]; T += [t for t in ((a, b, e), (a, e, f)) if np.linalg.norm(np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))) > 1e-9]
        T = np.array(T); nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = T.mean(1) - (x, d, 0); m[:, 2] = 0; T = T if (nn * m).sum() < 0 else T[:, ::-1]; s.put(T, mat, c, True, False)      # local axes are left-handed: inward here is outward there
    def lion(s, x, d, z):      # the statues session's head after photo 246 (parts/statues/lionhead.py), copied here: front +x, origin on the wall in the middle of the sill
        h = np.load(W / f'data/lionhead{"" if s.near else "_far"}.npz'); f, v, n = h['f'], h['v'].astype(float), h['n'].astype(float); 
        if not s.near:      # thinned to a third: corners within 15 cm fall together
            g, i = np.unique(np.round(v / .15), axis=0, return_inverse=True); i = i.ravel(); c = np.bincount(i)[:, None]; mean = lambda a: np.stack([np.bincount(i, a[:, j]) for j in range(3)], 1) / c; v, n, h = mean(v), mean(n), dict(col=mean(h['col'].astype(float))); f = i[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; f = f[np.unique(np.sort(f, 1), axis=0, return_index=True)[1]]
        out = lambda q: np.c_[q[:, :1] * s.n + q[:, 1:2] * s.u, q[:, 2]]
        P = out(v) * (1, 1, s.k) + (*(s.a + x * s.u + d * s.n), s.z + z * s.k); s.out.append(('stone', out(n)[f], P[f], np.zeros((len(f), 3, 2)), h['col'].astype(float)[f]))
    def ball(s, x, d, z, r, c=STONE, n=10, wave=(0, 0), mat='stone'):
        if not s.near: return      # too small to see from where the light version stands
        r = np.broadcast_to(r, 3); s.lathe(x, d, [(math.sin(t), z - r[2] * math.cos(t)) for t in np.linspace(.02, math.pi - .02, 7 if s.near else 4)], n, wave=wave, stretch=(r[0], r[1]), mat=mat, c=c)
    def balusters(s, x0, x1, d, z0, z1, step=.27, c=STONE, at=None):
        if not s.near: return s.box(x0, x1, d - .03, d + .03, z0, z1, c=SHADE) if at is None else None
        h = z1 - z0; prof = [(r, z0 + h * t) for r, t in ((.075, 0), (.05, .1), (.085, .3), (.045, .62), (.04, .85), (.07, 1))]
        for x, y in at if at is not None else [(x, d) for x in np.linspace(x0, x1, max(2, round((x1 - x0) / step)) + 1)[:-1] + (x1 - x0) / max(2, round((x1 - x0) / step)) / 2]: s.lathe(x, y, prof, 6, c=c)
    def window(s, x0, x1, z0, z1, d, posts=2, rows=2, frame=.07, mat='wood', c=STONE, top=None):
        posts, rows = (posts, rows) if s.near else (1, 1)      # glass with real bars; top: the shape of an arched head
        g = top if top is not None else box(x0, z0, x1, z1); s.plate(g, d, d - .01, 'glass', (.03, .035, .04)); rim = g.difference(g.buffer(-frame, join_style='mitre')); s.plate(rim, d + .06, d, mat, c); z1 = g.bounds[3]
        for i in range(1, posts): x = x0 + (x1 - x0) * i / posts; s.plate(box(x - frame * .45, z0, x + frame * .45, z1).intersection(g), d + .05, d, mat, c)
        for i in range(1, rows): z = z0 + (z1 - z0) * i / rows; s.plate(box(x0, z - frame * .4, x1, z + frame * .4).intersection(g), d + .045, d, mat, c)
ARC = 14
def arch(x, w, z0, spring, rise=None, n=None): n = n and max(7, n * ARC // 14) or ARC; r = w / 2; e = rise or r; return Polygon([(x - r, z0), (x + r, z0), *[(x + r * math.cos(t), spring + e * math.sin(t)) for t in np.linspace(0, math.pi, n)][0 if e else 1:]])
def bank(f):
    n = f.near; f.k = 1.06; X = [1.05 + 4.9 * i for i in range(6)]; B = [(a + b) / 2 for a, b in zip(X, X[1:])]; L = f.L
    doors = [arch(x, 1.9, .55 if i == 1 else 1.2, 3.35) for i, x in enumerate(B)]; wall = box(0, -1.2, L, 17.8); low, high = [box(x - .8, 5.75, x + .8, 8.75) for x in B], [box(x - 1.15, 10.8, x + 1.15, 13.1) for x in B]
    for g in doors + low + high: wall = wall.difference(g)
    f.plate(wall, 0, -.5)
    for i, (x, g) in enumerate(zip(B, doors)):
        f.plate(arch(x, 2.7, 1.2, 3.35).difference(arch(x, 1.9, 0, 3.35)), .2, 0); f.plate(g, -.44, -.45, 'dark', (.01, .013, .015))      # archivolt; behind it dark glass and the iron gate
        if n: [f.plate(g.intersection(box(x + o - .018, 0, x + o + .018, 5)), -.33, -.37, 'iron', GREEN) for o in np.arange(-.84, .85, .14)]; [f.plate(g.intersection(box(x - 1, z, x + 1, z + .05)), -.32, -.38, 'iron', GREEN) for z in (1.3, 1.95, 2.6, 3.3)]; f.plate(g.difference(g.buffer(-.09)), -.3, -.4, 'iron', GREEN)
        if i != 1 and n:      # bellied railing in front of the window
            for o in np.arange(-1.1, 1.11, .15): f.box(x + o - .014, x + o + .014, .24, .27, .95, 1.95, 'iron', GREEN)
            f.box(x - 1.15, x + 1.15, .23, .28, 1.93, 1.98, 'iron', GREEN); f.box(x - 1.15, x + 1.15, .23, .28, .95, 1.0, 'iron', GREEN)
        for z in np.arange(1.25, 4.3, .5) if n else ():      # rusticated courses beside the arch
            for q in (-1, 1): r = 1.36 if z < 3.2 else math.sqrt(max(.05, 1.36**2 - (z + .2 - 3.35)**2)); a, b = sorted((x + q * r, x + q * 1.62)); f.box(a, b, 0, .14, z, z + .44) if b - a > .06 else None
        c = (1.0, .93, .80); f.window(x - .8, x + .8, 5.75, 8.75, -.42, 4, 5); f.window(x - 1.15, x + 1.15, 10.8, 13.1, -.42, 4, 4)
        for q in (-1, 1) if n else (): f.box(x + q * .8 - .02 - (.3 if q < 0 else 0), x + q * .8 + .02 + (.3 if q > 0 else 0), -.36, -.31, 5.8, 8.7, 'iron', (.05, .085, .055)); f.box(x + q * 1.0 - .13, x + q * 1.0 + .13, -.36, -.31, 10.85, 13.05, 'iron', (.05, .085, .055))      # open shutters
        rim = lambda g, w, d: f.plate(g.buffer(w, join_style='mitre').difference(g), d, 0, c=(.80, .75, .67)); rim(low[i], .3, .1); rim(high[i], .3, .1); rim(low[i], .1, .16); rim(high[i], .1, .16)
        if n:      # carved bands beside the windows: rows of leaves
            for z in np.arange(6.1, 13.0, .3): [f.ball(x + q * (1.02 if z < 8.8 else 1.32), .1, z, (.1, .05, .13), SHADE, 6) for q in (-1, 1) if not 9 < z < 10.75]
        for q in (-1, 1): f.mould([(0, 8.45), (.14, 8.5), (.2, 8.9), (.42, 9.15), (.42, 9.35), (0, 9.35)], x + q * 1.25 - .15, x + q * 1.25 + .15)
        f.mould([(0, 9.35), (.42, 9.35), (.5, 9.5), (0, 9.5)], x - 1.6, x + 1.6); tri = Polygon([(x - 1.6, 9.5), (x + 1.6, 9.5), (x, 10.45)]); f.plate(tri, .18, 0); f.plate(tri.difference(Polygon([(x - 1.05, 9.62), (x + 1.05, 9.62), (x, 10.22)])), .5, .1)
        if n: f.ball(x, .22, 9.82, (.32, .1, .17), SHADE, 10, (.12, 7))
        half = (-math.pi / 2, math.pi / 2); bowl = [(.1, 4.45), (.2, 4.6), (.34, 4.68), (.3, 4.78), (.62, 4.95), (.88, 5.2), (.97, 5.45), (.95, 5.52)]; f.lathe(x, 0, bowl, 84, half, (.035, 40), (1.75, 1.4), c=(.80, .75, .67)); f.lathe(x, 0, [(.95, 5.5), (1.03, 5.54), (1.03, 5.76), (.98, 5.82), (0, 5.82)], 30, half, stretch=(1.75, 1.4))      # balcony like a shell
        f.lathe(x, 0, [(.86, 6.72), (1.01, 6.72), (1.03, 6.8), (1.01, 6.9), (.86, 6.9), (.86, 6.72)], 30, half, stretch=(1.75, 1.4)); f.balusters(0, 0, 0, 5.82, 6.72, at=[(x + 1.64 * math.sin(t), 1.31 * math.cos(t)) for t in np.linspace(-1.45, 1.45, 17)])
        if not n: f.lathe(x, 0, [(.93, 5.82), (.93, 6.72)], 15, half, stretch=(1.75, 1.4), c=SHADE)
    f.box(B[1] - 1.5, B[1] + 1.5, 0, .5, -.6, .5); f.box(B[1] - 1.5, B[1] + 1.5, .5, .8, -.6, .33); f.box(B[1] - 1.5, B[1] + 1.5, .8, 1.1, -.6, .16)
    for i, x in enumerate(X):
        lo = max(0., x - 1.5); f.box(lo, x + 1.5, 0, 1.4, -.9, .62); f.box(max(0, x - 1.42), x + 1.42, 0, 1.32, .62, 1.12)
        if n: [f.put([[(p, 1.32, .7), (p + .15, 1.44, .87), (p, 1.32, 1.04)], [(p, 1.32, 1.04), (p + .15, 1.44, .87), (p + .3, 1.32, 1.04)], [(p + .3, 1.32, 1.04), (p + .15, 1.44, .87), (p + .3, 1.32, .7)], [(p + .3, 1.32, .7), (p + .15, 1.44, .87), (p, 1.32, .7)], [(p, 1.32, .7), (p, 1.32, 1.04), (p + .3, 1.32, 1.04)], [(p, 1.32, .7), (p + .3, 1.32, 1.04), (p + .3, 1.32, .7)]], 'stone', STONE) for p in np.arange(max(.02, x - 1.36), x + 1.1, .33)]      # pointed studs
        for z, h in [(z, .47) for z in np.arange(1.14, 3.2, .52)] if n else [(1.14, 2.03)]: f.box(max(0, x - 1.25), x + 1.25, 0, 1.12, z, z + h)
        f.box(max(.02, x - 1.2), x + 1.2, 0, 1.07, 1.12, 4.5, c=SHADE); f.plate(box(x - .68, 1.25, x + .68, 3.1), 1.24, 1.1); f.plate(box(x - .5, 1.42, x + .5, 2.95), 1.27, 1.2, c=(.9, .87, .81))
        f.box(max(0, x - 1.3), x + 1.3, 0, 1.17, 3.3, 3.42); [f.mould([(0, 4.2), (1.12, 4.2), (1.34, 4.42), (1.34, 4.56), (1.2, 4.66), (0, 4.66)], u, v) for u, v in ((max(0, x - 1.42), x - .56), (x + .56, x + 1.42))]; f.box(x - .56, x + .56, 0, 1.07, 4.2, 4.7, c=SHADE); hood = arch(x, 1.5, 4.2, 4.2, .72); f.plate(hood.difference(arch(x, 1.1, 4.2, 4.2, .5)), 1.5, 1.0); f.plate(arch(x, 1.1, 3.45, 4.2, .5), 1.08, 1.0, c=SHADE)
        m = (.78, .74, .67); f.lion(x, 1.07, 3.42)
        D = .62; f.box(x - .85, x + .85, 0, 1.4, 4.66, 4.86); f.lathe(x, D, [(.78, 4.86), (.84, 4.95), (.78, 5.05), (.68, 5.1), (.72, 5.18), (.66, 5.26)], 28); f.lathe(x, D, [(.63, 5.26), (.62, 7.55)], 96, wave=(.035, 24)); f.lathe(x, D, [(.7, 7.55), (.72, 7.7), (.67, 7.76), (.7, 7.95), (.72, 8.15), (.66, 8.22)], 60, wave=(.03, 12), c=(.80, .76, .68)); f.lathe(x, D, [(.65, 8.2), (.65, 9.5), (.59, 13.25), (.65, 13.3), (.65, 13.38), (.58, 13.42)], 28)
        f.lathe(x, D, [(.58, 13.42), (.68, 13.6), (.8, 13.82), (.72, 13.86), (.7, 14.0), (.86, 14.25), (.8, 14.3), (.72, 14.55)], 64, wave=(.09, 8), c=(.80, .76, .68)); f.box(x - .92, x + .92, 0, D + .92, 14.55, 14.72)
        for q in (-1, 1): f.ball(x + q * .7, D + .66, 14.32, (.2, .2, .22), m, 12); f.ball(x + q * .36, D + .78, 14.4, (.12, .1, .12), m, 8)
        if n: f.ball(x, D + .72, 14.2, (.2, .14, .26), SHADE, 10, (.1, 5))
        f.box(x - .28, x + .28, 1.1, 1.36, 15.3, 16.45, c=m); f.ball(x, 1.36, 16.0, (.3, .15, .33), m, 14, (.12, 6)); f.ball(x, 1.36, 15.45, (.2, .13, .2), m, 10)
    f.mould([(0, 14.72), (1.12, 14.72), (1.12, 15.0), (1.18, 15.02), (1.18, 15.28), (1.3, 15.36), (1.3, 15.45), (1.1, 15.45), (1.1, 16.4), (1.25, 16.45), (1.3, 16.6), (1.3, 17.05), (2.0, 17.05), (2.0, 17.35), (2.08, 17.4), (2.2, 17.62), (2.2, 17.72), (0, 17.72)], 0, 26.75)
    f.mould([(0, 14.72), (.3, 14.72), (.3, 15.45), (.2, 15.45), (.2, 16.4), (.5, 16.6), (.5, 17.05), (1.2, 17.05), (1.2, 17.35), (1.4, 17.62), (1.4, 17.72), (0, 17.72)], 26.75, L)
    for x in np.arange(.35, 26.6, .98): f.box(x, x + .42, 1.25, 1.94, 16.66, 17.05, c=(.80, .76, .69))
    f.box(0, 26.7, .75, 1.2, 17.72, 17.95); f.box(0, 26.7, .75, 1.2, 18.85, 19.05)
    for a, b in zip([0, *X], [*X, 26.7]):
        if b - a > 1.5: f.balusters(a + .42, b - .42, .97, 17.95, 18.85, .3)
    for x in X: f.box(max(0, x - .42), x + .42, .7, 1.25, 17.72, 19.08); e = np.array([(x - .3, .75, 19.08), (x + .3, .75, 19.08), (x + .3, 1.2, 19.08), (x - .3, 1.2, 19.08), (x, .97, 19.4)]); f.put(e[[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 2, 1], [0, 3, 2]]], 'stone', STONE)
    top = box(0, 17.7, L, 20.6); att = [box(x - 1.15, 18.75, x + 1.15, 19.85) for x in B]
    for g in att: top = top.difference(g)
    f.plate(top, -.5, -.9, c=(.88, .86, .80)); [f.window(x - 1.15, x + 1.15, 18.75, 19.85, -.8, 4, 1) for x in B]; f.box(0, L, -.6, 1.2, 17.6, 17.74); f.mould([(-.9, 20.6), (-.45, 20.6), (-.2, 20.78), (-.2, 20.9), (-.9, 20.9)], 0, L); f.box(0, L, -.95, -.5, 20.5, 20.88)
    f.box(27.0, 28.1, .06, .08, 8.2, 13.4, 'cloth', (.42, .02, .035)); [f.box(26.95, 28.15, 0, .12, z, z + .05, 'iron', DARK) for z in (8.17, 13.4)]      # the red banner of 2021, without its writing
    for k, x in ((1, B[1]), (2, B[2]), (3, B[3])):      # flags: plain blue, Portugal, plain red (Lisbon's black and white one turns into an ugly sign in so few cells)
        P = [np.array((x - .04, 1.42, 6.6)), np.array((x - .02, 2.25, 10.3))]; f.mould([(1.39, 6.6), (1.45, 6.6), (2.28, 10.3), (2.22, 10.3)], x - .03, x + .03, 'iron', (.55, .52, .46)); f.ball(x, 2.27, 10.38, .07, (.6, .5, .25), 6, mat='iron')
        m = 9 if n else 4; sheet = lambda u, v: np.array((x + .03 + 1.05 * u * (1 - .35 * v) , 2.1 - .28 * v + .1 * math.sin(7 * u + 1.5 * v), 10.1 - 1.15 * v - 1.15 * u * (.55 + .3 * u)))
        for i in range(m):
            for j in range(m):
                u, v = i / m, j / m; w = 1 / m; q = [sheet(u, v), sheet(u + w, v), sheet(u + w, v + w), sheet(u, v + w)]; cu, cv = u + w / 2 - .5, v + w / 2 - .5
                c = (.42, .015, .03) if k == 3 else ((.02, .16, .05) if u < .4 else (.40, .012, .02)) if k == 2 else (.012, .03, .16); c = (.6, .42, .04) if k == 2 and math.hypot(u + w / 2 - .4, (v + w / 2 - .5) * .7) < .13 else c
                f.put([[q[0], q[3], q[2]], [q[0], q[2], q[1]]], 'cloth', c, True, False)
def store(f, groups, shop, crown=False):      # Grandella: groups of windows between pink pilasters
    n = f.near; w, m, gap, P = 1.94, .55, .15, 1.1; pil, bays, x = [0.], [], P
    for g in groups:
        x += gap; bays.append([]); 
        for i in range(g): bays[-1].append((x, x + w)); x += w + (m if i < g - 1 else 0)
        x += gap; pil.append(x); x += P
    assert abs(x - f.L) < .7, ('Grandella does not fit', x, f.L); q = f.L / x; pil = [p * q for p in pil]; bays = [[(a * q, b * q) for a, b in g] for g in bays]; P *= q; every = [b for g in bays for b in g]; L = f.L
    tall = [Polygon([(a, 6.0), (b, 6.0), *[(b + (a - b) * t, 12.55 + .42 * (1 - (2 * t - 1)**2)) for t in np.linspace(0, 1, 9)]]) for a, b in every]; small = [box(a + .1, 15.35, b - .1, 17.15) for a, b in every]; wall = box(0, 5.4, L, 18.7)
    for g in tall + small: wall = wall.difference(g)
    f.plate(wall, 0, -.55)
    for (a, b), g, h in zip(every, tall, small):
        f.window(a, b, 6.0, 0, -.42, 3, 1, .1, 'iron', GREEN, g); f.box(a, b, -.42, -.28, 9.0, 9.55, 'iron', GREEN); f.window(a + .1, b - .1, 15.35, 17.15, -.42, 2, 2, .07, 'iron', GREEN); f.box(a - .06, b + .06, 0, .14, 5.8, 6.0)
        f.box(a, b, -.24, -.2, 10.3, 10.36, 'iron', GREEN)
        if n: [f.box(p - .012, p + .012, -.235, -.21, 9.55, 10.3, 'iron', GREEN) for p in np.arange(a + .08, b, .13)]; f.plate(box(a, 9.62, b, 9.86).difference(shapely.union_all([shapely.Point(p, 9.74).buffer(.085, 4) for p in np.arange(a + .15, b - .05, .2)])), -.2, -.22, 'iron', GREEN)
        f.plate(g.buffer(.12, join_style='mitre').difference(g).intersection(box(a - .2, 12.3, b + .2, 14)), .07, 0)
    for p in pil:
        p1 = min(p + P, L); c = (p + p1) / 2; f.box(p, p1, 0, .2, 5.6, 12.9, 'stone', PINK); f.box(p + .02, p1 - .02, 0, .3, 12.9, 13.62, 'iron', DARK); f.box(max(0, p - .06), min(L, p1 + .06), 0, .38, 13.55, 13.72, 'iron', DARK); f.box(p, p1, 0, .42, 5.5, 5.85); f.box(p + .1, p1 - .1, .2, .42, 5.85, 6.1, 'iron', DARK)
        if n: [f.ball(c + o, .33, 6.1 + h / 2, (.1, .07, h), DARK, 8, mat='iron') for o, h in ((-.36, .14), (-.18, .2), (0, .27), (.18, .2), (.36, .14))]; [f.ball(c + o, .3, 13.25, (.12, .08, .28), DARK, 8, mat='iron') for o in (-.38, -.13, .13, .38)]
        f.box(p, p1, 0, .22, 13.72, 14.85); f.ball(c, .22, 14.28, (.24, .1, .24), DARK, 14, mat='iron'); f.box(p + .05, p1 - .05, 0, .14, 15.0, 17.7)
    f.mould([(0, 13.72), (.12, 13.72), (.16, 13.85), (0, 13.85)], 0, L); f.mould([(0, 14.7), (.2, 14.75), (.34, 14.9), (.34, 15.02), (0, 15.02)], 0, L); f.plate(box(P, 13.9, L - P, 14.65), .05, 0, c=(.72, .60, .52))
    f.mould([(0, 17.6), (.18, 17.65), (.22, 17.85), (.6, 18.1), (.6, 18.3), (.78, 18.5), (.78, 18.65), (0, 18.65)], 0, L)
    # ground floor: stone piers, dark green iron over the shop windows
    piers = sorted({(p, min(p + P, L)) for p in pil} | {((a[1] + b[0]) / 2 - .38, (a[1] + b[0]) / 2 + .38) for g in bays if len(g) == 3 for a, b in zip(g, g[1:])})
    for a, b in piers: f.box(a, b, -.75, .16, -.9, 4.3); f.box(max(0, a - .05), min(L, b + .05), -.75, .26, 4.02, 4.18); f.box(max(0, a - .04), min(L, b + .04), -.75, .22, -.9, .35)
    f.mould([(-.75, 4.3), (.3, 4.3), (.36, 4.4), (.36, 5.0), (.55, 5.2), (.62, 5.45), (.62, 5.52), (-.75, 5.52)], 0, L, 'iron', GREEN); [f.box(x, x + .1, .36, .42, 4.5, 4.92, 'iron', GREEN) for x in np.arange(.1, L - .1, .3)] if n else None
    for i, ((_, a), (b, _)) in enumerate(zip(piers, piers[1:])):
        door = shop and i == len(piers) // 2 - 1; f.box(a, b, -.75, -.45, -.9, .06 if door else .42, 'iron', GREEN); k = 2 if b - a > 3 else 1
        for j in range(k): x0, x1 = a + (b - a) * j / k, a + (b - a) * (j + 1) / k; f.put([[(x0, -.66, 0), (x1, -.66, 0), (x1, -.66, 4.3)], [(x0, -.66, 0), (x1, -.66, 4.3), (x0, -.66, 4.3)]], 'shop', (1, 1, 1), closed=False, cell=((i + j) % 2, 0))
        rim = box(a, 0, b, 4.3); f.plate(rim.difference(rim.buffer(-.09, join_style='mitre')), -.5, -.64, 'iron', GREEN); [f.box(a + (b - a) * j / (2 * k) - .03, a + (b - a) * j / (2 * k) + .03, -.62, -.5, 0, 4.3, 'iron', GREEN) for j in range(1, 2 * k) if n]; f.box(a, b, -.62, -.5, 3.35, 3.45, 'iron', GREEN)
    if not crown: return
    c = L / 2; Z = 18.65; big, small_, hole = (arch(c, 2 * r, Z, Z, r * .92, 26) for r in (4.55, 3.75, 2.45)); f.plate(big.difference(small_), .55, -3.4); f.plate(arch(c, 8.4, Z, Z, 3.86, 26).difference(small_), .68, .5); f.plate(small_.difference(hole), .25, -.3, c=(.40, .27, .19)); f.plate(hole.difference(hole.buffer(-.16)).intersection(box(0, Z + .01, L, 40)), .34, .1)
    f.plate(hole, -.05, -.06, 'glass', (.03, .035, .04)); [f.plate(hole.intersection(box(c + o - .17, Z, c + o + .17, 40)), .3, -.05) for o in (-1.05, 1.05)]; [f.plate(hole.intersection(box(c + o - .03, Z, c + o + .03, 40)), .02, -.05, 'iron', GREEN) for o in (-1.9, -.5, 0, .5, 1.9)]; f.box(c - 4.7, c + 4.7, -.4, .74, Z - .06, Z + .12)
    d0, d1, e, T = -1.1, -2.9, -13.0, 26.6; v = np.array([(1.1, d0, Z), (L, d0, Z), (L, e, Z), (1.1, e, Z), (2.9, d1, T - .3), (L, d1, T - .3), (L, e, T - .3), (2.9, e, T - .3), (3.6, d1 - .8, T), (L, d1 - .8, T), (L, e, T), (3.6, e, T)])      # mansard of grey sheet, hipped to Rua da Assunção
    Q = lambda a, b, c, d: [[a, b, c], [a, c, d]]; f.put(v[[t for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11), (3, 2, 1, 0)) for t in Q(*q)]], 'zinc', ZINC); f.box(0, L, e, .1, Z - .3, Z, 'zinc', ZINC); f.box(.02, L, e, e + .3, -3, Z, 'stone', STONE)
    if n: [f.put(np.array([(x - .02, d0 + .02, Z), (x + .02, d0 + .02, Z), (x + .02, d1 + .05, T - .3), (x - .02, d1 + .05, T - .3), (x, d0 - .3, Z), (x, d1 - .3, T - .3)])[[[0, 1, 2], [0, 2, 3], [0, 4, 1], [3, 2, 5], [0, 3, 5], [0, 5, 4], [1, 4, 5], [1, 5, 2]]], 'zinc', ZINC) for x in np.arange(3.2, L, .62) if abs(x - c) > 4.4]
    for x in (1.9 + 1.6, 1.9 + 3.6, L - 5.4, L - 2.6): g = arch(x, 1.3, 19.3, 20.2, .32); h = arch(x, 1.0, 19.42, 20.15, .24); f.plate(g.difference(h), -.75, -2.6, 'stone', (.80, .80, .76)); f.plate(h, -1.0, -1.01, 'glass', (.03, .035, .04)); f.plate(h.intersection(box(x - .03, 19, x + .03, 21)), -.95, -1.0, 'iron', GREEN)
def build(near):
    global ARC; ARC = 14 if near else 7
    rows = {f['id']: f for f in json.loads((W / 'data/list.json').read_text())}; G = rows['689733366_ÁE']; b = Front(G['a'], G['b'], -4.6, near); bank(b)
    G = rows['96321689_ÁW']; s = Front(G['a'], G['b'], -2.0, near); s.corner = -1; store(s, (2, 3, 2), True, True); t = Front((-57.6, -253.33), G['a'], -2.0, near); t.corner = 1; store(t, (2, 2), False); return b.out + s.out + t.out
PICTURE = np.array([.583, .547, .473])      # mean of tex/ashlar_b.webp, linear: what has no picture gets the same tone as what has one
LOOK = dict(dark=('gate', .2), stone=('stone', .82), wood=('wood', .6), iron=('iron', .5), glass=('glass', .05), cloth=('cloth', .9), zinc=('zinc', .55), shop=('shop', .35))
def write(near):
    src = (R / 'parts/crucifixo/glb.py').read_text(); st = type(sys)('place'); st.H, st.R = W, R; sys.modules['place'] = st; g = dict(__name__='glb'); a = 'if smooth: q'; assert src.count(a) == 1; src = src.replace(a, 'if isinstance(smooth, np.ndarray): n = smooth[ok]\n        elif smooth: q'); exec(compile(src, 'glb.py', 'exec'), g); out, n = g['Glb'](), 0; P = build(near)
    if near: rooms = Image.open(R / 'parts/chiado/data/rooms.webp').convert('RGB'); rooms.save(W / 'tex/rooms_b.webp', quality=80); Image.new('RGB', (8, 8), (128, 128, 255)).save(W / 'tex/rooms_n.webp')
    for m, (name, rough) in LOOK.items():
        for smooth in (False, True):
            q = [p for p in P if p[0] == m and p[1] is smooth]
            if not q: continue
            T, U, C = (np.concatenate([p[i] for p in q]) for i in (2, 3, 4)); tex = None if not near else str(W / 'tex/ashlar') if m == 'stone' and not smooth else str(W / 'tex/rooms') if m == 'shop' else None
            if m == 'stone' and tex is None: C = C * PICTURE
            if m == 'shop' and not near: C = C * .05
            n += out.mesh(f'aurea_south_{"near" if near else "away"}_{name}{"_round" if smooth else ""}', T, C, f'aurea_south_{name}{"_round" if smooth else ""}', rough, U if tex else None, tex, smooth)
    q = [p for p in P if isinstance(p[1], np.ndarray)]; T, N, C = (np.concatenate([p[i] for p in q]) for i in (2, 1, 4)); n += out.mesh(f'aurea_south_{"near" if near else "away"}_stone_lions', T, C, 'aurea_south_stone_round', .82, None, None, N)
    f = W / ('hand.glb' if near else 'hand_far.glb'); out.save(f); print(f.name, n, 'triangles', round(f.stat().st_size / 1e6, 2), 'MB', len(out.J['meshes']), 'draws'); return P, n
if __name__ == '__main__':
    ashlar(); P, n = write(True); _, m = write(False); assert n < 260000 and m < 14000, (n, m); q = np.concatenate([p[2].reshape(-1, 3) for p in P]); print('box', q.min(0).round(1), q.max(0).round(1)); assert np.isfinite(q).all()
