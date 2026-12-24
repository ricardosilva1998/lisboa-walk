# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ornament on the two dark fields above and below the world map, drawn after the straightened photo 131 (1 px = 1 cm, middle at 820, 820): oak fronds, laurel, half-shaded leaves, ribbons, stars. Left halves, mirrored.
layers() -> [('leaf' | 'shade', [polygons in the frame of the map, metres])] from below. leaf = pale marble, shade = its grey half."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import numpy as np
def curve(p, n=60):
    """Smooth line through points (Catmull-Rom), evenly spaced; answers points and tangents."""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, 24, endpoint=False)[:, None]; o = np.vstack([.5 * (2 * q[i + 1] + (q[i + 2] - q[i]) * t + (2 * q[i] - 5 * q[i + 1] + 4 * q[i + 2] - q[i + 3]) * t ** 2 + (3 * q[i + 1] - q[i] - 3 * q[i + 2] + q[i + 3]) * t ** 3) for i in range(len(p) - 1)] + [p[-1:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; k = np.linspace(0, s[-1], n); o = np.column_stack([np.interp(k, s, o[:, i]) for i in (0, 1)]); d = np.gradient(o, axis=0); return o, d / np.linalg.norm(d, axis=1, keepdims=True), s[-1]
def ribbon(p, w0, w1=None, n=50):
    """Line that swells from w0 to w1 in the middle and back."""
    o, d, _ = curve(p, n); m = np.column_stack([-d[:, 1], d[:, 0]]); w = w0 + ((w1 or w0) - w0) * np.sin(np.linspace(0, np.pi, n)) ** 2; return [np.vstack([(o + m * w[:, None] / 2)[i:i + 2], (o - m * w[:, None] / 2)[i:i + 2][::-1]]) for i in range(n - 1)]
def finger(a, d, l, w):
    """Lobe of an oak frond: narrow foot, round end."""
    m = np.array([-d[1], d[0]]); t = np.linspace(-np.pi / 2, np.pi / 2, 9); r = w / 2; end = a + d * (l - r) + np.outer(np.cos(t), d) * r + np.outer(np.sin(t), m) * r; return np.vstack([a - m * w * .46, a + d * l * .5 - m * w * .36, end, a + d * l * .5 + m * w * .36, a + m * w * .46])
def frond(p, lobes, l, w, lean=.55):
    """Oak frond: lobes on both sides of a rib; l, w = length and width of the lobes at places along it."""
    o, d, L = curve(p, 120); leaf = []; s = np.linspace(0, 1, len(l))
    for i in range(lobes):
        f = (i + .5) / lobes; k = int(f * 119); a, t = o[k], d[k]; m = np.array([-t[1], t[0]]); ll, ww = np.interp(f, s, l), np.interp(f, s, w)
        bend = (d[min(k + 6, 119)] - d[max(k - 6, 0)]) @ m / (L * 12 / 119)      # lobes inside a bend are smaller, or they would grow together
        for g in (1, -1): q = np.clip(1 - .8 * ll * bend * g, .5, 1.15); u = m * g + t * lean; leaf.append(finger(a, u / np.linalg.norm(u), ll * min(q ** .6, 1.05), ww * q))
    k = 119; leaf.append(finger(o[k] - d[k] * 2, d[k], l[-1] * .9, w[-1])); body = np.interp(np.linspace(0, 1, 120), s, w) * .36; m = np.column_stack([-d[:, 1], d[:, 0]]); leaf += [np.vstack([(o + m * body[:, None])[i:i + 2], (o - m * body[:, None])[i:i + 2][::-1]]) for i in range(119)]; return leaf, ribbon(p, 1.2, 2.6, 60)
def blade(a, b, w, lobed=0):
    """Leaf from its foot a to its tip b: (light half, grey half). lobed: an oak leaf with waves in its edge."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; m = np.array([-d[1], d[0]]) / np.linalg.norm(d); t = np.linspace(0, 1, 29); h = np.sin(np.pi * t ** (.80 if not lobed else 1.05)) ** .85 * w / 2
    if lobed: h = h * (1 + .13 * np.cos(2 * np.pi * (t * 2.3 + .30))) * .92
    rib = a + d * t[:, None] + m * (.05 * w * np.sin(np.pi * t))[:, None]; return [np.vstack([rib, (rib + m * g * h[:, None])[::-1]]) for g in (1, -1)]
def laurel(p, pairs, l, w, end=True):
    o, d, _ = curve(p, 80); a, b = [], []
    for i in range(pairs):
        f = (i + .4) / pairs; k = int(f * 79); s = .72 + .5 * np.sin(np.pi * min(f + .15, 1))
        for g in (1, -1): m = np.array([-d[k][1], d[k][0]]) * g; u = d[k] * .82 + m * .57; q = o[min(k + (3 if g > 0 else 0), 79)] + m * 1.5; x, y = blade(q, q + u * l * s, w * s); a.append(x); b.append(y)
    if end: x, y = blade(o[-1], o[-1] + d[-1] * l * .8, w * .8); a.append(x); b.append(y)
    return a + ribbon(p, 1.6, 2.2, 30), b
def star(x, y, r=10., turn=0.): a = turn + np.arange(10) * np.pi / 5; q = np.where(np.arange(10) % 2, r * .40, r); return np.column_stack([x + q * np.sin(a), y - q * np.cos(a)])
def dot(x, y, r=4.): a = np.arange(12) * np.pi / 6; return np.column_stack([x + r * np.cos(a), y + r * np.sin(a)])
def coil(x, y, r, turns, dx, dy, w=1.3): t = np.linspace(0, turns * 2 * np.pi, int(14 * turns)); f = t / t[-1]; return ribbon(np.column_stack([x + dx * f + r * np.cos(t) * (1 - .25 * f), y + dy * f + .62 * r * np.sin(t) * (1 - .25 * f)]), w, w * 1.8, int(26 * turns))
def half():
    """Left halves: (light, grey) for the upper field (axis x = 823) and the lower one (axis 806)."""
    A, B, C, D = [], [], [], []
    for p, n, l, w in (([(626, 432), (668, 400), (694, 345), (694, 290), (664, 242), (612, 226), (552, 236), (500, 268)], 19, [15, 29, 40, 41, 36, 30, 20], [7, 10, 13, 13.5, 12, 10.5, 7.5]), ([(306, 428), (332, 394), (380, 385), (430, 408), (486, 436), (540, 428), (572, 392), (572, 350)], 19, [10, 20, 27, 35, 40, 38, 30], [5.5, 8, 10, 12.5, 15, 16, 16])): a, b = frond(p, n, l, w); A += a; B += b
    a, b = laurel([(436, 362), (462, 326), (508, 306), (556, 300), (598, 312)], 7, 36, 14); A += a; B += b
    a, b = laurel([(823, 462), (826, 430), (822, 395), (823, 356)], 4, 36, 15); C += a; D += b; a, b = laurel([(823, 312), (820, 280), (825, 250), (823, 224)], 4, 34, 15); C += a; D += b
    A += ribbon([(868, 456), (884, 440), (872, 390), (826, 322), (770, 262), (712, 200)], 2.5, 5.5)
    for f, t, w in (((716, 206), (694, 156), 36), ((744, 236), (748, 182), 32), ((772, 262), (770, 208), 36), ((722, 212), (668, 246), 0), ((726, 240), (668, 232), 36), ((752, 270), (702, 268), 36), ((800, 296), (744, 306), 36)):
        if w: x, y = blade(f, t, w, 1); A.append(x); B.append(y)
    A += ribbon([(724, 354), (752, 378), (776, 408)], 2, 6, 14) + ribbon([(606, 384), (616, 408), (626, 432)], 4, 7, 10) + coil(722, 398, 20, 2.6, 24, 40) + coil(388, 338, 24, 2., 44, 10) + coil(338, 452, 34, 1.8, 14, 24, 2.) + [star(780, 168), star(766, 348), star(418, 476), dot(822, 153, 3), dot(806, 168)]
    E, F = [], []; Y = 1050; up = lambda q: [(x, y + Y) for x, y in q]
    a, b = frond(up([(662, 350), (612, 348), (560, 322), (512, 276), (468, 226), (418, 186), (352, 168)]), 18, [13, 25, 37, 47, 51, 49, 40], [6, 9, 12.5, 16, 18, 18.5, 18], .45); E += a; F += b; E += ribbon(up([(630, 304), (640, 268), (676, 244), (730, 224), (800, 204)]), 2, 3.2)
    for f, t, w in (((632, 300), (622, 262), 22), ((640, 296), (662, 268), 20), ((652, 258), (640, 222), 26), ((668, 248), (690, 208), 30), ((700, 234), (706, 190), 32), ((736, 222), (758, 182), 32), ((672, 246), (700, 262), 24), ((694, 238), (732, 260), 28), ((728, 226), (772, 250), 30), ((756, 218), (802, 232), 28), ((768, 176), (720, 158), 30), ((800, 160), (786, 112), 32)): x, y = blade(*up([f, t]), w, 1); E.append(x); F.append(y)
    E += ribbon(up([(686, 158), (640, 180), (590, 194), (544, 188), (534, 172), (560, 164), (606, 182), (648, 226), (684, 286), (716, 306), (752, 292), (780, 296), (797, 314)]), 2, 6.5, 80) + ribbon(up([(666, 344), (670, 362), (704, 380), (744, 372), (752, 338)]), 2.5, 7, 40) + ribbon(up([(762, 344), (770, 372), (762, 396), (770, 408)]), 1.5, 2.5, 20) + ribbon(up([(800, 200), (806, 176), (800, 158)]), 1.5, 2, 10)
    E += [star(x, y + Y, r, .2 * i) for i, (x, y, r) in enumerate(((255, 110, 10), (305, 167, 8), (408, 117, 10), (585, 143, 10), (512, 150, 9), (591, 232, 12), (398, 248, 9), (418, 280, 10), (500, 340, 9), (692, 330, 13), (710, 410, 13)))] + [dot(x, y + Y) for x, y in ((307, 104), (352, 90), (265, 127), (560, 165), (637, 152), (390, 222), (350, 207), (474, 340), (567, 377), (648, 388), (750, 428), (366, 268))]
    sss = sum((ribbon(up([(812 + x, 362), (804 + x, 340), (794 + x, 348), (797 + x, 374), (810 + x, 396), (811 + x, 420), (802 + x, 428), (796 + x, 414), (806 + x, 372), (818 + x, 344)][:8]), 1.8, 7, 50) for x in (-19, 4, 27)), [])
    return (A, B, 823), (C, D, None), (E, F, 806), ([star(806, 270 + Y, 13)] + sss, [], None)
def layers():
    light, grey = [], []
    for a, b, axis in half():
        for q, o in ((a, light), (b, grey)):
            for p in q: o += [p] + ([np.column_stack([2 * axis - p[:, 0], p[:, 1]])[::-1]] if axis else [])
    to = lambda p: np.column_stack([p[:, 0] / 100 - 8.2, 8.2 - p[:, 1] / 100]); return [('leaf', [to(p) for p in light]), ('shade', [to(p) for p in grey])]
