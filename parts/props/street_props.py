# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Street objects for every place: lamps, lantern, parasol, planter, big bin, folding chair.

    import sys; sys.path.insert(0, '<repo>/parts/props'); import street_props as sp
    me = sp.lisbon_lamp(seed=2)            # a bpy mesh; same arguments give the same mesh; far=True is the light version

Metres, origin on the ground (arcade_lantern: at the TOP, where it hangs). Lantern scrolls lie in the XZ plane, chair looks towards +Y.
Photos: praca-do-comercio 122 (lantern), 99 (parasol, planter), 1203 (square lamp), refs/alfama/alfama-castle-112 (Lisbon lamp), refs/1016 (bin), 1004 (chair)."""
import math, pathlib
import bpy, numpy as np
from mathutils import Matrix, Vector
import cafe
from cafe import Geo, bend, shared, unwrapped, worn
IRON, GREEN, PANE, STONE_DUST = (.016, .026, .022), (.014, .045, .030), (.42, .44, .38), (.20, .19, .17)

def faceted(g, at, rows, n, mat, col, turn=0.):
    """Flat-sided body from rows of (z, corner radius), bottom to top; open ends."""
    a = np.arange(n + 1) * math.tau / n + turn; x, y = at
    for (z0, r0), (z1, r1) in zip(rows, rows[1:]):
        for i in range(n):
            v = np.array([(x + r * math.cos(t), y + r * math.sin(t), z) for r, z, t in ((r0, z0, a[i]), (r0, z0, a[i + 1]), (r1, z1, a[i + 1]), (r1, z1, a[i]))]); nn = np.cross(v[1] - v[0] + v[2] - v[3], v[3] - v[0] + v[2] - v[1]); nn /= np.linalg.norm(nn) + 1e-12
            g.add(v, [nn] * 4, [(0, z0), (.2, z0), (.2, z1), (0, z1)], col, [[0, 1, 2, 3]], mat)

def _glass():
    """Lamp glass: milky, seen from both sides of the day. 'glass' in the name: the viewer adds reflections."""
    cafe.SPEC.setdefault('lamp_glass', dict(rough=.08, glass=True)); b = cafe.material('lamp_glass').node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .35; b.inputs['IOR'].default_value = 2.3

def lantern_body(g, x, y, z, w_low, w_top, h, n, iron, far, turn=0., storey=0., crown=False, rise=.30):
    """Street lantern, foot of the glass at z: glass wider on top, corner bars, hood, chimney cap, finial.
    storey: glazed upper storey (share of h) under a flat plate instead of the iron hood; crown: points round the eaves; rise: hood height (share of h)."""
    mt, c = iron; a = np.arange(n + 1) * math.tau / n + turn; _glass()
    ring = lambda r, zz, t=.014: g.tube([(x + r * math.cos(q), y + r * math.sin(q), zz) for q in a], t * h / .5, 3, mt, c, caps=False)
    bars = lambda r0, z0, r1, z1: [g.tube([(x + r0 * math.cos(q), y + r0 * math.sin(q), z0), (x + r1 * math.cos(q), y + r1 * math.sin(q), z1)], max(.008, h * .022), 3, mt, c, caps=False) for q in a[:-1]]
    faceted(g, (x, y), [(z, w_low), (z + h, w_top)], n, 'lamp_glass', PANE, turn)
    faceted(g, (x, y), [(z - h * .14, w_low * .25), (z, w_low * 1.08)], n, mt, c, turn)
    if not far: faceted(g, (x, y), [(z + h, w_top * 1.16), (z + h + h * .06, w_top * 1.04)], n, mt, c, turn)      # eaves
    top = z + h * (1. if far else 1.06)
    if storey:
        hi = top + h * storey; faceted(g, (x, y), [(top, w_top * 1.0), (hi, w_top * .62)], n, 'lamp_glass', PANE, turn)
        faceted(g, (x, y), [(hi, w_top * .76), (hi + h * .07, w_top * .70), (hi + h * .09, w_top * .10)], n, mt, c, turn)      # flat plate
        if not far: bars(w_top * 1.01, top, w_top * .63, hi); faceted(g, (x, y), [(hi - .004, w_top * .5), (hi, w_top * .76)], n, mt, c, turn)
        top = hi + h * .07
    else:
        faceted(g, (x, y), [(top, w_top * 1.04), (top + h * rise, w_top * .48), (top + h * (rise + .02), w_top * .08)], n, mt, c, turn); top += h * rise
    g.lathe([(w_top * .26, top), (w_top * .24, top + h * .10), (w_top * .44, top + h * .12), (w_top * .40, top + h * .18), (w_top * .06, top + h * .23), (0, top + h * .30)] if not far else [(w_top * .3, top), (w_top * .42, top + h * .15), (0, top + h * .30)], (x, y, 0), mt, c, 4 if far else 8)
    if far: return
    faceted(g, (x, y), [(z + h, w_top * .92), (z + h + .001, w_top * 1.16)], n, mt, c, turn)      # underside of the eaves
    bars(w_low * 1.02, z, w_top * 1.02, z + h); ring(w_low * 1.04, z); ring(w_top * 1.03, z + h)
    g.lathe([(0, z - h * .02), (w_low * .16, z + h * .08), (w_low * .24, z + h * .30), (w_low * .10, z + h * .44), (0, z + h * .46)], (x, y, 0), 'paint', (.80, .74, .55), 6)      # the bulb
    if crown:
        for i in range(n * 2):
            q = turn + i * math.pi / n; r = w_top * (1.10 if i % 2 == 0 else 1.10 * math.cos(math.pi / n))
            g.lathe([(h * .035, 0), (0, h * (.16 if i % 2 == 0 else .10))], (x + r * math.cos(q), y + r * math.sin(q), z + h * 1.04), mt, c, 3)

def scroll(g, x, z, r, start, turns, r_bar, iron, y=0., sides=4):
    """Spiral of iron bar in the XZ plane: from radius r at angle start (degrees) curling inwards; turns < 0 runs clockwise."""
    n = max(10, int(abs(turns) * 14) + 1); t = np.linspace(0, 1, n); w = math.radians(start) + t * turns * math.tau; q = r * (1 - .72 * t)
    g.tube(np.stack([x + q * np.cos(w), np.full(n, y), z + q * np.sin(w)], 1), r_bar, sides, *iron)

@shared
def arcade_lantern(length=2.75, wear=.35, seed=0, far=False):
    """Wrought-iron hanging lantern of the arcades (photo 122): heart, paired scrolls with round bosses, flat cross bar, straight frame with scroll ears round a six-sided lantern with a tall hood.
    Origin at the top (the hook), 1.0 m wide at the ears."""
    g = Geo(); iron = worn(IRON); mt, c = iron; k = length / 2.75; H = 2.75; S = .002835
    P = lambda dx, v: (dx * S, 0, H - (v - 65) * S)      # dx, v: traced from photo 122, in quarters of its pixels, dx from the stem
    bar = lambda pts, r=.022, sides=4: g.tube([P(*q) for q in pts], r, sides, mt, c, caps=False)
    def bead(q, r, n=5): x, _, z = P(*q); g.lathe([(0, -r), (r * .8, -r * .55), (r, 0), (r * .8, r * .55), (0, r)], (x, 0, z), mt, c, n)
    if far:
        g.tube([P(0, 65), P(0, 610)], .045, 3, mt, c, caps=False); bar([(-58, 580), (58, 580)], .034, 3)
        for s in (-1, 1):
            bar([(0, 300), (s * 110, 140), (s * 62, 82), (0, 140)], .032, 3); bar([(0, 320), (s * 55, 400), (0, 500)], .032, 3)
            bar([(s * 55, 580), (s * 72, 710), (s * 98, 800), (s * 78, 935), (0, 990)], .032, 3); bar([(s * 55, 590), (s * 128, 560), (s * 70, 640)], .030, 3); bar([(s * 96, 780), (s * 168, 815), (s * 88, 895)], .030, 3)
    else:
        g.tube([P(0, 65), P(0, 615)], .042, 6, mt, c, caps=False)
        for v, r in ((97, .075), (300, .070), (500, .080), (585, .070)): bead((0, v), r, 8)      # mouldings of the stem
        bead((0, 615), .040, 6); bar([(-60, 580), (60, 580)], .032, 6)
        for s in (-1, 1):
            bar_ = lambda pts, r=.024, deg=16: g.tube(bend([P(s * x, v) for x, v in pts], deg), r, 4, mt, c)
            bar_([(0, 302), (48, 245), (105, 180), (110, 108), (72, 82), (32, 100), (8, 145)], .027, 11)      # half of the heart
            bar_([(0, 330), (40, 318), (65, 340)]); bar_([(0, 500), (45, 490), (72, 470)]); bar_([(8, 370), (24, 415), (50, 420)], .018)
            for dx, v, R in ((60, 122, 36), (33, 196, 22), (55, 270, 30), (40, 362, 38), (62, 448, 40), (96, 562, 42), (138, 786, 36), (136, 852, 36)):
                scroll(g, s * dx * S, P(0, v)[2], R * S, 180 if s > 0 else 0, (-1.3 if v not in (270, 448, 852) else 1.3) * s, .022, iron); bead((s * dx, v), max(.030, R * S * .42))
            bar_([(55, 580), (50, 645), (72, 718), (98, 790), (95, 862), (78, 932), (45, 970), (0, 988)], .030, 9)      # the frame
    lantern_body(g, 0, 0, P(0, 945)[2], .165, .25, 145 * S, 6, iron, far, rise=.45)
    g.tube([P(0, 945), P(0, 990)], .024, 3 if far else 6, mt, c, caps=False)
    g.lathe([(0, H - 970 * S), (.028, H - 950 * S), (.050, H - 925 * S), (.020, H - 915 * S)], (0, 0, 0), mt, c, 4 if far else 8)
    g.v = [v * [k, k, k] - [0, 0, H * k - .0005] for v in g.v]                                        # origin at the hook
    me = _hung(g, 'arcade_lantern' + '_far' * far, wear, seed)
    return me if far else unwrapped(me)

def _hung(g, name, wear, seed):
    """Geo.mesh expects a thing that stands on the ground: build it above the ground, then let it down."""
    top = -min(v[:, 2].min() for v in g.v); g.v = [v + [0, 0, top] for v in g.v]; me = g.mesh(name, wear, seed, ground=1e-4); me.transform(Matrix.Translation((0, 0, -top))); return me
def flat(g, pts, faces, n, col, mat):
    """Thin iron plate, seen from both sides (4 mm apart)."""
    pts, n = np.array(pts, float), np.array(n, float); n /= np.linalg.norm(n)
    for s in (1, -1): g.add(pts + n * .002 * s, [n * s] * len(pts), pts[:, (0, 2)], col, faces, mat)

def strip(g, a, path, widths, col, mat, at=(0., 0.)):
    """Flat leaf or prong along (radius, height) points, standing out from the axis at angle a; widths across."""
    u, t = np.array((math.cos(a), math.sin(a), 0.)), np.array((-math.sin(a), math.cos(a), 0.))
    P = [np.array((at[0], at[1], 0.)) + u * r + (0, 0, z) for r, z in path]
    for i in range(len(P) - 1):
        q = [P[i] - t * widths[i] / 2, P[i] + t * widths[i] / 2, P[i + 1] + t * widths[i + 1] / 2, P[i + 1] - t * widths[i + 1] / 2]
        d = np.subtract(path[i + 1], path[i]); flat(g, q, [[0, 1, 2, 3]], u * d[1] - (0, 0, d[0]), col, mat)

@shared
def square_lamp(wear=.45, seed=0, far=False):
    """Big lamp of Praça do Comércio (photo 1203, May 2022; 280 and 618 show the same): green post (olive above 3.8 m) on an eight-sided stepped pedestal with a collar of leaves,
    two crowned eight-sided lanterns on a cross bar over scroll brackets, the city's ship on top, 8.6 m; stickers at head height. The bar lies along x."""
    g = Geo(); iron = worn((.008, .026, .019)); mt, c = iron; olive = worn((.022, .032, .012))[1]; T8 = math.tau / 8; n = 3 if far else 6
    cafe.SPEC.setdefault('lamp_glass_milk', dict(rough=.10, glass=True)); b = cafe.material('lamp_glass_milk').node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .72; b.inputs['IOR'].default_value = 1.8      # opal panes: the sky does not show through
    post = lambda prof, sides, col=c: g.lathe(prof, (0, 0, 0), mt, col, sides)
    faceted(g, (0, 0), [(0, .31), (.06, .31), (.07, .27), (.13, .27), (.16, .222), (1.00, .215), (1.02, .236), (1.06, .236), (1.08, .215), (1.14, .215), (1.18, .248), (1.24, .248), (1.30, .17)] if not far else [(0, .30), (.16, .22), (1.30, .19)], 8, mt, c)
    if far: post([(.17, 1.30), (.10, 2.0), (.07, 6.9), (.02, 8.2)], 5)
    else:
        post([(.17, 1.28), (.21, 1.32), (.14, 1.36), (.14, 1.55), (.115, 1.78), (.135, 1.93), (.112, 1.99), (.099, 3.80)], 16)
        post([(.099, 3.80), (.080, 6.35), (.11, 6.41), (.11, 6.47), (.070, 6.53), (.066, 6.88), (.09, 6.93), (.052, 6.99), (.040, 7.70), (.030, 7.94), (.055, 7.98), (.028, 8.02), (.016, 8.20)], 16, olive)
        for i in range(8):      # the collar: tall leaves with tips that curl out, short ones between
            strip(g, i * T8, [(.145, 1.37), (.160, 1.52), (.148, 1.70), (.140, 1.84), (.160, 1.93), (.185, 1.91)], [.075, .085, .060, .045, .030, .008], c, mt)
            strip(g, (i + .5) * T8, [(.150, 1.37), (.170, 1.48), (.160, 1.58), (.180, 1.63)], [.060, .065, .035, .006], c, mt)
    g.tube([(-.66, 0, 6.82), (.66, 0, 6.82)], .022 if not far else .03, n, mt, c)
    for s in (-1, 1):
        x = s * .485; low, high = .22, .31; R = lambda z: low + (high - low) * (z - 7.11) / .63
        rim = lambda r, z, t: g.tube([(x + r * math.cos(q * T8), r * math.sin(q * T8), z) for q in range(9)], t, 3, mt, c, caps=False)
        if far:
            faceted(g, (x, 0), [(7.11, low), (7.74, high)], 6, 'lamp_glass_milk', (.55, .57, .54)); faceted(g, (x, 0), [(7.74, .35), (7.95, .24), (8.03, .08), (8.17, .15)], 6, mt, c)
            g.tube([(s * .06, 0, 6.25), (s * .34, 0, 6.55), (x, 0, 7.11)], .03, 3, mt, c, caps=False); continue
        faceted(g, (x, 0), [(7.11, low), (7.645, R(7.645))], 8, 'lamp_glass_milk', (.55, .57, .54)); faceted(g, (x, 0), [(7.645, R(7.645)), (7.74, high)], 8, 'lamp_glass_milk', (.27, .30, .28))      # darker under the roof
        faceted(g, (x, 0), [(7.085, 0), (7.095, low * 1.02)], 8, 'paint', (.36, .37, .34)); faceted(g, (x, 0), [(7.093, low * 1.05), (7.122, low * 1.045)], 8, mt, c)      # closed pale underside, thin rim
        faceted(g, (x, 0), [(7.74, high * 1.10), (7.79, high * 1.12)], 8, mt, c); faceted(g, (x, 0), [(7.79, high * 1.12), (7.84, .305), (7.91, .265), (7.965, .19), (8.00, .085)], 8, mt, c)      # eaves, high dome
        faceted(g, (x, 0), [(7.74, high * .92), (7.741, high * 1.10)], 8, mt, c); rim(high * 1.02, 7.73, .015); rim(R(7.645) * 1.01, 7.645, .008); rim(R(7.22) * 1.01, 7.22, .005)
        for i in range(8):
            q, m = i * T8, (i + .5) * T8; k = math.cos(T8 / 2)
            g.tube([(x + low * math.cos(q), low * math.sin(q), 7.11), (x + high * math.cos(q), high * math.sin(q), 7.74)], .012, 3, mt, c, caps=False)      # corner bars
            g.tube([(x + low * k * math.cos(m), low * k * math.sin(m), 7.11), (x + high * k * math.cos(m), high * k * math.sin(m), 7.74)], .0045, 3, mt, c, caps=False)      # the thin bar in each pane
            V = [np.array((x + high * 1.125 * math.cos(q + j * T8), high * 1.125 * math.sin(q + j * T8), 7.785)) for j in (0, 1)]; up = np.array((0, 0, 1.))      # ragged crest of leaves along the eaves
            for j, h in enumerate((.070, .040, .052, .040, .060)):
                p0, p1 = V[0] + (V[1] - V[0]) * j / 5, V[0] + (V[1] - V[0]) * (j + 1) / 5; mid = (p0 + p1) / 2
                flat(g, [p0, p1, p1 + up * h * .45, mid + up * h, p0 + up * h * .45], [[0, 1, 2, 3, 4]], (math.cos(m), math.sin(m), 0), c, mt)
            P = lambda r, z: (x + r * math.cos(q), r * math.sin(q), z)
            g.tube(bend([P(.022, 6.91), P(.10, 6.93), P(.165, 7.00), P(.222, 7.095)], 14), .008, 3, mt, c, caps=False)      # slim cradle
        post_ = lambda prof, k=10: g.lathe(prof, (x, 0, 0), mt, c, k)
        post_([(.085, 8.00), (.068, 8.025), (.075, 8.045), (.105, 8.07), (.122, 8.115), (.10, 8.12), (0, 8.10)], 14)      # neck and the crown's cup
        for i in range(8):
            strip(g, i * T8, [(.118, 8.095), (.128, 8.150), (.150, 8.180), (.182, 8.172)], [.075, .060, .042, .016], c, mt, (x, 0))
            strip(g, (i + .5) * T8, [(.118, 8.10), (.120, 8.135), (.135, 8.148)], [.030, .022, .004], c, mt, (x, 0))
        post_([(0, 6.50), (.020, 6.53), (.052, 6.60), (.055, 6.66), (.030, 6.71), (.016, 6.73), (.038, 6.755), (.016, 6.79), (.016, 6.82)])      # bell drop under the bar
        for i in range(6): strip(g, i * math.tau / 6, [(.034, 6.75), (.066, 6.69), (.062, 6.62), (.075, 6.585)], [.030, .045, .028, .004], c, mt, (x, 0))
        post_([(.035, 6.82), (.022, 6.86), (.030, 6.90), (.012, 6.93)], 8)
        g.lathe([(0, 6.79), (.035, 6.82), (0, 6.855)], (s * .66, 0, 0), mt, c, 6)
        for sd in (-1, 1): scroll(g, x + sd * .232, 7.035, .042, 90, -1.2 * sd, .008, iron)
        arm = lambda pts, r, deg=8: g.tube(bend([(s * a_, 0, z) for a_, z in pts], deg), r, 5, mt, c, caps=False)
        arm([(.070, 6.62), (.14, 6.545), (.24, 6.54), (.32, 6.60), (.355, 6.665), (.40, 6.690), (.455, 6.695), (.485, 6.745), (.485, 6.82)], .018)      # bowl into the post, one step, up under the lantern
        arm([(.32, 6.60), (.29, 6.70), (.22, 6.75), (.14, 6.73), (.12, 6.66), (.16, 6.615), (.215, 6.635), (.21, 6.685), (.175, 6.69)], .012, 12)      # the scroll inside, growing out of the arm
        arm([(.07, 6.84), (.13, 6.90), (.17, 6.875), (.15, 6.835), (.125, 6.85)], .010, 14)
        for px, pz, a_, L in ((.29, 6.70, 40, .085), (.14, 6.73, 150, .070), (.16, 6.615, -60, .060), (.24, 6.54, -35, .075), (.40, 6.690, 70, .060), (.13, 6.90, 110, .050)):      # leaves on the scrolls
            d = np.array((s * math.cos(math.radians(a_)), 0, math.sin(math.radians(a_)))); w = np.array((-d[2], 0, d[0])) * L * .26; o = np.array((s * px, 0, pz))
            flat(g, [o, o + d * L * .45 + w, o + d * L * .72 + w * .45, o + d * L, o + d * L * .55 - w * .8], [[0, 1, 2, 3, 4]], (0, 1, 0), c, mt)
    # the ship (Lisbon's arms): waves, deep hull with a raven at bow and stern, mast, yard with the furled sail
    for k in range(1 if far else 3): g.tube([(t, 0, 8.205 + .032 * k + .011 * math.sin(t * 62)) for t in np.linspace(-.13, .13, 4 if far else 13)], .007 if not far else .02, 3, mt, c)
    hull = [(-.175, 8.42), (-.13, 8.335), (-.075, 8.30), (.075, 8.30), (.13, 8.335), (.175, 8.42), (.115, 8.385), (-.115, 8.385)]
    flat(g, [(a_, 0, z) for a_, z in hull], [list(range(8))], (0, 1, 0), c, mt)
    g.tube([(0, 0, 8.19), (0, 0, 8.60)], .009, 3, mt, c, caps=False)
    if not far:
        g.tube([(t, 0, 8.515 + .006 * math.sin(t * 90)) for t in np.linspace(-.12, .12, 11)], .017, 5, mt, c)      # the furled sail
        flat(g, [(0, 0, 8.60), (.075, 0, 8.585), (0, 0, 8.555)], [[0, 1, 2]], (0, 1, 0), c, mt)
        for s in (-1, 1):
            bird = [(.155, 8.40), (.195, 8.405), (.19, 8.445), (.165, 8.46), (.155, 8.49), (.125, 8.495), (.085, 8.475), (.122, 8.468), (.128, 8.45), (.118, 8.42)]      # head and beak turned inwards, tail out
            flat(g, [(s * a_, 0, z) for a_, z in bird], [[0, 1, 2], [0, 2, 3], [0, 3, 8], [8, 3, 4], [8, 4, 7], [7, 4, 5], [7, 5, 6], [0, 8, 9]], (0, 1, 0), c, mt)
            g.tube([(s * .11, 0, 8.515), (s * .05, 0, 8.385)], .004, 3, mt, c, caps=False)
        r = np.random.default_rng(seed + 1203)      # stickers and their torn remains
        for _ in range(24):
            a = -math.pi / 2 + r.uniform(-1.6, 1.6); z = r.uniform(2.00, 2.70); w, h = r.uniform(.02, .065) / .11, r.uniform(.015, .08); Rz = lambda zz: .112 - .013 * (zz - 1.99) / 1.81 + .0012 + r.uniform(0, .0004)
            q = [(a - w / 2, z), (a + w / 2, z + r.uniform(-.008, .008)), (a + w / 2, z + h), (a - w / 2, z + h * r.uniform(.7, 1.0))]
            col = ((.55, .55, .52), (.50, .48, .42), (.06, .14, .33), (.42, .05, .04), (.62, .62, .60), (.02, .02, .02))[r.integers(6)]; rr = Rz(z)
            g.add([(rr * math.cos(t), rr * math.sin(t), zz) for t, zz in q], [(math.cos(t), math.sin(t), 0) for t, _ in q], [(0, 0), (1, 0), (1, 1), (0, 1)], col, [[0, 1, 2, 3]], 'paint')
    me = g.mesh('square_lamp' + '_far' * far, wear, seed); return me if far else unwrapped(me)

@shared
def lisbon_lamp(height=4.2, colour=GREEN, wear=.45, seed=0, far=False):
    """The everyday Lisbon post (photo alfama-castle-112): thick drum foot, slim shaft, four-sided clear lantern with a glazed upper storey, flat plate and round chimney cap, curled brackets under it."""
    g = Geo(); iron = worn(colour); mt, c = iron; k = height / 4.2; n = 6 if far else 14; h = .40 * k; zf = height - h * (1.06 + .45 + .07 + .30); L = zf - h * .14
    g.lathe([(.20, 0), (.20, .10), (.165, .14), (.155, .80), (.185, .86), (.17, .92), (.08, 1.02), (.06, 1.10), (.042, L - .12), (.07, L - .08), (.03, L), (.025, zf - .02)] if not far else [(.18, 0), (.16, .9), (.06, 1.05), (.04, L)], (0, 0, 0), mt, c, n)
    lantern_body(g, 0, 0, zf, .20 * k, .30 * k, h, 4, iron, far, turn=math.pi / 4, storey=.45)
    if not far:
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2; P = lambda r, z: (r * k * math.cos(a), r * k * math.sin(a), zf + z * k)
            g.tube(bend([P(.03, -.22), P(.11, -.17), P(.13, -.07), P(.19, -.005)], 18), .011, 3, mt, c, caps=False); g.tube([P(.11, -.17), P(.08, -.08), P(.045, -.09), P(.06, -.13)], .008, 3, mt, c, caps=False)
    me = g.mesh('lisbon_lamp' + '_far' * far, wear, seed); return me if far else unwrapped(me)

@shared
def parasol(size=4.0, edge=2.5, top=3.1, wear=.35, seed=0, far=False):
    """White square parasol on a pale wood mast (photo 99). Near is cafe.umbrella; far is its own, under 150 triangles."""
    cloth, mast = (.82, .80, .74), (.50, .37, .22)
    if not far: return cafe.umbrella(size=size, edge=edge, top=top, cloth=cloth, frame=mast, valance=.14, wear=wear, seed=seed)
    g = Geo(); R = size / 2; ring = [(R, 0), (R, R), (0, R), (-R, R), (-R, 0), (-R, -R), (0, -R), (R, -R)]
    for i in range(8):
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % 8]; a, b, p = np.array((ax, ay, edge)), np.array((bx, by, edge)), np.array((0, 0, top)); nn = np.cross(a - p, b - p); nn /= np.linalg.norm(nn); drop = np.array((0, 0, .14))
        g.add([a, b, p], [nn] * 3, [(0, 0), (1, 0), (.5, 1)], cloth, [[0, 1, 2]], 'canvas'); g.add([a, p - [0, 0, .02], b], [-nn] * 3, [(0, 0), (.5, 1), (1, 0)], np.array(cloth) * (1, .96, .86), [[0, 1, 2]], 'canvas')
        side = np.array((ax + bx, ay + by, 0.)); side /= np.linalg.norm(side); g.add([a, b, b - drop, a - drop], [side] * 4, [(0, 1), (1, 1), (1, 0), (0, 0)], np.array(cloth) * .93, [[0, 1, 2, 3]], 'canvas')
    g.tube([(0, 0, 0), (0, 0, top)], .045, 5, 'paint', mast, caps=False); g.box((.8, .8, .06), Matrix.Translation((0, 0, .03)), 'paint', (.36, .35, .32), 0)
    return g.mesh('parasol_far', wear, seed)

@shared
def planter(length=1.2, width=.35, height=.75, hedge=False, colour=(.012, .062, .105), wear=.15, seed=0, far=False):
    """Blue-teal planter box of the terrace fences (photos 99, 342), open at the top with the soil 6 cm down; hedge=True: with a low clipped hedge, 0.3 m above the rim. Stand them end to end."""
    g = Geo(); r = np.random.default_rng(seed + 2100); c = np.array(colour); L, W, H = length, width, height; T = Matrix.Translation
    cafe.SPEC.setdefault('matt', dict(rough=.95))
    g.box((L - .01, W, H - .14), T((0, 0, .06 + (H - .14) / 2)), 'paint', c, 0 if far else .010)
    for s in (-1, 1):                                                                                  # four walls round the soil
        g.box((L - .01, .025, .085), T((0, s * (W / 2 - .0125), H - .0425)), 'paint', c, 0 if far else .006); g.box((.025, W - .05, .085), T((s * (L / 2 - .0175), 0, H - .0425)), 'paint', c, 0)
    g.box((L - .055, W - .05, .012), T((0, 0, H - .070)), 'matt', (.045, .030, .019), 0)
    if not far:
        for x in (-1, 1):
            g.box((.10, W - .06, .07), T((x * (L / 2 - .09), 0, .035)), 'paint', c * .6, 0)
            for y in (-1, 1): g.box((L / 2 - .10, .012, H - .26), T((x * (L / 4 - .01), y * (W / 2 + .006), .06 + (H - .14) / 2)), 'paint', np.minimum(c * 1.2, 1), .004)      # raised panels
    else: g.box((L - .2, W - .08, .06), T((0, 0, .03)), 'paint', c * .6, 0)
    if hedge:
        green = np.array((.040, .085, .018)); hx, hy = L / 2 - .02, W / 2
        if far:
            g.box((2 * hx, 2 * hy, .32), T((0, 0, H + .09)), 'matt', green * .5, .05)
            for i, x in enumerate(np.linspace(-hx + .09, hx - .09, 9)):      # tufts that break the top edge
                y = (-.6, .5, 0)[i % 3] * hy; v = [(x - .09, y, H + .23), (x + .09, y, H + .23), (x + r.uniform(-.04, .04), y, H + r.uniform(.28, .34))]
                for q in (1, -1): g.add(v, [(0, -q * .7, .7)] * 3, [(0, 0)] * 3, green * r.uniform(.45, .65), [[0, 1, 2]], 'matt')
        else:
            g.box((2 * hx - .10, 2 * hy - .09, .30), T((0, 0, H + .09)), 'matt', green * .35, .06)      # dark inside, under the leaves
            area = np.array((hx * hy * 4, hx * .34 * 2, hx * .34 * 2, hy * .34 * 2, hy * .34 * 2)); area /= area.sum()      # top, front, back, two ends
            for face in r.choice(5, 480, p=area):
                p = np.array((r.uniform(-hx + .03, hx - .03), r.uniform(-hy + .02, hy - .02), H + r.uniform(-.03, .26))); out = np.zeros(3)
                ax, sg = ((2, 1), (1, -1), (1, 1), (0, -1), (0, 1))[face]; out[ax] = sg; p[ax] = (H + .27 if ax == 2 else sg * (hy, hx)[ax == 0] * 1.0) - sg * r.uniform(0, .045)
                nn = out + r.normal(0, .45, 3); nn /= np.linalg.norm(nn); a = np.cross(nn, r.normal(size=3)); a /= np.linalg.norm(a); b = np.cross(nn, a); col = green * r.uniform(.65, 1.6)
                for s in (1, -1): g.add([p + a * .038, p + b * .023, p - a * .038, p - b * .023], [nn * s] * 4, [(0, 0)] * 4, col, [[0, 1, 2, 3]], 'matt')
    me = g.mesh('planter' + '_hedge' * hedge + '_far' * far, wear, seed); return me if far or length < 1 else unwrapped(me)

# ---------- wheelie bin
@shared
def wheelie_bin(colour=(.006, .022, .015), wear=1.0, seed=0, far=False):
    """Two-wheel 240 l bin, lid shut, 0.62 x 0.80 x 1.09 m (photo 1016): tall and narrow, thin lid sloping to a front lip, wheels at the rear corners. Front towards -Y.
    The same kind at 120 l, textured for the flower kiosks, is parts/street kiosks.wheelie()."""
    g = Geo(); r = np.random.default_rng(seed + 2600); mt, c = worn(colour); T = Matrix.Translation
    def loft(rows, mat, col):      # rows of (z, half width, front y, back y, corner cut)
        P = [[(sx, sy, z(sy) if callable(z) else z) for sx, sy in ((-w, f + q), (-w + q, f), (w - q, f), (w, f + q), (w, b - q), (w - q, b), (-w + q, b), (-w, b - q))] for z, w, f, b, q in rows]
        for lo, hi in zip(P, P[1:]):
            for i in range(8):
                v = np.array([lo[i], lo[(i + 1) % 8], hi[(i + 1) % 8], hi[i]], float); nn = np.cross(v[1] - v[0], v[3] - v[0]); nn /= np.linalg.norm(nn) + 1e-12; g.add(v, [nn] * 4, [(0, lo[i][2]), (.3, lo[i][2]), (.3, hi[i][2]), (0, hi[i][2])], col, [[0, 1, 2, 3]], mat)
        for q, nz in ((P[0], -1), (P[-1], 1)): g.add(q, [(0, 0, nz)] * 8, [(x, y) for x, y, _ in q], col, [list(range(8))], mat)
    Q = .0 if far else .045
    loft([(.015, .225, -.27, .23, Q), (.94, .28, -.34, .34, Q)], mt, c)
    loft([(.94, .30, -.37, .35, Q), (lambda y: 1.022 + .0612 * y, .30, -.37, .35, Q)], mt, np.minimum(c * 1.2, 1))      # rim
    tilt = T((0, 0, 1.035)) @ Matrix.Rotation(math.radians(3.5), 4, 'X')
    g.box((.62, .75, .030), tilt @ T((0, -.015, 0)), mt, c * .95, 0 if far else .012)                  # lid
    g.box((.60, .035, .055), tilt @ T((0, -.385, -.020)), mt, c, 0 if far else .008)                   # front lip
    if not far: g.box((.46, .54, .018), tilt @ T((0, -.03, .022)), mt, c * .9, .008)
    for s in (-1, 1):
        g.tube([(s * .225, .30, .10), (s * .285, .30, .10)], .10, 6 if far else 14, 'paint', (.012, .012, .012))
        if not far:
            g.tube([(s * .285, .30, .10), (s * .292, .30, .10)], .035, 8, 'paint', (.05, .05, .05)); g.box((.045, .08, .07), T((s * .22, .39, 1.02)), mt, c, .008)
    g.tube([(-.25, .43, 1.03), (.25, .43, 1.03)], .019, 3 if far else 8, mt, c)      # handle at the back
    if not far:
        g.box((.09, .004, .022), T((0, -.337, .83)) @ Matrix.Rotation(math.radians(4.3), 4, 'X'), 'paint', (.16, .16, .14), 0)      # a short number, no words
        front = lambda z: -.27 - .07 * (z - .015) / .925 - .002
        for i in range(12):      # dirt: wide soft patches low down and a few runs from the rim, fading into the body colour
            run = i < 4; z = r.uniform(.66, .80) if run else r.uniform(.09, .30); w, h = (r.uniform(.025, .05), r.uniform(.20, .28)) if run else (r.uniform(.09, .16), r.uniform(.06, .14)); x = r.uniform(-.10, .10)
            q = [(x, z)] + [(x + w / 2 * math.cos(t), z + h / 2 * math.sin(t)) for t in np.arange(8) * math.tau / 8]
            g.add([(a, front(b) - i * .0001, b) for a, b in q], [(0, -.997, -.075)] * 9, [((a / .47 + .5) * .3, b) for a, b in q], [np.minimum(c + np.array((.030, .028, .016)) * r.uniform(.5, 1.0), 1)] + [c] * 8, [[0, k + 1, (k + 1) % 8 + 1] for k in range(8)], mt)
    cafe.SPEC.setdefault('matt', dict(rough=.95))
    return unwrapped(g.mesh('wheelie_bin' + '_far' * far, wear, seed, ground=.3))

@shared
def folding_chair(colour=(.27, .22, .165), frame=(.30, .25, .19), wear=.5, seed=0, far=False):
    """Small folding bistro chair, pale taupe: flat steel X legs, slats, bowed back, 0.42 wide, 0.82 high (photo 1004). Looks towards +Y."""
    g = Geo(); r = np.random.default_rng(seed + 2500); wood = np.array(colour)
    def flat(p, q, w, t, mat, col):
        d = Vector(q) - Vector(p); g.box((d.length, w, t), Matrix.Translation((Vector(p) + Vector(q)) / 2) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4(), mat, col, 0)
    for s in (-1, 1):
        x = s * .19; flat((x, .21, .008), (x, -.20, .815), .014, .028, 'paint', frame)          # front foot up into the back
        flat((x * .9, -.22, .008), (x * .9, .17, .450), .014, .028, 'paint', frame)             # back foot up to the seat's front
        if not far: flat((x, -.14, .435), (x, .19, .435), .014, .024, 'paint', frame)
    for i in range(2 if far else 5):
        y = -.11 + .26 * i if far else -.14 + .08 * i; g.box((.40, .20 if far else .055, .016), Matrix.Translation((0, y, .456)), 'paint', wood * r.uniform(.8, 1.2), 0)
    for z, h in ((.79, .07),) if far else ((.80, .045), (.73, .045), (.66, .045)):
        y = .21 - .41 * (z - .008) / .807 + .016; col = wood * r.uniform(.85, 1.15); lean = Matrix.Rotation(math.atan(.41 / .807), 4, 'X')
        if far: g.box((.40, .014, h), Matrix.Translation((0, y, z)) @ lean, 'paint', col, 0)
        else:
            for q in (-1, 1): g.box((.203, .012, h), Matrix.Translation((q * .1, y - .014, z)) @ Matrix.Rotation(-q * .14, 4, 'Z') @ lean, 'paint', col, 0)      # bowed backwards
    if not far:
        for y, z in ((.16, .11), (-.17, .11)): g.tube([(-.19, y, z), (.19, y, z)], .007, 5, 'paint', frame, caps=False)
    return g.mesh('folding_chair' + '_far' * far, wear, seed)

def rossio(name):
    """The accepted Rossio pieces of parts/trees_lamps as meshes: 'lamp_ornate' (two lanterns, 7.7 m), 'lamp_modern' (road lamp, 9 m), 'bench' (stone, long side along X).
    Taken from its part.glb, so build that part first. There is no light version."""
    key = 'props_rossio_' + name; me = bpy.data.meshes.get(key)
    if me: return me
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(pathlib.Path(__file__).resolve().parent.parent / 'trees_lamps/part.glb')); new = [o for o in bpy.data.objects if o not in old]
    me = next(o.data for o in new if o.name.split('.')[0] == name); me.name = key
    for o in new: bpy.data.objects.remove(o)
    return me
