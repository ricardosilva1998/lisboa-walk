# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the platforms, all drawn here: slotted slabs, yellow studs, worn mosaic floor, one sheet of signs, spray tags (invented). No Blender:
uv run -q --with numpy --with pillow python parts/cais_platforms/paint.py      -> tex/pf_*.webp, tex/signs.json {name: [u0, v0, u1, v1, width / height]}"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools')); import guard                 # noqa: F401
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
TEX = pathlib.Path(__file__).resolve().parent / 'tex'; R = np.random.default_rng(1895)
F = '/System/Library/Fonts/Supplemental/'; font = lambda s, f='Arial Bold.ttf': ImageFont.truetype(F + f, int(s))
def fbm(n, beta=1.6, lo=0, seed=0):
    r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.rfftfreq(n)[None] * n); a = np.fft.irfft2(np.where(f > max(lo, .5), 1 / np.maximum(f, 1) ** beta, 0) * np.exp(1j * r.uniform(0, math.tau, f.shape)), (n, n)); return a / a.std()
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hexc = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def save(a, name, q=84): Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(TEX / f'{name}.webp', quality=q, method=6)      # row 0 at the bottom, as in uv
def normal(h, metres): n = len(h); k = n / metres / 2; x, y = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(x * x + y * y + 1); return np.stack([-x / l, -y / l, 1 / l], -1) * .5 + .5
def grid(n): y, x = (np.mgrid[0:n, 0:n] + .5) / n; return x, y
def grate():
    """Dark slotted concrete slabs between the rails, 1.2 m, slots across the track in two rows (photos 232, 454); u along the track."""
    n = 1024; x, y = grid(n); a, b = fbm(n, 1.7, seed=1), fbm(n, 1., 30, 2); k = 12; u = np.abs((x * k) % 1 - .5) / k * 1.2; v = np.abs((y * 2) % 1 - .5) * .6      # metres from the middle of a slot
    d = np.hypot(np.maximum(u - .004, 0), np.maximum(v - .235, 0)); s = smooth(.020, .013, d); j = smooth(.006, .002, np.minimum(np.minimum(x, 1 - x), np.abs(y - .5)) * 1.2)
    c = hexc('6e6a64') * (1 + .10 * a + .07 * b)[..., None]; c = c + (.45 * smooth(.4, 1.8, a - .3 * b))[..., None] * (hexc('453d36') - c); c = c + s[..., None] * (hexc('14110f') - c) + (.7 * j)[..., None] * (hexc('1d1a17') - c); save(c, 'pf_grate_c'); save(normal(-.014 * s - .006 * j + .0007 * b, 1.2), 'pf_grate_n', 70)
def stud():
    """Yellow warning tiles, 30 cm, round studs, trodden dark (photo 454)."""
    n = 512; x, y = grid(n); a, b = fbm(n, 1.5, seed=3), fbm(n, 1., 20, 4); k = 12; r = np.hypot((x * k) % 1 - .5, (y * k) % 1 - .5) / k * .6; s = smooth(.0145, .010, r); j = smooth(.004, .0015, np.minimum(np.abs((x * 2 + .5) % 1 - .5), np.abs((y * 2 + .5) % 1 - .5)) * .3)
    c = hexc('b39a4c') * (1 + .06 * a + .06 * b)[..., None]; c = c + (.55 * smooth(-.4, 1.6, a + .5 * b) * (1 - .6 * s))[..., None] * (hexc('6d6450') - c); c *= (1 + .10 * s)[..., None]; c = c + (.7 * j)[..., None] * (hexc('3c362c') - c); save(c, 'pf_stud_c'); save(normal(.0045 * s - .002 * j + .0003 * b, .6), 'pf_stud_n', 70)
def ballast():
    """Crushed stone of the open tracks: angular pieces of 3 to 6 cm in two layers, rust and oil dust (no photo: assumed)."""
    n = 1024; r = np.random.default_rng(31); x, y = grid(n); a, b = fbm(n, 1.6, seed=32), fbm(n, 1., 50, 33); H, C = np.zeros((n, n)), np.zeros((n, n, 3)) + hexc('1c1916')
    for N, base, w0, w1, part in ((26, .0, .78, .95, 1), (31, .22, .55, .75, 1), (27, .45, .42, .62, .7)):
        P, T, W = r.uniform(.1, .9, (N, N, 2)), r.uniform(0, math.tau, (N, N)), r.uniform(w0, w1, (N, N)); tone = r.normal(1, .13, (N, N)); hue = r.uniform(0, 1, (N, N)); cx, cy = (x * N).astype(int), (y * N).astype(int); G = r.normal(0, .5, (N, N, 2)); up = r.uniform(.6, 1, (N, N)) * (r.uniform(size=(N, N)) < part)
        for i in range(-1, 2):
            for j in range(-1, 2):
                X, Y = (cx + i) % N, (cy + j) % N; u, v = x * N - cx - i - P[Y, X, 0], y * N - cy - j - P[Y, X, 1]; t = T[Y, X]; p, q = u * np.cos(t) + v * np.sin(t), (v * np.cos(t) - u * np.sin(t)) * 1.35; d = np.maximum.reduce([np.abs(p), np.abs(q), np.abs(p * .80 + q * .75), np.abs(p * .50 - q * .95)]) / W[Y, X] + .012 * b
                h = (base + (.62 + .5 * (G[Y, X, 0] * u + G[Y, X, 1] * v)) * smooth(1., .80, d)) * up[Y, X] * (d < 1); top = h > H; c = (hexc('8b857b') + hue[Y, X][..., None] * (hexc('94826c') - hexc('8b857b'))) * (tone[Y, X] * (.50 + .50 * smooth(1., .85, d)) * (.62 + .85 * base))[..., None]; C = np.where(top[..., None], c, C); H = np.where(top, h, H)
    C *= (1 + .07 * b)[..., None]; C += (.40 * smooth(.2, 1.8, a))[..., None] * (hexc('5b4636') * (.4 + .6 * H)[..., None] - C); save(C, 'pf_ballast_c'); save(normal(.030 * H, 1.6), 'pf_ballast_n', 72)
def floor():
    """Portuguese paving worn flat and shiny: small pale stones in slanting rows, dark joints, gum and stains (photos 13, 454, 470)."""
    n, N = 2048, 54; r = np.random.default_rng(5); x, y = grid(n); a, b, f = fbm(n, 1.7, seed=6), fbm(n, 1., 40, 7), fbm(n, 1.3, 6, 8); best, second, idx = np.full((n, n), 9.), np.full((n, n), 9.), np.zeros((n, n), int)
    px = (np.arange(N)[None] + .5 + r.normal(0, .10, (N, N))) / N; py = (np.arange(N)[:, None] + .5 + .5 * (np.arange(N)[None] % 2) * 0 + r.normal(0, .10, (N, N))) / N; cx, cy = (x * N).astype(int), (y * N).astype(int); X, Y = x + .0016 * f, y + .0016 * b
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            p, q = (cy + i) % N, (cx + j) % N; dx, dy = (X - px[p, q] + .5) % 1 - .5, (Y - py[p, q] + .5) % 1 - .5; d = np.maximum(np.abs(dx), np.abs(dy)) * .75 + .25 * np.hypot(dx, dy); m = d < best; second = np.where(m, best, np.minimum(second, d)); idx = np.where(m, p * N + q, idx); best = np.where(m, d, best)
    e = (second - best) * 3.; s = smooth(.0015, .007, e); t = r.normal(0, 1, N * N)[idx]; c = hexc('b9b2a3') * (1 + .075 * t + .035 * a + .02 * b)[..., None]; c = c + (.4 * smooth(.6, 2.2, a + .5 * f))[..., None] * (hexc('857c6e') - c); c = hexc('6d6558') * (1 + .06 * b)[..., None] + s[..., None] * (c - hexc('6d6558') * (1 + .06 * b)[..., None])
    for _ in range(170): u, v, q = r.uniform(0, 1, 2).tolist() + [r.uniform(.003, .007)]; d = np.hypot((x - u + .5) % 1 - .5, ((y - v + .5) % 1 - .5) * r.uniform(.8, 1.3)); c *= (1 - .45 * smooth(q, q * .7, d))[..., None]
    save(c, 'pf_floor_c', 80); save(normal(.0016 * s + .0005 * t * s + .0002 * b, 3.), 'pf_floor_n', 60); save(np.stack([np.ones_like(s), np.clip(.58 - .22 * s + .07 * a, .25, .9), np.zeros_like(s)], -1), 'pf_floor_r', 70)
class Sheet:
    def __init__(s, n): s.n, s.im, s.x, s.y, s.row, s.at = n, Image.new('RGB', (n, n), (90, 90, 90)), 4, 4, 0, {}
    def put(s, name, im):
        w, h = im.size
        if s.x + w + 4 > s.n: s.x, s.y, s.row = 4, s.y + s.row + 8, 0
        assert s.y + h < s.n, f'sheet full at {name}'; big = Image.new('RGB', (w + 6, h + 6)); big.paste(im.resize((w + 6, h + 6)), (0, 0)); big.paste(im, (3, 3)); s.im.paste(big, (s.x - 3, s.y - 3)); s.at[name] = [round(q, 5) for q in (s.x / s.n, 1 - (s.y + h) / s.n, (s.x + w) / s.n, 1 - s.y / s.n)] + [round(w / h, 4)]; s.x += w + 8; s.row = max(s.row, h)
def text(d, xy, t, size, fill, anchor='mm', f='Arial Bold.ttf'): d.text(xy, t, font=font(size, f), fill=fill, anchor=anchor)
def plate(w, h, bg): im = Image.new('RGB', (w, h), bg); return im, ImageDraw.Draw(im)
def arrow(d, x, y, r, deg, fill):
    a = math.radians(deg); u, v = np.array((math.cos(a), -math.sin(a))), np.array((math.sin(a), math.cos(a))); p = np.array((x, y)); line = lambda a, b: d.line([tuple(p + r * (a[0] * u + a[1] * v)), tuple(p + r * (b[0] * u + b[1] * v))], fill, max(2, round(r * .30)))
    line((-1, 0), (.85, 0)); line((.95, 0), (.1, .75)); line((.95, 0), (.1, -.75))
def tube(d, x, y, w, bg, ink):
    """Underground, neutral: a train's front in a square. In place of the operator's M, which is a real logo."""
    q = lambda a, b, c, e: (x + a * w, y + b * w, x + c * w, y + e * w); d.rounded_rectangle(q(-.5, -.5, .5, .5), .1 * w, bg); d.rounded_rectangle(q(-.27, -.36, .27, .25), .13 * w, ink); d.rounded_rectangle(q(-.19, -.22, .19, .02), .04 * w, bg)
    for s in (-1, 1): d.ellipse(q(s * .16 - .045, .09, s * .16 + .045, .18), bg); d.line((x + s * .14 * w, y + .27 * w, x + s * .26 * w, y + .42 * w), ink, max(2, round(.06 * w)))
def worn(im, k=.05, seed=0): a = np.asarray(im, float) / 255; h, w = a.shape[:2]; n = fbm(max(256, 2 ** math.ceil(math.log2(max(h, w)))), 1.5, seed=seed)[:h, :w]; return Image.fromarray((np.clip(a * (1 + k * n[..., None]) + .02 * k * n[..., None], 0, 1) * 255).astype(np.uint8))
def signs():
    S = Sheet(2048); ink, blue, white = (24, 26, 28), (22, 74, 150), (232, 233, 230)
    im, d = plate(500, 88, (206, 203, 194)); text(d, (250, 42), 'Cais do Sodré', 56, ink, f='Arial.ttf'); S.put('name', worn(im, .04, 1))
    for i in range(1, 7):
        for side, deg in (('l', 225), ('r', 315)):
            im, d = plate(300, 104, white); x = 205 if side == 'l' else 95; d.rounded_rectangle((x - 42, 9, x + 42, 95), 9, white, ink, 4); text(d, (x, 27), 'Linha', 22, ink, f='Arial.ttf'); text(d, (x, 64), str(i), 58, ink); arrow(d, 62 if side == 'l' else 238, 52, 30, deg, blue); S.put(f'linha{i}{side}', worn(im, .03, i))
        im, d = plate(96, 96, (32, 34, 36)); text(d, (48, 48), str(i), 76, (236, 236, 230)); S.put(f'n{i}', worn(im, .03, 9 + i))
    im, d = plate(560, 104, white); arrow(d, 60, 52, 32, 180, blue); text(d, (118, 36), 'Saída', 40, ink, 'lm'); text(d, (118, 76), 'Exit', 28, ink, 'lm', 'Arial.ttf'); tube(d, 368, 52, 76, ink, white); d.rounded_rectangle((440, 14, 516, 90), 8, ink); d.polygon([(450, 60), (506, 60), (496, 76), (460, 76)], (240, 240, 240)); d.rectangle((464, 40, 492, 58), (240, 240, 240)); d.rectangle((474, 28, 482, 40), (240, 240, 240)); S.put('saida', worn(im, .03, 20))
    im, d = plate(260, 80, white); tube(d, 44, 40, 64, ink, white); text(d, (94, 28), 'Metro', 34, ink, 'lm'); text(d, (94, 60), 'Underground', 20, ink, 'lm', 'Arial.ttf'); S.put('metro', worn(im, .03, 21))
    for n, rows in (('board', [('17:20', 'CASCAIS', '3', 'TODAS'), ('17:32', 'OEIRAS', '4', 'TODAS'), ('17:40', 'CASCAIS', '2', 'SEMI-RAPIDO'), ('17:52', 'S.PEDRO', '5', 'TODAS')]), ('next3', [('17:20', 'CASCAIS', '', '')]), ('next2', [('17:40', 'CASCAIS', '', '')]), ('next4', [('17:32', 'OEIRAS', '', '')]), ('next5', [('17:52', 'S.PEDRO', '', '')]), ('next1', [('18:04', 'CASCAIS', '', '')]), ('next6', [('18:12', 'OEIRAS', '', '')])):
        big = len(rows) > 1; im, d = plate(760 if big else 520, 250 if big else 90, (12, 11, 11)); led = (255, 120, 34)
        for i, (a, b, c, e) in enumerate(rows):
            y = (76 + 48 * i) if big else 46; q = 36 if big else 48; [text(d, (x, y), t, q, led, 'lm', 'Courier New Bold.ttf') for x, t in zip((24, 170, 420, 480) if big else (24, 220, 420, 460), (a, b, c, e))]
        if big: d.rectangle((0, 0, 760, 40), (34, 36, 38)); text(d, (24, 20), 'Partidas   Departures', 24, (225, 225, 220), 'lm', 'Arial.ttf')
        g = np.asarray(im, float); m = np.ones(g.shape[:2]); m[::4] = .55; m[:, ::4] *= .55; lit = g.max(2) > 60; g = np.where((lit & (g[..., 2] < 60))[..., None], g * m[..., None], g); S.put(n, Image.fromarray(g.astype(np.uint8)))
    im, d = plate(300, 560, (176, 24, 34)); d.rectangle((18, 24, 222, 430), (18, 20, 24)); r = np.random.default_rng(4)
    for row in range(6):
        y = 34 + row * 65; d.rectangle((22, y + 52, 218, y + 57), (150, 152, 155))
        for c in range(6): q = tuple(int(v) for v in r.choice([(220, 60, 40), (236, 190, 50), (60, 130, 70), (50, 90, 170), (235, 235, 230), (240, 130, 40), (110, 60, 40)])); x = 28 + c * 32; d.rounded_rectangle((x, y + r.integers(4, 16), x + 24, y + 52), 5, q); d.rectangle((x + 4, y + 26, x + 20, y + 34), (245, 240, 230))
    d.rectangle((234, 70, 284, 180), (30, 32, 34)); d.rectangle((240, 80, 278, 104), (90, 190, 120)); [d.rectangle((240 + 14 * a, 116 + 14 * b, 250 + 14 * a, 126 + 14 * b), (190, 190, 190)) for a in range(3) for b in range(4)]; d.rectangle((40, 460, 210, 520), (22, 22, 24)); text(d, (150, 445), 'EMPURRE', 13, (240, 240, 240)); S.put('drinks', im)
    im, d = plate(300, 560, (168, 22, 32)); [(text(d, (150, y), t, 34, (244, 240, 236)), d.line((50, y + 32, 250, y + 32), (244, 240, 236), 3)) for y, t in ((200, 'BEBIDAS'), (290, 'SNACKS'), (380, 'DOCES'))]; d.ellipse((108, 50, 192, 134), outline=(244, 240, 236), width=7); arrow(d, 150, 92, 22, 90, (244, 240, 236)); S.put('drinks_side', im)
    im, d = plate(280, 520, (52, 128, 84)); d.rectangle((24, 40, 256, 330), (206, 208, 204)); d.rectangle((44, 62, 190, 190), (28, 60, 96)); text(d, (117, 100), 'Bilhetes', 28, (240, 244, 248)); text(d, (117, 140), 'Toque no ecrã', 17, (240, 244, 248), f='Arial.ttf'); d.rectangle((206, 70, 242, 130), (40, 42, 44)); [d.rectangle((208 + 12 * a, 74 + 13 * b, 217 + 12 * a, 84 + 13 * b), (210, 210, 208)) for a in range(3) for b in range(4)]; d.rectangle((60, 230, 180, 246), (25, 25, 25)); d.rectangle((60, 270, 220, 310), (60, 62, 64)); text(d, (140, 22), 'BILHETEIRA', 20, (245, 246, 242)); d.rectangle((60, 380, 220, 440), (24, 26, 26)); S.put('tickets', worn(im, .03, 30))
    for n, col in (('go', (40, 210, 90)), ('stop', (235, 40, 40))):
        im, d = plate(64, 64, (14, 14, 15)); arrow(d, 32, 32, 20, 270, col) if n == 'go' else [d.line(q, col, 8) for q in ((14, 14, 50, 50), (14, 50, 50, 14))]; S.put(n, im)
    for i in range(6):
        for l in 'ABCD': im, d = plate(40, 110, (178, 182, 184)); [text(d, (20, 20 + 34 * k), c, 32, ink) for k, c in enumerate(f'0{i + 1}{l}')]; S.put(f'mast{i}{l}', im)
    for n, a, b, t in (('poster1', (24, 92, 128), (240, 196, 84), ('Verão', 'na Linha', 'Lisboa a Cascais em 40 minutos')), ('poster2', (206, 92, 62), (250, 236, 214), ('Festa do', 'Tejo', '12 a 20 de junho, entrada livre')), ('poster3', (44, 74, 58), (226, 214, 180), ('Café da', 'Ribeira', 'torrado todos os dias'))):
        im, d = plate(270, 400, a); [d.ellipse((135 - q, 150 - q, 135 + q, 150 + q), outline=b, width=5) for q in range(20, 120, 18)] if n == 'poster1' else [d.polygon([(0, 210 + 24 * k), *[(x, 210 + 24 * k + 12 * math.sin(x / 26 + k)) for x in range(0, 271, 10)], (270, 400), (0, 400)], tuple(int(p + (q - p) * (.15 + .2 * k)) for p, q in zip(a, b))) for k in range(4)] if n == 'poster2' else [d.ellipse((135 - 70 + 8 * k, 110 + 30 * k, 135 + 70 - 8 * k, 150 + 30 * k), tuple(int(p + (q - p) * (.3 + .14 * k)) for p, q in zip(a, b))) for k in range(5)]
        text(d, (24, 292), t[0], 42, (250, 248, 240), 'lm', 'Georgia Bold.ttf'); text(d, (24, 336), t[1], 42, (250, 248, 240), 'lm', 'Georgia Bold.ttf'); text(d, (24, 374), t[2], 14, (250, 248, 240), 'lm', 'Arial.ttf'); S.put(n, im)
    im, d = plate(360, 90, white); d.rounded_rectangle((10, 10, 80, 80), 6, blue); d.polygon([(18, 52), (72, 52), (62, 68), (28, 68)], (255, 255, 255)); d.rectangle((34, 34, 58, 50), (255, 255, 255)); text(d, (96, 32), 'Terminal Fluvial', 30, ink, 'lm'); text(d, (96, 64), 'Ship Terminal', 22, ink, 'lm', 'Arial.ttf'); S.put('fluvial', worn(im, .03, 31))
    # the two side ways out (pf_exits.py; words from photos 28 and 38). Lines, their small second line, arrow
    def way(n, w, *q):
        im, d = plate(w, 100, white)
        for x, big, small, a in q:
            if a is not None: arrow(d, x if a else w - 44, 50, 28, a, blue); x += 46 * (a > 0)      # 0: to the right, at the right end
            text(d, (x, 34), big, 36, ink, 'lm'); text(d, (x, 74), small, 24, ink, 'lm', 'Arial.ttf')
        S.put(n, worn(im, .03, 40 + len(n)))
    way('ways', 1360, (44, 'Saída  Av. 24 de Julho', 'Exit  Avenue, market', 180), (560, 'Praça, Metro', 'Square, Underground', 90), (880, 'Saída  Terminal Fluvial', 'Exit  Ferry terminal', 0)); way('out_n', 560, (44, 'Saída  Av. 24 de Julho', 'Exit  Avenue, market', 90)); way('out_s', 560, (44, 'Saída  Terminal Fluvial', 'Exit  Ferry terminal', 90))
    way('in_n', 960, (44, 'Terminal Fluvial', 'Ferry terminal', 90), (440, 'Bilheteiras', 'Tickets', None), (680, 'Comboios', 'Trains', 0)); way('in_s', 960, (44, 'Comboios', 'Trains', 180), (330, 'Bilheteiras', 'Tickets', None), (580, 'Av. 24 de Julho', 'Avenue, market', 90))
    im, d = plate(220, 96, (16, 128, 72)); text(d, (110, 50), 'SAÍDA', 56, (244, 250, 244)); S.put('exitbox', im)
    a = np.asarray(S.im, float)[::-1] / 255; save(a, 'pf_signs_c', 90); (TEX / 'signs.json').write_text(json.dumps(S.at)); S.im.resize((1024, 1024)).save(TEX.parent / 'cache/signs.jpg')
def tags():
    """Four invented tags with an alpha channel, for the trench walls."""
    im = Image.new('RGBA', (2048, 512), (20, 20, 22, 0)); r = np.random.default_rng(12)
    for k in range(4):
        t = Image.new('L', (1024, 512), 0); d = ImageDraw.Draw(t); x = 90.
        for _ in range(int(r.integers(5, 8))):                                                          # letters that say nothing: loops and hooks of one broad stroke
            h, w = r.uniform(190, 300), r.uniform(80, 140); p = np.cumsum(np.r_[[[x, 256 + h / 2 * r.choice((-1, 1))]], r.uniform(-1, 1, (4, 2)) * (w * .8, h * .55)], 0); p[:, 1] = np.clip(p[:, 1], 80, 430); u = np.linspace(0, 1, 60)[:, None]; q = p
            c = sum(math.comb(4, i) * u ** i * (1 - u) ** (4 - i) * q[i] for i in range(5)); [d.ellipse((a - z, b - z, a + z, b + z), 235) for (a, b), z in zip(c, 13 + 5 * np.sin(np.linspace(0, 3, 60)))]; x += w * 1.05
        t = t.filter(ImageFilter.GaussianBlur(3)).resize((512, 256)); im.paste(Image.new('RGBA', (512, 256), [(18, 18, 22, 255), (24, 30, 74, 255), (112, 20, 26, 255), (190, 190, 188, 255)][k]), (k * 512, 128), t)
    im.save(TEX / 'pf_tags_c.webp', quality=80, method=6, exact=True)
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True); only = sys.argv[1:]
    for f in (grate, stud, floor, ballast, signs, tags):
        if not only or f.__name__ in only: f(); print('PAINTED', f.__name__)
