# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures shared by the houses lambertini.py, no65.py and no102.py, painted with numpy and pillow (nothing taken from photos): tex/houses_plain_c, houses_stone_c and _n, houses_rough_c and _n (all neutral, 2 x 2 m, repeat), houses_rail_c (cast iron, alpha = iron), houses_mosaic_c (Lambertini).
uv run -q --with numpy --with pillow python parts/avenida/houses_tex.py"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
N = 1024; T = pathlib.Path(__file__).resolve().parent / 'tex'; R = np.random.default_rng(166); fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij'); Y, X = np.mgrid[:N, :N]
def noise(lo, hi, p=1.6, ax=1., ay=1.):
    """Noise that repeats at the edges, mean 0, spread 1."""
    f = np.hypot(fx / ax, fy / ay); k = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1e-3) ** p, 0); a = np.fft.ifft2(np.fft.fft2(R.normal(size=(N, N))) * k).real; return (a - a.mean()) / a.std()
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def save(name, a, q=84): f = T / f'houses_{name}_c.webp'; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f, quality=q, method=6, exact=True); print(f.name, f.stat().st_size // 1024, 'kB')
def grey(name, k, warm):
    k = k / k.mean() * .84; assert k.max() < 1.2; a = np.stack([k * (1 + .012 * warm), k, k * (1 - .02 * warm)], -1); print(name, 'mean', a.mean((0, 1)).round(3), 'seam', round(float(np.abs(a[0] - a[-1]).mean() / np.abs(a[1] - a[0]).mean()), 2)); save(name, srgb(a))

# ---- painted plaster: faint clouds, rain streaks, roller grain; weathered limestone: grey clouds, pits, bedding
grey('plain', 1 + .035 * noise(1, 10) + .020 * noise(2, 60, 1.2, 1.6, .16) + .014 * noise(120, 500, .3), noise(1, 14))
pit = np.clip(noise(40, 300, .8) - 1.9, 0, 1); high = .5 * noise(6, 90, 1.3) + .35 * noise(90, 500, .4) - 3 * pit; dx, dy = (np.roll(high, -1, k) - np.roll(high, 1, k) for k in (1, 0)); n = np.stack([-dx * .10, dy * .10, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).resize((512, 512), Image.LANCZOS).save(T / 'houses_stone_n.webp', quality=74, method=6)
grey('stone', 1 + .055 * noise(1, 14, 1.3) + .045 * noise(3, 120, 1.2, .35, 1.) + .020 * noise(100, 500, .3) - .30 * pit - .05 * np.clip(noise(3, 30) - .8, 0, 2), noise(1, 14))

high = 1.1 * noise(12, 60, .6) + .8 * noise(60, 260, .5); dx, dy = (np.roll(high, -1, k) - np.roll(high, 1, k) for k in (1, 0)); n = np.stack([-dx * .42, dy * .42, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).resize((512, 512), Image.LANCZOS).save(T / 'houses_rough_n.webp', quality=76, method=6)
grey('rough', 1 + .05 * noise(1, 14) + np.clip(.045 * high, -.22, .08), noise(1, 14))      # pick-dressed stone

# ---- cast iron, drawn in metres, z up; each pattern 1.8 x .9 m and repeating sideways
UP = 2; al = np.zeros((N, N))
class Pen:
    def __init__(s): s.im = Image.new('L', (N * UP, N * UP // 2)); s.d = ImageDraw.Draw(s.im); s.k = N * UP / 1.8
    def line(s, P, r):
        for d in (-1.8, 0, 1.8):
            Q = [((x + d) * s.k, N * UP // 2 - z * (N * UP // 2) / .9) for x, z in P]; q = r * s.k; s.d.line(Q, fill=255, width=max(1, round(2 * q))); [s.d.ellipse([x - q, y - q, x + q, y + q], fill=255) for x, y in Q]
    def arc(s, x, z, r, a, b, w, n=14): s.line([(x + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(math.radians(a), math.radians(b), n)], w)
def ends(p): p.line([(0, .012), (1.8, .012)], .012); p.line([(0, .885), (1.8, .885)], .012)
def yellow(p):
    """Photo sx-07: scrolls and buds below, turned stems with thorny feet, arches with buds between them, balls under the handrail."""
    ends(p); P = .12; p.line([(0, .40), (1.8, .40)], .006); p.line([(0, .72), (1.8, .72)], .007)
    for i in range(15):
        x = P * (i + .5); p.line([(x, .40), (x, .88)], .0075); p.line([(x, .44), (x, .62)], .011)
        for z, r in ((.80, .024), (.62, .017), (.47, .017), (.74, .013)): p.line([(x, z), (x, z + .001)], r)
        for s in (-1, 1): p.line([(x, .43), (x + s * .035, .49)], .006); p.line([(x, .40), (x + s * .033, .435)], .006); p.arc(x + s * P / 2, .60, P / 2 - .005, 90, 90 + s * 90, .0065); p.arc(x + s * .030, .27, .036, 90 - s * 90, 90 + s * 150, .0065); p.arc(x + s * .030, .13, .034, -90 + s * 100, -90 - s * 140, .0065); p.line([(x + s * .024, .13), (x + s * .024, .131)], .012)
        h = x + P / 2; p.line([(h, .655), (h, .69)], .013); p.line([(h, .40), (h, .34)], .012); p.line([(h, .02), (h, .10)], .012); p.arc(h, .20, .05, 0, 360, .006, 20); p.line([(x, .02), (x, .30)], .006)
def red(p):
    """Photo pr-04: turned balusters, a frieze of small rings above, buds along the foot."""
    ends(p); P = .12; p.line([(0, .66), (1.8, .66)], .006); p.line([(0, .10), (1.8, .10)], .005)
    for i in range(15):
        x = P * (i + .5); p.line([(x, .02), (x, .70)], .011); [p.line([(x, a), (x, b)], r) for a, b, r in ((.14, .24, .017), (.30, .31, .021), (.36, .47, .016), (.55, .56, .020), (.62, .63, .020))]
        for s in (-1, 1): p.arc(x + s * .030, .735, .026, 0, 360, .0065, 16); p.arc(x + s * .030, .825, .026, 0, 360, .0065, 16); p.arc(x + s * P / 2, .60, P / 2, 90, 90 + s * 80, .006); p.arc(x + s * .03, .06, .028, 0, 180, .006)
        p.line([(x + P / 2, .55), (x + P / 2, .63)], .009)
out = np.zeros((N, N, 4)); out[..., :3] = .16
for row, f in enumerate((yellow, red)): p = Pen(); f(p); out[row * N // 2:(row + 1) * N // 2, :, 3] = np.asarray(p.im.resize((N, N // 2), Image.LANCZOS), float) / 255
save('rail', out, 88); print('iron share', out[:N // 2, :, 3].mean().round(2), out[N // 2:, :, 3].mean().round(2))

# ---- mosaics of the Lambertini house (photo la-01): two panels beside the arch, 1.05 x 1.25 m each (512 x 610), frieze under the cornice (1024 x 256 for 4.4 x 1.1 m)
im = Image.new('RGB', (N, N), (196, 158, 74)); d = ImageDraw.Draw(im); font = lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', n)
GOLD, DARK, BLUE, RED, GREEN, PALE = (203, 166, 78), (52, 50, 44), (92, 122, 168), (150, 74, 54), (92, 104, 58), (186, 182, 176)
def leaf(x, y, a, r, c): d.polygon([(x + r * 1.6 * math.cos(a + t) * k, y + r * 1.6 * math.sin(a + t) * k) for t, k in ((0, 1), (.55, .5), (math.pi - .55, .5), (math.pi, 1), (math.pi + .55, .5), (-.55, .5))], fill=c)
def twig(P, c, r, step, fruit=None):
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; d.line([tuple(q) for q in P], fill=GREEN, width=3)
    for i, t in enumerate(np.arange(0, s[-1], step)):
        x, y = (np.interp(t, s, P[:, j]) for j in (0, 1)); a = R.uniform(0, math.tau); leaf(x + r * math.cos(a), y + r * math.sin(a), a, r, c)
        if fruit and i % 4 == 0: x, y = x + R.uniform(-2, 2) * r, y + R.uniform(-1, 1) * r; d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=fruit)
def panel(x0, words, m):
    X_ = lambda x: x0 + (x if not m else 512 - x); box = lambda a, b, c, e, **k: d.rectangle([min(X_(a), X_(c)), b, max(X_(a), X_(c)), e], **k)
    box(0, 0, 512, 610, fill=GOLD); box(0, 0, 512, 84, fill=DARK); box(0, 0, 84, 330, fill=DARK); box(6, 330, 88, 604, fill=(176, 120, 84)); box(96, 96, 506, 604, outline=RED, width=5)
    twig([(X_(x), 42 + 20 * math.sin(x / 26)) for x in range(8, 512, 8)], (150, 148, 96), 15, 11); twig([(X_(42 + 20 * math.sin(y / 26)), y) for y in range(84, 322, 8)], (150, 148, 96), 15, 11)
    d.ellipse([X_(47) - 32, 470, X_(47) + 32, 560], fill=RED); box(37, 556, 57, 596, fill=RED); box(22, 440, 72, 474, fill=RED); twig([(X_(47), y) for y in range(345, 440, 6)], GREEN, 12, 10, (196, 92, 40))
    twig([(X_(290 + 90 * math.sin(t)), 596 - 28 * t) for t in np.linspace(0, 8, 40)], GREEN, 15, 13, (206, 120, 44)); twig([(X_(290 - 90 * math.sin(t)), 596 - 28 * t) for t in np.linspace(0, 8, 40)], GREEN, 15, 13, (206, 120, 44))
    d.line([(X_(290 + 26 * math.sin(t * 1.5)), 590 - 27 * t) for t in np.linspace(0, 8, 40)], fill=BLUE, width=20, joint='curve'); [d.ellipse([X_(290 + s * 38) - 34, 128, X_(290 + s * 38) + 34, 176], outline=BLUE, width=11) for s in (-1, 1)]; d.line([(X_(290), 160), (X_(290), 240)], fill=BLUE, width=14)
    box(185, 232, 395, 356, fill=PALE); box(185, 232, 395, 356, outline=(128, 128, 140), width=6); [d.text((X_(290), 266 + 50 * i), w, fill=(88, 64, 60), font=font(38), anchor='mm') for i, w in enumerate(words)]
panel(0, ('DOMVS', 'QVIETA'), False); panel(512, ('FACVLTA', 'CERTA'), True)
d.rectangle([0, 640, N, 900], fill=GOLD); [twig([(x, 770 + s * 62 * math.sin(x / 40)) for x in range(0, N, 8)], (128, 118, 62), 14, 13, (190, 110, 52)) for s in (-1, 1)]; [d.rectangle([0, y, N, y + 7], fill=RED) for y in (646, 886)]
a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), float) / 255; t = 5; b = a[t // 2::t, t // 2::t][(Y // t).clip(0, a[t // 2::t].shape[0] - 1), (X // t).clip(0, a[:, t // 2::t].shape[1] - 1)]; v = R.uniform(.86, 1.10, (N // t + 1, N // t + 1))[Y // t, X // t]; g = np.where((X % t == 0) | (Y % t == 0), .80, 1.)
save('mosaic', b * (v * g)[..., None])
