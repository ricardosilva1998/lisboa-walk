# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground east and north of the church: terrace at the foot of the apse, the upper terrace with its bar, the stairs, and the house whose roof joins the lift's walkway.
Written in world metres (x east, y north) from the laser scan and the map (NOTES.md), turned into the church frame at the end. Photos 104, 110, 111, 792.
The way from the churchyard to the lift: under the great buttress, through the door in the house wall, up two flights, over the roof terrace (31.28), onto the walkway at x -86.3. check_way.py walks it in the finished file."""
from kit import *
from east import STONE, WARM, GREY, CREAM, sash
import cams
LOW, UP, LAND, ROOF, DEEP = 20.3, 24.95, 27.2, 31.28, 12.          # lower terrace, upper terrace, landing behind the churchyard, roof terrace, foot of the retaining walls
PALE = (.96, .91, .80); SAND = L((1, 1, 1), (.80, .77, .70)); LAWN = L((1, 1, .8), (.12, .17, .06)); DARKM = (.035, .037, .04)
W = cams.world
STREET = True          # set to False when the west side session has built the street front of this house
NW, PE, PS = np.array((-96.2, -167.3)), np.array((.949, -.316)), np.array((-.316, -.949))         # the house: p metres east, q metres south of its north-west corner
H = lambda p, q: tuple(NW + PE * p + PS * q)

def flight(m, a, b, w, z0, z1, mat='dressed', tint=GREY):
    """Steps of width w along the middle line a-b."""
    a, b = np.array(a, float), np.array(b, float); ln = math.dist(a, b); e = (b - a) / ln; d = np.array((-e[1], e[0])); s = Mesh(); stair(s, 0, w, 0, z0, ln, z1, mat, tint); p = a - d * w / 2; stand(m, s, p, p + d)
BROWN = (.40, .29, .21)
def steps(m, a, b, w, z0, z1):
    """Open wooden treads between two dark beams, from a at z0 down to b at z1."""
    if FAR: return flight(m, a, b, w, z0, z1, tint=BROWN)
    ln = math.dist(a, b); n = round((z0 - z1) / .175); s = Mesh(); [box(s, -w / 2, w / 2, ln * (i - .5) / n - .15, ln * (i - .5) / n + .15, z0 - (z0 - z1) * i / n - .05, z0 - (z0 - z1) * i / n, 'dressed', .008, tint=BROWN) for i in range(1, n)]
    for k in (-1, 1): tube(s, [(k * w / 2, 0, z0 - .16), (k * w / 2, ln, z1 + .02)], .075, 'iron', 4)
    stand(m, s, a, b)
def rail(m, pts, h=1.0, r=.02):
    """Iron rail over 3D points."""
    if FAR: return
    p = np.array(pts, float); tube(m, [(*q[:2], q[2] + h) for q in p], r, 'iron', 6)
    for k in (.35, .68): tube(m, [(*q[:2], q[2] + h * k) for q in p], r * .6, 'iron', 4)
    for a, b in zip(p, p[1:]):
        n = max(1, round(np.linalg.norm(b - a) / 1.4))
        for t in np.arange(n + 1) / n: q = a + (b - a) * t; tube(m, [tuple(q), (*q[:2], q[2] + h)], r * .8, 'iron', 4)
def wall(m, pts, z0, z1, thick=.35, mat='plaster', tint=PALE, cap=True):
    """Retaining wall along a line that has the higher ground on its left."""
    for a, b in zip(pts, pts[1:]):
        ln = math.dist(a, b); s = Mesh(); box(s, -thick, 0, -.0, ln, z0, z1, mat, 0, tint=tint)
        if cap: box(s, -thick - .05, .05, -.05, ln + .05, z1, z1 + .10, 'dressed', .02, tint=STONE)
        stand(m, s, a, b)

def terraces(m):
    low = [(-92.6, -168.5), (-79.7, -130.3), (-82.6, -129.5), (-87.9, -129.), (-87.5, -123.8), (-97.7, -125.4), (-97.7, -124.), (-101.5, -123.9), W(66, 22.6), W(66, -19), W(66, -20.5), H(-1.2, .6)]; plate(m, low, LOW, 'ashlar', (1., .96, .88))
    lawn = [(-79.7, -130.3), (-80.4, -124.6), (-79.2, -117.8), (-80.1, -115.5), (-79.2, -109.5), (-86.2, -108.2), (-87.5, -123.8), (-87.9, -129.), (-82.6, -129.5)]; plate(m, lawn, LOW + .04, 'grass', LAWN)
    edge = [(-92.6, -168.5), (-79.7, -130.3), (-80.4, -124.6), (-79.2, -117.8), (-80.1, -115.5), (-79.2, -109.5), (-86.2, -108.2)]; g0, g1 = (-79.885, -128.79), (-80.13, -126.81)          # opening for the ramp from the arcade roof in Rua do Carmo (west side session)
    for p in (edge[:2] + [g0], [g1] + edge[2:]): wall(m, p, DEEP, LOW + .12); rail(m, [(*q, LOW + .2) for q in p])
    wall(m, [g0, g1], DEEP, LOW - .01, cap=False)
    # upper terrace between its walls, stair in the gap
    up = [(-103.9, -124.3), (-89., -122.1), (-88.1, -111.), (-88., -108.55), (-92.6, -109.6), (-98.1, -110.7), (-104.7, -112.1)]; plate(m, up, UP, 'gravel', SAND)
    wall(m, up[:3], LOW - .1, UP + .12); wall(m, [(-97.7, -125.4), (-87.5, -123.8), (-86.2, -108.2)], LOW - .1, UP + .1, .25); wall(m, [(-86.2, -108.2), (-92.6, -109.6), (-98.1, -110.7), (-104.7, -112.1)], DEEP, UP + 1.0); rail(m, [(*p, UP + .2) for p in up[:3]], .95)
    flight(m, (-99.4, -124.75), (-88.6, -123.1), 1.25, LOW, 22.4); plate(m, [(-88.6, -123.9), (-87.4, -123.7), (-87.3, -122.2), (-88.8, -122.4)], 22.4, 'dressed', GREY); flight(m, (-88.2, -122.4), (-87.35, -111.2), 1.2, 22.4, UP); plate(m, [(-88.3, -111.3), (-86.6, -111.3), (-86.4, -108.3), (-88.3, -108.6)], UP, 'gravel', SAND)
    # bar on the upper terrace: glass front between dark posts, flat roof, black sunshades
    bar = [(-96.3, -121.), (-90.9, -120.1), (-92.6, -109.6), (-98.1, -110.7)]
    for a, b in zip(bar, bar[1:] + bar[:1]):
        ln = math.dist(a, b); s = Mesh(); pane(s, [(0, UP), (ln, UP), (ln, 27.3), (0, 27.3)], [], -.1, 'glass', (.05, .055, .06)); n = max(2, round(ln / 1.8)); [box(s, -.12, .02, y - .04, y + .04, UP, 27.3, 'lead', 0, tint=DARKM) for y in np.linspace(.04, ln - .04, n + 1)]; stand(m, s, a, b)
    skirt(m, bar, [(.45, 27.25), (.45, 27.5), (0, 27.52)], 'lead', DARKM, True); plate(m, bar, 27.5, 'lead', (.12, .12, .12))
    for x, y in ((-90.6, -118.4), (-90.2, -114.6), (-90.0, -111.2), (-94.3, -122.2), (-98.6, -122.6), (-100.4, -118.4)): shade(m, x, y, UP)
    furniture(m)
def shade(m, x, y, z):
    s = 1.45; m.add([(x - s, y - s, z + 2.3), (x + s, y - s, z + 2.3), (x + s, y + s, z + 2.3), (x - s, y + s, z + 2.3), (x, y, z + 2.85)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]], 'lead', tint=DARKM)
    if not FAR: tube(m, [(x, y, z), (x, y, z + 2.8)], .03, 'iron', 6)
def table(m, x, y, z0, r, tint=(.95, .95, .94)):
    """Round table with three chairs."""
    lathe(m, [(.20, 0), (.20, .02), (.025, .04), (.025, .70), (.35, .71), (.35, .735), (0, .735)], (x, y, z0), 'plaster', 14, tint); w0 = r.uniform(0, math.tau)
    for k in range(3):
        w = w0 + k * math.tau / 3 + r.uniform(-.25, .25); c, s = math.cos(w), math.sin(w); P = lambda a, b, z: (x + c * (.72 + a) - s * b, y + s * (.72 + a) + c * b, z0 + z)
        for a, b in ((-.2, -.2), (-.2, .2), (.2, -.2), (.2, .2)): tube(m, [P(a, b, 0), P(a, b, .44 if a < 0 else .82)], .012, 'plaster', 4, tint=tint)
        m.add([P(-.21, -.21, .44), P(.21, -.21, .44), P(.21, .21, .44), P(-.21, .21, .44), P(.21, -.2, .62), P(.21, .2, .62), P(.24, .2, .82), P(.24, -.2, .82)], [[0, 1, 2, 3], [3, 2, 1, 0], [4, 5, 6, 7], [7, 6, 5, 4]], 'plaster', tint=tint)
def furniture(m):
    """White tables and chairs on the sand, pots with bamboo, the two white balls beside the apse (photos 104, 110)."""
    if FAR: return
    r = np.random.default_rng(1755)
    for x, y in ((-83.4, -132.6), (-86.2, -133.4), (-84.4, -136.4), (-87.4, -138.0), (-85.6, -141.2), (-88.4, -143.8), (-86.9, -147.4), (-89.9, -127.6), (-93.4, -128.2)):
        table(m, x, y, LOW, r)
    for p, q in ((3.2, 3.4), (3.2, 6.5), (5.2, 7.0), (7.4, 7.2), (9.6, 1.2)): table(m, *H(p, q), ROOF, r, (.16, .09, .055))          # dark wood on the roof (photo 110)
    for u, v, q in ((78.9, 1.9, .42), (79.6, 1.4, .30)): ball(m, (*W(u, v), LOW + q), (q, q, q), 'plaster', 16, 10, (1, 1, .99))
    for x, y in ((-81.1, -132.2), (-82.4, -136.4), (-83.8, -140.6), (-85.2, -144.8), (-86.6, -149.), (-88.0, -153.2)):
        box(m, x - .25, x + .25, y - .7, y + .7, LOW, LOW + .5, 'plaster', .02, tint=(.93, .92, .90))
        for _ in range(26): a, b, h = r.uniform(-.2, .2), r.uniform(-.65, .65), r.uniform(.7, 1.5); d = r.uniform(-.35, .35, 2); m.add([(x + a - .03, y + b, LOW + .5), (x + a + .03, y + b, LOW + .5), (x + a + d[0], y + b + d[1], LOW + .5 + h)], [[0, 1, 2], [2, 1, 0]], 'grass', tint=(.9, 1.0, .7))

def house(m):
    """Pale house on Rua do Carmo: its flat roof is the last piece of the way to the lift. The stair sinks into the roof along the north and west walls."""
    P, Q = 12., 8.22; T = ROOF + 1.02; well = [(.3, .3), (5.34, .3), (5.34, 1.85), (1.7, 1.85), (1.7, 7.4), (.3, 7.4)]; roof = [H(*p) for p in ((0, 0), (P, 0), (P, Q), (0, Q))]
    t = Mesh(); pane(t, [(0, 0), (P, 0), (P, Q), (0, Q)], [well], 0, 'plaster'); m.add([(*H(p, q), ROOF) for _, p, q in t.v], [f[::-1] for f in t.f], 'dressed', tint=(.80, .78, .74))
    m.add([(*H(p, q), z) for z in (LAND, ROOF) for p, q in well], [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(5)], 'plaster', tint=PALE)
    for q0, q1, z0, z1 in ((.3, 5.45, LAND, ROOF), (7.05, 7.4, LAND, ROOF), (5.45, 7.05, 29.55, ROOF)): m.add([(*H(.3, q0), z0), (*H(.3, q1), z0), (*H(.3, q1), z1), (*H(.3, q0), z1)], [[3, 2, 1, 0], [0, 1, 2, 3]], 'plaster', tint=PALE)          # west side of the stair, open at the door
    plate(m, [H(*p) for p in well], LAND, 'dressed', GREY)
    flight(m, H(5.34, 1.07), H(1.7, 1.07), 1.5, ROOF, 29.4); plate(m, [H(.3, .3), H(1.7, .3), H(1.7, 1.85), H(.3, 1.85)], 29.4, 'dressed', GREY); flight(m, H(1., 1.85), H(1., 5.2), 1.36, 29.4, LAND)
    rail(m, [(*H(5.3, 1.95), ROOF), (*H(1.8, 1.95), ROOF), (*H(1.8, 7.5), ROOF)])
    for i, (a, b, z0) in enumerate(((roof[2], roof[1], 5.5), (roof[1], roof[0], DEEP), (roof[0], roof[3], LAND - .4), (roof[3], roof[2], 8.))):       # east, north, west, south; seen from outside, left to right
        if i == 0 and not STREET: continue
        ln = math.dist(a, b); s = Mesh(); holes = []; gap = (.55, 4.3) if i == 0 else None                                                             # the walkway comes in here
        if i == 2: holes = [[(5.45, LAND + .02), (7.05, LAND + .02), (7.05, 29.55), (5.45, 29.55)]]
        pane(s, [(0, z0), (ln, z0), (ln, ROOF), (0, ROOF)], holes, 0, 'plaster', PALE)
        for h in holes: s.add([(0, *q) for q in h] + [(-.32, *q) for q in h], [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)], 'dressed'); [box(s, 0, .05, *q, 'dressed', .01) for q in ((5.25, 5.45, LAND, 29.75), (7.05, 7.25, LAND, 29.75), (5.25, 7.25, 29.55, 29.75))]
        for y0, y1 in (((0, gap[0]), (gap[1], ln)) if gap else ((0, ln),)):
            box(s, -.28, 0, y0, y1, ROOF, T, 'plaster', 0, tint=PALE); box(s, -.34, .06, y0, y1, T, T + .10, 'dressed', .02)
        run(s, [(0, ROOF - .75), (.08, ROOF - .68), (.10, ROOF - .45), (.34, ROOF - .28), (.36, ROOF - .12), (0, ROOF - .02)], 0, ln, 'dressed', STONE, 1e9)
        if i == 0: street_side(s, gap, ln, T)
        if i == 1: sash(s, 9.6, .8, 24.4, 25.9)
        stand(m, s, a, b)
    k = [H(11.7, Q - 4.3), H(11.7, Q - .55), (-86.24, -178.42), (-86.24, -174.95)]; plate(m, k, ROOF + .015, 'dressed', GREY)            # sill between house and walkway
    # menu board and planters stand on the roof (photos 104, 109)
    s = Mesh(); box(s, 0, .16, 0, 1.5, ROOF, ROOF + 2.3, 'plaster', .02, tint=(.95, .95, .94)); pane(s, [(.15, ROOF + .5), (1.35, ROOF + .5), (1.35, ROOF + 2.1), (.15, ROOF + 2.1)], [], .165, 'lead', DARKM); stand(m, s, H(6.4, 3.4), H(6.4, 1.9))
    for q in (.62, 3.3): p = H(11.2, q); s = Mesh(); box(s, -.22, .22, -.45, .45, ROOF, ROOF + .5, 'plaster', .02, tint=(.5, .48, .45)); stand(m, s, p, np.array(p) + PS)
def street_side(s, gap, ln, T):
    """Four floors of French windows, a balcony under the top one, quatrefoil panels in the parapet (photos 104, 111)."""
    for y in (2.1, 6.3):
        for z in (27.05, 23.4, 19.75, 16.1, 12.45): sash(s, y, 1.05, z, z + 2.25); box(s, 0, .16, y - .85, y + .85, z + 2.42, z + 2.56, 'dressed', .02)
    for z in (26.75, 12.1): box(s, 0, .06, 0, ln, z - .12, z + .10, 'dressed', .01)
    box(s, 0, .75, 4.6, ln - .2, 26.72, 26.88, 'dressed', .03)
    if FAR: return
    b = [(.70, 4.65, 26.88), (.70, ln - .25, 26.88)]; tube(s, [(x, y, z + .98) for x, y, z in b], .025, 'iron', 6); tube(s, [(x, y, z + .10) for x, y, z in b], .015, 'iron', 4); [tube(s, [(.70, y, 26.88), (.70, y, 27.86)], .010, 'iron', 4) for y in np.arange(4.65, ln - .2, .13)]; [tube(s, [(0, y, 27.86), (.70, y, 27.86)], .02, 'iron', 4) for y in (4.65, ln - .25)]
    for y in np.arange(gap[1] + .55, ln - .3, .92):
        z = (ROOF + T) / 2; tube(s, [(.02, y + .40 * a, z + .40 * b) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, 0))], .025, 'dressed', 4)
        for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1)): tube(s, [(.02, y + .12 * a + .11 * math.cos(w), z + .12 * b + .11 * math.sin(w)) for w in np.linspace(0, math.tau, 11)], .018, 'dressed', 4)

def landing(m):
    """End of the churchyard behind the great buttress, and the long steps down beside the sloping foot of the apse."""
    plate(m, [W(64, -20.9), W(65.5, -21.3), W(65.5, -24.1), W(69.1, -24.1), H(0, .2), H(0, 7.6), W(64, -33.6)], LAND, 'paving')
    s = Mesh(); slab(s, [(58.6, DEEP), (64.2, DEEP), (64.2, 28.2), (58.6, 28.9)], (), -.45, 0, 'plaster', PALE); slab(s, [(-.2, DEEP), (58.6, DEEP), (58.6, 27.05), (57, 27.0), (46, 27.8), (36, 28.45), (15, 30.3), (-.2, 30.1)], (), -.45, 0, 'plaster', PALE); stand(m, s, W(0, -33.6), W(64, -33.6))          # south edge of the churchyard: the wall under it, and a parapet from the great buttress on (photo 478)
    a, b = W(64.2, -33.6), H(-.1, 7.75); s = Mesh(); slab(s, [(0, DEEP), (math.dist(a, b), DEEP), (math.dist(a, b), 27.9), (0, 28.2)], (), -.45, 0, 'plaster', PALE); stand(m, s, a, b); wall(m, [W(65.5, -21.3), W(64, -20.9), W(61., -21.9)], LOW, LAND, .3)
    # photo 110: a first flight in the gap between house and church, a landing, then two open flights towards the viewer
    top, mid = 24.5, (24.5 + LOW) / 2; flight(m, W(65.5, -23.0), W(68.5, -23.0), 2.2, LAND, top);
    plate(m, [W(68.5, -24.1), W(69.9, -24.35), W(69.9, -21.5), W(68.5, -22.0)], top, 'dressed', GREY); wall(m, [W(69.9, -21.5), W(69.9, -24.35)], LOW, top - .01, .3, cap=False); wall(m, [W(69.1, -24.1), W(65.5, -24.1)], LOW, LAND, .3); rail(m, [(*W(65.5, -24.25), LAND), (*W(69.0, -24.25), LAND)])
    a = np.array(W(69.9, -22.75)); b = np.array(W(74.68, -20.95)); e = (b - a) / math.dist(a, b); n = math.dist(a, b); q = (n - .9) / 2; p1, p2 = a + e * q, a + e * (q + .9); d = np.array((-e[1], e[0])) * .6
    steps(m, a, p1, 1.25, top, mid); steps(m, p2, b, 1.25, mid, LOW); s = Mesh(); box(s, -.63, .63, 0, .9, mid - .09, mid, 'dressed', .01, tint=BROWN); stand(m, s, p1, p2)
    for k in (-1, 1): rail(m, [(*(a + d * k), top), (*(p1 + d * k), mid), (*(p2 + d * k), mid), (*(b + d * k), LOW)])
def ground(m):
    t = Mesh(); terraces(t); house(t); landing(t); t.v = [(*cams.local(x, y), z) for x, y, z in t.v]; m.join(t)
