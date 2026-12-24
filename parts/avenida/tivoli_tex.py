# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture maps of the Teatro Tivoli, painted with numpy and pillow (nothing taken from photos).
uv run -q --with numpy --with pillow python parts/avenida/tivoli_tex.py        writes tex/tivoli_*.webp"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TEX = pathlib.Path(__file__).resolve().parent / 'tex'; R = np.random.default_rng(1924); F = '/System/Library/Fonts/Supplemental/'
def fbm(h, w, beta=1.6, lo=0, stretch=1.):
    """Tileable cloud noise, mean 0, std 1; stretch > 1 draws it out downwards."""
    fy, fx = np.fft.fftfreq(h)[:, None] * h * stretch, np.fft.rfftfreq(w)[None] * w; f = np.hypot(fy, fx); amp = np.where(f > max(lo, .5), 1 / np.maximum(f, 1) ** beta, 0)
    a = np.fft.irfft2(amp * np.exp(1j * R.uniform(0, math.tau, amp.shape)), (h, w)); return (a / a.std()).astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(a, name, q=86): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(TEX / f'tivoli_{name}.webp', quality=q, alpha_quality=55, method=6, exact=True)
def nor(h, size):
    k = h.shape[0] / size / 2; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k      # row 0 is the top here
    n = np.stack([-gx, -gy, np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def wall():
    """Painted render, nearly white, tinted by the vertex colours: slow clouds, faint runs, trowel marks, a few hairlines. 5 m a sheet."""
    n = 1024; a, b, c, s, t = fbm(n, n, 1.9), fbm(n, n, 1.2, 8), fbm(n, n, .5, 90), fbm(n, n, 1.3, 3, 16), fbm(n, n, 1.3, 14, 10)
    v = .925 + .016 * a + .014 * b + .012 * c + .014 * s - .030 * smooth(.9, 2.6, t + .4 * a); hair = np.abs(fbm(n, n, 1.7, 2)); v -= .05 * smooth(.012, .0, hair) * smooth(.6, 1.6, fbm(n, n, 1.6, 2)); w = smooth(.6, 2.4, s + .5 * b)
    col = np.stack([v, v * (1 - .008 * w), v * (1 - .030 * w - .008 * a)], 2); save(col, 'wall_c', 84); save(nor(.00035 * b + .00008 * c + .00014 * fbm(n, n, .9, 25), 5.), 'wall_n', 50); r = np.clip(.80 + .035 * a + .04 * c - .05 * smooth(1, 2.5, t), 0, 1); save(np.stack([np.ones_like(r), r, np.zeros_like(r)], 2)[::2, ::2], 'wall_r', 60)
def lead():
    """Dark sheet metal of the dome, 3 m a sheet: water marks, dust in the lower corners, uneven shine."""
    n = 512; a, s, c = fbm(n, n, 1.7), fbm(n, n, 1.3, 3, 7), fbm(n, n, .6, 60); v = .88 + .025 * a + .025 * s + .01 * c; dust = smooth(.7, 2.3, s + .6 * a)[..., None]
    save(np.stack([v, v, v], 2) * (1 - dust * .06) + dust * np.array([.16, .15, .13]), 'lead_c', 80); r = np.clip(.42 + .02 * a + .03 * s + .10 * dust[..., 0], .2, .9); save(np.stack([np.ones_like(r), r, np.zeros_like(r)], 2), 'lead_r', 60); save(nor(.005 * a + .001 * s, 3.), 'lead_n', 50)
def runs():
    """Eight strips of rain dirt with alpha, dense at the top."""
    h, w = 512, 1024; al = np.zeros((h, w), np.float32); y = np.linspace(0, 1, h)[:, None]; k = w // 8
    for i in range(8):
        x = np.linspace(-1, 1, k)[None]; ln = np.interp(x[0], np.linspace(-1, 1, 14), R.uniform(.25, 1., 14))[None]; f = np.interp(x[0], np.linspace(-1, 1, 40), R.uniform(0, 1, 40) ** 1.2)[None]
        al[:, i * k:(i + 1) * k] = (.5 + .5 * f) * np.clip(1 - y / ln, 0, 1) ** 1.3 * smooth(1, .72, np.abs(x)) * smooth(0, .015, y)
    al *= np.clip(1 + .30 * fbm(h, w, 1.2, 5) + .18 * fbm(h, w, .6, 60), 0, 2); c = np.ones((h, w, 1)) * np.array([.23, .215, .185]); save(np.dstack([c, np.clip(al * .22, 0, .4)]), 'runs_c', 60)
def prints():
    """Two invented posters, the blue banner of the house, the black one of the restaurant and the dark face of a screen. 1024 x 1024."""
    im = Image.new('RGB', (1024, 1024), (16, 17, 20)); d = ImageDraw.Draw(im); f = lambda n, s: ImageFont.truetype(F + n, s); mid = lambda x, y, t, ft, c: d.text((x - d.textlength(t, ft) / 2, y), t, c, ft)
    for y in range(660): d.line([(8, y + 8), (376, y + 8)], (int(120 - .10 * y), int(16 + .01 * y), int(22 + .03 * y)))                # poster 1, x 0 to 384
    for i in range(7): d.arc((84 - i * 11, 190 - i * 8, 300 + i * 11, 420 + i * 8), 200, 340, (222, 190 - 12 * i, 150 - 14 * i), 3)
    d.ellipse((152, 210, 232, 290), fill=(236, 214, 176)); d.polygon([(192, 292), (120, 470), (264, 470)], fill=(236, 214, 176))
    mid(192, 40, 'TEMPORADA', f('Georgia Bold.ttf', 44), (244, 232, 214)); mid(192, 92, 'DE OUTONO', f('Georgia.ttf', 34), (244, 232, 214)); mid(192, 500, 'O Jardim', f('Georgia Italic.ttf', 58), (250, 240, 225)); mid(192, 562, 'das Horas', f('Georgia Italic.ttf', 58), (250, 240, 225)); mid(192, 640, '6 a 23 de outubro', f('Arial.ttf', 24), (240, 225, 200))
    d.rectangle((392, 8, 760, 668), fill=(20, 24, 46)); d.ellipse((440, 130, 712, 402), fill=(214, 162, 64)); d.ellipse((490, 110, 762, 382), fill=(20, 24, 46)); d.rectangle((760, 0, 1024, 700), fill=(16, 17, 20))
    for i in range(60): x, y = R.integers(400, 750), R.integers(20, 460); d.point((int(x), int(y)), (230, 230, 240))
    mid(576, 430, 'NOITE', f('Arial Black.ttf', 74), (240, 238, 230)); mid(576, 520, 'DE FADO', f('Arial Black.ttf', 56), (214, 162, 64)); mid(576, 604, '4 e 5 de novembro, 21h30', f('Arial.ttf', 24), (230, 230, 230))
    b = Image.new('RGB', (680, 176), (126, 148, 174)); e = ImageDraw.Draw(b); e.text((666, 90), 'TIVOLI', (14, 36, 92), f('Arial Narrow Bold.ttf', 196), anchor='rm')      # reads downwards
    for i in range(6): e.line([(22 + i * 14, 136 - i * 3), (22 + i * 14, 54 + abs(i - 2.5) * 9)], (14, 36, 92), 7)
    e.line([(14, 144), (104, 144)], (14, 36, 92), 9); im.paste(b.rotate(-90, expand=True), (760, 8))
    k = Image.new('RGB', (680, 176 // 2), (14, 14, 15)); g = ImageDraw.Draw(k); g.text((330, 34), 'JNcQUOI', (225, 222, 214), f('Times New Roman.ttf', 34), anchor='mm'); g.text((330, 62), 'AVENIDA', (190, 186, 176), f('Times New Roman.ttf', 14), anchor='mm'); im.paste(k.rotate(90, expand=True), (936, 8))          # reads upwards
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255; a *= (1 + .03 * fbm(1024, 1024, 1.4, 3))[..., None]; save(a, 'print_c', 84)
if __name__ == '__main__': wall(); lead(); runs(); prints(); print({p.name: p.stat().st_size // 1024 for p in TEX.glob('tivoli_*')}, 'kB')
