# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# data/slab_c.webp (jointed slabs, 3 x 3 m) and data/tread_c.webp (steps: cross joints and run-down stains only, 4 x 4 m), both near white: the page multiplies them by the stone's colour
# uv run -q --with numpy --with pillow --with scipy python parts/sao_bento/slab.py
import pathlib, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as blur
D = pathlib.Path(__file__).resolve().parent / 'data'; N = 512; R = np.random.default_rng(28); noise = lambda s: (lambda q: (q - q.mean()) / q.std())(blur(R.normal(size=(N, N)), s, mode='wrap'))
stain = .035 * noise((26, 9)) + .03 * noise(5) + .025 * noise(1.2); warm = .012 * noise(30)
def save(name, k): Image.fromarray((255 * np.clip(np.dstack([k + warm, k, k - warm]), 0, 1)).astype('u1')).save(D / name, quality=82)
k = .90 + stain; rows = 4; h = N // rows; joint = np.zeros((N, N))
for r in range(rows):
    cuts = (np.array([0, .36, .68]) + .17 * r + R.uniform(-.03, .03, 3)) % 1 * N; cuts = np.sort(cuts.astype(int)); joint[r * h:r * h + 2] = 1; x = np.arange(N)
    for i, c in enumerate(cuts): joint[r * h:(r + 1) * h, c:c + 2] = 1; e = cuts[(i + 1) % 3]; inside = (x >= c) & (x < e) if e > c else (x >= c) | (x < e); k[r * h:(r + 1) * h, inside] += R.uniform(-.05, .04)
save('slab_c.webp', k - .34 * joint - .10 * blur(joint, 3, mode='wrap'))
k = .90 + .7 * stain; joint = np.zeros((N, N)); 
for c in (np.array([.02, .37, .70]) * N).astype(int): joint[:, c:c + 2] = 1
for c in R.integers(0, N, 9): k -= .022 * np.exp(-(((np.arange(N) - c + N / 2) % N - N / 2) / R.uniform(5, 16)) ** 2)[None] * (.6 + .4 * np.sin(np.arange(N) * 2 * np.pi / N + c))[:, None]
save('tread_c.webp', k - .26 * joint - .07 * blur(joint, 3, mode='wrap'))
