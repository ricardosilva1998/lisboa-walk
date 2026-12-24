# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Flat carved plaster as small repeating pictures, drawn from lines and leaves (heights first, then colour, hollows and light from above): Moorish courtyard of the Casa do Alentejo, looked at on photos 384 and 387, nothing copied from them. The letter-like band is ornament, no text.
    uv run -q --with numpy --with pillow python parts/carved/relief.py       -> data/relief/*.webp and shots/08-relief.jpg; relief.js lays them on"""
import math, pathlib
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'data/relief'


class Sheet:
    """Height picture w x h units, px points to the unit, that repeats in both directions. Height 0 is the ground, 1 the face."""
    def __init__(s, w, h, px): s.w, s.h, s.px = w, h, px; s.W, s.H = round(w * px), round(h * px); s.z = np.zeros((s.H, s.W))
    def stroke(s, pts, w0, w1=None, high=1., flat=.45):
        """Raised line through pts, half width w0 at its start, w1 at its end; flat: share of the width that is level."""
        p = np.asarray(pts, float); n = len(p) - 1; w1 = w0 if w1 is None else w1; r = np.linspace(w0, w1, n + 1)
        for a, b, ra, rb in zip(p, p[1:], r, r[1:]):
            m = max(ra, rb) * 1.05 + 2 / s.px; x0, x1 = (np.array([min(a[0], b[0]) - m, max(a[0], b[0]) + m]) * s.px).round().astype(int); y0, y1 = (np.array([min(a[1], b[1]) - m, max(a[1], b[1]) + m]) * s.px).round().astype(int); i, j = np.arange(y0, y1 + 1), np.arange(x0, x1 + 1)
            X, Y = np.meshgrid((j + .5) / s.px, (i + .5) / s.px); d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / max(d @ d, 1e-12), 0, 1); q = 1 - np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]) / np.maximum(ra + (rb - ra) * t, 1e-6); v = high * np.sqrt(np.clip(q / (1 - flat), 0, 1)); I = np.ix_(i % s.H, j % s.W); s.z[I] = np.maximum(s.z[I], v)
        return s
    def leaf(s, x, y, a, l, wide=.32, high=.85, bend=0.):
        """Leaf from (x, y) in direction a (degrees), l long, with a hollow rib."""
        t = np.linspace(0, 1, 7); g = np.radians(a + bend * t); c = np.c_[x + l * t * np.cos(g), y + l * t * np.sin(g)]; w = l * wide * np.sin(math.pi * np.clip(.12 + .85 * t, 0, 1)) ** .8
        for k in range(6): s.stroke(c[k:k + 2], w[k], w[k + 1], high, .15)
        keep = s.z.copy(); s.stroke(c[1:-1], l * .035, high=3.); s.z = np.where(s.z > 1.2, np.minimum(keep, high * .45), s.z); return s
    def ring(s, x, y, r, w, high=1., n=24): a = np.linspace(0, math.tau, n + 1); return s.stroke(np.c_[x + r * np.cos(a), y + r * np.sin(a)], w, high=high)
    def curl(s, x, y, r, a, turns, w, high=1.):
        """Tendril that winds up round (x, y) from radius r at direction a; turns < 0: the other way."""
        n = max(8, int(abs(turns) * 18)); t = np.linspace(0, 1, n + 1); g = np.radians(a) + t * turns * math.tau; q = r * (1 - .82 * t); return s.stroke(np.c_[x + q * np.cos(g), y + q * np.sin(g)], w, w * .8, high)
    def picture(s, low, face, depth=.07, grain=.05, seed=1):
        """depth: height of the relief in units. Hollows darker, light from the glass roof above, a little wear."""
        def blur(z, r):
            k = np.exp(-np.arange(-3 * r, 3 * r + 1) ** 2 / 2 / r ** 2); k /= k.sum()
            for ax in (0, 1): z = sum(np.roll(z, i, ax) * v for i, v in zip(range(-3 * r, 3 * r + 1), k))
            return z
        r = max(2, round(s.px * .02)); z = blur(s.z, 1); g = np.random.default_rng(seed); n = sum(blur(g.standard_normal(z.shape), q) * q for q in (1, 3, 9)); dy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / 2 * s.px * depth; dx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / 2 * s.px * depth          # rows run upwards, so a side that looks up falls with y
        light = (1 - .75 * dy) / np.sqrt(1 + dx * dx + dy * dy); hollow = 1 - .42 * np.clip(blur(z, r * 2) - z, 0, 1) - .30 * (1 - np.clip(z / .5, 0, 1)); col = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2; k = np.clip(z / .55, 0, 1)[..., None]; k = k * k * (3 - 2 * k)
        c = (col(low) * (1 - k) + col(face) * k) * (np.clip(light, .25, 1.7) * hollow * (1 + grain * n))[..., None]; return Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255).round().astype('uint8')[::-1])
def curve(p, n=6):
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = (np.arange(n) / n)[:, None]; return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])


def stars():
    """Eight-pointed stars that touch, pointed crosses between them, leaves in every field (wall round the arches)."""
    s = Sheet(1, 1, 512); R, r = .5, .3827; r = .5 * math.cos(math.radians(45)) / math.cos(math.radians(22.5)); a = np.radians(np.arange(17) * 22.5); q = np.where(np.arange(17) % 2, r, R); P = np.c_[.5 + q * np.cos(a), .5 + q * np.sin(a)]; s.stroke(P, .034, flat=.6)
    s.stroke(np.c_[.5 + .56 * (P[:, 0] - .5), .5 + .56 * (P[:, 1] - .5)], .019, high=.9)
    for i in range(8):
        g = math.radians(45 * i); s.leaf(.5 + .045 * math.cos(g), .5 + .045 * math.sin(g), 45 * i, .15, .26); g2 = math.radians(45 * i + 22.5); s.leaf(.5 + .245 * math.cos(g2), .5 + .245 * math.sin(g2), 45 * i + 22.5, .11, .34, .7); s.leaf(.5 + .33 * math.cos(g), .5 + .33 * math.sin(g), 45 * i, .11, .28, .7)
    s.ring(.5, .5, .035, .014); s.stroke([(.5, .5), (.5001, .5)], .02)
    for i in range(4):          # the cross, middle at the corner of the tile
        s.leaf(.05 * math.cos(math.pi / 2 * i), .05 * math.sin(math.pi / 2 * i), 90 * i, .20, .20); g = math.radians(45 + 90 * i); s.stroke([(.03 * math.cos(g), .03 * math.sin(g)), (.13 * math.cos(g), .13 * math.sin(g))], .010); [s.curl(.105 * math.cos(g) + e * .045 * math.sin(g), .105 * math.sin(g) - e * .045 * math.cos(g), .036, 45 + 90 * i + 90 * e, -e * 1.0, .009, .8) for e in (1, -1)]
    for i in range(4):
        for e in (1, -1): g = math.radians(90 * i + e * 24); x, y = .17 * math.cos(g), .17 * math.sin(g); s.leaf(x, y, 90 * i + e * 8, .10, .28, .7); s.curl(.265 * math.cos(math.radians(90 * i + e * 9)), .265 * math.sin(math.radians(90 * i + e * 9)), .030, 90 * i, e * 1.1, .008, .7)
    for i in range(16): g = math.radians(22.5 * i + 11.25); x = .5 + .345 * math.cos(g); y = .5 + .345 * math.sin(g); s.stroke([(x, y), (x + .0001, y)], .013, high=.7); s.stroke([(.5 + .185 * math.cos(g), .5 + .185 * math.sin(g)), (.5 + .150 * math.cos(g), .5 + .150 * math.sin(g))], .012, .006, .7)
    s.stroke([(0, 0), (.0001, 0)], .03); return s.picture('7f6049', 'b08660', seed=2)
def vine():
    """Two stems that swing apart and cross, with curls and leaves, beads along the edges (strips on the upper wall): 1 wide, 2 high."""
    s = Sheet(1, 2, 256); y = np.linspace(0, 2, 49)
    for g in (1, -1):
        s.stroke(np.c_[.5 + g * .27 * np.sin(math.pi * y), y], .030, flat=.3)
        for k in (0, 1):
            e = g if k == 0 else -g; s.curl(.5 + e * .115, k + .5, .105, 90 if e > 0 else 90, -e * 1.35, .022); s.leaf(.5 + e * .30, k + .52, 90 - e * 38, .19, .24, bend=-e * 20); s.leaf(.5 + e * .30, k + .46, -90 + e * 38, .19, .24, bend=e * 20); s.leaf(.5 + e * .06, k + .17, 90 - e * 20, .16, .22, .8); s.leaf(.5 + e * .06, k + .83, -90 + e * 20, .16, .22, .8); s.curl(.5 + e * .37, k + .93, .055, 180 if e > 0 else 0, e * 1.1, .016, .9); s.curl(.5 + e * .37, k + .07, .055, 180 if e > 0 else 0, -e * 1.1, .016, .9)
    for k in (0, 1): [s.leaf(.5, k, 60 * i + 30, .085, .3) for i in range(6)]; s.stroke([(.5, k), (.5001, k)], .028)
    for k, g in ((0, 1), (0, -1), (1, 1), (1, -1)): s.leaf(.5 + g * .02, k + .36, 90 - g * 14, .13, .24, .8); s.leaf(.5 + g * .02, k + .64, -90 + g * 14, .13, .24, .8); s.leaf(.5 + g * .40, k + .22, 90 + g * 25, .15, .28, .75); s.leaf(.5 + g * .40, k + .78, -90 - g * 25, .15, .28, .75); s.leaf(.5 + g * .29, k + .13, 90 + g * 50, .11, .28, .7); s.leaf(.5 + g * .29, k + .87, -90 - g * 50, .11, .28, .7); s.leaf(.5 + g * .20, k + .02, 90 - g * 70, .12, .26, .7)
    for i in range(24): [s.stroke([(x, (i + .5) / 12), (x + .0001, (i + .5) / 12)], .020, high=.8) for x in (.035, .965)]
    return s.picture('aea18a', 'e6dabf', seed=3)
def net():
    """Small rings in a net of wavy bars (round the balcony doors): 2 x 2 rings."""
    s = Sheet(2, 2, 128); y = np.linspace(0, 2, 33)
    for i in (0, 1):
        for g in (1, -1): s.stroke(np.c_[y, i + g * (.20 + .10 * np.cos(math.tau * y))], .040); s.stroke(np.c_[i + g * (.13 + .05 * np.cos(math.tau * y)), y], .030, high=.85)
        for j in (0, 1): s.ring(i + .5, j + .5, .25, .045, n=6); s.stroke([(i + .5, j + .5), (i + .5001, j + .5)], .15, high=.7, flat=.6); s.stroke([(i, j), (i + .0001, j)], .06)
    return s.picture('918371', 'cfc2aa', seed=4)
def lozenge():
    """Crossed diagonals with four petals in every lozenge and a boss on each crossing (field in the arch over the balcony doors)."""
    s = Sheet(2, 2, 128)
    for i in (0, 1):
        for g in (1, -1): s.stroke([(i, 0 if g > 0 else 2), (i + 2, 2 if g > 0 else 0)], .045)
        for j in (0, 1):
            for x, y in ((i + .5, j), (i, j + .5)): [s.leaf(x, y, 90 * k, .36, .22, .8) for k in range(4)]
            for x, y in ((i, j), (i + .5, j + .5)): s.stroke([(x, y), (x + .0001, y)], .10); s.ring(x, y, .15, .025, .7)
    return s.picture('8c7e6b', 'c8baa0', seed=5)
def band():
    """Letter-like ornament, no text: leaf-tipped uprights, crossing pairs, sweeping bowls and curls on a ground of fine tendrils. 2.79 wide, 1 high."""
    w = 2.79; s = Sheet(w, 1, 276)
    for x0, k in ((0, 1.), (w / 2, .93)):
        s.stroke(curve([(x0 + .08, .78), (x0 + .15, .66), (x0 + .08, .44), (x0 + .15, .22), (x0 + .36, .12), (x0 + .66, .15), (x0 + .80, .27)]), .050, .026); s.curl(x0 + .115, .80, .055, 200, -1.2, .020)
        for i, (x, a, b) in enumerate(((.30, .32, .84), (.575, .32, .87))): s.stroke([(x0 + x, a), (x0 + x + .02, b * k)], .034, .026); s.leaf(x0 + x + .02, b * k - .02, 128 if i % 2 else 52, .12, .3); s.leaf(x0 + x, a + .02, -70 if i % 2 else -115, .10, .3)
        s.stroke(curve([(x0 + .44, .24), (x0 + .47, .40), (x0 + .41, .56), (x0 + .45, .70)]), .030, .022); s.curl(x0 + .435, .745, .055, -60, 1.3, .018); [s.leaf(x0 + .44, z, a, .10, .3) for z, a in ((.36, 150), (.46, 20), (.58, 160))]          # a twig between them
        for e in (1, -1): s.stroke(curve([(x0 + .90, .20), (x0 + .90 + e * .085, .34), (x0 + .90 + e * .06, .50), (x0 + .90 - e * .03, .64), (x0 + .90 - e * .10, .84)]), .032, .024); s.leaf(x0 + .90 - e * .10, .82, 90 + e * 40, .12, .3)          # two stems, a loop and a crossing
        s.leaf(x0 + .90, .21, -90, .12, .4); s.curl(x0 + 1.19, .36, .135, 60, -1.5, .036); s.stroke(curve([(x0 + 1.258, .477), (x0 + 1.20, .62), (x0 + 1.22, .78), (x0 + 1.30, .88)]), .036, .024); s.leaf(x0 + 1.205, .62, 150, .13, .3); s.leaf(x0 + 1.21, .70, 20, .11, .3); s.leaf(x0 + 1.12, .20, -30, .16, .28)
        for x, y, r, a, t in ((.23, .52, .07, 0, 1.2), (.37, .55, .05, 180, -1.1), (.51, .50, .055, 0, 1.1), (.69, .50, .075, 200, 1.3), (.71, .78, .06, 0, -1.2), (1.05, .62, .06, 90, 1.2), (1.08, .86, .05, 0, -1.1), (1.355, .60, .05, 180, 1.1), (.30, .22, .04, 0, 1), (.56, .21, .04, 90, -1), (.20, .90, .045, 0, 1.1), (.72, .93, .04, 0, 1), (.02, .60, .04, 90, 1), (.02, .28, .045, 0, -1), (1.36, .16, .05, 90, 1.1)): s.curl(x0 + x, y, r, a, t, .012, .45); s.leaf(x0 + x + r * .8, y - r * .6, a + 200, r * 1.1, .3, .4)
    return s.picture('8a7857', 'd2c093', seed=6)
ALL = dict(stars=stars, vine=vine, net=net, lozenge=lozenge, band=band)

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); show = Image.new('RGB', (1560, 1180), (150, 118, 92)); at = {}
    for name, f in ALL.items():
        im = f(); im.save(OUT / f'{name}.webp', quality=88); a = np.asarray(im, float); seam = [np.abs(np.roll(a, 1, k) - a).mean((1 - k, 2)) for k in (0, 1)]; seam = [q[0] / q.max() for q in seam]; print(name, im.size, (OUT / f'{name}.webp').stat().st_size, 'bytes, step over the seam against the greatest inside:', np.round(seam, 2)); assert max(seam) <= 1.05; at[name] = im
    def lay(name, box, size):
        im = at[name].resize(size, 3); t = Image.new('RGB', (box[2] - box[0], box[3] - box[1])); [t.paste(im, (x, y)) for x in range(0, t.width, size[0]) for y in range(0, t.height, size[1])]; show.paste(t, box[:2])
    lay('stars', (20, 20, 900, 700), (330, 330)); lay('vine', (930, 20, 1130, 1160), (200, 400)); lay('net', (1160, 20, 1540, 400), (144, 144)); lay('lozenge', (1160, 430, 1540, 810), (108, 108)); lay('band', (20, 740, 900, 992), (703, 252)); lay('band', (20, 1030, 900, 1130), (279, 100)); show.save(HERE / 'shots/08-relief.jpg', quality=90)
