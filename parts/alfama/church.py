# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of Santo António (frame A) and Santa Luzia (frame B); frames, cameras and measured numbers: church_cams.py, NOTES-churches.md.
A wall is drawn as (o out, y to the right seen from outside, z) and stood on its plan line with kit.stand; plan lines have the building on their left.
Kits: parts/carmo/kit.py (facades, mouldings), parts/buildings/mesh.py. --far gives the light version of everything."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'carmo')]      # ours first: carmo has a place.py, paint.py and build.py too
import kit
from kit import FAR, L, Mesh, box, lathe, tube, ball, skirt, pane, stand, inset, run, meet, sweep, ccw
R = np.random.default_rng(1767)
W, Y, G, LOW = (1, 1, 1), (.865, .72, .40), (.99, .995, 1), (.76, .745, .71)          # stone as painted, the yellow of Santo António, white plaster
AX = 4.95
STAINS = {'A': [], 'B': []}                                     # rain dirt: (a, b, y, z top, width, height), for runs() of the Carmo

# ---------------------------------------------------------------- small helpers
def rect(y0, y1, z0, z1): return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
def arched(c, w, z0, zs, za, n=None):
    """Opening with a round or flat arched head, counterclockwise from the lower left corner."""
    n = n or L(10, 4); a, h = w / 2, za - zs
    if h <= 0: return rect(c - a, c + a, z0, zs)
    r = (a * a + h * h) / (2 * h); t = math.asin(min(1, a / r)) if h <= a else math.pi - math.asin(a / r)
    return [(c - a, z0), (c + a, z0)] + [(c + r * math.sin(q), za - r + r * math.cos(q)) for q in np.linspace(t, -t, n + 1)]
def rings(F, poly, prof, mat, tint=W, close=None):
    """Moulding round a counterclockwise outline: prof = [(distance outwards from the outline, o)...] from inside to outside; close: fill the middle at the first o with this material."""
    if FAR: prof = [(0, .03), (max(p[0] for p in prof), .03)]        # the wall has no hole then: dark pane and pale frame lie on it
    n = len(poly); r = [(o, inset(poly, -g) if abs(g) > 1e-6 else poly) for g, o in prof]
    F.add([(o, *q) for o, p in r for q in p], [[k * n + i, k * n + n + i, k * n + n + (i + 1) % n, k * n + (i + 1) % n] for k in range(len(r) - 1) for i in range(n)], mat, tint=tint)
    if close: pane(F, r[0][1], [], r[0][0], close)
    return poly
def frame(t, o=.07, d=.28): return [(0, -d), (0, o * .55), (t * .42, o * .55), (t * .5, o), (t * .92, o), (t, o * .8), (t, -.01)]
def bars(F, y0, y1, z0, z1, o, ny, nz, mat='iron', r=.011, zmax=None):
    """Grille of upright and level rods; zmax(y) cuts the uprights under an arch."""
    if FAR: return
    for y in np.linspace(y0, y1, ny + 2)[1:-1]: t = zmax(y) if zmax else z1; box(F, o - r, o + r, y - r, y + r, z0, t, mat)
    for z in np.linspace(z0, z1, nz + 2)[1:-1]: box(F, o + r, o + 2 * r, y0, y1, z - r * .9, z + r * .9, mat)
def sash(F, y0, y1, z0, z1, o, cols, rows, trans=None, mat='white', s=.055):
    """White joinery: outer frame, middle post, thin glazing bars; trans: height of the fixed light."""
    if FAR: return
    b = lambda a, c, e, f, k=.04: box(F, o, o + k, a, c, e, f, mat, .006)
    b(y0, y0 + s, z0, z1); b(y1 - s, y1, z0, z1); b(y0, y1, z0, z0 + s * 1.3); b(y0, y1, z1 - s, z1); c = (y0 + y1) / 2; b(c - .045, c + .045, z0, z1, .055); zt = trans or z1
    if trans: b(y0, y1, trans - .05, trans + .05, .06)
    for a, e in ((y0 + s, c - .045), (c + .045, y1 - s)):
        for k in range(1, cols): q = a + (e - a) * k / cols; b(q - .012, q + .012, z0, z1, .028)
    for k in range(1, rows): z = z0 + (zt - z0) * k / rows; b(y0, y1, z - .012, z + .012, .028)
def slabz(F, y0, y1, z, h, d, mat='trim', tint=W):
    """Stone shelf with a moulded edge, top at z, returned at both ends."""
    p = [(0, z - h), (d * .45, z - h), (d * .55, z - h * .7), (d * .8, z - h * .55), (d * .86, z - h * .3), (d, z - h * .25), (d, z - h * .03), (d - .02, z), (0, z + .03)] if not FAR else [(0, z - h), (d, z - h * .4), (d, z), (0, z)]
    skirt(F, [(0, y0 + d * .8), (.001, y0 + d * .8), (.001, y1 - d * .8), (0, y1 - d * .8)], p, mat, tint)
def around(F, y0, y1, d, prof, mat='trim', tint=W):
    """Moulding round a pilaster that stands d in front of the wall."""
    skirt(F, [(-.02, y0), (d, y0), (d, y1), (-.02, y1)], [(o, z) for o, z in prof], mat, tint)
def volute(F, y, z, o0, o1, r, side):
    kit.prism(F, [(y + r * math.cos(a), z + r * math.sin(a)) for a in np.arange(10) * math.tau / 10], o0, o1, 'trim', .015, (.95, .94, .92))
    a = np.linspace(0, 2.2 * math.tau, 21); q = r * (.96 - .78 * a / a[-1]); tube(F, [(o1 + .012, y + side * b * math.cos(t + 1.6), z + b * math.sin(t + 1.6)) for b, t in zip(q, a)], .021, 'trim', 4)
    ball(F, (o1 + .01, y, z), (.03, .035, .035), 'trim', 5, 4)
def garland(F, p, q, sag, r=.045, n=9, mat='trim'):
    p, q = np.array(p, float), np.array(q, float)
    for i, t in enumerate(np.linspace(0, 1, n)): c = p + (q - p) * t - np.array([0, 0, sag * 4 * t * (1 - t)]); ball(F, c, r * (.8 + .5 * math.sin(math.pi * t)) * (1.12 if i % 2 else .92), mat, 5, 4, (.93, .92, .89))
def ionic(F, y0, y1, z, zt, d, wide=True):
    """Capital of the giant pilasters: neck ring, two scrolls with a garland between them, flower, plate."""
    if FAR: around(F, y0 - .1, y1 + .1, d, [(0, zt - .62), (.12, zt - .5), (.14, zt), (0, zt)]); return
    around(F, y0, y1, d, [(0, z), (.045, z + .02), (.045, z + .07), (0, z + .10)]); around(F, y0, y1, d, [(0, zt - .42), (.05, zt - .38), (.09, zt - .24), (.05, zt - .17), (.05, zt - .13), (.15, zt - .10), (.17, zt - .02), (.10, zt), (0, zt)])
    for y, s in ((y0 + .02, -1), (y1 - .02, 1)): volute(F, y, zt - .37, 0, d + .20, .235, s)
    c = (y0 + y1) / 2; garland(F, (d + .17, y0 + .20, zt - .38), (d + .17, y1 - .20, zt - .38), .17, .055)
    for a in np.arange(5) * math.tau / 5: ball(F, (d + .17, c + .055 * math.cos(a), zt - .07 + .055 * math.sin(a)), (.03, .04, .04), 'trim', 5, 3)
def pilaster(F, y0, y1, zb, zn, zt, d=.13, mat='stone', cap=True, base=.36):
    box(F, 0, d, y0, y1, zb, zt, mat, L(.014, 0))
    if not FAR: around(F, y0, y1, d, [(0, zb), (.10, zb), (.10, zb + base * .42), (.12, zb + base * .5), (.09, zb + base * .62), (.05, zb + base * .68), (.07, zb + base * .8), (.05, zb + base * .92), (0, zb + base)])
    if cap: ionic(F, y0, y1, zn, zt, d)
def console(F, y, z, h, w=.24, d=.36, drop=True, mat='trim'):
    """Scrolled bracket hanging from z, with a leaf drop."""
    if FAR: box(F, 0, d * .8, y - w / 2, y + w / 2, z - h, z, mat); return
    p = [(0, z - h), (d * .22, z - h * .98), (d * .34, z - h * .85), (d * .30, z - h * .6), (d * .42, z - h * .42), (d * .80, z - h * .34), (d, z - h * .20), (d * .92, z - h * .06), (d, z)]; run(F, p, y - w / 2, y + w / 2, mat, (.97, .96, .94)); box(F, 0, d * 1.1, y - w * .62, y + w * .62, z - .05, z + .04, mat, .012)
    for s in (-1, 1): a = np.linspace(0, 1.6 * math.tau, 12); tube(F, [(d * .62 + (.16 - .1 * t / a[-1]) * d * math.cos(t), y + s * (w / 2 + .005), z - h * .2 + (.16 - .1 * t / a[-1]) * d * math.sin(t)) for t in a], .014, mat, 3)
    if drop: garland(F, (d * .3, y, z - h * .95), (d * .1, y, z - h * 1.5), 0, .05, 5)
def spout(F, y, z, o=.10):
    """Stone fish that throws the roof water clear of the wall."""
    if FAR: return
    tube(F, [(o - .1, y, z + .02), (o + .10, y, z + .07), (o + .30, y, z + .03), (o + .52, y, z + .05), (o + .66, y, z + .02)], [.13, .18, .13, .11, .05], 'trim', 7, True, (.92, .90, .86))
    for s in (-1, 1): F.add([(o + .14, y + s * .10, z + .10), (o + .30, y + s * .26, z + .16), (o + .42, y + s * .22, z + .08), (o + .30, y + s * .06, z - .02)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'trim')
    ball(F, (o + .08, y, z + .17), (.09, .10, .07), 'trim', 6, 4)
def railing(m, path, h=1.0, gap=.135, spear=True, z=None):
    """Wrought iron with spear heads along 3D points (u, v, z of the foot)."""
    if FAR: return
    p = np.array(path, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; at = lambda q, up=0: tuple(np.interp(q, s, p[:, i]) + (up if i == 2 else 0) for i in range(3))
    for up, r in ((.10, .013), (h * .80, .016)): tube(m, [(a, b, c + up) for a, b, c in p], r, 'iron', 4)
    n = max(2, round(s[-1] / gap))
    for i in range(n + 1):
        q = s[-1] * i / n; big = i % 10 == 0 or i == n; r = .022 if big else .014; tube(m, [at(q), at(q, h * (1.02 if big else .92))], r, 'iron', 4)
        if spear: c = at(q, h * (1.02 if big else .92)); m.add([(c[0] + a, c[1] + b, c[2] + e) for a, b, e in ((-.036, 0, .03), (0, .036, .03), (.036, 0, .03), (0, -.036, .03), (0, 0, .17), (0, 0, -.02))], [[0, 3, 4], [3, 2, 4], [2, 1, 4], [1, 0, 4], [3, 0, 5], [2, 3, 5], [1, 2, 5], [0, 1, 5]], 'iron')
def lace(F, y0, y1, z0, z1, o, side=.0):
    """Curly iron balcony front: eights, scrolls and small uprights (photo 1744)."""
    if FAR: F.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], 'iron'); return
    h = z1 - z0; n = round((y1 - y0) / .24); w = (y1 - y0) / n
    for z in (z0 + .03, z0 + h * .80, z1): tube(F, [(-.05, y0, z), (o, y0, z), (o, y1, z), (-.05, y1, z)], .012, 'iron', 4)
    for i in range(n + 1): box(F, o - .008, o + .008, y0 + i * w - .008, y0 + i * w + .008, z0, z1, 'iron')
    for i in range(n):
        c = y0 + (i + .5) * w
        for zc, r in ((z0 + h * .16, .075), (z0 + h * .40, .062), (z0 + h * .60, .062), (z0 + h * .90, .05)): tube(F, [(o, c + r * math.cos(a), zc + r * math.sin(a)) for a in np.linspace(0, math.tau, 9)], .007, 'iron', 3)

# ---------------------------------------------------------------- roofs
CLAY = {'A': (1., .98, .95), 'B': (.62, .84, .98)}
def tiles(m, poly, who, real=True, eave=()):
    """Roof plane through a convex 3D outline (counterclockwise from above): painted canal tiles, near ones with every cover tile real. eave: edges (index of their first corner) whose tile ends show, sealed with white mortar on Santa Luzia."""
    p = np.array(poly, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; h = np.cross((0, 0, 1), n); h /= np.linalg.norm(h); s = np.cross(n, h); X, T = p @ h, p @ s; c0 = n * (n @ p[0]); at = lambda x, t, up: tuple(c0 + h * x + s * t + n * up); real = real and not FAR; k = CLAY[who]
    m.add([tuple(q - n * (.06 if real else 0)) for q in p], [list(range(len(p)))], 'tile', tint=tuple(.72 * a for a in k) if real else k, uv=[(x / 3.44, t / 3.44) for x, t in zip(X, T)])
    if not real: return
    for i in range(int(X.min() / .215) - 1, int(X.max() / .215) + 2):
        x = (i + .5) * .215; hit = []
        for a in range(len(p)):
            b = (a + 1) % len(p)
            if (X[a] - x) * (X[b] - x) < 0: hit.append((T[a] + (T[b] - T[a]) * (x - X[a]) / (X[b] - X[a]), a))
        if len(hit) != 2: continue
        (t0, e0), (t1, _) = sorted(hit); num = round((t1 - t0) / .37)
        if num < 1: continue
        for j in range(num):
            a, b = t0 + (t1 - t0) * j / num - (.05 if j or e0 in eave else 0), t0 + (t1 - t0) * (j + 1) / num + .02; q = R.normal(.95, .11 if who == 'B' else .06); c = [k[0] * q, k[1] * q * R.uniform(.94, 1.05), k[2] * q * R.uniform(.88, 1.1)]; dx = R.normal(0, .007)
            if R.random() < (.24 if who == 'B' else .05): c = [e * f for e, f in zip(c, (.58, .66, .74))]
            v = [at(x + dx - r * math.cos(w), tt, up + r * math.sin(w)) for tt, r, up in ((a, .083, .012), (b, .068, -.008)) for w in (0, 1.05, 2.09, 3.14)]
            m.add(v, [[g + 1, g, g + 4, g + 5] for g in range(3)] if np.cross(np.subtract(v[0], v[1]), np.subtract(v[5], v[1])) @ n > 0 else [[g, g + 1, g + 5, g + 4] for g in range(3)], 'clay', True, tuple(c))
            if j == 0 and e0 in eave: f = v[:4]; m.add(f, [[0, 1, 2, 3], [3, 2, 1, 0]], 'clay' if who == 'A' else 'plain', tint=(.30, .24, .20) if who == 'A' else (.60, .57, .52))
def ridge(m, pts, who, r=.115, step=.40):
    """Round ridge tiles, one lapping over the next, bedded in mortar."""
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if FAR: return
    n = max(1, round(s[-1] / step)); at = lambda q: np.array([np.interp(q, s, p[:, i]) for i in range(3)])
    for i in range(n): a, b = at(s[-1] * i / n), at(s[-1] * (i + 1) / n); q = R.normal(.92, .09); tube(m, [a, b + (b - a) * .1 - (0, 0, .015)], [r * 1.08, r * .9], 'clay', 7, True, tuple(c * q for c in CLAY[who]))
def under(m, path, z, prof, tint=G, mat='plaster', closed=False): skirt(m, path, [(o, z + h) for o, h in prof], mat, tint, closed)
def cross(m, c, z, h, w, along=(0, 1), r=.03, mat='iron'):
    """Iron cross with clover ends; along = plan direction of its arms."""
    a = np.array([*along, 0.]); a /= np.linalg.norm(a); c = np.array([*c, z], float); up = np.array([0, 0, 1.]); y = c + up * h * .70
    for p, q in ((c, c + up * h), (y - a * w / 2, y + a * w / 2)): tube(m, [p, q], r, mat, 4, True)
    if not FAR:
        for e in (y - a * w / 2, y + a * w / 2, c + up * h): [ball(m, e + d * r * 1.8, r * 1.5, mat, 5, 4) for d in (a, -a, up)]
        for d in (a + up, a - up, -a + up, -a - up): tube(m, [y, y + d * w * .16], [r * .7, .004], mat, 4)
def vase(m, c, z, h, prof, mat='trim', n=None): lathe(m, [(r * h, k * h) for r, k in prof] if not FAR else [(r * h, k * h) for r, k in prof[::3]], (*c, z), mat, n or L(12, 5), (.97, .96, .93))
FLAME = [(.11, 0), (.11, .05), (.06, .09), (.055, .13), (.08, .30), (.13, .47), (.135, .55), (.10, .62), (.055, .66), (.075, .72), (.055, .78)]
def flames(m, c, z, h):
    if FAR: return
    for i in range(9): a = i * 2.4; r = .05 * h + .004 * i; b = (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z); tube(m, [b, (b[0] + .05 * h * math.cos(a), b[1] + .05 * h * math.sin(a), z + .11 * h), (b[0] + .03 * h * math.cos(a), b[1] + .03 * h * math.sin(a), z + h * (.17 + .02 * (i % 4)))], [.045 * h, .03 * h, .002], 'trim', 5)

# ================================================================ Santo António
ZB, ZN, ZT, ZC, ZP = 13.1, 19.12, 20.12, 21.68, 22.95       # top of the base course, neck of the capitals, top of the capitals, cornice, parapet
C = [(-.88, 10.7), (-.88, -.68), (17.5, -.68), (17.5, -3.18), (33.0, -2.38), (33.05, -1.18), (38.1, -1.16), (40.9, 2.62), (40.9, 7.3), (38.1, 11.1)]   # wall corners from the north end of the front round to the apse
PIL = {1: [(0, .93), (3.8, 6.05), (9.8, 12.0), (17.2, 18.38)], 2: [(1.6, 2.5)], 3: [(0, .95), (2.76, 3.74), (7.05, 8.02), (10.32, 11.65), (14.4, 15.52)], 4: [], 5: [(2.6, 3.42), (4.0, 5.05)], 6: [(0, .95), (3.62, 4.70)], 7: [(0, 1.13), (3.5, 4.68)], 8: [(0, 1.1)]}     # pilasters on the side that starts at each corner
def length(i): return math.dist(C[i], C[i + 1])
def broken(first, last, d=.13, extra=0.):
    """Plan line of the walls from corner first to corner last with a step round every pilaster."""
    path = []; prev = None
    for i in range(first, last):
        a, b = np.array(C[i]), np.array(C[i + 1]); w = length(i); t = (b - a) / w; n = np.array([t[1], -t[0]]); seg = []; y = 0
        for p, q in PIL.get(i, []):
            if p > y + .05: seg.append((y, p, extra))
            seg.append((p, q, d + extra)); y = q
        if y < w - .05: seg.append((y, w, extra))
        o0 = seg[0][2]
        if prev is None: path.append(tuple(a + n * o0))
        else: path.append(meet(prev[0], prev[1], tuple(a + n * o0), tuple(t)))
        for (p, q, o), (_, _, o2) in zip(seg, seg[1:]): path += [tuple(a + t * q + n * o), tuple(a + t * q + n * o2)]
        prev = (tuple(b + n * seg[-1][2]), tuple(t))
    return path + [prev[0]]
def plain(first, last, o=0.): return offset(C[first:last + 1], o)
def offset(q, o):
    """The open plan line moved outwards by o, mitred."""
    q = np.array(q, float); d = np.diff(q, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[d[:, 1], -d[:, 0]]; r = [q[0] + n[0] * o]
    for i in range(1, len(q) - 1): r.append(np.array(meet(tuple(q[i - 1] + n[i - 1] * o), tuple(d[i - 1]), tuple(q[i] + n[i] * o), tuple(d[i]))))
    return [tuple(p) for p in [*r, q[-1] + n[-1] * o]]
def entablature(m, first, last, front=False):
    """Three bands, frieze, dentil-free cornice and the parapet with sunk panels; everything but the crown breaks forward over the pilasters."""
    a = ZT
    if FAR: p = plain(first, last, .13); skirt(m, p, [(0, a), (0, ZC - .5), (.70, ZC - .22), (.72, ZC)] + ([(0, ZC + .02), (.02, ZP), (-.35, ZP)] if not front else [(-.2, ZC)]), 'trim'); return
    p = broken(first, last); q = plain(first, last, .13)
    skirt(m, p, [(-.02, a), (.02, a), (.02, a + .10), (.05, a + .11), (.05, a + .20), (.10, a + .24), (.10, a + .29), (.0, a + .31), (0, ZC - .56), (.05, ZC - .54), (.07, ZC - .46), (.14, ZC - .42), (.14, ZC - .37), (-.02, ZC - .35)], 'trim')
    skirt(m, q, [(.0, ZC - .42), (.10, ZC - .38), (.14, ZC - .30), (.50, ZC - .27), (.52, ZC - .24), (.52, ZC - .13), (.56, ZC - .12), (.60, ZC - .05), (.66, ZC - .02), (.66, ZC), (-.02, ZC + .05)], 'trim')
    if front: return
    skirt(m, broken(first, last, .06, .02), [(.10, ZC + .0), (.10, ZC + .10), (.04, ZC + .30), (.0, ZC + .34), (0, ZP - .17), (.03, ZP - .15), (.09, ZP - .10), (.10, ZP - .02), (.08, ZP), (-.34, ZP), (-.34, ZC)], 'trim')
    for i in range(first, last):                                   # sunk panels and water spouts between the parapet posts
        F = Mesh(); y = 0; w = length(i); ps = PIL.get(i, []) + [(w, w)]
        for p0, p1 in ps:
            if p0 - y > .8: rings(F, rect(y + .16, p0 - .16, ZC + .42, ZP - .24), [(-.05, .045), (-.02, .055), (0, .024)], 'trim')
            if p1 > p0 + .5: [spout(F, q, ZC + .66) for q in ((p0 + p1) / 2,) if p1 - p0 < 1.4] or [spout(F, q, ZC + .66) for q in (p0 + .3, p1 - .3)]
            y = p1
        stand(m, F, C[i], C[i + 1]); [STAINS['A'].append((*offset([C[i], C[i + 1]], .09), y_, ZP - .1, R.uniform(.5, 1.1), R.uniform(.6, 1.))) for y_ in np.arange(.8, w - .5, 1.7)]
def barred(F, c, w, z0, z1):
    """Upper window of the south side: white sash behind a grille, moulded stone frame, small brackets with leaf drops at its shoulders."""
    r = rect(c - w / 2, c + w / 2, z0, z1); rings(F, r, frame(.27, .10, .34), 'trim', close='glass')
    if FAR: return
    sash(F, c - w / 2, c + w / 2, z0, z1, -.33, 1, 3, z1 - .75, 'white'); bars(F, c - w / 2, c + w / 2, z0, z1, -.08, max(5, round(w / .19)), 9)
    for s in (-1, 1): console(F, c + s * (w / 2 + .36), z1 + .22, .42, .20, .17)
def shelf(F, c, hw, z): slabz(F, c - hw, c + hw, z, .28, .46); STAINS_S.append((c, z - .28, hw * 1.3))
STAINS_S = []
def lower(F, c, w, z0, zs, za):
    """Tall arched opening with a grille under the shelf, carried by scrolled brackets."""
    p = arched(c, w, z0, zs, za); rings(F, p, frame(.26, .08, .40), 'trim', close='glass')
    if FAR: return
    for s in (-1, 1): console(F, c + s * (w / 2 + .30), za + .30, 1.05, .26, .34); box(F, 0, .30, c + s * (w / 2 + .30) - .17, c + s * (w / 2 + .30) + .17, za + .30, za + .52, 'trim', .02)
    r = (w * w / 4 + (za - zs) ** 2) / (2 * (za - zs)); bars(F, c - w / 2, c + w / 2, z0, zs, -.10, max(5, round(w / .16)), 5, zmax=lambda y: za - r + math.sqrt(max(r * r - (y - c) ** 2, 0)))
def cartouche(F, c, z, w, h):
    """Carved shield with garlands (over the side door)."""
    if FAR: return
    ball(F, (.12, c, z), (.10, .20, h * .42), 'trim', 10, 7); garland(F, (.12, c - .18, z + .16), (.10, c - w / 2, z - .02), .12, .065, 8); garland(F, (.12, c + .18, z + .16), (.10, c + w / 2, z - .02), .12, .065, 8)
    for s in (-1, 1): [kit.leaf(F, .10, c + s * (.12 + .12 * i), z + .18 - .05 * i, .4 * s, .55, 'trim') for i in range(3)]
def wall(F, w, z0, z1, holes, mat, tint=W, o=0., y0=0.): pane(F, rect(y0, w, z0, z1), holes, o, mat, tint)
def south(m):
    """Nave, wide middle part with the side door, short bay with the tablet, and the two yellow sides of the apse."""
    def side(i, base, wins=(), low=(), fields=(), foot=9.0, more=None, gap=None):
        F = Mesh(); w = length(i); holes = [rect(c - b / 2, c + b / 2, a, z) for c, b, a, z in wins] + [arched(*q) for q in low]
        if more: holes += more(F)
        wall(F, w, foot, ZT, holes if not FAR else [], 'stone')
        if not FAR or fields:
            for f in fields: hs = [h for h in holes if f[0] < min(p[0] for p in h) and max(p[0] for p in h) < f[1] and f[2] < min(p[1] for p in h)]; pane(F, rect(*f), [] if FAR else hs, .014, 'plaster', Y)
        for q in wins: barred(F, *q)
        for q in low: lower(F, *q)
        for p in PIL.get(i, []): pilaster(F, *p, base, ZN, ZT)
        for p, q in ((0, w),) if not gap or FAR else ((0, gap[0]), (gap[1], w)): skirt(F, [(0, p), (0, q)], [(.20, foot), (.20, base - .22), (.24, base - .20), (.24, base - .08), (.17, base - .02), (0, base)] if not FAR else [(.2, foot), (.2, base), (0, base)], 'stone')
        if gap and not FAR: box(F, 0, .20, *gap, foot, 12.44, 'stone', .02)
        if not FAR: STAINS['A'].extend([(C[i], C[i + 1], c, z, b, .9) for c, z, b in STAINS_S] + [(offset([C[i], C[i + 1]], .20)[0], offset([C[i], C[i + 1]], .20)[1], y, base - .23, 1.2, R.uniform(.4, .9)) for y in np.arange(.7, w, 1.5)])
        STAINS_S.clear(); stand(m, F, C[i], C[i + 1])
    z = 17.68
    side(1, ZB, [(2.67, 1.36, z, 20.0 - .1), (8.4, 1.85, z, 19.9), (14.9, 1.85, z, 19.9)], [(2.6, 1.25, 13.16, 16.2, 16.82), (8.3, 1.8, 13.16, 16.0, 16.82), (14.85, 1.8, 13.16, 16.0, 16.82)], [(.95, 3.78, ZB, ZT), (6.07, 9.78, ZB, ZT), (12.02, 17.18, ZB, ZT)], 8.5, lambda F: [shelf(F, 2.6, 1.35, 17.5), shelf(F, 8.35, 1.75, 17.5), shelf(F, 14.9, 1.75, 17.5)] and [])
    F = Mesh(); wall(F, length(2), 9, ZT, [], 'stone'); pilaster(F, 1.55, 2.5, ZB, ZN, ZT); stand(m, F, C[2], C[3])
    def door(F):
        y0, y1, a, b = 12.32, 13.92, 12.45, 16.0; r = rect(y0, y1, a, b); rings(F, r, frame(.34, .12, .34), 'trim', close='wood'); shelf(F, 13.1, 1.42, 17.2); c = (y0 + y1) / 2
        if not FAR:
            for s in (-1, 1): [kit.panel(F, -.34, *sorted((c + s * .06, c + s * .74)), p, q, .05, 'wood') for p, q in ((a + .15, a + 1.0), (a + 1.12, a + 2.55), (a + 2.68, b - .08))]
            box(F, -.34, -.28, c - .025, c + .025, a, b, 'wood', .01); cartouche(F, c, 16.72, 1.7, .75); slabz(F, c - 1.25, c + 1.25, 16.42, .08, .16); F.add([(.04, c - 1.05, 16.42), (.04, c + 1.05, 16.42), (.20, c + 1.25, 16.95), (.20, c - 1.25, 16.95)], [[0, 1, 2, 3]], 'trim')
        shelf(F, 5.6, 1.72, 17.5); return [r]
    side(3, 12.98, [(5.62, 1.55, 17.62, 19.88), (13.2, 1.2, 17.45, 19.85)], [(5.42, 1.55, 13.04, 16.0, 16.82)], [(1.2, 2.62, 13.0, 18.75), (3.76, 7.03, 12.98, ZT), (8.42, 10.02, 13.0, 18.75), (11.67, 11.96, 12.98, ZT), (14.26, 14.38, 12.98, ZT), (11.96, 14.26, 16.4, ZT)], 9.4, door, (11.95, 14.27))
    F = Mesh(); wall(F, math.dist(C[4], C[5]), 10, ZT, [], 'stone'); stand(m, F, C[4], C[5])
    def tablet(F):
        shelf(F, 1.3, 1.45, 17.28); r = rect(3.52, 3.95, 15.88, 18.5); rings(F, r, [(0, -.3), (0, .01)], 'trim', close='glass'); y0, y1 = .62, 1.78
        if not FAR:
            bars(F, 3.52, 3.95, 15.88, 18.5, -.05, 3, 10); box(F, 0, .06, y0, y1, 15.52, 16.40, 'trim', .012, tint=(1.1, 1.1, 1.1)); rings(F, rect(y0, y1, 15.52, 16.40), [(0, .06), (.02, .10), (.09, .12), (.13, .05), (.13, 0)], 'trim'); c = 1.2
            for zc, s in ((16.62, 1), (15.30, -1)): [kit.leaf(F, .07, c + d * .16, zc - s * .10, 1.2 * d, .62 * (1 - .12 * abs(d)), 'trim') for d in (-3, -2, -1, 0, 1, 2, 3)]; ball(F, (.10, c, zc), (.07, .13, .13), 'trim', 8, 6)
            for y in (.28, 2.12): console(F, y, 17.0, .78, .26, .34)
            for k in range(9): box(F, .06, .063, y0 + .10 + .02 * (k % 3), y1 - .10 - .03 * (k % 2), 16.28 - k * .085, 16.30 - k * .085, 'dark')
        return [r]
    side(5, 13.35, [(1.33, 1.42, 17.42, 19.80)], [], [(.02, 2.58, 13.40, ZT)], 10., tablet)
    side(6, 14.40, [], [], [(.96, 3.60, 14.42, ZT)], 10.5)
    def vent(F): r = rect(2.05, 2.65, 15.7, 16.3); rings(F, r, frame(.14, .05, .25), 'trim', close='glass'); bars(F, 2.05, 2.65, 15.7, 16.3, -.04, 3, 3); return [r]
    side(7, 14.90, [], [], [(1.15, 3.48, 14.92, ZT)], 11., vent)
    F = Mesh(); wall(F, 1.1, 11, ZT, [], 'stone'); wall(F, length(8), 20.0, ZT, [], 'stone', y0=1.1); pilaster(F, 0, 1.1, 14.9, ZN, ZT); stand(m, F, C[8], C[9])
    F = Mesh(); wall(F, 12, 20.0, ZP, [], 'plaster', Y); stand(m, F, C[9], (26.1, 11.1))             # north side above the lower wing
def corinthian(F, o, y, z, r):
    """Column capital: bell, two rows of leaves, four corner scrolls, curved plate, garlands."""
    if FAR: box(F, o - r * 1.4, o + r * 1.4, y - r * 1.4, y + r * 1.4, z, z + .95, 'trim'); return
    lathe(F, [(r, 0), (r + .05, .02), (r + .05, .07), (r, .10), (r * .98, .35), (r * 1.08, .65), (r * 1.3, .82)], (o, y, z), 'trim', 16)
    for k, zz, s, t in ((8, .10, 1.05, 0), (8, .36, 1.15, .5)): [kit.leaf(F, o + r * math.cos(a), y + r * math.sin(a), z + zz, a, s * 1.45, 'trim', (.96, .95, .92)) for a in (np.arange(k) + t) * math.tau / k]
    for a in np.arange(4) * math.pi / 2 + math.pi / 4: [ball(F, (o + r * q * math.cos(a), y + r * q * math.sin(a), z + h), k, 'trim', 7, 5) for q, h, k in ((1.45, .70, .13), (1.25, .60, .09), (1.62, .77, .08))]
    kit.loft(F, o, y, [(r * 1.95, .82), (r * 2.0, .88), (r * 2.05, .93), (r * 1.95, .95)], z, 4, .5, 'trim'); [volute(F, y + s * r * 1.32, z + .62, o - r * 1.2, o + r * 1.55, .19, s) for s in (-1, 1)]; garland(F, (o + r * 1.6, y - r * .85, z + .56), (o + r * 1.6, y + r * .85, z + .56), .22, .055); ball(F, (o + r * 1.5, y, z + .85), (.07, .09, .09), 'trim', 6, 5)
GZ, GP = (lambda z: float(np.interp(z, [22.07, 23.5, 27.09], [21.75, 23.45, 26.85]))), (lambda p: math.copysign(np.interp(abs(p), [0, 3, 3.9, 6.03], [0, 3.03, 4.02, 6.28]), p))      # photo 1744 is stretched; heights and widths of the gable corrected with 1757, 1534 and 1758
CURVE = [(0, 27.09), (.24, 26.73), (.50, 26.43), (.80, 26.21), (1.10, 26.11), (1.33, 26.18), (1.44, 26.38), (1.93, 26.25), (2.45, 26.0), (2.98, 25.65), (3.54, 24.82), (3.90, 24.34), (4.33, 24.20), (4.97, 23.79), (5.53, 23.14), (5.87, 22.51), (6.03, 22.07)]
INNER = [(0, 26.28), (.50, 25.80), (1.11, 25.43), (1.50, 25.56), (1.73, 25.86), (2.64, 25.44), (2.70, 25.03), (3.01, 24.60), (3.38, 23.93), (3.68, 24.08), (4.49, 23.75), (5.07, 23.05), (5.42, 22.31)]
def curve(q, groups):
    """Extra points on the arcs (Catmull-Rom); groups = first and last point of every arc, corners between them stay sharp."""
    if FAR: return q
    q = np.array(q, float); out = [tuple(q[0])]
    for i in range(len(q) - 1):
        g = next((g for g in groups if g[0] <= i < g[1]), None)
        if g:
            a, b, c, d = q[max(i - 1, g[0])], q[i], q[i + 1], q[min(i + 2, g[1])]
            out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in (1 / 3, 2 / 3)]
        out.append(tuple(q[i + 1]))
    return out
CURVE, INNER = curve(CURVE, [(0, 5), (6, 9), (9, 16)]), curve(INNER, [(0, 2), (2, 4), (9, 12)])
def west(m):
    """Limestone front with two free columns; y = 5.75 is the axis."""
    F = Mesh(); c = 5.75; w = length(0); d0 = arched(c, 2.40, 11.02, 14.93, 15.92); cw = arched(c, 1.72, 16.55, 19.23, 20.07); holes = [d0, cw]; k = 3.68
    rings(F, d0, [(0, -.55), (0, .05), (.05, .09), (.17, .09), (.19, .06), (.36, .06), (.40, .11), (.44, .09), (.44, -.01)], 'trim', close='wood'); rings(F, cw, [(0, -.45), (0, .03), (.10, .05), (.14, .10), (.24, .10), (.28, 0)], 'trim', close='curtain')
    for s in (-1, 1):
        y = c + s * k; sd = rect(y - .78, y + .78, 11.02, 14.48); sw = arched(y, 1.28, 16.55, 18.98, 19.31); holes += [sd, sw]; rings(F, sd, [(0, -.5), (0, .02), (.16, .04), (.20, .02), (.20, -.01)], 'trim', close='dark'); rings(F, sw, [(0, -.42), (0, .02), (.12, .05), (.15, .09), (.26, .09), (.30, 0)], 'trim', close='curtain')
        lace(F, y - .70, y + .70, 16.55, 17.36, .10); slabz(F, y - 1.0, y + 1.0, 16.53, .08, .24); slabz(F, y - .98, y + .98, 14.86, .18, .14)
        if FAR: continue
        sash(F, y - .64, y + .64, 16.55, 19.26, -.41, 2, 3, 18.60); box(F, -.42, -.36, y - .03, y + .03, 11.02, 14.48, 'iron'); box(F, -.44, -.36, y - .78, y + .78, 13.75, 13.85, 'iron')
        for q in np.linspace(-.72, .72, 13): box(F, -.42, -.38, y + q - .014, y + q + .014, 11.02, 14.46, 'iron')
        for z in (11.5, 11.9, 12.3): [tube(F, [(-.37, y + q + e * .06, z + f) for e, f in ((-1, 0), (0, .16), (1, 0), (0, -.16), (-1, 0))], .009, 'iron', 3) for q in np.linspace(-.66, .66, 12)]
        # sunk tablet with a curved crown, brackets under it; pointed crown with a shield over the window
        t = [(y - .78, 15.32), (y - .30, 15.32), (y - .12, 15.44), (y, 15.54), (y + .12, 15.44), (y + .30, 15.32), (y + .78, 15.32), (y + .78, 16.05), (y + .30, 16.05), (y + .22, 16.21), (y, 16.30), (y - .22, 16.21), (y - .30, 16.05), (y - .78, 16.05)]; rings(F, t, [(-.07, .015), (-.05, .05), (0, .06), (.03, .02), (.03, 0)], 'trim')
        a = np.linspace(0, math.pi, 13); sweep(F, [(y + .54, 16.10), (y + .34, 16.10), *((y + .28 * math.cos(b), 16.12 + .20 * math.sin(b)) for b in a), (y - .34, 16.10), (y - .54, 16.10)], [(0, -.01), (.13, -.01), (.15, .10), (.05, .10)], 'trim')
        for q in (-.60, .60): [box(F, 0, .13, y + q + e - .035, y + q + e + .035, 15.02, 15.17, 'trim', .01) for e in (-.08, 0, .08)]; box(F, 0, .16, y + q - .16, y + q + .16, 15.15, 15.22, 'trim', .01)
        sweep(F, [(y + .95, 19.80), (y + .55, 19.80), (y, 20.14), (y - .55, 19.80), (y - .95, 19.80)], [(0, -.01), (.13, -.01), (.13, .22), (.06, .18), (0, .10)], 'trim'); ball(F, (.12, y, 19.74), (.12, .24, .27), 'trim', 10, 7); [kit.leaf(F, .10, y + q * .11, 19.88, q * .8, .6, 'trim') for q in (-2, -1, 0, 1, 2)]
    lace(F, c - .98, c + .98, 16.55, 17.36, .22); slabz(F, c - 1.55, c + 1.55, 16.53, .16, .36)
    up = arched(c, 1.44, 20.34, 23.24, 23.56); a_, b_ = c - .72, c + .72
    pane(F, [(0, 9.), (w, 9.), (w, ZC), (b_, ZC), (b_, 20.34), (a_, 20.34), (a_, ZC), (0, ZC)] if not FAR else rect(0, w, 9., ZC), holes if not FAR else [], 0, 'stone')        # the upper window cuts through the cornice
    for y in (0, w - 1.12): pilaster(F, y, y + 1.12, 12.9, ZN, ZT, .14); box(F, 0, .24, y - .05, y + 1.17, 9, 12.9, 'stone', L(.02, 0))
    for s in (-1, 1):
        y = c + s * 2.07; o = .62; r = .385; box(F, 0, o + .50, y - .53, y + .53, 9.5, 12.72, 'stone', L(.02, 0)); around(F, y - .53, y + .53, o + .50, [(0, 12.70), (.06, 12.74), (.08, 12.84), (0, 12.88)] if not FAR else [(0, 12.7), (0, 12.88)]); kit.loft(F, o, y, [(.53 * 1.414, 0), (.53 * 1.414, .12)], 12.88, 4, .5, 'trim')
        lathe(F, [(r + .10, 0), (r + .13, .05), (r + .10, .12), (r + .05, .15), (r + .07, .22), (r + .02, .28)] if not FAR else [(r + .1, 0), (r, .3)], (o, y, 13.0), 'trim', L(20, 8)); lathe(F, [(r * q, h) for h, q in zip(np.linspace(0, ZN - 13.25, 7), (1, 1, .99, .97, .94, .90, .86))] if not FAR else [(r, 0), (r * .86, ZN - 13.25)], (o, y, 13.25), 'stone', L(24, 8)); corinthian(F, o, y, ZN + .02, r * .86)
        box(F, 0, .16, y - .62, y + .62, 12.88, ZT, 'stone', L(.012, 0)); box(F, 0, o + .42, y - .50, y + .50, ZT, ZC - .5, 'trim', L(.02, 0)); prof = [(0, ZC - .5), (.10, ZC - .44), (.14, ZC - .32), (.46, ZC - .27), (.50, ZC - .12), (.60, ZC - .03), (.60, ZC), (-.3, ZC + .04)]; around(F, y - .50, y + .50, o + .42, prof if not FAR else [prof[0], prof[4], prof[6], prof[7]]); kit.box(F, 0, o + .40, y - .5, y + .5, ZC - .02, ZC + .035, 'trim')
        if not FAR: around(F, y - .50, y + .50, o + .42, [(0, ZT), (.03, ZT + .10), (.10, ZT + .24), (.10, ZT + .29), (0, ZT + .31)]); box(F, 0, .10, c + s * 1.36 - .17, c + s * 1.36 + .17, 16.6, 19.95, 'trim', .015); console(F, c + s * 1.36, 19.95, .6, .26, .20)
    # upper window with quarter pediments in front of its balcony, tall frame up to the round window
    rings(F, up, [(0, -.45), (0, .16), (.10, .16), (.14, .22), (.30, .22), (.34, .12), (.34, -.01)], 'trim', close='curtain'); lace(F, c - .75, c + .75, 20.34, 21.02, .40); slabz(F, c - 1.55, c + 1.55, 20.32, .18, .52); zr = 24.58; n = L(18, 6); rd = [(c + .43 * math.cos(a), zr + .43 * math.sin(a)) for a in np.arange(n) * math.tau / n]
    rings(F, rd, [(0, -.30), (0, .16), (.08, .16), (.12, .26), (.22, .26), (.28, .18), (.28, -.01)], 'trim', close='curtain')
    if not FAR:
        sash(F, c - .72, c + .72, 20.36, 23.5, -.44, 2, 4, 22.92); sash(F, c - .86, c + .86, 16.55, 19.25, -.44, 2, 4); [box(F, -.29, -.26, c - .02, c + .02, zr - .43, zr + .43, 'white')]; [tube(F, [(-.27, c - .43 * math.cos(a), zr - .43 * math.sin(a)), (-.27, c + .43 * math.cos(a), zr + .43 * math.sin(a))], .02, 'white', 4) for a in (math.pi / 6, -math.pi / 6)]
        for a in (.62, 1.05, 1.57, 2.09, 2.52): tube(F, [(-.42, c, 19.22), (-.42, c + .84 * math.cos(a), 19.22 + .84 * math.sin(a))], .018, 'white', 4)
        for s in (-1, 1):
            a = np.linspace(.15, math.pi / 2 - .1, 8); q = [(c + s * (.72 + .85 * math.cos(b)), 20.34 + .85 * math.sin(b)) for b in a]; sweep(F, q if s > 0 else q[::-1], [(-.02, 0), (.12, 0), (.12, .44), (.05, .40), (-.02, .36)], 'trim'); garland(F, (.20, c + s * 1.17, 23.75), (.14, c + s * 1.17, 22.1), 0, .075, 12)
            e = [(1.44, 23.72), (1.20, 23.72), (1.0, 23.90), (.80, 24.25)]; e = [(c + s * p, z) for p, z in e]; sweep(F, e if s > 0 else e[::-1], [(0, -.01), (.10, -.01), (.10, .26), (.03, .22)], 'trim'); h = [(1.0, 24.95), (.80, 24.95), (.62, 25.12), (.35, 25.28), (0, 25.34)]; h = [(c + s * p, z) for p, z in h]; sweep(F, h if s > 0 else h[::-1], [(0, -.01), (.10, -.01), (.10, .30), (.03, .26)], 'trim')
        tube(F, [(.27, c - .20, 23.72), (.27, c - .20, 23.98), (.27, c, 23.82), (.27, c + .20, 23.98), (.27, c + .20, 23.72)], .03, 'trim', 5)
        # iron fan over the main door
        zs = 14.93; box(F, -.50, -.40, c - 1.2, c + 1.2, zs - .28, zs + .02, 'iron', .02); [tube(F, [(-.44, c, zs), (-.44, c + .98 * math.cos(a), zs + .95 * math.sin(a))], .014, 'iron', 4) for a in np.linspace(.12, math.pi - .12, 15)]
        for r in (.30, .55, .80): tube(F, [(-.43, c + r * 1.15 * math.cos(a), zs + r * math.sin(a)) for a in np.linspace(0, math.pi, 17)], .016, 'iron', 4)
        for s in (-1, 1):
            for z0, z1 in ((11.15, 12.0), (12.15, 13.3), (13.45, zs - .35)): kit.panel(F, -.55, *sorted((c + s * .08, c + s * 1.12)), z0, z1, .06, 'wood')
            slabz(F, *sorted((c + s * 1.22, c + s * 1.68)), zs + .02, .20, .16)
    # curved gable
    f = lambda q: [(c + GP(p), GZ(z)) for p, z in q]; top = f(CURVE)[::-1] + f([(-p, z) for p, z in CURVE[1:]]); inn = f(INNER)[::-1] + f([(-p, z) for p, z in INNER[1:]]); top, inn = (top, inn) if not FAR else (top[::2], inn[::3] + [inn[-1]] * (len(inn) % 3 != 1)); body = [(c - 6.28, ZC)] + ([(a_, ZC)] + up[2:][::-1] + [(b_, ZC)] if not FAR else []) + [(c + 6.28, ZC)] + [q for q in top if ZC + .02 < q[1]]
    kit.slab(F, body, [rd] if not FAR else [], -.95, 0, 'stone', edge='trim')
    if FAR: sweep(F, top, [(-.45, -.02), (.0, -.02), (.0, .45)], 'trim')
    else:
        sweep(F, top, [(-.50, .0), (.03, -.6), (.05, .46), (-.04, .50), (-.09, .42), (-.20, .40), (-.24, .30), (-.40, .22), (-.44, .12)], 'trim'); mid = [p for p in top if abs(p[0] - c) < 3.0]; sweep(F, mid, [(-.48, .1), (.06, .1), (.08, .72), (-.02, .76), (-.08, .66), (-.20, .62), (-.26, .50), (-.44, .36)], 'trim'); sweep(F, inn, [(-.09, -.01), (0, -.01), (0, .07), (-.05, .10)], 'trim')
        for s in (-1, 1): t = [(c + s * p, z) for p, z in ((2.85, 21.95), (4.25, 21.95), (4.25, 22.35), (3.9, 22.75), (3.35, 23.0), (3.0, 23.6), (2.85, 23.6))]; rings(F, t if s > 0 else ccw(t), [(-.12, .01), (-.09, .04), (0, .05), (.03, 0)], 'trim')
    for s in (-1, 1): y = c + s * 1.92; box(F, 0, .30, y - .47, y + .47, ZC, 25.02, 'stone', L(.015, 0)); L(1, 0) and around(F, y - .47, y + .47, .30, [(0, 24.80), (.05, 24.85), (.05, 24.95), (.14, 25.05), (.18, 25.2), (0, 25.25)])
    stand(m, F, C[0], C[1]); u = -.88
    kit.loft(m, u + .1, AX, [(.60, 25.9), (.60, 27.35), (.72, 27.42), (.72, 27.60), (.40, 27.66), (.36, 28.15), (.48, 28.22), (.48, 28.30), (.05, 28.32)] if not FAR else [(.6, 26), (.6, 27.5), (.4, 27.6), (.4, 28.05)], 0, 4, .5, 'trim'); cross(m, (u + .1, AX), 28.28, 1.55, .78)
    for v, z in ((AX + 5.02, 0), (AX - 5.02, 0)):
        kit.loft(m, u + .1, v, [(.50, 22.4), (.50, 24.35), (.60, 24.42), (.62, 24.52), (.05, 24.54)] if not FAR else [(.5, 22.4), (.5, 24.5), (0, 24.5)], z, 4, .5, 'trim'); vase(m, (u + .1, v), 24.52 + z, 1.95, FLAME); flames(m, (u + .1, v), 25.98 + z, 2.1)
def stairs(m):
    """Fifteen steps in two flights that open outwards, cheek walls, the two small terraces in front of the side doors, railings."""
    half = lambda u: float(np.interp(-u, [3.35, 4.7, 5.3, 6.8, 8.2, 9.4, 10.6], [1.95, 2.0, 2.1, 2.5, 3.15, 3.95, 4.7])); edge = [(-3.35, 11.0)]
    u, z = -3.35, 11.0
    for i in range(15):
        u2 = u - (.36 if i < 9 else .34); z2 = z - .15; a = half(u); q = .02
        m.add([(u, AX - a, z2), (u, AX + a, z2), (u, AX + a, z - q), (u, AX - a, z - q), (u + q, AX - a, z), (u + q, AX + a, z)], [[0, 3, 2, 1], [3, 4, 5, 2]], 'step')
        w = u2 - (1.5 if i == 8 else 0); b = half(w)                 # after nine steps a landing
        if i < 14: m.add([(u, AX - a, z2), (u, AX + a, z2), (w + q, AX + b, z2), (w + q, AX - b, z2)], [[0, 1, 2, 3]], 'step')
        u, z = (w, z2); edge.append((u, z))
    low = edge[-1]; kit.plate(m, [(-.9, AX - 6.1), (-3.35, AX - 5.2), (-3.35, AX + 6.0), (-.9, AX + 6.0)], 11.0, 'step')
    prof = lambda u: float(np.interp(-u, [3.35, 6.6, 8.1, 10.2], [11.42, 10.02, 9.95, 9.10]))
    for s in (-1, 1):
        us = np.linspace(-3.35, low[0] + .55, L(12, 4)); a = [(q, AX + s * half(q)) for q in us]; b = [(q, AX + s * (half(q) + .34)) for q in us]; n = len(us)
        for line, o in ((a, 0), (b, 1)): m.add([(*p, 7.8) for p in line] + [(*p, prof(p[0])) for p in line], [([i, i + 1, n + i + 1, n + i] if (s > 0) == (o == 0) else [i + 1, i, n + i, n + i + 1]) for i in range(n - 1)], 'stone')
        q = .05; c = [(x, y - s * q) for x, y in a]; d = [(x, y + s * q) for x, y in b]; z = [prof(x) for x in us]; cop = [[(*p, h) for p, h in zip(line, z)] for line in (c, d)]; top = [[(x, y, h + .10) for x, y, h in l] for l in cop]
        for l0, l1, f in ((cop[0], top[0], s > 0), (top[0], top[1], s > 0), (top[1], cop[1], s > 0)): m.add(l0 + l1, [([i, i + 1, n + i + 1, n + i] if f else [i + 1, i, n + i, n + i + 1]) for i in range(n - 1)], 'trim')
        e = a[-1]; g = b[-1]; kit.loft(m, (e[0] + g[0]) / 2 - .1, (e[1] + g[1]) / 2, [(.36, 7.9), (.36, prof(e[0]) + .05), (.42, prof(e[0]) + .10), (.42, prof(e[0]) + .20), (0, prof(e[0]) + .26)], 0, 4, .5, 'trim')
        railing(m, [((x + x2) / 2, (y + y2) / 2, prof(x) + .10) for (x, y), (x2, y2) in zip(a, b)], .98)
        F = Mesh(); y1 = AX + s * (half(-3.35)); y2 = AX + (6.0 if s > 0 else -5.2); p, q = ((-3.35, y2), (-3.35, y1)) if s > 0 else ((-3.35, y1), (-3.35, y2)); w = abs(y2 - y1); wall(F, w, 7.8, 11.05, [], 'stone'); slabz(F, -.15, w + .15, 11.16, .14, .12); stand(m, F, p, q)
        far = Mesh(); pp, qq = ((-.6, y2), (-3.35, y2)) if s > 0 else ((-3.35, y2), (-.6, y2)); wall(far, 2.75, 7.8, 11.05, [], 'stone'); slabz(far, -.1, 2.9, 11.16, .14, .12); stand(m, far, pp, qq); railing(m, [(-3.25, y1, 11.12), (-3.25, y2 - s * .1, 11.12), (-.95, y2 - s * .1, 11.12)], 1.0)
def dome(m):
    """Eight-sided lantern over the crossing with its red hipped roof."""
    k = [(23.65 - 5.05, 4.6 - 2.1), (23.65 - 2.0, 4.6 - 5.45), (23.65 + 2.0, 4.6 - 5.45), (23.65 + 5.05, 4.6 - 2.1), (23.65 + 5.05, 4.6 + 2.1), (23.65 + 2.0, 4.6 + 5.45), (23.65 - 2.0, 4.6 + 5.45), (23.65 - 5.05, 4.6 + 2.1)]; z0, z1 = 24.2, 28.72
    for i in range(8):
        a, b = k[i], k[(i + 1) % 8]; w = math.dist(a, b); F = Mesh(); c = w / 2; r = arched(c, 1.34, 26.15, 28.0, 28.24); wall(F, w, z0, z1, [r] if not FAR else [], 'stone')
        for y0, y1 in ((.40, c - .60), (c + .60, w - .40)): pane(F, rect(y0, y1, 25.55, 28.35), [], .012, 'plaster', Y)
        pane(F, rect(c - .62, c + .62, 25.55, 25.95), [], .012, 'plaster', Y); rings(F, r, [(0, -.26), (0, .03), (.10, .03), (.12, .07), (.24, .07), (.24, -.01)], 'trim', close='glass')
        if not FAR: sash(F, c - .67, c + .67, 26.15, 28.22, -.24, 2, 3, None); slabz(F, c - 1.02, c + 1.02, 26.05, .14, .13)
        stand(m, F, a, b)
    skirt(m, k, [(0, 28.28), (.05, 28.30), (.05, 28.42), (.12, 28.46), (.18, 28.56), (.28, 28.62), (.30, 28.70), (.0, 28.72)] if not FAR else [(0, 28.3), (.3, 28.7)], 'trim', closed=True)
    e = [tuple(q) for q in inset(np.array(k), -.42)]; top = (23.62, 4.70, 32.2); ze = 28.74; t = lambda q, h: (q[0] + (top[0] - q[0]) * h, q[1] + (top[1] - q[1]) * h, ze + (top[2] - ze) * h)
    for i in range(8): a, b = e[i], e[(i + 1) % 8]; tiles(m, [t(a, 0), t(b, 0), top], 'A', i not in (4, 5, 6), eave=(0,)); ridge(m, [t(a, .01), t(a, .97)], 'A')
    skirt(m, e, [(-.42, 28.68), (0, 28.735)], 'plain', (.35, .22, .16), True)
    lathe(m, [(.42, 0), (.42, .16), (.30, .22), (.16, .30), (.14, .42), (.22, .55), (.30, .75), (.26, .95), (.12, 1.15), (.09, 1.3), (.16, 1.38), (.10, 1.48), (.05, 1.62), (0, 1.80)] if not FAR else [(.4, 0), (.14, .4), (.3, .75), (0, 1.8)], (top[0], top[1], 32.08), 'trim', L(10, 5))
    # grey metal roof with standing seams, down to the south parapet
    o = [(18.6, 2.5), (21.65, -.85), (25.65, -.85), (28.70, 2.5)]; b = [(17.75, -2.95), (19.75, -2.95), (30.7, -2.45), (30.7, -1.25)]; P = lambda p, z: (*p, z); zt, zb = 25.14, 22.98
    for q in ([P(o[0], zt), P((17.75, 2.5), 24.3), P(b[0], zb), P(b[1], zb), P(o[1], zt)], [P(o[1], zt), P(b[1], zb), P(b[2], zb), P(o[2], zt)], [P(o[2], zt), P(b[2], zb), P(b[3], 23.35), P(o[3], zt)]):
        m.add(q, [list(range(len(q)))], 'metal')
        if FAR: continue
        q_ = np.array(q); lo = [q_[2], q_[3]] if len(q) == 5 else [q_[1], q_[2]]; hi = [q_[0], q_[4]] if len(q) == 5 else [q_[0], q_[3]]; n = max(2, round(np.linalg.norm(lo[1] - lo[0]) / .55))
        for i in range(n + 1): a, c = lo[0] + (lo[1] - lo[0]) * i / n, hi[0] + (hi[1] - hi[0]) * i / n; tube(m, [a + (0, 0, .015), c + (0, 0, .015)], .018, 'metal', 4, tint=(.8, .8, .8))
    m.add([(30.7, -2.95, 22.98), (30.7, -1.25, 23.35), (28.7, 2.5, 25.14), (28.7, 2.5, 23.6), (30.7, -1.25, 22.4), (30.7, -2.95, 22.4)], [[5, 4, 1, 0], [4, 3, 2, 1]], 'metal')
    kit.plate(m, [(30.5, -2.95), (33.0, -2.6), (33.0, -.5), (30.0, -.5)], 22.86, 'metal'); m.add([(18.6, 6.7, 25.1), (21.65, 10.05, 25.1), (25.65, 10.05, 25.1), (28.7, 6.7, 25.1), (29.5, 11.2, 22.9), (17.75, 11.2, 23.8)], [[1, 5, 4, 2][::-1], [0, 5, 1][::-1], [2, 4, 3][::-1]], 'metal')
def roofs(m):
    n0, s0 = .326, .529; z = 25.9; S = lambda u, v: (u, v, z - s0 * (AX - v)); N = lambda u, v: (u, v, z - n0 * (v - AX))
    tiles(m, [S(-.1, -.45), S(18.0, -.45), S(18.0, AX), S(-.1, AX)], 'A'); tiles(m, [N(18.0, AX), N(18.0, 11.1), N(-.1, 11.1), N(-.1, AX)], 'A', False); tiles(m, [N(4.5, 11.1), N(13.6, 11.1), N(13.6, 17.2), N(4.5, 17.2)], 'A', False)
    kit.plate(m, [(-.3, 11.0), (4.5, 11.0), (4.5, 17.2), (-.3, 17.2)], 21.85, 'metal'); h = N(4.5, 11.1)[2]; m.add([(4.5, 17.2, 21.85), (4.5, 11.1, 21.85), (4.5, 11.1, h), (-.1, 11.1, 21.85), (-.1, 11.1, h)], [[0, 1, 2], [1, 3, 4, 2]], 'plaster', tint=G)        # flat roof behind the parapet of the museum, so that no roof shows from the steps
    ridge(m, [(-.1, AX, z + .02), (18.5, AX, z + .02)], 'A'); a = (37.3, AX, 25.8); e = [None, (37.85, -.95, 22.82), (40.62, 2.72, 22.82), (40.62, 7.2, 22.82), (37.85, 10.85, 22.82), (28.7, 10.9, 22.8)]
    tiles(m, [(27., AX, 25.8), (27., -.95, 22.82), e[1], a], 'A'); tiles(m, [e[1], e[2], a], 'A'); tiles(m, [e[2], e[3], a], 'A'); tiles(m, [e[3], e[4], a], 'A', False); tiles(m, [e[4], e[5], (28.7, AX, 25.8), a], 'A', False); ridge(m, [(28.7, AX, 25.82), a], 'A'); [ridge(m, [(*q[:2], q[2] + .02), a], 'A') for q in e[1:5]]
    r = [(17.5, 14.5, 23.6), (36.8, 14.5, 23.6)]; tiles(m, [(17.5, 11.1, 22.75), (38.6, 11.1, 22.75), r[1], r[0]], 'A', False); tiles(m, [(38.6, 17.6, 22.7), (17.5, 17.6, 22.7), r[0], r[1]], 'A', False); tiles(m, [(38.6, 11.1, 22.75), (38.6, 17.6, 22.7), r[1]], 'A', False); m.add([(38.6, 11.1, 22.75), (40.2, 9.6, 21.3), (40.2, 17.6, 21.3), (38.6, 17.6, 22.7)], [[0, 1, 2, 3]], 'tile', tint=CLAY['A'], uv=[(0, .4), (0, 0), (2.3, 0), (2.0, .4)])
def wing(m):
    """Lower yellow wing to the east, its north side, and the plain museum wing beside the front."""
    F = Mesh(); a, b = (40.4, 7.95), (40.4, 17.95); w = 10.0; holes = []
    for y in (.45, 2.32, 4.55, 6.72):
        p = arched(y, 1.05, 18.93, 20.15, 20.39); holes.append(p); rings(F, p, frame(.20, .06, .25), 'trim', close='glass')
        if y == 6.72: q = arched(y, 1.05, 14.9, 17.0, 17.40)
        else: q = arched(y, 1.05, 16.36, 17.05, 17.40)
        holes.append(q); rings(F, q, frame(.20, .06, .25), 'trim', close='glass')
        if FAR: continue
        sash(F, y - .52, y + .52, 18.93, 20.35, -.24, 2, 3); slabz(F, y - .85, y + .85, 18.80, .10, .10); bars(F, y - .52, y + .52, q[0][1], 17.3, -.05, 4, 4)
        if y != 6.72: rings(F, rect(y - .52, y + .52, 14.95, 16.1), [(0, .012), (0, .05), (.18, .05), (.18, 0)], 'trim')
    wall(F, w, 11.5, 20.5, holes if not FAR else [], 'plaster', Y); box(F, 0, .05, w - .80, w, 11.5, 20.4, 'stone', L(.01, 0)); skirt(F, [(.0, 0), (0, w)], [(.10, 11.5), (.10, 14.82), (.0, 14.86)], 'stone')
    corner = [(40.4, 7.95), (40.4, 17.95), (17.5, 17.95)]
    skirt(m, corner, [(0, 20.38), (.05, 20.42), (.10, 20.56), (.28, 20.66), (.34, 20.76), (.34, 20.82), (0, 20.86)] if not FAR else [(0, 20.4), (.34, 20.8), (0, 20.86)], 'trim'); stand(m, F, a, b); F = Mesh(); wall(F, w, 20.84, 21.28, [], 'plaster', Y); stand(m, F, a, b); skirt(m, corner[:2], [(0, 21.26), (.06, 21.28), (.06, 21.40), (-.3, 21.42)], 'trim')
    if not FAR: from_lantern(m)
    def side(a, b, z0, z1, zs, step, tint=Y, corner=True):
        F = Mesh(); w = math.dist(a, b); n = max(1, round(w / step)); hs = []
        for z in zs:
            for i in range(n): r = arched((i + .5) * w / n, 1.05, z, z + 1.35, z + 1.55); hs.append(r); rings(F, r, frame(.18, .05, .22), 'trim', close='glass'); sash(F, (i + .5) * w / n - .52, (i + .5) * w / n + .52, z, z + 1.52, -.21, 2, 3)
        wall(F, w, z0, z1, hs if not FAR else [], 'plaster', tint); [box(F, 0, .05, y, y + .7, z0, z1, 'stone', L(.01, 0)) for y in ((0, w - .7) if corner else ())]; stand(m, F, a, b)
    side(corner[1], corner[2], 13, 20.5, (18.0,), 3.6); F = Mesh(); wall(F, 22.9, 20.8, 22.7, [], 'plaster', Y); stand(m, F, corner[1], corner[2]); side((17.5, 17.95), (17.5, 11.1), 13, 22.8, (), 9, corner=False); side((17.5, 11.1), (13.5, 11.1), 13, 23.8, (), 9, corner=False)
    side((13.5, 11.1), (13.5, 17.4), 13, 21.9, (17.5,), 3); side((13.5, 17.4), (-.6, 17.4), 9, 21.0, (17.5,), 3.5)
    F = Mesh(); w = 6.7; wall(F, w, 8.0, ZT, [], 'stone'); [pilaster(F, *p, 12.6, ZN, ZT, .12, cap=False) for p in ((0, .95), (5.55, 6.5))]                  # museum front: plain wall, two flat strips, small pointed crown
    if not FAR: sweep(F, [(4.3, 18.9), (4.0, 18.9), (3.3, 19.45), (2.6, 18.9), (2.3, 18.9)], [(0, -.01), (.12, -.01), (.12, .20), (.05, .16)], 'trim'); rings(F, rect(2.2, 4.4, 13.4, 18.6), [(0, .01), (.02, .05), (.14, .05), (.16, 0)], 'trim'); skirt(F, [(0, 0), (0, w)], [(.16, 8), (.16, 12.4), (.10, 12.55), (0, 12.6)], 'stone')
    stand(m, F, (-.6, 17.4), (-.6, 10.7)); q = [(13.5, 17.4), (-.6, 17.4), (-.6, 10.7)]; skirt(m, q, [(0, ZT), (.05, ZT + .1), (.10, ZT + .28), (0, ZT + .31), (0, ZC - .5), (.12, ZC - .40), (.16, ZC - .3), (.5, ZC - .26), (.52, ZC - .12), (.62, ZC - .02), (.62, ZC), (0, ZC + .05)] if not FAR else [(0, ZT), (0, ZC - .5), (.62, ZC - .2), (.62, ZC), (0, ZC)], 'trim'); skirt(m, q, [(0, ZC), (0, 22.35), (.05, 22.38), (.05, 22.46), (-.3, 22.48)], 'plaster', Y)
def from_lantern(m):
    """Street lantern on its scrolled arm at the lower wing."""
    from elements import lantern; F = Mesh(); lantern(F, 1.15, 3.7, 19.3, 1.25); tube(F, [(0, 3.7, 19.55), (.5, 3.7, 19.75), (1.1, 3.7, 20.05)], .02, 'iron', 5); stand(m, F, (40.4, 7.95), (40.4, 17.95))
def entab_a(m):
    entablature(m, 1, 9)
    F = Mesh(); c = 5.75; w = length(0)                                    # front: cut open in the middle for the upper window
    for y0, y1 in ((-.13, c - 1.25), (c + 1.25, w + .13)):
        p = [(0, ZT), (.02, ZT + .10), (.05, ZT + .20), (.10, ZT + .28), (0, ZT + .31), (0, ZC - .5), (.10, ZC - .40), (.14, ZC - .30), (.50, ZC - .27), (.52, ZC - .13), (.60, ZC - .04), (.66, ZC), (-.05, ZC + .04)]; run(F, [(o + .13, z) for o, z in p] if not FAR else [(.13, ZT), (.13, ZC - .5), (.79, ZC - .2), (.79, ZC), (0, ZC)], y0 - (.66 if y0 < 0 else 0), y1 + (.66 if y1 > w else 0), 'trim')
    stand(m, F, C[0], C[1])
A = {'front': [west], 'steps': [stairs], 'south': [south], 'cornice': [entab_a], 'roof': [roofs, dome], 'wing': [wing]}

# ================================================================ Santa Luzia
GABLE = [(0, 58.52), (.45, 58.08), (1.12, 57.63), (2.10, 57.24), (2.95, 56.88), (3.25, 56.62), (3.72, 56.36), (4.28, 55.82), (4.65, 55.35), (4.87, 55.02)]
GY = 45.0                                                       # garden
def eaves(m, path, z, d=.36, closed=False):
    """Coved plaster under the tiles, and the strip the tiles rest on."""
    prof = [(0, z - .46), (.05, z - .45), (.05, z - .38), (.10, z - .33), (.17, z - .20), (.27, z - .13), (.29, z - .08), (d, z - .06), (d, z), (-.1, z + .02)] if not FAR else [(0, z - .4), (d, z - .06), (d, z), (-.3, z + .15)]
    skirt(m, path, prof, 'plaster', G, closed)
def grille(F, c, w, z0, z1, za=None):
    """Window of the nave: broad flat stone frame, black grille of bars and level straps."""
    r = arched(c, w, z0, z1, za or z1); rings(F, r, [(0, -.32), (0, .05), (.01, .06), (.24, .06), (.25, .05), (.25, -.01)], 'trim', close='glass')
    if FAR: return r
    sash(F, c - w / 2, c + w / 2, z0, za or z1, -.30, 2, 4, None); bars(F, c - w / 2, c + w / 2, z0, z1, -.03, round(w / .17), round((z1 - z0) / .21), r=.013); return r
def blind(F, c, w, z0, z1):
    r = rect(c - w / 2, c + w / 2, z0, z1); rings(F, r, [(0, -.10), (0, .05), (.01, .06), (.24, .06), (.25, .05), (.25, -.01)], 'trim'); pane(F, r, [], -.10, 'plaster', G); return r
def plate_uv(F, pts, o, box_, mat='azulejo'):
    """Tile picture on the wall: outline pts, its share of the painted sheet box_ = (y0, y1, z0, z1, s0, s1, t0, t1)."""
    y0, y1, z0, z1, s0, s1, t0, t1 = box_; t = Mesh(); pane(t, pts, [], o, mat); uv = [(s0 + (s1 - s0) * (y - y0) / (y1 - y0), t0 + (t1 - t0) * (z - z0) / (z1 - z0)) for _, y, z in t.v]; F.add(t.v, t.f, mat, uv=uv); n = len(pts); p = ccw(pts); F.add([(0, *q) for q in p] + [(o, *q) for q in p], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'plain', tint=(.55, .52, .47))
SHEET = dict(paco=(0, 1, .72, 1), castle=(0, 1, .44, .72), oval=(0, .22, 0, .42), small=(.25, .55, .10, .42))        # where each picture lies on tex/church_azulejo_c.webp: s0, s1, t0, t1 (church_paint.py paints them there)
def crown(w, h, top, half):
    """Outline of a big panel: straight sides, little angels at the ends, a scrolled crown in the middle."""
    c = w / 2; e = w - .28; g = h + .02
    if FAR: q = [(w, h), (c + half, h + .06), (c + half * .55, top - .04)]
    else:                                                         # follows what surround() in church_paint.py draws there: wings and head of the angel, small scroll, the tall crown
        angel = [(w, h), (e + .25, h + .10), (e + .17, h + .02), (e + .08, h + .03), (e + .085, h + .08), (e + .05, h + .125), (e, h + .14), (e - .05, h + .125), (e - .085, h + .08), (e - .08, h + .03), (e - .17, h + .02), (e - .25, h + .10), (e - .28, g)]
        hump = [(c + half * 1.35 + .125 * math.cos(a), g + .125 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 8)]
        rise = [(c + half * (1.12 - .57 * t), h + .03 + (top - h - .13) * (t * t * (3 - 2 * t))) for t in np.linspace(0, 1, 9)]; dome = [(c + half * .55 * t, top - .10 * t * t) for t in (.75, .5, .25)]; q = angel + hump + rise + dome
    return [(0, 0), (w, 0), *q, (c, top), *[(w - y, z) for y, z in q[::-1]]]
def panel(F, y0, z0, w, h, top, half, key):
    s0, s1, t0, t1 = SHEET[key]; pts = [(y0 + a, z0 + b) for a, b in crown(w, h, top, half)]; plate_uv(F, pts, .022, (y0, y0 + w, z0, z0 + top, s0, s1, t0, t1))
def l_front(m):
    """White plaster front between stone corners, curved gable with the Maltese cross; y = 4.75 is the axis."""
    F = Mesh(); w, c = 9.5, 4.75; z0 = 43.4; d = arched(c, 1.62, 44.66, 48.42, 48.70); q = arched(c, 1.50, 50.0, 52.70, 52.95)
    rings(F, d, [(0, -.14), (0, .05), (.03, .07), (.20, .07), (.22, .10), (.30, .10), (.30, -.01)], 'trim', close='door'); rings(F, q, [(0, -.34), (0, .05), (.04, .07), (.20, .07), (.24, .11), (.34, .11), (.34, -.01)], 'trim', close='glass'); wall(F, w, z0, 55.0, [d, q] if not FAR else [], 'plaster', G)
    for y in (0, w - 1.06): box(F, 0, .12, y, y + 1.06, 45.95, 54.45, 'stone', L(.012, 0)); box(F, 0, .20, y - .06, y + 1.12, z0, 45.95, 'stone', L(.02, 0)); L(1, 0) and around(F, y, y + 1.06, .12, [(0, 53.32), (.05, 53.36), (.07, 53.46), (0, 53.50)])
    [box(F, 0, .07, a, b, z0, 45.35, 'plaster', L(.015, 0), tint=LOW) for a, b in ((1.06, c - 1.1), (c + 1.1, w - 1.06))]; box(F, 0, .95, c - 1.75, c + 1.75, 44.3, 44.66, 'trim', L(.03, 0))
    p = [(0, 54.30), (.05, 54.34), (.05, 54.42), (.10, 54.46), (.14, 54.58), (.34, 54.66), (.36, 54.80), (.44, 54.88), (.48, 55.0), (-.1, 55.04)]; p = p if not FAR else [(0, 54.4), (.48, 54.85), (.48, 55.0), (0, 55.0)]; skirt(F, [(.02, -.02), (.02, w + .02)], p, 'plaster', G)
    for y in (0, w - 1.06): skirt(F, [(.02, y - .02), (.14, y - .02), (.14, y + 1.08), (.02, y + 1.08)], [(a, b + .003) for a, b in p], 'plaster', G) if not FAR else None
    if not FAR:
        run(F, [(0, 53.34), (.04, 53.36), (.05, 53.44), (0, 53.47)], 1.06, w - 1.06, 'plaster', G)
        for s in (-1, 1): r = rect(*sorted((c + s * 1.18, c + s * 3.32)), 45.75, 52.85); pane(F, r, [], .035, 'plaster', G); rings(F, r, [(0, .035), (0, 0)], 'plaster', G); rings(F, rect(*sorted((c + s * .55, c + s * 3.3)), 53.62, 54.18), [(-.03, .004), (0, .03), (.02, 0)], 'plaster', G)
        for s in (-1, 1): [kit.panel(F, -.14, *sorted((c + s * .04, c + s * .74)), a, b, .05, 'door') for a, b in ((44.80, 45.75), (45.85, 47.25))]; kit.panel_poly(F, -.14, [(c + s * .04, 47.42), (c + s * .74, 47.42), (c + s * .74, 48.36), (c + s * .40, 48.50), (c + s * .04, 48.58)], .05, 'door'); ball(F, (-.07, c + s * .09, 45.95), (.04, .03, .05), 'iron', 6, 4); box(F, -.14, -.07, c + s * .09 - .02, c + s * .09 + .02, 45.95, 46.25, 'iron')
        box(F, -.14, -.07, c - .03, c + .03, 44.7, 48.65, 'door', .01); box(F, -.14, -.04, c - .8, c + .8, 47.28, 47.38, 'door', .015); sash(F, c - .75, c + .75, 50.0, 52.9, -.30, 3, 5, 52.0); rr = (.75 ** 2 + .25 ** 2) / (2 * .25); bars(F, c - .75, c + .75, 50.0, 52.55, .0, 8, 11, r=.014, zmax=lambda y: 52.95 - rr + math.sqrt(rr * rr - (y - c) ** 2))
        for s in (-1, 1): console(F, c + s * 1.02, 48.98, 1.15, .24, .26, False); box(F, 0, .10, *sorted((c + s * .82, c + s * 1.12)), 44.66, 47.8, 'trim', .015); box(F, .0, .10, *sorted((c + s * 1.09, c + s * 1.17)), 52.15, 52.9, 'trim', .02)
    slabz(F, c - 1.78, c + 1.78, 49.26, .30, .50)
    for s in (-1, 1): a = np.linspace(.05, 1.12, L(8, 3)); e = [(c + s * (.62 + 1.12 * math.cos(b)), 49.24 + .86 * math.sin(b)) for b in a]; sweep(F, e if s > 0 else e[::-1], [(-.10, 0), (.10, 0), (.10, .46), (.04, .44), (-.02, .36), (-.10, .32)], 'trim')
    top = [(c + p, z) for p, z in GABLE[::-1]] + [(c - p, z) for p, z in GABLE[1:]]; oval = [(c + .62 * math.cos(a), 55.98 + .92 * math.sin(a)) for a in np.arange(L(24, 8)) * math.tau / L(24, 8)]; kit.slab(F, [(c - 4.87, 54.98), (c + 4.87, 54.98)] + top, [], -1.35, 0, 'plaster', G)
    sweep(F, top, [(-.52, -.02), (.03, -1.36), (.05, .30), (-.05, .34), (-.10, .27), (-.20, .25), (-.24, .16), (-.42, .12)] if not FAR else [(-.4, -.02), (.02, -.02), (.02, .3)], 'plaster', G); rings(F, oval, [(-.10, .02), (-.08, .09), (-.02, .11), (.03, .08), (.03, 0)] if not FAR else [(-.1, .05), (.03, .05)], 'plaster', G)
    if not FAR:                                                   # cross with four forked arms that rise to a ridge
        for k in range(4):
            a = math.pi / 2 * k; u, v = np.array([math.cos(a) * .50, math.sin(a) * .76]), np.array([-math.sin(a) * .50, math.cos(a) * .76]); C0 = np.array([c, 55.98]); pt = lambda x, y, o: (o, *(C0 + u * x + v * y)); F.add([pt(.03, 0, .10), pt(1, .46, .03), pt(.80, 0, .10), pt(1, -.46, .03), pt(.04, .05, .02), pt(.04, -.05, .02), pt(1, .46, 0), pt(1, -.46, 0), pt(.80, 0, 0)], [[0, 2, 1], [0, 3, 2], [0, 1, 4], [0, 5, 3], [1, 2, 8, 6], [2, 3, 7, 8]], 'plaster', tint=G)
        for s in (-1, 1): e = [(c + s * p, z) for p, z in ((3.05, 55.35), (3.05, 56.02), (2.35, 56.42), (1.35, 56.80), (.72, 57.35))]; sweep(F, e if s > 0 else e[::-1], [(-.03, -.005), (0, -.005), (.0, .03), (-.03, .03)], 'plaster', G); run(F, [(0, 55.30), (.03, 55.31), (.03, 55.35), (0, 55.36)], *sorted((c + s * .85, c + s * 3.05)), 'plaster', G)
    stand(m, F, (-.6, 8.75), (-.6, -.75)); u = -.15
    kit.loft(m, u, 4.0, [(.58, 57.4), (.54, 58.25), (.62, 58.32), (.62, 58.42), (.05, 58.45)] if not FAR else [(.55, 57.4), (.55, 58.4), (0, 58.4)], 0, 4, .5, 'trim'); kit.loft(m, u, 4.0, [(.42, 58.42), (.31, 58.62), (.18, 58.90), (.15, 59.12), (.23, 59.28), (.38, 59.40), (.40, 59.52), (.05, 59.58)] if not FAR else [(.4, 58.4), (.18, 59), (.4, 59.5), (0, 59.58)], 0, 4, .5, 'trim'); cross(m, (u, 4.0), 59.55, 1.95, 1.0)
    if not FAR:
        for s in (-1, 1): a = np.linspace(-.6, 1.5 * math.pi, 14); tube(m, [(u + .05, 4 + s * (.72 + (.26 - .035 * i) * math.cos(b) * .8), 58.28 + (.26 - .012 * i) * math.sin(b)) for i, b in enumerate(a[:8])], .10, 'trim', 6, True); tube(m, [(u + .05, 4 + s * .85, 58.0), (u + .05, 4 + s * 1.25, 57.72), (u + .05, 4 + s * 1.75, 57.60), (u + .05, 4 + s * 2.0, 57.62)], [.20, .15, .12, .15], 'trim', 6, True)
def l_nave(m):
    """South wall of the nave with the oval picture, the lamp and the first big panel; west side of the transept; plain north side."""
    F = Mesh(); w = 8.6; hs = [grille(F, 2.75, 1.30, 48.80, 51.22), blind(F, 2.75, 1.30, 52.40, 54.22), grille(F, 7.62, 1.22, 48.80, 51.22), blind(F, 7.62, 1.22, 52.40, 54.22)]; wall(F, w, 43.4, 54.8, hs if not FAR else [], 'plaster', G); box(F, 0, .12, 0, 1.08, 45.95, 54.45, 'stone', L(.012, 0)); box(F, 0, .20, -.2, 1.14, 43.4, 45.95, 'stone', L(.02, 0)); box(F, 0, .05, 1.14, w, 43.4, 45.12, 'plaster', L(.01, 0), tint=LOW)
    skirt(F, [(.14, -.02), (.14, 1.10), (.0, 1.10)], [(0, 54.30), (.05, 54.34), (.05, 54.42), (.10, 54.46), (.14, 54.58), (.34, 54.66), (.36, 54.80), (.44, 54.88), (.48, 55.0), (-.1, 55.04)] if not FAR else [(0, 54.4), (.48, 55)], 'plaster', G); L(1, 0) and around(F, 0, 1.08, .12, [(0, 53.32), (.05, 53.36), (.07, 53.46), (0, 53.50)])
    panel(F, 1.16, 45.13, 7.40, 1.62, 2.02, 1.05, 'paco'); y, z = 5.25, 49.70; a = np.arange(L(40, 10)) * math.tau / L(40, 10); s0, s1, t0, t1 = SHEET['oval']; rr = 1 + .035 * np.cos(a * 10) + .05 * np.maximum(np.sin(a), 0) ** 12 + .05 * np.maximum(-np.sin(a), 0) ** 12; plate_uv(F, [(y + .66 * k * math.cos(b), z + 1.06 * k * math.sin(b)) for b, k in zip(a, rr)], .02, (y - .72, y + .72, z - 1.17, z + 1.17, s0, s1, t0, t1))
    if not FAR:
        tube(F, [(.02, y + .02, 52.0), (.45, y + .02, 52.02), (.85, y + .02, 52.22), (1.25, y + .02, 52.42), (1.52, y + .02, 52.40), (1.62, y + .02, 52.28), (1.56, y + .02, 52.2)], .018, 'iron', 5); tube(F, [(.02, y + .02, 51.05), (.10, y + .02, 51.25), (.55, y + .02, 51.62), (1.0, y + .02, 51.95), (1.35, y + .02, 52.38)], .014, 'iron', 5)
        for o, z_, r in ((.16, 51.12, .09), (.50, 51.88, .10), (.85, 52.03, .08), (.72, 51.58, .07)): tube(F, [(o + (r - .006 * i) * math.cos(b), y + .02, z_ + (r - .006 * i) * math.sin(b)) for i, b in enumerate(np.linspace(0, 1.6 * math.pi, 9))], .010, 'iron', 4)
        from elements import lantern; t = Mesh(); lantern(t, 1.60, 0, 0, 1.3); t2 = Mesh(); keep = [i for i, f in enumerate(t.f) if max(t.v[k][2] for k in f) < .95 * 1.3 * .66 + .01 and min(t.v[k][0] for k in f) > .9]; [t2.add([t.v[k] for k in t.f[i]], [list(range(len(t.f[i])))], t.m[i], t.s[i], tint=t.t[t.f[i][0]]) for i in keep]; F.join(t2, (0, y + .02, 49.75)); tube(F, [(1.60, y + .02, 50.55), (1.60, y + .02, 52.25)], .010, 'iron', 4)
        tube(F, [(.03, 2.0, 48.45), (.03, 2.1, 48.32), (.03, 8.55, 48.30)], .016, 'white', 5); box(F, .02, .18, 8.36, 8.55, 48.1, 48.35, 'iron', .01)
    stand(m, F, (-.6, -.6), (8.0, -.6)); eaves(m, [(.5, -.6), (8.0, -.6), (8.0, -4.4), (9.15, -4.4)], 54.78)
    F = Mesh(); w = 3.8; hs = [grille(F, 1.45, 1.24, 48.80, 51.22), blind(F, 1.45, 1.24, 52.40, 54.22)]; wall(F, w, 43.4, 54.8, hs if not FAR else [], 'plaster', G); box(F, 0, .05, 0, w, 43.4, 45.1, 'plaster', L(.01, 0), tint=LOW); box(F, 0, .05, w - .72, w, 45.1, 54.4, 'plaster', L(.01, 0), tint=G); L(1, 0) and around(F, w - .72, w + .05, .05, [(0, 53.26), (.05, 53.30), (.07, 53.37), (0, 53.40)]); stand(m, F, (8, -.6), (8, -4.4))
    F = Mesh(); wall(F, 8.6, 43.4, 54.8, [], 'plaster', G); stand(m, F, (8.0, 8.6), (-.6, 8.6)); eaves(m, [(8.0, 8.6), (-.5, 8.6)], 54.78)
def l_transept(m):
    S = [(9.0, 54.72), (9.5, 54.98), (10.2, 55.52), (12.65, 57.62), (15.2, 55.45), (16.2, 54.86), (17.1, 54.66)]       # line of the gable, lifted at both feet
    for a, b, f in (((8.0, -4.4), (17.4, -4.4), lambda u: u - 8), ((17.4, 12.2), (8.0, 12.2), lambda u: 17.4 - u)):
        F = Mesh(); line = [(f(u), z - .06) for u, z in S]; line = line if a[0] < b[0] else line[::-1]; e1 = line[-1]; kit.pane(F, [(0, 43.4), (9.4, 43.4), (9.4, 54.6), e1] + line[::-1][1:] + [(0, 54.6)], [], 0, 'plaster', G); box(F, 0, .05, 0, 9.4, 43.4, 45.1, 'plaster', L(.01, 0), tint=LOW)
        for y0, y1 in ((0, 1.15), (8.0, 9.0)) if a[0] < b[0] else ((.4, 1.4), (8.25, 9.4)): box(F, 0, .06, y0, y1, 45.1, 54.35, 'plaster', L(.01, 0), tint=G); L(1, 0) and around(F, y0, y1, .06, [(0, 53.26), (.05, 53.30), (.07, 53.37), (0, 53.40)])
        sweep(F, line[::-1], [(-.42, -.01), (-.02, -.01), (-.02, .30), (-.08, .28), (-.16, .20), (-.30, .10), (-.36, .05)] if not FAR else [(-.2, -.01), (.0, -.01), (.0, .3)], 'plaster', G); stand(m, F, a, b)
    F = Mesh(); wall(F, 3.6, 43.4, 54.8, [], 'plaster', G); stand(m, F, (8, 12.2), (8, 8.6)); eaves(m, [(9.1, 12.2), (8, 12.2), (8, 8.6)], 54.78); eaves(m, [(17.4, -4.4), (17.4, -.4)], 54.72); eaves(m, [(17.4, 9.0), (17.4, 12.2)], 54.72)
    for v0, v1 in ((-4.4, -.4), (9.0, 12.2)): F = Mesh(); wall(F, v1 - v0, 43.4, 54.8, [], 'plaster', G); stand(m, F, (17.4, v0), (17.4, v1))
def l_east(m):
    """Chancel, the low wing with the second panel, the low pieces on the street side."""
    F = Mesh(); w = 11.7; d = rect(.72, 2.06, 44.86, 47.60); g = rect(5.55, 6.95, 47.30, 49.02)
    rings(F, d, [(0, -.22), (0, .05), (.24, .05), (.24, -.01)], 'trim', close='door'); rings(F, g, [(0, -.25), (0, .03), (.12, .03), (.12, -.01)], 'trim', close='glass'); wall(F, w, 43.4, 51.8, [d, g] if not FAR else [], 'plaster', G); box(F, 0, .05, 2.4, w, 43.4, 44.83, 'plaster', L(.01, 0), tint=LOW); panel(F, 2.45, 44.84, 7.70, 1.72, 2.10, 1.1, 'castle')
    if not FAR:
        sash(F, 5.55, 6.95, 47.30, 49.02, -.23, 2, 3, None, 'door'); [box(F, .0, .16, y, y + .02, 47.1, 49.2, 'iron') if y in (5.28, 7.22) else box(F, .14, .16, y, y + .02, 47.1, 49.2, 'iron') for y in (5.28, 5.60, 5.92, 6.24, 6.56, 6.88, 7.22)]; [box(F, .14, .165, 5.28, 7.24, z, z + .02, 'iron') for z in (47.25, 48.1, 49.05)]; kit.panel(F, -.22, .80, 1.34, 45.0, 47.45, .04, 'door'); kit.panel(F, -.22, 1.44, 1.98, 45.0, 47.45, .04, 'door'); tube(F, [(.03, .1, 49.35), (.03, 4, 49.28), (.03, 8, 49.30), (.03, 11.6, 49.2)], .012, 'white', 4)
    stand(m, F, (14.5, -5.2), (26.2, -5.2)); F = Mesh(); wall(F, .8, 43.4, 51.8, [], 'plaster', G); stand(m, F, (14.5, -4.4), (14.5, -5.2)); eaves(m, [(14.5, -4.4), (14.5, -5.2), (26.2, -5.2), (26.2, .2)], 51.86, .28)
    F = Mesh(); r = arched(3.2, 1.0, 45.9, 47.4, 47.65); rings(F, r, frame(.2, .06, .25), 'trim', close='glass'); bars(F, 2.7, 3.7, 45.9, 47.4, -.04, 5, 5); wall(F, 5.4, 38., 51.8, [r] if not FAR else [], 'plaster', G); stand(m, F, (26.2, -5.2), (26.2, .2))
    def side(a, b, z0, z1, wins=(), tint=G, base=None, stains=False):
        F = Mesh(); hs = [rect(c - w / 2, c + w / 2, z, z + h) for c, w, z, h in wins]
        for (c, w, z, h), r in zip(wins, hs): rings(F, r, [(0, -.25), (0, .04), (.18, .04), (.18, -.01)], 'trim', close='glass'); sash(F, c - w / 2, c + w / 2, z, z + h, -.23, 2, 3, None, 'door')
        wall(F, math.dist(a, b), z0, z1, hs if not FAR else [], 'plaster', tint)
        if base: box(F, 0, .05, 0, math.dist(a, b), z0, base, 'stone', L(.012, 0), tint=(1.0, .80, .48))      # bare yellow stone under the plaster (photo 112)
        stand(m, F, a, b)
        if stains and not FAR: w = math.dist(a, b); STAINS['B'].extend([(offset([a, b], .06)[0], offset([a, b], .06)[1], y, z1 - .1, R.uniform(.7, 1.3), R.uniform(1.6, 3.2)) for y in np.arange(.6, w - .4, 1.3)])
    side((17.4, -.4), (25.5, -.4), 51.5, 54.8, [(6.4, 1.2, 53.0, 1.1)]); side((25.5, -.4), (25.5, 9.0), 38., 54.8); side((25.5, 9.0), (17.4, 9.0), 50, 54.8, [(2., 1.2, 52.7, 1.3), (5.8, 1.2, 52.7, 1.3)]); eaves(m, [(17.4, -.4), (25.5, -.4), (25.5, 9.0), (17.4, 9.0)], 54.78)
    side((25.5, 12.8), (17.4, 12.8), 42., 51.2, [(1.6, 1., 46.6, 1.6), (4.2, 1., 46.6, 1.6), (6.7, 1., 46.6, 1.6)], base=45.9, stains=True); side((25.5, 9.), (25.5, 12.8), 38, 51.2); eaves(m, [(25.5, 9.0), (25.5, 12.8), (17.4, 12.8)], 51.22, .28)
    F = Mesh(); wall(F, 5.3, 38, 48.8, [], 'plaster', (.86, .85, .82)); s0, s1, t0, t1 = SHEET['small']; y0, z0 = 1.7, 45.1; box(F, 0, .05, 0, 5.3, 38, 44.9, 'stone', L(.012, 0), tint=(1.0, .80, .48)); plate_uv(F, rect(y0, y0 + 1.96, z0, z0 + 1.4), .02, (y0, y0 + 1.96, z0, z0 + 1.4, s0, s1, t0, t1)); rings(F, rect(y0, y0 + 1.96, z0, z0 + 1.4), [(0, .02), (.0, .05), (.09, .06), (.10, 0)], 'trim'); stand(m, F, (29.5, 7.2), (29.5, 12.5)); side((29.5, 12.5), (25.5, 12.5), 38, 48.8, base=45.9, stains=True, wins=[(2, 1., 46.2, 1.4)]); eaves(m, [(29.5, 7.0), (29.5, 12.5), (25.5, 12.5)], 48.86, .28)
    side((28.0, 7.2), (29.5, 7.2), 38, 48.8); m.add([(28.0, 7.2, 48.8), (29.5, 7.2, 48.8), (28.0, 7.2, 49.31)], [[0, 1, 2]], 'plaster', tint=G)        # side towards the tower
    m.add([(29.5, 12.5, 48.8), (25.5, 12.5, 48.8), (25.5, 12.5, 50.15)], [[0, 1, 2]], 'plaster', tint=G); m.add([(25.5, 9.0, 51.2), (25.5, 12.8, 51.2), (25.5, 9.0, 52.45)], [[0, 1, 2]], 'plaster', tint=G)        # wall under the slopes of the two low roofs
def l_tower(m):
    """Bell tower: two tall white storeys with stone corners, open belfry with one arch on each side, urns, small iron cross."""
    K_ = [(24.2, 2.4), (28.2, 2.4), (28.2, 7.0), (24.2, 7.0)]; top = 60.55; sill, spring, crown_ = 57.05, 58.95, 59.68
    for i in range(4):
        a, b = K_[i], K_[(i + 1) % 4]; w = math.dist(a, b); c = w / 2; F = Mesh(); r = arched(c, 1.45, sill, spring, crown_); hs = [r]
        if i in (0, 1): s = rect(c - .18, c + .18, 50.6, 51.9); hs.append(s); rings(F, s, [(0, -.3), (0, .04), (.15, .04), (.15, -.01)], 'trim', close='dark')
        wall(F, w, 37.5, top, hs, 'plaster', G); rings(F, r, [(0, -.62), (0, .05), (.03, .06), (.26, .06), (.26, -.01)], 'trim'); wall(F, w - .62, 56.2, top, [r], 'plaster', (.62, .61, .58), -.62, .62)
        for y in (0, w - .86): box(F, 0, .10, y, y + .86, 37.5, 60.0, 'stone', L(.012, 0))
        for s in (-1, 1): box(F, -.62, .11, *sorted((c + s * .70, c + s * 1.04)), spring - .10, spring + .10, 'trim', L(.02, 0))
        if not FAR: [tube(F, [(-.12, y, sill), (-.12, y, sill + .95)], .012, 'iron', 4) for y in np.linspace(c - .72, c + .72, 9)]; tube(F, [(-.12, c - .74, sill + .95), (-.12, c + .74, sill + .95)], .02, 'iron', 4)
        stand(m, F, a, b); STAINS['B'].extend([] if FAR else [(offset([a, b], .11)[0], offset([a, b], .11)[1], y, z, .8, R.uniform(.8, 1.8)) for y, z in ((.5, 54.3), (w - .5, 54.3), (c, 54.4), (c, 60.), (.4, 60.), (w - .4, 60.), (c - .8, 56.3))])
    ring = lambda p: skirt(m, K_, p, 'plaster', G, True); ring([(.10, 56.12), (.16, 56.18), (.16, 56.62), (.10, 56.72)]); ring([(.10, 59.98), (.15, 60.02), (.15, 60.10), (.12, 60.12), (.12, 60.30), (.22, 60.42), (.42, 60.50), (.44, 60.66), (.52, 60.74), (.54, 60.84), (-.3, 60.90)] if not FAR else [(.1, 60.1), (.54, 60.6), (.54, 60.84), (-.3, 60.9)]); ring([(.10, 54.05), (.14, 54.10), (.14, 54.20), (.10, 54.24), (.10, 54.36), (.18, 54.46), (.36, 54.54), (.40, 54.72), (.44, 54.80), (.10, 54.94)] if not FAR else [(.1, 54.3), (.44, 54.7), (.1, 54.94)])
    kit.plate(m, K_, 60.88, 'trim'); kit.plate(m, K_, 57.0, 'trim', (.7, .7, .7)); t = Mesh(); pane(t, ccw(K_), [], 0, 'plaster', (.5, .49, .46), True); t.v = [(a, b, 60.2) for _, a, b in t.v]; m.join(t); cu, cv = 26.2, 4.7
    for x, y in K_: x += .12 if x < cu else -.12; y += .12 if y < cv else -.12; kit.loft(m, x, y, [(.34, 60.88), (.34, 61.10), (.22, 61.16), (.20, 61.30), (.42, 61.52), (.42, 61.64), (.24, 61.85), (.18, 62.15), (.27, 62.24), (.27, 62.32), (.12, 62.38), (.02, 62.55)] if not FAR else [(.34, 60.88), (.42, 61.55), (.18, 62.1), (0, 62.5)], 0, L(8, 4), .5, 'trim')
    kit.loft(m, cu, cv, [(1.75, 60.88), (1.75, 61.05), (1.45, 61.12), (1.62, 61.35), (1.55, 61.75), (1.15, 61.98), (.05, 62.04)] if not FAR else [(1.7, 60.88), (1.55, 61.75), (0, 62.04)], 0, 4, .5, 'plaster', G); cross(m, (cu, cv), 62.0, 1.35, .8, (.3, 1), .018)
    if not FAR:
        for du, dv in ((1.35, 0), (0, -1.6)): lathe(m, [(.36, 0), (.35, .05), (.27, .22), (.22, .48), (.19, .56), (.06, .62)], (cu + du, cv + dv, 58.05), 'bronze', 14); box(m, cu + du - .5, cu + du + .5, cv + dv - .06, cv + dv + .06, 58.7, 58.82, 'wood', .01, True)
def l_roofs(m):
    e = 54.80; ap = (12.65, 4.3, 60.95); r = 57.55; d = .42
    n0 = [(.55, -.6 - d, e), (7.9, -.6 - d, e), (9.6, 4.0, r), (.55, 4.0, r)]; tiles(m, n0, 'B', eave=(0,)); tiles(m, [(8.0, 8.6 + d, e), (.55, 8.6 + d, e), (.55, 4.0, r), (9.6, 4.0, r)], 'B', False); ridge(m, [(.6, 4.0, r + .02), (9.6, 4.0, r + .02)], 'B')
    for s, v0, g in ((1, -4.4 - .36, True), (-1, 12.2 + .36, False)):          # the two arms of the transept: ridge along v, west and east slopes lifted at the feet
        v1 = 1.2 if s > 0 else 7.4; q = [(8.0 - d, e), (9.2, 55.02), (10.2, 55.62), (12.65, 57.78)]; q2 = [(12.65, 57.78), (15.2, 55.60), (16.3, 54.98), (17.4 + d, 54.76)]
        for line, ev in ((q, 0), (q2, len(q2) - 2)):
            for i, ((u0, z0), (u1, z1)) in enumerate(zip(line, line[1:])): p = [(u0, v0, z0), (u0, v1, z0), (u1, v1, z1), (u1, v0, z1)]; p = p if s < 0 else p; tiles(m, p, 'B', g or line is q, eave=((0,) if line is q and i == 0 else (2,) if line is q2 and i == ev else ()))
        ridge(m, [(12.65, v0, 57.80), (12.65, v1, 57.80)], 'B'); [ridge(m, [(u, v0 + .08 * s, z + .02) for u, z in l], 'B') for l in (q[1:], q2)]
    k = [(*p, e) for p in ((7.60, -1.0), (17.7, -1.0), (17.7, 9.4), (7.60, 9.4))]          # steep pyramid over the crossing; its corners sit in the inner corners of the eaves
    for i in range(4): tiles(m, [k[i], k[(i + 1) % 4], ap], 'B', i in (0, 3)); ridge(m, [k[i], ap], 'B')
    if not FAR: lathe(m, [(.20, 0), (.22, .10), (.10, .22), (.05, .34), (0, .40)], (ap[0], ap[1], ap[2] - .05), 'clay', 8, tint=CLAY['B'])
    c0, c1 = (17.0, 4.3, 57.3), (21.9, 4.3, 57.3); a, b, c, f = (17.0, -.4 - d, e), (25.5 + d, -.4 - d, e), (25.5 + d, 9.0 + d, e), (17.0, 9.0 + d, e); tiles(m, [a, b, c1, c0], 'B', eave=(0,)); tiles(m, [b, c, c1], 'B', eave=(0,)); tiles(m, [c, f, c0, c1], 'B', False); ridge(m, [c0, c1], 'B'); [ridge(m, [(*p[:2], p[2] + .02), c1], 'B') for p in (b, c)]
    o = .34; w = 51.90; tiles(m, [(14.5 - o, -5.2 - o, w), (26.2 + o, -5.2 - o, w), (24.2, -.4, 53.7), (16.4, -.4, 53.7)], 'B', eave=(0,)); tiles(m, [(26.2 + o, -5.2 - o, w), (26.2 + o, .2, w), (24.2, -.4, 53.7)], 'B', eave=(0,)); tiles(m, [(14.5 - o, -4.3, w), (14.5 - o, -5.2 - o, w), (16.4, -.4, 53.7)], 'B', eave=(0,)); ridge(m, [(26.2 + o, -5.2 - o, w + .02), (24.2, -.4, 53.72)], 'B'); ridge(m, [(14.5 - o, -5.2 - o, w + .02), (16.0, -1.3, 53.4)], 'B')
    tiles(m, [(25.5 + o, 12.8 + o, 51.25), (17.4, 12.8 + o, 51.25), (17.4, 9.0, 52.5), (25.5 + o, 9.0, 52.5)], 'B', False, eave=(0,)); tiles(m, [(29.5 + o, 7.0, 48.9), (29.5 + o, 12.5 + o, 48.9), (25.5, 12.5 + o, 50.2), (25.5, 7.0, 50.2)], 'B', False, eave=(0,))
BUST = (678.38, -463.93, 47.26, 10)                               # top of the pedestal in world metres (photos 257, 212, 1081 together) and its turn; the pedestal itself is in view.py
def l_bust(m):
    """Bronze bust of Júlio de Castilho, sculpted by church_bust.py life size, a third larger here. Not in the far version."""
    if FAR: return
    from church_cams import FRAME, local
    d = np.load(HERE / 'church_bust.npz'); x, y, z, turn = BUST; u, v = local('B', x, y); w = math.radians(turn - FRAME['B'][1]); p = d['v'] * 1.35
    q = np.c_[u + p[:, 0] * math.cos(w) - p[:, 1] * math.sin(w), v + p[:, 0] * math.sin(w) + p[:, 1] * math.cos(w), z + p[:, 2]].tolist(); f = d['f'].astype(int); n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); under = n[:, 2] < -.6 * np.linalg.norm(n, axis=1)
    # one picture coordinate for all, or every face gets corners of its own (1 MB more); matt black below, where the walk would mirror the bright ground
    for take, mat in ((~under, 'patina'), (under, 'dark')): used, g = np.unique(f[take], return_inverse=True); m.add([q[k] for k in used], g.reshape(-1, 3).tolist(), mat, True, (d['c'][used] * .62).tolist() if mat == 'patina' else (1, 1, 1), [(0, 0)] * len(used))
B = {'bust': [l_bust], 'front': [l_front], 'nave': [l_nave], 'transept': [l_transept], 'east': [l_east], 'tower': [l_tower], 'roof': [l_roofs]}
