# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Oliveira Martins, marble: martins(h) -> Field, h = cell in metres; read by eye from photo 259. Frame of model.py: soles on z 1.115, he looks to -y, x = right in the photo = his left. The face is invented; back and sides too (no photo).
For looking only: head_m(h), hand_mr(h), hand_ml(h). The clothes functions are copies of those in castilho.py, so that a change there cannot reach him."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'arch_men', 'eca') if str(P_ / k) not in sys.path]
from group import *      # posed bodies, march, cloth, garb, column, headframe, locks, lids, done ...
from marques import mantle
pi, DEG, Y, TOP = np.pi, np.pi / 180, A(0, 1, 0), 1.115
tools = lambda F: (lambda p, w, t=None, n=None, k=.01, m=6, **kw: F.add(tube(p, w, t, n, m), k, **kw), lambda c, r, k=.01, R=None, **kw: F.add(ell(c, r, R), k, **kw))

# ---- clothes for any man; sizes in metres
def limb(F, line, R, folds, front, k=.02, hollow=.80, deep=.03):
    """Cloth round an arm or leg, worked out as a formula (no facets): R = [(across, to the front)] at the points of line, cut square and a little hollow at the hem.
    folds = (part of the line, angle, part of the line, angle, height, width) as in garb(): a crest with a long slope on one side and a steep drop on the other; angle 0 = front, pi/2 = left of a figure hanging down."""
    line = np.array(line, float); r = np.array([np.broadcast_to(q, 2) for q in R], float); u = unit(line[-1] - line[-2]); G, sl = window(F, line.min(0) - r.max() - .10, line.max(0) + r.max() + .10); p = np.vstack([line, line[-1] + u * .06]); r_ = np.vstack([r, r[-1:]]); q = spline(line, 8); folds = [(*f[:5], f[5] * 1.5) for f in folds]; L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); rad = lambda t: np.interp(t, np.linspace(0, 1, len(r)), r.mean(1))
    G.add(tube(p, r_[:, 0], r_[:, 1], front, 14, info=True), 1e-4, disp=lambda X_, Y_, Z_, U: -smooth(0, .03, U[0]) * relief(U[0], -U[1], folds, L, rad), m=.08)
    x, y, z = (g.reshape([-1 if i == j else 1 for j in range(3)]) - f4(line[-1][i]) for i, g in enumerate(G.ax)); G.d = np.maximum(G.d, x * f4(u[0]) + y * f4(u[1]) + z * f4(u[2])).astype(f4)
    if hollow: G.add(tube([line[-1] - u * deep, line[-1] + u * .06], r[-1, 0] * hollow, r[-1, 1] * hollow, front), .006, sub=True)
    q = np.maximum(f4(k) - np.abs(F.d[sl] - G.d), 0); F.d[sl] = np.minimum(F.d[sl], G.d) - q * q / f4(4 * k)
def shoe(F, ankle, way, floor=TOP, s=1.):
    """Heavy leather shoe with a welted sole and a heel; way = direction of the toe."""
    T, _ = tools(F); f = unit(A(way[0], way[1], 0)); B = A(ankle[0], ankle[1], floor); P = lambda a, z: B + f * a * s + Z * z * s
    T([P(-.055, .055), P(.05, .060), P(.14, .046), P(.222, .036)], A(.046, .052, .060, .040) * s, A(.062, .064, .046, .030) * s, Z, .015); T([P(-.070, .010), P(.05, .010), P(.15, .010), P(.245, .010)], A(.046, .046, .066, .036) * s, .013 * s, Z, .002); T([P(-.068, .02), P(-.02, .02)], .046 * s, .022 * s, Z, .004)
def trousers(F, legs, seat, k=.02):
    """Wide trousers. seat = [(centre, half width, half depth)] from the belt to the crotch; legs = [(line from hip to hem, [(across, to the front)] at its points, folds as in garb(), direction of the front)]."""
    c, w, t = zip(*seat); F.add(tube(np.array(c, float), w, t, Y, 5), .03)
    for line, R, folds, front in legs: limb(F, line, R, folds, front, k * 1.6)
def front_angle(prof, x, z):
    """Angle round the profile at which a point at x on its front lies."""
    q = np.asarray(prof, float); q = q[np.argsort(q[:, 0])]; c = [np.interp(z, q[:, 0], q[:, j]) for j in range(1, 5)]; a = np.linspace(-1.5, 1.5, 601); r = ((np.abs(np.sin(a)) / c[2]) ** 2.4 + (np.cos(a) / c[3]) ** 2.4) ** (-1 / 2.4); return float(np.interp(x, c[0] + r * np.sin(a), a))
def waistcoat(F, prof, hem, line, buttons, folds=()):
    """prof as in mantle(); hem = [(x, z)] its lower edge in front; line = [(x, z)] the edge where it closes; buttons = heights on that line."""
    T, E = tools(F); h = sorted((front_angle(prof, x, z), z) for x, z in hem); at = mantle(F, prof, [(-pi, h[0][1]), *h, (pi, h[-1][1])], folds, th=.9, k=.008); on = lambda q, o=0.: np.array([at(front_angle(prof, x, z), z, o) for x, z in q])
    T(on([(x + .006, z) for x, z in line], .002), .0040, k=.004, sub=True); T(on([(x - .010, z) for x, z in line], .001), .010, .005, k=.006)
    l = np.array(line)[::-1]
    for z in buttons: E(on([(np.interp(z, l[:, 1], l[:, 0]) - .018, z)], .004)[0], (.0130, .010, .0130), .001)
    return at
def coat(F, prof, right, left, hem, folds=(), th=.045, k=.008):
    """Open coat; prof as in mantle(); right, left = [(x, z)] its two front edges from the top down; hem = [(angle, z)]. Answers at(angle, z, off)."""
    z_ = np.unique(np.r_[[p[0] for p in prof], [z for _, z in right], [z for _, z in left]]); q = np.asarray(prof, float); q = q[np.argsort(q[:, 0])]; e = [np.array(s, float)[::-1] for s in (right, left)]
    full = [(z, *[np.interp(z, q[:, 0], q[:, j]) for j in range(1, 6)], *[front_angle(prof, np.interp(z, s[:, 1], s[:, 0]), z) for s in e]) for z in z_]; return mantle(F, full, hem, folds, th, k)
def lapel(F, on, rows, th=.013, k=.004, flip=1, up=.012):
    """Turned-over front; rows = [((x, z) at the fold, (x, z) at its free edge)] from the top down; on(x, z, off) = the coat's face."""
    g = [[on(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, up + .010 * np.sin(pi * u)) for u in np.linspace(0, 1, 4)] for a, b in rows]; cloth(F, g, th, lines=[], n=6, hem=0, edge=.1, flip=flip, k=k)
def coat_collar(F, c, a0, a1, inner, outer, r=.095, th=.012, k=.005, off=.006):
    """Turned-down collar from angle a0 (his right) round the back to a1, laid on what is sculpted so far; c = middle of the neck (x, y); inner, outer = heights of the fold and of the free edge [front, side, back]."""
    t = np.r_[np.linspace(a0, -pi, 9), np.linspace(pi, a1, 9)[1:]]; hgt = lambda v, a: np.interp(abs(a), [abs(a0), pi / 2, pi], v); rows = []
    for a in t:
        d = A(np.sin(a), -np.cos(a), 0); C = A(*c, 0); zi, zo = hgt(inner, a), hgt(outer, a); lay = lambda q, z: march(F, [C + d * (q + .22) + Z * (z + .22)], -d - Z, off)[0]      # seen slantwise from above, so that it rests on the shoulder and the back
        rows.append([C + d * (r - .012) + Z * (zi - .045), C + d * r + Z * (zi - .008), C + d * (r + .020) + Z * zi, lay(r + .022, (zi + zo) / 2 + .008), lay(r + .022, zo)])
    cloth(F, rows, th, lines=[], n=5, hem=0, edge=0, k=k)
def bow(F, c, wide=.10, drop=(.02, .02), s=1.):
    """Flat bow tie with a small knot, c = the knot; drop = how far its right and left end hang down."""
    T, E = tools(F)
    for d, dr in ((-1, drop[0]), (1, drop[1])):
        a = np.arctan2(dr, wide); R = np.stack([A(np.cos(a), .12 * d, -d * np.sin(a)), A(-.12 * d, 1, 0), A(d * np.sin(a), 0, np.cos(a))], 1); R /= np.linalg.norm(R, axis=0); m = c + A(d * wide * .56, .008, -dr * .5)
        F.add(solid(m, A(wide * .46, .010 * s, .020 * s), R, .005), .002); T([m - R[:, 0] * d * wide * .3 - R[:, 1] * .012 * s, m + R[:, 0] * d * wide * .15 - R[:, 1] * .012 * s], .004 * s, k=.004, sub=True)
    E(c + A(0, -.004, 0), A(.017, .018, .020) * s, .001)
def coat_sleeve(F, s, e, w, R, folds, front=(0, -1, 0), to=1., k=.02, cuff_=.010):
    """Sleeve from the shoulder to the wrist: R = radii at shoulder, upper arm, elbow, forearm, hem."""
    s, e, w = (np.asarray(q, float) for q in (s, e, w)); end = e + (w - e) * to; u = unit(end - e); T, E = tools(F); E(s, R[0] * .95, .04); limb(F, [s + Z * R[0] * .25, (s + e) / 2, e, (e + end) / 2, end], [(r, r) for r in R], folds, A(*front), k)
    if cuff_: limb(F, [end - u * .06, end + u * cuff_], [(R[-1] * .86,) * 2] * 2, (), A(*front), .002, .9, .015)      # the shirt's cuff
def roll(F, line, R, folds=(), front=(0, -1, 0), fill=.07, k=.012):
    """Cloth hanging as a roll, open below, `fill` metres deep."""
    limb(F, line, R, folds, A(*front), k, .64, fill)

# ---- the man
S = 1.22
def him():
    return person('male', S, (-.112, .01, 2.180), sq((.02, -1, 0), (-.05, 0, 1)), sq((.02, -1, 0), (-.05, .02, 1)), sq((.03, -1, 0), (-.04, .02, 1)), sq((.02, -1, 0), (-.06, -.20, 1)), sq((-.03, -1, -.19), (.01, -.19, 1)),
        {-1: dict(wrist=(-.468, -.105, 2.130), pole=(-1, .35, 0), hand=unit((.06, -.14, -1)), palm=(.80, .60, .1), curl=[(.95, 1.25, .8), (1.0, 1.3, .8), (1.05, 1.3, .8), (1.1, 1.3, .8)], spread=-.02, thumb=(.8, .7), girdle=.2),
          1: dict(wrist=(.150, -.205, 2.185), pole=(1, .30, -.1), hand=unit((-.62, -.40, -.62)), palm=(.05, .80, -.55), curl=[(.60, .5, .3), (.70, .55, .3), (.75, .6, .3), (.80, .65, .3)], spread=-.04, thumb=(.5, .4), girdle=.2)},
        {-1: ((-.150, -.085, 1.225), (-.12, -1, 0), (.02, -1, 0)), 1: ((.100, -.085, 1.225), (.10, -1, 0), (.62, -.78, 0))}, dict(nose=.85, big=1.0, bridge=.05, jaww=1.0, socket=.004, brow=.004, bone=.002, hollow=.002), (('hand', 1.14), ('thumb', 1.1), ('index', 1.1), ('middle', 1.1), ('ring', 1.1), ('little', 1.1)), .90, lambda b: [b.long.update(neck=.72, upperR=1.08, upper2R=1.08, foreR=1.06, fore2R=1.06, upperL=1.16, upper2L=1.16)] + [b.shrink(('foot' + t, 'toe'), 'foot' + t, 1.) for t in 'RL'])
VEST = [(2.875, -.150, .0, .066, .062, .075), (2.79, -.155, -.01, .10, .100, .09), (2.74, -.158, -.01, .14, .120, .12), (2.62, -.16, -.01, .20, .138, .15), (2.48, -.155, -.01, .205, .145, .15), (2.32, -.14, -.01, .195, .145, .14), (2.18, -.125, -.01, .200, .148, .15)]
COAT = [(2.87, -.152, -.005, .090, .080, .090), (2.81, -.155, -.005, .140, .105, .115), (2.72, -.150, -.005, .235, .150, .155), (2.62, -.160, -.01, .245, .175, .175), (2.48, -.155, -.01, .252, .192, .180), (2.32, -.150, -.01, .256, .198, .175), (2.16, -.145, -.01, .268, .205, .185), (2.00, -.140, -.01, .285, .215, .195), (1.85, -.135, -.01, .305, .225, .205), (1.60, -.130, -.01, .330, .240, .225)]
BACK = [(2.88, -.145, .0, .140, .02, .170), (2.81, -.140, .0, .250, .02, .218), (2.73, -.138, .0, .292, .02, .234), (2.62, -.138, .0, .288, .02, .232), (2.48, -.145, .0, .255, .02, .217), (2.32, -.145, .0, .255, .02, .217), (2.16, -.145, .0, .268, .02, .220), (2.00, -.140, .0, .288, .02, .228), (1.64, -.130, .0, .322, .02, .250)]      # the loose back of the coat, straight down from the shoulder blades
R_ = [(-.130, 2.83), (-.120, 2.62), (-.104, 2.50), (-.090, 2.37), (-.088, 2.10), (-.075, 1.90), (-.047, 1.715), (-.045, 1.60)]      # front edge of the panel on his right
L_ = [(-.112, 2.83), (-.108, 2.60), (-.090, 2.50), (-.060, 2.37), (-.010, 2.255), (.066, 2.140), (.10, 2.10), (.12, 1.60)]      # of the one on his left, pushed back
def clothes(F, J, b, W):
    T, E = tools(F)
    hR, kR, aR, hL, kL, aL = (J(n + t) for t in 'RL' for n in ('thigh', 'shin', 'foot'))
    trousers(F, [([hR + A(.005, 0, .02), (hR + kR) / 2, kR, (kR + aR) / 2, aR + Z * -.02], [(.104, .120), (.106, .117), (.104, .104), (.096, .098), (.080, .094)], ((.60, -.6, .74, .5, .012, .04), (.78, .9, .93, -.7, .026, .030), (.88, -1.1, .985, .5, .024, .026), (.40, .9, .80, .5, .016, .035), (.70, -1.3, .92, -.3, .016, .03)), A(0, -1, 0)),
                 ([hL + A(-.005, -.01, .02), (hL + kL) / 2, kL, (kL + aL) / 2, aL + Z * -.02], [(.112, .125), (.114, .122), (.108, .108), (.100, .100), (.086, .098)], ((.02, -.9, .22, 1.0, .024, .035), (.03, -.2, .12, 1.3, .020, .028), (.42, -.9, .56, .3, .014, .035), (.80, -.9, .93, .6, .020, .030), (.88, 1.2, .985, -.2, .020, .026), (.55, -1.0, .90, -.6, .016, .035)), A(.15, -1, 0))],
             [((-.12, -.01, 2.30), .180, .132), ((-.115, -.01, 2.16), .190, .142), ((-.11, .0, 2.06), .175, .135), ((-.11, .01, 1.98), .10, .09)])
    F.d = blur(F.d, 1).astype(f4)      # furrows without beads
    for t, w in (('R', (.03, -1, 0)), ('L', (.62, -.78, 0))): shoe(F, J('foot' + t), w)
    waistcoat(F, VEST, [(-.30, 2.26), (-.13, 2.22), (-.05, 2.215), (.04, 2.27)], [(-.105, 2.74), (-.095, 2.50), (-.075, 2.35), (-.050, 2.215)], (2.36, 2.29), [(((-10 * DEG, 2.36), (25 * DEG, 2.33), (55 * DEG, 2.36)), .012, .018), (((0 * DEG, 2.29), (28 * DEG, 2.275), (55 * DEG, 2.30)), .010, -.016)])
    at = coat(F, COAT, R_, L_, [(-pi, 1.67), (-100 * DEG, 1.675), (-62 * DEG, 1.675), (-50 * DEG, 1.71), (-34 * DEG, 1.69), (-20 * DEG, 1.685), (0, 1.715), (30 * DEG, 1.72), (31 * DEG, 2.10), (62 * DEG, 2.14), (70 * DEG, 2.20), (76 * DEG, 2.20), (80 * DEG, 1.72), (120 * DEG, 1.69), (pi, 1.67)],
        [(((-28 * DEG, 2.40), (-30 * DEG, 2.10), (-34 * DEG, 1.66)), .032, .045), (((-58 * DEG, 2.55), (-56 * DEG, 2.20), (-60 * DEG, 1.66)), .034, .050), (((-6 * DEG, 2.10), (-8 * DEG, 1.90), (-12 * DEG, 1.66)), .026, -.040), (((-95 * DEG, 2.30), (-92 * DEG, 2.0), (-98 * DEG, 1.66)), .024, .05),
         (((52 * DEG, 2.68), (44 * DEG, 2.48), (40 * DEG, 2.2)), .016, .035), (((30 * DEG, 2.55), (30 * DEG, 2.40), (32 * DEG, 2.2)), .010, -.030)]); on = lambda x, z, o=0.: at(front_angle(COAT, x, z), z, o)
    for d, t in ((-1, 'R'), (1, 'L')):
        s, e, w = (J(n + t) for n in ('upper', 'fore', 'hand'))
        coat_sleeve(F, s - Z * .02, e, w, (.092, .094, .092, .080, .068), ((.06, -.5 * d, .30, 1.2 * d, .030, .035), (.32, -1.2 * d, .48, 1.0 * d, .024, .034), (.44, 1.6 * d, .60, -.6 * d, .026, .034), (.56, -.9 * d, .74, 1.2 * d, .020, .032), (.20, 1.9 * d, .46, 2.6 * d, .022, .04), (.74, .9 * d, .90, -.6 * d, .014, .03)), (0, -1, 0) if d < 0 else (-.3, -1, .1))
    d = DEG; bk = mantle(F, BACK, [(-pi, 1.67), (-100 * d, 1.675), (100 * d, 1.69), (pi, 1.67)], [(((-142 * d, 2.40), (-146 * d, 2.10), (-142 * d, 1.62)), .026, .055), (((140 * d, 2.40), (145 * d, 2.10), (141 * d, 1.62)), .026, -.055)], th=.95, k=.05, power=3.); T([bk(pi, z, .0) for z in (2.08, 1.85, 1.64)], [.006, .010, .012], k=.008, sub=True)      # the slit
    LR = [((-.150, 2.765), (-.268, 2.762)), ((-.148, 2.738), (-.306, 2.728)), ((-.142, 2.69), (-.262, 2.662)), ((-.133, 2.63), (-.188, 2.608)), ((-.125, 2.590), (-.130, 2.585))]; LL = [((-.080, 2.765), (-.004, 2.762)), ((-.085, 2.738), (.036, 2.728)), ((-.092, 2.69), (-.004, 2.662)), ((-.103, 2.63), (-.070, 2.608)), ((-.108, 2.590), (-.104, 2.580))]
    T([on(x, z, .002) for x, z in ((-.108, 2.585), (-.090, 2.50), (-.058, 2.37), (-.008, 2.255), (.030, 2.200), (.068, 2.150), (.082, 2.20), (.092, 2.28))], [.006, .011, .013, .013, .012, .010, .010, .008], k=.006); T([on(x - .016, z - .012, -.012) for x, z in ((-.090, 2.50), (-.058, 2.37), (-.008, 2.255), (.050, 2.170))], .012, k=.004, sub=True)      # the loose edge of the breast, thick and clear of the waistcoat
    lapel(F, on, LR, .012, flip=-1, up=.010); lapel(F, on, LL, .012, up=.012);
    for q, d in ((LR, -1), (LL, 1)): T([on(p[1][0] + d * .013, p[1][1] - .006, .008) for p in q[:-2]], .011, k=.006, sub=True)      # a shadow under the free edge
    for x, z in ((-.200, 2.555), (-.196, 2.435), (-.194, 2.305), (-.196, 2.150), (-.020, 2.560), (.015, 2.440), (.047, 2.320)): E(on(x, z, .002), (.0200, .010, .0200), .001)
    c = J('neck') + A(0, .0, .03); q = np.linspace(.30, 2 * pi - .30, 21); ring = lambda r, z: np.stack([c[0] + r * np.sin(q), c[1] - r * np.cos(q), z + .010 - .02 * np.cos(q)], 1); cloth(F, [ring(.080, 2.78), ring(.076, 2.890)], .012, lines=[], n=4, hem=.003, k=.004)
    for d in (1, -1): T(march(F, [(-.150 + d * x, -.40, z) for x, z in ((.022, 2.822), (.048, 2.832), (.070, 2.858))], Y, .002), [.012, .019, .012], .007, -Y, .003)      # the wings of the shirt collar
    bow(F, march(F, [(-.150, -.40, 2.772)], Y, .022)[0], .088, (.022, .022), 1.35)
def collar(F): coat_collar(F, (-.150, .01), -46 * DEG, 46 * DEG, (2.815, 2.880, 2.895), (2.720, 2.745, 2.770), .092, .015)
def skirt(F, J):
    """The pushed-back half of the coat: in a fold over his left wrist, along the thigh, and behind him down to the plinth."""
    T, E = tools(F); d = DEG
    mantle(F, [(2.10, -.08, .06, .20, .06, .08), (1.80, -.080, .07, .250, .09, .09), (1.66, -.065, .09, .265, .11, .09), (1.5, -.055, .11, .280, .125, .115), (1.3, -.055, .12, .320, .135, .145), (1.115, -.055, .12, .335, .145, .165)], [(-pi, 1.10), (pi, 1.10)],
        [(((-4 * d, 1.75), (8 * d, 1.45), (2 * d, 1.10)), .034, .045), (((20 * d, 1.60), (30 * d, 1.35), (24 * d, 1.10)), .030, -.045), (((-70 * d, 1.55), (-62 * d, 1.35), (-70 * d, 1.10)), .035, .05), (((-120 * d, 1.62), (-126 * d, 1.40), (-120 * d, 1.10)), .032, -.05), (((-165 * d, 1.65), (-160 * d, 1.40), (-166 * d, 1.10)), .034, .06), (((150 * d, 1.70), (155 * d, 1.42), (148 * d, 1.10)), .034, -.05), (((112 * d, 1.75), (108 * d, 1.45), (114 * d, 1.10)), .030, .05), (((72 * d, 1.75), (76 * d, 1.45), (70 * d, 1.10)), .030, -.04)], th=.95, k=.012, power=2.7)
    fl = mantle(F, [(2.18, .03, .0, .130, .180, .06), (2.00, .025, .0, .140, .212, .07), (1.85, .025, -.005, .150, .238, .08), (1.66, .030, -.005, .165, .262, .09)], [(-pi, 2.3), (5 * d, 2.3), (9 * d, 2.05), (16 * d, 1.740), (28 * d, 1.70), (40 * d, 1.725), (55 * d, 1.695), (118 * d, 1.70), (124 * d, 2.3), (pi, 2.3)],
        [(((24 * d, 2.16), (26 * d, 1.95), (28 * d, 1.66)), .020, .030), (((48 * d, 2.16), (46 * d, 1.95), (50 * d, 1.66)), .024, -.035)], th=.075, k=.006); T([fl(a * d, z, -.010) for a, z in ((7.5, 2.14), (9.5, 2.03), (12, 1.90), (16, 1.75), (24, 1.712))], .015, k=.010)      # its rolled edge
    mantle(F, [(2.36, .150, .06, .020, .03, .04), (2.26, .180, .03, .060, .11, .10), (2.12, .195, .0, .084, .175, .14), (1.98, .202, .0, .082, .165, .15), (1.88, .196, .01, .062, .12, .13), (1.80, .180, .02, .030, .06, .08)], None, [(((-55 * d, 2.24), (-25 * d, 2.05), (30 * d, 1.955), (110 * d, 2.02)), .018, .050), (((-15 * d, 2.24), (30 * d, 2.12), (100 * d, 2.10)), .013, .045), (((-30 * d, 1.95), (15 * d, 1.87), (70 * d, 1.88)), .010, .035)], th=.95, k=.03)
def knuckles(F, b, W, t):
    """Fingers as fingers() of the Eca group, a little thinner."""
    J = lambda n, e=0: W(b.to(n + t, b.bones[n + t][e]))
    for n, r in (('index', .0125), ('middle', .0130), ('ring', .0125), ('little', .0112), ('thumb', .0145)):
        q = np.array([J(n + '1'), J(n + '2'), J(n + '3'), J(n + '3', 1)]); F.add(tube(q, r * A(1.05, 1.04, .96, .84), None, None, 4), .002)
    K = [[J(f + i) for i in '123'] for f in ('index', 'middle', 'ring', 'little')]; pn = b.G['hand' + t] @ A(1 if t == 'R' else -1, 0, 0)
    for p, q in zip(K, K[1:]): m = [(i + j) / 2 for i, j in zip(p, q)]; F.add(tube([m[0] - pn * .017, m[1] - pn * .013, m[2] - pn * .014], [.004, .0070, .0050], None, None, 4), .003, sub=True)      # shadow between the fingers
# the head is measured at rest from the middle of the eyes: x to its left, y back, z up
def head(F, b, W):
    """About 45: high forehead, short hair combed back from it, ears free, drooping moustache, short full beard on the jaw, shaven cheeks."""
    visage(F, b, W, .35); s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); E = lambda c, r, k=.02, **kw: F.add(ell(H(*c), A(*r) * s, R), k, **kw)
    [E((d * .0335, .0040, -.001), (.0190, .0175, .0140), .004) for d in (1, -1)]; F.add(tube([H(0, -.012, .012), H(0, -.024, -.010), H(0, -.037, -.032), H(0, -.038, -.041)], A(.0062, .0072, .0092, .0098) * s, None, None, 5), .008); [E((d * .0125, -.0250, -.0440), (.0078, .0105, .0072), .005) for d in (1, -1)]
    E((0, .092, .034), (.074, .095, .082)); E((0, .118, -.045), (.060, .054, .080)); E((0, .100, -.105), (.052, .050, .060)); E((0, .012, -.104), (.036, .038, .028), .03)
    [E(q, r, .015) for q, r in (((0, .006, -.106), (.050, .046, .046)), *(((d * .040, .020, -.078), (.030, .042, .046)) for d in (1, -1)), *(((d * .062, .046, -.040), (.016, .026, .046)) for d in (1, -1)))]      # beard: full masses first, its locks only on them
    D, i, (x, y, z), s_ = headframe(F, b, W); ax = np.abs(x)
    line = np.interp(z, [-.060, -.035, -.010, .008, .024, .040, .052, .064, .076, .090, .110], [.066, .062, .052, .044, .040, .046, .048, .040, .026, .010, .000]); low = np.interp(y, [.05, .075, .10, .13, .17], [-.036, -.022, -.070, -.108, -.112]); on = smooth(-.002, .006, y - line) * smooth(-.004, .012, z - low) * np.where(ax > .05, smooth(.95, 1.35, np.hypot((y - .084) / .017, (z + .012) / .029)), 1)
    a = np.arctan2(x, z + .015); t = np.abs(a); q = a + np.sign(a) * 3.2 * np.maximum(.085 - y, 0) * smooth(.9, 1.5, t) + .05 * np.sin(38 * y + 3 * a) + 1.2 * (y - .05) * smooth(1.2, .4, t); v = np.maximum(locks(q, 23, -2.7, 2.7, 3, 3., .13), .85 * locks(q + .10 * np.sin(30 * y + 1), 16, -2.8, 2.8, 6, 3., .12))
    hair = on * (.002 + .0140 * v * (1 - .6 * smooth(.010, -.025, z)) + .0060 * np.exp(-((y - line - .014) / .012) ** 2) * (z > .03) + .0070 * np.exp(-((y - line - .046 - .006 * np.sin(5 * a)) / .014) ** 2) * (z > .04))
    g = np.arctan2(x, -(y - .050)); up = np.interp(ax, [0, .012, .022, .030, .042, .055, .070, .085], [-.0760, -.0770, -.0800, -.0800, -.0740, -.0640, -.0440, -.0100]); be = smooth(.006, -.010, z - up) * smooth(.080, .066, y) * smooth(-.010, .004, z - np.interp(y, [-.01, .02, .045, .08], [-.140, -.130, -.110, -.080])); n = locks(g + 2.6 * (z + .08) * np.sign(g) + .06 * np.sin(120 * z + 2 * g), 17, -2.2, 2.2, 8, 2.6, .16)
    beard = be * .0075 * n; D[i] -= (np.maximum(hair, beard) * s_).astype(f4)
    for d in (1, -1):
        L = lambda q, w, k, **kw: F.add(tube([H(d * x, y, z) for x, y, z in q], np.array(w) * s, None, None, 5), k * s, **kw)
        L([(.000, -.0340, -.0670), (.016, -.0375, -.0725), (.034, -.0300, -.0835), (.048, -.0180, -.0980), (.055, -.0090, -.1140)], [.0165, .0180, .0165, .0125, .0065], .003)      # moustache: one piece a side, up against the nose
        L([(.000, -.0440, -.0935), (.016, -.0450, -.0985), (.034, -.0350, -.1070), (.046, -.0240, -.1160)], [.0034, .0044, .0046, .0026], .003, sub=True); L([(.018, -.0560, -.0690), (.032, -.0490, -.0780), (.044, -.0360, -.0920)], [.0016, .0032, .0018], .003, sub=True)      # shadow under it, a furrow along it
        L([(.007, -.0230, .0190), (.028, -.0255, .0245), (.052, -.0110, .0210)], [.0050, .0062, .0040], .006); E((d * .0190, -.0070, -.0040), (.0080, .0080, .0070), .006); E((d * .0165, -.0100, .0070), (.0080, .0110, .0120), .006)      # straight brow
        u = np.linspace(-1, 1, 7); w = [.5, .85, 1, 1, 1, .85, .5]; E((d * .0335, -.0010, .0150), (.0230, .0200, .0110), .006); E((d * .0335, -.0035, -.0020), (.0190, .0185, .0140), .002)      # ball, then both lids, thick enough for the cell
        L([(.0335 + .0190 * i, -.0230 + .0100 * i * i + .0040 * i, .0020 + .0085 * (1 - i * i)) for i in u], .0050 * A(*w), .0015); L([(.0335 + .0180 * i, -.0190 + .0090 * i * i + .0040 * i, -.0050 - .0085 * (1 - i * i)) for i in u], .0040 * A(*w), .003)
        E((d * .078, .084, -.012), (.0150, .019, .031), .010); E((d * .0940, .080, -.012), (.006, .008, .014), .004, sub=True)      # ear and its hollow
def martins(h=.03, lo=(-.62, -.46, 1.06), hi=(.42, .46, 3.27)):
    F = Field(lo, hi, h); M, b, W = him(); J = lambda n: W(b.head_of(n)); G = F.like(); [G.solid(v, f, .003) for v, f in M]; head(G, b, W); [knuckles(G, b, W, t) for t in 'RL']; clothes(F, J, b, W); skirt(F, J); F.merge(G, .003); collar(F)
    return done(F)
def head_m(h=.011): return martins(h, (-.46, -.40, 2.62), (.16, .32, 3.27))
def hand_mr(h=.010): return martins(h, (-.60, -.22, 1.88), (-.30, .14, 2.24))
def hand_ml(h=.010): return martins(h, (-.08, -.36, 1.96), (.30, .02, 2.32))
