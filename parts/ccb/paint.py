# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All picture maps of the CCB, painted with numpy (nothing taken from photos). Noise and save helpers from parts/buildings/tex.py, normal() from parts/carmo/paint.py. Row 0 is the bottom."""
import pathlib, sys
import math, bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'buildings')]
import tex, importlib.util
from tex import fbm, smooth, hexc, save, aniso
_s = importlib.util.spec_from_file_location('carmo_paint', HERE.parent / 'carmo/paint.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); nor = _m.nor
SIZE = dict(split=8.96, smooth=8.96, slab=6., plain=2., calc=7.5, ramp=8.96, lawn=6., bed=3., street=3., sett=3., stripe=3., pool=11., gravel=4., fins=.56, path=3., pat=8., stain=3., hedge=2., roses=2., asphalt=4., kerb=4., ballast=2., tiles=2.8, shield=3.)      # metres per sheet
# stone seen in photos 6 and 453: mostly pale cream and grey, some rose, some ochre, a few lilac grey; (colour, share)
STONE = [('dad4cb', 30), ('d0c9c1', 22), ('dac9be', 14), ('cfbab0', 12), ('cbab9f', 7), ('d8c7a4', 8), ('beb6b1', 7)]
def tones(r, shape, flat=1.):
    p = np.array([s for _, s in STONE], float); c = np.stack([hexc(h) for h, _ in STONE])[r.choice(len(p), shape, p=p / p.sum())]; mean = (np.stack([hexc(h) for h, _ in STONE]) * (p / p.sum())[:, None]).sum(0)
    return (mean + (c - mean) * flat + r.normal(0, .018, (*shape, 1))) * [.98, .955, .915]
def small(name, k):
    """Smaller copy of a map for the far version."""
    im = bpy.data.images.load(str(tex.TEX / f'{name}_c.webp')); n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[..., :3]; q = n // k; save(a.reshape(k, q, k, q, 3).mean((1, 3)), f'far_{name}_c', 78); bpy.data.images.remove(im)
def pale(c, k=.72, g=1.03):
    """Greyer and a little lighter: the real lioz is less brown than its colour tables, seen in the walk's light beside photos 9, 11, 12."""
    l = c.mean(-1, keepdims=True); return (l + k * (c - l)) * g
def hued(n_, seed):
    """A colour cast per block that hardly changes its brightness: pink, ochre, cream, grey, rust."""
    h = np.array([(1.075, .965, .945), (1.055, 1.0, .885), (1.03, 1.01, .965), (.965, .995, 1.035), (1.10, .95, .875)]); h /= (h @ [.3, .6, .1])[:, None]
    return h[np.random.default_rng(seed).choice(5, n_, p=[.32, .10, .22, .26, .10])]
def split():
    """Rough split lioz: courses of 56 cm, blocks of 112 cm in running bond, a small square hole at every second course joint pair, moved by half a block each time.
    The face is broken in ragged level ledges 4 to 6 cm high. Their shade from above is painted in: relief alone vanishes 15 m off, in the photos it does not (6, 11, 12)."""
    n, S = 2048, SIZE['split']; tex.R = np.random.default_rng(1); r = np.random.default_rng(2); a, b, f, g = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 20), fbm(n, n, .75, 90), fbm(n, n, 1.4, 9); y, x = (np.mgrid[0:n, 0:n] + .5) / n
    row = (y * 16).astype(int); u = x * 8 + .5 * (row % 2); col = np.floor(u).astype(int) % 8; dz = (.5 - np.abs(y * 16 % 1 - .5)) * .56; dx = (.5 - np.abs(u % 1 - .5)) * 1.12; d = np.minimum(dz, dx); j = np.maximum(smooth(.0095, .0040, dz), .65 * smooth(.0055, .0020, dx))
    ledge = aniso(n, n, 1.5, 3.2, 110).T; lump = fbm(n, n, 1.9, 60); fine = aniso(n, n, 1.2, 1.8, 260).T; rough = r.uniform(.65, 1.15, (16, 8))[row, col]; hgt = (.0042 * ledge + .0036 * lump + .0014 * fine) * rough * smooth(0, .035, d)
    fall = np.roll(hgt, 1, 0) - np.roll(hgt, -1, 0); fall /= fall.std(); slit = smooth(1.0, 2.6, -fall)      # above 0: the face looks up and catches light
    c = tones(r, (16, 8), .17)[row, col] * (1 + .012 * a + .02 * f)[..., None]; vein = smooth(.6, 2.0, g + .6 * b); c += (.08 * vein)[..., None] * (hexc('b08a76') - c); c *= (1 + r.normal(0, .012, (16, 8)))[row, col][..., None]
    c *= (1 + .13 * np.clip(fall, -2.4, 1.3))[..., None]; c += (.62 * slit)[..., None] * (c * [.50, .44, .39] - c); c += (.93 * j)[..., None] * (hexc('38312a') - c); hole = np.zeros((n, n), bool)
    for k in range(4):
        q = np.abs(x * 8 - .25 - .5 * (k % 2) - np.round(x * 8 - .25 - .5 * (k % 2))) * 1.12 < .072; e = np.abs(y * 16 - (k * 4 + 2) - (.09 if k % 2 else -.09)) * .56 < .072; hole |= q & e
    c = pale(c, .88, 1.21) * hued((16, 8), 5)[row, col] * [.974, 1.0, 1.031]; c[hole] = hexc('0c0a08'); save(c, 'split_c', 82); save(nor(hgt - .010 * j - .03 * hole, S), 'split_n', 50); small('split', 512)
def smooth_():
    """The same stone, sawn: caps, low walls, inside of the terraces."""
    n, S = 1024, SIZE['smooth']; tex.R = np.random.default_rng(11); r = np.random.default_rng(12); a, b, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 14), fbm(n, n, .7, 60); y, x = (np.mgrid[0:n, 0:n] + .5) / n; row = (y * 16).astype(int); u = x * 8 + .5 * (row % 2); d = np.minimum((.5 - np.abs(y * 16 % 1 - .5)) * .56, (.5 - np.abs(u % 1 - .5)) * 1.12); j = smooth(.009, .004, d)
    c = tones(r, (16, 8), .35)[row, np.floor(u).astype(int) % 8] * (1 + .02 * a + .025 * b + .02 * f)[..., None]; c += (.4 * j)[..., None] * (hexc('776d62') - c); c = pale(c, .55, 1.08) * (1 + .45 * (hued((16, 8), 6)[row, np.floor(u).astype(int) % 8] - 1)) * [.98, 1., 1.03]; c += (.22 * smooth(.5, 2.0, .8 * b + .6 * f))[..., None] * (hexc('a88478') - c); save(c, 'smooth_c', 82); save(nor(.0005 * b + .0003 * f - .003 * j, S), 'smooth_n', 45); small('smooth', 256)
def slabs(n, S, rows, cols, seed, flat=.42):
    r = np.random.default_rng(seed); tex.R = np.random.default_rng(seed + 1); a, b, f = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 14), fbm(n, n, .7, 60); y, x = (np.mgrid[0:n, 0:n] + .5) / n; row = (y * rows).astype(int); u = x * cols + r.uniform(0, 1, rows)[row]; d = np.minimum((.5 - np.abs(y * rows % 1 - .5)) * S / rows, (.5 - np.abs(u % 1 - .5)) * S / cols); j = smooth(.006, .002, d)
    c = tones(r, (rows, cols), flat)[row, np.floor(u).astype(int) % cols] * (.985 + .008 * a + .012 * b + .035 * f)[..., None]; c += (.5 * j)[..., None] * (hexc('6f665b') - c); return c * [1.025, .965, .93], .0006 * b + .0004 * f - .003 * j
def slab(): S = SIZE['slab']; c, h = slabs(1024, S, 12, 6, 21, .85); save(pale(c, .45, 1.08) * [1., 1., 1.02], 'slab_c', 84); save(nor(h, S), 'slab_n', 45); small('slab', 256)
def plain():
    """Fine pale limestone without joints: plinths, posts, copings, benches (photos 490, 606)."""
    n, S = 512, SIZE['plain']; tex.R = np.random.default_rng(23); a, b, f = fbm(n, n, 1.7, 2), fbm(n, n, .9, 16), fbm(n, n, .5, 80); c = hexc('d8d3cc') * (1 + .008 * a + .012 * b + .03 * f)[..., None]; g = np.abs(fbm(n, n, 1.5, 7)); c *= (1 - .13 * smooth(.10, .02, g) * smooth(.1, 1., b))[..., None]; save(c, 'plain_c', 84); save(nor(.00012 * b + .0002 * f, S), 'plain_n', 45); small('plain', 128)
def cubes(n, S, N, seed):
    """Small hand-cut stones in wavy rows: number of the stone, how far from its joint (0 at the joint, 1 on top)."""
    tex.R = np.random.default_rng(seed); r = np.random.default_rng(seed + 1); y, x = (np.mgrid[0:n, 0:n] + .5) / n; v = (y + .045 / N * 8 * np.abs((x * N / 8) % 1 - .5)) * N; row = np.floor(v).astype(int) % N; u = x * N + r.uniform(0, 1, N)[row]; col = np.floor(u).astype(int) % N; J = r.normal(0, .05, (3, N, N)); d = np.maximum(np.abs(u % 1 - .5 + J[0, row, col]), np.abs(v % 1 - .5 + J[1, row, col])); return J[2, row, col], smooth(.49, .425, d)
def fans(n, S, seed, g=1.):
    """Hand-cut stones of 9 cm laid in arcs 1.25 m wide (photo 12): number of the stone, how far from its joint."""
    r = np.random.default_rng(seed); W = S / 6; y, x = (np.mgrid[0:n, 0:n] + .5) / n * S; f = np.floor(x / W).astype(int); u = x / W % 1 - .5; N = round(S / .1 * g); v = (y + .34 * W * (1 - 4 * u * u) + (f % 2) * .05) / S * N; row = np.floor(v).astype(int) % N; k = round(13 * g); w = (u + .5) * k + r.uniform(-.5, .5, (6, N))[f % 6, row]; col = np.clip(np.floor(w), 0, k).astype(int)
    J = r.normal(0, .07, (3, 6, N, k + 1)); d = np.maximum(np.abs(w % 1 - .5 + J[0, f % 6, row, col]), np.abs(v % 1 - .5 + J[1, f % 6, row, col])); return r.normal(0, .06, (6, N, k + 1))[f % 6, row, col], smooth(.50, .39, d)
def calc():
    """White limestone cubes with black basalt squares and stone bands every 7.5 m (photo 12)."""
    n, S = 2048, SIZE['calc']; t, s = fans(n, S, 31); y, x = (np.mgrid[0:n, 0:n] + .5) / n * S; b = fbm(n, n, 1.2, 12); f = fbm(n, n, .7, 80); a = fbm(n, n, 1.7, 2)
    P = S / 8; k = np.floor(y / P).astype(int); X = x - .5 * P * (k % 2); black = (np.abs((X / P) % 1 - .5) * P < .15) & (np.abs((y / P) % 1 - .5) * P < .15); c = np.where(black[..., None], hexc('35383b'), hexc('d2cbbf')) * (1 + 1.2 * t + .03 * a + .02 * b)[..., None]; c = hexc('6f675a') + s[..., None] * (c - hexc('6f675a')); h = .007 * s + .0005 * b
    band, bh = slabs(n, S, 15, 6, 34, 1.); band = pale(band, .7, 1.12); edge = np.minimum(np.minimum(x, S - x), np.minimum(y, S - y)); q = edge < .24; turn = (np.minimum(x, S - x) < .24); c = np.where(q[..., None], np.where(turn[..., None], np.swapaxes(band, 0, 1), band), c); h = np.where(q, .007 + np.where(turn, bh.T, bh), h); save(c, 'calc_c', 84); save(nor(h, S), 'calc_n', 50); small('calc', 512)
def ramp():
    """Seven metres across: slabs with two cobbled strips (photo 11)."""
    n, S = 2048, SIZE['ramp']; c, h = slabs(n, S, 16, 8, 41, .8); y, x = (np.mgrid[0:n, 0:n] + .5) / n; k = 58; u, v = (x + y) * k, (x - y) * k; r = np.random.default_rng(43); t = r.normal(0, .06, (k, k))[np.floor(u).astype(int) % k, np.floor(v).astype(int) % k]; s = smooth(.47, .40, np.maximum(abs(u % 1 - .5), abs(v % 1 - .5)))      # small setts laid as a diagonal net
    q = (np.abs(x - .34) < .075) | (np.abs(x - .66) < .075); g = hexc('4f4942') + s[..., None] * (hexc('9d968c') * (1 + t)[..., None] - hexc('4f4942')); c = np.where(q[..., None], g, pale(c, .62, 1.04)); save(c, 'ramp_c', 82); save(nor(np.where(q, .009 * s, h + .007), S), 'ramp_n', 50); small('ramp', 256)
def street():
    n, S = 1024, SIZE['street']; t, s = cubes(n, S, 46, 51); a, f = fbm(n, n, 1.7, 2), fbm(n, n, .7, 60); c = hexc('8b8272') + s[..., None] * (hexc('c6bfb1') * (1 + 1.3 * t + .04 * a + .02 * f)[..., None] - hexc('8b8272')); save(c, 'street_c', 82); save(nor(.008 * s + .0004 * f, S), 'street_n', 45); small('street', 256)
def sett():
    """Grey granite cobbles of the tram bed (photo 9)."""
    n, S = 1024, SIZE['sett']; t, s = cubes(n, S, 24, 57); f = fbm(n, n, .7, 60); c = hexc('4b4640') + s[..., None] * (hexc('a0988c') * (1 + 1.8 * t + .05 * f)[..., None] - hexc('4b4640')); save(c, 'sett_c', 82); save(nor(.008 * s + .0004 * f, S), 'sett_n', 45); small('sett', 128)
def stripe():
    """Black limestone cubes of the bands round the pool (photo 606)."""
    n, S = 512, SIZE['stripe']; t, s = cubes(n, S, 40, 61); c = hexc('5b5750') + s[..., None] * (hexc('5a5c5f') * (1 + 2 * t)[..., None] - hexc('5b5750')); save(c, 'stripe_c', 80); save(nor(.004 * s, S), 'stripe_n', 45); small('stripe', 128)
def pool():
    """Shallow water over pale stone with a green film, stirred by the jets (photos 606, 665)."""
    n, S = 1024, SIZE['pool']; tex.R = np.random.default_rng(62); a, b, f = fbm(n, n, 2.2, 2), fbm(n, n, 2.0, 9), fbm(n, n, 2.6, 20); w = fbm(n, n, 2.6, 30); k = smooth(-1.8, 2.0, .9 * a + .3 * b); c = hexc('6c8440') + (.6 * k + .2)[..., None] * (hexc('c6c86c') - hexc('6c8440')); c *= (1 - .05 * smooth(.3, 1.6, b - .4 * a))[..., None]; net = np.exp(-14 * w * w) + .6 * np.exp(-14 * f * f); save(c * (.975 + .06 * net)[..., None], 'pool_c', 82); save(nor(.003 * f + .002 * w + .012 * b, S), 'pool_n', 70); small('pool', 128)
def lawn():
    n, S = 2048, SIZE['lawn']; tex.R = np.random.default_rng(61); a, b, g = fbm(n, n, 1.7, 2), fbm(n, n, .45, 150), fbm(n, n, 1.2, 7); w = aniso(n, n, .6, 5, 120); k = np.clip(.5 + .22 * b + .24 * w, 0, 1); c = hexc('2a4d1c') + k[..., None] * (hexc('78a94a') - hexc('2a4d1c')); c += (.25 * smooth(.8, 2.6, .5 * g + b))[..., None] * (hexc('a2935a') - c); save(c, 'lawn_c', 80); save(nor(.007 * (b + w), S), 'lawn_n', 60); small('lawn', 256)
def bed():
    n, S = 512, SIZE['bed']; tex.R = np.random.default_rng(66); a, b = fbm(n, n, 1.5, 3), fbm(n, n, .6, 40); k = smooth(-.8, 1.4, b + .5 * a); c = hexc('2c351d') + k[..., None] * (hexc('5f7038') - hexc('2c351d')); save(c, 'bed_c', 78); save(nor(.02 * b, S), 'bed_n', 60); small('bed', 256)
def gravel():
    n, S = 512, SIZE['gravel']; tex.R = np.random.default_rng(71); a, b = fbm(n, n, 1.6, 2), fbm(n, n, .5, 60); c = hexc('a9a196') * (1 + .05 * a + .07 * b)[..., None]; save(c, 'gravel_c', 78); save(nor(.004 * b, S), 'gravel_n', 60); small('gravel', 256)
def path():
    n, S = 512, SIZE['path']; tex.R = np.random.default_rng(81); a, b, f = fbm(n, n, 1.6, 2), fbm(n, n, .8, 30), fbm(n, n, .3, 90); c = hexc('c0b5a4') * (1 + .035 * a + .03 * b + .06 * f)[..., None]; save(c, 'path_c', 80); save(nor(.0015 * f + .001 * b, S), 'path_n', 60); small('path', 256)
def pat():
    """Pale Portuguese paving with triple dark bands every 8 m (photo 606)."""
    n, S = 2048, SIZE['pat']; t, s = fans(n, S, 83, 1.4); y, x = (np.mgrid[0:n, 0:n] + .5) / n * S; a = fbm(n, n, 1.7, 2); w = np.random.default_rng(84).normal(0, .012, (n // 8, n // 8)).repeat(8, 0).repeat(8, 1); band = lambda u: (np.abs(np.abs(u - S / 2) - .46) < .13) | (np.abs(u - S / 2) < .09); dark = band(x + w) | band(y + w); c = np.where(dark[..., None], hexc('74757a'), hexc('d3c8ba')) * (1 + 1.2 * t + .035 * a)[..., None]; c = hexc('958b7c') + s[..., None] * (c - hexc('958b7c')); save(c, 'pat_c', 82); save(nor(.006 * s, S), 'pat_n', 45); small('pat', 512)
def hedge():
    n, S = 512, SIZE['hedge']; tex.R = np.random.default_rng(85); a, b, f = fbm(n, n, 1.5, 3), fbm(n, n, .8, 24), fbm(n, n, .4, 70); k = np.clip(.42 + .24 * b + .26 * f, 0, 1); c = hexc('22321a') + k[..., None] * (hexc('7e9844') - hexc('22321a')); c *= (1 + .08 * a)[..., None]; save(c, 'hedge_c', 80); save(nor(.020 * b + .012 * f, S), 'hedge_n', 65); small('hedge', 128)
def roses():
    n, S = 512, SIZE['roses']; tex.R = np.random.default_rng(87); a, b = fbm(n, n, 1.5, 3), fbm(n, n, .6, 40); c = hexc('5b4733') * (1 + .08 * a + .14 * b)[..., None]; save(c, 'roses_c', 78); save(nor(.012 * b, S), 'roses_n', 60); small('roses', 128)
def asphalt():
    n, S = 1024, SIZE['asphalt']; tex.R = np.random.default_rng(89); a, b, f = fbm(n, n, 1.8, 1), fbm(n, n, 1.1, 10), fbm(n, n, .2, 160); s = np.exp(-(fbm(n, n, 2.2, 1, 7) / .012) ** 2) * smooth(.2, .9, fbm(n, n, 1.8, 2, 8)); c = hexc('66686a') * (1 + .03 * a + .045 * b + .20 * f)[..., None] * (1 - .14 * s)[..., None]; save(c, 'asphalt_c', 80); save(nor(.0012 * f, S), 'asphalt_n', 45); small('asphalt', 128)
def kerb():
    n, S = 512, SIZE['kerb']; c, h = slabs(n, S, 8, 4, 91, .3); save(pale(c, .55, 1.0), 'kerb_c', 80); save(nor(h, S), 'kerb_n', 45); small('kerb', 128)
def ballast():
    n, S = 512, SIZE['ballast']; tex.R = np.random.default_rng(93); a, b = fbm(n, n, 1.3, 4), fbm(n, n, .7, 28); k = np.clip(.5 + .28 * b, 0, 1); c = (hexc('4a423a') + k[..., None] * (hexc('9a8f83') - hexc('4a423a'))) * (1 + .05 * a)[..., None]; save(c, 'ballast_c', 80); save(nor(.022 * b, S), 'ballast_n', 60); small('ballast', 128)
def tiles():
    """Plain glazed tiles of the tunnel, 14 cm, with a blue row."""
    n, S = 512, SIZE['tiles']; r = np.random.default_rng(95); y, x = (np.mgrid[0:n, 0:n] + .5) / n * 20; g = np.maximum(np.abs(x % 1 - .5), np.abs(y % 1 - .5)) > .485; q = r.normal(0, .035, (20, 20))[y.astype(int), x.astype(int)]; c = np.where((y.astype(int) == 6)[..., None], hexc('3f6388'), hexc('dcdad2')) * (1 + q)[..., None]; c[g] = hexc('b0aca0'); save(c, 'tiles_c', 82); save(nor(-.002 * g, S), 'tiles_n', 45); small('tiles', 256)
def shield():
    """Coats of arms of the old provinces, stylised: 4 x 4 fields of 1.32 m, all different (photos 606, 665, 666)."""
    k, n, S = 256, 1024, 1.32; h, c, r = np.zeros((n, n)), np.zeros((n, n, 3)), np.random.default_rng(97); y, x = (np.mgrid[0:k, 0:k] + .5) / k * S; x = x - S / 2; tex.R = np.random.default_rng(98)
    disc = lambda a, b, q: np.hypot(x - a, y - b) - q
    def bar(a, b, hx, hy, turn=0.): u, v = (x - a) * math.cos(turn) + (y - b) * math.sin(turn), -(x - a) * math.sin(turn) + (y - b) * math.cos(turn); return np.maximum(abs(u) - hx, abs(v) - hy)
    U = lambda *d: np.minimum.reduce(d); five = [(-.27, 1.06), (.27, 1.06), (0, .72), (-.27, .40), (.27, .40)]
    bird = lambda a, b: U(np.hypot((x - a) / 1.7, y - b) - .06, disc(a - .11, b + .085, .045), bar(a - .16, b + .08, .03, .012), bar(a + .13, b + .02, .05, .025, .5), bar(a, b - .07, .012, .03))
    D = [U(*[disc(a + .062 * math.cos(q), b + .062 * math.sin(q), .052) for a, b in five for q in (0, 1.571, 3.142, 4.712)]),
         U(bar(0, .72, .035, .42), bar(0, .76, .38, .035), *[disc(a + .05 * p, b + .05 * q, .05) for a, b in ((0, 1.14), (0, .30), (-.38, .76), (.38, .76)) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))]),
         U(*[abs(x - a - .07 * (4 * abs((y / .30) % 1 - .5) - 1)) - .045 for a in (-.28, 0, .28)]),
         U(*[np.maximum(abs(y - b) - .12, abs(x - a) - .075 - .25 * (y - b)) for a in (-.30, 0, .30) for b in (.40, .76, 1.12)]),
         U(*[bar(a, .7, .03, .62) for a in (-.40, -.27, 0, .27, .40)], abs(disc(-.135, .72, .10)) - .03, abs(disc(.135, .72, .10)) - .03),
         U(np.maximum(abs(y - .22 - .03 * np.sin(x * 24)) - .02, 0), abs(y - .34 - .03 * np.sin(x * 24 + 1)) - .02, np.maximum(.42 - y, y - .42 - .34 * np.exp(-((x + .18) / .13) ** 2) - .42 * np.exp(-((x - .10) / .15) ** 2)), bar(.18, .96, .035, .26, -.6), bar(.30, 1.12, .10, .03, -.6)),
         U(*[bird(a, b) for a, b in five]),
         U(bar(0, 1.16, .34, .05), *[np.maximum(bar(.36 * math.sin(q), .28 + .36 * math.cos(q), .03, .34, -q), y - 1.02) for q in (-.9, -.6, -.3, 0, .3, .6, .9)])]
    beast = lambda b, g: U(np.hypot((x - .02 * g) / 1.0, (y - b) * 2.3) - .22, disc(.27 * g, b + .11, .085), bar(.33 * g, b + .20, .02, .05, .3 * g), *[bar(a, b - .15, .028, .10, t) for a, t in ((-.19, .25), (-.08, -.2), (.10, .25), (.20, -.2))], bar(-.27 * g, b + .09, .02, .12, .7 * g))
    star = lambda a, b, q: disc(a, b, q * (.62 + .38 * np.cos(5 * np.arctan2(x - a, y - b)))); leaf_ = lambda a, b, t: np.hypot(((x - a) * math.cos(t) + (y - b) * math.sin(t)) * 2.4, -(x - a) * math.sin(t) + (y - b) * math.cos(t)) - .15
    D += [U(beast(.98, 1), beast(.50, -1)),      # two animals
          U(np.maximum(bar(0, .58, .30, .26), -np.maximum(abs(x) - .08, y - .62)), *[bar(a, .90, .07, .16) for a in (-.24, 0, .24)], *[bar(a, 1.10, .025, .045) for a in (-.28, -.20, -.04, .04, .20, .28)]),      # castle
          U(bar(0, .72, .05, .60, .62), bar(0, .72, .05, .60, -.62), *[star(a, b, .10) for a, b in ((0, 1.12), (0, .32), (-.34, .72), (.34, .72))]),
          U(abs(disc(0, .74, .34)) - .035, disc(0, .74, .09), *[bar(.18 * math.sin(q), .74 + .18 * math.cos(q), .022, .16, -q) for q in np.arange(8) * math.pi / 4]),      # wheel
          U(np.maximum(abs(y - .52 - .5 * x * x) - .07, abs(x) - .36), bar(0, .86, .022, .34), np.maximum(abs(x - .10) - .16 + .3 * (y - .9), abs(y - .92) - .20), *[abs(y - q - .03 * np.sin(x * 22)) - .018 for q in (.24, .34)]),      # ship
          np.maximum(U(*[abs((x - .5 * y + .36) - q) - .045 for q in (-.30, 0, .30)]), -U(*[disc(a, b, .10) for a, b in ((-.05, .72), (.0, .73))])),      # bands
          U(bar(0, .44, .04, .26), *[leaf_(a, b, t) for a, b, t in ((0, 1.12, 0), (-.20, .98, .7), (.20, .98, -.7), (-.24, .72, 1.1), (.24, .72, -1.1), (-.13, .84, .4), (.13, .84, -.4))]),      # tree
          np.where((np.floor((x + .6) / .2) + np.floor(y / .2)) % 2 == 0, bar(0, .72, .42, .50) * 0 + np.maximum(abs((x + .6) / .2 % 1 - .5) - .44, abs(y / .2 % 1 - .5) - .44) * .2, .05)]
    assert len(D) == 16
    for i in range(16):
        d = D[i]; up = smooth(.012, -.012, d); low = np.exp(-np.clip(d, 0, 1) / .03) * (1 - up); b, f = fbm(k, k, 1.0, 6), fbm(k, k, .5, 40); q = np.s_[i // 4 * k:(i // 4 + 1) * k, i % 4 * k:(i % 4 + 1) * k]
        h[q] = .036 * up + .0008 * f; c[q] = hexc('d3d0be') * (1 + .025 * b + .03 * f - .42 * low + .05 * up)[..., None] * (1 - .16 * smooth(.35, 0, y))[..., None]
    save(c * [1., .985, .94], 'shield_c', 86); save(nor(h, 4 * S), 'shield_n', 70); small('shield', 128)
def stain():
    """Wall of the raised basin: grey above, ochre below, a pale fan with dark edges under each spout. 2 x 2 bays of 1.91 m; the spouts sit on the edges of a bay."""
    k, n = 512, 1024; c, h = np.zeros((n, n, 3)), np.zeros((n, n)); r = np.random.default_rng(99); tex.R = np.random.default_rng(98); v, u = (np.mgrid[0:k, 0:k] + .5) / k; e = np.minimum(u, 1 - u)      # e: how far from the spout
    for i in range(4):
        run = np.convolve(np.r_[(g := r.normal(0, 1, k)), g, g], np.ones(9) / 9, 'same')[k:2 * k] * 2; a, b, f = fbm(k, k, 1.4, 3), fbm(k, k, .9, 14), fbm(k, k, .4, 60)
        ochre = np.clip(smooth(.62, .05, v + .05 * a + .10 * run) * .75 + .30 * smooth(.5, 2., run + .4 * b) + .05 * b, 0, 1); below = smooth(.77, .72, v); fan = below * smooth(.03, 0, e - .045 - .10 * (.77 - v)); rim_ = below * np.exp(-((e - .05 - .10 * (.77 - v)) / .022) ** 2)
        ochre = np.clip(1.5 * ochre + .5 * below * np.exp(-(e / (.06 + .05 * b.clip(-1, 1))) ** 2), 0, 1); w = hexc('d0ccb8') + ochre[..., None] * (hexc('97803f') - hexc('d0ccb8')); w += (.55 * smooth(.3, .02, v + .06 * run))[..., None] * (hexc('66673a') - w); w += (.5 * fan)[..., None] * (hexc('d2ccb4') - w); w += (np.clip(.40 * rim_ + .16 * fan * run, 0, 1))[..., None] * (hexc('6e6340') - w); w *= (1 + .04 * b + .02 * f)[..., None]
        j = smooth(.004, .001, np.minimum(abs(v - .44), abs(u - .5))); w *= (1 - .4 * j)[..., None]; q = np.s_[i // 2 * k:(i // 2 + 1) * k, i % 2 * k:(i % 2 + 1) * k]; c[q] = w; h[q] = .0010 * f - .004 * j
    save(c, 'stain_c', 84); save(nor(h, 3.82), 'stain_n', 50); small('stain', 128)
def blinds():
    """The theatre's glass wall: 15 x 7 panes, pale aqua blinds with a dark band above each, the bands tilted a little (photo 6)."""
    n = 1024; r = np.random.default_rng(103); y, x = (np.mgrid[0:n, 0:n] + .5) / n * [[[7]], [[15]]]; i, j = y.astype(int), x.astype(int); lift = np.convolve(r.normal(0, .10, 17), np.ones(3) / 3, 'valid'); tilt = r.normal(0, .10, 15)
    top = .60 + lift[j] + tilt[j] * (x % 1 - .5); dark = np.where(i == 6, .75, smooth(top - .02, top + .02, y % 1)); c = hexc('a8cbc6') * (.92 + .12 * (y % 1))[..., None]; c += dark[..., None] * (hexc('4f6a6a') - c); c *= (1 + r.normal(0, .025, (7, 15)))[i, j][..., None]; save(c, 'blinds_c', 84)
def panes():
    """Glass seen from outside: 8 x 8 panes of rooms, some with a blind, ceilings lighter than the depth (photo 236)."""
    n = 512; r = np.random.default_rng(105); tex.R = np.random.default_rng(106); a, b = fbm(n, n, 1.8, 1), fbm(n, n, 1.4, 4); y, x = (np.mgrid[0:n, 0:n] + .5) / n * 8; i, j = y.astype(int), x.astype(int); room = (i % 3 == 2).astype(int); cut_ = .45 + .10 * r.integers(0, 3, (8, 8))[i, j]
    c = hexc('5f8ca6') + (.75 * (y % 3) / 3 + .10 * smooth(-2, 2.2, a))[..., None] * (hexc('bcd9ea') - hexc('5f8ca6')); c = np.where(((room == 1) & (y % 1 > cut_))[..., None], .55 * c + .45 * hexc('b4c4c6'), c); c *= (1 + r.normal(0, .035, (8, 8)))[i, j][..., None]; save(c, 'panes_c', 80)
def drops():
    """Falling water, one sheet is one second of flight. Left half: a rope that breaks into drops; right half: fine mist (photos 606, 665)."""
    n, w = 512, 256; r = np.random.default_rng(101); y, x = np.mgrid[0:n, 0:w]; m = np.zeros((n, w)); rope = 1 + .5 * np.sin(y / n * math.tau * 3) + .4 * np.sin(y / n * math.tau * 7 + 1); mid = 64 + 5 * np.sin(y / n * math.tau * 2)
    m += .20 * np.exp(-((x - mid) / (5 * rope + 2)) ** 2) * (x < 128)
    for i in range(900): cx = 64 + r.standard_t(3) * 15; cx = float(np.clip(cx, 6, 122)); cy = r.uniform(0, n); L = r.uniform(1.5, 7); q = r.uniform(.6, 1.7); d = (y - cy + n / 2) % n - n / 2; m += np.exp(-((x - cx) / q) ** 2 - (d / L) ** 2) * r.uniform(.3, .85) * (x < 128)
    tex.R = np.random.default_rng(102); f = fbm(n, 128, 1.3, 3); m[:, 128:] = np.clip(.15 + .11 * f, 0, 1) * np.exp(-((x[:, 128:] - 192) / 30) ** 4 * 1.2) * smooth(0, 1, np.minimum(y, n - y)[:, 128:] / 90 + .2)
    cut(np.ones((n, w, 3)) * [.95, .97, .98], np.clip(m, 0, .92), 'drops_c')
def cut(a, m, name, q=84):
    """Picture with a see-through ground; the colour runs on under it so no pale rim shows."""
    h, w = m.shape; im = bpy.data.images.new(name, w, h, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), m[..., None]], 2).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(tex.TEX / f'{name}.webp'), quality=q); bpy.data.images.remove(im)
def leaves():
    """Eight columns, four of each: olive twigs, cypress sprays, palm feathers (the last one dry), rose twigs, light street-tree leaves, dark broad leaves, grass, dry stalks."""
    k = 256; n = 4 * k; r = np.random.default_rng(99); C = np.zeros((n, 8 * k, 3)); M = np.zeros((n, 8 * k)); Y, X = (np.mgrid[0:k, 0:k] + .5) / k; base = [('3b4732', '87946f'), ('141d0e', '344622'), ('20381a', '4c6b30'), ('2f5218', '6a9434'), ('3a561f', '86a24a'), ('18290d', '4f6a2b'), ('62752f', 'a3ae5c'), ('7a6a44', 'b5a06c')]
    for col in range(8):
        for row in range(4):
            lo, hi = map(hexc, base[7] if (col, row) == (2, 3) else base[col]); c = np.broadcast_to((lo + hi) / 2, (k, k, 3)).copy(); m = np.zeros((k, k))
            def leaf(x, y, ang, L, w, tone, colour=None):
                u = (X - x) * math.cos(ang) + (Y - y) * math.sin(ang); v = -(X - x) * math.sin(ang) + (Y - y) * math.cos(ang); t = u / L; q = (t > 0) & (t < 1) & (np.abs(v) < w * np.sin(np.pi * np.clip(t, 0, 1)) ** .7); c[q] = (lo + (hi - lo) * tone if colour is None else colour) * (1 - .25 * (np.abs(v[q]) < w * .12))[:, None]; m[q] = 1
            def twigs(count, pairs, L, w, spread=(.9, 2.2)):
                for s in range(count):
                    bx, a = r.uniform(.25, .75), r.uniform(*spread)
                    for i in range(pairs): t = i / pairs * .78; x, y = bx + math.cos(a) * t, .03 + math.sin(a) * t; [leaf(x, y, a + g * r.uniform(.5, 1.), L * r.uniform(.75, 1.15), w, r.uniform(0, 1)) for g in (-1, 1)]
            if col == 0: twigs(8, 16, .11, .0095)
            elif col == 1:
                for i in range(130): x = .5 + r.normal(0, .15); y = r.uniform(.02, .75); leaf(x, y, math.pi / 2 + (x - .5) * 2 + r.normal(0, .25), r.uniform(.12, .24), .016, r.uniform(0, 1))
            elif col == 2:
                leaf(.5, .0, math.pi / 2, 1.0, .02, .3)
                for i in range(46): y = .02 + i / 46 * .92; w = .46 * math.sin(math.pi * min(1, .12 + y * .88)) ** .5; [leaf(.5, y, math.pi / 2 + g * 1.0, w, .009, r.uniform(0, 1)) for g in (-1, 1)]
            elif col == 3:
                for i in range(60): x, y = .5 + r.normal(0, .17), r.uniform(.05, .8); leaf(x, y, r.uniform(0, math.tau), r.uniform(.10, .17), .035, r.uniform(0, 1))
                for i in range(3 if row else 0): x, y = r.uniform(.25, .75), r.uniform(.45, .9); q = (X - x) ** 2 + (Y - y) ** 2 < .055 ** 2; c[q] = hexc(('b3202a', 'd9a0a4', 'e8ded0')[row - 1]) * (.8 + .4 * r.random()); m[q] = 1
            elif col == 4: twigs(4, 7, .15, .030)      # small leaves with sky between them
            elif col == 5: twigs(8, 10, .115, .026)
            elif col == 6:
                for i in range(60): x = r.uniform(.04, .96); leaf(x, -.02, math.pi / 2 + r.normal(0, .28), r.uniform(.35, .95), .011, r.uniform(0, 1))
            else:
                for i in range(26): x = r.uniform(.2, .8); leaf(x, -.02, math.pi / 2 + r.normal(0, .3), r.uniform(.4, .9), .008, r.uniform(0, 1))
            C[row * k:(row + 1) * k, col * k:(col + 1) * k] = c; M[row * k:(row + 1) * k, col * k:(col + 1) * k] = m
    cut(C, M, 'leaves_c')
def mesh():
    """Wire fence: 5 cm squares, 25 cm a sheet."""
    k = 128; y, x = (np.mgrid[0:k, 0:k] + .5) / k * 5; m = (np.minimum(x % 1, y % 1) < .09).astype(float); cut(np.broadcast_to(hexc('6b716c'), (k, k, 3)), m, 'mesh_c')
def far_only():
    """Flat stand-ins for shapes the far version leaves out: one glass pane with its bars, louvres, the white fins."""
    y, x = (np.mgrid[0:128, 0:128] + .5) / 128; e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); c = np.where((e < .035)[..., None], hexc('b9bab6'), hexc('4e7389') * (.9 + .25 * y)[..., None]); save(c, 'far_glass_c', 80)
    u = y * 4 % 1; c = hexc('b5b4af') * (.50 + .55 * smooth(0, .75, u) - .35 * smooth(.88, 1, u))[..., None]; save(c, 'far_louvre_c', 82); c = np.where(((np.abs(x - .5) < .06) | (y > .88) | (y < .10))[..., None], hexc('dcdad4'), hexc('c6c7c4')); save(c, 'far_fins_c', 80)
ALL = [split, smooth_, slab, plain, calc, ramp, street, sett, stripe, pool, lawn, bed, gravel, path, pat, hedge, roses, asphalt, kerb, ballast, tiles, shield, stain, blinds, panes, drops, leaves, mesh, far_only]
def paint(far=False, only=()):
    """Paints what is missing; only: names to paint again."""
    tex.TEX = HERE / 'tex'; tex.TEX.mkdir(exist_ok=True)
    for f in ALL:
        k = f.__name__.strip('_')
        if k in only or not (tex.TEX / ('far_glass_c.webp' if k == 'far_only' else f'{k}_c.webp')).exists(): f(); print('painted', k, flush=True)
if __name__ == '__main__': paint(only=sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ())
