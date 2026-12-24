# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of the Sé in the church frame of place.py (u east along the nave, v north). Measures: NOTES-se.md.
Walls are laid stone by stone (Part.wall): every stone is its own face with its own piece of tex/se_blocks and its own colour, so nothing repeats; a dark joint wall 3 cm behind closes the cracks. With --far the same calls make flat walls."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'carmo')]
import kit
from kit import FAR, L, Mesh, box, run, prism, tube, lathe, inset, strip, ball, stand, out, ogive, pane, slab, sweep, loft, leaf, skirt, plate, ccw
import se_paint
R = np.random.default_rng(1147)
def table(lo, hi, seed): return np.r_[4, 4 + np.cumsum(np.random.default_rng(seed).uniform(lo, hi, int(50 / lo)))]
BIG, SMALL = table(.34, .47, 5), table(.26, .35, 6)          # heights of the courses; one table for all walls, so they meet at the corners
ATLAS = {}
for k_, row_, x0_, x1_ in se_paint.layout(): ATLAS.setdefault(k_, []).append((row_, x0_, x1_))
WEAR = dict(worn=(.50, .24, .16, .10), front=(.34, .34, .22, .10), dry=(.25, .10, .10, .55), rough=(.38, .34, .24, .04))          # shares of the surfaces: worn, layer, pits, smooth

def clip(p, a, b, s=1):
    """Part of the convex polygon p on the left (s 1) or right (s -1) of the line a -> b."""
    c = s * ((b[0] - a[0]) * (p[:, 1] - a[1]) - (b[1] - a[1]) * (p[:, 0] - a[0])); r = []; n = len(p)
    for i in range(n):
        j = (i + 1) % n
        if c[i] >= 0: r.append(p[i])
        if (c[i] > 0) != (c[j] > 0) and c[i] * c[j] < 0: r.append(p[i] + (p[j] - p[i]) * c[i] / (c[i] - c[j]))
    return np.array(r) if len(r) > 2 else np.zeros((0, 2))
def area(p): return 0 if len(p) < 3 else .5 * abs(float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])))
def minus(p, h):
    """Convex polygon minus a convex hole: a few convex pieces."""
    q = p
    for a, b in zip(h, np.roll(h, -1, 0)): q = clip(q, a, b) if len(q) else q
    if area(q) < 2e-4: return [p]
    res = []; q = p
    for a, b in zip(h, np.roll(h, -1, 0)):
        c = clip(q, a, b, -1)
        if area(c) > 2e-4: res.append(c)
        q = clip(q, a, b)
        if not len(q): break
    return res
def Y(a, b):
    """World u or v (the one the wall runs along) -> metres from a."""
    d = np.subtract(b, a); k = int(abs(d[1]) > abs(d[0])); l = np.hypot(*d); return lambda w: (w - a[k]) / d[k] * l
def rect(y0, y1, z0, z1): return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]

class Part:
    """One object pair: stones (own faces, own flat light map) and everything carved (kit.Mesh)."""
    def __init__(s): s.m = Mesh(); s.P, s.UV, s.LM, s.S, s.stones, s.charts, s.stains = [], [], [], [], [], [], []
    def chart(s, w, h): s.charts.append((w, h)); return len(s.charts) - 1
    def new(s, c, n, zone): s.stones.append((*c, *n, zone)); return len(s.stones) - 1
    def cell(s, w, wear):
        """A stone of the sheet about as wide as w."""
        k = R.choice(('worn', 'layer', 'pits', 'smooth'), p=WEAR[wear]); c = ATLAS[k]; e = np.array([abs(math.log((x1 - x0) / w)) for _, x0, x1 in c]) + R.uniform(0, .22, len(c)); return c[int(e.argmin())]
    def face(s, pts, uv, chart, lm, sid): s.P.append(np.asarray(pts, float)); s.UV.append(np.asarray(uv, float) / se_paint.SHEET); s.LM.append((chart, np.asarray(lm, float))); s.S.append(sid)
    def quad(s, q, zone='', wear='worn', chart=None, lm=None):
        """One stone from four points: lower left, lower right, upper right, upper left, seen from outside."""
        q = np.asarray(q, float); w, h = np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3]), np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1]); w, h = max(w / 2, .02), max(h / 2, .02)
        if FAR: s.m.add(q, [[0, 1, 2, 3]], 'wall'); return
        if h > w * 1.2: q = np.roll(q, 1, 0); w, h = h, w; lm = np.roll(lm, 1, 0) if lm is not None else None
        n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n) + 1e-9; row, x0, x1 = s.cell(w * .40 / max(h, .25), wear); f = min(1, w / h * .4 / (x1 - x0) * 1.6) if w < h else 1; x1 = x0 + (x1 - x0) * f; z = row * se_paint.ROW
        if chart is None: chart, lm = s.chart(w, h), [(0, 0), (w, 0), (w, h), (0, h)]
        s.face(q, [(x0, z), (x1, z), (x1, z + .4), (x0, z + .4)], chart, lm, s.new(q.mean(0), n, zone))
    def wall(s, a, b, line, holes=(), zone='', wear='worn', tab=BIG, o=0., c0=0, c1=0, nxt=None, plain=False, putlog=0.):
        """Stone wall from a to b (plan points, seen from outside left to right). line: (z0, z1) or a convex outline in (y, z). holes: convex outlines. c0, c1: broken edge at that end; nxt: where the next wall ends."""
        a, b = np.array(a, float), np.array(b, float); D = b - a; l = float(np.hypot(*D)); d = D / l; n = np.array([d[1], -d[0]]); box_ = not np.ndim(line[0]); line = np.array(rect(0, l, *line) if box_ else ccw(line), float); holes = [np.array(ccw(h), float) for h in holes]
        at = lambda y, z, e=0.: (a[0] + d[0] * y + n[0] * (o + e), a[1] + d[1] * y + n[1] * (o + e), z)
        holes = [h for h in holes if len(h)]; t = Mesh(); plain = plain or FAR; pane(t, line, holes, o if plain else o - .03, 'wall' if plain else 'joint'); stand(s.m, t, a, b)
        if plain: return s
        z0, z1 = line[:, 1].min(), line[:, 1].max(); y0, y1 = line[:, 0].min(), line[:, 0].max(); ch = s.chart(l + .2, z1 - z0); hb = [(*h.min(0), *h.max(0)) for h in holes]
        for i in range(max(0, int(np.searchsorted(tab, z0)) - 1), len(tab) - 1):
            za, zb = tab[i], tab[i + 1]
            if za >= z1 - 1e-6: break
            cut = lambda p, c: (.010 + .035 * (abs(math.sin(p[0] * 91.7 + p[1] * 47.3 + i * 12.9898)) ** 5)) * c; e0, e1 = cut(a, c0), cut(b, c1); y = y0; h = zb - za
            ys = [y0]; first = R.uniform(.35, 1.0)
            while ys[-1] < y1 - 1e-6:
                w = first if len(ys) == 1 else float(np.clip(R.normal(.68, .20), .34, 1.15)) * h / .40; first = 0; rest = y1 - ys[-1] - w; ys.append(y1 if rest < .30 else ys[-1] + w)
            for ya, yb in zip(ys, ys[1:]):
                ja, jb = max(ya, y0 + e0 if box_ else y0), min(yb, y1 - e1 if box_ else y1); p = np.array(rect(ja, jb, max(za, z0), min(zb, z1)), float)
                if not box_:
                    for q0, q1 in zip(line, np.roll(line, -1, 0)): p = clip(p, q0, q1) if len(p) else p
                ps = [p] if area(p) > 1e-3 else []
                for hole, (hy0, hz0, hy1, hz1) in zip(holes, hb):
                    if hy0 < jb and hy1 > ja and hz0 < zb and hz1 > za: ps = [r for q in ps for r in minus(q, hole)]
                if not ps: continue
                row, x0, x1 = s.cell(yb - ya, wear); e = float(np.clip(R.normal(0, .0025), -.006, .006)) - (.014 if R.random() < .03 else 0); tilt = R.normal(0, .003); sid = s.new(at((ya + yb) / 2, (za + zb) / 2), (*n, 0), zone); zr = row * se_paint.ROW
                for q in ps: s.face([at(y_, z_, e + tilt * (z_ - za) / h) for y_, z_ in q], np.c_[x0 + (q[:, 0] - ya) / (yb - ya) * (x1 - x0), zr + (q[:, 1] - za) / h * .4], ch, q - (0, z0), sid)
                if yb == y1 and e1 and nxt is not None:                                  # the broken edge, part of the corner stone
                    g = np.subtract(nxt, b); g = g / np.hypot(*g) * e1; A, B, zl, zh = at(y1 - e1, 0), (b[0] + g[0], b[1] + g[1]), max(za, z0), min(zb, z1); s.face([(A[0], A[1], zl), (*B, zl), (*B, zh), (A[0], A[1], zh)], [(x1 - .05, zr), (x1 - .012, zr), (x1 - .012, zr + .4), (x1 - .05, zr + .4)], ch, [(l + .05, zl - z0), (l + .12, zl - z0), (l + .12, zh - z0), (l + .05, zh - z0)], sid)
        for _ in range(R.poisson(putlog * l * (z1 - z0) / 10)):                          # square holes of the old scaffolding
            y, z = R.uniform(.4, max(.5, l - .4)), tab[np.searchsorted(tab, R.uniform(z0 + 1, max(z0 + 1.1, z1 - 1)))]
            if not any(h[0] - .3 < y < h[2] + .3 and h[1] - .3 < z < h[3] + .3 for h in hb): q = Mesh(); q.add([(o + .009, y + i, z + j) for i, j in ((-.06, .01), (.06, .01), (.055, .13), (-.05, .14))], [[0, 1, 2, 3]], 'dark'); stand(s.m, q, a, b)
        return s
    def chain(s, path, z0, z1, holes={}, closed=False, skip=(), **k):
        """Walls along a plan line with the building on its left; outer corners get a broken edge. holes: {number of the wall: f(Y) -> outlines}."""
        p = [np.array(q, float) for q in path]; n = len(p); m = n if closed else n - 1; X = lambda a, b: a[0] * b[1] - a[1] * b[0]
        turn = lambda i: 0 if not closed and not 0 < i % n < n - 1 and i in (0, n - 1) else int(X(p[i % n] - p[i % n - 1], p[(i + 1) % n] - p[i % n]) > 1e-6)
        for i in range(m):
            if i in skip: continue
            a, b = p[i], p[(i + 1) % n]; s.wall(a, b, (z0, z1), holes[i](Y(a, b)) if i in holes else (), c0=turn(i), c1=turn(i + 1), nxt=p[(i + 2) % n] if closed or i + 2 < n else None, **k)
    def put(s, src, a, b): stand(s.m, src, a, b)
    def stain(s, a, b, z, k=1., h=(.6, 2.6), w=(.35, 1.1)):
        """Dark water runs hanging from height z, about k per metre and a half of wall."""
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if not FAR: s.stains += [(a, b, R.uniform(.2, max(.25, l - .2)), z, min(l * .8, R.uniform(*w)), R.uniform(*h)) for _ in range(R.poisson(k * l / 1.5))]
    def ring(s, a, b, c, zs, r0, r1, o=.006, n=23, zone='', wear='front', w0=0., w1=math.pi):
        """Arch stones between two radii on the face of a wall."""
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); f = np.array([d[1], -d[0]]); at = lambda r, w: (*(a + d * (c + r * math.cos(w)) + f * o), zs + r * math.sin(w))
        if FAR: t = np.linspace(w0, w1, 9); strip(s.m, [at(r1, w) for w in t], [at(r0, w) for w in t], 'wall'); return
        ch = s.chart(r1 * (w1 - w0), r1 - r0); t = np.linspace(w0, w1, n + 1)
        for i in range(n):
            row, x0, x1 = s.cell((r1 - r0) * .9, wear); z = row * se_paint.ROW; m = (t[i] + t[i + 1]) / 2; sid = s.new(at((r0 + r1) / 2, m), (*f, 0), zone)
            for g, h, v in ((t[i], m, 0), (m, t[i + 1], .2)): s.face([at(r0, g), at(r1, g), at(r1, h), at(r0, h)], [(x0, z + v), (x1, z + v), (x1, z + v + .2), (x0, z + v + .2)], ch, [(r1 * (g - w0), 0), (r1 * (g - w0), r1 - r0), (r1 * (h - w0), r1 - r0), (r1 * (h - w0), 0)], sid)
        if o > 0: strip(s.m, [at(r1, w) for w in np.linspace(w0, w1, 2 * n + 1)], [tuple(np.array(at(r1, w)) - (*(f * (o + .03)), 0)) for w in np.linspace(w0, w1, 2 * n + 1)], 'dressed')
    def barrel(s, a, b, c, zs, r, o0, o1, n=23, zone='', wear='front', size=.75):
        """Underside of a round arch or vault, from depth o1 (outer) back to o0."""
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); f = np.array([d[1], -d[0]]); at = lambda o, w: (*(a + d * (c + r * math.cos(w)) + f * o), zs + r * math.sin(w)); t = np.linspace(0, math.pi, L(n, 8) + 1)
        if FAR: strip(s.m, [at(o1, w) for w in t], [at(o0, w) for w in t], 'wall'); return
        ch = s.chart(o1 - o0, r * math.pi)
        for i in range(n):
            y = [o0]; k = 0
            while y[-1] < o1 - 1e-6: w = size * R.uniform(.55, 1.4); y.append(o1 if o1 - y[-1] - w < .25 else y[-1] + w)
            m = (t[i] + t[i + 1]) / 2
            for p, q in zip(y, y[1:]):
                row, x0, x1 = s.cell(q - p, wear); z = row * se_paint.ROW; sid = s.new(at((p + q) / 2, m), (*(-d * math.cos(m)), -math.sin(m)), zone); e = R.uniform(0, .004) if zone == 'porch' else 0
                for g, h, v in ((t[i], m, 0), (m, t[i + 1], .2)): s.face([at(q, g), at(q, h), at(p, h), at(p, g)], [(x1, z + v), (x1, z + v + .2), (x0, z + v + .2), (x0, z + v)], ch, [(q - o0, g * r), (q - o0, h * r), (p - o0, h * r), (p - o0, g * r)], sid)

# ---- carved pieces, drawn in the facade frame (o out, y right, z up)
STONE = 'dressed'
def turn(m, c, prof, mat=STONE, n=None, tint=(1, 1, 1), smooth=True):
    """Round moulding on a wall: profile [(r, o)...] from outside in, turned round c = (y, z)."""
    n = n or L(72, 16); w = np.arange(n) * math.tau / n; m.add([(o, c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for r, o in prof for a in w], [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in range(len(prof) - 1) for i in range(n)], mat, smooth, tint)
def capital(m, o, y, z, r, h, leaves=8, tint=(1, 1, 1), slab_=True):
    """Leafy capital with its top at z; r: radius of the shaft under it."""
    if FAR: return
    b = h * .72; lathe(m, [(r, 0), (r * 1.3, .012), (r * 1.3, .035), (r * 1.02, .045), (r * 1.08, b * .45), (r * 1.55, b * .85), (r * 1.75, b)], (o, y, z - h), STONE, 10, tint)
    k = b / .30 * .62
    for i in range(leaves): w = math.tau * i / leaves; leaf(m, o + r * .95 * math.cos(w), y + r * .95 * math.sin(w), z - h + .045 + (b * .30 if i % 2 else 0), w, k * (1 if i % 2 else .9), STONE, tint)
    if h > .5: [ball(m, (o + r * 1.95 * math.cos(w), y + r * 1.95 * math.sin(w), z - h * .28 - r * .42), (r * .52, r * .52, r * .52), STONE, 6, 4, tint) for w in np.arange(4) * math.pi / 2 + math.pi / 4]      # curled corners under the slab, only on the capitals seen from near (porch, rose arch, portal)
    if slab_: loft(m, o, y, [(r * 2.35, 0), (r * 2.75, h * .10), (r * 2.75, h * .28)], z - h * .28, 4, .5, STONE, tint)
def base(m, o, y, z, r, h=.30, tall=0., tint=(1, 1, 1)):
    if FAR: return
    if tall: loft(m, o, y, [(r * 2.1, 0), (r * 2.1, tall - .05), (r * 1.8, tall)], z, 8, .5, STONE, tint); z += tall
    else: loft(m, o, y, [(r * 2.5, 0), (r * 2.5, h * .35)], z, 4, .5, STONE, tint); z += h * .35; h *= .65
    lathe(m, [(r * 1.75, 0), (r * 1.9, h * .2), (r * 1.7, h * .42), (r * 1.25, h * .55), (r * 1.5, h * .75), (r * 1.35, h * .9), (r, h)], (o, y, z), STONE, 10, tint)
def shaft(m, o, y, z0, z1, r, tint=(1, 1, 1)): lathe(m, [(r, z0), (r, z1)], (o, y, 0), STONE, L(10, 4), tint)
def orders(m, c, sill, steps, deep, r=.085, rolls=True, caps=.34, tall=0., n=None, bands=False, tint=(1, 1, 1)):
    """Stepped round arches on columns. steps: [(half width, springing, top)...] from outside in, each deep metres behind the last. Returns the last line and its depth."""
    n = n or L(12, 4); lines = [ogive(c, 2 * h, sill, s, t, n) for h, s, t in steps]; o = 0.
    for i, (p, st) in enumerate(zip(lines, steps)):
        o1 = o - deep; strip(m, [(o, *q) for q in p], [(o1, *q) for q in p], STONE, False, tint)
        if i + 1 < len(lines): strip(m, [(o1, *q) for q in p], [(o1, *q) for q in lines[i + 1]], STONE, False, tint)
        if i + 1 < len(lines) and not FAR:
            h, zs, za = st; hc = h - r * 1.25; oc = o1 + r * 1.25; g = [q for q in ogive(c, 2 * hc, sill, zs, za - r * 1.2, n)][1:-1]
            if rolls: tube(m, [(oc, *q) for q in g], r * 1.05, STONE, 8, tint=tint)
            if rolls: tube(m, [(o - .03, *q) for q in ogive(c, 2 * h, sill, zs, za, n)[1:-1]], .045, STONE, 6, tint=tint)
            if bands:                                                                # carved bands between the rolls: a row of small knobs
                q = np.array(ogive(c, 2 * h, sill, zs, za, 60)[1:-1]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
                for t in np.arange(.1, l[-1], .21): y_, z_ = np.interp(t, l, q[:, 0]), np.interp(t, l, q[:, 1]); ball(m, (o - deep * .5, c + (y_ - c) * (1 - .02 / h), zs + (z_ - zs) * (1 - .02 / h)), (.055, .055, .055), STONE, 6, 4, tint)
            for s in (-1, 1): shaft(m, oc, c + s * hc, sill + .2, zs - caps, r, tint); capital(m, oc, c + s * hc, zs, r, caps, 8, tint); base(m, oc, c + s * hc, sill, r, .26, tall, tint)
        o = o1
    return lines[-1], o
def bell(m, o, y, z, k=1.):
    """Bell with its red wooden yoke; z = the rim."""
    if FAR: return
    lathe(m, [(.0, .10), (.50 * k, .10), (.56 * k, 0), (.55 * k, .06), (.44 * k, .22 * k), (.34 * k, .50 * k), (.29 * k, .80 * k), (.24 * k, .92 * k), (.02, .98 * k)], (o, y, z), 'bronze', 20)
    p = [(-.80, 1.14), (.80, 1.14), (.74, 1.27), (.42, 1.34), (.26, 1.50), (.30, 1.72), (.20, 1.86), (.24, 2.06), (.13, 2.20), (-.13, 2.20), (-.24, 2.06), (-.20, 1.86), (-.30, 1.72), (-.26, 1.50), (-.42, 1.34), (-.74, 1.27)]
    prism(m, [(y + a * k, z + b * k) for a, b in p], o - .12, o + .12, 'yoke', .02); [box(m, o + .10, o + .15, y + a - .025, y + a + .025, z + .9 * k, z + 2.2 * k, 'iron') for a in (-.13, .13, 0)]; tube(m, [(o, y - 1.05 * k, z + 1.2 * k), (o, y + 1.05 * k, z + 1.2 * k)], .04, 'iron', 6)
def crenels(s, path, z, sh, tip, w=.60, t=.50, pitch=1.12, closed=True, only=None, corners=True, lean=.0):
    """Merlons with pyramid caps along the inside of a plan line: gaps at z, foot of the caps sh, points tip."""
    p = np.array(path, float); n = len(p); spots = []
    for i in range(n if closed else n - 1):
        a, b = p[i], p[(i + 1) % n]; l = np.hypot(*(b - a)); d = (b - a) / l
        if only is not None and i not in only or l < .9: continue
        X = lambda e, f: e[0] * f[1] - e[1] * f[0]; e0, e1 = [t0 if not (0 < k % n < n - 1 or closed) else (0 if X(p[k % n] - p[k % n - 1], p[(k + 1) % n] - p[k % n]) > 0 else .42) for k, t0 in ((i, 0), (i + 1, 0))]
        k = max(1, round((l - e0 - e1 - w) / pitch)); ys = np.linspace(e0 + w / 2, l - e1 - w / 2, k + 1) if l - e0 - e1 > 2 * w else [w / 2 if not e0 else l - w / 2 if not e1 else l / 2]
        for y in ys:
            c = a + d * y + np.array([-d[1], d[0]]) * t / 2
            if all(np.hypot(*(c - q[0])) > w * .75 for q in spots): spots.append((c, d))
    for c, d in spots:
        w1, z1, t1 = w * R.uniform(.92, 1.05), sh + R.uniform(-.05, .04), t * R.uniform(.95, 1.04); v = np.array([d[1], -d[0]]); q = [c + d * a * w1 / 2 + v * b * t1 / 2 for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; top = c + d * R.uniform(-.03, .03)
        for i in range(4): a, b = q[i], q[(i + 1) % 4]; s.quad([(*a, z), (*b, z), (*b, z1), (*a, z1)], 'top', 'rough')
        s.m.add([(*a, z1) for a in q] + [(*top, tip + R.uniform(-.05, .05))], [[i, (i + 1) % 4, 4] for i in range(4)], 'cap')
def parapet(s, path, z, floor, t=.45, holes=None):
    """Sill, inside face and floor behind a battlement."""
    p = ccw(path); q = inset(p, t); n = len(p); s.m.add([(*a, z) for a in p] + [(*a, z) for a in q], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'cap'); s.m.add([(*a, floor) for a in q] + [(*a, z) for a in q], [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)], 'wall'); plate(s.m, q, floor, 'floor')
def grow(path, d): return [tuple(q) for q in inset(ccw(path), -d)]
def string(s, path, z, d=.17, h=.28, closed=False, tint=(.92, .92, .92)): skirt(s.m, path, [(0, z - .12), (d, z + .05), (0, z + h)] if FAR else [(0, z - .12), (d * .55, z - .02), (d, z + .05), (d, z + h * .55), (0, z + h)], STONE, tint, closed)
FLAT = .06                                                                                 # far version: windows are dark sheets this much in front of an uncut wall
def lancet(s, a, b, c, w, sill, spr, top, deep=.5, tracery=True, g=.30, zone=''):
    """Pointed window with moulded jamb, thin columns, two lights and a round eye in dark glass; returns the outline of its hole."""
    m = Mesh(); y = Y(a, b)(c)
    if FAR: pane(m, ogive(y, w, sill, spr, top, 3), [], FLAT, 'net'); s.put(m, a, b); return []
    hole = kit.opening(m, y, w, sill, spr, top, [(0, g), (-.06, g - .03), (-.10, g * .62), (-deep * .55, g * .45), (-deep * .62, g * .12), (-deep, 0)], fill='net', sill=.45, n=L(9, 4), shade=[1, .8, .9, .7, .8]); kit.hood(m, y, w, spr, top, g + .04, .06, .09)
    if True:
        if zone: [(shaft(m, -deep * .42, y + k * (w / 2 + g * .42), sill + .1, spr - .24, .055), capital(m, -deep * .42, y + k * (w / 2 + g * .42), spr, .055, .24, 6)) for k in (-1, 1)]
        if tracery:
            o = -deep + .10; q = w / 4; zt = spr - .15; box(m, o - .06, o + .05, y - .05, y + .05, sill, zt, STONE); [sweep(m, ogive(y + k * q, 2 * q - .09, sill, zt, zt + q * 1.5, 6)[1:-1], [(0, o - .06), (.055, o - .06), (.055, o + .05), (0, o + .05)], STONE) for k in (-1, 1)]; rr = w * .20; cz = spr + (top - spr) * .40; turn(m, (y, cz), [(rr + .05, o - .05), (rr + .05, o + .05), (rr - .01, o + .05), (rr - .01, o - .05)], n=20, smooth=False)
            [turn(m, (y + rr * .46 * math.cos(w_), cz + rr * .46 * math.sin(w_)), [(rr * .50, o - .03), (rr * .50, o + .03), (rr * .40, o + .03), (rr * .40, o - .03)], n=12, smooth=False) for w_ in np.arange(4) * math.pi / 2 + .785]
    s.put(m, a, b); return hole
def rose12(m, c, r):
    """Small rose of the corner chapel: 12 straight spokes and a six-lobed eye (photo 986)."""
    if FAR: turn(m, c, [(r + .55, .0), (r + .1, .05)]); m.add([(.05, c[0] + (r + .1) * math.cos(w), c[1] + (r + .1) * math.sin(w)) for w in np.arange(16) * math.tau / 16], [list(range(16))], 'net'); return
    turn(m, c, [(r + .52, 0), (r + .50, .07), (r + .43, .09), (r + .36, .03), (r + .30, -.02), (r + .22, .02), (r + .15, -.03), (r + .12, -.22), (r + .05, -.26), (r, -.34), (r, -.55)])
    m.add([(-.52, c[0], c[1])] + [(-.52, c[0] + (r + .02) * math.cos(w), c[1] + (r + .02) * math.sin(w)) for w in np.arange(24) * math.tau / 24], [[0, i + 1, (i + 1) % 24 + 1] for i in range(24)], 'net'); hub = r * .36
    for w in np.arange(12) * math.tau / 12 + .13:
        d, e = np.array([math.cos(w), math.sin(w)]), np.array([-math.sin(w), math.cos(w)]); v = []
        for q in (hub - .02, r + .01): p = np.array(c) + d * q; v += [(-.50, *(p - e * .060)), (-.38, *(p - e * .05)), (-.33, *(p - e * .02)), (-.33, *(p + e * .02)), (-.38, *(p + e * .05)), (-.50, *(p + e * .060))]
        m.add(v, [[i, i + 1, i + 7, i + 6] for i in range(5)], STONE)
    turn(m, c, [(hub, -.50), (hub, -.34), (hub - .03, -.30), (hub - .08, -.30), (hub - .10, -.34), (hub - .10, -.38)], n=36); n = 48; t = np.arange(n) * math.tau / n; eye = [(c[0] + q * math.cos(a), c[1] + q * math.sin(a)) for a in t for q in [hub * (.50 + .22 * abs(math.sin(3 * a)))]]
    slab(m, [(c[0] + (hub - .09) * math.cos(a), c[1] + (hub - .09) * math.sin(a)) for a in t], [eye], -.50, -.37, STONE, back=False)
def mask(m, o, y, z, k=1.):
    """Worn stone head or shield on a corner: a lump, nobody recognisable."""
    if FAR: return
    ball(m, (o + .10 * k, y, z), (.17 * k, .15 * k, .20 * k), STONE, 9, 7); ball(m, (o + .22 * k, y, z - .05 * k), (.07 * k, .05 * k, .08 * k), STONE, 6, 5); box(m, o, o + .16 * k, y - .19 * k, y + .19 * k, z + .16 * k, z + .25 * k, STONE, .02)
def gargoyle(m, y, z):
    if FAR: return
    tube(m, [(-.1, y, z), (.28, y, z + .02), (.56, y, z + .08), (.78, y, z + .06), (.92, y, z - .02)], [.14, .13, .10, .12, .05], STONE, 8, True); ball(m, (.34, y, z + .14), (.17, .06, .08), STONE, 7, 5)

# ---- the building
NT = [(9.85, 6.46), (9.85, 16.44), (6.97, 16.44), (6.97, 14.94), (2.72, 14.94), (2.72, 16.44), (.97, 16.44), (.97, 15.69), (.35, 15.69), (.35, 14.94), (-.40, 14.94), (-.40, 13.20), (.98, 13.20), (.98, 7.97), (-.40, 7.97), (-.40, 6.46)]
ST = [(.98, -.77), (.98, -2.14), (-.40, -2.14), (-.40, -3.64), (.98, -3.64), (.98, -8.86), (-.40, -8.86), (-.40, -10.61), (.35, -10.61), (.35, -11.36), (.97, -11.36), (.97, -12.10), (2.74, -12.10), (2.74, -10.49), (7.73, -10.49), (7.73, -12.10), (9.85, -12.10), (9.85, -.77)]
SU = ST[:10] + [(2.74, -11.36)] + ST[13:]                                                   # above 33.5 the side pier steps back
CV = 2.18                                                                                  # middle of the front
def belfry(s, a, b, c, sill, spr, far_wall, k=1.):
    """One bell opening: hood, four orders, sill, tunnel to the bell room."""
    y = Y(a, b)(c); d = spr - 42.5; st = [(2.18 * k, 42.5, 44.76), (1.80 * k, 42.2, 44.05), (1.36 * k, 41.9, 43.32), (.86, 41.55, 42.42)]; st = [(h, z + d, t + d) for h, z, t in st]; st = [st[0], st[-1]] if FAR else st; m = Mesh()
    line, o = orders(m, y, sill, st, L(.27, .9), .085, n=L(12, 4)); g = [(h_, z) for h_, z in ogive(y, 2 * st[0][0], sill, st[0][1], st[0][2], L(14, 4))[1:-1]]
    if not FAR:
        sweep(m, g, [(0, -.02), (.21, -.02), (.21, .05), (.15, .12), (.05, .13), (0, .08)], STONE, (.93, .93, .93)); q = np.array(g); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        for t in np.arange(.15, l[-1], .33): y_, z_ = np.interp(t, l, q[:, 0]), np.interp(t, l, q[:, 1]); e = math.hypot(y_ - y, z_ - st[0][1]) or 1; ball(m, (.10, y_ + (y_ - y) / e * .10, z_ + (z_ - st[0][1]) / e * .10), (.05, .06, .06), STONE, 6, 4)
        [box(m, -.02, .10, y + e_ * (st[0][0] + .10) - .16, y + e_ * (st[0][0] + .10) + .16, st[0][1] - .16, st[0][1], STONE, .03, True) for e_ in (-1, 1)]
    run(m, [(o, sill - .16), (.02, sill - .16), (.12, sill - .10), (.12, sill), (0, sill + .03), (o, sill + .04)], y - st[0][0] - .22, y + st[0][0] + .22, STONE, (.9, .9, .9), 9)
    if FAR: pane(m, line, [], o, 'dark'); s.put(m, a, b); return line
    strip(m, [(o, *q) for q in line], [(-far_wall, *q) for q in line], 'wall', False, (.7, .68, .66)); s.put(m, a, b); return line
def room(s, u0, u1, v0, v1, z0, z1, holes):
    """Bell room seen from inside. holes: {'W' 'E' 'N' 'S': outlines in (u or v, z)}."""
    if FAR: return
    f = Mesh(); T = (.62, .60, .56)
    for k, (a, b) in dict(W=((u0, v1), (u0, v0)), E=((u1, v0), (u1, v1)), N=((u1, v1), (u0, v1)), S=((u0, v0), (u1, v0))).items():
        t = Mesh(); y = Y(a, b); l = math.hypot(b[0] - a[0], b[1] - a[1]); pane(t, rect(0, l, z0, z1), [[(y(p), q) for p, q in h] for h in holes.get(k, [])], 0, 'wall', T, True); stand(s.m, t, a, b)
    plate(s.m, rect(u0, u1, v0, v1), z0, 'floor', (.5, .5, .5)); t = Mesh(); pane(t, rect(u0, u1, v0, v1), [], 0, 'wall', (.4, .4, .4), True); s.m.add([(a, b, z1) for _, a, b in t.v], t.f, 'wall', tint=(.4, .4, .4))
def twin(s, a, b, c0, c1, sill, spr, w=.62, deep=1.1):
    """Two round-headed lights with a column between them; returns their holes."""
    f = Y(a, b); p, q = sorted((f(c0), f(c1))); m = Mesh(); r = w / 2; top = spr + r
    if FAR: [pane(m, rect(c - r, c + r, sill, top - .1), [], FLAT, 'dark') for c in (p, q)]; s.put(m, a, b); return []
    A, B = [ogive(c, w, sill, spr, top, L(6, 3)) for c in (p, q)]; mid = rect(p + r, q - r, sill, spr - .02)
    for g in (A, B):                                                              # head and outer jamb; the inner jambs stand back behind the column
        g_ = g[1:] if g is A else g[:-1]; strip(m, [(0, *e) for e in g_], [(-deep, *e) for e in g_], 'wall', False, (.8, .78, .74))
    m.add([(-o, y, spr - .02) for o in (0, .62) for y in (p + r, q - r)], [[0, 2, 3, 1]], STONE); m.add([(-o, y, z) for o, y, z in ((.62, p + r, sill), (.62, q - r, sill), (.62, q - r, spr), (.62, p + r, spr))], [[0, 1, 2, 3]], 'wall', tint=(.75, .73, .7)); [m.add([(-.62, y, sill), (-deep, y, sill), (-deep, y, spr), (-.62, y, spr)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'wall', tint=(.6, .58, .55)) for y in (p + r, q - r)]
    m.add([(0, p - r, sill), (0, q + r, sill), (-deep, q + r, sill + .25), (-deep, p - r, sill + .25)], [[0, 1, 2, 3]], STONE, tint=(.85, .85, .85)); pane(m, rect(p - r, q + r, sill, top), [], -deep, 'dark'); y = (p + q) / 2
    if not FAR: shaft(m, -.24, y, sill + .22, spr - .34, .085); capital(m, -.24, y, spr - .02, .085, .34, 8); base(m, -.24, y, sill, .085, .24)
    s.put(m, a, b); return [A, B, mid]
def slits(s, a, b, *items):
    """Arrow slits [(u or v, z0, z1, width)]; returns their holes. Narrow ones: black just in front of the backing, because Blender fills such thin holes in the backing."""
    f = Y(a, b); res = []
    for c, z0, z1, w in () if FAR else items:
        y = f(c); m = Mesh(); h = rect(y - w / 2, y + w / 2, z0, z1); e = [*h, h[0]]; d = .45 if w > .2 else .024; strip(m, [(0, *q) for q in e], [(-d, *q) for q in e], 'wall', False, (.30, .28, .26)); pane(m, h, [], -d, 'dark'); s.put(m, a, b); res.append(h)
    return res
def north_tower(s):
    a, b = NT[12], NT[13]; E, N, S_ = (NT[0], NT[1]), (NT[3], NT[4]), ((.98, 6.46), (9.85, 6.46)); Z0 = 14.2; ctr = dict(W=10.62, E=10.84, N=4.85, S=5.4)
    H = {k: belfry(s, *w, ctr[k], 38.65, 42.5, 1.6, e) for k, w, e in (('W', (a, b), 1), ('E', E, 1), ('N', N, .96), ('S', S_, 1))}; y = {k: Y(*w) for k, w in (('W', (a, b)), ('E', E), ('N', N), ('S', S_))}
    hole = lambda k, e=1.: ogive(y[k](ctr[k]), 4.36 * e, 38.65, 42.5, 44.76, L(12, 4)); back = lambda k: [(ctr[k] + g * (h[0] - y[k](ctr[k])), h[1]) for g in [-1 if k in 'WN' else 1] for h in H[k]]
    room(s, 2.58, 8.25, 8.06, 13.34, 38.2, 47.9, {k: [back(k)] for k in H})
    low = {12: lambda f: [hole('W'), *twin(s, a, b, 11.04, 10.02, 28.35, 30.47), *slits(s, a, b, (12.3, 25.1, 26.4, .13), (12.7, 20.6, 21.6, .13), (9.15, 21.2, 22.8, .15))],
           3: lambda f: [hole('N', .96), *twin(s, *N, 5.58, 4.56, 28.6, 30.5), *slits(s, *N, (6.6, 24.4, 25.9, .14))], 1: lambda f: slits(s, NT[1], NT[2], (8.6, 34.3, 35.4, .16)), 2: lambda f: slits(s, NT[2], NT[3], (15.6, 29.0, 30.7, .16))}
    s.chain(NT, 18.2, 49.12, low, True, (0, 15), zone='N', wear='front', putlog=1.); s.wall(NT[15], (.98, 6.46), (18.2, 49.12), zone='N', c0=1, nxt=None); s.wall((.98, 6.46), NT[0], (35.6, 49.12), [hole('S')], 'N', c1=1, nxt=NT[1]); s.wall(*E, (30, 49.12), [hole('E'), *slits(s, *E, (14.1, 46.2, 47.3, .15), (14.1, 39.5, 40.4, .15))], 'N', c0=1, c1=1, nxt=NT[2])
    g = grow(NT, .09); s.chain(g, Z0, 18.1, {}, True, (0, 15), zone='foot', wear='rough'); s.wall(g[15], (.98, g[15][1]), (Z0, 18.1), zone='foot', wear='rough', c0=1); skirt(s.m, [*g[1:], (.98, g[15][1])], [(0, 18.1), (-.085, 18.2)], STONE)
    string(s, NT, 36.38, closed=True); crenels(s, NT, 49.12, 49.66, 50.26); parapet(s, NT, 49.12, 48.2)
    m = Mesh(); f = lambda v: 13.2 - v; mask(m, .0, f(10.5), 37.35); s.put(m, a, b); m = Mesh(); mask(m, .05, f(13.62), 37.9, 1.5); mask(m, .05, f(7.6), 37.9, 1.5); s.put(m, (-.4, 13.2), (-.4, 6.4)); m = Mesh(); [gargoyle(m, x, z) for x, z in ((1.7, 45.3), (4.6, 45.0))]; s.put(m, *S_)
    m = Mesh(); bell(m, -1.32, f(10.62), 39.95); s.put(m, a, b); m = Mesh(); bell(m, -1.9, y['E'](10.84), 38.95, .8); bell(m, -1.9, y['E'](10.84), 40.75, .62); s.put(m, *E); m = Mesh(); bell(m, -1.4, y['N'](4.85), 40.0, .9); s.put(m, *N)
def south_tower(s):
    a, b = ST[4], ST[5]; So, E = (ST[13], ST[14]), (ST[16], ST[17]); ctr = dict(W=-6.36, S=5.23, E=-6.4); wl = dict(W=(a, b), S=So, E=E); y = {k: Y(*w) for k, w in wl.items()}; H = {k: belfry(s, *w, ctr[k], 39.45, 43.25, 1.6, 1.04) for k, w in wl.items()}
    hole = lambda k: ogive(y[k](ctr[k]), 4.36 * 1.04, 39.45, 43.25, 45.51, L(12, 4)); back = lambda k: [(ctr[k] + g * (h[0] - y[k](ctr[k])), h[1]) for g in [-1 if k == 'W' else 1] for h in H[k]]
    room(s, 2.58, 8.25, -8.89, -2.4, 39.0, 47.8, {k: [back(k)] for k in H}); Z0 = 12.4
    lo = {4: lambda f: [hole('W'), *twin(s, a, b, -5.78, -6.80, 28.5, 30.55), *slits(s, a, b, (-8.1, 20.5, 21.6, .26), (-4.1, 21.6, 23.0, .13))]}
    s.chain(ST, 18.2, 33.2, {4: lambda f: [h for h in lo[4](f) if h[0][1] < 33 and max(q[1] for q in h) < 33], 13: lambda f: twin(s, *So, 4.72, 5.74, 28.5, 30.55)}, True, (0, 16, 17), zone='S', wear='front', putlog=1.); W_ = hole('W')
    n = len(SU); s.chain(SU, 33.2, 49.12, {4: lambda f: [W_], 11: lambda f: [hole('S')]}, True, (0, n - 2, n - 1), zone='S', wear='front', putlog=1.); s.wall(ST[0], ST[1], (34.2, 49.12), zone='SN', c0=1, nxt=(0, -2.14)); s.wall(*E, (30, 49.12), [hole('E')], 'S', c0=1, c1=1, nxt=ST[0]); s.wall(ST[17], ST[0], (33.6, 49.12), zone='SN', wear='dry', c0=1, c1=1, nxt=ST[1])
    s.m.add([(.97, -12.1, 33.2), (2.74, -12.1, 33.2), (2.74, -11.36, 33.95), (.97, -11.36, 33.95), (.97, -11.36, 33.2), (2.74, -11.36, 33.2)], [[0, 1, 2, 3], [0, 3, 4], [1, 5, 2]], 'cap')
    g = grow(ST, .09); s.chain(g, Z0, 18.1, {}, True, (0, 16, 17), zone='foot', wear='rough'); skirt(s.m, g[1:17], [(0, 18.1), (-.085, 18.2)], STONE)
    skirt(s.m, [(.98, -8.86), (-.40, -8.86), (-.40, -10.61), (.35, -10.61)], [(0, 32.9), (.10, 32.98), (.10, 33.05), (0, 33.2)], STONE); m = Mesh()
    for i, (y_, h) in enumerate(() if FAR else ((.0, .30), (.32, .24), (.62, .3), (1.0, .2))): box(m, -.02, .16 - .03 * (i % 2), y_, y_ + .3, 36.2 + .04 * i, 36.2 + h, STONE, .04, True, (.8, .76, .7))
    s.put(m, (.98, -.9), (.98, -2.14)); crenels(s, SU, 49.12, 49.66, 50.26); parapet(s, SU, 49.12, 48.05)
    for w, k, h in (((a, b), 'W', 1.52), (So, 'S', 3.9)):                                      # dials: engraved stone, bronze hand
        m = Mesh(); c = (y[k](ctr['W'] + .07 if k == 'W' else 5.23), 37.0); n = L(64, 16); w_ = np.arange(n) * math.tau / n; m.add([(.035, *c)] + [(.035, c[0] + 1.6 * math.cos(t), c[1] + 1.6 * math.sin(t)) for t in w_], [[0, i + 1, (i + 1) % n + 1] for i in range(n)], 'clock', uv=[(.5, .5)] + [(.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in w_]); strip(m, [(.035, c[0] + 1.6 * math.cos(t), c[1] + 1.6 * math.sin(t)) for t in [*w_, 0]][::-1], [(-.02, c[0] + 1.62 * math.cos(t), c[1] + 1.62 * math.sin(t)) for t in [*w_, 0]][::-1], STONE)
        if not FAR:
            t = math.radians(12); e, q = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); P = lambda r, u: (c[0] + e[0] * r + q[0] * u, c[1] + e[1] * r + q[1] * u)
            hub = P(0, 0)      # two plain bronze hands from the middle, as a clock has them (photo 974)
            for ang, long_, half, x_ in ((62., 1.22, .045, .09), (155., .80, .065, .075)):
                d_ = (math.sin(math.radians(ang)), math.cos(math.radians(ang))); n_ = (-d_[1], d_[0]); Q = lambda r, u: (hub[0] + d_[0]*r + n_[0]*u, hub[1] + d_[1]*r + n_[1]*u)
                m.add([(x_, *Q(-.22, -half)), (x_, *Q(-.22, half)), (x_, *Q(long_, .012)), (x_, *Q(long_, -.012))], [[0, 3, 2, 1], [0, 1, 2, 3]], 'bronze')
            turn(m, hub, [(.13, .07), (.10, .09)], 'bronze', 14)
        s.put(m, *w)
    for k in H: m = Mesh(); bell(m, -1.32, y[k](ctr[k]), 40.7); s.put(m, *wl[k])
def porch(s):
    a, b = (.98, 6.46), (.98, -2.14); c = 6.46 - CV; arc_ = lambda r, zs, z0, n: [(c + r, z0)] + [(c + r * math.cos(t), zs + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)] + [(c - r, z0)]; n = L(46, 8)
    s.wall(a, b, (14.2, 37.2), [arc_(3.93, 31.2, 27.2, n), arc_(3.98, 21.5, 14.2, n)], 'P', 'dry'); back = 2.85
    s.wall((1.5, -2.14), (1.5, 6.46), (34.3, 37.2), zone='P'); s.m.add([(.98, 6.46, 37.2), (.98, -2.14, 37.2), (1.5, -2.14, 37.2), (1.5, 6.46, 37.2)], [[0, 1, 2, 3]], 'cap'); crenels(s, [a, b], 37.2, 37.84, 38.42, .50, .50, .89, False); plate(s.m, rect(1.5, 4, -2.14, 6.46), 34.3, 'floor'); s.wall((4, 6.46), (4, -.77), (34.3, 36.0), zone='P')
    # rose: arch on columns, recess, frame, tracery
    s.ring(a, b, c, 31.2, 3.5, 3.93, .012, 25, 'P', 'dry'); s.barrel(a, b, c, 31.2, 3.5, .98 - back, 0, 25, 'arch', 'dry')
    V = lambda k, r: CV + k * r
    for zs, z0, r0, r1, d1, d2, zone in ((31.2, 27.2, 3.5, 3.93, .5, back - .98, 'P'), (21.5, 14.2, 3.45, 3.98, .5, .9, 'P')):
        s.wall((.98, V(1, r1)), (.98 + d1, V(1, r1)), (z0, zs), zone=zone, wear='dry'); s.wall((.98 + d1, V(1, r1)), (.98 + d1, V(1, r0)), (z0, zs), zone=zone, wear='dry'); s.wall((.98 + d1, V(1, r0)), (.98 + d2, V(1, r0)), (z0, zs), zone=zone, wear='dry')
        s.wall((.98 + d2, V(-1, r0)), (.98 + d1, V(-1, r0)), (z0, zs), zone=zone, wear='dry'); s.wall((.98 + d1, V(-1, r0)), (.98 + d1, V(-1, r1)), (z0, zs), zone=zone, wear='dry'); s.wall((.98 + d1, V(-1, r1)), (.98, V(-1, r1)), (z0, zs), zone=zone, wear='dry')
    m = Mesh()
    for zs, z0, r0, r1, rs in ((31.2, 27.2, 3.5, 3.93, .135), (21.5, 15.2, 3.45, 3.98, .175)):
        for k in (-1, 1):
            y = c + k * (r0 + r1) / 2; box(m, -.5, .07, min(c + k * (r0 - .06), c + k * 4.27), max(c + k * (r0 - .06), c + k * 4.27), zs - .16, zs, STONE, .035); shaft(m, -.24, y, z0 + .3, zs - .75, rs); capital(m, -.24, y, zs - .15, rs, .68, 8); base(m, -.24, y, z0, rs, .5)
    f, g = [ogive(c, 7.86, 31.2, 31.2, 35.13, L(30, 6))[1:-1], ogive(c, 7.96, 21.5, 21.5, 25.48, L(30, 6))[1:-1]]
    if not FAR: sweep(m, f, [(0, -.02), (.10, -.02), (.10, .05), (.04, .09), (0, .06)], STONE); sweep(m, g, [(0, -.02), (.09, -.02), (.09, .04), (.04, .07), (0, .05)], STONE)
    run(m, [(0, 26.50), (.10, 26.55), (.34, 26.70), (.42, 26.76), (.42, 26.86), (.33, 26.90), (.31, 27.18), (0, 27.22)], .0, 8.6, STONE, (.9, .9, .9), 1.1)
    if not FAR:
        for y in np.linspace(.24, 8.36, 18): w = R.uniform(.095, .115); run(m, [(0, 25.98), (.10, 26.0), (.16, 26.08), (.30, 26.30), (.33, 26.38), (.33, 26.60), (0, 26.60)], y - w, y + w, STONE, (.95, .94, .92), 9)
    s.put(m, a, b); p2, q2 = (back, V(1, 3.5)), (back, V(-1, 3.5)); circ = lambda r, k: [(3.5 + r * math.cos(t), 31.0 + r * math.sin(t)) for t in np.arange(k) * math.tau / k]
    s.wall(p2, q2, [(0, 27.2)] + [(7, 27.2)] + [(3.5 + 3.5 * math.cos(t), 31.2 + 3.5 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)], [circ(3.2, L(48, 16))], 'P', 'dry'); plate(s.m, rect(.98, back, V(-1, 3.93), V(1, 3.93)), 27.2, 'cap')
    m = Mesh(); C = (3.5, 31.0); turn(m, C, [(3.36, 0), (3.34, .10), (3.26, .16), (3.17, .15), (3.12, .06), (3.05, .03), (2.99, .10), (2.91, .09), (2.87, .0), (2.83, -.05), (2.78, -.10), (2.64, -.12), (2.62, -.16)] if not FAR else [(3.36, 0), (3.2, .15), (2.62, -.16)]); step = math.pi / 6; P = lambda r, w: (C[0] + r * math.sin(w), C[1] + r * math.cos(w))
    def petal(i, g=0.):
        w0 = (i + .5) * step; rc, rh = 1.90, .405 + g; e = np.array(P(1, w0)) - C; q = np.array([e[1], -e[0]]); pt = lambda r, u: tuple(np.array(C) + e * r + q * u); return ccw([pt(.74 - g, -.095 - g), pt(.74 - g, .095 + g)] + [pt(rc + rh * math.sin(t), rh * math.cos(t)) for t in np.linspace(-.12, math.pi + .12, L(12, 3))])
    tri = lambda i, g=0.: ccw([P(2.26 - 2 * g, i * step), P(2.50 + g, i * step - .115 - g * .5), P(2.53 + g, i * step), P(2.50 + g, i * step + .115 + g * .5)]); eye = lambda r, k: [P(r, t) for t in np.arange(k) * math.tau / k]; disc = eye(2.64, L(72, 16))
    k = .2618; uv = [(.5 + .5 * ((y - C[0]) * math.cos(k) - (z - C[1]) * math.sin(k)) / 2.64, .5 + .5 * ((y - C[0]) * math.sin(k) + (z - C[1]) * math.cos(k)) / 2.64) for y, z in disc]; FAR or m.add([(-.42, *p) for p in disc], [list(range(len(disc)))[::-1]], 'glass', uv=uv)      # the painted petals turned by half a petal
    if FAR: m.add([(-.16, *q) for q in disc], [list(range(len(disc)))[::-1]], STONE); [m.add([(-.10, *q) for q in petal(i)], [list(range(len(petal(i))))], 'glass') for i in range(12)]      # dark petals on a stone disc
    else:
        for g, o0, o1 in ((.035, -.22, -.16), (0., -.43, -.22)): slab(m, disc, [petal(i, g) for i in range(12)] + [tri(i, g * .7) for i in range(12)] + [eye(.24 + g, 16)], o0, o1, STONE, back=False)
        for i in range(12):
            w0 = (i + .5) * step; e = np.array(P(1, w0)) - C; q = np.array([e[1], -e[0]]); sweep(m, [tuple(np.array(C) + e * (1.90 + .50 * math.sin(t)) + q * .50 * math.cos(t)) for t in np.linspace(.12, math.pi - .12, 11)], [(0, -.17), (.05, -.17), (.04, -.11), (.01, -.11)], STONE)
            tube(m, [(-.13, *P(r, i * step)) for r, _ in SP], [t for _, t in SP], STONE, 8, True)
        for t in np.arange(76) * math.tau / 76: e, q = np.array(P(1, t)) - C, np.array(P(1, t + math.pi / 2)) - C; v = [(o, *(np.array(C) + e * r + q * u)) for o in (-.12, -.055) for r, u in ((2.68, -.055), (2.68, .055), (2.77, .055), (2.77, -.055))]; m.add(v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], STONE, tint=(.95, .92, .88))
        turn(m, C, [(.70, -.16), (.68, -.07), (.62, -.05), (.58, -.09), (.36, -.09), (.33, -.05), (.28, -.05), (.26, -.10), (.25, -.17)], n=36); [m.add([(-.085, *(np.array(P(.47, i * step + .26)) + (.042 * math.cos(t), .042 * math.sin(t)))) for t in np.arange(8) * math.tau / 8], [list(range(8))], 'dark') for i in range(12)]
    s.put(m, p2, q2)
    # porch: outer arch, vault, side walls, floor, the stepped portal and the door
    s.ring(a, b, c, 21.5, 3.45, 3.98, .012, 25, 'P', 'dry'); s.barrel(a, b, c, 21.5, 3.45, -.9, 0, 25, 'arch', 'dry'); s.barrel(a, b, c, 21.5, 3.70, -5.97, -.9, 25, 'vault', 'rough', .8)
    s.wall((1.88, V(1, 3.7)), (6.95, V(1, 3.7)), (14.2, 21.5), zone='vault', wear='worn'); s.wall((6.95, V(-1, 3.7)), (1.88, V(-1, 3.7)), (14.2, 21.5), zone='vault', wear='worn'); plate(s.m, rect(.4, 7.0, V(-1, 3.98), V(1, 3.98)), 15.14, 'floor')
    m = Mesh(); st = [(3.62, 21.3, 24.92), (3.26, 21.3, 24.56), (2.90, 21.3, 24.20), (2.54, 21.3, 23.84), (2.18, 21.3, 23.48), (1.80, 21.3, 23.10)]; st = [st[0], st[-1]] if FAR else st; T = (.92, .86, .78); line, o = orders(m, c, 15.14, st, L(.40, 2.0), .095, n=L(20, 5), caps=.52, tall=1.30, bands=True, tint=T); strip(m, [(0, *q) for q in ogive(c, 7.42, 15.14, 21.4, 25.25, L(20, 5))], [(0, *q) for q in ogive(c, 7.24, 15.14, 21.3, 24.92, L(20, 5))], STONE, False, T)
    pane(m, rect(c - 1.8, c + 1.8, 15.2, 20.86), [], o, 'door'); pane(m, [(c + 1.8, 21.1)] + [q for q in line if q[1] > 21.1] + [(c - 1.8, 21.1)], [], o, 'net'); box(m, o, o + .16, c - 1.8, c + 1.8, 20.80, 21.12, 'door', .03)
    if not FAR:
        box(m, o, o + .10, c - .06, c + .06, 16.4, 20.8, 'door', .02); [box(m, o, o + .06, c + k * 1.78 - .10 * (k > 0), c + k * 1.78 + .10 * (k < 0), 16.4, 20.8, 'door', .015) for k in (-1, 1)]; [box(m, o, o + .05, c - 1.78, c + 1.78, z - .09, z + .09, 'door', .015) for z in (16.6, 17.75, 18.9, 20.0, 20.68)]
        pts = [(c + k * x, z) for k in (-1, 1) for x in np.arange(.22, 1.70, .21) for z in (16.6, 17.75, 18.9, 20.0, 20.68)]; [kit.loft_out(m, o + .05, y, z, .035) for y, z in pts]; [tube(m, [(o + .1, c + 1.75 * math.cos(t) * r, 21.15 + 1.75 * math.sin(t) * r) for r in (0, 1)], .022, 'door', 5) for t in np.linspace(.25, math.pi - .25, 7)]
    for i in range(0, 7, L(1, 3)): x = -(i * .255); w = max(1.84, 3.60 - .36 * max(0, int(i * .255 / .40)) - .36); box(m, -2.42, x, c - w, c + w, 15.14 + .18 * i, 15.14 + .18 * (i + 1), 'floor' if FAR else STONE, .02, tint=(.86, .84, .80))
    s.put(m, (6.95, 6.46), (6.95, -2.14))
SP = [(.70, .10), (.76, .11), (.80, .10), (.83, .066), (1.58, .062), (1.61, .085), (1.64, .07), (1.74, .115), (1.80, .12), (1.84, .11)]
T0 = [(.9, -9.6), (-3.4, -9.6), (-4.4, -8.8), (-5.4, -7), (-6.4, -5), (-7.1, -3), (-7.4, -1), (-7.5, 1), (-7.5, 3), (-7.3, 5), (-6.4, 7), (-5.4, 9), (-4.5, 11), (-3.9, 13), (-3.9, 15.0)]
T1 = [(.9, -12.6), (-4.6, -12.6), (-6.7, -11.2), (-8.0, -8), (-9.0, -6), (-9.8, -4), (-10.4, -2), (-10.7, 0), (-10.8, 2), (-10.9, 4), (-11.0, 6.6), (-11.0, 9.4), (-10.8, 12), (-10.6, 14), (-10.4, 16)]
def steps(s):
    """Nine long steps down to the street, following the laser's lines; on the north they run into the rising ground."""
    n = L(9, 4); A, B = np.array(T0), np.array(T1); lv = np.linspace(15.12, 13.70, n + 1)
    def line(k):
        p = A + (B - A) * k / n; q = [p[0]]                                         # rounded a little
        for i in range(1, len(p) - 1): q += [p[i] * .75 + p[i - 1] * .25, p[i] * .75 + p[i + 1] * .25]
        return np.array(q + [p[-1]])
    for k in range(n):
        p, q = line(k), line(k + 1); z, zl = lv[k], lv[k + 1]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = [0.]
        while t[-1] < l[-1]: t.append(min(l[-1], t[-1] + L(R.uniform(.9, 1.7), 4)))
        g = lambda P, w: [np.interp(w, l, P[:, i]) for i in (0, 1)]
        for u, v in zip(t, t[1:]):
            if v - u < .05: continue
            a, b, c, d = g(p, u), g(p, v), g(q, v), g(q, u)
            up = 1 if (b[0] - a[0]) * (d[1] - a[1]) < (b[1] - a[1]) * (d[0] - a[0]) else -1; s.quad([(*a, zl - .02), (*b, zl - .02), (*b, z), (*a, z)][::up], 'step', 'dry')
            s.quad([(*a, zl), (*b, zl), (*c, zl), (*d, zl)], 'step', 'dry')
        if k == 0: e = line(0) + np.array([.35, 0]); [s.quad([(*g(e, u), z), (*g(e, v), z), (*g(p, v), z), (*g(p, u), z)], 'step', 'dry') for u, v in zip(t, t[1:]) if v - u > .05]
def front(s):
    north_tower(s); south_tower(s); porch(s); steps(s); w = lambda P, *i: [(P[j], P[(j + 1) % len(P)]) for j in i]
    for a, b in w(NT, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14): s.stain(a, b, 36.32, 1.1, (.5, 2.4)); s.stain(a, b, 49.1, .8, (.6, 2.8))
    for a, b in w(NT, 1, 3, 5, 8): s.stain(a, b, 36.3, 1.4, (2, 5), (.6, 1.6)); s.stain(a, b, 30, .8, (2, 6), (.6, 1.6))
    for a, b in w(SU, 2, 4, 6, 7, 11, 13): s.stain(a, b, 49.1, .9, (.6, 2.6))
    a, b = NT[12], NT[13]; s.stain((.98, 12.9), (.98, 8.4), 38.45, 1.3, (.4, 1.6)); s.stain((.98, -4.0), (.98, -8.7), 39.25, .8, (.4, 1.4)); s.stain((.98, 11.4), (.98, 9.7), 28.3, 2, (.5, 1.8), (.3, .7)); s.stain((.98, -5.4), (.98, -7.2), 28.45, 2, (.5, 1.8), (.3, .7)); s.stain((.98, 6.2), (.98, -1.9), 26.45, 2.6, (.4, 1.9), (.25, .8)); s.stain((.98, 6.2), (.98, -1.9), 37.15, 1., (.4, 1.4))

def gable(s, u0, um, u1, v, z, top, inner):
    """Closes the end of a pitched roof: stone triangle at v and a flat underside back to the plan line inner."""
    k = 1 if v > inner else -1; q = [(u1, v, z), (u0, v, z), (um, v, top)][::k]; s.m.add(q, [[0, 1, 2]], 'wall', tint=(.8, .78, .74)); s.m.add([(u0, inner, z), (u1, inner, z), (u1, v, z), (u0, v, z)][::-k], [[0, 1, 2, 3]], 'wall', tint=(.5, .48, .45))
def lean(s, a, b, d0, z0, d1, z1, mat='tile', th=.10):
    """Pent roof along a -> b (building on the left): from d0 metres outside at z0 up to d1 metres inside at z1."""
    a, b = np.array(a, float), np.array(b, float); l = float(np.hypot(*(b - a))); m = Mesh(); m.add([(d0, 0, z0), (d0, l, z0), (-d1, l, z1), (-d1, 0, z1)], [[0, 1, 2, 3]], mat); m.add([(d0, 0, z0 - th), (d0, l, z0 - th), (d0, l, z0), (d0, 0, z0)], [[0, 1, 2, 3]], mat); m.add([(0, 0, z0 - th), (0, l, z0 - th), (d0, l, z0 - th), (d0, 0, z0 - th)], [[0, 1, 2, 3]], 'wall', tint=(.6, .6, .6)); [m.add([(d0, y, z0 - th), (d0, y, z0), (-d1, y, z1), (-d1, y, z0 - th)][::k], [[0, 1, 2, 3]], 'wall', tint=(.7, .68, .65)) for y, k in ((0, 1), (l, -1))]; s.put(m, a, b)          # closed ends
def corbels(s, a, b, z, pitch=.40, d=.22):
    l = math.hypot(b[0] - a[0], b[1] - a[1]); m = Mesh()
    if not FAR: [run(m, [(0, z - .34), (d * .35, z - .33), (d * .85, z - .13), (d * .9, z), (0, z)], y - .085, y + .085, STONE, (.8, .79, .77), 9) for y in np.arange(pitch / 2, l, pitch)]
    s.put(m, a, b)
def north(s):
    # corner chapel with its rose window
    w0, w1 = (8.47, 21.30), (8.47, 16.44); m = Mesh(); c = (21.30 - 18.85, 26.0); rose12(m, c, 1.27); s.put(m, w0, w1); n = L(36, 12); circ = [(c[0] + 1.68 * math.cos(t), c[1] + 1.68 * math.sin(t)) for t in np.arange(n) * math.tau / n]
    s.wall(w0, w1, (15, 30.2), [circ], 'K', 'worn', SMALL, c0=1); a, b, p, q = (18.13, 21.30), (15.34, 21.30), (14.72, 21.30), (8.47, 21.30)
    for (e, f), u in (((a, b), 16.75), ((p, q), 12.0)):
        w = 1.55 if u < 15 else 1.35; y = Y(e, f)(u); hole = lancet(s, e, f, u, w, 21.75, 25.7, 27.75, .75, zone='K'); s.wall(e, f, (15.2, 30.2), [hole, rect(y - w / 2 - .32, y + w / 2 + .32, 15.2, 20.9)], 'K', 'worn', SMALL, c1=u < 15, nxt=w1)
        g = (y - w / 2 - .32, y + w / 2 + .32); m = Mesh(); pane(m, rect(*g, 15.2, 20.9), [], -.22, 'wall', (.30, .265, .225)); strip(m, [(0, g[0], 20.9), (0, g[0], 15.2)], [(-.22, g[0], 20.9), (-.22, g[0], 15.2)], 'wall', tint=(.5, .5, .5)); strip(m, [(0, g[1], 15.2), (0, g[1], 20.9)], [(-.22, g[1], 15.2), (-.22, g[1], 20.9)], 'wall', tint=(.5, .5, .5)); run(m, [(-.22, 20.72), (.06, 20.74), (.10, 20.84), (.10, 20.92), (0, 21.0)], g[0] - .06, g[1] + .06, STONE, (.75, .74, .72), 9); s.put(m, e, f)
    s.chain([(15.34, 21.30), (15.34, 21.55), (14.72, 21.55), (14.72, 21.30)], 15.2, 28.9, zone='K', tab=SMALL); lean(s, (15.34, 21.30), (14.72, 21.30), .25, 28.9, 0, 29.3, 'cap', .02)
    skirt(s.m, [a, q, w1], [(0, 29.34), (.10, 29.40), (.24, 29.52), (.24, 29.64), (0, 29.72)], STONE, (.62, .61, .58)); corbels(s, a, q, 29.42); corbels(s, w0, w1, 29.42); crenels(s, [a, q, w1], 30.2, 30.66, 31.25, .50, .40, .98, False)
    K = [(20.4, 14.94), (18.13, 21.3), (8.47, 21.3), (8.47, 16.44), (9.85, 14.94)]; parapet(s, K, 30.2, 29.9, .40)
    s.stain(a, q, 29.35, 1.8, (.8, 4.5), (.4, 1.2)); s.stain(w0, w1, 29.35, 1.6, (.5, 2.4)); s.stain(w0, w1, 24.3, .5, (.5, 1.6)); [s.stain((u_ + .9, 21.3), (u_ - .9, 21.3), 21.2, 1.5, (.8, 3), (.3, .8)) for u_ in (16.75, 12.0)]
    # big buttress, portal, then the long wall with its row of buttresses
    s.chain([(19.72, 21.10), (19.72, 21.67), (18.13, 21.67), (18.13, 21.30)], 15.8, 22.5, zone='A', wear='rough'); lean(s, (19.72, 21.10), (18.13, 21.10), .62, 22.5, .10, 23.5, 'cap', .05)
    a, b = (22.97, 21.10), (18.13, 21.10); y = Y(a, b)(21.34); st = [(1.52, 22.3, 25.1), (1.30, 22.3, 24.8), (1.08, 22.3, 24.5), (.86, 22.3, 24.2)]; st = st if not FAR else [st[0], st[-1]]; m = Mesh(); line, o = orders(m, y, 17.9, st, L(.28, .84), .06, n=L(11, 4), caps=.26, tall=.7, tint=(.72, .69, .64)); pane(m, line, [], o, 'dark'); pane(m, rect(y - .86, y + .86, 17.9, 21.2), [], o + .01, 'door'); kit.hood(m, y, 3.04, 22.3, 25.1, .02, .07, .10, tint=(.7, .68, .64)); s.put(m, a, b)
    s.wall(a, b, (16, 25.55), [ogive(y, 3.04, 16, 22.3, 25.1, L(11, 4))], 'A', 'rough'); skirt(s.m, [a, b], [(0, 25.4), (.12, 25.5), (.12, 25.62), (0, 25.7)], STONE, (.7, .68, .64)); crenels(s, [a, b], 25.7, 26.05, 26.07, .62, .40, 1.05, False); lean(s, a, b, 0, 25.7, 6.5, 26.6, 'floor', .02)
    B = [(39.85, 21.66), (36.21, 21.66), (36.21, 22.28), (35.34, 22.28), (35.34, 21.66), (31.84, 21.66), (31.84, 22.28), (30.59, 22.28), (30.59, 21.60), (25.97, 21.54), (25.97, 21.91), (24.09, 21.91), (24.09, 21.66), (22.97, 21.66), (22.97, 14.4)]
    s.chain(B, 16.8, 33.4, {4: lambda f: slits(s, B[4], B[5], (33.2, 27.5, 28.9, .2)), 8: lambda f: slits(s, B[8], B[9], (28.0, 27.0, 28.4, .2)), 0: lambda f: slits(s, B[0], B[1], (38.4, 25.6, 27.0, .2)), 13: lambda f: slits(s, B[13], B[14], (19.2, 28.6, 30.0, .2))}, zone='A', wear='rough', putlog=.8); FAR or skirt(s.m, B, [(0, 33.3), (.10, 33.4), (.10, 33.52), (0, 33.56)], STONE, (.7, .68, .64)); lean(s, B[0], (22.97, 21.66), .22, 33.55, 7.3, 34.5); plate(s.m, [(9.85, 8.3), (39.85, 8.3), (39.85, 14.4), (9.85, 14.4)], 32.4, 'floor'); s.wall((39.85, 14.4), (9.85, 14.4), (29, 33.0), zone='A', plain=True)
    [s.stain(p_, q_, 33.3, 1.6, (1.5, 7), (.5, 1.4)) for p_, q_ in zip(B, B[1:])]; s.stain(a, b, 25.4, 2, (.6, 2.5))
    T = [(51.46, 9), (51.46, 22.90), (50.09, 22.90), (50.09, 21.65), (43.72, 21.65), (43.72, 23.02), (40.59, 23.02), (40.59, 22.03), (39.85, 22.03), (39.85, 14.4)]
    s.chain(T, 18.2, 35.0, {3: lambda f: [lancet(s, T[3], T[4], 46.9, 1.2, 27.4, 30.2, 31.6, .8)] + slits(s, T[3], T[4], (48.9, 23.4, 24.6, .2))}, skip=(0,), zone='A', wear='rough', putlog=.8); s.wall(T[0], T[1], (28, 35.0), zone='A', c1=1, nxt=T[2], wear='rough'); skirt(s.m, T, [(0, 34.85), (.12, 34.95), (.12, 35.1), (0, 35.16)], STONE, (.7, .68, .64)); ridge = lambda u, v: 36.1 - abs(u - 45.65) * .16; plate(s.m, [(39.7, 8.3), (45.65, 8.3), (45.65, 23.1), (39.7, 23.1)], ridge, 'tile'); plate(s.m, [(45.65, 8.3), (51.6, 8.3), (51.6, 23.1), (45.65, 23.1)], ridge, 'tile'); gable(s, 39.7, 45.65, 51.6, 23.1, 35.148, 36.1, 21.0)
    s.wall((51.46, 21.40), (51.46, 22.90), (18.2, 28), zone='A', c1=1, nxt=T[2], wear='rough')          # the strip of the transept's east side beside the chapel, down to the street
    # east chapel with the white end wall, the cloister wall on the street and its stone doorway
    s.chain([(57.84, 22.10), (51.97, 21.53), (51.46, 21.53)], 20.2, 33.5, {0: lambda f: slits(s, (57.84, 22.10), (51.97, 21.53), (55.2, 27.5, 29.0, .24))}, zone='A', wear='rough', putlog=.8); s.chain([(62.46, 21.4), (62.46, 23.34), (57.83, 22.83), (57.84, 22.10)], 20.6, 32.6, zone='A', wear='rough'); s.wall((57.84, 21.4), (62.46, 21.4), (24, 32.6), zone='A', plain=True); lean(s, (62.46, 23.34), (57.83, 22.83), .18, 32.6, 1.7, 33.3); m = Mesh(); pane(m, [(0, 24), (9.4, 24), (9.4, 33.6), (7.6, 34.5), (0, 30.4)], [], .02, 'white'); s.put(m, (57.9, 12.0), (57.9, 21.4)); s.m.add([(51.46, 12.0, 30.4), (57.9, 12.0, 30.4), (57.9, 19.6, 34.5), (57.9, 21.6, 33.6), (51.46, 21.6, 33.6), (51.46, 19.6, 34.5)], [[0, 1, 2, 5], [5, 2, 3, 4]], 'tile')
    S = [(102.56, 17.91), (86.22, 22.59), (83.94, 22.78), (77.72, 23.34), (68.59, 23.70), (62.46, 23.34)]; d0, d1 = (83.99, 23.41), (77.77, 23.95); dl = math.hypot(d0[0] - d1[0], d0[1] - d1[1]); s.chain(S, 20.4, 28.5, skip=(2,), zone='C', wear='rough'); s.wall(S[2], S[3], (20.4, 28.5), [rect(dl / 2 - 1.15, dl / 2 + 1.15, 20.4, 26.6)], 'C', 'rough'); skirt(s.m, S, [(0, 28.45), (.10, 28.5), (.10, 28.62), (0, 28.68)], STONE, (.6, .58, .54)); s.wall((122.22, 9.07), (102.56, 17.91), (16, 27.6), zone='C', wear='rough')
    [s.stain(p_, q_, 28.4, 2.2, (1, 5), (.4, 1.3)) for p_, q_ in zip(S, S[1:])]
    m = Mesh(); y = dl / 2; T = (.86, .84, .80)                                                 # doorway: pilasters, entablature, segment on top (photo 842)
    for k in (-1, 1): box(m, -.62, -.12, *sorted((y + k * 1.15, y + k * 2.55)), 22, 27.3, STONE, .03, True, T); FAR or box(m, -.2, .02, *sorted((y + k * 1.55, y + k * 2.25)), 23.6, 26.6, STONE, .03, True, T); FAR or box(m, -.2, .10, *sorted((y + k * 1.45, y + k * 2.35)), 22, 23.6, STONE, .04, True, T); FAR or box(m, -.2, .08, *sorted((y + k * 1.48, y + k * 2.32)), 26.6, 26.95, STONE, .04, True, T)
    box(m, -.62, -.10, y - 1.2, y + 1.2, 26.6, 27.3, STONE, .02, True, T); run(m, [(-.62, 27.0), (-.05, 27.0), (.02, 27.12), (.02, 27.8), (.10, 27.86), (.34, 28.06), (.38, 28.2), (.38, 28.3), (-.62, 28.36)], y - 2.75, y + 2.75, STONE, T, 1.4); prism(m, [(y - 1.9, 28.3), (y + 1.9, 28.3)] + [(y + 1.9 * math.cos(t), 28.3 + .75 * math.sin(t)) for t in np.linspace(.15, math.pi - .15, L(12, 4))], -.62, .12, STONE, .04, T); pane(m, rect(y - 1.15, y + 1.15, 22.4, 26.6), [], -.50, 'reddoor')
    if not FAR: [kit.panel(m, -.50, y + a, y + a + .95, z, z + h, .05, 'reddoor') for a in (-1.05, .10) for z, h in ((23.7, .8), (24.65, .9), (25.65, .8))]
    s.put(m, d0, d1)
def crossing(s):
    p = [(39.87, -3.88), (51.48, -3.88), (51.48, 8.30), (39.87, 8.30)]; s.chain(p, 33.5, 43.1, {i: (lambda f, i=i, c=c: slits(s, p[i], p[(i + 1) % 4], (c, 39.6, 41.4, .55))) for i, c in enumerate((46.8, 2.2, 45.6, 2.2))}, True, zone='X', wear='rough', putlog=1.); e = grow(p, .32); skirt(s.m, p, [(0, 42.8), (.14, 42.95), (.2, 43.08), (.2, 43.2)], STONE, (.7, .67, .62), True)
    c = (45.68, 2.21, 45.9); s.m.add([(*q, 43.2) for q in e] + [c], [[i, (i + 1) % 4, 4] for i in range(4)], 'tile'); s.m.add([(*q, 43.1) for q in e] + [(*q, 43.2) for q in e], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[3, 2, 1, 0]], 'tile', tint=(.6, .55, .5))
    for v0, v1 in ((-3.9, -12.6), (8.3, 12.9)):                                                 # white-stained buttress walls that slide down from the tower
        o = [(v0, 34), (v1, 34), (v1, 35.6), (v0, 42.6)]; m = Mesh(); q = ccw([(v, z) for v, z in o]); pane(m, q, [], 51.6, 'lime'); pane(m, q, [], 49.7, 'lime', flip=True); k = len(q); m.add([(49.7, *a) for a in q] + [(51.6, *a) for a in q], [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], 'lime'); s.m.join(m)
    rf = lambda u, v: 36.1 - abs(v - 2.2) * .24                                                 # nave
    for v0, v1 in ((-4.2, 2.2), (2.2, 8.6)): plate(s.m, rect(7.0, 39.9, v0, v1), rf, 'tile')
    s.wall((39.9, 8.3), (9.85, 8.3), (32.2, 34.6), zone='X', plain=True); s.wall((9.85, -3.9), (39.9, -3.9), (32.2, 34.6), zone='X', plain=True); s.m.add([(7, 8.3, 33), (7, -3.9, 33), (7, -3.9, 34.6), (7, 2.2, 36.1), (7, 8.3, 34.6)], [[0, 1, 2, 3, 4]], 'wall')
def simplify(p, e):
    """Douglas-Peucker on a list of points."""
    p = np.asarray(p, float)
    if len(p) < 3: return p.tolist()
    d = p[-1] - p[0]; l = np.hypot(*d) + 1e-9; h = np.abs(d[0] * (p[:, 1] - p[0, 1]) - d[1] * (p[:, 0] - p[0, 0])) / l; k = int(h.argmax()); return simplify(p[:k + 1], e)[:-1] + simplify(p[k:], e) if h[k] > e else [p[0].tolist(), p[-1].tolist()]
def apse(s):
    """Choir with its round end, the ring of chapels, the south transept."""
    C = [(51.5, -5.15), (64.2, -5.15), (66.7, -4.7), (68.7, -3.7), (70.4, -2.0), (71.4, 0), (71.75, 2.28), (71.4, 4.55), (70.4, 6.6), (68.7, 8.2), (66.7, 9.25), (64.2, 9.7), (51.5, 9.7)]
    s.chain(C, 27.5, 33.6, {i: (lambda f, i=i: [lancet(s, C[i], C[i + 1], [(C[i][k] + C[i + 1][k]) / 2 for k in (0, 1)][int(abs(C[i][1] - C[i + 1][1]) > abs(C[i][0] - C[i + 1][0]))], .75, 29.6, 31.6, 32.6, .5, False, .18)]) for i in range(1, 11)} if not FAR else {}, zone='X', wear='rough'); FAR or skirt(s.m, C, [(0, 33.45), (.18, 33.6), (.18, 33.75), (0, 33.8)], STONE, (.7, .67, .62)); n = len(C); g = [(u + .2 * (u > 52), v) for u, v in C]; s.m.add([(*q, 33.75) for q in g] + [(51.5, 2.28, 36.9), (64.0, 2.28, 36.9)], [[0, 1, n + 1, n]] + [[i, i + 1, n + 1] for i in range(1, n - 2)] + [[n - 2, n - 1, n, n + 1]], 'tile')
    for i in range(1, 12): a = np.array(C[i]); w = a - (64.0, 2.28); w = w / np.hypot(*w); q = np.array([-w[1], w[0]]) * .28; b = a + w * .75; s.chain([tuple(a - q), tuple(b - q), tuple(b + q), tuple(a + q)], 27.5, 32.4, zone='X', wear='rough'); s.m.add([(*(b - q), 32.4), (*(b + q), 32.4), (*(a + q), 33.1), (*(a - q), 33.1)], [[0, 1, 2, 3]], 'cap')
    A = [(51.48, -15.4), (60.08, -16.92), (63.55, -15.5), (66.4, -15.7), (69.4, -14.9), (72.1, -12.8), (76.3, -11.4), (77.3, -7.9), (79.9, -7.0), (81.1, -4.6), (80.5, -1.7), (82.4, .5), (82.4, 3.5), (80.7, 5.5), (81.4, 9.0), (79.9, 11.6), (77.4, 13.2), (76.8, 15.6), (74.7, 17.4), (71.5, 17.5), (69.6, 19.7), (66.5, 20.2), (64.65, 18.8), (62.7, 21.4), (57.9, 21.4), (57.9, 12), (51.48, 12)]
    s.chain(A[:-3], 11, 28.2, {i: (lambda f, i=i: [lancet(s, A[i], A[i + 1], [(A[i][k] + A[i + 1][k]) / 2 for k in (0, 1)][int(abs(A[i][1] - A[i + 1][1]) > abs(A[i][0] - A[i + 1][0]))], .8, 21.5, 24.6, 25.8, .5, False, .2)]) for i in (2, 4, 6, 8, 10, 12, 14, 16)} if not FAR else {}, zone='X', wear='rough', plain=True); FAR or skirt(s.m, A[:-3], [(0, 28.0), (.15, 28.1), (.15, 28.3), (0, 28.35)], STONE, (.7, .67, .62)); plate(s.m, A, 28.3, 'floor')
    T = [(41.2, -18.46), (43.73, -18.46), (43.73, -16.6), (49.85, -16.6), (49.85, -18.1), (51.48, -18.1), (51.48, -3.9)]; m = Mesh(); c = (46.79 - 43.73, 32.6); rose12(m, c, 1.05); s.put(m, T[2], T[3]); s.chain(T, 10.8, 35.0, {2: lambda f: [[(c[0] + 1.45 * math.cos(t), c[1] + 1.45 * math.sin(t)) for t in np.arange(L(30, 10)) * math.tau / L(30, 10)], lancet(s, T[2], T[3], 46.79, 1.3, 20.5, 25, 26.6, .7)]}, zone='Z', putlog=.6)
    skirt(s.m, T, [(0, 34.85), (.12, 34.95), (.12, 35.1), (0, 35.16)], STONE, (.7, .68, .64)); ridge = lambda u, v: 36.1 - abs(u - 46.3) * .17; [plate(s.m, [(u0, -18.6), (u1, -18.6), (u1, -3.9), (u0, -3.9)], ridge, 'tile') for u0, u1 in ((41.0, 46.3), (46.3, 51.65))]; gable(s, 41.0, 46.3, 51.65, -18.6, 35.19, 36.1, -16.0)
def south(s):
    a, b = (9.85, -10.49), (18.73, -10.49); s.wall(a, b, (12.4, 32.6), [*twin(s, a, b, 13.0, 14.0, 28.4, 29.9), *twin(s, a, b, 16.4, 17.4, 28.4, 29.9)], 'Z', putlog=.8); crenels(s, [a, b], 32.6, 33.05, 33.55, .55, .45, 1.05, False); lean(s, a, b, -.45, 32.4, 6.4, 34.0)
    # sacristy: grey plaster between stone pilasters, tiled hip roof (photo 1012)
    P = [(18.73, -10.49), (18.73, -19.72), (41.22, -19.72), (41.22, -10.5)]; zt = 34.0; Zb = 11.8; FOOT = 13.3; pil = [(18.73, 20.23), (24.36, 25.48), (29.6, 30.6), (34.72, 35.73), (39.85, 41.22)]
    for (p, q), wins in (((P[1], P[2]), [22.3, 27.5, 32.65, 37.8]), ((P[0], P[1]), [-13.2, -16.6])):
        f = Y(p, q); l = math.hypot(q[0] - p[0], q[1] - p[1]); m = Mesh(); H = []
        side = l < 15; at = lambda y: (p[0] + (q[0] - p[0]) * y / l, p[1] + (q[1] - p[1]) * y / l)
        for i, w in enumerate(wins):
            for j, (z0, h) in enumerate(((27.6, 2.5), (22.2, 2.5), (16.4, 2.9))):
                y = f(w); kind = {(0, 1, 2): 'brick', (0, 3, 1): 'blind', (1, 1, 1): 'blind', (0, 0, 1): 'both', (0, 2, 0): 'left', (0, 2, 2): 'both', (0, 3, 2): 'right', (1, 0, 0): 'both', (1, 0, 2): 'left'}.get((side, i, j), '')      # no two storeys alike: walled up, blind, inner shutters closed
                if FAR: pane(m, rect(y - .62, y + .62, z0, z0 + h), [], FLAT, 'pane'); continue
                v, fr = R.uniform(.80, 1.04), R.uniform(.62, 1.02); T = (v, v * R.uniform(.96, 1), v * R.uniform(.88, .98)); F = (fr, fr * R.uniform(.93, .99), fr * R.uniform(.80, .95)); sill = R.uniform(.16, .26); out_ = R.uniform(.07, .14); deep = .28 if kind not in ('brick', 'blind') else .10 if kind == 'brick' else .05
                H.append(rect(y - .62, y + .62, z0, z0 + h)); e = [*H[-1], H[-1][0]]; strip(m, [(0, *t) for t in e], [(-deep, *t) for t in e], STONE, tint=T); pane(m, H[-1], [], -deep, {'brick': 'wall', 'blind': 'stucco'}.get(kind, 'pane'), {'brick': (.62, .50, .40), 'blind': (1.05, 1.02, .96)}.get(kind, (1, 1, 1)))
                [box(m, -.01, .05, y + k * .74 - .13, y + k * .74 + .13, z0, z0 + h, STONE, .01, tint=T) for k in (-1, 1)]; box(m, -.01, .06, y - .88, y + .88, z0 + h, z0 + h + .28, STONE, .01, tint=T); run(m, [(0, z0 + h + .42), (.10, z0 + h + .44), (.24, z0 + h + .56), (.24, z0 + h + .62), (0, z0 + h + .68)], y - 1.02, y + 1.02, STONE, step=9, tint=T); box(m, -.01, out_, y - .95, y + .95, z0 - sill, z0, STONE, .02, tint=T)
                s.stain(at(y - .95), at(y + .95), z0 - sill, 2.6, (.7, 2.6), (.25, .7)); s.stain(at(y - 1.0), at(y + 1.0), z0 + h + .42, .5, (.4, .9), (.2, .5))
                if kind in ('brick', 'blind'): continue
                [box(m, -.275, -.262, *sorted((y, y + k * .55)), z0 + .03, z0 + h - .03, 'white', .004, tint=(.80 * fr, .76 * fr, .66 * fr)) for k in {'both': (-1, 1), 'left': (-1,), 'right': (1,)}.get(kind, ())]
                box(m, -.27, -.20, y - .04, y + .04, z0, z0 + h, 'white', .01, tint=F); [box(m, -.27, -.21, y - .6, y + .6, z0 + h * k - .025, z0 + h * k + .025, 'white', .01, tint=F) for k in (.28, .52, .76)]; [box(m, -.27, -.20, y + k * .57 - .05, y + k * .57 + .05, z0, z0 + h, 'white', .01, tint=F) for k in (-1, 1)]
        if not FAR:
            for _ in range(22 if l > 15 else 8):                                             # patched plaster: newer and older pieces with uneven outlines
                y, z, a_, b_, g = R.uniform(.8, l - .8), R.uniform(13.5, 32.5), R.uniform(.35, 1.5), R.uniform(.3, 1.1), R.uniform(.80, 1.14); t = np.sort(R.uniform(0, math.tau, 9)); o = [(min(max(y + a_ * math.cos(w) * k, .1), l - .1), z + b_ * math.sin(w) * k) for w, k in zip(t, R.uniform(.7, 1.15, 9))]
                if np.diff(np.r_[t, t[0] + math.tau]).max() < 2.2 and not any(abs(y - f(w)) < a_ * 1.15 + 1.05 and z0 - .3 < z + b_ * 1.15 and z - b_ * 1.15 < z0 + h + .7 for w in wins for z0, h in ((27.6, 2.5), (22.2, 2.5), (16.4, 2.9))): pane(m, o, [], .006, 'stucco', (g, g * R.uniform(.96, 1.0), g * R.uniform(.88, .98)))
            s.stain(p, q, zt - .55, 1.4, (.8, 3.6), (.4, 1.2)); s.stain(p, q, FOOT, 3.2, (-2.4, -.7), (1.2, 3.2))
        pane(m, rect(0, l, Zb, zt), H, 0, 'stucco'); s.put(m, p, q)
        for u0, u1 in (pil if l > 15 else [(-10.49, -11.7), (-18.2, -19.72)]): y0, y1 = sorted((f(u0), f(u1))); m = Mesh(); box(m, -.02, .24, y0, y1, Zb, zt - .5, STONE, .015); FAR or box(m, -.02, .30, y0 - .05, y1 + .05, zt - .85, zt - .5, STONE, .03); s.put(m, p, q)
    s.wall(P[2], P[3], (26, zt), zone='Z', plain=True); skirt(s.m, P, [(0, zt - .5), (.28, zt - .48), (.30, zt - .2), (.42, zt - .12), (.50, zt + .08), (.50, zt + .16)], STONE); c0, c1 = (23.5, -14.9, 36.8), (36.6, -14.9, 36.8); e = [(18.2, -9.5), (18.2, -20.25), (41.75, -20.25), (41.75, -9.5)]; s.m.add([(*q, zt + .16) for q in e] + [c0, c1], [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5]], 'tile'); s.m.add([(*q, zt + .15) for q in e], [[3, 2, 1, 0]], 'cap')
    plate(s.m, rect(9.85, 41.2, -10.6, -3.9), lambda u, v: 32.9 + (v + 10.6) * .17, 'tile')
YARD = [(63.6, -15.5), (67.4, -16.7), (78.9, -21.5), (91.5, -26.7), (102.6, -25.4), (107.4, 4.5), (107.9, 7.6), (92.5, 11.2), (77.4, 13.6), (82.4, 2.0), (80.0, -7.0), (72.1, -12.8)]
def cloister(s):
    """Only what is seen from outside and above: outer walls, pent roofs, arcade walls to the yard."""
    O = [(60.0, -17.42), (63.52, -18.16), (67.10, -18.91), (77.35, -23.53), (81.6, -25.65), (91.73, -30.89), (95.8, -33.73), (102.76, -34.29), (106.23, -36.87), (114.99, -35.38), (115.39, -32.95), (122.22, 9.07)]
    for i, (a, b) in enumerate(zip(O, O[1:])):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); z = 27.7 if i >= 8 else 24.4; H = []; m = Mesh()
        if l > 5 and not FAR:
            for y in np.arange(2.2, l - 1.5, 3.4):
                for z0 in ((14.5, 20.4) if i < 8 else (19.0, 23.6)):
                    if FAR: pane(m, rect(y - .55, y + .55, z0, z0 + 1.7), [], FLAT, 'pane'); continue
                    H.append(rect(y - .55, y + .55, z0, z0 + 1.7)); e = [*H[-1], H[-1][0]]; strip(m, [(0, *t) for t in e], [(-.3, *t) for t in e], STONE); pane(m, H[-1], [], -.3, 'pane')
        s.wall(a, b, (5.5, z), H, 'Z', plain=True); s.put(m, a, b)
    FAR or skirt(s.m, O[:9], [(0, 24.3), (.2, 24.4), (.2, 24.55), (0, 24.6)], STONE, (.8, .78, .74)); FAR or skirt(s.m, O[8:], [(0, 27.6), (.2, 27.7), (.2, 27.85), (0, 27.9)], STONE, (.8, .78, .74))
    plate(s.m, [*O[:9], (109.4, -36.3), (105.1, -27.0), (102.6, -25.4), (91.5, -26.7), (78.9, -21.5), (67.4, -16.7), (63.6, -15.5)], 24.35, 'floor'); W0, W1 = (105.0, -36.9), (111.6, 13.9)          # the east wing: one pitch up to its inner wall
    s.m.add([(115.1, -36.0, 27.8), (122.4, 9.1, 27.8), (*W1, 29.9), (*W0, 29.9)], [[0, 1, 2, 3]], 'tile'); s.wall(W1, W0, (16, 29.9), zone='X', plain=True); [s.m.add([(*a, 16), (*b, 16), (*b, zb), (*a, za)], [[0, 1, 2, 3]], 'wall') for a, b, za, zb in ((W0, (114.99, -35.38), 29.8, 27.7), ((122.22, 9.07), W1, 27.7, 29.8))]
    plate(s.m, [(62.5, 23.3), (68.6, 23.6), (77.7, 23.3), (86.2, 22.5), (102.5, 17.8), W1, (108.6, 6.0), (107.9, 7.6), (92.5, 11.2), (77.4, 13.6), (71.5, 17.5), (64.6, 18.8)][::-1], lambda u, v: 28.5 - .17 * max(0, 22.5 - .26 * max(0, u - 84) - v), 'floor'); plate(s.m, [(102.6, -25.4), (105.1, -27.0), (109.6, 7.0), (107.9, 7.6), (107.4, 4.5)], 24.35, 'floor')
    Q = [np.array(q) for q in YARD]                                                          # arcades face the yard: walls run clockwise
    for a, b in list(zip(Q[1:], Q[2:]))[1:8]:
        a, b = b, a; l = math.hypot(*(b - a)); H = []; m = Mesh(); k = max(1, int(l / L(4.4, 6.5))); w = l / k
        for i in range(k):
            g = ogive((i + .5) * w, w * .62, 17.0, 19.6, 21.3, L(5, 3))
            if FAR: pane(m, g, [], FLAT, 'dark'); continue
            H.append(g); e = [*g, g[0]]; strip(m, [(0, *t) for t in e], [(-.7, *t) for t in e], STONE, tint=(.8, .77, .7)); pane(m, g, [], -.7, 'dark')
        s.wall(a, b, (16.0, 27.3 if a[1] + b[1] > 10 else 24.4), H, 'X', plain=True); s.put(m, a, b)
    plate(s.m, YARD, 16.9, 'floor')
PIECES = dict(front=(front,), north=(north,), south=(south,), apse=(crossing, apse), cloister=(cloister,))
