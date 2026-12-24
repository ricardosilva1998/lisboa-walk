# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Igreja de Sao Domingos: front, closed nave with its roof, fence and lamps.
Measured: photos 55 and 42 were given cameras by least squares (window corners, oval window, corner pilasters; 1455 as third view, errors 1 to 3 px), then flattened onto the wall; depths come from the shift between 55 and 42.
 The front is mirror-symmetric about y 12.45 (s = distance from there), side bays at s 7.53. String course 8.7 to 9.2, balcony rail top 10.15 standing 2.0 m out, cornice top 19.1, window an OVAL 4.4 x 3.8 with centre 22.4, gable tip 30.5, inner urns 31.6, cross 36.6.
 Fence 1.95 m in front of the wall, posts as in 55 (April 2022: open between y 11.95 and 16).
Carving is built leaf by leaf and scroll by scroll from one acanthus leaf and one channelled band; number and size of the leaves are judged by eye from 55 and 42. The middle of the lintel shield (a mask or arms, unreadable in the photos) is replaced by leaves and scrolls.
Invented (no photo): the vestibule and its inner door, the closed walls of the nave, everything behind the front."""
import hashlib, math, random, inspect
import numpy as np
from mathutils import Matrix
import base as B, mesh, tex
from mesh import Mesh, box, prism, strip, tube, lathe, ball, inset, arc, wall
C, S, G, GAB, W0 = 12.4536, 7.53, -.08, 30.5, 22.4          # axis, side bays, ground, gable tip, centre of the oval window
LOW, TOP = 'facade_low', 'facade_top'
R = random.Random(1755)
class Sheet:
    def __init__(s, y0, y1, z0, z1): s.y0, s.y1, s.z0, s.z1 = y0, y1, z0, z1; s.ops, s.flat = [], []
low, top = Sheet(-.3, 28.3, -1., 19.4), Sheet(-.3, 28.3, 19., 34.)      # right of y 25.2 each sheet has a strip of plain stone for columns, capitals, urns
V = np.array
# ------------------------------------------------------------ shapes
def soot(out, dirt, tint=(1, 1, 1)):
    """One tint per strip of a moulding: the further a strip lies behind its neighbours, the blacker."""
    mid = [(a + b) / 2 for a, b in zip(out, out[1:])]; res = []
    for i, a in enumerate(mid): k = 1 - dirt * min(1, max(0, max(mid[max(0, i - 2):i + 3]) - a) / .035); res.append(tuple(V(tint) * (k, k * .99, k * .97)))
    return res
def trim(m, path, prof, mat=LOW, closed=False, smooth=False, tint=(1, 1, 1), cut=0, caps=False, dirt=.35):
    """Moulding on the wall along (y, z) points: prof = [(d, o)...], d to the left of the way it runs, growing."""
    p = V(path, float)
    if cut: p = V([a + (b - a) * t for a, b in zip(p, p[1:]) for t in np.linspace(0, 1, max(1, round(float(np.hypot(*(b - a))) / cut)) + 1)[:-1]] + [p[-1]])
    if closed: rows = [inset(p, d) for d, _ in prof]; rows = [np.vstack([r, r[:1]]) for r in rows]
    else: q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); rows = [inset(q, d)[1:-1] for d, _ in prof]
    P = [[(o, y, z) for y, z in r] for r, (_, o) in zip(rows, prof)]
    for a, b, t in zip(P, P[1:], soot([o for _, o in prof], dirt, tint)): strip(m, a, b, mat, smooth, t)
    if caps: k = len(P); m.add([p[0] for p in P], [list(range(k))], mat); m.add([p[-1] for p in P], [list(range(k))[::-1]], mat)
    return m
def ledge(m, path, prof, mat=LOW, cut=1.2, smooth=False, tint=(1, 1, 1), dirt=.35):
    """Moulding along a plan path [(o, y)...] that has the wall on its left; prof = [(out, z)...] from bottom to top."""
    p = V(path, float); p = V([a + (b - a) * t for a, b in zip(p, p[1:]) for t in np.linspace(0, 1, max(1, math.ceil(float(np.hypot(*(b - a))) / cut)) + 1)[:-1]] + [p[-1]])
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); P = [[(o, y, z) for o, y in inset(q, -d)[1:-1]] for d, z in prof]
    for a, b, t in zip(P, P[1:], soot([d for d, _ in prof], dirt, tint)): strip(m, a, b, mat, smooth, t)
    return m
def plan(half): return [(o, -y) for o, y in half[::-1] if y > 1e-6] + [(o, y) for o, y in half]                      # mirror a plan path that starts at the axis
def both(half): return [(-y, z) for y, z in half[::-1] if y > 1e-6] + [(y, z) for y, z in half]                      # the same for (y, z), left to right
def half2(m, h): m.join(h, (0, C, 0)); m.join(h, (0, C, 0), True)
def bays(m, p): m.join(p, (0, C - S, 0)); m.join(p, (0, C + S, 0))
def curve(p, n=6):
    """Smooth line through points."""
    p = V(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return V(out + [p[-1]])
def spin(y, z, r0, r1, a0, turns, n=14):
    """Points of a spiral round (y, z) from radius r0 at angle a0 (degrees) inwards; turns < 0 runs clockwise."""
    k = max(6, int(abs(turns) * n)); t = np.linspace(0, 1, k + 1); a = math.radians(a0) + turns * math.tau * t; r = r0 + (r1 - r0) * t ** .8; return np.c_[y + r * np.cos(a), z + r * np.sin(a)]
def rope(m, pts, r, o=0., flat=1., n=7, mat=LOW):
    """Tapering tube along (y, z) or (o, y, z) points; for fused carving."""
    p = V(pts, float); p = np.c_[np.broadcast_to(o, len(p)), p] if p.shape[1] == 2 else p; tube(m, p, np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)), mat, n, True, flat=flat, up=(.93, .21, .3))
COPIES = []
def carved(m, g, at=(0, 0, 0), mir=False, mat=LOW, dark=1., name=None):
    """Set a carved piece in place: it reads the plain stone beside the front (folded, so it never runs off) and goes into an object of its own (~, see make). dark: soot over all of it. name: a piece that stands in several places is stored once and copied by make."""
    b = low if mat == LOW else top; v = V(g.v); q = np.abs((v[:, 1] + .37 * v[:, 0] + 50) % 5.2 - 2.6) + 25.45; z = (at[2] + v[:, 2] - b.z0 - 1.9) % 12 + b.z0 + 1.9
    if np.ptp(z) > 6: z = v[:, 2] - v[:, 2].min() + b.z0 + 2.2
    u = np.c_[(q - b.y0) / (b.y1 - b.y0), (z - b.z0) / (b.z1 - b.z0)]; h = Mesh(); h.join(g); h.m = ['~' + mat] * len(g.f); h.t = [tuple(np.minimum(1, V(q) * (dark, dark * .98, dark * .94))) for q in h.t]; h.uv = {i: [tuple(u[a]) for a in f] for i, f in enumerate(g.f)}; m.join(h, at, mir) if not name else COPIES.append((name, h, at))
def reads(m, at, k=(1, 1)):
    """Let a loose piece read the low sheet round the point at = (y, z) instead of the place it stands before (wood, glass)."""
    v = V(m.v); u = np.c_[(at[0] + v[:, 1] * k[0] - low.y0) / (low.y1 - low.y0), (at[1] + v[:, 2] * k[1] - low.z0) / (low.z1 - low.z0)]; m.uv = {i: [tuple(u[a]) for a in q] for i, q in enumerate(m.f)}; return m
def leaf(m, base, up, out, h, w, roll=2.3, lobes=4, clean=.95, lean=.10, start=.62):
    """Acanthus leaf as one crisp sheet: lobes that sweep up, a rib with a groove each side, black sinuses, the tip rolling over outwards. up, out: unit vectors; roll: radians the tip turns."""
    lobes = max(2, round(lobes * .75)); base, up, out = (V(q, float) for q in (base, up, out)); side = np.cross(up, out); S_ = np.linspace(0, 1.12, 40); ang = lean + roll * np.clip((S_ - start) / (1.05 - start), 0, 1) ** 1.2
    line = np.cumsum(np.r_[[(0, 0)], np.c_[np.cos(ang), np.sin(ang)][:-1] * (S_[1] * h)], 0); at = lambda q, k: np.interp(q, S_, k)
    us = V([-1, -.80, -.48, -.16, 0, .16, .48, .80, 1]); v, t = [], []
    for i in range(4 * lobes + 1):
        s = i / (4 * lobes); f = (i % 4) / 4; body = math.sin(math.pi * f) ** .6; e = w / 2 * np.interp(s, (0, .2, .5, .78, .93, 1), (.60, .86, 1, .86, .62, .28))          # round lobes with a sharp notch between them, four rows each
        for u in us:
            a = abs(u); q = min(1.12, s + .11 * a * a * (1 - .5 * s)); an = at(q, ang); y = u * e * (1 - (1 - body) * .55 * max(0, a - .25) / .75)
            d = w * (.10 * (a < .05) - .05 * (.1 < a < .3) + .11 * body * min(1, a / .48) * (1.2 - a) - .17 * a ** 3); c = line[:, 0], line[:, 1]
            v.append(base + up * (at(q, c[0]) - math.sin(an) * d) + out * (at(q, c[1]) + math.cos(an) * d) + side * y)
            k = clean * (1. if a < .05 else .34 if a < .3 else .08 + .92 * body if a < .9 else .10 + .75 * body) * min(1, .30 + s * 1.5); t.append((k, k * .985, k * .95))
    n = len(us); m.add(v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(4 * lobes) for i in range(n - 1)], LOW, True, t); return m
def band(m, pts, w, h=.10, o=0., clean=1., fr=None):
    """Scroll band with raised edges and a sooty channel, along (y, z) or (o, y, z) points; fr: (side, z, out) vectors when it does not lie on the wall."""
    p = V(pts, float); p = np.c_[np.broadcast_to(o, len(p)), p] if p.shape[1] == 2 else p; w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(w)), np.atleast_1d(w)); t = np.gradient(p, axis=0); nn = V((1., 0, 0)) if fr is None else V(fr, float)
    s = np.cross(nn, t); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; sec = ((-1, -1, .22), (-1, 0, .75), (-.68, .30, 1), (-.36, -.10, .28), (.36, -.10, .28), (.68, .30, 1), (1, 0, .75), (1, -1, .22)); n = len(sec)
    m.add([q + s_ * a * ww + nn * (b * ww if b > -1 else -h) for q, s_, ww in zip(p, s, w) for a, b, _ in sec], [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(len(p) - 1) for i in range(n - 1)], LOW, True, [(k * clean, k * clean * .985, k * clean * .95) for _ in p for *_, k in sec]); return m
def dish(m, y, z, rings, turn=0., n=24):
    """Oval boss on the wall: rings = [(half width, half height, out, tint)...] from the rim to the middle."""
    v = [(o, y + a * math.cos(w) * math.cos(turn) - b * math.sin(w) * math.sin(turn), z + a * math.cos(w) * math.sin(turn) + b * math.sin(w) * math.cos(turn)) for a, b, o, _ in rings for w in np.arange(n) * math.tau / n]
    m.add(v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rings) - 1) for i in range(n)], LOW, True, [(k, k * .985, k * .95) for *_, k in rings for _ in range(n)]); return m
# ------------------------------------------------------------ carved pieces
def capital(r, h, pil=0, clean=.80, lobes=(5, 6)):
    """Corinthian capital, foot at z 0: black bell, two rows of leaves, two volutes on each face, hollow abacus with a flower; pil: flat one, its half width."""
    m = Mesh(); d_ = lambda k: (k, k * .98, k * .94); face = [(V((1., 0, 0)), V((0, 1., 0)))] if pil else [(V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))) for a in np.arange(4) * math.pi / 2]; a0 = pil * 1.22 if pil else r * 1.36
    if pil:
        box(m, -.2, .04, -pil, pil, 0, h * .88, LOW, 0, True, d_(.14)); box(m, -.2, .09, -pil * 1.05, pil * 1.05, 0, h * .055, LOW, .02, True, d_(.8))
        low_ = [((.05, y, 0), (1, 0, 0)) for y in (-pil * .70, 0, pil * .70)]; up_ = [((.045, y, 0), (1, 0, 0)) for y in (-pil * .98, -pil * .36, pil * .36, pil * .98)]; w = pil * .72
    else:
        lathe(m, [(r * .9, 0), (r * 1.03, h * .01), (r * 1.09, h * .03), (r * 1.03, h * .055)], (0, 0, 0), LOW, 20, d_(.8)); lathe(m, [(r * .92, h * .05), (r * .90, h * .4), (r * 1.02, h * .72), (r * 1.18, h * .88)], (0, 0, 0), LOW, 16, d_(.13))
        q = [(math.cos(a), math.sin(a), 0) for a in np.arange(16) * math.tau / 16]; low_ = [(V(d) * r * .98, d) for d in q[1::2]]; up_ = [(V(d) * r * .92, d) for d in q[::2]]; w = r * .80
    for p, d in up_: leaf(m, V(p) + (0, 0, h * .10), (0, 0, 1), d, h * .80, w * .92, 2.5, lobes[1], clean * 1.15, .06, .66)
    for p, d in low_: leaf(m, V(p) + (0, 0, h * .04), (0, 0, 1), d, h * .55, w * .95, 2.6, lobes[0], clean * 1.25, .10, .58)
    out = .10 if pil else r * 1.10
    for d, e in face:
        for g in (-1, 1):       # volute: rises beside the middle and winds up under the corner of the abacus
            c = (a0 * .80, h * .765); R0 = h * .098; P = [(a0 * .16, h * .46), (a0 * .22, h * .62), (a0 * .40, h * .80)] + [(c[0] + q * math.cos(a), c[1] + q * math.sin(a)) for a, q in zip(np.linspace(math.pi * .60, -math.pi * 2.7, 24), np.linspace(R0, h * .018, 24))]
            path = [d * (out + (.35 * r if not pil else .05) * (y / a0) ** 2) + e * g * y + V((0, 0, z)) for y, z in P]; band(m, path[::g], (V((.018, .030, .032, .026, .018, .012)) * h)[::g], .05, 0, clean * 1.1, d)
        for y in (-.50, -.17, .17, .50): leaf(m, d * (out - (.03 if pil else r * .16)) + e * a0 * y + (0, 0, h * .50), (0, 0, 1), d, h * .34, h * .20, 2.4, 3, clean * .9, .25, .45)
        leaf(m, d * (out - .02) + (0, 0, h * .80), (0, 0, 1), d, h * .24, h * .22, 1.5, 3, clean)
    if pil: box(m, -.2, .12, -a0, a0, h * .885, h * .93, LOW, .01, True, d_(.55)); box(m, -.2, .16, -a0 * 1.05, a0 * 1.05, h * .93, h, LOW, .015, True, d_(.8)); return m
    ring = [(d * a0 * math.cos(q) + e * a0 * math.sin(q)) * k for d, e in face for q, k in zip(np.linspace(-math.pi / 4, math.pi / 4, 7)[:-1] + .0001, (1.08, .93, .86, .84, .86, .93))]; n = len(ring)
    for z0, z1, a, b, k in ((.885, .925, .93, .97, .5), (.925, .94, .97, 1.03, .7), (.94, 1., 1.03, 1.04, .85)): m.add([(*(p[:2] * a), h * z0) for p in ring] + [(*(p[:2] * b), h * z1) for p in ring], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], LOW, False, d_(k))
    m.add([(*(p[:2] * .93), h * .885) for p in ring], [list(range(n))[::-1]], LOW, False, d_(.15)); return m
def flame():
    """Stone fire on an urn: a tight cone of wavy tongues over a black core, 1.15 m tall."""
    m = Mesh(); lathe(m, [(.28, 0), (.37, .12), (.39, .32), (.30, .60), (.14, .88), (0, .98)], (0, 0, 0), LOW, 10, (.17, .165, .155))
    for n, z, rr, h, bow, a in ((13, -.04, .33, .40, .16, 0), (13, .12, .40, .44, -.10, .25), (12, .32, .37, .44, -.26, .1), (9, .54, .28, .40, -.38, .5), (6, .74, .16, .34, -.32, .2), (1, .90, 0, .28, 0, 0)):
        for i in range(n):
            q = a + i * math.tau / n + R.uniform(-.1, .1); d = V((math.cos(q), math.sin(q), 0)); e = V((-d[1], d[0], 0)); hh = h * R.uniform(.88, 1.1); g = (-1) ** i; v, t = [], []
            for s in np.linspace(0, 1, 7):
                c = d * (rr + bow * hh * math.sin(math.pi * s * .75) + .05 * s) + e * g * .055 * math.sin(s * 5.2) + V((0, 0, z + hh * s)); w = .092 * (1 - s) ** .6 * (.75 + .5 * math.sin(math.pi * s)) + .002
                for y, o, k in ((-1, -.045, .35), (-.35, .03, .95), (.35, .03, .95), (1, -.045, .35)): v.append(c + e * y * w + d * o); t.append((k, k * .985, k * .95))
            m.add(v, [[j * 4 + i_, j * 4 + i_ + 1, j * 4 + 5 + i_, j * 4 + 4 + i_] for j in range(6) for i_ in range(3)], LOW, True, t)
    return m
def shield_cross(m, y, z):
    for a in np.arange(4) * math.pi / 2: d = V((math.cos(a), math.sin(a))); e = V((-d[1], d[0])); p = V((y, z)); L = .52 if abs(d[1]) > .5 else .36; rope(m, [p, p + d * L * .7], (.055, .045), .46); [rope(m, np.vstack([p + d * L * .6, p + d * L * .78 + e * g * .11, p + d * L * .62 + e * g * .17]), (.04, .03, .015), .46) for g in (-1, 1)]; ball(m, (.47, *(p + d * L * .88)), .05, LOW, 6, 5)
def arms():
    """Two oval shields under one crown (kingdom and Dominican order) in scroll bands, big leaves tumbling below: 4.7 m wide, origin on the axis at true height."""
    m = Mesh(); X = (1, 0, 0); black = (.30, .29, .275)
    prism(m, [tuple(p) for p in curve([(0, 24.8), (.8, 25.3), (1.35, 26.2), (1.75, 27.2), (1.55, 28.2), (.95, 28.95), (0, 29.2), (-.95, 28.95), (-1.55, 28.2), (-1.75, 27.2), (-1.35, 26.2), (-.8, 25.3), (0, 24.8)], 3)[:-1]], -.1, .06, LOW, .02, black)
    for g in (-1, 1):
        dish(m, g * .63, 27.33, [(a * .52, a * .84, o, k) for a, o, k in ((1.34, .05, .2), (1.33, .30, .6), (1.27, .37, 1), (1.20, .33, .5), (1.06, .33, .9), (1.02, .37, 1), (.97, .30, .28), (.88, .29, .8), (.5, .34, .95), (.02, .36, .95))], g * .12, 28)
        for w in np.arange(10) * math.tau / 10: ball(m, (.34, g * .63 + .59 * math.cos(w), 27.33 + .955 * math.sin(w)), (.03, .045, .045), LOW, 6, 4)
        P = lambda *q: V([(g * a, b) for a, b in q]); sp = lambda y, z, r0, r1, a0, tn: spin(g * y, z, r0, r1, a0 if g > 0 else 180 - a0, g * tn, 12); B_ = lambda parts, w, o: band(m, np.vstack(parts)[::g], V(w)[::g], .2, o)
        # outer frame, thin and broken: two C scrolls with a gap at half height, small C scrolls hooked into them, a pair that carries the crown
        B_([sp(1.24, 28.58, .04, .24, 234, -1.4)[:-1], curve(P((1.24, 28.82), (1.55, 28.72), (1.82, 28.38), (1.89, 27.96)), 4)[:-1], sp(1.75, 27.94, .14, .03, 0, -1.2)], (.025, .07, .09, .06, .025), .28)
        B_([sp(1.82, 27.38, .03, .14, 72, -1.2)[:-1], curve(P((1.96, 27.38), (1.90, 26.95), (1.68, 26.50), (1.41, 26.23)), 4)[:-1], sp(1.30, 26.42, .22, .04, -60, -1.3)], (.025, .06, .09, .07, .025), .28)
        B_([sp(1.56, 27.98, .18, .03, 100, 1.3)[::-1], curve(P((1.45, 28.13), (1.42, 27.9), (1.46, 27.3), (1.56, 26.9)), 4)], (.025, .05, .05, .02), .40)
        B_([curve(P((.80, 28.15), (1.0, 28.35), (1.06, 28.65), (.98, 28.9)), 4), sp(.88, 28.78, .17, .04, 70, 1.2)], (.035, .055, .05, .025), .40)
        B_([sp(.34, 28.36, .15, .03, 180, -1.2)[::-1], curve(P((.24, 28.45), (.12, 28.2), (.10, 27.9)), 4)], (.025, .045, .045, .025), .42)
        B_([curve(P((2.05, 27.6), (2.18, 27.95), (2.02, 28.3), (1.78, 28.52)), 4), sp(1.74, 28.37, .15, .03, 80, 1.2)], (.02, .05, .05, .02), .16)
        B_([sp(.42, 26.12, .20, .04, 180, -1.3)[::-1], curve(P((.62, 26.25), (.95, 26.35), (1.25, 26.75), (1.38, 27.0)), 4)], (.03, .06, .06, .03), .40)
        for y, z, a, h in ((1.45, 28.6, 38, .55), (2.05, 27.9, 62, .5), (1.75, 26.75, -62, .6), (1.15, 28.85, 40, .5), (1.9, 27.0, -18, .85), (1.85, 27.2, 5, .8), (1.95, 27.5, 28, .6), (1.75, 28.3, 50, .55), (1.3, 28.95, 70, .5), (1.6, 26.55, -40, .75), (2.0, 26.75, 12, .75), (1.0, 28.95, 95, .42)): a = math.radians(a); leaf(m, (.24, g * y, z), (0, g * math.cos(a), math.sin(a)), X, h * .85, .46 * h ** .5, 1.3, 4, .95, .12)
        # below: big leaves that tumble over each other, blacker the lower they hang
        for y, z, a, h, o, k in ((.30, 25.80, -76, .5, .30, .7), (.95, 26.05, -30, .55, .24, .9), (.05, 26.25, -88, .5, .42, .95), (1.25, 26.5, -58, .5, .34, .95), (.10, 25.40, -84, .62, .16, .55), (.45, 25.62, -66, .70, .14, .6), (.85, 25.88, -50, .72, .13, .65), (.14, 25.95, -80, .78, .26, .75), (.62, 26.02, -68, .80, .26, .8), (1.10, 26.22, -44, .74, .22, .85), (.34, 26.42, -74, .62, .36, .95), (.86, 26.42, -52, .60, .32, .95)): a = math.radians(a); leaf(m, (o, g * y, z), (0, g * math.cos(a), math.sin(a)), X, h, .44, 1.5, 4, k, .16, .5)
        for y, z, q in ((1.66, 27.55, .08), (1.66, 27.32, .065), (1.12, 28.2, .09), (.05, 26.55, .11)): ball(m, (.36, g * y, z), q, LOW, 8, 6)
    for y, z in ((0, .02), (-.26, .02), (.26, .02), (0, .44), (0, -.42)):                  # the five small shields of Portugal
        prism(m, [(-.63 + y - .085, 27.36 + z + .12), (-.63 + y - .07, 27.36 + z - .05), (-.63 + y, 27.36 + z - .13), (-.63 + y + .07, 27.36 + z - .05), (-.63 + y + .085, 27.36 + z + .12)], .3, .42, LOW, .03, (.62, .61, .58))
    shield_cross(m, .63, 27.33)
    # crown: a flared ring seen from below, black inside, leaves standing on it, arches close over them
    c = (.26, 0, 0); g = Mesh(); lathe(g, [(0, 28.80), (.50, 28.78), (.62, 28.56)], (0, 0, 0), LOW, 22, (.045, .042, .038)); lathe(g, [(.62, 28.56), (.68, 28.55), (.70, 28.60)], (0, 0, 0), LOW, 22, (.9, .88, .85)); lathe(g, [(.70, 28.60), (.65, 28.64), (.66, 28.70)], (0, 0, 0), LOW, 22, (.4, .39, .37)); lathe(g, [(.66, 28.70), (.72, 28.75), (.70, 28.82), (.60, 28.84)], (0, 0, 0), LOW, 22, (.9, .88, .85)); lathe(g, [(.58, 28.83), (.52, 29.1), (.30, 29.36), (0, 29.42)], (0, 0, 0), LOW, 14, (.15, .145, .135))
    for w in np.linspace(-1.65, 1.65, 8): d = (math.cos(w), math.sin(w), 0); leaf(g, V(d) * .62 + (0, 0, 28.80), (0, 0, 1), d, .46, .34, 1.5, 3, .85, .22, .45)
    for w in np.linspace(-1.3, 1.3, 5): d = V((math.cos(w), math.sin(w), 0)); tube(g, [d * q + (0, 0, z) for q, z in ((.58, 28.9), (.64, 29.15), (.50, 29.38), (.22, 29.50), (0, 29.50))], (.05, .06, .055, .045, .04), LOW, 6, True, (.7, .69, .66), up=tuple(np.cross(d, (0, 0, 1))))
    ball(g, (0, 0, 29.58), .11, LOW, 8, 6); box(g, -.03, .03, -.03, .03, 29.66, 29.92, LOW, 0, True); box(g, -.03, .03, -.10, .10, 29.76, 29.82, LOW, 0, True); g.v = [(a * .72, b, z) for a, b, z in g.v]; m.join(g, c)
    # keystone that hangs over the window
    prism(m, [(-.15, 24.0), (.15, 24.0), (.22, 24.7), (.30, 25.0), (-.30, 25.0), (-.22, 24.7)], -.05, .20, LOW, .04, (.6, .59, .56)); [band(m, [(y, 24.02), (y * 1.4, 24.55)], .032, .03, .22) for y in (-.09, 0, .09)]
    for g in (-1, 1): band(m, np.vstack([spin(g * .20, 24.62, .03, .15, 90, g * 1.2, 12), [(g * .10, 24.9)]])[::g], (.03, .055, .05), .12, .28)
    leaf(m, (.22, 0, 24.95), (0, 0, -1), X, .42, .34, 2., 4, .85); return m
def console(w, h, d, mat=LOW):
    """Scroll bracket with three reeds, a leaf over its head and drops below; top at z 0, back at o 0."""
    m = Mesh(); P = curve([(d * .10, -h), (d * .34, -h * .97), (d * .42, -h * .86), (d * .34, -h * .74), (d * .34, -h * .56), (d * .62, -h * .40), (d * .98, -h * .30), (d * 1.04, -h * .15), (d * .86, -h * .02)], 2); wd = np.interp(np.linspace(0, 1, len(P)), (0, .15, .45, .8, 1), (.80, .84, .66, 1, 1)) * w / 2
    sec = [(-1, -.06, .22)] + [(c + e, o, k) for c in (-.66, 0, .66) for e, o, k in ((-.31, 0, .22), (-.16, .055, .85), (.16, .055, .85), (.31, 0, .22))] + [(1, -.06, .22)]; n = len(sec); nr = np.gradient(P, axis=0); nr = np.c_[nr[:, 1], -nr[:, 0]] / np.linalg.norm(nr, axis=1)[:, None]
    m.add([(p[0] + q[0] * o * w * 1.6, y * ww, p[1] + q[1] * o * w * 1.6) for p, q, ww in zip(P, nr, wd) for y, o, _ in sec], [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(P) - 1) for i in range(n - 1)], mat, True, [(k, k * .98, k * .94) for _ in P for *_, k in sec])
    for g in (-1, 1):
        q = len(P); m.add([(p[0], g * ww, p[1]) for p, ww in zip(P, wd)] + [(0, g * ww, p[1]) for p, ww in zip(P, wd)], [[i, i + 1, q + i + 1, q + i][::-g] for i in range(q - 1)], mat, False, (.42, .41, .39))
        for co, cz, r0, y, a in ((d * .72, -h * .18, h * .15, wd[-3], 90), (d * .24, -h * .87, h * .085, wd[1], -90)): tube(m, [(co + p, g * y, cz + z) for p, z in spin(0, 0, r0, r0 * .15, a, 1.4, 9)], np.linspace(r0 * .20, r0 * .12, 13), mat, 5, True, (.85, .84, .8), up=(.01, 1, 0))
    leaf(m, (d * 1.04, 0, -h * .10), (0, 0, -1), (1, 0, 0), h * .50, w * .86, 1.1, 5, .95, -.25)
    for y in (-.26, 0, .26): ball(m, (d * .22, y * w, -h * 1.03), (.035, .035, .05), mat, 6, 5)
    box(m, 0, d * 1.02, -w * .6, w * .6, -h * .02, h * .06, mat, .01, True, (.8, .79, .76)); return m
def drops():
    """Fluted tongue with a bud that hangs from the string course over the side doors."""
    m = Mesh(); box(m, 0, .10, -.17, .17, .92, 1.0, LOW, .01)
    for k in range(4): y = (k - 1.5) * .075; tube(m, [(.05, y, .94), (.09, y * .62, .5), (.11, y * .4, .36)], (.035, .03, .02), LOW, 6)
    prism(m, [(-.07, .34), (.07, .34), (.16, .94), (-.16, .94)], 0, .06, LOW); lathe(m, [(.02, 0), (.05, .03), (.03, .08), (.09, .14), (.12, .2), (.08, .24), (.11, .28), (.11, .34), (0, .35)], (.09, 0, 0), LOW, 8); return m
# ------------------------------------------------------------ parts of the front
RIDGE = [(-.05, 0), (-.035, .03), (-.012, .045), (.02, .045), (.035, .02), (.05, 0)]
def door_leaves(m, w, z0, z1, o, mat=LOW, k=.30, ripples=True):
    """Carved double door: long wavy panels under an over-door with an oval."""
    box(m, o - .08, o, -w, w, z0, z1, mat, 0, False, (.62, .60, .58)); zt = z1 - .72; fr = [(-.045, 0), (-.03, .035), (.0, .045), (.012, .02), (.03, .02), (.045, 0)]; fr = [(d, o + a) for d, a in fr]
    box(m, o, o + .09, -w, w, zt - .07, zt + .07, mat, .02); box(m, o, o + .05, -.045, .045, z0, zt - .07, mat, .015)
    trim(m, [(-w + .12, zt + .15), (w - .12, zt + .15), (w - .12, z1 - .12), (-w + .12, z1 - .12)], fr, mat, True); t = np.arange(16) * math.tau / 16; trim(m, [(.20 * math.cos(a), (zt + z1) / 2 + .13 * math.sin(a)) for a in t], fr, mat, True)
    for g in (-1, 1): trim(m, [(g * .55 + a * g, b) for a, b in ((-.26, (zt + z1) / 2 - .08), (.3, (zt + z1) / 2 - .08), (.3, (zt + z1) / 2 + .08), (-.26, (zt + z1) / 2 + .08))][::g], fr, mat, True)
    for g in (-1, 1):
        a, b = .11, w - .10; wave = lambda z, h, up: [(a + (b - a) * u, z + h * up * (math.sin(u * math.pi) ** 2 * .9 + .35 * math.sin(u * math.pi * 3) ** 2)) for u in np.linspace(0, 1, 11)]
        zs = (z0 + .18, z0 + 1.02, z0 + 1.2, zt - .2)
        # nested ripples: ogee ledges that stand on the panels, three hanging from the top, five rising from the bottom
        for zb, up, num in () if not ripples else ((zt - .42, -1, 3), (z0 + 1.42, 1, 5), (z0 + .42, 1, 3)):
            for i in range(num):
                hw = (b - a) * (.42 - .055 * i); zz = zb + up * i * .085; hump = [((a + b) / 2 + hw * u, zz + (.16 - .012 * i) * (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (.72 - abs(u)) / .46))) * (1 if up > 0 else .55)) for u in (-1, -.72, -.6, -.49, -.38, -.26, .26, .38, .49, .6, .72, 1)]
                trim(m, [(g * y, z) for y, z in hump][::g], [(-.026, o + .002), (-.012, o + .050), (.008, o + .054), (.028, o + .002)], mat, dirt=.75)
        for zz in (zs[2] + (zs[3] - zs[2]) * .52, zs[2] + (zs[3] - zs[2]) * .68):       # rows of small flames in the middle
            for k_ in range(4): y = a + (b - a) * (.23 + .18 * k_); trim(m, [(g * (y + .012 * math.sin(q * 5)), zz + .11 * q) for q in (0, .33, .66, 1)][::-g], [(-.020, o + .002), (0, o + .042), (.020, o + .002)], mat)
        for p, q in ((zs[0], zs[1]), (zs[2], zs[3])):
            for ins in (0, .10): e = [(y + (ins if y < (a + b) / 2 else -ins) * (abs(y - (a + b) / 2) > (b - a) * .49), z) for y, z in wave(p + ins, .10, 1) + wave(q - .12 - ins, .10, 1)[::-1]]; trim(m, [(g * y, z) for y, z in e][::g], fr, mat, True)
def side_bay():
    """Door with hood, apron and window of one side bay; y 0 = its middle."""
    m = Mesh(); a = 1.08; h = 4.25
    trim(m, [(a, -1), (a, h), (-a, h), (-a, -1)], [(-.22, 0), (-.22, .17), (-.15, .19), (-.14, .13), (-.05, .13), (-.04, .10), (0, .09), (0, -.42)], cut=1.2); d = Mesh(); door_leaves(d, a, G - .05, h, -.40); m.join(reads(d, (C, -.5)))
    box(m, -.45, .12, -a, a, -1, G + .04, LOW, .02)
    for g in (-1, 1):
        q = lambda p, r: (min(g * p, g * r), max(g * p, g * r))
        box(m, -.01, .12, *q(1.29, 1.86), -1, 4.62, LOW, .012); box(m, .1, .16, *q(1.38, 1.76), .5, 3.45, LOW, .02); box(m, 0, .19, *q(1.26, 1.92), -1, .30, LOW, .03); box(m, 0, .31, *q(1.27, 1.90), 4.64, 5.02, LOW, .015)
    ledge(m, [(0, -1.86), (.13, -1.86), (.13, 1.86), (0, 1.86)], [(0, 4.52), (.02, 4.53), (.05, 4.60), (.09, 4.62), (.09, 4.67), (0, 4.69)]); box(m, 0, .16, -1.3, 1.3, 4.6, 5.02, LOW)
    cor = [(0, 4.96), (.04, 4.98), (.05, 5.03), (.14, 5.07), (.24, 5.09), (.24, 5.17), (.29, 5.20), (.31, 5.25), (-.3, 5.29)]; ledge(m, [(0, -1.92), (.30, -1.92), (.30, -1.18), (.17, -1.18), (.17, 1.18), (.30, 1.18), (.30, 1.92), (0, 1.92)], cor)
    hood = arc(-2.24, 2.24, 5.22, 1.22, 22); trim(m, hood, [(-.34, .03), (-.34, .36), (-.27, .40), (-.25, .46), (-.13, .49), (-.11, .58)], caps=True); trim(m, hood, [(-.11, .58), (-.03, .61), (0, .62), (.02, .02)], tint=(.50, .49, .46)); prism(m, [(-1.95, 5.2), (1.95, 5.2)] + arc(-1.95, 1.95, 5.2, .98, 14)[::-1][1:-1], 0, .06, LOW)
    for g in (-1, 1): p = hood[0] if g < 0 else hood[-1]; m.add([(.02, p[0], 5.22), (.62, p[0], 5.22), (.36, p[0] - g * .3, 5.18), (.02, p[0] - g * .3, 5.18)], [[0, 1, 2, 3][::g]], LOW)
    trim(m, [(-1.35, 5.42), (1.35, 5.42)] + arc(-1.35, 1.35, 5.42, .58, 12)[::-1][1:-1], [(d, .06 + o * .8) for d, o in RIDGE], closed=True)
    # apron over the door, with the wavy lower edge
    lo = curve([(0.04, 7.30), (.13, 7.26), (.12, 7.14), (.14, 6.98), (.35, 6.80), (.62, 6.74), (.82, 6.86), (1.02, 6.88), (1.17, 6.78), (1.20, 6.64)], 4); hi = [(1.20, 6.42), (1.98, 6.42), (1.98, 6.62), (1.92, 6.66), (1.92, 7.12), (1.72, 7.34), (1.60, 7.62), (1.55, 7.95), (1.55, 8.76)]
    half = [tuple(p) for p in lo] + hi
    for g in (-1, 1): prism(m, [(g * y, z) for y, z in ([(0, 8.76), (0, 7.31)] + half)][::g], 0, .075, LOW)
    trim(m, both([tuple(p) for p in lo]), [(0, .0), (0, .11), (.05, .11), (.07, .075)]); [trim(m, [(g * y, z) for y, z in [(1.9, 6.68), (1.9, 7.12), (1.70, 7.34), (1.58, 7.62), (1.53, 7.95), (1.53, 8.76)]][::g], [(0, .075), (0, .11), (.05, .11), (.06, .075)] if g > 0 else [(0, .075), (0, .11), (.05, .11), (.06, .075)]) for g in (-1, 1)]
    for g in (-1, 1):
        [box(m, .07, .15, g * (1.27 + k * .105) - .035, g * (1.27 + k * .105) + .035, 6.42, 6.52, LOW) for k in range(7)]; y = sorted((g * 1.19, g * 2.0)); box(m, 0, .16, *y, 6.53, 6.64, LOW, .02); m.join(drops(), (.075, g * 1.05, 7.74))
    trim(m, [(-.62, 7.42), (.62, 7.42), (.62, 8.62), (-.62, 8.62)], [(-.012, .076), (-.01, .082), (.01, .082), (.012, .076)], closed=True)
    # window: apron, sill, architrave, side strips, broken pediment
    f = [(1.62, 9.22), (1.60, 9.30), (1.42, 9.42), (1.28, 9.62), (1.22, 9.92), (1.22, 10.05)]; prism(m, [(-y, z) for y, z in f] [:1] + f[:1] + f[1:] + [(-y, z) for y, z in f[::-1]][:-1], 0, .07, LOW); ledge(m, [(0, -1.22), (.06, -1.22), (.06, 1.22), (0, 1.22)], [(0, 9.97), (.03, 10.0), (.07, 10.05), (.09, 10.12), (.06, 10.17), (-.2, 10.18)])
    for r, d in ((.17, .10), (.075, .13)): t = np.arange(14) * math.tau / 14; trim(m, [(r * math.cos(w), 9.66 + r * math.sin(w)) for w in t], [(-.03, .07), (0, d), (.03, .075)], closed=True)
    [trim(m, [(g * .30, 9.40), (g * 1.05, 9.40), (g * 1.05, 9.90), (g * .30, 9.90)][::g], [(-.012, .07), (0, .085), (.012, .07)], closed=True) for g in (-1, 1)]
    a = .82; z0, z1 = 10.17, 13.43; trim(m, [(a, z0), (a, z1), (-a, z1), (-a, z0)], [(-.16, 0), (-.16, .10), (-.11, .12), (-.10, .08), (0, .07), (0, -.24)]); leaded(m, a, z0, z1, -.20, 3, 5)
    for g in (-1, 1):
        q = lambda p, r: (min(g * p, g * r), max(g * p, g * r)); box(m, 0, .08, *q(.96, 1.16), 10.17, 13.52, LOW, .01); box(m, 0, .15, *q(.93, 1.19), 12.62, 12.72, LOW, .02); box(m, 0, .13, *q(.95, 1.17), 12.72, 13.5, LOW, .015); [box(m, .13, .145, *q(.985 + k * .055, 1.02 + k * .055), 12.8, 13.35, LOW) for k in range(3)]
        box(m, 0, .20, *q(.80, 1.18), 13.62, 14.2, LOW, .015)
    ledge(m, [(0, -1.2), (.10, -1.2), (.10, 1.2), (0, 1.2)], [(0, 13.48), (.03, 13.52), (.07, 13.58), (.07, 13.63), (0, 13.65)]); prism(m, [(-1.1, 13.55), (1.1, 13.55), (1.1, 14.15), (0, 14.80), (-1.1, 14.15)], 0, .07, LOW)
    lam = curve([(0, 13.98), (.14, 13.92), (.24, 13.78), (.36, 13.80), (.44, 13.70), (.62, 13.70)], 4); trim(m, both([tuple(p) for p in lam]), [(-.03, .07), (-.02, .12), (.02, .12), (.03, .07)]); ball(m, (.09, 0, 13.92), (.05, .11, .10), LOW, 8, 6); ball(m, (.08, 0, 14.35), (.05, .14, .09), LOW, 8, 6); trim(m, [(-.62, 13.74), (-.62, 14.1), (-.4, 14.22), (-.2, 14.3), (.2, 14.3), (.4, 14.22), (.62, 14.1), (.62, 13.74)], [(-.02, .07), (0, .1), (.02, .07)])
    pc = [(0, 14.14), (.03, 14.16), (.05, 14.22), (.16, 14.27), (.24, 14.29), (.24, 14.36), (.28, 14.40), (-.1, 14.44)]
    for g in (-1, 1): ledge(m, [(0, -1.24), (.18, -1.24), (.18, -.72), (0, -.72)] if g < 0 else [(0, .72), (.18, .72), (.18, 1.24), (0, 1.24)], pc)
    trim(m, [(-1.56, 14.38), (0, 15.10), (1.56, 14.38)], [(-.24, .05), (-.24, .30), (-.18, .34), (-.16, .42), (-.05, .45), (0, .46), (.02, 0)], caps=True); return m
def leaded(m, a, z0, z1, o, nx, nz, mat=LOW):
    """Dark old panes, each a touch out of true, in iron bars."""
    ys, zs = np.linspace(-a, a, nx + 1), np.linspace(z0, z1, nz + 1)
    for p, q in zip(ys, ys[1:]):
        for r, s in zip(zs, zs[1:]): t, u = R.gauss(0, .006), R.gauss(0, .006); k = R.uniform(.75, 1.2); g = Mesh(); g.add([(o + t * i + u * j, y, z) for y, z, i, j in ((p, r, -1, -1), (q, r, 1, -1), (q, s, 1, 1), (p, s, -1, 1))], [[0, 1, 2, 3]], mat, tint=(k, k, k)); m.join(reads(g, (C - S, 10.7 - z0 * .55), (.5, .55)))
    [box(m, o, o + .025, y - .012, y + .012, z0, z1, 'iron') for y in ys[1:-1]]; [box(m, o, o + .03, -a, a, z - .012, z + .012, 'iron') for z in zs[1:-1]]
def middle_window(m):
    """Window over the balcony between two columns, under a curved pediment (y 0 = axis)."""
    a = .97; z0, z1 = 9.25, 14.03; trim(m, [(a, z0), (a, z1), (-a, z1), (-a, z0)], [(-.20, 0), (-.20, .16), (-.14, .18), (-.13, .13), (-.04, .13), (-.03, .10), (0, .10), (0, -.24)]); leaded(m, a, z0, z1, -.2, 4, 7)
    for g in (-1, 1):
        q = lambda p, r: (min(g * p, g * r), max(g * p, g * r)); y = g * 1.46
        box(m, 0, .14, *q(1.16, 1.80), 9.2, 14.4, LOW, .012); box(m, .02, .66, *q(1.20, 1.72), 9.2, 9.75, LOW, .02); e = [(1.8, 9.22), (2.42, 9.22), (2.32, 9.8), (2.12, 10.5), (2.02, 11.2), (2.02, 14.1), (1.8, 14.1)]; prism(m, [(g * p, r) for p, r in e][::g], 0, .08, LOW, .01); trim(m, [(g * p, r) for p, r in curve([(2.3, 9.5), (2.05, 10.5), (1.95, 11.2), (1.95, 12.6), (1.95, 13.7)], 4)][::g], [(d * .9, .08 + o) for d, o in RIDGE]); box(m, .08, .15, *q(1.84, 2.06), 13.7, 14.0, LOW, .02); box(m, .08, .13, *q(1.86, 2.0), 13.0, 13.12, LOW, .02)
        shaft(m, .40, y, 9.75, 13.78, .215); box(m, 0, .70, *q(1.18, 1.74), 14.42, 14.86, LOW, .015); box(m, 0, .20, *q(1.72, 2.12), 14.1, 14.86, LOW, .02)
    ledge(m, [(0, -1.2), (.13, -1.2), (.13, 1.2), (0, 1.2)], [(0, 14.28), (.03, 14.3), (.06, 14.38), (.06, 14.43), (0, 14.45)]); box(m, 0, .13, -1.2, 1.2, 14.2, 14.86, LOW)
    ledge(m, [(0, -2.12), (.20, -2.12), (.20, -1.76), (.70, -1.76), (.70, -1.16), (.13, -1.16), (.13, 1.16), (.70, 1.16), (.70, 1.76), (.20, 1.76), (.20, 2.12), (0, 2.12)], [(0, 14.82), (.03, 14.84), (.04, 14.90), (.12, 14.95), (.20, 14.97), (.20, 15.04), (.25, 15.08), (.26, 15.12), (-.3, 15.15)])
    trim(m, arc(-2.05, 2.05, 15.10, 1.18, 20), [(-.34, .03), (-.34, .66), (-.27, .70), (-.25, .78), (-.12, .82), (-.10, .90), (-.02, .93), (0, .94), (.02, .02)], caps=True); prism(m, [(-1.8, 15.1), (1.8, 15.1)] + arc(-1.8, 1.8, 15.1, .98, 14)[::-1][1:-1], 0, .10, LOW)
    k = Mesh(); prism(k, [(-.18, 15.1), (.18, 15.1), (.24, 15.6), (.16, 15.85), (-.16, 15.85), (-.24, 15.6)], .05, .42, LOW, .06, (.7, .69, .66)); [band(k, np.vstack([spin(g * .16, 15.70, .03, .13, 90, g * 1.2, 12), [(g * .04, 15.9)]])[::g], (.025, .05, .05), .1, .46) for g in (-1, 1)]; leaf(k, (.42, 0, 15.62), (0, 0, -1), (1, 0, 0), .42, .30, 1.4, 4)
    for g in (-1, 1): [leaf(k, (.10, g * .15, 15.18), (0, g * math.cos(w), math.sin(w)), (1, 0, 0), h, .34, 1.8, 4) for w, h in ((.05, 1.0), (.5, .62), (.9, .45))]
    carved(m, k)
def shaft(m, o, y, z0, z1, r, n=28):
    """Column with base; stone read from the strip beside the front."""
    h = z1 - z0; q = [(1.28, 0), (1.36, .05), (1.28, .12), (1.12, .15), (1.10, .21), (1.20, .26), (1.18, .33), (1.03, .37)]; P = [(r * a, z0 + r * b) for a, b in q] + [(r * k, z0 + r * .4 + (h - r * .4) * t) for t, k in ((0, 1), (.33, .995), (.6, .96), (.85, .905), (.97, .87))] + [(r * .93, z1 - .03), (r * .93, z1)]
    v, uv = [], []
    for a, z in P:
        for i in range(n + 1): w = i * math.tau / n + math.pi; v.append((o + a * math.cos(w), y + a * math.sin(w), z)); uv.append((25.4 + i / n * 2.7, z if z < 8 else z - 9.4))
    uv = [((a - low.y0) / (low.y1 - low.y0), (b - low.z0) / (low.z1 - low.z0)) for a, b in uv]; k = n + 1; m.add(v, [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(len(P) - 1) for i in range(n)], LOW, True, uv=uv)
OPEN = [(1.70, -1)] + [tuple(p) for p in curve([(1.70, 6.88), (1.64, 7.0), (1.50, 7.08), (1.38, 7.22), (1.28, 7.42), (1.12, 7.58)], 3)] + [(1.0, 7.62)] + [tuple(p) for p in curve([(1.0, 7.70), (.70, 7.80), (.35, 7.86), (0, 7.88)], 2)]                  # right half of the portal opening, from the ground to the top
def portal(m):
    """Doorway with columns and the balcony; one half, mirrored."""
    h = Mesh(); o0 = .45
    path = [(y, z) for y, z in OPEN] + [(-y, z) for y, z in OPEN[::-1][1:]]; full = Mesh(); trim(full, path, [(-.34, o0), (-.34, .62), (-.27, .66), (-.22, .66), (-.20, .58), (-.10, .58), (-.08, .52), (0, .50), (0, -.45)], cut=0, tint=(.94, .935, .92), dirt=.75)
    h.add([(o0, y, z) for y, z in [(1.96, -1), (1.96, 8.95), (0, 8.95)] + OPEN[::-1]], [list(range(3 + len(OPEN)))], LOW)
    pier = [(o0 - .02, 1.93), (.90, 1.93), (.90, 3.06), (0, 3.84)]; z = 1.02; k = 0
    while z < 7.40:             # rusticated courses, an impost band half way up
        if abs(z - 5.12) < .2: ledge(h, pier, [(0, z), (.05, z + .02), (.05, z + .10), (.10, z + .14), (.10, z + .22), (.12, z + .25), (.12, z + .30), (0, z + .33)], cut=2, tint=(.92, .91, .89), dirt=.7); z += .33; continue
        t = min(.455, 7.42 - z); ledge(h, pier, [(-.025, z), (-.025, z + .012), (0, z + .028), (0, z + t - .016), (-.025, z + t)], cut=2, tint=tuple(V((1, .99, .97)) * (.97, .86, .93, .82, .95)[k * 3 % 5]), dirt=.95); z += t; k += 1
    ledge(h, pier, [(.08, -1), (.08, .22), (.05, .26), (.05, .84), (.08, .88), (.12, .92), (.12, .99), (0, 1.02)], cut=2)
    for a, b, o in ((3.80, 4.16, .10), (4.16, 4.52, .05)): box(h, -.01, o, a, b, -1, 8.75, LOW, .01)
    # flat pilaster on the slanting face
    c = V((.45, 3.45)); t = V((-.90, .78)) / math.hypot(.9, .78); nn = V((t[1], -t[0])); fr = lambda q, w0, w1, z0, z1, d0, d1: (lambda P: q.add([(*(c + t * w + nn * d), z) for d in (d0, d1) for w, z in ((w0, z0), (w1, z0), (w1, z1), (w0, z1))], [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], LOW))(0)
    q = Mesh(); fr(q, -.36, .36, 1.25, 6.62, -.02, .07); at_strip(q, 3.45, 0, 4.); h.join(q); fr(h, -.42, .42, 1.0, 1.14, -.02, .13); fr(h, -.39, .39, 1.14, 1.27, -.02, .10)
    g = capital(.36, .84, .38); p = c + nn * .05; [carved(m, g, (p[0], C + k * p[1], 6.60, k * math.atan2(nn[1], nn[0])), dark=.72, name='church_capital_flat') for k in (-1, 1)]
    # column on its pedestal
    y, o = 2.43, 1.32; ledge(h, [(.8, y - .50), (o + .50, y - .50), (o + .50, y + .50), (.8, y + .50)], [(.06, -1), (.06, .20), (0, .26), (0, .80), (.04, .84), (.07, .90), (.07, .97), (-.5, .98)]); box(h, .8, o + .49, y - .49, y + .49, .97, 1.06, LOW, .01); shaft(h, o, y, 1.05, 6.60, .365)
    # entablature that breaks forward over column and pilaster
    e = [(o0, 1.99), (1.70, 1.99), (1.70, 2.87), (.98, 2.87), (.98, 3.10), (.13, 3.86), (.13, 4.22), (.0, 4.22)]
    ledge(h, e, [(-.02, 7.40), (0, 7.42), (0, 7.54), (.025, 7.55), (.025, 7.68), (.05, 7.70), (.08, 7.78), (.08, 7.83), (0, 7.85), (0, 8.42), (.03, 8.44), (.05, 8.52), (.14, 8.60), (.20, 8.64), (.20, 8.72), (.24, 8.76), (.26, 8.84), (-.2, 8.86)], cut=2, tint=(.96, .955, .94), dirt=.75)
    for k in range(5): q = 1.99 + .11 + k * .165; box(h, 1.69, 1.735, q - .05, q + .05, 7.93, 8.40, LOW, .02); box(h, 1.69, 1.73, q - .045, q + .045, 7.52, 7.60, LOW, .01)
    a, b = V(e[4]), V(e[5]); u = (b - a) / np.linalg.norm(b - a); v = V((u[1], -u[0]))
    for k in range(6): q = a + u * (.13 + k * .175); h.add([(*(q + u * w + v * d), z) for d in (0, .045) for w, z in ((-.05, 7.93), (.05, 7.93), (.05, 8.40), (-.05, 8.40))], [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], LOW)
    # balcony: straight in front, then a hollow sweep back to the wall
    k_ = .5; hollow = lambda t, d=0.: V((1.62 - 1.36 * (k_ * math.sin(t * math.pi / 2) + (1 - k_) * t) - d * .65, 3.36 + 1.16 * (1 - k_ * math.cos(t * math.pi / 2) - (1 - k_) * (1 - t)) - d * .76)); sweep = [tuple(hollow(t)) for t in np.linspace(0, 1, 9)]; edge = [(2.0, 0.), (2.0, 3.28), (1.62, 3.28)] + sweep[1:] + [(0, 4.52)]
    n = len(edge); h.add([(o, y, 8.84) for o, y in [(0, 0)] + edge], [list(range(n + 1))[::-1]], LOW); h.add([(o, y, 9.26) for o, y in [(0, 0)] + edge], [list(range(n + 1))], LOW)
    ledge(h, edge, [(-.12, 8.84), (-.10, 8.90), (-.02, 8.95), (0, 9.0), (0, 9.17), (.03, 9.20), (.03, 9.25), (-.3, 9.265)], cut=1)
    rail = lambda pr: ledge(h, edge[:-1], pr, cut=1); rail([(-.26, 9.26), (-.03, 9.26), (-.03, 9.40), (-.06, 9.43), (-.24, 9.43), (-.27, 9.40), (-.27, 9.26)]); rail([(-.24, 9.96), (-.07, 9.96), (-.04, 9.99), (0, 10.02), (.02, 10.10), (0, 10.15), (-.29, 10.15), (-.31, 10.10), (-.27, 9.99), (-.24, 9.96)])
    bal = lambda o, y: lathe(h, [(.10, 0), (.10, .06), (.055, .08), (.06, .11), (.115, .19), (.105, .26), (.055, .39), (.048, .43), (.075, .455), (.095, .48), (.095, .55)], (o, y, 9.42), LOW, 8)
    for q in np.linspace(.36, 2.02, 8): bal(1.85, q)
    for q in (2.70, 2.93): bal(1.85, q)
    for a, b in ((-.17, .17), (2.19, 2.53), (3.06, 3.24)): box(h, 1.74, 1.985, max(0, a), b, 9.42, 9.98, LOW, .012, True)
    box(h, 1.5, 1.70, 3.08, 3.36, 9.42, 9.98, LOW, .012, True); [bal(*hollow(t, .15)) for t in np.linspace(.12, .90, 6)]
    box(h, .0, .33, 4.27, 4.56, 9.26, 10.165, LOW, .015, True)
    # lintel, wooden fanlight, scrolls beside the arch
    ledge(full, [(0, -1.72), (.40, -1.72), (.40, 1.72), (0, 1.72)], [(-.5, 4.90), (0, 4.90), (0, 5.02), (.02, 5.04), (.02, 5.14), (.0, 5.16), (.0, 5.34), (.05, 5.38), (.12, 5.42), (.12, 5.47), (.15, 5.50), (-.7, 5.56)], tint=(.90, .89, .87), dirt=.75); wd = Mesh(); box(wd, -.42, -.30, -1.75, 1.75, 5.4, 8.0, LOW, 0)
    fr = [(-.05, -.30), (-.03, -.25), (0, -.24), (.02, -.27), (.05, -.30)]
    for g in (-1, 1): [trim(wd, [(g * a, b) for a, b in [(.10 + i, 5.62 + i), (1.58 - i, 5.62 + i), (1.58 - i, 6.85 - i * .5), (1.32 - i, 7.10 - i), (1.05 - i, 7.42 - i), (.45, 7.66 - i), (.10 + i, 7.70 - i)]][::g], fr, closed=True) for i in (0, .13, .3)]
    box(wd, -.30, -.22, -.05, .05, 5.5, 7.9, LOW, .02); wd.t = [(.42, .42, .42)] * len(wd.v); full.join(reads(wd, (C, -5.), (.65, 1.)))
    s = Mesh(); [leaf(s, (.50, 1.57 + .20 * math.cos(w), 8.16 + .20 * math.sin(w)), (0, math.cos(w + .85), math.sin(w + .85)), (1, 0, 0), l, .34, 1.6, 4, .95, .14, .45) for w, l in ((-1.0, .30), (-.3, .36), (.35, .42), (1.0, .44), (1.7, .40), (2.4, .32))]; band(s, np.vstack([spin(1.55, 8.16, .04, .25, 200, 1.3, 12), curve([(1.74, 8.0), (1.87, 7.8), (1.91, 7.40)], 4)]), (.04, .085, .06), .15, .60, .9); ball(s, (.62, 1.55, 8.16), .07, LOW, 8, 6); carved(h, s, dark=.72)
    half2(m, h); m.join(full, (0, C, 0)); carved(m, console(.50, .98, .82), (.55, C, 8.84), dark=.72)
    col, small, br = capital(.34, .84), capital(.19, .64, lobes=(3, 3)), console(.36, 1.02, .30)
    for g in (-1, 1):
        carved(m, col, (1.32, C + g * 2.43, 6.59), dark=.72, name='church_capital'); carved(m, small, (.40, C + g * 1.46, 13.77), dark=.85, name='church_capital_small')
        for k in (-1, 1): carved(m, br, (.12, C + k * S + g * 1.57, 4.60), dark=.66, name='church_bracket')
    s = Mesh(); dish(s, 0, 5.36, [(.27, .43, .38, .15), (.26, .42, .50, .5), (.23, .38, .55, .95), (.19, .33, .51, .30), (.12, .22, .53, .38), (.004, .01, .54, .4)], 0, 20)
    for g in (-1, 1): band(s, np.vstack([spin(g * .34, 5.70, .03, .13, 90, -g * 1.3, 12), curve([(g * .22, 5.62), (g * .29, 5.40), (g * .24, 5.18), (g * .30, 5.02)], 4)[1:], spin(g * .37, 4.99, .08, .02, 180 if g > 0 else 0, g * 1.1, 10)])[::-g], (.03, .055, .05, .045, .02), .14, .56, .95); [leaf(s, (.50, g * y, z), (0, g * math.cos(w), math.sin(w)), (1, 0, 0), l, .2, 1.7, 3, .85) for y, z, w, l in ((.05, 5.70, 1.2, .26), (.10, 5.02, -1.0, .24), (.20, 5.1, -.4, .24))]
    leaf(s, (.53, 0, 5.72), (0, 0, 1), (1, 0, 0), .30, .24, 1.9, 4, .95); leaf(s, (.53, 0, 5.24), (0, 0, 1), (1, 0, 0), .30, .17, 1.5, 4, 1.); leaf(s, (.53, 0, 5.28), (0, 0, -1), (1, 0, 0), .22, .15, 1.5, 3, 1.)
    for g in (-1, 1): band(s, np.vstack([spin(g * .085, 5.50, .02, .055, 90, -g * 1.2, 9), [(g * .13, 5.36)], spin(g * .085, 5.22, .055, .02, 0 if g > 0 else 180, -g * 1.1, 9)])[::-g], .022, .06, .58)
    s.v = [(a, b * .84, 5.36 + (c - 5.36) * .92) for a, b, c in s.v]; carved(m, s, (0, C, 0), dark=.56)
def at_strip(g, yc, zc, z):
    """Let a loose piece read the plain stone beside the front, round height z."""
    v = V(g.v); u = np.c_[(26.8 + (v[:, 1] - yc) * .655 - v[:, 0] * .756 - low.y0) / (low.y1 - low.y0), (v[:, 2] - zc + (z - 7.) + 3. - low.z0) / (low.z1 - low.z0)]; g.uv = {i: [tuple(u[a]) for a in q] for i, q in enumerate(g.f)}
# ------------------------------------------------------------ upper body
OUT = [(11.18, 19.0), (11.18, 20.0), (11.02, 20.1), (10.98, 20.75), (10.80, 21.25), (10.45, 21.62), (10.05, 21.76), (9.72, 21.72), (9.72, 21.98), (9.30, 22.06), (8.90, 22.24), (8.50, 22.52), (8.15, 22.90), (7.90, 23.35), (7.72, 23.9), (7.61, 24.6), (7.55, 25.4), (7.53, 26.1), (7.53, 27.05), (4.95, 27.05), (0, GAB - .06)]
def upper(m):
    a, b = 2.2, 1.9; T = TOP; oval = lambda k, n=24: [((a + k) * math.sin(w), W0 + (b + k) * math.cos(w)) for w in np.linspace(0, math.pi, n + 1)]; h = Mesh()
    h.add([(0, y, z) for y, z in [(0, 19.0)] + OUT + oval(0)], [list(range(1 + len(OUT) + 25))], T); e = OUT[:-1]
    h.add([(o, y, z) for o in (0, -1.25) for y, z in OUT], [[i, len(OUT) + i, len(OUT) + i + 1, i + 1] for i in range(len(OUT) - 1)], T)
    h.add([(-1.25, y, z) for y, z in [(0, 19.0)] + OUT], [list(range(1 + len(OUT)))[::-1]], T)
    r = lambda k=1., o=0.: [(d * k, o + q * k) for d, q in RIDGE]; rr = [(-.055, 0), (-.055, .05), (-.02, .06), (0, .03), (.035, .03), (.05, 0)]
    # moulded edge along the hollow side, big scroll at its foot
    ed = [(9.62, 21.90), (9.22, 21.98), (8.82, 22.15), (8.42, 22.44), (8.06, 22.84), (7.80, 23.3), (7.62, 23.86), (7.51, 24.6), (7.45, 25.4), (7.43, 26.05)]
    for d, k in ((0, 1.), (.30, .8)): trim(h, inset([(12, 21.9)] + ed + [(7.43, 27)], d)[1:-1] if d else ed, rr if d == 0 else r(.9), T)
    foot = curve([(10.86, 19.95), (10.86, 20.72), (10.70, 21.14), (10.40, 21.46), (10.05, 21.60), (9.65, 21.52), (9.30, 21.28)], 4); trim(h, foot, [(0, 0), (0, .07), (.06, .09), (.14, .07), (.17, .02)], T); trim(h, inset(foot, .30)[1:-1], r(.8), T)
    sp = spin(9.52, 21.02, .50, .07, 100, 1.75, 18); tube(h, [(.05, y, z) for y, z in sp], np.linspace(.075, .05, len(sp)), T, 7, True, flat=1, up=(1, .01, 0)); ball(h, (.07, 9.52, 21.02), (.08, .10, .10), T, 8, 6)
    # side panel: outer frame, inner frame
    o1 = [(8.72, 20.30), (5.02, 20.30), (5.02, 25.12), (5.32, 25.52), (6.62, 25.52), (6.92, 25.12), (7.02, 24.3), (7.24, 23.4), (7.62, 22.66), (8.16, 22.10), (8.80, 21.72)]; trim(h, o1[::-1], rr, T)
    o2 = [(8.55, 20.72), (5.42, 20.72), (5.42, 25.12), (6.45, 25.12), (6.54, 24.3), (6.78, 23.3), (7.2, 22.4), (7.8, 21.76), (8.42, 21.34)]; trim(h, o2[::-1], r(.75), T)
    # flat pilasters with pendants, base block below
    box(h, -.01, .10, 3.50, 4.42, 19.0, 26.1, T, .012); box(h, -.01, .05, 4.42, 4.84, 19.0, 26.1, T, .01); box(h, .09, .115, 3.62, 3.68, 19.9, 25.2, T); box(h, .09, .115, 4.24, 4.30, 19.9, 25.2, T)
    g = Mesh()
    for y, w, o in ((3.96, .32, .09), (4.63, .17, .04)):        # one piece: three blocks, a pointed plaque with two scrolls and a leaf, a V moulding under it
        for k in (-1, 0, 1): box(g, o, o + .08, y + (k * .68 - .25) * w, y + (k * .68 + .25) * w, 25.93, 26.07, LOW, .01)
        prism(g, [(y, 25.0), (y + w, 25.62), (y + w, 25.89), (y - w, 25.89), (y - w, 25.62)], o, o + .05, LOW, .02, (.72, .71, .68)); leaf(g, (o + .05, y, 25.66), (0, 0, -1), (1, 0, 0), .60, w * 1.05, .9, 4)
        for k in (-1, 1): band(g, spin(y + k * w * .50, 25.73, w * .34, w * .07, 90, k * 1.2, 10), w * .10, .03, o + .08); leaf(g, (o + .05, y + k * w * .55, 25.64), V((0, -k * .42, -.9)), (1, 0, 0), .34, w * .55, .8, 3)
        trim(h, [(y - w * .97, 25.45 - w * .8), (y, 24.98 - w * .8), (y + w * .97, 25.45 - w * .8)], [(d * .9, o + q) for d, q in RIDGE], T)
    carved(h, g, mat=T)
    ledge(h, [(0, 0), (0, 3.5), (.10, 3.5), (.10, 4.42), (.05, 4.42), (.05, 4.84), (0, 4.84), (0, 11.05)], [(.03, 19.0), (.03, 19.78), (.01, 19.82), (0, 19.86)], T)
    # white field round the window
    f = [(2.35, 20.28), (3.0, 20.28), (3.02, 20.42), (3.22, 20.62), (3.22, 25.1), (3.05, 25.42), (2.70, 25.52), (2.35, 25.40), (1.85, 25.02), (1.45, 24.78), (1.05, 24.66), (.75, 24.62)]; trim(h, f, rr, T); trim(h, [(y, z) for y, z in oval(.72, 24)[2:-5]], r(.8), T)
    # entablature: level at the sides, sinking to the arms in the middle
    top1 = curve([(.45, 24.95), (.95, 25.12), (1.45, 25.45), (1.9, 25.86), (2.3, 26.08), (2.75, 26.12)], 4); lip = [(0, 0), (0, .05), (.05, .08), (.10, .08), (.13, 0)]; trim(h, [tuple(p) for p in top1] + [(3.44, 26.12)], lip, T)
    W = [(0, 2.6), (0, 3.44), (.12, 3.44), (.12, 4.48), (.06, 4.48), (.06, 4.90), (0, 4.90), (0, 7.53), (-1.25, 7.53)]; ledge(h, [(0, 3.4)] + W[1:], [(0, 26.10), (.05, 26.12), (.08, 26.18), (.08, 26.23), (0, 26.25)], T)
    cp = [(0, 26.55), (.04, 26.57), (.05, 26.64), (.14, 26.72), (.20, 26.74), (.20, 26.78), (.42, 26.82), (.42, 26.93), (.47, 26.96), (.55, 27.05), (.55, 27.10), (-.6, 27.16)]; ledge(h, W, cp, T)
    dip = curve([(.90, 25.72), (1.15, 25.80), (1.45, 26.02), (1.75, 26.40), (2.05, 26.80), (2.35, 27.04), (2.62, 27.10)], 4); trim(h, dip, [(z - 27.10, o) for o, z in cp[:-1]] + [(.03, 0)], T)
    half2(m, h); full = Mesh()
    trim(full, [(-5.05, 27.10), (0, GAB), (5.05, 27.10)], [(-.62, 0), (-.62, .08), (-.52, .12), (-.46, .16), (-.45, .20), (-.32, .22), (-.32, .44), (-.18, .47), (-.14, .50), (-.03, .57), (0, .57), (.04, -1.25)], T, cut=1.2)
    # window frame and panes
    ov = [(y, z) for y, z in oval(0)] + [(-y, z) for y, z in oval(0)[::-1][1:-1]]; ov = ov[::-1]; trim(full, ov, [(-.44, 0), (-.44, .06), (-.38, .10), (-.30, .10), (-.27, .06), (-.14, .06), (-.12, .13), (-.04, .13), (0, .08), (0, -.30)], T, True, tint=(.98, .97, .95))
    p = 4.4 / 12; rnd = np.random.default_rng(4)          # panes counted in photo 55: 12 across, each one flat tone; they read one point of the painted glass, the tone is their tint
    for i in range(-6, 6):
        for j in range(-6, 6):
            y0, z0 = i * p, W0 + j * p; near = lambda a_: min(abs(a_), abs(a_ + p)) if a_ * (a_ + p) > 0 else 0.
            if (near(y0) / 2.25) ** 2 + (near(z0 - W0) / 1.95) ** 2 > 1: continue
            k = rnd.choice((.22, .36, .55, .72, .84, .96, 1.), p=(.05, .08, .13, .24, .24, .16, .10)) * rnd.uniform(.95, 1.); a_, b_ = rnd.normal(0, .004, 2); g = Mesh(); g.add([(-.26 + a_ * u + b_ * v, y0 + p * u, z0 + p * v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], [[0, 1, 2, 3]], T, tint=(k, k, k * (1.02 if k > .5 else .97))); g.uv = {0: [((C - top.y0 + .1 * u) / (top.y1 - top.y0), (W0 - top.z0 + .1 * v) / (top.z1 - top.z0)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]}; full.join(g)
    for i in range(-5, 6): y = i * p; q = b * math.sqrt(max(0, 1 - (y / a) ** 2)); box(full, -.27, -.225, y - .015, y + .015, W0 - q, W0 + q, 'iron')
    for i in range(-5, 6): z = i * p; q = a * math.sqrt(max(0, 1 - (z / b) ** 2)) if abs(z) < b else 0; q and box(full, -.27, -.23, -q, q, W0 + z - .015, W0 + z + .015, 'iron')
    m.join(full, (0, C, 0)); carved(m, arms(), (.03, C, 0), mat=T, dark=1.35)
def loft4(m, prof, at, mat=TOP, turn=0.):
    """Square stack of (half width, height)."""
    n = 4; q = [(1, -1), (1, 1), (-1, 1), (-1, -1)]; v = [(at[0] + r * a, at[1] + r * b, at[2] + z) for r, z in prof for a, b in q]; m.add(v, [[j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i] for j in range(len(prof) - 1) for i in range(4)], mat); return m
def sides4(m, prof):
    """loft4 with hollow or bellied sides: round upwards, sharp at the four corners."""
    for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)): m.add([(r * (c - s * g), r * (s + c * g), z) for r, z in prof for g in (-1, 1)], [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(len(prof) - 1)], TOP, True)
def roll(m, y, z, r, o0, o1, a0, turns, mat=TOP):
    """Scroll that runs through the depth of the wall: a coil seen on its end."""
    t = np.arange(14) * math.tau / 14; P = [[(o, y + q * math.cos(w), z + q * math.sin(w)) for w in t] for o, q in ((o0, 0.01), (o0, r), (o1 - .02, r), (o1, r * .92), (o1, .01))]; m.add([p for q in P for p in q], [[j * 14 + i, j * 14 + (i + 1) % 14, j * 14 + 14 + (i + 1) % 14, j * 14 + 14 + i] for j in range(4) for i in range(14)], mat)
    s = spin(y, z, r * .9, r * .15, a0, turns, 12); tube(m, [(o1, *p) for p in s], np.linspace(r * .16, r * .10, len(s)), mat, 5, True, up=(1, .01, 0))
def crowning(m):
    """Urns with stone fire, scrolls on the shoulders, pedestal with the iron cross."""
    u = Mesh(); q = (0, 0, 0)                          # all square, as in 55: neck, cushion, bellied body, wide flat cap, hollow neck, small plate
    for p in ([(.29, 0), (.23, .14), (.22, .28), (.27, .40)], [(.35, .40), (.41, .46), (.41, .54), (.33, .62)], [(.24, .62), (.22, .70), (.26, .82), (.36, 1.00), (.45, 1.22), (.49, 1.44), (.47, 1.62), (.39, 1.76), (.33, 1.84), (.33, 1.93)], [(.37, 2.20), (.27, 2.34), (.24, 2.53), (.29, 2.72)]): sides4(u, p)
    loft4(u, [(.27, .40), (.35, .40)], q); loft4(u, [(.33, .62), (.24, .62)], q); loft4(u, [(.33, 1.93), (.62, 1.98), (.67, 2.02), (.67, 2.13), (.37, 2.20)], q); loft4(u, [(.29, 2.72), (.41, 2.76), (.41, 2.87), (.20, 2.92)], q); fl = flame(); fl.v = [(a * 1.08, b * 1.08, c * 1.10) for a, b, c in fl.v]
    ped = Mesh(); loft4(ped, [(.72, 0), (.72, .82), (.70, .86), (.56, .92), (.42, 2.00), (.46, 2.05), (.46, 2.14), (.38, 2.18)], (0, 0, 0))
    for g in (-1, 1):
        for y, z in ((11.66, 21.30), (4.05, 28.12)):
            m.join(u, (-.35, C + g * y, z)); carved(m, fl, (-.35, C + g * y, z + 2.90), False, TOP, 1.1, 'church_flame')
        m.join(ped, (-.35, C + g * 11.66, 19.12)); loft4(m, [(.42, -.75), (.42, .26), (.34, .33), (.30, .36)], (-.35, C + g * 4.05, 27.76))
    s = Mesh(); arcb = curve([(5.60, 28.66), (5.66, 28.94), (5.95, 29.16), (6.40, 29.16), (6.86, 28.94), (7.16, 28.56), (7.22, 28.18), (7.08, 27.94)], 4); body = [(5.95, 27.1), (7.02, 27.1), (6.94, 27.45), (6.88, 27.8), (6.98, 28.15)] + [tuple(p) for p in inset(arcb, .14)[1:-1]][::-1][3:] + [(5.90, 28.62), (6.12, 28.35), (6.20, 27.9), (6.10, 27.4)]; prism(s, body, -.85, .02, TOP); s.add([(-.85, y, z) for y, z in body], [list(range(len(body)))[::-1]], TOP); trim(s, arcb, [(-.2, .02), (-.17, .08), (-.05, .10), (0, .08), (0, -.9), (-.2, -.9)], TOP); roll(s, 5.78, 28.72, .20, -.9, .11, 100, 1.4); roll(s, 6.98, 28.10, .21, -.9, .11, -30, -1.4); trim(s, inset(arcb, -.30)[4:-6], [(-.02, .02), (0, .05), (.02, .02)], TOP)
    roll(s, 7.90, 27.40, .24, -1.1, .54, 90, -1.3); roll(s, 5.02, 27.34, .19, -.8, .45, 90, 1.3); box(s, -1.1, .50, 7.6, 7.95, 27.08, 27.2, TOP, .02)
    # pedestal
    zt = 33.05; side = [(.36, zt - .34), (.36, zt - .75), (.44, zt - 1.2), (.52, zt - 1.6), (.74, zt - 1.86), (1.0, zt - 1.95), (1.16, zt - 2.15), (1.18, zt - 2.5), (1.55, zt - 2.62), (1.95, zt - 2.95), (2.1, zt - 3.7), (0, zt - 2.9)]; s.add([(o, y, z) for o in (.06, -.85) for y, z in side + [(0, zt - .34)]], [list(range(len(side) + 1))[::-1]] + [[13 + i for i in range(len(side) + 1)]] + [[i, i + 1, 13 + i + 1, 13 + i] for i in range(len(side) - 1)], TOP)
    roll(s, .80, zt - 2.05, .26, -.85, .12, 80, -1.5); roll(s, 1.62, zt - 2.78, .16, -.85, .12, 80, -1.3); roll(s, .46, zt - .62, .12, -.6, .12, 90, -1.2); trim(s, [(.27, zt - 2.0), (.24, zt - 1.2), (.22, zt - .5)][::-1], [(-.02, .06), (0, .085), (.02, .06)], TOP); half2(m, s)
    q = Mesh(); ledge(q, [(-.86, -.40), (.07, -.40), (.07, .40), (-.86, .40)], [(0, zt - .40), (.02, zt - .38), (.05, zt - .30), (.13, zt - .24), (.18, zt - .20), (.18, zt - .10), (.20, zt - .06), (-.3, zt)], TOP); prism(q, [(-.42, zt - .08), (.42, zt - .08)] + arc(-.42, .42, zt - .08, .22, 8)[::-1][1:-1], -.8, .2, TOP, .02); t = np.arange(12) * math.tau / 12; trim(q, [(.13 * math.cos(w), zt - .72 + .15 * math.sin(w)) for w in t], [(-.03, .06), (0, .10), (.03, .06)], TOP, True); ball(q, (.06, 0, zt - .72), (.05, .08, .09), TOP, 8, 6); m.join(q, (0, C, 0))
def iron_cross(m):
    o = -.38; I = 'iron'; X = lambda y, z: (o, C + y, z); zc = 35.82
    for y in (-.06, .06): tube(m, [X(y, 33.05), X(y, 36.45)], .046, I, 5)
    for z in (-.095, .095): tube(m, [X(-.70, zc + z), X(.70, zc + z)], .06, I, 5)
    box(m, o - .02, o + .02, C - .72, C + .72, zc - .085, zc + .085, I, 0, True)
    for a in np.arange(4) * math.pi / 2:
        c, s = math.cos(a), math.sin(a); P = lambda u, v: X(c * u - s * v, zc + s * u + c * v); L = .62 if abs(c) > .5 else .74
        if s < -.5: continue
        for g in (-1, 1): tube(m, [P(L - .05, 0), P(L + .02, g * .16), P(L - .10, g * .25), P(L - .20, g * .16), P(L - .10, g * .10)], .056, I, 5, True); tube(m, [P(L - .05, 0), P(L + .14, g * .09), P(L + .27, 0)], .056, I, 5)
        ball(m, P(L + .27, 0), .095, I, 6, 5); m.add([(o + d, *P(u, v)[1:]) for d in (-.012, .012) for u, v in ((L - .26, -.23), (L + .27, 0), (L - .26, .23))], [[3, 4, 5], [2, 1, 0]], I)
    for a in np.arange(12) * math.tau / 12 + .26: tube(m, [X(.06 * math.cos(a), zc + .06 * math.sin(a)), X(.46 * math.cos(a), zc + .46 * math.sin(a))], (.04, .02), I, 4)
    for g in (-1, 1):
        for z, r in ((33.32, .26), (33.86, .18)): tube(m, [X(g * (.06 + y), z_) for y, z_ in spin(r, z, r, .04, 180, -1.3, 10) if y > -.05], .05, I, 5)
    for z in (34.05, 34.4, 34.55): ball(m, X(0, z), (.07, .11, .045), I, 8, 5)
# ------------------------------------------------------------ behind the front, fence, lamps
def nave(m, roof):
    ze, zr = 18.5, 28.; o1 = -45.; t = lambda k: (.50 * k, .48 * k, .43 * k)
    for y, f in ((.05, 1), (B_L - .05, -1)): m.add([(-.0, y, -1), (o1, y, -1), (o1, y, ze), (-.0, y, ze)], [[0, 1, 2, 3][::-f]], 'matte', tint=[t(.8), t(.8), t(1.1), t(1.1)]); a, b = sorted((y - f * .30, y + f * .1)); box(m, o1, -1.0, a, b, ze - .28, ze + .02, 'matte', 0, True, t(1.05))
    m.add([(o1, .05, -1), (o1, B_L - .05, -1), (o1, B_L - .05, ze), (o1, C, zr), (o1, .05, ze)], [[0, 1, 2, 3, 4][::-1]], 'matte', tint=t(.95)); m.add([(-1.2, .05, 17.), (-1.2, B_L - .05, 17.), (-1.2, B_L - .05, ze), (-1.2, C, zr), (-1.2, .05, ze)], [[0, 1, 2, 3, 4][::-1]], 'matte', tint=t(.6))
    n = round(43.8 / .235)                                    # a cover tile row every 23.5 cm, each a little different
    for g in (-1, 1):
        e = lambda k, up: (C + g * (B_L / 2 + .28) * (1 - k), ze - .12 + (zr - ze + .12) * k + up)
        for i in range(n):
            a = -1.2 - i * .235; c = R.uniform(.72, 1.08); rows = [(k, w, up) for k in (0, .5, 1) for w, up in ((0, 0), (.045, .055), (.13, .075), (.19, .03), (.235, 0))]; v = [(a - w, *e(k, up)) for k, w, up in rows]; tt = [tuple(V((1.12, .82, .68)) * c * R.uniform(.88, 1.1) * (1 if 0 < j % 5 < 4 else .45)) for j in range(20)]
            m_ = [[5 * j + q, 5 * j + 5 + q, 5 * j + 6 + q, 5 * j + 1 + q][::-g] for j in range(2) for q in range(4)]; roof.add(v, m_, 'clay', True, tt)
        roof.add([(-1.2, *e(0, -.02)), (o1, *e(0, -.02)), (o1, *e(0, -.10)), (-1.2, *e(0, -.10))], [[0, 1, 2, 3][::-g]], 'clay', tint=(.4, .3, .25))
    tube(roof, [(o, C, zr + .06) for o in np.linspace(-1.2, o1, 30)], .14, 'clay', 8, True, (.95, .72, .6))
def vestibule(m):
    t = (.06, .053, .046); o1 = -3.6; z = 5.3; a = 1.9
    for q in ([(-.4, -a, -1), (-.4, -a, z), (o1, -a, z), (o1, -a, -1)], [(-.4, a, z), (-.4, a, -1), (o1, a, -1), (o1, a, z)], [(-.4, -a, z), (-.4, a, z), (o1, a, z), (o1, -a, z)], [(o1, -a, -1), (o1, -a, z), (o1, a, z), (o1, a, -1)]): m.add([(o, C + y, zz) for o, y, zz in q], [[3, 2, 1, 0]], 'matte', tint=t)
    m.add([(o, C + y, G + .06) for o, y in ((.45, -1.7), (.45, 1.7), (o1, a), (o1, -a))], [[0, 1, 2, 3]], 'matte', tint=(.20, .18, .155)); box(m, -.4, .62, C - 1.72, C + 1.72, -1, G + .055, 'matte', .01, tint=(.40, .37, .32))
    d = Mesh(); door_leaves(d, 1.25, G + .06, 4.1, o1 + .12, 'matte', ripples=False); d.t, d.s = [(.05, .034, .024)] * len(d.v), [True] * len(d.f); m.join(d, (0, C, 0))
    for g in (-1, 1):                                       # the big street doors stand open, folded into the passage
        d = Mesh(); door_leaves(d, .85, G + .06, 4.88, 0, 'matte', ripples=False); m.add([(-.55 - (y + .85) , C + g * (1.62 - o), z) for o, y, z in d.v], [f[::-g] for f in d.f], 'matte', True, (.05, .034, .024))
def fence(K, F, stone, iron):
    o = 1.95; P = [(1.22, 0), (3.52, 0), (6.22, 1), (9.32, 0), (11.97, 9), (16.0, 0), (18.55, 1), (21.55, 0), (23.80, 9)]
    def post():
        m = Mesh(); loft4(m, [(.235, -.9), (.235, .20), (.21, .25), (.185, .28), (.18, .30)], (0, 0, 0), LOW); loft4(m, [(.165, 1.09), (.175, 1.10), (.19, 1.125), (.225, 1.15), (.225, 1.255), (.21, 1.27), (.135, 1.32), (.09, 1.37), (.06, 1.42)], (0, 0, 0), LOW); hw = lambda z: .18 - .015 * (z - .30) / .79; fr, d = .030, .024
        zs = [(.30, 0), (.36, 0), (.36, 1), (.97, 1), (.985, .87), (.997, .5), (1.0, 0), (1.09, 0)]; ys = [-.1125, -.0375, .0375, .1125]       # four flutes a side, really cut in, round at the top
        for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            v, t = [], []
            for z, k in zs:
                H = hw(z)
                for y, dd, kk in [(-H, 0, .95)] + [(y0 + fr * max(k, .02) * u, d * k * q, 1 - .72 * k * q) for y0 in ys for u, q in ((-1, 0), (-.6, .8), (0, 1), (.6, .8), (1, 0))] + [(H, 0, .95)]: o_ = H - dd; v.append((c * o_ - s * y, s * o_ + c * y, z)); t.append((kk, kk * .985, kk * .95))
            n = 22; m.add(v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(zs) - 1) for i in range(n - 1)], LOW, False, t)
        lathe(m, [(.055, 1.41), (.07, 1.43), (.058, 1.45), (.085, 1.47), (.105, 1.505), (.10, 1.545), (.066, 1.578), (.02, 1.59), (0, 1.591)], (0, 0, 0), LOW, 16); at_strip(m, 0, 0, 14.); m.t = [tuple(V(q) * np.interp(p[2], (-.1, .2, .28, .31, .9, 1.07, 1.1, 1.13, 1.16, 1.25, 1.27, 1.33, 1.41, 1.44, 1.5, 1.58), (.72, .9, .72, .95, .95, .80, .50, .62, .93, .90, .74, .80, .45, .80, .95, .82)) * (1, .985, .955)) for q, p in zip(m.t, m.v)]; return m
    pm = post()
    for y, _ in P: K.copy('fence_post', pm, F, o, y, G)
    def panel(L):
        """Cast-iron panel: bars with spear heads, two rows of rings below, two fields where iron lobes leave H-shaped gaps, a band of rosettes between, small rings on top."""
        m = Mesh(); n = round(L / .125); I = 'iron'; p = L / n; w = p / 2 - .006
        for z in (.17, .285, .40, .66, .79, 1.05, 1.14): box(m, -.016, .016, 0, L, z - .011, z + .011, I, 0, True)
        flat = lambda P: m.add([(o_, y, z) for o_ in (.007,) for y, z in P], [list(range(len(P)))], I)
        for i in range(n + 1):
            y = L * i / n; box(m, -.013, .013, y - .012, y + .012, .10, 1.22, I, 0, True); m.add([(0, y - .032, 1.25), (.018, y, 1.25), (0, y + .032, 1.25), (-.018, y, 1.25), (0, y, 1.38), (0, y, 1.19)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]], I)
            if i == n: continue
            yc = y + p / 2
            for z, r_ in ((.228, .050), (.343, .050), (.725, .056), (1.095, .038)): t = np.linspace(0, math.tau, 9); strip(m, [(.008, yc + r_ * math.cos(a), z + r_ * math.sin(a)) for a in t], [(.008, yc + r_ * .56 * math.cos(a), z + r_ * .56 * math.sin(a)) for a in t], I)
            flat([(yc - .022, .725), (yc, .690), (yc + .022, .725), (yc, .760)])
            for z0, z1 in ((.41, .65), (.80, 1.04)):
                for z, g in ((z0, 1), (z1, -1)): flat([(yc - w, z), (yc + w, z), (yc + w * .62, z + g * .035), (yc + .016, z + g * .050), (yc, z + g * .085), (yc - .016, z + g * .050), (yc - w * .62, z + g * .035)][::g])
                zm = (z0 + z1) / 2; box(m, -.006, .008, yc - w, yc + w, zm - .008, zm + .008, I)
        return m
    ends = [(0.02, P[0][0])] + [(a[0], b[0]) for a, b in zip(P, P[1:]) if not (a[1] == 9)] + [(P[-1][0], B_L - .02)]
    for a, b in ends:
        L = round(b - a - .40, 2); gate = any(abs(a - q) < .01 and k == 1 for q, k in P); 
        if L < .2: continue
        n = round(L / .125); K.copy(f'fence_{n}', lambda: panel(n * .125), F, o, a + .20, G + (-.06 if gate else .06)).matrix_world @= Matrix.Diagonal((1, L / n / .125, 1, 1))          # panels with as many bars are one mesh, a touch stretched
        if not gate: q = Mesh(); box(q, o - .16, o + .16, a + .2, b - .2, -.9, G + .17, LOW, .02, True); stone.join(reads(q, (25.3 - a, 1.6)))
    for y in (.02, B_L - .02): box(stone, 0, o + .12, y - .12, y + .12, -.9, G + .17, LOW, .02, True); K.copy('fence_side', lambda: panel(1.6), F, .2, y, G + .06, -math.pi / 2)
    K.copy('gate_leaf', lambda: panel(1.7), F, o - .15, 15.8, G - .04, math.pi * .93)
def lamp(m, y):
    """Lisbon wall lantern: four-sided, wide at the shoulder, a second glazed tier under the cap, hanging from an openwork iron bracket."""
    I = 'iron'; x = 1.05; z = 7.18
    tiers = [(.165, z, .30, z + .66), (.27, z + .72, .165, z + .96)]           # body widens upwards, the upper tier narrows
    for k, (a, z0, b, z1) in enumerate(tiers):
        c0, c1 = [[(x + r * p, y + r * q, zz) for p, q in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for r, zz in ((a, z0), (b, z1))]
        for i in range(4): j = (i + 1) % 4; m.add([c0[i], c0[j], c1[j], c1[i]], [[0, 1, 2, 3]], 'lampglass'); tube(m, [c0[i], c1[i]], .016, I, 4, up=(.3, .5, .1)); tube(m, [c0[i], c0[j]], .018, I, 4); tube(m, [c1[i], c1[j]], .018, I, 4)
        if k == 0:
            for i in range(4): ball(m, (*c0[i][:2], z0 - .04), (.018, .018, .045), I, 5, 4)
    loft4(m, [(.30, z + .655), (.345, z + .67), (.345, z + .70), (.28, z + .73)], (x, y, 0), I); loft4(m, [(.165, z + .955), (.21, z + .97), (.21, z + .99), (.10, z + 1.05), (.085, z + 1.12)], (x, y, 0), I); loft4(m, [(.001, z - .012), (.18, z - .012), (.18, z + .012)], (x, y, 0), I)
    for r, zz, n in ((.345, z + .70, 9), (.21, z + .99, 6)):                     # little crests on both rims
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            for i in range(n): u = (-1 + 2 * (i + .5) / n) * r; w = r / n * .62; q = lambda e, h: (x + a * r - b * (u + e), y + b * r + a * (u + e), zz + h); m.add([q(-w, 0), q(w, 0), q(w * .7, .032), q(0, .045), q(-w * .7, .032)], [[0, 1, 2, 3, 4]], I)
    lathe(m, [(.08, z + 1.10), (.15, z + 1.15), (.155, z + 1.175), (.05, z + 1.21), (.02, z + 1.25)], (x, y, 0), I, 10); tube(m, [(x, y, z + 1.22), (x, y, z + 1.62)], .016, I, 6); lathe(m, [(0, z + .02), (.05, z + .03), (.05, z + .30), (.07, z + .34), (.0, z + .38)], (x, y, 0), 'opal', 8)
    lathe(m, [(.02, 0), (.05, .03), (.03, .06), (.055, .12), (.05, .17), (.02, .22), (0, .25)], (x, y, z + 1.60), I, 7)
    # bracket: back bar, arm that rises and bends over, a brace, scrolls filling the triangle
    box(m, .0, .20, y - .03, y + .03, 7.05, 7.12, I, 0, True); tube(m, [(.19, y, 7.0), (.19, y, 8.42)], .028, I, 6, True); arm = curve([(.19, y, 8.18), (.45, y, 8.45), (.75, y, 8.70), (x, y, 8.82)], 4); tube(m, arm, np.linspace(.034, .022, len(arm)), I, 6, True, up=(0, 1, 0)); br = curve([(.19, y, 7.30), (.34, y, 7.62), (.44, y, 8.0), (.66, y, 8.42), (.86, y, 8.66)], 4); tube(m, br, .022, I, 5, True, up=(0, 1, 0))
    for a, b, r, a0, tn in ((.30, 8.12, .10, 90, 1.5), (.45, 8.27, .085, 200, -1.5), (.29, 7.90, .085, -90, -1.5), (.61, 8.45, .07, 160, 1.4), (.26, 7.68, .06, 90, 1.3), (.38, 8.02, .05, 0, 1.2), (.52, 8.40, .05, 90, 1.2)): tube(m, [(a + p, y, b + q) for p, q in spin(0, 0, r, .014, a0, tn, 9)], .013, I, 4, True, up=(0, 1, 0))
    tube(m, [(.17 + p, y, 7.32 + q) for p, q in spin(.12, 0, .12, .02, 180, -1.4, 9)], .017, I, 5, True, up=(0, 1, 0))
# ------------------------------------------------------------ paint
ST, WOOD = 'cfc6b8', '4b2d1e'
def paint(name, s, w, h, seed):
    """tex.facade paints plaster, stone, joints and rain; then old dirt, wood and glass on top; n is the height of grain and joints. Normals and roughness are kept small to save memory."""
    mark = hashlib.md5((repr((s.__dict__, w, h, seed)) + inspect.getsource(paint)).encode()).hexdigest(); key = B.HERE / f'tex/church_{name}.key'
    if key.exists() and key.read_text() == mark: return
    got = {}; keep = tex.save; tex.save = lambda a, n, q=88: got.__setitem__(n[-1], a)
    try: tex.facade('st_church', s.y0, s.y1, s.z0, s.z1, w, h, 'd6d3cb', s.ops, seed)
    finally: tex.save = keep
    c, n, r = got['c'].astype(np.float32), .9 * tex.fbm(h, w, 1.15, 8, 11), got['r'][..., 1].astype(np.float32); r = np.repeat(np.repeat(r, 2, 0), 2, 1); px, pz = w / (s.y1 - s.y0), h / (s.z1 - s.z0)
    Y, Z = s.y0 + (np.arange(w)[None] + .5) / px, s.z0 + (np.arange(h)[:, None] + .5) / pz; sm = tex.smooth; f1, f2, f3 = tex.fbm(h, w, 1.5, 3, 5), tex.fbm(h, w, .9, 12, 6), tex.fbm(h, w, 1.9, 0, 7); wet = np.repeat(tex.fbm(16, w, .8, 6, 8)[:1], h, 0)
    for kind, poly, rgb, k in s.flat:
        p = V(poly); i0, i1 = max(0, int((p[:, 0].min() - s.y0) * px) - 11), int((p[:, 0].max() - s.y0) * px) + 12; j0, j1 = max(0, int((p[:, 1].min() - s.z0) * pz) - 11), int((p[:, 1].max() - s.z0) * pz) + 12; q = (slice(j0, j1), slice(i0, i1)); y, z = Y[:, i0:i1], Z[j0:j1]; ins = tex.inside(poly, y, z)
        if kind == 'course':        # blocks a touch different from each other, joints that come and go
            bh, bl = rgb; row = np.floor((z - p[:, 1].min()) / bh); u = (y - p[:, 0].min()) / bl + (row % 2) * .5 + .13 * (row % 5); tone = np.random.default_rng(seed).normal(0, .022, 4096)[((row * 37 + np.floor(u) * 11).astype(int)) % 4096]; jz = (.5 - np.abs((z - p[:, 1].min()) / bh - row - .5)) * bh; jy = (.5 - np.abs(u - np.floor(u) - .5)) * bl
            n[q] += ins * (4 * tone - 5 * sm(.02, .004, np.minimum(jz, jy))); d = ins * sm(.016, .004, np.minimum(jz, jy)) * k * np.clip(.7 + .5 * f1[q], .15, 1.3); c[q] *= ((1 + tone * ins) * (1 - d))[..., None]; continue
        if kind == 'stain':
            soft = ins.astype(np.float32)
            for ax in (0, 1): soft = sum(g * np.roll(soft, i, ax) for i, g in zip(range(-9, 10), np.exp(-(np.arange(-9, 10) / 4.5) ** 2) / 7.94))
            ins = soft; d = ins * k * np.clip(.6 + .35 * f1[q] + .2 * f2[q], 0, 1.3); c[q] *= 1 - d[..., None] * (1 - tex.hexc(rgb)); continue
        if kind == 'mottle': d = ins * k * np.clip(.35 + .45 * f1[q] + .28 * f2[q], 0, 1.2); c[q] *= 1 - d[..., None] * (1 - tex.hexc(rgb)); continue         # cloudy weathering that leaves clean stone between
        if kind == 'grime':        # grey-black: heavy cloud, crisp at its edges, plus runs of rain
            run_ = np.repeat(tex.fbm(4, w, .5, 30, 21)[:1], h, 0); e = np.clip(.80 + .24 * f1[q] + .13 * f2[q] + .04 * run_[q], .3, 1.2); d = ins * k * e; c[q] *= 1 - d[..., None] * (1 - tex.hexc(rgb)); continue
        if kind == 'streaks':      # narrow runs from the upper edge, each with its own length
            rg = np.random.default_rng(int(p.sum() * 7) % 9973); nc = i1 - i0; on = np.convolve(rg.random(nc), (.12, .23, .3, .23, .12), 'same') * .55 + .45 * np.convolve(rg.random(nc), np.ones(17) / 17, 'same'); a = np.clip((on - .50) * 3.2, 0, 1) * sm(-.7, .5, f1[q] + .4 * f2[q]) * 2.2; ln = (p[:, 1].max() - p[:, 1].min()) * np.convolve(rg.random(nc), (.3, .4, .3), 'same') ** 1.3 * 1.9
            t = np.clip((p[:, 1].max() - z) / np.maximum(ln, .05), 0, 2); d = ins * k * a * (t < 1) * (1 - .55 * t) * np.clip(.75 + .35 * f2[q], .2, 1.2); c[q] *= 1 - d[..., None] * (1 - tex.hexc(rgb)); continue
        if kind == 'edge':         # black crust on an upper edge, ragged below, now and then a long run
            rg = np.random.default_rng(3 + int(p[0, 0] * 11) % 97); nc = i1 - i0; g = np.convolve(rg.random(nc), np.ones(9) / 9, 'same'); g = .5 + (g - .5) * 1.8; H_ = p[:, 1].max() - p[:, 1].min(); dep = H_ * (.18 + .75 * np.clip(g - .25, 0, 1)) + H_ * .9 * (np.convolve(rg.random(nc) > .992, np.ones(3), 'same') > 0) * rg.random(nc)
            d = ins * k * sm(0, .02, dep - (p[:, 1].max() - z)) * np.clip(.85 + .3 * f2[q], .3, 1); c[q] *= 1 - d[..., None] * (1 - tex.hexc(rgb)); continue
        if kind == 'pits':         # small dark holes and chips, most of them lying along the bed of the stone
            rg = np.random.default_rng(int(abs(p.sum()) * 13) % 9973); H_, W_ = ins.shape; N = int((p[:, 0].max() - p[:, 0].min()) * (p[:, 1].max() - p[:, 1].min()) * k); hole = np.zeros(ins.shape, np.float32); a, b = rg.integers(0, H_, N), rg.integers(0, W_, N); ok = f1[q][a, b] + rg.normal(0, .5, N) > .1; a, b = a[ok], b[ok]; L_ = np.minimum(9, rg.geometric(.38, len(a))); q_ = rg.uniform(.12, .75, len(a))
            for e in range(9): ok = L_ > e; np.maximum.at(hole, (a[ok] % H_, b[ok] % W_), q_[ok]); q_ *= rg.uniform(.7, 1.05, len(a)); a, b = a + rg.integers(-1, 2, len(a)) * (rg.random(len(a)) < .45), b + rg.integers(-1, 2, len(a))
            d = hole * ins; c[q] *= 1 - d[..., None] * (1 - tex.hexc(rgb)); n[q] -= 7 * d; continue
        if kind == 'damp':         # rising damp: fades upwards with a ragged edge
            t = (z - p[:, 1].min()) / (p[:, 1].max() - p[:, 1].min()); d = ins * k * np.clip(1.05 - t - .28 * f1[q] - .12 * f2[q], 0, 1) * sm(1, .75, t); c[q] *= 1 - d[..., None] * (1 - tex.hexc(rgb)); continue
        if kind == 'flake':        # plaster gone in hard-edged patches, a pale rim, the old wall behind
            (ya, za), (yb, zb) = p.min(0), p.max(0); e = tex.fbm(h, w, 1.75, 9, 31)[q] - 1.6 * (((2 * y - ya - yb) / (yb - ya)) ** 2 + ((2 * z - za - zb) / (zb - za)) ** 2); k = np.quantile(e[ins > 0], 1 - k); d = ins * sm(k, k + .06, e); rim = ins * sm(k - .16, k - .03, e) * (1 - d); c[q] = c[q] * (1 + .10 * rim[..., None]) ; c[q] += d[..., None] * (tex.hexc(rgb) * (1 + .22 * f2[q] + .12 * f3[q])[..., None] - c[q]); n[q] -= 5 * d; continue
        if kind == 'peel': d = ins * sm(k, k + .25, f1[q] + .5 * f2[q]); c[q] += d[..., None] * (tex.hexc(rgb) * (1 + .1 * f2[q])[..., None] - c[q]); continue
        if kind == 'wood': g = np.repeat(tex.fbm(8, i1 - i0, .6, 4, 9)[:1], z.shape[0], 0)[:, :y.shape[1]]; col = tex.hexc(rgb) * (1 + .13 * g + .10 * f1[q])[..., None]; ro = .7
        if kind == 'glass': col = tex.hexc(rgb) * (1 + .10 * f1[q] + .10 * wet[q])[..., None]; ro = .16
        c[q] = np.where(ins[..., None], col, c[q]); r[q] = np.where(ins, ro, r[q]); n[q] *= 1 - .8 * ins
    assert np.isfinite(c).all(); keep(np.clip(c, 0, 1), f'church_{name}_c', 80); half = lambda a, k: a.reshape(h // k, k, w // k, k, -1).mean((1, 3)); keep(tex.normal(half(n[..., None], 2)[..., 0], .06), f'church_{name}_n', 78); rr = half(r[..., None], 8)[..., 0]; keep(np.stack([np.ones_like(rr), rr, 0 * rr], 2), f'church_{name}_r', 75); key.write_text(mark)
def sheets():
    """What is stone, wood, glass and dirt on the two sheets."""
    L = B_L; o, f = low.ops, low.flat; two = lambda a, b: ((C - b, C - a), (C + a, C + b)); st = lambda s, y0, y1, z0, z1, rgb=ST, course=None: s.ops.append(('stone', (y0, y1, z0, z1), rgb)) or (course and s.flat.append(('course', [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], course, .21)))
    for a, b in two(11.2, 12.75): st(low, a, b, -1, 17.3, ST, (.62, 1.05))
    for a, b in two(10.6, 11.2): st(low, a, b, -1, 17.3, ST, (.62, 1.9))
    st(low, -.3, L + .25, 17.2, 19.4, ST, (1.30, 1.55)); st(low, -.3, L + .25, 18.5, 19.4, 'c4bbad', (.30, 1.3)); st(low, -.3, L + .25, 8.70, 9.24, ST, (.6, 1.6)); st(low, C - 4.55, C + 4.55, -1, 9.24, 'c5bfb4'); st(low, C - 4.55, C + 4.55, 7.4, 9.3, 'c8c1b5', (.5, .75)); st(low, C - 4.2, C + 4.2, 9.2, 10.2, 'c8bfae'); st(low, 25.2, 28.3, -1, 8.1, 'c6c0b5'); st(low, 25.2, 28.3, 8.1, 19.4, 'c9bfae')
    def poly_st(q, rgb, course): o.append(('stone', q, rgb)); f.append(('course', q, course, .16))
    for g in (-1, 1):
        c = C + g * S; P = lambda *q: [(c + y, z) for y, z in q]
        st(low, c - 1.95, c + 1.95, -1, 5.05, 'cec6b6', (1.35, 1.95)); st(low, c - 1.9, c + 1.9, 4.6, 5.25, 'cbc3b3', (.7, 1.3)); poly_st([(y + c, z) for y, z in [(-2.3, 5.05), (2.3, 5.05)] + arc(-2.3, 2.3, 5.2, 1.26, 14)[::-1]], 'c8c1b2', (.9, 1.1))
        poly_st(P((-1.98, 6.4), (-1.18, 6.4), (-1.18, 6.7), (0, 6.75), (1.18, 6.7), (1.18, 6.4), (1.98, 6.4), (1.98, 7.1), (1.62, 7.5), (1.56, 8.0), (1.56, 8.76), (-1.56, 8.76), (-1.56, 8.0), (-1.62, 7.5), (-1.98, 7.1)), 'cdc2af', (.72, 1.35))
        poly_st(P((-1.6, 9.2), (1.6, 9.2), (1.25, 9.65), (1.25, 14.2), (1.6, 14.3), (1.6, 14.45), (0, 15.16), (-1.6, 14.45), (-1.6, 14.3), (-1.25, 14.2), (-1.25, 9.65)), 'd0c8ba', (1.7, 3))
        f.append(('grime', [(c + y, z) for y, z in arc(-2.42, 2.42, 5.16, 1.60, 18) + arc(-2.25, 2.25, 5.22, 1.25, 18)[::-1]], '6f6a5e', .42))
        g > 0 or f.append(('glass', P((-.56, 10.6), (.56, 10.6), (.56, 13.45), (-.56, 13.45)), '3a3f45', 0))
        dr = lambda a, b, z, l, k, kind='drip': o.append((kind, c + a, c + b, z, l, k))
        dr(-2.25, 2.25, 5.0, 1.0, .9); dr(-2.2, 2.2, 5.0, .5, .6, 'soot'); dr(-2.2, 2.2, 6.45, .9, .9, 'soot'); dr(-1.9, 1.9, 4.6, 1.6, .55); dr(-1.95, 1.95, .1, .9, .5, 'rise'); dr(-1.56, 1.56, 8.76, .7, .5); dr(-1.6, 1.6, 14.3, .7, .55); dr(-1.25, 1.25, 10.1, .8, .5); dr(-1.95, -1.2, 6.42, .8, .4); dr(1.2, 1.95, 6.42, .8, .4)
        f.append(('stain', P((-1.95, -1), (1.95, -1), (1.95, 5.0), (-1.95, 5.0)), 'c8a468', .10)); f.append(('stain', [(c + y, z) for y, z in [(-2.3, 5.05), (2.3, 5.05)] + arc(-2.3, 2.3, 5.2, 1.26, 14)[::-1]], '9b9385', .12)); f.append(('grime', [(c + y, z) for y, z in [(-1.95, 5.0), (1.95, 5.0)] + arc(-1.95, 1.95, 5.15, 1.0, 14)[::-1]], '5a5347', .14)); [f.append((q, P((a_, z_), (a_ + .46, z_), (a_ + .46, 4.72), (a_, 4.72)), '4d463a', v_)) for a_ in (-1.80, 1.34) for q, z_, v_ in (('streaks', 2.6, .8), ('grime', 3.62, .45))]; f.append(('streaks', P((-1.95, 2.0), (1.95, 2.0), (1.95, 5.0), (-1.95, 5.0)), '5c4f3a', .28)); f.append(('pits', P((-1.95, -1), (1.95, -1), (1.95, 8.7), (-1.95, 8.7)), '40382c', 30)); f.append(('streaks', P((-1.55, 7.5), (1.55, 7.5), (1.55, 8.74), (-1.55, 8.74)), '7b6a4e', .4)); f.append(('stain', P((-1.6, 8.0), (1.6, 8.0), (1.6, 8.8), (-1.6, 8.8)), 'cfae80', .25))
    st(low, C - 2.1, C + 2.1, 9.2, 14.9, 'd0c8ba', (1.8, 3)); poly_st([(C + y, z) for y, z in [(-2.35, 14.8), (2.35, 14.8)] + arc(-2.35, 2.35, 15.1, 1.22, 14)[::-1]], 'cac0b0', (1.5, 1.2)); f.append(('wood', [(C - 1.2, -.95), (C + 1.2, -.95), (C + 1.2, 4.0), (C - 1.2, 4.0)], WOOD, 0))
    d = lambda k, a, b, z, l, q: o.append((k, a, b, z, l, q))
    d('drip', -.3, L + .3, 18.45, 1.1, .2); d('soot', -.3, L + .3, 18.5, .4, .55); d('soot', -.3, L + .3, 19.12, .10, 1.4); d('drip', -.3, L + .3, 17.2, 1.4, .15); d('drip', 0, L, 8.72, 1.6, .42); d('soot', 0, L, 9.24, .12, .8); d('rise', 0, L, -.1, .8, .55); d('drip', C - 4.5, C + 4.5, 8.86, 1.6, .8); d('drip', C - 2.3, C + 2.3, 14.85, .9, .6); d('soot', C - 4.5, C + 4.5, 9.9, .8, .9); d('soot', C - 2.3, C + 2.3, 16.3, .5, .4); d('drip', C - 4.4, C - 2, 7.4, 3, .45); d('drip', C + 2, C + 4.4, 7.4, 3, .45); d('rise', 25.2, 28.3, .9, .7, .7)
    rect = lambda a, b, z0, z1: [(a, z0), (b, z0), (b, z1), (a, z1)]
    f += [('stain', rect(C - 4.5, C + 4.5, 7.3, 8.9), 'c8a679', .10), ('grime', rect(C - 3.85, C + 3.85, -1, 9.3), '5a5751', .12), ('mottle', rect(C - 4.6, C + 4.6, -1, 9.3), '6a675f', .32), ('streaks', rect(C - 4.6, C + 4.6, 5.2, 8.9), '2f2d29', .55), ('grime', rect(C - 3.3, C + 3.3, 7.4, 9.0), '3a3833', .28), ('course', rect(25.2, 28.3, -1, 8.1), (1.9, 99), .42), ('mottle', rect(25.2, 28.3, -1, 8.1), '77756f', .30), ('streaks', rect(25.2, 28.1, 2.6, 6.62), '3d3b36', .36), ('pits', rect(25.2, 28.3, -1, 8.1), '45413a', 22), ('grime', rect(C - 4.5, C + 4.5, 8.8, 9.12), '4a463f', .45), ('grime', rect(C - 4.5, C + 4.5, 9.4, 10.2), '7a7468', .12), ('edge', rect(C - 4.5, C + 4.5, 9.12, 9.24), '2b2925', .75), ('edge', rect(C - 4.5, C + 4.5, 9.98, 10.17), '2b2925', .7), ('pits', rect(C - 4.6, C - 1.9, -1, 8.9), '2e2a24', 60), ('pits', rect(C + 1.9, C + 4.6, -1, 8.9), '2e2a24', 60), ('stain', rect(.0, 1.9, 7.25, 8.72), 'c9a677', .6), ('stain', rect(1.25, 1.9, 5.8, 7.2), 'b99462', .3), ('flake', rect(1.87, 2.75, 9.25, 11.6), '9a9280', .22), ('flake', rect(1.87, 2.9, 1.4, 3.6), 'a79f8c', .14), ('flake', rect(21.6, 23.0, 9.4, 11.2), '948b7a', .10), ('flake', rect(C - 4.9, C - 3.0, 9.25, 10.5), '8b8270', .13), ('pits', rect(1.9, 23.0, 9.3, 17.1), '3a362f', .7), ('pits', rect(0, 1.87, -1, 17.2), '3a342c', 13), ('pits', rect(23.0, 24.9, -1, 17.2), '3a342c', 13), ('streaks', rect(0, L, 17.44, 18.44), 'b07c2c', .55), ('streaks', rect(.7, L, 17.44, 18.44), '5b4d3a', .30), ('pits', rect(0, L, 17.4, 18.45), '4a3c28', 45), ('streaks', rect(1.9, 23.0, 15.6, 17.2), '8c867a', .20), ('edge', rect(-.3, L + .3, 18.86, 19.16), '1f1d1a', .97), ('edge', rect(-.3, L + .3, 9.06, 9.22), '35322c', .75), ('stain', rect(1.8, C - 2.2, 9.2, 16.9), 'dcdedb', .4), ('stain', rect(-.3, L + .3, 17.4, 18.5), 'e0cdae', .35), ('stain', rect(-.3, L + .3, 19.1, 19.4), '4c4841', .8), ('stain', rect(25.2, 28.3, 8.2, 19.4), 'c9b896', .35), ('damp', rect(-.3, L + .3, -1, 2.3), 'a19c92', .75)]
    # upper sheet: all stone but the field round the window
    st(top, -.3, L + .3, 19, 34, 'cfc7ba'); [top.flat.append(('course', [(a, 19.), (b, 19.), (b, 34.), (a, 34.)], (.60, 1.25), .2)) for a, b in two(2.45, C + .3)]; st(top, 25.2, 28.3, 19, 34, 'cbc2b3'); P = lambda q, g=1: [(C + g * y, z) for y, z in q]
    for a, b in two(3.5, 4.84): st(top, a, b, 19, 26.1, 'd0c8bb', (1.35, 2))
    for a, b in two(4.84, 11.3): st(top, a, b, 19, 20.3, 'cdc5b7', (.8, 1.7))
    fld = [(0, 20.28), (3.0, 20.28), (3.22, 20.62), (3.22, 25.1), (3.05, 25.42), (2.70, 25.52), (2.35, 25.40), (1.85, 25.02), (1.05, 24.66), (0, 24.6)]
    top.flat += [('stain', rect(-.3, L + .3, 19, 20.0), 'b9b0a0', .35)]
    top.field = [P(fld), P(fld, -1)]
    t = [(C + 2.62 * math.cos(w), W0 + 2.32 * math.sin(w)) for w in np.arange(32) * math.tau / 32]; top.ops += [('stone', q, 'd8d5cd') for q in top.field] + [('stone', t, 'cdc4b6')]; top.flat.append(('glass', [(C + 2.24 * math.cos(w), min(W0 + 1.94 * math.sin(w), 34 if abs(math.cos(w)) > .12 else 23.98)) for w in np.arange(33.5, 65.5) * math.tau / 32], 'c3cdd4', 0)); d = lambda k, a, b, z, l, q: top.ops.append((k, a, b, z, l, q))
    [(d('drip', a, b, 26.55, 1.2, .3), d('soot', a, b, 27.12, .07, 1.2), d('drip', a, b, 26.1, 1.2, .2)) for a, b in two(2.4, 8.2)]; d('drip', C - 11, C - 7.4, 22, 1.2, .35); d('drip', C + 7.4, C + 11, 22, 1.2, .35); d('rise', -.3, L + .3, 19.2, .7, .55); d('drip', C - 2.4, C + 2.4, 20.3, 1, .4); d('soot', C - 5, C + 5, 30.6, 2, .25); [top.flat.append(('edge', P([(2.4, 26.86), (8.3, 26.86), (8.3, 27.13), (2.4, 27.13)], g), '24221e', .95)) for g in (-1, 1)]; top.flat += [('grime', P([(-2.4, 24.7), (2.4, 24.7), (2.4, 29.6), (-2.4, 29.6)]), '8a8374', .10), ('streaks', P([(-1.2, 24.4), (1.2, 24.4), (1.5, 26.2), (-1.5, 26.2)]), '4a463e', .6), ('pits', rect(0, L, 19.1, 27.0), '3f382e', 9), ('streaks', rect(1.0, L - 1.0, 19.1, 20.3), '6b604e', .32), ('edge', rect(0, L, 19.86, 20.02), '4a463e', .5)]; [top.flat.append(('streaks', P([(4.9, 24.4), (7.5, 24.4), (7.5, 26.1), (4.9, 26.1)], g), '6b6557', .35)) for g in (-1, 1)]
def weather(m, k=.42):
    """Whatever faces the sky carries grey-black lichen, whatever faces down holds soot: those faces get their own, darker corners."""
    V_ = V(m.v, float); add_v, add_t = [], []; n0 = len(m.v)
    for i, f in enumerate(m.f):
        if not m.m[i].startswith('facade') or m.s[i]: continue
        a, b, c = V_[f[0]], V_[f[1]], V_[f[2]]; n = np.cross(b - a, c - b); l = np.linalg.norm(n)
        if l < 1e-9 or -.6 < n[2] / l < .45: continue
        q = []; e = k if n[2] > 0 else .36 if 7 < a[2] < 9.3 and abs(a[1] - C) < 4.6 else .6
        for j in f: y, z = m.v[j][1:]; d = e * (1 + .35 * math.sin(y * 3.1 + z) * math.sin(y * 7.7 + 1)); add_v.append(m.v[j]); add_t.append((d, d * .985, d * .955)); q.append(n0 + len(add_v) - 1)
        m.f[i] = q
    m.v += add_v; m.t += add_t; return m
def along(m):
    """Inside the portal, faces that run into depth read the sheet along that depth; seen flat from the front its pixels would smear into wood grain."""
    v = V(m.v, float)
    for i, f in enumerate(m.f):
        p = v[f]; c = p.mean(0) - (0, C, 0)
        if m.m[i] != LOW or i in m.uv or abs(c[1]) > 4.7 or not -1 < c[2] < 9.4: continue
        n = np.abs(np.cross(p[1] - p[0], p[2] - p[1])); l = n.sum()
        if l < 1e-9 or n[0] > .5 * l: continue
        y, z = (p[:, 1], 6.7 + p[:, 0]) if n[2] > n[1] else (C + math.copysign(1, c[1]) * (2.75 + p[:, 0]), p[:, 2]); m.uv[i] = [tuple(q) for q in np.c_[(y - low.y0) / (low.y1 - low.y0), (z - low.z0) / (low.z1 - low.z0)]]
def make(K):
    COPIES.clear(); global B_L; F = B.Front((87.5, 89.3), (83.6, 64.7)); B_L = F.L; assert abs(F.L / 2 - C) < .01
    sheets(); paint('low', low, 2048, 2048, 55); paint('top', top, 1024, 1024, 42); K.sheets.update(low=low, top=top); K.material(LOW, img='church_low', rough=.9, tint=True); K.material(TOP, img='church_top', rough=.9, tint=True)
    lo, up, iron, gl, rest, roof = (Mesh() for _ in range(6)); D = 1.08
    wall(lo, 0, F.L, -1, 19.0, [(C + g * S - w, C + g * S + w, a, b) for g in (-1, 1) for w, a, b in ((D, -1, 4.25), (.82, 10.17, 13.43))] + [(C - .97, C + .97, 9.25, 14.03), (C - 1.93, C + 1.93, -1, 8.9)], LOW, 1.6)
    ends = [(-3., 0.), (.16, 0.), (.16, 1.25), (.08, 1.25), (.08, 1.85), (0., 1.85)]; far = [(o, F.L - y) for o, y in ends[::-1]]
    for i, (a, b, o) in enumerate(((0, 1.25, .16), (1.25, 1.85, .08))): box(lo, -.01 if i else -1.2, o, a, b, -1, 17.3, LOW, .012); box(lo, -.01 if i else -1.2, o, F.L - b, F.L - a, -1, 17.3, LOW, .012)
    P = ends + far; ledge(lo, P, [(0, 17.2), (.05, 17.21), (.05, 17.32), (.09, 17.36), (.09, 17.42), (.01, 17.46), (.01, 18.42), (.06, 18.45), (.06, 18.52), (.12, 18.60), (.22, 18.66), (.26, 18.67), (.26, 18.71), (.60, 18.75), (.60, 18.90), (.66, 18.92), (.72, 18.98), (.80, 19.05), (.80, 19.11), (-1.1, 19.17)])
    bay = lambda g: [(0, C + g * S - 2.0), (.10, C + g * S - 2.0), (.10, C + g * S + 2.0), (0, C + g * S + 2.0)]; sc = [(0, 8.72), (.05, 8.73), (.05, 8.80), (.11, 8.86), (.19, 8.90), (.19, 8.98), (.15, 9.0), (.15, 9.17), (.13, 9.20), (0, 9.24)]
    ledge(lo, ends[1:] + bay(-1) + [(0, C - 4.4)], sc); ledge(lo, [(0, C + 4.4)] + bay(1) + far[:-1], sc)
    bays(lo, side_bay()); w = Mesh(); middle_window(w); lo.join(w, (0, C, 0)); portal(lo); upper(up); crowning(up); iron_cross(iron); nave(rest, roof); vestibule(rest); fence(K, F, lo, iron); lamp(gl, 0)
    along(lo)
    for m in (lo, up): weather(m); m.v = mesh.wobble(V(m.v)).tolist()
    for n, m in dict(church_low=lo, church_top=up, church_nave=rest, church_roof=roof).items():
        parts = m.split(lambda mat, c: 'iron' if mat == 'iron' else 'main' if mat[0] != '~' else 'arms' if mat[1:] == TOP and abs(c[1] - C) < 2.7 and 23.9 < c[2] < 30.1 else 'carved')
        for k, q in parts.items():
            q.m = [a.lstrip('~') for a in q.m]; ob = K.put(n + ('' if k == 'main' else '_' + k), q, F, lightmap=k == 'main')
            if k == 'arms':             # the unwrapper would tear this relief into thousands of islands: its lightmap is the view from the front
                me = ob.data; v = V(q.v); i = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', i); me.uv_layers.new(name='lightmap').data.foreach_set('uv', ((v[i][:, 1:] - (C - 3.2, 23.8)) / 6.4).ravel())
    for n, h, at in COPIES: h.m = [a.lstrip('~') for a in h.m]; K.copy(n, h, F, *at)
    K.put('church_cross', iron, F, lightmap=False); [K.copy('church_lamps', gl, F, 0, y, 0) for y in (.1, F.L - .1)]
