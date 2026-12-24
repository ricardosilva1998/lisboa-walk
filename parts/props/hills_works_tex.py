# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sheet for hills_works.py, drawn here, nothing from photos: tex/props_works.webp (colour), hills_works.json (cells as u0, v0, u1, v1, and letters).
uv run -q --with numpy --with pillow python parts/props/hills_works_tex.py"""
import json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
TEX = pathlib.Path(__file__).resolve().parent / 'tex'; W, H, S = 1024, 512, 4; R = np.random.default_rng(8); CELL, GLYPH = {}, {}
sheet = Image.new('RGB', (W, H), (245, 245, 243)); FONTS = '/System/Library/Fonts/Supplemental/'; font = lambda n, s: ImageFont.truetype(FONTS + n, s * S)
RED, YELLOW, BLACK, WHITE, BLUE = (178, 24, 20), (246, 186, 20), (22, 22, 24), (244, 244, 240), (24, 62, 148)
uv = lambda x, y, w, h, p=1.5: [round(q, 5) for q in ((x + p) / W, 1 - (y + h - p) / H, (x + w - p) / W, 1 - (y + p) / H)]
def noise(h, w, k): return np.asarray(Image.fromarray((R.random((max(2, h // k), max(2, w // k))) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) / 255.
def put(name, x, y, im):
    if im.mode != 'RGB': im = im.convert('RGB')
    sheet.paste(im, (x, y)); CELL[name] = uv(x, y, *im.size)
def big(w, h, c): im = Image.new('RGB', (w * S, h * S), c); d = ImageDraw.Draw(im); return im, d
small = lambda im: im.resize((im.width // S, im.height // S), Image.LANCZOS)
P = lambda *p: [(x * S, y * S) for x, y in p]

# letters of the tiled signs: cobalt brush paint on white glaze, thinner where the brush was dry
CH, EM, x, y = 84, 60, 2, 0; f = font('Georgia Bold.ttf', EM); ink = Image.new('L', (W, 256), 0)
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZÇÃÁÂÉÊÍÓÔÕÚ0123456789.-ªº'":
    w = math.ceil(f.getlength(c) / S)
    if x + w + 10 > W: x, y = 2, y + CH
    im = Image.new('L', ((w + 8) * S, CH * S), 0); ImageDraw.Draw(im).text((4 * S, 64 * S), c, 255, f, anchor='ls'); ink.paste(small(im), (x, y))
    GLYPH[c] = [round(w / EM, 4), [round((x + 4) / W, 5), round((x + 4 + w) / W, 5)], [round(1 - (y + CH - 2) / H, 5), round(1 - (y + 2) / H, 5)]]; x += w + 10
assert y + CH <= 256, y
def brush(ink): a = np.asarray(ink.filter(ImageFilter.GaussianBlur(.6))) / 255. * (.80 + .20 * noise(ink.height, ink.width, 7)); return Image.fromarray((np.array(WHITE) * (1 - a[..., None]) + np.array(BLUE) * a[..., None]).astype('uint8'))
sheet.paste(brush(ink), (0, 0))

# road works: warning triangles (yellow, for temporary signs), round signs, panels; made up from the public road code
def triangle():
    im, d = big(192, 168, RED); d.polygon(P((26, 153), (166, 153), (96, 32)), YELLOW); return im, d
im, d = triangle(); d.ellipse(P((98, 66), (112, 80)), BLACK); d.line(P((103, 82), (90, 108)), BLACK, 11 * S); d.line(P((90, 106), (102, 124), (100, 144)), BLACK, 7 * S); d.line(P((89, 106), (80, 126), (72, 144)), BLACK, 7 * S)
d.line(P((101, 88), (110, 102), (120, 104)), BLACK, 5 * S); d.line(P((98, 98), (134, 126)), BLACK, 3 * S); d.polygon(P((118, 146), (152, 146), (138, 126)), BLACK); put('works', 0, 256, small(im))
im, d = triangle(); d.line(P((78, 146), (78, 118), (86, 104), (86, 74)), BLACK, 6 * S); d.line(P((122, 146), (122, 128), (108, 108), (108, 74)), BLACK, 6 * S); put('narrow', 192, 256, small(im))
im, d = big(160, 160, BLUE); d.ellipse(P((3, 3), (157, 157)), outline=WHITE, width=3 * S); d.line(P((48, 48), (100, 100)), WHITE, 17 * S); d.polygon(P((122, 122), (68, 114), (114, 68)), WHITE); put('keep_right', 384, 256, small(im))
im, d = big(160, 160, RED); d.ellipse(P((18, 18), (142, 142)), YELLOW); d.text((80 * S, 81 * S), '30', BLACK, font('Arial Bold.ttf', 72), anchor='mm'); put('limit', 544, 256, small(im))
for name, y, words in (('detour', 256, ['DESVIO']), ('walk', 344, ['PASSAGEM', 'DE PEÕES'])):
    im, d = big(256, 80, YELLOW); d.rectangle(P((3, 3), (253, 77)), outline=BLACK, width=3 * S)
    for i, t in enumerate(words): d.text((88 * S, (40 + (i - (len(words) - 1) / 2) * 30) * S), t, BLACK, font('Arial Bold.ttf', 26 if len(words) > 1 else 34), anchor='mm')
    d.line(P((180, 40), (222, 40)), BLACK, 9 * S); d.polygon(P((244, 40), (214, 20), (214, 60)), BLACK); put(name, 704, y, small(im))
im, d = big(256, 64, WHITE)      # slanting stripes, four to a cell: ends fit together
for i in range(-2, 5): d.polygon(P((i * 64, 64), (i * 64 + 32, 64), (i * 64 + 96, 0), (i * 64 + 64, 0)), RED)
put('stripes', 0, 432, small(im))
n = np.clip(.80 + .22 * noise(80, 128, 20) - .16 * (R.random((80, 128)) > .94) - .10 * noise(80, 128, 5), 0, 1); put('stone', 256, 432, Image.fromarray((n[..., None] * np.array([255, 250, 238])).clip(0, 255).astype('uint8')))
put('blank', 400, 432, Image.fromarray(((.93 + .07 * noise(64, 64, 6))[..., None] * np.array([250, 250, 250])).astype('uint8')))
# border of the tiled signs: runs along the edge, outside at the top
def mono(w, h): im = Image.new('L', (w * S, h * S), 0); return im, ImageDraw.Draw(im)
im, d = mono(64, 64); d.rectangle(P((0, 6), (64, 13)), 255); d.rectangle(P((0, 55), (64, 57)), 230); d.arc(P((0, 14), (64, 74)), 180, 360, 210, 4 * S); d.ellipse(P((26, 33), (38, 45)), 235); d.ellipse(P((-6, 27), (6, 39)), 190); d.ellipse(P((58, 27), (70, 39)), 190); put('band', 480, 432, brush(small(im)))
im, d = mono(64, 64); d.line(P((9, 64), (9, 9), (64, 9)), 255, 7 * S); d.line(P((56, 64), (56, 56), (64, 56)), 230, 2 * S); [d.ellipse(P((33 + 12 * math.cos(t) - 8, 33 + 12 * math.sin(t) - 8), (33 + 12 * math.cos(t) + 8, 33 + 12 * math.sin(t) + 8)), 205) for t in np.arange(4) * math.tau / 4]; d.ellipse(P((28, 28), (38, 38)), 60); put('corner', 560, 432, brush(small(im)))
im, d = big(96, 64, (240, 236, 220)); d.text((48 * S, 34 * S), '1,99', BLACK, font('Arial Bold.ttf', 34), anchor='mm'); put('price', 640, 432, small(im))
sheet.save(TEX / 'props_works.webp', quality=88, method=6); (TEX / 'hills_works.json').write_text(json.dumps(dict(cells=CELL, glyphs=GLYPH), ensure_ascii=False)); print((TEX / 'props_works.webp').stat().st_size)
