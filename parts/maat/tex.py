# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the near version, all computed with a fixed seed (no photo is used). the tiled roof is taken from another part.
uv run -q --with numpy --with pillow python parts/maat/tex.py [name...]      writes tex/<name>_c.webp (colour) and _n.webp (normal)"""
import math, pathlib, shutil, sys
import numpy as np
from PIL import Image
from pictures import GAIN, SIZE
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; N = 1024
TAKE = dict(rooftile='alfama/tex/se_tile')
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055)
def cloud(rng, lo, hi, n=N, p=1.):
    """Tiling noise with waves between lo and hi per picture, mean 0, spread 1."""
    f = np.fft.fftfreq(n) * n; r = np.hypot(*np.meshgrid(f, f)); a = np.where((r >= lo) & (r <= hi), 1 / np.maximum(r, 1) ** p, 0); g = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * a).real; return (g - g.mean()) / g.std()
def save(name, col, h, depth):
    """col linear; h: height in metres."""
    col = col * GAIN.get(name, 1.1)
    TEX.mkdir(exist_ok=True); px = SIZE[name] / h.shape[0]; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px) * depth; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px) * depth; n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1)[..., None]
    Image.fromarray((srgb(col) * 255 + .5).astype(np.uint8)).save(TEX / f'{name}_c.webp', quality=78 if name in ('grass', 'paving') else 88, method=6); nm = Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)); nm = nm.resize((512, 512), Image.LANCZOS) if name in ('grass', 'render', 'river', 'paint') else nm.resize((1024, 1024), Image.LANCZOS) if name == 'paving' else nm; nm.save(TEX / f'{name}_n.webp', quality={'grass': 60, 'paving': 55, 'river': 75, 'render': 70}.get(name, 85), method=6); print(name, 'mean', col.reshape(-1, 3).mean(0).round(3))
def boxes(rows, cuts, joint, n=N, warp=None):
    """Courses of blocks: rows = heights (sum 1), cuts = per row the sorted joints in 0..1. Gives block number and distance to the nearest joint in 0..1 of the picture."""
    y, x = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing='ij'); x, y = (x, y) if warp is None else ((x + warp[0]) % 1, (y + warp[1]) % 1); e = np.r_[0, np.cumsum(rows)]; r = np.clip(np.searchsorted(e, y, 'right') - 1, 0, len(rows) - 1); dy = np.minimum(y - e[r], e[r + 1] - y); num, d = np.zeros((n, n), int), np.ones((n, n)); k = 0
    for i, c in enumerate(cuts):
        q = r == i; c = np.asarray(c); j = np.searchsorted(c, x[q], 'right'); a = np.r_[c[-1] - 1, c, c[0] + 1]; num[q] = k + j % len(c); d[q] = np.minimum(x[q] - a[j], a[j + 1] - x[q]); k += len(c)
    return num, np.minimum(d, dy), k
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def brick(r):
    """Flemish bond (photo 226): stretcher and header take turns, 24 courses of 8 cm. Orange-red, the headers often burnt dark, few pale; thin joints, darker than the brick, for a light joint bleaches the wall from afar."""
    cuts = [np.sort((np.arange(10) // 2 / 5 + np.arange(10) % 2 * .134 + i % 2 * .1 + r.normal(0, .0014, 10) + .003) % 1) for i in range(24)]
    w = cloud(r, 20, 90) * .0007, cloud(r, 20, 90) * .0007; num, d, k = boxes(np.full(24, 1 / 24), cuts, 0, warp=w); d = d * SIZE['brick'] + cloud(r, 60, 300, p=.6) * .0008; inb = step(.0020, .0042, d); t, hue, z = r.normal(0, 1, k), r.normal(0, 1, k), r.random(k)
    c = np.concatenate(cuts); e = np.concatenate([np.r_[c_[1:], c_[0] + 1] - c_ for c_ in cuts]); head = e < .1; head = np.concatenate([np.roll(head[a:a + 10], 1) for a in range(0, k, 10)])          # boxes() numbers a brick by the joint at its right end
    b = np.array([.385, .124, .060]) * (1 + .13 * t[:, None]) * (1 + np.outer(hue, (.012, .07, .09))); red = z < np.where(head, .30, .10); b[red] *= (.64, .60, .74); black = z > np.where(head, .90, .965); b[black] *= (.38, .46, .66); pale = (z > .45) & (z < .56); b[pale] *= (1.28, 1.66, 1.8)
    g, s = cloud(r, 40, 400, p=.7), cloud(r, 3, 40); col = b[num] * (1 + .06 * g + .015 * s)[..., None]; mort = np.array([.50, .39, .29]) * (1 + .08 * g)[..., None]
    save('brick', mort * (1 - inb[..., None]) + col * inb[..., None], inb * .003 * (1 + .1 * t[num]) + g * .0002 + cloud(r, 100, 500, p=.3) * .00008, 1.)
def paving(r):
    """Pale limestone cubes, broken by hand, in diagonal rows: 6.8 cm from row to row, 8.3 cm along the row (spectrum of photo 084, laid flat with its camera). Joints tight, some full of sand, some washed out and dark."""
    n = 2048; C = lambda lo, hi, p=1.: cloud(r, lo, hi, n, p); w = SIZE['paving']; R, K = 25, 41; q = w / math.sqrt(2); P = q / R                # a row that leaves the picture on one side comes back in as another row, so it tiles at 45 degrees
    y, x = np.meshgrid((np.arange(n) + .5) / n * w, (np.arange(n) + .5) / n * w, indexing='ij'); s, t = (x - y) / math.sqrt(2), (x + y) / math.sqrt(2) + C(1, 5) * .003 + C(8, 40) * .0050 + C(40, 160) * .0012 + .075 * np.sin(2 * math.pi * x / w) + .045 * np.sin(4 * math.pi * y / w + 1.3); i = np.floor(t / P).astype(int); s = (s + np.floor_divide(i, R) * q + C(10, 60) * .0025 + C(40, 160) * .0012) % (2 * q); i = i % R; up = t / P - np.floor(t / P) - .5
    cut = np.sort((np.arange(K) + r.uniform(-.42, .42, (R, K)) + r.random((R, 1))) / K * 2 * q % (2 * q), 1); num, d = np.zeros((n, n), int), np.ones((n, n)); lean = r.normal(0, .011, (R, K + 1)); wide = r.uniform(-.0012, .0022, R * K)
    for k in range(R):
        m = i == k; c = cut[k]; a = np.r_[c[-1] - 2 * q, c, c[0] + 2 * q]; e = np.r_[lean[k, 0], lean[k, :K], lean[k, 0]]; j = np.searchsorted(c, s[m]); f = lambda j: s[m] - a[j] - e[j] * up[m]; j = np.clip(j - (f(j) < 0) + (f(np.minimum(j + 1, K + 1)) >= 0), 0, K); num[m] = k * K + (j - 1) % K; d[m] = np.minimum(f(j), -f(j + 1))
    row = (.5 - np.abs(up)) * P; h = .016; d = h - np.hypot(np.maximum(h - row, 0), np.maximum(h - d, 0)); d = d - wide[num] + C(80, 500, .5) * .0010; inb = step(.0026, .0068, d); k = R * K; t_, hue = r.normal(0, 1, k), r.normal(0, 1, k); tan, grey = r.random(k) < .035, r.random(k) < .07; g, s_, l = C(60, 700, .5), C(20, 90), C(1, 6)
    b = np.array([.585, .565, .535]) * (1 + .21 * t_[:, None]) * (1 + np.outer(hue, (.012, 0, -.02))); b[tan] *= (.93, .85, .74); b[grey] *= (.80, .81, .82); worn = step(.002, .016, d)[..., None]; col = b[num] * (.86 + .14 * worn) * (1 + .045 * g + .05 * s_ + .05 * l)[..., None] * (1 - .28 * step(.9, 2.4, C(3, 14) + .4 * s_))[..., None]
    sand = step(.1, 1.6, C(6, 60) + .5 * C(60, 300, .5))[..., None]; j = (np.array([.035, .033, .029]) * (1 - sand) + np.array([.13, .118, .10]) * sand) * (1 + .22 * g + .15 * s_)[..., None]
    save('paving', j * (1 - inb[..., None]) + col * inb[..., None], step(.0, .011, d) * .006 + s_ * .0006 + r.normal(0, .0012, k)[num] * inb, 1.)
def glaze(r):
    """Cream-white glaze: faint clouds, a net of hair cracks, a surface not quite flat."""
    n = N; p = r.random((1500, 2)); y, x = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing='ij'); x = (x + cloud(r, 6, 60) * .003).ravel(); y = (y + cloud(r, 6, 60) * .003).ravel(); d1, d2 = near2(p, x, y); crack = 1 - step(.0004, .0016, (d2 - d1).reshape(n, n)); crack *= step(-.6, 1.2, cloud(r, 2, 12)); c = cloud(r, 2, 14); g = cloud(r, 30, 200)
    col = np.array([.89, .89, .875]) * (1 + .02 * c + .012 * g)[..., None] * (1 - .045 * crack)[..., None]; save('glaze', col, c * .0009 + cloud(r, 8, 24) * .00022, 1.)
def near2(p, x, y, G=24, which=False):
    """Distances to the two nearest of the points p (and the number of the nearest), in a picture that tiles."""
    num = np.zeros(x.shape, int); cell = {}
    for i, (a, b) in enumerate(p): cell.setdefault((int(a * G), int(b * G)), []).append(i)
    d1, d2 = np.full(x.shape, 9.), np.full(x.shape, 9.); x, y = x % 1, y % 1; cx, cy = (x * G).astype(int), (y * G).astype(int); order = np.argsort(cx * G + cy, kind='stable'); key = (cx * G + cy)[order]; e = np.searchsorted(key, np.arange(G * G + 1))
    for c in range(G * G):
        q = order[e[c]:e[c + 1]]; i, j = divmod(c, G); ids = [k for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) for k in cell.get(((i + a) % G, (j + b) % G), [])]; near = [(p[k][0] + (i + a - (i + a) % G) / G, p[k][1] + (j + b - (j + b) % G) / G) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) for k in cell.get(((i + a) % G, (j + b) % G), [])]; P = np.array(near); D = np.hypot(x[q][:, None] - P[:, 0], y[q][:, None] - P[:, 1]); num[q] = np.array(ids)[D.argmin(1)]; D = np.partition(D, 1, 1); d1[q], d2[q] = D[:, 0], D[:, 1]
    return (d1, d2, num) if which else (d1, d2)
def planks(r, rows, lo, hi, size):
    cuts = []
    for _ in range(rows):
        c = [r.random() * lo / size]
        while c[-1] + lo / size < 1 + c[0] - lo / size * .6: c.append(c[-1] + r.uniform(lo, hi) / size)
        c = np.array(c); c = c[0] + (c - c[0]) / (c[-1] - c[0] + r.uniform(lo, hi) / size); cuts.append(np.sort(c % 1))
    return cuts
def slabs(r):
    """Roof: narrow strips of pale stone, 15 to 30 cm, in bays of 2.4 m between long straight joints, stained grey by rain (photos 015, 075, 078)."""
    w = r.uniform(.15, .30, 21); w /= w.sum(); cut = lambda: np.sort(np.r_[(0, .5), [a + r.uniform(.12, .38) for a in (0, .5) if r.random() < .8]]); num, d, k = boxes(w, [cut() for _ in w], 0); d = d * 4.8; x = (np.arange(N) + .5) / N; bay = np.minimum(np.minimum(x, 1 - x), abs(x - .5))[None] * 4.8
    inb = step(.002, .0065, d) * step(.004, .011, bay); t = r.normal(0, 1, k); v = r.normal(0, 1, k); s, g, f = cloud(r, 2, 20), cloud(r, 40, 400, p=.6), cloud(r, 8, 70); yy, xx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij'); w_ = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * ((np.hypot(xx / 14, yy / 160) <= 1) & (np.abs(yy) > 8))).real; w_ /= w_.std(); dirt = .75 * step(.2, 2.6, w_ + .35 * s + .3 * r.normal(0, 1, k)[num]) + .12 * step(.5, 2.5, f)
    col = np.array([.60, .575, .535]) * (1 + .07 * t[:, None] + np.outer(v, (.012, 0, -.018)))[num] * (1 + .04 * s + .05 * g)[..., None] * (1 - .46 * dirt)[..., None] * (1 - .10 * (1 - step(.0, .03, d)))[..., None]; save('slabs', col * inb[..., None] + np.array([.12, .11, .10]) * (1 - inb[..., None]), inb * .003 + g * .00022, 1.)
def lime(r):
    """Steps: pinkish grey limestone blocks 40 cm wide and 1.1 to 1.6 m long (photo 043). Clouds, veins and stains run through, so blocks differ little and no block is of one tone."""
    num, d, k = boxes(np.full(8, 1 / 8), planks(r, 8, 1.05, 1.6, 3.2), 0); d = d * 3.2; inb = step(.0012, .0032, d); t = 1.6 * r.normal(0, 1, k); w = r.normal(0, 1, k); y, x = np.meshgrid(np.arange(N), np.arange(N), indexing='ij'); own = (y + (r.integers(0, N, k))[num]) % N, (x + (r.integers(0, N, k))[num]) % N
    s, g, m = cloud(r, 2, 16)[own], cloud(r, 40, 400, p=.6), cloud(r, 10, 90)[own]; vein = lambda a: np.exp(-(cloud(r, 2, 40, p=1.3)[own] / a) ** 2) * step(-.2, 1.2, cloud(r, 2, 8)[own]); white, rust = vein(.045), vein(.06); stain = step(.3, 2.2, s + .6 * m)
    b = np.array([.655, .605, .575]) * (1 + .045 * t[:, None]) * (1 + np.outer(w, (.018, -.003, -.02))); col = b[num] * (1 + .06 * s + .05 * m + .03 * g)[..., None]; col = col * (1 - .24 * stain[..., None] * np.array([.88, 1.03, 1.0])) * (1 - .16 * rust[..., None] * np.array([.3, 1, 1.5])); col += (np.array([.76, .73, .70]) - col) * .38 * white[..., None]
    save('lime', col * inb[..., None] + np.array([.27, .24, .215]) * (1 - inb[..., None]), inb * .0018 + g * .00018 + m * .00025, 1.)
def stone(r):
    """White dressed stone of the roof edge and window surrounds: no joints (they are shapes), soft grey rain marks."""
    s, g, m = cloud(r, 2, 16), cloud(r, 50, 400, p=.6), cloud(r, 10, 90); col = np.array([.63, .615, .58]) * (1 + .05 * s + .03 * g)[..., None] * (1 - .07 * step(-.5, 3., m + .8 * s + .4 * g))[..., None]; save('stone', col, g * .0002 + m * .0002, 1.)
def paint(r):
    """Clean white paint on render: even, a few thin drips and small chips (photos 156, 214)."""
    y, x = np.meshgrid(np.arange(N) / N, np.arange(N) / N, indexing='ij'); g = cloud(r, 60, 300, p=.6); col = np.array([.66, .655, .635]) * (1 + .008 * cloud(r, 2, 12) + .012 * g)[..., None]
    for _ in range(26): a, b, l, w = r.random(), r.random(), r.uniform(.04, .22), r.uniform(.0015, .004); t = (y - b) % 1; d = np.abs((x - a + .5) % 1 - .5 + .0012 * g); col *= (1 - .11 * np.exp(-(d / w) ** 2) * np.clip(1 - t / l, 0, 1) * (t < l))[..., None]
    chip = step(2.9, 3.4, cloud(r, 30, 120, p=.3))[..., None]; save('paint', col * (1 - chip) + np.array([.34, .31, .27]) * chip, g * .0003 - chip[..., 0] * .0015, 1.)
def render(r):
    """Cream render of the boundary wall, coarse to the eye (photos 137, 218)."""
    g, f, c = cloud(r, 40, 160, p=.3), cloud(r, 100, 450, p=.2), cloud(r, 2, 10); save('render', np.array([.86, .80, .65]) * (1 + .015 * c + .014 * g + .008 * f)[..., None], g * .0007 + f * .0003, .3)
def resin(r):
    """Ochre floor of the footbridge: fine grain of coloured grit (photo 133)."""
    n = 512; g, f, c = cloud(r, 60, 250, n, .2), cloud(r, 8, 40, n), cloud(r, 1, 6, n); save('resin', np.array([.56, .40, .19]) * (1 + .16 * g + .04 * f + .03 * c)[..., None].clip(.6, 1.45), g * .0006, 1.)
def soil(r):
    """Garden ground: dry brown earth with grit and small pale stones (photo 156)."""
    n = 512; C = lambda lo, hi, p=1.: cloud(r, lo, hi, n, p); c, g, f = C(2, 12), C(30, 120, .5), C(60, 200, .3); peb = step(1.3, 1.9, g)[..., None]; col = np.array([.105, .068, .042]) * (1 + .22 * c + .25 * f)[..., None].clip(.4, 1.7); save('soil', col * (1 - peb) + np.array([.30, .26, .20]) * (1 + .15 * f)[..., None] * peb, peb[..., 0] * .012 + f * .003, 1.)
def painted(r):
    """Painted brick of the riverside house: one pale colour, courses of 8 cm seen only by their shallow joints (photo 218)."""
    n = 512; y, x = np.meshgrid((np.arange(n) + .5) / n * 16, (np.arange(n) + .5) / n * 5, indexing='ij'); d = np.minimum(np.minimum(y % 1, 1 - y % 1) * .08, np.minimum((x + np.floor(y) % 2 * .5) % 1, 1 - (x + np.floor(y) % 2 * .5) % 1) * .256 + .002); inb = step(.002, .006, d); c = cloud(r, 2, 14, n); g = cloud(r, 30, 150, n, .6); s = cloud(r, 5, 40, n); own = r.normal(0, 1, (16, 6))[np.floor(y).astype(int) % 16, np.floor(x + np.floor(y) % 2 * .5).astype(int) % 6]; flake = step(1.5, 2.1, s + .6 * g)[..., None]; damp = step(.2, 2.2, cloud(r, 2, 9, n) + .4 * s)[..., None]
    col = np.array([.82, .77, .64]) * (1 + .02 * c + .012 * g + .012 * own)[..., None] * (.95 + .05 * inb)[..., None] * (1 - .03 * damp * np.array([.8, 1, 1.25])); save('painted', col, inb * .0008 + g * .0002, 1.)
def marble(r):
    """Polished brown stone with dark veins on top of the low wall (photo 001)."""
    s, g, m = cloud(r, 1, 10, p=1.4), cloud(r, 40, 400, p=.6), cloud(r, 6, 60); v = sum(np.exp(-(cloud(r, 2, 60, p=1.5) / w) ** 2) * step(-.2, 1.4, cloud(r, 2, 9)) for w in (.02, .035)); col = np.array([.40, .315, .235]) * (1 + .10 * s + .05 * m + .02 * g)[..., None] * (1 - .55 * np.clip(v, 0, 1)[..., None] * np.array([.8, 1, 1.1])); save('marble', col, g * .00003, 1.)
def river(r):
    """Slope to the river: flat, angular pale slabs of 40 to 90 cm fitted together, thin dark joints (photo 171)."""
    n = N; p = np.array([((i + j % 2 * .5 + r.uniform(-.36, .36)) / 7, (j + r.uniform(-.34, .34)) / 9) for i in range(7) for j in range(9)] + [(a, b) for a, b in r.random((12, 2))]) % 1; y, x = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing='ij'); x, y = x + cloud(r, 3, 12) * .003 + cloud(r, 20, 90) * .0007, y + cloud(r, 3, 12) * .003 + cloud(r, 20, 90) * .0007
    d1, d2, num = (a.reshape(n, n) for a in near2(p, x.ravel(), y.ravel(), 6, True)); d = (d2 - d1) * 2; s, g, m = cloud(r, 3, 30), cloud(r, 40, 400, p=.6), cloud(r, 12, 100); inb = step(.006, .016, d + .003 * m); t, w = r.normal(0, 1, len(p)), r.normal(0, 1, len(p)); tilt = r.normal(0, .012, (len(p), 2))
    b = np.array([.60, .562, .49]) * (1 + .07 * t[:, None]) * (1 + np.outer(w, (.018, 0, -.028))); col = b[num] * (1 + .08 * s + .10 * g + .09 * m)[..., None] * (.88 + .12 * step(.01, .06, d))[..., None]; save('river', col * inb[..., None] + np.array([.24, .21, .17]) * (1 + .3 * g)[..., None] * (1 - inb[..., None]), step(.0, .03, d) * .018 + m * .0040 + g * .0018, 1.)
def grass(r):
    """Mown lawn from above: thousands of short blades in every direction, dry ones between them, thin places."""
    from PIL import ImageDraw
    a, h = Image.new('RGB', (N, N), (52, 66, 26)), Image.new('L', (N, N), 0); A, H = ImageDraw.Draw(a), ImageDraw.Draw(h); n = 34000; thin = cloud(r, 2, 9)
    for k in range(n):
        x, y = r.random(2) * N; l, w = r.uniform(9, 26), r.uniform(0, 6.283); u = k / n; dry = r.random() < .10 + .06 * thin[int(y), int(x)]; c = np.array([.20, .19, .085] if dry else [.105, .160, .042]) * (.5 + .7 * u) * r.uniform(.75, 1.25); c = tuple(int(v) for v in srgb(c) * 255)
        for ox in {0, N if x < 30 else 0, -N if x > N - 30 else 0}:
            for oy in {0, N if y < 30 else 0, -N if y > N - 30 else 0}: L = [(x + ox, y + oy), (x + ox + l * math.cos(w), y + oy + l * math.sin(w))]; A.line(L, c, 2); H.line(L, int(40 + 215 * u), 2)
    c = (np.asarray(a) / 255.) ** 2.2 * (1 + .07 * thin)[..., None]; save('grass', c, np.asarray(h) / 255., .008)
if __name__ == '__main__':
    want = sys.argv[1:] or [k for k in SIZE]
    for k in want:
        if k in TAKE: shutil.copy(HERE.parent / f'{TAKE[k]}_n.webp', TEX / f'{k}_n.webp'); a = np.asarray(Image.open(HERE.parent / f'{TAKE[k]}_c.webp').convert('RGB')) / 255; Image.fromarray((srgb(np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) * GAIN.get(k, 1.1)) * 255 + .5).astype(np.uint8)).save(TEX / f'{k}_c.webp', quality=88, method=6)
        else: globals()[k](np.random.default_rng(len(k) * 101 + ord(k[0])))
