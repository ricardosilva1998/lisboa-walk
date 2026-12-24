# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Own drawn pictures (no photo pixels) -> tex/*.webp.   sh parts/ajuda/run.sh tex.py
front: 4.45 m of the palace front as one picture for the far version, bands from below: see BAND. window: the three palace windows side by side."""
import pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
T = pathlib.Path(__file__).resolve().parent / 'tex'; R = np.random.default_rng(9)
def noise(n, scales, seed=1):
    r = np.random.default_rng(seed); o = np.zeros((n, n))
    for s, a in scales: q = ndimage.gaussian_filter(r.standard_normal((n, n)), s, mode='wrap'); o += a * q / q.std()
    return o
def save(name, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(T / f'{name}.webp', quality=88, method=6)
def flat(col, *n): return np.array(col, float)[None, None] * (1 + sum(n)[..., None])
STONE, SHADE, DARK, WHITE, RED = (225, 224, 208), (176, 172, 158), (38, 42, 46), (236, 236, 230), (92, 34, 30)
def pane(d, x0, y0, x1, y1, ny, k=1.):      # photos 18, 20: four panes across with a broad white middle post; dark red frame and, in the tall ones, a dark red bar above the fourth row
    d.rectangle((x0, y0, x1, y1), fill=RED); e, b = 7 * k, 2.6 * k; parts = [(0, 2), (2, 6)] if ny == 6 else [(0, ny)]; p = (y1 - y0 - e * (len(parts) + 1)) / ny; m = (x0 + x1) / 2
    for i, (r0, r1) in enumerate(parts):
        t = y0 + e * (i + 1) + r0 * p; d.rectangle((x0 + e, t, x1 - e, t + (r1 - r0) * p), fill=WHITE)
        for c, (l, r) in enumerate(((x0 + e + b, (x0 + m) / 2 + e / 2 - b / 2), ((x0 + m) / 2 + e / 2 + b / 2, m - 1.6 * b), (m + 1.6 * b, (x1 + m) / 2 - e / 2 - b / 2), ((x1 + m) / 2 - e / 2 + b / 2, x1 - e - b))):
            for j in range(r0, r1): q = 44 + (c * 7 + j * 13) % 5 * 6; d.rectangle((l, t + (j - r0) * p + b, r, t + (j - r0 + 1) * p - b / 2), fill=(q, q + 7, q + 14))
def front():
    """512 x 2048: 60 px a metre; from the bottom: 24.5 m of front (1470 px), then the tower's extra storey of 8.6 m (516 px)."""
    im = Image.new('RGB', (512, 2048), STONE); d = ImageDraw.Draw(im); k = 512 / 4.45; m = 60.; Y = lambda z: 2047 - z * m; X = lambda s: s * k
    def r(s0, s1, z0, z1, c): d.rectangle((X(s0), Y(z1), X(s1), Y(z0)), fill=c)
    def order(z0, z1): [r(s0, s1, z0, z1, (232, 231, 217)) or r(s1, s1 + .07, z0, z1, SHADE) for s0, s1 in ((0, .42), (4.03, 4.45))]
    def win(z0, z1, ny, hood=True): r(1.0, 3.45, z0 - .3, z1 + .35, (233, 232, 219)); r(.95, 3.55, z0 - .42, z0 - .3, SHADE); hood and (r(.85, 3.6, z1 + .45, z1 + .62, (238, 237, 226)), r(.85, 3.6, z1 + .3, z1 + .45, SHADE)); pane(d, X(1.275), Y(z1), X(3.175), Y(z0), ny, .8)
    r(0, 4.45, 0, .9, (205, 202, 188)); order(.9, 9.2); order(10.1, 21.4); win(1, 4.6, 6); win(10.4, 14.6, 6); win(16.9, 18.8, 3, False)
    def bal(z0, z1): r(0, 4.45, z0, z1, (120, 116, 106)); [r(s, s + .13, z0, z1, STONE) for s in np.arange(.55, 3.9, .26)]; r(0, .45, z0, z1, STONE); r(4., 4.45, z0, z1, STONE); r(0, 4.45, z1, z1 + .18, (235, 234, 222))
    r(0, 4.45, 9.3, 9.9, (236, 235, 223)); r(0, 4.45, 9.1, 9.3, SHADE); r(0, 4.45, 21.7, 22.5, (236, 235, 223)); r(0, 4.45, 21.3, 21.7, (150, 146, 134)); bal(22.8, 24.2)
    o = 24.5; order(o, o + 5.); win(o + .7, o + 4.5, 6, False); r(0, 4.45, o + 5.3, o + 6.2, (236, 235, 223)); r(0, 4.45, o + 5., o + 5.3, (150, 146, 134)); bal(o + 6.5, o + 8.2)
    a = np.asarray(im, float); a *= (1 + .035 * noise(2048, ((3, 1), (30, 1)), 3)[:, :512])[..., None]; save('front', a)
def windows():
    im = Image.new('RGB', (768, 512), DARK); d = ImageDraw.Draw(im)
    for i, ny in enumerate((6, 6, 3)): pane(d, i * 256 + 2, 2, i * 256 + 253, 509, ny, 1.9)
    save('window', np.asarray(im, float))
def grass(n=1024, seed=5):      # mown lawn, 3 m: short blades in several greens over a dark ground, only a little patchy
    r = np.random.default_rng(seed); im = Image.new('RGB', (n, n), (58, 74, 32)); d = ImageDraw.Draw(im)
    for x, y, a, l, k, t in zip(*(r.uniform(0, n, (2, 60000))), r.uniform(0, 6.283, 60000), r.uniform(5, 13, 60000), r.uniform(.7, 1.2, 60000), r.random(60000)):
        c = (150, 146, 84) if t < .05 else (112, 134, 56) if t < .4 else (88, 114, 44) if t < .8 else (72, 98, 40); q = (l * np.cos(a), l * np.sin(a))
        for ox in ([0] if 14 < x < n - 14 else [-n, 0, n]):
            for oy in ([0] if 14 < y < n - 14 else [-n, 0, n]): d.line((x + ox, y + oy, x + ox + q[0], y + oy + q[1]), fill=tuple(int(v * k) for v in c), width=2)
    a = np.asarray(im, float) * (1 + .05 * noise(n, ((60, 1), (18, .6)), 8))[..., None]; save('grass', a)
def hedge():      # the kit's clipped hedge in the light yellow green of photo 48
    a = np.asarray(Image.open(T.parents[1] / 'trees_lamps/tex/hedge_c.webp').convert('RGB'), float); save('hedge', a * [1.55, 1.22, 1.05])
if __name__ == '__main__':
    T.mkdir(exist_ok=True); n = 512; front(); windows()
    save('earth', flat((222, 192, 158), .035 * noise(n, ((1, 1), (12, .8), (60, .8)), 1))); grass(); hedge()
    x, y = np.meshgrid(np.arange(n), np.arange(n)); row = (y % 64) / 64; col = np.abs((x % 32) / 16 - 1); save('tile', flat((158, 88, 66), .09 * noise(n, ((3, 1), (25, 1)), 6), .22 * (col - .5), -.25 * (row > .9)))
