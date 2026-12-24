# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the ground, made from the project's own sheets (road, calcada) and from noise: tex_ground/*.webp, 5 s.
uv run -q --with numpy --with pillow python parts/figueira/ground_tex.py"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; OUT = HERE / 'tex_ground'; OUT.mkdir(exist_ok=True); rng = np.random.default_rng(1971)
def read(p, size=None, box=None):
    im = Image.open(PARTS / p).convert('RGB'); im = im.crop(box) if box else im; return im.resize(size, Image.LANCZOS) if size else im
def save(name, a, q): (a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))).save(OUT / f'{name}.webp', quality=q, method=6); print(name, (OUT / f'{name}.webp').stat().st_size // 1024, 'kB')
def noise(h, w, wl, r=rng):      # periodic, mean 0, spread 1, features about wl pixels wide
    k = np.hypot(np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]) * wl; n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * k * np.exp(-k * k), (h, w)); return (n - n.mean()) / n.std()
srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def normal(h, m):      # height in metres, m metres a pixel; rows count downwards in a picture
    n = np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1)) / (2 * m), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * m), np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5

# ---------- setts: the road's sheet without its silted gutter rows 27 to 29, so that it can repeat (33 rows, 7.5 x 3.4375 m)
for k, q in (('base', 74), ('normal', 62)):
    im = read(f'road/tex/sett_{k}.webp'); w, h = im.size; r = h / 36; a = Image.new('RGB', (w, round(33 * r))); top = im.crop((0, 0, w, round(6 * r))); a.paste(top, (0, 0)); a.paste(im.crop((0, round(9 * r), w, h)), (0, round(6 * r))); save('sett_' + k[0], a.resize((2048, 1024), Image.LANCZOS), q)      # row 0 is at the bottom of the picture
# ---------- plain calcada and single limestone setts: smaller files of the same sheets
save('field_b', read('calcada_square/tex/field_color.webp'), 56); save('field_n', read('calcada_square/tex/field_normal.webp', (1536, 1536)), 56)
save('white_b', read('road/tex/white_base.webp', (512, 512)), 80); save('white_n', read('road/tex/white_normal.webp', (512, 512)), 70)
# asphalt, 3.4 x 3.4 m (photo 88): dark binder, fine pale chips that show more where it is worn, thin cracks with dusty edges, one crazed patch
for _ in range(4): noise(512, 512, 3)      # numbers the first asphalt drew: the pictures below stay as they were
ra = np.random.default_rng(88); N = 1024; nz = lambda wl: noise(N, N, wl, ra); worn = np.clip(.5 + .36 * nz(230) + .08 * nz(60), 0, 1); fine = nz(2.6); chips = np.clip((nz(4.2) + .55 * fine - 1.75 + .75 * worn) / .5, 0, 1)
im = Image.new('L', (3 * N, 3 * N)); pen = ImageDraw.Draw(im)
def crack(x, y, way, n, w):      # wanders on in short steps, now and then a side branch
    for _ in range(n):
        way += ra.normal(0, .34); u, v = x + 15 * np.cos(way), y + 15 * np.sin(way); way += .10 * np.sin(way0 - way)
        for i in range(-1, 3):
            for j in range(-1, 3): pen.line([(x + i * N, y + j * N), (u + i * N, v + j * N)], fill=255, width=int(ra.integers(max(1, w - 1), w + 2)))
        x, y = u, v
        if n > 25 and ra.random() < .05: crack(x, y, way + ra.choice([-1, 1]) * ra.uniform(.6, 1.2), int(ra.integers(6, 16)), 1)
for x, y, way0, n in ((120, 0, 1.55, 74), (640, 300, 1.7, 40), (0, 610, .1, 34)): crack(x, y, way0, n, 2)
line = np.asarray(im.crop((N, N, 2 * N, 2 * N)).filter(ImageFilter.GaussianBlur(.8)), float) / 255; soft = np.asarray(im.filter(ImageFilter.GaussianBlur(7)).crop((N, N, 2 * N, 2 * N)), float) / 255
y, x = np.mgrid[0:N, 0:N].astype(np.float32); d1 = np.full((N, N), 1e9, np.float32); d2 = d1.copy()      # crazing: borders of cells about 13 cm wide
for a, b in ra.uniform(0, N, (640, 2)): u, v = np.abs(x - a), np.abs(y - b); d = np.hypot(np.minimum(u, N - u), np.minimum(v, N - v)); d2 = np.minimum(d2, np.maximum(d, d1)); d1 = np.minimum(d1, d)
craze = np.clip(1.6 - (d2 - d1) / 1.3, 0, 1) * np.clip((nz(170) - 1.05) * 2.2, 0, 1); cut = np.clip(line + .8 * craze, 0, 1)
g = .074 * (1 + .16 * fine + .11 * nz(7) + .035 * nz(60)) * (1 + .16 * worn) + .085 * chips * (.45 + .55 * worn) + .035 * np.clip(soft * 3, 0, 1) * (1 - line); g = g * (1 - .78 * cut)
save('asphalt_b', srgb(np.clip(g, .008, 1)[..., None] * np.array([1.0, .985, .965])), 60)
h = .0024 * fine + .0026 * chips - .006 * cut + .0008 * nz(60); h = h.reshape(512, 2, 512, 2).mean((1, 3)); save('asphalt_n', normal(h, 3.4 / 512), 62)

# ---------- dark grey slabs of the middle, 0.45 x 0.30 m, joints broken by half (3.6 x 3.6 m)
S, M = 1024, 3.6 / 1024; y, x = np.mgrid[0:S, 0:S] * M + M / 2; wob = lambda s: s * noise(S, S, 30) + s * .5 * noise(S, S, 8)
row = np.floor(y / .30).astype(int); sh = rng.uniform(-.05, .05, 12)[row] + (row % 2) * .225; u = (x + sh) % 3.6; col = np.floor(u / .45).astype(int); sid = row * 8 + col; e = np.minimum(np.minimum(u % .45, .45 - u % .45), np.minimum(y % .30, .30 - y % .30)) + wob(.0006)
pick = lambda s, m=0: rng.normal(m, s, 96)[sid]; joint = np.clip((e - .0025) / .003, 0, 1); lum = .175 * np.exp(pick(.10)) * np.where(rng.random(96)[sid] < .06, .72, 1); hue = pick(.016)
grain = 1 + .07 * noise(S, S, 3) + .07 * noise(S, S, 14) + .05 * noise(S, S, 60); arr = 1 + .22 * np.clip(1 - np.abs(e - .009) / .006, 0, 1) * np.clip(.5 + noise(S, S, 25), 0, 1); spots = np.where(noise(S, S, 11) > 2.75, 1.35, 1)      # worn arrises, chewing gum
c = np.stack([lum * (.965 + hue), lum, lum * (1.03 - hue)], -1) * (grain * arr * spots)[..., None]; jc = np.array([.042, .040, .036]) * (1 + .5 * np.clip(noise(S, S, 50), -1, 2))[..., None]; c = c * joint[..., None] + jc * (1 - joint[..., None])
save('slab_b', srgb(c), 80); save('slab_n', normal(.004 * np.clip(e / .008, 0, 1) ** .6 + pick(.0008) + pick(.006) * (u % .45 - .22) + pick(.006) * (y % .3 - .15) + .00016 * noise(S, S, 4) + .0002 * noise(S, S, 16), M), 70)

# ---------- 16 worked stones, each 512 x 256 px with its own joint: cells 0-5 cream, 6-10 pinkish lioz, 11-15 grey-white kerb limestone. Grain from the corner's lioz sheet
L = lin(np.asarray(read('calcada/tex/lioz_color.webp')) / 255.); L = L / L.mean((0, 1)); hh, ww = L.shape[:2]; C, H = np.zeros((1024, 2048, 3)), np.zeros((1024, 2048)); y, x = np.mgrid[0:256, 0:512]
for k in range(16):
    j, i = k // 4 * 256, k % 4 * 512; a, b = rng.integers(0, hh - 256), rng.integers(0, ww - 512); g = L[a:a + 256, b:b + 512]; g = g[:, ::-1] if k % 2 else g
    tint = np.array([.50, .455, .385] if k < 6 else [.475, .365, .305] if k < 11 else [.43, .405, .36]) * rng.uniform(.9, 1.08); n = [noise(256, 512, w) for w in (4, 18, 70, 160)]
    e = np.minimum(np.minimum(x, 511 - x), np.minimum(y, 255 - y)) + 1.1 * n[1] + .6 * n[0]; edge = np.clip((e - 2.5) / 3, 0, 1); chip = np.clip(1 - e / 13, 0, 1) * np.clip(n[1] - .9, 0, 1.5)
    s = tint * g ** .8 * (1 + .05 * n[0] + .05 * n[1] + .06 * n[2] + .05 * n[3])[..., None]; s = s * (1 - .30 * np.clip(n[2] + .5 * n[1] - 1.1, 0, 1.4))[..., None] * np.array([1, .985, .96]) ** np.clip(n[3], 0, 2)[..., None]; s = s * (1 - .35 * chip)[..., None] * (1 - .16 * np.clip(1 - e / 30, 0, 1))[..., None]
    if 6 <= k < 11: v = np.clip(1 - np.abs(noise(256, 512, 60) + .3 * n[1]) / .07, 0, 1); s = s * (1 + v[..., None] * np.array([.10, .14, .18]))      # pale veins
    C[j:j + 256, i:i + 512] = s * edge[..., None] + np.array([.075, .068, .058]) * (1 - edge[..., None]); H[j:j + 256, i:i + 512] = .004 * np.clip(e / 9, 0, 1) ** .5 - .003 * chip + .00022 * n[0] + .0004 * n[1]
save('stone_b', srgb(C), 80); save('stone_n', normal(H, .0021), 68)

# ---------- iron: left a round lamp or lid (0.30 m), right a floor grating (0.6 m); rail: across u 0 to 1 = outer edge to inner lip, 0.115 m
y, x = (np.mgrid[0:256, 0:256] + .5) / 256 - .5; r = np.hypot(x, y); n = noise(256, 256, 5); m = noise(256, 256, 40); ring = (r > .40) & (r < .49); glass = r < .37; c = np.where(ring, .20, np.where(glass, .13, .055)) * (1 + .12 * n + .15 * m); c = np.where(r < .5, c, .10)
bar = np.abs((x * 256) % 16 - 8) < 4.5; cross = np.abs((y * 256) % 64 - 32) < 4; frame = (np.maximum(abs(x), abs(y)) > .465); on = bar | cross | frame; g = np.where(on, .15 * (1 + .15 * n + .2 * m), .012); A = np.concatenate([c, g], 1); HH = np.concatenate([.002 * ring + .001 * glass, .006 * on], 1)
save('iron_b', srgb(A[..., None] * np.array([1.03, 1, .95])), 80); save('iron_n', normal(HH, .0016), 70)
u = (np.arange(64) + .5) / 64 * .115; n = noise(512, 64, 6); m = noise(512, 64, 90); head, groove, lip, bed = u < .058, (u >= .058) & (u < .093), (u >= .093) & (u < .109), (u < .003) | (u > .112)      # head 58 mm, groove 35 mm, lip 16 mm
shine = np.exp(-((u - .036) / .010) ** 2); c = np.where(head, .070 + .085 * shine, np.where(groove, .010, .055))[None] * (1 + .06 * n + .07 * m); c = np.where(bed[None], .05, c); warm = np.where(head | lip, 1 - .8 * shine, 0)[None, :, None] * np.array([.14, 0, -.14]) * (1 + .5 * m[..., None])
save('rail_b', srgb(c[..., None] * (1 + warm)), 84); ro = np.where(head, .80 - .22 * shine, np.where(groove, .97, .85))[None] + .03 * n; me = np.where(head | lip, .25, 0)[None] * np.ones_like(n); save('rail_r', np.stack([np.ones_like(n), ro, me], -1), 80)
h = np.where(head, .004 * np.clip(np.minimum(u, .058 - u) / .006, 0, 1), np.where(groove, -.012, .002)); save('rail_n', normal(np.tile(h, (512, 1)), .0018), 80)
