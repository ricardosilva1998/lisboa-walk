# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of our own for Graça. ashlar: pale limestone in courses of 50 cm with staggered joints (photos 191, 195), 4 m wide. gravel: the earth of Senhora do Monte. uv run --with pillow --with numpy python parts/graca/tex.py"""
import pathlib, shutil
import numpy as np
from PIL import Image, ImageFilter
D = pathlib.Path(__file__).resolve().parent / 'tex'; P = D.parents[1]; N = 1024; r = np.random.default_rng(3)
for k in 'bn': shutil.copy(P / f'monte/tex/gravel_{k}.webp', D)
g = np.asarray(Image.open(P / 'alcantara/tex/plaster_b.webp').convert('L').resize((N, N)), float); g = g / g.mean(); y, x = np.mgrid[0:N, 0:N]; row = y * 8 // N; tone, joint = np.ones((N, N)), np.zeros((N, N))
for i in range(8):
    cut = np.sort((np.arange(4) + (i % 2) * .5 + r.uniform(-.12, .12, 4)) * N / 4 % N); m = row == i; b = np.searchsorted(cut, x[m], side='right') % 4; tone[m] = r.uniform(.955, 1.02, 4)[b]; d = np.abs((x[m][:, None] - cut + N / 2) % N - N / 2).min(1); joint[m] = d < 1.3
joint[(y % (N // 8)) < 2.5] = 1; soft = lambda a, s: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(s)), float) / 255
blot = np.asarray(Image.fromarray((r.random((16, 16)) * 255).astype('u1')).resize((N, N), 3), float) / 255 - .5; v = (tone * g ** 1.6 * (1 - .20 * soft(joint, .8) - .05 * soft(joint, 7)) * (1 + .05 * blot))[..., None] * (248, 240, 226); Image.fromarray(np.clip(v, 0, 255).astype('u1')).save(D / 'ashlar_b.webp', quality=74)
