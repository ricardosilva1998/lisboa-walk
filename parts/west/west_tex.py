# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the west row that the kit does not have: canal tiles, office windows, graffiti. Painted with numpy through the kit's tex (its save, noise and scans); sRGB 0..1, row 0 at the bottom."""
import math, numpy as np, tex
from tex import fbm, smooth, hexc, save, inside
KINDS = ('new', 'mid', 'old'); PX, PY, NX, NY = .215, .40, 16, 10; LIFT = 1.12      # one canal tile: pitch and visible length; tiles in one sheet

def canal(kind):
    """16 x 10 canal tiles seen from above, one tone per tile. Every shift by whole tiles fits, so patches of roof can start anywhere in the sheet."""
    n = 1024; R = tex.R = np.random.default_rng(dict(new=5, mid=6, old=7)[kind]); y, x = np.mgrid[0:n, 0:n].astype(np.float32); u, v = (x + .5) / n * NX, (y + .5) / n * NY; a, b, d = fbm(n, n, 1.6, 2), fbm(n, n, .9, 24), fbm(n, n, 1.3, 6)
    skew = R.normal(0, .035, (2, NY, NX)); bow = np.random.default_rng(77).normal(0, .055, (2, NX)); col = np.floor(u).astype(int) % NX; e_ = u % 1 - .5; v0 = v; v = v + (bow[0, col] - .11 * (2 * e_) ** 2 + .11 if kind != 'old' else 0); ci, ri = np.floor(u).astype(int) % NX, np.floor(v).astype(int) % NY; du = u % 1 - .5 + skew[0, ri, ci]; t = v % 1; half = .37 - .05 * t; cover = np.abs(du) < half
    off = .06 if kind == 'new' else .45; rp = np.floor(v + off).astype(int) % NY; ui = np.floor(u + .5).astype(int) % NX; tp = (v + off) % 1; clean = (ci == 0) & (ri < 3); h = np.where(cover, .078 * np.sqrt(np.clip(1 - (du / half) ** 2, 0, 1)) + .016 * (1 - t), -.012 * np.cos((np.abs(du) - .5) * 5) + .010 * (1 - tp))
    tone = R.normal(0, 1, (2, NY, NX)); k = np.where(cover, tone[0, ri, ci], tone[1, rp, ui]); hue = np.where(cover, tone[1, (ri + 3) % NY, ci], tone[0, (rp + 5) % NY, ui]); clay, spread, dark = dict(new=('e6967c', .045, .0), mid=('9a6d62', .07, .30), old=('6d4a3a', .13, .8))[kind]
    c = hexc(clay) * (1 + spread * k + .035 * a + .03 * b)[..., None]; c[..., 1] *= 1 + .035 * hue; c[..., 2] *= 1 + .06 * hue
    shade = np.where(cover, .80 + .22 * np.sqrt(np.clip(1 - (du / half) ** 2, 0, 1)), .66 + .12 * smooth(half, .5, np.abs(du))); lip = np.where(cover, smooth(.90, 1., t), smooth(.90, 1., tp))      # the pan lies deep between the covers; each tile throws a line on the one below
    if kind == 'new': shade, lip = np.where(cover, .83 + .22 * np.clip(1 - ((du + .06) / half) ** 2, 0, 1) ** .7, .70), np.where(cover, smooth(.84, .97, t), smooth(.80, .95, tp)) * 1.15      # photo 1292: round covers with a light back, rows across in soft waves
    c *= (shade * (1 - .42 * lip))[..., None]
    odd = np.where(cover, tone[0, (ri + 1) % NY, (ci + 7) % NX], 0) > dict(new=2.1, mid=1.5, old=1.35)[kind]; odd &= ~clean; c = np.where(odd[..., None], c * (np.array([1.35, 1.25, 1.2]) if kind == 'old' else np.array([.80, .74, .70])), c)       # a replaced tile here and there
    if dark:
        soot = np.clip(smooth(-.6, 2.2, a + .3 * d) * dark * (.75 + .5 * (~cover)), 0, .85) * np.where(clean, .25, 1); c += soot[..., None] * (hexc('2b2623') - c); lich = smooth(1.35, 2.1, d + .5 * b) * cover * ~clean * (.75 if kind == 'old' else .4); c += lich[..., None] * (hexc('a39c86') - c)
    else: c *= 1 - (.16 * smooth(.6, 2, a + .4 * d))[..., None]
    h = h + .0016 * b; gx, gy = [(np.roll(h, -1, q) - np.roll(h, 1, q)) / (2 * s) for q, s in ((1, NX * PX / n), (0, NY * PY / n))]; gx, gy = np.clip(gx, -1.5, 1.5) * (.6 if kind == 'new' else .75), np.clip(gy, -1, 1) * .75; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    save(c * LIFT ** (1 / 2.3), f'canal_{kind}_c', 84); save(nn[::2, ::2] * .5 + .5, f'canal_{kind}_n', 80)

def interiors():
    """4 x 4 windows, own set for this row: closed nets in three greys, curtains drawn aside, blinds, white inner shutters half closed, dark rooms, and panes that hold the bright sky over the roofs opposite (187, 1292, 1293). Laid out like the kit's sheet."""
    R = tex.R = np.random.default_rng(44); W, H = 256, 512; S = np.zeros((4 * H, 4 * W, 3), np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); x /= W; y /= H; kinds = 'dnavnhskSwAvjNmc'
    def folds(f, k): q = x + .012 * np.sin(y * 5 + f); return 1 + k * (np.sin(q * f * 6.28 + 1.5 * np.sin(q * 9)) * .6 + np.sin(q * f * 13.1 + 1) * .4)
    def board(u, lo, hi): return (1 - .30 * (np.abs(u - lo) < .012) - .30 * (np.abs(u - hi) < .012) - .10 * ((y % .33) < .02) - .06 * ((u - lo) / (hi - lo) < .12))[..., None]      # panelled leaf of an inner shutter
    for i, k in enumerate(kinds):
        c = np.array([.085, .080, .074]) * (.5 + .9 * y ** 2)[..., None] * (1 + .12 * fbm(H, W, 1.8))[..., None]; lamp = R.uniform(.2, .8); c += (np.exp(-((x - lamp) / .20) ** 2 - ((y - .84) / .05) ** 2) * .14)[..., None]
        for _ in range(3): p, w, t = R.uniform(0, .85), R.uniform(.06, .22), R.uniform(.08, .30); c[(x > p) & (x < p + w) & (y < t)] *= R.uniform(.4, 2.2)
        net = np.array([.60, .60, .575]) * R.uniform(.80, 1.12)
        if k in 'nN': c = np.where((y > .015)[..., None], net * folds(R.uniform(9, 14), .13)[..., None], c)
        if k == 'a': s_ = .32 + .10 * np.sin(y * 3.1); c = np.where(((x < s_) | (x > 1 - s_))[..., None], net * folds(11, .18)[..., None], c)
        if k == 'A': c = np.where((x < .52 + .16 * np.sin(y * 2.6 + .4))[..., None], np.array([.56, .52, .44]) * folds(8, .22)[..., None], c)
        if k == 'v': d = R.uniform(.25, .62); c = np.where((y > d)[..., None], np.array([.62, .60, .54]) * (1 + .015 * np.sin(y * 420) - .3 * (y < d + .02))[..., None], c)
        if k == 'h': c = np.where((x < .5)[..., None], np.array([.64, .635, .60]) * board(x, .02, .48), c)
        if k == 'w': c = np.where((np.abs(x - .5) > .012)[..., None], np.array([.60, .595, .56]) * board(np.abs(x - .5), .02, .48), c)
        if k == 'j': c = np.where((np.abs(x - .5) > .26)[..., None], np.array([.66, .655, .62]) * board(np.abs(x - .5), .28, .48), c)      # both leaves ajar
        if k == 'k': c = np.where((y < .56)[..., None], net * 1.05 * folds(12, .15)[..., None], c)
        if k == 'c': c = np.where((y > .10)[..., None], np.array([.46, .37, .28]) * folds(8, .25)[..., None], c)
        c *= (1 - .35 * smooth(.80, 1, y) - .15 * smooth(.08, 0, x) - .15 * smooth(.92, 1, x))[..., None]
        if k in 'sSmN':                          # the sky over the opposite roofs, mirrored: pale and a little cloudy, a ragged edge of trees and eaves below it
            edge = dict(s=.42, S=.14, m=.55, N=.62)[k] + .035 * np.sin(x * 17 + i) + .03 * np.sin(x * 41 + 2 * i) + .02 * fbm(H, W, 1.2, 6) + .10 * (x > R.uniform(.3, .7)); m = smooth(-.02, .02, y - edge) * dict(s=.72, S=.88, m=.80 * (x < .5) + .12, N=.35)[k]; sky = (np.array([.62, .68, .73]) + (y - .5)[..., None] * np.array([-.05, -.03, .0])) * (1 + .07 * fbm(H, W, 1.8, 2))[..., None]; c = c + (m * np.ones_like(x))[..., None] * (sky - c)
        S[(i // 4) * H:(i // 4 + 1) * H, (i % 4) * W:(i % 4 + 1) * W] = c
    save(S, 'interiors_c', 85)

def cobble():
    """Worn street of small limestone cubes, 3 m: rows that wander, dark joints, every stone its own grey."""
    n = 1024; R = tex.R = np.random.default_rng(61); y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; a, b, d = fbm(n, n, 1.8, 2), fbm(n, n, .9, 40), fbm(n, n, 1.6, 5); N = 28; v = (y + .006 * a) * N; r = np.floor(v).astype(int) % N; u = (x + .005 * d) * N + .5 * (r % 2) + R.uniform(-.25, .25, N)[r]; c_ = np.floor(u).astype(int) % N; j = R.normal(0, .05, (3, N, N)); fu, fv = u % 1 - .5 + j[0, r, c_], v % 1 - .5 + j[1, r, c_]; e = np.maximum(np.abs(fu), np.abs(fv)) + .02 * b; stone = smooth(.47, .41, e)
    t = 1 + 1.6 * j[2, r, c_] + .03 * b + .05 * a; c = hexc('8d8980') * t[..., None]; c = c * stone[..., None] + hexc('4a463f') * (1 - stone)[..., None]; c *= 1 - (.12 * smooth(.5, 2, a))[..., None]; h = .010 * smooth(.5, .25, e); gx, gy = [(np.roll(h, -1, q) - np.roll(h, 1, q)) / (6 / n) for q in (1, 0)]; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(c, 'cobble_c', 82); save(nn[::2, ::2] * .5 + .5, 'cobble_n', 78)
def pale(): render('pale_c', 'f0e8d8', .45)      # fresh warm limewash: dormers, fire walls and cornices (1292, 1293)
def render(name='render_c', base='d8d5cb', worn=1.):
    """Whitewashed render of dormers, attics and fire walls: thin grey runs, brush cloud."""
    n = 512; R = tex.R = np.random.default_rng(12); a, b, d = fbm(n, n, 1.6), fbm(n, n, .9, 10), fbm(n, n, 1.3, 3); s = np.repeat(fbm(8, n, .8, 4)[:1], n, 0)
    save(hexc(base) * (1 + .03 * a + .015 * b)[..., None] * (1 - (.10 * worn * smooth(.4, 2, s + .5 * d))[..., None] * np.array([.8, .9, 1])), name, 84)

# ---------------------------------------------------------------- graffiti behind P: own letters, own word
def _soft(a, s):
    """Gaussian blur, s in pixels; the picture must have a free border."""
    h, w = a.shape; f = np.exp(-2 * (math.pi * s) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * f, (h, w)).astype(np.float32)
LETTER = {      # chunky block letters in a unit box: outlines, then holes
    'F': ([[(0, 0), (.42, .02), (.41, .34), (.86, .33), (.83, .60), (.40, .61), (.40, .74), (1, .72), (.97, 1.02), (-.03, 1)]], []),
    'A': ([[(-.05, 0), (.33, 0), (.37, .20), (.66, .21), (.70, .01), (1.07, 0), (.80, 1.02), (.21, 1)]], [[(.41, .44), (.62, .45), (.56, .74), (.47, .74)]]),
    'D': ([[(0, 0), (.66, -.02), (.92, .14), (1.02, .48), (.93, .84), (.68, 1.01), (-.03, 1)]], [[(.39, .27), (.55, .28), (.63, .48), (.56, .72), (.38, .72)]]),
    'I': ([[(.02, 0), (.95, .02), (.93, .25), (.72, .25), (.73, .77), (.98, .76), (.96, 1.02), (-.02, 1), (.02, .76), (.24, .77), (.23, .24), (0, .24)]], []),
    'S': ([[(.02, .02), (.84, -.02), (1.0, .14), (1.01, .47), (.86, .60), (.42, .62), (.42, .74), (.97, .73), (.99, 1.01), (.16, 1.02), (0, .87), (.01, .52), (.15, .39), (.60, .38), (.60, .26), (0, .28)]], []),
    'T': ([[(.30, 0), (.71, .01), (.69, .70), (1.04, .69), (1.02, 1.02), (-.03, 1), (-.02, .70), (.32, .71)]], [])}
def graffiti():
    """The wall behind P, 16.4 m x 5.1 m at 1 : 125 px (lower part of the sheet), and the hotel's bare gable beside it, 11 x 3 m."""
    w, h, S = 2048, 1024, 125.; tex.R = np.random.default_rng(88); R = np.random.default_rng(15); y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Z = (x + .5) / S, (y + .5) / S; a, b, d = fbm(w, w, 1.8, 2)[:h], fbm(w, w, .9, 12)[:h], fbm(w, w, 1.3, 5)[:h]
    wall = hexc('cfc6b2') * (1 + .035 * a + .02 * b)[..., None]; c = wall.copy(); streak = np.repeat(fbm(8, w, .9, 6)[:1], h, 0)
    def fill(m, col, k=1.): c[:] = c + (np.clip(m, 0, 1) * k)[..., None] * (np.asarray(col, np.float32) - c)
    def word(s, x0, z0, width, height, seed, slant=0., gap=.03):
        """Mask of a row of letters, each a little different in width, height and lean; edges wander as a roller or can does."""
        g = np.random.default_rng(seed); m = np.zeros((h, w), np.float32); ws = np.array([.72 if q == 'I' else 1 for q in s]) * g.uniform(.92, 1.08, len(s)); ws *= (width - gap * len(s)) / ws.sum(); p = x0; U, V = X + .010 * d, Z + .010 * a
        for q, lw in zip(s, ws):
            e, f, l = g.uniform(-.05, .05) * height, g.uniform(.96, 1.05) * height, slant + g.uniform(-.05, .05); T = lambda poly: [(p + lw * r + l * t * height, z0 + e + f * t + .03 * (r - .5) * height * g.uniform(-1, 1)) for r, t in poly]; i0, i1 = max(0, int((p - .5) * S)), min(w, int((p + lw + .5 + abs(l) * height) * S)); sl = np.s_[:, i0:i1]
            o, hole = LETTER[q]; k = np.zeros_like(m[sl], bool)
            for poly in o: k |= inside(T(poly), U[sl], V[sl])
            for poly in hole: k &= ~inside(T(poly), U[sl], V[sl])
            m[sl] = np.maximum(m[sl], k); p += lw + gap
        return m
    def sprayed(m, face, line, wide, shade=None):
        """Thick outline with a soft sprayed rim, then the face with uneven cover."""
        o = _soft(m, wide * S * .5); fill(smooth(.10, .22, o), line); e = _soft(m, 1.1); fill(smooth(.35, .75, e), np.asarray(face) if shade is None else shade)
    BLACK = hexc('17161a'); PINK = hexc('dcc3c4')
    # lower row first: a pale fill, thin tags, a blue and white piece, a red edge, grey-white blocks
    top = 5.02; row = (Z > .05) * (Z < 2.35 + .08 * a); fill(row * (X > .2) * (X < 6.9) * smooth(-1.2, .4, d + .5 * a), hexc('8f8b85'), .55)
    def stroke(P, t, col, k=1., soft=.02):      # one pass of a spray can along smooth points
        P = np.array(P, float); q = np.linspace(0, len(P) - 1, 14 * len(P)); ii = np.clip(q.astype(int), 0, len(P) - 2); f = (q - ii)[:, None]; f = f * f * (3 - 2 * f) * .5 + f * .5; L = P[ii] + (P[ii + 1] - P[ii]) * f; lo, hi = L.min(0) - .3, L.max(0) + .3; sl = np.s_[max(0, int(lo[1] * S)):int(hi[1] * S) + 1, max(0, int(lo[0] * S)):int(hi[0] * S) + 1]; D = np.full(X[sl].shape, 9., np.float32)
        for p0, p1 in zip(L, L[1:]): e = p1 - p0; n = max(1e-9, e @ e); r = np.clip(((X[sl] - p0[0]) * e[0] + (Z[sl] - p0[1]) * e[1]) / n, 0, 1); D = np.minimum(D, np.hypot(X[sl] - p0[0] - r * e[0], Z[sl] - p0[1] - r * e[1]))
        c[sl] += (smooth(t / 2 + soft, t / 2 - soft * .3, D + .004 * b[sl]) * k)[..., None] * (np.asarray(col, np.float32) - c[sl])
    def curl(x0, z0, L, H, loops, t, col, seed, k=.95):      # one flowing line of handwriting: loops that lean, swell and end in a flick
        g = np.random.default_rng(seed); q = np.linspace(0, 1, 16 * loops); f = g.uniform(.7, 1.3, 4); w_ = 2 * math.pi * loops * (q + .05 * np.sin(7 * q * f[0])); stroke(np.c_[x0 + L * q + .16 * L / loops * np.sin(w_ + 1.2) * f[1] + .10 * H * np.cos(w_), z0 + H * (.5 + .5 * np.cos(w_) * (.55 + .45 * np.sin(5 * q * f[2] + f[3] * 3))) + .10 * H * np.sin(9 * q)], t, col, k)
    for i, (x0, z0, L, H, n, t, col) in enumerate(((.5, 1.35, 1.1, .8, 3, .07, '1b1a1e'), (1.5, .75, 1.7, 1.25, 4, .06, 'dcd9d4'), (2.0, 1.55, 1.2, .55, 4, .045, 'e4e2de'), (3.1, .7, 1.5, 1.4, 3, .085, 'd8d6d2'), (3.9, .9, 1.4, .8, 5, .04, '1b1a1e'), (4.6, .8, 1.6, 1.3, 4, .07, 'e2dfda'), (5.4, 1.5, 1.4, .7, 5, .05, 'cfd3da'), (5.9, .6, 1.1, .9, 3, .06, '20202a'))): curl(x0, z0, L, H, n, t, hexc(col), 60 + i)
    m = word('SADIS', 7.0, .55, 3.05, 1.72, 3, .10, -.14); fill(smooth(.06, .3, _soft(m, 20)), hexc('232f5c')); fill(smooth(.3, .7, _soft(m, 1.2)) * (.75 + .25 * smooth(-1, 1, d)), hexc('3a5796')); hi = word('SADIS', 7.07, .72, 3.05, 1.50, 3, .10, -.10); fill(np.clip(smooth(.3, .7, _soft(hi, 1.2)) - smooth(.3, .7, _soft(np.roll(hi, (-9, 8), (0, 1)), 1.2)), 0, 1), hexc('e6e8ea'), .95)
    for i in range(6): curl(7.05 + i * .46, .75 + .12 * (i % 3), .55, 1.1 - .1 * (i % 2), 2, .045, hexc('eceae6' if i % 3 else '9fb4d6'), 90 + i, .9)
    fill(smooth(.05, -.05, np.abs(X - 10.32 - .10 * (Z - 1.2)) - .16 - .03 * d) * (Z > .3) * (Z < 2.4), hexc('a8434a'), .85)
    fill((X > 10.5) * (X < 15.6) * (Z < 2.4) * 1., hexc('c3c4c6'), .75); m = word('TIF', 10.65, .30, 4.9, 1.98, 8, 0, .05); o = _soft(m, .035 * S); fill(smooth(.10, .30, o), hexc('45464d'), .9); fill(smooth(.35, .7, _soft(m, 1.2)), hexc('b3b6bc'))
    curl(15.45, .8, .75, 1.2, 2, .05, hexc('b5333a'), 77); curl(15.6, 1.5, .55, .6, 2, .035, hexc('b5333a'), 78)
    ragged = smooth(.35, .6, _soft(((X > .5) & (X < 15.5) & (Z > 2.62 + .16 * np.sin(X * 1.7) + .10 * a) & (Z < 4.86 + .10 * np.sin(X * 2.9 + 1))).astype(np.float32), 6)); fill(ragged * smooth(-1.7, -.6, d + .4 * b), BLACK, .93)      # blacked in by hand, not up to a line
    g = np.random.default_rng(4); p = .45
    for i, q in enumerate('FADISTAS'):          # the big word: every letter its own size, height and lean, each over the edge of the one before (82, 88)
        lw = 1.98 * g.uniform(.84, 1.24) * (.66 if q == 'I' else 1); lh = 2.35 * g.uniform(.80, 1.10); m = word(q, p, min(5.0 - lh * 1.06, 2.42 + g.uniform(-.24, .34)), lw, lh, 210 + i, g.uniform(-.13, .13), .0); p += lw - g.uniform(.05, .24); fill(smooth(.10, .30, _soft(m, g.uniform(.07, .12) * S)), BLACK); e = _soft(m, 1.6); face = PINK * g.uniform(.90, 1.05) * np.array([1, g.uniform(.96, 1.04), g.uniform(.95, 1.05)]); c += (smooth(.30, .75, e) * (.80 + .20 * smooth(-1.4, .2, d + .5 * b)))[..., None] * (face * (1 + .03 * a + .03 * b)[..., None] - c)
        [stroke([(x := p - lw * g.uniform(.2, .9), z := 2.6 + g.uniform(0, .4)), (x + g.normal(0, .01), z - .2), (x + g.normal(0, .02), z - g.uniform(.4, .9))], .025, PINK * .9, .8, .008) for _ in range(2)]      # paint that ran
    low = smooth(1.3, 2.6, d + .4 * b) * smooth(2.4, 3.2, Z); fill(low, PINK * .80, .35)
    for i, (x0, z0, L, H, n, t, col) in enumerate(((.05, 2.7, 1.5, 1.0, 3, .06, 'c9ccd4'), (.1, 3.75, 1.2, .8, 4, .05, '3a5796'), (1.9, 2.35, 1.6, .7, 4, .05, 'b5333a'), (4.9, 2.3, 1.7, .75, 5, .045, 'e4e2de'), (9.2, 2.35, 1.5, .7, 4, .05, '2b2b33'), (12.2, 2.4, 1.5, .8, 4, .05, '3f7a5c'), (14.1, 3.0, 1.9, 1.2, 4, .07, 'd6d4cf'), (14.7, 4.0, 1.3, .7, 4, .045, 'b5333a'), (13.6, 4.25, 1.0, .5, 3, .04, '3a5796'))): curl(x0, z0, L, H, n, t, hexc(col), 160 + i)      # smaller names over it, most of them at the ends
    soft = _soft(np.tile(streak, (1, 1)), 2.5); soot = np.clip(smooth(.45, 0, top - Z) * .22 * (1 + .5 * soft) + .10 * smooth(.5, 2, a) + .12 * smooth(.4, 1.8, soft) * smooth(3.2, 0, top - Z), 0, .5); c *= 1 - soot[..., None] * np.array([.75, .8, .85])
    # upper part of the sheet: the gable, grey render with tall thin letters in dull white
    z0 = 660 / S; g = Z > z0 - .02; c[g] = (hexc('a7a196') * (1 + .05 * a + .03 * b)[..., None])[g]; m = word('FADISTAS', .7, z0 + .45, 8.6, 1.95, 33, .0, .05); fill(smooth(.08, .2, _soft(m, 7)) * g, hexc('4a4848'), .75); fill(smooth(.35, .75, _soft(m, 1.2)) * g, hexc('bdbab4'), .85); c[g] *= (1 - .13 * smooth(0, 1.8, soft) - .10 * smooth(.4, 2, a))[g][..., None]
    for i in range(6): curl(1.0 + i * 1.35, z0 + .02, 1.3, .55, 3, .05, hexc(('77736d', 'c9c6be', '5a5753')[i % 3]), 120 + i, .7)
    save(c, 'graffiti_c', 86)

# ---------------------------------------------------------------- painted walls
def soften(n):
    """Half size for the relief of the plaster: it starts 4 m up. A little steeper, as finer pixels make flatter slopes."""
    h, w = n.shape[:2]; n = n.reshape(h // 2, 2, w // 2, 2, 3).mean((1, 3)); n[..., :2] = .5 + (n[..., :2] - .5) * 1.4; return n
MARBLE = 'e9e8e4'
def sheet(name, y0, y1, z0, z1, w, h, plaster, ops, seed):
    """The kit's wall painter with stone as photo 12 has it: blocks close in tone, hairline joints that come and go, every slab with a faint cloud of its own.
    Street sheets (st_) leave out the kit's marbling: it runs on from slab to slab and reads as wallpaper. Courses: ('stone', area, colour, (height, length))."""
    got, keep = {}, (tex.save, tex.fbm); street = name.startswith('st_'); soft = .35 if street else 1.; whole = (y0 - 1, y1 + 1, z0 - 1, z1 + 1)
    mine = [q for q in ops if q[0] == 'stone' and (street or len(q) > 3)]; rest = [q for q in ops if q[0] != 'stone'] if street else [q[:3] if q[0] == 'stone' else q for q in ops]; base = plaster
    try: tex.save = lambda a, n, q=88: got.__setitem__(n[-1], a); tex.fbm = lambda *a, **k: soft * keep[1](*a, **k); tex.facade('wall', y0, y1, z0, z1, w, h, plaster, [('stone', whole, base)] * street + rest, seed)
    finally: tex.save, tex.fbm = keep
    R = np.random.default_rng(seed + 5); tex.R = R; px, pz = w / (y1 - y0), h / (z1 - z0); T = np.ones((h, w, 3), np.float32); J = np.zeros((h, w), np.float32); N = 512; cloud, veins = fbm(N, N, 1.9, 1), fbm(N, N, 1.5, 2); come = np.clip(.6 + .5 * fbm(N, N, 1.4, 4), .1, 1.2)      # noise at 110 pixels a metre
    def slab(poly, rgb, own=None):
        p = np.asarray([(poly[0], poly[2]), (poly[1], poly[2]), (poly[1], poly[3]), (poly[0], poly[3])] if np.ndim(poly) == 1 else poly, float); i0, i1, j0, j1 = max(0, int((p[:, 0].min() - y0) * px)), min(w, int((p[:, 0].max() - y0) * px) + 1), max(0, int((p[:, 1].min() - z0) * pz)), min(h, int((p[:, 1].max() - z0) * pz) + 1)
        if i1 <= i0 or j1 <= j0: return
        q = np.s_[j0:j1, i0:i1]; Y, Z = y0 + (np.arange(i0, i1) + .5) / px, z0 + (np.arange(j0, j1) + .5) / pz; k = inside(p, Y[None], Z[:, None]); g = R.integers(0, N, 2); f = R.choice([-1, 1], 2); iy, iz = (g[0] + f[0] * Y * 110).astype(int) % N, (g[1] + f[1] * Z * 110).astype(int) % N
        own = 1 + R.normal(0, .032 if street else .013) if own is None else own; c = cloud[np.ix_(iz, iy)]; v = own * (1 + R.uniform(.004, .016) * c - (R.random() < .25) * .05 * np.exp(-(veins[np.ix_(iz, iy)] / .06) ** 2)); hue = 1 + R.normal(0, .002, 3); v = v * (1 - .34 * np.exp(-(veins[np.ix_(iz, iy)] / .10) ** 2) - .10 * np.exp(-(veins[np.ix_(iz[::-1], iy)] / .25) ** 2)) if rgb == MARBLE else v; T[q] = np.where(k[..., None], (hexc(rgb) / hexc(base if street else rgb) * hue)[None, None] * v[..., None], T[q])
        d = np.minimum(np.minimum(Y - p[:, 0].min(), p[:, 0].max() - Y)[None], np.minimum(Z - p[:, 1].min(), p[:, 1].max() - Z)[:, None]); J[q] = np.where(k, 0 if np.ndim(poly) != 1 else smooth(.013, .003, d) * come[np.ix_(iz, iy)], J[q])
        if R.random() < .16: s = smooth(.6, 2.2, veins[np.ix_(iz[::-1], iy)] + .8 * c); T[q] *= 1 - (k * s * R.uniform(.03, .09))[..., None] * np.array([.8, 1, 1.2])      # one stone in six has a stain
    for q in mine:
        if len(q) == 3 or np.ndim(q[1]) != 1: slab(q[1], q[2]); continue
        (a, b, c, d), (bh, bl) = q[1], q[3]; z = c
        while z < d - .05:                      # courses of uneven height; every other one in a single stone when the area is narrow
            t = min(d, z + bh * R.uniform(.88, 1.12)); t = d if d - t < .3 * bh else t; n = max(1, round((b - a) / bl)); e = [a + (b - a) * i / n for i in range(n + 1)]
            if n == 1: e = [a, b] if R.random() < .4 else [a, a + (b - a) * R.uniform(.34, .66), b]
            else: o = R.uniform(-.35, .35) * (b - a) / n; e = [a, *[v + o for v in e[1:-1]], b]
            for l, r in zip(e, e[1:]): slab((l, r, z, t), q[2])
            z = t
    c = got['c'] * T; c *= 1 - (J * (.13 if street else .20))[..., None] * np.array([.85, 1, 1.1]); tex.save(c, f'facade_{name}_c', 80 if street else 72); tex.save(.5 + (got['n'] - .5) * np.array([.28, .28, 1.]) if street else soften(got['n']), f'facade_{name}_n', 80); tex.save(got['r'], f'facade_{name}_r', 75)

# ---------------------------------------------------------------- shelf walls (rendered by west_shelves.py), prints, sprigs and lace seen as one picture each
_fonts = {}
def letters(c, s, x, y, size, col, ppm, font='Arial Bold.ttf', wide=None):
    """Print a word into picture c, centred on x, foot at y (metres); ppm = pixels a metre (across, up)."""
    import bpy
    f = _fonts.setdefault(font, None) or _fonts.__setitem__(font, bpy.data.fonts.load('/System/Library/Fonts/Supplemental/' + font)) or _fonts[font]; t = bpy.data.curves.new('t', 'FONT'); t.body, t.font, t.size, t.resolution_u, t.align_x = s, f, size, 3, 'CENTER'; ob = bpy.data.objects.new('t', t); bpy.context.scene.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:2] for v in me.vertices]); F = [list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(ob); bpy.data.curves.remove(t); k = min(1, wide / np.ptp(V[:, 0])) if wide else 1; V = (V * (k, 1) + (x, y)) * ppm
    for p in F: stamp(c, V[p], col)
def stamp(c, poly, col, a=1.):
    """One polygon in pixels, edges smoothed on a 3 x 3 grid; writes into the alpha channel too if there is one."""
    p = np.asarray(poly, float); h, w = c.shape[:2]; i0, j0 = np.maximum(np.floor(p.min(0)).astype(int), 0); i1, j1 = np.minimum(np.ceil(p.max(0)).astype(int) + 1, (w, h))
    if i1 <= i0 or j1 <= j0: return
    X, Y = np.arange(i0 * 3, i1 * 3)[None] / 3 + 1 / 6, np.arange(j0 * 3, j1 * 3)[:, None] / 3 + 1 / 6; m = inside(p, X, Y).reshape(j1 - j0, 3, i1 - i0, 3).mean((1, 3))[..., None] * a; q = c[j0:j1, i0:i1]; q[..., :3] += m * (np.asarray(col, np.float32) - q[..., :3])
    if c.shape[2] == 4: q[..., 3:] = np.maximum(q[..., 3:], m)
def oval(x, y, a, b, turn=0, n=12): t = np.arange(n) * math.tau / n; u, v = a * np.cos(t), b * np.sin(t); return np.c_[x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)]
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

SHELF = dict(trainers=(0, 512), leather=(1024, 512), linen=(0, 0), bottles=(1024, 0), books=(0, 1536), optics=(1024, 1536), cakes=(0, 1024), perfume=(1024, 1024), hosiery=(0, 2048))      # where each back wall lies: 1024 x 512 pixels = 4 x 2.4 m; from row 1024 on it is the second sheet, cards2
WALLS = dict(cafe=(0, 0), bar=(1024, 0), tavern=(0, 512), shop=(1024, 512))      # where each lies: 1024 x 512 pixels = 5 x 2.9 m
def walls():
    """Side and back walls of cafés, bars and shops with what hangs and stands on them, so that no room shows a bare wall: a panelled café with mirrors, a dark bar, a beer house with tiles, a shop's slatted wall. Own drawing."""
    R = tex.R = np.random.default_rng(909); S = np.zeros((1024, 2048, 3), np.float32); kx, kz = 1024 / 5, 512 / 2.9; pick = lambda *s: hexc(R.choice(s)) * R.uniform(.85, 1.1)
    def field(kind, base):
        x, y = WALLS[kind]; c = np.zeros((512, 1024, 3), np.float32); c[:] = hexc(base) * (1 + .05 * fbm(1024, 1024, 1.7, 2)[:512] + .02 * fbm(1024, 1024, .9, 16)[:512])[..., None]; B = lambda a, b, d, e, col, k=1.: stamp(c, rect(a * kx, b * kx, d * kz, e * kz), np.clip(col, 0, 1), k); return c, B, lambda: S.__setitem__(np.s_[y:y + 512, x:x + 1024], c * (.62 + .30 * smooth(0, .8, np.arange(512) / 512) + .16 * np.exp(-((np.arange(512) / 512 - .82) / .16) ** 2))[:, None, None] * (1 + .10 * np.sin(np.arange(1024) / 1024 * 5 * math.tau))[None, :, None])
    def framed(B, a, b, d, e, frame, inner, n=5):          # a picture behind glass: mount, blocks of tone
        B(a, b, d, e, hexc(frame)); B(a + .025, b - .025, d + .03, e - .03, hexc('d8d2c4')); q = hexc(inner); B(a + .06, b - .06, d + .08, e - .08, q)
        for _ in range(n): u, v, w, h = R.uniform(a + .06, b - .16), R.uniform(d + .08, e - .16), R.uniform(.05, .18), R.uniform(.04, .16); B(u, min(u + w, b - .06), v, min(v + h, e - .08), q * R.uniform(.45, 1.7), .7)
    def bottle(B, x, z, h, col): B(x, x + .07, z, z + h * .62, col); B(x + .02, x + .05, z + h * .6, z + h, col); B(x + .005, x + .065, z + h * .18, z + h * .42, pick('d8cfb0', 'b8b0a0', '8a2020'), .8)
    c, B, done = field('cafe', 'b3a892'); wood = hexc('4b3020')
    B(0, 5, 0, 1.12, wood); [(B(x, x + .015, 0, 1.12, wood * .45), B(x + .09, x + .53, .16, .98, wood * .72), B(x + .11, x + .51, .18, .96, wood * 1.18)) for x in np.arange(0, 5, .625)]; B(0, 5, 1.10, 1.17, wood * 1.5)
    for a, b in ((.25, 1.65), (2.95, 4.35)): B(a, b, 1.30, 2.30, wood * 1.25); B(a + .05, b - .05, 1.35, 2.25, hexc('77807f')); [stamp(c, np.array(rect(0, w, 0, h)) * (kx, kz) + (u * kx, 1.36 * kz), hexc(q), .55) for u, w, h, q in ((a + .10, .30, .60, '4a4238'), (a + .55, .16, .85, '9aa3a4'), (a + .85, .35, .45, '3c3630'))]
    for i, x in enumerate((1.85, 2.20, 2.55)): framed(B, x, x + .28, 1.42 + .42 * (i % 2), 1.80 + .42 * (i % 2), '2a1c12', '8f887c')
    framed(B, 4.52, 4.88, 1.40, 2.05, '2a1c12', '6f6a60'); B(0, 5, 2.62, 2.68, hexc('8f8470')); done()
    c, B, done = field('bar', '35353a')
    [B(0, 5, z, z + .012, hexc('26262a')) for z in np.arange(.2, 2.9, .22)]; B(.35, 1.75, 1.10, 2.15, hexc('5a4632')); B(.40, 1.70, 1.15, 2.10, hexc('1d211f'))
    for z in np.arange(1.27, 1.98, .115):
        x = .50
        while x < 1.55: w = R.uniform(.05, .16); B(x, min(x + w, 1.6), z, z + R.uniform(.025, .04), hexc('b9bcb4'), R.uniform(.4, .8)); x += w + .05
    for z in (1.20, 1.62, 2.04):
        B(2.05, 3.95, z - .03, z, hexc('9a9da0')); x = 2.10
        while x < 3.85:
            if R.random() < .6: bottle(B, x, z, R.uniform(.24, .32), pick('22301f', '3a2014', '5a4a2a', '30343a'))
            x += R.uniform(.09, .20)
    B(4.15, 4.80, 0, 1.95, hexc('17181a')); B(4.20, 4.75, .12, 1.88, hexc('50473a')); [[bottle(B, 4.23 + .10 * i, z, .28, pick('4a1a18', '26381f', '6a5a30')) for i in range(5)] for z in (.15, .50, .85, 1.20, 1.55)]; B(2.05, 3.95, 0, .95, hexc('28282b')); [B(x, x + .012, 0, .95, hexc('151517')) for x in np.arange(2.05, 3.96, .475)]; framed(B, .55, 1.0, .25, .95, '111113', '7a2a22'); done()
    c, B, done = field('tavern', 'b99e6c')
    for i in range(34):                         # tiles 15 cm, white with a blue star and corners
        for j in range(9): x, z = i * .15, j * .15; q = R.uniform(.92, 1.04); B(x, x + .15, z, z + .15, hexc('9aa0a0')); B(x + .004, x + .146, z + .004, z + .146, hexc('d5d8d4') * q); [stamp(c, oval((x + .075 + u) * kx, (z + .075 + v) * kz, r * kx, r * kz, 0, 8), hexc('2f4f86') * q, .9) for u, v, r in ((0, 0, .034), (.06, .06, .018), (-.06, .06, .018), (.06, -.06, .018), (-.06, -.06, .018))]; stamp(c, oval((x + .075) * kx, (z + .075) * kz, .014 * kx, .014 * kz, 0, 8), hexc('d8c070'))
    B(0, 5, 1.35, 1.42, hexc('274070')); B(0, 5, 2.18, 2.23, hexc('4a2c18')); [stamp(c, oval((x + .06) * kx, 2.33 * kz, .055 * kx, .10 * kz, 0, 12), pick('8a4a28', 'c0b49c', '3a5a4a', '6a3020')) for x in np.arange(.1, 4.9, .19) if R.random() < .8]
    for i, x in enumerate((.3, 1.05, 2.2, 3.0, 4.1)): framed(B, x, x + (.55, .4, .6, .45, .6)[i], 1.55, (2.02, 2.08, 2.0, 2.06, 2.05)[i], ('3a2214', '1f1a16', '5a4020')[i % 3], ('8a7a5a', '6a7a80', '9a6a4a')[i % 3])
    for x in (1.62, 1.84, 3.62, 3.84): stamp(c, oval(x * kx, 1.78 * kz, .075 * kx, .20 * kz, 0, 14), hexc('6a2e20') * R.uniform(.8, 1.1)); stamp(c, oval((x + .02) * kx, 1.72 * kz, .035 * kx, .12 * kz, 0, 10), hexc('b98a68'), .5)      # hams
    done()
    c, B, done = field('shop', '9b968c'); [B(0, 5, z, z + .012, hexc('6d6960')) for z in np.arange(.82, 2.6, .10)]; B(0, 5, 0, .78, hexc('6e6558')); [(B(x, x + .012, 0, .78, hexc('39332b')), B(x + .22, x + .38, .56, .575, hexc('b0aa9c'))) for x in np.arange(0, 5, .6)]
    for z, h in ((1.95, .34), (1.42, .34), (.86, .36)):
        x = .12
        while x < 4.75:
            w = R.uniform(.16, .36); col = pick('5a3a26', '2a2c30', '8f8478', '6a2a28', '3c4a5c', 'b4a488', '55604e')
            if 1.95 < x < 2.95 and z > 1: x = 2.98; continue
            B(x, x + w, z, z + h * R.uniform(.6, 1), col); B(x, x + w, z, z + .02, col * .4); B(x + w * .3, x + w * .7, z + h * .35, z + h * .5, col * R.choice([.55, 1.6]), .8); x += w + R.uniform(.05, .22)
    framed(B, 2.02, 2.88, 1.30, 2.45, '3a3632', '8a6f5c', 9); done(); save(S, 'walls_c', 86)

def back(name='back_c', w=1024, seed=1012, wall='cdbf9f', shut='4c5a4a', xs=(1.25, 3.95, 6.65, 9.35), floors=(5.6, 9.4, 13.1, 16.8)):
    """Rear of the houses on Rua 1º de Dezembro, 10.7 x 21.4 m, the pavement .9 m up: tired render with runs and cement patches, four floors of plain windows, doors, a pipe. No photo shows these backs: own drawing."""
    h = 2 * w; K = w / 10.7; R = tex.R = np.random.default_rng(seed); a, b, d = [np.concatenate([fbm(w, w, *q), fbm(w, w, *q)]) for q in ((1.7, 1), (.9, 14), (1.35, 4))]; s = np.repeat(fbm(8, w, .9, 6)[:1], h, 0); Z = (np.arange(h)[:, None] + .5) / K - .9; c = hexc(wall) * (1 + .03 * a + .02 * b)[..., None]; r = lambda x0, x1, z0, z1, col, k=1.: stamp(c, np.array(rect(x0, x1, z0 + .9, z1 + .9)) * K, col, k); field = smooth(.5, 1.5, a + .5 * d); c += (field * .55)[..., None] * (hexc('a59c88') - c); patch = smooth(1.35, 1.5, d + .15 * b); c += (patch * .7)[..., None] * (hexc('a8a59c') - c)
    for z in (4.5, 8.4, 12.2, 16.0): c *= 1 - (.22 * np.clip(.5 * s + .5, 0, 1.3) * smooth(1.6, 0, z - Z) * (Z < z))[..., None] * np.array([.8, .9, 1])
    r(0, 10.7, -.9, 1.0, hexc('9d968a')); r(0, 10.7, 4.38, 4.56, hexc('b9b2a4')); c *= 1 - (.35 * smooth(1.9, .1, Z + .15 * d))[..., None] * np.array([.8, .9, 1]); stone, dark, white = hexc('b5afa3'), hexc('1c1e1f'), hexc('c9c8c0')
    for f, z in enumerate(floors):
        for x in xs:
            if f == 3 and x in (xs[0], xs[-1]): continue
            t = R.uniform(.88, 1.04); H = 1.9 if f < 3 else 1.1; r(x - .72, x + .72, z - .16, z + H + .18, stone * t); r(x - .55, x + .55, z, z + H, dark)
            q = R.integers(0, 5); q == 1 and r(x - .5, x + .5, z + H * R.uniform(.3, .7), z + H, hexc('a8a496')); q == 2 and r(x - .5, x + .5, z, z + H, hexc('8f8c84')); q == 3 and [r(x + e, x + e + .5, z, z + H, hexc(shut)) for e in (-.55, .05)]
            if q != 3: [r(x + e - .03, x + e + .03, z, z + H, white * t) for e in (-.52, 0, .52)]; [r(x - .55, x + .55, z + e - .025, z + e + .025, white * t) for e in (.03, H * .62, H - .03)]
            r(x - .74, x + .74, z - .22, z - .14, stone * .7); r(x - .70, x + .70, z - .9, z - .22, c.mean((0, 1)) * .75, .16); f == 0 and x > 6 and [r(x - .8 + .11 * i, x - .77 + .11 * i, z, z + .95, dark) for i in range(15)]
    for x, e, col in ((1.4, .65, '3a2a1c'), (4.6, 1.3, '7d7f7c'), (8.4, .6, '2c3f34')):
        r(x - e - .16, x + e + .16, -.1, 3.3, stone); r(x - e, x + e, -.1, 3.1, hexc(col))
        [r(x - e, x + e, z, z + .02, hexc(col) * .55) for z in (np.arange(.1, 3.0, .12) if e > 1 else (.9, 2.2))]
    r(5.28, 5.38, .2, 20, hexc('8b877c')); r(5.36, 5.39, .2, 20, hexc('4c4840')); r(2.55, 3.0, 11.0, 11.5, hexc('c4c4bd')); r(2.58, 2.88, 11.05, 11.45, hexc('6d6e6b')); [r(0, 10.7, z, z + .02, hexc('2a2a28')) for z in (4.75, 8.15)]
    save(c, name, 82 if w > 512 else 75)
def back2(): back('back2_c', 512, 77, 'c9aa97', '6a4632', (1.9, 5.0, 8.3), (5.2, 8.7, 12.6, 16.3))

PRINT = 480          # pixels a metre of the posters
def prints(posters):
    """All posters of the show cases in one picture. posters: (x, y, width, height, ground, band, words, slips), metres; colours linear."""
    c = np.zeros((1024, 2048, 3), np.float32); R = tex.R = np.random.default_rng(12); g = lambda q: np.clip(np.asarray(q, np.float32), 0, 1) ** (1 / 2.2); M = PRINT
    for x, y, w, h, base, band, words, slips in posters:
        q = np.s_[int(y * M):int((y + h) * M), int(x * M):int((x + w) * M)]; v = np.linspace(0, 1, c[q].shape[0])[:, None]; u = np.linspace(0, 1, c[q].shape[1])[None]; k = smooth(.42, .36, v - .10 * u); c[q] = g(base) * (1 - k[..., None]) + g(band) * k[..., None]
        for r in range(5): stamp(c, np.clip(oval((x + w * R.uniform(.1, .9)) * M, (y + h * R.uniform(.05, .4)) * M, *(R.uniform(.05, .22, 2) * M), 0, 24), (x * M, y * M), ((x + w) * M, (y + h) * M)), g(band) * R.uniform(.9, 1.5), .35)      # soft discs, as printed backgrounds have
        for s, z, size, col in words: letters(c, s, x + w / 2, y + z, size, g(col), (M, M), wide=w * .9)
        for z, s, col in slips: a = .035; stamp(c, np.array(rect(x + a, x + w - a, y + z, y + z + .15)) * M, g((.56, .62, .64))); r = .045 * min(1, w / .8); stamp(c, oval((x + a + .02 + r) * M, (y + z + .075) * M, r * M, r * M, 0, 20), g(np.array(col) * 1.6)); letters(c, s, x + w / 2 + r, y + z + .045, .085 * min(1, w / .8), g(col), (M, M), wide=w - 2 * a - 3 * r)
    c *= (1 + .02 * fbm(1024, 1024, 1.6)[:, np.arange(2048) % 1024])[..., None]; save(c, 'prints_c', 88)

def rooms(R):
    """Walls, floor and ceiling of every kind of shop room, lit from above: one row of three fields each, in a sheet of 8 rows and 4 columns. R: the three plain colours of a room, linear."""
    n = 128; assert len(R) <= 8; c = np.zeros((n * 8, n * 4, 3), np.float32); u, v = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n); edge = smooth(-.05, .22, np.minimum(u, 1 - u)); pool = sum(np.exp(-((u - q) / .13) ** 2 - ((v - .80) / .26) ** 2) for q in (.2, .5, .8))
    for i, cols in enumerate(R):
        warm = np.array([1, .97, .91] if min(cols[0]) > .6 else [1, .90, .74])
        for k, (col, light) in enumerate(zip(cols, ((.42 + .38 * v ** 1.4 + .30 * pool) * (.72 + .28 * edge), .28 + .22 * np.exp(-((u - .5) / .4) ** 2 - ((v - .4) / .4) ** 2), .60 + .40 * edge * smooth(1, .2, v)))):
            q = np.array(col) * (.35 / max(cols[0])) ** .4 * warm; c[i * n:(i + 1) * n, k * n:(k + 1) * n] = q * light[..., None]
    save(np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055), 'rooms_c', 90)
def tags():
    """Two sprayed names on C's yellow south wall over B's roof, 8 x 2 m: own words in the colours of photo 82, pale blue and violet."""
    w, h, S = 1024, 256, 128.; R = tex.R = np.random.default_rng(822); a, b = fbm(w, w, 1.7, 2)[:h], fbm(w, w, .9, 12)[:h]; c = hexc('dccf9c') * (1 + .03 * a + .02 * b)[..., None]
    for s, x0, wide, tall, fill, edge in (('FASTA', .30, 3.2, 1.20, 'a9c4e0', '2c3f78'), ('DISTA', 4.35, 3.1, 1.38, '8f7cc0', '2a2350')):
        m = np.zeros((h, w, 3), np.float32); p = x0
        for q in s:
            k = (.62 if q == 'I' else 1) * wide / 4.6; lean = R.uniform(-.05, .05); z0 = .22 + R.uniform(-.06, .06); solid, hole = LETTER[q]; T = lambda poly: [((p + (.94 * r + lean * t) * k) * S, (z0 + t * tall) * S) for r, t in poly]; [stamp(m, T(o), (1, 1, 1)) for o in solid]; [stamp(m, T(o), (0, 0, 0)) for o in hole]; p += k
        for r, col in ((7, edge), (1.2, fill)): e = smooth(.12 if r > 2 else .35, .4 if r > 2 else .7, _soft(m[..., 0], r)); c = c + e[..., None] * (hexc(col) * (1 + .06 * a)[..., None] - c)
    save(c * (1 - .10 * smooth(.6, 2, a))[..., None], 'tags_c', 84)
def panel():
    """The sardine shop's painted board (photo 12): green leaves of a circus tent, a carved red frame with yellow scrolls, columns of tins between white posts. Own drawing, brushed by hand: no line runs quite straight."""
    W, H = 512, 1024; R = tex.R = np.random.default_rng(41); c = np.zeros((H, W, 3), np.float32); a, b = fbm(H, H, 1.7, 2)[:, :W], fbm(H, H, .9, 20)[:, :W]; c[:] = hexc('3f8a5c') * (1 + .08 * a + .03 * b)[..., None]; j = lambda s=3.: R.normal(0, s, 2)
    def P(pts, col, k=1.): stamp(c, [np.array(p) + j(1.5) for p in pts], np.asarray(col) * R.uniform(.93, 1.06), k)
    cx, cy = 256, 760
    for i in range(22):                         # rays of leaves, light and dark, from behind the frame
        t = math.tau * i / 22 + R.normal(0, .03); w = .10 + R.uniform(-.02, .03); L = 900; P([(cx + 40 * math.cos(t), cy + 40 * math.sin(t)), (cx + L * math.cos(t - w), cy + L * math.sin(t - w)), (cx + L * math.cos(t + w * .5), cy + L * math.sin(t + w * .5))], hexc('86c49a') if i % 2 else hexc('1d4630'), .9)
    for i in range(70): x, y = R.uniform(0, W), R.uniform(0, H); stamp(c, oval(x, y, R.uniform(5, 13), R.uniform(3, 7), R.uniform(0, 3)), hexc(R.choice(['1a3c2a', 'a8dcb4', '12261c'])), .8)
    x0, x1, y0, y1 = 52, 460, 60, 800; red = hexc('9c3a26'); n = 26; edge = [(x0 + 9 * math.sin(i * 1.3), y0 + (y1 - y0) * i / n) for i in range(n + 1)]; edge2 = [(x1 + 9 * math.sin(i * 1.3 + 2), y0 + (y1 - y0) * i / n) for i in range(n + 1)]; top = [(x1 + (x0 - x1) * t, y1 + 62 * math.sin(math.pi * t) + 10 * math.sin(t * 22)) for t in np.linspace(0, 1, 24)]; stamp(c, edge2 + top + edge[::-1], hexc('3a120c')); stamp(c, [((x - cx) * .965 + cx, (y - 430) * .982 + 430) for x, y in edge2 + top + edge[::-1]], red)
    for i in range(15): t = i / 14; x = x0 + 26 + (x1 - x0 - 52) * t; y = y1 - 4 + 44 * math.sin(math.pi * t); stamp(c, oval(x, y, 15, 9, .8 * (1 - 2 * t)), hexc('d89a2c')); stamp(c, oval(x, y + 1, 7, 4, .8 * (1 - 2 * t)), hexc('6a2414'))
    for x in (x0 + 34, x1 - 34):
        for y, r in ((700, 17), (400, 22), (330, 15), (130, 17)): stamp(c, oval(x, y, r * .62, r * 1.9 if r == 22 else r), hexc('e0b040')); stamp(c, oval(x, y, r * .3, r * .9), hexc('b05a24'))
        for i in range(26): stamp(c, oval(x + 13 * math.sin(i * .9), 110 + i * 25, 3, 3), hexc('f0dcc0'), .8)
    ix0, ix1, iy0, iy1 = 122, 390, 165, 712; stamp(c, rect(ix0 - 8, ix1 + 8, iy0 - 8, iy1 + 8), hexc('e8dcc8')); stamp(c, rect(ix0, ix1, iy0, iy1), hexc('2e2422')); tones = ['c04a3a', 'd8a03a', '4a7ab0', 'e6e0d2', '7a4a8a', '3a8a6a', 'd87a9a', '2f3f6a']
    for i in range(6):
        x = ix0 + (i + .5) * (ix1 - ix0) / 6
        for k in range(24): y = iy0 + (k + .5) * (iy1 - iy0) / 24; q = hexc(tones[(k // 3 + i * 3) % 8]); stamp(c, rect(x - 15 + R.normal(0, .8), x + 13, y - 8, y + 7), q * R.uniform(.75, 1.1)); stamp(c, rect(x - 11, x + 9, y - 2, y + 3), hexc('efe6d4'), .55)
    for i in range(7): x = ix0 + i * (ix1 - ix0) / 6; stamp(c, rect(x - 4, x + 4, iy0, iy1), hexc('d8d0c4'))
    letters(c, 'CONSERVAS', 256, 96, 46, hexc('e8c070'), (1, 1), 'Georgia Bold.ttf', 250); c *= (1 - .10 * smooth(.8, 2.2, a + .5 * b) - .25 * smooth(110, 0, np.arange(H))[:, None])[..., None]; save(c, 'panel_c', 88)

def save_cut(c, name, q=88):
    """Picture with a cut-out shape: rgb and coverage."""
    import bpy
    h, w = c.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True); im.pixels.foreach_set(np.clip(c, 0, 1).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(tex.TEX / f'{name}.webp'), quality=q); bpy.data.images.remove(im)
def sprig():
    """Four sprays of balcony plants, 32 cm each: two geraniums in flower, one in leaf, one dark evergreen."""
    n = 512; R = np.random.default_rng(77); S = np.zeros((2 * n, 2 * n, 4), np.float32); S[..., :3] = hexc('2a2f1c')
    for i, (leaves, heads) in enumerate(((64, 40), (80, 14), (130, 0), (200, 0))):
        c = np.zeros((n, n, 4), np.float32); c[..., :3] = hexc('5a1a18' if heads > 20 else '2a2a18' if heads else '222a18'); at = lambda s: np.clip(R.normal(0, s, 2), -.40, .40) * n + n / 2
        for k in range(leaves):
            x, y = at(.165); g = hexc(R.choice(['3f5a26', '55702f', '2c4420', '6b7f3c'] if i < 3 else ['1f3018', '2c4222', '16240f'])) * R.uniform(.6, 1.15) * (.55 + .5 * k / leaves); r = R.uniform(.030, .052) * n * (1 if i < 3 else .55); t = R.uniform(0, 3); lobes = [(x + r * (1 + .13 * math.cos(6 * q)) * math.cos(q), y + r * R.uniform(.62, .95) * (1 + .13 * math.cos(6 * q)) * math.sin(q)) for q in np.arange(18) * math.tau / 18]; stamp(c, lobes, g)
            for q in range(5): e = t + q * 1.25; stamp(c, [(x, y), (x + r * .8 * math.cos(e), y + r * .6 * math.sin(e)), (x + r * .8 * math.cos(e + .16), y + r * .6 * math.sin(e + .16))], g * 1.35, .5)
        for k in range(heads):
            x, y = at(.17); red = hexc(R.choice(['d4222c', 'c01a2c', 'e44038', 'a81624']))
            for q in range(26): d = R.normal(0, .030, 2) * n; shade = 1.05 - .010 * np.hypot(*d) + .006 * d[1]; stamp(c, oval(x + d[0], y + d[1], R.uniform(4, 8.5), R.uniform(3, 6), R.uniform(0, 3), 8), np.clip(red * shade * R.uniform(.72, 1.18), 0, 1))
        S[(i // 2) * n:(i // 2 + 1) * n, (i % 2) * n:(i % 2 + 1) * n] = c
    save_cut(S, 'sprig_c')
def lace():
    """One metre of wrought-iron balcony rail, 0.9 high, for houses across the street and further."""
    w, h = 512, 512; c = np.zeros((h, w, 4), np.float32); c[..., :3] = hexc('1b1d1d'); bar = lambda p, q, r, y=(w, h / .9): stamp(c, [(p[0] * w + s * r * w, p[1] * h / .9) for p, s in ((p, -1), (p, 1), (q, 1), (q, -1))] if abs(p[0] - q[0]) < .02 else [(p[0] * w, (p[1] + s * r) * h / .9) for p, s in ((p, -1), (q, -1), (q, 1), (p, 1))], hexc('1b1d1d'))
    for z, r in ((.875, .02), (.76, .010), (.12, .012), (.03, .012)): bar((0, z), (1, z), r)
    for i in range(8): bar((i / 8 + .0625, .02), (i / 8 + .0625, .88), .010)
    def ring(x, z, r, t, a0=0, a1=math.tau):
        q = np.linspace(a0, a1, 17); P = [np.c_[(x + s * np.cos(q)) * w, (z + s * np.sin(q)) * h / .9] for s in (r - t, r + t)]; [stamp(c, [P[0][i], P[0][i + 1], P[1][i + 1], P[1][i]], hexc('1b1d1d')) for i in range(16)]
    for i in range(8): x = i / 8 + .125; [ring(x % 1 or .999, z, .045, .007) for z in (.82, .075)]; [ring(p, z, .046, .007, *a) for p in ((x,) if x < 1 else (0, 1)) for z, a in ((.60, (-1.2, 3.6)), (.50, (1.9, 6.7)), (.34, (-1.2, 3.6)), (.24, (1.9, 6.7)))]
    save_cut(c, 'lace_c')
def damp():
    """The end wall of Calçada do Carmo, 12 x 8 m: white limewash over grey, large damp fields with ragged rims, cracks, a scribbled name."""
    w = h = 1024; R = tex.R = np.random.default_rng(1902); a, b, d = fbm(h, w, 1.7, 1), fbm(h, w, .9, 14), fbm(h, w, 1.35, 4); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x, y = x / w, y / h; s = np.repeat(fbm(8, w, .9, 5)[:1], h, 0)
    c = hexc('ebeae4') * (1 + .02 * a + .015 * b)[..., None]; field = .55 * a + .22 * d + .06 * b + 2.3 * np.exp(-((x - .24) / .22) ** 2 - ((y - .74) / .28) ** 2) - .45; wet = .85 * smooth(.35, 1.15, field); c = c * (1 - wet[..., None]) + (hexc('b4b4af') * (1 + .07 * d + .06 * b)[..., None]) * wet[..., None]; core = smooth(1.5, 2.1, field); c *= 1 - (.20 * core)[..., None]; peel = smooth(1.05, 1.35, d + .2 * b) * wet; c = c * (1 - .7 * peel[..., None]) + hexc('cfcfc8') * .7 * peel[..., None]
    run_ = np.clip(.5 * s + .4, 0, 1.4) * smooth(.55, 1., y + .08 * d); c *= 1 - (.20 * run_)[..., None] * np.array([.8, .9, 1]); c *= 1 - (.34 * smooth(.13 + .02 * d, 0, y))[..., None] * np.array([.8, .9, 1.])
    for k in range(3):                          # one hand's scribble
        q = np.linspace(0, 1, 26); P = np.c_[(.70 + .03 * k + .05 * q + .008 * np.sin(q * 21 + k)) * w, (.36 + .018 * np.sin(q * 17 + k * 2)) * h]; [stamp(c, [p, r, r + (0, 3), p + (0, 3)], hexc('3a3a3c'), .8) for p, r in zip(P, P[1:])]
    save(c, 'damp_c', 86)
