# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/stones_c.webp: the pavement picture of parts/principe_real with every stone in its own tone (most whitish, some brown and grey), as in photos 08 and 09. From the project's own picture, not from a photo.
uv run -q --with numpy --with scipy --with pillow python parts/jose_a/stones.py"""
import pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D = pathlib.Path(__file__).parent; im = np.asarray(Image.open(D.parent / 'principe_real/data/stones_c.webp').convert('RGB')).astype(float); g = im.mean(2); r = np.random.default_rng(3)
low = nd.gaussian_filter(g, 12, mode='wrap'); lab, n = nd.label(nd.binary_erosion(g > low * .93, iterations=1)); i = nd.distance_transform_edt(lab == 0, return_indices=True)[1]; lab = lab[i[0], i[1]]
kind = r.random(n + 1); tone = np.where(kind[:, None] < .62, [1.05, 1.055, 1.07], np.where(kind[:, None] < .84, [.99, .93, .83], [.87, .87, .88])) * r.uniform(.92, 1.08, (n + 1, 1)); t = tone[lab]; t = np.stack([nd.gaussian_filter(t[..., k], .7) for k in range(3)], -1); out = im * t
out *= im.mean((0, 1)) / out.mean((0, 1)); grey = out.mean(2, keepdims=True); out = grey + (out - grey) * 1.0; Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(D / 'data/stones_c.webp', quality=88); print(im.shape, n, 'stones')
