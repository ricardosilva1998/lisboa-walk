# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paint and aluminium textures (copied from parts/signs/tex.py). uv run --with numpy --with pillow python parts/street/tex.py"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = pathlib.Path(__file__).resolve().parent / 'tex'; T.mkdir(exist_ok=True)
S = '/System/Library/Fonts/Supplemental/'
def noise(shape, seed, wl, stretch=1.0, band=.9):
    """Tileable noise, unit variance. wl: wavelength in pixels; stretch > 1 draws it out along the height"""
    h, w = shape; r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    f = np.hypot(fx, fy * stretch) * wl; amp = np.exp(-(np.log(np.maximum(f, 1e-6)) / band) ** 2); amp[0, 0] = 0
    n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * amp, s=(h, w)); return n / n.std()
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def normal(h, px):
    """height in metres, px in metres; OpenGL (+Y up)"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * px)
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def save(name, a, q):
    im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im.save(T / f'{name}.webp', quality=q, method=5)
    print(name, im.size, (T / f'{name}.webp').stat().st_size // 1024, 'KB')
def wrapped(shape, draw):
    """Draws once per neighbour so strokes tile"""
    h, w = shape; im = Image.new('L', (w * 3, h * 3)); draw(ImageDraw.Draw(im), w, h); a = np.asarray(im, float) / 255
    return a.reshape(3, h, 3, w).max((0, 2))

# ---------- paint: shared wear, one base colour map per paint
SH = (2048, 1024); r = np.random.default_rng(7)
low, mid, fine, grit = noise(SH, 1, 420), noise(SH, 2, 70), noise(SH, 3, 9), noise(SH, 4, 2.6, band=.5)
runs = noise(SH, 5, 26, 14); blot = noise(SH, 6, 30)
chip = sm(2.25, 2.4, .72 * noise(SH, 8, 13) + .55 * blot + .35 * low); chip_edge = sm(1.95, 2.3, .72 * noise(SH, 8, 13) + .55 * blot + .35 * low) - chip
def scratches(d, w, h):
    for _ in range(95):
        x, y, a, l = r.uniform(w, 2 * w), r.uniform(h, 2 * h), r.normal(math.pi / 2, .9), r.gamma(1.6, 22); c = r.normal(0, .25)
        p = [(x + l * t * math.cos(a + c * t), y + l * t * math.sin(a + c * t)) for t in np.linspace(0, 1, 6)]
        d.line(p, fill=int(r.uniform(60, 220)), width=int(r.choice([1, 1, 1, 2])))
scr = np.asarray(Image.fromarray((wrapped(SH, scratches) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.5)), float) / 255
grime = sm(.4, 2.6, runs + .5 * low) * .55 + sm(.6, 2.4, blot * .6 + mid * .7) * .25
def paint(name, rgb, fade, under, chips=1.0, dirt=(74, 66, 54)):
    """fade: colour the sun drives it to; under: primer or metal below the chips"""
    c, f, u, k = (np.array(v, float) / 255 for v in (rgb, fade, under, dirt)); k3 = lambda a: np.clip(a, 0, 1)[..., None]
    out = c + (f - c) * k3(.26 + .10 * low + .035 * mid); out = out * (1 + .018 * mid + .022 * fine + .02 * grit)[..., None]
    out = out + (k - out) * k3(grime * .34); out = out + (f * 1.08 - out) * k3(scr * .55)
    out = out * (1 - .35 * k3(chip_edge * chips)); m = k3(chip * chips); rust = np.array([96, 52, 28]) / 255 * (1 + .18 * fine)[..., None]
    save(name, out * (1 - m) + m * (u * .45 + rust * .55), 80)
def tiling():
    hgt = .00002 * noise(SH, 11, 7) + .000012 * grit - .00014 * chip - .00005 * scr
    save('paint_n', normal(hgt, .001), 86)
    ro = .40 + .05 * low + .05 * mid + .03 * grit + .30 * grime + .25 * chip + .18 * scr
    save('paint_orm', np.stack([np.ones(SH), np.clip(ro, .2, .95), np.zeros(SH)], -1), 78)
    save('gloss_orm', np.stack([np.ones(SH), np.clip(.20 + .03 * low + .02 * mid + .02 * grit + .30 * grime + .30 * chip + .20 * scr, .12, .95), np.zeros(SH)], -1)[::2, ::2], 78)      # fresh gloss of the green poles
    paint('p_light', (156, 158, 155), (172, 173, 169), (120, 116, 108), .8)
    paint('p_green', (28, 84, 45), (64, 116, 74), (150, 146, 138), .8)
    paint('p_dark', (39, 40, 42), (66, 67, 68), (120, 120, 120), .55, (92, 86, 76))
    q = (1024, 512)
    a, b, g = noise(q, 21, 160), noise(q, 22, 3, 30), noise(q, 23, 40)
    al = .60 + .03 * a + .03 * b + .02 * g; save('alu', np.stack([al, al * 1.005, al * 1.0], -1) * (1 - .07 * sm(.8, 2.6, g + .5 * a))[..., None], 78)
    save('alu_orm', np.stack([np.ones(q), np.clip(.42 + .06 * a + .07 * b + .05 * sm(.8, 2.6, g), .2, .9), np.full(q, .95)], -1), 74)

tiling()
