# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Own pictures, drawn by rule, no photo in them: tex/bank (pitched slabs of the river bank), tex/panel (tile picture of our own invention for the half-round wall), tex/lawn (small copy of parts/ccb's lawn).   ./run.sh paint.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from study import HERE, ROOT
N = 1024; R = np.random.default_rng(11); y, x = np.mgrid[:N, :N]/N
def noise(k, seed, o=4):
    r = np.random.default_rng(seed); s = 0
    for i in range(o): f = k*2**i; p = r.uniform(0, 6.28, 6); a = r.integers(-f, f + 1, (6, 2)); s = s + sum(np.sin(2*np.pi*(u*x + v*y) + q) for (u, v), q in zip(a, p))/2**i/6
    return s
def save(n, a, q=82): Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(HERE / f'tex/{n}.webp', quality=q)
n = 95; p = R.uniform(0, 1, (n, 2))      # 5 m wide: stones of half a metre, evened out a little so that sizes still differ
for _ in range(2): q = R.uniform(0, 1, (40000, 2)); t = cKDTree(p, boxsize=1.0000001); i = t.query(q)[1]; d = (q - p[i] + .5) % 1 - .5; p = (p + .8*np.stack([np.bincount(i, d[:, k], n)/np.maximum(np.bincount(i, minlength=n), 1) for k in (0, 1)], 1)) % 1
wx, wy = (x + .004*noise(6, 1)) % 1, (y + .004*noise(6, 2)) % 1; d, i = cKDTree(p, boxsize=1.0000001).query(np.stack([wx, wy], -1).reshape(-1, 2), 2); gap = (d[:, 1] - d[:, 0]).reshape(N, N); i = i[:, 0].reshape(N, N)
tone = R.uniform(.86, 1.08, (n, 1))*np.array([(196, 186, 166), (188, 180, 164), (202, 190, 166), (180, 172, 160)], float)[R.integers(0, 4, n)]; k = np.clip((gap - .004)/.008, 0, 1)[..., None]
c = tone[i]*(1 + .07*noise(10, 3) + .05*noise(40, 4, 2))[..., None]; c = c*k + np.array((92, 84, 68))*(1 + .15*noise(20, 5))[..., None]*(1 - k); save('bank_c', c)
h = np.clip(gap/.02, 0, 1)**.6*1. + .10*noise(16, 6) + .06*noise(50, 7, 2) + R.uniform(-.15, .15, n)[i]; gy, gx = [(np.roll(h, -1, a) - np.roll(h, 1, a))*2.6 for a in (0, 1)]; nn = np.stack([-gx, gy, np.ones_like(h)], -1); nn /= np.linalg.norm(nn, axis=-1)[..., None]; save('bank_n', (nn*.5 + .5)*255, 80)
Image.open(ROOT / 'parts/ccb/tex/lawn_c.webp').resize((1024, 1024), 3).save(HERE / 'tex/lawn_c.webp', quality=78); Image.open(ROOT / 'parts/ccb/tex/lawn_n.webp').resize((1024, 1024), 3).save(HERE / 'tex/lawn_n.webp', quality=70)
W, H = 1280, 640; im = Image.new('RGB', (W, H), (206, 214, 206)); g = ImageDraw.Draw(im)      # sea, quay, sun and sails: nothing of the real artist's picture
g.rectangle([0, 0, 420, H], fill=(120, 168, 150)); g.rectangle([420, 0, 830, 330], fill=(184, 204, 214)); g.polygon([(830, 0), (W, 0), (W, 420), (760, 420)], fill=(62, 92, 168)); g.rectangle([420, 330, W, 520], fill=(226, 200, 104)); g.rectangle([0, 520, W, H], fill=(44, 70, 150))
for a in range(0, W, 90): g.arc([a - 60, 500, a + 60, 600], 190, 350, fill=(210, 222, 226), width=9); g.arc([a - 20, 560, a + 80, 650], 190, 350, fill=(112, 170, 170), width=8)
g.ellipse([560, 70, 720, 230], fill=(236, 186, 70), outline=(196, 120, 50), width=8); g.polygon([(930, 400), (930, 90), (1090, 400)], fill=(232, 232, 220), outline=(30, 44, 110), width=8); g.polygon([(910, 400), (910, 150), (800, 400)], fill=(206, 220, 226), outline=(30, 44, 110), width=8); g.polygon([(780, 415), (1130, 415), (1070, 490), (840, 490)], fill=(150, 62, 60), outline=(30, 44, 110), width=8)
for a in range(5): g.polygon([(30 + 78*a, 500), (30 + 78*a, 300 - 26*(a % 3)), (66 + 78*a, 250 - 26*(a % 3)), (102 + 78*a, 300 - 26*(a % 3)), (102 + 78*a, 500)], fill=[(226, 206, 130), (214, 222, 214), (70, 128, 116)][a % 3], outline=(28, 60, 90), width=6)
im = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float); yy, xx = np.mgrid[:H, :W]; T = 20; r = np.random.default_rng(2); im = im*r.uniform(.9, 1.08, (H//T + 1, W//T + 1, 1))[yy//T, xx//T]*(1 + .06*np.sin(xx/9. + 3*np.sin(yy/31.)))[..., None]; im[(xx % T < 1.5) | (yy % T < 1.5)] = (190, 192, 186); save('panel_c', im)
s = Image.new('RGB', (1500, 500)); [s.paste(Image.open(HERE / f'tex/{f}.webp').resize(z), o) for f, z, o in (('bank_c', (500, 500), (0, 0)), ('bank_n', (500, 500), (500, 0)), ('panel_c', (500, 250), (1000, 0)), ('lawn_c', (250, 250), (1000, 250)))]; s.save(HERE / 'cache/tex.jpg')


def rib():
    """Ribbed sheet of the canopy, 1 m: six ribs, a screw line, a little dirt."""
    from PIL import Image
    n = 256; x = np.arange(n)/n; w = np.abs(((x*6) % 1) - .5)*2; R = np.random.default_rng(4); c = .55 + .32*np.clip(w*3 - .8, 0, 1) - .22*np.exp(-((w - .42)/.09)**2); a = np.repeat(c[None], n, 0) + R.normal(0, .012, (n, n)); a[126:130] *= .82
    Image.fromarray((np.clip(a, 0, 1)[..., None]*(255, 253, 248)).astype('u1')).save(HERE / 'tex/rib_c.webp', quality=88)
rib()
