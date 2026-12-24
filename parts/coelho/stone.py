# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The white limestone of the monument to Eduardo Coelho: base, foot, shaft, capital. Frame and heights: model.py; measured with the fitted cameras of photos 1225, 1224 and 1221 (2 px apart).
Each face is the same: one quarter (the front, -y) is carved and turned three times on a grid that is symmetric about the axis."""
import numpy as np
from people import sdf
F4, V, unit = np.float32, sdf.V, sdf.unit

def sd2(x, y, p):
    """Signed distance in the plane to the closed outline p."""
    p = np.asarray(p, float); d = np.full(np.broadcast_shapes(x.shape, y.shape), 9., F4); ins = np.zeros(d.shape, bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        e = b - a; u, v = x - F4(a[0]), y - F4(a[1]); t = np.clip((u * F4(e[0]) + v * F4(e[1])) / F4(e @ e + 1e-12), 0, 1); d = np.minimum(d, np.hypot(u - t * F4(e[0]), v - t * F4(e[1])))
        if a[1] != b[1]: ins ^= ((y < a[1]) != (y < b[1])) & (u < v * F4(e[0] / e[1]))
    return np.where(ins, -d, d)
def grid(r, z0, z1, h, ry=None):
    """A field with a grid point on the axis, so that quarter turns fall on the grid."""
    a, b = [int(np.ceil(q / h)) * h for q in (r, ry or r)]; return sdf.Field((-a, -b, z0), (a - h / 2, b - h / 2, z1), h)
def axes(F): return [g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax)]
def put(F, d, cut=False): F.d[...] = np.maximum(F.d, -d) if cut else np.minimum(F.d, d)
def lathe(F, p, q):
    """A block with mouldings: outline p = (outwards, height) from bottom to top round the plan q (distance from the axis, or from an edge)."""
    lo, hi = min(-1., p[0][0] - 1), None; u = np.arange(float(q.min()) - .01, float(q.max()) + .02, F.h / 3, dtype=F4); t = sd2(u[:, None], F.ax[2][None], [(lo, p[0][1]), *p, (lo, p[-1][1])])
    g = (q[..., 0] - u[0]) / F4(F.h / 3); i = np.clip(g.astype(int), 0, len(u) - 2); f = (g - i)[..., None]; put(F, t[i] * (1 - f) + t[i + 1] * f)
def slab(F, p, u, w, half, mid=0., cut=False):
    """Outline p in (u, z), half thick on either side along w."""
    put(F, np.maximum(sd2(u, axes(F)[2], p), np.abs(w - F4(mid)) - F4(half)), cut)
def box(F, lo, hi, cut=False): X = axes(F); put(F, np.maximum(np.maximum(*[np.abs(X[i] - F4((lo[i] + hi[i]) / 2)) - F4((hi[i] - lo[i]) / 2) for i in (0, 1)]), np.abs(X[2] - F4((lo[2] + hi[2]) / 2)) - F4((hi[2] - lo[2]) / 2)), cut)
def turned(F):
    """The front quarter on all four faces."""
    d = F.d; F.d = np.minimum(d, np.rot90(d, 2)); F.d = np.ascontiguousarray(np.minimum(F.d, np.rot90(F.d))); return F
def near(F):
    """Carved pieces know their distance only close by: no jumps further out, and no crumb of a single cell."""
    np.clip(F.d, -.05, .05, F.d); a = F.d < 0; n = np.zeros_like(a)
    for i in range(3):
        for g in (1, -1): n |= np.roll(a, g, i)
    F.d[a & ~n] = F.h * .5; return F
square = lambda F: np.maximum(np.abs(axes(F)[0]), np.abs(axes(F)[1]))

# --- the chisel: every place is (sideways, outwards, height) on a face; at(...) turns it into the frame of the monument
front = lambda p: V(p[0], -p[1], p[2])
side = lambda s: lambda p: V(s * p[1], s * p[0], p[2])
def leaf(F, at, a, b, n, w, th=.012, up=.012, tip=0., fold=.010, lobes=0, deep=.03, k=.004, rib=.004):
    """A carved leaf from a to b, half width w, its face towards n: arched by up, tip lifted, two halves folded down from the rib, edge notched in lobes. Solid behind, so nothing is thin."""
    a, b, n = at(a), at(b), at(n); L = np.linalg.norm(b - a); t = (b - a) / L; n = unit(n - t * (n @ t)); u = np.cross(n, t); m = abs(up) + abs(tip) + th + w * 1.1
    q = np.array([a, b]); lo, hi = q.min(0) - m, q.max(0) + m
    def fn(X, Y, Z):
        x, y, z = X - F4(a[0]), Y - F4(a[1]), Z - F4(a[2]); d = lambda v: x * F4(v[0]) + y * F4(v[1]) + z * F4(v[2]); s_, U, N = d(t) / F4(L), np.abs(d(u)), d(n); s = np.clip(s_, 0, 1)
        half = F4(w) * np.maximum(np.sin(np.pi * s ** F4(.72)), 0) ** F4(.65)
        if lobes: half = half * (F4(.66) + F4(.34) * np.abs(np.sin(np.pi * lobes * s)) ** F4(.55))
        top = F4(th) + F4(up) * 4 * s * (1 - s) + F4(tip) * s * s - F4(fold) * (U / F4(w)) - F4(rib) * np.exp(-(U / F4(.007)) ** 2)
        return np.maximum(np.maximum((U - half) * F4(.8), (N - top) * F4(.85)), np.maximum(-(N + F4(deep)), np.maximum(-s_, s_ - 1) * F4(L)))
    F.add((lo, hi, fn), k)
def blade(F, at, p, w, t=.012, n=(0, 1, 0), k=.004, groove=0.):
    """A long leaf along p, w its half width, t half as thick as it stands proud; groove: a cut line along the middle."""
    q = np.array([at(a) for a in p]); m = unit(at(n)); F.add(sdf.tube(q, w, t, m), k)
    if groove: F.add(sdf.tube((q + m * (t + .002))[:-1], [groove] * (len(q) - 1)), .002, True)
def ball(F, at, c, r, k=.005, sub=False, disp=None):
    """Radii r: sideways, outwards, up."""
    e = np.abs(at(r)); F.add(sdf.ell(at(c), e), k, sub, disp)
def flower(F, at, c, r=.050, hole=True, turn=0.):
    """A snapdragon of the wreath: a pouch with a wavy lip, two ears and a hood thrown back above it, and the drilled throat; turn: radians in the plane of the face."""
    c = V(*c); cs, sn = np.cos(turn), np.sin(turn); P = lambda x, o, z: c + r * V(x * cs - z * sn, o, x * sn + z * cs); N = lambda x, o, z: P(x, o, z) - c
    leaf(F, at, P(0, -.1, 0), P(.10, .10, 1.40), N(0, 1, .2), .58 * r, .010, .20 * r, .12 * r, .20 * r, 0, .05, .003, 0)
    for g in (-1, 1): leaf(F, at, P(g * .1, .1, -.1), P(g * 1.28, .10, .50), N(g * .3, 1, .2), .60 * r, .010, .24 * r, -.05 * r, .16 * r, 0, .05, .003, 0)
    ball(F, at, P(0, .05, -.18), (.78 * r, .86 * r, .78 * r), .004)
    for a, q in ((-1.05, .74), (0, .86), (1.05, .74)): ball(F, at, P(np.sin(a) * q, .40 + .14 * np.cos(a), -.22 - np.cos(a) * q * .72), (.36 * r, .28 * r, .30 * r), .006)
    for g in (-1, 1): ball(F, at, P(g * .30, .62, -.06), (.30 * r, .30 * r, .40 * r), .003)
    if hole: ball(F, at, P(0, .75, .34), (.34 * r, .80 * r, .38 * r), .002, True)
    else: ball(F, at, P(0, .92, .12), (.10 * r, .30 * r, .42 * r), .002, True)
def bud(F, at, c, r=.046):
    x, o, z = c
    for g in (-1, 1): leaf(F, at, (x + g * .15 * r, o, z + .7 * r), (x + g * .95 * r, o + .1 * r, z - .75 * r), (g * .6, 1, 0), .45 * r, .012, .012, -.01, .004, 3, .04)
    for g, w in ((-.42, .42), (.42, .42), (0, .40)): F.add(sdf.tube([at((x + g * .7 * r, o + .25 * r, z + .85 * r)), at((x + g * r, o + (.72 + .16 * (g == 0)) * r, z)), at((x + g * .25 * r, o + .35 * r, z - 1.15 * r))], [w * .55 * r, w * r, w * .3 * r]), .004)

# --- outlines: (half width, height)
CUSHION = [(1.18, .40), (1.18, .545), (1.205, .555), (1.215, .575), (1.20, .60), (1.10, .665), (1.02, .715), (.93, .765), (.84, .79), (.74, .80), (.60, .80)]
CORE = [(.657, .70), (.657, 1.110), (.632, 1.113), (.632, 1.124), (.652, 1.130), (.656, 1.150), (.645, 1.172), (.61, 1.197), (.56, 1.216), (.50, 1.226), (.46, 1.228)]
PILE = [(.55, 1.0), (.650, 1.0), (.650, 1.292), (.662, 1.297), (.676, 1.310), (.676, 1.330), (.660, 1.352), (.63, 1.372), (.595, 1.384), (.50, 1.386)]      # the pilaster in the middle of each face, from the side
BODY = [(.494, 1.18), (.496, 1.772), (.502, 1.776), (.520, 1.785), (.523, 1.810), (.510, 1.840), (.475, 1.868), (.425, 1.880), (.415, 1.884), (.406, 1.926), (.388, 1.932), (.374, 1.955), (.366, 1.988), (.374, 1.992), (.374, 2.020), (.360, 2.030), (.320, 2.360), (.359, 2.362), (.347, 2.690), (.325, 2.697), (.312, 2.90)]
CONSOLE = [(.30, 1.36), (.555, 1.36), (.555, 1.60), (.583, 1.614), (.583, 2.05), (.594, 2.075), (.596, 2.115), (.588, 2.160), (.566, 2.205), (.534, 2.243), (.496, 2.275), (.450, 2.302), (.400, 2.320), (.350, 2.330), (.30, 2.330)]
RAMP = [(.60, 1.075), (.71, 1.092), (.745, 1.088), (.82, 1.053), (.915, .980), (1.006, .897), (1.075, .840), (1.143, .793), (1.22, .748), (1.30, .709), (1.38, .672), (1.46, .640), (1.56, .605), (1.663, .580), (1.663, .40), (.60, .40)]
ROLL = (.80, .315)      # axis height, radius
def base(h):
    F = sdf.Field((-2.2, -2.27, -.62), (2.2, 2.2, .85), h); X, Y, Z = axes(F); lathe(F, [(0, -.60), (0, .43), (-.004, .442), (-.012, .449), (-.022, .45)], np.maximum(np.abs(X) - F4(2.1), np.abs(Y + F4(.035)) - F4(2.135)))
    lathe(F, CUSHION, square(F)); box(F, (-.33, -2.17, .30), (.33, -1.64, .58)); return F
def drill(F, at, c, n=(0, 1, 0), r=.0065): c, n = V(*c), V(*n); F.add(sdf.tube([at(c + n * .05), at(c - n * .022)], [r, r * .8]), .002, True)      # the dark dots between the leaves
OAK = dict(up=.010, tip=-.006, fold=.002, lobes=3, deep=.024, rib=.008, k=.002)
def garland(F, at, p, w, step, n=(0, 1, 0), fruit=.012, seed=1):
    """Leaves one over the other along p, with acorns between; w: half width at each point."""
    r = np.random.default_rng(seed); p = np.asarray(p, float); q = sdf.spline(p, 12); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; W = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(w)), w); n = V(*n)
    blade(F, at, q[::3], W[::3] * .60, W[::3] * .45); at_ = lambda s: (np.array([np.interp(s, l, q[:, i]) for i in range(3)]), float(np.interp(s, l, W))); m = max(2, round(l[-1] / step))
    for i in range(m):
        s = l[-1] * (i + .05) / m; c, v = at_(s); e, _ = at_(min(s + step * 1.6, l[-1])); t = unit(e - c + 1e-6); u = unit(np.cross(t, n)); f = r.uniform(.85, 1.15, 4)
        for j, g in enumerate((-1, 1)): leaf(F, at, c + u * g * v * .10 + n * v * .30, c + t * step * 1.55 * f[j] + u * g * v * 1.05 + n * v * (.30 + .2 * f[j + 2]), n + u * g * .30, v * .66, .010, **OAK)
        for g in (-1, 1): drill(F, at, c + t * step * (.55 + .2 * f[0] * g) + u * g * v * .62 + n * v * .35, n)
        if i % 2 == 0: leaf(F, at, c + n * v * .55, c + t * step * 1.5 + n * v * .80 + u * v * (f[0] - 1) * 2, n, v * .54, .010, **OAK)
        else:
            for g in (-1, 1): ball(F, at, c + t * step * (.75 + .3 * g * (f[2] - .7)) + u * g * v * .34 + n * v * .82, (fruit,) * 3, .002)
def shell(F, at, o):
    """The round end of a roll (its face o from the axis): fluted shell between two leaves, scrolls with buttons, garland and hanging ends."""
    L = dict(deep=.030, rib=.008, k=.002); O = o - .024
    for g in np.linspace(-1, 1, 5): a = g * .50; blade(F, at, [(g * .020, O, .80), (np.sin(a) * .12, O, .80 + np.cos(a) * .12), (np.sin(a) * .205, O + .008, .80 + np.cos(a) * .205)], [.014, .019, .016], .016, k=.002)
    blade(F, at, [(.004, O + .012, .80), (.004, O + .020, .92), (.004, O + .030, 1.02)], [.010, .008, .009], .014, k=.002)
    for x, z, r in ((-.032, 1.032, .034), (.038, 1.032, .034), (.003, 1.050, .024), (.003, 1.012, .020)): ball(F, at, (x, o + .004, z), (r, .030, r * .9), .006)
    for g in (-1, 1):
        leaf(F, at, (g * .050, O, .815), (g * .108, O + .024, 1.050), (0, 1, 0), .046, .014, .016, .006, -.010, 4, **L); leaf(F, at, (g * .095, O, .83), (g * .152, O + .018, .985), (0, 1, 0), .034, .014, .012, 0, -.008, 3, **L)
        leaf(F, at, (g * .150, o - .012, .895), (g * .197, o + .008, 1.050), (0, 1, 0), .034, .014, .014, -.004, -.008, 3, **L); leaf(F, at, (g * .165, o - .012, .915), (g * .268, o + .002, .985), (0, 1, 0), .036, .014, .014, -.004, -.008, 3, **L)
        blade(F, at, [(g * .142, o - .004, .90), (g * .140, o + .004, .985), (g * .126, o + .012, 1.042), (g * .086, o + .004, 1.064)], [.009, .012, .013, .009], .013, k=.002)
        for x, z, r in ((.074, .862, .011), (.056, 1.000, .010), (.128, .905, .009)): F.add(sdf.tube([at((g * x, o + .03, z + .012)), at((g * x, o - .045, z + .012))], [r * .7] * 2), .002, True); F.add(sdf.tube([at((g * x, o + .03, z - .004)), at((g * x, o - .045, z - .004))], [r] * 2), .002, True)
        ball(F, at, (g * .214, o - .002, .915), (.056, .018, .056), .002); ball(F, at, (g * .226, o + .028, .900), (.033, .032, .033), .002)
    for e, sd in ((-1, 3), (1, 4)): garland(F, at, [(e * a_ + .004, o + b_, z_) for a_, b_, z_ in ((.196, .008, .890), (.148, .014, .822), (.080, .018, .772), (0, .020, .754))], [.030, .038, .043, .043], .058, seed=sd)
    for g in (-1, 1): garland(F, at, [(g * .240, o, .885), (g * .254, o, .810), (g * .256, o - .008, .720), (g * .250, o - .016, .635)], [.024, .034, .042, .026], .060, seed=5 + g)
def foot(h):
    F = sdf.Field((-1.32, -1.72, .38), (1.32, 1.22, 1.42), h); X, Y, Z = axes(F); lathe(F, CORE, square(F)); a = np.abs(X)
    for u, w in ((np.abs(Y), X), (a, Y)): slab(F, PILE, u, w, .318)
    slab(F, RAMP, -Y, X, .325); slab(F, [(.5, .40), (1.220, .40), (1.220, .598), (1.205, .604), (1.170, .610), (1.15, .628), (1.15, 1.03), (.5, 1.03)], Y, X, .34); slab(F, [(.5, .4), (1.18, .4), (1.18, .545), (1.165, .56), (1.15, .60), (.5, .60)], Y, X, .355)
    z, r = ROLL; o = 1.18; put(F, np.maximum(np.maximum(np.abs(Y) - F4(.322), Z - F4(z - .008)), np.maximum(a - F4(1.155), F4(.42) - Z)))
    R = np.hypot(Y, Z - F4(z)); x = np.array([.60, .755, .765, .785, .795, .815, .825, .845, .850, 1.020, 1.025, 1.045, 1.055, 1.075, 1.085, o - .008, o, o + .02]); e = np.array([r, r, r - .022, r - .022, r - .006, r - .006, r - .022, r - .022, r - .030, r - .030, r - .022, r - .022, r - .006, r - .006, r - .022, r, r - .008, r - .008]); x[13:15] = 1.072, 1.080; e[14] = r
    put(F, np.maximum(np.maximum((R - np.interp(a, x, e).astype(F4)) * F4(.8), a - F4(o)), F4(z - .02) - Z))
    put(F, np.maximum(np.maximum(np.maximum(R - F4(.262), F4(z + .005) - Z), F4(o - .058) - a), np.abs(Y) - F4(.192)), True)      # the hollow behind the shell
    put(F, np.maximum(np.maximum(np.abs(Y) - F4(.130), np.abs(Z - F4(.735)) - F4(.057)), F4(1.155 - .030) - a), True)      # the field under the garland
    for s in (-1, 1):
        at = side(s); shell(F, at, o - .010)
        ring = lambda t, x, d=0.: (np.sin(t) * (r - .026 + d), x, z + np.cos(t) * (r - .026 + d)); nr = lambda t: (np.sin(t), 0, np.cos(t)); rng = np.random.default_rng(11)
        for i, t in enumerate(np.arange(-1.62, 1.63, .27)):      # the band of leaves round the roll
            for g in (-1, 1): leaf(F, at, ring(t - g * .02, .935 - g * .010), ring(t + g * .24 + rng.uniform(-.05, .05), .935 + g * .070), nr(t), .046, .014, **OAK)
            leaf(F, at, ring(t - .12, .935 + rng.uniform(-.03, .03), .006), ring(t + .24, .935 + rng.uniform(-.03, .03), .006), nr(t + .06), .040, .016, **OAK); ball(F, at, ring(t + .13, .935 + (.045 if i % 2 else -.045), .012), (.015,) * 3, .003); drill(F, at, ring(t + .05, .935 + (.030 if i % 2 else -.034), .012), nr(t)); drill(F, at, ring(t + .16, .935 + (-.020 if i % 2 else .055), .012), nr(t))
    return near(F)
def surf(z): p = np.array(CONSOLE[3:-1]); return float(np.interp(z, p[:, 1], p[:, 0]))      # face of the console at height z
def shaft(h):
    F = grid(.68, 1.18, 3.05, h); X, Y, Z = axes(F); slab(F, CONSOLE, -Y, X, .206); at = front; a = np.abs(X); o = -Y
    put(F, np.maximum(np.maximum(sd2(o, Z, [(u - .014, w) for u, w in CONSOLE[4:-1]] + [(.68, 2.325), (.68, 2.055)]), -(sd2(o, Z, CONSOLE) + F4(.024))), a - F4(.142)), True)      # the bracket: smooth bands left and right of a sunk middle
    for g in (-1, 1):      # the volute seen from the side: disc, spiral step, button
        for x, r in ((.234, .090), (.246, .056)): put(F, np.maximum(np.hypot(o - F4(.493), Z - F4(2.128)) - F4(r), np.maximum(g * X - F4(x), F4(.19) - g * X)))
        ball(F, at, (g * .250, .493, 2.128), (.030, .036, .036), .003)
    q = np.maximum(a, np.abs(Z - F4(1.840))); d = np.interp(q, [0, .058, .062, .070, .078, .088, .094, .112, .120, .130, .136, .140, .146, .150], [-.028, -.028, -.012, -.007, -.007, -.018, -.021, -.021, -.010, -.003, -.003, -.018, -.018, 0]).astype(F4); put(F, np.maximum(np.maximum(F4(.583) + d - o, F4(-.02) + o - F4(.6)), q - F4(.150)), True)      # the square panel
    for i in range(5): t = np.pi / 2 + i * np.pi * .4; ball(F, at, (np.cos(t) * .031, .562, 1.840 + np.sin(t) * .031), (.020, .015, .020), .002)
    ball(F, at, (0, .572, 1.840), (.016, .013, .016), .002)
    # leaves and flowers that hang from the bracket
    P = lambda x, z, e=0.: (x, surf(z) + e, z); L = dict(tip=-.004, lobes=0, deep=.03, k=.002, rib=.004)
    for x, z0, w, e in ((-.118, 2.045, .019, -.006), (.118, 2.040, .019, -.006), (-.088, 2.040, .021, .004), (.092, 2.055, .021, .004)): blade(F, at, [(x * .3, surf(2.318) - .016, 2.318), P(x * .75, 2.28, e - .004), P(x, 2.21, e), P(x * 1.05, 2.13, e), P(x * 1.1, z0, e - .004)], [w * .4, w * .9, w, w * .9, w * .12], .012, n=(0, 1, .5), k=.002)
    for x0, z0, x1, z1, w, e in ((-.028, 2.25, -.052, 2.110, .028, .016), (.032, 2.25, .056, 2.105, .028, .016), (0, 2.23, .004, 2.12, .026, .020),
                                (-.018, 2.318, -.090, 2.155, .024, .020), (.020, 2.318, .094, 2.175, .024, .018), (-.008, 2.322, -.040, 2.150, .024, .030), (.012, 2.322, .036, 2.135, .026, .034)): a, b = P(x0, z0, e - .006), P(x1, z1, e); leaf(F, at, a, b, (x1 * 1.5, 1, 1.2 if z0 > 2.3 else .45), w, .010, .022 if z0 > 2.3 else .014, fold=.016, **L)
    for x, z in ((-.105, 2.030), (.105, 2.025), (-.062, 1.998), (.064, 1.998)): leaf(F, at, (x * .3, .588, 2.085), (x, .588, z), (0, 1, 0), .021, .014, .008, -.004, -.006, 0, .02, .002, .008)
    for x, z, a in ((-.056, 2.092, 2.2), (.058, 2.096, -2.2)): flower(F, at, (x, .604, z), .033, False, a)
    flower(F, at, (0, .614, 2.108), .034, False, 3.1); bud(F, at, (.002, .600, 2.042), .034)
    # the strip of oak leaves under the panel
    box(F, (-.200, -.562, 1.425), (.200, -.45, 1.592)); r = np.random.default_rng(7)
    for i, x in enumerate(np.linspace(-.190, .190, 9)):      # three rows of leaves, each its own way, away from the middle
        for j, z in enumerate((1.448, 1.508, 1.568)): g = np.sign(x + .001) ; c = V(x, .572, z + .012 * (i % 2 - .5)); a = r.uniform(-.85, .85) + (0 if g > 0 else np.pi) + (j - 1) * .35 * g; d = V(np.cos(a), 0, np.sin(a)) * .046; leaf(F, at, c - d, c + d + V(0, .006, 0), (r.uniform(-.15, .15), 1, r.uniform(-.15, .15)), .031, .008 + .009 * ((i + j) % 2), **OAK)
    for x, z in ((0, 1.515), (-.012, 1.545), (.014, 1.485), (-.145, 1.53), (.15, 1.50), (-.075, 1.52), (.075, 1.525), (-.165, 1.455), (.185, 1.555)): ball(F, at, (x, .592, z), (.013,) * 3, .002)
    for x, z in ((-.185, 1.475), (-.165, 1.545), (-.12, 1.485), (-.115, 1.56), (-.085, 1.455), (-.045, 1.535), (-.05, 1.475), (.03, 1.57), (.045, 1.47), (.05, 1.54), (.095, 1.49), (.11, 1.565), (.135, 1.455), (.165, 1.53), (.19, 1.48)): drill(F, at, (x, .586, z))
    for g in (-1, 1):
        for y0, z0, y1, z1 in ((.55, 1.44, .47, 1.50), (.57, 1.53, .49, 1.58), (.50, 1.43, .57, 1.50)): leaf(F, at, (g * .204, y0, z0), (g * .206, y1, z1), (g, 0, 0), .032, .014, **OAK)
    turned(F); lathe(F, BODY, square(F)); slab(F, [(.28, 2.362), (.28, 2.970), (.145, 2.985), (.145, 3.02), (-.145, 3.02), (-.145, 2.985), (-.28, 2.970), (-.28, 2.362)], X, Y, .05, -.33); return near(F)
BELL = [(.312, 2.86), (.314, 2.887)] + [(.322 + .018 * np.sin(np.pi * t), 2.888 + .036 * (i + t)) for i in range(3) for t in (0, .15, .35, .5, .65, .85, 1)] + [(.318, 2.998), (.322, 3.10), (.334, 3.22), (.352, 3.32), (.375, 3.45)]
SLAB = [(.30, 3.435), (.438, 3.438), (.462, 3.597), (.452, 3.606), (.205, 3.722), (.205, 3.83)]
WIN = [(.350, 3.228), (.310, 3.232), (.255, 3.215), (.205, 3.180), (.168, 3.130), (.148, 3.07), (.143, 2.996), (.300, 2.996), (.310, 3.05), (.322, 3.12), (.334, 3.18)]      # the shield left and right of the bunch
def capital(h):
    F = grid(.54, 2.78, 3.85, h); X, Y, Z = axes(F); at = front; a = np.abs(X); o = -Y; d = sd2(a, Z, WIN); t = np.arctan2(Z - F4(3.10), a - F4(.235)); wave = F4(.032) + F4(.010) * np.sin(t * 7 + 1) * sdf.smooth(.29, .25, a).astype(F4)
    pool = np.exp(-(((a - F4(.232)) / F4(.040)) ** 2 + ((Z - F4(3.095)) / F4(.060)) ** 2)); D = np.interp(-d, [0, .015, .021], [0, 0, -.040]).astype(F4) + sdf.smooth(0, .010, -d - wave).astype(F4) * (F4(.032) - F4(.020) * pool)      # frame, dark ditch, a hollow petal with a wavy edge
    face = F4(.336) + F4(.024) * np.clip((Z - F4(3.0)) / F4(.23), 0, 1); G = F.like(); lathe(G, BELL, square(G)); box(G, (-.30, -.30, 2.90), (.30, .30, 3.44)); put(G, np.maximum(np.maximum(o - face, d), F4(.27) - o)); turned(G); put(G, np.maximum(np.maximum((face + D - o) * F4(.8), d + F4(.004)), F4(.25) - o), True)
    for g in (-1, 1): G.add(sdf.tube([(g * .246, -.40, 3.018), (g * .246, -.28, 3.026)], [.011] * 2), .003, True)
    G.d = np.maximum(G.d, np.rot90(G.d, 2)); G.d = np.maximum(G.d, np.rot90(G.d))
    # the bunch: long blades that rise together from the rings, cross and lean out under the wreath
    blade(F, at, [(0, .325, 2.835), (0, .340, 2.95), (0, .340, 3.10), (0, .35, 3.24)], [.120, .128, .115, .13], [.024, .026, .022, .02]); B = dict(t=.011, k=.002, groove=.006)
    for g in (-1, 1):
        blade(F, at, [(g * .118, .338, 2.838), (g * .124, .360, 2.92), (g * .132, .360, 3.05), (g * .160, .366, 3.145), (g * .215, .383, 3.215), (g * .300, .402, 3.262)], [.022, .026, .028, .034, .036, .014], **B)
        blade(F, at, [(g * .092, .345, 2.832), (g * .090, .372, 2.92), (g * .094, .372, 3.05), (g * .122, .380, 3.17), (g * .180, .402, 3.265), (g * .222, .420, 3.31)], [.018, .022, .027, .036, .032, .008], **B)
    for p, w in (([(-.012, .350, 2.822), (-.010, .384, 2.92), (-.014, .384, 3.05), (-.032, .386, 3.18), (-.030, .400, 3.28)], [.022, .025, .026, .026, .012]), ([(.040, .352, 2.824), (.052, .386, 2.92), (.066, .386, 3.03), (.092, .392, 3.15), (.160, .418, 3.30)], [.018, .023, .026, .032, .008]),
                 ([(.080, .350, 2.828), (.070, .388, 2.92), (.032, .394, 3.03), (-.026, .394, 3.13), (-.072, .404, 3.23)], [.018, .022, .026, .028, .008]), ([(-.056, .352, 2.826), (-.054, .392, 2.92), (-.030, .406, 3.03), (.016, .412, 3.13), (.075, .424, 3.195), (.140, .428, 3.200)], [.020, .025, .028, .036, .032, .008])): blade(F, at, p, w, **B)
    for x0, z0, x1, z1 in ((-.070, 3.33, -.112, 3.434), (.080, 3.31, .138, 3.428), (-.055, 3.35, -.040, 3.435), (.045, 3.36, .062, 3.432), (-.235, 3.30, -.335, 3.262), (.225, 3.31, .325, 3.255)): leaf(F, at, (x0, .39, z0), (x1, .420, z1), (0, 1, 0), .024, .012, .010, .004, -.006, 0, .05, .002, .008)
    # the wreath
    for x, y, z, r, hole, tn in ((-.200, .425, 3.342, .056, False, .45), (.202, .425, 3.334, .058, False, -.35), (-.192, .396, 3.412, .042, True, -.8), (.186, .396, 3.410, .046, False, .9), (-.290, .412, 3.392, .056, True, .8), (.296, .412, 3.376, .058, True, -.5), (-.272, .400, 3.296, .048, False, 1.3), (.262, .396, 3.286, .044, False, -1.4), (-.352, .398, 3.330, .046, True, .3), (.352, .398, 3.312, .050, False, -.8), (-.345, .383, 3.245, .038, False, .5), (-.096, .430, 3.304, .055, False, -.30), (.096, .430, 3.298, .056, False, .35), (0, .438, 3.374, .060, True, .06)): flower(F, at, (x, y, z), r * .87, hole, tn)
    bud(F, at, (0, .440, 3.256), .050); turned(F); put(F, G.d); box(F, (-.279, -.6, 2.7), (.279, -.34, 2.968), True); box(F, (-.144, -.6, 2.9), (.144, -.34, 3.018), True)      # on the front the slab of the medal (shaft) covers the stems
    lathe(F, SLAB, square(F)); return near(F)
