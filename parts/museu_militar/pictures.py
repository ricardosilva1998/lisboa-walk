# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two drawn pictures (nothing copied from photos). tex/iron_c.webp: balcony rail with crossed arrows and emblem (upper half, 2.2 x 1.0 m), window grille (lower left, 1.46 x 1.58 m), white bars of the small upper windows (lower right, 1.4 x .9 m) with the emblem alone above them. tex/tiles_c.webp: blue and white tiled dado of the yard, 6 x 3 m.
uv run -q --with pillow --with numpy python parts/museu_militar/pictures.py"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = pathlib.Path(__file__).resolve().parent / 'tex'; K = 2; N = 1024 * K
im = Image.new('RGBA', (N, N), (22, 25, 24, 0)); D = ImageDraw.Draw(im); IRON, GOLD, WHITE = (22, 26, 25, 255), (62, 54, 38, 255), (205, 205, 198, 255)
sx, sy = N / 2.2, N / 2 / 1.0; P = lambda x, z: (x * sx, (1 - z) * sy); W = lambda m: max(2, round(m * sx))
def ln(a, b, w=.02, c=IRON): D.line([P(*a), P(*b)], fill=c, width=W(w))
def ring(x, z, r, w=.016, c=IRON, fill=None): D.ellipse([x * sx - r * sx, (1 - z) * sy - r * sy, x * sx + r * sx, (1 - z) * sy + r * sy], outline=c, width=W(w), fill=fill)
for z in (.03, .12, .97): ln((0, z), (2.2, z), .028)
for x in (.02, .40, 1.80, 2.18): ln((x, .03), (x, .97), .026)
for a, b in ((.40, 1.10), (1.10, 1.80)): ln((a, .12), (b, .97), .024); ln((a, .97), (b, .12), .024)
for a, b in ((.02, .40), (1.80, 2.18)): ln((a, .12), (b, .97)); ln((a, .97), (b, .12)); ring((a + b) / 2, .545, .085, .03, IRON, GOLD)
for x in (.75, 1.45): ring(x, .545, .10, .03, IRON, GOLD)
for x in np.arange(.13, 2.15, .13): ln((x, .03), (x, .12), .014)
def emblem(X, Z, U, light):
    """Cast trophy round (0, 0), about 1 wide and 1.05 high: cuirass with skirt and crested helmet before flags and spears. X, Z: to pixels; U: pixels in one unit."""
    c = [tuple(int(min(255, a * light)) for a in q) + (255,) for q in ((40, 36, 28), (66, 57, 40), (92, 79, 53), (122, 104, 68))]; p = lambda q, k: D.polygon([(X(x), Z(z)) for x, z in q], fill=c[k]); w = lambda k: max(2, round(U * k)); l = lambda a, b, t, k: D.line([(X(a[0]), Z(a[1])), (X(b[0]), Z(b[1]))], fill=c[k], width=w(t)); o = lambda x, z, a, b, k: D.ellipse([X(x - a), Z(z + b), X(x + a), Z(z - b)], fill=c[k])
    for s in (-1, 1):
        for i, (a, r) in enumerate(((.42, .56), (.72, .56), (1.02, .56), (1.32, .55))):
            e, u = math.sin(a) * s, math.cos(a); q = lambda d, v: (e * d + u * v * s, u * d - e * v * s); l(q(.1, 0), q(r, 0), .025, 0); p([q(r - .02, -.03), q(r + .08, 0), q(r - .02, .03)], 3)      # spear
            p([q(r - .06, 0), q(r - .10, .13), q(r - .20, .09), q(r - .30, .14), q(r - .34, 0)], 1 + i % 2); l(q(r - .10, .12), q(r - .30, .13), .014, 0)      # its flag
        l((s * .08, -.38), (s * .42, -.24), .07, 1); l((s * .30, -.30), (s * .43, -.235), .09, 2); o(s * .22, -.33, .10, .09, 0); o(s * .22, -.32, .07, .06, 2)      # shields and barrels at the foot
    p([(-.17, .20), (.17, .20), (.21, .08), (.14, -.12), (-.14, -.12), (-.21, .08)], 1); p([(-.13, .18), (.13, .18), (.15, .07), (.10, -.08), (-.10, -.08), (-.15, .07)], 2); l((-.12, .15), (.10, -.05), .03, 3); l((-.15, .0), (.15, .0), .014, 0)
    [p([(x - .025, -.11), (x + .025, -.11), (x * 1.25 + .03, -.32), (x * 1.25 - .03, -.32)], 2 + i % 2) for i, x in enumerate(np.linspace(-.12, .12, 5))]; l((-.14, -.115), (.14, -.115), .03, 0); o(0, .30, .085, .10, 2); p([(-.055, .27), (.055, .27), (.04, .20), (-.04, .20)], 0); p([(-.13, .33), (-.10, .43), (0, .50), (.11, .44), (.15, .32), (.08, .39), (-.06, .39)], 3)
emblem(lambda x: P(1.10 + x * .56, 0)[0], lambda z: P(0, .50 + z * .56)[1], .56 * sx, .8)
for s in (-1, 1):      # heads and feathers of the crossed arrows
    for x, z, dx, dz in ((1.10 + s * .66, .925, s * .63, .76), (1.10 + s * .64, .185, s * .63, -.76)): D.polygon([P(x + dx * .09, z + dz * .09), P(x - dx * .09 - dz * .06, z - dz * .09 + dx * .06), P(x - dx * .04, z - dz * .04), P(x - dx * .09 + dz * .06, z - dz * .09 - dx * .06)], fill=IRON)
H = N // 2      # lower half: grille and white bars
for i in range(7): x = H * (i + .5) / 7; D.line([(x, H), (x, N)], fill=IRON, width=round(H * .024 / 1.46))
for i in range(9): z = H + H * (i + .5) / 9; D.line([(0, z), (H, z)], fill=IRON, width=round(H * .024 / 1.58))
B0 = H + round(H * .4)      # white bars below, the emblem alone above them (over the sign at the gate)
emblem(lambda x: H * 1.5 + x * H * .31, lambda z: H * 1.2 - z * H * .31, H * .31, 1.35)
for i in range(1, 7): x = H + H * i / 7; D.line([(x, B0), (x, N)], fill=WHITE, width=round(H * .028 / 1.4))
for i in range(1, 5): z = B0 + (N - B0) * i / 5; D.line([(H, z), (N, z)], fill=WHITE, width=round(H * .028 / .9))
im = im.resize((1024, 1024), Image.LANCZOS); im.save(OUT / 'iron_c.webp', quality=90, exact=True)

w, h = 1024, 512; r = np.random.default_rng(7); t = Image.new('RGB', (w, h), (226, 230, 232)); D = ImageDraw.Draw(t); blue = lambda k: tuple(int(a * (1 - k) + b * k) for a, b in zip((226, 230, 232), (38, 70, 140)))
D.rectangle([0, h - 70, w, h], fill=blue(.55)); D.rectangle([0, h - 78, w, h - 70], fill=blue(.95))
for c in (256, 768):      # two framed pictures with scrolls, clouds and trees
    D.polygon([(c - 215, 410), (c - 215, 160), (c - 150, 105), (c - 60, 95), (c, 40), (c + 60, 95), (c + 150, 105), (c + 215, 160), (c + 215, 410)], fill=blue(.35), outline=blue(.95), width=7); D.polygon([(c - 185, 395), (c - 185, 175), (c - 130, 130), (c + 130, 130), (c + 185, 175), (c + 185, 395)], fill=blue(.10), outline=blue(.8), width=4)
    for _ in range(26): x, y, q = c + r.uniform(-165, 165), r.uniform(290, 385), r.uniform(10, 38); D.ellipse([x - q, y - q * .6, x + q, y + q * .5], fill=blue(r.uniform(.3, .85)))
    for _ in range(12): x, y, q = c + r.uniform(-150, 150), r.uniform(165, 260), r.uniform(14, 40); D.ellipse([x - q, y - q * .3, x + q, y + q * .3], fill=blue(r.uniform(.08, .28)))
t = t.filter(ImageFilter.GaussianBlur(.8)); a = np.asarray(t, float)
g = np.ones((h, w)); s = w / 6 * .14      # 14 cm tiles, every one its own tone, thin joints
for i in range(int(h / s) + 1):
    for j in range(int(w / s) + 1): y0, y1, x0, x1 = (int(q * s) for q in (i, i + 1, j, j + 1)); g[y0:y1, x0:x1] *= r.uniform(.94, 1.03); g[y0:y0 + 1, x0:x1] *= .8; g[y0:y1, x0:x0 + 1] *= .8
Image.fromarray(np.clip(a * g[..., None], 0, 255).astype('uint8')).save(OUT / 'tiles_c.webp', quality=88)
