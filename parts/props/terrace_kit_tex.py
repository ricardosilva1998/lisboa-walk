# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sheet of terrace_kit.py, drawn here, nothing from photos: tex/props_view.webp (1024 x 512). uv run -q --with numpy --with pillow python parts/props/terrace_kit_tex.py
Top half: a hill town painted on blue tiles (invented). Bottom: blue and white pattern, 4 x 4 tiles, repeats sideways and upwards; roller shutter; blank white glaze."""
import pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = np.random.default_rng(11); S = 3; W, H = 1024, 256
im = Image.new('RGB', (W * S, H * S)); d = ImageDraw.Draw(im); mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b))
WHITE, BLUE, DEEP = (222, 226, 224), (74, 104, 158), (30, 48, 100)
for y in range(H * S): d.line([(0, y), (W * S, y)], mix((150, 176, 212), WHITE, min(1, y / (H * S * .36))))
for _ in range(26): x, y, r = R.uniform(0, W * S), R.uniform(0, 60 * S), R.uniform(20, 70) * S; d.ellipse([x - r, y - r * .16, x + r, y + r * .16], fill=(214, 221, 226))
x = np.arange(0, W * S + 1, 8 * S); ridge = lambda base, amp, k: base + amp * (np.sin(x / (W * S) * k + k) + .5 * np.sin(x / (W * S) * k * 2.7))
def hill(top, col): d.polygon([*zip(x.tolist(), (top * S).tolist()), (W * S, H * S), (0, H * S)], fill=col)
hill(ridge(92, 8, 5), (150, 170, 202)); hill(ridge(104, 13, 7), (120, 144, 186))
top = ridge(116, 15, 8.5); hill(top, (104, 128, 172))
for row in range(9):      # houses row by row, larger towards the viewer
    y0, s = 112 + row * row * 1.75 + row * 5, 5 + row * 2.1
    for q in np.arange(-10, W, s * 1.25):
        w, h = s * R.uniform(.9, 1.7), s * R.uniform(.7, 1.5); px = q + R.uniform(-2, 2); py = y0 + R.uniform(-4, 4) + 8 * np.sin(q / W * 8.5 + 1); tone = mix(WHITE, (150, 172, 208), R.uniform(0, .75))
        d.rectangle([px * S, (py - h) * S, (px + w) * S, (py + 40) * S], fill=tone); d.polygon([((px - .6) * S, (py - h) * S), ((px + w * .5) * S, (py - h - s * .38) * S), ((px + w + .6) * S, (py - h) * S)], fill=mix(BLUE, DEEP, R.uniform(0, .7)))
        for i in range(int(w // (s * .42))):
            for j in range(int(h // (s * .5)) + 1): a, b = (px + (i + .35) * s * .42) * S, (py - h + (j + .28) * s * .5) * S; d.rectangle([a, b, a + s * .15 * S, b + s * .24 * S], fill=mix(BLUE, DEEP, R.uniform(.1, .9)))
        if R.random() < .10: r = s * R.uniform(.5, .9); d.ellipse([(px - r) * S, (py - r * .6) * S, (px + r) * S, (py + r) * S], fill=mix(BLUE, DEEP, .4))
def glaze(a, tile):      # tile joints, each tile a shade of its own, brush wash
    h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w]; t = R.uniform(.93, 1.03, (h // tile + 1, w // tile + 1))[yy // tile, xx // tile]; a = a * t[..., None]; j = (np.minimum(xx % tile, yy % tile) < 1); a[j] = a[j] * .45 + np.array([120, 116, 106]) * .55; return a
sheet = np.zeros((512, 1024, 3)); sheet[:256] = glaze(np.asarray(im.resize((W, H), Image.LANCZOS)).astype(float), 32)
# pattern: quarter motif of 64 px, mirrored so that four tiles make a flower and it repeats
q = Image.new('L', (64 * 8, 64 * 8), 0); g = ImageDraw.Draw(q); u = 8
g.pieslice([-26 * u, -26 * u, 26 * u, 26 * u], 0, 90, 235); g.pieslice([-19 * u, -19 * u, 19 * u, 19 * u], 0, 90, 60); g.pieslice([-10 * u, -10 * u, 10 * u, 10 * u], 0, 90, 215)
g.arc([20 * u, 20 * u, 88 * u, 88 * u], 180, 270, 255, 5 * u); g.arc([31 * u, 31 * u, 90 * u, 90 * u], 180, 270, 150, 3 * u); g.ellipse([26 * u, 26 * u, 38 * u, 38 * u], fill=255); g.ellipse([49 * u, 49 * u, 79 * u, 79 * u], fill=190)
for a, b in ((44, 9), (9, 44)): g.ellipse([(a - 9) * u, (b - 5) * u, (a + 9) * u, (b + 5) * u] if a > b else [(a - 5) * u, (b - 9) * u, (a + 5) * u, (b + 9) * u], fill=170)
k = np.asarray(q.resize((64, 64), Image.LANCZOS)) / 255.; k = np.block([[k, k[:, ::-1]], [k[::-1], k[::-1, ::-1]]]); k = np.tile(k, (2, 2))[..., None]; wash = np.asarray(Image.fromarray((R.random((26, 26)) * 255).astype('uint8')).resize((256, 256), Image.BICUBIC))[..., None] / 255.
sheet[256:512, :256] = glaze(np.array([216, 219, 214]) * (1 - k) + (np.array(BLUE) * wash + np.array([44, 66, 124]) * (1 - wash)) * k, 64)
yy = np.arange(256); r = .72 + .28 * np.sin(yy / 256 * np.pi * 2 * 14) ** 2; sheet[256:512, 256:512] = (r[:, None, None] * np.array([196, 200, 178]))
sheet[256:512, 512:768] = glaze(np.full((256, 256, 3), 222.), 64); sheet[256:512, 768:] = 235
out = pathlib.Path(__file__).resolve().parent / 'tex/props_view.webp'; Image.fromarray(np.clip(sheet, 0, 255).astype('uint8')).filter(ImageFilter.UnsharpMask(1, 40)).save(out, quality=84); print(out.stat().st_size)
