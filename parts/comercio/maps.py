# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paints the pictures of the square into tex/, all by code, no photo and no scan: uv run -q --with numpy --with pillow python parts/comercio/maps.py [name ...]
Noise, stone and saving come from ../arch/paint.py (read only). Everything on a front repeats after exactly one bay, so bays join without a seam. Row 0 is the bottom. SIZE: metres one picture covers (across, up)."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'arch')]
import numpy as np, paint
from paint import Image, blur, hexc, noise, normal, orm, plain, save, sm, stone
paint.TEX = HERE / 'tex'; P = 4.53; Z0, UP = 14.80, 3.40          # the crown picture starts at this height
SIZE = dict(wall=(P, 4.96), pier=(P, 4.32), rust=(P, 4.4), crown=(P, UP), lioz=(2.265, 2.265), yellow=(P, P), plaster=(P, P), tiles=(P * 3 / 8, 1.6), arcade=(P, P))
def ashlar(n, seed, rows, courses, tones=.02):
    """Blocks in courses (0: one stone per course, no upright joints): distance to the nearest joint (metres), tone and number of every block."""
    r = np.random.default_rng(seed); m = P / n; h = sum(rows); y, x = (np.mgrid[0:round(h / m), 0:n] + .5) * m; j = np.full(x.shape, 9., np.float32); t = np.ones(x.shape, np.float32); num = np.zeros(x.shape, int); z = 0; k = 0
    for a in rows:
        w = r.uniform(.8, 1.25, max(courses, 1)); w *= P / w.sum(); e = np.cumsum(w) - w + r.uniform(0, P); s = (y >= z) & (y < z + a)
        for q, b in zip(e, w): d = (x - q) % P; i = s & (d < b); k += 1; num[i] = k; t[i] = 1 + np.clip(r.normal(0, tones), -.05, .05); j[i] = np.minimum(np.minimum(d, b - d) if courses else 9., np.minimum(y - z, z + a - y))[i]
        z += a
    return j, t, num, m
def pier():
    """Piers and pilasters of the arcades: whole stones 54 cm high, one on the other, handled and washed: cleaner than the wall above (photo 268)."""
    wall('pier', [.54] * 8, 0, .45, .16)
def wall(name='wall', rows=(.62,) * 8, courses=4, dirt=1., line=.26):
    n = 2048; j, t, num, m = ashlar(n, 17, rows, courses, .02 if courses else .035); g_ = lambda a: np.asarray(Image.fromarray(a).resize((n, len(j)), 3)); C, h = stone(n, 40); D, h2 = stone(n, 60, 'dfd8ca'); C, D = (np.stack([g_(q[..., i]) for i in range(3)], 2) for q in (C, D)); h, h2 = g_(h), g_(h2)
    odd = num % 3 == 1; C = np.where(odd[..., None], D, C); h = np.where(odd, h2, h); r = np.random.default_rng(3); tilt = r.normal(0, .0008, num.max() + 1)[num]; w = g_(noise(n, 1.2, 12, 5)); g = sm(.0036, .0014, j + .0012 * w); chip = sm(1.6, 2.4, g_(noise(n, 1., 20, 8))) * sm(.022, .004, j); st = g_(noise(n, 1.3, 3, 9, up=7)); cl = g_(noise(n, 1.6, 1, 12))
    C = C * (t * (1 - line * g - .10 * dirt * chip) * (1 - .045 * dirt * sm(.2, 2, st)) * (1 + .025 * cl))[..., None]; pit = sm(1.9, 2.6, g_(noise(n, .9, 45, 14))) * sm(.2, 1.6, cl); C *= (1 - .24 * dirt * pit)[..., None]
    turn = r.random(num.max() + 1)[num] * 9; bed = g_(noise(n, 1.3, 6, 21, up=.16)); vein = np.exp(-(bed / .10) ** 2) * sm(-.2, 1.2, g_(noise(n, 1.4, 2, 22))) * sm(3, 5, turn); C *= (1 - .13 * vein - .05 * sm(.3, 2, bed) * sm(2, 6, turn))[..., None]      # the bedding of the shell stone shows in some blocks
    damp = dirt * sm(.5, 2.2, .8 * cl + .7 * st + .35 * w)[..., None]; C = C * (1 - .30 * damp) + .30 * damp * hexc('9f968a'); C *= (1 - .10 * sm(.07, .0, j) * sm(-.6, 1.2, w))[..., None]
    save(name + '_c', C, 84); save(name + '_n', normal(h + tilt * (1 - g) - .003 * dirt * g - .002 * dirt * chip - .0016 * pit - .0007 * vein, m), 80); orm(name, np.clip(.80 + .08 * g + .03 * cl, .5, .98))
def rust():
    """Ground floor of the towers: courses of 55 cm with deep channels between the blocks (photo 99)."""
    n = 1024; j, t, num, m = ashlar(n, 23, [.55] * 8, 4, .035); g_ = lambda a: np.asarray(Image.fromarray(a).resize((n, len(j)), 3)); C, h = stone(n, 44); C = np.stack([g_(C[..., i]) for i in range(3)], 2); g = sm(.034, .012, j); a, s = g_(noise(n, 1.3, 2, 45)), g_(noise(n, 1.2, 4, 46, up=8)); damp = sm(.4, 2.2, a + .6 * s)[..., None]
    C = C * (t * (1 - .52 * g))[..., None]; C = C * (1 - .24 * damp) + .24 * damp * hexc('a8997f'); save('rust_c', C, 84); save('rust_n', normal(g_(h) - .016 * g, m), 80); orm('rust', np.clip(.82 + .1 * g, 0, 1))
def crown():
    """Cornice and balustrade as seen from the front: upright joints, grey lichen where rain stands, dark beards under it."""
    n, hh = 2048, 1024; m = P / n; x = (np.arange(n) + .5) * m; z = Z0 + (np.arange(hh) + .5) * UP / hh; X, Z = np.meshgrid(x - P / 2, z); g_ = lambda a: np.asarray(Image.fromarray(a[:round(n * UP / P)]).resize((n, hh), 3)); C, h = stone(n, 90, 'ded6c6'); C = np.stack([g_(C[..., i]) for i in range(3)], 2); h = g_(h)
    j = np.full(X.shape, 9.); T = np.ones(X.shape); r = np.random.default_rng(8)
    for a, b, e in ((14.8, 15.62, (.55, 2.0, 3.3)), (15.62, 16.27, (.2, 1.62, 2.75, 3.9)), (16.27, 18.3, (.3, 1.13, 3.4, 4.2))):
        s = (Z >= a) & (Z < b); e = np.array(e)
        for q, w in zip(e, np.diff(np.r_[e, e[0] + P])): d = (X + P / 2 - q) % P; i = s & (d < w); T[i] = 1 + r.normal(0, .022); j[i] = np.minimum(d, w - d)[i]
    a, b, c = g_(noise(n, 1.5, 2, 31)), g_(noise(n, 1.1, 14, 32)), g_(noise(n, .8, 60, 33)); run_ = g_(noise(n, 1.2, 5, 34, up=9)); open_ = sm(1.35, 1.0, abs(X)); up = lambda lo, hi, k: sm(lo, lo + k, Z) * sm(hi + k, hi, Z)
    wet = 1.05 * up(15.80, 16.24, .12) + .62 * up(15.60, 15.84, .05) + open_ * .85 * up(16.18, 16.82, .06) + (1 - open_) * .55 * sm(16.75, 16.2, Z) * sm(16.1, 16.2, Z) + .62 * up(17.80, 18.02, .05) + .10 * sm(15.6, 14.9, Z) + .34 * up(15.22, 15.62, .05) + .14
    dirt = np.clip(sm(-.9, 1.2, .8 * a + .6 * b + .5 * run_ + 2.6 * (wet - .5)) * np.clip(wet * 1.5, 0, 1), 0, 1); spots = sm(.9, 1.7, b + .5 * c) * np.clip(wet, 0, 1); beard = sm(.3, 1.8, run_) * (sm(15.62, 15.1, Z) * .0 + sm(17.7, 17.0, Z) * sm(16.86, 17.0, Z)) * .22
    C = C * (T * (1 - .3 * sm(.006, .002, j)))[..., None]; k = np.clip(.74 * dirt + .25 * spots + beard, 0, .86)[..., None]; C = C * (1 - k) + k * hexc('524e45') * (1 + .10 * b + .06 * c)[..., None]; y = (sm(1.5, 2.3, a + .6 * c) * .30 * np.clip(wet, 0, 1))[..., None]; C = C * (1 - y) + y * hexc('a99a62')
    save('crown_c', C, 85); save('crown_n', normal(h - .003 * sm(.006, .002, j) + .0012 * dirt * (b + c) * .5, m), 80); orm('crown', np.clip(.84 + .06 * dirt, 0, 1))
def lioz(): paint.lioz()
def yellow():
    """Limewashed plaster, freshly painted in 2010 and since then washed by the rain."""
    n = 1024; a, b, d, s = noise(n, 1.7, 0, 140), noise(n, 1., 10, 141), noise(n, .5, 80, 142), noise(n, 1.4, 3, 143, up=7); C = hexc('d7a042') * (1 + .034 * a + .016 * b + .010 * d - .045 * sm(.3, 2, s))[..., None]; k = (.07 * sm(.8, 2.4, a))[..., None]; C = C * (1 - k) + k * hexc('ead3a0')
    save('yellow_c', C); save('yellow_n', normal(.0008 * b + .0004 * d + .0012 * noise(n, 1.9, 2, 144), P / n), 82); orm('yellow', .88 + .03 * b)
def plaster(): plain('plaster', 'e3dfd6', 150)
def tiles(): paint.tiles()
def arcade():
    """Arcade floor: long slabs across the way, rose, cream and grey, polished; one lozenge in the middle of every bay. Across the picture: along the arcade. Up: from the back wall to the piers."""
    n = 2048; m = P / n; r = np.random.default_rng(5); y, x = (np.mgrid[0:n, 0:n] + .5) * m; u, v = x - P / 2, y - P / 2; C, h = stone(n, 120, 'a99984'); j = np.full((n, n), 9., np.float32); T = np.ones((n, n, 3), np.float32); tone = [hexc(c) / hexc('a99984') for c in ('b3a28c', 'a68c79', 'bba98d', '998b7d', 'af9280', '8f867b', 'bcae99')]
    def lay(q, d, c): j[q] = d[q]; T[q] = c * (1 + r.normal(0, .045))
    for i in range(8):
        a = i * P / 8; w = r.uniform(.9, 1.35, 4); w *= P / w.sum(); e = np.cumsum(w) - w + r.uniform(0, P); s = (x >= a) & (x < a + P / 8)
        for q, b in zip(e, w): d = (y - q) % P; k = s & (d < b); lay(k, np.minimum(np.minimum(d, b - d), np.minimum(x - a, a + P / 8 - x)), tone[r.integers(7)])
    A, B = P / 8, .85; e = A * B / math.hypot(A, B) * (1 - abs(u) / A - abs(v) / B); q = e > 0; edge = np.minimum(np.minimum(A - abs(u), 1.12 - abs(v)), -e); f = (abs(u) < A) & (abs(v) < 1.12) & ~q                      # frame of four corner pieces, lozenge of four stones
    for sx in (-1, 1):
        for sy in (-1, 1): i = (u * sx >= 0) & (v * sy >= 0); lay(f & i, np.minimum(edge, abs(v) + 9 * (abs(u) < .01)), hexc(('807970', 'a69784')[sx * sy > 0]) / hexc('a99984')); lay(q & i, np.minimum(e, np.minimum(abs(u), abs(v))), hexc(('746d64', 'b8aa94')[sx > 0]) / hexc('a99984'))
    g = sm(.0042, .0014, j + .001 * noise(n, 1.2, 12, 6)); d = noise(n, 1.4, 1, 6); p = sm(1.9, 2.6, noise(n, 1., 34, 11)) * sm(-.4, 1.2, noise(n, 1.4, 3, 12)); C = C * T * ((1 - .55 * g) * (1 - .03 * sm(0, 2, d)) * (1 - .22 * p))[..., None]; tilt = .0006 * noise(n, 2, 1, 15)
    grey_ = C.mean(2, keepdims=True); C = (grey_ + .55 * (C - grey_)) * np.float32([.98, .87, .75])          # worn and brown in photo 268, and no sky above it
    save('arcade_c', C, 84); save('arcade_n', normal(.35 * h + tilt - .003 * g - .0012 * p, m), 80); orm('arcade', np.clip(.52 + .04 * d + .30 * g + .15 * p, .2, .95))
# ---------------------------------------------------------------- the open floor; metres per picture in SIZE, repeats in both directions
SIZE.update(pale=(6, 6), slab=(4.8, 4.8), band=(4.8, 4.8), sett=(3.2, 3.2), road=(6, 6), beach=(6, 6), steps=(4.8, 4.8))
def ground(name, n, size, base, seed, rough, joints=None, depth=.004, spots=0., grain=.05, tones=.05, joint_tone=.55, hue=(), ridge=0., worn=0.):
    """joints: rows of blocks as (row height, block length, shift between rows); every block its own tone."""
    m = size / n; a, b, c, d = (noise(n, k, lo, seed + i) for i, (k, lo) in enumerate(((1.6, 5), (1.1, 12), (.5, 60), (.2, 120)))); C = np.ones((n, n, 3)) * hexc(base); h = .0010 * c + .0006 * d; r = np.random.default_rng(seed); g = 0
    if joints:
        rh, bl, sh = joints; rows = round(size / rh); rh = size / rows; k = round(size / bl); bl = size / k; y, x = (np.mgrid[0:n, 0:n] + .5) * m; x = x + .003 * noise(n, 1.8, 2, seed + 7); y = y + .003 * noise(n, 1.8, 2, seed + 8); i = np.floor(y / rh).astype(int) % rows; off = (np.arange(rows) * sh + r.uniform(-.12, .12, rows)) * bl; u = (x - off[i]) % size; j = np.minimum(np.floor(u / bl).astype(int), k - 1)
        e = np.minimum(np.minimum(y % rh, rh - y % rh), np.minimum(u % bl, bl - u % bl)); e = e - worn * (np.maximum(a, 0) * .5 + np.maximum(b, 0));          # worn: corners knocked off, the joint opens here and there
        w = r.normal(1, tones, (rows, k)); t = w[i, j]; C *= t[..., None]; g = sm(.010 if rh < .3 else .006, .003, e + .0015 * b)
        if hue: q = r.random((rows, k))[i, j]; C = np.where((q < .22)[..., None], C * hexc(hue[0]) / hexc(base), np.where((q > .84)[..., None], C * hexc(hue[1]) / hexc(base), C))
        dome = np.clip(e / (.35 * min(rh, bl)), 0, 1); h = h + (.006 * np.sqrt(dome) if rh < .3 else 0) - depth * g + r.normal(0, .0007, (rows, k))[i, j]
        if ridge:          # worn ribs across the slope, a foothold when wet; some stones have lost theirs
            f = (y % rh) / rh; keep = np.clip(r.normal(.8, .35, (rows, k))[i, j] - .25 * sm(.5, 2, a), .1, 1); rib = sm(.10, .24, f) * sm(.74, .60, f); h = h + ridge * keep * rib * (1 + .12 * b); C *= (1 - .34 * keep * sm(.62, .78, f) * sm(1.0, .9, f) - .12 * keep * (1 - rib))[..., None]
    C *= (1 + .014 * a + .018 * b + grain * c + grain * .8 * d)[..., None]; C *= (1 - (1 - joint_tone) * g - .08 * sm(1.0, 2.6, a + .5 * b) - spots * sm(1.7, 2.6, b + .3 * c))[..., None] if joints else (1 - .04 * sm(1.0, 2.6, a + .5 * b) - spots * sm(1.7, 2.6, b + .3 * c))[..., None]
    save(name + '_c', C, 80); save(name + '_n', normal(h, m), 74); orm(name, np.clip(rough + .03 * a + .04 * b, .2, .98))
FLOORS = dict(pale=lambda: ground('pale', 1024, 6, 'b9afa1', 201, .90, grain=.125, spots=.22),
    slab=lambda: ground('slab', 1024, 4.8, 'c4b9a7', 211, .74, (.6, .96, .37), .003, .26, .035, .05, .55, worn=.003, hue=('c6b2a4', 'cdc3b1')),
    band=lambda: ground('band', 1024, 4.8, 'd3cabc', 261, .74, (.8, 1.2, .4), .003, .16, .035, .014, .48),
    sett=lambda: ground('sett', 1024, 3.2, '625f5a', 221, .72, (.107, .145, .5), .005, .1, .05, .12, .55), road=lambda: ground('road', 1024, 6, '7d7a75', 231, .88, grain=.10, spots=.12),
    beach=lambda: ground('beach', 1024, 6, 'b39f7c', 241, .95, grain=.08, spots=.12), steps=lambda: ground('steps', 1024, 4.8, 'a59b87', 251, .80, (.34, 1.6, .41), .008, .34, .06, .10, .5, ridge=.022, worn=.008))
def paint_(k): {**dict(wall=wall, pier=pier, rust=rust, crown=crown, lioz=lioz, yellow=yellow, plaster=plaster, tiles=tiles, arcade=arcade), **FLOORS}[k]()
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    A = dict(wall=wall, pier=pier, rust=rust, crown=crown, lioz=lioz, yellow=yellow, plaster=plaster, tiles=tiles, arcade=arcade, **FLOORS); todo = sys.argv[1:] or list(A)
    with ProcessPoolExecutor(3) as p: [f.result() for f in [p.submit(paint_, k) for k in todo]]
    print(sum(f.stat().st_size for f in paint.TEX.glob('*.webp')) // 1000, 'kB', len(list(paint.TEX.glob('*.webp'))), 'maps')
