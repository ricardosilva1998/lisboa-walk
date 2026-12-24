# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Chafariz de São Paulo: round steps, four basins, lion masks, a gadrooned bowl and an obelisk with an armillary sphere. Sizes from photo 655 (44 pixels a metre at the steps, whose size the map gives: radius 3.9) and photo 610."""
from church import *
import street
WALLS, POSTS = [], []
LIOZ = (1.12, 1.08, 1.02); WETS = (.86, .76, .62); FZ = -6.62
def sq(m, prof, tint=LIOZ, mat='stone', cut=0.):
    """Square block along a profile [(half width, z)...] from bottom to top, corners cut by cut (share of the half width)."""
    ring = lambda h, z: [(h * a, h * b, z) for a, b in ([(1, -1 + cut), (1, 1 - cut), (1 - cut, 1), (-1 + cut, 1), (-1, 1 - cut), (-1, -1 + cut), (-1 + cut, -1), (1 - cut, -1)] if cut else [(1, -1), (1, 1), (-1, 1), (-1, -1)])]
    R = [ring(*p) for p in prof]
    for a, b in zip(R, R[1:]): strip(m, [*a, a[0]], [*b, b[0]], mat, tint=tint)
    m.add(R[-1], [list(range(len(R[-1])))], mat, tint=tint)
def basin(m):
    """One basin, looking out along +o: swelling front, lip, water."""
    half = lambda k: [(.95, -.88 * k), (1.55, -.88 * k), (1.80 * (.5 + .5 * k), -.70 * k), (1.95 * (.6 + .4 * k), -.55 * k), (1.95 * (.6 + .4 * k), .55 * k), (1.80 * (.5 + .5 * k), .70 * k), (1.55, .88 * k), (.95, .88 * k)]
    pr = [(1.04, .50), (1.04, .60), (.95, .66), (.98, .80), (1.03, .95), (.99, 1.08), (.93, 1.14), (1.04, 1.20), (1.05, 1.30), (.90, 1.31), (.88, 1.16)]
    R = [[(o, y, z) for o, y in half(k)] for k, z in pr]
    for a, b in zip(R, R[1:]): strip(m, a, b, 'stone', tint=WETS if a[0][2] < 1.1 else LIOZ)
    m.add([(o, y, 1.17) for o, y in half(.90)], [list(range(8))], 'dockwater')
def mask(m):
    """Lion's head in a wreath, its spout, and the plain disc below."""
    o, z = 1.02, 3.02
    Q.disc(m, o - .06, 0, z, [(.35, -.5), (.35, .02), (.31, .09), (.26, .09), (.23, .04), (.001, .04)], 28, 'plaster', LIOZ)      # round shield with an even rim, small leaves on it
    for a in np.arange(16) * math.tau / 16: Q.leaf(m, o + .02, .29 * math.cos(a), z + .29 * math.sin(a), math.degrees(a), .11, .10, .04, LIOZ)
    Q.ell(m, (o + .02, 0, z), (.13, .16, .20)); Q.ell(m, (o + .13, 0, z - .05), (.07, .08, .07)); Q.ell(m, (o + .15, 0, z + .02), (.035, .038, .07))
    for s in (-1, 1): Q.ell(m, (o + .11, s * .065, z + .055), (.035, .04, .024)); Q.ell(m, (o + .06, s * .12, z + .13), (.06, .055, .065))
    tube(m, [(o + .12, 0, z - .09), (o + .34, 0, z - .15)], .02, 'dark', 6); tube(m, [(o + .34, 0, z - .15), (o + .42, 0, z - .8), (o + .44, 0, 1.17)], .008, 'white', 4); Q.disc(m, .87, 0, 1.95, [(.16, -.02), (.16, .05), (.09, .09), (.001, .09)], 14, 'plaster', Q.OS)
def fountain(m):
    n = L(56, 20)
    lathe(m, [(3.92, -.4), (3.92, .13), (3.88, .17), (3.62, .17), (3.62, .30), (3.66, .31), (3.66, .33), (3.34, .34), (3.34, .46), (3.38, .47), (3.38, .50), (.9, .52)], (0, 0, 0), 'stone', n, (.92, .85, .74))
    for d in range(4): k = Mesh(); basin(k); FAR or mask(k); kit.out(m, k, (0, 0), 90 * d)
    sq(m, [(1.02, .45), (1.02, 1.32), (.98, 1.38), (.95, 1.42), (.88, 1.50), (.86, 1.55), (.86, 2.28), (.90, 2.34), (.98, 2.40), (1.04, 2.46), (1.04, 2.58), (1.0, 2.62)], WETS if False else LIOZ)
    t = np.linspace(0, 1, L(9, 3)); sq(m, [(1.0 - .46 * math.sin(a * math.pi / 2) ** .75, 2.62 + .95 * a) for a in t] + [(.54, 3.72), (.60, 3.76), (.64, 3.80), (.64, 3.88), (.56, 3.93)], cut=.22)
    sq(m, [(.50, 3.93)] + [(.50 + .46 * a ** 2.2, 3.93 + .62 * a) for a in t[1:]], cut=.22)
    ribs, k = 44, L(44 * 6, 16); prof = [(.84, 4.50), (.96, 4.53), (1.04, 4.60), (1.07, 4.70), (1.06, 4.80), (1.01, 4.90), (.90, 4.99), (.74, 5.05), (.62, 5.07)]; R = []
    t = np.linspace(0, math.tau, 2000); c = (abs(np.cos(t)) ** 5 + abs(np.sin(t)) ** 5) ** (-1 / 5); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(np.c_[c * np.cos(t), c * np.sin(t)], axis=0).T))]; w = np.interp(np.arange(k) / k * arc[-1], arc, t)      # ribs of equal width along the soft square
    for i, (r, z) in enumerate(prof):                                # gadroons: a soft square whose rim swells and dips
        s = r * (abs(np.cos(w)) ** 5 + abs(np.sin(w)) ** 5) ** (-1 / 5) * (1 + (0 if FAR else .11 * math.sin((i + .5) / len(prof) * math.pi) ** .5) * (np.abs(np.sin(np.arange(k) / k * ribs * math.pi)) ** .7 - .6)); R.append([(a * math.cos(q), a * math.sin(q), z) for a, q in zip(s, w)])
    for a, b in zip(R, R[1:]): strip(m, [*a, a[0]], [*b, b[0]], 'plaster', True, Q.OS)
    m.add(R[-1], [list(range(k))], 'plaster', tint=Q.OS); sq(m, [(.62, 5.0), (.62, 5.12), (.55, 5.16), (.55, 5.44), (.60, 5.48), (.64, 5.56), (.60, 5.62)])
    if not FAR:
        for d in range(4):
            k = Mesh(); [Q.leaf(k, .55, y, 5.17, 90, .27, .13, .05, LIOZ) for y in np.linspace(-.48, .48, 9)]; [Q.ell(k, (.60, y, 5.52), (.07, .052, .07)) for y in np.linspace(-.55, .55, 11)]; kit.out(m, k, (0, 0), 90 * d)
    sq(m, [(.48, 5.62), (.48, 5.84), (.52, 5.86), (.47, 6.72), (.42, 6.74), (.38, 6.78)]); sq(m, [(.345, 6.78), (.345, 6.86), (.33, 6.9), (.145, 9.55), (.17, 9.57), (.17, 9.62), (.15, 9.66), (.15, 9.80), (.22, 9.86), (.22, 10.0), (.1, 10.03)])
    tube(m, [(0, 0, 10.0), (0, 0, 10.2)], .03, 'iron', 6)
    for a in range(L(6, 2)): w = a * math.pi / L(6, 2); tube(m, [(.24 * math.cos(q) * math.cos(w), .24 * math.cos(q) * math.sin(w), 10.42 + .24 * math.sin(q)) for q in np.linspace(0, math.tau, L(19, 9))], .012, 'iron', 4)
    for h, r in ((-.1, .22), (0, .25), (.1, .22)): FAR or tube(m, [(r * math.cos(q), r * math.sin(q), 10.42 + h) for q in np.linspace(0, math.tau, 19)], .014, 'iron', 4)
def placed(m): k = Mesh(); fountain(k); d = np.subtract(B, A); kit.out(m, Mesh_up(k), street.FOUNTAIN, math.degrees(math.atan2(-d[0], d[1])))
def Mesh_up(k): k.v = [(o, y, z + FZ) for o, y, z in k.v]; return k
def pieces(b):
    b.piece('sao_paulo_fountain', placed, cell=1.2); x, y = street.FOUNTAIN; POSTS.append((x, y, 1.75, FZ, FZ + 5))
