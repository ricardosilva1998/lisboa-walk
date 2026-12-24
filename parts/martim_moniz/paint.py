# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Surfaces of the place -> tex/<name>_c, _n, _r.webp; painted by rule, no photo pixels. uv run -q --with numpy --with scipy --with pillow python parts/martim_moniz/paint.py [name ...]
SIZE (place.py) = metres one picture covers. calcada, lioz and grass are the finished pictures of other parts, saved smaller."""
import pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; PARTS = HERE.parent
sys.path.insert(0, str(HERE)); from place import SIZE
hexc = lambda h: np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t*t*(3 - 2*t)
def noise(n, cells, seed, octaves=4, fall=.55):
    """Repeating soft noise with about unit spread; cells = patches across the picture."""
    r = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); a = 1.
    for o in range(octaves):
        c = min(int(cells * 2**o), n // 2); g = np.pad(r.normal(size=(c, c)), 2, mode='wrap'); p = (np.arange(n) + .5) / n * c + 1.5; out += a * nd.map_coordinates(g, np.meshgrid(p, p, indexing='ij'), order=2, mode='nearest').astype(np.float32); a *= fall
    return (out - out.mean()) / out.std()
def save(name, c, h=None, rough=None, q=84):
    S = SIZE[name]; n = c.shape[0]; put = lambda a, s, q: Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(TEX / f'{name}_{s}.webp', quality=q); put(c, 'c', q)
    if h is not None: k = n / S / 2; x, y = [(np.roll(h, -1, a) - np.roll(h, 1, a)) * k for a in (1, 0)]; v = np.dstack([-x, -y, np.ones_like(h)]); put(v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5, 'n', 82)
    if rough is not None: put(np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)]), 'r', 80)
def grid(n): p = (np.arange(n, dtype=np.float32) + .5) / n; return np.meshgrid(p, p)      # x, y
def slab():
    """Limestone slabs of 85 cm (58 cm round the jets, SIZE slabf) in a plain square grid, dark open joints, gum, water stains (photos 136, 141, 272)."""
    n, S = 2048, SIZE['slab']; x, y = grid(n); u, v = x*8, y*8; i, j = u.astype(int) % 8, v.astype(int) % 8; r = np.random.default_rng(1); t, w = r.normal(size=(8, 8))[j, i], r.normal(size=(8, 8))[j, i]; d = np.minimum(.5 - abs(u % 1 - .5), .5 - abs(v % 1 - .5))
    a, b, f, g = noise(n, 4, 2), noise(n, 26, 3), noise(n, 160, 4, 3), noise(n, 9, 5); c = hexc('c9c6c0') * (1 + .022*t + .035*a + .03*b + .03*f)[..., None]; c[..., 0] *= 1 + .005*w; c[..., 2] *= 1 - .008*w      # nearly one tone (138); life comes from pits, dirt and joints
    pit = smooth(.6, 1.5, noise(n, 70, 7, 3)) * smooth(.10, .0, d); c += (.45 * pit)[..., None] * (hexc('6e6557') - c)
    c += (.10 * smooth(.6, 2.2, g + .5*b))[..., None] * (hexc('958c7d') - c); c += (.14 * smooth(.035, .0, d + .008*b) * smooth(-1, 1.4, g))[..., None] * (hexc('857b6b') - c); gum = smooth(2.5, 2.9, noise(n, 90, 6, 1)); c += (.45 * gum)[..., None] * (hexc('6b655c') - c)
    hole = smooth(1.75, 2.15, noise(n, 120, 8, 2)) * smooth(-.3, .9, noise(n, 6, 9)); c += (.62 * hole)[..., None] * (hexc('6a6459') - c)
    du, dv = .5 - abs(u % 1 - .5), .5 - abs(v % 1 - .5); J = np.maximum(smooth(.0085, .0045, dv + .0006*b), .8*smooth(.0070, .0035, du + .0006*b)); c += (.80 * J)[..., None] * (hexc('6b655b') - c); save('slab', c, -.0012*hole - .006*J + .0004*f + .0006*b + .0011*t*smooth(.004, .02, d), np.clip(.62 + .05*a + .05*f + .25*J, 0, 1))
def asphalt():
    n = 1024; a, b, f, g = noise(n, 3, 11), noise(n, 18, 12), noise(n, 260, 13, 2), noise(n, 120, 14, 2); c = hexc('5a5855') * (1 + .05*a + .04*b + .15*f + .06*g)[..., None]; c += (.5 * smooth(1.5, 2.4, f))[..., None] * (hexc('8a867e') - c)
    x, y = grid(n); crack = abs(noise(n, 3, 15, 5, .6)); c *= 1 - (.40 * smooth(.022, .004, crack) * smooth(.2, 1.2, a))[..., None]; c += (.18 * smooth(1., 2.2, noise(n, 5, 16)))[..., None] * (hexc('3d3b39') - c); save('asphalt', c, .0016*f + .001*g, np.clip(.86 + .05*f - .05*a, 0, 1))
def sett():
    """Granite cubes of 11 cm in staggered rows."""
    n, S, N = 1024, SIZE['sett'], 28; x, y = grid(n); r = np.random.default_rng(21); a, b, f = noise(n, 3, 22), noise(n, 20, 23), noise(n, 160, 24, 3); v = (y + .0014*b) * N; j = np.floor(v).astype(int) % N; u = (x + .0014*noise(n, 18, 25) + r.uniform(0, 1, N)[j]) * 26
    i = np.floor(u).astype(int) % 26; d = np.minimum(.5 - abs(u % 1 - .5) + .05 * r.normal(size=(N, 26))[j, i] * 0, .5 - abs(v % 1 - .5)); e = d - .035 * (1 + .5 * r.normal(size=(N, 26))[j, i]); on = smooth(.03, .13, e + .012*f); t, h = r.normal(size=(N, 26))[j, i], r.normal(size=(N, 26))[j, i]
    c = hexc('8b8983') * (1 + .11*t + .05*b + .06*f)[..., None]; c[..., 0] *= 1 + .025*h; c[..., 2] *= 1 - .02*h; m = hexc('55503f') * (1 + .10*f + .08*a)[..., None]; c = m + on[..., None] * (c - m); save('sett', c, .012 * smooth(.02, .30, e) + .0012*f + .002*t*on, np.clip(.80 - .16*on*smooth(.2, .45, d) + .04*f, 0, 1))
def oldwall():
    """The stump of the old city wall and the retaining walls (photos 184, 239): rough field stones laid in courses of 30 cm, thick mortar, dark weather streaks, a little old plaster."""
    n, S, R = 1024, SIZE['oldwall'], 30; x, y = grid(n); r = np.random.default_rng(41); a, b, f, g = noise(n, 5, 42), noise(n, 36, 43), noise(n, 180, 44, 3), noise(n, 4, 45, 5, .6)
    v = (y + .006*noise(n, 12, 46) + .0025*b) * R; row = np.floor(v).astype(int) % R; u = (x + .004*noise(n, 40, 47) + r.uniform(0, 1, R)[row]) * 16; i = np.floor(u + .28*np.sin(u*2.3 + row*1.7)).astype(int) % 16
    w = u + .28*np.sin(u*2.3 + row*1.7); d = np.minimum(np.minimum(w % 1, 1 - w % 1) * S / 16, np.minimum(v % 1, 1 - v % 1) * S / R); stone = smooth(.012, .045, d + .012*b)
    base = np.array([hexc(c) for c in ('b4a68c', 'a89a80', 'c2b69e', '9f988a', '968872')])[r.integers(0, 5, (R, 16))[row, i]]; t = r.normal(size=(R, 16))[row, i]
    c = hexc('b9ae97')*(1 + .05*b + .08*f)[..., None]; c += stone[..., None]*(base*(1 + .08*t + .06*b + .07*f)[..., None] - c); pl = smooth(1.3, 1.7, g); c += (.85*pl)[..., None]*(hexc('c6bca6')*(1 + .04*a + .03*f)[..., None] - c)
    run = nd.gaussian_filter(noise(n, 60, 48), (60, .8), mode='wrap'); run /= run.std(); c *= (1 - .20*smooth(.8, 2.2, run + .5*a))[..., None]
    save('oldwall', c, (stone*(.028 + .008*b) + .005*f)*(1 - pl) + .026*pl, np.full((n, n), .93))
def split():
    """The wall fountain: ochre limestone, some blocks pinkish, one even colour each; the split courses are rough in long flat ridges, every third course is smooth (photos 14, 272, 273)."""
    n, S, R, M = 1024, SIZE['split'], 12, 4; x, y = grid(n); r = np.random.default_rng(31); a, b, f, g = noise(n, 4, 32), noise(n, 26, 33), noise(n, 130, 34, 3), noise(n, 9, 35); v = y * R; row = v.astype(int) % R; u = (x + r.uniform(0, 1, R)[row]) * M; i = u.astype(int) % M; fu, fv = u % 1, v % 1
    d = np.minimum(np.minimum(fu, 1 - fu) * S / M, np.minimum(fv, 1 - fv) * S / R); t, h = (r.normal(size=(R, M))[row, i] for _ in range(2)); joint = smooth(.0055, .002, d + .001*b); even = np.isin(row, (1, 4, 7, 10)); rough = (1 - even) * smooth(.004, .016, d)
    crag = nd.gaussian_filter(noise(n, 70, 37, 4, .7), (1.2, 7), mode='wrap') + .35 * nd.gaussian_filter(noise(n, 24, 39), (2, 14), mode='wrap'); crag /= crag.std(); run = nd.gaussian_filter(noise(n, 60, 38), (70, .8), mode='wrap'); run /= run.std()
    c = hexc('bfa488') * (1 + .075*t + .035*a + .02*b + .03*f)[..., None]; c += (.70*smooth(.2, 1.0, h))[..., None] * (hexc('bd9588') - c); c += (.65*smooth(-.2, -1.0, h))[..., None] * (hexc('d3c4a6') - c); c += (.60*smooth(.6, 1.4, t*h))[..., None] * (hexc('a7a299') - c)
    c *= (1 + .035*rough*crag)[..., None]; c += (.20*smooth(1., 2.4, run + .3*g))[..., None] * (hexc('7d5a38') - c); c += (.50*joint)[..., None] * (hexc('6f5638') - c); c += (.10*smooth(1., 2.4, a + .6*g))[..., None] * (hexc('9a9079') - c)
    save('split', c, rough*(.002 + .0025*crag + .0006*f) + .0004*f + .0008*t - .006*joint, np.clip(.70 + .14*rough + .03*f + .1*joint, 0, 1))
def patina():
    """Bronze and steel sheets left out in the rain: brown, green and pale streaks that run down, grey picture that each sheet tints (photos 272, 273)."""
    n = 512; a, b, f = noise(n, 3, 91), noise(n, 16, 92), noise(n, 110, 93, 3); run = nd.gaussian_filter(noise(n, 40, 94), (46, .7), mode='wrap'); run /= run.std(); c = hexc('d8d2c6') * (1 + .07*a + .035*b + .015*f)[..., None]
    c += (.30*smooth(.4, 2.1, run + .5*a))[..., None] * (hexc('6b4a2c') - c); c += (.26*smooth(.5, 1.8, -run + .4*b))[..., None] * (hexc('8fa08e') - c); c += (.28*smooth(1.5, 2.6, b + .3*f))[..., None] * (hexc('4c3a28') - c); save('patina', c, .0003*b, np.clip(.50 + .10*run + .08*b, .2, .95))
def concrete():
    n = 1024; a, b, f, g = noise(n, 3, 41), noise(n, 14, 42), noise(n, 150, 43, 3), nd.gaussian_filter(noise(n, 40, 44), (60, 1), mode='wrap'); g /= g.std(); c = hexc('b3aca0') * (1 + .05*a + .035*b + .025*f)[..., None]; c += (.30 * smooth(.3, 2.3, g + .5*a))[..., None] * (hexc('6d665a') - c); save('concrete', c, .0010*b + .0006*f, np.clip(.86 + .04*f, 0, 1))
def grating():
    n = 256; x, y = grid(n); bar = smooth(.18, .26, abs((x * 16) % 1 - .5)) ; tie = smooth(.40, .46, abs((y * 4) % 1 - .5)); on = np.maximum(bar, tie); c = hexc('08090a') + on[..., None] * (hexc('2a2e30') * (1 + .10*noise(n, 12, 51))[..., None] - hexc('08090a')); save('grating', c, .010*on, np.clip(.30 - .08*on + .1*noise(n, 5, 52), .08, .6), 88)
def tile():
    """Clay roof tiles, seen from the street or from above: rows of 40 cm, rolls of 21 cm."""
    n, S = 1024, SIZE['tile']; x, y = grid(n); r = np.random.default_rng(61); a, b, f = noise(n, 3, 62), noise(n, 20, 63), noise(n, 120, 64, 3); U, W = 10, 5; u, v = x*U, y*W; i, j = u.astype(int) % U, v.astype(int) % W; fu, fv = u % 1, v % 1; roll = np.sqrt(np.clip(1 - ((fu - .5) / .36)**2, 0, 1)); t = r.normal(size=(W, U))[j, i]
    c = hexc('b4674a') * (1 + .10*t + .06*a + .05*b + .06*f)[..., None]; c *= (.50 + .50 * smooth(.0, .5, roll))[..., None]; c *= (1 - .45 * smooth(.10, .0, fv))[..., None]; c += (.30 * smooth(.6, 2., a + .6*b))[..., None] * (hexc('6e5a48') - c); save('tile', c, .055*roll*(1 - .25*fv) + .012*(1 - fv) + .001*f, np.clip(.82 + .04*f, 0, 1))
def louvre():
    n = 256; x, y = grid(n); q = (y * 10) % 1; c = hexc('5b4038') * (.45 + .65 * smooth(.0, .5, q) * smooth(1., .75, q))[..., None] * (1 + .04*noise(n, 10, 71))[..., None]; save('louvre', c, .03 * q, np.full((n, n), .6, np.float32))
def render():
    """The houses' plaster without its yellow cast, so that every house keeps the colour it is given."""
    T = PARTS / 'buildings/tex'; a = np.asarray(Image.open(T / 'plaster_c.webp').convert('RGB'), np.float32) / 255; m = a.mean((0, 1)); low = nd.gaussian_filter(a, (a.shape[0]/28, a.shape[1]/28, 0), mode='wrap'); a = a * (m / low)**.88      # blotches would repeat every 2.6 m on a big wall
    g = (a / m).mean(2, keepdims=True); Image.fromarray((np.clip(.93*(g + .35*(a / m - g)), 0, 1)*255 + .5).astype(np.uint8)).save(TEX / 'render_c.webp', quality=86)
    [(TEX / f'render_{s}.webp').write_bytes((T / f'plaster_{s}.webp').read_bytes()) for s in 'nr' if (T / f'plaster_{s}.webp').exists()]
def borrowed():
    for name, src, px in (('calcada', 'calcada_square/tex/field_{}.webp', 2048), ('lioz', 'calcada_square/tex/lioz_{}.webp', 1024)):
        for s, t in (('c', 'color'), ('n', 'normal'), ('r', 'rough')): i = Image.open(PARTS / src.format(t)).convert('RGB'); i.thumbnail((px, px)); i.save(TEX / f'{name}_{s}.webp', quality=64)
    for s, t in (('c', 'grass'), ('n', 'grass_n')): i = Image.open(PARTS / f'castle/tex/{t}.webp').convert('RGB'); i.thumbnail((512, 512)); i.save(TEX / f'grass_{s}.webp', quality=82)
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True); ALL = [oldwall, patina, slab, asphalt, sett, split, concrete, grating, tile, louvre, render, borrowed]
    for f in ALL:
        if not sys.argv[1:] or f.__name__ in sys.argv[1:]: f(); print(f.__name__, flush=True)
