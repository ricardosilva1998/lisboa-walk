# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures drawn for the park (no photo pixels): front (tile picture, doors, windows of the pavilion), water. Called by build.py."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
# places in the picture 'front': left, top, right, bottom (0..1); build.py lays them on the walls
AT = dict(azulejo=(0, 0, .39, .5), door=(.41, 0, .72, .375), window=(.74, 0, .99, .43), side=(.41, .39, .645, .8), glazed=(0, .57, .39, .98), gate=(.66, .45, .99, .98))
def front(to, n=1536):
    r = np.random.default_rng(11); im = Image.new('RGB', (n, n), (228, 224, 212)); d = ImageDraw.Draw(im); R = lambda k: [int(v * n) for v in AT[k]]; W, D = (226, 224, 214), (24, 30, 31)
    x0, y0, x1, y1 = R('azulejo'); w, h = x1 - x0, y1 - y0; q = Image.new('L', (w, h), 40); e = ImageDraw.Draw(q); X, Y_ = lambda v: v * w, lambda v: v * h      # amount of blue: a ship on the sea under an arch, columns, curls and a cartouche round it (kind of photo 43, own drawing)
    f = lambda sy, sx: (lambda v: v / v.std())(nd.gaussian_filter(r.normal(size=(h, w)), (sy, sx))); sky, sea = 105 + 22 * f(9, 26) + 8 * f(2, 5), 165 + 26 * f(1.6, 16) + 10 * f(1, 3); y, x = np.mgrid[:h, :w]; scene = np.where(y < h * .55, sky + 60 * (y / h - .2), sea); q.paste(Image.fromarray(np.clip(scene, 0, 255).astype('u1'))); e = ImageDraw.Draw(q)
    e.polygon([(X(.40), Y_(.55)), (X(.72), Y_(.55)), (X(.77), Y_(.47)), (X(.70), Y_(.66)), (X(.44), Y_(.66)), (X(.35), Y_(.50))], fill=235); [e.line([X(a), Y_(.56), X(a), Y_(b)], fill=235, width=4) for a, b in ((.47, .27), (.57, .20), (.66, .30))]
    for a, b, k in ((.47, .30, .07), (.57, .24, .09), (.66, .33, .06)): [e.polygon([(X(a - k), Y_(b + .11 * i)), (X(a + k * .9), Y_(b + .11 * i)), (X(a + k * 1.15), Y_(b + .09 + .11 * i)), (X(a - k * .8), Y_(b + .095 + .11 * i))], fill=(48, 70)[i]) for i in (0, 1)]
    a = np.hypot((x / w - .5) / .36, (y / h - .42) / .30); frame = (x < .15 * w) | (x > .85 * w) | (y > .82 * h) | ((y < .42 * h) & (a > 1)); orn = 70 + 60 * np.sin(x / 5.5) * np.sin(y / 6.5) + 45 * np.sin(x / 13. + 2 * np.sin(y / 17.)); v = np.where(frame, orn, np.asarray(q, float)); q = Image.fromarray(np.clip(v, 15, 245).astype('u1')); e = ImageDraw.Draw(q)
    e.arc([X(.14), Y_(.12), X(.86), Y_(.72)], 180, 360, fill=20, width=13); e.arc([X(.12), Y_(.10), X(.88), Y_(.74)], 180, 360, fill=230, width=4)
    for a in (.075, .925):
        e.rectangle([X(a - .035), Y_(.24), X(a + .035), Y_(.80)], fill=60); [e.line([X(a + k), Y_(.24), X(a + k), Y_(.80)], fill=g, width=4) for k, g in ((-.035, 220), (-.012, 150), (.012, 190), (.035, 235))]
        for b, k in ((.21, .055), (.82, .06), (.12, .045)): e.ellipse([X(a - k), Y_(b - .035), X(a + k), Y_(b + .035)], fill=35, outline=225, width=4)
    for i in range(9): c = .14 + .09 * i; e.ellipse([X(c - .035), Y_(.86), X(c + .035), Y_(.93)], fill=(40, 90)[i % 2], outline=220, width=4); e.arc([X(c - .05), Y_(.92), X(c + .05), Y_(.99)], 200, 340, fill=215, width=5)
    e.ellipse([X(.36), Y_(.80), X(.64), Y_(.97)], fill=25, outline=230, width=6); e.ellipse([X(.38), Y_(.02), X(.62), Y_(.17)], fill=45, outline=230, width=6); e.ellipse([X(.44), Y_(.05), X(.56), Y_(.14)], fill=170, outline=20, width=3); e.rectangle([2, 2, w - 3, h - 3], outline=235, width=5)
    v = np.asarray(q, float) / 255; tile = w / 34; tone = 1 + r.normal(0, .06, (99, 99))[(y // tile).astype(int), (x // tile).astype(int)]; v = np.clip(v * tone + .03 * f(1, 1), 0, 1); v = np.where((x % tile < 1.2) | (y % tile < 1.2), v * .7 + .16, v)[..., None]
    im.paste(Image.fromarray((np.array([226, 231, 240]) * (1 - v) + np.array([28, 46, 142]) * v).astype('u1')), (x0, y0))
    def arch(k, inset, c):      # round-headed opening, white around it
        a, b, e, g = R(k); q = (e - a) / 2 - inset; m = (a + e) / 2; d.pieslice([m - q, b + inset, m + q, b + inset + 2 * q], 180, 360, fill=c); d.rectangle([m - q, b + inset + q, m + q, g], fill=c); return m, q, b + inset, g
    m, q, t, g = arch('door', 14, (196, 193, 184)); m, q, t, g = arch('door', 24, D)      # iron gate: rays in the round head, bars and scrolls below
    for i in range(9): a = np.pi * i / 8; d.line([m, t + q, m - q * np.cos(a), t + q - q * np.sin(a)], fill=(74, 82, 80), width=3)
    for k in (.35, .7): d.arc([m - q * k, t + q * (1 - k), m + q * k, t + q * (1 + k)], 180, 360, fill=(74, 82, 80), width=3)
    for i in range(1, 14): z = m - q + 2 * q * i / 14; d.line([z, t + q, z, g], fill=(66, 74, 72), width=5 if i == 7 else 2)
    for z in (t + q, t + q + (g - t - q) * .45, g - 14): d.line([m - q, z, m + q, z], fill=(80, 88, 86), width=6)
    for i in range(7): z = m - q + 2 * q * (i + .5) / 7; d.ellipse([z - 13, t + q + 60, z + 13, t + q + 86], outline=(84, 92, 90), width=3)
    def panes(k, nx, ny, bar, glass, frame, wide):
        a, b, e, g = R(k); d.rectangle([a, b, e, g], fill=frame); w, h = (e - a - wide) / nx, (g - b - wide) / ny
        for i in range(nx):
            for j in range(ny): c = np.array(glass) * r.uniform(.8, 1.25); d.rectangle([a + wide + i * w, b + wide + j * h, a + i * w + w - bar + wide * .2, b + j * h + h - bar + wide * .2], fill=tuple(int(min(v, 255)) for v in c))
    m, q, t, g = arch('window', 10, (52, 60, 60))
    for i in range(1, 6): z = m - q + 2 * q * i / 6; d.line([z, t + 8, z, g], fill=(112, 120, 118), width=3)
    for i in range(1, 11): z = t + (g - t) * i / 11; d.line([m - q, z, m + q, z], fill=(112, 120, 118), width=3)
    panes('side', 3, 5, 6, (46, 56, 58), W, 16); panes('glazed', 2, 3, 12, (126, 142, 138), W, 18); panes('gate', 4, 1, 10, (28, 34, 34), (58, 60, 56), 12); im.save(to / 'front_b.webp', quality=88)
def water(to, n=512):
    r = np.random.default_rng(7); y, x = np.mgrid[:n, :n] * 2 * np.pi / n; h = np.zeros((n, n))
    for _ in range(46): a, b = r.integers(-26, 27), r.integers(-26, 27); k = np.hypot(a, b) + 1; h += np.sin(a * x + b * y + r.uniform(0, 6.28)) / k ** 1.1
    h /= h.std(); gy, gx = (np.roll(h, -1, i) - np.roll(h, 1, i) for i in (0, 1)); q = np.dstack([-gx * .11, gy * .11, np.ones_like(h)]); q /= np.linalg.norm(q, axis=2, keepdims=True); Image.fromarray(((q * .5 + .5) * 255).astype('u1')).save(to / 'water_n.webp', quality=88)
    c = nd.gaussian_filter(r.normal(size=(n, n)), 40, mode='wrap'); c = c / c.std(); Image.fromarray(np.clip(np.array([66, 68, 34]) * (1 + .04 * c[..., None]), 0, 255).astype('u1')).save(to / 'water_b.webp', quality=85)
