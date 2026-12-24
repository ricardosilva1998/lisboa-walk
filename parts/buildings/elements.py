# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Building elements: window, balcony, cornice, balustrade, roof, dormer, awning... Reusable for the rest of the square."""
import math, random, bpy, numpy as np
from mesh import *
rnd = random.Random(1755)
STONE, PALE, GREYP = 'c2bab0', 'd3cfc4', 'b5ada3'

class Building:
    """Collects one elevation: merged stone and plaster (m), iron, glass, paint instructions for its texture, and window instances."""
    def __init__(s, key, y0, y1, ztop):
        s.key, s.y0, s.y1, s.z0, s.z1 = key, y0, y1, 4.0, ztop; s.fac = f'facade_{key}'
        s.m, s.iron, s.glass, s.ops, s.holes, s.inst = Mesh(), Mesh(), Mesh(), [], [], []; s.last = -1
    def block(s, o0, o1, y0, y1, z0, z1, b=.008, rgb=STONE, course=None):
        box(s.m, o0, o1, y0, y1, z0, z1, s.fac, b); s.ops.append(('stone', (y0, y1, z0, z1), rgb) + ((course,) if course else ()))
    def shape(s, poly, o0, o1, b=.008, rgb=STONE): prism(s.m, poly, o0, o1, s.fac, b); s.ops.append(('stone', poly, rgb))
    def dirt(s, kind, y0, y1, z, length, k): s.ops.append((kind, y0, y1, z, length, k))

# ---------------------------------------------------------------- windows
_sash = {}
def sash(w, h, rise=0, leaves=2, rows=2, trans=.32, panel=0, frame='green'):
    """Joinery of one window, centred on y = 0, sill at z = 0: painted outer frame, white casements, glazing bars.
    trans: height share of the fixed light on top; panel: solid foot of a French window. Returns (Mesh, panes)."""
    key = (w, h, rise, leaves, rows, trans, panel, frame)
    if key in _sash: return _sash[key]
    m, panes, W = Mesh(), [], 'white'; a = w / 2; f = .045; zt = h - rise; bar = lambda y0, y1, z0, z1, o1, mat=W: box(m, -.2, o1, y0, y1, z0, z1, mat, .004)
    for y0, y1, z0, z1 in ((-a, -a + f, 0, zt), (a - f, a, 0, zt), (-a, a, 0, f)): bar(y0, y1, z0, z1, -.12, frame)
    hi, lo = arc(-a, a, zt, rise), [(y * (a - f) / a, z - f) for y, z in arc(-a, a, zt, rise)]
    lo2 = [(y * (a - f - .05) / a, z - f - .05) for y, z in arc(-a, a, zt, rise)]; P = lambda o, q: [(o, y, z) for y, z in q]
    strip(m, P(-.12, lo), P(-.12, hi), frame); strip(m, P(-.2, lo), P(-.12, lo), frame); strip(m, P(-.145, lo2), P(-.145, lo), W); strip(m, P(-.2, lo2), P(-.145, lo2), W)
    a -= f; s = .05; zm = h * (1 - trans); bar(-a, a, zm - .035, zm + .035, -.115, frame if frame != 'green' or h > 2.6 else W); lw = 2 * a / leaves
    for i in range(leaves):
        y0, y1 = -a + i * lw, -a + (i + 1) * lw; g0, g1 = y0 + s, y1 - s
        for q0, q1 in ((y0, g0), (g1, y1)): bar(q0, q1, f, zm - .035, -.14); bar(q0 + (0 if q0 == y0 else .01), q1 - (0 if q1 == y1 else .01), zm + .035, zt + rise * .55 if rise and 0 < i + (q0 != y0) < leaves else zt - f, -.145)
        b0 = f + max(s + .02, panel); bar(g0, g1, f, b0, -.142); bar(g0, g1, zm - .035 - s, zm - .035, -.14); bar(g0, g1, zm + .035, zm + .035 + .04, -.145)
        if panel: bar(g0 + .05, g1 - .05, f + .08, b0 - .06, -.13)
        n = rows; zs = [b0 + (zm - .035 - s - b0) * j / n for j in range(n + 1)]
        for z in zs[1:-1]: bar(g0, g1, z - .012, z + .012, -.15)
        panes += [(g0, g1, p, q) for p, q in zip(zs, zs[1:])] + [(g0, g1, zm + .075, h - f)]
    _sash[key] = (m, panes); return _sash[key]

def glaze(b, y, z, w, h, panes, cell=None):
    """Panes as single quads, each hung a touch out of true so reflections break up; the room behind comes from the interiors sheet."""
    if cell is None:
        cell = rnd.choice([i for i in range(16) if i % 16 != b.last]); b.last = cell
    cx, cy = cell % 4, cell // 4; flip = rnd.random() < .5
    for y0, y1, z0, z1 in panes:
        ty, tz = rnd.gauss(0, .006), rnd.gauss(0, .006); yc, zc = (y0 + y1) / 2, (z0 + z1) / 2; q = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        uv = [((cx + .02 + .96 * (.5 + (-1 if flip else 1) * p / w)) / 4, (cy + .01 + .98 * r / h) / 4) for p, r in q]
        b.glass.add([(-.17 + ty * (p - yc) + tz * (r - zc), y + p, z + r) for p, r in q], [[0, 1, 2, 3]], 'glass', uv=uv)

def window(b, y, z0, z1, w, rise=0, surround='eared', t=.2, sill=True, cell=None, **kw):
    """One opening: hole in the wall, stone surround, joinery instance, glass."""
    h = z1 - z0; m, panes = sash(w, h, rise, **kw); b.inst.append((m, f'sash_{w}x{h:.2f}', y, z0)); glaze(b, y, z0, w, h, panes, cell); b.holes.append((y - w / 2, y + w / 2, z0, z1)); a = w / 2; zs = z1 - rise
    if surround == 'eared':
        e = .065; zt = z1 + .25
        for s in (-1, 1):
            q = lambda p, r: (y + min(s * p, s * r), y + max(s * p, s * r))
            b.block(-.26, .045, *q(a, a + t), z0, zs); b.block(-.02, .045, *q(a + t, a + t + e), zs - .32, zs + (.12 if rise else .16)); b.block(-.02, .045, *q(a + t, a + t + e), z0 - (.16 if sill else 0), z0 + .16)
        lo = arc(y - a, y + a, zs, rise)
        if rise: up = [(p, r) for p, r in arc(y - a - t - e, y + a + t + e, zs + .12, rise + .16)][::-1]; poly = [(y - a - t, zs)] * (0) + lo + [(y + a + t, zs), (y + a + t, zs + .12)] + up + [(y - a - t, zs + .12), (y - a - t, zs)]
        else: k = a * .72; poly = lo + [(y + a + t, zs), (y + a + t, zs + .16), (y + a + t + e, zs + .16), (y + a + t + e, zt - .02), (y + k + .06, zt - .02), (y + k, zt + .05), (y - k, zt + .05), (y - k - .06, zt - .02), (y - a - t - e, zt - .02), (y - a - t - e, zs + .16), (y - a - t, zs + .16), (y - a - t, zs)]
        b.shape(poly, -.26, .047)
        if sill: b.block(-.26, .075, y - a - t - .02, y + a + t + .02, z0 - .16, z0); b.dirt('drip', y - a - t, y + a + t, z0 - .16, 1.0, .55)
        b.dirt('soot', y - a - t, y + a + t, zs + .1, .25, .18)
    elif surround == 'plain':
        b.block(-.26, .04, y - a - t, y - a, z0, z1); b.block(-.26, .04, y + a, y + a + t, z0, z1); b.block(-.26, .05, y - a - t, y + a + t, z1, z1 + t * 1.15)
        if sill: b.block(-.26, .07, y - a - t, y + a + t, z0 - .12, z0); b.dirt('drip', y - a - t, y + a + t, z0 - .12, .9, .5)
    else:                                                       # plastered reveal, thin stone sill
        for q0, q1, r0, r1 in ((y - a - .03, y - a, z0, z1), (y + a, y + a + .03, z0, z1), (y - a - .03, y + a + .03, z1, z1 + .03)): b.block(-.26, .004, q0, q1, r0, r1, 0, GREYP)
        if sill: b.block(-.26, .05, y - a - .06, y + a + .06, z0 - .07, z0); b.dirt('drip', y - a, y + a, z0 - .07, .9, .5)

# ---------------------------------------------------------------- balconies
def railing(m, path, z, h=1.0, style='bars', mat='iron', gap=.115, top=None):
    """Wrought-iron balustrade along a plan path [(o, y)...]. Styles: bars, lace (bars with rings and scrolls), turned (cast balusters)."""
    p = np.array(path, float); seg = np.linalg.norm(np.diff(p, axis=0), axis=1); cum = np.r_[0, np.cumsum(seg)]; at = lambda s: (np.interp(s, cum, p[:, 0]), np.interp(s, cum, p[:, 1]))
    line = lambda zz, r, n=5, **k: tube(m, [(o, y, z + zz) for o, y in p], r, top or mat, n, **k)
    line(h, .026 if style == 'turned' else .02, 6, flat=.6); line(.07, .012, 4)
    if style != 'turned': line(h - .1, .009, 4)
    else: line(h - .13, .012, 4)
    n = max(2, round(cum[-1] / gap))
    for i in range(n + 1):
        o, y = at(cum[-1] * i / n); post = i in (0, n) or i % 12 == 0
        if style == 'turned' and not post:
            lathe(m, [(.016, .07), (.016, .15), (.033, .19), (.016, .23), (.015, .34), (.030, .45), (.015, .57), (.015, .72), (.031, .76), (.016, .80), (.016, h - .13)], (o, y, z), mat, 6)
        else: r = .015 if post else (.019 if style == 'turned' else .0075); tube(m, [(o, y, z), (o, y, z + h)], r, mat, 4)
        if style == 'lace' and i < n:
            o2, y2 = at(cum[-1] * (i + .5) / n); d = np.array([o2 - o, y2 - y]); d /= np.linalg.norm(d) + 1e-9
            for zc, r in ((h - .05, .036), (.125, .045)): tube(m, [(o2 + d[0] * r * math.cos(w), y2 + d[1] * r * math.cos(w), z + zc + r * math.sin(w)) for w in np.linspace(0, math.tau, 7)], .005, mat, 3)

def slab(b, y0, y1, z, th=.24, out=.9, rgb=PALE, bow=0, drip=.7, mat='stone'):
    """Balcony slab with a moulded nose. bow > 0 rounds the front in plan. Returns the railing path."""
    n = 14 if bow else 2; ys = np.linspace(y0, y1, n); u = (ys - (y0 + y1) / 2) / ((y1 - y0) / 2); out_ = out + (bow * (1 - u ** 2) if bow else 0 * u)
    prof = [(-.30, 0), (-.10, 0), (-.07, .3), (-.02, .42), (0, .5), (0, .92), (-.015, 1)]; rows = [[(o + d if d > -.29 else 0, y, z - th + th * k) for o, y in zip(out_, ys)] for d, k in prof]; t = lambda k: (k, k * .99, k * .96)
    for i, (a, c) in enumerate(zip(rows, rows[1:])):
        if i < 2: strip(b.m, a, c, mat if i else 'plaster', bool(bow), t(1 if i < 1 else .93)); continue
        k = len(a); b.m.add(a + c, [[j, j + 1, k + j + 1, k + j] for j in range(k - 1)], 'edge', bool(bow), uv=[(y / 8, max(.02, .02 + .96 * (prof[i + r][1] - .42) / .58)) for r in (0, 1) for _, y, _ in a])     # stained marble front
    strip(b.m, rows[-1], [(0, y, z) for y in ys], mat, tint=t(.62))
    for y, rev in ((y0, 1), (y1, -1)):
        k = 0 if rev == 1 else -1; e = [r[k] for r in rows] + [(0, y, z)]; b.m.add(e, [list(range(len(e)))[::rev]], mat, tint=t(.85))
    b.dirt('drip', y0, y1, z - th, drip, .5); b.dirt('soot', y0, y1, z - th, .35, .35); q = .07; end = lambda y, s: [(.02, y + s * q)]
    return end(y0, 1) + [(o - q, min(max(y, y0 + q), y1 - q)) for o, y in zip(out_, ys)] + end(y1, -1)

def corbel(b, y, z, w=.2, d=.6, h=.42):
    """Scrolled stone bracket under a balcony."""
    pr = [(0, z - h), (d * .22, z - h * .97), (d * .30, z - h * .8), (d * .34, z - h * .5), (d * .55, z - h * .30), (d * .9, z - h * .26), (d, z - h * .14), (d, z)]; n = len(pr)
    v = [(o, y + s * w / 2, zz) for s in (-1, 1) for o, zz in pr]; b.m.add(v, [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)], b.fac)
    for k, r in ((0, 1), (n, -1)): b.m.add([(0, v[k][1], z)] + v[k:k + n], [list(range(n + 1))[::r]], b.fac)
    b.ops.append(('stone', (y - w / 2, y + w / 2, z - h, z), STONE))

# ---------------------------------------------------------------- mouldings, parapets
def cornice(b, y0, y1, z, h=.45, d=.42, rgb=PALE, dentils=0, mat=None):
    """Crowning moulding, top at z."""
    p = [(0, z - h), (.06, z - h), (.06, z - h * .82), (.12, z - h * .76), (d * .42, z - h * .52), (d * .5, z - h * .5), (d * .5, z - h * .42), (d * .86, z - h * .42), (d * .86, z - h * .2), (d * .93, z - h * .14), (d, z - h * .04), (d, z), (0, z + .02)]
    run(b.m, p, y0, y1, mat or b.fac); b.ops.append(('stone', (y0, y1, z - h, z), rgb)); b.dirt('soot', y0, y1, z - h * .95, .5, .4); b.dirt('drip', y0, y1, z - h, 1.0, .35); b.dirt('drip', y0, y1, z, .3, .9); b.dirt('soot', y0, y1, z, .10, .5)
    if dentils:
        n = round((y1 - y0) / dentils)
        for i in range(n): y = y0 + (i + .25) * (y1 - y0) / n; b.block(.1, d * .5 + .1, y, y + dentils * .52, z - h * .74, z - h * .45, .006, rgb)

def balustrade(b, y0, y1, z, h, groups, o=0.0, rgb='d8d5cc', base=.20):
    """Solid white parapet with openings filled by turned stone balusters: groups = [(ya, yb)...]."""
    b0, b1 = z + base, z + h - .17; D = .24; edges = [y0] + [v for g in groups for v in g] + [y1]; P = lambda *q: b.block(o - D, *q, rgb=rgb)
    P(o + .04, y0, y1, z, b0); P(o + .05, y0, y1, b1, z + h)
    for a, c in zip(edges[::2], edges[1::2]): P(o + .015, a, c, b0, b1)
    prof = [(.055, 0), (.055, .05), (.035, .08), (.066, .29), (.04, .55), (.03, .77), (.045, .84), (.055, .93), (.055, 1)]; hh = b1 - b0
    for a, c in groups:
        n = round((c - a) / .165)
        for i in range(n): lathe(b.m, [(r, k * hh) for r, k in prof], (o - D / 2, a + (i + .5) * (c - a) / n, b0), 'stone', 6, tint=(1.0, 1.0, .99))
        box(b.m, o - D - .01, o - D, a - .1, c + .1, b0 - .05, b0, 'stone')
    b.m.add([(o - D, y, zz) for y in (y0, y1) for zz in (z, b0)], [[0, 1, 3, 2]], 'stone'); b.dirt('drip', y0, y1, z + h, .6, .6); b.dirt('drip', y0, y1, b0, .3, .4)

def pilaster(b, y, w, z0, z1, d=.09, rgb=GREYP, cap=True):
    b.block(0, d, y - w / 2, y + w / 2, z0, z1, .01, rgb, (.95, w * 1.4))
    if cap: b.block(0, d + .05, y - w / 2 - .05, y + w / 2 + .05, z1, z1 + .09, .01, rgb); b.block(0, d + .02, y - w / 2 - .02, y + w / 2 + .02, z1 + .09, z1 + .3, .01, rgb)

# ---------------------------------------------------------------- roofs
def tile_roof(m, y0, y1, oe, ze, or_, zr, dark=0.0, pitch=.215, row=.40, ends=True):
    """Lisbon canal tiles: every cover tile and pan is real, laid a little crooked. Eave (oe, ze) to ridge (or_, zr).
    ends=False closes the tile ends at the eave only, enough for roofs seen from below."""
    e, r = np.array([oe, ze]), np.array([or_, zr]); L = np.linalg.norm(r - e); s = (r - e) / L; nn = np.array([-s[1], s[0]]) * (-1 if s[0] > 0 else 1); nn = nn if nn[1] > 0 else -nn
    rows, cols = math.ceil(L / row), round((y1 - y0) / pitch); pt = lambda t, h, y: (*((e + s * t + nn * h)[:1]), y, (e + s * t + nn * h)[1])
    for c in range(cols):
        yc = y0 + (c + .5) * (y1 - y0) / cols; drift = rnd.gauss(0, .008)
        for i in range(rows):
            t0, t1 = i * row - .04 + rnd.gauss(0, .008), min(L, (i + 1) * row + .04); k = max(.35, rnd.gauss(.93 - .3 * dark, .13)); t = (k, k * rnd.uniform(.92, 1.06), k * rnd.uniform(.88, 1.1))
            if rnd.random() < .10 + .25 * dark: t = (t[0] * .62, t[1] * .72, t[2] * .8)
            y = yc + drift + rnd.gauss(0, .005); v = []
            for tt, rr, up in ((t0, .078, .034), (t1, .064, .008)): v += [pt(tt, up + rr * 1.0 * math.sin(w), y - rr * math.cos(w)) for w in (0, .75, 1.57, 2.39, 3.14)]
            m.add(v, [[j, j + 1, j + 6, j + 5] for j in range(4)], 'clay', True, t)
            if ends or i == 0: m.add(v[:5], [[4, 3, 2, 1, 0]], 'clay', False, tuple(q * .45 for q in t))
            if i % 2 == 0 or True: m.add([pt(tt, up, yc + q) for tt, up in ((t0 - .02, .02), (t1, 0)) for q in (pitch * .22, pitch * .5, pitch * .78)], [[0, 1, 4, 3], [1, 2, 5, 4]], 'clay', True, [tuple(q * .7 for q in t), tuple(q * .5 for q in t), tuple(q * .7 for q in t)] * 2)
    tube(m, [pt(L, .03, y) for y in np.linspace(y0, y1, max(2, int((y1 - y0) / .4)))], .10, 'clay', 8, True, (.85, .85, .85))
    m.add([pt(0, -.02, y0), pt(0, -.02, y1), pt(L, -.02, y1), pt(L, -.02, y0)], [[0, 1, 2, 3]], 'clay', tint=(.3, .28, .27))

def dormer(b, y, z, w, h, of, back, curved=True, mat='lead', face=None, wmat='white'):
    """Dormer with its own window; of = where its front stands, back = how far it runs into the roof."""
    a = w / 2; rise = .16 if curved else 0; top = [(y + p, z + q) for p, q in arc(-a, a, h, rise, 8)]; ov = [(y + p * 1.07, z + q) for p, q in arc(-a, a, h + .05, rise, 8)]; q = .12; f = face or mat; sub = Mesh(); P = lambda o, r: [(o, *s) for s in r]
    for s in (-1, 1):
        box(sub, of - .1, of, min(y + s * a, y + s * (a - q)), max(y + s * a, y + s * (a - q)), z, z + h, f, .01); c = [(of, y + s * a, z), (of, y + s * a, z + h), (of - back, y + s * a, z + h), (of - back, y + s * a, z)]; sub.add(c, [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], mat)
    prism(sub, [(y - a + q, z + h - .12), (y + a - q, z + h - .12), (y + a - q, z + h)] + top[::-1][1:-1] + [(y - a + q, z + h)], of - .1, of, f, .01); box(sub, of - .1, of + .03, y - a, y + a, z, z + .09, f, .01)
    strip(sub, P(of + .07, ov), P(of - back, ov), mat, True); strip(sub, P(of + .07, top), P(of + .07, ov), mat); strip(sub, P(of, top), P(of + .07, top), mat); b.m.join(sub)
    sm, panes = sash(round(w - 2 * q, 3), round(h - .21, 3), 0, 2, 2, .32, 0, 'white'); b.inst.append((sm, f'dormer_{w}', y, z + .09, of + .1)); g = Mesh(); old, b.glass = b.glass, g; glaze(b, y, z + .09, w - 2 * q, h - .21, panes); b.glass = old; old.join(g, (of + .1, 0, 0))

def chimney(m, o, y, z0, z1, w=.7, d=.9, mat='plaster'):
    box(m, o - d / 2, o + d / 2, y - w / 2, y + w / 2, z0, z1, mat, .02, True, (.85, .84, .8)); box(m, o - d / 2 - .06, o + d / 2 + .06, y - w / 2 - .06, y + w / 2 + .06, z1, z1 + .1, mat, .02, True, (.6, .6, .6))
    for k in (-.18, .18): tube(m, [(o + k, y, z1 + .1), (o + k, y, z1 + .5)], .09, 'clay', 8, True, (.8, .8, .8))

# ---------------------------------------------------------------- street furniture on the wall
def drainpipe(m, y, z0, z1, o=.09, r=.05, mat='pipe'):
    tube(m, [(o, y, z) for z in np.linspace(z0, z1, 6)], r, mat, 8)
    for z in np.arange(z0 + .8, z1, 2.1): tube(m, [(o, y, z - .025), (o, y, z + .025)], r + .012, mat, 8); box(m, 0, o, y - .012, y + .012, z - .02, z + .02, mat)
def cable(m, pts, sag=.03, r=.007, mat='rubber'):
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]): t = np.linspace(0, 1, 7); tube(m, [(.055, y0 + (y1 - y0) * k, z0 + (z1 - z0) * k - sag * 4 * k * (1 - k)) for k in t], r, mat, 4)
def ac_unit(m, y, z, o=.12):
    box(m, o, o + .3, y - .42, y + .42, z, z + .58, 'grey', .012, True); c = [(.0, 0)]
    for r in (.24, .19, .14, .09, .04): tube(m, [(o + .305, y - .12 + r * math.cos(w), z + .29 + r * math.sin(w)) for w in np.linspace(0, math.tau, 15)], .005, 'iron', 3)
    prism(m, [(y - .12 + .235 * math.cos(w), z + .29 + .235 * math.sin(w)) for w in np.linspace(0, math.tau, 15)[:-1]], o + .3, o + .302, 'rubber')
    for s in (-.3, .3): box(m, 0, o + .3, y + s - .015, y + s + .015, z - .04, z, 'grey')
def awning(m, y0, y1, z, out, drop, tint=(1, 1, 1), val=.25):
    """Folding-arm canvas awning with a loose valance."""
    n = max(12, int((y1 - y0) / .07)); ys = np.linspace(y0, y1, n + 1); P = []
    for k in np.linspace(0, 1, 5): P.append([(.12 + (out - .12) * k, y, z - drop * k - (.055 + .02 * math.sin(y * 7) + .012 * math.sin(y * 17 + 4 * k)) * math.sin(math.pi * k)) for y in ys])
    for a, c in zip(P, P[1:]): strip(m, c, a, 'cloth', True, tint)
    e = P[-1]; w = [(o + .022 * math.sin(y * 21) + .012 * math.sin(y * 8), y, q - val * (.80 + .20 * abs(math.sin((y - y0) * math.pi / .24)))) for o, y, q in e]; strip(m, w, e, 'cloth', True, tuple(t * .97 for t in tint)); box(m, 0, .14, y0 - .03, y1 + .03, z - .06, z + .1, 'grey', .02)
    tube(m, [e[0], e[-1]], .025, 'grey', 6)
    for y in (y0 + .35, y1 - .35): tube(m, [(.1, y, z - .1), (.1 + (out - .1) * .5, y + .25, z - .12 - drop * .45), (out - .03, y, z - drop - .03)], .018, 'grey', 5)
def lantern(m, o, y, z, s=1.0):
    """Wrought-iron wall lantern hanging from a scroll arm."""
    tube(m, [(0, y, z + .62 * s), (o * .5, y, z + .80 * s), (o * .9, y, z + .78 * s), (o, y, z + .62 * s)], .018 * s, 'iron', 5); q = lambda r, zz, n=6: [(o + r * s * math.cos(w), y + r * s * math.sin(w), z + zz * s) for w in np.arange(n + 1) * math.tau / n]
    for r0, z0, r1, z1, mt in ((.13, .36, .17, .42, 'iron'), (.17, .42, .05, .56, 'iron'), (.05, .56, .03, .62, 'iron'), (.07, 0, .125, .36, 'lampglass'), (.02, -.06, .075, 0, 'iron')): strip(m, q(r0, z0), q(r1, z1), mt)
    for a, c in zip(q(.075, 0), q(.13, .36)): tube(m, [a, c], .008 * s, 'iron', 4)
    lathe(m, [(.012 * s, .0), (.012 * s, .09 * s), (.030 * s, .13 * s), (.034 * s, .18 * s), (.016 * s, .25 * s), (.002, .27 * s)], (o, y, z), 'opal', 7)      # frosted bulb behind clear panes (photo 295)
def floodlight(m, o, y, z):
    box(m, o, o + .16, y - .14, y + .14, z - .34, z - .12, 'grey', .015, True); [box(m, o + .16, o + .175, y - .13 + i * .044, y - .115 + i * .044, z - .335, z - .16, 'white') for i in range(6)]; [tube(m, [(o + .08, y + k, z), (o + .08, y + k, z - .2)], .008, 'iron', 4) for k in (-.15, .15)]
