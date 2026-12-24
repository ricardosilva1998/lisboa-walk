# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tileable textures for the calcada, one stone at a time (numpy only, runs inside Blender).
Wave template measured by rectifying photos 46, 230 and 231: edges are compass arcs, period P,
band pitch P/2.05, scale taken from the 7.8 m fountain basin.
blender -b --factory-startup -P stones.py -- [pixels] [wave|plain|lioz|kerb|grate|drain|decals ...]"""
import math, pathlib, sys
import numpy as np
import bpy
HERE = pathlib.Path(__file__).resolve().parent
P, BAND = 2.46, 0.60                       # wave period along X, height of one colour band along Y
WAVE_TILE = (3 * P, 12 * BAND)             # 7.38 x 7.20 m
PLAIN_TILE = (7.2, 7.2)
LIOZ_TILE = (2.4, 2.4)
DASH_X = (.42, .90, 1.38, 1.86)            # black dashes, metres from the west edge of the wide pavement strip (photos 187, 188)


def noise(shape, wl, seed, sharp=2.0):
    """Periodic gaussian noise, unit variance, wavelength wl in pixels (number or (y, x))."""
    wy, wx = wl if isinstance(wl, tuple) else (wl, wl)
    r = np.random.default_rng(seed).standard_normal(shape, dtype=np.float32)
    fy = np.fft.fftfreq(shape[0])[:, None] * wy; fx = np.fft.rfftfreq(shape[1])[None] * wx
    out = np.fft.irfft2(np.fft.rfft2(r) * np.exp(-(fy ** 2 + fx ** 2) * sharp).astype(np.float32), shape).astype(np.float32)
    return (out - out.mean()) / out.std()


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def edge(x):
    """Height of a band edge over x: half circles (very slightly squashed), crest at x = 0."""
    u = (x / P + .25) % 1; q = P / 4
    return np.where(u < .5, 1, -1) * BAND * np.sqrt(np.maximum(0, 1 - ((np.where(u < .5, u, u - .5) * P - q) / q) ** 2))


def wave_seeds(rng):
    W, H = WAVE_TILE; S = []                # x, y, angle, half length, half height, colour, priority
    q = P / 4; a = np.linspace(0, np.pi, 700)[:-1]
    # one edge curve over 5 periods, by arc angle so the vertical flanks are sampled evenly
    c = np.concatenate([np.c_[k * P / 2 - q * np.cos(a), (1 if k % 2 == 0 else -1) * BAND * np.sin(a)] for k in range(-2, 9)])
    tan = np.gradient(c, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]; nor = np.c_[-tan[:, 1], tan[:, 0]]
    sub = c[::6]
    dist = lambda p, dy: np.min(np.hypot(p[:, 0, None] - sub[None, :, 0], p[:, 1, None] - sub[None, :, 1] - dy), 1)
    rows = []
    for side in (0, 1):                     # rows that follow the lower edge, then the upper edge
        for k in range(9):
            s = .034 + k * .0655
            p = c + np.array([0, side * BAND]) + nor * s * (1 if side == 0 else -1)
            own, other = dist(p, side * BAND), dist(p, (1 - side) * BAND)
            share = .5 + (.34 if side else -.34) * np.cos(2 * np.pi * p[:, 0] / P)
            inside = (p[:, 1] > edge(p[:, 0]) - .0) & (p[:, 1] < edge(p[:, 0]) + BAND)
            ok = inside & (own > s - .004) & (own / (own + other) < share) & (other > .03)
            rows.append((k, p, np.arctan2(tan[:, 1], tan[:, 0]), ok, nor * (1 if side == 0 else -1)))
    for band in range(12):
        for k, p, ang, ok, out in rows:
            step = np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)]; L = np.cumsum(step)
            if k > 1:                       # only the first two rows hug the edge; the courses inside wander and break (027)
                knots = np.cumsum(rng.uniform(.4, 1.2, 60)); jump = rng.normal(0, .016, 61)[np.searchsorted(knots, L)]
                p = p + out * (min(1, (k - 1) / 2.5) * (.008 * np.sin(L * rng.uniform(4, 12) + rng.uniform(0, 6.3)) + jump))[:, None]
            t = rng.uniform(0, .06)
            while t < L[-1]:
                w = np.clip(rng.normal(.066, .012), .042, .098)
                i = min(np.searchsorted(L, t + w / 2), len(L) - 1); t += w
                if ok[i] and 0 <= p[i, 0] < W: S.append((p[i, 0], p[i, 1] + band * BAND, ang[i] + rng.normal(0, .035), w / 2, .0325 * rng.normal(1, .07), band % 2, k))
    S = np.array(S); S[:, 1] %= H
    return S[np.argsort(S[:, 6], kind='stable')], (W, H)


def plain_seeds(rng):
    W = H = PLAIN_TILE[0]; S = []; n = 76; a = W / n; L = W * math.sqrt(2)   # rows at 45 degrees, each closes on itself
    for r in range(n):
        t = rng.uniform(0, .07)
        ws = np.clip(rng.normal(.069, .009, 400), .048, .095); m = np.argmin(abs(np.cumsum(ws) - L)); ws = ws[:m + 1]; ws *= L / ws.sum()
        c = t + np.cumsum(ws) - ws / 2
        S += [((q / math.sqrt(2)) % W, (q / math.sqrt(2) + r * a) % H, math.pi / 4, w / 2, a / math.sqrt(2) / 2 * rng.normal(1, .05), 1, 1) for q, w in zip(c, ws)]
    S = np.array(S)
    part = lambda n, L: (lambda w: (np.cumsum(w) - w / 2 - L / 2, w / 2))((lambda w: w / w.sum() * L)(rng.uniform(.55, 1.45, n)))   # n uneven pieces of a length: centres, half sizes
    for j in range(6):                      # dashes: 3 columns of 6 to 8 uneven black stones, 19 cm across, 46 cm along the kerb; -1 = owns its rectangle; colour 0 to .45 = how worn and grey the dash is (187, 188)
        for x in DASH_X:
            y = .6 + j * 1.2 + rng.normal(0, .02); S = S[~((abs(S[:, 0] - x) < .126) & (abs(S[:, 1] - y) < .261))]
            pale = rng.uniform(0, .45); S = np.r_[S, [(x + u, y + v, rng.normal(0, .05), a, b, pale, -1) for u, a in zip(*part(3, .192)) for v, b in zip(*part(rng.integers(6, 9), .462))]]
    return S, (W, H)


OWN = .3                                   # stones of a dash win every pixel of their own square, so the dash has straight sides


def raster(S, gauge, size, px, warp=None):
    """Voronoi with a four-sided gauge per stone: gives irregular quads. Returns id, d1, d2."""
    W, H = size; nx, ny = px; sx, sy = nx / W, ny / H
    d1 = np.full((ny, nx), 9, np.float32); d2 = d1.copy(); idx = np.zeros((ny, nx), np.int32)
    nrm, rad = gauge; R = .064; kx, ky = int(R * sx) + 1, int(R * sy) + 1
    ox, oy = np.meshgrid(np.arange(-kx, kx + 1), np.arange(-ky, ky + 1))
    for i in range(len(S)):
        cx, cy = S[i, 0] * sx, S[i, 1] * sy; ix, iy = int(cx), int(cy)
        X = (ix + np.arange(-kx, kx + 1)) % nx; Y = (iy + np.arange(-ky, ky + 1)) % ny
        dx = ((ox + ix + .5 - cx) / sx).astype(np.float32); dy = ((oy + iy + .5 - cy) / sy).astype(np.float32)
        g = np.ix_(Y, X)
        if warp is not None: dx = dx + warp[0][g]; dy = dy + warp[1][g]
        d = 0
        for j in range(4):
            v = np.maximum(0, dx * nrm[i, j, 0] + dy * nrm[i, j, 1]) / rad[i, j]; v2 = v * v; v2 = v2 * v2; v2 = v2 * v2; d = d + v2 * v2
        d = np.sqrt(np.sqrt(np.sqrt(np.sqrt(d))))
        if S[i, 6] == -1: d = np.where(d < 1.12, d * OWN, d + .6)
        a, b, w = d1[g], d2[g], idx[g]; new = d < a
        d2[g] = np.where(new, a, np.minimum(b, d)); w[new] = i; idx[g] = w; d1[g] = np.where(new, d, a)
    return idx, d1, d2


def make_gauge(S, skew):
    a = S[:, 2, None] + np.arange(4) * math.pi / 2 + skew
    r = np.stack([S[:, 3], S[:, 4], S[:, 3], S[:, 4]], 1)
    return np.stack([np.cos(a), np.sin(a)], 2).astype(np.float32), r.astype(np.float32)


def layout(S, size, rng):
    """Drop crowded seeds, fill holes, relax so every stone gets a similar piece of ground."""
    W, H = size; keep = []; cell = {}; G = .07; nx, ny = int(W / G), int(H / G)
    for s in S:
        gx, gy = int(s[0] / W * nx) % nx, int(s[1] / H * ny) % ny
        near = [o for a in (-1, 0, 1) for b in (-1, 0, 1) for o in cell.get(((gx + a) % nx, (gy + b) % ny), ())]
        if s[6] != -1 and any(math.hypot((s[0] - o[0] + W / 2) % W - W / 2, (s[1] - o[1] + H / 2) % H - H / 2) < .047 for o in near): continue
        cell.setdefault((gx, gy), []).append(s); keep.append(s)
    S = np.array(keep); px = (int(W / .005), int(H / .005)); yy, xx = np.mgrid[0:px[1], 0:px[0]]
    for it in range(6):
        idx, d1, _ = raster(S, make_gauge(S, np.zeros((len(S), 4))), size, px)
        if it < 3:                          # holes: add a stone where nothing reaches
            hole = np.argwhere(d1 > 1.42); rng.shuffle(hole); new = []
            for y, x in hole:
                p = ((x + .5) / px[0] * W, (y + .5) / px[1] * H)
                if all(math.hypot(p[0] - n[0], p[1] - n[1]) > .05 for n in new):
                    o = S[idx[y, x]]; new.append((p[0], p[1], o[2], .028, .028, 1 if o[6] == -1 else o[5], 5))
            if new: S = np.r_[S, new]; print('   filled', len(new), flush=True); continue
        i = idx.ravel(); n = np.maximum(np.bincount(i, minlength=len(S)), 1)
        dx = ((xx.ravel() + .5) / px[0] * W - S[i, 0] + W / 2) % W - W / 2; dy = ((yy.ravel() + .5) / px[1] * H - S[i, 1] + H / 2) % H - H / 2
        mx, my = np.bincount(i, dx, len(S)) / n, np.bincount(i, dy, len(S)) / n
        ca, sa = np.cos(S[:, 2]), np.sin(S[:, 2]); u = (mx * ca + my * sa) * .8; v = (-mx * sa + my * ca) * np.where(S[:, 6] == 0, .15, .8)   # edge rows stay on the edge
        free = S[:, 6] != -1; u, v = u * free, v * free
        S[:, 0] = (S[:, 0] + u * ca - v * sa) % W; S[:, 1] = (S[:, 1] + u * sa + v * ca) % H
        g = np.clip(np.sqrt(n * (W / px[0]) * (H / px[1]) / (4 * S[:, 3] * S[:, 4])), .85, 1.15); g[~free] = 1; S[:, 3] *= g; S[:, 4] = np.where(S[:, 6] == 0, S[:, 4], S[:, 4] * g)
    return S


def save(name, rgb, q):
    """rgb 0..1 as it should sit in the file; row 0 of the array is the bottom of the image."""
    h, w = rgb.shape[:2]; a = np.ones((h, w, 4), np.float32); a[..., :rgb.shape[2]] = rgb
    im = bpy.data.images.new(name, w, h, alpha=rgb.shape[2] == 4); im.colorspace_settings.name = 'Non-Color'   # values are already encoded
    im.pixels.foreach_set(np.clip(a, 0, 1).ravel()); s = bpy.context.scene; s.view_settings.view_transform = 'Raw'
    f = s.render.image_settings; f.file_format = 'WEBP'; f.quality = q; f.color_mode = 'RGBA' if rgb.shape[2] == 4 else 'RGB'
    (HERE / 'tex').mkdir(exist_ok=True); p = HERE / 'tex' / f'{name}.webp'; im.save_render(str(p)); bpy.data.images.remove(im); print(f'   {p.name} {w}x{h} {p.stat().st_size / 1e6:.1f} MB', flush=True)


def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - .055)


def orm(rough, metal=0.): return np.stack([np.ones_like(rough), rough, np.zeros_like(rough) + metal], 2)


def normal(z, size):
    sy, sx = size[1] / z.shape[0], size[0] / z.shape[1]
    gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * sx); gy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / (2 * sy)
    n = np.stack([-gx, -gy, np.ones_like(z)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


def cobbles(name, seeds, px, seed, gap=1., soil=1., skew=.085, lime=(.565, .532, .487)):   # gap: joint width, soil: brightness of the joint filling, lime: albedo of the white stones
    rng = np.random.default_rng(seed); S, size = seeds(rng); S = layout(S, size, rng); N = len(S); print(name, N, 'stones', flush=True)
    W, H = size; sh = (px, px); m = px / W         # pixels per metre
    n = lambda wl, s: noise(sh, wl * m, seed * 100 + s)
    warp = (n(1.6, 1) * .006 + n(.35, 2) * .0025 + n(.03, 3) * .0011, n(1.6, 4) * .006 + n(.35, 5) * .0025 + n(.03, 6) * .0011)
    free = S[:, 6] != -1; nrm, rad = make_gauge(S, rng.normal(0, skew, (N, 4)) * free[:, None]); rad = (rad * rng.normal(1, .06 * free[:, None], (N, 4))).astype(np.float32); idx, d1, d2 = raster(S, (nrm, rad), size, (px, px), warp)
    pick = lambda a: np.asarray(a, np.float32)[idx]
    r = pick(np.sqrt(S[:, 3] * S[:, 4])); white = S[:, 5][idx] > .5
    sd = np.minimum((d2 - d1) * r * .5, (pick(rng.normal(1.17, .04, N)) - d1) * r)
    sd = np.where(pick(~free) > .5, (1 - d1 / OWN) * r, sd) - pick(np.clip(rng.gamma(2.2, .0009 * gap, N), .0005, .0065)) * np.clip(1 + .45 * n(.05, 17), .25, 2.4); del d2   # joints open and close
    gone = np.zeros(N, bool); gone[rng.choice(N, 3, False)] = True; sd = np.where(gone[idx], np.minimum(sd, -.001), sd)
    top = smooth(-.0004, .0016, sd)
    # relief, metres
    yy, xx = np.mgrid[0:px, 0:px].astype(np.float32); lx = ((xx + .5) / px * W - pick(S[:, 0]) + W / 2) % W - W / 2; ly = ((yy + .5) / px * H - pick(S[:, 1]) + H / 2) % H - H / 2; del xx, yy
    tilt = rng.normal(0, .030, (N, 2)); lift = np.clip(rng.normal(0, .0011, N), -.003, .002); lift[rng.random(N) < .006] -= .005
    chip = n(.022, 7); fine = n(.007, 8); cleft = np.abs(n(.030, 9)) - .8; hew = n(.012, 18)
    stone = pick(lift) + lx * pick(tilt[:, 0]) + ly * pick(tilt[:, 1]) - np.clip(.0032 + .0012 * chip, .001, .007) * np.exp(-np.maximum(sd, 0) / .0017) - .0009 * d1 ** 2 \
        + np.where(white, .00046 * chip + .00026 * cleft + .00022 * hew + .00013 * fine, .00040 * chip + .00042 * cleft + .00024 * hew + .00010 * fine); del lx, ly, cleft, hew
    fill = np.clip(n(.25, 10) * .5 + n(.05, 11) * .5, -1.5, 1.5); grit = n(.0045, 12)
    joint = -.0062 + .0016 * fill + .00035 * grit; joint = np.where(gone[idx], joint - .012, joint)
    z = joint + (np.maximum(stone, joint) - joint) * top; del stone
    # base colour, linear albedo
    val = np.exp(rng.normal(0, 1, N) * np.where(S[:, 5] > .5, .105, .19)) * (1 + 1.6 * S[:, 5] * (S[:, 5] < .5)); warm = rng.normal(0, 1, N)[:, None]
    cw = np.array(lime) * (1 + np.array([.018, 0, -.034]) * warm); cb = np.array([.108, .113, .122]) * (1 + np.array([.035, .005, -.035]) * warm)
    odd = rng.random(N); cw[odd < .045] *= [.90, .84, .76]; cw[(odd > .045) & (odd < .08)] *= [.76, .77, .79]; cw[(odd > .08) & (odd < .088)] *= [.93, .81, .73]; cb[odd < .04] *= [1.4, 1.27, 1.12]
    c = pick(np.where(S[:, 5, None] > .5, cw, cb) * val[:, None])
    blot = n(.028, 13); speck = n(.006, 15)
    t = np.where(white, 1 + .055 * blot + .035 * speck - .10 * (np.abs(n(.045, 14)) < .10) - .16 * smooth(1.5, 2.6, n(.010, 16)), 1 + .11 * blot + .07 * speck + .25 * smooth(1.3, 2.6, chip))
    grime = np.exp(-np.maximum(sd, 0) / .0028) * np.clip(.20 + .18 * fill + pick(rng.normal(0, .08, N)), 0, .6)
    c = c * t[..., None] * (1 - (grime * np.where(white, 1, .35))[..., None] * np.array([.80, .88, 1], np.float32))
    sand = np.array([.155, .141, .121], np.float32) * soil * ((1 + .17 * grit + .22 * fill) * np.where(white, 1, np.where(pick(free) > .5, .52, .30)) * np.clip(.80 + .5 * smooth(-.0085, -.0035, joint), .7, 1.25))[..., None]
    c = (sand + (c - sand) * top[..., None]).astype(np.float32); del sand
    rough = np.where(white, .58 + .06 * blot + .05 * speck, .58 + .07 * blot + .04 * speck) + pick(rng.normal(0, .045, N))   # basalt is matt grey in the sun (027, 230)
    rough = np.clip(rough + .22 * grime, .24, .95); rough = .95 + (rough - .95) * top
    print('   mean albedo', c.reshape(-1, 3).mean(0).round(3), 'white', c[white & (sd > .008)].mean(0).round(3), 'black', c[~white & (sd > .008)].mean(0).round(3), flush=True)
    save(f'{name}_color', srgb(c), 82); save(f'{name}_normal', normal(z, size), 84); save(f'{name}_rough', orm(rough)[::2, ::2], 80)


def lioz(px, seed=5, name='lioz', worn=False):
    """Lioz slab stone (122, 184, 294, 295): cream limestone clouding to pink, with veins and crisp little cracks that sit in patches, so one slab is nearly clean and the next is full of them.
    worn: the kerbs, rained on and driven over: mottled pink and ochre, grey patches, dark specks, a rougher face (122)."""
    m = px / LIOZ_TILE[0]; n = lambda wl, s: noise((px, px), (wl[0] * m, wl[1] * m) if isinstance(wl, tuple) else wl * m, seed * 100 + s)
    big, mid, f, g = n(.55, 1), n(.16, 2), n(.006, 8), n(.0025, 18); patch = smooth(.35, 1.3, n(.60, 20) + .35 * n(.12, 21))
    c = np.array([.640, .606, .556]) * (1 + .03 * big + .035 * mid + .05 * f + .06 * g)[..., None]
    pink = smooth(-.6, 1.6, n(.42, 22) + .4 * n(.09, 23))[..., None]; c = c * (1 - pink * np.array([.01, .075, .11]))
    vein = np.exp(-np.abs(n((.07, .28), 4) + .4 * n(.03, 5)) / .03) * smooth(.2, 1.6, n(.4, 6)); pale = smooth(1.3, 2.0, n((.02, .05), 9))   # veins only here and there
    c = c * (1 - vein[..., None] * np.array([.10, .16, .21]) + .06 * pale[..., None])
    crack = smooth(.20, .07, np.abs(n(.034, 11) + .25 * n(.010, 12))) * smooth(.35, 1.0, n(.045, 13)) * patch; c = c * (1 - crack[..., None] * np.array([.42, .46, .50]))   # curved, broken cracks and shell marks (294, 295)
    stain = smooth(.9, 2.1, n(.50, 15) + .45 * n(.10, 17) + .15 * n(.02, 19))[..., None]; c = c * (1 - stain * np.array([.15, .19, .24]))                                    # a large stain on a few slabs
    if worn:
        mott = smooth(-.3, 1.9, n(.055, 30) + .6 * n(.016, 31))[..., None]; grey = smooth(.2, 1.7, n(.24, 32) + .45 * n(.05, 33))[..., None]; speck = smooth(2.0, 2.7, n(.011, 34) + .3 * n(.09, 35))[..., None]
        c = c * (1 - pink * np.array([.01, .07, .11])) * (1 - mott * np.array([.09, .19, .30])) * (1 - grey * np.array([.27, .24, .20])) * (1 - .55 * speck)
    z = .00022 * f + .00014 * g - .0003 * vein - .0011 * crack + .0004 * n(.12, 14) + worn * (.0007 * n(.030, 36) - .0012 * smooth(1.2, 2.2, n(.022, 37)))
    save(name + '_color', srgb(c), 84); save(name + '_normal', normal(z, LIOZ_TILE), 84); save(name + '_rough', orm(np.clip(.80 + .05 * mid + .05 * f + .08 * crack, .6, .95))[::2, ::2], 80)


def iron(name, slot, frame, size, seed):   # slot > 0 inside an opening, frame > 0 on the grating, both in metres
    px = slot.shape; e, f = noise(px, 40, seed), noise(px, 5, seed + 1); hole = smooth(-.001, .001, slot); fr = smooth(0, .003, frame); edge_ = smooth(-.005, -.001, slot) * (1 - hole)
    c = np.array([.058, .056, .054]) * ((1 + .20 * e + .14 * f + .5 * edge_) * (1 - hole * .93) * (.35 + .65 * fr))[..., None]   # opening edges are worn bright
    save(name + '_color', srgb(c), 88); save(name + '_normal', normal(-.010 * hole + .0002 * f - .003 * (1 - fr), size), 86); save(name + '_rough', orm(np.clip(.52 + .08 * e + .4 * hole, .3, .95), .10 * (1 - hole)), 85)


def uv(px, w, h): return np.meshgrid((np.arange(px) + .5) * w / px, (np.arange(px // 2) + .5) * h / (px // 2))


def grate(px=1024):
    """Iron drain of the west pavement, 0.60 m along (u) by 0.30 m: long slots along the drain, a rib with two holes (295)."""
    u, v = uv(px, .6, .3); p = (u % .3) - .15; row = np.abs((v - .05) % .034 - .017)
    slot = np.minimum(np.minimum(.0088 - np.abs(row - .017) * 1. , .108 - np.abs(p)), np.minimum(v - .036, .264 - v)); hole = .011 - np.minimum(np.hypot((u + .15) % .3 - .15, v - .105), np.hypot((u + .15) % .3 - .15, v - .195))
    iron('grate', np.maximum(slot, hole), np.minimum(np.minimum(v, .3 - v) - .010, np.minimum(u, .6 - u) - .004), (.6, .3), 71)


DRAIN_SIZE = (1.5, .5)


def drain(px=1024):
    """Grating in front of the fountain, 1.50 x 0.50 m: two rows of deep slots between thin cross bars, a small cover plate at one end (231)."""
    W, H = DRAIN_SIZE; u, v = uv(px, W, H); lo = v < .25; q = np.where(lo, v, v - .25); bar = .0142 - np.abs((u + np.where(lo, 0, .018)) % .040 - .020); slot = np.minimum(np.minimum(bar, .110 - np.abs(q - .125)), np.minimum(u - .022, W - .022 - u))
    plate = lo & (u > W - .17); slot = np.where(plate, -.01, slot); seam = np.where(lo, np.minimum(np.abs(u - W + .17), 1), 1)
    iron('drain', slot, np.minimum(np.minimum(np.minimum(v, H - v), np.minimum(u, W - u)) - .012, seam - .002), DRAIN_SIZE, 81)


CELLS = dict(gum=range(5), scuff=(5,), pits=(6, 7), drop=(12, 13), leaf=(14, 15))   # cells of the decal atlas, counted from the bottom left
EDGE = (1.2, .075, .030)                   # an edge joint strip: metres along, across, and where the slab arris lies in it


def decals(px=1024):
    """4 x 4 atlas, rows from the bottom: gum; gum, a tyre scuff for the kerb (187) and two clusters of pits (295); two strips of open joint for the edges of the slab strips (294) and two of soft dirt gathered along a joint or a wall (295); droppings and fallen leaves."""
    n = px // 4; out = np.zeros((px, px, 4), np.float32); y, x = np.mgrid[0:n, 0:n] / n * 2 - 1 + 1 / n; rng = np.random.default_rng(9)
    for k in list(range(8)) + list(range(12, 16)):
        r, a = np.hypot(x, y), np.arctan2(y, x); row, cx = divmod(k, 4); w = noise((n, n), n / 5, 90 + k); w2 = noise((n, n), n / 25, 120 + k)
        lob = sum(rng.normal(0, .10 / j) * np.cos(j * a + rng.uniform(0, 6)) for j in range(1, 6)); window = smooth(.98, .80, r)
        if k in CELLS['gum']: al = smooth(.05, -.05, r - .60 - lob + .02 * w2) * (.62 + .10 * w); c = np.array([.045, .043, .042]) * rng.uniform(.8, 1.9) * (1 + .15 * w2)[..., None]
        elif k in CELLS['scuff']: al = smooth(.3, 1.5, noise((n, n), (n / 30, n / 2.5), 400) + .5 * noise((n, n), (n / 70, n / 4), 401)) * smooth(1, .7, np.abs(x)) * smooth(1, .7, np.abs(y)) * .5; c = np.ones((n, n, 1)) * np.array([.035, .035, .037]); window = 1
        elif k in CELLS['pits']:           # a handful of dark elongated pits, close together and roughly aligned
            al = 0; t0 = rng.uniform(0, 3.1)
            for _ in range(11):
                px0, py0 = rng.normal(0, .30, 2); t = t0 + rng.normal(0, .35); u, v = (x - px0) * math.cos(t) + (y - py0) * math.sin(t), -(x - px0) * math.sin(t) + (y - py0) * math.cos(t)
                al = np.maximum(al, smooth(1.25, .75, np.hypot(u / rng.uniform(.03, .10), v / rng.uniform(.012, .028)) + .25 * w2))
            al = al * .85; c = np.ones((n, n, 1)) * np.array([.060, .052, .044])
        elif k in CELLS['drop']: al = np.clip(smooth(.04, -.04, r - .22 - lob - .10 * w) + smooth(1.7, 2.1, w2 + 1.1 - r * 1.2), 0, 1) * .75; c = np.array([.50, .50, .46]) * (1 + .1 * w2 - .3 * smooth(.12, 0, r))[..., None]
        else:                              # dry leaf: pointed oval with a midrib
            half = .30 * np.clip(1 - (x / .82) ** 2, 0, 1) ** .7 * (1 + .12 * np.sin(x * 9 + k)); bend = .08 * np.sin(x * 2.2 + k)
            al = smooth(.03, -.03, np.abs(y - bend) - half) * (np.abs(x) < .82); c = np.array([[.21, .13, .050], [.27, .20, .065]][k % 2]) * (1 + .18 * w + .10 * w2 - .35 * smooth(.035, 0, np.abs(y - bend)))[..., None]
        out[row * n:(row + 1) * n, cx * n:(cx + 1) * n] = np.dstack([srgb(c), np.clip(al, 0, 1) * window])
    h = n // 4; v = ((np.arange(h) + .5) / h * EDGE[1])[:, None]
    for i in range(2):                     # the joint lies on the paving side of the straight slab arris; it opens into pockets between the cut stones and closes where dirt fills it
        e = lambda wl, s: noise((4, px), (4, wl / EDGE[0] * px), 200 + 10 * i + s)[:1]
        wide = np.clip(.006 + .004 * e(.30, 1) + .009 * np.maximum(e(.07, 2), 0) ** 2, .002, .028); arris = EDGE[2] + .0010 * e(.5, 3) - .004 * smooth(1.7, 2.5, e(.05, 4))
        al = smooth(-.0012, .0012, v - arris) * smooth(.0012, -.0012, v - arris - wide) * np.clip(.78 + .25 * e(.12, 5), .2, 1)
        c = np.array([.105, .095, .082]) * (1 + .2 * noise((h, px), 3, 300 + i))[..., None]; out[2 * n + i * h:2 * n + (i + 1) * h] = np.dstack([srgb(c), al])
    for i in (2, 3):                       # dirt along a joint: densest on the line, fading out over 1 to 3 cm, gone in places
        e = lambda wl, s: noise((4, px), (4, wl / EDGE[0] * px), 200 + 10 * i + s)[:1]; f = noise((h, px), 9, 310 + i)
        al = np.exp(-(np.abs(v - EDGE[1] / 2) / (.010 * np.clip(1 + .5 * e(.2, 1), .4, 2))) ** 1.5) * np.clip(.24 + .20 * e(.45, 2) + .05 * f, 0, .6) * smooth(0, .010, v) * smooth(0, .010, EDGE[1] - v)
        c = np.array([.085, .075, .063]) * (1 + .12 * f)[..., None]; out[2 * n + i * h:2 * n + (i + 1) * h] = np.dstack([srgb(c), al])
    save('decals_color', out, 90)


ALL = ('wave', 'plain', 'lioz', 'kerb', 'grate', 'drain', 'decals')


def main(px=4096, what=ALL):
    if 'wave' in what: cobbles('wave', wave_seeds, px, 1, lime=(.592, .532, .441))   # sunlit white stones: blue/red 0.90 in the final picture (230, 231, 122)
    if 'plain' in what: cobbles('plain', plain_seeds, px, 2, 1.25, 1.1, .09)
    if 'lioz' in what: lioz(px // 2)
    if 'kerb' in what: lioz(px // 2, 6, 'kerb', True)
    if 'grate' in what: grate()
    if 'drain' in what: drain()
    if 'decals' in what: decals()


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    main(int(a[0]) if a else 4096, a[1:] or ALL)
