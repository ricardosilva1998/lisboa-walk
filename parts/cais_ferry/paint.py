# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the river terminal, all drawn here; adverts, shops and timetable invented. No Blender, about 1 min:
uv run -q --with numpy --with pillow python parts/cais_ferry/paint.py [name...]      -> tex/cf_*.webp, tex/signs.json {name: [u0, v0, u1, v1, width / height]}"""
import importlib.util, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('station_paint', HERE.parent / 'cais_platforms/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P); P.TEX = TEX      # the platforms' brushes
from PIL import Image, ImageDraw, ImageFilter
fbm, smooth, normal, grid, Sheet, text, plate, arrow, worn = P.fbm, P.smooth, P.normal, P.grid, P.Sheet, P.text, P.plate, P.arrow, P.worn
INK, BLUE, WHITE, RED, GREEN = (24, 26, 28), (32, 40, 118), (232, 233, 230), (188, 26, 30), (0, 116, 74)
def lin(a, name, q=84): a = np.clip(a, 0, 1); P.save(np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055), name, q)      # colours here are linear, as in the build
def grey(k, c=(1, 1, 1)): return k[..., None] * np.array(c)
def rough(k, name): P.save(np.stack([np.ones_like(k), np.clip(k, .05, 1), np.zeros_like(k)], -1), name, 70)
def crop(n, m, *a, **k): return fbm(m, *a, **k)[:n, :n]
def board():
    """Fair-faced concrete, 4.5 m: panels 1.125 x 2.25 m, dark joints, tie holes, cloudy cement skin, runs and air holes (photos 27, 40, 46)."""
    n = 2048; x, y = grid(n); r = np.random.default_rng(40); a, b, c = fbm(n, 1.7, seed=1), fbm(n, 1.0, 60, 2), fbm(n, 1.4, 5, 3)
    i, j = (x * 4).astype(int), (y * 2).astype(int); tone = r.normal(0, .035, (2, 4))[j, i]; dx, dy = np.abs((x * 4 + .5) % 1 - .5) / 4 * 4.5, np.abs((y * 2 + .5) % 1 - .5) / 2 * 4.5; joint = np.maximum(smooth(.007, .002, dx) * (.55 + .3 * c), smooth(.010, .003, dy))
    streak = fbm(n, 1.3, 3, 4); k = np.abs(np.fft.fftfreq(n)) * n; streak = np.fft.ifft(np.fft.fft(streak, axis=0) * np.exp(-(k / 5) ** 2)[:, None], axis=0).real; streak /= streak.std()
    v = .80 * (1 + tone + .055 * a + .045 * c + .030 * b + .045 * streak); ly = (y * 2) % 1; v *= 1 - .07 * smooth(.12, 0, ly) - .05 * smooth(.9, 1, ly)      # cement paste gathers at the joints
    v *= 1 - .52 * np.clip(joint, 0, 1); h = -.004 * joint + .0006 * a + .0002 * b
    for px in range(4):
        for py in range(2):
            for u, w in ((.28, .22), (.72, .22), (.28, .78), (.72, .78)): d = np.hypot((x - (px + u) / 4 + .5) % 1 - .5, (y - (py + w) / 2 + .5) % 1 - .5) * 4.5; hole = smooth(.016, .012, d); v *= 1 - .72 * hole - .10 * smooth(.05, .02, d); h -= .010 * hole
    for _ in range(420): u, w, q = r.uniform(0, 1), r.uniform(0, 1), r.uniform(.002, .007); s = max(3, int(q / 4.5 * n) + 2); X, Y = int(u * n), int(w * n); sx, sy = np.arange(X - s, X + s + 1) % n, np.arange(Y - s, Y + s + 1) % n; d = np.hypot(*np.meshgrid(np.arange(-s, s + 1), np.arange(-s, s + 1))) * 4.5 / n; q_ = smooth(q, q * .5, d); v[np.ix_(sy, sx)] *= 1 - .5 * q_; h[np.ix_(sy, sx)] -= .002 * q_
    hue = np.clip(.5 + .25 * c + .2 * streak, 0, 1)[..., None]; lin(grey(v) * (1 + hue * (np.array((1.035, 1., .945)) - 1) + (1 - hue) * (np.array((.985, 1., 1.015)) - 1)), 'cf_board_c', 80); P.save(normal(h, 4.5), 'cf_board_n', 66)
def floor():
    """Black floor slabs 2 x 1 m, 4 m, trodden to a dull shine, scuffs (photos 42, 46)."""
    n = 1024; x, y = grid(n); a, b, c = fbm(n, 1.6, seed=11), fbm(n, 1., 40, 12), fbm(n, 1.2, 8, 13); r = np.random.default_rng(14); i, j = (x * 2).astype(int), (y * 4).astype(int); d = np.minimum(np.abs((x * 2 + .5) % 1 - .5) * 2., np.abs((y * 4 + .5) % 1 - .5)); joint = smooth(.0045, .001, d); v = .112 * (1 + r.normal(0, .07, (4, 2))[j, i] + .10 * a + .09 * b + .08 * c); v += .040 * smooth(1.2, 2.8, a + .6 * c)
    im = Image.new('L', (n, n), 0); D = ImageDraw.Draw(im)
    for _ in range(90): u, w, q, l = r.uniform(0, n), r.uniform(0, n), r.uniform(0, math.tau), r.uniform(6, 60); D.line((u, w, u + l * math.cos(q), w + l * math.sin(q)), int(r.uniform(30, 110)), 1)
    s = np.asarray(im, float) / 255; v += .08 * s; v *= 1 - .24 * joint; lin(grey(v), 'cf_floor_c', 82); rough(.42 + .02 * a + .02 * c + .12 * s + .15 * joint, 'cf_floor_r'); P.save(normal(-.0006 * joint + .00010 * c, 4.), 'cf_floor_n', 70)
def clad():
    """Upright metal boards, 30 cm, a narrow dark groove, runs below the edge (photos 49, 152); 2.4 m."""
    n = 1024; x, y = grid(n); a, c = fbm(n, 1.6, seed=21), fbm(n, 1.2, 6, 22); k = (x * 8) % 1; g = smooth(.055, .035, np.minimum(k, 1 - k)); tone = np.random.default_rng(23).normal(0, .03, 8)[(x * 8).astype(int)]; lin(grey(.80 * (1 + tone + .035 * a + .03 * c) * (1 - .62 * g)), 'cf_clad_c', 80); P.save(normal(-.010 * g, 2.4), 'cf_clad_n', 70)
def yellow():
    """Yellow anti-slip paint on the deck, trodden through to grey, 2.4 m (photos 44, 150)."""
    n = 1024; x, y = grid(n); a, b, c = fbm(n, 1.5, seed=31), fbm(n, .5, 90, 32), fbm(n, 1.2, 9, 33); a = fbm(n, 1.0, 3, 34); bare = smooth(1.3, 2.3, .8 * a + .6 * c + .3 * b); col = np.array((.50, .35, .032)) * (1 + .08 * a + .10 * b)[..., None]; col += (.30 * smooth(.2, 1.7, -a + .5 * c))[..., None] * (np.array((.20, .15, .05)) - col); col += bare[..., None] * (grey(.17 * (1 + .1 * b)) - col); lin(col, 'cf_yellow_c', 82); P.save(normal(.0008 * b + .0005 * (1 - bare), 2.4), 'cf_yellow_n', 66)
def deck():
    """Grey painted steel plate with a sanded skin, worn and spotted with rust, 2.4 m."""
    n = 1024; x, y = grid(n); a, b, c = fbm(n, 1.6, seed=41), fbm(n, .6, 70, 42), fbm(n, 1.2, 8, 43); v = .80 * (1 + .06 * a + .05 * b + .05 * c); v *= 1 - .22 * smooth(.6, 2.2, a - .4 * c); col = grey(v); r = smooth(1.75, 2.6, c + .4 * b)[..., None] * .6; col += r * (np.array((.42, .24, .13)) - col); lin(col, 'cf_deck_c', 80); P.save(normal(.0005 * b, 2.4), 'cf_deck_n', 62)
def rust():
    """Old steel tube: dark paint gone, brown rust in patches and runs; 2 m."""
    n = 1024; x, y = grid(n); a, b, c = fbm(n, 1.5, seed=51), fbm(n, .9, 50, 52), fbm(n, 1.3, 6, 53); k = np.clip(.5 + .3 * a + .15 * c, 0, 1)[..., None]; col = np.array((.045, .042, .040)) * (1 - k) + np.array((.19, .098, .055)) * k; col *= (1 + .16 * b + .1 * c)[..., None]; col += (.35 * smooth(1.1, 2.2, c))[..., None] * (np.array((.33, .19, .11)) - col); lin(col, 'cf_rust_c', 80); P.save(normal(.0016 * b + .003 * a, 2.), 'cf_rust_n', 66)
def cells(n, N, seed, jit=.36, sx=1.):
    """Broken stones: nearest and second nearest of scattered points, tiling. -> distance to the joint, number of the stone"""
    r = np.random.default_rng(seed); x, y = grid(n); pt = (np.stack(np.meshgrid(np.arange(N), np.arange(N)), -1) + .5 + r.uniform(-jit, jit, (N, N, 2))) / N; f, g = fbm(n, 1.3, 6, seed + 1) * .004, fbm(n, 1.3, 6, seed + 2) * .004; X, Y = x + f, y + g; cx, cy = (X * N).astype(int), (Y * N).astype(int); d1, d2, k = np.full((n, n), 9.), np.full((n, n), 9.), np.zeros((n, n), int)
    for i in range(-2, 3):
        for j in range(-2, 3): q, p = (cx + i) % N, (cy + j) % N; dx, dy = (X - pt[p, q, 0] + .5) % 1 - .5, (Y - pt[p, q, 1] + .5) % 1 - .5; d = np.hypot(dx * sx, dy); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); k = np.where(m, p * N + q, k); d1 = np.where(m, d, d1)
    return d2 - d1, k, r, N * N
def pitch(name='cf_pitch', N=9, seed=61, base=(.26, .245, .20), gap=.022):
    """Rough blocks set in a slope with open joints (photos 49, 150); cf_rubble: smaller, tumbled, browner; 4 m."""
    n = 1024; e, k, r, m = cells(n, N, seed); a, b, c = fbm(n, 1.5, seed=seed + 3), fbm(n, .9, 40, seed + 4), fbm(n, 1.2, 12, seed + 5); s = smooth(0, gap, e); tone = (1 + r.normal(0, .17, m))[k]; hue = r.uniform(0, 1, m)[k][..., None]; col = np.array(base) * (.9 + .22 * hue * (np.array((1.15, 1., .8)))); col *= (tone * (1 + .12 * b + .13 * c + .06 * a))[..., None] * (.13 + .87 * s)[..., None]; lin(col, name + '_c', 80); tilt = r.normal(0, 1, (2, m)); x, y = grid(n); P.save(normal(.075 * np.sqrt(s) + .008 * b + .02 * c, 4.), name + '_n', 66)
def rubble(): pitch('cf_rubble', 16, 71, (.155, .138, .105), .020)
class Shelf(dict):
    """Keeps the pictures until all are there, then lays them on the sheet, tallest first."""
    def put(s, name, im): s[name] = im if name == 'board' else im.resize([round(q * .85) for q in im.size], Image.LANCZOS)
    def sheet(s, n): S = Sheet(n); [S.put(k, im) for k, im in sorted(s.items(), key=lambda q: -q[1].size[1])]; return S
def signs():
    S = Shelf(); thin = 'Arial.ttf'; A = 'Futura.ttc'; led = (70, 226, 120); grey_ = (190, 192, 194)
    im, d = plate(720, 404, (10, 11, 12)); d.rectangle((0, 0, 720, 20), (226, 74, 26)); d.rectangle((0, 20, 720, 74), (222, 226, 226)); text(d, (650, 40), '17:12', 32, (30, 80, 120), f=A); text(d, (650, 63), 'Ter, 21.06.2022', 12, (60, 80, 100), f=thin); d.rectangle((0, 74, 720, 98), (74, 76, 80)); [text(d, (x, 86), t, 15, (236, 236, 236), 'lm', A) for x, t in ((40, 'HORA'), (130, 'DESTINO'), (330, 'SALA'), (430, 'ESTADO'), (620, 'INFO'))]
    for i, (h, to, sala, st, info) in enumerate((('17:15', 'CACILHAS', '3', 'EMBARQUE', '34%'), ('17:25', 'SEIXAL', '1', 'PREVISTO', '-'), ('17:30', 'CACILHAS', '3', 'PREVISTO', '-'), ('17:40', 'MONTIJO', '2', 'PREVISTO', '-'), ('17:45', 'CACILHAS', '3', 'PREVISTO', '-'), ('17:55', 'SEIXAL', '1', 'PREVISTO', '-'), ('18:00', 'CACILHAS', '3', 'PREVISTO', '-'), ('18:10', 'MONTIJO', '2', 'PREVISTO', '-'), ('18:15', 'CACILHAS', '3', 'PREVISTO', '-'))):
        y = 116 + i * 32; c = led if st == 'EMBARQUE' else (238, 238, 236); d.rectangle((8, y - 12, 16, y + 12), {'C': (236, 176, 40), 'S': (44, 160, 196), 'M': (216, 40, 120)}[to[0]]); [text(d, (x, y), t, 22, c, 'lm', A) for x, t in ((28, h), (130, to), (344, sala), (430, st), (626, info))]; d.line((8, y + 15, 712, y + 15), (50, 52, 54), 1)
    S.put('board', im)
    for n, to, h, st in (('screen3', 'CACILHAS', '17:15', 'EMBARQUE'), ('sgate1', 'SEIXAL', '17:25', 'PREVISTO'), ('sgate2', 'MONTIJO', '17:40', 'PREVISTO')):
        im, d = plate(420, 236, (12, 13, 14)); d.rectangle((0, 0, 420, 14), (226, 74, 26)); d.rectangle((0, 14, 420, 46), (222, 226, 226)); text(d, (380, 30), '17:12', 20, (30, 80, 120), f=A); text(d, (210, 70), to, 30, (240, 240, 236), f=A); d.line((30, 92, 390, 92), (236, 196, 30), 3); text(d, (210, 134), h, 58, (240, 240, 236), f=A); d.rounded_rectangle((336, 104, 392, 164), 8, (0, 156, 104)); text(d, (364, 134), n[-1], 42, (255, 255, 255), f=A); d.rectangle((0, 196, 420, 236), (0, 156, 104) if st == 'EMBARQUE' else (70, 74, 78)); text(d, (210, 216), st, 24, (255, 255, 255), f=A); S.put(n, im)
    for n, t in (('gate1', 'Seixal'), ('gate2', 'Montijo'), ('gate3', 'Cacilhas')): im, d = plate(500, 145, BLUE); text(d, (130, 70), n[-1], 96, (244, 244, 246), f=A); d.line((210, 24, 210, 121), (244, 244, 246), 4); text(d, (244, 74), t, 58, (244, 244, 246), 'lm', A); S.put(n, worn(im, .02, 3))
    im, d = plate(200, 184, BLUE); text(d, (100, 90), '3', 150, (244, 244, 246), f=A); S.put('n3', worn(im, .02, 4))
    im, d = plate(400, 104, WHITE); d.rectangle((0, 0, 120, 104), BLUE); text(d, (60, 50), '3', 84, (244, 244, 246), f=A); text(d, (136, 34), 'Cais 3', 38, INK, 'lm'); text(d, (136, 76), 'Embarque  Boarding', 24, INK, 'lm', thin); S.put('dock3', worn(im, .05, 5))
    im, d = plate(620, 100, WHITE); arrow(d, 54, 50, 28, 90, BLUE); text(d, (104, 32), 'Embarque', 38, INK, 'lm'); text(d, (104, 72), 'Boarding   Cais 3', 26, INK, 'lm', thin); d.rounded_rectangle((520, 12, 596, 88), 6, BLUE); d.polygon([(530, 58), (586, 58), (576, 74), (540, 74)], (255, 255, 255)); d.rectangle((546, 40, 570, 56), (255, 255, 255)); S.put('boarding', worn(im, .03, 6))
    im, d = plate(720, 131, BLUE); arrow(d, 60, 64, 34, 90, (244, 244, 246)); text(d, (118, 42), 'Cacilhas', 48, (244, 244, 246), 'lm', A); text(d, (118, 94), 'Cais 3   Dock 3', 30, (214, 216, 236), 'lm', thin); d.line((440, 22, 440, 109), (214, 216, 236), 3); text(d, (580, 48), 'WC', 44, (244, 244, 246), f=A); text(d, (580, 96), 'Bilheteira  Tickets', 24, (214, 216, 236), f=thin); S.put('to3', worn(im, .02, 7))
    im, d = plate(720, 131, BLUE); arrow(d, 60, 64, 34, 90, (244, 244, 246)); text(d, (118, 42), 'Saída', 48, (244, 244, 246), 'lm', A); text(d, (118, 94), 'Exit', 30, (214, 216, 236), 'lm', thin); text(d, (430, 42), 'Comboio  Metro', 33, (244, 244, 246), 'lm', A); text(d, (440, 94), 'Train  Underground', 28, (214, 216, 236), 'lm', thin); S.put('way_out', worn(im, .02, 8))
    im, d = plate(300, 248, GREEN)
    d.polygon([(150 + 60 * math.sin(t) ** 3, 82 - 4 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, math.tau, 40)], WHITE); d.polygon([(160, 44), (132, 86), (150, 86), (140, 122), (170, 76), (152, 76)], GREEN); d.rectangle((232, 26, 244, 66), WHITE); d.rectangle((218, 40, 258, 52), WHITE); text(d, (150, 200), 'DAE', 74, WHITE); S.put('dae', worn(im, .02, 9))
    im, d = plate(420, 394, (150, 18, 26)); d.rectangle((5, 5, 414, 388), outline=(110, 12, 18), width=5); d.rounded_rectangle((330, 170, 370, 230), 6, (190, 190, 186)); d.rectangle((20, 20, 60, 90), (226, 226, 220)); d.rectangle((310, 24, 396, 100), (226, 226, 220)); text(d, (353, 62), 'BOCA DE\nINCÊNDIO', 14, RED); S.put('hose', worn(im, .05, 10))
    im, d = plate(170, 310, (206, 36, 26)); d.rectangle((26, 40, 144, 270), (92, 16, 14)); d.rounded_rectangle((56, 96, 114, 262), 14, (176, 20, 24)); d.rectangle((72, 70, 98, 98), (30, 30, 30)); text(d, (85, 160), 'S.I.', 34, WHITE); S.put('exting', worn(im, .05, 11))
    for n, dr in (('p_hose', lambda d: (d.rectangle((58, 20, 100, 100), WHITE), arrow(d, 32, 60, 18, 0, WHITE))), ('p_ext', lambda d: (d.rounded_rectangle((44, 36, 76, 104), 8, WHITE), d.rectangle((52, 18, 68, 34), WHITE)))): im, d = plate(120, 120, RED); dr(d); S.put(n, im)
    im, d = plate(300, 90, WHITE); [d.rounded_rectangle((14 + 70 * i, 18, 68 + 70 * i, 72), 4, c) for i, c in enumerate((GREEN, (30, 90, 160), RED, (230, 180, 30)))]; S.put('notice', worn(im, .03, 12))
    im, d = plate(200, 200, WHITE); d.ellipse((50, 14, 150, 114), outline=RED, width=12); d.line((66, 30, 134, 98), RED, 12); text(d, (100, 146), 'PROIBIDO FUMAR', 19, INK); text(d, (100, 174), 'NO SMOKING', 17, INK, f=thin); S.put('nosmoke', worn(im, .03, 13))
    im, d = plate(260, 104, RED); d.rectangle((10, 10, 94, 94), WHITE); d.line((24, 24, 80, 80), RED, 12); d.line((80, 24, 24, 80), RED, 12); text(d, (174, 34), 'NÃO PASSAR', 20, WHITE); text(d, (174, 68), 'NO ENTRY', 19, WHITE, f=thin); S.put('nopass', im)
    im, d = plate(300, 300, WHITE); d.rectangle((0, 0, 300, 50), (232, 176, 24)); text(d, (150, 26), 'ATENÇÃO', 32, INK); [text(d, (150, 88 + 38 * i), t, 23, INK, f=thin) for i, t in enumerate(('Piso escorregadio', 'Slippery surface', 'Aguarde a saída', 'dos passageiros', 'Let passengers off first'))]; S.put('notice2', worn(im, .06, 14))
    im, d = plate(200, 150, WHITE); text(d, (100, 50), 'INCÊNDIO', 32, RED); text(d, (100, 98), 'FIRE HOSE', 26, RED, f=thin); S.put('fire', worn(im, .05, 15))
    im, d = plate(400, 160, (0, 140, 88)); d.ellipse((92, 22, 116, 46), WHITE); d.line((104, 48, 92, 92), WHITE, 16); d.line((92, 92, 124, 116), WHITE, 11); d.line((92, 92, 68, 128), WHITE, 11); d.line((104, 56, 136, 74), WHITE, 9); d.line((104, 56, 74, 70), WHITE, 9); arrow(d, 210, 80, 34, 180, WHITE); d.rectangle((300, 24, 366, 136), WHITE); S.put('exit', im)
    im, d = plate(230, 800, (24, 84, 176)); d.rectangle((0, 0, 230, 120), (240, 242, 244)); text(d, (115, 36), 'VALIDE', 34, (24, 84, 176)); text(d, (115, 82), 'E AVANCE', 30, (24, 84, 176)); d.rectangle((22, 140, 208, 690), (240, 242, 244))
    for i, t in enumerate(('ENCOSTE', 'ESPERE', 'PASSE')): y = 230 + 178 * i; d.ellipse((115 - 46, y - 62, 115 + 46, y + 30), (0, 156, 84) if i == 1 else (24, 84, 176)); text(d, (115, y - 16), str(i + 1), 58, WHITE); text(d, (115, y + 56), t, 28, INK)
    d.rectangle((0, 712, 230, 800), (200, 34, 40)); text(d, (115, 756), 'OBRIGADO', 28, WHITE); S.put('gatestick', worn(im, .03, 16))
    im, d = plate(150, 290, (8, 9, 10)); d.rounded_rectangle((12, 20, 138, 180), 8, (18, 22, 20)); text(d, (75, 60), '17:12', 40, (226, 220, 60)); d.ellipse((50, 90, 100, 140), outline=(80, 220, 110), width=7); text(d, (75, 162), 'VALIDE AQUI', 15, (226, 220, 60)); [d.arc((75 - q, 226 - q, 75 + q, 226 + q), 200, 340, (230, 232, 230), 5) for q in (12, 24, 36)]; S.put('reader', im)
    for n, bg, fg, a, b_, c in (('info', (24, 90, 170), (250, 250, 248), 'Traga a bicicleta', 'viaja consigo, sem custo', (236, 74, 60)), ('info2', (206, 50, 44), (250, 250, 248), 'Bilhete no telemóvel', 'compre antes de chegar ao cais', (30, 96, 180))):
        im, d = plate(480, 270, bg); d.rectangle((0, 0, 480, 26), (226, 74, 26)); d.ellipse((330, 90, 520, 280), c); d.ellipse((370, 130, 480, 240), bg); text(d, (28, 116), a, 38, fg, 'lm', A); text(d, (28, 160), b_, 21, fg, 'lm', thin); d.rectangle((28, 208, 170, 240), fg); text(d, (99, 224), 'saber mais', 19, bg); S.put(n, im)
    im, d = plate(300, 420, WHITE); d.rectangle((0, 0, 300, 54), BLUE); text(d, (150, 28), 'Horários  Timetable', 24, WHITE, f=A)
    for i in range(16): text(d, (22, 80 + 21 * i), f'{6 + i:02d}', 16, INK, 'lm'); [text(d, (70 + 44 * j, 80 + 21 * i), f'{m:02d}', 14, INK, 'lm', thin) for j, m in enumerate((0, 10, 20, 35, 50) if i in (1, 2, 3, 11, 12) else (0, 20, 40))]; d.line((14, 90 + 21 * i, 286, 90 + 21 * i), (190, 192, 192), 1)
    S.put('timetable', im)
    im, d = plate(330, 780, (0, 92, 108)); d.rectangle((24, 40, 306, 110), (232, 236, 234)); text(d, (165, 74), 'BILHETES', 44, (0, 92, 108)); d.rectangle((40, 140, 290, 320), (18, 40, 70)); text(d, (165, 184), 'Toque para começar', 22, WHITE, f=thin); [d.rounded_rectangle((60 + 78 * i, 220, 124 + 78 * i, 290), 6, c) for i, c in enumerate(((236, 176, 40), (44, 160, 196), (216, 40, 120)))]; d.rectangle((40, 350, 150, 470), (40, 44, 46)); [d.rectangle((52 + 32 * a, 362 + 26 * b, 76 + 32 * a, 382 + 26 * b), (206, 208, 206)) for a in range(3) for b in range(4)]; d.rectangle((180, 360, 290, 372), (14, 14, 14)); d.rectangle((180, 400, 290, 440), (120, 124, 124)); d.rectangle((60, 540, 270, 650), (22, 24, 24)); S.put('vending', worn(im, .03, 17))
    im, d = plate(600, 96, WHITE); text(d, (300, 46), 'BILHETES   TICKETS', 48, (0, 92, 108), f=A); S.put('s_tickets', worn(im, .02, 18))
    im, d = plate(300, 300, (6, 10, 8)); [d.rectangle(q, (30, 230, 110)) for q in ((108, 12, 192, 288), (12, 108, 288, 192))]; [d.rectangle(q, (8, 40, 20)) for q in ((126, 30, 174, 270), (30, 126, 270, 174))]; [d.rectangle(q, (30, 230, 110)) for q in ((140, 44, 160, 256), (44, 140, 256, 160))]; S.put('cross', im)
    for n, a, b_, t in (('poster1', (24, 92, 128), (240, 196, 84), ('O Tejo', 'de noite', 'passeios às sextas, 21h00')), ('poster2', (206, 92, 62), (250, 236, 214), ('Mercado', 'da Margem', 'todos os sábados, das 9h às 13h')), ('poster3', (44, 74, 58), (226, 214, 180), ('Ler no', 'barco', 'troca de livros na sala 3'))):
        im, d = plate(300, 450, a); [d.polygon([(0, 190 + 30 * k), *[(x, 190 + 30 * k + (10 + 3 * k) * math.sin(x / 34 + k * 1.4)) for x in range(0, 301, 10)], (300, 450), (0, 450)], tuple(int(p + (q - p) * (.10 + .16 * k)) for p, q in zip(a, b_))) for k in range(4)]; d.ellipse((180, 40, 260, 120), b_); text(d, (26, 340), t[0], 46, (30, 30, 34), 'lm', 'Georgia Bold.ttf'); text(d, (26, 388), t[1], 46, (30, 30, 34), 'lm', 'Georgia Bold.ttf'); text(d, (26, 428), t[2], 15, (30, 30, 34), 'lm', thin); S.put(n, im)
    S = S.sheet(2048); P.save(np.asarray(S.im, float)[::-1] / 255, 'cf_signs_c', 90); return S.at
def decal():
    """See-through marks: worn yellow line, dots on the door glass."""
    im = Image.new('RGBA', (1024, 256), (0, 0, 0, 0)); a = fbm(1024, 1.0, 12, 81)[:128]; al = np.clip(1.15 - .8 * smooth(.4, 1.6, a), 0, 1); al[:14] = al[-14:] = 0; im.paste(Image.fromarray(np.dstack([np.full((128, 1024), v, np.uint8) for v in (206, 186, 38)] + [(al * 255).astype(np.uint8)]), 'RGBA'), (0, 0)); d = ImageDraw.Draw(im); [d.ellipse((8 + 32 * i, 176, 24 + 32 * i, 192), (240, 240, 236, 210)) for i in range(32)]; [d.ellipse((8 + 32 * i, 216, 24 + 32 * i, 232), (240, 240, 236, 210)) for i in range(32)]
    im.save(TEX / 'cf_decal_c.webp', quality=85, method=6, exact=True); return dict(yline=[0, .5, 1, 1, 20.], dots=[0, .02, 1, .36, 10.])
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True); only = sys.argv[1:]; at = json.loads(f.read_text()) if (f := TEX / 'signs.json').exists() else {}
    for g in (board, floor, clad, yellow, deck, rust, pitch, rubble, signs, decal):
        if not only or g.__name__ in only: r = g(); at.update(r or {}); print('PAINTED', g.__name__, flush=True)
    f.write_text(json.dumps(at))
