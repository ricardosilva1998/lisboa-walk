# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the old entrance hall (pf_vest.py), all drawn here from looking at photos 154, 155, 466. No Blender:
uv run -q --with numpy --with pillow python parts/cais_platforms/paint_vest.py      -> tex/pv_*.webp, tex/pv_sheets.json {sheet: {name: [u0, v0, u1, v1]}}
pv_orn: strips that repeat along u (4.32 m = the whole width) over some single pictures; pv_win: everything that shines (glass, shops); pv_marble, pv_field, pv_border: stone."""
import json, math, sys
from paint import TEX, Image, ImageDraw, ImageFilter, fbm, font, grid, hexc, normal, np, save, smooth
TILE, N = 4.32, 2048; PX = N / TILE                                                                      # metres and pixels of a strip
def mix(c, col, k): return c + np.asarray(k)[..., None] * (np.asarray(col, float) - c)
def flat(h, w, col): return np.ones((h, w, 3)) * hexc(col)
def line(d, w, e=1.2 / PX): return smooth(w / 2 + e, w / 2 - e, np.abs(d))                                # 1 within w / 2 of d = 0
def dirt(h, w, seed, beta=1.6, lo=0): n = max(256, 2 ** math.ceil(math.log2(max(h, w)))); return fbm(n, beta, lo, seed)[:h, :w]
INK, BLUE, OCHRE, CREAM, GREEN, SAGE, NAVY = '17181a', '3f6a97', 'c1a072', 'd3c9b4', '1f7a5c', '8c9c8c', '26344f'
def strip(h, f):
    """f(x, y, colour) in metres, y from the lower edge, painted twice as fine."""
    k = 2; H = round(h * PX); y, x = (np.mgrid[0:H * k, 0:N * k] + .5) / PX / k; c, z = f(x, y); return c.reshape(H, k, N, k, 3).mean((1, 3)), z.reshape(H, k, N, k).mean((1, 3))
def waves(x, y, c, z0, z1):
    """Dark blue wavy line on grey green between fine lines: round the coffers and inside the green band."""
    m = (z0 + z1) / 2; h = z1 - z0; p = TILE / 20; w = m + h * .17 * np.sin(x / p * math.tau); on = (y > z0) & (y < z1); c = mix(c, hexc('9c9a86'), on); c = mix(c, hexc('6f8a7c'), on & (y > w)); c = mix(c, hexc(INK), line(y - w, h * .36) * on); c = mix(c, hexc('3c5478'), line(y - w, h * .24) * on); [c := mix(c, hexc(k), line(y - e, .010)) for e, k in ((z0 + .006, INK), (z1 - .006, 'c9b98f'))]; return c
def frieze(x, y):
    """Edge of the vault from the wall inwards: lines, four rows of fish scales, lines, green band, wavy line."""
    c = np.ones((*x.shape, 3)) * hexc(OCHRE); c = mix(c, hexc(CREAM), y < .062); [c := mix(c, hexc('2f8a62'), line(y - e, .012)) for e in (.014, .044)]; c = mix(c, hexc(INK), line(y - .064, .005)); p = TILE / 13; r = p * .58; y0, y1, dy = .066, .575, .146
    for row in range(-2, 4):                                                                             # each row hangs over the one below it, round edge towards the wall; small dark ones between them
        for small in (1, 0):
            q_, sh = (r * .40, .5) if small else (r, 0); cy = y0 + .030 + r + row * dy - (.02 if small else 0); o = (.5 * (row % 2) + sh) % 1; dx = x - (np.floor(x / p - o + .5) + o) * p; d = np.hypot(dx, y - cy) if not small else np.hypot(dx, y - (cy - r * .55)); top = cy if not small else cy - r * .55; on = (((d < q_) & (y < top)) | ((np.abs(dx) < q_) & (y >= top) & (y < top + dy))) & (y > y0) & (y < y1); d = np.where(y < top, d, np.abs(dx)); och = row % 2 == 0
            q = hexc((GREEN if och else INK) if small else OCHRE if och else '35507f') * np.ones_like(c)
            if och and not small: a = np.arctan2(dx, cy - y); q = mix(q, hexc('8a6433'), np.maximum(line(np.abs((a / .30) % 1 - .5) * .30 * np.maximum(d, .02), .005), line(d - r * .80, .005)) * (d < r * .81)); q = mix(q, hexc('8a6433'), d < r * .34)
            q = mix(q, hexc('ddd0ae'), smooth(q_ - .019, q_ - .015, d)); q = mix(q, hexc(INK), smooth(q_ - .008, q_ - .005, d)); c = np.where(on[..., None], q, c)
    for e, w, k in ((y1, .008, INK), (y1 + .012, .012, CREAM), (.612, .010, INK)): c = mix(c, hexc(k), line(y - e, w))
    c = mix(c, hexc(GREEN), (y > .617) & (y < .795)); c = mix(c, hexc(INK), line(y - .798, .008)); return waves(x, y, c, .805, .95), 0 * x
def coffer(x, y): return waves(x, y, np.ones((*x.shape, 3)) * hexc(CREAM), 0, .15), 0 * x
def teeth(x, y):
    """Dark blue triangles on ochre over the window."""
    c = np.ones((*x.shape, 3)) * hexc(CREAM); c = mix(c, hexc(OCHRE), (y > .035) & (y < .135)); p = TILE / 36; t = np.abs((x / p) % 1 - .5) * 2; h = .042 + .085 * (1 - t); c = mix(c, hexc(INK), (y > .035) & (y < h + .012) & (y < .135)); c = mix(c, hexc('ddd0ae'), (y > .038) & (y < h + .004)); c = mix(c, hexc(NAVY), (y > .044) & (y < h - .008)); [c := mix(c, hexc(k), line(y - e, w)) for e, w, k in ((.035, .007, INK), (.138, .007, INK), (.155, .012, '2f8a62'), (.015, .012, '2f8a62'))]; return c, 0 * x
def herring(x, y):
    """White relief on the balcony: a big zigzag, its triangles filled with strokes along one side or the other."""
    H = .34; p = TILE / 8; u = (x / p) % 1; t = np.abs(u - .5) * 2; up = y / H < 1 - t; s = H / (p / 2); a = np.where(up, y - s * x, y + s * x) / math.hypot(1, s); g = .038; e = np.abs((a / g) % 1 - .5) * g; edge = np.abs(y / H - (1 - t)) * H / math.hypot(1, s); z = smooth(.002, .009, e) * smooth(.002, .010, edge) * smooth(0, .012, y) * smooth(0, .012, H - y)
    c = np.ones((*x.shape, 3)) * hexc('dedbd6'); return c * (.80 + .20 * z + .03 * np.where(up, 1, -1) * z)[..., None], z * .011
def dentil(x, y): z = smooth(.004, .009, np.abs((x / .06) % 1 - .5) * .06) * smooth(.01, .02, y) * smooth(.01, .02, .10 - y); return np.ones((*x.shape, 3)) * hexc('d9d5ce') * (.76 + .24 * z)[..., None], z * .012
def flute(x, y):
    """Scalloped plaster edge of the coffers."""
    p = TILE / 48; w = np.abs(np.sin(x / p * math.pi)); return np.ones((*x.shape, 3)) * hexc('e6e4de') * ((.70 + .30 * w ** .6) * (1 - .15 * y / .22))[..., None], w * .016
STRIPS = dict(frieze=(.95, frieze), coffer=(.15, coffer), teeth=(.17, teeth), herring=(.34, herring), dentil=(.10, dentil), flute=(.22, flute))
class Sheet:
    def __init__(s, n, back): s.n, s.c, s.at, s.x, s.y, s.row = n, np.ones((n, n, 3)) * hexc(back), {}, 6, 6, 0
    def put(s, name, a, up=True):
        """a: rows from the bottom up (up) or as drawn with PIL. 6 pixels of its own edge around it."""
        a = np.asarray(a, float); a = a if up else a[::-1] / 255; h, w = a.shape[:2]
        if s.x + w + 6 > s.n: s.x, s.y, s.row = 6, s.y + s.row + 12, 0
        assert s.y + h + 6 <= s.n, f'sheet full at {name}'; s.c[s.y - 6:s.y + h + 6, s.x - 6:s.x + w + 6] = np.pad(a, ((6, 6), (6, 6), (0, 0)), 'edge'); s.at[name] = [round(q / s.n, 6) for q in (s.x, s.y, s.x + w, s.y + h)]; s.x += w + 12; s.row = max(s.row, h)
def fan():
    """Rays from the lower right corner: spandrel beside the window, 1.25 x .72 m."""
    h, w = 288, 500; y, x = np.mgrid[0:h, 0:w] / 400; x = 1.25 - x; d, a = np.hypot(x, y), np.arctan2(y, x); k = np.floor(a / (math.pi / 2) * 11 + .5).astype(int); c = np.where((k % 2 == 0)[..., None], hexc(BLUE), hexc(OCHRE)); b = np.abs((a / (math.pi / 2) * 11 + .5) % 1 - .5) * 2; c = mix(c, hexc(INK), smooth(.86, .93, b)); [c := mix(c, hexc(q), smooth(r + .004, r - .004, d)) for r, q in ((.20, INK), (.19, GREEN), (.12, INK), (.11, '7fb59a'))]; return c
def clock():
    n = 1024; im = Image.new('RGB', (n, n), (232, 233, 228)); d = ImageDraw.Draw(im); m = n / 2; ink = (18, 18, 20); P = lambda a, r: (m + r * m * math.sin(a), m - r * m * math.cos(a))
    for i in range(60): a = i * math.tau / 60; d.line([P(a, .93), P(a, .86 if i % 5 == 0 else .895)], ink, 16 if i % 5 == 0 else 7)
    for i in range(1, 13): d.text(P(i * math.tau / 12, .70), str(i), font=font(112, 'Arial Bold.ttf'), fill=ink, anchor='mm')
    for a, r, w in ((math.tau * (5 + 20 / 60) / 12, .50, 34), (math.tau * 20 / 60, .80, 24)):            # 17:20
        u = np.array((math.sin(a), -math.cos(a))); v = np.array((-u[1], u[0])); d.polygon([tuple(m + m * (u * p) + v * q) for p, q in ((-.16, -w / 2), (-.16, w / 2), (r, w / 3), (r, -w / 3))], ink)
    d.ellipse((m - 26, m - 26, m + 26, m + 26), ink); d.line([P(3.9, -.18), P(3.9, .78)], (176, 24, 28), 8); d.ellipse([q - 24 if i < 2 else q + 24 for i, q in enumerate(P(3.9, .60) * 2)], (176, 24, 28)); return im.resize((512, 512), 3)
def notice(a, b):
    im = Image.new('RGB', (320, 200), (178, 32, 38)); d = ImageDraw.Draw(im); w = (240, 236, 230); d.rectangle((6, 6, 313, 193), outline=w, width=3); d.ellipse((22, 50, 122, 150), outline=w, width=9); d.line((38, 66, 106, 134), w, 9); d.line((106, 66, 38, 134), w, 9)
    for i, t in enumerate((a, b)): [d.text((138, 48 + 62 * i + 24 * j), q, font=font(22 - 4 * i, 'Arial Bold.ttf' if not i else 'Arial.ttf'), fill=w, anchor='lm') for j, q in enumerate(t.split('/'))]
    return im
def ornaments():
    S = Sheet(N, 'd3c9b4'); H = np.zeros((N, N)); y = 6
    for i, (name, (h, f)) in enumerate(STRIPS.items()):
        c, z = strip(h, f); k = len(c); g = dirt(k, N, 50 + i, 1.4); c = c * (1 + .035 * g)[..., None]; S.c[y - 6:y + k + 6] = np.pad(c, ((6, 6), (0, 0), (0, 0)), 'edge'); H[y - 6:y + k + 6] = np.pad(z, ((6, 6), (0, 0)), 'edge'); S.at[name] = [0, round(y / N, 6), 1, round((y + k) / N, 6)]; y += k + 12
    S.y = y; S.put('fan', fan()); S.put('no', notice('NÃO/FUMAR', 'No smoking'), False); S.put('keep', notice('MANTENHA/LIVRE', 'Keep clear'), False)
    save(S.c, 'pv_orn_c', 82); n = normal(H, TILE).reshape(1024, 2, 1024, 2, 3).mean((1, 3)); save(n, 'pv_orn_n', 60); return S.at
# ---- what shines ------------------------------------------------------------------------------------------------------
def white(h, w, seed, lo=.90):
    """Pale pane: daylight behind frosted glass, dust along its lower edge."""
    a, b = dirt(h, w, seed, 1.7), dirt(h, w, seed + 1, 1., 12); y = np.linspace(0, 1, h)[:, None]; return hexc('dfe1e4') * (lo + .10 * y + .022 * a + .014 * b)[..., None]
def cell(seed, w=.608, h=.905, px=460):
    """One field of the upper grid: half the black bar, yellow strip, thin lead, pane."""
    H, W = round(h * px), round(w * px); y, x = (np.mgrid[0:H, 0:W] + .5) / px; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); c = white(H, W, seed); g = dirt(H, W, seed + 7, 1.2); t = 1.4 / px
    c = mix(c, hexc(INK), smooth(.090 + t, .090 - t, e)); yel = hexc('bf7d0a') * (1 + .06 * g)[..., None]; c = c + smooth(.078 + t, .078 - t, e)[..., None] * (yel - c); c = mix(c, hexc(INK), smooth(.018 + t, .018 - t, e)); q = np.minimum(np.abs(x - .084), np.abs(w - x - .084)); r = np.minimum(np.abs(y - .084), np.abs(h - y - .084)); return mix(c, hexc(INK), np.maximum(line(q, .012, t), line(r, .012, t)))          # the leads run on to the bars
def wavy(px=460):
    """White band under the grid: one big wave in each field, arcs in its bays."""
    w, h = .608, .32; H, W = round(h * px), round(w * px); y, x = (np.mgrid[0:H, 0:W] + .5) / px; c = white(H, W, 31, .96); t = 1.4 / px; s = h / 2 + h * .20 * np.cos(x / w * math.tau * 2); k = np.zeros((H, W)); sl = np.sqrt(1 + (h * .20 * math.tau * 2 / w * np.sin(x / w * math.tau * 2)) ** 2)
    for d in (-.028, .028): k = np.maximum(k, line((y - s - d * sl) / sl, .014, t))
    for i in range(5): cx = i * w / 4; up = i % 2; d = np.hypot((x - cx) * 1.0, (y - (h if not up else 0)) * 1.0); k = np.maximum(k, line(d - .052, .013, t))
    return mix(c, hexc(INK), k)
def blue(px=460):
    """One link of the chain between the uprights: white fan over a blue hourglass, yellow strips beside it."""
    w, h = .57, .39; H, W = round(h * px), round(w * px); y, x = (np.mgrid[0:H, 0:W] + .5) / px; x = np.abs(x - w / 2); g = dirt(H, W, 41, 1.2); t = 1.4 / px; c = hexc('4f93cf') * np.ones((H, W, 3)) * (1 + .06 * g)[..., None]
    c = mix(c, hexc(INK), np.ones((H, W))); R_ = .216
    for Y in (y, y + h):                                                                                 # this link and the one below, whose blue reaches up beside our fan
        el = np.hypot((.19 - x) / .150, np.maximum(.49 - Y, 0) / .36); f = np.hypot(x, Y - (h + .02 + R_)); c = mix(c, hexc('3a7cc4') * (1 + .05 * g)[..., None], smooth(1.02, .98, el) * smooth(R_ + .018, R_ + .022, f) * (Y > .12) * (Y < h + .14))
    f = np.hypot(x, y - .02 - R_); el = np.hypot((.19 - x) / .150, np.maximum(.49 - y, 0) / .36); top = .19 - .014 * np.cos(np.minimum(x / .055, 1) * math.pi); on = smooth(R_ + .002, R_ - .002, f) * smooth(1.10, 1.14, el) * smooth(top + .003, top - .003, y); c = c + on[..., None] * (white(H, W, 43, .97) - c)
    c = mix(c, hexc(INK), line(x - .200, .020, t)); c = np.where((x > .210)[..., None], hexc('bf7d0a') * (1 + .05 * g)[..., None], c); return mix(c, hexc(INK), np.maximum(x > .272, line(y - .10, .012, t) * (x > .21)))
def grate(px=460): w, h = .57, .32; H, W = round(h * px), round(w * px); y, x = (np.mgrid[0:H, 0:W] + .5) / px; return mix(white(H, W, 44, .96), hexc(INK), line(((x / w * 8) % 1 - .5) * w / 8, .026, 1.4 / px) * (y > .035) * (y < h - .035))
def vault(seed, broken=False):
    """Dark skylight pane, half a metre: brown dust, paler iron bars; broken: a hole with daylight."""
    n = 168; x, y = grid(n); a, b = dirt(n, n, seed, 1.6), dirt(n, n, seed + 1, 1., 10); c = hexc('211c18') * (1 + .16 * a + .10 * b)[..., None]
    if broken: r = np.hypot(x - .52, y - .45) + .07 * a; c = mix(c, hexc('b9c6d3'), smooth(.37, .345, r)); c = mix(c, hexc('6c7378'), .6 * smooth(.42, .37, r) * smooth(.34, .37, r))
    e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); c = mix(c, hexc('4a4138'), smooth(.030, .018, e)); return mix(c, hexc('40382f'), .7 * line(x - .16, .022, .006))
def chequer(seed):
    n = 256; x, y = grid(n); r = np.random.default_rng(seed); i, j = (x * 4).astype(int), (y * 4).astype(int); w = (i + j) % 2; v = r.uniform(.42, 1., (4, 4))[j, i]; b = dirt(n, n, seed + 60, 1.4); c = np.where((w == 1)[..., None], hexc('c9cdd0') * (v * (1 + .05 * b))[..., None], hexc('121314')); e = np.minimum(np.abs((x * 4) % 1 - .5), 1), np.abs((y * 4) % 1 - .5); return mix(c, hexc('1c1916'), smooth(.455, .475, np.maximum(*e)))
def shop(k):
    """Softly lit room behind a shop door, 2.3 x 4 m, invented: books, flowers, souvenirs, a kiosk."""
    W, H = 440, 768; r = np.random.default_rng(70 + k); base = ((92, 74, 54), (70, 78, 62), (96, 82, 66), (74, 66, 60))[k]; im = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(im); q = H / 4
    pal = [((150, 60, 44), (190, 160, 96), (56, 84, 110), (200, 192, 172), (70, 100, 70)), ((190, 70, 90), (220, 180, 80), (92, 132, 74), (70, 110, 60), (214, 206, 206)), ((60, 104, 150), (222, 214, 196), (196, 150, 70), (170, 66, 50), (96, 150, 160)), ((190, 160, 60), (170, 56, 50), (200, 200, 196), (60, 96, 80), (110, 80, 60))][k]
    for s in range(6):
        y = int(H - q * (.35 + .42 * s)); d.rectangle((14, y, W - 14, y + 7), tuple(int(c * .55) for c in base)); d.rectangle((14, y - 72, W - 14, y - 66), tuple(int(c * .8) for c in base)); x = 22
        while x < W - 40:
            w, h = (int(r.integers(6, 14)), int(r.integers(38, 58))) if k == 0 else (int(r.integers(16, 38)), int(r.integers(18, 56))); f = r.uniform(.55, 1.05); c = tuple(int(v * f) for v in pal[int(r.integers(5))]); (d.ellipse if k == 1 or (k == 2 and r.random() < .3) else d.rectangle)((x, y - h, x + w, y - 1), c); x += w + int(r.integers(1, 9))
    y = int(H - q * 3.05); d.rectangle((0, 0, W, y), tuple(int(c * 1.25) for c in base)); [d.ellipse((x - 26, 36, x + 26, 60), (255, 236, 196)) for x in (90, 220, 350)]
    d.rectangle((60, y - 74, W - 60, y - 14), ((34, 52, 44), (60, 30, 44), (26, 44, 66), (70, 28, 24))[k]); d.text((W / 2, y - 44), ('Livraria do Cais', 'Flores Aurora', 'Lembranças Tejo', 'Quiosque Vapor')[k], font=font(36, 'Georgia Bold.ttf'), fill=(236, 222, 190), anchor='mm')
    d.rectangle((0, int(H - q * .9), int(W * .55), H), tuple(int(c * .62) for c in base)); d.rectangle((0, int(H - q * .93), int(W * .57), int(H - q * .88)), tuple(int(c * 1.3) for c in base)); im = im.filter(ImageFilter.GaussianBlur(1.6)); a = np.asarray(im, float) / 255; y, x = np.mgrid[0:H, 0:W] / H; return a * (.95 - .45 * smooth(.35, 1., y) - .25 * smooth(.2, .32, np.abs(x - W / H / 2)))[..., None] * 230
def shining():
    S = Sheet(N, '1a1a1c')
    for k in range(4): S.put(f'shop{k}', shop(k), False)
    for k in range(3): S.put(f'low{k}', white(440, 256, 80 + 3 * k, .84))
    for k in range(4): S.put(f'cell{k}', cell(100 + 11 * k))
    S.put('wave', wavy()); S.put('blue', blue()); S.put('grate', grate()); [S.put(f'cheq{k}', chequer(k)) for k in range(2)]; [S.put(f'dark{k}', vault(120 + 5 * k)) for k in range(4)]; [S.put(f'hole{k}', vault(150 + 5 * k, True)) for k in range(2)]; S.put('clock', np.asarray(clock(), float) * .82, False)
    save(S.c, 'pv_win_c', 86); return S.at
# ---- stone ------------------------------------------------------------------------------------------------------------
def marble():
    """Pale rosy limestone, 1.4 m, without joints; the same in pink for the dado."""
    n = 1024; a, b, f, g = fbm(n, 1.4, 4, 1), fbm(n, 1.0, 22, 2), fbm(n, .7, 80, 3), fbm(n, 1.5, 8, 4); c = hexc('e9ded5') * (1 + .018 * a + .030 * b + .022 * f)[..., None]; c = mix(c, hexc('cfae9f'), .40 * smooth(.3, 2., b + .3 * a)); c = mix(c, hexc('f7f1ea'), .5 * smooth(.6, 2.2, g - .6 * b)); v = np.abs(fbm(n, 1.4, 5, 5) + .15 * b); c = mix(c, hexc('b08f80'), .42 * smooth(.05, .0, v) * smooth(-.2, 1.4, g)); c = mix(c, hexc('94756a'), .5 * smooth(2.1, 3., f + .6 * b)); save(c, 'pv_marble_c', 82); save(np.roll(c, (300, 170), (0, 1)) * (.875, .787, .75), 'pv_pink_c', 82)
def plaster():
    """Smooth painted plaster, 3.4 m: hardly any pattern, a few hair cracks."""
    n = 512; a, b, f = fbm(n, 1.7, 0, 11), fbm(n, .8, 30, 12), np.abs(fbm(n, 1.5, 2, 13)); c = hexc('f1e7d9') * (1 + .010 * a + .007 * b)[..., None]; save(mix(c, hexc('b9b3aa'), .20 * smooth(.022, 0, f) * smooth(.5, 1.6, a)), 'pv_plaster_c', 84)
def field():
    """Polished beige brown stone of the middle, 3 m, four slabs with hair joints."""
    n = 1024; x, y = grid(n); a, b, f = fbm(n, 1.3, 5, 21), fbm(n, 1.1, 20, 22), fbm(n, .6, 90, 23); c = hexc('8b7463') * (1 + .020 * a + .025 * b + .03 * f)[..., None]; c = mix(c, hexc('a8967f'), .3 * smooth(1.2, 2.6, f + .5 * b)); e = np.minimum(np.abs((x * 2 + .5) % 1 - .5), np.abs((y * 2 + .5) % 1 - .5)) * 1.5; save(mix(c, hexc('4c4138'), .5 * smooth(.004, .001, e)), 'pv_field_c', 80)
def border():
    """Edge of the floor, 4.5 m long, 2.25 m from the wall inwards: red band, pale zigzag between dark triangles, dashes in pairs of rows, squares (photo 155)."""
    k, W, H, T = 1, 2048, 1024, 4.5; y, x = (np.mgrid[0:H, 0:W] + .5) / W * T; t = .003; a, b, f = (dirt(H, W, 30 + i, *q) for i, q in enumerate(((1.6, 0), (1.1, 20), (.6, 90)))); red, pale, dark = hexc('7b574a'), hexc('a59788'), hexc('45423f'); c = np.ones((H, W, 3)) * red; R = lambda y0, y1: smooth(y0 - t, y0 + t, y) * smooth(y1 + t, y1 - t, y)
    p = T / 10; z = np.abs((x / p) % 1 - .5) * 2; m = .52 + .16 * (z - .5); c = mix(c, hexc('5b5551'), R(.36, .68)); c = mix(c, hexc('b9aea0'), line(y - m, .115, t)); c = mix(c, red, R(.68, .74))
    c = mix(c, pale, R(.78, 1.50)); q = T / 15; u = (x / q) % 1; col = np.floor(x / q); dash = smooth(.27, .25, np.abs(u - .5)); rows = R(.845, .955) + R(1.295, 1.405) + R(1.07, 1.18) * np.isin(col, (0, 14)); c = mix(c, dark, dash * rows)
    c = mix(c, pale, R(1.64, 1.98)); c = mix(c, dark, R(1.73, 1.89) * smooth(.30, .28, np.abs(((x / q + .5) % 1) - .5))); c = c * (1 + .045 * a + .045 * b + .04 * f)[..., None]; c = mix(c, hexc('3a322d'), .45 * np.maximum.reduce([line((x + .75) % 1.5 - .75, .004, .002)] + [line(y - e, .003, .002) for e in (.36, .70, .78, 1.5, 1.64, 1.98)])); save(c, 'pv_border_c', 82)
if __name__ == '__main__':
    only = sys.argv[1:]; f = TEX / 'pv_sheets.json'; at = json.loads(f.read_text()) if f.exists() else {}
    for g in (marble, plaster, field, border): (not only or g.__name__ in only) and g()
    if not only or 'ornaments' in only: at['pv_orn'] = ornaments()
    if not only or 'shining' in only: at['pv_win'] = shining()
    f.write_text(json.dumps(at)); print({p.name: p.stat().st_size // 1000 for p in sorted(TEX.glob('pv_*'))})
