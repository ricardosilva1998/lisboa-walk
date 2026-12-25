# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of beds.py, drawn here: tex/trees_beds_leaf.webp (1024 x 512, cut-out) and tex/beds_soil.webp + beds_soil_n.webp (1024 = 2 m, repeats). uv run -q --with numpy --with scipy --with pillow python parts/props/beds_tex.py"""
import math, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
R = np.random.default_rng(21); OUT = pathlib.Path(__file__).resolve().parent / 'tex'; S = 3; im = Image.new('RGBA', (1024 * S, 1024 * S)); d = ImageDraw.Draw(im); col = lambda c, k: tuple(int(min(255, max(0, v * k))) for v in c[:3]) + (255,)
def strap(x, w, h, back, rib, edge=None):      # blade from the foot (bottom) to a point at the top
    y = np.linspace(0, 1, 60); half = w / 2 * np.clip(np.minimum(.62 + y * 1.6, (1 - y) * 3.2 + .02), 0, .96) * S; cx, H = (x + w / 2) * S, h * S
    for k, c in ((1., edge or back), (.62 if edge else .97, back)): d.polygon([(cx - q * k, H * (1 - t)) for q, t in zip(half, y)] + [(cx + q * k, H * (1 - t)) for q, t in zip(half[::-1], y[::-1])], fill=col(c, 1))
    for i in range(9): o = (i - 4) / 4.6; d.line([(cx + o * q, H * (1 - t)) for q, t in zip(half, y)], fill=col(back, R.uniform(.86, 1.12)), width=S)
    d.line([(cx, H), (cx, H * .06)], fill=col(rib, 1), width=2 * S)
strap(4, 56, 508, (128, 150, 74), (164, 184, 108)); strap(68, 56, 508, (94, 116, 76), (122, 144, 100)); strap(132, 56, 508, (126, 152, 84), (152, 176, 108), (232, 232, 196))
# big paddle leaf, torn between the side veins
X, W, H = 200, 176, 508; t = np.linspace(0, 1, 90); half = W / 2 * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .55 * .97
for s in (-1, 1):
    i = 0
    while i < 88:
        n = int(R.integers(4, 13)); j = min(89, i + n); slip = lambda k: 14 * (half[k] / 88)      # each lobe hangs a little towards the foot
        d.polygon([((X + W / 2) * S, H * (1 - t[i]) * S)] + [((X + W / 2 + s * half[k]) * S, (H * (1 - t[k]) - slip(k)) * S) for k in range(i, j + 1)] + [((X + W / 2) * S, H * (1 - t[j]) * S)], fill=col((108, 134, 72), R.uniform(.86, 1.12)))
        for k in range(i, j, 1): d.line([((X + W / 2) * S, H * (1 - t[k]) * S), ((X + W / 2 + s * half[k] * .96) * S, (H * (1 - t[k]) - slip(k)) * S)], fill=col((108, 134, 72), R.uniform(.78, 1.15)), width=S)
        i = j + (R.random() < .45)
d.line([((X + W / 2) * S, H * S), ((X + W / 2) * S, 12 * S)], fill=(168, 184, 112, 255), width=5 * S)
# stalk
for x in range(384, 512): d.line([(x * S, 0), (x * S, 508 * S)], fill=col((118, 112, 78), .8 + .3 * math.sin((x - 384) / 128 * math.pi) + R.uniform(-.08, .08)), width=S)
for y in range(0, 508, 1): 
    if y % 40 < 4: d.line([(384 * S, y * S), (512 * S, (y + 6) * S)], fill=(74, 64, 46, 255), width=3 * S)
d.rectangle((384 * S, 436 * S, 512 * S, 512 * S), fill=(0, 0, 0, 0))      # one spider tuft from the side, 206 px a metre
for _ in range(13):
    a, e, bend, L = R.uniform(0, 6.28), R.uniform(.6, 1.3), R.uniform(1.3, 1.9), R.uniform(.24, .34); x, z, p = 0., 0., []
    for k in range(13): p.append((x, max(z, .004), .017 * min(1, .6 + k / 10, (12.4 - k) / 5))); g = e - bend * (k / 12) ** 1.4; x += math.cos(g) * math.cos(a) * L / 12; z += math.sin(g) * L / 12
    for k, c in ((1., (232, 232, 196)), (.58, (126, 152, 84))): c = col(c, R.uniform(.8, 1.05)); [d.polygon([((448 + 206 * (q[0] + o * q[2] * k)) * S, (508 - 206 * (q[1] + h * q[2] * k)) * S) for q, o, h in ((p[i], -.7, -.7), (p[i], .7, .7), (p[i + 1], .7, .7), (p[i + 1], -.7, -.7))] , fill=c) for i in range(12)]
def leaf(cx, cy, a, l, w, c): p = [(math.cos(a) * u * l - math.sin(a) * v * w, math.sin(a) * u * l + math.cos(a) * v * w) for u, v in ((0, 0), (.25, .42), (.55, .5), (.85, .25), (1, 0), (.85, -.25), (.55, -.5), (.25, -.42))]; d.polygon([((cx + q[0]) * S, (cy + q[1]) * S) for q in p], fill=c); d.line([(cx * S, cy * S), ((cx + math.cos(a) * l * .9) * S, (cy + math.sin(a) * l * .9) * S)], fill=tuple(int(v * 1.12) if v < 220 else v for v in c[:3]) + (255,), width=S)
for k in range(2):      # sprigs of small leaves, foot at the bottom middle
    ox = 516 + k * 254; 
    for b in range(9):
        a0 = -math.pi / 2 + (b - 4) * .30 + R.uniform(-.1, .1); L = R.uniform(150, 232) * (1 - .06 * abs(b - 4)); px, py = ox + 126, 246
        for j in range(13):
            u = (j + 1) / 13; x, y = px + math.cos(a0) * L * u, py + math.sin(a0) * L * u + 18 * u * u * abs(b - 4) / 4
            if u > .05:
                for s in (-1, 1): leaf(x, y, a0 + s * R.uniform(.6, 1.2), R.uniform(24, 36) * (1.1 - .4 * u), R.uniform(15, 21), col((118, 138, 76), R.uniform(.62, 1.22) * (.72 + .4 * u)))
def plane_leaf(cx, cy, r, a, c):
    p = []
    for k in range(5):
        m = a + (k - 2) * 1.02; q = r * (1. if k == 2 else .88 if k in (1, 3) else .6)
        for da, f in ((-.42, .50), (-.22, .74), (-.10, .80), (0, 1), (.10, .80), (.22, .74)): p.append((cx + math.cos(m + da) * q * f, cy + math.sin(m + da) * q * f))
    p.append((cx - math.cos(a) * r * .22, cy - math.sin(a) * r * .22)); d.polygon([(x * S, y * S) for x, y in p], fill=c); d.line([(cx * S, cy * S), ((cx - math.cos(a) * r * .75) * S, (cy - math.sin(a) * r * .75) * S)], fill=col(c, .75), width=2 * S)
    for k in range(5): m = a + (k - 2) * 1.02; d.line([(cx * S, cy * S), ((cx + math.cos(m) * r * .6) * S, (cy + math.sin(m) * r * .6) * S)], fill=col(c, .8), width=S)
for k in range(2):      # fallen leaves
    for i in range(9): plane_leaf(516 + 254 * k + 34 + (i % 3) * 90 + R.uniform(-10, 10), 258 + 36 + (i // 3) * 88 + R.uniform(-10, 10), R.uniform(24, 36), R.uniform(0, 6.3), col([(160, 98, 48), (188, 130, 62), (130, 78, 44), (178, 146, 74), (112, 74, 48), (150, 120, 58)][int(R.integers(6))], R.uniform(.85, 1.12)))
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(float)[:512]; solid = a[..., 3] > 100      # colour runs out past the cut edge, no dark rims
ix = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][tuple(ix)]; Image.fromarray(a.astype('uint8'), 'RGBA').save(OUT / 'trees_beds_leaf.webp', quality=86, exact=True)
# ---- earth: crumbs of several sizes, damp and dry patches, bits of leaf and straw; wraps round
N = 1024; blur = lambda q, s: nd.gaussian_filter(q, s, mode='wrap'); noise = lambda s: (lambda q: (q - q.mean()) / q.std())(blur(R.random((N, N)), s)); h = np.zeros((N, N))
for size, count, high in ((15, 260, 1.), (9, 1300, .62), (5, 5200, .36), (3, 14000, .2)):
    for x, y, r, q in zip(R.integers(0, N, count), R.integers(0, N, count), R.uniform(.6, 1.3, count) * size, R.uniform(.6, 1.2, count)):
        k = int(r) + 1; g = np.arange(-k, k + 1); e = R.uniform(.65, 1.); w = R.uniform(0, 3.1); X_, Y_ = np.meshgrid(g, g); u, v = X_ * math.cos(w) + Y_ * math.sin(w), (-X_ * math.sin(w) + Y_ * math.cos(w)) / e; b = np.sqrt(np.clip(1 - (u * u + v * v) / r / r, 0, 1)) * high * q; I = np.ix_((y + g) % N, (x + g) % N); h[I] = np.maximum(h[I], b)
h = h + .10 * noise(2) + .16 * noise(26); shade = np.clip((h - blur(h, 7)) * 1.5, -1, 1); damp = np.clip(.5 + .15 * noise(70), 0, 1)[..., None]
c = np.array((88, 70, 51)) * damp + np.array((122, 101, 76)) * (1 - damp); c = c * (1 + .34 * shade[..., None] + .05 * noise(1.2)[..., None]); c = c * (1 + .05 * noise(12)[..., None] * np.array((1, .85, .6)))
q = Image.fromarray(np.clip(c, 0, 255).astype('uint8')); e = ImageDraw.Draw(q)
for _ in range(420):
    x, y, w, l = R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.3), R.uniform(3, 13); k = [(158, 124, 78), (92, 62, 40), (176, 148, 100)][int(R.integers(3))]
    for dx in (-N, 0, N):
        for dy in (-N, 0, N): e.line([(x + dx, y + dy), (x + dx + math.cos(w) * l, y + dy + math.sin(w) * l)], fill=k, width=int(R.integers(1, 3)))
q.save(OUT / 'beds_soil.webp', quality=82); gx, gy = (nd.sobel(blur(h, .8), axis=k, mode='wrap') for k in (1, 0)); n = np.stack([-gx * .55, gy * .55, np.ones((N, N))], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype('uint8')).save(OUT / 'beds_soil_n.webp', quality=88)
print({f: (OUT / f).stat().st_size for f in ('trees_beds_leaf.webp', 'beds_soil.webp', 'beds_soil_n.webp')}, 'mean', np.asarray(q).mean((0, 1)).round())
