# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture maps of the Jerónimos, painted with numpy (nothing taken from photos). Joints, noise and helpers come from parts/carmo/paint.py and parts/buildings/tex.py. Row 0 is the bottom.
uv run -q --with numpy --with scipy --with pillow python parts/jeronimos/paint.py [-- names to paint again]        without Blender, in a minute; build.py paints what is missing"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 3)[0] + '/tools'); import guard
import importlib.util, math, pathlib, sys
import numpy as np
try: import bpy
except ImportError: import types; bpy = None; sys.modules['bpy'] = types.ModuleType('bpy')
HERE = pathlib.Path(__file__).resolve().parent; _s = importlib.util.spec_from_file_location('carmo_paint', HERE.parent / 'carmo/paint.py'); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
from tex import fbm, smooth, hexc, save, aniso
import tex
if not bpy:                                                          # the same files, written by Pillow
    from PIL import Image
    def _write(a, name, q=88): Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(tex.TEX / f'{name}.webp', quality=q, method=5, exact=True)
    save = tex.save = C.save = _write; C.rgba = lambda c, a, name, q=85: _write(np.dstack([c, np.round(a * 10) / 10]), name, q)      # 10 steps: see-through values are stored without loss, smooth ones cost megabytes
SIZE = dict(C.SIZE, asphalt=4., hedge=1.2, grass=4.8, ashlar=5.76, dressed=2.4, worn=2.4, stone=5.76, paving=3.2, plaster=4., carved=1.3, relief=2.4)
def ashlar():
    """Lioz in courses of 36 cm: white, grey, cream and a few rosy or ochre blocks, thin dark joints, honey stains (photos 1542, 1421: blocks differ by about 8 % in tone)."""
    n, S = 2048, SIZE['ashlar']; idx, d, dz, dx, k = C.courses(n, S, .36, 17, .22, .82, .022); r = np.random.default_rng(5); a, b, f, g = fbm(n, n, 1.8), fbm(n, n, 1.1, 14), fbm(n, n, .7, 80), fbm(n, n, 1.5, 5); t, hue, sink, wear = [r.normal(0, 1, k)[idx].astype(np.float32) for _ in range(4)]; g2 = fbm(n, n, 1.3, 7); v = tex.aniso(n, n, 1.2, 14, 70)
    gap = .0014 + .0014 * np.clip(b + .6 * wear + .4 * g2, 0, 2.5); joint = smooth(gap + .003, gap * .4, d); chip = smooth(.022, 0, d - .010 * np.clip(g2 + b, 0, 3)) * smooth(0, 1.4, g2 + .5 * wear)
    kinds = np.array([hexc(h) for h in ('faf8f1', 'f2ede1', 'dfe0dd', 'eee4d2', 'ebdfd5', 'e5d6bd')]); c = kinds[r.choice(6, k, p=(.34, .27, .17, .13, .06, .03))][idx].astype(np.float32); c *= (1 + .026 * np.clip(t, -1.8, 1.2) + .012 * a + .024 * b + .012 * f + .009 * v)[..., None]; c[..., 2] *= 1 - .004 * hue
    honey = smooth(.4, 2.1, .8 * g + .45 * hue + .45 * b); c += (honey * .24)[..., None] * (hexc('cfae86') - c); grey = smooth(.6, 2.2, .7 * a - .5 * hue + .5 * g2); c += (grey * .22)[..., None] * (hexc('b4b1a9') - c)
    crust = smooth(1.5, 2.6, .35 * a + .8 * g2 + .5 * b + .3 * t); c += (crust * .22)[..., None] * (hexc('77726a') - c); pits = smooth(1.6, 2.5, f + .35 * b); c *= 1 - (.16 * pits)[..., None]
    seam = smooth(.045, .004, np.minimum(dz * .8, dx * 1.3) + .012 * f) * np.clip(.42 + .30 * g2 + .22 * b + .12 * wear, .06, .95); c += (seam * .20)[..., None] * (hexc('b39a74') - c)      # soft dirt along the joints: it is what shows the courses from afar (013)
    c += (chip * .10)[..., None] * (hexc('b0a793') - c); c += (joint * np.clip(.66 + .16 * g, .3, .9))[..., None] * (hexc('847661') - c); c = np.clip(c, 0, 1)
    save(c, 'ashlar_c', 70); save(C.nor(.0003 * sink - .0004 * chip - .0018 * joint + .0002 * b + .00012 * f - .0005 * pits, S), 'ashlar_n', 62); q = n // 4; save(c.reshape(q, 4, q, 4, 3).mean((1, 3)), 'far_c', 74)
def _cut(name, tone, dirt, seed):
    """Finely cut stone of ornament and mouldings: smooth, faint clouds, dirt specks; joints would only confuse on carving."""
    n, S = 1024, SIZE[name]; tex.R = np.random.default_rng(seed); a, b, f, g = fbm(n, n, 1.7), fbm(n, n, 1.1, 12), fbm(n, n, .7, 60), fbm(n, n, 1.5, 6); c = hexc(tone) * (1 + .030 * a + .030 * b + .022 * f)[..., None]
    c += (.22 * smooth(.6, 2.2, g + .4 * b))[..., None] * (hexc('c6b08e') - c); c += (dirt * smooth(.4, 2.3, .7 * a + .7 * b - .3 * g))[..., None] * (hexc('6f6a62') - c); p = smooth(1.5, 2.4, f + .3 * b); c *= 1 - (.18 * p)[..., None]; save(c, f'{name}_c', 84); save(C.nor(.0011 * b + .0007 * f - .0022 * p, S), f'{name}_n', 45)
def dressed(): _cut('dressed', 'f4eee1', .20, 31)
def worn(): _cut('worn', 'e8e2d4', .36, 37)
def carved():
    """Flat tracery of leaves and scrolls (belts, arch bands, bodies of the canopies): drawn as heights, dirt in the hollows."""
    n, S = 1024, SIZE['carved']; r = np.random.default_rng(61); tex.R = np.random.default_rng(62); H = np.zeros((n, n), np.float32); g = np.arange(n, dtype=np.float32)
    def dab(x, y, a, l, w, h):
        k = int(max(l, w)) + 2; ix, iy = np.arange(int(x) - k, int(x) + k), np.arange(int(y) - k, int(y) + k); X, Y = np.meshgrid(ix - x, iy - y); u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); q = 1 - (u / l) ** 2 - (v / w) ** 2; z = h * np.sqrt(np.clip(q, 0, 1)); s = np.ix_(iy % n, ix % n); H[s] = np.maximum(H[s], z)
    for _ in range(900):                                             # small leaves everywhere first, the scrolls grow over them
        x, y, w = r.uniform(0, n), r.uniform(0, n), r.uniform(0, 6.3); [dab(x + 9 * math.cos(w + e), y + 9 * math.sin(w + e), w + e, 15, 5.5, r.uniform(.35, .6)) for e in (-.7, 0, .7)]
    cells = 9
    for i in range(cells):
        for j in range(cells):                                       # one curl with leaves per cell, turning the other way next door
            x, y = (i + .5 + .5 * (j % 2) + r.uniform(-.08, .08)) * n / cells, (j + .5 + r.uniform(-.08, .08)) * n / cells; e = 1 if (i + j) % 2 else -1; a0 = r.uniform(0, 6.3); R = n / cells * r.uniform(.52, .60)
            for t in np.linspace(0, 5.6, 60): q = R * (1 - t / 6.6); dab(x + q * math.cos(a0 + e * t), y + q * math.sin(a0 + e * t), 0, 8 - .5 * t, 8 - .5 * t, .75)
            for t in np.linspace(.2, 4.6, 8): q = R * (1 - t / 6.6); w = a0 + e * t; b = w + e * .9 + r.uniform(-.2, .2); [dab(x + q * math.cos(w) + (14 + 9 * k) * math.cos(b + (k - 1) * .5) * .7, y + q * math.sin(w) + (14 + 9 * k) * math.sin(b + (k - 1) * .5) * .7, b + (k - 1) * .5, 17 - 2 * k, 6.5, .9 - .1 * k) for k in range(3)]
            [dab(x + 9 * math.cos(w), y + 9 * math.sin(w), 0, 8, 8, 1.) for w in np.arange(5) * math.tau / 5]
    a, b = fbm(n, n, 1.6, 3), fbm(n, n, .9, 40); c = hexc('efeade') * (1 + .03 * a + .025 * b)[..., None]; hollow = smooth(.40, .0, H); c += (.34 * hollow)[..., None] * (hexc('9a8f7c') - c); c += (.25 * smooth(.6, 2.2, a + .4 * b))[..., None] * (hexc('b9a27f') - c); save(c, 'carved_c', 84); save(C.nor(.022 * H + .0008 * b, S), 'carved_n', 40)
def relief():
    """The sculpted sheet of relief.py: dirt in the hollows, fine slopes only, as the shapes themselves carry the coarse height."""
    import relief as X; n = X.N; h = X.heights(); tex.R = np.random.default_rng(65); a, b = fbm(n, n, 1.6, 3), fbm(n, n, .9, 40); d = h - X.blur(h, 14); c = hexc('f4f0e6') * (1 + .03 * a + .025 * b)[..., None]; k = np.clip(smooth(.10, -.30, d) * .55 + smooth(.42, .10, h) * .25, 0, .72)
    k[X._R['jerome'][1]:] *= .55; k[X._R['blind'][1]:X._R['blind'][3]] *= .30; k[X._R['urns'][1]:X._R['urns'][3]] *= .65; c += k[..., None] * (hexc('6e6353') - c); save(np.clip(c, 0, 1), 'relief_c', 66); save(C.nor(.040 * np.clip(h - .75 * X.blur(h, 10), -1, 1) + .0004 * b, 2.4), 'relief_n', 22)
def even(c, k=7):
    """Takes the large clouds out of a ground sheet: repeated to the horizon they look like waves."""
    n = len(c); g = c.mean(2); f = np.fft.fft2(g); u = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; low = np.fft.ifft2(f * np.exp(-(u / k) ** 2)).real; return c * (g.mean() / low)[..., None]
def soak():
    """Rain-soaked stone under ledges: mottled grey-black crust that thins out downwards in long soft runs, over the joints (photos 013, 682). One ashlar sheet high, four wide; the top edge is the course at z = 9.36."""
    q = 512; r = np.random.default_rng(91); tex.R = np.random.default_rng(92); idx, d, _, _, k = C.courses(2048, SIZE['ashlar'], .36, 17, .22, .82, .022); idx, d = [np.roll(a, 6 * 2048 // 16, 0)[::4, ::4] for a in (idx, d)]
    run, thin, big, mid, fine = [np.concatenate([f() for _ in range(4)], 1) for f in (lambda: aniso(q, q, 1.5, 7, 7), lambda: aniso(q, q, 1.1, 22, 24), lambda: fbm(q, q, 1.7, 1.5), lambda: fbm(q, q, 1.2, 9), lambda: fbm(q, q, .8, 60))]; y = np.linspace(0, 1, q)[:, None]
    blk = np.concatenate([r.normal(0, 1, k)[idx] for _ in range(4)], 1); f = 2.4 * (y - .66) + .10 * blk + .42 * run + .42 * big + .30 * mid + .10 * thin; a = (smooth(-.5, 1.5, f) * smooth(-1.7, .9, mid + .8 * fine + 1.6 * f) * .58 + .16 * smooth(-1.1, 1., f + .1 * mid)) * smooth(.0, .10, y); a *= 1 + .16 * smooth(.008, .0, np.tile(d, (1, 4)))
    C.rgba(np.clip(hexc('4f4c44') * (1 + .08 * np.tile(big[:, :q], (1, 4)))[..., None], 0, 1), np.clip(a, 0, 1), 'soak_c', 60)
def strokes(n, count, seed, length, width):
    """Short leaves lying in every direction, later ones on top: for each pixel the number of its leaf (-1: none), how high it lies and how far across it is (-1 to 1). No grain in any direction, so nothing ripples in the distance."""
    r = np.random.default_rng(seed); idx = np.full((n, n), -1); H, A = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32); R = int(length[1]) + 2; Y, X = np.mgrid[-R:R + 1, -R:R + 1]; q = np.arange(-R, R + 1)
    for i in range(count):
        x, y = r.integers(0, n, 2); w, l, k = r.uniform(0, math.tau), r.uniform(*length), r.uniform(*width); u, v = X * math.cos(w) + Y * math.sin(w), Y * math.cos(w) - X * math.sin(w); e = v / (k * np.sqrt(np.clip(1 - (u / l) ** 2, 1e-3, 1))); on = (np.abs(u) < l) & (np.abs(e) < 1); at = np.ix_((q + y) % n, (q + x) % n)
        for M, z in ((idx, i), (H, .35 + .65 * i / count), (A, e)): m = M[at]; m[on] = z[on] if isinstance(z, np.ndarray) else z; M[at] = m
    return idx, H, A
def grass():
    """Mown lawn: short blades in all directions, fresh and darker tufts, a little straw (photos 013, 359). Slow patches come from the points of the floor."""
    n, N = 1024, 60000; idx, H, A = strokes(n, N, 55, (6, 15), (1.1, 2.)); r = np.random.default_rng(56); tex.R = np.random.default_rng(57); p, q = fbm(n, n, 1.5, 4), fbm(n, n, 1.1, 24); t = np.append(r.normal(0, 1, N), 0)[idx].astype(np.float32); dry = np.append(r.random(N), 1)[idx] < .05 + .05 * np.clip(q + .5 * p, 0, 3)
    c = hexc('2c3a18') + (H * np.clip(.86 + .13 * t + .10 * q, .3, 1.25))[..., None] * (hexc('6f8f3c') - hexc('2c3a18')); c = np.where(dry[..., None], c + .55 * (hexc('a39c62') - c), c) * (1 + .10 * A + .05 * p)[..., None]; save(np.clip(even(c, 5), 0, 1), 'grass_c', 66); save(C.nor(.010 * H + .002 * A, SIZE['grass']), 'grass_n', 30)
def paving():
    """Small pale limestone cubes, polished by feet."""
    n, S, N = 1024, SIZE['paving'], 32; tex.R = np.random.default_rng(51); r = np.random.default_rng(52); a, b, f = fbm(n, n, 1.8, 2), fbm(n, n, .9, 40), fbm(n, n, 1.5, 5); y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; v = (y + .0025 * a) * N; row = np.floor(v).astype(int) % N; u = (x + .002 * f) * N + r.uniform(0, 1, N)[row]; col = np.floor(u).astype(int) % N; J = r.normal(0, .05, (3, N, N)); d = np.maximum(np.abs(u % 1 - .5 + J[0, row, col]), np.abs(v % 1 - .5 + J[1, row, col])) + .02 * b; s = smooth(.47, .39, d)
    c = hexc('b9b1a2') * (1 + 1.9 * J[2, row, col] + .03 * b + .04 * a)[..., None]; m = hexc('645b4d'); c = m + s[..., None] * (c - m); save(np.clip(even(c), 0, 1), 'paving_c', 82); save(C.nor(.006 * smooth(.5, .32, d) + .0005 * b, S), 'paving_n', 45)
def crust():
    """Grey-black lichen of the west faces (photo 013): clouds that hang down in soft streaks over the joints, never cut at a block. 2 x 3 sheets of the ashlar, see-through elsewhere."""
    q = 512; tex.R = np.random.default_rng(72); H, W = 3 * q, 2 * q; run, big, mid, fine = [np.concatenate([a, a], 0)[:H] for a in (aniso(W, W, 1.5, 6, 4), fbm(W, W, 1.7, 1), fbm(W, W, 1.2, 8), fbm(W, W, .8, 50))]; y = np.linspace(0, 1, H)[:, None]
    env = smooth(.12, .62, y) * smooth(1.0, .90, y) * smooth(1.0, .50, np.abs(np.linspace(-1, 1, W)[None])); f = 1.9 * env - 1.05 + .42 * run + .40 * big + .34 * mid; a = smooth(-.35, 1.15, f) * smooth(-1.6, .8, mid + .9 * fine + 1.5 * f) * np.clip(.58 + .07 * mid + .04 * fine, .4, .74) + .16 * smooth(-.9, .8, f); C.rgba(np.clip(hexc('35332d') * (1 + .10 * mid + .08 * fine)[..., None], 0, 1), np.clip(a, 0, 1), 'crust_c', 62)
def rust():
    """Rust-brown damp that climbs from the foot of the wall, one sheet 11.5 by 2.2 m."""
    tex.R = np.random.default_rng(75); a, b, f = fbm(1024, 1024, 1.7, 2), fbm(1024, 1024, 1.1, 10), fbm(1024, 1024, .8, 60); y = np.linspace(0, 1, 256)[:, None]; g = (a[:256], b[:256], f[:256]); k = smooth(.95, .15, y + .16 * g[0] + .10 * g[1]) * smooth(-1.6, .9, g[0] + .7 * g[1]) * .55; C.rgba(np.clip(hexc('a86a34') * (1 + .12 * g[1] + .08 * g[2])[..., None], 0, 1), k, 'rust_c', 80)
def asphalt():
    """Worn asphalt: pale and dark stones in a grey binder, faint mottling. Patches, cracks and tyre lanes are laid on the floor itself (ground.py), as here they would come back every 4 m."""
    n, S = 1024, SIZE['asphalt']; tex.R = np.random.default_rng(61); b, f, g, h = fbm(n, n, 1.1, 10), fbm(n, n, .1, 170), fbm(n, n, 1.3, 6), fbm(n, n, .3, 90); c = hexc('56575a') * (1 + .035 * b + .10 * f + .05 * h)[..., None]
    c += (.75 * smooth(1.35, 2.2, f + .35 * g))[..., None] * (hexc('a8a399') - c); c += (.60 * smooth(1.4, 2.3, .75 * h - .7 * f))[..., None] * (hexc('232426') - c); c *= (1 - .10 * smooth(.5, 1.8, g + .4 * b))[..., None]; save(np.clip(even(c, 8), 0, 1), 'asphalt_c', 64); save(C.nor(.0016 * f + .0008 * h, S), 'asphalt_n', 24)
def hedge():
    """Clipped box: small glossy leaves packed in all directions, young pale ones on top, little dark between them."""
    n, N = 1024, 15000; idx, H, A = strokes(n, N, 64, (7, 12), (3.2, 5.)); r = np.random.default_rng(65); tex.R = np.random.default_rng(63); p, q = fbm(n, n, 1.4, 4), fbm(n, n, .8, 60); t, hue = [np.append(r.normal(0, 1, N), 0)[idx].astype(np.float32) for _ in range(2)]
    c = hexc('1a2110') + (H * np.clip(.80 + .20 * t + .10 * p, .25, 1.4))[..., None] * (hexc('5d7032') - hexc('1a2110')); c[..., 0] *= 1 + .07 * hue; c *= (1 + .16 * A - .10 * (np.abs(A) < .16) + .04 * q)[..., None]; save(np.clip(even(c, 5), 0, 1), 'hedge_c', 68); save(C.nor(.006 * H + .0015 * A, SIZE['hedge']), 'hedge_n', 24)
def door():
    """Dark brown varnished chestnut of the south portal."""
    n, S = 512, SIZE['door']; tex.R = np.random.default_rng(81); a, w, f = fbm(n, n, 1.5, 3), aniso(n, n, 1., 8, 4), fbm(n, n, .8, 30); c = hexc('7d5230') * (1 + .09 * a + .16 * w + .04 * f)[..., None]; save(c, 'door_c', 84); save(C.nor(.0008 * w + .0002 * f, S), 'door_n', 60)
ALL = [crust, rust, soak, asphalt, hedge, ashlar, dressed, worn, carved, relief, paving, door, C.leaded, C.plaster, grass, C.tile]
def paint(only=()):
    tex.TEX = HERE / 'tex'; tex.TEX.mkdir(exist_ok=True)
    for f in ALL:
        if f.__name__ in only or not any(tex.TEX.glob(f'{f.__name__}_*')) and not (f is C.tile and (tex.TEX / 'canal_new_c.webp').exists()): f(); print('painted', f.__name__, flush=True)
if __name__ == '__main__': paint(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ())
