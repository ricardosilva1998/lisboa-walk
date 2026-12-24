# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Generated textures. Everything is made with numpy from a fixed seed; nothing comes from a photo. Colours are linear albedo."""
import numpy as np
from geo import fbm, nmap, save_tex
import arch, geo, ornament

ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, t: a + (b - a) * t
C = lambda *c: np.array(c, 'f4')

def lines(n, px):
    """Ragged lines px pixels wide where the noise n crosses zero (divided by its slope: with a fixed threshold the line is thinner than a pixel and shows as dots)."""
    return np.exp(-(n / (px * np.hypot(*np.gradient(n)) + 1e-6)) ** 2)

def limestone(h, w, seed, mpp, base=(C(.63, .575, .465), C(.70, .645, .53)), flat=1.):
    """Pale warm lioz, worn and weathered (109, 298, 177): colour, height in metres, roughness. mpp is metres per pixel.
    Soft clouding, pale and dark veins, ragged cracks that come in patches, scattered holes; no even grain that would read as concrete."""
    fbm = lambda h, w, b, sd, aniso=(1, 1), lo=1: geo.fbm(h, w, b, sd, (aniso[0] * flat, aniso[1]), lo)      # flat: width over height of the picture in metres, so that nothing is stretched
    k = .002 / mpp; big, mid, hue = fbm(h, w, 2.4, seed), fbm(h, w, 1.9, seed + 1, lo=5), fbm(h, w, 2.4, seed + 3, lo=2); fine = fbm(h, w, .6, seed + 2, lo=max(h, w) / (10 * k)); where = fbm(h, w, 2.1, seed + 12, lo=2)
    col = lerp(base[0], base[1], ss(-1, 1, hue)[..., None]) * (1 + .07 * big + .05 * mid + .02 * fine)[..., None]
    pink, tan = ss(.2, 1.4, fbm(h, w, 2.6, seed + 14, lo=2)), ss(.4, 1.6, fbm(h, w, 2.5, seed + 15, lo=3)); col = col * lerp(C(1, 1, 1), C(1.02, .945, .915), pink[..., None]) * lerp(C(1, 1, 1), C(1., .92, .77), (.7 * tan)[..., None])      # pink and ochre areas (109)
    px = .0022 / mpp
    vein = lines(fbm(h, w, 3.1, seed + 4, lo=4), 1.3 * px) * ss(-.3, .9, fbm(h, w, 2, seed + 5)); col = lerp(col, col * C(1.18, 1.17, 1.14), (.7 * vein)[..., None])                               # pale calcite veins
    vein2 = lines(fbm(h, w, 3.0, seed + 9, aniso=(1, 3), lo=4), 1.6 * px) * ss(-.3, .9, fbm(h, w, 2, seed + 10)); col = lerp(col, col * C(.62, .54, .48), (.7 * vein2)[..., None])               # darker seams along the bed
    crack = lines(fbm(h, w, 3.1, seed + 11, lo=12), px) * ss(.8, 1.5, where + .6 * mid); col = lerp(col, col * C(.36, .34, .33), (.9 * crack)[..., None])                                 # dark ragged cracks, in patches
    hole = ss(2.75, 2.95, fbm(h, w, 2.6, seed + 7, lo=max(h, w) / (30 * k)) + .55 * np.clip(where, -1.5, 1.5)); col *= (1 - .62 * hole)[..., None]                                            # scattered holes, more where it is cracked
    return col, .0004 * mid + .00005 * fine - .003 * hole - .0016 * crack - .0004 * vein2, .78 + .05 * mid + .1 * hole

def growth(col, rough, up, n1, n2, n3, amount, seed, tile, ochre=0.):
    """Water line on stone (048, 177, 111): slime at and below the water, ragged at the top and running out into ochre, a broken crust of lime on it, and a wet dark film above. Height and strength
    come and go over 0.5 to 2 m, and in places it is gone. up: metres above the water; n1 to n3: noises, n2 along the wall; tile: metres the picture is wide; ochre: 0 green, 1 ochre."""
    k = max(tile / 2, 1); a, b = (fbm(4, col.shape[1], 1.2, seed + i, (99, 1), k)[:1] for i in (0, 1)); a, b = blur(np.repeat(a, 4, 0), 24)[:1], blur(np.repeat(b, 4, 0), 24)[:1]; a, b = a / a.std(), b / b.std() + .35 * n3
    top = .050 + .020 * a + .012 * n1 + .012 * n2; amount = amount * (.25 + .75 * ss(-1.3, .5, b)); wet = ss(top + .11, top + .01, up + .03 * n2) * (up > -.02); col = lerp(col, col * C(.60, .56, .47), (.85 * wet * ss(-1.8, .2, b))[..., None])
    slime = lerp(lerp(C(.040, .050, .018), C(.13, .085, .025), ochre), lerp(C(.20, .165, .050), C(.42, .27, .085), ochre), ss(.0, .075, up + .010 * n3)[..., None]); col = lerp(col, slime * (1 + .15 * n3)[..., None], (amount * ss(top + .010, top - .010, up))[..., None])
    lime = np.exp(-((up - top - .022 - .006 * n1) / (.013 + .004 * np.clip(n3, -1, 1))) ** 2) * ss(-.9, .3, .7 * n3 - .7 * b + .4 * n1); return lerp(col, C(.80, .78, .69), (.92 * lime)[..., None]), lerp(lerp(rough, .24, .9 * wet), .8, lime)

def runs(h, w, tile, z, top, foot, count, seed):
    """Stains that run down from a joint at height `top`: strips 1 to 4 cm wide with sharp sides, most of them down to `foot`, in groups. z: height of each row. Returns strength and darkness (0 ochre, 1 rust)."""
    rng = np.random.default_rng(seed); a, dark = np.zeros((h, w), 'f4'), np.zeros((h, w), 'f4'); mid = rng.random(max(count // 7, 2)) * tile; yy = z[:, 0]; row = np.nonzero((yy < top) & (yy > foot - .12))[0]; drop = (top - yy[row])[:, None]
    for _ in range(count):
        x = (rng.choice(mid) + rng.normal(0, .10)) if rng.random() < .7 else rng.random() * tile; wd = rng.uniform(.005, .012) + .010 * rng.random() ** 4; end = 9 if rng.random() < .7 else rng.uniform(.06, .28); c0 = int(x / tile * w); m = int(2.2 * wd / tile * w) + 3
        d = np.arange(-m, m + 1)[None] / w * tile - np.interp(drop, np.linspace(0, .5, 9), np.cumsum(rng.normal(0, .0013, 9))); half = wd * np.interp(drop, np.linspace(0, .5, 9), rng.uniform(.6, 1.1, 9)) * (1 - .35 * drop / .4)
        s = ss(1.12, .82, np.abs(d) / half) * ss(end, end - .05, drop) * rng.uniform(.35, 1.) * (1 - .35 * ss(0, .4, drop)); i = np.ix_(row, (c0 + np.arange(-m, m + 1)) % w); r = rng.random() < .3
        dark[i] = np.maximum(dark[i], s * r * ss(.9, .3, np.abs(d) / half)); a[i] = 1 - (1 - a[i]) * (1 - s)
    return a, dark

def stone_wall(Q, L):
    """Basin wall tile, 4 m of wall wide; v covers the whole profile (length L metres) from the outer foot (v = 0) to the pool floor (v = 1). Joints are in the mesh, not here."""
    h, w = int(2048 * Q), int(4096 * Q); tile = 4.0; mx, my = tile / w, L / h; col, hgt, rough = limestone(h, w, 11, mx)
    p = arch.refine(arch.WALL, .045); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]); sr = (1 - (np.arange(h) + .5) / h) * L
    z = np.interp(sr, s, p[:, 1])[:, None]; r = np.interp(sr, s, p[:, 0])[:, None]; outer = r > 7.5; top = z > .922; n1, n2, n3 = fbm(h, w, 2.2, 20), fbm(h, w, 1.6, 21, aniso=(9, 1), lo=3), fbm(h, w, 1.7, 25, lo=3)
    zone = lambda a, b, e=.02: ss(a - e, a + e, z) * ss(b + e, b - e, z) * outer; edge = lambda zc, wd: np.exp(-((z - zc) / wd) ** 2) * outer
    plinth = zone(0, .235, .006); col = lerp(col, col * C(.84, .88, .93), plinth[..., None]); col = lerp(col, col * C(.70, .75, .82), (.7 * plinth * ss(.1, 1., n3))[..., None]); col = lerp(col, col * C(.95, .74, .50), (.65 * plinth * ss(.3, 1.3, -n3))[..., None])      # plinth: greyer, grey-blue and ochre areas (109)
    foot = .036 + .011 * np.clip(n1, -2, 2) + .008 * fbm(h, w, 1.2, 26, lo=20); gap = np.exp(-((z - foot) / (.005 + .003 * np.clip(n3, -1, 1))) ** 2) * outer; col = lerp(col, col * C(.80, .78, .72), (outer * (z < foot))[..., None])                            # the wall stands on a rough bed of mortar with an open ragged gap above it
    col = lerp(col, C(.05, .045, .04), (.92 * gap)[..., None]); hgt = hgt - .008 * gap
    dirt = np.clip(ss(.12, .0, z + .03 * n1) * .5 + ss(-.4, 1.4, n3) * (.55 * edge(.318, .012) + .6 * edge(.64, .014) + .75 * edge(.79, .012)), 0, 1) * outer                          # soft dirt in the hollows, coming and going over a metre or so
    col = lerp(col, col * C(.45, .43, .41), (.8 * dirt)[..., None]); col = lerp(col, col * 1.10 + .012, (top * ss(-1, .5, n1))[..., None])                                                # lip worn pale by hands and sitting
    chip = ss(1.25, 1.4, fbm(h, w, 1.4, 23, lo=14)) * np.clip(edge(.862, .025) * .4 + edge(.595, .02) + 1.3 * edge(.237, .009) + 1.1 * edge(.30, .008), 0, 1); col = lerp(col, col * 1.18 + .03, (.8 * chip)[..., None]); hgt = hgt - .006 * chip                   # knocks: most on the fillets
    run = ss(.4, 1.5, n2 + .25 * n1); face = np.where(outer, ss(.30, .33, z) * ss(.63, .55, z), ss(arch.WATER, arch.WATER + .05, z) * ss(.82, .74, z)) * (.45 + .55 * ss(.30, .55, z)); col = lerp(col, col * C(.66, .61, .56), (.62 * run * face)[..., None])         # run-off streaks from the bead down the sweep, and down the lining
    pale = ss(.9, 1.8, -n2) * face * outer; col = lerp(col, col * 1.12 + .02, (.6 * pale)[..., None])
    neck = zone(.65, .80, .01); col = lerp(col, col * C(.80, .79, .80), (.8 * neck)[..., None])
    rough = rough - .1 * top + .08 * dirt; under = (~outer) & (z < arch.WATER - .06); col = lerp(col, col * C(.55, .62, .5), (under * .7)[..., None])
    line, line_r = growth(col, rough, z - arch.WATER, n1, n2, n3, .9, 140, tile); lining = (~outer) & (z < arch.WATER + .2); col, rough = np.where(lining[..., None], line, col), np.where(lining, line_r, rough)
    return save_tex('stone_wall', col, q=80), save_tex('stone_wall_n', nmap(hgt, mx, my, (False, True)), False, 58), save_tex('stone_wall_orm', np.stack([np.ones_like(rough), rough, 0 * rough], -1), False, 70, True)

def stone_base(Q):
    """Centre base and figure blocks, 3.2 m round (111, 231, 177). Upper part of the picture: pale yellow blocks from the water to a tan cap, sharp ochre and rust runs from the joint between
    them, a dark waterline. Lower third: the figure blocks, pale with an ochre band and a ragged dark line at the water."""
    h, w = int(1024 * Q), int(2048 * Q); tile = 3.2; col, hgt, rough = limestone(h, w, 31, tile / w, (C(.78, .755, .53), C(.84, .82, .59)), 3.4); v = 1 - (np.arange(h) + .5)[:, None] / h
    big = v > .35; z = np.where(big, arch.WATER - .1 + (v - .36) / .64 * (arch.PLINTH_TOP - arch.WATER + .1), arch.WATER - .02 + v / .34 * (arch.BLOCK_TOP - arch.WATER + .02)); W = arch.WATER; n1, n2 = fbm(h, w, 2., 131, (3.4, 1), 2), fbm(h, w, 1.3, 132, (3.4, 1), 9)
    drip = fbm(h, w, 2.0, 133, aniso=(34, 1), lo=9); wide = fbm(h, w, 1.8, 134, aniso=(16, 1), lo=2); below = z < np.where(big, .87, arch.BLOCK_TOP); veil = ss(-.4, 1.6, wide + .5 * n1) * below; col = lerp(col, col * C(.94, .80, .55), (.32 * veil)[..., None])      # cream with a broad breath of ochre
    a, dark = (p + q for p, q in zip(runs(h, w, tile, np.where(big, z, 9), .87, W, 74, 136), runs(h, w, tile, np.where(big, 9, z), arch.BLOCK_TOP, W, 16, 137))); a = a * (1 + .10 * n2); col = lerp(col, C(.50, .29, .085), (.72 * a)[..., None]); col = lerp(col, C(.25, .115, .035), (.65 * dark)[..., None])
    band = np.exp(-np.clip((z - W - .05 - .012 * n1) / .03, 0, None) ** 2); col = lerp(col, col * C(.88, .62, .27), (np.where(big, .3, .55) * band)[..., None])          # ochre up to where the waves reach
    cap = big & (z > .874); bed = fbm(h, w, 1.9, 135, aniso=(3.4, 7), lo=20); cc = C(.64, .56, .39) * (1 + .10 * n1 + .07 * bed + .04 * n2)[..., None]; cc = lerp(cc, cc * .5, (ss(.05, .0, np.abs(bed)) * ss(.2, 1.2, n1) * .7)[..., None]); cc = lerp(cc, C(.50, .29, .09), (.55 * ss(.8, 1.7, wide + .4 * drip))[..., None])
    col = np.where(cap[..., None], cc, col); joint = big * np.exp(-((z - .872) / .005) ** 2); col = lerp(col, C(.07, .045, .025), (.9 * joint)[..., None])
    soak = ss(.8, 1.5, .8 * wide + .5 * n1 - .15 * drip) * np.where(big, 1, .35); col = lerp(col, col * C(.55, .51, .45), (.75 * soak)[..., None]); rough = lerp(rough, .20, .85 * soak)      # wet and dark in patches where the curtain and the figures drip on it
    col, rough = growth(col, rough, z - W, n1, .5 * drip + .5 * wide, n2, np.where(big, .5, .75), 142, tile, 1.)
    return save_tex('stone_base', col, q=84), save_tex('stone_base_n', nmap(hgt - .004 * joint, tile / w, .94 / h, (False, True)), False, 60), save_tex('stone_base_orm', np.stack([np.ones_like(rough), rough, 0 * rough], -1), False, 70, True)

def stain(Q):
    """Marks on the basin wall as pictures with alpha, four in one column (0 at the bottom). u = 0 is the end at the joint, v runs up the stone.
    0: the red mark on the lip (109, 177, 231): hard torn edges, straight lower edge, a pointed far end, orange and pale blotches inside. 1: the red stone panel in the plinth.
    2: grey mortar repair. 3: a patch of dark cracks and pits."""
    n, w = int(256 * Q), int(1024 * Q); u = (np.arange(w) + .5)[None] / w; y = 1 - (np.arange(n) + .5)[:, None] / n; f = lambda b, i, lo, ax=1: fbm(n, w, b, 900 + i, (4, ax), lo)
    hard = lambda d, e=.02: ss(-e, e, d); r1, r2, r3 = f(2.6, 1, 5), f(2.5, 2, 14), f(1.6, 3, 40); st = f(2.2, 4, 6, 3)
    edge = .80 * (1 - ss(.55, 1.02, u) ** 1.4 * .92) + .05 * st + .022 * r1 + .010 * r2; a = hard(edge - y) * hard(y - .05 - .02 * r2) * hard(u - .015 - .008 * r1) * hard(.965 + .012 * r1 - u)
    c = lerp(C(.16, .032, .018), C(.33, .075, .032), ss(-1, 1, .7 * st + .6 * r1)[..., None]); c = lerp(c, C(.50, .20, .085), (.7 * ss(.7, 1.6, r1 - .3 * st))[..., None]); c = lerp(c, C(.52, .42, .33), (.75 * ss(1.4, 1.8, r2 - .3 * r1))[..., None]); red = np.concatenate([c * (1 + .1 * r3)[..., None], (.97 * a)[..., None]], -1)
    a = hard(.90 + .05 * r1 + .03 * r2 - u) * hard(y - .06 - .03 * r1) * hard(.985 + .008 * r2 - y) * hard(u - .01); c = lerp(C(.24, .105, .078), C(.37, .20, .145), ss(-1.3, 1.3, st + .5 * r2)[..., None]); c = lerp(c, C(.46, .34, .26), (.65 * ss(1.1, 1.7, r2 + .4 * r1))[..., None])
    panel = np.concatenate([c * (1 + .08 * r3)[..., None], (.92 * a)[..., None]], -1)
    a = hard(.52 + .20 * r1 + .07 * r2 - np.hypot(u * .9, (y - .40) * 1.5)) * hard(y - .06 - .03 * r1) * hard(.94 - y); grey = np.concatenate([C(.47, .425, .36) * (1 + .10 * r2 + .06 * r3)[..., None] * (1 - .6 * np.exp(-(((.52 + .20 * r1 + .07 * r2 - np.hypot(u * .9, (y - .40) * 1.5)) / .03) ** 2)))[..., None], (.95 * a)[..., None]], -1)
    m = ss(0, .25, u) * ss(1, .75, u) * ss(0, .2, y) * ss(1, .75, y); ln = lines(f(3.1, 7, 4), 2.4 * Q) * ss(-.2, .8, r1 + 1.1 * m - .6); pit = ss(2., 2.2, f(2.4, 8, 22) + .3 * m); a = np.clip(ln * .85 + pit * .8, 0, .9) * ss(0, .4, m); dark = np.concatenate([C(.12, .105, .095) * np.ones((n, w, 1), 'f4'), a[..., None]], -1)
    return save_tex('rim_stain', np.concatenate([dark, grey, panel, red], 0), q=88)

def floor(Q):
    """Painted pool floor under half a metre of water: aqua, darker than the surface so that the pool deepens where one looks down into it, darker blotches, hairline repair lines and silt."""
    n = int(2048 * Q); a, b, c = fbm(n, n, 2.3, 41), fbm(n, n, 1.6, 42, lo=5), fbm(n, n, 2.6, 43, lo=2)
    col = lerp(C(.16, .33, .27), C(.36, .56, .47), ss(-1.2, 1.2, a)[..., None]) * (1 + .05 * b)[..., None]
    crack = np.exp(-(c / .012) ** 2) * ss(-.3, .6, fbm(n, n, 2, 44)); col = lerp(col, C(.22, .27, .24), (.7 * crack)[..., None])
    silt = ss(.6, 2.0, fbm(n, n, 2.0, 45, lo=3)); col = lerp(col, C(.42, .44, .34), (.45 * silt)[..., None])
    return save_tex('pool_floor', col, q=78), None, None

def ripples(Q):
    """Tileable ripple normals for a 3 m square of water."""
    n = int(1024 * Q); h = .004 * fbm(n, n, 3.2, 51, lo=5) + .003 * fbm(n, n, 2.4, 52, lo=16); return save_tex('water_ripple_n', nmap(h, 3 / n, 3 / n), False, 68)

def streaks(Q):
    """Moving water with alpha; v is time (one picture height = one second), see arch.card.
    water_drops, 16 columns, each 12 cm wide: 0 a solid stream with ragged edges, 1 and 11 a rope of two strands that twist round each other with a thin film between them, 2-4 fine drops, 5-7 ragged
    clumps with drops between them (these two kinds are drawn for slow, middling and fast water, arch.SPEEDS, so that a drop is nearly round at the speed it is seen at), 8 a rope broken into beads,
    9 a thin torn film, 10 empty, 12-15 one wide picture of ripples and foam. Square, because the published page keeps no side over 2048 pixels.
    water_foam: upper half two soft patches of broken white water, lower half four upright little crowns of water."""
    h = int(2048 * Q); cw = int(128 * Q); w = cw * arch.COLS; rng = np.random.default_rng(61); a = np.zeros((h, w), 'f4'); x = ((np.arange(cw) + .5) / cw)[None]; at = lambda k, n=1: (slice(None), slice(k * cw, (k + n) * cw))
    def blob(col, cx, cy, rx, ry, am):
        """One drop at cx, cy (pixels), radii rx, ry; wraps in time, clipped at the card's sides."""
        rx, ry = max(rx, .75), max(ry, .75); X = np.arange(max(int(cx - rx * 1.4 - 1), 0), min(int(cx + rx * 1.4 + 2), cw)); Y = np.arange(int(cy - ry * 1.4 - 1), int(cy + ry * 1.4 + 2))
        if len(X): q = np.hypot((X[None] - cx) / rx, (Y[:, None] - cy) / ry); i = np.ix_(Y % h, X); col[i] = np.maximum(col[i], am * ss(1.3, .55, q))
    px = cw / arch.CARD
    for k, sp in enumerate(arch.SPEEDS):
        py = h / sp; area = sp * arch.CARD
        for c, singles, lumps in ((arch.FINE + k, 420, 1), (arch.CLUMP + k, 240, 34)):
            col = a[at(c)]
            for _ in range(int(singles * area * (1.5 if k == 0 else 1))):
                r = .5 * np.clip(.0042 * np.exp(rng.normal(0, .42)), .002, .011); blob(col, rng.uniform(.03, .97) * cw, rng.random() * h, r * px, r * py * rng.uniform(1.1, 1.8), rng.uniform(.35, 1))
            for _ in range(int(lumps * area)):      # a lump: a string of blobs that hang together, 1 to 4 cm long
                x0, y0, tilt, n = rng.uniform(.15, .85) * cw, rng.random() * h, rng.normal(0, .6), int(rng.integers(3, 9))
                for q in np.linspace(-1, 1, n):
                    r = .5 * rng.uniform(.003, .011); blob(col, x0 + (.0022 * n * q * tilt + rng.normal(0, .0028)) * px, y0 + (.0022 * n * q + rng.normal(0, .0028)) * py, r * px, r * py * rng.uniform(1., 1.6), rng.uniform(.8, 1))
    side = ss(0, .08, np.minimum(x, 1 - x)); long = lambda b, s, m, lo: fbm(h, 8, b, s, (1, 99), lo)[:, :1] if m is None else fbm(h, cw, b, s, (m, 1), lo)      # noise along the time axis only, or with cells 1 / m as many per second as per width
    rag, tear, big = long(1.7, 600, 1 / 45, 5), long(1.4, 603, 1 / 45, 11), long(1.6, 601, None, 9); d = .21 + .03 * big + .05 * long(1.2, 604, None, 45) - np.abs(x - .5 - .05 * long(2.4, 602, None, 6) - .025 * long(1.6, 605, None, 50)); a[at(arch.BODY)] = np.clip(ss(-.04, .06, d + .105 * rag + .05 * tear) * (1 - .75 * ss(.4, 1.5, tear + .4 * rag) * ss(.24, .03, d)), 0, 1) * side
    T = (np.arange(h) + .5)[:, None] / h * 2 * np.pi
    for c, sd, turns in ((arch.ROPE, 610, 13), (arch.ROPE2, 640, 17)):
        mid = .5 + .035 * long(5., sd, None, 3); ph = turns * T + 1.1 * long(5., sd + 1, None, 4); arm = .075 + .02 * long(4.5, sd + 2, None, 6)
        for k in (0, 1): g = (x - mid - arm * np.sin(ph + np.pi * k)) / (.048 + .015 * long(4.5, sd + 3 + k, None, 9)); a[at(c)] = np.maximum(a[at(c)], ss(1.15, .5, np.abs(g)))
        a[at(c)] = np.maximum(a[at(c)], .26 * ss(1.05, .9, np.abs(x - mid) / np.maximum(arm * np.abs(np.sin(ph)), 1e-3)))
    y = 0.; col = a[at(arch.BEADS)]; mid = (.5 + .05 * long(3., 650, None, 4))[:, 0]
    while y < h - 40 * Q:      # beads 5 to 25 mm long at about 4 m/s, uneven gaps
        n = rng.uniform(1.5, 6) * Q; cx = mid[int(y)] * cw + rng.normal(0, 2.5 * Q); [blob(col, cx + rng.normal(0, 1.2 * Q), y + q * n, rng.uniform(2.5, 5) * Q, n, .95) for q in (0, 1.1)[:int(rng.integers(1, 3))]]; y += n * 2.2 + rng.exponential(20) * Q
    net, torn = fbm(h, cw, 3.6, 660, (1 / 4, 1), 2), fbm(h, cw, 3.4, 661, (1 / 4, 1), 1.6); a[at(arch.SHEET)] = np.clip((.10 + .16 * ss(-.5, 1.5, net) + .30 * lines(net - .5, 2 * Q)) * ss(.35, .25, torn) + .6 * lines(torn - .3, 2.4 * Q) * ss(-1.2, .8, net), 0, .8)      # a thin clear film torn by large uneven holes, each with a bright edge (111)
    crest = fbm(h, 4 * cw, 3.4, 663, (1, 2.4), 5); lace = fbm(h, 4 * cw, 4.2, 664, (1, 1.2), 9)
    a[at(arch.RINGS, 4)] = np.clip(ss(.2, 1.6, crest) * (.08 + .6 * lines(lace, 4 * Q)) + .35 * lines(crest - .4, 4 * Q) * ss(-.6, .8, lace), 0, .8)
    # water is light and dark, not white: lit from above, dark where its surface turns away
    thick = blur(a, 1.4 * Q); gy, gx = np.gradient(thick); lit = np.clip(.62 + (1.5 * gy + .7 * gx) * Q, .22, 1.25) + .35 * ss(.10, .20, (.8 * gy + .6 * gx) * Q); lit[at(arch.ROPE)] *= 1 - .22 * ss(-.5, 1.2, long(2.2, 670, 1 / 12, 6)); lit[at(arch.ROPE2)] *= 1 - .22 * ss(-.5, 1.2, long(2.2, 671, 1 / 12, 6)); lit[at(arch.RINGS, 4)] = .85
    white = lambda a_, sh: np.concatenate([np.clip(C(.76, .82, .86) * sh[..., None], 0, .95), a_[..., None]], -1); shade = lit
    out = [save_tex('water_drops', white(np.clip(a, 0, .97), shade), q=84)]; m = int(1024 * Q) // 2; f = np.zeros((2 * m, 2 * m), 'f4'); q = (np.arange(m) + .5) / m * 2 - 1; rad = np.hypot(q[None], q[:, None])
    for k in range(2):      # flat patches: a churned middle, torn lace round it, everything fading out softly
        n1, n2, n3 = fbm(m, m, 2., 660 + k, lo=2), fbm(m, m, 1.5, 662 + k, lo=8), fbm(m, m, 1.2, 664 + k, lo=20); body = ss(1.0, .15, rad + .22 * n1); lace = np.exp(-(n2 / .35) ** 2) * .8 + .4 * ss(.4, 1.6, n3)
        f[:m, k * m:(k + 1) * m] = np.clip(.55 * body ** 1.5 * (.10 + .95 * lace + .25 * ss(.5, 0, rad + .2 * n1)), 0, .92) * ss(1, .85, rad)
    t = m // 2; yy, xx = 1 - (np.arange(m) + .5)[:, None] / m, (np.arange(t) + .5)[None] / t * 2 - 1
    for k in range(4):      # little crowns: tongues of water leaning outwards from a ragged foot, drops thrown off them. No mist. About twice as wide as high on their cards
        cell = f[m:, k * t:(k + 1) * t]; cell[:] = .75 * ss(.03, -.03, yy - (.20 + .10 * fbm(8, t, 1.6, 670 + k, (99, 1), 3)[:1]) * np.clip(1 - (xx / .8) ** 2, 0, 1))
        for _ in range(7):      # a tongue of water: blobs that shrink towards its tip and come apart
            x0 = rng.uniform(-.5, .5); top = rng.uniform(.2, .6) * (1 - .5 * abs(x0)); lean = .5 * x0 + rng.normal(0, .15)
            for q in np.linspace(0, 1, 9): r = (.055 - .035 * q) * rng.uniform(.7, 1.2); cell[:] = np.maximum(cell, .92 * ss(1.2, .75, np.hypot((xx - x0 - lean * q ** 1.3 - rng.normal(0, .02)) / r, (yy - top * q) / (r * rng.uniform(1, 1.9)))))
        for _ in range(75):
            cy = rng.random() ** 1.5 * .92; cx = np.clip(rng.normal(0, .42), -.9, .9); r = rng.uniform(.014, .036); cell[:] = np.maximum(cell, ss(1.25, .7, np.hypot(xx - cx, yy - cy) / r) * rng.uniform(.7, .95))
        cell *= ss(1, .95, np.abs(xx)) * ss(1, .97, yy) * ss(-.02, .09, yy - .08 * (1 + .6 * fbm(8, t, 1.4, 680 + k, (99, 1), 5)[:1]) - .10 * xx ** 2)      # a torn soft foot, or the card's lower edge shows as a white line on the water
    out.append(save_tex('water_foam', white(f, 1 - .1 * ss(-1, 1, fbm(2 * m, 2 * m, 1.4, 690, lo=8))), q=84)); return out

def blur(a, sig):
    """Tileable gaussian blur, sig in pixels."""
    fy = np.fft.fftfreq(a.shape[0])[:, None]; fx = np.fft.rfftfreq(a.shape[1])[None]; return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * sig) ** 2 * (fx ** 2 + fy ** 2)), s=a.shape).astype('f4')

# Colour of the bronze by height above the paving (linear albedo), after photos 231, 230, 177: one teal casting, bright and wet on the lip, clean plates on the plinth, dark on stem and undersides.
ZONES = {'base': [(1.02, (.026, .142, .124)), (1.28, (.034, .172, .148))],
         'shaft': [(1.28, (.030, .115, .105)), (1.7, (.017, .064, .064)), (2.6, (.015, .056, .058)), (2.75, (.024, .085, .080)), (2.86, (.022, .078, .075)), (2.90, (.010, .036, .037)), (3.0, (.011, .040, .040)), (3.08, (.008, .070, .066)), (3.26, (.010, .100, .094)), (3.30, (.036, .140, .122))],
         'bowl': [(3.30, (.008, .026, .026)), (3.46, (.008, .050, .046)), (3.50, (.010, .092, .082)), (3.58, (.013, .112, .098)), (3.60, (.25, .35, .26)), (3.706, (.25, .36, .275)), (3.716, (.030, .135, .118)), (3.74, (.062, .27, .245)), (3.945, (.072, .32, .29))],
         'upper': [(3.9, (.034, .165, .145)), (4.47, (.036, .175, .155)), (4.5, (.012, .044, .046)), (5.95, (.013, .048, .049)), (6.0, (.050, .085, .072)), (6.03, (.10, .155, .125)), (6.195, (.13, .19, .15)), (6.21, (.010, .040, .037)), (6.345, (.015, .060, .055)), (6.35, (.27, .31, .22)), (6.367, (.25, .30, .21)), (6.375, (.050, .125, .100)), (6.44, (.045, .150, .130)), (6.455, (.030, .160, .145)), (6.485, (.034, .18, .16))],
         'finial': [(6.4, (.055, .115, .075)), (7.0, (.045, .100, .070)), (7.12, (.030, .090, .068)), (7.36, (.034, .125, .100)), (7.763, (.036, .145, .122))], 'plain': [(0, (.030, .118, .106)), (1.2, (.034, .130, .116))]}
DRIPS = {'base': .9, 'shaft': .5, 'bowl': .15, 'upper': .45, 'finial': .8, 'plain': .35}      # how much chalk may run there

def bronze(Q, rows):
    """Atlas for the central bronze (rows stacked by height, u once round, the big bowl four times): ornament as a normal map, the colour of ZONES weathered by teal()."""
    h, w = int(4096 * Q), int(2048 * Q); hgt, tone = np.zeros((h, w), 'f4'), np.zeros((h, 1, 3), 'f4'); up, drip, gloss, rep = (np.full((h, 1), k, 'f4') for k in (.5, .5, 0, 1)); sx = np.full((h, 1), .003 / Q, 'f4'); sy = sx.copy(); under = np.zeros((h, 1), 'f4'); U = ((np.arange(w) + .5) / w)[None]; hollow, lime, wet = (np.zeros((h, w), 'f4') for _ in range(3)); cols = np.broadcast_to(np.arange(w), (h, w)).copy(); run1, run2, spot = fbm(h, w, 2.3, 75, (14, 1), 8), fbm(h, w, 1.9, 76, (14, 1), 20), fbm(h, w, 2., 77, (.4, 1), 6)
    for name, (v0, v1, L, P) in rows.items():
        y0, y1 = round((1 - v1) * h), round((1 - v0) * h); n = y1 - y0; S = (1 - (np.arange(n) + .5) / max(n, 1)) * L; S = np.interp(S, *arch.dense(P)[::-1]) if name == 'bowl' else S; drip[y0:y1] = DRIPS[name]
        if n < 2: continue
        if P is None: z = arch.PLINTH_TOP + S[:, None]; outer = z > 0
        else:
            sp = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); z = np.interp(S, sp, P[:, 1])[:, None]; r = np.interp(S, sp, P[:, 0])[:, None]; outer = (S <= sp[np.argmax(P[:, 1])])[:, None]; k = arch.BOWL_REP if name == 'bowl' else 1
            up[y0:y1] = .5 - .5 * np.interp(S, sp, np.gradient(P[:, 0], sp))[:, None]; sx[y0:y1] = 2 * np.pi * np.maximum(r, .05) / w / k; sy[y0:y1] = np.maximum(-np.gradient(S), 1e-5)[:, None]
            hgt[y0:y1] = ornament.height(name, U / k, z, outer, np.interp(S, sp, np.minimum(P[:, 2], 2 - P[:, 2]) if P.shape[1] > 2 else 0 * sp)[:, None] > .5)
        zz, cc = zip(*ZONES[name]); t = np.stack([np.interp(z[:, 0], zz, [c[i] for c in cc]) for i in range(3)], -1); inside = C(.030, .125, .110); tone[y0:y1, 0] = np.where(outer, t, np.where(z > arch.UP_TOP - .03 if name == 'upper' else z > 3.92 if name == 'bowl' else z > 9, t, inside))
        if name == 'bowl':      # the shells of the band stand in dark hollows (231, 111)
            q = (z > 3.602) & (z < 3.704) & outer; x = np.tan((2 * np.pi * U / k + np.pi / 8) % (np.pi / 4) - np.pi / 8) / np.tan(np.pi / 8); hollow[y0:y1] = q * ss(-.05, .12, ornament.oval(x, (z - 3.602) / .102)[0]) * (.42 + .58 * ss(-.007, -.020, hgt[y0:y1]))      # dark between the ribs, the shell itself pale
        if name == 'bowl':      # water runs down each face square to its edge, not in planes through the axis
            q = (2 * np.pi * U / k + np.pi / 8) % (np.pi / 4) - np.pi / 8; cols[y0:y1] = (np.arange(w)[None] + (np.arctan(np.tan(q) * np.where(outer, r, arch.RIM) / arch.RIM) - q) / (2 * np.pi) * k * w).round().astype(int) % w
        q1, q2, q3 = (np.take_along_axis(m[y0:y1], cols[y0:y1], 1) for m in (run1, run2, spot)); end = lambda top, long: ss(top - long, top - .15 * long, z)      # runs of lime and of water, in the way the water takes: over the lips, down their outside and in under the bowls
        if name == 'bowl': below = outer * (z < 3.90) * ss(3.585, 3.61, z); lime[y0:y1] = below * ss(.8, 1.7, q1 + .5 * q2) * np.where(z > 3.715, .18, .55) + outer * np.exp(-((z - 3.728 - .004 * q3) / .008) ** 2) * ss(.1, 1.3, q3) * .8 + ~outer * np.exp(-((z - 3.905 - .004 * q3) / .010) ** 2) * .8; wet[y0:y1] = below * ss(.5, 1.4, -q1 + .4 * q2) * np.where(z > 3.715, .45, 1)
        if name == 'upper':
            off = (((U - arch.SPOUT0 / (2 * np.pi)) * arch.SPOUTS + .5) % 1 - .5) / arch.SPOUTS * 2 * np.pi * r + .006 * q1; fall = outer * (z < 6.47) * end(6.45, .34) * (z > 6.0); lime[y0:y1] = fall * (.4 * np.exp(-((np.abs(off) - .032) / .014) ** 2) * ss(-1., .6, q2) + .3 * ss(1., 1.9, q1)) + outer * ss(6.348, 6.351, z) * ss(6.371, 6.367, z) * ss(-.6, .8, q3) * .7
            lime[y0:y1] *= np.where((z > 6.215) & (z < 6.347), .3, 1); wet[y0:y1] = fall * np.exp(-(off / .018) ** 2); y = (z - 6.218) / .127; hollow[y0:y1] = outer * (y > 0) * (y < 1) * .85 * ss(.62, .2, np.abs(np.cos(np.pi * 64 * (U + .035 * y * y))))      # dark between the ribs
        if name == 'base': q4 = fbm(h, w, 1.5, 78, (14, 1), 40)[y0:y1]; lime[y0:y1] = outer * .36 * ss(-.5, 1.9, .7 * q1 + .7 * q4); wet[y0:y1] = outer * .6 * ss(.6, 1.7, -q4)      # soft upright runs, pale and dark (231)
        if name == 'finial': lime[y0:y1] = .6 * outer * ss(1., 1.8, q1); wet[y0:y1] = outer * ss(.6, 1.5, -q1)
        if name in ('bowl', 'shaft'): under[y0:y1] = outer * ((z < 3.59) & (z > 2.86))
        gloss[y0:y1] = {'bowl': np.where(outer, .9 * ss(3.71, 3.74, z), .5), 'upper': .5 * ss(4.6, 4.4, z) + .5 * ss(6.44, 6.46, z), 'base': .35, 'finial': .3}.get(name, 0 * z)
    b, f, big = fbm(h, w, 1.6, 72, (.22, 1), 5), fbm(h, w, .8, 73, (.4, 1), 30), fbm(h, w, 2.2, 71, (.22, 1), 1); g = lambda n: .5 + .14 * n
    ao = np.clip(1 + (hgt - blur(hgt, 9 * Q)) / .010, .15, 1); ao = np.where(hollow > 0, np.maximum(ao, .62), ao); cav = np.clip(.5 + (hgt - blur(hgt, 3 * Q)) / .006, 0, 1)
    col, rough, metal = teal(ao, cav, up, g(big), g(f), g(np.take_along_axis(fbm(h, w, 1.9, 74, aniso=(14, 1), lo=6), cols, 1)), g(b), .5, 0, .3, lerp(tone, C(.012, .052, .046), hollow[..., None]), drip, gloss)
    lime = np.clip(lime, 0, 1) * (.8 + .2 * np.clip(b, -1, 1)); col = lerp(lerp(col, col * .5, (.8 * wet)[..., None]), C(.42, .48, .41), (.75 * lime)[..., None]); rough = lerp(lerp(rough, .16, .8 * wet), .85, lime); metal = np.maximum(metal, .7 * under) * (1 - lime)      # under the bowls bare wet metal: as paint it mirrored the paving as a grey-brown film
    return save_tex('bronze', col, q=80), save_tex('bronze_n', nmap(hgt + (.0004 * b + .00008 * f) * np.minimum(sy / .004, 1), sx, sy), False, 62), save_tex('bronze_orm', np.stack([np.ones_like(rough), rough, metal], -1), False, 74, True)

def teal(ao, cav, up, n1, n2, st, n3, st2, z, wet=.3, tone=C(.030, .105, .097), drip=.35, gloss=0.):
    """The fountain's own bronze: one clean teal skin, uneven only in broad patches of lightness and gloss, dark hollows, rubbed edges a little brighter, and a few chalk runs where drip allows.
    Same arguments as patina, so carve.py can put it in its place."""
    g = lambda x: (x - .5) / .14; a, f, s, m = g(n1), g(n2), g(st), g(n3); steep = ss(.8, .3, up); recess = ss(.85, .35, ao)
    col = tone * (1 + .13 * np.clip(a, -2, 2) + .10 * np.clip(m, -2, 2) + .03 * f)[..., None]; col = lerp(col, col * C(1.25, .92, .82), (.4 * ss(.4, 1.6, m - .6 * a))[..., None])        # browner patches
    col = lerp(col, tone * C(.28, .30, .32), (.9 * recess)[..., None]); col = lerp(col, col * 1.45 + .006, (.55 * ss(.58, .85, cav))[..., None])
    run = np.clip(ss(1.8, 2.8, s + .5 * a) * steep * drip, 0, 1); col = lerp(col, C(.30, .40, .35), (.6 * run)[..., None]); wetrun = ss(1.1, 2.0, -s) * steep * drip; col = lerp(col, col * .6, (.6 * wetrun)[..., None])
    rough = np.clip(.46 - .26 * gloss + .10 * np.clip(.7 * a + .7 * m, -1.6, 1.6) * (1 - .5 * gloss) + .03 * f + .25 * recess + .25 * run - .12 * wetrun, .14, .95); return col, rough, .12 * (1 - recess) * (1 - run)

# One patina for all figures (photo 231, against the white paving in the same sun: mermaid 1.76 times as bright, tritons 1.55 to 1.66, children 1.54, the bowl's lip 0.77)
def rough_figures():
    """Paint of the rough seated figures (left half) and children (right half), v = height / 1.25 m: pale crust, dark green wet drapery and feet with a ragged edge."""
    n, f = fbm(512, 512, 1.8, 91, lo=3), fbm(512, 512, 1.2, 92, (.3, 1), 8); z = 1.25 * (1 - (np.arange(512)[:, None] + .5) / 512); cut = np.where(np.arange(512)[None] < 256, .46, .12)
    run = .85 * ss(.4, 1.3, fbm(512, 512, 1.7, 93, (12, 1), 4) + .4 * n)      # green where water runs down
    return save_tex('rough_figures', lerp(C(.030, .125, .110) * (1 + .15 * f)[..., None], C(.38, .42, .36) * (1 + .10 * n + .08 * f)[..., None], (ss(-.05, .05, z - cut + .05 * n + .02 * f) * (1 - run))[..., None]))

GREY = (C(.045, .16, .14), C(.24, .38, .33), C(.006, .02, .02), C(.008, .035, .032), 0.)        # verdigris going grey: mid, sun-bleached, recess, water run, gloss
def patina(ao, cav, up, n1, n2, st, n3, st2, z, wet=.3, tone=GREY):
    """Weathered bronze of the stand-in figures from baked masks (0..1): occlusion, convexity, slope (1 = facing up), three noises, two vertical streak noises, height / 2.
    Paler where rain and sun reach, dark in recesses and water runs, pale mineral runs. Returns colour, roughness, metallic."""
    g = lambda x: (x - .5) / .14; a, f, s1, m, s2 = g(n1), g(n2), g(st), g(n3), g(st2); expo = ss(.1, .9, .5 * (up * 2 - 1) + .25 * a + .35 - .5 * wet)
    col = lerp(tone[0], tone[1], expo[..., None]); recess = ss(.85, .35, ao); steep = ss(.8, .3, up); col = lerp(col, tone[2], np.clip(.9 * recess + .4 * ss(.45, .25, cav), 0, 1)[..., None])
    run = np.clip(ss(.7, 1.6, s1 + .3 * m) * steep * (1 + wet), 0, 1); col = lerp(col, tone[3], (.85 * run)[..., None]); lime = ss(1.0, 2.0, s2 + .4 * a) * steep * (.5 + .5 * ss(.9, .5, ao)); col = lerp(col, C(.50, .56, .50), (.7 * lime)[..., None])
    col = lerp(col, col * 1.5 + .01, (.4 * ss(.55, .8, cav))[..., None]) * (1 + .12 * np.clip(f, -2, 2))[..., None]
    return col, np.clip(.62 - tone[4] + .15 * expo - .4 * run - .25 * wet * (1 - expo) + .2 * lime + .04 * f, .14, 1), np.clip(.35 * (1 - expo) - lime - .2 * recess, 0, .5)
