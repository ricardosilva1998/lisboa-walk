# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Top of the Sá da Bandeira monument (photos 45, 48): the general with flag, cloak and sabre, and the child with the torch at his left side. Bronze, distance fields. Frame of model.py: metres, z up, he looks to -y, x = his left.
general(h), genius(h) -> Field, h = cell in metres; general_head(h), genius_head(h) = head and shoulders only, to judge faces in cells of .010. Faces invented. Tools imported from the Pombal and arch figures, read only."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'arch_men') if str(P_ / k) not in sys.path]
from east import *
from top import wound, sheet
from marques import mantle
from people import rot
pi, DEG = np.pi, np.pi / 180; Y = A(0, 1, 0); FLOOR = 4.67
tools = lambda F: (lambda p, w, t=None, n=None, k=.02, m=6, **kw: F.add(tube(p, w, t, n, m), k, **kw), lambda c, r, k=.02, R=None, **kw: F.add(ell(c, r, R), k, **kw))
FINGERS = ('hand', 'thumb', 'index', 'middle', 'ring', 'little')
STAFF = A(.10, -.02, 4.67), A(.35, -.36, 8.42); on_staff = lambda z: STAFF[0] + (STAFF[1] - STAFF[0]) * (z - STAFF[0][2]) / (STAFF[1][2] - STAFF[0][2])

def handless(M, b):
    """The body without its left hand and wrist, closed inside the forearm: fist() makes the hand. All its corners become one, so the skin stays closed."""
    (v, f), m = M[0], b.W[:, [i for i, k in enumerate(b.names) if k[-1] == 'L' and k[:-1].rstrip('123') in FINGERS or k == 'fore2L']].sum(1) > .5; v = v.copy(); one = np.flatnonzero(m)[0]; v[one] = v[m].mean(0) * .2 + v[(b.W[:, b.names.index('fore2L')] > .3) & ~m].mean(0) * .8
    f = np.where(m, one, np.arange(len(v)))[f]; return [(v, f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]), *M[1:]]
def fist(F, w, c, u, n, q, r, pitch, thumb):
    """A left hand closed round a handle: w = wrist, c = middle of the grip, u = along the handle to the index finger, n = where the back of the hand looks, q = half the bundle held (along the fingers, along n), r = finger radius; thumb = its points in the same axes."""
    T, E = tools(F); u = unit(u); n = unit(n - u * (n @ u)); f = np.cross(n, u); a, b = q[0] + r, q[1] + r; P = lambda x, y, z: c + f * x * a + n * y * b + u * z * pitch
    m = [P(-.50, 1.05 - .10 * abs(i - 1), 1.5 - i) for i in range(4)]; g = sum(m) / 4; T([w, w + (g - w) * .5, g], [r * 2.0, r * 2.3, r * 2.1], [r * 1.6, r * 1.45, r * 1.1], n, r * 1.2); E((w + P(-1.0, .1, .3)) / 2, r * 1.9, r)      # back and heel of the hand
    for i in range(4): T([w + (m[i] - w) * .45, m[i]], [r * .9, r * 1.02], k=r * .9); E(m[i] + n * r * .22, r * 1.05, r * .4)      # knuckles
    for i, l in enumerate((.90, 1.10, 1.02, .80)): z = 1.5 - i; T([m[i], P(.25 * l, 1.10, z), P(.80 * l, 1.0, z), P(1.12 * l, .25, z), P(.85 * l, -.70, z), P(.25, -1.05, z)], r * A(1.0, .90, 1.0, .92, .92, .80), k=.004); E(P(.90 * l, .92, z), r * 1.12, r * .3)
    T([w + (P(-1, .5, 1.6) - w) * .35, *[P(*t) for t in thumb]], r * np.array([1.2, 1.35, 1.12, 1.18, .85][:len(thumb) + 1]), k=.006)

# ---- the general
S = 1.82
def reached(make, want, bone):
    """Pose again until lengthened arms end where they should: want = {side: wrist}; make(targets) -> (M, b, W)."""
    t = {d: A(*w) for d, w in want.items()}
    for _ in range(3): M, b, W = make(t); t = {d: t[d] + A(*w) - W(b.head_of(bone + ('L' if d > 0 else 'R'))) for d, w in want.items()}
    return make(t)
def body(F):
    """The posed body: weight on his right leg, left foot forward, left hand at the staff; his right arm ends in the sleeve."""
    def edit(b): b.long.update(upperL=1.15, upper2L=1.15, foreL=1.30, fore2L=1.30, neck=.8); b.shrink(tuple(k + ('' if k == 'hand' else str(i)) + 'R' for k in FINGERS for i in (1, 2, 3)), 'handR', 1.);
    grip = on_staff(7.54)
    make = lambda t: person('male', S, (-.23, .0, 6.15), sq((.10, -1, 0), (-.02, .0, 1)), sq((.05, -1, 0), (.02, .02, 1)), sq((.03, -1, 0), (.02, .02, 1)), sq((.05, -1, 0), (.02, -.14, 1)), sq((.06, -1, -.10), (.02, -.10, 1)),
        {-1: dict(wrist=(-.36, -.27, 6.62), pole=(-1, .35, -.3), hand=(.8, .5, 0), palm=(0, 1, 0), curl=(0, 0, 0), girdle=.2), 1: dict(wrist=t[1], pole=(.9, .3, -.7), hand=(-.78, .0, .62), palm=(.1, 1, .1), curl=((.9, 1.4, .9), (1.0, 1.4, .9), (1.1, 1.4, .9), (1.2, 1.4, .9)), thumb=(.7, .5), girdle=.3)},
        {-1: ((-.35, .14, 4.79), (-.15, -1, 0), (-.30, -1, -.05)), 1: ((.13, -.50, 4.79), (.15, -1, 0), (.45, -1, -.04))}, dict(nose=.8, big=1.12, bridge=.05, jaww=.98, socket=.005, brow=.004, chin=.003, bone=.002, hollow=.003), (('hand', 1.15), ('thumb', 1.12), ('index', 1.12), ('middle', 1.12), ('ring', 1.12), ('little', 1.12)), 1.09, edit)
    M, b, W = reached(make, {1: grip + A(.155, -.115, -.15)}, 'hand')
    for v, f in handless(M, b): F.solid(v, f, .008)
    J = lambda n: W(b.head_of(n))
    return b, W, J

def flag(F):
    """Staff, ball, spear point; the cloth bound under the ball, falling behind head, shoulder and back to the plate."""
    T, E = tools(F); T([STAFF[0], STAFF[1]], .034, k=.004); u = unit(STAFF[1] - STAFF[0]); c = STAFF[1]; E(c + u * .02, .056, .004); T([c + u * .06, c + u * .12, c + u * .16, c + u * .19, c + u * .28, c + u * .42], [.034, .022, .035, .078, .048, .010], [.034, .022, .022, .024, .022, .010], Y, .004)
    d = DEG
    mantle(F, [(8.30, .345, -.33, .055, .05, .05), (8.12, .325, -.30, .095, .07, .07), (7.92, .30, -.25, .145, .09, .09), (7.72, .27, -.17, .20, .10, .10), (7.50, .245, -.03, .245, .12, .12), (7.20, .24, .08, .265, .12, .13), (6.80, .22, .16, .27, .12, .12), (6.30, .17, .21, .29, .12, .13), (5.6, .04, .25, .41, .11, .12), (4.60, .0, .28, .48, .12, .14)],
        [(-pi, 4.60), (-60 * d, 4.75), (-20 * d, 4.60), (30 * d, 4.9), (75 * d, 4.95), (110 * d, 4.60), (pi, 4.60)],
        [(((-60 * d, 8.3), (-52 * d, 7.6), (-62 * d, 6.6)), .045, .05), (((-15 * d, 8.3), (-28 * d, 7.7), (-34 * d, 7.0)), .055, -.045), (((20 * d, 7.9), (10 * d, 7.2), (30 * d, 6.2)), .05, .06),
         (((-50 * d, 6.4), (-38 * d, 5.4), (-42 * d, 4.5)), .07, .07), (((-12 * d, 6.2), (-8 * d, 5.3), (-14 * d, 4.5)), .08, -.07), (((22 * d, 6.0), (24 * d, 4.5)), .07, .07),
         (((70 * d, 8.3), (74 * d, 7.6), (60 * d, 6.6), (72 * d, 5.0)), .08, .07), (((100 * d, 8.3), (112 * d, 7.4), (100 * d, 6.0), (92 * d, 4.4)), .09, -.09), (((125 * d, 8.3), (150 * d, 7.3), (138 * d, 6.3)), .06, .05), (((160 * d, 8.3), (172 * d, 7.5), (152 * d, 5.8), (146 * d, 4.4)), .10, .11), (((-165 * d, 8.2), (-172 * d, 7.2), (-186 * d, 6.6)), .05, -.045), (((-150 * d, 7.3), (-172 * d, 5.9), (-178 * d, 4.4)), .11, .09), (((-128 * d, 8.2), (-138 * d, 7.2), (-150 * d, 6.4)), .055, .05), (((-112 * d, 6.9), (-134 * d, 5.6), (-140 * d, 4.4)), .09, -.08), (((-90 * d, 7.6), (-100 * d, 6.6)), .05, .06), (((118 * d, 6.4), (128 * d, 5.4), (122 * d, 4.4)), .06, .05)], th=.6, k=.01)
    mantle(F, [(8.05, .32, -.33, .06, .06, .05), (7.82, .31, -.32, .10, .08, .07), (7.68, .305, -.31, .13, .09, .08), (7.55, .29, -.29, .066, .045, .06), (7.42, .28, -.28, .10, .07, .07), (7.25, .27, -.26, .135, .085, .08), (7.0, .23, -.23, .12, .08, .06)], [(-pi, 7.15), (-90 * d, 7.14), (-30 * d, 7.10), (20 * d, 7.02), (50 * d, 7.22), (90 * d, 7.3), (pi, 7.15)],
        [(((-60 * d, 8.0), (0, 7.76), (60 * d, 7.70)), .03, .035), (((-80 * d, 7.76), (-20 * d, 7.68), (40 * d, 7.64)), .025, .03), (((-20 * d, 7.45), (-35 * d, 7.0)), .035, .035), (((25 * d, 7.45), (5 * d, 7.0)), .04, -.035), (((-10 * d, 8.05), (-40 * d, 7.8)), .025, .03)], th=.6, k=.008)
    # bow and fringed ribbon under the ball
    c = on_staff(8.27) + A(0, -.05, 0)
    for a_, t in (((-.075, -.01, -.02), .5), ((.07, -.01, -.055), -.9)): E(c + A(*a_), (.065, .034, .042), .006, rot((0, 1, 0), t)); E(c + A(*a_) * 1.3 + A(0, -.034, .0), (.026, .02, .014), .008, sub=True)
    E(c + A(0, -.03, 0), (.032, .03, .038), .006); T([c, c + A(.05, -.03, -.09), c + A(.075, -.02, -.20)], [.02, .032, .04], .014, (0, -1, .1), .006)
    cloth(F, [[(x - w, y, z), (x, y - .012, z - .01), (x + w, y, z)] for x, y, z, w in ((.30, -.39, 8.24, .025), (.245, -.40, 8.10, .036), (.225, -.40, 7.97, .042), (.245, -.42, 7.85, .046), (.265, -.43, 7.76, .055))], .014, lines=[(.5, .5, .012, .3, 0)], n=8, k=.004); [T([(.265 + x, -.43, 7.77), (.27 + x * 1.15, -.435, 7.68)], .011, k=.003) for x in np.linspace(-.05, .05, 6)]

SKIRT = ((-75, .06, .09, -80), (-112, .05, .08, -118), (92, .06, .08, 98), (128, .05, .08, 132), (165, .04, .07, 168), (-150, .05, .08, -154))
def clothes(F, J, b, W):
    T, E = tools(F); d = DEG; put = lambda x, z, off=.0: march(F, [(x, -.75, z)], Y, off)[0]
    # trousers and boots
    for t, r, fo in (('R', (.18, .165, .150, .145, .150), ((.42, .9, .56, -.7, .018, .07), (.52, -1.3, .64, .4, .016, .05), (.60, 1.4, .80, .3, .012, .06), (.84, .9, .92, -.9, .026, .05), (.89, -1.3, .97, .3, .022, .04))), ('L', (.19, .175, .160, .150, .160), ((.44, -1.0, .56, .8, .016, .07), (.52, 1.4, .62, -.3, .012, .05), (.62, -1.3, .84, -.4, .012, .06), (.84, -1.0, .92, .8, .028, .05), (.89, 1.3, .97, -.5, .025, .04)))):
        hp, kn, an = J('thigh' + t), J('shin' + t), J('foot' + t); R = b.rot_of('foot' + t); f = unit((R @ A(0, -1, 0)) * A(1, 1, 0)); B = A(an[0], an[1], FLOOR)
        T([B - f * .09 + Z * .08, B + f * .08 + Z * .085, B + f * .22 + Z * .06, B + f * .39 + Z * .045], [.078, .088, .105, .064], [.105, .105, .082, .050], Z, .02); T([B - f * .12 + Z * .012, B + f * .06 + Z * .012, B + f * .24 + Z * .012, B + f * .43 + Z * .012], [.075, .078, .110, .055], .016, Z, .004)
        T([hp, kn, kn + (an - kn) * .5, kn + (an - kn) * .88], [r[1], r[2] - .012, r[3] - .012, r[4] - .03], k=.02); garb(F, [hp, hp + (kn - hp) * .5, kn, kn + (an - kn) * .5, kn + (an - kn) * .95], r, fo, f, .012, k=.02)
    # coat: chest, belt, skirt
    at = mantle(F, [(7.25, -.20, -.02, .11, .11, .12), (7.15, -.20, .0, .24, .15, .16), (7.03, -.21, .0, .33, .20, .20), (6.84, -.22, -.01, .325, .24, .21), (6.6, -.23, -.01, .285, .205, .19), (6.51, -.23, -.01, .295, .21, .20)], None,
        [(((8 * d, 7.18), (24 * d, 6.98), (36 * d, 6.74), (34 * d, 6.58)), .022, -.028), (((60 * d, 7.08), (40 * d, 6.93), (26 * d, 6.86)), .018, .035), (((75 * d, 6.98), (55 * d, 6.82), (44 * d, 6.67)), .02, .035), (((-60 * d, 6.53), (-40 * d, 6.64), (-20 * d, 6.62)), .012, .03), (((180 * d, 7.13), (180 * d, 6.51)), .02, .02), (((150 * d, 7.03), (165 * d, 6.77), (172 * d, 6.57)), .025, .04), (((-150 * d, 7.03), (-165 * d, 6.77), (-172 * d, 6.57)), .025, .04)], th=.6, k=.03)
    P = [(6.62, -.23, -.01, .285, .212, .19), (6.45, -.235, -.01, .308, .262, .21), (6.17, -.25, -.02, .352, .335, .26), (5.72, -.265, -.03, .415, .405, .31), (5.47, -.27, -.03, .435, .425, .33)]      # deep enough in front that the thigh does not show through the coat
    mantle(F, P, [(-pi, 5.64), (-125 * d, 5.62), (-100 * d, 5.56), (-75 * d, 5.68), (-50 * d, 5.77), (-20 * d, 5.75), (16 * d, 5.78), (19 * d, 5.74), (45 * d, 5.85), (70 * d, 5.76), (95 * d, 5.68), (pi, 5.64)],
        [(((a * d, 6.53), ((a + a1) / 2 * d, 6.06), (a1 * d, 5.42)), H, w) for a, H, w, a1 in SKIRT] + [(((44 * d, 6.5), (40 * d, 6.15), (38 * d, 5.9), (36 * d, 5.5), (36 * d, 5.1)), .125, .30), (((26 * d, 6.62), (20 * d, 6.17), (15 * d, 5.42)), .020, .028), (((-35 * d, 6.51), (-30 * d, 6.06), (-34 * d, 5.42)), .018, .10)], th=.075, k=.008)
    a = np.linspace(-pi, pi, 61); g = at(a, 6.61, .004); T(g, .040, .016, np.stack([np.sin(a), -np.cos(a), 0 * a], 1), .003, 1); [T(at(a, 6.61 + q, .014), .009, k=.003, m=1) for q in (.034, -.034)]
    for x, z in ((-.10, 6.93), (-.095, 6.80), (-.10, 6.69), (.05, 6.80), (.06, 6.92), (.03, 6.69)): E(at(np.arcsin(np.clip((x + .22) / .30, -1, 1)), z, .008), (.024, .020, .024), .003)      # buttons, two rows
    for x, z in ((-.27, 6.53), (-.10, 6.52)): E(put(x, z, .006), (.024, .018, .024), .003)
    # collar
    q = np.linspace(0, 2 * pi, 25); ring = lambda z, r, dy=0.: A(-.195, -.045 + dy, z) + np.stack([np.sin(q) * r, -np.cos(q) * r * 1.05, .035 * -np.cos(q)], 1)
    T([(-.195, -.01, 7.13), (-.195, -.045, 7.3)], .10, k=.03); cloth(F, [ring(7.18, .150, .02), ring(7.25, .138, .01), ring(7.32, .134)], .016, lines=[], n=3, k=.008)
    # empty right sleeve: elbow out, forearm level across the breast, the open cuff pinned there
    s, e = J('upperR'), A(-.71, -.07, 6.70); w = A(-.15, -.30, 6.69); m = e + (w - e) * .5 + A(0, -.03, -.0)
    T([s + A(.14, 0, .03), s + A(.0, 0, -.01), (s + e) / 2], [.11, .12, .13], k=.05); garb(F, [s + A(-.01, 0, -.03), (s + e) / 2, e + A(0, -.01, .02)], [.115, .145, .150], ((.05, .8, .5, -.9, .03, .07), (.45, 1.4, .8, -.4, .035, .06), (.6, -1.6, .95, .2, .03, .05)), -Y, .02, k=.03); E(e + A(.0, -.01, .03), (.15, .14, .14), .04)
    garb(F, [e + A(-.02, .02, .01), e + (m - e) * .5, m, w], [(.130, .13), (.138, .12), (.140, .10), (.146, .062)], ((.05, 1.2, .35, -.3, .03, .06), (.10, -1.2, .40, .4, .035, .06), (.12, .2, .60, 1.2, .030, .05), (.30, -1.4, .62, -.3, .028, .05)), -Y, hit=False, th=.018, k=.02)
    garb(F, [e + (w - e) * .66, e + (w - e) * .82 + A(0, -.015, 0), w + (w - e) * .02], [(.153, .108), (.157, .086), (.164, .064)], (), -Y, hit=False, th=.016, k=.004)      # its cuff
    T([e, m, w - (w - e) * .25, w - (w - e) * .03], [.11, .12, .135, .148], [.11, .09, .062, .045], Y, .01)      # filled almost to the edge: seen from the side the empty cuff was an open pipe
    # raised left sleeve, its close broad cuff with wavy braid, the fist round staff and cloth
    s, e, w = J('upperL'), J('foreL'), J('handL'); T([s - A(.12, 0, -.03), s, (s + e) / 2], [.12, .15, .14], k=.05); f = w - e
    garb(F, [s - A(.02, 0, 0), (s + e) / 2, e + unit(e - (s + w) / 2) * .015, e + f * .35, e + f * .66], [.14, .155, .160, .128, .084], ((.10, .5, .42, -.7, .035, .07), (.25, -.9, .50, .8, .04, .07), (.40, 1.3, .62, -.8, .045, .06), (.50, -1.5, .70, .6, .04, .055), (.62, 1.0, .86, -.9, .03, .05)), -Y, .02, k=.03)
    u, f1 = unit(np.cross(f, Y)), unit(f); v = np.cross(u, f1); q = np.linspace(0, 2 * pi, 60); R = lambda t: .113 - .030 * (t - .56); T([e + f * .3, e + f * .6], [.108, .095], k=.03); F.add(cone(e + f * .56, e + f * .95, R(.56), R(.95), 1, None, .014), .008)
    for t_, h, o in ((.60, .012, .011), (.66, .012, .011), (.72, .012, .011), (.78, .012, .011)): T(e + np.outer(t_ + h * np.sin(4 * q), f) + (np.outer(np.sin(q), u) + np.outer(np.cos(q), v)) * (R(t_) - .001), o, k=.003, m=1)
    T([e + f * .80, e + f * .93, w + A(-.035, .045, .035)], [.066, .056, .054], [.060, .048, .042], A(.12, -1, 0), .004); fist(F, w + A(-.02, .04, .02), on_staff(7.535), A(.36, -.09, 1), A(.12, -1, 0), (.058, .042), .026, .050, ((-1.0, 1.15, 1.9), (-.35, 1.45, 2.45), (.35, 1.45, 2.75)))
    # epaulette and cords
    c = J('upperR') + A(-.075, -.03, .235); E(c, (.118, .115, .035), .006); T([c, (-.33, -.02, 7.2)], [.07, .05], .018, Z, .01); T([c - Z * .05, A(-.33, -.02, 7.14)], [.075, .07], k=.03); a = np.linspace(0, 2 * pi, 27); T(c + np.stack([.108 * np.cos(a), .105 * np.sin(a), 0 * a], 1), .018, k=.004, m=1)
    [T([c + A(.105 * np.cos(q), .10 * np.sin(q), -.01), c + A(.118 * np.cos(q), .113 * np.sin(q), -.09), c + A(.120 * np.cos(q), .115 * np.sin(q), -.17)], [.013, .014, .015], k=.003) for q in a[:-1]]; F.add(cone(c, c - Z * .155, .10, .108, 1, None, .01), .004)
    for pts, r in ((((-.68, 6.9), (-.55, 6.92), (-.42, 6.99), (-.30, 7.08), (-.16, 7.12)), .026), (((-.47, 6.87), (-.34, 6.92), (-.22, 7), (-.13, 7.08)), .026), (((-.62, 7.05), (-.56, 6.96), (-.44, 6.95), (-.32, 7.03)), .014)): q = spline([(x, -.8, z) for x, z in pts], 4); rope(F, march(F, q, Y, r * .5), r, r * 5.)
    for x, z in ((.0, 6.99), (.05, 6.985), (.10, 6.98)): p = put(x, z, .002); T([p + Z * .05, p], .014, .007, Y, .003); E(p - Z * .015, (.020, .009, .022), .002)      # medals
    # sabre: hilt at his left hip, the scabbard down behind the legs
    T([(.10, -.22, 6.15), (.135, -.26, 6.3), (.15, -.27, 6.43)], [.022, .026, .022], k=.004); E((.155, -.275, 6.46), .036, .006); T([(.05, -.27, 6.12), (.16, -.22, 6.16)], .020, k=.004); T([(.05, -.28, 6.12), (.06, -.32, 6.28), (.14, -.31, 6.44)], .014, k=.004); T([(.10, -.18, 6.11), (.02, .05, 5.62), (-.10, .15, 5.11), (-.17, .20, 4.70)], [.038, .036, .034, .026], .020, unit(A(.5, -1, 0)), .004)

def face(F, b, W):
    """His head: bald dome with short hair at sides and back, heavy brow, thick white moustache falling over the corners of the mouth."""
    visage(F, b, W, .7); s = S * b.big; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); g = np.random.default_rng(5); back = R @ Y
    on = lambda q, off=0.: march(F, [H(x, -.075, z) for x, z in q], back, off); T = lambda p, w, k=.004, **kw: F.add(tube(p, np.asarray(w) * s, None, None, 4), k, **kw)
    for d in (1, -1):
        for i, (z0, e, r) in enumerate(((-.058, .000, .0090), (-.054, .004, .0080), (-.064, -.004, .0070))): T(on([(d * x, z0 - q * (.9 + 8 * e)) for x, q in ((.002, 0), (.014, .002), (.026, .009), (.035, .022), (.038, .034))], .002 * s), np.array([.8, 1.05, 1.1, .8, .3]) * r, .005)
        T(on([(d * .010, .022), (d * .026, .026), (d * .044, .020), (d * .054, .010)], .001), [.004, .006, .005, .003], .006)
    c = A(0, .088, .040)
    for lay, n, t0, t1 in ((0, 17, 1.25, 2.05), (1, 16, 1.12, 1.62)):
        for i in range(n):
            a = np.interp((i + .5 * lay) / (n - 1), [0, 1], [82, 278]) * DEG + g.uniform(-.05, .05); u = np.linspace(0, 1, 6); d = np.sign(np.sin(a)); th = t0 + (t1 - t0) * u * g.uniform(.9, 1.1); q = a + .28 * d * (u - .3); o = np.stack([np.sin(th) * np.sin(q), -np.sin(th) * np.cos(q), np.cos(th)], 1); p = np.array([H(*x) for x in c + o * A(.082, .10, .095) * 1.7]); w = (R @ -o.T).T; T(march(F, p, w, -.001 * s), np.array([.5, .95, 1.1, 1, .8, .3]) * .0115, .005)

def general(h=.03, box=None):
    F = Field(*(box or ((-1.0, -1.02, 4.64), (.84, .62, 8.90))), h); b, W, J = body(F); face(F, b, W); clothes(F, J, b, W); flag(F); return F
def general_head(h=.012): return general(h, ((-.72, -.62, 6.75), (.62, .30, 7.80)))
def general_hand(h=.010): return general(h, ((.0, -.75, 6.70), (.80, .20, 7.95)))      # raised arm, fist, flag

# ---- the child
C = 1.0
def genius(h=.03, box=None):
    """A child of about seven: curly head bent down to its left, torch held high, the other hand gathers the mantle on the breast over a long loose tunic."""
    F = Field(*(box or ((-.02, -.62, 4.64), (1.04, .42, 7.16))), h); T, E = tools(F); d = DEG
    def edit(b): b.long.update(upperL=1.10, upper2L=1.10, foreL=1.35, fore2L=1.35, neck=.6)
    make = lambda t: person('male', C, (.36, .04, 5.57), sq((.1, -1, 0), (.0, .0, 1)), sq((.1, -1, 0), (-.05, -.08, 1)), sq((.15, -1, 0), (.0, -.16, 1)), sq((.3, -1, -.3), (-.12, -.40, 1)), sq((.50, -.75, -.42), (.10, -.45, .85)),
        {-1: dict(wrist=(.29, -.29, 5.76), pole=(-1, .2, -.8), hand=(.8, -.30, .30), palm=(-.2, .9, .1), curl=((.5, .7, .4), (.7, .8, .5), (.8, .9, .5), (.9, .9, .5)), thumb=(.3, .3), girdle=.3), 1: dict(wrist=t[1], pole=(1, .2, -.4), hand=(.42, -.1, 1), palm=(.75, -.55, -.3), curl=(1.1, 1.3, .8), thumb=(.6, .6), girdle=.5)},
        {-1: ((.25, .08, 4.735), (-.1, -1, 0), (-.1, -1, 0)), 1: ((.47, .0, 4.735), (.2, -1, 0), (.35, -1, 0))}, dict(nose=.3, big=.85, cheekw=1.04, jaww=.95, cheek=.005, low=-.006, long=-.004), (('upper', .85), ('fore', .95), ('chest', .9)), 1.42, edit)
    M, b, W = reached(make, {1: (.73, -.10, 6.55)}, 'hand'); J = lambda n: W(b.head_of(n))
    for v, f in handless(M, b): F.solid(v, f, .006)
    visage(F, b, W); H, R, s = waves(F, b, W, 4, .004); g = np.random.default_rng(3); c = A(0, .088, .046); P, O = [], []
    for th, n_, dz in ((2.02, 17, .10), (1.72, 18, .55), (1.40, 15, .0), (1.05, 11, .5)):      # rows of loose curls from the nape and the ears up to the brow
        for i in range(n_):
            a = (i + dz) / n_ * 2 * pi + g.uniform(-.12, .12); q = th * np.interp(np.cos(a), [-1, 0, .45, 1], [1.1, 1.0, .80, .62]) + g.uniform(-.06, .06); o = A(np.sin(q) * np.sin(a), -np.sin(q) * np.cos(a), np.cos(q)); P.append(H(c + o * A(.083, .102, .096))); O.append(R @ o)
    curls(F, np.array(P) + np.array(O) * .006, .040, 5, 1.2, .52, .012, O)
    # tunic to the ankles; over it the mantle, its folds fan out from the hand that gathers it
    sL, sR = J('upperL'), J('upperR'); n = (sL + sR) / 2; T([sR + A(.02, .0, .02), n + A(0, .0, .05), sL + A(-.02, .0, .02)], [.075, .10, .08], k=.03)
    mantle(F, [(n[2] + .07, n[0], n[1], .10, .09, .10), (n[2], n[0], n[1], .18, .11, .12), (5.85, .365, -.05, .20, .15, .15), (5.5, .37, .0, .20, .17, .15), (5.0, .375, .02, .215, .19, .17), (4.70, .38, .02, .23, .205, .19)], [(-pi, 4.70), (-40 * d, 4.74), (0, 4.76), (50 * d, 4.73), (pi, 4.70)],
        [(((a * d, z), (a1 * d, 4.66)), H_, w) for a, a1, H_, w, z in ((-62, -58, .030, .05, 5.5), (-20, -31, .045, .06, 5.3), (12, 3, .035, -.035, 5.6), (48, 40, .05, .055, 5.4), (85, 96, .035, .07, 5.2), (125, 118, .045, .04, 5.6), (165, 175, .04, -.065, 5.3), (-150, -140, .05, .05, 5.5), (-105, -99, .03, .04, 5.2))], th=.6, k=.02)
    mantle(F, [(n[2] + .02, n[0], n[1], .13, .11, .12), (n[2] - .05, n[0], n[1], .205, .135, .145), (5.85, .37, -.05, .225, .18, .18), (5.55, .385, -.01, .225, .20, .18), (5.0, .39, .0, .225, .20, .19)], [(-pi, 5.25), (-120 * d, 5.45), (-60 * d, 5.60), (-15 * d, 5.45), (18 * d, 5.22), (35 * d, 5.34), (70 * d, 5.12), (110 * d, 5.05), (pi, 5.25)],
        [(((0, 5.80), (-35 * d, 5.92), (-75 * d, 6.06)), .035, .04), (((5 * d, 5.84), (-10 * d, 5.98), (-25 * d, 6.08)), .025, .03), (((25 * d, 5.82), (55 * d, 5.95), (80 * d, 6.02)), .035, .04), (((-2 * d, 5.74), (-30 * d, 5.60), (-60 * d, 5.52)), .03, .04), (((8 * d, 5.72), (0, 5.5), (-6 * d, 5.2)), .04, -.035), (((18 * d, 5.72), (24 * d, 5.5), (22 * d, 5.1)), .05, .035), (((26 * d, 5.75), (48 * d, 5.5), (56 * d, 5.0)), .045, .045), (((32 * d, 5.80), (75 * d, 5.65), (92 * d, 5.0)), .04, .05),
         (((110 * d, 6.05), (135 * d, 5.7), (180 * d, 5.35)), .045, .05), (((112 * d, 6.02), (128 * d, 5.6), (142 * d, 5.0)), .035, .04), (((115 * d, 6.08), (165 * d, 5.9), (215 * d, 5.7)), .035, .045)], th=.08, k=.008)
    q = np.linspace(0, 2 * pi, 25); T(n + np.stack([.108 * np.sin(q), -.02 - .100 * np.cos(q), .055 + .035 * -np.cos(q)], 1), .020, .016, None, .008, 2)
    for s_, e, t, r in ((sL, J('foreL'), .80, .085), (sR, J('foreR'), .85, .085)): garb(F, [s_ - unit(e - s_) * .03, s_ + (e - s_) * t * .5, s_ + (e - s_) * t], [r * .95, r, r * 1.08], ((.1, .8, .7, -.7, .015, .04), (.3, -1.2, .95, .5, .018, .04)), -Y, .018, k=.02)
    # bare forearm, fist, torch: a tapering stem, a thick round rim, a flame of several tongues that licks to one side
    f = (J('index1L') + J('little1L')) / 2 + unit(A(.75, -.55, -.3)) * .035; u = unit(A(.06, -.05, 1)); e, w = J('foreL'), J('handL'); T([e + (sL - e) * .5, e, e + (w - e) * .35, e + (w - e) * .7, w], [.080, .056, .058, .046, .036], k=.02)
    T([f - u * .26, f + u * .17], [.019, .036], k=.004); E(f + u * .185, (.078, .078, .026), .008); T([f + u * .13, f + u * .175], [.036, .052], k=.01); fist(F, w, f, u, A(-.30, 1, 0), (.027, .027), .018, .034, ((-1.05, .2, 1.0), (-.95, -.75, 1.2), (.0, -1.25, .9)))
    for p, w in ((((0, 0, .18), (-.008, 0, .25), (.010, .0, .33), (.062, 0, .43)), .050), (((.030, -.025, .18), (.048, -.034, .25), (.048, -.026, .31), (.092, -.02, .385)), .026), (((-.030, -.022, .18), (-.050, -.030, .24), (-.028, -.034, .31), (.004, -.03, .385)), .026), (((.0, -.042, .18), (.002, -.058, .23), (.022, -.050, .28), (.044, -.045, .335)), .022), (((-.020, .035, .18), (-.040, .044, .25), (-.018, .04, .32), (.016, .03, .40)), .026), (((.030, .030, .18), (.036, .050, .24), (.046, .036, .30), (.080, .03, .35)), .026)): T([f + A(*q) for q in p], w * np.interp(np.linspace(0, 1, len(p)), [0, .35, .7, 1], [.95, 1.05, .8, .36 if w < .04 else .24]), k=.004)
    return F
def genius_head(h=.012): return genius(h, ((.04, -.62, 5.95), (.72, .24, 6.72)))
def genius_torch(h=.010): return genius(h, ((.30, -.45, 5.90), (1.02, .25, 7.16)))      # raised arm, fist, torch

if __name__ == '__main__':
    for f, lo, hi in ((general, (-.90, -1.0, 4.6), (.75, .60, 8.95)), (genius, (0, -.5, 4.6), (1.0, .4, 7.12))): v = np.asarray(f(.04).mesh()[0]); print(f.__name__, v.min(0).round(2), v.max(0).round(2)); assert (v.min(0) > lo).all() and (v.max(0) < hi).all() and v[:, 2].min() < 4.70      # stands on the plate, stays in its place
