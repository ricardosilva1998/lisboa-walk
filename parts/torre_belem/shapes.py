# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The carved vocabulary of the Torre de Belém on top of parts/carmo/kit.py: ropes, drilled fringe, watch turrets, shields, corbels, crosses, spheres.
Facade pieces are drawn as (o out, y to the right, z up); kit.stand / kit.out put them on their wall. L(near, far) picks the detail."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'carmo'))
from kit import *                                                                       # noqa: F401,F403
from kit import FAR, L
from mesh import fuse                                                                   # noqa: F401
from mathutils.geometry import delaunay_2d_cdt
T = math.tau; WALL = 6.4                                                                # metres of one sheet of 'wall'
WHITE, GREY, DARK = (1, 1, 1), (.80, .79, .77), (.60, .59, .57)
def times(a, b): return tuple(x * y for x, y in zip(a, (b,) * 3 if np.isscalar(b) else b))
def ring(c, r, n, z): return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for a in np.arange(n) * T / n]
def square(h, z, h2=None): h2 = h2 or h; return [(h, -h2, z), (h, h2, z), (-h, h2, z), (-h, -h2, z)]          # counterclockwise: the building lies on the left
def walk(path, step, closed):
    """Points every step along a line; its corners stay."""
    p = np.asarray(path, float); q = np.roll(p, -1, 0) if closed else p[1:]; res = []
    for a, b in zip(p, q): n = max(1, round(np.linalg.norm(b - a) / step)); res += [a + (b - a) * i / n for i in range(n)]
    if not closed: res.append(p[-1])
    return np.array(res)
def sides(p, closed):
    """Outward direction (right of the way we go) and the mitre factor at every point."""
    d = np.roll(p, -1, 0) - p if closed else np.diff(p, axis=0, append=p[-1:] * 2 - p[-2:-1]); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; e = np.roll(d, 1, 0)
    if not closed: e[0] = d[0]
    t = d + e; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; k = 1 / np.maximum((t * d).sum(1), .6); a = np.cross(t, (0, 0, 1.)); h = np.linalg.norm(a, axis=1); ok = np.flatnonzero(h > .15)
    if len(ok) < len(a): a = a[ok[np.abs(np.arange(len(a))[:, None] - ok[None]).argmin(1)]] if len(ok) else np.tile((1., 0, 0), (len(a), 1)); a = a - t * (a * t).sum(1)[:, None]      # upright stretch: keep the direction of the nearest leaning point
    a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; return t, a, k
def rope(m, path, r=.105, closed=False, mat='trim', tint=WHITE, fine=3, pitch=1.2, lobes=6, full=False, far=8):
    """Stone rope of six strands. path: 3D line with the building on its left; full: free all round (else the side in the wall is left out)."""
    p = np.asarray(path, float)
    if FAR:
        if closed and len(p) > far: p = p[::max(1, len(p) // far)]
        t, a, k = sides(p, closed); c = np.cross(a, t); n = len(p); w = [(-.1, -1), (.95, -.35), (.95, .45), (-.1, 1)]; v = [tuple(p[i] + r * (a[i] * k[i] * x + c[i] * y)) for i in range(n) for x, y in w]
        return m.add(v, [[i * 4 + j, i2 * 4 + j, i2 * 4 + j + 1, i * 4 + j + 1] for i in range(n - (not closed)) for i2 in [(i + 1) % n] for j in range(3)], mat, tint=times(tint, .86))
    p = walk(p, .105 * pitch / 1.2, closed); t, a, k = sides(p, closed); c = np.cross(a, t); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n, K = len(p), lobes * fine; turn = pitch if not closed else (s[-1] + np.linalg.norm(p[0] - p[-1])) / max(1, round(s[-1] / pitch))
    f = np.arange(K) * T / K; g = np.arange(K) % fine == 0; R = r * np.where(g, .80, 1.); w = f[None] - T * s[:, None] / turn; ca, sa = np.cos(w) * R, np.sin(w) * R
    v = p[:, None] + (a * k[:, None])[:, None] * ca[..., None] + c[:, None] * sa[..., None]; wear = np.interp(s, np.arange(0, s[-1] + 1, .45), RND.uniform(.86, 1.03, len(np.arange(0, s[-1] + 1, .45)))); R = R * wear[:, None] * (1 + .035 * np.sin(s[:, None] * 13 + 3 * f) * np.sin(s[:, None] * 5.1 + f)); worn = RND.random((n, K)) < .05; R = np.where(worn, R * .90, R); ca, sa = np.cos(w) * R, np.sin(w) * R
    if r > .09 and s[-1] > 5:                                         # carved clasps that hold the strands together (photos 36, 212)
        for q in range(int(RND.integers(8, 20)), n - 6, int(RND.integers(26, 38))): R[q:q + 3] = r * np.array([[1.16], [1.24], [1.14]]); ca[q:q + 3], sa[q:q + 3] = np.cos(f) * R[q:q + 3], np.sin(f) * R[q:q + 3]
    dirt = np.where(worn, .7, 1.) * np.where(g, .58, 1.)[None] * np.interp(s, np.arange(0, s[-1] + 1, .7), RND.uniform(.70, 1.05, len(np.arange(0, s[-1] + 1, .7))))[:, None] * (1 - .16 * np.clip(np.sin(w), 0, 1)) * (.92 + .1 * np.sin(s * 1.7 + 1)[:, None]); tt = np.clip(np.array(tint)[None, None] * dirt[..., None], 0, 1).reshape(-1, 3)
    uv = np.stack(np.broadcast_arrays(s[:, None] / 2.4, f[None] * r / 2.4), 2).reshape(-1, 2); faces = []
    for i in range(n - (not closed)):
        i2 = (i + 1) % n
        for j in range(K):
            if full or math.cos((w[i, j] + w[i, j] + T / K) / 2) > -.42: j2 = (j + 1) % K; faces.append([i * K + j, i2 * K + j, i2 * K + j2, i * K + j2])
    return m.add(v.reshape(-1, 3), faces, mat, True, tt.tolist(), uv.tolist())
def fringe(m, path, z, closed=False, unit=.2, mat='trim', tint=WHITE, o=.10, holes=True):
    """Drilled band with little worn points below it, as it hangs under every rope (photos 40, 196). z = its top edge."""
    if FAR: return
    p = walk([(x, y, z) for x, y, *_ in path], unit, closed); q = np.roll(p, -1, 0) if closed else p[1:]; g = np.random.default_rng(int(abs(p[0] @ (31, 17, 7)) * 10) + len(p))
    for a, b in zip(p, q):
        d = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.cross(d, (0, 0, 1.)); h = np.linalg.norm(b - a); P = lambda y, dz, out: tuple(a + d * y + n * out + np.array((0, 0, dz))); j = lambda s: g.normal(0, s); k = g.choice((.12, .55, .85, 1.), p=(.08, .17, .35, .40)); e = h * g.uniform(.38, .62); w = h * g.uniform(.10, .20)      # how much of the point is left; its tip is blunt
        m.add([P(0, 0, .02), P(h, 0, .02), P(h, 0, o), P(0, 0, o), P(0, -.075 + j(.005), o), P(h, -.075 + j(.005), o), P(0, -.10, .012), P(h, -.10, .012), P(e - w, -.10 - .085 * k, o * .80), P(e + w, -.10 - .085 * k + j(.006), o * .80), P(e, -.105 - .085 * k, 0)],
              [[3, 2, 1, 0], [4, 8, 9, 5, 2, 3], [4, 6, 8], [9, 7, 5], [6, 10, 8], [8, 10, 9], [9, 10, 7]], mat, True, times(tint, g.uniform(.72, 1.)))
        if holes: w = np.arange(6) * T / 6; r_ = g.uniform(.012, .021); m.add([P(e + r_ * math.cos(x), -.042 + r_ * math.sin(x), o + .002) for x in w], [list(range(6))], mat, tint=times(tint, g.uniform(.18, .5)))
def corbel(m, y, w, z0, z1, p, mat='trim', tint=WHITE, o=0., fine=False):
    """Two thick worn steps one above the other (photos 36, 170, 176); fine: broken edges and pits for those close to the eye."""
    h = z1 - z0
    if FAR: run(m, [(o + p * a, z0 + h * b) for a, b in [(0, 0), (.55, .06), (.58, .42), (.98, .58), (1, 1)]], y - w / 2, y + w / 2, mat, tint, 1e9); return
    f = [(.02, 0), (.40, .005), (.54, .05), (.60, .14), (.60, .34), (.54, .42), (.47, .465), (.58, .50), (.80, .525), (.94, .59), (1, .69), (1, .90), (.98, 1.)]; g = np.random.default_rng(int(abs(y * 97 + z0 * 31 + p * 13 + len(m.v)) * 10)); cols = [-1, -.86, -.3, .3, .86, 1]
    if fine: f = [q for a, b in zip(f, f[1:]) for q in (a, tuple((np.array(a) + b) / 2))] + f[-1:]; cols = [-1, -.9, -.65, -.4, -.13, .13, .4, .65, .9, 1]
    ph = g.uniform(0, T, (4, 2)); amp = .016 if fine else .009; K, v, t = len(cols), [], []
    for a, b in f:
        for c in cols:
            x, zz = c * w / 2, h * b; q = sum(math.sin(k * x * 9 + ph[i, 0]) * math.sin(k * zz * 7 + ph[i, 1]) for i, k in enumerate((1, 2.1, 4.3, 7.7))) / 2; pit = g.uniform(.4, 1.4) * amp * (g.random() < (.22 if fine else .08)); e = abs(c) == 1; edge = (.018 + (g.uniform(0, .034) if fine else g.uniform(0, .014))) * e
            v.append((max(o, o + p * a + amp * q - pit - edge), y + x * (.88 if b < .48 else 1) + amp * .5 * q, z0 + zz + (.012 * e if b == 0 else 0))); t.append(times(tint, (.62 if .40 < b < .53 else 1.) * (.90 + .10 * q) * (1 - 14 * pit)))
    n = len(f); s = len(v); back = [(o, v[i * K + c][1], v[i * K + c][2]) for c in (0, K - 1) for i in range(n)]; faces = [[i * K + c, i * K + c + 1, i * K + K + c + 1, i * K + K + c] for i in range(n - 1) for c in range(K - 1)] + [[s + i, i * K, i * K + K, s + i + 1] for i in range(n - 1)] + [[i * K + K - 1, s + n + i, s + n + i + 1, i * K + 2 * K - 1] for i in range(n - 1)] + [[s, s + n, K - 1] + list(range(K - 2, -1, -1))]
    m.add(v + back, faces, mat, True, t + [times(tint, .8)] * (2 * n))
def skin(m, F, y0, y1, z0, z1, holes, ny, nz, mat='wall', tint=None, S=WALL, depth=.25, back='dark', reveal=None):
    """Curved wall with real openings: F(y, z, inwards) bends the flat drawing."""
    ys, zs = np.linspace(y0, y1, ny + 1), np.linspace(z0, z1, nz + 1); box_ = [(min(p[0] for p in h) - .05, max(p[0] for p in h) + .05, min(p[1] for p in h) - .04, max(p[1] for p in h) + .04) for h in holes]
    holes = [[tuple(np.array(a) + (np.array(b) - a) * i / k) for a, b in zip(ccw(h), ccw(h)[1:] + ccw(h)[:1]) for k in [max(1, math.ceil(math.dist(a, b) / .13))] for i in range(k)] for h in holes]      # short edges: the wall stays round beside a hole
    pts = [(y, z) for y in ys for z in zs if y in (y0, y1) or z in (z0, z1) or not any(a < y < b and c < z < d for a, b, c, d in box_)]; faces = []
    for h in holes: h = ccw(h); faces.append(list(range(len(pts), len(pts) + len(h)))); pts += h
    v, _, f, _, _, of = delaunay_2d_cdt([Vector(p) for p in pts], [], faces, 0, 1e-5); co = np.array([tuple(q) for q in v]); keep = [list(a) for a in f]
    def within(x, h):
        r = False
        for a, b in zip(h, h[1:] + h[:1]): r ^= ((a[1] > x[1]) != (b[1] > x[1])) and x[0] < (b[0] - a[0]) * (x[1] - a[1]) / (b[1] - a[1]) + a[0]
        return r
    keep = [a for a in keep if not any(within(co[a].mean(0), h) for h in holes)]
    keep = [a if (v[a[1]] - v[a[0]]).cross(v[a[2]] - v[a[0]]) > 0 else a[::-1] for a in keep]
    m.add([F(p[0], p[1], 0) for p in v], keep, mat, True, [tint(p[0], p[1]) for p in v] if tint else WHITE, [(p[0] / S, p[1] / S) for p in v])
    for h in holes:
        h = ccw(h)[::-1]; n = len(h); m.add([F(a, b, depth) for a, b in h] + [F(a, b, 0) for a, b in h], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], reveal or 'trim', tint=GREY); m.add([F(a, b, depth) for a, b in h[::-1]], [list(range(n))], back)
from mathutils import Vector                                                             # noqa: E402
def melon(m, c, R, z0, H, n, cut=.6, mat='crust', tint=WHITE, lobe=.17):
    """Ribbed dome of n round lobes, cut off where the collar sits."""
    rib = [RND.uniform(.52, .98) for _ in range(n)] if not FAR else [.8] * n; k, r = L(5, 2), L(11, 4); w = np.arange(n * k) * T / (n * k); x = (np.arange(n * k) % k) / k * 2 - 1; q = 1 - lobe * (1 - np.sqrt(np.clip(1 - x * x, 0, 1))); v, t = [], []
    for i in range(r + 1):
        h = i / r; rad = R * (1 - (1 - cut ** 2.7) * h ** 2.7) ** (1 / 2.7)
        for l, a, b, xx in zip(np.arange(n * k) // k, w, np.broadcast_to(q, w.shape), x): v.append((c[0] + rad * b * math.cos(a), c[1] + rad * b * math.sin(a), z0 + H * h)); g = (L(.30, .45) if xx == -1 else rib[l]) * (1 - .30 * h); t.append(times(tint, g))
    N = len(w); v = [v[i * N + j % N] for i in range(r + 1) for j in range(N + 1)]; t = [t[i * N + j % N] for i in range(r + 1) for j in range(N + 1)]; N += 1; return m.add(v, [[i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j] for i in range(r) for j in range(N - 1)], L('cone', mat), True, t, [(j * T * R / N / L(WALL, 2.4) * L(.6, 1) + R, i * H * 1.3 / r / L(WALL, 2.4) * L(.72, 1)) for i in range(r + 1) for j in range(N)])
def finial(m, c, z, k, kind, tint=GREY, mat='crust'):
    """Collar and knob above a dome. 'four': two rolls, faceted cone, four balls and one (photo 40); 'one': rolls and a ball (top turrets); 'crown': carved capital (low tower turrets)."""
    n = L(14, 6); C = (*c, z)
    lathe(m, [(k * a, k * b) for a, b in (L([(.62, -.05), (.42, -.01), (.40, .05), (.56, .08), (.64, .14), (.66, .21), (.62, .29), (.50, .33), (.44, .35), (.50, .39), (.50, .46), (.44, .50), (.46, .54), (.47, .58), (.44, .62), (.10, .64)], [(.55, -.05), (.67, .18), (.45, .50)]) if kind != 'one' else L([(.46, -.04), (.30, 0), (.30, .05), (.40, .09), (.42, .16), (.38, .23), (.28, .26), (.26, .34), (.34, .40), (.34, .46), (.30, .5)], [(.4, -.04), (.42, .16), (.3, .5)]))], C, mat, n, tint)
    if kind == 'one':
        lathe(m, [(k * a, k * b) for a, b in L([(.30, .5), (.24, .62), (.33, .74), (.33, .82), (.20, .92), (.15, 1.10), (.12, 1.18), (.20, 1.26), (.24, 1.36), (.20, 1.48), (.10, 1.54), (.10, 1.62), (.17, 1.68), (.19, 1.78), (.13, 1.90), (.0, 1.95)], [(.30, .5), (.2, .9), (.13, 1.15), (.24, 1.36), (.1, 1.58), (.18, 1.78), (0, 1.95)])], C, mat, L(12, 5), tint); return
    loft(m, *c, [(k * a, k * b) for a, b in L([(.44, .56), (.40, .64), (.24, .90), (.27, .92), (.27, .97), (.20, .99), (.17, 1.02), (.15, 1.16)], [(.46, .5), (.16, 1.1)])], z, L(8, 5), .5, mat, tint)
    if kind == 'four':
        for i in range(4): a = (i + .5) * T / 4; ball(m, (c[0] + k * .22 * math.cos(a), c[1] + k * .22 * math.sin(a), z + k * 1.34), k * .205, mat, L(18, 5), L(13, 4), tint)
        lathe(m, [(k * a, k * b) for a, b in L([(.12, 1.1), (.12, 1.5), (.15, 1.56), (.11, 1.64), (.11, 1.74), (.19, 1.80), (.215, 1.92), (.19, 2.04), (.10, 2.13), (.05, 2.20), (0, 2.22)], [(.12, 1.1), (.11, 1.7), (.215, 1.92), (0, 2.2)])], C, mat, L(18, 5), tint)
    else:
        lathe(m, [(k * a, k * b) for a, b in L([(.16, 1.1), (.24, 1.16), (.22, 1.26), (.19, 1.34), (.30, 1.44), (.34, 1.62), (.30, 1.72), (.18, 1.76), (.20, 1.88), (.10, 1.98), (0, 2.0)], [(.16, 1.1), (.34, 1.6), (0, 1.95)])], C, mat, L(10, 5), tint)
        if not FAR: [leaf(m, c[0] + k * .20 * math.cos(a), c[1] + k * .20 * math.sin(a), z + k * 1.30, a, k * 1.35, mat, tint) for a in np.arange(6) * T / 6]
def melt(m, t, voxel, faces, tint):
    f = fuse(t, voxel, faces, .75); f.t = [times(q, tint) for q in f.t]; m.join(f)
def beast(m, c, deg, z, k=1., tint=GREY, faces=3000):
    """Worn head with a mane that carries a turret (photos 170, 191)."""
    w = math.radians(deg); P = lambda o, y, h: (c[0] + k * (o * math.cos(w) - y * math.sin(w)), c[1] + k * (o * math.sin(w) + y * math.cos(w)), z + k * h)
    if FAR: ball(m, P(.12, 0, 0), k * .26, 'trim', 5, 4, tint); return
    t = Mesh(); B = lambda o, y, h, r: ball(t, P(o, y, h), k * r, 'trim', 10, 8)
    for q in ((.02, 0, .08, .27), (.14, 0, .06, .22), (.20, 0, -.10, .16), (.05, 0, -.22, .20), (.02, 0, -.42, .17), (-.02, 0, -.62, .11)): B(*q)
    for s in (-1, 1):
        for q in ((.29, .085, -.060, .072), (.33, .050, -.130, .048), (.10, .235, .10, .060)): B(q[0], s * q[1], *q[2:])                  # cheeks, lip, ears
        tube(t, [P(.375, s * .025, .070), P(.36, s * .09, .110), P(.27, s * .165, .075)], [k * .032, k * .042, k * .026], 'trim', 7, True); B(.325, s * .085, .040, .030)              # brow and eye
        for i, a in enumerate((.95, 1.35, 1.75, 2.15)): tube(t, [P((.27 - .02 * j) * math.cos(a + .10 * math.sin(2.2 * j + i)) * (1 if j < 4 else .75), s * (.27 - .02 * j) * math.sin(a + .10 * math.sin(2.2 * j + i)) * (1 if j < 4 else .75), .27 - .13 * j) for j in range(6)], [k * r for r in (.040, .058, .060, .056, .046, .026)], 'trim', 7, True)      # locks down both sides
    [tube(t, [P(.10, y, .30), P(.24, y * 1.1, .27), P(.33, y * 1.2, .18)], [k * .040, k * .046, k * .030], 'trim', 7, True) for y in (-.11, -.035, .04, .115)]      # hair over the forehead
    tube(t, [P(.34, 0, .10), P(.40, 0, -.01), P(.405, 0, -.055)], [k * .030, k * .042, k * .055], 'trim', 8, True); tube(t, [P(.24, -.07, -.215), P(.34, 0, -.215), P(.24, .07, -.215)], k * .036, 'trim', 7, True); [tube(t, [P(.20, y, -.25), P(.17, y * 1.1, -.36), P(.10, y, -.46)], [k * .032, k * .034, k * .018], 'trim', 6, True) for y in (-.08, 0, .08)]      # nose, jaw, beard
    melt(m, t, .0135 * k, faces, tint)
def spout(m, c, deg, z, k=1., tint=GREY):
    """Small animal that leans out at the height of a rope and spits the rain (photos 170, 191)."""
    if FAR: return
    w = math.radians(deg); P = lambda o, y, h: (c[0] + k * (o * math.cos(w) - y * math.sin(w)), c[1] + k * (o * math.sin(w) + y * math.cos(w)), z + k * h); t = Mesh(); tube(t, [P(-.15, 0, -.06), P(.12, 0, -.02), P(.28, 0, .04)], [k * .13, k * .12, k * .10], 'trim', 9, True); ball(t, P(.38, 0, .06), k * .125, 'trim', 10, 8)
    tube(t, [P(.42, 0, .06), P(.60, 0, .03)], [k * .085, k * .062], 'trim', 8, True); tube(t, [P(.42, 0, -.05), P(.56, 0, -.075)], [k * .05, k * .036], 'trim', 7, True)
    for s in (-1, 1): ball(t, P(.36, s * .10, .16), k * .045, 'trim', 6, 5); ball(t, P(.47, s * .055, .125), k * .028, 'trim', 6, 5); tube(t, [P(.10, s * .10, -.05), P(.22, s * .13, -.12), P(.30, s * .10, -.16)], [k * .05, k * .045, k * .03], 'trim', 6, True)
    melt(m, t, .017 * k, 800, tint)
def turret(m, c, foot, lv, R, deg, kind='four', lobes=16, tall=(), low=(), shutters=True, beast_=True, half=None, fine=3, tint=WHITE, streak=.6):
    """Round watch turret. lv: heights (tip is where the finial ends). foot: the wall corner the cone runs down to; deg: where it looks."""
    w0 = math.radians(deg); n = L(36, 10); C = np.array(c, float); D = np.array(foot, float) - C; zr, zf = lv['rope'], lv['dome']; end = lv['end']; low_ = lambda z: np.clip((zr - z) / (zr - end), 0, 1) ** 1.1
    at = lambda z: tuple(C + D * low_(z)); rr = np.random.default_rng(int(abs(c[0] * 31 + c[1] * 17 + zf * 5)) + 5); ph = rr.uniform(0, T, 4)
    def shade(y, z):
        a = y / R; s = min(1, max(0, 2.4 * (.5 * math.sin(a * 5 + ph[0]) + .5 * math.sin(a * 11 + ph[1] + .3 * z) + .4 * math.sin(a * 23 + ph[2]) - .45))) * (.35 + .65 * min(1, max(0, (z - zr) / (zf - zr)))); return times(tint, .95 - streak * s)
    F = lambda y, z, d: (C[0] + (R - d) * math.cos(w0 + y / R), C[1] + (R - d) * math.sin(w0 + y / R), z); holes, red = [], []
    wz = lv['win']; hw = .19 * R / 1.38 + .02
    for a in tall: y = math.radians(a - deg); y = (y + math.pi) % T - math.pi; holes.append([(y * R - hw, wz[0]), (y * R + hw, wz[0]), (y * R + hw, wz[1]), (y * R - hw, wz[1])])
    half_t = math.pi * R
    if FAR:
        first = len(m.v); lathe(m, [(R, zr - .02), (R, zf + .02)], (*c, 0), 'crust', n, times(tint, 1.05))
        for i in range(first, len(m.v)): m.t[i] = times(m.t[i], shade(R * (math.atan2(m.v[i][1] - c[1], m.v[i][0] - c[0]) - w0), m.v[i][2])[0] / tint[0])      # the same streaks as near
        for h in holes: m.add([F(a, b, -.03) for a, b in h], [[0, 1, 2, 3]], 'dark')
    else:
        N = 10; tr = lv['tri']; b = .26 * R / 1.38 + .02
        for i in range(N): y = (i + .5) / N * T * R - half_t; holes.append([(y - b, tr), (y + b, tr), (y + .03, tr + .55 * R / 1.38 + .05), (y - .03, tr + .55 * R / 1.38 + .05)])
        for a in low: y = math.radians(a - deg); y = ((y + math.pi) % T - math.pi) * R; holes.append([(y - .17, wz[0] - .72), (y + .17, wz[0] - .72), (y + .17, wz[0] - .42), (y - .17, wz[0] - .42)])
        skin(m, F, -half_t, half_t, zr - .02, zf + .02, holes, n, 7, 'wall', shade, back='dark')
        if shutters:
            for h in holes[:len(tall)]:
                if rr.random() < .4: continue                          # open: dark inside (photos 104, 172)
                m.add([F(a, b, .12) for a, b in h], [[0, 1, 2, 3]], 'timber', tint=times((1.25, 1.5, 1.7), rr.uniform(.4, .6))); a, b = h[0], h[2]; [m.add([F(a[0] + (b[0] - a[0]) * t + e, z_, .117) for e, z_ in ((-.006, a[1]), (.006, a[1]), (.006, b[1]), (-.006, b[1]))], [[0, 1, 2, 3]], 'dark') for t in (.25, .5, .75)]
    rope(m, ring(c, R + (.06 if kind != 'one' else .02), L(40, 8), zf + .02), (.085 * R / 1.38 + .02) * (1 if kind != 'one' else .7), True, 'crust', times(tint, .9), fine); fringe(m, ring(c, R + .0, L(36, 8), 0), zf - .06, True, .17, 'crust', times(tint, .92))
    k = R / 1.38; ST = 'crust' if FAR or tint[0] < .7 else 'trim'; H = lv['top'] - zf - .08; melon(m, c, R * 1.0, zf + .08, H, L(lobes, 13), .46 if kind != 'one' else .34, 'crust', times(tint, .62), .17 if kind != 'one' else .09); fk = dict(four=2.22, one=1.95, crown=2.0)[kind]; finial(m, c, lv['top'], (lv['tip'] - lv['top']) / fk, kind, times(tint, .92), ST)
    levels = [zr] + lv['ropes']; rad = np.linspace(1.04, lv.get('small', .40), len(levels)) * R                          # the cone below: rings and hollow steps
    for i, (z, r) in enumerate(zip(levels, rad)):
        cz = at(z); rope(m, ring(cz, r + .02, L(36, 8), z), (.135 if i else .13) * (k * .6 + .4), True, 'trim', tint, fine); fringe(m, ring(cz, r - .04, 30, 0), z - .11, True, .17, tint=tint)
        z2, r2 = (levels[i + 1], rad[i + 1]) if i + 1 < len(levels) else (end, .16 * R); prof = [(1, 0), (.98, .22), (.90, .30), (.90, .42), (.62, .72), (.55, .80), (.44, .93), (.44, 1)] if not FAR else [(1, 0), (.85, .4), (.3, 1)]; q, N2 = [], L(28, 8); last = i + 1 == len(levels)
        for a, h in prof: zz = z + (z2 - z) * h; cc = at(zz); rq = r2 * .95 + (r * .97 - r2 * .95) * (a - prof[-1][0]) / (1 - prof[-1][0]); q += [(cc[0] + rq * (1 + e) * math.cos(x), cc[1] + rq * (1 + e) * math.sin(x), zz) for j, x in enumerate(np.arange(N2 + 1) * T / N2) for e in [(.055 if j % 2 else -.055) if not FAR and last and .2 < h < .9 else 0]]
        K = N2 + 1; m.add(q, [[a * K + j, (a + 1) * K + j, (a + 1) * K + j + 1, a * K + j + 1] for a in range(len(prof) - 1) for j in range(N2)] + ([[(len(prof) - 1) * K + j for j in range(N2)][::-1]] if last else []), 'trim' if FAR or last else 'cone', True, times(tint, .95), None if FAR else [(j / N2 * T * R * .8 / WALL + .37 * i, p_[2] / WALL) for a in range(len(prof)) for j, p_ in enumerate(q[a * K:a * K + K])])
    if beast_: e = at(end); w = math.atan2(-D[1], -D[0]); beast(m, (e[0] + .12 * math.cos(w), e[1] + .12 * math.sin(w)), math.degrees(w), end - .08, 1.3 * k, tint, 1600 if kind == 'crown' else 3000)
# ---------- shields with the cross of the Order of Christ (photo 196); metres from the middle of the cross
SHIELD = [(0, -.96), (.25, -.90), (.42, -.77), (.53, -.57), (.575, -.36), (.548, -.1), (.53, .05), (.55, .2), (.575, .33), (.568, .55), (.585, .78)]
CROSS = [(0, -.80), (.30, -.86), (.145, -.60), (.145, -.15), (.28, -.15), (.53, -.33), (.50, -.02), (.53, .28), (.28, .12), (.145, .12), (.145, .43), (.31, .755), (0, .725)]
def shield(m, y, zc, k=1., half=0, tint=WHITE, o=0., mat='trim'):
    """Low, worn relief on the same stone as the wall (photos 40, 196, 198): the front takes its blocks and stains from the weather sheet."""
    s = [-1, 1] if not half else [half]; S = SHIELD if not FAR else [SHIELD[i] for i in (0, 2, 4, 10)]
    def line(P):
        r = [(y + k * a, zc + k * b) for a, b in P]; l = [(y - k * a, zc + k * b) for a, b in P[::-1]]
        return (r + [p for p in l if abs(p[0] - y) > 1e-6]) if not half else r + ([(y, zc + k * P[-1][1])] if P[-1][0] else []) if half > 0 else l + ([(y, zc + k * P[-1][1])] if P[-1][0] else [])
    P = ccw(line(S)); prism(m, P, o, o + .11, mat, L(.022, 0), times(tint, .74), front=False); m.add(m.v[-len(P):], [list(range(len(P)))], 'wall', tint=times(tint, L(.40, .86)))
    if FAR:
        for a, b, c, d in ((-.17, .17, -.8, .7), (-.5, -.17, -.17, .13), (.17, .5, -.17, .13)):
            if half and (a + b) * half < 0: continue
            if half: a, b = (max(0, a), b) if half > 0 else (a, min(0, b))
            m.add([(o + .13, y + a, zc + c), (o + .13, y + b, zc + c), (o + .13, y + b, zc + d), (o + .13, y + a, zc + d)], [[0, 1, 2, 3]], 'wall', tint=tint)
        return
    q = np.array([(0, *p) for p in ccw(line(CROSS))]); q = walk(q, .13, True)[:, 1:]; free = np.abs(q[:, 0] - y) > .02; q[free] += RND.normal(0, .0075, (int(free.sum()), 2)); c = [tuple(p) for p in q]; n = len(c); wide = inset(c, -.024)
    pane(m, c, [], o + .162, 'wall', times(tint, 1.08)); m.add([(o + .107, *p) for p in wide] + [(o + .162, *p) for p in c], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], mat, True, [times(tint, .45)] * n + [times(tint, .9)] * n)
def merlon(m, y, z0, z1, k=1., depth=.7, half=0, tint=WHITE):
    """Battlement block with a shield in front that hangs below its foot."""
    w = 1.17 * k; a, b = (y - w / 2, y + w / 2) if not half else (y, y + w / 2) if half > 0 else (y - w / 2, y); t = times(tint, RND.uniform(.86, 1.04) if not FAR else .95); black = RND.uniform(.25, .7) if not FAR else .5; j = lambda: RND.uniform(-.018, .018) if not FAR else 0
    zs = L([z0 - .02, z1 - .42 * k, z1 - .16 * k, z1], [z0 - .02, z1]); n = len(zs); e = [0] * (n - 1) + [L(.03, 0)]; v = [(o - (.02 if i == n - 1 and q else 0) * (o > 0), y_ + q * e[i], z + (j() if i == n - 1 else 0)) for i, z in enumerate(zs) for o, y_, q in ((.01, a, 1), (.01, b, -1), (-depth, b, -1), (-depth, a, 1))]; top = [times(t, 1 - black * min(1, max(0, (z - z1 + .42 * k) / (.34 * k)))) for z in zs for _ in range(4)]
    m.add(v, [[4 * i + j_, 4 * i + (j_ + 1) % 4, 4 * i + 4 + (j_ + 1) % 4, 4 * i + 4 + j_] for i in range(n - 1) for j_ in (1, 2, 3)] + [[4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]], 'trim', tint=top); m.add(v, [[4 * i, 4 * i + 1, 4 * i + 5, 4 * i + 4] for i in range(n - 1)], 'wall', tint=t); shield(m, y, z1 - .78 * k, k, half, t)      # its black top edge: weather sheet
def spike(m, y, z0, z1, w=.34, d=.32, o=-.20, tint=(.97, .95, .91)):
    """Small battlement with a four-sided cap."""
    tint = times(tint, RND.uniform(.72, 1.) if not FAR else .88); zc = z1 - .40; box(m, o - d / 2, o + d / 2, y - w / 2, y + w / 2, z0 - .02, zc, 'trim', L(.03, 0), True, tint); e = .06; v = [(o + a * (d / 2 + e), y + b * (w / 2 + e), z) for z in (zc, zc + .06) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(o, y, z1)]
    m.add(v, [[3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 8], [5, 6, 8], [6, 7, 8], [7, 4, 8]], 'trim', tint=times(tint, .74))
def post(m, o, y, z0, z1, r, mat='trim', tint=WHITE, eng=None):
    """Slim column with moulded foot and capital."""
    h = z1 - z0; k = r / .09
    lathe(m, [(a * k, b) for a, b in L([(.15, 0), (.15, .07 * k), (.12, .10 * k), (.13, .14 * k), (.09, .18 * k), (.085, h - .27 * k), (.12, h - .25 * k), (.12, h - .21 * k), (.09, h - .19 * k), (.13, h - .10 * k), (.17, h - .06 * k), (.17, h)], [(.12, 0), (.09, .15), (.09, h - .2), (.16, h)])], (o, y, z0), mat, L(10, 5), tint)
def grime(m, start, k=.5):
    """Black growth in patches on carved stone, by place (photos 176, 186)."""
    if FAR or len(m.v) <= start: return
    o, y, z = np.array(m.v[start:], float).T; q = np.sin(y * 5.3 + 2 * np.sin(z * 3.1)) * np.sin(z * 6.7 + y * 2.3 + o * 4) + .6 * np.sin(y * 17 + z * 11) * np.sin(o * 13 + z * 5); a = np.clip(q * 1.2 + .1, 0, 1)
    m.t[start:] = [times(t, 1 - k * float(x)) for t, x in zip(m.t[start:], a)]
def pattee(cy, cz, r, n=4):
    """The four gaps between the arms of a cross in a circle, as holes."""
    res = []
    for q in range(4):
        a0 = q * T / 4; arc_ = [a0 + x for x in np.linspace(.36, T / 4 - .36, n)]; p = [(.13, .13)] + [(r * math.cos(x - a0), r * math.sin(x - a0)) for x in arc_]; c, s = math.cos(a0), math.sin(a0); p[0] = (r * .18, r * .18); p.insert(1, (r * .55, r * .17)); p.append((r * .17, r * .55)); res.append([(cy + a * c - b * s, cz + a * s + b * c) for a, b in p])
    return res
def round_(c, w, z0, zs, n=None, g=0.): return ogive(c, w, z0, zs, zs + w / 2, n or L(9, 4), g)
def light(m, c, w, z0, zs, prof=((0, 0), (-.10, -.05), (-.30, -.05)), fill='glass', bars=True, tint=WHITE, sill=.10):
    """Round-headed window: moulded jamb, glass and a wooden cross in it; returns the hole."""
    h = opening(m, c, w, z0, zs, zs + w / 2, list(prof), 'trim', fill, sill, tint)
    if bars and not FAR: o = prof[-1][0]; r = w / 2 + prof[-1][1]; box(m, o, o + .04, c - .025, c + .025, z0, zs + r - .01, 'timber'); box(m, o, o + .04, c - r, c + r, z0, z0 + .07, 'timber'); sweep(m, arch(c, 2 * r, zs, zs + r, 8, -.05), [(0, o), (.06, o), (.06, o + .05), (0, o + .05)], 'timber')
    return h
def bunch(m, c, r, h, tint=WHITE, faces=1500, seed=1, up=1):
    """Round clump of carved leaves: rows of curled lobes melted into one skin (photos 36, 185)."""
    if FAR: ball(m, (c[0], c[1], c[2] + h / 2), (r, r, h * .6), 'trim', 6, 4, times(tint, .8)); return
    g = np.random.default_rng(seed); t = Mesh(); lathe(t, [(.02, -.02), (r * .55, 0), (r * .72, h * .5), (r * .55, h), (.02, h + .02)], c, 'trim', 10)
    for j, (z, q, n) in enumerate(((.12, .62, 6), (.40, .86, 7), (.70, .92, 7), (.95, .70, 6))):
        for i in range(n):
            a = (i + .5 * (j % 2)) * T / n; e = np.array((math.cos(a), math.sin(a), 0)); p = np.array(c, float) + e * r * q * .72 + (0, 0, h * z * up + (0 if up > 0 else h)); k = r * g.uniform(.17, .25)
            tube(t, [p - e * r * .15 + (0, 0, -h * .16 * up), p + e * r * .16, p + e * r * .30 + (0, 0, h * .10 * up)], [k * .8, k, k * .6], 'trim', 6, True); [ball(t, tuple(p + e * r * .30 + np.array((-math.sin(a), math.cos(a), 0)) * s * k * .9 + (0, 0, h * .10 * up)), k * .55, 'trim', 6, 5) for s in (-1, 1)]
    f = fuse(t, max(.010, r * .055), faces, .8); f.t = [times(q, tint) for q in f.t]; m.join(f)
def palmette(m, o, y, z, h, tint=WHITE, faces=1500, turn=0., seed=1):
    """Open stone leaf of a crown: stem and fronds that part and curl forwards (photo 186)."""
    g = np.random.default_rng(seed); t = Mesh(); tube(t, [(o, y, z - .03), (o + .02, y, z + .35 * h)], [.13 * h, .09 * h], 'trim', 8, True)
    for i, a in enumerate(np.linspace(-1.75, 1.75, 7)):
        l = h * (1 - .20 * abs(a)) * g.uniform(.93, 1.04); b = z + h * (.16 + .16 * (1 - abs(a) / 1.75)); P = lambda s, da=0., r=0.: (o + .16 * h * s ** 2 + r, y + .62 * l * s * math.sin(a * (.75 + .35 * s) + da), b + .74 * l * s * math.cos(a * (.75 + .35 * s) + da) * (1 if abs(a) < 1.2 else 1.25))
        tube(t, [P(0), P(.35), P(.7), P(.95), P(.88, .22 if a > 0 else -.22, .09 * h)], [.055 * h, .070 * h, .080 * h, .045 * h, .022 * h], 'trim', 7, True, up=(1, 0, 0), flat=.55)
        [ball(t, P(.70, e * .15, 0), (.035 * h, .05 * h, .05 * h), 'trim', 6, 5) for e in (-1, 1)]
    c, s = math.cos(turn), math.sin(turn); t.v = [(o + (a - o) * c - (b - y) * s, y + (a - o) * s + (b - y) * c, d) for a, b, d in t.v]; f = fuse(t, .012 * h / .5, faces, .6); f.t = [times(q, tint) for q in f.t]; m.join(f)
def scales(m, a, b, top, rows, n, tint=WHITE, lift=.05):
    """Rows of round stone tiles on a roof slope from the eaves a-b up to one point (photos 104, 173)."""
    a, b, top = [np.array(q, float) for q in (a, b, top)]; N = np.cross(b - a, top - a); N /= np.linalg.norm(N); P = lambda s, t, u: tuple((a + (b - a) * s) * (1 - t) + top * t + N * u)
    for i in range(rows)[::-1]:
        t0, t1 = i / rows * .93, min(.96, (i + 1.5) / rows * .93); k = max(2, round(n * (1 - t0) + .5)); d = (t1 - t0) * .42
        for j in range(k):
            q = times(tint, RND.uniform(.55, 1.)); s0, s1 = j / k, (j + 1) / k; w = s1 - s0; e = [(s0, t0 + d), (s0 + .22 * w, t0 + .22 * d), (s0 + .5 * w, t0), (s1 - .22 * w, t0 + .22 * d), (s1, t0 + d)]; v = [P(s, t, lift * (1 + .5 * (x in (1, 2, 3)))) for x, (s, t) in enumerate(e)] + [P(s1, t1, .012), P(s0, t1, .012)] + [P(s, t, 0) for s, t in e]
            m.add(v, [[0, 1, 2, 3, 4, 5, 6]] + [[7 + x, 8 + x, x + 1, x] for x in range(4)], 'trim', tint=q)
def sphere(m, c, r, tint=WHITE):
    """Armillary sphere: open rings round an axis."""
    if FAR: ball(m, c, r, 'trim', 6, 5, times(tint, .75)); return
    c = np.array(c, float); ball(m, c, r * .30, 'trim', 8, 6, times(tint, .35))
    def hoop(ax, off, rr, w): ax = np.array(ax, float) / np.linalg.norm(ax); u = np.cross(ax, (0.3, 1, .1)); u /= np.linalg.norm(u); v = np.cross(ax, u); q = [c + ax * off + rr * (u * math.cos(a) + v * math.sin(a)) for a in np.arange(19) * T / 18]; R_ = [[tuple(p + ax * a - (p - c - ax * off) * b) for p in q] for a, b in ((-w, .03), (-w * .7, 0), (w * .7, 0), (w, .03), (w, .24), (-w, .24))]; [strip(m, R_[i], R_[(i + 1) % 6], 'trim', i == 1, tint) for i in range(6)]
    for off in (-.5, 0, .5): hoop((0, 0, 1), off * r, r * math.sqrt(1 - off * off), .115 * r)
    for a in (0, 60, 120): hoop((math.cos(math.radians(a)), math.sin(math.radians(a)), 0), 0, r * 1.01, .11 * r)
    hoop((.35, .3, .88), 0, r * 1.03, .17 * r); lathe(m, [(.10 * r, -1.25 * r), (.16 * r, -1.05 * r), (.3 * r, -.98 * r), (.12 * r, -.9 * r), (0, -.88 * r)], tuple(c), 'trim', 8, tint); lathe(m, [(.25 * r, .92 * r), (.2 * r, 1.05 * r), (.0, 1.2 * r)], tuple(c), 'trim', 8, tint)
