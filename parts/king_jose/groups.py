# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The marble groups: Fame with the elephant (east), Triumph with the rearing horse (west), each with a fallen man, trophies and rock."""
import numpy as np
import figures
from horse import *
from people import person, sdf
from cloth import *
X = A(1, 0, 0)
FAME = dict(nose=1., big=1.03, bridge=.15, long=.003, jaww=1.05, cheek=.004, socket=.002, brow=.001, chin=.002)
MAN = dict(nose=.9, big=1.06, bridge=.05, jaww=1.06, bone=.002, socket=.003, brow=.004, fold=.001, chin=.003, cord=.003)

def posed(sex, scale, hip, dirs, arms, legs, face, fat=(), edit=None):
    """arms, legs: {side: joints from shoulder or hip on, as in the mass model}."""
    ar, lg = {}, {}
    for d, (j, palm, curl) in arms.items(): s, e, w, h = (A(*p) for p in j); ar[d] = dict(wrist=w, pole=unit(e - (s + w) / 2), hand=unit(h - w), palm=palm, curl=curl, thumb=(.5, .5), girdle=.3)
    for d, j in legs.items(): h, k, a, t = (A(*p) for p in j); lg[d] = (a, unit(k - (h + a) / 2), unit(t - a))
    return person(sex, scale, hip, *dirs, ar, lg, face, fat, 1.0, edit)
def put(F, M, k=.005):
    for v, f in M: F.solid(v, f, k)
def hair(F, b, W, seed, n=60, r=.030, wild=1., cap=(.079, .098, .092)):
    """A curly head: one mass, then locks that swirl over it."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))); R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); c = A(0, .088, .048); F.add(ell(H(c), np.array(cap) * s * b.big, R), .02); g = np.random.default_rng(seed)
    for i in range(n):
        z = 1 - 1.62 * (i + .5) / n; a = i * 2.39996; o = A(np.sqrt(1 - z * z) * np.sin(a), np.sqrt(1 - z * z) * np.cos(a), z)
        if o[1] < -.55 and o[2] < .42: continue
        if o[2] < -.35 and o[1] < .1: continue
        t = unit(np.cross(o, g.normal(size=3)) + A(0, .5, -.5)); q = np.cross(o, t); u = np.linspace(0, 1, 8); L = r * g.uniform(1.6, 2.6); p = c + o * np.array(cap) * (.97 + .03 * wild * np.sin(u * 3 + i))[:, None] + t * L * (u - .4)[:, None] * 1.6 + q * L * .55 * np.sin(u * 5.2 + i)[:, None] + o * (.006 * wild * np.sin(u * np.pi))[:, None]
        F.add(tube([H(x) for x in p], r * .52 * s * np.interp(u, [0, .2, .7, 1], [.5, 1, .8, .2]), r * .36 * s * np.interp(u, [0, .2, .7, 1], [.5, 1, .8, .2]), R @ o, 2), .010)
    return H, R, s
def waves(F, b, W, seed, loose=.012):
    """Wavy hair: long locks from the crown over one closed cap, in two layers, so that no holes open between them. loose = how far the ends lift."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))); R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); c = A(0, .088, .048); cap = A(.081, .100, .094); F.add(ell(H(c), cap * s * b.big, R), .02); g = np.random.default_rng(seed)
    for lay, m, t0, t1 in ((0, 34, .45, 1.), (1, 24, .06, .72)):
        for i in range(m):
            a = (i + .5 * lay + g.uniform(-.2, .2)) / m * 2 * np.pi; f = np.cos(a); end = np.interp(f, [-1, -.2, .35, .75, 1], [2.45, 2.25, 1.75, 1.15, 1.05]) * g.uniform(.9, 1.08); u = np.linspace(0, 1, 13); th = end * (t0 + (t1 - t0) * u); ph = g.uniform(0, 6.3); q = a + (.16 * np.sin(6.5 * u + ph) + g.normal(0, .12) * u) / np.maximum(np.sin(th), .35)
            o = np.stack([np.sin(th) * np.sin(q), -np.sin(th) * np.cos(q) + .25 * np.cos(th), np.cos(th)], 1); o /= np.linalg.norm(o, axis=1)[:, None]; w = np.interp(u, [0, .2, .75, 1], [.4, 1, .9, .3])
            F.add(tube([H(x) for x in c + o * cap * (1 + .03 * lay) + o * (loose * u ** 3 + .003 * np.sin(6.5 * u + ph + 1.5))[:, None]], .0135 * s * w, .0085 * s * w, (R @ o.T).T, 2), .004)
    return H, R, s
def kilt(F, b, W):
    """Tunic and leather strips from the waist to the middle of both thighs."""
    J = lambda n: W(b.head_of(n)); pv = (J('thighL') + J('thighR')) / 2; cu = J('chest'); d0 = unit(cu - pv); F.add(tube([pv + (cu - pv) * .55, pv, pv - d0 * .10], [.26, .31, .30], [.21, .25, .24], unit(J('thighL') - J('thighR')), info=True), .03, disp=lambda X, Y, Z, U: .010 * np.sin(U[1] * 13))
    for t in 'LR':      # leather strips of his kilt, down to the middle of both thighs
        hp, kn = J('thigh' + t), J('shin' + t); u = kn - hp; F.add(tube([hp - u * .15, hp + u * .25, hp + u * .60], [.24, .225, .215], info=True), .035, disp=lambda X, Y, Z, U: .012 * np.abs(np.sin(U[1] * 5)))
def hipcloth(F, b, W):
    """A cloth round the hips of the fallen man (west): it covers hips and both thighs, falls from the outer thigh to the rock and lies there in a heap."""
    J = lambda n: W(b.head_of(n)); cu = J('chest'); hR, kR, hL, kL = J('thighR'), J('shinR'), J('thighL'), J('shinL'); pv = (hL + hR) / 2; d = unit(cu - pv)
    F.add(tube([pv + (cu - pv) * .42, pv + (cu - pv) * .2, pv, pv - d * .12], [.20, .235, .25, .20], [.15, .19, .21, .18], unit(hL - hR)), .04)
    for h_, k_ in ((hR, kR), (hL, kL)): F.add(tube([h_, h_ + (k_ - h_) * .3, h_ + (k_ - h_) * .62, h_ + (k_ - h_) * .80], [.15, .150, .128, .10]), .05)
    def lay(g, off, **kw):      # guide points (y, z) as seen from the west, laid on the body
        q = np.array([[(-4.1, y, z) for y, z in r] for r in g], float); f = q.reshape(-1, 3); h = march(F, f, (1, 0, 0)); h[:, 0] = np.where(h[:, 0] > -4.09, np.minimum(h[:, 0], -3.45), -3.55) - off; return cloth(F, h.reshape(q.shape), .016, sway=.05, k=.012, **kw)
    # photo 71: over the hips from the back to a knot at the groin, a lap over the kneeling thigh, one end hanging to the rock and lying there
    lay([[(-.53, -.65), (-.54, -.70), (-.55, -.74)], [(-.26, -.64), (-.28, -.73), (-.30, -.81)], [(-.01, -.74), (-.08, -.80), (-.15, -.86)], [(.17, -.95), (-.05, -1.00), (-.24, -1.03)], [(.12, -1.14), (-.10, -1.15), (-.30, -1.15)], [(-.05, -1.28), (-.15, -1.27), (-.24, -1.26)]], .030, seed=71, n=18, flip=-1, crush=.008,
        lines=[(.10, .10, .030, .07, 0), (.30, .28, .040, .06, 0), (.42, .42, -.030, .03, 0), (.55, .52, .040, .06, 0), (.70, .68, -.030, .03, .05), (.84, .84, .040, .06, 0)])
    lay([[(-.14, -1.18), (-.12, -1.30), (-.11, -1.42)], [(-.36, -1.15), (-.31, -1.30), (-.25, -1.47)], [(-.49, -1.17), (-.45, -1.27), (-.42, -1.37)], [(-.58, -1.27), (-.58, -1.31), (-.58, -1.36)]], .035, seed=72, n=18, flip=1, crush=.010, lines=[(.15, .10, .035, .08, 0), (.42, .40, .035, .07, 0), (.56, .56, -.030, .03, 0), (.80, .84, .035, .08, 0)])
    lay([[(-.06, -1.26), (-.16, -1.26), (-.26, -1.26)], [(-.05, -1.44), (-.16, -1.45), (-.27, -1.47)], [(-.02, -1.63), (-.14, -1.63), (-.26, -1.63)]], .050, seed=73, n=18, flip=1, crush=.015, folds=4, amp=.04, width=.09, start=.05); lay([[(-.14, -1.48), (-.14, -1.58)], [(-.02, -1.46), (-.02, -1.62)], [(.08, -1.52), (.10, -1.61)]], .07, seed=74, n=18, flip=1, crush=.02, folds=2, amp=.03, width=.16, start=.05)
def eyes(F, b, W):
    """Carved eyes: lid lines and a drilled pupil, so that they read from the steps."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))); H = lambda p: W(b.to('head', np.asarray(p, float)))
    for e in b.eyec: F.add(tube([H(e + A(q * .0165, -.0085 - .005 * (1 - q * q), .0015 + .0085 * (1 - q * q))) for q in (-1, -.5, 0, .5, 1)], .0021 * s, None, None, 2), .004); F.add(ell(H(e + A(0, -.0150, .0005)), .0030 * s), .003, sub=True)

def march(F, pts, way, off=0.):
    """Guide points walk along `way` and stop off metres before what is sculpted so far; those that never meet it stay."""
    p = np.array(pts, float); way = np.atleast_2d(np.asarray(way, float)); way = np.broadcast_to(way / np.linalg.norm(way, axis=1)[:, None], p.shape); out = p.copy(); go = np.ones(len(p), bool)
    for t in np.arange(0, .9, F.h * .6): hit = go & (F.at(p + way * t) < off); out[hit] = (p + way * t)[hit]; go &= ~hit
    return out
def drape(F, prof, a0=0., m=8, n=14, lift=None, push=None, twist=0., ragged=0., seed=0, **kw):
    """Cloth all the way round: prof = (z, x, y, half width x, half width y, push) from the top down. lift = (angle, part of the height, narrowness): the hem is drawn up there; push = (angle, narrowness): the last column stands out there (a knee);
    twist = radians per metre, ragged = metres the top edge goes up and down. Angle 0 is south, pi/2 east."""
    q = np.asarray(prof, float)[::-1]; t = np.linspace(0, 2 * np.pi * 1.03, n) + a0; top, bot = q[-1, 0], q[0, 0]; bump = lambda c, w: np.clip(np.cos(t - c), 0, 1) ** w; head = top - ragged * (.5 + .5 * np.sin(3 * t + seed)); hem = bot + (top - bot) * (lift[1] * bump(lift[0], lift[2]) if lift else 0 * t); rows = []
    for s in np.linspace(0, 1, m): z = head + (hem - head) * s; x, y, rx, ry, o = (np.interp(z, q[:, 0], q[:, i]) for i in range(1, 6)); o = o * bump(*push) if push else 0; a = t + twist * (top - z); rows.append(np.stack([x + (rx + o) * np.sin(a), y - (ry + o) * np.cos(a), z], 1))
    return cloth(F, rows, seed=seed, flip=-1, n=17, **kw)
def gather(seed, top, hem, n, H=.030, w=.017):
    """Lines for cloth() of a thin gown gathered at one place: n fine folds from `top` fan out over hem = (from, to), each with a sharp groove beside it."""
    r = np.random.default_rng(seed); out = []
    for i in range(n): q = (i + .5 + r.uniform(-.25, .25)) / n; b = hem[0] + (hem[1] - hem[0]) * q; a = b + (top - b) * .55 + (q - .5) * .05; h = H * r.uniform(.6, 1.35); u0 = r.uniform(0, .08); out += [(a, b, h, w * r.uniform(.8, 1.7), u0), (a + .008, b + .021, -h * .7, w * .55, u0)]
    return out
def flag(F, x, y, top, bot, r, seed, lean=(0, 0), tie=.55, twist=1.3):
    """A furled standard: cloth twisted round its pole from a pointed, uneven top, tied, and bunched on the rock below."""
    H = top - bot; g = np.random.default_rng(seed); c = lambda s: (top - H * s, x + lean[0] * s, y + lean[1] * s); P = lambda s, a, b, o=0.: (*c(s), r * a, r * b, o)
    drape(F, [P(0, .08, .08), P(.10, .42, .36), P(.28, .86, .72), P(tie - .12, 1.0, .85), P(tie, .62, .55), P(tie + .03, .60, .52)], seed, twist=twist, ragged=.10, seed=seed, folds=8, amp=.085, width=.034, start=.12, sway=.05, th=.016, k=.008)
    drape(F, [P(tie - .02, .50, .45), P(tie + .10, 1.15, 1.0), P(tie + .24, 1.45, 1.2), P(1, 1.75, 1.4)], seed + 1, twist=-1.1, seed=seed + 7, folds=8, amp=.10, width=.045, start=.10, sway=.10, th=.018, k=.01, crush=.03, ripple=.02)
    z, x_, y_ = c(tie); F.add(tube([(x_ + r * .66 * np.sin(a), y_ - r * .58 * np.cos(a), z + .03 * np.sin(a + seed)) for a in np.linspace(0, 2 * np.pi, 13)], .022), .01); a, b = np.array(c(.02))[[1, 2, 0]], np.array(c(1))[[1, 2, 0]]; F.add(tube([a, b], .024), .008)      # cord and pole
def plumage(F, lead, trail, nr, rows, arch=.04, edge=(.055, .02), k=.005, seed=0):
    """Wing between its front edge and its back edge (points from the root to the tip). rows = (from, to, how many feathers, thickness) as parts of the length, the long ones first; every row lies over the one before, every feather over its neighbour."""
    g = np.random.default_rng(seed); a, b = spline(lead, 8), spline(trail, 8); u = np.linspace(0, 1, len(a)); nr = unit(nr); I = lambda p, s: np.stack([np.interp(s, u, p[:, i]) for i in range(3)], -1); P = lambda s, t: I(a, s) * (1 - t)[:, None] + I(b, s) * t[:, None] + nr * (arch * np.sin(np.pi * t))[:, None]
    cloth(F, [[P(np.array([s]), np.array([t]))[0] for t in (.06, .35, .65, .93)] for s in (0, .25, .5, .75, .93)], .010, lines=[], hem=0, n=8, k=k)
    for s0, s1, m, th in rows:
        for i in range(m):
            s = np.linspace(s0, s1 - (.35 * ((i + .5) / m - .55) ** 2 if s1 == 1 else (s1 - s0) * (.05 * g.uniform(0, 2) + .10 * (i % 2))), 7); t = (i + .5) / m + .06 * np.linspace(-1, 1, 7) * (s1 < 1); s_ = np.clip(s, 0, 1); p = P(s_, np.clip(t, .02, .98)); w = np.linalg.norm(I(b, s_) - I(a, s_), axis=1) / m * .60 + .006; sd = unit(p[3] - p[2]); ac = unit((I(b, s_) - I(a, s_))[3]); nn = unit(nr + .22 * ac)
            F.add(tube(p, w * [.8, .95, 1, 1, 1, .92, .62], th, nn, 3, info=True), k, disp=lambda X_, Y_, Z_, U, w=w: .0010 * np.sin(U[0] * 170 - np.abs(np.sin(U[1])) * 5)); F.add(tube(p[:-1], .006, th + .005, nn, 2), .004)
    q = np.linspace(0, .85, 9); F.add(tube(P(q, 0 * q), np.interp(q, [0, .85], edge), None, None, 3), .012)
def tress(F, path, w, seed, n=5, side=X, wave=.02):
    """One big lock of a mane: n strands that wave together along path, from a full root to a thin tip."""
    g = np.random.default_rng(seed); p = spline(path, 5); s = np.linspace(0, 1, len(p)); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; q = np.cross(d, unit(side)); ph = g.uniform(0, 6.28)
    for i in range(n): o = (i - (n - 1) / 2) / n * 2; e = 1 - .10 * g.uniform(0, 2); m = max(4, int(len(p) * e)); f = (np.interp(s, [0, .3, .75, 1], [.7, 1, .8, .25]) * w)[:, None]; c = p + q * o * f + unit(side) * f * (.35 * np.cos(2.2 * o + ph) + .3 * np.sin(5 * s + ph + i))[:, None] + q * (wave * np.sin(9 * s + ph + .5 * o) * s)[:, None]; F.add(tube(c[:m], w * .80 / n ** .5 * np.interp(np.linspace(0, 1, m), [0, .2, .7, 1], [.7, 1, .85, .15]), None, None, 2), .005)
FEATHERS = ((.40, 1.0, 5, .012), (.30, .72, 6, .027), (.20, .46, 5, .041), (.11, .31, 6, .053), (-.03, .17, 5, .064))
def small_hand(d, q):
    """Edit for posed: the hand of side d ('L', 'R') at q of its size. The body is shared: put b.bones = b.keep back afterwards."""
    def fn(b):
        names = [i for i, k in enumerate(b.names) if k == 'hand' + d or (k[-1] == d and k[:-2] in ('thumb', 'index', 'middle', 'ring', 'pinky'))]; c = b.bones['hand' + d][0].copy(); b.keep, b.bones = b.bones, dict(b.bones); w = np.clip(b.W[:, names].sum(1), 0, 1)[:, None]; b.v = b.v + (c - b.v) * (1 - q) * w
        for i in names: h, t, pa = b.bones[b.names[i]]; b.bones[b.names[i]] = (c + (h - c) * q, c + (t - c) * q, pa)
    return fn


def east(h=.012):
    F = Field((1.40, -2.25, -1.96), (4.25, 2.15, 2.60), h); figures.rock(F, 1); T = lambda p, w, t=None, n=None, k=.02, **kw: F.add(tube(p, w, t, n, 14 if k > .1 else 6), k, **kw); E = lambda c, r, k=.02, R=None, **kw: F.add(ell(c, r, R), k, **kw)
    # elephant
    b = np.array([(3.02, -.45, .19, .66, .42), (2.92, 0, .15, .66, .50), (2.78, .6, .08, .71, .58), (2.70, 1.05, .05, .67, .61), (2.68, 1.32, .02, .54, .58)]); T(b[:, :3], b[:, 3], b[:, 4], X, .16); T([(2.98, .1, .74), (2.80, .7, .74), (2.72, 1.2, .62), (2.70, 1.55, .40)], [.05, .07, .07, .05], k=.18)      # flat back with its ridge
    for x, d in ((3.10, 1), (2.26, -1)): E((x, 1.28, .24), (.16, .34, .26), .30); T([(x - .02 * d, .92, .20), (x + .02 * d, .60, -.10), (x - .02 * d, .50, -.40)], [.02, .03, .02], k=.12, sub=True)      # hip bones, hollow of the flank
    T([(2.4, -.17, .93), (3.0, -.20, .98), (3.6, -.20, .93)], [.07, .09, .07], k=.14, sub=True)      # dip behind the head
    E((3.18, -.70, .43), (.36, .46, .46), .16); [E((3.18 + d * .15, -.84, .62), (.19, .25, .20), .12) for d in (1, -1)]; E((3.21, -.90, .20), (.32, .36, .38), .12); E((3.20, -.80, -.10), (.25, .25, .23), .08); T([(3.20, -1.10, .66), (3.23, -1.15, .40), (3.25, -1.14, .12)], [.13, .16, .18], [.08, .09, .10], (0, 1, 0), .10)
    for x, y, d in ((3.26, -.24, 1), (2.70, -.10, -1)):      # front legs: broad straight columns
        E((x - .02 * d, y + .02, .0), (.23, .33, .42), .16); T([(x, y, -.10), (x, y, -.55), (x, y, -1.0), (x, y - .01, -1.40), (x, y - .02, -1.66)], [.30, .28, .255, .245, .275], [.24, .235, .215, .215, .24], X, .11)
    for x, d in ((2.93, 1), (2.29, -1)):      # hind legs: long, apart from each other
        T([(x + .07 * d, 1.34, .05), (x + .06 * d, 1.38, -.42), (x, 1.50, -.82), (x, 1.54, -1.20), (x, 1.52, -1.45), (x, 1.50, -1.66)], [.46, .42, .30, .235, .235, .265], [.30, .275, .215, .185, .19, .215], X, .11)
    E((2.61, 1.42, -.42), (.30, .30, .46), .14)      # the rump closes between the legs down to the knees (photo 70)
    calm(F, .018, -1.45)
    tr = [(3.24, -1.00, .04), (3.26, -1.18, -.10), (3.27, -1.36, -.20), (3.29, -1.56, -.235), (3.30, -1.78, -.195), (3.31, -1.96, -.16)]; F.add(tube(tr, [.275, .235, .180, .135, .108, .100], info=True), .08, disp=lambda X_, Y_, Z_, U: smooth(.16, .40, U[0]) * (.0033 * np.clip(np.sin(U[0] * 82 + 1.4 * np.sin(U[0] * 9) + .5 * np.sin(2 * U[1])), -1, .1) * (1 + .5 * np.cos(U[1] + 1)) + .002 * np.sin(U[0] * 33)))
    c0 = A(3.31, -1.97, -.16); n = unit(A(.05, -1, .10)); e = unit(np.cross(n, (0, 0, 1))); u = np.cross(e, n); T([c0 + (e * np.cos(a) + u * np.sin(a)) * .086 for a in np.linspace(0, 2 * np.pi, 13)], .024, k=.02); E(c0 + n * .05, (.062, .06, .062), .02, sub=True); T([c0 + u * .09, c0 + u * .12 + n * .05, c0 + u * .105 + n * .09], [.035, .03, .012], k=.02); T([c0 - n * .10 - u * .08, c0 + n * .03 - u * .02], [.02, .016], k=.015)      # flared end, finger, wall between the nostrils
    for d in (1, -1):      # small calm eye, lip roll over the closed mouth, tusk stub (photos 19, 20)
        S = lambda q, off=0.: march(F, [(3.20 + d * .62, y, z) for y, z in q], (-d, 0, 0)) + np.outer(np.broadcast_to(off, len(q)), A(d, 0, 0)); L = lambda q, w, off=0., k=.012, **kw: T(S(q, off), w, k=k, **kw)
        ey = S([(-1.02, .27)])[0]; E(ey + A(d * .015, 0, 0), (.026, .085, .042), .05, sub=True); E(ey + A(-d * .020, 0, 0), .036, .003); a = ey + A(d * .002, 0, 0); q = lambda x, y, z: a + A(d * x, y, z * .8) * .80
        T([q(-.020, -.095, -.006), q(.004, -.048, .026), q(.012, 0, .038), q(.004, .048, .028), q(-.016, .095, .004)], [.006, .012, .014, .012, .006], k=.006); T([q(-.020, -.090, -.008), q(.002, -.035, -.030), q(.006, .010, -.034), q(-.016, .090, .002)], [.005, .009, .010, .005], k=.006); E(a + A(d * .018, -.004, .002), (.010, .008, .008), .003, sub=True); L([(-1.12, .315), (-1.02, .352), (-.92, .325)], [.004, .009, .004], .003, .02, sub=True)
        L([(-.84, .02), (-.92, -.02), (-1.00, -.10), (-1.07, -.20), (-1.10, -.27)], [.040, .050, .046, .036, .016], .012, .035); L([(-.83, -.045), (-.90, -.090), (-.97, -.170), (-1.07, -.290)], [.012, .020, .020, .012], .010, .010, sub=True); [L([(-1.08 + .05 * i, .10 - .012 * i), (-1.02 + .05 * i, .065 - .01 * i), (-.95 + .04 * i, .075)], [.003, .007, .003], .002, .014, sub=True) for i in range(3)]
        t0 = S([(-.92, -.125)])[0]; T([t0 - A(d * .05, -.04, 0), t0 + A(d * .016, 0, -.01), t0 + A(d * .040, -.035, -.025)], [.034, .032, .020], k=.006)
        [L([(-1.24 - .055 * i, .16 - .075 * i), (-1.17 - .06 * i, .02 - .08 * i), (-1.10 - .055 * i, -.10 - .07 * i)], [.004, .009, .005], .002, .015, sub=True) for i in range(4)]      # wrinkles where the trunk begins
    ear = [[(-.49, .64, -.20), (-.57, .46, -.02), (-.58, .27, .08), (-.55, .08, .10), (-.50, -.05, .09)], [(-.32, .67, -.22), (-.36, .50, .02), (-.36, .28, .09), (-.36, .06, .11), (-.36, -.14, .11)], [(-.14, .67, -.20), (-.12, .50, .03), (-.12, .29, .10), (-.13, .08, .12), (-.17, -.06, .12)], [(.05, .60, -.06), (.11, .46, .08), (.13, .32, .12), (.11, .16, .13), (.05, .04, .13)]]
    for d in (1, -1):      # large flat ear with corners, held along its top; a narrow fold of it turns forward at the temple
        g_ = [[(3.0 + d * (.445 + .6 * o), y, z) for y, z, o in r] for r in ear]; g_ = [np.stack([np.interp(np.linspace(0, 4, 13), np.arange(5), np.array(r)[:, k]) for k in range(3)], 1) for r in g_]; g_ = np.array(g_); g_ = np.stack([np.stack([np.interp(np.linspace(0, 3, 10), np.arange(4), g_[:, c, k]) for k in range(3)], 1) for c in range(13)], 1)
        cloth(F, g_, .014, lines=[(.6, .6, .006, .25, .1)], seed=3, flip=d, sway=.01, hem=.003, edge=.1, ripple=0., k=.006, n=4); T([(3.0 + d * .30, y, z) for y, z in ((-.34, .66), (-.24, .69), (-.12, .69), (-.02, .65))], [.03, .05, .05, .03], k=.10); T(S([(-.60, .42), (-.635, .30), (-.64, .17), (-.60, -.01)], .015), [.018, .036, .040, .014], .018, (d, -.4, 0), .015)
    for x, y, r_, q_ in ((3.26, -.24, .235, .27), (2.70, -.10, .235, .27), (2.93, 1.52, .205, .25), (2.29, 1.52, .205, .25)): [E((x + r_ * np.sin(a), y - .01 - q_ * np.cos(a), -1.60), (.062, .045, .070), .015, sdf.frame(A(np.sin(a), -np.cos(a), 0), (0, 0, 1))) for a in (-1.1, -.37, .37, 1.1)]
    for d in (1, -1):      # skin: creases behind the shoulder, before the thigh, over knee and hock
        S = lambda q, off=0.: march(F, [(3.0 + d * .95, y, z) for y, z in q], (-d, 0, 0)) + A(d * off, 0, 0); C = lambda q, w=.012, off=0., k=.03: T(S(q, .055) - np.outer(np.interp(np.linspace(0, 1, len(q)), [0, .3, .7, 1], [-.004, w * .5, w * .5, -.004]), A(d, 0, 0)), .055, k=k, sub=True)      # a wide round tool grazes the skin
        C([(-.10, .02), (-.14, -.20), (-.10, -.38)], .008)
        for y, z, l in ((-.24, -.86, .20), (-.24, -.93, .22), (-.24, -1.42, .20), (1.53, -.98, .18), (1.53, -1.05, .19), (1.52, -1.42, .18)): C([(y - l, z + .01), (y - .3 * l, z - .02), (y + .3 * l, z - .02), (y + l, z + .015)], .010, .003, .020)
    tl = march(F, [(2.72, 2.12, .40), (2.68, 2.12, .16), (2.63, 2.12, -.08)], (0, -1, 0), .012); T([*tl, (2.49, 1.86, -.52), (2.36, 1.84, -.86), (2.28, 1.82, -1.18), (2.25, 1.80, -1.40)], [.058, .050, .044, .036, .031, .028, .012], k=.025); locks(F, [(2.26, 1.80, -1.32)] * 3, [(2.22 + .03 * i, 1.79, -1.47 + .02 * abs(i)) for i in (-1, 0, 1)], .016, 1, .03)
    for q in ([(2.74, .22), (2.70, -.02), (2.60, -.24)], [(2.74, .04), (2.72, -.18), (2.64, -.42)], [(2.53, .26), (2.56, .10), (2.51, -.02)], [(2.50, .06), (2.54, -.06), (2.50, -.16)]): T(march(F, [(x, 2.12, z) for x, z in q], (0, -1, 0)), [.004, .011, .004], k=.022, sub=True)      # creases beside the tail

    # Fame: her weight on the left leg, the right one bent forward and bare below the knee, as on the monument (joints from photos 19, 20, 21)
    plumage(F, [(2.74, -1.12, .86), (2.72, -1.14, 1.20), (2.79, -1.09, 1.50), (2.91, -.97, 1.76), (3.05, -.78, 2.02), (3.17, -.65, 2.18)], [(2.94, -.50, .82), (2.95, -.53, 1.12), (2.99, -.53, 1.40), (3.06, -.42, 1.72), (3.15, -.38, 2.0), (3.21, -.45, 2.17)], (1, -.28, -.1), FEATHERS, seed=1)
    plumage(F, [(2.04, -1.06, 1.02), (1.88, -1.04, .74), (1.84, -1.02, .25), (1.92, -1.02, -.30)], [(2.18, -1.08, .98), (2.20, -1.12, .62), (2.14, -1.10, .20), (2.04, -1.04, -.32)], (-.3, -1, .1), FEATHERS, seed=2)
    M, b, W = posed('female', 1.84, (2.60, -1.36, -.15), (((-.22, -1, 0), (-.10, .0, 1)), ((.0, -1, .04), (-.12, -.04, 1)), ((.20, -1, .10), (-.16, .0, 1)), ((.55, -.9, .10), (-.06, -.10, 1)), ((.90, -.45, .20), (-.16, .06, 1))),
        {1: (((2.85, -1.30, .84), (3.24, -1.48, .72), (3.02, -1.82, 1.02), (2.94, -1.92, 1.14)), (-.6, .3, -.1), (1.1, 1.3, .8)), -1: (((2.24, -1.44, .68), (1.99, -1.46, .20), (2.12, -1.62, -.10), (2.17, -1.70, -.22)), (.9, .2, .1), (.7, .9, .5))},
        {1: ((2.70, -1.28, -.25), (2.70, -1.48, -.85), (2.66, -1.24, -1.50), (2.68, -1.46, -1.55)), -1: ((2.48, -1.32, -.25), (2.36, -1.76, -.72), (2.22, -1.45, -1.47), (2.05, -1.62, -1.55))}, FAME, (('upper', 1.12), ('fore', 1.08), ('spine', 1.12, 1.15), ('shin', 1.06)), lambda q: q.soften(.75))
    put(F, M); H, R, s = waves(F, b, W, 11); eyes(F, b, W); D = lambda *p: R @ A(*p); E(H((0, .19, .03)), .10, .03); curls(F, [H((.02 * i, .20, .03 + .03 * j)) for i in (-1, 1) for j in (-1, 0, 1)], .06, 4)
    for i in range(18): a = -1.8 + 3.6 * i / 17; p0 = H((.090 * np.sin(a), .085 - .112 * np.cos(a), .085 - .02 * np.cos(a))); t = D(np.cos(a) * (-1 if a > 0 else 1), .3, .5); T([p0 - t * .02, p0 + t * .05 + D(0, 0, .02), p0 + t * .12], [.010, .032, .004], [.008, .012, .004], D(np.sin(a), -np.cos(a), .3), .006)      # laurel
    mo = H((0, -.035, -.068)); hd = (W(b.to('handL', b.bones['handL'][1])) + W(b.to('index2L', b.bones['index2L'][0]))) / 2; T([mo, hd, hd + unit(hd - mo) * .10], [.013, .017, .034], k=.008); E(hd + unit(hd - mo) * .12, .028, .01, sub=True)
    T([(2.55, -1.35, .36), (2.58, -1.35, .10), (2.60, -1.35, -.20)], [.27, .29, .33], [.205, .21, .24], (0, 1, 0), .05)
    k0, c0 = W(b.head_of('shinR')), lambda z: np.array([np.interp(z, (-.25, .1, .75), v) for v in ((2.60, 2.58, 2.54), (-1.36, -1.37, -1.37))]); al = np.linspace(-2.4, 2.4, 13)
    drape(F, [(.02, 2.61, -1.36, .33, .25, .0), (-.25, 2.63, -1.36, .38, .30, .05), (-.62, 2.56, -1.33, .37, .31, .12), (-1.10, 2.48, -1.22, .41, .36, .04), (-1.62, 2.38, -1.17, .50, .42, .0)], 2.6, m=9, n=16, lift=(-.46, .68, 4), push=(-.40, 3), seed=7, sway=.05, th=.016, hem=.010,
        lines=[(.10, .06, .06, .030, .1), (.20, .16, .07, .030, .0), (.30, .27, .06, .028, .1), (.38, .37, -.05, .020, .1), (.80, .78, .05, .035, .1), (.92, .92, .06, .035, .0)], crush=.010, creases=14)      # the gown behind her legs, blown back to the west
    cols = [[(2.28, -1.50, .02), (2.17, -1.62, -.32), (2.22, -1.84, -.60), (2.47, -1.68, -1.05), (2.60, -1.44, -1.55)], [(2.40, -1.60, .02), (2.34, -1.76, -.30), (2.44, -1.87, -.62), (2.62, -1.63, -1.08), (2.71, -1.42, -1.57)], [(2.54, -1.62, .02), (2.55, -1.73, -.28), (2.66, -1.77, -.64), (2.77, -1.58, -1.08), (2.80, -1.38, -1.55)], [(2.70, -1.60, .02), (2.76, -1.67, -.26), (2.84, -1.66, -.60), (2.91, -1.49, -1.0), (2.89, -1.33, -1.45)],
        [(2.84, -1.50, .02), (2.94, -1.53, -.24), (3.02, -1.49, -.52), (3.03, -1.39, -.84), (2.98, -1.28, -1.18)], [(2.98, -1.38, .02), (3.08, -1.36, -.22), (3.13, -1.26, -.46), (3.12, -1.20, -.74), (3.06, -1.14, -.98)]]
    cloth(F, list(zip(*cols)), .016, flip=-1, n=32, seed=5, sway=.05, hem=.008, crush=.016, creases=14, ripple=.018,
        lines=[(.02, .06, .040, .070, .25), (.10, .24, .055, .075, .22), (.18, .33, -.022, .055, .2), (.25, .42, .060, .075, .1), (.36, .50, -.024, .055, .1), (.42, .60, .060, .080, .0), (.54, .69, -.024, .055, .05), (.62, .78, .055, .075, .05), (.78, .86, -.02, .055, .1), (.90, .95, .045, .07, 0)])      # its front, caught up over the right knee: broad folds fall slanting from knee and belly to the left foot, one corner blown free (photos 21, 20)
    rows = []
    for z, dz, o in ((.70, .0, .018), (.56, .0, .03), (.34, .0, .04), (.12, -.02, .06), (-.02, -.05, .085), (-.12, -.08, .100), (-.185, -.09, .070), (-.17, -.08, .0)): v = np.stack([np.sin(al), -np.cos(al), 0 * al], 1); zz = z + dz * np.cos(al - .15) - .03 * np.cos(al); q = np.stack([np.r_[c0(z), 0]] * 13) + v * [.46, .39, 1]; q[:, 2] = zz; h = march(F, q, -v); d = np.linalg.norm(h - q, axis=1); rows.append(np.where((d > 0)[:, None], h, q - v * .12) + v * (o * (1 + .4 * np.clip(np.sin(al), 0, 1) * (z < .2)))[:, None])
    T(rows[0][2:-2], .020, k=.012)      # rolled neckline
    cloth(F, rows, n=17, seed=5, flip=-1, sway=.04, th=.015, hem=.0, k=.008,
        lines=[(.40 + .018 * i, .27 + .083 * i, .028 * (1 - .25 * (i % 2)), .034, .03 * (i % 3)) for i in range(9)] + [(.41 + .018 * i, .315 + .083 * i, -.018, .024, .05 * (i % 2)) for i in range(8)] + [(.16, .13, .03, .034, .1)], crush=.007, creases=10)      # its upper part: broad folds spread from the knot to her left hip and roll over the belt
    kn = march(F, [(2.44, -2.15, .60)], (0, 1, 0), .01)[0]; E(kn, (.045, .035, .04), .015); [T([kn, kn + A(.5 * q, -.01, .5 * w + .01), kn + A(q, .02 + .3 * abs(q), w)], [.022, .034, .010], [.018, .020, .008], (0, -1, .2), .012) for q, w in ((-.13, .07), (-.12, -.04), (.13, .06), (.15, -.02), (-.05, -.14), (.05, -.17))]; sh = W(b.head_of('upperR')) * .7 + W(b.head_of('neck')) * .3; al_ = F.hug([sh + A(0, -.05, .06), sh + A(0, .06, .07)], .010); T([rows[0][4], (rows[0][4] + al_[0]) / 2 + A(0, -.03, .01), *al_, al_[1] + A(.02, .10, -.16)], [.055, .05, .045, .045, .05], [.016, .015, .013, .013, .014], np.array([(0, -1, .1), (0, -1, .4), (0, -.5, 1), (0, .5, 1), (0, 1, .2)]), .012)      # knot of the gown, its band over the right shoulder
    cloth(F, [[(2.26, -1.70, -.08), (2.18, -1.76, -.10), (2.10, -1.72, -.08), (2.06, -1.58, -.04)], [(2.20, -1.72, -.26), (2.10, -1.74, -.30), (2.00, -1.68, -.28), (1.98, -1.50, -.24)], [(2.14, -1.70, -.42), (2.04, -1.70, -.52), (1.93, -1.62, -.50), (1.92, -1.42, -.42)], [(2.10, -1.68, -.52), (2.00, -1.66, -.70), (1.89, -1.56, -.66), (1.90, -1.38, -.52)]], .016, folds=4, amp=.055, width=.10, seed=14, ripple=.03, n=24)      # end of the mantle that blows out from her right hand
    cloth(F, [[(2.30, -1.22, .80), (2.14, -1.18, .78), (2.02, -1.14, .72)], [(2.08, -1.26, .52), (1.98, -1.26, .50), (1.88, -1.18, .46)], [(1.98, -1.38, .22), (1.92, -1.40, .20), (1.84, -1.30, .16)], [(2.12, -1.64, -.08), (2.04, -1.64, -.10), (1.98, -1.52, -.14)]], .016, folds=4, amp=.06, width=.10, seed=16, n=24)      # the mantle from the shoulder over the wing to that hand
    wrap(F, [[(2.72, -1.36, .84), (2.78, -1.42, .72), (2.80, -1.28, .58)], [(2.92, -1.38, .88), (2.98, -1.48, .72), (3.0, -1.32, .54)], [(3.06, -1.44, .87), (3.12, -1.54, .74), (3.10, -1.40, .50)], [(3.14, -1.46, .83), (3.17, -1.53, .73), (3.15, -1.42, .58)]], .035, folds=5, amp=.028, width=.08, seed=15, th=.016)      # bunched sleeve
    # fallen man, resting on both hands, his left leg against the elephant
    M, b, W = posed('male', 2.02, (3.36, -.38, -1.36), (((.85, .20, .15), (.15, -.90, .35)), ((.80, -.08, -.45), (.20, -.80, .50)), ((.70, -.30, -.62), (.30, -.65, .65)), ((.35, .25, -.62), (.62, -.62, .10)), ((.72, .40, .45), (-.30, -.35, .82))),
        {1: (((3.70, -1.02, -.84), (3.92, -.72, -1.13), (4.0, -1.04, -1.42), (4.02, -1.18, -1.50)), (0, -.1, -1), (1.2, 1.4, .8)), -1: (((3.20, -1.52, -.92), (3.06, -1.82, -1.16), (3.22, -1.70, -1.44), (3.30, -1.68, -1.52)), (0, 0, -1), (.2, .3, .2))},
        {1: ((3.44, -.56, -1.10), (3.84, -.42, -.74), (3.58, .22, -.72), (3.55, .50, -.62)), -1: ((3.42, -.62, -1.26), (3.94, -.34, -1.12), (3.78, .32, -1.44), (3.76, .60, -1.48))}, MAN, (('upper', 1.12), ('fore', 1.1), ('thigh', 1.06), ('chest', 1.05)))
    put(F, M); H, R, s = hair(F, b, W, 21, 80, .036, 1.); eyes(F, b, W); kilt(F, b, W); D = lambda *p: R @ A(*p)
    for i in range(20): q_ = -1.25 + 2.5 * (i % 10) / 9; low = i // 10; p0 = H((.056 * np.sin(q_), .050 - .064 * np.cos(q_), -.094 + .026 * abs(np.sin(q_)) - .016 * low)); o = D(np.sin(q_), -np.cos(q_), 0); dn = D(.25 * np.sin(3 * i), 0, -1); sd = np.cross(o, dn); T([p0 - dn * .02, p0 + dn * .025 + sd * .016 + o * .010, p0 + dn * .060 - sd * .012 + o * .012, p0 + dn * .088 + sd * .010 + o * .004], [.016, .024, .019, .005], k=.006)      # curly beard along the jaw
    cloth(F, [[(3.40, -.85, -1.25), (3.62, -.80, -1.30), (3.80, -.60, -1.36)], [(3.44, -.72, -1.50), (3.72, -.70, -1.52), (3.92, -.52, -1.54)]], .025, folds=4, amp=.05, width=.10, seed=23)
    sh, el = W(b.head_of('upperL')), W(b.head_of('foreL')); u = unit(el - sh); e = unit(np.cross(u, (0, 0, 1.))); n = np.cross(e, u)
    al = np.linspace(-2.3, 2.3, 25); o = e * np.sin(al)[:, None] + n * np.cos(al)[:, None]; cloth(F, [sh + u * (z + c_ * abs(np.sin(al * 2.05)))[:, None] + o * q for z, c_, q in ((-.02, 0, .15), (.08, 0, .185), (.18, .02, .21), (.25, .07, .235))], .016, n=5, seed=22, sway=0., hem=.010, k=.008, lines=[((i + .5) / 6, (i + .5) / 6, -.022, .022, .1) for i in range(-1, 7)])      # leather flaps of his cuirass over the left upper arm (19)
    T([sh + u * .05 + (e * np.sin(a) + n * np.cos(a)) * .180 for a in np.linspace(0, 2 * np.pi, 13)], .022, k=.012)
    # helmet, Medusa's shield, standards
    n = unit(A(1, .06, .74)); e = unit(np.cross(n, (0, 0, 1))); u = np.cross(e, n); R = np.stack([n, e, u], 1); c0 = A(3.42, 1.22, -1.27); E(c0, (.10, .46, .46), .03, R); T([c0 + n * .045 + (e * np.cos(a) + u * np.sin(a)) * .435 for a in np.linspace(0, 2 * np.pi, 33)], .032, k=.01); T([c0 + n * .07 + (e * np.cos(a) + u * np.sin(a)) * .35 for a in np.linspace(0, 2 * np.pi, 33)], .012, k=.01)
    at = lambda x, y, z=0.: c0 + e * x + u * y + n * (.088 + .45 * z); E(at(0, 0), (.045, .135, .165), .02, R); T([at(0, .08, .085), at(0, -.03, .125)], [.020, .032], k=.02); [(E(at(d * .058, .035, .075), (.016, .036, .022), .01, R, sub=True), T([at(d * .02, .06, .09), at(d * .06, .085, .09), at(d * .10, .06, .06)], .014, k=.01), E(at(d * .07, -.04, .06), (.03, .045, .04), .02, R)) for d in (1, -1)]; E(at(0, -.095, .075), (.03, .045, .022), .008, R, sub=True); g = np.random.default_rng(8)
    for i in range(18): a = i / 18 * 6.283 + .1; L = g.uniform(.17, .25); w = g.uniform(-1, 1) * 2; T([at(.10 * np.cos(a), .12 * np.sin(a), .04)] + [at((.10 + L * q) * np.cos(a + .28 * w * np.sin(5 * q)), (.11 + L * q) * np.sin(a + .28 * w * np.sin(5 * q)), .02 - .04 * q) for q in (.3, .65, 1)], [.020, .019, .016, .011], k=.01)
    c1 = A(3.36, .60, -1.26); E(c1, (.21, .29, .27), .02); T([c1 + A(.02, -.30, -.12), c1 + A(.16, -.20, -.10), c1 + A(.22, .05, -.12), c1 + A(.14, .26, -.14)], [.03, .06, .06, .03], .02, (0, 0, 1), .01); T([c1 + A(0, -.26, .12), c1 + A(.01, -.05, .31), c1 + A(0, .22, .20), c1 + A(0, .32, -.02)], .045, .02, X, .01)
    flag(F, 1.96, 1.22, 1.14, -1.62, .22, 31, (.02, .05)); flag(F, 2.10, 1.62, 1.14, -1.62, .20, 32, (.06, -.12)); return F

def west(h=.012):
    F = Field((-4.15, -2.20, -1.96), (-1.40, 2.10, 2.30), h); figures.rock(F, -1); T = lambda p, w, t=None, n=None, k=.02, **kw: F.add(tube(p, w, t, n, 14 if k > .1 else 6), k, **kw); E = lambda c, r, k=.02, R=None, **kw: F.add(ell(c, r, R), k, **kw)
    # rearing horse
    b = np.array([(-3.08, -.74, .42, .36, .30), (-3.05, -.44, .30, .50, .37), (-3.0, 0, .04, .50, .40), (-2.97, .45, -.16, .47, .41), (-2.95, .80, -.28, .46, .40), (-2.95, 1.05, -.36, .32, .30)]); T(b[:, :3], b[:, 3], b[:, 4], X, .14)
    T([(-3.05, -.40, .66), (-3.10, -.44, .92), (-3.15, -.50, 1.19), (-3.18, -.65, 1.40), (-3.19, -.80, 1.50)], [.44, .335, .235, .180, .150], [.225, .205, .185, .165, .135], X, .13); T([(-3.04, -.12, .78), (-3.10, -.25, 1.16), (-3.15, -.45, 1.45), (-3.18, -.70, 1.60)], [.05, .05, .05, .045], k=.10)
    for d in (1, -1): s = lambda x, y, z: (-3.03 + d * x, y, z); E(s(.24, -.42, .34), (.12, .26, .40), .12); E(s(.16, -.82, .28), (.13, .13, .20), .09); E(s(.22, .82, -.18), (.18, .34, .36), .12); E(s(.26, .72, -.46), (.13, .28, .30), .10)
    calm(F, .016, -1.2)
    foreleg(F, (-3.26, -.80, .10), (-3.38, -1.20, .16), (-3.44, -1.24, -.28), (-3.45, -1.06, -.44), X, .74, .05, down=(0, .75, -.66)); T([(-3.22, -.52, .24), (-3.26, -.80, .10)], [.24, .17], [.13, .12], X, .10); foreleg(F, (-2.89, -.76, .12), (-2.88, -1.10, .24), (-2.88, -1.20, -.20), (-2.88, -1.02, -.36), X, .74, .05, down=(0, .75, -.66)); T([(-2.92, -.52, .24), (-2.89, -.76, .12)], [.24, .17], [.13, .12], X, .10)
    hindleg(F, (-3.22, .60, -.60), (-3.24, 1.02, -1.02), (-3.24, .86, -1.42), (-3.26, .62, -1.60), X, .82, .06); hindleg(F, (-2.72, .70, -.60), (-2.72, 1.14, -1.0), (-2.72, .98, -1.42), (-2.72, .74, -1.60), X, .82, .06); [T([(x, .84, -.34), (x, .62 + .06 * (x > -3), -.60)], [.36, .27], [.17, .15], X, .10) for x in (-3.18, -2.76)]
    P, L = head(F, (-3.19, -.835, 1.655), (-3.23, -1.207, .88), X, .0, .045, 1.3); T([(-3.18, -.70, 1.42), P(.18, -.10, 0)], [.18, .17], [.125, .12], X, .08)
    f_ = unit(P(0, 1, 0) - P(0, 0, 0)); E(P(.52, -.16, 0), np.array([.150, .25, .36]) * L, .03, np.stack([X, f_, np.cross(X, f_)], 1)); T([P(.62, -.25, 0), P(.85, -.215, 0), P(1.05, -.195, 0), P(1.27, -.110, 0)], np.array([.11, .10, .092, .082]) * L, np.array([.13, .115, .080, .060]) * L, f_, .04)      # deep round cheek, lower jaw let down
    T([P(1.02, -.150, 0), P(1.17, -.055, 0), P(1.40, .015, 0)], np.array([.12, .15, .16]) * L, np.array([.008, .020, .040]) * L, f_, .010, sub=True); T([P(1.10, -.055, 0), P(1.30, .025, 0)], np.array([.07, .085]) * L, .014 * L, f_, .006)      # open mouth, upper teeth
    # muscles and ribs, then the mane in a few big locks blown back (paths from photo 71), the forelock and the full tail
    for d in (1, -1):
        s = lambda y, z, off=0.: march(F, [(-3.02 + d * .75, y, z)], (-d, 0, 0))[0] + A(d * off, 0, 0); M_ = lambda q, w, off, k, **kw: T([s(*c, o) for c, o in zip(q, np.broadcast_to(off, len(q)))], w, k=k, **kw)
        M_([(-.18, .52), (-.24, .24), (-.40, .02), (-.56, -.10)], [.006, .015, .014, .004], [.012, .010, .012, .02], .06, sub=True); M_([(-.40, .56), (-.52, .30), (-.66, .16)], [.05, .07, .05], -.02, .05)      # behind the shoulder, its blade
        M_([(.52, .10), (.50, -.18), (.40, -.44)], [.010, .024, .010], .008, .05, sub=True); M_([(.92, .06), (.80, -.20), (.66, -.46)], [.03, .06, .02], [-.03, -.025, -.03], .05)      # flank, thigh
    for d in (1, -1): [strap(F, [P(*q) for q in w], t_, .009) for w, t_ in (([(.02, -.05, d * .13), (.30, -.10, d * .18), (.66, -.09, d * .16), (.96, -.07, d * .13)], .017), ([(.94, -.10, d * .13), (.86, .04, d * .13), (.80, .20, 0)], .017), ([(.0, -.08, d * .15), (.26, -.32, d * .15), (.44, -.44, d * .03)], .016))]; E(P(.98, -.10, d * .13), (.022, .030, .030), .008)
    # saddle pad with girth
    ps = []
    for y0, zt, zl, lift in ((.02, .66, .18, .07), (.10, .60, .06, .025), (.26, .50, -.03, .022), (.42, .42, .03, .022), (.50, .38, .12, .035)):      # from the pommel to the back edge; its front edge turns up
        r_ = []
        for v in np.linspace(-1, 1, 11): zz = zt + (zl - zt) * abs(v) ** 1.6; q = A(-3.02 + .75 * np.sin(v * 1.45), y0 + .02 * abs(v), zz + .55 * np.cos(v * 1.45) * (abs(v) < .8)); r_.append((q, A(-3.02, y0, min(zz, .28) - (.1 if abs(v) < .3 else 0)) - q))
        q = march(F, [a for a, _ in r_], [b for _, b in r_]); ps.append(q - np.array([unit(b) for _, b in r_]) * lift)
    cloth(F, ps, .017, lines=[(.2, .22, .008, .06, 0), (.8, .78, .008, .06, 0)], hem=.008, n=12, k=.008, seed=3); [T([q[k] for q in ps][::m], .016, k=.008) for k, m in ((0, 1), (10, 1))]; T(ps[0], .016, k=.008)
    a = np.linspace(-1.25, 1.25, 15); q = np.stack([-3.02 + .80 * np.sin(a), .10 + 0 * a, .30 + .70 * np.cos(a)], 1); T(march(F, q, A(-3.02, .10, .10) - q, .004), .050, .014, A(0, -.2, 1), .008)
    for d in (1, -1): q = np.array([(-3.02 + d * .75, y, z) for y, z in ((.10, .30), (.06, .10), (-.04, -.08), (-.18, -.26))] + [(-3.02 + d * .30, -.30, -.90)]); w_ = np.array([(-d, 0, 0)] * 4 + [(0, .1, 1)], float); T(march(F, q, w_, .004), .042, .014, A(d, 0, -.2), .008)      # strap over the pad and girth under the belly
    mane = [[(-.70, 1.66), (-.60, 1.74), (-.50, 1.68), (-.41, 1.71), (-.36, 1.66)], [(-.58, 1.60), (-.47, 1.64), (-.37, 1.70), (-.28, 1.67), (-.26, 1.57), (-.32, 1.55)], [(-.44, 1.49), (-.34, 1.54), (-.24, 1.55), (-.19, 1.48)], [(-.34, 1.39), (-.21, 1.45), (-.09, 1.52), (-.01, 1.47), (-.03, 1.36), (-.11, 1.38)], [(-.26, 1.26), (-.11, 1.33), (.02, 1.26), (.09, 1.12), (.14, .98)], [(-.20, 1.12), (-.08, 1.15), (.03, 1.05), (.08, .92), (.17, .84), (.21, .88)], [(-.15, .98), (-.05, .96), (.02, .85), (.12, .78), (.24, .79)]]
    for i, q in enumerate(mane):      # they grow from the crest only and leave the neck free (photo 71)
        for j, (x0, x1, dy, dz) in enumerate(((-3.17, -3.22, 0, 0), (-3.12, -3.10, .04, .05), (-3.08, -2.97, -.02, -.05))): n_ = len(q); tress(F, [(x0 + (x1 - x0) * m / (n_ - 1), y + dy * m / n_, z + dz * min(m, 2) / 2) for m, (y, z) in enumerate(q)], .062, 100 + 7 * i + j, 5, wave=.028)
    for i in (-1, 0, 1): tress(F, [P(-.06, .06, i * .03), P(-.07, .20, i * .05), P(.04, .27, i * .08), P(.15, .22, i * .11), P(.13, .16, i * .10)], .045, 200 + i, 4)
    tc = spline([(-2.95, 1.12, .02), (-2.91, 1.33, -.22), (-2.87, 1.40, -.62), (-2.86, 1.50, -1.05), (-2.80, 1.50, -1.56)], 6); u = np.linspace(0, 1, len(tc)); g = np.random.default_rng(5); T(tc[::4], [.075, .10, .13, .15, .13, .09, .05][:len(tc[::4])], k=.03)
    for i in range(20):
        a = i * 2.39996; rr = .70 + .30 * (i % 3) / 2; e = g.uniform(.80, 1.02); f = np.minimum(u * e, 1); c = np.stack([np.interp(f, u, tc[:, k]) for k in range(3)], 1); W_ = np.interp(f, [0, .25, .6, .85, 1], [.05, .11, .16, .18, .15]) * rr; b_ = a + .35 * np.sin(9 * f); T(c + np.stack([np.cos(b_) * W_ + .045 * np.sin(13 * f + .4 * np.cos(a)) * f ** .5, np.sin(b_) * W_ * .85 + .04 * np.cos(13 * f + .4 * np.sin(a)) * f ** .5, 0 * f], 1), np.interp(f, [0, .2, .7, 1], [.028, .044, .042, .010]), k=.008)
    # Triumph (his own coordinates lie 0.15 m east of where he stands)
    F.lo[0] += .15; F.ax[0] = F.ax[0] + np.float32(.15)
    plumage(F, [(-2.25, -1.50, 1.05), (-2.10, -1.57, 1.38), (-1.95, -1.59, 1.62), (-1.84, -1.57, 1.84), (-1.75, -1.50, 2.04)], [(-1.97, -1.22, 1.0), (-1.84, -1.15, 1.32), (-1.72, -1.17, 1.60), (-1.65, -1.22, 1.84), (-1.67, -1.38, 2.03)], (-.72, .55, .35), FEATHERS, seed=3)      # its broad side faces west, behind his head (71); from the south one sees its edge (22)
    plumage(F, [(-2.62, -1.14, .92), (-2.74, -1.05, 1.12), (-2.90, -1.01, 1.06), (-3.03, -.98, .78), (-3.05, -.97, .35)], [(-2.66, -1.16, .80), (-2.68, -1.12, .72), (-2.72, -1.08, .50), (-2.80, -1.03, .30), (-2.92, -1.0, .12)], (-.45, -1, .1), FEATHERS, seed=4, edge=(.045, .02))
    sq = lambda f, u: (np.asarray(f, float) - np.asarray(u, float) * np.dot(f, u) / np.dot(u, u), u)      # front at right angles to up
    M, b, W = posed('male', 1.80, (-2.46, -1.46, -.20), (sq((-.42, -1, 0), (-.03, .02, 1)), sq((-.58, -.90, 0), (-.05, -.10, 1)), sq((-.72, -.72, 0), (-.03, -.12, 1)), sq((-.95, -.45, 0), (-.05, -.42, 1)), sq((-1, -.02, .30), (.30, -.10, 1))),
        {-1: (((-2.72, -1.32, .78), (-2.90, -1.14, .58), (-3.22, -1.06, .56), (-3.40, -1.0, .60)), (.1, .2, -1), (1.2, 1.4, .9)), 1: (((-2.25, -1.74, .68), (-1.99, -1.62, .28), (-2.14, -1.76, .02), (-2.22, -1.82, -.12)), (-.8, .3, .1), (.9, 1.2, .8))},
        {-1: ((-2.62, -1.46, -.25), (-2.76, -1.66, -.84), (-2.86, -1.28, -1.48), (-2.92, -1.46, -1.55)), 1: ((-2.34, -1.50, -.25), (-2.44, -1.71, -.80), (-2.38, -1.56, -1.47), (-2.29, -1.86, -1.55))}, MAN, (('upper', 1.16), ('fore', 1.10), ('thigh', 1.09), ('shin', 1.20), ('spine', 1.08), ('chest', 1.08)))
    put(F, M); H, R, s = hair(F, b, W, 31, 70, .028); eyes(F, b, W); D = lambda *p: R @ A(*p)
    for i, a in enumerate(np.linspace(-2.7, 2.7, 26)): p0, t = H((.090 * np.sin(a), .085 - .108 * np.cos(a), .094 + .010 * (i % 2))), D(np.cos(a) * (-1 if a > 0 else 1), .3, .15 + .5 * (i % 2)); o = D(np.sin(a), -np.cos(a), .5); T([p0 - t * .03, p0 + t * .045 + o * .016, p0 + t * .10 + o * (.008 + .010 * (i % 3))], [.012, .036, .005], [.009, .013, .004], o, .006)      # wreath of big leaves that stand off the curls
    cloth(F, [[(-2.40, -1.62, 1.36), (-2.38, -1.60, 1.30), (-2.38, -1.58, 1.20)], [(-2.16, -1.52, 1.49), (-2.16, -1.55, 1.35), (-2.16, -1.54, 1.20)], [(-1.95, -1.38, 1.46), (-1.99, -1.46, 1.29), (-2.02, -1.52, 1.10)], [(-1.75, -1.32, 1.29), (-1.82, -1.42, 1.12), (-1.90, -1.49, .97)], [(-1.64, -1.30, 1.0), (-1.75, -1.42, .88), (-1.88, -1.51, .78)], [(-1.88, -1.42, .62), (-1.94, -1.48, .58), (-2.02, -1.54, .56)]], .015,
        lines=[(.12, .15, .045, .11, 0), (.38, .30, .045, .10, .1), (.62, .66, .05, .10, 0), (.86, .84, .04, .10, .15)], seed=8, ripple=.015, crush=.014, creases=12, n=26)      # scarf blown from the wreath in a wide arch behind his head
    cloth(F, [[(-2.40, -1.62, 1.35), (-2.40, -1.58, 1.25), (-2.42, -1.54, 1.12)], [(-2.34, -1.42, 1.42), (-2.37, -1.41, 1.28), (-2.40, -1.40, 1.08)], [(-2.25, -1.25, 1.41), (-2.31, -1.27, 1.27), (-2.36, -1.30, 1.02)], [(-2.12, -1.14, 1.28), (-2.18, -1.17, 1.10), (-2.26, -1.22, .92)]], .015, flip=-1,
        lines=[(.10, .12, .05, .12, 0), (.36, .34, .045, .11, .05), (.62, .60, .045, .11, 0), (.88, .86, .04, .11, .1)], seed=18, crush=.012, creases=8, n=22)      # its inner half, spread between head and wing (71)
    c = lambda z, y=0., x=0.: A(-2.45 + x, -1.46 + y, z); T([c(.02), c(-.22)], [.28, .31], [.21, .24], (0, 1, 0), .05)
    drape(F, [(.05, -2.47, -1.42, .28, .20, .0), (-.30, -2.50, -1.38, .33, .24, .0), (-.70, -2.54, -1.34, .34, .26, .0), (-1.10, -2.56, -1.32, .33, .28, .0), (-1.58, -2.56, -1.30, .38, .30, .0)], 3.0, m=9, n=16, lift=(.10, .62, 2.), seed=9, sway=.05, th=.016, hem=.010, folds=9, amp=.05, width=.035, crush=.012, creases=12)      # the skirt behind his legs
    cols = [[(-2.32, -1.62, .0), (-2.36, -1.80, -.22), (-2.44, -1.87, -.44), (-2.66, -1.80, -.78), (-2.78, -1.66, -1.08), (-2.86, -1.58, -1.24)], [(-2.44, -1.64, .0), (-2.52, -1.79, -.20), (-2.66, -1.83, -.42), (-2.83, -1.74, -.74), (-2.95, -1.62, -1.04), (-2.99, -1.53, -1.23)], [(-2.58, -1.60, .0), (-2.70, -1.70, -.20), (-2.84, -1.71, -.42), (-2.95, -1.61, -.72), (-2.99, -1.50, -.98), (-2.96, -1.42, -1.18)],
        [(-2.70, -1.48, .0), (-2.84, -1.54, -.20), (-2.93, -1.52, -.42), (-2.96, -1.42, -.72), (-2.91, -1.32, -.98), (-2.86, -1.28, -1.16)], [(-2.74, -1.32, .0), (-2.84, -1.34, -.20), (-2.87, -1.30, -.42), (-2.84, -1.20, -.70), (-2.78, -1.12, -.95), (-2.73, -1.10, -1.12)], [(-2.68, -1.20, .0), (-2.70, -1.14, -.20), (-2.72, -1.08, -.42), (-2.68, -.99, -.70), (-2.60, -.95, -.95), (-2.56, -.95, -1.10)]]
    cloth(F, list(zip(*cols)), .016, flip=1, n=26, seed=9, sway=.05, hem=.010, crush=.010, creases=10, ripple=.010,
        lines=[(.04, .08, .040, .07, .05), (.08, .27, .055, .085, .0), (.15, .36, -.022, .055, .05), (.20, .47, .055, .085, .0), (.30, .58, -.022, .055, .05), (.36, .67, .050, .085, .05), (.52, .77, -.020, .055, .1), (.60, .86, .045, .08, .05), (.82, .95, .035, .07, .1)])      # its front: broad folds sweep from his left hip across to the right ankle and leave the forward leg free (photos 22, 71)
    cloth(F, [[(-2.66, -1.40, -.62), (-2.40, -1.41, -.60), (-2.16, -1.36, -.62)], [(-2.70, -1.42, -1.05), (-2.40, -1.40, -1.05), (-2.02, -1.36, -1.10)], [(-2.74, -1.46, -1.58), (-2.36, -1.42, -1.58), (-1.76, -1.38, -1.56)]], .014, lines=[(.15, .12, .05, .09, 0), (.40, .36, .05, .08, .1), (.65, .62, .05, .09, 0), (.88, .88, .05, .09, .1)], seed=15, crush=.015, k=.02, n=22)      # it trails on the rock behind the bare leg
    f_, l_ = unit(A(-.70, -.72, 0)), unit(A(.72, -.70, 0)); rows = []      # cloth from the right shoulder across chest and belly
    for a, z0, z1, o in ((-2.2, .78, .06, .03), (-1.3, .88, .03, .03), (-.7, .74, .0, .035), (-.1, .56, -.03, .045), (.5, .48, -.04, .055), (1.1, .44, -.04, .055), (1.7, .42, -.04, .04)):
        v = l_ * np.sin(a) + f_ * np.cos(a); cz = lambda z: A(np.interp(z, (-.1, .7), (-2.46, -2.48)), np.interp(z, (-.1, .7), (-1.46, -1.53)), z); q = np.array([cz(z) + v * .50 for z in np.linspace(z0, z1, 6)]); h = march(F, q, -v); d = np.linalg.norm(h - q, axis=1); rows.append(np.where((d > 0)[:, None], h, q - v * .16) + v * o)
    cloth(F, rows, n=18, lines=[(.05, .06, .035, .05, .1), (.16, .18, .030, .045, .2), (.24, .30, .040, .05, .3), (.34, .44, -.018, .035, .2), (.42, .52, .032, .05, .15), (.52, .64, -.016, .035, .2), (.60, .72, .030, .05, .1), (.74, .84, .026, .05, .15), (.92, .95, .03, .05, .0)], seed=10, sway=.06, th=.015, k=.008, crush=.012, creases=20); T(np.array([q[0] for q in rows]), .020, k=.012); T(np.array([q[-1] for q in rows]), .024, k=.03)
    cloth(F, [[(-2.72, -1.28, .90), (-2.76, -1.44, .85), (-2.74, -1.55, .70)], [(-2.88, -1.12, .80), (-2.92, -1.30, .77), (-2.90, -1.40, .58)], [(-3.02, -1.02, .71), (-3.06, -1.20, .64), (-3.00, -1.26, .46)], [(-3.05, -1.0, .52), (-3.07, -1.15, .37), (-2.98, -1.21, .31)], [(-2.92, -1.02, .42), (-2.90, -1.15, .29), (-2.83, -1.23, .29)]], .015, folds=5, amp=.05, width=.09, seed=12, start=.1, ripple=.02, crush=.02, n=22)      # wide sleeve pushed up in a roll on the outstretched arm
    pa = [(-2.31, -1.83, -.44), (-2.22, -1.84, -.10), (-2.08, -1.85, .35), (-1.95, -1.83, .80), (-1.84, -1.79, 1.10)]; T(pa, [.03, .035, .03, .025, .01], k=.01); q = spline(pa, 5); g = np.random.default_rng(17)
    for i in range(8, len(q) - 1):      # palm branch: broad uneven leaves close to the stem
        u = unit(q[i + 1] - q[i])
        for d in (1, -1): quill(F, q[i], q[i] + unit(u + A(d * g.uniform(.12, .34), -.10 * g.uniform(-.5, 1.4), 0)) * g.uniform(.28, .42), .060, (.15 + .35 * d, -1, .1), bend=d * g.uniform(-.06, .14), t=.013, barbs=1)
    hd = W(b.to('middle1R', b.bones['middle1R'][1])); r0 = P(1.02, -.08, -.14) + A(.15, 0, 0); q = F.hug([(-3.36, -1.02, .27), (-3.24, -1.05, .30), (-3.10, -1.0, .32), (-2.98, -.95, .28)], .012); T([r0, (r0 + hd) / 2 + A(-.03, 0, -.05), hd, hd + A(.0, .0, -.12), *q], .018, .010, X, .006)      # the rein: from the bit through his hand and down along the chest
    F.lo[0] -= .15; F.ax[0] = F.ax[0] - np.float32(.15)
    # fallen man under the hoofs: on one knee, a forearm on the ground, the other arm pushed back against the horse (joints from photos 71 and 22)
    M, b, W = posed('male', 1.84, (-3.45, -.12, -.98), (((-.85, -.10, -.50), (.0, -.95, .19)), ((-.85, -.14, -.42), (.02, -.95, .28)), ((-.85, 0, -.50), (.0, -.97, .0)), ((-.30, .30, -.90), (-.50, -.80, -.10)), ((.10, -.50, -.85), (-.55, -.72, .36))),
        {1: (((-3.25, -1.02, -1.05), (-3.14, -1.33, -1.45), (-3.50, -1.16, -1.42), (-3.64, -1.09, -1.31)), (0, -.4, .8), (.5, .6, .4)), -1: (((-3.52, -.86, -.65), (-3.62, -.36, -.46), (-3.78, -.12, -.44), (-3.83, .0, -.37)), (1, 0, 0), (.35, .5, .35))},
        {1: ((-3.38, -.12, -1.05), (-3.62, -.50, -1.45), (-3.36, .02, -1.50), (-3.30, .22, -1.54)), -1: ((-3.55, -.05, -.88), (-3.80, .04, -1.26), (-3.68, .74, -1.48), (-3.70, .98, -1.55))}, dict(MAN, puff=.001), (('upper', 1.12), ('fore', 1.1), ('thigh', 1.06), ('chest', 1.05)), small_hand('R', .80))
    put(F, M); waves(F, b, W, 41, .024); eyes(F, b, W); hipcloth(F, b, W); b.bones = b.keep
    # cannon with rings, standards, trumpet
    a, z = A(-3.05, 1.18, -1.42), A(-3.76, 1.54, -1.38); d = unit(z - a); F.add(cone(a, z, .18, .215), .01); [F.add(cone(a + (z - a) * q - d * .025, a + (z - a) * q + d * .025, r_, r_, edge=.012), .008) for q, r_ in ((.35, .215), (.62, .225), (.70, .24), (.93, .275), (.99, .25))]; F.add(cone(z - d * .30, z + d * .10, .135, .135), .012, sub=True)
    flag(F, -1.94, 1.52, .42, -1.62, .22, 51, (-.02, 0), .56); flag(F, -2.42, 1.22, .36, -1.62, .19, 52, (-.02, .16), .60, -1.2); a = A(-2.46, 1.15, .22); T([a - A(0, 0, .30), a], [.04, .05]); F.add(cone(a - A(0, 0, .02), a + A(0, 0, .13), .05, .075), .02); F.add(cone(a + A(0, 0, .12), a + A(-.005, 0, .22), .075, .15), .02); F.add(cone(a + A(0, 0, .15), a + A(-.005, 0, .28), .05, .15), .008, sub=True); return F
