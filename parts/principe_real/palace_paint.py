# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All pictures of the palace, painted with numpy (the kit's noise, no photo pixels). Works in Blender and in plain Python; rows count from the bottom, as in uv space.
walls: 4096 x 4096, the unrolled front, tower and side in two rows and a strip of plinth (palace_shape.wall_uv); stone, crust: 2.4 m tiles; dome: one lobe; rooms: 8 x 2 cells; roof: tile."""
import hashlib, inspect, math, pathlib, random, sys, numpy as np
import palace_shape as S
from skin import band, limestone
from tex import smooth
PX = 4096
def save(a, file, q):
    a = np.clip(a, 0, 1); h, w = a.shape[:2]
    if hasattr(__import__('bpy'), 'data'):
        import bpy; im = bpy.data.images.new(file.stem, w, h); im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], 2).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(file), quality=q); bpy.data.images.remove(im)
    else: from PIL import Image; Image.fromarray((a[::-1] * 255 + .5).astype(np.uint8)).save(file, quality=q, method=5)
lin = lambda a: np.where(a < .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
def level(c, rgb):
    """Linear mean of the picture brought to rgb; returned as sRGB."""
    return srgb(c * (np.float32(rgb) / c.mean((0, 1)))).astype(np.float32)
def relief(h, ppm_y, ppm_z, k=1.):
    """Normal picture of a height field in metres (rows upwards)."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * ppm_y * k; dz = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * ppm_z * k; n = np.stack([-dx, -dz, np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

def features(row):
    """What stands on a row of the walls, by its length L on the row: windows (L, floors), upright stones (L, half width)."""
    off = 0 if row == 0 else S.CUT; win = [(S.Lf(y), 1) for y in S.FRONT] + [(S.Lt(a), 1) for a in S.BAYS] + [(S.Ls(x), 1) for x in S.SIDE] + [(S.Lf(S.DOOR), 2), (S.Ls(S.TRI), 3)]
    up = [(S.Lf(y), .37) for y in S.PIERS_F] + [(S.Lt(a), .27) for a in S.COLS] + [(S.Ls(x), .37) for x in S.PIERS_S]; flank = [(S.L0 + S.L1) / 2, (S.L2 + S.L3) / 2]; ok = lambda L: -1 < L - off < S.WIDE + 1 and (L < S.CUT + .3 if row == 0 else L > S.CUT - .3)
    return [(L - off, k) for L, k in win if ok(L)], [(L - off, k) for L, k in up if ok(L)], [L - off for L in flank if ok(L)]
def wall_row(row, h, w):
    p = w / S.WIDE; seed = 40 + 60 * row; n = lambda big, small, beta, s, flat=1.: band(h, w, p, p, big, small, beta, seed + s, flat); L = ((np.arange(w) + .5) / p)[None].astype(np.float32); Z = (S.PLINTH + (np.arange(h) + .5) / p)[:, None].astype(np.float32); win, up, flank = features(row)
    fine, mid = n(.10, .012, .7, 1), n(.7, .05, 1.2, 2); c = np.ones((h, w, 3), np.float32) * (1 + .016 * n(3.5, .4, 1.5, 0) + .012 * mid + .010 * fine)[..., None]; warm = n(2.6, .2, 1.6, 3); c *= 1 + warm[..., None] * np.float32((.006, 0, -.012))
    # coat of paint gone in places: the grey plaster under it, sharp at its edges
    bare = n(1.7, .05, 1.8, 4) + .35 * n(5., 1.2, 1.5, 5) + .30 * smooth(74.8, 77.6, Z) - .10 * smooth(72., 68., Z); k = smooth(1.52, 1.60, bare); rim = smooth(1.42, 1.52, bare) - k; c *= 1 - k[..., None] * np.float32((.24, .235, .22)) * (1 + .20 * fine[..., None]) ; c *= 1 + .035 * rim[..., None]
    mend = smooth(1.55, 1.62, n(2.2, .10, 1.7, 6)); c *= 1 - .06 * mend[..., None]
    crack = np.abs(n(1.8, .02, 1.75, 7)); where = smooth(.4, 1.6, n(3., .8, 1.2, 8)); c *= 1 - (.16 * smooth(.022, .004, crack) * where)[..., None]
    # rain: runs below every ledge, long where the wind drives them
    run, soft = n(.9, .016, .95, 9, .035), n(1.6, .10, 1.2, 10, .22); dirt = np.zeros((h, w), np.float32)
    for top, l, a in ((S.FRIEZE, .40, .13), (S.CORNICE, .22, .45), (S.LEDGE - .10, .45, .20), (S.CAP[0] - S.SILL - .16, .28, .17), (S.CAP[1] - S.SILL - .16, .28, .20)):
        d = top - Z; dirt += np.where(d > 0, a * smooth(-.35, 2.0, run + .55 * soft) * np.exp(-np.maximum(d, 0) / (l * (1 + .45 * np.clip(soft, -1.4, 1.6)))) + .30 * np.exp(-np.maximum(d, 0) / .05), 0)
    for top, a in ((S.PLINTH + .02, .30), (S.LEDGE + .30, .34), (S.FRIEZE + .21, .3), (S.CAP[0] - S.SILL, .16), (S.CAP[1] - S.SILL, .16)): d = Z - top; dirt += np.where(d > 0, a * (1 + .45 * soft) * np.exp(-np.maximum(d, 0) / .10), 0)      # splash on top of a ledge
    for x, kind in win:
        for cap in S.CAP:
            if kind == 2 and cap == S.CAP[0]: continue
            low = cap - S.SILL - .42; d = low - Z
            for s in (-1, 1): e = np.abs(L - x - s * (.755 if kind == 1 else 1.41)); dirt += np.where(d > -.02, .36 * smooth(.17, .02, e + .035 * soft) * smooth(-.6, 1.6, run + .6) * np.exp(-np.maximum(d, 0) / .38), 0)      # below the brackets
            r = np.hypot(L - x, Z - cap - .43) - (.95 if kind == 1 else 1.05); dirt += .13 * np.exp(-np.maximum(r, 0) / .10) * (Z > cap - .1) * (1 + .5 * soft)
            e = np.abs(np.abs(L - x) - (.80 if kind == 1 else 1.46)); dirt += .10 * np.exp(-e / .09) * (Z < cap) * (Z > cap - S.SILL)
    for x, half in up: e = np.maximum(np.abs(L - x) - half, 0); dirt += .11 * np.exp(-e / .10) * (1 + .5 * soft); c *= 1 - (.05 * np.exp(-e / .32) * smooth(-1., 1.5, soft))[..., None] * np.float32((.2, .8, 2.0))
    dirt = np.clip(dirt, 0, .82); c *= 1 - dirt[..., None] * np.float32((.80, .85, .92))
    # panels cut into the wall below the windows, a flower in the narrow fields beside the tower
    line = np.zeros((h, w), np.float32)
    def groove(d): nonlocal line; line = np.maximum(line, smooth(.016, .005, np.abs(d)))
    for x, kind in win:
        for i, z in enumerate((67.43, 73.02)):
            if kind == 2 or (kind == 3 and i): continue
            half = 1.18 if kind == 1 else 1.55; a, b = np.abs(L - x) - half, np.abs(Z - z) - .16; box_ = np.where((a > 0) & (b > 0), np.hypot(np.maximum(a, 0), np.maximum(b, 0)), np.maximum(a, b)); lobe = np.hypot(np.abs(L - x) - half, Z - z) - .105; j0, j1 = int((z - .4 - S.PLINTH) * p), int((z + .4 - S.PLINTH) * p); keep = np.minimum(box_, lobe); q = np.zeros_like(line); q[max(j0, 0):j1] = 1; line = np.maximum(line, q * smooth(.016, .005, np.abs(keep)))
    for x in flank:
        for z in (67.50, 73.02): groove(np.minimum.reduce([np.hypot(L - x - u, Z - z - v) - .075 for u, v in ((.075, 0), (-.075, 0), (0, .075), (0, -.075))]))
    c *= 1 - (.34 * line * (1 + .3 * mid))[..., None]
    # band of real stone between the double moulding and the cornice
    k = (Z > S.FRIEZE + .2).astype(np.float32); j = np.minimum((L % 1.13), 1.13 - L % 1.13); c *= 1 - k[..., None] * (np.float32((.06, .085, .15)) + (.30 * smooth(.010, .003, j) + .05 * smooth(0, 2, soft))[..., None])
    return c
def walls(out):
    p = PX / S.WIDE; high = 2 * S.ROWS + S.BASE; cut = [round(PX * z / high) for z in (0, S.BASE, S.BASE + S.ROWS, high)]; im = np.zeros((PX, PX, 3), np.float32)
    for r in (0, 1): c = wall_row(r, cut[r + 2] - cut[r + 1], PX); im[cut[r + 1]:cut[r + 2]] = srgb(np.clip(c * (np.float32((.655, .640, .595)) / np.median(c[::4, ::4], (0, 1))), 0, 1)); del c
    h = cut[1]; rnd = random.Random(7); L, D = ((np.arange(PX) + .5) / p)[None], (S.BASE - (np.arange(h) + .5) / p)[:, None]; c = limestone(h, PX, p, p, 900, .9, .35); n = lambda big, small, s, flat=1.: band(h, PX, p, p, big, small, 1.2, 910 + s, flat); joint = np.zeros((h, PX), np.float32); a = 0; soft, run = n(1.2, .1, 1, .4), n(.6, .015, 2, .05)
    for i, d in enumerate((0., .82, 1.62, 2.42, 3.22, 4.02)):
        row = (D >= d) & (D < d + .82); joint = np.maximum(joint, smooth(.008, .002, np.abs(D - d))); x = -rnd.uniform(0, .8)
        while x < S.WIDE: b = rnd.uniform(.95, 1.55); q = row & (L >= x) & (L < x + b); c[q[:, :]] *= rnd.uniform(.93, 1.04) * np.float32((1, rnd.uniform(.985, 1.), rnd.uniform(.95, 1.))); joint = np.maximum(joint, row * smooth(.007, .002, np.abs(L - x))); x += b
    dirt = .24 * smooth(-.4, 2., run + .5 * soft) * np.exp(-D / .40) + .13 * smooth(.2, 2.4, soft) + .22 * smooth(.9, 1.8, D) * (1 + .4 * soft); c *= 1 - np.clip(dirt, 0, .7)[..., None] * np.float32((.82, .9, 1.)); c *= 1 - (.36 * joint * (1 + .3 * soft))[..., None]; im[:h] = srgb(np.clip(c * (np.float32((.545, .515, .445)) / c.mean((0, 1))), 0, 1)); save(im, out / 'walls_c.webp', 62)
def stone(out):
    """Cream limestone, fine and pitted, with veils of grey; the same relief serves the weathered pieces."""
    n = 1024; p = n / 2.4; f = lambda big, small, b, s, flat=1.: band(n, n, p, p, big, small, b, 300 + s, flat); c = limestone(n, n, p, p, 310, 1.2, .5); grey, run, blot = f(.9, .03, 1.3, 1), f(.5, .012, 1.0, 2, .12), f(.35, .010, 1.0, 3)
    pits = smooth(1.9, 2.6, f(.03, .006, .3, 4) + .3 * grey); c *= (1 + .04 * f(1.2, .1, 1.3, 5) + .035 * f(.05, .006, .5, 6))[..., None]; c *= 1 - (.13 * smooth(.5, 2.2, grey + .4 * run) + .30 * pits)[..., None] * np.float32((.9, 1., 1.1)); save(level(c, (.63, .60, .535)), out / 'pale_c.webp', 72)
    save(relief(.0006 * f(.30, .03, 1.3, 7) + .00010 * f(.03, .006, .5, 8) - .0012 * pits, p, p), out / 'pale_n.webp', 80)
    lich = f(.55, .012, 1.15, 11) + .55 * f(1.3, .3, 1.3, 12); black, pale, ochre = smooth(-.9, 1.5, lich), smooth(1.0, 1.9, f(.25, .010, .9, 13)), smooth(1.2, 2.2, f(.4, .02, 1.1, 14)); c = limestone(n, n, p, p, 340, 1.4, .4) * (1 + .05 * f(.05, .005, .5, 15))[..., None]
    c *= 1 - (.72 * black * (1 + .16 * f(.06, .006, .6, 16)))[..., None] * np.float32((.97, 1., 1.02)); c *= 1 - (.22 * smooth(.3, 2., run))[..., None]; c = c + (pale * .16)[..., None] * np.float32((1., .97, .88)); c *= 1 - ochre[..., None] * np.float32((.02, .10, .26)); c *= 1 - (.4 * pits)[..., None]; save(level(np.clip(c, .05, 1.3), (.60, .575, .515)), out / 'crust_c.webp', 72)
def dome(out):
    """One lobe: round opening with its collar, ring above it, long loop up to the crown, lobed doorways at the foot (50)."""
    w, h = 512, 1024; pr = np.array(S.DOME); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; long = s[-1]; V = (np.arange(h) + .5) / h; at = np.interp(V * long, s, np.arange(len(s))); r = np.interp(at, np.arange(len(s)), pr[:, 0]); wide = math.tau * r / 12; x = ((np.arange(w) + .5) / w - .5)[None] * wide[:, None]; y = (V * long)[:, None]; at_z = lambda z: float(np.interp(z, pr[:, 1], s))
    ridge = lambda d, b: np.exp(-(d / b) ** 4); H = np.zeros((h, w)); hole = np.zeros((h, w)); y1, y2, y3, top = at_z(82.12), at_z(82.78), at_z(83.16), long - .75
    d1 = np.hypot(x, y - y1); hole = np.maximum(hole, smooth(.20, .185, d1)); H += .055 * ridge(d1 - .265, .055)
    e = np.hypot(x / .24, (y - y2) / .27); H += .045 * ridge((e - 1) * .25, .035) * (d1 > .30) + .022 * ridge((e - .55) * .25, .03)
    half = .26 * smooth(top + .1, y3 + .3, y) ** .6 * (.75 + .25 * smooth(top, y3, y)); mid = np.clip(y, y3 + .26, top); loop = np.where(y < y3 + .26, np.hypot(x, y - y3 - .26) - .26, np.abs(x) - half); on = (y > y3 - .05) & (y < long - .35); H += on * (.045 * ridge(loop, .030) + .030 * ridge(loop + .085, .022))
    H += .026 * ridge(np.abs(x) - wide[:, None] * .335, .022) * (y > at_z(81.6)); edge = np.abs(x) - wide[:, None] * .40; H += .02 * smooth(.03, -.03, -edge)
    g = np.full((h, w), 9.)      # below the round one a door like a cross: head, arms, foot (50)
    for u, z, q in ((0, 81.68, .115), (0, 81.36, .10), (.12, 81.28, .105), (-.12, 81.28, .105), (.10, 80.86, .12), (-.10, 80.86, .12)): g = np.minimum(g, np.hypot(x - u, y - at_z(z)) - q)
    g = np.minimum(g, np.maximum(np.abs(x) - .085, np.maximum(y - at_z(81.68), at_z(79.4) - y))); g = np.minimum(g, np.maximum(np.abs(x) - .15, y - at_z(80.80))); hole = np.maximum(hole, smooth(.008, -.008, g)); H += .032 * ridge(g - .05, .032); H *= 1 - hole
    f = lambda big, small, b, k, flat=1.: band(h, w, h / long, w / 1.5, big, small, b, 400 + k, flat); soft, run = f(1.4, .06, 1.3, 1, .4), f(.5, .02, 1., 2, .08); gy, gx = np.gradient(H); under = np.clip(-gy * 60, 0, 1) + .6 * np.clip(np.abs(gx) * 40, 0, 1)
    c = np.ones((h, w, 3)) * (1 + .03 * f(2., .2, 1.4, 3) + .02 * f(.1, .015, .6, 4))[..., None]; dirt = .22 * under + .14 * smooth(-.2, 2., run + .4 * soft) + .16 * smooth(at_z(81.6), 0, y) + .10 * smooth(.6, 2., soft); c *= 1 - np.clip(dirt, 0, .6)[..., None] * np.float32((.9, .95, 1.)); c = np.clip(c * np.float32((.60, .59, .55)), 0, 1); mesh_ = .75 + .25 * (np.sin(x * 160) * np.sin(y * 160) > -.2); c = c * (1 - hole[..., None]) + hole[..., None] * np.float32((.035, .026, .020)) * mesh_[..., None]
    save(srgb(c), out / 'dome_c.webp', 80); n = relief(H, 1., h / long); dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * .5 * w / wide[:, None]; dy = np.gradient(H, axis=0) * h / long; q = np.stack([-dx, -dy, np.ones_like(H)], 2); save(q / np.linalg.norm(q, axis=2, keepdims=True) * .5 + .5, out / 'dome_n.webp', 84)
def rooms(out):
    W, Hh = 128, 256; sheet = np.zeros((512, 1024, 3), np.float32); y, x = np.mgrid[0:Hh, 0:W].astype(np.float32); x = (x + .5) / W; y = (y + .5) / Hh; r = np.random.default_rng(1877)
    for i in range(16):
        g = band(Hh, W, 80, 80, 1., .05, 1.3, 700 + i); c = np.ones((Hh, W, 3), np.float32)
        if i < 4 or i in (6, 7):      # curtains: folds, a parting in the middle, a hem of lace
            k = 95 + 14 * i; fold = np.sin(x * k + 1.5 * np.sin(x * 9 + i) + .5 * np.sin(y * 4)) * .5 + .5; part = smooth(.0, .035, np.abs(x - .5) - (.004, .02, .008, .05)[i % 4] * (1.2 - y)); c = c * ((.30 + .20 * fold + .02 * g) * (.45 + .55 * part))[..., None] * np.float32(((1, .98, .92), (.97, .98, .95), (1, .96, .87), (.95, .96, .98))[i % 4]) * (1. if i < 4 else .62)
            if i < 4: lace = smooth(.30, .24, y) * (np.sin(x * 62) * np.sin(y * 124) > .1); c *= 1 - .22 * lace[..., None]
        elif i < 6: lo = (.52, .30)[i - 4]; k = smooth(lo - .003, lo + .003, y); c = c * (k * (.36 + .01 * g) * (1 - .35 * (np.abs(y - lo - .008) < .006)))[..., None] * np.float32((1, .95, .82)); c += ((1 - k) * (.035 + .02 * np.maximum(g, 0) + .10 * np.exp(-((x - .3) / .10) ** 2 - ((y - .16) / .11) ** 2)))[..., None] * np.float32((1.1, .85, .7))
        elif i < 12:      # dim rooms: back wall, a door, something pale, a lamp in two of them
            c = c * ((.040 + .030 * y) * (1 + .15 * g))[..., None] * np.float32((1.05, 1., .95)); a = (.12, .55, .30, .62)[i - 8]; c *= 1 - .45 * ((x > a) * (x < a + .27) * (y < .62))[..., None]; b = (.66, .12, .70, .22)[i - 8]; c += (.07 * (np.abs(x - b) < .09) * (np.abs(y - .55) < .07))[..., None] * np.float32((1, .9, .75)); c += (.05 * smooth(.10, .0, y) + .06 * smooth(.9, 1., y))[..., None]
            if i in (9, 11): c += (.42 * np.exp(-((x - .5) / .035) ** 2 - ((y - .80) / .018) ** 2) + .05 * np.exp(-((x - .5) / .25) ** 2 - ((y - .8) / .2) ** 2))[..., None] * np.float32((1., .72, .40))
        elif i < 14:      # the hall: warm back wall with an arch, stairs, a lantern
            c = c * (.13 * (1 + .1 * g) * (.7 + .5 * y))[..., None] * np.float32((1.1, .92, .70)); arch = (np.abs(x - .5) < .17) & (y < .55) | (np.hypot(x - .5, (y - .55) * 2) < .17); c[arch] *= .25; st = (y < .20) * (np.abs(x - .5) < .2 + .3 * (.2 - y)); c = np.where(st[..., None], (.09 + .05 * ((y * 60) % 1 > .6))[..., None] * np.float32((1, .92, .8)), c); c += (.5 * np.exp(-((x - .5) / .03) ** 2 - ((y - .78) / .02) ** 2) + .07 * np.exp(-((x - .5) / .3) ** 2 - ((y - .78) / .2) ** 2))[..., None] * np.float32((1., .74, .42)); c *= (1 - .75 * smooth(.30, .5, np.abs(x - .5)))[..., None]
        else: c = c * (.055 if i == 14 else .012)
        sheet[i // 8 * 256:i // 8 * 256 + 256, i % 8 * 128:i % 8 * 128 + 128] = c
    sheet[:16, 7 * 128 - 0:] = .012; save(srgb(sheet), out / 'rooms_c.webp', 88)
def roof(out):
    """Old clay tiles, 2.4 m: ten rows of cover tiles."""
    n = 512; p = n / 2.4; y, x = np.mgrid[0:n, 0:n] / n; k = np.abs(np.sin(x * math.pi * 11)); row = (y * 7) % 1; f = lambda big, small, b, s: band(n, n, p, p, big, small, b, 600 + s); tone = np.random.default_rng(5).uniform(.8, 1.15, (7, 11))[(y * 7).astype(int), ((x * 11 + .5).astype(int)) % 11]; c = np.ones((n, n, 3)) * ((.35 + .65 * k) * (1 - .35 * smooth(.88, 1., row)) * tone * (1 + .10 * f(.6, .02, 1., 1)))[..., None] * np.float32((1, .50, .33)); c = c * (1 - .45 * smooth(.3, 1.6, f(.8, .03, 1.2, 2)))[..., None] + .03; save(level(c, (.30, .165, .115)), out / 'roof_c.webp', 75)
FILES = dict(walls='walls', stone='pale', crust='crust', dome='dome', rooms='rooms', roof='roof')      # not 'stone': the kit would add its own roughness picture of that name
ALL = dict(walls=(walls, wall_row, features), stone=(stone,), dome=(dome,), rooms=(rooms,), roof=(roof,))
def paint(out, only=None):
    """Paint what is missing or whose recipe changed."""
    out.mkdir(parents=True, exist_ok=True)
    for name, fs in ALL.items():
        key = hashlib.sha1((''.join(map(inspect.getsource, fs)) + (inspect.getsource(sys.modules['palace_shape']).split('# ----')[0] if name in ('walls', 'dome') else '')).encode()).hexdigest(); k = out / f'{name}.key'
        if (only is None or name in only) and not (k.exists() and k.read_text() == key): print('paint', name, flush=True); fs[0](out); k.write_text(key)
def far(out, pieces, maps):
    """The front flattened into one picture: what stands foremost at every place, with a little shade in the hollows; above it eight patches."""
    import palace_draw as D; so = D.soup(pieces); p = so['p']; mid = p.mean(1); E = S.EDGE + .02; W, H = 2048, 1024; low = round(H * (1 - S.FAR_TOP)); L = np.zeros(p.shape[:2]); o = np.full(p.shape[:2], -99.)
    a = 225 - np.degrees(np.arctan2(p[..., 1] - S.C, p[..., 0] - S.C)) % 360; zone = np.where((mid[:, 1] >= E) & (mid[:, 0] < 3.3), 0, np.where((mid[:, 0] >= E) & (mid[:, 1] < 2.5), 2, np.where((mid < E)[:, :2].all(1), 1, 3)))
    for z, l, d in ((0, S.Lf(p[..., 1]), -p[..., 0]), (2, S.Ls(p[..., 0]), -p[..., 1]), (1, S.Lt(np.clip(a, -S.AS - 10, S.AS + 10)), np.hypot(p[..., 0] - S.C, p[..., 1] - S.C) - S.RW)): k = zone == z; L[k], o[k] = l[k], d[k]
    skip = (zone == 3) | (o < -3.4).any(1) | (mid[:, 2] > 79.9) | (so['name'] == 'dome') | (so['name'] == 'dome_back'); fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); im = np.zeros((H, W, 3), np.float32)
    for row in (0, 1):
        h = low // 2; xy = np.stack([(L - row * S.CUT) / S.WIDE * W, (p[..., 2] - S.FAR_Z[0]) / (S.FAR_Z[1] - S.FAR_Z[0]) * h], -1); wide = np.ptp(L, axis=1) > 1.3 * np.ptp(p, axis=1).max(1) + .3; who, bar, w = D.raster(xy, 1 + (o + 3) * 1e-3, W, h, skip | wide); hit = who >= 0; t = who[hit]; b = np.c_[1 - bar[hit].sum(1), bar[hit]]; mix = lambda q: np.einsum('nk,nkc->nc', b, q[t]); c = np.zeros((len(t), 3)); m = so['m'][t]; u = mix(so['uv']); tint = mix(so['t'])
        for k in set(m): q = m == k; c[q] = (lin(D.sample(maps[k], u[q])) if k in maps else np.array(dict(glass=(.045, .055, .065), wood=(1, 1, 1)).get(k, (.3, .3, .3)))) * tint[q]
        full = np.zeros((h, W, 3), np.float32) + np.float32((.42, .395, .34)); full[hit] = c; deep = np.where(hit, (w - 1) * 1e3 - 3, 0); blur = deep
        for axis, r in ((0, 7), (1, 9)): blur = sum(np.roll(blur, i, axis) for i in range(-r, r + 1)) / (2 * r + 1)
        im[row * h:row * h + h] = full * (1 - np.clip((blur - deep) * 1.6, 0, .5))[..., None]
    half = lambda c: c[:c.shape[0] // 2 * 2, :c.shape[1] // 2 * 2].reshape(c.shape[0] // 2, 2, c.shape[1] // 2, 2, 3).mean((1, 3)); mean = lambda k: lin(maps[k]).mean((0, 1)); hh = H - low; ys, xs = np.mgrid[0:hh, 0:W // 8]
    flat = {1: lin(maps['crust'][:hh * 4:4, :W // 2:4]) * .92, 2: lin(maps['crust'][-hh * 4::4, -W // 2::4]) * .85, 3: np.ones((hh, W // 8, 3)) * mean('walls'), 4: lin(maps['crust'][:hh * 4:4, W // 2 % 512:W // 2 % 512 + W // 2:4][:hh, :W // 8]) * .62, 5: lin(maps['stone'][:hh * 4:4, :W // 2:4]) * .85, 7: lin(maps['roof'][:hh * 4:4, :W // 2:2][:hh, :W // 8])}
    for i in range(8):
        cell = np.zeros((hh, W // 8, 3)); f = flat.get(i)
        if i == 0: v = ((ys + .5) / hh - .06) / .88; u = ((xs + .5) / (W // 8) - .06) / .88; cell = lin(D.sample(maps['dome'], np.stack([u.clip(.002, .998).ravel(), v.clip(.002, .995).ravel()], 1))).reshape(hh, -1, 3)
        elif i == 6: v = (ys + .5) / hh; u = (xs + .5) / (W // 8) % .5 * 2; cell = np.where(((np.abs(u - .5) < .42) & (np.abs(v - .45) < .28) & (np.sin(u * 40) * np.sin(v * 22) > .1))[..., None], .10, np.array(mean('stone')) * .95)
        else: cell = np.tile(f, (1 + hh // f.shape[0], 1 + W // 8 // f.shape[1], 1))[:hh, :W // 8]
        im[low:, i * W // 8:(i + 1) * W // 8] = cell
    save(srgb(np.clip(im, 0, 1)), out / 'far_c.webp', 62)
def arrays(out):
    """For palace_test: the colour pictures and the reliefs."""
    from PIL import Image; paint(out); get = lambda f: np.asarray(Image.open(out / f).convert('RGB'), np.float32)[::-1] / 255
    return {k: get(f'{f}_c.webp') for k, f in FILES.items()}, dict(stone=get('pale_n.webp'), crust=get('pale_n.webp'), dome=get('dome_n.webp'))
