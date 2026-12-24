# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cream limestone slabs of Rua da Vitória (Commons, "Traveling in Europe (42184870614)": rows across the street, .6 m deep, stones .8 to 1.5 m), painted by code: uv run -q --with numpy --with scipy --with pillow python parts/baixa_cross/slab.py  ->  tex/slab_b.webp, slab_n.webp (4.8 m)"""
import pathlib; import numpy as np
from PIL import Image; from scipy.ndimage import gaussian_filter
N, SIZE, ROWS = 1024, 4.8, 8; r = np.random.default_rng(7); o = pathlib.Path(__file__).parent / 'tex'
def cloud(s, seed): g = gaussian_filter(np.random.default_rng(seed).normal(size=(N, N)), s, mode='wrap'); return g / g.std()
base = np.zeros((N, N, 3)); joint = np.full((N, N), 1e9); lean = np.zeros((N, N, 2)); X = np.arange(N); h = N // ROWS
for k in range(ROWS):
    w = r.uniform(.8, 1.5, 4); w = np.round(np.cumsum(w / w.sum()) * N).astype(int); shift = int(r.integers(N)); y = np.arange(h); dy = np.minimum(y, h - 1 - y)
    for a, b in zip([0, *w[:-1]], w):
        i = (np.arange(a, b) + shift) % N; tone = 1 + r.normal(0, .045); warm = r.normal(0, .012); q = np.ix_(k * h + y, i); base[q] = np.array([.80 + warm, .745, .665 - warm]) * tone
        joint[q] = np.minimum(dy[:, None], np.minimum(np.arange(b - a), b - a - 1 - np.arange(b - a))[None]); lean[q] = r.normal(0, .010, 2)
vein = np.exp(-np.abs(cloud(14, 1) + .35 * cloud(4, 2)) * 9); spots = np.clip(cloud(1.6, 3) - 2.3, 0, 1); dirt = np.clip(cloud(60, 4), -1.5, 2)
c = base * (1 + .022 * cloud(5, 5) + .018 * cloud(.8, 6) - .05 * vein - .035 * dirt)[..., None]; c *= (1 - .35 * spots)[..., None]; j = np.clip(1 - (joint - .3) / 1.4, 0, 1)[..., None]; c = c * (1 - j) + np.array([.34, .31, .27]) * j
H = .0008 * cloud(3, 7) - .004 * j[..., 0] - .0012 * spots; c, H, lean = c.transpose(1, 0, 2), H.T, lean.transpose(1, 0, 2)[..., ::-1]      # the picture's x runs along the street, the rows run across it
px = SIZE / N; gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 / px, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 / px
n = np.stack([-gx * .5 + lean[..., 0], gy * .5 + lean[..., 1], np.ones((N, N))], -1); n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(o / 'slab_b.webp', quality=86); Image.fromarray((n * 127.5 + 127.5).astype('u1')).save(o / 'slab_n.webp', quality=88); print([f'{p.name} {p.stat().st_size // 1000} kB' for p in o.iterdir()], c.mean((0, 1)).round(3))
