# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Santa Apolónia station, head front on the Largo dos Caminhos de Ferro, as in April 2022: dark red plaster, pale stone. First sample: this front and 6 m of both long sides. Measures and sources: docs/city/santa-apolonia.md, section 8.
python3 tools/slot.py blender -b --factory-startup -P parts/santa_apolonia/station.py -- --shot front,corner,wide        station.blend, .glb, _far.glb and shots/station-*.jpg (pieces and export: parts/avenida/houses.py to houses3.py)
Frame: o metres out of the front towards the square, y from its north corner to the river corner (left to right seen from the square), z true height; G is the pavement."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'avenida'))
import houses, houses3
from houses3 import *
G = -6.2; A_, B_ = (1312.3, -439.2), (1338.4, -482.4); E = math.dist(A_, B_); D_ = ((B_[0] - A_[0]) / E, (B_[1] - A_[1]) / E)      # corners from the city's outline
H.update(name='station', place=Matrix(((D_[1], D_[0], 0, A_[0]), (-D_[0], D_[1], 0, A_[1]), (0, 0, 1, 0), (0, 0, 0, 1)))); HERE = houses.HERE = pathlib.Path(__file__).resolve().parent; houses.pav = pav = lambda y, o=1.: G
assert H['place'].determinant() > .999 and (P(0, E, 0).xy - Vector(B_)).length < 1e-3 and P(10, 0, 0).x < A_[0]      # the square lies south-west
RED, STONE, SASH, LEAD, LIME = (.19, .018, .024), (.66, .635, .575), (.74, .74, .72), (.10, .10, .105), (.50, .43, .34)
Y0, Y1, OUT, DEEP = 15.42, 35.05, 1.0, 6.3; W_ = Y1 - Y0      # the middle stands 1 m forward
MID = [W_ / 2 + 3.55 * k for k in range(-2, 3)]; SIDE = [7.75, 10.85, 13.95]; PAV = 3.0; h = lambda v: G + v
LEDGE1, LEDGE2, CORN, TOP, APEX = (h(6.92), h(7.35)), (h(13.0), h(13.4)), (h(17.3), h(18.1)), h(19.2), h(22.9)
PATH = [(-DEEP, 0), (0, 0), (0, Y0), (OUT, Y0), (OUT, Y1), (0, Y1), (0, E), (-DEEP, E)]
WALLS = [((-DEEP, 0), (0, 0), 'end'), ((0, 0), (0, Y0), 'left'), ((OUT, Y0), (OUT, Y1), 'mid'), ((0, Y1), (0, E), 'right'), ((0, E), (-DEEP, E), 'end')]
RETS = [((0, Y0), (OUT, Y0)), ((OUT, Y1), (0, Y1))]      # sides of the middle that stands forward
STRIPS = dict(left=lambda n: [(0, .75), (5.5, 6.25)], right=lambda n: [(n - .75, n), (n - 6.25, n - 5.5)], mid=lambda n: [(0, .75), (n - .75, n)]); STRIPS['end'] = STRIPS['mid']      # pale stone up the wall
LONG = dict(mid=[MID[:1], MID[1:4], MID[4:]])      # windows that share a balcony
def every(m, f): [on(m, a, b, lambda t, n, k=k: f(t, n, k)) for a, b, k in WALLS]

# every opening: (middle, width, foot, springing, rise of the head, kind); rise = half the width: round arch
def openings(n, k):
    pav_ = lambda c: [(c, 1.13, h(14.45), h(16.45), .16, 'top'), (c, 1.44, h(7.47), h(10.72), .22, 'door'), (c, 1.9, h(.12), h(3.65), .95, 'gate')]
    if k == 'end': return pav_(n / 2)
    if k == 'mid': return [q for c in MID for q in ((c, 1.13, h(14.45), h(16.45), .16, 'top'), (c, 1.44, h(7.47), h(10.72), .22, 'door'), (c, 2.3, h(.5), h(3.95), 1.15, 'hall'))]      # foot: the square rises to -5.7 at the doors (laser)
    f = (lambda c: c) if k == 'left' else (lambda c: n - c); return pav_(f(PAV)) + [q for c in SIDE for q in ((f(c), 1.04, h(14.35), h(16.35), 0, 'top'), (f(c), 1.04, h(8.3), h(10.55), .20, 'win'), (f(c), 1.05, h(1.25), h(3.82), .525, 'low'))]
def line_(c, w, z0, zs, r, g=0.): return rect(c, w + 2 * g, z0, zs + g) if not r else bow(c, w + 2 * g, z0, zs, L(14, 4)) if r > w * .45 else segment(c, w + 2 * g, z0, zs + g * .5, r + g * .5, L(7, 2))
FRAME = dict(mez=.2, top=.28, win=.27, door=.36, gate=.34, low=.26, hall=.36)

def walls(m):
    f_ = weather(65, RED, (.225, .030, .036), (.11, .013, .016), G, [LEDGE1[0], LEDGE2[0], CORN[0]])
    def f(t, n, k):
        q = Mesh(); up = [] if FAR else [line_(c, w, a, b, r) for c, w, a, b, r, _ in openings(n, k)]; pane(q, [(0, h(-.9)), (n, h(-.9)), (n, CORN[1]), (0, CORN[1])], up, 0, 'plain', RED); wear(q, RED, f_, 1.9); t.join(q)
        if k not in LONG: bar(t, -.5, -.02, 0, n, CORN[1], TOP - .16, 'plain', RED, True)      # parapet
    every(m, f)
    for a, b in RETS: on(m, a, b, lambda t, n: pane(t, [(0, h(-.9)), (n, h(-.9)), (n, h(18.6)), (0, h(18.6))], [], 0, 'stone', STONE))
def base(m):
    def f(t, n, k):
        x = 0; gaps = sorted((c - w / 2 - .36, c + w / 2 + .36) for c, w, a, *_ in openings(n, k) if a < h(.6))
        for a, b in [*gaps, (n, n)]: a - x > .05 and (bar(t, 0, .09, x, a, h(-.9), h(.95), tint=mul(STONE, .93), b=.02), bar(t, 0, .05, x, a, h(.95), h(1.05), tint=STONE)); x = b
        for a, b in STRIPS[k](n) if k in STRIPS else ():
            for z0, z1, o in ((h(.95), LEDGE1[0], .13), (LEDGE1[1], LEDGE2[0], .10), (LEDGE2[1], CORN[0], .07)):
                j = L(max(1, round((z1 - z0) / .62)), 1); d = (z1 - z0) / j; [bar(t, 0, o, a, b, z0 + i * d + (0 if FAR else .012), z0 + (i + 1) * d - (0 if FAR else .012), tint=mul(STONE, 1 if FAR else RND.uniform(.93, 1.04)), b=.018) for i in range(j)]; FAR or bar(t, 0, o - .025, a + .01, b - .01, z0, z1, tint=mul(STONE, .55))
    every(m, f)
def ledges(m, path=PATH, flat=((0, 3), (5, 8)), high=((2, 6),)):      # flat: with parapet, high: under a gable
    for a, b in (LEDGE1, LEDGE2): moulding(m, path, [(.0, a), (.05, a + .04), (.07, b - .16), (.17, b - .10), (.19, b - .03), (.0, b)] if not FAR else [(0, a), (.17, b - .1), (0, b)], tint=STONE)
    a, b = CORN; q = [(0, a), (.08, a + .02), (.10, a + .30), (.22, a + .40), (.30, a + .44), (.50, a + .52), (.52, a + .68), (.58, b - .04), (.0, b)] if not FAR else [(0, a), (.1, a + .3), (.55, a + .5), (0, b)]
    [moulding(m, path[i:j], q, tint=STONE) for i, j in flat]; [moulding(m, path[i:j], [(r * .55, z) for r, z in q], tint=STONE) for i, j in high]
    for i, j in flat: moulding(m, path[i:j], [(-.5, TOP - .16), (.05, TOP - .16), (.07, TOP - .04), (-.5, TOP)], tint=STONE)
BARE = False      # far version without window bars
def windows(m):
    def f(t, n, k):
        for c, w, z0, zs, r, kind in openings(n, k):
            q = line_(c, w, z0, zs, r); g = FRAME[kind]; s = mul(STONE, 1 if FAR else RND.uniform(.95, 1.03)); low = z0 - (0 if kind in ('door', 'gate', 'hall') else .02); u = line_(c, w, low, zs, r, g); wood = kind in ('low', 'gate', 'hall'); col = LEAD if wood else SASH
            if FAR: BARE and kind in ('low', 'mez') or pane(t, u, [], .03, 'stone', s); pane(t, q, [], .05, 'glass'); wood or BARE or (face(t, .06, c - .06, c + .06, z0, zs, 'paint', col), face(t, .06, c - w / 2, c + w / 2, zs - .5, zs - .4, 'paint', col)); continue
            slab(t, u, [q] if kind in ('top', 'win', 'low', 'mez') and low < z0 else [[(y, max(z, z0 + .001)) for y, z in q]], -.02, .06, 'stone', s, back=False); hole(t, q, .06, -.30 if wood else -.13, tint=s)
            if kind in ('top', 'win', 'low', 'mez'): bar(t, 0, .13, c - w / 2 - g - .05, c + w / 2 + g + .05, z0 - .20, z0 - .02, tint=s, b=.02)
            if kind in ('gate', 'hall'): bar(t, -.31, .14, c - w / 2 - .1, c + w / 2 + .1, h(-.3), z0 + .01, tint=mul(STONE, .85), b=.02)
            if r: bar(t, .03, .12, c - .13, c + .13, zs + r - .01, zs + r + g + .05, tint=s, b=.015)
            if kind == 'door':      # bent hood on the frame
                a, b = segment(c, w + 1.0, zs + .30, zs + .30, .34, 8)[1:-1], segment(c, w + 1.0, zs + .52, zs + .52, .34, 8)[1:-1]; slab(t, ccw(a + b[::-1]), [], .0, .20, 'stone', s, back=False)
            if kind == 'hall': doors(t, c, w, z0, zs, q, 0 if k != 'mid' or FAR else 2 if c in MID[1:4] else 1); continue
            if r > .4: glass(t, q, -.30, HALL()); border(t, q, -.30, .07, .08, col); bar(t, -.30, -.20, c - w / 2, c + w / 2, zs - .05, zs + .05, 'paint', col); [bar(t, -.30, -.24, c + w * (i / 6 - .5) - .014, c + w * (i / 6 - .5) + .014, z0, zs + math.sqrt(max(0, r * r - (w * (i / 6 - .5)) ** 2)) - .02, 'paint', col) for i in range(1, 6)]; [bar(t, -.30, -.25, c - w / 2, c + w / 2, z - .014, z + .014, 'paint', col) for z in np.arange(z0 + .5, zs - .2, .5)]
            else: shut(t, c, w, z0, zs, -.13, col, *((None, ()) if kind == 'mez' else (zs - .55, (.35, .68))), head=q)
    every(m, f)
HALL = lambda: ((0, 0), (2, 1), (2, 3))[int(RND.integers(3))]      # the pictures of rooms without a curtain
def doors(t, c, w, z0, zs, q, see=0):
    """Hall entrance: glazed steel screen, its lower part under the canopy open to the lit hall. see 1: no pane, hall.glb stands behind; 2: open in the middle, 1.15 m to walk through."""
    top, x = z0 + 2.45, w / 4 + .022; see or glass(t, q, -.55, HALL(), k=1.25); hole(t, q, -.28, -.56, tint=LIME); [bar(t, -.55, -.47, c + w * (i / 4 - .5) - .022, c + w * (i / 4 - .5) + .022, top if see == 2 and i == 2 else z0, zs + 1.0 * (i == 2) + .75 * (i in (1, 3)), 'paint', LEAD) for i in range(5)]; [bar(t, -.55, -.48, c + a, c + b, z - .02, z + .02, 'paint', LEAD) for z in np.arange(z0 + .75, zs + .2, .62) for a, b in (((-w / 2, -x), (x, w / 2)) if see == 2 and z < top else ((-w / 2, w / 2),))]; bar(t, -.55, -.42, c - w / 2, c + w / 2, z0 + 2.45, z0 + 2.62, 'paint', LEAD)
def balconies(m):
    def f(t, n, k):
        spans = LONG.get(k) or [[c] for c, *_, q in openings(n, k) if q == 'door']; o = .95
        for M_ in spans:
            a, b = M_[0] - 1.42, M_[-1] + 1.42; z = h(7.45); two = len(M_) == 1; cs = [a + .22, b - .22] if two else [a + .22, M_[0] + 1.05, M_[1] - 1.05, M_[1] + 1.05, M_[2] - 1.05, b - .22]
            slabs(t, a, b, o, h(7.12), z, STONE, () if FAR else cs, .62); posts = [a + .12, b - .12] if two else [a + .12, M_[0] + 1.25, M_[1] - 1.25, M_[1] + 1.25, M_[2] - 1.25, b - .12]; balustrade(t, a, b, o - .04, z, z + .92, posts, .2, .22, STONE)
            for y in (a, b - .22): bar(t, .06, o - .28, y, y + .22, z, z + .12, tint=STONE, back=True); bar(t, .06, o - .28, y - .02, y + .24, z + .79, z + .92, tint=STONE, back=True); [pots(t, y + .11, .22 + .22 * i, z + .12, z + .79, .073, STONE) for i in range(2)]
    every(m, f)
def gable(m, ends=((OUT, Y0), (OUT, Y1)), clock=True):
    W = math.dist(*ends); c = W / 2; a, b, z = -.6, W + .6, h(18.1); wide = 7.9 * W / W_
    def f(t, n):
        wall = [(0, z), (n, z), (n, h(18.35)), (c, APEX - .35), (0, h(18.35))]; pane(t, wall, [], 0, 'plain', RED)
        for d, th, o in ((0, .30, .58), (.30, .16, .40), (.46, .18, .16)): slab(t, ccw([(b, z + .15 - d * .4), (b, h(18.55) - d), (c, APEX - d), (a, h(18.55) - d), (a, z + .15 - d * .4 - .001), (a, h(18.55) - d - th), (c, APEX - d - th), (b, h(18.55) - d - th)]) if d == 0 else ccw([(b - .3, h(18.62) - d), (c, APEX - d), (a + .3, h(18.62) - d), (a + .3, h(18.62) - d - th), (c, APEX - d - th), (b - .3, h(18.62) - d - th)]), [], 0, o, 'stone', STONE, back=False)
        zc, k = h(20.15), L(40, 14); C = lambda r, a0=0., a1=2 * PI, j=k: [(c + r * math.cos(q), zc + r * math.sin(q)) for q in np.linspace(a0, a1, j + 1)]
        white = mul(STONE, 1.06); slab(t, C(1.48)[:-1], [C(1.30)[:-1]], 0, .05, 'stone', white, back=False); slab(t, C(.95)[:-1], [C(.74)[:-1]], 0, .14, 'stone', STONE, back=False); pane(t, C(.75)[:-1], [], .06, *(('paint', (.78, .78, .75)) if clock else ('glass',)))
        for s in (-1, 1):      # the two drawn triangles, hollowed round the clock
            ar = C(1.92, math.radians(138), math.radians(232), L(12, 5)); p = [(c - wide, h(18.72)), (c - 1.92, h(21.13)), *ar[1:-1], (c - 1.0, h(18.72))]; p = p if s < 0 else [(2 * c - y, v) for y, v in p]; q = ccw(p); slab(t, q, [[tuple(v) for v in K.inset(q, .13)]], 0, .04, 'stone', white, back=False)
        if FAR or not clock: return
        for i in range(12): r = .56 if i % 3 else .52; y, v = c + .64 * math.sin(i * PI / 6), zc + .64 * math.cos(i * PI / 6); e, u = math.sin(i * PI / 6), math.cos(i * PI / 6); w = .014 if i % 3 else .028; t.add([(.066, c + r * e - w * u, zc + r * u + w * e), (.066, c + r * e + w * u, zc + r * u - w * e), (.066, y + w * u, v - w * e), (.066, y - w * u, v + w * e)], [[0, 1, 2, 3]], 'paint', tint=(.02, .02, .02))
        for ang, l, w in ((math.radians(308), .36, .035), (math.radians(60), .55, .024)): e, u = math.sin(ang), math.cos(ang); t.add([(.075, c - .1 * e - w * u, zc - .1 * u + w * e), (.075, c - .1 * e + w * u, zc - .1 * u - w * e), (.075, c + l * e + w * .5 * u, zc + l * u - w * .5 * e), (.075, c + l * e - w * .5 * u, zc + l * u + w * .5 * e)], [[0, 1, 2, 3]], 'paint', tint=(.02, .02, .02))
    on(m, *ends, f)
def roof(m):
    z, r, c = h(18.55), h(22.8), (Y0 + Y1) / 2; T = (.24, .085, .05)
    tiled(m, [(-.5, .5, z), (-.5, E - .5, z), (-8., E - 6.3, r), (-8., 6.3, r)], T, 60); tiled(m, [(-17.1, E - .5, z), (-17.1, .5, z), (-8., 6.3, r), (-8., E - 6.3, r)], T); m.add([(-.5, .5, z), (-8, 6.3, r), (-8, .5, z)], [[0, 1, 2]], 'matt', tint=T); m.add([(-.5, E - .5, z), (-8, E - .5, z), (-8, E - 6.3, r)], [[0, 1, 2]], 'matt', tint=T)
    v = [(OUT, Y0 - .5, h(18.5)), (OUT, c, APEX - .04), (-8.2, c, APEX - .04), (-.5, Y0 - .5, h(18.5)), (OUT, Y1 + .5, h(18.5)), (-.5, Y1 + .5, h(18.5))]; m.add(v, [[0, 1, 2, 3], [1, 4, 5, 2]], 'matt', tint=T)
    if FAR: return
    grey = (.42, .43, .44); rail = [[(-.25, y, TOP + .85) for y in (.2, Y0 - .3)], [(-.25, y, TOP + .85) for y in (Y1 + .3, E - .2)], [(.6, Y0 - .3, h(19.55)), (.6, c, APEX + .9), (.6, Y1 + .3, h(19.55))]]
    for q in rail:
        for dz in (0, -.42): tube(m, [(a, b, z_ + dz) for a, b, z_ in q], .02, 'paint', 5, tint=grey)
        for (o0, a, za), (o1, b, zb) in zip(q, q[1:]): [tube(m, [(o0, a + (b - a) * i, za + (zb - za) * i - .95), (o0, a + (b - a) * i, za + (zb - za) * i)], .018, 'paint', 4, tint=grey) for i in np.linspace(0, 1, round(abs(b - a) / 1.7) + 1)]
def canopy(m):
    a, b, o0, o1 = Y0 - .15, Y1 + .1, OUT, OUT + 8.; z = h(4.62); col = (.66, .64, .58); bar(m, o0, o1, a, b, z - .10, z, 'plain', col, True); bar(m, o1 - .10, o1, a, b, z - .38, z + .02, 'plain', mul(col, 1.08), True)
    cs = [Y0 + .35, *[Y0 + (p + q) / 2 for p, q in zip(MID, MID[1:])], Y1 - .35]
    for y in cs: v = [(o0, z - 1.05), (o1 - .1, z - .34), (o1 - .1, z - .1), (o0, z - .1)]; k = [(o, s, q) for s in (y - .16, y + .16) for o, q in v]; m.add(k, [[0, 1, 2, 3], [7, 6, 5, 4], [4, 5, 1, 0]], 'plain', tint=mul(col, .92))
    if FAR: return
    for p, q in zip(cs, cs[1:]): face_ = [(o0 + .3, p + .3, z - .16), (o0 + .3, q - .3, z - .16), (o1 - .5, q - .3, z - .16), (o1 - .5, p + .3, z - .16)]; m.add(face_, [[0, 1, 2, 3]], 'bulb'); [bar(m, o0 + .3, o1 - .5, y - .02, y + .02, z - .24, z - .15, 'paint', mul(col, .8), True) for y in np.linspace(p + .3, q - .3, 5)]; [bar(m, o - .02, o + .02, p + .3, q - .3, z - .22, z - .15, 'paint', mul(col, .8), True) for o in np.linspace(o0 + .3, o1 - .5, 8)]
def piers(m):
    def f(t, n):
        e = [0, *[v for c in MID for v in (c - 1.15, c + 1.15)], n]
        for a, b in zip(e[::2], e[1::2]): bar(t, 0, .16, a + .02, b - .02, h(0), h(3.62), tint=LIME, b=.015); bar(t, 0, .20, a, b, h(0), h(.55), tint=mul(LIME, .93), b=.015); grooves(t, .16, a + .02, b - .02, np.arange(h(1.3), h(3.6), .75), (), LIME, .010, 0, .6)
    on(m, (OUT, Y0), (OUT, Y1), f)
def sign(m): [lettering(m, 'LISBOA - SANTA APOLÓNIA', (Y0 + Y1) / 2 + .4 + d, h(4.68) + e, 10.4, OUT + 7.9 - b, tint=t) for d, e, b, t in ((0, 0, 0, (.80, .80, .78)), (.05, -.05, .04, (.05, .045, .045)), (-.05, .05, .04, (.05, .045, .045)))]      # dark edge: the white letters were lost before the white pilaster
def hotel(m): lettering(m, 'THE EDITORY RIVERSIDE HOTEL', 39.85, h(12.25), 7.6, .06, tint=(.05, .045, .045))
PARTS = dict(walls=[walls, gable, base, piers], openings=[windows], stone=[ledges, balconies], roof=[roof, canopy], sign=[sign]); FARPARTS = dict(all=[walls, gable, base, ledges, windows, balconies, roof, canopy])
CAMS = dict(front=((104., 30.4, h(1.7)), (0., 26.8, h(6.4)), 52.6), corner=((26.4, 2.5, h(1.7)), (0, 14., h(7.6)), 24), wide=((26., 48.3, h(1.7)), (0, 27., h(6.4)), 16), close=((16., 25., h(1.7)), (0, 25., h(5.)), 24))
PHOTOS = dict(photo177=(29.1856, 37.4504, -3.1303, -801.3409, 9.257, -9.4313, 470.55, 1280, 607))      # camera of Wikimedia photo 177 (18 April 2022), solved from 13 points, worst 18 px of 1280
EYES = ((104., 30.4, h(1.7)), (26.4, 2.5, h(1.7)), (26., 48.3, h(1.7)), (5., 8., h(1.7)))
if '--draft' in ARG:      # pictures even when a check of the export fails; the failure is printed
    b_ = houses.build
    def soft(*a, **k):
        try: b_(*a, **k)
        except AssertionError as e: print('CHECK FAILED', e)
    houses.build = soft
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, dict(hotel=[hotel]), CAMS, PHOTOS, [(-60, -DEEP, .05, E - .05, G, h(19.), RED)], eyes=EYES, look=(.1, E - .1, G + .1, h(22.)), limit=(130000, 7e6))
