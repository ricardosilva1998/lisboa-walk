# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of the Panteão Nacional (Santa Engrácia). Frame: u along the church (west front at -u, east at +u), v to the north, z = project height; place and turn: PLACE.
Measured: plan, roof 59.3, drum and dome curve from the laser scan (docs/city/panteao.md); everything on the walls read off photos 153 and 304.
The wall is one plan line with its pilasters in it; mouldings run along it, so every cornice breaks round every pilaster. Kits: parts/carmo/kit.py, parts/alfama/church.py. --far gives the light version."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'carmo'), str(HERE.parent / 'alfama')]
import kit
from kit import FAR, L, Mesh, box, lathe, tube, ball, skirt, pane, stand, run, plate
from church import rect, arched, bars, cross
PLACE = (1252.9, -272.2, 13.)                                   # x, y, turn in degrees
GROUND, PODIUM = 31.5, 32.5
W, OLD, PALE, SOOT = (1, 1, 1), (.80, .79, .76), (.96, .95, .92), (.15, .15, .145)
STAINS = []
NICHES = []                                                      # (a, b, middle) of the bays with a saint, filled by panel(); whole.py puts the figures of parts/statues in

# ---------------------------------------------------------------- plan
FACE = [(0, .35), (2.1, .35), (2.1, .18), (3.4, .18), (3.4, 0), (7.9, 0), (7.9, .18), (9.2, .18), (9.2, .35), (11.3, .35)]
SIDES = 'SENW'
def curve(side, x):
    """Depth of the bulging wall between two towers and the slope of the line there: an arc outwards, then one inwards."""
    top, r, xc = (22.7, 12., 6.5) if side in 'SN' else (25.7, 14., 9.); a = abs(x); w = math.asin(xc / r); end = 11.2
    if a <= xc: t = math.asin(a / r); return top - r + r * math.cos(t), -math.copysign(math.tan(t), x)
    r2 = (end - xc) / math.sin(w); t = math.asin((end - a) / r2); return top - r + r * math.cos(w) - r2 * (math.cos(t) - math.cos(w)), -math.copysign(math.tan(t), x)
def outline():
    """[(u, v)], [key of the stretch that starts there]; counterclockwise, building on the left."""
    P, K = [], []
    for q, side in enumerate(SIDES):
        pts = [(-22.5 + y - (.35 if y == 0 else 0), 22.5 + o, 'T' if (y, o) == (3.4, 0) else 't') for y, o in FACE]
        if side in 'SEN':
            X = [(-11.2, 0, 'c'), (-10.3, 0, 'slot'), (-8.7, 0, 'c'), (-7.1, 0, 'c'), (-7.1, .12, 'p'), (-6.3, .12, 'p'), (-6.3, .25, 'p'), (-5, .25, 'p'), (-5, .12, 'p'), (-4.2, .12, 'p'), (-4.2, 0, 'b'), (-2.6, 0, 'b'), (-.9, 0, 'mid'), (.9, 0, 'b'), (2.6, 0, 'b')]
            X += [(-x, o, 'p' if o else 'c') for x, o, _ in X[10:4:-1]] + [(7.1, 0, 'c'), (8.7, 0, 'slot'), (10.3, 0, 'c'), (11.2, 0, 'c')]
        else: X = [(-11.2, 0, 'c'), (-10.5, 0, 'c5'), (-9.1, 0, 'p'), (-9.1, .2, 'p'), (-7.3, .2, 'p'), (-7.3, 0, 'bay'), (-3.8, 0, 'p'), (-3.8, .2, 'p'), (-2, .2, 'p'), (-2, 0, 'bay'), (2, 0, 'p'), (2, .2, 'p'), (3.8, .2, 'p'), (3.8, 0, 'bay'), (7.3, 0, 'p'), (7.3, .2, 'p'), (9.1, .2, 'p'), (9.1, 0, 'c5'), (10.5, 0, 'c'), (11.2, 0, 'c')]
        for x, o, k in X: d, s = curve(side, x); n = math.hypot(1, s); pts.append((x - o * s / n, d + o / n, k))
        pts += [(11.2 + y, 22.5 + o, 'T' if (y, o) == (3.4, 0) else 't') for y, o in FACE[:-1]]
        for x, d, k in pts:
            for _ in range(q): pass
            c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]; P.append((x * c + d * s, x * s - d * c)); K.append(k + (side if k in ('bay', 'slot', 'mid') else ''))
    keep = [i for i in range(len(P)) if math.dist(P[i], P[i - 1]) > 1e-4]; return [P[i] for i in keep], [K[i] for i in keep]
LINE, KEY = outline(); N = len(LINE)
def stretches(*skip):
    """The plan line without the stretches whose key starts with one of skip: open lines, or the whole closed one."""
    no = [k.startswith(skip) if skip else False for k in KEY]
    if not any(no): return [(LINE, True)]
    s = no.index(True) + 1; out, now = [], []
    for j in range(s, s + N):
        i = j % N
        if no[i]:
            if now: out.append((now + [LINE[i]], False))
            now = []
        else: now.append(LINE[i])
    return out
def mould(m, prof, *skip, mat='trim', tint=W):
    for path, closed in stretches(*skip): skirt(m, path, prof, mat, tint, closed)

# ---------------------------------------------------------------- openings
def window(F, c, w, z0, z1, d=.35, fill='glass', grid=(2, 4), frame=.28, wall=0.):
    """Rectangular opening with a flat stone frame; returns its hole. Far: a dark pane on the wall."""
    a, b = c - w / 2, c + w / 2
    if FAR: pane(F, rect(a, b, z0, z1), [], wall + .04, fill); return None
    if frame:
        g = frame
        for y0, y1, za, zb in ((a - g, a, z0 - .02, z1 + g), (b, b + g, z0 - .02, z1 + g), (a, b, z1, z1 + g)): box(F, wall, wall + .07, y0, y1, za, zb, 'trim', .015)
    h = rect(a, b, z0, z1)[::-1]; F.add([(o, *q) for o in (wall - d, wall) for q in h], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'trim'); pane(F, rect(a, b, z0, z1), [], wall - d, fill)
    if grid: bars(F, a, b, z0, z1, wall - d + .07, *grid, mat='bronze' if fill == 'glass' else 'iron', r=.028)
    return rect(a, b, z0, z1)
def pediment(F, c, w, z, h=.75, round_=False, o=.0):
    """Small gable or arched head on its own ledge."""
    if round_: a = [(c + w / 2 * math.cos(t), z + .16 + (h - .16) * math.sin(t)) for t in np.linspace(0, math.pi, L(11, 5))]
    else: a = [(c + w / 2, z + .16), (c, z + h), (c - w / 2, z + .16)]
    kit.box(F, o, o + .34, c - w / 2 - .05, c + w / 2 + .05, z, z + .16, 'trim', L(.02, 0)); poly = a + [(c - w / 2, z + .15), (c + w / 2, z + .15)]; kit.K_prism(F, poly, o, o + .12, 'trim')
    for p, q in zip(a, a[1:]):
        n = np.array([q[1] - p[1], p[0] - q[0]]); n = -n / np.hypot(*n) * .13; n = n if n[1] > 0 else -n
        kit.K_prism(F, [p, (p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1]), q], o, o + .34, 'trim')
kit.K_prism = __import__('mesh').prism
def balcony(F, c, w, z):
    kit.box(F, 0, .85, c - w / 2, c + w / 2, z - .22, z, 'trim', L(.03, 0))
    if FAR: return
    for y in (c - w / 2 + .3, c + w / 2 - .3): run(F, [(0, z - .75), (.18, z - .7), (.3, z - .45), (.62, z - .34), (.66, z - .22), (0, z - .22)], y - .13, y + .13, 'trim')
    p = [(0, c - w / 2 + .06), (.78, c - w / 2 + .06), (.78, c + w / 2 - .06), (0, c + w / 2 - .06)]
    for h in (.12, .98): tube(F, [(*q, z + h) for q in p], .02, 'iron', 4)
    for (a, b), (e, f) in zip(p, p[1:]):
        k = max(1, round(math.hypot(e - a, f - b) / .13))
        for t in np.arange(k + 1) / k: y = (a + (e - a) * t, b + (f - b) * t); tube(F, [(*y, z), (*y, z + .98)], .011, 'iron', 3)
def statue(F, c, z, h, o):
    """A robed saint in its niche: folds by a wavy lathe, head, crossed arms, no likeness."""
    n, rows = L(28, 7), L(18, 5); v = []
    for t in np.linspace(0, 1, rows):
        r = h * np.interp(t, [0, .06, .3, .55, .72, .80, .84, .86], [.17, .165, .13, .14, .165, .12, .05, .045]); 
        for a in np.arange(n) * math.tau / n: k = 1 + (.10 * math.sin(7 * a + 5 * t) + .05 * math.sin(12 * a - 3 * t)) * max(0, .8 - t) * 1.6; v.append((o + r * .72 * k * math.cos(a) + .03 * h * math.sin(3 * t), c + r * k * math.sin(a), z + t * .86 * h / .86 * .86))
    F.add(v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(rows - 1) for i in range(n)], 'trim', True, PALE)
    ball(F, (o + .02 * h, c, z + .80 * h), (.062 * h, .055 * h, .075 * h), 'trim', L(12, 5), L(9, 4), PALE)
    if not FAR:
        for s in (-1, 1): tube(F, [(o, c + s * .15 * h, z + .66 * h), (o + .07 * h, c + s * .17 * h, z + .50 * h), (o + .15 * h, c + s * .04 * h, z + .53 * h)], [.045 * h, .042 * h, .028 * h], 'trim', 8, True, PALE)

def gate(F, c, w, o, tall):
    """Blue-green iron gate, two wings that rise to the sides (photo panteao-35); its scrolls as plain rings."""
    n = 26; top = lambda y: PODIUM + 1.12 + .42 * (abs(y - c) / (w / 2)) ** 1.6
    for z in (.10, .30, .92): tube(F, [(o, c - w / 2, PODIUM + z), (o, c + w / 2, PODIUM + z)], .02, 'gate', 4)
    for i in range(n + 1): y = c - w / 2 + w * i / n; big = i in (0, 13, n); tube(F, [(o, y, PODIUM + .04), (o, y, top(y) + (.12 if big else 0))], .035 if big else .012, 'gate', 5 if big else 3)
    tube(F, [(o, y, top(y) - .08) for y in np.linspace(c - w / 2, c + w / 2, 13)], .018, 'gate', 4)
    for i in range(12): y = c - w / 2 + w * (i + .5) / 12; t = np.linspace(0, math.tau, 11); tube(F, [(o, y + .085 * math.cos(q), PODIUM + 1.02 + .085 * math.sin(q)) for q in t], .011, 'gate', 3)
def porch(m):
    """Open porch behind the three arches: back wall with the carved middle door between twisted columns and two plain side doors, ceiling, floor (photos 34, 35)."""
    if FAR: return
    x, v, z0, z1 = -20.9, 7.35, PODIUM, 39.15; F = Mesh(); H = []                       # drawn like a wall seen from the west: o outwards, y to the right
    y = lambda t: v - t
    for c, w, h, mat in ((0, 2.5, 37.0, None), (-5.3, 1.35, 35.9, None), (5.3, 1.35, 35.9, None)):
        c = v - c; r = rect(c - w / 2, c + w / 2, z0, h); H.append(r); q = r[::-1]; F.add([(o, *p) for o in (-.45, 0) for p in q], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'trim'); pane(F, r, [], -.45, 'wood'); g = .34
        for a, b, za, zb in ((c - w / 2 - g, c - w / 2, z0, h + g), (c + w / 2, c + w / 2 + g, z0, h + g), (c - w / 2, c + w / 2, h, h + g)): kit.box(F, 0, .12, a, b, za, zb, 'trim', .03)
        for s in (-1, 1):
            for k in range(4): e = (h - z0 - .4) / 4; kit.box(F, -.45, -.38, c + s * w / 4 - w / 4 + .12, c + s * w / 4 + w / 4 - .12, z0 + .2 + e * k, z0 + .2 + e * (k + .84), 'wood', .025)
        kit.box(F, 0, .4, c - w / 2 - .5, c + w / 2 + .5, h + g + (.5 if w > 2 else .1), h + g + (.75 if w > 2 else .3), 'trim', .05)
    for s in (-1, 1):                                                 # twisted columns
        c = v + s * 1.95; kit.box(F, 0, .75, c - .36, c + .36, z0, z0 + .75, 'trim', .03); kit.box(F, 0, .7, c - .34, c + .34, 36.5, 37.05, 'trim', .06); n, k = 14, 40; V = []
        for j in range(k + 1):
            t = j / k; z = z0 + .75 + t * (36.5 - z0 - .75); w_ = t * 5 * math.tau
            for i in range(n): a = i * math.tau / n; V.append((.36 + .075 * math.cos(w_) + .2 * math.cos(a), c + .075 * math.sin(w_) + .2 * math.sin(a), z))
        F.add(V, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k) for i in range(n)], 'trim', True)
        tube(F, [(.3, v + s * (.75 + 1.5 * q), 38.0 + .0 + .75 * (1 - q) ** 1.5) for q in np.linspace(0, 1, 9)], .15, 'trim', 8)          # broken arched gable
    ball(F, (.2, v, 38.3), (.2, .42, .5), 'trim', 14, 9); [ball(F, (.2, v + s * .62, 38.2), (.16, .2, .3), 'trim', 10, 7) for s in (-1, 1)]
    pane(F, rect(0, 2 * v, z0 - .1, z1), H, 0, 'stone', W); stand(m, F, (x, v), (x, -v))
    edge = [(-(curve('W', t)[0] - .6), t) for t in np.linspace(-v, v, 15)]; e = edge[0][0]          # ceiling and floor end inside the bulging front wall
    for s in (-1, 1): q = [(x, s * v, z0 - .1), (e, s * v, z0 - .1), (e, s * v, z1), (x, s * v, z1)]; m.add(q, [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], 'stone')
    n = len(edge); both = edge + [(x, t) for _, t in edge]
    m.add([(a, b, z1) for a, b in both], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'stone', tint=PALE); m.add([(a, b, z0) for a, b in both], [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)], 'paving')
# ---------------------------------------------------------------- body
SLOTS = [(36.5, 37.6), (39.6, 40.7), (42.7, 43.8), (47.9, 48.9), (52.4, 53.5), (55.3, 56.4)]
WEST = [(36.1, 37.35), (40.4, 42.5), (47.5, 48.35), (49.8, 51.6), (52.7, 54.2)]          # five windows between tower and columns, photos 121 and 197 scaled by the tower windows
def panel(i):
    """One stretch of wall, 31 to 59.2, with what is on it; drawn flat and stood on its line."""
    a, b = LINE[i], LINE[(i + 1) % N]; w = math.dist(a, b); k = KEY[i]; F = Mesh(); H = []; c = w / 2; z0 = GROUND - .7
    if k == 'T':
        pane_ = lambda *q, **s: H.append(window(F, *q, **s)); pane_(c, 1.6, 40.1, 43.0, grid=(2, 4)); pane_(c, 1.7, 36.3, 37.6, grid=(5, 3)); pane_(c, 1.6, 49.7, 52.7, grid=(2, 4))
        pediment(F, c, 2.7, 43.45, .85, True); pediment(F, c, 2.7, 53.1, .85); balcony(F, c, 2.6, 40.08)
        if not FAR:
            for z in (40.1, 49.7): bars(F, c - .8, c + .8, z, z + 1., -.12, 11, 0, r=.012)
    elif k == 'c5':                                                    # 'c...': cornices and plinth run on across it like on plain wall
        for p, q in WEST: H.append(window(F, c, 1.15, p, q, d=.3, grid=(2, max(2, round((q - p) / .45))), frame=.16))
    elif k.startswith('slot'):
        for p, q in SLOTS: H.append(window(F, c, .95, p, q, d=.3, grid=(2, 2), frame=.16))
        H.append(window(F, c, 1.05, GROUND + .55, 35., d=.3, fill='wood', grid=None, frame=.2))
        for j in range(3):               # three rounded steps before the side door
            t = np.linspace(-math.pi / 2, math.pi / 2, L(13, 7)); r = 1.75 - .36 * j; z = GROUND + .18 * (j + 1); q = [(.02 + r * .9 * math.cos(b), c + r * math.sin(b)) for b in t]; n = len(q)
            F.add([(*b, z - (.18 if j else .5)) for b in q] + [(*b, z) for b in q], [[e, e + 1, n + e + 1, n + e] for e in range(n - 1)] + [list(range(n, 2 * n))], 'paving')
    elif k.startswith('mid'): H.append(window(F, c, 1.25, 47.9, 48.9, d=.3, grid=(2, 2), frame=.16))
    elif k.startswith('bay'):
        H.append(window(F, c, 2.1, 47.6, 51.5, grid=(4, 8), frame=.32)); kit.box(F, 0, .4, c - 1.6, c + 1.6, 52.2, 52.5, 'trim', L(.05, 0)); H.append(window(F, c, 1.9, 53.7, 55.2, grid=(3, 3), frame=.3))
        mid = abs(a[1] + b[1]) < 1; door = arched(c, 3.0, PODIUM - .05, 36.95, 38.45, L(18, 8)); niche = arched(c, 1.1, 39.6, 41.65, 42.2, L(12, 4)); pediment(F, c, 2.7, 43.0, .8, mid)
        kit.box(F, 0, .32, .05, w - .05, 38.95, 39.3, 'trim', L(.04, 0))
        for y in (c - .98, c + .98): kit.box(F, 0, .10, y - .2, y + .2, 39.3, 43.0, 'trim', L(.02, 0))          # strips beside the niche
        for y in (c - 1.5 - .3, c + 1.5): kit.box(F, 0, .10, y, y + .3, 36.6, 36.95, 'trim', L(.03, 0))          # imposts
        if FAR: pane(F, door, [], .04, 'porch'); pane(F, rect(c - .95, c + .95, PODIUM, 36.4), [], .06, 'dark'); pane(F, niche, [], .04, 'shade'); statue(F, c, 39.65, 2.4, .05)
        else:
            for poly, d, back, f in ((door, 1.3, None, .32), (niche, .62, 'stone', .16)):
                r = poly[::-1]; n = len(r); F.add([(o, *q) for o in (-d, 0) for q in r], [[j, (j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)], 'stone'); H.append(poly)
                if back: pane(F, poly, [], -d, back)
                g = kit.inset(poly, -f); F.add([(o, *q) for o, p in ((.09, poly), (.09, g), (0, g)) for q in p], [[e * n + j, e * n + n + j, e * n + n + (j + 1) % n, e * n + (j + 1) % n] for e in range(2) for j in range(n)], 'trim')
            NICHES.append((a, b, c)); gate(F, c, 3.0, -.55, mid)
            t = Mesh(); pane(t, rect(-.2, w + .2, PODIUM - .1, 39.2), [door], -1.3, 'stone'); t.f = [list(q)[::-1] for q in t.f]; F.join(t)          # the wall seen from inside the porch
    pane(F, rect(0, w, z0, 59.2), [h for h in H if h], 0, 'stone', W); return F, a, b
ENTAB = lambda z0, z1, out: [(0, z0), (.07, z0 + .02), (.07, z0 + .55), (.14, z0 + .62), (.03, z0 + .70), (.03, z1 - .95), (.12, z1 - .88), (.20, z1 - .70), (out * .72, z1 - .55), (out * .78, z1 - .30), (out, z1 - .10), (out, z1), (-.05, z1 + .06)] if not FAR else [(.03, z0), (.03, z1 - .8), (out, z1 - .3), (out, z1), (-.05, z1 + .06)]
def body(m):
    for i in range(N): stand(m, *panel(i))
    mould(m, [(.22, GROUND - .8), (.22, 33.65), (.14, 33.85), (.02, 34.0)] if not FAR else [(.22, GROUND - .8), (.22, 33.7), (.0, 34.)], 'slot', 'bay', mat='stone')
    mould(m, ENTAB(44.7, 47.0, .85)); mould(m, ENTAB(57.1, 59.1, .95))
    if not FAR:
        for z in (34.0, 49.62): mould(m, [(0, z), (.09, z + .02), (.09, z + .16), (.05, z + .20), (.07, z + .28), (0, z + .34)], 'T', 'slot', 'mid', 'bay', 'b', 'c')          # pilaster bases
        for z in (44.0, 56.4): mould(m, [(0, z), (.06, z + .03), (.06, z + .12), (.02, z + .15), (.02, z + .38), (.10, z + .46), (.15, z + .50), (.15, z + .64), (0, z + .70)], 'T', 'slot', 'mid', 'bay', 'b', 'c')       # and their capitals
    mould(m, [(0, 49.2), (.10, 49.26), (.13, 49.42), (.10, 49.58), (0, 49.62)] if not FAR else [(0, 49.2), (.12, 49.4), (0, 49.6)], 'bay')
def rail(m, path, z, h, thick=.42):
    """Stone balustrade between two solid pieces along a plan line."""
    for a, b in zip(path, path[1:]):
        F = Mesh(); w = math.dist(a, b); o = -.12
        for p, q in ((z - .05, z + h * .2), (z + h * .86, z + h)): kit.box(F, o - thick, o + .03, 0, w, p, q, 'trim', 0, True)
        n = max(1, round(w / L(.34, .62)))
        for i in range(n):
            y = (i + .5) * w / n
            if FAR: kit.box(F, o - .3, o - .1, y - .11, y + .11, z + h * .2, z + h * .86, 'trim', 0, True)
            else: e = h * .66; lathe(F, [(.085, 0), (.085, .06 * e), (.05, .12 * e), (.055, .2 * e), (.105, .42 * e), (.085, .62 * e), (.045, .8 * e), (.075, .88 * e), (.085, .94 * e), (.085, e)], (o - thick / 2, y, z + h * .2), 'trim', 8)
        stand(m, F, a, b)
def roof(m):
    open_ = ('T', 'b', 'mid', 'bay')
    mould(m, [(-.10, 59.1), (-.10, 60.62), (.03, 60.68), (.03, 60.9), (-.58, 60.92), (-.58, 60.7), (-.5, 60.6), (-.5, 59.2)], *open_)
    for i in range(N):
        if KEY[i].startswith(open_): rail(m, [LINE[i], LINE[(i + 1) % N]], 59.1, 1.8)
    plate(m, LINE, 59.3, 'paving')
def front(m):
    """West front: four giant columns, each with its own piece of cornice, and a scroll buttress above it."""
    prof = [(.92, 0), (.92, .30), (.86, .36), (.91, .48), (.80, .58), (.75, .66), (.77, .72), (.70, .84)] ; top = 44.7; foot = 34.
    for x in (-8.2, -2.9, 2.9, 8.2):
        d, s = curve('W', x); n = math.hypot(1, s); nx, nd = -s / n, 1 / n; F = Mesh(); o = 1.75; hw = 1.12
        kit.box(F, -.3, o + 1.1, -hw, hw, GROUND - .5, foot - .55, 'stone', L(.03, 0)); kit.box(F, -.3, o + 1.02, -1.04, 1.04, foot - .55, foot - .42, 'trim', 0)
        body_ = [(.70 - .10 * t ** 1.8, foot + .5 + (top - .75 - foot - .5) * t) for t in np.linspace(0, 1, L(9, 3))]
        lathe(F, [(r, z + foot - .42) for r, z in prof] + body_ + [(.65, top - .72), (.65, top - .62), (.60, top - .6), (.61, top - .4), (.80, top - .24), (.80, top - .2)] if not FAR else [(.92, foot - .42), (.92, foot + .2), (.7, foot + .4)] + body_ + [(.9, top - .3)], (o, 0, 0), 'stone', L(28, 9)); kit.box(F, o - .92, o + .92, -.92, .92, top - .22, top, 'trim', L(.02, 0), True)
        path = [(-.1, -.95), (o + .85, -.95), (o + .85, .95), (-.1, .95)]; skirt(F, path, ENTAB(top, 47., .6), 'trim'); plate(F, path, top + .01, 'trim'); F.f[-1:]  # soffit
        F.add([(a, b, top + .005) for a, b in path], [[3, 2, 1, 0]], 'trim'); F.add([(a, b, 47.04) for a, b in path], [[0, 1, 2, 3]], 'stone', tint=OLD)
        kit.box(F, -.1, 1.9, -.74, .74, 47., 48.7, 'stone', L(.02, 0)); kit.box(F, -.1, 2.02, -.85, .85, 48.7, 48.95, 'trim', L(.04, 0))          # white pedestal, on it the black scroll, as high as the big windows (photos 34, 121)
        zz = [48.95, 49.2, 49.6, 50.05, 50.45, 50.75, 51.05, 51.4, 51.8, 52.15, 52.4, 52.55]; oo = [1.45, 1.68, 1.8, 1.78, 1.6, 1.3, 1.05, .9, .82, .84, .7, .4]
        run(F, [(-.1, zz[0])] + list(zip(oo, zz)) + [(-.1, zz[-1])], -.6, .6, 'stone', SOOT, 9)
        if not FAR:
            for y in (-.61, .61): a = np.linspace(0, 2.1 * math.tau, 36); r = .7 * (1 - .82 * a / a[-1]); tube(F, [(1.0 + b * math.cos(t), y, 49.78 + b * math.sin(t)) for b, t in zip(r, a)], .06, 'trim', 5, tint=SOOT)
        a = (x, d); t = (nd, -nx)                                # along the wall to the right seen from outside, in side coordinates (x, depth)
        c0, s0 = [(1, 0), (0, 1), (-1, 0), (0, -1)][3]; w = lambda p: (p[0] * c0 + p[1] * s0, p[0] * s0 - p[1] * c0); stand(m, F, w(a), w((a[0] + t[0], a[1] + t[1])))

# ---------------------------------------------------------------- drum, dome, lantern
R = 11.3; BAY = math.pi / 4
def ring(m, prof, r, mat='trim', tint=W, step=True, n=None):
    """Moulding round the drum; it breaks forward over the eight pairs of pilasters."""
    p = []
    for k in range(8):
        c = k * BAY; e = math.radians(15.2); g = math.radians(7.4); n = n or L(8, 3)
        p += [((r) * math.cos(c + a), (r) * math.sin(c + a)) for a in np.linspace(-e, e, n + 1)]
        if step: p += [((r + .28) * math.cos(c + BAY / 2 + a), (r + .28) * math.sin(c + BAY / 2 + a)) for a in np.linspace(-g, g, L(4, 2))]
    skirt(m, p, prof, mat, tint, True)
def on(m, F, deg, r):
    """Bend a piece drawn as (o, y, z) round the axis at radius r, its middle at deg."""
    w = math.radians(deg); t = Mesh(); t.join(F); t.v = [((r + o) * math.cos(w + y / r), (r + o) * math.sin(w + y / r), z) for o, y, z in t.v]; m.join(t)
def drum(m):
    S, B, T, half = 59.2, 63.2, 71.3, R * math.radians(15.2)
    ring(m, [(.42, S), (.42, 61.9), (.52, 62.0), (.52, 62.18), (.3, 62.3)] if not FAR else [(.42, S), (.42, 62.1), (.3, 62.3)], R, 'stone')
    ring(m, ENTAB(T, 73.5, .85), R); ring(m, [(.28, 73.5), (.28, 73.75), (.05, 73.8), (.05, 75.25), (.18, 75.35), (.18, 75.55), (-.7, 75.6)] if not FAR else [(.05, 73.5), (.05, 75.3), (.18, 75.55), (-.7, 75.6)], R, 'stone')
    wa, zs, r1 = 1.95, 68.3, 1.95; n = L(16, 8)
    for k in range(8):
        F = Mesh(); ys = [-half, *np.linspace(-wa, wa, n + 1), half]; at = lambda y: zs + math.sqrt(max(0, r1 ** 2 - y * y))
        for a, b in zip(ys, ys[1:]):
            if a < -wa or b > wa + 1e-6:
                F.add([(0, a, 62.2), (0, b, 62.2), (0, b, T), (0, a, T)], [[0, 1, 2, 3]], 'stone')
            else: F.add([(0, a, at(a)), (0, b, at(b)), (0, b, T), (0, a, T)], [[0, 1, 2, 3]], 'stone'); F.add([(-1.7, a, at(a)), (-1.7, b, at(b)), (0, b, at(b)), (0, a, at(a))], [[0, 1, 2, 3]], 'trim', tint=OLD)
        for y, s in ((-wa, 1), (wa, -1)): F.add([(0, y, 62.2), (-1.7, y, 62.2), (-1.7, y, zs), (0, y, zs)], [[0, 1, 2, 3][::s]], 'trim')
        F.add([(-1.7, -wa, 62.25), (0, -wa, 62.25), (0, wa, 62.25), (-1.7, wa, 62.25)], [[0, 1, 2, 3]], 'trim')
        w = Mesh(); h = window(w, 0, 1.85, 64.55, 68.05, d=.3, grid=(4, 7), frame=.3); back = [(-wa, 62.2), (wa, 62.2)] + [(y, at(y)) for y in np.linspace(wa, -wa, n + 1)]; pane(w, back, [h] if h else [], 0, 'stone'); pediment(w, 0, 2.9, 68.45, .95)
        F.join(w, (-1.7, 0, 0))
        q = np.linspace(0, math.pi, n + 1); prof = [(.0, .02), (.0, .12), (.18, .12), (.2, .16), (.42, .16), (.42, 0)] if not FAR else [(0, .1), (.42, .1)]
        F.add([(o, (r1 + g) * math.cos(t), zs + (r1 + g) * math.sin(t)) for g, o in prof for t in q], [[e * (n + 1) + j, (e + 1) * (n + 1) + j, (e + 1) * (n + 1) + j + 1, e * (n + 1) + j + 1] for e in range(len(prof) - 1) for j in range(n)], 'trim')
        kit.box(F, .1, .32, -.18, .18, zs + r1 - .02, zs + r1 + .5, 'trim', L(.03, 0))
        for y in (-wa - .22, wa + .22):
            lathe(F, [(.36, B), (.36, B + .18), (.29, B + .3), (.27, B + 2.5), (.235, zs - .55), (.29, zs - .5), (.25, zs - .42), (.37, zs - .2)] if not FAR else [(.29, B), (.25, zs - .3)], (.1, y, 0), 'trim', L(16, 5)); kit.box(F, -.3, .5, y - .42, y + .42, zs - .2, zs, 'trim', L(.02, 0), True); kit.box(F, -.3, .5, y - .42, y + .42, 62.2, B, 'trim', L(.02, 0))
        G = Mesh(); rail(G, [(-wa + .2, 0), (wa - .2, 0)], 62.3, .95, .3); F.v += [(-v, u, z) for u, v, z in G.v]; e = len(F.v) - len(G.v); F.f += [[e + a for a in f] for f in G.f]; F.m += G.m; F.s += G.s; F.t += G.t
        on(m, F, k * 45, R); P = Mesh()                          # between the bays: two pilasters in front of a flat strip
        hw = (R + .0) * math.radians(7.4); e = R * math.radians(15.2); g = R * BAY / 2
        for a, b, o in ((-(g - half) , -hw, 0), (hw, g - half, 0), (-hw, hw, .12)): F2 = [(o, a, 62.2), (o, b, 62.2), (o, b, T), (o, a, T)]; P.add(F2, [[0, 1, 2, 3]], 'stone')
        for c in (-.76, .76):
            kit.box(P, 0, .28, c - .55, c + .55, 62.3, T, 'stone', L(.015, 0)); kit.box(P, 0, .36, c - .62, c + .62, 62.3, 62.75, 'trim', L(.03, 0))
            if not FAR:
                kit.box(P, 0, .34, c - .6, c + .6, 70.15, 70.27, 'trim', .03); kit.box(P, 0, .46, c - .74, c + .74, 71.12, T, 'trim', .03)
                for r_, z, u in ((3, 70.55, .40), (2, 70.85, .47)): [ball(P, (.28, c + (j - (r_ - 1) / 2) * .42, z), (.16, .2, .2), 'trim', 6, 4) for j in range(r_)]          # leaves of the capital
                for s in (-1, 1): ball(P, (.36, c + s * .55, 71.0), (.13, .13, .13), 'trim', 7, 5)
            else: kit.box(P, 0, .42, c - .65, c + .65, 70.3, T, 'trim')
        on(m, P, k * 45 + 22.5, R)
        for c in (-.8, .8): w = math.radians(k * 45 + 22.5) + c / R; r = R - .05; lathe(m, [(.36, 0), (.36, .35), (.2, .42), (.17, .6), (.34, .95), (.36, 1.1), (.15, 1.4), (.24, 1.55), (.16, 1.75), (.02, 3.0)] if not FAR else [(.32, 0), (.2, .6), (.34, 1.), (.02, 3.)], (r * math.cos(w), r * math.sin(w), 75.5), 'trim', L(10, 4))
        F = Mesh(); h = window(F, 0, *((.95, 59.45, 61.6) if k % 2 else (.95, 60.3, 60.85)), d=.2, fill='dark', grid=None, frame=.14, wall=.45); on(m, F, k * 45, R)          # small hatch or door in the foot
def shell(z): return 10.75 * math.sqrt(max(0, 1 - ((z - 75.5) / 12.45) ** 2))
def dome(m):
    zs = 75.5 + 12.45 * np.sin(np.linspace(0, math.asin(11.75 / 12.45), L(26, 11))); A = []
    for k in range(8):
        c = k * BAY + BAY / 2; fl = L([(-9.6, 0), (-9.5, .12), (-6.6, .12), (-6.5, .22), (-3.9, .22), (-3.8, .1), (-1.6, .1), (-1.5, .3), (1.5, .3), (1.6, .1), (3.8, .1), (3.9, .22), (6.5, .22), (6.6, .12), (9.5, .12), (9.6, 0)], [(-9, 0), (-6, .2), (-2, .2), (0, .3), (2, .2), (6, .2), (9, 0)])
        A += [(c + math.radians(a), o) for a, o in fl] + [(c + math.radians(a), 0) for a in np.linspace(9.6, 35.4, L(8, 4))[1:-1]]
    n = len(A); v = [((shell(z) + o) * math.cos(a), (shell(z) + o) * math.sin(a), z) for z in zs for a, o in A]; F = Mesh()
    near = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(zs) - 1) for i in range(n)]
    s = np.array([[0] + [10.75 * (A[(i + 1) % n][0] - A[i][0]) for i in range(n)]]).cumsum(); l = np.r_[0, np.cumsum(np.hypot(np.diff(zs), np.diff([shell(z) for z in zs])))]
    for f, (j, i) in zip(near, ((j, i) for j in range(len(zs) - 1) for i in range(n))): m.add([v[a] for a in f], [[0, 1, 2, 3]], 'dome' if not A[i][1] and not A[(i + 1) % n][1] else 'trim', True, uv=[(s[i] / 6, l[j] / 6), (s[i + 1] / 6, l[j] / 6), (s[i + 1] / 6, l[j + 1] / 6), (s[i] / 6, l[j + 1] / 6)])
def lantern(m):
    n = L(32, 12); z = 87.05
    lathe(m, [(3.7, z - .2), (3.7, z), (4.0, z + .12), (4.3, z + .3), (4.35, z + .5), (4.3, z + .56), (2.0, z + .6)] if not FAR else [(3.8, z - .2), (4.3, z + .3), (4.3, z + .56), (2., z + .6)], (0, 0, 0), 'trim', n)
    ringp = [(4.18 * math.cos(a), 4.18 * math.sin(a)) for a in np.arange(n + 1) * math.tau / n]
    if not FAR:      # from far the railing is a hair; one hoop without posts hung in the air
        for h, r in ((z + .7, .03), (z + 1.65, .035)): tube(m, [(*p, h) for p in ringp], r, 'iron', 4)
        for a in np.arange(120) * math.tau / 120: tube(m, [(4.18 * math.cos(a), 4.18 * math.sin(a), z + .55), (4.18 * math.cos(a), 4.18 * math.sin(a), z + 1.65)], .016, 'iron', 3)
    b, t = 89.2, 93.1; q = [(2.02 * math.cos(a), 2.02 * math.sin(a)) for a in (np.arange(8) - .5) * BAY]; skirt(m, q, [(.12, z + .5), (.12, b), (0, b + .06), (0, t)], 'stone', W, True)
    for k in range(8):
        F = Mesh(); w = math.dist(q[0], q[1]); a, e = q[k], q[(k + 1) % 8]; pane(F, rect(w / 2 - .42, w / 2 + .42, b + .3, t - .75), [], .03, 'glass')
        if not FAR: bars(F, w / 2 - .42, w / 2 + .42, b + .3, t - .75, .05, 2, 5, r=.018); [box(F, 0, .08, y0, y1, za, zb, 'trim') for y0, y1, za, zb in ((w / 2 - .58, w / 2 - .42, b + .2, t - .6), (w / 2 + .42, w / 2 + .58, b + .2, t - .6), (w / 2 - .42, w / 2 + .42, t - .75, t - .6))]
        stand(m, F, a, e); c = (k + .5) * BAY; F = Mesh(); kit.box(F, 1.9, 2.98, -.3, .3, z + .55, b + .1, 'stone', L(.02, 0)); kit.box(F, 1.9, 2.3, -.2, .2, b, t, 'stone')
        lathe(F, [(.26, b + .1), (.26, b + .25), (.2, b + .35), (.17, t - .5), (.22, t - .45), (.28, t - .1), (.28, t)] if not FAR else [(.22, b), (.19, t)], (2.68, 0, 0), 'trim', L(12, 5)); kit.box(F, 1.9, 3.02, -.33, .33, t, t + .55, 'trim', L(.02, 0), True); kit.box(F, 1.9, 3.2, -.46, .46, t + .55, t + .75, 'trim', L(.04, 0), True)
        lathe(F, [(.22, 0), (.12, .3), (.24, .65), (.1, .95), (.15, 1.1), (.015, 2.05)], (2.75, 0, t + .75), 'trim', L(8, 4)); m.join(kit.out(Mesh(), F, (0, 0), math.degrees(c)))
    lathe(m, [(2.1, t), (2.15, t + .5), (2.6, t + .6), (2.6, t + .75), (2.05, t + .8)] if not FAR else [(2.1, t), (2.5, t + .75), (2., t + .8)], (0, 0, 0), 'trim', L(32, 8)); t += .8
    lathe(m, [(2.0 * math.cos(a) + .12, t + 2.9 * math.sin(a)) for a in np.linspace(0, 1.45, L(12, 5))] + [(.45, t + 3.0), (.42, t + 3.2), (.3, t + 3.35), (.34, t + 3.7), (.52, t + 4.15), (.5, t + 4.4), (.24, t + 4.75), (.28, t + 4.95), (.14, t + 5.15), (.04, t + 5.9)], (0, 0, 0), 'trim', L(24, 8))
    for k in range(8 if not FAR else 0): a = (k + .5) * BAY; tube(m, [((2.0 * math.cos(b) + .14) * math.cos(a), (2.0 * math.cos(b) + .14) * math.sin(a), t + 2.9 * math.sin(b)) for b in np.linspace(0, 1.4, 9)], .09, 'trim', 5)
    cross(m, (0, 0), t + 5.8, 3.0, 1.5, r=L(.05, .07))
PARTS = dict(body=(body, roof), front=(front, porch), dome=(drum, dome, lantern))
