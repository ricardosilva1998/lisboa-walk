# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Textures of the vehicles, all drawn here (no photo pixels). uv run --with numpy --with pillow python parts/vehicles/tex.py [name ...]"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from palette import PAL, REGION
T = pathlib.Path(__file__).resolve().parent / 'tex'; T.mkdir(exist_ok=True)
DIN = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
def font(s, f=DIN, i=0): return ImageFont.truetype(f, int(s), index=i)
def noise(shape, seed, wl, stretch=1.0, band=.9):
    """Tileable noise, unit variance. wl: wavelength in pixels; stretch > 1 draws it out along the height"""
    h, w = shape; r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    f = np.hypot(fx, fy * stretch) * wl; amp = np.exp(-(np.log(np.maximum(f, 1e-6)) / band) ** 2); amp[0, 0] = 0
    n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * amp, s=(h, w)); return n / n.std()
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def normal(h, px):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * px); n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def lin(c): c = np.asarray(c, float); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)      # linear value to sRGB code
def save(name, a, q=82, aq=80):
    im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')); im.save(T / f'{name}.webp', quality=q, method=5, alpha_quality=aq); print(name, im.size, (T / f'{name}.webp').stat().st_size // 1024, 'KB')
def orm(name, rough, metal=0., q=80): save(name, np.stack([np.ones_like(rough), np.clip(rough, .02, 1), np.broadcast_to(metal, rough.shape)], -1), q)
DUST = np.array([.33, .30, .25]); ROAD = np.array([.17, .163, .152])      # dry dust, and the dark film low on a vehicle

def body_paint(name, col, rough, metal, seed, dirt=1., q=(88, 80)):
    """Atlas of hatch.uvpaint: upper half the belt round the car (6 x 1.5 m), lower half the top view. Dust as colour and roughness"""
    H, W = 512, 2048; z = (np.arange(H)[::-1, None] + .5) / H * 1.5; y = (np.arange(W)[None] + .5) / W * 6 - 3; runs = noise((H, W), seed + 3, 12, 12)
    f1, f2 = noise((H, W), seed + 10, 8, 3), noise((H, W), seed + 11, 2.5); wheel = lambda y0, k: np.exp(-(np.hypot((y - y0) / 1.0, (z - .24) / .75) / k) ** 2)      # wheels throw it up behind them, front is -y
    low = np.clip((.62 - z) / .46, 0, 1) ** 1.7; spray = np.maximum(wheel(-.86, .36), wheel(1.70, .36)); drops = sm(1.2, 1.7, noise((H, W), seed + 9, 7)) * (np.maximum(wheel(-.80, .46), wheel(1.74, .46)) + .2 * low); back = sm(1.80, 2.25, y) * np.clip((1.05 - z) / .75, 0, 1) ** 1.5
    d = .010 + .50 * low * (1 + .07 * f1 + .06 * f2) + .20 * drops + .40 * spray * (1 + .07 * f1 + .06 * f2) + .20 * back * (1 + .06 * f1 + .05 * f2) + .04 * sm(.8, 2.4, runs) * sm(.95, .4, z)
    c2 = noise((H, W), seed + 7, 6); spots = sm(1.9, 2.3, noise((H, W), seed + 8, 14)); t = .010 + .003 * c2 + .03 * spots
    d = np.clip(np.vstack([d, t]) * dirt, 0, .8)[..., None]; k = np.array(col) * (1 - d) + DUST * .60 * d; save(name + '_c', lin(k), q[0]); d = d[..., 0]; orm(name + '_orm', rough + (.75 - rough) * np.clip(d * 1.2, 0, 1), metal * (1 - .9 * np.clip(d * 1.2, 0, 1)), q[1])
def flake():
    """Normals of the metal flakes in the paint, repeated every 0.4 m: only seen as a fine glitter from nearby"""
    r = np.random.default_rng(8); n = np.dstack([np.clip(r.normal(0, .33, (128, 128, 2)), -.8, .8), np.ones((128, 128))]); save('flake_n', n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5, 56)

def tyre():
    """u: half the circumference (about 1 m), v: outer bead, sidewall, tread, sidewall. Returns colour, height in metres, roughness"""
    H, W = 512, 1024; v = (np.arange(H)[:, None] + .5) / H; u = (np.arange(W)[None] + .5) / W; im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); f = font(34)
    for x, s in ((40, 'TORCAL  URBANO 3'), (560, '195/55 R16  87H'), (850, 'TUBELESS')): d.text((x, 58), s, font=f, fill=255)
    im.paste(im.crop((0, 40, W, 110)).rotate(180), (0, 40))      # letters stand with their feet towards the rim
    for x in range(0, W, 8): d.line((x, 118, x, 132), fill=170, width=4)
    L = np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), float) / 255; ring = lambda c, w: np.exp(-((v - c) / w) ** 2); h = .0011 * L + .0022 * ring(.052, .010) + .0012 * ring(.215, .006) + .0012 * ring(.275, .006) + .0022 * ring(.948, .010)
    tr = sm(.345, .36, v) * sm(.655, .64, v); g = np.zeros((H, W))
    for c in (.405, .468, .532, .595): g = np.maximum(g, sm(.0115, .0075, np.abs(v - c)))
    ph = (u * 34 + 1.6 * np.abs(v - .5) * 10) % 1; sip = sm(.13, .07, np.abs(ph - .5)) * sm(.02, .04, np.abs(v - .5)); ph2 = (u * 68 + 9 * np.abs(v - .5)) % 1; sip2 = sm(.09, .04, np.abs(ph2 - .5)) * (np.abs(v - .5) < .1); g = np.maximum(g, np.maximum(sip, .6 * sip2) * tr) * sm(.325, .35, v) * sm(.675, .65, v); n1 = noise((H, W), 5, 60); n2 = noise((H, W), 6, 4)
    h = h - .005 * g + .00006 * n2; dust = np.clip(.16 + .04 * n1 + .04 * n2 + .16 * tr + .34 * L + .10 * ring(.052, .012) + .10 * ring(.245, .02), 0, 1) * (1 - g); k = (.018 + .002 * n2)[..., None] * (1 - dust[..., None] * .4) + np.array([.145, .142, .136]) * dust[..., None] * .24 + .012 * L[..., None]; return k * (1 - .80 * g)[..., None], h, .72 + .12 * dust
def rim(k):
    """416 px = 50 cm, flat picture of the wheel: bright metal, brake dust round the hub and in the corner of the rim, five bolts"""
    n = 416; y, x = (np.mgrid[0:n, 0:n] + .5) / n - .5; r = np.hypot(x, y) * .5; A, B = noise((n, n), 96, 90), noise((n, n), 97, 5); d = np.clip(k * (.06 + .03 * A + .03 * B + .34 * np.exp(-((r - .078) / .022) ** 2) + .34 * sm(.165, .198, r) * sm(.215, .204, r)), 0, .92)[..., None]
    c = np.array([.62, .62, .63]) * (1 - d) + np.array([.050, .046, .042]) * d; ro, me = .24 + .5 * d[..., 0], .85 * (1 - .8 * d[..., 0])
    for i in range(5): a = i * 2 * np.pi / 5 + .3; q = np.hypot(x * .5 - .046 * np.cos(a), y * .5 - .046 * np.sin(a)); m = sm(.0125, .0110, q); c = c * (1 - .93 * m)[..., None]; m = sm(.0085, .0075, q); c = c + np.array([.30, .30, .30]) * m[..., None]
    return c, ro, me
def wheel_far():
    """The whole wheel drawn flat, for the farthest level: ten spokes in pairs over a black gap"""
    n = 768; im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); p = lambda r, a: (n / 2 + r / .5 * n * np.cos(a), n / 2 + r / .5 * n * np.sin(a)); ring = lambda r, f: d.ellipse((*p(r, np.pi * 1.25)[:0], n / 2 - r / .5 * n, n / 2 - r / .5 * n, n / 2 + r / .5 * n, n / 2 + r / .5 * n), fill=f)
    ring(.25, 255); ring(.193, 0); ring(.13, 40)
    for i in range(10): b = i * np.pi / 5 + np.pi / 20 * (1 if i % 2 else -1); d.line((*p(.03, b), *p(.200, b + (i % 2 * 2 - 1) * .07)), fill=235, width=int(.027 / .5 * n))
    ring(.066, 215); ring(.026, 60); a = np.asarray(im.resize((192, 192), Image.LANCZOS), float) / 255; return np.array([.58, .58, .59]) * a[..., None] + .012, .32 + .3 * (1 - a), .75 * a
def slats():
    """Upper half: grille with two blades, lower half: intake with three, for the levels where they are not built. Colour, height, roughness"""
    h, w = 112, 192; v = np.tile((np.arange(h // 2) + .5) / (h // 2), 2)[:, None]; f = np.zeros((h, 1))      # v from the top of each half
    for k, cs in enumerate(((.30, .67), (.24, .51, .78))):
        for c in cs: t = (v[:h // 2] - c) / (.11 if k == 0 else .085); f[k * h // 2:(k + 1) * h // 2] += np.where(np.abs(t) < 1, 1 - .45 * (t + 1), 0)      # lit from above
    f = np.broadcast_to(f, (h, w)); return (.004 + np.array([.040, .040, .042]) * f[..., None]), .004 * f, .85 - .5 * f
def lamp_far():
    """The head lamp drawn flat, inner end to the left: housing, two bowls, indicator"""
    h, w = 80, 192; y, x = np.mgrid[0:h, 0:w]; X, Y = (x + .5) / w * .62, (.5 - (y + .5) / h) * .16; f = .15 + .05 * np.sin(X * 95) * np.sin(Y * 120 + 1); c = np.dstack([f, f, f * 1.05]); m = np.full((h, w), .5)
    for u, r, col in ((.14, .046, (.62, .63, .66)), (.385, .062, (.66, .67, .70)), (.665, .036, (.50, .42, .33))):      # bowls: dark above, bright below, a small bright bulb; no rings, they read as traffic lights
        q = np.hypot(X - u * .62, Y) / r; g = np.clip(.62 - .55 * Y / r, .15, 1) + .5 * np.exp(-(q / .28) ** 2); w_ = np.clip((1.08 - q) / .16, 0, 1)[..., None]; c = c * (1 - w_) + np.array(col) * g[..., None] * w_
    return c, .15, m
def parts():
    """The shared picture of palette.py: colour, normals (tyre only), roughness and metallic"""
    n = 1024; C, R, M, H = np.zeros((n, n, 3)) + .02, np.full((n, n), .7), np.zeros((n, n)), np.zeros((n, n)); N = np.zeros((n, n, 3)) + (.5, .5, 1)
    def put(name, c, r, m): u, v, w, h = REGION[name]; x, y, k = int(u * n), int((1 - v - h) * n), len(c); C[y:y + k, x:x + c.shape[1]] = c; R[y:y + k, x:x + c.shape[1]] = r; M[y:y + k, x:x + c.shape[1]] = m
    c, h, r = tyre(); put('tyre', c, r, 0); N[n // 2:] = normal(h, .0009); put('alloy', *rim(1.)); put('alloy_front', *rim(1.7)); put('wheel_far', *wheel_far()); put('lamp_far', *lamp_far()); c, h, r = slats(); put('slats', c, r, 0); y, x = 112, int(REGION['slats'][0] * n); N[y:y + 112, x:] = normal(h, .0016)
    t = np.clip(((1 - (np.arange(96) + .5) / n) - .918) / (.985 - .918), 0, 1)[:, None, None]
    for i, (c, r, m) in enumerate(PAL.values()): x = slice(i * 32, i * 32 + 32); C[:96, x] = np.array(c) * (1 - .22 * t) + ROAD * .22 * t; R[:96, x] = r + (.85 - r) * .7 * t[..., 0]; M[:96, x] = m * (1 - .6 * t[..., 0])
    save('parts_c', lin(C), 82); save('parts_n', N, 76); orm('parts_orm', R, M, 80)

def unreadable(im, box, seed, cells=6):
    """The characters of a number plate become marks nobody can read, from any distance (docs/good-enough.md): cell by cell their rows change places and sides, then all goes soft"""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = map(int, box); a = np.array(im.crop((x0, y0, x1, y1))); ink = np.flatnonzero((a.max(-1) < 110).any(1)); y1, y0 = y0 + int(ink[-1]) + 1, y0 + int(ink[0]); a = a[ink[0]:ink[-1] + 1]; rows = np.linspace(0, len(a), 8).astype(int)
    for c in np.array_split(np.arange(a.shape[1]), cells):
        part = a[:, c]; bands = [part[p:q] for p, q in zip(rows, rows[1:])]; a[:, c] = np.concatenate([bands[i][:, ::-1] if r.random() < .5 else bands[i] for i in r.permutation(len(bands))])
    k = (y1 - y0) // 8; im.paste(Image.fromarray(np.pad(a, ((k, k), (0, 0), (0, 0)), constant_values=int(a.max()))).filter(ImageFilter.GaussianBlur((y1 - y0) / 26)).crop((0, k // 2, x1 - x0, y1 - y0 + k + k // 2)), (x0, y0 - k // 2))

def plates():
    """Atlas 1024 x 512: long plate (upper), square two-line plate (lower left)"""
    S = 2; im = Image.new('RGB', (1024 * S, 512 * S), (232, 232, 226)); d = ImageDraw.Draw(im)
    def eu(x, y, w, h):
        d.rectangle((x, y, x + w, y + h), fill=(16, 52, 140)); cx, cy = x + w / 2, y + h * .32
        for i in range(12): a = i * np.pi / 6; d.ellipse((cx + w * .28 * np.cos(a) - 4, cy + w * .28 * np.sin(a) - 4, cx + w * .28 * np.cos(a) + 4, cy + w * .28 * np.sin(a) + 4), fill=(240, 210, 40))
        d.text((cx, y + h * .80), 'P', font=font(w * .72), fill=(240, 240, 240), anchor='mm')
    K = (18, 18, 20)
    def word(cx, cy, s, size, wide=1.0):
        f = font(size); w = d.textlength(s, font=f); t = Image.new('L', (int(w) + 8, int(size * 1.3))); ImageDraw.Draw(t).text((4, size * .1), s, font=f, fill=255); b = t.getbbox(); t = t.crop(b); t = t.resize((int(t.width * wide), t.height)); im.paste(K, (int(cx - t.width / 2), int(cy - t.height / 2)), t)
    W, Hh = 1024 * S, int(1024 * S * 110 / 520); eu(0, 0, int(W * .085), Hh); [word(W * x, Hh * .5, t, Hh * .86, .98) for x, t in ((.245, '46'), (.525, 'KR'), (.80, '17'))]; d.rectangle((3, 3, W - 4, Hh - 4), outline=(40, 40, 42), width=5)
    [d.ellipse((W * x - 9, Hh * .5 - 9, W * x + 9, Hh * .5 + 9), fill=(120, 118, 112)) for x in (.385, .665)]
    unreadable(im, (W * .11, Hh * .10, W * .97, Hh * .90), 3); y0 = 240 * S; w2, h2 = 400 * S, 270 * S; eu(0, y0, int(w2 * .13), h2 // 2); word(w2 * .56, y0 + h2 * .27, 'XT', h2 * .47); word(w2 * .5, y0 + h2 * .74, '40 ZQ', h2 * .47); d.rectangle((3, y0 + 3, w2 - 4, y0 + h2 - 4), outline=(40, 40, 42), width=5); [unreadable(im, (w2 * a, y0 + h2 * b, w2 * .96, y0 + h2 * (b + .42)), 5 + i, n) for i, (a, b, n) in enumerate(((.20, .06, 2), (.06, .53, 4)))]
    a = np.asarray(im.resize((1024, 512), Image.LANCZOS), float) / 255; n = noise((512, 1024), 9, 260); g = sm(-.5, 2.6, n + .5 * noise((512, 1024), 10, 7) + .4 * noise((512, 1024), 11, 40, 6)); a = a * (1 - .22 * g[..., None]) + np.array([.45, .42, .36]) * .22 * g[..., None]; save('plate_c', a, 74)

PINK = np.array([.61, .0005, .135]); INK, CREAM, SUN = np.array([.012, .016, .040]), np.array([.80, .76, .66]), np.array([.80, .42, .03])
class Art:
    """Flat colours drawn in metres (x to the right, z up) on a panel w x .47 m"""
    S = 2600
    def __init__(s, w, back): s.w = w; s.a = np.ones((int(.47 * s.S), int(w * s.S), 3)) * back
    def ink(s, col, draw): m = Image.new('L', s.a.shape[1::-1]); draw(ImageDraw.Draw(m)); m = np.asarray(m, float)[..., None] / 255; s.a += (col - s.a) * m
    def px(s, p): return [(x * s.S, s.a.shape[0] - z * s.S) for x, z in p]
    def stroke(s, d, pts, w):
        q = s.px(pts); d.line(q, fill=255, width=int(w * s.S), joint='curve'); r = w * s.S / 2
        for x, z in q: d.ellipse((x - r, z - r, x + r, z + r), fill=255)
    def poly(s, col, pts): s.ink(col, lambda d: d.polygon(s.px(pts), fill=255))
    def word(s, col, x, z, h, k=.25, slant=.16):
        """The firm's own letters: rings and stems of one thickness, leaning forward. h: height of the small letters. Returns the end"""
        arc = lambda cx, cz, r, a, b: [(cx + r * np.cos(np.radians(t)), cz + r * np.sin(np.radians(t))) for t in np.linspace(a, b, 40)]; r = (1 - k) / 2; ring = [arc(.5, .5, r, 0, 361)]; stem = lambda b=k / 2, X=.5 + r: [[(X, 1 - k / 2), (X, b)]]
        glyph = dict(v=([[(k / 2, 1 - k / 2), (.47, k / 2 + .02), (.94 - k / 2, 1 - k / 2)]], .90), a=(ring + stem(), 1.0), g=(ring + [[(.5 + r, 1 - k / 2)] + arc(.5, -.06, r, 0, -150)], 1.0), r=(stem(X=k / 2) + [arc(k / 2 + r * .95, .5, r, 180, 62)], .70), o=(ring, 1.0), s=([arc(.42, .69, .19, 38, 270)[:0] + arc(.41, .685, .19, 40, 268) + arc(.41, .315, .19, 88, -140)], .80))
        def run(d):
            q = x
            for c in 'vagarosa':
                for l in glyph[c][0]: s.stroke(d, [(q + (a + slant * b) * h, z + b * h) for a, b in l], k * h)
                q += (glyph[c][1] + .10) * h
            s.end = q
        s.ink(col, run); return s.end
    def snail(s, body, shell, x, z, r):
        """The mark: a snail whose house is a wheel"""
        s.ink(body, lambda d: (s.stroke(d, [(x - 1.75 * r, z), (x - .9 * r, z + .02 * r), (x + .9 * r, z), (x + 1.45 * r, z + .25 * r), (x + 1.65 * r, z + .85 * r)], .46 * r), s.stroke(d, [(x + 1.62 * r, z + 1.0 * r), (x + 1.50 * r, z + 1.55 * r)], .11 * r), s.stroke(d, [(x + 1.72 * r, z + 1.0 * r), (x + 1.95 * r, z + 1.50 * r)], .11 * r)))
        c = (x - .15 * r, z + 1.05 * r); disc = lambda q: (lambda d: d.ellipse((*s.px([(c[0] - q, c[1] + q)])[0], *s.px([(c[0] + q, c[1] - q)])[0]), fill=255)); s.ink(body, disc(1.08 * r)); s.ink(shell, disc(.90 * r)); s.ink(body, disc(.24 * r))
        s.ink(body, lambda d: [s.stroke(d, [(c[0] + e * r * np.cos(t + .9 * e), c[1] + e * r * np.sin(t + .9 * e)) for e in np.linspace(.2, .92, 12)], .11 * r) for t in np.arange(6) * np.pi / 3])
    def small(s, col, x, z, h, text, f=DIN): s.ink(col, lambda d: d.text(s.px([(x, z)])[0], text, font=font(h * s.S * 1.36, f), fill=255, anchor='ls'))
    def panel(s, w=1024, h=512): return np.stack([np.asarray(Image.fromarray(s.a[..., i].astype('f4')).resize((w, h), Image.LANCZOS)) for i in range(3)], -1)
def tuk_paint():
    """1024 x 1024. Upper half: rear panel 1.50 m wide; lower half: side panel 0.717 m wide; both 0.94 m per 1024 px high, bottom edge at v = .505 / .005"""
    wave = lambda w, a, b, k, up=0: [(x, a + (b - a) * x / w + k * np.sin(x / w * 2 * np.pi) + up) for x in np.linspace(0, w, 60)]; n = 1024
    A = Art(.717, CREAM); q = wave(.717, .235, .10, .045); A.poly(PINK, [(0, 0)] + q + [(.717, 0)]); A.ink(SUN, lambda d: A.stroke(d, wave(.717, .235, .10, .045, .012), .012)); A.word(INK, .045, .325, .071); A.snail(INK, SUN, .575, .175, .046); A.small(CREAM, .050, .150, .020, 'PASSEIOS POR LISBOA'); A.small(CREAM, .050, .117, .0150, 'DEVAGAR SE VÊ MELHOR')
    R = Art(1.5, PINK); R.poly(INK, [(0, 0)] + wave(1.5, .05, .125, -.05) + [(1.5, 0)]); R.ink(SUN, lambda d: R.stroke(d, wave(1.5, .05, .125, -.05, .012), .013)); e = R.word(CREAM, .268, .300, .084); R.snail(CREAM, SUN, e + .085, .315, .040); R.small(CREAM, .270, .213, .0235, 'LISBOA  |  SINTRA  |  CASCAIS'); R.small(CREAM, .815, .213, .0235, 'DEVAGAR SE VÊ MELHOR')
    col = np.vstack([R.panel(), A.panel()]); z = np.tile((np.arange(n // 2)[::-1, None] + .5) / n * .94, (2, 1)); A, B, C, R = noise((n, n), 51, 400), noise((n, n), 52, 50), noise((n, n), 53, 5), noise((n, n), 54, 14, 12)
    d = np.clip(.01 + .003 * B + .22 * np.clip(1 - z / .26, 0, 1) ** 1.6 * (1 + .08 * C) + .07 * sm(1.3, 1.8, noise((n, n), 55, 7)) * sm(.35, .05, z) + .04 * sm(.7, 2.2, R), 0, .7)[..., None]; save('tuk_c', lin(col * (1 - d) + ROAD * 1.3 * d), 69); orm('tuk_orm', .28 + .5 * d[..., 0])

def tuk_cloth():
    """1024 x 1024: upper half canopy (3.6 m long, 1.4 m from eave to ridge), lower left passenger seat, lower right cream leather of the driver's seat. And the chequer plate, 1.0 x 0.5 m: floor, right fifth bright aluminium"""
    n = 512; A, B, C = noise((n, n), 61, 200), noise((n, n), 62, 36), noise((n, n), 63, 4); u = (np.arange(n)[None] + .5) / n * np.ones((n, 1)); v = (np.arange(n)[::-1, None] + .5) / n * np.ones((1, n)); line = lambda c, w, q=u: sm(w + .003, w - .001, np.abs(q - c))
    e = np.abs(u - .5); band = sm(.225, .228, e) * sm(.403, .400, e); stitch = np.maximum.reduce([np.exp(-((u - c) / .003) ** 2) for c in (.098, .274, .726, .902)] + [np.exp(-((v - c) / .003) ** 2) for c in (.05, .95)]); edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))      # white vinyl between grey side panels (017)
    k = np.array([.78, .775, .755]) * (1 + .012 * A)[..., None]; k = k + (np.array([.155, .155, .165]) - k) * band[..., None]; wear = np.clip(.16 * np.exp(-edge / .018) + .02 * sm(.6, 2.4, B), 0, .5)[..., None]; seat = (k * (1 - wear) + DUST * .7 * wear) * (1 - .30 * stitch[..., None])
    cr = noise((n, n), 64, 16) ** 2; crease = np.exp(-cr * 7); hs = -.0012 * stitch + .0003 * band + .0005 * noise((n, n), 60, 150, .5) - .00004 * crease
    seam = np.maximum.reduce([np.exp(-((u - c) / .005) ** 2) for c in (.24, .76)] + [np.exp(-((v - c) / .005) ** 2) for c in (.36, .74)]); wear = .07 * sm(-.5, 2.2, B + .5 * A)[..., None]; leather = np.array([.62, .58, .50]) * (1 + .03 * A)[..., None] * (1 - wear) * (1 - .5 * seam[..., None]); hl = -.0022 * seam + .0008 * noise((n, n), 66, 90) - .0004 * crease
    w = (512, 1024); A, B, F = noise(w, 66, 300), noise(w, 67, 60), noise(w, 68, 40, 5); y = (np.arange(1024)[None] + .5) / 1024 * 3.6 - 1.4; t = (np.arange(512)[::-1, None] + .5) / 512; hoop = np.min([np.abs(y - h) for h in (-1.16, -.60, .22, 1.22, 2.13)], 0); welt = np.exp(-((np.abs(hoop - .028)) / .004) ** 2); hem = np.exp(-((t - .125) / .005) ** 2)
    d = np.clip(.015 + .008 * A + .02 * sm(0, 2, B) + .03 * sm(.6, 2, F) + .06 * sm(.06, .0, t) + .05 * np.exp(-(hoop / .03) ** 2), 0, .6)[..., None]; canvas = (np.array([.85, .85, .84]) * (1 - d) + DUST * .9 * d) * (1 - .20 * np.maximum(welt, hem))[..., None]
    pull = np.exp(-(hoop / .16) ** 2) * noise(w, 72, 34, .22); hc = .0050 * noise(w, 69, 170, .35) + .0022 * pull - .0016 * np.maximum(welt, hem); save('soft_c', lin(np.vstack([canvas, np.hstack([seat, leather])])), 88); n = np.vstack([normal(hc, .0030), np.hstack([normal(hs, .0011), normal(hl, .0014)])]); save('soft_n', Image.fromarray((np.clip(n, 0, 1) * 255 + .5).astype('u1')).resize((768, 768), Image.LANCZOS), 57)
    x, y = np.meshgrid((np.arange(1024) + .5) / 1024, (np.arange(512) + .5) / 1024); X, Y = x * 20, y * 20; q = ((X // 1 + Y // 1) % 2) > 0; fx, fy = X % 1 - .5, Y % 1 - .5; a, b = np.where(q, fx, fy), np.where(q, fy, fx); bump = sm(1.0, .70, np.hypot(a / .42, b / .13)); save('checker_n', normal(.0014 * bump, .0010), 76)
    B, C = noise((512, 1024), 73, 40), noise((512, 1024), 74, 4); d = np.clip((.05 + .16 * sm(.44, .66, x) + .06 * sm(-.5, 2., B)) * (1 - .55 * bump) + .012 * C, 0, .8); alu = x > .8; d = np.where(alu, .22 + .25 * (1 - bump), d)[..., None]; k = np.where(alu[..., None], .60, np.array([.014, .014, .015]) + .03 * bump[..., None]); save('checker_c', lin(k * (1 - d) + np.where(alu[..., None], DUST * .75, ROAD) * d), 76); d = d[..., 0]; orm('checker_orm', np.where(alu, .34, .45) + .4 * d, np.where(alu, .8, 0) * (1 - d))

def pink():
    """512 x 1024: v = height above the road / 1.8 m, u about 2 m. Road dust low down, runs, scuffs in the lowest part and near the edges of the fairing"""
    s = (1024, 512); A, B, C, R = noise(s, 91, 260), noise(s, 92, 40), noise(s, 93, 5), noise(s, 94, 14, 12); z = (np.arange(1024)[::-1, None] + .5) / 1024 * 1.8; r = np.random.default_rng(4); im = Image.new('L', (1024, 2048)); D = ImageDraw.Draw(im)
    for _ in range(110): h = .25 + .75 * r.random() ** 2.8; x, y, l, a = r.random() * 1024, 2048 * (1 - h / 1.8), 6 + 60 * r.random() ** 3, r.normal(0, .35); D.line((x, y, x + l * np.cos(a), y + l * np.sin(a)), fill=int(90 + 160 * r.random()), width=int(r.integers(1, 4)))
    for _ in range(40): x, y = r.random() * 1024, 2048 * (1 - (.25 + .16 * r.random()) / 1.8); q = 2 + 5 * r.random(); D.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=230)
    sc = np.asarray(im.resize((512, 1024), Image.LANCZOS), float)[..., None] / 255; drops = sm(1.3, 1.8, noise(s, 95, 6)) * sm(.80, .35, z)
    d = np.clip(.004 + .002 * B + .003 * C + .08 * np.clip((.60 - z) / .38, 0, 1) ** 1.6 * (1 + .07 * B + .08 * C) + .08 * drops + .02 * sm(.9, 2.4, R), 0, .75)[..., None]; k = PINK * (1 + .012 * A)[..., None] * (1 - d) + ROAD * d; k = k + (np.array([.42, .12, .19]) - k) * sc * .30; save('pink_c', lin(k), 82); orm('pink_orm', np.clip(.42 + .5 * d[..., 0] + .2 * sc[..., 0], 0, 1))

def strip():
    """Brushed steel of the leg shield strip: grain along it"""
    H, W = 256, 64; r = np.random.default_rng(21); g = r.normal(0, 1, (1, W)) + .35 * r.normal(0, 1, (H // 32, W)).repeat(32, 0); d = np.clip(.10 * np.linspace(-1, 1, H)[:, None] ** 3, 0, 1)      # a little dirt at the foot
    save('strip_c', lin(np.array([.70, .69, .67]) * (1 + .05 * g - d)[..., None]), 85); orm('strip_orm', np.clip(.13 + .025 * g + d, .08, .6), np.full((H, W), .95))

def film():
    """Dust on glass, RGBA. Upper left: windscreen seen from the front-top (x to the right is the driver's left) with wiped arcs and inspection stickers; upper right: rear window; lower half: side windows, front to the left"""
    H, W = 512, 1024; y, x = np.mgrid[0:H, 0:W]; u = (x + .5) / W; v = 1 - (y + .5) / H; B, runs = noise((H, W), 82, 9), noise((H, W), 84, 40, 9); fine = 1.; X = (u - .25) * 2.8; Y = v * .90 - 1.06; edge = lambda a, r1: np.exp(-((a - r1 - .004) / .006) ** 2)      # a line of dirt where the blade turns
    arc, line = np.zeros((H, W)), np.zeros((H, W))
    for cx, cy, r0, r1, a0, a1 in ((.10, -1.02, .12, .60, .10, 1.95), (-.50, -.98, .12, .56, .10, 1.95)): r = np.hypot(X - cx, (Y - cy) * 1.15); a = np.arctan2((Y - cy) * 1.15, X - cx); w = sm(a0, a0 + .04, a) * sm(a1, a1 - .04, a); arc = np.maximum(arc, sm(r0, r0 + .02, r) * sm(r1, r1 - .008, r) * w ); line = np.maximum(line, edge(r, r1) * w)
    X2, Z2 = (.75 - u) * -2.8, v * .37; r = np.hypot(X2, Z2 + .03); a = np.arctan2(Z2 + .03, X2); w = sm(.35, .39, a) * sm(3.05, 3.01, a); rear = sm(.10, .12, r) * sm(.36, .352, r) * w; left = u < .5
    d = np.where(left, .15 + .09 * sm(.25, .0, v), .27 + .10 * sm(.5, 0, v)) * fine * (1 - .80 * np.where(left, arc, rear)) + .10 * np.where(left, line * (1 - arc), edge(r, .36) * w); side = (.07 + .16 * sm(.45, .0, v) + .05 * sm(.8, 2.2, runs)) * fine; a = np.clip(np.vstack([d, side]), 0, .5)
    im = Image.fromarray((np.dstack([np.broadcast_to(lin(np.array([.40, .37, .32])), (2 * H, W, 3)), a]) * 255).astype('u1'), 'RGBA'); d = ImageDraw.Draw(im); px = lambda X, Y: ((X / 2.8 + .25) * W, (1 - (Y + 1.06) / .90) * H)
    for X0, c in ((-.545, (222, 226, 214, 255)), (-.485, (92, 150, 84, 255))): x0, y0 = px(X0, -.70); x1, y1 = px(X0 + .05, -.77); d.rounded_rectangle((x0, y0, x1, y1), 3, fill=c); d.line((x0 + 4, y0 + 10, x1 - 4, y0 + 10), fill=(60, 70, 60, 255), width=3); d.line((x0 + 4, y0 + 20, x1 - 4, y0 + 20), fill=(60, 70, 60, 255), width=2)
    save('film_c', im.resize((768, 768), Image.LANCZOS), 70, 100)

ALL = dict(film=film, pink=pink, flake=flake, parts=parts, hatch=lambda: body_paint('hatch', (.36, .368, .382), .45, .55, 31, .75, (85, 68)), plates=plates, tuk=tuk_paint, tukcloth=tuk_cloth, strip=strip)
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
