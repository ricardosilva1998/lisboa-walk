# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sett layout and textures (numpy only). The tile is 7.5 x 3.75 m: 36 rows of stones laid one by one.
Row joints 0, 9, 18, 27, 30, 33 and 36 are dead straight, so build.py can cut the tile into strips there
and give each strip its own sideways shift: that is what hides the repeat."""
import numpy as np
W, H, PX = 4096, 2048, .00183
TW, TH, ROWS = W * PX, H * PX, 36
P = TH / ROWS
LUM = .30         # sett face brightness (linear); times build.py's BASE (.84) this is the .22 to .25 the whole tile must average
SEAMS = {0, 9, 18, 27, 30, 33, 36}


def noise(shape, wl, rng, px=PX):
    """Periodic noise with features about wl metres wide, mean 0, std 1."""
    f2 = np.fft.fftfreq(shape[0], px)[:, None] ** 2 + np.fft.rfftfreq(shape[1], px)[None] ** 2
    k = np.sqrt(f2) * wl
    n = np.fft.irfft2(np.fft.rfft2(rng.standard_normal(shape, dtype=np.float32)) * (k * np.exp(-k * k)), shape).astype(np.float32)
    return (n - n.mean()) / n.std()


def layout(seed=7):
    """Row joint curves yk[k, i] (metres at each pixel column) and, per row, joint centres, tilts and half widths."""
    r = np.random.default_rng(seed); x = np.arange(W) * PX
    yk = np.zeros((ROWS + 1, W))
    for k in range(ROWS + 1):
        yk[k] = k * P
        if k not in SEAMS:
            yk[k] += np.clip(r.normal(0, .008), -.014, .014)        # rows are not all the same height
            for m in range(1, 34): yk[k] += r.normal(0, .0036 / m ** .7) * np.sin(2 * np.pi * m * x / TW + r.uniform(0, 6.3))
    rows, prev = [], np.zeros(0)
    for k in range(ROWS):
        best = (-1, None)
        for _ in range(60):     # masons break the joints: keep the draw that lines up least with the row before
            w = r.choice([1, 1.3, 1.65], 110, p=[.56, .38, .06]) * r.uniform(.088, .112, 110)       # mixed lengths, square to about 1:1.8
            w = w[:np.searchsorted(np.cumsum(w), TW) + 1]; c = np.sort((np.cumsum(w) / w.sum() * TW + r.uniform(0, TW)) % TW)
            s = 1 if not len(prev) else np.minimum(np.abs((c[:, None] - prev + TW / 2) % TW - TW / 2).min(1), .04).mean()
            if s > best[0]: best = (s, c)
        c = best[1]
        if len(prev):                   # push a joint that still sits on one of the row below 2.5 cm aside, unless that leaves a sliver
            dd = (c[:, None] - prev + TW / 2) % TW - TW / 2; dd = dd[np.arange(len(c)), np.abs(dd).argmin(1)]; cn = c + np.where(dd < 0, -1, 1) * np.maximum(.025 - np.abs(dd), 0)
            thin = np.diff(np.concatenate([cn, [cn[0] + TW]])) < .078; back = thin | np.roll(thin, 1); cn[back] = c[back]; c = np.sort(cn % TW)
        prev = c; n = len(prev)
        rows.append((prev, r.normal(0, .0095, n), r.uniform(.0014, .0041, n) * r.choice([1, 1, 1, 1.8], n)))
    return yk, rows


def shade(d, sid, n, x, y, white, rng, px, lvl=None):
    """Colour, height, roughness from the distance to the stone edge (d, metres, <0 in the joint) and the stone id."""
    sh = d.shape; pick = lambda a: a[sid].astype(np.float32)
    big, mid, fine = noise(sh, .05, rng, px), noise(sh, .016, rng, px), noise(sh, max(.0045, 2.2 * px), rng, px)
    grit = rng.standard_normal(sh, dtype=np.float32)
    top = np.clip(d / pick(rng.uniform(.018, .030, n)), 0, 1); dome = np.sqrt(1 - (1 - top) ** 2)
    pits = np.clip(noise(sh, .008, rng, px) - 1.7, 0, 1.5) * (d > .003)
    chips = np.clip(mid + .5 * fine - .8, 0, 1.6) * np.clip(1 - d / .012, 0, 1) * (d > 0)     # broken arrises
    h = .010 * dome + pick(rng.normal(0, .002, n)) + pick(rng.normal(0, .04, n)) * x + pick(rng.normal(0, .04, n)) * y
    h += (.00024 * big + .00011 * mid + .00020 * fine) * dome - .0006 * pits - .0021 * chips      # worn flat, with grain, a few hollows and broken edges
    joint = np.clip(-d / .0015, 0, 1)
    h = h * (1 - joint) + joint * (-.002 + .0011 * mid + .0006 * fine)
    if white:
        lum = .84 * np.exp(rng.normal(0, .08, n)) * np.where(rng.random(n) < .07, .66, 1); warm = rng.normal(.05, .025, n); tex = 1 + .07 * big + .07 * mid + .06 * fine + .03 * grit
        col = np.stack([pick(lum * (1.03 + warm)), pick(lum * .98), pick(lum * (.89 - 1.4 * warm))], -1) * tex[..., None]
        grime = np.clip(.07 + .20 * big + .18 * mid - .35 * (top - .5), 0, .7)[..., None]
        col = col * (1 - grime) + grime * np.array([.24, .215, .18])
    else:
        kind = rng.random(n); brown = rng.random(n) < .10; warm = rng.normal(-.058, .012, n) + .10 * brown      # finished texture blue/red about 1.09: sunny road red/blue 1.03, as photo 1193; cooler than this and shade turns navy
        lum = LUM * np.exp(rng.normal(0, .12, n)) * np.where(kind > .91, 1.20, 1) * np.where(kind < .08, .80, 1)       # as in sunny photos: some clearly darker, some lighter
        tex = 1 + .05 * big + .06 * mid + .14 * fine + .14 * grit      # speckle, not blotches that read as dents
        col = np.stack([pick(lum * (1 + warm)), pick(lum), pick(lum * (1 - warm))], -1) * tex[..., None]
        col *= (1 + .10 * np.clip(1 - np.abs(d - .010) / .009, 0, 1) * np.clip(.7 + .9 * mid, 0, 2))[..., None]       # arrises rubbed pale
        col *= (1 + pick(rng.normal(0, .6, n)) * x + pick(rng.normal(0, .6, n)) * y)[..., None]      # no face is one flat tone
        col *= (.70 + .30 * dome)[..., None]                       # the sides of a domed stone see less sky
    col *= (1 - .45 * np.clip(pits, 0, 1))[..., None] * (1 - .12 * chips[..., None])
    sand = np.clip(.40 + .65 * noise(sh, .22, rng, px) + .35 * mid, 0, 1)[..., None]     # joints: dark gaps here, filled with pale sand there
    jc = (np.array([.025, .024, .022]) * (1 - sand) + np.array([.106, .101, .093]) * sand) * (1 + .25 * fine + .2 * grit)[..., None]
    ao = np.clip(.50 + .50 * np.clip(d / .010, 0, 1) ** .7, 0, 1)[..., None]
    j = joint[..., None]; col = np.clip(col * ao * (1 - j) + jc * j, .008, .8)
    rough = np.clip((.94 if not white else .88) + pick(rng.normal(0, .02, n)) + .02 * fine + .06 * (1 - top), .7, .98) * (1 - joint) + .95 * joint
    if lvl is not None:                 # silt in the gutter rows: fills the joints and climbs the stones next to the kerb
        lv = lvl + .0006 * mid + .0003 * fine; cov = np.clip((lv - h) / .0015, 0, 1); stain = np.clip((lv + .0045) / .009, 0, 1) * (lvl > -.5)        # wet dirt darkens the stones it has not buried
        dirt = np.array([.058, .054, .048]) * (1 + .22 * mid + .2 * fine + .15 * grit)[..., None]
        col = col * (1 - .5 * stain[..., None]) * (1 - cov[..., None]) + dirt * cov[..., None]; h = np.maximum(h, lv); rough = rough * (1 - cov) + .94 * cov
    return col.astype(np.float32), h.astype(np.float32), rough.astype(np.float32)


def normal(h, px):
    n = np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1)) / (2 * px), (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * px), np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def box(dx, dy, R):
    """Distance inside a box with rounded corners, from the distances to the nearest upright and flat side."""
    q = np.hypot(np.maximum(R - dx, 0), np.maximum(R - dy, 0))
    return np.where((dx < R) & (dy < R), R - q, np.minimum(dx, dy))


def road_tile(seed=11):
    rng = np.random.default_rng(seed); yk, rows = layout()
    X, Y = np.meshgrid((np.arange(W) + .5) * PX, (np.arange(H) + .5) * PX); X, Y = X.astype(np.float32), Y.astype(np.float32)
    s = np.array(sorted(SEAMS)) * P; keep = np.clip(np.abs(Y[:, :1] - s).min(1) / .014, 0, 1)[:, None]   # edges stay rough, seams stay straight
    x = X + .0016 * noise((H, W), .03, rng) + .0005 * noise((H, W), .012, rng)
    y = Y + keep * (.0016 * noise((H, W), .03, rng) + .0005 * noise((H, W), .012, rng))
    y = np.clip(y, 0, TH - 1e-5)
    k = np.clip((y / P).astype(int), 0, ROWS - 1); col = np.broadcast_to(np.arange(W), k.shape)
    k = np.where(y < yk[k, col], k - 1, np.where(y >= yk[np.minimum(k + 1, ROWS), col], k + 1, k)); k = np.clip(k, 0, ROWS - 1)
    d, sid, lx, ly = (np.zeros((H, W), t) for t in (np.float32, int, np.float32, np.float32)); base = 0
    hw = rng.uniform(.0032, .0062, ROWS + 1)
    for r, (c, tilt, jw) in enumerate(rows):
        m = np.nonzero(k == r); xx, yy = x[m] % TW, y[m]; b, t = yk[r, m[1]], yk[r + 1, m[1]]; f = (yy - b) / (t - b) - .5
        n = len(c); cc = np.concatenate([c - TW, c, c + TW]); tt, ww = np.tile(tilt, 3), np.tile(jw, 3)
        i = np.searchsorted(cc, xx)                                  # joint i-1 is left, i is right
        i = np.where(xx > cc[i] + tt[i] * f, i + 1, i); i = np.where(xx < cc[i - 1] + tt[i - 1] * f, i - 1, i)
        L, Rr = cc[i - 1] + tt[i - 1] * f, cc[i] + tt[i] * f
        R = np.tile(rng.uniform(.007, .019, n), 3)[i]
        lo, hi = (np.tile(np.clip(rng.normal(0, .0026, n), -.0018, .006), 3)[i] for _ in range(2))     # each stone sits a bit high or low in its row
        d[m] = box(np.minimum(xx - L - ww[i - 1], Rr - xx - ww[i]), np.minimum(yy - b - hw[r] - lo, t - yy - hw[r + 1] - hi), R)
        sid[m] = base + i % n; lx[m] = xx - (L + Rr) / 2; ly[m] = yy - (b + t) / 2; base += n
    g = (Y - 27 * P) / (3 * P)          # rows 27 to 29 are the gutter: 0 at its outer joint, 1 at the kerb
    lvl = np.where((g > 0) & (g < 1), -.0035 + (.004 + .013 * np.clip(g, 0, 1) ** 1.3) * np.clip(.8 + .55 * noise((H, W), .45, rng), .15, 1.6) + .002 * np.clip(noise((H, W), .12, rng), -1, 2), -1)
    col, h, ro = shade(d, sid, base, lx, ly, False, rng, PX, lvl.astype(np.float32))
    heap = noise((H, W), .9, rng); r0, r1 = int(27 * P / PX), int(30 * P / PX); n = 0        # leaflets, butts and grit painted into the gutter: in heaps, thicker at the kerb
    pal = np.array([[.36, .27, .08], [.28, .20, .09], [.13, .09, .05], [.17, .17, .07], [.36, .27, .08], [.50, .45, .36]], np.float32)
    while n < 2600:
        py, px = r0 + int((r1 - r0) * rng.random() ** .45), int(rng.integers(W)); L, Wd, a = rng.uniform(.012, .030), rng.uniform(.005, .010), rng.uniform(0, np.pi); r = int(L / 2 / PX) + 2
        if py - r < r0 or py + r >= r1 or heap[py, px] < rng.normal(.2, .6): continue
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1] * PX; u, v = xx * np.cos(a) + yy * np.sin(a), yy * np.cos(a) - xx * np.sin(a)
        m = np.clip(2 - 2 * ((2 * u / L) ** 2 + (2 * v / Wd) ** 2), 0, 1).astype(np.float32); ii = np.ix_(np.arange(py - r, py + r + 1), np.arange(px - r, px + r + 1) % W)
        col[ii] = col[ii] * (1 - m[..., None]) + pal[rng.integers(len(pal))] * rng.uniform(.55, 1.15) * m[..., None]; h[ii] += .0008 * m; ro[ii] = ro[ii] * (1 - m) + .8 * m; n += 1
    return col, h, ro


def white_cells(seed=5, N=8, S=128, px=.00095):
    """Atlas of N x N single limestone setts, half a joint around each: the inlaid road markings."""
    rng = np.random.default_rng(seed); sh = (N * S, N * S); w = S * px
    X, Y = np.meshgrid((np.arange(N * S) + .5) * px, (np.arange(N * S) + .5) * px); sid = (Y // w).astype(int) * N + (X // w).astype(int)
    x = X % w + np.clip(.0012 * noise(sh, .03, rng, px) + .0008 * noise(sh, .01, rng, px), -.004, .004); y = Y % w + np.clip(.0012 * noise(sh, .03, rng, px) + .0008 * noise(sh, .01, rng, px), -.004, .004)
    q = lambda s: rng.normal(0, s, N * N)[sid]; j = lambda: rng.uniform(.0035, .0055, N * N)[sid]; fx, fy = x / w - .5, y / w - .5
    d = box(np.minimum(x - j() - np.abs(q(.002)) - np.abs(q(.007) * fy), w - x - j() - np.abs(q(.002)) - np.abs(q(.007) * fy)),
            np.minimum(y - j() - np.abs(q(.007) * fx), w - y - j() - np.abs(q(.007) * fx)), rng.uniform(.008, .022, N * N)[sid])
    return shade(d.astype(np.float32), sid, N * N, x - w / 2, y - w / 2, True, rng, px)


def grain(kind, seed, S=512, px=.001):
    """Small seamless tiles for cast iron and the mortar collars."""
    rng = np.random.default_rng(seed); n = [noise((S, S), w, rng, px) for w in (.12, .03, .008, .003)]
    if kind == 'iron':
        rust = np.clip(.04 + .12 * n[0] + .2 * n[1], 0, 1)[..., None]
        col = np.array([.115, .110, .105]) * (1 - rust) + np.array([.135, .112, .095]) * rust; h = .0002 * n[2] + .0001 * n[3]; ro = .55 + .1 * n[1] + .15 * rust[..., 0]
    else: col = np.array([.17, .160, .145]) * np.ones((S, S, 1)); h = .0011 * n[1] + .0009 * n[2] + .0005 * n[3]; ro = .9 + .03 * n[1]
    return np.clip(col * (1 + .12 * n[1] + .12 * n[2] + .1 * n[3])[..., None], .01, .8), h, np.clip(ro, .35, 1)


def srgb(c): return np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)
