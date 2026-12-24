# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shallow carving as height fields: Clay is a slab seen from the front, every form is laid over what is there and hides what lies deeper.
Centimetres everywhere, (0, 0) at the lower left corner of the slab. Plain numpy, so a piece can be looked at without Blender."""
import math, numpy as np
from tex import inside, smooth

def curve(pts, n=6, closed=False):
    """Smooth line through points of any number of columns (Catmull-Rom); a point given twice makes a corner."""
    p = np.array(pts, float); q = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]); out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        if np.allclose(b, c): continue
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [p[-1]])

def blur(a, r):
    """Mean over a square of 2 r + 1 points."""
    for ax in (0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in (0, 1)], 'edge'), ax, dtype=float); a = np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(c.shape[ax] - 2 * r - 1), ax); a = a / (2 * r + 1)
    return a
def sky(h, k, around, reach=24, n=16):
    """How much of the light of the sky reaches every point of a height field in cm, 0..1, more of it from above than from below. around: the same field with `reach` cm of its surroundings, so that a frame darkens too."""
    p = round(reach * k); H, W = h.shape; gy, gz = (np.clip(np.gradient(blur(around, 1), axis=a) * k, -3, 3)[p:p + H, p:p + W] for a in (1, 0)); out = np.zeros(h.shape, np.float32); total = 0.
    steps = np.unique(np.round(np.geomspace(1.5, p - 1, 15)).astype(int))
    for t in np.arange(n) * math.tau / n:
        c, q = math.cos(t), math.sin(t); top = np.full(h.shape, -9., np.float32)
        for d in steps: y, z = round(d * c), round(d * q); top = np.maximum(top, (around[p + z:p + z + H, p + y:p + y + W] - h) * k / math.hypot(y, z))
        w = 1 + .55 * q; total += w; out += w * np.cos(np.clip(np.arctan(top) - np.arctan(gy * c + gz * q), 0, math.pi / 2)) ** 2
    return out / total
def shaded(h, k, around, sun):
    """Is a point in the shadow of the relief? sun: direction to it as (out, right, up)."""
    p = around.shape[0] - h.shape[0] >> 1; H, W = h.shape; o, y, z = sun; g = math.hypot(y, z); hit = np.zeros(h.shape, bool)
    for d in np.unique(np.round(np.geomspace(1.5, p - 1, 26)).astype(int)): a, b = round(d * y / g), round(d * z / g); hit |= around[p + b:p + b + H, p + a:p + a + W] > h + math.hypot(a, b) / k * o / g + .15
    return hit

class Clay:
    def __init__(s, w, h, k=4):
        s.w, s.hh, s.k = w, h, k; s.Y, s.Z = np.meshgrid((np.arange(round(w * k)) + .5) / k, (np.arange(round(h * k)) + .5) / k); s.h = np.zeros(s.Y.shape, np.float32); s.ink = np.zeros(s.Y.shape, np.float32)      # ink: 1 = a hole so deep that it stays black
    def _win(s, a, b, r):
        lo, hi = np.minimum(a, b) - r, np.maximum(a, b) + r; n, m = s.h.shape
        return slice(max(0, int(lo[1] * s.k)), max(0, min(n, int(hi[1] * s.k) + 1))), slice(max(0, int(lo[0] * s.k)), max(0, min(m, int(hi[0] * s.k) + 1)))
    def _segs(s, p, r):
        """Every piece of a line with its window, distance and position along it."""
        for i, (a, b) in enumerate(zip(p, p[1:])):
            w = s._win(a[:2], b[:2], r if np.isscalar(r) else max(r[i], r[i + 1]))
            Y, Z = s.Y[w], s.Z[w]
            if not Y.size: continue
            d = b[:2] - a[:2]; t = np.clip(((Y - a[0]) * d[0] + (Z - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1); yield w, np.hypot(Y - a[0] - t * d[0], Z - a[1] - t * d[1]), t, a, b
    def put(s, x, soft=0):
        """Lay a height over the slab; soft: width in height over which the two melt together."""
        if soft: d = np.clip(.5 + .5 * (x - s.h) / soft, 0, 1); m = s.h + (x - s.h) * d + soft * d * (1 - d); s.h = np.where(x > -50, m, s.h).astype(np.float32)
        else: s.h = np.maximum(s.h, x).astype(np.float32)
        return s
    def limb(s, pts, base=0, flat=.8, soft=0, n=8, p=2):
        """Round member along (y, z, radius[, base]): arms, fingers, ropes, locks of hair. p: 2 = round, 5 = flat ribbon."""
        c = np.array([(*q, base) if len(q) == 3 else q for q in pts], float); c = curve(c, n) if len(c) > 2 else c; x = np.full(s.h.shape, -99., np.float32)
        for w, d, t, a, b in s._segs(c, c[:, 2]): r = np.maximum(a[2] + (b[2] - a[2]) * t, .01); x[w] = np.maximum(x[w], np.where(d < r, a[3] + (b[3] - a[3]) * t + flat * r * np.maximum(1 - (d / r) ** p, 0) ** (1 / p), -99))
        for e in (4, 2, 1) if c[:, 2].max() > 3.5 else ():      # a bent line leaves creases across a thick member: smooth it by itself, inside its own outline
            m = (x > -50).astype(np.float32); f = np.where(m > 0, x, 0)
            for ax in (0, 1): f, m = (np.roll(q, e, ax) + 2 * q + np.roll(q, -e, ax) for q in (f, m))
            x = np.where(x > -50, f / np.maximum(m, 1e-6), -99)
        return s.put(x, soft)
    def dist(s, line, reach):
        d = np.full(s.h.shape, float(reach), np.float32)
        for w, e, *_ in s._segs(np.asarray(line, float), reach): d[w] = np.minimum(d[w], e)
        return d
    def sheet(s, outline, base, rise, edge, folds=(), soft=0, n=6, cloth=None):
        """Flat form inside a closed outline with a rounded rim: cloth, wings, medals. folds = [(line, width, height)...] on top; cloth: extra height as f(Y, Z)."""
        p = curve(outline, n, True); q = inside(p, s.Y, s.Z); d = np.where(q, s.dist(np.concatenate([p, p[:1]]), edge), 0) / edge; x = base + rise * np.sqrt(1 - (1 - d) ** 2)
        for line, w, a in folds: x += a * np.exp(-(s.dist(curve(line, 6), 3 * w) / w) ** 2) * smooth(0, .7, d)
        if cloth: x += cloth(s.Y, s.Z) * d
        return s.put(np.where(q, x, -99), soft)
    def groove(s, line, w, a, n=6):
        """Cut (a < 0) or raise a soft line on what is there."""
        s.h = np.where(s.h > 0, np.maximum(s.h + a * np.exp(-(s.dist(curve(line, n) if len(line) > 2 else line, 3 * w) / w) ** 2), .15), 0).astype(np.float32); return s
    def dent(s, y, z, wy, wz, a, rot=0):
        c, q = math.cos(rot), math.sin(rot); u, v = (s.Y - y) * c + (s.Z - z) * q, (s.Z - z) * c - (s.Y - y) * q
        s.h = np.where(s.h > 0, np.maximum(s.h + a * np.exp(-(u / wy) ** 2 - (v / wz) ** 2), .15), 0).astype(np.float32); return s
    def ball(s, y, z, ry, rz=None, base=0, lift=None, rot=0, soft=0):
        rz = rz or ry; lift = .8 * min(ry, rz) if lift is None else lift; c, q = math.cos(rot), math.sin(rot); u, v = ((s.Y - y) * c + (s.Z - z) * q) / ry, ((s.Z - z) * c - (s.Y - y) * q) / rz; e = 1 - u * u - v * v
        return s.put(np.where(e > 0, base + lift * np.sqrt(np.maximum(e, 0)), -99), soft)
    def leaf(s, y, z, a, l, w, b0, b1, curl=0., rib=1., tip=.62, bulge=.34, tilt=0.):
        """Pointed leaf from its root along angle a, l long and w wide, that rises from b0 to its tip at b1 and drops there: cupped, with a cut along the middle; tilt lifts one side, for feathers that overlap."""
        c, q = math.cos(a), math.sin(a); o = np.array((y, z)); win = s._win(o, o + l * np.array((c, q)), w * .6 + abs(curl) * l); Y, Z = s.Y[win] - y, s.Z[win] - z; u = (Y * c + Z * q) / l
        with np.errstate(all='ignore'): half = np.where((u > 0) & (u < 1), (1 + tip) * np.clip(u, 0, 1) ** (tip * .9) * np.clip(1 - u, 0, 1) ** tip, 0); v = (Z * c - Y * q - curl * l * u * u) / (w / 2); e = np.where(half > .02, v / half, 9)
        x = b0 + (b1 - b0) * np.clip(u, 0, 1) ** 1.2 + bulge * w * half * np.sqrt(np.clip(1 - e * e, 0, 1)) + tilt * np.clip(e, -1, 1) - rib * .16 * w * np.exp(-(v / .16) ** 2) * half; s.h[win] = np.where(np.abs(e) < 1, np.maximum(s.h[win], x), s.h[win]); return s
    def drape(s, outline, a, step, lift, bend=0., seed=1, thick=.7):
        """Cloth over what is there: inside the outline a thin layer with folds that run along angle a, about step cm apart, wander, split and fade; bend curves them all."""
        p = curve(outline, 6, True); q = inside(p, s.Y, s.Z) & (s.h > 0); d = np.where(q, s.dist(np.concatenate([p, p[:1]]), 2.5), 0) / 2.5; o = p.mean(0); u, v = (s.Y - o[0]) * math.cos(a) + (s.Z - o[1]) * math.sin(a), (s.Z - o[1]) * math.cos(a) - (s.Y - o[0]) * math.sin(a); v = v + bend * u * u
        g = np.random.default_rng(seed); w = sum(k * np.sin(u / l * f + v / l * c + ph) for k, l, f, c, ph in zip((.75, .45, .3), (19, 11, 7), g.uniform(.5, 1, 3), g.uniform(-.9, .9, 3), g.uniform(0, 6, 3))); x = np.abs(np.sin(math.pi * v / step + w)); fade = .55 + .45 * np.sin(u / (step * 3.1) + 1.7 * np.sin(v / step / 1.9 + g.uniform(0, 6)))
        s.h = np.where(q, s.h + (thick + lift * (x ** .8 - .35) * fade) * np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)), s.h).astype(np.float32); return s
    def crisp(s, r, a, low=.3):
        """Cut every fold and joint deeper and lift what lies between them: the difference from the mean over r cm, times a."""
        on = s.h > 0; m = on.astype(np.float32); f = np.where(on, s.h, 0).astype(np.float32); n = max(1, round(r * s.k / 2))
        for _ in range(2): f, m = blur(f, n), blur(m, n)
        s.h = np.where(on, np.maximum(s.h + a * (s.h - f / np.maximum(m, 1e-3)), low), 0).astype(np.float32); return s
    def finish(s):
        """Take the facets of the straight pieces out; the rim of the slab stays at exactly 0."""
        for ax in (0, 1, 0, 1): s.h = (np.roll(s.h, 1, ax) + 2 * s.h + np.roll(s.h, -1, ax)) / 4
        s.h[[0, 1, -2, -1]] = 0; s.h[:, [0, 1, -2, -1]] = 0; s.h[s.h < .06] = 0; return s
    def mirror(s): s.h = np.maximum(s.h, s.h[:, ::-1]); return s

def face(s, cy, cz, a, b, turn=0, roll=0, base=0, deep=.75, mouth='shut', eyes='carved', beard=0, stern=0, seed=0):
    """Head on an egg of half width a and half height b. turn: radians to the viewer's right; every feature sits on the egg and turns with it."""
    cr, sr = math.cos(roll), math.sin(roll)
    def at(l, v, q=1.): x, z = q * math.sin(l + turn) * math.cos(v), q * math.sin(v); return cy + cr * a * x - sr * b * z, cz + sr * a * x + cr * b * z, base + deep * a * q * math.cos(l + turn) * math.cos(v)
    U, V = ((s.Y - cy) * cr + (s.Z - cz) * sr) / a, ((s.Z - cz) * cr - (s.Y - cy) * sr) / b; jaw = 1 + .17 * np.clip(-V - .15, 0, 1) ** 1.4; e = 1 - (U * jaw) ** 2 - V * V      # narrower below
    s.put(np.where(e > 0, base + deep * a * np.sqrt(np.maximum(e, 0)) ** .8, -99)); k = a / 10; dent = lambda l, v, wy, wz, h, r=0: s.dent(*at(l, v)[:2], wy * k * max(.35, math.cos(l + turn)), wz * k, h * k, roll + r)
    def hole(e): s.h = np.where(e < 1, np.maximum(s.h - 2.6 * k * np.sqrt(np.clip(1 - e * e, 0, 1)), .5), s.h).astype(np.float32); s.ink = np.maximum(s.ink, smooth(1.05, .7, e))
    for g in (-1, 1):
        dent(.44 * g, .13, 3.2, 2.1, -2.3); dent(.42 * g, .30, 3.4, .9, .9 + .5 * stern, g * (.45 * stern - .14)); dent(.62 * g, -.22, 2.6, 2.4, .8)      # eye hollow, brow, cheek
        if eyes == 'carved': dent(.44 * g, .125, 1.7, .95, 1.6); dent(.44 * g, .19, 2.0, .35, .6); dent(.44 * g, .05, 1.7, .3, .35)
        else: hole(sum(((q - c) / w) ** 2 for q, c, w in zip((U, V), (.40 * g, .12), (.23, .085))))
    n = [at(0, v, q) for v, q in ((.26, .98), (.08, 1.06), (-.10, 1.17), (-.20, 1.17))]; s.limb([(y, z, r * k, h - 1.5 * r * k * .8) for (y, z, h), r in zip(n, (1.0, 1.0, 1.35, 1.2))], flat=1.5, soft=.5 * k)
    for g in (-1, 1): y, z, h = at(.17 * g, -.21, 1.04); s.ball(y, z, 1.05 * k, .85 * k, h - .3 * k, .9 * k, soft=.4 * k)
    dent(0, -.29, 2.6, .5, -.8)
    if mouth == 'open': dent(0, -.50, 3.6, 2.5, 1.0); hole((U / .27) ** 2 + ((V + .47) / .125) ** 2)
    else:
        w = [(-.30, -.44), (-.12, -.42), (0, -.43), (.12, -.42), (.30, -.44)] if mouth == 'shut' else [(-.38, -.36), (-.18, -.45), (0, -.47), (.18, -.45), (.38, -.36)]
        dent(0, -.385, 2.6, .6, .9); dent(0, -.50, 2.2, .7, 1.0); s.groove([at(*q)[:2] for q in w], .38 * k, -1.3 * k); dent(0, -.62, 2.2, .7, -.7)
    dent(0, -.82, 2.4, 1.6, .9)
    if beard:
        r = np.random.default_rng(seed)
        for v, m in ((-.42, 5), (-.62, 6), (-.85, 6), (-1.1, 5)):
            for l in np.linspace(-1.1, 1.1, m) * (1 if v > -.8 else .75):
                if abs(l) < .45 and v > -.55: continue
                y, z, h = at(l, max(v, -1.35), 1.0); f = beard * k; s.limb([(y, z, 1.5 * k, h - .6 * k), (y + r.uniform(-1, 1) * f, z - 2.2 * f, 1.3 * k, h - .4 * k), (y + r.uniform(-1.6, 1.6) * f, z - 4 * f, .5 * k, h - 1.2 * k)], flat=1.0)
        s.limb([(*at(-.28, -.37)[:2], .5 * k, at(-.28, -.37)[2] - .1 * k), (*at(0, -.33)[:2], .9 * k, at(0, -.33)[2]), (*at(.28, -.37)[:2], .5 * k, at(.28, -.37)[2] - .1 * k)], flat=1.0)
    return at
def locks(s, at, rows, r, seed=1, wave=1.):
    """Hair on a head: rows = [(height, from, to, count)...], short curls that hang from there."""
    g = np.random.default_rng(seed)
    for v, l0, l1, n in rows:
        for l in np.linspace(l0, l1, n):
            y, z, h = at(l, v, 1.03); y2, z2, h2 = at(l * 1.05 + g.uniform(-.1, .1) * wave, v - .22, 1.05); m = g.uniform(-.8, .8) * r * wave
            s.limb([(y, z, r, h - .2 * r), ((y + y2) / 2 + m, (z + z2) / 2, r * 1.1, h), (y2, z2, r * .6, h2 - .5 * r)], flat=1.)
