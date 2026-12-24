# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures all shops of the street share, after REVIEW1 (findings 4, 5, 15, 17): pale stone, wear of gold and of paint, leaded glass, the houses opposite for the panes. Painted from noise and own drawing, no photo. 40 s.
uv run -q --with numpy --with pillow python parts/carmo_streets/looks.py      -> tex/stone2_*, wear_*, leaded2, mirror"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = pathlib.Path(__file__).resolve().parent / 'tex'; up = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
def noise(n, sx, sy, seed):      # soft patches sx by sy pixels, mean 0, spread 1, closes at the edges
    fx, fy = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)); f = np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))) * np.exp(-((fx * sx) ** 2 + (fy * sy) ** 2) * 5); v = np.fft.ifft2(f).real; return ((v - v.mean()) / v.std())[..., None].astype(np.float32)
def normals(h, k): h = h[..., 0]; dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, 1, 0) - np.roll(h, -1, 0); q = np.stack([-dx * k, -dy * k, np.ones_like(h)], -1); return q / np.linalg.norm(q, axis=-1, keepdims=True) * .5 + .5
save = lambda x, name, n=None, q=86: (lambda im: (im.resize((n, n), Image.LANCZOS) if n else im).save(OUT / f'{name}.webp', quality=q, method=4))(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)))
def stone(n=2048):      # Lioz as in photos 25 and 88: pale, slightly pink, cloudy; 3.37 m a picture, so pores stay under 3 mm
    N = lambda *a: noise(n, *a); c = np.array((.866, .845, .838)) + N(300, 260, 1) * np.array((.016, .015, .016)) + N(60, 45, 2) * np.array((.018, .016, .015)) + N(9, 7, 3) * .012 + N(1.6, 1.6, 4) * .016 - .16 * up(N(2.2, 2.2, 14), 2.7, 3.4)
    c = c - np.exp(-(N(150, 100, 5) / .03) ** 2) * up(N(110, 110, 6), .2, 1.4) * np.array((.035, .045, .05)); c = c * (1 - .08 * up(N(9, 300, 7) + .8 * N(40, 700, 8), .5, 3.0)) * (1 - .10 * up(N(150, 260, 9), -.2, 2.2)); save(c, 'stone2_color'); M = 1024; Q = lambda *a: noise(M, *a); save(normals(Q(1.3, 26, 15) * (.55 + .30 * up(Q(120, 90, 16), -1, 1)) + Q(1.2, 1.2, 4) * .22 + Q(40, 40, 11) * .8 - 3.2 * up(Q(2.4, 2.4, 13), 2.6, 3.1), .20), 'stone2_normal', None, 84)      # 1.12 m a picture: upright tooling every 4 mm, small pits (88)
    r = np.clip(.66 + .05 * N(6, 6, 12) + .03 * N(1.6, 1.6, 4), .4, .95); save(np.concatenate([np.ones_like(r), r, 0 * r], -1), 'kerbstone_orm', 512); save(normals(N(1.6, 1.6, 4) * .55 + N(7, 7, 3) * .7 + N(40, 40, 11) * 1.2 - 4 * up(N(4, 4, 13), 2.5, 3.1), .16), 'kerbstone_normal', 1024, 84); print('stone sRGB', c.mean((0, 1)).round(3))
def kerb(n=1024):      # kerb slabs, 2.4 m a picture: cream, blotched, chewing gum, chips with their own shade, grey run marks (photos 25, 63)
    N = lambda *a: noise(n, *a); r = np.random.default_rng(12); c = np.array((.86, .815, .73)) * (1 + .055 * N(120, 90, 61) + .035 * N(22, 18, 62) + .02 * N(1.4, 1.4, 63)); c = c * (1 - .24 * up(N(46, 38, 64) + .6 * N(9, 9, 65), .5, 2.6) * np.array((.9, 1., 1.12))); Y, X = np.mgrid[:n, :n]
    for k in range(64):
        x, y, s = *r.uniform(0, n, 2), r.uniform(4, 9) if k < 26 else r.uniform(2, 5); a, e = r.uniform(0, 3.14), r.uniform(.5, 1); u, v = (X - x + n / 2) % n - n / 2, (Y - y + n / 2) % n - n / 2; d = np.hypot(u * math.cos(a) + v * math.sin(a), (v * math.cos(a) - u * math.sin(a)) / e) / s + .16 * N(5, 5, 66)[..., 0]; m = np.clip((1 - d) * s * .5, 0, 1)[..., None] * (.75 if k < 26 else .4); c = c * (1 - m) + np.array((.30, .29, .28) if k < 26 else (.55, .50, .43)) * m
    save(c, 'kerb2_color', q=84)
def wear(n=512):      # one small picture for gold, one for paint: colour factor and roughness (green) with metal (blue)
    N = lambda *a: noise(n, *a)
    hollow, rub, fine = up(N(14, 14, 21) + 1.2 * N(60, 60, 22), -.6, 2.6), up(N(14, 14, 23), .4, 1.8), N(1.4, 1.4, 24)
    save(np.array((1., 1., 1.)) * (.93 + .07 * rub + .015 * fine) * (1 - hollow * np.array((.20, .26, .32))), 'gold_color'); r = .26 + .20 * hollow - .05 * rub + .02 * fine; save(np.concatenate([np.ones_like(r), r, .94 - .10 * hollow], -1), 'gold_orm')
    streak, dust, chip = up(N(5, 90, 31), .5, 2.6), up(N(60, 60, 32), -.3, 2.0), up(N(6, 6, 33) + .5 * N(40, 40, 34), 2.3, 2.9)
    save(np.clip(.86 + .05 * streak + .07 * dust + .02 * N(1.4, 1.4, 35), 0, 1) * np.ones(3) - chip * np.array((.10, .13, .16)), 'paint_color'); r = .34 + .10 * dust + .12 * streak + .2 * chip + .02 * N(1.4, 1.4, 36); save(np.concatenate([np.ones_like(r), r, np.zeros_like(r)], -1), 'paint_orm')
def leaded(w=2048, h=256):      # eight fields, 2.5 to 1: laurel spray, bow, yellow ground; no two the same. Lead lines 1 cm on a .2 m strip: 12 pixels
    rng = np.random.default_rng(8); im = Image.new('RGB', (w, h)); f = w // 8
    for i in range(8):
        t = Image.new('RGB', (f, h), [(222, 160, 44), (232, 184, 84), (214, 138, 34), (228, 178, 66)][i % 4]); d = ImageDraw.Draw(t); lead = (22, 24, 20); W = 7
        for x in np.sort(rng.uniform(.12, .88, 3)) * f: d.line([(x, 0), (x + rng.uniform(-26, 26), h)], fill=lead, width=W)
        for y in rng.uniform(.15, .85, 2) * h: d.line([(0, y), (f, y + rng.uniform(-24, 24))], fill=lead, width=W)
        for _ in range(3): x0, y0 = rng.uniform(0, f - 50), rng.uniform(0, h - 50); ImageDraw.floodfill(t, (int(x0), int(y0)), [(240, 206, 120), (176, 146, 44), (236, 168, 60)][int(rng.integers(3))], thresh=20) if t.getpixel((int(x0), int(y0))) != lead else None
        mid = h * (.5 + rng.uniform(-.06, .06)); bow = f * rng.uniform(.42, .58)
        for k in range(16):
            u = (k + .5) / 16 * f * .94 + f * .03; e = -1 if u < bow else 1; s = rng.uniform(.8, 1.15); a = math.radians(rng.uniform(22, 48)) * (1 if k % 2 else -1); L, B = 62 * s, 15 * s; ax = np.array((e * math.cos(a), math.sin(a))); nx = np.array((-ax[1], ax[0])); q = [tuple(np.array((u, mid)) + ax * L * p + nx * B * math.sin(math.pi * p ** .85) * g) for g, ps in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for p in ps]
            d.polygon(q, fill=[(74, 108, 34), (112, 132, 46), (58, 88, 34), (140, 142, 52)][int(rng.integers(4))]); d.line(q + q[:1], fill=lead, width=4); d.line([q[0], q[8]], fill=(28, 74, 26), width=2)
        for e in (-1, 1): q = [(bow, mid), (bow + e * 26, mid - 74), (bow + e * 5, mid - 82), (bow - e * 6, mid)]; d.polygon(q, fill=(126, 62, 92)); d.line(q + q[:1], fill=lead, width=4); q = [(x, 2 * mid - y) for x, y in q]; d.polygon(q, fill=(108, 48, 78)); d.line(q + q[:1], fill=lead, width=4)
        d.rectangle([0, 0, f - 1, h - 1], outline=lead, width=W); im.paste(t, (i * f, 0))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), np.float32) / 255; x = np.linspace(-1, 1, h)[:, None, None]; a = a * (1.05 - .30 * x ** 2) * (1 + .05 * np.repeat(np.repeat(noise(512, 6, 6, 41)[:h], 4, 1), 1, 0)); save(a, 'leaded2')
def mirror(n=1024):      # the east fronts as a pane shows them: 24 m along the street, 24 m high from the pavement, sky above. Colours of data/houses.json, windows on their floors
    im = Image.new('RGB', (n, n), (196, 208, 222)); d = ImageDraw.Draw(im); m = n / 24; Y = lambda z: n - z * m; x = 0.; rng = np.random.default_rng(4)
    for width, wall, top, bays, rail in ((10.2, (178, 170, 154), 21.0, 4, 1), (6.6, (226, 224, 216), 19.4, 3, 0), (7.2, (206, 168, 104), 20.2, 3, 1)):
        d.rectangle([x * m, Y(top), (x + width) * m, n], fill=wall); d.rectangle([x * m, Y(top + .35), (x + width) * m, Y(top - .25)], fill=(208, 200, 186)); d.polygon([(x * m, Y(top + .35)), ((x + .8) * m, Y(top + 2.4)), ((x + width - .8) * m, Y(top + 2.4)), ((x + width) * m, Y(top + .35))], fill=(150, 92, 66))
        for i in range(bays):
            c = x + (i + .5) * width / bays; d.rectangle([(c - 1.0) * m, Y(3.5), (c + 1.0) * m, n], fill=(196, 186, 170)); d.rectangle([(c - .85) * m, Y(3.3), (c + .85) * m, n], fill=[(74, 66, 52), (120, 98, 62), (52, 56, 58)][int(rng.integers(3))]); d.rectangle([(c - .85) * m, Y(3.3), (c + .85) * m, Y(2.85)], fill=[(120, 34, 30), (222, 216, 200), (34, 62, 52)][int(rng.integers(3))])
            for z, h in ((4.7, 2.5), (8.7, 2.3), (12.5, 2.0), (16.0, 2.1)):
                d.rectangle([(c - .82) * m, Y(z + h + .2), (c + .82) * m, Y(z - .12)], fill=(212, 204, 190)); d.rectangle([(c - .6) * m, Y(z + h), (c + .6) * m, Y(z)], fill=(58, 66, 74)); d.rectangle([(c - .6) * m, Y(z + h), (c + .6) * m, Y(z + h * .62)], fill=(92, 104, 116)); d.line([(c * m, Y(z + h)), (c * m, Y(z))], fill=(224, 222, 212), width=4); [d.line([((c - .6) * m, Y(z + h * q)), ((c + .6) * m, Y(z + h * q))], fill=(224, 222, 212), width=3) for q in (.33, .66)]
                if rail and z in (4.7, 16.0) or z == 4.7: d.rectangle([(c - .95) * m, Y(z), (c + .95) * m, Y(z - .16)], fill=(186, 178, 164)); [d.line([((c - .95 + q * .118) * m, Y(z + .95)), ((c - .95 + q * .118) * m, Y(z))], fill=(38, 44, 42), width=2) for q in range(17)]; d.line([((c - .95) * m, Y(z + .95)), ((c + .95) * m, Y(z + .95))], fill=(38, 44, 42), width=4)
        x += width
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255; z = np.linspace(24, 0, n)[:, None, None]; save((a.mean() + (a - a.mean()) * .72) * (.62 + .38 * up(z, 9.5, 11.5)) * (1 + .03 * noise(n, 40, 40, 51)), 'mirror', q=80)      # the late sun reaches the upper floors only
if __name__ == '__main__': stone(); kerb(); wear(); leaded(); mirror(); print({p: (OUT / f'{p}.webp').stat().st_size // 1000 for p in ('stone2_color', 'stone2_normal', 'gold_color', 'gold_orm', 'paint_color', 'paint_orm', 'leaded2', 'mirror')})
