# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Forecourt: lawn with hedge, pavement, the two roads and the lawn between them, and what stands on them. Drawn in the frame (u, v, z).
uv run -q --with numpy --with scipy --with pillow python parts/jeronimos/dry.py --ground     writes place.json and walls.json (outline, walls, posts, steps in project metres)
Heights: DGT laser 2024, read once into H, LOW, ISLE. Edges: OpenStreetMap, the same places as the steps in the laser."""
import json, math, pathlib
import numpy as np
from kit import *
HERE = pathlib.Path(__file__).resolve().parent; A_ = math.radians(-.28); AX = 140.4
def world(u, v): return -6156.4 + u * math.cos(A_) - v * math.sin(A_), 87.3 + u * math.sin(A_) + v * math.cos(A_)
def local(x, y): x, y = x + 6156.4, y - 87.3; return x * math.cos(A_) + y * math.sin(A_), -x * math.sin(A_) + y * math.cos(A_)
W0, E0, N0 = -103., 204., 111.; CE = 144.6                              # CE: east end of the CCB's ground (x -6012); south of the border lies the CCB west of it, the simple city east of it
SY = lambda u: (31. if u < CE else 29.5) - 87.3 - u * math.sin(A_)         # border (v): y 31; further east y 29.5, so that the kerb of the eastern island stays whole
UH = [-103, -95, -55, -40, 0, 50, 95, 125, 140, 155, 176, 183, 192, 200, 205]
H = {112: [-5.5, -5.5, -5.5, -5.4, -4.97, -4.4, -3.3, -2.27, -2.23, -2.2, -2.0, -.95, -.9, -.86, -.86], 60: [-5.78, -5.71, -5.74, -5.74, -5.76, -5.7, -5.2, -5.2, -5.15, -5.0, -3.4, -2.35, -2.5, -2.74, -2.75], 30: [-5.95, -5.9, -5.86, -5.87, -5.93, -5.9, -5.9, -5.9, -5.9, -5.7, -4.3, -3.4, -3.5, -3.64, -3.64],
     0: [-6.02, -5.95, -5.93, -5.94, -5.95, -5.93, -5.95, -5.95, -5.95, -5.8, -5.2, -4.55, -4.55, -4.55, -4.6], -9: [-6.06, -5.96, -5.95, -5.96, -5.99, -5.93, -5.95, -5.95, -5.95, -5.9, -5.6, -5.05, -4.95, -4.84, -4.84], -20: [-6.08, -6.02, -6.02, -6.01, -6.05, -6.0, -5.95, -5.95, -5.94, -5.94, -5.86, -5.68, -5.4, -5.3, -5.23], -22.5: [-6.11, -6.09, -6.11, -6.10, -6.11, -6.09, -6.06, -6.09, -6.08, -6.08, -6.0, -5.78, -5.52, -5.37, -5.29]}      # from the walls to the pavement
LOW = {-29.3: [-6.30, -6.30, -6.31, -6.32, -6.33, -6.31, -6.32, -6.31, -6.31, -6.31, -6.24, -6.07, -5.81, -5.58, -5.51], -34.4: [-6.21, -6.22, -6.25, -6.25, -6.25, -6.24, -6.25, -6.24, -6.22, -6.22, -6.14, -6.07, -5.90, -5.73, -5.67], -41.2: [-6.27, -6.27, -6.28, -6.32, -6.33, -6.32, -6.32, -6.33, -6.27, -6.30, -6.20, -6.14, -6.08, -5.98, -5.92], -58.5: [-6.28, -6.28, -6.27, -6.29, -6.31, -6.30, -6.30, -6.31, -6.29, -6.32, -6.34, -6.34, -6.34, -6.34, -6.31]}      # road level
ISLE = {-41.2: None, -45.: [-6.09, -6.10, -6.20, -6.19, -6.19, -6.17, -6.17, -6.20, -6.2, -6.16, -6.0, -5.95, -5.86, -5.88, -5.9], -51.3: [-6.02, -6.05, -6.1, -6.08, -6.06, -6.03, -6.08, -6.13, -6.15, -6.10, -6.06, -6.02, -6.03, -6.08, -6.1], -55.: [-6.06, -6.09, -6.14, -6.13, -6.12, -6.12, -6.14, -6.17, -6.18, -6.19, -6.21, -6.21, -6.21, -6.21, -6.2], -58.5: None}      # green islands: a low crown
SEAM = json.loads((HERE.parent / 'ccb/seam.json').read_text()); SEAM = [p for p in SEAM if p[1] == 31]        # heights agreed on the border with the CCB
K1, K2, KERB, UP = -27.3, -41.2, .20, .12; HEDGE_V = -20.4
def seam(u, on=None):
    """Height agreed with the CCB. The line steps at each island's kerb; on = True or False reads the nearest point of an island or of the road, so that round ends keep their kerb."""
    x = world(u, -56.3)[0]; j = [(p[0], q[0]) for p, q in zip(SEAM, SEAM[1:]) if q[0] - p[0] < .1]       # west end of the west island lies outside; order: on, off, on, off
    if on is not None and len(j) == 4:
        inside = [(j[0][1], j[1][0]), (j[2][1], j[3][0])]; road = [(-1e4, j[0][0]), (j[1][1], j[2][0]), (j[3][1], 1e4)]; x = min((min(max(x, a), b) for a, b in (inside if on else road)), key=lambda q: abs(q - x))
    return float(np.interp(x, [p[0] for p in SEAM], [p[2] for p in SEAM]))
def table(T, u, v, edge=None): k = sorted(T); return float(np.interp(v, k, [np.interp(u, UH, T[q]) if T[q] is not None else edge(u, q) for q in k]))
def to_seam(u, v, z, on):
    """Runs into the CCB's height within the last four metres before the border."""
    b = SY(u); t = max(0, min(1, 1 - (v - b) / 4)) * (u < CE - .3); return z + t * (seam(u, on) - z) if t else z
def low(u, v): z = table(LOW, u, v) if v < K1 else up(u, v) - UP; return to_seam(u, v, z, False)
def up(u, v): return table({**H, K1: None}, u, v, lambda u, q: table(LOW, u, -29.3) + UP)
def isle(u, v): return to_seam(u, v, table(ISLE, u, v, lambda u, q: table(LOW, u, q) + UP), True)
# plan (kerbs, islands, lawns, hedge, line of blocks): (c) OpenStreetMap contributors, ODbL, far/cache/plan-west.json; checked against the laser (steps at the same places) and photos 013, 952
NORTH = [(-103, -24.3), (-101.2, -25.3), (-99.3, -26.1), (-96.7, -27.0), (-93.6, -27.3), (181.2, -27.2), (184, -27.1), (187, -26.5), (189.8, -25.5), (192.4, -24.2), (195, -22.5), (197.4, -20.3), (199.4, -17.9), (201.1, -14.9), (202.4, -12.3), (203.3, -9.3), (203.7, -5.2), (204, -.7), (203.6, 12), (202.2, 21), (198.2, 37), (189.7, 70), (186, 84), (186, 111), (-103, 111)]
def end(u, s, v0, v1, r=6.): return [(u + s * r * (math.sin(t) - 1), (v0 + r - r * math.cos(t)) if k == 0 else (v1 - r + r * math.cos(t))) for k, ts in ((0, np.linspace(0, math.pi / 2, 7)), (1, np.linspace(math.pi / 2, 0, 7))) for t in ts]
ISLES = [[(W0 - 5, -58.4), *end(-65.3, 1, -58.4, -41.5), (W0 - 5, -41.5)], end(130.7, 1, -58.2, -41.2) + end(-45.2, -1, -58.2, -41.2)[::-1],
         [(154.4, -55.7), (189, -55.4), (192.3, -54.9), (195.2, -54.1), (197.4, -53.2), (199.4, -51.8), (201, -50.1), (201.6, -48.2), (201.6, -46.7), (200.8, -44.8), (199.7, -43.2), (197.9, -41.8), (194.8, -41.1), (156.8, -41.2), (154.2, -41.8), (152.3, -43.2), (151.1, -45.3), (150.8, -46.9), (150.8, -52.7), (151.1, -54.1), (152.2, -55.3)]]
BEDS = [[(173.3, -20), (177.2, -19.9), (182.7, -15.1), (182.6, -1.0), (173.3, -1.0)], [(182.6, -8.7), (192.5, -2.7), (192.5, -1.0), (182.6, -1.0)], [(192.5, -2.7), (198.7, -.9), (198.7, -.5), (192.5, -.5)]]      # planted corner between south arm and choir
PATH = 4.2; LAWNS = [(-96.2, -PATH, -20.6, 0), (PATH, 95.8, -20.6, 0), (W0, -71.2, -54.9, -44.9), (-39.2, 124.8, -54.8, -44.8), (156.6, 195.6, -51.2, -44.7)]
def grass(u, v): return any(a < u < b and c < v < d for a, b, c, d in LAWNS) or (v > 24 and not (u < -96 and v > 88)) or (u > 172 and v > 16)
SETTS = (98.0, 100.6)                                                     # strip of setts across the road before the gate (photo 013)
def cut(p, a, b, c):
    """Part of a convex polygon where a u + b v >= c."""
    o = []
    for q, r in zip(p, p[1:] + p[:1]):
        s, t = a * q[0] + b * q[1] - c, a * r[0] + b * r[1] - c
        if s >= 0: o.append(q)
        if s * t < 0: k = s / (s - t); o.append((q[0] + (r[0] - q[0]) * k, q[1] + (r[1] - q[1]) * k))
    return o
def area(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
US = sorted({W0, E0, CE, *SETTS, -83., 77., -96., 172., *[q for l in LAWNS for q in l[:2]], *np.arange(-100, 205, 12.5), *UH[1:-1]}); VS = sorted({-59., K1, K2, K1 - .35, K2 + .35, -32.2, -34.4, -38.2, -29.3, -48., -51.3, -36., -22.5, -9., 0., 11., 16., 24., 30., 45., 60., 78., 88., 95., N0, *[q for l in LAWNS for q in l[2:]]})
def cells(p):
    """A convex polygon cut along the grid."""
    for a, b in zip(US, US[1:]):
        s = cut(cut(p, 1, 0, a), -1, 0, -b)
        for c, d in zip(VS, VS[1:]) if len(s) > 2 else ():
            q = cut(cut(s, 0, 1, c), 0, -1, -d)
            if len(q) > 2 and area(q) > 1e-4: yield (a + b) / 2, (c + d) / 2, q
def split(a, b):
    """An edge cut where it crosses the grid, so that kerb and floor meet without cracks."""
    t = {0., 1.} | {(g - a[k]) / (b[k] - a[k]) for k, G_ in ((0, US), (1, VS)) if abs(b[k] - a[k]) > 1e-6 for g in G_ if min(a[k], b[k]) < g < max(a[k], b[k])}; t = sorted(t); return [(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q) for q in t if q < 1 - 1e-6]
def raised(m, p, z, kerb, kind):
    """Convex area (counter-clockwise) one kerb above the road: kerb stones where kerb(a, b), floor inside."""
    n = len(p); e = [(p[i], p[(i + 1) % n]) for i in range(n)]; L_ = []
    for a, b in e: l = math.dist(a, b); nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; L_.append((nx, ny, nx * a[0] + ny * a[1] + (KERB if kerb(a, b) else 0)))
    inner = []
    for i in range(n):
        (a, b, c), (d, f, g) = L_[i - 1], L_[i]; det = a * f - b * d; inner.append(((c * f - b * g) / det, (a * g - c * d) / det) if abs(det) > 1e-4 else (p[i][0] + d * KERB, p[i][1] + f * KERB))
    for i, (a, b) in enumerate(e):
        if not kerb(a, b): continue
        o = split(a, b) + [b]; c, d = inner[i], inner[(i + 1) % n]; N = L_[i]
        q = [c] + [(x + N[0] * KERB, y + N[1] * KERB) for x, y in o[1:-1]] + [d]
        for j in range(len(o) - 1):
            A, B, C_, D = o[j], o[j + 1], q[j + 1], q[j]; l = math.dist(A, B); k = max(1, round(l / 2.3)); at = lambda p, r, t: (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)
            for h in range(k):                                        # separate long stones with a dark joint between them (photo 359)
                t0, t1 = h / k, (h + 1) / k; tj = t1 - min(.014 / max(l, .02), .5 / k); tone = .86 + .12 * ((math.floor((A[0] + A[1]) * 7) + h * 5) % 7) / 6
                for a_, b_, tint in ((t0, tj, (tone, tone, tone * .98)), (tj, t1, (.36, .34, .30))):
                    x, y, e, f = at(A, B, a_), at(A, B, b_), at(D, C_, b_), at(D, C_, a_); m.add([(*x, z(*x)), (*y, z(*y)), (*e, z(*e)), (*f, z(*f))], [[0, 1, 2, 3]], 'kerb', tint=tint); m.add([(*x, low(*x) - .03), (*y, low(*y) - .03), (*y, z(*y)), (*x, z(*x))], [[0, 1, 2, 3]], 'kerb', tint=tint)
    for u, v, q in cells(inner):
        if (v > 60 and u < -83) or (v > 78 and u > 77): continue            # stays with the simple city
        k = kind(u, v); g = [1 + .16 * math.sin(.37 * a + 1.3 * math.sin(.23 * b)) * math.sin(.51 * b + .11 * a) for a, b in q]; m.add([(*c, z(*c)) for c in q], [list(range(len(q)))], k, tint=(.90, .88, .85) if k == 'paving' else [(j, j, .96 * j) for j in g])      # lawns: slow patches, on the points there are
def isles(): return [cut(cut(p, 1, 0, W0), math.sin(A_), math.cos(A_), 31 - 87.3) if i < 2 else p for i, p in enumerate(ISLES)]
def wear(c):
    """Tone of the road: tyre lanes polished pale, oil between them, dark damp gutters, slow clouds (photo 359)."""
    u, v = c; e = min(abs(v - K1), abs(v - K2)) if v > K2 - 1 else 9; return .86 + .10 * math.sin(.9 * v + .6) * math.sin(.043 * u + 1) + .07 * math.sin(.11 * u + 2 * math.sin(.07 * u)) * math.sin(.31 * v + .05 * u) - .20 * (e < .3)
def marks():
    """What lies on the asphalt, as thin convex pieces: (corners, box, height, tone). Mended trenches and holes with a dark sealed rim, cracks that wander."""
    r = np.random.default_rng(47); out = []; put = lambda q, h, k: out.append(([tuple(map(float, c)) for c in q], (min(c[0] for c in q), max(c[0] for c in q), min(c[1] for c in q), max(c[1] for c in q)), h, (k, k, .98 * k)))
    def patch(u, v, a, b, k):
        q = [(u - a + r.normal(0, .03), v - b + r.normal(0, .03)), (u + a + r.normal(0, .03), v - b + r.normal(0, .03)), (u + a + r.normal(0, .03), v + b + r.normal(0, .03)), (u - a + r.normal(0, .03), v + b + r.normal(0, .03))]; put([(x + math.copysign(.035, x - u), y + math.copysign(.035, y - v)) for x, y in q], .003, .42); put(q, .006, k)
    for u, v, a, b, k in ((-62, -30.2, 9.5, .35, .70), (31, -38.6, 14, .40, .74), (76, -34.3, .45, 6.6, .66), (-20, -34.3, .40, 6.6, .78), (166, -31.0, 11, .38, .72), (139.5, -50, .5, 7.2, .70)): patch(u, v, a, b, k)      # trenches of pipes and cables
    for i in range(38): patch(r.uniform(-100, 196) if i < 26 else r.uniform(-66, -42), r.uniform(-39.8, -28.6) if i < 26 else r.uniform(-57, -41), r.uniform(.4, 2.4), r.uniform(.35, 1.1), r.choice((.62, .72, .80, 1.06)))
    for i in range(44):
        u, v, a = r.uniform(-100, 196) if i < 34 else r.uniform(-66, -44), r.uniform(-40.2, -28.2) if i < 34 else r.uniform(-57, -41), r.choice((0, 0, 1.4)) + r.normal(0, .35); w = .009
        for i in range(int(r.integers(6, 16))):
            a += r.normal(0, .32); l = r.uniform(.25, .7); x, y = u + l * math.cos(a), v + l * math.sin(a); nu, nv = -math.sin(a) * w, math.cos(a) * w; put([(u - nu, v - nv), (x - nu, y - nv), (x + nu, y + nv), (u + nu, v + nv)], .004, .30); u, v = x, y
    return out
MARKS = marks()
def floor(m):
    kind = lambda u, v: 'grass' if grass(u, v) else 'paving'; edge = lambda a, b: abs(a[0] - W0) + abs(b[0] - W0) > .01 and max(a[1], b[1]) < 85; border = lambda a, b: abs(a[0] - W0) + abs(b[0] - W0) > .01 and abs(a[1] - SY(a[0])) + abs(b[1] - SY(b[0])) > .02
    raised(m, NORTH, up, edge, kind); I = isles(); [raised(m, p, isle, border, kind) for p in I]
    inside = lambda q, p: all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > -1e-6 for a, b in zip(p, p[1:] + p[:1]) for x, y in q)
    for p in ([(W0, SY(W0)), (CE, SY(CE - 1e-6)), (CE, 0), (W0, 0)], [(CE, SY(CE)), (E0, SY(E0)), (E0, 0), (CE, 0)]):      # road level, left out where something lies on it
        for u, v, q in cells(p):
            if any(inside(q, r) for r in (NORTH, *I)): continue
            if SETTS[0] < u < SETTS[1] and v > K2: m.add([(*c, low(*c)) for c in q], [list(range(len(q)))], 'paving', tint=(.78, .74, .68)); continue
            for t in ([q[0], q[i], q[i + 1]] for i in range(1, len(q) - 1)):      # triangles, so that what lies on the road lies exactly on it
                if area(t) < 1e-4: continue
                P = [np.array((*c, low(*c))) for c in t]; m.add([tuple(c) for c in P], [[0, 1, 2]], 'asphalt', tint=[(k, k, .985 * k) for k in map(wear, t)]); N = np.cross(P[1] - P[0], P[2] - P[0]); b = [min(c[0] for c in t), max(c[0] for c in t), min(c[1] for c in t), max(c[1] for c in t)]
                for w, (x0, x1, y0, y1), h, k in MARKS:
                    if x0 >= b[1] or x1 <= b[0] or y0 >= b[3] or y1 <= b[2]: continue
                    for e, f in zip(t, t[1:] + t[:1]): w = cut(w, e[1] - f[1], f[0] - e[0], (e[1] - f[1]) * e[0] + (f[0] - e[0]) * e[1]) if len(w) > 2 else []
                    if len(w) > 2 and area(w) > 1e-5: m.add([(x, y, P[0][2] - (N[0] * (x - P[0][0]) + N[1] * (y - P[0][1])) / N[2] + h) for x, y in w], [list(range(len(w)))], 'asphalt', tint=k)
    for p in BEDS: raised(m, p, lambda u, v: up(u, v) + .10, lambda a, b: True, lambda u, v: 'grass')
def z_at(u, v):
    """Height of the floor and whether it is raised."""
    on = lambda p: all((b[0] - a[0]) * (v - a[1]) - (b[1] - a[1]) * (u - a[0]) >= 0 for a, b in zip(p, p[1:] + p[:1]))
    return (up(u, v), True) if on(NORTH) else (isle(u, v), True) if any(map(on, isles())) else (low(u, v), False)
def blades(m, foot, tip, side, tint, mat='dressed'):
    """Narrow leaves as single triangles: feet and tips (n, 3), half widths as vectors."""
    n = len(foot); m.add([tuple(q) for q in np.concatenate([foot - side, foot + side, tip])], [[i, n + i, 2 * n + i] for i in range(n)], mat, tint=tint)
def palm(m, u, v, z0, h, r):
    """Low date palm: h to the heart of the crown is h - 1.6; fronds arch over, their leaflets hang."""
    c = np.array([u, v, z0 + h - 1.6]); loft(m, u, v, [(.20, 0), (.15, .6), (.16, h - 2.0), (.24, h - 1.7), (.06, h - 1.4)], z0 - .1, 9, .5, 'dressed', (.30, .24, .17))
    for i in range(34):
        a = i * 2.4 + r.uniform(-.2, .2); e = 1.35 - 1.75 * (i / 34) ** .8; L_ = r.uniform(2.0, 2.5); t = np.linspace(0, 1, 15); el = e - 1.5 * t ** 1.3; s = np.r_[0, np.cumsum(np.diff(t) * L_ * np.cos((el[1:] + el[:-1]) / 2))]; y = np.r_[0, np.cumsum(np.diff(t) * L_ * np.sin((el[1:] + el[:-1]) / 2))]
        d, q = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); p = c + s[:, None] * d + y[:, None] * np.array([0, 0, 1.]); old = i > 28; col = (.38, .30, .13) if old else tuple(np.array([.27, .33, .10]) * r.uniform(.75, 1.25))
        m.add([tuple(p[k] + w * q * .02) for k in range(0, 15, 2) for w in (-1, 1)], [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(7)], 'dressed', tint=col)
        along = np.gradient(p, axis=0); along /= np.linalg.norm(along, axis=1)[:, None]; size = .52 * np.sin(np.pi * (t * .85 + .12)) ** .6
        for w in (-1, 1): k = np.arange(2, 15); f = np.r_[p[k], (p[k] + p[k - 1]) / 2]; g = np.r_[along[k], along[k]]; l = np.r_[size[k], size[k]][:, None] * r.uniform(.8, 1.1, (26, 1)); blades(m, f, f + l * (.62 * g + .62 * w * q + np.array([0, 0, -.42])), g * .022, col)
def tree(m, u, v, z0, h, w, r):
    """Umbrella-shaped tree: forked trunk, tufts of narrow leaves on a dome."""
    for i in range(6): a = i * 1.05 + r.uniform(-.2, .2); d = np.array([math.cos(a), math.sin(a)]); tube(m, [(u + .1 * d[0], v + .1 * d[1], z0 - .1), (u + .25 * d[0], v + .25 * d[1], z0 + h * .22), (u + .85 * d[0], v + .85 * d[1], z0 + h * .48), (u + w * .6 * d[0], v + w * .6 * d[1], z0 + h * .72)], [.13, .11, .08, .04], 'dressed', 7, True, (.34, .28, .21))
    n = 340; k = (np.arange(n) + .5) / n; a = np.arange(n) * 2.39996; e = np.arccos(1 - 1.12 * k); R = np.where(r.uniform(size=n) < .35, r.uniform(.6, .9, n), r.uniform(.9, 1.04, n)); o = np.c_[np.sin(e) * np.cos(a), np.sin(e) * np.sin(a), np.cos(e)]; c = np.array([u, v, z0 + h * .50]) + o * R[:, None] * (w, w, h * .50)
    for j in range(4):                                                # four tones, so that the crown is not one colour
        q = np.repeat(c[j::4], 13, 0); out_ = np.repeat(o[j::4], 13, 0); g = out_ * .5 + r.normal(0, .55, q.shape) + (0, 0, -.25 if j % 2 else .1); g /= np.linalg.norm(g, axis=1)[:, None]; side = np.cross(g, r.normal(size=q.shape)); side *= .021 / np.linalg.norm(side, axis=1)[:, None]; blades(m, q, q + g * r.uniform(.30, .50, (len(q), 1)), side, ((.20, .25, .07), (.33, .36, .11), (.26, .31, .09), (.40, .37, .13))[j])
def things(m):
    r = np.random.default_rng(6); z = lambda u, v: z_at(u, v)[0]
    for a, b in HEDGE:                                                # low clipped hedge along the lawn, turning in along the path to the door
        inner = max(a, b, key=lambda u: -abs(u)); rows = [((a, HEDGE_V), (b, HEDGE_V)), ((inner, HEDGE_V), (inner, -5.4))]
        for (u0, v0), (u1, v1) in rows:                               # a clipped box: level top, upright faces, corners just rounded, a few hollows of 2 cm
            l = math.hypot(u1 - u0, v1 - v0); n = max(2, round(l / 1.1)); d = np.array([u1 - u0, v1 - v0]) / l; s = np.array([d[1], -d[0]]); prof = [(-.40, -.03), (-.41, .40), (-.40, .74), (-.36, .80), (0, .815), (.36, .80), (.40, .74), (.41, .40), (.40, -.03)]; k = len(prof); arc = np.r_[0, np.cumsum([math.dist(a_, b_) for a_, b_ in zip(prof, prof[1:])])]
            g = np.array([z(u0 + (u1 - u0) * q / n, v0 + (v1 - v0) * q / n) for q in range(n + 1)]); D = r.normal(0, .012, (n + 1, k, 2)) * [[[1, h > 0] for _, h in prof]]; at = np.array(prof)[None] + D; V = np.array([(*(np.array([u0, v0]) + d * l * i / n + s * w), g[i] + h) for i in range(n + 1) for w, h in at[i]])
            m.add(V, [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(n) for j in range(k - 1)], 'hedge', True, uv=[(l * i / n / 1.2, w / 1.2) for i in range(n + 1) for w in arc])
            for i, f in ((0, list(range(k))[::-1]), (n, list(range(k)))): m.add(V[i * k:(i + 1) * k], [f], 'hedge', uv=[(w / 1.2, h / 1.2) for w, h in prof])
            c = int(l * 34); e = r.uniform(0, l, c); j = r.choice(k - 1, c, p=(.04, .07, .19, .17, .17, .19, .10, .07)); t = r.uniform(0, 1, c)[:, None]; i = np.minimum((e / l * n).astype(int), n - 1); q = (e / l * n - i)[:, None]; P = lambda a_: V[a_].reshape(-1, 3); A, B = [P(i * k + y) * (1 - q) + P((i + 1) * k + y) * q for y in (j, j + 1)]; F = A + (B - A) * t      # single leaves that stand a finger out of the clipped faces, most of them along the edges
            N = np.cross(np.r_[d, 0], B - A) * -1; N /= np.linalg.norm(N, axis=1)[:, None]; N *= np.sign((N * (F - np.c_[np.array([u0, v0]) + d * e[:, None], np.full(c, g.mean() + .4)])).sum(1))[:, None]; T = np.cross(N, r.normal(size=(c, 3))); T /= np.linalg.norm(T, axis=1)[:, None]; T = T + N * r.uniform(.15, .9, (c, 1)); T /= np.linalg.norm(T, axis=1)[:, None]; W = np.cross(N, T); W *= .011 / np.linalg.norm(W, axis=1)[:, None]
            for y in range(3): x = slice(y, None, 3); blades(m, F[x] - N[x] * .006, F[x] + T[x] * r.uniform(.025, .05, (len(F[x]), 1)), -W[x], ((.13, .19, .055), (.19, .26, .08), (.27, .33, .12))[y], 'figure')
    for u in TURNED: lathe(m, [(.24, -.05), (.24, .10), (.17, .16), (.22, .34), (.22, .46), (.14, .70), (.12, .78), (.17, .82), (.17, .87), (.12, .91), (.14, 1.0), (.11, 1.10), (.02, 1.14)], (u, -21.15, z(u, -21.15)), 'dressed', 16)
    for u, v in CUBES: g = z(u, v); box(m, u - .275, u + .275, v - .275, v + .275, g - .06, g + .52, 'cube', .015, True, (.66, .70, .76))
    for i, (u, v) in enumerate(POLES):                                # flag poles; the cloth explains the long shadow a bare pole throws over the paving before the gate (photo 013)
        lathe(m, [(.075, 0), (.05, 10.5), (.07, 10.52), (.02, 10.62)], (u, v, z(u, v)), 'white', 10); n = 9; a = np.radians((-128, -122, -131)[i]); d = np.array([math.cos(a), math.sin(a)]); top = z(u, v) + 10.35; hues = [((.045, .16, .20), (.42, .46, .48)), ((.05, .24, .23), (.45, .48, .47)), ((.33, .075, .05), (.46, .44, .41))][(2, 1, 0)[i]]; tube(m, [(u, v, top), (u + .95 * d[0], v + .95 * d[1], top)], .018, 'white', 5)
        for side in (1, -1): V = [(*(np.array([u, v]) + d * (.09 + .84 * x) + np.array([-d[1], d[0]]) * (.05 * math.sin(3.1 * x + 1.1 * j) * (j / n) + side * .004)), top - .02 - 5.4 * j / n) for j in range(n + 1) for x in (0, .5, 1)]; m.add(V, [[3 * j + k, 3 * j + k + 1, 3 * j + k + 4, 3 * j + k + 3][::side] for j in range(n) for k in (0, 1)], 'figure', True, tint=[hues[j > 5.5 + .9 * (k % 3)] for j in range(n + 1) for k in range(3)])
    for u, v in BINS: lathe(m, [(.25, 0), (.27, .05), (.27, .82), (.29, .84), (.27, 1.0), (.18, 1.08), (.02, 1.10)], (u, v, z(u, v)), 'iron', 18)
    for u in (-3.6, 3.6):                                             # railings beside the path to the museum door (photo 682)
        v = np.arange(-20.2, -5.0, .17); [box(m, u - .008, u + .008, q - .028, q + .028, z(u, q), z(u, q) + .9, 'white', 0, True) for q in v]; [tube(m, [(u, q, z(u, q) + h) for q in np.linspace(v[0], v[-1], 5)], .024, 'white', 6) for h in (.10, .92)]
    for i in range(5):                                                # large pale slabs before the portal steps (photo 1418)
        u = AX - 8.4 + .3 * i; v = -11.35 - .95 * i
        while u < AX + 8.4: w = min(r.uniform(1.2, 2.2), AX + 8.45 - u); tone = r.uniform(.66, .96); box(m, u, u + w - .035, v - .91, v - .035, z(u, v) - .05, z(u, v) + .012, 'dressed', .006, True, (tone, tone * .98, tone * .94)); u += w
    for a, b, c_, d in LAWNS[:4]:                                     # worn, soft edge along the road side and ends of the lawns (photo 359): short thin grass, part of it trodden away
        for (u0, v0), (u1, v1) in (((a, c_), (b, c_)), ((a, c_), (a, d)), ((b, c_), (b, d))):
            n = int(math.hypot(u1 - u0, v1 - v0) / .08); t = np.sort(r.uniform(0, 1, n)); p = np.c_[u0 + (u1 - u0) * t + r.normal(0, .06, n), v0 + (v1 - v0) * t + r.normal(0, .06, n)]
            keep = (p[:, 0] > W0) & (p[:, 1] > SY(0) + 1) & (np.sin(t * n * .051) + np.sin(t * n * .013) > -.9); p = p[keep]; n = len(p); h = np.array([z(*q) for q in p]); f = np.c_[p, h]; a_ = r.uniform(0, 6.3, n); s = np.c_[np.cos(a_), np.sin(a_), np.zeros(n)] * .03
            m.add([tuple(q) for q in np.concatenate([f - s, f + s, f + np.c_[r.normal(0, .05, (n, 2)), r.uniform(.012, .035, n)]])], [[i, n + i, 2 * n + i] for i in range(n)], 'grass', tint=(1.05, 1.05, .95))
    for u, v, w, h in BUSHES:                                         # clipped round bushes (photo 952)
        b = Mesh(); ball(b, (0, 0, 0), (w, w, h * .62), 'hedge', 22, 12); f = r.normal(0, 1.9, (7, 3)) / w; e = r.uniform(0, 6.3, 7); wild = .8
        b.v = [tuple(np.array(q) * (1 + wild * (.045 * np.sin(f @ np.array(q) * 1.6 + e).sum() / 1.6 + r.normal(0, .03))) + (u, v, z(u, v) + h * .42)) for q in b.v]; m.join(b); n = 420; k = (np.arange(n) + .5) / n; a = np.arange(n) * 2.39996; e = np.arccos(1 - 1.5 * k); o = np.c_[np.sin(e) * np.cos(a), np.sin(e) * np.sin(a), np.cos(e)]; q = np.array([u, v, z(u, v) + h * .42]) + o * (w, w, h * .62); d = o + r.normal(0, .5, o.shape); d /= np.linalg.norm(d, axis=1)[:, None]; side = np.cross(d, r.normal(size=d.shape)); side *= .035 / np.linalg.norm(side, axis=1)[:, None]; blades(m, q, q + d * r.uniform(.10, .18, (n, 1)), side, (.22, .27, .09))
    [palm(m, u, v, z(u, v), h, r) for u, v, h in PALMS]; tree(m, *TREE[:2], z(*TREE[:2]), *TREE[2:], r)
    for u, v in BENCHES: g = z(u, v); box(m, u - .9, u + .9, v - .25, v + .25, g + .36, g + .46, 'dressed', .02, True); [box(m, u + s * .6 - .12, u + s * .6 + .12, v - .2, v + .2, g - .05, g + .37, 'dressed', .01, True) for s in (-1, 1)]
HEDGE = [(-96.0, -PATH - .1), (PATH + .1, 92.8)]; TURNED = [-9.6, 9.6, 95.2]; POLES = [(-6.8, -14), (7.1, -14), (92.2, -4.3)]; BINS = [(-11.4, -21.6), (94.2, -43.6), (155.9, -28.2)]; BENCHES = [(-93, -44), (-26, -43.9)]
BUSHES = [(-85.6, -4.6, 2.1, 2.3), (-78.2, -4.4, 1.7, 2.6), (-71.2, -4.5, 1.8, 2.1), (-64.2, -4.0, 1.0, 1.3), (-57.4, -4.6, 2.0, 2.3), (-50.6, -4.6, 2.0, 2.4), (-43.8, -4.4, 1.6, 2.2)]
PALMS = [(181.0, -4.6, 4.3), (183.0, -3.9, 5.0), (185.0, -4.6, 4.2)]; TREE = (175.8, -14.6, 5.0, 2.5)      # beside the choir (photo 171): date palms; an umbrella-shaped tree on a forked trunk
def blocks():
    """Stone cubes that keep cars out, 2.97 m apart (photo 359, taken from a tram behind the stop: camera 2.8 m further south than solved) along the map's lines."""
    P = []
    for l in ([(W0 + 1, -54.9), (-39.4, -54.8), (124.8, -54.7), (130.3, -54.3), (150.8, -51.9), (156.5, -51.1), (187.6, -51.1), (191.7, -50.8), (195.8, -49.6), (197.6, -48.4)], [(-71, -53), (-71.6, -22.0)], [(194.9, -40), (195.0, -23.5)]):
        d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(l, l[1:])])]; P += [(round(float(np.interp(t, d, [q[0] for q in l])), 2), round(float(np.interp(t, d, [q[1] for q in l])) - (.35 if len(l) > 2 else 0), 2)) for t in np.arange(0, d[-1], 2.97)]
    return P
CUBES = blocks()
E, EP, W_, WP = 16.50, 6.71, -17.38, 6.82
def outline():
    """Foot of the buildings, clockwise from above: the free side lies on the left."""
    p = [(198.5, -1), (179.2, -1), (179.2, -11.5), (173.25, -11.5), (173.25, -20.85), (158.85, -20.85), (158.85, -11.5), (153.9, -11.5), (153.9, -7.7), (146.9, -7.7), (146.9, -10.2), (143.05, -10.2), (142.9, -7.5), (137.9, -7.5), (137.75, -10.2), (133.9, -10.2), (133.9, -7.7), (125.4, -7.7), (125.4, -10.2), (123.3, -10.2), (123.3, -7.7), (115.1, -7.7), (115.1, -8.9), (104.2, -8.9), (104.2, -.6), (103.33, -.6), (103.33, .45), (103.65, .45), (103.65, 1.3), (103.2, 1.3), (103.2, 10.5), (103.65, 10.5), (103.65, 13.5), (93.5, 13.5), (93.5, .45), (97.57, .45), (97.57, -.6), (93.9, -.6)]
    oc = lambda u, v: [(u + 2.12 * math.cos(a), v + 2.12 * math.sin(a)) for a in np.radians([-22.5, -67.5, -112.5, -157.5])]; p += oc(91.8, 0)
    for u in [E + EP * k for k in range(10, -1, -1)]: p += [(u + .55, 0), (u + .55, -1.42), (u - .55, -1.42), (u - .55, 0)]
    p += [(10.4, 0), (10.4, -4.6), (3.1, -4.6), (3.1, -3.1), (-3.7, -3.1), (-3.7, -4.6), (-11.4, -4.6), (-11.4, 0)]
    for u in [W_ - WP * k for k in range(11)]: p += [(u + .55, 0), (u + .55, -1.42), (u - .55, -1.42), (u - .55, 0)]
    return p + oc(-93.8, 0) + [(-95.9, 13.8), (-80, 13.8), (-80, 107), (104, 108), (104, 80), (179, 80), (179, 24), (184, 15.6), (198.5, 15.6)]
def write():
    p = outline(); a2 = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])); assert a2 < 0, 'outline must run clockwise'
    walls = [(*a, *b, -7, 20) for a, b in zip(p, p[1:] + p[:1]) if math.dist(a, b) > .01]
    for a, b in HEDGE:
        inner = max(a, b, key=lambda u: -abs(u)); s = 1 if inner > 0 else -1; h = HEDGE_V; q = [(a, h - .45), (a, h + .45), (b, h + .45), (b, h - .45)]; walls += [(*c, *d, -7, -5.1) for c, d in zip(q, q[1:] + q[:1])]
        q = [(inner - .45, h + .45), (inner - .45, -5.3), (inner + .45, -5.3), (inner + .45, h + .45)]; walls += [(*c, *d, -7, -5.1) for c, d in zip(q, q[1:] + q[:1])]
    out = lambda u, v: [round(c, 3) for c in world(u, v)]
    posts = [(*out(u, -21.15), .26) for u in TURNED] + [(*out(u, v), .36) for u, v in CUBES] + [(*out(u, v), .1) for u, v in POLES] + [(*out(u, v), .3) for u, v in BINS] + [(*out(u, v), w) for u, v, w, h in BUSHES]; walls += [(*a, *b, -7, z_at(u, v)[0] + .46) for u, v in BENCHES for q in [[(u - .9, v - .25), (u - .9, v + .25), (u + .9, v + .25), (u + .9, v - .25)]] for a, b in zip(q, q[1:] + q[:1])]; rails = [((u - .05, -20.2), (u - .05, -5), (u + .05, -5), (u + .05, -20.2)) for u in (-3.6, 3.6)]; walls += [(*a, *b, -7, -5.1) for q in rails for a, b in zip(q, q[1:] + q[:1])]
    steps = []                                                        # floors that belong to the building: (corners, height)
    for i in range(3): e = .35 * i; f = 3.6 - .4 * i; steps.append([[out(AX - 7.9 + e, -7.7 - f), out(AX + 7.9 - e, -7.7 - f), out(AX + 7.9 - e, -7.0), out(AX - 7.9 + e, -7.0)], round(G + .3 * (i + 1), 3)])
    for u, w, z in ((103.25, 4.5, .17), (103.65, 1.92, .34)): steps.append([[out(u, 5.9 - w), out(104.4, 5.9 - w), out(104.4, 5.9 + w), out(u, 5.9 + w)], round(G + z, 3)])
    (HERE / 'walls.json').write_text(json.dumps({'walls': [[*out(a, b), *out(c, d), z0, z1] for a, b, c, d, z0, z1 in walls], 'posts': [list(q) for q in posts], 'steps': steps}))
    x0, x1 = world(W0, -56)[0], world(E0, -57)[0]; e = [q for q in NORTH if q[0] >= 186 and -1 < q[1] < 78]
    o = [[round(x0, 2), 31], [-6012., 31], [-6012., 29.5], [round(x1, 2), 29.5], *[out(*q) for q in e], out(188, 78), out(77, 78), out(77, N0), out(-83, N0), out(-83, 60), out(W0, 60)]
    cars = [out(-71, K2 - .5), out(194.5, K2 - .5), out(194.5, K1), out(202, -13), *[out(*q) for q in e], out(188, 78), out(77, 78), out(77, N0), out(-83, N0), out(-83, 60), out(W0, 60), out(W0, -24), out(-71, K1)]
    (HERE / 'place.json').write_text(json.dumps({'name': 'Mosteiro dos Jerónimos', 'add': 'addJeronimos', 'outline': o, 'hide': [], 'noCars': [cars]}, ensure_ascii=False, indent=1)); print('walls', len(walls), 'posts', len(posts), 'outline', o)
def near(m): floor(m); things(m)
