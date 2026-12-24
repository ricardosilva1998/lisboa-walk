# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rossio station above the doors, first part: string course, piers, main cornice, pinnacles, cresting. Windows: station_top_first.py, clock turret: station_top_turret.py, tools: station_top_cut.py. Put together in station.py.
Read from photo 412 (straight front, 39.5 px/m) and, for the shapes of the carving, 531; z heights are given as pixel rows of 412."""
from station_top_cut import *          # noqa: F403
from station_rosette import rosette
from station_top_cut import A0, A1, E0, E1, FAR, K, L, Mesh, math, np, pane, skirt
DEEP = 14.98                                              # how far the two short sides go back
PINS = (75, 657, 788, 1138, 1265, 1838)
def around(m, prof, gap=(X(882), X(1046)), mat='dressed', tint=(1, 1, 1)):
    """Moulding along both sides and the front, mitred at the corners, left out between gap."""
    K_ = [(-DEEP, E0), (0, E0), (0, gap[0])], [(0, gap[1]), (0, E1), (-DEEP, E1)]
    for path in K_: skirt(m, path, prof, mat, tint)
def flower(m, i, y, z, size, o, lean=0., far=0):
    """Number i of a row of leaf flowers, each turned its own way, tilted by lean. far: 1 = high up, without drilled holes and without the edge that turns back to the wall, deeper cut and darker at the foot, because it has to read from the street in the cornice's shadow; 2 = beside the building, eight plain petals and the button."""
    q = Mesh()
    if far > 1:
        p = [(.02, .36, .5) if k % 2 else (.13, .53, 1.) for k in range(16)]; q.add([(h * size, size * r * math.cos(k * math.tau / 16), size * r * math.sin(k * math.tau / 16)) for k, (h, r, _) in enumerate(p)] + [(.05 * size, 0, 0)], [[k, (k + 1) % 16, 16] for k in range(16)], 'dressed', tint=[(t, t, t) for *_, t in p] + [(.6,) * 3]); ball(q, (.09 * size, 0, 0), size * .12, 'dressed', 5, 3)
    else: rosette(q, (0, 0, 0), size, i * 7 % 4, i * 5 % 3)
    if far == 1: drop(q, lambda c: len(c) == 5 or min(a for a, *_ in c) < -.02 * size); q.v = [(a * 1.6, b, c) for a, b, c in q.v]; q.t = [tuple(p * (.68 if a < .03 * size else 1) for p in t) for t, (a, _, _) in zip(q.t, q.v)]
    q.v = [(o + a + lean * c, y + b, z + c) for a, b, c in q.v]; m.join(q)
# ---------------------------------------------------------------- string course over the ground floor
def strings(m):
    """Cavetto with a thick cord on its edge, a frieze of square flowers, a thin cord under it. The part of the thin cord next to the two big doors belongs to station_doors.py."""
    prof = [(0, Z(944)), (.09, Z(943.2)), (.12, Z(941.5)), (.09, Z(940)), (.10, Z(938)), (.15, Z(935)), (.25, Z(931.8)), (.29, Z(931.2)), (.29, Z(926.4)), (.24, Z(925.6)), (0, Z(922.5))]
    q = Mesh(); run(q, prof, 0, DEEP - .02, 'dressed', step=6.); rope(q, [(.30, 0, Z(928.6)), (.30, DEEP - .02, Z(928.6))], .065, 6); [flower(q, i, y, Z(953), .46, .0, far=2 if y > 5 else 0) for i, y in enumerate(np.arange(2.2, DEEP, 1.35))]; turned(m, q, True); turned(m, q, False)
    for a, b in ((X(100), X(640)), (X(676), X(1246)), (X(1284), X(1824))):
        run(m, prof, a, b, 'dressed', step=6.); cord(m, [(.30, a, Z(928.6)), (.30, b, Z(928.6))], .062, .165, back=(-1, 0, 0), k=2, bend=.88); rope(m, [(.115, a, Z(941.5)), (.115, b, Z(941.5))], .028, 5); middle = a > X(640) and b < X(1300)
        for u, v in (((a, X(722)), (X(1208), b)) if middle else ((a, b),)): rope(m, [(.03, u, Z(965)), (.03, v, Z(965))], .045, 6)
        k = round((b - a) / 1.30)
        for i, y in enumerate(a + (b - a) * (i + .5) / k for i in range(k)):
            if not (middle and any(abs(y - X(p)) < 1.35 for p in DOORS)): flower(m, i, y, Z(953), .48, .0)
# ---------------------------------------------------------------- piers
def upper_pier(m, y, o=.21):
    """From the first floor up: eight-sided shaft with visible courses, sharp collar, short block, slim round shaft with a ring, cone and ball."""
    a = .425; octa(m, o, y, [(a + .015, Z(908)), (a, Z(902)), (a, Z(706.5))])
    octa(m, o, y, [(a, Z(707)), (a + .03, Z(706)), (a + .03, Z(705)), (a + .07, Z(703)), (a + .14, Z(701)), (a + .155, Z(700)), (a + .155, Z(698.3)), (a + .06, Z(695)), (.36, Z(691.5))], 'dressed'); octa(m, o, y, [(.325, Z(692)), (.325, Z(671))]); octa(m, o, y, [(.325, Z(671.5)), (.345, Z(670.5)), (.345, Z(669)), (.25, Z(664.5))], 'dressed')
    spin(m, o, y, [(.30, Z(668)), (.27, Z(664.5)), (.235, Z(662.5)), (.25, Z(661.5)), (.25, Z(660)), (.20, Z(658)), (.195, Z(656)), (.193, Z(624)), (.222, Z(623)), (.232, Z(622)), (.222, Z(621)), (.193, Z(620)), (.193, Z(594)), (.225, Z(593)), (.225, Z(591.5)), (.30, Z(588)), (.305, Z(587.4)), (.305, Z(586.2)), (.265, Z(585.4)), (.07, Z(565.5))], n=14); ball(m, (o, y, Z(560.3)), .138, 'dressed', 12, 8)
def fins(m, pts):
    """Small upright points beside the foot of the shaft: outer edge high, inner edge low."""
    for o0, o1, y, s in pts: prism(m, [(y - .065, Z(927)), (y + .065, Z(927)), (y + .065, Z(893 if s > 0 else 899)), (y + s * .01, Z(897)), (y - .065, Z(899 if s > 0 else 893))], o0, o1, 'dressed', .012)
def middle_pier(m):
    """The two piers beside the doors: a flat face towards the side wing with the moulding and steps, a long slanting face towards the doors that runs up without a break. Drawn with the doors to the right (y grows)."""
    R = lambda z, d, a, b, w: (Z(z), [(-.02, a), (d, a), (d, b), (-.02, w)])
    stack(m, [(-.9, [(-.02, -.78), (1.34, -.78), (1.34, -.26), (-.02, .74)]), R(1168, 1.34, -.78, -.26, .74)]); stack(m, [R(1169, 1.34, -.78, -.26, .74), R(1166, 1.40, -.84, -.24, .76), R(1163, 1.40, -.84, -.24, .76), R(1159, 1.25, -.71, -.22, .73)], 'dressed')
    stack(m, [R(1160, 1.24, -.70, -.22, .73), R(941, .90, -.42, .16, .66)])
    stack(m, [R(942, .90, -.42, .16, .66), R(939.5, .95, -.46, .16, .66), R(938, .95, -.46, .16, .66), R(935, 1.05, -.58, .17, .66), R(933, 1.13, -.66, .18, .66), R(927, 1.13, -.66, .18, .66), R(925.5, 1.08, -.62, .18, .66), R(925, .97, -.56, .18, .65), R(920.5, .90, -.52, .18, .64), R(920.4, .87, -.50, .18, .64), R(915.5, .79, -.47, .18, .62), R(915.4, .76, -.45, .18, .62), R(911, .68, -.43, .18, .60), R(910.9, .65, -.42, .18, .60), R(905, .58, -.40, .18, .56)], 'dressed'); fins(m, [(-.02, .30, -.50, -1), (-.02, .26, .55, 1)]); upper_pier(m, 0)
def end_pier(m):
    """The piers at the corners: broad face, slanting edges, block with a moulded top at the foot. y = 0 is the axis; the left side reaches round the corner."""
    R = lambda z, d, f, c: (Z(z) if z else -.9, [(-.45, -f - c), (d - c, -f - c), (d, -f), (d, f), (d - c, f + c), (-.02, f + c)])
    stack(m, [R(0, 1.24, .54, .29), R(1179, 1.24, .54, .29)]); stack(m, [R(1180, 1.24, .54, .29), R(1178, 1.31, .57, .32), R(1175.5, 1.31, .57, .32), R(1173.5, 1.22, .535, .29), R(1171, 1.22, .535, .29), R(1168.5, 1.26, .55, .30), R(1166.5, 1.26, .55, .30), R(1164, 1.12, .50, .27)], 'dressed')
    stack(m, [R(1165, 1.11, .50, .27), R(941, .84, .44, .24)])
    stack(m, [R(942, .84, .44, .24), R(940.5, .90, .47, .25), R(938.5, .90, .47, .25), R(937.5, .87, .455, .245), R(935, .96, .50, .27), R(932.5, 1.07, .56, .30), R(927.5, 1.09, .57, .31), R(926, 1.04, .55, .30), R(925.6, .93, .50, .28), R(921, .86, .47, .26), R(920.9, .83, .455, .255), R(916, .76, .43, .24), R(915.9, .73, .415, .235), R(911, .66, .39, .21), R(905, .58, .33, .18)], 'dressed'); fins(m, [(-.02, .34, .53, 1), (.30, .62, .40, 1), (.30, .62, -.40, -1)]); upper_pier(m, 0)
def buttresses(m):
    a, b = Mesh(), Mesh(); middle_pier(a); m.join(a, (0, X(657), 0)); m.join(a, (0, X(1265), 0), mirror=True); end_pier(b); q = Mesh(); q.join(b, (0, A0 - E0, 0)); corners(m, q)
# ---------------------------------------------------------------- pinnacles
def hanging(m, o, y, a=.272, top=391):
    """Eight-sided post before the cornice: three round bowls and a ball under it, a small gabled buttress on its face, an eight-sided collar on top."""
    spin(m, o, y, [(0, Z(498.3)), (.045, Z(497.5)), (.062, Z(495.5)), (.045, Z(493.3)), (.05, Z(492)), (.13, Z(490.5)), (.17, Z(488)), (.175, Z(486.5)), (.14, Z(484.6)), (.16, Z(484)), (.235, Z(481.5)), (.255, Z(479)), (.235, Z(476.8)), (.20, Z(476)), (.24, Z(475)), (.32, Z(472.8)), (.335, Z(471)), (.325, Z(469.5)), (.25, Z(467.5))], n=10)
    octa(m, o, y, [(a, Z(469)), (a, Z(428)), (a - .025, Z(425)), (a - .025, Z(top))]); octa(m, o, y, [(a - .03, Z(top + .5)), (a + .03, Z(top - .8)), (a + .035, Z(top - 2.2)), (a - .005, Z(top - 4.5))], 'dressed')
    f = o + a - .01; box(m, f - .02, f + .055, y - .095, y + .095, Z(465.5), Z(446), 'dressed', .012); box(m, f - .02, f + .07, y - .105, y + .105, Z(467.5), Z(464), 'dressed', .012); slope(m, f - .02, f + .085, y - .11, y + .11, Z(446.5), Z(441)); box(m, f - .02, f + .035, y - .045, y + .045, Z(442), Z(423), 'dressed', .01); slope(m, f - .05, f + .045, y - .075, y + .075, Z(424.5), Z(420)); box(m, f - .06, f + .012, y - .09, y + .09, Z(420.5), Z(393.5), 'dressed', .01)
def disc_collar(m, o, y, r, z, k=1., n=14):
    """The shaft widens like a cup to a thin crisp edge, a low dome closes it; z = pixel row of the edge, k scales it."""
    h = lambda q: Z(z + q * k); e = r / .245
    spin(m, o, y, [(r, h(12)), (r + .028 * k, h(11.2)), (r + .028 * k, h(9.8)), (r + .004, h(9.2)), (.262 * e, h(7)), (.305 * e, h(4.6)), (.37 * e, h(2.2)), (.41 * e, h(1.2)), (.428 * e, h(1.)), (.428 * e, h(-.2)), (.39 * e, h(-1.4)), (.32 * e, h(-3.4)), (.275 * e, h(-6)), (.262 * e, h(-7.4)), (.20 * e, h(-7.6))], n=n)
def pinnacle(m, y, o=.42, turn=1):
    hanging(m, o, y); spin(m, o, y, [(.243, Z(388)), (.24, Z(359))], n=12); disc_collar(m, o, y, .243, 349); cord(m, [(o, y, Z(342)), (o, y, Z(286))], [.268, .217, .166, .115, .064, .034], .20, 4, 2, .16, bend=.8, turn=turn); ball(m, (o, y, Z(285.8)), (.032, .032, .03), 'dressed', 8, 5)
def pinnacles(m):
    a, b = Mesh(), Mesh(); pinnacle(a, X(75) - E0); pinnacle(b, .80); m.join(a, (0, E0, 0)); m.join(a, (0, E1, 0), mirror=True); turned(m, b, True); turned(m, b, False); [pinnacle(m, X(p), turn=t) for p, t in ((657, -1), (788, 1), (1138, -1), (1265, 1))]
# ---------------------------------------------------------------- cresting
UNIT = .886
def blocky(m, y, prof, tint=(1, 1, 1)):
    """Square post on the middle line of the cresting: [(z, half breadth, half depth)...] upwards."""
    n = len(prof); m.add([(a * d, y + b * w, z) for z, w, d in prof for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))], [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in (0, 1, 3)] + [[n * 4 - 4 + j for j in range(4)]], 'dressed', tint=tint)
def ribbon(m, pts, w, o0, o1, tint=(1, 1, 1)):
    """Flat stone bar along a drawn line, open at the back."""
    p = np.asarray(pts, float); q = outward(p) * np.broadcast_to(w, len(p))[:, None]; r = [p + q, p - q]; n = len(p); V = [(o, *c) for o, g in ((o0, 0), (o1, 0), (o1, 1), (o0, 1)) for c in r[g]]; m.add(V, [[k * n + i, (k + 1) % 4 * n + i, (k + 1) % 4 * n + i + 1, k * n + i + 1][::-1] for k in range(3) for i in range(n - 1)], 'dressed', tint=tint)
def volute(m, y, z, s, fine=True):
    """Flat scroll: the band of the arm winds inwards one and a half turns round a small boss, open at the back, a cut groove between the turns (photo 531). s = the side on which the band comes in."""
    n = 12 if fine else 7; N = n * 3 // 2; R = lambda i: max(.225 - .160 * (i / N) ** 1.2, .03); P = lambda r, i, o: (o, y + s * r * math.cos(i * math.tau / n - .40), z + r * math.sin(i * math.tau / n - .40)); g = range(N + 1)
    rows = [[P(R(i), i, .090) for i in g], [P(R(i + n) + .026, i, .090) for i in g], [P(R(i + n) + .011, i, .058) for i in g], [P(R(i), i, -.10) for i in g]]; quad = lambda a, b, i, k=0: [a * (N + 1) + i, a * (N + 1) + i + 1, b * (N + 1) + i + 1 + k, b * (N + 1) + i + k][::s]
    m.add([q for r in rows for q in r], [quad(3, 0, i) for i in range(n)] + [quad(0, 1, i) for i in range(N)] + [quad(1, 2, i) for i in range(N)] + [quad(2, 0, i, n) for i in range(N - n)], 'dressed', tint=[(1, 1, 1)] * 2 * (N + 1) + [(.42, .38, .33)] * (N + 1) + [(.8, .77, .72)] * (N + 1))
    k = 7 if fine else 5; a = np.arange(k) * math.tau / k; m.add([(o, y + r * math.cos(b), z + r * math.sin(b)) for o, r in ((.050, .064), (.088, .046)) for b in a] + [(.108, y, z)], [[j, (j + 1) % k, k + (j + 1) % k, k + j] for j in range(k)] + [[k + j, k + (j + 1) % k, 2 * k] for j in range(k)], 'dressed', True)
    if fine: dots(m, .088, [P((R(i) + R(i + n) + .026) / 2, i, 0)[1:] for i in (2, 4, 6, 8, 10)], .019, 1.1)
def crest_unit(fine=True):
    """From one post to the next, y = 0 half way: two beaded arms that rise from the posts, meet over the middle and roll back into scroll discs that stand free; under them a full round heart in a cup that is open at the top."""
    m = Mesh(); w = UNIT / 2
    for s in (1, -1):
        ribbon(m, [(s * (w - .01), .475), (s * (w - .20), .575), (s * .085, .672), (s * .054, .764)][::s], [.05, .05, .048, .040][::s], -.085, .096); volute(m, s * (w - .218), .835, -s, fine)
        if fine: dots(m, .092, [(s * a, b) for a, b in ((.36, .52), (.27, .562), (.18, .612), (.095, .665))], .020, 1.1)
    a = np.linspace(math.radians(52), math.radians(-232), 12 if fine else 7); z = .30; R = [[(o, r * math.cos(t), z + r * math.sin(t)) for t in a] for r, o in ((.215, -.10), (.215, .075), (.172, .075), (.172, -.10))]; n = len(a); m.add([q for r in R for q in r], [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j][::-1] for i in range(3) for j in range(n - 1)] + [[0, n, 2 * n, 3 * n], [n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1]], 'dressed', tint=[(1, 1, 1)] * 3 * n + [(.7, .66, .6)] * n)
    blocky(m, 0, [(.0, .13, .10), (.075, .13, .10), (.10, .07, .085), (.16, .06, .08), (.185, .115, .10), (.215, .10, .09)] if fine else [(.0, .12, .10), (.20, .08, .09)])
    k = 12 if fine else 8; t = np.arange(k) * math.tau / k; H = np.c_[.0098 * 16 * np.sin(t) ** 3, .0098 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))]; L_ = [(1., -.05), (1., .06), (.80, .13), (.42, .165)] if fine else [(1., -.05), (1., .05), (.6, .12)]; e = len(L_)
    m.add([(o, y * q, .375 + (v - .01) * q) for q, o in L_ for y, v in H], [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j][::-1] for i in range(e - 1) for j in range(k)] + [[(e - 1) * k + j for j in range(k)][::-1]], 'dressed', True)
    return m
def crest_post(fine=True):
    m = Mesh(); blocky(m, 0, [(0, .165, .115), (.055, .165, .115), (.10, .118, .098), (.385, .118, .098), (.425, .158, .122), (.465, .158, .122), (.51, .11, .10)] if fine else [(0, .13, .10), (.41, .12, .10), (.43, .155, .12), (.50, .13, .11)]); ball(m, (.055, 0, .835), (.06, .055, .055), 'dressed', 6 if fine else 5, 3); box(m, -.05, .05, -.05, .05, .805, .865, 'dressed'); return m
def parapet(m):
    e = .33; A, B = (crest_unit(), crest_post()), (crest_unit(False), crest_post(False))
    def row(t, a, b, unit, first=0):
        k = max(1, round((b - a) / UNIT)); d = (b - a) / k; run(t, [(.12, 0), (.12, .05), (.105, .06), (-.10, .06), (-.10, 0)], a, b, 'dressed', step=99)
        for u, n in ((unit[0], k), (unit[1], k + 1)):
            for i in range(first if u is unit[1] else 0, n): q = Mesh(); q.join(u); f = d / UNIT if n == k else 1.; q.v = [(p, a + (i + (.5 if n == k else 0)) * d + y * f, z) for p, y, z in q.v]; t.join(q)
    r = Mesh(); row(r, E0, X(75) + e, A); row(r, E1 - X(75) + E0 - e, E1, A, 1)
    for a, b in zip(PINS, PINS[1:]):
        if a != 788: row(r, X(a) + e, X(b) - e, A, a == 75)
    row(r, X(788) + e, X(878) - e, A); row(r, X(1049) + e, X(1138) - e, A); m.join(r, (0, 0, Z(412.3))); q, r = Mesh(), Mesh(); row(r, 0, UNIT, A, 1); row(r, UNIT, DEEP - .4, B, 1); q.join(r, (0, 0, Z(412.3))); turned(m, q, True); turned(m, q, False)
# ---------------------------------------------------------------- main cornice
def flute():
    """Round-topped hollow between two strips; the back of the hollow is the moulding behind."""
    m = Mesh(); p, H = .195, Z(460) - Z(473); r = .048; a = [(p / 2 + r * math.cos(t), H - .085 + r * math.sin(t)) for t in np.linspace(0, math.pi, 5)]; line = [(0, 0), (p / 2 - r, 0)] + a[::-1] + [(p / 2 + r, 0), (p, 0), (p, H), (0, H)]
    pane(m, line, [], .10, 'dressed'); q = [(p / 2 - r, 0)] + a[::-1] + [(p / 2 + r, 0)]; n = len(q); m.add([(.10, *b) for b in q] + [(.035, *b) for b in q], [[i, i + 1, n + i + 1, n + i][::-1] for i in range(n - 1)], 'dressed', tint=[(1, 1, 1)] * n + [HOLLOW] * n); return m
def scallop(fine=True):
    """Half-round shell with a bead, the row under the cornice's edge."""
    m = Mesh(); n = 6 if fine else 4; r = .137; t = np.linspace(math.pi + .25, math.tau - .25, n); P = lambda k, o, up: [(o, k * r * math.cos(a), k * r * math.sin(a)) for a in t] + [(o, k * r, up), (o, -k * r, up)]; e = n + 2; V = P(1, .36, .05) + P(1, .475, .05) + P(.62, .440, .05)
    m.add(V, [[i * e + j, i * e + (j + 1) % e, (i + 1) * e + (j + 1) % e, (i + 1) * e + j] for i in range(2) for j in range(e)] + [[2 * e + j for j in range(e)]], 'dressed', tint=[(1, 1, 1)] * 2 * e + [(.72, .68, .62)] * e); ball(m, (.455, 0, -.005), (.05, .046, .046), 'dressed', 5 if fine else 4, 3); return m
def lamps(m):
    """Small floodlights on the first-floor ledge beside the piers (photos 412 and 539)."""
    for p, g in ((113, 1), (625, -1), (690, 1), (1232, -1), (1298, 1), (1811, -1)):
        y = X(p); tube(m, [(.17, y, Z(920)), (.25, y - g * .02, Z(916)), (.36, y - g * .05, Z(910))], [.075, .08, .085], 'pole', 6, caps=True); box(m, .12, .20, y - .02, y + .02, Z(926), Z(917), 'pole', 0)
def cornice(m):
    low = [(0, Z(481)), (.035, Z(480)), (.035, Z(459.8)), (.10, Z(459.6))]; roll = [(.10, Z(460)), (.17, Z(458.8)), (.20, Z(457.2)), (.19, Z(455.6)), (.16, Z(455)), (.17, Z(452)), (.22, Z(447.5)), (.32, Z(444)), (.40, Z(442.8)), (.40, Z(431.5)), (.485, Z(431.3)), (.505, Z(430)), (.485, Z(428.6)), (.12, Z(426.5)), (.10, Z(426)), (.10, Z(415.5)), (.16, Z(414.6)), (.18, Z(413.4)), (.16, Z(412.2)), (-.30, Z(412))]
    around(m, low, (X(788), X(1138))); around(m, roll)
    for a, b in ((X(790), X(882)), (X(1046), X(1136))): run(m, [(0, Z(462)), (.10, Z(460)), (0, Z(460))], a, b, 'dressed', step=9)
    f, s0, s1 = flute(), scallop(), scallop(False); f1 = Mesh(); f1.add([(.104, y, z) for y, z in rect(.05, .145, .01, .27)], [[0, 1, 2, 3]], 'dressed', tint=(.62, .58, .52))
    def rows(t, a, b, fine, flutes=True, c0=0, c1=0):
        """Flutes, shells and flowers from a to b; c0, c1 = 1 where the row runs on round the corner, each as far as it stands out."""
        G = lambda u: (a - c0 * u, b + c1 * u); u, v = G(.09); k = round((v - u) / .195)
        if not fine: t.add([(.10, y, z) for y, z in rect(u, v, Z(473), Z(460))], [[0, 1, 2, 3]], 'dressed')
        for i in range(k if flutes else 0): q = Mesh(); q.join(f if fine else f1, (0, u + i * (v - u) / k, Z(473))); t.join(q)
        if flutes: box(t, .03, .105, *G(.10), Z(475), Z(472.8), 'dressed')
        u, v = G(.37); k = round((v - u) / (.283 if fine else .36)); [t.join(s0 if fine else s1, (0, u + (i + .5) * (v - u) / k, Z(436.8))) for i in range(k)]; u, v = G(.10); k = round((v - u) / (.60 if fine else .90))
        for i in range(k): flower(t, i, u + (i + .5) * (v - u) / k, Z(449.3), .235, .215, .52, 1 if fine else 2)
    q = Mesh(); rows(q, 0, 1.8, True, c0=1); rows(q, 1.8, DEEP - .02, False); rope(q, [(.055, -.05, Z(477.5)), (.055, DEEP - .02, Z(477.5))], .062, 6); ball(q, (.425, -.425, Z(437)), (.075, .075, .10), 'dressed', 8, 5); turned(m, q, True); turned(m, q, False)
    for a, b, fl, c0, c1 in ((E0, X(657), True, 1, 0), (X(657), X(788), True, 0, 0), (X(788), X(878), False, 0, 0), (X(1049), X(1138), False, 0, 0), (X(1138), X(1265), True, 0, 0), (X(1265), E1, True, 0, 1)): rows(m, a, b, True, fl, c0, c1)
    [cord(m, [(.055, a, Z(477.5)), (.055, b, Z(477.5))], .062, .14, back=(-1, 0, .2), k=2, bend=1.2) for a, b in ((E0 - .05, X(788)), (X(1138), E1 + .05))]
    for c in (832.5, 1093.5): globe(m, X(c))
def globe(m, y):
    """Between the inner pinnacles the cornice swings up in a bow over a globe with crossed bands (photo 531)."""
    zc = Z(478); n = 18; R = lambda r, k=1.06: [(y + r * math.cos(t), zc + r * k * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; sweep(m, R(.87), [(-.10, .10), (0, .02), (.02, .40), (-.02, .46), (-.09, .46), (-.10, .42)][::1], 'dressed', size=2.4); sweep(m, R(.60, 1.02), [(-.09, 0), (.06, 0), (.08, .14), (.05, .20), (-.05, .20), (-.09, .13)], 'dressed', size=2.4)
    p, q = R(.77, 1.05), R(.62, 1.02); m.add([(.40, *a) for a in p] + [(.17, *a) for a in q], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'dressed', tint=[(1, 1, 1)] * (n + 1) + [HOLLOW] * (n + 1))           # hollow underside with flowers and balls in turn
    for i, t in enumerate(np.linspace(.22, math.pi - .22, 9)):
        c = (.30, y + .705 * math.cos(t), zc + .74 * math.sin(t))
        if i % 2: ball(m, c, .05, 'dressed', 7, 4); continue
        d = np.array([-.60, math.cos(t) * .8, math.sin(t) * .8]); u = np.array([0, -math.sin(t), math.cos(t)]); w = np.cross(u, d); N = np.array([.8, 0, 0]) - np.array([0, math.cos(t), math.sin(t)]) * .6; a = Mesh(); flower(a, i, 0, 0, .23, 0, far=1); a.v = [tuple(np.array(c) + N * (h - .012) + u * g + w * e) for h, g, e in a.v]; m.join(a)
    for s in (1, -1): box(m, 0, .30, *sorted((y + s * .52, y + s * .92)), Z(484), Z(479), 'dressed', .02); box(m, 0, .36, *sorted((y + s * .56, y + s * .92)), Z(479.2), Z(475), 'dressed', .025); box(m, 0, .22, *sorted((y + s * .60, y + s * .90)), Z(487), Z(483.8), 'dressed', .03)
    r, g = .315, (.20, y, Z(484)); ball(m, g, r, 'dressed', 14, 8)
    def belt(n, u, w, rr, tint=(1, 1, 1)):
        n = np.array(n, float); n /= np.linalg.norm(n); a = np.cross(n, u); a /= np.linalg.norm(a); b = np.cross(n, a); T = np.linspace(0, math.tau, 25); V = [tuple(np.array(g) + (a * math.cos(t) + b * math.sin(t)) * k * math.cos(e) + n * k * math.sin(e)) for t in T for k, e in ((r * .98, -w), (rr, -w), (rr, w), (r * .98, w))]; m.add(V, [[i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1, (i + 1) * 4 + j][::-1] for i in range(24) for j in range(3)], 'dressed', tint=tint)
    for h in (-.62, 0., .62): c_, k = r * math.sin(h), r * math.cos(h) * 1.045; T = np.arange(20) * math.tau / 20; m.add([(g[0] + a * math.cos(t), y + a * math.sin(t), g[2] + c_ + d) for a, d in ((k * .95, -.035), (k, -.035), (k, .035), (k * .95, .035)) for t in T], [[i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j] for i in range(3) for j in range(20)], 'dressed')
    belt((.15, .62, .77), (1, 0, 0), .20, r * 1.09); [belt((0, math.cos(a), 0.) if a == 0 else (math.sin(a), math.cos(a), 0), (0, 0, 1.), .07, r * 1.035) for a in (0, 1.05, -1.05)]
    ball(m, (.20, y, Z(497.5)), (.07, .07, .05), 'dressed', 8, 4); ball(m, (.20, y, Z(499.5)), .035, 'dressed', 6, 4); [m.add([(.20 + .03 * math.cos(a), y + .03 * math.sin(a), Z(499)), (.20 + .20 * math.cos(a - .3), y + .20 * math.sin(a - .3), Z(494.5)), (.20 + .20 * math.cos(a + .3), y + .20 * math.sin(a + .3), Z(494.5))], [[0, 2, 1]], 'dressed') for a in np.arange(8) * math.tau / 8]; ball(m, (.20, y, Z(470.5)), (.09, .09, .06), 'dressed', 8, 4)
    prism(m, [(y - .52, Z(481)), (y + .52, Z(481))] + R(.52, 1.02), .0, .012, 'dressed', tint=(.90, .87, .82))
