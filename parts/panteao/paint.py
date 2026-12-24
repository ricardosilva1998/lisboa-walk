# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone pictures of the Panteão, painted by code: the walls (pale lioz in 50 cm courses, grey rain shadows) and the dome (warmer slabs, each its own tone).
uv run -q --with numpy --with pillow python parts/panteao/paint.py        writes tex/stone_*.webp and tex/dome_*.webp"""
import pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'alfama'))
from church_paint import noise, normal, mix, hexc, smooth
def save(a, name, q): Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype('u1')).save(HERE / 'tex' / f'{name}.webp', quality=q, method=6)
def blocks(name, seed, base, course, wide, tone, warm, grey, n=2048, S=6.):
    r = np.random.default_rng(seed); y, x = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) * S / n; rows = round(S / course); row = np.floor(y / course).astype(int) % rows; dz = np.minimum(y % course, course - y % course); dx = np.zeros_like(y); block = np.zeros(y.shape, int); k = 0
    for i in range(rows):
        q = row == i; m = round(S / wide); w = r.uniform(.6, 1.5, m); c = np.r_[0, np.cumsum(w / w.sum())] * S; u = (x[q] + r.uniform(0, S)) % S; j = np.clip(np.searchsorted(c, u) - 1, 0, m - 1); dx[q] = np.minimum(u - c[j], c[j + 1] - u); block[q] = k + j; k += m
    a, b, f, s = noise(r, n, n, 1.8), noise(r, n, n, 1.2, 12), noise(r, n, n, .7, 80), noise(r, n, n, 1.3, 3, 6, 1); t, h, o = (r.normal(0, 1, k)[block] for _ in range(3)); joint = smooth(.007, .002, np.minimum(dz, dx) + .0012 * b)
    c = hexc(base) * (1 + tone * t + .018 * a + .016 * b + .012 * f)[..., None]; c = mix(c, 'c9a77f', warm * smooth(.1, 2., h + .25 * a)); c = mix(c, '8a8880', grey * smooth(.4, 2.4, s + .4 * a + .3 * o)); c = mix(c, '5f584d', .75 * joint); save(c, f'{name}_c', 80)
    save(normal(.0016 * r.normal(0, 1, k)[block] + .0004 * b + .00025 * f - .004 * joint, S)[::2, ::2], f'{name}_n', 76); print(name, c.mean((0, 1)))
(HERE / 'tex').mkdir(exist_ok=True)
blocks('stone', 5, 'e0dacd', .5, 1.2, .022, .12, .12); blocks('dome', 6, 'd2c5b0', .75, .85, .060, .45, .22)
a = np.asarray(Image.open(HERE / 'tex/stone_c.webp').resize((768, 768), Image.LANCZOS)).astype(float) / 255; a = (a / a.mean((0, 1)) - 1) * .55 + .86; Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(HERE / 'tex/far_c.webp', quality=74, method=6)          # light version: only the pattern of the blocks, the colour is in the corners
# ivy on the platform's wall in winter: hanging bare stems and brown leaves, some green, the pale wall behind (photos 156, 121); and a plain lawn
r = np.random.default_rng(9); n, S_ = 1024, 5.; z = lambda s, *a: noise(r, n, n, s, *a); up = np.asarray(Image.fromarray(r.normal(size=(20, 640)).astype('f4')).resize((n, n), Image.BICUBIC)); leaf = np.asarray(Image.fromarray(r.normal(size=(230, 230)).astype('f4')).resize((n, n), Image.BICUBIC)); big = np.asarray(Image.fromarray(np.tile(r.normal(size=(9, 9)), (3, 3)).astype('f4')).resize((3 * n, 3 * n), Image.BICUBIC))[n:2 * n, n:2 * n]
h = .5 * up + .8 * leaf + .5 * big; c = np.zeros((n, n, 3)) + hexc('5b4636'); c = mix(c, '2c221b', smooth(.1, -1.2, h)); c = mix(c, '8a6a4c', .8 * smooth(.6, 1.6, h)); c = mix(c, '4d4c2c', .6 * smooth(.6, 1.7, big + .7 * leaf)); c = mix(c, '7d7466', .5 * smooth(-1.2, -2.6, big + .7 * leaf + .4 * up)); save(c, 'ivy_c', 78); save(normal((.02 * h).astype('f4'), S_)[::2, ::2], 'ivy_n', 70)
f = r.normal(size=(n, n)); leaf = np.asarray(Image.fromarray(r.normal(size=(400, 400)).astype('f4')).resize((n, n), Image.BICUBIC)); c = (hexc('5d6f38') * (1 + .10 * f + .16 * leaf + .10 * big)[..., None]); c = mix(c, '8a8455', .5 * smooth(.6, 1.8, leaf - .4 * big)); save(c, 'lawn_c', 76)
