# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Gothic shapes on top of parts/buildings/mesh.py. A facade is drawn as (o out, y to the right, z up) and then stood on its line in the church frame (u east, v north)."""
import math, sys, pathlib
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'buildings'))
from mesh import Mesh, box, run, prism, tube, lathe, inset, strip, arc, ball          # noqa: F401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'carved')); import carmo as carving          # noqa: E402  window, capitals and finial by the carved stone session
FAR = '--far' in sys.argv
def L(near, far): return far if FAR else near
RND = np.random.default_rng(1389)

CARVED = []          # stones of the statues session (parts/statues/cache/carmo_*.npz): name, u, v, z, direction it faces (degrees, 0 = +u, 90 = +v), scale. build.py places them
def stand(m, src, a, b):
    """Put a facade with its left end (seen from outside) at a, running towards b."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); t = Mesh(); t.join(src)
    t.v = [(a[0] + d[0] * y + d[1] * o, a[1] + d[1] * y - d[0] * o, z) for o, y, z in t.v]; m.join(t); return m
def out(m, src, c, deg):
    """Put a piece at c looking towards deg (0 = east, 90 = north)."""
    w = math.radians(deg); return stand(m, src, c, (c[0] - math.sin(w), c[1] + math.cos(w)))
def ogive(c, w, z0, zs, za, n=None, g=0.):
    """Pointed opening, counterclockwise from the lower right corner over the top to the lower left one; g widens it."""
    n = n or L(8, 5); a, h = w / 2 + g, za - zs + 1.25 * g; h = max(h, a); R = (a * a + h * h) / (2 * a); w1 = math.atan2(h, R - a)
    side = [(a - R + R * math.cos(t), zs + R * math.sin(t)) for t in np.linspace(0, w1, n + 1)]; return [(c + a, z0)] + [(c + y, z) for y, z in side] + [(c - y, z) for y, z in side[-2::-1]] + [(c - a, z0)]
def arch(c, w, zs, za, n=None, g=0.): return ogive(c, w, zs, zs, za, n, g)[1:-1]
def pane(m, line, holes, o, mat, tint=(1, 1, 1), flip=False):
    """Flat face with holes at depth o, looking out (flip: looking in)."""
    al = [np.asarray(r, float) for r in [line, *holes]]; p = np.vstack(al); f = []
    for a, b, c in tessellate_polygon([[Vector((*q, 0)) for q in r] for r in al]):
        s = (p[b][0] - p[a][0]) * (p[c][1] - p[a][1]) - (p[b][1] - p[a][1]) * (p[c][0] - p[a][0])
        if abs(s) > 1e-9: f.append([a, b, c] if (s > 0) != flip else [a, c, b])
    return m.add([(o, *q) for q in p], f, mat, tint=tint)
def ccw(r): r = [tuple(p) for p in r]; return r if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) > 0 else r[::-1]
def slab(m, line, holes=(), o0=-1., o1=0., mat='ashlar', tint=(1, 1, 1), edge=None, back=True):
    """Wall of any outline with openings right through it."""
    line = ccw(line); pane(m, line, holes, o1, mat, tint); back and pane(m, line, holes, o0, mat, tint, True); n = len(line)
    m.add([(o0, *q) for q in line] + [(o1, *q) for q in line], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], edge or mat, tint=tint)
    for h in holes: h = ccw(h)[::-1]; n = len(h); m.add([(o0, *q) for q in h] + [(o1, *q) for q in h], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], edge or mat, tint=tint)
    return m
def sweep(m, pts, sec, mat, tint=(1, 1, 1), closed=False, smooth=False, size=2.2):
    """Section [(r away from the opening, o out)...], counterclockwise, along a line of (y, z) points that runs counterclockwise round the opening."""
    p = np.asarray(pts, float); t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0); e = np.diff(p, axis=0); e = e / np.hypot(*e.T)[:, None]; t /= np.hypot(*t.T)[:, None]; k = np.ones(len(p))
    if not closed: k[1:-1] = 1 / np.maximum((t[1:-1] * e[1:]).sum(1), .5)
    q = np.c_[t[:, 1], -t[:, 0]] * k[:, None]; n, j = len(p), len(sec); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] / size; c = np.asarray([*sec, sec[0]], float); w = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))] / size
    v = [(o, *(p[i] + q[i] * r)) for i in range(n) for r, o in c]; uv = [(b, s[i]) for i in range(n) for b in w]; f = [[i * (j + 1) + a, i2 * (j + 1) + a, i2 * (j + 1) + a + 1, i * (j + 1) + a + 1] for i in range(n - (not closed)) for a in range(j) for i2 in [(i + 1) % n]]
    if not closed: f += [[a for a in range(j)], [(n - 1) * (j + 1) + a for a in range(j)][::-1]]
    return m.add(v, f, mat, smooth, tint, uv)
def opening(m, c, w, z0, zs, za, prof, mat='dressed', fill='leaded', sill=.35, tint=(1, 1, 1), n=None, back=None, shade=None):
    """Moulded jamb: prof = [(o, widening)...] from the wall face inwards; returns the hole the wall needs. fill closes it at the back; shade: a tone for each step of prof (dirt sits in the hollows)."""
    o0, oe = prof[0][0], prof[-1][0]; shade = shade if shade and not FAR else [1] * len(prof) if not shade else [sum(shade) / len(shade)]; prof = prof if not FAR or len(prof) < 3 else [prof[0], prof[-1]]
    rings = []
    for o, g in prof:
        r = ogive(c, w, z0, zs, za, n, g); lo = z0 - sill * (o - oe) / max(o0 - oe, .01); r[0], r[-1] = (r[0][0], lo), (r[-1][0], lo); rings.append((o, r))
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(rings[0][1]), axis=0).T))] / 3.3; w_ = 0; k = len(s)
    for (oa, a), (ob, b), sh in zip(rings, rings[1:], shade):         # the picture runs along the mouldings
        t_ = tuple(np.multiply(tint, sh)); w1 = w_ + math.hypot(oa - ob, a[1][0] - b[1][0]) / 3.3; m.add([(oa, *q) for q in a] + [(ob, *q) for q in b], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], mat, tint=t_, uv=[(w_, t) for t in s] + [(w1, t) for t in s]); w_ = w1; m.add([(oa, *a[-1]), (oa, *a[0]), (ob, *b[0]), (ob, *b[-1])], [[0, 1, 2, 3]], 'worn' if mat == 'crust' else mat, tint=t_)
    if fill: pane(m, rings[-1][1], [], oe, fill, tint=L((1, 1, 1), {'leaded': (.045, .045, .05), 'glass': (.045, .045, .05), 'door': (.17, .045, .035)}.get(fill, tint)) if fill not in ('plaster', 'lime') else back or tint)
    return rings[0][1]
def hood(m, c, w, zs, za, g, r=.07, o=.10, mat='dressed', drop=.0, tint=(1, 1, 1)):
    """Drip moulding round the head of an opening."""
    if FAR: return
    a = arch(c, w, zs, za, None, g); a = [(a[0][0], a[0][1] - drop)] + a + [(a[-1][0], a[-1][1] - drop)] if drop else a; sweep(m, a, [(0, -.02), (r * 2, -.02), (r * 1.6, o), (r * .5, o)], mat, tint)
    for y in (a[0][0], a[-1][0]): s = 1 if y > c else -1; box(m, -.02, o + .06, y + s * r - .13, y + s * r + .13, a[0][1] - .22, a[0][1] + .02, mat, .05, True, tint)
def loft(m, u, v, prof, z, n=8, turn=.5, mat='dressed', tint=(1, 1, 1)):
    """Rings [(radius, height)...] with n corners, stacked and closed on top."""
    w = (np.arange(n) + turn) * math.tau / n; k = len(prof); m.add([(u + r * math.cos(a), v + r * math.sin(a), z + h) for r, h in prof for a in w], [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(k - 1) for i in range(n)] + [[(k - 1) * n + i for i in range(n)]], mat, tint=tint)
def roll(m, pts, r, every=0, first=.5, mat='worn', tint=(1, 1, 1)):
    """Half-round shaft along 3D points, with a stone ring every so many metres (photo 357)."""
    p = np.asarray(pts, float); tube(m, p, r, mat, L(10, 4), True, tint)
    if FAR or not every: return
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for q in np.arange(first, s[-1] - .1, every): tube(m, [[np.interp(q + e, s, p[:, i]) for i in range(3)] for e in (-.035, -.022, .022, .035)], [r, r + .035, r + .035, r], 'dressed', 8, tint=tint)
def cluster(m, o, y, z, h, r, tint=(1, 1, 1)):
    """Late Gothic base: stepped eight-sided foot under a round shaft."""
    loft(m, o, y, [(r * a, h * b) for a, b in ((2.5, 0), (2.5, .20), (2.0, .27), (2.0, .48), (2.4, .54), (2.2, .66), (1.35, .78), (1.55, .84), (1.0, .93))], z, 8, tint=tint)
SOOTY = []         # (u, v, z, radius u, v, z, tone in the middle): places that are darker than the rest, for weather() in build.py
def fan(m, o, c, z, r, mat='door'):
    """Carved half rosette on a door: ribs from one point to a rim of round lobes (photo 478)."""
    if FAR: return
    n = 7; w = np.linspace(0, math.pi, n); [tube(m, [(o + .02, c, z), (o + .02, c + r * .86 * math.cos(a), z + r * .86 * math.sin(a))], .018, mat, 5) for a in w]
    e = [(c + r * (.86 + .10 * abs(math.sin(a * (n - 1)))) * math.cos(a), z + r * (.86 + .10 * abs(math.sin(a * (n - 1)))) * math.sin(a)) for a in np.linspace(0, math.pi, 37)]; tube(m, [(o + .02, *q) for q in e], .02, mat, 5); ball(m, (o + .02, c, z), (.03, .07, .07), mat, 6, 4)
def panel(m, o, y0, y1, z0, z1, h=.075, mat='door', tint=(1, 1, 1)):
    """Door panel: raised frame round a four-sided point."""
    c = ((y0 + y1) / 2, (z0 + z1) / 2); v = [(o + a, y, z) for d, a in ((0, 0), (.012, .028), (.045, .028), (.06, .004), (.10, .006)) for y, z in ((y0 + d, z0 + d), (y1 - d, z0 + d), (y1 - d, z1 - d), (y0 + d, z1 - d))] + [(o + h, *c)]
    m.add(v, [[a * 4 + i, a * 4 + (i + 1) % 4, a * 4 + 4 + (i + 1) % 4, a * 4 + 4 + i] for a in range(4) for i in range(4)] + [[16 + i, 16 + (i + 1) % 4, 20] for i in range(4)], mat, tint=tint)
def panel_poly(m, o, pts, h=.075, mat='door', tint=(1, 1, 1)):
    """The same for a panel of any convex outline (the ones under the arch of the front door)."""
    p = np.array(ccw(pts)); c = p.mean(0); n = len(p); m.add([(o + a, *(c + (q - c) * k)) for k, a in ((1, 0), (.97, .028), (.86, .028), (.82, .004), (.72, .006)) for q in p] + [(o + h, *c)], [[a * n + i, a * n + (i + 1) % n, a * n + n + (i + 1) % n, a * n + n + i] for a in range(4) for i in range(n)] + [[4 * n + i, 4 * n + (i + 1) % n, 5 * n] for i in range(n)], mat, tint=tint)
def studs(m, o, pts, r=.022): [loft_out(m, o, y, z, r) for y, z in pts if not FAR]
def loft_out(m, o, y, z, r): m.add([(o, y - r, z - r), (o, y + r, z - r), (o, y + r, z + r), (o, y - r, z + r), (o + r, y, z)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'door')
def leaf(m, x, y, z, a, k=1., mat='dressed', tint=(1, 1, 1)):
    """One curled stone leaf, 30 cm high at k = 1, growing up and leaning out towards the angle a."""
    P = lambda t, d, h: (x + k * (d * math.cos(a) - t * math.sin(a)), y + k * (d * math.sin(a) + t * math.cos(a)), z + k * h)
    m.add([P(-.09, 0, 0), P(.09, 0, 0), P(-.17, .07, .17), P(.17, .07, .17), P(-.09, .19, .30), P(.09, .19, .30), P(-.05, .24, .22), P(.05, .24, .22), P(0, .05, .02), P(0, .12, .18), P(0, .23, .32)], [[0, 8, 9, 2], [8, 1, 3, 9], [2, 9, 10, 4], [9, 3, 5, 10], [4, 10, 6], [10, 5, 7], [10, 7, 6], [4, 5, 3, 2]], mat, tint=tint)
def skirt(m, path, prof, mat='dressed', tint=(1, 1, 1), closed=False):
    """Moulding profile [(o, z)...] from bottom to top along a plan line that has the building on its left; mitred corners."""
    p = np.asarray(path, float); d = np.roll(p, -1, 0) - p; d /= np.hypot(*d.T)[:, None] + 1e-9; a, b = np.roll(d, 1, 0), d.copy()
    if not closed: a[0], b[-1] = d[0], d[-2]
    na, nb = np.c_[a[:, 1], -a[:, 0]], np.c_[b[:, 1], -b[:, 0]]; h = na + nb; h /= np.maximum((h * na).sum(1), .5)[:, None]; k = len(prof); n = len(p)
    v = [(*(p[i] + h[i] * o), z) for i in range(n) for o, z in prof]; m.add(v, [[i * k + j, i2 * k + j, i2 * k + j + 1, i * k + j + 1] for i in range(n - (not closed)) for i2 in [(i + 1) % n] for j in range(k - 1)], mat, tint=tint)
    if not closed:                                                   # ends; a profile that stands on the ground needs its inner foot too
        for i, s in ((0, 1), (n - 1, -1)): m.add([*v[i * k:(i + 1) * k], (*(p[i] + h[i] * prof[-1][0]), prof[0][1])], [list(range(k + 1))[::s]], mat, tint=tint)
def meet(p, d, q, e):
    """Where the line p + t d crosses q + s e."""
    D = d[0] * -e[1] + e[0] * d[1]; r = (q[0] - p[0], q[1] - p[1]); t = (r[0] * -e[1] + e[0] * r[1]) / D; return (p[0] + d[0] * t, p[1] + d[1] * t)
def trace(cor, butts, z):
    """Plan line at height z round walls (corners) and their buttresses: {corner: (angle, half width, [(o, z)...])}."""
    path = []
    for i, c in enumerate(cor):
        if i not in butts: path.append(c); continue
        g, hw, prof = butts[i]; w = math.radians(g); n, t = (math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w)); P = [(o, h) for o, h in prof if o > 0]; o = next((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(P, P[1:]) if a[1] <= z <= b[1] and b[1] > a[1]), P[-1][0] if z > P[-1][1] else P[0][0])
        l, r = [(c[0] + s * hw * t[0], c[1] + s * hw * t[1]) for s in (-1, 1)]
        if i: a = cor[i - 1]; path.append(meet(l, n, c, (c[0] - a[0], c[1] - a[1])))
        path += [(l[0] + n[0] * o, l[1] + n[1] * o), (r[0] + n[0] * o, r[1] + n[1] * o)]
        if i < len(cor) - 1: a = cor[i + 1]; path.append(meet(r, n, c, (a[0] - c[0], a[1] - c[1])))
    return path
def ragged(pts, amp=.35, step=.45, course=.38, seed=0):
    """Broken wall top between points (y, z): stones missing course by course."""
    r = np.random.default_rng(seed); res = []; step *= L(1, 1.6)
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / step)); res.append(tuple(a)); z = a[1]
        for i in range(1, n):
            t = (i + r.uniform(-.45, .45)) / n; y = a[0] + (b[0] - a[0]) * t; zn = a[1] + (b[1] - a[1]) * t + r.uniform(-amp, amp * .6) * r.choice((.3, 1., 1.6))
            if not FAR and abs(b[1] - a[1]) < 3 * abs(b[0] - a[0]): res.append((y - .02 * np.sign(b[0] - a[0]), z + r.uniform(-.04, .04)))
            res.append((y, zn)); z = zn
        if not FAR and abs(b[1] - a[1]) < 3 * abs(b[0] - a[0]): res.append((b[0] - .02 * np.sign(b[0] - a[0]), z))
    return res + [tuple(pts[-1])]
def plate(m, pts, z, mat, tint=(1, 1, 1)):
    """Horizontal face, (u, v) points; z may be one height or a function of (u, v)."""
    t = Mesh(); pane(t, ccw(pts), [], 0, mat, tint); f = z if callable(z) else lambda u, v: z; t.v = [(y, w, f(y, w)) for o, y, w in t.v]; m.join(t); return m
def stair(m, y0, y1, o0, z0, o1, z1, mat='dressed', tint=(1, 1, 1)):
    """Steps climbing from (o0, z0) to (o1, z1)."""
    n = max(1, round(abs(z1 - z0) / .165)); P = [(o0, z0)]
    for i in range(n): a = o0 + (o1 - o0) * i / n; P += [(a, z0 + (z1 - z0) * (i + 1) / n), (o0 + (o1 - o0) * (i + 1) / n, z0 + (z1 - z0) * (i + 1) / n)]
    P += [(o1, min(z0, z1) - .3), (o0, min(z0, z1) - .3)]; run(m, P[::1] if o1 > o0 else P, y0, y1, mat, tint, 1e9)
