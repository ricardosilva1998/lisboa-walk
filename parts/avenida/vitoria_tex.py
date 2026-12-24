# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone and window pictures of the former Hotel Vitória, painted with noise (nothing taken from photos): tex/vitoria_pink_c.webp (cream-pink marble, 4 x 4 m), vitoria_grey_c.webp (grey-blue marble, 2 x 2 m), vitoria_print_c.webp (roller shutter left, vertical blinds right).
uv run -q --with numpy --with pillow python parts/avenida/vitoria_tex.py"""
import pathlib
import numpy as np
from PIL import Image
N = 1024; T = pathlib.Path(__file__).resolve().parent / 'tex'; R = np.random.default_rng(1936); fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij'); Y, X = np.mgrid[:N, :N]
def noise(lo, hi, p=1.6, ax=1., ay=1.):
    """Noise that repeats at the edges, mean 0, spread 1; ax, ay > 1 shorten the grain along x, y."""
    f = np.hypot(fx / ax, fy / ay); k = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1e-3) ** p, 0); a = np.fft.ifft2(np.fft.fft2(R.normal(size=(N, N))) * k).real; return (a - a.mean()) / a.std()
def warp(a, d): return a[(Y + np.rint(d * noise(1, 9))).astype(int) % N, (X + np.rint(d * noise(1, 9))).astype(int) % N]
def veins(lo, hi, w, d, keep): a = warp(noise(lo, hi, 1.9), d); g = np.hypot(np.roll(a, -1, 0) - np.roll(a, 1, 0), np.roll(a, -1, 1) - np.roll(a, 1, 1)) / 2 + 1e-4; return np.exp(-(a / g / w) ** 2) * np.clip(noise(1, 5) - keep, 0, 1)      # lines where the noise crosses zero, w pixels wide, in some places only
def save(name, a): im = np.clip(a, 0, 1); s = np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055); f = T / f'vitoria_{name}_c.webp'; Image.fromarray((s * 255 + .5).astype('u1')).save(f, quality=84, method=6); e = np.abs(im[0] - im[-1]).mean() / np.abs(im[1] - im[0]).mean(); print(f.name, f.stat().st_size // 1024, 'kB, mean', im.mean((0, 1)).round(3), 'seam', round(float(e), 2)); return e
bed = noise(2, 200, 1.3, .22, 1.); cloud = noise(1, 12); fine = noise(60, 500, .4); warm = noise(1, 40, 1.2, .2, 1.)
k = 1 + .045 * bed + .035 * cloud + .018 * fine; v = np.clip(.75 * veins(3, 40, 1.5, 26, .55) + .4 * veins(6, 70, 1., 14, .8), 0, .62)
pink = np.stack([.73 * k, .635 * k * (1 - .022 * warm), .555 * k * (1 - .05 * warm)], -1) * (1 - v[..., None]) + v[..., None] * np.array([.30, .25, .23])
streak = warp(noise(3, 160, 1.25, .35, 1.), 36); c = .55 * streak + .5 * noise(1, 9); pale = np.clip(veins(3, 60, 7, 60, .25) * .7 * np.clip(.5 + noise(8, 90), 0, 1) + veins(6, 90, 3, 40, .5) * np.clip(noise(8, 90), 0, 1), 0, 1); dk = np.clip(veins(4, 60, 3, 40, .7), 0, 1) * np.clip(.4 + noise(6, 60), 0, 1)
g = np.clip(.405 + .062 * c + .02 * fine, .16, .70) * (1 - .3 * dk) + .13 * pale
grey = np.stack([g * .965, g, g * 1.05], -1)
p = np.full((N, N, 3), .02); s = (Y % 21.333) / 21.333; p[:, :220] = (.80 * np.clip(.93 + .10 * np.sin(np.pi * s) - .42 * (s < .11), 0, 1))[:, :220, None] * np.array([.985, 1., 1.])      # 48 slats
b = X[:, 236:] - 236; n = b // 26; w = b % 26 / 26; t = R.uniform(.78, 1.06, 40)[n] * (.86 + .16 * np.sin(np.pi * np.clip(w * 1.08, 0, 1))) * np.where(w > .95, .5, 1) * (.62 + .38 * np.clip(Y[:, 236:] / 420, 0, 1)); p[:, 236:] = t[..., None] * np.array([.43, .405, .335])      # vertical blinds, darker under the soffit
assert max(save('pink', pink / .93), save('grey', grey / .93)) < 4, 'the picture does not repeat'; save('print', p)
