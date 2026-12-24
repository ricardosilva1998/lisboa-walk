# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Own drawn pictures with a see-through ground, for things too fine for geometry (REVIEW2, 5, 9, 10, 11): gloves, chain heart, lace scroll, wreaths, print of the drums -> tex/goods.webp; soot below ledges, white drips, cracks -> tex/grime.webp. No photo. 15 s.
uv run -q --with numpy --with pillow python parts/carmo_streets/goods.py"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw
from looks import OUT, noise, up
from shape import CELL, GRIME, N, cell
def glove(k, w=204, h=260, S=2):      # hanging by the cuff, fingers down, slim and close together; about 1 mm a pixel
    r = np.random.default_rng(40 + k); shape = k % 5; col = [(.05, .05, .055), (.62, .30, .07), (.055, .075, .13), (.50, .045, .05), (.33, .17, .09), (.70, .42, .10), (.05, .05, .055), (.16, .10, .24), (.12, .30, .36), (.23, .03, .05)][k]
    X, Y = np.meshgrid((np.arange(w * S) + .5) / S - w / 2, (np.arange(h * S) + .5) / S); d = np.full(X.shape, 99.)
    def bone(a, b, ra, rb, s=5.):      # rounded limb; limbs run softly into one another
        nonlocal d; a, b = np.array(a, float), np.array(b, float); v = b - a; t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1]) / (v @ v), 0, 1); q = np.hypot(X - a[0] - v[0] * t, Y - a[1] - v[1] * t) - (ra + (rb - ra) * t); m = np.clip(.5 + .5 * (d - q) / s, 0, 1); d = d * (1 - m) + q * m - s * m * (1 - m)
    cuff = (12, 40, 4, 26, 16)[shape]; fan = (.1, .8, -.1, .5, 1.5)[shape]; bone((0, 34 - cuff * .4), (1, 118), 26 + shape, 28, 1.); bone((2, 118), (2, 138), 34, 37, 14.)
    seams = []
    for i, (x, l) in enumerate(((-29, 66), (-10, 84), (10, 88), (29, 74))):
        e = (x * 1.02 + fan * (i - 1.5) * 7 + r.uniform(-3, 3), 152 + l * r.uniform(.9, 1.05)); m = ((x + e[0]) / 2 + r.uniform(-3, 3), (150 + e[1]) / 2); bone((x, 146), m, 10.5, 9.6, 2.); bone(m, e, 9.6, 7.6, 2.); seams.append(((x * .75, 82), (x * .92, 140)))
    bone((-32, 106), (-52 - 4 * fan, 146), 14, 10, 10.); bone((-52 - 4 * fan, 146), (-50 - 5 * fan, 178), 10, 7.5, 3.)
    f = np.asarray(Image.fromarray(noise(512, 9, 3, 50 + k)[..., 0]).resize((w * S, h * S), 3)); g = np.asarray(Image.fromarray(noise(512, 1.6, 1.6, 70 + k)[..., 0]).resize((w * S, h * S), 3)); H = 11 * np.sqrt(1 - np.clip(1 + d / 11, 0, 1) ** 2) + 1.0 * f * np.exp(-((Y - 108) / 22) ** 2) + .13 * f + .022 * g
    for a, b in seams[:3]: t = np.clip((Y - a[1]) / (b[1] - a[1]), 0, 1); H -= 1.3 * np.exp(-((X - a[0] - (b[0] - a[0]) * t) / 1.4) ** 2) * (Y > a[1]) * (Y < b[1])
    H -= 1.6 * np.exp(-((Y - 46 + .02 * X ** 2 / 10) / 1.6) ** 2); gy, gx = np.gradient(H, 1 / S); q = np.stack([-gx, -gy, np.ones_like(H)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True); L = np.array((-.45, -.62, .64)); lit = np.clip(q @ L, 0, 1); half = np.array((-.24, -.36, .90)); c = np.array(col) * (.34 + .95 * lit)[..., None] + (.16 * np.clip(q @ half, 0, 1) ** 26)[..., None] * np.array((1, .9, .75)); a = np.clip(.5 - d * S, 0, 1) * (Y > 4)
    im = Image.fromarray((np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), a]) * 255).astype('u1')).resize((w, h), Image.LANCZOS); q = ImageDraw.Draw(im)
    if k % 2: q.line([(w / 2 + 18, 30), (w / 2 + 34, 52)], fill=(190, 184, 168, 255), width=1); q.polygon([(w / 2 + 28, 50), (w / 2 + 42, 47), (w / 2 + 46, 66), (w / 2 + 32, 69)], fill=(216, 208, 188, 255))      # price tag
    return im
def drawn(name, f, S=4):      # f(draw, scale) paints the cell four times as large
    w, h = CELL[name][2:]; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); f(ImageDraw.Draw(im), S, w * S, h * S); return im.resize((w, h), Image.LANCZOS)
def coil(c, r0, r1, turns, start, n=70): t = np.linspace(0, 1, n); r = r0 + (r1 - r0) * t ** .8; a = start + turns * 2 * math.pi * t; return [(c[0] + r_ * math.cos(b), c[1] + r_ * math.sin(b)) for r_, b in zip(r, a)]
def leafy(d, S, pts, size, col, every=9, e=1):      # little leaves along a line, both sides
    for i in range(3, len(pts) - 2, every):
        a = math.atan2(pts[i + 1][1] - pts[i - 1][1], pts[i + 1][0] - pts[i - 1][0])
        for s in (-1, 1): b = a + s * .75; x, y = pts[i]; u, v = math.cos(b) * size * S, math.sin(b) * size * S; d.polygon([(x, y), (x + u * .5 - v * .26, y + v * .5 + u * .26), (x + u, y + v), (x + u * .5 + v * .26, y + v * .5 - u * .26)], fill=col)
GOLD, INK, WHITE = (214, 158, 62, 255), (150, 112, 58, 255), (222, 218, 204, 255)
def heart(d, S, w, h):      # chain of round links in the shape of a heart, a cross of lace in it (photo 25)
    q = np.array([(w / 2 + w * .455 * math.sin(t) ** 3, h * .455 - h * .0287 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 900)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = 38
    for t in np.arange(n) * s[-1] / n: x, y = np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1]); r = 12.5 * S; d.ellipse([x - r, y - r, x + r, y + r], outline=GOLD, width=int(2.6 * S))
    c = np.array((w / 2, h * .44)); R = 86 * S
    for b in np.arange(4) * math.pi / 2:
        f = lambda p, g: tuple(c + R * np.array((math.cos(b) * p - math.sin(b) * g, math.sin(b) * p + math.cos(b) * g))); o = [f(*p) for p in ((.16, -.10), (.55, -.17), (1., -.46), (.90, 0), (1., .46), (.55, .17), (.16, .10))]; d.line(o + o[:1], fill=GOLD, width=int(3 * S), joint='curve')
        for p, g, r in ((.42, 0, .09), (.66, -.13, .10), (.66, .13, .10), (.82, 0, .07), (.84, -.28, .06), (.84, .28, .06)): x, y = f(p, g); r *= R; d.ellipse([x - r, y - r, x + r, y + r], outline=GOLD, width=int(1.8 * S))
    r = .19 * R; d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=GOLD)
def lace(d, S, w, h):      # tall S-scroll of gold lace that stands beside the drum
    for c, r, start, turn in (((w * .5, h * .22), 66 * S, .5 * math.pi, 1.6), ((w * .5, h * .22 + 145 * S), 79 * S, -.5 * math.pi, 1.6)): q = coil(c, r, 9 * S, turn, start); d.line(q, fill=GOLD, width=int(6 * S), joint='curve'); leafy(d, S, q, 17, GOLD, 7); d.ellipse([c[0] - 9 * S, c[1] - 9 * S, c[0] + 9 * S, c[1] + 9 * S], fill=GOLD)
    d.line([(w * .15, h - 5 * S), (w * .85, h - 5 * S)], fill=GOLD, width=int(8 * S)); d.line([(w * .5, h * .22 + 200 * S), (w * .5, h)], fill=GOLD, width=int(8 * S))
def wreath(d, S, w, h, frame=False):      # oval of leaves with a bow
    cx, cy, a, b = w / 2, h * .53, w * (.27 if frame else .33), h * (.27 if frame else .33); p = [(cx + a * math.sin(t), cy - b * math.cos(t)) for t in np.linspace(.32, 2 * math.pi - .32, 90)]; d.line(p, fill=WHITE, width=int(1.6 * S)); leafy(d, S, p[:46], 17 if frame else 20, WHITE, 5); leafy(d, S, p[::-1][:46], 17 if frame else 20, WHITE, 5); y = cy - b
    for e in (-1, 1): d.line([(cx, y), (cx + e * 20 * S, y - 15 * S), (cx + e * 26 * S, y + 2 * S), (cx, y)], fill=WHITE, width=int(3 * S), joint='curve'); d.line([(cx, y), (cx + e * 9 * S, y + 14 * S), (cx + e * 7 * S, y + 28 * S)], fill=WHITE, width=int(3 * S), joint='curve')
    if frame:
        for m, t in ((7, 3), (15, 1.5)): d.rectangle([m * S, m * S, w - m * S, h - m * S], outline=WHITE, width=int(t * S))
    else:
        for e, y0 in ((-1, .10), (1, .92)): q = coil((cx, h * y0), 15 * S, 3 * S, 1.2, 0); d.line(q, fill=WHITE, width=int(2 * S))
def drum(d, S, w, h):      # printed ornament, runs round the drum twice without a seam
    for i in range(8):
        x, e = (i + .5) * w / 8, (-1) ** i; q = coil((x, h * .5 + e * 8 * S), 38 * S, 5 * S, e * 1.5, -e * math.pi / 2); d.line(q, fill=INK, width=int(3 * S), joint='curve'); leafy(d, S, q, 13, INK, 9); m = h * .5 + e * 8 * S - e * 38 * S; d.line([(x - w / 16, h * .5), (x - w / 40, m), (x, m)], fill=INK, width=int(3 * S), joint='curve'); r = 4 * S; d.ellipse([x + w / 16 - r, h * .5 - r, x + w / 16 + r, h * .5 + r], fill=INK)
    for y in (6, h / S - 6): d.line([(0, y * S), (w, y * S)], fill=GOLD, width=int(3 * S))
def goods():
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); parts = {f'glove{i}': glove(i) for i in range(10)}; parts.update({n: drawn(n, f) for n, f in dict(heart=heart, lace=lace, wreath=wreath, frame=lambda *a: wreath(*a, True), drum=drum).items()}); [im.paste(p, CELL[n][:2]) for n, p in parts.items()]; bled(im).save(OUT / 'goods.webp', quality=86, method=4, exact=True); return im
def bled(im):      # the colour runs on under the clear parts: no dark rims when it gets small
    a = np.asarray(im, float); al, c = a[..., 3:] / 255, a[..., :3]; s, w = c * al, al.copy()
    for k in (1, 2, 4, 8, 16):
        m = w[..., :1] < .5; S_, W_ = sum(np.roll(s, d_, (0, 1)) for d_ in ((k, 0), (-k, 0), (0, k), (0, -k))), sum(np.roll(w, d_, (0, 1)) for d_ in ((k, 0), (-k, 0), (0, k), (0, -k))); s, w = np.where(m, s + S_ * .25, s), np.where(m, w + W_ * .25, w)
    c = np.where(al > .5, c, s / np.maximum(w, 1e-3)); return Image.fromarray(np.dstack([np.clip(c, 0, 255), a[..., 3]]).astype('u1'))
def grime(w=1024, h=512):
    r = np.random.default_rng(3); c, a = np.zeros((h, w, 3)), np.zeros((h, w)); y = np.linspace(0, 1, h)[:, None]
    def streaks(x0, x1, n, wide, long, seed):      # runs start at the top, thin out, end at different heights
        x = np.arange(x0, x1); s = np.zeros((h, x1 - x0)); g = np.random.default_rng(seed)
        for _ in range(n): m, b, l, k = g.uniform(x0, x1), g.uniform(*wide), g.uniform(*long), g.uniform(.3, 1); s += k * np.exp(-((x - m - 2.5 * np.sin(y * g.uniform(4, 11) + m)) / (b * (1 + .6 * y))) ** 2) * np.clip(1 - y / l, 0, 1) ** .8
        side = np.clip(np.minimum(x - x0, x1 - 1 - x) / ((x1 - x0) * .10), 0, 1); return s * side
    f = noise(1024, 6, 6, 91)[:h, :, 0]; f2 = noise(1024, 30, 14, 92)[:h, :, 0]; s = streaks(0, 512, 60, (2, 16), (.15, 1.0), 5) * .30 + np.exp(-y / .10) * .55 * np.clip(np.minimum(np.arange(512), 511 - np.arange(512)) / 50, 0, 1); a[:, :512] = np.clip(s * (1 + .10 * f[:, :512] + .16 * f2[:, :512]) * .85, 0, .6); c[:, :512] = (.075, .072, .066)
    s = streaks(512, 768, 26, (1.2, 5), (.25, 1.1), 6) * .75; a[:, 512:768] = np.clip(s * (1 + .15 * f[:, 512:768]), 0, .85); c[:, 512:768] = (.70, .67, .60)
    im = Image.new('L', (1024, 2048), 0); d = ImageDraw.Draw(im)
    for x0, y0, n, wd in ((180, 260, 30, 9), (700, 900, 26, 7)):      # two cracks that wander and fork
        x, y_, ang = x0, y0, .9
        for k in range(n):
            ang += r.normal(0, .35); ang = np.clip(ang, .2, 2.4); q = (x + 34 * math.cos(ang), y_ + 34 * math.sin(ang)); d.line([(x, y_), q], fill=255, width=max(3, int(wd * (1 - k / n) + 2)))
            if k == n // 3: d.line([q, (q[0] + 90, q[1] + 20), (q[0] + 150, q[1] - 10)], fill=190, width=4)
            x, y_ = q
    q = np.asarray(im.resize((256, 512), Image.LANCZOS), float) / 255; a[:, 768:] = np.clip(q * .9, 0, .9); c[:, 768:] = (.05, .047, .042); Image.fromarray((np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), a]) * 255).astype('u1')).save(OUT / 'grime.webp', quality=84, method=4, exact=True)
if __name__ == '__main__': goods(); grime(); print({n: (OUT / n).stat().st_size // 1000 for n in ('goods.webp', 'grime.webp')})
