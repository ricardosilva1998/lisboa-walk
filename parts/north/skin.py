# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Step 7: stone, dirt, roof, floor and cloth. Two ways to dress a wall:
- below the string course every stone is real: our repeating `lioz`, with its own tone in the vertex colours; feet and blocks read the strip `plinth`, pilasters the sheet `pier`, both with painted joints; the faces inside a groove are `joint`: colour only, no picture;
- above it, and on the annexes, each section has its own painted sheet (tex.facade with its own seed), and crust() lays the black growth of 303, 314 and 318 over it.
All colours are ours; the photos only gave the numbers. paint() repaints a map only when its input changed (cache/*.key)."""
import hashlib, inspect, json, math, pathlib, random, types, numpy as np
import bpy, mats, tex, mesh
from mesh import Mesh
from sizes import *
HERE = pathlib.Path(__file__).resolve().parent; mats.SIZE['lioz'] = 3.4; tex.TEX = HERE / 'tex'; tex.PH = HERE / 'cache/ph'
SPLIT = STRING[0]                                     # below: real stones; above: painted sheets
hexc, smooth = tex.hexc, tex.smooth

# ---------------------------------------------------------------- tones of single stones (multiply the pale kit stone, never above 1)
def tone(rnd, warm=.28):
    """One factor for one stone: some darker, a few new and light, a few grey; and a breath of pink or cream, so that the tone changes at the joints (303). The colour itself is in the pictures (HUE)."""
    r = rnd.random(); g = min(1., (.965 if r < warm else 1. if r < warm + .08 else .90 if r < warm + .18 else .975) * rnd.gauss(1, .03)); return tuple(g * v for v in rnd.choice(HUES))
HUES = ((1., 1., 1.), (1., 1., 1.), (1., .96, .965), (1., .985, .94), (.99, .995, 1.))      # plain, plain, pink, cream, cool
HUES_S = np.float32(HUES) ** .30      # the same for the pictures, which are in sRGB and seen side by side: weaker
JOINT = (.26, .205, .165)                             # dirt in open joints
CARVED = {"garland_w": (1., .94, .85), "garland": (.84, .78, .73), "night": (1., .95, .86), "dusk": (.84, .815, .78), "noon": (.84, .815, .78), "dawn": (.84, .815, .78), "side_lyre": (.68, .60, .53), "side_arms": (.68, .60, .53), "side_wreath": (.71, .65, .59), "mask": (.90, .865, .82), "leafspan": (.42, .405, .38), "rosette": (.50, .485, .455), "end_": (.42, .405, .38)}      # carved panels are browner than the wall (303), on the west side most of all (318)
def mixed(c, k): return tuple(v * k for v in c)
STONES = {'stone', 'lioz', 'plinth', 'pile', 'pier', 'shaft', 'hewn', 'relief', 'joint'}
def pale(m):
    """Vertex tones of stone keep only a fifth of their own colour. Ochre that is meant (red more than 1.4 times blue: the coping of the ramps, joints) and the breath of colour of tone() stay."""
    plain = {a for f, k in zip(m.f, m.m) if k != 'relief' for a in f}
    for a in {a for f, k in zip(m.f, m.m) if k in STONES or k.startswith('facade') for a in f}:
        t = m.t[a]; g = .21 * t[0] + .72 * t[1] + .07 * t[2]
        if t[0] < 1.4 * t[2] and not (a in plain and max(t) < 1.12 * min(t)): m.t[a] = tuple(min(1., g + .2 * (v - g)) for v in t)
    return m

# ---------------------------------------------------------------- painted sheets
PALE, BLUSH, NEW, GREY = ('d3ccc1', 'd6cec5', 'cec7bc'), ('d6bfb2', 'dac5b9', 'd2b9ab'), ('dedad1', 'dbd7cf'), ('bdb7ad', 'b5afa4')
class Sheet:
    def __init__(s, name, y0, y1, z0, z1, w, h, seed, x0=0.):
        s.name, s.y0, s.y1, s.z0, s.z1, s.w, s.h, s.seed, s.x0 = name, y0, y1, z0, z1, w, h, seed, x0; s.ops, s.crust, s.hung, s.washed, s.rnd, s.calm = [], [], [], [], random.Random(seed), .52 if name in ('sw', 'se', 'an') else .68; s.gap = .42 * max((y1 - y0) / w, (z1 - z0) / h)
    def pick(s, pink=.30, new=.07, grey=.10):
        """Tone of one block, drawn halfway to the common tone: from across the square the wall is one colour (306), the patches show when you come near (303)."""
        r = s.rnd.random(); c = s.rnd.choice(BLUSH if r < pink else NEW if r < pink + new else GREY if r < pink + new + grey else PALE); return ''.join(f'{round(255 * v):02x}' for v in hexc('d1c8bd') + (hexc(c) - hexc('d1c8bd')) * s.calm)
    def stone(s, a, b, c, d, rgb): s.ops.append(('stone', (a + s.gap, b - s.gap, c + s.gap, d - s.gap), rgb))
    def shape(s, poly, rgb): s.ops.append(('stone', poly, rgb))
    def courses(s, y0, y1, zs, l, rgb=None, **k):
        """Blocks about l long between the bed joints zs, joints broken at random."""
        for i, (c, d) in enumerate(zip(zs, zs[1:])):
            n = max(1, round((y1 - y0) / l)); st = (y1 - y0) / n; e = [y0] + [y0 + st * (j + .5 * (i % 2) + s.rnd.uniform(-.16, .16)) for j in range(1 - i % 2, n)] + [y1]
            for a, b in zip(e, e[1:]): s.stone(a, b, c, d, rgb(s.rnd) if rgb else s.pick(**k))
    def pits(s, a, b, c, d, n): s.ops.append(('pits', (a, b, c, d), n))
    def broken(s, kind, y0, y1, z, ln, k, a=.5, b=2.4):
        """Runs of dirt that change every metre or so: none, some, a lot."""
        y = y0
        while y < y1: e = min(y1, y + s.rnd.uniform(a, b)); q = s.rnd.choice((0, .35, .8, 1.3, 1.7)); s.ops.append((kind, y, e, z, ln * s.rnd.uniform(.5, 1.4), k * q)) if q and e - y > .1 else None; y = e
    def grow(s, z, up, down, k, y0=None, y1=None): s.crust.append((z, up, down, k, s.y0 if y0 is None else y0, s.y1 if y1 is None else y1))      # black growth along a line; z may be a function of y
    def hang(s, z1, z0, k, y0=None, y1=None, wash=0., take=(.86, .91, 1.), soft=False): s.hung.append((z1, z0, k, s.y0 if y0 is None else y0, s.y1 if y1 is None else y1, wash, take, soft))      # runs under the ledge z1 that end at the next ledge z0, each strip with its own pattern: water starts anew there. wash: a few white runs of lime; take: how much red, green and blue the dirt takes away; soft: tongues that wander and taper instead of upright bars
    def wash(s, z1, z0, y0, y1): s.washed.append((z1, z0, y0, y1))      # frieze: small soft spots and a few pale streaks, no dark runs (314, 315)
    def key(s): return json.dumps([s.name, s.y0, s.y1, s.z0, s.z1, s.w, s.h, s.seed, s.ops, s.hung, s.washed, [[z if not callable(z) else [round(z(v), 3) for v in np.linspace(s.y0, s.y1, 9)], *r] for z, *r in s.crust]], default=float)
    def paint(s):
        done = tex.save
        def save(a, name, q=88): name.endswith('_n') or done(_crust(s, a) if name.endswith('_c') else a, name, {'c': 75, 'r': 70}[name[-1]])      # no normal map, see limestone()
        tex.save = save; noise = tex.fbm
        if s.name != 'ped': tex.fbm = lambda h, w, *a, **k: noise(h, w, *a, **k) * (.45 if a in ((1.7,), (1.1, 6)) else 1)      # the kit's two clouds run across the joints: under half as strong, or the wall reads as concrete (303)
        try: tex.facade('st_' + s.name, s.y0, s.y1, s.z0, s.z1, s.w, s.h, 'a39a8c', s.ops, s.seed)
        finally: tex.save = done; tex.fbm = noise
def _crust(s, c):
    """Black crust with ragged borders: the noise decides where it ends, not its colour. Then speckle, fine enough for 5 m."""
    h, w = c.shape[:2]; r = np.random.default_rng(s.seed + 50); n = max(h, w); sub = lambda a: a[:h, :w]
    tex.R = r; run = sub(tex.aniso(n, n, .9, 9, 3)); run = run / run.std(); fine = sub(tex.fbm(n, n, .75, 12, s.seed + 1)); slow = np.interp(np.linspace(s.y0, s.y1, w), np.linspace(s.y0, s.y1, int((s.y1 - s.y0) / .8) + 2), r.normal(0, 1, int((s.y1 - s.y0) / .8) + 2))[None]
    Y, Z = s.y0 + (np.arange(w) + .5) * (s.y1 - s.y0) / w, (s.z0 + (np.arange(h) + .5) * (s.z1 - s.z0) / h)[:, None]; m = np.zeros((h, w), np.float32)
    for z, up, down, k, a, b in s.crust:
        d = (np.array([z(v) for v in Y]) if callable(z) else z) - Z; e = np.where(d > 0, np.exp(-np.maximum(d, 0) / down), np.exp(np.minimum(d, 0) / up)); m = np.maximum(m, k * smooth(.42, 1.0, e * (1 + .34 * slow) + .17 * run + .15 * fine - .10) * ((Y > a) & (Y < b)))
    for z1, z0, k, a, b, wash, take, soft in s.hung:
        i0, i1 = np.searchsorted(Y, (a, b)); j0, j1 = np.searchsorted(Z[:, 0], (z0, z1)); n = i1 - i0; x = Y[i0:i1]; d = np.maximum(z1 - Z[j0:j1], 0)
        if n < 2 or j1 <= j0: continue
        f1, f2, f3, f4, f5 = (np.interp(x, np.arange(a, b + q, q), r.normal(0, 1, len(np.arange(a, b + q, q))))[None] for q in (.022, .11, 1.3, .07, .45)); t = np.clip(.30 * f1 + .55 * f2 + .8 * f3 - .05, 0, 2) * np.exp(-d / ((z1 - z0) * np.clip(.45 + .45 * f4 + .25 * f3, .10, 1.6))) + .55 * np.exp(-d / .025) * (1 + .4 * f2)
        if soft: base = (.35 * f2 + .8 * f5 + .5 * f3)[0]; at = np.arange(n)[None] + 9 * np.sin(d * 14 + a) + 5 * np.sin(d * 37 + 2 * a); t = 1.1 * smooth(0, 1.3, base[np.clip(at, 0, n - 1).astype(int)] + .25 * fine[j0:j1, i0:i1] + .2 - 1.7 * d / (z1 - z0)) + .5 * np.exp(-d / .025)
        c[j0:j1, i0:i1] *= 1 - np.clip(k * t * (1 + .18 * fine[j0:j1, i0:i1]), 0, .85)[..., None] * np.float32(take)
        if wash: q = (wash * smooth(1.5, 2.1, f5 + .22 * f1 + .25 * f2) * smooth(-.6, .5, run[j0:j1, i0:i1] + 1.2 - d / (z1 - z0)))[..., None]; c[j0:j1, i0:i1] += q * (hexc('d6d0c5') - c[j0:j1, i0:i1])
    px, pz = w / (s.y1 - s.y0), h / (s.z1 - s.z0); soft = band(h, w, pz, px, .22, .03, 1.1, s.seed + 60) if s.washed else 0
    for z1, z0, a, b in s.washed:
        i0, i1 = np.searchsorted(Y, (a, b)); j0, j1 = np.searchsorted(Z[:, 0], (z0, z1)); x, d, q = Y[i0:i1][None], z1 - Z[j0:j1], soft[j0:j1, i0:i1]
        if i1 - i0 < 2: continue
        c[j0:j1, i0:i1] *= 1 - (.05 * smooth(.9, 2.2, q))[..., None]; y = a + r.uniform(.2, 1.4)
        while y < b: half = r.uniform(.025, .20); e = (x - y - .05 * np.sin(d * r.uniform(3, 7) + y)) / half + .3 * q; k = r.uniform(.15, .55) * np.exp(-e ** 2) * smooth(1.1, .5, d / (z1 - z0) / r.uniform(.6, 1.6)); c[j0:j1, i0:i1] += k[..., None] * (hexc('dcd7ce') - c[j0:j1, i0:i1]); y += r.uniform(.7, 2.8)
    sat = 1 - c[..., 2] / np.maximum(c[..., 0], .01); k = np.where(sat > .15, .15 + (sat - .15) * .3, sat) / np.maximum(sat, .01); c = c[..., :1] + (c - c[..., :1]) * k[..., None]      # the kit's runs are half rust; these are grey (318)
    c = c * (1 - m[..., None] * np.array([.80, .805, .81])); c = np.clip(c * (1 + .022 * fine)[..., None], 0, 1); m = c[::4, ::4].mean((0, 1)); g = c.mean(2, keepdims=True); c = g * (m / m.mean() + .5 * (c / np.maximum(g, .01) - m / m.mean()))
    c = np.clip(mean(c, (c[::4, ::4] ** 2.2).mean((0, 1))), 0, 1)      # the same brightness, in the hue of the stone
    if s.name == 'ped': return c
    y = (c ** 2.2) @ np.float32((.2126, .7152, .0722)); k = np.interp(y, *PALER) / np.maximum(y, 1e-3)
    if s.name in ('pw', 'pe', 'lw', 'le'): k = k * (1 - .30 * smooth(FRIEZE - .02, FRIEZE + .02, Z) * smooth(CORN + .02, CORN - .02, Z))
    return np.clip(c * k[..., None] ** (1 / 2.2), 0, 1)
PALER = (0, .15, .37, .62, .82, 1.), (0, .17, .50, .71, .80, .86)      # wall in linear light, before and after: paler, stains weaker, the black under the ledges stays; the frieze stays a darker band (306, 315)

LEAN = (APEX - LIP) / ((PF[1] - PF[0]) / 2 + PROJ); MID = (PF[0] + PF[1]) / 2
def slope(y, back=0.): return APEX - back - LEAN * abs(y - MID)      # upper edge of the pediment
WALL_Z = [6.10, 6.62, 7.24, 7.88, 8.50, 9.12, 9.72, 10.18, 10.62, 11.15, ARCHI]
FRIEZES = ('c6bfb5', 'cbc4ba', 'c1bab0', 'cec8be', 'bdb6ac', 'c8c1b7', 'c4bcb4', 'cac2b9', 'c0b9ae', 'b8975f'); BEDS, CORNICES = ('a0988b', '988f82', 'a89f92'), ('aca498', 'b3ab9f', 'a49c90', 'b8b1a6')      # mouldings under the slab darker than the slab (314)
LEDGES = [(11.60, ARCHI, .35), (11.80, 11.665, .30), (11.945, 11.89, .3), (FRIEZE, 11.975, .35), (12.94, FRIEZE, .34), (13.26, 13.045, .35), (LIP, 13.38, .60), (13.915, 13.80, .4), (SILL, 13.945, .06), (17.12, SILL, .12), (17.24, 17.12, .3), (17.57, 17.28, .55), (17.86, 17.65, .4), (ATTIC_TOP, 17.87, .5), (PARAPET, ATTIC_TOP, .32)]      # upper and lower edge of every face between two ledges, and how much runs down it
def top_half(s, y0, y1, edges, clean=False):
    """Architrave to parapet: the same lines on every side. edges: places where the wall steps, so that no stone runs across."""
    q = lambda *c: (lambda r: r.choice(c)); f = q(*FRIEZES) if not clean else q('979084', '938c80', '9d968a'); bed = q(*BEDS) if s.name not in ('sw', 'se') else q('b9b1a5', 'b1a99c'); e = [y0, *[v for v in sorted(edges) if y0 < v < y1], y1]
    for a, b in zip(e, e[1:]):
        s.courses(a, b, (ARCHI, FRIEZE), 1.9, q('c6bfb4', 'ccc6bb', 'bfb7ab', 'd2ccc2')); s.courses(a, b, (FRIEZE, 12.95), 1.75, f); s.courses(a, b, (12.95, 13.37), 1.7, bed); s.courses(a, b, (13.37, LIP + .1), 1.7, q(*CORNICES)); s.courses(a, b, (LIP + .1, 14.32, SILL), 1.7, pink=.08, new=.45, grey=0.)      # as pale as the wall (306, 315)
       
        s.courses(a, b, (SILL, 15.62, 16.2, 16.75, 17.17), 1.5, pink=.42); s.courses(a, b, (17.17, ATTIC_TOP, PARAPET + .2), 1.8, pink=.06, new=.22)
    for z1, z0, k in LEDGES: s.wash(z1, z0, y0, y1) if z0 == FRIEZE and not clean else s.hang(z1, z0, k * (.6 if clean and z1 < 13.3 else .6 if z1 > 17.2 else 1.), y0, y1, soft=z1 > 17.2)
    s.broken('rise', y0, y1, CORN_TOP, .10, .4)
    s.grow(LIP + .02, .10, .09, .92, y0, y1); s.grow(13.40, .02, .03, .6, y0, y1); s.grow(ATTIC_TOP, .05, .06, .85, y0, y1); s.grow(17.57, .04, .07, .70, y0, y1); s.grow(PARAPET + .02, .05, .05, .75, y0, y1); s.grow(CORN_TOP, .05, .05, .45, y0, y1); s.grow(12.03, .03, .035, .55, y0, y1); s.grow(SILL, .02, .06, .35, y0, y1)
def rain(s, y, a, z, k=1.):
    """Under a window: a dirty sill and two tails from its ends, the wall between them washed."""
    s.ops += [('drip', y - a - .25, y - a + .12, z, s.rnd.uniform(.5, 1.1), k * s.rnd.uniform(.4, 1.1)), ('drip', y + a - .12, y + a + .25, z, s.rnd.uniform(.5, 1.1), k * s.rnd.uniform(.4, 1.1)), ('soot', y - a - .2, y + a + .2, z, .10, .4 * k)]
def upper_wall(s, y0, y1, windows, pilasters=(), k=1.):
    s.courses(y0, y1, WALL_Z, 1.35, pink=.58, grey=.06); s.courses(y0, y1, (SPLIT - .1, 5.95, STRING[1]), 1.8, lambda r: r.choice(('b3aa9d', 'bab1a4', 'aaa194', 'beb5a8')))
    for y in windows:
        a = FIRST.a; b = a + FIRST.band; t = [(y + b * math.cos(v), FIRST.zs + b * math.sin(v)) for v in np.linspace(0, math.pi, 24)]; jamb = s.rnd.choice(PALE)
        s.shape([(y - b, 6.10), (y + b, 6.10), *t], jamb); s.stone(y - .87, y + .87, 10.23, 11.10, s.rnd.choice(('b7a594', 'b3a08f', 'bbab9b'))); rain(s, y, .87, 10.23, .55 * k); s.ops += [('drip', y - .8, y + .8, 11.10, .4, .5 * k), ('soot', y - b, y + b, FIRST.zs + b + .15, .22, .18), ('rise', y - b, y + b, STRING[1], .10, .5)]
    for a, b in pilasters:
        s.courses(a, b, (SPLIT - .1, 6.92, 8.31, 9.58, 10.72, ARCHI), 3., lambda r: r.choice(('d6d0c6', 'd2cbc0', 'd9d4ca', 'cdc5ba'))); s.pits(a, b, 6, ARCHI, 190); s.broken('drip', a, b, 11.0, .9, .4, .3, .8); s.ops += [('drip', a - .05, a + .03, ARCHI, 2.5, .3), ('drip', b - .03, b + .05, ARCHI, 2.5, .3)]
    s.broken('soot', y0, y1, ARCHI, .30, .45); s.broken('rise', y0, y1, STRING[1], .14, .55); s.hang(ARCHI, 11.12, .20 * k, y0, y1); s.hang(ARCHI, 9.7, .24 * k, y0, y1, take=(.62, .88, 1.)); s.hang(STRING[1] - .04, 5.95, .6 * k, y0, y1); s.hang(5.94, STRING[0], .5 * k, y0, y1); s.grow(STRING[1] - .02, .03, .05, .85 * k, y0, y1); s.grow(5.94, .015, .04, .6 * k, y0, y1)
def attic_details(s, lun, reliefs=(), pil=()):
    for y in lun: b = LUNETTE.a + LUNETTE.band; s.shape([(y + b * math.cos(v), SILL + b * math.sin(v)) for v in np.linspace(0, math.pi, 28)], s.rnd.choice(('d9d4cb', 'd2ccc2'))); rain(s, y, 1.0, SILL, .3)
    for y in reliefs:
        s.stone(y - 1.225, y + 1.225, 15.42, 16.85, 'b9b1a4'); rain(s, y, 1.2, 15.42, .6); n = s.rnd.choice((-1.1, 0.)); s.stone(y + n, y + n + 1.35, 14.32, SILL, s.rnd.choice(('e0dcd3', 'c6bfb4')))      # replaced and speckled stones under the panels (306, 311)
    for y, w in pil: s.courses(y - w / 2, y + w / 2, (SILL, 16.1, ATTIC), 9., lambda r: r.choice(('c9c3b8', 'c2bbb0'))); s.pits(y - w / 2, y + w / 2, SILL, 17, 110)

def sheets(near=1.):
    """All painted sheets, by the frame they are read in. near: size of the maps."""
    N = lambda v: int(v * near); r = lambda l, a, b: [v for v in l if a < v < b]; out = {}
    def front(name, y0, y1, w, seed, win, pil=(), k=1.):
        s = Sheet(name, y0, y1, 5.5, 18.6, N(w), N(2048), seed); upper_wall(s, y0, y1, r(win, y0, y1), pil, k); return s
    for name, a, b, pil, seed in (('pw', X0 - 1., PAV_L[1], PILASTERS[:4], 21), ('pe', PAV_R[0], X1 + 1., PILASTERS[4:], 22)):
        s = front(name, a, b, 2048, seed, WINDOWS + DOORS, pil); top_half(s, a, b, [X0, X1]); attic_details(s, r(LUNETTES, a, b), r(RELIEFS, a, b), [q for q in ATTIC_PILASTERS if a < q[0] < b]); out[name] = s
    for name, a, b, seed in (('lw', PAV_L[1], BACK[0], 23), ('le', BACK[1], PAV_R[0], 24)): s = front(name, a, b, 1024, seed, WINDOWS); top_half(s, a, b, []); attic_details(s, r(LUNETTES, a, b)); out[name] = s
    s = front('mid', *BACK, 1024, 25, BAYS, [(y - .51, y + .51) for y in COLUMNS], .4); top_half(s, *BACK, [], True); out['mid'] = s; s.x0 = 0.
    s = out['ped'] = Sheet('ped', PF[0] - .95, PF[1] + .95, 11.35, 18.25, N(2048), N(1024), 26, PFRIEZE); top_half(s, s.y0, s.y1, [PF[0], PF[1]], True); s.ops = [q for q in s.ops if q[0] != 'stone' or np.ndim(q[1]) == 2 or q[1][2] < 13.8]
    s.courses(s.y0, s.y1, (ARCHI, FRIEZE), 9., lambda r_: 'c6bfb4'); [s.stone(a, b, ARCHI, FRIEZE, s.rnd.choice(('c6bfb4', 'cdc7bc', 'c0b8ad'))) for a, b in zip([s.y0, *COLUMNS[1:5]], [*COLUMNS[1:5], s.y1])]      # architrave stones meet over the columns (314)
    n = 8; e = np.linspace(PF[0] + .6, PF[1] - .6, n + 1); [s.shape([(a, CORN_TOP), (b, CORN_TOP), (b, max(CORN_TOP, slope(b))), *([(MID, APEX)] if a < MID < b else []), (a, max(CORN_TOP, slope(a)))], s.rnd.choice(('c2bbb0', 'beb8ad', 'c7bfb3'))) for a, b in zip(e, e[1:])]      # field behind the figures
    for lo, hi, rgb in ((1.30, .62, ('867f74', '80796e', '8c857a')), (.62, 0., ('aaa398', 'b3ada2', 'a19a8e'))):      # rising cornice: hollow mouldings, then the slab
        e = np.linspace(s.y0, s.y1, 13); low = CORN_TOP if hi else LIP      # it ends on top of the level cornice (314)
        for a, b in zip(e, e[1:]):
            t = np.linspace(a, b, 9); t = t[[slope(v, hi) > low + .01 for v in t]]; tone_ = s.rnd.choice(rgb)
            if len(t) > 1: s.shape([(v, max(low, slope(v, lo))) for v in t] + [(v, slope(v, hi)) for v in t[::-1]], tone_)
    for back, up, down, k, low in ((.02, .10, .13, .92, LIP), (.40, .04, .06, .75, CORN_TOP), (.80, .03, .22, .45, CORN_TOP), (1.28, .02, .08, .5, CORN_TOP)): half = (APEX - back - down - low) / LEAN; s.grow(lambda y, q=back: slope(y, q), up, down, k, MID - half, MID + half)
    z = lambda v: slope(v, 1.3); y = PF[0] + 1.8
    while y < PF[1] - 1.9:
        q = s.rnd.choice((0, 0, .5, .9)); free = z(y + .08) - CORN_TOP
        if free > .1: s.ops.append(('drip', y, y + .16, z(y + .08), min(.5, free / 2), q))
        y += .16
    for name, sg, seed in (('sw', -1, 27), ('se', 1, 28)):
        a, b = sorted((sg * 98.4, sg * 129.9)); f = lambda l: [sg * v for v in l]; s = Sheet(name, a, b, 5.5, 18.6, N(2048), N(1024), seed); ends = f((SIDE_BAYS[0], SIDE_BAYS[6])); upper_wall(s, a, b, ends, [sorted((sg * (Y0), sg * (Y0 + 1.02))), sorted((sg * (Y1 - 1.02), sg * Y1))])
        for y in f(SIDE_BAYS[1:6]):      # the wall in the arches is warmer than the piers (318); its arch stones fan out
            s.shape([(y - 1.32, 6.1), (y + 1.32, 6.1), *[(y + 1.32 * math.cos(v), 9.36 + 1.32 * math.sin(v)) for v in np.linspace(0, math.pi, 24)]], 'c3ada0')
            for i in range(9): v, u = math.pi * i / 9 + .015, math.pi * (i + 1) / 9 - .015; s.shape([(y + q * math.cos(t), 9.36 + q * math.sin(t)) for q, t in ((.84, v), (1.31, v), (1.31, (u + v) / 2), (1.31, u), (.84, u), (.84, (u + v) / 2))], s.rnd.choice(('c8b2a5', 'bda597', 'cab8ab', 'c2ab9e')))
            for q, q0, rgb in ((1.58, 1.32, 'cbc2b5'), (1.515, 1.49, 'a1988b'), (1.405, 1.385, 'a89f92')): t = np.linspace(0, math.pi, 28); s.shape([(y + q * math.cos(v), 9.36 + q * math.sin(v)) for v in t] + [(y + q0 * math.cos(v), 9.36 + q0 * math.sin(v)) for v in t[::-1]], rgb)      # raised band with two grooves
            t = np.linspace(0, math.pi, 24); s.shape([(y - .83, 6.1), (y + .83, 6.1), *[(y + .83 * math.cos(v), 9.30 + .83 * math.sin(v)) for v in t]], 'd3ccc1'); s.ops += [('soot', y - 1.3, y + 1.3, 10.75, .5, .35)]
        top_half(s, a, b, f(SIDE_MID)); attic_details(s, f(SIDE_BAYS), (), [(sg * v, .47) for v in SIDE_PILASTERS]); out[name] = s
    s = out['an'] = Sheet('an', -(ANNEX_Y[1] + .3), -(ANNEX_Y[0] - .3), -.9, 7.2, N(2048), N(1024), 29, X0 + SIDE - ANNEX_X[0]); s.courses(s.y0, s.y1, (-.9, .12, 1.1, 2.1, 3.1, 4.1, 4.62, 5.18, 5.76), 1.5, pink=.22, grey=.2)
    for v in SIDE_BAYS[1:6]:
        n = 11; b = ANNEX.a + ANNEX.band      # ring of stones round every arch
        for i in range(n): v0, v1 = math.pi * i / n + .008, math.pi * (i + 1) / n - .008; t = np.linspace(v0, v1, 4); s.shape([(-v + b * math.cos(q), ANNEX.zs + b * math.sin(q)) for q in t] + [(-v + ANNEX.a * math.cos(q), ANNEX.zs + ANNEX.a * math.sin(q)) for q in t[::-1]], s.rnd.choice(('d0c9be', 'c8c0b4', 'd6d0c6')))
    s.courses(s.y0, s.y1, (5.76, 6.21), 1.9, lambda r_: r_.choice(('b3ac9f', 'a9a295', 'bdb6aa'))); s.courses(s.y0, s.y1, (6.21, 6.36), 1.7, lambda r_: r_.choice(('958f84', 'a19a8e'))); s.courses(s.y0, s.y1, (6.36, 6.98), .4, lambda r_: r_.choice(('c6beb2', 'bfb7ab'))); s.courses(s.y0, s.y1, (6.98, 7.2), 1.75, lambda r_: r_.choice(('b0a99c', 'bab3a7', 'a69f92')))
    s.hang(5.74, 4.4, .55); s.hang(6.12, 5.80, .5); s.hang(6.98, 6.36, .3); s.hang(ANNEX_TOP, 6.98, .5); s.grow(5.95, .12, .30, .62); s.grow(6.18, .05, .07, .9); s.grow(ANNEX_TOP + .01, .03, .06, .85); s.grow(6.36, .05, .10, .8)
    s = out['ba'] = Sheet('ba', -X1 - .1, -X0 + .1, -.9, 18.6, N(2048), N(1024), 30); s.calm = .5; zs = [-.9]
    while zs[-1] < ARCHI - .5: zs.append(zs[-1] + s.rnd.choice((.36, .48, .55, .62, .74)))
    [s.courses(s.y0, s.y1, q, s.rnd.choice((.7, 1., 1.4, 2.1))) for q in zip(zs, zs[1:])]; s.ops = [('stone', tuple(v + g * (s.gap + .004) * (s.rnd.random() < .55) for v, g in zip(q[1], (-1, 1, -1, 1))), q[2]) for q in s.ops]; top_half(s, s.y0, s.y1, []); s.broken('drip', s.y0, s.y1, ARCHI, 1.2, .5); s.broken('rise', s.y0, s.y1, G, .4, .8)      # back: nobody has a photo of it
    return out
def section(x):
    """Painted sheet of the front at world x."""
    return 'pw' if x < PAV_L[1] else 'lw' if x < BACK[0] else 'mid' if x < BACK[1] else 'le' if x < PAV_R[0] else 'pe'
def readers(S):
    """Automatic UVs for each frame: like mats.autouv, but every sheet has its own wall plane."""
    kit = mats.autouv({}); an, se = S['an'], S['se']; flip = types.SimpleNamespace(y0=-an.y1, y1=-an.y0, z0=an.z0, z1=an.z1, x0=an.x0)
    def reader(east=False):
        def of(mat):
            if not mat.startswith('facade'): return kit(mat)
            k = mat[10:]; b = flip if k == 'an' and east else S[k]
            return lambda c, n: mats._sheet(b, c, n, b.x0)
        return of
    return dict(front=reader(), west=reader(), east=reader(True), back=reader())

# ---------------------------------------------------------------- dressing a finished mesh
def normals(m):
    out = []
    for f in m.f: p = np.array([m.v[i] for i in f]); q = np.roll(p, -1, 0); n = np.cross(p, q).sum(0); out.append(n / (np.linalg.norm(n) + 1e-12))
    return np.array(out)
def cut(m, z):
    """Split every plain stone face that crosses the height z; neighbours keep sharing their corners."""
    new = {}; F, M, SM, UV = [], [], [], {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: p, q = m.v[a], m.v[b]; t = (z - p[2]) / (q[2] - p[2]); new[k] = len(m.v); m.v.append((*[p[i] + (q[i] - p[i]) * t for i in (0, 1)], z)); m.t.append(tuple(m.t[a][i] + (m.t[b][i] - m.t[a][i]) * t for i in range(3)))
        return new[k]
    for i, f in enumerate(m.f):
        h = [m.v[a][2] - z for a in f]
        if m.m[i] != 'stone' or i in m.uv or min(h) > -1e-4 or max(h) < 1e-4: parts = [f]
        else:
            parts = []
            for g in (1, -1):
                p = []
                for a, b, u, w in zip(f, f[1:] + f[:1], h, h[1:] + h[:1]):
                    if g * u >= -1e-4: p.append(a)
                    if (u > 1e-4 and w < -1e-4) or (u < -1e-4 and w > 1e-4): p.append(mid(a, b))
                if len(p) > 2: parts.append(p)
        for p in parts:
            if i in m.uv: UV[len(F)] = m.uv[i]
            F.append(list(p)); M.append(m.m[i]); SM.append(m.s[i])
    m.f, m.m, m.s, m.uv = F, M, SM, UV; return m
def loosen(m, key):
    """Give faces with different keys their own corners, so that each stone can have its own tone."""
    seen, v, t = {}, [], []
    for i, f in enumerate(m.f):
        k = key(i); g = []
        for a in f:
            if (a, k) not in seen: seen[a, k] = len(v); v.append(m.v[a]); t.append(m.t[a])
            g.append(seen[a, k])
        m.f[i] = g
    m.v, m.t = v, t; return m
def hollows(m, reach=.22, dark=.62, rays=20, seed=1, only=None):
    """Dirt in the hollows of a carved or moulded piece: rays from every corner, the more of them end near by, the darker it is."""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    n = normals(m); vn = np.zeros((len(m.v), 3)); [vn.__setitem__(a, vn[a] + n[i]) for i, f in enumerate(m.f) for a in f]; tree = BVHTree.FromPolygons(m.v, m.f); r = np.random.default_rng(seed).normal(0, 1, (rays, 3)); r /= np.linalg.norm(r, axis=1)[:, None]
    for i, p in enumerate(m.v):
        if only is not None and not only[i]: continue
        q = Vector(vn[i]).normalized(); hit = 0.
        for d in r:
            d = Vector(d) + q * 1.05; d.normalize(); h = tree.ray_cast(Vector(p) + q * .004, d, reach)
            if h[0] is not None: hit += 1 - h[3] / reach
        k = 1 - dark * min(1, 1.5 * hit / rays); m.t[i] = tuple(c * k ** e for c, e in zip(m.t[i], (1, 1.02, 1.05)))
    return m
def foot_dirt(z, base=G): return 1 - .20 * math.exp(-max(0, z - base) / .5)
def small(m, limit=.42):
    """Corners that belong to narrow faces only: dirt may gather there without a shadow creeping over a whole wall."""
    ok = np.ones(len(m.v), bool); v = np.array(m.v)
    for f, k in zip(m.f, m.m):
        if k in ('joint', 'pier', 'plinth', 'pile') or np.sort(np.ptp(v[f], axis=0))[1] > limit: ok[f] = False
    return ok
def dress(name, m, frame, walls=True):
    """Materials and tones for one finished mesh in its own frame. Returns {piece: mesh}, cut into lengths of about 15 m."""
    if set(m.m) == {'relief'}: c = next((v for k, v in CARVED.items() if name.startswith(k)), (.97, .945, .91)); m.t = [c] * len(m.v)
    if 'joinery' in m.m:      # white paint, the brightest thing on the front (306, 315): grey only on the bottom rail and as a thin line in the corners
        wood = np.zeros(len(m.v), bool); wood[[a for f, k in zip(m.f, m.m) if k == 'joinery' for a in f]] = True; m.t = [mixed((1, 1, .99), 1 - .22 * math.exp(-max(p[2], 0) / .05)) if w else t for p, t, w in zip(m.v, m.t, wood)]; hollows(m, .03, .30, 14, only=wood)
    if 'stone' not in m.m: return {name: m}
    seed = int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
    if not walls:      # a piece that stands in many places
        m.t = [mixed(t, .93 * (foot_dirt(p[2], FLOOR) if name == 'colblock' else 1)) for t, p in zip(m.t, m.v)]; m.m = ['lioz' if k == 'stone' else k for k in m.m]; return {name: hollows(m, dark=.8 if name.startswith('cap_') else .62)}
    if name.startswith(('pavilion', 'link', 'side_w', 'side_e', 'portico_wall')):
        cut(m, SPLIT)
    n = normals(m); c = np.array([np.mean([m.v[a] for a in f], 0) for f in m.f]); key = [''] * len(m.f); lone = [t == (1, 1, 1) for t in m.t]; ped = name in ('entablature', 'pediment')
    for i, mat in enumerate(m.m):
        if mat != 'stone': continue
        o, y, z = c[i]; low = z < SPLIT; k = None
        if name.startswith('annex') or name == 'annex_e': k = 'an'
        elif ped and abs(n[i][1]) > .8 and o < PFRIEZE - .1: k = 'le' if y > MID else 'lw'      # returns of the portico weather like the wings beside them (303)
        elif name == 'back' or name.startswith('crown_b'): k = 'ba'
        elif low: k = None
        elif ped: k = None if n[i][2] < -.75 and z < 12.3 or o < PFRIEZE - .4 and z < 13 else 'ped'
        elif frame == 'front': k = section(y) if not (name.startswith('attic') and BACK[0] < y < BACK[1]) else 'mid'
        elif frame in ('west', 'east'): k = 'sw' if frame == 'west' else 'se'
        if name in ('roof', 'steps'): k = None
        if k: m.m[i] = 'facade_st_' + k; key[i] = 'ledge' if n[i][2] > .8 and z > 6.05 else 'sheet'      # a ledge has corners of its own, or its dirt creeps up the wall behind it: that was the dark band of the attic
        else: key[i] = (round(y / .55), z > .4) if abs(n[i][2]) < .75 or z > 2.4 else (round(y / .55), 'flat')
    for i, f in enumerate(m.f):      # a side a few millimetres deep lights up in the grazing sun as a white line
        if m.m[i] == 'plinth' and abs(n[i][1]) > .5 and np.ptp([m.v[a][0] for a in f]) < .05: key[i] = 'sliver'
    loosen(m, lambda i: key[i]); up = np.full(len(m.v), -1.); kind = [''] * len(m.v)
    for i, f in enumerate(m.f):
        for a in f: up[a] = max(up[a], n[i][2]); kind[a] = key[i]
    for a, p in enumerate(m.v):
        if kind[a] in ('sheet', 'ledge'):
            h = math.sin(round(p[1] * 1.3) * 12.9898 + round(p[2] * 9) * 78.233) * 43758.5453 % 1; m.t[a] = mixed((1, .985, .96), .50 + .38 * h) if kind[a] == 'ledge' else m.t[a]
        elif kind[a] == 'sliver': m.t[a] = (.3, .29, .28)
        elif kind[a] and m.t[a] == (1, 1, 1): rnd = random.Random(f'{seed}{kind[a]}'); q = tone(rnd, .18); g = foot_dirt(p[2]) * (1 - .16 * math.exp(-abs(SPLIT - p[2]) / .22) if p[2] < SPLIT + .01 else 1); m.t[a] = mixed(q, g * (.35 if up[a] > (.6 if p[2] < 2 else .8) else 1))
    m.m = ['lioz' if k == 'stone' else k for k in m.m]
    if name not in ('roof', 'back', 'ceiling'): hollows(m, .24, .45, 14, only=small(m))
    lo, hi = np.min([p[1] for p in m.v]), np.max([p[1] for p in m.v]); parts = max(1, math.ceil((hi - lo) / 16))
    if parts == 1: return {name: m}
    return {f'{name}_{k}': q for k, q in sorted(m.split(lambda mat, p: chr(97 + min(parts - 1, int((p[1] - lo) / (hi - lo) * parts)))).items())}
def veil(name, m):
    """After pale(): the ochre-brown of the portico (303, 326), the pink wall inside the west side's arches (318), and stone without pits for the ceiling."""
    if name.startswith('ceiling'):      # a material without a picture takes its whole colour from the corners: the mean of `lioz`
        for a in {a for f, k in zip(m.f, m.m) if k == 'lioz' for a in f}: m.t[a] = tuple(t * v for t, v in zip(m.t[a], (.72, .645, .525)))
        m.m = ['plain' if k == 'lioz' else k for k in m.m]
    if name.startswith(('portico_wall', 'ceiling')):
        for i, p in enumerate(m.v): k = 1. if name == 'ceiling' else .65 + .35 * min(1, max(0, (p[2] - 6) / 5)); m.t[i] = tuple(t * (1 - k * (1 - v)) for t, v in zip(m.t[i], (.86, .775, .685)))
    if name.startswith(('side_w', 'side_e')):
        o0 = SIDE_PAV - RECESS.depth
        for f in m.f:
            if all(abs(m.v[a][0] - o0) < .004 and TERRACE - .2 < m.v[a][2] < 10.9 for a in f):
                for a in f: m.t[a] = (1., .84, .78)
    return m
def side_frames(m):
    """The mouldings that run round west side, back and east side are made in the front's frame: give each side its own."""
    out = {}
    for k, q in m.split(lambda mat, p: 'w' if p[1] < X0 + 1.5 and p[0] > WALL - Y1 + .02 + abs(p[1] - X0) - .4 else 'e' if p[1] > X1 - 1.5 and p[0] > WALL - Y1 + .02 + abs(p[1] - X1) - .4 else 'b').items():
        f = {'w': lambda o, y: (X0 + SIDE - y, o - WALL), 'e': lambda o, y: (y - X1 + SIDE, WALL - o), 'b': lambda o, y: (WALL - o - Y1 + SIDE, -y)}[k]; q.v = [(*f(o, y), z) for o, y, z in q.v]; out[k] = q
    return out

# ---------------------------------------------------------------- repeating maps of our own
def rgb(c): return hexc(c)
def band(h, w, pz, py, big, small, beta, seed, flat=1.):
    """Cloud noise by size in metres: shapes from big down to small, at pz x py pixels a metre, so that a pit is as big on every map; flat > 1 draws it out level, like the bedding of the stone."""
    r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(h)[:, None] * pz, np.fft.rfftfreq(w)[None] * py * flat).astype(np.float32); k = np.where((f > 1 / big) & (f < 1 / small), np.maximum(f, 1e-3) ** -beta, 0).astype(np.float32)
    a = np.fft.irfft2(k * np.exp(1j * r.uniform(0, math.tau, k.shape).astype(np.float32)), (h, w)); return (a / a.std()).astype(np.float32)
def limestone(h, w, pz, py, seed, pits=1., cloud=1.):
    """Old lioz near the eye (303 enlarged): one pale tone, short level scratches of the bedding, fine pits evenly all over; no clusters, they repeat. cloud: how much ochre and brown. Colour factor round 1. No normal map: the sun stands 1.4 degrees off this front, and what WebP leaves of so faint a relief lights up as pale blots."""
    n = lambda *a, **k: band(h, w, pz, py, *a, seed + n.i.pop(), **k); n.i = list(range(10)); rusty = smooth(.4, 2.4, n(.16, .012, 1.) + .5 * n(1.1, .2, 1.2)) * cloud; big, hue = n(1.6, .12, 1.5), n(1.2, .15, 1.6); bed, fine = n(.25, .006, .8, flat=9), n(.03, .003, .4)
    hole = smooth(1.5, 2.3, n(.018, .0055, .2)) * pits * 1.7 * smooth(-1., 1.3, band(h, w, pz, py, 1.4, .3, 1.3, seed + 20)); line = smooth(1.5, 2.8, bed + .4 * big)
    c = (1 + .007 * big + .012 * bed + .022 * fine)[..., None] * (1 + smooth(-.4, 2.2, hue)[..., None] * np.float32([.003, -.001, -.006])) * (1 - rusty[..., None] * np.float32([.05, .08, .12])); c *= 1 - (.15 * hole + .06 * line)[..., None] * np.float32([.92, 1., 1.10]); return c
def edge_of(d, wob, width):
    """How much of a joint lies at the distance d (metres) from its line; the noise wob moves its edges and breaks it."""
    return np.maximum(smooth(width, width * .3, np.abs(d) + .0011 * wob), .62 * smooth(.0042, .0015, np.abs(d) + .0004 * wob))
HUE = np.float32((1.085, 1., .872))                   # colour of the old lioz in linear light: 306 in the sun and 303 under cloud give red over blue 1.11 to 1.17
LIFT = 1.15                                           # pale cream in sun (303, 316); lioz lands at .71, about as far as a white limestone goes
def mean(c, rgb, part=slice(None), lift=LIFT):
    """Bring the picture to the brightness of a linear mean colour and to the hue of our stone; part: the rows that count."""
    lin = lambda a: np.where(a < .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4); w = np.float32((.2126, .7152, .0722)); rgb = HUE * lift * (np.float32(rgb) @ w) / (HUE @ w)
    for _ in range(4): c = c * (rgb / lin(np.clip(c[part][::4, ::4], 0, 1)).mean((0, 1))) ** .45
    return c.astype(np.float32)
def lioz():
    """Repeating stone without joints, 3.4 m to a side: bands, bases, mouldings, steps. Same mean as the kit's `stone`."""
    n = 2048; c = limestone(n, n, n / 3.4, n / 3.4, 70, .8, .06); c *= veils(n, n, n / 3.4, n / 3.4, 75, .4); tex.save(mean(c * rgb('d5d1c8'), (.675, .616, .534)), 'lioz_c', 55)
def veils(h, w, pz, py, seed, k=1.):
    """Weathering of old lioz that has no place of its own (303): ochre and pink veils, some worn pale spots. A colour factor."""
    n = lambda big, small, s: band(h, w, pz, py, big, small, 1.2, seed + s, flat=.4); fine = band(h, w, pz, py, .12, .008, .8, seed + 3, flat=.25)
    ochre, pink, pale = smooth(.2, 2.6, n(.8, .06, 1) + .9 * fine), smooth(.4, 2.4, n(.6, .08, 2) - .7 * fine), smooth(.9, 2.3, n(.5, .06, 4) + .3 * fine)
    return (1 - k * (ochre[..., None] * np.float32([.05, .085, .13]) + pink[..., None] * np.float32([.0, .075, .08]))) * (1 + .09 * k * pale)[..., None]
def weather(c, h, w, pz, py, Y, Z, rnd):
    """Dirt by place on the foot and the banded floor: runs below the string course and the top of the plinth, a darker uneven lowest course, pitted patches and a few repairs."""
    n = lambda big, small, s, **q: band(h, w, pz, py, big, small, 1.2, 500 + s, **q); c *= veils(h, w, pz, py, 510, .55); blot, run, fine = n(1.3, .15, 1), n(.5, .02, 2, flat=.07), n(.12, .01, 3)
    for top, l, k in ((STRING[0], .75, .34), (PLINTH, .40, .22), (.80, .2, .14)): d = top - Z; c *= 1 - (k * smooth(-.4, 2., run + .5 * blot) * np.exp(-np.maximum(d, 0) / l) * (d > 0) + .9 * k * np.exp(-np.maximum(d, 0) / .025) * (d > 0))[..., None] * np.float32([.66, .88, 1.12])
    low = smooth(.19, -.19, Z - .60 - .09 * blot - .06 * fine); c *= 1 - (low * (.11 + .09 * smooth(-1., 1., blot + fine)))[..., None] * np.float32([.92, 1., 1.08])
    c *= 1 - (.11 * smooth(-.3, 1.8, n(.6, .03, 6, flat=.5) + .3 * fine) * smooth(PLINTH + .02, PLINTH - .02, Z))[..., None] * np.float32([.85, 1., 1.15])      # the slabs of the foot are more marked than the bands (303)
    c *= 1 - (.34 * smooth(.9, 1.9, n(.7, .1, 4)) * smooth(.9, 2.0, n(.035, .008, 5)))[..., None]
    for i in range(10):      # repairs: a set-in piece, a shade off, with a hairline round it
        y, z0 = rnd.uniform(.3, 11.0), JOINTS[rnd.randrange(12)] + .04 if i < 7 else rnd.choice((.18, .92, 1.25)); a, b = rnd.uniform(.14, .42), rnd.uniform(.12, .24); d = np.minimum(np.minimum(Y - y, y + a - Y), np.minimum(Z - z0, z0 + b - Z))
        c *= np.where((d > 0)[..., None], np.float32(rnd.choice(((1.07, 1.07, 1.06), (.93, .92, .90), (1.03, .99, .95)))), 1.) * (1 - .14 * ((d > -.001) & (d < .004)))[..., None]
    return c
def plinth(name='plinth', worn=False, seed=80):
    """Foot and banded ground floor, 11.6 m long (seamless) from z -.9 to the string course (pile: to 1.72); below 1.72 two courses of mixed slabs, nearly clean, with painted straight hair joints and an uneven dirty foot. worn (picture `pile`): ramps, lamp pedestals, blocks at the steps and under the columns are grey and patchy, with lichen, black runs under the cap and dark crumbled joints (303, 326)."""
    h, w, L, H = (1024, 4096, 11.6, 2.62) if worn else (2048, 4096, 11.6, WALLPIC); pz, py = h / H, w / L; rnd = random.Random(303 + worn); c = limestone(h, w, pz, py, seed, .8, 0.); old = limestone(h, w, pz, py, seed, 1.7, .5); wob, rag, blot = band(h, w, pz, py, .30, .012, 1.1, seed + 10), band(h, w, pz, py, .25, .03, 1.2, seed + 11), band(h, w, pz, py, 2.5, .10, 1.3, seed + 12); Y, Z = (np.arange(w) + .5)[None] / py, (np.arange(h) + .5)[:, None] / pz - .9
    wob = wob * (1. if worn else .25); joint = edge_of(Z - .80, wob, .006 if worn else .0035); chip = np.zeros((h, w), np.float32); rust = chip.copy(); tones = [HUES_S[i] * g for i, g in ((0, 1.03), (2, 1.), (3, 1.02), (0, .95), (1, 1.), (2, .975), (4, .985)) + ((0, .87), (3, .91)) * worn]      # worn: some whole blocks are greyer
    for z0, z1, y0 in ((-.9, .80, .35), (.80, 1.72, 0.)):
        e = [y0]
        while e[-1] < y0 + L - 1.9: e.append(e[-1] + rnd.choice((.62, .85, 1.05, 1.3, 1.55, 1.85)) * rnd.uniform(.92, 1.08))
        row = (Z >= z0) & (Z < z1)
        for a, b in zip(e, e[1:] + [y0 + L]):
            y = (Y - a) % L; k = rnd.choice((.4, .7, 1.) if worn else (0., 0., 0., .2)); c = np.where((row & (y < b - a))[..., None], (c + (old - c) * k) * rnd.choice(tones) * rnd.uniform(.98, 1.02), c); d = np.minimum(y, L - y); k = rnd.choice((.0045, .006, .009) if worn else (.002, .0025, .003)); joint = np.maximum(joint, row * edge_of(d, wob, k)); rust = np.maximum(rust, row * rnd.choice((0, .35, .8) if worn else (0, 0, 0, .25)) * np.exp(-d / .035) * smooth(-.6, 1.2, rag))
    z = np.maximum(Z - G, 0); foot = .28 * np.exp(-z / .05) * (1 + .22 * rag) + .15 * smooth(1.25, .0, z / (.24 + .10 * np.clip(blot, -1.5, 1.5)) + .10 * rag); c = c * rgb('d3ccbf')
    if worn:
        lich = smooth(-.2, 2.4, band(h, w, pz, py, 1.5, .12, 1.3, seed + 13) + .25 * rag); pit = smooth(1.5, 2.4, band(h, w, pz, py, .02, .006, .3, seed + 14) + 1.1 * lich); run = band(h, w, pz, py, .9, .08, 1.5, seed + 15, flat=.25); deep = np.maximum(1.54 - Z, 0)
        where = np.clip(np.exp(-np.abs(Z - .12) / .22) + np.exp(-np.abs(1.54 - Z) / .12) + 2 * joint + smooth(1., 2., blot * 1.6), 0, 1); c *= 1 - ((.05 * lich + .22 * pit) * where)[..., None] * np.float32([.95, 1., 1.04]); c *= 1 - np.clip(.24 * smooth(-.2, 2.2, run + .2 * rag) * np.exp(-deep / .13) + .20 * np.exp(-deep / .04), 0, .6)[..., None]      # grey patches that fade into pits; runs only below the cap
    c *= 1 - (np.clip(foot, 0, .7))[..., None] * np.float32([.92, .96, 1.]); c *= 1 - (.30 * np.clip(rust, 0, 1))[..., None] * np.float32([.25, .62, 1.05]); c *= 1 - (.30 * chip)[..., None]; c *= 1 - (joint * (.38 + .14 * rag.clip(-1, 1) if worn else .26))[..., None] * np.float32([.72, 1., 1.2])
    if not worn: c = weather(c, h, w, pz, py, Y, Z, rnd)
    c += smooth(-.10, -.25, Z)[..., None] * (.3 - c)      # below the pavement nobody sees it: one tone costs no bytes
    i = int((G + .9) * pz)
    if worn: c = mean(c, (.465,) * 3, slice(i, None))
    else: j = int((PLINTH + .9) * pz); c = np.concatenate((mean(c[:j], (.545,) * 3, slice(i, None)), mean(c[j:], (.60,) * 3)))
    tex.save(c, name + '_c', 50 if worn else 46)
def pile(): plinth('pile', True, 380)
PIER = 1.7                                            # width of one of the four pilasters in the picture
def pier():
    """Four pilasters side by side, 9.2 m high from z 2.3: each one shaft of one stone tone from the base to the capital, a few hair joints, coarse pits, grey runs from the capital and a dirty foot (303, 306)."""
    h, w = 4096, 2048; pz, py = h / 9.2, w / (4 * PIER); c = limestone(h, w, pz, py, 100, 1.7, .08); Y, Z = (np.arange(w) + .5)[None] / py, (np.arange(h) + .5)[:, None] / pz + 2.3; wob, blot = band(h, w, pz, py, .30, .012, 1.1, 110), band(h, w, pz, py, 2.5, .30, 1.6, 111); run = band(h, w, pz, py, .5, .02, .7, 112, flat=.08); i = (Y / PIER).astype(int); joint = np.zeros((h, w), np.float32)
    for k, zs in enumerate(((4.35, 6.9, 9.4), (3.9, 6.3, 8.2, 10.2), (4.7, 7.4, 9.9), (4.1, 6.6, 8.9))):
        for z in zs: joint = np.maximum(joint, (i == k) * edge_of(Z - z, wob, .004) * (.5 + .5 * smooth(-.8, .8, blot)))
        for n, (a, b) in enumerate(zip((0, *zs), (*zs, 99))): c = np.where(((i == k) & (Z >= a) & (Z < b))[..., None], c * HUES_S[(2 * k + n * 3 + 1) % 5] * (1.02, .97, 1., .985)[(k + n) % 4], c)      # each block its own tone
    k = .09 * smooth(-.2, 2.2, run + .5 * blot) * np.exp(-np.maximum(11 - Z, 0) / .3) + .11 * np.exp(-(Z - 2.3) / .12) * (1 + .3 * blot)
    k += .13 * smooth(.0, 2.1, band(h, w, pz, py, 1.3, .06, 1.5, 113, flat=.3) + .6 * blot) * (.3 + np.exp(-np.abs(Z - 6.1) / 1.1) + np.exp(-np.abs(11 - Z) / 1.6)) + .07 * np.exp(-np.maximum(STRING[0] - Z, 0) / .08) * (Z < STRING[0]); c *= veils(h, w, pz, py, 120, .4)
    c = c * rgb('d5cfc4') * (1 - np.clip(k, 0, .6)[..., None] * np.float32([.86, .92, 1.])); c *= 1 - (.30 * joint)[..., None] * np.float32([.72, 1., 1.2]); tex.save(mean(c, (.665, .592, .482)), 'pier_c', 38)
def hewn():
    """Hacked faces of the annex piers, 1 m wide by .5 m high, two in one picture (318): below the weathered one, above the one under black crust. Mid-grey, hollows of 1 to 6 cm that run together, crust gathered in patches and along the top edge of the block (v = .96 of its half)."""
    n, h = 2048, 1024; out, deep = [], []
    B = lambda big, small, beta, s, **q: band(h, n, 2048, 2048, big, small, beta, 330 + s, **q)
    lip, mott, patch = B(.012, .003, .6, 0), B(.25, .012, 1.2, 1), B(.45, .09, 1.4, 4); a, big = B(.045, .011, .5, 2, flat=1.5), B(.13, .03, 1.2, 3, flat=1.3)
    hole = np.maximum(smooth(.15, .9, a + .75 * big + .14 * lip), .6 * smooth(.9, 1.7, B(.02, .006, .5, 7))); up = np.clip(np.roll(hole, -7, 0) - np.roll(hole, 7, 0), -1, 1)      # up > 0: the face looks down and lies in shade
    v = (np.arange(h)[:, None] + .5) / h; edge = np.maximum(smooth(.80, .95, v + .03 * mott), .5 * smooth(.45, .30, v - .03 * mott))
    for k, dark in enumerate((.20, .50)):
        crust = np.clip(smooth(.0, 1.6, patch + .4 * big) + (.6 + .4 * k) * edge, 0, 1); c = rgb('c2bbb0') * (1 + .10 * mott + .03 * lip)[..., None]
        c *= (1 - (.47 if k else .16) * hole * (.35 + .65 * crust) - dark * crust * .55 - .20 * np.clip(-up, 0, 1) + .09 * np.clip(up, 0, 1))[..., None]; out.append(c); deep.append((-9. if k else -4.5) * hole + .5 * lip + .8 * mott)
    tex.save(mean(np.concatenate(out), (.335, .310, .270)), 'hewn_c', 62); tex.save(tex.normal(np.concatenate(deep), .16)[::2, ::2], 'hewn_n', 70)
TILES = 32                                            # columns and rows in the picture
def roof():
    """32 columns by 32 rows of old canal tiles: dark red-brown, every tile its own tone, black growth in the valleys and at the overlaps, a few newer or bleached ones (306, 314)."""
    n = 2048; k = n // TILES; r = np.random.default_rng(1846); y, x = np.mgrid[0:n, 0:n]; i, j = x // k, y // k; u, v = x % k / k, y % k / k      # v runs up the slope; the lower end of a tile lies on the one below
    kind = r.random((TILES, TILES))[j, i]; hue = r.normal(0, 1, (TILES, TILES))[j, i]; light = r.normal(0, 1, (TILES, TILES))[j, i]; a, b = tex.fbm(n, n, 1.3, 3, 1), tex.fbm(n, n, .8, 24, 2)
    c = rgb('b8765f')[None, None] * (1 + .15 * light + .05 * a + .05 * b)[..., None]; c[..., 1:] *= (1 + .05 * hue)[..., None]
    for lo, hi, col, m in ((0, .05, 'c47c5b', .8), (.05, .11, 'bba28c', .65), (.11, .22, '7c5143', .7)): c += (((kind >= lo) & (kind < hi)) * m)[..., None] * (rgb(col) - c)
    c *= (1 + .10 * r.normal(0, 1, TILES)[j])[..., None]; moss = smooth(.55, 1.5, a + .35 * b + .25 * light); c += (.22 * moss)[..., None] * (rgb('46412f') * (1 + .25 * light)[..., None] - c)      # rows differ; whole patches have gone dark and green (307, 308)
    hump = np.sin(u * math.pi); valley = smooth(.42, .05, hump); lap = smooth(.16, .02, v + .03 * b); soot = np.clip(.70 * valley + .60 * lap * hump + .24 * smooth(.35, 1.5, -a + .45 * b + .35 * light), 0, .92); c *= 1 - soot[..., None] * np.array([.74, .76, .74]); c *= 1 + (.12 * smooth(.16, .24, v) * smooth(.5, .28, v) * hump)[..., None]
    tex.save(c, 'roof_c', 76); nn = tex.normal(np.where(v < .06, 9 * v / .06, 9 - 6 * v) * (.35 + .65 * hump) + .7 * b, .10); tex.save(nn[::2, ::2], 'roof_n', 72)
def _mosaic(w_m, h_m, w, h, pattern, seed, stone=.052):
    """Small black and white stones laid row by row; pattern(x, y) gives black (1) or white (0). A joint also runs along every change of colour, so stones end there as if cut."""
    r = np.random.default_rng(seed); X, Y = np.meshgrid((np.arange(w) + .5) * w_m / w, (np.arange(h) + .5) * h_m / h); a, b = tex.fbm(h, w, 1.2, 3, seed) * .006, tex.fbm(h, w, 1.2, 3, seed + 1) * .006; X, Y = X + a, Y + b
    row = np.floor(Y / stone).astype(int); rows = int(h_m / stone) + 3; off = r.uniform(0, 1, rows); col = X / stone / 1.05 + off[row % rows]; wob = .16 * np.sin(col * 2.4 + row * 1.7); col = col + wob; i = np.floor(col).astype(int); fx, fy = col - i, Y / stone - row
    e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); t = r.normal(0, 1, (rows, int(w_m / stone) + 5)); tn = t[row % rows, i % t.shape[1]]; p = pattern(X, Y).astype(np.float32); d = sum(np.abs(p - np.roll(p, k, ax)) for k in (2, -2) for ax in (0, 1)) > 0; j = np.maximum(smooth(.13, .04, e), d * .9); n = tex.fbm(h, w, .9, 20, seed + 2); big = tex.fbm(h, w, 1.8, 1, seed + 3)
    c = rgb('c2bbad') * (1 + .09 * tn)[..., None]; c = np.where(p[..., None] > .5, rgb('2b2b2c') * (1 + .16 * tn)[..., None], c) * (1 + .035 * n + .05 * big)[..., None]; c += (j * .82)[..., None] * (rgb('6b6154') - c); return c, tex.normal(3 * np.minimum(e, .22) / .22 + .3 * tn + .3 * n, .16)
def floor():
    """One bay of the portico floor, 3.22 by 4.25 m: eight-leaved flower in a frame, dark bands on the column axes (339); and the ramp's black field with white bars and borders (303), 4.25 m to a side."""
    def bay(x, y):
        u, v = x - 1.61, y - 2.12; r, t = np.hypot(u, v), np.arctan2(v, u); edge = np.minimum(1.61 - np.abs(u), 2.12 - np.abs(v)); leaf = r < 1.12 * np.abs(np.cos(4 * t)) ** .55; ring = np.abs(r - 1.24) < .055; core = (r < .22) & (r > .09); vein = np.abs(((t * 4 / math.pi + .5) % 1) - .5) < .035 / np.maximum(r, .2)
        corner = np.hypot(np.abs(u) - 1.12, np.abs(v) - 1.62); return ((leaf & (r > .30) & ~vein) | ring | core | (np.abs(corner - .24) < .05) | (corner < .11) | (edge < .13) | ((edge > .22) & (edge < .28))).astype(int)
    def ramp(x, y):
        e = np.minimum(y, 4.25 - y); bars = ((x + np.abs(y - 2.12) * .95) % 1.0625) < .42; return 1 - (((e > .13) & (e < .24)) | ((e > .37) & (e < .52)) | (bars & (e > .70))).astype(int)
    for name, f, w, seed in (('floor', bay, 3.22, 1), ('ramp', ramp, 4.25, 2)): c, nn = _mosaic(w, 4.25, 1024, 1024, f, seed); tex.save(c, name + '_c', 76); tex.save(nn[::2, ::2], name + '_n', 72)
def rooms():
    """Behind the windows, 4 x 4 rooms in one sheet, y upwards: 0-7 dim blue-grey, each a little different; 8-11 curtains; 12-15 a blind let down by a third to a half (306)."""
    r = np.random.default_rng(2022); W, H = 128, 256; sheet = np.zeros((4 * H, 4 * W, 3), np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); x /= W; y /= H
    for i in range(16):
        c = np.array([.225, .255, .295]) * ((.6 + .6 * y ** 2) * (1 + .15 * tex.fbm(H, W, 1.8, 1, 60 + i)) * r.uniform(.7, 1.3))[..., None]
        if 8 <= i < 12: e = np.minimum(x, 1 - x) - (.16, .24, .12, .3)[i - 8] * (.55 + .45 * y ** 2); k = smooth(.015, -.015, e)[..., None]; c += k * (np.array(((.40, .385, .345), (.36, .29, .19), (.44, .43, .40), (.33, .25, .16))[i - 8]) * (1 + .12 * np.sin(x * 130 + 3 * y) - .2 * y)[..., None] - c)
        if i > 11: lo = (.62, .50, .70, .56)[i - 12]; k = smooth(lo - .004, lo + .004, y); cloth = np.array([.40, .385, .345]) * (1 + .03 * np.sin(y * 300) + .05 * np.sin(x * 11) - .3 * (np.abs(y - lo - .010) < .007))[..., None]; c += k[..., None] * (cloth - c)
        c *= (1 - .45 * smooth(.80, 1, y) - .25 * smooth(.1, 0, x) - .25 * smooth(.9, 1, x))[..., None]; sheet[(i // 4) * H:(i // 4 + 1) * H, (i % 4) * W:(i % 4 + 1) * W] = c
    tex.save(sheet[:, np.arange(1024) // 2], 'rooms_c', 88)
def foyer():
    """What one sees through the annex doors, 2.5 m wide by 3.3 m high (318): a dim room out of focus. Two of them side by side."""
    h, w = 512, 1024; r = np.random.default_rng(318); Z = (np.arange(h) + .5)[:, None] / h * 3.3; c = rgb('211f1d') * (.6 + .5 * smooth(.4, 2.2, Z) * smooth(3.3, 2.4, Z))[..., None] * np.ones((1, w, 1), np.float32)
    for _ in range(26): x, z, a, b = r.integers(0, w - 90), r.integers(0, h - 200), r.integers(30, 90), r.integers(50, 200); c[z:z + b, x:x + a] *= r.uniform(.7, 1.45)
    for k in (16, 16, 16): 
        for ax in (0, 1): c = sum(np.roll(c, q, ax) for q in range(-k, k + 1, 4)) / (k // 2 + 1)
    tex.save(np.clip(c, 0, 1), 'foyer_c', 80)
def poster():
    """Two sheets for the cases beside the west door, .85 x 1.46 m each: plain type on a quiet ground. Own design, our own words."""
    w, h = 1024, 1024; cw = w // 2; X, Y = (np.arange(w) % cw + .5) / cw * .854, ((np.arange(h) + .5) / h * 1.464)[:, None]; i = np.arange(w)[None] // cw; px, pz = cw / .854, h / 1.464; c = np.where((i == 0)[..., None], rgb('33392f'), rgb('3d3440')) * np.ones((h, 1, 1), np.float32)
    lines = lambda k, rows: letters_mask([t for t, *_ in rows], w, h, lambda n, lx, lz: lambda a, b: ((k * .854 + .07 + a * rows[n][2]) * px, (rows[n][1] + b * rows[n][2]) * pz)); ink = np.zeros((h, w), np.float32)
    for k, rows in ((0, (('TEATRO NACIONAL', 1.36, .062), ('D. MARIA II', 1.29, .062), ('O RIO', .98, .21), ('E A NOITE', .80, .135), ('sala grande', .33, .060), ('quarta a domingo, 19h00', .25, .048), ('bilheteira: 14h00 às 19h00', .18, .040))), (1, (('TEATRO NACIONAL', 1.36, .062), ('D. MARIA II', 1.29, .062), ('CARTAS', .42, .165), ('DE LISBOA', .27, .130), ('sala pequena, sábados às 21h00', .13, .040)))): ink = np.maximum(ink, lines(k, rows))
    d = np.hypot(X - .43, Y - .86); art = np.where(i == 0, (np.abs(Y - .56 - .018 * np.sin(X * 22)) < .006) | (np.abs(Y - .60 - .018 * np.sin(X * 22 + 1)) < .006) | (np.abs(Y - .64 - .018 * np.sin(X * 22 + 2)) < .006), (np.abs(X - .43) < .27) & (np.abs(Y - .86) < .18) & ((np.abs(np.abs(X - .43) - .255) < .012) | (np.abs(np.abs(Y - .86) - .168) < .012) | (np.abs(np.abs(X - .43) * .62 - (Y - .86) - .012) < .008) & (Y < 1.03)))
    c += (.85 * ink + .55 * art * (ink < .1))[..., None] * (rgb('b9b2a0') - c); c *= (1 + .02 * tex.fbm(h, w, 1.6, 2, 5) - .22 * smooth(.05, 0, np.minimum(np.minimum(X, .854 - X), np.minimum(Y, 1.464 - Y))))[..., None]; tex.save(c, 'poster_c', 86)
def shaft():
    """A column unrolled, 3.0 m round (seamless) by 9.2 m high from z 2.3: pale, clouded, coarsely pitted all over, chipped along three uneven joints, grey runs under the joints and the capital, a dirty foot (303, 339)."""
    h, w = 4096, 1024; pz, py = h / 9.2, w / 3.; c = limestone(h, w, pz, py, 200, 1.7, .08); Z = (np.arange(h) + .5)[:, None] / pz + 2.3; J = (4.52, 6.93, 9.35); wob, blot, run = band(h, w, pz, py, .30, .012, 1.1, 210), band(h, w, pz, py, 1.5, .25, 1.5, 211), band(h, w, pz, py, .5, .02, .7, 212, flat=.08); c *= veils(h, w, pz, py, 220, .35); c = c * rgb('cbc5ba') * (HUES_S[[3, 0, 2, 1]] * np.float32([[1.0], [.97], [1.015], [.98]]))[np.digitize(Z, J)]
    k = sum(q * smooth(-.1, 1.9, run + .4 * blot) * np.exp(-np.maximum(t - Z, 0) / l) * (Z < t) for t, l, q in ((11.0, .4, .15), (9.35, .3, .05), (6.93, .3, .06), (4.52, .3, .05))) + .10 * np.exp(-(Z - 2.3) / .14) * (1 + .3 * blot); c *= 1 - np.clip(k, 0, .7)[..., None] * np.float32([.82, .88, .96])
    j = sum(edge_of(Z - q, wob, .006) for q in J).clip(0, 1); chip = sum(edge_of(Z - q, 4 * wob, .016) for q in J).clip(0, 1) * smooth(.5, 1.6, band(h, w, pz, py, .5, .05, 1., 213)); c *= 1 - (.33 * j + .14 * chip)[..., None] * np.float32([.72, 1., 1.2]); tex.save(mean(c, (.505, .462, .385)), 'shaft_c', 45)
RAIL = 1.31, .85                                      # width and height of the picture of a railing
def rail():
    """Cast iron railing of the first floor, near-black dark grey-green (303, 326, 339): plain bars 14 mm thick, wide gaps between them, a narrow band of scrolls at the foot and one under the hand rail. The holes are see-through."""
    n = 512; x, z = np.meshgrid((np.arange(n) + .5) / n * RAIL[0], (np.arange(n) + .5) / n * RAIL[1]); g = RAIL[0] / 14; u = (x + g / 2) % g - g / 2; v = x % g - g / 2; near = lambda d, r: smooth(r + .002, r - .002, d)      # u: from the next bar, v: from the middle between two
    a = near(np.abs(u), .0075); [a := np.maximum(a, near(np.abs(z - q), .009)) for q in (.012, .135, .735, .838)]
    for q in (.072, .787):
        for s in (-1, 1): a = np.maximum(a, near(np.abs(np.hypot(v - s * .019, z - q - s * .016) - .022), .0055)); a = np.maximum(a, near(np.abs(np.hypot(v + s * .019, z - q + s * .016) - .022), .0055))
    c = rgb('27322f') * (1 + .12 * band(n, n, n / RAIL[1], n / RAIL[0], .3, .01, 1., 28))[..., None]; im = bpy.data.images.new('rail_c', n, n, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.dstack([np.clip(c, 0, 1), a]).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(tex.TEX / 'rail_c.webp'), quality=80); bpy.data.images.remove(im)
def paintwork():
    """White paint of the windows, 1 m to a side: brush marks along the wood, no clouds."""
    n = 512; B = lambda *a, **k: band(n, n, n, n, *a, **k); tex.save(mean(rgb('e4e2dc') * (1 + .015 * B(.2, .004, .8, 42, flat=.15))[..., None], (.76, .75, .72), lift=1.), 'paintwork_c', 76)
TITLES = (('A CASA', 'DAS', 'MÁSCARAS'), ('O RIO', 'E A NOITE'), ('CARTAS', 'DE LISBOA'), ('O ÚLTIMO', 'MAR'))      # invented plays; two of them hang in the poster cases as well
def letters_mask(words, w, h, place):
    """Words as a picture: triangles of Blender's own text. place(i) -> function from text units to pixels."""
    k = np.zeros((h, w), np.float32)
    for i, s in enumerate(words):
        m = Mesh(); mesh.text(m, s, 0, 0, 1., 0, 'x', 'Arial Bold.ttf', res=4, align='LEFT'); f = place(i, max(p[1] for p in m.v), max(p[2] for p in m.v))
        for q in m.f:
            p = [f(m.v[a][1], m.v[a][2]) for a in q]; x0, x1 = max(0, int(min(a for a, _ in p))), min(w, int(max(a for a, _ in p)) + 2); y0, y1 = max(0, int(min(b for _, b in p))), min(h, int(max(b for _, b in p)) + 2)
            if x1 > x0 and y1 > y0: Y, X = np.mgrid[y0:y1, x0:x1] + .5; k[y0:y1, x0:x1] = np.maximum(k[y0:y1, x0:x1], tex.inside(p, X, Y))
    return k
def banner():
    """Five plain green cloths side by side, 2.0 by 6.3 m each, no print (owner). Hem, seams and the shade of the columns beside them are painted in."""
    w, h = 2560, 1024; cw = w // 5; px, pz = cw / 2.0, h / 6.3; X, Y = (np.arange(w) % cw + .5) / px, ((np.arange(h) + .5) / pz)[:, None]; i = np.arange(w)[None] // cw; ground = np.stack([rgb(q) for q in ('279a58', '259455', '299c5a', '269756', '289855')]); c = ground[i] * np.ones((h, 1, 1), np.float32)
    a, b = tex.fbm(w, w, 1.7, 2, 3)[:h], tex.fbm(w, w, 1., 12, 4)[:h]; e = np.minimum(X, 2 - X)
    c *= (1 + .03 * a + .012 * b)[..., None] * (1 - .34 * np.exp(-e / .16) - .12 * smooth(.9, 0, Y) - .22 * smooth(5.7, 6.3, Y))[..., None]; c *= (1 - .30 * (np.abs(e - .05) < .006) - .30 * (np.abs(Y - .10) < .008) - .30 * (np.abs(Y - 6.20) < .008))[..., None]
    tex.save(c[:, np.arange(2048) * w // 2048], 'banner_c', 80)
# ---------------------------------------------------------------- cache and materials
def paint(S, log=print):
    """Only what changed."""
    tex.TEX.mkdir(exist_ok=True); (HERE / 'cache').mkdir(exist_ok=True); src = lambda f: inspect.getsource(f); kit = hashlib.md5((HERE.parent / 'buildings/tex.py').read_bytes()).hexdigest()
    jobs = [(f.__name__, f, src(f) + (src(_mosaic) if f is floor else src(letters_mask) + str(TITLES) + ''.join(str(p.stat().st_size) for p in sorted((HERE / 'art').glob('*.png'))) if f in (banner, poster) else ''.join(map(src, (band, limestone, edge_of, mean))) + str(HUE) + str(LIFT) + str(HUES) + (src(plinth) if f is pile else '') + (src(veils) + src(weather) + str(JOINTS) if f in (lioz, plinth, pile, pier, shaft) else '') if f in (lioz, plinth, pile, pier, shaft, hewn, rail, paintwork) else '')) for f in (lioz, plinth, pile, pier, hewn, roof, floor, shaft, banner, rooms, foyer, poster, rail, paintwork)] + [('st_' + k, s.paint, s.key() + ''.join(map(src, (_crust, Sheet.paint, mean, band))) + str(HUE) + str(LIFT) + str(PALER)) for k, s in S.items()]
    for name, f, text in jobs:
        key = hashlib.md5((kit + text).encode()).hexdigest(); file = HERE / f'cache/{name}.key'
        if file.exists() and file.read_text() == key and list(tex.TEX.glob(f'*{name}_c.webp')): continue
        import time; t = time.time(); tex.R = np.random.default_rng(1755); f(); file.write_text(key); log(f'painted {name} in {time.time() - t:.0f} s')
def materials(S):
    """The kit's materials, and ours made with the kit's own function."""
    M = mats.materials(HERE / 'tex', {'facade_st_' + k: True for k in S}); own = lambda k, *a, **q: M.__setitem__(k, mats._material(k, *a, tex=HERE / 'tex', **q))
    for k, r in (('lioz', .84), ('plinth', .86), ('pile', .9), ('pier', .84), ('hewn', .92), ('floor', .72), ('ramp', .8), ('shaft', .84), ('relief', .85)): own(k, rough=r, img=k, tint=True)
    own('roof', rough=.9, img='roof', tint=True); own('cap', rough=.9, tint=True); own('banner', rough=.92, img='banner', tint=True); own('joinery', rough=.62, img='paintwork', tint=True); own('door', (.0045, .0046, .0050), .48, ior=1.3); own('rail', rough=.55, img='rail'); t = M['rail'].node_tree; im = next(q for q in t.nodes if q.type == 'TEX_IMAGE'); im.image.alpha_mode = 'CHANNEL_PACKED'; g = t.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .30; t.links.new(im.outputs[1], g.inputs[0]); t.links.new(g.outputs[0], t.nodes['Principled BSDF'].inputs['Alpha']); own('rod', (.50, .53, .55), .55); own('bronze', rough=.55, tint=True); own('milk', (.50, .52, .48), .25); own('joint', rough=.95, tint=True); own('blind', (.17, .21, .19), .5); own('foyer', rough=.6, img='foyer'); own('poster', rough=.10, img='poster'); own('steel', (.008, .014, .015), .5); own('pane', (.012, .013, .014), .3); own('panel', (.010, .023, .025), .42); own('letter', (.105, .045, .028), .55); own('plant', rough=.8, tint=True)
    M['iron'] = mats._material('iron', (.014, .024, .023), .6); M['glass'] = mats._material('glass', rough=.03, ior=1.55, wavy=True, img='rooms', tex=HERE / 'tex'); M['glass_top'] = mats._material('glass_top', (.09, .10, .10), .14, ior=2.2, alpha=.35); own('dusty', (.050, .060, .055), .8); own('plain', rough=.84, tint=True); M['glass_annex'] = mats._material('glass_annex', (.09, .10, .10), .02, ior=8., alpha=.3); M['glass_annex'].node_tree.nodes['Principled BSDF'].inputs['Specular Tint'].default_value = (.999, .999, .999, 1); return M      # see-through and named glass: the walk then mirrors its picture of the real street in it, sharp and at full strength, and drops the colour; ior 8 mirrors six tenths face on, the bright houses of 318; the tint makes the exporter write the ior
