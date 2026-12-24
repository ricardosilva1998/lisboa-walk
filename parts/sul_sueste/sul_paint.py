# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Own pictures of this place, drawn by code: octagon floor, grey-blue marble, ten tile pictures with the arms of southern towns (photos 30, 31). tex/ is not in git."""
import math, pathlib
import numpy as np
import tex
from tex import fbm, hexc, smooth, normal
OUT = pathlib.Path(__file__).resolve().parent / 'tex'; TOWNS = ('SETÚBAL', 'ÉVORA', 'BEJA', 'ESTREMOZ', 'PORTALEGRE', 'FARO', 'LAGOS', 'TAVIRA', 'SILVES', 'PORTIMÃO')
def octagon():
    """1.8 m = 4 x 4 octagons with dark squares on their corners; cream and pink marble, every slab its own tone."""
    tex.R = np.random.default_rng(31); n = 1024; y, x = np.mgrid[0:n, 0:n] / n * 4; i, j = np.floor(y).astype(int) % 4, np.floor(x).astype(int) % 4; tone = tex.R.uniform(-1, 1, (4, 4, 2)); a, b = fbm(n, n, 1.5), fbm(n, n, 1.1, 6)
    c = hexc('dccfb9') * (1 + .06 * tone[i, j, :1] + .035 * a[..., None] + .015 * b[..., None]) * (1 + tone[i, j, 1:] * np.array([.035, -.01, -.05])); u, v = np.abs((x + .5) % 1 - .5), np.abs((y + .5) % 1 - .5); d = u + v      # distance from the nearest corner, as a diamond
    dark = smooth(.232, .222, d)[..., None]; c = c * (1 - dark) + hexc('3a4048') * (1 + .10 * a[..., None]) * dark; joint = np.maximum(smooth(.010, .003, np.abs(d - .235)), smooth(.006, .002, np.minimum(u, v)) * (d > .235)); c *= 1 - .32 * joint[..., None]; tex.save(c, 'octagon_c', 88)
def greymarble():
    """Grey marble with long white veins, all leaning the same way and folded in places (photos 30, 31)."""
    tex.R = np.random.default_rng(16); n = 1024; y, x = np.mgrid[0:n, 0:n] / n; a, b, e = fbm(n, n, 1.9), fbm(n, n, 1.6), fbm(n, n, 1.0, 8); c = hexc('868b90') * (1 + .09 * a + .05 * e)[..., None]
    for k, (f, w, s) in enumerate(((3, .11, .75), (7, .17, .62), (17, .30, .34))):      # vein count over the picture, width, strength
        t = f * (2 * x + y) + (.55 + .25 * k) * a + .35 * b; d = np.abs((t + .5) % 1 - .5); there = smooth(-.7, 1.1, fbm(n, n, 1.5, seed=40 + k)); v = np.exp(-(d / w) ** 2 * 6) * there; c = c + (hexc('e6e7e5') - c) * np.clip(s * v, 0, .85)[..., None]
    tex.save(c, 'greymarble_c', 88)
def bluetile():
    """3.2 m of blue-grey glazed tiles 20 x 10 cm, every tile its own tone, some clearly lighter or browner (photos 27, 162)."""
    tex.R = np.random.default_rng(271); n = 1024; y, x = np.mgrid[0:n, 0:n] / n; j, i = np.floor(y * 32).astype(int), np.floor(x * 16).astype(int); t, q = tex.R.normal(0, .10, (32, 16)), tex.R.uniform(-1, 1, (32, 16)); t[tex.R.random((32, 16)) < .10] += .22; a = fbm(n, n, 1.4)
    c = hexc('8797b4') * (1 + t[j, i] + .05 * a)[..., None] * (1 + q[j, i][..., None] * np.array([.035, 0, -.03])); u, v = np.minimum(x * 16 % 1, 1 - x * 16 % 1) * .2, np.minimum(y * 32 % 1, 1 - y * 32 % 1) * .1; c *= 1 - .42 * smooth(.005, .002, np.minimum(u, v))[..., None]; tex.save(c, 'bluetile_c', 88)
def slabs():
    """Forecourt: 7.2 m of pale, fine-grained slabs, joints crossing at 45 degrees every 2.55 m, chewing gum and worn patches (photos 28, 162)."""
    tex.R = np.random.default_rng(28); n = 2048; y, x = np.mgrid[0:n, 0:n] / n * 7.2; a, b, e = fbm(n, n, 1.7), fbm(n, n, .5), fbm(n, n, 1.2, 12); j = 3.6; p, q = (x + y) / j, (x - y) / j; i = (np.floor(p).astype(int) * 3 + np.floor(q).astype(int) * 5) % 7; tone = tex.R.uniform(-1, 1, 7)[i]
    c = hexc('b9b2a6') * (1 + .035 * a + .030 * b + .03 * e + .035 * tone)[..., None]; d = np.minimum(np.abs((p + .5) % 1 - .5), np.abs((q + .5) % 1 - .5)) * j / math.sqrt(2); c *= 1 - .52 * smooth(.014, .006, d)[..., None]; c *= 1 - .10 * smooth(.16, .02, d)[..., None]
    for _ in range(150): cx, cy, r = *tex.R.uniform(0, 7.2, 2), tex.R.uniform(.010, .026); dx, dy = (x - cx + 3.6) % 7.2 - 3.6, (y - cy + 3.6) % 7.2 - 3.6; h = np.hypot(dx, dy) < r; c[h] *= tex.R.uniform(.45, .75)
    tex.save(c, 'forecourt_c', 86)
def towns():
    """Ten pictures, 5 x 2: chequered border, field full of yellow leaf scrolls edged in blue, a shield with a castle, ship or tree, the name's band (photo 31)."""
    s = 512; sheet = np.zeros((2 * s, 5 * s, 3), np.float32); y, x = np.mgrid[0:s, 0:s] / s - .5; Y_, B_, W_, R_, K_ = (hexc(q) for q in ('e0a01c', '21407f', 'ece8da', 'a83a22', '1c2028'))
    for k, name in enumerate(TOWNS):
        r = np.random.default_rng(300 + k); ax = np.abs(x); c = np.tile(W_, (s, s, 1)); put = lambda m, q: c.__setitem__(m, q); yel, blu = np.zeros((s, s), bool), np.zeros((s, s), bool)
        for i in range(26):      # leaf scrolls, mirrored left and right
            cx, cy, rad = r.uniform(.04, .38), r.uniform(-.38, .38), r.uniform(.055, .105); t = np.arctan2(y - cy, ax - cx); d = np.hypot(ax - cx, y - cy); w = 1 if i % 2 else -1; q = np.abs(((d - .0062 * t * w) / .039) % 1 - .5); lobes = d < rad * (1 + .16 * np.cos(5 * t)); yel = np.where(lobes, q < .27, yel); blu = np.where(lobes, (q >= .27) & (q < .39), blu)
        put(yel, Y_); put(blu, B_); put(np.abs(np.hypot(x, y) - .285) < .010, B_)
        top = np.hypot(x, (y + .07) * 1.1); body_ = lambda e: (ax < .165 + e) & (y > -.07) & (y < .185 + e) | (top < .165 + e) & (y <= -.07); put(body_(.030), W_); put(body_(.018), K_); put(body_(0), Y_ if k % 2 else W_); sh = body_(0)
        kind = k % 3; tower = (ax < .042) & (y > -.09) & (y < .12) | (np.abs(ax - .095) < .028) & (y > -.09) & (y < .07) | (ax < .123) & (y > -.09) & (y < 0); merlon = (np.sin(x * 210) > 0) & ((ax < .047) & (y > .11) & (y < .135) | (np.abs(ax - .095) < .033) & (y > .06) & (y < .085)); boat = (np.hypot(x, y - .05) < .115) & (y < -.01) | (ax < .008) & (y < .155) & (y > -.05) | (x > .01) & (x < .105 - .6 * (y - .02)) & (y > .02) & (y < .145); tree = (np.hypot(ax - .035, y - .06) < .065) | (np.hypot(x, y - .11) < .05) | (ax < .014) & (y > -.11) & (y < .06)
        put((tower | merlon, boat, tree)[kind] & sh, (R_, B_, hexc('41622f'))[kind]); put((ax < .013) & (y > -.09) & (y < -.03) & sh & (kind == 0), K_); put(sh & (y < -.115) & (np.sin(y * 260 + 2 * np.sin(x * 40)) > 0), B_)
        for cx in (-.12, -.06, 0, .06, .12): put((np.abs(x - cx) < .024) & (y > .205) & (y < .285 - .3 * abs(cx)), K_); put((np.abs(x - cx) < .017) & (y > .212) & (y < .278 - .3 * abs(cx)), Y_)
        yy = y + .325 - .25 * x * x; put((ax < .30) & (np.abs(yy) < .046), K_); put((ax < .294) & (np.abs(yy) < .038), W_); letter(c, name, yy, x, K_)
        m = np.maximum(ax, np.abs(y)); put(m > .425, B_); put((np.sin(x * 2 * np.pi * 11) * np.sin(y * 2 * np.pi * 11) > 0) & (m > .44) & (m < .49), W_); put((m > .425) & (m < .437), Y_)
        g = np.minimum((x * 21 + .5) % 1, (y * 21 + .5) % 1) < .045; c *= 1 + .05 * fbm(s, s, 1.2, seed=k)[..., None]; c[g] *= .78; i, j = k // 5, k % 5; sheet[i * s:(i + 1) * s, j * s:(j + 1) * s] = c
    tex.save(sheet, 'towns_c', 88)
GL = {'A': '0110100111111001', 'B': '1110101011011110', 'E': '1110100011101111', 'F': '1111100011101000', 'G': '0111100010110111', 'I': '0110011001100110', 'J': '0011000110010110', 'L': '1000100010001111', 'M': '1001111111011001', 'N': '1001110110111001', 'O': '0110100110010110', 'P': '1110100111101000', 'R': '1110100111101011', 'S': '0111110000111110', 'T': '1111011001100110', 'U': '1001100110010110', 'V': '1001100101100110', 'Z': '1111001001001111'}
def letter(c, name, yy, x, col):
    """Capital letters of 4 x 4 painted fields along the band: readable from 3 m, no font needed."""
    import unicodedata
    t = ''.join(q for q in unicodedata.normalize('NFD', name) if q in GL); w = .046 if len(t) < 8 else .040
    for i, q in enumerate(t):
        u, v = (x + w * len(t) / 2 - i * w) / (w * .78), (.024 - yy) / .048; h = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); a = np.array([int(z) for z in GL[q]]).reshape(4, 4); c[h & (a[np.clip((v * 4).astype(int), 0, 3), np.clip((u * 4).astype(int), 0, 3)] > 0)] = col
def everything(again=False):
    OUT.mkdir(exist_ok=True); keep = tex.TEX; tex.TEX = OUT
    for f in (octagon, greymarble, towns, slabs, bluetile):
        if again or not (OUT / f'{dict(slabs="forecourt").get(f.__name__, f.__name__)}_c.webp').exists(): f(); print('painted', f.__name__, flush=True)
    tex.TEX = keep
