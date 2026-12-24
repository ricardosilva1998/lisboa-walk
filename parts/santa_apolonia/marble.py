# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two floors, drawn here, nothing taken from the photos.   ./run.sh marble.py
Train hall and platforms: small cream stones, 5 to 6 cm, worn flat and shining (photos 635, 07) -> tex/hall_c.webp, 1.6 m wide.
Entrance hall: pale pink-beige lioz slabs, 0.6 x 1.2 m, polished, thin joints (photo 252) -> tex/marble_c.webp, 2.4 m wide."""
import pathlib
import numpy as np
from PIL import Image
N, OUT = 1024, pathlib.Path(__file__).parent / 'tex/marble_c.webp'
def noise(r, k, seed_rows=1):      # smooth, repeats at the edges
    f = np.fft.fft2(r.normal(size=(N, N))); q = np.fft.fftfreq(N) * N; d = np.hypot(q[:, None], q[None] * seed_rows); a = np.fft.ifft2(f * np.exp(-(d / k) ** 2)).real; return a / a.std()
def draw():
    r = np.random.default_rng(3); im = np.zeros((N, N, 3)); y, x = np.mgrid[:N, :N]; row = y // (N // 4); u = (x + (row % 2) * N // 4) % N; no = row * 2 + u // (N // 2); base, rose = np.array([.75, .71, .645]), np.array([.72, .645, .585])
    t = r.uniform(0, .75, 8)[no]; cloud, fine, vein = noise(r, 9), noise(r, 60), noise(r, 14, .5); shift = r.integers(0, N, 8)[no]; cloud, vein = (a[(y + shift) % N, (x + 3 * shift) % N] for a in (cloud, vein))      # every slab cut from another place
    im = base + (rose - base) * np.clip(t + .22 * cloud, 0, 1)[..., None]; im *= (1 + .035 * cloud + .022 * fine)[..., None] * r.uniform(.93, 1.05, 8)[no][..., None]; im *= 1 - .06 * np.exp(-(vein / .22) ** 2)[..., None]
    e = np.minimum(np.minimum(y % (N // 4), N // 4 - 1 - y % (N // 4)), np.minimum(u % (N // 2), N // 2 - 1 - u % (N // 2))); im *= np.where(e < 1, .62, 1)[..., None]; return np.clip(im, 0, 1)
def small(k=28):      # k x k stones, each its own tone, sides a little bent
    r = np.random.default_rng(8); c = np.arange(k) + .5; gx, gy = np.meshgrid(c, c); gx = (gx + .5 * (np.arange(k)[:, None] % 2) + r.uniform(-.17, .17, (k, k))) % k; gy = (gy + r.uniform(-.13, .13, (k, k))) % k; tone, warm = r.normal(1, .045, k * k), r.uniform(0, 1, k * k)
    y, x = np.mgrid[:N, :N] * (k / N); x = x + .10 * noise(r, 14) * .5; y = y + .10 * noise(r, 14) * .5; near, second, who = np.full((N, N), 9.), np.full((N, N), 9.), np.zeros((N, N), int); i0, j0 = np.floor(y).astype(int), np.floor(x).astype(int)
    for a in range(-2, 3):
        for b in range(-2, 3):
            i, j = (i0 + a) % k, (j0 + b) % k; dx = np.abs((x - gx[i, j] + k / 2) % k - k / 2); dy = np.abs((y - gy[i, j] + k / 2) % k - k / 2); d = (dx ** 4 + dy ** 4) ** .25; closer = d < near; second = np.where(closer, near, np.minimum(second, d)); who = np.where(closer, i * k + j, who); near = np.where(closer, d, near)
    joint = np.clip(1 - (second - near) / .085, 0, 1); im = np.array([.81, .75, .655]) + (np.array([.77, .685, .575]) - np.array([.81, .75, .655])) * warm[who][..., None]; im *= tone[who][..., None] * (1 + .018 * noise(r, 70) + .015 * noise(r, 4))[..., None]; return np.clip(im * (1 - .30 * joint)[..., None], 0, 1)
if __name__ == '__main__':
    a = small(); assert .6 < a.mean() < .78 and abs(a[0] - a[-1]).mean() < .1; OUT.parent.mkdir(exist_ok=True); H = OUT.with_name('hall_c.webp'); Image.fromarray((a * 255).astype('u1')).save(H, quality=84); print(H.name, H.stat().st_size // 1000, 'kB')
    a = draw(); assert abs(a[:, 0] - a[:, -1]).mean() < .1 and .5 < a.mean() < .78; OUT.parent.mkdir(exist_ok=True); Image.fromarray((a * 255).astype('u1')).save(OUT, quality=86); print(OUT.name, OUT.stat().st_size // 1000, 'kB')
