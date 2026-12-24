# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One shared sheet for details.py, drawn here, nothing from photos: tex/props_detail.webp (colour + cut-out alpha), props_detail_n.webp (relief), details.json (cells as u0, v0, u1, v1).
uv run -q --with numpy --with pillow python parts/props/details_tex.py"""
import json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
TEX = pathlib.Path(__file__).resolve().parent / 'tex'; N = 1024; R = np.random.default_rng(5); S = 4
col = np.ones((N, N, 3)); alpha = np.ones((N, N)); height = np.zeros((N, N)); CELL, GLYPH = {}, {}
F = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÇÃÁÂÉÊÍÓÔÕÚ0123456789.-ªº'"

def noise(h, w, k):
    a = Image.fromarray((R.random((max(2, h // k), max(2, w // k))) * 255).astype('uint8')).resize((w, h), Image.BICUBIC); return np.asarray(a) / 255.
def uv(x, y, w, h, pad=1.5): return [round(q, 5) for q in ((x + pad) / N, 1 - (y + h - pad) / N, (x + w - pad) / N, 1 - (y + pad) / N)]
def big(w, h, v=0): im = Image.new('L', (w * S, h * S), v); return im, ImageDraw.Draw(im)
def small(im): return np.asarray(im.resize((im.width // S, im.height // S), Image.LANCZOS)) / 255.
def put(name, x, y, c, a=None, z=None):
    h, w = c.shape[:2]; col[y:y + h, x:x + w] = c if c.ndim == 3 else c[..., None]; CELL[name] = uv(x, y, w, h)
    if a is not None: alpha[y:y + h, x:x + w] = a
    if z is not None: height[y:y + h, x:x + w] = z

# letters: dark on light, then light on dark. A letter's quad is as wide as its advance, so the plate has no overlapping faces
CW, CH = 48, 64; font = ImageFont.truetype(F, 50 * S)
for i, ch in enumerate(CHARS):
    im, d = big(CW, CH); adv = min(CW - 4, font.getlength(ch) / S); d.text(((CW - adv) / 2 * S, 55 * S), ch, 255, font, anchor='ls'); ink = small(im); x, y = i % 21 * CW, i // 21 * CH
    put('_', x, y, 1 - .90 * ink, z=-1.2 * ink); put('_', x, y + 192, .10 + .90 * ink, z=1.0 * ink); x0 = (CW - adv) / 2
    GLYPH[ch] = [round(adv / 50, 4), [round((x + x0) / N, 5), round((x + x0 + adv) / N, 5)], [[round(1 - (y + o + CH - 2) / N, 5), round(1 - (y + o + 2) / N, 5)] for o in (0, 192)]]
del CELL['_']

# cast iron: height drives colour, so pits hold dirt
def iron(z): s = z.shape[0]; n = noise(s, s, 3) * .5 + noise(s, s, 24) * .5; rub = np.clip(z, 0, 1); return np.clip((.45 + .30 * rub) * (.75 + .5 * n), 0, 1)[..., None] * np.array([1.05, 1., .94])
g = np.mgrid[0:256, 0:256] - 127.5; yy, xx = g; r = np.hypot(xx, yy); ang = np.arctan2(yy, xx)
z = ((np.abs((xx + yy) % 22 - 11) > 4) & (np.abs((xx - yy) % 22 - 11) > 4)).astype(float); z[r > 96] = 0; z[(r > 100) & (r < 108)] = 1; z[r >= 108] = 0; z[r > 113] = .9; z[(np.abs(r - 60) < 9) & (np.abs(np.sin(ang)) < .12)] = 0
blur = lambda a, k=1.: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(k))) / 255.
z = blur(z); put('cover_round', 0, 384, iron(z), z=z * 2)
e = np.maximum(np.abs(xx), np.abs(yy)); z = ((np.abs(xx % 20 - 10) > 3) & (np.abs(yy % 20 - 10) > 3)).astype(float); z[e > 104] = 0; z[(e > 110) & (e < 118)] = 1; z[e > 121] = .9; z[(np.abs(np.abs(xx) - 78) < 5) & (np.abs(yy) < 14)] = 0; z = blur(z); put('cover_square', 256, 384, iron(z), z=z * 2)
slot = (np.abs(yy % 26 - 13) < 6.5) & (np.abs(xx) < 104) & (np.abs(yy) < 110) & (np.abs(xx) > 7); z = blur(1 - slot.astype(float)); c = iron(z); c[slot] = .025; put('grate', 512, 384, c, z=z * 2)
# plastic crate wall: ribs and holes
im, d = big(256, 256, 255)
for i in range(7):
    for j in range(4): d.rounded_rectangle([(14 + i * 33) * S, (66 + j * 44) * S, (39 + i * 33) * S, (98 + j * 44) * S], 5 * S, fill=0)
d.rounded_rectangle([88 * S, 18 * S, 168 * S, 44 * S], 9 * S, fill=0); a = small(im); put('lattice', 768, 384, .72 + .28 * blur(a, 3), a)
# bicycle wheel: spokes only, tyre and rim are geometry
im, d = big(256, 256)
for i in range(28):
    t = i * math.tau / 28; q = t + (.95 if i % 2 else -.95); d.line([(128 + 11 * math.cos(q)) * S, (128 + 11 * math.sin(q)) * S, (128 + 126 * math.cos(t)) * S, (128 + 126 * math.sin(t)) * S], 255, round(1.9 * S))
d.ellipse([117 * S, 117 * S, 139 * S, 139 * S], 255); put('spokes', 0, 640, np.full((256, 256), .62), small(im))
# a clump of round leaves; a clump of flower heads (white, coloured by the mesh)
def clump(n, size, base, spread, petals=0):
    rgb = Image.new('RGB', (256 * S, 256 * S), tuple(int(v * 200) for v in base)); al, da = big(256, 256); dr = ImageDraw.Draw(rgb)
    for i in range(n):
        t, q = R.uniform(0, math.tau), spread * math.sqrt(R.random()); x, y = (128 + q * math.cos(t)) * S, (132 + q * math.sin(t)) * S; s = size * R.uniform(.7, 1.25) * S; k = R.uniform(.80, 1.) if petals else R.uniform(.55, 1.15) * (.6 + .4 * i / n); c = tuple(int(min(255, v * k * 255)) for v in base)
        if petals:
            for j in range(petals): w = R.uniform(0, math.tau); u = s * R.uniform(.1, .9); k2 = R.uniform(.72, 1.05); b = [x + u * math.cos(w) - s * .34, y + u * math.sin(w) - s * .34, x + u * math.cos(w) + s * .34, y + u * math.sin(w) + s * .34]; da.ellipse(b, 255); dr.ellipse(b, tuple(int(v * k2) for v in c))
        else:
            b = [x - s, y - s * .85, x + s, y + s * .85]; da.ellipse(b, 255); dr.ellipse(b, c); w = R.uniform(0, math.tau); v = tuple(int(q_ * .72) for q_ in c)
            for j in range(5): dr.line([x, y, x + s * .8 * math.cos(w + j * 1.05), y + s * .7 * math.sin(w + j * 1.05)], v, S)
    return np.asarray(rgb.resize((256, 256), Image.LANCZOS)) / 255., small(al)
put('leaves', 256, 640, *clump(85, 17, (.40, .56, .22), 104)); put('flowers', 512, 640, *clump(9, 25, (.98, .98, .98), 92, 34))
t = np.arange(256); weave = .5 + .25 * np.sin(t * math.tau / 4)[None] + .25 * np.sin(t * math.tau / 4)[:, None]; put('burlap', 768, 640, np.clip((.80 + .20 * weave) * (.8 + .3 * noise(256, 256, 20)), 0, 1), z=weave * .35)
put('plain', 0, 896, .93 + .07 * noise(128, 128, 6) - .10 * np.clip(noise(128, 128, 32) - .6, 0, 1))
# invented number plate, labels beside bells
im = Image.new('RGB', (256 * S, 56 * S), (238, 238, 232)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 24 * S, 56 * S], (28, 60, 150)); d.text((140 * S, 28 * S), '00-XX-00', (22, 22, 24), ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 42 * S), anchor='mm'); put('numplate', 128, 896, np.asarray(im.resize((256, 56), Image.LANCZOS)) / 255.)
im = Image.new('L', (256 * S, 56 * S), 235); d = ImageDraw.Draw(im)
for i in range(4): d.line([(12 + i * 62) * S, 30 * S, (30 + i * 62 + R.uniform(8, 26)) * S, (30 + R.uniform(-3, 3)) * S], 60, 5 * S)
put('label', 384, 896, small(im))

TEX.mkdir(exist_ok=True); im = Image.fromarray((np.dstack([col, alpha]).clip(0, 1) * 255).round().astype('uint8'), 'RGBA'); im.save(TEX / 'props_detail.webp', quality=86, method=6, exact=True)
gy, gx = np.gradient(height); n = np.dstack([-gx * 1.3, gy * 1.3, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2)[..., None]; Image.fromarray(((n * .5 + .5) * 255).round().astype('uint8')).save(TEX / 'props_detail_n.webp', quality=82, method=6)
(TEX / 'details.json').write_text(json.dumps(dict(cells=CELL, glyphs=GLYPH), ensure_ascii=False)); print({f.name: f.stat().st_size for f in TEX.glob('*detail*')})
