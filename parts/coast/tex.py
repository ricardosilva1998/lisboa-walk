# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the coast: dry sand with footprints and broken rock, computed and without seams; the rest are copies of parts/alcantara/tex.   ./run.sh tex.py"""
import pathlib, shutil, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools')); import guard
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'tex'; OUT.mkdir(exist_ok=True); N = 1024
def fbm(seed, power, lo=1, hi=N):      # noise without seams: every wave fits the picture a whole number of times
    r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(N)[:, None] * N, np.fft.fftfreq(N)[None] * N); a = np.where((f >= lo) & (f <= hi), np.maximum(f, 1) ** -power, 0); q = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * a).real; return q / q.std()
def save(name, rgb, h, strength):
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype('u1')).save(OUT / f'{name}_b.webp', quality=78, method=6); gx, gy = ((np.roll(h, -1, k) - np.roll(h, 1, k)) * strength for k in (1, 0)); n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(OUT / f'{name}_n.webp', quality=76, method=6)
def pits(k, r0, r1, seed):      # footprints: soft hollows with a raised edge
    r = np.random.default_rng(seed); y, x = np.mgrid[:N, :N]; h = np.zeros((N, N)); 
    for cx, cy, a, s in zip(*r.uniform(0, N, (2, k)), r.uniform(0, 6.3, k), r.uniform(r0, r1, k)):
        m = int(3 * s * 1.8); i = np.arange(int(cy) - m, int(cy) + m) % N; j = np.arange(int(cx) - m, int(cx) + m) % N; v, u = np.mgrid[-m:m, -m:m]; p, q = (u * np.cos(a) + v * np.sin(a)) / (1.7 * s), (-u * np.sin(a) + v * np.cos(a)) / s; d = np.hypot(p, q); h[np.ix_(i, j)] += -np.exp(-d ** 2 * 1.4) + .45 * np.exp(-(d - 1.5) ** 2 * 5)
    return h
if __name__ == '__main__':
    foot = pits(420, 9, 15, 1); grain = fbm(2, 0, 200); h = foot * 1.1 + fbm(3, 1.6, 2, 60) * .5 + grain * .07; t = .90 + .035 * blur(foot, 2, mode='wrap') + .018 * grain + .022 * fbm(4, 1.8, 1, 30); save('sand', t[..., None] * np.array([.93, .86, .74]), h, 1.1)      # 6 m
    r = np.random.default_rng(7); p = r.uniform(0, N, (90, 2)) * (1, 1); q = np.concatenate([p + (i * N, j * N) for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[:N, :N]; warp = np.stack([fbm(8, 1.8, 2, 80), fbm(9, 1.8, 2, 80)], -1) * 22; d, k = cKDTree(q * (1, .55)).query((np.stack([x, y], -1) + warp).reshape(-1, 2) * (1, .55), k=2); e = (d[:, 1] - d[:, 0]).reshape(N, N); tone = r.normal(size=90)[k[:, 0] % 90].reshape(N, N)
    crack = np.exp(-(e / 3.2) ** 2); h = -crack * 5 + tone * .8 + fbm(10, 1.3, 4) * 2.2; t = .80 + .05 * tone + .07 * fbm(11, 1.4, 2) - .42 * crack; save('rock', t[..., None] * np.array([1., .95, .87]) * (1 + .05 * fbm(12, 1.8, 1, 8)[..., None] * np.array([1, .2, -.8])), h, .55)      # 5 m
    y, x = np.mgrid[:384, :256] / np.array([384, 256])[:, None, None]; frame = (np.minimum(x, 1 - x) < .075) | (np.minimum(y, 1 - y) < .05) | (np.abs(x - .5) < .035) | (np.abs(y - .3) < .018); bed = (np.minimum(x, 1 - x) < .115) | (np.minimum(y, 1 - y) < .078) | (np.abs(x - .5) < .06)
    glass = (.13 + .14 * (1 - y) ** 2)[..., None] * np.array([.82, .95, 1.08]); fold = .5 + .5 * np.sin(x * 95 + 2 * np.sin(y * 3)); curtain = (x < .30 + .05 * y) | (x > .76 - .04 * y); glass = np.where(curtain[..., None], (.36 + .13 * fold)[..., None] * np.array([1, .97, .9]), glass); glass = np.where((bed & ~frame)[..., None], glass * .55, glass); im = np.where(frame[..., None], np.array([.90, .89, .85]), glass)      # window: white frame, curtains, sky in the glass
    Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')).save(OUT / 'window_b.webp', quality=82)
    # rough stone in courses, ochre to grey (castle, photo 9), 3.2 m
    r = np.random.default_rng(21); img = np.zeros((N, N, 3)); h = np.zeros((N, N)); e = np.r_[0, np.cumsum(r.uniform(.7, 1.35, 15))]; e = (e / e[-1] * N).astype(int); wx, wy = fbm(22, 1.6, 3, 60) * 3.2, fbm(23, 1.6, 3, 60) * 3.2; Y, X = np.mgrid[:N, :N]; yy, xx = (Y + wy) % N, (X + wx) % N; row = np.clip(np.searchsorted(e, yy, 'right') - 1, 0, 14)
    for j in range(15):
        k = r.integers(7, 12); c = np.r_[0, np.cumsum(r.uniform(.6, 1.6, k))]; c = c / c[-1] * N; m = row == j; at = (xx[m] + r.uniform(0, 0)) % N; i = np.clip(np.searchsorted(c, at, 'right') - 1, 0, k - 1); d = np.minimum(np.minimum(at - c[i], c[i + 1] - at), np.minimum(yy[m] - e[j], e[j + 1] - yy[m])); tone = r.uniform(.74, 1.08, k)[i]; warm = r.choice([0., .35, 1.], k, p=[.45, .4, .15])[i]
        s = np.clip(d / 7, 0, 1) ** .6; h[m] = s * 6 + tone * 1.5; img[m] = (np.array([.80, .77, .70]) + warm[:, None] * np.array([.08, -.01, -.16])) * tone[:, None] * (.62 + .38 * s)[:, None]
    img *= (1 + .07 * fbm(24, 1.2, 4) + .05 * fbm(25, .4, 60))[..., None]; save('castle', img, blur(h, 1.1, mode='wrap') + fbm(26, 1., 20) * .5, .5)
    # white glazed tiles of 15 cm, each a little off in tone and tilt, dirt in the joints (underpass walls), 1.2 m
    r = np.random.default_rng(31); k = 8; Y, X = np.mgrid[:N, :N] / (N / k); i, j = Y.astype(int), X.astype(int); fy, fx = Y - i, X - j; d = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); joint = np.clip((d - .008) / .022, 0, 1); tone = r.uniform(.93, 1., (k, k))[i, j]; ta, tb = (r.normal(0, 1., (k, k))[i, j] for _ in 'ab'); dirt = np.clip(.55 + .3 * fbm(32, 1.4, 2), 0, 1)
    img = (tone * (.97 + .02 * fbm(33, 1.8, 1, 12)))[..., None] * np.array([.93, .94, .92]); img = img * joint[..., None] + (1 - joint[..., None]) * (np.array([.70, .68, .62]) * (1 - .45 * dirt)[..., None]); img *= (1 - .10 * np.clip(1 - d / .12, 0, 1) * dirt)[..., None]      # the dirt creeps a little onto the glaze
    save('tiles', img, joint * 2.2 + np.clip(d / .08, 0, 1) * .5 + (ta * (fx - .5) + tb * (fy - .5)) * 1.3 * joint, .6)
    # flower bed, 1.2 m: blossoms of 5 to 8 cm in four colours over dark leaves
    r = np.random.default_rng(41); img = np.array([.13, .20, .07]) * (.65 + .5 * np.clip(fbm(42, .6, 30) * .5 + .5, 0, 1.4))[..., None]; h = fbm(43, .8, 20) * .6; y, x = np.mgrid[-36:37, -36:37]; hue = np.array([[.72, .05, .05], [.86, .55, .06], [.80, .28, .45], [.90, .87, .80]])
    for cx, cy, a, s, k, t in zip(*r.integers(0, N, (2, 620)), r.uniform(0, 6.3, 620), r.uniform(20, 34, 620), r.choice(4, 620, p=[.45, .3, .15, .1]), r.uniform(.7, 1.1, 620)):
        d = np.hypot(x, y); f = np.arctan2(y, x); edge = s * (.72 + .28 * np.abs(np.cos(2.5 * f + a))); on = d < edge; i, j = (cy + y) % N, (cx + x) % N; c = hue[k] * t * (.55 + .5 * d / s)[..., None]; c[d < s * .2] = (.55, .38, .05); img[i[on], j[on]] = c[on]; h[i[on], j[on]] = (3.2 - 2.2 * d / s + .9 * np.abs(np.cos(2.5 * f + a)))[on]
    save('flowers', img, blur(h, 1., mode='wrap'), .5)
    for f in ('asphalt', 'bank', 'concrete', 'grass', 'gravel', 'paving', 'plaster', 'slabs', 'track', 'ribs'):
        for s in 'bn': shutil.copy(HERE.parent / f'alcantara/tex/{f}_{s}.webp', OUT)
    print({p.name: p.stat().st_size // 1000 for p in sorted(OUT.glob('*.webp'))}, 'kB')
