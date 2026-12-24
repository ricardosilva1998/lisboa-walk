# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of one winged victory, sculpted with plain numpy on top of the posed body's distance field (cache/victory_body.npz, made by victory.py -- body).
Runs inside Blender for the final mesh and outside it for quick looks (victory_view.py), also at a coarser grid.
Frame of the field = one quarter of the drum with the south figure: x = way along the drum surface from her middle line (her left, east, is positive),
y = depth (0 on the drum surface, negative outwards), z = height above the ledge (9.68 above the monument's foot). The quarter repeats: column PAD and column PAD + N hold the same numbers."""
import numpy as np
from sdf import Field, ell, tube, smooth, spline, unit, V, F

VZ0, VZ1, VR0, VR1 = 9.68, 11.99, .962, .945      # model.VIC
R0 = .9535; W = 2 * np.pi * R0 / 4; N = 600; H = W / N; PAD = 8      # mean radius, width of the quarter along the surface, voxels across it, voxel (2.5 mm), spare columns at each end
Y0, Y1, Z0, Z1 = -.28, .03, -.03, 2.37
BAND = .06
RZ = lambda z: VR0 + (VR1 - VR0) * np.asarray(z) / (VZ1 - VZ0)      # drum radius at height z above the ledge

def grid(c=1):
    """Empty field; c = 2 keeps every second voxel (5 mm) for quick looks."""
    h = H * c; lo = V(-W / 2 - PAD * H, Y0, Z0); n = (np.array([N + 2 * PAD, int(round((Y1 - Y0) / H)), int(round((Z1 - Z0) / H))]) // c) + 1; f = Field(lo, lo + (n - 1 - 1e-6) * h, h); assert (f.n == n).all(), (f.n, n); return f

def world(p, k=0):
    """Field points -> monument axes (heights above the foot); k = 0 south, 1 east, 2 north, 3 west."""
    p = np.asarray(p, float); r = RZ(p[:, 2]) - p[:, 1]; a = p[:, 0] / R0 + k * np.pi / 2; return np.column_stack([r * np.sin(a), -r * np.cos(a), p[:, 2] + VZ0])

def local(P):
    """Monument axes -> field points of the quarter they fall in."""
    P = np.asarray(P, float); z = P[:, 2] - VZ0; a = np.arctan2(P[:, 0], -P[:, 1]); a = (a + np.pi / 4) % (np.pi / 2) - np.pi / 4; return np.column_stack([a * R0, RZ(z) - np.hypot(P[:, 0], P[:, 1]), z])

# ---------------------------------------------------------------- tools
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(F(k) - np.abs(a - b), 0) / F(k); return np.minimum(a, b) - h * h * F(k / 4)
def blur(a, r):
    """Three box blurs of r voxels each way (close to a Gaussian): takes the anatomy out of a body before cloth is laid on it."""
    if r < 1: return a
    for _ in range(3):
        for ax in range(3): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode='edge'), ax, dtype='f8'); n = a.shape[ax]; a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype(F)
    return a
def seg(X, a, b):
    """Distance to the stretch a-b and how far along it (0..1, not clipped)."""
    e = np.asarray(b, float) - a; l2 = e @ e; x, y, z = (X[i] - F(a[i]) for i in range(3)); t = (x * F(e[0]) + y * F(e[1]) + z * F(e[2])) / F(l2); c = np.clip(t, 0, 1)
    return np.sqrt((x - c * F(e[0])) ** 2 + (y - c * F(e[1])) ** 2 + (z - c * F(e[2])) ** 2), t
def onto(f, xz, off=0.):
    """Points (x, z) pressed against the figure from the front: the y where the field first falls to `off`, walking in from outside. (Field.hug loses its way where offset cloth has flattened the far field.)"""
    xz = np.atleast_2d(np.asarray(xz, float)); ys = np.arange(Y0 + .01, Y1, f.h / 2); out = []
    for x, z in xz: d = f.at(np.column_stack([np.full(len(ys), x), ys, np.full(len(ys), z)])); i = int(np.argmax(d < off)) if (d < off).any() else len(ys) - 1; out.append((x, ys[i], z))
    return np.array(out)
def roty(deg): a = np.radians(deg); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
GROW = .93      # head size against the body (victory.POSE)

class Body:
    """The posed body as saved by victory.py -- body: its field on the grid, joints (J = where each bone starts, T = where it ends), bone turns and face marks."""
    def __init__(s, path, c=1):
        z = np.load(path, allow_pickle=False); s.S = float(z['S']); nm = [str(n) for n in z['names']]; s.J = dict(zip(nm, z['head'].astype(float))); s.T = dict(zip(nm, z['tail'].astype(float))); s.G = dict(zip(nm, z['G']))
        s.mark = dict(zip([str(n) for n in z['marks']], z['mark'].astype(float))); s.f = grid(c); d = z['d'][::c, ::c, ::c].astype(F); assert d.shape == tuple(s.f.n), (d.shape, s.f.n); s.f.d = d; s.c = c

# ---------------------------------------------------------------- feathers and other low relief: heights over the drum surface on the (x, z) grid
def _bilin(X, Z, b0, b1, t0, t1):
    """Where a point lies in the four-sided patch b0 b1 t1 t0: a across (0 at b0-t0, 1 at b1-t1), s along (0 on the base, 1 at the tips)."""
    A, B, C = V(*b0), V(*b1) - V(*b0), V(*t0) - V(*b0); D = V(*b0) - V(*b1) - V(*t0) + V(*t1); cr = lambda p, q: p[0] * q[1] - p[1] * q[0]; ex, ez = X - A[0], Z - A[1]
    k0 = ex * B[1] - ez * B[0]; k1 = ex * D[1] - ez * D[0] - cr(C, B); k2 = -cr(C, D)
    if abs(k2) < 1e-9: s = -k0 / k1
    else: dc = k1 * k1 - 4 * k2 * k0; q = np.sqrt(np.maximum(dc, 0)); s1 = (-k1 + q) / (2 * k2); s2 = (-k1 - q) / (2 * k2); s = np.where(dc < 0, 9., np.where(np.abs(s1 - .5) < np.abs(s2 - .5), s1, s2))      # 9: the point lies outside everything the patch can reach
    gx, gz = B[0] + s * D[0], B[1] + s * D[1]; a = ((ex - s * C[0]) * gx + (ez - s * C[1]) * gz) / (gx * gx + gz * gz); return a, s

def quill(X, Z, a, b, bow, w, h, step, seed):
    """One feather from a (root) to b (tip): a long strip, bent sideways by bow (share of its length), half width w, with a round end. Raised on its upper side, so that each lies over the next like a shingle."""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); e = (b - a) / L; s = ((X - a[0]) * e[0] + (Z - a[1]) * e[1]) / L; c = (Z - a[1]) * e[0] - (X - a[0]) * e[1] - bow * L * 4 * s * (1 - s); hw = w * np.interp(s, (0, .35, 1), (.75, 1, .98))
    q = np.clip((s - 1) * L / (.9 * w) + 1, 0, None); rim = hw * (1 - np.sqrt((c / hw) ** 2 + q * q)); slope = np.where(q > 0, 1.6, 2.6); u = np.clip(c / hw, -1, 1)      # metres inside the outline; the root rises slowly out of what lies below
    if PLAIN: g = h + step * .5
    else: r = np.random.default_rng(seed); g = h + step * (.5 + .5 * u) + .0016 * np.sqrt(np.clip(1 - u * u, 0, 1)) + .0011 * np.exp(-(u / .11) ** 2) + BARB * np.sin((s * L - np.abs(c) * 1.3) * (2 * np.pi / .011) + 6 * r.random()) * np.clip(1.5 * np.abs(u), 0, 1)
    return np.where((rim > -.004) & (s > -.05), np.minimum(np.minimum(g, slope * rim - .002), (s + .02) * L * .16), -1.)

def row(X, Z, roots, tips, n, h, step, bow, seed, wide=.66):
    """n feathers side by side between a line of roots and a line of tips; every one a little longer or shorter than its neighbours."""
    r = np.random.default_rng(seed); at = lambda P, t: (lambda P: (lambda L: np.column_stack([np.interp(t, L / L[-1], P[:, i]) for i in (0, 1)]))(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]))(np.array(spline(P, 8)))
    t = (np.arange(n) + .5) / n; a, b = at(roots, t), at(tips, t); d = b - a; b = a + d * (1 + .035 * (r.random(n) - .5))[:, None]; e = d / np.linalg.norm(d, axis=1)[:, None]; g = np.gradient(b, axis=0); w = wide * np.abs(g[:, 0] * e[:, 1] - g[:, 1] * e[:, 0]); w = np.clip(w, .6 * np.median(w), 1.5 * np.median(w)); out = -1.
    for i in range(n): out = np.maximum(out, quill(X, Z, a[i], b[i], np.interp(t[i], (0, 1), bow), max(w[i], .012), h, step, seed * 50 + i))
    return out

# Wings. Between two figures one wing droops as a long band to the neighbour's hand and the other is raised and spread (unrolled with the cameras; the side of each photo from the inscription under her):
# south spreads both (237, A D. PEDRO IV), east droops both (246, 214, 233: NASCEU), north spreads towards east (246), west droops towards south (237). North's west wing and west's north wing are in no photo: built like their other one.
KIND = (('fan', 'fan'), ('band', 'band'), ('fan', 'fan'), ('band', 'band'))      # figure 0 south, 1 east, 2 north, 3 west: (her left wing, her right wing)
WING = dict(      # rows of feathers: line of the roots, line of the tips (both traced on the unrolled photos, 237 and 246), how many, height, step, bend of the first and the last feather
    bone=((.31, 1.88), (.35, 1.95), (.38, 1.98)),      # the wing's own shoulder: a round swelling behind hers
    band=((((.45, 2.02), (.44, 1.84), (.36, 1.66)), ((.95, 1.20), (.90, 1.09), (.78, 1.07), (.66, 1.13), (.53, 1.20)), 10, .014, .0080, (-.10, -.02)),      # drooping wing: long feathers to the neighbour's hand
          (((.43, 2.01), (.38, 1.92), (.28, 1.80)), ((.645, 1.73), (.63, 1.61), (.56, 1.545), (.47, 1.525), (.37, 1.54)), 9, .027, .0075, (-.08, .02)),
          (((.42, 2.02), (.37, 2.00), (.30, 1.95)), ((.545, 1.89), (.53, 1.79), (.46, 1.735), (.38, 1.73), (.31, 1.77)), 8, .040, .0070, (-.06, .03))),
    fan=((((.30, 2.25), (.28, 2.02), (.22, 1.62)), ((1.13, 2.275), (1.10, 2.10), (.99, 1.94), (.84, 1.87), (.72, 1.755), (.60, 1.62), (.43, 1.49)), 15, .014, .0085, (-.02, .05)),      # spread wing: the feathers lie level, hanging outwards from an upright bone
         (((.30, 2.25), (.28, 2.02), (.22, 1.70)), ((.68, 2.265), (.665, 2.05), (.61, 1.89), (.50, 1.75), (.35, 1.66)), 13, .027, .0080, (-.02, .05)),
         (((.30, 2.25), (.28, 2.05), (.22, 1.80)), ((.49, 2.255), (.47, 2.03), (.41, 1.90), (.30, 1.81)), 10, .040, .0070, (-.02, .04))))
BARB = .0004      # depth of the fine barbs on every feather (0 on a coarse grid)
PLAIN = False      # for the light mesh: wings as smooth slabs in the outline of their feathers, garland without scales (the baked normals bring both back)

def _bone(X, Z, h):
    P = np.array(WING['bone']); d = np.full(np.broadcast(X, Z).shape, 9.)
    for p, q in zip(P, P[1:]): e = q - p; t = np.clip(((X - p[0]) * e[0] + (Z - p[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(X - p[0] - t * e[0], Z - p[1] - t * e[1]))
    return np.maximum(h, np.where(d < .09, .040 * np.cos(np.clip(d / .09, 0, 1) * np.pi / 2) ** 1.2 - .002, -1.))

def wing(X, Z, kind):
    """Her left wing as heights over the drum (metres; -1 where there is none). X, Z: the (x, z) grid."""
    h = -1.
    for i, (a, b, n, hh, st, bow) in enumerate(WING[kind]): h = np.maximum(h, row(X, Z, a, b, n, hh, st, bow, 11 + 2 * i))
    if kind == 'fan': c = crests(X, Z, [(WING['fan'][0][0], (.030, .046, .030), .034, -1)]); h = np.maximum(h, np.where(c > .003, c, -1.))      # leading edge: a ridge up the bone, steep towards the head (W3: the wing was almost gone there)
    return _bone(X, Z, h) if kind == 'band' else h      # the spread wing's bone lies under its feathers (as a bar beside the head it read as a post)

def wings(xs, zs, k=0):
    """Both wings of figure k and the neighbours' wings that reach into her quarter: heights on the grid, -0.03 where the drum is bare. A spread wing lies over a drooping one."""
    X, Z = xs[:, None].astype(float), zs[None, :].astype(float); h = {'fan': -1., 'band': -1.}
    for x_, kind in ((X, KIND[k][0]), (-X, KIND[k][1]), (W - X, KIND[(k + 1) % 4][1]), (X + W, KIND[(k - 1) % 4][0])): h[kind] = np.maximum(h[kind], wing(x_, Z, kind))
    b = h['band'] + 0 * X + 0 * Z; f = h['fan'] + 0 * X + 0 * Z; return np.maximum(np.maximum(b, np.where(f > -.5, f + .005 * smooth(0, .006, b), -1.)), -.03).astype(F)

def lay(f, h, k=.006, c=.75):
    """Blend a height field h[x, z] into the field as a solid on the drum."""
    for j, y in enumerate(f.ax[1]): f.d[:, j, :] = smin(f.d[:, j, :], ((-F(y)) - h) * F(c), k)

# ---------------------------------------------------------------- the figure
def hair(f, B, bd, plain=False):
    """Waved hair parted in the middle and drawn back over the ears, a band across it and seven pointed rays in the plane of the drum (246).
    Returns the rays as (root, tip, half width, half thickness) for the light mesh; plain leaves them out of the field."""
    M = B.mark; e = (M['eyeR'] + M['eyeL']) / 2; G = B.G['head']; sh = B.S * GROW; h = f.h; vox = lambda m: max(int(round(m / h)), 1)
    sl, X = f.box(e - V(.19, .10, .20) * sh, e + V(.19, .25, .22) * sh, 0); q = [((X[0] - F(e[0])) * F(G[0, i]) + (X[1] - F(e[1])) * F(G[1, i]) + (X[2] - F(e[2])) * F(G[2, i])) / F(sh) for i in range(3)]; qx, qy, qz = q      # head axes, life size, from between the eyes
    b = blur(bd[sl], vox(.020)); line = qz - F(.060) + F(1.44) * (qy + F(.018)) + F(.55) * np.maximum(np.abs(qx) - F(.035), 0)      # above 0: hair (the skull well blurred, so no ear shows through). The hairline comes down over the temples and ears
    for sx in (-1, 1): c_ = e + G @ V(sx * .062, .056, -.014) * sh; b = smin(b, ell(c_, V(.018, .050, .055) * sh, G @ roty(sx * 10))[2](*X).astype(F), .03)      # a full mass at each side of the face
    side = smooth(.03, .075, np.abs(qx)) * smooth(.10, -.01, qz); phi = np.abs(np.arctan2(qx, qz + F(.03)))
    t = F(sh) * (F(.003) + (F(.011) + F(.004) * side) * smooth(0, .028, line))
    wave = np.sin(F(8.5) * phi + F(30.) * qy + F(1.2) * np.sin(F(40.) * qy)); strand = np.sin(qy * F(2 * np.pi / .0085) + F(2.2) * np.sin(F(5.) * phi) + F(4.) * phi)
    d = b - t - F(sh) * ((F(.0015) + F(.0028) * side) * wave + F(.0010) * strand) + F(sh * .004) * np.exp(-(qx / F(.004)) ** 2) * (qz > F(.05))
    d = np.where(b > F(BAND - .006), F(1.), d); reg = line * F(sh / 1.75); hd = np.maximum(d, -reg); f.d[sl] = smin(f.d[sl], hd, .004)      # (beyond the band the body's distances are not known)
    yb = .012; band = np.maximum(np.maximum(hd - F(.007 * sh), (np.abs(qy - F(yb)) - F(.011)) * F(sh)), -(qz - F(.0)) * F(sh)); f.d[sl] = smin(f.d[sl], band, .002)
    rays = []
    for a in (-78, -52, -26, 0, 26, 52, 78):
        s_, c_ = np.sin(np.radians(a)), np.cos(np.radians(a)); rho = 1 / np.sqrt((s_ / .100) ** 2 + (c_ / .128) ** 2) - .022; dr = G @ V(s_, 0, c_); c0 = e + G @ V(0, yb, 0) * sh
        rays.append((c0 + dr * (rho - .012) * sh, c0 + dr * (rho + .034) * sh, .029 * sh, .0075 * sh))
    if not plain:
        for r0, r1, w, t_ in rays: f.add(tube([r0, r1], (w, .0025), (t_, .002), nrm=G @ V(0, 1, 0)), k=.003)
    return rays

def face(f, B):
    """Carved features on the smooth base face: lids with a crease above them, deeper inner corners, a clear brow and the line between the lips; the eyeballs stay blank as in the stone."""
    M = B.mark; put = lambda c, q: onto(f, [(c[0] + x, c[2] + z) for x, z in q]); mid = (M['eyeR'][0] + M['eyeL'][0]) / 2
    for n in ('eyeR', 'eyeL'):
        c = M[n]; o = 1 if c[0] > mid else -1; g = lambda q: put(c, [(o * x, z) for x, z in q])      # x counts outwards from her nose
        crease, brow, up, low = g([(-.017, .010), (-.006, .0175), (.008, .0175), (.022, .009)]), g([(-.018, .032), (-.004, .037), (.014, .035), (.031, .023)]), g([(-.019, -.001), (-.010, .0075), (.002, .0105), (.013, .0075), (.023, -.002)]), g([(-.017, -.003), (-.004, -.0095), (.009, -.0090), (.021, -.003)]); cor = g([(-.021, .004)])[0]
        f.add(ell(cor + V(0, -.002, .002), (.007, .006, .009)), k=.012, sub=True); f.add(tube(brow + V(0, .002, 0), .0042), k=.014); f.add(tube(crease, .0032), k=.006, sub=True); f.add(tube(up + V(0, .001, 0), .0034), k=.0025); f.add(tube(low + V(0, .001, 0), .0024), k=.003)
    m = M['lip']; f.add(tube(put(m, [(-.027, .001), (-.012, .004), (0, .002), (.012, .004), (.027, .001)]), (.0014, .0024, .0026, .0024, .0014)), k=.004, sub=True)

def arms(X, B, r=.088, start=.07):
    """Distance to the bare arms (upper arm from a little below the joint, forearm, hand): negative inside."""
    d = None
    for t in 'LR':
        sh, el, wr, kn = B.J['upper' + t], B.J['fore' + t], B.J['hand' + t], B.T['hand' + t]; a = sh + unit(el - sh) * start
        for p, q, rr in ((a, el, r), (el, wr, r - .01), (wr, kn + (kn - wr) * .9, r)): s_ = seg(X, p, q)[0] - F(rr); d = s_ if d is None else np.minimum(d, s_)
    return d

def strokes(X, Z, folds, soft=.5):
    """Folds drawn one by one as heights on the (x, z) grid: each ((x, z), ...) , height, half width at the start and at the end; every one swells out of the cloth and dies away again. The higher of two wins, so valleys stay sharp."""
    out = np.zeros(np.broadcast(X, Z).shape)
    for pts, a, w0, w1 in folds:
        P = np.asarray(spline(pts, 6)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; best = np.zeros(out.shape)
        for i in range(len(P) - 1):
            e = P[i + 1] - P[i]; t = np.clip(((X - P[i, 0]) * e[0] + (Z - P[i, 1]) * e[1]) / (e @ e), 0, 1); d2 = (X - P[i, 0] - t * e[0]) ** 2 + (Z - P[i, 1] - t * e[1]) ** 2; u = (L[i] + t * (L[i + 1] - L[i])) / L[-1]
            w = w0 + (w1 - w0) * u; best = np.maximum(best, a * np.minimum(1, np.minimum(.15 + 5 * u, .15 + 5 * (1 - u))) * np.clip(1 - d2 / (w * w), 0, 1) ** soft)
        out = np.maximum(out, best)
    return out

GOWN = dict(zg=1.50, neck=(1.765, 2.6), bow=-.03,      # height of the knot; neckline: lowest point and how fast it rises to the shoulders; the knot's place
    over=((-.42, -.30, -.17, -.05, .05, .13, .22, .32), (1.04, 1.11, 1.25, 1.355, 1.39, 1.355, 1.26, 1.16)),      # lower edge of the overfold: highest a little left of the middle, falling to both hips (246, 237)
    bodice=((((-.165, 1.82), (-.185, 1.68), (-.165, 1.52)), .010, .010, .013), (((-.15, 1.80), (-.14, 1.66), (-.115, 1.50)), .012, .010, .012), (((-.125, 1.79), (-.105, 1.64), (-.075, 1.50)), .011, .008, .012), (((-.095, 1.76), (-.065, 1.62), (-.045, 1.50)), .012, .008, .010),
            (((-.05, 1.715), (-.035, 1.61), (-.022, 1.51)), .011, .008, .009), (((.0, 1.685), (.0, 1.59), (-.008, 1.51)), .010, .007, .008), (((.06, 1.65), (.035, 1.57), (.0, 1.505)), .011, .008, .008), (((.115, 1.62), (.07, 1.55), (.015, 1.495)), .012, .009, .008), (((.17, 1.595), (.11, 1.53), (.03, 1.485)), .012, .010, .008), (((.205, 1.56), (.15, 1.495), (.05, 1.47)), .011, .010, .008)),
    waist=((((-.20, 1.49), (-.27, 1.34), (-.33, 1.17)), .012, .010, .016), (((-.17, 1.50), (-.22, 1.35), (-.26, 1.20)), .014, .009, .016), (((-.13, 1.49), (-.165, 1.38), (-.19, 1.27)), .011, .008, .014), (((-.08, 1.48), (-.11, 1.39), (-.13, 1.31)), .012, .008, .013), (((-.045, 1.475), (-.06, 1.42), (-.07, 1.35)), .010, .007, .012),
           (((.02, 1.47), (.08, 1.43), (.15, 1.36)), .010, .008, .013), (((.05, 1.48), (.13, 1.42), (.21, 1.31)), .012, .009, .014), (((.10, 1.49), (.18, 1.41), (.26, 1.27)), .011, .009, .015), (((.16, 1.51), (.22, 1.42), (.30, 1.24)), .011, .009, .015)))

def gown(f, B, bd):
    """Sleeveless gown to the hips (246): folds from the shoulder and from the crossing roll of cloth run together in a knot under the breast; below it the overfold opens like a curtain, its edge falling to both hips."""
    J = B.J; h = f.h; vox = lambda m: max(int(round(m / h)), 1); g = GOWN; zg = g['zg']
    sl, X = f.box(V(-.42, Y0, 1.05), V(.42, Y1, 1.93), 0); x, y, z = X; da = arms(X, B); torso = np.maximum(bd[sl], -arms(X, B, .075)); b = blur(torso, vox(.018)); zn = F(g['neck'][0]) + F(g['neck'][1]) * x * x; X2, Z2 = x[:, 0, :].astype(float), z[0, :, :].astype(float)
    da = np.minimum(da, F(np.interp(f.ax[2][sl[2]], [1.05, 1.30, 1.55, 1.75, 1.93], [.36, .31, .235, .24, .195])) - np.abs(x) + 0 * y)      # no cloth on or beyond the arms
    off = F(.010) + (.75 * strokes(X2, Z2, g['bodice'], 1.))[:, None, :].astype(F) + F(.006) * smooth(.022, .0, zn - z)      # loose cloth; a rolled edge at the neck
    cloth = np.maximum(np.maximum(b - off, -da), z - zn + 0 * y); f.d[sl] = smin(f.d[sl], cloth, .004)
    ze = np.interp(X2, *g['over']) + .009 * np.sin(X2 * 24. + 1.) * smooth(.02, .10, np.abs(X2 - .05)); lip = smooth(.030, .0, Z2 - ze); b2 = blur(torso, vox(.026))      # torso: the body without its arms, or the blur fills the gap between waist and elbow and a flat-topped stub of cloth stands there
    off = (.020 + .5 * g['calm'] * strokes(X2, Z2, g['waist']) + .016 * lip)[:, None, :].astype(F)
    da = np.minimum(da, F(np.interp(f.ax[2][sl[2]], [1.05, 1.25, 1.42, 1.55], [.36, .31, .245, .20])) - np.abs(x) + 0 * y)      # close to the waist, or a flat-topped stub of cloth stands between waist and elbow
    over = np.maximum(np.maximum(np.maximum(b2 - off * smooth(zg + .035, zg - .03, z), -da), z - F(zg + .02) + 0 * y), ze[:, None, :].astype(F) - z + F(.5) * np.clip(off - F(.012) - b2, 0, .03) * 0 + 0 * y); f.d[sl] = smin(f.d[sl], over, .004)
    del b, b2, cloth, over
    # the roll from her right shoulder to her left side, a band of long pleats lying on the cloth
    pts = np.array([(-.165, 1.835), (-.135, 1.825), (-.085, 1.775), (-.02, 1.705), (.07, 1.655), (.14, 1.625), (.185, 1.605), (.215, 1.59)]); p = onto(f, pts, .010)
    p[-1, 1] += .05; p[-2, 1] += .015; p[0, 1] += .03; f.add(tube(p, (.028, .036, .040, .040, .040, .042, .042, .038), (.010, .013, .016, .018, .018, .017, .015, .012), nrm=V(0, -1, .15), info=True), k=.005, disp=lambda X, Y, Z, U: F(.0055) * np.cos(F(7.) * U[1] + F(9.) * U[0]) - F(.002))
    # the knot: gathered cloth with a loop to each side and a short flap folded over itself
    xb = g['bow']; ys = onto(f, [(xb, zg)])[0, 1]
    for sx, dz in ((-1, .010), (1, .004)): f.add(ell((xb + sx * .032, ys - .002, zg + dz), (.032, .013, .019), roty(-sx * 20)), k=.004)
    f.add(ell((xb, ys - .009, zg), (.017, .015, .021)), k=.004)
    for dx, dz, w in ((-.040, -.095, .024), (.004, -.120, .022), (.036, -.080, .020)):
        q = onto(f, [(xb + dx * .15, zg - .01), (xb + dx * .7, zg + dz * .55), (xb + dx, zg + dz)], .006); f.add(tube(q, (.010, w * .8, w), (.008, .009, .008), nrm=V(0, -1, 0)), k=.002)

def inside(X, Z, P):
    """Metres inside the closed outline P (rows x, z); negative outside."""
    d2 = np.full(np.broadcast(X, Z).shape, 9.); odd = np.zeros(d2.shape, bool)
    for p, q in zip(P, np.roll(P, -1, 0)):
        e = q - p; l2 = e @ e
        if l2 < 1e-12: continue
        t = np.clip(((X - p[0]) * e[0] + (Z - p[1]) * e[1]) / l2, 0, 1); d2 = np.minimum(d2, (X - p[0] - t * e[0]) ** 2 + (Z - p[1] - t * e[1]) ** 2)
        if abs(e[1]) > 1e-12: odd ^= ((p[1] > Z) != (q[1] > Z)) & (X < p[0] + (Z - p[1]) * e[0] / e[1])
    return np.where(odd, 1, -1) * np.sqrt(d2)

FALLS = {1: (((.262, 1.22), (.325, 1.115), (.322, 1.065), (.382, .990), (.372, .930), (.400, .865), (.380, .810), (.378, .770), (.340, .720)), (.265, 1.10, .985, .865, .775)),      # her left (246), her right (237, 246 lower down): zigzag of the outer edge from the hip down, heights of the lips
         -1: (((.255, 1.25), (.320, 1.170), (.318, 1.11), (.366, 1.045), (.350, .980), (.372, .905), (.348, .840), (.354, .785), (.318, .715)), (.265, 1.165, 1.045, .905, .785))}
def falls_heights(xs, zs, sx):
    """The end of her cloak on one side: a narrow strip that follows the hip and falls beside the skirt in flat folds laid over each other, its outer edge a soft zigzag."""
    X, Z = (xs * sx)[:, None], zs[None, :]; P, S = FALLS[sx]; P = np.array(P); e = inside(X, Z, np.vstack([np.array(spline(P, 6)), [(.27, .70), (.20, .85), (.19, 1.15)]])); h = np.zeros(e.shape); inn, lips = S[0], S[1:]
    for i, z1 in enumerate(lips):      # each fold: lowest at its upper end, thickest at its slanting lower lip, below which the next one shows
        z0 = lips[i - 1] if i else 1.30; lip = z1 + (.55 + .25 * (i % 2)) * (.385 - X) - .014 * np.sin((X - .2) * 45 + 2 * i); up = lip + (z0 - z1); u = np.clip((up - Z) / (z0 - z1), 0, 1.0); h = np.maximum(h, np.where(Z > lip - .006, (.012 + (.010 + .005 * (i % 2)) * u ** 1.4) * smooth(-.006, .003, Z - lip), 0))
    run = .004 * np.sin((X + .30 * Z) * 2 * np.pi / .034 + 1.5 * np.sin(Z * 9)) * smooth(.24, .30, X)      # small folds running down it
    return np.where(e > -.01, np.minimum(np.maximum(h, .008) + run + .003 * np.exp(-((e - .006) / .005) ** 2), 2.2 * e - .002) * smooth(1.27, 1.13, Z) + .0 - .002, -1.)
def falls(f):
    xs, zs = f.ax[0].astype(float), f.ax[2].astype(float)
    for sx in (1, -1): lay(f, falls_heights(xs, zs, sx), .005)

# ---------------------------------------------------------------- the cloth below the overfold (second try, STEP-F2): a calm plain mass with the free leg under it, then crest lines traced from the photos
DRESS = 'sees'      # figure 0 south after 237, 1 east after 246; north takes the east dress, west the south one
F246 = ((1.04, 1.106), (0., -.027))      # 246 unrolled (victory_unroll.py, plane 5 cm off the drum) reads low and narrow: fitted on hem (0.07 -> 0.05), hands (1.01 -> 1.09, 0.48 -> 0.50) and knot (1.40 -> 1.52)
CLOTH = dict(      # per dress: over = lower edge of the overfold; left, right = outer edges (z, x); hem = its line (x, z) before the loops, cuts = where two loops meet;
    # lines = crests ((x, z) ..., height, half width, steep side: 1 her left, -1 her right); a height or width may be one number per point. fit: (scale, shift) from the traced numbers to the figure
    e=dict(fit=F246, calm=1.,
        over=((-.42, -.30, -.17, -.05, .05, .13, .22, .32), (1.04, 1.11, 1.25, 1.355, 1.39, 1.355, 1.26, 1.16)),
        left=((.30, -.40), (.52, -.35), (.75, -.325), (.98, -.30), (1.17, -.28), (1.4, -.25)), right=((.28, .45), (.52, .41), (.75, .365), (.96, .31), (1.14, .265), (1.4, .24)),
        hem=((-.40, .30), (-.34, .22), (-.27, .17), (-.19, .13), (-.10, .10), (-.04, .065), (.03, .055), (.10, .04), (.19, .04), (.28, .07), (.37, .14), (.45, .28)),
        cuts=(-.40, -.345, -.285, -.215, -.145, -.065, .015, .12, .215, .295, .36, .41, .45),
        lines=((((0, 1.24), (-.01, 1.02), (-.023, .75), (-.045, .48), (-.08, .24), (-.115, .09)), .030, .022, 1),      # the bundle that hangs from the knot and sweeps over her right shin
               (((-.034, 1.21), (-.054, .955), (-.075, .685), (-.108, .415), (-.155, .21), (-.203, .11)), .024, .020, 1),
               (((-.115, 1.17), (-.135, .89), (-.149, .62), (-.176, .39), (-.23, .21), (-.277, .145)), .022, .020, -1),      # upright folds that hide the right leg
               (((-.196, 1.06), (-.216, .82), (-.243, .55), (-.29, .335), (-.358, .24)), .019, .020, -1),
               (((-.25, .955), (-.277, .71), (-.304, .495), (-.351, .32), (-.388, .28)), .014, .017, -1),
               (((-.018, 1.16), (-.037, .82), (-.065, .55), (-.108, .28), (-.153, .105)), .022, .016, 1), (((-.075, 1.185), (-.095, .89), (-.124, .55), (-.166, .29), (-.216, .16)), .024, .016, -1),
               (((-.155, 1.117), (-.176, .82), (-.196, .55), (-.234, .32), (-.297, .20)), .022, .016, -1), (((-.23, .915), (-.25, .71), (-.27, .55), (-.31, .36), (-.37, .267)), .016, .015, -1),
               (((.155, 1.09), (.175, .82), (.198, .55), (.22, .28), (.236, .0775)), .020, .016, 1), (((.2765, .712), (.29, .4825), (.306, .28), (.33, .145)), .018, .015, 1), (((.02, .4825), (.013, .28), (.0065, .105)), .014, .014, -1),
               (((.182, 1.16), (.209, .89), (.236, .60), (.263, .335), (.29, .12)), .024, .022, 1),      # long folds from the left hip to the hem, beside the free leg
               (((.236, 1.09), (.29, .79), (.33, .52), (.364, .28), (.41, .17)), .019, .020, 1),
               (((.115, .55), (.094, .335), (.06, .145)), .013, .014, -1), (((.047, 1.225), (.06, .955), (.054, .71)), .012, .014, -1),      # pulled from the knee; between bundle and thigh
               (((.034, 1.28), (.074, 1.20), (.094, 1.10)), .006, .010, 1), (((.047, 1.28), (.115, 1.21), (.155, 1.117)), .006, .010, 1), (((.06, 1.286), (.155, 1.225), (.216, 1.144)), .005, .010, 1),      # gathers under the knot
               (((-.3175, .415), (-.358, .293), (-.385, .24)), (.002, .018, .022), (.014, .022, .028), -1), (((-.2635, .334), (-.297, .2125), (-.3175, .158)), (.002, .018, .022), (.014, .022, .028), -1),      # the loops of the hem, her right
               (((-.196, .28), (-.23, .172), (-.25, .125)), (.002, .018, .022), (.014, .022, .028), -1), (((-.142, .2125), (-.166, .118), (-.176, .0775)), (.002, .016, .020), (.014, .02, .026), -1),
               (((.317, .307), (.3575, .2), (.385, .145)), (.002, .018, .022), (.014, .022, .028), 1), (((.398, .415), (.445, .293), (.472, .253)), (.002, .016, .020), (.014, .02, .026), 1), (((.236, .172), (.256, .0775), (.263, .03)), (.002, .016, .020), (.014, .02, .026), 1))),
    s=dict(fit=((1., 1.), (0., 0.)), calm=.4,      # 237 is far and flat: few long folds, a smooth belly, the cape's edge a V
        over=((-.42, -.30, -.15, -.03, .10, .18, .26, .33), (1.0, 1.10, 1.25, 1.36, 1.46, 1.38, 1.28, 1.15)),
        left=((.44, -.46), (.48, -.42), (.70, -.375), (.90, -.33), (1.2, -.245), (1.4, -.24)), right=((.44, .44), (.48, .417), (.70, .37), (.90, .325), (1.2, .255), (1.4, .24)),
        hem=((-.46, .44), (-.39, .30), (-.27, .19), (-.14, .12), (-.04, .065), (.05, .055), (.15, .10), (.27, .21), (.36, .30), (.44, .44)),
        cuts=(-.46, -.415, -.345, -.265, -.185, -.10, -.01, .09, .17, .25, .32, .385, .44),
        lines=((((-.123, 1.16), (-.134, .685), (-.123, .415), (-.107, .16)), .022, .020, -1), (((-.164, 1.02), (-.19, .62), (-.231, .25)), .020, .020, -1), (((-.204, 1.09), (-.258, .685), (-.326, .35)), .018, .020, -1), (((-.272, .955), (-.339, .60), (-.407, .415)), .014, .018, -1),
               (((.214, 1.02), (.268, .685), (.309, .415)), .018, .020, 1), (((.16, .685), (.20, .415), (.241, .24)), .018, .020, 1), (((.093, .48), (.12, .28), (.133, .145)), .015, .016, 1), (((-.002, 1.185), (-.015, .82), (-.029, .48), (-.042, .21)), .012, .016, -1),
               (((-.37, .52), (-.43, .42), (-.455, .40)), (.002, .018, .022), (.014, .022, .028), -1), (((-.30, .42), (-.37, .30), (-.39, .27)), (.002, .018, .022), (.014, .022, .028), -1), (((-.22, .32), (-.27, .20), (-.285, .165)), (.002, .018, .022), (.014, .022, .028), -1), (((-.14, .24), (-.16, .14), (-.165, .11)), (.002, .016, .020), (.014, .02, .026), -1),
               (((.33, .50), (.40, .40), (.42, .37)), (.002, .018, .022), (.014, .022, .028), 1), (((.27, .38), (.33, .27), (.35, .24)), (.002, .018, .022), (.014, .022, .028), 1), (((.18, .27), (.21, .17), (.22, .14)), (.002, .016, .020), (.014, .02, .026), 1))))
LEGS = dict(top=1.42, knee=.70,      # below `knee` the posed body's legs give way to these (feet together, 246): middle x, half width and height over the drum by z; her left leg is the free one
    L=(((.04, .050), (.30, .085), (.62, .135), (.80, .139)), ((.04, .050), (.30, .058), (.62, .074), (.80, .08)), ((.04, .088), (.30, .130))),      # (heights: from the last one they rise to the body's own at the knee)
    R=(((.04, -.050), (.30, -.062), (.62, -.085), (.80, -.09)), ((.04, .050), (.30, .056), (.62, .07), (.80, .08)), ((.04, .084), (.30, .105))))

def crests(X, Z, lines, fit=((1., 1.), (0., 0.))):
    """Folds as crest lines on the (x, z) grid: a round crest that falls steeply on one side (within 0.45 of its half width) and runs out on the other (1.8); the highest wins, so neighbours meet in a sharp valley and never pile up."""
    out = np.zeros(np.broadcast(X, Z).shape)
    for pts, h, w, lean in lines:
        Q = np.asarray(pts, float) * fit[0] + fit[1]; P = np.asarray(spline(Q, 6)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; tt = np.linspace(0, 1, len(Q)); best = np.zeros(out.shape)
        for i in range(len(P) - 1):
            e = P[i + 1] - P[i]; t = np.clip(((X - P[i, 0]) * e[0] + (Z - P[i, 1]) * e[1]) / (e @ e), 0, 1); dx = X - P[i, 0] - t * e[0]; d = np.hypot(dx, Z - P[i, 1] - t * e[1]); u = (L[i] + t * (L[i + 1] - L[i])) / L[-1]
            hh = np.interp(u, tt, h) if np.ndim(h) else h * np.minimum(1, np.minimum(.1 + 5 * u, .1 + 5 * (1 - u))); ww = np.interp(u, tt, w) if np.ndim(w) else w
            best = np.maximum(best, hh * np.cos(np.pi / 2 * np.clip(d / (ww * np.where(dx * lean > 0, .45, 1.8)), 0, 1)) ** 2)
        out = np.maximum(out, best)
    return out

def front(d, ys):
    """Heights over the drum of the front of a field d[x, y, z] (y grows inwards), -1 where there is nothing."""
    neg = d < 0; j = neg.argmax(1); j0 = np.clip(j - 1, 0, None); a = np.take_along_axis(d, j0[:, None, :], 1)[:, 0, :]; b = np.take_along_axis(d, j[:, None, :], 1)[:, 0, :]
    return np.where(neg.any(1), -(ys[j0] + np.where(j > 0, a / np.maximum(a - b, 1e-6), 0) * (ys[j] - ys[j0])), -1.)

def hemline(C):
    """Outline of the cloth (x, z), closed: up her left side, down her right, and along the hem in loops, each hanging between two cuts."""
    hx, hz = np.array(C['hem']).T; cuts = np.array(C['cuts']); out = []
    for a, b in zip(cuts, cuts[1:]): u = np.linspace(0, 1, 9)[:-1]; x = a + (b - a) * u; out += list(zip(x, np.interp(x, hx, hz) - min(.45 * (b - a), .034) * np.sin(np.pi * u) ** .7))
    R = [(x, z) for z, x in C['right']]; Lf = [(x, z) for z, x in C['left']][::-1]; return np.array(out + [(hx[-1], hz[-1])] + R[1:] + Lf[:-1])

def skirt_heights(xs, zs, hb, dress):
    """The cloth below the overfold as heights over the drum on the (x, z) grid, and metres inside its outline. hb: front of the blurred body."""
    C = CLOTH[dress]; X, Z = xs[:, None].astype(float), zs[None, :].astype(float); it = lambda tab: np.interp(Z, *np.array(tab).T); kn = LEGS['knee']; r = max(int(round(.020 / (xs[1] - xs[0]))), 1)
    body = np.clip(hb, 0, None) * smooth(kn - .16, kn, Z); legs = []
    for s_ in 'LR':
        xc, w, top = (it(t) for t in LEGS[s_]); i = np.abs(xs[:, None] - np.interp(kn + .02, *np.array(LEGS[s_][0]).T)).argmin(0)[0]; k0 = float(hb[max(i - 4, 0):i + 5, np.abs(zs - kn - .02).argmin()].max())      # the body's own height at this knee
        z0 = LEGS[s_][2][-1][0]; top = top + (k0 - top) * smooth(z0, .62, Z); legs.append(top * np.sqrt(np.clip(1 - ((X - xc) / w) ** 2, 0, 1)) * smooth(kn + .10, kn - .02, Z)); legs.append((xc, top))
    (lf, (xl, tl), rf, (xr, tr)) = legs; xm = (xl + xr) / 2; ol, orr = it(C['left']), it(C['right']); wi = (xl - xr) / 2 + .03
    u = np.clip((np.abs(X - xm) - wi) / (np.where(X > xm, orr - xm, xm - ol) - wi), 0, 1); mid = np.where(Z < kn, .80 * np.minimum(tl, tr), .9 * np.minimum(np.clip(hb, 0, None).max(0), .14)); sheet = np.where(np.abs(X - xm) < wi, mid, np.interp(u, (0, .3, 1), (.085, .045, .022)))
    D = (body ** 5 + lf ** 5 + rf ** 5 + sheet ** 5) ** .2; D = blur(D[:, None, :].astype(F), r)[:, 0, :] + .012
    e = inside(X, Z, hemline(C) * [1, 1]); H = (D + 1.35 * crests(X, Z, C['lines'], C['fit'])) * np.sqrt(np.clip(1 - (1 - np.clip(e / .016, 0, 1)) ** 2, 0, 1)); return H, e      # the hem is a closed, rounded roll: no hollow behind it

def skirt(f, B, bd, dress='e'):
    """Long gown from the overfold to the feet: one solid cloth on the drum, the free leg showing under it, the hem falling to the ledge in loops; two feet together under it."""
    h = f.h; vox = lambda m: max(int(round(m / h)), 1); sl, X = f.box(V(-.58, Y0, -.02), V(.60, Y1, LEGS['top'] + .08), 0); x, y, z = X; xs, zs = f.ax[0][sl[0]], f.ax[2][sl[2]]
    hb = front(blur(bd[sl], vox(.014)), f.ax[1][sl[1]].astype(float)); f.d[sl] = np.maximum(f.d[sl], smooth(LEGS['knee'] + .02, LEGS['knee'] - .02, z) * F(2 * BAND) - F(BAND) + 0 * y)      # the posed shins and feet (12 cm apart) go
    H, e = skirt_heights(xs, zs, hb, dress); ze = np.interp(xs, *CLOTH[dress]['over'])[:, None, None].astype(F) + F(.035)
    d = np.maximum(np.maximum(((-y) - H[:, None, :].astype(F)) * F(.7), F(.5) * -e[:, None, :].astype(F) + 0 * y), z - ze + 0 * y); f.d[sl] = smin(f.d[sl], d, .004)
    for sx, yy in ((-1, -.070), (1, -.062)): f.add(ell((sx * .050 + .004, yy, .026), (.040, .058, .034), roty(sx * 8)), k=.006)      # bare toes on the edge of the ledge
    for sx in (-1, 1):
        for i in range(4): xt = sx * .050 + .004 + (i - 1.5) * .017; f.add(tube([(xt, -.135, .022), (xt, -.105, .052)], .0035), k=.004, sub=True)      # grooves between the toes

def garland(f, B, plain=False):
    """Fruit garland from her left hand in a deep U to the neighbour's hand, with a bow and two tasselled ribbon ends under its lowest point. Mirror image on her right."""
    J, T = B.J, B.T; hl = (J['handL'] + T['handL']) / 2; hr = (J['handR'] + T['handR']) / 2 + V(W, 0, 0); xm = (hl[0] + hr[0]) / 2
    half = lambda hp, sx: [(hp[0] + sx * .004, hp[1] - .005, hp[2] + .035, .020), (hp[0] + sx * .012, hp[1], hp[2] - .06, .024), (hp[0] + sx * .025, -.050, hp[2] - .19, .038), (hp[0] + sx * .055, -.060, .77, .060), (hp[0] + sx * .115, -.070, .625, .076), (xm - sx * .075, -.074, .540, .083)]
    pts = np.array(half(hl, 1) + [(xm, -.074, .520, .085)] + half(hr, -1)[::-1]); pts[:, 3] *= .75; pts[:, 2] += .25 * pts[:, 3] * (pts[:, 2] < .8)      # a quarter thinner (review 1, W5), its lower edge where it was
    def lumps(X, Y, Z, U):      # small round scales in rows that sit in each other's gaps, every one a little higher or lower; the roll itself stays smooth
        L, a, r = U; p_, n_ = F(.034), F(11 / (2 * np.pi)); best = F(0)
        i0 = np.floor(L / p_)
        for i in (i0, i0 + 1): v = a * n_ + F(.5) * (i % 2); j = np.round(v); q = ((L / p_ - i) / F(.80)) ** 2 + ((v - j) / F(.56)) ** 2; best = np.maximum(best, np.sqrt(np.clip(1 - q, 0, 1)) * (F(.85) + F(.25) * np.sin(i * F(12.9) + (j % 11) * F(78.2))))
        best = np.where(np.cos(F(2 * np.pi / .21) * L + a) > F(.90), F(1.1), best)      # the ribbon: a smooth band wound round, one turn in 21 cm
        return -(r / F(.064)) * F(.012) * best + F(.005)
    zb = .520 - .085 - .010; parts = [tube(pts[:, :3], pts[:, 3], info=True, n=8)]
    for sx in (-1, 1): parts.append(ell((xm + sx * .062, -.016, zb + .012), (.055, .016, .027), roty(-sx * 24)))
    parts.append(ell((xm, -.022, zb), (.024, .022, .024)))
    for sx in (-1, 1):
        q = [(xm + sx * .012, -.012, zb - .015), (xm + sx * .05, -.010, zb - .12), (xm + sx * .035, -.010, zb - .21), (xm + sx * .065, -.010, zb - .29)]; parts.append(tube(q, (.016, .020, .022, .026), (.010, .009, .009, .010), nrm=V(0, -1, 0)))
        parts.append(ell((xm + sx * .072, -.012, zb - .325), (.026, .014, .045), roty(sx * 12)))
    for i, pr in enumerate(parts):
        for s_ in (0, -W):
            lo, hi, fn = pr; sh = (lambda fn, s_: lambda X, Y, Z: fn(X - F(s_), Y, Z))(fn, s_); f.add((lo + V(s_, 0, 0), hi + V(s_, 0, 0), sh), k=.006, disp=lumps if i == 0 and not plain else None)

def form(B, plain=False, log=print, only=None, k=0):
    """One quarter of the drum, finished, for figure k (0 south, 1 east, 2 north, 3 west: only their wings differ). plain: for the light mesh, without the crown's rays (it gets them as built triangles), feather steps and garland scales.
    only = 'hair,gown,...' builds just those (for looks). Returns the field and the rays. Changes B's field: load a new Body for each call."""
    global BARB, PLAIN
    f = B.f
    for sx in (-1, 1): f.add(tube([(sx * .040, .004, 1.915), (sx * .085, .006, 1.868), (sx * .185, .012, 1.822)], (.040, .046, .036)), k=.035)      # the muscle from neck to shoulder: a soft slope as in 237 and 246
    dress = DRESS[k]; GOWN.update(over=CLOTH[dress]['over'], calm=CLOTH[dress]['calm']); bd = f.d.copy(); BARB = .0004 if f.h < .003 else 0.; PLAIN = plain; on = lambda k: only is None or k in only.split(','); rays = []
    if on('hair'): face(f, B); rays = hair(f, B, bd, plain); log('hair')
    if on('gown'): gown(f, B, bd); log('gown')
    if on('skirt'): skirt(f, B, bd, dress); log('skirt')
    if on('falls'): falls(f); log('falls')
    if on('garland'): garland(f, B, plain); log('garland')
    if on('wings'): lay(f, wings(f.ax[0], f.ax[2], k)); log('wings')
    sl, X = f.box(f.lo, f.lo + f.h * (f.n - 1), 0); f.d = np.maximum(np.maximum(f.d, X[1] - F(.010)), np.maximum(F(-.008) - X[2], X[2] - F(2.345)))      # shut 1 cm inside the drum and under the ledge
    return f, rays
