# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paving pictures from the ones this project already made (Rossio's square and road), in this street's colours: 10 s. uv run -q --with numpy --with pillow python parts/carmo_streets/tex.py -> tex/*.webp"""
import pathlib
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[2]; OUT = ROOT / 'parts/carmo_streets/tex'; OUT.mkdir(exist_ok=True); SQ, RD = ROOT / 'parts/calcada_square/tex', ROOT / 'parts/road/tex'
rd = lambda p: Image.open(p).convert('RGB'); w = lambda x, n, q=82: Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(OUT / f'{n}.webp', quality=q, method=4)
warm = lambda im, yes: Image.fromarray(np.clip(np.asarray(im, np.float32) * (1.07, 1.0, .91), 0, 255).astype(np.uint8)) if yes else im      # in the photos the stones are greyer and warmer than Rossio's pictures
fit = lambda im, n: im if im.size[0] <= n else im.resize((n, n * im.size[1] // im.size[0]), Image.LANCZOS)
c = np.asarray(fit(rd(SQ / 'field_color.webp'), 2048), np.float32) / 255; g = c.mean(-1, keepdims=True); m = g.mean(); joint = np.clip((m * .80 - g) / (m * .3), 0, 1); s = (g / m - 1) * 1.1 + 1
lin, srgb = (lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)), (lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.clip(a, 0, 1) ** (1 / 2.4) - .055))
q = lin(c); l = q @ np.array((.2126, .7152, .0722), 'f4'); l = l[..., None]; hue = (q / l) ** 1.6; hue /= hue.mean((0, 1)); sand = np.clip((.33 - l) / .16, 0, 1) ** .8; stone_ = .70 * np.clip(l / .50, 0, 1.22) ** .75
w(srgb(stone_ * hue * (1.12, 1.0, .745) * (1 - sand) + .25 * (.75 + 1.2 * l) * np.array((1.12, 1.0, .77)) * sand), 'light_color', 80)      # cream limestone with sand in the joints (25, 63): near-black joints added up to dark gravel at eye height (REVIEW2, 2)
w(np.array((.20, .205, .22)) * s * (1 - joint) + np.array((.33, .315, .285)) * joint, 'dark_color')      # basalt: the same stones, dark, with sand in the joints
fit(rd(SQ / 'field_normal.webp'), 2048).save(OUT / 'light_normal.webp', quality=82); fit(rd(SQ / 'field_rough.webp'), 2048).save(OUT / 'light_orm.webp', quality=80)
for k, o in (('base', 'color'), ('normal', 'normal'), ('orm', 'orm')):      # the road tile without its gutter rows: the lower 27 of 36 rows, 7.5 x 2.81 m
    im = rd(RD / f'sett_{k}.webp'); W, H = im.size; warm(im.crop((0, H // 4, W, H)).resize((2048, 1024), Image.LANCZOS), k == 'base').save(OUT / f'sett_{o}.webp', quality=84)
for k, o in (('color', 'color'), ('normal', 'normal'), ('rough', 'orm')): warm(fit(rd(SQ / f'kerb_{k}.webp'), 1024), k == 'color').save(OUT / f'kerb_{o}.webp', quality=82)
print({p.name: (Image.open(p).size, p.stat().st_size // 1000) for p in sorted(OUT.glob('*.webp'))})

# ---------- stone and plaster of the arcade: painted from noise, no photo. Streaks run down, so v must be the height
rng = np.random.default_rng(5); N = 2048; fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)
def noise(sx, sy, seed=0):      # soft patches sx by sy pixels, mean 0, spread 1, closes at the edges
    r = np.random.default_rng(seed); f = np.fft.fft2(r.normal(size=(N, N))) * np.exp(-((fx * sx / N) ** 2 + (fy * sy / N) ** 2) * 5); v = np.fft.ifft2(f).real; return ((v - v.mean()) / v.std())[..., None].astype(np.float32)
def normals(h, k): h = h[..., 0]; dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, 1, 0) - np.roll(h, -1, 0); n = np.stack([-dx * k, -dy * k, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
up = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
half = lambda x, n: np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS), np.float32) / 255
def stone():      # Lioz: pinkish white, cloudy, thin veins; grey runs of rain dirt, pits
    base = np.array((.80, .755, .70)) + noise(260, 260, 1) * np.array((.018, .013, .012)) + noise(60, 45, 2) * np.array((.018, .010, .004)) + noise(5, 5, 3) * .014 + noise(1.6, 1.6, 4) * .016; vein = np.exp(-(noise(120, 90, 5) / .035) ** 2); base = base - vein * np.array((.05, .06, .065)) * up(noise(90, 90, 6), .2, 1.4)
    run = up(noise(26, 420, 7) + .8 * noise(70, 800, 8), .3, 3.2); film = up(noise(150, 260, 9), -.2, 2.2); pit = up(noise(3.2, 3.2, 10), 2.55, 3.3)
    c = base * (1 - .17 * run * np.array((.92, 1, 1.08))) * (1 - .10 * film) * (1 - .45 * pit); h = noise(5, 5, 3) * .35 + noise(1.6, 1.6, 4) * .5 + noise(40, 40, 11) * 1.2 - pit * 5; return c, h
def plaster():
    c = np.array((.80, .715, .52)) + noise(300, 300, 21) * .018 + noise(4, 4, 23) * .014; run = up(noise(34, 520, 24) + .8 * noise(60, 700, 25), .7, 2.8); c = c * (1 - .15 * run * np.array((.9, 1, 1.15))) * (1 - .05 * up(noise(120, 90, 26), .3, 2.6)); return c, noise(6, 6, 27) * .5 + noise(2, 2, 28) * .5 + noise(70, 70, 29) * 2.
for n, (c, h), k in (('stone', stone(), .10), ('plaster', plaster(), .13)): w(c if n == 'stone' else half(c, 1024), n + '_color', 86); w(half(normals(h, k), 1024), n + '_normal', 84)
# ---------- leaded glass of the jeweller's: green leaves on yellow, lead lines (88, 89)
from PIL import ImageDraw
W, H, k = 1024, 256, 2; im = Image.new('RGB', (W * k, H * k), (196, 150, 42)); d = ImageDraw.Draw(im); r = np.random.default_rng(3); lead = (22, 20, 16)
for i in range(16): x = i * W * k / 16; d.rectangle([x, 0, x + W * k / 16, H * k], fill=tuple(int(v) for v in np.array((205, 160, 52)) * r.uniform(.78, 1.12)))
def leaf(x, y, a, ln, wd, col):
    t = np.linspace(0, 1, 14); s = wd * np.sin(np.pi * t ** .8); q = [(ln * u, v) for u, v in zip(t, s)] + [(ln * u, -v) for u, v in zip(t[::-1], s[::-1])]; q = [((x + math.cos(a) * u - math.sin(a) * v) * k, (y + math.sin(a) * u + math.cos(a) * v) * k) for u, v in q]; d.polygon(q, fill=col); d.line(q + q[:1], fill=lead, width=5 * k, joint='curve'); d.line([q[0], q[14]], fill=lead, width=3 * k)
import math
for i in range(-1, 9):
    for e in (-1, 1): leaf(i * 128, 128 + e * 6, e * .62, 150, 27, tuple(int(v) for v in np.array((74, 122, 44)) * r.uniform(.7, 1.25)))
    leaf(i * 128 + 18, 128, 0, 104, 15, tuple(int(v) for v in np.array((120, 52, 44)) * r.uniform(.8, 1.2)))
for y in (4, H - 4): d.line([0, y * k, W * k, y * k], fill=lead, width=9 * k)
im.resize((W, H), Image.LANCZOS).save(OUT / 'leaded.webp', quality=86)
print({p.name: (Image.open(p).size, p.stat().st_size // 1000) for p in sorted(OUT.glob('*.webp'))})
