# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palacete Ribeiro da Cunha (EmbaiXada), the shape. Plain Python with the kit's Mesh, no Blender needed: palace_test.py draws it, palace.py builds it.
Plan frame: X = depth from the front on the square, Y = along the front away from the round corner, both 0 on the wall planes (they meet in front of the tower), z over Rossio's road.
Unit frame (the kit's): o out of the wall, y to the right seen from the street, z up. A unit stands at (X, Y, z, theta): theta is where o points; front 180, corner 225, side 270 degrees.
Measured with camera fits on photos 24 and 1 (tests in cache/palace, method in palace.md), corners from map.json, ground from scan.npz."""
import math, random, sys, types, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'north'), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
try: import bpy
except ImportError: sys.modules['bpy'] = types.ModuleType('bpy')      # the kit's shapes do not use it
import numpy as np
from mesh import Mesh, box, prism, run, ball

# plan frame to the world: origin where the wall planes meet, axes the mean of front and side of map way 96494535 (they are 90.9 degrees apart)
ORIGIN = (-637.64, 554.22); EY = np.array((-.67572, .73715)); EX = np.array((.73715, .67572))
SIZE = 24.75                                                  # length of front and side from the origin
C, RW, RC = 4.0, 3.97, 4.10                                  # corner tower: centre, wall radius, radius of the column axes
COLS, BAYS = (70.8, 23.3, -23.3, -70.8), (46.5, 0., -46.5)          # degrees from the diagonal, positive towards the front
FRONT = (16.0, 12.55, 9.12); SIDE = (9.22, 12.2, 15.17, 18.0); PIERS_F, PIERS_S = (24.25, 17.85, 7.02), (7.02, 19.65, 24.28); DOOR, TRI = 21.05, 21.95
CAP = (70.05, 75.42); SILL = 2.0                              # impost of the lower and upper windows; the sill lies 2 m lower
CRUST, WOOD = 1.5, np.array((.70, .70, .665))
PLINTH, LEDGE, FRIEZE, CORNICE, PARAPET = 67.12, 72.35, 77.90, 78.42, 79.76
DOMES = ((C, C, 0), (4.0, 21.2, -.35), (22.1, 3.5, -.5), (21.2, 20.9, -.5))
FLANK, EDGE = .37, 6.64                                       # wall beside the tower lies back; it starts at the pier
RAD = math.pi / 180
def ground(L):
    """Pavement at the wall by unrolled length, from the laser."""
    return float(np.interp(L, (0, 10, 18.3, 24, 29.2, 33, 37, 41, 47.6), (65.15, 65.55, 65.8, 65.87, 65.4, 64.95, 64.45, 63.9, 63.05)))

# unrolled length L: front (0 at the neighbour) 18.33, flank, tower, flank, side to 47.5
L0 = SIZE - EDGE; AS = COLS[0]; P0 = (C + RW * math.cos((225 - AS) * RAD), C + RW * math.sin((225 - AS) * RAD)); LF = math.hypot(P0[0] - FLANK, EDGE - P0[1]); L1 = L0 + LF; LA = RW * RAD; L2 = L1 + 2 * AS * LA; L3 = L2 + LF; LEND = L3 + SIZE - EDGE; CUT = L1 + (AS - COLS[1]) * LA
Lf = lambda Y: SIZE - Y; Lt = lambda a: L1 + (AS - a) * LA; Ls = lambda X: L3 + X - EDGE
ROWS, WIDE, BASE = 12.0, 26.8, 4.4                            # painted sheet: two rows of wall (z 67.1 to 79.1), 26.8 m long, and a strip of plinth 4.4 m high
def wall_uv(L, z):
    if z < PLINTH - 1e-6: d = min(PLINTH - z, BASE - .02); return ((L if L < CUT else L - CUT) / WIDE, (BASE - d) / (2 * ROWS + BASE))
    return ((L if L < CUT else L - CUT) / WIDE, (BASE + (ROWS if L >= CUT else 0) + min(z - PLINTH, ROWS)) / (2 * ROWS + BASE))

# ------------------------------------------------ small tools
def tinted(m, k):
    k = np.broadcast_to(np.asarray(k, float), 3); m.t = [tuple(np.asarray(t) * k) for t in m.t]; return m
def bent(m, R=RW):
    m.v = [((R + o) * math.cos(y / R) - R, (R + o) * math.sin(y / R), z) for o, y, z in m.v]; return m
def turned(m, prof, c, mat='stone', n=10, a0=0, a1=360, tint=(1, 1, 1)):
    """Turned piece round the upright through c = (o, y); a0 to a1 in degrees from o."""
    whole = a1 - a0 >= 360; k = n if whole else n + 1; w = [(a0 + (a1 - a0) * i / n) * RAD for i in range(k)]; v = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for r, z in prof for a in w]
    f = [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(len(prof) - 1) for i in range(n)]; t = tint if np.ndim(tint) == 1 else [q for q in tint for _ in range(k)]
    return m.add(v, f, mat, True, t)
def bow(r, h, n):
    """Horseshoe line round (0, 0): from the right end at height -h over the top to the left end."""
    s = min(h / r, .74); a = math.asin(s); p = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(-a, math.pi + a, n + 1)]
    return [(p[0][0], -h)] + p + [(p[-1][0], -h)] if h / r > .74 else p
def arch(m, y, zc, h, prof, n=22, mat='stone', shade=None):
    """Mouldings round an arch: prof [(radius, o)...] from the inner back edge to the outer foot, all standing on the impost h below the centre."""
    rows = [bow(r, h, n) for r, _ in prof]; k = max(map(len, rows)); rows = [([q[0]] + q + [q[-1]]) if len(q) < k else q for q in rows]
    v = [(o, y + a, zc + b) for (r, o), q in zip(prof, rows) for a, b in q]; t = [(s,) * 3 for s in (shade or (1,) * len(prof)) for _ in range(k)]
    return m.add(v, [[i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1] for i in range(len(prof) - 1) for j in range(k - 1) if v[i * k + j][1:] != v[i * k + j + 1][1:]], mat, True, t)
def beads(m, y, zc, h, r0, r1, o, n, mat='stone', skip=None):
    """The row of small hanging tongues on the rim (24, 67): each stands on the outer roll and points inwards."""
    a = math.asin(min(h / r1, .74)); w = (math.pi + 2 * a) / n
    for i in range(n):
        c = -a + (i + .5) * w; p = [(r1, -.40), (r1 - .55 * (r1 - r0), -.40), (r0, 0), (r1 - .55 * (r1 - r0), .40), (r1, .40)]; q = [(r * math.cos(c + b * w), r * math.sin(c + b * w)) for r, b in p]
        if skip and skip(y + q[2][0], zc + q[2][1]): continue
        v = [(o, y + a_, zc + b_) for a_, b_ in q] + [(o + .035, y + a_, zc + b_) for a_, b_ in q]; m.add(v, [[5, 9, 8, 7, 6]] + [[j + 1, j, j + 5, j + 6] for j in range(4)], mat, False, [(.62,) * 3] * 5 + [(1.03,) * 3] * 5)
def holed(m, rect, hole, mid, put, step=.5):
    """Flat wall [y0, y1, z0, z1] round a hole (a line seen as a star from mid). put(y, z) -> (point, uv)."""
    y0, y1, z0, z1 = rect; cut = lambda p: [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for a, b in zip(p, p[1:] + p[:1]) for k in [max(1, math.ceil(math.dist(a, b) / step))] for t in range(k)]
    inner, outer = cut(hole), cut([(y0, z0), (y1, z0), (y1, z1), (y0, z1)]); ang = lambda p: math.atan2(p[1] - mid[1], p[0] - mid[0]); keys = sorted({round(ang(p), 5) for p in inner + outer})
    keys = [a for a, b in zip(keys, keys[1:] + [9]) if b - a > 1e-3]
    def ray(poly, a):
        d = (math.cos(a), math.sin(a)); best = 0
        for p, q in zip(poly, poly[1:] + poly[:1]):
            e = (q[0] - p[0], q[1] - p[1]); w = (p[0] - mid[0], p[1] - mid[1]); k = d[0] * e[1] - d[1] * e[0]
            if abs(k) < 1e-12: continue
            t, u = (w[0] * e[1] - w[1] * e[0]) / k, (w[0] * d[1] - w[1] * d[0]) / k
            if t > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, t)
        return mid[0] + d[0] * best, mid[1] + d[1] * best
    pts = [ray(inner, a) for a in keys] + [ray(outer, a) for a in keys]; n = len(keys); q = [put(*p) for p in pts]
    return m.add([p for p, _ in q], [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], 'walls', True, uv=[u for _, u in q])
def sheet(m, rect, put, step=.35):
    y0, y1, z0, z1 = rect; ys = np.linspace(y0, y1, max(1, math.ceil((y1 - y0) / step)) + 1); n = len(ys); q = [put(y, z) for z in (z0, z1) for y in ys]; m.add([p for p, _ in q], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'walls', True, uv=[u for _, u in q])
def bars(m, lines, o, w=.036, t=.05, mat='stone', tint=1.):
    """Pierced stone: every line [(y, z)...] a square bar, its face at o; no back."""
    for j, line in enumerate(lines):
        for a, b in zip(line, line[1:]):
            d = math.dist(a, b); n = ((a[1] - b[1]) / d * w / 2, (b[0] - a[0]) / d * w / 2); e = ((b[0] - a[0]) / d * w * .3, (b[1] - a[1]) / d * w * .3); a_, b_ = (a[0] - e[0], a[1] - e[1]), (b[0] + e[0], b[1] + e[1]); f = o + (j % 3) * .0015
            q = [(a_[0] - n[0], a_[1] - n[1]), (b_[0] - n[0], b_[1] - n[1]), (b_[0] + n[0], b_[1] + n[1]), (a_[0] + n[0], a_[1] + n[1])]
            m.add([(f - t, *p) for p in q] + [(f, *p) for p in q], [[4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6]], mat, False, [(.55 * tint,) * 3] * 4 + [(tint,) * 3] * 4)

# ------------------------------------------------ windows
def column(m, y, z0, z1, r=.085, o=.05, n=6, half=108):
    p = [(r * 1.55, z0), (r * 1.55, z0 + .07), (r * 1.25, z0 + .10), (r * 1.35, z0 + .15), (r, z0 + .19), (r * .92, z1 - .27), (r * 1.2, z1 - .25), (r * .95, z1 - .22), (r * 1.15, z1 - .16), (r * 1.75, z1 - .07)]
    turned(m, p, (o, y), 'stone', n, -half, half, [(k,) * 3 for k in (.9, .95, .85, .95, .97, .97, .9, .72, .8, .95)])
def impost(m, y, z, w, o0=-.02, o1=.18, dent=5):
    """Block on a capital, with its row of small teeth."""
    box(m, o0, o1, y - w, y + w, z - .055, z, 'stone', .012 if w > .2 else 0); box(m, o0, o1 - .035, y - w + .03, y + w - .03, z - .115, z - .055, 'stone', tint=(.6,) * 3)
    for i in range(dent): c = y - w + (i + .5) * 2 * w / dent; box(m, o1 - .035, o1 - .008, c - .55 * w / dent, c + .55 * w / dent, z - .105, z - .055, 'stone')
RIM = lambda r, R, back: ((r - .02, back), (r - .01, -.03), (r + .02, .045), (r + .055, .075), (r + .085, .055), (r + .095, .02), (R - .125, .02), (R - .115, .07), (R - .07, .105), (R - .02, .085), (R, .03), (R, -.04))
SH = (.62, .86, 1, 1, .8, .62, .7, .8, 1, 1, .9, .7)
def frame(m, y, half, zc, r, h, low, o=-.30, split=True):
    """White joinery: ring and bar of the round light, two leaves below."""
    arch(m, y, zc, h, ((r - .085, o), (r - .08, o + .055), (r + .005, o + .06)), 16, 'wood'); W = (.93,) * 3
    box(m, o, o + .085, y - half, y + half, -.05, .10, 'wood', .012)
    for a, b in ((-half, -half + .085), (half - .085, half)): box(m, o, o + .055, y + a, y + b, low, -.05, 'wood')
    box(m, o, o + .055, y - half + .085, y + half - .085, low, low + .19, 'wood')
    if split: box(m, o, o + .085, y - .055, y + .055, low + .02, -.05, 'wood', .015, tint=W)
def glass(m, y, half, zc, r, h, low, o=-.275):
    q = bow(r - .06, h - .06, 18); m.add([(o, y, zc)] + [(o, y + a, zc + b) for a, b in q], [[0, i, i + 1] for i in range(1, len(q))] + [[0, len(q), 1]], 'glass', False)
    m.add([(o, y - half + .05, low + .1), (o, y + half - .05, low + .1), (o, y + half - .05, 0), (o, y - half + .05, 0)], [[0, 1, 2, 3]], 'glass')
def jambs(m, y0, y1, z0, z1, back=-.30, fr=.02):
    m.add([(back, y0, z0), (fr, y0, z0), (fr, y0, z1), (back, y0, z1)], [[3, 2, 1, 0]], 'stone', tint=[(.62,) * 3, (.92,) * 3, (.92,) * 3, (.62,) * 3]); m.add([(back, y1, z0), (fr, y1, z0), (fr, y1, z1), (back, y1, z1)], [[0, 1, 2, 3]][:0] + [[0, 3, 2, 1][::-1]], 'stone', tint=[(.62,) * 3, (.92,) * 3, (.92,) * 3, (.62,) * 3])
def bracket(m, y, z, w=.13):
    for a, b, d, k in ((-.11, 0, .15, 1), (-.20, -.11, .11, .92), (-.27, -.20, .06, .85)): box(m, -.02, d, y - w * k, y + w * k, z + a, z + b, 'stone', tint=(.85 + .1 * k,) * 3)
def soffit(m, y0, y1, back=-.30, o=.06, top=0.): box(m, back, o, y0, y1, -.115, top, 'stone', tint=(.72,) * 3)
def window():
    """A window of the long walls and, bent, of the tower; z 0 is the top of the imposts."""
    m, g = Mesh(), Mesh(); zc, h, r, R = .43, .43, .62, .95
    arch(m, 0, zc, h, RIM(r, R, -.30), 20, shade=SH); beads(m, 0, zc, h, R - .235, R - .118, .02, 27)
    for s in (-1, 1): column(m, s * .755, -SILL, -.055); impost(m, s * .765, 0, .185, dent=4); bracket(m, s * .755, -SILL - .15); soffit(m, *sorted((s * .44, s * .70)))
    jambs(m, -.66, .66, -SILL, -.1); m.add([(-.3, -.70, -SILL), (.03, -.70, -SILL), (.03, .70, -SILL), (-.3, .70, -SILL)], [[0, 1, 2, 3]], 'stone')
    frame(m, 0, .66, zc, r, h, -SILL); glass(g, 0, .66, zc, r, h, -SILL); return m, g
def window_hole(): return [(-.655, -SILL), (.655, -SILL), (.655, 0)] + [(a, .43 + b) for a, b in bow(.80, .43, 12)] + [(-.655, 0)]
def triple():
    """Three-part window over the entrance and at the far end of the side."""
    m, g = Mesh(), Mesh(); R, Rs = .87, .50; main = lambda y, z: math.hypot(y, z - .46) < R - .02
    arch(m, 0, .46, .46, RIM(.56, R, -.30), 20, shade=SH); beads(m, 0, .46, .46, R - .235, R - .118, .02, 25)
    for s in (-1, 1):
        arch(m, s * 1.07, .31, .31, RIM(.225, Rs, -.30), 14, shade=SH); beads(m, s * 1.07, .31, .31, Rs - .215, Rs - .118, .02, 15, skip=main)
        column(m, s * .735, -SILL, -.055); impost(m, s * .735, 0, .185, dent=4); column(m, s * 1.41, -SILL, -.055); impost(m, s * 1.41, 0, .185, dent=4); soffit(m, *sorted((s * .42, s * .92))); soffit(m, *sorted((s * 1.22, s * 1.42)))
        jambs(m, *sorted((s * .83, s * 1.33)), -SILL, -.1); frame(m, s * 1.08, .25, .31, .225, .31, -SILL, split=False); glass(g, s * 1.08, .25, .31, .225, .31, -SILL)
    jambs(m, -.65, .65, -SILL, -.1); [m.add([(.02, s * .74 - .09, -SILL), (.02, s * .74 + .09, -SILL), (.02, s * .74 + .09, -.1), (.02, s * .74 - .09, -.1)], [[0, 1, 2, 3]], 'stone', tint=(.75,) * 3) for s in (-1, 1)]
    m.add([(-.3, -1.4, -SILL), (.03, -1.4, -SILL), (.03, 1.4, -SILL), (-.3, 1.4, -SILL)], [[0, 1, 2, 3]], 'stone'); frame(m, 0, .65, .46, .56, .46, -SILL); glass(g, 0, .65, .46, .56, .46, -SILL); return m, g
def union(circles, half, low, n=28):
    """Outline round several arches, seen as a star from the middle of the impost line."""
    out = []
    for a in np.linspace(0, math.pi, n + 1):
        d = (math.cos(a), math.sin(a)); best = .1
        for y, z, r in circles:
            b = d[0] * y + d[1] * z; k = b * b - (y * y + z * z - r * r)
            if k > 0: best = max(best, b + math.sqrt(k))
        out.append((d[0] * best, d[1] * best))
    return [(-half, low), (half, low), (half, -.02)] + out + [(-half, -.02)]
def triple_hole(): return union(((0, .46, .72), (1.07, .31, .37), (-1.07, .31, .37)), 1.325, -SILL)
DZ = -2.70                                                    # foot of the entrance columns, below the impost
def entrance(floor):
    """Three horseshoe arches on two columns and two notched piers (24, 67). floor: pavement, below the impost."""
    m, g = Mesh(), Mesh(); R, Rs = 1.24, .67; main = lambda y, z: math.hypot(y, z - .56) < R - .02; back = -.42; o = .10
    arch(m, 0, .56, .56, RIM(.92, R, back), 26, shade=SH); beads(m, 0, .56, .56, R - .25, R - .118, .02, 29, skip=lambda y, z: abs(y) < .16)
    prism(m, [(-.13, 1.40), (.13, 1.40), (.21, 1.86), (.10, 1.98), (-.10, 1.98), (-.21, 1.86)], -.05, .24, 'stone', .04); ball(m, (.24, 0, 1.70), (.05, .11, .14), 'stone', 8, 5); [ball(m, (.23, s * .10, 1.86), (.04, .06, .06), 'stone', 6, 4) for s in (-1, 1)]
    for s in (-1, 1):
        arch(m, s * 1.66, .42, .42, RIM(.37, Rs, back), 18, shade=SH); beads(m, s * 1.66, .42, .42, Rs - .225, Rs - .118, .02, 19, skip=main)
        column(m, s * 1.10, DZ, -.05, .15, o, 12, 180); impost(m, s * 1.10, 0, .29, -.30, .32, 9); soffit(m, *sorted((s * .72, s * 1.36)), back); soffit(m, *sorted((s * 1.93, s * 2.12)), back, top=.06)
        impost(m, s * 2.16, 0, .22, -.05, .22, 6); box(m, back, .06, *sorted((s * 2.02, s * 2.30)), DZ, -.40, 'stone'); box(m, back, -.03, *sorted((s * 2.02, s * 2.30)), -.40, -.05, 'stone', tint=(.7,) * 3); turned(m, [(.13, -.40), (.12, -.34), (.15, -.2), (.21, -.10)], (.0, s * 2.16), 'stone', 8, -100, 100, [(.8,) * 3, (.6,) * 3, (.8,) * 3, (1,) * 3])
        for i in range(12): z = DZ + .06 + i * .192; box(m, .06, .10, *sorted((s * 2.05, s * 2.27)), z, z + .10, 'stone', .012)
        box(m, back, .06, *sorted((s * 1.30, s * 2.34)), floor - .3, DZ + .02, 'stone', .02); box(m, back + .06, .30, *sorted((s * .88, s * 1.36)), floor - .3, DZ + .02, 'stone', .025); box(m, back + .06, .34, *sorted((s * .84, s * 1.40)), DZ - .10, DZ + .02, 'stone', .02)      # dado and pedestal
        frame(m, s * 1.66, .37, .42, .37, .42, DZ, back, split=False); glass(g, s * 1.66, .37, .42, .37, .42, DZ, back + .02)
    W = (.055, .034, .022); inner = lambda p: [q if i else q for i, q in enumerate(p)]
    arch(m, 0, .56, .56, ((.84, back), (.85, back + .06), (.93, back + .06)), 20, 'wood'); m.t[-3 * 21:] = [W] * (3 * 21); box(m, back, back + .10, -.95, .95, -.10, .08, 'wood', .01, tint=W)
    q = bow(.86, .50, 18); g.add([(back + .03, 0, .56)] + [(back + .03, a, .56 + b) for a, b in q], [[0, i, i + 1] for i in range(1, len(q))] + [[0, len(q), 1]], 'glass')
    for s in (-1, 1):      # leaves standing open against the sides
        box(m, -1.25, back, *sorted((s * .93, s * .86)), floor + .32, -.10, 'wood', tint=W); [box(m, -1.12, back - .10, *sorted((s * .86, s * .84)), a, b, 'wood', .012, tint=tuple(1.7 * k for k in W)) for a, b in ((floor + .5, floor + 1.3), (floor + 1.45, floor + 2.6), (floor + 2.75, -.35))]
    for i in range(4): box(m, -1.5, back + .30 - .32 * i if i else .02, -1.0, 1.0, floor + .16 * i - .16, floor + .16 * i + (0 if i else .05), 'stone', .01, tint=(.8 - .08 * i,) * 3)
    return m, g
def entrance_hole(floor): return union(((0, .56, 1.08), (1.66, .42, .54), (-1.66, .42, .54)), 2.1, floor - .2)

# ------------------------------------------------ balconies and vents
def lace(w, h, side=False):
    """Interlaced pattern of a balcony panel (24), w and h half sizes."""
    k = h / .30; oct_ = [(.21 * k * math.cos(a * math.pi / 4 + math.pi / 8), .21 * k * math.sin(a * math.pi / 4 + math.pi / 8)) for a in range(9)]; dia = [(.10 * k, 0), (0, .10 * k), (-.10 * k, 0), (0, -.10 * k), (.10 * k, 0)]
    if side: return [oct_, dia] + [[oct_[i], (math.copysign(w, oct_[i][0]), math.copysign(h, oct_[i][1]))] for i in (0, 3, 4, 7)] + [[oct_[i], (oct_[i][0], math.copysign(h, oct_[i][1]))] for i in (1, 2, 5, 6)]
    l = [oct_, dia] + [[oct_[i], (oct_[i][0] + math.copysign(.06, oct_[i][0]), math.copysign(h, oct_[i][1]))] for i in (1, 2, 5, 6)]
    for s in (-1, 1):
        for t in (-1, 1): l += [[(s * .20 * k, t * .08 * k), (s * .36 * k, t * .24 * k), (s * (w - .17), t * .24 * k), (s * (w - .07), t * h)], [(s * .16 * k, t * h), (s * .40 * k, t * .10 * k), (s * (w - .20), t * .10 * k), (s * (w - .10), t * .18 * k), (s * w, t * .18 * k)], [(s * .52 * k, t * .24 * k), (s * .52 * k, t * h)]]
        l += [[(s * .30 * k, 0), (s * .42 * k, .10 * k)], [(s * .30 * k, 0), (s * .42 * k, -.10 * k)], [(s * (w - .20), .10 * k), (s * (w - .20), -.10 * k)], [(s * (w - .10), .18 * k), (s * (w - .10), -.18 * k)], [(s * (w - .20), 0), (s * w, 0)]]
    return l
def balcony(half, d, panels, feet, arc=0.):
    """Pierced stone balcony on scroll brackets; z 0 is the top of the ledge slab. arc: radius of the wall it bends with."""
    m = Mesh(); loop = lambda p: p + [p[0]]; st = .35 if arc else 9
    slab = [(-.05, -.30), (d - .14, -.30), (d - .12, -.21), (d - .02, -.19), (d + .02, -.12), (d + .07, -.10), (d + .07, -.02), (d + .02, .0), (-.05, .0)]; run(m, slab, -half - .08, half + .08, 'stone', step=st)
    n = int(2 * half / .15); [box(m, d - .10, d - .015, c - .045, c + .045, -.30, -.19, 'stone', tint=(.8,) * 3) for c in (np.arange(n) + .5) * 2 * half / n - half]
    for s in (-1, 1): k = int(d / .15); [box(m, c - .045, c + .045, *sorted((s * (half - .10), s * (half + .03))), -.30, -.19, 'stone', tint=(.8,) * 3) for c in (np.arange(k) + .5) * (d - .1) / k]
    def rail(o0, o1, y0, y1): run(m, loop([(o1, .70), (o1 + .03, .73), (o1 + .03, .79), (o1 - .02, .82), (o0, .82), (o0 - .03, .73), (o0, .70)]), y0, y1, 'crust', step=st); run(m, loop([(o1, .0), (o1, .10), (o0, .10), (o0, .0)]), y0, y1, 'stone', step=st)
    rail(d - .13, d, -half - .03, half + .03); post = np.linspace(-half + .07, half - .07, panels + 1); w = (post[1] - post[0]) / 2 - .09
    for p in post: box(m, d - .15, d + .015, p - .09, p + .09, .0, .72, 'stone', .015, True)
    for a, b in zip(post, post[1:]): bars(m, [[(y + (a + b) / 2, z + .40) for y, z in l] for l in lace(w, .30)], d - .035)
    for s in (-1, 1):      # the two ends
        e = Mesh(); u = (d - .15) / 2; bars(e, [[(y, z + .40) for y, z in l] for l in lace(u, .30, True)], -.035); box(e, -.13, .02, -u - .05, u, .70, .82, 'crust', .02); box(e, -.13, 0, -u - .05, u, 0, .10, 'stone')
        e.v = [(u - s * y, s * (half - .02 + o), z) for o, y, z in e.v] if s > 0 else [(u + y * 1, -(half - .02 + o), z) for o, y, z in e.v]
        m.join(e)
    step = [(0, -.29), (d - .16, -.29), (d - .16, -.40), (d - .27, -.44), (d - .27, -.55), (d - .40, -.60), (d - .40, -.70), (d - .52, -.76), (d - .52, -.86), (.10, -.96), (.08, -1.06), (0, -1.12)]
    for y in feet:
        for s in (-1, 1): m.add([(o, y + s * .105, z) for o, z in step], [list(range(len(step)))[::-s]], 'stone', tint=(.8,) * 3)
        k = len(step); m.add([(o, y - .105, z) for o, z in step] + [(o, y + .105, z) for o, z in step], [[i, k + i, k + i + 1, i + 1][::-1] for i in range(1, k - 1)], 'stone', tint=(.86,) * 3)
    return bent(m, arc) if arc else m
VENT = [(-.62, 0), (-.2, 0), (.2, 0), (.62, 0), (.60, .07), (.44, .15), (.42, .33), (.24, .43), (.09, .46), (0, .55), (-.09, .46), (-.24, .43), (-.42, .33), (-.44, .15), (-.60, .07)]
def vent(arc=0.):
    """Honeycomb stone grille of the base, z 0 its lower edge; behind it a dark shaft."""
    m = Mesh(); n = len(VENT); m.add([(.0, *p) for p in VENT] + [(-.16, *p) for p in VENT], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'stone', tint=[(.8,) * 3] * n + [(.35,) * 3] * n); m.add([(-.15, *p) for p in VENT], [list(range(n))], 'rooms', uv=[(.97, .03)] * n)
    r = .105; seen = set(); lines = []; inside = lambda p, k=1.: _in([(a * k, (b - .25) * k + .25) for a, b in VENT], p)
    for i in range(-4, 5):
        for j in range(-1, 6):
            c = (i * r * math.sqrt(3) + (j % 2) * r * math.sqrt(3) / 2, j * r * 1.5 + .02); hx = [(c[0] + r * math.sin(a * math.pi / 3), c[1] + r * math.cos(a * math.pi / 3)) for a in range(7)]
            for a, b in zip(hx, hx[1:]):
                k = (round((a[0] + b[0]) * 50), round((a[1] + b[1]) * 50))
                if k in seen or not (inside(a, .99) or inside(b, .99)): continue
                seen.add(k); a, b = [_clip(q, p) for p, q in ((a, b), (b, a))][::-1] if not (inside(a) and inside(b)) else (a, b)
                if math.dist(a, b) > .015: lines.append([a, b])
    bars(m, lines, -.02, .034, .05); [bars(m, [[(.045 * math.cos(t) + c[0], .045 * math.sin(t) + c[1]) for t in np.linspace(0, math.tau, 5)]], -.035, .016, .03) for c in ((0, .335), (-.18, .175), (.18, .175), (0, .175), (.36, .175), (-.36, .175)) if inside(c, .8)]
    return bent(m, arc) if arc else m
def _in(poly, p):
    c = False
    for (a, b), (d, e) in zip(poly, poly[1:] + poly[:1]):
        if (b > p[1]) != (e > p[1]) and p[0] < (d - a) * (p[1] - b) / (e - b) + a: c = not c
    return c
def _clip(a, b):
    """End of the line a-b (a inside) at the edge of the opening."""
    if _in(VENT, b): return b
    if not _in(VENT, a): a, b = b, a
    lo, hi = 0., 1.
    for _ in range(14): t = (lo + hi) / 2; lo, hi = (t, hi) if _in(VENT, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) else (lo, t)
    return a[0] + (b[0] - a[0]) * hi, a[1] + (b[1] - a[1]) * hi

# ------------------------------------------------ piers, columns, turrets, domes, merlons
def pier():
    """Toothed quoins between the wall fields, z absolute."""
    m = Mesh(); rnd = random.Random(26); box(m, -.52, .06, -.30, .30, 67.05, 78.5, 'stone', .01, tint=(.93,) * 3)
    for i in range(15): z = 67.32 + i * .685; k = rnd.uniform(.93, 1.05); box(m, -.52, .115 + rnd.uniform(-.004, .004), -.365, .365, z, z + .34, 'stone', .018, tint=(k, k * rnd.uniform(.985, 1.), k * rnd.uniform(.95, .99)))
    box(m, -.52, .17, -.42, .42, 62.0, 66.30, 'stone', .02, tint=(.9,) * 3); box(m, -.52, .12, -.38, .38, 66.30, 67.05, 'stone', .02); return m
def needle(m, z, k=1., n=8, mat='crust'):
    p = [(.24, 0), (.25, .05), (.12, .09), (.09, .17), (.12, .22), (.18, .25), (.17, .30), (.08, .33), (.07, .42), (.125, .50), (.12, .57), (.07, .66), (.055, .78), (.03, 1.4), (.004, 2.02)]
    turned(m, [(r * k, z + h * k) for r, h in p], (0, 0), mat, n, tint=[(q,) * 3 for q in (1.5, 1.5, .9, 1.2, 1.4, 1.5, 1.4, 1., 1.3, 1.5, 1.5, 1.4, 1.5, 1.5, 1.5)])
def slots(m, r, z, h, n=4):
    for i in range(n):
        a = (i * 360 / n + 45) * RAD; c, s = math.cos(a), math.sin(a); q = [(r + .012, -.055, z), (r + .012, .055, z), (r - .05, .055, z + h), (r - .05, -.055, z + h)]; m.add([(c * o - s * y, s * o + c * y, w) for o, y, w in q], [[0, 1, 2, 3]], 'crust', tint=(.05,) * 3)
def turret():
    """Square one over a pier, z 0 its foot on the cornice."""
    m = Mesh(); q = lambda h, o, z0, z1, b=.012, t=1.: box(m, -h, h, -h, h, z0, z1, 'crust', b, True, tint=(t,) * 3)
    for h, z0, z1, t in ((.36, -.5, 1.02, 1.35), (.42, 1.02, 1.08, 1.2), (.47, 1.08, 1.17, 1.3), (.37, 1.17, 1.62, 1.35), (.44, 1.62, 1.70, 1.15), (.52, 1.70, 1.80, 1.2), (.60, 1.80, 1.90, 1.05), (.655, 1.90, 2.0, .95)): q(h, 0, z0, z1, .015, t)
    turned(m, [(.47, 2.0), (.52, 2.06), (.52, 2.16), (.49, 2.17), (.50, 2.36), (.47, 2.37), (.44, 2.56), (.36, 2.68), (.24, 2.78)], (0, 0), 'crust', 12, tint=[(k,) * 3 for k in (.8, 1.2, 1.2, .8, 1.3, .8, 1.3, 1.4, 1.4)]); slots(m, .49, 2.36, .22); needle(m, 2.77, 1.09); return m
def tower_column():
    """Slim engaged column through both floors with its turret; z absolute, o 0 the axis."""
    m = Mesh(); low = [(.40, 62.8), (.40, 66.12), (.36, 66.2), (.33, 66.3), (.33, 66.98), (.37, 67.04), (.35, 67.14), (.29, 67.2), (.275, 67.3), (.262, 71.38), (.30, 71.42), (.30, 71.47), (.265, 71.52), (.285, 71.95), (.36, 72.18), (.36, 72.26)]
    turned(m, low, (0, 0), 'stone', 9, -118, 118, [(k,) * 3 for k in (.8, .85, .95, .9, .95, 1, .95, .9, 1, 1, .95, .9, .74, .8, .95, .9)])
    up = [(.42, 72.30), (.50, 72.40), (.50, 72.50), (.42, 72.54), (.35, 72.60), (.33, 72.66), (.33, 73.52), (.37, 73.57), (.37, 73.66), (.30, 73.72), (.27, 73.82), (.255, 77.60), (.29, 77.64), (.29, 77.70), (.25, 77.72), (.27, 78.04), (.34, 78.18), (.30, 78.24), (.27, 78.28), (.27, 78.44), (.36, 78.56), (.40, 78.64), (.52, 78.74), (.56, 78.86), (.56, 78.98), (.44, 79.06)]
    turned(m, up, (0, 0), 'stone', 9, -118, 118, [(k,) * 3 for k in (.6, .75, .95, .8, .9, .95, 1, 1, 1, .9, .95, 1, .95, .9, .72, .8, .95, .9, .9, .8, .62, .58, .6, .55, .5, .6)])
    top = [(.44, 79.06), (.36, 79.16), (.285, 79.20), (.28, 80.20), (.35, 80.24), (.38, 80.33), (.32, 80.38), (.31, 80.62), (.40, 80.68), (.49, 80.76), (.49, 80.85), (.45, 80.88), (.46, 81.12), (.50, 81.17), (.50, 81.27), (.465, 81.30), (.47, 81.58), (.45, 81.59), (.45, 81.84), (.425, 81.85), (.38, 82.1), (.26, 82.28)]
    turned(m, top, (0, 0), 'crust', 12, tint=[(k,) * 3 for k in (.6, .8, 1., 1.35, 1.3, 1.2, .8, 1.2, .9, 1.1, 1.1, .8, 1.2, 1.2, 1.1, .7, 1.3, .7, 1.35, .7, 1.4, 1.4)]); slots(m, .455, 81.80, .26); needle(m, 82.26, 1.17); return m
MERLON = [(.40, 0), (.44, .20), (.33, .20), (.37, .41), (.26, .41), (.30, .61), (.19, .61), (.22, .79), (.115, .79), (.16, .97)]
def merlon():
    m = Mesh(); half = [(y, z) for y, z in MERLON]; p = half + [(-y, z) for y, z in half[::-1]]; n = len(p); d = .13; k = [(1.25 - .55 * z,) * 3 for _, z in p]
    for s in (-1, 1): f = [[i, i + 1, n - 2 - i, n - 1 - i][::s] for i in range(0, len(half) - 1)]; m.add([(s * d, *q) for q in p], [g for g in f if len(set(g)) == 4], 'crust', tint=k)
    m.add([(-d, *q) for q in p] + [(d, *q) for q in p], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'crust', tint=[tuple(.8 * c for c in q) for q in k] * 2); return m
DOME = ((2.80, 79.3), (2.88, 80.5), (2.94, 81.4), (2.94, 82.1), (2.87, 82.7), (2.73, 83.22), (2.52, 83.72), (2.21, 84.20), (1.80, 84.62), (1.32, 84.94), (.82, 85.14), (.36, 85.24))
def dome(low=False):
    """Melon dome of twelve lobes with a rounded rib between them; the relief of each lobe is in the picture (u across a lobe, v along its line)."""
    m = Mesh(); x = np.array((0, .055, .10, .15, .5, .85, .90, .945)); prof = DOME[::2] + DOME[-1:] if low else DOME; x = np.array((0, .09, .5, .91)) if low else x; s = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])]; s /= s[-1]; bulge = lambda t: .10 * math.exp(-(min(t, 1 - t) / .085) ** 4) + .05 * math.sin(math.pi * t) ** 2 * (1 if .12 < t < .88 else 0)
    for k in range(12):
        t = np.r_[x, 1.]; v = [((r + bulge(q) * min(1, r / 1.3)) * math.cos((k + q) * 30 * RAD), (r + bulge(q) * min(1, r / 1.3)) * math.sin((k + q) * 30 * RAD), z) for r, z in prof for q in t]; n = len(t)
        m.add(v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n - 1)], 'dome', True, uv=[(q, h) for h in s for q in t])
    fin = [(r, 85.16 + (z - 84.96) * 1.078) for r, z in ((.50, 84.96), (.52, 85.06), (.40, 85.14), (.26, 85.22), (.24, 85.34), (.36, 85.40), (.36, 85.50), (.22, 85.58), (.17, 85.74), (.19, 86.05), (.30, 86.20), (.33, 86.34), (.27, 86.52), (.19, 86.66), (.10, 87.7), (.055, 88.45), (.05, 88.5), (.05, 88.78), (.01, 88.86))]; top = [(1.5, 1.5, 1.46)] * 15 + [(.5, .22, .12)] * 4
    turned(m, fin, (0, 0), 'crust', 7 if low else 12, tint=top); return m

# ------------------------------------------------ the long mouldings
def path(steps=.105):
    """Line of the wall in plan, from the neighbour along the front, round the corner and along the side: [(X, Y, L)...]; steps: how far the piers push it out."""
    p = [(0, SIZE, 0)]
    for c in PIERS_F: p += [(0, c + .38), (-steps, c + .38), (-steps, c - .38), (0 if c != PIERS_F[-1] else FLANK, c - .38)] if c != PIERS_F[0] else [(0, c + .38), (-steps, c + .38), (-steps, c - .38), (0, c - .38)]
    arc_ = [(C + RW * math.cos((225 - a) * RAD), C + RW * math.sin((225 - a) * RAD)) for a in np.linspace(AS, -AS, 31)]; p += arc_
    q = [(FLANK, PIERS_S[0] - .38)]
    for i, c in enumerate(PIERS_S): q += ([(0, c - .38)] if i else []) + [(-steps, c - .38), (-steps, c + .38), (0, c + .38)]
    p += [(b, a) for a, b in q] + [(SIZE, 0)]; return [(a[0], a[1]) for a in p]
def back(): return [(SIZE, 0), (SIZE, SIZE), (0, SIZE)]
def sweep(m, line, prof, mat='stone', tint=None, scale=2.4):
    p = np.array(line, float); d = np.diff(p, axis=0); ln = np.linalg.norm(d, axis=1); d /= ln[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); a, b = np.vstack([n[:1], n]), np.vstack([n, n[-1:]]); mi = (a + b) / np.maximum(1 + (a * b).sum(1), .2)[:, None]; L = np.r_[0, np.cumsum(ln)]
    s = np.r_[0, np.cumsum([math.dist(x, y) for x, y in zip(prof, prof[1:])])]; k = len(prof); v = [(p[i, 0] + o * mi[i, 0], p[i, 1] + o * mi[i, 1], z) for i in range(len(p)) for o, z in prof]; t = [(q,) * 3 for q in (tint or (1,) * k)] * len(p)
    return m.add(v, [[i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1] for i in range(len(p) - 1) for j in range(k - 1)], mat, True, t, uv=[(L[i] / scale, s[j] / scale) for i in range(len(p)) for j in range(k)])
def along(line, pitch, o, skip=()):
    """Places on the line every pitch metres, o in front of it: (X, Y, angle outwards)."""
    out = []; p = np.array(line, float); d = np.diff(p, axis=0); ln = np.linalg.norm(d, axis=1); L = np.r_[0, np.cumsum(ln)]; n = round(L[-1] / pitch)
    for s in (np.arange(n) + .5) * L[-1] / n: i = min(np.searchsorted(L, s) - 1, len(ln) - 1); e = d[i] / ln[i]; q = p[i] + e * (s - L[i]) + np.array((e[1], -e[0])) * o; ln[i] > .15 or None; out.append((q[0], q[1], math.atan2(-e[0], e[1])))
    return out
def teeth(m, line, pitch, o, w, z0, z1, d, tint=.8, studs=False):
    for X, Y, a in along(line, pitch, o):
        c, s = math.cos(a), math.sin(a); put = lambda q: [(X + c * u - s * y, Y + s * u + c * y, z) for u, y, z in q]; h = w / 2
        if studs: m.add(put([(0, -h, z0), (0, h, z0), (0, h, z1), (0, -h, z1), (d, 0, (z0 + z1) / 2)]), [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'crust', True, tint=(tint,) * 3)
        else: m.add(put([(0, -h, z0 + .02), (d, -h, z0), (d, h, z0), (0, h, z0 + .02), (0, -h, z1), (d, -h, z1), (d, h, z1), (0, h, z1)]), [[1, 2, 6, 5], [0, 1, 5, 4], [2, 3, 7, 6], [0, 3, 2, 1]], 'stone', tint=[(.55 * tint,) * 3, (tint,) * 3, (tint,) * 3, (.55 * tint,) * 3] * 2)
def mouldings():
    m = Mesh(); p = path(); plain = path(.0); b = back(); allround = p + b[1:]
    fronts = [plain_bit for plain_bit in cuts(p)]
    door = lambda f, cap: [f] if cap == CAP[1] else without(f)
    for f, cap in [(g, cap) for f in fronts for cap in CAP for g in door(f, cap)]:      # sills run between piers and columns only
        z = cap - SILL; sweep(m, f, [(-.02, z - .16), (.05, z - .15), (.06, z - .10), (.10, z - .08), (.12, z - .02), (.11, z), (-.02, z + .004)], tint=(.6, .75, .8, .95, 1, 1.02, .9))
    for f in without(p): sweep(m, f, [(.03, PLINTH - .10), (.06, PLINTH - .06), (.085, PLINTH - .02), (.075, PLINTH + .015), (-.01, PLINTH + .03)], tint=(.75, .85, 1, 1, .92))
    sweep(m, p, [(0, LEDGE - .10), (.03, LEDGE - .08), (.03, LEDGE + .06), (.16, LEDGE + .07), (.18, LEDGE + .10), (.18, LEDGE + .16), (.13, LEDGE + .19), (.11, LEDGE + .24), (.05, LEDGE + .28), (-.01, LEDGE + .30)], tint=(.8, .8, .5, .55, .8, .95, .8, .75, .8, .85)); teeth(m, p, .165, .03, .095, LEDGE - .05, LEDGE + .07, .115)
    sweep(m, p, [(0, FRIEZE - .01), (.05, FRIEZE + .01), (.05, FRIEZE + .06), (.02, FRIEZE + .08), (.02, FRIEZE + .11), (.07, FRIEZE + .14), (.07, FRIEZE + .19), (0, FRIEZE + .21)], tint=(.7, .85, 1, .7, .7, .9, 1, .85))
    cor = [(.0, CORNICE - .06), (.05, CORNICE - .04), (.06, CORNICE + .16), (.24, CORNICE + .17), (.26, CORNICE + .22), (.36, CORNICE + .27), (.38, CORNICE + .34), (.46, CORNICE + .38), (.47, CORNICE + .48), (.40, CORNICE + .54), (.16, CORNICE + .62)]; sweep(m, allround, cor[:4], tint=(.8, .75, .45, .5)); sweep(m, allround, cor[3:-1], 'crust', tint=(.5, .75, .6, .8, .7, .8, .6)); teeth(m, p, .185, .06, .11, CORNICE, CORNICE + .165, .15, .72)
    par = [(.40, CORNICE + .54), (.16, CORNICE + .62), (.10, CORNICE + .66), (.10, CORNICE + .74), (.02, CORNICE + .77), (.0, PARAPET - .16), (.06, PARAPET - .12), (.08, PARAPET - .04), (.05, PARAPET), (-.32, PARAPET + .01), (-.34, PARAPET - .5)]; sweep(m, allround, par, 'crust', tint=(.55, .55, .8, .7, .75, 1.05, .85, .8, .6, .6, .8)); teeth(m, p, .5, .0, .15, PARAPET - .46, PARAPET - .31, .065, 1.1, True)
    return m
def without(p, half=2.32):
    """The line, or its two pieces if it passes the entrance."""
    for i, (a, b) in enumerate(zip(p, p[1:])):
        if abs(a[0]) < .01 and abs(b[0]) < .01 and a[1] > DOOR > b[1]: return [q for q in (p[:i + 1] + [(0, DOOR + half)], [(0, DOOR - half)] + p[i + 1:])]
    return [p]
def cuts(p):
    """The line without piers and tower columns."""
    keep = []; run_ = []
    near = [(C + RC * math.cos((225 - a) * RAD), C + RC * math.sin((225 - a) * RAD)) for a in COLS]
    for a, b in zip(p, p[1:]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); bad = min(a[0], b[0], a[1], b[1]) < -.01 or min(math.dist(mid, q) for q in near) < .30
        if bad:
            if len(run_) > 1: keep.append(run_)
            run_ = []
        else: run_ = run_ or [a]; run_.append(b)
    if len(run_) > 1: keep.append(run_)
    return [r for r in keep if sum(math.dist(a, b) for a, b in zip(r, r[1:])) > .2]

# ------------------------------------------------ walls, rooms, roof
def spot(kind, at, o=0.):
    """Place in plan of a unit on the front (Y), the side (X) or the tower (degrees)."""
    if kind == 'f': return (-o, at, 180 * RAD)
    if kind == 's': return (at, -o, 270 * RAD)
    a = (225 - at) * RAD; return (C + (RW + o) * math.cos(a), C + (RW + o) * math.sin(a), a)
def walls():
    m = Mesh(); d = .05
    def flat(kind, out=0., end=9e9):      # end: the first bay of the tower stops just short of the sheet's second row
        if kind == 'f': return lambda y, z: ((-out, -y, z), wall_uv(Lf(-y), z))      # y: kit's, to the right
        if kind == 's': return lambda y, z: ((y, -out, z), wall_uv(Ls(y), z))
        return lambda y, z: ((C + (RW + out) * math.cos(225 * RAD + y / RW), C + (RW + out) * math.sin(225 * RAD + y / RW), z), wall_uv(min(L1 + AS * LA + y, end), z))
    shift = lambda h, y, z: [(a + y, b + z) for a, b in h]; mid = LEDGE + .15; top = CORNICE + .1
    def bay(kind, y0, y1, c, over, low='vent'):
        """One field of wall: plinth, lower and upper storey."""
        g = ground({'f': lambda y: Lf(-y), 's': Ls, 't': lambda y: L1 + AS * LA + y}[kind](c)) - .9; end = CUT - 1e-4 if kind == 't' and c < -.1 else 9e9; P, Q = flat(kind, 0., end), flat(kind, d, end)
        if low == 'vent': holed(m, (y0, y1, 65.0, PLINTH), shift(VENT, c, 66.13), (c, 66.35), Q); sheet(m, (y0, y1, g, 65.0), Q)
        elif low == 'cellar': z0 = g + 1.35; holed(m, (y0, y1, g, PLINTH), shift(cellar_hole(66.72 - z0), c, z0), (c, (z0 + 66.72) / 2), Q)
        elif low == 'plain': sheet(m, (y0, y1, g, PLINTH), Q)
        for i, (z0, z1) in enumerate(((PLINTH, mid), (mid, top))):
            h = over[i]
            if h == 'door':
                holed(m, (y0, y1, g, mid), shift(entrance_hole(ground(Lf(-c)) - CAP[0]), c, CAP[0]), (c, CAP[0]), lambda y, z: P(y, z) if z >= PLINTH else Q(y, z)); continue
            hole = window_hole() if h == 'one' else triple_hole(); holed(m, (y0, y1, z0, z1), shift(hole, c, CAP[i]), (c, CAP[i] - (.4 if h == 'one' else 0)), P)
    F = (-PIERS_F[1], -(FRONT[0] + FRONT[1]) / 2, -(FRONT[1] + FRONT[2]) / 2, -PIERS_F[2])
    sheet(m, (-SIZE, -PIERS_F[0], 62., PLINTH), flat('f', d)); sheet(m, (-SIZE, -PIERS_F[0], PLINTH, top), flat('f')); bay('f', -PIERS_F[0], F[0], -DOOR, ('door', 'three'), None)
    for a, b, c in zip(F, F[1:], FRONT): bay('f', a, b, -c, ('one', 'one'))
    e = [-AS * LA] + [-c * LA for c in COLS[1:]]
    for a, b, c in zip(e, e[1:], BAYS): bay('t', a, b, -c * LA, ('one', 'one'))
    for k in (0, 1):      # the short pieces set back between pier and tower
        a, b = ((FLANK, EDGE + .12), P0) if not k else ((P0[1], P0[0]), (EDGE + .12, FLANK)); l = (L0, L1) if not k else (L2, L3)
        for z0, z1, o in ((62.5, PLINTH, d), (PLINTH, top, 0)):
            n = (o, 0) if not k else (0, o); m.add([(a[0] - n[0], a[1] - n[1], z0), (b[0] - n[0], b[1] - n[1], z0), (b[0] - n[0], b[1] - n[1], z1), (a[0] - n[0], a[1] - n[1], z1)], [[0, 1, 2, 3]], 'walls', uv=[wall_uv(l[0] + 1e-4, z0), wall_uv(l[1] - 1e-4, z0), wall_uv(l[1] - 1e-4, z1 - 1e-4), wall_uv(l[0] + 1e-4, z1 - 1e-4)])
    S = (PIERS_S[0], *((a + b) / 2 for a, b in zip(SIDE, SIDE[1:])), PIERS_S[1])
    for a, b, c, low in zip(S, S[1:], SIDE, ('vent', 'vent', 'cellar', 'cellar')): bay('s', a, b, c, ('one', 'one'), low)
    bay('s', PIERS_S[1], PIERS_S[2], TRI, ('three', 'three'), 'cellar'); sheet(m, (PIERS_S[2], SIZE, 62., PLINTH), flat('s', d)); sheet(m, (PIERS_S[2], SIZE, PLINTH, top), flat('s'))
    for (a, b), low in zip(zip(back(), back()[1:]), (59.5, 62.)):      # back and party wall: plain, they borrow the paint of the long walls
        k = (0, SIZE); f = lambda t, z: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
        for z0, z1 in ((low, PLINTH), (PLINTH, top)): m.add([f(0, z0), f(1, z0), f(1, z1), f(0, z1)], [[0, 1, 2, 3]], 'walls', uv=[(.0, wall_uv(0, z0)[1]), (.62, wall_uv(0, z0)[1]), (.62, wall_uv(0, z1)[1]), (.0, wall_uv(0, z1)[1])])
    return m
def cellar_hole(h): return [(-.42, 0), (.42, 0), (.42, h - .42)] + [(.42 * math.cos(t), h - .42 + .42 * math.sin(t)) for t in np.linspace(.2, math.pi - .2, 9)] + [(-.42, h - .42)]
def cellar(c, h):
    """Arched cellar window in the high base down the hill."""
    m = Mesh(); p = cellar_hole(h); n = len(p); m.add([(.06, *q) for q in p] + [(-.28, *q) for q in p], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'stone', tint=[(.9,) * 3] * n + [(.5,) * 3] * n)
    m.add([(-.24, *q) for q in p], [list(range(n))], 'rooms', uv=[(.80 + .05 * a, .55 + .05 * b) for a, b in p]); bars(m, [[(0, 0), (0, h)], [(-.42, h - .45), (.42, h - .45)], [(-.38, 0), (-.38, h - .4)], [(.38, 0), (.38, h - .4)], [(-.4, .05), (.4, .05)]], -.18, .07, .06, 'wood'); return m
CELL = lambda i: (i % 8 / 8, .5 * (i // 8), 1 / 8, .5)        # rooms picture: 8 x 2 upright cells; 0 to 3 lace curtains, 4 and 5 blinds, 6 and 7 heavier curtains, 8 to 11 dim rooms, 12 and 13 the hall, 14 grey, 15 black
def room(m, y, half, z0, z1, cell, o, depth=0.):
    """What stands behind a pane: a flat curtain, or with depth a dim box."""
    u, v, w, h = CELL(cell); U = lambda a, b: (u + w * (.02 + .96 * a), v + h * (.01 + .98 * b)); y0, y1 = y - half, y + half; b = o - depth
    m.add([(b, y0, z0), (b, y1, z0), (b, y1, z1), (b, y0, z1)], [[0, 1, 2, 3]], 'rooms', uv=[U(0, 0), U(1, 0), U(1, 1), U(0, 1)])
    if depth:
        for q, e in (([(o, y0, z0), (b, y0, z0), (b, y0, z1), (o, y0, z1)], 0.), ([(b, y1, z0), (o, y1, z0), (o, y1, z1), (b, y1, z1)], 1.)): m.add(q, [[0, 1, 2, 3]], 'rooms', uv=[U(e, 0), U(e, 0), U(e, 1), U(e, 1)])
        m.add([(o, y0, z0), (o, y1, z0), (b, y1, z0), (b, y0, z0)], [[0, 1, 2, 3]], 'rooms', uv=[U(.5, .03)] * 4); m.add([(b, y0, z1), (b, y1, z1), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], 'rooms', uv=[U(.5, .97)] * 4)
def rooms():
    """All rooms in one mesh, in the plan frame."""
    out = Mesh(); low, high = [4, 8, 5, 9, 4, 10, 8, 5, 9, 11], [0, 9, 2, 1, 3, 0, 6, 10, 7, 1]
    def put(m, X, Y, a): c, s = math.cos(a), math.sin(a); m.v = [(X + c * o - s * y, Y + s * o + c * y, z) for o, y, z in m.v]; out.join(m)
    spots = [('f', y) for y in FRONT] + [('t', a) for a in BAYS] + [('s', x) for x in SIDE]; order = (8, 9, 4, 4, 4, 9, 8, 10, 5, 11), (9, 8, 10, 0, 1, 2, 9, 3, 8, 6)
    for (k, at), a, b in zip(spots, *order):
        for i, c in enumerate((a, b)):
            m = Mesh(); z = CAP[i]; dim = c in (8, 9, 10, 11); room(m, 0, .78, z - SILL, z + 1.1, c, -.31 if dim else -.40, .75 if dim else 0); 
            if not dim: room(m, 0, .78, z - SILL, z + 1.1, 15, -.44); [m.add([(-.31, s * .78, z - SILL), (-.45, s * .78, z - SILL), (-.45, s * .78, z + 1.1), (-.31, s * .78, z + 1.1)], [[0, 1, 2, 3][::-s]], 'rooms', uv=[(.97, .53)] * 4) for s in (-1, 1)]
            put(m, *spot(k, at))
    for (k, at), i, c in ((('f', DOOR), 1, 9), (('s', TRI), 0, 8), (('s', TRI), 1, 10)): m = Mesh(); room(m, 0, 1.45, CAP[i] - SILL, CAP[i] + 1.1, c, -.31, .8); put(m, *spot(k, at))
    m = Mesh(); f = ground(Lf(DOOR)); room(m, 0, 2.1, f + .3, CAP[0] + 1.6, 12, -1.5, 1.6); m.add([(-.44, s * 2.1, z) for z in (f, CAP[0] + 1.6) for s in (-1, 1)] , [], 'rooms')
    for s in (-1, 1): m.add([(-.44, s * 2.1, f), (-1.5, s * 2.1, f), (-1.5, s * 2.1, CAP[0] + 1.6), (-.44, s * 2.1, CAP[0] + 1.6)], [[0, 1, 2, 3][::-s]], 'rooms', uv=[(CELL(9)[0] + .03, .55), (CELL(9)[0] + .09, .55), (CELL(9)[0] + .09, .9), (CELL(9)[0] + .03, .9)])
    m.add([(-1.5, -2.1, CAP[0] + 1.6), (-1.5, 2.1, CAP[0] + 1.6), (-.4, 2.1, CAP[0] + 1.6), (-.4, -2.1, CAP[0] + 1.6)], [[0, 1, 2, 3]], 'rooms', uv=[(CELL(12)[0] + .06, .97)] * 4); m.add([(-.4, -2.1, f + .02), (-.4, 2.1, f + .02), (-1.5, 2.1, f + .02), (-1.5, -2.1, f + .02)], [[0, 1, 2, 3]], 'rooms', uv=[(CELL(9)[0] + .06, .52)] * 4); put(m, *spot('f', DOOR)); return out
def back_windows():
    """Plain sashes in the back wall, seen from down the hill only."""
    m = Mesh()
    for i, z in enumerate((68.2, 73.6)):
        for y in (3.4, 7.8, 12.4, 17., 21.3):
            run_ = [(-.55, 0), (.55, 0), (.55, 2.3), (-.55, 2.3)]; o = SIZE
            for a, b, c, d in ((-.68, -.55, 0, 2.3), (.55, .68, 0, 2.3), (-.68, .68, 2.3, 2.45), (-.72, .72, -.12, 0)): box(m, o, o + .05, y + a, y + b, z + c, z + d, 'stone')
            m.add([(o + .012, y + a, z + b) for a, b in run_], [[0, 1, 2, 3]], 'rooms', uv=[(CELL(14)[0] + .02 + .08 * k[0], .55 + .4 * k[1]) for k in ((0, 0), (1, 0), (1, 1), (0, 1))]); [box(m, o + .012, o + .035, y + a, y + b, z + c, z + d, 'wood') for a, b, c, d in ((-.55, -.49, 0, 2.3), (.49, .55, 0, 2.3), (-.04, .04, 0, 2.3), (-.49, .49, 1.55, 1.62), (-.49, .49, 0, .07), (-.49, .49, 2.23, 2.3))]
    return m
def ring(i, z):
    """Square line on the roof, i metres in; its corner under the tower's dome is cut back."""
    q = C - (C - i) * .7071 if i < C else i; k = max(C, i); return [(i, k, z), (q, q, z), (k, i, z), (SIZE - i, i, z), (SIZE - i, SIZE - i, z), (i, SIZE - i, z)]
def roof():
    """Four tiled slopes from behind the parapet up to a glazed court (laser: 79.6 at the edge, 82.2 at 7 m, 82.8 on top)."""
    m = Mesh(); rings = [ring(.3, 79.0), ring(1.0, 79.35), ring(7.2, 82.15), ring(7.2, 82.5), ring(10.4, 83.5)]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(6):
            j = (i + 1) % 6; f = [a[i], a[j], b[j], b[i]] if b[i] != b[j] else [a[i], a[j], b[i]]
            if a[i] != a[j]: m.add(f, [list(range(len(f)))], 'roof' if k == 1 else 'crust', tint=((1, 1, 1), (1, 1, 1), (.9, .9, .9), (.45, .52, .58))[k])
    m.add(rings[-1][2:], [[0, 1, 2, 3]], 'crust', tint=(.5, .58, .64)); return m

def build():
    """[(name, mesh in the unit frame, [(X, Y, z, theta)...])]; one place at the origin with angle 0 means: made in the plan frame."""
    here = [(0, 0, 0, 0)]; out = []; at = lambda k, v, z, o=0.: (*spot(k, v, o)[:2], z, spot(k, v)[2])
    w, g = window(); tw, tg = window(); bent(tw); bent(tg); t, h = triple(); f = ground(Lf(DOOR)) - CAP[0]; e, eg = entrance(f)
    std = [at('f', y, z) for y in FRONT for z in CAP] + [at('s', x, z) for x in SIDE for z in CAP]; tow = [at('t', a, z) for a in BAYS for z in CAP]; tri = [at('f', DOOR, CAP[1]), at('s', TRI, CAP[0]), at('s', TRI, CAP[1])]
    out += [('window', w, std), ('window_glass', g, std), ('towerwin', tw, tow), ('towerwin_glass', tg, tow), ('triple', t, tri), ('triple_glass', h, tri), ('entrance', e, [at('f', DOOR, CAP[0])]), ('entrance_glass', eg, [at('f', DOOR, CAP[0])])]
    out += [('walls', walls(), here), ('mouldings', mouldings(), here), ('rooms', rooms(), here), ('roof', roof(), here), ('back_windows', back_windows(), here)]
    out += [('pier', pier(), [at('f', y, 0) for y in PIERS_F] + [at('s', x, 0) for x in PIERS_S]), ('column', tower_column(), [at('t', a, 0, RC - RW) for a in COLS])]
    tz = 79.45; out += [('turret', turret(), [at('f', y, tz + k, -.27) for y, k in zip(PIERS_F, (-.42, -.45, 0.))] + [at('s', x, tz + k, -.27) for x, k in zip(PIERS_S, (0., -.45, -.55))])]
    Z = LEDGE + .33; out += [('balcony_tower', balcony(1.27, .80, 1, (-.84, .84), RW), [at('t', a, Z) for a in BAYS]), ('balcony', balcony(1.62, .85, 2, (-1.38, -.62, .62, 1.38)), [at('f', DOOR, Z), at('s', TRI, Z)])]
    out += [('vent', vent(), [at('f', y, 66.13, .05) for y in FRONT] + [at('s', x, 66.13, .05) for x in SIDE[:2]]), ('vent_tower', vent(RW), [at('t', a, 66.13, .05) for a in BAYS])]
    for i, x in enumerate((*SIDE[2:], TRI)): z = ground(Ls(x)) + .45; out.append((f'cellar_{i}', cellar(x, 66.72 - z), [at('s', x, z)]))
    out += (('dome', dome(), [(*p, 15 * RAD) for p in DOMES[:2]]), ('dome_back', dome(True), [(*p, 15 * RAD) for p in DOMES[2:]])); teeth_ = []
    for a, b in ((PIERS_F[2] + .85, PIERS_F[1] - .85), (PIERS_F[1] + .85, PIERS_F[0] - .85)): n = round((b - a) / .93); teeth_ += [at('f', a + (b - a) * i / n, PARAPET, -.14) for i in range(n + 1)]
    for a, b in ((PIERS_S[0] + .85, PIERS_S[1] - .85), (PIERS_S[1] + .85, PIERS_S[2] - .85)): n = round((b - a) / .93); teeth_ += [at('s', a + (b - a) * i / n, PARAPET, -.14) for i in range(n + 1)]
    teeth_ += [at('t', b + k, PARAPET, -.14) for b in BAYS for k in (-19.6, -6.7, 6.7, 19.6)]; teeth_ += [(SIZE - .14, 1.6 + .98 * i, PARAPET, 0.) for i in range(23)]
    out.append(('merlon', merlon(), teeth_))
    for _, m, _ in out:      # the pictures carry the brightness: colours at the corners may only darken (a glb clips at 1)
        k = np.ones((len(m.v), 3)); own = {a: q for f, q in zip(m.f, m.m) for a in f}
        for a, q in own.items(): k[a] = dict(crust=1 / CRUST, wood=WOOD).get(q, 1.)
        m.t = [tuple(q) for q in np.clip(np.array(m.t) * k, 0, 1)]
    return out
def street():
    """The ground round it, only for test pictures: slopes as the laser has it."""
    m = Mesh(); t = np.linspace(AS, -AS, 13); w = [(math.cos((225 - a) * RAD), math.sin((225 - a) * RAD)) for a in t]; ys, xs, far = np.linspace(SIZE, EDGE, 12), np.linspace(EDGE, SIZE, 12), (-1., 1., 3., 7., 15., 30., 60.); n = len(far)
    p = [(0., y) for y in ys] + [(C + RW * a, C + RW * b) for a, b in w] + [(x, 0.) for x in xs]; out = [(-1, 0)] * 12 + w + [(0, -1)] * 12; L = [Lf(y) for y in ys] + [Lt(a) for a in t] + [Ls(x) for x in xs]
    return m.add([(a[0] + o * q[0], a[1] + o * q[1], ground(l)) for a, q, l in zip(p, out, L) for o in far], [[n * i + j, n * i + j + 1, n * i + n + j + 1, n * i + n + j] for i in range(len(p) - 1) for j in range(n - 1)], 'ground')
def light():
    """The light version: one mesh, one picture (far_uv): walls with everything on them flattened, plain domes, turrets and merlons."""
    m = Mesh(); seg = [(0, SIZE), (0, EDGE), (FLANK, EDGE)] + [(C + RW * math.cos((225 - a) * RAD), C + RW * math.sin((225 - a) * RAD)) for a in (AS, 47.2, COLS[1], 0, -COLS[1], -47.2, -AS)] + [(EDGE, FLANK), (EDGE, 0), (SIZE, 0)]; Ls_ = [0, L0, L0, L1, Lt(47.2), CUT, Lt(0), Lt(-COLS[1]), Lt(-47.2), L2, L3, L3, LEND]
    sw = lambda k, u=.5, v=.5: ((k + .06 + .88 * u) / 8, 1 - FAR_TOP * (1 - (.06 + .88 * v)))
    for i, (a, b) in enumerate(zip(seg, seg[1:])):
        q = [(*a, 61.8), (*b, 61.8), (*b, 79.76), (*a, 79.76)]; m.add(q, [[0, 1, 2, 3]], 'far', uv=[sw(5)] * 4 if i in (1, 10) else [far_uv(Ls_[i] + 1e-3, 61.8), far_uv(Ls_[i + 1] - 1e-3, 61.8), far_uv(Ls_[i + 1] - 1e-3, 79.76), far_uv(Ls_[i] + 1e-3, 79.76)])
    B = back()
    for a, b in zip(B, B[1:]): m.add([(*a, 59.5), (*b, 59.5), (*b, 79.76), (*a, 79.76)], [[0, 1, 2, 3]], 'far', uv=[sw(3)] * 4)
    line_ = [q for i, q in enumerate(seg) if i not in (1, 2, 10, 11)][:-1] + B
    for prof, k, line in (([(0, CORNICE), (.45, CORNICE + .36), (.45, CORNICE + .48), (.02, CORNICE + .7)], 4, line_), ([(.02, PARAPET), (-.34, PARAPET + .02), (-.34, PARAPET - .5)], 1, line_), ([(0, LEDGE - .05), (.18, LEDGE + .1), (.0, LEDGE + .3)], 5, line_[:-2])):
        n = len(m.f); sweep(m, line, prof, 'far'); [m.uv.__setitem__(j, [sw(k)] * len(m.f[j])) for j in range(n, len(m.f))]
    def solid(prof, c, n, k, a0=0.): j = len(m.f); turned(m, prof, c, 'far', n, a0, a0 + 360); [m.uv.__setitem__(i, [sw(k)] * 4) for i in range(j, len(m.f))]
    for (X, Y, dz) in DOMES:
        pr = DOME[::2] + DOME[-1:]; s = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(pr, pr[1:])])]; s /= s[-1]
        for i in range(12): a, b = (15 + 30 * i) * RAD, (45 + 30 * i) * RAD; v = [(X + r * math.cos(t), Y + r * math.sin(t), z + dz) for r, z in pr for t in (a, b)]; m.add(v, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(len(pr) - 1)], 'far', True, uv=[sw(0, u, h) for h in s for u in (0, 1)])
        solid([(.45, 85.1 + dz), (.30, 85.6 + dz), (.32, 86.6 + dz), (.12, 87.2 + dz), (.0, 89.36 + dz)], (X, Y), 5, 2)
    for kind, at, dz in [('f', y, k) for y, k in zip(PIERS_F, (-.42, -.45, 0.))] + [('s', x, k) for x, k in zip(PIERS_S, (0., -.45, -.55))]: X, Y, _ = spot(kind, at, -.27); solid([(.5, 78.9), (.5, 80.55 + dz), (.88, 81.2 + dz), (.88, 81.45 + dz)], (X, Y), 4, 1, 45); solid([(.52, 81.45 + dz), (.5, 81.85 + dz), (.24, 82.23 + dz), (.0, 84.4 + dz)], (X, Y), 5, 1)
    for a in COLS: X, Y, _ = spot('t', a, RC - RW); solid([(.33, 62.8), (.27, 67.2), (.27, 78.5), (.52, 78.9), (.28, 79.2), (.30, 80.6), (.48, 80.8), (.46, 81.8), (.25, 82.3), (.0, 84.65)], (X, Y), 6, 2)
    boxes = [(spot('t', a), 1.27, .80) for a in BAYS] + [(spot('f', DOOR), 1.62, .85), (spot('s', TRI), 1.62, .85)]
    for (X, Y, a), w, d in boxes: b = Mesh(); box(b, 0, d, -w, w, 72.4, 73.48, 'far'); b.uv = {i: [sw(5)] * 4 for i in range(4)}; b.uv[4] = [sw(6, u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; c, s = math.cos(a), math.sin(a); b.v = [(X + c * o - s * y, Y + s * o + c * y, z) for o, y, z in b.v]; m.join(b)
    for X, Y, z, a in next(p for p in build() if p[0] == 'merlon')[2]: b = Mesh(); prism(b, [(-.42, 0), (.42, 0), (.15, .97), (-.15, .97)], -.13, .13, 'far'); b.add([(-.13, y, w) for y, w in ((.42, 0), (-.42, 0), (-.15, .97), (.15, .97))], [[0, 1, 2, 3]], 'far'); b.uv = {i: [sw(1)] * 4 for i in range(len(b.f))}; c, s = math.cos(a), math.sin(a); b.v = [(X + c * o - s * y, Y + s * o + c * y, z + w) for o, y, w in b.v]; m.join(b)
    rings = [ring(.3, 79.2), ring(7.2, 82.15), ring(10.4, 83.5)]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(6): j = (i + 1) % 6; f = [a[i], a[j], b[j], b[i]] if b[i] != b[j] else [a[i], a[j], b[i]]; a[i] != a[j] and m.add(f, [list(range(len(f)))], 'far', uv=[sw(4 if k else 7)] * len(f))
    m.add(rings[-1][2:], [[0, 1, 2, 3]], 'far', uv=[sw(4)] * 4); return m
FAR_TOP, FAR_Z = .12, (61.8, 79.8)                            # far picture: eight patches in the top strip, below them the two rows of the front
def far_uv(L, z):
    r = L >= CUT; return ((L - (CUT if r else 0)) / WIDE, (1 - FAR_TOP) * ((z - FAR_Z[0]) / (FAR_Z[1] - FAR_Z[0]) + r) / 2)
def triangles(m): return sum(len(f) - 2 for f in m.f)
def placed(piece):
    """Copies of a piece in the plan frame: [(n, 3) points...]."""
    v = np.array(piece[1].v, float)
    return [np.stack([X + math.cos(a) * v[:, 0] - math.sin(a) * v[:, 1], Y + math.sin(a) * v[:, 0] + math.cos(a) * v[:, 1], z + v[:, 2]], 1) for X, Y, z, a in piece[2]]
# ------------------------------------------------ cameras: the photos (cache/palace/cams.json) and free ones, in the plan frame
PHOTOS = {'24': (1280, 960), '1': (1280, 853), '73': (1280, 854), '67': (1280, 853)}
def look(eye, at, f, size=(1280, 960)):
    e, a = np.array(eye, float), np.array(at, float); w = (a - e) / np.linalg.norm(a - e); r = np.cross(w, (0, 0, 1)); r /= np.linalg.norm(r); return (e, np.stack([r, np.cross(w, r), w]), f, 0, 0), size
VIEWS = {'win': look((-3.0, 10.6, 67.45), (0, 8.75, 69.9), 900), 'door': look((-7.5, 16.5, 67.2), (0, 20.8, 69.6), 1000), 'roof': look((-22, -16, 100), (8, 8, 78), 1000), 'hill': look((21., -13., 65.), (10, 0, 72), 800), 'top': look((-9, -6, 78), (3, 3, 80), 900), 'dome': look((-8.1, -21, 67.5), (2, 1, 80.5), 2600), 'back': look((52, -14, 66), (22, 10, 72), 900)}
if __name__ == '__main__':
    total = 0
    for p in build(): n = triangles(p[1]); total += n * len(p[2]); print(f'{p[0]:16}{n:7} x{len(p[2]):3} ={n * len(p[2]):7}  {sorted(set(p[1].m))}')
    print('TRIANGLES', total); assert total <= 90_000
