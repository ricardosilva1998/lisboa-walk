# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The cut-out picture of the plants, drawn with code (no photo in it): uv run --with numpy --with scipy --with pillow python parts/monument/leaves.py -> cache/plants.webp, 1024 x 512 with alpha.
Left: two dense ivy sprays (384 px); right: two thin sprigs; bottom: the builder's two worn lines (205), of which only GERMANO and CONSTRU can be read."""
import sys; sys.path.insert(0, 'tools'); import guard
import json, pathlib
import numpy as np
from PIL import Image, ImageChops, ImageDraw
from scipy import ndimage as nd
HERE = pathlib.Path(__file__).resolve().parent; K = 3      # K: drawn this many times larger
AREA = dict(a=(0, 0, 384, 384), b=(384, 0, 384, 384), c=(768, 0, 256, 192), d=(768, 192, 256, 192), text=(0, 384, 1024, 128))      # x, y, width, height in px, from the top; build.py places the cards with it
HALF = [(0, -.30), (.16, -.50), (.42, -.46), (.34, -.16), (.66, .06), (.30, .20), (.20, .42), (0, .82)]; LEAF = np.array(HALF + [(-x, y) for x, y in HALF[-2:0:-1]])      # five lobes, a notch at the stem
TONES = np.array([(66, 78, 38), (84, 94, 46), (50, 60, 30), (74, 86, 36), (92, 74, 50)], float)

def leaf(d, r, at, size, turn, light):
    c, s = np.cos(turn), np.sin(turn); sq = r.uniform(.55, 1.); p = LEAF * [size * sq, size] @ np.array([[c, s], [-s, c]]) + at; col = TONES[r.choice(5, p=[.32, .22, .24, .14, .08])] * light; n = len(HALF); mid = [p[0], p[n - 1]]
    d.polygon([tuple(q) for q in p[:n]], fill=(*(col * 1.12).astype(int), 255)); d.polygon([tuple(q) for q in np.vstack([p[n - 1:], p[:1]])], fill=(*(col * .82).astype(int), 255)); d.line([tuple(q) for q in mid], fill=(*(col * 1.35).astype(int), 255), width=K)

def spray(w, h, seed, n, size, dense):
    im = Image.new('RGBA', (w * K, h * K)); d = ImageDraw.Draw(im); r = np.random.RandomState(seed); S = np.array([w, h]) * K; e = size * K
    for i in range(n):      # from the dark core outward and upward: later leaves are lighter and lie on top
        t = i / n; a = r.uniform(0, 2 * np.pi); q = r.rand() ** .5 * (1. if dense else 1); at = S / 2 + np.array([np.cos(a), np.sin(a)]) * q * (S / 2 - e * .95) * (.80 + .20 * np.cos(3 * a + seed)); leaf(d, r, at, e * r.uniform(.65, 1.1), r.uniform(-1.3, 1.3), .22 + .72 * t ** 1.3)
    return im

def lines(w, h):
    G = json.loads((HERE / 'letters.json').read_text()); g, cap = G['glyphs'], G['cap']; M = Image.new('L', (w * K, h * K)); r = np.random.RandomState(4); wear = np.zeros((h * K, w * K), 'f4')
    for row, (clear, rest, x) in enumerate((('GERMANO', 'IOTE  BE  SVLIES  CNATIRO', 6.), ('CONSTRU', 'GTCR  F  ENPRII AHCNIT', 22.))):
        for i, ch in enumerate(clear + '  ' + rest):
            y1 = (18 + 58 * row + 38) * K
            if ch == ' ': x += 11; continue
            em = 38 / cap; one = Image.new('L', M.size)
            for c in g[ch]['c']: t = Image.new('L', M.size); ImageDraw.Draw(t).polygon([((x + px * em * .78) * K, y1 - py * em * K) for px, py in c], fill=255); one = ImageChops.difference(one, t)
            M = ImageChops.lighter(M, one); x1 = x + g[ch]['adv'] * em * .78 + 3; wear[(18 + 58 * row - 6) * K:(18 + 58 * row + 46) * K, int(x * K):int(x1 * K)] = .10 if i < len(clear) else 1.; x = x1
        assert x < w, x
    a = nd.gaussian_filter(np.asarray(M, 'f4') / 255, .6 * K); n = nd.gaussian_filter(r.normal(size=a.shape).astype('f4'), 5 * K); n /= n.std(); a = np.clip(a * 1.3, 0, 1) * (1 - wear * np.clip(.93 + .22 * n, 0, 1)) * .80; im = np.zeros((*a.shape, 4), 'u1'); im[..., :3] = (74, 64, 54); im[..., 3] = a * 255; return Image.fromarray(im)

if __name__ == '__main__':
    out = Image.new('RGBA', (1024, 512)); s = lambda k: AREA[k][2:]
    for k, im in dict(a=spray(*s('a'), 1, 330, 30, True), b=spray(*s('b'), 2, 300, 34, True), c=spray(*s('c'), 3, 46, 30, False), d=spray(*s('d'), 4, 40, 34, False), text=lines(*s('text'))).items(): out.paste(im.resize(s(k), Image.LANCZOS), AREA[k][:2])
    p = np.array(out); low = p[..., 3] < 8; p[:384][low[:384]] = (40, 48, 24, 0); p[384:][low[384:]] = (74, 64, 54, 0); f = HERE / 'cache/plants.webp'; Image.fromarray(p).save(f, quality=78, exact=True); print(f, f.stat().st_size, 'bytes, filled', (p[:384, :, 3] > 127).mean().round(2))
    bg = Image.new('RGBA', out.size, (188, 184, 179, 255)); bg.alpha_composite(Image.fromarray(p)); bg.convert('RGB').save(HERE / 'cache/plants_look.png')
