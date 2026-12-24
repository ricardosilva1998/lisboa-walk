# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rossio station: the clock turret (photo 412 for the places, 531 for the carving). Tools: station_top_cut.py."""
from station_top import disc_collar, hanging
from station_top_cut import *          # noqa: F403
from station_top_cut import FAR, L, Mesh, math, np, pane
from station_top_first import crocket, rib, snail
C, YA, YB, D = X(963.5), X(884), X(1044), 4.2            # middle of the turret, its two sides, how far it goes back
UP = Z(187)                                              # foot of the crown
def corner(m, y, turn, o=.42, front=True):
    """Corner column: hanging post, drum, two disc collars, twisted shaft, rope ring, twisted spike (photo 531)."""
    n = 14 if front else 8; low = [(.262, Z(388)), (.262, Z(362))]
    if front: hanging(m, o, y, .30, 391); spin(m, o, y, low, n=n); disc_collar(m, o, y, .262, 350, .95, n)
    spin(m, o, y, ([(.215, Z(342)), (.205, Z(338))] if front else [(.215, Z(405))]) + [(.20, Z(211))], n=n)
    spin(m, o, y, [(.20, Z(211.5)), (.23, Z(210.6)), (.23, Z(209)), (.21, Z(208.2)), (.215, Z(206)), (.235, Z(203.4)), (.28, Z(200.8)), (.33, Z(199.2)), (.33, Z(198.6)), (.36, Z(198.4)), (.36, Z(196.9)), (.33, Z(196.5)), (.20, Z(195.6)), (.20, Z(194)), (.165, Z(192.6)), (.165, Z(191)), (.13, Z(190))], n=n)      # a cup that widens to a thin disc, foot of the finial
    if front: [ball(m, (o + .262 * math.cos(a), y + .262 * math.sin(a), Z(202.6)), (.034, .034, .04), 'dressed', 5, 3) for a in np.arange(8) * math.tau / 8]
    k = 2 if front else 1; [cord(m, [(o, y, Z(a)), (o, y, Z(b))], .136, .27, k + 1, 2, .17, turn=turn, bend=.8) for a, b in ((190.5, 152), (148.5, 118))]; spin(m, o, y, [(.13, Z(153)), (.17, Z(151.8)), (.178, Z(150.2)), (.17, Z(148.8)), (.13, Z(147.8))], n=n)
    spin(m, o, y, [(.13, Z(119.5)), (.15, Z(118)), (.19, Z(115.4)), (.205, Z(113.6)), (.205, Z(112.4)), (.17, Z(111)), (.125, Z(109.6)), (.115, Z(107.6))], n=n); front and cord(m, [(o + .19 * math.cos(a), y + .19 * math.sin(a), Z(113)) for a in np.linspace(0, math.tau, 11)], .040, .11, 2, 2, .2, bend=1.4); cord(m, [(o, y, Z(108)), (o, y, Z(62.5))], [.110, .090, .070, .050, .026], .20, 3, 2, .17, turn=turn, bend=.8); ball(m, (o, y, Z(62.3)), (.024, .024, .03), 'dressed', 6, 3)
def crown_unit(p, fine=True):
    """One bay of the lattice crown on its little pedestal: beaded bands that rise to both sides, cross half way and roll up in pairs over the next pedestals, a ball on each pair, a flower between the pedestals."""
    q = p / 2; c = Cut(-q, q, .0, 1.02, .010 if fine else .018); v = (.118, .845); T = np.linspace(.25, -4.6, 13); w = .046; m = Mesh()
    for s in (1, -1):
        curl = [(s * q, .505), (s * .10, .715), (s * .045, .79)] + [(s * (v[0] + r * math.cos(math.pi - t)), v[1] + r * math.sin(math.pi - t)) for t, r in zip(np.linspace(-.2, -4.4, 12) * -1 - math.pi * 0, np.linspace(.080, .035, 12))]
        c.add(c.line([(0, .275), (s * .05, .31), (s * q, .505), (s * p, .72)], w), c.line(curl[:3], w), c.line(curl[2:], np.linspace(w * .85, .024, 13)), c.disc(s * v[0], v[1], .030), c.disc(s * q, .165, .095), c.line([(s * q, .16), (s * q, .02)], .03))
    c.add(c.disc(0, .925, .052), c.box(-.045, .045, .74, .90), c.box(-.115, .115, .215, .27), c.box(-.085, .085, .05, .24), c.box(-q, q, -.1, .075), c.disc(0, .40, .035), c.line([(0, .40), (0, .30)], .022)); cut(m, c, -.09, .09, .008 if fine else .02, .008 if fine else 0, .014 if fine else 0, .022, back=True, seam=True)
    if fine: dots(m, .068, [(s * a, b) for s in (1, -1) for a, b in ((.09, .345), (.165, .412), (.225, .46), (.20, .588), (.135, .655))], .017, 1.2); [ball(m, (.075, s * v[0], v[1]), .034, 'dressed', 6, 3) for s in (1, -1)]; [ball(m, (.075, s * (q - .045), .175), (.03, .034, .036), 'dressed', 5, 3) for s in (1, -1)]; box(m, -.105, .105, -.125, .125, .235, .262, 'dressed', .008)
    ball(m, (0, 0, .945), (.075, .06, .06), 'dressed', 8 if fine else 5, 5 if fine else 3); return m
def post(m, o, y):
    """Little round post of the crown with a cone cap and a ball."""
    z = lambda p: Z(p); spin(m, o, y, [(.125, UP - .03), (.125, z(184)), (.10, z(182.8)), (.10, z(178)), (.13, z(177)), (.13, z(175)), (.095, z(174)), (.092, z(141.5)), (.11, z(140.8)), (.11, z(139.6)), (.10, z(139)), (.155, z(136.5)), (.165, z(135)), (.155, z(133.8)), (.10, z(131.5)), (.05, z(129)), (.04, z(127.6))], n=10); ball(m, (o, y, z(124.8)), .085, 'dressed', 8, 5)
def panel(m, o, z0):
    """Pierced panel under the clock: one lace of three knots and two half knots, their ends curled in with a bud, tied to thin twisted balusters and to a frame whose holes follow the loops (photo 531)."""
    H, W = Z(371) - z0, 1.16; c = Cut(-W, W, 0, H, .011); h = H / 2; e = .215; c.add(c.box(-W - 1, W + 1, -1, H + 1)); K3 = (-.54, 0, .54)
    for y in K3: c.sub(*[c.disc(y, h + g * e, .238) for g in (1, -1)], c.box(y - .165, y + .165, h - e, h + e))
    for s in (1, -1): c.sub(*[c.disc(s * .965, h + g * e, .160) for g in (1, -1)], c.box(*sorted((s * .86, s * 1.07)), h - e, h + e))
    for y in K3:
        t = np.linspace(0, math.tau, 41); c.add(c.line([(y + .152 * math.sin(2 * a) * (1 + .12 * abs(math.cos(a))), h + (h - .128) * math.cos(a)) for a in t], .035))
        for g in (1, -1): c.add(c.line([(y - g * .15, h + g * (e + .02)), (y - g * .115, h + g * (e - .055)), (y - g * .055, h + g * (e - .04))], .024, 4), c.disc(y - g * .045, h + g * (e - .015), .040), c.line([(y, h + g * (h - .11)), (y, h + g * h)], .045), *[c.line([(y + q * .15, h + g * e), (y + q * .27, h + g * e)], .026) for q in (1, -1)])
    for s in (1, -1):
        for g in (1, -1): t = np.linspace(-.5, 4.3, 14); c.add(c.line([(s * (.965 - .098 * math.cos(a)), h + g * (e + .098 * math.sin(a))) for a in t], np.linspace(.034, .026, 14)), c.disc(s * .965, h + g * (e - .03), .036), c.line([(s * .85, h + g * e), (s * .80, h + g * e)], .028))
        c.add(c.line([(s * .875, h - e + .05), (s * .895, h), (s * .875, h + e - .05)], .030, 4), c.line([(s * .89, h), (s * 1.09, h)], .030), c.disc(s * .985, h, .05))
    m.add(*disc_rect(C - W, C + W, z0, z0 + H, o - .085), 'dressed', tint=(.46, .42, .37)); a = Mesh(); cut(a, c, o - .10, o + .045, .009, .010, back=False); m.join(a, (0, C, z0))
    for y in (-.81, -.27, .27, .81): cord(m, [(o + .02, C + y, z0 + .20), (o + .02, C + y, z0 + H - .20)], .045, .10, 2, 2, .2, back=(-1, 0, 0), bend=.95); [box(m, o - .1, o + .075, C + y - .062, C + y + .062, *sorted((z0 + z, z0 + z + s * .045)), 'dressed', .01) for z, s in ((.155, 1), (H - .155, -1))]
def garland(m, c, o):
    """Frieze above the arch, .07 m deep: four hanging bows with a fan of leaves in each, rolled leaves where they meet, over every joint an upright bud with three leaves that reaches the edge above (photo 531)."""
    z = Z(229.6); turn = lambda a: (math.sin(a), math.cos(a))
    for y in (-1.10, -.38, .38, 1.10):
        rib(m, [(c + y + .34 * u, z + .03 + .17 * u * u) for u in np.linspace(1, -1, 8)], .034, .070, o); [leaf(m, (c + y, z + .04), turn(t), l, o + .01, .06, .75) for t, l in ((-1.0, .17), (0, .20), (1.0, .17))]
    for y, sides in ((-1.44, (1,)), (-.74, (1, -1)), (0, (1, -1)), (.74, (1, -1)), (1.44, (-1,))):
        for g in sides: snail(m, o + .02, c + y + g * .155, z + .235, .085, g, .034, 9, 4); leaf(m, (c + y + g * .20, z + .27), turn(g * .75), .16, o + .01, .055)
        if not y: continue                                                # the little gable stands there
        box(m, o - .01, o + .05, c + y - .035, c + y + .035, z, z + .24, 'dressed', .01); ball(m, (o + .03, c + y, z + .24), (.045, .070, .060), 'dressed', 8, 4); [leaf(m, (c + y + .03 * t, z + .27), turn(t), l, o + .045, .05, .8) for t, l in ((-.95, .16), (.95, .16), (0, .22))]
def disc_rect(a, b, c, d, o): return [(o, *q) for q in rect(a, b, c, d)], [[0, 1, 2, 3]]
def head(m, y0, y1, c):
    """What every side has at the top: frieze with beads, hollow cornice, foot of the crown."""
    run(m, [(.08, Z(236.5)), (.13, Z(236)), (.17, Z(234)), (.18, Z(232)), (.15, Z(231)), (.08, Z(230))], y0, y1, 'dressed', step=9); run(m, [(.08, Z(212)), (.125, Z(211.5)), (.13, Z(205)), (.17, Z(201)), (.27, Z(197.3)), (.36, Z(196)), (.36, Z(194.6)), (.41, Z(194)), (.42, Z(192)), (.40, Z(190)), (.24, Z(188)), (.24, UP), (-.12, UP)], y0, y1, 'dressed', step=9)
    k = round((y1 - y0 - .5) / .345); [ball(m, (.135, c + (i - k / 2 + .5) * .345, Z(207.5)), (.035, .05, .05), 'dressed', 7, 4) for i in range(k)]
def bay(m, c, y0, y1, w, r, depth, fine=True):
    """Arched field: wall round it, hollowed edge, thick rope with leaf scrolls, frieze of leaves."""
    zc = Z(297); hole = round_path(c, r, zc, Z(434)); q = Mesh(); slab(q, rect(y0, y1, Z(442), UP - .02), [hole], -.02, .10, 'ashlar', back=False); m.join(drop(q, lambda f: all(abs(y - y0) < 1e-6 for _, y, _ in f) or all(abs(y - y1) < 1e-6 for _, y, _ in f))); sweep(m, hole, [(-w, depth - .02), (.0, depth - .02), (.0, .115), (-.03, .115), (-.06, .08), (-.09, .06), (-w + .035, depth + .10), (-w + .02, depth + .13), (-w, depth + .12)], 'dressed', size=2.4)
    e = [(.145, *q) for q in off(round_path(c, r, zc, Z(414), 30), .04)]; cord(m, e, .084, .155, 3, 3 if fine else 2, .24, back=(-1, 0, 0), up=(1, 0, 0), bend=.7 if fine else 1.2)
    for s in (1, -1):
        y = c + s * (r + .04); octa(m, .13, y, [(.095, Z(429)), (.095, Z(416.5)), (.115, Z(416)), (.115, Z(414.5)), (.08, Z(412.5))], 'dressed')
        [stamp(m, 'scroll', c + s * a, z, .52, .10, -s * t, 14 if fine else 8, 1.35, mirror=s > 0) for a, z, t in ((.74, Z(243.5), .15), (1.31, Z(264), .75))]
        for a in (1.16, 1.42): [rib(m, q, .016, .03, .10) for q in ([(c + s * a + .11, Z(262)), (c + s * a + .11, Z(248)), (c + s * a + .06, Z(243)), (c + s * a, Z(240.5))], [(c + s * a, Z(240.5)), (c + s * a - .06, Z(243)), (c + s * a - .11, Z(248)), (c + s * a - .11, Z(262))])]
    fleur(m, c, Z(245), .30, .13, .07); garland(m, c, .10); gable(m, .08, .20, c, .11, Z(236), Z(222), Z(203)); [crocket(m, c + s * .05, Z(219), .13, s, .14) for s in (1, -1)]
def colonnette(m, y, turn, fine=True):
    """Thin twisted column with three rings beside the arch, a leafy bud on it, a block and a hanging ball under it."""
    o = .235; z = [Z(p) for p in (410.5, 353, 296, 236)]
    for a, b in zip(z, z[1:]): cord(m, [(o, y, a), (o, y, b)], .098, .165, 2, 3 if fine else 2, .16, back=(-1, 0, 0), turn=turn, bend=.7 if fine else 1.2)
    for q in z[1:3]: spin(m, o, y, [(.09, q - .045), (.125, q - .03), (.135, q), (.125, q + .03), (.09, q + .045)], n=12)
    spin(m, o, y, [(.09, Z(236.5)), (.12, Z(235)), (.12, Z(234)), (.10, Z(233.5)), (.15, Z(230.5)), (.175, Z(228.5)), (.17, Z(227)), (.10, Z(225.5)), (.07, Z(221)), (.085, Z(213)), (.05, Z(207)), (.06, Z(205)), (0, Z(202))], n=12); stamp(m, 'crown', y, Z(215), .46, o + .03, n=14 if fine else 8, amp=1.2, thick=.12)
    spin(m, o, y, [(.12, Z(413)), (.125, Z(411.5)), (.10, Z(410))], n=12); octa(m, .19, y, [(.165, Z(431)), (.165, Z(416)), (.20, Z(415.2)), (.20, Z(414.2)), (.12, Z(412))], 'dressed'); box(m, .34, .365, y - .035, y + .035, Z(428), Z(418), 'dressed', .008)
    spin(m, .20, y, [(0, Z(460.5)), (.04, Z(459.8)), (.06, Z(458)), (.045, Z(456)), (.05, Z(455)), (.12, Z(453)), (.165, Z(449.5)), (.17, Z(447)), (.14, Z(443.8)), (.10, Z(442.5)), (.15, Z(441)), (.19, Z(439.5)), (.21, Z(437.4)), (.225, Z(436)), (.225, Z(433)), (.20, Z(431)), (.12, Z(430))], n=14)
def clock(m):
    zc = Z(310); o = -.24; ring = lambda r, n=36: [(C + r * math.cos(t), zc + r * math.sin(t)) for t in np.arange(n) * math.tau / n]; pane(m, rect(C - 1.2, C + 1.2, Z(430), Z(250)), [], o, 'dressed')
    q = [(o + .06, C + .90 * math.cos(t), zc + .90 * math.sin(t)) for t in np.arange(36) * math.tau / 36]; m.add(q, [list(range(36))], 'clock', uv=[(.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in np.arange(36) * math.tau / 36])
    sweep(m, ring(.88), [(0, o - .02), (.27, o - .02), (.27, o + .05), (.205, o + .09), (.19, o + .125), (.05, o + .125), (.03, o + .155), (.0, o + .155)], 'dressed', closed=True, size=2.4); sweep(m, ring(.872), [(0, o + .05), (.022, o + .05), (.022, o + .163), (0, o + .163)], 'dressed', (.16, .15, .14), closed=True, size=2.4); cord(m, [(o + .115, *a) for a in ring(1.105) + ring(1.105)[:1]], .050, .10, 3, 2, .22, back=(-1, 0, 0), up=(1, 0, 0), bend=.9); [ball(m, (o + .125, C + .99 * math.cos(t), zc + .99 * math.sin(t)), (.025, .035, .035), 'dressed', 7, 4) for t in (np.arange(12) + .5) * math.tau / 12]
    run(m, [(o, Z(371)), (o + .16, Z(371)), (o + .16, Z(369.6)), (o + .05, Z(363)), (o + .10, Z(362)), (o + .12, Z(360)), (o + .08, Z(358)), (o, Z(357))], C - 1.17, C + 1.17, 'dressed', step=9); panel(m, o + .10, Z(410.5))
def brace(m):
    """Curved pierced slab between turret and cresting with a pointed opening of three lobes, cut points along its back, leaf knobs; drawn for the right side, y from the turret's middle (photo 531)."""
    P = lambda y, q: (y, Z(q)); c = Cut(2.24, 3.46, Z(381), Z(284), .013); back = [P(2.36, 284), P(2.37, 306), P(2.47, 321), P(2.72, 331), P(2.97, 341), P(3.17, 354), P(3.27, 368), P(3.28, 383)]
    c.add(c.line(back, [.10, .11, .13, .15, .16, .155, .14, .13], 5), c.line([P(2.33, 318), P(2.33, 383)], .10), c.disc(*P(2.52, 334), .16), c.disc(*P(3.05, 351), .12)); c.sub(c.disc(*P(2.60, 366), .155), c.disc(*P(2.98, 367), .150), c.disc(*P(2.76, 352), .125), c.line([P(2.76, 352), P(2.74, 341.5)], [.10, .004]), c.box(2.47, 3.10, Z(383), Z(370)))
    c.add(c.disc(*P(2.665, 357.5), .046), c.disc(*P(2.90, 358.5), .046)); c.add(c.line([P(2.36, 350), P(2.52, 354), P(2.665, 357.5)], [.09, .055, .035]), c.line([P(3.18, 352), P(3.04, 355), P(2.90, 358.5)], [.09, .055, .035])); cut(m, c, -.16, .06, .012, .014)
    b = relief.smooth(np.array(back[2:]), 3); q = outward(b[::-1])[::-1]; dots(m, .057, [tuple(a + n * g * .085) for a, n in zip(b[1:-1:2], q[1:-1:2]) for g in (1, -1)], .028, 1.); [ball(m, (.04, *P(a, z)), .062, 'dressed', 7, 4) for a, z in ((2.665, 357.5), (2.90, 358.5))]
    for a, z, w in ((2.62, 322, .22), (2.95, 331, .22), (3.27, 346, .20)): crocket(m, *P(a, z + 3), w, 1, -.05); crocket(m, *P(a, z + 3), w, 1, .0, True)
    stamp(m, 'scroll', *P(2.56, 296), .60, .02, .1, 14, 1.4, thick=.13); stamp(m, 'scroll', *P(2.47, 281), .34, .01, .5, 9, 1.4, thick=.10)
def side(m):
    """Short side, drawn as a front from its street end (y = 0) to the back: the same arch with a window, simpler carving."""
    w = D + .10; c = w / 2; bay(m, c, 0, w, .18, 1.30, -.22, False); pane(m, rect(c - 1.2, c + 1.2, Z(434), Z(245)), [], -.22, 'dressed', (.80, .77, .72)); f = round_path(c, .80, Z(297), Z(392), 14); pane(m, f, [], -.205, 'room', (.16, .16, .16)); sweep(m, f, [(0, -.22), (.10, -.22), (.10, -.13), (.05, -.11), (0, -.17)], 'dressed', size=2.4); box(m, -.21, -.16, c - .035, c + .035, Z(392), Z(268), 'dressed', .01); box(m, -.21, -.10, c - .98, c + .98, Z(395), Z(391.5), 'dressed', .02)
    slope(m, -.22, .20, c - 1.34, c + 1.34, Z(432), Z(415)); run(m, [(0, Z(442)), (.16, Z(441)), (.26, Z(438)), (.28, Z(434)), (.24, Z(431)), (-.1, Z(430))], 0, w, 'dressed', step=9); head(m, 0, w, c); [colonnette(m, c + s * 1.62, s, False) for s in (1, -1)]
    k = 6; p = 3.24 / k; u = crown_unit(p, False); [m.join(u, (.10, c + (i - k / 2 + .5) * p, UP)) for i in range(k)]; [post(m, .10, c + s * 1.70) for s in (1, -1)]
def turret(m, iron):
    bay(m, C, YA, YB, .20, 1.36, -.24); clock(m); slope(m, -.24, .215, C - 1.40, C + 1.40, Z(432), Z(412)); run(m, [(0, Z(442.5)), (.17, Z(441.5)), (.20, Z(440)), (.24, Z(439.5)), (.24, Z(435.4)), (.29, Z(434.8)), (.30, Z(433)), (.28, Z(431.5)), (.10, Z(431))], YA, YB, 'dressed', step=9); cord(m, [(.235, YA + .2, Z(437.4)), (.235, YB - .2, Z(437.4))], .045, .09, 3, 2, .22, back=(-1, 0, 0), bend=.9)
    head(m, YA, YB, C); [colonnette(m, C + s * 1.67, s) for s in (1, -1)]; k = 6; p = 3.14 / k; u = crown_unit(p); [m.join(u, (.12, C + (i - k / 2 + .5) * p, UP)) for i in range(k)]; [post(m, .12, C + s * 1.68) for s in (1, -1)]
    q = Mesh(); side(q); r = Mesh(); r.join(q); r.v = [(.10 - y, YB + o - .10, z - .003) for o, y, z in q.v]; m.join(r); r = Mesh(); r.join(q); r.v = [(.10 - y, YA - o + .10, z - .003) for o, y, z in q.v]; r.f = [f[::-1] for f in r.f]; r.uv = {i: u[::-1] for i, u in r.uv.items()}; m.join(r)
    m.add([(-D + .01, YA, Z(436)), (-D + .01, YB, Z(436)), (-D + .01, YB, UP), (-D + .01, YA, UP)], [[0, 3, 2, 1]], 'ashlar'); m.add([(.2, YA - .1, UP - .01), (.2, YB + .1, UP - .01), (-D, YB + .1, UP - .01), (-D, YA - .1, UP - .01)], [[0, 1, 2, 3]], 'roof')
    [corner(m, y, t) for y, t in ((X(878), -1), (X(1049), 1))]; [corner(m, y, t, -D + .02, False) for y, t in ((X(878), 1), (X(1049), -1))]; b = Mesh(); brace(b); m.join(b, (0, C, 0)); m.join(b, (0, C, 0), mirror=True)
    for p in (909, 942, 985, 1022): tube(iron, [(-.55, X(p), UP - .02), (-.55, X(p), Z(24) + .72)], .045, 'pole', 8); ball(iron, (-.55, X(p), Z(24) + .74), .055, 'pole', 6, 4); box(m, -.68, -.42, X(p) - .13, X(p) + .13, UP - .02, UP + .16, 'dressed', .02)
