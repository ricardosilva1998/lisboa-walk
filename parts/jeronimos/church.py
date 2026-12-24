# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Church: south front, bell tower, west front with the gate lobby, transept, choir, roofs. Measures from cams.py (013, 359, 171) and the straight-on photo 1542 (1 pixel = 1.74 cm)."""
import math
import numpy as np
from kit import *
from wing import cornice as _c, gargoyle
WALL, TOWER = -7.7, -8.9                                             # v of the nave wall and of the tower
AX = 140.4                                                           # axis of the south portal
WIN_L, WIN_R, B1, B2, B3 = 130.05, 150.75, 124.35, 135.55, 145.35
def px(x, y): return (x - 962) * .01745, .95 + (1382 - y) * .0174     # photo 1542 -> y from the portal axis, z
CREST0, CREST1 = 17.50, 19.35
STONE = 'ashlar'

def frieze(m, y0, y1, o=0.):
    """Cornice of the nave from the lower rope to the cresting's foot."""
    if FAR: run(m, [(o, 15.2), (o + .10, 15.4), (o + .10, 16.1), (o + .38, 16.3), (o + .38, 16.6), (o + .12, 16.7), (o + .20, 17.5), (o - .35, 17.5)], y0, y1, 'dressed', (.92, .91, .89), 99); return
    run(m, [(o, 15.18), (o + .05, 15.20), (o + .05, 15.46), (o + .03, 16.08), (o + .16, 16.14), (o + .30, 16.24), (o + .33, 16.44), (o + .24, 16.62), (o + .10, 16.66), (o + .08, 17.30), (o + .16, 17.36), (o + .16, 17.42), (o + .02, 17.50), (o - .4, 17.50)], y0, y1, 'dressed', WHITE, 1.4)
    rope(m, [(o + .14, y0, 15.30), (o + .14, y1, 15.30)], .19); rope(m, [(o + .16, y0, 17.40), (o + .16, y1, 17.40)], .06)
    for y in np.arange(y0 + .06, y1 - .13, .22): box(m, o + .02, o + .12, y, y + .13, 15.52, 16.02, 'dressed', .025, False)             # upright flutes
    for y in np.arange(y0 + .23, y1 - .21, .47): lathe_out(m, [(.20, 0), (.20, .12), (.15, .15), (.11, .04), (.075, .05), (.005, .16)], 10, c=(o + .29, y, 16.40))      # medallions
    scroll(m, y0, y1, 16.70, 17.30, o + .08)
def scroll(m, y0, y1, z0, z1, o, tint=WHITE, k=1.9, thick=.032):
    """Running foliage: a wave with a curl and leaves in every bend."""
    if FAR: return
    h = z1 - z0; n = max(1, round((y1 - y0) / (h * k))); w = (y1 - y0) / n; c = (z0 + z1) / 2; t = np.linspace(0, n * math.tau, n * 14 + 1)
    tube(m, [(o, y0 + w * a / math.tau, c + h * .34 * math.sin(a)) for a in t], thick * h / .6, 'dressed', 5, False, tint)
    for i in range(2 * n):
        s = 1 if i % 2 else -1; y = y0 + w * (i + .5) / 2 ; a = np.linspace(0, 4.6, 9); r = h * .30 * (1 - a / 6.5); tube(m, [(o, y + q * math.cos(b + 1.57 * s) , c - s * h * .02 + q * math.sin(b + 1.57 * s) * -s) for q, b in zip(r, a)], thick * .8 * h / .6, 'dressed', 5, True, tint)
        ball(m, (o, y, c + s * h * .02), (.03, h * .12, h * .12), 'dressed', 6, 4, tint); leaf(m, o - .03, y + w * .22, c + s * h * .12 - h * .15, 0, h * .8, 'dressed', tint)
def cresting(m, y0, y1, o=-.12, z0=CREST0, h=None, unit=.97):
    """Openwork cresting: little stone trees, arms joined to their neighbours in narrow arches, a big three-leaved flower on every trunk (photo 1542)."""
    h = h or CREST1 - z0; n = max(1, round((y1 - y0) / unit)); w = (y1 - y0) / n; t = .16
    if not FAR: box(m, o - t - .02, o + .03, y0, y1, z0, z0 + .10, 'dressed', .02)
    for i in range(n):
        c = y0 + w * (i + .5); Z = lambda a: z0 + h * a; g = Mesh()
        if FAR: slab(g, [(c - .30, z0), (c + .30, z0), (c + .13, Z(.30)), (c + .40, Z(.55)), (c + .13, Z(.66)), (c + .21, Z(.88)), (c, Z(1)), (c - .21, Z(.88)), (c - .13, Z(.66)), (c - .40, Z(.55)), (c - .13, Z(.30))], [], o - t, o, 'dressed'); m.join(g); continue
        X, k = lambda q: c + q / 225 * w, (h - .08) / 368; Q = lambda q: (X(q[0]), z0 + .08 + (436 - q[1]) * k)      # places read from the photo, 225 pixels a tree
        half = [(20, 436), (48, 436), (50, 420), (37, 393), (29, 374), (36, 360), (62, 364), (84, 346), (66, 336), (42, 343), (31, 324), (33, 298), (47, 277), (70, 259), (95, 250), (112.5, 239), (112.5, 214), (92, 220), (68, 217), (48, 204), (40, 184), (38, 170)]; slab(m, ccw([Q(q) for q in half] + [Q((-a, b)) for a, b in half[::-1]] + [Q((0, 392))]), [], o - t, o, 'dressed', back=False)
        for s in (-1, 1): tube(m, [(o - t * .45, *Q((s * a, b))) for a, b in ((112, 222), (108, 194), (90, 176), (68, 178), (56, 194), (72, 200))], [.06, .055, .06, .055, .05, .035], 'dressed', 6, True); ball(m, (o - t * .4, *Q((s * 34, 132))), (.105, 31 / 225 * w, 33 * k), 'dressed', 8, 5); ball(m, (o - t * .4 + .09, *Q((s * 36, 132))), (.035, .045, .05), 'dressed', 5, 3, (.7, .69, .67))
        ball(m, (o - t * .4, *Q((0, 108))), (.10, 20 / 225 * w, 42 * k), 'dressed', 7, 5); ball(m, (o - t * .4, *Q((0, 180))), (.12, 40 / 225 * w, 17 * k), 'dressed', 7, 4)
def knob_post(m, y, o=-.12):
    """Turned post with a ball between two buttresses."""
    lathe(m, [(.17, 0), (.17, .9), (.24, 1.0), (.17, 1.1), (.15, 1.75), (.22, 1.85), (.15, 1.95), (.13, 2.15), (.24, 2.35), (.24, 2.55), (.02, 2.75)] if not FAR else [(.18, 0), (.18, 2.2), (.24, 2.5), (.02, 2.75)], (o - .08, y, CREST0), 'dressed', L(10, 4))
def knot_shaft(m, y, z0, z1, r=.17, o=.10, tint=WHITE):
    """Tree-like shaft beside the great windows: lengths of rope and scales between rings, corbel below, bud on top."""
    if FAR: loft(m, o, y, [(.03, -.7), (r * 1.4, 0), (r, .1), (r, z1 - z0 - .4), (.02, z1 - z0)], z0, 4, .5, 'dressed', tint); return
    lathe(m, [(.02, -.85), (.10, -.72), (.17, -.55), (.16, -.42), (.27, -.22), (.27, -.05), (.20, 0)], (o, y, z0), 'dressed', 10, tint); [leaf(m, o + .10 * math.cos(a), y + .16 * math.sin(a), z0 - .60, a, .8, 'dressed', tint) for a in (-1.2, 0, 1.2)]
    n = round((z1 - z0) / 1.42); e = np.linspace(z0, z1 - .35, n + 1)
    for i, (a, b) in enumerate(zip(e, e[1:])):
        lathe(m, [(r, 0), (r * 1.45, .05), (r * 1.45, .13), (r, .18)], (o, y, a), 'dressed', 10, tint)
        if i % 3 == 0: rope(m, [(o, y, a + .1), (o, y, b + .05)], r * .92, 'dressed', tint, 5)
        elif i % 3 == 1: lathe(m, [(r * .8, 0), (r * .8, b - a)], (o, y, a), 'dressed', 10, tint); [leaf(m, o + r * .7 * math.cos(q + .5 * k), y + r * .7 * math.sin(q + .5 * k), a + .2 + .27 * k, q + .5 * k, .5, 'dressed', tint) for k in range(4) for q in (-.9, .2, 1.2)]
        else: rope(m, [(o, y, a + .1), (o, y, b + .05)], r * .85, 'dressed', tint, -7)
    lathe(m, [(r, 0), (r * 1.5, .06), (r * .8, .16), (r * 1.1, .30), (.01, .55)], (o, y, z1 - .35), 'dressed', 8, tint)
def great_window(m, c):
    """One of the two tall south windows; returns the hole in the wall."""
    w, z0, zs, za = 2.18, 1.20, 10.51, 11.60; tint = WHITE
    h = opening(m, c, w, z0, zs, za, [(0, 1.42), (-.25, 1.33), (-.25, .98), (-.33, .93), (-.37, .52), (-.52, .46), (-.60, .14), (-.72, 0)], 'dressed', 'glass', .55, tint, shade=[.8, .42, .7, .62, .9, .85, .9])
    if FAR: finial(m, .1, c, 13.0, 1.6); [knot_shaft(m, c + s * 2.85, .2, 14.7) for s in (-1, 1)]; return h
    line = lambda g, o: [(o, *q) for q in ogive(c, w, z0 + .1, zs, za, 14, g)]
    rope(m, line(1.36, .05), .085); sweep(m, [q[1:] for q in line(.96, 0)], [(-.04, -.36), (.05, -.36), (.05, .0), (-.04, .0)], 'dressed'); tube(m, line(.48, -.31), .055, 'dressed', 6); tube(m, line(.05, -.62), .04, 'dressed', 5)
    ribs(m, line(.72, -.27)); along(m, line(1.15, -.10), .44, lambda p, d, i: cup(m, p, d if d[2] >= 0 else -d, .42))      # wide band of crossing ribs, deep openwork outside it (597)
    __import__('carve').band(m, line(.31, -.50), .27, .5, WHITE, name='scroll', depth=.24); along(m, line(.31, -.47), .62, lambda p, d, i: tube(m, [p + np.array([.04 * e, d[2] * .13 * e, -d[1] * .13 * e]) for e in (-1, 1)], .022, 'dressed', 4))      # lace of the reveal, in panels
    for y in np.linspace(c - w / 2 + .06, c + w / 2 - .06, 11): e = min(1, abs(y - c) / (w / 2)); box(m, -.53, -.49, y - .022, y + .022, z0 - .16, zs + (za - zs) * math.sqrt(max(0, 1 - e * e)), 'iron')
    for z in np.arange(z0 + .12, za - .06, .235): e = w / 2 if z < zs else w / 2 * math.sqrt(max(0, 1 - ((z - zs) / (za - zs)) ** 2)); box(m, -.52, -.47, c - e, c + e, z - .022, z + .022, 'iron')
    run(m, [(-.05, .10), (.12, .16), (.16, .26), (.16, .36), (-.05, .46)], c - 2.55, c + 2.55, 'dressed')
    for a in (.58, 1.02, 1.36, math.pi - 1.36, math.pi - 1.02, math.pi - .58): curled(m, .06, c + 2.72 * math.cos(a), zs + 2.72 * math.sin(a) - .14, .27)
    lathe(m, [(.20, 0), (.11, .25), (.08, .6), (.08, 1.1), (.14, 1.16), (.14, 1.24), (.06, 1.3), (.05, 1.75), (.10, 1.85), (.02, 2.0)], (.08, c, 13.0), 'dressed', 10); curled(m, .10, c, 13.62, .50); curled(m, .16, c, 13.75, .26)
    for s in (-1, 1): knot_shaft(m, c + s * 2.85, .20, 14.75); lathe(m, [(.02, -.7), (.12, -.45), (.16, -.1), (.16, 0), (.08, .1), (.08, 9.6), (.13, 9.75), (.13, 9.85), (.02, 10.1)], (.06, c + s * 2.52, .30), 'dressed', 8)
    return h
def ribs(m, pts, half=.165, period=.98):
    """Four ribs side by side that run straight, then draw together and cross to the other side (photo 597)."""
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = round(s[-1] / period); u = np.concatenate([np.array((0, .30, .39, .46, .5, .54, .61, .70)) + i for i in range(n)] + [[n]]); t = u / n * s[-1]; q = np.stack([np.interp(t, s, p[:, i]) for i in range(3)], 1)
    d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; b = np.c_[0 * t, d[:, 2], -d[:, 1]]; x = np.clip((u % 1 - .30) / .40, 0, 1); k = np.where(np.floor(u).astype(int) % 2, -1, 1) * np.cos(np.pi * x) * (1 - .25 * np.sin(np.pi * x) ** 2); lift = np.sin(np.pi * x) ** 2
    for f in (-1, -.36, .36, 1): tube(m, q + b * (f * half * k)[:, None] + np.array([1., 0, 0]) * (lift * (.05 * np.sign(f) + .02))[:, None], .042 if abs(f) == 1 else .032, 'dressed', 4, True)
def cup(m, p, d, L_):
    """One flower cup of the openwork beside the great windows: two rolled petals, a bud, a cross leaf; dark holes between them (photo 597)."""
    b = np.array([0, d[2], -d[1]]); P = lambda a, y, o=0.: p + d * a * L_ + b * y * L_ + np.array([o * L_, 0, 0])
    for e in (-1, 1): tube(m, [P(-.40, .04 * e), P(-.22, .30 * e, .04), P(.04, .40 * e, .08), P(.22, .30 * e, .14), P(.16, .16 * e, .12)], [L_ * k for k in (.07, .085, .095, .085, .06)], 'dressed', 4, True)
    tube(m, [P(-.34, 0), P(-.05, 0, .12), P(.24, 0, .06)], [L_ * .05, L_ * .11, L_ * .04], 'dressed', 5, True); tube(m, [P(.42, -.42), P(.36, 0, .10), P(.42, .42)], [L_ * .05, L_ * .09, L_ * .05], 'dressed', 5, True)
def along(m, pts, step, fn):
    """Call fn(point, direction, number) every so many metres along a line of 3D points."""
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(1, round(s[-1] / step))
    for i in range(n): t = (i + .5) * s[-1] / n; k = min(np.searchsorted(s, t, 'right') - 1, len(p) - 2); d = (p[k + 1] - p[k]) / (s[k + 1] - s[k] + 1e-9); fn(p[k] + d * (t - s[k]), d, i)
def vine(m, p, d, i, k=.30, mat='dressed', tint=WHITE):
    """One curl of the deeply cut leaf bands."""
    s = 1 if i % 2 else -1; b = np.array([0, d[2], -d[1]]) * s; a = np.linspace(.2, 4.4, 6); r = k * .34 * (1 - a / 7)
    tube(m, [p + d * q * math.cos(t) + b * q * math.sin(t) for q, t in zip(r, a)], k * .085, mat, 4, True, tint); ball(m, p, (k * .15, k * .16, k * .16), mat, 5, 3, tint)
def strings(m, y0, y1, o=0., leaves=True, belt=True):
    """Bands running round the whole church: a string at 9.7 and the carved belt between 2.5 and 4.1 with leaves standing on it."""
    if not belt and not FAR: run(m, [(o, 2.52), (o + .10, 2.60), (o + .14, 2.74), (o + .02, 2.88), (o - .02, 2.88)], y0, y1, 'dressed'); rope(m, [(o + .12, y0, 2.76), (o + .12, y1, 2.76)], .085); crown(m, y0, y1, 2.88, 1.1, o + .02); return      # the tower's (photo 013)
    if FAR: run(m, [(o, 2.45), (o + .16, 2.6), (o + .06, 2.8), (o + .06, 3.9), (o + .16, 4.1), (o, 4.2)], y0, y1, 'dressed', (.86, .85, .82), 99); return
    run(m, [(o, 2.42), (o + .08, 2.46), (o + .17, 2.60), (o + .17, 2.68), (o + .04, 2.76), (o + .04, 3.82), (o + .15, 3.90), (o + .15, 3.98), (o + .02, 4.08), (o - .02, 4.08)], y0, y1, 'dressed'); rope(m, [(o + .13, y0, 4.0), (o + .13, y1, 4.0)], .075); knots(m, y0, y1, 2.82, 3.80, o + .04)
    if leaves: crown(m, y0, y1, 4.08, .80, o + .02)
def drops(m, y0, y1, z): FAR or [ball(m, (.09, y, z), (.05, .07, .07), 'dressed', 5, 3) for y in np.arange(y0 + .15, y1, .30)]
def knots(m, y0, y1, z0, z1, o, tint=WHITE):
    """Belt of interlaced loops with buds."""
    h = z1 - z0; n = max(1, round((y1 - y0) / (h * .62))); w = (y1 - y0) / n; c = (z0 + z1) / 2
    for i in range(n):
        y = y0 + w * (i + .5); a = np.linspace(-.4, math.pi + .4, 9); s = 1 if i % 2 else -1; tube(m, [(o + .01, y + w * .42 * math.cos(t), c + s * (h * .42 * math.sin(t) - h * .02)) for t in a], .045, 'dressed', 5, True, tint); tube(m, [(o + .02, y + w * .16 * math.cos(t), c + s * h * .12 + h * .16 * math.sin(t)) for t in np.linspace(0, 5.2, 8)], .032, 'dressed', 5, True, tint); leaf(m, o, y, c - h * .42 if s > 0 else c + h * .08, 0, h * .9, 'dressed', tint)
def crown(m, y0, y1, z, h, o, tint=WHITE):
    """Tall flowers joined by hanging bows, a crowned bud standing in every bow (photos 280, 1542)."""
    n = max(1, round((y1 - y0) / (h * 1.32))); w = (y1 - y0) / n; k = h / 1.05; T = lambda pts, r: tube(m, pts, r, 'dressed', 4, True, tint)
    for i in range(n):
        c = y0 + w * (i + .5); a = np.linspace(-1, 1, 7); T([(o + .05 * k, c + .47 * w * e, z + h * (.05 + .50 * abs(e) ** 2.2)) for e in a], [k * (.035 + .035 * (1 - abs(e))) for e in a])
        ball(m, (o + .05 * k, c, z + .42 * h), (.09 * k, .10 * k, .15 * k), 'dressed', 6, 4, tint); leaf(m, o + .02 * k, c, z + .52 * h, 0, .62 * k, 'dressed', tint); [T([(o + .04 * k, c + s * .05 * k, z + .14 * h), (o + .09 * k, c + s * .17 * k, z + .22 * h), (o + .10 * k, c + s * .25 * k, z + .34 * h), (o + .07 * k, c + s * .18 * k, z + .40 * h)], [.03 * k, .045 * k, .04 * k, .025 * k]) for s in (-1, 1)]
    for i in range(n + 1):
        c = min(max(y0 + w * i, y0 + .16 * k), y1 - .16 * k); loft(m, o, c, [(.05 * k, 0), (.08 * k, .30 * h), (.13 * k, .50 * h), (.07 * k, .60 * h), (.13 * k, .74 * h), (.10 * k, .84 * h), (.01, 1.0 * h)], z, 6, .5, 'dressed', tint)
        for s in (-1, 1): leaf(m, o + .03 * k, c + s * .10 * k, z + .44 * h, s * 1.1, .60 * k, 'dressed', tint); leaf(m, o + .04 * k, c + s * .04 * k, z + .60 * h, s * .7, .55 * k, 'dressed', tint)
def rosette(m, p, d, r, w, tint=WHITE):
    """Flower in a ring, lying on a splayed reveal of width w."""
    e = np.array([-.33, d[2] * w, -d[1] * w]); e /= np.linalg.norm(e); n = np.cross(d, e); n *= np.sign(n[0]) or 1; P = lambda a, q, h=.02: tuple(p + n * h + q * (d * math.cos(a) + e * math.sin(a)))
    tube(m, [P(a, r) for a in np.linspace(0, math.tau, 11)], .022, 'dressed', 5, False, tint); [tube(m, [P(a, r * .15, .05), P(a + .25, r * .5, .06), P(a, r * .85, .02)], [.012, .034, .012], 'dressed', 5, False, tint) for a in np.arange(5) * math.tau / 5]; ball(m, P(0, 0, .05), (.035, .035, .035), 'dressed', 5, 3, tint)
def crowned(m, w, z):
    """Two hanging bows between three flowers, over the tower's upper window; its shafts frame the lower one too (photo 013)."""
    if FAR: return
    for y, k in ((-w, 1.35), (0, 1.7), (w, 1.35)): finial(m, .10, y, z + (1.0 if y else .85), k)
    tube(m, [(.08, 0, z + .1), (.10, 0, z + .9)], .06, 'dressed', 8)
    for s in (-1, 1):
        lathe(m, [(.02, -.35), (.12, -.1), (.12, 0), (.065, .1), (.065, z + 2.95), (.13, z + 3.1), (.13, z + 3.25), (.07, z + 3.35), (.07, z + 3.5)], (.05, s * w, -2.4), 'dressed', 8); [curled(m, .06, s * w, q, .24) for q in (z - .9, z + .55)]
        a = np.linspace(0, math.pi, 11); bow = [(.08, s * w * (.5 + .5 * math.cos(t)), z + .95 * (.5 + .5 * math.cos(t)) ** 2.6 + .16 * (.5 - .5 * math.cos(t)) ** 8) for t in a]; tube(m, bow, .075, 'dressed', 8); tube(m, [(o + .05, y, q + .10) for o, y, q in bow], .03, 'dressed', 5); [curled(m, .06, y, q + .08, .19) for o, y, q in bow[2:-2:2]]
def plaque(m, p, d, lean, tint=WHITE, w=.40, h=.32):
    """Block of the reveal with four thick leaves and a bud, standing 20 cm out of a splay that leans by lean (photo 280)."""
    C = __import__('carve'); b = np.array([0, d[2], -d[1]]); x = np.array([1., 0, 0]); N = x * math.cos(lean) - b * math.sin(lean); B = x * math.sin(lean) + b * math.cos(lean); V = [p + d * h / 2 * i * k + B * w / 2 * j * k + N * o for o, k in ((-.03, 1), (.07, .94)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)] + [[4, 5, 6, 7]]; f = f if np.cross(V[1] - V[0], V[2] - V[1]) @ N > 0 else [q[::-1] for q in f]; m.add([tuple(q) for q in V], f, 'dressed', tint=[C.tone(.45, tint)] * 4 + [C.tone(.70, tint)] * 4)
    u = np.cross((0, 0, 1.), N); u /= np.linalg.norm(u); v = np.cross(N, u)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): e = d * i * h * .25 + B * j * w * .25; C.foil(m, p + e + N * .07, N, .115, math.atan2(e @ v, e @ u), tint, False, .85)
    ball(m, p + N * .12, (.05, .05, .05), 'dressed', 5, 3, tint)
def small_window(m, c, w, z0, zs, za, frame, top, tint=WHITE, leaded=True, inner=None):
    """Splayed two-storey windows of tower and west bay."""
    h = opening(m, c, w, z0, zs, za, L([(0, frame), (-.20, frame - .03), (-.20, frame - .22), (-.70, .10), (-.80, 0)], [(0, frame), (-.62, 0)]), 'dressed', 'leaded' if leaded else 'dressed', .12, tint, shade=[.7, .46, .66, .6])
    if inner: a = inner; [pane(m, round_arch(c, w * .86, z0 + .02, a - w * .43), [], L(-.77, -.60), 'glass')]; bars(m, c - w * .43, c + w * .43, z0, a, -.76, 7, np.arange(z0 + .2, a, .22), .012); FAR or (pane(m, ogive(c, w, z0 + .01, zs, za, 10), [], -.79, 'dressed', (.80, .77, .70)), sweep(m, round_arch(c, w * .86, z0 + .02, a - w * .43)[1:-1], [(-.02, -.80), (.10, -.80), (.08, -.70), (0, -.70)], 'dressed'), bars(m, c - w / 2, c + w / 2, a + .06, za - .06, -.77, 9, np.arange(a + .15, za, .19), .008))
    top and finial(m, .08, c, za + frame + .15, top)
    if FAR: return h
    jamb = lambda o, g: [(o, *q) for q in ogive(c, w, z0 + .1, zs, za, 10, g)]; C = __import__('carve'); lean = math.atan2(.50, frame - .32)
    tube(m, jamb(.04, frame + .03)[1:-1], .085, 'dressed', 8, tint=tint); tube(m, jamb(-.08, frame - .27), .075, 'dressed', 8, tint=tint); along(m, jamb(-.13, frame - .11), .29, lambda p, d, i: ball(m, p, np.array((.10, .10, .10)) * (.72 + .16 * (i * 7 % 5 % 3)), 'dressed', 6, 4, tint))      # two round mouldings, row of buds in the hollow between them (photo 280)
    along(m, jamb(-.45, (frame - .12) / 2 + .01), .60, lambda p, d, i: plaque(m, p, d, lean, tint, .40 - .03 * (i % 2), .36 - .05 * (i * 5 % 3)) if i % 3 != 1 else [C.foil(m, p + d * e * .15 + np.array([.05, 0, 0]), (math.cos(lean), *(-math.sin(lean) * np.array([d[2], -d[1]]))), .15, i * 1.3 + e, tint, e > 0, .8) for e in (-1, 1)])
    for s in (-1, 1): lathe(m, [(.02, -.4), (.10, -.15), (.13, 0), (.07, .1), (.07, zs - z0 + .1), (.12, zs - z0 + .25), (.12, zs - z0 + .35)], (.04, c + s * (w / 2 + frame + .06), z0 - .1), 'dressed', 8, tint)
    for a in np.linspace(.3, math.pi - .3, 6): r = w / 2 + frame + .10; curled(m, .05, c + r * math.cos(a), zs + (za - zs + frame + .02) * math.sin(a), .27, tint)
    run(m, [(0, z0 - .32), (.10, z0 - .26), (.14, z0 - .16), (0, z0 - .06)], c - w / 2 - frame - .1, c + w / 2 + frame + .1, 'dressed', tint); return h
def bars(m, y0, y1, z0, z1, o, n, rails, r):
    if FAR: return
    [box(m, o, o + 2 * r, y - r, y + r, z0, z1, 'iron') for y in np.linspace(y0, y1, n + 2)[1:-1]]; [box(m, o + r, o + 3 * r, y0, y1, z - r, z + r, 'iron') for z in rails]
def church_buttress(m, c, low=True):
    """Buttress of the nave wall with its two pinnacles; low: it stands on the ground (the two beside the portal start above the figures)."""
    S = lambda pts: [(o, y + c) for o, y in pts]
    if low:
        column(m, S(half_oct(2.45, 2.15, 0, .28)), G - L(.3, 0), G + .9, STONE); column(m, S(half_oct(2.25, 2.0, 0, .28)), G + .8, 9.0, STONE, top=FAR); bandround(m, c, 2.25, 2.0)
        for z in () if FAR else (-4.9, 6.2, 8.75): column(m, S(half_oct(2.33, 2.06, 0, .29)), z, z + .10, 'dressed', pts1=S(half_oct(2.52, 2.18, 0, .29))); column(m, S(half_oct(2.52, 2.18, 0, .29)), z + .10, z + .24, 'dressed', pts1=S(half_oct(2.27, 2.01, 0, .28)))
    if not low:                                                      # slimmer ones beside the portal, round shaft on top (photo 1542)
        column(m, S(square(1.38, .80, 0)), 5., 13.3, STONE, top=FAR); [box(m, -.05, .80 + a / 2, c - .69 - a / 2, c + .69 + a / 2, 13.2 + b, 13.2 + d, 'dressed', .02) for a, b, d in ((.14, 0, .12), (.22, .12, .26))]; column(m, S(square(1.34, .78, 0)), 13.4, 16.3, STONE, pts1=S(square(1.22, .70, 0))); column(m, S(square(1.22, .70, 0)), 16.25, 17.1, STONE, pts1=S(square(.8, .5, 0)), top=False)
        loft(m, .12, c, [(.46, 0), (.36, .5), (.35, 1.5), (.43, 1.55), (.43, 1.7), (.35, 1.75), (.33, 2.75), (.47, 2.95), (.47, 3.15), (.32, 3.3)] if not FAR else [(.42, 0), (.40, 2.5), (.54, 2.8), (.36, 3.1)], 16.6, L(14, 5), .5, 'dressed'); FAR and loft(m, .12, c, [(.30, 0), (.02, 2.4)], 19.65, 4, .5, 'dressed'); FAR or pinnacle(m, .12, c, 19.6, .26, 2.35, .35); gargoyle(m, .66, c, 16.55, .8); return
    column(m, S(half_oct(2.05, 1.75, 0, .36)), 9.0, 9.7, STONE, pts1=S(half_oct(1.75, 1.45, 0, .36)), top=FAR)
    loft(m, .62, c, [(.92, 0), (.92, .25), (.70, .4), (.70, 3.5), (.86, 3.65), (.86, 3.85), (.68, 4.0), (.62, 6.4), (.78, 6.55), (.78, 6.8), (.52, 7.0), (.46, 8.6), (.60, 8.75), (.60, 8.9), (.3, 9.1)], 9.6, 8, .5, STONE)
    loft(m, .45, c, [(.34, 0), (.03, 1.75)], 18.7, L(8, 4), .5, 'dressed')
    for s in (-1, 1): pinnacle(m, .55, c + s * .78, 9.4, .17, 1.5, 2.6); FAR or lathe(m, [(.02, -.3), (.15, 0), (.19, .15), (.12, .25)], (.55, c + s * .78, 9.4), 'dressed', 8)
    pinnacle(m, -.15, c, 17.5, .27, 2.0, 1.9); gargoyle(m, 1.0, c, 16.35, 1.1)
def bandround(m, c, w, o):
    """The belt follows the faces of the buttress, cut corners included (1542)."""
    q = half_oct(w, o, 0, .28)
    for (oa, ya), (ob, yb) in zip(q[1:], q[2:] + q[:1]): t = Mesh(); n = math.dist((oa, ya), (ob, yb)); strings(t, 0, n, 0, False); e = ((ob - oa) / n, (yb - ya) / n); t.v = [(oa + b * e[0] + .55 * a * e[1], c + ya + b * e[1] - .55 * a * e[0], z) for a, b, z in t.v]; m.join(t)
def nave(m):
    """South wall from the tower to the transept; y = u."""
    y0, y1 = 114.9, 154.0; holes = [great_window(m, WIN_L), great_window(m, WIN_R)]; c = 119.15
    holes.append(small_window(m, c, 1.7, 6.1, 10.66, 11.51, .62, 1.7)); holes.append(small_window(m, c, 1.7, -2.3, 2.25, 3.10, .62, 1.1, inner=1.0)); FAR or [tube(m, [(.05, c + s * 1.53, -2.3), (.05, c + s * 1.53, 10.6)], .055, 'dressed', 8) for s in (-1, 1)]
    gap = [(AX - 4.4, G - L(.3, 0)), (AX - 4.4, 3.2), (AX - 3.2, 4.9), (AX + 3.2, 4.9), (AX + 4.4, 3.2), (AX + 4.4, G - L(.3, 0))]                      # the portal brings its own wall
    up = round_arch(AX, 2.1 + 1.9, 6.2 if not FAR else 5.7, 8.85, L(9, 4)); holes.append(up); line = [(y0, G - L(.3, 0)), *gap, (y1, G - L(.3, 0)), (y1, 15.3), (y0, 15.3)]; slab(m, line, holes, -.85, 0, STONE, back=False)
    frieze(m, y0, y1)      # runs on behind the buttresses, or the roof shows beside them
    for a, b, k in ((y0, B1 - .5, None), (B1 + .5, B2 - .5, WIN_L - .2), (B2 + .5, AX - .95, None), (AX + .95, B3 - .5, None), (B3 + .5, y1 - .2, 150.0)):
        if k: cresting(m, a, k - .3); cresting(m, k + .3, b); knob_post(m, k)
        else: cresting(m, a, b)
    for a, b in ((y0, c - 1.65), (c + 1.65, B1 - 1.1), (B1 + 1.1, WIN_L - 3.05), (WIN_L + 3.05, AX - 5.9), (AX + 5.9, WIN_R - 3.05), (WIN_R + 3.05, y1)):
        if b - a <= .15: continue
        up = 1.15 * (b == AX - 5.9 or a == AX + 5.9)      # beside the portal the string runs higher and a row of leaves below it (photo 1542)
        strings(m, a, b); run(m, [(0, 9.55 + up), (.10, 9.62 + up), (.12, 9.74 + up), (0, 9.84 + up)], a, b, 'dressed', WHITE, 99); drops(m, a, b, 9.60 + up)
        if up: run(m, [(0, 7.62), (.10, 7.68), (.13, 7.80), (0, 7.90)], a, b, 'dressed', WHITE, 99); FAR or crown(m, a, b, 7.88, .85, .02)
    for s in (-1, 1):                                                  # what the outer figures of the portal's piers hang on (photo 597)
        u = AX + s * 6.0; column(m, [(-.1, u - .36), (-.1, u + .36), (.30, u + .36), (.30, u - .36)][::-1], G - L(.3, 0), 2.6, STONE, top=True)
        if not FAR: rope(m, [(.42, u, G), (.42, u, -1.75)], .11); lathe(m, [(.11, 0), (.22, .2), (.30, .36), (.30, .46)], (.42, u, -1.75), 'dressed', 8); [leaf(m, .30, u, z, 0, .9) for z in (-4.6, -3.2, 2.6)]
    church_buttress(m, B1); church_buttress(m, B2, False); church_buttress(m, B3, False)
    for y in (116.4, 121.6, 127.6, 132.6, 148.6, 152.6): gargoyle(m, .25, y, 16.45, .8)
def tower_face(m, blind=False):
    """One side of the tower's square foot, y from -5.45 to 5.45."""
    h = 5.45; holes = []
    if not blind:
        holes = [small_window(m, 0, 1.75, 6.0, 9.69, 10.565, .85, L(0, 1.75)), small_window(m, 0, 1.75, -2.3, 1.74, 2.615, .85, 1.1, leaded=False, inner=.9)]
        if not FAR: slab(m, round_arch(0, 1.75, 6.0, 9.69), [round_arch(q * .585, .53, 6.05, 8.94 + .22 * (q == 0), 5) for q in (-1, 0, 1)] + [ogive(q * .29, .46, 9.51, 9.71, 10.15, 4) for q in (-1, 1)] + [ogive(0, .26, 10.22, 10.27, 10.45, 3)], -.80, -.66, 'dressed', back=False); [lathe(m, [(.09, 0), (.09, .14), (.06, .24), (.05, 2.8), (.08, 2.92), (.08, 3.0), (.045, 3.1)], (-.66, q * .2925, 6.05), 'dressed', 8) for q in (-1, 1)]; crowned(m, 1.785, 11.35); FAR or [pane(m, circle(y, 14.3, .15, 14), [], .004, 'iron') for y in (-2.25, 2.35)]
    slab(m, rect(-h, h, G - L(.3, 0), 15.5), holes, -.9, 0, STONE, back=False)
    for a, b in ((-h, -1.8), (1.8, h)) if holes else ((-h, h),): strings(m, a, b, belt=False); run(m, [(0, 9.45), (.10, 9.52), (.13, 9.70), (0, 9.84)], a, b, 'dressed', WHITE, 99); drops(m, a, b, 9.52)
    run(m, [(0, 15.45), (.06, 15.5), (.22, 15.66), (.24, 15.86), (.10, 15.98), (.06, 16.80), (.20, 16.86), (.20, 17.0), (-.5, 17.0)] if not FAR else [(0, 15.45), (.2, 15.8), (.2, 17.0), (-.5, 17.0)], -h - .1, h + .1, 'dressed', L(WHITE, (.88, .87, .85)), 99)
    if FAR: return
    for y in np.arange(-h + .2, h, .34): ball(m, (.20, y, 15.76), (.09, .13, .12), 'dressed', 7, 4)
    n = 16; w = 2 * h / n
    for i in range(n): c = -h + w * (i + .5); [tube(m, [(.08, c + r * math.cos(t), 16.40 + r * math.sin(t)) for t in np.linspace(0, math.tau, 13)], .035, 'dressed', 5) for r in (.27, .13)]; [leaf(m, .05, c + s * .33, 16.1, 0, .9) for s in (.5,)]
    for s in (-1, 1):                                                 # square shafts at the corners, with a carved knot
        y = s * (h - .32); box(m, 0, .16, y - .20, y + .20, 2.9, 15.4, 'dressed', .04); [box(m, 0, .16 + a, y - .20 - a, y + .20 + a, z0, z1, 'dressed', .04) for a, z0, z1 in ((.12, 2.88, 3.25), (.06, 3.2, 3.55), (.05, 9.42, 9.86))]; box(m, 0, .28, y - .30, y + .30, 6.2, 6.5, 'dressed', .05); box(m, 0, .30, y - .32, y + .32, 13.1, 13.3, 'dressed', .05); [leaf(m, .12, y + q, 6.6, 0, 1.2) for q in (-.15, .15)]; lathe(m, [(.05, 0), (.17, .3), (.10, .7), (.14, .9), (.02, 1.5)], (.16, y, 6.5), 'dressed', 7)
def belfry(m):
    """Octagon with bells, cornice, dome, ball and cross; centre at 0, 0 in plan."""
    ap = 5.0; r = ap / math.cos(math.pi / 8); A = (np.arange(8) + .5) * math.pi / 4; q = r * 1.012
    for k in range(8):
        t = Mesh(); s = ap * math.tan(math.pi / 8); holes = []
        if k % 2 == 0:
            holes = [opening(t, 0, 1.45, 17.3, 20.7, 21.5, [(0, .42), (-.12, .36), (-.16, .16), (-.5, 0)], 'dressed', None if not FAR else 'glass', .1, shade=[1, .85, .9])]; hood(t, 0, 1.45, 20.7, 21.5, .55, .08, .16); finial(t, .10, 0, 22.2, 1.7)
            if not FAR: [leaf(t, .06, 1.35 * math.cos(a), 20.7 + 1.45 * math.sin(a), 0, .9) for a in np.linspace(.2, math.pi - .2, 6)]; along(t, [(-.10, *p) for p in ogive(0, 1.45, 17.4, 20.7, 21.5, 9, .26)], .26, lambda p, d, i: vine(t, p, d, i, .26)); bell(t, -1.0, 0, 20.7)
        else:
            g = _medal(); g.v = [(o, y * .82, z * .82) for o, y, z in g.v]; t.join(g, (0, 0, 22.4))
        slab(t, rect(-s, s, 16.9, 24.7), holes, -.6, 0, STONE, back=False); t.v = [(o + ap, y, z) for o, y, z in t.v]; out(m, t, (0, 0), 45 * k)
    for a in A: x, y = math.cos(a), math.sin(a); box_at(m, x * (r - .22), y * (r - .22), a, .62, .72, 16.9, 24.7); box_at(m, x * (r - .1), y * (r - .1), a, .8, .85, 18.9, 19.15, 'dressed'); FAR or [box_at(m, x * (r - .1), y * (r - .1), a, .80 + e, .85 + e, z0, z1, 'dressed') for z0, z1, e in ((24.6, 24.78, .08), (24.78, 25.62, 0), (25.62, 25.8, .10), (25.8, 26.2, .16), (26.2, 26.42, .40), (26.42, 26.86, .62))]
    c = [(r, 0), (r * 1.01, .1), (r * 1.03, .25), (r * 1.01, .4), (r * 1.01, .95), (r * 1.04, 1.05), (r * 1.06, 1.35), (r * 1.06, 1.55), (r * 1.10, 1.85), (r * 1.12, 2.05), (r * 1.12, 2.2), (r * .9, 2.35)]; loft(m, 0, 0, c if not FAR else [(r, 0), (r * 1.02, .9), (r * 1.17, 2.0), (r * 1.17, 2.2), (r * .9, 2.35)], 24.65, 8, .5, 'dressed')
    if not FAR:
        for k in range(8):
            t = Mesh(); s = ap * math.tan(math.pi / 8) * 1.02
            for y in np.arange(-s, s, .16): box(t, ap * 1.01, ap * 1.03 + .05, y, y + .08, 24.82, 24.98, 'dressed')
            for y in np.arange(-s + .1, s, .27): ball(t, (ap * 1.075, y, 25.85), (.08, .10, .13), 'dressed', 6, 4)
            out(m, t, (0, 0), 45 * k)
    D = [(4.42 * (1 - t ** 3.7) ** .53, 9.95 * t) for t in np.sin(np.linspace(0, 1.42, L(16, 8)))] + [(.55, 9.95), (.55, 10.1)]; loft(m, 0, 0, [(rr / math.cos(math.pi / 8) * .985, z) for rr, z in D], 26.95, 8, .5, 'dressed')
    for a in A:                                                       # ribs with buds, shafts with leafy points, the little arcade
        x, y = math.cos(a), math.sin(a); R = [(rr / math.cos(math.pi / 8) * .985 + .02, z + 26.95) for rr, z in D[:-1]]
        if not FAR: roll(m, [(p * x, p * y, z) for p, z in R], .09, mat='dressed'); along(m, [(p * x, p * y, z) for p, z in R[3:]], .62, lambda p, d, i: (leaf(m, p[0], p[1], p[2], a, 1.0), ball(m, (p[0] + .08 * x, p[1] + .08 * y, p[2] + .14), .09, 'dressed', 6, 4)))
        x *= r * 1.03; y *= r * 1.03; loft(m, x, y, [(.52, 0), (.52, .5), (.42, .55)], 26.9, 4, a / (math.pi / 2), 'dressed')
        lathe(m, [(.30, 0), (.30, 1.75), (.44, 1.9), (.44, 2.05), (.32, 2.2), (.30, 3.3), (.46, 3.55), (.46, 3.7), (.2, 3.8)] if not FAR else [(.3, 0), (.3, 3.4), (.44, 3.6), (.2, 3.8)], (x, y, 27.4), 'dressed', L(12, 5)); finial(m, x, y, 31.15, 2.0); not FAR and finial(m, x, y, 31.15, 1.3); FAR or [tube(m, [(x + .30 * math.cos(w), y + .30 * math.sin(w), 29.62), (x + .30 * math.cos(w), y + .30 * math.sin(w), 30.70)], .045, 'dressed', 4, False) for w in np.arange(10) * math.tau / 10]
    for k in range(8):
        t = Mesh(); s = ap * math.tan(math.pi / 8) * .98
        if FAR: slab(t, rect(-s, s, 26.9, 28.35), [], ap * 1.0 - .2, ap * 1.0, 'dressed', (.88, .87, .85))
        else:
            n = 7; w = (2 * s - .5) / n; C_ = [(i - (n - 1) / 2) * w for i in range(n)]; top = [(c + w * .46 * math.cos(a), 28.42 + w * .50 * math.sin(a)) for c in C_[::-1] for a in np.linspace(.35, math.pi - .35, 6)]
            slab(t, [(-s + .2, 27.4), (s - .2, 27.4), *top], [round_arch(c, w * .60, 27.55, 28.36, 6) for c in C_], ap - .20, ap - .02, 'dressed'); [sweep(t, round_arch(c, w * .60, 27.55, 28.36, 6), [(0, ap - .03), (.07, ap - .03), (.05, ap + .04), (.01, ap + .04)], 'dressed') for c in C_]
            box(t, ap - .22, ap + .05, -s, s, 26.9, 27.45, 'dressed', .03)
        out(m, t, (0, 0), 45 * k)
    lathe(m, [(.55, 0), (.40, .15), (.35, .4), (.45, .5), (.35, .55)], (0, 0, 37.0), 'dressed', L(12, 6)); B = [(.22, 0), (.55, .15), (.80, .55), (.84, .85), (.74, 1.2), (.45, 1.5), (.12, 1.62)]; lathe(m, B if not FAR else B[::2], (0, 0, 37.5), 'dressed', L(16, 6)); cross_top(m, 0, 0, 39.05, 1.6, turn=True); tube(m, [(0, 0, 39.8), (0, 0, 43.2)], .015, 'iron', 4)
def box_at(m, x, y, a, w, d, z0, z1, mat=STONE):
    """Upright block turned towards the angle a."""
    c, s = math.cos(a), math.sin(a); q_ = [(x + p * c - q * s, y + p * s + q * c) for p, q in ((-d / 2, -w / 2), (d / 2, -w / 2), (d / 2, w / 2), (-d / 2, w / 2))]; column(m, q_, z0, z1, mat, top=mat != STONE); FAR or mat == STONE or m.add([(*p, z0) for p in q_], [[3, 2, 1, 0]], mat)
def _medal():
    t = Mesh()
    if FAR: slab(t, circle(0, 0, .95, 8), [], 0, .10, 'dressed', (.85, .84, .82), back=False); return t
    lathe_out(t, [(1.0, 0), (1.0, .10), (.92, .18), (.80, .18), (.74, .10), (.74, .03), (.02, .03)]); shield(t, .04, 0, 0, .95); return t
def lathe_out(m, prof, n=22, mat='dressed', tint=WHITE, c=(0, 0, 0)):
    """Turned shape whose axis looks out of the wall: [(radius, o)...]."""
    k = len(prof); m.add([(c[0] + o, c[1] + r * math.cos(w), c[2] + r * math.sin(w)) for r, o in prof for w in np.arange(n) * math.tau / n], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)], mat, True, tint)
from wing import shield
def bell(m, o, y, z): lathe(m, [(.62, -1.75), (.58, -1.65), (.46, -1.2), (.38, -.7), (.34, -.45), (.20, -.30), (.02, -.28)], (o, y, z), 'bronze', 16); box(m, o - .1, o + .1, y - .75, y + .75, z - .30, z - .05, 'iron'); m.add([(o - .9, y - 1.2, 17), (o - .9, y + 1.2, 17), (o - .9, y + 1.2, 22), (o - .9, y - 1.2, 22)], [[0, 1, 2, 3]], 'glass')
def flying(m):
    """Cusped arch along the terrace edge from the corner pinnacle (o = 0) to the buttress of the octagon (o = -2.85), a rib with leaf balls climbing over it (photos 013, 280)."""
    lo = [(-.35, 17.75), (-.42, 18.35), (-.68, 18.95), (-1.1, 19.36), (-1.6, 19.55), (-2.1, 19.50), (-2.55, 19.28), (-2.9, 18.98)]; up = [(-.3, 18.98), (-.8, 19.30), (-1.3, 19.62), (-1.8, 19.95), (-2.35, 20.38), (-2.9, 20.95)]
    if FAR: tube(m, [(a, 0, z) for a, z in lo[::3] + lo[-1:]], .13, 'dressed', 4, False); tube(m, [(up[0][0], 0, up[0][1]), (up[-1][0], 0, up[-1][1])], .12, 'dressed', 4, False); return
    for pts, r in ((lo, .115), (up, .105)): [tube(m, [(a, y, z + h) for a, z in pts], q, 'dressed', n) for y, h, q, n in ((0, 0, r, 6), (-.10, .02, .045, 4), (.10, .02, .045, 4))]
    C_ = [(-.50, 18.35), (-.95, 19.06), (-1.55, 19.34), (-2.15, 19.28), (-2.7, 19.0)]
    for (a, z), (b, w) in zip(C_, C_[1:]): n = np.array([w - z, a - b]) / math.dist((a, z), (b, w)) * .10; tube(m, [(a, 0, z - .12), (a * .75 + b * .25 - n[0], 0, z * .75 + w * .25 + n[1] - .04), (a * .25 + b * .75 - n[0], 0, z * .25 + w * .75 + n[1] - .04), (b, 0, w - .12)], .05, 'dressed', 5, True)
    for a, z in C_[1:-1]: ball(m, (a, 0, z - .16), (.075, .075, .085), 'dressed', 6, 4)
    for a, z in up[1:5]: ball(m, (a, 0, z + .18), (.13, .12, .12), 'dressed', 7, 5); [ball(m, (a + d, s * .07, z + .12), (.08, .07, .08), 'dressed', 5, 4) for d, s in ((.11, 1), (-.11, -1))]
def tower(m):
    """Bell tower in place."""
    t = Mesh(); tower_face(t); C = (109.65, -3.45); H = 5.45
    for a, b in (((C[0] - H, C[1] - H), (C[0] + H, C[1] - H)), ((C[0] - H, C[1] + H), (C[0] - H, C[1] - H))): k = Mesh(); k.join(t, (0, H, 0)); stand(m, k, a, b)
    t = Mesh(); H2 = Mesh(); slab(t, rect(-H, H, 14, 15.5), [], -.6, 0, STONE, back=False); run(t, [(0, 15.45), (.2, 15.8), (.2, 17.0), (-.5, 17.0)], -H - .1, H + .1, 'dressed', WHITE, 99)
    for a, b in (((C[0] + H, C[1] - H), (C[0] + H, C[1] + H)), ((C[0] + H, C[1] + H), (C[0] - H, C[1] + H))): k = Mesh(); k.join(t, (0, H, 0)); stand(m, k, a, b)
    plate(m, [(C[0] - H, C[1] - H), (C[0] + H, C[1] - H), (C[0] + H, C[1] + H), (C[0] - H, C[1] + H)], 16.6, 'dressed', GREY); t = Mesh(); belfry(t); m.join(t, (*C, 0))
    t = Mesh(); slab(t, rect(0, 1.3, G - L(.3, 0), 15.5), [], -.5, 0, STONE, back=False); run(t, [(0, 15.45), (.2, 15.8), (.2, 17.0), (-.5, 17.0)], -.1, 1.3, 'dressed', WHITE, 99); strings(t, 0, 1.3); stand(m, t, (C[0] + H, C[1] - H), (C[0] + H, C[1] + H))
    f, k = Mesh(), Mesh(); flying(f); column(k, square(.8, .4, -.4), 16.9, 18.6, 'dressed'); pinnacle(k, 0, 0, 18.5, .30, 2.1, .3); [(out(m, k, (C[0] + s * (H - .25), C[1] + q * (H - .25)), 0), out(m, f, (C[0] + s * (H - .25), C[1] + q * (H - .45)), 90 - 90 * s), out(m, f, (C[0] + s * (H - .45), C[1] + q * (H - .25)), 90 * q)) for s in (-1, 1) for q in (-1, 1)]
def west_front(m):
    import portal_west as PW
    """Nave end with the rose window, and the gate lobby between church and turret."""
    t = Mesh(); Y = lambda v: 2.0 + 16.2 - v; c = Y(5.9); zc = 12.9; R = 2.55; hole = circle(c, zc, R, L(40, 12))
    slab(t, rect(0, 16.2, G, 15.3), [hole] if FAR else [hole, *[[(q + c, z) for q, z in h] for h in (PW.hole(), *PW.niches())]], -.9, 0, STONE, back=False); frieze(t, 0, 16.2); cresting(t, .4, 7.6); cresting(t, 8.4, 16.0); pinnacle(t, -.15, .2, 17.5, .27, 2.0, 1.9); knob_post(t, 8.0)
    prof = [(R, 0), (R - .22, -.16), (R - .30, -.30), (R - .85, -.62)] if not FAR else [(R, 0), (R - .85, -.62)]; n = L(40, 12); m_ = [(o, c + r * math.cos(a), zc + r * math.sin(a)) for r, o in prof for a in np.arange(n) * math.tau / n]
    t.add(m_, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)], 'dressed', tint=(.94, .92, .88)); pane(t, circle(c, zc, R - .82, n), [], -.62, 'leaded')
    if not FAR:
        rope(t, [(.08, c + (R + .08) * math.cos(a), zc + (R + .08) * math.sin(a)) for a in np.linspace(0, math.tau, 61)], .10); rim = R - .86
        for k in range(12): a = k * math.tau / 12; p = [(-.52, c + rim * math.cos(a + s * .26) * (1 - .30 * math.cos(s * 1.45) * 0 - .26 * (abs(s) < .01)), zc + rim * math.sin(a + s * .26) * (1 - .26 * (abs(s) < .01))) for s in (-1, 1)]; q = [(-.52, c + (rim - .42 + .34 * math.cos(w)) * math.cos(a) - .40 * math.sin(w) * math.sin(a), zc + (rim - .42 + .34 * math.cos(w)) * math.sin(a) + .40 * math.sin(w) * math.cos(a)) for w in np.linspace(-2.35, 2.35, 11)]; tube(t, q, .075, 'dressed', 6); ball(t, q[0], .13, 'dressed', 7, 5)
        for k in range(12): a = (k + .5) * math.tau / 12; ball(t, (-.42, c + (R - .55) * math.cos(a), zc + (R - .55) * math.sin(a)), (.10, .22, .22), 'dressed', 8, 5); [leaf(t, -.44, c + (R - .55) * math.cos(a) + .1 * e, zc + (R - .55) * math.sin(a) - .1, 0, .8) for e in (-1, 1)]
    run(t, [(0, 9.45), (.10, 9.52), (.13, 9.70), (0, 9.84)], 0, 16.2, 'dressed', WHITE, 99); west(m, t, 104.2, 18.2)
    # gate lobby: arch to the south, terrace on top
    g = Mesh(); a = round_arch(100.45, 5.75, G, -1.95, L(16, 6)); y0, y1 = 93.4, 104.3; slab(g, rect(y0, y1, G - L(.3, 0), 2.5), [a], -.9, 0, STONE, back=True); sweep(g, a, [(0, -.02), (.18, -.02), (.14, .12), (.02, .12)], 'dressed') if not FAR else None
    for s in (-1, 1): box(g, -.9, .14, 100.45 + s * 3.0 - .32, 100.45 + s * 3.0 + .32, -2.15, -1.92, 'dressed', .03)
    run(g, L([(0, 1.86), (.07, 1.90), (.09, 1.98), (0, 2.06)], [(0, 2.40), (.16, 2.58), (.06, 2.68), (.06, 3.7), (.18, 3.8), (.18, 3.95), (-.3, 3.95)]), y0, y1, 'dressed', L(WHITE, (.9, .89, .87)), 99)
    if not FAR: rope(g, [(.07, y0, 2.61), (.07, y1, 2.61)], .12); box(g, -.26, .03, y0, y1, 2.48, 3.74, 'dressed', .01); crown(g, y0, y1, 2.72, .98, .04); run(g, [(.02, 3.70), (.09, 3.74), (.09, 3.80), (.14, 3.84), (.14, 3.95), (-.28, 3.95)], y0, y1, 'dressed', WHITE, 99)      # solid parapet: flowers and bows standing on a thick rope, thin rail (photos 280, 013: rope 2.50, rail 3.93)
    south(m, g, -.5); plate(m, [(93.4, -.6), (104.3, -.6), (104.3, 14), (93.4, 14)], 2.6, 'dressed', GREY)
    k = Mesh(); c = 98.6                                              # end of the lobby: the way into the monastery, a tall panelled door
    if FAR: pane(k, rect(93.4, 104.3, G, 2.5), [], 0, 'plaster', (.40, .36, .30))
    else:
        import portal_near as PN; h = opening(k, c, 2.7, G + .04, -2.3, -.95, [(0, .55), (-.10, .48), (-.14, .30), (-.34, .22), (-.38, 0)], 'dressed', None, .1, (.97, .92, .82)); slab(k, rect(93.4, 104.3, G - .1, 2.65), [h], -.6, 0, STONE, (.66, .62, .55), back=False); pane(k, round_arch(c, 3.1, G, -2.3), [], -.50, 'door')
        for s in (-1, 1): PN.leafdoor(k, -.46, c + s * .68, .65, G + .06, -2.25, .1)
        pane(k, ccw([(c + 1.3 * math.cos(a), -2.2 + 1.2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]), [], -.44, 'glass'); hood(k, c, 2.7, -2.3, -.95, .55, .08, .12)
    south(m, k, 13.6); block(m, 93.35, 93.45, -.6, 14, G, 2.5, *L(('ashlar', (.68, .66, .61)), ('plaster', (.5, .46, .4))))
def leaf_belt(m, y0, y1, o=0.): strings(m, y0, y1, o)
def transept(m):
    """Stepped mass of the transept, its south arm with the round window, the choir with balustrade and two domed turrets."""
    def ring_(pts, z0, z1, tint=WHITE, closed=False):
        for a, b in zip(pts, pts[1:]): t = Mesh(); n = math.dist(a, b); slab(t, rect(0, n, z0, z1), [], -.5, 0, STONE, tint, back=False); stand(m, t, a, b)
    def belts(pts, top=None, low=True, roll_=None):
        for a, b in zip(pts, pts[1:]):
            t = Mesh(); n = math.dist(a, b)
            if low: strings(t, 0, n)
            if roll_: tube(t, [(.05, -.1, roll_), (.05, n + .1, roll_)], .17, 'dressed', L(8, 4))
            if top: run(t, [(0, top - .5), (.12, top - .36), (.12, top - .25), (.32, top - .06), (.32, top), (0, top)] if not FAR else [(0, top - .4), (.32, top), (0, top)], -.1, n + .1, 'dressed', (.80, .78, .76), 99); not FAR and [box(t, 0, .22, y, y + .16, top - .52, top - .34, 'dressed', .02) for y in np.arange(.1, n - .1, .34)]
            stand(m, t, a, b)
    A = [(153.9, -7.7), (153.9, -11.5), (157.9, -11.5), (157.9, -10.3), (173.2, -10.3), (173.2, -11.5), (179.2, -11.5), (179.2, -5.9), (178.9, -5.9)]; ring_(A, G - L(.3, 0), 17.9); belts(A, 17.95, True, 10.9)
    t = Mesh(); c = 2.95; h = opening(t, c, 2.4, 4.6, 12.9, 14.1, [(0, .95), (-.12, .78), (-.35, .6), (-.75, 0)], 'dressed', 'glass', .4, shade=[1, .85, .92]); slab(t, rect(0, 29.9, G - L(.3, 0), 17.9), [h], -.8, 0, STONE, back=False); not FAR and (along(t, [(-.28, *q) for q in ogive(c, 2.4, 4.7, 12.9, 14.1, 10, .5)], .28, lambda p, d, i: vine(t, p, d, i, .3)), hood(t, c, 2.4, 12.9, 14.1, .95, .07, .12), strings(t, 0, 4.9)); stand(m, t, (178.9, -5.9), (178.9, 24))
    ring_([(178.9, 24), (155.0, 24), (155.0, 18)], G, 17.9, GREY)
    T = L((.41, .70, .40), (.19, .10, .035)); O = [(153.6, -11.8), (179.5, -11.8), (179.5, 24.3), (153.6, 24.3)]; P = [(166, 0, 22.8), (166, 14, 22.8)]; m.add([(*q, 17.95) for q in O] + P, [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5]], 'tile', tint=T)
    # south arm
    x0, x1, v0 = 158.85, 173.25, -20.85; t = Mesh(); w = x1 - x0; c = 166.0 - x0; oc = circle(c, 7.35, 2.0, L(36, 10)); slab(t, rect(0, w, G - L(.3, 0), 11.6), [oc], -.6, 0, STONE, back=False); n = len(oc)
    q = circle(c, 7.35, 1.22, n); t.add([(0, *p) for p in oc] + [(-1.05, *p) for p in q], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'dressed', tint=(.96, .94, .90)); pane(t, q, [], -1.05, 'glass'); not FAR and sweep(t, oc, [(-.02, -.02), (.10, -.02), (.08, .06), (0, .06)], 'dressed', closed=True); stand(m, t, (x0, v0), (x1, v0))
    ring_([(x0, -10.3), (x0, v0)], G - L(.3, 0), 11.6); t = Mesh(); c = 6.23; h = opening(t, c, 2.0, .4, 7.8, 8.8, [(0, .80), (-.12, .66), (-.3, .5), (-.7, 0)], 'dressed', 'glass', .4, shade=[1, .85, .92]); slab(t, rect(0, 10.55, G - L(.3, 0), 11.6), [h], -.7, 0, STONE, back=False); not FAR and along(t, [(-.26, *q) for q in ogive(c, 2.0, .5, 7.8, 8.8, 10, .42)], .28, lambda p, d, i: vine(t, p, d, i, .3)); FAR or hood(t, c, 2.0, 7.8, 8.8, .80, .07, .12); stand(m, t, (x1, v0), (x1, -10.3))
    belts([(x0, -10.3), (x0, v0), (x1, v0), (x1, v0 + 4.4)], 11.65); belts([(x1, v0 + 4.4), (x1, v0 + 8.06)], 11.65, False); belts([(x1, v0 + 8.06), (x1, -10.3)], 11.65)
    if not FAR: ring_([(x0 - .07, -10.3), (x0 - .07, v0 - .07), (x1 + .07, v0 - .07), (x1 + .07, -10.3)], G - .3, -5.05)
    a = [(x0 - .35, -10.3, 11.65), (x0 - .35, v0 - .35, 11.65), (x1 + .35, v0 - .35, 11.65), (x1 + .35, -10.3, 11.65), (166, -15.5, 13.8), (166, -10.3, 13.8)]; m.add(a, [[1, 2, 4], [0, 1, 4, 5], [2, 3, 5, 4]], 'tile', tint=T)
    r = np.random.default_rng(12)
    for k, (z0_, h_) in enumerate(((G - .1, .48), (G + .39, .34))) if not FAR else ():
        u = x0 + .1 + .2 * k
        while u < x1 - .5: w_ = r.uniform(.35, .75); d_ = .32 - .13 * k + r.uniform(-.04, .05); block(m, u, min(u + w_ - .035, x1), v0 - d_, v0, z0_, z0_ + h_ - .035 + r.uniform(-.04, .02), 'dressed', (1, .99, .96), True); u += w_
    # choir
    x0, x1, v0, v1 = 178.9, 198.5, -1.0, 15.6; t = Mesh(); z = G + .6; sq = [rect(181.4 - x0, 183.1 - x0, 3.3, 6.4), rect(186.1 - x0, 188 - x0, 3.3, 6.6), rect(190.6 - x0, 193 - x0, 3.3, 6.8), rect(190.6 - x0, 193 - x0, -1.5, 1.9)]
    for q in sq:
        (ya, za), (yb, zb) = q[0], q[2]; i = rect(ya + .16, yb - .16, za + .14, zb - .14); t.add([(0, *p) for p in q] + [(-.75, *p) for p in i], [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)], 'dressed', tint=(.95, .93, .90)); pane(t, i, [], -.75, 'glass')
        if not FAR: sweep(t, q, [(0, -.02), (.18, -.02), (.18, .05), (0, .05)], 'dressed', closed=True); bars(t, ya + .16, yb - .16, za + .14, zb - .14, -.70, 7, np.arange(za + .4, zb - .2, .3), .015)
    slab(t, rect(0, x1 - x0, G - .3, 12.9), sq, -.7, 0, STONE, back=False); stand(m, t, (x0, v0), (x1, v0)); t = Mesh(); s = [rect(y - .16, y + .16, zz, zz + .9) for y, zz in ((3.4, 9), (3.6, 5), (13.6, 9.2), (13.8, 4.2), (8.6, 4.6), (8.6, -.6), (14, -.4))]; slab(t, rect(0, v1 - v0, G - .3, 12.9), s, -.6, 0, STONE, back=False); [pane(t, q, [], -.4, 'glass') for q in s]; stand(m, t, (x1, v0), (x1, v1)); ring_([(x1, v1), (x0, v1)], G, 12.9, GREY)
    for a, b in (((x0, v0), (x1, v0)), ((x1, v0), (x1, v1)), ((x1, v1), (x0, v1))):
        t = Mesh(); n = math.dist(a, b); run(t, [(0, 12.2), (.12, 12.4), (.12, 12.8), (.75, 13.45), (.75, 13.75), (0, 13.8)], -.6, n + .6, 'dressed', (.93, .92, .90), 99)
        if not FAR: [box(t, 0, .62, y, y + .32, 12.75, 13.35, 'dressed', .06) for y in np.arange(.1, n, .95)]
        if FAR: slab(t, rect(-.5, n + .5, 13.8, 15.35), [], .25, .5, 'dressed', (.88, .87, .85))
        else:
            box(t, .22, .60, -.6, n + .6, 13.8, 14.02, 'dressed', .02, True); box(t, .20, .62, -.6, n + .6, 15.1, 15.35, 'dressed', .03, True)
            for k in range(round(n / 1.7) + 1): y = k * (n / round(n / 1.7)); box(t, .24, .58, y - .22, y + .22, 14.0, 15.1, 'dressed', .02, True); [lathe(t, [(.07, 0), (.07, .1), (.11, .3), (.06, .62), (.10, .95), (.10, 1.1)], (.41, y + q, 14.0), 'dressed', 6) for q in (.45, .75, 1.05, 1.35) if y + q < n]
        stand(m, t, a, b)
    hip(m, x0, x1, v0, v1, 13.8, 14.9, 'u', 0, 2, 'tile', T)
    for v in (v0 + 1.9, v1 - 1.9):
        c = (x1 - 1.9, v); lathe(m, [(1.75, 13.8), (1.75, 18.2), (1.95, 18.35), (1.95, 18.5), (1.6, 18.6), (1.5, 19.1), (1.1, 19.7), (.5, 20.05), (.22, 20.2), (.22, 20.5), (.32, 20.55), (.32, 20.8), (.1, 21.0), (.16, 21.2), (.02, 21.6)] if not FAR else [(1.75, 13.8), (1.75, 18.2), (1.95, 18.5), (1.5, 19.1), (.4, 20.1), (.25, 20.8), (.02, 21.5)], (*c, 0), 'dressed', L(28, 8))
def roofs(m):
    T = L((.45, .74, .42), (.21, .112, .04)); m.add([(104.6, -7.2, 17.35), (156, -7.2, 17.35), (156, 18.4, 17.0), (104.6, 18.4, 17.0), (112, 6, 20.3), (162, 6, 20.3)], [[0, 1, 5, 4], [2, 3, 4, 5], [3, 0, 4]], 'tile', tint=T)
    t = Mesh(); slab(t, rect(0, 51, G, 17.2), [], -.5, 0, STONE, GREY, back=False); stand(m, t, (155, 18.4), (104, 18.4))
    if not FAR: return
    def back(u0, u1, v0, v1, z0, z1, along, g0=None, g1=None): block(m, u0, u1, v0, v1, G, z0, STONE, (.86, .85, .83)); z1 > z0 and hip(m, u0 - .3, u1 + .3, v0 - .3, v1 + .3, z0, z1, along, g0, g1, 'tile', T)
    back(91.5, 104, 16, 108, 9.8, 12.8, 'v'); back(159.5, 177, 24, 80, 9.6, 13.8, 'v'); back(155, 177, 80, 138, 6, 9.5, 'v'); back(100, 112.5, 86, 137, 11.5, 15, 'v'); back(124, 155, 130, 138, 8, 11.5, 'u')
    for u0, u1, v0, v1 in ((104, 112, 19, 81), (151, 160, 19, 81), (112, 151, 19, 31), (112, 151, 69, 81)): block(m, u0, u1, v0, v1, G, 9.8, 'dressed', (.9, .89, .86), True)
def church(piece):
    piece('nave', lambda m: _on(m, nave, WALL)); piece('tower', tower); piece('west', west_front); piece('transept', transept); piece('church_roofs', roofs, cell=1.7)
    if not FAR: import portal_west; piece('lobby', portal_west.near, file='portal')
def _on(m, fn, v): t = Mesh(); fn(t); south(m, t, v)
