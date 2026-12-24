# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Herculano in marble: long bell-shaped coat, short wide cape with a heavy turned-over collar. herculano(h) -> Field, h = cell in metres. Frame and cameras: model.py; read by eye from photos 401 and 201; sides and back invented, the face too.
Alone, for looking in cells of .010 to .014: herculano_head(h), herculano_hands(h)."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'eca', 'arch_men') if str(P_ / k) not in sys.path]
from group import *      # posed bodies, march, cloth, column, garb, lids, headframe, locks, done ...
from marques import mantle
pi, D, Y = np.pi, np.pi / 180, A(0, 1, 0)
TOP = 1.115      # as in model.py; the imports bring a TOP of their own
LO, HI = (-.60, -.47, 1.085), (.55, .48, 3.24)      # close round him: a cell of .006 has to fit into 1.9 GB
deg = lambda pts: [(a * D, z) for a, z in pts]
fold = lambda pts, H, w: (deg(pts), H, w)

# ---- the coat: (z, x, y, half width, depth in front, depth behind) from the top down
COAT = [(2.80, -.045, .03, .17, .15, .14), (2.70, -.04, .02, .27, .215, .20), (2.55, -.035, .02, .32, .265, .22), (2.35, -.04, .02, .325, .30, .23), (2.18, -.045, .02, .325, .315, .24), (2.00, -.045, .02, .345, .315, .26), (1.70, -.045, .02, .375, .335, .30), (1.40, -.045, .02, .405, .36, .33), (1.18, -.045, .02, .425, .38, .355)]
HEM = [(-180, 1.20), (-120, 1.185), (-90, 1.19), (-62, 1.215), (-42, 1.18), (-26, 1.225), (-14, 1.20), (4, 1.225), (11, 1.215), (20, 1.195), (30, 1.215), (42, 1.195), (52, 1.215), (75, 1.20), (120, 1.19), (180, 1.20)]
FOLDS = [fold(((13, 2.30), (15, 2.0), (16, 1.6), (17, .8)), .065, .050),      # the edge of the upper front, a shadow on photo left of it
         fold(((-14, 2.30), (-15, 1.6), (-13, .8)), .042, -.050), fold(((-36, 2.30), (-39, 1.7), (-41, .8)), .060, .080), fold(((40, 2.20), (42, 1.6), (43, .8)), .036, .080), fold(((68, 2.30), (69, 1.6), (68, .8)), .040, .075),
         fold(((-74, 2.40), (-77, 1.7), (-77, .8)), .045, .080), fold(((-114, 2.40), (-116, 1.6), (-118, .8)), .045, .090), fold(((-152, 2.40), (-153, 1.6), (-155, .8)), .050, -.085), fold(((172, 2.40), (173, 1.6), (172, .8)), .055, .085), fold(((116, 2.40), (119, 1.6), (121, .8)), .045, .100)]
# ---- the cape, open in front between two angles (last two numbers)
CAPE = [(2.88, -.045, .03, .13, .11, .10, -46, 46), (2.84, -.055, .03, .225, .15, .15, -38, 40), (2.76, -.065, .03, .310, .21, .20, -30, 34), (2.65, -.05, .02, .365, .29, .25, -20, 28), (2.45, -.03, .02, .43, .345, .285, -16, 19), (2.25, -.01, .02, .485, .365, .315, -13, 9), (2.08, -.005, .02, .515, .375, .335, -12, 8)]
CHEM = [(-180, 2.10), (-120, 2.12), (-88, 2.13), (-70, 2.17), (-56, 2.13), (-10, 2.115), (6, 2.19), (30, 2.24), (60, 2.28), (92, 2.28), (125, 2.19), (180, 2.10)]
CFOLDS = [fold(((-64, 2.75), (-61, 2.40), (-56, 1.8)), .035, .070), fold(((-92, 2.80), (-95, 2.40), (-93, 1.8)), .045, .085), fold(((-135, 2.80), (-138, 2.40), (-139, 1.8)), .040, .110), fold(((178, 2.80), (180, 2.45), (182, 1.8)), .045, .100),
          fold(((126, 2.80), (130, 2.45), (131, 1.8)), .045, .100), fold(((84, 2.80), (88, 2.50), (90, 1.9)), .040, .080), fold(((48, 2.75), (56, 2.55), (62, 1.9)), .025, .060)]
COLLAR = [(2.945, -.055, .05, .175, .10, .11, -72, 64), (2.915, -.055, .04, .235, .14, .165, -64, 54), (2.87, -.06, .03, .290, .19, .215, -56, 42), (2.80, -.06, .03, .333, .25, .255, -50, 31), (2.66, -.05, .03, .37, .33, .29, -47, 27)]
rad = lambda prof: [(*q[:6], q[6] * D, q[7] * D) for q in prof]

def he():
    a = [sq(*u) for u in (((0, -1, 0), (0, 0, 1)),) * 3 + (((-.05, -1, 0), (-.01, -.06, 1)), ((-.12, -1, -.06), (-.015, -.05, 1)))]; flat = [(.12, .16, .12), (.13, .17, .12), (.15, .19, .13), (.19, .22, .15)]
    do = lambda hip: person('male', S, hip, *a, {-1: dict(wrist=(-.142, -.345, 2.520), pole=(-.8, .6, -1), hand=unit((1, -.22, .20)), palm=(.15, 1, 0), curl=[(.28, 1.6, 1.0), (.34, 1.65, 1.0), (.44, 1.65, 1.0), (.58, 1.65, 1.0)], thumb=(.3, .5), girdle=.2),
        1: dict(wrist=(.158, -.350, 2.215), pole=(1, .6, -.3), hand=unit((-.52, -.02, -.84)), palm=(-.05, 1, 0), curl=flat, spread=.12, thumb=(.35, .25), girdle=.2)}, {}, dict(nose=.85, big=1.0, bridge=.05, jaww=.95, cheekw=.90, long=.012, chin=.004, bone=.003, socket=.003, brow=.003), (('hand', 1.10), ('thumb', 1.3), ('index', 1.3), ('middle', 1.3), ('ring', 1.3), ('little', 1.3)), BIG, slim)
    return do(HIP)
def slim(b):
    b.long.update({f + i + 'L': 1.42 for f in ('index', 'middle', 'ring', 'little') for i in '12'})      # his left fingers a third longer
    b.long.update(upperL=1.18, upper2L=1.18, foreL=1.1, fore2L=1.1, upperR=1.08, upper2R=1.08)
S, BIG, HIP = 1.17, 1.13, A(-.045, .02, 2.15)

def coat(F):
    G = F.like(); mantle(G, COAT, deg(HEM), FOLDS, .6, .01); z = F.ax[2][None, None, :]; G.d = np.maximum(G.d, np.minimum(-G.d - f4(.045), f4(1.30) - z)); F.d = np.minimum(F.d, G.d)      # hollow under the hem
    T = lambda q, w, t=None, n=None, k=.02, **kw: F.add(tube(q, w, t, n, 6), k, **kw)
    for x, y, t in ((-.185, .0, -.12), (.205, -.03, .22)):      # trouser ends and shoes
        T([(x * .8, .03, 1.42), (x, y + .05, 1.20), (x, y + .05, 1.13)], [.10, .080, .080]); f = unit(A(t, -1, 0)); p = A(x, y, TOP); T([p - f * .06 + Z * .045, p + f * .08 + Z * .050, p + f * .19 + Z * .037, p + f * .265 + Z * .026], [.048, .052, .056, .034], [.050, .050, .036, .024], Z)
    F.d = np.maximum(F.d, f4(TOP) - z)
    on = lambda q, o=0.: march(F, [(x, -.55, z) for x, z in q], Y, o)
    T(on([(-.042, 2.58), (-.035, 2.53), (-.005, 2.38), (.018, 2.24), (.022, 2.14)], -.004), [.030, .032, .024, .018, .010], [.030, .036, .030, .024, .012], -Y, .006, sub=True)      # the coat gapes between its two fronts
    T(on([(-.105, 2.62), (-.060, 2.50), (-.030, 2.38), (-.006, 2.24), (.004, 2.14)]), [.012, .014, .014, .014, .010], k=.012)
    T(on([(-.14, 2.075), (-.07, 2.095), (-.02, 2.135), (.04, 2.15)], .0), [.010, .016, .018, .012], k=.02)      # drawn up by the hand
    for x, z_ in ((-.055, 2.44), (-.030, 2.27), (.052, 2.44), (.052, 2.37)): F.add(ell(on([(x, z_)], .002)[0], (.021, .016, .021)), .001)
def sleeves(F):
    T = lambda q, w, t=None, n=None, k=.02, **kw: F.add(tube(q, w, t, n, 6), k, **kw)
    # his left: wide, out from under the cape, a turned cuff; its loose half hangs behind the forearm
    c, u = A(.196, -.338, 2.246), unit(A(-.50, -.45, -.55)); T([(.34, -.03, 2.33), (.29, -.19, 2.325), tuple(c - u * .03), tuple(c)], [.090, .090, .080, .070], [.080, .078, .068, .058], -Y, .015); q = np.linspace(0, 2 * pi, 21); e1 = unit(np.cross(u, Y)); e2 = np.cross(e1, u)
    for e, r_, w in ((-.012, .066, .014), (.020, .051, .013), (.042, .046, .012)): T(c + u * e + np.outer(np.sin(q), e1) * r_ + np.outer(np.cos(q), e2) * r_ * .86, w, k=.006)      # edge of the sleeve, two cuffs in it
    G = F.like(); G.add(tube([(.29, -.14, 2.34), (.310, -.11, 2.20), (.325, -.07, 2.09), (.328, -.04, 1.98)], [.09, .100, .085, .070], [.09, .11, .11, .10], (0, -1, 0), 6)); x, z = F.ax[0][:, None, None], F.ax[2][None, None, :]; G.d = np.maximum(G.d, f4(2.045) + (f4(.36) - x) * .25 - z); G.d = np.maximum(G.d, np.minimum(-G.d - f4(.03), f4(2.16) - z)); F.merge(G, .01)
def cape(F):
    G = F.like(); mantle(G, rad(CAPE), deg(CHEM), CFOLDS, .6, .005); z = F.ax[2][None, None, :]; G.d = np.maximum(G.d, np.minimum(-G.d - f4(.040), f4(2.36) - z)); F.merge(G, .006)
    G = F.like(); mantle(G, rad(COLLAR), deg([(-180, 2.75), (-90, 2.80), (-50, 2.80), (24, 2.71), (45, 2.74), (90, 2.79), (180, 2.75)]), (), .6, .005); F.merge(G, .003)
    F.add(tube([(.20, -.300, 2.40), (.26, -.275, 2.45), (.34, -.20, 2.43), (.41, -.10, 2.35)], [.04, .05, .05, .03], [.012, .018, .022, .012], (.5, -1, .3), 6), .06); F.add(tube([(.165, -.325, 2.32), (.195, -.340, 2.385), (.25, -.310, 2.415), (.32, -.240, 2.405), (.40, -.14, 2.33)], [.014, .022, .026, .026, .014], None, None, 6), .03)      # it lies over his left forearm in a thick bend
    F.add(tube([(-.335, -.10, 2.36), (-.28, -.205, 2.395), (-.215, -.290, 2.45), (-.135, -.318, 2.505)], [.05, .085, .10, .085], [.040, .050, .050, .042], (-.35, -1, .1), 6), .07)      # and hangs from the right one
    on = lambda q, o=0.: march(F, [(x, -.55, z) for x, z in q], Y, o); s_ = [(-.130, 2.845), (-.118, 2.76), (-.092, 2.67), (-.070, 2.60)]; cloth(F, [on([(x + a, z) for a in np.linspace(-.042, .044, 4)], .012) for x, z in s_], .013, lines=[], n=6, hem=0, k=.005); [F.add(ell(q, (.019, .015, .019)), .001) for q in on([(-.118, 2.80), (-.096, 2.705)], .002)]      # facing with buttons between neck and hand
    F.add(tube(on([(.158, 2.66), (.150, 2.55), (.128, 2.42), (.098, 2.28), (.090, 2.21)]), .007, None, None, 6), .006, sub=True)      # seam along the edge
def neckwear(F, b, W):
    """Standing collar, a wound dark cravat, the shirt below it."""
    nk, hd = W(b.head_of('neck')), W(b.head_of('head')); c = A(nk[0] * .5 + hd[0] * .5, .020, 2.822); q = np.linspace(0, 2 * pi, 25); ring = lambda z, r: c + np.stack([np.sin(q) * r, -np.cos(q) * r * 1.12, z - .030 * np.cos(q)], 1); T = lambda *a, k=.005, **kw: F.add(tube(*a), k, **kw); out = ring(0, 1.) - ring(0, 0.)
    T([c - Z * .10 - Y * .03, c + Z * .02], .098, k=.03); T(ring(.000, .106), .034, .016, out, 2); T(ring(-.002, .122), .006, None, None, 2, sub=True); cloth(F, [ring(.030, .100), ring(.050, .099), ring(.066, .102)], .013, lines=[], n=3, hem=.002, k=.004)
    f = c + A(0, -.132, -.035); F.add(ell(f, (.026, .020, .022)), .006); [T([f, f + A(d * .035, -.004, -.004), f + A(d * .062, .016, -.016)], [.010, .024, .016], .012, A(0, -1, .2), 4) for d in (1, -1)]
def eyeset(E, T):
    """Two eyes that survive the thinning, for both writers: E(centre, radii, blend) and T(points, half widths, blend) draw in the head at rest, metres from the middle of the eyes."""
    u = np.linspace(-1, 1, 9); e_ = np.array([.3, .7, 1, 1, 1, 1, 1, .7, .3])
    for d in (1, -1):
        E((d * .0325, -.0250, -.0010), (.0220, .0130, .0125), .006, sub=True); arc = lambda y, z0, z1: [(d * .0325 + .0205 * x, y + .0125 * x * x, z0 + z1 * (1 - x * x) - d * .001 * x) for x in u]; E((d * .0310, -.0010, .0175), (.0210, .0130, .0070), .008); E((d * .0325, .0020, -.0010), (.0205, .0170, .0155), .002); T(arc(-.0172, .0040, .0065), .0046 * e_, .001); T(arc(-.0142, -.0060, -.0050), .0038 * e_, .006); E((d * .0325 - .0015, -.0170, -.0015), (.0058, .0046, .0058), .002, sub=True)      # full under the brow, whole ball, lids 10 to 12 mm thick, a small drilled pupil
        T([(d * .008, -.0175, .0225), (d * .024, -.0195, .0250), (d * .042, -.0125, .0250), (d * .056, .004, .0200)], [.0060, .0080, .0072, .0040], .007)      # brow
def face(F, b, W):
    """Long, serious, clean-shaven, about 55: deep eyes under straight brows, long straight nose, thin closed mouth, furrows; short flat hair with a straight line over the forehead."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); T = lambda q, w, k, **kw: F.add(tube([H(*p) for p in q], np.asarray(w) * s, None, None, 5), k * s, **kw); E = lambda c, r, k, **kw: F.add(ell(H(*c), A(*r) * s, R), k * s, **kw)
    fy = np.linspace(-.075, .07, 150); sk = lambda x, z, o=0.: (x, fy[np.argmax(F.at(np.array([H(x, y, z) for y in fy])) < 0)] - o, z); zm = -.0745
    E((0, -.066, zm), (.040, .040, .032), .010, sub=True); E((0, .006, zm + .002), (.034, .0255, .032), .018); E((0, -.004, -.1060), (.025, .022, .019), .016); E((0, .022, -.050), (.050, .046, .044), .02)      # flat upper lip, firm chin
    eyeset(E, T)
    for d in (1, -1):
        E((d * .044, .010, -.024), (.016, .018, .012), .018)      # cheekbone
        T([sk(d * .0200, -.044), sk(d * .0275, -.056), sk(d * .0325, -.074)], [.0034, .0058, .0034], .010, sub=True)
    T([(0, -.014, .012), (0, -.026, -.012), (0, -.0370, -.033), (0, -.0365, -.040)], [.0055, .0060, .0082, .0082], .010); [E((d * .0118, -.0240, -.0445), (.0068, .0100, .0068), .004) for d in (1, -1)]      # nose
    y0 = sk(0, zm)[1]; L = lambda z, o, w, k, m=.0, **kw: T([(x, y0 + 20 * x * x + o, z + m * abs(x)) for x in (-.0255, -.018, -.009, 0, .009, .018, .0255)], np.array([.40, .85, 1, 1, 1, .85, .40]) * w, k, **kw)
    L(zm + .0068, .0022, .0050, .006, -.12); L(zm - .0074, .0026, .0052, .007, .10); F.add(tube([H(x, y0 + 20 * x * x - .0045, zm - .0004) for x in (-.026, -.018, -.009, 0, .009, .018, .026)], np.array([.5, 1, 1, 1, 1, 1, .5]) * .0034 * s, .0070 * s, R @ -Y, 5), .001 * s, sub=True); T([sk(-.013, zm - .0205), sk(0, zm - .0215), sk(.013, zm - .0205)], .0026, .012, sub=True)      # lips, the closed mouth, the hollow over the chin
    [T([sk(d * .0055, .022), sk(d * .0065, .034)], [.0040, .0030], .005, sub=True) for d in (1, -1)]; T([sk(-.030, .046), sk(0, .049), sk(.030, .046)], [.0016, .0026, .0016], .010, sub=True)      # frown
    D_, i, (x, y, z), s = headframe(F, b, W); line = np.interp(z, [-.055, -.030, .010, .023, .041, .058, .066, .084, .100], [.120, .110, .108, .060, .050, .036, .018, .004, -.006])      # behind this line there is hair
    on = np.maximum(smooth(-.001, .003, y - line) * smooth(-.075, -.050, z), smooth(.044, .050, y) * smooth(.064, .058, y) * smooth(-.022, -.010, z) * smooth(.036, .024, z)); a = np.arctan2(x, z - .015); n = locks(a + .10 * np.sin(22 * y), 23, -2.6, 2.6, 5, 2.4, .20); D_[i] -= (on * (.0085 + .0045 * n) * s).astype(f4)
SLIM, TALL = .86, 1.06      # his head against the body's own: narrower, and taller from the chin up
def head(F, M, b, W):
    """Worked out apart, twice as fine, then made narrower."""
    e = W(b.to('head', b.eye)); G = Field(e + A(-.19, -.14, -.225), e + A(.19, .28, .19), max(F.h * .5, .005)); [G.solid(v, f, .003) for v, f in M]; face(G, b, W)
    for ax in range(3): G.d[(slice(None),) * ax + ([0, -1],)] = .05
    v, q = done(G).mesh(); r_, _, up = b.rot_of('head').T; ch = W(b.to('head', b.eye + A(0, 0, -.115))); v = v - np.outer((v - e) @ r_, r_) * (1 - SLIM); v = v + np.outer(np.maximum((v - ch) @ up, 0), up) * (TALL - 1); F.solid(v, np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), .004)
def hands(F, b, W):
    """Full fingers with a cut line between them; a filling under the palm that lies on the coat."""
    F.add(ell((.095, -.300, 2.115), (.045, .055, .060)), .02); J = lambda n: W(b.head_of(n)); N = ('index', 'middle', 'ring', 'little')
    for t, k in (('R', .62), ('L', .35)):
        fingers(F, b, W, t); g = [[J(n + i + t) for i in '123'] + [W(b.to(n + '3' + t, b.bones[n + '3' + t][1]))] for n in N]; w = J('hand' + t); up = unit(b.G['hand' + t] @ A(-1 if t == 'R' else 1, 0, 0))
        if t == 'L': [F.add(tube([(i + j) / 2 - up * .009 for i, j in zip(p, q)], [.012, .012, .010, .003], None, None, 5), .006) for p, q in zip(g, g[1:])]      # no gaps between the long fingers
        for p, q in zip(g, g[1:]): m = [(i + j) / 2 for i, j in zip(p, q)]; e = np.array([w + (m[0] - w) * (1 - .25 * k), *m[:3]]); F.add(tube(e + up * A(.022, .021, .017, .012)[:, None], A(.004, .008, .008, .006) * (1 if t == 'R' else .75), None, None, 5), .004, sub=True)
        for p in g: F.add(ell(p[0] + up * .008, .0150), .014)      # knuckles
def herculano(h=.03, lo=LO, hi=HI):
    F = Field(lo, hi, h); M, b, W = he(); J = lambda n: W(b.head_of(n)); coat(F); cape(F); sleeves(F)
    G = F.like(); G.solid(*M[0], .004); G.d = np.maximum(G.d, F.ax[2][None, None, :] - f4(2.86)); F.merge(G, .004)
    neckwear(F, b, W); hands(F, b, W); head(F, M, b, W)
    return done(F)
def herculano_head(h=.012): return herculano(h, (-.30, -.34, 2.70), (.26, .26, 3.26))
def herculano_hands(h=.012): return herculano(h, (-.26, -.58, 1.96), (.40, -.10, 2.72))
