# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paving pictures from the ones this project already made (square and road): 8 s. uv run -q --with numpy --with scipy --with pillow python parts/chiado/tex.py -> tex/{light,sett,kerb}_{color,normal,orm}.webp and dark_color.webp"""
import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
ROOT = pathlib.Path(__file__).resolve().parents[2]; OUT = ROOT / 'parts/chiado/tex'; OUT.mkdir(exist_ok=True); SQ, RD = ROOT / 'parts/calcada_square/tex', ROOT / 'parts/road/tex'
rd = lambda p: Image.open(p).convert('RGB'); a = lambda im: np.asarray(im, np.float32) / 255; w = lambda x, n, q=82: Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(OUT / f'{n}.webp', quality=q, method=4)
c = a(rd(SQ / 'field_color.webp')); g = c.mean(-1, keepdims=True); m = g.mean()
w(c * (1.05, 1.0, .92) * 1.04, 'light_color')                                        # Chiado's stone is a little warmer than Rossio's (photos 250, 253)
joint = np.clip((m * .80 - g) / (m * .3), 0, 1); s = (g / m - 1) * 1.1 + 1; w((np.array((.14, .147, .165)) * s) * (1 - joint) + np.array((.33, .315, .285)) * joint, 'dark_color')      # basalt: the same stones, dark, with sand in the joints
rd(SQ / 'field_normal.webp').save(OUT / 'light_normal.webp', quality=82); rd(SQ / 'field_rough.webp').save(OUT / 'light_orm.webp', quality=80)      # dark uses the same two
for k, o in (('base', 'color'), ('normal', 'normal'), ('orm', 'orm')):      # the road tile without its gutter rows: the lower 27 of 36 rows, 7.5 x 2.81 m
    im = rd(RD / f'sett_{k}.webp'); W, H = im.size; im = im.crop((0, H // 4, W, H)).resize((2048, 768), Image.LANCZOS)
    if k == 'base':      # some patches worn smooth by wheels and feet: joints filled, stones paler and glossier; and more difference from stone to stone
        z = np.random.default_rng(8).normal(size=(768, 2048)); worn = blur(z, 70, mode='wrap'); worn = np.clip((worn / worn.std() - .1) * .9, 0, 1)[..., None] ** 1.2
    x = a(im); flat = blur(x, (9, 9, 0), mode='wrap')
    if k == 'base': x = flat + (x - flat) * 1.12; x = x * (1 - .3 * worn) + flat * .3 * worn      # no paler: the tile repeats every 2.8 m and pale patches show it. The large pale places are in the corners (build.py tone)
    elif k == 'normal': x = x * (1 - .25 * worn) + np.array((.5, .5, 1.)) * .25 * worn
    else: x[..., 1:2] -= .04 * worn      # hardly glossier: against the sun the shine drew the repeating tile as pale dots
    w(x, f'sett_{o}', 84)
for k, o in (('color', 'color'), ('normal', 'normal'), ('rough', 'orm')): rd(SQ / f'kerb_{k}.webp').save(OUT / f'kerb_{o}.webp', quality=82)
# asphalt, 2.4 m: worn grey stones of 4 to 12 mm in black binder; rolled noise, so it repeats without a seam
r = np.random.default_rng(3); N = 1024; F = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]) * N; soft = lambda lo, hi: (lambda x: (x - x.mean()) / x.std())(np.fft.irfft2(np.fft.rfft2(r.normal(size=(N, N))) * np.exp(-(F / hi) ** 2) * (1 - np.exp(-(F / lo) ** 2)), (N, N)))
grain, blot = soft(120, 300), soft(2, 9); stone = np.clip((grain - .15) * 1.6, 0, 1); shade = r.uniform(.75, 1.25, (N // 4, N // 4)).repeat(4, 0).repeat(4, 1); v = .37 + stone * .13 * shade + blot * .010
w(v[..., None] * np.array((1.03, .99, .93)), 'asphalt_color'); h = stone * 1.1; gx, gy = np.roll(h, 1, 1) - np.roll(h, -1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); q = np.dstack([gx, gy, np.full_like(h, 1.6)]); w(q / np.linalg.norm(q, axis=-1, keepdims=True) * .5 + .5, 'asphalt_normal'); w(np.dstack([np.ones_like(h), .92 - .14 * stone, np.zeros_like(h)]), 'asphalt_orm')
# terrace wall of Camoes (photo 812): smooth pale limestone slabs, 60 cm courses, 2.4 m tile; joints of 6 mm, every slab its own tone, rain marks under the joints
r = np.random.default_rng(12); F = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]) * N; px = N / 2.4; tone, joint = np.ones((N, N, 3)), np.zeros((N, N)); cloud, fine = soft(2, 10), soft(60, 260)
for k in range(4):
    y0, y1 = k * N // 4, (k + 1) * N // 4; w_ = r.uniform(.7, 1.1, 3); cuts = (np.r_[0, np.cumsum(w_ / w_.sum())[:-1]] + r.uniform(0, 1)) % 1 * N; cuts.sort(); joint[y0:y0 + 3] = 1
    for i, c0 in enumerate(cuts):
        c1 = cuts[(i + 1) % 3]; x = np.arange(N); inside = (x >= c0) & (x < c1) if c1 > c0 else (x >= c0) | (x < c1); tone[y0:y1, inside] *= r.uniform(.92, 1.06) * np.array((1, r.uniform(.99, 1.0), r.uniform(.96, 1.0))); joint[y0:y1, (int(c0) + np.arange(3)) % N] = 1
rain = np.repeat(np.clip(soft(4, 60).mean(0) * 9, 0, 1)[None], N, 0) * np.tile(np.linspace(1, 0, N // 4), 4)[:, None] ** 2; soft_joint = blur(joint, 2.2, mode='wrap')
w((.70 * tone * np.array((1, .965, .895))) * (1 + .035 * cloud + .02 * fine)[..., None] * (1 - .09 * rain - .55 * np.clip(joint + soft_joint, 0, 1))[..., None], 'wall_color')
h = -2.2 * blur(joint, .8, mode='wrap') + .05 * fine; gx, gy = np.roll(h, 1, 1) - np.roll(h, -1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); q = np.dstack([gx, gy, np.full_like(h, 1.6)]); w(q / np.linalg.norm(q, axis=-1, keepdims=True) * .5 + .5, 'wall_normal'); w(np.dstack([np.ones_like(h), .72 + .06 * cloud.clip(-1, 1) + .15 * joint, np.zeros_like(h)]), 'wall_orm')
print({p.name: (Image.open(p).size, p.stat().st_size // 1000) for p in sorted(OUT.glob('*.webp'))})
