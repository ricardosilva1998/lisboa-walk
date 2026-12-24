# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The running newsboy of the Eduardo Coelho monument (photos 751, 1217, 747, 1226), bronze, with the plate he stands on. Frame of model.py: metres, z up, he runs to -y, x = his left.
boy(h) -> Field, h = cell in metres; boy_head(h), boy_hands(h), boy_paper(h), boy_feet(h) = small fields to judge the fine parts in cells of .006 to .010. Face invented. Tools of other parts are imported, read only."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'arch_men') if str(P_ / k) not in sys.path]
from east import *
from top import crest
Y = A(0, 1, 0); S = .83; MOVE = A(0, .35, -.16)      # everything here is worked out round a standing foot at (0, -2.30, .80); the last line of boy() moves it to model.BOY
BOX = ((-.42, -2.78, .72), (.50, -1.80, 2.27))

def wear(F, line, R, folds=(), front=-Y, rings=(), end=None, k=.012, power=2.2, top=.0):
    """Solid loose cloth round a line, from its upper edge to its hem. R = (across, in front, behind) at every point; front = where angle 0 looks (one vector or one per point), positive angles to his left on a line that runs down.
    folds = [((part of the length, degrees) points, height, width)]: ridges, soft on one side, steep with a hollow on the other (minus width = other side); rings = [(from, to, number, height)] knitted ribs; end = (wall, depth): an open hem, hollow that deep."""
    line = np.asarray(line, float); m = len(line); q = np.column_stack([line, np.asarray(R, float), np.broadcast_to(np.asarray(front, float), (m, 3))]); q = spline(q, 9) if m > 2 else q; P, W, N = q[:, :3], q[:, 3:6], q[:, 6:]
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = l[-1]; T = np.gradient(P, l, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; E1 = N - T * (N * T).sum(1)[:, None]; E1 /= np.linalg.norm(E1, axis=1)[:, None]; E2 = np.cross(E1, T); rm = W.mean()
    na, ns = 361, 200; aa, ss = np.meshgrid(np.linspace(-np.pi, np.pi, na), np.linspace(0, 1, ns), indexing='ij'); tab = np.zeros((na, ns))
    for pts, H, w in folds:
        ln = np.array([(np.radians(a), s) for s, a in pts], float); ln = spline(ln, 6) if len(ln) > 2 else np.linspace(ln[0], ln[1], 9); sc = A(rm, L); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ln, axis=0) * sc, axis=1))]; best = np.full(aa.shape, 9.); x, e = np.zeros_like(aa), np.zeros_like(aa)
        for sh in (-2 * np.pi, 0, 2 * np.pi):
            for i in range(len(ln) - 1): a, b = (ln[i] + (sh, 0)) * sc, (ln[i + 1] - ln[i]) * sc; ox, oz = aa * rm - a[0], ss * L - a[1]; t = np.clip((ox * b[0] + oz * b[1]) / (b @ b + 1e-12), 0, 1); ox, oz = ox - t * b[0], oz - t * b[1]; d = np.hypot(ox, oz); n = d < best; best[n] = d[n]; x[n] = (d * np.sign(b[1] * ox - b[0] * oz))[n]; e[n] = ((c[i] + t * np.hypot(*b)) / c[-1])[n]
        tab += 1.4 * H * smooth(0, .25, e) * smooth(0, .25, 1 - e) * crest(x / (.85 * w), .9)
    for s0, s1, n, H in rings: tab += H * (np.abs(np.sin(np.pi * n * (ss - s0) / (s1 - s0))) - .3) * (ss > s0) * (ss < s1)
    r_ = W.max() + .05; lo, hi = P.min(0) - r_, P.max(0) + r_; sl, X_ = F.box(lo, hi, 0); sh = F.d[sl].shape
    if 0 in sh: return
    p = np.stack([np.broadcast_to(x, sh).ravel() for x in X_], 1).astype(float); best = np.full(len(p), 9e9); idx = np.zeros(len(p), int); f = np.zeros(len(p))
    for i in range(len(P) - 1):
        d = P[i + 1] - P[i]; t = np.clip((p - P[i]) @ d / (d @ d), 0, 1); q = ((p - P[i] - t[:, None] * d) ** 2).sum(1); n = q < best; best[n] = q[n]; idx[n] = i; f[n] = t[n]
    mix = lambda G: G[idx] * (1 - f[:, None]) + G[idx + 1] * f[:, None]; v = p - mix(P); e1, e2, w = mix(E1), mix(E2), mix(W); y, x = (v * e1).sum(1), (v * e2).sum(1); rho = np.hypot(x, y) + 1e-6; a = np.arctan2(x, y); s = (l[idx] * (1 - f) + l[idx + 1] * f) / L
    rad = ((np.abs(x / rho) / w[:, 0]) ** power + (np.abs(y / rho) / np.where(y > 0, w[:, 1], w[:, 2])) ** power) ** (-1 / power); i, j = (a + np.pi) / (2 * np.pi) * (na - 1), s * (ns - 1); i0, j0 = np.minimum(i.astype(int), na - 2), np.minimum(j.astype(int), ns - 2); u, t = i - i0, j - j0
    d0 = rho - rad; d = (d0 - ((tab[i0, j0] * (1 - u) + tab[i0 + 1, j0] * u) * (1 - t) + (tab[i0, j0 + 1] * (1 - u) + tab[i0 + 1, j0 + 1] * u) * t)) * .85; d = np.maximum(d, -((p - P[0]) @ T[0]) - top); e = (p - P[-1]) @ T[-1]; e = e + .004 * np.sin(3 * a + 1); d = np.maximum(d, e)
    if end: d = np.maximum(d, -np.maximum(d0 + end[0], -e - end[1]))
    d = d.reshape(sh).astype(f4); b = F.d[sl]; h = np.maximum(f4(k) - np.abs(b - d), 0); F.d[sl] = np.minimum(b, d) - h * h / f4(4 * k)

def ring(c, axis, front, rx, ry, n=33, tilt=0.):
    """Closed loop round c, across `axis`; half width rx to the sides, ry to the front."""
    u = unit(axis); f = unit(np.asarray(front, float) - u * (np.asarray(front) @ u)); l = np.cross(f, u); a = np.linspace(0, 2 * np.pi, n); return c + np.outer(np.cos(a) * ry, f) + np.outer(np.sin(a) * rx, l) + np.outer(tilt * np.cos(a), u)

def body(F):
    def edit(b): b.long.update(neck=1.25, clavL=.84, clavR=.84, scapL=.84, scapR=.84); [b.v.__iadd__(b.W[:, [b.names.index(f)]] * (b.v - b.bones[f][0]) * A(.04, q, .04)) for f, q in (('footL', .10), ('footR', .24))]; b.shrink(tuple(f + str(i) + 'L' for f in ('thumb', 'index', 'middle', 'ring', 'little') for i in (1, 2, 3)), 'middle1L', .9)
    up = A(.02, -.27, 1)
    M, b, W = person('male', S, (.040, -2.440, 1.495), sq((-.05, -1, 0), (0, -.06, 1)), sq((-.05, -1, 0), (.0, -.37, 1)), sq((-.03, -1, 0), (-.05, -.49, 1)), sq((-.25, -1, 0), (-.05, -.85, 1)), sq((-.62, -.80, .04), (-.06, -.14, 1)),
        {-1: dict(wrist=(-.212, -2.385, 1.535), pole=(-.15, 1, .1), hand=(-.02, -.12, -1), palm=(1, .15, 0), curl=((1.25, 1.45, .8), (1.3, 1.5, .85), (1.35, 1.5, .85), (1.4, 1.5, .85)), thumb=(.55, .6), girdle=.35), 1: dict(wrist=(.250, -2.372, 1.440), pole=(.4, 1, .1), hand=(-.05, -1, -.05), palm=(.0, -.05, 1), curl=((1.15, .40, .2), (1.2, .45, .2), (1.25, .5, .2), (1.3, .5, .2)), thumb=(.3, .3), girdle=.35)},
        {-1: ((.005, -2.090, 1.062), (-.15, -1, -.8), (-.10, -.10, -1)), 1: ((.075, -2.295, .858), (.10, -1, 0), (.06, -1, -.02))}, {**YOUNG, 'nose': .45, 'big': .92, 'cheekw': 1.0, 'jaww': .93, 'low': -.003}, (('chest', .9), ('hand', 1.1), ('footL', 1.16), ('footR', 1.22), ('shin', 1.12)), 1.03, edit)
    for v, f in M: F.solid(v, f, .006)
    return b, W, lambda n: W(b.head_of(n))

def clothes(F, J, b, W):
    T = lambda p, w, t=None, n=None, k=.02, m=6, **kw: F.add(tube(p, w, t, n, m), k, **kw)
    sR, sL, nk, ch, pv = J('upperR'), J('upperL'), J('neck'), J('chest'), J('pelvis'); u = unit(nk - pv)
    # trousers: seat, both legs, the rolled cuffs
    hR, kR, aR, hL, kL, aL = (J(q) for q in ('thighR', 'shinR', 'footR', 'thighL', 'shinL', 'footL'))
    wear(F, [pv + u * .13, pv + u * .05, pv - Z * .035, pv - Z * .11], [(.118, .092, .098), (.120, .094, .108), (.118, .088, .110), (.085, .068, .080)], SEAT, k=.02)
    lR = [hR + Z * .03, hR + (kR - hR) * .5, kR + (kR - (hR + aR) / 2) * .05, kR + (aR - kR) * .42, kR + (aR - kR) * .74]; nR = [(-.1, -1, 0), (-.1, -1, 0), (-.1, -1, -.9), (0, -.3, -1), (0, -.3, -1)]
    lL = [hL + Z * .03, hL + (kL - hL) * .5, kL - Y * .012, kL + (aL - kL) * .45 - Y * .030, kL + (aL - kL) * .74 - Y * .026]
    wear(F, lR, [(.058, .076, .088), (.062, .074, .084), (.060, .062, .066), (.060, .054, .064), (.056, .048, .056)], LEG_R, nR, k=.018)
    wear(F, lL, [(.058, .076, .086), (.058, .070, .078), (.055, .060, .066), (.055, .060, .070), (.054, .058, .068)], LEG_L, (.05, -1, 0), k=.010)
    for l, r, n, f in ((lR, (.066, .058, .066), nR[-1], .72), (lL, (.063, .067, .077), -Y, .60)): a, e = np.array(l[-2]), np.array(l[-1]); wear(F, [a + (e - a) * f, a + (e - a) * (f + 1) / 2, e + (e - a) * .05], [A(*r) * .97, r, A(*r) * 1.02], (((( .1, -140), (.6, -60)), .006, .014), (((.9, -20), (.2, 60)), .006, .012), (((.2, 90), (.9, 150)), .006, .012)), n, end=(.020, .025), k=.004)
    # jersey
    T([sR + A(.0, 0, .005), (sR + sL) / 2 + u * .010, sL + A(0, 0, .005)], [.052, .062, .052], [.054, .060, .054], -Y, .03)
    wear(F, [nk + u * .01, nk - u * .05, nk - u * .13, nk - u * .24, pv + u * .115, pv + u * .085], [(.074, .066, .070), (.120, .094, .092), (.134, .114, .108), (.128, .114, .106), (.130, .110, .104), (.130, .104, .102)], JERSEY, k=.03, power=2.5)
    c = pv + u * .088; T(ring(c, u, -Y, .130, .108, tilt=-.012), .024, .024, None, .004, 1)      # the thick rolled hem
    for d in 'RL':
        s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); m = -1 if d == 'L' else 1
        wear(F, [s, (s + e) / 2, e, e + (w - e) * .5, e + (w - e) * .93], [(.055, .060, .060), (.052, .055, .056), (.048, .050, .052), (.043, .045, .047), (.036, .038, .038)], [([(q, a * m) for q, a in p], H, w_ * m) for p, H, w_ in SLEEVES], -Y, rings=((.86, 1., 3, .011),), end=(.014, .02), k=.010)
        for q in (.40, .53, .66): T(ring(s + (e - s) * q, e - s, -Y, .053, .056), .0105, None, None, .004, 1)      # ribs high on the sleeve
    # sleeves set in along a soft groove, creases over the shoulder; the yoke seam over breast and back stands up
    def round_(c, a, e, deg, off=0.): a = unit(a); f = unit(A(*e) - a * (A(*e) @ a)); l = np.cross(a, f); g = np.radians(deg); d = np.outer(np.cos(g), f) + np.outer(np.sin(g), l); return march(F, A(*c) + d * .155, -d, off)
    for x, m in ((-.092, -1), (.158, 1)):
        q = round_((x, -2.535, 1.80), (m, 0, .12), Z, np.linspace(-105, 105, 11)); T(q, [.003] + [.0075] * 9 + [.003], k=.014, sub=True, m=4)
        for e in (((.30, -1, -.55), (.75, -.9, -.05), (.95, -.35, .45)), ((.65, -.9, -.75), (1, -.6, -.35), (1, -.05, .10)), ((.40, 1, -.45), (.85, .8, .0), (.95, .30, .50))): d = np.array([unit(A(m * a, b_, c_)) for a, b_, c_ in e]); T(march(F, (sR if m < 0 else sL) + d * .13, -d, -.003), [.004, .012, .004], k=.014)
    for a, z in ((0, 1.775), (180, 1.800)): T(round_((.036, -2.525, z), u, -Y, a + np.linspace(-50, 50, 9), .001), .011, k=.005, m=4)
    # the neck band stands free of the neck, open in front over a short slit with raised edges
    n = unit(A(-.05, -.38, 1)); c = A(.022, -2.588, 1.922); g = np.radians(np.linspace(20, 340, 25)); f = unit(-Y - n * (-Y @ n)); l = np.cross(f, n); o = np.outer(np.cos(g), f) + np.outer(np.sin(g), l)
    T(c + o * .071, .027, .0105, o, .003, 1); T(c + o * .078 + n * .016, .0085, k=.003, m=1)
    g = lambda x, z, off=0.: march(F, [(.022 + x + (1.90 - z) * .10, -2.70, z)], Y, off)[0]
    T([g(0, z) for z in (1.880, 1.865, 1.845, 1.815)], [.004, .006, .006, .004], k=.004, sub=True)
    for m in (1, -1): T([g(m * w, z) for w, z in ((.027, 1.893), (.025, 1.870), (.021, 1.840), (.012, 1.803))], .0105, k=.004)
    for z in (1.876, 1.846): 
        for m, o_ in ((1, .006), (-1, .017)): a, e = g(-m * .032, z + .010, .002), g(m * .032, z - .018, .002); T([a, (a + e) / 2 - Y * o_, e], .0085, k=.002)
    k_ = g(0, 1.822, .006); F.add(ell(k_, (.018, .014, .015)), .002)      # the knot and its two loose ends
    for q in (((-.020, 1.808), (-.030, 1.778), (-.050, 1.745)), ((.016, 1.808), (.024, 1.780), (.040, 1.750), (.038, 1.718))): T([k_] + [g(x, z, .005) for x, z in q], [.0095] * len(q) + [.012], k=.002)
    # the ends of his belt cord on the left hip
    for x, z in ((.085, .115), (.102, .135), (.118, .105)): q = march(F, [(pv[0] + x + o, -2.80, pv[2] + .055 - z * i) for o, i in ((0, 0), (.006, .35), (-.004, .7), (.004, 1.))], Y, .005); T(q, [.007, .0065, .0075, .009], k=.002)

SEAT = ((((.35, 75), (.6, 45), (.95, 15)), .009, .014), (((.35, -80), (.6, -50), (.95, -12)), .009, -.014), (((.4, -25), (.95, -32)), .007, .012), (((.4, 30), (.95, 34)), .007, -.012), (((.35, -120), (.95, -150)), .010, .016), (((.35, 130), (.95, 155)), .010, -.016))
LEG_R = ((((.02, -20), (.2, -35), (.42, -60)), .012, .018), (((.0, -70), (.2, -95), (.4, -130)), .013, .020), (((.05, 25), (.25, 0), (.42, -25)), .010, -.016), (((.28, -160), (.41, -115), (.45, -60)), .012, .018), (((.52, -170), (.57, -120), (.55, -60)), .011, -.018), (((.60, -30), (.72, -70), (.85, -120)), .010, .016), (((.6, 70), (.75, 25), (.9, -20)), .010, .016), (((.05, 70), (.25, 60), (.45, 90)), .010, .018), (((.1, 170), (.3, 175), (.46, 150)), .012, .018))
LEG_L = ((((.03, -95), (.10, -35), (.17, 30)), .011, .012), (((.05, -120), (.2, -60), (.34, 5)), .012, .017), (((.16, -130), (.33, -95), (.44, -60)), .008, .012), (((.39, -140), (.50, -85), (.47, -20)), .012, -.014), (((.52, -155), (.585, -85), (.64, 0)), .010, .018), (((.655, -80), (.70, -40), (.685, 15)), .007, .010), (((.69, 25), (.79, -45), (.84, -130)), .010, -.015),
         (((.05, 60), (.3, 90), (.6, 70)), .010, .02), (((.43, 25), (.54, 80), (.60, 150)), .010, .016), (((.68, 50), (.78, 110), (.80, 175)), .009, .015), (((.1, 150), (.3, 165), (.46, 200)), .012, .018))
JERSEY = ((((.40, -88), (.46, -55), (.50, -22)), .010, .014), (((.40, 88), (.47, 52), (.485, 28)), .010, -.014), (((.56, -115), (.62, -75), (.66, -30)), .008, .015), (((.58, 110), (.655, 66), (.67, 25)), .008, -.015), (((.73, -118), (.79, -65), (.80, -10)), .009, .016), (((.76, 112), (.835, 62), (.845, 12)), .009, .016),
          (((.48, 102), (.57, 145), (.56, 188)), .011, .017), (((.47, -102), (.54, -145), (.62, -182)), .011, -.017), (((.70, 118), (.77, 180), (.73, 245)), .011, .017), (((.85, 110), (.885, 165), (.85, 218)), .011, .015))
SLEEVES = ((((.40, -80), (.47, 0), (.43, 80)), .010, .011), (((.54, -80), (.505, 0), (.55, 70)), .010, -.011), (((.56, -120), (.66, -70), (.79, -20)), .009, .012), (((.62, 60), (.72, 10), (.82, -30)), .008, .011), (((.36, -150), (.44, -110), (.50, -60)), .008, .011), (((.64, -170), (.74, -130), (.84, -90)), .008, .011), (((.40, 120), (.52, 160), (.6, 200)), .008, .012))

def head(F, b, W):
    """Face, fringe and stocking cap, in the axes of the head: x his left, y backwards, z up, from the middle of the eyes."""
    s = S * b.big; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); T = lambda p, w, t=None, n=None, k=.004, m=5, **kw: F.add(tube(p, np.asarray(w) * s, None if t is None else np.asarray(t) * s, n, m), k, **kw); E = lambda c, r, k=.004, **kw: F.add(ell(H(*c), A(*r) * s, R), k, **kw)
    on = lambda q, off=0.: march(F, [H(x, -.075, z) for x, z in q], R @ Y, off * s); q = np.linspace(-1, 1, 9); e_ = np.array([.3, .7, .95, 1, 1, 1, .95, .7, .3]); lz = b.lips[2] - b.eye[2]
    for d in (1, -1):
        c = A(*(b.eyec[0 if (b.eyec[0][0] > 0) == (d > 0) else 1] - b.eye)); arc = lambda y, z0, z1, w=.0195: [H(*(c + A(x * w, y + .009 * x * x, z0 + z1 * (1 - x * x) - .0015 * x * d))) for x in q]
        E(c + A(0, -.015, .0008), (.0195, .0115, .0112), .002, sub=True); E(c + A(0, .0042, .0), (.0190, .0118, .0125), .001); E(c + A(.001 * d, -.0090, .0022), (.0076, .0085, .0072), .001, sub=True)      # opening, ball, pupil
        T(arc(-.0130, .001, .0122), .0044 * e_, k=.002); T(arc(-.0120, -.002, -.0088), .0026 * e_, k=.003); T(arc(-.0125, .0085, .0110), .0030 * e_, k=.005, sub=True)      # both lids, the fold over the upper one
        T(on([(d * .013, .0245), (d * .026, .0300), (d * .042, .0275), (d * .055, .0165)]), [.0025, .0040, .0036, .0022], k=.012)
    T(on([(-.0245, lz + .0020), (-.012, lz + .0122), (0, lz + .0116), (.012, lz + .0122), (.0245, lz + .0020)], .001), [.0026, .0052, .0054, .0052, .0026], k=.004); T(on([(-.0235, lz - .0010), (-.012, lz - .0122), (0, lz - .0144), (.012, lz - .0122), (.0235, lz - .0010)], .001), [.0028, .0062, .0074, .0062, .0028], k=.004)
    T(on([(-.0205, lz + .0015), (-.010, lz + .0005), (0, lz - .0005), (.010, lz + .0005), (.0205, lz + .0015)]), np.array([.0036, .0106, .0128, .0106, .0036]), np.array([.006, .0115, .0135, .0115, .006]), R @ Y, .003, sub=True)      # the mouth is open: a dark gap between two full lips
    for d in (1, -1): c = A(d * .079, .093, -.012); T([H(*(c + A(d * x, y, z))) for x, y, z in ((.000, -.010, .010), (.007, .002, .028), (.013, .018, .026), (.013, .024, .006), (.006, .012, -.018), (.000, .000, -.028))], [.0050, .0060, .0062, .0060, .0062, .0066], k=.004); E(c + A(d * .000, .008, .0), (.0095, .016, .024), .004); E(c + A(d * .010, .006, .002), (.0045, .0075, .0120), .003, sub=True)      # ears that stand off
    # fringe: short locks from under the cap, combed to his left; hair before the ears
    E((0, .092, .040), (.0785, .099, .078), .008); g = np.random.default_rng(4); c = A(0, .088, .046); sp = lambda th, a: H(*(c + A(np.sin(th) * np.sin(a) * .0795, -np.sin(th) * np.cos(a) * .1035, np.cos(th) * .089)))
    for i in range(17): a = np.radians(-88 + 11 * i); l = 1.42 + .10 * (abs(i - 8) / 8) ** 2 + (.32 if i in (0, 1, 15, 16) else 0) + g.uniform(-.05, .06); T([sp(1.02, a), sp((1.02 + l) / 2, a + .03), sp(l, a + .10 + g.uniform(-.05, .05))], [.0125, .0115, .0045], [.0095, .0085, .0040], None, .003)
    # cap: a dome cut off slanting from the hair line to the nape, a rolled edge
    c = A(0, .090, .055); r = A(.0885, .1145, .094); G, sl = window(F, H(*c) - .16 * s, H(*c) + .16 * s); G.add(ell(H(*c), r * s, R), .01); G.add(ell(H(.004, .150, .100), A(.066, .056, .050) * s, R), .03); n = unit(A(-.06, .55, 1)); n0 = A(0, -.012, .088)
    e = sum((G.ax[i].reshape([-1 if i == j else 1 for j in range(3)]) - f4(H(*n0)[i])) * f4((R @ n)[i]) for i in range(3)); G.d = np.maximum(G.d, -e); h = np.maximum(f4(.003) - np.abs(F.d[sl] - G.d), 0); F.d[sl] = np.minimum(F.d[sl], G.d) - h * h / f4(.012)
    a = np.linspace(0, 2 * np.pi, 41); rim = c + np.stack([np.sin(a) * r[0], -np.cos(a) * r[1], 0 * a], 1); rim[:, 2] = n0[2] - ((rim - n0)[:, :2] @ n[:2]) / n[2]; o = rim - c; o /= np.sqrt(((o / r) ** 2).sum(1))[:, None]; T([H(*x) for x in c + o], .0065, k=.004, m=1)
    # its long end: from the crown over the back of the head, behind the left ear, down to the shoulder; long hollows run down it
    p = [H(-.005, .125, .105), H(.010, .185, .112), H(.026, .216, .055), H(.036, .216, -.030), H(.038, .200, -.100), H(.036, .165, -.160)]; n = R @ A(.38, .92, 0); T(p, [.040, .056, .064, .064, .056, .030], [.026, .030, .034, .034, .030, .018], n, .012)
    for o, w in ((-.40, .007), (.25, .008)): T(np.array(p[1:5]) + (np.cross(R @ Z, n) * o * .060 + n * .036 * (1 - o * o) ** .5) * s, [.003, w, w, .003], k=.010, sub=True)
    E((.018, .175, .015), (.056, .042, .085), .015)
    for q_, w in ((((.030, -.005, .120), (.052, .07, .140), (.020, .15, .135)), .0055), (((-.020, .000, .128), (.004, .07, .150), (.002, .14, .140)), .0045), (((-.055, .03, .120), (-.05, .10, .125), (-.01, .155, .125)), .006)): T(march(F, [c_ + (c_ - H(*c)) * .3 for c_ in (H(*x) for x in q_)], np.array([H(*c) - H(*x) for x in q_])), [.002, w, w], k=.012, sub=True)      # creases gather towards the crown

def paper(F, J):
    """Two leaves of one big sheet, bunched in the hand, swinging back to the lifted foot."""
    R1 = [[(-.335, -2.165, 1.475), (-.272, -2.25, 1.462), (-.222, -2.385, 1.435), (-.175, -2.45, 1.425), (-.115, -2.505, 1.455)], [(-.285, -2.10, 1.32), (-.255, -2.22, 1.30), (-.215, -2.33, 1.30), (-.170, -2.42, 1.31), (-.145, -2.47, 1.33)], [(-.18, -1.99, 1.17), (-.20, -2.09, 1.16), (-.185, -2.20, 1.17), (-.165, -2.32, 1.20), (-.15, -2.42, 1.25)], [(-.135, -1.885, 1.075), (-.140, -1.995, 1.040), (-.120, -2.12, 1.010), (-.14, -2.25, 1.065), (-.150, -2.38, 1.15)]]
    G, sl = window(F, (-.40, -2.60, .95), (.0, -1.80, 1.58)); cloth(G, R1, .0115, lines=[(.50, .40, .042, .13, 0.), (.68, .84, .026, .10, .1), (.10, .02, .012, .07, .45)], sway=.02, ripple=.014, crush=.011, creases=7, hem=0., k=.004, seed=3, n=40)
    G.add(ell((-.174, -2.400, 1.468), (.017, .036, .024)), .004)      # the bunched edge fills the closed hand
    roll = np.array([(-.330, -2.150, 1.462), (-.318, -2.195, 1.478), (-.286, -2.255, 1.470), (-.252, -2.310, 1.452)]); G.add(tube(roll, [.012, .019, .016, .008], None, None, 6), .008); G.add(tube(roll + (-.004, -.004, .012), [.004, .009, .007, .003], None, None, 6), .004, sub=True)      # its upper corner curls over
    cloth(G, [[(-.235, -2.16, 1.505), (-.210, -2.26, 1.46), (-.205, -2.38, 1.435), (-.155, -2.44, 1.44), (-.10, -2.49, 1.47)], [(-.215, -2.13, 1.33), (-.195, -2.22, 1.32), (-.18, -2.33, 1.32), (-.145, -2.42, 1.33), (-.115, -2.47, 1.35)], [(-.16, -2.06, 1.22), (-.17, -2.13, 1.21), (-.155, -2.24, 1.22), (-.14, -2.34, 1.25), (-.125, -2.42, 1.27)]], .0105, lines=[(.45, .3, .015, .08, 0), (.55, .7, .015, .08, 0)], sway=.02, hem=0., k=.004, seed=5)
    G.d = blur(np.clip(G.d, -.05, .05), 1); h = np.maximum(f4(.004) - np.abs(F.d[sl] - G.d), 0); F.d[sl] = np.minimum(F.d[sl], np.where(G.d > .049, 1, G.d)) - h * h / f4(.016)

def pack(F, J):
    # five folded papers, bent and shifted against each other; the outer ends spring apart
    for i, (dx, dz, t, w, hh, bend) in enumerate(((-.004, -.006, -.05, .122, .072, -.026), (.016, .010, .06, .126, .078, -.012), (.030, -.004, -.10, .128, .082, .004), (.044, .014, .03, .130, .076, .020), (.052, .002, -.05, .124, .070, .036))):
        n = unit(A(-.05, -1, .10)); l = unit(np.cross(Z, -n)); l = l * np.sign(l[0]); v = np.cross(n, l); v = v * np.sign(v[2]); a, e = l * np.cos(t) + v * np.sin(t), v * np.cos(t) - l * np.sin(t); c = A(.120, -2.422 + .0205 * i, 1.555) + l * (w + dx) + Z * dz
        cloth(F, [[c + a * w * p + e * hh * q - n * (bend * smooth(-.3, 1, p) * (1 + .5 * q) + .006 * np.sin(3 * q + 2 * i)) for p in (-1, -.4, .2, .7, 1)] for q in (1, .33, -.33, -1)], .0095, lines=[(.55, .8, .006, .07, 0)], sway=.0, hem=0., k=.0015, seed=i, n=8)
    for x, z, w in ((.212, 1.497, .0100), (.233, 1.507, .0105), (.254, 1.504, .0102), (.274, 1.492, .0092)):      # the fingers of his left hand come round the lower edge
        f = march(F, [(x, -2.62, z)], Y, .004)[0]; g = march(F, [(x, -2.62, 1.478)], Y, .008)[0]; F.add(tube([(x - .004, -2.425, 1.447), (x, g[1] + .012, 1.452), g, f], [w * 1.1, w * 1.1, w * 1.08, w * .95], None, None, 5), .003)

def tidy(F, small=200):
    """Loose crumbs are taken away, closed bubbles filled."""
    v, q, l = pieces(F); u, c = np.unique(l, return_counts=True)
    for i in u[c < small]:
        k = (l == i)[q[:, 0]]; a, b, c_, d = (v[q[k, j]] for j in range(4)); vol = (np.cross(a, b) * c_).sum() + (np.cross(a, c_) * d).sum(); g = (v[l == i] - F.lo) / F.h; sl = tuple(slice(max(int(x), 0), int(y) + 2) for x, y in zip(g.min(0), g.max(0))); n = F.d[sl]; n[n < 0 if vol > 0 else n > 0] = .3 * F.h * np.sign(vol)
def pieces(F):
    v, q = F.mesh(); l = np.arange(len(v))
    while True:
        n = l.copy(); np.minimum.at(n, q.ravel(), np.repeat(l[q].min(1), 4)); n = n[n]
        if (n == l).all(): return v, q, l
        l = n

def boy(h=.03, box=BOX):
    F = Field(*box, h); b, W, J = body(F); clothes(F, J, b, W); head(F, b, W); paper(F, J); pack(F, J)
    F.add(ell((.085, -2.36, .797), (.030, .085, .012)), .01); F.add(solid(A(0, -2.27, .77), (.33, .27, .03), None, .008), .004); tidy(F); F.lo = F.lo + MOVE; F.ax = [(a + m).astype(f4) for a, m in zip(F.ax, MOVE)]; return F
def boy_head(h=.007): return boy(h, ((-.22, -2.86, 1.84), (.22, -2.38, 2.27)))
def boy_neck(h=.006): return boy(h, ((-.26, -2.86, 1.62), (.34, -2.36, 2.27)))
def boy_hands(h=.007): return boy(h, ((-.36, -2.62, 1.36), (.48, -2.20, 1.66)))
def boy_paper(h=.007): return boy(h, ((-.40, -2.62, .98), (.02, -1.82, 1.60)))
def boy_feet(h=.007): return boy(h, ((-.16, -2.70, .78), (.20, -1.90, 1.12)))

if __name__ == '__main__':      # one piece, no loose crumbs, right size and place
    F = boy(float(sys.argv[1]) if len(sys.argv) > 1 else .02); v, q, l = pieces(F)
    u, c = np.unique(l, return_counts=True); print(F.n, len(v), 'pieces', c, [v[l == i].mean(0).round(3).tolist() for i in u], v.min(0).round(3), v.max(0).round(3)); assert abs(v[:, 2].max() - 2.06) < .03 and abs(v[:, 2].min() - .58) < .02 and len(u) == 1
