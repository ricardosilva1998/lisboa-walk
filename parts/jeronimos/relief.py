# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One picture sheet of sculpted relief for the portals and window frames (photos 1419, 1424, 1503): drawn as heights with round strokes, nothing taken from photos.
Rows of the sheet, bottom to top; every strip runs on endlessly from left to right. BOX gives the part of the sheet (u0, v0, u1, v1) for each motif.
heights(): the sheet, 2048 square, 0 to 1. sample(name, s, t): height at places inside a motif, for the shapes that carry the picture.
uv run -q --with numpy --with pillow python parts/jeronimos/relief.py out.png     draws the sheet lit from the upper left"""
import math, pathlib
import numpy as np
N = 2048; HERE = pathlib.Path(__file__).resolve().parent; KEEP = HERE / 'tex/relief_h.npy'
_R = dict(scroll=(0, 0, N, 320), vine=(0, 320, N, 640), urns=(0, 640, N, 896), leafy=(0, 896, N, 1152), medal=(0, 1152, N, 1280), blind=(0, 1280, N, 1536), jerome=(0, 1536, 1024, N), cross=(1024, 1536, N, N))
BOX = {k: tuple(a / N for a in b) for k, b in _R.items()}
H = np.zeros((N, N), np.float32)
class Field:
    """A part of the sheet with its own origin; wraps round sideways if it is a strip."""
    def __init__(s, name): s.x0, s.y0, x1, s.y1 = _R[name]; s.x0, s.w = s.x0, x1 - s.x0; s.wrap = s.w == N; s.h = s.y1 - s.y0
    def dot(s, x, y, r, z, cut=False, flat=1.):
        """Half ball of radius r whose top reaches z; cut: a groove down to z instead."""
        k = int(r) + 2; ix, iy = np.arange(int(x) - k, int(x) + k + 1), np.arange(int(y) - k, int(y) + k + 1); iy = iy[(iy >= 0) & (iy < s.h)]
        if not s.wrap: ix = ix[(ix >= 0) & (ix < s.w)]
        if not len(ix) or not len(iy): return
        X, Y = np.meshgrid(ix - x, iy - y); q = np.sqrt(np.clip(1 - (X * X + Y * Y) / (r * r), 0, 1)); g = np.ix_(iy + s.y0, ix % s.w + s.x0)
        if cut: H[g] = np.where(q > 0, np.minimum(H[g], z + (1 - q) * .5), H[g])
        else: e = z - (1 - q) * min(.55, r / 40 + .12) * flat; H[g] = np.where(q > 0, np.maximum(H[g], e), H[g])
    def line(s, p, r, z, cut=False, flat=1.):
        """Round stroke along points; radius and height may change on the way."""
        p = np.asarray(p, float)
        if 2 < len(p) < 9: q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.linspace(0, 1, 6, endpoint=False)[:, None]; p = np.vstack([*[.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u ** 2 + (3 * b - a - 3 * c + e) * u ** 3) for a, b, c, e in zip(q, q[1:], q[2:], q[3:])], p[-1:]])      # bends, not corners
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; f = lambda a: np.interp(t, np.linspace(0, d[-1], np.size(a)), np.atleast_1d(a)); t = np.linspace(0, d[-1], max(2, int(d[-1] / max(1.2, np.min(r) * .3)) + 1))
        for x, y, a, b in zip(np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1]), f(r), f(z)): s.dot(x, y, a, b, cut, flat)
    def fill(s, p, z, edge=8):
        """Flat shape with rounded edges."""
        p = np.asarray(p, float); x0, y0, x1, y1 = int(p[:, 0].min()) - 1, max(0, int(p[:, 1].min())), int(p[:, 0].max()) + 2, min(s.h, int(p[:, 1].max()) + 2); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); inside = np.zeros(X.shape, bool); D = np.full(X.shape, 1e9)
        for a, b in zip(p, np.roll(p, -1, 0)):
            c = (a[1] > Y) != (b[1] > Y); inside ^= c & (X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1] + 1e-12) + a[0]); e = b - a; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e + 1e-9), 0, 1); D = np.minimum(D, np.hypot(X - a[0] - t * e[0], Y - a[1] - t * e[1]))
        e = np.where(inside, z - .30 * (1 - np.clip(D / edge, 0, 1)) ** 2, 0); g = np.ix_(np.arange(y0, y1) + s.y0, np.arange(x0, x1) % s.w + s.x0); H[g] = np.maximum(H[g], e)
def frond(f, x, y, a, L, bend=0., z=.85, w=1., lobes=5):
    """Acanthus leaf: one clear outline of forward lobes, a deep middle rib, a groove into every lobe, the tip rolled over."""
    t = np.linspace(0, 1, 73); ang = a + bend * t; P = np.c_[x + np.r_[0, np.cumsum(np.cos(ang[1:]))] * L / 72, y + np.r_[0, np.cumsum(np.sin(ang[1:]))] * L / 72]; n = np.c_[-np.sin(ang), np.cos(ang)]; q = (t * lobes) % 1; W = (L * .29 * w * np.sin(np.pi * (.03 + .95 * t ** .8)) ** .8 * (.55 + .45 * np.where(q < .72, np.sin(q / .72 * np.pi / 2).clip(0) ** .7, np.cos((q - .72) / .28 * np.pi / 2).clip(0) ** .6)))[:, None]
    f.fill(np.vstack([P + n * W, (P - n * W)[::-1]]), z, max(6, L * .15)); f.dot(*P[-4], L * .085 * w, z + .06)
    for i in range(lobes - 1):
        k = int((i + .2) / lobes * 72); e = min(72, k + int(46 / lobes))
        for s in (-1, 1): f.line([P[k], P[(k + e) // 2] + s * n[(k + e) // 2] * W[e] * .35, P[e] + s * n[e] * W[e] * .74], [max(1.6, L * .018), max(1.2, L * .010)], z - .30, True)
    f.line(P[:-7], [max(2., L * .028), max(1.6, L * .014)], z - .36, True)
def plume(f, p, r, z, every=.42):
    """Curled palm branch: tapering crescent with slanting grooves."""
    f.line(p, [r * .55, r, r * .95, r * .45], z); p = np.asarray(p, float); u = np.linspace(0, 1, 40); c = np.polyfit(np.linspace(0, 1, len(p)), p, min(3, len(p) - 1)); q = np.stack([np.polyval(c[:, i], u) for i in (0, 1)], -1); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; L = np.hypot(*np.diff(q, axis=0).T).sum()
    for i in np.arange(2, 38, max(1, 40 * r * every / L)).astype(int): [f.line([q[i], q[i] + d[i] * r * .5 + s * n[i] * r * .95], max(1.8, r * .10), z - .34, True) for s in (-1, 1)]
def flower(f, x, y, r, z=.9, n=6, turn=0.):
    for i in range(n): w = turn + i * math.tau / n; f.line([(x + r * .35 * math.cos(w), y + r * .35 * math.sin(w)), (x + r * .72 * math.cos(w), y + r * .72 * math.sin(w))], [r * .20, r * .30], [z - .15, z])
    f.dot(x, y, r * .26, z + .05)
def grapes(f, x, y, a, r, z=.9):
    for i, k in enumerate((4, 3, 2, 1)):
        for j in range(k): u, v = i * r * .85, (j - (k - 1) / 2) * r * 1.02; f.dot(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), r * .56, z)
def scroll(f):
    """Rolling tendril: one spiral after the other on calm ground, a big flower in the eye, a leaf from every fork."""
    n = 8; w = f.w / n; c = f.h / 2; A, B = w / 2, f.h * .37; at = lambda x, e, a, k=1.: np.c_[x + A * k * np.cos(a), c + e * B * k * np.sin(a)]
    for i in range(n):
        e = 1 if i % 2 else -1; x = (i + .5) * w; f.line(at(x, e, np.linspace(math.pi, 0, 24)), 15, .84); a = np.linspace(.62, -4.3, 44); S = at(x, e, a, np.interp(a, [-4.3, -2.6, 0, .62], [.44, .60, .74, .98])); f.line(S, [13, 14, 12, 10], .88); f.line(S[8:-3], 2.2, .56, True); f.line(at(x, e, np.linspace(math.pi - .1, .8, 24)), 2.2, .52, True); f.dot(*S[-1], 15, .94)
    for i in range(n): e = 1 if i % 2 else -1; x = (i + .5) * w; flower(f, x, c, 58, .97, 5, i * .7); frond(f, x - w * .36, c - e * f.h * .315, -e * .25, 168, e * .6, .97, .82, 4); frond(f, x + w * .36, c + e * f.h * .22, e * .5, 84, e * .9, .84, 1.1, 3)
    for y in (8, f.h - 8): f.line([(0, y), (f.w, y)], 7, .80)
def vineleaf(f, x, y, a, r, z):
    """Broad leaf with five fingers."""
    t = np.linspace(-2.8, 2.8, 80); k = np.maximum(.46, np.max([l * np.exp(-((t - o) / .52) ** 2) for o, l in ((0, 1.), (-1.05, .92), (1.05, .92), (-2.05, .72), (2.05, .72))], 0)); f.fill(np.c_[x + r * k * np.cos(a + t), y + r * k * np.sin(a + t)], z, r * .30); [f.line([(x - r * .3 * math.cos(a), y - r * .3 * math.sin(a)), (x + r * .72 * math.cos(a + o), y + r * .72 * math.sin(a + o))], [r * .05, r * .03], z - .34, True) for o in (-2.0, -1.1, 0, 1.1, 2.0)]; f.dot(x - r * .3 * math.cos(a), y - r * .3 * math.sin(a), r * .13, z + .05)
def vine(f):
    """Waving vine on calm ground: broad leaf and hanging grapes by turns."""
    n = 5; w = f.w / n; c = f.h / 2; t = np.linspace(0, math.tau * n, 500); f.line(np.c_[t / math.tau * w, c + f.h * .27 * np.sin(t)], 14, .82); f.line(np.c_[t / math.tau * w, c + f.h * .27 * np.sin(t) + 4], 2.5, .55, True)
    for i in range(n):
        for e in (1, -1): x = (i + (.25 if e > 0 else .75)) * w; vineleaf(f, x - 34, c - e * f.h * .15, -e * 1.9, 96, .97); grapes(f, x + 68, c - e * f.h * .02, -e * 1.35, 27, .95); T = np.linspace(0, 5.4, 26); f.line(np.c_[x + 150 + (30 - 4 * T) * np.cos(T), c + e * f.h * .30 - e * (30 - 4 * T) * np.sin(T)], [6, 5], .74)
    for y in (8, f.h - 8): f.line([(0, y), (f.w, y)], 7, .80)
def urns(f):
    """Upright of a door jamb, standing along the strip (its top to the right): vases, tassels, leaves and medallions by turns (photo 1424)."""
    c = f.h / 2; n = 4; w = f.w / n
    for i in range(n):
        x = i * w; f.line([(x, c), (x + w, c)], 5, .70); V = [(18, 34), (30, 34), (36, 12), (52, 12), (64, 56), (92, 88), (124, 96), (132, 80), (140, 100), (152, 100), (156, 0)]
        f.fill([(x + a, c - b) for a, b in V] + [(x + a, c + b) for a, b in V[::-1]], .88, 12); [f.line([(x + a, c - b), (x + a, c + b)], 2.6, .52, True) for a, b in ((60, 44), (126, 90), (30, 30))]; [f.line([(x + 66, c + k * 12), (x + 92, c + k * 20), (x + 120, c + k * 22)], 3, .58, True) for k in np.arange(-3.5, 4)]
        for s in (-1, 1): frond(f, x + 160, c + s * 14, s * .35, 128, s * 1.0, .90, 1.15); frond(f, x + 40, c + s * 40, s * .9 + .2, 78, s * .9, .78, 1.1, 4)
        if i % 2: T = np.linspace(0, math.tau, 60); f.line(np.c_[x + 345 + 84 * np.cos(T), c + 84 * np.sin(T)], 10, .92); flower(f, x + 345, c, 62, .95, 6)
        else: frond(f, x + 262, c, 0, 170, 0, .95, 1.5, 6); [flower(f, x + 330, c + s * 88, 34, .88, 5) for s in (-1, 1)]
        for s in (-1, 1): f.line([(x + 440, c + s * 8), (x + 470, c + s * 44), (x + 450, c + s * 84), (x + 418, c + s * 74), (x + 424, c + s * 50)], [10, 11, 10, 9, 14], .86)
        f.dot(x + 486, c, 22, .95)
    for y in (7, f.h - 7): f.line([(0, y), (f.w, y)], 6, .92)
def leafy(f):
    """Wall of a canopy: pointed gables full of leaves between little buttresses."""
    n = 8; w = f.w / n
    for i in range(n):
        x = (i + .5) * w; [f.line([(x + s * w * .40, 6), (x + s * w * .37, 62), (x + s * w * .17, 104), (x, 158)], 13, .92) for s in (-1, 1)]; f.line([(x, 150), (x, 226)], [12, 9], .92); frond(f, x, 26, math.pi / 2, 92, 0, .84, 1.35, 4)
        for s in (-1, 1): frond(f, x + s * 12, 176, math.pi / 2 - s * 1.0, 62, s * 1.7, .92, 1.3, 4); frond(f, x + s * w * .24, 112, math.pi / 2 - s * .25, 84, -s * .9, .80, 1.2, 4); [f.dot(x + s * a, b, 13, .97) for a, b in ((46, 128), (74, 92))]
        flower(f, x, 232, 26, .97, 5); X = i * w; f.line([(X, 0), (X, 206)], 15, .96); f.line([(X - 5, 0), (X - 5, 180)], 3, .60, True); f.line([(X, 200), (X, 246)], [17, 5], 1.); f.line([(X - 22, 120), (X + 22, 120)], 8, 1.)
    f.line([(0, 6), (f.w, 6)], 7, .9)
def medal(f):
    n = 16; w = f.w / n; c = f.h / 2
    for i in range(n):
        x = (i + .5) * w; T = np.linspace(0, math.tau, 40); f.line(np.c_[x + 48 * np.cos(T), c + 48 * np.sin(T)], 8, .92); f.dot(x, c, 20, .95); [f.line([(x + 24 * math.cos(o), c + 24 * math.sin(o)), (x + 40 * math.cos(o), c + 40 * math.sin(o))], 4.5, .78) for o in np.arange(12) * math.tau / 12]; [frond(f, i * w, c + s * 10, s * math.pi / 2, 42, 0, .85, 1.2, 3) for s in (-1, 1)]
def blind(f):
    """Flat blind tracery: two rows of narrow pointed panels, for the walls behind the figures."""
    n = 16; w = f.w / n
    for i in range(n):
        x = (i + .5) * w; f.line([(i * w, 0), (i * w, f.h)], 7, .60); y = 0
        for y1 in (118, 246): f.line([(x - w * .5, y1 - 52), (x - w * .30, y1 - 20), (x, y1)], 6, .58); f.line([(x, y1), (x + w * .30, y1 - 20), (x + w * .5, y1 - 52)], 6, .58); [f.line([(x + s * w * .44, y1 - 56), (x + s * w * .16, y1 - 46), (x + s * w * .06, y1 - 24)], 5, .52) for s in (-1, 1)]; flower(f, x, y1 - 78, 17, .50, 4, .78); y = y1
def crown(f, x, y, r, z, seed=0):
    """Round head of a tree: a cushion with a wreath of leaf balls."""
    f.dot(x, y, r * .85, z - .10); [f.dot(x + r * k * math.cos(o + seed + k), y + r * k * .9 * math.sin(o + seed + k), r * .27, z - .10 * k) for k, n in ((.74, 9), (.36, 5)) for o in np.arange(n) * math.tau / n]; f.dot(x, y, r * .26, z + .05)
def tree(f, x, y, h, r, seed=0):
    f.line([(x, y), (x + 5, y + h * .5), (x, y + h)], [15, 11, 12], .74); f.line([(x + 1, y + 6), (x + 6, y + h * .5), (x + 1, y + h)], 2.4, .46, True); [f.line([(x, y + h * .45), (x + s * r * .55, y + h * .62), (x + s * r * .72, y + h * .80)], [8, 6], .70) for s in (-1, 1)]; [crown(f, x + s * r * .80, y + h * .86, r * .46, .80, s) for s in (-1, 1)]; crown(f, x, y + h + r * .35, r * .72, .90, seed)
def palm(f, x, y, h, k=1.):
    """Trunk with scales and three pairs of curling branches."""
    f.line([(x, y), (x, y + h)], [20 * k, 14 * k], .86); [f.line([(x - 15 * k, y + d + 8), (x, y + d), (x + 15 * k, y + d + 8)], 2.2, .50, True) for d in np.arange(10, h, 17)]
    for e, l in ((.30, 1.), (.62, .92), (.95, .72)): [plume(f, [(x + s * 10, y + h * e), (x + s * 52 * k * l, y + h * e + 40 * k * l), (x + s * 104 * k * l, y + h * e + 14 * k * l), (x + s * 112 * k * l, y + h * e - 34 * k * l)], 21 * k * l, .92) for s in (-1, 1)]
    frond(f, x, y + h, math.pi / 2, 60 * k, 0, .92, 1.1, 4)
def lionhead(f, x, y, r, z):
    """Full face with a mane of locks."""
    for i, q in ((13, .98), (10, .74)): [f.line([(x + r * q * .6 * math.cos(o), y + r * q * .6 * math.sin(o)), (x + r * q * math.cos(o + .22), y + r * q * math.sin(o + .22))], [r * .17, r * .11], z - .20 + .10 * (q < .9)) for o in np.arange(i) * math.tau / i]
    f.dot(x, y, r * .52, z); f.line([(x, y + r * .26), (x, y - r * .10)], [r * .10, r * .17], z + .12); f.dot(x, y - r * .26, r * .24, z + .08); [f.dot(x + s * r * .24, y + r * .12, r * .085, z - .30, True) for s in (-1, 1)]; [f.line([(x + s * r * .10, y + r * .27), (x + s * r * .36, y + r * .26)], r * .07, z + .08) for s in (-1, 1)]; f.line([(x - r * .20, y - r * .36), (x, y - r * .30), (x + r * .20, y - r * .36)], r * .045, z - .34, True)
def old_man(f, T, cap):
    """Jerome on one knee, as in photo 1503, looking to the right: big calm robe with a few long folds, broad cape, bent arms. T: places of the photo into the field."""
    F = lambda p, z, e=14: f.fill([T(*q) for q in p], z, e); S = lambda p, r, z, cut=False: f.line([T(*q) for q in p], r, z, cut)
    F([(548, 470), (700, 480), (748, 560), (742, 640), (712, 700), (738, 790), (770, 834), (396, 836), (450, 770), (486, 650), (520, 560)], .84, 22)
    for p in ([(560, 600), (500, 720), (420, 826)], [(610, 620), (560, 730), (490, 830)], [(655, 640), (625, 740), (575, 830)], [(700, 650), (680, 740), (662, 830)]): S(p, [3, 7, 9], .40, True)
    for p in ([(585, 610), (530, 725), (455, 828)], [(632, 630), (592, 735), (532, 830)], [(680, 650), (650, 745), (618, 830)]): S(p, [5, 9, 11], .92)
    F([(552, 420), (650, 385), (742, 418), (782, 520), (700, 512), (640, 500), (560, 500)], .97, 16); S([(655, 420), (690, 480), (735, 430)], 4, .62, True)
    S([(574, 480), (566, 560), (612, 604), (668, 606)], [22, 27, 24, 17], 1.02); [S([(552 + d, 520 + d * .6), (580 + d, 560 + d * .5), (606 + d, 556 + d * .4)], 2.6, .66, True) for d in (0, 24, 48)]; S([(676, 608), (706, 640)], [11, 8], 1.06); S([(742, 500), (762, 560), (722, 590)], [18, 20, 13], .90)
    f.dot(*T(682, 356), 34, 1.05); S([(712, 345), (728, 372), (714, 380)], [6, 9, 6], 1.09); S([(690, 402), (716, 400)], [12, 9], 1.02); S([(700, 350), (716, 352)], 3.6, .72, True); S([(706, 390), (724, 390)], 2.4, .74, True)
    if cap: F([(626, 346), (630, 312), (650, 292), (690, 286), (732, 296), (744, 318), (740, 344)], 1.06, 16); S([(634, 350), (738, 350)], 2.6, .70, True); S([(640, 350), (640, 400)], [12, 9], .98)
    else: [S([(640 + 4 * i, 310 + 24 * i), (616 + 4 * i, 330 + 26 * i), (630, 350 + 24 * i)], 8, 1.) for i in range(3)]; S([(660, 312), (712, 318)], [14, 10], 1.03); [S([(694 + 9 * i, 394), (704 + 11 * i, 430), (694 + 12 * i, 462)], [8, 9, 4], 1.05) for i in range(3)]
def scenes(a, b):
    """The two halves of the tympanum: few big shapes on bare ground, the ground line as a low bank."""
    for f in (a, b): f.line([(x, 8 + 7 * math.sin(x / 90)) for x in np.arange(0, 1025, 60)], 17, .62)
    q = .636; T = lambda x, y: ((x - 40) * q, 12 + (830 - y) * q); old_man(a, T, True); f = a
    f.dot(*T(478, 452), 40, .72); f.line([(T(478, 452)[0] + 36 * math.cos(o), T(478, 452)[1] + 34 * math.sin(o)) for o in np.linspace(0, math.tau, 24)], 6, .80); f.dot(*T(480, 446), 17, .92)      # cardinal's hat on its string
    [f.line([T(*p), T(*r)], 8, .98) for p, r in (((790, 395), (790, 170)), ((728, 212), (852, 212)), ((728, 262), (852, 262)))]; [f.dot(*T(*p), 11, 1.) for p in ((728, 212), (852, 212), (728, 262), (852, 262), (790, 172))]
    f.line([T(838, 640), T(868, 700), T(876, 780)], [30, 32, 24], .84); [f.line([T(x, 700), T(x + d, 770), T(x + d - 14, 822)], [15, 11, 13], .88) for x, d in ((800, -8), (842, 0), (892, 8))]; [f.line([T(812 + 46 * math.cos(o), 640 - 62 * math.sin(o)), T(812 + 74 * math.cos(o + .3), 640 - 88 * math.sin(o + .3))], [13, 7], .92) for o in np.arange(11) * math.tau / 11]; f.dot(*T(806, 622), 38, .98); f.line([T(786, 612), T(752, 622)], [20, 14], 1.06); f.dot(*T(788, 598), 5, .66, True); f.line([T(752, 634), T(776, 636)], 2.4, .66, True); f.line([T(905, 740), T(940, 700), T(925, 640), T(948, 610)], [6, 7, 7, 11], .80)
    palm(f, T(1395, 0)[0], 14, 330, 1.12); tree(f, T(1090, 0)[0], 14, 150, 80, .4); [frond(f, 668 + 10 * d, 330, math.pi / 2 - d, 104, -d * .5, .84, .95, 4) for d in (-1.15, 1.15, -.55, .55, 0)]; f.line([(668, 262), (668, 336)], [9, 13], .84); tree(f, T(220, 0)[0], 14, 130, 70, 1.)
    f = b; M = lambda x, y: ((1010 - (x - 420) * 1.02 * q), 12 + (830 - y) * .98 * q); old_man(f, M, False); lionhead(f, 742, 78, 66, .98); f.line([(800, 44), (840, 40), (870, 60)], [26, 24, 18], .80)      # the lion lies at his knee
    palm(f, 582, 14, 290, .72); tree(f, 100, 14, 120, 62, .3); tree(f, 232, 14, 236, 84, .8); tree(f, 372, 14, 160, 66, .1); [frond(f, x, 16, math.pi / 2 + d, 78, -d, .74, 1.2, 4) for x, d in ((166, .2), (304, -.2), (450, .25), (512, 0), (560, -.3))]
def heights():
    """The whole sheet, painted once and kept."""
    if KEEP.exists() and KEEP.stat().st_mtime >= pathlib.Path(__file__).stat().st_mtime: return np.load(KEEP).astype(np.float32) / 255
    H[:] = 0; [g(Field(n)) for g, n in ((scroll, 'scroll'), (vine, 'vine'), (urns, 'urns'), (leafy, 'leafy'), (medal, 'medal'), (blind, 'blind'))]; scenes(Field('jerome'), Field('cross')); np.clip(H, 0, 1.1, H); KEEP.parent.mkdir(exist_ok=True); q = np.round(H / 1.1 * 255).astype(np.uint8); np.save(KEEP, q); return q.astype(np.float32) / 255
def blur(a, r):
    """Box blur, twice, wrapping round."""
    for _ in range(2):
        for ax in (0, 1): c = np.cumsum(np.concatenate([a.take(range(-r - 1, 0), ax), a, a.take(range(r), ax)], ax), ax, dtype=np.float64); n = a.shape[ax]; a = ((c.take(range(2 * r + 1, n + 2 * r + 1), ax) - c.take(range(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a
_low = []
def sample(name, s, t):
    """Smoothed height at s (along, in lengths of the motif, may run on) and t (across, 0 to 1)."""
    if not _low: _low.append(blur(heights(), 7)[::4, ::4])
    u0, v0, u1, v1 = BOX[name]; n = N // 4; s = np.asarray(s) % 1 if u1 - u0 == 1 else np.clip(s, 0, 1); return _low[0][np.clip(((v0 + (v1 - v0) * np.asarray(t)) * n).astype(int), 0, n - 1), ((u0 + (u1 - u0) * s) * n).astype(int) % n]
if __name__ == '__main__':
    import sys; from PIL import Image
    h = heights(); g = np.roll(h, 2, 1) - np.roll(h, -2, 1), np.roll(h, 2, 0) - np.roll(h, -2, 0); c = np.clip(.62 - 1.3 * g[0] * 1 + 1.3 * -g[1] * -1, 0, 1) * (.45 + .55 * np.clip((h - blur(h, 14)) * 2 + .8, 0, 1)); Image.fromarray((c[::-1] * 255).astype(np.uint8)).save(sys.argv[1])
    assert abs(h[:1500, 0] - h[:1500, -1]).mean() < .1, 'strips do not close'
