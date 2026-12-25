# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two paving pictures of Senhora do Monte, small stones from parts/alcantara/tex/paving: dark bands with white squares at the crossings (photos 298, 301) and pale stones with dark bands (photos 307, 369). uv run --with pillow --with numpy python parts/monte/tex.py"""
import pathlib
import numpy as np
from PIL import Image, ImageFilter
D = pathlib.Path(__file__).resolve().parent / 'tex'; S = D.parents[1] / 'alcantara/tex'; N = 1024
base = np.asarray(Image.open(S / 'paving_b.webp').convert('RGB').resize((N, N)), float); grain = base / np.asarray(Image.fromarray(base.astype('u1')).filter(ImageFilter.GaussianBlur(24)), float)      # only the stones, without their own colour
stones = np.asarray(Image.fromarray((np.random.default_rng(5).random((160, 160)) * 255).astype('u1')).resize((N, N), 0), float) / 255 - .5      # edges run along whole stones, not ruler straight
y, x = np.mgrid[0:N, 0:N] / N; j = np.asarray(Image.fromarray(((stones + .5) * 255).astype('u1')), float) / 255 - .5
def save(name, tone): out = np.clip(tone * grain ** 1.15 * (1 + .16 * stones)[..., None], 0, 255).astype('u1'); Image.fromarray(out).save(D / f'{name}_b.webp', quality=76); Image.open(S / 'paving_n.webp').save(D / f'{name}_n.webp', quality=88)
white, grey, black = np.array([188, 183, 172.]), np.array([128, 126, 121.]), np.array([62, 61, 61.])
brown = np.array([126, 110, 102.]); q = lambda t: (t + stones * .03) % 1 < .32; a, b = q(5 * x - y), q(x + 5 * y); save('diamond', np.where((a & b)[..., None], white, np.where((a | b)[..., None], black, brown)))      # dark bands 35 cm wide every 1.1 m, white squares where they cross, brown stones between, along the chapel (photos 298, 301): 5.1 turns over 5.6 m, set at 11.3 degrees so that it repeats
u, v = x * 2 + j * .02, y * 2 + j * .02; q = lambda t, w: np.abs((t + .5) % 1 - .5) < w; band = q(u + v, .035) | q(u - v, .035); save('bands', np.where(band[..., None], black * 1.1, white * .97))
# trodden earth under the pines, photo 369: the soil of trees_lamps (has fallen needles), lighter and sandier
L = S.parents[1] / 'trees_lamps/tex'; e = np.asarray(Image.open(L / 'soil.webp').convert('RGB').resize((768, 768)), float); m = e.mean((0, 1)); wide = np.asarray(Image.fromarray(e.astype('u1')).filter(ImageFilter.GaussianBlur(40)), float); Image.fromarray(np.clip((e - wide) * 1.5 + (wide - m) * .5 + (139, 116, 88), 0, 255).astype('u1')).save(D / 'gravel_b.webp', quality=72); Image.open(L / 'soil_n.webp').convert('RGB').resize((512, 512)).save(D / 'gravel_n.webp', quality=72)
# tile picture on the stone table (photos 310, 370): an own drawing, not the real one: sky of plain tiles, river, hill, hundreds of small houses in blues, grid of tiles
r = np.random.default_rng(12); W, H = 1024, 384; from PIL import ImageDraw
i = Image.new('RGB', (W, H), (196, 192, 180)); d = ImageDraw.Draw(i); d.polygon([(0, 150), (180, 118), (420, 140), (700, 122), (W, 150), (W, H), (0, H)], fill=(58, 74, 88)); d.polygon([(330, 146), (W, 140), (W, 158), (360, 160)], fill=(150, 176, 184)); blues = [(38, 52, 68), (70, 98, 116), (104, 142, 152), (156, 170, 168), (188, 186, 174), (52, 84, 104)]
for y in range(150, 350, 7):
    k = (y - 120) / 230
    for x in range(-10, W, max(6, int(20 * k))): a, b = x + r.integers(-4, 5), y + r.integers(-4, 5); w, h = int(6 + 22 * k * r.uniform(.6, 1.3)), int(5 + 18 * k * r.uniform(.6, 1.4)); d.rectangle([a, b, a + w, b + h], fill=blues[r.integers(len(blues))]); d.polygon([(a, b), (a + w // 2, b - int(6 * k) - 1), (a + w, b)], fill=(34, 44, 58)); w > 12 and [d.rectangle([a + q, b + 4, a + q + 2, b + 8], fill=(24, 32, 44)) for q in range(3, w - 2, 6)]
d.rectangle([0, 352, W, H], fill=(30, 40, 52))
for x in range(0, W, 48): d.line([(x, 0), (x, H)], fill=(120, 122, 118))
for y in range(0, H, 48): d.line([(0, y), (W, y)], fill=(120, 122, 118))
i.save(D / 'panel_b.webp', quality=88)
