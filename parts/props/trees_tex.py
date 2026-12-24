# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for trees.py, all computed; barks start from Poly Haven scans (CC0) in cache/ph. uv run -q --with numpy --with pillow python parts/props/trees_tex.py [pine olive plane palm nettle coral oak] [far | far2]
Every picture is stored with a mean of GREY (linear): the real colour comes from the mesh's vertex colour, so one sheet serves every colour.
Leaf sheet 1024 x 1024: four cells of 512 x 480 (palm: two half fronds of 1024 x 240 on top, two fans below); lowest 64 px: bark on the left, closed foliage on the right, for the far versions."""
import json, importlib.util, pathlib, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw
D = pathlib.Path(__file__).resolve().parent; TEX = D / 'tex'; PH = D / 'cache/ph'; GREY = .35; K = 3      # K: drawn three times as large
s_ = importlib.util.spec_from_file_location('lamp_tex', D.parent / 'trees_lamps/textures.py'); X = importlib.util.module_from_spec(s_); s_.loader.exec_module(X); noise, ss, lin, srgb = X.noise, X.ss, X.lin, X.srgb
STEM = np.array([1.75, .85, 1.3]) * .62                                              # times a leaf green this is brown
def save(name, a, q, **k): p = TEX / f'trees_{name}.webp'; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p, quality=q, method=5, **k); print(p.name, a.shape, p.stat().st_size // 1024, 'KB', flush=True)

class Cell:
    """Drawing board; colours are relative to the mean leaf (1 = mean)"""
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def poly(s, pts, col): s.d.polygon([(x * K, y * K) for x, y in pts], fill=(*(int(255 * v) for v in np.clip(srgb(np.clip(np.asarray(col) * GREY, 0, 1)), 0, 1)), 255))
    def line(s, a, b, w, col): a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9) * w / 2; s.poly([a - n, a + n, b + n * .6, b - n * .6], col)
    def out(s): a = np.asarray(s.im, np.float32) / 255; a = a.reshape(s.h, K, s.w, K, 4); m = a[..., 3:].mean((1, 3)); return (lin(a[..., :3]) * a[..., 3:]).mean((1, 3)) / np.maximum(m, 1e-4), m[..., 0]
def leaf(c, p, a, L, W, col, fold=.16):
    """Slim leaf, one half lighter"""
    d, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); t = np.linspace(0, 1, 7); w = np.sin(np.pi * t ** .8) * W / 2; m = [p + d * L * k for k in t]
    for s, k in ((1, 1 + fold), (-1, 1 - fold)): c.poly([*m, *[m[i] + n * w[i] * s for i in range(6, -1, -1)]], np.asarray(col) * k)

def pine(r):
    """Shoots of a stone pine: a forked twig, at every tip a round tuft of needles that point all ways, 8 to 11 cm (0.55 m = 512 px), photo castle 743"""
    c = Cell(512, 480); tips = []; q = np.array([0., 240.]); a = r.uniform(-.1, .1); N = []
    for k in range(6):
        p = q + 66 * np.array([np.cos(a), np.sin(a)]); c.line(q, p, 6 - k * .5, STEM * r.uniform(.8, 1.1)); s = 1 if k % 2 else -1
        b = a + s * r.uniform(.8, 1.2); e = p + r.uniform(95, 150) * np.array([np.cos(b), np.sin(b)]); e = np.clip(e, (70, 95), (415, 385)); c.line(p, e, 3.5, STEM); tips.append(e); q = p; a += r.uniform(-.14, .14)
    tips.append(q + [4, 0])
    for p in tips:
        lit = r.uniform(.72, 1.25)
        for _ in range(105):
            w = r.uniform(0, 6.283); z = r.uniform(-.75, .95); L = r.uniform(62, 90); d = np.array([np.cos(w), np.sin(w)]) * np.sqrt(1 - z * z); N.append((z, p + d * 4, p + d * L, lit * r.uniform(.6, 1.3) * (1 + .35 * z)))
    for z, p, e, v in sorted(N, key=lambda k: k[0]):
        if 2 < e[1] < 478 and e[0] < 510: c.line(p, e, 2.1, v * (np.array([1.06, 1.02, .92]) if r.random() < .3 else np.array([.97, 1, 1.05])))
    return c.out()
def olive(r):
    """Olive: six thin loose twigs, separate slim leaves of 4 to 8 cm that point every way, a third show the silver underside (0.5 m = 512 px), photo 1471"""
    c = Cell(512, 480); T = []
    def twig(q, a, n, w):
        q = np.asarray(q, float); bend = r.normal(0, .035)
        for k in range(n):
            p = q + r.uniform(17, 24) * np.array([np.cos(a), np.sin(a)])
            if not (30 < p[1] < 450 and p[0] < 480): break
            c.line(q, p, w * (1 - .6 * k / n), STEM * 1.25)
            for s in (-1, 1):
                if r.random() < .84: T.append((p + r.normal(0, 2, 2), a + s * r.uniform(.25, 1.35), r.random()))
            q = p; a += bend + r.normal(0, .11)
        T.append((q, a + r.normal(0, .2), 1.)); return q
    a0 = r.uniform(-.08, .08)
    for k in range(9): twig((30 + k * 38, 240 + (30 + k * 38) * np.sin(a0)), a0 + (1 if k % 2 else -1) * r.uniform(.45, 1.15), r.integers(10, 16), 2.6)
    twig((0, 240), a0, 24, 4.5)
    for p, a, k in sorted(T, key=lambda q: q[2]):
        L = r.uniform(30, 55); e = p + L * np.array([np.cos(a), np.sin(a)])
        if 3 < e[1] < 477 and e[0] < 509: leaf(c, p, a, L, r.uniform(9, 12.5), r.uniform(1.35, 1.75) * np.array([1.03, 1, 1.12]) if r.random() < .34 else r.uniform(.45, 1.1) * np.array([.97, 1, .88]), .12)
    return c.out()
def coral(r):
    """Coral tree: leaves of three broad pointed leaflets of 9 to 13 cm on long stalks (0.6 m = 512 px)"""
    c = Cell(512, 480); T = []; q = np.array([0., 240.]); a = r.uniform(-.08, .08)
    for k in range(7):
        p = q + 55 * np.array([np.cos(a), np.sin(a)]); c.line(q, p, 6 - k * .5, STEM)
        for s in (-1, 1):
            b = a + s * r.uniform(.6, 1.35); e = p + r.uniform(60, 120) * np.array([np.cos(b), np.sin(b)]); c.line(p, e, 2.4, STEM * 1.3); T.append((e, b + r.normal(0, .25), r.random()))
        q = p; a += r.uniform(-.12, .12)
    T.append((q, a, 1.))
    for p, b, _ in sorted(T, key=lambda t: t[2]):
        lit = r.uniform(.6, 1.35) * (np.array([1.15, 1.05, .85]) if r.random() < .2 else np.array([.96, 1, 1.]))
        for turn, k in ((-1.15, .8), (1.15, .8), (0, 1.)):
            L = r.uniform(72, 96) * k; s = p + (14 * np.array([np.cos(b), np.sin(b)]) if not turn else 0); e = s + L * np.array([np.cos(b + turn), np.sin(b + turn)])
            if 8 < e[0] < 505 and 8 < e[1] < 472: leaf(c, s, b + turn, L, L * r.uniform(.5, .62), lit * r.uniform(.9, 1.1), .12)
    return c.out()
def bloom(r):
    """Flower cluster of the coral tree: a stalk with hooked petals, tinted red by the mesh"""
    c = Cell(512, 480); c.line((0, 240), (430, 240), 6, np.array([.8, .8, .8]))
    for k in np.linspace(60, 470, 26):
        for s in (-1, 1):
            a = s * r.uniform(.5, 1.3); p = np.array([min(k, 430.) + r.normal(0, 6), 240.]); L = r.uniform(55, 100) * (1.1 - k / 900); e = p + L * np.array([np.cos(a), np.sin(a)])
            if e[0] < 500 and 10 < e[1] < 470: leaf(c, p, a, L, L * .42, r.uniform(.7, 1.3) * np.ones(3), .25)
    return c.out()
def oak(r):
    """Holm oak: stiff twigs packed with small dark leaves of 3 to 6 cm (0.44 m = 512 px)"""
    c = Cell(512, 480); T = []
    def twig(q, a, n, w):
        q = np.asarray(q, float)
        for k in range(n):
            p = q + r.uniform(20, 30) * np.array([np.cos(a), np.sin(a)])
            if not (35 < p[1] < 445 and p[0] < 465): break
            c.line(q, p, w * (1 - .6 * k / n), STEM)
            for s in (-1, 1): T.append((p + r.normal(0, 4, 2), a + s * r.uniform(.4, 1.5), r.random()))
            q = p; a += r.normal(0, .14)
        T.append((q, a, 1.))
    for k in range(9): twig((25 + k * 40, 240), (1 if k % 2 else -1) * r.uniform(.45, 1.3), r.integers(6, 11), 3)
    twig((0, 240), 0, 17, 5)
    for p, a, _ in sorted(T, key=lambda q: q[2]):
        L = r.uniform(42, 66); e = p + L * np.array([np.cos(a), np.sin(a)])
        if 4 < e[1] < 476 and e[0] < 508: leaf(c, p, a, L, L * r.uniform(.5, .66), r.uniform(.6, 1.4) * (np.array([1.2, 1.15, 1.1]) if r.random() < .15 else np.array([.97, 1, .97])), .12)
    return c.out()
LOBE = np.radians([-180, -138, -112, -84, -56, -28, 0, 28, 56, 84, 112, 138, 180]); REACH = np.array([.16, .46, .66, .56, .90, .66, 1., .66, .90, .56, .66, .46, .16])      # plane leaf: five pointed lobes
def maple(c, r, p, a, L, col):
    sq = r.uniform(.55, 1.); t = r.uniform(0, 3.14)                                     # seen at a slant
    q = [np.array([np.cos(k), np.sin(k)]) * w for k, w in zip(LOBE, REACH)]; f = lambda v: (lambda u: u + (sq - 1) * (u @ [np.cos(t), np.sin(t)]) * np.array([np.cos(t), np.sin(t)]))(np.array([v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a)]) * L * .62) + p
    c.line(p - np.array([np.cos(a), np.sin(a)]) * L * .28, p, 2.2, np.array([1.6, 1.25, .9])); m = f((0, 0))
    for i in range(12): k = 1 + .13 * np.sin(i * 2.6 + t) ; c.poly([m, f(q[i]), f(q[i + 1])], np.asarray(col) * k)
    for i in (2, 4, 6, 8, 10): c.line(m, f(q[i] * .8), 1.6, np.asarray(col) * np.array([1.3, 1.22, 1.15]))
def plane(r):
    """London plane: a twig with about 20 leaves of 11 to 18 cm, each with its own light (0.66 m = 512 px). photos avenida 263, 264"""
    c = Cell(512, 480); T = []; q = np.array([0., 240.]); a = r.uniform(-.08, .08)
    for k in range(7):
        p = q + 62 * np.array([np.cos(a), np.sin(a)]); c.line(q, p, 5 - k * .4, STEM); s = 1 if k % 2 else -1; T.append((p, a + s * r.uniform(.6, 1.2), k, r.uniform(20, 40)))
        if k < 6: b = a + s * r.uniform(.75, 1.15); e = p + r.uniform(165, 205) * np.array([np.cos(b), np.sin(b)]) * (1.1 - .07 * k); c.line(p, e, 3, STEM); T += [(e, b + r.uniform(-.4, .4), k + 1, 10)] + [(p + (e - p) * h, b + s * g, k - h, 34) for h, g in ((.45, .9), (.75, -.9)) if r.random() < .8]
        q = p; a += r.uniform(-.12, .12)
    T.append((q, a, 9, 6))
    for p, b, k, off in sorted(T, key=lambda t: t[2] + r.normal(0, 1)):
        L = r.uniform(80, 128); m = p + off * np.array([np.cos(b), np.sin(b)]); m[1] = np.clip(m[1], L * .63 + 2, 478 - L * .63); m[0] = min(m[0], 509 - L * .63); m[0] = max(m[0], 30); maple(c, r, m, b + r.normal(0, .5), L, r.uniform(.50, 1.5) * (np.array([1.18, 1.05, .8]) if r.random() < .3 else np.array([.95, 1, 1])))
    return c.out()
def nettle(r):
    """Nettle tree (Celtis australis): thin crooked twigs with single small pointed leaves of 5 to 9 cm in two loose rows, each turned its own way (0.55 m = 512 px), photos avenida 262, restauradores 274"""
    c = Cell(512, 480); T = []
    def twig(q, a, n, step, w):
        q = np.asarray(q, float)
        for k in range(n):
            p = q + step * r.uniform(.8, 1.25) * np.array([np.cos(a), np.sin(a)])
            if not (30 < p[1] < 450 and p[0] < 480): break
            c.line(q, p, w * (1 - .6 * k / n), STEM); T.append((p + r.normal(0, 5, 2), a + (1 if k % 2 else -1) * r.uniform(.3, 1.5), r.random())); q = p; a += r.normal(0, .16)
        T.append((q, a + r.normal(0, .3), 1.))
    a0 = r.uniform(-.05, .05); [twig((20 + k * 40, 240 + (20 + k * 40) * np.sin(a0)), a0 + (1 if k % 2 else -1) * r.uniform(.4, 1.35), r.integers(5, 10), 31, 2.5) for k in range(10)]; twig((0, 240), a0, 14, 33, 4)
    for p, a, k in sorted(T, key=lambda q: q[2]):
        L = r.uniform(52, 82); d = np.array([np.cos(a), np.sin(a)]); e = p + L * 1.12 * d
        if 4 < e[1] < 476 and e[0] < 509:
            col = r.uniform(.65, 1.35) * (np.array([1.18, 1.05, .85]) if r.random() < .2 else np.array([.96, 1, 1.])); W = L * r.uniform(.46, .62)
            leaf(c, p, a, L, W, col, .13); c.line(p + d * L * .85, e, 3, col)
    return c.out()
def halffrond(r):
    """Half a palm frond, midrib along the lower edge, base left: stiff separate leaflets in two layers, shorter and shorter to a pointed end (4.4 m = 1024 px, 0.56 m = 240 px). No photo on disk"""
    c = Cell(1024, 240)
    for layer, n in ((0, 50), (1, 66)):
        for k in range(n):
            t = (k + r.uniform(.1, .9)) / n; reach = 232 * min(1, .25 + 3.2 * t) * (1 - max(0, t - .35) / .65) ** .75 * r.uniform(.80, 1) + 8; a = np.radians(np.interp(t, (0, .5, 1), (62, 50, 20)) + r.normal(0, 5)); L = reach / np.sin(np.radians(58)) ; x = 6 + t * 985; w = r.uniform(6.5, 9.5) * (.6 + .4 * min(1, 4 * t)) * (1 - .4 * t)
            d = np.array([np.cos(a), -np.sin(a)]); L = min(L, (1021 - x) / max(d[0], .01), 236 / -d[1]); p = np.array([x, 239.]); v = (.55 if layer == 0 else 1.) * r.uniform(.72, 1.3); m = np.array([-d[1], d[0]]) * w / 2; e = p + d * L; h = p + d * L * .45
            c.poly([p - m * .5, h - m, e, h, p], np.array([1., 1., .9]) * v * 1.14); c.poly([p, h, e, h + m, p + m * .5], np.array([.98, 1, 1.]) * v * .84)
    c.poly([(0, 227), (700, 235), (1022, 238), (1022, 240), (0, 240)], np.array([1.75, 1.3, 1.2])); return c.out()
def fan(r):
    """Fan leaf of a Washingtonia: hub at 150, 240, about 38 stiff folded fingers, free from 40 % on, an open star. Photos alfama-castle 1177, 1060"""
    c = Cell(512, 480); H = np.array([150., 240.]); n = 38
    for k in r.permutation(n):
        a = np.radians(-122 + 244 * (k + .5) / n); R = min(350 * (.66 + .34 * np.cos(a * .8)), 236 / max(abs(np.sin(a)), .01), 146 / max(-np.cos(a), .01)) * r.uniform(.78, 1.); w = np.radians(244 / n) * .52; f = lambda b, s: H + R * s * np.array([np.cos(b), np.sin(b)]); v = r.uniform(.7, 1.3); b = a + r.normal(0, .05)
        c.poly([H, f(a - w, .42), f(b - w * .40, .74), f(b, 1), f(a, .4)], np.array([1.02, 1, .95]) * v * 1.2); c.poly([H, f(a, .4), f(b, 1), f(b + w * .40, .74), f(a + w, .42)], np.array([1., 1, 1]) * v * .72)
    return c.out()

def even(name, stretch=0):
    """Scan with its large light and dark clouds taken out, so the repeat does not show; mean 1"""
    p = [PH / f'{name}_{k}_1k.jpg' for k in ('diff', 'nor_gl')]
    for q in p:
        if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); q.write_bytes(urllib.request.urlopen(urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{name}/{q.name}', headers={'User-Agent': 'tex/1.0'})).read())
    c, n = (np.asarray(Image.open(q).convert('RGB').resize((1024, 1024)), np.float32) / 255 for q in p); c = lin(c); f = np.fft.rfft2(c, axes=(0, 1)); y, x = np.fft.fftfreq(1024)[:, None] * 1024, np.fft.rfftfreq(1024)[None] * 1024; low = np.fft.irfft2(f * np.exp(-(y * y + x * x) / 18)[..., None], s=(1024, 1024), axes=(0, 1)); return c / np.maximum(low, .01), n
def grey(c, k): m = c.mean(-1, keepdims=True); return m + (c - m) * k
def barks(kind, r):
    N = lambda fy, fx, o=2: noise(r, 1024, 1024, fy, fx, o)
    if kind == 'pine': c, n = even('pine_bark'); c = np.clip(grey(c, .75), .25, 2.2)                                   # red-brown plates, photo castle 737; 2 m
    if kind == 'olive': c, n = even('bark_brown_02'); c = np.clip(grey(c, .18), .2, 2.2) ** 1.15 * (1 + .12 * N(3, 5, 3))[..., None]      # grey, deeply cracked, photo castle 734; 1 m
    if kind == 'plane':                                                                                            # flat plates like a jigsaw: grey-brown, olive-grey, and clear-edged cream and yellow where one fell off, 5 to 20 cm, photos avenida 215, 266; 1.2 m
        c, n = even('bark_platanus'); fine = .80 + .20 * np.clip(grey(c, 0.), .5, 1.6); c = np.array([.86, .80, .72]) * fine; bump = np.zeros((1024, 1024)); rag = .10 * N(40, 48, 2) + .05 * N(110, 120, 2)
        size = N(2, 3, 2)
        for lay, (col, cut, fy, fx) in enumerate((((.80, .84, .62), .10, 4, 6), ((1.02, .95, .80), .75, 6, 9), ((1.80, 1.70, 1.32), 1.00, 5, 7), ((1.95, 1.82, 1.36), 1.45, 14, 19), ((1.80, 1.55, .85), 1.65, 8, 11))):
            h = N(fy, fx, 3) + rag + .35 * size; t = ss(cut, cut + .06, h); edge = np.exp(-((h - cut + .03) / .045) ** 2); c = X.mix(c * (1 - .26 * edge)[..., None], np.array(col) * (1 + .05 * N(24, 30))[..., None] * (.35 + .65 * fine), t); bump -= t * .8
        n = X.normal(bump * 2.2 + .25 * fine.mean(-1), .5)
    if kind == 'nettle': c, n = even('chinese_hackberry_bark'); c = np.clip(grey(c, .35), .45, 1.7) ** .8                  # smooth grey, faint marks; 1.8 m
    if kind == 'fanpalm': c, n = even('palm_bark'); c = np.clip(grey(c, .5), .4, 1.7) * (1 - .5 * ss(.10, 0, np.abs(N(5, 60))) * ss(0, 1, N(6, 30)))[..., None]       # thin rings and upright cracks; 1.86 m
    if kind == 'datepalm':                                                                                         # 2 m round, 2 m high: scars of cut leaves, flat diamonds of 15 x 9 cm in a spiral
        y, x = np.mgrid[0:1024, 0:1024] / 1024; x = x + .013 * N(7, 7) + .003 * N(40, 40); y = y + .010 * N(8, 8) + .004 * N(40, 34); f = [q % 1 for q in (x * 13 + y * 21, x * 13 - y * 21)]; a = np.minimum.reduce([f[0], 1 - f[0], f[1], 1 - f[1]]); low = (f[0] + 1 - f[1]) / 2       # low: 0 to 1 up through a scar
        fib = N(170, 26); h = ss(.02, .24, a + .05 * N(30, 30)); h = h * (1 - .55 * ss(.5, 1.6, N(9, 7))); tone = 1 + .30 * N(13, 11, 3); c = ((.42 + .62 * h) * tone * (1 + .15 * fib * h + .10 * N(60, 60)) * (1.16 - .34 * low))[..., None] * X.mix(np.array([1.08, 1, .84]), np.array([1, 1, .97]), ss(-1, 1, N(5, 5, 3))); c = np.clip(c, .2, 2.2); n = X.normal(h * 3.5 + .4 * fib * h + 3 * (low - .5) * h, .35)
    c = c / c.mean((0, 1)) * (c.mean((0, 1)) / c.mean()) * GREY; save(f'{kind}_bark', srgb(np.clip(c, 0, 1)), 74); q = (n * 2 - 1).reshape(512, 2, 512, 2, 3).mean((1, 3)); q /= np.linalg.norm(q, axis=-1, keepdims=True); save(f'{kind}_bark_n', q * .5 + .5, 74); return c
def sheet(kind, r, bark):
    if kind == 'palm': rows = [halffrond(r), halffrond(r)]; f = [fan(r), fan(r)]; rows.append(tuple(np.concatenate([q[k] for q in f], 1) for k in (0, 1)))
    else: g = [globals()['bloom' if kind == 'coral' and i == 3 else kind](r) for i in range(4)]; rows = [tuple(np.concatenate([q[k] for q in g[i:i + 2]], 1) for k in (0, 1)) for i in (0, 2)]
    c, a = (np.concatenate([q[k] for q in rows], 0) for k in (0, 1)); w = a > .5; print(kind, 'cover', [round(float((a[j:j + 480, i:i + 512] > .42).mean()), 2) for j in (0, 480) for i in (0, 512)]); c = c / np.average(c[w].mean(-1)) * GREY
    v = np.clip(1 + .30 * noise(r, 64, 512, 12, 90, 2) + .2 * noise(r, 64, 512, 4, 30), .3, 1.9)[..., None]; lie = lambda b, h: np.clip(np.asarray(b).transpose(1, 0, 2).reshape(h, 1024 // h, 512, 2, 3).mean((1, 3)) * STRIP, 0, 1)      # bark lying down: its height runs along u, once round in v
    strip = np.concatenate([lie(bark[0], 64) if len(bark) == 1 else np.concatenate([lie(b, 32) for b in bark]), np.repeat(v * GREY, 3, 2)], 1)
    c = np.concatenate([c, strip], 0); a = np.concatenate([a, np.ones((64, 1024))], 0); save(f'{kind}_leaf', np.dstack([srgb(np.clip(X.bleed(c.astype(np.float32), a), 0, 1)), a]), 80, exact=True) if kind not in SMALL else save(f'{kind}_leaf', np.asarray(Image.fromarray((np.clip(np.dstack([srgb(np.clip(X.bleed(c.astype(np.float32), a), 0, 1)), a]), 0, 1) * 255 + .5).astype(np.uint8)).resize((512, 512), Image.LANCZOS)) / 255, 80, exact=True)
SMALL = ('coral', 'oak')      # half size; bark: the olive's picture
SIDE, TOP = (170, 256), 85                                                           # cells of the far sheet: 6 x 3 side views, then 12 x 2 views from above
def far(first=0, out='far', H=1024, top0=768):
    """The far sheet from the views that trees_bake.py left in cache/far: real colour x BRIGHT"""
    names = ('plane', 'nettle', 'date_palm', 'olive', 'pine', 'washingtonia', 'coral', 'oak'); info = TEX / 'trees_far.json'; J = json.loads(info.read_text())      # names: the order of trees.SHAPES
    c, a = np.zeros((H, 1024, 3), np.float32), np.zeros((H, 1024), np.float32); small = lambda q, h, w: q.reshape(h, q.shape[0] // h, w, q.shape[1] // w, -1).mean((1, 3))
    for f in sorted((D / 'cache/far').glob('*.npy')):
        kind, i = f.stem.split('-'); i = int(i)
        if not first <= i < first + 18: continue
        j = i - first; q = np.load(f)[::-1]; h, w = (SIDE[1], SIDE[0]) if kind == 'side' else (TOP, TOP); q = small(q, h, w); y, x = (j // 6 * h, j % 6 * w) if kind == 'side' else (top0 + j // 12 * h, j % 12 * w); m = q[..., 3]; a[y:y + h, x:x + w] = m * THIN[i // 3] * (1 if i // 3 not in HOLES or kind != 'side' else 1 - ss(.9, 1.3, noise(np.random.default_rng(i), h, w, *((64, 44) if i // 3 == 3 else (26, 18)), 2)) * (np.arange(h) < .7 * h)[:, None]); c[y:y + h, x:x + w] = q[..., :3] / np.maximum(m, 1e-3)[..., None] * (m > .02)[..., None]
        if kind == 'side': hit = np.argwhere(m > .1); J[f'{names[i // 3]}-{i % 3}']['used'] = [round(float(min(1, (np.abs(hit[:, 1] + .5 - w / 2).max() + 1.5) / (w / 2))), 3), round(float(min(1, (h - hit[:, 0].min() + 1) / h)), 3)]      # share of the cell that shows something: half width, height
    info.write_text(json.dumps(J, indent=1))
    a = np.clip(a * .95, 0, 1)      # three pictures stand in each other: a little thinner than the near crown
    save(out, np.dstack([srgb(np.clip(X.bleed(c * BRIGHT, a), 0, 1)), a]), 82, exact=True)
STRIP = 1.30      # with BARK_MID in trees.py
BRIGHT = 2.5; HOLES = (0, 1, 3, 6, 7)      # plane, nettle, olive, coral, oak: sky through the crown (the lowest 30 % stays, the trunk is there)
THIN = (.86, .82, .78, .72, 1, 1, .84, .92)      # per kind, order of `names`: part of the leaf cover kept
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True)
    for i, k in enumerate(('pine', 'olive', 'plane', 'palm', 'nettle', 'coral', 'oak')):
        if sys.argv[1:] and k not in sys.argv: continue      # each keeps its own seed
        r = np.random.default_rng(40 + i); b = [lin(np.asarray(Image.open(TEX / 'trees_olive_bark.webp').convert('RGB'), np.float32) / 255)] if k in SMALL else [barks(q, r) for q in (('datepalm', 'fanpalm') if k == 'palm' else (k,))]; sheet(k, r, b)
    if 'far' in sys.argv: far()
    if 'far' in sys.argv or 'far2' in sys.argv: far(18, 'far2', 512, 256)
