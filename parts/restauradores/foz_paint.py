# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture maps of Palácio Foz, painted with numpy; nothing comes from a photo. Row 0 is the bottom.
foz_carve holds the carved pieces as heights (metres); foz.py bends its meshes with the same numbers."""
import math
import numpy as np
import paint, tex, relief
from paint import HERE, TEX, CACHE, nor
from tex import fbm, smooth, hexc
paint.SIZE.update(foz_pink=5.2, foz_slate=2.24, foz_tile=1.92, foz_stone=4.8)
PX = 7.168 / 1024                                          # carving sheet 7.168 m wide and high
CUT = dict(field=(.0, 0., 7.168, 1.55), swag=(0., 1.62, 7.168, .96), frieze=(0., 2.66, 7.168, .72), metope=(0., 3.46, 2.56, .64), scroll=(2.7, 3.46, 1.9, .64), wing=(4.75, 3.46, 2.35, .64))      # left, foot, width, height
def mix(c, k, col): return c + k[..., None] * (hexc(col) - c)
def spiral(p, x, y, r, turn, a, w, h, n=1.6):
    """Acanthus volute: a round ridge that winds inwards and sends out leaves."""
    t = np.linspace(0, n * math.tau, 22); q = [(x + r * (1 - .82 * k / t[-1]) * math.cos(a + turn * k), y + r * (1 - .82 * k / t[-1]) * math.sin(a + turn * k)) for k in t]; p.stroke(q, [w, w * 1.1, w * .7, w * .5], [h, h, h * .8, h * .7], n=3, groove=.35); p.flower(x, y, r * .34, h * 1.25, 6)
    for i in range(1, 9): b = a + turn * i * .62; p.leaf(x + r * .97 * math.cos(b), y + r * .97 * math.sin(b), b + turn * .75, r * .62, r * .19, h * .85, 0, 2)
def field(p, w, h):
    """Pediment: crowned shield between two rows of shrinking acanthus scrolls."""
    c = w / 2
    for s in (-1, 1):
        for x, r in ((.98, .40), (1.80, .30), (2.46, .21), (2.98, .14)): spiral(p, c + s * x, .10 + r * 1.12, r, s * (1 if x in (.98, 2.46) else -1), math.pi / 2 - s * .5, .065 * r / .3 + .015, .085)
        p.stroke([(c + s * .55, .10), (c + s * 1.4, .16), (c + s * 2.2, .10), (c + s * 3.3, .06)], [.06, .05, .04, .02], [.06, .06, .05, .03])
        for x, z, a in ((.72, .95, 1.0), (1.35, .78, .7), (2.1, .56, .5), (.60, 1.12, 1.5)): p.leaf(c + s * x, z, math.pi / 2 - s * a, .34, .11, .07, 0, 3)
    S, X, Y = p.win(c - .5, c + .5, 0, 1.2); u = np.abs(X - c); foot = .10 + .42 * np.clip(u / .40, 0, 1) ** 3 * .6; k = (u < .40) & (Y > foot) & (Y < 1.02); quarter = np.where((X > c) ^ (Y > .60), .016 * (np.sin(X * 55) > 0), .014 * (np.sin(X * 40) * np.sin(Y * 40) > 0)); p.top(S, np.where(k, .075 + .05 * (1 - (u / .4) ** 2) + quarter - .03 * ((np.abs(X - c) < .012) | (np.abs(Y - .60) < .012)), 0))
    p.stroke([(c - .40, .98), (c - .42, .5), (c - .30, .2), (c, .10), (c + .30, .2), (c + .42, .5), (c + .40, .98)], .035, .15); p.stroke([(c - .42, 1.0), (c, 1.05), (c + .42, 1.0)], .045, .15)
def swag(p, w, h):
    """Garlands between knots with hanging ends."""
    n = 6; s = w / n
    for i in range(-1, n + 1):
        x = s * i; q = [(x + s * a, .78 - .46 * (1 - (2 * a - 1) ** 2)) for a in np.linspace(.04, .96, 9)]; p.stroke(q, [.05, .10, .125, .10, .05], [.06, .11, .13, .11, .06])
        for a in np.linspace(.08, .92, 17): z = .78 - .46 * (1 - (2 * a - 1) ** 2); j = round(a * 100) % 3; p.blob(x + s * a, z + .055 * (j - 1), .05, .05, .15); p.leaf(x + s * a, z, 1.2 * j - 1.6, .13, .04, .14)
        p.flower(x, .80, .11, .15, 6); p.stroke([(x - .02, .74), (x - .06, .5), (x - .02, .26)], [.035, .05, .02], .08); p.stroke([(x + .03, .74), (x + .07, .55), (x + .02, .34)], [.03, .04, .02], .07)
def frieze(p, w, h):
    """Running scroll for parapet panels and over-door: one panel of 2.4 m, three times."""
    for i in range(3):
        c = w / 3 * (i + .5)
        for s in (-1, 1): spiral(p, c + s * .52, .36, .24, s, math.pi / 2, .045, .065); p.stroke([(c + s * .10, .14), (c + s * .30, .10), (c + s * .62, .10), (c + s * 1.0, .30)], [.04, .05, .03], .055); p.leaf(c + s * .85, .30, math.pi / 2 - s * 1.2, .26, .08, .06, 0, 2)
        p.flower(c, .37, .15, .075, 8); p.blob(c, .15, .09, .06, .06)
def metope(p, w, h):
    """Square panels under the great balcony: rosette and shield by turns."""
    for i in range(4):
        x, y = w / 4 * (i + .5), h / 2
        if i % 2: p.flower(x, y, .22, .055, 8); p.stroke([(x + .25 * math.cos(t), y + .25 * math.sin(t)) for t in np.linspace(0, math.tau, 17)], .02, .04)
        else: [p.leaf(x, y - .06, a, .30, .08, .05, 0, 2) for a in (.3, .9, 1.57, 2.24, 2.84, 4.2, 5.2)]; p.blob(x, y - .02, .11, .14, .075)
def scroll(p, w, h):
    for s in (-1, 1): spiral(p, w / 2 + s * .52, .32, .22, s, math.pi / 2, .04, .06); p.leaf(w / 2 + s * .16, .30, math.pi / 2 - s * 1.1, .3, .09, .06, 0, 2)
    p.flower(w / 2, .34, .17, .07, 7)
def wing(p, w, h):
    """Relief over the middle window: winged globe with sprays."""
    c = w / 2; p.blob(c, .32, .15, .17, .08)
    for s in (-1, 1):
        for a, l in ((.05, .95), (.22, .85), (.42, .66), (.7, .45), (-.12, .8)): p.leaf(c + s * .12, .28, math.pi / 2 - s * (math.pi / 2 - a), l, .07, .06, 0, 3)
def heights():
    f, k, key = CACHE / 'foz_carve.npy', CACHE / 'foz_carve.key', (HERE / 'foz_paint.py').read_bytes()[:7300]
    if f.exists() and k.exists() and k.read_bytes() == key: return np.load(f)
    A = np.zeros((1024, 1024), np.float32)
    for n, (x, y, w, h) in CUT.items(): relief.U0, relief.U1, relief.Z0, relief.Z1 = 0, w, 0, h; p = relief.Pic(PX); globals()[n](p, w, h); i, j = round(y / PX), round(x / PX); H = p.H[:1024 - i, :1024 - j]; A[i:i + H.shape[0], j:j + H.shape[1]] = H
    CACHE.mkdir(exist_ok=True); np.save(f, A); k.write_bytes(key); return A
def blur(a, s): f = np.exp(-2 * (math.pi * s) ** 2 * (np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.rfftfreq(a.shape[1])[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * f, a.shape)
def foz_carve():
    A = heights(); n = 1024; a, f = fbm(n, n, 1.4, 3), fbm(n, n, .7, 60); hollow = np.clip((blur(A, 5) - A) * 26 + (blur(A, 2) - A) * 30, 0, 1); c = hexc('d5cbb9') * (1 + .03 * a + .02 * f)[..., None]
    paint.save(mix(c, .72 * hollow, '645d52'), 'foz_carve_c', 88); paint.save(nor(A + .0006 * f, PX, .9), 'foz_carve_n', 80)
def foz_pink():
    """Old rose lime plaster: bleached clouds, darker repairs, fine rain streaks."""
    n, S = 1024, 5.2; a, b, f = fbm(n, n, 1.8, 2, 3), fbm(n, n, 1.2, 9, 4), fbm(n, n, .7, 60, 5); s = blur(np.repeat(np.random.default_rng(4).normal(0, 1, (8, n)), n // 8, 0).astype(np.float32), 5); s /= s.std()
    c = np.broadcast_to(hexc('dfa89b'), (n, n, 3)) * (1 + .022 * a + .018 * b + .012 * f)[..., None]; c = mix(c, .34 * smooth(.2, 2.2, a + .4 * b), 'e6bfb2'); c = mix(c, .26 * smooth(.5, 2.4, -a + .5 * b), 'cf9b8d'); c = mix(c, .12 * smooth(.6, 2.4, s), 'b98a7e')
    paint.save(c, 'foz_pink_c', 86); paint.save(nor(.0012 * b + .0006 * f, S / n), 'foz_pink_n', 45)
def foz_stone():
    """Grey-white limestone in big blocks, old rain marks on it."""
    n, S = 1024, 4.8; idx, d, k = paint.blocks(n, S, 8, 1.7, 62); r = np.random.default_rng(8); t = r.normal(0, 1, k)[idx].astype(np.float32); a, b, f = fbm(n, n, 1.7, 3, 41), fbm(n, n, 1.1, 14, 42), fbm(n, n, .7, 70, 43); s = blur(np.repeat(np.random.default_rng(5).normal(0, 1, (8, n)), n // 8, 0).astype(np.float32), 4); s /= s.std()
    c = np.broadcast_to(hexc('dbd5ca'), (n, n, 3)) * (1 + .026 * t + .02 * a + .016 * b + .014 * f)[..., None]; c = mix(c, .40 * smooth(.5, 2.4, a + .5 * b), 'b3aa9c'); c = mix(c, .22 * smooth(.6, 2.2, s + .3 * b), '9a9284'); c = mix(c, .20 * smooth(.8, 2.2, -a + .4 * b), 'd9c3aa'); j = smooth(.012, .004, d); c = mix(c, .34 * j, '7d7466')
    paint.save(c, 'foz_stone_c', 86); paint.save(nor(.0006 * t - .0024 * j + .0006 * b + .0004 * f, S / n), 'foz_stone_n', 50)
def foz_slate():
    """Fish-scale slates, 28 cm wide, each one with its own grey, moss in the lee."""
    n, S = 1024, 2.24; w, h = .28, .20; row = round(S / h); h = S / 12; y, x = (np.mgrid[0:n, 0:n] + .5) * S / n; best = np.zeros((n, n), np.float32); idx = np.zeros((n, n), int)
    H = np.zeros((n, n), np.float32); edge = np.ones((n, n), np.float32); r = np.random.default_rng(12); tone = r.normal(0, 1, (12, 8)).astype(np.float32); ht = r.uniform(0, 1, (12, 8)); done = np.zeros((n, n), bool); T = np.zeros((n, n), np.float32)
    for up in (0, 1, 2):                                   # a slate hangs down over the rows below it: look at the highest row that still covers the point
        k = np.floor(y / h).astype(int) + 2 - up; sh = (k % 2) * w / 2; j = np.floor((x - sh) / w).astype(int); u = (x - sh) / w - j - .5; foot = k * h - h * .30 - .5 * w * np.sqrt(np.maximum(1 - (2 * u) ** 2, 0)) + .5 * w - h * .75; dist = y - foot; ok = (dist > 0) & ~done
        H[ok] = (.012 - .010 * np.clip(dist / (2 * h), 0, 1) + .002 * ht[k % 12, j % 8])[ok]; edge[ok] = np.minimum(dist, (.5 - np.abs(u)) * w * 1.2 + .004)[ok]; T[ok] = tone[k % 12, j % 8][ok]; done |= ok
    a, b, f = fbm(n, n, 1.6, 3, 51), fbm(n, n, 1.0, 12, 52), fbm(n, n, .7, 60, 53); c = np.broadcast_to(hexc('5b5d60'), (n, n, 3)) * (1 + .055 * T + .02 * a + .02 * b + .03 * f)[..., None]; c = mix(c, .85 * smooth(.016, .003, edge), '24272b'); c = mix(c, .12 * smooth(.7, 2., a + .6 * b), '7a7c6c')
    paint.save(c, 'foz_slate_c', 86); paint.save(nor(H + .0004 * f, S / n), 'foz_slate_n', 70)
def foz_tile():
    """Old clay tiles gone brown-black: round covers over hollow channels, u along the eaves."""
    n, S = 512, 1.92; y, x = (np.mgrid[0:n, 0:n] + .5) / n; c8 = x * 8; u = c8 % 1; up = u < .56; H = np.where(up, np.sin(np.clip(u / .56, 0, 1) * math.pi), -.55 * np.sin(np.clip((u - .56) / .44, 0, 1) * math.pi)) * .05; v = (y * 5 + (c8.astype(int) % 2) * .13) % 1; H = H + .012 * v; r = np.random.default_rng(3); t = r.normal(0, 1, (5, 8))[(y * 5).astype(int), c8.astype(int)]; a, f = fbm(n, n, 1.4, 4, 61), fbm(n, n, .7, 50, 62)
    c = np.broadcast_to(hexc('554c45'), (n, n, 3)) * ((1 + .10 * t + .08 * a + .06 * f) * np.where(up, 1, .45) * (.72 + .28 * smooth(0, .12, v)))[..., None]; c = mix(c, .4 * smooth(.6, 2., a), '4a4742'); paint.save(c, 'foz_tile_c', 84); paint.save(nor(H, S / n, .8), 'foz_tile_n', 60)
def foz_pane():
    """4 x 4 window panes: dark room behind old glass, cream curtains drawn aside or closed."""
    n, k = 512, 4; m = n // k; C = np.zeros((n, n, 3), np.float32); r = np.random.default_rng(1891); y, x = (np.mgrid[0:m, 0:m] + .5) / m
    for i in range(k):
        for j in range(k):
            w = [0, .22, .42, .75][(i + 2 * j) % 4]; u = x if (i + j) % 2 else 1 - x; bow = w * (1 - .45 * np.sin(np.clip(1 - y, 0, 1) * math.pi) * (w < .7)); ph = r.uniform(0, 9); fold = .5 + .5 * np.sin(u * 48 / (.4 + bow) + ph); g = smooth(.012, -.012, u - bow); cur = hexc('c9b58d')[None, None] * ((.55 + .45 * fold) * (.62 + .28 * y))[..., None]
            C[i * m:(i + 1) * m, j * m:(j + 1) * m] = hexc('15181b') * (1 + .5 * (1 - y))[..., None] + g[..., None] * cur * .8
    paint.save(C, 'foz_pane_c', 84)
def foz_poster():
    """Eight printed sheets, 4 x 2 upright cells of 1 : 2, all drawn here: coloured waves, tiles, bridge at dusk, tram, street plan, sardines, sound rings, arch."""
    C = np.zeros((1024, 1024, 3), np.float32); y, x = (np.mgrid[0:512, 0:256] + .5) / 256; r = np.random.default_rng(189); put = lambda c, k, col: mix(c, np.clip(k, 0, 1).astype(np.float32), col); e = lambda d: smooth(.008, -.008, d)      # x 0..1, y 0..2 from the foot
    base = lambda col: np.broadcast_to(hexc(col), (512, 256, 3)).astype(np.float32).copy(); disc = lambda a, b, q: e(np.hypot(x - a, y - b) - q); bx = lambda a, b, u, v: e(np.maximum(np.abs(x - (a + b) / 2) - (b - a) / 2, np.abs(y - (u + v) / 2) - (v - u) / 2))
    def lines(c, col, z=.10, n=3): return [c := put(c, bx(.10, .10 + r.uniform(.35, .8), z + .06 * i, z + .025 + .06 * i), col) for i in range(n)][-1]
    def waves():
        c = base('16181c')
        for i, col in enumerate(('1f6f78', '39a0a6', '16181c', '2f8f5b', '16181c', '39a0a6')): c = put(c, e(np.abs(x - .52 - .36 * np.sin(y * 3.1 + i * 1.05) * (.5 + .1 * i)) - .055), col)
        for q, col in ((.30, 'b3261e'), (.22, 'e8c23a'), (.15, 'b3261e'), (.08, 'f0ece0')): c = put(c, disc(.42, .62, q), col)
        return put(c, disc(.68, 1.45, .16) - disc(.68, 1.45, .10), 'e8c23a')
    def tiles():
        c = base('e9e6dc'); u, v = (x * 4) % 1 - .5, (y * 4) % 1 - .5; q = np.hypot(u, v); a = np.arctan2(v, u); c = put(c, e(q - .30 - .10 * np.cos(4 * a)), '24499a'); c = put(c, e(q - .13), 'e9e6dc'); c = put(c, e(np.abs(np.hypot(np.abs(u) - .5, np.abs(v) - .5) - .24) - .035), '24499a'); c = put(c, bx(.12, .88, .78, 1.22), 'f4f1e8'); return put(put(c, bx(.2, .8, 1.04, 1.12), '24499a'), bx(.2, .62, .90, .95), '24499a')
    def bridge():
        c = base('f0a04b') * (1 - .0) ; c = c + (hexc('b8475a') - c) * np.clip(y / 2, 0, 1)[..., None]; c = put(c, disc(.62, 1.02, .17), 'fbe3a6'); c = put(c, e(y - .78), '3b3a63'); [c := put(c, bx(a, a + .035, .70, 1.42), '2a1f33') for a in (.22, .74)]; cable = np.where(x < .24, .92 + 1.9 * x, np.where(x > .757, 1.40 - 1.9 * (x - .757), .96 + 6.4 * (x - .4985) ** 2)); c = put(c, e(np.abs(y - cable) - .010), '2a1f33'); return lines(put(c, e(np.abs(y - .90) - .016), '2a1f33'), 'f3d9b0')
    def tram():
        c = base('9ecbd2'); c = put(c, e(y - .55 - .35 * x), '6c5a50'); c = put(c, bx(.14, .82, .82, 1.42), 'f0b81e'); c = put(c, bx(.14, .82, .82, 1.02), 'f4efe2'); c = put(c, bx(.11, .85, 1.42, 1.49), '7a4a22'); [c := put(c, bx(a, a + .15, 1.12, 1.34), '26343c') for a in (.19, .40, .61)]; [c := put(c, disc(a, .80, .06), '1d1d1f') for a in (.28, .68)]; return lines(c, 'f4efe2')
    def plan():
        c = base('efe8d6'); g = 9.
        for i in range(16): a = r.uniform(0, math.pi); o = r.uniform(-.2, 1.6); c = put(c, e(np.abs(x * math.cos(a) + (y - .6) * math.sin(a) - o * .7) - r.choice([.006, .012, .022])), r.choice(['c9b27a', 'ffffff', 'b9a98c']))
        c = put(c, e(y - .42 - .10 * np.sin(x * 4)), '8fbcd0'); c = put(c, disc(.55, 1.2, .07), 'c4281f'); return put(c, bx(0, 1, 1.80, 2), 'c4281f')
    def fish():
        c = base('c4372b')
        for i in range(7): b = .42 + .22 * i; s = (-1) ** i; u = (x - .48) * s; c = put(c, e(np.hypot(u / .34, (y - b) / .062) * .05 - .05), ('dfe6e6', '5d8fa0', 'e8c23a')[i % 3]); c = put(c, e(np.maximum(np.abs(y - b) - .5 * (np.abs(u + .36) - .0) * (u < -.30), np.abs(u + .38) - .06)), ('dfe6e6', '5d8fa0', 'e8c23a')[i % 3]); c = put(c, e(np.hypot(u - .26, y - b - .012) - .012), '16181c')
        return lines(c, 'f4efe2')
    def rings():
        c = base('1b1a22'); q = np.hypot(x - .5, y - 1.12); c = put(c, e(np.abs((q * 13) % 1 - .5) - .12) * e(q - .44), 'd2a03a'); c = put(c, disc(.5, 1.12, .10), 'b3261e'); return lines(c, 'e9e6dc')
    def arch():
        c = base('d9d3c4'); c = put(c, np.maximum(disc(.5, 1.2, .34), bx(.16, .84, .42, 1.2)), '3a3631'); c = put(c, np.maximum(disc(.5, 1.2, .24), bx(.26, .74, .42, 1.2)), 'a9a190'); c = put(c, bx(0, 1, 1.72, 2), '8e1f1b'); return lines(c, '8e1f1b')
    for i, f in enumerate((waves, tiles, bridge, tram, plan, fish, rings, arch)): C[i // 4 * 512:(i // 4 + 1) * 512, i % 4 * 256:(i % 4 + 1) * 256] = f() * .9
    paint.save(C, 'foz_poster_c', 86)
ALL = [foz_carve, foz_pink, foz_stone, foz_slate, foz_tile, foz_pane, foz_poster]
def make(only=()):
    tex.TEX = TEX; TEX.mkdir(exist_ok=True)
    for f in ALL:
        if f.__name__ in only or not (TEX / f'{f.__name__}_c.webp').exists(): tex.R = np.random.default_rng(37); f(); print('painted', f.__name__, flush=True)
