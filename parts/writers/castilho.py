# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Castilho, marble: castilho(h) -> Field, h = cell in metres; read by eye from photo 404. Frame of model.py: soles on z 1.115, he looks to -y, x = right in the photo = his left. The face is invented; back and sides too (no photo).
For looking only: head_c(h), hand_cr(h), hand_cl(h). For any man in a coat: trousers, shoe, waistcoat, coat, front_angle, lapel, coat_collar, coat_sleeve, bow, roll."""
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
    G.add(tube(p, r_[:, 0], r_[:, 1], front, 14, info=True), 1e-4, disp=lambda X_, Y_, Z_, U: -smooth(0, .03, U[0]) * relief(U[0], -U[1], folds, L, rad), m=.08); G.d = blur(G.d, max(1, round(.010 / F.h)))      # evens out the joints of the tube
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
    s, e, w = (np.asarray(q, float) for q in (s, e, w)); end = e + (w - e) * to; u = unit(end - e); T, E = tools(F); E(s, R[0], .04); limb(F, [s + Z * R[0] * .25, (s + e) / 2, e, (e + end) / 2, end], [(r, r) for r in R], folds, A(*front), k)
    if cuff_: limb(F, [end - u * .06, end + u * cuff_], [(R[-1] * .86,) * 2] * 2, (), A(*front), .002, .9, .015)      # the shirt's cuff
def roll(F, line, R, folds=(), front=(0, -1, 0), fill=.07, k=.012):
    """Cloth hanging as a roll, open below, `fill` metres deep."""
    limb(F, line, R, folds, A(*front), k, .64, fill)

# ---- the man
S, BIG = 1.22, 1.0
def him():
    ch, hd = ((.10, -1, 0), (.02, -.03, 1)), ((-.04, -1, -.22), (-.03, -.26, 1))
    M, b, W = person('male', S, (.015, .05, 2.165), sq((.05, -1, 0), (.06, 0, 1)), sq((.08, -1, 0), (.03, .02, 1)), sq(*ch), sq((.04, -1, 0), (.33, -.42, 1)), sq(*hd),
        {-1: dict(wrist=(-.2555, -.090, 2.188), pole=(-1, -.10, 0), hand=unit((.32, -.40, -1)), palm=(.35, 1, 0), curl=[(.0, .10, .10), (.02, .14, .12), (.05, .18, .14), (.08, .24, .16)], spread=.10, thumb=(.15, .12), girdle=.2),
          1: dict(wrist=(.325, -.070, 2.150), pole=(1, .9, 0), hand=unit((.02, -.16, -1)), palm=(-.45, 1, 0), curl=[(.16, .40, .3), (.20, .44, .3), (.25, .48, .3), (.30, .52, .3)], spread=.08, thumb=(.4, .4), girdle=.2)},
        {-1: ((-.050, .045, 1.225), (-.10, -1, 0), (-.06, -1, 0)), 1: ((.150, -.055, 1.225), (.22, -1, 0), (.62, -.80, 0))}, dict(nose=.8, big=1.08, bridge=.05, jaww=1.0, socket=.004, brow=.004, bone=.002, hollow=.002), (('hand', 1.12), ('thumb', 1.12), ('index', 1.12), ('middle', 1.12), ('ring', 1.12), ('little', 1.12)), BIG, lambda b: [b.long.update(neck=.82, upperR=1.07, upper2R=1.07, foreR=1.07, fore2R=1.07, upperL=1.1, upper2L=1.1, foreL=1.1, fore2L=1.1)] + [b.shrink(('foot' + t, 'toe'), 'foot' + t, 1.) for t in 'RL'])
    return M, b, W
VEST = [(2.83, .045, .0, .085, .085, .09), (2.76, .035, .01, .13, .125, .12), (2.66, .03, .02, .20, .150, .15), (2.52, .035, .02, .205, .165, .15), (2.36, .05, .02, .185, .160, .14), (2.20, .055, .02, .195, .165, .15)]
COAT = [(2.86, .045, .02, .095, .085, .095), (2.80, .035, .02, .150, .120, .125), (2.74, .02, .025, .215, .150, .155), (2.66, .015, .03, .250, .175, .175), (2.52, .015, .03, .262, .190, .180), (2.36, .02, .03, .250, .185, .165), (2.22, .02, .03, .275, .195, .185), (2.08, .02, .03, .290, .200, .200), (1.90, .02, .03, .300, .205, .215)]
BACK = [(2.87, .03, .0, .140, .02, .175), (2.80, .03, .0, .250, .02, .235), (2.73, .03, .0, .302, .02, .262), (2.64, .03, .0, .302, .02, .268), (2.48, .03, .0, .276, .02, .272), (2.28, .03, .0, .272, .02, .278), (2.08, .025, .0, .285, .02, .287), (1.82, .02, .0, .305, .02, .300)]      # the loose back of the coat, straight down from the shoulder blades
def clothes(F, J, b, W):
    T, E = tools(F)
    for t, w in (('R', (-.06, -1, 0)), ('L', (.62, -.80, 0))): shoe(F, J('foot' + t), w)
    hR, kR, aR, hL, kL, aL = (J(n + t) for t in 'RL' for n in ('thigh', 'shin', 'foot'))
    trousers(F, [([hR + A(.005, 0, .02), (hR + kR) / 2, kR, (kR + aR) / 2, aR + Z * -.012], [(.105, .125), (.098, .115), (.084, .098), (.077, .092), (.074, .092)], ((.80, .9, .95, -.7, .026, .030), (.90, -1.1, .99, .5, .024, .028), (.03, .15, .74, -.05, .014, .035), (.62, 1.2, .84, .1, .018, .035), (.70, -1.3, .92, -.3, .016, .03), (.02, 1.2, .16, .3, .018, .03)), A(-.1, -1, 0)),
                 ([hL + A(-.005, -.01, .02), (hL + kL) / 2, kL, (kL + aL) / 2, aL + Z * -.012], [(.110, .125), (.106, .118), (.090, .100), (.080, .095), (.076, .095)], ((.05, -1.3, .46, .6, .044, .050), (.02, -.9, .20, 1.1, .034, .032), (.01, -.3, .11, 1.3, .030, .026), (.30, .9, .52, 1.3, .016, .04), (.84, -.9, .96, .5, .018, .034), (.90, 1.3, .985, .0, .016, .028), (.55, 1.0, .88, .7, .016, .035)), A(.22, -1, 0))],
             [((.05, .03, 2.32), .175, .145), ((.045, .03, 2.18), .192, .155), ((.03, .04, 2.08), .175, .135), ((.03, .05, 2.0), .10, .09)])
    T(march(F, [(x, -.40, z) for x, z in ((.042, 2.30), (.040, 2.15), (.030, 2.04), (.020, 1.97))], Y, 0.), .005, k=.006, sub=True)
    waistcoat(F, VEST, [(-.12, 2.33), (-.07, 2.30), (.005, 2.222), (.045, 2.255), (.095, 2.215), (.20, 2.245), (.24, 2.26)], [(.055, 2.76), (.062, 2.62), (.060, 2.45), (.055, 2.32), (.045, 2.255)], (2.60, 2.53, 2.455, 2.385, 2.32), [(((-50 * DEG, 2.535), (-25 * DEG, 2.505), (2 * DEG, 2.515)), .011, .018), (((8 * DEG, 2.50), (30 * DEG, 2.49), (55 * DEG, 2.52)), .008, -.016), (((-45 * DEG, 2.41), (-15 * DEG, 2.425), (5 * DEG, 2.418)), .011, -.018), (((0, 2.435), (28 * DEG, 2.412), (50 * DEG, 2.43)), .012, .017), (((-40 * DEG, 2.36), (-5 * DEG, 2.345)), .007, .014)])
    R_, L_ = [(-.045, 2.86), (-.055, 2.76), (-.062, 2.60), (-.052, 2.50), (-.052, 2.40), (-.085, 2.31), (-.15, 2.22), (-.205, 2.14), (-.25, 2.08), (-.27, 1.9)], [(.135, 2.86), (.150, 2.76), (.145, 2.62), (.150, 2.50), (.185, 2.38), (.225, 2.28), (.255, 2.16), (.275, 2.05), (.28, 1.9)]
    at = coat(F, COAT, R_, L_, [(-pi, 1.95), (-90 * DEG, 1.98), (-60 * DEG, 2.10), (-45 * DEG, 2.12), (45 * DEG, 2.05), (90 * DEG, 1.98), (pi, 1.95)],
        [(((a * DEG, 2.74), (a1 * DEG, 2.55), (a2 * DEG, 2.36)), H, w_) for a, a1, a2, H, w_ in ((66, 56, 50, .014, -.030),)] + [(((a * DEG, 2.34), (a1 * DEG, 2.18), (a2 * DEG, 1.90)), .022, w_) for a, a1, a2, w_ in ((-112, -108, -114, .05), (-52, -48, -50, .035))]); on = lambda x, z, o=0.: at(front_angle(COAT, x, z), z, o)
    for d, s, e, w in ((-1, *(J(n + 'R') for n in ('upper', 'fore', 'hand'))), (1, *(J(n + 'L') for n in ('upper', 'fore', 'hand')))):
        coat_sleeve(F, s - Z * .02, e, w, (.092, .092, .088, .075, .064), ((.06, -.5 * d, .30, 1.2 * d, .030, .035), (.32, -1.2 * d, .48, 1.0 * d, .032, .030), (.44, 1.6 * d, .60, -.6 * d, .034, .030), (.56, -.9 * d, .74, 1.2 * d, .026, .028), (.20, 1.9 * d, .46, 2.6 * d, .022, .04), (.74, .9 * d, .90, -.6 * d, .014, .03)))
    d = DEG; mantle(F, BACK, [(-pi, 1.85), (-125 * d, 1.86), (-90 * d, 1.92), (90 * d, 1.92), (125 * d, 1.86), (pi, 1.85)], [(((-146 * d, 2.58), (-150 * d, 2.25), (-147 * d, 1.80)), .026, .085), (((178 * d, 2.52), (174 * d, 2.20), (177 * d, 1.80)), .028, .090), (((139 * d, 2.58), (144 * d, 2.25), (140 * d, 1.80)), .026, -.085)], th=.95, k=.05, power=3.)
    LR = [((-.052, 2.772), (-.172, 2.732)), ((-.055, 2.72), (-.184, 2.698)), ((-.060, 2.63), (-.166, 2.622)), ((-.058, 2.55), (-.112, 2.545)), ((-.050, 2.50), (-.062, 2.50))]; LL = [((.142, 2.772), (.238, 2.726)), ((.148, 2.72), (.246, 2.695)), ((.146, 2.63), (.224, 2.62)), ((.146, 2.54), (.188, 2.535)), ((.156, 2.47), (.170, 2.47))]
    lapel(F, on, LR, .016, flip=-1, up=.022); lapel(F, on, LL, .014, up=.018);
    for q, d in ((LR, -1), (LL, 1)):      # a shadow beside the free edge, and the cut between collar and lapel
        T([on(p[1][0] + d * .013, p[1][1] - .004, .010) for p in q[:-1]], .011, k=.006, sub=True); (x0, z0), (x1, z1) = q[0]; T([on(x0 + d * .040, z0 - .004, .030), on(x1 - d * .02, z1 + .012, .024), on(x1 + d * .02, z1 + .010, .018)], [.006, .012, .016], k=.003, sub=True)
    for x, z in ((-.150, 2.50), (-.158, 2.40), (-.172, 2.30), (.232, 2.50), (.236, 2.41)): E(on(x, z, .004), (.0145, .011, .0145), .001)
    for d, x in ((-1, -.055), (1, .165)):      # button holes
        for z in (2.475, 2.42, 2.365): x_ = np.interp(z, *np.array((R_ if d < 0 else L_)[::-1]).T[::-1]); T([on(x_ + d * .010, z, .002), on(x_ + d * .030, z, .002)], .0035, k=.003, sub=True)
    c = J('neck') + A(-.005, .0, .03); q = np.linspace(.35, 2 * pi - .35, 21); ring = lambda r, z: np.stack([c[0] + r * np.sin(q), c[1] - r * np.cos(q), z + .012 - .03 * np.cos(q)], 1); cloth(F, [ring(.088, 2.80), ring(.086, 2.86)], .011, lines=[], n=4, hem=.003, k=.004)
    bow(F, march(F, [(.050, -.40, 2.778)], Y, .026)[0], .100, (.010, .044))
    for d in (1, -1): T(march(F, [(.055 + d * x, -.40, z) for x, z in ((.046, 2.765), (.028, 2.735), (.004, 2.705))], Y, 0.), .005, k=.005, sub=True)      # the small turned-down front of the waistcoat
def collar(F): coat_collar(F, (.045, .03), -42 * DEG, 40 * DEG, (2.815, 2.865, 2.885), (2.735, 2.750, 2.770), .098, .015)
def cloak(F, J):
    """Thick cloth over both forearms: rolls in front, a long fall behind him down to a heap on his right."""
    T, E = tools(F); d = DEG
    mantle(F, [(1.98, .005, .15, .300, .09, .090), (1.8, .0, .16, .290, .09, .095), (1.55, -.015, .17, .295, .09, .120), (1.32, -.02, .18, .295, .09, .135), (1.115, -.025, .18, .305, .10, .150)], [(-pi, 1.10), (pi, 1.10)],
        [(((-100 * d, 1.92), (-140 * d, 1.72), (-178 * d, 1.63), (-215 * d, 1.70), (-250 * d, 1.88)), .026, .050),
         (((-118 * d, 1.80), (-128 * d, 1.45), (-122 * d, 1.10)), .035, .055), (((-150 * d, 1.62), (-156 * d, 1.35), (-150 * d, 1.10)), .030, -.050), (((172 * d, 1.60), (176 * d, 1.35), (170 * d, 1.10)), .036, .060), (((140 * d, 1.75), (146 * d, 1.42), (138 * d, 1.10)), .032, -.05), (((112 * d, 1.85), (108 * d, 1.5), (114 * d, 1.10)), .026, .05)], th=.95, k=.012, power=2.7)
    # over his left forearm from behind, narrowing downwards into the fall
    mantle(F, [(2.10, .330, .05, .036, .08, .08), (2.0, .335, .07, .048, .12, .13), (1.85, .330, .10, .052, .13, .13), (1.68, .305, .13, .052, .12, .11), (1.50, .280, .15, .045, .09, .09), (1.30, .268, .16, .035, .07, .08), (1.10, .270, .17, .040, .07, .09)], None, [(((20 * d, 2.04), (90 * d, 1.93), (160 * d, 1.86)), .020, .035), (((15 * d, 1.92), (80 * d, 1.78), (150 * d, 1.62)), .018, -.035)], th=.95, k=.03)
    roll(F, [(-.232, -.045, 2.00), (-.226, -.105, 1.87), (-.236, -.195, 1.745)], [(.036, .034), (.054, .046), (.062, .056)], ((.05, -.9, .95, -.5, .012, .03),)); roll(F, [(-.300, .0, 2.08), (-.335, -.055, 1.90), (-.355, -.120, 1.730)], [(.050, .070), (.066, .080), (.082, .085)], ((.05, .5, .9, .9, .020, .04), (.10, -.6, .95, -.3, .016, .035)), (-.25, -1, 0))
    roll(F, [(.262, -.04, 2.10), (.270, -.105, 1.88), (.282, -.180, 1.715)], [(.034, .050), (.050, .050), (.060, .054)], ((.05, .5, .95, .3, .012, .03),)); roll(F, [(.348, .0, 1.94), (.368, -.05, 1.80), (.352, -.10, 1.61)], [(.040, .060), (.064, .078), (.062, .070)], ((.05, -.3, .9, .5, .018, .04),), (.2, -1, 0))
    # the fall over his right forearm: one broad cloth with the part behind him; it doubles over at knee height and lies in a heap on the plinth
    mantle(F, [(2.12, -.300, .05, .040, .08, .10), (2.0, -.308, .07, .052, .12, .12), (1.85, -.305, .08, .056, .13, .12), (1.62, -.285, .10, .064, .140, .12), (1.47, -.295, .10, .078, .155, .12), (1.405, -.298, .10, .080, .165, .12), (1.35, -.272, .10, .068, .135, .12), (1.27, -.268, .10, .076, .140, .12), (1.19, -.275, .09, .084, .150, .12), (1.105, -.285, .085, .100, .175, .13)], None,
        [(((-65 * d, 2.02), (-50 * d, 1.75), (-62 * d, 1.46)), .022, .030), (((-110 * d, 2.02), (-100 * d, 1.75), (-108 * d, 1.55)), .022, -.030), (((-12 * d, 1.80), (-16 * d, 1.62), (-4 * d, 1.45)), .020, .022), (((-150 * d, 1.56), (-85 * d, 1.50), (-25 * d, 1.42), (45 * d, 1.345)), .026, -.028), (((-28 * d, 1.42), (-8 * d, 1.30), (12 * d, 1.22), (50 * d, 1.235)), .030, .024), (((-140 * d, 1.36), (-85 * d, 1.29), (-45 * d, 1.20), (-40 * d, 1.10)), .026, .026), (((-62 * d, 1.27), (-70 * d, 1.18), (-60 * d, 1.09)), .022, .024), (((-14 * d, 1.25), (-22 * d, 1.17), (-10 * d, 1.09)), .022, -.024), (((22 * d, 1.22), (26 * d, 1.09)), .022, .018)], th=.95, k=.02)
    for x in (-.305, .330): T([(x, -.01, 2.085), (x, .06, 2.105), (x * .95, .15, 2.08)], [.036, .042, .036], [.030, .032, .030], X, .03)      # soft bend over the forearms
def head(F, b, W):
    """Bent head of a blind man of about 60: nearly closed lids, thick wavy hair brushed to his right, tufts over the ears, full beard and moustache."""
    s = S * BIG; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); T = lambda p, w, k=.006, **kw: F.add(tube([H(*q) for q in p], np.asarray(w) * s, None, None, 5), k * s, **kw); E = lambda G, c, r, k=.012, **kw: G.add(ell(H(*c), A(*r) * s, R), k * s, **kw)
    quiet(F, b, W, .8); lids(F, b, W, -.0075)
    T([(0, -.012, .012), (0, -.024, -.010), (0, -.037, -.032), (0, -.038, -.041)], [.0056, .0062, .0080, .0084], .010); [E(F, (d * .0120, -.0250, -.0445), (.0070, .0100, .0068), .005) for d in (1, -1)]
    for d in (1, -1): T([(d * .006, -.0215, .0110), (d * .021, -.0245, .0170), (d * .040, -.0165, .0190), (d * .056, .002, .0100)], [.0056, .0062, .0056, .0030], .012); E(F, (d * .036, .012, -.034), (.024, .028, .016), .02)
    E(F, (0, .012, .030), (.052, .022, .022), .02)      # the brow overhangs the eyes
    for d in (1, -1): T([(d * .017, -.0165, -.0125), (d * .032, -.0155, -.0175), (d * .048, -.0050, -.0125)], [.0012, .0024, .0012], .004, sub=True); E(F, (d * .050, -.004, -.052), (.012, .010, .020), .02, sub=True); T([(d * .006, -.021, .012), (d * .0075, -.021, .026)], [.0020, .0012], .004, sub=True)      # bags under the eyes, hollow cheeks, frown
    rows = lambda v: v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9); Hs = lambda p: np.array([H(*q) for q in p]); back = lambda q: (q - H(0, 0, 0)) @ R / s; g = np.random.default_rng(8)
    def lock(P, w, N, gap=.0050):      # one pointed lock along P with a groove round it
        m = np.linspace(0, 1, len(P)); gap = gap * np.interp(m, [0, .7, 1], [1, 1, 0]); wd = w * s * np.interp(m, [0, .25, .6, .85, 1], [.55, 1, .95, .55, .16]); e = s; F.add(tube(P + N * .005 * e, wd + gap * e, wd * .80 + gap * .8 * e, N, 2), .002 * e, sub=True); F.add(tube(P - N * wd[:, None] * .25, wd, wd * .85, N, 2), .002 * e)
        c = np.cross(N, rows(np.gradient(P, axis=0))); F.add(tube(P[1:-1] + (N * wd[:, None] * .62 + c * wd[:, None] * .25)[1:-1], .0022 * e, None, None, 2), .003 * e, sub=True)      # one fine line on it
    def walk(G, p, flow, ln, w, hand, swing=.4, n=9):
        """Locks that follow flow() over the skin G, all bending the same way."""
        q = G.hug(p, 0.); P, N = [], []
        for t in np.linspace(0, 1, n):
            nr = G.grad(q); f = flow(q); f = rows(f - nr * (f * nr).sum(1)[:, None]); P.append(q); N.append(nr); a = (swing * hand * np.cos(4.4 * t + ph))[:, None]; q = q + (f * np.cos(a) + np.cross(nr, f) * np.sin(a)) * (ln * s / (n - 1))[:, None]; q = q - G.grad(q) * np.clip(G.at(q), -.03, .03)[:, None]
        for i in range(len(p)): lock(np.stack(P, 1)[i] + np.stack(N, 1)[i] * (.004 * s * np.sin(np.linspace(0, pi, n)))[:, None], w[i], np.stack(N, 1)[i])
    # beard: a full round mass, then locks from below upwards
    was = F.d.copy(); G = F.like(); G.d = F.d.copy()
    for c, r in (((0, .004, -.112), (.056, .042, .060)), ((.040, .026, -.080), (.032, .042, .052)), ((-.040, .026, -.080), (.032, .042, .052)), ((.060, .050, -.036), (.016, .024, .044)), ((-.060, .050, -.036), (.016, .024, .044)), ((0, .030, -.110), (.056, .050, .042))): E(G, c, r, .018)
    F.merge(G, .004)
    p = Hs([(x + g.uniform(-.003, .003), -.03 + 9 * x * x, z + g.uniform(-.005, .005)) for z, w, n in ((-.140, .036, 4), (-.118, .058, 6), (-.090, .070, 6), (-.062, .076, 4), (-.030, .074, 4)) for x in np.linspace(-w, w, n) if z < -.10 or abs(x) > (.030 if z < -.08 else .046)]); n = len(p); ph = g.uniform(-.4, .4, n)
    flow = lambda q: (lambda u: rows(np.stack([u[:, 0] * 5 * smooth(-.13, -.07, u[:, 2]) - u[:, 0] * 4 * smooth(-.10, -.14, u[:, 2]), .10 + 0 * u[:, 0], -1 + 0 * u[:, 0]], 1)) @ R.T)(back(q))
    walk(G, p, flow, g.uniform(.042, .058, n), g.uniform(.0110, .0145, n), np.sign(back(p)[:, 0]) + (np.abs(back(p)[:, 0]) < 1e-3))
    ax = R @ A(0, -1, 0); L = lambda q, w: (lambda P: lock(P, w, np.broadcast_to(ax, P.shape)))(spline(Hs(q), 3))
    for x in (-.013, .013, .0): L([(x * .5, -.033, -.082), (x, -.040, -.096), (x * 1.2, -.042, -.112), (x * .5, -.035, -.128)], .0095)      # tuft under the lip
    for d in (1, -1):      # moustache: locks that fan out from under the nose over the mouth
        T([(d * .004, -.0290, -.0560), (d * .020, -.0310, -.0640), (d * .040, -.0180, -.0780)], [.0090, .0120, .0080], .006)
        for i in (4, 3, 2, 1, 0): a = i / 4; L([(d * (.003 + .010 * a), -.0385 + .002 * a, -.0530 - .003 * a), (d * (.010 + .018 * a), -.0430 + .006 * a, -.0600 - .004 * a), (d * (.015 + .029 * a), -.0415 + .016 * a, -.0700 - .006 * a), (d * (.017 + .038 * a), -.0360 + .024 * a, -.0800 - .012 * a)], .0078)
    # hair: a thick cap, then wavy locks side by side: at the back from the crown down, over the skull from the parting (his left) to both sides, the front ones last
    E(F, (0, .089, .036), (.079, .100, .079), .010); E(F, (0, .138, -.022), (.060, .042, .044), .02); [E(F, (d * .074, .060, .004), (.018, .030, .034), .012) for d in (1, -1)]; C = A(0, .087, .036)
    up = lambda q, w: (lambda P: lock(P, w, rows(P - H(*C))))(spline(Hs(q), 3)); u = np.linspace(0, 1, 7)
    for lay, m, t0, t1 in ((0, 8, 60, 150), (1, 9, 14, 100)):
        for a in np.linspace(-84, 84, m) + g.uniform(-3, 3, m): th = (t0 + (t1 - t0) * u) * DEG; b_ = a * DEG + .13 * np.sin(5 * u + g.uniform(-.5, .5)) + .1 * lay; up(C + np.stack([np.sin(th) * np.sin(b_), np.sin(th) * np.cos(b_), np.cos(th)], 1) * A(.090, .111, .090) * (1 + .04 * np.sin(pi * u))[:, None], .0150)
    for d, end in ((1, 1.62), (-1, 1.78)):
        for i in range(8, -1, -1):
            y = .010 + .0155 * i + (.046 + .02 * (i < 2)) * u ** 1.3 + .009 * np.sin(5.5 * u + .5 + g.uniform(-.3, .3)); f = .40 + (d * (end + .035 * i + g.uniform(-.05, .05)) - .40) * u; k_ = np.sqrt(np.maximum(1 - ((y - .087) / .108) ** 2, .1)) * (1 + .06 * np.sin(pi * u)); up(np.stack([.091 * k_ * np.sin(f), y, .036 + .090 * k_ * np.cos(f)], 1), .0135)
    for i in (1, 0): up([(.034 - .006 * i, .004 + .016 * i, .078 + .008 * i), (.010 - .006 * i, -.006 + .018 * i, .096 + .007 * i), (-.026 - .004 * i, .000 + .020 * i, .094 + .006 * i), (-.054 - .004 * i, .012 + .018 * i, .070 + .006 * i), (-.074 - .004 * i, .024 + .014 * i, .052 + .004 * i), (-.090, .040 + .012 * i, .044)], .0135)      # falls over the forehead
    up([(.036, .000, .074), (.054, .004, .076), (.070, .018, .056), (.084, .030, .040)], .0125)
    for d in (1, -1):      # tufts that curl over the ears
        for y, z in ((.066, .012), (.050, .020), (.036, .026)): up([(d * .080, y, z + .024), (d * .092, y + .006, z), (d * .096, y + .010, z - .022), (d * .086, y + .002, z - .038)], .0120)
    m = np.abs(F.d - was) > .002; F.d = np.where(m, .8 * F.d + .2 * blur(F.d, 1), F.d).astype(f4)      # no slivers thinner than a cell
def knuckles(F, b, W, t):
    """Fingers as fingers() of the Eça group, a little thinner, with a shadow between them."""
    J = lambda n, e=0: W(b.to(n + t, b.bones[n + t][e]))
    for n, r in (('index', .0125), ('middle', .0130), ('ring', .0125), ('little', .0112), ('thumb', .0145)):
        q = np.array([J(n + '1'), J(n + '2'), J(n + '3'), J(n + '3', 1)]); F.add(tube(q, r * A(1.05, 1.04, .96, .84), None, None, 4), .002)
def castilho(h=.03, lo=(-.52, -.46, 1.06), hi=(.52, .46, 3.27)):
    F = Field(lo, hi, h); M, b, W = him(); J = lambda n: W(b.head_of(n)); G = F.like(); [G.solid(v, f, .003) for v, f in M]; head(G, b, W); [knuckles(G, b, W, t) for t in 'RL']; clothes(F, J, b, W); cloak(F, J); F.merge(G, .003); collar(F); F.d = np.maximum(F.d, f4(TOP - .008) - F.ax[2][None, None, :])
    return done(F)
def head_c(h=.011): return castilho(h, (-.30, -.44, 2.66), (.36, .32, 3.27))
def hand_cr(h=.010): return castilho(h, (-.42, -.28, 1.85), (-.08, .10, 2.22))
def hand_cl(h=.010): return castilho(h, (.18, -.24, 1.82), (.46, .12, 2.15))
