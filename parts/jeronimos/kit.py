# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes for the Jerónimos: everything of parts/carmo/kit.py (facades drawn as o out, y to the right, z up), plus late Gothic pieces of our own.
With --far every piece draws itself with far fewer faces (L(near, far))."""
import importlib.util, math, pathlib, sys
import numpy as np
_p = pathlib.Path(__file__).resolve().parents[1] / 'carmo/kit.py'; _s = importlib.util.spec_from_file_location('carmo_kit', _p); CK = importlib.util.module_from_spec(_s); _s.loader.exec_module(CK)
globals().update({k: v for k, v in vars(CK).items() if not k.startswith('__')})
FULL = [False]                                                       # True while the wing's ground floor is drawn: arches with full shoulders and a blunt point (photo 682)
def ogive(c, w, z0, zs, za, n=None, g=0., _pointed=CK.ogive):
    """Carmo's pointed opening, but a round arch stays round when g widens it (Carmo's turns pointed)."""
    if FULL[0]:
        n = n or L(22, 5); a = w / 2 + g; h = za - zs + 1.05 * g; t = np.linspace(0, 1, n + 1)[:, None]; q = np.array([(a, 0), (a, .60 * h), (.45 * a, h - (.24 if h < 1.2 * a else .42) * a), (0, h)]); s = (1 - t) ** 3 * q[0] + 3 * t * (1 - t) ** 2 * q[1] + 3 * t * t * (1 - t) * q[2] + t ** 3 * q[3]
        return [(c + a, z0)] + [(c + y, zs + z) for y, z in s] + [(c - y, zs + z) for y, z in s[-2::-1]] + [(c - a, z0)]
    if abs(za - zs - w / 2) > .02: return _pointed(c, w, z0, zs, za, n, g)
    n = n or L(8, 5); a = w / 2 + g; return [(c + a, z0)] + [(c + a * math.cos(t), zs + a * math.sin(t)) for t in np.linspace(0, math.pi, 2 * n + 1)] + [(c - a, z0)]
CK.ogive = ogive
G = -5.95                                                            # ground at the walls
DARK, GREY, WHITE = (.42, .41, .39), (.72, .71, .69), (1, 1, 1)

def south(m, src, v=0., u=0.): return stand(m, src, (u, v), (u + 1, v))        # y of the drawing = u
def west(m, src, u, v=0.): return stand(m, src, (u, v), (u, v - 1))            # y runs from north to south, y = v0 - v
def east(m, src, u, v=0.): return stand(m, src, (u, v), (u, v + 1))
def north(m, src, v, u=0.): return stand(m, src, (u, v), (u - 1, v))
def moved(m, src, o=0., y=0., z=0., k=1.): return m.join(src, (o, y, z)) or m
def rect(y0, y1, z0, z1): return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
def round_arch(c, w, z0, zs, n=None, g=0.): return ogive(c, w, z0, zs, zs + w / 2, n, g)
def poly(n, r, turn=.5): return [(r * math.cos((i + turn) * math.tau / n), r * math.sin((i + turn) * math.tau / n)) for i in range(n)]
def leaf(m, x, y, z, a, k=1., mat='dressed', tint=WHITE, _leaf=CK.leaf):
    """The curled leaf of the Carmo kit, softly shaded: a third of the points in the file."""
    n = len(m.s); _leaf(m, x, y, z, a, k, mat, tint); m.s[n:] = [True] * (len(m.s) - n)
CK.leaf = leaf
def curled(m, o, y, z, r, tint=WHITE, mat='dressed'):
    """Leaf of a hood: two curls rolled up towards each other over a small bud, r = half its width (photo 682)."""
    if FAR: return
    for s in (-1, 1):
        t = np.linspace(0, 1, 9); tube(m, [(o + .10 * r + .35 * r * k, y + s * r * (.50 + (.46 - .36 * k) * math.cos(-1.9 + 6.2 * k)), z + r * (.55 + (.46 - .36 * k) * math.sin(-1.9 + 6.2 * k))) for k in t], [r * (.20 - .07 * k) for k in t], mat, 5, False, tint)
    ball(m, (o + .15 * r, y, z + .95 * r), (.22 * r, .22 * r, .34 * r), mat, 6, 4, tint)
def bud(m, x, y, z, k=1., mat='dressed', tint=WHITE):
    """Small flower for a gable, 1 m high at k = 1; a tenth of a finial."""
    v = [(x + r * k * math.cos(a), y + r * k * math.sin(a), z + h * k) for r, h in ((.05, 0), (.05, .45), (.20, .62), (.10, .80)) for a in np.arange(5) * math.tau / 5] + [(x, y, z + k)]
    m.add(v, [[i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j] for i in range(3) for j in range(5)] + [[15 + j, 15 + (j + 1) % 5, 20] for j in range(5)], mat, True, tint)
def crocket(m, x, y, z, a, k, mat='dressed', tint=WHITE):
    """Knobbly leaf on an edge, leaning out towards the angle a."""
    if FAR: return
    leaf(m, x, y, z, a, k, mat, tint)
def finial(m, x, y, z, k=1., mat='dressed', tint=WHITE, n=None):
    """Stem with two rows of leaves and a bud: the flower on top of every hood; 1 m high at k = 1."""
    if FAR: loft(m, x, y, [(.05 * k, 0), (.20 * k, .30 * k), (.07 * k, .55 * k), (.13 * k, .72 * k), (0.01, 1. * k)], z, 4, 0, mat, tint); return
    loft(m, x, y, [(.055 * k, 0), (.05 * k, .22 * k), (.09 * k, .26 * k), (.045 * k, .32 * k), (.04 * k, .62 * k), (.075 * k, .66 * k), (.04 * k, .70 * k), (.07 * k, .84 * k), (.05 * k, .92 * k), (.005, 1. * k)], z, 6, .5, mat, tint)
    for h, s in ((.26, .62), (.60, .42)): [leaf(m, x, y, z + h * k, a, s * k, mat, tint) for a in np.arange(4) * math.pi / 2]
def spiral(m, x, y, z, r, h, turns=.6, mat='worn', tint=WHITE, tip=.02, leafy=True):
    """Slim spire with four shallow twisted ribs out of a wreath of leaves, ring near the tip: the pinnacles of wing and pavilion (photo 682)."""
    if FAR: loft(m, x, y, [(r * .85, 0), (tip, h)], z, 4, .5, mat, tint); return
    k, j = 9, 12; w = np.arange(j) / j * math.tau; v = []
    for i in range(k + 1): t = i / k; s = (r * .74 * (1 - t) ** 1.12 + tip) * (1 + .07 * np.cos(4 * w)); v += [(x + q * math.cos(e), y + q * math.sin(e), z + h * t) for q, e in zip(s, w + turns * t * math.tau)]
    m.add(v, [[i * j + a, i * j + (a + 1) % j, (i + 1) * j + (a + 1) % j, (i + 1) * j + a] for i in range(k) for a in range(j)] + [[k * j + a for a in range(j)]], mat, True, tint)
    if leafy: [leaf(m, x + r * q * math.cos(a), y + r * q * math.sin(a), z + r * e, a, r * 1.7, 'dressed', tint) for a in np.arange(8) * math.tau / 8 for q, e in ((.70, -.12),)]; leafy and [ball(m, (x + r * q * math.cos(a), y + r * q * math.sin(a), z + r * e), (r * .17, r * .17, r * .15), 'dressed', 6, 4, tint) for q, e, o in ((1.0, .40, 0), (.86, .56, .5)) for a in (np.arange(8) + o) * math.tau / 8]
def knop(m, x, y, z, k=1., mat='dressed', tint=WHITE):
    """Top of a slim spire: rings, a round knob held by leaves, a stem and a small bud; 1 m high at k = 1 (photo 682)."""
    if FAR: finial(m, x, y, z, k, mat, tint); return
    lathe(m, [(.07 * k, 0), (.15 * k, .04 * k), (.15 * k, .09 * k), (.07 * k, .13 * k), (.08 * k, .20 * k), (.17 * k, .30 * k), (.20 * k, .40 * k), (.15 * k, .50 * k), (.06 * k, .56 * k), (.05 * k, .72 * k), (.09 * k, .76 * k), (.05 * k, .80 * k), (.07 * k, .87 * k), (.01, 1. * k)], (x, y, z), mat, 8, tint); [ball(m, (x + .18 * k * math.cos(a), y + .18 * k * math.sin(a), z + .44 * k), (.075 * k, .075 * k, .085 * k), mat, 6, 4, tint) for a in np.arange(6) * math.pi / 3]
def spire(m, x, y, z, r, h, n=8, mat='dressed', tint=WHITE, k=1., every=.75, tip=.05):
    """Stone spire with crockets up its edges."""
    loft(m, x, y, [(r, 0), (tip, h)], z, n, .5, mat, tint)
    if FAR: return
    pale = tuple(c ** .3 for c in tint)                               # ribs stay white between darker fields (013)
    for a in (np.arange(n) + .5) * math.tau / n:
        roll(m, [(x + q * math.cos(a), y + q * math.sin(a), z + t) for q, t in ((r, 0), (tip, h))], .035 * k + .02, mat='dressed', tint=pale)
        for t in np.arange(every * .5, h - every * .4, every): q = r + (tip - r) * t / h + .03; e = .10 * k ** .5 * (1 - .35 * t / h); ball(m, (x + (q + .5 * e) * math.cos(a), y + (q + .5 * e) * math.sin(a), z + t), (e, e, e * 1.3), 'dressed', 6, 4, pale)      # round knobs close to the edge: pointed leaves read as saw teeth
def pinnacle(m, x, y, z, r, h, base=.0, mat='dressed', tint=WHITE, k=.45):
    """Small shaft (base high) with cap, crocketed point and bud."""
    if base: loft(m, x, y, [(r, 0), (r, base)], z, L(8, 4), .5, mat, tint)
    loft(m, x, y, [(r, 0), (r * 1.5, r * .5), (r * 1.5, r * .8), (r * .95, r * 1.2)] if not FAR else [(r * 1.3, 0), (r, r)], z + base, L(8, 4), .5, mat, tint); s = z + base + r * L(1.2, 1)
    if FAR: loft(m, x, y, [(r * .95, 0), (.02, h)], s, 4, .5, mat, tint); return
    loft(m, x, y, [(r * .9, 0), (r * .2, h * .86), (r * .42, h * .89), (r * .42, h * .93), (.01, h)], s, 4, 0, mat, tint)
    for t in np.arange(.12, .8, .17):
        for a in np.arange(4) * math.pi / 2: q = r * (.9 - .8 * t); leaf(m, x + q * math.cos(a), y + q * math.sin(a), s + h * t, a, k * (1 - .4 * t), mat, tint)
def cross_top(m, o, y, z, k=1., mat='dressed', tint=WHITE, turn=False):
    """Cross of Christ (flaring arms) that crowns the spires, in the plane of the facade."""
    t = Mesh(); a, b, c = .09 * k, .30 * k, .17 * k
    for r in range(4): w = r * math.pi / 2; q = [(a * .55, a * .55), (a * .55, a * .55 + .02), (b, c), (b, -c), (a * .55, -a * .55)]; prism(t, ccw([(p * math.cos(w) - s * math.sin(w), b + .02 + p * math.sin(w) + s * math.cos(w)) for p, s in ((0, a * .5), (0, -a * .5), (b, -c), (b, c))]), -.05 * k, .05 * k, mat, tint=tint); pane(t, [(p * math.cos(w) - s * math.sin(w), b + .02 + p * math.sin(w) + s * math.cos(w)) for p, s in ((0, -a * .5), (b, -c), (b, c), (0, a * .5))], [], -.05 * k, mat, tint, True)
    if turn: t.v = [(yy, -oo, zz) for oo, yy, zz in t.v]
    return moved(m, t, o, y, z)
def rope(m, pts, r, mat='dressed', tint=WHITE, pitch=4.4):
    """Twisted cable along 3D points."""
    p = np.asarray(pts, float)
    if FAR: tube(m, p, r, mat, 4, True, tint); return
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(s[-1] / max(r * 1.7, .07))); t = np.linspace(0, s[-1], n + 1); q = np.stack([np.interp(t, s, p[:, i]) for i in range(3)], 1)
    d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; up = np.array([0, 0, 1.]) if abs(d[:, 2]).mean() < .8 else np.array([1., 0, 0]); a = np.cross(up, d); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; c = np.cross(d, a); j = 6 if r < .07 else 8; v = []
    for i in range(n + 1):
        for g in range(j): w = g / j * math.tau; e = r * (1 + .16 * math.cos(3 * w - t[i] / (r * pitch) * math.tau)); v.append(q[i] + e * (math.cos(w) * a[i] + math.sin(w) * c[i]))
    m.add(v, [[i * j + g, i * j + (g + 1) % j, (i + 1) * j + (g + 1) % j, (i + 1) * j + g] for i in range(n) for g in range(j)] + [list(range(j))[::-1], [n * j + g for g in range(j)]], mat, True, tint)
def column(m, pts, z0, z1, mat='ashlar', tint=WHITE, top=True, pts1=None):
    """Upright block over a plan [(o, y)...] counterclockwise; pts1: another plan at the top (weatherings)."""
    n = len(pts); p1 = pts1 or pts; m.add([(*p, z0) for p in pts] + [(*p, z1) for p in p1], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + ([[n + i for i in range(n)]] if top else []), mat, tint=tint); return m
def half_oct(w, o, back=-.3, k=.3):
    """Plan of a buttress with cut corners."""
    c = min(k * w, o * .6); return [(back, w / 2), (back, -w / 2), (o - c, -w / 2), (o, -w / 2 + c), (o, w / 2 - c), (o - c, w / 2)]
def square(w, o, back=-.3): return [(back, w / 2), (back, -w / 2), (o, -w / 2), (o, w / 2)]
def hip(m, u0, u1, v0, v1, z0, z1, along='u', a=None, b=None, mat='tile', tint=WHITE):
    """Tiled roof over a rectangle; a, b: how far the hips run at the low and the high end (0 = gable)."""
    if along == 'v': t = Mesh(); hip(t, v0, v1, -u1, -u0, z0, z1, 'u', a, b, mat, tint); t.v = [(-y, x, z) for x, y, z in t.v]; m.join(t); return
    c = (v0 + v1) / 2; h = (v1 - v0) / 2; a, b = h if a is None else a, h if b is None else b; P = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0), (u0 + a, c, z1), (u1 - b, c, z1)]
    m.add(P, [[0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4]], mat, tint=tint)
def block(m, u0, u1, v0, v1, z0, z1, mat='ashlar', tint=WHITE, top=False): column(m, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z0, z1, mat, tint, top)
def circle(c, z, r, n=None): n = n or L(24, 10); return [(c + r * math.cos(a), z + r * math.sin(a)) for a in np.arange(n) * math.tau / n]
def rail(m, y0, y1, z0, z1, o=.0, t=.18, mat='dressed', tint=WHITE, unit=.52, kind='chain'):
    """Pierced parapet between two rails: a chain of upright and lying lozenges with a cross in each (photos 013, 682)."""
    h = z1 - z0; r0, r1 = .13, .15
    if FAR: slab(m, rect(y0, y1, z0, z1), [], o - t, o, mat, tuple(.80 * a for a in tint)); return
    box(m, o - t - .03, o + .05, y0, y1, z0, z0 + r0, mat, .02, True, tint); box(m, o - t - .04, o + .07, y0, y1, z1 - r1, z1, mat, .03, True, tint); n = max(1, round((y1 - y0) / unit)); w = (y1 - y0) / n; a, b = z0 + r0, z1 - r1; c = (a + b) / 2; q = (b - a) / 2; d = .055
    for i in range(n):
        y = y0 + w * (i + .5)
        for s in (-1, 1):                                             # two bent bars per unit, touching the rails and their neighbours
            for e in (-1, 1): P = [(y + s * w * .10, c + e * q), (y + s * w * .13, c + e * q * .55), (y + s * w * .30, c + e * q * .40), (y + s * w * .5, c + e * q * .40)]; plank(m, P, d, o - t, o, mat, tint)
        plank(m, [(y, c - q * .30), (y, c + q * .30)], d, o - t, o, mat, tint); plank(m, [(y - w * .17, c), (y + w * .17, c)], d, o - t, o, mat, tint)
        for s in (-1, 1): plank(m, [(y + s * w * .5, c - q * .42), (y + s * w * .5, c + q * .42)], d * .8, o - t, o, mat, tint)
def plank(m, pts, w, o0, o1, mat='dressed', tint=WHITE):
    """Flat bar of width w along a line of (y, z) points, from depth o0 to o1."""
    p = np.asarray(pts, float); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; q = np.c_[-t[:, 1], t[:, 0]] * w / 2; a, b = p + q, p - q; n = len(p); v = [(o1, *x) for x in a] + [(o1, *x) for x in b] + [(o0, *x) for x in a] + [(o0, *x) for x in b]
    f = []
    for i in range(n - 1): f += [[n + i, n + i + 1, i + 1, i], [i, i + 1, 2 * n + i + 1, 2 * n + i], [n + i + 1, n + i, 3 * n + i, 3 * n + i + 1], [2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i]]
    m.add(v, f, mat, tint=tint)
