# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paving of the promenades: black stone ornaments in white calcada, every stone cut at the edge of the drawing. Drawn new after photo 260 (Adrian Radic, CC BY 2.0), looked at only.
uv run -q --with numpy --with pillow --with scipy python parts/avenida/tex.py [rosette] [ribbon] [field] [asphalt]      --small: quick look"""
import math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; PX = 185.       # drawing units per metre
# ---- the drawing, in units from the middle of the rosette (x right, y down); one of eight mirrored pieces each
def curve(p, n=8):
    """Closed soft line through points."""
    p = np.asarray(p, float); a, b, c, d = (np.roll(p, k, 0) for k in (1, 0, -1, -2)); t = np.linspace(0, 1, n, endpoint=False)[:, None, None]
    return (.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)).transpose(1, 0, 2).reshape(-1, 2)
def stroke(p, w, n=10):
    """Line of changing half width with round ends."""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; L = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]): L.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    L = np.vstack([*L, p[-1:]]); return L, np.interp(np.arange(len(L)) / n, np.arange(len(p)), w)
ell = lambda x, y, a, b, n=40: [(x + a * math.cos(w), y + b * math.sin(w)) for w in np.arange(n) * math.tau / n]
SCROLL = [curve([(28, 198), (55, 190), (80, 174), (94, 150), (93, 125), (80, 108), (58, 101), (38, 103), (22, 116), (19, 130), (24, 144), (36, 154), (48, 153), (56, 145), (57, 135), (50, 128), (58, 126), (66, 134), (69, 146), (64, 160), (50, 173), (28, 183)]),
          curve([(9, 146), (14, 138), (20, 150), (32, 160), (46, 161), (58, 155), (64, 152), (55, 167), (36, 173), (14, 177), (4, 172), (13, 165), (10, 156)])]
ARM = [curve([(17, 238), (34, 236), (32, 252), (38, 262), (44, 254), (56, 248), (70, 252), (79, 264), (77, 280), (66, 292), (52, 294), (46, 308), (34, 313), (32, 300), (24, 282), (18, 262)]),
       curve([(18, 238), (18, 228), (32, 216), (58, 204), (88, 210), (113, 232), (126, 262), (123, 288), (114, 308), (107, 320), (107, 336), (92, 327), (78, 334), (64, 350), (61, 368), (70, 396), (54, 390), (43, 372), (42, 354), (50, 334), (68, 316), (90, 300), (100, 276), (97, 254), (84, 236), (64, 226), (46, 228), (34, 238)])]
MIDDLE = [[(-20, 227), (20, 227), (20, 238), (-20, 238)], [(-20, 247), (20, 247), (20, 258), (-20, 258)], ell(0, 193, 14, 7), curve([(-3, 276), (3, 276), (6, 305), (12, 340), (12, 356), (0, 361), (-12, 356), (-12, 340), (-6, 305)]),
          curve([(0, 376), (17, 379), (23, 392), (40, 408), (34, 418), (16, 411), (0, 402), (-16, 411), (-34, 418), (-40, 408), (-23, 392), (-17, 379)]), ell(0, 436, 15, 15), ell(0, 470, 13, 13), ell(0, 500, 11, 11)]
STAR = [curve([(84, 60), (87, 79), (101, 88), (95, 95), (88, 101), (79, 87), (60, 84), (74, 74)])]
FLEUR = [stroke([(110, 110), (128, 128), (165, 165), (196, 196)], [5, 9, 11, 9]), stroke([(128, 126), (148, 141), (174, 148), (194, 138), (198, 120), (184, 108), (166, 107), (148, 113)], [6, 8, 9, 10, 10, 9, 7, 2]),
         stroke([(160, 160), (186, 183), (212, 188), (233, 179), (237, 164), (222, 161)], [8, 9, 8, 9, 9, 13])]
TIP = [curve([(188, 194), (194, 188), (213, 204), (230, 217), (252, 213), (246, 231), (252, 245), (255, 255), (245, 252), (231, 246), (213, 252), (217, 230), (204, 213)])]
BAR = [stroke([(2, 0), (24, -14), (52, -26), (110, -27), (210, -22), (310, -16), (362, -18), (396, -34), (403, -60), (386, -74)], [3, 9, 9, 9, 9, 9, 9, 9, 10, 17])]
def turned(g, k, mirror=False, diag=False):
    f = lambda p: (lambda x, y: [(x, y), (-y, x), (-x, -y), (y, -x)][k % 4])(*((-p[0], p[1]) if mirror else (p[1], p[0]) if diag else p))
    return (np.array([f(p) for p in g[0]]), g[1]) if isinstance(g, tuple) else [f(p) for p in g]
def rosette():
    G = [ell(0, 0, 26, 26)]
    for i in range(16): a = i * math.tau / 16; u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); G.append([tuple(u * r + v * w) for r, w in ((45, -5), (82, -11.5), (85, 0), (82, 11.5), (45, 5))])
    for k in range(4):
        G += [turned(g, k) for g in MIDDLE + STAR + TIP] + [turned(g, k, m) for g in SCROLL + ARM for m in (0, 1)] + [turned(g, k, diag=m) for g in FLEUR for m in (0, 1)]
    return G
def bars(cx, cy, along, size=1.):
    """The crossed double line between two trees; along: 0 across the path, 1 along it."""
    out = []
    for sx in (1, -1):
        for sy in (1, -1):
            for l, w in BAR: q = l * [sx * size, sy]; q = q[:, ::-1] if along else q; out.append((q + [cx, cy], w))
    return out
def mask(shapes, W, H, w, h, ss=3):
    """Shapes (units, middle of the tile = 0) to a picture of h x w pixels, repeating at the edges."""
    im = Image.new('L', (w * ss, h * ss)); d = ImageDraw.Draw(im); kx, ky = w * ss / W / PX, h * ss / H / PX
    for g in shapes:
        fill, g = (0, g['off']) if isinstance(g, dict) else (255, g)
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                f = lambda p: ((p[0] + (ox + .5) * W * PX) * kx, (p[1] + (oy + .5) * H * PX) * ky)
                if isinstance(g, tuple):
                    for p, r in zip(*g): x, y = f(p); d.ellipse([x - r * kx, y - r * ky, x + r * kx, y + r * ky], fill=fill)
                else: d.polygon([f(p) for p in g], fill=fill)
    return np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255
def stones(black, W, H, size=.054, seed=1, turns=3):
    """Splits a tile of W x H metres into hand-cut stones that never cross the edge between black and white. Returns stone number and distance to the joint (metres) per pixel."""
    h, w = black.shape; r = np.random.default_rng(seed); B = black > .5; ny, nx = round(H / size), round(W / size)
    j, i = np.meshgrid(np.arange(nx), np.arange(ny)); x = (j + .5 * (i % 2)) * W / nx; y = (i + .5) * H / ny
    y = y + .05 * np.sin(x * math.tau / W * 3 + y * math.tau / H * 2) + .03 * np.sin(x * math.tau / W * 7 - y * math.tau / H * 3); x = x + .05 * np.sin(y * math.tau / H * 4 + 1)
    P = np.stack([x.ravel(), y.ravel()], 1) + r.normal(0, size * .13, (x.size, 2)); P %= [W, H]; k = 4 if w > 1500 else 2
    sb = B[::k, ::k]; gy, gx = np.mgrid[0:sb.shape[0], 0:sb.shape[1]]; Q = np.stack([(gx + .5) * W / sb.shape[1], (gy + .5) * H / sb.shape[0]], -1).reshape(-1, 2); qb = sb.ravel()
    inb = lambda p: B[np.minimum((p[:, 1] / H * h).astype(int), h - 1), np.minimum((p[:, 0] / W * w).astype(int), w - 1)]; C = inb(P)
    for _ in range(turns):                         # each colour evens out inside its own drawing, so rows run along the edges
        for c in (0, 1):
            m = np.flatnonzero(C == bool(c)); q = Q[qb == bool(c)]
            if not len(m) or not len(q): continue
            _, n = cKDTree(P[m], boxsize=[W, H]).query(q, workers=2); e = (q - P[m][n] + [W / 2, H / 2]) % [W, H] - [W / 2, H / 2]; cnt = np.bincount(n, minlength=len(m)); mv = np.stack([np.bincount(n, e[:, a], len(m)) for a in (0, 1)], 1) / np.maximum(cnt, 1)[:, None]
            P[m] = (P[m] + mv * .8) % [W, H]; P[m[cnt == 0]] = q[r.integers(0, len(q), (cnt == 0).sum())]
        C = inb(P)
    gy, gx = np.mgrid[0:h, 0:w]; Q = np.stack([(gx + .5) * W / w, (gy + .5) * H / h], -1).reshape(-1, 2); wob = np.stack([nd.gaussian_filter(r.normal(0, 1, (h, w)).astype(np.float32), 2.5, mode='wrap').ravel() for _ in (0, 1)], 1); Q = (Q + wob / wob.std() * .0022) % [W, H]
    N = np.zeros(h * w, int); D = np.zeros(h * w, np.float32); b = B.ravel()
    for c in (0, 1):
        m = np.flatnonzero(C == bool(c)); s = np.flatnonzero(b == bool(c))
        if not len(m) or not len(s): continue
        d, n = cKDTree(P[m], boxsize=[W, H]).query(Q[s], k=2, workers=2); gap = P[m][n[:, 0]] - P[m][n[:, 1]]; gap = (gap + [W / 2, H / 2]) % [W, H] - [W / 2, H / 2]
        N[s] = m[n[:, 0]]; D[s] = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.maximum(np.hypot(*gap.T), 1e-6))
    pad = 24; q = np.pad(B, pad, mode='wrap'); edge = np.where(q, nd.distance_transform_edt(q), nd.distance_transform_edt(~q))[pad:-pad, pad:-pad] * W / w
    return N.reshape(h, w), np.minimum(D.reshape(h, w), edge if B.any() else 9), B, len(P)
def paint(name, shapes, W, H, w, h, seed=1):
    b = mask(shapes, W, H, w, h) if shapes else np.zeros((h, w), np.float32); N, D, B, n = stones(b, W, H, seed=seed); r = np.random.default_rng(seed + 9); px = W / w
    fine = lambda s, k=0: (lambda a: a / a.std())(nd.gaussian_filter(r.normal(0, 1, (h, w)).astype(np.float32), s, mode='wrap'))
    j = np.clip((D - .0020 - .0008 * fine(5)) / .0032, 0, 1)      # open, uneven joints full of dark dirt (photo 260)
    j = j * j * (3 - 2 * j); wear = np.clip(.5 + .25 * fine(60 * 1024 / w * w / 1024) + .15 * fine(14), 0, 1)
    warm = r.normal(0, 1, n)[N]; val = r.normal(0, 1, n)[N]; pick = r.random(n)[N]
    white = np.array([.47, .43, .345]) * (1 + .10 * val[..., None]) * np.stack([1 + .035 * warm, 1 + 0 * warm, 1 - .06 * warm], -1); white = np.where((pick > .93)[..., None], white * [.80, .76, .68], white); white = np.where((pick < .10)[..., None], white * [1.0, .93, .80], white)      # honey-coloured ones
    black = np.array([.030, .032, .034]) * (1 + .25 * val[..., None]); black = np.where((pick > .9)[..., None], black * 1.7, black)
    c = np.where(B[..., None], black, white) * (1 + .06 * fine(1.1) + .05 * fine(3))[..., None]; dirt = np.array([.045, .040, .029]); c = c * (1 - .30 * wear[..., None] * np.array([.85, 1, 1.25])); c = dirt * (1 + .2 * fine(2))[..., None] * (1 - j[..., None]) + c * j[..., None]
    hgt = (np.clip(D / .012, 0, 1) ** .5 * .006 + r.normal(0, .0012, n)[N] * j + .00035 * fine(1.6) * j).astype(np.float32); tilt = r.normal(0, .035, (n, 2))[N] * j[..., None]
    gx, gy = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) / (2 * px) + tilt[..., 0], (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) / (2 * px) + tilt[..., 1]; k = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nrm = np.stack([-gx * k, gy * k, k], -1) * .5 + .5
    rough = np.clip(np.where(B, .56, .62) + .10 * r.normal(0, 1, n)[N] - .10 * wear + .3 * (1 - j), .35, .95); write(name, c, nrm * 2 - 1, rough, f'{n} stones')
def write(name, c, nrm, rough, note):
    """Colour (linear), normal and roughness (green) as WebP; the roughness at a quarter of the size."""
    h, w = rough.shape; srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-6) ** (1 / 2.4) - .055)
    for s, a, q in (('c', srgb(np.clip(c, 0, 1)), 86), ('n', nrm * .5 + .5, 84), ('r', np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1), 70)):
        f = TEX / f'{name}_{s}.webp'; im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im = im.resize((w // 4, h // 4), Image.BOX) if s == 'r' else im; im.save(f, quality=q, method=5); print(f.name, im.size, f.stat().st_size // 1024, 'KB', note, flush=True)
W, P = 10., 7.           # one tile of a path: 10 m across, 7 m from tree to tree. The builder scales it to the real tree spacing of the block
ROW = 3.25               # tree rows beside the middle of the path
def edge():
    """The dark band outside each tree row that swings round every tree pit (photos 282, 11)."""
    k = PX; ring = lambda x, y, r: [(x * k + r * k * math.cos(a), y * k + r * k * math.sin(a)) for a in np.arange(72) * math.tau / 72]; g = []
    for m in (-1, 1): g += [[(m * 4.26 * k, -P / 2 * k - 2), (m * 4.60 * k, -P / 2 * k - 2), (m * 4.60 * k, P / 2 * k + 2), (m * 4.26 * k, P / 2 * k + 2)], ring(m * ROW, P / 2, 1.50), {'off': ring(m * ROW, P / 2, 1.18)}, {'off': [(m * 1.2 * k, P / 2 * k - 330), (m * 4.25 * k, P / 2 * k - 330), (m * 4.25 * k, P / 2 * k + 330), (m * 1.2 * k, P / 2 * k + 330)]}]
    return g
def ribbon():
    """Looped ribbons in outline, for the open ends of the islands (photo 264)."""
    t = np.linspace(0, 1, 260); L = []
    for c, m, o in ((-1.75, 1, 0), (1.75, -1, .25)): L.append(np.c_[7 * (t + o) - 1.25 * np.sin(4 * np.pi * t) - 3.5, c + m * (1.05 * np.cos(4 * np.pi * t) + .45 * np.cos(2 * np.pi * t))] * PX)
    return [(p, np.full(260, .36 * PX)) for p in L] + [{'off': (p, np.full(260, .235 * PX))} for p in L]
def asphalt(w):
    """Worn asphalt, 6 x 6 m: small pale and dark grit, darker seams, faint wheel polish."""
    r = np.random.default_rng(3); f = lambda s: (lambda a: a / a.std())(nd.gaussian_filter(r.normal(0, 1, (w, w)).astype(np.float32), s, mode='wrap')); g = f(.8); m = f(3); b = f(w / 14)
    v = .068 * (1 + .30 * np.clip(g, -1.5, 3) + .07 * m + .10 * b); c = np.stack([v * 1.02, v, v * .97], -1); h = np.clip(g, -1, 2) * .0011 + f(2.2) * .0005; q = 2 * 6 / w; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / q, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / q; k = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    write('asphalt', c, np.stack([-gx * k, gy * k, k], -1), np.clip(.82 + .05 * f(4) - .05 * b, .6, 1), '')
def paint_white(w):
    """Road paint: white, worn down to the grit in places."""
    r = np.random.default_rng(8); f = lambda s: (lambda a: a / a.std())(nd.gaussian_filter(r.normal(0, 1, (w, w)).astype(np.float32), s, mode='wrap')); g = f(1); a = np.clip(.80 + .16 * f(9) + .22 * g, 0, 1)[..., None]
    write('paint', np.array([.075, .074, .072]) * (1 - a) + np.array([.60, .59, .55]) * a, np.stack([0 * g, 0 * g, 0 * g + 1], -1), .62 + .04 * f(4), '')
def pond(w):
    """Pond: green water with floating leaves and fine ripples (photos 266, 267), and its white painted rim."""
    r = np.random.default_rng(12); f = lambda s: (lambda a: a / a.std())(nd.gaussian_filter(r.normal(0, 1, (w, w)).astype(np.float32), s, mode='wrap')); c = np.array([.050, .125, .012]) * (1 + .18 * f(w / 12))[..., None]; drift = f(w / 9); im = Image.new('L', (w, w)); d = ImageDraw.Draw(im); t = Image.new('L', (w, w)); e = ImageDraw.Draw(t)
    for _ in range(3400):
        x, y, a, l, v = *r.uniform(0, w, 2), r.uniform(0, 6.3), w / 4 * r.uniform(.035, .075), int(r.uniform(60, 255))
        if drift[int(y), int(x)] < .85 + r.normal(0, .25) and r.random() > .012: continue      # they gather in drifts (photo 267)
        g = [(l * k * math.cos(q), l * k * math.sin(q)) for q, k in zip(np.linspace(0, math.tau, 11)[:-1], [1, .45, .8, .4, .6, .35, .6, .4, .8, .45])]
        for ox in (-w, 0, w):
            for oy in (-w, 0, w): p = [(x + ox + math.cos(a) * b - math.sin(a) * h, y + oy + math.sin(a) * b + math.cos(a) * h) for b, h in g]; d.polygon(p, fill=255); e.polygon(p, fill=v)
    m = np.asarray(im, np.float32)[..., None] / 255; v = np.asarray(t, np.float32)[..., None] / 255; c = c * (1 - m) + np.array([.24, .125, .045]) * (.35 + .9 * v) * m; h = (f(w / 60) * .0016 + f(w / 24) * .003) * (1 - m[..., 0]); q = 2 * 4 / w; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / q, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / q; k = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    write('water', c, np.stack([-gx * k, gy * k, k], -1), np.where(m[..., 0] > .5, .6, .07), ''); g = np.clip(.45 + .22 * f(w / 18) + .15 * f(3), 0, 1)[..., None]; write('rim', np.array([.56, .54, .48]) * (1 - .40 * g) + np.array([.10, .10, .075]) * .3 * g, np.stack([0 * h, 0 * h, 0 * h + 1], -1), .7 + 0 * h, '')
def make(which, small):
    q = 2 if small else 1; TEX.mkdir(exist_ok=True)
    if 'rosette' in which: paint('rosette', edge() + rosette() + bars(0, P / 2 * PX, 0) + [s for x in (-ROW, ROW) for s in bars(x * PX, 0, 1, 1.12)], W, P, 2048 // q, 2048 // q)
    if 'ribbon' in which: paint('ribbon', ribbon(), 7, 7, 2048 // q, 2048 // q, 3)
    if 'field' in which: paint('field', [], 3, 3, 1024 // q, 1024 // q, 5)
    if 'asphalt' in which: asphalt(1024 // q)
    if 'pond' in which: pond(1024 // q)
    if 'paint' in which: paint_white(512 // q)
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x[0] != '-']; make(a or ['rosette', 'ribbon', 'field', 'asphalt', 'paint', 'pond'], '--small' in sys.argv)
