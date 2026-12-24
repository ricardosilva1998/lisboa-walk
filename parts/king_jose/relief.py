# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The low relief on the round north end (royal generosity raising Lisbon): figures posed in a flat space (x = right for the viewer, y = into the wall, z = height), then squashed and bent onto the wall."""
import numpy as np
from groups import posed, put, hair, eyes, FAME, MAN
from horse import *
from cloth import *
import model, figures
DEEP = .035      # how far the foremost figure stands out of the wall

def blur(a, r):
    """Soft copy of a height map, r cells wide."""
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2); k /= k.sum(); f = lambda v: np.convolve(np.pad(v, 3 * r, 'edge'), k, 'valid'); return np.apply_along_axis(f, 1, np.apply_along_axis(f, 0, a))

class Carved:
    """The whole panel as one skin: what stands foremost at each place, pressed flat, with a fine groove along the outlines. Nothing can float or leave the frame."""
    def __init__(s, F): s.F = F
    def mesh(s):
        F = s.F; d = F.d; inn = d < 0; j = inn.argmax(1); any_ = inn.any(1); a, b = (np.take_along_axis(d, np.maximum(j - q, 0)[:, None], 1)[:, 0] for q in (1, 0)); y = F.lo[1] + F.h * (j - np.clip(b / np.minimum(b - a, -1e-9), 0, 1)); D = np.where(any_, np.maximum(-y, 0), 0)
        H = DEEP * (1 - np.exp(-D / .20)); c = lambda m: max(1, round(m / F.h)); H = H + .5 * np.clip(H - blur(H, c(.016)), -.010, .010) + .25 * np.clip(H - blur(H, c(.05)), -.02, .02); x, z = F.ax[0].astype(float), F.ax[2].astype(float)
        H = H + .16 * np.clip(D - blur(D, c(.035)), -.05, .05)      # folds and faces, which the flat pressing would lose
        for _ in range(c(.036)): H = np.maximum.reduce([H, *(np.roll(H, d, a) - .9 * F.h for a in (0, 1) for d in (1, -1))])      # no cliff steeper than a chisel leaves
        H = blur(H, 1)
        e = np.minimum(np.minimum(x - x[0], x[-1] - x)[:, None], np.minimum(z - z[0], z[-1] - z)[None]); H = (np.clip(H, -.004, DEEP) + .008) * smooth(0, .035, e) - .012 * (e < F.h * .5); X_, Z_ = np.meshgrid(x, z, indexing='ij'); n, m = H.shape; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel()
        return model.on_round(1)(np.column_stack([X_.ravel(), Z_.ravel(), H.ravel()])), np.column_stack([i, i + m, i + m + 1, i + 1])

def gown(F, x, y, top, bot, r, seed, lean=0.): c = lambda s: A(x + lean * s, y, top + (bot - top) * s); skirt(F, [(c(0), r * .8, r * .62), (c(.3), r, r * .8), (c(.65), r * 1.1, r * .9), (c(1), r * 1.25, r)], 2.6, folds=13, amp=.090, width=.026, seed=seed, start=.3, th=.012, k=.01, hem=.006)
def bodice(F, x, y, top, bot, r, seed):
    """Folds of a gown from both shoulders to the girdle, laid on the body."""
    g = np.random.default_rng(seed)
    for i in range(9):
        u = (i - 4) / 4; p = [(x + r * u * w + g.normal(0, .008), y - .10, top + (bot - top) * t) for t, w in ((.10 + .12 * (1 - abs(u)), 1.), (.45, .80), (.75, .74), (1., .80))]; q = F.hug(np.array(p, float), .002, None); near = np.linalg.norm(q - p, axis=1) < .2; q = np.where(near[:, None], q, p); F.add(tube(q, [.010, .017, .015, .010]), .018)
    F.add(tube(F.hug(np.array([(x + r * np.sin(a), y - r * .6 * np.cos(a), bot) for a in np.linspace(-1.3, 1.3, 7)]), .004, None), .020), .012)
def north(h=.006):
    F = Field((-1.44, -.72, -.155), (1.44, .10, 2.595), h); T = lambda p, w, t=None, n=(0, -1, 0), k=.012, **kw: F.add(tube(p, w, t, n), k, **kw); E = lambda c, r, k=.012, R=None, **kw: F.add(ell(c, r, R), k, **kw)
    up, fr = (0, 0, 1), (0, -1, 0); g = np.random.default_rng(2); block = lambda x0, x1, z0, z1, y, k=.006: T([(x0, .03, (z0 + z1) / 2), (x1, .03, (z0 + z1) / 2)], (z1 - z0) / 2, .03 + y, k=k)      # a block standing y out of the ground (places measured in photo 70)
    # hall: fluted column on its base and plinth, broad fluted pilaster on a ledge, square pillar, arches far away
    F.add(cone((-1.20, .02, 2.03), (-1.20, .02, 2.75), .172, .160), .004); [T([(-1.20 + .172 * np.sin(a), .02 - .172 * np.cos(a), 2.09), (-1.20 + .160 * np.sin(a), .02 - .160 * np.cos(a), 2.70)], .019, k=.004, sub=True) for a in np.linspace(-1.35, 1.35, 9)]
    for z, r in ((2.03, .200), (1.95, .180), (1.87, .215), (1.78, .200), (1.70, .185)): T([(-1.20 - r, .03, z), (-1.20, .0 - r * .8, z), (-1.20 + r, .03, z)], .036)
    F.add(cone((-1.20, .05, -.2), (-1.20, .05, 1.66), .17, .17), .01)
    block(-.70, -.14, 1.74, 2.70, .03); [T([(x, -.034, 1.80), (x, -.034, 2.70)], .015, .020, k=.004, sub=True) for x in np.arange(-.66, -.15, .048)]; block(-1.0, -.10, 1.67, 1.74, .06); block(-1.0, -.12, 1.55, 1.67, .035)
    block(.21, .42, 1.2, 2.36, .045); block(.24, .39, 1.3, 2.34, .055); block(.17, .46, 2.36, 2.42, .065); block(.19, .44, 2.42, 2.46, .05); block(-.02, .15, 1.5, 2.70, .015)
    block(.55, 1.44, 1.50, 1.98, .012); block(.55, 1.44, 1.98, 2.02, .022); [(T([(x, -.02, 1.45), (x, -.02, 1.78)], .055, .03, k=.004, sub=True), T([(x + .075, -.02, 1.45), (x + .075, -.02, 1.95)], .012, .015)) for x in np.arange(.62, 1.44, .15)]; T([(.86, .0, 2.02), (.94, -.01, 2.13), (1.06, -.015, 2.17), (1.18, -.01, 2.13), (1.26, .0, 2.02)], .022, .02)
    # steps from wall to wall, and the ground they stand on
    for x0, x1, z, y in ((-1.44, 1.44, .46, .035), (-.60, 1.44, .34, .075), (-.60, .25, .25, .11), (.22, .80, .17, .16), (.76, 1.44, .10, .19)): block(x0, x1, -.2, z, y)
    T([(-1.44, -.10, -.14), (-.6, -.17, -.11), (.1, -.19, -.10), (1.44, -.17, -.13)], .06, .10, k=.04)
    cloth(F, [[(-1.10, -.06, 2.66), (-.85, -.10, 2.70), (-.45, -.09, 2.72), (-.02, -.04, 2.72)], [(-1.08, -.13, 2.52), (-.86, -.18, 2.44), (-.52, -.14, 2.50), (-.10, -.05, 2.66)], [(-1.04, -.12, 2.36), (-.86, -.16, 2.22), (-.62, -.12, 2.28), (-.22, -.04, 2.55)]], .02, folds=7, amp=.07, width=.06, seed=1)
    for q in range(4): T([(-1.08, -.13, 2.60 - .05 * q), (-.86, -.17, 2.50 - .075 * q), (-.55, -.14, 2.52 - .055 * q), (-.14, -.05, 2.66 - .03 * q)], .016, k=.02)
    # the queen: crown, one arm stretched to the kneeling city, the other lowered
    M, b, W = posed('female', .98, (.0, -.13, 1.32), ((fr, (.04, .04, 1)), (fr, (.02, 0, 1)), ((.15, -1, 0), (-.02, .04, 1)), ((.3, -1, 0), (.02, 0, 1)), ((.55, -.8, -.12), (.06, 0, 1))),
        {1: (((.17, -.13, 1.78), (.34, -.15, 1.74), (.55, -.22, 1.92), (.66, -.22, 1.94)), (0, -.3, -1), (.2, .2, .2)), -1: (((-.15, -.13, 1.78), (-.14, -.24, 1.50), (.10, -.30, 1.44), (.18, -.30, 1.38)), (0, .3, -1), (.4, .4, .3))}, {1: ((.1, -.13, 1.3), (.12, -.24, .95), (.10, -.10, .56), (.12, -.25, .54)), -1: ((-.1, -.13, 1.3), (-.10, -.22, .94), (-.12, -.12, .56), (-.14, -.26, .54))}, FAME, (), lambda q: q.soften(.8))
    put(F, M); H, R, s = hair(F, b, W, 3, 30, .03, .6); [T([H((.07 * np.sin(a), .07 - .07 * np.cos(a), .115)), H((.09 * np.sin(a), .07 - .09 * np.cos(a), .175))], [.022, .008], .012, R @ A(np.sin(a), -np.cos(a), 0)) for a in np.linspace(-1.6, 1.6, 5)]
    F.add(tube([(0, -.13, 1.75), (0, -.14, 1.55), (.0, -.14, 1.34)], [.185, .165, .19], [.125, .12, .13], (0, 1, 0)), .02); gown(F, .0, -.12, 1.48, .52, .21, 4); bodice(F, 0, -.12, 1.80, 1.36, .19, 1); cloth(F, [[(-.22, -.14, 1.74), (-.26, -.08, 1.72)], [(-.30, -.16, 1.2), (-.42, -.04, 1.2)], [(-.30, -.14, .60), (-.50, -.03, .62)]], .015, folds=3, amp=.05, width=.14, seed=6)
    # helmeted figure with a staff at the left, one half hidden behind it
    def stand(sex, x, z0, sc, seed, face, armsd, turn=0., y=-.13):
        M, b, W = posed(sex, sc, (x, y, z0 + .85 * sc), (((turn, -1, 0), up), ((turn, -1, 0), up), ((turn * 1.1, -1, 0), (.02, .05, 1)), ((turn * 1.3, -1, 0), up), ((turn * 1.8, -.8, .05), up)), armsd, {1: ((x + .1, y, z0 + .8), (x + .12, y - .14, z0 + .45 * sc), (x + .12, y + .02, z0 + .08), (x + .15, y - .12, z0 + .05)), -1: ((x - .1, y, z0 + .8), (x - .12, y - .10, z0 + .45 * sc), (x - .13, y - .02, z0 + .08), (x - .2, y - .14, z0 + .05))}, face, (), (lambda q: q.soften(.8)) if sex == 'female' else None)
        put(F, M); hd = hair(F, b, W, seed, 36, .032, .9); F.add(tube([(x, y, z0 + 1.30 * sc), (x, y, z0 + .95 * sc)], [.18 * sc, .19 * sc], [.12 * sc, .13 * sc], (0, 1, 0)), .02); gown(F, x, y, z0 + 1.02 * sc, z0 + .10, .20 * sc, seed + 1); bodice(F, x, y, z0 + 1.38 * sc, z0 + .98 * sc, .19 * sc, seed); return hd
    H, R, s = stand('male', -.93, -.12, 1.0, 11, MAN, {1: (((-.76, -.12, 1.20), (-.62, -.2, 1.02), (-.60, -.30, 1.22), (-.60, -.32, 1.30)), (-1, 0, 0), (1.2, 1.4, .8)), -1: (((-1.1, -.12, 1.20), (-1.2, -.16, .95), (-1.12, -.24, .72), (-1.1, -.26, .62)), (1, 0, 0), (.6, .6, .4))}, .6)
    F.add(ell(H((0, .08, .085)), (.115, .135, .10), R), .02); T([H((0, -.04, .14)), H((0, .08, .235)), H((0, .22, .16)), H((0, .25, .02))], [.03, .05, .05, .02], .02, R @ A(1, 0, 0)); T([(-.40, -.34, .55), (-.86, -.30, 2.06)], .017); T([(-.855, -.30, 2.04), (-.885, -.30, 2.14), (-.925, -.30, 2.30)], [.025, .060, .006], .03)
    # sitting and kneeling people: the city in the queen's reach, builders with a plan, children on the left
    def sit(sex, x, z, sc, d, seed, reach, y=-.14, lean=.25):
        o = lambda dx, dy, dz: (x + d * dx * sc, y + dy * sc, z + dz * sc); f = (d * .85, -.75, 0); L, Rr = (1, -1)
        M, b, W = posed(sex, sc, o(0, 0, 0), ((f, (d * .1, 0, 1)), (f, (d * lean, 0, 1)), (f, (d * lean * 1.2, 0, 1)), ((d, -.6, .1), (d * lean, 0, 1)), ((d, -.55, .25), (d * .1, 0, 1))), {L: (o(.12, -.1, .45), o(.32, -.16, .28), o(*reach), o(reach[0] + .12, reach[1], reach[2] + .06)), Rr: (o(.02, -.12, .45), o(.12, -.26, .22), o(reach[0] - .06, reach[1] - .06, reach[2] - .14), o(reach[0] + .06, reach[1] - .06, reach[2] - .12))} and
            {L: ((o(.12, -.1, .45), o(.32, -.16, .28), o(*reach), o(reach[0] + .12, reach[1], reach[2] + .06)), (0, .2, -1), (.3, .4, .3)), Rr: ((o(.02, -.12, .45), o(.12, -.26, .22), o(reach[0] - .06, reach[1] - .06, reach[2] - .14), o(reach[0] + .06, reach[1] - .06, reach[2] - .12)), (0, .2, -1), (.3, .4, .3))},
            {L: (o(.05, 0, 0), o(.42, -.05, .10), o(.36, -.02, -.32), o(.50, -.06, -.34)), Rr: (o(0, -.05, 0), o(.36, -.16, .0), o(.22, -.14, -.36), o(.36, -.2, -.38))}, FAME if sex == 'female' else MAN, (), (lambda q: q.soften(.8)) if sex == 'female' else None)
        put(F, M); hair(F, b, W, seed, 36, .034, 1.); F.add(tube([o(.0, 0, .02), o(.06, -.01, .25), o(.10, -.01, .40)], [.17 * sc, .16 * sc, .17 * sc], .125 * sc, (0, 1, 0)), .03)
        cloth(F, [[o(-.12, -.12, .12), o(.10, -.20, .16), o(.30, -.22, .16), o(.46, -.14, .16)], [o(-.18, -.16, -.10), o(.10, -.26, -.06), o(.32, -.28, -.04), o(.50, -.18, -.02)], [o(-.26, -.14, -.40), o(.04, -.22, -.33), o(.24, -.24, -.41), o(.44, -.16, -.24)]], .014, folds=9, amp=.075, width=.05, seed=seed + 3, hem=.008, sway=.10, ripple=.04); q = o(.06, 0, 0); bodice(F, q[0], y, z + .50 * sc, z + .10 * sc, .16 * sc, seed)
    # right: two who come up behind, one bowing towards the queen, the city crouching at her feet, the builder with his plan
    arms_ = lambda x, z, s_: {1: (((x + .12 * s_, -.08, z + 1.28 * s_), (x + .28 * s_, -.1, z + 1.05 * s_), (x + .20 * s_, -.18, z + 1.30 * s_), (x + .18 * s_, -.2, z + 1.40 * s_)), (-1, 0, 0), (1.2, 1.3, .8)), -1: (((x - .12 * s_, -.08, z + 1.28 * s_), (x - .28 * s_, -.12, z + 1.08 * s_), (x - .42 * s_, -.2, z + 1.24 * s_), (x - .48 * s_, -.22, z + 1.28 * s_)), (0, -.3, -1), (.3, .3, .3))}
    stand('male', 1.08, .50, .80, 31, MAN, arms_(1.08, .50, .80), -.5, -.05); stand('female', .86, .46, .76, 32, FAME, arms_(.86, .46, .76), -.7, -.11); T([(1.30, -.12, .3), (1.28, -.12, 1.98)], .020); block(1.24, 1.36, 1.0, 1.98, .05)
    sit('female', .56, .92, .74, -1, 21, (.30, -.10, .40), y=-.10); sit('female', .36, .50, .62, -1, 26, (.34, -.10, .30), y=-.40, lean=.35); sit('male', .90, .42, .92, -1, 22, (.40, -.16, .10), y=-.32); T([(.55, -.52, .24), (.80, -.55, .27), (1.02, -.52, .30)], [.10, .11, .10], .012, (0, -.75, .65))      # his plan
    # left: a child with flowers and a small one beside the queen, one more head behind, the kneeling man with the shield
    stand('female', -.40, .52, .60, 24, FAME, arms_(-.40, .52, .60), .5, -.10); stand('female', -.62, .58, .58, 28, FAME, arms_(-.62, .58, .58), .3, -.03); stand('female', -.20, .50, .52, 27, FAME, arms_(-.20, .50, .52), .3, -.22); [figures_rose(F, g.normal(-.19, .06), g.normal(1.05, .09), g) for _ in range(14)]
    sit('male', -.84, .28, .92, 1, 25, (.40, -.16, .02), y=-.36, lean=.22)
    sh = A(-.52, -.54, .245); n = unit(A(.25, -1, .15)); e = unit(np.cross((.28, 0, 1), n)); u = np.cross(n, e); R = np.stack([e, n, u], 1); E(sh, (.215, .06, .36), .01, R); T([sh + n * .035 + e * .20 * np.cos(a) + u * .345 * np.sin(a) for a in np.linspace(0, 2 * np.pi, 25)], .016)
    T([(-.40, -.22, .16), (-.18, -.24, .06), (-.04, -.24, .0)], [.075, .055, .04], k=.03); T([(-.06, -.24, .0), (.06, -.26, -.03)], [.04, .02], k=.02)      # his foot stretched out below the shield
    return Carved(F)

def figures_rose(F, x, z, g): a = g.uniform(0, 6.3); c = A(x, -.34, z); F.add(ell(c, .028), .006); [F.add(ell(c + A(np.cos(a + q) * .035, .005, np.sin(a + q) * .035), (.024, .018, .024)), .006) for q in np.arange(5) * 1.2566]

def bust(h=.008):
    """Bronze oval under the arms: the Marquis of Pombal, measured in photo 21: long parted wig, buttoned coat, cloak drawn across, curtain behind him at the left."""
    F = Field((-.60, -3.10, -.02), (.60, -2.45, 1.22), h); fr = figures.front; T = lambda p, w, t=None, n=(0, -1, 0), k=.012, **kw: F.add(tube(p, w, t, n), k, **kw); P = lambda u, v, d: tuple(fr(u, v, d)); a = np.linspace(-.5, .5, 9); up = (0, .02, 1); g = np.random.default_rng(3)
    F.add(tube([fr(u, .62, -.005) for u in a], [max(.02, .58 * np.sqrt(max(0, 1 - (u / .52) ** 2))) for u in a], .025, [figures.out(u) for u in a]), .01)
    cloth(F, [[P(-.34, .99, .02), P(-.18, 1.09, .03), P(.06, 1.13, .035), P(.24, 1.04, .03)], [P(-.43, .82, .04), P(-.34, .87, .055), P(-.17, .93, .06), P(.06, .99, .035)], [P(-.48, .56, .04), P(-.42, .58, .06), P(-.35, .62, .065), P(-.25, .70, .04)], [P(-.47, .28, .03), P(-.43, .28, .05), P(-.38, .30, .05), P(-.33, .34, .03)]], .014, lines=[(.10, .10, .04, .045, 0), (.30, .28, .05, .05, 0), (.50, .48, .05, .045, 0), (.70, .68, .05, .05, 0), (.90, .90, .035, .04, 0)], seed=3, crush=.012, hem=.006)      # curtain drawn up at the top, falling at the left
    M, b, W = posed('male', 1.95, (.0, -2.60, -.62), (((-.1, -1, 0), up), ((-.12, -1, .03), up), ((-.10, -1, .05), up), ((.12, -1, -.02), up), ((.38, -1, -.05), up)), {1: (((.42, -2.60, .42), (.62, -2.66, -.05), (.30, -2.70, -.35), (.15, -2.70, -.40)), (0, .5, -1), (.5, .5, .4)), -1: (((-.42, -2.60, .42), (-.62, -2.66, -.05), (-.55, -2.60, -.50), (-.52, -2.60, -.65)), (0, .5, -1), (.5, .5, .4))},
        {1: ((.2, -2.6, -.7), (.2, -2.6, -1.5), (.2, -2.5, -2.2), (.2, -2.6, -2.3)), -1: ((-.2, -2.6, -.7), (-.2, -2.6, -1.5), (-.2, -2.5, -2.2), (-.2, -2.6, -2.3))}, dict(MAN), (('spine', 1.0), ('chest', 1.0)))
    R = b.rot_of('head'); H = lambda q: W(b.to('head', b.eye + A(*q))); e = H((0, 0, 0)); M = [(np.asarray(v) + A(.0, -2.770 - e[1], .800 - e[2]), f) for v, f in M]; o = A(.0, -2.770 - e[1], .800 - e[2]); H0 = H; H = lambda q: H0(q) + o
    put(F, M); k = 1.65
    T([(.0, -2.62, .50), (.0, -2.64, .30), (.0, -2.62, .0)], [.35, .43, .41], [.155, .235, .25], (0, 1, 0), .02)      # coat
    F.add(ell(H((0, .10, .045)), tuple(k * q for q in (.092, .115, .100)), R), .02); F.add(ell(H((0, .062, .058)), tuple(k * q for q in (.090, .092, .066)), R), .02)
    for d in (1, -1):      # the wig: from the parting round the temples, close to the cheeks, then waves that end in curls on the shoulders
        for i in range(12):
            f = i / 11; y = -.018 + .115 * f; up_ = .016 * np.sin(2.6 * f); r_ = [H((d * x, y + dy, z)) for x, dy, z in ((.003, 0, .090 + up_), (.026, .002, .096 + up_), (.056, .010, .076 + up_), (.070 + .014 * f, .020, .036), (.073 + .020 * f, .022, -.008), (.072 + .024 * f, .020, -.050))]; r3 = r_[-1] + A(d * (.010 + .04 * f), -.012, -.075); r4 = r3 + A(d * (.008 + .04 * f), -.012, -.07 - .03 * (i % 3))
            q = spline(r_ + [r3, r4], 7); s = np.linspace(0, 1, len(q)); q = q + (A(d * .016, -.014, 0) * np.sin(s * 34 + i * 1.9)[:, None]) * smooth(.28, .6, s)[:, None]; T(q, (.011 + .009 * smooth(.05, .7, s)) * (1.15 if i % 2 else .85), k=.003)
        lo = H((d * .088, .02, -.07)); curls(F, [lo + A(d * g.uniform(-.01, .09), g.uniform(-.04, .02), g.uniform(-.17, -.01)) for _ in range(12)], .032, 5 + d, thick=.40)
    T([(.025, -2.80, .57), (.03, -2.835, .53)], [.05, .04], .03, k=.015); [T([(.03 + .010 * i, -2.845, .55), (.03 + .022 * i, -2.868, .49), (.03 + .030 * i, -2.870, .42 + .008 * abs(i))], [.010, .016, .018], .012, k=.004) for i in (-2, -1, 0, 1, 2)]      # lace at the neck, falling in folds
    at = lambda u, v, d=.004: F.hug(np.array([(u, -2.90, v)]), d, None)[0]
    for u in (.03, .10): T([at(u, .47), at(u + .005, .36), at(u - .01, .24), at(u - .03, .14)], [.010, .012, .012, .010], .008, k=.005)
    for i in range(6): v = .45 - .055 * i; [F.add(ell(at(x - .004 * i, v), .014), .003) for x in (.115, -.02)]
    for u0, u1 in ((-.20, -.10), (-.13, -.07), (-.27, -.17)): T([at(u0, .46, .0), at((u0 + u1) / 2 - .015, .33, .002), at(u1, .20, .0)], [.006, .016, .008], .012, k=.02)      # coat pulled into folds over the chest
    # cloak: off his right shoulder, across the belly, up again over the left arm; lapel; hand in the folds
    L_ = lambda rows, **kw: cloth(F, [[at(*q) for q in w] for w in rows], .016, hem=.006, k=.010, crush=.010, **kw)
    L_([[(-.24, .52, .012), (-.30, .47, .02), (-.36, .40, .012)], [(-.25, .34, .02), (-.33, .30, .04), (-.41, .26, .02)], [(-.12, .19, .02), (-.20, .13, .05), (-.30, .08, .02)], [(.08, .13, .02), (.05, .06, .05), (.0, .0, .02)], [(.27, .17, .02), (.29, .11, .04), (.28, .05, .02)]], lines=[(.12, .15, .05, .06, 0), (.38, .36, .06, .06, 0), (.62, .66, .06, .05, 0), (.86, .84, .04, .05, 0)], seed=5)
    L_([[(.10, .57, .010), (.17, .56, .02), (.25, .50, .010)], [(.15, .43, .02), (.25, .41, .04), (.36, .36, .02)], [(.18, .28, .02), (.29, .26, .045), (.40, .22, .02)], [(.20, .14, .02), (.29, .12, .04), (.37, .10, .02)]], lines=[(.10, .14, .04, .05, 0), (.36, .34, .05, .06, 0), (.60, .64, .05, .05, 0), (.86, .84, .04, .05, 0)], seed=6)
    F.add(ell(at(.17, .19, .015), (.050, .030, .038)), .02); [T([at(.16, .205 - .021 * i, .035), at(.11, .20 - .021 * i, .035), at(.085, .185 - .020 * i, .015)], [.013, .012, .008], k=.006) for i in range(4)]
    k = (((F.ax[0][:, None] / .49) ** 2 + ((F.ax[2][None] - .62) / .565) ** 2) - 1) * .25; F.d = np.maximum(F.d, k[:, None, :].astype('f4'))      # nothing outside the oval
    return F
