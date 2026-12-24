# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Chafariz do Carmo: the fountain in Largo do Carmo. Sizes from seven photos solved together (cache/fountain/fit.py), scale from the map and the laser scan.
python3 tools/slot.py blender -b --factory-startup -P parts/carmo/fountain.py [-- --shots 28,30]     fountain.glb, data/fountain.json (and test pictures from the cameras of those photos)
python3 tools/slot.py blender -b --factory-startup -P parts/carmo/fountain.py -- --far               fountain_far.glb
Own frame: x towards the west side (the face seen with the church behind it), z = 0 on top of the upper step."""
import json, math, pathlib, struct, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, noise
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; OUT = HERE / 'cache/fountain'; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from kit import FAR, L, Mesh, tube, lathe, inset, ball, loft
import mesh as K, mats, tex
from tex import fbm, smooth, hexc, save
CENTRE, TOP, TURN = (-185.63, -158.12), 32.28, 187.85          # middle of the pool of the simple city; top of the upper step; the church stands square to it
PLACE = Matrix.Translation((*CENTRE, TOP)) @ Matrix.Rotation(math.radians(TURN), 4, 'Z')
R1, R2, STEP = 2.45, 2.99, .18
RND = np.random.default_rng(1771); tex.TEX = OUT

# ---------- shapes
def grid(m, P, mat='lioz', cu=False, cv=False, tint=(1, 1, 1), caps=False):
    P = np.asarray(P, float); n, k = P.shape[:2]
    f = [[i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(n - (not cu)) for j in range(k - (not cv))]
    if caps: f += [list(range(k))[::-1], [(n - 1) * k + j for j in range(k)]]
    return m.add(P.reshape(-1, 3), f, mat, True, tint)
def turned(m, src, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); t = Mesh(); t.join(src); t.v = [(x * c - y * s, x * s + y * c, z) for x, y, z in t.v]; m.join(t)
def rings(m, plan, prof, mat='lioz', tint=(1, 1, 1)):
    """Closed plan (counterclockwise) stacked along a profile [(outward, z)...], shut on top."""
    grid(m, [[(*p, z) for p in inset(plan, -o)] for o, z in prof], mat, cv=True, tint=tint); n = len(plan); m.add([(*p, prof[-1][1]) for p in inset(plan, -prof[-1][0])], [list(range(n))], mat, True, tint)
def block(m, x0, x1, y0, y1, z0, z1, b=.008, mat='lioz', tint=(1, 1, 1)): rings(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(0, z0), (0, z1 - b), (-b, z1)] if b else [(0, z0), (0, z1)], mat, tint)

FRONT = [(0, -.31), (.012, -.295), (.012, -.20), (-.016, -.18), (-.016, -.165), (.004, -.15)]; FRONT += [(a, -t) for a, t in FRONT[::-1]]
SIDE = [(1.775, .31, 0), (1.735, .325, 0), (1.70, .31, 0), (1.685, .283, 1), (1.455, .283, 1), (1.44, .31, 0), (1.40, .325, 0), (1.36, .31, 0), (1.335, .275, 0), (1.27, .27, 0), (1.25, .23, 0)]
SCROLL = [(1.80, 1.80), (1.803, 1.60), (1.82, 1.42), (1.86, 1.27), (1.93, 1.14), (2.0, 1.04), (2.04, .95), (2.035, .87), (1.99, .80), (1.92, .775), (1.85, .77)]
def pillar():
    m = Mesh()
    ped = [(1.27, -.30), (1.30, -.345), (1.57, -.345), (1.60, -.315), (1.93, -.315), (1.93, .315), (1.60, .315), (1.57, .345), (1.30, .345), (1.27, .30)]
    course = lambda z: [(0, z - .012), (-.018, z - .008), (-.018, z + .008), (0, z + .012)]
    rings(m, ped, [(.075, -.03), (.075, .15), (.055, .18), (.05, .20), (.02, .235), (0, .25), *course(.38), *course(.51), (0, .625), (.02, .635), (.025, .655), (.055, .665), (.075, .69), (.075, .72), (.05, .745), (.045, .765), (.0, .77)])
    sec = [(1.80 + a, t, 0) for a, t in FRONT] + SIDE + [(r, -t, p) for r, t, p in SIDE[::-1]]
    rough = noise.noise
    rows = [.765, .955, .975, *np.linspace(1.3, 3.65, 10), 3.86, 3.88, 4.26]; P = []
    for z in rows:
        inn = .975 <= z <= 3.86; P.append([(r - (.02 * rough(Vector((t * 9, z * 3, 1))) if r < 1.3 else 0), math.copysign(.31 if p and not inn else abs(t), t), z) for r, t, p in sec])
    grid(m, P, cv=True, tint=[(k, k * .96, k * .88) for _ in P for r, t, p in sec for k in [.42 if abs(r - 1.784) < .002 or abs(r - 1.335) < .002 else .85 if p else 1]])
    grid(m, [[(r + a, t * 1.03, z) for a, t in FRONT] for r, z in SCROLL], tint=[(k, k * .96, k * .88) for _ in SCROLL for a, t in FRONT for k in [.42 if a < 0 else 1]])                         # the volute at its foot
    for s in (-1, 1):
        q = [(r, s * .3193, z) for r, z in SCROLL] + [(1.775, s * .3193, .79), (1.775, s * .3193, 1.70)]; hub = (1.90, s * .3193, .93); m.add(q + [hub], [[i, i + 1, len(q)] for i in range(len(q) - 1)] + [[len(q) - 1, 0, len(q)]], 'lioz', True)
        w = [(1.785, 1.52), (1.80, 1.36), (1.85, 1.21), (1.93, 1.07), (1.968, .95), (1.945, .855), (1.875, .815), (1.80, .845), (1.785, .92), (1.815, .968), (1.86, .972), (1.89, .935), (1.88, .89)]
        w = [w[0]] + [tuple(np.array(a) * (1 - t) + np.array(b) * t) for a, b in zip(w, w[1:]) for t in (.25, .75)] + [w[-1]]          # corners cut once: a round band
        tube(m, [(r, s * .318, z) for r, z in w], np.interp(np.linspace(0, 1, len(w)), [0, .35, .7, 1], [.004, .024, .020, .013]), 'lioz', 5, True); ball(m, (1.845, s * .32, .91), (.036, .034, .036), 'lioz', 8, 5)
    tri = [(0, -.15), (.05, -.15), (.05, -.085), (.022, -.06), (.05, -.035), (.05, .035), (.022, .06), (.05, .085), (.05, .15), (0, .15)]
    grid(m, [[(1.80 + a, t * k, z) for a, t in tri] for z, k in ((3.80, .93), (3.95, .93), (4.10, 1.), (4.22, 1.12))], caps=True)
    block(m, 1.78, 1.875, -.155, .155, 3.745, 3.80)
    for t in (-.1, 0, .1): m.add([(1.79, t - .045, 3.745), (1.87, t - .045, 3.745), (1.87, t + .045, 3.745), (1.79, t + .045, 3.745), (1.81, t, 3.655)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'lioz')
    corn = lambda o: [(1.30, -.22), (1.715, -.22), (1.715, -.31 - o), (1.80 + o * .75, -.31 - o), (1.80 + o * .75, -.21 - o * .6), (1.85 + o, -.21 - o * .6), (1.85 + o, .21 + o * .6), (1.80 + o * .75, .21 + o * .6), (1.80 + o * .75, .31 + o), (1.715, .31 + o), (1.715, .22), (1.30, .22)]          # it ends at the lips of the two arches
    prof = [(-.02, 4.19), (.03, 4.20), (.035, 4.225), (.02, 4.235), (.04, 4.275), (.08, 4.305), (.085, 4.325), (.14, 4.335), (.145, 4.425), (.13, 4.432), (.15, 4.46), (.185, 4.49), (.19, 4.545), (.0, 4.57)]; shade = [.5, .9, .5, .3, .6, .7, .25, .35, .9, .25, .5, .6, .45, .5]; grid(m, [[(*q, z) for q in corn(o)] for o, z in prof], cv=True, tint=[(k, k, k * .95) for k in shade for _ in range(12)]); m.add([(*q, 4.57) for q in corn(0)], [list(range(12))], 'lioz')
    block(m, 1.45, 1.985, -.235, .235, 4.55, 4.65); block(m, 1.63, 1.96, -.165, .165, 4.65, 4.77)
    return m
def obelisk():
    m = Mesh(); c = (1.80, 0, 0); lathe(m, [(.10, 4.76), (.105, 4.785), (.06, 4.80), (.052, 4.83), (.085, 4.85), (.105, 4.885), (.09, 4.925), (.055, 4.94), (.055, 4.97)], c, 'lichen', 12)
    loft(m, 1.80, 0, [(.12, 0), (.16, .012), (.165, .035), (.072, .66), (.065, .675), (.085, .69), (.10, .73), (.075, .745), (.045, .75), (.03, .775)], 4.95, 8, .5, 'lichen'); ball(m, (1.80, 0, 5.79), (.055, .055, .06), 'lichen', 10, 7); return m

SEC = [(0, 0), (.07, 0), (.08, -.03), (.098, -.03), (.108, -.014), (.362, -.014), (.372, -.03), (.39, -.03), (.40, 0), (.47, 0), (.485, .018), (.52, .03), (.55, .016), (.63, .012), (.70, .03), (.735, .055), (.79, .06), (.81, .088), (.89, .10), (.905, .13), (.985, .14)]
def arch_lines(w):
    s, c = math.sin(w), math.cos(w); return np.array([1.14 + .17 * s, .715 * c, 3.95 + .74 * s]), np.array([1.50 + .33 * s, 1.05 * c, 4.31 + .92 * s])
def face(w, s, n):
    """Point on the splayed front of an arch: w along it, s from the opening (0) to the lip (1), n out of the stone."""
    I, O = arch_lines(w); a, b = arch_lines(w - .01), arch_lines(w + .01); T = (b[0] + b[1] - a[0] - a[1]); N = np.cross(T, O - I); N /= np.linalg.norm(N); N = N if N @ (1, -math.cos(w), -math.sin(w)) > 0 else -N; return I + (O - I) * s + N * n
def arch():
    m = Mesh(); d = math.radians; half = [0, 5.5, 6, 8, 8.6, *np.linspace(16, 66, 7), 73.4, 74, 76, 76.5, 83]; W = [d(a) for a in half] + [d(90)] + [d(180 - a) for a in half[::-1]]; P = []
    for w in W:
        a = abs(math.degrees(w) - 90); inn = 13.8 < a < 84.2; cut = a > 81.9 or a < 16.1; s, c = math.sin(w), math.cos(w); row = [face(w, q, 0 if n < 0 and not inn else -.03 if n < 0 and cut else n) for q, n in SEC]; r = lambda k: .022 * noise.noise(Vector((w * 5, k, 4))) + .022 * noise.noise(Vector((w * 13, k, 9)))
        row += [row[-1] + (-.015, .035 * c, .035 * s), np.array([1.55 + .15 * s, 1.09 * c, 4.39 + (.95 + r(1)) * s]), np.array([1.24 - .06 * s, 1.06 * c, 4.36 + (.93 + r(2)) * s]), np.array([1.05 + .06 * s + r(3), .98 * c, 4.27 + .92 * s]), np.array([1.0 + .16 * s + r(5), .80 * c, 4.02 + .80 * s])]; P.append(row)
    S = [(1, 1, 1) if n > .05 or q > .95 else (.74, .62, .47) if n < 0 else (.45, .36, .25) if q in (.40, .485, .735) else (.86, .76, .62) for q, n in SEC] + [(.8, .8, .8)] * 5
    edge = lambda w: 13.8 < abs(math.degrees(w) - 90) < 16.1 or 81.9 < abs(math.degrees(w) - 90) < 84.2
    grid(m, P, cv=True, caps=True, tint=[(.30, .24, .16) if n < 0 and (edge(w) or n < -.02) else c for w in W for c, (q, n) in zip(S, SEC + [(0, 0)] * 5)])
    k = [(q, n, h) for q, n, h in ((-.01, .0, .105), (-.01, .035, .105), (.04, .04, .11), (.06, .022, .085), (.40, .022, .105), (.42, .04, .135), (.50, .04, .14))]          # keystone with its sunk panel
    grid(m, [[face(math.pi / 2 + e * h, q, n) for q, n, h in k] for e in (1, .8, .72, -.72, -.8, -1)]); return m

DOME = [(1.63, 4.55, .40), (1.62, 4.95, .41), (1.57, 5.28, .42), (1.48, 5.55, .42), (1.34, 5.78, .42), (1.16, 5.96, .41), (.98, 6.10, .40), (.86, 6.17, .43), (.75, 6.225, .53), (.68, 6.255, .69), (.5, 6.315, .504), (.25, 6.36, .254), (.02, 6.37, .024)]
def rib():
    m = Mesh(); D = np.array(DOME); q = np.linspace(0, len(D) - 1, 2 * len(D) - 1); e = np.pad(D, ((1, 1), (0, 0)), 'reflect', reflect_type='odd'); i = np.minimum(q.astype(int), len(D) - 2); f = (q - i)[:, None]; a, b, c, d = (e[i + j] for j in range(4)); D = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))          # a smooth curve through the measured points
    D[:, 2] = np.interp(q, np.arange(len(DOME)), [h for *_, h in DOME])          # the width stays straight between them, or its edge turns wavy
    t = np.gradient(D[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.c_[t[:, 1], -t[:, 0]]; P = []
    zr = lambda r: np.interp(-r, -D[:, 0], D[:, 1])
    for (r, z, h), n in zip(D, N):
        w = float(np.clip((1.3 - r) / .5, 0, 1)); f = float(np.clip((r - .3) / .3, 0, 1)); fall = lambda t: (zr(math.hypot(r, t)) - z) * w; g = float(np.clip((z - 4.6) / .5, 0, 1)) * (1 - w); bend = lambda t: (r - math.sqrt(max(r * r - t * t, 0))) * g          # round in plan above the corner block
        out = [(q * h, .035 * e * f) for q, e in ((-1, 0), (-.62, 0), (-.57, 1), (-.3, 1), (0, 1), (.3, 1), (.57, 1), (.62, 0), (1, 0))]; th = .28 * f + .22 * (1 - f)
        row = [(r + n[0] * e - bend(t), t, z + n[1] * e + fall(t)) for t, e in out] + [(max(r - n[0] * th, .01), t, z - n[1] * th + fall(t) * f) for t in (h * .86, h * .3, -h * .3, -h * .86)]; P.append(row)
    grid(m, P, cv=True); return m
def finial():
    m = Mesh(); lathe(m, [(.50, 6.2), (.50, 6.135), (.44, 6.125), (.42, 6.145), (.02, 6.15)], (0, 0, 0), 'lioz', 24)
    sq = lambda h: [(h, -h * .68), (h, h * .68), (h * .68, h), (-h * .68, h), (-h, h * .68), (-h, -h * .68), (-h * .68, -h), (h * .68, -h)]
    grid(m, [[(*p, z) for p in sq(h)] for h, z in ((.18, 6.28), (.18, 6.50), (.155, 6.52), (.15, 6.57), (.105, 6.59), (.10, 6.74), (.125, 6.76), (.125, 6.80), (.105, 6.82), (.11, 6.86), (.14, 6.93), (.20, 6.98), (.265, 7.0), (.27, 7.02), (.27, 7.09), (.24, 7.105), (.13, 7.17), (.07, 7.19))], cv=True, caps=True)
    lathe(m, [(.05, 7.17), (.06, 7.20), (.10, 7.235), (.115, 7.28), (.10, 7.32), (.06, 7.36), (.045, 7.40), (.025, 7.45), (.004, 7.47)], (0, 0, 0), 'lichen', 10)
    for i in range(8): a = math.tau * i / 8; K_leaf(m, .03 * math.cos(a), .03 * math.sin(a), 7.21, a, .42); K_leaf(m, .015 * math.cos(a + .39), .015 * math.sin(a + .39), 7.255, a + .39, .34)
    return m
def K_leaf(m, x, y, z, a, k, mat='lichen', up=1.):
    """Blunt carved leaf, 30 cm at k = 1, leaning out towards a."""
    P = lambda t, d, h: (x + k * (d * math.cos(a) - t * math.sin(a)), y + k * (d * math.sin(a) + t * math.cos(a)), z + k * h * up)
    m.add([P(-.05, .06, 0), P(.05, .06, 0), P(-.09, .15, .13), P(.09, .15, .13), P(-.04, .25, .24), P(.04, .25, .24), P(0, .27, .19), P(0, .19, .14)], [[0, 1, 7], [1, 3, 7], [3, 5, 7], [5, 6, 7], [6, 4, 7], [4, 2, 7], [2, 0, 7]], mat, True, [(.7,) * 3] * 2 + [(1,) * 3] * 5 + [(.75,) * 3])

# ---------- coat of arms, sculpted from balls and tubes, fused into one skin
def ears(m, s):
    """Scrolls and leaves of one side, laid on the body as they are: thinning would melt them."""
    spiral = lambda c, r0, r1, a0, a1, x0, x1, n: [(x0 + (x1 - x0) * k, s * (c[0] + (r0 + (r1 - r0) * k) * math.cos(a0 + (a1 - a0) * k)), c[1] + (r0 + (r1 - r0) * k) * math.sin(a0 + (a1 - a0) * k)) for k in np.linspace(0, 1, n)]
    t = lambda q, w, n=6: tube(m, q, w, 'lioz', n, True)
    t(spiral((.262, 5.285), .010, .068, 7.6, 0., 2.04, 1.99, 13) + [(1.99, s * .335, 5.22), (2.0, s * .315, 5.14), (1.97, s * .265, 5.06), (1.90, s * .205, 5.0), (1.82, s * .165, 4.95)], [.016] * 3 + list(np.linspace(.018, .034, 10)) + [.038, .042, .04, .034, .024])
    t([(2.03, s * .272, 5.27), (2.045, s * .262, 5.19), (2.03, s * .225, 5.10), (1.97, s * .17, 5.04)], [.012, .02, .022, .014], 5)
    for y, z, dy, dz, w in ((.30, 5.13, .10, .055, .024), (.275, 5.08, .125, .02, .026), (.24, 5.03, .12, -.015, .024), (.205, 4.99, .09, -.04, .018)): t([(1.97, s * y, z), (1.96, s * (y + dy * .5), z - .035 + dz * .2), (1.89, s * (y + dy), z + dz)], [w, w * 1.1, .006], 5)          # acanthus
    t([(1.82, s * .155, 4.97), (1.74, s * .185, 4.92), (1.68, s * .165, 4.86), (1.62, s * .18, 4.79), (1.60, s * .17, 4.765)], [.026, .018, .022, .024, .008])
    t(spiral((.085, 5.45), .008, .05, 7., .3, 2.09, 2.02, 10) + [(1.97, s * .15, 5.41), (1.95, s * .185, 5.37), (1.92, s * .25, 5.40)], [.014] * 3 + list(np.linspace(.018, .03, 7)) + [.032, .026, .008])
    t([(1.92, s * .13, 5.52), (1.90, s * .17, 5.45), (1.89, s * .19, 5.38), (1.88, s * .28, 5.35)], [.02, .034, .034, .008], 5)
def arms():
    raw = Mesh()
    for c, w in (((1.90, 0, 5.15), (.115, .245, .22)), ((1.95, 0, 5.15), (.12, .185, .20)), ((1.82, 0, 5.02), (.13, .185, .10)), ((1.76, 0, 4.96), (.12, .13, .09)), ((1.66, 0, 4.90), (.10, .12, .08)), ((1.90, 0, 5.36), (.09, .13, .11)), ((1.88, 0, 5.46), (.08, .11, .09))): ball(raw, c, w, 'lioz', 16, 12)
    m = K.fuse(raw, .012, 700, hollow=.5, smooth=2); [ears(m, s) for s in (-1, 1)]
    on = lambda y, z: 1.95 + .12 * math.sqrt(max(0, 1 - (y / .185) ** 2 - ((z - 5.15) / .20) ** 2)); dirt = (.40, .36, .29)
    e = [(on(.142 * math.cos(a), 5.15 + .172 * math.sin(a)) + .001, .142 * math.cos(a) * (1 - .16 * max(0, -math.sin(a))), 5.15 + .172 * math.sin(a)) for a in np.linspace(0, math.tau, 21)]; tube(m, e, .0065, 'lioz', 4, tint=dirt)          # outline of the shield
    for y, z in ((0, 5.255), (-.066, 5.165), (0, 5.165), (.066, 5.165), (0, 5.07)):          # five shields, five dots each
        x = on(y, z); w = 1.35; q = ((-.019, .024), (.019, .024), (.019, -.008), (0, -.028), (-.019, -.008)); m.add([(x + .012, y + a * w, z + b * w) for a, b in q] + [(x - .012, y + a * w * 1.3, z + b * w * 1.3) for a, b in q], [[0, 4, 3, 2, 1]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)], 'lioz', False, [(1, 1, 1)] * 5 + [dirt] * 5)
        for a, b in ((-.012, .018), (.012, .018), (0, .003), (-.010, -.012), (.010, -.012)): ball(m, (x + .012, y + a, z + b), .0065, 'lioz', 4, 3)
    for y, z in ((-.195, 5.23), (.195, 5.23), (-.205, 5.13), (.205, 5.13)):          # castles of the border
        x = 1.90 + .115 * math.sqrt(max(0, 1 - (y / .235) ** 2 - ((z - 5.15) / .21) ** 2)) + .004
        for dy, h in ((-.017, .045), (0, .058), (.017, .045)): block(m, x - .03, x + .02, y + dy - .007, y + dy + .007, z - .025, z - .025 + h, 0)
    tube(m, [(1.93, -.15, 5.0), (1.90, -.075, 4.955), (1.90, 0, 5.0), (1.90, .075, 4.955), (1.93, .15, 5.0)], [.012, .024, .028, .024, .012], 'lioz', 6, True); tube(m, [(1.83, -.10, 4.95), (1.80, -.05, 4.91), (1.80, 0, 4.93), (1.80, .05, 4.91), (1.83, .10, 4.95)], [.010, .02, .02, .02, .010], 'lioz', 5, True, dirt); ball(m, (1.86, 0, 4.955), (.03, .026, .026), 'lioz', 8, 6)
    for i in range(9):          # shell hanging over the keystone
        a = math.radians(-90 + (i - 4) * 25); q = 1 - .10 * abs(i - 4) / 4; tube(m, [(1.76, .012 * (i - 4) / 4, 4.92), (1.745, .07 * q * math.cos(a), 4.905 + .055 * math.sin(a)), (1.66, .135 * q * math.cos(a), 4.905 + .115 * math.sin(a)), (1.62, .145 * q * math.cos(a), 4.905 + .125 * math.sin(a))], [.010, .018, .026, .010], 'lioz', 5, True, [(.45, .42, .36)] * 5 + [(.8, .8, .78)] * 5 + [(1, 1, 1)] * 10)
    c = Mesh(); lathe(c, [(.10, -.02), (.135, -.012), (.15, 0), (.158, .012), (.15, .024), (.15, .05), (.165, .062), (.165, .078), (.15, .085), (.12, .07)], (0, 0, 0), 'lioz', 20); lathe(c, [(.137, -.022), (.137, -.012), (.01, -.008)], (0, 0, 0), 'dark', 14)
    for i in range(8):
        a = math.tau * i / 8; q = [(.15, .08), (.18, .115), (.192, .16), (.172, .205), (.11, .228), (.02, .205)]
        tube(c, [(r * math.cos(a), r * math.sin(a), z) for r, z in q], [.015, .021, .023, .022, .018, .014], 'lioz', 5); [ball(c, (q[j][0] * 1.06 * math.cos(a), q[j][0] * 1.06 * math.sin(a), q[j][1] + .008), (.012,) * 3, 'lioz', 5, 3) for j in (1, 2, 4)]
        b = a + math.pi / 8; K_leaf(c, .118 * math.cos(b), .118 * math.sin(b), .07, b, .30, 'lioz', 1.25); K_leaf(c, .13 * math.cos(a), .13 * math.sin(a), .07, a, .26, 'lioz', .8); ball(c, (.157 * math.cos(b), .157 * math.sin(b), .037), (.014,) * 3, 'lioz', 5, 3)
    ball(c, (0, 0, .14), (.148, .148, .075), 'lioz', 10, 5, tint=(.34, .32, .28)); ball(c, (0, 0, .215), (.034, .034, .024), 'lioz', 8, 6); m2 = Mesh(); m2.join(c); t = math.radians(10); m2.v = [(1.93 + (x * math.cos(t) + z * math.sin(t)), 1.0 * y, 5.50 + 1.02 * (z * math.cos(t) - x * math.sin(t))) for x, y, z in m2.v]; m.join(m2)          # crown, nodding forward
    return m

# ---------- block, lantern, basins, steps
OCT = [(.79, -.285), (.79, .285), (.285, .79), (-.285, .79), (-.79, .285), (-.79, -.285), (-.285, -.79), (.285, -.79)]
def shaft():
    m = Mesh()
    for i in range(8):
        a, b = np.array(OCT[i]), np.array(OCT[(i + 1) % 8]); front = i % 2 == 0; u0, u1 = ((0, .5) if front else (.5, 1)); Z = np.linspace(-.02, 1.81, 8)
        m.add([(*(a + (b - a) * t), z) for z in Z for t in (0, .5, 1)], [[j * 3 + q, j * 3 + q + 1, j * 3 + q + 4, j * 3 + q + 3] for j in range(7) for q in (0, 1)], 'shaft', False, uv=[(u0 + (u1 - u0) * t, (z + .02) / 1.83) for z in Z for t in (0, .5, 1)])
    rings(m, OCT, [(0, 1.795), (.012, 1.80), (.015, 1.82), (.05, 1.845), (.10, 1.875), (.15, 1.925), (.165, 1.95), (.185, 1.955), (.187, 2.035), (.18, 2.045), (-.01, 2.06)])
    rings(m, OCT, [(-.0, 2.04), (.0, 2.205), (-.01, 2.215), (-.18, 2.27), (-.32, 2.35), (-.40, 2.37)])
    return m
def lantern():
    m = Mesh(); o = lambda a, h: [(a, -h), (a, h), (h, a), (-h, a), (-a, h), (-a, -h), (-h, -a), (h, -a)]
    grid(m, [[(*p, z) for p in o(a, h)] for a, h, z in ((.445, .20, 2.33), (.445, .20, 2.475), (.46, .205, 2.485), (.465, .205, 2.51), (.45, .20, 2.525), (.36, .20, 2.535), (.33, .19, 2.62), (.285, .165, 2.8), (.24, .14, 3.0), (.205, .12, 3.2), (.182, .105, 3.4), (.172, .10, 3.56), (.18, .105, 3.575), (.20, .11, 3.60), (.205, .11, 3.63), (.17, .10, 3.645), (.15, .08, 3.68))], cv=True)
    strap = [(.20, 3.52), (.208, 3.30), (.232, 3.10), (.28, 2.93), (.345, 2.81), (.42, 2.74), (.462, 2.67), (.458, 2.59), (.415, 2.545), (.34, 2.535)]; hw = [.10, .105, .115, .13, .145, .155, .16, .16, .16, .16]; one = Mesh()
    grid(one, [[(x + a, t * h, z) for t, a in ((-1, 0), (-.93, .01), (-.75, .01), (-.70, -.006), (.70, -.006), (.75, .01), (.93, .01), (1, 0))] for (x, z), h in zip(strap, hw)])
    for s in (-1, 1):
        one.add([(x, s * h, z) for (x, z), h in zip(strap, hw)] + [(.16, s * .15, 2.535), (.12, s * .09, 3.52)], [list(range(12))], 'lioz', True); w = [(.24, 2.98), (.30, 2.83), (.385, 2.73), (.425, 2.66), (.405, 2.59), (.355, 2.585), (.335, 2.63), (.365, 2.665)]; tube(one, [(x, s * h, z) for (x, z), h in zip(w, (.125, .143, .158, .162, .162, .162, .162, .162))], [.004] + [.010] * 7, 'lioz', 5); ball(one, (.372, s * .162, 2.625), (.02, .014, .02), 'lioz', 6, 4)
    d = Mesh()
    for c, w in (((.36, 0, 2.87), (.10, .118, .085)), ((.41, 0, 2.845), (.075, .10, .05)), ((.40, .052, 2.935), (.055, .045, .038)), ((.40, -.052, 2.935), (.055, .045, .038)), ((.36, 0, 2.80), (.08, .10, .06))): ball(d, c, w, 'lioz', 14, 10)
    tube(d, [(.35, 0, 2.93), (.285, .014, 3.02), (.248, -.018, 3.11), (.225, .014, 3.20), (.212, 0, 3.27)], [.098, .076, .058, .040, .02], 'lioz', 10, True); one.join(K.fuse(d, .0085, 620, hollow=.8, smooth=2))
    q = [(.385, 2.99), (.40, 3.035), (.34, 3.04), (.345, 3.09), (.295, 3.10), (.30, 3.145), (.26, 3.16), (.262, 3.20), (.236, 3.225), (.225, 3.28)]; one.add([(x, .014 * (-1) ** (i // 2), z) for i, (x, z) in enumerate(q)] + [(x - .05, s * .022, z - .02) for s in (-1, 1) for x, z in q], [[i, i + 1, 10 * k + i + 1, 10 * k + i][::(1, -1)[k - 1]] for k in (1, 2) for i in range(9)], 'lioz', False)          # crest along the back
    lip = lambda z, x, w, r: tube(one, [(x - .10, -w, z - .012), (x - .035, -w * .82, z), (x, -w * .4, z + .006), (x + .008, 0, z + .012), (x, w * .4, z + .006), (x - .035, w * .82, z), (x - .10, w, z - .012)], r, 'lioz', 7, True); lip(2.842, .475, .115, [.014, .024, .028, .032, .028, .024, .014]); lip(2.752, .47, .112, [.012, .02, .024, .025, .024, .02, .012]); ball(one, (.41, 0, 2.795), (.06, .10, .035), 'dark', 12, 6)
    for s in (-1, 1):
        ball(one, (.418, s * .092, 2.893), (.028, .026, .028), 'lioz', 8, 6); tube(one, [(.36, s * .115, 2.92), (.405, s * .115, 2.935), (.44, s * .085, 2.925), (.455, s * .05, 2.90)], [.008, .015, .016, .010], 'lioz', 5, True)
        for i in range(4): tube(one, [(.365, s * .10, 2.79 + .02 * i), (.375, s * .145, 2.785 + .032 * i), (.36, s * .185, 2.785 + .042 * i)], [.014, .015, .006], 'lioz', 5, True)
    for i in range(5): a = math.radians(90 + (i - 2) * 34); tube(one, [(.196, 0, 3.38), (.216, .04 * math.cos(a), 3.38 + .045 * math.sin(a)), (.226, .085 * math.cos(a), 3.39 + .10 * math.sin(a))], [.008, .017, .010], 'lioz', 5, True)
    tube(one, [(.205, .038, 3.38), (.205, .034, 3.30), (.205, 0, 3.275), (.205, -.034, 3.30), (.205, -.038, 3.38)], .007, 'lioz', 4)
    for s in (-1, 1): tube(one, [(.20, s * .075, 3.40), (.207, s * .07, 3.28), (.213, s * .035, 3.22), (.213, s * .012, 3.245), (.213, s * .03, 3.26)], .008, 'lioz', 4)
    for q in range(4): turned(m, one, 90 * q)
    grid(m, [[(r * (1 + e * abs(math.cos(4 * w))) * math.cos(w), r * (1 + e * abs(math.cos(4 * w))) * math.sin(w), z) for w in np.arange(48) * math.tau / 48] for r, z, e in ((.155, 3.655, 0), (.15, 3.68, 0), (.19, 3.70, .05), (.228, 3.74, .10), (.232, 3.785, .11), (.20, 3.835, .10), (.13, 3.87, .05), (.085, 3.885, 0), (.075, 3.90, 0))], cv=True); lathe(m, [(.08, 3.895), (.085, 3.915), (.06, 3.95), (.035, 3.975), (.033, 4.0), (.04, 4.02), (.025, 4.055), (.002, 4.07)], (0, 0, 0), 'lioz', 12)
    return m
def basin_plan():
    """One basin serves two faces and wraps the corner between them; seen along its own diagonal."""
    a = [(1.06, .30), (1.12, .285), (1.16, .23), (1.20, .11), (1.205, 0.), (1.195, -.11), (1.165, -.21), (1.115, -.285)]; c, s = math.cos(math.pi / 4), math.sin(math.pi / 4)
    mid = [(.985 + .165 * math.cos(w), 1.13 * t) for t, w in ((.44, 1.05), (.33, .55), (.17, .2), (0, 0), (-.17, -.2), (-.33, -.55), (-.44, -1.05))]          # in the frame of the corner
    q = a + [(x * c + y * s, -x * s + y * c) for x, y in mid] + [(-y, -x) for x, y in a[::-1]]; return q[::-1], [(-.30, -.74), (.27, -.74), (.74, -.27), (.74, .30)]
def basins(m, lids, mat='lioz'):
    out, back = basin_plan(); plan = np.array(out + back); n = len(out)
    prof = [(.055, -.03), (.055, .12), (.035, .15), (.0, .17), (-.012, .20), (.01, .25), (.028, .31), (.018, .37), (-.012, .42), (-.018, .435), (.018, .45), (.03, .475), (.02, .505), (-.055, .51), (-.075, .49), (-.085, .30)]; t = [(.92, .86, .76)] * 6 + [(1, 1, 1)] * 7 + [(.62, .56, .46)] + [(.40, .36, .28)] * 2
    one = Mesh(); P = [[(*p, z) for p in inset(plan, -o)] for o, z in prof]; k = len(plan); grid(one, P, mat, cv=True, tint=[c for c in t for _ in range(k)]); one.add([(*p, .30) for p in inset(plan, .085)], [list(range(k))], mat, True, (.36, .32, .24))
    c, s = math.cos(math.pi / 4), math.sin(math.pi / 4); w = Mesh(); q = inset(plan, .03); lid = [tuple(p) for p in q if p[1] > -.62 and p[0] > .5]; m_ = np.mean(lid, 0); lid.sort(key=lambda p: math.atan2(p[1] - m_[1], p[0] - m_[0])); rings(w, lid, [(-.01, .500), (-.01, .508), (-.014, .511)], 'sheet')          # dry since long: a weathered sheet lies on the corner, the rest is open and dark, one iron bar across (photos 28, 35)
    tube(w, [(.36, -.92, .497), (.22, -1.17, .503)], .014, 'sheet', 4); tube(w, [(-.24, -1.10, .492), (.26, -1.08, .496)], .016, 'sheet', 4)
    for i in (7, 15): tube(one, [(*inset(plan, -o - .001)[i], z) for o, z in prof[1:13]], .0035, mat, 4, tint=(.22, .17, .11))          # joints of the three stones
    for q in (0, 180): turned(m, one, q); turned(lids, w, q)
def slabs(m, r0, r1, z, h, n, seed, seg=6):
    r = np.random.default_rng(seed); e = (np.arange(n) + r.uniform(-.18, .18, n)) * math.tau / n
    for i in range(n):
        a, b = e[i], e[(i + 1) % n] + (math.tau if i == n - 1 else 0); g = .0045; dz, dr, tilt = r.normal(0, .004), r.normal(0, .004), r.normal(0, .004); c = np.array([(1, .96, .90), (.98, .89, .76), (.92, .91, .88), (.96, .90, .85)])[r.integers(4)] ** 2 * r.uniform(.6, .95); R = r1 + dr
        W = np.linspace(a, b, seg + 1); off = lambda rad: np.linspace(g / rad, -g / rad, seg + 1); pr = [(r0, z - .03), (r0 + .004, z), ((r0 + R) / 2, z + .002), (R - .012, z), (R - .004, z - .004), (R, z - .013), (R - .004, z - h * .8), (R - .01, z - h - .02)]
        grid(m, [[(rad * math.cos(w + o), rad * math.sin(w + o), y + dz + tilt * (w - a) / (b - a)) for rad, y in pr] for w, o in zip(W, off(R))], 'step', tint=np.array([c * k * (.55 if y < z - .05 else 1) for _ in W for (rad, y), k in zip(pr, (.6, .8, 1, 1, 1.05, .95, .7, .5))]).tolist(), caps=True)
def steps():
    m = Mesh(); slabs(m, 1.98, R1, 0, STEP, 11, 5); slabs(m, 2.40, R2, -STEP, .9, 13, 8); slabs(m, 1.34, 1.975, -.004, .1, 9, 11, 4); slabs(m, .70, 1.335, -.004, .1, 7, 12, 4)
    lathe(m, [(R1 - .02, -.5), (R1 - .02, -.022), (.05, -.022)], (0, 0, 0), 'dark', 40); lathe(m, [(R2 - .015, -1.), (R2 - .015, -STEP - .03), (2.2, -STEP - .03)], (0, 0, 0), 'dark', 48); return m
def turn_out(src, x, z): t = Mesh(); t.join(src); t.v = [(x + c, b, z - a) for a, b, c in t.v]; return t          # stands on a wall instead of on the ground
def metal(m):
    t = Mesh(); a = .764; F = [(.0, .0), (.0, 1.80), (.335, 1.80), (.335, .0)]
    for y0, y1, z0, z1, x in ((-.335, -.295, 0, 1.80, .025), (.295, .335, 0, 1.80, .025), (-.335, .335, 1.755, 1.80, .025), (-.335, .335, 0, .04, .02), (-.295, .295, .04, 1.755, .008)): block(t, a - .02, a + x, y0, y1, z0, z1, .004, 'iron')
    for z in (.62, 1.18): block(t, a, a + .014, -.29, .29, z, z + .03, .003, 'iron')
    block(t, a, a + .035, .20, .23, .86, 1.0, .006, 'iron'); block(t, a, a + .011, -.13, .12, 1.32, 1.60, .003, 'iron'); 
    chips = np.random.default_rng(12)
    for i in range(26):          # flaked paint, most of it at the edges and low down
        y = chips.uniform(-.28, .28) if i % 3 == 0 else (-1) ** i * chips.uniform(.27, .32); z = 1.72 * chips.uniform(0, 1) ** 1.5 + .05; k = chips.uniform(.003, .013); x = a + (.0262 if abs(y) > .296 else .0092); g = np.sort(chips.uniform(0, math.tau, 6)); e = chips.uniform(.5, 1.2, 6); t.add([(x, y + k * v * math.cos(w), z + 1.6 * k * v * math.sin(w)) for w, v in zip(g, e)], [list(range(6))], 'lioz', False, (.8, .8, .78))
    turned(m, t, 45)
    for q in range(4):
        d = Mesh(); ring = [(.10, .775), (.10, .802), (.09, .812), (.06, .812), (.052, .80), (.03, .80)]; w = np.arange(20) * math.tau / 20; grid(d, [[(x, r * math.cos(b), 1.155 + r * math.sin(b)) for b in w] for r, x in ring], cv=True); lathe(t2 := Mesh(), [(.05, 0), (.052, .018), (.04, .026), (.026, .026), (.024, .008), (.002, .006)], (0, 0, 0), 'brass', 12); d.join(turn_out(t2, .80, 1.155)); tube(d, [(.80, 0, 1.155), (.838, .012, 1.15)], .011, 'brass', 7, True)
        turned(m, d, 90 * q)

# ---------- pictures of the stone
def paint():
    n, S = 1024, 1.6; tex.R = np.random.default_rng(31); a, b, g, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.2, 14), fbm(n, n, 1.6, 6), fbm(n, n, .7, 80); px = S / n
    nor = lambda h, s: (lambda k: (lambda v: v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5)(np.stack([-np.clip((np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, -1.6, 1.6), -np.clip((np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k, -1.6, 1.6), np.ones_like(h)], 2)))(h.shape[0] / s / 2)
    c1, c2 = fbm(n, n, 1.45, 24), fbm(n, n, 1.45, 24); web = lambda q, w: np.clip(1 - np.abs(q) / w, 0, 1); vein = np.maximum(web(c1, .10) * smooth(-.6, .8, g), web(c2, .09) * smooth(-.4, 1., b))          # Lioz: pale limestone in a net of ochre veins
    c = hexc('cdcac2') * (1 + .035 * a + .025 * b + .02 * f)[..., None]; c += (.45 * smooth(.3, 1.9, g + .4 * b))[..., None] * (hexc('c3b49a') - c); c += (.62 * vein)[..., None] * (hexc('8d7450') - c); c += (.30 * smooth(.5, 2.1, fbm(n, n, 1.1, 9) + .3 * f))[..., None] * (hexc('77736a') - c); pits = smooth(1.35, 2.1, .75 * fbm(n, n, 1.0, 30) + .6 * b); c += (.45 * pits)[..., None] * (hexc('6e6350') - c); save(c, 'lioz_c', 80); save(nor(.0006 * b + .00018 * f + .0009 * g - .0010 * vein - .0026 * pits, S), 'lioz_n', 20); save(c.reshape(256, 4, 256, 4, 3).mean((1, 3)), 'far_c', 75)
    n, S = 512, .8; a, b, g, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.3, 9), fbm(n, n, 1.5, 5), fbm(n, n, .8, 60); hole = smooth(.55, 1.7, b + .35 * f); crust = smooth(.4, 1.6, g + .3 * f)          # inner faces: the skin has gone, holes and black crusts (photos 14, 16, 33)
    c = hexc('b9b2a4') * (1 + .10 * b + .06 * f + .05 * a)[..., None]; c += (.62 * crust)[..., None] * (hexc('4b4840') - c); c += (.75 * hole)[..., None] * (hexc('3a352c') - c); save(c, 'worn_c', 58); save(nor(.004 * b + .0012 * f + .006 * g - .009 * hole, S), 'worn_n', 20)
    h, w = 1024, 1024; y, x = (np.mgrid[0:h, 0:w].astype(np.float32) + .5); z = y / h * 1.83 - .02; u = x / w; left = u < .5; m = np.where(left, (u * 2 - .5) * .57, (u * 2 - 1.5) * .714); a, b, g, f = fbm(h, w, 1.8, 2), fbm(h, w, 1.2, 12), fbm(h, w, 1.6, 5), fbm(h, w, .7, 80); s1, s2 = tex.aniso(h, w, 1.5, 10, 3), tex.aniso(h, w, 1.3, 16, 8)
    joint = smooth(.0045, .0015, np.abs(z - 1.095 + .001 * b)); joint = np.maximum(joint, left * smooth(.0045, .0015, np.abs(m + np.where(z > 1.095, .235, -.19) + .002 * a)))
    c = hexc('d8d0bf') * (1 + .030 * a + .02 * b + .012 * f)[..., None]; c *= np.where(z > 1.095, 1., .965)[..., None]; c += (.35 * smooth(.2, 2., g))[..., None] * (hexc('c8b58f') - c); c += (.45 * web(fbm(h, w, 1.5, 10), .035) * smooth(.2, 1.4, a))[..., None] * (hexc('9a8462') - c)
    c += (.5 * smooth(.9, 2.4, s2 + .5 * a) * smooth(1.2, 1.8, z))[..., None] * (hexc('6b6455') - c)          # black runs below the cornice
    damp = np.clip(1.08 * smooth(1.08, .70, z) * smooth(.21 + .03 * a, .06, np.abs(m) - .02 * s1) * left + .55 * smooth(.62, .42, z + .05 * b), 0, 1); c += (.80 * damp)[..., None] * (hexc('66543d') * (1 + .15 * s1)[..., None] - c)          # wet stone below the spout
    rust = left * smooth(.055 + .05 * smooth(1.0, .5, z) + .012 * s1, .0, np.abs(m + .004 * a)) * smooth(1.09, 1.0, z) * np.clip(.65 + .22 * s2 + .1 * b, .1, 1); c += np.clip(.40 * rust, 0, .5)[..., None] * (hexc('6f5230') * (1 + .12 * s2)[..., None] - c)
    foot = smooth(.32, .0, z + .05 * a); c += (.45 * foot)[..., None] * (hexc('6e6450') - c); c += (.6 * joint)[..., None] * (hexc('5c5344') - c); chip = smooth(1.75, 2.2, b + .3 * g); c += (.3 * chip)[..., None] * (hexc('8b7f69') - c)
    hh = .0010 * b + .0004 * f - .005 * joint - .003 * chip; save(c, 'shaft_c', 82); q = nor(hh, 1.83); save(q[::2, ::2], 'shaft_n', 55)
def materials():
    M = {}; m = lambda n, **k: M.setdefault(n, mats._material('carmo_fountain_' + n, tex=OUT, **k))
    if FAR: m('far', img='far', rough=.9, tint=True); return M
    m('lioz', img='lioz', rough=.86, tint=True); m('lichen', img='lioz', rough=.95, tint=True); m('worn', img='worn', rough=.97, tint=True); m('step', img='lioz', rough=.70, tint=True); m('shaft', img='shaft', rough=.72, tint=True); m('dark', col=(.028, .026, .022), rough=.95); m('iron', col=(.016, .018, .021), rough=.5); m('brass', col=(.05, .055, .045), rough=.5, metal=.6); m('sheet', col=(.125, .083, .055), rough=.85); return M
def autouv(mat):
    s = dict(lioz=1.6, lichen=1.6, step=1.6, far=1.6, worn=.8).get(mat, 1.)
    def f(c, n):
        w = np.round(np.arctan2(n[:, 1], n[:, 0]) / (math.pi / 4)) * math.pi / 4; flat = np.abs(n[:, 2]) > .75; return np.where(flat[:, None], c[:, :2], np.c_[-np.sin(w) * c[:, 0] + np.cos(w) * c[:, 1], c[:, 2]]) / s          # eight directions only, so that the net of veins runs on round a curve
    return f
def weather(ob, kind):
    """Rain and age: grey lichen on what faces the sky high up, black runs below the cornice, black undersides, a dark inside, brown feet."""
    me = ob.data; a = me.color_attributes.get('Col')
    if not a: return
    n = len(me.vertices); c = np.empty(n * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); p = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); N = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
    ns = lambda s, o: np.array([noise.noise(Vector((q[0] * s[0] + o, q[1] * s[1], q[2] * s[2]))) for q in p]); r = np.hypot(p[:, 0], p[:, 1]); rad = (N[:, :2] * p[:, :2]).sum(1) / np.maximum(r, .05); z = p[:, 2]
    big, mid, run = ns((1.1, 1.1, .9), 3), ns((4, 4, 4), 7), ns((9, 9, .55), 11); k = np.ones((n, 3)) * (1 + .10 * big + .06 * mid)[:, None]; mix = lambda s, col: k.__iadd__(np.clip(s, 0, 1)[:, None] * (np.array(col) ** 2 - k))
    if kind in ('pillars', 'arches', 'dome', 'arms'):
        mix(.88 * smooth(4.25, 4.8, z) * (.80 + .6 * mid) * (.70 + .30 * smooth(-.2, .6, N[:, 2])), (.37, .365, .335))
        mix(.85 * smooth(.0, .30, run + .3 * mid) * smooth(1.6, 4.0, z) * (z < 4.62) * (rad > -.4), (.40, .38, .34)); mix(.45 * smooth(0, .4, run) * smooth(4.5, 5.2, z), (.24, .23, .20))
        mix(smooth(.10, .55, -rad) * (r > .9) * (.86 + .5 * mid) * smooth(.3, 2.2, z), (.29, .265, .23))
        if kind == 'dome': mix(.95 * smooth(-.2, -.6, N[:, 2]) * (.85 + .4 * mid), (.31, .285, .25))          # ceiling
        if kind != 'arms': mix(.45 * smooth(-.3, -.9, N[:, 2]) * (.7 + mid) * (z > 4.1), (.55, .46, .34))
    if kind == 'arms': mix(.38 + .35 * mid, (.42, .41, .37))
    if kind in ('pillars', 'basins'): mix(.55 * smooth(.35, 0., z + .12 * mid), (.62, .53, .40))
    if kind == 'pillars': mix(.35 * smooth(.05, .4, mid) * (z < .8), (.80, .66, .47))
    if kind == 'basins': mix(.7 * smooth(.08, .42, run) * smooth(.05, .5, z), (.66, .48, .28))
    if kind in ('shaft', 'lantern'): mix(.40 * smooth(.2, .8, N[:, 2]) * (z > 1.9) * (.8 + mid), (.52, .50, .42)); mix(.5 * smooth(.1, .5, run) * (z > 1.85) * (z < 2.3), (.42, .40, .35)); mix(.30 * (z > 2.3) * (.6 + big), (.72, .70, .64))
    if kind == 'steps': mix(.5 * smooth(0, .5, mid + .4 * big), (.66, .58, .46)); mix(.35 * smooth(1.6, 1.2, r), (.45, .38, .29))
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([tuple(q) for q in p], [tuple(f.vertices) for f in me.polygons]); g = np.arange(14) + .5; zz = 1 - g / 14; aa = g * 2.39996; D = np.c_[np.sqrt(1 - zz * zz) * np.cos(aa), np.sqrt(1 - zz * zz) * np.sin(aa), zz]; reach = .16 if kind in ('arms', 'lantern') else .30; hid = np.zeros(n)
    for i in range(n):          # share of short rays that hit the stone again
        q = Vector(N[i]).to_track_quat('Z', 'Y'); o = Vector(p[i]) + Vector(N[i]) * .004; hid[i] = sum(tree.ray_cast(o, q @ Vector(e), reach)[0] is not None for e in D) / 14
    mix(.95 * smooth(.12, .75, hid) * (.85 + .5 * mid), (.36, .32, .25))
    lich = np.zeros(n, bool)
    for poly in me.polygons:
        if me.materials[poly.material_index].name.endswith('lichen'): lich[list(poly.vertices)] = True
    if lich.any(): q = lich * np.clip(.80 + .5 * mid, 0, 1); k += q[:, None] * (np.array((.21, .205, .175)) - k); q = lich * smooth(-.05, .30, mid + .35 * big + .15 * N[:, 1]) * smooth(5.75, 5.5, z); k += .5 * q[:, None] * (np.array((.40, .37, .18)) - k)          # grey-black obelisks with yellow patches (photos 14, 28, 33)
    c[:, :3] = np.clip(c[:, :3] * k, 0, 1); a.data.foreach_set('color', c.ravel())
def worn(ob):
    """The faces that look inwards get the eroded stone."""
    me = ob.data; me.materials.append(bpy.data.materials['carmo_fountain_worn']); k = len(me.materials) - 1; uv = me.uv_layers[0].data
    for f in me.polygons:
        c = f.center; q = math.hypot(c.x, c.y)
        if .8 < c.z < 6.2 and q > .9 and f.normal.x * c.x + f.normal.y * c.y < -.45 * q and (c.z > 4.2 or q < 1.36) or f.normal.z < -.5 and c.z > 5.2 and q < 1.2:
            f.material_index = k
            for i in f.loop_indices: uv[i].uv *= 2          # its picture is 80 cm wide
def finish(ob, angle=36):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(ob.data); bm.free(); ob.data.set_sharp_from_angle(angle=math.radians(angle))

# ---------- far version: few faces, colours in the corners
def far_model():
    m = Mesh(); T = lambda k: tuple(np.array((.92, .87, .78)) * k * k)
    for r, z0, z1, k in ((R2, -1., -STEP, .8), (R1, -STEP, 0, .85)): rings(m, [(r * math.cos(a), r * math.sin(a)) for a in np.arange(16) * math.tau / 16], [(0, z0), (0, z1)], 'far', T(k))
    rings(m, OCT, [(0, 0), (0, 1.82), (.18, 1.96), (.18, 2.05), (-.4, 2.38)], 'far', T(.95)); loft(m, 0, 0, [(.50, 2.36), (.50, 2.65), (.23, 3.2), (.19, 3.62), (.27, 3.76), (.03, 4.06)], 0, 6, .5, 'far', T(.85)); o, b = basin_plan(); one = Mesh(); rings(one, o[::3] + b, [(.05, 0), (.02, .5)], 'far', T(.9)); [turned(m, one, q) for q in (0, 180)]
    t = Mesh(); block(t, .74, .785, -.335, .335, 0, 1.8, 0, 'far', (.02, .022, .025)); turned(m, t, 45)
    for q in range(4):
        p = Mesh(); block(p, 1.24, 1.97, -.35, .35, 0, .76, 0, 'far', T(.95)); grid(p, [[(1.27, -.30, z), (r, -.31, z), (r, .31, z), (1.27, .30, z)] for r, z in ((1.9, .77), (2.03, .93), (1.84, 1.3), (1.80, 1.7), (1.80, 4.2))], 'far', cv=True, tint=T(.82)); rings(p, [(1.25, -.31), (1.82, -.31), (1.82, .31), (1.25, .31)], [(0, 4.2), (.15, 4.38), (.16, 4.55)], 'far', T(.55)); loft(p, 1.735, 0, [(.17, 4.55), (.10, 4.82), (.18, 4.95), (.08, 5.6), (.03, 5.78)], 0, 5, .5, 'far', T(.72))
        P = [(*DOME[i][:2], DOME[i][2]) for i in (0, 3, 6, 9, 12)]; grid(p, [[(r, -h, z), (r, h, z), (max(r - .2, .01), h * .8, z - (.18 if r < 1.4 else 0)), (max(r - .2, .01), -h * .8, z - (.18 if r < 1.4 else 0))] for r, z, h in P], 'far', cv=True, tint=T(.52)); turned(m, p, 45 + 90 * q)
        a = Mesh(); grid(a, [[face(w, 0, 0), face(w, .5, 0), face(w, 1, .13), face(w, 1, .13) + (-.45, 0, .06), face(w, 0, 0) + (-.14, 0, .02)] for w in np.linspace(0, math.pi, 7)], 'far', cv=True, tint=T(.68)); ball(a, (1.93, 0, 5.12), (.12, .29, .24), 'far', 6, 4, T(.5)); ball(a, (1.75, 0, 4.82), (.12, .14, .14), 'far', 4, 3, T(.5)); lathe(a, [(.10, 5.30), (.12, 5.46), (.20, 5.62), (.17, 5.70), (.03, 5.73)], (1.93, 0, 0), 'far', 6, T(.55)); turned(m, a, 90 * q)
    loft(m, 0, 0, [(.20, 6.28), (.11, 6.62), (.12, 6.86), (.28, 7.0), (.28, 7.1), (.02, 7.46)], 0, 4, .5, 'far', T(.6)); return m

def pack(path):          # as in build.py; copied because importing build.py runs the whole church with it
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; V, A = j['bufferViews'], j['accessors']; part = [d[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in V]
    for key, wide, kind, code in (('COLOR_0', 3, np.uint8, 5121), ('TEXCOORD_1', 2, np.uint16, 5123)):
        for i in {p['attributes'][key] for m in j['meshes'] for p in m['primitives'] if key in p['attributes']}:
            a = A[i]; v = a['bufferView']
            if a['componentType'] != 5126 or a['type'] != f'VEC{wide}': continue
            x = np.frombuffer(part[v], np.float32).reshape(-1, wide); assert len(x) == a['count'] and x.min() > -.001 and x.max() < 1.001, (key, x.min(), x.max())
            if wide == 3: x = np.c_[x, np.ones(len(x))]; a['type'] = 'VEC4'
            part[v] = (np.clip(x, 0, 1) * np.iinfo(kind).max + .5).astype(kind).tobytes(); a.update(componentType=code, normalized=True); a.pop('min', 0); a.pop('max', 0)
    out = b''
    for v, q in zip(V, part): out += b'\0' * (-len(out) % 4); v.update(byteOffset=len(out), byteLength=len(q)); out += q
    out += b'\0' * (-len(out) % 4); j['buffers'][0]['byteLength'] = len(out); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(t) + len(out), len(t), b'JSON') + t + struct.pack('<I4s', len(out), b'BIN\0') + out)
def walls():
    """What stops a walker (pillars, block with basins) and the two steps to stand on, in world coordinates."""
    W = lambda x, y, z=0: [round(v, 3) for v in PLACE @ Vector((x, y, z))]; out = []; A = lambda r, n: [(r * math.cos(a), r * math.sin(a)) for a in np.arange(n) * math.tau / n]
    def ring(pts): out.extend([[*W(*a)[:2], *W(*b)[:2], round(TOP - .4, 2), round(TOP + 2.2, 2)] for a, b in zip(pts, pts[1:] + pts[:1])])
    for q in (45, 135, 225, 315): c, s = math.cos(math.radians(q)), math.sin(math.radians(q)); ring([(x * c - y * s, x * s + y * c) for x, y in ((1.20, -.42), (2.01, -.39), (2.01, .39), (1.20, .42))])
    b = [tuple(p) for p in inset(np.array(basin_plan()[0]), -.055)]; ring(b[::3] + [b[-1]] + [(-x, -y) for x, y in b[::3] + [b[-1]]]); n = 32; a, c = A(R1, n), A(R2, n); f = []
    for i in range(n): k = (i + 1) % n; f += [[W(0, 0), W(*a[i]), W(*a[k])], [W(*a[i], -STEP), W(*c[i], -STEP), W(*c[k], -STEP)], [W(*a[i], -STEP), W(*c[k], -STEP), W(*a[k], -STEP)]]
    assert all((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) > (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) for q in f), 'floor triangles must look up'
    (HERE / 'data/fountain.json').write_text(json.dumps(dict(walls=out, floor=f), separators=(',', ':')) + '\n')

def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    if not FAR: paint()
    top = bpy.data.collections.new('carmo_fountain'); bpy.context.scene.collection.children.link(top); M = materials(); made = []
    def piece(name, m, light=True): ob = K.build(m, 'carmo_fountain_' + name, top, M, autouv, lightmap=False); finish(ob, dict(arms=85, lantern=55).get(name, 36)); name in ('pillars', 'arches', 'dome') and worn(ob); weather(ob, name) if not FAR else None; light and not FAR and K.unwrap(ob); made.append(ob)
    def four(fn, first): s, m = fn(), Mesh(); [turned(m, s, first + 90 * q) for q in range(4)]; return m
    if FAR: piece('far', far_model(), False)
    else:
        p = four(pillar, 45); p.join(four(obelisk, 45)); piece('pillars', p); piece('arches', four(arch, 0)); d = four(rib, 45); d.join(finial()); piece('dome', d); piece('arms', four(arms, 0), False); piece('shaft', shaft()); piece('lantern', lantern()); b, i = Mesh(), Mesh(); basins(b, i); metal(i); piece('basins', b); piece('steps', steps()); piece('metal', i, False); walls()
    tris = {}
    for o in made: o.data.transform(PLACE); o.data.update(); o.data.calc_loop_triangles(); tris[o.name[15:]] = len(o.data.loop_triangles)
    print('TRIS', sum(tris.values()), tris); assert sum(tris.values()) <= (1650 if FAR else 64000), 'too heavy'
    f = HERE / f'fountain{"_far" if FAR else ""}.glb'; bpy.ops.wm.save_as_mainfile(filepath=str(OUT / ('far.blend' if FAR else 'part.blend')), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=80, export_tangents=False, export_extras=True); pack(f); mb = f.stat().st_size / 1e6; print('GLB', round(mb, 2), 'MB'); return mb
def shots(which, wide):
    """Test pictures with the light of tools/render.py, from the solved cameras of the photos."""
    tool = ROOT / 'tools/render.py'; code, _ = tool.read_text().split('bpy.ops.render.render(write_still=True)'); sys.argv = ['x', '--', '--out', str(OUT / 'x.png'), '--parts', 'carmo/cache/fountain', '--seconds', '25', '--samples', '64', '--ev', '.55']; R = {'__file__': str(tool)}
    if FAR: (code := code.replace("/ 'part.blend' for p in", "/ 'far.blend' for p in"))
    exec(compile(code, 'render.py', 'exec'), R); s = R['s']; cams = json.loads((OUT / 'fit.json').read_text())['cams'] | {'1': [3.1, -1.1, 1.65, 2.67, -.36, 0, .9, 1280, 960]}          # 1: a visitor at the basin
    for o in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'ground', 'square', 'pavement'))]: bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=60, fill_type='NGON', location=(*CENTRE, 31.93)); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.30, .29, .26, 1); g.data.materials.append(m); g.rotation_euler = (-.0199, .0487, 0)          # slope of the square, from the laser scan
    for k in which:
        c = cams[k]; side = {'28': 90, '23': 90, '16': 90, '17': 180, '12': 270}.get(k, 0)          # which face the photo looks at
        e, (yaw, pit, rol, f, w, h) = Vector(c[:3]), c[3:]; F = Vector((math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit))); Rt = Vector((math.sin(yaw), -math.cos(yaw), 0)); U = Rt.cross(F); r = Rt * math.cos(rol) + U * math.sin(rol); u = U * math.cos(rol) - Rt * math.sin(rol)
        cam = s.camera; cam.matrix_world = PLACE @ Matrix.Rotation(math.radians(side), 4, 'Z') @ Matrix.Translation(e) @ Matrix((r, u, -F)).transposed().to_4x4(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 36 * f * 1000 / w; s.render.resolution_x, s.render.resolution_y = wide, round(wide * h / w); s.render.filepath = str(OUT / f'{"far" if FAR else "r"}{k}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', k)
if __name__ == '__main__':
    arg = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d; which, wide = [k for k in arg('--shots', '').split(',') if k], int(arg('--width', 640))
    mb = main()
    if which: shots(which, wide)
    assert mb <= 4.2, 'fountain.glb too big'
