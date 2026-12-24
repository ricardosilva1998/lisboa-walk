# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved ornament in the round, sculpted as distance fields (sdf.py): capital, ... Heights are metres above the foot of the marble base, as in model.py.
Each function returns an sdf.Field (and how to unfold it); build.py meshes it into cache/, view.py shows it without Blender. What is read from which photo: NOTES.md."""
import numpy as np
import sdf, relief, carve
from sdf import V, unit, F

# ---------------------------------------------------------------- helpers
def lookup(a, w, h):
    """2D array a[j, i] (row 0 at the bottom, w x h metres, centred) as a function of (u, v)."""
    ny, nx = a.shape; a = a.astype(F)
    def f(u, v):
        x = np.clip((u / w + .5) * (nx - 1), 0, nx - 1.001); y = np.clip((v / h + .5) * (ny - 1), 0, ny - 1.001); i = x.astype(int); j = y.astype(int); fx = (x - i).astype(F); fy = (y - j).astype(F)
        return (a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy
    return f

def plate(o, ex, ey, hw, hh, H, hmax, back=.05, shell=None, outline=None, ez=None, bend=None):
    """Relief on a plane: u along ex, v along ey, w out along ez (default ex x ey). Solid from -back up to H(u, v) (or a skin `shell` thick under H);
    outline(u, v) is a 2D distance that cuts it; bend=R wraps the plane round an upright drum of that radius (w is then measured from the drum)."""
    o = np.asarray(o, float); ex, ey = unit(ex), unit(ey); ez = np.cross(ex, ey) if ez is None else unit(ez)
    c = np.array([o + a * hw * ex + b * hh * ey + w * ez for a in (-1, 1) for b in (-1, 1) for w in (-back - (hw * hw / bend if bend else 0), hmax)])
    def fn(X, Y, Z):
        qx, qy, qz = X - F(o[0]), Y - F(o[1]), Z - F(o[2]); dot = lambda e: qx * F(e[0]) + qy * F(e[1]) + qz * F(e[2]); u, v, w = dot(ex), dot(ey), dot(ez)
        if bend: w = w + (bend - np.sqrt(np.maximum(bend * bend - u * u, 1e-4)))
        h = H(u, v) if callable(H) else F(H); d = np.maximum(w - h, (h - shell - w) if shell else (-back - w))
        if outline is not None: d = np.maximum(d, outline(u, v))
        return np.maximum(d, np.maximum(np.abs(u) - hw, np.abs(v) - hh)) * F(.8)
    return c.min(0), c.max(0), fn

def turned(prof, dr=None):
    """Body of revolution about the Z axis: prof = [(r, z)] bottom to top."""
    r, z = np.array(prof, float).T
    def fn(X, Y, Z):
        rad = np.sqrt(X * X + Y * Y); rr = np.interp(Z, z, r).astype(F)
        if dr is not None: rr = rr + dr(np.arctan2(Y, X), Z)
        return np.maximum(rad - rr, np.maximum(F(z[0]) - Z, Z - F(z[-1]))) * F(.85)
    return V(-r.max(), -r.max(), z[0]), V(r.max(), r.max(), z[-1]), fn

MIR = lambda p: np.asarray(p, float)[..., [1, 0, 2]] * V(-1, -1, 1)      # mirror in the upright plane through the south-east diagonal: south face <-> east face
ID = lambda p: np.asarray(p, float)

# ---------------------------------------------------------------- capital (read again for step C2)
# Read from 237 (solved camera, points on known planes: NOTES.md has the table), 288 (the corner from below) and 236 (all from below).
CAP = dict(z0=19.82, leaf_top=20.06, leaf_r=1.045, n_leaf=24,
           ab_mid=1.17, ab_corner=1.27, z_fas=21.26, z_mid=21.36, z_wave=21.53, z_corner=21.47,      # upright face of the abacus: distance at the middle of a side and at the corner, lower edge, top line at the middle, at its crest and at the corner
           block=.155, vol=(.865, 1.135, 20.755), vol_r=.222,                                        # block under the abacus behind the volutes; eye of a volute, its radius
           sh_tip=(1.05, 20.22), sh_top=(1.27, 20.95), crown_z=20.95, crown_r=1.29,
           cushion=[(.98, 21.30), (.965, 21.45), (.930, 21.60), (.875, 21.74), (.80, 21.86), (.745, 21.91), (.70, 21.93), (.70, 21.95)])

TR = [(19.76, .85), (19.95, .86), (20.10, .885), (20.22, .93), (20.32, 1.01), (20.42, 1.16), (20.52, 1.36), (20.64, 1.62), (20.76, 1.90)]      # bell: a trumpet that opens under the abacus and runs into the block behind the volutes
def side_out(u): c = CAP; return c['ab_mid'] + (c['ab_corner'] - c['ab_mid']) * (u / c['ab_corner']) ** 2      # distance of the abacus face from the axis, u along the side (hollow in plan)

CASTLES = ((0, .285), (-.205, .325), (.205, .325), (-.205, .095), (.205, .095), (-.205, -.135), (.205, -.135)); QUINAS = ((0, .105), (0, 0), (0, -.105), (-.084, 0), (.084, 0)); SHIELD = .165      # places on the shield, measured from the middle of the cartouche; how far its face stands out
def arms_plane(z): (r0, za), (r1, zb) = CAP['sh_tip'], CAP['sh_top']; return r0 + (z - za) * (r1 - r0) / (zb - za) - .125, z - (za + zb) / 2      # the arms lean out: distance of their ground from the axis at height z, height from their middle
def arms_on(c, fine):
    """Arms of Portugal on their cartouche (236, 288): an oval of smooth strapwork, dished, with a rolled rim and a small scroll at each shoulder; in it a tall square shield standing free with
    seven castles (three down each side, one on top) and an inner shield with the five small shields in a cross. It leans out: P = the plane it lies on."""
    r = relief; X, Z = c.X, c.Y; P, Y = arms_plane(Z); H = np.full(X.shape, -9.)
    q = np.sqrt((X / .430) ** 2 + ((Y + .01) / .425) ** 2); dish = .055 + .060 * np.clip((q - .66) / .28, 0, 1) ** 1.6; roll = .100 + .035 * np.sqrt(np.clip(1 - ((q - .935) / .065) ** 2, 0, 1)); H = np.where(q < 1, np.where(q > .87, np.maximum(roll, dish), dish), H)
    for s in (-1, 1):
        x, y = X - s * .345, Y - .275; rho = np.hypot(x, y); a = np.arctan2(y, -s * x); fr = (rho / .040 - a / (2 * np.pi)) % 1.; H = np.where(rho < .070, np.maximum(H, .150 - (.022 if fine else .010) * np.sin(np.pi * np.clip((fr - .3) / .7, 0, 1)) + .02 * np.clip(1 - rho / .02, 0, 1)), H)      # shoulder scroll
        x, y = X - s * .085, Y + .435; rho = np.hypot(x, y); H = np.where(rho < .048, np.maximum(H, .125 + .015 * np.cos(rho / .048 * 2.4 * np.pi)), H)      # the two little scrolls below
    sw, zt, zb_ = .270, .42, -.315; sd = np.maximum(np.abs(X) - sw, np.maximum(Y - zt, zb_ - Y - .040 * np.clip(1 - np.abs(X) / .10, 0, 1) + .020 * np.abs(np.sin(X * np.pi / sw)) * (np.abs(X) > .10))); F0 = SHIELD
    H = np.where(sd < 0, F0 + (.003 * np.cos(2 * np.pi * X / .0165) if fine else 0) - .012 * np.exp(-((sd + .012) / .004) ** 2), H)
    inn = np.where(Y > -.10, r.rect(X, Y, 0, .02, .130, .165, .012), r.ell(X, Y, 0, -.06, .130, .115)); H = np.where(inn < 0, F0 + r.flat(inn, .004, .024), H)
    for dx, dy in QUINAS if fine else ():
        k = np.where(Y - dy + .005 > -.01, r.rect(X, Y, dx, dy, .035, .043, .004), r.ell(X, Y, dx, dy - .010, .035, .039)); h_ = F0 + .024 + r.flat(k, .004, .024)
        if fine:
            for ax, ay in ((0, 0), (-.016, .017), (.016, .017), (-.016, -.017), (.016, -.017)): h_ = h_ + .008 * np.exp(-((X - dx - ax) ** 2 + (Y - dy - ay) ** 2) / .0062 ** 2)
        H = np.where(k < 0, h_, H)
    for cx, cy in CASTLES if fine else ():      # a castle: broad foot with a dark gate, a ledge, a tower with a window, a wider battlement on top
        foot = r.rect(X, Y, cx, cy - .042, .046, .044); tow = r.rect(X, Y, cx, cy + .034, .031, .036); led = np.minimum(r.rect(X, Y, cx, cy + .004, .051, .009), r.rect(X, Y, cx, cy + .070, .042, .014)); h_ = r.top(r.flat(foot, .006, .024), r.flat(tow, .006, .021), r.flat(led, .004, .027))
        gate = np.maximum(np.where(Y < cy - .048, np.abs(X - cx) - .016, np.hypot(X - cx, Y - cy + .048) - .016), cy - .088 - Y); h_ = np.where(gate < 0, .004, h_)
        if fine: h_ = np.where((np.abs(np.abs(X - cx) - .014) < .005) & (Y > cy + .074), .010, h_); h_ = np.where(r.rect(X, Y, cx, cy + .032, .007, .013) < 0, .008, h_)
        H = np.where(np.minimum(np.minimum(foot, tow), led) < 0, np.maximum(H, F0 + h_), H)
    c.H = np.maximum(c.H, np.where(H > -1, P + H, -9)); return np.where(H > -1, P + H, -9)

def volute_on(c, s, fine):
    """Corner volute (288, 237) and the hollow leaf it grows from: one band, raised along both edges, rises beside the arms, swings over the top and winds in two and a half turns to a pointed boss."""
    X, Z = s * c.X, c.Y; vx, vy, vz = CAP['vol']; R = CAP['vol_r']; N = 2.4; eye = .040; pitch = (R - eye) / N; x, z = X - vx, Z - vz; rho = np.hypot(x, z); a = ((np.radians(100) - np.arctan2(z, x)) % (2 * np.pi)) / (2 * np.pi)
    edge = eye + pitch * (N - a); p = np.clip((edge - rho) / pitch, 0, 9); fr = p % 1.; turn = np.floor(p) + a; chan = lambda f: np.where(f < .24, .5 + .5 * np.cos(np.pi * (f - .11) / .13), 0) ** .6      # ridge along the outer edge of the band
    H = vy + .012 + .030 * chan(fr) + .014 * np.clip((fr - .24) / .76, 0, 1) ** 2 + .010 * np.clip(turn, 0, 3); H = np.where(rho < eye * 1.05, vy + .046, H); H = np.maximum(H, np.where(rho < .052, vy + .104 - 1.5 * np.clip(rho - .014, 0, 1), -9)); H = np.where(rho < edge, H, -9)
    if not fine: H = np.where(rho < edge - .012, vy - .014, -9)      # the light mesh gets its spiral from light_parts
    pts = np.array([(vx + (R - pitch / 2) * np.cos(np.radians(100)), vz + (R - pitch / 2) * np.sin(np.radians(100)), pitch / 2, vy + .012), (.755, 20.930, .046, 1.135), (.672, 20.872, .056, 1.120), (.600, 20.765, .066, 1.105), (.545, 20.63, .070, 1.090), (.492, 20.48, .066, 1.070), (.435, 20.345, .056, .985), (.365, 20.215, .042, .905)])
    P = sdf.spline(pts, 8); d, sd, t = carve.polyline(X, Z, P); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); L /= L[-1]; w, lev = np.interp(t, L, P[:, 2]), np.interp(t, L, P[:, 3]); v = d / w
    C = np.where(v < 1, lev + .046 * np.clip(v, 0, 1) ** 3 * np.interp(t, [0, .85, 1], [1, 1, .4]) - .022 * np.clip((v - .84) / .16, 0, 1) ** 2, -9); return np.maximum(H, C)

LEAF_W = 1.45; LAUREL = [(.17, 20.155, 5, .19, .036), (.20, 20.165, 62, .15, .034), (.29, 20.21, 18, .20, .038), (.33, 20.25, 82, .17, .036), (.40, 20.335, 30, .20, .040), (.425, 20.385, 100, .19, .038), (.465, 20.475, 42, .21, .042), (.475, 20.52, 112, .20, .040),
         (.500, 20.645, 30, .27, .046), (.505, 20.70, 52, .31, .050), (.505, 20.70, 72, .30, .048), (.495, 20.66, 124, .24, .046), (.495, 20.70, 108, .31, .050), (.500, 20.70, 92, .33, .052)]      # leaves beside the arms: foot (u, z), direction in degrees, length, half width
def laurel_line(x, z, a, ln, w):
    a = np.radians(a); b = .10 * ln * (1 if a < np.pi / 2 else -1); return [(x, z), (x + .5 * ln * np.cos(a) - b * np.sin(a) * .5, z + .5 * ln * np.sin(a) + b * np.cos(a) * .5), (x + ln * np.cos(a), z + ln * np.sin(a))]
def laurel_on(c, s, fine):
    """Laurel beside the arms (237, 288): from the foot of the cartouche a branch climbs in the furrow between the arms and the leaf of the volute; at the height of the crown it opens into two bunches of big leaves."""
    stem = [(.13, 20.135), (.30, 20.215), (.415, 20.36), (.475, 20.52), (.500, 20.68), (.505, 20.80)]; c.stroke([(s * x, z) for x, z in stem], .012, .030, lift=.03, k=.006)
    for i, l in enumerate(LAUREL if fine else ()): c.leaf([(s * u, v) for u, v in laurel_line(*l)], l[4] * LEAF_W, .038, lift=.016 + .005 * (i % 3), rib=.30, tip=.40, k=.008)      # the light mesh gets its leaves from light_parts
    if fine:
        for x, z in ((.455, 20.44), (.49, 20.58), (.485, 20.61), (.36, 20.29)): c.blob((s * x, z), .013, .013, .045, lift=.03)

def side_ground(fine, px=.004):
    """The bell with the volutes and their stems, one side as a surface: what the laurel and the arms lie on (c.H), and how far out the leaves start (c.E)."""
    c = carve.Canvas(2.72, 19.76, 21.20, px); X, Z = c.X, c.Y; g = np.minimum(np.sqrt(np.clip(np.interp(Z, *zip(*TR)) ** 2 - X * X, .01, None)), side_out(X) - CAP['block']); c.H = g.copy()
    for s in (-1, 1): c.H = carve.smax(c.H, volute_on(c, s, fine), .012)
    c.E = np.minimum(c.H, side_out(X) - CAP['block'] + .035); return c, g
def side_heights(fine=True, px=.004):
    """One side of the capital between neck and abacus as a single carved surface: distance from the axis at every place along the side (u) and height. Returns heights and the steepness factor."""
    c, g = side_ground(fine, px); Z = c.Y
    for s in (-1, 1): laurel_on(c, s, fine)
    arms_on(c, fine); H = c.H.copy(); H[Z > 21.10] = g[Z > 21.10]
    for _ in range(3): H = relief.blur(np.pad(H, 1, 'edge'), 1)[1:-1, 1:-1]
    gz, gx = np.gradient(H, px); return H, 1 / np.sqrt(1 + gx ** 2 + gz ** 2)

def crown_up(z): return z + .55 * max(z - .06, 0)      # leaves and arches stand taller than first drawn: 288 shows the crown as high as it is wide
def crown3(F_, o, T):
    """Royal crown in the round (288, 236), base centre o, facing -Y before T: a closed circlet, dark and hollow from below; above it a swelling ring of leaves; five arches run up to an orb."""
    P = lambda x, y, z: o + T(V(x, y, crown_up(z))); R = np.column_stack([T(V(1, 0, 0)), T(V(0, 1, 0)), V(0, 0, 1)]); ring = lambda a, b, z, n=25: [P(a * np.cos(t), b * np.sin(t), z) for t in np.linspace(-np.pi - .5, .5, n)]
    F_.add(sdf.ell(P(0, 0, .125), V(.212, .160, .170), R), .01); F_.add(sdf.tube(ring(.205, .150, .030), .030, .020, np.array([p - o for p in ring(1, 1, 0)]), n=2), .008)      # cap, circlet
    F_.add(sdf.tube(ring(.212, .157, .058), .011, n=2), .005); F_.add(sdf.tube(ring(.212, .157, .004), .010, n=2), .005)                                                       # its two rolls
    for i in range(9):
        a = np.radians(-90 + (i - 4) * 23.5); c, sn = np.cos(a), np.sin(a); big = i % 2 == 0
        if big: F_.add(sdf.ell(P(.232 * c, .176 * sn, .118), V(.030, .030, .046)), .012); [F_.add(sdf.ell(P(.232 * np.cos(a + q), .176 * np.sin(a + q), .098), V(.028, .026, .026)), .010) for q in (-.13, .13)]      # leaf of three lobes
        else: F_.add(sdf.ell(P(.226 * c, .170 * sn, .088), .020), .008)                                                                                                       # pearl between
        if big: F_.add(sdf.tube([P(.215 * c, .160 * sn, .13), P(.200 * c, .150 * sn, .190), P(.125 * c, .095 * sn, .238), P(.03 * c, .02 * sn, .252)], [.024, .025, .024, .018], n=4, info=True), .010, disp=lambda X, Y, Z, info: (.005 * np.cos(info[0] / .022 * np.pi)).astype(F))      # arch with pearls
    F_.add(sdf.ell(P(0, 0, .282), .040), .010); F_.add(sdf.tube([P(0, 0, .31), P(0, 0, .345)], [.012, .008]), .006)
    lo, hi, e = sdf.ell(P(0, 0, -.015), V(.182, .127, .100), R); F_.add((lo, hi, lambda X, Y, Z: np.maximum(e(X, Y, Z), F(o[2] - .008) - Z)), .006, sub=True)                                                                                                     # the hollow

FAN = ((.930, 21.455, .110), (1.035, 21.580, .126), (1.165, 21.680, .120))      # corner fan of the abacus: two round lobes and the scroll (along the side, height, radius)
def wave(t):
    """Top line of the abacus along a side, t = 0 middle .. 1 corner: low in the middle, a crest where the corner fan begins, a dip under the fan and up again at the corner."""
    c = CAP; return np.interp(t, *zip(*[(0, c['z_mid']), (.12, 21.365), (.28, 21.385), (.42, 21.44), (.56, 21.515), (.68, c['z_wave']), (.76, 21.50), (.84, 21.42), (.90, 21.41), (.95, 21.44), (1.05, c['z_corner'])])).astype(F)

def capital(h=.007, fine=True):
    """South-east quarter of the capital (x >= 0, y <= 0); the rest is its mirror images. Field heights are above the foot of the marble base. fine=False: the same big forms without beads,
    hatching, pearls and veins; the light mesh is thinned from that one, so no triangle is spent on what the normal map carries."""
    c = CAP; N = int(np.ceil(1.90 / h)); f = sdf.Field((-8 * h, -N * h, c['z0'] - .04), (N * h, 8 * h, 21.98), h); f.pad = 8       # grid points lie exactly on both mirror planes, 8 cells beyond them
    K = c['ab_corner']; sag = K - c['ab_mid']; diag = V(.7071, -.7071, 0); tx = V(.7071, .7071, 0)
    side = lambda X, Y: (-Y - F(c['ab_mid']) - F(sag) * (X / F(K)) ** 2, X - F(c['ab_mid']) - F(sag) * (Y / F(K)) ** 2)      # distance out from the south and the east side of the abacus (sides hollow in plan)
    H, G = side_heights(fine); zc, hz = (19.76 + 21.20) / 2, 21.20 - 19.76; Hf, Gf = lookup(H, 2.72, hz), lookup(G, 2.72, hz)
    def carved(X, Y, Z):      # both sides are the same surface, meeting on the corner line
        X, Y = np.abs(X), np.abs(Y); a, u = np.maximum(X, Y), np.minimum(X, Y); return np.maximum((a - Hf(u, Z - F(zc))) * Gf(u, Z - F(zc)), Z - F(21.10)) * F(.9)
    f.add((V(-.06, -1.88, 19.76), V(1.88, .06, 21.10), carved), .001, m=.06)
    f.add(turned(c['cushion']), .001)                                                                                                         # cushion the king's drum stands on
    OFF = [(20.72, -.155), (20.93, -.152), (21.00, -.140), (21.06, -.115), (21.12, -.078), (21.165, -.042), (21.19, -.022), (21.196, -.010), (21.246, -.010), (21.250, -.034), (21.264, -.034), (21.268, 0), (21.7, 0)]
    def abacus(X, Y, Z):
        ds, de = side(X, Y); u = np.where(ds > de, X, Y); d = np.maximum(ds, de); t = np.maximum(np.abs(X), np.abs(Y)) / F(K)
        tong = F(.013) * (np.abs(np.cos(u * F(np.pi / .046))) ** F(.6) - 1) * ((Z > 21.196) & (Z < 21.248)) if fine else 0                         # row of small tongues under the edge
        top = wave(t); lip = F(.011) * np.exp(-((Z - top + F(.014)) / F(.012)) ** 2) * (Z > 21.3)                                                 # rounded lip along the top line
        return np.maximum(np.maximum(d - np.interp(Z, *zip(*OFF)).astype(F) - tong - lip, Z - top), F(20.72) - Z) * F(.8)
    f.add((V(-.06, -1.90, 20.72), V(1.90, .06, 21.60), abacus), .003)
    f.add((V(-.06, -1.05, 21.34), V(1.05, .06, 21.60), lambda X, Y, Z: np.maximum(np.maximum(-Y, X) - F(1.05), F(21.35) - Z)), .01, sub=True); f.add(turned(c['cushion']), .001)      # the inside of the abacus lies lower than its wavy front
    # shell under each corner: a deep niche with eight round channels fanning up from its foot, a leaf with a rolled edge lying round its arch (236, 288)
    foot = diag * .90 + V(0, 0, 19.98); cc = diag * 1.20 + V(0, 0, 20.06)
    def ribs(X, Y, Z, info):
        u = (X - F(foot[0])) * F(tx[0]) + (Y - F(foot[1])) * F(tx[1]); v = np.maximum(Z - F(foot[2]), .01) + np.maximum((X * F(diag[0]) + Y * F(diag[1])) - F(.90), 0) * F(.6)
        return (F(.075) * np.abs(np.sin(8 * np.arctan2(u, v))) ** F(.7) * np.clip(np.hypot(u, v) / F(.20), 0, 1) - F(.03)).astype(F)
    f.add(sdf.ell(cc, V(.385, .415, .36), np.column_stack([diag, tx, V(0, 0, 1)])), .010, sub=True, disp=ribs)
    arc = []
    for a in np.linspace(-1, 1, 23):
        z = 20.06 + .375 * np.sqrt(max(1 - abs(a) ** 2.3, 0)); u = .425 * a; rr = np.interp(z, *zip(*TR)) + .02; q = min(rr, 1.20); s_ = np.sqrt(max(q * q - u * u, .3)); arc.append(diag * s_ + tx * u + V(0, 0, z))
    f.add(sdf.tube(arc, .044, .026, V(.7071, -.7071, -.9), n=3), .014); f.add(sdf.tube([p - V(0, 0, .035) - .01 * diag for p in arc], .019, n=3), .006)
    # collar: 24 upright leaves standing shoulder to shoulder, each round tip bent over outwards; one skin right round the neck
    nl = c['n_leaf']; z0, z1 = c['z0'], c['leaf_top']
    def collar(X, Y, Z):
        th = np.arctan2(Y, X) * F(nl / (2 * np.pi)); v = np.abs(th - np.floor(th) - F(.5)) * 2; wd = np.interp(Z, [z0, 19.93, 19.98, 20.02, 20.05], [1.0, 1.0, .94, .80, .72]).astype(F); core = np.interp(Z, [z0, 19.92, 19.98, 20.03, z1], [.868, .884, .905, .945, .975]).astype(F); q = np.clip(1 - (v / wd) ** 2, 0, 1)
        r_ = core + F(.026) * np.sqrt(q) - F(.014) * np.exp(-(v / F(.10)) ** 2) * (Z < 20.0) + (F(.006) * np.cos((Z - v * F(.06)) * F(2 * np.pi / .045)) * (v > .15) * (Z < 20.0) if fine else 0); r_ = np.where(v < wd, r_, core - F(.055)); return np.maximum((np.sqrt(X * X + Y * Y) - r_) * F(.6), np.maximum(F(z0 - .03) - Z, Z - F(20.060) + F(.060) * v * v))
    f.add((V(-.06, -1.05, z0 - .03), V(1.05, .06, z1), collar), .008)
    for i in range(nl // 4): a = np.radians((i + .5) * 360 / nl); e = V(np.sin(a), -np.cos(a), 0); sd = V(np.cos(a), np.sin(a), 0); f.add(sdf.ell(e * .992 + V(0, 0, 20.028), V(.080, .046, .034), np.column_stack([sd, unit(e - V(0, 0, .35)), np.cross(sd, unit(e - V(0, 0, .35)))])), .014)
    # the leaf that rolls out under the two volutes at the corner
    zz = lambda a, z: diag * a + V(0, 0, z); f.add(sdf.tube([zz(1.18, 20.50), zz(1.31, 20.555), zz(1.41, 20.54), zz(1.455, 20.485), zz(1.445, 20.43), zz(1.40, 20.405)], [.11, .135, .145, .135, .11, .07], [.04, .038, .034, .030, .028, .02], np.array([V(0, 0, 1), V(.2, -.2, 1), V(.7, -.7, .8), V(.7, -.7, 0), V(.5, -.5, -.8), V(0, 0, -1)]), n=5), .020)
    for T in (ID, MIR):
        ex, out_ = T(V(1, 0, 0)), T(V(0, -1, 0)); fine and crown3(f, T(V(0, -1.235, c['crown_z'] + .005)), T)
        for s_ in (-1, 1):                                                                                                                # the flower on the abacus: two small spirals and a pointed stalk
            g = T(V(s_ * .10, -c['ab_mid'] - .012, 21.413)); f.add((g - .12, g + .12, lambda X, Y, Z, g=g: (lambda rho, w_: np.maximum(np.maximum(rho - F(.064), w_ - F(.030) + F(.018) * ((rho > .026) & (rho < .048)) - F(.020) * np.clip(1 - rho / F(.024), 0, 1)), -w_ - F(.07)) * F(.8))(np.sqrt(((X - F(g[0])) * F(ex[0]) + (Y - F(g[1])) * F(ex[1])) ** 2 + (Z - F(g[2])) ** 2), (X - F(g[0])) * F(out_[0]) + (Y - F(g[1])) * F(out_[1]))), .003)
            f.add(sdf.tube([T(V(s_ * .055, -c['ab_mid'] - .014, 21.37)), T(V(s_ * .022, -c['ab_mid'] - .018, 21.30)), T(V(0, -c['ab_mid'] - .02, 21.27))], .013, n=3), .005)
        f.add(sdf.tube([T(V(0, -c['ab_mid'] - .012, 21.28)), T(V(0, -c['ab_mid'] - .012, 21.40)), T(V(0, -c['ab_mid'] - .012, 21.46))], [.022, .024, .008], .02, T(V(0, -1, 0)), n=4), .005)
        # flat carved fan standing on the corner: two round lobes with ball-ended stems and a scroll at the top of the corner; the two faces meet on the corner line
        CC = FAN; root = (1.235, 21.44); thin = 0 if fine else .008
        def sdp(u, v):
            d = np.minimum.reduce([np.sqrt((u - a) ** 2 + (v - b) ** 2) - q + thin for a, b, q in CC]); return np.minimum(d, np.maximum(np.maximum(u - 1.29, 21.38 - v), v - 21.66 + (1.25 - u) * .9)).astype(F)
        def Hfan(u, v):
            out = np.full(np.broadcast(u, v).shape, .006, F)
            hollow = (side_out(np.clip(u, 0, K)) - K).astype(F)      # the fan lies on the hollow side of the abacus, not on a flat plane before it
            if not fine: return out - F(.016) + hollow
            for i, (a, b, q) in enumerate(CC[:2]):
                rho = np.sqrt((u - a) ** 2 + (v - b) ** 2); own = rho < q; e = np.array([a - root[0], b - root[1]]); L_ = np.hypot(*e); e = e / L_; along = (u - root[0]) * e[0] + (v - root[1]) * e[1]; off_ = np.abs(-(u - root[0]) * e[1] + (v - root[1]) * e[0])
                rim = .024 * np.exp(-((rho - q + .014) / .011) ** 2); dish = np.maximum(rim, 0); stem = (.020 if fine else 0) * np.exp(-(off_ / .010) ** 2) * (along > 0) * (along < L_); ball = .036 * np.sqrt(np.clip(1 - (rho / .026) ** 2, 0, 1))
                out = np.where(own | ((along > 0) & (along < L_) & (off_ < .04)), np.maximum(np.where(own, dish, out), np.maximum(stem, ball)), out)
            a, b, q = CC[2]; rho = np.sqrt((u - a) ** 2 + (v - b) ** 2); ang = np.arctan2(v - b, u - a); p = (rho - .02) / .046 - ang / (2 * np.pi); fr = p - np.floor(p); sc = .040 - .028 * np.sin(np.pi * np.clip((fr - .3) / .7, 0, 1)) + .02 * np.clip(1 - rho / .026, 0, 1); return (np.where(rho < q, sc, out) + hollow).astype(F)
        f.add(_slab(T, K, Hfan, sdp), .004)
    f.add(sdf.tube([diag * 1.62 + V(0, 0, 21.70), diag * 1.80 + V(0, 0, 21.715), diag * 1.845 + V(0, 0, 21.685)], [q - (0 if fine else .012) for q in (.066, .062, .040)], n=3), .020)      # the scroll goes round the corner as a short roll
    f.add(sdf.tube([diag * 1.55 + V(0, 0, 21.425), diag * 1.79 + V(0, 0, 21.455), diag * 1.835 + V(0, 0, 21.430)], [q - (0 if fine else .012) for q in (.05, .06, .035)], [q - (0 if fine else .008) for q in (.02, .022, .014)], V(0, 0, 1), n=3), .012)      # the leaf edge that caps the corner below it
    d = f.d; d[1:-1, 1:-1, 1:-1] = .4 * d[1:-1, 1:-1, 1:-1] + .1 * (d[2:, 1:-1, 1:-1] + d[:-2, 1:-1, 1:-1] + d[1:-1, 2:, 1:-1] + d[1:-1, :-2, 1:-1] + d[1:-1, 1:-1, 2:] + d[1:-1, 1:-1, :-2])      # soft edges, no voxel steps
    return f

def light_parts():
    """What the light mesh of the capital gets as built geometry instead of thinned voxels, because thinning breaks its thin edges: the wound bands of the eight volutes and corner scrolls, the
    lobes of the corner fans, the castles and small shields. All of it is sunk into the thinned body (capital(fine=False) leaves the place flat). Returns (verts, triangles)."""
    import geo
    c = CAP; K = c['ab_corner']; out = []; vx, vy, vz = c['vol']
    def sheet(P, shut=False, to=(0, -1.)):      # rows of points (u, distance out, height) -> strip that looks outwards (towards `to`); shut: it goes all round
        P = np.asarray(P, float); m, n = P.shape[:2]; v = P.reshape(-1, 3) * [1, -1, 1]; f = [(i * n + k, i * n + k + 1, i * n + n + k + 1, i * n + n + k) for i in range(m - 1) for k in range(n - 1)]; out.append((v, geo.outward(v - v.mean(0), f) if shut else geo.outward(v, f, to)))
    def wound(s, u0, z0, R, N, eye, th0, way, lev, ridge, rise, back, n):      # band with a raised outer edge, winding N turns inwards from the angle th0; a pointed boss in the middle
        pitch = (R - eye) / N; rows = []
        for t in np.linspace(0, N, int(n * N) + 1):
            a = np.radians(th0) + way * 2 * np.pi * t; e = eye + pitch * (N - t); rows.append([(s * (u0 + (e - pitch * f) * np.cos(a)), lev + rise * t + h if f or i else (back if t < 1.05 else lev + rise * (t - 1)), z0 + (e - pitch * f) * np.sin(a)) for i, (f, h) in enumerate(((0, 0), (0, ridge * .88), (.12, ridge), (.27, .003), (1.02, .012)))])
        sheet(rows); a = np.linspace(0, 2 * np.pi, 10); top = lev + rise * N; sheet([[(s * (u0 + r * np.cos(q)), top + h, z0 + r * np.sin(q)) for q in a] for r, h in ((eye * 1.45, -.02), (eye * 1.3, ridge * .55), (eye * .92, ridge * .75 + eye * .22), (eye * .42, ridge * .75 + eye * .98), (.002, ridge * .75 + eye * 1.12))])      # blunt cone (288)
    def block(x0, x1, z0, z1, h):      # on the leaning shield
        e = .006; P = lambda u, z, h: (u, arms_plane(z)[0] + SHIELD + h, z); q = lambda e: [(x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e), (x0 + e, z0 + e)]; sheet([[P(u, z, -.01) for u, z in q(0)], [P(u, z, h) for u, z in q(e)]]); sheet([[P(x0 + e, z0 + e, h), P(x1 - e, z0 + e, h)], [P(x0 + e, z1 - e, h), P(x1 - e, z1 - e, h)]])
    zm = (c['sh_tip'][1] + c['sh_top'][1]) / 2
    for s in (-1, 1):
        wound(s, vx, vz, c['vol_r'], 2.4, .040, 100, -1, vy + .012, .030, .010, vy - .09, 16)
        us = np.concatenate([a - q * np.cos(np.linspace(0, np.pi, 8)) for a, b, q in FAN]); us = np.unique(np.round(us[us < 1.283], 3)); us = us[np.concatenate([[True], np.diff(us) > .008])]      # the fan: one plate with a rim, its outline = the lobes together
        lo_ = wave(us / K) - .03; hi_ = np.maximum([max(b + np.sqrt(max(q * q - (u - a) ** 2, 0)) if abs(u - a) <= q else 0 for a, b, q in FAN) for u in us], lo_ + .008); L = lambda k, h: [(s * u, side_out(u) + .008 + h, t - min(k, (t - l) * .5)) for u, t, l in zip(us, hi_, lo_)]
        sheet([L(0, -.06), L(.003, .014), L(.016, .016), L(.028, 0), [(s * u, side_out(u) + .008, l) for u, l in zip(us, lo_)]])
        a, b, q = FAN[2]; wound(s, a, b, q, 1.7, .026, -50, 1, side_out(a) + .012, .022, .004, K - .07, 12)
    for x, y in CASTLES:
        z = y + zm; block(x - .045, x + .045, z - .086, z + .010, .022); block(x - .036, x + .036, z + .010, z + .083, .020)      # foot and tower; gate, ledges and battlements are in the pictures
    for x, y in QUINAS:
        z = y + zm; P = lambda u, w, h: (x + u, arms_plane(z + w)[0] + SHIELD + .024 + h, z + w); q = [(-.035, .043), (-.035, -.020), (-.022, -.040), (0, -.049), (.022, -.040), (.035, -.020), (.035, .043), (-.035, .043)]; sheet([[P(u, w, -.01) for u, w in q], [P(u, w, .020) for u, w in q]]); sheet([[P(u, w, .020) for u, w in ((-.035, .043), (0, .043), (.035, .043))], [P(u, w, .020) for u, w in ((-.035, -.020), (0, -.049), (.035, -.020))]])
    c_, _ = side_ground(False, .008); xs, zs = c_.X[0], c_.Y[:, 0]; E = c_.E.copy()
    E = relief.blur(np.pad(E, 24, 'edge'), 24)[24:-24, 24:-24]      # calm ground: a leaf bridges the steps below it
    ground = lambda u, z, E=E: E[np.clip(np.searchsorted(zs, z), 0, len(zs) - 1), np.clip(np.searchsorted(xs, abs(u)), 0, len(xs) - 1)]
    for s in (-1, 1):
        for i, l in enumerate(LAUREL):      # a leaf: folded along the middle, its edges sunk into what lies below, the tip standing a little off
            P = carve.curve(laurel_line(*l)); P = P[np.round(np.array([0, .30, .62, .86, 1]) * (len(P) - 1)).astype(int)]; d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; rows = []
            for (u, z), (dx, dz), w, h in zip(P, d, (.45, 1.0, .96, .62, .22), (.018, .034, .038, .026, .004)): rows.append([(s * a_, (ground(a_, b_) + .016 + .005 * (i % 3) + (h if k in (-.60, .60) else h * .62) if abs(k) < 1 else min(ground(a_, b_), ground(a_, b_, c_.E)) - .02), b_) for k in (-1, -.60, 0, .60, 1) for a_, b_ in [(u - dz * w * k * l[4] * LEAF_W, z + dx * w * k * l[4] * LEAF_W)]])
            sheet(rows)
    # crown (crown3 without pearls): one skin from the dark hollow below over the circlet; cap, leaves, arches, orb
    zc = c['crown_z'] + .005; Q = lambda a, rx, ry, z: (rx * np.cos(a), 1.235 - ry * np.sin(a), zc + crown_up(z)); arc = np.linspace(-1.5 * np.pi, .5 * np.pi, 21)
    sheet([[Q(a, .205 * k + e, .150 * k + e, z) for a in arc] for k, e, z in ((.02, 0, .075), (.88, 0, .075), (.90, 0, -.006), (1, .008, -.008), (1, .020, .004), (1, .012, .018), (1, .012, .044), (1, .021, .058), (.98, 0, .072))], True)
    sheet([[Q(a, .212 * np.cos(t), .160 * np.cos(t), .125 + .105 * np.sin(t)) for a in arc[::2]] for t in np.radians((-32, 5, 35, 62, 88))], True)
    for i in range(9):
        a = np.radians(-90 + (i - 4) * 23.5); big = i % 2 == 0; lobe = ((0, -.034), (.026, -.030), (.052, -.012), (.050, .010), (.026, .016), (.026, .040), (0, .056), (-.026, .040), (-.026, .016), (-.050, .010), (-.052, -.012), (-.026, -.030), (0, -.034)) if big else [(.024 * np.sin(t), -.024 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 8)]
        z0_ = .108 if big else .088; sheet([[Q(a + k * x / .20, .212 + h, .157 + h, z0_ + k * z) for x, z in lobe] for k, h in ((1, -.050), (.92, .022 + .012 * big), (.03, .034 + .012 * big))], to=(np.cos(a), np.sin(a)))
        if big: A = [(.222, .165, .13), (.208, .156, .195), (.130, .098, .243), (.03, .02, .262)]; sheet([[Q(a + dx / max(rx, .06), max(rx - .05 * (dx != 0), .001), max(ry - .05 * (dx != 0), .001), z - .022 * (dx != 0)) for dx in (-.024, 0, .024)] for rx, ry, z in A], to=(np.cos(a), np.sin(a)))
    sheet([[(r * np.cos(t), 1.235 - r * np.sin(t), zc + crown_up(z)) for t in np.linspace(0, 2 * np.pi, 9)] for r, z in ((.022, .245), (.040, .275), (.036, .300), (.012, .318), (.009, .352), (.001, .356))])
    dg, tg = V(.7071, -.7071, 0), V(.7071, .7071, 0)
    def roll(*rows):      # (out along the diagonal, height, half width, half thickness) -> round-ended roll over the corner
        w = np.linspace(0, 2 * np.pi, 13); P = np.array([[dg * o_ + tg * a * np.cos(t) + V(0, 0, z + b * np.sin(t)) for t in w] for o_, z, a, b in rows]); v = P.reshape(-1, 3); n = 13; f = [(i * n + k, i * n + k + 1, i * n + n + k + 1, i * n + n + k) for i in range(len(P) - 1) for k in range(n - 1)]; out.append((v, geo.outward(v - v.mean(0), f)))
    roll((1.52, 21.69, .062, .062), (1.70, 21.71, .066, .066), (1.80, 21.715, .064, .064), (1.845, 21.70, .050, .052), (1.868, 21.69, .026, .028), (1.872, 21.688, .001, .001))
    roll((1.50, 21.42, .055, .018), (1.70, 21.445, .062, .021), (1.80, 21.455, .060, .022), (1.845, 21.44, .042, .018), (1.866, 21.43, .020, .010), (1.870, 21.428, .001, .001))
    v, f = geo.join(out); v, f = geo.join([(geo.turn(v, 90 * k), f) for k in range(4)]); return v.astype(F), np.array([t for a, b, c_, d in f for t in ((a, b, c_), (a, c_, d))], np.int32)

def _slab(T, K, H, outline, back=.120, hmax=.07):
    """Upright carved slab standing on a side of the abacus: u along the side, v = height; the relief faces outwards."""
    ex, o_ = T(V(1, 0, 0)), T(V(0, -1, 0)); c = np.array([a * ex + b * o_ + V(0, 0, z) for a in (.84, 1.32) for b in (K - back - .03, K + hmax) for z in (21.34, 21.82)])
    def fn(X, Y, Z):
        u = X * F(ex[0]) + Y * F(ex[1]); w = X * F(o_[0]) + Y * F(o_[1]) - F(K); return np.maximum(np.maximum(w - H(u, Z), F(-back) - w), outline(u, Z)) * F(.8)
    return c.min(0), c.max(0), fn

def unfold4(f):
    """The whole capital from its south-east quarter: (distances on the full grid, its lowest corner)."""
    p = f.pad; q = f.d[p:, :f.n[1] - p, :]; d = np.concatenate([q[:0:-1], q], 0); d = np.concatenate([d, d[:, -2::-1]], 1); n = q.shape[0] - 1; return d, V(-n * f.h, -n * f.h, f.lo[2])

def quads(d, lo, h):
    """Surface of a distance array as quads (inside Blender: uses its openvdb). Counter-clockwise seen from outside."""
    import openvdb
    b = .04; g = openvdb.FloatGrid(background=b); g.copyFromArray(np.clip(d, -b, b)); p, q = g.convertToQuads(0.); return (p * h + lo).astype(F), q.astype(np.int32)

# ---------------------------------------------------------------- bronze wreath on the south side (204)
def wreath(h=.004):
    """Laurel wreath standing on the edge of the lower pedestal's cornice (204, enlarged): a fat ring 0.46 m across of overlapping leaves with berries; a broad ribbon wound through its foot,
    a loop of it lying inside the ring; on both sides the ribbon rises to a third of the height, folds over, comes back and ends in a fork with small knobs."""
    import model
    yc = -(model.LP['A'] + .165); z0 = model.LP['z_corn']; R, rt = .184, .045; zc = z0 + R + rt + .012; f = sdf.Field((-.50, yc - .15, z0 - .02), (.50, yc + .11, zc + R + rt + .05), h); rng = np.random.RandomState(4)
    def laurel(X, Y, Z):      # plain core; the leaves on it are single flat pieces (wreath_leaves)
        rho = np.sqrt(X * X + (Z - F(zc)) ** 2); return np.sqrt((rho - F(R)) ** 2 + (Y - F(yc)) ** 2) - F(rt - .012)
    m_ = R + rt + .03; f.add((V(-m_, yc - rt - .03, zc - m_), V(m_, yc + rt + .03, zc + m_), laurel), .002)
    up = V(0, -1, .15)
    edge = lambda X, Y, Z, info: (-.0022 * (np.abs(np.abs(np.sin(info[1])) - .82) < .08) - .0012 * (np.sin(info[0] * 420) > .75)).astype(F)      # raised edge and fine cross ribs
    def ribbon(pts, wd, nrm, k=.004, th=.0065): f.add(sdf.tube([V(x, yc + y, z0 + z) for x, y, z in pts], wd, th, np.array([V(*q) for q in nrm]), n=6, info=True), k, disp=edge)
    for s in (-1, 1):      # beside the ring: the ribbon rises flat against it, folds over and comes back underneath; its end is forked, a small knob on each point
        ribbon([(s * .05, -.050, .034), (s * .14, -.066, .044), (s * .225, -.062, .108), (s * .300, -.052, .168), (s * .345, -.040, .176), (s * .362, -.034, .140), (s * .325, -.040, .092), (s * .285, -.050, .050), (s * .300, -.075, .026), (s * .355, -.085, .030)],
               [.038, .040, .041, .041, .040, .039, .038, .036, .032, .034], [(0, -1, .2), (-s * .3, -1, .5), (-s * .5, -.8, .6), (-s * .4, -.5, .8), (s * .6, -.2, .8), (s, -.2, -.1), (s * .7, -.5, -.6), (s * .4, -.8, .1), (0, -.7, .7), (0, -.7, .7)])
        for dz, dy in ((.056, -.080), (.010, -.112)): f.add(sdf.tube([V(s * .345, yc - .085, z0 + .030), V(s * .392, yc + (dy - .085) / 2, z0 + (dz + .030) / 2), V(s * .425, yc + dy, z0 + dz)], [.024, .018, .006], .006, V(0, -.7, .7), n=5), .006); f.add(sdf.ell(V(s * .430, yc + dy, z0 + dz + .002), .0105), .003)
        ribbon([(s * .015, -.062, .035), (s * .055, -.074, .070), (s * .100, -.064, .108), (s * .128, -.015, .135)], [.036, .039, .038, .034], [(0, -1, .2), (0, -1, .1), (s * .3, -1, .1), (s, -.3, .3)])      # wound round the foot of the ring
    ribbon([(-.030, -.050, .075), (-.095, -.042, .125), (-.088, -.034, .180), (-.010, -.030, .222), (.070, -.032, .250), (.116, -.034, .222), (.085, -.036, .172), (.020, -.030, .140)], [.034, .037, .037, .036, .036, .036, .033, .028], [(0, -1, .2), (-.7, -.9, .1), (-.5, -.9, .3), (-.3, -1, .5), (.1, -.8, .7), (1, -.5, .1), (.3, -.8, -.5), (0, -.8, -.5)])      # the loop inside the ring
    f.add(sdf.ell(V(0, yc - .012, zc + R - .034), V(.030, .040, .024)), .003)      # clasp at the top of the ring
    f.add(sdf.ell(V(0, yc - .075, z0 + .062), V(.034, .024, .028)), .006)
    return f

def wreath_leaves(light=False):
    """Flat laurel leaves lapping over each other round the ring of the wreath (204), from the ribbon at its foot up both halves to the top: (verts, faces), fine or light."""
    import model
    from solids import Solids
    yc = -(model.LP['A'] + .165); z0 = model.LP['z_corn']; R, rt = .184, .045; zc = z0 + R + rt + .012; s = Solids(); rng = np.random.RandomState(4); r = rt - .006
    for q in (-1, 1):
        for c in range(13):
            for j in range(8):      # x = place along the half ring (angle from its foot), y = place round its section; h = height over the core
                x = .22 + (c + .5 * (j % 2)) * .222; y = (j + .5) * np.pi / 4 + rng.uniform(-.08, .08); e = rng.uniform(-.25, .25); ln = .36
                if x < 2.95: s.leaf([(x, q * y), (x + ln * .5, q * (y + e * .5)), (x + ln, q * (y + e))], .33, .0045, [-.003, .004 + .003 * rng.rand(), .008 + .005 * rng.rand()], tip=.10, nl=3)
    V, Q, n = [], [], 0
    for i, p in enumerate(s.L if light else s.F):
        v, f = p[:2]; q = 1 if v[:, 1].mean() > 0 else -1; al, b = v[:, 0] * q, v[:, 1]; d = r + v[:, 2]; rho = R + d * np.cos(b); V.append(np.column_stack([rho * np.sin(al), yc - d * np.sin(b), zc - rho * np.cos(al)])); Q.append(f + n); n += len(v)
    V, Q = np.vstack(V), np.vstack(Q); c = V[Q].mean(1); a = np.arctan2(c[:, 0], zc - c[:, 2]); o = c - np.column_stack([R * np.sin(a), np.full(len(c), yc), zc - R * np.cos(a)]); m = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, -1]] - V[Q[:, 1 if Q.shape[1] == 4 else 0]]); bad = (m * o).sum(1) < 0; Q[bad] = Q[bad][:, ::-1]; return V, Q
