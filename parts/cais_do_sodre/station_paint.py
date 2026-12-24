# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the station: figure reliefs, tile panels, friezes, cast strips. Painted with numpy after photos 15 to 18 and 60 (looked at, nothing copied). Row 0 is the bottom.
Drawn in plan pixels, y down, turned over when saved. Preview without Blender: cache/station/tp.py"""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'
for p in ('buildings', 'carmo'): sys.path.insert(0, str(HERE.parent / p))
import tex, paint as cp
from tex import fbm, smooth, hexc

# ---- reliefs: height fields of soft shapes, 1480 x 700 units for a plate of 3.70 x 1.75 m --------------------------------
class Field:
    def __init__(s, w, h, k): s.k = k; s.H = np.full((round(h * k), round(w * k)), -99., np.float32)
    def box(s, x0, y0, x1, y1):
        k = s.k; h, w = s.H.shape; i0, i1, j0, j1 = max(int(y0 * k), 0), min(int(y1 * k) + 2, h), max(int(x0 * k), 0), min(int(x1 * k) + 2, w)
        return (slice(i0, max(i1, i0)), slice(j0, max(j1, j0))), *(np.mgrid[i0:max(i1, i0), j0:max(j1, j0)].astype(np.float32)[::-1] / k)
    def put(s, b, h, soft):
        a = s.H[b]; d = np.clip(1 - np.abs(a - h) / max(soft, .01), 0, 1); s.H[b] = np.maximum(a, h) + np.where((a > -50) & (h > -50), d * d * soft / 4, 0)
    def limb(s, pts, z=0., f=.6, soft=5.):
        """Chain of (x, y, radius[, extra height])."""
        R = max(q[2] for q in pts); b, X, Y = s.box(min(q[0] for q in pts) - R, min(q[1] for q in pts) - R, max(q[0] for q in pts) + R, max(q[1] for q in pts) + R); h = np.full(X.shape, -99., np.float32)
        for (x0, y0, r0, *g0), (x1, y1, r1, *g1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0; z0, z1 = (g0 or [0])[0], (g1 or [0])[0]; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1); q = r0 + (r1 - r0) * t
            e = 1 - ((X - x0 - t * dx) ** 2 + (Y - y0 - t * dy) ** 2) / (q * q); h = np.maximum(h, np.where(e > 0, z + z0 + (z1 - z0) * t + f * q * np.sqrt(np.maximum(e, 0)), -99))
        s.put(b, h, soft)
    def blob(s, x, y, rx, ry, a=0., z=0., h=None, soft=5.):
        R = max(rx, ry); b, X, Y = s.box(x - R, y - R, x + R, y + R); c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = (X - x) * c + (Y - y) * n, (Y - y) * c - (X - x) * n; e = 1 - (u / rx) ** 2 - (v / ry) ** 2
        s.put(b, np.where(e > 0, z + (h or .5 * min(rx, ry)) * np.sqrt(np.maximum(e, 0)), -99), soft)
    def poly(s, pts, z, edge=3., soft=.1, dome=0.):
        """Flat plate with a rounded edge."""
        p = np.asarray(pts, float); b, X, Y = s.box(*p.min(0), *p.max(0)); d = np.full(X.shape, 1e9, np.float32); inside = np.zeros(X.shape, bool)
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
            dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
            if y0 != y1: inside ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
        s.put(b, np.where(inside, z - edge + edge * np.sqrt(np.clip(1 - (1 - np.minimum(d / edge, 1)) ** 2, 0, 1)) + dome * np.minimum(d, 40) / 40, -99), soft)
    def cut(s, pts, w, depth):
        """Groove along a line."""
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            b, X, Y = s.box(min(x0, x1) - 3 * w, min(y0, y1) - 3 * w, max(x0, x1) + 3 * w, max(y0, y1) + 3 * w); dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1); s.H[b] -= depth * np.exp(-((X - x0 - t * dx) ** 2 + (Y - y0 - t * dy) ** 2) / (w * w))
def blur(a, sd):
    h, w = a.shape; g = np.exp(-2 * (math.pi * sd) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * g, a.shape)
def onto(P, F, lift=0., soft=1.5):
    """Lay a figure on the plate, its forms run together as in modelled clay."""
    q = (F.H > -50).astype(np.float32)
    if soft: a = blur(F.H * q, soft * F.k) / np.maximum(blur(q, soft * F.k), .05)
    else: a = F.H
    a = np.where(q > 0, a + lift, -99); d = np.clip(1 - np.abs(P.H - a) / 11, 0, 1) * (P.H > 9) * (soft > 1); P.H = np.maximum(P.H, a) + d * d * 11 / 4
def head(F, x, y, d, z=8., s=1.16, beard=False, bow=0., woman=False):
    """Head in three quarters, looking towards d (+1 right), bow: how far the face is sunk."""
    s = max(s, 1.12); q = lambda a, b: (x + d * s * (a * math.cos(bow) - b * math.sin(bow)), y + s * (b * math.cos(bow) + a * math.sin(bow))); L = lambda pts, f=.6, soft=3., zz=0: F.limb([(*q(a, b), r * s) for a, b, r in pts], z + zz, f, soft)
    F.blob(*q(-3, -8), 27 * s, 28 * s, 0, z, 17 * s, 3); L([(2, 4, 21), (11, 22, 13)], .75); L([(-10, 12, 14), (8, 26, 10)], .7)
    L([(8, -10, 7), (24, -11, 6)], .7, 2, 10); L([(19, -9, 5), (27, 7, 6.5)], .8, 2, 9); L([(18, 9, 6), (24, 17, 4)], .5, 2, 8); L([(14, 18, 6), (23, 18, 4)], .55, 2, 8); L([(11, 27, 8), (18, 27, 6)], .6, 2, 8); L([(3, 6, 9), (12, 9, 7)], .4, 3, 11)
    F.cut([q(12, -4), q(20, -4)], 3.4 * s, 6 * s); F.cut([q(14, 15), q(23, 14)], 1.7 * s, 3.5 * s); F.blob(*q(-8, 3), 5 * s, 9 * s, -10 * d, z + 13 * s, 4 * s, 1); F.cut([q(-3, -2), q(-3, 12)], 1.6 * s, 3 * s)
    r = np.random.default_rng(int(x * 7 + y))
    if not woman:
        for i in range(46):                                                                             # curls
            a, e = r.uniform(-2.9, -.35), r.uniform(.45, 1.05); c, v = 27 * math.cos(a) * e - 5, 27 * math.sin(a) * e - 9
            if c > 12 and v > -20: continue
            F.blob(*q(c, v), 6 * s, 4.4 * s, r.uniform(0, 180), z + 15 * s * math.sqrt(max(1 - e * e * .8, 0)), 4.2 * s, 1)
    if beard:
        for i in range(16): F.blob(*q(r.uniform(2, 17), r.uniform(20, 36)), 5 * s, 4 * s, r.uniform(0, 180), z + 9 * s, 4 * s, 1)
def hand(F, x, y, a, z, s=1., curl=.6):
    """Closed hand, a: direction of the fingers in degrees."""
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); F.blob(x, y, 15 * s, 12 * s, a, z, 9 * s, 3)
    for i in range(4): u = (i - 1.5) * 6.2 * s; X, Y = x + c * 8 * s - n * u, y + n * 8 * s + c * u; F.limb([(X, Y, 4.2 * s), (X + c * 10 * s, Y + n * 10 * s, 4 * s), (X + c * 10 * s * (1 + curl) - n * 2, Y + n * 10 * s * (1 + curl), 3.3 * s)], z + 5, .9, .6)
    F.limb([(x - n * 8 * s, y + c * 8 * s, 5 * s), (x + c * 12 * s - n * 13 * s, y + n * 12 * s + c * 13 * s, 3.6 * s)], z + 5, .8, 1)
def arm(F, p, z=10., s=1., h=None, r=(20, 18.5, 14.5, 16.5, 9.5)):
    """Shoulder, elbow, wrist; muscles on both halves."""
    (a, b), (c, d), (e, g) = p; m = lambda u, v, t: u + (v - u) * t; R = [q * s for q in r]
    F.limb([(a, b, R[0], -9), (m(a, c, .22), m(b, d, .22), R[0] * 1.02, -3), (m(a, c, .5), m(b, d, .5), R[1]), (c, d, R[2]), (m(c, e, .32), m(d, g, .32), R[3]), (e, g, R[4])], z, .68, 12)
    F.blob(m(a, c, .24), m(b, d, .24), 36 * s, 17 * s, math.degrees(math.atan2(d - b, c - a)), z + 4, 13 * s, 12); w = math.degrees(math.atan2(d - b, c - a)); F.blob(m(a, c, .55), m(b, d, .55), 27 * s, 12 * s, w, z + 5, 8 * s, 8); n = (-(d - b), c - a); l = math.hypot(*n); n = (n[0] / l, n[1] / l)
    F.cut([(m(a, c, .32) + n[0] * 9 * s, m(b, d, .32) + n[1] * 9 * s), (m(a, c, .85) + n[0] * 5 * s, m(b, d, .85) + n[1] * 5 * s)], 4.2 * s, 3.2); F.cut([(m(c, e, .12), m(d, g, .12)), (m(c, e, .62), m(d, g, .62))], 3.6 * s, 2.4); w = math.degrees(math.atan2(g - d, e - c))
    if h is not False: hand(F, e, g, w if h is None else h, z + 3, s)
def leg(F, p, z=6., s=1., foot=1, r=(32, 33, 22, 24, 12)):
    """Hip, knee, ankle."""
    (a, b), (c, d), (e, g) = p; m = lambda u, v, t: u + (v - u) * t; R = [q * s for q in r]; F.limb([(a, b - 26, R[0] * .8, -9), (a, b + 14, R[0], -3), (m(a, c, .4), m(b, d, .4), R[1]), (c, d, R[2]), (m(c, e, .3), m(d, g, .3), R[3]), (e, g, R[4])], z, .55, 12)
    F.blob(c, d, 14 * s, 17 * s, 0, z + 8, 7 * s, 5); F.cut([(c - 13 * s, d + 16 * s), (c, d + 21 * s), (c + 13 * s, d + 16 * s)], 3.4, 3); F.cut([(m(a, c, .25) - 10 * s, m(b, d, .25)), (m(a, c, .85) - 9 * s, m(b, d, .85))], 6, 3.4); F.blob(m(a, c, .72) - 13 * s, m(b, d, .72), 11 * s, 26 * s, 0, z + 7, 7 * s, 8); F.cut([(m(a, c, .4) + 13 * s, m(b, d, .4)), (m(a, c, .9) + 8 * s, m(b, d, .9))], 5, 3)
    F.limb([(c + 2, d + 22 * s, 6 * s), (m(c, e, .85), m(d, g, .85), 5 * s)], z + 8, .6, 7); F.cut([(m(c, e, .2) - 11 * s * foot, m(d, g, .2)), (m(c, e, .7) - 6 * s * foot, m(d, g, .7))], 4, 2.6)
    if foot: F.limb([(e - foot * 7, g + 6, 11 * s), (e + foot * 26 * s, g + 13, 8 * s)], z + 2, .7, 3)
def torso(F, sh, waist, hip, z=2., s=1., turn=0., robe=False):
    """Chest, belly, hips. sh: both shoulders. turn: middle line shifted towards the side looked at."""
    (a, b), (c, d) = sh; x, y = (a + c) / 2, (b + d) / 2; w = abs(c - a) / 2; (u, v), (p, q) = waist, hip; mid = lambda t: (x + turn * w * .45 + (u - x) * t, y + (v - y) * t)
    F.limb([(x, y + w * .35, w * 1.0), (x + (u - x) * .55, y + (v - y) * .55, w * .84), (u, v, w * .66), (p, q, w * .74), (p, q + 40 * s, w * .62)], z, .34, 10); F.limb([(a, b, 17 * s), (x * .5 + a * .5, y - 15 * s, 18 * s), (x, y - 40 * s, 15 * s), (x * .5 + c * .5, y - 15 * s, 18 * s), (c, d, 17 * s)], z + 5, .55, 14); F.cut([(x - w * .7, y + 2), (x - 6, y + 12), (x + 6, y + 12), (x + w * .7, y + 2)], 3.4, 3)
    if not robe: F.blob(p, q + 24 * s, w * .80, 52 * s, 0, z - 4, w * .42, 18)
    for e in (-1, 1): X, Y = mid(.24); F.blob(X + e * w * .42, Y, w * .43, w * .33, e * 12, z + 7, 10 * s, 8); F.cut([(X + e * 3, Y + w * .30), (X + e * w * .5, Y + w * .36), (X + e * w * .84, Y + w * .14)], 4, 5.5); F.cut([(X + e * w * .84, Y + w * .4 + 13 * i) if j else (X + e * w * .55, Y + w * .55 + 13 * i) for i in range(3) for j in range(2)][:2], 2.4, 3.5)
    F.cut([mid(.06), mid(.95), (p + turn * w * .3, q - 6)], 4, 4.5)
    for i in range(3):
        X, Y = mid(.52 + .17 * i)
        for e in (-1, 1): F.blob(X + e * w * .19, Y, w * .17, w * (.125 + .02 * e * turn), 0, z + w * (.20 - .02 * i), 4 * s, 8)
    for e in (-1, 1):
        F.cut([(u + e * w * .52, v - 8), (p + e * w * .34, q + 6)], 4.5, 4.5)
        for i in range(3): X, Y = mid(.42 + .11 * i); F.cut([(X + e * w * .48, Y + 4), (X + e * w * .80, Y - 7)], 4.2, 2.2)
def ring(F, x, y, rx, ry, a, z, w, teeth=0, spokes=6, hub=.17):
    """Wheel seen at an angle."""
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); at = lambda t, k: (x + k * rx * math.cos(t) * c - k * ry * math.sin(t) * n, y + k * rx * math.cos(t) * n + k * ry * math.sin(t) * c)
    for i in range(spokes): t = i * math.tau / spokes + .2; F.limb([(*at(t, .1), w * .36), (*at(t, .86), w * .30)], z + 2, .9, 1)
    P = [at(t, 1 - w / 2 / rx) for t in np.linspace(0, math.tau, 61)]; F.limb([(*q, w / 2) for q in P], z + 4, .55, .5); F.limb([(*at(t, 1 - w / rx), w * .13) for t in np.linspace(0, math.tau, 61)], z + 9, .8, .5); F.blob(x, y, hub * rx * 1.5, hub * ry * 1.4, a, z + 6, 7, 1); F.cut([(x - .1, y), (x + .1, y)], 3.2, 12)
    for i in range(teeth): t = i * math.tau / teeth; F.limb([(*at(t, .98), w * .19), (*at(t, 1.075), w * .16)], z + 5, .9, .5)
def chain(F, pts, z, r=5.5):
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    for i, t in enumerate(np.arange(0, s[-1], r * 1.8)): a, b = (np.interp(t, s, p[:, k]) for k in (0, 1)); F.blob(a, b, r * 1.25, r * (.95 if i % 2 else .5), 90, z, 5, .5); F.cut([(a, b - 2), (a, b + 2)], 1.6, 5 if i % 2 else 0)
def finish(P, seed):
    n = 2048; m = max(P.H.shape); f = fbm(n, n, 1.5, 6, seed)[:P.H.shape[0], :P.H.shape[1]]; g = fbm(n, n, 1.2, 60, seed + 1)[:P.H.shape[0], :P.H.shape[1]]; return P.H + .8 * f + .03 * g
def south(k):
    """Work: a woman with open arms, three men on each side (photo 18)."""
    P = Field(1480, 700, k); P.H[:] = 0; new = lambda: Field(1480, 700, k)
    for x0, x1, y in ((300, 520, 72), (330, 670, 98), (450, 540, 156), (520, 660, 120), (380, 560, 45), (830, 935, 95), (850, 1010, 60), (1060, 1120, 92), (1075, 1142, 122), (1090, 1150, 150)):          # flashes
        n = max(3, round((x1 - x0) / 60)); q = [(x0 + (x1 - x0) * (i / n), y + (0 if i % 2 else 9)) for i in range(n + 1)]; P.limb([(a, b, 3.4) for a, b in q], 0, .9, 1); P.cut([(a, b + 6) for a, b in q], 2.2, 2.5)
    F = new(); leg(F, ((52, 430), (44, 545), (38, 676))); torso(F, ((18, 178), (138, 172)), (78, 320), (75, 385), turn=.4); head(F, 100, 92, 1, 9); F.limb([(92, 125, 17), (84, 160, 21)], 8, .6); F.blob(95, 372, 66, 40, 8, 6, 15); [F.cut([(40 + 14 * i, 345), (70 + 18 * i, 405)], 2.6, 4) for i in range(5)]; F.poly([(52, 150), (76, 150), (160, 300), (140, 322)], 22, 4); arm(F, ((14, 195), (4, 318), (128, 340)), 12); onto(P, F)
    F = new(); leg(F, ((282, 395), (180, 540), (133, 672)), 3); leg(F, ((262, 390), (232, 545), (192, 680)), 8); torso(F, ((172, 180), (294, 178)), (252, 320), (262, 372), turn=.1); F.blob(262, 368, 52, 46, 0, 8, 17); head(F, 224, 88, 1, 9); F.limb([(222, 122, 17), (232, 158, 20)], 8, .6); arm(F, ((178, 186), (196, 300), (172, 412)), 14, h=100); onto(P, F, 2)
    F = new(); ring(F, 182, 492, 50, 46, 0, 14, 15, 0, 6); F.limb([(168, 428, 9), (182, 492, 7)], 22, .8, 1); chain(F, [(150, 392), (146, 440), (136, 500), (142, 545)], 18); chain(F, [(228, 500), (240, 540), (228, 578)], 18); onto(P, F, 5, .7)
    F = new(); leg(F, ((492, 430), (545, 545), (590, 676)), 4); leg(F, ((430, 430), (394, 545), (388, 678)), 9); torso(F, ((336, 240), (486, 236)), (424, 372), (446, 425), turn=.2); head(F, 386, 148, 1, 11, bow=.25); F.limb([(392, 184, 18), (405, 218, 22)], 9, .6); arm(F, ((492, 252), (500, 368), (428, 428)), 14, h=200); onto(P, F, 2)
    F = new(); F.poly([(430, 282), (488, 300), (292, 694), (230, 662)], 25, 2.5); F.poly([(430, 282), (444, 286), (246, 668), (230, 662)], 33, 2.5); F.poly([(474, 296), (488, 300), (292, 694), (277, 688)], 33, 2.5); onto(P, F, 0, .7); F = new(); arm(F, ((336, 252), (352, 348), (384, 444)), 24, h=70); onto(P, F, 4)
    F = new(); [F.poly(q, 9, 3) for q in ([(632, 178), (652, 178), (655, 552), (634, 552)], [(824, 130), (846, 130), (832, 430), (816, 430)], [(848, 175), (858, 175), (852, 466), (826, 466)])]; F.cut([(642, 190), (645, 540)], 2, 4); onto(P, F)
    F = new(); torso(F, ((698, 152), (808, 150)), (750, 268), (752, 320), 3, turn=0, robe=True); F.H = np.minimum(F.H, 23); [F.blob(x, 192, 25, 22, 0, 12, 13, 9) for x in (721, 777)]; [F.cut([(x - 20, 206), (x, 215), (x + 20, 206)], 2.5, 4) for x in (721, 777)]; head(F, 742, 66, 1, 7, woman=True); [F.limb([(722 - 4 * i, 40 + 13 * i, 8), (716 - 2 * i, 60 + 12 * i, 7)], 15, .7, 1) for i in range(3)]; F.limb([(738, 36, 15), (712, 60, 13)], 10, .7, 2); F.limb([(746, 100, 14), (752, 138, 18)], 7, .6)
    for p in (((694, 156), (575, 132), (462, 98)), ((812, 156), (920, 118), (1026, 64))): arm(F, p, 7, .84, r=(18, 15, 12, 13, 8))
    for x in (566, 600, 632, 664, 840, 868): s_ = -1 if x < 750 else 1; F.limb([(x, 138 if x < 750 else 146, 9), (x + 6 * s_, 158, 6)], 9, .6, 3)
    leg(F, ((790, 380), (802, 520), (752, 676)), 0, .9); F.poly([(692, 300), (800, 288), (816, 420), (812, 545), (788, 645), (664, 654), (670, 430)], 14, 9)
    for i, (x0, x1, r_) in enumerate(((700, 676, 12), (714, 702, 11), (729, 728, 11), (744, 752, 10), (757, 773, 9))): F.limb([(x0, 306, r_ * .6), ((x0 + x1) / 2 - 3, 470, r_ * .9), (x1, 648, r_)], 13, 1.0, .5); F.cut([((x0 + 7), 312), (x1 + 12, 646)], 2.6, 7)
    for q in ([(706, 304), (762, 340), (812, 410)], [(724, 300), (780, 326), (812, 370)], [(800, 400), (782, 500), (766, 600)], [(810, 430), (800, 540), (782, 630)]): F.limb([(a, b, 8) for a, b in q], 13, .9, 2)
    onto(P, F, 2)
    F = new(); leg(F, ((1080, 440), (1112, 548), (1184, 672)), 6); torso(F, ((952, 246), (1092, 240)), (1026, 392), (1034, 440), turn=-.2); head(F, 1002, 168, -1, 11, beard=True, bow=.3); F.limb([(1014, 204, 18), (1020, 226, 23)], 9, .6); onto(P, F, 1); F = new(); ring(F, 1000, 580, 94, 118, 0, 14, 30, 44, 8, .13); onto(P, F, 4, .5); F = new(); arm(F, ((950, 258), (938, 356), (944, 448)), 20, h=60); arm(F, ((1096, 256), (1098, 352), (986, 440)), 22, h=170); onto(P, F, 4)
    F = new(); leg(F, ((1238, 420), (1216, 540), (1190, 676)), 2); leg(F, ((1238, 410), (1262, 560), (1268, 678)), 7, foot=1); torso(F, ((1178, 172), (1276, 160)), (1232, 318), (1234, 362), turn=-.5); F.blob(1226, 386, 48, 45, 0, 8, 18); head(F, 1180, 72, -1, 9, bow=-.12); F.limb([(1192, 108, 17), (1206, 144, 20)], 8, .6); onto(P, F, 1); F = new(); F.limb([(1096, 408, 9), (1222, 452, 9)], 20, .9, 1); F.limb([(1216, 462, 13), (1192, 510, 10), (1166, 552, 14)], 22, .9, 1); arm(F, ((1182, 184), (1172, 306), (1148, 412)), 17, h=95); hand(F, 1204, 450, 200, 26); onto(P, F, 4)
    F = new(); leg(F, ((1350, 420), (1334, 540), (1346, 676)), 5, foot=-1); leg(F, ((1440, 420), (1452, 540), (1456, 676)), 5); torso(F, ((1314, 180), (1462, 178)), (1386, 322), (1390, 380), turn=-.1); head(F, 1380, 72, -1, 9); F.limb([(1392, 108, 18), (1390, 146, 23)], 8, .6); onto(P, F, 1); F = new(); F.limb([(1372, 400, 7), (1376, 630, 7)], 20, 1, 1); F.poly([(1328, 624), (1424, 622), (1424, 668), (1400, 692), (1376, 700), (1350, 692), (1328, 668)], 22, 4, dome=-3); F.cut([(1376, 630), (1376, 670)], 3, -5); arm(F, ((1312, 192), (1322, 302), (1362, 384)), 17, h=50); arm(F, ((1466, 192), (1446, 304), (1394, 384)), 18, h=150); onto(P, F, 4)
    return finish(P, 3)
def north(k):
    """Transport: a woman with a torch on a winged wheel among six men with their tools (photo 16)."""
    P = Field(1480, 700, k); P.H[:] = 0; new = lambda: Field(1480, 700, k)
    F = new(); F.limb([(118, 160, 14), (120, 280, 19), (116, 410, 13)], 10, .5, 2); F.limb([(116, 440, 12), (122, 560, 22), (118, 694, 17)], 10, .5, 2); F.cut([(134, 170), (128, 400)], 2, 4); onto(P, F); F = new(); leg(F, ((36, 420), (26, 545), (20, 676)), 6); leg(F, ((62, 410), (54, 545), (62, 676)), 3); torso(F, ((6, 160), (92, 168)), (38, 310), (40, 372), turn=.5); head(F, 46, 72, 1, 10); F.limb([(38, 108, 17), (42, 142, 20)], 8, .6); arm(F, ((90, 180), (72, 306), (108, 408)), 14, h=60); onto(P, F, 3)
    F = new(); leg(F, ((198, 400), (206, 520), (210, 676)), 4); leg(F, ((300, 400), (326, 520), (330, 676)), 4); torso(F, ((172, 198), (296, 204)), (240, 334), (248, 388), turn=.2); head(F, 236, 92, 1, 11, bow=.3); F.limb([(218, 130, 18), (226, 172, 22)], 9, .6); onto(P, F, 1); F = new(); F.limb([(290, 380, 6), (292, 505, 6)], 18, 1, 1); F.poly([(254, 492), (340, 492), (344, 520), (254, 520)], 26, 5); F.poly([(152, 520), (352, 520), (366, 530), (366, 552), (312, 560), (160, 560), (152, 552)], 30, 5); F.poly([(196, 556), (302, 556), (290, 590), (296, 630), (202, 630), (208, 590)], 22, 5); F.poly([(154, 626), (334, 626), (334, 700), (154, 700)], 29, 4); arm(F, ((170, 210), (176, 322), (276, 368)), 17, h=10); arm(F, ((300, 216), (312, 300), (292, 356)), 12, h=100); onto(P, F, 2)
    F = new(); leg(F, ((400, 440), (420, 575), (362, 676)), 3); leg(F, ((390, 428), (530, 526), (572, 672)), 9); torso(F, ((326, 254), (462, 268)), (408, 386), (406, 432), turn=.25); head(F, 392, 164, 1, 11, beard=True, bow=.3); F.limb([(372, 202, 18), (382, 236, 23)], 9, .6); onto(P, F, 1); F = new(); F.limb([(484, 420, 42), (556, 386, 42), (584, 374, 22), (612, 368, 19)], 10, .55, 1); F.blob(494, 410, 24, 30, 20, 26, 9, 1); F.cut([(488, 404), (500, 414)], 12, 12); [F.cut([(520 + i * 13, 356 - i * 3), (532 + i * 13, 438 - i * 9)], 2, 4) for i in range(4)]; arm(F, ((326, 266), (366, 382), (486, 436)), 18, h=15); hand(F, 566, 456, 190, 22); onto(P, F, 3)
    F = new(); [F.limb([(x, y, 7) for x, y in q], 5, .8, 1) for q in ([(430, 52), (440, 18), (500, 22), (540, 44), (640, 40)], [(446, 62), (490, 38), (540, 60), (610, 66)], [(424, 40), (470, 10), (520, 26), (560, 24), (630, 22)])]; onto(P, F)
    F = new(); hair = lambda j: [(770 + i * 12, 40 + j * 8.5 + 4 * math.sin(i * .9 + j * .5) + i * .5) for i in range(18)]; [F.limb([(x, y, 5.2) for x, y in hair(j)], 6, 1, .5) for j in range(7)]; onto(P, F)
    F = new(); F.poly([(612, 150), (660, 150), (704, 290), (672, 320), (630, 240)], 9, 4); [F.cut([(622 + 11 * i, 155), (652 + 13 * i, 296)], 2.4, 4.5) for i in range(4)]; torso(F, ((664, 176), (832, 200)), (752, 300), (752, 330), 3, turn=-.2, robe=True); F.H = np.minimum(F.H, 25); [F.blob(x, y, 28, 25, 0, 12, 14, 9) for x, y in ((722, 222), (790, 226))]; [F.cut([(x - 22, y + 17), (x, y + 26), (x + 22, y + 17)], 2.5, 4) for x, y in ((722, 222), (790, 226))]
    head(F, 738, 78, -1, 10, 1.1, woman=True); F.limb([(752, 44, 17), (772, 72, 15)], 12, .7, 2); F.limb([(752, 118, 16), (756, 158, 21)], 9, .6); arm(F, ((662, 178), (566, 154), (468, 116)), 10, .95, h=200); arm(F, ((836, 214), (826, 330), (842, 436)), 14, .92, h=80); F.limb([(446, 56, 14), (448, 86, 10), (446, 136, 8)], 16, .8, 1)
    F.poly([(690, 318), (802, 302), (826, 450), (822, 520), (690, 536), (666, 530), (668, 420)], 15, 7)
    for i in range(8): F.limb([(696 + i * 3, 322, 4), (676 + i * 19, 440 + i * 3, 7.5), (672 + i * 22, 526, 9)], 15, 1, .5)
    [F.limb([(690, 322 + 12 * i, 8), (752, 334 + 13 * i, 9), (806, 316 + 18 * i, 7)], 17, .9, 1) for i in range(3)]; F.limb([(730, 344, 7), (790, 420, 8), (822, 452, 6)], 18, 1, 1); onto(P, F, 2)
    F = new(); ring(F, 846, 592, 62, 120, 0, 12, 26, 0, 7, .16); onto(P, F, 3); F = new()
    for i in range(10): a = math.radians(188 - i * 11.5); q = (800 + 200 * math.cos(a) * (1 - .035 * i), 548 - 90 * math.sin(a) * -1 * 1.0 if False else 548 + 88 * math.sin(math.radians(8 + i * 9.2))); F.limb([(796, 548 + i * 3, 8), (*q, 9.5)], 25 - i * .5, .7, .5); F.cut([(790, 556 + i * 3), (q[0] + 4, q[1] + 8)], 2, 5)
    F.limb([(616, 560, 12), (690, 526, 14), (780, 518, 15), (806, 548, 14)], 28, .7, 1)
    for j in range(3): [F.blob(716 + i * 19 + j * 7, 538 + j * 16 + i * 2, 12, 9, 20, 30 - j, 6, .5) for i in range(5 - j)]
    for i in range(6): F.limb([(900, 556 + i * 8, 7), (968 - i * 9, 566 + i * 17, 8)], 12, .7, .5); [F.blob(918 + (i % 3) * 14, 560 + i * 9, 9, 7, 30, 17, 5, .5) for _ in (0,)]
    for i in range(5): F.limb([(690 + i * 26, 640, 11), (690 + i * 27, 690, 11)], 12, .7, .5)
    onto(P, F, 3)
    F = new(); leg(F, ((966, 452), (980, 566), (992, 676)), 4, foot=-1); leg(F, ((1040, 452), (1036, 566), (1066, 676)), 6); torso(F, ((948, 222), (1082, 216)), (1006, 366), (1004, 418), turn=-.25); head(F, 984, 116, -1, 11, bow=.2); F.limb([(1002, 152, 18), (1010, 192, 23)], 9, .6); onto(P, F, 1)
    F = new(); F.limb([(866, 428, 12), (1010, 446, 13)], 22, .8, 1); F.blob(1030, 448, 30, 27, 0, 22, 12, 1); F.cut([(1036, 440), (1062, 430)], 9, 26); arm(F, ((946, 236), (930, 352), (888, 424)), 17, h=95); arm(F, ((1086, 230), (1064, 336), (984, 428)), 19, h=120); onto(P, F, 4)
    F = new(); leg(F, ((1194, 420), (1128, 530), (1118, 676)), 7, foot=-1); leg(F, ((1200, 420), (1206, 540), (1196, 676)), 2); torso(F, ((1132, 196), (1238, 190)), (1184, 326), (1192, 372), turn=-.4); F.blob(1194, 396, 44, 42, 0, 8, 17); head(F, 1126, 108, -1, 10, bow=.2); F.limb([(1150, 142, 18), (1168, 178, 22)], 8, .6); onto(P, F, 1); F = new(); arm(F, ((1174, 206), (1144, 326), (1092, 428)), 18, h=110); chain(F, [(1092, 456), (1070, 490), (1068, 546), (1088, 520), (1104, 480)], 20, 7); onto(P, F, 3)
    F = new(); leg(F, ((1358, 426), (1322, 536), (1316, 676)), 6, foot=-1); leg(F, ((1436, 420), (1438, 546), (1442, 676)), 5); torso(F, ((1326, 236), (1462, 220)), (1386, 360), (1396, 412), turn=-.15); head(F, 1372, 112, -1, 11, bow=.15); F.limb([(1396, 148, 19), (1398, 192, 24)], 9, .6); onto(P, F, 1); F = new(); F.limb([(1252, 240, 8), (1374, 184, 8)], 22, 1, 1); arm(F, ((1326, 248), (1288, 346), (1240, 270)), 17, h=250); arm(F, ((1466, 234), (1462, 336), (1406, 416)), 17, h=120); onto(P, F, 3)
    F = new(); F.poly([(1366, 476), (1402, 476), (1412, 566), (1398, 580), (1370, 580), (1356, 566)], 24, 6); [F.cut([(1366 + 9 * i, 492), (1364 + 10 * i, 556)], 2.2, 7) for i in range(5)]; F.limb([(1372, 474, 5), (1384, 440, 5), (1400, 474, 5)], 20, 1, 1); F.blob(1238, 612, 50, 50, 0, 8, 22, 1); F.cut([(1237, 611), (1239, 613)], 24, 34); F.poly([(1160, 652), (1312, 648), (1316, 684), (1160, 688)], 24, 5); F.limb([(1228, 526, 11), (1230, 560, 10)], 14, .9, 1); onto(P, F, 3)
    return finish(P, 5)

def lay(h, name=None):
    """Height in plate units -> metres, 7 cm at the most."""
    return np.clip(h, -4, 52) * .0025 * .72
def slate(h, k, seed, lime=.35):
    """Dark painted metal: paler where hands and rain wear it, dark hollows and undersides, runs of lime. h in plate units, row 0 on top."""
    H, W = h.shape; n = max(H, W); a, b, c = (fbm(n, n, q, lo, seed + i)[:H, :W] for i, (q, lo) in enumerate(((1.7, 2), (1.1, 20), (.7, 90)))); s = blur(h, .8 * k); gy, gx = np.gradient(s, 1 / k); l = np.sqrt(1 + gx * gx + gy * gy); sky = (.62 * -(-gy) * 1. + .22 * gx * -1 + .55) / l
    deep = np.clip(h - blur(h, 11 * k), -14, 0) + 1.3 * np.clip(h - blur(h, 3 * k), -4, 0); high = smooth(10, 44, s)
    C = hexc('474e4d')[None, None] * (1 + .06 * a + .04 * b + .015 * c)[..., None]; C = C + (np.clip(.10 + .50 * high + .08 * a + .06 * b + .5 * np.clip(sky - .55, 0, .6), 0, .8) * smooth(-9, -1, deep))[..., None] * (hexc('b4bbb4') - C); C *= np.clip(.56 + .84 * np.clip(sky, 0, 1.2), .45, 1.25)[..., None] * (1 + .045 * deep)[..., None].clip(.35, 1)
    if lime:
        r = np.random.default_rng(seed); L_ = np.zeros((H, W), np.float32); X = np.arange(W)
        for _ in range(int(110 * lime)):
            x, y = r.integers(0, W), int(H * r.uniform(.25, .95)); d, w = int(k * r.uniform(12, 95)), k * r.uniform(1.5, 5); e = slice(y, min(y + d, H)); t = np.arange(e.stop - e.start)[:, None] / d; L_[e] += np.exp(-((X - x - 2 * k * np.sin(t * 5 + x)) / w) ** 2) * (1 - t) * r.uniform(.3, 1)
        m = np.clip(L_, 0, 1) * smooth(8, 20, h) * smooth(-1.2, .8, b); C += (.7 * m)[..., None] * (hexc('c4c8c0') - C)
    return C
def scales():
    """Cast strip beside the doors, .66 x .686 m (two rows): long hexagons, in each two arches one inside the other round a dark slot, ribs and beads between the columns (photo 17). Units: mm."""
    F = Field(660, 686, 1.55); F.H[:] = 0
    for row in range(-1, 3):
        y = row * 343 + 20
        for c in (72, 213, 354, 495):
            G_ = lambda *q: [(c + .66 * a, y + b) for a, b in q]; F.poly(G_((-92, 60), (-62, 48), (-34, 2), (34, 2), (62, 48), (92, 60), (92, 420), (-92, 420)), 15, 5)
        for c in (72, 213, 354, 495):
            G_ = lambda *q: [(c + .66 * a, y + b, r) for a, b, r in q]; F.limb(G_((-94, 62, 7), (-62, 50, 7), (-34, 6, 7), (34, 6, 7), (62, 50, 7), (94, 62, 7)), 17, .9, 1)
            F.limb(G_((-51, 352, 8), (-51, 132, 8), (-26, 88, 8), (26, 88, 8), (51, 132, 8), (51, 352, 8)), 17, 1.0, .5); F.limb(G_((-25, 352, 6.5), (-25, 146, 6.5), (-9, 120, 6.5), (9, 120, 6.5), (25, 146, 6.5), (25, 352, 6.5)), 15, 1.0, .5)
            F.cut([(c, y + 146), (c, y + 350)], 9, 15); [F.cut([(c + q, y + 142), (c + q, y + 350)], 5, 9) for q in (-25, 25)]; [F.cut([(c + q, y + 100), (c + q, y + 350)], 4, 12) for q in (-44, 44)]
        F.cut([(0, y - 2), (565, y - 2)], 3, 7)
    F.H[:, int(566 * F.k):] = 0; [F.limb([(x, -30, 21), (x, 720, 21)], 8, 1, .1) for x in (594, 638)]
    for i in range(3): [F.limb([(572, 250 + 30 * i + j * 686, 13), (616, 262 + 30 * i + j * 686, 14), (662, 284 + 30 * i + j * 686, 13)], 28, .9, .5) for j in (-1, 0, 1)]
    return F.H
def charcoal(h, k, seed):
    """Even dark iron: only the hollows darker, the ridges a little rubbed."""
    n = max(h.shape); f = fbm(n, n, 1.4, 3, seed)[:h.shape[0], :h.shape[1]]; q = h - blur(h, 7 * k); return hexc('3b403e')[None, None] * (np.clip(1 + .065 * q, .28, 1.60) * (1 + .05 * f))[..., None]

# ---- tile panels: small square stones on a grid, 12 pixels each, drawn as colour numbers ------------------------------------
PX = 12; PAL = [hexc(c) for c in ('cfc7b2', '80766b', '2c2a2b', '748fad', 'b27a2e', '6d6b6c', 'e4dfd0', '67534a', '646a70')]      # cream, brown grey, black, blue, ochre, grey, white, red brown, slate blue
CREAM, BROWN, BLACK, BLUE, OCHRE, GREY, WHITE, RED, SLATE = range(9)
def tri(x, p): return np.abs(((x / p) % 1) - .5) * 2                                                     # 1 at multiples of p, 0 half way
def rim(t, a, wrap=False):
    """Stones of kind a that touch another kind become black."""
    q = t == a; n = np.ones_like(q)
    for ax in (0, 1):
        for d in (-1, 1): m = np.roll(q, d, ax); e = [slice(None)] * 2; e[ax] = 0 if d > 0 else -1; m[tuple(e)] = m[tuple(e)] if wrap and ax == 1 else True; n &= m
    t[q & ~n] = BLACK
def stones(t, seed, over=None, joint=.30):
    """Colour numbers (row 0 on top) -> colour and height pictures. over: (mask, colour numbers, cell numbers, joint mask) of parts not laid on the grid."""
    r = np.random.default_rng(seed); h, w = t.shape; H, W = h * PX, w * PX; y, x = np.mgrid[0:H, 0:W]; j, i = y // PX, x // PX; pal = np.array(PAL); v = r.normal(0, 1, (h, w)); q = r.normal(0, .35, (2, h, w)); a = np.abs(x % PX - (PX - 1) / 2 + q[0][j, i]); b = np.abs(y % PX - (PX - 1) / 2 + q[1][j, i]); s = smooth(6.1, 5.1, np.maximum(a, b)); lab, var = t[j, i], v[j, i]
    if over is not None: m, l2, c2, j2 = over; lab = np.where(m, l2, lab); var = np.where(m, r.normal(0, 1, 9999)[c2 % 9999], var); s = np.where(m, j2, s)
    spread = np.array([.045, .13, .18, .10, .10, .13, .03, .16, .13])[lab]; C = pal[lab] * (1 + spread * var)[..., None]; C[..., 2] *= 1 + .03 * np.roll(var, PX * 3, 1); g = np.where(np.isin(lab, (CREAM, WHITE)), joint, 1.) ; J = np.where(np.isin(lab, (CREAM, WHITE))[..., None], hexc('a79f8d'), hexc('b3ab9a')); n = max(H, W); f = fbm(n, n, 1.5, 2, seed)[:H, :W]; C *= (1 + .035 * f)[..., None]
    return C + ((1 - s) * g * .8)[..., None] * (J - C), .0011 * s + .0004 * var * s
def wings():
    """Winged wheel over waves (photo 15), 108 x 66 stones; the drawing runs in the 1416 x 876 pixels of the straightened photo."""
    h, w = 66, 108; Y, X = np.mgrid[0:h, 0:w]; X, Y = (X + .5) * 1416 / w, (Y + .5) * 876 / h; t = np.zeros((h, w), int); u = np.where(X < 718, X, 1436 - X); st = lambda v, q: np.floor(v / q) * q
    for x0, x1, a, b in ((25, 560, 78, 160), (62, 470, 174, 250), (92, 470, 263, 336), (155, 520, 349, 405)):                          # feathers, thinner towards the tip
        t[(u > x0) & (u < x1) & (Y > a) & (Y < b - 26 * (u < x0 + 62) * (b < 330))] = BROWN
    t[(u > 400) & (u < 560) & (Y > 85) & (Y < 430)] = BROWN; t[(Y > 410) & (Y < 578) & (u > 312 + (Y - 428) * .92) & (u < 562 + 40 * (Y < 545))] = BROWN
    rim(t, BROWN); r = np.random.default_rng(3); q = t == BROWN; t[q & (r.random(t.shape) < .45)] = BLACK; t[q & (u > 385) & (u < 440)] = np.where(r.random(int((q & (u > 385) & (u < 440)).sum())) < .5, BLACK, BROWN)
    bl = np.zeros(t.shape, bool)
    for x, y, a in ((497, 152, 57), (480, 225, 42), (505, 300, 60), (532, 352, 40)): bl |= np.hypot(u - x, (Y - y) * .95) < a
    t[bl] = BLUE; e = ~bl & (np.roll(bl, 1, 1) | np.roll(bl, -1, 1) | np.roll(bl, 1, 0) | np.roll(bl, -1, 0)) & (Y < 345); t[e] = BLACK
    for x, y, a in ((495, 150, 34), (502, 300, 22)): d = np.maximum(np.abs(u - x), np.abs(Y - y)); t[d < a] = BLACK; t[d < a - 13] = WHITE
    t[(np.abs(u - 474) < 13) & (np.abs(Y - 222) < 26)] = WHITE; t[(np.abs(u - 500) < 9) & (np.abs(Y - 238) < 20)] = BLACK
    P = np.abs(((X - 180) / 360) % 1 - .5) * -2 + 1; up = 630 + 88 * P; t[(Y > 575) & (Y > up - 38) & (Y < up - 24) & (X > 180) & (X < 1262) & (np.arange(w) % 3 < 2)] = GREY; t[(Y > up)] = BROWN; t[Y > up + 134] = CREAM
    k = (Y > 575); z = t.copy(); z[~k] = CREAM; rim(z, BROWN, True); z[:, 0] = np.where(z[:, 0] == BLACK, BROWN, z[:, 0]); t[k] = z[k]; t[Y > 806 + 118 * P] = BLUE
    f = t == CREAM; t[f & ((np.abs(X - 172) < 7) | (np.abs(X - 1246) < 7)) & (Y > 142) & (Y < 600) & ((Y // 13).astype(int) % 5 < 4)] = GREY; c = (np.arange(w) // 4) % 2; t[f & (X > 565) & (X < 875) & (np.abs(Y - 110 - 14 * c) < 7) & (np.arange(w) % 4 < 2)] = BLACK
    i, j = np.arange(w), np.arange(h); t[(np.arange(h)[:, None] < 2 + np.maximum(3 - np.abs(i % 6 - 3), 0)[None]) & (t == CREAM)] = OCHRE; d = 1 + np.maximum(3 - np.abs(j % 6 - 3), 0)[:, None]; t[((i[None] < d) | (i[None] >= w - d)) & (t == CREAM) & (Y < up - 5)] = OCHRE
    # wheel: rings of stones
    H, W = h * PX, w * PX; y, x = (np.mgrid[0:H, 0:W] + .5) * 1416 / W; x, y = y * 0 + x, y; dx, dy = x - 720, y - 390; q = np.hypot(dx, dy); a = np.arctan2(dy, dx); T = 13.; ring_ = np.floor(q / T).astype(int); m = np.maximum(np.round(math.tau * (ring_ + .5)).astype(int), 6); g = (a / math.tau * m) % 1; c = np.floor(a / math.tau * m).astype(int)
    tooth = lambda ro, ri: np.where(np.abs(((a / math.tau * 12) % 1) - .5) > .5 - .27 * (1 - .22 * smooth(ri, ro, q)), ro, ri); R0, R1 = tooth(217, 178), tooth(142, 112); lab = np.full(q.shape, BLUE)
    edge = lambda o, i_: (q > tooth(o, i_) - 14) | ((q > i_ - 14) & (np.abs(np.abs(((a / math.tau * 12) % 1) - .5) - (.5 - .27 * (1 - .22 * smooth(i_, o, q)))) * math.tau / 12 * q < 7) & (q < o))
    lab[edge(217, 178)] = BLACK; lab[q < R1] = BROWN; lab[edge(142, 112) & (q < R1 + 5) & (q > 98)] = BLACK; lab[q < 52] = BLACK; lab[q < 38] = WHITE
    js = smooth(.5, 1.6, np.minimum(np.minimum(q % T, T - q % T), np.minimum(g, 1 - g) * q * math.tau / m) * 1.0); return stones(t, 11, (q < R0, lab, ring_ * 131 + c, js))
def band(end=False):
    """Band on the round corners (photo 60), 30 x 52 stones, from peak to peak; end: 15 stones from the border to the first peak."""
    h, P = 52, 30; i = np.arange(15 if end else P)[None]; j = np.arange(h)[:, None]; x = i + (15 if end else 0); d = np.minimum(x % P, P - x % P) + 0. ; t = np.zeros((h, i.size), int) + 0 * i; up = np.floor(37 + d * 7 / 15); t[(j >= up) & (j < up + 8)] = GREY; q = t.copy(); rim(t, GREY, not end)
    if end: t[:, 0][(q[:, 0] == GREY)] = GREY
    t[(j == up - 3) & ((x + j) % 3 < 2)] = BLACK; D = np.abs(x % P - 15) / 6.5 + np.abs(j - 32.5) / 3.4; t[(D < 1) & (np.broadcast_to(True, t.shape))] = GREY; t[(D < 1.) & ((x + j) % 2 == 0)] = BLACK
    if end: t[(D < 9) & (j < 36) & (t != CREAM)] = CREAM
    t[j >= 47.2 + d * 5 / 9] = BLUE; t[(j < 1 + np.maximum(3 - np.abs(x % 6 - 3), 0) + 1)] = OCHRE; w = 9 + (x // 2) % 2; t[(j == w) & ((i >= 13) if end else (i >= 0))] = BLACK
    if end: t[(i < 3 + np.maximum(3 - np.abs(j % 6 - 3), 0)) & (j < up - 1)] = OCHRE; t[(i == 13 + (j // 2) % 2) & (j >= 9) & (j < up - 3)] = BLACK
    return stones(t, 21 + end)
def frieze():
    """Over the doors, in the shade of the canopy: 26 x 28 stones, one wave (photos 15, 60)."""
    h, P = 28, 26; i = np.arange(P)[None]; j = np.arange(h)[:, None]; d = np.minimum(i, P - i) + 0.; t = np.full((h, P), BROWN); r = np.random.default_rng(8); t[r.random(t.shape) < .3] = GREY; up = np.floor(4 + d * 8 / 13)
    for a, b, c in ((0, 1, GREY), (1, 3, RED), (3, 4, GREY), (4, 12, BLACK), (12, 13, GREY), (13, 40, BROWN)): t[(j >= up + a) & (j < up + b)] = c
    t[(j >= 20 + d * 8 / 9) & (j < 21 + d * 8 / 9)] = GREY; H = np.abs(i - 13) / 4.6 + np.maximum(j - 3, 0) / 4.5; t[(H < 1) & (j >= 2 + (np.abs(i - 13) < 1))] = BLACK; t[0] = GREY; t[-1] = GREY; return stones(t, 31, joint=.6)
def panel():
    """Between the floors of the straight wings: 34 x 28 stones."""
    h, w = 28, 34; i = np.arange(w)[None]; j = np.arange(h)[:, None]; P = 11; d = np.minimum((i - 6) % P, P - (i - 6) % P) + 0.; t = np.zeros((h, w), int); up = np.floor(15 + d * .75); t[(j >= up) & (j < up + 5)] = GREY; rim(t, GREY, True); t[(j == up - 2) & ((i + j) % 3 < 2)] = BLACK; t[j >= 22 + d * .8] = BLUE
    D = np.abs((i - 6) % P - 5.5) / 3.2 + np.abs(j - 12.) / 2.6; t[(D < 1) & (i > 5) & (i < 28)] = BLACK; e = np.minimum(np.minimum(i, w - 1 - i), j); t[(e < 1 + (i + j) % 4 // 2) & (j < up)] = OCHRE; t[(j == 5) & (i > 4) & (i < 29) & (i % 3 < 2)] = BLACK; return stones(t, 41)
TW, TH = 2048, 1024; SPOT = dict(wings=(6, 6, 1296, 792), band=(1316, 6, 360, 624), end=(1690, 6, 180, 624), frieze=(1316, 644, 312, 336), panel=(1636, 644, 408, 336))                 # x, y from the top, w, h
def uv(name, u, v):
    """Place in the tile sheet, u to the right, v up, both 0..1."""
    x, y, w, h = SPOT[name]; return ((x + .5 + u * (w - 1)) / TW, 1 - (y + h - .5 - v * (h - 1)) / TH)
def tiles():
    C = np.tile(hexc('a59c8c'), (TH, TW, 1)); N = np.zeros((TH, TW))
    for n, f in (('wings', wings), ('band', band), ('end', lambda: band(True)), ('frieze', frieze), ('panel', panel)):
        c, h = f(); x, y, w, H = SPOT[n]; q = 5; m = 'wrap' if n in ('band', 'frieze') else 'edge'; c = np.pad(np.pad(c, ((0, 0), (q, q), (0, 0)), m), ((q, q), (0, 0), (0, 0)), 'edge'); h = np.pad(np.pad(h, ((0, 0), (q, q)), m), ((q, q), (0, 0)), 'edge'); s = (slice(y - q, y + H + q), slice(x - q, x + w + q)); C[s] = c[:C[s].shape[0], :C[s].shape[1]]; N[s] = h[:N[s].shape[0], :N[s].shape[1]]
    return C, N
RK = 1.2; RH, RW = 1748, 1776                                                                              # both plates in one sheet, south below, 1776 x 840 each
def cast():
    a, b = north(RK), south(RK); return a, b
GS = 1024; GLASS = dict(dirt=(0, 0, .5, 1.), folds=(.5, 0, 1., 1.))                                         # u0, v0, u1, v1
def glass():
    """Panes one cannot see through: grey-green wired glass with dust, and soft pale curtains almost closed (photos 15, 60)."""
    n = GS; q = lambda b, lo, sd: fbm(n, n, b, lo, sd); a, b, c = q(2.2, 2, 51), q(1.6, 6, 52), q(1.0, 30, 53); y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; x2 = x * 2 % 1; mix = lambda C, k, col: C + k[..., None] * (hexc(col) - C)
    D = np.full((n, n, 3), hexc('66716e'), np.float32) * (1 + .09 * a + .03 * b + .02 * c)[..., None]; D = mix(D, .16 * smooth(-.5, 2., b - .5 * a), '8c9793'); D = mix(D, .22 * smooth(-.4, 2., a), '46504d')
    w = x2 + .012 * np.sin(y * 4 + 1) * np.sin(x2 * 9); f = .5 + .5 * np.cos(math.tau * (w * 5.3 + .35 * np.sin(math.tau * w * 1.3) + .2)); g = .5 + .5 * np.cos(math.tau * (w * 11.7 + .3 * np.sin(math.tau * w * 2.1))); E = np.full((n, n, 3), hexc('c9ccc2'), np.float32) * (.62 + .26 * f ** .8 + .10 * g * (.4 + .6 * f) + .02 * b)[..., None] * (1 - .10 * smooth(.8, 1., y))[..., None]
    op = smooth(.885, .90, x2 + .012 * np.sin(y * 5)); E = mix(E, .95 * op, '101413'); m = n // 2; out = D.copy(); out[:, m:] = E[:, m:]; return out
def everything(save):
    """Paints st_*."""
    tex.TEX = TEX; save(glass(), 'st_glass_c', 86)
    a, b = cast(); g = np.zeros((RH - 2 * a.shape[0], a.shape[1])); C = np.concatenate([slate(a, RK, 5, 1.), np.tile(hexc('4b5251'), (*g.shape, 1)), slate(b, RK, 9, .35)]); f = lambda h: lay(h - blur(h, 7 * RK)); N = np.concatenate([f(a), g, f(b)]); save(C[::-1], 'st_cast_c', 86); save(cp.nor(N[::-1], RH / RK / 400), 'st_cast_n', 70)
    h = scales(); k = 1.55; save(charcoal(h, k, 14)[::-1], 'st_scales_c', 86); save(cp.nor(h[::-1] * .001, .686), 'st_scales_n', 80); C, N = tiles(); save(C[::-1], 'st_tiles_c', 90); save(cp.nor(N[::-1], TH / PX * .0215), 'st_tiles_n', 70)
