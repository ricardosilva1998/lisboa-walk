# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All picture maps of the Torre de Belém, painted with numpy (nothing taken from photos). Row 0 is the bottom. Noise, courses and save come from parts/carmo and parts/buildings.
weather.webp: one sheet for all big walls (SHEETS): what age did to every single stone, by its place. The wall colour is multiplied by 2 x its value."""
import math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'carmo')]
import importlib.util
spec = importlib.util.spec_from_file_location('carmo_paint', HERE.parent / 'carmo/paint.py'); CP = importlib.util.module_from_spec(spec); spec.loader.exec_module(CP)
import tex
from tex import fbm, aniso, smooth, hexc, save
nor = CP.nor
def courses(n, size, ch, seed, jitter, cw, off, true=1):
    """true > 1: joints that many times straighter."""
    idx, d, dz, dx, k = CP.courses(n, size * true, ch * true, seed, jitter, cw * true, off * true); return idx, d / true, dz / true, dx / true, k
SIZE = dict(wall=6.4, trim=2.4, crust=2.4, skirt=3.2, floor=4., deck=2., rail=1., timber=1., sand=3., steps=3., rock=2., cobble=3.)
PX, AW, AH = 50, 4096, 2048
def slabs(name, idx, k):
    """Which slab every spot belongs to, for near.js: there each slab of the ground gets its own tone, however often the picture repeats. Two bytes per spot: slab, and 1 where a slab began in the picture before."""
    n = 256; q = idx.shape[0] // n; i = idx[q // 2::q, q // 2::q]; own = np.random.default_rng(99).permutation(k)[i] % 251; over = (i == i[:, :1]) & (np.arange(n) > n // 2); np.stack([own, over], 2)[::-1].astype(np.uint8).tofile(HERE / 'tex' / f'{name}_id.bin')
def _sheets():
    from bastion import RIM
    S, x = {}, 8
    for k, a in zip('ENWS', (0, 90, 180, 270)):
        w = math.radians(a); d = (round(math.cos(w)), round(math.sin(w))); S['low' + k] = (6.8 * d[0], 6.8 * d[1], a, -6.8, 6.8, -8.7, 14.25, x, 8); x += 688
    for i, (k, a) in enumerate(zip('ENWS', (0, 90, 180, 270))): w = math.radians(a); d = (round(math.cos(w)), round(math.sin(w))); S['up' + k] = (6. * d[0], 6. * d[1], a, -6., 6., 12.3, 19.45, 2768 + 612 * (i % 2), 8 + 368 * (i // 2))
    S['loggS'] = (0., -7.9, 270, -6.75, 6.75, 3.1, 6.75, 2768, 760); x = 8      # front of the arcade
    for k, a, b, z0, z1 in [(f'wall{i}', a, b, -9.1, -1.1) for i, (a, b) in enumerate(zip(RIM, RIM[1:]))] + [('door', (12.6, -2.8), (6.8, -3.), -9.1, -1.1), ('gate', (-6.8, -3.), (-12.6, -3.1), -9.1, -1.1), ('blockE', (12.6, 1.6), (12.6, 7.2), -10.4, -4.88), ('blockN', (12.6, 7.2), (6.8, 7.2), -10.4, -4.88)]:
        x = 8 if k == 'door' else x; n = math.dist(a, b); S[k] = (*a, math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1])), 0., n, z0, z1, x, 1580 if k[0] in 'dgb' else 1166); x += round(n * PX) + 12
    return S
SHEETS = _sheets()
def horizontal(n, beta, k, lo): return aniso(n, n, beta, k, lo).T
def stonework():
    r = np.random.default_rng(1514); n, S = 2048, SIZE['wall']; return courses(n, S, .32, 1514, .20, .74, .034)
def wall():
    """Coursed limestone, split faces full of thin level cracks, joints filled with pale mortar (photos 40, 196, 212)."""
    n, S = 2048, SIZE['wall']; idx, d, dz, dx, k = stonework(); r = np.random.default_rng(5); tex.R = np.random.default_rng(6); a, b, f, g = fbm(n, n, 1.8), fbm(n, n, 1.2, 14), fbm(n, n, .75, 80), fbm(n, n, 1.5, 6); t, sink, rough, worn = [r.normal(0, 1, k)[idx].astype(np.float32) for _ in range(4)]
    cr = horizontal(n, 1.25, 7, 26); cr2 = horizontal(n, 1.0, 5, 60); d = d + .007 * b + .003 * f - .020 * smooth(.9, 1.9, a + .8 * b) - .022 * smooth(.075, .02, dz + dx) * smooth(-.3, 1.2, b); joint = smooth(.014, .005, d); lip = smooth(.034, .008, d) * (1 - joint)
    crack = smooth(1.9, 2.7, cr + .35 * f) * smooth(.2, 1.4, rough + .6 * g) * (1 - joint); p2 = fbm(n, n, .9, 40); pit = np.maximum(smooth(1.3, 2.3, f + .5 * b), .9 * smooth(1.25, 1.9, p2 + .35 * b) * smooth(-.8, .9, worn + .5 * g)) * (1 - joint); open_ = joint * smooth(.3, 1.5, g + .5 * worn)
    c = hexc('dccdb2') * (1 + .018 * t + .035 * a + .035 * b + .030 * f + .016 * cr2 + .02 * g)[..., None]; c[..., 2] *= 1 - .004 * t
    c += (lip * .16)[..., None] * (hexc('a89b84') - c); c += (.74 * joint)[..., None] * (hexc('968a74') * (1 + .08 * f)[..., None] - c); c += (.50 * open_)[..., None] * (hexc('6a6050') - c); c += (.34 * crack)[..., None] * (hexc('5a5348') - c); c += (.38 * pit)[..., None] * (hexc('857b69') - c)
    h = .0045 * sink + (.0030 + .0016 * rough) * b + .0013 * f + .0022 * cr2 * (1 - joint) + .0025 * g - .010 * joint - .008 * open_ - .007 * lip - .006 * crack - .0055 * pit; save(c, 'wall_c', 78); save(nor(h, S), 'wall_n', 38); return c
def cut(name, dark, seed):
    """Finely cut stone after five centuries of salt wind; dark: share under black crust with grey lichen spots."""
    n, S = 1024, SIZE[name]; tex.R = np.random.default_rng(seed); a, b, f, g = fbm(n, n, 1.7, 2), fbm(n, n, 1.15, 14), fbm(n, n, .7, 60), fbm(n, n, 1.5, 5); cr = horizontal(n, 1.2, 6, 14); crack = smooth(1.4, 2.2, cr + .3 * f); pit = smooth(1.5, 2.4, f + .5 * b); s = aniso(n, n, 1.1, 5, 3)
    c = hexc('d8cab0') * (1 + .03 * a + .03 * b + .025 * f)[..., None]; c += (.5 * crack)[..., None] * (hexc('5d564b') - c); c += (.42 * pit)[..., None] * (hexc('6d6557') - c); v_ = aniso(n, n, 1.0, 9, 8); pore = smooth(1.1, 2.0, fbm(n, n, .45, 150)); c += (.30 * pore)[..., None] * (hexc('7d7463') - c); h = .0016 * b + .0009 * f + .0012 * a - .004 * crack - .004 * pit - .0016 * pore
    q = .30 * g + .55 * b + .60 * v_ + .30 * f; e = np.quantile(q, 1 - dark); black = smooth(e - .9, e + 2.0, q); grey = smooth(e - 3.2, e + 1.0, q); lich = smooth(1.2, 1.9, fbm(n, n, 1.0, 22)) * black
    c += ((.30 + .55 * dark) * grey)[..., None] * (hexc('8d8574') - c); c += ((.18 + .35 * dark) * black)[..., None] * (hexc('57534b') - c); c += (.35 * lich)[..., None] * (hexc('a9a497') - c); save(c, f'{name}_c', 84); save(nor(h + .0008 * black * f, S), f'{name}_n', 56)
def skirt():
    """Sloping foot between high and low water: brown weed, black joints, pale salt."""
    n, S = 1024, SIZE['skirt']; idx, d, dz, dx, k = courses(n, S, .32, 77, .2, .8, .02, 2.5); r = np.random.default_rng(78); a, b, f, g = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 16), fbm(n, n, .7, 60), fbm(n, n, 1.5, 6); t = r.normal(0, 1, k)[idx]; j = smooth(.015, .004, d + .005 * b)
    lip = smooth(.05, .012, d) * (1 - j); c = hexc('857c6e') * (1 + .24 * t + .06 * a + .09 * b + .08 * f)[..., None]; c += (.45 * smooth(.2, 1.6, g + .6 * b))[..., None] * (hexc('4a4336') - c); c += (.40 * smooth(1.0, 2.0, a + .7 * b))[..., None] * (hexc('3f4231') - c); c += (.35 * smooth(1.2, 2.1, f + .5 * b))[..., None] * (hexc('b3a78f') - c); c += (.30 * lip)[..., None] * (hexc('4b453a') - c); c += (.85 * j)[..., None] * (hexc('15130f') - c); save(c, 'skirt_c', 82); save(nor(.006 * b + .002 * f - .020 * j - .006 * lip + .006 * t, S), 'skirt_n', 38)
def floor():
    n, S = 1024, SIZE['floor']; idx, d, dz, dx, k = courses(n, S, .5, 87, .25, 1.1, .03, 4); slabs('floor', idx, k); r = np.random.default_rng(88); a, b, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 16), fbm(n, n, .7, 60); t, h = r.normal(0, 1, k)[idx], r.random(k)[idx]; j = smooth(.008, .003, d)
    c = hexc('c9bfad') * (1 + .07 * t + .03 * a + .03 * b + .025 * f)[..., None]; c = np.where((h < .2)[..., None], c * np.array([1.0, .95, .87]), np.where((h > .85)[..., None], c * np.array([.84, .86, .88]), c)); c += (.55 * j)[..., None] * (hexc('6f675a') - c); save(c, 'floor_c', 82); save(nor(.0012 * b + .0006 * f - .004 * j, S), 'floor_n', 56)
def wood(name, base, dark, n_boards, seed, worn=.0):
    n, S = 512, SIZE[name]; tex.R = np.random.default_rng(seed); r = np.random.default_rng(seed); g = aniso(n, n, 1.0, 14, 5); g2 = aniso(n, n, .8, 10, 30); f = fbm(n, n, .8, 40); a = fbm(n, n, 1.6, 2); x = (np.arange(n) + .5) / n * n_boards; i = np.floor(x).astype(int); e = np.minimum(x % 1, 1 - x % 1)[None] * S / n_boards; t = r.normal(0, 1, n_boards)[i][None]
    j = smooth(.007, .003, e) * np.ones((n, 1)); c = hexc(base) * (1 + .09 * t + .10 * g + .06 * g2 + .05 * a + .03 * f)[..., None]; c += (.45 * smooth(1.0, 2.2, g + .4 * g2))[..., None] * (hexc(dark) - c)
    if worn: c += (worn * smooth(.5, 1.8, a + .6 * g))[..., None] * (hexc('9d9384') - c)
    c += (.85 * j)[..., None] * (hexc('17130f') - c); save(c, f'{name}_c', 82); save(nor(.0010 * g + .0006 * g2 - .006 * j, S), f'{name}_n', 56)
def ground():
    n, S = 1024, SIZE['sand']; tex.R = np.random.default_rng(61); a, b, f, g = fbm(n, n, 1.8, 2), fbm(n, n, 1.0, 24), fbm(n, n, .5, 120), fbm(n, n, 1.4, 6); yy, xx = np.mgrid[0:n, 0:n] / n; rip = .04 * np.sin(math.tau * (23 * yy + 3 * xx) + 1.5 * a + .9 * g) * smooth(-.9, .9, g + .3 * b); shell = smooth(2.3, 2.9, f + .3 * b); c = hexc('a39580') * (1 + .012 * a + .04 * b + .07 * f + .008 * g + .04 * rip)[..., None]; c += (.6 * shell)[..., None] * (hexc('d8d0c0') - c); c += (.5 * smooth(1.9, 2.6, -f + .2 * g))[..., None] * (hexc('5a4c3a') - c); save(c, 'sand_c', 82); save(nor(.0025 * g + .003 * b + .0008 * f + .0045 * rip, S), 'sand_n', 32)
    S = SIZE['steps']; idx, d, dz, dx, k = courses(n, S, .5, 63, .22, 1.2, .0, 4); slabs('steps', idx, k); r = np.random.default_rng(64); a, b, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 16), fbm(n, n, .7, 60); t = r.normal(0, 1, k)[idx]; w_ = r.random(k)[idx]; j = smooth(.022, .006, d + .007 * b); c = hexc('a29c8f') * (1 + .03 * t + .015 * a + .03 * b + .03 * f)[..., None]; c = np.where((w_ < .13)[..., None], c * np.array([.88, .89, .90]), np.where((w_ > .82)[..., None], c * np.array([1.0, .98, .95]), c)); c += (.50 * smooth(.2, 1.7, a + .5 * b))[..., None] * (hexc('7f7766') - c); c += (.85 * j)[..., None] * (hexc('453f34') - c); c += (.5 * smooth(.9, 1.9, fbm(n, n, 1.1, 20) + .4 * f))[..., None] * (hexc('b09c78') - c); q_ = fbm(n, n, 1.3, 7); worn = smooth(.05, .0, d) * smooth(-.2, 1.2, q_ + .3 * b); c += (.45 * worn)[..., None] * (hexc('8d816c') - c); c += (.55 * smooth(.9, 2.0, q_ + .4 * b + .2 * f))[..., None] * (hexc('6f6a55') - c); c += (.45 * smooth(1.4, 2.2, fbm(n, n, 1.0, 30) + .3 * f))[..., None] * (hexc('4e4a40') - c); save(c, 'steps_c', 82); save(nor(.0009 * b + .0007 * f - .004 * j, S), 'steps_n', 56)
    n, S = 512, SIZE['rock']; tex.R = np.random.default_rng(66); a, b, f = fbm(n, n, 1.6, 2), fbm(n, n, 1.1, 10), fbm(n, n, .7, 40); c = hexc('403f3b') * (1 + .20 * a + .16 * b + .12 * f)[..., None]; c += (.5 * smooth(.6, 1.8, a + .4 * b))[..., None] * (hexc('20211e') - c); c += (.35 * smooth(1.3, 2.2, f + .4 * b))[..., None] * (hexc('75726a') - c); save(c, 'rock_c', 80); save(nor(.011 * b + .0045 * f, S), 'rock_n', 56)
def carved():
    """The carved band round the door: heights from carving.py, dirt in its hollows, pale worn ridges."""
    import carving
    _, _, H = carving.band(carving.DOOR, .29); A = carving.sheet(H); n = 1024; tex.R = np.random.default_rng(171); a, b, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 14), fbm(n, n, .7, 80); deep = np.clip((carving.blur(A, 60) - A) / .022, 0, 1); high = np.clip((A - carving.blur(A, 60)) / .02, 0, 1); ground = smooth(.012, .003, A)
    c = hexc('cfc2a9') * (1 + .04 * a + .04 * b + .035 * f + .05 * high)[..., None]; c += (.62 * deep)[..., None] * (hexc('5a5245') - c); c += (.72 * ground)[..., None] * (hexc('4a4339') - c); c += (.30 * smooth(.8, 2., a + .5 * b))[..., None] * (hexc('8d8574') - c); save(c, 'carved_c', 82); save(nor(A, 1.5), 'carved_n', 62)
def cobble():
    """Bed of loose stones at low tide, 4 to 40 cm: pale, blue-grey and weedy ones on dark gravel (photos 32, 152)."""
    n, S = 1024, SIZE['cobble']; r = np.random.default_rng(152); tex.R = np.random.default_rng(153); a, b, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 14), fbm(n, n, .6, 90)
    c = hexc('2b2a26') * (1 + .10 * a + .10 * b + .16 * f)[..., None]; h = .006 * f + .004 * b; H = h.copy()
    cols = [hexc(x) for x in ('55534d', '45443f', '6b675d', '3f4142', '3f3d30', '504a3f', '2f2f2d')]
    for k, lo, hi in ((5200, .012, .028), (900, .03, .06), (130, .07, .15)):      # small ones first, large ones on top
        for _ in range(k):
            rad = r.uniform(lo, hi) / S * n; q = r.uniform(.6, 1.); w = r.uniform(0, math.pi); y0, x0 = r.uniform(0, n, 2); m = int(rad * 1.35) + 2; iy, ix = int(y0), int(x0); yy, xx = np.mgrid[-m:m + 1, -m:m + 1]; yy, xx = yy + iy - y0, xx + ix - x0
            u, v = (xx * math.cos(w) + yy * math.sin(w)) / rad, (-xx * math.sin(w) + yy * math.cos(w)) / rad / q; w_ = np.sort(r.uniform(0, math.tau, int(r.integers(5, 8)))); d = np.maximum.reduce([(u * math.cos(x) + v * math.sin(x)) / r.uniform(.68, 1.) for x in w_] + [np.hypot(u, v) / 1.22])      # angular: cut straight on five to seven sides
           
            I = np.ix_((iy + np.arange(-m, m + 1)) % n, (ix + np.arange(-m, m + 1)) % n); inn = smooth(1.02, .92, d)[..., None]; slope = r.uniform(-.45, .45, 2); top = np.clip(1.6 * (1 - d), 0, 1) ** .6 * (1 + slope[0] * u + slope[1] * v); sh = smooth(1.35, .95, d)[..., None] * (1 - inn); c[I] *= 1 - .45 * sh      # shade in the gap round the stone
            col = cols[min(6, int(r.exponential(2.2)))] * r.uniform(.8, 1.12) * (.80 + .20 * top[..., None]) * (1 + .06 * f[I] + .05 * b[I])[..., None]; c[I] = c[I] * (1 - inn) + col * inn; z = rad / n * S * .75 * top + .003 * b[I]; H[I] = H[I] * (1 - inn[..., 0]) + z * inn[..., 0]
    c += (.40 * smooth(.3, 1.6, a + .5 * b))[..., None] * (hexc('33321f') - c); save(c, 'cobble_c', 74); save(nor(.6 * H, S), 'cobble_n', 44)
# ---------- the weather sheet
def drip(Y, Z, y, w, z, ln, s, nz):
    """Dark run: starts at z under y, gets lost after ln metres; nz bends and tears it."""
    x = np.abs(Y - y + .05 * nz) / w; h = (z - Z) / ln; return s * smooth(1.15, .35, x) * smooth(-.01, .04, h) * smooth(1.05, .15, h + .16 * nz)
def weather(tile):
    idx, dj, *_, k = stonework(); n = idx.shape[0]; S = SIZE['wall']; A = np.ones((AH, AW, 3), np.float32) * .5; F = np.ones((AH, AW, 3), np.float32) * hexc('d2c6b0'); r = np.random.default_rng(1755)
    tex.R = np.random.default_rng(12); N1, N2, N3, N4 = fbm(AH, AH, 1.7, 6), fbm(AH, AH, 1.2, 40), aniso(AH, AH, 1.1, 7, 40), fbm(AH, AH, 1.5, 16); small = tile.reshape(256, 8, 256, 8, 3).mean((1, 3)); lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    def side(name): return name[-1] if name[:3] in ('low', 'log', 'up' + name[-1]) else {'wall0': 'W', 'wall1': 'S', 'wall2': 'S', 'wall3': 'E', 'wall4': 'E', 'door': 'N', 'gate': 'N'}.get(name, 'N')
    for q, (name, (_, _, _, y0, y1, z0, z1, x, y)) in enumerate(SHEETS.items()):
        w, h = round((y1 - y0) * PX), round((z1 - z0) * PX); Y, Z = np.meshgrid(y0 + (np.arange(w) + .5) / PX, z0 + (np.arange(h) + .5) / PX); i, j = np.floor(Z / S * n).astype(int), np.floor(Y / S * n).astype(int); I = idx[i % n, j % n]; rep = j // n + ((I == idx[i % n, 0]) & (j % n > n // 2))      # a stone that runs over the edge of the sheet stays one stone
        H = np.random.default_rng(100 + q).random((8, 8, k, 4)); T = H[i // n % 8, rep % 8, I]; t, u, v, s_ = T[..., 0], T[..., 1], T[..., 2], T[..., 3]; cut_ = lambda N: N[(37 * q) % 900:(37 * q) % 900 + h, (91 * q) % 900:(91 * q) % 900 + w]; a, b, s, g = cut_(N1), cut_(N2), cut_(N3), cut_(N4); f = side(name)
        jm = smooth(.022, .007, dj[i % n, j % n]); m = np.ones((h, w, 3)) * (1 + .25 * (t - .5) + .07 * a + .08 * g)[..., None]; hue = lambda lo, hi, c: np.where(((u >= lo) & (u < hi))[..., None], np.array(c), 1)
        low = smooth(-2.5, -6, Z) if name[:3] == 'low' else np.zeros_like(Z); m *= hue(0, .10, (1.14, 1.13, 1.11)) * hue(.10, .24, (.80, .82, .85)) * hue(.24, .38, (1.02, .94, .80)) * hue(.38, .44, (.66, .66, .66)) * hue(.44, .50, (.99, .93, .84)); m *= 1 + (np.array([1.0, .90, .70]) - 1) * (np.clip(.20 * low + .25 * smooth(.6, 1.8, g + .5 * a), 0, 1))[..., None]
        dark = np.zeros_like(Z); R = lambda lo, hi: r.uniform(lo, hi)
        clump_ = .25 + .75 * smooth(-.7, .6, g - .4 * a)
        def run_(c, w, z, ln, st): return drip(Y, Z, c, w, z, ln, st, .6 * s + .25 * a)
        if name[:3] == 'low':                      # thin sharp runs that start at joints, in clumps; large parts stay clean (photos 29, 104, 109, 172)
            clump = .25 + .75 * smooth(-.6, .5, g + .5 * a); ne = 1.25 if f in 'NE' else 1.
            for _ in range(34): dark += run_(R(y0, y1), R(.025, .09), 11.4 if R(0, 1) < .6 else .32 * round(R(-3, 10) / .32), R(1.5, 8.) * ne, R(.6, 1.2) * ne)
            for _ in range(150): dark += run_(R(y0, y1), R(.012, .045), .32 * round(R(-7.5, 11.) / .32), R(.25, 1.4), R(.4, 1.1))
            dark *= clump
            for _ in range(11): dark += run_(R(-6, 6), R(.05, .16), 11.4 if R(0, 1) < .7 else 6.2, R(5, 13), R(.9, 1.4))
            for _ in range(45): dark += run_(R(y0, y1), R(.03, .12), 10.8, R(.4, 2.6), R(.5, 1.2))
            for _ in range(16): dark += run_(R(-1.5, 1.5) if f != 'S' else R(-6.5, 6.5), R(.025, .10), 2.2, R(.8, 5.), R(.6, 1.3))      # under the balconies and the loggia
            if f in 'ENW':
                for c in (-5.6, 5.6): dark += run_(c * .93 + R(-.2, .2), .22, 4.5, 8, R(.5, .9))
            dark += .25 * smooth(-3.9, -6.5, Z) * smooth(.0, 1.0, s + .4 * g)
            if f == 'S': m *= (1 - smooth(3.15, 3.3, Z) * smooth(6.5, 6.4, Z) * (.64 + .14 * smooth(3.6, 5.8, Z)))[..., None] * (1 + (np.array([1., .92, .80]) - 1) * (smooth(3.15, 3.3, Z) * smooth(6.5, 6.4, Z))[..., None])      # the wall inside the gallery lies in deep shade
            reach = 7.4 + 1.5 * np.sin(Y * 1.7 + q) + 1.1 * np.sin(Y * 4.1 + 2 * q) + .5 * a; cov = smooth(reach - .8, 11.0, Z) * smooth(12.5, 12.2, Z); dark += (.42 if f in 'NE' else .28) * smooth(-.22, .30, cov - (.06 + .94 * v))
            dark += .85 * smooth(10.4, 11.4, Z) * smooth(12.25, 12.05, Z) + .45 * smooth(12.0, 12.2, Z) * smooth(12.95, 12.8, Z) * smooth(-.2, 1.2, g + .5 * b)
            for c in [R(y0, y1) for _ in range(24)]: dark += clump_ * drip(Y, Z, c, R(.03, .20), -3.8, R(.6, 4.2) * (1.35 if f in 'NE' else 1), R(.35, 1.2) * (1.5 if f in 'NE' else .8), s)
            if f == 'S': dark += sum(drip(Y, Z, c, .2, 7.6, .6, .5, s) for c in np.arange(-6, 6.1, .8)) + .35 * smooth(6.2, 6.7, Z) * smooth(7.0, 6.7, Z)
        elif name == 'loggS':
            dark += sum(drip(Y, Z, c + R(-.15, .15), R(.03, .13), 6.75, R(.4, 2.4), R(.5, 1.1), s) for c in np.arange(-6.6, 6.7, .34)) + .3 * smooth(.2, 1.3, g + .6 * a) + .45 * smooth(6.45, 6.75, Z) * smooth(-.3, 1., g + .4 * b)
        elif name[:2] == 'up':
            for c in np.arange(-5.8, 5.9, .42): dark += drip(Y, Z, c + R(-.2, .2), R(.07, .26), 18.45, R(.6, 4.5), R(.35, 1.2), s)
            for c in (-5.3, 5.3): dark += drip(Y, Z, c, .75, 17.6, 5, .8, s)
            dark += .75 * smooth(18.7, 18.9, Z) * smooth(-1., .6, g + .4 * b) + .3 * smooth(13.4, 12.6, Z)
        else:
            top = -5.35 if name[:5] == 'block' else -3.8
            if name[:5] == 'block': dark += .22 * smooth(-.8, .8, g + .5 * a) + sum(drip(Y, Z, R(y0, y1), R(.02, .10), top, R(1.0, 4.0), R(.7, 1.4), s) for _ in range(int((y1 - y0) * 5)))      # as black as the tower (photos 29, 109)
            for c in np.arange(y0, y1, .5): dark += drip(Y, Z, c + R(-.2, .2), R(.08, .24), top, R(.4, 2.6), R(.2, .95), s)
            dark += .75 * smooth(top + .1, top + .45, Z) * (smooth(-2.35, -2.5, Z) if name[:5] != 'block' else 1) * smooth(-.2, 1.1, g + .4 * b + (.4 if f == 'N' else 0)); 
        if name[:3] == 'low' or name[:4] == 'wall' or name in ('door', 'gate'):      # shield battlements: pale like the wall, black on the top edge and in patches, each one its own (photos 32, 40, 104)
            z_, pit_ = (14.18, 1.82) if name[:3] == 'low' else (-1.15, 2.03); own = r.random(60)[np.floor((Y - y0) / pit_ * 1.9).astype(int)]; mer = smooth(z_ - 1.30, z_ - 1.15, Z); dark += mer * ((.35 + .95 * own) * smooth(z_ - .16 - .34 * own, z_ - .02, Z + .10 * g + .05 * s) + (.25 + .9 * own) * smooth(.7, 1.9, g + .6 * a + .4 * s))
        crust = np.clip(dark * (.45 + .9 * s_) * (1 + .5 * jm) + .22 * jm * (.4 + u) + (.20 if f in 'NE' else .12) * smooth(.3, 1.9, g + .5 * b), 0, 1.15) * (.80 + .20 * smooth(-1, 1, b)); m += (np.clip(.86 * crust, 0, .92))[..., None] * (np.array([.105, .112, .122]) - m)
        if name != 'loggS' and name[:2] != 'up':       # the tide mark: a level ochre band, then sharply nearly black rough stone (photos 104, 172)
            tide = -8.05 + .03 * b; oc = smooth(tide + .65, tide + .45, Z + .08 * g); m *= 1 + (np.array([1.08, .90, .60]) - 1) * (.85 * oc)[..., None]
            wet = smooth(tide + .03, tide - .03, Z + .025 * s); m += (.93 * wet)[..., None] * (np.array([.11, .11, .09]) * (1 + .5 * b + .3 * g)[..., None] - m)
        m = np.clip(m, .02, 2)
        e = np.pad(m, ((4, 4), (4, 4), (0, 0)), 'edge') / 2; A[y - 4:y + h + 4, x - 4:x + w + 4] = e; yy, xx = (np.arange(-4, h + 4) + .5) / PX + z0, (np.arange(-4, w + 4) + .5) / PX + y0; base = small[(np.floor(yy / S * 256).astype(int) % 256)[:, None], (np.floor(xx / S * 256).astype(int) % 256)[None]]; F[y - 4:y + h + 4, x - 4:x + w + 4] = np.clip(np.where((c := lin(base) * e * 2) < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 9) ** (1 / 2.4) - .055), 0, 1)
    save(A, 'weather', 86); save(F.reshape(AH // 2, 2, AW // 2, 2, 3).mean((1, 3)), 'far_c', 80)
def pave():
    """Only the ground's slabs: build.py -- --pave"""
    tex.TEX = HERE / 'tex'; floor(); ground()
def paint(far=False):
    tex.TEX = HERE / 'tex'; tex.TEX.mkdir(exist_ok=True); c = wall(); weather(c); save(c.reshape(512, 4, 512, 4, 3).mean((1, 3)), 'far_tile_c', 82)
    if far: return
    cut('trim', .12, 21); cut('crust', .60, 22); skirt(); floor(); ground(); cobble(); carved(); wood('deck', '6e655a', '332c24', 14, 31, .35); wood('rail', '40291f', '211510', 1, 32, .55); wood('timber', '5b4636', '2c2019', 4, 33)
