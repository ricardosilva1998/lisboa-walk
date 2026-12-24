# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The worn band of beasts, scrolls and a winged head round the door (photos 36, 170) as a height map, numpy only.
uv run -q --with numpy --with pillow python parts/torre_belem/carving.py <picture.png>   draws it, lit from the upper left."""
import math, sys
import numpy as np
T = math.tau
def blur(h, n):
    for _ in range(n):
        for ax in (0, 1): p = np.concatenate([h.take([0], ax), h, h.take([-1], ax)], ax); m = p.shape[ax]; h = (p.take(range(m - 2), ax) + 2 * h + p.take(range(2, m), ax)) / 4
    return h
def band(panels, W, step=1.5 / 1024, seed=170):
    """panels: [(kind, length)...] along the band, kind 'beast' or 'wings'. Returns (places along, places across, heights in metres)."""
    g = np.random.default_rng(seed); total = sum(l for _, l in panels); s, b = np.linspace(0, total, round(total / step) + 1), np.linspace(-W / 2, W / 2, round(W / step) + 1); S_, B_ = np.meshgrid(s, b, indexing='ij'); H = np.zeros_like(S_)
    def stroke(p, r0, r1, k=1.):
        """Round bar along points, thick r0 at its start and r1 at its end."""
        nonlocal H
        p = np.asarray(p, float); n = len(p) - 1; R = max(r0, r1) + step; win = tuple(slice(max(0, int((lo - R - o) / step)), max(0, int((hi + R - o) / step) + 2)) for lo, hi, o in ((p[:, 0].min(), p[:, 0].max(), 0.), (p[:, 1].min(), p[:, 1].max(), -W / 2))); S, B = S_[win], B_[win]; best = np.zeros_like(S)
        for i in range(n):
            a, d = p[i], p[i + 1] - p[i]; t = np.clip(((S - a[0]) * d[0] + (B - a[1]) * d[1]) / (d @ d + 1e-12), 0, 1); r = r0 + (r1 - r0) * (i + t) / n; q = (S - a[0] - t * d[0]) ** 2 + (B - a[1] - t * d[1]) ** 2; best = np.maximum(best, np.sqrt(np.clip(r * r - q, 0, None)) * k + .010 * (q < r * r))
        H[win] = np.maximum(H[win], best)
    def pit(x, y, r, d): nonlocal H; H = H - d * np.exp(-((S_ - x) ** 2 + (B_ - y) ** 2) / r ** 2)
    def curl(x, y, R, a, way, r0, r1, turns=1.35): stroke([(x + R * (1 - .72 * t) * math.cos(a + way * turns * T * t), y + R * (1 - .72 * t) * math.sin(a + way * turns * T * t)) for t in np.linspace(0, 1, 20)], r0, r1)
    x0 = 0.; inside = np.zeros_like(H, bool); u = W / .30
    for i, (kind, l) in enumerate(panels):
        c = x0 + l / 2; f = 1 if c < total / 2 else -1; e = -1 if i % 3 == 1 else 1; q = l / .46; j = lambda: g.uniform(-.018, .018); P = lambda x, y: (c + f * x * q, e * y * u); mine = (S_ > x0 + .006) & (S_ < x0 + l - .006)
        if kind == 'wings':
            for w in (-1, 1):
                for k in range(5): stroke([(c + w * .055, .045 - .020 * k), (c + w * (.12 + .008 * k), .085 - .036 * k), (c + w * (.215 - .012 * k), .070 - .048 * k)], .026, .016, 1.2)
            stroke([(c, .035), (c, -.030)], .078, .060, .70); [stroke([(c + .078 * math.cos(a), .045 + .068 * math.sin(a))] * 2, .026, .026, 1.9) for a in np.linspace(-.25, math.pi + .25, 9)]; stroke([(c, .035), (c, .0)], .013, .018, 4.6); stroke([(c - .04, .040), (c + .04, .040)], .012, .012, 5.3); [stroke([(c + w * .036, -.012)] * 2, .022, .022, 2.6) for w in (-1, 1)]; [pit(c + w * .028, .022, .011, .034) for w in (-1, 1)]; stroke([(c - .018, -.034), (c + .018, -.034)], .010, .010, 5.2); pit(c, -.0445, .010, .012)
        elif kind == 'vase':                                           # bowl with two big rolled leaves
            stroke([(c - .09, 0), (c - .02, 0)], .050, .030, 1.3); stroke([(c - .02, 0), (c + .16, 0)], .016, .034, 1.5); [stroke([(c - .11 + .02 * k, -.07 + .02 * k), (c - .11 + .02 * k, .07 - .02 * k)], .012, .012, 2.4) for k in range(3)]
            for w in (-1, 1): stroke([(c - .02, w * .02), (c + .03, w * .075), (c + .10, w * .10)], .018, .026, 1.6); curl(c + .135, w * .070, .052, w * 1.6, -w, .026, .014, 1.2); curl(c - .15, w * .085, .046, w * 2.6, w, .022, .013, 1.1); stroke([(c + .05, w * .02), (c + .10, w * .045)], .018, .010, 1.5)
        else:
            stroke([P(-.125, .06), P(-.09, .015 + j()), P(-.03, -.030 + j()), P(.035, -.035), P(.09, -.005), P(.115, .03)], .044, .030, 1.35); curl(*P(.130, .062), .052, -1.8 if f * e > 0 else 1.8 + (math.pi if f < 0 else 0), f * e, .024, .012)      # body and rolled tail
            stroke([P(-.140, .080), P(-.150, .070)], .046, .040, 1.45); stroke([P(-.165, .055), P(-.205, .022)], .030, .020, 1.5); [stroke([P(-.135 + .03 * w, .105), P(-.115 + .04 * w, .138)], .016, .009, 2.) for w in (0, 1)]; pit(*P(-.160, .078), .010, .022)      # head, snout, ears, eye
            stroke([P(-.085, -.015), P(-.135, -.060 + j()), P(-.165, -.115), P(-.205, -.120)], .026, .016, 1.4); stroke([P(-.045, -.045), P(-.065, -.100), P(-.105, -.125)], .024, .014, 1.4); stroke([P(.045, -.045), P(.085, -.085 + j()), P(.060, -.125), P(.115, -.130)], .030, .015, 1.4)      # legs
            [stroke([P(-.055 + .028 * k, .005), P(-.045 + .034 * k, .065), P(-.070 + .040 * k, .128 - .008 * k)], .019, .013, 1.5) for k in range(4)]      # wing
        inside |= mine; H *= np.where((S_ >= x0) & (S_ <= x0 + l) & ~mine, .25, 1.); x0 += l
    K = 4
    for _ in range(900):                                               # what is still empty gets a little scroll, bud or leaf: almost no bare ground is left
        free = (H[::K, ::K] < .008) & (np.abs(B_[::K, ::K]) < W / 2 - .006) & inside[::K, ::K]; d = np.where(free, 1., 0.); n = 0; dist = np.zeros_like(d)
        while d.any() and n < 16: dist += d; m = np.pad(d, 1); d = np.minimum.reduce([m[1:-1, 1:-1], m[:-2, 1:-1], m[2:, 1:-1], m[1:-1, :-2], m[1:-1, 2:]]); n += 1
        k = np.unravel_index(dist.argmax(), dist.shape); r = dist[k] * step * K
        if r < .015: break
        x, y = s[k[0] * K], b[k[1] * K]; r = min(r, .055)
        if g.random() < .6: curl(x, y, r * .85, g.uniform(0, T), g.choice((-1, 1)), r * .38, r * .24, 1.1)
        else: a = g.uniform(0, T); [stroke([(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a + w), y + r * math.sin(a + w))], r * .30, r * .42) for w in (-.6, 0., .6)]
    def noise(n): k = 2 ** n; q = g.normal(0, 1, (H.shape[0] // k + 2, H.shape[1] // k + 2)); q = blur(np.kron(q, np.ones((k, k)))[:H.shape[0], :H.shape[1]], k); return q / q.std()
    wear, mid, fine = noise(6), noise(3), noise(1); H = blur(.10 * np.tanh(H / .10), 3) * (1 + .14 * wear) + .0006 * fine + .0014 * mid + .002 * wear; H -= .005 * np.clip(mid + .4 * fine - 1.5, 0, 1); return s, b, np.maximum(H, 0)
ROWS, PXM = 4, 1024 / 1.5                                                                  # the picture: 4 rows of 1.5 m, 256 pixels each
def sheet(H, pad=8):
    """The band cut into ROWS and laid under each other in a square of 1024."""
    A = np.zeros((1024, 1024)); w = H.shape[1]
    for r in range(ROWS): p = H[r * 1024:(r + 1) * 1024].T; p = np.pad(p, ((pad, 256 - pad - w), (0, 1024 - p.shape[1])), 'edge'); A[r * 256:(r + 1) * 256] = p
    return A
DOOR = [('vase', .42), ('beast', .43), ('vase', .45), ('beast', .47), ('beast', .47), ('beast', .47)] + [('wings', .51)] + [('beast', .47), ('beast', .47), ('beast', .47), ('vase', .45), ('beast', .43), ('vase', .42)]
if __name__ == '__main__':
    from PIL import Image
    s, b, H = band(DOOR, .29); h = blur(H, 1); gx, gy = np.gradient(h, s[1], b[1] - b[0]); n = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); I = np.clip((-.6 * gx - .6 * gy + .6) * n, 0, 1) * .8 + .25 * H / .08; I = I.T[::-1]; w = I.shape[1] // 3
    print(H.shape, 'bare', round(float((H < .008).mean()), 3)); Image.fromarray((np.clip(np.vstack([I[:, i * w:(i + 1) * w] for i in range(3)]), 0, 1) * 255).astype(np.uint8)).save(sys.argv[1])
