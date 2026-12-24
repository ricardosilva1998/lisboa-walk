# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All picture maps of the Carmo ruin, painted with numpy (nothing taken from photos). Uses the noise and save helpers of parts/buildings/tex.py. Row 0 is the bottom."""
import math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'buildings'))
import tex
from tex import fbm, smooth, hexc, save
SIZE = dict(ashlar=6.08, rubble=5., crust=3.3, dressed=2.2, worn=3.3, soot=3.3, lime=5., plaster=4., tile=3.44, paving=3., gravel=2.4, grass=1.6, leaded=.9, door=2.3, stone=6.08)     # metres per sheet
def nor(h, size):
    """Normal map from heights in metres."""
    k = h.shape[0] / size / 2; g = [np.clip((np.roll(h, -1, a) - np.roll(h, 1, a)) * k, -1.6, 1.6) for a in (1, 0)]; n = np.stack([-g[0], -g[1], np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def rgba(c, a, name, q=85):
    h, w = a.shape; im = bpy.data.images.new(name, w, h, alpha=True, is_data=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.clip(np.dstack([c, a]), 0, 1).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(tex.TEX / f'{name}.webp'), quality=q); bpy.data.images.remove(im)
def courses(n, size, ch, seed, jitter=.18, cw=.62, off=.028):
    """Coursed blocks: for each pixel its block number and the distance in metres to the nearest joint."""
    r = np.random.default_rng(seed); tex.R = np.random.default_rng(seed + 1); y, x = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) * size / n; y += .010 * fbm(n, n, 1.7, 3); x += .008 * fbm(n, n, 1.6, 6); y %= size; x %= size
    rows = round(size / ch); e = np.arange(rows + 1) * ch; e[1:-1] += r.normal(0, off, rows - 1); row = np.clip(np.searchsorted(e, y) - 1, 0, rows - 1); dz = np.minimum(y - e[row], e[row + 1] - y); dx = np.zeros_like(y); idx = np.zeros(y.shape, int); k = 0
    for i in range(rows):
        q = row == i; m = max(3, round(size / cw)); w = r.uniform(1 - 2.6 * jitter, 1 + 2.6 * jitter, m); c = np.r_[0, np.cumsum(w / w.sum())] * size; s = r.uniform(0, size); u = (x[q] + s) % size; j = np.clip(np.searchsorted(c, u) - 1, 0, m - 1); dx[q] = np.minimum(u - c[j], c[j + 1] - u); idx[q] = k + j; k += m
    return idx, np.minimum(dz, dx), dz, dx, k
def ashlar():
    """Pale limestone in courses of 29 cm, joints washed out, black crust in the joints and in patches larger than one stone (photo 104)."""
    n, S = 2048, SIZE['ashlar']; idx, d, dz, dx, k = courses(n, S, .29, 7); r = np.random.default_rng(3); a, b, f, g = fbm(n, n, 1.8), fbm(n, n, 1.1, 14), fbm(n, n, .7, 70), fbm(n, n, 1.5, 5); t, hue, sink, wear = [r.normal(0, 1, k)[idx].astype(np.float32) for _ in range(4)]
    g2 = fbm(n, n, 1.2, 9); gap = .0025 + .004 * np.clip(b + .6 * wear + .5 * g2, 0, 2.5); joint = smooth(gap + .004, gap * .4, d) * smooth(-1.6, .4, g2 + .5 * wear); chip = smooth(.030, 0, d - .012 * np.clip(g2 + b, 0, 3)) * smooth(-.4, 1.2, g2 + .4 * wear)
    c = hexc('d5cfc3') * (1 + .026 * t + .020 * a + .022 * b + .020 * f)[..., None]; c[..., 0] *= 1 + .004 * hue; c[..., 2] *= 1 - .005 * hue
    crust = np.clip(smooth(1.0, 2.3, .30 * a + .75 * g2 + .55 * b + .3 * t), 0, 1); c += (crust * .27)[..., None] * (hexc('6b675f') - c); lines = smooth(.9, 2.2, g2 + .6 * f) * smooth(.10, .0, dz); c += (lines * .30)[..., None] * (hexc('5c574e') - c); pits = smooth(1.5, 2.4, f + .35 * b); c *= 1 - (.18 * pits)[..., None]
    c += (chip * .08)[..., None] * (hexc('8d8676') - c); c += (joint * np.clip(.36 + .20 * g, .08, .75))[..., None] * (hexc('5a5348') - c)
    h = .0035 * sink - .009 * chip - .010 * joint + .0008 * b + .0006 * f - .003 * pits; save(c, 'ashlar_c', 86); save(nor(h, S), 'ashlar_n', 40)
    q = n // 2; far = c.reshape(q, 2, q, 2, 3).mean((1, 3)); save(far.reshape(q // 2, 2, q // 2, 2, 3).mean((1, 3)), 'far_c', 72)
def scatter(n, size, step, seed, a, b, skip=.2):
    """Single stones lying loose in rows: for each pixel how far it is from its nearest stone (1 = on the edge), and that stone's number."""
    r = np.random.default_rng(seed); m = round(size / step); D = np.full((n, n), 9., np.float32); idx = np.zeros((n, n), int); px = size / n; h = int(1.6 * a[1] / px)
    for k, (i, j) in enumerate((i, j) for i in range(m) for j in range(m)):
        if r.random() < skip: continue
        cy, cx = (i + .5 + r.normal(0, .16)) * n / m, (j + .5 * (i % 2) + r.normal(0, .24)) * n / m; A, B, w = r.uniform(*a) / px, r.uniform(*b) / px, r.normal(0, .22); y, x = np.mgrid[-h:h + 1, -h:h + 1].astype(np.float32); y0, x0 = int(cy), int(cx); u, v = x * math.cos(w) + y * math.sin(w), y * math.cos(w) - x * math.sin(w)
        d = (np.abs(u / A) ** 4 + np.abs(v / B) ** 4) ** .25; at = np.ix_((y0 + np.arange(-h, h + 1)) % n, (x0 + np.arange(-h, h + 1)) % n); near = d < D[at]; D[at] = np.where(near, d, D[at]); idx[at] = np.where(near, k, idx[at])
    return D, idx, m * m
def rubble():
    """Uneven pale stones scattered in a wide bed of brown-grey mortar (photos 269, 470, 357). Stones that touch look like paving, straight rows like brick."""
    n, S = 1024, SIZE['rubble']; tex.R = np.random.default_rng(22); r = np.random.default_rng(23); a, b, f, g = fbm(n, n, 1.7, 3), fbm(n, n, 1.1, 24), fbm(n, n, .7, 80), fbm(n, n, 1.4, 7); D, idx, k = scatter(n, S, .238, 21, (.055, .165), (.045, .108), .10); t, u = [r.normal(0, 1, k)[idx].astype(np.float32) for _ in range(2)]
    stone = smooth(1.12, .84, D + .13 * b + .07 * f + .10 * g + .10 * u); m = hexc('bfb299') * (1 + .06 * a + .05 * b + .05 * f)[..., None]; m += (.35 * smooth(.2, 1.8, g))[..., None] * (hexc('a39782') - m); m += (.40 * smooth(.4, 1.8, a))[..., None] * (hexc('c6bba6') - m)
    c = hexc('d3cbbb') * (1 + .06 * t + .03 * b + .03 * f)[..., None]; br = smooth(1.7, 2.0, fbm(n, n, 1.8, 4) + .08 * b) * smooth(.12, .3, np.abs(((np.mgrid[0:n, 0:n][0] + .5) / n * 84 + .25 * b) % 1 - .5) * 2); c = c + (.75 * br)[..., None] * (hexc('ab7c62') * (1 + .10 * t)[..., None] - c); stone = np.maximum(stone, br); c = m + (stone * np.clip(.80 + .16 * t, .4, 1))[..., None] * (c - m); rim = smooth(.35, .0, np.abs(D + .13 * b + .07 * f - 1.12)); c *= 1 - (.20 * rim * smooth(-1., 1., b + .5 * g))[..., None]; c *= 1 - (.22 * smooth(1.5, 2.4, f + .3 * b))[..., None]
    save(c, 'rubble_c', 80); save(nor(.011 * stone + .003 * b + .002 * f - .004 * smooth(1.5, 2.4, f), S), 'rubble_n', 45)
def rained(name, dark, seed, base='d0cac0', dirty='4b4842'):
    """Cut stone under five centuries of rain: pale grey blocks 66 cm long; soft grey-brown dirt that runs along the length and stops or changes at the joints. dark: how much of it, 0 to 1. Hard black spots look like birch bark: the real black comes from the vertex tones."""
    n, S = 1024, SIZE[name]; tex.R = np.random.default_rng(seed); r = np.random.default_rng(seed + 1); a, b, f, g = fbm(n, n, 1.9, 2), fbm(n, n, 1.2, 12), fbm(n, n, .7, 60), fbm(n, n, 1.7, 4); s, s2 = tex.aniso(n, n, 1.4, 12, 2), tex.aniso(n, n, 1.2, 40, 5)
    y, x = (np.mgrid[0:n, 0:n] + .5) / n; y = y * 5 + .003 * b; k = np.floor(y).astype(int) % 5; j = smooth(.009, .003, (.5 - np.abs(y % 1 - .5)) * .66); col = np.floor(x * 7 + .04 * g).astype(int) % 7; block, tone = r.normal(0, 1, (5, 7))[k, col], r.normal(0, 1, 5)[k]
    c = hexc(base) * (1 + .035 * tone + .025 * block + .03 * a + .02 * b + .02 * f)[..., None]; q = (.75 * s2 + .30 * s + .45 * a + .25 * g + .15 * block) if dark < .4 else (.32 * block + 1.0 * s2 + .45 * s + .35 * a); q = (q - q.mean()) / q.std() + .06 * b; dirt = smooth(1.0, 2.2, q) if dark < .4 else .95 * smooth(-.15, 1.15, q)          # clean stone: a few long runs; sooty stone: whole blocks darker than their neighbours
    c += ((.70 if dark < .4 else .86) * dirt)[..., None] * (hexc(dirty) - c); c += (.30 * smooth(.4, 2.2, .7 * g - .6 * a) * (1 - dirt))[..., None] * (hexc('b8a68a') - c); c += (.60 * j)[..., None] * (hexc('4f4b43') - c); c *= 1 - (.16 * smooth(1.5, 2.4, f + .3 * b))[..., None]
    save(c, f'{name}_c', 82); save(nor(.0008 * b + .0005 * f - .006 * j - .0015 * smooth(1.4, 2.4, f), S), f'{name}_n', 58)
def worn(): rained('worn', .11, 101)
def soot(): rained('soot', .62, 111, dirty='3a3630')
def crust(): rained('crust', .62, 141, 'cab797', '2f2820')          # ochre stone under black crust: the front portal (photo 210)
def lime():
    """Old lime plaster: large pale, pink and grey patches, a few flat stones showing through (photo 357)."""
    n, S = 1024, SIZE['lime']; tex.R = np.random.default_rng(121); r = np.random.default_rng(122); a, a2, b, f, g = fbm(n, n, 1.8, 2), fbm(n, n, 1.8, 2), fbm(n, n, 1.2, 9), fbm(n, n, .8, 40), fbm(n, n, 1.6, 4); c = np.ones((n, n, 3)) * hexc('d5c6af'); c += (.60 * smooth(-.8, 1.7, a + .10 * b))[..., None] * (hexc('ccb69a') - c); c += (.65 * smooth(-.6, 1.6, a2 + .10 * b))[..., None] * (hexc('e4dac6') - c); c += (.45 * smooth(.2, 2.2, g + .15 * b))[..., None] * (hexc('9c8f7b') - c)
    D, idx, k = scatter(n, S, .20, 125, (.05, .10), (.03, .055), .35); show = smooth(1.1, .9, D + .1 * b) * smooth(.9, 1.5, fbm(n, n, 2., 2) + .1 * b); c += (.80 * show)[..., None] * (hexc('dfd4bd') - c); c *= (1 + .012 * b + .018 * f)[..., None]; save(c, 'lime_c', 82); save(nor(.0010 * b + .0006 * f + .0015 * show, S), 'lime_n', 58)
def dressed():
    """Finely cut cream stone of arches, shafts and mouldings: joints across every 55 cm, worn edges."""
    n, S = 1024, SIZE['dressed']; tex.R = np.random.default_rng(31); r = np.random.default_rng(32); a, b, f = fbm(n, n, 1.7), fbm(n, n, 1.1, 10), fbm(n, n, .7, 50); y = (np.mgrid[0:n, 0:n][0] + .5) / n * 4 + .003 * b; k = np.floor(y).astype(int) % 4; d = (.5 - np.abs(y % 1 - .5)) * .55; j = smooth(.006, .002, d) * smooth(-1.4, .8, a + .4 * f)
    c = hexc('cfc7b7') * (1 + .022 * r.normal(0, 1, 4)[k] + .03 * a + .025 * b + .018 * f)[..., None]; crust = smooth(1., 2.4, a + .5 * b); c += (.30 * crust)[..., None] * (hexc('736e64') - c); c += (.55 * j)[..., None] * (hexc('665f53') - c); save(c, 'dressed_c', 84); save(nor(.0006 * b + .0004 * f - .006 * j - .002 * smooth(1.6, 2.4, f), S), 'dressed_n', 45)
def plaster():
    """Lime plaster with faint patches and hairlines; the colour comes from the vertices."""
    n, S = 512, SIZE['plaster']; tex.R = np.random.default_rng(41); a, b, f = fbm(n, n, 1.6), fbm(n, n, 1.2, 8), fbm(n, n, .8, 30); c = np.full((n, n, 3), .93) * (1 + .022 * a + .018 * b + .01 * f)[..., None]; c *= 1 - (.10 * smooth(1.2, 2.4, a + .4 * b))[..., None] * np.array([.8, .95, 1.2]); save(c, 'plaster_c', 82); save(nor(.0013 * b + .0004 * f, S), 'plaster_n', 78)
def paving():
    """Small limestone cubes, worn (calçada of the churchyard and nave paths)."""
    n, S, N = 1024, SIZE['paving'], 32; tex.R = np.random.default_rng(51); r = np.random.default_rng(52); a, b, f = fbm(n, n, 1.8, 2), fbm(n, n, .9, 40), fbm(n, n, 1.5, 5); y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; v = (y + .0015 * a) * N; row = np.floor(v).astype(int) % N; u = (x + .0015 * f) * N + r.uniform(0, 1, N)[row]; col = np.floor(u).astype(int) % N; J = r.normal(0, .05, (3, N, N)); d = np.maximum(np.abs(u % 1 - .5 + J[0, row, col]), np.abs(v % 1 - .5 + J[1, row, col])) + .02 * b; s = smooth(.47, .40, d)
    c = hexc('b3ac9e') * (1 + 1.3 * J[2, row, col] + .03 * b + .05 * a)[..., None]; m = hexc('918a7d'); c = m + s[..., None] * (c - m); save(c, 'paving_c', 82); save(nor(.008 * smooth(.5, .3, d) + .0006 * b, S), 'paving_n', 45)
def gravel():
    n, S = 512, SIZE['gravel']; tex.R = np.random.default_rng(56); a, b, f = fbm(n, n, 1.7), fbm(n, n, .5, 60), fbm(n, n, 1., 12); c = hexc('cdc3ae') * (1 + .015 * a + .10 * b + .015 * f)[..., None]; save(c, 'gravel_c', 80); save(nor(.004 * b, S), 'gravel_n', 62)
def grass():
    n, S = 512, SIZE['grass']; tex.R = np.random.default_rng(61); a, b = fbm(n, n, 1.7), fbm(n, n, .55, 80); w = tex.aniso(n, n, .7, 5, 30); k = np.clip(.5 + .22 * b + .20 * w, 0, 1); c = hexc('3b4a20') + k[..., None] * (hexc('8a9450') - hexc('3b4a20')); c *= (1 + .07 * a)[..., None]; save(c, 'grass_c', 80); save(nor(.006 * (b + w), S), 'grass_n', 62)
def tile():
    """Clay tiles come from the west row's painter; only the red is ours."""
    sys.path.insert(0, str(HERE.parent / 'west')); import west_tex; west_tex.canal('new')
def leaded():
    """Old church glass in a diamond net of lead, dark because the rooms behind are dark (photo 104)."""
    n, S = 512, SIZE['leaded']; r = np.random.default_rng(71); tex.R = r; y, x = (np.mgrid[0:n, 0:n] + .5) / n; N = 6; p, q = (x + y * .5 * 1.) * N, (x - y * .5 * 1.) * N; y2 = y * 4; p, q = x * N + y2, x * N - y2; e = np.minimum(.5 - np.abs(p % 1 - .5), .5 - np.abs(q % 1 - .5)); lead = smooth(.07, .035, e); cell = (np.floor(p).astype(int) * 7 + np.floor(q).astype(int) * 13) % 97; t = r.normal(0, 1, (3, 97))
    c = hexc('2b2e2c') * (1 + .20 * t[0][cell])[..., None]; c[..., 1] *= 1 + .05 * t[1][cell]; c += lead[..., None] * (hexc('5b5a55') - c); g = [.05 * t[1][cell], .05 * t[2][cell]]; nn = np.stack([g[0], g[1], np.ones((n, n))], 2); h = nor(.004 * lead, S) * 2 - 1; nn[..., :2] += h[..., :2]; nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(c, 'leaded_c', 84); save(nn * .5 + .5, 'leaded_n', 80)
def door():
    """Oxblood paint on old boards; panels and studs are shapes (photos 210, 470)."""
    n, S = 512, SIZE['door']; tex.R = np.random.default_rng(81); a, w, f = fbm(n, n, 1.5, 3), tex.aniso(n, n, 1., 8, 4), fbm(n, n, .8, 30); c = hexc('5f1f1a') * (1 + .08 * a + .09 * w + .03 * f)[..., None]; c += (.10 * smooth(.8, 2., a + .5 * w))[..., None] * (hexc('8d6a5c') - c); save(c, 'door_c', 84); save(nor(.0006 * w + .0002 * f, S), 'door_n', 70)
def runs():
    """Rain runs under ledges: a hard black line at the top, below it streaks of very uneven length, darker on some stones (alpha)."""
    n, W = 1024, 2048; tex.R = np.random.default_rng(91); r = np.random.default_rng(92); A = np.zeros((n, W), np.float32); y, x = np.mgrid[0:n, 0:256].astype(np.float32); y = 1 - y / n; x = x / 256 - .5; line = lambda k: np.interp(np.arange(256), np.linspace(0, 255, k), r.normal(0, 1, k)).astype(np.float32)[None]
    for i in range(8):
        a, b = fbm(n, n, 1.5, 3)[:, :256], fbm(n, n, 1., 30)[:, :256]; s = tex.aniso(n, n, 1.1, 30, 4)[:, :256]; c1, c2, c3 = line(6), line(18), line(60); far = [.95, .8, .5, .9, .6, .35, .85, .45][i] * np.clip(.42 + .40 * c1 + .16 * c2 + .06 * c3, .05, 1.)
        block = r.normal(0, 1, (18, 4)); st = block[np.floor(y * 17.9).astype(int), (np.floor(x * 3 + .5 * (np.floor(y * 17.9) % 2)).astype(int)) % 4]; k = smooth(1.05, .10, y / far + .10 * a) * np.clip(.52 + .26 * c2 + .20 * c3 + .22 * s + .12 * st + .08 * b, 0, 1) + .55 * smooth(.050, .008, y + .008 * a + .006 * c2) * smooth(-.6, .7, c1 + .5 * c2)
        A[:, i * 256:(i + 1) * 256] = np.clip(k, 0, 1) * smooth(.5, .44, np.abs(x)) * smooth(1, .92, y) * .74
    rgba(np.broadcast_to(np.array(hexc('2f2d2a')), (n, W, 3)), A, 'runs_c', 68)
def clock():
    """White dial, black Roman hours, blue-grey ring (photo 102)."""
    n = 512; y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; r = np.hypot(x, y); w = np.degrees(np.arctan2(x, y)) % 360; c = np.ones((n, n, 3)) * hexc('b9c0c2'); ink = hexc('22262a')
    strokes = 'I II III IV V VI VII VIII IX X XI XII'.split()
    for h, s in enumerate(strokes, 1):
        d = (w - h * 30 + 180) % 360 - 180; tx = np.radians(d) * .74; tz = (r - .60) / .26; on = (tz > 0) & (tz < 1); pitch = .062; x0 = -(len(s) - 1) * pitch / 2
        for i, ch in enumerate(s):
            q = tx - x0 - i * pitch; m = np.abs(q) < .017 if ch == 'I' else np.abs(np.abs(q) - .034 * tz) < .014 if ch == 'V' else np.abs(np.abs(q) - .034 * np.abs(2 * tz - 1)) < .014; c[on & m] = ink
    for d, l, t in ((178, .50, .035), (348, .78, .025)):
        a = math.radians(d); u, v = x * math.sin(a) + y * math.cos(a), x * math.cos(a) - y * math.sin(a); c[(u > -.12) & (u < l) & (np.abs(v) < t * (1.2 - u / l))] = ink
    c[(r > .90) & (r < .93)] = ink; c[r > .95] = hexc('8f979a'); save(c, 'clock_c', 88)
ALL = [ashlar, rubble, dressed, worn, soot, crust, lime, plaster, paving, gravel, grass, tile, leaded, door, runs, clock]
def paint(only=()):
    """Paints what is missing; only: names to paint again."""
    tex.TEX = HERE / 'tex'; tex.TEX.mkdir(exist_ok=True)
    for f in ALL:
        if f.__name__ in only or not any(tex.TEX.glob(f'{f.__name__}_*')) and not (f is tile and (tex.TEX / 'canal_new_c.webp').exists()): f(); print('painted', f.__name__, flush=True)
if __name__ == '__main__': paint(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ())
