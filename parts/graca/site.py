# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Miradouro da Graça: terrace under stone pines on the yellow buttressed wall, church front, entrance with bell tower, garden with pond and its two stairs. Built by parts/arte_antiga/stand.py through make.py; railing, turned shapes and benches come from parts/monte/site.py.
Numbers: map lines (ids below), laser (cache/scan.npz), photos reference/refs/graca/<n>.jpg. (g) = guessed."""
import importlib.util, json, pathlib
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from stand import LOOK, MAT, flat, lin
MAT.update(ashlar=('ashlar', .85))
_m = importlib.util.spec_from_file_location('monte_site', pathlib.Path(__file__).resolve().parents[1] / 'monte/site.py'); K = importlib.util.module_from_spec(_m); _m.loader.exec_module(K); strip, curve, sides, run, ring, lathe, bench = K.strip, K.curve, K.sides, K.run, K.ring, K.lathe, K.bench
LOOK.update(earth=('gravel', 3.7, '#ffffff'), grass=('grass', 7.3, '#f2f8b4'), sett=('paving', 7.2, '#a39d92'))
WHITE, STONE, OLD, IRON, TILE, YELLOW, RED = '#fbf9f3', '#f6f2e8', '#ece7db', '#23282a', '#96503a', '#e6cf8f', '#8c3a31'
G = 75.15      # floor before the church
O_, V_ = np.array([745.1, 57.0]), np.array([.5664, .8241]); U_ = np.array([V_[1], -V_[0]])      # church: south-west corner of the front, U along the nave, V along the front to the north
c = lambda u, v: O_ + U_ * u + V_ * v
rect = lambda u0, u1, v0, v1: Polygon([c(u0, v0), c(u1, v0), c(u1, v1), c(u0, v1)])
RIM = [(743.5, 88.6), (734.0, 71.1), (732.5, 68.3), (729.0, 60.5), (728.4, 56.5), (728.5, 50.), (728.6, 41.5), (728.8, 33.), (729.5, 31.9), (734., 31.1), (739.1, 30.3), (743.6, 29.5)]      # upper edge from the laser, at least 35 cm inside our outline: on it the floor would sink to the height of the slope outside; the map's wall 440834710 is the foot, up to 2.5 m outside
TERRACE = Polygon([*RIM, (745.9, 39.3), (753, 47), (766, 80), (748.9, 85.7)])
OUTER = [(747.3, 26.5), (746.6, 15.4), (746.2, 7.4), (747.4, .8), (749.5, -2.5)], [(755.9, -7.2), (761.5, -9.2), (765.6, -9.1), (771.2, -8.3), (792.2, 5.9)]      # garden wall 440834709 and 440834708, between them the entrance from the street
INNER = [(749.4, 14.9), (749.5, 8.9), (751.5, 3.8), (755.3, -.3), (760.4, -2.8), (766.1, -3.3), (769.5, -1.9), (773.4, 0.)]      # 440834711: garden side of the two stairs
LANE = Polygon([OUTER[0][1], *OUTER[0][2:], *OUTER[1][:4], (776.8, -4.5), *INNER[::-1], (749.4, 15.4)])
CHURCH = dict(front=(0, 4.2, 0, 25.4), link=(4.2, 8.6, 3.2, 8), aisle=(8.6, 37, -1.7, 5.6), nave=(4.2, 72.5, 5.6, 27.2), transept=(37, 48, -2, 35.5), annex=(48, 72.5, -1.7, 8.3), east=(60, 72.5, 25, 47.8))      # u0, u1, v0, v1 from the laser; the map's house lies 2.7 m too far south
def plate(M, at, P, o0, o1, col, tex=4.):
    """Everything on a front: a shape drawn on it (x to the right, z up), standing out from o0 to o1, with its edges."""
    k = lin(col)
    for t in flat(P): M.add([[at(x, o1, z) for x, z in t]], k, [[(x / tex, z / tex) for x, z in t]])
    for q in getattr(P, 'geoms', [P]):
        q = shapely.geometry.polygon.orient(q)
        for r in (q.exterior, *q.interiors):
            for (a, z), (b, y) in zip(r.coords, r.coords[1:]): w = np.hypot(b - a, y - z) / tex; d = (o1 - o0) / tex; M.quad(at(a, o0, z), at(b, o0, y), at(b, o1, y), at(a, o1, z), k, [(0, 0), (w, 0), (w, d), (0, d)])
def arched(x, z, w, h, rise, n=10):      # window shape: foot z, whole height h, its top a flat or round arch
    if rise <= 0: return box(x - w / 2, z, x + w / 2, z + h)
    r = (w * w / 4 + rise * rise) / 2 / rise; t = np.linspace(np.arcsin(w / 2 / r), -np.arcsin(w / 2 / r), n); return Polygon([(x - w / 2, z), (x + w / 2, z), *[(x + r * np.sin(a), z + h - r + r * np.cos(a)) for a in t]])
def arc(x, z, r, a0, a1, d, n=12): t = np.radians(np.linspace(a0, a1, n)); return Polygon([*[(x + (r + d) * np.cos(a), z + (r + d) * np.sin(a)) for a in t], *[(x + r * np.cos(a), z + r * np.sin(a)) for a in t[::-1]]])
def opening(s, at, x, z, w, h, rise=0., frame=.3, out=.2, hood=0, sill=False, door=None, cols=3, rows=5):
    P = arched(x, z, w, h, rise); F = P.buffer(frame, join_style='mitre').difference(P)
    if door: F = F.difference(box(x - 9, z - 1, x + 9, z))
    plate(s.S('ashlar'), at, F, 0, out, STONE); plate(s.S('lime' if door else 'bars'), at, P, 0, .05, door or '#2a3136')
    if hood: r = w * .72; plate(s.S('ashlar'), at, arc(x, z + h + frame + .25 - r * .62, r, 38, 142, .28), 0, out + .3, STONE); plate(s.S('ashlar'), at, unary_union([box(x + e * r * .79 - .32, z + h + frame + .22, x + e * r * .79 + .32, z + h + frame + .47) for e in (-1, 1)]), 0, out + .3, STONE)
    if sill: plate(s.S('ashlar'), at, box(x - w / 2 - .55, z - frame - .3, x + w / 2 + .55, z - frame), 0, out + .25, STONE)
    if door:      # two leaves of worn boards with raised panels, photo 191
        k = np.array(lin(door)); rnd = np.random.default_rng(int(x * 10)); e = (h - .3) / 4
        for i in range(2):
            for j in range(4): a = x - w / 2 + .14 + i * w / 2; b = box(a, z + .2 + j * e, a + w / 2 - .24, z + .2 + j * e + e - .16).intersection(P.buffer(-.1)); b.is_empty or plate(s.S('lime'), at, b, .05, .12, '#%02x%02x%02x' % tuple(int(q * (1 + .03 * rnd.uniform(-1, 1))) for q in (148, 66, 55)))
        plate(s.S('lime'), at, box(x - .05, z, x + .05, z + h).intersection(P), .05, .13, door); return
    B = s.N('bars'); t = .022; q = [box(x - w / 2 + w * i / cols - t, z, x - w / 2 + w * i / cols + t, z + h) for i in range(1, cols)] + [box(x - w / 2, z + h * i / rows - t, x + w / 2, z + h * i / rows + t) for i in range(1, rows)]; plate(B, at, unary_union(q).intersection(P), .05, .09, '#4d5356')
def cornice(s, at, x0, x1, z, parts, col=STONE):      # stack of (height, how far out, wider at the ends)
    for h, o in parts: plate(s.S('ashlar'), at, box(x0 - o, z, x1 + o, z + h), 0, o, col); z += h
def body(s, r, eaves, foot=G - 1.5, col=WHITE): P = shapely.geometry.polygon.orient(rect(*r)); s.body(P, eaves, col, foot=foot, mat='lime'); return P
def slope(s, a, b, d, e, col=1.):      # roof plane: a, b along the eaves, d, e above them
    a, b, d, e = (np.array(p, float) for p in (a, b, d, e)); L, H = np.linalg.norm(b - a), np.linalg.norm(d - b); n = max(1, round(L / 6)); k = np.array(lin(TILE)) * col
    for i in range(n): t, u = i / n, (i + 1) / n; s.S('tiles').quad(a + (b - a) * t, a + (b - a) * u, e + (d - e) * u, e + (d - e) * t, k * (1 + .05 * np.sin(i * 2.1)), [(L * t / 2, 0), (L * u / 2, 0), (L * u / 2, H / 2), (L * t / 2, H / 2)])
def church(s):
    S, L = s.S('ashlar'), s.S('lime'); W = 25.4; at = lambda x, o, z: [*c(-o, W - x), z]; ax = 9.5; top = 94.3
    body(s, CHURCH['front'], top); P = rect(*CHURCH['front']); S.add(np.dstack([flat(P), np.full((len(flat(P)), 3), top)]), lin(OLD), flat(P) / 4)
    side = lambda x, o, z: [*c(x, -o), z]      # south side of the front
    # base, pilasters, main cornice, photo 191
    for z, o in ((G + 4.0, .42), (G + 4.5, .3)): plate(S, at, box(18.4, G - .5, W + o, z), 0, o, OLD); plate(S, side, box(-o, G - .5, 4.4, z), 0, o, OLD)
    for x, w in ((.9, 1.5), (6.2, 1.1), (12.8, 1.1), (17.7, 1.5), (19.4, .8), (24.5, 1.7)):
        plate(S, at, box(x - w / 2 - .12, G - .5, x + w / 2 + .12, G + 2.1), 0, .34, OLD) if x < 18 else None; plate(S, at, box(x - w / 2, G + 2, x + w / 2, 91.3), 0, .24, STONE); cornice(s, at, x - w / 2, x + w / 2, 90.4, ((.2, .32), (.55, .26), (.18, .36), (.2, .46)))
    for x, w in ((.85, 1.7), (3.6, .9)): plate(S, side, box(x - w / 2, G + 4, x + w / 2, 91.3), 0, .24, STONE); cornice(s, side, x - w / 2, x + w / 2, 90.4, ((.2, .32), (.55, .26), (.18, .36), (.2, .46)))
    full = ((.95, .3), (.25, .48), (.3, .7), (.5, .98)); cornice(s, at, 0, W, 91.55 + .75, full); cornice(s, side, 0, 4.2, 91.55 + .75, full)
    plate(S, at, unary_union([box(1.6, 85.4, 17., 85.8), box(19.8, 85.4, 23.7, 85.8)]), 0, .16, STONE)
    # curved gable
    half = [(8.3, 94.3), (8.3, 95.35), (6.9, 95.6), (5.7, 96.4), (4.7, 97.9), (3.8, 99.3), (2.9, 100.1), (1.9, 100.45), (1.1, 101.2), (.55, 101.9), (0, 102.1)]; Q = Polygon([(ax + x, z) for x, z in half] + [(ax - x, z) for x, z in half[::-1]]); plate(L, at, Q, -.9, 0, WHITE)
    b = LineString([(ax + x, z) for x, z in half[1:]] + [(ax - x, z) for x, z in half[::-1][1:-1]]).buffer(.24, join_style='mitre', cap_style='flat'); plate(S, at, b, -1.0, .38, STONE); plate(L, lambda x, o, z: at(2 * ax - x, .9 - o - 1.8, z), affinity.scale(Q, 1, 1, origin=(ax, 98)), 0, 0.001, WHITE)      # its back
    e = affinity.scale(Point(ax, 97.9).buffer(1), 1.25, 1.55); plate(S, at, e.buffer(.22).difference(e), 0, .16, STONE)
    p = at(ax, .3, 102.3); B = s.S('bars'); B.rod(p, [*p[:2], 104.2], .045, lin(IRON), 5); q = np.array(p) + (0, 0, 1.3); B.rod(q - [*V_ * .5, 0], q + [*V_ * .5, 0], .045, lin(IRON), 5); s.objects.append(('ball1', lathe([*p[:2], 102.2], [(.05, 0), (.3, .05), (.34, .25), (.2, .45), (.02, .5)], 12), np.array(lin(STONE))[None, None], None, None, 'floor'))
    # doors and windows
    for x in (3.55, ax, 15.25):
        m = x == ax; opening(s, at, x, G + .05, 2.4 if m else 2.05, 5.9 if m else 5.1, 1.0, .36, .3, hood=not m, door=RED, cols=2, rows=7); opening(s, at, x, 87.2 if not m else 87.6, 1.9, 3.4 if m else 3.7, .45, .3, .2, hood=1, sill=not m)
    cornice(s, at, ax - 2.1, ax + 2.1, G + 6.7, ((.3, .4), (.3, .6), (.25, .85))); opening(s, at, ax, G + 8.4, 1.05, 2.5, .5, .26, .3, cols=2, rows=4)      # portal: broken pediment round a small window
    for e in (-1, 1): plate(S, at, box(ax + e * 1.75 - .3, G + 2.2, ax + e * 1.75 + .3, G + 6.7), 0, .4, STONE); plate(S, at, arc(ax + e * 2.1, G + 7.6, 1.15, 90 - e * 8, 90 + e * 82, .35), 0, .8, STONE); plate(S, at, box(ax + e * 1.95 - .45, G + 7.5, ax + e * 1.95 + .45, G + 8.5), 0, .6, STONE)
    opening(s, at, 21.8, 81.0, 1.95, 3.2, 0, .34, .2, cols=4, rows=6); plate(S, at, arc(21.8, 83.6, 1.05, 50, 130, .3), 0, .28, STONE); opening(s, at, 21.8, 87.5, 1.95, 3.6, .5, .3, .22, hood=1, sill=True)
    # long body, aisle, transept, choir, photo 85
    body(s, CHURCH['link'], 90.4); q = CHURCH['link']; slope(s, [*c(q[0], q[2] - .3), 90.3], [*c(q[1], q[2] - .3), 90.3], [*c(q[1], 5.6), 91.3], [*c(q[0], 5.6), 91.3])
    a3 = lambda x, o, z: [*c(x, 3.2 - o), z]; opening(s, a3, 6.4, 80.6, 1.2, 1.9); opening(s, a3, 6.4, 86.2, 1.3, 2.4)
    body(s, CHURCH['nave'], 97.4); body(s, CHURCH['aisle'], 89.7); body(s, CHURCH['transept'], 98.6); body(s, CHURCH['annex'], 82.9); east = body(s, CHURCH['east'], 90.6)
    n, nv = 97.35, 16.4; r = 101.7      # saddle roof of the nave
    for v, e in ((5.6, 1), (27.2, -1)): A, B_ = c(4., v - .45 * e), c(72.8, v - .45 * e); D, E = c(72.8, nv), c(4., nv); q = ([*A, n - .1], [*B_, n - .1], [*D, r], [*E, r]); slope(s, *(q if e > 0 else (q[1], q[0], q[3], q[2])))
    L.add([[[*c(72.5, 5.6), n], [*c(72.5, 27.2), n], [*c(72.5, nv), r - .1]]], lin(WHITE), [[(0, 0), (5, 0), (2.5, 1)]])
    s.hip(rect(*CHURCH['transept']), 98.55, 101.5, TILE, out=.45, steep=.52); s.hip(east, 90.55, 92.8, TILE, out=.4)
    q = CHURCH['aisle']; slope(s, [*c(q[0] - .2, q[2] - .4), 89.6], [*c(q[1], q[2] - .4), 89.6], [*c(q[1], 5.6), 91.4], [*c(q[0] - .2, 5.6), 91.4]); L.add([[[*c(q[0], 5.6), 89.6], [*c(q[0], q[2]), 89.6], [*c(q[0], 5.6), 91.3]]], lin(WHITE), [[(0, 0), (2, 0), (2, .4)]])
    q = CHURCH['annex']; slope(s, [*c(q[0], q[2] - .4), 82.8], [*c(q[1] + .3, q[2] - .4), 82.8], [*c(q[1] + .3, 8.3), 85.6], [*c(q[0], 8.3), 85.6]); L.add([[[*c(q[1], q[2]), 82.8], [*c(q[1], 8.3), 82.8], [*c(q[1], 8.3), 85.5]]], lin(WHITE), [[(0, 0), (2.5, 0), (2.5, .7)]])
    aS = lambda v: lambda x, o, z: [*c(x, v - o), z]
    for v, u0, u1, z in ((5.6, 4.4, 37, 97.0), (-1.7, 8.6, 37, 89.3), (-2, 37, 48, 98.2), (5.6, 48, 72.5, 97.0), (-1.7, 48, 72.5, 82.5)): plate(S, aS(v), box(u0, z, u1, z + .35), 0, .28, OLD)      # eaves
    for u in (13., 19.5, 26., 32.5): opening(s, aS(5.6), u, 92.4, 1.7, 3.1, .5, .22, .12)
    for u in (11.5, 16.4, 21.3, 26.2, 31.1, 35.3): opening(s, aS(-1.7), u, 86.0, 1.25, 2.0, .3, .22, .12)
    for u in (11.5, 21.3, 31.1): opening(s, aS(-1.7), u, 79.4, 1.25, 1.9, 0, .22, .12)
    plate(S, aS(-1.7), box(8.6, G - 1, 37, G + .9), 0, .1, OLD); plate(S, aS(-2), box(37, G - 1, 48, G + 1.3), 0, .14, OLD); plate(S, aS(-1.7), box(48, G - 1, 72.5, G + .8), 0, .1, OLD)
    for x in (37.6, 47.4): plate(S, aS(-2), box(x - .6, G, x + .6, 98.2), 0, .12, STONE)
    opening(s, aS(-2), 42.5, 92.9, 2.0, 3.8, .55, .28, .14); opening(s, aS(-2), 42.5, 83.6, 2.0, 3.9, .55, .28, .14); opening(s, aS(5.6), 54, 92.6, 1.7, 3.2, .5, .22, .12); opening(s, aS(5.6), 63, 92.6, 1.7, 3.2, .5, .22, .12); opening(s, aS(5.6), 63, 87.0, 1.6, 2.2, 0, .22, .12)
    for i, u in enumerate(np.arange(50.5, 72, 3.1)): opening(s, aS(-1.7), u, 79.9, 1.15, 1.9, 0, .2, .1); opening(s, aS(-1.7), u, G + (.05 if i == 3 else 1.1), 1.2, 2.7 if i == 3 else 1.9, 0, .2, .1, door='#5b3b2c' if i == 3 else None)
    aE = lambda x, o, z: [*c(72.5 + o, x), z]      # east end towards the Largo, no photo: plain with windows (g)
    for v in (11, 21): opening(s, aE, v, 91.4, 1.6, 3., .4, .22, .12); opening(s, aE, v, 83.5, 1.6, 2.8, .4, .22, .12)
    for v in np.arange(28, 47, 3.6): [opening(s, aE, v, z, 1.2, 2., 0, .2, .1) for z in (87.6, 83.4, 79.2)]
def entrance(s):
    """Photo 195: old way into the convent, all pale stone; bell tower above it. Stands 65 cm before and over the simple convent of the city, whose cornices and balconies would come through."""
    S = s.S('ashlar'); W = 13.2; at = lambda x, o, z: [*c(-13.55 + x, 24.7 - o), z]; top = 91.2; P = Polygon([c(-13.9, 24.7), c(.2, 24.7), c(.2, 34), c(-13.9, 34)]); s.body(P, top, STONE, foot=G - 1.5, mat='ashlar'); t = flat(P); S.add(np.dstack([t, np.full(t.shape[:2], top)]), lin(OLD), t / 4); ax = 6.6; f = G - .1
    plate(S, at, box(-.35, f, W + .35, f + .9), 0, .2, OLD)
    for x in (1.1, 4.0, 9.2, 12.1):
        p = at(x, .62, f); S.box([*p[:2], f - .4], U_, (1.15, 1.2, 2.1), lin(STONE)); S.box([*p[:2], f + 1.7], U_, (1.3, 1.3, .16), lin(STONE)); s.objects.append((f'col{x}', lathe([*p[:2], f + 1.86], [(.52, 0), (.52, .12), (.44, .2), (.45, 2.), (.38, 4.9), (.46, 5.), (.4, 5.1), (.56, 5.35)], 14), np.array(lin(STONE))[None, None], None, None, 'floor')); S.box([*p[:2], f + 7.2], U_, (1.2, 1.2, .5), lin(STONE)); S.box([*p[:2], f + 7.7], U_, (1.5, 1.5, .25), lin(STONE)); S.box([*p[:2], f + 7.95], U_, (1.75, 1.7, .3), lin(STONE))
        plate(S, at, box(x - .5, f + 8.3, x + .5, top - 1.3), 0, .16, STONE); s.objects.append((f'vase{x}', lathe([*at(x, .62, 0)[:2], f + 8.25], [(.3, 0), (.3, .35), (.16, .5), (.3, .85), (.32, 1.1), (.18, 1.45), (.24, 1.7), (.08, 1.95), (.001, 2.05)], 10), np.array(lin(STONE))[None, None], None, None, 'floor'))
    for z, h, o in ((7.2, .5, .5), (7.7, .25, .7), (7.95, .3, .95)): plate(S, at, box(-.4, f + z, W + .35, f + z + h), 0, o, STONE)
    gate = arched(ax, f, 3.3, 6.1, 1.65, 16); plate(S, at, gate.buffer(.42, join_style='mitre').difference(gate).difference(box(0, f - 2, W, f)), 0, .34, STONE); plate(s.S('bars'), at, gate, 0, .04, '#0b0b0c'); plate(s.N('bars'), at, unary_union([*[box(ax - 1.65 + .165 * i - .015, f, ax - 1.65 + .165 * i + .015, f + 6.2) for i in range(1, 20)], *[box(ax - 1.7, f + z - .03, ax + 1.7, f + z + .03) for z in (.15, 1.5, 3.0, 4.45)]]).intersection(gate), .05, .1, '#1d1f21')
    for x in (2.55, 10.65): opening(s, at, x, f + 2.5, 1.35, 2.5, 0, .22, .14, cols=3, rows=5); plate(S, at, unary_union([arc(x, f + 5.5, .3, 0, 180, .22), arc(x - .7, f + 5.45, .22, 20, 200, .16), arc(x + .7, f + 5.45, .22, -20, 160, .16)]), 0, .14, STONE)
    for x in (2.55, ax, 10.65): opening(s, at, x, f + 8.9, 1.4, 2.95, 0, .22, .14, cols=4, rows=6); plate(S, at, box(x - 1.15, f + 12.3, x + 1.15, f + 12.5), 0, .26, STONE)
    for x in (2.55, 10.65): plate(S, at, unary_union([arc(x, f + 12.8, .3, 0, 180, .22), arc(x - .65, f + 12.75, .2, 20, 200, .16), arc(x + .65, f + 12.75, .2, -20, 160, .16)]), 0, .12, STONE)
    q = Point(ax, f + 13.75); plate(S, at, q.buffer(1.28).union(unary_union([q.buffer(1.3).centroid.buffer(.01), *[Point(ax + 1.2 * np.cos(a), f + 13.75 + 1.1 * np.sin(a)).buffer(.3) for a in np.arange(0, 6.2, .7)]])).difference(q.buffer(.88)), 0, .2, STONE)
    for e in (-1, 1): plate(S, at, arc(ax + e * 3.3, f + 8.25, 1.35, 90 - e * -6, 90 + e * 80, .4), 0, .85, STONE)      # broken pediment over the gate
    cornice(s, at, -.35, W + .35, top - 1.25, ((.55, .18), (.2, .34), (.25, .5), (.25, .7)))
    west = lambda x, o, z: [*c(-13.9 - o, 34 - x), z]; plate(S, west, unary_union([box(8.3, f + 6, 9.3, top - 1.2), box(0, f + 6, .9, top - 1.2)]), 0, .16, STONE); cornice(s, west, 0, 9.3, top - 1.25, ((.55, .18), (.2, .34), (.25, .5), (.25, .7))); e = affinity.scale(Point(4.2, f + 11.2).buffer(1), .75, 1.35); plate(S, west, e.buffer(.25).difference(e), 0, .16, STONE)
    # balustrade
    for A, n in ((at, W), (west, 9.3)):
        plate(S, A, box(-.2, top, n + .2, top + .22), -.35, .3, STONE); plate(S, A, box(-.2, top + 1.12, n + .2, top + 1.34), -.35, .3, STONE)
        for x in [x for x in ((.4, 3.9, 9.3, n - .4) if n > 10 else (.4, n - .4))]: plate(S, A, box(x - .4, top + .2, x + .4, top + 1.15), -.3, .24, STONE)
        for x in np.arange(1.1, n - .7, .34):
            if min(abs(x - k) for k in (.4, 3.9, 9.3, n - .4)) > .5: p = A(x, -.03, top + .2); S.rod(p, [*p[:2], top + .66], .055, lin(STONE), 5, .11); S.rod([*p[:2], top + .66], [*p[:2], top + 1.14], .11, lin(STONE), 5, .055)
    # bell tower, photo 194
    q = c(-6.95, 28.6); S.box([*q, top], U_, (5.7, 5.7, 1.35), lin(STONE)); S.box([*q, top + 1.35], U_, (5.4, 5.4, .3), lin(STONE)); z = top + 1.65; h = 2.35; face = Polygon([(-h, z), (h, z), (h, 99.7), (-h, 99.7)])
    for u, v in ((U_, -V_), (V_, U_), (-U_, V_), (-V_, -U_)):
        A = lambda x, o, y, u=u, v=v: [*(q + u * x + v * (h + o)), y]; o_ = arched(0, z + 1.05, 1.55, 4.3, .775, 12); plate(S, A, face.difference(o_), -.55, 0, STONE); plate(S, A, o_.buffer(.26, join_style='mitre').difference(o_), 0, .14, STONE); plate(S, A, arc(0, z + 5.0, .95, 35, 145, .2), 0, .34, STONE); [plate(S, A, box(x - .3, z, x + .3, 99.2), 0, .16, STONE) for x in (-1.5, 1.5)]
        plate(S, lambda x, o, y: A(-x, -.55 - o, y), affinity.scale(face.difference(o_), 1, 1), 0, .001, OLD)      # inside
        for x in np.arange(-.6, .7, .3): p = A(x, -.25, z + .1); S.rod(p, [*p[:2], z + 1.], .06, lin(STONE), 5)
        cornice(s, A, -h, h, 98.75, ((.35, .22), (.25, .3), (.25, .5), (.35, .8)))
        a = q + (u + v) * (h + .22); s.objects.append((f'pillar{u[0]:.1f}', lathe([*a, z], [(.4, 0), (.4, .3), (.3, .4), (.32, 2.4), (.27, 5.3), (.36, 5.5), (.42, 5.8), (.42, 6.2)], 12), np.array(lin(STONE))[None, None], None, None, 'floor')); s.objects.append((f'urn{u[0]:.1f}', lathe([*(q + (u + v) * 2.45), 99.95], [(.3, 0), (.3, .3), (.14, .45), (.3, .8), (.3, 1.05), (.14, 1.35), (.2, 1.6), (.001, 1.95)], 10), np.array(lin(STONE))[None, None], None, None, 'floor'))
    S.box([*q, 99.7], U_, (5.6, 5.6, .3), lin(STONE)); t = np.linspace(0, 2 * np.pi, 33); sq = lambda a: 1 / max(abs(np.cos(a)), abs(np.sin(a)))**.55      # dome: square below, round above
    prof = [(2.1, 99.9, 1), (2.1, 101.0, 1), (2.25, 101.05, 1), (2.2, 101.3, 1), (1.95, 101.7, .9), (1.75, 102.3, .75), (1.4, 102.9, .55), (.95, 103.3, .3), (.6, 103.5, 0), (.62, 103.75, 0), (.36, 103.85, 0), (.34, 104.15, 0)]; f_ = lambda i, a: [*(q + (U_ * np.cos(a) + V_ * np.sin(a)) * prof[i][0] * (1 + (sq(a) - 1) * prof[i][2])), prof[i][1]]
    s.objects.append(('dome', np.array([T for i in range(len(prof) - 1) for a, b in zip(t, t[1:]) for T in ([f_(i, a), f_(i, b), f_(i + 1, b)], [f_(i, a), f_(i + 1, b), f_(i + 1, a)])]), np.array(lin(STONE))[None, None], None, None, 'floor')); k = np.linspace(-np.pi / 2, np.pi / 2, 10); s.objects.append(('ball', lathe([*q, 104.65], [(max(.002, .58 * np.cos(a)), .58 * np.sin(a)) for a in k], 16), np.array(lin(STONE))[None, None], None, None, 'floor'))
    B = s.S('bars'); i = lin(IRON); B.rod([*q, 105.1], [*q, 108.], .05, i, 5); B.box([*q, 106.25], U_, (1.9, .05, .22), i); B.rod([*(q - U_ * .45), 107.3], [*(q + U_ * .45), 107.3], .045, i, 5); B.rod([*q, z + 2.7], [*q, z + 4.2], .66, lin('#5d7a68'), 12, .3); B.box([*q, z + 4.25], U_, (1.7, .16, .3), i)
def fence(s, line, side=1, Z=None, kerb=.34, step=2.1):
    """Dark iron railing of photo 270 on a low stone edge: flat bars standing 13 cm apart. Bars near by, posts and rails always. Z: heights at the corners, else the ground beside it. side 1: the ground lies on the left."""
    line = [np.array(p, float) for p in line]; P = curve(line, step); n = sides(P) * side
    if Z is None: H = np.array([s.at(*(p + m * .7)) for p, m in zip(P, n)])
    else: d = lambda Q: np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(Q), axis=0).T))]; H = np.interp(d(P), d(line), Z)
    run(s.S('stone'), *((P, H) if side == 1 else (P[::-1], H[::-1])), -.35, kerb, -.1, .16, STONE); g = lin(IRON); e = lambda i, h: np.array([*(P[i] + n[i] * .17), H[i] + .16 + h]); B, N = s.S('bars'), s.N('bars')
    for i in range(len(P)): B.box([*e(i, 0)[:2], H[i] + .1], (1, 0), (.045, .045, 1.02), g)
    for i in range(len(P) - 1):
        B.rod(e(i, .94), e(i + 1, .94), .026, g, 5); B.rod(e(i, .1), e(i + 1, .1), .016, g, 4); a, b = e(i, .1), e(i + 1, .1); m = max(1, round(np.hypot(*(b - a)[:2]) / .13)); [N.rod(a + (b - a) * j / m, a + (b - a) * j / m + (0, 0, .84), .009, g, 4) for j in range(1, m)]
        for k in np.arange(-.1, .4, .09): a, b = P[i] + n[i] * k, P[i + 1] + n[i + 1] * k; lo, hi = min(H[i], H[i + 1]) - .6, max(H[i], H[i + 1]) + 1.2; s.walls += [[*a, *b, lo, hi], [*b, *a, lo, hi]]
def levels(s):
    s.next, s.raised = [], set(); s.avoid = Point(738.3, 58.5).buffer(4)      # the open stairs down to the funicular: closed over in this version
    foot = Polygon([(700, 95), (742.6, 89.6), *RIM, (743.6, 20), (700, 20)]).buffer(0); verge = Polygon([*OUTER[0], *OUTER[1], (800, 9), (800, -20), (735, -20), (735, 26.5)]).buffer(0)
    west = LANE.intersection(box(740, .4, 753.4, 20)); east = LANE.intersection(box(757.6, -12, 780, 3)); s.levels = [*s.flight('w', west, (751.4, .4), (748.1, 15.2), 69.85, 73.35, 21), *s.flight('e', east, (757.6, -5.8), (775.2, -3.2), 69.85, 73.05, 19), ('landing', LANE.difference(west).difference(east), 69.85, None), ('verge', verge, 'edge', None), ('foot', foot, 'edge', None), ('terrace', TERRACE, 'laser', None), ('ground', s.O.buffer(5), 'laser', None)]
    s.joins = [('terrace', 'ground', [(743.6, 29.5), (745.9, 39.3), (753, 47)])]; s.wall_of = {'terrace': ('plaster', YELLOW), 'ground': ('plaster', '#e9e5da'), **{n: ('stone', STONE) for n, *_ in s.levels if n[:2] == 'st'}}
    garden = Polygon(s.way(172003934)).buffer(0); walks = unary_union([Point(765, 12).buffer(9.8), *[strip(s.way(i), 1.25) for i in (238116483, 238116482, 440834720, 440834721, 440834715, 440834717, 440834714)], strip([(749, 13), (749, 36)], 1.6), strip([(774, -3), (776.5, 3)], 1.8)]); path = strip(s.way(1080892185), 2) if 1080892185 in s.W else Polygon()
    s.surfaces = [('grass', foot), ('paving', walks.intersection(garden.buffer(.5))), ('sett', TERRACE), ('grass', garden.difference(LANE)), ('sett', verge), ('concrete', LANE), ('paving', path)]; s.rest = {}; s.garden = garden; return s
def buttresses(s):
    """Photo 192: broad sloping piers of the yellow wall below the terrace. Not where the funicular comes out (y 63 to 76)."""
    M, k = s.S('plaster'), lin(YELLOW)
    for a, b in ((3, 7),):      # not north of the funicular: there the hillside covers the wall, only the tops of the piers stuck out
        L = LineString(RIM[a:b + 1])
        for t in np.arange(1.6, L.length - 1, 3.7):
            p, r = (np.array(L.interpolate(x).coords[0]) for x in (t, t + .05))
            if 62.5 < p[1] < 76.5: continue
            u = (r - p) / np.hypot(*(r - p)); o = np.array([u[1], -u[0]]); z0, z1 = 64., s.at(*(p - o)) - .5; q = lambda i, d, z: [*(p + u * i * .55 + o * d), z]; d0 = (z1 - z0) * .3; h = np.hypot(z1 - z0, d0) / 4
            Q = [q(-1, d0, z0), q(1, d0, z0), q(1, .12, z1), q(-1, .12, z1)]; M.quad(*Q, k, [(0, 0), (.28, 0), (.28, h), (0, h)])
            for e in (-1, 1): R = [q(e, -.4, z0), q(e, d0, z0), q(e, .12, z1), q(e, -.4, z1)]; M.quad(*(R if np.cross(np.subtract(R[1], R[0]), np.subtract(R[2], R[0]))[:2] @ (u * e) > 0 else R[::-1]), k, [(0, 0), (.7, 0), (.1, h), (0, h)])
def pond(s):
    p = np.array([765., 12.]); z = s.at(765, 5.5); a = np.linspace(0, 2 * np.pi, 41); f = lambda r, w, h: [*(p + r * np.array([np.cos(w), np.sin(w)])), z + h]; S = s.S('stone')
    for b, d in zip(a, a[1:]):
        for (r0, h0), (r1, h1) in zip(((5.5, -.3), (5.5, .42), (5.6, .42), (5.6, .52), (5.05, .52)), ((5.5, .42), (5.6, .42), (5.6, .52), (5.05, .52), (5.05, -.1))): S.quad(f(r0, b, h0), f(r0, d, h0), f(r1, d, h1), f(r1, b, h1), lin(STONE), [(b * 1.3, h0), (d * 1.3, h0), (d * 1.3, h1), (b * 1.3, h1)])
        s.S('bars').quad(f(5.06, b, .3), f(5.06, d, .3), f(0.01, d, .3), f(.01, b, .3), lin('#33463f'))
    ring(s, [f(5.65, w, 0)[:2] for w in a[:-1]], z - .6, z + .6)
def trees(s):
    r = np.random.default_rng(4); out = {}
    for x, y, h in ((732.6, 35.2, 11.5), (739.2, 33.6, 12), (731.9, 40.4, 11), (737.2, 44.6, 11.6), (731.6, 47, 10.5), (732.2, 52.8, 10.4), (731.7, 58.7, 11.4), (738.6, 51.5, 12.3), (740.6, 60.2, 11.8), (738.4, 76.6, 11), (742.2, 83.4, 11.4), (741.8, 72.8, 12), (745.2, 78.2, 11.2), (741.6, 66.6, 12.4)): out.setdefault('pine', []).append([x, y, round(s.at(x, y) + .02, 2), round(r.uniform(0, 360)), round(h / 9, 2), h])      # 14 stone pines (city list); trunks set below the crowns of the laser (g)
    for n in s.T.values():
        x, y = n['p'][:2]
        if n['tags'].get('natural') == 'tree' and s.garden.contains(Point(x, y)) and not LANE.buffer(.6).contains(Point(x, y)): h = round(float(np.clip(np.nanmax(s.top(x + np.array([-1, 0, 1, 0, 0]), y + np.array([0, 0, 0, 1, -1]))) - s.at(x, y), 7., 13.)), 1); out.setdefault('celtis', []).append([round(x, 1), round(y, 1), round(s.at(x, y) + .02, 2), round(r.uniform(0, 360)), round(h / 9, 2), h])
    for q, z0 in ((RIM[:2], 1), (RIM[3:8], 1)):      # bushes at the foot of the yellow wall
        L = LineString(q)
        for t in np.arange(2.5, L.length, 4.3): a, b = (np.array(L.interpolate(v).coords[0]) for v in (t, t + .1)); w = np.array([b[1] - a[1], a[0] - b[0]]) / .1; p = a + w * 1.5; s.O.contains(Point(p)) and out.setdefault('zbush', []).append([round(float(p[0]), 1), round(float(p[1]), 1), round(s.at(*p) - .7, 2), 0, .3, round(r.uniform(3, 4), 1)])
    (s.D / 'data/trees.json').write_text(json.dumps(out)); print({k: len(v) for k, v in out.items()}, 'trees')
def build(s):
    ID = '246085829'; ring_ = s.feet[ID]; s.own[ID] = 1; north = Polygon([c(-1, 10), c(90, 10), c(90, 60), c(-1, 60)]); s.feet[ID] = unary_union([rect(*r) for r in CHURCH.values()]).union(ring_.intersection(north).intersection(rect(34, 72.5, 10, 48))).union(Polygon([c(-13.9, 23.45), c(0, 23.45), c(0, 30), c(-13.9, 30)]).intersection(s.O)).buffer(.02); levels(s).ground(); s.solid()
    church(s); entrance(s); buttresses(s); pond(s); fence(s, RIM)
    a, b = OUTER; fence(s, a, 1, [73.9, 73.6, 71.9, 70.6, 70.1]); fence(s, b, 1, [70.1, 70.7, 71.5, 72.5, 73.85]); fence(s, INNER, 1); fence(s, [(756, 37), (769.2, 28.2)], -1); fence(s, [(777.4, 22.6), (788.6, 14.9)], -1)
    for p, q in (((731.2, 43), (731.2, 45.2)), ((731.1, 54.6), (731.2, 56.8)), ((736.6, 73.6), (737.6, 75.5)), ((757.2, 20.4), (758.8, 21.6)), ((771.8, 20.6), (773.2, 19.2)), ((757.4, 3.4), (758.9, 2.2)), ((772.6, 4.6), (773.6, 6.2))): bench(s, p, q)
    lamps = [(731.0, 37.6), (730.9, 50.), (737.2, 56.2), (739.0, 69.8), (744.2, 74.6), (747.8, 38.8), (755.2, 14.4), (764.2, 22.6), (774.9, 10.2), (766.4, 1.6), (780.6, 16.6), (794.5, 11.)]; (s.D / 'data/things.json').write_text(json.dumps({'garden_lamp': [[x, y, round(s.at(x, y), 2), 0] for x, y in lamps]}))
    for x, y in lamps: z = s.at(x, y); ring(s, [(x - .14, y - .14), (x + .14, y - .14), (x + .14, y + .14), (x - .14, y + .14)], z - .4, z + 4)
    s.objects.append(('globes', np.concatenate([lathe([x, y, s.at(x, y) + 2.79], [(.06, 0), (.13, .03), (.18, .09), (.212, .17), (.222, .25), (.205, .34), (.15, .42), (.09, .46), (.05, .5), (.001, .52)], 20) for x, y in lamps]), np.array(lin('#eceeec'))[None, None], None, None, 'part'))
    trees(s)
    for to, names in (('stone', ('slabstone', 'stonework2', 'kerb', 'roof')), ('plaster', ('cliff',)), ('bars', ('post', 'door'))):
        for k in names:
            if (v := s.soup.pop(k, None)) and v.n: s.S(to).add(*v.get())
    one = [o for o in s.objects if o[5] == 'floor']; s.objects = [o for o in s.objects if o[5] != 'floor'] + [('turned', np.concatenate([o[1] for o in one]), np.concatenate([np.broadcast_to(o[2], o[1].shape) for o in one]), None, None, 'floor')]
    return s
