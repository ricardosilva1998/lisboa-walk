# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rossio station: windows of the first and second floor with everything carved round them, and the portrait medallions (photos 412 and 531). Tools: station_top_cut.py."""
from station_top_cut import *          # noqa: F403
from station_top_cut import FAR, K, L, Mesh, math, np, pane
R1 = 1.14                                                # radius of the first-floor glass; the wall is cut .34 wider for the stepped arch
WIDE = [(a / 39.5, Z(b)) for a, b in ((215, 822), (215, 812), (213, 795), (204, 776), (186, 754), (164, 740), (124, 726.5), (84, 717), (42, 710), (0, 708))]; WIDE = WIDE + [(-a, b) for a, b in WIDE[-2::-1]]      # line of the wide arch over the three middle windows
def crocket(m, y, z, s, g, o=.10, side=False):
    """Little curled leaf that stands off to one side (g = 1, -1) or, with side, out of the wall."""
    q = [(0, -.35), (.68, .0), (.58, .55)]; P = [(o + (a * s if side else 0), y + (0 if side else g * a * s), z + b * s) for a, b in q]; tube(m, P, [.14 * s, .24 * s, .16 * s], 'dressed', 4, up=(0, 1, 0) if side else (1, 0, 0)); a, b = (.42, .42); ball(m, (o + (a * s if side else .02), y + (0 if side else g * a * s), z + b * s), (.24 * s, .24 * s, .22 * s), 'dressed', 5, 3)
def spire(m, y, z0, z1, w, d, tiers=3, o=.0):
    """Slim stepped shaft against the wall: on every step a tuft of three thick curled leaves, a bud on top (photo 412)."""
    h = z1 - z0; prof = []; f = lambda t: 1 - .62 * t; T = [.03 + .72 * k / max(tiers - 1, 1) for k in range(tiers)]
    for a, b in zip(T, T[1:] + [.93]): prof += [(z0 + h * a, w * f(a) * 1.18, d * f(a) * 1.10), (z0 + h * (a + .035), w * f(a) * 1.18, d * f(a) * 1.10), (z0 + h * (a + .055), w * f(a) * .82, d * f(a) * .85), (z0 + h * b, w * f(b) * .78, d * f(b) * .82)]
    levels(m, y, prof, w * .2, o=o); ball(m, (o + d * .28, y, z0 + h * .945), (w * .30, w * .34, h * .040), 'dressed', 6, 4); spin(m, o + d * .28, y, [(w * .20, z0 + h * .965), (w * .15, z0 + h * .98), (0, z1)], n=6)
    for t in T: z, e = z0 + h * (t + .03), w * (.74 - .26 * t); [crocket(m, y + g * w * f(t) * .42, z, e, g, o + d * f(t) * .55) for g in (1, -1)]; crocket(m, y, z, e * .9, 1, o + d * f(t) - .01, True)
def gablet(m, y, z0, z1, w, d):
    """Curved pointed gable on the face and both flanks of a little post, with leaves on its shoulders."""
    gable(m, -.02, d, y, w, z0 + (z1 - z0) * .12, z0 + (z1 - z0) * .30, z1, .02); box(m, d - .01, d + .012, y - w * .16, y + w * .16, z0 + (z1 - z0) * .05, z0 + (z1 - z0) * .32, 'dressed', 0, tint=HOLLOW); [crocket(m, y + g * w * .42, z0 + (z1 - z0) * .42, w * .34, g, d * .6) for g in (1, -1)]; [box(m, -.02, d * .9, *sorted((y + g * w * .34, y + g * w * .54)), z0, z0 + (z1 - z0) * .2, 'dressed', .015) for g in (1, -1)]
def column(m, y, z0, z1, r=.145, o=.13):
    """Carved column: lozenges above the ring, a leafy spiral below it."""
    zm = Z(877); spin(m, o, y, [(r * 1.65, z0), (r * 1.65, z0 + .07), (r * 1.35, z0 + .10), (r * 1.4, z0 + .15), (r * 1.15, z0 + .19), (r, z0 + .22)], n=10); box(m, -.02, o + r * 1.6, y - r * 1.75, y + r * 1.75, z0 - .06, z0 + .02, 'dressed', .015)
    cord(m, [(o, y, z0 + .2), (o, y, zm)], r * .97, .15, 3, 2, .14, bend=.95, back=(-1, 0, 0)); spin(m, o, y, [(r, zm - .045), (r * 1.25, zm - .03), (r * 1.32, zm), (r * 1.25, zm + .03), (r, zm + .045)], n=10); net(m, o, y, zm + .035, z1, r * 1.02)
    spin(m, o, y, [(r * .95, z1 - .02), (r * 1.22, z1), (r * 1.22, z1 + .025), (r, z1 + .04), (r * 1.05, z1 + .10), (r * 1.4, z1 + .22), (r * 1.55, z1 + .27)], n=10)
    for a in np.linspace(-1.35, 1.35, 5): c, k = math.cos(a), math.sin(a); u = o + r * 1.15 * c, y + r * 1.15 * k; tube(m, [(*u, z1 + .04), (u[0] + .05 * c, u[1] + .05 * k, z1 + .15), (u[0] + .10 * c, u[1] + .10 * k, z1 + .235), (u[0] + .115 * c, u[1] + .115 * k, z1 + .19)], [.03, .045, .04, .02], 'dressed', 4)
def steps_arch(m, c, zs, z0, half=9.):
    """Stepped arch: inner roll, wide splay with a step, roll, a sunk band with a row of single leaves, hollow outer hood. half: where the next arch begins, both end in one line there."""
    m, out = Mesh(), m; legs = round_path(c, R1, zs, z0, 16)
    leg, seg = legs[1][1] - legs[0][1], math.hypot(legs[2][0] - legs[1][0], legs[2][1] - legs[1][1]); J = [k * seg for k in (1.5, 3.5, 5.5, 7.5, 8.5, 10.5, 12.5, 14.5)]      # one joint runs through all mouldings, straight to the middle of the arch
    moulding(m, legs, [(.31, -.05), (.275, -.06), (.125, -.21), (.125, -.25), (.07, -.27), (.065, -.275), (.03, -.275), (0, -.31), (0, -.46)], [leg * .5] + [leg + a for a in J] + [leg * 1.5 + 16 * seg])
    moulding(m, legs[1:-1], [(.82, -.01), (.82, .13), (.795, .165), (.75, .165), (.71, .125), (.67, .09), (.64, .095), (.60, .07), (.60, .010)], J); moulding(m, legs[1:-1], [(.60, .010), (.42, .010)], 0, tint=(.42, .38, .32)); moulding(m, legs[1:-1], [(.42, .010), (.42, .05), (.395, .08), (.345, .08), (.31, .05), (.31, -.05)], J)
    wreath(m, legs[1:-1], .425, .595, .010, .05); out.join(clamp(m, c - half, c + half) if half < 9 else m)
def impost(m, c, s, zs, end):
    """What the arch stands on at one side: ledge over the column, small ledge on the jamb."""
    a, b = sorted((c + s * 1.30, c + s * (end))); box(m, -.02, .33, a, b, Z(824.5), Z(821.5), 'dressed', .02); box(m, -.02, .29, a + .03, b - .03, Z(827), Z(824.2), 'dressed', .025); a, b = sorted((c + s * (R1 - .015), c + s * 1.42)); box(m, -.44, .06, a, b, zs - .04, zs + .05, 'dressed', .02); box(m, -.44, .03, a, b, zs - .10, zs - .035, 'dressed', .02)
def rail_unit(p):
    """One bay of the pierced balustrade: a round boss held by curled arms, a bud between two bays (photo 412)."""
    c = Cut(-p / 2, p / 2, 0, .40, .012); c.add(c.disc(0, .215, .062), c.line([(0, .22), (0, .0)], .020), c.box(-p, p, -.1, .035), c.box(-p, p, .37, .5))
    for s in (1, -1): c.add(c.line([(s * .03, .25), (s * .075, .335), (s * .125, .40)], .021, 4), c.disc(s * .118, .285, .032), c.line([(s * .118, .285), (s * .15, .34), (s * p / 2, .40)], .016, 3), c.line([(s * .03, .18), (s * .085, .14), (s * .125, .16)], .018, 4), c.disc(s * .115, .125, .034), c.line([(s * .115, .125), (s * .10, .03)], .016), c.disc(s * p / 2, .15, .026, .10), c.line([(s * p / 2, .2), (s * p / 2, .0)], .012))
    m = Mesh(); cut(m, c, -.045, .045, .032, 0, back=False, seam=True); ball(m, (.04, 0, .215), (.035, .042, .042), 'dressed', 6, 3); return m
def backing(m, c, w, z0, z1, o=-.90):
    """Dark box behind a window, open to the front: the panes alone let a line of low sun from behind the house through beside the bars. Its faces look at the pane, so their backs meet the sun and cast."""
    f = -.52; v = [(d, y, z) for d in (f, o) for y, z in ((c - w, z0), (c + w, z0), (c + w, z1), (c - w, z1))]; m.add(v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'room', tint=(.035, .033, .03))
def balustrade(m, c, u):
    w, k = 1.17, 7; p = 2 * w / k; o = .19; z = Z(921); m.add([(.112, c - w, Z(926.5)), (.112, c + w, Z(926.5)), (.112, c + w, z + .40), (.112, c - w, z + .40)], [[0, 1, 2, 3]], 'room', tint=(.035, .027, .019))      # dark behind the balusters, as in 412 and 554
    for i in range(k): m.join(u, (o, c - w + (i + .5) * p, z))
    run(m, [(o - .07, z + .37), (o + .07, z + .37), (o + .10, z + .41), (o + .10, z + .45), (o + .075, z + .475), (o - .09, z + .475), (o - .09, z + .37)], c - w, c + w, 'dressed', step=9); box(m, o - .08, o + .075, c - w, c + w, Z(926.5), z + .02, 'dressed', .02, True)
    for s in (1, -1): y = c + s * 1.27; gable(m, .02, .33, y, .215, Z(926), z + .47, z + .80, .02); box(m, .0, .35, y - .14, y + .14, z + .455, z + .505, 'dressed', .02); spin(m, .17, y, [(.022, z + .76), (.03, z + .80), (.045, z + .83), (.03, z + .86), (.02, z + .87), (.028, z + .90), (0, z + .96)], n=6)
def pillar_top(m, y, end):
    """Leafy pinnacle between two windows on a carved bracket at capital level, a plain pilaster below it."""
    levels(m, y, [(Z(840), .05, .05), (Z(836), .16, .13), (Z(829), .27, .21), (Z(825), .32, .25)], .05); stamp(m, 'cup', y, Z(831.5), .36, .14, math.pi, 8, 1.6, lean=-.25); levels(m, y, [(Z(825), .42, .28), (Z(822.5), .46, .31), (Z(820.5), .46, .31), (Z(818), .27, .20)], .04); levels(m, y, [(Z(819), .27, .20), (Z(770), .25, .19)], .05); box(m, .18, .205, y - .05, y + .05, Z(814), Z(776), 'dressed', 0, tint=HOLLOW)
    gablet(m, y, Z(775), Z(756), .40, .23); spire(m, y, Z(766), Z(706.5), .27, .20, 3)
    if not end: levels(m, y, [(Z(926), .46, .13), (Z(921), .46, .13), (Z(919), .40, .10), (Z(917), .33, .07), (Z(838), .33, .07)], .015)
def tip(m, c, zs):
    """The point on the arch, the leaf crown on it and the spire above; two rolled leaves on each side."""
    t = Z(750.5); a = [(c + 1.915 * math.sin(b), zs + 1.915 * math.cos(b)) for b in np.linspace(.30, -.30, 9)][::-1]; plate(m, a + [(c + .30, t + .035), (c + .15, t + .14), (c + .06, t + .32), (c - .06, t + .32), (c - .15, t + .14), (c - .30, t + .035)], -.02, .19, 'dressed', .012); prism(m, [(c - .15, t + .01), (c + .15, t + .01), (c, t + .16)], .18, .1935, 'dressed', tint=HOLLOW)
    spin(m, .12, c, [(.07, t + .28), (.15, t + .34), (.16, t + .37), (.12, t + .40), (.09, t + .44), (.12, t + .62), (.13, t + .85), (.08, t + .98), (.055, t + 1.02), (.05, t + 1.36), (.075, t + 1.39), (.05, t + 1.42)], n=8); [snail(m, .17, c + g * a, t + b, r, k * g, w, 11, 4) for g in (1, -1) for a, b, r, k, w in ((.150, .84, .150, 1, .046), (.105, .555, .100, 1, .036))]; tube(m, [(.26, c, t + .46), (.33, c, t + .72), (.24, c, t + 1.0)], [.03, .05, .03], 'dressed', 4, up=(0, 1, 0))
    [crocket(m, c + g * .03, t + 1.44, .16, g, .12) for g in (1, -1)]; crocket(m, c, t + 1.44, .15, 1, .16, True); spin(m, .12, c, [(.045, t + 1.42), (.045, t + 1.52), (.075, t + 1.57), (.05, t + 1.62), (0, t + 1.74)], n=8)
    for s in (1, -1): e = RNG.uniform(-.05, .05, 2); stamp(m, 'scroll', c + s * .66, t + .11, .55, .05, s * (.05 + e[0]), 14, 1.3, mirror=s > 0); stamp(m, 'scroll', c + s * 1.43, t - .45, .54, .05, -s * (.62 + e[1]), 14, 1.3, mirror=s > 0)
def medal(m, y, z, r, name, size, dy=0., mirror=False, n=28):
    """Round frame with a head in it. The big one has a wreath of leaves, the small ones a corded edge."""
    C_ = lambda q, k=36: [(y + q * math.cos(t), z + q * math.sin(t)) for t in np.linspace(0, math.tau, k + 1)[:-1]]; ringed = lambda q, sec, t=(1, 1, 1): sweep(m, C_(q), sec, 'dressed', t, closed=True, size=2.4); big = r > .55
    m.add(*disc_(y, z, r * .97, .012), 'dressed', tint=HOLLOW)
    if big: ringed(r, [(-.055, 0), (.02, 0), (.02, .09), (-.01, .13), (-.045, .11), (-.055, .07)]); ringed(r * .83, [(-.07, 0), (.075, 0), (.075, .02), (-.07, .02)], (.6, .56, .5)); wreath(m, C_(r * .83) + C_(r * .83)[:1], -.06, .065, .020, .055, .085); ringed(r * .70, [(-.03, 0), (.02, 0), (.015, .05), (-.015, .055)])
    else: ringed(r, [(-.16, 0), (.0, 0), (.0, .05), (-.05, .09), (-.075, .06), (-.10, .06), (-.13, .035), (-.16, .03)]); cord(m, [(.055, *q) for q in C_(r - .005) + C_(r - .005)[:1]], .028, .06, 2, 2, up=(1, 0, 0), back=(-1, 0, 0), bend=1.1)
    stamp(m, name, y, z + dy, size, .012, n=n, amp=1.5 if big else .62, mirror=mirror)
def snail(m, o, y, z, r, g, w=.075, n=17, k=5):
    """Thick rolled leaf end: a rope that winds inwards and rises to a ball. g = 1 winds to the right."""
    t = np.linspace(-.7, 7.4, n); q = np.linspace(1., .16, n) * r; tube(m, [(o + r * .5 * (i / (n - 1)) ** 1.5, y + g * a * math.sin(b), z - a * math.cos(b)) for i, (a, b) in enumerate(zip(q, t))], np.linspace(w, w * .55, n), 'dressed', k, up=(1, 0, 0)); ball(m, (o + r * .5 + .01, y, z), (w * .8, w * .85, w * .85), 'dressed', 6, 3)
def shell(m, y):
    """Carved crown before the two outer balustrades: two big rolled leaves, a fan between them, a smaller pair, a stepped cap (photo 412)."""
    z = lambda q: Z(q); plate(m, [(y - .30, z(925)), (y + .30, z(925)), (y + .34, z(908)), (y + .20, z(894)), (y - .20, z(894)), (y - .34, z(908))], .20, .30, 'dressed', .02, (.80, .76, .70))
    for g in (1, -1):
        snail(m, .33, y + g * .27, z(912.5), .20, -g, .062); snail(m, .32, y + g * .16, z(898.5), .105, -g, .040); ball(m, (.30, y + g * .40, z(922)), (.08, .12, .07), 'dressed', 7, 4)
        for a in (.25, .75, 1.25, 1.8, 2.4): crocket(m, y + g * (.27 + .24 * math.sin(a)), z(912.5) + .24 * math.cos(a), .10, g, .31)
        tube(m, [(.31, y, z(924)), (.35, y + g * .07, z(916)), (.33, y + g * .10, z(907))], [.03, .045, .02], 'dressed', 4, up=(1, 0, 0))
    tube(m, [(.32, y, z(924)), (.38, y, z(915)), (.34, y, z(904))], [.035, .055, .025], 'dressed', 5, up=(0, 1, 0)); ball(m, (.33, y, z(899.5)), (.06, .07, .09), 'dressed', 7, 4)
    levels(m, y, [(z(894.6), .30, .16), (z(892.6), .36, .19), (z(891.4), .36, .19), (z(890.6), .24, .14), (z(889), .26, .15), (z(888), .26, .15), (z(886.8), .15, .11), (z(882.6), .10, .08)], .04, o=.20); ball(m, (.25, y, z(881.6)), (.05, .055, .05), 'dressed', 7, 4)
def disc_(y, z, r, o, n=30): return [(o, y + r * math.cos(t), z + r * math.sin(t)) for t in np.arange(n) * math.tau / n], [list(range(n))]
def rib(m, pts, w=.018, h=.03, o=0.): sweep(m, pts, [(-w, o - .005), (w, o - .005), (w * .4, o + h), (-w * .4, o + h)], 'dressed', size=2.4)
def slim(m, y):
    """Side pilaster of the middle group: two tall slots with crossed tracery, a canopy with leaf tufts, a panelled shaft and a leafy spire."""
    levels(m, y, [(Z(927), .47, .30), (Z(919), .47, .30), (Z(917), .42, .27), (Z(911), .48, .30), (Z(908.5), .48, .30), (Z(907), .40, .22)], .03); box(m, -.02, .10, y - .19, y + .19, Z(908), Z(752), 'dressed', 0, tint=(.80, .77, .71)); prism(m, [(y - .06, Z(917.5)), (y + .06, Z(917.5)), (y, Z(913))], .27, .32, 'dressed')
    for a, w in ((-.17, .032), (0, .024), (.17, .032)): levels(m, y + a, [(Z(908), w * 2, .20), (Z(811), w * 2, .20)], .012); a and levels(m, y + a, [(Z(806), w * 2, .18), (Z(766), w * 2, .18)], .012)
    for z0, z1 in ((829, 813.5), (805, 793)): [tube(m, [(.17, y - g * .15, Z(z0)), (.17, y, Z((z0 + z1) / 2)), (.17, y + g * .15, Z(z1))], .023, 'dressed', 4) for g in (1, -1)]; box(m, .08, .19, y - .17, y + .17, Z(z1 + .6), Z(z1 - .6), 'dressed', .01)
    levels(m, y, [(Z(812), .42, .22), (Z(810.5), .47, .27), (Z(808.5), .47, .27), (Z(807), .40, .20)], .03); a = [(y + .19 * math.cos(t), Z(766) + .19 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]; b = [(y + .19, Z(769))] + a + [(y - .19, Z(769))]; sweep(m, b, [(-.04, .02), (.09, .02), (.09, .22), (.05, .27), (-.01, .25), (-.04, .18)], 'dressed', size=2.4)
    for g in (1, -1): spin(m, .16, y + g * .23, [(0, Z(777)), (.05, Z(774)), (.07, Z(770)), (.05, Z(767))], n=7); spire(m, y + g * .245, Z(756), Z(735), .12, .16, 2, .04)
    levels(m, y, [(Z(759), .40, .22), (Z(753), .30, .19), (Z(750), .27, .17), (Z(662), .27, .17)], .05); [box(m, .16, .185, y + a - .02, y + a + .02, Z(747), Z(666), 'dressed', .006) for a in (-.075, .075)]; gablet(m, y, Z(664), Z(644), .44, .23); spire(m, y, Z(652), Z(603), .25, .20, 4)
def lattice_unit(p):
    """One bay of the pierced strip over the middle windows: crossing ribs, a three-lobed hole under them, a cross-shaped flower on each point."""
    c = Cut(-p / 2, p / 2, 0, .66, .010); q = p / 2; c.add(c.box(-p, p, -.1, .035), c.line([(0, .60), (0, .30)], .030), c.line([(-.075, .505), (.075, .505)], .026), c.disc(0, .62, .032), c.line([(-.10, .40), (0, .47), (.10, .40)], .030))
    for s in (1, -1): c.add(c.line([(0, .43), (s * q * .55, .335), (s * q, .215), (s * p, .0)], .042, 3), c.line([(0, .0), (s * q * .5, .11), (s * q, .215), (s * q * 1.5, .33)], .034, 3), c.disc(s * q, .225, .058))
    c.add(c.line([(0, 0), (0, .16)], .035), c.disc(0, .16, .045)); m = Mesh(); cut(m, c, .04, .15, .011, .010, back=False, seam=True); dots(m, .15, [(0, .505), (-q + .002, .225)], .035, .9); dots(m, .15, [(0, .16), (0, .335)], .026, .9); return m
def strap(iron, pts, w, o):
    """Thin flat iron along a line, only its front."""
    p = np.asarray(pts, float); q = outward(p) * w; n = len(p); iron.add([(o, *c) for c in np.r_[p + q, p - q]], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'wine')
def curls(iron, c, z0, zs):
    """Wrought curls in the fanlight and the side panes (photo 531)."""
    if FAR: return
    o = -.375; P = lambda r, a: (c + r * math.cos(a), zs + r * math.sin(a)); spiral = lambda y, z, r, a, g: [(y + r * (1 - .10 * i) * math.cos(a + g * i * .9), z + r * (1 - .10 * i) * math.sin(a + g * i * .9)) for i in range(7)]
    for a in np.linspace(0, math.pi, 7)[1:-1]:
        for g in (1, -1): b = P(.43, a + g * .20); strap(iron, [P(.24, a)] + spiral(*b, .058, a - g * 1.3, g), .0065, o)
    for a in np.linspace(0, math.pi, 11)[:-1] + math.pi / 20: y, z = P(.86, a); iron.add([(o, y + .055 * math.cos(b), z + .055 * math.sin(b)) for b in a + np.arange(4) * math.pi / 2], [[0, 1, 2, 3]], 'wine')
    for d in (-.88, .88):
        for z in (zs - .30, z0 + .45): iron.add([(o, c + d + r * math.cos(b), z + r * math.sin(b)) for r in (.085, .068) for b in np.arange(9) * math.tau / 8], [[i, i + 1, 10 + i, 9 + i] for i in range(8)], 'wine')
    for d in (-.31, .31):
        for g in (1, -1): strap(iron, [(c + d + g * .26, zs - .10), (c + d + g * .12, zs - .16)] + spiral(c + d + g * .10, zs - .22, .05, 1.4, -g), .0065, o)
def curtains(m, c, z0, zs):
    """Pale curtains seen through the glass: folds just before the dark pane, drawn aside in the middle."""
    if FAR: return
    for u0, u1, bend in ((-1.10, -.70, .0), (-.55, -.16, .10), (.20, .55, -.08), (.70, 1.10, .0)):
        n = 12; y = np.linspace(u0, u1, n + 1); top = [zs + math.sqrt(max(R1 ** 2 - a * a, 0)) - .03 for a in y]; side = lambda t: y + bend * np.sin(t * math.pi) * np.linspace(1 if bend > 0 else 0, 0 if bend > 0 else 1, n + 1) * (1 if bend > 0 else 1); K_ = [(z0 + .10, side(0)), (z0 + 1.0, side(.5)), (zs - .25, side(1)), (None, side(1))]
        m.add([(-.417 + .003 * (i % 2), c + r[i], z if z else max(top[i], zs - .2)) for z, r in K_ for i in range(n + 1)], [[k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i] for k in range(3) for i in range(n)], 'room', tint=[tuple(q * (1. if i % 4 == 1 else .62 if i % 4 == 3 else .80) for q in (.30, .33, .34)) for _ in K_ for i in range(n + 1)])
def ajar(m, iron, glass, c, z0, z1, o, swing):
    """Top-floor window whose casements stand open to the inside: a dark room behind, a ceiling with a little light, both leaves turned by swing = (left, right) degrees."""
    a, b, d = c - .64, c + .64, -2.2; m.add([(d, a, z0), (d, b, z0), (d, b, z1), (d, a, z1)], [[0, 1, 2, 3]], 'room', tint=(.075, .075, .072)); m.add([(o, a, z1), (o, b, z1), (d, b, z1), (d, a, z1)], [[3, 2, 1, 0]], 'room', tint=(.17, .165, .155))
    for y, f in ((a, 1), (b, -1)): m.add([(o, y, z0), (d, y, z0), (d, y, z1), (o, y, z1)], [[0, 1, 2, 3][::f]], 'room', tint=(.11, .108, .10))
    m.add([(o, a, z0), (o, b, z0), (d, b, z0), (d, a, z0)], [[0, 1, 2, 3]], 'room', tint=(.10, .095, .09)); zt = Z(589); w = .555
    for g, t in ((1, swing[0]), (-1, swing[1])):
        q, e = Mesh(), Mesh(); [box(q, -.035, .0, u, v, r, s_, 'wine') for u, v, r, s_ in ((0, .06, z0 + .02, zt), (w - .06, w, z0 + .02, zt), (.06, w - .06, z0 + .02, z0 + .12), (.06, w - .06, zt - .06, zt), (.06, w - .06, z0 + .44, z0 + .465), (w / 2 - .012, w / 2 + .012, z0 + .12, zt - .06))]
        for f, off_ in ((1, -.012), (-1, -.024)): e.add([(off_, .05, z0 + .1), (off_, w - .05, z0 + .1), (off_, w - .05, zt - .05), (off_, .05, zt - .05)], [[0, 1, 2, 3][::f]], 'glass')
        k, s_ = math.cos(math.radians(t)), math.sin(math.radians(t))
        for r, out in ((q, iron), (e, glass)): x = Mesh(); x.join(r); x.v = [(o + .05 + p * k - u * s_, c - g * .60 + g * (u * k + p * s_), z) for p, u, z in r.v]; x.f = [f[::g] for f in x.f]; out.join(x)
def first_floor(m, iron, glass):
    [backing(m, X(p), 1.7, Z(898) - .3, Z(827) + 1.7) for p in FIRST + MID]
    zs, z0, foot = Z(827), Z(898), Z(925.5); u = rail_unit(2 * 1.17 / 7)
    for p in FIRST + MID: c = X(p); sash(iron, glass, c, z0, zs, R1, -.42); curls(iron, c, z0, zs); p in MID and curtains(m, c, z0, zs); steps_arch(m, c, zs, z0, (X(1027.5) - X(900)) / 2 if p == 964 else 9.); balustrade(m, c, u); box(m, -.46, .10, c - 1.5, c + 1.5, z0 - .06, z0 + .015, 'dressed', .02)
    for g in (FIRST[:3], FIRST[3:]):
        for p in g: c = X(p); tip(m, c, zs); [(column(m, c + s * 1.50, foot, Z(836.5)), impost(m, c, s, zs, 1.80)) for s in (1, -1)]
        for i, p in enumerate((g[0] * 1.5 - g[1] * .5, (g[0] + g[1]) / 2, (g[1] + g[2]) / 2, g[2] * 1.5 - g[1] * .5)): pillar_top(m, X(p), i in (0, 3))
    c = X(964); a, b = X(900), X(1027.5)
    for y in (a, b): column(m, y, foot, Z(836.5), .165, .14); box(m, -.02, .36, y - .28, y + .28, Z(824.5), Z(821.5), 'dressed', .02); box(m, -.02, .31, y - .25, y + .25, Z(827), Z(824.2), 'dressed', .025)
    for p, s in ((836, -1), (1091, 1)): y = X(p); column(m, y + s * 1.62, foot, Z(836.5), .14); impost(m, y, s, zs, 2.40); levels(m, y + s * 2.07, [(foot, .48, .14), (Z(921), .48, .14), (Z(919), .42, .10), (Z(824), .40, .09)], .015); stamp(m, 'cup', y + s * 2.10, Z(831), .34, .10, math.pi, 8, 1.6, lean=-.2)
    for p in (836, 1091): [box(m, -.44, .04, *sorted((X(p) + s * (R1 - .015), X(p) + s * 1.42)), zs - .09, zs + .05, 'dressed', .02) for s in (1, -1)]; shell(m, X(p))
    big = [(c + q[0], q[1]) for q in relief.smooth(WIDE, 3)]; sweep(m, big, [(-.27, -.02), (.0, -.02), (.0, .14), (-.05, .15), (-.23, .055), (-.27, .055)], 'dressed', size=2.4); sweep(m, big, [(.05, -.02), (.10, -.02), (.10, .10), (.05, .10)], 'dressed', size=2.4); cord(m, [(.125, *q) for q in off(big, .01)], .058, .105, 2, 2, up=(1, 0, 0), back=(-1, 0, 0), bend=.8)
    hi = np.array(big[::-1]); line = lambda y: float(np.interp(y, hi[:, 0], hi[:, 1])); lo = lambda y: max([Z(827) + math.sqrt(max((R1 + .84) ** 2 - (y - X(p)) ** 2, 0)) for p in MID])
    for i in range(-26, 27):                                             # blind ribs over the arch
        y = c + i * .205; zt = Z(712.5); h = .10; fits = lambda y: abs(y - c) < 5.25 and zt - line(y) - .14 > .16; leg = lambda y: [(y, line(y) + .14)] if fits(y - .1025) or fits(y + .1025) else []
        if fits(y): rib(m, leg(y + .1025) + [(y + .1025, zt - h), (y + .06, zt - h * .35), (y, zt)]); rib(m, [(y, zt), (y - .06, zt - h * .35), (y - .1025, zt - h)] + ([] if fits(y - .205) else leg(y - .1025)))
    for i in range(-10, 11):                                             # pointed arcades with flowers between the arches and the wide arch
        y = c + i * .46; zb, zt = lo(y) + .05, line(y) - .33; h = zt - zb
        if h < .20 or min(abs(y - X(899)), abs(y - X(1030))) < .62: continue
        k = min(h * .55, .34); rib(m, [(y + .19, zb - .12), (y + .19, zb + k * .35), (y + .12, zb + k * .62), (y, zb + k)], .022, .035); rib(m, [(y, zb + k), (y - .12, zb + k * .62), (y - .19, zb + k * .35), (y - .19, zb - .12)], .022, .035); h > .34 and fleur(m, y, zb + k - .02, min(h - k, .26)); rib(m, [(y + .11, zb), (y + .06, zb + k * .42), (y, zb + k * .5), (y - .06, zb + k * .42), (y - .11, zb)], .015, .028)
    for p, f in ((899, False), (1030, True)): medal(m, X(p), Z(749), .49, 'profile', .78, .0, f, 40)
    medal(m, X(964), Z(487), .62, 'king', .94, .03, n=46); [slim(m, X(p)) for p in (736, 1190.5)]
    ya, yb = X(742), X(1184); run(m, [(0, Z(708)), (.03, Z(707.5)), (.05, Z(705)), (.08, Z(702)), (.15, Z(698.5)), (.19, Z(697.5)), (.19, Z(693.5)), (.0, Z(692.5))], ya, yb, 'dressed', step=9); cord(m, [(.185, ya, Z(695.7)), (.185, yb, Z(695.7))], .055, .11, back=(-1, 0, 0), k=2, bend=.8); [ball(m, (.075, y, Z(703.4)), .034, 'dressed', 6, 4) for y in np.arange(ya + .25, yb, .415)]
    k = 27; p = (yb - ya) / k; q = lattice_unit(p); [m.join(q, (0, ya + (i + .5) * p, Z(693))) for i in range(k)]
HOOD = [(1.035, 573), (1.06, 566), (1.04, 559), (.95, 553), (.78, 548.5), (.58, 545.5), (.38, 542.5), (.21, 539), (.09, 536), (0, 532.8)]
def second_floor(m, iron, glass):
    """Rectangular windows under a corded ogee hood that ends in two thick knots; below it four broad bows, each a third of the opening wide, with round drops between them; rods down the sides (photos 412 and 531)."""
    z0, z1, o = Z(664), Z(571), -.34
    for p in TOP:
        c = X(p); open_ = {834: (62, 62), 964: (38, 38), 1092: (6, 68)}.get(p); run(m, [(-.02, Z(673)), (.10, Z(672)), (.20, Z(668.5)), (.22, Z(667)), (.22, Z(664.5)), (.0, Z(663.5))], c - .98, c + .98, 'dressed', step=9); box(m, -.36, .0, c - .66, c + .66, z0 - .03, z0 + .012, 'dressed')
        if open_: windowed(glass, rect(c - .64, c + .64, Z(589), z1), o); ajar(m, iron, glass, c, z0, Z(588), o, open_)
        else: windowed(glass, rect(c - .64, c + .64, z0, z1), o)
        backing(m, c, .95, Z(588) + .01 if open_ else z0 - .3, z1 + .6)
        h = relief.smooth([(c + a, Z(b)) for a, b in HOOD], 3).tolist(); h = h + [(2 * c - a, b) for a, b in h[-2::-1]]; cord(m, [(.12, *q) for q in h], .068, .10, 2, 2, .24, up=(1, 0, 0), back=(-1, 0, 0), bend=1.2); moulding(m, off(h, -.07).tolist(), [(.02, .06), (-.02, .085), (-.05, .05), (-.05, -.01)])
        for s in (1, -1):
            y = c + s * 1.045; q = [(.13, y, Z(571)), (.17, y + s * .055, Z(573.5)), (.20, y + s * .02, Z(577)), (.19, y - s * .065, Z(577.5)), (.13, y - s * .075, Z(574.5)), (.10, y + s * .01, Z(574.8)), (.13, y + s * .065, Z(578)), (.17, y + s * .01, Z(581)), (.12, y - s * .03, Z(583.5))]; cord(m, relief3(q, 3), [.062, .066, .064, .058, .042], .075, 2, 2, .22, bend=1.1, up=(1, 0, 0)); spin(m, .12, y - s * .03, [(0, Z(586.6)), (.035, Z(585.8)), (.05, Z(584)), (.035, Z(582.6))], n=8)      # knot: the rope loops once round itself
            for r, e, w in ((0, .055, .044), (.105, .030, .036)):                                # two rods, the outer one flatter
                B = lambda q: [(e, c + s * a, z) for a, z in q]; big = [(.215 + (.212 + r * .9) * math.cos(t), Z(566.2) + (.31 + r) * math.sin(t)) for t in np.linspace(-.02 if not r else .42, math.pi + .02 if not r else 2.42, 9)]; end = relief.smooth([(.435 + r * .55, Z(566.2) + r * .45), (.50 + r * .1, Z(560.8) + r * .8), (.635, Z(558.2) + r), (.76 + r * .7, Z(561) + r * .7), (.815 + r, Z(566.5)), (.77 + r, Z(571.2)), (.655 + r * 1.5, Z(573.8))], 2).tolist(); tube(m, B(big), w, 'dressed', 5 if not r else 4, up=(1, 0, 0)); tube(m, B(end), w, 'dressed', 5 if not r else 4, up=(1, 0, 0))
                tube(m, B(relief.smooth([(.655 + r * 1.5, Z(573.8)), (.76 + r * .8, Z(575.6)), (.80 + r * .9, Z(579.5)), (.80 + r * .9, Z(586))], 2).tolist() + [(.80 + r * .9, Z(651))]), w, 'dressed', 5 if not r else 4, up=(1, 0, 0))
            spin(m, .045, c + s * .83, [(0, Z(655.5)), (.03, Z(655)), (.05, Z(653.5)), (.085, Z(652.3)), (.085, Z(651)), (.055, Z(650))], n=8); ball(m, (.10, c + s * .645, Z(573.9)), .056, 'dressed', 8, 5); ball(m, (.075, c + s * .43, Z(567.4)), (.055, .055, .062), 'dressed', 8, 5); box(m, -.36, .012, *sorted((c + s * .64, c + s * .72)), z0, Z(570), 'dressed', .012)
        ball(m, (.075, c, Z(567.2)), (.055, .055, .062), 'dressed', 8, 5); prism(m, [(c - .09, Z(551.5)), (c + .09, Z(551.5)), (c, Z(546))], -.01, .012, 'dressed', tint=HOLLOW)
        for a, b, d, e in ((-.64, -.56, z0, z1), (.56, .64, z0, z1), (-.56, .56, z1 - .08, z1), (-.56, .56, Z(589), Z(586))) + (() if open_ else ((-.05, .05, z0 + .10, Z(589)), (-.56, .56, z0, z0 + .10))): box(iron, o, o + .08, c + a, c + b, d, e, 'wine')
        box(iron, o, o + .075, c - .05, c + .05, Z(586), z1 - .08, 'wine')
        for d in (-.32, .32): bar(iron, [(c + d, Z(589) if open_ else z0), (c + d, z1)], .012, 'wine', o + .03, 4); [bar(iron, [(c + d - .28, z), (c + d + .28, z)], .012, 'wine', o + .03, 4) for z in ((Z(579),) if open_ else (z0 + .45, Z(604), Z(579)))]
def relief3(q, n): a = np.array(q); return np.c_[relief.smooth(a[:, :2], n), relief.smooth(a[:, 1:], n)[:, 1]]
