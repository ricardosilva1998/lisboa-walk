# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of São Vicente de Fora, church and monastery. Frame: u along the church (front at -u, choir at +u), v to the north, z = project height; place and turn: PLACE.
Measured: plan, roofs, terrace and street from the laser scan (study.py), heights and window rhythm off photos (cam.py; the front: front_cam.py; monastery portal: photo sao-vicente-344, 139 pixels a metre); docs/city/sao-vicente.md. Kits: parts/carmo/kit.py, parts/alfama/church.py. --far gives the light version."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'carmo'), str(HERE.parent / 'alfama')]
import kit
from kit import FAR, L, Mesh, ball, box, lathe, skirt, pane, stand, plate, prism, run, tube
from church import rect, arched, bars, cross
PLACE = (1006., -205.6, -11.5)                                  # x, y, turn in degrees
W, WARM, PALE, GREY = (1, 1, 1), (1, .97, .92), (.97, .96, .94), (.80, .79, .77)
U0, U1, VS, VN = -46.5, 38.6, -15.0, 16.0                       # front, choir, south and north side of the church
FLOOR, ORDER, CORN, FLAT, TOP, PIN = 56.8, 71.6, 81.8, 82.8, 84.65, 88.1   # terrace, top of the cornice between the storeys, great cornice, roof, balustrade, pinnacles
EAVE, RIDGE, GALLERY = 74.1, 77.5, 68.9                          # monastery
BODY = [(U0, VS), (-37.4, VS), (-37.4, -8.7), (-7.6, -8.7), (-7.6, VS), (11.4, VS), (11.4, -8.7), (U1, -8.7), (U1, 8.9), (11.4, 8.9), (11.4, VN), (-7.6, VN), (-7.6, 8.9), (-37.4, 8.9), (-37.4, VN), (U0, VN)]

def wall(m, a, b, z0, z1, holes=(), mat='stone', tint=W, F=None):
    """A stretch of wall from a to b (left to right seen from outside) with openings: (kind, outline, depth, fill)."""
    w = math.dist(a, b); F = F or Mesh(); pane(F, rect(0, w, z0, z1), [h[0] for h in holes], 0, mat, tint)
    for line, depth, fill in holes:
        n = len(line); F.add([(0, *q) for q in line] + [(-depth, *q) for q in line], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'trim' if mat == 'stone' else mat, tint=GREY)
        if fill: pane(F, line, [], -depth, fill)
    stand(m, F, a, b)
def pilaster(F, c, w, z0, z1, d=.14, mat='trim', base=True):
    box(F, 0, d, c - w / 2, c + w / 2, z0, z1, mat)
    if base: box(F, 0, d + .07, c - w / 2 - .07, c + w / 2 + .07, z0, z0 + .45, mat); box(F, 0, d + .09, c - w / 2 - .09, c + w / 2 + .09, z1 - .32, z1, mat)
def gable(F, c, z, w, h, round_=False, mat='trim'):
    """Pediment over a window: pointed or a segment of a circle."""
    box(F, 0, .30, c - w / 2, c + w / 2, z, z + .16, mat); top = [(c - w / 2 + w * t, z + .16 + h * (1 - (2 * t - 1) ** 2)) for t in np.linspace(1, 0, L(13, 7))] if round_ else [(c + w / 2, z + .16), (c, z + .16 + h), (c - w / 2, z + .16)]
    prism(F, top, 0, .12, mat); up = [(y, zz + .15) for y, zz in top]; ring = [top[0], *up, *top[:0:-1]]; k = len(top)
    for i in range(k - 1): F.add([(0, *top[i]), (.32, *top[i]), (.32, *top[i + 1]), (0, *top[i + 1]), (0, *up[i]), (.32, *up[i]), (.32, *up[i + 1]), (0, *up[i + 1])], [[1, 5, 6, 2], [4, 7, 6, 5], [0, 1, 2, 3]], mat)
def surround(F, c, w, z0, z1, t=.24, d=.1, mat='trim'):
    if FAR: a, b = c - w / 2, c + w / 2; F.add([(d, a - t, z0), (d, a, z0), (d, a, z1), (d, b, z1), (d, b, z0), (d, b + t, z0), (d, b + t, z1 + t), (d, a - t, z1 + t)], [[0, 1, 2, 7], [7, 2, 3, 6], [3, 4, 5, 6]], mat); return
    box(F, 0, d, c - w / 2 - t, c - w / 2, z0, z1, mat); box(F, 0, d, c + w / 2, c + w / 2 + t, z0, z1, mat); box(F, 0, d, c - w / 2 - t, c + w / 2 + t, z1, z1 + t, mat)
SAINTS = []                                                      # (name, place along the front, foot): whole.py puts the figures of parts/statues in
def statue(F, name, y, z):
    """Block for a saint in a niche of the front, near version only."""
    if FAR: return
    SAINTS.append((name, y, z)); box(F, -.6, .05, y - .42, y + .42, z - .30, z + .01, 'trim')
def broken(walls, d, closed=False):
    """Plan line along walls [(a, b, [(y0, y1), ...])] that steps out by d in front of the pilasters; a group that reaches a corner turns with it."""
    P, n = [], len(walls); side = []
    for a, b, g in walls: w = math.dist(a, b); t = ((b[0] - a[0]) / w, (b[1] - a[1]) / w); side.append((np.array(a), np.array(t), np.array((t[1], -t[0])), w, g))
    for k, (a, t, o, w, g) in enumerate(side):
        first = bool(g) and g[0][0] < .2; prev = side[k - 1] if k or closed else None
        P.append(a + (o * d if first else 0) + (prev[2] * d if prev and prev[4] and prev[4][-1][1] > prev[3] - .2 and not (first and prev[2] @ o > .9) else 0))
        for y0, y1 in g:
            if y0 >= .2: P += [a + t * y0, a + t * y0 + o * d]
            if y1 <= w - .2: P += [a + t * y1 + o * d, a + t * y1]
        if k == n - 1 and not closed: P.append(a + t * w + (o * d if g and g[-1][1] > w - .2 else 0))
    return [tuple(q) for q in P]
def lattice(F, y0, y1, z0, z1, o, step=.24, r=.02, mat='lead'):
    """Diagonal leading in front of a pane."""
    if FAR: return
    w, h = y1 - y0, z1 - z0; k = step * 1.41
    for s_ in (1, -1):
        for c in np.arange(-h, w, k) + k / 2:
            t0, t1 = max(0., -c), min(h, w - c)
            if t1 - t0 < .05: continue
            p, q = (c + t0, t0), (c + t1, t1); p, q = [(y0 + a if s_ > 0 else y1 - a, z0 + b) for a, b in (p, q)]; e = [(o, p[0] - r, p[1]), (o, p[0] + r, p[1]), (o, q[0] + r, q[1]), (o, q[0] - r, q[1])]; F.add(e, [[0, 1, 2, 3]], mat)
def small_win(F, holes, c, z0, z1, w, grate=False, frame=.22):
    """Low window with a stone frame: leaded, or barred below."""
    holes.append((rect(c - w / 2, c + w / 2, z0, z1), .3, 'glass')); surround(F, c, w, z0, z1, frame, .05); box(F, 0, .05, c - w / 2 - frame, c + w / 2 + frame, z0 - frame, z0, 'trim')
    if FAR: return
    if grate: bars(F, c - w / 2, c + w / 2, z0, z1, -.08, max(3, round(w / .16)), max(2, round((z1 - z0) / .18)), r=.014)
    else: lattice(F, c - w / 2, c + w / 2, z0, z1, -.27, .16)
def niche(F, holes, name, c, w, z0, z1, h, gab, gw, kind, pil=None, ledge=None):
    """Shell niche with a saint, side strips, pediment (1 pointed, 2 round) and ledge."""
    holes.append((arched(c, w, z0, z1 - w / 2, z1, L(12, 6)), .62, 'niche')); name and statue(F, name, c, z0 + .02)
    if not FAR:
        for i in range(9): a0, a1 = [math.pi * j / 9 for j in (i, i + 1)]; R = w / 2 - .02; zc = z1 - w / 2; F.add([(-.60, c, zc), (-.05, c + R * math.cos(a0), zc + R * math.sin(a0)), (-.18, c + R * .97 * math.cos((a0 + a1) / 2), zc + R * .97 * math.sin((a0 + a1) / 2)), (-.05, c + R * math.cos(a1), zc + R * math.sin(a1))], [[0, 1, 2], [0, 2, 3]], 'trim')
    q = pil or .42; e = w / 2 + .10 + q / 2
    for s_ in (-1, 1): box(F, 0, .14, c + s_ * e - q / 2, c + s_ * e + q / 2, z0, gab - .02, 'trim'); box(F, 0, .20, c + s_ * e - q / 2 - .05, c + s_ * e + q / 2 + .05, z1 - w / 2 - .1, z1 - w / 2 + .06, 'trim')
    box(F, 0, .10, c - e, c + e, z1 + .12, gab - .02, 'trim'); gable(F, c, gab, gw, .27 * gw, kind == 2)
    if ledge: box(F, 0, .42, c - ledge / 2, c + ledge / 2, z0 - .16, z0 - .02, 'trim'); box(F, 0, .26, c - ledge / 2 + .1, c + ledge / 2 - .1, z0 - .30, z0 - .16, 'trim'); [box(F, 0, .24, c + s_ * e - .16, c + s_ * e + .16, z0 - .75, z0 - .30, 'trim') for s_ in (-1, 1)]
LOW = [(0, 70.1), (.06, 70.12), (.06, 70.3), (.03, 70.34), (.03, 70.82), (.14, 70.9), (.30, 71.05), (.52, 71.2), (.60, 71.24), (.60, 71.4), (.68, ORDER), (0, 71.66)] if not FAR else [(0, 70.1), (.08, 70.3), (.12, 70.9), (.6, 71.22), (.68, ORDER), (0, 71.66)]
PEDL = [(0, 71.6), (.04, 73.1), (.14, 73.2), (.16, 73.4), (0, 73.44)]
GREAT = [(0, 80.7), (.05, 80.72), (.05, 81.0), (.16, 81.08), (.30, 81.22), (.58, 81.45), (.66, 81.5), (.66, 81.68), (.74, CORN), (0, 81.86)] if not FAR else [(0, 80.7), (.12, 81.05), (.62, 81.45), (.74, CORN), (0, 81.86)]
def tall(F, c, w, z0, z1, d=.3, foot=.5, cap=.7):
    """Pilaster of the two great orders: base, shaft, moulded capital."""
    box(F, 0, d, c - w / 2, c + w / 2, z0, z1, 'trim'); box(F, 0, d + .08, c - w / 2 - .08, c + w / 2 + .08, z0, z0 + foot * .6, 'trim'); not FAR and box(F, 0, d + .04, c - w / 2 - .04, c + w / 2 + .04, z0 + foot * .6, z0 + foot, 'trim')
    box(F, 0, d + .14, c - w / 2 - .14, c + w / 2 + .14, z1 - cap * .45, z1, 'trim'); not FAR and box(F, 0, d + .07, c - w / 2 - .07, c + w / 2 + .07, z1 - cap * .68, z1 - cap * .45, 'trim'); not FAR and box(F, 0, d + .03, c - w / 2 - .03, c + w / 2 + .03, z1 - cap, z1 - cap * .88, 'trim')
def balustrade(m, a, b, z0=83.45, z1=TOP, gap=.33, mat='trim'):
    F = Mesh(); w = math.dist(a, b); kit.box(F, -.34, .0, 0, w, z1 - .2, z1, mat, back=True); kit.box(F, -.3, -.04, 0, w, z0, z0 + .14, mat, back=True); n = max(2, round(w / gap))
    for i in range(n):
        y = (i + .5) * w / n
        if FAR: F.add([(-.17, y - .085, z0 + .1), (-.17, y + .085, z0 + .1), (-.17, y + .085, z1 - .18), (-.17, y - .085, z1 - .18)], [[0, 1, 2, 3], [3, 2, 1, 0]], mat)
        else: h = z1 - z0 - .3; lathe(F, [(.075, 0), (.05, .06 * h), (.10, .3 * h), (.045, .62 * h), (.045, .82 * h), (.08, .9 * h), (.08, h)], (-.17, y, z0 + .12), mat, 8)
    stand(m, F, a, b)
def pinnacle(m, c, z, h, r=.42, mat='trim'):
    """Pedestal, ball, ringed needle."""
    kit.box(m, c[0] - r, c[0] + r, c[1] - r, c[1] + r, z, z + .29 * h, mat, back=not FAR); p = [(.62, .29), (.45, .32), (.40, .37), (.80, .43), (.92, .48), (.70, .54), (.38, .57), (.55, .60), (.42, .64), (.30, .84), (.36, .86), (.22, .92), (.0, 1.)]
    lathe(m, [(r * a, z + h * b) for a, b in (p if not FAR else [p[i] for i in (0, 4, 6, 12)])], (*c, 0), mat, L(12, 4))
def octagon(m, c, prof, mat, tint=W, cap=False):
    """Eight flat sides, one square to each axis: [(half width, z)...] from bottom to top."""
    k = len(prof); q = [(math.cos(a) / math.cos(math.pi / 8), math.sin(a) / math.cos(math.pi / 8)) for a in (np.arange(8) + .5) * math.pi / 4]
    m.add([(c[0] + r * x, c[1] + r * y, z) for r, z in prof for x, y in q], [[j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i] for j in range(k - 1) for i in range(8)] + ([[(k - 1) * 8 + i for i in range(8)]] if cap else []), mat, tint=tint)
def face(c, r, i):
    """Left and right end (seen from outside) of side i of an octagon."""
    q = [(c[0] + r / math.cos(math.pi / 8) * math.cos(a), c[1] + r / math.cos(math.pi / 8) * math.sin(a)) for a in ((i - .5) * math.pi / 4, (i + .5) * math.pi / 4)]; return q

# ---------------------------------------------------------------- church
AXIS, OFF = .5, (2.45, 7.25, 9.0, 13.1, 14.72)                # middle of the front; pilasters left and right of it
GROUPS = [(.02, 3.2), (5.65, 9.0), (12.35, 13.75)]; W_ = VN - VS; GROUPS += [(W_ - b, W_ - a) for a, b in GROUPS[::-1]]          # where the cornices of the front step out
SIDE = [(.02, 2.9), (6.2, 9.08)]                                # the same on the sides of a tower
CH = lambda w: (lambda n: [(max(.02, i * w / n - .75), min(w - .02, i * w / n + .75)) for i in range(n + 1)])(max(2, round(w / 9.9)))          # pairs of pilasters along the chapels in the north
def cornices(m):
    f, n = (U0, VN), (U0, VS); up = [((-37.4, VS), (-37.4, -8.7), []), ((-37.4, -8.7), (-7.6, -8.7), []), ((-7.6, -8.7), (-7.6, VS), []), ((-7.6, VS), (11.4, VS), []), ((11.4, VS), (11.4, -8.7), []), ((11.4, -8.7), (U1, -8.7), []), ((U1, -8.7), (U1, 8.9), []), ((U1, 8.9), (11.4, 8.9), []), ((11.4, 8.9), (11.4, VN), []), ((11.4, VN), (-7.6, VN), []), ((-7.6, VN), (-7.6, 8.9), []), ((-7.6, 8.9), (-37.4, 8.9), []), ((-37.4, 8.9), (-37.4, VN), [])]
    ring = [(n, (-37.4, VS), SIDE)] + up + [((-37.4, VN), f, SIDE), (f, n, GROUPS)]; skirt(m, broken(ring, .3 if not FAR else .25, True), GREAT, 'trim', closed=True)
    low = [((-7.6, VN), (-7.6, 15.4), []), ((-7.6, 15.4), (-37.4, 15.4), CH(29.8)), ((-37.4, 15.4), (-37.4, VN), []), ((-37.4, VN), f, SIDE), (f, n, GROUPS), (n, (-37.4, VS), SIDE)]; P = broken(low, .3); skirt(m, P, LOW, 'trim'); skirt(m, broken(low[3:], .3), PEDL, 'trim')
    skirt(m, broken([((E0, 15.4), (U1, 15.4), CH(E0 - U1)), ((U1, 15.4), (11.4, 15.4), CH(U1 - 11.4)), ((11.4, 15.4), (11.4, VN), []), ((11.4, VN), (-7.6, VN), [(.02, 1.8), (5.7, 7.2), (11.8, 13.3), (17.2, 18.98)])], .3), LOW, 'trim')
    skirt(m, BODY, [(.10, 81.8), (.10, 83.2), (.2, 83.28), (.2, 83.45), (-.45, 83.45)], 'stone', closed=True)
def front(m):
    a, b = (U0, VN), (U0, VS); y = lambda v: VN - v; F, up, lo = Mesh(), [], []
    for i, (v, kind, who) in enumerate(((AXIS + 4.85, 1, 'deacon'), (AXIS, 2, 'bishop'), (AXIS - 4.85, 1, 'martyr'))):         # doors, saints, windows
        c = y(v); lo.append((arched(c, 2.85, FLOOR, 61.6, 63.02, L(18, 8)), 1.1, None)); lo.append((rect(c - .45, c + .45, 69.0, 69.38), .3, 'glass')); surround(F, c, .9, 69.0, 69.38, .14, .05)
        niche(F, lo, who, c, 1.05, 64.85, 67.2, 2.0, 67.95, 3.0, kind, .5, 3.7)
        ring = [(c + 1.72 * math.cos(t), 61.6 + 1.72 * math.sin(t)) for t in np.linspace(0, math.pi, L(18, 8))]; inn = [(c + 1.42 * math.cos(t), 61.6 + 1.42 * math.sin(t)) for t in np.linspace(0, math.pi, L(18, 8))]
        for j in range(len(ring) - 1): F.add([(.08, *inn[j]), (.08, *ring[j]), (.08, *ring[j + 1]), (.08, *inn[j + 1]), (0, *ring[j]), (0, *ring[j + 1])], [[0, 1, 2, 3], [1, 4, 5, 2]], 'trim')
        for s_ in (-1, 1): box(F, 0, .16, c + s_ * 1.72 - .34, c + s_ * 1.72 + .30, 61.4, 61.62, 'trim'); box(F, 0, .10, c + s_ * 1.72 - .28, c + s_ * 1.72 + .26, 61.15, 61.4, 'trim')
        up.append((rect(c - .72, c + .72, 74.55, 78.15), .38, 'glass')); surround(F, c, 1.44, 74.55, 78.15, .26, .08); lattice(F, c - .72, c + .72, 74.55, 78.15, -.33, .30)
        up.append((rect(c - .65, c + .65, 73.55, 73.95), .3, 'glass'))
        for s_ in (-1, 1): q = c + s_ * 1.36; box(F, 0, .22, q - .33, q + .33, 74.5, 79.15, 'trim'); box(F, 0, .30, q - .42, q + .42, 78.75, 79.15, 'trim'); box(F, 0, .34, q - .42, q + .42, 74.28, 74.5, 'trim'); box(F, 0, .26, q - .34, q + .34, 73.5, 74.28, 'trim')
        box(F, 0, .22, c - 1.7, c + 1.7, 79.15, 79.5, 'trim'); gable(F, c, 79.5, 4.0, 1.05, kind == 1)
    for s_, low, high in ((1, 'anthony', 'founder'), (-1, 'priest', 'abbot')):                               # tower bays
        c = y(AXIS + s_ * 11.15); small_win(F, lo, c, 58.9, 59.95, 1.75, True); small_win(F, lo, c, 66.45, 67.5, 1.7); niche(F, lo, low, c, 1.25, 61.55, 64.3, 2.35, 64.85, 2.95, 2, .42, 2.6)
        niche(F, up, high, c, 1.35, 74.75, 78.3, 2.7, 79.65, 3.1, 1, .6); up.append((rect(c - .55, c + .55, 72.1, 72.6), .3, 'glass')); [box(F, 0, .26, c + e - .36, c + e + .36, 73.5, 74.5, 'trim') or box(F, 0, .36, c + e - .44, c + e + .44, 74.5, 74.72, 'trim') for e in (-1.08, 1.08)]
    for q, w0, w1 in zip(OFF, (1.2, 1.4, 1.4, 1.4, 1.35), (.95, 1.2, 1.2, 1.2, 1.3)):
        for s_ in (-1, 1): c = y(AXIS + s_ * q); tall(F, c, w0, FLOOR, 70.1); tall(F, c, w1, 73.42, 80.7, .3, .5, .6)
    for h, z0, z1 in ((lo, FLOOR, 71.), (up, 71., 81.2)): wall(m, a, b, z0, z1, h)
    if FAR: [pane(F, rect(y(AXIS + e) - 1.5, y(AXIS + e) + 1.5, FLOOR, 63.05), [], -1., 'dark') for e in (-4.85, 0, 4.85)]
    else:
        for e in (-4.85, 0, 4.85):                                                                  # wrought gates, the middle one open
            c = y(AXIS + e); z_ = lambda q: 61.6 + math.sqrt(max(0, 1.42 ** 2 - (q - c) ** 2)); [box(F, -.62, -.56, c - 1.42, c + 1.42, k, k + .07, 'iron') for k in (61.0, 61.55)]; [tube(F, [(-.59, c + .28 * math.cos(t), 61.62 + .28 * math.sin(t)), (-.59, c + 1.41 * math.cos(t), 61.62 + 1.41 * math.sin(t))], .012, 'iron', 4) for t in np.linspace(.08, math.pi - .08, 21)]; prism(F, [(c + .17 * math.cos(t), 62.05 + .20 * math.sin(t)) for t in np.linspace(0, math.tau, 14, endpoint=False)], -.6, -.52, 'white')
            for s_ in (-1, 1):
                G = Mesh(); [tube(G, [(0, .06 + k * 1.30 / 10, 0), (0, .06 + k * 1.30 / 10, 4.18)], .013, 'iron', 5) for k in range(11)]; [box(G, -.025, .025, 0, 1.40, k, k + .06, 'iron') for k in (.05, .95, 2.4, 4.14)]; [tube(G, [(0, .125 + k * .13 + .055 * math.sin(t), .5 + .2 * math.cos(t) + dz) for t in np.linspace(0, math.tau, 9)], .008, 'iron', 4) for k in range(10) for dz in (0, 3.2)]
                t = math.radians(100 if e == 0 else 0); G.v = [(-.59 + x - yy * math.sin(t), c - s_ * (1.41 - yy * math.cos(t)), FLOOR + .03 + zz) for x, yy, zz in G.v]
                if s_ < 0: G.f = [f[::-1] for f in G.f]
                F.join(G)
        porch(m)
    stand(m, F, a, b)
def porch(m):
    """Entrance hall behind the three doors: floor, walls, three inner doors."""
    u0, u1, v0, v1 = U0 + 1.1, U0 + 5.2, AXIS - 7.2, AXIS + 7.2; D = (.62, .60, .57); F, holes = Mesh(), []
    for e in (-4.85, 0, 4.85): c = v1 - (AXIS + e); holes.append((rect(c - 1.05, c + 1.05, FLOOR, 60.9), .35, 'wood')); surround(F, c, 2.1, FLOOR, 60.9, .3, .1); box(F, 0, .3, c - 1.5, c + 1.5, 61.2, 61.45, 'trim'); [kit.panel(F, -.34, c - .95 + i * 1.0, c - .05 + i * 1.0, FLOOR + .2 + k * 1.3, FLOOR + 1.35 + k * 1.3, .05, 'wood') for i in (0, 1) for k in (0, 1, 2)]
    wall(m, (u1, v1), (u1, v0), FLOOR, 64.4, holes, 'plaster', D); stand(m, F, (u1, v1), (u1, v0)); wall(m, (u1, v0), (u0, v0), FLOOR, 64.4, [], 'plaster', D); wall(m, (u0, v1), (u1, v1), FLOOR, 64.4, [], 'plaster', D)
    wall(m, (u0, v0), (u0, v1), FLOOR, 64.4, [(arched(c - v0, 2.85, FLOOR, 61.6, 63.02, 18), .0, None) for c in (AXIS - 4.85, AXIS, AXIS + 4.85)], 'plaster', D); plate(m, [(u0 - 1.2, v0), (u1, v0), (u1, v1), (u0 - 1.2, v1)], FLOOR + .01, 'paving'); m.add([(u0, v0, 64.4), (u1, v0, 64.4), (u1, v1, 64.4), (u0, v1, 64.4)], [[3, 2, 1, 0]], 'plaster', tint=D)
def bays(m, a, b):
    """North side along the street: plaster between pairs of pilasters, an oval window high up, a small one below (photo panteao-118)."""
    w = math.dist(a, b); F, holes = Mesh(), []; G = CH(w)
    for y0, y1 in G: tall(F, y0 + .36, .68, FLOOR, 70.1, .28); tall(F, y1 - .36, .68, FLOOR, 70.1, .28)
    for (_, p), (q, _) in zip(G, G[1:]):
        c = (p + q) / 2; oval = [(c + .62 * math.cos(t), 67.2 + .95 * math.sin(t)) for t in np.linspace(0, math.tau, L(22, 10), endpoint=False)]; rim = [(c + (y - c) * 1.35, 67.2 + (z - 67.2) * 1.24) for y, z in oval]; holes.append((oval, .45, 'glass')); n = len(oval); F.add([(.07, *e) for e in oval] + [(.07, *e) for e in rim] + [(0, *e) for e in rim], [f for i in range(n) for f in ([i, n + i, n + (i + 1) % n, (i + 1) % n], [n + i, 2 * n + i, 2 * n + (i + 1) % n, n + (i + 1) % n])], 'trim')
        small_win(F, holes, c + 1.6, 60.2, 61.2, .75, True, .18)
    wall(m, a, b, FLOOR, 71., holes, 'plaster', PALE); foot(m, a, b, G); stand(m, F, a, b); wall(m, a, b, 71., 72.9, [], 'plaster', PALE)
def flank(m, a, b, z0, z1=80.75, pils=(), wins=(), mat='stone'):
    F = Mesh(); wall(m, a, b, z0, z1, [(rect(c - .6, c + .6, 77.1, 79.3), .4, 'glass') for c in wins], mat)
    for c, w in pils: pilaster(F, c, w, z0, 80.7, .22)
    for c in wins: surround(F, c, 1.2, 77.1, 79.3, .2)
    stand(m, F, a, b)
def nave(m):
    pair = lambda *c: [(q + s * .72, .85) for q in c for s in (-1, 1)]
    for s, v, side in ((-1, -8.7, VS), (1, 8.9, VN)):
        def st(u0, u1, z0, pil, win):                                                               # a stretch along u, seen from its side
            a, b = ((u0, v), (u1, v)) if s < 0 else ((u1, v), (u0, v)); f = lambda u: u - u0 if s < 0 else u1 - u; flank(m, a, b, z0, pils=[(f(u), w) for u, w in pil], wins=[f(u) for u in win])
        st(-37.4, -7.6, 71., pair(-27.8, -17.5), (-32.6, -22.7, -12.6)); st(11.4, U1, 71., pair(22., 32.), (16.7, 27., 35.6))
        a, b = ((-7.6, side), (11.4, side)) if s < 0 else ((11.4, side), (-7.6, side)); g = lambda u: u + 7.6 if s < 0 else 11.4 - u
        flank(m, a, b, 60. if s < 0 else FLOOR, pils=[(g(u), .9) for u in (-7.1, -5.9, -.9, 4.7, 9.7, 10.9)], wins=(g(1.9),)); s > 0 and foot(m, a, b, [(.02, 1.8), (5.7, 7.2), (11.8, 13.3), (17.2, 18.98)])
        for u, o in ((-7.6, -1), (11.4, 1)): q = ((u, v), (u, side)) if o * s > 0 else ((u, side), (u, v)); flank(m, *q, 60. if s < 0 else 54.)
        for t, o in ((-37.4, 1),): q = ((t, side), (t, v)) if s < 0 else ((t, v), (t, side)); flank(m, *q, 60.)
        # chapels along the nave
        for u0, u1 in ((-37.4, -7.6), (11.4, U1)):
            y0, z0 = (-14.7, GALLERY) if s < 0 else (15.4, FLOOR); a, b = ((u0, y0), (u1, y0)) if s < 0 else ((u1, y0), (u0, y0)); w = u1 - u0; F, holes = Mesh(), []
            if s < 0:
                n = round(w / 5); wall(m, a, b, z0, 73., [], 'stone'); [box(F, 0, .3, min(w - 1, i * w / n), min(w, i * w / n + 1), z0, 72.6, 'trim') for i in range(n + 1)]; run(F, [(0, 72.3), (.35, 72.6), (.4, 73.), (0, 73.05)], 0, w, 'trim', step=99); stand(m, F, a, b)
            else: bays(m, a, b)
            q = [(u0, min(y0, v)), (u1, min(y0, v)), (u1, max(y0, v)), (u0, max(y0, v))]; plate(m, q, 72.8, 'roof')
    wall(m, (U1, -8.7), (U1, 8.9), 57.2, 80.75)
def tower_side(m, a, b, z0, niche_=True):
    F = Mesh(); w = math.dist(a, b); up, lo = [], []; c = w / 2
    if niche_: niche(F, up, None, c, 1.35, 74.75, 78.3, 2.7, 79.65, 3.1, 1, .6); [box(F, 0, .26, c + e - .36, c + e + .36, 73.5, 74.5, 'trim') or box(F, 0, .36, c + e - .44, c + e + .44, 74.5, 74.72, 'trim') for e in (-1.08, 1.08)]
    for q, k in ((.78, 1.3), (2.35, 1.15), (w - 2.35, 1.15), (w - .78, 1.3)): tall(F, q, k, 73.42, 80.7, .3, .5, .6); z0 < 60 and tall(F, q, k + .1, FLOOR, 70.1)
    if z0 < 60: small_win(F, lo, c, 66.45, 67.5, 1.7); small_win(F, lo, c, 61., 62., 1.4, True); wall(m, a, b, z0, 71., lo); foot(m, a, b, [(.1, 3.1), (w - 3.1, w - .1)])
    else: wall(m, a, b, z0, 71.)
    wall(m, a, b, 71., 81.2, up); stand(m, F, a, b)
def foot(m, a, b, groups, z0=52.6):
    """Tall moulded base along the street in the north, up to the level of the church floor; it steps out under the pilasters (photo panteao-118)."""
    G = lambda e: broken([(a, b, [(max(.02, y0 - e), min(math.dist(a, b) - .02, y1 + e)) for y0, y1 in groups])], .42)
    skirt(m, G(.12), [(.34, z0), (.34, 54.55), (.28, 54.62), (.30, 54.75), (.24, 54.86), (.14, 54.95), (.12, 55.05), (.12, 56.2), (.2, 56.3), (.42, 56.52), (.46, 56.55), (.46, 56.7), (0, 56.86)] if not FAR else [(.34, z0), (.34, 54.6), (.12, 55.), (.12, 56.2), (.46, 56.55), (0, 56.86)], 'trim')
def base(m):
    """Closed stone behind the moulded foot in the north, where the plan steps in and out, and under the monastery's west end, where the garden lies five metres lower."""
    skirt(m, [(U1, 15.3), (11.4, 15.3), (11.4, 15.9), (-7.6, 15.9), (-7.6, 15.3), (-37.4, 15.3), (-37.4, 15.9), (U0 + .1, 15.9), (U0 + .1, 9.)], [(0, 52.4), (0, 56.85)], 'trim')
    skirt(m, [(G0, VS), (G0, S0), (G0 + 8, S0)], [(.17, 47.4), (.17, 53.), (0, 53.02)], 'trim')
def towers(m):
    for s in (-1, 1):
        v0, v1 = (VS, -5.9) if s < 0 else (6.9, VN); c = (-41.95, (v0 + v1) / 2); sq = [(U0, v0), (-37.4, v0), (-37.4, v1), (U0, v1)]
        tower_side(m, *((sq[0], sq[1]) if s < 0 else (sq[2], sq[3])), 56.8 if s > 0 else GALLERY - .7)
        for i in range(4):
            a, b = sq[i], sq[(i + 1) % 4]; w = math.dist(a, b); k = w / 2; F = Mesh(); h = arched(k, 1.95, 85.1, 88.0, 89.0, L(14, 8)); z0 = 83.05
            pane(F, rect(0, w, z0 - 1.2, 89.7), [h], 0, 'stone'); n = len(h); F.add([(0, *q) for q in h] + [(-.95, *q) for q in h], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'trim', tint=GREY)
            for y, q in ((.5, .95), (2.05, .7), (w - 2.05, .7), (w - .5, .95)): pilaster(F, y, q, z0 + .1, 89.6)
            for y in (k - 1.6, k + 1.6): box(F, 0, .1, y - .62, y + .62, 87.65, 87.9, 'trim')
            surround(F, k, 1.95, 85.1, 87.7, .2, .07); kit.box(F, -.5, -.3, k - .97, k + .97, 86.1, 86.25, 'trim', back=True); [kit.box(F, -.46, -.34, k - .97 + (j + .5) * 1.94 / 6 - .06, k - .97 + (j + .5) * 1.94 / 6 + .06, 85.1, 86.1, 'trim', back=True) for j in range(6)]; stand(m, F, a, b)
            balustrade(m, a, b, 90.45, 91.7)
        skirt(m, sq, [(.0, 82.9), (.12, 82.95), (.12, 83.15), (0, 83.2)], 'trim', closed=True); skirt(m, sq, [(0, 89.5), (.1, 89.55), (.1, 89.9), (.5, 90.2), (.56, 90.4), (-.4, 90.46)], 'trim', closed=True); plate(m, sq, 90.42, 'trim')
        inner = [(c[0] + x * 3.55, c[1] + y * 3.55) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; plate(m, inner, 84.9, 'trim', GREY)     # belfry floor, bell, its ceiling
        plate(m, sq, 89.6, 'dark'); m.f[-1:] = [m.f[-1][::-1]]; lathe(m, [(.95, 86.6), (.78, 86.9), (.6, 87.6), (.5, 88.2), (.25, 88.45), (.06, 88.5), (.06, 89.6)], (*c, 0), 'bronze', L(16, 8)); 
        for x in (-1, 1):
            for y in (-1, 1): [pinnacle(m, (c[0] + x * p, c[1] + y * q), 91.55, 2.3, .26) for p, q in ((4.2, 4.2), (4.2, 2.75), (2.75, 4.2))]
        octagon(m, c, [(3.15, 90.4), (3.15, 92.2), (3.28, 92.25), (3.28, 92.45), (3.05, 92.5)] + [(1.68 + 1.37 * math.cos(t) ** .9, 92.5 + 3.4 * math.sin(t)) for t in np.linspace(0, math.pi / 2, L(12, 6))[1:-1]] + [(1.66, 95.9)], 'dome', WARM)
        octagon(m, c, [(1.95, 95.9), (1.95, 96.15), (1.72, 96.3), (1.58, 97.2), (1.50, 99.55), (1.72, 99.8), (1.78, 99.98), (1.55, 100.), (1.5, 100.75), (1.62, 100.85), (1.62, 100.95), (.95, 101.05), (.55, 101.5), (.30, 101.62)], 'trim')
        for i in range(8):
            a, b = face(c, 1.56, i); F = Mesh(); w = math.dist(a, b); r = arched(w / 2, .62, 97.15, 98.6, 98.95, L(8, 4)); pane(F, r, [], .06, 'dark'); pane(F, rect(w / 2 - .3, w / 2 + .3, 96.4, 96.95), [], .14, 'dark'); stand(m, F, a, b)
            x, y = a[0] - c[0], a[1] - c[1]; q = math.hypot(x, y); f = lambda r_: (c[0] + x / q * r_, c[1] + y / q * r_)      # rib on every corner, little needle above
            F = Mesh(); kit.box(F, 1.55, 2.12, -.13, .13, 95.95, 96.9, 'trim'); kit.box(F, 1.55, 1.84, -.11, .11, 96.9, 99.7, 'trim'); m.join(kit.out(Mesh(), F, c, math.degrees(math.atan2(y, x)))); pinnacle(m, f(1.72), 99.95, 1.75, .13)
        lathe(m, [(.30, 101.5), (.22, 101.62), (.40, 101.85), (.48, 102.12), (.40, 102.4), (.2, 102.6), (.14, 102.75), (.06, 103.9)], (*c, 0), 'trim', L(14, 6)); cross(m, c, 103.8, 1.5, .8, r=L(.035, .06))
def roofs(m):
    wall(m, (U0, VS), (-45.5, VS), 52.6, GALLERY)                    # the front stands half a metre before the monastery's wall: its open side showed the sky
    P = lambda q, z: plate(m, q, z, 'terrace'); P([(-37.4, -8.7), (-7.6, -8.7), (-7.6, 8.9), (-37.4, 8.9)], FLAT); P([(U0, -5.9), (-37.4, -5.9), (-37.4, 6.9), (U0, 6.9)], FLAT); P([(-7.6, VS), (11.4, VS), (11.4, VN), (-7.6, VN)], 82.5); P([(11.4, -8.7), (U1, -8.7), (U1, 8.9), (11.4, 8.9)], FLAT)
    pins = [(-27.8, 1), (-17.5, 1), (22., 1), (32., 1)]
    for s, v, side in ((-1, -8.7, VS), (1, 8.9, VN)):
        o = -s * .2; run_ = lambda u0, u1, v_: balustrade(m, *(((u0, v_), (u1, v_)) if s < 0 else ((u1, v_), (u0, v_))))
        for u0, u1 in ((-37.4, -28.9), (-26.7, -18.6), (-16.4, -7.6), (11.4, 20.9), (23.1, 30.9), (33.1, 37.8)): run_(u0, u1, v)
        for u0, u1 in ((-5.4, -1.4), (-.4, 4.2), (5.2, 9.2)): run_(u0, u1, side)
        for u in [q + d for q, _ in pins for d in (-.72, .72)] + [U1 - .45]: pinnacle(m, (u, v + o * 1.2), 83.3, PIN - 83.3)
        for u in (-7.1, -5.9, -.9, 4.7, 9.7, 10.9): pinnacle(m, (u, side + o * 2), 83.3, PIN - 83.3)
        for u, f in ((-7.6, -1), (11.4, 1)): q = ((u, v), (u, side)) if f * s > 0 else ((u, side), (u, v)); balustrade(m, *q); pinnacle(m, (u - f * .4, v + s * 1.), 83.3, PIN - 83.3)
    for v0, v1 in ((-5.9, -2.7), (-1.7, 2.5), (3.5, 6.9)): balustrade(m, (U0, v1), (U0, v0))
    for v in (-2.2, 3.): pinnacle(m, (U0 + .4, v), 83.3, 4.6)
    balustrade(m, (U1, -8.7), (U1, 8.9)); [pinnacle(m, (U1 - .4, v), 83.3, PIN - 83.3) for v in (-2.6, 2.8)]
def crossing(m):
    c = (2.1, .4); K = [(-2.7, -10.6), (6.5, -10.6), (12.9, -4.3), (12.9, 4.7), (6.5, 11.1), (-2.7, 11.1), (-8.9, 4.7), (-8.9, -4.2)]; S = lambda k, z: [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k, z) for x, y in K]; skirt(m, K, [(0, 82.4), (0, 84.2), (.4, 84.35), (.4, 84.5)], 'plaster', PALE, True)
    for (k0, z0), (k1, z1) in (((1.07, 84.5), (.53, 86.8)), ((.53, 86.8), (.03, 91.9))):
        a, b = S(k0, z0), S(k1, z1)
        for i in range(8): m.add([a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]], [[0, 1, 2, 3]], 'tile')
    lathe(m, [(.45, 91.7), (.3, 92.), (.2, 92.2), (.42, 92.6), (.3, 92.95), (0, 93.6)], (*c, 0), 'trim', L(10, 5))
    for i in (1, 3, 5, 7):                                                                          # dormers
        a = math.radians(-90 + 45 * i); F = Mesh(); kit.box(F, 2.6, 4.9, -.8, .8, 87., 89., 'roofdark'); pane(F, rect(-.6, .6, 87.5, 88.8), [], 4.93, 'glass'); kit.box(F, 2.4, 5.1, -.95, .95, 89., 89.12, 'tile', back=True); m.join(kit.out(Mesh(), F, c, math.degrees(a)))

# ---------------------------------------------------------------- monastery
def slope(m, *p, mat='tile'): m.add(list(p), [list(range(len(p)))], mat)
def big_window(F, c, z0, w=1.75, h=3.5, balcony=True):
    surround(F, c, w, z0, z0 + h, .3, .1); box(F, 0, .22, c - w / 2 - .5, c + w / 2 + .5, z0 + h + .75, z0 + h + .95, 'trim'); box(F, 0, .12, c - w / 2 - .3, c + w / 2 + .3, z0 + h + .3, z0 + h + .75, 'trim')
    if balcony:
        kit.box(F, 0, .75, c - 1.6, c + 1.6, z0 - .2, z0, 'trim', back=True)
        if FAR: F.add([(.7, c - 1.55, z0), (.7, c + 1.55, z0), (.7, c + 1.55, z0 + .95), (.7, c - 1.55, z0 + .95)], [[0, 1, 2, 3]], 'railing')
        else: bars(F, c - 1.55, c + 1.55, z0 + .08, z0 + 1., .7, 24, 0, r=.011); [box(F, .67, .73, c - 1.57, c + 1.57, z, z + .035, 'iron') for z in (z0 + .06, z0 + .98)]
def sashes(F, c, w, z0, z1, o, cols, rows, mat='white', s=.055):
    if w > 1.4: [box(F, o - .02, o + .10, y - .05, y + .05, z0, z1, 'red') for y in (c - w / 2 + .05, c + w / 2 - .05)]; box(F, o - .02, o + .10, c - w / 2, c + w / 2, z1 - .09, z1, 'red')
    if not FAR: [box(F, o, o + .05, c - w / 2 + i * w / cols - s / 2, c - w / 2 + i * w / cols + s / 2, z0, z1, mat) for i in range(cols + 1)]; [box(F, o, o + .05, c - w / 2, c + w / 2, z0 + i * (z1 - z0) / rows - s / 2, z0 + i * (z1 - z0) / rows + s / 2, mat) for i in range(rows + 1)]
VASE = [(.20, 0), (.20, .06), (.13, .10), (.33, .30), (.36, .42), (.30, .56), (.16, .64), (.15, .72), (.28, .74), (.28, .84), (.17, .88), (.24, 1.05), (.25, 1.18), (.17, 1.32), (.10, 1.40), (.08, 1.72), (.15, 1.74), (.15, 1.80), (.08, 1.84), (.15, 1.95), (.15, 2.05), (.05, 2.15), (0, 2.16)]
def volute(F, c, z, r0, s_, o=.22, turns=1.6, t0=0., mat='trim', r=.075):
    """Stone scroll lying on the wall, s_: side it turns to."""
    n = L(26, 9); a = np.linspace(0, math.tau * turns, n); q = r0 * (1 - .8 * a / a[-1]); tube(F, [(o, c + s_ * k * math.cos(t0 + t), z + k * math.sin(t0 + t)) for k, t in zip(q, a)], [r * (1 - .45 * i / n) for i in range(n)], mat, L(6, 4), True)
def ribbon(F, A, B, o, s_, mat='trim'):
    """Flat piece of carved stone, o thick, between two edges (A inside, B outside); s_ -1: mirrored."""
    n = len(A); v = [(k, *q) for k in (o, 0) for q in (*A, *B)]; f = []
    for i in range(n - 1): a, b = i, i + 1; f += [[a, a + n, b + n, b], [a + n, a + 3 * n, b + 3 * n, b + n], [b, b + 2 * n, a + 2 * n, a]]
    F.add(v, [q[::s_] for q in f] + [q[::s_] for q in ([0, 2 * n, 3 * n, n], [2 * n - 1, 4 * n - 1, 3 * n - 1, n - 1])], mat)
def scrolls(F, c, s_):
    """Carved frame of the balcony window over the gate, one side (photo 344): a flat slab with a big scroll below and a small one above, then a broken gable curling inwards."""
    y = lambda k: c + s_ * k; k = L(11, 3); t = np.linspace(-1.1, 1.75, k); u = np.linspace(-.9, 1.5, L(7, 2))
    out = [(1.90, 63.86), (1.90, 64.34)] + [(1.52 + .46 * math.cos(a), 64.80 + .46 * math.sin(a)) for a in t] + [(1.30, 65.55)] + [(1.32 + .19 * math.cos(a), 65.95 + .19 * math.sin(a)) for a in u] + [(1.20, 66.44)]
    ribbon(F, [(y(1.10), z) for _, z in out], [(y(q), z) for q, z in out], .20, s_)
    e = np.linspace(-.12, 1.62, L(13, 3)); ribbon(F, [(y(1.08 + .42 * math.cos(a)), 66.72 + .66 * math.sin(a)) for a in e], [(y(1.08 + .70 * math.cos(a)), 66.72 + 1.02 * math.sin(a)) for a in e], .34, s_)
    if FAR: return
    e = np.linspace(-math.pi / 2, math.pi / 2, 9); ribbon(F, [(y(1.10 - .30 * math.cos(a)), 67.26 + .30 * math.sin(a)) for a in e], [(y(1.10 + .30 * math.cos(a)), 67.26 + .30 * math.sin(a)) for a in e], .38, s_)
    volute(F, y(1.52), 64.80, .39, s_, .20, 1.9, r=.05); volute(F, y(1.32), 65.95, .14, s_, .20, 1.3, r=.035); volute(F, y(1.10), 67.26, .25, -s_, .38, 1.7, t0=math.pi / 2, r=.045); tube(F, [(.34, y(1.08 + .56 * math.cos(a)), 66.72 + .84 * math.sin(a)) for a in np.linspace(0, 1.5, 9)], .05, 'trim', 6, True)
def portal(F, holes, c):
    """Gate of the monastery: fluted pilasters, consoles, heavy ledge with vases, balcony window and the arms between scrolls (photo 344)."""
    holes.append((arched(c, 3.3, FLOOR, 60.35, 62.0, L(20, 8)), 1.4, None)); box(F, 0, .10, c - 3.4, c + 3.4, 62.25, 62.6, 'trim'); G = Mesh()
    ring = [[(c + k * math.cos(t), 60.35 + k * math.sin(t)) for t in np.linspace(0, math.pi, L(20, 8))] for k in (1.65, 1.98)]
    for j in range(len(ring[0]) - 1): F.add([(.14, *ring[0][j]), (.14, *ring[1][j]), (.14, *ring[1][j + 1]), (.14, *ring[0][j + 1]), (0, *ring[0][j]), (0, *ring[0][j + 1])], [[0, 1, 2, 3], [4, 0, 3, 5]], 'trim')
    for s_ in (-1, 1):
        box(F, 0, .12, c + s_ * 2.55 - .88, c + s_ * 2.55 + .88, FLOOR, 62.6, 'trim'); box(F, 0, .42, c + s_ * 2.55 - .98, c + s_ * 2.55 + .98, FLOOR, FLOOR + .18, 'trim')
        for q in (2.24, 2.94):
            y = c + s_ * q; box(F, 0, .30, y - .26, y + .26, FLOOR + .18, 60.15, 'trim'); box(F, 0, .40, y - .34, y + .34, 60.15, 60.36, 'trim')
            if not FAR:
                [box(F, .30, .325, y - .19 + k * .095 - .022, y - .19 + k * .095 + .022, FLOOR + .5, 59.85, 'trim') for k in range(5)]
                for k in range(5): z = 60.42 + k * .15; prism(F, [(y - .2, z), (y + .2, z), (y + .24, z + .09), (y, z + .16), (y - .24, z + .09)], .1, .20 + .035 * k, 'trim')
                [lathe(F, [(.05, 0), (.05, .42)], (.42, y - .2 + k * .1, 61.2), 'trim', 6) for k in range(5)]; box(F, 0, .42, y - .25, y + .25, 61.18, 61.66, 'trim'); box(F, 0, .30, y - .24, y + .24, 61.66, 62.1, 'trim'); [volute(F, y + e * .17, 62.0, .11, e, .36, 1.4, r=.03) for e in (-1, 1)]; box(F, 0, .44, y - .30, y + .30, 62.12, 62.25, 'trim'); [box(F, .34, .38, y - .17 + k * .115 - .035, y - .17 + k * .115 + .035, 62.66, 63.0, 'trim') for k in range(4)]
            else: box(F, 0, .36, y - .25, y + .25, 60.36, 62.25, 'trim')
            box(F, 0, .34, y - .25, y + .25, 62.6, 63.1, 'trim'); box(F, .0, .62, y - .24, y + .24, 63.8, 64.25, 'trim'); lathe(F, [(a * 1.0, 64.25 + b * 1.04) for a, b in (VASE if not FAR else VASE[::3])], (.38, y, 0), 'trim', L(12, 5))
        run(F, [(.12, 63.08), (.40, 63.12), (.50, 63.3), (.78, 63.45), (.82, 63.7), (.92, 63.82), (0, 63.84)], c + (s_ * 2.62) - 1.28, c + (s_ * 2.62) + 1.28, 'trim', step=99); box(F, 0, .70, c + s_ * 2.62 - 1.2, c + s_ * 2.62 + 1.2, 63.10, 63.80, 'trim')
        volute(F, c + s_ * 3.72, 64.3, .30, s_, .2); scrolls(F, c, s_)
    run(F, [(0, 63.1), (.2, 63.12), (.3, 63.4), (.46, 63.5), (.46, 63.72), (.5, 63.78), (0, 63.8)], c - 1.5, c + 1.5, 'trim', step=99); box(F, 0, .3, c - .24, c + .24, 61.95, 62.5, 'trim'); box(F, 0, .36, c - .24, c + .24, 62.6, 63.1, 'trim')
    holes.append((rect(c - .78, c + .78, 63.84, 66.1), .28, 'glass')); surround(F, c, 1.56, 63.84, 66.1, .34, .12); sashes(F, c, 1.56, 63.84, 66.1, -.26, 4, 6, s=.035); box(F, 0, .2, c - 1.25, c + 1.25, 66.45, 66.75, 'trim'); box(F, 0, .3, c - 1.4, c + 1.4, 66.75, 66.95, 'trim')
    if not FAR:
        for y0, y1, o0, o1 in ((c - 1.15, c + 1.15, .74, .74),): [lathe(F, [(.014, 0), (.014, .2), (.03, .24), (.014, .28), (.014, .5), (.03, .54), (.014, .58), (.014, .8)], (.74, y, 63.86), 'iron', 6) for y in np.linspace(y0 + .06, y1 - .06, 14)]
        [box(F, .70, .78, c - 1.17, c + 1.17, z, z + .05, 'iron') for z in (63.84, 64.5, 64.9)]; [box(F, .1, .75, c + s_ * 1.15 - .02, c + s_ * 1.15 + .02, z, z + .05, 'iron') for z in (63.84, 64.5, 64.9) for s_ in (-1, 1)]
        for s_ in (-1, 1): d = np.load(HERE.parent / 'jeronimos/figs/child.npz'); v = d['v1'] * .95 * (1, s_, 1); F.add((v + (.30, c + s_ * .56, 67.0)).tolist(), [f[::s_] for f in d['f1'].tolist()], 'figure', True, np.repeat((.40 + .60 * np.clip(d['s1'] * 1.2, 0, 1))[:, None], 3, 1).tolist())
        q = [(c + k * math.cos(t), 60.35 + k * math.sin(t)) for k in (1.65,) for t in np.linspace(0, math.pi, 20)]; [tube(F, [(-.5, y, FLOOR), (-.5, y, 60.3 + (.75 if abs(y - c) < 1.3 else .3))], .016, 'iron', 5) for y in np.linspace(c - 1.6, c + 1.6, 21)]; [box(F, -.53, -.47, c - 1.65, c + 1.65, z, z + .06, 'iron') for z in (56.9, 57.6, 58.75, 60.3)]
    D = (.70, .68, .64); pane(F, rect(c - 1.65, c + 1.65, FLOOR, 62.05), [], -1.4, 'dark') if FAR else None
    if not FAR:
        o = -1.4; w0, w1 = c - 2.6, c + 2.6; back = -6.5; pane(F, rect(w0, w1, FLOOR, 63.), [rect(c - 1.55, c - .55, FLOOR, 59.2), rect(c + .55, c + 1.55, FLOOR, 59.2)], back, 'plaster', D); [F.add([(k, *q) for k in (back, back - .3) for q in rect(c + e - .5, c + e + .5, FLOOR, 59.2)], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'trim', tint=D) for e in (-1.05, 1.05)]; [pane(F, rect(c + e - .5, c + e + .5, FLOOR, 59.2), [], back - .3, 'wood') for e in (-1.05, 1.05)]; [surround(F, c + e, 1., FLOOR, 59.2, .16, back + .06) for e in ()]
        F.add([(o, w0, FLOOR), (back, w0, FLOOR), (back, w0, 63.), (o, w0, 63.)], [[0, 1, 2, 3]], 'plaster', tint=D); F.add([(o, w1, FLOOR), (back, w1, FLOOR), (back, w1, 63.), (o, w1, 63.)], [[3, 2, 1, 0]], 'plaster', tint=D); F.add([(0, w0, FLOOR + .01), (0, w1, FLOOR + .01), (back, w1, FLOOR + .01), (back, w0, FLOOR + .01)], [[0, 1, 2, 3]], 'paving'); F.add([(o, w0, 63.), (o, w1, 63.), (back, w1, 63.), (back, w0, 63.)], [[3, 2, 1, 0]], 'plaster', tint=D)
        pane(F, rect(w0, w1, FLOOR, 63.), [arched(c, 3.3, FLOOR, 60.35, 62.0, 20)], o, 'plaster', D, flip=True)
def long_wall(m, a, b, z0, wins, bigs, strips, squares=True):
    """The white walls of the monastery: rows of small windows, pavilions with tall ones, stone strips, belts and cornice."""
    F, holes = Mesh(), []; w = math.dist(a, b)
    def win(c, y, ww, h, sill=True):
        if y < z0 + .4: return
        holes.append((rect(c - ww / 2, c + ww / 2, y, y + h), .28, 'glass')); surround(F, c, ww, y, y + h, .16, .05); sill and not FAR and box(F, 0, .16, c - ww / 2 - .3, c + ww / 2 + .3, y + h + .22, y + h + .36, 'trim'); sashes(F, c, ww, y, y + h, -.26, 2, max(2, round(h / .6)))
    for c in wins: win(c, 68., 1.15, 2.35); win(c, 64.4, 1.05, 1.6); win(c, 58.7, 1.05, 1.5)
    for c0, c1 in zip(wins, wins[1:]):
        if squares and not FAR and 5 < c1 - c0 < 6.5: win((c0 + c1) / 2, 69., .5, .6, False); win((c0 + c1) / 2, 62., .55, .7, False)
    for c in bigs:
        for y in (67.95, 63.4): holes.append((rect(c - .87, c + .87, y, y + 3.4), .3, 'glass')); big_window(F, c, y, 1.75, 3.4); sashes(F, c, 1.74, y, y + 3.4, -.28, 2, 6)
    for c, q in strips: box(F, 0, .22, c - q / 2, c + q / 2, z0, 73.2, 'trim')
    for z in (67.7, 62.9): box(F, 0, .1, 0, w, z - .12, z + .12, 'trim')
    box(F, 0, .16, 0, w, z0, z0 + 1.1, 'trim'); run(F, [(0, 72.9), (.1, 72.95), (.1, 73.35), (.3, 73.6), (.55, 73.85), (.6, EAVE), (0, EAVE + .02)], 0, w, 'trim', step=99); wall(m, a, b, z0, 73.3, holes, 'plaster'); stand(m, F, a, b)
E0, E1, S0, S1, G0 = 53.4, 66.5, -56.5, -43.4, -46.0
def obelisk(m, c, z=EAVE, h=3.6): kit.box(m, c[0] - .55, c[0] + .55, c[1] - .55, c[1] + .55, z - .1, z + .9, 'trim', back=True); m.add([(c[0] + x * .42, c[1] + y * .42, z + .9) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(*c, z + h)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'trim')
def monastery(m):
    x = lambda u: u - G0; R = 5.75
    long_wall(m, (G0, S0), (E1, S0), 52.7, [x(-30.8 + R * i) for i in range(8)] + [x(19.6 + R * i) for i in range(7)], [x(-42.), x(-36.1), x(13.7), x(61.7)], [(.6, 1.2), (x(-32.6), 1.1), (x(11.4), 1.1), (x(16.2), 1.1), (x(56.8), 1.1), (E1 - G0 - .6, 1.2)])
    long_wall(m, (E1, S0), (E1, 15.4), 52.4, [9.2 + R * i for i in range(9)], [4., 60.7, 66.4], [(.6, 1.2), (7., 1.1), (71.3, 1.2)])
    long_wall(m, (E1, 15.4), (E0, 15.4), 53., [3.4, 9.6], [], [(.6, 1.2)], False); long_wall(m, (G0, S1), (G0, S0), 53., [], [4.9, 11.3], [(.6, 1.1), (12.5, 1.2)])
    o = .6; e = EAVE; r = RIDGE; a, b = (-39.8, -49.9, r), (60., -49.9, r); c = (60., 8.6, r); q = lambda u, v: (u, v, e)
    slope(m, q(G0 - o, S0 - o), q(E1 + o, S0 - o), b, a); slope(m, q(G0 - o, S1 + .3), q(G0 - o, S0 - o), a); slope(m, q(E0 - .3, S1 + .3), q(G0 - o, S1 + .3), a, b); slope(m, q(E1 + o, S0 - o), q(E1 + o, 15.4 + o), c, b); slope(m, q(E1 + o, 15.4 + o), q(E0 - .3, 15.4 + o), c); slope(m, q(E0 - .3, 15.4 + o), q(E0 - .3, S1 + .3), b, c)
    for p in ((G0 + .5, S0 + .5), (-32.6, S0 + .5), (11.4, S0 + .5), (16.2, S0 + .5), (56.8, S0 + .5), (E1 - .5, S0 + .5), (G0 + .5, S1 - .6), (E1 - .5, S0 + 7.), (E1 - .5, 14.8)): obelisk(m, p)
    P = lambda *z, mat='plaster', t=W: m.add(list(z), [list(range(len(z)))], mat, tint=t)
    inner = lambda u0, v0, u1, v1, z0, z1: wall(m, (u0, v0), (u1, v1), z0, z1, [], 'plaster', PALE)
    inner(E0, S1, G0, S1, GALLERY, e); inner(E0, 15.4, E0, S1, 57., e)
    # inner west wing with its roof, terrace towards the square
    inner(-38.9, -14.9, -38.9, S1, 68.4, 74.4); inner(-29.9, S1, -29.9, -14.9, GALLERY, 74.4); z, h = 74.4, 76.7; slope(m, (-39.2, -47, z), (-34.4, -47, h), (-34.4, -18.5, h), (-39.2, -14.4, z)); slope(m, (-29.6, -47, z), (-29.6, -14.4, z), (-34.4, -18.5, h), (-34.4, -47, h)); slope(m, (-29.6, -14.4, z), (-39.2, -14.4, z), (-34.4, -18.5, h))
    w = VS - S1; F = Mesh(); holes = []; c_ = 5.6; portal(F, holes, c_)                            # west wing towards the square (photos 163, 344)
    for z in (58.6, 61.3, 64.0): small_win(F, holes, 1.35, z, z + .55, .72, True, .2)
    for y in (13.2, 18.8, 24.4):
        for z, h in ((64.0, 2.6), (57.7, 2.6)): holes.append((rect(y - .8, y + .8, z, z + h), .28, 'glass')); big_window(F, y, z, 1.6, h); sashes(F, y, 1.6, z, z + h, -.26, 2 if FAR else 4, 6, s=.035)
        small_win(F, holes, y, 54.4, 55.4, 1.3, True)
    [box(F, 0, .10, y0, y1, 63.45, 63.72, 'trim') for y0, y1 in ((0, 1.7), (9.5, w))]; run(F, [(0, 67.45), (.12, 67.5), (.30, 67.72), (.34, 67.9), (.06, 67.95), (.06, 70.3), (.24, 70.42), (.28, 70.65), (-.35, 70.7), (-.35, 68.3)], 0, w, 'trim', step=99)
    for i in range(12 if not FAR else 0):                                                           # panels with ovals, spouts
        y = (i + .5) * w / 12; a_ = np.linspace(0, math.tau, 18, endpoint=False); ring = [[(.10, y + k * .42 * math.cos(t), 69.15 + k * .62 * math.sin(t)) for t in a_] for k in (1, 1.18)]; F.add(ring[0] + ring[1], [[j, 18 + j, 18 + (j + 1) % 18, (j + 1) % 18] for j in range(18)], 'trim'); [box(F, .06, .10, y + e - .05, y + e + .05, 68.3, 70., 'trim') for e in (-.95, .95)]
        if i % 3 == 0: box(F, 0, .7, y + 1.0, y + 1.3, 67.15, 67.45, 'trim')
    box(F, 0, .10, 0, w, 52.6, 53.9, 'trim'); wall(m, (G0, VS), (G0, S1), 52.6, 68., holes, 'plaster'); stand(m, F, (G0, VS), (G0, S1)); P((G0, S1, 68.4), (-38.9, S1, 68.4), (-38.9, VS, 68.4), (G0, VS, 68.4), mat='terrace')
    # cloisters: gallery roof with two courts, wing between them, sacristy, links to the choir
    courts = [(-25.6, -38.7, -6.3, -19.4), (14., -38.6, 33.1, -19.4)]; T = Mesh(); pane(T, [(-29.9, S1), (38.2, S1), (38.2, -14.7), (-29.9, -14.7)], [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)] for u0, v0, u1, v1 in courts], 0, 'terrace'); T.v = [(y, z_, GALLERY) for o_, y, z_ in T.v]; m.join(T)
    for u0, v0, u1, v1 in courts:
        for p, s in (((u0, v0), (u0, v1)), ((u0, v1), (u1, v1)), ((u1, v1), (u1, v0)), ((u1, v0), (u0, v0))): n = 5; k = math.dist(p, s); wall(m, p, s, 57., GALLERY, [(arched(k * (i + .5) / n, 2.3, 57.3, 60.8, 62., 5), .5, 'dark') for i in range(n)] + [(rect(k * (i + .5) / n - .6, k * (i + .5) / n + .6, 64.6, 67.1), .3, 'glass') for i in range(n) if not FAR], 'plaster', PALE)
        plate(m, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 57., 'paving')
    u0, u1, v0, v1, z, h = -.9, 9.7, -38.9, -18.5, 69.3, 72.3; c0, c1 = (4.4, v0 + 5, h), (4.4, v1 - 5, h); A, B, C, D = (u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z); slope(m, A, B, c0); slope(m, B, C, c1, c0); slope(m, C, D, c1); slope(m, D, A, c0, c1); skirt(m, [A[:2], B[:2], C[:2], D[:2]], [(-.1, GALLERY), (-.1, 69.3)], 'plaster', PALE, True)
    u0, u1, v0, v1, z, h = 38.2, 51.8, S1, -19.4, 77.3, 80.1; skirt(m, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 57.), (0, 76.9), (.25, 77.1), (.3, 77.3)], 'plaster', PALE, True); slope(m, (u0 - .3, v1 + .2, z), (u0 - .3, v0 - .2, z), (45., v0 - .2, h), (45., v1 + .2, h)); slope(m, (u1 + .3, v0 - .2, z), (u1 + .3, v1 + .2, z), (45., v1 + .2, h), (45., v0 - .2, h)); [P((u0, v0, z), (u1, v0, z), (45., v0, h)), P((u1, v1, z), (u0, v1, z), (45., v1, h))]
    slope(m, (38.2, -8.6, 70.6), (E0, -8.6, 70.6), (E0, -19.4, 75.), (38.2, -19.4, 75.)); m.f[-1:] = [m.f[-1][::-1]]; inner(E0, -8.6, 38.4, -8.6, 57., 70.6)
    slope(m, (U1, 8.4, 70.6), (E0, 8.4, 70.6), (E0, 15.6, 73.), (U1, 15.6, 73.)); inner(38.6, 8.4, E0, 8.4, 57., 70.6); plate(m, [(U1, -8.6), (E0, -8.6), (E0, 8.4), (U1, 8.4)], 57.1, 'paving')
    bays(m, (E0, 15.4), (U1, 15.4))
def bridge(m):
    """The passage over Arco Grande de Cima: one round arch, two floors with balcony windows (photo panteao-58)."""
    v0, v1 = 15.4, 26.4; w = v1 - v0; k = w / 2; h = arched(k, 6.7, 52.5, 59.35, 62.69, L(26, 10))
    for a, b in (((49.8, v1), (49.8, v0)), ((54.2, v0), (54.2, v1))):
        F, holes = Mesh(), [(h, 2.2, None)]
        for z, g in ((63.95, .5), (68.3, .75)): holes.append((rect(k - .8, k + .8, z, z + 3.), .28, 'glass')); big_window(F, k, z, 1.6, 3.); sashes(F, k, 1.6, z, z + 3., -.26, 2 if FAR else 4, 6, s=.035)
        for c in (.6, w - .6): box(F, 0, .22, c - .6, c + .6, 52.5, 73., 'trim'); box(F, 0, .5, c - .68, c + .68, 52.5, 55.6, 'trim'); box(F, 0, .6, c - .75, c + .75, 55.6, 55.9, 'trim')
        for z in (63.5, 67.9): box(F, 0, .16, 0, w, z - .15, z + .12, 'trim'); box(F, 0, .34, k - 1.7, k + 1.7, z - .02, z + .12, 'trim')
        ring = [[(k + q * math.cos(t), 59.35 + q * math.sin(t)) for t in np.linspace(0, math.pi, L(26, 10))] for q in (3.35, 4.05)]
        for j in range(len(ring[0]) - 1): F.add([(.12, *ring[0][j]), (.12, *ring[1][j]), (.12, *ring[1][j + 1]), (.12, *ring[0][j + 1]), (0, *ring[0][j]), (0, *ring[0][j + 1]), (0, *ring[1][j]), (0, *ring[1][j + 1])], [[0, 1, 2, 3], [4, 0, 3, 5], [1, 6, 7, 2]], 'trim')
        for s_ in (-1, 1): y = k + s_ * 3.85; box(F, 0, .2, y - .55, y + .55, 52.5, 59.1, 'trim'); box(F, 0, .36, y - .68, y + .62, 59.1, 59.36, 'trim')
        run(F, [(0, 72.6), (.1, 72.65), (.1, 73.0), (.3, 73.2), (.35, 73.5), (.12, 73.55), (.12, 74.5), (.2, 74.55), (.2, 74.7), (-.3, 74.72)], 0, w, 'trim', step=99); wall(m, a, b, 52.5, 74.3, holes, 'plaster'); stand(m, F, a, b)
    slope(m, (49.4, v0, 74.6), (54.6, v0, 74.6), (54.6, v1, 74.6), (49.4, v1, 74.6), mat='terrace'); wall(m, (54.2, v1), (49.8, v1), 57., 74.3, [], 'plaster'); obelisk(m, (53.7, v1 - .5), 74.6, 3.)
def bollards(m):
    if FAR: return
    import json; c, s_ = math.cos(math.radians(PLACE[2])), math.sin(math.radians(PLACE[2]))
    for x, y, _, z, _ in json.loads((HERE / 'data/walk.json').read_text())['posts']: d, e = x - PLACE[0], y - PLACE[1]; lathe(m, [(.055, z - .1), (.055, z + .74), (.07, z + .76), (.07, z + .79), (.045, z + .82), (.075, z + .88), (.05, z + .94), (0, z + .955)], (d * c + e * s_, e * c - d * s_, 0), 'iron', 10)
PARTS = dict(church=(front, nave, towers, base, cornices, roofs, crossing), monastery=(monastery, bridge, bollards))
