# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Textures of the flower kiosks, all drawn here (no photo pixels). uv run --with numpy --with pillow python parts/street/kiosks_tex.py
kiosk_steel / kiosk_turq: perforated sheet, 0.24 m tile; kiosk_paint: atlas of graffiti, map and residue (alpha); kiosk_flora: flower and leaf cards; kiosk_cloth: parasol canvas."""
import json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
T = pathlib.Path(__file__).resolve().parent / 'tex'; T.mkdir(exist_ok=True)
S = '/System/Library/Fonts/Supplemental/'
TILE, PX, PZ, HOLE = .24, .012, .020, .0036      # tile; lattice period across and up (two staggered rows); hole radius. Decals start on multiples of PX, PZ so their holes fall on the sheet's

def noise(shape, seed, wl, stretch=1.0):
    h, w = shape; r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    f = np.hypot(fx, fy * stretch) * wl; amp = np.exp(-(np.log(np.maximum(f, 1e-6)) / .9) ** 2); amp[0, 0] = 0
    n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * amp, s=(h, w)); return n / n.std()
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(name, a, q=80):
    im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im.save(T / f'{name}.webp', quality=q, method=6)
    print(name, im.size, (T / f'{name}.webp').stat().st_size // 1024, 'KB')

def holes(w, h, wm, hm, grow=0.0):
    """Coverage of the holes (0..1) over a wm x hm metre piece of sheet, image rows top down, lattice anchored at the lower left"""
    out = 0
    for ox, oy in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)):
        x = (np.arange(w) + .5 + ox) * wm / w; y = (h - np.arange(h) - .5 + oy) * hm / h; X, Y = np.meshgrid(x, y)
        d = np.full(X.shape, 9.0)
        for dx, dy in ((0, 0), (PX / 2, PZ / 2)): d = np.minimum(d, np.hypot((X - dx) % PX - PX / 2, (Y - dy) % PZ - PZ / 2))
        out = out + (d < HOLE + grow)
    return out / 4

def sheet():
    n = 256; hole = holes(n, n, TILE, TILE); lip = holes(n, n, TILE, TILE, .0012) - hole
    a, b = noise((n, n), 1, 5), noise((n, n), 2, 2.2)        # fine grain only: anything large would show the 0.24 m repeat
    for name, rgb, dark in (('kiosk_steel', (161, 165, 158), (57, 59, 55)), ('kiosk_turq', (96, 200, 216), (30, 84, 94))):
        c = np.array(rgb, float) / 255 * (1 + .045 * a + .03 * b)[..., None]
        c = c * (1 + .16 * lip)[..., None]; c = c + (np.array(dark, float) / 255 - c) * hole[..., None]; save(name, c, 82)
    h = -.0012 * np.asarray(Image.fromarray((holes(n, n, TILE, TILE, .0006) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), float) / 255; px = TILE / n
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * px)
    v = np.stack([-dx, -dy, np.ones_like(h)], -1); save('kiosk_sheet_n', v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5, 82)
    for name, rough, metal in (('kiosk_sheet_orm', .27, .2), ('kiosk_turq_orm', .45, 0)):
        save(name, np.stack([np.ones((n, n)), np.clip(rough + .03 * a + (.11 * noise((n, n), 3, 60) if name == 'kiosk_sheet_orm' else 0) + .4 * hole, .17, .95), metal * (1 - hole)], -1)[::2, ::2], 80)

# ---------- decal atlas: name -> (x, y, w, h) in pixels, size in metres
W = 2048
ATLAS = {}
def cell(name, x, y, w, h, wm, hm): ATLAS[name] = {'px': (x, y, w, h), 'm': (round(wm, 4), round(hm, 4))}
cell('rose', 0, 0, 1024, 1024, 192 * PX, 95 * PZ)
cell('letters', 0, 1024, 2048, 832, 262 * PX, 64 * PZ)
for i, name in enumerate(('tag0', 'tag1', 'tag2', 'tag3', 'ghost0', 'ghost1', 'ghost2', 'ghost3', 'cloud0', 'cloud1', 'tag4', 'tag5')): cell(name, 1024 + 256 * (i % 4), 213 * (i // 4), 254, 211, 44 * PX, 22 * PZ)
cell('map', 1024, 640, 1024, 384, 150 * PX, 34 * PZ)
for i in range(4): cell(f'torn{i}', 172 * i, 1872, 168, 168, 14 * PX, 8 * PZ)
for i in range(3): cell(f'drip{i}', 1040 + 200 * i, 1864, 196, 184, 30 * PX, 36 * PZ)
cell('smudge', 1660, 1864, 184, 184, 25 * PX, 15 * PZ)
cell('scrib0', 1856, 1864, 184, 184, 20 * PX, 12 * PZ)
for i in (1, 2): cell(f'scrib{i}', 172 * (3 + i), 1872, 168, 168, 20 * PX, 12 * PZ)

def rose(w, h):
    """Airbrushed rose (1193, 25): large smooth petals with clean curved edges, pale at the rim and deeper inward, a soft shadow under each, a swirl at the heart"""
    Y, X = np.mgrid[0:h, 0:w].astype(float); R = w * .5; cx, cy = w * .50, h * .50; col = np.zeros((h, w, 3)); al = np.zeros((h, w))
    def petal(px, py, rx, ry, ang, deep, lip, bite=None):
        """An ellipse; bite (dx, dy, k) takes another ellipse out of it and leaves a crescent"""
        c, s = math.cos(ang), math.sin(ang); dx, dy = X - cx - px * R, Y - cy - py * R; u, v = (dx * c + dy * s) / (rx * R), (-dx * s + dy * c) / (ry * R)
        th = np.arctan2(v, u); q = np.hypot(u, v) * (1 + .06 * np.sin(2 * th + ang * 5) + .04 * np.sin(5 * th + ang * 11)); m = sm(1.012, .988, q)
        if bite: m = m * (1 - sm(1.012, .988, np.hypot(u - bite[0], v - bite[1]) / bite[2]))
        under = blur(m, 22) * (1 - m) * al; col[:] = col * (1 - .5 * under)[..., None] + np.array([.28, .03, .12]) * (.3 * under)[..., None]
        far = np.clip(np.hypot(dx + px * R * .9, dy + py * R * .9) / (np.hypot(px, py) * R * .9 + max(rx, ry) * R), 0, 1)          # pale away from the heart
        t = sm(.25, 1.0, far)[..., None]; fill = (np.array(deep) * (1 - t) + np.array(lip) * t) / 255
        rim = (sm(.86, .99, q) * sm(.0, .5, far))[..., None]; fill = fill + (np.array([252, 232, 238]) / 255 - fill) * rim * .7
        col[:] = col + (fill - col) * m[..., None]; al[:] = np.maximum(al, m)
    for a, far, rx, ry in ((-2.3, .40, .60, .46), (-.75, .46, .50, .44), (.45, .42, .56, .52), (1.75, .47, .48, .40), (3.05, .41, .55, .50)): petal(math.cos(a) * far, math.sin(a) * far, rx, ry, a + .2, (196, 78, 126), (246, 196, 214))
    for a, far, rx, ry in ((-1.5, .24, .46, .30), (.0, .30, .36, .40), (1.2, .25, .44, .33), (2.6, .27, .40, .37), (3.9, .20, .38, .34)): petal(math.cos(a) * far - .05, math.sin(a) * far - .07, rx, ry, a - .25, (184, 58, 110), (242, 178, 202))
    petal(-.08, -.08, .36, .34, 0, (158, 34, 88), (226, 128, 164))
    for px, py, rx, ry, ang, d in ((-.07, -.02, .34, .28, .1, (0, -.42, .98)), (-.11, -.14, .27, .22, 3.3, (0, -.40, .97)), (-.07, -.08, .20, .17, .5, (0, -.45, .95)), (-.10, -.10, .13, .11, 3.6, (0, -.45, .92))):
        petal(px, py, rx, ry, ang, (160, 36, 92), (240, 172, 198), d)
    petal(-.085, -.095, .06, .05, .4, (118, 14, 62), (190, 70, 118))
    col *= (1 + .012 * noise((h, w), 19, 3) + .04 * noise((h, w), 22, 90))[..., None]; col += (np.array([250, 214, 222]) / 255 - col) * .16; a = blur(al, 2.5)
    mist = blur(a, 16) * (1 - a) * (noise((h, w), 20, 3) > 1.0); col = np.where((mist > a)[..., None], np.array([230, 150, 180]) / 255, col); return col, np.maximum(a, mist * .5)

def mask(size, draw):
    im = Image.new('L', size); draw(ImageDraw.Draw(im)); return np.asarray(im, float) / 255
def over(col, al, m, rgb):
    m = np.clip(m, 0, 1); na = m + al * (1 - m); col[:] = (np.array(rgb, float) / 255 * m[..., None] + col * (al * (1 - m))[..., None]) / np.maximum(na, 1e-4)[..., None]; al[:] = na
def blur(m, r): return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float) / 255
def grow(m, k): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(k)), float) / 255

def bloom(col, al, x, y, r, petals, rgb, centre, rot):
    h, w = al.shape; x0, x1, y0, y1 = max(int(x - r * 1.2), 0), min(int(x + r * 1.2), w), max(int(y - r * 1.2), 0), min(int(y + r * 1.2), h)
    Y, X = np.mgrid[y0:y1, x0:x1].astype(float); d = np.hypot(X - x, Y - y) / r; a = np.arctan2(Y - y, X - x) + rot; lim = .62 + .38 * np.abs(np.cos(a * petals / 2)) ** .6
    c, m = col[y0:y1, x0:x1], al[y0:y1, x0:x1]
    over(c, m, sm(1.12, 1.02, d / lim), (20, 16, 20)); over(c, m, sm(1.0, .93, d / lim), rgb); over(c, m, sm(.75, .2, d / lim) * .45, (255, 250, 240)); over(c, m, sm(.3, .24, d), centre)

# our own bubble letters as fat strokes on a 1 x 1 box, y downwards
STROKES = {'F': [[(.2, .08), (.2, .93)], [(.2, .1), (.86, .06)], [(.2, .48), (.7, .45)]],
           'L': [[(.2, .08), (.18, .88)], [(.18, .9), (.84, .86)]],
           'O': [[(.5, .08), (.82, .2), (.86, .5), (.8, .82), (.5, .93), (.2, .82), (.14, .5), (.2, .2), (.5, .08)]],
           'R': [[(.2, .08), (.2, .93)], [(.2, .1), (.66, .08), (.84, .28), (.66, .5), (.22, .52)], [(.46, .52), (.84, .93)]],
           'I': [[(.5, .08), (.47, .93)]],
           'S': [[(.82, .16), (.5, .07), (.2, .2), (.24, .42), (.56, .52), (.82, .66), (.76, .88), (.46, .94), (.16, .84)]],
           'T': [[(.08, .1), (.92, .08)], [(.5, .1), (.52, .93)]],
           'A': [[(.12, .93), (.46, .08), (.56, .08), (.88, .93)], [(.28, .64), (.72, .64)]]}
BANNER = [(.07, .885), (.25, .915), (.5, .925), (.75, .905), (.93, .87), (.95, .935), (.76, .975), (.5, .995), (.25, .985), (.05, .955)]

def letters(w, h):
    """FLORISTA in our own hand, about 1 m tall across the whole front (025): fat overlapping bubbles, thick black outline, magenta cloud, white blobs, a banner"""
    r = np.random.default_rng(41); col = np.zeros((h, w, 3)); al = np.zeros((h, w))
    for _ in range(70):                                                                     # cloud behind, sprayed
        x, y, q = r.uniform(.07, .93) * w, h * .46 + r.normal(0, h * .15), r.uniform(.07, .16) * h
        over(col, al, blur(mask((w, h), lambda d: d.ellipse((x - q * 1.4, y - q, x + q * 1.4, y + q), fill=255)), 8) * .82, (108, 28, 94) if r.random() < .8 else (164, 40, 116))
    def paint(f, seed):
        over(col, al, sm(.3, .7, blur(grow(f, 35), 2)), (12, 10, 12))
        green = np.zeros((h, w, 3)) + np.array([84, 148, 56]) / 255; green *= (1 + .05 * noise((h, w), seed, 90))[..., None]
        na = f + al * (1 - f); col[:] = (green * f[..., None] + col * (al * (1 - f))[..., None]) / np.maximum(na, 1e-4)[..., None]; al[:] = na
    widths = [.92, .86, 1.04, 1.0, .5, .96, .96, 1.08]; unit = w * .91 / sum(widths); x = w * .04; fat = int(unit * .43)
    for i, (ch, ww) in enumerate(zip('FLORISTA', widths)):
        lw, lh = unit * ww * 1.14, h * r.uniform(.76, .82); y = h * .045 + r.uniform(-.02, .035) * h; tilt = r.uniform(-.07, .07)
        def smooth(q):                                                                      # curves where a stroke has many points
            if len(q) < 6: return q
            e = [q[0], *q, q[-1]]; out = []
            for k in range(1, len(e) - 2):
                a, b, c, d_ = (np.array(e[k + j]) for j in (-1, 0, 1, 2))
                out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d_) * t * t + (3 * b - a - 3 * c + d_) * t ** 3)) for t in np.linspace(0, 1, 8)]
            return out
        P = [smooth([(x + u * lw + (.5 - v) * tilt * lh, y + v * lh + (u - .5) * tilt * lh * .5) for u, v in line]) for line in STROKES[ch]]
        def draw(d):
            for pts in P:
                d.line(pts, fill=255, width=fat, joint='curve')
                for px, py in pts: d.ellipse((px - fat / 2, py - fat / 2, px + fat / 2, py + fat / 2), fill=255)
        f = sm(.36, .64, blur(mask((w, h), draw), 9)); paint(f, 44 + i)
        for pts in P:                                                                       # white blobs near the upper left of each stroke
            (ax, ay), (bx, by) = pts[0], pts[len(pts) // 3 if len(pts) > 6 else 1]; q = fat * .17
            for t, k in ((.18, 1.0), (.42, .55)):
                px, py = ax + (bx - ax) * t - fat * .2, ay + (by - ay) * t - fat * .08
                over(col, al, blur(mask((w, h), lambda d: d.ellipse((px - q * k, py - q * 1.5 * k, px + q * k, py + q * 1.5 * k), fill=255)) * f, 1.5), (240, 244, 228))
        x += unit * ww
    ban = sm(.3, .7, blur(mask((w, h), lambda d: d.polygon([(u * w, v * h) for u, v in BANNER], fill=255)), 4)); paint(ban, 60)
    for _ in range(220):                                                                    # drops and overspray
        x, y, q = r.uniform(.03, .97) * w, r.uniform(.03, .99) * h, r.gamma(1.4, 2.4)
        over(col, al, mask((w, h), lambda d: d.ellipse((x - q, y - q, x + q, y + q), fill=255)) * .75, [(12, 10, 12), (150, 36, 112), (222, 230, 204)][r.integers(3)])
    col *= (1 + .035 * noise((h, w), 45, 3))[..., None]
    return col, al

def tag(w, h, seed, rgb, fat, soft=.8, style=0):
    """Invented scrawls, nothing readable. style 0 loops, 1 tall angular strokes, 2 hollow bubble shapes, 3 one long swing with an underline and a crown"""
    r = np.random.default_rng(seed)
    def spline(p):
        q = [p[0], *p, p[-1]]; path = []
        for i in range(1, len(q) - 2):
            for t in np.linspace(0, 1, 14):
                a, b, c, e = (np.array(q[i + k]) for k in (-1, 0, 1, 2))
                v = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3); path.append((v[0], v[1]))
        return path
    def draw(d):
        if style == 2:
            x = w * .06
            while x < w * .76:
                wd, ht = r.uniform(.14, .34) * w, r.uniform(.3, .75) * h; cx, cy = x + wd / 2, h * .5 + r.uniform(-.14, .14) * h
                p = [(cx + math.cos(a) * wd * .55 * r.uniform(.35, 1.35), cy + math.sin(a) * ht * .5 * r.uniform(.35, 1.35)) for a in np.linspace(0, 2 * math.pi, int(r.integers(5, 8)))[:-1]]
                d.line(spline(p + p[:2]) if r.random() < .5 else p + p[:1], fill=255, width=fat, joint='curve'); x += wd * r.uniform(.7, .95)
        elif style == 1:
            x = w * .08
            while x < w * .82:
                wd = r.uniform(.1, .2) * w; cx, cy, q = x + wd / 2, h * r.uniform(.36, .66), wd * r.uniform(.45, .8)
                kind = int(r.integers(3))
                if kind == 0: a0 = r.uniform(0, 360); d.arc((cx - q, cy - q * r.uniform(.6, 1.5), cx + q, cy + q), a0, a0 + r.uniform(170, 320), fill=255, width=fat)
                elif kind == 1:
                    for _ in range(2): a = r.uniform(0, math.pi); d.line([(cx - math.cos(a) * q, cy - math.sin(a) * q * 1.4), (cx + math.cos(a) * q, cy + math.sin(a) * q * 1.4)], fill=255, width=fat)
                else: d.line(spline([(cx - q, cy + q * r.uniform(-1, 1)), (cx, cy - q), (cx + q * .3, cy + q), (cx + q * 1.4, cy - q * r.uniform(0, .8))]), fill=255, width=fat, joint='curve')
                x += wd * r.uniform(.75, 1.0)
        elif style == 3:
            p = [(w * u, h * (v + r.uniform(-.08, .08))) for u, v in ((.06, .62), (.2, .2), (.24, .74), (.4, .34), (.46, .64), (.6, .3), (.58, .68), (.74, .42), (.92, .5))]
            d.line(spline(p), fill=255, width=fat, joint='curve'); d.line([(w * .1, h * .86), (w * .9, h * .78), (w * .82, h * .72)], fill=255, width=fat)
            d.line([(w * .32, h * .2), (w * .34, h * .06), (w * .4, h * .15), (w * .45, h * .04), (w * .5, h * .14), (w * .55, h * .07), (w * .56, h * .22)], fill=255, width=max(2, fat // 2))
        else:
            x = w * .08; slant = r.uniform(.15, .45)
            while x < w * .84:
                wd, ht = r.uniform(.09, .2) * w, r.uniform(.28, .5) * h
                p = [(x + r.uniform(-.2, 1.1) * wd, h * .5 + r.uniform(-.55, .45) * ht) for _ in range(int(r.integers(4, 7)))]
                d.line([(u + (h * .5 - v) * slant, v) for u, v in spline(p)], fill=255, width=fat, joint='curve'); x += wd * r.uniform(.8, 1.05)
        for _ in range(int(r.integers(0, 3))):
            x, y = r.uniform(.2, .8) * w, r.uniform(.55, .7) * h; d.line([(x, y), (x + r.uniform(-2, 2), y + r.uniform(.12, .28) * h)], fill=200, width=3); d.ellipse((x - 3, y + .2 * h - 3, x + 3, y + .2 * h + 5), fill=200)
    m = mask((w, h), draw); col = np.zeros((h, w, 3)); al = np.zeros((h, w)); over(col, al, blur(m, fat * .8) * .24, rgb)
    wear = sm(-2.2, -.6, noise((h, w), seed + 9, 70)) * (.86 + .12 * noise((h, w), seed, 30)); over(col, al, blur(m, soft) * wear.clip(0, 1), rgb); return col, al

def ghost(w, h, seed, fat=11):
    """A signature somebody scrubbed off: smeared, broken up, only a shadow left"""
    col, al = tag(w, h, seed, (70, 66, 62), fat, style=seed % 4); r = np.random.default_rng(seed + 5)
    al = blur(al, 5) * .9 + al * .15; al = al * sm(-.9, .9, noise((h, w), seed + 1, 45, .4) + .4 * noise((h, w), seed + 2, 12)); col[:] = np.array([78, 73, 68]) / 255
    wipe = np.zeros((h, w))
    for _ in range(14):
        x, y = r.uniform(.15, .7) * w, r.uniform(.2, .8) * h; wipe = np.maximum(wipe, mask((w, h), lambda d: d.line([(x, y), (x + r.uniform(.1, .28) * w, y + r.uniform(-.08, .08) * h)], fill=int(r.uniform(60, 160)), width=int(r.uniform(10, 26)))))
    wipe = blur(wipe, 6); pale = np.array([186, 182, 174]) / 255; a = np.maximum(al * .55, wipe * .38); k = (wipe * .38 / np.maximum(a, 1e-4))[..., None]; return col + (pale - col) * np.clip(k, 0, 1), a
def cloud(w, h, seed):
    """Where a cloth went over the sheet: soft pale swirls"""
    Y, X = np.mgrid[0:h, 0:w]; fade = sm(1.0, .25, np.hypot((X / w - .5) * 2, (Y / h - .5) * 2) + .25 * noise((h, w), seed, 60))
    n = noise((h, w), seed + 1, 75) + .6 * noise((h, w), seed + 2, 22, 3); a = fade * np.clip(.16 + .11 * n, 0, .36)
    col = np.zeros((h, w, 3)) + np.array([188, 185, 176]) / 255; return col, a

def citymap(w, h):
    """Invented street plan as a pale line drawing: blocks, two squares, avenues, the river"""
    r = np.random.default_rng(77); S2 = 2
    def draw(d):
        def seg(p, wd=2, v=200): d.line([(x * S2, y * S2) for x, y in p], fill=min(v + 30, 255), width=(wd * 2 + 3) * S2, joint='curve')
        for x0, x1, y0, y1, ang, sp in ((30, 330, 40, 250, -.35, 30), (350, 640, 120, 300, .02, 22), (660, 990, 40, 270, .42, 34)):
            c, s = math.cos(ang), math.sin(ang); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            for i in range(-9, 10):
                for j in range(-7, 8):
                    a, b = i * sp * 1.6, j * sp; x, y = cx + a * c - b * s, cy + a * s + b * c
                    if not (x0 < x < x1 and y0 < y < y1) or r.random() < .12: continue
                    q = [(a + u * sp * .66 + r.normal(0, 2), b + v * sp * .36 + r.normal(0, 2)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
                    seg([(cx + u * c - v * s, cy + u * s + v * c) for u, v in q], 1, 170)
        seg([(20, 320), (200, 300), (420, 332), (600, 318), (820, 345), (1004, 312)], 4); seg([(20, 362), (260, 350), (480, 372), (700, 360), (1004, 366)], 3)
        seg([(60, 30), (250, 120), (345, 180), (500, 130), (650, 100), (820, 30)], 4); seg([(345, 180), (350, 320)], 3); seg([(500, 40), (505, 320)], 2); seg([(640, 100), (652, 318)], 3)
        for x, y in ((420, 90), (545, 75), (180, 210)): d.rectangle(((x - 26) * S2, (y - 20) * S2, (x + 26) * S2, (y + 20) * S2), outline=220, width=4 * S2)
        d.ellipse((770 * S2, 150 * S2, 870 * S2, 236 * S2), outline=220, width=4 * S2)
        f = ImageFont.truetype(S + 'DIN Alternate Bold.ttf', 22 * S2)
        for x, y, t in ((395, 62, 'ROSSIO'), (770, 120, 'CASTELO'), (120, 270, 'CHIADO'), (520, 300, 'BAIXA'), (610, 352, 'RIO TEJO')): d.text((x * S2, y * S2), t, font=f, fill=235)
    m = np.asarray(Image.new('L', (w * S2, h * S2)), float)
    im = Image.new('L', (w * S2, h * S2)); draw(ImageDraw.Draw(im)); m = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    col = np.zeros((h, w, 3)) + np.array([162, 163, 152]) / 255; return col, m * (.45 + .10 * noise((h, w), 78, 70)).clip(0, 1)

def torn(w, h, seed):
    """What is left of a sticker: ragged paper, scraps and the glue square round it"""
    r = np.random.default_rng(seed); col = np.zeros((h, w, 3)); al = np.zeros((h, w)); n = noise((h, w), seed, 22) + .6 * noise((h, w), seed + 1, 7); Y, X = np.mgrid[0:h, 0:w]
    box = ((abs(X - w / 2) < w * r.uniform(.3, .44)) & (abs(Y - h / 2) < h * r.uniform(.3, .44))).astype(float)
    over(col, al, blur(box, 1.5) * (.28 + .1 * noise((h, w), seed + 2, 9)).clip(0, 1), (176, 170, 152))
    over(col, al, box * (n > r.uniform(.1, .7)), [(214, 210, 198), (222, 214, 120), (206, 206, 200), (200, 60, 50), (40, 44, 60)][r.integers(5)])
    over(col, al, box * (n > 1.4), (228, 224, 214)); return col, al

def drip(w, h, seed):
    """Water runs: brown-black lines starting at the top, fading downwards"""
    r = np.random.default_rng(seed)
    def draw(d):
        for _ in range(16):
            x, y, l = r.uniform(8, w - 8), r.uniform(0, h * .15), r.uniform(.25, .95) * h; p = [(x + r.normal(0, .7), y + l * t) for t in np.linspace(0, 1, 9)]
            for i in range(8): d.line(p[i:i + 2], fill=int(230 * (1 - i / 9)), width=int(r.choice([1, 2, 3, 6])))
    m = blur(mask((w, h), draw), 1.3); col = np.zeros((h, w, 3)) + np.array([46, 34, 22]) / 255; return col, m * .34

def patch(w, h, seed, rgb, k):
    Y, X = np.mgrid[0:h, 0:w]; d = np.hypot((X / w - .5) * 2, (Y / h - .5) * 2); m = sm(1.0, .1, d + .22 * noise((h, w), seed, 30)) * (.75 + .25 * noise((h, w), seed + 1, 6)).clip(0, 1) * sm(1.0, .8, d)
    return np.zeros((h, w, 3)) + np.array(rgb, float) / 255, m * k

def atlas():
    im = np.zeros((W, W, 4))
    def put(name, col, al, perforate=True):
        x, y, w, h = ATLAS[name]['px']; wm, hm = ATLAS[name]['m']
        if perforate:                       # the paint sits on the sheet: every hole goes through it
            k = holes(w, h, wm, hm); col = col * (1 - .74 * k)[..., None]
        al = al.copy(); al[:2] = al[-2:] = 0; al[:, :2] = al[:, -2:] = 0
        im[y:y + h, x:x + w, :3] = col; im[y:y + h, x:x + w, 3] = al
    put('rose', *rose(1024, 1024)); put('letters', *letters(2048, 832))
    # four tools: fat black marker, red spray, thin white paint pen, blue marker; no perforation, the quads are turned
    for i, (seed, rgb, fat, soft, style) in enumerate(((90, (16, 14, 14), 9, .8, 3), (133, (146, 34, 36), 8, 2.4, 1), (57, (226, 224, 216), 4, .6, 2), (171, (24, 26, 34), 13, 1.2, 0), (512, (40, 62, 116), 6, 1.0, 2), (640, (30, 26, 26), 7, .9, 1))):
        put(f'tag{i}', *tag(254, 211, seed, rgb, fat, soft, style), perforate=False)
    for i, (seed, fat) in enumerate(((210, 9), (219, 6), (232, 12), (246, 5))): put(f'ghost{i}', *ghost(254, 211, seed, fat), perforate=False)
    for i in range(2): put(f'cloud{i}', *cloud(254, 211, 240 + 7 * i), perforate=False)
    put('map', *citymap(1024, 384), perforate=False)
    for i in range(4): put(f'torn{i}', *torn(168, 168, 120 + i * 3))
    for i in range(3): put(f'drip{i}', *drip(196, 184, 150 + i), perforate=False)
    put('smudge', *patch(184, 184, 160, (176, 166, 146), .55))
    put('scrib0', *tag(184, 184, 171, (60, 150, 225), 7, .8, 2), perforate=False); put('scrib1', *tag(168, 168, 303, (76, 168, 232), 8, 2.0, 0), perforate=False); put('scrib2', *tag(168, 168, 977, (214, 220, 226), 5, .8, 1), perforate=False)
    # colour under clear texels is the neighbourhood's, or the edges go black in the mipmaps
    a = im[..., 3]; rgb = im[..., :3] * a[..., None]
    b = np.stack([blur(rgb[..., i], 6) for i in range(3)], -1) / np.maximum(blur(a, 6), 1e-3)[..., None]
    im[..., :3] = np.where(a[..., None] > .02, im[..., :3], np.where(blur(a, 6)[..., None] > .01, np.clip(b, 0, 1), .2))
    pic = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); pic.save(T / 'kiosk_paint.webp', quality=34, alpha_quality=34, method=6); print('kiosk_paint', (T / 'kiosk_paint.webp').stat().st_size // 1024, 'KB')
    (T / 'kiosk_atlas.json').write_text(json.dumps(ATLAS))

# ---------- flower cards, 4 x 4 cells of 256 px
def flora():
    n = 1024; c = 256; K = 2; out = Image.new('RGBA', (n, n)); r = np.random.default_rng(5)
    def cellimg(i, draw, base):
        im = Image.new('RGBA', (c * K, c * K), (*base, 0)); draw(ImageDraw.Draw(im), c * K); im = im.resize((c, c), Image.LANCZOS)
        a = np.asarray(im, float) / 255; al = a[..., 3]; g = noise((c, c), 200 + i, 3); gg = noise((c, c), 230 + i, 22)
        rgb = a[..., :3] * (1 + .06 * g + .08 * gg)[..., None]; rgb = np.where(al[..., None] > .05, rgb, np.array(base) / 255)
        out.paste(Image.fromarray((np.clip(np.dstack([rgb, al]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'), ((i % 4) * c, (i // 4) * c))
    def shade(col, k): return tuple(int(max(0, min(255, v * k if k < 1 else v + (255 - v) * (k - 1)))) for v in col) + (255,)
    def petal(d, cx, cy, a, l, wd, col):
        ca, sa = math.cos(a), math.sin(a); pts = [(cx + ca * l * t - sa * wd * s, cy + sa * l * t + ca * wd * s) for t, s in ((0, .1), (.3, .8), (.65, 1), (.9, .7), (1, 0), (.9, -.7), (.65, -1), (.3, -.8), (0, -.1))]
        d.polygon(pts, fill=col); d.line([(cx + ca * l * .15, cy + sa * l * .15), (cx + ca * l * .8, cy + sa * l * .8)], fill=shade(col[:3], .82), width=3)
    def rosette(col):
        def draw(d, s):
            m = s / 2
            for ring, (rad, num) in enumerate(((.48, 7), (.40, 6), (.32, 6), (.24, 5), (.16, 4), (.09, 3))):
                off = r.uniform(0, 6)
                for k in range(num):
                    a = off + k * 2 * math.pi / num; x, y = m + math.cos(a) * rad * s * .38, m + math.sin(a) * rad * s * .38; q = rad * s * .66
                    d.ellipse((x - q, y - q, x + q, y + q), fill=shade(col, .84)); d.ellipse((x - q * .93 + math.cos(a) * 3, y - q * .93 + math.sin(a) * 3, x + q * .93 + math.cos(a) * 3, y + q * .93 + math.sin(a) * 3), fill=shade(col, (.82, 1.02, .9, 1.14, .72, .9)[ring] ))
                    d.ellipse((x - q * .62, y - q * .62, x + q * .62, y + q * .62), fill=shade(col, (.78, .92, .8, .98, .62, .75)[ring]))
        return draw
    def daisy(col, centre, num, wd, rings=2):
        def draw(d, s):
            m = s / 2
            for ring in range(rings):
                for k in range(num):
                    a = k * 2 * math.pi / num + ring * math.pi / num + r.uniform(-.08, .08); petal(d, m, m, a, s * (.48 - ring * .07) * r.uniform(.9, 1), wd * s, shade(col, (.86 if ring == 0 else 1.06) * r.uniform(.95, 1.05)))
            d.ellipse((m - s * .12, m - s * .12, m + s * .12, m + s * .12), fill=shade(centre, 1))
            for _ in range(70):
                a, q = r.uniform(0, 6.3), r.uniform(0, .11) * s; x, y = m + math.cos(a) * q, m + math.sin(a) * q; d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=shade(centre, r.uniform(.6, 1.35)))
        return draw
    def leaf(col, spread):
        def draw(d, s):
            for k in range(spread):
                x, y = s * (.5 if spread == 1 else .5 + r.uniform(-.12, .12)), s * (.98 if spread == 1 else .95 - .08 * k)
                a = -math.pi / 2 + (0 if spread == 1 else r.uniform(-1.0, 1.0)); l = s * (.95 if spread == 1 else r.uniform(.4, .65))
                petal(d, x, y, a, l, s * (.12 if spread == 1 else .06), shade(col, r.uniform(.8, 1.2)))
                d.line([(x, y), (x + math.cos(a) * l * .9, y + math.sin(a) * l * .9)], fill=shade(col, 1.3), width=4)
        return draw
    def spray(col, num, rad, long):
        def draw(d, s):
            for _ in range(num):
                t = r.uniform(.05, .95); x = s * (.5 + r.normal(0, .09 if long else .2)); y = s * (t if long else .5 + r.normal(0, .18))
                d.line([(s * .5, s * .98), (x, y)], fill=(86, 110, 60, 255), width=3); q = rad * s * r.uniform(.6, 1.3)
                for k in range(5): a = k * 1.26 + t * 9; d.ellipse((x + math.cos(a) * q - q * .7, y + math.sin(a) * q - q * .7, x + math.cos(a) * q + q * .7, y + math.sin(a) * q + q * .7), fill=shade(col, r.uniform(.75, 1.2)))
        return draw
    def cluster(one, num):
        def draw(d, s):
            im = d._image; q = int(s * .46)
            for k in reversed(range(num)):                                          # the middle ones last, on top
                a = k * 2.4 + r.uniform(-.4, .4); R = math.sqrt((k + .5) / num) * (s - q) / 2; w = int(q * r.uniform(.68, 1.0))
                sub = Image.new('RGBA', (q, q)); one(ImageDraw.Draw(sub), q); sub = sub.resize((w, w), Image.LANCZOS).rotate(r.uniform(0, 360), Image.BICUBIC)
                a_ = np.asarray(sub).astype(float); a_[..., :3] = np.clip(a_[..., :3] * r.uniform(.82, 1.24), 0, 255); sub = Image.fromarray(a_.astype(np.uint8), 'RGBA')
                shadow = Image.new('RGBA', (w, w), (18, 26, 12, 0)); shadow.putalpha(sub.getchannel('A').filter(ImageFilter.GaussianBlur(w * .06)).point(lambda v: int(v * .65)))
                at = (int(s / 2 + math.cos(a) * R - w / 2), int(s / 2 + math.sin(a) * R - w / 2)); im.alpha_composite(shadow, at); im.alpha_composite(sub, at)
        return draw
    green = (52, 98, 40)
    for i, (draw, base) in enumerate(((rosette((150, 30, 46)), (124, 26, 40)), (rosette((214, 128, 156)), (184, 108, 134)), (daisy((208, 114, 58), (92, 46, 20), 21, .045), (184, 100, 52)), (daisy((224, 190, 72), (160, 108, 30), 9, .12), (200, 170, 66)),
            (daisy((226, 224, 212), (210, 170, 50), 18, .05), (220, 218, 205)), (daisy((126, 72, 176), (230, 190, 50), 26, .034, 3), (110, 66, 150)), (spray((228, 60, 104), 46, .034, False), (190, 60, 90)), (daisy((218, 172, 52), (70, 42, 22), 24, .06), (192, 152, 48)),
            (leaf(green, 1), green), (leaf((62, 112, 44), 9), (62, 112, 44)), (spray((122, 150, 128), 60, .022, True), (110, 138, 110)), (leaf((74, 124, 40), 14), (74, 124, 40)),
            (rosette((222, 188, 80)), (196, 164, 72)), (rosette((244, 150, 106)), (220, 135, 100)), (spray((118, 100, 188), 90, .018, True), (100, 96, 150)), (spray((240, 240, 232), 80, .016, False), (200, 205, 185)))):
        cellimg(i, cluster(draw, 8 if i in (2, 3, 4, 7) else 9) if i in (0, 1, 2, 3, 4, 5, 7, 12, 13) else draw, base)
    out.save(T / 'kiosk_flora.webp', quality=72, alpha_quality=70, method=6); print('kiosk_flora', (T / 'kiosk_flora.webp').stat().st_size // 1024, 'KB')

def cloth():
    """Canvas, near white so that vertex colour gives each parasol its own yellow: weave, creases, weather marks"""
    n = 256; Y, X = np.mgrid[0:n, 0:n]; weave = np.sin(X * math.pi / 2) * np.sin(Y * math.pi / 2)
    a = .90 + .012 * weave + .012 * noise((n, n), 61, 2.5) + .006 * noise((n, n), 62, 45)
    folds = noise((n, n), 65, 26, 4) * .022 + noise((n, n), 66, 9, 3) * .007; a = a + folds - .09 * ((X < 3) | (X >= n - 2)) + .035 * ((X >= 3) & (X < 7))
    save('kiosk_cloth', np.stack([a, a * .992, a * .97], -1), 76)

def plain():
    """Painted frame steel with a few runs; bucket plastic with tide marks"""
    n = 128; Y, X = np.mgrid[0:n, 0:n]; grain = noise((n, n), 71, 2.5); broad = noise((n, n), 72, 40)
    runs = sm(1.6, 2.8, noise((n, n), 73, 9, .12)) * sm(.2, 1.4, noise((n, n), 74, 30))
    save('kiosk_frame', np.array([150, 151, 147]) / 255 * (1 + .025 * grain + .045 * broad - .10 * runs)[..., None], 80)
    tide = sm(1.0, 2.0, noise((n, n), 75, 22, 4) + .5 * noise((n, n), 76, 6))
    for name, rgb, mark in (('kiosk_pail', (214, 212, 202), (150, 140, 116)), ('kiosk_tubblk', (26, 27, 27), (66, 64, 58))):
        c = np.array(rgb) / 255 * (1 + .02 * grain + .01 * broad)[..., None]; save(name, c + (np.array(mark) / 255 - c) * (.10 * tide)[..., None], 78)

if __name__ == '__main__':
    sheet(); atlas(); flora(); cloth(); plain()
