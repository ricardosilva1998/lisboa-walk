# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Eduardo Coelho in bronze: bust(h) on top of the shaft; bits(h) = medal on the shaft and the heap of newspapers with laurel behind, in one field. Frame and cameras: model.py; read by eye from photos 1221, 1225, 1224, 751. The face is invented: only the type and the age.
Head alone, for looking: head(h); medal(h), papers(h) = the two halves of bits."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'eca') if str(P_ / k) not in sys.path]
from model import BLOCK, MEDAL, PAPERS      # first: group puts other folders with a model.py in front
from group import *      # posed bodies, march, cloth, column, lids, quiet, done ...
pi = np.pi; Y = A(0, 1, 0); LOW = 4.12; world = lambda v: v * A(1.17, 1.19, 1.33) + A(0, 0, BLOCK - 1.33 * LOW)      # trunk and neckwear are drawn .80 wide with the foot at LOW; world() sets them on the block, .95 wide
# ---- the trunk: half width, front and back at each height; below, the cloth is cut in a sweep to the narrow foot
TRUNK = A((4.05, .270, -.262, .165), (4.17, .290, -.278, .168), (4.21, .300, -.272, .172), (4.28, .315, -.250, .190), (4.36, .325, -.212, .215), (4.44, .325, -.168, .228), (4.51, .325, -.130, .222), (4.555, .280, -.108, .200), (4.595, .215, -.092, .170), (4.635, .150, -.080, .138), (4.70, .120, -.065, .110))
def inside(P, X_, Z_):
    """Distance to a closed outline (x, z) seen from the front, minus = inside."""
    P = np.asarray(P, float); d = np.full(np.broadcast_shapes(X_.shape, Z_.shape), 9., f4); s = np.zeros(d.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; x, z = X_ - f4(a[0]), Z_ - f4(a[1]); t = np.clip((x * f4(e[0]) + z * f4(e[1])) / f4(e @ e), 0, 1); d = np.minimum(d, np.hypot(x - t * f4(e[0]), z - t * f4(e[1])))
        if a[1] != b[1]: s ^= ((a[1] > Z_) != (b[1] > Z_)) & (X_ < (b[0] - a[0]) * (Z_ - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(s, -d, d).astype(f4)
def stroke(X_, Z_, pts, w):
    """1 on a soft line through pts (x, z), 0 away from it; w = half width."""
    p = spline(pts, 8) if len(pts) > 2 else np.asarray(pts, float); d = np.full(np.broadcast_shapes(X_.shape, Z_.shape), 9., f4)
    for a, b in zip(p, p[1:]): e = b - a; x, z = X_ - a[0], Z_ - a[1]; t = np.clip((x * e[0] + z * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - t * e[0], z - t * e[1]))
    return np.exp(-(d / w) ** 2)
def relief(X_, Z_):
    """How far shirt, waistcoat, coat and lapels stand out, by place seen from the front."""
    e = .0045; on = lambda d: smooth(e, -e, d); h = np.zeros(np.broadcast_shapes(X_.shape, Z_.shape), f4)
    h -= .010 * on(inside([(-.085, 4.60), (.085, 4.60), (.050, 4.40), (.012, 4.275), (-.030, 4.40)], X_, Z_))      # the shirt lies deeper in a narrow V
    h -= .006 * stroke(X_, Z_, [(.012, 4.60), (.012, 4.30)], .005)
    for d in (1, -1):
        x = X_ * d; o = .012 * d; q = inside([(.088, 4.58), (.052, 4.41), (o, 4.268), (.045 + o, 4.262), (.135, 4.300), (.135, 4.58)], x, Z_); h += (.007 + .009 * smooth(-.045, -.002, q)) * on(q)      # the waistcoat's own lapels
        b = inside([(.118, 4.620), (.112, 4.42), (.118 + .3 * o, 4.27), (.106 + .5 * o, 4.10), (.7, 4.10), (.7, 4.62)], x, Z_); h += .020 * on(b)      # coat, open
        q = inside([(.104, 4.545), (.108, 4.42), (.114, 4.27), (.110, 4.135), (.150, 4.175), (.222, 4.280), (.268, 4.380), (.288, 4.462), (.215, 4.497)], x, Z_); h += (.010 + .020 * smooth(-.060, -.002, q)) * on(q)      # broad lapel, thickest at its outer edge
        q = inside([(.112, 4.625), (.108, 4.555), (.200, 4.508), (.248, 4.532), (.195, 4.600), (.150, 4.632)], x, Z_); h += (.010 + .018 * smooth(-.045, -.002, q)) * on(q)      # collar, a notch below it
        for p, w, a in (([(.30, 4.46), (.31, 4.36), (.28, 4.24)], .016, .014), ([(.26, 4.33), (.245, 4.26), (.21, 4.18)], .012, -.010), ([(.33, 4.34), (.29, 4.27), (.25, 4.17)], .014, .010)): h += a * stroke(x, Z_, p, w)
    q = [(-.030, 4.262), (-.034, 4.20), (-.036, 4.12)]; h += .006 * smooth(-.045, -.030, X_) * smooth(.10, .09, X_) * smooth(4.272, 4.262, Z_); h -= .005 * stroke(X_, Z_, q, .005)      # the waistcoat's upper front over the lower one
    for z, a in ((4.222, .005), (4.182, -.005)): h += a * stroke(X_, Z_, [(-.10, z + .014), (-.02, z - .004), (.05, z + .004), (.10, z + .016)], .009)
    return h
def tri(F): v, q = F.mesh(); return v, np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def trunk(F0):
    F = Field((-.45, -.36, 4.09), (.45, .32, 4.74), max(F0.h * .45, .0040))      # twice as fine: the edges of the lapels stay straight
    ax = [g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax)]; X_, Y_, Z_ = ax; p = spline(TRUNK, 8); g = lambda j: np.interp(Z_, p[:, 0], p[:, j]).astype(f4); rx, y0, y1 = g(1), g(2), g(3); c, ry = (y0 + y1) / 2, (y1 - y0) / 2; m = 2.35
    x, y = X_ / rx, (Y_ - c) / ry; q = (np.abs(x) ** m + np.abs(y) ** m) ** f4(1 / m); d = (q - 1) * np.minimum(rx, ry)
    n = np.sqrt(sum(i * i for i in np.gradient(d, F.h))); d = d / np.maximum(n, .3); d = np.minimum(d, .3)      # true distance also where the shoulders lie flat
    F.d = np.maximum(d, Z_ - f4(4.69)).astype(f4)
    for s in (1, -1):      # the cut arms: sleeves that end below the shoulder, standing free of the chest
        F.add(tube([(s * .20, .075, 4.507), (s * .290, .100, 4.465), (s * .318, .100, 4.40), (s * .318, .075, 4.32), (s * .295, .05, 4.262)], [.070, .092, .082, .060, .030], [.095, .125, .120, .092, .045], Y, 6), .035)
        F.add(tube([(s * .268, -.10, 4.47), (s * .262, -.10, 4.38), (s * .27, -.08, 4.28)], [.010, .016, .010]), .02, True)
        F.add(ell((s * .235, .215, 4.225), (.075, .075, .130)), .03, True)      # behind, hollow at both sides of the supporting pillar
    fr = smooth(-.05, .35, -(Y_ - c) / ry); F.d -= (relief(X_, Z_ + f4(.018) * smooth(4.15, 4.32, Z_)) * fr).astype(f4); F.d += (.006 * np.exp(-(X_ / .006) ** 2) * smooth(.3, .8, y) * (Z_ > 4.42) * (Z_ < 4.60)).astype(f4)
    cut = np.interp(np.abs(X_), [0, .12, .19, .25, .32, .39], [4.146, 4.150, 4.170, 4.218, 4.288, 4.365]).astype(f4) + f4(.004) * np.sin(17 * X_ + 1); F.d = np.maximum(F.d, (cut - Z_) * f4(.85)).astype(f4)      # cut in a sweep, lowest in the middle
    d = (((np.abs(X_) / .19) ** 4 + (np.abs(Y_ + .01) / .17) ** 4) ** f4(.25) - 1) * f4(.17); d = np.maximum(d, np.maximum(f4(LOW) - Z_, Z_ - f4(4.30))); k = f4(.02); q = np.maximum(k - np.abs(F.d - d), 0); F.d = (np.minimum(F.d, d) - q * q / (4 * k)).astype(f4)      # the foot
    neckwear(F); v, t = tri(F); F0.solid(world(v), t, .004)

def neckwear(F):
    """Standing shirt collar with open points, bow tie, studs, two rows of waistcoat buttons."""
    q = np.linspace(.42, 2 * pi - .42, 23); ring = lambda z, k_: np.stack([np.sin(q) * .134 * k_, .022 - np.cos(q) * .134 * k_, z - .056 * np.cos(q) + .014 * np.cos(q) ** 2], 1); cloth(F, [ring(4.590, 1.02), ring(4.615, 1.02), ring(4.645, 1.05)], .018, lines=[], n=3, hem=.004, k=.006)
    on = lambda x, z, o=.0: march(F, [(x, -.355, z)], Y, o)[0]; T = lambda *a, k=.005, **kw: F.add(tube(*a), k, **kw)
    c = A(.0, -.142, 4.522); F.add(ell(c + A(0, .03, 0), (.075, .035, .024)), .02)
    for d in (1, -1):
        up = .006 * d; T([c + A(d * .008, -.006, 0), c + A(d * .040, -.012, .006 + up), c + A(d * .078, .006, .004 + up), c + A(d * .100, .028, -.004 + up)], [.013, .025, .033, .026], [.014, .017, .014, .010], A(d * .25, -1, .1), 6)
        T([c + A(d * .010, -.004, -.008), c + A(d * .032, -.004, -.034), c + A(d * .046, -.012, -.058)], [.010, .018, .020], .010, A(0, -1, .3), 5)
        for a, z in ((.012, .007), (-.004, -.008)): T([c + A(d * .020, -.026, a * .4), c + A(d * .048, -.029, a + up), c + A(d * .076, -.014, a * 1.6 + up)], [.0035, .0050, .0030], None, None, 4, k=.004, sub=True)
    F.add(ell(c + A(0, -.014, 0), (.017, .016, .021)), .003)
    for z in (4.430, 4.365): F.add(ell(on(.012, z, -.001), (.0085, .008, .0085)), .003)
    for x in (-.012, .068):
        for z in (4.228, 4.195, 4.163): F.add(ell(on(x, z, .003), (.0125, .011, .0115)), .001)

# ---- the coat of our own bust, in metres of the monument (trunk, relief, neckwear and world above now serve parts/writers/rosa.py only)
COAT = A((3.84, .250, -.300, .06), (3.92, .305, -.325, .08), (4.00, .340, -.322, .11), (4.08, .362, -.300, .15), (4.16, .376, -.268, .20), (4.24, .384, -.232, .245), (4.32, .380, -.194, .262), (4.375, .362, -.166, .255), (4.415, .305, -.146, .235), (4.455, .212, -.125, .205), (4.50, .140, -.100, .165), (4.58, .122, -.080, .145))
LAPEL = [(.142, 4.390), (.140, 4.20), (.134, 3.945), (.150, 3.900), (.205, 3.965), (.275, 4.065), (.335, 4.165), (.388, 4.272), (.262, 4.318), (.226, 4.300)]      # x, z from the front: fold, point below, outer edge, corner, notch
COLLAR = [(.128, 4.500), (.144, 4.385), (.224, 4.318), (.268, 4.350), (.312, 4.372), (.240, 4.420), (.170, 4.490)]
def dress(X_, Z_):
    """How far shirt, waistcoat, coat, lapels and collar stand out, by place seen from the front; edges as sharp as the cells allow."""
    e = .0035; on = lambda d: smooth(e, -e, d); x0 = X_ + f4(.014); V = inside([(-.115, 4.50), (.115, 4.50), (.072, 4.26), (.0, 4.105), (-.072, 4.26)], x0, Z_); h = -.014 * on(V) - .004 * stroke(x0, Z_, [(0, 4.42), (0, 4.12)], .005) * on(V)      # shirt in its V
    for d in (1, -1):
        x = x0 * d; q = inside([(.120, 4.44), (.072, 4.26), (.0, 4.105), (.060, 4.072), (.150, 4.120), (.150, 4.44)], x, Z_); h = h + (.005 + .009 * smooth(-.040, -.002, q)) * on(q)      # the waistcoat's small lapels
        x = X_ * d + f4(.012 * d); h = h + .026 * on(inside([(.138, 4.56), (.138, 3.7), (.8, 3.7), (.8, 4.56)], x, Z_))      # coat, open
        for P, a in ((LAPEL, .012), (COLLAR, .012)): q = inside(P, x, Z_); h = h + (a + .012 * smooth(-.075, -.004, q)) * on(q) - .012 * smooth(.022, .004, q) * smooth(-.002, .003, q) * (x > .15)      # broad and flat, lifted at the free edge, a dark line beside it
        for p, w, a in (([(.30, 4.15), (.27, 4.03), (.215, 3.92)], .014, -.007),): h = h + a * stroke(x, Z_, p, w)      # folds of the coat below
    h = h + .008 * smooth(-.050, -.044, x0) * (np.abs(x0) < .125) * smooth(4.076, 4.070, Z_) - .006 * stroke(x0, Z_, [(-.050, 4.07), (-.053, 3.99), (-.055, 3.88)], .006)      # front edge of the waistcoat
    for z, a in ((4.012, -.007),): h = h + a * stroke(x0, Z_, [(-.12, z + .018), (-.03, z - .004), (.05, z + .002), (.12, z + .020)], .011)
    return h
def torso(F0):
    """High level shoulders, sleeves cut off with a rim, lapels; below the breast cut in a sweep; behind, a narrow pillar standing free between two hollows."""
    F = Field((-.53, -.40, 3.80), (.53, .36, 4.64), max(F0.h * .5, .0045)); X_, Y_, Z_ = (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax)); a = np.abs(X_); p = spline(COAT, 8); g = lambda j: np.interp(Z_, p[:, 0], p[:, j]).astype(f4); rx, y0, y1 = g(1), g(2), g(3); c, ry = (y0 + y1) / 2, (y1 - y0) / 2; m = 2.7
    x, y = X_ / rx, (Y_ - c) / ry; d = ((np.abs(x) ** m + np.abs(y) ** m) ** f4(1 / m) - 1) * np.minimum(rx, ry); n = np.sqrt(sum(i * i for i in np.gradient(d, F.h))); d = np.minimum(d / np.maximum(n, .3), .3); F.d = np.maximum(d, Z_ - f4(4.55)).astype(f4)
    for s in (1, -1): F.add(ell((s * .355, .23, 4.00), (.155, .235, .225)), .02, True)      # hollow beside the pillar
    F.d -= (dress(X_, Z_) * smooth(-.05, .30, -y)).astype(f4); F.d += (.008 * np.exp(-(X_ / .007) ** 2) * smooth(.3, .8, y) * smooth(4.44, 4.40, Z_)).astype(f4)      # seam of the back
    low = np.interp(a, [0, .13, .20, .27, .33, .38], [3.852, 3.854, 3.874, 3.922, 4.005, 4.110]).astype(f4) + f4(.24) * np.maximum(-Y_ - f4(.215), 0); F.d = np.maximum(F.d, (low - Z_) * f4(.80)).astype(f4)      # the cut below the breast sweeps up to the sides, its face leans back to the foot
    for s in (1, -1):      # sleeve: its own cloth, cut off by a leaning plane, a rim round the cut and a hollow in it
        G = F.like(); G.add(tube([(s * .275, .065, 4.325), (s * .350, .080, 4.305), (s * .392, .085, 4.255), (s * .398, .085, 4.14), (s * .390, .08, 4.02)], [.062, .078, .082, .080, .080], [.118, .138, .140, .132, .125], Y, 6), .001)
        t = Z_ - (f4(4.200) - f4(.80) * (f4(.48) - a) - f4(.30) * (Y_ - f4(.08))); t = t * f4(.76); core = G.d; rim = f4(.007) * smooth(.030, .024, t); q = np.maximum(core - rim, -t); q = np.maximum(q, -np.maximum(core + f4(.020), t - f4(.007))); G.d = q.astype(f4)
        F.add(tube([(s * .335, -.150, 4.345), (s * .350, -.135, 4.24), (s * .345, -.12, 4.14), (s * .33, -.09, 4.05)], [.014, .022, .022, .016]), .006, True); F.merge(G, .018)      # deep fold between chest and sleeve
        F.add(tube([(s * .425, -.075, 4.35), (s * .432, -.065, 4.28), (s * .405, -.055, 4.20)], [.008, .013, .008]), .010, True)
    w = f4(.186) + f4(.10) * smooth(4.10, 4.34, Z_); q = np.stack(np.broadcast_arrays(a - w, np.maximum(f4(-.19) - Y_, Y_ - f4(.200)), np.maximum(f4(BLOCK) - Z_, Z_ - f4(4.33)))); d = np.sqrt((np.maximum(q + f4(.006), 0) ** 2).sum(0)) + np.minimum(q.max(0) + f4(.006), 0) - f4(.006); k = f4(.008); q = np.maximum(k - np.abs(F.d - d), 0); F.d = (np.minimum(F.d, d) - q * q / (4 * k)).astype(f4)      # pillar with straight edges, standing on the stone
    tie(F); v, t = tri(F); F0.solid(v, t, .004)
def tie(F):
    """Standing shirt collar, open in front with two points turned out, bow tie, buttons of shirt and waistcoat."""
    q = np.linspace(.40, 2 * pi - .40, 23); ring = lambda z, k_: np.stack([np.sin(q) * .150 * k_, .032 - np.cos(q) * .152 * k_, z - .062 * np.cos(q)], 1); cloth(F, [ring(4.425, 1.0), ring(4.465, 1.02), ring(4.510, 1.07)], .018, lines=[], n=3, hem=.004, k=.006)
    on = lambda x, z, o=0.: march(F, [(x - .014, -.39, z)], Y, o)[0]; T = lambda *a, k=.005, **kw: F.add(tube(*a), k, **kw); c = A(-.012, -.196, 4.378); F.add(ell(c + A(0, .035, 0), (.085, .040, .028)), .02); F.add(ell(c + A(0, .062, -.040), (.090, .060, .060)), .02)
    for d in (1, -1):
        T([c + A(d * .010, -.008, 0), c + A(d * .046, -.014, .008), c + A(d * .086, .006, .008), c + A(d * .110, .030, -.002)], [.012, .030, .042, .030], [.012, .020, .018, .012], A(d * .25, -1, .1), 6); T([c + A(d * .022, -.032, 0), c + A(d * .062, -.022, .006)], [.0060, .0040], None, None, 4, k=.004, sub=True)
    F.add(ell(c + A(0, -.018, 0), (.022, .024, .027)), .001)
    for d in (1, -1): T([(d * .060, -.132, 4.462), (d * .115, -.142, 4.468), (d * .185, -.120, 4.496)], [.026, .030, .005], .010, A(d * .3, -1, .4), 5)      # points of the collar
    for z in (4.285, 4.205): F.add(ell(on(.018, z, -.001), (.010, .009, .010)), .003)
    for x in (-.030, .066):
        for z in (4.035, 3.985, 3.935): F.add(ell(on(x, z, .003), (.018, .017, .017)), .001)

# ---- the head
EYE, S = A(0, -.140, 4.750), 2.02
def him():
    f = dict(nose=.85, big=1.03, bridge=.04, jaww=1.06, cheekw=1.05, socket=.003, brow=.003, chin=.002, bone=.001); a = [sq(*u) for u in (((0, -1, 0), (0, 0, 1)),) * 3 + (((0, -1, 0), (0, -.15, 1)), ((.03, -1, .045), (0, .045, 1)))]
    do = lambda hip: person('male', S, hip, *a, {}, {}, f, (('neck', 1.15),), 1.); M, b, W = do(A(0, 0, 0)); return do(EYE - W(b.to('head', b.eye)))
def skull(F):
    M, b, W = him(); G = F.like(); G.solid(*M[0], .004); Z_ = F.ax[2][None, None, :]; G.d = np.maximum(G.d, f4(4.42) - Z_); return G, b, W
def face(F, b, W):
    """Broad bald head of a man of about 55: heavy brows, full moustache, tuft under the lip and small pointed beard; behind, a wreath of loose curls."""
    s = S * b.big; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); E = lambda c, r, k=.012, **kw: F.add(ell(H(*c), A(*r) * s, R), k * s, **kw); T = lambda p, w, k=.006, t=None, n=None: F.add(tube([H(*q) for q in p], np.asarray(w) * s, None if t is None else np.asarray(t) * s, n, 5), k * s); C = lambda p, w, k=.004: F.add(tube([H(*q) for q in p], np.asarray(w) * s, None, None, 5), k * s, sub=True)
    E((0, .080, .040), (.082, .098, .090), .03); E((0, .030, .034), (.066, .060, .060), .03); visage(F, b, W, .6)
    fy = np.linspace(-.075, .07, 150); sk = lambda x, z, o=0.: (x, fy[np.argmax(F.at(np.array([H(x, y, z) for y in fy])) < 0)] - o, z); u = np.linspace(-1, 1, 9); e_ = np.array([.3, .7, 1, 1, 1, 1, 1, .7, .3])      # sk = a place on the skin, o in front of it
    for d in (1, -1):      # full ball, thick upper lid with a crease over it, lower lid, a shallow pupil
        arc = lambda y, z0, z1: [(d * .0325 + .0215 * x, y + .0125 * x * x, z0 + z1 * (1 - x * x) - d * .001 * x) for x in u]; E((d * .0325, -.0015, -.0005), (.0230, .0190, .0185), .002); C([(d * .0325 + .0215 * x, -.0215 + .0125 * x * x, .0125 + .0085 * (1 - x * x)) for x in u], .0042 * e_, .002); T(arc(-.0245, .0010, .0092), .0050 * e_, .001); T(arc(-.0185, -.0070, -.0082), .0036 * e_, .001); E((d * .0325, -.0210, -.0010), (.0070, .0066, .0074), .001, sub=True)
    for d in (1, -1): E((d * .036, .016, -.056), (.031, .040, .036), .03); E((d * .042, .004, -.027), (.018, .018, .012), .016); C([(d * .0195, -.0200, -.0350), (d * .0300, -.0110, -.0440), (d * .0410, -.0020, -.0540)], [.0015, .0035, .0020], .012); E((d * .0125, -.0270, -.0410), (.0085, .0110, .0075), .005); T([(d * .008, -.0150, .0195), (d * .024, -.0195, .0250), (d * .042, -.0110, .0235), (d * .058, .006, .0110)], [.0045, .0082, .0074, .0036], .010)      # full cheeks, wings of the nose, brows
    T([(0, -.012, .012), (0, -.025, -.010), (0, -.0385, -.028), (0, -.0395, -.0355)], [.0062, .0072, .0098, .0102], .010); E((0, -.004, -.108), (.032, .030, .022), .02); E((0, .030, -.112), (.046, .046, .026), .03)      # nose, broad chin, flesh under it
    E((0, -.0190, -.0780), (.036, .012, .0060), .004, sub=True); E((0, -.0180, -.0865), (.0210, .0155, .0074), .003); E((0, -.0320, -.0985), (.026, .0115, .0048), .003, sub=True)      # dark line of the mouth, lower lip, the hollow under it
    L = {d: [(d * .002, -.0330, -.0540), (d * .017, -.0385, -.0590), sk(d * .034, -.0660, .0060), sk(d * .049, -.0745, .0085), sk(d * .0585, -.0870, .0095)] for d in (1, -1)}      # moustache: two thick masses from the nose over the corners of the mouth, the ends clear of the cheek
    for d in (1, -1): T(L[d], [.0085, .0145, .0145, .0115, .0045], .0015)
    for d in (1, -1):
        for a, w in ((.0020, .0052),): C([A(*q) + A(0, -r * 1.12, a * r / .0145) for q, r in zip(L[d][:4], (.0085, .0145, .0145, .0115))], [w * .6, w, w * .8, .0012], .002)      # combed
    C([(0, -.050, -.0500), (0, -.0480, -.0720)], [.0036, .0050], .003)      # parted in the middle
    T([(0, -.0240, -.1080), (0, -.0330, -.1150), (0, -.0375, -.1240), (.001, -.0370, -.1360), (.002, -.0330, -.1530)], [.0080, .0140, .0150, .0095, .0030], .0015)      # pointed tuft on the chin
    for x, x1 in ((-.0070, -.0015), (.0065, .0035)): C([(x * .8, -.0440, -.1080), (x * 1.2, -.0550, -.1230), (x1, -.0465, -.1400)], [.0024, .0046, .0026], .002)
    G = F.like(); G.d = F.d.copy(); f0 = F.d.copy()
    for d in (1, -1): G.add(ell(H(d * .086, .088, .030), A(.034, .052, .046) * s, R), .02 * s); G.add(ell(H(d * .066, .130, .020), A(.040, .046, .046) * s, R), .02 * s)      # the mass under the curls, widest above the ears
    G.add(ell(H(0, .150, -.005), A(.060, .036, .062) * s, R), .02 * s); F.merge(G, .004); wreath(F, G, H, R, s); m = F.d < f0 - .003; F.d = np.where(m, .5 * F.d + .5 * blur(F.d, 1), F.d).astype(f4)      # no slivers thinner than a cell between the locks
def wreath(F, G, H, R, s):
    """Comma curls: each lock leaves the mass, lies over it in a widening bend and rolls its thin end up and away from the head. Grooves on both sides, so that every curl casts its own shadow; the undermost first."""
    g = np.random.default_rng(11); c = A(0, .085, .030); D, i = [], 0; n = 420; rows = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
    for k in range(n):      # evenly spread directions round the head
        z = 1 - 2 * (k + .5) / n; q = k * 2.39996; o = A(np.sqrt(1 - z * z) * np.sin(q), -np.sqrt(1 - z * z) * np.cos(q), z); a = abs(np.degrees(np.arctan2(o[0], -o[1]))); th = np.degrees(np.arccos(z))
        top = np.interp(a, [66, 80, 110, 150, 180], [64, 52, 48, 52, 56]); low = np.interp(a, [66, 84, 98, 112, 130, 180], [78, 82, 92, 106, 122, 126])
        if a > 66 and top < th < low: D.append((o, a, th))
    D = [D[j] for j in g.permutation(len(D))[:62]]; D.sort(key=lambda t: -t[2])
    p = np.array([H(*(c + o * .06)) for o, _, _ in D]); out = np.array([R @ o for o, _, _ in D])
    for _ in range(40): v = G.at(p); p = p - out * (np.clip(v, -.02, .02) * .8)[:, None]
    for q, o, (o_, a, th) in zip(p, out, D):
        nr = unit(unit(G.grad(q[None])[0]) + .5 * o); d = np.sign(o_[0]) or 1; f = R @ A(d * .2, .75, np.interp(th, [45, 80, 130], [.45, -.35, -1.0])); t = unit(f - nr * (f @ nr)); e = np.cross(nr, t); h_ = 1 if g.random() < .5 else -1; L = g.uniform(.066, .094) * s; w = g.uniform(.0115, .0150) * s; u = np.linspace(0, 1, 9)
        an = h_ * (-.7 + g.uniform(3.2, 4.8) * u ** 1.3) + g.normal(0, .35) if g.random() < .5 else h_ * g.uniform(.8, 1.1) * np.sin(5.2 * u + g.uniform(-.4, .6)) + g.normal(0, .3); st = L / 8 * np.interp(u, [0, .5, 1], [1.25, 1.05, .60]); xy = np.cumsum(np.stack([np.cos(an) * st, np.sin(an) * st], 1), 0) - A(st[0], 0) - A(L * .25, 0); up = np.interp(u, [0, .25, .6, 1], [-.006, .008, .014, g.uniform(.008, .015)]) * s
        P = q + t * xy[:, :1] + e * xy[:, 1:]
        for _ in range(6): P = P - G.grad(P) * np.clip(G.at(P), -.02, .02)[:, None]
        P = P + nr * up[:, None]; wd = w * np.interp(u, [0, .2, .55, 1], [.6, 1, .95, .60]); N = np.broadcast_to(nr, P.shape)
        F.add(tube(P[1:] + nr * .004, wd[1:] + .010, wd[1:] * .8 + .006, N[1:], 2), .005, sub=True); F.add(tube(P - nr * .003, wd, wd * .72, N, 2), .003); F.add(tube(P[1:-1] + nr * wd[1:-1, None] * .72, .0085, None, None, 2), .005, sub=True)

def make(h, lo, hi, all_=True):
    F = Field(lo, hi, h); torso(F); G, b, W = skull(F); face(G, b, W); F.merge(G, .012); return done(F)
def bust(h=.03): return make(h, (-.56, -.44, 3.80), (.56, .40, 5.06))
def head(h=.010): return make(h, (-.33, -.36, 4.30), (.33, .36, 5.06))

# ---- medal and papers
def slab(F, P, f, lift, k=.004):
    """A thin relief: P(X, Y, Z) -> (u, v, w) in its own frame; the skin lies at w = f(u, v), the back is lift deep. Worked out twice as fine, so that edges stay straight."""
    lo, hi, mp = P; G = Field(lo, hi, max(F.h * .5, .0045)); u, v, w = mp(*np.meshgrid(*G.ax, indexing='ij', sparse=True)); e = .003; u0, v0 = u.min(), v.min(); S = np.asarray(f(*np.meshgrid(np.arange(u0, u.max() + 2 * e, e), np.arange(v0, v.max() + 2 * e, e), indexing='ij', sparse=True)), f4)
    i, j = ((u - u0) / e).astype(f4), ((v - v0) / e).astype(f4); a, b = i.astype('i4'), j.astype('i4'); i, j = i - a, j - b; S = (S[a, b] * (1 - i) + S[a + 1, b] * i) * (1 - j) + (S[a, b + 1] * (1 - i) + S[a + 1, b + 1] * i) * j; d = np.maximum(w - S, -w - f4(lift)); d = d / np.clip(np.sqrt(sum(i * i for i in np.gradient(d, G.h))), .7, 9.); G.d = np.clip(d, -.3, .3).astype(f4); q, t = tri(G); F.solid(q, t, k)
def medal(h=.010, F=None):
    """Round medal with a rim, leaning back with the shaft; in low relief an invented man in profile, looking to the left: high bald brow, ear, curls at the back, clean chin, coat collar."""
    y0, z0 = MEDAL; F = F or Field((-.25, y0 - .09, z0 - .25), (.25, y0 + .07, z0 + .25), h); a = .07; c, s_ = np.cos(a), np.sin(a)
    mp = lambda X_, Y_, Z_: (X_ + 0 * Y_ + 0 * Z_, (Z_ - z0) * c - (Y_ - y0) * s_ + 0 * X_, -(Y_ - y0) * c - (Z_ - z0) * s_ + 0 * X_)
    head_ = [(-.010, .150), (-.044, .138), (-.068, .114), (-.078, .086), (-.080, .062), (-.084, .052), (-.077, .042), (-.090, .022), (-.108, .004), (-.105, -.005), (-.088, -.009), (-.085, -.018), (-.091, -.025), (-.083, -.031), (-.089, -.038), (-.080, -.047), (-.084, -.060), (-.078, -.074), (-.060, -.080), (-.032, -.074), (-.014, -.092), (-.018, -.120), (.080, -.120), (.078, -.045), (.106, .000), (.114, .050), (.096, .106), (.050, .143), (.018, .153)]      # brow, nose, lips, chin, jaw, neck, back of the head
    coat = [(-.040, -.092), (-.020, -.098), (.020, -.088), (.078, -.056), (.115, -.090), (.150, -.120), (.120, -.150), (.04, -.185), (-.04, -.187), (-.100, -.165), (-.085, -.130)]; lines_ = lambda u, v, L, w: sum(stroke(u, v, l, w) for l in L)
    def f(u, v):
        r_ = np.hypot(u, v); u, v = u / 1.10, v / 1.08; H = .022 + .015 * smooth(.178, .184, r_); q = inside(head_, u, v); t = inside(coat, u, v); m = (.012 + .028 * np.sqrt(np.clip(-q, 0, .034) / .034)) * smooth(.001, -.003, q); hair_ = smooth(-.004, .004, u - np.interp(v, [-.05, -.02, .02, .06, .10, .15], [.050, .036, .030, .018, .030, .060])) * (q < -.002)
        m = m + hair_ * (.007 + .007 * np.sin(95 * u + 60 * v + 2.2 * np.sin(48 * v)) * np.sin(70 * v - 40 * u))
        m = m + (q < 0) * (.008 * lines_(u, v, [[(-.080, .056), (-.062, .061), (-.044, .053)], [(.006, .038), (.022, .042), (.030, .026), (.020, .004), (.010, -.006), (.004, .012)]], .006) - .010 * lines_(u, v, [[(-.070, .042), (-.052, .042)], [(-.088, -.031), (-.066, -.034)], [(-.082, .000), (-.068, -.010), (-.060, -.030)]], .006) - .012 * stroke(u, v, [(-.060, -.090), (-.022, -.078), (.010, -.052), (.022, -.018)], .010))
        k = .026 * np.sqrt(np.clip(-t, 0, .025) / .025) + .007 * lines_(u, v, [[(-.030, -.105), (.030, -.112), (.090, -.085)], [(-.030, -.105), (-.045, -.140), (-.030, -.180)]], .010) * (t < 0); return np.where(r_ < .21, H + np.maximum(m, k), -.05 - (r_ - .21))
    slab(F, ((-.25, y0 - .09, z0 - .25), (.25, y0 + .07, z0 + .25), mp), f, .035); return F
def leaf(F, a, b, w, n, bend=.02):
    """Laurel leaf from its stalk a to its tip b, w = half its width, n = its upper side; a groove along the middle."""
    a, b, n = A(*a), A(*b), unit(n); d = b - a; n = unit(n - d * (n @ d) / (d @ d)); q = np.linspace(0, 1, 6); p = a + d * q[:, None] + n * (bend * np.sin(pi * q))[:, None]
    F.add(tube(p, w * A(.25, .80, 1.12, 1.02, .62, .20), .0120, n, 3), .003); F.add(tube(p[:-1] + n * .0145, .0055, None, None, 3), .005, sub=True)
def papers(h=.010, F=None):
    """Newspapers thrown on the block: a stack that leans on the pedestal and slides down to the back edge, sheets over sheets with sharp creases that fan out from its upper corner; over it a branch of laurel."""
    z0, y1 = PAPERS; F = F or Field((-.45, .66, z0 - .09), (.45, y1 + .13, z0 + .66), h); T = lambda *a, k=.006, **kw: F.add(tube(*a), k, **kw)
    o = A(0, y1 - .01, z0 + .015); up = unit(A(0, -.40, .25)); n = unit(A(0, .25, .40)); ku, kv = .93, .86; bundle = lambda w: 1 + .07 * np.abs((w / .062) % 1 - .5) + .05 * np.abs((w / .027 + .3) % 1 - .5); mp = lambda X_, Y_, Z_: (-X_ * bundle((Y_ - o[1]) * n[1] + (Z_ - o[2]) * n[2]), (Y_ - o[1]) * up[1] + (Z_ - o[2]) * up[2] + 0 * X_, (Y_ - o[1]) * n[1] + (Z_ - o[2]) * n[2] + 0 * X_)      # u = right in the photo from behind, v = up the slope
    g = np.random.default_rng(8); fan = A(.30, .62)
    def zig(t, seed, m, amp): e = np.random.default_rng(seed); k = np.sort(np.r_[-4, -3.3 + 2.5 * (np.arange(m) + e.uniform(.1, .9, m)) / m, 4]); hts = np.where(np.arange(len(k)) % 2, 1, 0) * e.uniform(.25, 1., len(k)); return amp * np.interp(t, k, hts)
    out = [(-.355, .000), (-.330, -.035), (-.200, -.055), (-.05, -.035), (.14, -.050), (.31, -.030), (.350, .040), (.345, .20), (.300, .36), (.250, .50), (.10, .575), (-.08, .56), (-.20, .47), (-.265, .33), (-.330, .14)]
    sheets_ = [([(-.355, .00), (-.34, -.03), (-.19, -.055), (-.02, .03), (-.02, .26), (-.28, .22)], .040, 21, 36), ([(-.12, -.035), (.15, -.045), (.32, -.02), (.34, .20), (.02, .20)], .034, 22, 30), ([(-.30, .11), (-.05, .055), (.16, .075), (.20, .36), (-.24, .38)], .066, 23, 26), ([(-.02, .15), (.22, .06), (.345, .12), (.31, .37), (.05, .42)], .084, 24, 22), ([(-.25, .27), (.00, .21), (.27, .25), (.245, .50), (.10, .57), (-.19, .47)], .104, 25, 28)]
    def f(u, v):
        u, v = u / ku, v / kv; t = np.arctan2(v - fan[1], u - fan[0]); q = inside(out, u, v); S = .020 + .040 * smooth(0, -.12, q) * smooth(-.02, .20, v); S = S + zig(t, 20, 36, .034)
        for P, lift, sd, m in sheets_: e = inside(P, u + .010 * np.sin(31 * v + sd), v + .010 * np.sin(27 * u + 2 * sd)); S = np.where(e < 0, np.maximum(S, lift + zig(t + .05 * np.sin(9 * v + sd) + .03 * np.sin(17 * u + sd), sd, m, .036)), S)
        return np.where(q < 0, S, -.05 - 8 * q)
    slab(F, ((-.42, .66, z0 - .09), (.42, y1 + .10, z0 + .55), mp), f, .60, .004)
    Z_ = F.ax[2][None, None, :]; Y_ = F.ax[1][None, :, None]; F.d = np.maximum(F.d, np.minimum(f4(z0 - .004) - Z_, f4(y1 + .004) - Y_)).astype(f4); F.d = np.maximum(F.d, np.maximum(f4(.70) - Y_, f4(z0 - .065) - Z_)).astype(f4)      # flat on the block, hanging only over its edge
    on = lambda u, v, c=.0: march(F, [o + A(-u * ku, 0, 0) + up * v * kv + n * .40], -n, c)[0]
    st = np.array([on(u, v, .006) for u, v in ((-.27, .06), (-.21, .17), (-.13, .28), (-.06, .40), (.0, .50), (.05, .57))]); T(st, A(.013, .013, .012, .012, .011, .010), None, None, 5, k=.006)
    for u, v, du, dv, w, c in ((-.21, .17, -.09, .07, .024, .03), (-.17, .23, .10, .02, .024, .03), (-.13, .29, -.12, .06, .028, .05), (-.11, .31, .07, .10, .028, .05), (-.07, .38, -.10, .11, .030, .05), (-.05, .42, .12, .03, .030, .04), (-.02, .47, -.07, .12, .030, .05), (.01, .51, .13, .05, .030, .03), (.04, .55, -.03, .10, .031, .02), (.05, .56, .10, .06, .031, .01), (-.24, .12, .09, -.03, .024, .03), (-.10, .33, -.03, .13, .028, .04), (.16, .47, .13, -.02, .028, .03), (.17, .46, .10, .09, .028, .03)): p = on(u, v, .006); leaf(F, p, p + (A(-du, 0, 0) + up * dv + n * c * .5) * .95, w, n + A(-du, 0, 0) * 2 + up * .3 * np.sign(dv), .014)
    return F
def bits(h=.03):
    y0, z0 = MEDAL; zp, y1 = PAPERS; F = Field((-.45, y0 - .09, zp - .09), (.45, y1 + .13, z0 + .25), h); M = done(medal(h, F.like())); F.d = np.minimum(M.d, done(papers(h, F.like())).d); return F      # each cleaned alone: done keeps one body
