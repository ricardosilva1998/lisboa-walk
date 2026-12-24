# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture maps of the Marquês de Pombal monument, painted with numpy and pillow (nothing taken from photos).
uv run -q --with numpy --with pillow python parts/avenida/marques_tex.py        writes tex/marques_*.webp"""
import math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools')); import guard        # noqa: F401
TEX = pathlib.Path(__file__).resolve().parent / 'tex'; R = np.random.default_rng(1934); F = '/System/Library/Fonts/Supplemental/'
COURSE, SHEET = .41, 3.28                                          # stone height on the shaft (measured in photo 697), metres one ashlar sheet covers
PANEL = dict(W=(0., .315), E=(.315, .63), S=(.63, .815), N=(.815, 1.)); PZ = (57.55, 66.95)       # the four written fields on the panel sheet, their foot and top
def fbm(h, w, beta=1.6, lo=0):
    """Tileable cloud noise, mean 0, std 1."""
    fy, fx = np.fft.fftfreq(h)[:, None] * h, np.fft.rfftfreq(w)[None] * w; f = np.hypot(fy, fx); amp = np.where(f > max(lo, .5), 1 / np.maximum(f, 1) ** beta, 0)
    a = np.fft.irfft2(amp * np.exp(1j * R.uniform(0, math.tau, amp.shape)), (h, w)); return (a / a.std()).astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(a, name, q=84): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(TEX / f'marques_{name}.webp', quality=q, method=6)
def nor(h, sx, sy=None):
    kx, ky = h.shape[1] / sx / 2, h.shape[0] / (sy or sx) / 2; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * kx, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * ky      # row 0 is the top
    n = np.stack([-gx, -gy, np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def lioz(h, w):
    """Bare stone: cream white, faint rosy and grey clouds, short veins (stylolites), pale lichen specks."""
    a, b, c, d = fbm(h, w, 1.8), fbm(h, w, 1.5, 3), fbm(h, w, .7, 60), fbm(h, w, 1.5, 2); v = .885 + .016 * a + .012 * b + .012 * c; vein = smooth(.035, 0, np.abs(fbm(h, w, 1.35, 4))) * smooth(.4, 1.6, d)
    rose = smooth(.2, 2.2, b + .5 * d)[..., None]; col = np.stack([v, v * .978, v * .935], 2) * (1 - rose * np.array([.012, .024, .034])) * (1 - .13 * vein[..., None]); return col, c * .00035 + b * .0006 - vein * .0012
def stones(h, w, rows, cols, joint=.006, size=SHEET, tone=.035):
    """Courses of cut stone: (tone of every pixel's stone, joint mask 0..1, tilt)."""
    t, j = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); px = w / size; rh = h / rows; x = (np.arange(w) + .5)[None]; wob = np.interp(np.arange(w), np.linspace(0, w, 40), np.r_[R.normal(0, .3, 39), 0])
    for i in range(rows):
        y0, y1 = round(i * rh), round((i + 1) * rh); e = (np.arange(cols) + (i % 2) * .5 + R.uniform(-.12, .12, cols)) / cols * w; e = np.sort(e % w); k = np.searchsorted(e, x[0]) % cols; t[y0:y1] = R.normal(0, tone, cols)[k][None]
        d = np.abs((x - e[:, None] + w / 2) % w - w / 2).min(0); j[y0:y1] = np.maximum(j[y0:y1], smooth(joint * px * .9 + .8, joint * px * .3, d)[None])
        yy = np.arange(h)[:, None]; dy = np.abs((yy - y0 - wob[None] + h / 2) % h - h / 2); j = np.maximum(j, smooth(joint * px * .9 + .8, joint * px * .3, dy).astype(np.float32))
    return t, j
def blocks(h, w, rows, size):
    """Uneven coursed stone: rows of the given heights (in courses), each with stones of its own lengths; colour of every stone, joint mask, lighter and darker by the piece."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); px = w / size; tint, j = np.ones((h, w, 3), np.float32), np.zeros((h, w), np.float32); at = np.r_[0, np.cumsum(rows)] / sum(rows) * h; near = lambda d, k: smooth(1.7, .4, d - k) * (.35 + .65 * R.uniform())
    wob = lambda n, a: np.interp(np.arange(n), np.linspace(0, n, 14), np.r_[(q := R.normal(0, a, 13)), q[0]])
    for a, b in zip(at, at[1:]):
        n = R.choice((3, 3, 4)); L = R.uniform(.6, 1.4, n); e = (np.cumsum(L) / L.sum() + R.uniform()) % 1 * w; e.sort(); band = slice(round(a), round(b)); X = x[band]; k = np.searchsorted(e, X[0]) % n
        c = np.array([1 + R.normal(0, .022) + np.array(((0, 0, 0), (.004, -.008, -.028), (-.030, -.022, -.013))[R.choice(3, p=(.5, .27, .23))]) for _ in range(n)]); tint[band] = c[k][None]
        for q in e: j[band] = np.maximum(j[band], near(np.abs((X - q - wob(h, .5)[band][:, None] + w / 2) % w - w / 2), .0012 * px))
        d = np.abs((y - a - wob(w, .5)[None] + h / 2) % h - h / 2)
        for q in range(n): m = (np.searchsorted(e, x[0]) % n == q)[None]; j = np.maximum(j, near(d, .0012 * px) * m)
    return tint, j
def ashlar():
    n = 1024; col, h = lioz(n, n); t, j = blocks(n, n, (2, 2, 1, 2, 1), SHEET); grime = fbm(n, n, 1.2, 6); j2 = np.asarray(Image.fromarray((j * 255).astype('u1')).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255; w = .34 + .30 * smooth(-.6, 1.8, grime)
    col *= t * (1 - .07 * j2 * smooth(-.3, 2, grime) - .035 * smooth(.3, 2.2, fbm(n, n, 1.6, 2)))[..., None]; col = col * (1 - (j * w)[..., None]) + (j * w)[..., None] * np.array([.44, .41, .36]); save(col, 'ashlar_c', 82); save(nor(h - .0022 * j, SHEET), 'ashlar_n', 70)
    col, h = lioz(n, n); save(col, 'lioz_c', 82); save(nor(h, 2.4), 'lioz_n', 60)
W_ = [('REFORMAS', 1.25), ('POLÍTICO-SOCIAIS', 1.), None, 'EXPULSÃO DOS JESUÍTAS', 'ABOLIÇÃO DA ESCRAVATURA EM PORTUGAL', 'LIBERDADE DOS ÍNDIOS NO BRASIL', 'REPRESSÃO DOS ABUSOS DA ARISTOCRACIA', 'REFORMA DAS LEIS TESTAMENTÁRIAS', 'E DAS HERDADES', 'IGUALDADE DE CRISTÃOS VELHOS E NOVOS', 'REFORMA DA INQUISIÇÃO', 'CENSO DA POPULAÇÃO', 'REORGANIZAÇÃO DO EXÉRCITO E DA ARMADA', 'RECONSTRUÇÃO DAS FORTALEZAS']      # photo 692; lines behind branches are filled in from history
E_ = [('REFORMAS', 1.25), ('ECONÓMICAS', 1.), None, 'CRIAÇÃO DO ERÁRIO RÉGIO', 'JUNTA DO COMÉRCIO', 'COMPANHIA DOS VINHOS DO ALTO DOURO', 'FÁBRICA DAS SEDAS E LANIFÍCIOS', 'PESCARIAS DO ALGARVE', 'COMPANHIAS DO GRÃO-PARÁ E MARANHÃO', 'PROTECÇÃO À AGRICULTURA', 'RECONSTRUÇÃO DE LISBOA', 'VILA REAL DE SANTO ANTÓNIO', 'ESTRADAS E CANAIS']                               # no photo of this side: stand-in
N_ = [('REFORMAS', 1.2), ('DA INSTRUÇÃO', 1.), None, 'ESCOLAS MENORES', 'AULA DO COMÉRCIO', 'COLÉGIO DOS NOBRES', 'REFORMA DA', 'UNIVERSIDADE', 'DE COIMBRA', 'JARDIM BOTÂNICO', 'OBSERVATÓRIO', 'IMPRENSA RÉGIA', 'PROTECÇÃO ÀS', 'ARTES']                                          # photo 707 shows the length of the lines and the last two
def written(im, box, lines, top, step, size, face='DIN Condensed Bold.ttf'):
    x0, x1 = box; mid = (x0 + x1) / 2; d = ImageDraw.Draw(im); y = top
    for l in lines:
        if l is None: d.rectangle((mid - 44, y - 2, mid + 44, y + 5), fill=255); y += step * .62; continue
        s, k = (l, 1.) if isinstance(l, str) else l; f = ImageFont.truetype(F + face, int(size * k)); w = d.textlength(s, f); lim = (x1 - x0) * .90
        g = Image.new('L', (int(w) + 8, int(size * k * 1.6)), 0); ImageDraw.Draw(g).text((4, int(size * k * 1.2)), s, 255, f, anchor='ls'); w2 = int(min(w, lim)); g = g.resize((w2, g.height), 3); im.paste(255, (int(mid - w2 / 2), int(y)), g); y += step * (k if k > 1.1 else 1)
def panels():
    """The four fields between the shaft's quoins: stone in courses, letters standing proud with their shadows of dirt."""
    n = 2048; k = n / (PZ[1] - PZ[0]); col, h = lioz(n, n); rows = round((PZ[1] - PZ[0]) / (2 * COURSE)); t, j = stones(n, n, rows, 9, .005, 10., .025); im = Image.new('L', (n, n), 0); px = lambda q: (int(q[0] * n) + 14, int(q[1] * n) - 14)
    written(im, px(PANEL['W']), W_, 200, 113, 76); written(im, px(PANEL['E']), E_, 200, 122, 80); written(im, px(PANEL['N']), N_, 200, 112, 76)
    s = px(PANEL['S']); written(im, s, [('AO GRANDE', 1.)], 335, 100, 82); written(im, s, [('MARQUÊS DE POMBAL', 1.15)], 890, 100, 82); written(im, s, ['LISBOA', 'RECONHECIDA', 'MCMXXXIV'], 1105, 112, 80); d = ImageDraw.Draw(im); m = (s[0] + s[1]) / 2       # photos 697 and 708: arms with a crown, lines of these lengths, words not readable
    d.ellipse((m - 78, 640, m + 78, 838), outline=255, width=13); d.ellipse((m - 46, 676, m + 46, 802), fill=200); d.polygon([(m - 60, 640), (m - 74, 566), (m - 34, 596), (m, 552), (m + 34, 596), (m + 74, 566), (m + 60, 640)], fill=255)
    for sg in (-1, 1): d.arc((m + sg * 78 - 40, 640, m + sg * 78 + 40, 760), 0, 360, 255, 12)
    for q in PANEL.values():                                                                          # leaf spray at the foot (866, 862)
        a, b = px(q); c = (a + b) / 2
        if q != PANEL['S']: [d.ellipse((c + g * i * 26 - 24, 1870 + abs(i) * 13 - 13, c + g * i * 26 + 24, 1870 + abs(i) * 13 + 13), fill=int(255 - 22 * i)) for g in (-1, 1) for i in range(6)]; d.ellipse((c - 34, 1805, c + 34, 1880), fill=255)
    L = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255; under = np.roll(np.asarray(im.filter(ImageFilter.GaussianBlur(3.5)), np.float32) / 255, (6, 2), (0, 1)); grime = fbm(n, n, 1.3, 4); w = .5 + .25 * smooth(-1, 1.5, grime); j *= 1 - L
    col *= (1 + t)[..., None]; col = col * (1 - (j * w)[..., None]) + (j * w)[..., None] * np.array([.38, .34, .29]); col *= (1 - .42 * np.clip(under - L, 0, 1) * (.75 + .25 * smooth(-1, 1, grime)))[..., None]; col *= (1 - .05 * L)[..., None]; row = np.linspace(0, 1, n)[:, None]; top = smooth(.045, .06, row); comb = np.clip(fbm(1, n, 1.35, 8) * .5 + .45, 0, 1.4) * (.75 + .25 * smooth(-1, 1, fbm(n, n, 1.5, 3))); run = top * np.clip(comb, 0, 1) * np.exp(-(row - .05) / (.05 + .09 * np.clip(comb, 0, 1))); col *= (1 - .30 * run)[..., None] ** np.array([.95, 1., 1.06]); save(col, 'panel_c', 80)      # rain runs below the shoulders; hh = h - .004 * j + .022 * L; save(nor(hh, 10., PZ[1] - PZ[0])[::1, ::1], 'panel_n', 70)
def frieze():
    """Garland of fruit and leaves for the band above the trophies and for the wreath rolls: 512 x 256, repeats sideways, 1.2 x 0.6 m."""
    H, W = 256, 512; z = np.zeros((H, W), np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    for i in range(330):
        cx, cy, r = R.uniform(0, W), H / 2 + R.normal(0, .23) * H, R.uniform(9, 24); dx = (x - cx + W / 2) % W - W / 2; dy = y - cy; a = R.uniform(0, math.pi); u, v = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a); e = R.choice((1., 2.4), p=(.25, .75)); q = 1 - (u / (r * e)) ** 2 - (v / (r * (1 if e == 1 else .62))) ** 2
        z = np.maximum(z, np.where(q > 0, np.sqrt(np.maximum(q, 0)) * r * (1 - .25 * (e > 1) * smooth(3, 0, np.abs(v))) + R.uniform(0, 7), 0))
    z = np.asarray(Image.fromarray(np.clip(z * 6, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255; cav = smooth(.05, .5, z); col, _ = lioz(H, W); col *= (.60 + .40 * cav)[..., None] ** np.array([.92, 1., 1.1]); save(col, 'frieze_c', 82); save(nor(z * .062, 1.2, .6), 'frieze_n', 76)
def floor():
    """Terrace: cream fields between muted rosy bands, 1.55 m from band to band (photo 273), 3.1 m a sheet."""
    n = 512; col, h = lioz(n, n); y, x = np.mgrid[0:n, 0:n] / n * 2.4; fx, fy = x % 1.2, y % 1.2; band = ((fx < .34) | (fy < .34)); both = (fx < .34) & (fy < .34); c = np.where(band[..., None], np.array([.82, .735, .70]), np.array([.93, .905, .87])); c = np.where(both[..., None], np.array([.76, .67, .635]), c)
    d = np.minimum.reduce([np.abs(fx - .34), np.abs(fy - .34), np.minimum(fx, 1.2 - fx), np.minimum(fy, 1.2 - fy)]); j = smooth(.012, .002, d); g = fbm(n, n, 1.4, 2); col *= c * (1 + .05 * g)[..., None] * (1 - .5 * j)[..., None]; save(col, 'floor_c', 82); save(nor(h - .002 * j, 2.4), 'floor_n', 60)
if __name__ == '__main__': ashlar(); panels(); frieze(); floor(); print({p.name: p.stat().st_size // 1024 for p in TEX.glob('marques_*')}, 'kB')
