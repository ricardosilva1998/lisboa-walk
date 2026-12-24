# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""South portal, near version. Every element stands where the straight-on photo 1542 shows it: P(x, y, o) turns its pixels into metres from the axis and height for something standing o in front of the wall (the photographer stood 32 m away)."""
import math
import numpy as np
from kit import *
from church import AX, WALL, lathe_out
import carve as C
from carve import band, bracket, bush, candelabrum, canopy, drum, foil, gable, leaf, pinnacle, plate, tone, twisted
import figure as F
D, EYE = 32., -4.3
def P(x, y, o=0.): k = (D - o) / D; return (x - 962) * .01745 * k, EYE + (.95 + (1382 - y) * .0174 - EYE) * k
def S(n, o=0.): return n * .01745 * (D - o) / D                      # a length in pixels
def shaft(m, o, y, z0, z1, r, base=0., mat='dressed', tint=WHITE, rings=()):
    """Slender eight-sided shaft; base: height of its stepped late Gothic foot."""
    if base:
        b = base; loft(m, o, y, [(r * 1.75, 0), (r * 1.75, b * .20), (r * 1.62, b * .22), (r * 1.62, b * .30), (r * 1.70, b * .32), (r * 1.70, b * .36), (r * 1.55, b * .38), (r * 1.55, b * .52), (r * 1.64, b * .54), (r * 1.64, b * .58), (r * 1.45, b * .60), (r * 1.45, b * .76), (r * 1.60, b * .79), (r * 1.60, b * .84), (r * 1.25, b * .92), (r * 1.0, b)], z0, 8, .5, mat, tint); z0 += b
    loft(m, o, y, [(r, 0), (r, z1 - z0)], z0, 8, .5, mat, tint)
    for a in np.arange(8) * math.pi / 4 + math.pi / 8:
        if math.cos(a) > -.5: tube(m, [(o + r * math.cos(a), y + r * math.sin(a), z0), (o + r * math.cos(a), y + r * math.sin(a), z1)], r * .13, mat, 5, False, tint)
    for z in rings: loft(m, o, y, [(r, 0), (r * 1.4, r * .3), (r * 1.4, r * .6), (r, r * .9)], z, 8, .5, mat, tint)
def niche(m, o, y, zf, zt, w, fig, z_foot, tip, turn=0., mirror=False, under=None, d=.30, tint=WHITE):
    """Figure on its console with canopy. zf: feet, zt: top of the head, w: width of console, tip: top of the canopy, under: foot of the pillar or None for a hanging console."""
    h = zt - zf; F.put(m, fig, o, y, zf, h, turn, mirror, 1.16); bracket(m, o, y, zf, w * 1.08, w * (.85 if under is None else .75), tint=tint)
    if under is not None: twisted(m, o, y, under, zf - w * .72, w * .21, tint)
    if tip: canopy(m, o - .02, y, zt + h * .13, w * 1.18, tip - zt - h * .13, tint)
FOLK = ('james', 'elder', 'bishop', 'nun', 'andrew', 'peter', 'queen', 'bart', 'paul')      # robes_list.py; high up only women, bishops and queens (photo 1418)
def near(m):
    t = Mesh(); fine, figs = [[F.carved(n, l) for n in FOLK] for l in (0, 1)]                 # up high: fewer points
    base(t); [pier(t, s, figs, fine) for s in (-1, 1)]; doorway(t, fine); arch_(t); upper(t, figs); crown_(t); south(m, t, WALL, AX)
def base(m):
    """Steps, and the bench round the feet of the piers."""
    for i in range(3): e = .35 * i; line = [(-.2, -7.9 + e), (3.6 - .4 * i, -7.9 + e), (3.6 - .4 * i, 7.9 - e), (-.2, 7.9 - e)]; skirt(m, line, [(-.05, G + .3 * i - .02), (0, G + .3 * i), (0, G + .3 * i + .24), (.05, G + .3 * i + .25), (.05, G + .3 * i + .285), (.02, G + .3 * i + .30), (-.45, G + .3 * i + .30)], 'worn', (.93, .90, .86))
    m.add([(-.7, -7.3, G + .9), (2.9, -7.3, G + .9), (2.9, 7.3, G + .9), (-.7, 7.3, G + .9)], [[0, 1, 2, 3]], 'worn', tint=(.92, .89, .85)); g = G + .9
    for s in (-1, 1):
        q = [(-.1, 6.45), (2.45, 6.45), (2.45, 3.25), (1.0, 2.62), (-.1, 2.62)]; q = [(a, b) for a, b in q[::-1]] if s > 0 else [(a, -b) for a, b in q]
        skirt(m, q, [(-.12, g), (-.12, g + .34), (0, g + .36), (.05, g + .42), (.05, g + .50), (0, g + .56), (-.10, g + .58), (-.10, g + .66), (-.22, g + .70), (-1.2, g + .72)], 'dressed', (.97, .95, .92))
PO = 1.95                                                             # front of the piers
def pier(m, s, figs, fine):
    """Square pier with a figure on each free side: two corner shafts, niche between, canopy; above the ledge a cluster with two more figures and a gable."""
    y0, y1 = 3.72, 5.93; c = s * (y0 + y1) / 2; g = G + 1.58; Z = lambda y, o=PO: P(0, y, o)[1]; top = Z(1212); a = PO - .42
    column(m, [(-.2, c - .72), (a, c - .72), (a, c + .72), (-.2, c + .72)], g - .1, top, 'ashlar', top=False)
    for sy in (-1, 1): # flat tracery low on the backs, cusps under the cornice
        run(m, [(a - .02, top - .10), (a + .14, top - .04), (a + .30, top), (a + .30, top + .10), (a, top + .14)], c - 1.0, c + 1.0, 'dressed') if sy > 0 else None
    rope(m, [(PO + .02, c - 1.04, top + .10), (PO + .02, c + 1.04, top + .10)], .07); [gablet_down(m, a + .10, c + k * .34, top - .08, .34) for k in (-1, 0, 1)]
    plate(m, 'blind', a + .01, c - .66, c + .66, g + .10, g + 1.75, .05, cell=.11)      # flat tracery behind the twisted pillar
    zt = P(0, 1180, PO)[1]
    for e in (-1, 1):                                                 # the corner shafts with their capitals half way
        y = c + e * .84; o = PO - .20; mid = Z(1405); shaft(m, o, y, g - .05, mid, .20, 1.72); bush(m, o, y, mid + .12, .22); loft(m, o, y, [(.20, 0), (.30, .16), (.30, .24), (.16, .5)], mid + .06, 8, .5, 'dressed'); [gable(m, o, y, mid + .20, .30, .55, k) for k in (-45, 0, 45)]; shaft(m, o, y, mid + .5, zt, .145, rings=(top - .02, zt - .12)); pinnacle(m, o, y, zt, .15, 1.35, .15, k=.55)
        w = c + e * .46; oo = PO - .24; lathe(m, [(.02, -.55), (.13, -.36), (.16, -.14), (.10, -.06), (.08, .05), (.08, .55), (.12, .6), (.08, .65), (.08, 1.2), (.12, 1.25), (.08, 1.3), (.085, 1.95), (.15, 2.1), (.15, 2.2), (.10, 2.3), (.13, 2.55), (.16, 2.7), (.07, 2.85), (.02, 3.2)], (oo, w, Z(1520)), 'dressed', 9); [foil(m, (oo + .085, w, Z(1520) + q), (1, 0, 0), .10, 1.57, WHITE, False, .5) for q in (.32, .92, 1.6)]; bush(m, oo, w, Z(1520) - .28, .12)
    f0, f1 = (5, 8) if s < 0 else (4, 7)
    niche(m, PO - .14, c, Z(1505, PO), Z(1401, PO), .86, fine[f0], 0, Z(1235, PO), under=g - .05, mirror=s > 0)
    for side, o_, f, tip in ((-1, PO - .95, f1, 1290), (1, .45, 0 if s < 0 else 8, 1300)):                                       # inner side (towards the doors) and outer side
        t = Mesh(); zf = Z(1505, .5); niche(t, 0, 0, zf, zf + 1.42, .62, fine[f], 0, Z(1290, .5), under=g - .05 if side < 0 else None, mirror=side > 0); y = s * (4.83 + side * (.72 + .30)); out(m, t, (o_, y), 90 * side * s * (1 if side > 0 else 1) if side > 0 else -90 * s)
    for o_ in (.10, .95, 1.15):                                       # more shafts along the inner side
        shaft(m, o_ if o_ < 1 else 1.42, s * 3.92, g - .05, Z(1390, .8), .12, 1.4); bush(m, o_ if o_ < 1 else 1.42, s * 3.92, Z(1385, .8), .16)
    # the cluster above the ledge: a solid pier with a square spur in front, on each side of it a large figure under a drum, a gabled cornice, a big knot of leaves on a stem (photo 1418)
    o = 1.05; T = lambda q: P(0, q, o)[1]; zl = top + .14; zu = T(838); column(m, [(-.1, c - .66), (o - .12, c - .66), (o - .12, c + .66), (-.1, c + .66)], zl - .1, zu, 'dressed', tone(.86)); column(m, [(o - .4, c - .80), (PO - .1, c - .80), (PO - .1, c + .80), (o - .4, c + .80)], zl - .02, zl + .16, 'dressed', pts1=[(o - .4, c - .66), (PO - .5, c - .66), (PO - .5, c + .66), (o - .4, c + .66)])
    q = lambda f, w: [(o - .3, c - w), (f, c - w), (f, c + w), (o - .3, c + w)]
    for z0, z1, f, w in ((zl, T(1100), .52, .19), (T(1100), T(990), .46, .16), (T(990), T(880), .40, .15), (T(880), zu, .34, .14)): column(m, q(o + f, w), z0, z1, 'dressed'); column(m, q(o + f + .05, w + .05), z1 - .10, z1, 'dressed', pts1=q(o + f, w)); z1 - z0 > 1.2 and gable(m, o + f - w * .62, c, z1 - .55, w * 2.2, .55, 0)
    for z0, z1, f, w in ((T(985), T(895), .41, .27), (T(875), T(845), .35, .25)): band(m, [(o + f, c, z0), (o + f, c, z1)], w, name='urns')
    for e, f in ((-1, 3 if s < 0 else 8), (1, 1 if s < 0 else 2)):
        y = c + e * .46; zf, zh = T(1094), T(1008); shaft(m, o + .12, y, zl, zf - .40, .21, .5); F.put(m, figs[f], o + .16, y, zf, zh - zf, e * 14, e > 0, 1.24); bracket(m, o + .12, y, zf, .66, .62)
        canopy(m, o + .10, y, T(1000), .66, T(958) - T(1000), tiers=1, spire_=False); lathe(m, [(.25, 0), (.25, T(925) - T(958)), (.31, T(921) - T(958)), (.33, T(914) - T(958)), (.22, T(911) - T(958))], (o + .08, y, T(958)), 'dressed', 14); [ball(m, (o + .08 + .30 * math.cos(w), y + .30 * math.sin(w), T(915)), .055, 'dressed', 6, 4) for w in np.linspace(-1.5, 1.5, 7)]
        canopy(m, o + .06, y, T(908), .56, T(872) - T(908), tiers=1, spire_=False); bush(m, o + .06, y, T(862), .24); bush(m, o + .18, y + e * .08, T(806), .24)
    for e in (-1, 1): line = [(c + e * .98, T(842)), (c + e * .55, T(833)), (c, T(818))]; sweep(m, line if e > 0 else line[::-1], [(-.14, o - .5), (.10, o - .5), (.13, o + .34), (.03, o + .38), (-.10, o + .24)], 'dressed'); tube(m, [(o + .28, *k) for k in line], .06, 'dressed', 7)
    column(m, [(-.1, c - .7), (o + .1, c - .7), (o + .1, c + .7), (-.1, c + .7)], T(842), T(822), 'dressed'); zz = T(822); z4 = T(668); loft(m, .75, c, [(.40, -.05), (.34, .15), (.22, .35), (.18, (z4 - zz) * .75), (.10, z4 - zz)], zz, 8, .5, 'dressed')
    for z, r in ((784, .27), (742, .36), (706, .22), (680, .15)): bush(m, .75, c, T(z), r, 1., 'dressed', WHITE, 6)
def gablet_down(m, o, y, z, w):
    """Hanging cusp: round loops with a drop, under a cornice."""
    for s in (-1, 1): tube(m, [(o, y + s * w * (.25 + .22 * math.cos(a)), z - w * .24 * (1 + .9 * math.sin(a))) for a in np.linspace(.0, math.tau, 9)], w * .055, 'dressed', 5)
    ball(m, (o, y, z - w * .55), w * .13, 'dressed', 7, 5); ball(m, (o, y + w * .5, z - w * .30), w * .10, 'dressed', 6, 4)
AO = 1.15                                                             # face of the great arch
def arch_(m):
    """Great round arch: hood roll that turns up into the ogee, two leafy bands between rolls, coming back towards the doors."""
    zs, za = .30, 3.62; W = 6.62; line = lambda o, g, n=26: [(o, *q) for q in ogive(0, W, G + 1.6, zs, za, n, g)][1:-1]; flat = lambda g, n=26: ogive(0, W, G + 1.6, zs, za, n, g)
    sp = [(-4.4, G + 1.6), (4.4, G + 1.6), (4.4, 3.2), (3.7, 3.85), (2.1, 4.95), (-2.1, 4.95), (-3.7, 3.85), (-4.4, 3.2)]; slab(m, sp[1:] + sp[:1] + flat(.86)[::-1], [], -.3, AO - .30, 'carved', (.97, .94, .90), back=False)        # wall above the arch
    prof = [(AO - .30, .96), (AO + .02, .96), (AO - .02, .81), (AO - .24, .79), (AO - .28, .44), (AO - .06, .42), (AO - .12, .32), (AO - .38, .30), (AO - .50, .02), (AO - .36, 0.0), (AO - .75, -.02)]
    for z in (2.2, 3.12, 4.04): plate(m, 'scroll', AO - .29, -4.3, 4.3, z, z + .92, .12, lambda y, z_: ogive_in(sp, y, z_, .06) and not ogive_in(flat(.92), y, z_, 0), .075)
    for s in (-1, 1): column(m, [(-.35, s * 3.80 - .52), (.36, s * 3.80 - .52), (.36, s * 3.80 + .52), (-.35, s * 3.80 + .52)], G + .9, 1.2, 'dressed', (.90, .88, .84)); [shaft(m, .36, s * y, G + 1.52, .5, .06, .9) for y in (3.36, 3.72)]
    for s in (-1, 1): m.add([(.365, s * 3.40, G + 1.6), (.365, s * 3.70, G + 1.6), (.365, s * 3.70, 1.15), (.365, s * 3.40, 1.15)][::s], [[0, 1, 2, 3]], 'dressed', tint=C.SHADE); band(m, [(.40, s * 3.55, G + 1.62), (.40, s * 3.55, 1.1)], .30, seed=3 + s)
    P_ = [np.array(line(o, g)) for o, g in prof]; dark = (2, 3, 4, 6, 7, 8)
    for i, (a, b) in enumerate(zip(P_, P_[1:])): C.ground(m, a, b, tint=(C.SHADE if i in dark else WHITE))
    for o, g, r in ((AO - .04, .88, .115), (AO - .09, .37, .080), (AO - .40, -.03, .090)): tube(m, line(o, g), r, 'dressed', 9)
    band(m, line(AO - .22, .615), .40, seed=2, depth=.22); band(m, line(AO - .43, .16), .32, .38, seed=1, depth=.22)
    for s in (-1, 1):                                                 # the ogee: rolls sweeping up to the console of the Madonna
        q = [P(x, y, AO) for x, y in ((800, 1212), (830, 1186), (870, 1168), (905, 1150), (930, 1128), (946, 1106), (955, 1086))]; q = [(-abs(a) * (1 if s < 0 else -1), b) for a, b in q]; tube(m, [(AO - .02, *a) for a in q], [.12, .12, .115, .11, .10, .09, .08], 'dressed', 9); tube(m, [(AO - .08, a * .985, b - .16) for a, b in q[1:]], .055, 'dressed', 7)
        y = s * P(900, 0, .9)[0]; z = P(0, 1132, .9)[1]; band(m, [(AO - .34, y_, z + .06) for y_ in np.linspace(s * .45, s * 1.80, 8)], .44, seed=8 + s); bush(m, AO - .25, s * P(925, 0, .9)[0] * -1, P(0, 1125, .9)[1], .15)
    z = P(0, 1104, .9)[1]; run(m, [(AO - .40, z - .1), (AO - .30, z - .06), (AO - .18, z + .04), (AO - .18, z + .12), (-.2, z + .16)], -1.85, 1.85, 'dressed'); bush(m, AO - .1, 0, P(0, 1130, AO)[1], .16)
def ogive_in(q, y, z, e=.10): return all((b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (y - a[0]) > e * math.dist(a, b) for a, b in zip(q, q[1:]))
def doorway(m, figs):
    """Embrasure, the ribbed half vault, tympanum with two scenes, frieze, two doors and the pillar between them."""
    g = G + .9; o0 = -.35; zs, za = .30, 3.62; W = 6.62; big = ogive(0, W, g, zs, za, 24); Q = lambda x, y, o=-.2: P(x, y, o)
    dw = 1.02; zt = Q(0, 1465)[1]; r = .52; cy = 1.46
    door = lambda s, e=0.: [(s * cy + dw + e, g), (s * cy + dw + e, zt - r), *[(s * cy + (dw - r) + (r + e) * math.cos(a), zt - r + (r + e) * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)], *[(s * cy - (dw - r) + (r + e) * math.cos(a), zt - r + (r + e) * math.sin(a)) for a in np.linspace(math.pi / 2, math.pi, 7)], (s * cy - dw - e, zt - r), (s * cy - dw - e, g)]
    zc = Q(0, 1400)[1]; free = lambda y, z: ogive_in(big, y, z) and ((abs(y) - 1.62) / 1.60) ** 2 + ((z - zc) / 1.80) ** 2 > 1 and not (abs(y) < .36 and z > 1.9) and z > zc
    for i in range(3): plate(m, 'scroll', o0 - .01, -3.2, 3.2, zc + i * .86, zc + (i + 1) * .86, .07, free, .07, tint=(.93, .91, .87))
    n = len(big); m.add([(AO - .7, *q) for q in big] + [(o0, *q) for q in big], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'dressed', True, (.90, .88, .84)); pane(m, big, [door(-1, .30), door(1, .30)], o0, 'carved', (.97, .95, .91))
    for s in (-1, 1):
        d, e = door(s), door(s, .30); k = len(d); m.add([(o0, *q) for q in e] + [(o0 - .10, *q) for q in d], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], 'dressed', tint=(.93, .91, .87)); m.add([(o0 - .10, *q) for q in d] + [(o0 - .45, *q) for q in d], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], 'dressed', tint=(.9, .87, .82)); tube(m, [(o0 + .03, *q) for q in door(s, .36)], .07, 'dressed', 8); tube(m, [(o0 - .05, *q) for q in door(s, .02)], .045, 'dressed', 8)
        lathe_out(m, [(.30, 0), (.30, .08), (.24, .13), (.19, .06), (.02, .09)], 18, 'dressed', WHITE, (o0, s * cy, zt + .17)); plate(m, 'scroll', o0 + .07, s * cy - .235, s * cy + .235, zt - .065, zt + .405, .10, lambda y, z: math.hypot(y - s * cy, z - zt - .17) < .185, .035, (.375, .5))
        candelabrum(m, o0 + .01, s * 2.84, g + .45, zt - .45, .40); candelabrum(m, o0 + .01, s * .43, g + 1.0, zt - .45, .20); [band(m, [(o0 + .01, s * cy + e * (.24 + (dw - r - .24) * t if t < 1 else dw - r + (r + .20) * math.sin(t - 1)), zt + .19 if t < 1 else zt - r + (r + .19) * math.cos(t - 1)) for t in (0, .5, .99, 1.2, 1.5, 1.8, 2.1, 2.4)], .27, name='vine', seed=3) for e in (-1, 1)]
        leafdoor(m, o0 - .38, s * cy, dw, g + .02, zt, r)
        # tympanum half: carved scene under its own small arch, big plants, kneeling figure
        y0, y1 = sorted((s * .20, s * 3.05)); c = s * 1.62; ar = [(c + 1.42 * math.cos(a), Q(0, 1400)[1] + 1.62 * math.sin(a)) for a in np.linspace(0, math.pi, 17)]; slab(m, ar, [], o0, o0 + .04, 'carved', back=False); sweep(m, ar, [(-.02, o0), (.22, o0), (.20, o0 + .10), (0, o0 + .10)], 'dressed'); tube(m, [(o0 + .10, *q) for q in ar], .04, 'dressed', 6)
        zb = Q(0, 1402)[1]
        plate(m, 'jerome' if s < 0 else 'cross', o0 + .03, c - 1.40, c + 1.40, zb + .02, zb + 1.60, .13, lambda y, z: ((y - c) / 1.47) ** 2 + ((z - zb) / 1.68) ** 2 < 1, .035, (0, 1))
        if s > 0:                                                     # the crucifixion in the round in front of its sheet: ledge, cross, body, two mourners (photo 1419)
            oc = o0 + .20; box(m, o0, oc + .10, c - .95, c + .95, zb + .22, zb + .30, 'dressed', .02); box(m, oc - .05, oc, c - .05, c + .05, zb + .30, zb + 1.52, 'dressed'); box(m, oc - .05, oc, c - .42, c + .42, zb + 1.17, zb + 1.26, 'dressed')
            tube(m, [(oc + .05, c - .02, zb + .36), (oc + .09, c + .04, zb + .55), (oc + .05, c - .01, zb + .72), (oc + .06, c + .01, zb + .92), (oc + .05, c, zb + 1.10)], [.032, .040, .058, .056, .066], 'figure', 8, True); ball(m, (oc + .08, c + .035, zb + 1.19), (.055, .050, .065), 'figure', 8, 6); box(m, oc, oc + .07, c - .075, c + .075, zb + .64, zb + .76, 'figure', .02)
            for e in (-1, 1): tube(m, [(oc + .05, c + e * .06, zb + 1.09), (oc + .03, c + e * .22, zb + 1.13), (oc + .02, c + e * .38, zb + 1.23)], [.032, .024, .020], 'figure', 6, True); F.put(m, F.carved('nun', 2), oc, c + e * .64, zb + .30, .66, -e * 30, e > 0)
        # ribs of the half vault with bosses
        b = Q(865 if s < 0 else 1057, 1245, .3); A = lambda pts: tube(m, pts, .085, 'dressed', 8) or tube(m, [(o - .08, y, z) for o, y, z in pts], .12, 'dressed', 6, False, (.9, .88, .84))
        bez = lambda p, q, r_: [tuple((1 - t) ** 2 * np.array(p) + 2 * t * (1 - t) * np.array(q) + t * t * np.array(r_)) for t in np.linspace(0, 1, 11)]
        A(bez((o0 + .05, s * .06, 1.02), (o0 + .10, s * .42, 2.45), (.25, *b))); A(bez((o0 + .05, s * 3.2, .9), (.1, s * 2.85, 2.4), (.25, *b))); A(bez((.25, *b), (.45, s * 1.35, 3.15), (AO - .55, s * .72, 3.55))); A(bez((.25, *b), (.4, s * 2.1, 3.1), (AO - .55, s * 2.35, 2.72))); bush(m, .28, *b, .21)
        y = s * 3.08                                                  # two figures in the embrasure
        for o, yy, f in ((AO - .72, s * 3.12, 7 if s < 0 else 0), (o0 + .30, s * 2.92, 4 if s < 0 else 1)): zf = P(0, 1518, .3)[1]; niche(m, o, yy, zf, zf + 1.36, .50, figs[f], 0, zf + 2.75, turn=-s * 55, under=G + 1.52, mirror=s > 0)
        for o in (AO - .42, AO - .98): shaft(m, o, s * 3.24, G + 1.52, 1.0, .055, .9)
    z0, z1 = Q(0, 1428)[1], Q(0, 1405)[1]; w = 3.1; run(m, [(o0, z0 - .12), (o0 + .10, z0 - .08), (o0 + .14, z0 - .02), (o0 + .05, z0 + .03), (o0 + .05, z1 - .03), (o0 + .16, z1 + .01), (o0 + .16, z1 + .05), (o0, z1 + .07)], -w, w, 'dressed'); rope(m, [(o0 + .15, -w, z1 + .07), (o0 + .15, w, z1 + .07)], .04)
    band(m, [(o0 + .05, -w, (z0 + z1) / 2), (o0 + .05, w, (z0 + z1) / 2)], z1 - z0 - .02, name='medal')
    lathe_out(m, [(.02, .0)], 6) if 0 else None; sh = Q(962, 1262, .5); shield(m, .42, *sh, .95); ball(m, (.45, sh[0], sh[1] + .62), (.10, .16, .20), 'dressed', 9, 7); finial(m, .42, sh[0], sh[1] + .75, .4); bush(m, .30, 0, 3.35, .15)
    # pillar between the doors
    o = .12; lathe(m, [(.46, 0), (.46, .22), (.40, .30), (.40, .45), (.30, .62), (.27, .80), (.31, .86), (.25, .95)], (o - .12, 0, g), 'dressed', 14); box(m, o0 - .45, o0 + .10, -.36, .36, g, 1.0, 'dressed', .05); [leaf(m, o + .16, e * .16, g + .30, .4 * e, .8) for e in (-1, 1)]
    zk = P(0, 1528, .2)[1]; niche(m, o + .05, 0, zk, zk + 1.36, .56, F.carved('knight'), 0, P(0, 1290, .2)[1], under=g + .9)
def shield(m, o, y, z, h):
    k = h / 2; pts = [(-.72 * k, k), (-.72 * k, -.25 * k), (-.45 * k, -.75 * k), (0, -k), (.45 * k, -.75 * k), (.72 * k, -.25 * k), (.72 * k, k)]; slab(m, [(y + a, z + b) for a, b in pts], [], o - .06, o + .04, 'dressed', back=False); sweep(m, [(y + a * .93, z + b * .93) for a, b in ccw(pts)], [(-.02, o + .04), (.03, o + .04), (.02, o + .07), (-.01, o + .07)], 'dressed', closed=True); [ball(m, (o + .04, y + a * k, z + b * k), (.02, .06, .08), 'dressed', 6, 4) for a, b in ((0, .35), (-.3, .1), (.3, .1), (0, 0), (0, -.35))]
def leafdoor(m, o, c, w, z0, z1, r):
    """Panelled leaf: stepped frames round pointed bosses, rows of nails (photos 1423, 1503)."""
    zm = z0 + (z1 - z0) * .69; a = [(c + w, z0), (c + w, z1 - r), *[(c + (w - r) + r * math.cos(q), z1 - r + r * math.sin(q)) for q in np.linspace(.2, math.pi / 2, 6)], *[(c - (w - r) + r * math.cos(q), z1 - r + r * math.sin(q)) for q in np.linspace(math.pi / 2, math.pi - .2, 6)], (c - w, z1 - r), (c - w, z0)]; pane(m, a, [], o, 'door'); box(m, o, o + .09, c - w, c + w, zm - .05, zm + .05, 'door', .03)
    def nest(y0, y1, a_, b_, n, d):
        for i in range(n): e = i * d; h = .012 * (n - i) if 0 else .012 * i + .02; q = rect(y0 + e, y1 - e, a_ + e, b_ - e); sweep(m, q, [(-.045, o), (0, o), (-.008, o + h), (-.030, o + h + .012)], 'door', closed=True)
        e = n * d; y0, y1, a_, b_ = y0 + e, y1 - e, a_ + e, b_ - e; yy, zz = (y0 + y1) / 2, (a_ + b_) / 2; k = o + .10; m.add([(o + .02, y0, a_), (o + .02, y1, a_), (o + .02, y1, b_), (o + .02, y0, b_), (k + .03, yy - .05, zz - .05), (k + .03, yy + .05, zz - .05), (k + .03, yy + .05, zz + .05), (k + .03, yy - .05, zz + .05)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], 'door')
    h = (zm - z0 - .22) / 2; nest(c - w + .20, c + w - .20, z0 + .14, z0 + .14 + h * .93, 5, .09); nest(c - w + .20, c + w - .20, z0 + .14 + h * 1.02, zm - .14, 5, .09); [nest(c + s * .37 - .30, c + s * .37 + .30, zm + .26, zm + .74, 3, .06) for s in (-1, 1)]
    pts = [(c + s * (w - .10), z) for s in (-1, 1) for z in np.arange(z0 + .12, z1 - r, .21)] + [(y, z) for z in (z0 + .08, z0 + .14 + h * .97, zm - .10, zm + .12) for y in np.arange(c - w + .22, c + w - .15, .21)] + [(c + s * ((w - r) + (r - .10) * math.cos(q)), z1 - r + (r - .10) * math.sin(q)) for s in (-1, 1) for q in (.5, .9, 1.3)]
    for y, z in pts: ball(m, (o + .012, y, z), (.022, .024, .024), 'iron', 6, 4)
def post(m, o, y, z0, z1, w, cut=(), foot=.5):
    """Square pier of the upper tier: stepped foot, plain face; cut: the heights (from, to) that carry vases and leaves between two ledges."""
    q = lambda e: [(-.1, y - w / 2 - e), (o + e, y - w / 2 - e), (o + e, y + w / 2 + e), (-.1, y + w / 2 + e)]; column(m, q(0), z0, z1, 'dressed')
    for a, b, e in ((0, .34, .10), (.40, .72, .07)): column(m, q(e), z0 + foot * a, z0 + foot * b, 'dressed', pts1=q(e)); column(m, q(e), z0 + foot * b, z0 + foot * (b + .10), 'dressed', pts1=q(.01))
    for a, b in cut: band(m, [(o + .005, y, a), (o + .005, y, b)], w * .92, name='urns', seed=round(a * 3)); [column(m, q(.05), z - .06, z + .03, 'dressed', pts1=q(.05)) or column(m, q(.05), z + .03, z + .09, 'dressed', pts1=q(.0)) for z in (a, b)]
def tip(m, o, y, z0, z1, r):
    """End of a pier: stem with three knots of leaves."""
    h = z1 - z0; loft(m, o, y, [(r * 1.1, 0), (r * 1.25, h * .05), (r * .7, h * .12), (r * .35, h * .85), (.01, h)], z0, 8, .5, 'dressed'); [bush(m, o, y, z0 + h * e, r * k, 1., 'dressed', WHITE, 5) for e, k in ((.20, 1.55), (.52, 1.15), (.82, .8))]
def pierced(m, o, y, z0, z1, w):
    """Block of thick loops and leaves that hangs below the lowest console."""
    h = z1 - z0; c = z0 + h * .5; bush(m, o + .02, y, c, w * .20); tube(m, [(o - .02, y, z1), (o - .02, y, z0 + h * .1)], w * .10, 'dressed', 6)
    for e in (-1, 1):
        for f in (-1, 1): tube(m, [(o, y + e * w * a, c + f * h * b) for a, b in ((.04, .05), (.20, .30), (.38, .44), (.48, .30), (.42, .14), (.30, .18))], [w * .11, w * .12, w * .13, w * .12, w * .10, w * .12], 'dressed', 6, True, WHITE, 1., (1, 0, 0))
def upper(m, figs):
    """Window with the Madonna; on both sides two rows of large figures on heavy consoles, between solid piers (photo 1418)."""
    y0, z0 = P(900, 1072, 0); w = -2 * y0; za = P(0, 835, 0)[1]; zs = za - w / 2 * .95; H = lambda g: ogive(0, w, z0, zs, za, 16, g)
    prof = [(.30, 1.10), (.38, .92), (.20, .80), (.10, .74), (-.12, .42), (-.12, .34), (-.45, .02), (-.75, 0)]; pr = [np.array([(o, *q) for q in H(g)]) for o, g in prof]
    for a, b, mt in zip(pr, pr[1:], (1, 1, .9, .55, .9, .8, .75)): n = len(a); m.add([tuple(q) for q in a] + [tuple(q) for q in b], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'dressed', True, tone(mt))
    L_ = lambda o, g: [(o, *q) for q in H(g)]; tube(m, L_(.34, 1.00), .13, 'dressed', 10); tube(m, L_(.14, .76), .06, 'dressed', 8); tube(m, L_(-.10, .38), .06, 'dressed', 8); band(m, L_(.02, .58), .40, .6, seed=6, depth=.24); pane(m, H(0), [], -.70, 'glass')
    for y in np.linspace(y0, -y0, 5)[1:-1]: box(m, -.70, -.66, y - .018, y + .018, z0, za, 'iron')
    for z in np.arange(z0 + .5, za - .1, .86): box(m, -.70, -.66, y0, -y0, z - .018, z + .018, 'iron')
    m.add([(-.75, y0 - .02, z0), (-.75, -y0 + .02, z0), (.45, -y0 + .7, z0 - .22), (.45, y0 - .7, z0 - .22)], [[0, 1, 2, 3]], 'dressed')
    for s in (-1, 1): zf = P(0, 978, 0)[1]; niche(m, -.12, s * (w / 2 + .24), zf, P(0, 922, 0)[1], .36, figs[1 if s < 0 else 0], 0, P(0, 835, 0)[1], turn=-s * 35, mirror=s > 0); bush(m, .0, s * (w / 2 + .26), zs + .1, .16)
    zf = P(0, 1042, AO)[1]; niche(m, AO - .05, .03, zf, P(0, 934, AO)[1], .78, F.mother(), 0, None); bracket(m, AO - .08, 0, P(0, 1075, AO)[1], .5, .55); bush(m, AO - .06, 0, P(0, 1072, AO)[1], .22)
    T = lambda y: P(0, y, .6)[1]
    for s in (-1, 1):
        Y = lambda x: s * abs(P(x, 0, .6)[0]); k = 0 if s < 0 else 1
        column(m, [(-.1, min(Y(716), Y(862))), (.05, min(Y(716), Y(862))), (.05, max(Y(716), Y(862))), (-.1, max(Y(716), Y(862)))], T(1200), T(775), 'dressed', (.60, .57, .52))
        y = Y(847); post(m, .74, y, T(1180), T(742), .40, ((T(1045), T(958)), (T(930), T(770))), .75); tip(m, .56, y, T(742), T(624), .20)                         # inner pier, beside the window
        zf = T(1030); F.put(m, figs[1 + k], .84, y, zf, T(968) - zf, 0, s > 0, 1.1); bracket(m, .80, y, zf, .38, .34); canopy(m, .78, y, T(964), .40, T(925) - T(964), tiers=1, spire_=False)
        y = Y(782); post(m, .62, y, T(1168), T(775), .34, ((T(1055), T(905)), (T(885), T(800))), .80); tip(m, .46, y, T(775), T(692), .17)                          # pier between the two figure columns
        for x, w, up, low, ff, end in ((743, .84, (785, 883), (957, 1050), (6, 2) if s < 0 else (3, 6), 690), (815, .62, (796, 891), (972, 1062), (2, 6) if s < 0 else (3, 2), 655)):
            y = Y(x); o = .52
            for (zh, zf), f in ((up, ff[0]), (low, ff[1])): F.put(m, figs[f], o, y, T(zf), T(zh) - T(zf), -s * 5, (x + f) % 2 > 0, 1.30 if x < 800 else 1.10)
            zc = T(low[0] - 4); zb = T(up[1]); bracket(m, o, y, zb, w, (zb - zc) * .52); canopy(m, o - .02, y, zc, w * .98, (zb - zc) * .52, tiers=1, spire_=False); lathe(m, [(w * .30, 0), (w * .30, (zb - zc) * .16)], (o - .02, y, zc + (zb - zc) * .50), 'dressed', 12)      # one mass from the lower figure's canopy to the upper one's console
            bracket(m, o, y, T(low[1]), w, .62); pierced(m, o - .05, y, T(1140), T(1080), w * .95); zc = T(up[0] - 5)
            if x > 800: canopy(m, o, y, zc, w, T(end) - zc)
            else: n = 9; e = np.linspace(-1.75, 1.75, 2 * n + 1); r = w * .5; V = [(o + r * q * math.cos(a) * (1 + .05 * (i % 2)), y + r * q * math.sin(a) * (1 + .05 * (i % 2)), zc + z) for q, z in ((1., -.06), (1.08, .05), (1.02, .22), (.74, .42), (.50, .50)) for i, a in enumerate(e)]; N = len(e); m.add(V, [[j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i] for j in range(4) for i in range(N - 1)], 'dressed', True); m.add(V[:N], [list(range(N))[::-1]], 'dressed', tint=tone(.3)); rope(m, [(o + r * 1.08 * math.cos(a), y + r * 1.08 * math.sin(a), zc + .02) for a in e[::2]], .05); drum(m, 'leafy', o, y, [(r * .60, zc + .42), (r * .52, zc + .80)], .05); tip(m, o, y, zc + .78, T(end), .20)      # shell with a cone of leaves
            [bush(m, .10, y + e * w * .30, T(1160), .17) for e in (-1, 1)]
        [bush(m, .5, Y(x), T(y), r_) for x, y, r_ in ((868, 762, .24), (872, 735, .18))]
        tube(m, [(.45, Y(846), T(640)), (.5, Y(862), T(655)), (.5, Y(884), T(630))], .07, 'dressed', 6)
def crown_(m):
    """Canopy over the window, the column growing out of it, the archangel in his lantern, the spire with the cross."""
    o = .62; T = lambda y, q=o: P(0, y, q)[1]; r = .98
    z0, z1, n = T(738), T(676), 20; u = np.linspace(-1, 1, n + 1); k = np.linspace(0, 1, 8); plan = np.array([(np.interp(abs(q), [0, .42, 1], [1.05, 1.05, .10]), math.copysign(np.interp(abs(q), [0, .42, 1], [0, .55, 1.22]), q)) for q in u]); foot = np.c_[0 * u + .06, u * 1.16]; g = k ** 1.7
    B = np.stack([foot[:, None, i] * (1 - g) + plan[:, None, i] * g for i in (0, 1)] + [np.repeat((z0 + (z1 - z0) * k)[None], n + 1, 0)], -1); C.sheet(m, 'blind', B, u * .22 + .5, k, .05, (1, 0, -1), tone(.86), edge=False)      # the ribbed shelf over the window, hollow like a shell
    for i in range(0, n + 1, 4): tube(m, B[i] + (.02, 0, -.02), .05, 'dressed', 6)
    for i in range(0, n - 3, 4): [tube(m, [B[i + (j if e > 0 else 4 - j), round(j * 7 / 4)] + (.02, 0, -.02) for j in range(5)], .035, 'dressed', 5) for e in (-1, 1)]
    ed = np.c_[plan[:, 0], plan[:, 1]][[0, 6, 14, 20]]; ed = [tuple(q) for q in ed]; skirt(m, ed, [(-.05, z1 - .10), (.10, z1 - .04), (.10, z1 + .04), (.02, z1 + .08), (.02, z1 + .26), (.12, z1 + .30), (.12, z1 + .38), (-.5, z1 + .40)], 'dressed'); rope(m, [(a * 1.07, b * 1.04, z1 + .34) for a, b in ed], .06); rope(m, [(.10, -1.2, z0), (.10, 1.2, z0)], .07)
    for i in range(3): a, b = np.array(ed[i]), np.array(ed[i + 1]); d = (b - a) / np.linalg.norm(b - a); q = np.array([d[1], -d[0]]) * .03; k_ = np.linspace(0, 1, 9); C.sheet(m, 'medal', [[(*(a + (b - a) * e + q), z1 + .09 + .16 * f) for f in (0, .33, .67, 1)] for e in k_], k_ * np.linalg.norm(b - a) / 2.56, [0, .33, .67, 1], .04, (1, 0, 0), edge=False)
    column(m, [(-.1, -.95), (.55, -.95), (.55, .95), (-.1, .95)], T(660), T(520), 'carved', (.80, .78, .74)); shield(m, .62, 0, T(712), .75)
    for s in (-1, 1):
        for x, q, top in ((886, .52, 520), (936, 1.0, 485)): y = s * abs(P(x, 0, q)[0]); shaft(m, q, y, T(650), T(top + 40), .15, .4, rings=[T(z) for z in (600, 570)]); pinnacle(m, q, y, T(top + 40), .15, .95, k=.5); lathe(m, [(.02, -.45), (.12, -.25), (.19, -.05), (.19, 0)], (q, y, T(650)), 'dressed', 9); lathe(m, [(.02, -.5), (.09, -.3), (.12, 0), (.12, 1.5), (.02, 1.6)], (.35, s * abs(P(886, 0, .5)[0]), T(745)), 'dressed', 8) if x == 886 else None
    for z in (657, 606): plate(m, 'scroll', .56, -.95, .95, T(z), T(z - 51), .16, cell=.07)
    canopy(m, .68, 0, T(655), 1.05, T(500) - T(655), tiers=2, spire_=False)
    c = .45; lathe(m, [(.30, 0), (.34, .1), (.27, .2), (.27, .55), (.33, .6), (.30, .7), (.30, T(440) - T(505)), (.40, T(430) - T(505)), (.44, T(420) - T(505)), (.44, T(415) - T(505))], (c, 0, T(505)), 'dressed', 16); [box(m, c + .28, c + .33, y - .03, y + .03, T(470), T(440), 'dressed') for y in (-.12, 0, .12)]; [leaf(m, c + .27 * math.cos(a), .27 * math.sin(a), T(500), a, .8) for a in np.linspace(-1.3, 1.3, 5)]
    zf, zh = T(415), T(292); F.put(m, F.carved('michael', 1), c + .04, 0, zf, zh - zf); [tube(m, [(c - .12, s * .12, zf + 1.5), (c - .16, s * .42, zf + 1.75), (c - .18, s * .46, zf + .8), (c - .15, s * .28, zf + .35)], [.08, .13, .11, .03], 'dressed', 7, True) for s in (-1, 1)]
    hw = S(41); back = -.45; [column(m, [(back, -hw), (-.05, -hw), (-.05, hw), (back, hw)], T(425), T(205), 'dressed')]                # lantern: back, two sides, pierced front, cornice
    for s in (-1, 1): box(m, back, c + .15, s * hw - .10, s * hw + .10, T(425), T(300), 'dressed', .03); shaft(m, c + .35, s * hw, T(300), T(205), .13, 0, rings=(T(290), T(225))); lathe(m, [(.02, -.55), (.09, -.35), (.13, -.2), (.09, -.12), (.17, 0)], (c + .35, s * hw, T(300)), 'dressed', 9); pinnacle(m, c + .35, s * hw, T(208), .13, 1.0, .05, k=.5); shaft(m, back + .1, s * hw, T(300), T(205), .12); pinnacle(m, back + .1, s * hw, T(208), .13, 1.0, .05, k=.5)
    a = ogive(0, 2 * hw - .2, T(300), T(290), T(258), 10); z0, z1 = T(300), T(212); slab(m, [(-hw, z0), (-hw, z1), (hw, z1), (hw, z0)], [], c + .15, c + .33, 'carved') if 0 else slab(m, ccw([(hw, z0), (hw, z1), (-hw, z1), (-hw, z0)] + [(y, z) for y, z in a[::-1]]), [], c + .15, c + .33, 'dressed'); [foil(m, (c + .34, s * hw * q, T(236)), (1, 0, 0), .20, 1.57 - s * 1.2) for s in (-1, 1) for q in (.25, .68)]
    for s in (-1, 1): box(m, back, c + .20, s * hw - .05, s * hw + .05, T(425), T(205), 'carved', .02, True)
    m.add([(back, -hw, T(300) + .9), (c + .3, -hw, T(300) + .9), (c + .3, hw, T(300) + .9), (back, hw, T(300) + .9)], [[3, 2, 1, 0]], 'dressed', tint=(.6, .58, .55)); m.add([(back - .1, -hw - .22, T(214)), (c + .52, -hw - .22, T(214)), (c + .52, hw + .22, T(214)), (back - .1, hw + .22, T(214))], [[3, 2, 1, 0]], 'dressed', tint=(.7, .68, .65))
    q = hw + .13; column(m, [(back - .1, -q), (c + .52, -q), (c + .52, q), (back - .1, q)], T(214), T(203), 'dressed'); [ball(m, (c + .54, y, T(209)), .05, 'dressed', 6, 4) for y in np.arange(-q, q + .01, .14)]; m.add([(back, -hw, T(300)), (c + .2, -hw, T(300)), (c + .2, hw, T(300)), (back, hw, T(300))], [[3, 2, 1, 0]], 'dressed', tint=(.6, .58, .55)) if 0 else None
    spire(m, .02, 0, T(204), .56, T(60) - T(204), 8, k=.9, every=.5, tip=.16); lathe(m, [(.16, 0), (.26, .12), (.26, .40), (.18, .46), (.27, .56), (.27, .66), (.10, .75)], (.02, 0, T(64)), 'dressed', 10)
    z = T(9); [tube(m, [(.02, 0, z), (.02, a * .20, z + b * .20), (.02, a * .36, z + b * .36)], [.075, .055, .10], 'dressed', 8, True) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [ball(m, (.02, a * .40 + e * b * .09, z + b * .40 + e * a * .09), .05, 'dressed', 7, 5) for a, b in ((1, 0), (-1, 0), (0, 1)) for e in (-1, 0, 1)]; ball(m, (.02, 0, z), (.11, .11, .11), 'dressed', 8, 6)
