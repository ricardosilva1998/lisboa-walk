# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bronze at the foot of the Sá da Bandeira monument: the freed mother with her child on the front ledge and the two lions on the side ledges (photos 45, 48, 45_low). Frame: model.py.
mother(h), lion_l(h), lion_r(h) -> Field; mother_head(h), child_head(h): only the heads, for looks in fine cells.
The original mother is half bare; ours wears a loose blouse with half sleeves closed at the neck and the long skirt, the child a loose tunic. Faces are invented."""
import importlib.util, pathlib, sys
P = pathlib.Path(__file__).resolve().parents[1]; sys.path[1:1] = [str(P / 'king_jose'), str(P / 'pombal')]; sys.dont_write_bytecode = True
import east
from east import *
_s = importlib.util.spec_from_file_location('pombal_lion', P / 'pombal/lion.py'); LN = importlib.util.module_from_spec(_s); _s.loader.exec_module(LN)      # own copy: its head frame is set per lion

# ---- cloth helpers
def measure(F, band):
    """True distances again round the finished surface: cloth() leaves only .045, tubes nothing beyond their box."""
    v, q = F.mesh()
    if len(v): F.d[:] = 1; F.solid(v, np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), 1e-4, band)
def carve(F, lines, ax=0, only=None):
    """Folds cut into the front of what is there, laid out as seen from the front (ax 1: from the side, y for x, and only where only(x, y, z) says 1): (points in x, z; height; width; side): a long plane rises to the crest line, on its side (1 = right of the way down) it drops steeply into a groove."""
    x, z = F.ax[ax][:, None], F.ax[2][None]; up = dn = np.zeros((F.n[ax], F.n[2]), f4)
    for q, H, W, sd in lines:
        p = spline(np.asarray(q, float), 50); f = np.linspace(0, 1, len(p)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; d = np.full(up.shape, 9., f4); g, e = np.zeros_like(d), np.zeros_like(d)
        for (a, c), (tx, tz), f_ in zip(p, t, f): r = np.hypot(x - a, z - c); m = r < d; d[m] = r[m]; g[m] = np.broadcast_to((x - a) * -tz + (z - c) * tx, d.shape)[m]; e[m] = f_
        q = sd * np.sign(g) * d / (W * (.65 + .5 * e)); c = np.clip(1 + q, 0, 1); h = H * smooth(0, .22, e) * smooth(0, .15, 1.04 - e) * np.where(q < 0, .55 * c + .45 * c * c * (3 - 2 * c), np.exp(-(q / .28) ** 2) - .55 * np.exp(-((q - .55) / .24) ** 2)); up = np.maximum(up, h); dn = np.minimum(dn, h)
    measure(F, .15); h = (up + dn).astype(f4); h = h[None] if ax else h[:, None]; F.d -= h if only is None else h * only(F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None]).astype(f4)

# ---- the mother and her child
BOX = ((-.86, -2.52, .80), (1.04, -.96, 3.48))
def mother(h=.02, box=BOX, kid=True):
    F = Field(*box, h); T = lambda q, w, t=None, n=None, k=.03, **kw: F.add(tube(q, w, t, n, 8), k, **kw); S = 1.50
    S_ = unit(A(-.80, -.60, 0))      # where her breast looks
    leg = {-1: (A(-.06, -1.86, 1.08), A(-1, -.6, .4), A(-.5, -1, -.1)), 1: (A(.43, -2.15, 1.125), A(-1, -.6, .4), A(.55, -.62, -.42))}
    arms = {-1: (A(-.27, -1.10, 2.925), A(.2, .3, -.6), A(-.20, .02, 1), A(-.2, 1, 0), ((.0, .04, .04), (.05, .78, .55), (.16, .82, .55), (.27, .82, .55)), .8), 1: (A(-.12, -1.97, 2.03), A(.6, -.6, -.7), A(-.92, .12, -.34), A(.1, .65, -.75), (.18, .25, .2), .3)}
    b, W, J = lady(F, S, (.41, -1.46, 1.82), ((A(-.80, -.66, 0), (-.10, .02, 1)), (A(-.80, -.62, -.1), (-.34, .02, 1)), (S_, (-.38, -.02, 1)), (A(-.80, -.45, -.3), (-.42, -.10, 1)), (A(-.84, -.46, -.33), (-.30, -.14, .94))), arms, leg, {**SOFT, 'big': 1.12, 'jaww': 1.0, 'puff': .001}, 1.04, long={'upperL': 1.08, 'foreL': 1.08, 'upperR': 1.12, 'upper2R': 1.12, 'foreR': 1.12, 'fore2R': 1.12, 'thumb2R': .3, 'thumb3R': .3}); pointing(F, J); foot_(F, J)
    Q, sl = window(F, F.lo, F.lo + (F.n - 1) * F.h); skirt(Q, J); F.d[sl] = np.minimum(F.d[sl], Q.d); del Q      # apart: its smoothing would eat fingers and toes
    blouse_(F, J, S_); child(F) if kid else None
    for d in 'LR': sleeve(F, J, d, .92, .135, ((.05, .9, .75, -.9, .040, .13), (.40, 2.0, .98, .2, .036, .12)), True)
    quiet(F, b, W); headcloth(F, b, W, S)
    an, kn = J('footL'), J('shinL'); u = unit(kn - an); c = an + u * .055; e = unit(np.cross(u, X)); f = np.cross(u, e); q = np.linspace(0, 2 * np.pi, 25); F.add(tube(c + np.outer(np.cos(q), e) * .072 + np.outer(np.sin(q), f) * .072, .015), .004)      # iron ring at the ankle, three links of the broken chain
    for i, (c, a, d) in enumerate((((.402, -2.215, 1.110), (.2, -.2, 1), (1, .3, 0)), ((.382, -2.230, 1.045), (.35, -.1, 1), (.2, -1, 0)), ((.342, -2.230, .985), (1, -.2, .45), (.3, .4, 1)))): a = unit(a); d = unit(np.cross(a, np.cross(d, a))); F.add(tube(A(*c) + np.outer(np.cos(q), a) * .042 + np.outer(np.sin(q), d) * .026, .012), .012)
    F.d = np.maximum(F.d, np.minimum(f4(.87) - F.ax[2][None, None], F.ax[1][None, :, None] + f4(2.2)))      # closed below, inside the step
    F.d[:, -2:] = np.maximum(F.d[:, -2:], f4(F.h))      # and behind, against the stone
    return F

def pointing(F, J):
    """Her raised hand: index stretched up, the others half bent, the thumb out to photo left; all thicker than life so that the light mesh keeps them."""
    for n, o, w in (('index', -.012, (.021, .0205, .019, .0165)), ('middle', .004, (.018, .0175, .0170, .016)), ('ring', .009, (.0175, .0170, .0165, .0155)), ('little', .016, (.017, .0165, .016, .015))): a, b, c = (J(f'{n}{k}R') for k in (1, 2, 3)); F.add(tube(np.array([a, b, c, c + (c - b) * (1.15 if n == 'index' else .9)]) + X * np.outer((0, .3, .7, 1), o), w, None, None, 5), .005)
    a, h = J('thumb1R'), J('handR'); F.add(tube([h + (a - h) * .45 + A(.01, 0, 0), a + A(-.012, -.010, .0), a + A(-.050, -.014, .038), a + A(-.062, -.012, .088)], (.026, .025, .021, .017), None, None, 5), .014)

def foot_(F, J):
    """Her front foot, seen from close by: the toes of the body give way to five clear ones, heel and arch are stressed. Frame: t to the toes, m to the big toe's side, u up."""
    an = J('footL'); t = unit(A(.55, -.62, -.42)); u = J('shinL') - an; u = unit(u - t * (u @ t)); m = np.cross(t, u); Q = np.stack([t, m, u], 1); P = lambda a, b, c: an + Q @ A(a, b, c)
    G, sl = window(F, an - .42, an + .42); x, y, z = (G.ax[i].reshape([-1 if i == j else 1 for j in range(3)]) - f4(an[i]) for i in range(3)); c = lambda i: x * f4(Q[0, i]) + y * f4(Q[1, i]) + z * f4(Q[2, i]); near = (c(0) < .45) & (c(2) < .12) & (np.abs(c(1) + f4(.05)) < .14); F.d[sl] = np.where(near, np.maximum(F.d[sl], c(0) - f4(.185) - f4(.35) * np.minimum(c(1) + f4(.02), 0)), F.d[sl])      # cut off slanting, before the toes
    F.add(ell(P(-.038, -.002, -.052), (.050, .040, .044), Q), .02); F.add(ell(P(.150, -.004, -.082), (.050, .030, .028), Q), .02); F.add(ell(P(.075, .052, -.108), (.070, .040, .040), Q), .02, sub=True)      # heel, ball, arch
    G.d = np.full_like(F.d[sl], 1)
    for b, e, w in ((-.012, .300, .0250), (-.058, .304, .0150), (-.088, .284, .0148), (-.116, .257, .0144), (-.142, .226, .0144)): l = .28 * (b + .014); G.add(tube([P(*p) for p in ((e - .150, b * .72 - .004, -.078 + l), (e - .080, b * .93, -.068 + l), (e - .038, b, -.070 + l * .8), (e - w, b, -.080 + l * .5))], [w * 1.1, w * 1.1, w * .98, w * 1.05], None, None, 5), .004)
    h = np.maximum(f4(.020) - np.abs(F.d[sl] - G.d), 0); F.d[sl] = np.minimum(F.d[sl], G.d) - h * h / f4(.08)      # sharp between the toes, soft towards the foot

PH = lambda q: [((a - 700) * .0033, 1.6 + (612 - c) * .0033) for a, c in q]      # guide points as the eye reads them in the front view
def blouse_(F, J, f):
    """One loose mass from the neck to the belt, evened so that nothing of the body shows, with folds pulled from the shoulder to the belt."""
    Q, sl = window(F, F.lo, F.lo + (F.n - 1) * F.h); nk, ch, pv = J('neck'), J('chest'), J('pelvis'); u = unit(nk - ch); sL, sR = J('upperL'), J('upperR'); T = lambda q, w, t, k: Q.add(tube(q, w, t, f, 8), k)
    T([sR - u * .03, nk - u * .10, sL - u * .03], [.09, .12, .09], [.09, .11, .09], .08); T([nk + u * .015, nk - u * .10, nk - u * .22, ch, pv + (ch - pv) * .72, pv + (ch - pv) * .45], [.085, .19, .27, .28, .25, .24], [.085, .16, .225, .245, .225, .22], .05)
    Q.d = blur(np.minimum(Q.d, .25), max(1, round(.022 / F.h)))
    Q.d -= (creases(Q.ax[0][:, None] + 0 * Q.ax[2][None], Q.ax[2][None] + 0 * Q.ax[0][:, None], BLOUSE)[:, None] * smooth(ch[1] + .10, ch[1] - .06, Q.ax[1])[None, :, None] * smooth(2.10, 2.26, Q.ax[2])).astype(f4)
    h = np.maximum(f4(.02) - np.abs(F.d[sl] - Q.d), 0); F.d[sl] = np.minimum(F.d[sl], Q.d) - h * h / f4(.08)
    l = unit(np.cross(u, f)); ring = lambda c, a, n: (lambda q, v: (march(F, c + v * a, -v), v, q))(*(lambda q: (q, np.outer(np.cos(q), np.cross(l, u)) + np.outer(np.sin(q), l)))(np.linspace(0, 2 * np.pi, n)))
    g, v, q = ring(nk + u * .02, .24, 17); F.add(tube(g, .022, .015, v), .015)      # neck band
    u = unit(ch - pv); g, v, q = ring(pv + (ch - pv) * .60, .5, 25)      # the skirt's rolled waist: three twisted rolls
    for o in (0, 1.5, 3.1): F.add(tube(g + np.outer(.030 * np.sin(2.5 * q + o), u) + v * (.010 + .012 * np.cos(2.5 * q + o))[:, None], .030, .024, v), .012)

def gown(Q, p, w, t, n, folds, end=None, deep=0., wall=.028, k=.022):
    """Loose cloth round the line p, clear of the body: half width w, half thickness t along n; folds = (angle from n, turn per metre, height, width, where on the line it starts), each a long plane and a steep drop. end = (point, direction): cut off there and hollow for deep metres, so that the hem is a free thick edge."""
    lo, hi, fn = tube(p, w, t, n, 8, True); sl, X_ = Q.box(lo, hi, .06); d, (s, a, r) = fn(*X_); up = dn = np.zeros_like(d)
    for a0, tw, H, W, s0 in folds: q = (a - a0 - tw * s + np.pi) % (2 * np.pi) - np.pi; q = q * r / W; c = np.clip(1 - np.abs(q), 0, 1); h = H * smooth(s0, s0 + .10, s) * np.where(q < 0, c * c * (3 - 2 * c), np.exp(-(q / .28) ** 2) - .60 * np.exp(-((q - .55) / .26) ** 2)); up = np.maximum(up, h); dn = np.minimum(dn, h)
    d0 = d; d = d - (up + dn).astype(f4)      # the hollow keeps to the unfolded form, or steep folds would tear holes
    if end: e = sum((x - f4(c)) * f4(v) for x, c, v in zip(X_, *end)) + f4(.010) * np.sin(3 * a + 1); d = np.maximum(np.maximum(d - f4(.010) * smooth(-.045, -.025, e).astype(f4), e), -np.maximum(d0 + f4(wall + .012), -e - f4(deep)))
    b = Q.d[sl]; h = np.maximum(f4(k) - np.abs(b - d), 0); Q.d[sl] = np.minimum(b, d) - h * h / f4(4 * k)

BACK = [(2.95, -1.9, .044, .070, .02), (2.30, -1.4, .040, .065, .05), (-2.60, -1.6, .046, .075, .03), (-1.85, .3, .028, .065, .10), (1.75, .2, .026, .045, .04), (1.25, .5, .030, .040, .01), (.76, -.3, .034, .040, .01), (.28, .3, .032, .040, .02), (-.20, -.2, .035, .040, .01), (-.68, .3, .032, .040, .02), (-1.18, -.3, .030, .042, .01)]
LAP = [(-1.95, .2, .012, .080, .02), (-1.30, .3, .020, .065, .02), (-.55, -.2, .028, .060, .03), (.30, .5, .026, .075, .10), (1.05, -.4, .022, .070, .06), (1.75, .4, .022, .065, .10), (2.6, 0, .018, .07, .12)]
ARM = [(-2.5, 1., .013, .050, .02), (-1.2, -1., .015, .055, .04), (.1, .5, .012, .050, .06), (1.4, 1., .015, .055, .03)]
def child(F):
    s, k = .66, 1.62; M, b, W = person('male', s, (-.11, -1.76, 1.945), *[sq(*u) for u in ((A(-.35, .9, 0), (.0, .02, 1)), (A(-.35, .9, 0), (.0, .05, 1)), (A(-.35, .9, 0), (-.04, .05, 1)), (A(-.5, .8, 0), (-.05, .1, 1)), (A(-.75, .65, -.05), (-.10, .10, 1)))],
        {1: dict(wrist=(-.38, -1.85, 2.175), pole=A(0, -.3, -1), hand=unit(A(-.8, -.1, .35)), palm=A(.2, .3, 1), curl=(.9, 1.1, .7), thumb=(.7, .6), girdle=.3), -1: dict(wrist=(.08, -1.62, 2.185), pole=A(.3, 0, -1), hand=unit(A(.4, .6, .3)), palm=A(.3, .5, 0), curl=(.3, .3, .3), thumb=(.4, .4), girdle=.3)},
        {1: (A(-.59, -1.88, 1.79), A(0, .1, 1), A(-.8, -.25, .75)), -1: (A(-.39, -1.62, 1.81), A(.2, .3, 1), A(-1, .3, .3))}, {**YOUNG, 'cheek': .004}, (('upper', 1.35), ('fore', 1.35), ('thigh', 1.25), ('shin', 1.35), ('foot', 1.2), ('hand', 1.15)), k, lambda b: b.long.update({'neck': .45}))
    for v, f in M: F.solid(v, f, .006)
    J = lambda n: W(b.head_of(n)); nk, pv = J('neck'), J('pelvis'); u = unit(nk - pv); f = A(-.35, .9, 0); Q, sl = window(F, (-.72, -2.12, 1.70), (.26, -1.40, 2.42)); P = lambda q: np.array(q, float)
    # tunic: from the neck to the lap, over both knees with an open hem, two half sleeves with an open rim
    gown(Q, [nk - u * .02, nk - u * .08, nk - u * .18, pv + u * .06, pv - u * .04, pv - u * .16], [.105, .140, .160, .178, .200, .215], [.095, .125, .148, .165, .185, .200], f, BACK)
    k = (J('shinL') + J('shinR')) / 2; e = lambda t: k + ((J('footL') + J('footR')) / 2 - k) * t; w = unit(J('shinR') - J('shinL')); n = J('footL') + J('footR') - 2 * k; n = unit(n - w * (n @ w)); o = np.cross(w, n)
    gown(Q, [pv + A(.03, 0, -.04), pv + (k - pv) * .5 - Z * .035, k - Z * .028, e(.30) + o * .012, e(.75) + o * .012], [.17, .19, .215, .235, .25], [.100, .112, .116, .108, .110], [Z, Z, unit(Z + o), o, o], LAP, (e(.40), n), .09)
    for d in 'LR':
        a, b_, c = J('upper' + d), J('fore' + d), J('hand' + d); v, g = unit(c - b_), unit(b_ - a); m = b_ + v * .042; gown(Q, [a - g * .012, a + (b_ - a) * .55 + v * .006, b_ + v * .012 - g * .006, m, b_ + v * .12 + Z * .02], [.066, .080, .086, .088, .092], [.066, .078, .082, .086, .09], unit(a - c), ARM, (m, unit(v + g * .25)), .05, k=.008)
        Q.add(tube([b_ + v * .012, c], [.056, .064]), .006, sub=True)      # room round the forearm
    Q.add(tube([nk + u * .008, nk + u * .10], .083), .006, sub=True); q = np.linspace(0, 2 * np.pi, 25); l = unit(np.cross(u, f)); Q.add(tube(nk + u * .004 + np.outer(np.cos(q), l) * .110 + np.outer(np.sin(q), unit(np.cross(l, u))) * .104 + np.outer(np.sin(3 * q), u) * .006, .031), .006)      # the neck stands free in a thick neck band
    Q.add(tube(pv + u * .075 + np.outer(np.cos(q), l) * .186 + np.outer(np.sin(q), unit(np.cross(l, u))) * .172 + np.outer(np.sin(2 * q + 1), u) * .010, .027), .012)      # a cord round the waist: seen as cloth from behind too
    measure(Q, .05); Q.d = blur(np.clip(Q.d, -.05, .05), 1); h = np.maximum(f4(.006) - np.abs(F.d[sl] - Q.d), 0); F.d[sl] = np.minimum(F.d[sl], Q.d) - h * h / f4(.024)
    quiet(F, b, W); R = b.rot_of('head'); s_ = s * b.big; H = lambda q: W(b.to('head', np.asarray(q, float) + b.eye)); g = np.random.default_rng(12); F.add(ell(H((0, .094, .044)), A(.080, .100, .092) * s_, R), .01)      # round head of short tight curls
    o = np.array([(np.sin(t) * np.sin(a), -np.sin(t) * np.cos(a), np.cos(t)) for t, n in ((.0, 1), (.42, 6), (.80, 9), (1.18, 12), (1.56, 12), (1.92, 11), (2.25, 8)) for a in np.arange(n) / n * 2 * np.pi + g.uniform(0, 6) if not (np.sin(t) * np.cos(a) > .25 and t > .95 + .25 * np.sin(5 * a))]); curls(F, [H(A(0, .094, .044) + q * A(.082, .102, .094)) for q in o], .024 * s_, 13, 1.5, .42, .006, out=[R @ q for q in o])
    h_ = J('handL') + A(-.05, -.01, .02); st = spline(np.array([h_ + A(-.02, 0, -.08), h_, h_ + A(.03, -.02, .12), h_ + A(.11, -.04, .23)]), 6); F.add(tube(st, .012, None, None, 1), .006)      # palm branch, held up in its left hand
    for c in st[7::2]:
        for d in (1, -1): t = unit(st[-1] - st[8]); w = unit(t * .8 + d * unit(np.cross(t, A(.2, -1, .1)))); F.add(tube([c, c + w * .055 + A(0, -.01, .004), c + w * .115], [.010, .020, .008], [.010, .012, .008], A(.2, -1, .3), 4), .005)

def headcloth(F, b, W, s):
    scarf(F, b, W, s, 0, 1.6); s *= b.big; R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye))
    g = H((0, .195, -.075)); C = H((0, .10, .03)); r = .17 * s
    # folds that fan out from the knot at the nape over the crown to the turned edge: a map round the knot, angle from it as radius
    Q, sl = window(F, C - r, C + r); Q.d = F.d[sl].copy(); measure(Q, .09); v = np.stack(np.broadcast_arrays(*[Q.ax[i].reshape([-1 if i == j else 1 for j in range(3)]) - C[i] for i in range(3)]), -1) @ R; k = unit(A(0, .095, -.105)); u = np.cross(X, k); u = u * np.sign(u[2])
    t = np.arccos(np.clip(v @ k / (np.linalg.norm(v, axis=-1) + 1e-6), -1, 1)); f = np.arctan2(v[..., 0], v @ u); e = (v / s + A(0, .10, .03) - A(0, -.012, .076)) @ unit(A(0, .156, .110)); L = [([(.40 * q * np.sin(a + b * q), .40 * q * np.cos(a + b * q)) for q in (.35, 1.0, 1.7, 2.35)], H_) for a, b, H_ in ((-1.50, .12, .014), (-1.30, .16, -.060), (-1.16, .18, .030), (-.70, .02, .004), (-.52, .14, -.055), (-.40, .16, .012), (.05, .12, -.030), (.13, .13, .006), (.45, -.10, .014), (.54, -.12, -.070), (.66, -.10, .034), (.92, -.02, -.055), (1.02, .0, .030), (1.26, -.16, -.070), (1.38, -.14, .036), (1.62, -.10, -.050))]
    m = (Q.d < .08) & (Q.d > -.08) & (e > .012); q = np.zeros_like(Q.d); q[m] = creases((.40 * t * np.sin(f))[m], (.40 * t * np.cos(f))[m], L, .030) * smooth(.012, .032, e[m]); Q.d -= q; measure(Q, .05); Q.d = blur(np.clip(Q.d, -.05, .05), 1); F.d[sl] = np.where(m, Q.d, F.d[sl])
    # knot, a short and a long end
    bk = unit(A(.70, .70, 0)); l = unit(A(.70, -.70, 0)); o = g + bk * .035; F.add(ell(o, A(.050, .042, .040)), .02); F.add(tube([o - l * .045 + Z * .03, o + bk * .038, o + l * .045 - Z * .03], .024, .014, bk, 5), .006)
    for q, w in (([o, o + l * .05 + bk * .03 - Z * .05, o + l * .09 + bk * .05 - Z * .17], [.026, .055, .070]), ([o, o - l * .02 + bk * .05 - Z * .08, o + bk * .10 - Z * .24, o + l * .02 + bk * .13 - Z * .42], [.026, .055, .080, .095])):
        F.add(tube(q, w, .013, bk, 8), .008); q = np.array(q)
        for a in (-.45, .15, .6): F.add(tube((q + l * a * np.array(w)[:, None] + bk * .017)[:], [.004, .012, .014, .012][:len(q)], None, None, 8), .012, sub=True)

def creases(a, z, lines, crisp=.018):
    """Height of cloth over the plane (a, z) from its crease lines (points; height, minus = valley): sharp on the lines, nearly flat between them."""
    up = dn = cut = 0.
    for q, H in lines:
        p = spline(np.asarray(q, float), 40); d = np.full(a.shape, 9.); e = np.zeros(a.shape)
        for (x, y), f in zip(p, np.linspace(0, 1, len(p))): r = np.hypot(a - x, z - y); m = r < d; d[m] = r[m]; e[m] = f
        w = np.exp(-(d / .13) ** 2) / (d + .006); t = H * smooth(-.12, .30, e) * (1 - .35 * smooth(.8, 1, e)); up = up + w * t; dn = dn + w; cut = cut + t * .45 * np.exp(-d / crisp)
    return up / (dn + 3.) + cut

BLOUSE = [(PH(q), H * .8) for q, H in ((((790, 318), (800, 370), (838, 432)), .030), (((805, 318), (818, 370), (848, 432)), -.050), (((822, 325), (838, 375), (858, 432)), .030), (((775, 340), (782, 390), (822, 440)), -.045), (((765, 350), (768, 400), (805, 446)), .025), (((755, 372), (752, 412), (785, 450)), -.035), (((838, 335), (852, 380), (866, 428)), -.040))]
FRONT = [(PH(q), H * 1.7) for q, H in ((((835, 455), (760, 498), (680, 542), (605, 572), (574, 610), (570, 680), (592, 780)), .030), (((845, 470), (775, 522), (708, 566), (660, 592)), -.060), (((590, 596), (598, 680), (618, 800)), .025), (((652, 604), (622, 645), (612, 710), (636, 790)), -.070),
    (((850, 474), (790, 545), (720, 592), (664, 622), (644, 680), (656, 760)), .045), (((868, 480), (838, 560), (782, 628), (735, 660), (704, 715)), .050), (((878, 492), (856, 580), (812, 650), (780, 690)), -.075), (((890, 485), (884, 580), (856, 660), (838, 730), (846, 800)), .055), (((902, 492), (900, 590), (878, 670), (866, 790)), -.075), (((918, 510), (924, 600), (902, 690), (890, 790)), .040),
    (((700, 606), (690, 650), (694, 730)), -.022), (((716, 604), (708, 650), (716, 700)), .014), (((800, 474), (778, 498), (742, 512)), -.030), (((826, 548), (790, 590), (762, 602)), -.028), (((838, 540), (806, 594), (775, 616)), .016))]
LEFT = [(((-1.60, 1.80), (-1.70, 1.5), (-1.76, .8)), .030), (((-1.70, 1.80), (-1.84, 1.5), (-1.90, .8)), -.060), (((-1.77, 1.82), (-1.92, 1.45), (-1.98, .8)), .045), (((-1.90, 1.55), (-2.03, 1.30), (-2.06, .8)), -.045), (((-2.00, 1.80), (-2.11, 1.45), (-2.13, .8)), .020)]
RIGHT = [(((-1.42, 2.08), (-1.44, 1.80), (-1.50, 1.4), (-1.52, .9)), .040), (((-1.50, 2.08), (-1.54, 1.75), (-1.60, 1.35), (-1.62, .9)), -.065), (((-1.57, 2.08), (-1.64, 1.72), (-1.69, 1.3), (-1.68, .9)), .050), (((-1.64, 2.05), (-1.76, 1.70), (-1.80, 1.3), (-1.78, .9)), -.070), (((-1.72, 2.02), (-1.86, 1.62), (-1.88, 1.2), (-1.84, .9)), .045)]
LEDGE = [(((-1.50, 2.1), (-1.48, 1.85), (-1.42, 1.62)), -.05), (((-1.46, 2.1), (-1.39, 1.86), (-1.31, 1.62)), .045), (((-1.41, 2.1), (-1.31, 1.88), (-1.20, 1.64)), -.06), (((-1.36, 2.05), (-1.23, 1.86), (-1.08, 1.66)), .04)]
def skirt(F, J):
    """Filling, cloth on the ledge, then one thin sheet creased from hip and knees that hangs free at the hem, last the underskirt."""
    F.add(tube([(.62, -1.36, 1.98), (.70, -1.42, 1.76), (.78, -1.46, 1.63)], [.16, .22, .26], [.13, .15, .12], X, 6), .10); F.add(tube([(.40, -1.22, 1.75), (.78, -1.34, 1.66)], [.16, .13], [.14, .09], Z), .08)      # cloth spread on the ledge beside and behind her
    y, z = np.broadcast_arrays(F.ax[1][:, None], F.ax[2][None]); F.d -= (creases(y, z, LEDGE)[None] * smooth(.38, .54, F.ax[0])[:, None, None]).astype(f4)
    for hp, kn, an, t in ((J('thighR'), J('shinR'), J('footR'), .4), (J('thighL'), J('shinL'), J('footL'), .02)): F.add(tube([hp, (hp + kn) / 2, kn, kn + (an - kn) * t], [.17, .15, .11, .08], None, None, 8), .06)
    R = [[(.20, -1.30, 2.13), (.15, -1.45, 2.10), (.17, -1.57, 2.10), (.27, -1.66, 2.11), (.40, -1.68, 2.13), (.54, -1.60, 2.15), (.60, -1.40, 2.16)],
         [(.0, -1.40, 1.96), (-.05, -1.62, 1.97), (.02, -1.80, 1.96), (.16, -1.92, 1.95), (.36, -1.96, 1.93), (.60, -1.86, 1.93), (.72, -1.52, 1.95)],
         [(-.38, -1.62, 1.78), (-.42, -1.86, 1.79), (-.28, -2.04, 1.80), (-.04, -2.16, 1.79), (.26, -2.13, 1.72), (.60, -2.0, 1.70), (.78, -1.70, 1.70)],
         [(-.44, -1.80, 1.50), (-.44, -1.98, 1.50), (-.29, -2.14, 1.50), (-.04, -2.24, 1.52), (.24, -2.19, 1.46), (.56, -2.06, 1.42), (.73, -1.80, 1.42)],
         [(-.44, -1.80, 1.24), (-.40, -2.02, 1.22), (-.25, -2.16, 1.25), (-.02, -2.24, 1.42), (.25, -2.15, 1.51), (.61, -1.98, 1.26), (.69, -1.76, 1.20)],
         [(-.40, -1.79, 1.05), (-.34, -2.05, .96), (-.13, -2.12, 1.12), (.03, -2.21, 1.33), (.27, -2.13, 1.46), (.60, -1.93, 1.14), (.68, -1.74, 1.05)]]
    R = [[(.17 + (x - .17) * .87, y, z) for x, y, z in q] for q in R]
    g = np.asarray(R, float); g = np.stack([spline(g[:, j], 26) for j in range(g.shape[1])], 1); g = np.stack([spline(q, 24) for q in g]); g[..., 2] += (.018 * np.sin(g[..., 0] * 31) + .012 * np.sin(g[..., 0] * 67 + 1)) * smooth(.85, 1, np.linspace(0, 1, len(g)))[:, None]      # uneven hem
    nr = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)); nr /= np.linalg.norm(nr, axis=2, keepdims=True) + 1e-9; x, y, z = np.moveaxis(g, 2, 0); f = smooth(.25, .65, -nr[..., 1]); h = creases(x, z, FRONT) * f + np.where(x < .1, creases(y, z, LEFT), creases(y, z, RIGHT)) * 1.5 * (1 - f)
    cloth(F, g + nr * h[..., None], .013, lines=[], n=1, hem=0., k=.012)
    F.add(tube([(-.18, -1.86, 1.70), (-.19, -1.87, 1.45), (-.17, -1.87, 1.30)], [.15, .12, .08], [.12, .09, .05], A(0, 1, 0), 6), .02); F.add(tube([(.42, -1.66, 1.75), (.46, -1.70, 1.45), (.46, -1.68, 1.30)], [.18, .16, .11], [.17, .11, .08], A(0, 1, 0), 6), .02); calm(F, .006); F.add(tube([J('shinL'), J('shinL') * .55 + J('footL') * .45, J('footL')], [.075, .066, .042]), .02)
    F.add(tube([(.14, -1.80, 1.50), (.14, -1.82, 1.15), (.14, -1.84, .91)], [.27, .27, .28], [.10, .10, .12], A(0, 1, 0), 6), .02)      # the underskirt in the shadow, down to the step
    carve(F, [([(.17, 1.42), ((x + .17) / 2 + b, 1.18), (x, .90)], H, W, d) for x, b, H, W, d in ((-.14, .03, .050, .10, 1), (-.02, -.02, .035, .06, 1), (.05, .02, .060, .09, 1), (.24, -.03, .040, .05, -1), (.36, .02, .055, .09, 1))], 0, lambda x, y, z: smooth(-2.07, -2.0, y) * smooth(1.45, 1.38, z))

def mother_head(h=.012): return mother(h, ((-.32, -1.95, 2.42), (.52, -1.0, 3.12)), False)
def child_head(h=.010):
    F = Field((-.45, -2.05, 2.1), (.25, -1.4, 2.85), h); child(F); return F

# ---- lions, sculpted 1 / .40 of their size with the head and the tools of the Pombal lion, front edge of the ledge at y 0, ledge top at z 0, +x of X_ = the outer side
SZ = .40
def paw_(F, c, f, u, s=1., k=.02):
    """Broad paw of four toes with knuckle, pad and claw; f = the way the toes look, u = its back."""
    f = unit(f); l = unit(np.cross(f, u)); u = np.cross(l, f); Q = np.stack([l, f, u], 1); P = lambda a, b, z: np.asarray(c) + Q @ (A(a, b, z) * s); e = lambda a, b, z, r, k=k, **kw: F.add(ell(P(a, b, z), np.array(r) * s, Q), k, **kw)
    e(0, -.04, .15, (.25, .28, .17), .06)
    for a, b in ((-.205, .10), (-.070, .18), (.070, .18), (.205, .10)): e(a, b, .160, (.082, .130, .125)); e(a * 1.05, b + .075, .095, (.080, .090, .095)); F.add(tube([P(a * 1.07, b + .130, .12), P(a * 1.09, b + .180, .09), P(a * 1.09, b + .200, .03)], np.array([.024, .022, .006]) * s), .008)
    for a in (-.138, 0, .138): F.add(tube([P(a, .02, .32), P(a, .20 - abs(a) * .5, .28), P(a * 1.05, .31 - abs(a) * .6, .13)], np.array([.010, .018, .022]) * s, np.array([.03, .05, .06]) * s, Q @ A(0, .8, .5), 3), .012, sub=True)

def locks_(F, G, p, flow, ln, w, r, up=.10, swing=.34, gap=.034, dip=.07):
    """Long pointed locks: each walks over the surface G along flow(points) in a slow S; it first clears a dark gap round and above itself, so that no crumbs of earlier locks stay, then lies there as a flat ridge with two sharp grooves."""
    n, st = len(p), 12; m = np.linspace(0, 1, st); hand = r.choice((-1, 1), n); ph = r.uniform(-.4, .4, n); ln = ln * r.uniform(.75, 1.25, n); q = G.hug(p, 0.); P, N = [], []
    for s in m:
        g = G.grad(q); t = flow(q); t = LN.rows(t - g * (t * g).sum(1)[:, None]); P.append(q); N.append(g); a = (swing * hand * np.cos(s * 4.4 + ph))[:, None]; q = q + (t * np.cos(a) + np.cross(g, t) * np.sin(a)) * (ln / (st - 1))[:, None]; q = q - G.grad(q) * np.clip(G.at(q), -.05, .05)[:, None]
    P, N = np.stack(P, 1), np.stack(N, 1); wd_ = np.interp(m, [0, .2, .45, .75, 1], [.55, .9, 1, .70, .06]); hi = np.interp(m, [0, .25, .6, 1], [0, 1, .9, .25])
    for i in range(n):
        wd = w * r.uniform(.75, 1.25) * wd_; u = up * r.uniform(.6, 1.4); b = P[i] + N[i] * (u * hi)[:, None]; c = LN.rows(np.cross(N[i], np.gradient(P[i], axis=0)))
        F.add(tube((P[i] + N[i] * .14)[1:], wd[1:] + gap, .14 + dip * hi[1:], N[i][1:], 5), .006, sub=True); F.add(tube(b - N[i] * .05, wd, wd * .42 + .05, N[i], 4), .006); F.add(tube(b + N[i] * (wd * .25)[:, None] + c * (wd * .12 * hand[i])[:, None], wd * .42, wd * .40, N[i], 2), .010)
        for j, o in ((-.50, .30), (.58, .30)): F.add(tube((b + c * (wd * j)[:, None] + N[i] * (wd * o + .022)[:, None])[1:-1], wd[1:-1] * .10 + .006, .035, N[i][1:-1], 5), .010, sub=True)

def lion_(h, d, awake):
    F = Field((-1.12, -.62, -.62), (1.12, 6.12, 2.32), h / SZ); LN.CX = 0.; b_ = .775
    LN.E0, LN.R = (A(d * .06, .50, 1.36), frame((d * .34, -.94, .02), (0, 0, 1))) if awake else (A(d * .26, .60, 1.06), frame((d * .80, -.60, -.16), (d * .10, .06, 1)))
    r = np.random.default_rng(5 if awake else 6); L, E0, R = LN.L, LN.E0, LN.R; T, E = LN.tools(F); X_ = lambda x, y, z: (d * x, y, z)
    BX = lambda x, y, z: A(d * x * .86, y, z) * b_; TB = lambda p, w, t=None, n=None, k=.03, **kw: T(np.asarray(p, float) * b_, np.asarray(w) * b_, None if t is None else np.asarray(t) * b_, n, k * b_, **kw); EB = lambda c, rr, k=.03, **kw: E(np.asarray(c) * b_, np.asarray(rr) * b_, k * b_, **kw)
    # lying body: trunk, shoulders, haunches, hind feet, tail
    TB([(0, 1.7, .95), (0, 3.0, .92), (0, 4.4, .86), (0, 5.8, .92), (0, 7.0, .70)], [.72, .84, .76, .84, .52], [.92, .88, .76, .86, .60], (0, 0, 1), .1); TB([(0, 2.6, 1.72), (0, 4.4, 1.56), (0, 6.2, 1.66)], .10, k=.16)
    for q in (1, -1):
        EB(BX(q * .78, 2.35, .85) / b_, (.34, .62, .78), .12); EB(BX(q * .80, 6.0, .76) / b_, (.44, 1.0, .82), .10); TB([BX(q * 1.02, 5.2, .75) / b_, BX(q * 1.12, 4.75, .42) / b_, BX(q * 1.10, 5.2, .24) / b_], [.26, .24, .20], k=.08); TB([BX(q * 1.02, 6.6, .28) / b_, BX(q * 1.06, 5.6, .20) / b_, BX(q * 1.08, 4.75, .16) / b_], [.24, .20, .20], [.24, .20, .16], (0, 0, 1), .06); paw_(F, BX(q * 1.06, 4.40, 0), (0, -1, 0), (0, 0, 1), .72)
    over, flat = (.62, -.52) if awake else (.16, -.62)
    T([X_(over, 1.7, .26), X_(over, .9, .22), X_(over, .10, .17), X_(over, -.10, .06)], [.24, .22, .22, .23], [.24, .20, .17, .15], (0, 0, 1), .06); paw_(F, X_(over, -.05, .02), (0, -.20, -1), (0, -1, .15), 1.02)      # wrist on the edge, the paw hangs down in front of the stone
    T([X_(flat, 1.7, .26), X_(flat, .5, .20)], [.24, .22], [.24, .16], (0, 0, 1), .06); paw_(F, X_(flat, .30, 0), (d * -.05, -1, 0), (0, 0, 1), 1.02)
    calm(F, .012); hug = lambda q: F.hug(np.array(q) * b_, 0.)
    for q in (1, -1):
        for y in (3.45, 3.75, 4.05, 4.35): TB(hug([BX(q * 1.0, y, 1.35) / b_, BX(q * 1.05, y - .05, 1.0) / b_, BX(q * 1.05, y - .12, .6) / b_]) / b_, [.015, .035, .012], k=.12, sub=True)      # ribs
        TB(hug([BX(q * .75, 5.15, 1.55) / b_, BX(q * 1.1, 4.85, 1.05) / b_, BX(q * 1.2, 4.55, .55) / b_]) / b_, [.03, .07, .04], k=.08, sub=True)      # in front of the haunch
    T([X_(.1, 5.6, .4), X_(.5, 5.85, .14), X_(.84, 5.3, .10), X_(.88, 4.5, .10)], [.11, .09, .08, .13], k=.05)      # tail round the outer flank
    # mass of the mane behind the head down to chest and shoulders, then the face, then the locks
    E(L(0, -.78, .02), (.62, .56, .66), .10, R); E((0, 1.45, .84), (.74, .72, .74), .10); T([(0, 1.6, .86), (0, 2.2, .80)], [.72, .64], [.70, .62], (0, 0, 1), .12); E(X_(*((0, 1.0, .45) if awake else (-.25, 1.1, .45))), (.66, .42, .50) if awake else (.50, .40, .50), .10); LN.face(F)
    if not awake:      # mouth closed on the paw, eyes shut
        I = lambda c, rr, k=.03: E(L(*c), rr, k, R); C = lambda p, w, k=.02: T([L(*q) for q in p], w, k=k, sub=True); I((0, .16, -.74), (.265, .34, .16), .05); I((0, .27, -.92), (.25, .26, .15), .04); [I((q * .15, .40, -.50), (.185, .20, .17), .05) for q in (1, -1)]; C([(-.27, .10, -.74), (-.20, .38, -.70), (0, .50, -.665), (.20, .38, -.70), (.27, .10, -.74)], [.012, .02, .02, .02, .012])
        for q in (1, -1): I((q * .235, .085, -.060), (.115, .100, .085)); C([(q * .12, .215, -.095), (q * .21, .205, -.130), (q * .33, .09, -.095)], [.012, .026, .012], .012)
    calm(F, .004); G = F.like(); G.d = F.d.copy(); side, back = R[:, 0], R[:, 1]; to = lambda p, c: G.hug(p, 0., np.broadcast_to(c, p.shape), 110); comb = LN.comb; low = lambda a: a[np.argsort(-np.abs(a))]      # the upper locks lie on the lower ones
    neck = lambda p: A(0, .6, -.9) + X * np.sign(p[:, :1]) * .25
    def fall(p): q = LN.local(p); return back * .55 - Z * .95 + side * (np.tanh(q[:, :1] * 5) * .45) * smooth(-.6, .1, q[:, 2:])      # back from the face, parted in the middle, then down
    for y, n in ((2.20, 11), (1.80, 12), (1.42, 12)): a = low(np.linspace(-1.6, 1.6, n) + r.uniform(-.07, .07, n)); locks_(F, G, to(np.stack([1.4 * np.sin(a), y + r.uniform(-.09, .09, n), .7 + 1.6 * np.cos(a)], 1), A(0, y, .7)), neck, 1.15, .135, r)
    if not awake:      # the outer side of the neck, bare beside the turned head
        for y in (1.15, .92): a = d * np.linspace(1.75, .75, 6); locks_(F, G, to(np.stack([1.4 * np.sin(a), 0 * a + y, .7 + 1.4 * np.cos(a)], 1), A(0, y + .3, .7)), neck, .95, .115, r)
    for f, n, ln, w, m in ((-1.10, 10, 1.3, .14, 2.2), (-.78, 13, 1.35, .135, 2.4), (-.48, 15, 1.25, .125, 2.5), (-.24, 17, 1.0, .105, 2.5)): a = low(np.linspace(-m, m, n) + r.uniform(-.07, .07, n)); locks_(F, G, to(np.array([L(1.5 * np.sin(q), f + r.uniform(-.05, .05), -.15 + 1.5 * np.cos(q)) for q in a]), L(0, f, -.15)), fall, ln, w, r)
    for q in (1, -1): a = np.linspace(-.80, -.20, 5); locks_(F, G, to(np.stack([L(q * .9, -.08 + r.uniform(-.03, .03), z) for z in a]), L(0, -.12, -.3)), fall, .75, .075, r, .05, .25, .02, .03)      # short ones on the edge of the cheek
    for f, x, n in ((-.15, .30, 6), (.08, .22, 5)): locks_(F, G, to(np.array([L(q, f, -1.5) for q in np.linspace(-x, x, n)]), L(0, f, -.9)), lambda p: back * .6 - Z, .50, .075, r, .05, .25, .018, .03)      # beard
    for f, x, n in ((-.22, .36, 7), (-.06, .30, 7)): locks_(F, G, to(np.array([L(q, f - .5 * q * q, 1.) for q in np.linspace(-x, x, n)]), L(0, f - .25, 0)), lambda p: back + R[:, 2] * .3 + side * LN.local(p)[:, :1] * 1.4, .55, .060, r, .05, .22, .014, .02)      # short ones over the brow
    [LN.ear(F, q) for q in (1, -1)]
    F.d = np.maximum(F.d, np.minimum(-.07 - F.ax[2][None, None], F.ax[1][None, :, None] - f4(.03)))      # nothing inside the ledge
    F.lo = A(d * 1.31, -1.35, 1.60) + F.lo * SZ; F.h = h; F.d *= f4(SZ); F.ax = [(F.lo[i] + h * np.arange(F.n[i])).astype(f4) for i in range(3)]; x = np.abs(F.ax[0])[:, None, None]; F.d = np.maximum(F.d, np.maximum(f4(.92) - x, x - f4(1.70))); measure(F, .10); return F      # inner side flat against the socle
def lion_l(h=.02): return lion_(h, -1, False)
def lion_r(h=.02): return lion_(h, 1, True)
# places to judge in fine cells
def look_kid(h=.010):
    F = Field((-.75, -2.15, 1.65), (.28, -1.38, 2.72), h); child(F); return F
def look_child(h=.010): return mother(h, ((-.72, -2.25, 1.60), (.40, -1.30, 2.78)))
def look_hand(h=.008): return mother(h, ((-.62, -1.40, 2.85), (-.05, -.98, 3.46)), False)
def look_foot(h=.008): return mother(h, ((.22, -2.50, .82), (.72, -1.90, 1.40)), False)
