# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the ground: key-pattern pavement (3.0 m from the kerb to the wall x 2.4 m along the street) and the road (8.6 x 8.6 m: 7 m from kerb to kerb, then a column of repairs). uv run --with numpy --with pillow --with scipy python parts/aurea/paint.py"""
import sys, pathlib; sys.path.insert(0, 'tools'); import guard
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as blur; from scipy.spatial import cKDTree
TEX = pathlib.Path(__file__).resolve().parent / 'tex'; assert TEX.parent.name == 'aurea'; TEX.mkdir(exist_ok=True); N = 1024; R = np.random.default_rng(1755)
def save(n, c, h, k):
    if len(h) > N: h = h.reshape(N, 2, N, 2).mean((1, 3))          # relief of a big picture at half size
    Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(TEX / f'{n}_c.webp', quality=82, method=6); gy, gx = (np.roll(h, -1, a) - np.roll(h, 1, a) for a in (0, 1)); v = np.dstack([-gx * k, gy * k, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype('u1')).save(TEX / f'{n}_n.webp', quality=80, method=6)
W, L, S = 3.0, 2.4, .075                                  # stones of 7.5 cm
KEY = [(0, 0), (0, 6), (6, 6), (6, 2), (4, 2), (4, 4), (2, 4), (2, 0), (8, 0)]          # one period of the key: (along the street, across), cells of 0.3 x 0.2 m
def black(x, y):
    """Black stone at x metres from the kerb, y along the street. Photo: Rua do Ouro, Apr 2007: from the kerb pale, black stripe, pale stripe, black stripe, pale, key 1.4 m wide, pale to the wall."""
    b = (abs(x - .38) < .11) | (abs(x - .86) < .11); u, v = (y / .3) % 8, (x - 1.22) / .2
    for (a, c), (d, e) in zip(KEY, KEY[1:]):
        for s in (-8, 0, 8): b |= (u - s >= min(a, d)) & (u - s < max(a, d) + 1) & (v >= min(c, e)) & (v < max(c, e) + 1)
    return b
def paving():
    nx, ny = round(W / S), round(L / S); gx, gy = np.meshgrid(np.arange(nx), np.arange(ny)); P = np.c_[((gx + .5 + R.normal(0, .10, gx.shape)) * S).ravel(), ((gy + .5 + .25 * (gx % 2) + R.normal(0, .10, gx.shape)) * S).ravel() % L]; own = black(P[:, 0], P[:, 1]); tone = R.normal(0, 1, len(P)); warm = R.normal(0, 1, len(P))
    Q = np.concatenate([P + (0, d) for d in (-L, 0, L)]); T = cKDTree(Q); X, Y = np.meshgrid((np.arange(N) + .5) / N * W, L - (np.arange(N) + .5) / N * L); d, i = T.query(np.c_[X.ravel(), Y.ravel()], k=2); i = (i[:, 0] % len(P)).reshape(N, N); e = (d[:, 1] - d[:, 0]).reshape(N, N)
    j = np.clip((e - .006) / .012, 0, 1); b = own[i][..., None]; c = np.where(b, (.20, .205, .215), (.80, .775, .72)) * (1 + (.13 * b + .075 * ~b) * tone[i][..., None]); c = c + warm[i][..., None] * np.array((.012, .003, -.012)) * ~b; g = blur(R.normal(0, 1, (N, N)), 1.2); g /= g.std(); c = c * (1 + .035 * g[..., None]); q = blur(R.normal(0, 1, (N, N)), 70, mode='wrap'); c = c * (1 + .06 * (q / q.std())[..., None]); joint = np.array((.36, .33, .29)); c = joint + (c - joint) * j[..., None]
    save('calcada', c, blur(j * .9 + .05 * g, .8), 2.2)
PIC, ROAD = 8.6, 7.0                                      # metres of the road's picture; the road takes the first 7 m, wheel tracks and gutters included
CELLS = dict(big=(7.13, .10, 1.4, 3.2), square=(7.13, 3.45, 1.4, 1.4), new=(7.13, 5.0, .66, 3.2), old=(7.87, 5.0, .66, 3.2))          # repairs: left, low, width, length in metres; ground.py cuts them into the road
def asphalt():
    """Two lanes with polished tracks and an oily middle, dust and black dirt towards the kerbs, the joint of the two passes; along the street it repeats, so nothing in it may stand out. Photo: Rua do Ouro, May 2017 (02)."""
    n = 2 * N; f = lambda s, r=1.: (lambda q: q / q.std())(blur(R.normal(0, 1, (n, n)).astype('f4'), (s * r, s), mode='wrap')); X, Y = np.meshgrid((np.arange(n, dtype='f4') + .5) / n * PIC, PIC - (np.arange(n, dtype='f4') + .5) / n * PIC)
    a, b, c, d, long = f(.8), f(2.), f(40), f(120), f(9, 14); grain = .035 * a + .018 * b + .10 * (a > 2.3); hump = lambda x, m, w: np.exp(-((x - m) / w) ** 2); x = X + .05 * np.sin(2 * np.pi * Y / PIC) + .02 * long
    track = np.clip(sum(hump(x, m, .27) for m in (1.0, 2.5, 4.5, 6.0)), 0, 1); oil = hump(x, 1.75, .30) + hump(x, 5.25, .30)
    v = .30 + grain * (1 - .45 * track) + .008 * c + .010 * d + track * (.032 + .004 * long) - oil * (.032 + .006 * c); v -= .13 * hump(X, 3.63 + .012 * f(50, 1.), .010)
    col = np.dstack([v, v * .995, v * .98]); k = np.minimum(X, ROAD - X) - .05; dust = np.clip(np.exp(-np.clip(k - .12, 0, 9) / .30) * (.55 + .30 * c + .15 * long), 0, 1) * .7; dirt = np.clip(np.exp(-np.clip(k, 0, 9) / .15) * (.95 + .25 * c + .15 * b), 0, 1) * .8
    for w, t in ((dust, (.40, .375, .33)), (dirt, (.17, .155, .135))): col += w[..., None] * (np.array(t) + (.6 * grain)[..., None] - col)
    h = (a * .5 + b * .5) * (1 - .5 * track) * (1 - .5 * dirt)
    for (x0, y0, w, l), base in zip(CELLS.values(), (.225, .245, .205, .345)):
        q = np.minimum(np.minimum(X - x0, x0 + w - X), np.minimum(Y - y0, y0 + l - Y)); i = q > -.05; seam = np.clip((.035 + .008 * b[i] + .006 * c[i] - q[i]) / .006, 0, 1); t = base + .8 * grain[i] + .012 * c[i] + .010 * d[i]; t += seam * (.13 + .02 * a[i] - t); col[i] = t[:, None] * np.array((1, .995, .985)); h[i] = h[i] * (1 - .8 * seam) + seam          # 5 cm more than the cell, so that no mip level mixes in the road
    save('asphalt', col, h, .24)
if __name__ == '__main__':
    x = (np.arange(8) + .5) * .3; assert black(np.full(8, 1.3), x).sum() == 7 and not black(np.array([1.1, 2.8]), np.array([.1, .1])).any(); paving(); asphalt(); print({p.name: p.stat().st_size for p in TEX.iterdir()})
