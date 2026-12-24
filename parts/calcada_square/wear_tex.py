# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the wear on the paving, all with new names in tex/. worn_wave_color (4096, corner; _half 2048, square), worn_plain_color (the same two) and worn_field_color: the accepted pictures with calmer hues, sharper stones and sand or dirt in the joints;
film_color: laid over the waves with the same uv, as alpha: the joints in broken lines, nothing on the stones; marks_color: the corner's decals (lower half) and the atlas of stains, grit, litter and weeds (upper half).
Also cache/wave_stones.npz: where every stone of the waves lies.
python3 tools/slot.py blender -b --factory-startup -P parts/calcada_square/wear_tex.py [-- wave plain field marks]     about 5 min; wear.py calls main() when a picture is missing"""
import math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import base, tex
IDS = HERE / 'cache/wave_stones.npz'
# cells of the upper half: name -> (u, v, width, height), v from the bottom. The two grit strips run on along u: GRIT metres long, GRIT_W wide
CELLS = {'grit_pale': (0, 0, 1, .125), 'grit_dark': (0, .125, 1, .125)}
CELLS |= {n: ((i % 4) / 4, .25 + (i // 4) / 4, .25, .25) for i, n in enumerate(('drink', 'tyre', 'grease', 'dust', 'bush', 'clump0', 'clump1', 'droppings'))}
CELLS |= {n: (i / 8, .75, .125, .125) for i, n in enumerate(('butt0', 'butt1', 'gum0', 'gum1', 'gum2', 'chip0', 'chip1', 'soft'))}
CELLS |= {n: (i / 8, .875, .125, .125) for i, n in enumerate([f'weed{k}' for k in range(6)] + ['flat', 'crack'])}
CELLS = {n: (u, .5 + v / 2, w, h / 2) for n, (u, v, w, h) in CELLS.items()} | {'leaf0': (.5, .375, .25, .125), 'leaf1': (.75, .375, .25, .125)}      # the leaves are the corner's own
GRIT, GRIT_W = 1.6, .20


class Laid(Exception): pass


def laid(stones, name, seeds, *a, **k):
    """What cobbles() knows of an accepted picture when it is about to save it: stones, stone of every pixel, distance to its edge, colour. Runs it again and stops there."""
    real, dash = stones.save, stones.DASH_X
    def catch(*_): at = sys._getframe(1).f_locals; raise Laid({n: at[n] for n in ('S', 'idx', 'sd', 'top', 'c', 'W', 'H')})
    stones.save = catch
    if name == 'field': stones.DASH_X = ()
    try: stones.cobbles(name, seeds, 4096, *a, **k)
    except Laid as e: return e.args[0]
    finally: stones.save, stones.DASH_X = real, dash


def means(q):
    i = q['idx'].ravel(); N = len(q['S']); n = np.maximum(np.bincount(i, minlength=N), 1); return np.stack([np.bincount(i, q['c'][..., k].ravel(), N) / n for k in range(3)], 1)


def crisp(stones, q, rng, tilt, arris):
    """One factor per pixel: every stone a little lighter towards one side, its worn edge paler, here and there."""
    S, idx, sd = q['S'], q['idx'], q['sd']; px = idx.shape[0]; at = (np.arange(px, dtype=np.float32) + .5) / px; g = (rng.normal(0, 1, (len(S), 2)) * tilt[:, None] / np.sqrt(S[:, 3] * S[:, 4])[:, None]).astype(np.float32); out = np.ones_like(sd)
    for k, (size, line) in enumerate(((q['W'], at[None]), (q['H'], at[:, None]))): out += ((line * size - S[:, k].astype(np.float32)[idx] + size / 2) % size - size / 2) * g[:, k][idx]
    return np.clip(out, .7, 1.3) * (1 + arris.astype(np.float32)[idx] * np.exp(-((sd - .0022) / .0017) ** 2) * stones.smooth(-.9, .9, stones.noise(sd.shape, 60, 79)))


def half(c): h = c.shape[0] // 2; return c.reshape(h, 2, h, 2, -1).mean((1, 3))


def wave(stones):
    q = laid(stones, 'wave', stones.wave_seeds, 1, lime=(.592, .532, .441)); S, idx, c, top = q['S'], q['idx'], q['c'], q['top']; np.savez_compressed(IDS, seeds=S.astype(np.float32)); N, rng = len(S), np.random.default_rng(230)
    m = means(q); L = m @ [.2126, .7152, .0722]; h = m / L[:, None]; white = S[:, 5] > .5; gain = np.ones((N, 3))
    for k, even in ((white, .0), (~white, .35)): t = np.median(h[k], 0); gain[k] = (t + .30 * (h[k] - t)) / h[k] * ((np.median(L[k]) / L[k]) ** even)[:, None]      # hue pulled to 30 % of what it was, black stones a third more even in brightness (027)
    gain[~white] *= BLACK; gain[white] *= WHITE; w = white[idx]; c = c * gain.astype(np.float32)[idx] * crisp(stones, q, rng, np.where(white, .035, .05), np.where(white, .07, .13))[..., None]
    fine = stones.noise(w.shape, 5, 80) * np.where(w, .02, .035) + stones.noise(w.shape, 11, 81) * np.where(w, .015, .035); c *= 1 + (fine * top)[..., None]      # hewn faces: grain that survives to 3 m
    big = stones.noise(w.shape, 420, 77) + .4 * stones.noise(w.shape, 60, 78); fill = (1 - top) * np.where(w, .30 + .22 * stones.smooth(-1.2, 1.2, big), .50 + .45 * stones.smooth(-1.1, .7, big))      # sand between the stones: pale lines in the black bands (230), softer ones in the white
    c += fill[..., None] * (np.where(w[..., None], np.array([.180, .163, .135], np.float32), np.array([.285, .262, .215], np.float32)) - c)
    stones.save('worn_wave_color', stones.srgb(c), 80); stones.save('worn_wave_color_half', stones.srgb(half(c)), 68)
    a = half(((1 - top) * (.25 + .75 * stones.smooth(-.7, .6, stones.noise(w.shape, 46, 82))))[..., None])      # joints only, in broken lines (230): lime or soil on whole stones reads as a chequerboard
    for n, a in (('', a), ('_half', half(a))): a = np.round(a[..., 0] * 6) / 6; stones.save(f'film{n}_color', np.dstack([np.ones((*a.shape, 3), np.float32), a]), 40)      # seven steps are enough and keep the file small


def small_stones(stones, name, *a):
    """The plain paving after 018: cream stones, some ochre and brown-pink ones among them, some grey; darker joints."""
    q = laid(stones, name, stones.plain_seeds, *a); S, idx, c, top = q['S'], q['idx'], q['c'], q['top']; rng = np.random.default_rng(18 + a[0]); m = means(q); L = m @ [.2126, .7152, .0722]; h = m / L[:, None]; white = S[:, 5] > .5; N = len(S); t = np.median(h[white], 0); gain = np.ones((N, 3)); u = rng.random(N); v = rng.uniform(.6, 1.25, N)[:, None]
    gain[white] = ((t + .4 * (h - t)) / h)[white] * CREAM; k = P3(u < .045, u < .13, u < .20, u < .25); kinds = np.select([x[:, None] for x in k], [1 - v * np.array([.12, .28, .43]), 1 - v * np.array([.05, .11, .19]), 1 - v * np.array([.22, .20, .17]), 1 - v * np.array([.02, .07, .17])], 1.); gain[white] *= (kinds * np.exp(rng.normal(0, .05, (N, 1))))[white]
    c = c * gain.astype(np.float32)[idx] * crisp(stones, q, rng, np.where(white, .045, .06), np.where(white, .05, .15))[..., None]; w = white[idx]; c *= (1 - .30 * (1 - top) * w)[..., None]; return c


P3 = lambda *k: k
BLACK, WHITE, CREAM = np.array([1.09, 1.13, 1.18]), np.array([.88, .90, .935]), np.array([1.09, 1.045, .93])      # measured in the browser's picture against 230, half way: its light is warmer than that noon's


def plain(stones): c = small_stones(stones, 'plain', 2, 1.25, 1.1, .09); stones.save('worn_plain_color', stones.srgb(c), 70); stones.save('worn_plain_color_half', stones.srgb(half(c)), 63)


def field(stones): stones.save('worn_field_color', stones.srgb(half(small_stones(stones, 'field', 3, 1.6, .75, .09))), 62)


def weed(n, rng, blades, high, lean, wide, dry):
    """A tuft of bent blades from the middle of the cell's foot: colour and alpha, drawn four times too big."""
    m = 4 * n; out = np.zeros((m, m, 3), np.float32); al = np.zeros((m, m), np.float32); y, x = np.mgrid[0:m, 0:m].astype(np.float32) / m
    for _ in range(blades):
        h, l, w = high * rng.uniform(.35, 1), rng.normal(0, lean), wide * rng.uniform(.6, 1.3); x0 = .5 + rng.normal(0, .035); col = np.array([.075, .105, .028]) * rng.uniform(.6, 1.5) if rng.random() > dry else np.array([.30, .25, .12]) * rng.uniform(.6, 1.2)
        t = np.clip(y / h, 0, 1); mid = x0 + l * t ** 1.8; inside = (np.abs(x - mid) < w * (1 - t) ** .7) & (y < h); out[inside] = (col * (.45 + .55 * t[..., None]))[inside]; al[inside] = 1
    f = lambda a: a.reshape(n, 4, n, 4, -1).mean((1, 3)); a = f(al)[..., 0]; c = f(out) / np.maximum(a, 1e-3)[..., None]; c[a < .02] = [.09, .11, .04]; return c, np.clip(a * 1.15, 0, 1)


def growth(n, seed, tufts, stems):
    """Ragged grass and a bush as at the metro wall (018): bent blades in every direction from a wide foot, stems with many narrow leaves. Drawn four times too big."""
    m = 4 * n; out = np.zeros((m, m, 3), np.float32); al = np.zeros((m, m), np.float32); rng = np.random.default_rng(seed)
    def leaf(x, y, ang, l, bend, w, col):
        t = np.linspace(0, 1, 13); a = ang - bend * t; X = x + np.r_[0, np.cumsum(np.cos(a[:-1]))] * l / 12; Y = y + np.r_[0, np.cumsum(np.sin(a[:-1]))] * l / 12
        for i in range(12):
            r = w * (.35 + .65 * min(1, 5 * t[i])) * (1 - t[i]) ** .6; x0, x1, y0, y1 = (int(np.clip(v * m, 0, m)) for v in (min(X[i], X[i + 1]) - r, max(X[i], X[i + 1]) + r + 1 / m, min(Y[i], Y[i + 1]) - r, max(Y[i], Y[i + 1]) + r + 1 / m))
            if x1 <= x0 or y1 <= y0: continue
            gy, gx = np.mgrid[y0:y1, x0:x1] / m; ex, ey = X[i + 1] - X[i], Y[i + 1] - Y[i]; q = np.clip(((gx - X[i]) * ex + (gy - Y[i]) * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); k = np.hypot(gx - X[i] - q * ex, gy - Y[i] - q * ey) < r; out[y0:y1, x0:x1][k] = col * (.40 + .60 * min(1, 1.6 * (Y[i] + .15))); al[y0:y1, x0:x1][k] = 1
    green = lambda: (np.array([.085, .120, .032]) if rng.random() < .75 else np.array([.26, .23, .11])) * rng.uniform(.55, 1.5)
    for cx, wide, high, blades in tufts:
        for _ in range(blades): x = cx + rng.normal(0, wide); lean = np.clip((x - cx) / wide * .35 + rng.normal(0, .35), -1.2, 1.2); leaf(x, .0, math.pi / 2 - lean, high * rng.uniform(.35, 1.1), lean * rng.uniform(.4, 2.2), rng.uniform(.004, .010), green())
    for x, l, lean in stems:
        t = np.linspace(0, 1, 40); X, Y = x + lean * t ** 1.5, l * t; leaf(x, 0, math.atan2(l, lean), math.hypot(l, lean), 0, .007, np.array([.12, .13, .05]))
        for i in range(3, 40):
            for s in (-1, 1):
                if rng.random() < .85: leaf(X[i], Y[i], math.pi / 2 - math.atan(lean / l) + s * rng.uniform(.35, 1.15), l * rng.uniform(.10, .24) * (1.15 - .6 * t[i]), s * rng.uniform(-.2, .9), rng.uniform(.0035, .007), np.array([.115, .165, .050]) * rng.uniform(.55, 1.6))
    f = lambda a: a.reshape(n, 4, n, 4, -1).mean((1, 3)); a = f(al)[..., 0]; c = f(out) / np.maximum(a, 1e-3)[..., None]; c[a < .02] = [.09, .12, .04]; edge = np.minimum(np.arange(n), np.arange(n)[::-1]) > 1; return c, np.clip(a * 1.2, 0, 1) * edge


def marks(stones, px=1024):
    im = bpy.data.images.load(str(base.CORNER / 'tex/decals_color.webp')); im.colorspace_settings.name = 'Non-Color'; own = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(own); out = np.concatenate([own.reshape(px, px, 4), np.zeros((px, px, 4), np.float32)]); sm, noise = stones.smooth, stones.noise; rng = np.random.default_rng(31)
    def put(name, c, a): u, v, w, h = CELLS[name]; out[round(v * 2 * px):round((v + h) * 2 * px), round(u * px):round((u + w) * px)] = np.dstack([np.broadcast_to(stones.srgb(np.asarray(c, float)), (*a.shape, 3)), np.clip(a, 0, 1)])
    def cell(name, seed):
        n = round(CELLS[name][2] * px); y, x = np.mgrid[0:n, 0:n] / n * 2 - 1 + 1 / n; r, t = np.hypot(x, y), np.arctan2(y, x); f = lambda wl, s=0: noise((n, n), n * wl, seed * 10 + s); lob = lambda k, s: (lambda g: sum(g.normal(0, k / j) * np.cos(j * t + g.uniform(0, 6.3)) for j in range(1, 7)))(np.random.default_rng(seed * 10 + s)); return x, y, r, f, lob, sm(.97, .80, r)
    h = px // 8; v = np.abs((np.arange(h) + .5) / h * 2 - 1)[:, None]
    for k, (name, c, wide) in enumerate((('grit_pale', (.215, .197, .165), .24), ('grit_dark', (.060, .053, .043), .32))):      # soil and grit gathered along a line: thick here, gone there, single grains beside it
        e = lambda wl, s: noise((4, px), (4, wl * px), 500 + 20 * k + s)[:1]; g = noise((h, px), 2.2, 510 + 20 * k); g2 = noise((h, px), 14, 511 + 20 * k); side = np.arange(h)[:, None] / h * 2 - 1 - .16 * e(.13, 1) - .08 * e(.03, 2)
        a = np.exp(-(np.abs(side) / (wide * np.clip(.75 + .55 * e(.16, 3), .12, 1.6))) ** 1.6) * np.clip(.62 + .5 * e(.22, 4) + .22 * g2, 0, 1); a = sm(.22, .80, a + .20 * g + .16 * g2 - .06) * (.75 + .25 * sm(-.8, .8, g)) + .8 * sm(1.7, 2.3, g + .5 * g2) * sm(1, .5, np.abs(side)); put(name, np.array(c) * (1 + .16 * g + .10 * g2)[..., None], a * sm(1, .86, v))
    # a spilled drink: thin film with a darker rim, drops thrown to one side
    x, y, r, f, lob, w = cell('drink', 41); d = .40 + lob(.22, 1) + .035 * f(.10) - np.hypot(x + .12, y); a = sm(0, .03, d) * (.30 + .10 * f(.2, 1)) + .34 * np.exp(-((d - .02) / .022) ** 2)
    for _ in range(22): p, q = rng.uniform(.2, .85), rng.normal(.4, .55); s = rng.uniform(.008, .05) * (1.2 - p); a = np.maximum(a, .5 * sm(s * 1.2, s * .8, np.hypot((x - p * math.cos(q)) * rng.uniform(.8, 1.2), y - p * math.sin(q))))
    put('drink', (.060, .042, .028), a * w)
    x, y, r, f, lob, w = cell('tyre', 42); n = len(x); g = noise((n, n), (n / 28, n * .8), 421) + .5 * noise((n, n), (n / 60, n / 4), 422); put('tyre', (.030, .030, .032), sm(.1, 1.6, g + .5 * f(.3)) * sm(1, .45, np.abs(x)) * sm(.95, .4, np.abs(y)) * .75)      # rubber rubbed off on a kerb: streaks along u
    x, y, r, f, lob, w = cell('grease', 43); a = np.zeros_like(r)      # grease: many round drops that ran together
    for _ in range(46): p, q, s = abs(rng.normal(0, .36)), rng.uniform(0, 6.3), .012 * math.exp(rng.exponential(.8)); a = 1 - (1 - a) * (1 - rng.uniform(.25, .6) * sm(s * 1.15, s * .75, np.hypot(x - p * math.cos(q), y - p * math.sin(q)) + .008 * f(.04)))
    put('grease', (.040, .034, .028), a * w)
    x, y, r, f, lob, w = cell('dust', 44); g = f(.018); put('dust', np.array([.23, .21, .175]) * (1 + .15 * g)[..., None], (sm(-.3, 1.6, f(.45) + .5 * f(.12, 2)) * (.55 + .12 * g) + .8 * sm(2.0, 2.5, g + .5 * f(.06, 3))) * sm(1.05, .35, r + lob(.2, 4)) * w)      # dust and single grains
    put('bush', *growth(px // 4, 91, [(.5, .10, .22, 60)], [(.5 + d, l, s) for d, l, s in ((-.05, .93, -.10), (.0, .97, .05), (.05, .86, .16), (-.09, .72, -.26), (.09, .66, .30), (.02, .80, -.03), (-.03, .58, -.36), (.06, .50, .36))]))
    put('clump0', *growth(px // 4, 92, [(.44, .13, .62, 130), (.66, .07, .42, 50), (.22, .06, .34, 36)], [])); put('clump1', *growth(px // 4, 93, [(.50, .16, .40, 120), (.36, .05, .66, 34), (.76, .06, .30, 34)], [(.55, .80, .10)]))
    x, y, r, f, lob, w = cell('droppings', 47); a = np.zeros_like(r); c = np.ones((*r.shape, 3)) * (.62, .61, .56)
    for _ in range(9):
        p, q, s = abs(rng.normal(0, .42)), rng.uniform(0, 6.3), rng.uniform(.03, .095); X, Y = x - p * math.cos(q), y - p * math.sin(q); d = np.hypot(X * rng.uniform(.7, 1), Y) + .018 * f(.05) + s * (.20 * np.cos(2 * np.arctan2(Y, X) + 7 * q) + .13 * np.cos(3 * np.arctan2(Y, X) + 3 * q) + .5 * f(.09, 3) * .3); a = np.maximum(a, .85 * sm(s * 1.1, s * .85, d)); c[d < s * .36] = (.13, .12, .09)
        for _ in range(4): z = rng.uniform(1.2, 2.6) * s; e = rng.uniform(0, 6.3); a = np.maximum(a, .7 * sm(.016, .009, np.hypot(X - z * math.cos(e), Y - z * math.sin(e))))
    put('droppings', c, a * w)
    for k in (0, 1):      # cigarette ends, trodden flat: 25 mm by 8 mm in a cell of 32 mm
        x, y, r, f, lob, w = cell(f'butt{k}', 49 + k); t = .25 - .5 * k; X, Y = x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t); c = np.where((X < -.12)[..., None], (.42, .24, .10), (.62, .59, .52)) * (1 + .10 * f(.05))[..., None]; c[X > .62 + .05 * f(.1, 1)] = (.06, .055, .05); put(f'butt{k}', c * (1 - .45 * np.clip(np.abs(Y) / .26, 0, 1) ** 2)[..., None], sm(.29, .23, np.abs(Y) + .02 * f(.08, 2)) * sm(.80, .75, np.abs(X)))
    for k in range(3): x, y, r, f, lob, w = cell(f'gum{k}', 51 + k); put(f'gum{k}', np.array([(.040, .038, .035), (.075, .070, .064), (.36, .335, .30)][k]) * (1 + .12 * f(.06))[..., None], sm(.06, -.06, r - .70 - lob(.055, 1)) * (.90 + .05 * f(.2, 3)) * w)
    for k in (0, 1):      # a broken arris: dirt-coloured shell with a sharp and a soft side
        x, y, r, f, lob, w = cell(f'chip{k}', 55 + k); d = .60 + lob(.20, 1) + .05 * f(.10) - np.hypot(x * .75, y * 1.6); put(f'chip{k}', np.array([.085, .074, .058]) * (1 + .9 * sm(-.1, .5, y) + .15 * f(.04))[..., None], sm(0, .05, d) * .92 * w)
    x, y, r, f, lob, w = cell('soft', 57); put('soft', (.060, .055, .036), sm(.95, .0, r + .10 * f(.25)) ** 1.5 * .8 * w)      # what gathers under a weed
    put('flat', (1, 1, 1), np.ones((px // 8, px // 8)))
    x, y, r, f, lob, w = cell('crack', 58); n = len(x); e = lambda wl, s: noise((4, n), (4, wl * n), 580 + s)[:1]; path = .16 * e(.5, 1) + .07 * e(.12, 2); gap = np.maximum(.025 + .03 * e(.2, 3), .012) + .035 * sm(.25, .0, np.abs(x - .25)) ; side = path + .55 * (x - .25) + .05 * e(.1, 4)      # a slab broken across, with a branch, filled with dirt (122)
    a = np.maximum(sm(.02, -.01, np.abs(y - path) - gap * (1 + .2 * f(.05, 5))), sm(.02, -.01, np.abs(y - side) - .022) * (x > .2)); put('crack', np.array([.060, .052, .041]) * (1 + .25 * f(.03, 6))[..., None], a * .95)
    for k, a in enumerate(((22, .80, .20, .020, .1), (30, .62, .26, .018, .3), (16, .92, .15, .022, .15), (34, .55, .30, .016, .5), (12, .45, .28, .045, .0), (40, .90, .22, .017, .25))): put(f'weed{k}', *weed(px // 8, np.random.default_rng(70 + k), *a))
    stones.save('marks_color', out, 74)


ALL = dict(wave=wave, plain=plain, field=field, marks=marks)


def main(stones, what=tuple(ALL)):
    stones.HERE = HERE; (HERE / 'cache').mkdir(exist_ok=True)
    for n in what: ALL[n](stones)


if __name__ == '__main__': a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; main(base.load()['stones'], a or tuple(ALL))
