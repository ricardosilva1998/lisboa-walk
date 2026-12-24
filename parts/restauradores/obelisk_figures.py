# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The sculpted pieces of the obelisk as distance fields: Victory (north) and the Genius of Independence (south), bronze; the trophy of arms (east, west) and the corner carving, stone.
Body, cloth and feathers come from ../king_jose (people, cloth, groups), light mesh and sheets from its sculpt.py. A piece looks towards -y, x to the viewer's right, z above 9.66; OUT = distance of its y = 0 from the axis.
Poses read from photos 156, 117, 190 and 49 (measured through the solved cameras). Clay picture in seconds: <Blender's python> obelisk_figures.py <piece> <out.jpg> [turn] [tilt] [size x y z]"""
import importlib.util, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; KING = HERE.parent / 'king_jose'; sys.path.append(str(KING)); sys.dont_write_bytecode = True
import groups as G
from groups import A, Field, cloth, cone, curls, ell, quill, sdf, skirt, smooth, spline, strap, tube, unit, wing, wrap
ZERO = 9.66; OUT = dict(victory=2.5, genius=2.5, trophy=2.4, corner=4.3)
SIZE = dict(victory=(.010, 16500, 1024), genius=(.010, 18500, 1024), trophy=(.009, 8000, 1024), corner=(.009, 3800, 1024))      # fine cell, triangles, sheet
FACE = dict(nose=.95, big=1.04, bridge=.08, jaww=1.04, cheek=.002, socket=.003, brow=.003, chin=.002)

def tools(F): return (lambda p, w, t=None, n=None, k=.02, **kw: F.add(tube(p, w, t, n, 6), k, **kw)), (lambda c, r, k=.02, R=None, **kw: F.add(ell(c, r, R), k, **kw))
def plate(F, x0, x1, y0, y1, z0, z1): block(F, (x0, y0, z0), (x1, y1, z1), .012)
def block(F, a, b, k=.01, R=None, c=None, edge=.012):
    """Box between two corners; with R it is turned about c."""
    a, b = A(*a), A(*b); m, h = (a + b) / 2, (b - a) / 2 - edge; R = np.eye(3) if R is None else R; m = m if c is None else A(*c); e = np.abs(R * (h + edge)).sum(1) + .02
    def fn(X, Y, Z):
        q = [np.abs((X - m[0]) * R[0, i] + (Y - m[1]) * R[1, i] + (Z - m[2]) * R[2, i]) - h[i] for i in range(3)]; return (np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - edge).astype('f4')
    F.add((m - e, m + e, fn), k)
def ring(T, c, R, r, w, a0=0., a1=math.tau, n=25, **kw): T([A(*c) + R @ A(r[0] * math.cos(a), 0, r[1] * math.sin(a)) for a in np.linspace(a0, a1, n)], w, **kw)
def chain(T, p, size=.055, r=.013):
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for i, q in enumerate(np.arange(0, s[-1], size * 1.45)):
        c = A(*[np.interp(q, s, p[:, j]) for j in range(3)]); d = unit(A(*[np.interp(q + .02, s, p[:, j]) - np.interp(q - .02, s, p[:, j]) for j in range(3)])); e = unit(np.cross(d, (0, 1, 0) if i % 2 else (.8, .6, 0))); T([c + d * size * math.cos(a) + e * size * .62 * math.sin(a) for a in np.linspace(0, math.tau, 13)], r, k=.004)
def laurel(F, c, R, r, n=34, size=.12, k=.006, two=True, up=.02):
    """Wreath: a rope with leaves on both sides; R's first and last column span it, the middle one is its axis."""
    T, _ = tools(F); at = lambda a, e, h=0.: A(*c) + R @ A((r + e) * math.sin(a), h, -(r + e) * math.cos(a)); T([at(a, 0) for a in np.linspace(0, math.tau, 33)], size * .22, k=.01)
    for i in range(n):
        a = math.pi * (i + .5) / n
        for s in ((1, -1) if two else (1,)):
            for e, h in ((.5, -.2), (-.5, -.2), (0, -.55), (.1, .5)): b = s * a; p = at(b, e * size * .15, h * size * .3); q = at(b + s * size * .9 / r, e * size * .85, h * size * .55 - up * (i % 2)); quill(F, p, q, size * .17, R @ A(.2 * e, -1, 0), t=.007, k=k, barbs=1)

def pinion(F, root, wrist, tip, w=.105, seed=0, low=(0, 0, -1), n=19):
    """Spread wing of an academic bronze: long blades shingled over each other from the tip to the body, two rows of short ones, scales along the arm."""
    T, E = tools(F); r = np.random.default_rng(seed); root, wrist, tip = (A(*p) for p in (root, wrist, tip)); d = tip - wrist; L = np.linalg.norm(d); d /= L; lo = unit(A(*low)); nr = A(0, -1, 0)
    for lay, (k, ln, wd) in enumerate(((n, 1., 1.), (n + 3, .50, .72), (n + 5, .27, .55))):
        for i in range(k):
            f = i / (k - 1); a = wrist + (root - wrist) * max(0, f - .12) / .88; g = f ** .85 * 1.02; u = unit(d * math.cos(g * 1.22) + lo * math.sin(g * 1.22)); l = L * ln * (1 - .46 * f ** 1.1) * (1 + r.normal(0, .015)); sd = np.cross(u, nr); q = np.linspace(0, 1, 7); p = a + nr * (.030 * lay - .012 + .012 * f) + u * l * q[:, None] - sd * (.05 * l * (q ** 2))[:, None]
            F.add(tube(p, wd * w * np.interp(q, [0, .3, .8, .94, 1], [.6, 1.05, 1.25, 1.0, .35]), .013, unit(nr + sd * .24), 3), .004); T(p[:-1], .008, .021, unit(nr + sd * .24), .003)
    for i in range(26): f = r.uniform(0, 1); a = wrist + (root - wrist) * f + lo * r.uniform(-.03, .13) + nr * .055; u = unit(d * (1 - f) + lo * (.3 + f)); quill(F, a, a + u * .15, .042, unit(nr + lo * .25), t=.016, barbs=1)
    T([root, (root + wrist) / 2 + d * .05, wrist + d * .03, wrist + d * .30], [w * .85, w * .8, w * .62, .02], [.06, .058, .05, .02], nr, .02)

def victory(h=.010):
    F = Field((-1.62, -.78, -.02), (2.02, .72, 4.45), h); T, E = tools(F); plate(F, -.96, .96, -.50, .46, 0, .13)
    pinion(F, (.18, .26, 2.72), (.66, .42, 2.98), (1.90, .54, 3.83), .105, 1); wing(F, (-.22, .28, 2.70), (-.46, .42, 2.86), (-.52, .52, 1.25), (-.4, -1, .1), .11, (.2, 0, -1), seed=2)
    M, b, W = G.posed('female', 2.02, (-.05, .02, 1.84), (((.04, -1, 0), (.05, .02, 1)), ((.02, -1, .02), (-.02, .02, 1)), ((-.05, -1, .06), (-.14, .05, 1)), ((-.08, -1, .0), (-.02, -.02, 1)), ((-.10, -1, -.12), (.04, -.06, 1))),
        {-1: (((-.36, .05, 2.78), (-.72, -.02, 3.18), (-1.02, -.10, 3.60), (-1.10, -.12, 3.76)), (.3, -1, .2), (.9, 1.1, .8)), 1: (((.28, .05, 2.76), (.56, .06, 2.30), (.96, -.14, 1.98), (1.10, -.20, 1.92)), (.2, -.3, 1), (1.1, 1.3, .9))},
        {1: ((.12, 0, 1.82), (.18, -.06, 1.0), (.16, .02, .27), (.20, -.26, .16)), -1: ((-.24, 0, 1.82), (-.24, -.24, 1.02), (-.22, .02, .29), (-.24, -.30, .16))}, G.FAME, (('upper', 1.10), ('fore', 1.08), ('spine', 1.10, 1.12)), lambda q: q.soften(.55))
    G.put(F, M); H, R, s = G.hair(F, b, W, 11, 58, .034, 1.); G.eyes(F, b, W); E(H((0, .19, .05)), .11, .03); curls(F, [H((.03 * i, .20, .02 + .04 * j)) for i in (-1, 0, 1) for j in (-1, 0, 1)], .05, 4)
    for i in range(20): a = -2.0 + 4.0 * i / 19; p = H((.092 * np.sin(a), .085 - .112 * np.cos(a), .095 - .015 * np.cos(a))); t = R @ A(np.cos(a) * (-1 if a > 0 else 1), .25, .22); quill(F, p - t * .02, p + t * .11, .026, R @ A(np.sin(a), -np.cos(a), .3), t=.008, barbs=1)
    c = lambda z, x=0., y=0.: A(-.06 + x, .02 + y, z); T([c(2.42), c(2.20), c(1.85)], [.27, .265, .34], [.200, .200, .25], (0, 1, 0), .05)
    wrap(F, [[(-.42, .20, 2.86), (-.44, -.05, 2.86), (-.28, -.26, 2.74), (-.08, -.34, 2.68), (.12, -.28, 2.70), (.28, -.06, 2.84), (.28, .20, 2.84)], [(-.46, .22, 2.62), (-.46, -.06, 2.58), (-.30, -.34, 2.54), (-.07, -.38, 2.50), (.16, -.33, 2.52), (.31, -.06, 2.58), (.30, .20, 2.6)], [(-.38, .22, 2.32), (-.385, -.05, 2.28), (-.26, -.27, 2.24), (-.06, -.32, 2.20), (.14, -.26, 2.22), (.255, -.05, 2.28), (.255, .2, 2.32)], [(-.40, .22, 2.22), (-.43, -.06, 2.16), (-.30, -.34, 2.14), (-.06, -.40, 2.08), (.18, -.33, 2.13), (.30, -.05, 2.16), (.29, .2, 2.22)]], .045, folds=17, amp=.050, width=.022, seed=5, flip=-1, start=.3, th=.018, hem=.012, ripple=.035, crush=.02)
    T([c(2.24) + A(.305 * np.sin(a), -.245 * np.cos(a), .02 * np.sin(2 * a)) for a in np.linspace(0, math.tau, 15)], .030, k=.02)
    skirt(F, [(c(2.22), .29, .235), (c(1.80, .0, -.02), .385, .32), (c(1.2, .02, -.05), .46, .40), (c(.6, .02, -.05), .55, .43), (c(.16, .02, -.03), .68, .47)], 2.8, folds=30, amp=.105, width=.017, seed=7, sway=.05, start=.16, crush=.012, th=.02, hem=.012)
    T([(.02, -.22, 1.95), (.06, -.38, 1.55), (.07, -.42, 1.18), (.08, -.34, .70)], [.12, .115, .095, .06], k=.12)                                    # the knee that pushes the gown forward
    cloth(F, [[(.24, -.20, 2.12), (.36, -.08, 2.14), (.36, .14, 2.12)], [(.40, -.32, 1.62), (.56, -.10, 1.66), (.54, .20, 1.66)], [(.46, -.36, 1.02), (.68, -.14, 1.10), (.68, .22, 1.10)], [(.52, -.30, .60), (.74, -.10, .72), (.74, .24, .70)]], .02, folds=5, amp=.085, width=.085, seed=14, ripple=.05)
    cloth(F, [[(-.38, -.18, 2.10), (-.46, .02, 2.12), (-.42, .22, 2.10)], [(-.48, -.26, 1.5), (-.60, .0, 1.5), (-.54, .28, 1.5)], [(-.58, -.24, .8), (-.76, .02, .7), (-.70, .32, .7)], [(-.62, -.20, .22), (-.86, .04, .16), (-.80, .34, .16)]], .02, folds=5, amp=.08, width=.085, seed=15, ripple=.03)
    hd = W(b.to('middle1R', b.bones['middle1R'][1])); Rw = sdf.frame(A(.25, -1, .1), A(0, 0, 1)); laurel(F, hd + A(-.02, -.02, .23), Rw, .215, 17, .17)      # wreath in the raised hand
    hl = W(b.to('middle1L', b.bones['middle1L'][1])); q = spline([hl + A(.03, -.02, -.16), hl, hl + A(-.10, .02, .60), hl + A(-.22, .05, 1.20), hl + A(-.30, .08, 1.78)], 7); T(q[::4], [.018, .020, .018, .014, .010, .008, .006, .006][:len(q[::4])], k=.006)
    for i in range(5, len(q) - 1): u = unit(q[i + 1] - q[i]); f = (i - 5) / (len(q) - 6); [quill(F, q[i] + (q[i + 1] - q[i]) * o, q[i] + unit(u * 1.1 + A(d * .55, -.12 * d, 0)) * (.24 * math.sin(.75 + 2.2 * f) ** .8 + .03), .019, (0, -1, .1), t=.010, barbs=1) for d in (1, -1) for o in (0, .5)]; quill(F, q[-2], q[-1] + u * .12, .02, (0, -1, .1), t=.01, barbs=1)
    n = unit(A(.25, -1, .42)); R1 = sdf.frame(n, A(-.25, 0, 1)); c1 = A(.98, -.12, .56); E(c1, (.40, .060, .47), .02, R1); ring(T, c1, R1, (.385, .455), .026, k=.01)                                    # shield with a laurel branch
    p = [c1 + R1 @ A(-.34, -.07, -.26), c1 + R1 @ A(-.05, -.09, -.02), c1 + R1 @ A(.26, -.08, .38)]; T(p, .012, k=.006); q = spline(p, 8); [quill(F, q[i], q[i] + (unit(q[i + 1] - q[i]) * .11 + R1 @ A(d * -.075, -.02, d * .075)), .030, n, t=.010, barbs=1) for i in range(1, len(q) - 1) for d in (1, -1)]
    [E((x, y, .16), (.10, .08, .05), .03) for x, y in ((.55, -.38), (.75, -.30), (-.60, -.36), (.38, -.42))]; return F

def genius(h=.010):
    F = Field((-1.62, -.78, -.42), (1.98, .74, 4.42), h); T, E = tools(F); plate(F, -.97, .97, -.50, .46, 0, .13)
    pinion(F, (.22, .28, 2.84), (.70, .44, 3.12), (1.84, .56, 4.02), .105, 3); pinion(F, (-.18, .28, 2.88), (-.60, .44, 3.14), (-1.54, .54, 3.72), .100, 4)
    M, b, W = G.posed('male', 1.95, (.02, .0, 1.80), (((.0, -1, .02), (-.08, .0, 1)), ((-.06, -1, .03), (.04, .03, 1)), ((-.12, -1, .08), (.15, .05, 1)), ((-.35, -1, .02), (.06, -.02, 1)), ((-.70, -.85, .10), (.10, .06, 1))),
        {-1: (((-.28, .05, 2.96), (-.62, -.02, 3.30), (-.50, -.14, 3.86), (-.51, -.16, 4.04)), (.35, -1, 0), (1.5, 1.6, 1.1)), 1: (((.38, .05, 2.78), (.62, .16, 2.18), (.70, -.20, 2.46), (.73, -.28, 2.60)), (-1, .1, .1), (1.4, 1.5, 1.0))},
        {1: ((.20, 0, 1.78), (.24, -.12, 1.05), (.17, .0, .26), (.14, -.30, .15)), -1: ((-.16, 0, 1.76), (-.32, -.34, 1.18), (-.40, -.10, .44), (-.58, -.32, .30))}, dict(G.MAN, cord=.004), (('upper', 1.10), ('fore', 1.08), ('thigh', 1.05), ('chest', 1.05)))
    G.put(F, M); H, R, s = G.hair(F, b, W, 31, 78, .036, 1.4); G.eyes(F, b, W); E(H((0, -.012, -.070)), (.030, .035, .018), .012, R, sub=True)      # he calls out
    J = lambda n: W(b.head_of(n)); hl = W(b.to('middle1L', b.bones['middle1L'][1])); hr = W(b.to('middle1R', b.bones['middle1R'][1]))
    top, low = A(-.04, .24, 3.92), hl + (hl - A(-.04, .24, 3.92)) * 1.25; T([top, hl, low], .024, k=.006); F.add(cone(top - A(.0, 0, .02), top + unit(top - hl) * .16, .034, .003), .006)
    d = unit(low - top); at = lambda t, x=0., y=0.: top + (hl - top) * t + A(x, y, 0)                                            # flag rolled round its staff, held in the hand
    F.add(tube([at(.12), at(.3), at(.55), at(.8), at(1.05), at(1.22)], [.02, .032, .055, .070, .055, .085], [.02, .03, .05, .055, .05, .065], (0, -1, .3), info=True), .02, disp=lambda X, Y, Z, U: .010 * np.sin(5 * U[1] + 9 * U[0]))
    cloth(F, [[at(.55, .02, .06), at(.55, .08, .10), at(.55, .13, .18)], [at(.80, .04, .04), at(.80, .15, .10), at(.78, .24, .20)], [at(1.02, .02, -.03), at(1.02, .14, .06), at(1.0, .28, .18)]], .018, folds=4, amp=.05, width=.10, seed=5); cloth(F, [[hl + A(-.10, .02, -.02), hl + A(.02, -.06, -.02), hl + A(.13, .04, -.02)], [hl + A(-.05, .0, -.22), hl + A(.08, -.10, -.22), hl + A(.22, .04, -.20)], [hl + A(.02, .04, -.40), hl + A(.17, -.08, -.42), hl + A(.30, .06, -.36)]], .016, folds=4, amp=.045, width=.10, seed=6, ripple=.04)
    # cloak from the left shoulder, behind him down to the ground
    cloth(F, [[(-.34, .24, 2.72), (-.05, .32, 2.92), (.28, .30, 2.90), (.56, .24, 2.76), (.74, .20, 2.52)], [(-.42, .26, 2.05), (-.10, .34, 2.10), (.28, .34, 2.12), (.66, .26, 2.05), (.94, .10, 2.02)], [(-.48, .24, 1.50), (-.12, .32, 1.40), (.26, .32, 1.40), (.62, .26, 1.45), (.86, .10, 1.62)], [(-.40, .24, 1.0), (-.14, .28, .85), (.22, .28, .80), (.56, .22, .85), (.78, .08, 1.05)], [(-.14, .22, .72), (-.04, .24, .66), (.22, .24, .60), (.48, .16, .58), (.72, .02, .72)]], .024, folds=13, amp=.10, width=.045, seed=22, ripple=.09, sway=.07, crush=.025)
    cloth(F, [[(-.36, .22, 2.35), (-.44, .10, 2.30), (-.42, -.02, 2.20)], [(-.52, .20, 1.85), (-.62, .06, 1.80), (-.56, -.06, 1.80)], [(-.50, .18, 1.42), (-.60, .04, 1.36), (-.50, -.06, 1.44)]], .022, folds=4, amp=.075, width=.12, seed=23, ripple=.09, crush=.02)
    cloth(F, [[(.52, .10, 2.30), (.72, .02, 2.20), (.86, .08, 2.14)], [(.56, -.02, 1.80), (.80, -.10, 1.78), (.94, .06, 1.80)], [(.52, -.04, 1.30), (.72, -.12, 1.36), (.88, .06, 1.46)]], .022, folds=5, amp=.08, width=.11, seed=24, ripple=.09, crush=.02)
    for i, (z, w) in enumerate(((1.90, .040), (1.845, .046), (1.79, .040))): T(F.hug(spline(A((-.42, .06, z + .06), (-.36, -.20, z + .02), (-.18, -.32, z - .01 * i), (.0, -.32, z - .03 - .05 * i), (.14, -.27, z + .05 - .05 * i)), 4), .008), w, k=.03)      # cloth across the loins: twisted folds, two loose ends
    for x0, x1, z, l in ((-.40, -.12, 1.80, .17), (-.02, .13, 1.74, .20)): cloth(F, [[(x0, -.33, z), ((x0 + x1) / 2, -.37, z), (x1, -.33, z)], [(x0 - .03, -.32, z - l), ((x0 + x1) / 2, -.38, z - l * 1.2), (x1 + .02, -.33, z - l * .7)]], .014, folds=3, amp=.035, width=.16, seed=25, ripple=.03)
    cord = F.hug(spline(A((-.27, .06, 2.98), (-.23, -.16, 2.88), (-.08, -.30, 2.72), (.14, -.30, 2.52), (.27, -.24, 2.30), (.34, -.14, 2.16)), 4), .010); T(cord, .017, k=.005); [E(cord[i], .032, .006) for i in (5, 9, 14)]      # cord with knots
    a, z = A(.34, -.20, 2.06), A(.46, -.24, 1.36); T([a, z], .050, .026, (0, -1, 0), .008); T([a + A(0, 0, .02), a + A(-.02, .02, .26)], .024, k=.006); T([a + A(-.09, 0, .03), a + A(.09, 0, .0)], .020, k=.006); E(a + A(-.025, .02, .28), .038, .006); E(z, (.062, .034, .055), .01)      # short sword
    cy = A(-.06, .14, .34); F.add(tube([cy, cy + A(.02, .02, .30)], [.215, .19], info=True), .02, disp=lambda X, Y, Z, U: .006 * np.sin(13 * U[1] + 2 * np.sin(9 * Z)))      # stump
    n = unit(A(-.38, -1, .30)); R1 = sdf.frame(n, A(.12, 0, 1)); c1 = A(.66, -.10, .72); E(c1, (.34, .055, .60), .02, R1); ring(T, c1, R1, (.315, .565), .024, k=.008); ring(T, c1 - n * -.012, R1, (.255, .47), .012, k=.006); g = lambda x, z, y=-.056: c1 + R1 @ A(x, y, z)
    T([g(0, .42), g(0, -.42)], .010, k=.004); T([g(-.24, .0), g(.24, .0)], .010, k=.004); [E(g(x, z), (.050, .022, .085) if x == 0 else (.075, .022, .052), .008, R1) for x, z in ((0, 0), (0, .25), (0, -.25), (-.17, 0), (.17, 0))]      # shield with the five escutcheons
    block(F, (-.70, -.44, .12), (-.22, .06, .28), .03); E((-.35, -.36, .18), (.18, .12, .08), .04); E((.42, -.36, .15), (.20, .10, .06), .04); [quill(F, (-.62, -.12, .30), A(-.62, -.12, .30) + A(*v), .05, (0, -1, .3), t=.012, barbs=1) for v in ((-.12, -.05, .22), (-.20, -.05, .10), (.0, -.06, .24))]
    chain(T, [hr + A(-.05, -.09, .02), hr + A(.06, -.12, .03), hr + A(.15, -.10, -.06), hr + A(.17, -.08, -.20), hr + A(.18, -.08, -.34)]); chain(T, [(-.62, -.30, .33), (-.48, -.44, .33), (-.34, -.47, .30)]); chain(T, [(-.50, -.44, .30), (-.50, -.535, .16), (-.50, -.545, -.10), (-.50, -.545, -.36)], .062); return F

def banner(F, foot, tip, side, wide, seed, drop=.9):
    """Flag on a pole, hanging in folds towards the middle; side: +1 when it hangs to the right of the pole."""
    T, E = tools(F); foot, tip = A(*foot), A(*tip); T([foot, tip], .024, k=.008); u = unit(tip - foot); F.add(cone(tip - u * .02, tip + u * .05, .045, .040), .008); F.add(cone(tip + u * .04, tip + u * .20, .038, .004), .006); p = lambda t: tip + (foot - tip) * t
    rows = [[p(.04) + A(0, -.03, 0), p(.30) + A(side * .02, -.06, 0), p(.62) + A(side * .02, -.05, 0)], [p(.10) + A(side * wide * .12, -.10, -.35 * drop), p(.42) + A(side * wide * .10, -.14, -.28 * drop), p(.74) + A(side * .10, -.10, -.12)], [p(.18) + A(side * wide * .22, -.06, -.85 * drop), p(.52) + A(side * wide * .18, -.10, -.62 * drop), p(.90) + A(side * .10, -.08, -.22 * drop)]]
    cloth(F, rows, .018, folds=6, amp=.065, width=.070, seed=seed, ripple=.05, flip=side, start=.2)
def trophy(h=.009):
    F = Field((-1.62, -.66, -.02), (1.52, .72, 3.90), h); T, E = tools(F); plate(F, -.96, .96, -.58, .30, 0, .13); block(F, (-.55, -.12, .10), (.55, .45, .62), .05); [E(p, q, .03) for p, q in (((-.10, -.28, .70), (.20, .16, .14)), ((.62, -.10, .68), (.22, .17, .16)), ((.10, -.32, .36), (.22, .16, .16)), ((-.62, -.05, .70), (.20, .16, .14)))]; cloth(F, [[(-.75, -.12, .82), (-.35, -.36, .84), (.02, -.34, .86)], [(-.80, -.28, .52), (-.35, -.46, .50), (.05, -.42, .52)], [(-.85, -.36, .20), (-.35, -.52, .22), (.10, -.48, .22)]], .02, folds=7, amp=.06, width=.07, seed=9, ripple=.05)
    banner(F, (-.10, .34, 1.9), (-1.46, .34, 3.54), 1, 1.1, 3, 1.25); banner(F, (.10, .34, 1.9), (1.32, .34, 3.54), -1, 1.1, 4, 1.15); banner(F, (-.10, .26, 1.0), (-1.26, .24, 2.02), 1, .9, 5, 1.0); banner(F, (.15, .26, 1.05), (1.30, .24, 2.18), -1, .9, 6, 1.0)
    # breastplate with shoulder openings, belt and four skirts of plates
    F.add(tube([(0, .02, 2.62), (0, -.02, 2.45), (0, -.05, 2.15), (0, -.02, 1.92)], [.24, .37, .35, .29], [.17, .24, .27, .20], (0, -1, 0)), .04); T([(0, -.20, 2.60), (0, -.315, 2.25), (0, -.24, 1.94)], .012, k=.05)
    for s in (1, -1): R = sdf.frame(A(s, -.35, .15), A(0, 0, 1)); c = A(s * .345, -.03, 2.44); E(c + A(s * .05, 0, 0), (.13, .09, .17), .015, R, sub=True); ring(T, c, R, (.145, .185), .026, k=.01); T([(s * .20, -.18, 2.62), (s * .22, .02, 2.70), (s * .20, .16, 2.60)], .05, .02, (0, 0, 1), .01)
    ring(T, (0, .0, 2.66), sdf.frame(A(0, 0, 1), A(0, 1, 0)), (.19, .16), .034, k=.015); T([(.30 * math.sin(a), -.02 - .23 * math.cos(a), 1.90) for a in np.linspace(-1.9, 1.9, 13)], .030, k=.01)
    for i in range(5): z = 1.84 - .085 * i; q = .325 + .009 * i; T([(q * math.sin(a), -.02 - (q - .06) * math.cos(a), z) for a in np.linspace(-1.9, 1.9, 15)], .056, .014, [(math.sin(a), -math.cos(a), .30) for a in np.linspace(-1.9, 1.9, 15)], .003)
    [T([(x, -.45 + abs(x) * .3, 1.80), (x, -.48 + abs(x) * .3, 1.44)], .011, .06, (1, 0, 0), .006, sub=True) for x in (-.13, .13)]
    # helmet with a raised plume, looking to the right
    R = sdf.frame(A(.55, -1, .02), A(0, 0, 1)); g = lambda x, y, z: A(0, -.02, 3.02) + R @ A(x, y, z); T([(0, .0, 2.62), (0, -.01, 2.86)], [.17, .19], k=.03); E(g(0, 0, .06), (.185, .225, .235), .03, R); T([g(0, -.08, .10), g(0, -.20, -.02), g(0, -.17, -.17)], [.175, .150, .105], [.10, .13, .10], R @ A(0, -1, 0), .015); T([g(0, -.20, .07), g(0, -.345, -.03), g(0, -.27, -.18)], .016, k=.03)
    T([g(-.17, -.12, .06), g(0, -.32, .05), g(.17, -.12, .06)], .016, k=.004, sub=True); T([g(-.19, -.06, .11), g(0, -.27, .115), g(.19, -.06, .11)], .030, .022, (0, 0, 1), .008); F.add(tube([g(-.17, -.20, .03), g(-.09, -.32, .015), g(.09, -.32, .015), g(.17, -.20, .03)], [.030, .042, .042, .030], [.09, .10, .10, .09], R @ A(0, 0, 1), 6), .008, sub=True); T([g(-.14, -.18, -.10), g(0, -.36, -.16), g(.14, -.18, -.10)], .045, .025, R @ A(0, -.5, 1), .012); T([g(0, -.18, .24), g(0, 0, .31), g(0, .18, .22)], .026, k=.01)
    curls(F, [g(.05 * math.sin(3 * a), .20 - .13 * a, .27 + .055 * math.sin(a)) for a in range(4)] + [g(.13, -.12, .22), g(-.13, .02, .24), g(.12, .10, .23)], .085, 11, 1.3, .42)      # plume
    ring(T, (.02, -.12, 1.02), sdf.frame(A(0, -1, .10), A(0, 0, 1)), (.42, .42), .052, k=.01); E((.02, -.14, 1.02), (.075, .10, .075), .01); [T([(.02, -.13, 1.02), (.02 + .40 * math.cos(a), -.13, 1.02 + .40 * math.sin(a))], [.026, .020], k=.008) for a in np.arange(12) * math.tau / 12]      # wheel
    # pile at the foot: drum, bells, cuisse, helmets, barrels, shields
    def tubeend(p, q, r0, r1): p, q = A(*p), A(*q); u = unit(q - p); F.add(cone(p, q, r0, r1), .012); F.add(cone(q - u * .03, q + u * .015, r1 * 1.14, r1 * 1.14), .008); F.add(cone(q - u * .16, q + u * .10, r1 * .55, r1 * .80), .006, sub=True)
    tubeend((-.40, .05, .50), (-.92, -.30, .48), .16, .215); tubeend((-.40, .1, .95), (-1.0, -.20, 1.02), .05, .085); tubeend((.10, .10, .62), (-.12, -.42, .55), .09, .13); tubeend((.30, .15, .72), (1.14, -.20, 1.05), .085, .095);
    E((-.46, -.26, .86), (.17, .17, .19), .02); ring(T, (-.46, -.26, .80), sdf.frame(A(0, 0, 1), A(0, 1, 0)), (.20, .20), .022, k=.01); T([(-.46, -.43, .84), (-.46, -.30, 1.06), (-.46, -.12, 1.0)], .018, k=.01)      # morion
    for i in range(6): T([(.26 + .13 * math.sin(a), -.32 - .10 * math.cos(a), .95 - .085 * i) for a in np.linspace(-1.9, 1.9, 9)], .052, .014, [(math.sin(a), -math.cos(a), .30) for a in np.linspace(-1.9, 1.9, 9)], .003)
    T([(.26, -.30, 1.0), (.26, -.30, .45)], .12, k=.02); [T([(.16 + .055 * i, -.38, .98), (.15 + .058 * i, -.42, 1.10)], .020, k=.008) for i in range(5)]                                    # gauntlet
    T([(.02, -.40, .22), (.30, -.44, .24), (.62, -.38, .24)], [.09, .12, .08], k=.03); T([(-.78, -.38, .22), (-.50, -.44, .22), (-.28, -.42, .24)], [.08, .09, .07], k=.02)
    for c, n, r in (((.80, -.28, .58), (.5, -1, .7), .27), ((-.24, -.36, .32), (-.4, -1, .5), .24)): R = sdf.frame(unit(A(*n)), A(0, 0, 1)); E(c, (r, .045, r * 1.15), .012, R); ring(T, c, R, (r * .94, r * 1.08), .020, k=.006); E(A(*c) + unit(A(*n)) * .04, .06, .02)
    T([(.10, -.45, .30), (.60, -.50, .36), (1.10, -.40, .28)], .040, .010, (0, -.3, 1), .006); T([(-1.02, -.30, .22), (-.6, -.50, .32), (-.2, -.52, .20)], .030, .012, (0, -.3, 1), .006); return F

def corner(h=.009):
    """At a corner, seen along the diagonal: wreath and palms on the ledge of the buttress; above the cornice a bolster with a palmette and a rope of flowers."""
    F = Field((-.68, -.90, -3.08), (.68, .98, .46), h); T, E = tools(F)
    for i in range(11): a = -.95 + 1.9 * i / 10; o = A(.03 * i - .15, -.12 - .02 * (i % 2), -2.86); q = o + A(math.sin(a) * .62, .06, math.cos(a) * (1.12 - .12 * abs(a))) ; [quill(F, o + (q - o) * t, q + A(d * .045 * (1.3 - t), .0, -.18 * (1 - t) - .02), .024, (0, -1, .1), t=.012, barbs=1) for t in (.35, .6) for d in (1, -1)]; quill(F, o, q, .038, (0, -1, .1), t=.016, barbs=2)
    R = sdf.frame(unit(A(0, -1, .24)), A(0, 0, 1)); laurel(F, (.0, -.24, -2.30), R, .275, 26, .16, .008); T([A(0, -.24, -2.30) + R @ A(.275 * math.sin(a), 0, .275 * math.cos(a)) for a in np.linspace(0, math.tau, 25)], .058, k=.02)
    for i in range(9): a = -.62 + 1.24 * i / 8; quill(F, (.02 * i - .08, -.40, -2.92), (.02 * i - .08 + .55 * math.sin(a), -.32, -2.92 + .60 * math.cos(a)), .036, (0, -1, .2), t=.016, barbs=2)
    for s in (1, -1):                                               # rope of oak at the foot, twigs at the sides
        p = [(s * .02, -.70, -2.96), (s * .26, -.66, -2.94), (s * .44, -.46, -2.92), (s * .46, -.28, -2.86), (s * .36, -.16, -2.72)]; T(p, [.075, .08, .08, .065, .04], k=.02); L = spline(p, 6)
        for i in range(0, len(L) - 1): u = unit(L[i + 1] - L[i]); [quill(F, L[i], L[i] + unit(u * .8 + A(*v)) * .15, .040, (0, -1, .8), t=.012, barbs=1) for v in ((s * .3, -.5, .3), (0, -.3, .8), (s * -.2, -.8, -.1))]
        for z, x in ((-2.62, .40), (-2.40, .44), (-2.20, .42)): [quill(F, (s * .26, -.14, z - .06), (s * (x + .05 + .06 * j), -.16 - .03 * j, z + .10 * j), .046, (0, -1, .1), t=.014, barbs=1) for j in (-1, 0, 1)]
        T([(0, -.19, -1.76), (s * .12, -.22, -1.68), (s * .22, -.20, -1.74), (s * .14, -.20, -1.80), (0, -.19, -1.76)], .036, .012, (0, -1, .1), .006); cloth(F, [[(s * .02, -.16, -1.78), (s * .06, -.18, -1.76)], [(s * .14, -.17, -1.92), (s * .20, -.18, -1.88)], [(s * .20, -.16, -2.08), (s * .28, -.17, -2.04)]], .012, folds=2, amp=.02, width=.2, seed=2)
    E((0, -.23, -1.74), (.055, .045, .055), .01); E((0, -.10, -1.68), (.09, .04, .08), .02)
    # above: palmette disc, bolster, volute, flowers
    R = sdf.frame(unit(A(0, -1, .10)), A(0, 0, 1)); c = A(0, -.16, .03); E(c, (.215, .065, .37), .015, R); g = lambda x, z, y=-.06: c + R @ A(x, y, z); ring(T, c - A(0, .03, 0), R, (.205, .355), .022, k=.008)
    for i in range(9): a = -1.95 + 3.9 * i / 8; l = .37 - .075 * abs(a); T([g(.02 * math.sin(a), -.09), g(.42 * l * math.sin(a), -.09 + .55 * l * math.cos(a), -.075), g(.58 * math.sin(a) * l, -.09 + l * math.cos(a), -.07)], [.010, .024, .030], [.012, .020, .024], R @ A(0, -1, 0), .004)
    [curls(F, [g(s * .085, -.24, -.07)], .075, 3, 1.5, .28, out=[A(0, -1, 0)]) for s in (1, -1)]
    F.add(tube([(0, .04, -.04), (0, .16, -.05), (0, .45, -.10), (0, .80, -.14)], [.17, .125, .115, .16], info=True), .02, disp=lambda X, Y, Z, U: .009 * np.cos(9 * U[1])); T([(0, .06, -.28), (0, .3, -.32), (0, .85, -.36)], [.13, .11, .12], [.30, .22, .20], (0, 0, 1), .03)
    for s in (1, -1): T([(s * .10, .80 + .15 * (1 - t / 9) * math.cos(t), -.12 + .15 * (1 - t / 9) * math.sin(t)) for t in np.linspace(-1.6, 7.6, 16)], .026, k=.006)
    T([(-.10, .82, -.12), (.10, .82, -.12)], .13, k=.01); r = np.random.default_rng(5)
    for s in (1, -1):
        p = [(s * .10, .02, .02), (s * .24, .0, -.06), (s * .36, -.05, -.26), (s * .40, -.20, -.45), (s * .24, -.33, -.49), (0, -.36, -.50)]; T(p, [.05, .08, .09, .095, .095, .095], k=.02); L = spline(p, 5)
        for i in range(2, len(L)):
            for j in range(5): v = unit(r.normal(size=3) + A(s * .3, -.6, .3)); q = L[i] + v * .085; E(q, .036, .006); E(q + v * .034, .012, .003, sub=True)
        q = [(s * .16, .30, -.10), (s * .30, .34, -.26), (s * .34, .30, -.46), (s * .28, .10, -.50)]; T(q, [.05, .07, .07, .05], k=.02); [E(p_ + unit(r.normal(size=3) + A(s, 0, .3)) * .06, .032, .006) for p_ in spline(q, 5) for _ in range(3)]
    return F
MAKE = dict(victory=victory, genius=genius, trophy=trophy, corner=corner)

def load(name, path): s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def make(argv):
    """Inside Blender: light meshes and sheets for pieces that are older than this file; with "again" all of them."""
    import bpy; S = load('king_sculpt', KING / 'sculpt.py'); sys.path.remove(str(KING)); S.HERE = HERE; S.PIECES = {f'obelisk_{k}': v for k, v in SIZE.items()}; S.fields = lambda n, h: [MAKE[n[8:]](h).mesh()]; import obelisk_paint; made = []
    for k in SIZE:
        c = HERE / f'cache/obelisk_{k}.npz'
        if c.exists() and c.stat().st_mtime > (HERE / 'obelisk_figures.py').stat().st_mtime and 'again' not in argv: continue
        S.run(f'obelisk_{k}'); z = dict(np.load(c)); at = lambda p: np.stack([OUT[k] - p[:, 1], p[:, 0], p[:, 2] + ZERO], 1)
        np.savez(c, **{**z, 'v': at(z['v']), 'pos': np.dstack([OUT[k] - z['pos'][..., 1], z['pos'][..., 0], z['pos'][..., 2] + ZERO]) * (np.abs(z['nor']).sum(-1, keepdims=True) > 0), 'nor': np.dstack([-z['nor'][..., 1], z['nor'][..., 0], z['nor'][..., 2]])}); made.append(k)
    stale = made + [k for k in SIZE if k not in made and (not (t := HERE / f'tex/obelisk_{k}_c.webp').exists() or t.stat().st_mtime < (HERE / 'obelisk_paint.py').stat().st_mtime)]
    if stale: obelisk_paint.sheets(stale)
    if stale or not (HERE / 'tex/obelisk_stone_c.webp').exists(): obelisk_paint.paint_all()
if __name__ == '__main__':
    sys.path.append(str(HERE.parent / 'statues'))      # quick.py's memory guard: stops this preview over 1 GB
    q = load('quick', HERE.parent / 'statues/quick.py'); a = sys.argv[1:]; F = MAKE[a[0]](SIZE[a[0]][0] * (1.9 if a[0] in ('victory', 'genius') else 1.3)); v, f = F.mesh(); P, N = q.cloud([(v, f)], .005); w = [float(x) for x in a[2:]] + [None] * 6; lo, hi = v.min(0), v.max(0)
    size = w[2] or max(hi - lo) * 1.05; c = w[3:6] if w[3] is not None else (lo + hi) / 2; q.save(a[1], q.ortho(P, N, w[0] or 0, w[1] or 0, c, size, 800)); print(a[0], len(v), lo.round(2), hi.round(2))
