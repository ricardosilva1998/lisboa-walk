# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rossio station, the front of 1890: two horseshoe doors, neo-Manueline carving, clock turret.
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/station.py                -> station/part.blend, station.glb
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/station.py -- --far       -> station_far.glb (one light mesh)
Sizes are written as pixels of photo 412, a straight view of the whole front: X(px) metres along the front from its left wall edge, Z(py) our height."""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))      # Blender does not look in the script's own folder
from station_base import *          # noqa: F403
from kit import ccw, skirt
from station_base import FAR, HERE, K, L, Mesh, bpy, math, np, paint, place, work
from station_doors import EXTRA, ground_floor, great_doors, king, niche, steps
from station_top import strings, buttresses, pinnacles, parapet, cornice, lamps
from station_top_cut import E0, E1, age, drop, plate as slice_, split
from station_top_first import first_floor, second_floor
from station_top_turret import turret
# ---------------------------------------------------------------- walls
LEDGES = [(Z(481), E0, E1, .42), (Z(946), E0, E1, .36), (Z(442), X(884), X(1044), .40)]      # height, from, to, how dark the wall is right below
def grime(m):
    """Dirt on the wall under the ledges: darkest at the edge, running down in tongues of different length (photo 412)."""
    r = np.random.default_rng(412); ys = np.arange(E0 + 1.6, E1, 1.6); split(m, 2, sorted({round(h - d, 3) for h, *_ in LEDGES for d in (0, .2, .8)})); split(m, 1, ys); long = np.interp(np.arange(400), np.arange(0, 400, 2), r.uniform(.5, 1.9, 200))
    for i, (o, y, z) in enumerate(m.v):
        k = 1.
        for h, a, b, dark in LEDGES:
            if a - .1 < y < b + .1 and z < h + .01: k -= dark * max(0., 1 - (h - z) / long[int((y - E0) / 1.6 + 1.5) + 40]) ** 1.3
        m.t[i] = (k, k * (1 - .16 * (1 - k)), k * (1 - .42 * (1 - k)))
def wall(m, iron, glass):
    holes = [tudor(X(p), 2.63, SILL, Z(1104), Z(1056), L(8, 4), .02) for p in GROUND] + [horseshoe(X(p)) for p in DOORS]
    holes += [round_path(X(p), 1.48, Z(827), Z(898)) for p in FIRST + MID] + [rect(X(p) - .70, X(p) + .70, Z(664), Z(571))[1:] + rect(X(p) - .70, X(p) + .70, Z(664), Z(571))[:1] for p in TOP]
    slab(m, rect(E0, E1, -.9, Z(432)), holes, -.5, 0, 'ashlar', edge='dressed', back=False); drop(m, lambda q: any(all(abs(y - e) < 1e-6 for _, y, _ in q) for e in (E0, E1))); FAR or grime(m)      # the short sides draw the corner themselves
# ---------------------------------------------------------------- windows
def shell(m, iron, glass):
    """Sides and roof; the hall behind the doors is station_doors_hall.py."""
    d = 15.; zt = Z(424)
    for f in (1, -1):
        t = Mesh(); holes = [rect(a - .62, a + .62, b, b + 2.4) for a in (3.6, 7.5, 11.4) for b in (Z(898), Z(664))] + [rect(a - .7, a + .7, SILL + .4, SILL + 3.2) for a in (3.6, 7.5, 11.4)]; slab(t, rect(.0, d, -.9, zt), holes, -.4, 0, 'ashlar', edge='dressed', back=False)
        for h in holes: (a, b), (c_, _), (_, e), _ = h; pane(t, h, [], -.32, 'glass'); [box(t, -.32, -.24, u, v, p, q, 'wine') for u, v, p, q in ((a, a + .09, b, e), (c_ - .09, c_, b, e), ((a + c_) / 2 - .05, (a + c_) / 2 + .05, b, e), (a, c_, e - .09, e), (a, c_, b, b + .1), (a, c_, e - .7, e - .62))]; sweep(t, [(c_, b), (c_, e), (a, e), (a, b)], [(0, -.02), (.18, -.02), (.18, .06), (0, .06)], 'dressed', size=2.4); box(t, -.02, .16, a - .25, c_ + .25, b - .14, b, 'dressed')
        drop(t, lambda q: all(b < 1e-6 for _, b, _ in q) or all(b > d - 1e-6 for _, b, _ in q))      # the front and the back wall end there
        # its own front: o points sideways; the left side is seen from the south with the street at its right
        P = [((b - d if f > 0 else -b), (E0 - a if f > 0 else E1 + a), e) for a, b, e in t.v]; m2 = Mesh(); m2.join(t); m2.v = P; m.join(m2)
    m.add([(-.2, E0, zt - .3), (-.2, E1, zt - .3), (-d, E1, zt - .3), (-d, E0, zt - .3)], [[0, 1, 2, 3]], 'roof'); m.add([(-d, E0, -.9), (-d, E1, -.9), (-d, E1, Z(412)), (-d, E0, Z(412))], [[0, 3, 2, 1]], 'ashlar')
def flight(m): q = Mesh(); steps(q); m.join(q, (-.005, 0, 0))      # a hair behind the feet of the side arches, which stand in the same plane
LETTER = {k: [((a * .15, b * .2), (c * .15, d * .2)) for a, b, c, d in v] for k, v in dict(E=((-1, 1, -1, -1), (-1, 0, 1, 0)), S=((-1, 1, 1, 1), (-1, .7, 1, -1)), T=((-1, 1, 1, 1), (0, 1, 0, -1)), A=((-1, -1, 0, 1), (1, -1, 0, 1)), C=((1, 1, -1, 0), (-1, 0, 1, -1)), O=((-1, 1, -1, -1), (1, 1, 1, -1)), N=((-1, 1, -1, -1), (-1, 1, 1, -1)), R=((-1, 1, -1, -1), (-1, .5, 1, -1)), L=((-1, 1, -1, -1), (-1, -1, 1, -1))).items()}      # strokes in metres
def light(m, iron, glass):
    """The whole front for the light version, drawn with plain blocks: same outline, same openings, same tones."""
    shade, mid = (.74, .71, .67), (X(DOORS[0]) + X(DOORS[1])) / 2; wall(m, iron, glass); own = len(m.v); win = lambda path, o, c, w, z0, z1: (pane(glass, path, [], o, 'glass'), box(m, o, o + .06, c - .06, c + .06, z0, z1, 'wine'), box(m, o, o + .06, c - w, c + w, z0, z0 + .16, 'wine'))
    def ring(path, a, b, o, tint=(1, 1, 1), sec=None, mat='dressed', t=m):
        """Raised band along an opening, only the faces that can be seen: sec from its outer foot over the front to its inner foot."""
        p = np.asarray(path, float); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[d[:, 1], -d[:, 0]]; sec = sec or [(b, 0), (b, o), (a, o), (a, 0)]; k = len(sec); t.add([(h, *(q + e * g)) for q, e in zip(p, n) for g, h in sec], [[i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1] for i in range(len(p) - 1) for j in range(k - 1)], mat, tint=tint)
    [skirt(m, p, [(0, Z(944)), (.12, Z(938)), (.34, Z(931)), (.34, Z(926)), (0, Z(922))], 'dressed') for p in ([(-15, E0), (0, E0), (0, E1), (-15, E1)],)]
    for path in ([(-15, E0), (0, E0), (0, X(882))], [(0, X(1046)), (0, E1), (-15, E1)]):
        skirt(m, path, [(0, Z(480)), (.10, Z(459)), (.18, Z(456)), (.40, Z(443)), (.49, Z(430)), (.12, Z(426)), (.10, Z(415)), (.16, Z(412)), (-.10, Z(412))], 'dressed'); skirt(m, path, [(-.10, Z(412)), (.10, Z(412)), (.10, Z(401)), (-.10, Z(401))], 'dressed')
    for a, b in ((X(75) + .35, X(657) - .35), (X(657) + .35, X(788) - .35), (X(788) + .35, X(878) - .3), (X(1049) + .3, X(1138) - .35), (X(1138) + .35, X(1265) - .35), (X(1265) + .35, X(1838) - .35)):
        k = max(1, round((b - a) / .886)); u = (b - a) / k                # cresting: one closed zigzag of posts, bowls and scrolls
        for i in range(k):
            y = a + (i + .5) * u; Q = lambda o, f, q, t=(1, 1, 1): m.add([(o, y + g, Z(h)) for g, h in q], [list(range(len(q)))[::f]], 'dressed', tint=t)
            for f in (1, -1): Q(f * .08, f, [(-.12, 402), (.12, 402), (.10, 392), (-.10, 392)]); Q(f * .10, f, [(-.08, 394), (.08, 394), (.43, 385.5), (.42, 375), (.24, 370.5), (-.24, 370.5), (-.42, 375), (-.43, 385.5)]); i and Q(f * .05, f, [(-u / 2 - .2, 402), (-u / 2 + .2, 402), (-u / 2 + .16, 391), (-u / 2 - .16, 391)], shade)
    pins = [(.42, X(p)) for p in (75, 657, 788, 1138, 1265, 1838)] + [(-.80, E0 - .42), (-.80, E1 + .42)]
    for o, y in pins: lathe(m, [(.04, Z(498)), (.33, Z(471)), (.29, Z(466)), (.26, Z(358)), (.44, Z(349)), (.26, Z(341)), (.02, Z(284))], (o, y, 0), 'dressed', 5)
    A0 = X(80)
    for o, y, w, e in [(.18, A0, 1.60, 1.24), (.18, END - A0, 1.60, 1.24), (.18, X(657), 1.5, 1.34), (.18, X(1265), 1.5, 1.34), (-(A0 - E0), E0 - .18, 0, 0), (-(A0 - E0), E1 + .18, 0, 0)]:
        if w: levels(m, y, [(-.9, w, e), (Z(1166), w, e + .04), (Z(1163), w - .12, e - .1), (Z(937), w - .45, .86), (Z(933), w - .1, 1.10), (Z(926), w - .1, 1.10), (Z(906), .88, .60)], .3)
        else: f = -1 if y < 0 else 1; m.add([(o + a, y + f * (b - .18), z) for z, a, b in ((-.9, .80, 1.24), (Z(937), .56, .86), (Z(926), .84, 1.10), (Z(906), .42, .60)) for a, b in ((-a, 0), (-a, b), (a, b), (a, 0))], [[i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4][::-f] for i in range(3) for k in range(3)], 'ashlar')
        lathe(m, [(.46, Z(908)), (.455, Z(707)), (.62, Z(699)), (.35, Z(691)), (.34, Z(669)), (.20, Z(657)), (.195, Z(594)), (.30, Z(587)), (.09, Z(567)), (.02, Z(556.5))], (o, y, 0), 'dressed', 5)
    for i, p in enumerate(FIRST + MID):
        c = X(p); r = round_path(c, 1.14, Z(827), Z(898)); win(r, -.42, c, 1.1, Z(898), Z(790)); ring(r[1:-1], .36, .82, .11, (.93, .91, .88)); ring(r, 0, 0, 0, (.88, .85, .80), [(.36, .0), (-.02, -.42)]); box(m, 0, .24, c - 1.3, c + 1.3, Z(925), Z(902), 'dressed', tint=shade)
        if i < 6: levels(m, c, [(Z(752), .9, .16), (Z(739), .2, .16), (Z(730), .5, .25), (Z(708), .5, .25), (Z(684), .05, .1)], .05)
    for g in (FIRST[:3], FIRST[3:]): [levels(m, X(q), [(Z(925), .4, .1), (Z(780), .33, .2), (Z(712), .05, .05)], .05) for q in ((g[0] * 3 - g[1]) / 2, (g[0] + g[1]) / 2, (g[1] + g[2]) / 2, (g[2] * 3 - g[1]) / 2)]
    c, a = X(964), X(1176) - X(964); ring([(c + a * math.cos(t), Z(818) + (Z(709) - Z(818)) * math.sin(t) ** .82) for t in np.linspace(.02, math.pi - .02, 11)], -.16, .12, .2); box(m, 0, .14, X(745), X(1181), Z(699), Z(672), 'dressed', tint=(.88, .86, .83)); [levels(m, X(p), [(Z(925), .6, .3), (Z(660), .4, .2), (Z(605), .05, .05)], .05) for p in (735, 1191)]
    for p in TOP: c = X(p); q = rect(c - .64, c + .64, Z(664), Z(571)); win(q, -.34, c, .6, Z(664), Z(571)); box(m, 0, .22, c - .95, c + .95, Z(671), Z(664), 'dressed'); ring([(c + 1.05, Z(584)), (c + .9, Z(560)), (c, Z(537)), (c - .9, Z(560)), (c - 1.05, Z(584))], -.1, .1, .16)
    for p in GROUND: c = X(p); g = tudor(c, 2.63, SILL, Z(1104), Z(1056), 4); win(g, -.42, c, 1.25, SILL, Z(1062)); box(m, -.42, -.34, c - 1.28, c + 1.28, Z(1106), Z(1101), 'wine'); ring([(a, max(b, .3)) for a, b in g], .08, .55, .05, shade); ring(g[1:-1], .55, .80, .15)
    for p in DOORS:
        c = X(p); g = horseshoe(c, n=16); cut = lambda q: [(min(a, mid - .02) if c < mid else max(a, mid + .02), b) for a, b in q]; pane(glass, g, [], -.56, 'glass'); t = Mesh()
        for k, sec in (((1, 1, 1), [(1.42, 0), (1.42, .16), (1.20, .16)]), ((.64, .60, .53), [(1.20, .04), (.50, .04)]), ((1, 1, 1), [(.50, .08), (.36, .08), (.0, -.55)])): ring(g, 0, 0, 0, k, sec, t=t)
        t.v = [(o, *cut([(y, z)])[0], ) for o, y, z in t.v]; m.join(t); ring(g, 0, 0, 0, sec=[(0, -.46), (-.12, -.46)], mat='wine'); ring([(c + .93, SILL), (c + .93, SILL + 3.3), (c + .6, SILL + 4.1), (c, SILL + 4.35), (c - .6, SILL + 4.1), (c - .93, SILL + 3.3), (c - .93, SILL)], 0, 0, 0, sec=[(.07, -.44), (-.07, -.44)], mat='wine'); [box(m, -.55, -.46, c + min(s * .95, s * 1.88), c + max(s * .95, s * 1.88), SILL, SILL + .72, 'wine') for s in (1, -1)]
    for p, w in zip(DOORS, ('ESTACAO', 'CENTRAL')):                      # light letters on the dark band, two strokes each: enough to read as lettering from 60 m
        for a, ch in zip(np.radians(np.linspace(124, 56, 7)), w):
            put = lambda u, v: (.055, X(p) + (3.125 + v) * math.cos(a) + u * math.sin(a), SILL + 3.3 + (3.125 + v) * math.sin(a) - u * math.cos(a))
            for s, e in LETTER[ch]: d = np.subtract(e, s) / math.dist(s, e) * .055; n = np.array([-d[1], d[0]]); m.add([put(*np.add(q, g * n)) for q, g in ((s, -1), (e, -1), (e, 1), (s, 1))], [[0, 1, 2, 3]], 'dressed')
    levels(m, mid, [(SILL, .5, .15), (SILL + 1.6, .9, .5), (SILL + 1.75, .5, .3), (SILL + 3.2, .45, .3), (SILL + 3.3, .9, .4), (SILL + 4.8, .1, .2)], .1)
    ya, yb, d, zb, zt = X(884), X(1044), 4.2, Z(442), Z(187); m.add([(o, y, z) for o, y, z in ((.10, ya, zb), (-d, ya, zb), (-d, ya, zt), (.10, ya, zt), (.10, yb, zb), (-d, yb, zb), (-d, yb, zt), (.10, yb, zt))], [[1, 0, 3, 2], [4, 5, 6, 7], [5, 1, 2, 6], [3, 7, 6, 2], [0, 4, 7, 3]], 'dressed'); c = X(963.5)      # turret
    f = round_path(c, 1.36, Z(297), Z(414), 12); pane(m, f, [], .11, 'dressed', shade); ring(f, 0, .16, .20); m.add([(.15, c + 1.12 * math.cos(t), Z(310) + 1.12 * math.sin(t)) for t in np.arange(14) * math.tau / 14], [list(range(14))], 'dressed'); m.add([(.17, c + .90 * math.cos(t), Z(310) + .90 * math.sin(t)) for t in np.arange(14) * math.tau / 14], [list(range(14))], 'clock')
    for d, r0, r1, w in [(304, -.12, .47, .035), (62, -.12, .72, .025)] + [(d, .60, .78, .022) for d in range(0, 360, 30)]:      # hands and hours, as in paint.clock()
        s, k = math.sin(math.radians(d)), math.cos(math.radians(d)); m.add([(.185, c + r * s + g * w * k, Z(310) + r * k - g * w * s) for r, g in ((r0, -1), (r0, 1), (r1, 1), (r1, -1))], [[0, 1, 2, 3]], 'room')
    box(m, .1, .17, c - 1.14, c + 1.14, Z(410), Z(371), 'dressed', tint=(.88, .85, .80)); run(m, [(.08, Z(442)), (.30, Z(434)), (.10, Z(414))], ya, yb, 'dressed', step=99); box(m, .10, .14, ya + .3, yb - .3, Z(230), Z(212), 'dressed', tint=shade); skirt(m, [(-d, ya), (.10, ya), (.10, yb), (-d, yb)], [(0, Z(206)), (.32, Z(195)), (.32, Z(190)), (0, Z(187))], 'dressed')
    for s_ in (1, -1): lathe(m, [(.03, Z(459)), (.17, Z(449)), (.10, Z(442)), (.22, Z(435)), (.16, Z(414)), (.10, Z(411)), (.10, Z(236)), (.17, Z(229)), (.12, Z(215)), (.02, Z(202))], (.22, c + s_ * 1.67, 0), 'dressed', 5)
    def crown(at, w):                                                    # lattice crown: crossing bands with rolled ends, open between them
        p = w / 6
        for i in range(6):
            y = (i - 2.5) * p
            for a, b in (((y - .05, 0), (y + p / 2 - .05, .53)), ((y + .05, 0), (y - p / 2 + .05, .53))): at([(a[0] - .05, .0), (a[0] + .05, .0), (a[0] + .05, .30), (b[0] + .05, b[1]), (b[0] - .05, b[1]), (a[0] - .05, .34)] if b[0] > a[0] else [(a[0] - .05, .0), (a[0] + .05, .0), (a[0] + .05, .34), (b[0] + .05, b[1]), (b[0] - .05, b[1]), (a[0] - .05, .30)])
            at([(y - p / 2, .46), (y - p / 2 + .06, .52), (y - .04, .74), (y - .10, .74), (y - p / 2, .56)]); at([(y + p / 2, .46), (y + p / 2, .56), (y + .10, .74), (y + .04, .74), (y + p / 2 - .06, .52)]); at([(y - .19, .80), (y - .06, .72), (y + .06, .72), (y + .19, .80), (y + .16, .92), (y, .99), (y - .16, .92)])
        at([(-w / 2, 0), (w / 2, 0), (w / 2, .09), (-w / 2, .09)])
    plate = lambda pt, q: [m.add([pt(o, a, zt + b) for a, b in q], [list(range(len(q)))[::k]], 'dressed') for o, k in ((.08, 1), (-.08, -1))]; crown(lambda q: plate(lambda o, a, z: (.10 + o, c + a, z), q), 3.14)
    for g in (1, -1): crown(lambda q: plate(lambda o, a, z: (-2.05 - g * a, (yb if g > 0 else ya) + g * o, z), q if g > 0 else q), 3.24)
    for o, y, front in ((.42, X(878), 1), (.42, X(1049), 1), (-d, X(878), 0), (-d, X(1049), 0)):
        front and lathe(m, [(.04, Z(498)), (.33, Z(471)), (.31, Z(466)), (.28, Z(359)), (.45, Z(350)), (.21, Z(341))], (o, y, 0), 'dressed', 6)
        lathe(m, [(.21, Z(400 if not front else 341)), (.20, Z(206)), (.37, Z(198)), (.17, Z(195)), (.14, Z(119)), (.21, Z(113)), (.12, Z(108)), (.02, Z(62.5))], (o, y, 0), 'dressed', 5)
    for o, y in [(.12, c - 1.68), (.12, c + 1.68)] + [(a, b) for a in (-.35, -3.75) for b in (ya, yb)]: lathe(m, [(.11, zt), (.10, Z(141)), (.165, Z(135)), (.05, Z(129)), (.085, Z(125)), (.02, Z(122.5))], (o, y, 0), 'dressed', 4)
    for p in (909, 942, 985, 1022): tube(m, [(-.55, X(p), zt), (-.55, X(p), Z(24) + .72)], .045, 'pole', 4)
    for g in (1, -1): slice_(m, ccw([(c + g * a, Z(b)) for a, b in ((2.30, 296), (2.50, 311), (2.82, 325), (3.15, 341), (3.37, 361), (3.37, 379), (3.14, 379), (3.09, 362), (2.80, 343), (2.48, 333), (2.30, 333))]), -.16, .06, 'dressed', .02)
    for y, f in ((E0, 1), (E1, -1)):                                     # the two short sides
        at = lambda u, z, o=0.: (-u, y - f * o, z); q = lambda u0, u1, z0, z1, o, mat, t, w: w.add([at(u0, z0, o), at(u1, z0, o), at(u1, z1, o), at(u0, z1, o)], [[0, 1, 2, 3][::-f]], mat, tint=t); q(0, 15, -.9, Z(412), 0, 'ashlar', (1, 1, 1), m); q(1.1, 15, Z(401), Z(372), .0, 'dressed', (.9, .88, .85), m)
        for u in (3.6, 7.5, 11.4): [q(u - .65, u + .65, b, e, .02, 'glass', (1, 1, 1), glass) for b, e in ((Z(898), Z(898) + 2.4), (Z(664), Z(664) + 2.4), (SILL + .4, SILL + 3.2))]
    m.add([(-.2, E0, Z(424)), (-.2, E1, Z(424)), (-15, E1, Z(424)), (-15, E0, Z(424))], [[0, 1, 2, 3]], 'roof'); m.add([(-15, E0, -.9), (-15, E1, -.9), (-15, E1, Z(412)), (-15, E0, Z(412))], [[0, 3, 2, 1]], 'ashlar')
    for a, b in ((X(140), X(625)), (X(728), X(1204)), (X(1310), X(1770))): box(m, -.55, .55, a, b, -.9, SILL, 'dressed')
    bright = {i for f, k in zip(m.f, m.m) if k in ('clock', 'pole', 'roof') for i in f}; m.t = [t if i < own or i in bright or m.v[i][2] < Z(476) or m.v[i][0] < -14.9 else tuple(a * .80 for a in t) for i, t in enumerate(m.t)]      # grey above the cornice, as in age()

# ---------------------------------------------------------------- put together
STONE_RGB = (.90, .83, .73)                              # on the screen red to blue 1.07 to 1.21 (photo 446, in shade); before (.894, .847, .776) it came out grey
PALER = np.array([(q + .055) / 1.055 for q in STONE_RGB]) ** 2.4 / np.array([(q + .055) / 1.055 for q in paint.ASHLAR]) ** 2.4      # the station's stone is paler and less yellow than the shared pictures (photos 412 and 446)
def paler():
    import shutil
    for k in ('ashlar', 'dressed', 'carved'):
        im = bpy.data.images.load(str(HERE / f'tex/{k}_c.webp')); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; c = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(c); c = c.reshape(h, w, 4)[..., :3]; bpy.data.images.remove(im)
        c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92) * PALER; c = np.clip(1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055, 0, 1); assert k == 'carved' or abs(c.mean((0, 1)) - STONE_RGB).max() < .02, c.mean((0, 1))
        paint.save(c, f'station_{k}_c', 85); shutil.copyfile(HERE / f'tex/{k}_n.webp', HERE / f'tex/station_{k}_n.webp'); work.STONE[k] = 'station_' + k
work.FARCOL.update({k: tuple(float(q) for q in np.minimum(np.array(c) * PALER, 1)) for k, c in dict(dressed=(.653, .549, .399), ashlar=(.627, .527, .374), carved=(.557, .470, .341)).items()})      # same brightness as the shared ones, red to blue as in paint.ASHLAR
work.FARPIC = dict(ashlar='courses')                     # the wall's blocks as a faint picture
PIECES = dict(front=(light, 0)) if FAR else dict(wall=(wall, 1.1), bands=(lambda m, i, g: (strings(m), cornice(m), parapet(m), pinnacles(m), buttresses(m), lamps(i), age(m)), 1.2), first=(lambda m, i, g: (first_floor(m, i, g), age(m)), 0), second=(lambda m, i, g: (second_floor(m, i, g), age(m)), 0), ground=(ground_floor, 0), doors=(lambda m, i, g: niche(m, great_doors(m, i, g)), 0), king=(king, 0), turret=(lambda m, i, g: (turret(m, i), age(m)), 0), sides=(lambda m, i, g: (shell(m, i, g), flight(m)), 1.4))
if not FAR: PIECES.update(EXTRA)
HOUSE = work.House('station', PIECES, place.STATION['a'], place.STATION['b'], END, ground, [Z(480), Z(668), Z(703), Z(940)], back=.75, mats=lambda m: (m('clock', img='clock', rough=.35), m('station_marble', img='station_marble', rough=.6, tint=True), m('station_shop', img='station_shop', rough=.9, tint=True), m('shopglass', col=(.62, .66, .68), rough=.05, alpha=.18), m('dimlamp', col=(.05, .045, .035), emit=(1, .86, .62, .03)), m('sign', col=(.85, .85, .83), emit=(1, 1, .97, .35))), hollow=dict(least=.25, brown=(.14, .34), clean=('station_king',)))      # the wall stands behind the mapped line, which follows the buttresses
if __name__ == '__main__': paint.paint(); paler(); HOUSE.main('front,doors,turret,left')
