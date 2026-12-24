# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Textures of the signs part, all drawn here (no photo pixels). uv run --with numpy --with pillow python parts/signs/tex.py
Tiling paint/metal: 1 x 2 m at 1024 x 2048. Atlases: info (map and timetable), posters (posters, Trams flag, line signs), signs (tsunami sign, stickers), lens / lens_on (signal lamps unlit / lit)."""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = pathlib.Path(__file__).resolve().parent / 'tex'; T.mkdir(exist_ok=True)
S = '/System/Library/Fonts/Supplemental/'
FONT = {'din': (S + 'DIN Alternate Bold.ttf', 0), 'dinc': (S + 'DIN Condensed Bold.ttf', 0), 'b': (S + 'Arial Bold.ttf', 0), 'r': (S + 'Arial.ttf', 0), 'n': (S + 'Arial Narrow.ttf', 0), 'nb': (S + 'Arial Narrow Bold.ttf', 0), 'h': ('/System/Library/Fonts/HelveticaNeue.ttc', 1), 'fut': (S + 'Futura.ttc', 0), 'futb': (S + 'Futura.ttc', 2)}
def F(k, s): return ImageFont.truetype(FONT[k][0], int(s), index=FONT[k][1])

def noise(shape, seed, wl, stretch=1.0, band=.9):
    """Tileable noise, unit variance. wl: wavelength in pixels; stretch > 1 draws it out along the height"""
    h, w = shape; r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    f = np.hypot(fx, fy * stretch) * wl; amp = np.exp(-(np.log(np.maximum(f, 1e-6)) / band) ** 2); amp[0, 0] = 0
    n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * amp, s=(h, w)); return n / n.std()
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def normal(h, px):
    """height in metres, px in metres; OpenGL (+Y up)"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * px)
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def save(name, a, q):
    im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im.save(T / f'{name}.webp', quality=q, method=5)
    print(name, im.size, (T / f'{name}.webp').stat().st_size // 1024, 'KB')
def wrapped(shape, draw):
    """Draws once per neighbour so strokes tile"""
    h, w = shape; im = Image.new('L', (w * 3, h * 3)); draw(ImageDraw.Draw(im), w, h); a = np.asarray(im, float) / 255
    return a.reshape(3, h, 3, w).max((0, 2))

# ---------- paint: shared wear, one base colour map per paint
SH = (2048, 1024); r = np.random.default_rng(7)
low, mid, fine, grit = noise(SH, 1, 420), noise(SH, 2, 70), noise(SH, 3, 9), noise(SH, 4, 2.6, band=.5)
runs = noise(SH, 5, 26, 14); blot = noise(SH, 6, 30)
chip = sm(2.25, 2.4, .72 * noise(SH, 8, 13) + .55 * blot + .35 * low); chip_edge = sm(1.95, 2.3, .72 * noise(SH, 8, 13) + .55 * blot + .35 * low) - chip
def scratches(d, w, h):
    for _ in range(95):
        x, y, a, l = r.uniform(w, 2 * w), r.uniform(h, 2 * h), r.normal(math.pi / 2, .9), r.gamma(1.6, 22); c = r.normal(0, .25)
        p = [(x + l * t * math.cos(a + c * t), y + l * t * math.sin(a + c * t)) for t in np.linspace(0, 1, 6)]
        d.line(p, fill=int(r.uniform(60, 220)), width=int(r.choice([1, 1, 1, 2])))
scr = np.asarray(Image.fromarray((wrapped(SH, scratches) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.5)), float) / 255
grime = sm(.4, 2.6, runs + .5 * low) * .55 + sm(.6, 2.4, blot * .6 + mid * .7) * .25
def paint(name, rgb, fade, under, chips=1.0, dirt=(74, 66, 54)):
    """fade: colour the sun drives it to; under: primer or metal below the chips"""
    c, f, u, k = (np.array(v, float) / 255 for v in (rgb, fade, under, dirt)); k3 = lambda a: np.clip(a, 0, 1)[..., None]
    out = c + (f - c) * k3(.26 + .10 * low + .035 * mid); out = out * (1 + .018 * mid + .022 * fine + .02 * grit)[..., None]
    out = out + (k - out) * k3(grime * .34); out = out + (f * 1.08 - out) * k3(scr * .55)
    out = out * (1 - .35 * k3(chip_edge * chips)); m = k3(chip * chips); rust = np.array([96, 52, 28]) / 255 * (1 + .18 * fine)[..., None]
    save(name, out * (1 - m) + m * (u * .45 + rust * .55), 80)
def tiling():
    hgt = .00002 * noise(SH, 11, 7) + .000012 * grit - .00014 * chip - .00005 * scr
    save('paint_n', normal(hgt, .001), 86)
    ro = .40 + .05 * low + .05 * mid + .03 * grit + .30 * grime + .25 * chip + .18 * scr
    save('paint_orm', np.stack([np.ones(SH), np.clip(ro, .2, .95), np.zeros(SH)], -1), 78)
    save('gloss_orm', np.stack([np.ones(SH), np.clip(.20 + .03 * low + .02 * mid + .02 * grit + .30 * grime + .30 * chip + .20 * scr, .12, .95), np.zeros(SH)], -1)[::2, ::2], 78)      # fresh gloss of the green poles
    paint('p_grey', (84, 100, 92), (122, 134, 126), (120, 116, 108))
    paint('p_light', (156, 158, 155), (172, 173, 169), (120, 116, 108), .8)
    paint('p_green', (28, 84, 45), (64, 116, 74), (150, 146, 138), .8)
    paint('p_yellow', (206, 163, 42), (214, 180, 98), (140, 130, 114), .8, (84, 68, 38))
    paint('p_dark', (39, 40, 42), (66, 67, 68), (120, 120, 120), .55, (92, 86, 76))
    n = 512; Y, X = np.mgrid[0:n, 0:n]; ce = n / 8; rad = np.hypot((X % ce) - ce / 2 + .5, (Y % ce) - ce / 2 + .5) / ce; hole = 1 - sm(.24, .29, rad); rim = sm(.24, .29, rad) * (1 - sm(.29, .38, rad)); f = noise((n, n), 25, 60)      # perforated sheet, 12 cm tile
    v = .27 * (1 + .10 * f) + .12 * rim; save('perf', (v * (1 - hole) + .012 * hole)[..., None] * np.array([1, 1, 1.02]), 80)
    q = (1024, 512); w_, d_, f = noise(q, 26, 22, 3), noise(q, 27, 90), noise(q, 28, 5); k = sm(.1, 1.5, w_ + .5 * d_)[..., None]; dk = np.array([.155, .158, .163])      # frame: rubbed bevels, dusty top faces
    save('worn', dk * 1.25 + (np.array([.44, .44, .43]) - dk * 1.25) * k * .75, 80); save('dust', (dk + (np.array([.42, .395, .35]) - dk) * (.42 + .16 * d_ + .07 * f + .10 * w_).clip(0, .85)[..., None]), 80)
    a, b, g = noise(q, 21, 160), noise(q, 22, 3, 30), noise(q, 23, 40)
    al = .60 + .03 * a + .03 * b + .02 * g; save('alu', np.stack([al, al * 1.005, al * 1.0], -1) * (1 - .07 * sm(.8, 2.6, g + .5 * a))[..., None], 78)
    save('alu_orm', np.stack([np.ones(q), np.clip(.42 + .06 * a + .07 * b + .05 * sm(.8, 2.6, g), .2, .9), np.full(q, .95)], -1), 74)

# ---------- limestone calcada and kerb of the traffic island
def paving():
    n = 1024; c = 15; ce = n / c; rr = np.random.default_rng(31); gy, gx = np.mgrid[0:c, 0:c]
    px = (gx + .5 + .5 * (gy % 2) * 0 + rr.uniform(-.13, .13, (c, c))) * ce; py = (gy + .5 + rr.uniform(-.13, .13, (c, c))) * ce
    Y, X = np.mgrid[0:n, 0:n].astype(float); wx, wy = 2.6 * noise((n, n), 32, 60), 2.6 * noise((n, n), 33, 60)
    d1 = np.full((n, n), 1e9); d2 = d1.copy(); idx = np.zeros((n, n), int)
    for i in range(c):
        for j in range(c):
            dx = (X + wx - px[i, j] + n / 2) % n - n / 2; dy = (Y + wy - py[i, j] + n / 2) % n - n / 2; box = np.abs(dx) < 1.6 * ce
            d = np.where(box, (np.abs(dx) ** 3 + np.abs(dy) ** 3) ** (1 / 3), 1e9); m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d)); idx = np.where(m, i * c + j, idx); d1 = np.where(m, d, d1)
    e = (d2 - d1) / ce + .02 * noise((n, n), 34, 14); st = sm(.05, .17, e); tone = rr.normal(0, 1, c * c)[idx]; warm = rr.normal(0, 1, c * c)[idx]
    f = noise((n, n), 35, 5); g = noise((n, n), 36, 30); L = .76 * (1 + .10 * tone + .04 * f + .05 * g)
    col = np.stack([L * (1 + .008 * warm), L * .97, L * (.90 - .012 * warm)], -1); jo = np.array([.46, .43, .37]) * (1 + .12 * f)[..., None]
    col = jo + (col - jo) * st[..., None]; col *= (1 - .10 * sm(.5, 2, noise((n, n), 37, 220)))[..., None]
    save('pave', col, 78); save('pave_n', normal(.0032 * st + .0003 * f + .0006 * g, 1.2 / n), 82)
    save('pave_orm', np.stack([np.ones((n, n)), np.clip(.62 + .3 * (1 - st) + .05 * tone, .3, .95), np.zeros((n, n))], -1), 72)

def kerb():
    q = (512, 512); a, b, g = noise(q, 81, 150), noise(q, 82, 4), noise(q, 83, 24); v = .71 * (1 + .05 * a + .035 * b + .04 * g) * (1 - .22 * sm(1.1, 2.6, g + .6 * a))
    save('kerb', np.stack([v, v * .965, v * .885], -1), 80)

# ---------- printed things
def text(d, xy, s, f, fill, anchor='la', **k): d.text(xy, s, font=f, fill=fill, anchor=anchor, **k)
def tracked(d, x, y, s, f, fill, tr, anchor='l', bold=0):
    w = sum(d.textlength(c, font=f) + tr for c in s) - tr; x -= {'l': 0, 'm': w / 2, 'r': w}[anchor]
    for c in s: d.text((x, y), c, font=f, fill=fill, anchor='ls', stroke_width=bold, stroke_fill=fill); x += d.textlength(c, font=f) + tr
LINES = {'711': ((0, 146, 208), 'Terreiro do Paço'), '732': ((214, 60, 110), 'Hosp. Santa Maria'), '736': ((226, 88, 34), 'Cais do Sodré'), '746': ((120, 82, 160), 'Marquês de Pombal'), '759': ((196, 40, 60), 'Restauradores'), '207': ((28, 40, 92), 'Cais do Sodré')}
def lozenge(d, x, y, s, n, f=None):
    c = LINES[n][0]; d.rounded_rectangle((x, y, x + 2.15 * s, y + s), s * .32, fill=c); text(d, (x + 1.075 * s, y + s * .52), n, F('b', s * .78), 'white', 'mm')
YEL, INK = (214, 170, 36), (34, 30, 44)
def aged(im, seed, edge=0):
    """Sun-faded print with hand marks; edge: contact shadow of the frame, in pixels"""
    a = np.asarray(im, float) / 255; h, w = a.shape[:2]; z, y = noise((h, w), seed, 300), noise((h, w), seed + 1, 24, 8)
    a = (a + (.86 - a) * np.clip(.05 + .025 * z, 0, 1)[..., None]) * (1 - .05 * sm(.8, 2.8, y + .4 * z))[..., None] * .90
    if edge: Y, X = np.mgrid[0:h, 0:w]; a *= ((1 - .45 * np.exp(-Y / edge)) * (1 - .22 * np.exp(-(h - Y) / edge)) * (1 - .25 * np.exp(-np.minimum(X, w - X) / edge)))[..., None]
    return a
def info():
    """Map and timetable, 1.17 x .86 m, drawn at 2380 px/m and squeezed into the square"""
    CW, H, W = 2784, 2048, 1640; B = (22, 70, 168); im = Image.new('RGB', (CW, H), B); rr = np.random.default_rng(9); m = Image.new('RGB', (W, H), (238, 234, 222)); q = ImageDraw.Draw(m); GREEN, SQ = (196, 220, 180), (252, 243, 216)
    def blocks(x0, x1, y0, y1, w, h, gap, jit, deg=0, skip=lambda x, y: False):
        th = math.radians(deg); ca, sa = math.cos(th), math.sin(th); cx, cy, n = (x0 + x1) / 2, (y0 + y1) / 2, 40
        for i in range(-n, n):
            for j in range(-n, n):
                a, b = i * (w + gap), j * (h + gap); X, Y = cx + a * ca - b * sa, cy + a * sa + b * ca
                if not (x0 <= X <= x1 and y0 <= Y <= y1) or skip(X, Y): continue
                c = [(a + u * w / 2 + rr.normal(0, jit), b + v * h / 2 + rr.normal(0, jit)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                q.polygon([(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in c], fill=GREEN if jit and rr.random() < .05 else (222, 213, 196) if rr.random() < .8 else (212, 203, 186))
    av = lambda x, y: abs((x - 330) * 370 - (y - 260) * 360) / 516 < 62 and y < 700                                     # Avenida da Liberdade runs north-west from Restauradores
    blocks(-20, 700, 150, 660, 64, 88, 14, 3, 44, av); blocks(700, 1660, 150, 560, 66, 56, 15, 7, -14, lambda x, y: av(x, y) or abs(x - 1010) < 40)
    blocks(20, 420, 690, 1240, 32, 96, 11, 1.5, 4); blocks(455, 700, 660, 1420, 66, 74, 14, 4, 5); blocks(20, 440, 1290, 1560, 84, 48, 14, 3, -6); blocks(455, 760, 1460, 1590, 80, 50, 14, 2, -3)
    blocks(1215, 1660, 580, 1600, 58, 44, 15, 8, 24, lambda x, y: (x - 1420) ** 2 / 170 ** 2 + (y - 940) ** 2 / 200 ** 2 < 1)
    q.ellipse((1262, 752, 1578, 1128), fill=GREEN); q.line([(330, 260), (690, 630)], fill=(255, 252, 240), width=74); [q.line([(330 + o, 260 - o), (670 + o, 610 - o)], fill=GREEN, width=11) for o in (-26, 26)]; q.ellipse((235, 170, 385, 320), fill=GREEN, outline=(255, 252, 240), width=22)
    sx, sy = [742, 800, 858, 916, 974, 1032, 1090, 1148, 1196], [824, 912, 1000, 1088, 1176, 1264, 1352, 1430]                          # the Baixa: straight streets from Rossio to the river
    for i, (x0, x1) in enumerate(zip(sx, sx[1:])):
        for y0, y1 in zip(sy, sy[1:]): q.rectangle((x0 + (9 if i in (0, 2, 4, 6) else 6), y0 + 6, x1 - (9 if i in (1, 3, 5, 7) else 6), y1 - 6), fill=(224, 214, 194))
    q.rectangle((700, 560, 1200, 815), fill=(238, 234, 222)); q.rectangle((752, 578, 884, 800), fill=SQ); q.rectangle((968, 600, 1098, 730), fill=SQ); q.rectangle((752, 520, 884, 566), fill=(206, 192, 170))                 # Rossio, Pr. da Figueira, the theatre
    for r in ((706, 590, 740, 800), (896, 600, 954, 800), (968, 744, 1098, 800), (1112, 600, 1190, 800)): q.rectangle(r, fill=(224, 214, 194))
    q.rectangle((820, 1452, 1080, 1650), fill=SQ); [q.rectangle(r, fill=(206, 192, 170)) for r in ((748, 1452, 808, 1640), (1092, 1452, 1186, 1640))]                                              # Praça do Comércio at the river
    q.polygon([(0, 1600), (500, 1655), (1100, 1655), (1640, 1610), (1640, H), (0, H)], fill=(150, 200, 226))
    def lab(x, y, t, a=0, s=34, c=(112, 102, 92), f='r'):
        t_ = Image.new('RGBA', (560, 80), (0, 0, 0, 0)); text(ImageDraw.Draw(t_), (280, 40), t, F(f, s), (*c, 255), 'mm'); t_ = t_.rotate(a, expand=True, resample=Image.BICUBIC); m.paste(t_, (int(x - t_.width / 2), int(y - t_.height / 2)), t_)
    P = {'Marquês de Pombal': (310, 245), 'Avenida': (500, 432), 'Restauradores': (676, 610), 'Rossio': (818, 690), 'Pç. Figueira': (1033, 665), 'Martim Moniz': (1040, 420), 'Pç. Comércio': (950, 1550), 'Cais do Sodré': (430, 1590), 'Sta. Apolónia': (1330, 1545), 'Chiado': (590, 1080), 'Graça': (1480, 520), 'Santos': (110, 1565)}
    def route(pts, c, o): q.line([(P[n] if isinstance(n, str) else n)[0:2] and tuple(v + o for v in (P[n] if isinstance(n, str) else n)) for n in pts], fill=c, width=13, joint='curve')
    au, pr = [(742, 800), (742, 1441)], [(974, 760), (974, 1441)]
    for n, st, o in (('746', ['Marquês de Pombal', 'Avenida', 'Restauradores', 'Rossio'], -14), ('736', ['Marquês de Pombal', 'Avenida', 'Restauradores', 'Rossio', *au, 'Pç. Comércio', 'Cais do Sodré', 'Santos'], 0), ('711', ['Avenida', 'Restauradores', 'Rossio', *au, 'Pç. Comércio'], 14), ('759', ['Pç. Figueira', *pr, 'Pç. Comércio', 'Sta. Apolónia'], 0), ('732', ['Martim Moniz', 'Pç. Figueira', 'Rossio', 'Chiado', 'Cais do Sodré'], 0), ('207', ['Graça', 'Martim Moniz', 'Pç. Figueira'], 10)): route(st, LINES[n][0], o)
    lab(858, 1130, 'R. Augusta', 90); lab(1090, 1130, 'R. dos Fanqueiros', 90, 30); lab(220, 960, 'Bairro Alto', 0, 44); lab(1420, 940, 'Castelo', 0, 46, (80, 116, 72)); lab(1440, 1330, 'Alfama', 0, 44); lab(1000, 1850, 'Rio Tejo', 0, 78, (70, 130, 170), 'b')
    for n, (x, y) in P.items():
        b = n == 'Rossio'; r = 24 if b else 14; q.ellipse((x - r, y - r, x + r, y + r), fill='white', outline=(200, 20, 40) if b else (30, 30, 40), width=9 if b else 5)
        t = 56 if b else 38; f = F('b', t); w = q.textlength(n, font=f); dy = 62 if b else 0; x += -w / 2 - r if b else 0; x = min(x, W - w - 50); q.rounded_rectangle((x + r + 8, y + dy - t * .62, x + r + 24 + w, y + dy + t * .62), 8, fill='white'); text(q, (x + r + 16, y + dy), n, f, (200, 20, 40) if b else INK, 'lm')
    q.rounded_rectangle((40, 1740, 620, 1980), 18, fill='white'); [lozenge(q, 64 + (i % 3) * 184, 1764 + (i // 3) * 104, 76, n) for i, n in enumerate(LINES)]
    q.rectangle((0, 0, W, 140), fill=(18, 62, 140)); text(q, (44, 72), 'Rede de autocarros · Baixa', F('b', 84), 'white', 'lm'); im.paste(m, (0, 0)); d = ImageDraw.Draw(im)
    text(d, (W + 34, 82), 'Rossio', F('b', 128), 'white', 'lm'); text(d, (CW - 34, 56), 'Paragem 10307', F('b', 48), 'white', 'rm'); text(d, (CW - 34, 112), 'sentido Baixa', F('r', 46), 'white', 'rm')
    for i, n in enumerate(('711', '736')):                                       # two lines only, digits 17 mm high
        x, y, w, h = W + 26 + i * 562, 170, 534, 1790; d.rounded_rectangle((x, y, x + w, y + h), 14, fill=(250, 250, 246)); lozenge(d, x + 16, y + 16, 66, n); text(d, (x + 172, y + 50), LINES[n][1], F('nb', 52), INK, 'lm')
        d.rectangle((x, y + 98, x + w, y + 152), fill=LINES[n][0]); text(d, (x + 14, y + 126), 'Hora', F('b', 38), 'white', 'lm'); text(d, (x + 148, y + 126), 'Dias úteis · minutos', F('b', 38), 'white', 'lm')
        for k, hr in enumerate(range(5, 25)):
            y0 = y + 156 + k * 79
            if k % 2 == 0: d.rectangle((x + 3, y0, x + w - 3, y0 + 78), fill=(222, 229, 242))
            text(d, (x + 58, y0 + 41), f'{hr % 24:02d}', F('b', 60), INK, 'mm'); peak = 7 <= hr <= 19; a = int(rr.integers(1, 11)); st = 12 if peak else 20
            for u in range(5 if peak else 3): text(d, (x + 142 + u * 78, y0 + 41), f'{min(a + u * st, 59):02d}', F('n', 60), INK, 'lm')
        text(d, (x + 16, y + h - 24), 'Horário de inverno · válido desde 14 set', F('r', 26), (90, 90, 100), 'lm')
    text(d, (W + 34, 2006), 'Valide sempre o seu título de transporte.', F('r', 48), 'white', 'lm')
    save('info', aged(im.resize((2048, 2048), Image.LANCZOS), 41, 12), 86)

def flags():
    """Flag box of the yellow pole 720 x 547, line signs 640 x 410, stop label: the lower strip of posters.webp"""
    im = Image.new('RGB', (2048, 555), (40, 40, 42)); d = ImageDraw.Draw(im); rr = np.random.default_rng(9)
    f = Image.new('RGB', (1440, 1094), YEL); q = ImageDraw.Draw(f); q.rounded_rectangle((40, 40, 1400, 1054), 30, outline=(176, 120, 6), width=5)
    text(q, (90, 130), 'Rossio', F('b', 128), INK, 'lm'); text(q, (1350, 118), 'TRAMS', F('b', 72), INK, 'rm'); text(q, (1350, 178), 'Paragem 10307', F('r', 40), INK, 'rm')
    for i, n in enumerate(('711', '732', '736', '746', '759', '207')): lozenge(q, 90 + i * 213, 262, 88, n)
    q.rounded_rectangle((90, 440, 1350, 650), 16, fill=(12, 12, 13))
    for i, (n, t, mn) in enumerate((('711', 'TERREIRO PAÇO', '4 min'), ('736', 'CAIS DO SODRÉ', '9 min'))):
        y = 495 + i * 100; [text(q, (x, y), s, F('b', 70), (255, 128, 16), a) for x, s, a in ((120, n, 'lm'), (330, t, 'lm'), (1320, mn, 'rm'))]
    a = np.asarray(f).copy(); a[440:650:7, 92:1348] = a[440:650:7, 92:1348] // 4; a[442:648, 92:1348:7] = a[442:648, 92:1348:7] // 4; f = Image.fromarray(a); q = ImageDraw.Draw(f)
    text(q, (90, 740), 'Tempo de espera previsto', F('b', 50), INK, 'lm'); text(q, (90, 812), 'Envie SMS com o código da paragem', F('r', 46), INK, 'lm')
    q.rectangle((90, 890, 980, 896), fill=INK); text(q, (90, 950), 'Tarifa de bordo · moedas até 5 €', F('r', 44), INK, 'lm')
    q.rounded_rectangle((1080, 860, 1350, 1010), 14, fill='white'); [q.rectangle((1100 + i * 18, 875, 1100 + i * 18 + int(rr.integers(4, 13)), 985), fill=INK) for i in range(13)]
    im.paste(f.resize((720, 547), Image.LANCZOS), (0, 7))
    for x0, ns in ((730, ('711', '732', '736')), (1385, ('746', '759', '207'))):
        f = Image.new('RGB', (1280, 820), YEL); q = ImageDraw.Draw(f); text(q, (60, 105), 'Rossio', F('b', 110), INK, 'lm'); text(q, (1220, 105), 'TRAMS', F('b', 66), INK, 'rm')
        for i, n in enumerate(ns): lozenge(q, 60, 200 + i * 165, 130, n); text(q, (380, 268 + i * 165), LINES[n][1], F('nb', 92), INK, 'lm')
        q.rectangle((0, 730, 1280, 820), fill=(62, 44, 120)); text(q, (60, 776), 'Lisboa', F('b', 56), 'white', 'lm'); im.paste(f.resize((640, 410), Image.LANCZOS), (x0, 7))
    d.rectangle((730, 427, 1370, 487), fill=(236, 236, 232)); text(d, (756, 458), 'Rossio', F('b', 46), INK, 'lm'); text(d, (1350, 458), '10307', F('r', 34), INK, 'rm')
    return aged(im, 43)

def posters():
    W, H, k = 960, 1400, 2; out = np.zeros((2048, 2048, 3)); out[1493:] = flags()
    # A: tile exhibition. Quarter-turn tiles, some missing
    im = Image.new('RGB', (W * k, H * k), (240, 234, 218)); d = ImageDraw.Draw(im); rr = np.random.default_rng(5); C = [(24, 62, 128), (62, 122, 186), (232, 186, 74), (240, 234, 218)]; t = 320
    for j in range(5):
        for i in range(6):
            x, y = i * t, j * t; a, b = (C[0], C[3]) if (i + j) % 2 else (C[3], C[0]); d.rectangle((x, y, x + t, y + t), fill=b); g = int(rr.integers(4))
            if (i, j) in ((4, 3), (1, 4), (5, 4), (0, 1)): d.rectangle((x, y, x + t, y + t), fill=(196, 96, 58)); continue
            cx, cy = x + t * (g % 2), y + t * (g // 2); s = [(0, 90), (90, 180), (270, 360), (180, 270)][g]
            for rad, c in ((t, a), (t * .74, C[1]), (t * .5, C[2] if (i * 3 + j) % 4 == 0 else b), (t * .26, a)): d.pieslice((cx - rad, cy - rad, cx + rad, cy + rad), *s, fill=c)
    for i in range(7): d.line((i * t, 0, i * t, 5 * t), fill=(214, 206, 190), width=5)
    for j in range(6): d.line((0, j * t, W * k, j * t), fill=(214, 206, 190), width=5)
    d.rectangle((0, 1600, W * k, H * k), fill=(24, 62, 128)); text(d, (110, 1720), 'AZULEJO', F('futb', 330), (240, 234, 218), 'lt'); text(d, (116, 2060), 'A cidade em quadrados', F('fut', 136), (232, 186, 74), 'lt')
    d.line((116, 2290, 1804, 2290), fill=(240, 234, 218), width=5); text(d, (116, 2350), '3 de junho a 30 de setembro', F('fut', 92), 'white', 'lt'); text(d, (116, 2480), 'Terça a domingo, das 10h às 18h', F('fut', 72), (190, 206, 230), 'lt'); text(d, (116, 2580), 'Exposição · Entrada livre ao domingo', F('fut', 72), (190, 206, 230), 'lt')
    out[:1493, :1024] = aged(im.resize((1024, 1493), Image.LANCZOS), 45, 26)
    # B: summer evenings (the trees are in full leaf). Moon, blue hills and a sound wave
    im = Image.new('RGB', (W * k, H * k), (250, 120, 64)); d = ImageDraw.Draw(im)
    for i in range(60): u = i / 59; d.rectangle((0, i * 32, W * k, i * 32 + 33), fill=tuple(int(a + (b - a) * u) for a, b in zip((12, 18, 54), (104, 140, 186))))
    for _ in range(170): x, y, s = rr.uniform(0, W * k), rr.uniform(0, 1500), rr.uniform(3, 9); d.ellipse((x - s, y - s, x + s, y + s), fill=(226, 234, 246))
    d.ellipse((1150, 640, 1700, 1190), fill=(255, 226, 158))
    for i, c in enumerate(((150, 178, 206), (92, 126, 168), (44, 72, 118), (16, 26, 60))):
        d.polygon([(0, H * k)] + [(x, 1200 + i * 190 + 130 * math.sin(x / (330 - 30 * i) + i * 1.9) + 50 * math.sin(x / 130 + i)) for x in range(0, W * k + 20, 20)] + [(W * k, H * k)], fill=c)
    for i in range(48): h = 30 + 210 * abs(math.sin(i * .41) * math.cos(i * .173)); d.rounded_rectangle((110 + i * 36, 1960 - h, 130 + i * 36, 1960 + h), 10, fill=(255, 226, 158))
    text(d, (110, 130), 'VERÃO', F('futb', 250), 'white', 'lt'); text(d, (110, 380), 'NA PRAÇA', F('futb', 250), 'white', 'lt'); text(d, (116, 700), 'música ao ar livre', F('fut', 104), (255, 226, 158), 'lt')
    text(d, (116, 2330), 'Sextas e sábados, 21h30', F('futb', 112), 'white', 'lt'); text(d, (116, 2480), 'Junho a setembro · Entrada livre', F('fut', 90), 'white', 'lt'); text(d, (116, 2620), 'Traga uma manta e fique até tarde.', F('fut', 66), (186, 204, 232), 'lt')
    out[:1493, 1024:] = aged(im.resize((1024, 1493), Image.LANCZOS), 47, 26); save('posters', out, 84)

# ---------- road signs, lenses, stickers: 1024 x 2048
G, RED = (0, 116, 92), (190, 20, 40)
def sheared(size, s, f, fill, tr, k=.21):
    im = Image.new('RGBA', size, (0, 0, 0, 0)); tracked(ImageDraw.Draw(im), size[0] / 2, size[1] * .74, s, f, fill, tr, 'm', 3); return im.transform(size, Image.AFFINE, (1, k, -k * size[1] * .5, 0, 1, 0), Image.BICUBIC)
def person(d, x, y, s, edge):
    """Head and shoulders pictogram of the meeting point sign; edge: outline that separates the figures"""
    o = 11 if edge else 0; f = G if edge else 'white'
    d.ellipse((x - 33 * s - o, y - o, x + 33 * s + o, y + 70 * s + o), fill=f)
    d.rounded_rectangle((x - 78 * s - o, y + 88 * s - o, x + 78 * s + o, y + 160 * s), 34 * s, fill=f); d.rectangle((x - 78 * s - o, y + 120 * s, x + 78 * s + o, y + 210 * s), fill=f)
    if not edge:
        for a in (-1, 1): d.rectangle((x + a * 50 * s - 4 * s, y + 124 * s, x + a * 50 * s + 4 * s, y + 212 * s), fill=G)
        d.rectangle((x - 4 * s, y + 176 * s, x + 4 * s, y + 212 * s), fill=G)
def signs():
    rr = np.random.default_rng(12)
    k = 2; im = Image.new('RGB', (1000 * k, 1500 * k), 'white'); d = ImageDraw.Draw(im); R = lambda *a: tuple(v * k for v in a)
    d.rectangle(R(0, 0, 1000, 1500), fill=G); d.rounded_rectangle(R(30, 30, 970, 1470), 72 * k, fill=(236, 238, 236))
    tracked(d, 500 * k, 130 * k, 'PONTO DE ENCONTRO', F('din', 70 * k), RED, 11 * k, 'm', 3); tracked(d, 500 * k, 215 * k, 'EM CASO DE TSUNAMI', F('din', 63 * k), RED, 6 * k, 'm', 3)
    d.rectangle(R(140, 268, 862, 1001), fill=G); cx, cy = 501, 636
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        p = [(0, 0), (25, 0), (144, 112), (144, 44), (178, 78), (178, 178), (79, 178), (45, 143), (120, 143), (0, 26)]                  # from the outer corner inwards
        d.polygon([((cx + sx * (333 - a)) * k, (cy + sy * (336 - b)) * k) for a, b in p], fill=(236, 238, 236))
    big = 1.05
    for x, y in ((500, 476), (393, 524), (605, 526), (502, 578)):
        if (x, y) == (500, 476): d.ellipse(R(x - 36, y, x + 36, y + 74), fill=(236, 238, 236)); continue
        person_im = ImageDraw.Draw(im); sc = big; pd = person_im
        for e in (True, False): person(Scaled(pd, k), x, y, sc, e)
    for i, (s, y) in enumerate((('TSUNAMI MEETING', 1021), ('POINT', 1121))): t = sheared((1000 * k, 120 * k), s, F('din', 78 * k), (24, 24, 26, 255), 9 * k); im.paste(t, (0, y * k), t)
    d.rectangle(R(30, 1238, 970, 1266), fill=G); t = Image.new('RGBA', (300 * k, 127 * k)); text(ImageDraw.Draw(t), (150 * k, 127 * k), '112', F('b', 177 * k), (22, 22, 24, 255), 'ms'); t = t.resize((248 * k, 127 * k), Image.LANCZOS); im.paste(t, (473 * k, 1308 * k), t)
    d.polygon([(x * k, y * k) for x, y in ((311, 1293), (337, 1297), (333, 1331), (315, 1336), (309, 1345), (314, 1367), (327, 1391), (345, 1413), (361, 1424), (373, 1422), (386, 1405), (420, 1416), (413, 1443), (400, 1450), (382, 1453), (360, 1449), (337, 1435), (315, 1411), (297, 1381), (287, 1347), (287, 1320), (294, 1303))], fill=(22, 22, 24))      # slim handset
    for q in ((323, 1290, 319, 1338), (380, 1410, 420, 1427)): d.line(R(*q), fill=(236, 238, 236), width=4 * k)                 # gaps at the ear and mouth pieces
    for p in ((0, 250, 30, 253), (0, 830, 30, 833), (970, 340, 1000, 343), (970, 1090, 1000, 1093), (300, 0, 303, 30), (715, 1470, 718, 1500), (210, 1470, 213, 1500)): d.rectangle(R(*p), fill=(0, 78, 62))      # tape joints in the border
    face = np.asarray(im.resize((1000, 1500), Image.LANCZOS), float) / 255
    Y, X = np.mgrid[0:1500, 0:1000]; band = np.sin(X * 2 * np.pi / 27 + .15 * np.sin(Y / 90)); band = sm(-.25, .25, band); hexa = np.sin((X + Y) * 1.05) * np.sin((X - Y) * 1.05)
    face *= (.90 + .10 * band + .022 * hexa * (.4 + band))[..., None]; g1, g2 = noise((1500, 1000), 51, 260), noise((1500, 1000), 52, 30, 16)
    face *= (1 - .05 * sm(.9, 2.8, g2 + .5 * g1))[..., None]; ch = sm(3.7, 3.85, noise((1500, 1000), 53, 11) + .5 * g1)[..., None]; face = face * (1 - ch) + ch * np.array([.62, .62, .6])
    a = np.full((2048, 1024, 3), .15); a[:1500, :1000] = face; ro = np.full((2048, 1024), .5); ro[:1500, :1000] = .34 + .08 * band + .05 * g1 + .2 * ch[..., 0]
    def cell(x, w, bg, fn): c = Image.new('RGB', (w * 3, 768), bg); fn(ImageDraw.Draw(c)); a[1776:2032, x:x + w] = np.asarray(c.resize((w, 256), Image.LANCZOS), float) / 255
    cell(264, 180, (238, 238, 232), lambda d: (d.rectangle((0, 0, 540, 200), fill=(20, 104, 60)), text(d, (270, 100), 'LIXO', F('din', 150), 'white', 'mm'), text(d, (270, 330), 'Mantenha', F('b', 96), INK, 'mm'), text(d, (270, 440), 'a cidade', F('b', 96), INK, 'mm'), text(d, (270, 550), 'limpa', F('b', 96), INK, 'mm'), text(d, (270, 690), 'N.º 0417', F('r', 60), INK, 'mm')))
    cell(452, 180, (250, 214, 20), lambda d: (d.polygon([(270, 70), (500, 480), (40, 480)], outline=(20, 20, 20), width=30), d.polygon([(290, 170), (220, 320), (275, 320), (240, 430), (330, 280), (275, 280)], fill=(20, 20, 20)), text(d, (270, 570), 'PERIGO', F('b', 110), (20, 20, 20), 'mm'), text(d, (270, 680), 'ELÉTRICO', F('b', 84), (20, 20, 20), 'mm')))
    cell(640, 180, (226, 60, 110), lambda d: (d.ellipse((60, 60, 480, 480), fill=(250, 240, 220)), d.pieslice((60, 60, 480, 480), 20, 200, fill=(30, 40, 90)), text(d, (270, 620), 'maré alta', F('futb', 84), 'white', 'mm')))
    t = Image.new('RGB', (180, 256), (206, 202, 190)); d = ImageDraw.Draw(t); d.rectangle((14, 16, 166, 74), fill=(150, 130, 128)); [d.rectangle((14, 90 + k * 17, 14 + int(rr.integers(90, 150)), 96 + k * 17), fill=(150, 146, 140)) for k in range(9)]      # old sticker, half scraped off
    c = np.asarray(t, float) / 255 * (1 + .03 * noise((256, 180), 61, 20) + .03 * noise((256, 180), 62, 4))[..., None]; tear = noise((256, 180), 63, 120) + .22 * noise((256, 180), 64, 14); gone = sm(.45, .52, tear)[..., None]; a[1776:2032, 828:1008] = c + (np.array([.50, .48, .43]) * (1 + .05 * noise((256, 180), 65, 6))[..., None] - c) * gone
    m = Image.new('RGB', (1024, 256), (92, 92, 90)); d = ImageDraw.Draw(m); ImageDraw.Draw(m).rectangle((0, 0, 1024, 256), fill=(38, 39, 40))      # row at y 1512: more stickers for the shelter
    for x, bg, fn in ((2, (236, 236, 230), lambda x: (d.rectangle((x + 14, 40, x + 200, 112), fill=(28, 28, 30)), text(d, (x + 107, 76), 'DEVAGAR', F('b', 36), 'white', 'mm'), text(d, (x + 107, 160), 'rádio 98', F('futb', 44), (28, 28, 30), 'mm'))), (232, (24, 60, 132), lambda x: (text(d, (x + 107, 90), 'QUARTO', F('din', 52), 'white', 'mm'), text(d, (x + 107, 150), 'aluga-se', F('b', 40), 'white', 'mm'), text(d, (x + 107, 200), 'Baixa', F('r', 32), 'white', 'mm'))), (462, (240, 196, 30), lambda x: (d.ellipse((x + 47, 50, x + 167, 170), fill=(200, 40, 44)), text(d, (x + 107, 206), 'sardinha', F('futb', 36), INK, 'mm')))):
        d.rectangle((x, 2, x + 214, 254), fill=bg); fn(x)
    b = np.asarray(m, float) / 255; b *= (1 + .03 * noise((256, 1024), 67, 30) + .02 * noise((256, 1024), 68, 4))[..., None]; g_ = sm(1.35, 1.42, noise((256, 1024), 69, 90) + .2 * noise((256, 1024), 70, 12))[..., None]; a[1512:1768] = b + (.46 - b) * g_
    save('signs', a, 86); save('signs_orm', np.stack([np.ones_like(ro), np.clip(ro, .1, .9), np.zeros_like(ro)], -1)[::2, ::2], 76)
class Scaled:
    """ImageDraw proxy with a drawing scale"""
    def __init__(s, d, k): s.d, s.k = d, k
    def __getattr__(s, n): return lambda box, *a, **kw: getattr(s.d, n)(tuple(v * s.k for v in box), *[v * s.k for v in a], **kw)

def lens():
    """Signal lamps, six 256 px cells: red amber green / standing man, walking man, countdown. lens: unlit base colour (alpha cuts out the countdown), lens_on: lit, for the emission"""
    q = 256; Y, X = np.mgrid[0:q, 0:q]; u, v = (X - 127.5) / 124, (Y - 127.5) / 124; rad = np.hypot(u, v); p = 9.0; ro = np.floor(Y / (p * .866)); gx = (X - (ro % 2) * p / 2) % p - p / 2; gy = Y % (p * .866) - p * .433
    led = np.exp(-(gx ** 2 + gy ** 2) / 5.0); prism = .5 + .5 * np.cos(X * 2 * np.pi / 9) * np.cos(Y * 2 * np.pi / 9); ring = .5 + .5 * np.cos(rad * 60)      # single LEDs behind the lens
    off, on = np.full((512, 1024, 4), .012), np.zeros((512, 1024, 3)); off[..., 3] = 1
    for i, (dark, c) in enumerate((((.20, .022, .018), (1, .045, .02)), ((.30, .17, .025), (1, .42, .02)), ((.022, .19, .145), (.05, 1, .52)))):
        off[:q, i * q:(i + 1) * q, :3] = np.array(dark) * (.85 + .55 * prism + .25 * ring * (rad > .5) + .35 * led)[..., None]
        k = (.07 + 1.0 * led ** 1.6) * (1 - .45 * sm(.55, 1.0, rad)); on[:q, i * q:(i + 1) * q] = np.array(c) * k[..., None] + np.array([.30, .22, .16]) * (led ** 3 * (1 - rad.clip(0, 1)))[..., None] * .5
    def mask(fn): m = Image.new('L', (512, 512)); fn(ImageDraw.Draw(m)); return np.asarray(m.resize((q, q), Image.LANCZOS), float) / 255
    def stand(d): d.ellipse((224, 52, 288, 120), fill=255); d.rounded_rectangle((196, 128, 316, 300), 34, fill=255); [d.rounded_rectangle(b, 14, fill=255) for b in ((172, 134, 206, 296), (306, 134, 340, 296), (204, 260, 250, 456), (262, 260, 308, 456))]
    def walk(d):
        d.ellipse((228, 50, 288, 116), fill=255); d.polygon([(214, 126), (286, 122), (304, 150), (298, 270), (222, 270)], fill=255)
        for p, w in (([(222, 140), (176, 206), (132, 246)], 28), ([(292, 144), (330, 210), (372, 240)], 28), ([(240, 262), (214, 350), (146, 446), (118, 446)], 40), ([(276, 262), (300, 350), (356, 440), (392, 432)], 40)): d.line(p, fill=255, width=w, joint='curve')
    def count(d): [d.rounded_rectangle(b, 8, fill=255) for b in ((300, 96, 400, 118), (396, 112, 418, 246), (300, 244, 400, 266), (282, 262, 304, 396), (300, 392, 400, 414))]
    pix = np.cos(X * 2 * np.pi / 6) * np.cos(Y * 2 * np.pi / 6) > -.35
    for i, (fn, c, dim) in enumerate(((stand, (1, .05, .02), (.085, .03, .028)), (walk, (.02, .95, .27), (.028, .075, .045)), (count, (.03, .92, .42), (.05, .06, .055)))):
        m = mask(fn); on[q:, i * q:(i + 1) * q] = np.array(c) * (m * (.35 + .65 * pix))[..., None]; off[q:, i * q:(i + 1) * q, :3] = .014 + np.array(dim) * (m * pix)[..., None]
        if fn is count: off[q:, i * q:(i + 1) * q, 3] = m > .5
    Image.fromarray((off.clip(0, 1) * 255).astype(np.uint8), 'RGBA').save(T / 'lens.webp', quality=90, method=5, exact=True); save('lens_on', on, 90)

def joint():
    """Dirty joint where a pole enters the paving. Across: once round the pole; down: 0 to 18 cm from it"""
    h, w = 256, 1024; Y, X = np.mgrid[0:h, 0:w]; d = Y / h * .18; f, g, b = noise((h * 4, w), 91, 5)[:h], noise((h * 4, w), 92, 90)[:h], noise((h * 4, w), 93, 26)[:h]
    teeth = np.repeat(np.random.default_rng(8).uniform(-.010, .014, 16), 64)[None]; edge = .035 + .5 * np.roll(teeth, 13, 1) + .003 * b                 # the stones round the pole end at different distances
    j = 1 - sm(-.003, .005, d - edge); st = (.62 * np.exp(-d / .06) * (1 + .35 * g + .25 * b)).clip(0, .7) * (1 - sm(.10, .17, d))
    al = np.maximum(j * .97, st); c = (np.array([.16, .136, .108]) * (1 - j[..., None]) + np.array([.25, .212, .165]) * j[..., None]) ** .4545 * (1 + .13 * f + .07 * g + .05 * b)[..., None]; c *= ((.80 + .20 * sm(0, .010, d)) * (1 - .25 * np.exp(-((d - edge) / .003) ** 2)))[..., None]
    Image.fromarray((np.clip(np.concatenate([c, al[..., None]], -1), 0, 1) * 255).astype(np.uint8), 'RGBA').save(T / 'joint.webp', quality=88, method=5, exact=True); print('joint')
CLEAR = .32                                                                       # alpha of clean glass
def glass():
    """Shelter panes, 2.3 x 2.02 m from z .135: haze, wiping arcs, rain streaks, splash dirt at the foot, dot band at 1.0 to 1.5 m, scratched tags (photo 180). Second image: cover sheets"""
    n = 2048; sh = (n, n); low, sm1, dr = noise(sh, 71, 600), noise(sh, 72, 68), noise(sh, 73, 22, 38, .7); Y, X = np.mgrid[0:n, 0:n] / (n - 1); e = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); z = .135 + 2.02 * (1 - Y)
    rr = np.random.default_rng(3); m = Image.new('L', (n, n)); d = ImageDraw.Draw(m)
    for _ in range(34):                                                    # hands and wiping arcs
        x, y, s = rr.uniform(0, n), rr.uniform(.25, .8) * n, rr.uniform(48, 190); d.arc((x - s, y - s, x + s, y + s), rr.uniform(0, 360), rr.uniform(360, 620), fill=int(rr.uniform(40, 120)), width=int(rr.uniform(12, 44)))
    hand = np.asarray(m.filter(ImageFilter.GaussianBlur(13)), float) / 255
    m = Image.new('L', (n, n)); d = ImageDraw.Draw(m)
    for _ in range(15):                                                    # tags scratched into the glass
        x, y, s, k = rr.uniform(.05, .95) * n, rr.uniform(.12, .55) * n, rr.uniform(40, 120), rr.uniform(0, 6, 6); t = np.linspace(0, rr.uniform(5, 11), 70)
        d.line([(x + s * (.55 * a + .5 * math.sin(2.1 * a + k[0]) + .3 * math.sin(4.7 * a + k[1])) - s * 2, y + s * (.8 * math.sin(1.7 * a + k[2]) + .45 * math.sin(3.9 * a + k[3]))) for a in t], fill=int(rr.uniform(70, 170)), width=int(rr.uniform(3, 7)), joint='curve')
    tag = np.asarray(m.filter(ImageFilter.GaussianBlur(1.1)), float) / 255
    p = 26.0; ro = np.floor(Y * n / p); dx = (X * n + (ro % 2) * p / 2) % p - p / 2; dy = Y * n % p - p / 2; size = 7.6 * np.clip(1.25 - np.abs(z - 1.25) / .25 * .95, 0, 1); dots = np.clip(size - np.hypot(dx, dy) + .5, 0, 1) * (size > 1.5)
    m = 1 - (1 - .62 * np.exp(-e / .010)) * (1 - .30 * sm(-.4, 2.8, .30 * sm1 + 1.1 * low)) * (1 - .42 * hand) * (1 - .55 * sm(.9, 2.6, dr) * (.35 + Y).clip(0, 1)); dirt = m[..., None]; foot = np.exp(-(z - .135) / .13) * sm(-1.1, 1.3, .8 * noise(sh, 78, 150) + .6 * noise(sh, 79, 24) + .5 * dr)      # splashes, never a closed band
    al = CLEAR + (.60 - CLEAR) * m; c = (np.array([.17, .27, .27]) * CLEAR * (1 - dirt) + np.array([.55, .52, .455]) * .60 * dirt) / al[..., None]      # clean glass only darkens; the sharp reflection comes from the material's high IOR
    al = al + (np.minimum(al, .45) - al) * sm(.8, .5, z); w_ = np.maximum(al, CLEAR + .25 * foot); c = c + (np.array([95, 90, 80]) / 255 - c) * (foot * .85)[..., None]; al = w_
    for k, col in ((tag * .55, .80), (dots * .5, .84)): al = al + (1 - al) * k; c = c + (col - c) * (k / np.maximum(al, 1e-3)).clip(0, 1)[..., None]
    out = lambda name, c, al, q: (Image.fromarray((np.clip(np.concatenate([c, al[..., None]], -1), 0, 1) * 255).astype(np.uint8), 'RGBA').save(T / f'{name}.webp', quality=q, method=5, exact=True), print(name, (T / f'{name}.webp').stat().st_size // 1024, 'KB'))
    out('glass', c, al.clip(0, .9), 74); save('glass_orm', np.stack([np.ones(sh), np.clip(.025 + .75 * np.maximum(m, foot * .6), .02, .6), np.zeros(sh)], -1)[::4, ::4], 74)
    n = 1024; sh = (n, n); Y, X = np.mgrid[0:n, 0:n] / (n - 1); e = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); low, dr = noise(sh, 75, 260), noise(sh, 76, 12, 10); m = Image.new('L', (n, n)); d = ImageDraw.Draw(m)
    for _ in range(70): x, y, a, l = rr.uniform(0, n), rr.uniform(0, n), rr.normal(.6, .7), rr.gamma(1.6, 40); d.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=int(rr.uniform(40, 170)), width=1)
    al = .045 + .012 * low + .22 * np.exp(-e / .010) + .16 * np.exp(-(1 - Y) / .05) + .07 * sm(.9, 2.6, dr) + .35 * np.asarray(m, float) / 255 + .20 * sm(3.0, 3.3, noise(sh, 77, 9) + .4 * low)
    out('cover', np.ones((n, n, 3)) * np.array([.62, .60, .55]), al.clip(0, .8), 76)
if __name__ == '__main__':
    import sys; [globals()[f]() for f in sys.argv[1:] or ('tiling', 'paving', 'kerb', 'info', 'posters', 'signs', 'lens', 'glass', 'joint')]
