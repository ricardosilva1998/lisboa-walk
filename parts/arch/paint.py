# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paints all maps of the arch into tex/ in seconds, without Blender: uv run -q --with numpy --with pillow python parts/arch/paint.py [name ...]
Everything is made by code (own noise, own joints, own veins); no photo and no scan is used. Row 0 is the bottom, as in uv space. SIZE: metres one tile covers (across, up)."""
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from geo import *
import relief
try: from PIL import Image
except ImportError: Image = None      # inside Blender only SIZE is needed
TEX = HERE / 'tex'; COURSE = .62; SIZE = dict(wall=(6.2, 6.2), cornice=(5.6, 2.8), crust=(11.2, 1), lioz=(2.2, 2.2), shaft=(3.45, 3.45), floor=(4.8, 4.8), tiles=(1.72, 1.6), yellow=(3, 3), plaster=(3, 3))
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); hexc = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def noise(n, beta, lo=0, seed=0, up=1., w=None):
    """Tileable cloud noise, mean 0, std 1. lo drops the big shapes, up > 1 draws it out upwards."""
    w = w or n; r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(n)[:, None] * n * up, np.fft.rfftfreq(w)[None] * w); a = np.fft.irfft2(np.where(f > max(lo, .5), 1 / np.maximum(f, 1) ** beta, 0) * np.exp(1j * r.uniform(0, math.tau, f.shape)), (n, w)); return (a / a.std()).astype(np.float32)
def normal(h, m):
    """Height in metres, m metres a pixel -> normal map."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * m); dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * m); n = np.stack([-dx, -dy, np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def save(name, a, q=88):
    a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a; TEX.mkdir(exist_ok=True); Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(TEX / f'{name}.webp', quality=q, method=6)
def orm(name, rough): save(name + '_r', np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], 2)[::2, ::2], 78)
def stone(n, seed, base='e6dfd2'):
    """Lioz, the shell limestone of Lisbon: cream with grey and rose clouds, thin veins, shell flecks, pits. Returns colour and height (metres)."""
    a, b, c, d = noise(n, 1.7, 0, seed), noise(n, 1.1, 8, seed + 1), noise(n, 1.5, 2, seed + 2), noise(n, .6, 60, seed + 3); C = hexc(base) * (1 + .014 * a + .018 * b + .018 * d)[..., None]
    C = C + sm(.4, 2.2, c)[..., None] * .16 * (hexc('c9ab93') - C) + sm(.5, 2.4, -c)[..., None] * .14 * (hexc('b9b6ae') - C); v = np.exp(-(noise(n, 1.5, 1, seed + 4) / .035) ** 2) * sm(-.3, 1, a); C *= 1 - .10 * v[..., None]
    f = sm(1.7, 2.6, noise(n, .9, 40, seed + 5)); C += .05 * f[..., None]; p = sm(2.1, 3.0, noise(n, .7, 50, seed + 6)); C *= 1 - .22 * p[..., None]; return C, .0004 * b + .0002 * d - .0022 * p - .0008 * v
def pits(n, seed, much):
    """Holes that rain has eaten into the shell limestone: crisp, a finger wide and smaller, crowded on some stones and rare on others. 0..1."""
    where = .55 * noise(n, 1.8, 2, seed + 9); f = lambda lo, k, t: sm(t, t + .22, noise(n, 3., lo, seed + k) + .25 * noise(n, 1.2, 3 * lo, seed + k + 3) + where); return np.maximum.reduce([f(45, 0, 2.6 - much), .85 * f(110, 1, 2.45 - much), .6 * f(240, 2, 2.4 - much)])
def wall():
    n = 2048; m = 6.2 / n; r = np.random.default_rng(17); C, h = stone(n, 40); C2, h2 = stone(n, 60, 'e5ded0'); y, x = (np.mgrid[0:n, 0:n] + .5) * m; row = (y / COURSE).astype(int); j = np.full((n, n), 9., np.float32); T = np.ones((n, n, 3), np.float32); H = np.zeros((n, n), np.float32); wob = .0012 * noise(n, 1.2, 12, 5)
    for k in range(10):
        w = r.uniform(.8, 1.7, 5); w *= 6.2 / w.sum(); e = np.cumsum(w) - w + r.uniform(0, 1); s = np.s_[round(k * n / 10):round((k + 1) * n / 10)]; Y, X = y[s] - k * COURSE, x[s]
        for i in range(5):
            a = (X - e[i]) % 6.2; q = a < w[i]; t = r.normal(-.02, .024); hue = r.normal(.006, .007); T[s][q] = (1 + t + .6 * hue, 1 + t, 1 + t - 1.5 * hue); ed = np.minimum(np.minimum(a, w[i] - a), np.minimum(Y, COURSE - Y)); j[s] = np.where(q, ed, j[s]); H[s] += np.where(q, r.normal(0, .0009), 0)
            if r.random() < .5: sh = r.integers(0, n); C[s] = np.where(q[..., None], np.roll(C2, sh, 1)[s], C[s]); h[s] = np.where(q, np.roll(h2, sh, 1)[s], h[s])
    j = j + wob; g = sm(.0036, .0014, j); chip = sm(1.0, 1.35, noise(n, 1.0, 14, 8)) * sm(.050, .030, j + .012 * noise(n, .9, 40, 12)); pit = pits(n, 200, .05); C = C * T * (1 - .34 * g - .10 * chip * (1 - g) - .16 * pit)[..., None] * (1 - .02 * sm(.05, .0, j))[..., None]
    st = noise(n, 1.3, 3, 9, up=7); C *= (1 - .02 * sm(.2, 2, st))[..., None] * np.array([.99, .995, 1]); save('wall_c', C, 80); save('wall_n', normal(h + H * (1 - g) - .0026 * g - .0050 * chip - .0045 * pit - .0008 * sm(.012, 0, j), m), 72); orm('wall', .80 + .04 * noise(n, 1, 6, 3) + .08 * g)
def cornice():
    """Moulded stones laid end to end: only the upright joints show. A little soot has run down from each."""
    n = 2048; h_ = 1024; m = 5.6 / n; r = np.random.default_rng(23); C, h = stone(n, 90); C, h = C[:h_], h[:h_]; x = (np.arange(n) + .5) * m; e = np.array([0, 1.25, 2.75, 4.05]); w = np.diff(np.r_[e, 5.6]); T = np.ones((n, 3), np.float32); j = np.full(n, 9.)
    for a, b in zip(e, w): q = (x >= a) & (x < a + b); hue = r.normal(0, .003); t = r.normal(0, .008); T[q] = (1 + t + hue, 1 + t, 1 + t - hue); j[q] = np.minimum(x - a, a + b - x)[q]
    j = j[None] + .0003 * noise(n, 1.2, 12, 6)[:h_]; g = sm(.0045, .002, j); st = noise(n, 1.3, 4, 19, up=6)[:h_]; C = C * T[None] * (1 - .30 * g - .03 * sm(.2, 2, st))[..., None]; save('cornice_c', C)
    save('cornice_n', normal(h - .004 * g, m), 84); orm('cornice', np.clip(.80 + .1 * g, 0, 1))
def lioz(): C, h = stone(1024, 80); save('lioz_c', C); save('lioz_n', normal(h, 2.2 / 1024), 84); orm('lioz', .80 + .04 * noise(1024, 1, 6, 3))
def shaft():
    """Shafts and pilasters have lost their skin: pocked by rain, whole flakes off with a crisp broken edge, a thin grey film on the skin that is left (photos 22, 438)."""
    n = 2048; m = 3.45 / n; C, h = stone(n, 100, 'e6dfd3'); big = noise(n, 1.6, 2, 104, up=1.4); edge = noise(n, 2.1, 4, 101) + .16 * noise(n, 1.2, 25, 102) + .4 * big; flake = sm(1.15, 1.20, edge); rim = sm(1.08, 1.15, edge) * (1 - flake); p = pits(n, 300, .50); film = sm(-.2, 1.2, noise(n, 1.2, 6, 105, up=3) - .3 * big)
    C = C + (film * (1 - flake) * .10)[..., None] * (hexc('a49c8e') - C) + (flake * .42)[..., None] * (hexc('d9cdb9') - C); C *= (1 - .24 * p - .10 * rim + .05 * flake * noise(n, .7, 40, 107))[..., None]; rust = sm(1.9, 2.6, noise(n, 1.5, 3, 109)); C += (rust * .30)[..., None] * (hexc('b58f63') - C)
    save('shaft_c', C, 74); save('shaft_n', normal(h - .0062 * flake - .0065 * p + .0012 * flake * noise(n, .9, 24, 108) + .0004 * noise(n, .8, 30, 106), m)[::2, ::2], 80); orm('shaft', .80 + .08 * flake)
def crust():
    """Lips of the cornices under the open sky, one picture from the lower end of the streaks (0) to the top (1): every stone has its own share of black crust, and from its edge streaks of all lengths run down (photo 438)."""
    n, h_ = 2048, 512; r = np.random.default_rng(31); C, h = stone(n, 90); C, h = C[:h_], h[:h_]; x = (np.arange(n) + .5) * 11.2 / n; y = ((np.arange(h_) + .5) / h_)[:, None]; e = np.sort(np.r_[0, np.arange(1, 9) * 1.25 + r.uniform(-.3, .3, 8)]); much, j = np.zeros(n), np.full(n, 9.)
    for a, b in zip(e, np.r_[e[1:], 11.2]): q = (x >= a) & (x < b); much[q] = r.choice([.05, .25, .45, .7, .95]); j[q] = np.minimum(x - a, b - x)[q]
    f = np.fft.rfftfreq(n); warp = (np.arange(n) + 7 * noise(n, 1.7, 3, 77)[:h_]).round().astype(int) % n; line = lambda lo, beta, seed: (lambda a: a / a.std())(np.fft.irfft(np.where(f * n > lo, 1 / np.maximum(f * n, 1) ** beta, 0) * np.exp(1j * np.random.default_rng(seed).uniform(0, math.tau, len(f))), n)); reach = np.clip(.30 + .30 * much + .13 * line(12, .9, 5) + .08 * line(60, .9, 6), .03, .97)[warp]; k = np.convolve(np.pad(much, 20, mode='wrap'), np.ones(41) / 41, 'valid')          # how far down each streak runs
    lip = sm(.60, .95, y + .09 * noise(n, 1.0, 10, 42)[:h_]) * (.25 + .75 * k); run = sm(1 - reach - .02, 1.0, y) * sm(-.6, 1.1, (.7 * line(40, 1., 8) + .9 * line(8, 1., 9))[warp]) * (.35 + .65 * k); d = np.clip(.75 * lip * (.8 + .22 * noise(n, .8, 30, 43)[:h_]) + .60 * run, 0, .90)
    C = C + d[..., None] * (hexc('4e483e') - C); C *= (1 - .30 * sm(.006, .002, j))[None, :, None]; save('crust_c', C, 80); save('crust_n', normal(h[::2, ::2], .011), 80); orm('crust', np.full((h_, n), .88, np.float32))
def floor():
    """Long slabs across the passage, polished by feet."""
    n = 2048; m = 4.8 / n; r = np.random.default_rng(5); C, h = stone(n, 120, 'c9c2b6'); y, x = (np.mgrid[0:n, 0:n] + .5) * m; j = np.full((n, n), 9., np.float32); T = np.ones((n, n), np.float32)
    for k in range(8):
        w = r.uniform(.75, 1.3, 5); w *= 4.8 / w.sum(); e = np.cumsum(w) + r.uniform(0, 1); s = np.s_[k * n // 8:(k + 1) * n // 8]; Y = y[s] - k * .6
        for i in range(5): a = (x[s] - e[i] + w[i]) % 4.8; q = a < w[i]; T[s][q] = 1 + r.normal(0, .06); j[s] = np.where(q, np.minimum(np.minimum(a, w[i] - a), np.minimum(Y, .6 - Y)), j[s])
    g = sm(.0085, .003, j); d = noise(n, 1.4, 1, 6); s_ = sm(1.9, 2.6, noise(n, 1.0, 30, 11)); C *= (T * (1 - .60 * g) * (1 - .05 * sm(0, 2, d)) * (1 - .28 * s_))[..., None]; save('floor_c', C * .84, 74); save('floor_n', normal(.4 * h - .003 * g, m), 84); orm('floor', np.clip(.40 + .07 * d + .3 * g + .2 * s_, .25, .9))
def tiles():
    """Roof of round tiles in rows, u across, v up the slope; the colour comes from the vertex tint."""
    n = 1024; y, x = np.mgrid[0:n, 0:n] / n; c = x * 8; r = np.random.default_rng(4); v = (y * 4 + r.uniform(0, .10, 8)[c.astype(int) % 8]) % 1; row = (y * 4 + r.uniform(0, .1, 8)[c.astype(int) % 8]).astype(int) % 4; f = c % 1; up = f < .62; h = np.where(up, np.sqrt(np.maximum(0, 1 - ((f - .31) / .31) ** 2)) * .075, -.03 * np.sin((f - .62) / .38 * math.pi)) + .018 * (1 - v)
    t = r.uniform(.78, 1.12, (4, 8))[row, c.astype(int)]; C = hexc('d8c4b4') * (t * (1 + .05 * noise(n, 1.2, 4, 2)) * np.where(up, 1, .55) * (.62 + .38 * sm(0, .07, v)))[..., None]; save('tiles_c', C); save('tiles_n', normal(h, 1.7 / n), 84); orm('tiles', np.full((n, n), .88, np.float32))
def plain(name, base, seed, big=.030):
    n = 1024; a, b, d = noise(n, 1.7, 0, seed), noise(n, 1.0, 10, seed + 1), noise(n, .5, 80, seed + 2); s = noise(n, 1.4, 3, seed + 3, up=7); C = hexc(base) * (1 + big * a + .016 * b + .012 * d - .035 * sm(.3, 2, s))[..., None]; save(name + '_c', C); save(name + '_n', normal(.0006 * b + .00025 * d + .0010 * noise(n, 1.9, 2, seed + 4), 3 / n)[::2, ::2], 80); orm(name, .86 + .03 * b)
def yellow(): plain('yellow', 'dfae54', 140)
def plaster(): plain('plaster', 'dfdacf', 150, .010)
def blur(h, r):
    for ax in (0, 1):
        for _ in range(2): p = np.pad(h, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge').cumsum(ax, dtype=np.float64); h = (np.take(p, range(2 * r + 1, p.shape[ax]), ax) - np.take(p, range(0, p.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)
    return h.astype(np.float32)
def ornament():
    """What the mesh of the carved fields is too coarse for: folds and veins as normals, shade and soot in the hollows as colour (less taken from blue: the page's light there is warm, in the photos of 2022 the carving is as white as the wall)."""
    for k in 'SN':
        H, u, z = relief.picture(k == 'N'); a, b = blur(H, 4), blur(H, 16); hollow = .35 * np.clip((b - H) / .10, 0, 1) + .75 * np.clip((a - H) / .03, 0, 1); C, _ = stone(2048, 170); C = C[:H.shape[0], :H.shape[1]]; C = C * (1 - np.array([.26, .25, .22]) * np.clip(hollow, 0, 1.15)[..., None]) + .035 * np.clip((H - a) / .02, 0, 1)[..., None]
        im = lambda A, q, s: save(f'ornament{k}_{s}', np.stack([np.asarray(Image.fromarray(A[..., i].astype(np.float32)).resize((1024, 1024), 3)) for i in range(3)], 2), q); im(C, 86, 'c'); O = relief.carve(H, .01)[0]; im(normal((O - blur(O, 4)) * 1.7, .01), 88, 'n')
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    A = dict(cornice=cornice, crust=crust, wall=wall, lioz=lioz, shaft=shaft, floor=floor, tiles=tiles, yellow=yellow, plaster=plaster, ornament=ornament); todo = sys.argv[1:] or list(A)
    with ProcessPoolExecutor(4) as p: [f.result() for f in [p.submit(A[k]) for k in todo]]
    print(sum(f.stat().st_size for f in TEX.glob('*.webp')) // 1000, 'kB', len(list(TEX.glob('*.webp'))), 'maps')
