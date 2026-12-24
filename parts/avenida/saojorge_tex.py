# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the Cinema São Jorge, painted with numpy and pillow (nothing taken from photos).
uv run -q --with numpy --with pillow python parts/avenida/saojorge_tex.py        writes into tex/
  saojorge_print_c.webp      1024 x 1024: two invented film posters at x 0-500 and 512-1012, y 0-768; the small house plate at x 0-440, y 790-1010
  saojorge_plain_c.webp      1024 x 1024, tiles: clean painted wall and dressed stone, almost even; mean brightness .84, the colour comes from saojorge.py
  saojorge_marble_c.webp     1024 x 1024, tiles: pale pink-grey veined marble of the piers
  saojorge_glow_c.webp       256 x 256: the warm ring round a lit lamp, shape in the alpha"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/System/Library/Fonts/Supplemental/'; f = lambda n, s: ImageFont.truetype(F + n, s)
im = Image.new('RGB', (1024, 1024), (30, 30, 32)); d = ImageDraw.Draw(im); mid = lambda x, y, t, ft, c: d.text((x, y), t, c, ft, anchor='mm')
for y in range(768): k = y / 768; d.line([(0, y), (505, y)], (int(26 + 190 * k ** 1.6), int(44 + 84 * k ** 1.5), int(84 - 20 * k)))
d.ellipse((150, 270, 350, 470), fill=(244, 196, 96)); d.rectangle((0, 520, 505, 768), fill=(20, 26, 44))
for i, h in enumerate((60, 120, 84, 150, 40, 96, 132, 70, 110, 54)): d.rectangle((i * 51, 520 - h, i * 51 + 47, 540), fill=(20, 26, 44))
mid(250, 80, 'A CIDADE', f('Arial Black.ttf', 70), (246, 236, 214)); mid(250, 152, 'À TARDE', f('Arial Black.ttf', 70), (246, 236, 214)); mid(250, 600, 'um filme de Marta Reis', f('Arial.ttf', 30), (230, 222, 206)); mid(250, 690, 'ESTREIA 5 DE MAIO', f('Arial Bold.ttf', 34), (244, 196, 96))
d.rectangle((507, 0, 1024, 768), fill=(226, 218, 200))
for i in range(6): d.arc((562 + 30 * i, 220 + 30 * i, 962 - 30 * i, 620 - 30 * i), 0, 360, ((168, 40, 36), (30, 30, 32))[i % 2], 14)
mid(762, 90, 'CICLO', f('Futura.ttc', 84), (30, 30, 32)); mid(762, 170, 'PRIMAVERA', f('Futura.ttc', 60), (168, 40, 36)); mid(762, 690, '12 a 24 de abril, 21h30', f('Arial.ttf', 34), (30, 30, 32))
d.rectangle((0, 785, 445, 1015), fill=(206, 200, 186)); mid(222, 860, 'PATRIMÓNIO', f('Times New Roman.ttf', 56), (40, 38, 34)); mid(222, 940, 'MUNICIPAL', f('Times New Roman.ttf', 56), (40, 38, 34))
a = np.asarray(im.filter(ImageFilter.GaussianBlur(.6))); Image.fromarray(a).save(pathlib.Path(__file__).resolve().parent / 'tex/saojorge_print_c.webp', quality=84, method=6)

def noise(u, v, seed):
    """Tiling noise with waves up to u across and v down, mean 0, spread 1."""
    w = np.random.default_rng(seed).normal(size=(1024, 1024)); y, x = (np.fft.fftfreq(1024) * 1024 for _ in 'xy'); a = np.fft.ifft2(np.fft.fft2(w) * np.exp(-(x[None] / u) ** 2 - (y[:, None] / v) ** 2)).real; return (a - a.mean()) / a.std()
k = .84 * (1 + .018 * noise(260, 260, 1) + .012 * noise(60, 5, 2) + .008 * noise(5, 4, 3)); k *= .84 / k.mean(); c = np.stack([k, k * .998, k * .99], -1); c = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, 1) ** (1 / 2.4) - .055)
Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)).save(pathlib.Path(__file__).resolve().parent / 'tex/saojorge_plain_c.webp', quality=86, method=6)

# pale pink-grey marble of the piers (photos sj-06, sj-07): clouds and two sets of veins, tiles
def veins(seed, size, sharp):
    """Thin broken lines running up to the right; the integer shear keeps the tile."""
    w, q, fade = noise(9, 9, seed + 1), noise(9, 9, seed + 2), noise(6, 6, seed + 3); y, x = np.indices((1024, 1024)); v = noise(size, size, seed)[(2 * y + 2 * x + (30 * w).astype(int)) % 1024, (x + (30 * q).astype(int)) % 1024]; return np.exp(-(v / sharp) ** 2) * np.clip(.5 + .7 * fade, 0, 1)
m = np.array((172, 163, 157)) / 255 + (noise(14, 14, 11) * .019 + noise(90, 90, 12) * .016 + noise(400, 400, 13) * .012)[..., None]
for seed, size, sharp, col, k in ((21, 4, .08, (216, 206, 200), .80), (31, 6, .05, (126, 106, 104), .70), (41, 11, .14, (184, 166, 158), .35)):
    a = (veins(seed, size, sharp) * k)[..., None]; m = m * (1 - a) + np.array(col) / 255 * a
m = np.clip(m, 0, 1); Image.fromarray((m * 255 + .5).astype(np.uint8)).save(pathlib.Path(__file__).resolve().parent / 'tex/saojorge_marble_c.webp', quality=86, method=6)
print('marble mean, linear', (((m + .055) / 1.055) ** 2.4).mean((0, 1)).round(3))

# the warm ring a lit lamp throws on the ceiling: colour and, in the alpha, its shape
y, x = (np.indices((256, 256)) + .5) / 128 - 1; r = np.hypot(x, y)
a = np.clip(.8 * np.exp(-((r - .36) / .22) ** 2) + .30 * np.exp(-(r / .55) ** 2), 0, 1) * np.clip((1 - r) / .3, 0, 1)
Image.fromarray((np.dstack([np.full_like(r, 255), np.full_like(r, 196), np.full_like(r, 112), a * 255]) + .5).astype(np.uint8), 'RGBA').save(pathlib.Path(__file__).resolve().parent / 'tex/saojorge_glow_c.webp', quality=90, method=6)
