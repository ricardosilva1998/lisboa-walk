# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved relief as height fields (numpy only): every function returns heights in metres on a grid, row 0 at the bottom.
build.py turns them into fine meshes on the faces and drums of the monument (to look at in grey now, to bake into normal maps later).
Shapes are drawn from the photos named in NOTES.md; what could not be read there is marked 'invented' in the tables below."""
import numpy as np

def grid(w, h, px=.005):
    nx, ny = int(round(w / px)) + 1, int(round(h / px)) + 1
    return np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))

def bump(sd, edge, height):
    """Rounded relief from a signed distance (negative inside): rises over `edge` metres from the outline to `height`."""
    t = np.clip(-sd / edge, 0, 1); return height * np.sqrt(1 - (1 - t) ** 2)
def flat(sd, edge, height): return height * np.clip(-sd / edge, 0, 1)
def ell(X, Y, cx, cy, a, b, rot=0.):
    c, s = np.cos(rot), np.sin(rot); x = (X - cx) * c + (Y - cy) * s; y = -(X - cx) * s + (Y - cy) * c
    return (np.sqrt((x / a) ** 2 + (y / b) ** 2) - 1) * min(a, b)
def seg(X, Y, x0, y0, x1, y1, r):
    dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
    return np.hypot(X - x0 - t * dx, Y - y0 - t * dy) - r
def rect(X, Y, cx, cy, hw, hh, r=0.):
    qx, qy = np.abs(X - cx) - hw + r, np.abs(Y - cy) - hh + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def line(X, Y, pts, r):
    d = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]): d = np.minimum(d, seg(X, Y, x0, y0, x1, y1, r))
    return d
def ring_sd(X, Y, cx, cy, R, r): return np.abs(np.hypot(X - cx, Y - cy) - R) - r
def top(*hs): return np.maximum.reduce(hs)
def on(base, h):
    """Relief h standing on a level `base`: nothing where h is zero (adding the base everywhere would lift the whole patch like a tile)."""
    return np.where(h > 0, base + h, 0)
def blur(h, n=1):
    for _ in range(n): h = (np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1) + 4 * h) / 8
    return h

# the coats of arms are built in solids.py since step C4
ARMS_W, ARMS_H, ARMS_DX = .80, 1.00, .80      # relief patch of one coat of arms; distance between neighbours on the die (204: 0.82)
# ---------------------------------------------------------------- bands on the octagon
def rosette(X, Y, cx, cy, r, n=8, h=.020):
    """Flat flower (240): n petals side by side, nearly level, thin cuts between them and rounded ends, round a small button."""
    x, y = X - cx, Y - cy; rho = np.hypot(x, y); a = np.arctan2(y, x) * n / (2 * np.pi); f = np.abs(a - np.floor(a) - .5); cut = (0.5 - f) * 2 * np.pi / n * rho; t = rho / r
    disc = h * np.clip((r * (1 - .05 * (2 * f) ** 6) - rho) / .003, 0, 1) * np.interp(t, [0, .3, .78, .86, 1], [.62, .66, .80, 1, .98]) - .010 * np.exp(-(cut / .0017) ** 2) * (t < .985)
    return top(disc, bump(rho - r * .22, r * .14, h * 1.15)) * (rho < r * 1.01)

def guilloche_band(length, width=.10, px=.002, n_mid=3, ends=True):
    """Frame band round the inscription (240, enlarged): broad ribbons of three cords lie over each other like shingles, each rising from under a ring of the lower row to over one of the
    upper row; rings 4.5 cm apart, the rows half a step off; flat flowers at the ends (the panel corners) and at n_mid places between."""
    X, Y = grid(length, width, px); xs = list(np.linspace(-length / 2 + (width / 2 if ends else length / (n_mid + 1)), length / 2 - (width / 2 if ends else length / (n_mid + 1)), n_mid + (2 if ends else 0)))
    p = length / round(length / .0453); A, W = width * .385, width * .105; L = 1.5 * p; out = np.zeros(X.shape); N = int(length / p / 2) + 3
    for sg, hh in ((-1, .0065), (1, .0110)):      # the ribbons coming down lie below, those going up on top
        for j in range(-N, N):
            t = np.clip(sg * (X - (j + .5) * p) / L, -.28, 1.28); yc = -A * np.cos(np.pi * t); d = (Y - yc) / np.sqrt(1 + (A * np.pi / L * np.sin(np.pi * t)) ** 2); m = (np.abs(d) < W) & (t > -.28) & (t < 1.28)
            out = np.where(m, hh * np.clip((W - np.abs(d)) / .0025, .15, 1) - .004 * np.exp(-((np.abs(d) - W * .36) / .0011) ** 2), out)
    for off, row in ((0., .205 * width), (.5, -.205 * width)):
        rho = np.hypot(X - (np.round(X / p - off) + off) * p, Y - row); out = np.where(rho < .0118, .0125 * np.clip((.0084 - rho) / .0014, 0, 1), out)      # round button in a sharp, narrow, deep cut (240)
    for x in xs: rho = np.hypot(X - x, Y); out = np.where(rho < width * .492, rosette(X, Y, x, 0, width * .482, h=.021), out)
    return out

def tongue_band(length, width=.07, px=.003, pitch=.071):
    """Lowest carved band of the entablature (246, 240): shield-shaped tongues, each in a thin rim, a small dart between two of them."""
    X, Y = grid(length, width, px); n = max(1, int(round(length / pitch))); p = length / n; x = (X + length / 2) % p - p / 2; y = 1 - (Y / width + .5)      # y: 0 at the top edge
    half = p * .42 * np.sqrt(np.clip(1 - np.clip((y - .22) / .66, 0, 1) ** 2.2, 0, 1)); d = (np.abs(x) - half) / np.sqrt(1 + (np.gradient(half, px, axis=0)) ** 2)
    return top(bump(d + .0035, .012, .009), bump(np.abs(d - .0005) - .0022, .003, .007), bump(np.maximum(np.abs(np.abs(x) - p / 2) - p * .10 * np.clip((y - .45) * 2, 0, 1), y - .97), .006, .006))

def heart_band(length, width=.13, px=.0015, pitch=.095):
    """Upper carved band (246, 240 enlarged): a row of upright ovals, pointed at top and foot, each in a broad flat ribbon; neighbours touch at half height. In each a fan of seven leaves from a button at
    its foot, between two ovals a small leaf hanging from the top and one standing at the foot."""
    X, Y = grid(length, width, px); n = max(1, int(round(length / pitch))); p = length / n; x = (X + length / 2) % p - p / 2; w = width - .016; z = Y + w / 2; u = np.abs(x); hw = p * .060; t = np.linspace(0, 1, 40); half = lambda t: (p / 2 - hw * .55) * np.clip(1 - np.abs(2 * t - 1) ** 1.9, 0, 1)
    d = np.full(X.shape, 1e9); L = np.column_stack([half(t), t * w])
    for (a, b), (c, e) in zip(L[:-1], L[1:]): d = np.minimum(d, seg(u, z, a, b, c, e, 0))
    ins = (u < half(np.clip(z / w, 0, 1)) - hw * .9) & (z > 0) & (z < w); out = np.where(d < hw, .0115 * np.clip((hw - d) / .0025, 0, 1) - .003 * np.exp(-(d / (hw * .4)) ** 2), 0); f0 = w * .24
    for q in range(4):      # fan, the middle leaf tallest
        a = np.radians(q * 24); ln = w * (.56, .47, .34, .22)[q]; tt = np.clip((u * np.sin(a) + (z - f0) * np.cos(a)) / ln, 0, 1); dd = np.hypot(u - tt * ln * np.sin(a), z - f0 - tt * ln * np.cos(a)); wd = p * .060 * np.interp(tt, [0, .6, .85, 1], [.45, 1, .85, .1]); out = top(out, bump(dd - wd, wd.clip(.001) * .8, .0085) * ins)
    out = top(out, bump(np.hypot(u, z - f0) - p * .095, p * .07, .010) * ins); v = p / 2 - u
    for y in (w - z, z): out = top(out, bump(v - p * .17 * np.clip(1 - y / (w * .30), 0, 1) ** .7 + (y > w * .30) * .01, .007, .0085))
    return top(out, flat(np.abs(Y) * -1 + width / 2 - .007, .0015, .007))

PCW, PCH = .50, .182      # carved part of a pilaster's capital, between necking and top slab
