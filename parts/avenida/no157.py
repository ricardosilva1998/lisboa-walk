# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 155-157, the narrow yellow house with the round nose behind the war memorial (restaurant Ribadouro), as in 2022. Measures, sources, guesses: no157.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no157.py -- --shot photo,front,close --ev .5        no157.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -41.16 + o), y = s - 319 (northwards), z up. The whole front is drawn flat: t = metres from the far end on Rua do Salitre, round the nose (t = N0 to N1), to the far end on the avenue; t = y + D there."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('no157', 'west', 319., 41.16); iron('no157')
BACK, END, RN, CN = (-15.79, 16.28), (-.15, 32.16), 3.1, (-3.1, 3.2)
LEN = line('f', [BACK, *turn(CN, RN, -2.541, 0, L(.62, 1.9)), END]); N0, N1, TE = float(LEN[1]), float(LEN[-2]), float(LEN[-1]); D = N1 - CN[1]; go = lambda m, draw: round_(m, 'f', draw); F_ = lambda t: ground('f', t)
YEL, LIME, SASH, IRO, BLUE, TILE, BLACK = (.64, .575, .385), (.56, .535, .50), (.76, .76, .74), (.36, .37, .38), (.42, .445, .455), (.40, .13, .07), (.014, .015, .018); S = dict(tint=LIME)
FOOT, B, CO, TOP = 14.9, (23.86, 27.87, 31.74), (35.50, 36.15), 37.2
A = [D + 4.45 + 3.1 * i for i in range(9)]; NO = (N0 + 2.2, N0 + 5.7); R = [N0 - 2.4 - 2.9 * i for i in range(6)]           # middles of the windows: avenue, nose, Rua do Salitre
FL = [(21.10, 22.87, .22), (24.08, 26.76, 0), (28.09, 30.65, 0), (32.72, 34.53, .22)]            # foot and head of the openings; depth of the stone under a sill
FN = [(21.15, 22.92, .22), (24.08, 26.62, 0), (28.09, 30.60, 0), (31.96, 34.66, 0)]; WA, WN = 1.12, 1.24
BAL = (D + 12.45, D + 21.45); DOORS = (3, 4, 5); PIL = ((N0 + .02, N0 + .40), (N1 - .46, N1 - .02), (TE - .45, TE))
ARCH = [(NO[0], 1.30, 18.40), (NO[1], 1.30, 18.40)]; GATE = (D + 17.15, 1.55, 21.55); SHOP = [(A[i], 1.5, 19.95, 22.45) for i in (6, 7, 8)]; HALL = (D + 20.15, 2.1, 22.35); SLOT = [D + 4.95 + 3.15 * i for i in range(4)]; DADO = 18.72
RARCH = [(c, 1.25, 18.0) for c in R]
def french(i, k): return k in (1, 2) or (k == 3 and i in DOORS)
def opens():
    """Every opening: (kind, middle, width, foot, head, storey, index)."""
    o = [('n', c, WN, *FN[k][:2], k, i) for k in range(4) for i, c in enumerate(NO)] + [('a', c, WA, FN[3][0] if k == 3 and i in DOORS else FL[k][0], FL[k][1], k, i) for k in range(4) for i, c in enumerate(A) if k or i < 4] + [('r', c, 1.05, *FL[k][:2], k, i) for k in range(4) for i, c in enumerate(R)]; return o
OP = opens()
def wall(m):
    def f(t):
        low = [bow(c, w, F_(c) + .12, zs) for c, w, zs in [*ARCH, *RARCH]] + [bow(GATE[0], GATE[1], F_(GATE[0]) + .15, GATE[2]), rect(HALL[0], HALL[1], F_(HALL[0]) + .05, HALL[2]), *[rect(c, w, a, b) for c, w, a, b in SHOP], *[rect(c, 1.2, 17.88, 18.55) for c in SLOT], rect(N0 + 4.1, .86, 17.2, 18.75)]; h = [23.2, B[1] + .1, B[2] + .1, CO[0] + .1]; H_ = lambda k: [rect(c, w, a, b) for _, c, w, a, b, j, _ in OP if j == k]
        if FAR: pane(t, [(0, FOOT), (TE, FOOT), (TE, CO[0] + .1), (0, CO[0] + .1)], [], 0, 'plain', YEL); return
        zs = [FOOT, B[0] + .1, B[1] + .1, B[2] + .1, CO[0] + .1]; holes = [low + H_(0), H_(1), H_(2), H_(3)]
        for a, b, q in zip(zs, zs[1:], holes): pane(t, [(0, a), (TE, a), (TE, b), (0, b)], q, 0, 'plain', mul(YEL, RND.uniform(.97, 1.03)))
    go(m, f)
def frames(m):
    """Flat stone round every opening, hoods on the nose and over the balconies, sashes."""
    def f(t):
        for kind, c, w, a, b, k, i in OP:
            g = .20 if kind == 'n' else .17; sill = .20 if k == 0 or (k == 3 and a > 32.5) else 0; q = rect(c, w, a, b); out_ = rect(c, w + 2 * g, a - sill, b + g)
            if FAR: pane(t, out_, [], .012, 'stone', LIME)
            else: ring(t, q, out_, 0, .045, **S); reveal(t, q, -.17, LIME); sill and bar(t, 0, .09, c - w / 2 - .06, c + w / 2 + .06, a - .05, a + .02, tint=LIME, b=.01)
            shut(t, c, w, a, b, -.17, SASH, b - (.62 if b - a > 2.2 else .52), (.52,), .10 if sill else .55)
            if (kind == 'n' and k) or (kind == 'a' and i in DOORS and k in (1, 3)): hoodmould(t, c, w + .72, b + g + .10, .20, .17, LIME); FAR or bar(t, 0, .05, c - w / 2 - .22, c + w / 2 + .22, b + g - .01, b + g + .11, tint=mul(LIME, .95))
    go(m, f)
def bands(m):
    def f(t):
        for z in B: moulding(t, [(0, 0), (0, TE)], [(0, z), (.05, z + .02), (.05, z + .08), (.10, z + .13), (.10, z + .20), (0, z + .23)] if not FAR else [(0, z), (.10, z + .13), (0, z + .23)], tint=LIME, caps=False)
        for k in (0, 1):                                                                        # grey-blue strip between the rails of the second and third floor
            e = sorted([(c - w / 2 - .20, c + w / 2 + .20) for _, c, w, a, b, j, _ in OP if j == k + 1]); x = 0
            for p, q in [*e, (TE, TE)]: p - x > .05 and face(t, .006, x, p, B[k] + .22, B[k] + .72, 'plain', BLUE); x = q
        for a, b in PIL:
            for z0, z1 in ([(FOOT, CO[0])] if FAR else zip([FOOT, *[z + .22 for z in B]], [*B, CO[0]])): bar(t, 0, .035, a, b, z0, z1, tint=mul(LIME, 1 + (0 if FAR else RND.uniform(-.04, .04)))); joints(t, .036, a, b, np.arange(z0 + .9, z1 - .3, .95), (), LIME, .008)
        moulding(t, [(0, 0), (0, TE)], [(0, CO[0]), (.06, CO[0] + .03), (.06, CO[0] + .12), (.12, CO[0] + .20), (.20, CO[0] + .27), (.32, CO[0] + .34), (.32, CO[0] + .46), (.38, CO[0] + .52), (.38, CO[1]), (-.60, CO[1] + .03)] if not FAR else [(0, CO[0]), (.32, CO[0] + .34), (.38, CO[1]), (-.6, CO[1] + .03)], tint=LIME, caps=True)
        p = [N0 - 17.2 + 3.35 * i for i in range(6)] + [N0 + 4.0] + [N1 + .55 + 3.1 * i for i in range(10)]; p = [.2, *[x for x in p if .8 < x < TE - .9], TE - .2]; balustrade(t, 0, TE, .10, CO[1], TOP, p, .30, .235, LIME)
        for i, y in enumerate(p[1:-1]): near = min(abs(y - N0 - .75), abs(y - N1 - .55)) < .1 or i == 4; (near or not FAR) and urn(t, y, -.03, TOP, .62 if near else .50, LIME, not near)
    go(m, f)
def base(m):
    """Stone foot, arched doors, slots, the tall openings of the restaurant."""
    def f(t):
        e = [(N0, ARCH[0][0] - .86), (ARCH[0][0] + .86, N0 + 3.6), (N0 + 4.6, ARCH[1][0] - .86), (ARCH[1][0] + .86, N1 - .46)]; bar(t, 0, .04, N0 + 3.6, N0 + 4.6, FOOT, 17.05, tint=mul(LIME, .88)); bar(t, -.25, .10, HALL[0] - HALL[1] / 2, HALL[0] + HALL[1] / 2, FOOT, F_(HALL[0]) + .05, tint=mul(LIME, .82)); [bar(t, 0, .04, a, b, FOOT, 17.05, tint=mul(LIME, .88)) for a, b in e]
        x0, x1 = N1 - .02, GATE[0] - 1.05
        if FAR: face(t, .03, x0, x1, FOOT, DADO, tint=mul(LIME, .92))
        else: slab(t, rect((x0 + x1) / 2, x1 - x0, FOOT, DADO), [rect(c, 1.2, 17.88, 18.55) for c in SLOT if c < x1 - .7], 0, .05, 'stone', mul(LIME, .92), back=False); bar(t, 0, .075, x0, x1, DADO, DADO + .07, tint=LIME, b=.01); grooves(t, .052, x0, x1, (17.4,), (), mul(LIME, .6), .008, 1.45)
        for c in SLOT: FAR or reveal(t, rect(c, 1.2, 17.88, 18.55), -.12, LIME); glass(t, rect(c, 1.2, 17.88, 18.55), L(-.12, .04), (2, 1), .6); FAR or border(t, rect(c, 1.2, 17.88, 18.55), -.12, .04, .05, BLACK)
        for j, (c, w, zs) in enumerate([*ARCH, *RARCH]):
            z = F_(c) + .12; q = bow(c, w, z, zs); g = bow(c, w + .44, FOOT, zs)
            if FAR: pane(t, g, [], .015, 'stone', LIME); pane(t, q, [], .03, 'glass'); continue
            ring(t, q, g, 0, .06, **S); reveal(t, q, -.32, LIME); glass(t, q, -.32, (2, 1) if j < 2 else (1, 2), 1.3 if j < 2 else .6); border(t, q, -.32, .07, .08, SASH if j < 2 else (.16, .12, .08)); bar(t, -.32, -.22, c - w / 2, c + w / 2, zs - .06, zs + .04, 'paint', SASH if j < 2 else (.16, .12, .08)); leaves(t, c, w - .12, z + .02, zs - .05, -.32, SASH if j < 2 else (.16, .12, .08), (.45,), .07, .12, .35, .06)
            bar(t, .0, .10, c - .13, c + .13, zs + w / 2 - .03, zs + w / 2 + .30, tint=LIME, b=.01); bar(t, -.4, .16, c - w / 2, c + w / 2, FOOT, z + .005, tint=mul(LIME, .85))
        a, b = N0 + 3.67, N0 + 4.53
        if FAR: face(t, .03, a, b, 17.2, 18.75, 'glass')
        else: q = rect((a + b) / 2, .86, 17.2, 18.75); ring(t, q, rect((a + b) / 2, 1.06, 17.1, 18.85), 0, .06, **S); reveal(t, q, -.10, LIME); pane(t, q, [], -.10, 'paint', (.30, .27, .22)); [face(t, -.095, a + .08 + .40 * i, a + .40 + .40 * i, 17.4 + .55 * j, 17.85 + .55 * j, 'paint', (.62, .60, .55) if (i + j) % 2 else (.34, .12, .06)) for i in (0, 1) for j in (0, 1)]
        c, w, zs = GATE; z = F_(c) + .15; q = bow(c, w, z, zs)
        if FAR: pane(t, bow(c, w + .7, FOOT, zs), [], .02, 'stone', LIME); pane(t, q, [], .035, 'glass')
        else: ring(t, q, bow(c, w + .56, FOOT, zs), 0, .10, **S); reveal(t, q, -.35, LIME); glass(t, q, -.35, (2, 1), .8); border(t, q, -.35, .08, .09, (.10, .06, .035)); bar(t, -.35, -.22, c - w / 2, c + w / 2, 20.0, 20.16, 'paint', (.10, .06, .035)); leaves(t, c, w - .14, z, 20.0, -.35, (.10, .06, .035), (.35, .7), .10, .14, .8, .07); hoodmould(t, c, w + .9, 22.68, .24, .2, LIME); bar(t, -.4, .22, c - w / 2 - .2, c + w / 2 + .2, FOOT, z, tint=mul(LIME, .85))
        for c, w, z0, z1 in [*SHOP, (HALL[0], HALL[1], F_(HALL[0]) + .05, HALL[2])]:
            q = rect(c, w, z0, z1)
            if FAR: pane(t, rect(c, w + .3, z0, z1 + .15), [], .012, 'stone', LIME); pane(t, q, [], .03, 'glass')
            else: ring(t, q, rect(c, w + .30, z0 - .12, z1 + .15), 0, .05, **S); reveal(t, q, -.22, LIME); glass(t, q, -.22, (2, 1), 1.); border(t, q, -.22, .06, .08, (.10, .07, .05)); [bar(t, -.22, -.15, c + s * w / 6 - .025, c + s * w / 6 + .025, z0, z1, 'paint', (.10, .07, .05)) for s in (-1, 1)]; bar(t, -.22, -.15, c - w / 2, c + w / 2, z1 - .62, z1 - .55, 'paint', (.10, .07, .05))
        x0, x1 = GATE[0] + 1.0, TE; g = [(HALL[0] - HALL[1] / 2, HALL[0] + HALL[1] / 2)]; x = x0
        for p, q in [*g, (x1, x1)]: p - x > .05 and bar(t, 0, .045, x, p, FOOT, 19.3, tint=mul(LIME, .92)); x = q
    go(m, f)
def awnings(m):
    """Short dark awnings over the restaurant's openings (cloth without words)."""
    def f(t):
        for c, w in [(c, 1.9) for c, *_ in SHOP] + [(HALL[0], 2.4)]:
            a, b, z = c - w / 2, c + w / 2, 23.15; v = [(.02, a, z), (.02, b, z), (.75, b, z - .48), (.75, a, z - .48), (.75, b, z - .66), (.75, a, z - .66)]; C_ = (.022, .022, .024); t.add(v, [[0, 3, 2, 1], [3, 5, 4, 2]], 'matt', tint=C_); t.add([(o - .01 * (o > .1), y, h - .012) for o, y, h in v], [[0, 1, 2, 3], [3, 2, 4, 5]], 'matt', tint=mul(C_, .7)); [t.add([(.02, y + e, z - .01), (.74, y + e, z - .49), (.74, y + e, z - .65), (.02, y + e, z - .65)], [[0, 1, 2, 3][::k]], 'matt', tint=C_) for y, e, k in ((a, 0, -1), (a, .012, 1), (b, 0, 1), (b, -.012, -1))]
    go(m, f)
def balconies(m):
    def f(t):
        for z in (B[0], B[2]): slabs(t, *BAL, .82, z - .10, z + .22, LIME, [BAL[0] + .5 + (BAL[1] - BAL[0] - 1.) * i / 5 for i in range(6)], .55)
        if FAR: [m_.add([(.78, a, z + .22), (.78, b, z + .22), (.78, b, z + 1.12), (.78, a, z + 1.12)], [[0, 1, 2, 3]], 'paint', tint=mul(IRO, .75)) for m_ in (t,) for z in (B[0], B[2]) for a, b in (BAL,)]
    go(m, f)
def rails(m):
    if FAR: return
    def f(t):
        for z in (B[0], B[2]): panel(t, *BAL, z + .24, .90, .77, 1.25, IRO); [side(t, y, .0, .77, z + .24, .90, IRO, 1.25) for y in (BAL[0] + .02, BAL[1] - .02)]
        for kind, c, w, a, b, k, i in OP:
            if (french(i, k) and kind != 'n' or kind == 'n' and k) and not (kind == 'a' and i in DOORS and k in (1, 3)): panel(t, c - w / 2, c + w / 2, a + .02, .82, .03, 1.24, IRO)
    go(m, f)
def roof(m):
    """Low roof behind the balustrade, tiled dormers over the balcony bays, back wall along the neighbour."""
    P_, _, Q = LINE['f']; E = lambda o: [tuple(p + q * o) for p, q in zip(P_, Q)]; a, b = E(-.6), E(-2.5); z0, z1 = CO[1] + .03, 37.25; n = len(a); m.add([(*p, z0) for p in a] + [(*p, z1) for p in b], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'matt', tint=TILE); plate(m, b, z1, 'matt', mul(TILE, .9))
    c = np.array([-7.6, 21.]); top = 38.2; e = [(-3.2, 9.), (-3.2, 28.6), (-12.6, 19.2)]; m.add([*[(*p, z1) for p in e], (-5.6, 19.3, top)], [[0, 1, 3], [1, 2, 3], [2, 0, 3]], 'matt', tint=mul(TILE, .95))
    on(m, END, BACK, lambda t, n_: pane(t, rect(n_ / 2, n_, FOOT, z1), [], 0, 'plain', mul(YEL, .9)))
    def f(t):
        for i in range(2, 7):
            c, w, d, zt = A[i], 1.7, -.70, 39.05; h = rect(c, .85, 36.75, 38.0); front = [(c - w / 2, z0), (c + w / 2, z0), (c + w / 2, 38.2), (c, zt - .10), (c - w / 2, 38.2)]
            pane(t, front, [] if FAR else [h], d, 'plain', YEL); [t.add([(d, y, z0), (d, y, 38.2), (-3.6, y, 38.2), (-3.6, y, z0)], [[0, 1, 2, 3][::s]], 'plain', tint=YEL) for y, s in ((c + w / 2, -1), (c - w / 2, 1))]
            if FAR: pane(t, h, [], d + .02, 'glass')
            else: hole(t, h, d, d - .10, 'plain', YEL); glass(t, h, d - .10); border(t, h, d - .10, .06, .06, SASH); bar(t, d - .10, d - .04, c - .03, c + .03, 36.75, 38.0, 'paint', SASH)
            u, v_ = d + .28, w / 2 + .25; k = (zt - 38.2) / (w / 2); low = zt - v_ * k
            tiled(t, [(-3.9, c - v_, low), (u, c - v_, low), (u, c, zt), (-3.9, c, zt)], TILE, 9); tiled(t, [(u, c + v_, low), (-3.9, c + v_, low), (-3.9, c, zt), (u, c, zt)], TILE, 9)
            t.add([(u, c - v_, low - .09), (u, c, zt - .09), (u, c + v_, low - .09), (u, c + v_, low), (u, c, zt), (u, c - v_, low)], [[0, 1, 4, 5], [1, 2, 3, 4]], 'paint', tint=(.62, .60, .55)); t.add([(-3.6, c - v_, low - .02), (u, c - v_, low - .02), (u, c, zt - .02), (-3.6, c, zt - .02), (u, c + v_, low - .02), (-3.6, c + v_, low - .02)], [[3, 2, 1, 0], [5, 4, 2, 3]], 'paint', tint=(.45, .42, .36))
    go(m, f)
def things(m):
    """Black cable, rain pipe, coolers, street sign."""
    if FAR: return
    def f(t):
        tube(t, [(.06, y, 20.86 + .05 * math.sin(y * 1.7) - .02 * math.sin(y * 4.1)) for y in np.arange(N0 - 6, GATE[0] - 1.2, .7)], .022, 'paint', 4, tint=BLACK); tube(t, [(.09, N1 + .06, 15.6), (.09, N1 + .06, CO[0])], .05, 'paint', 7, tint=mul(YEL, .9)); tube(t, [(.09, N0 - 4.0, 15.6), (.09, N0 - 4.0, CO[0])], .05, 'paint', 7, tint=mul(YEL, .9))
        for c, z in ((A[1] + .75, 24.25), (A[2] + .75, 24.25), (R[1] + .9, 21.2), (R[1] + .9, 28.6)):
            bar(t, .10, .44, c - .42, c + .42, z, z + .62, 'paint', (.60, .60, .57), True, .02); bar(t, 0, .46, c - .36, c - .30, z - .06, z, 'paint', (.35, .35, .35), True); bar(t, 0, .46, c + .30, c + .36, z - .06, z, 'paint', (.35, .35, .35), True); t.add([(.442, c - .1 + .25 * math.cos(a), z + .31 + .25 * math.sin(a)) for a in np.arange(12) * PI / 6], [list(range(12))], 'paint', tint=(.10, .10, .10))
        bar(t, 0, .02, N1 + .30, N1 + .92, 21.02, 21.42, 'paint', (.66, .66, .62), b=.005)
    go(m, f)
def sign(m):
    """RIBADOURO, restaurante cervejaria: letters on two rails on the nose, once more on the avenue; number plates."""
    if FAR: return
    INK = (.20, .195, .185)
    def f(t):
        for c, w, z, o in ((N0 + 4.05, 3.75, 20.05, .16), (D + 8.2, 5.0, 19.98, .16)):
            [bar(t, o - .05, o - .02, c - w / 2, c + w / 2, z + a, z + a + .035, 'paint', mul(INK, .6), True) for a in (-.08, -.17)]
            for k in (0, 1): lettering(t, 'RIBADOURO', c, z, w * .97, o + .02 * k - .02, 'Times New Roman Bold.ttf', mul(INK, 1 if k else .45), 1.); lettering(t, 'restaurante   cervejaria', c, z - .42, w * .97, o + .02 * k - .02, 'Times New Roman Bold.ttf', mul(INK, 1 if k else .45), 1.)
        [bar(t, .0, .08, c + s * w * .4 - .02, c + s * w * .4 + .02, 19.55, 20.5, 'paint', mul(INK, .5)) for c, w in ((N0 + 4.05, 3.75), (D + 8.2, 5.)) for s in (-1, 0, 1)]
    go(m, f)
def stains(m):
    def f(t):
        for z in B: runs(t, .009, 0, TE, z, .75)
        runs(t, .009, 0, TE, CO[0], 1.0); runs(t, .045, N0, N1, 17.04, 1.0); runs(t, .055, N1, GATE[0] - 1.05, DADO, 1.2)
        for kind, c, w, a, b, k, i in OP: k in (0, 3) and a != FN[3][0] and runs(t, .013, c - w / 2 - .15, c + w / 2 + .15, a - .2, .9)
    go(m, f)

PARTS = dict(wall=[wall], frames=[frames], bands=[bands, balconies], base=[base], rails=[rails], roof=[roof], things=[things, awnings], runs=[stains]); FARPARTS = dict(far=[wall, frames, bands, balconies, base, roof, awnings]); BRANDS = dict(ribadouro=[sign])
CAMS = dict(front=((24., -20., 17.6), (-2., 8., 26.), 26), close=((4.5, -3.5, 17.6), (-2.0, 3.2, 19.8), 22), avenue=((18., 14., 18.4), (0, 17., 26.), 20), up=((8., -8., 17.6), (-2., 4., 28.), 22))
PHOTOS = dict(photo=(16.1065, -28.7226, 17.7248, .9232, .225, -.018, 1395.6664, 1920, 1080), photo2=(23.1991, -39.8956, 16.7463, .9967, .1883, .0085, 5660.9326, 1920, 2891)); BLOCKS = [(-20, -.2, 32.3, 55, 14, 39., (.42, .06, .05)), (-40, -17., -24., 3., 14, 29., (.55, .56, .48))]
EYES = ((9., -9., 17.6), (20., -20., 17.6), (3., 8., 18.2), (12., 14., 18.4), (15., 30., 18.9), (30., 5., 18.), (45., 10., 30.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(3.4, 32., 17.4, 37.))
