# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone body of the war memorial (frame and sizes: BRIEF.md, measured in photos 275 and 263 with measure/cam.py).
body(h): die with letters, volutes, garland, base, plaque plinth and bronze palms as one distance field (baked by sculpt.py). crest(h): one pair of shields with sword and laurel on its low wall, in its own frame (x outwards, z up); it stands four times on the diagonals.
steps(): slab, curved steps and podiums as a plain mesh in stone tiles."""
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'statues'))
from sdf import Field, F, ell, tube, smooth, spline, unit
A = lambda *q: np.array(q, float)
SLAB, RING = 6.31, (5.2, 4.73)      # corner radius of the slab; rims of the lower and the upper step
WALL, HANG = 3.15, 3.38             # low wall behind the shields and the sword, distance from the axis
def rise(r): return np.interp(r, [3.2, 5.9], [.22, .0])      # the slab sheds its water outwards

def slab(lo, hi, r=.012, bat=0.):
    """Box with rounded edges; bat: every side leans in by this much per metre of height."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); c, e = (lo + hi) / 2, (hi - lo) / 2 - r
    def fn(X, Y, Z):
        g = F(bat) * (Z - F(lo[2])); q = [np.abs(X - F(c[0])) - F(e[0]) + g, np.abs(Y - F(c[1])) - F(e[1]) + g, np.abs(Z - F(c[2])) - F(e[2])]; o = np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)); return o + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - F(r)
    return lo, hi, fn
def letters(lines, w, H, px=.004, font='Impact.ttf', fill=.9):
    """Raster of centred lines, 1 in the letters: rows from the top, w x H metres. Drawn once into cache/: Blender's Python has no PIL (new text: run a look.sh once, before sculpt.py)."""
    import pathlib, zlib; file = pathlib.Path(__file__).resolve().parent / 'cache' / f'letters_{zlib.crc32(repr((lines, w, H, px, font, fill)).encode())}.npy'
    if file.exists(): return np.load(file), px
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.new('L', (round(w / px), round(H / px))); d = ImageDraw.Draw(im); n = H / px / len(lines)
    for i, t in enumerate(lines):
        f = ImageFont.truetype('/System/Library/Fonts/Supplemental/' + font, 200); b = f.getbbox(t); q = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(q).text((-b[0], -b[1]), t, 255, f); k = min(n * fill / q.height, .97 * im.width / q.width) if len(lines) > 1 else 0; q = q.resize((round(q.width * k), round(q.height * k)) if k else (round(im.width * .97), round(n * fill)), 3); im.paste(q, ((im.width - q.width) // 2, round((i + .5) * n - q.height / 2)))
    np.save(file, np.asarray(im.filter(ImageFilter.GaussianBlur(1)), 'f4') / 255); return np.load(file), px
def carve(R, u, z, u0, z1, depth, flip=1):
    """Displacement for a face: letters of raster R stand `depth` out; u runs to the reader's right from u0, z down from z1."""
    a, px = R; i, j = ((z1 - z) / px).astype(int), (flip * (u - u0) / px).astype(int); k = (i >= 0) & (i < a.shape[0]) & (j >= 0) & (j < a.shape[1]); return np.where(k, -depth * a[np.clip(i, 0, a.shape[0] - 1), np.clip(j, 0, a.shape[1] - 1)], 0), k
def leaf(T, root, tip, w, up, bow=.03, t=.014, k=.006):
    """Pointed leaf with a ridge from root to tip, bowed towards `up`."""
    r, e, up = A(*root), A(*tip), unit(up); T([r + (e - r) * s + up * bow * np.sin(np.pi * s) for s in (0, .3, .65, 1)], [w * .35, w, w * .75, .004], [t * .8, t, t * .8, .004], up, k)
def bunch(T, path, w, n, seed, out, size=.13, open_=1.):
    """Laurel laid along a path: leaves in overlapping scales with berries. out(p) = away from the wall."""
    r = np.random.default_rng(seed); P = spline(path, 12); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda s: np.array([np.interp(s * L[-1], L, P[:, i]) for i in range(3)])
    for s in (np.arange(n) + .5) / n:
        p, d = at(s), unit(at(min(1, s + .03)) - at(max(0, s - .03))); o = unit(out(p)); m = np.cross(o, d); g = w * (.45 + .55 * np.sin(np.pi * np.clip(s, .04, .96)) ** .5)
        for q in (-.95, -.35, .3, .9): q += r.uniform(-.15, .15); l = size * r.uniform(.85, 1.2); a = p + m * g * q * .6 + o * (.03 + .035 * (1 - abs(q))); leaf(T, a, a + (d * r.uniform(.7, 1) + m * q * .75 * open_) * l + o * r.uniform(-.01, .025), l * r.uniform(.24, .30), o + m * q * .6, .02)
        if r.random() < .35: yield p + o * .085 + m * g * r.uniform(-.5, .5)

def body(h=.03, light=False):
    """light: the shape for the thin mesh, letters as a flat plate at their own height; the bake puts them back as light and colour."""
    Fd = Field((-2.66, -1.14, .55), (2.66, 1.14, 5.30), h); T = lambda q, w, t=None, n=None, k=.008, **kw: Fd.add(tube(q, w, t, n, 7), k, **kw)
    x, y, z = Fd.ax[0][:, None, None], Fd.ax[1][None, :, None], Fd.ax[2][None, None]
    # die: a core, two piers with a rounded, battered front
    Fd.add(slab((-.95, -.52, 1.2), (.95, .52, 4.7)), .004)
    flare = lambda q: .05 * np.clip((2.9 - q) / .9, 0, 1) ** 2
    for s in (1, -1):
        neck = .13 * smooth(3.92, 4.10, z); d = np.abs(s * x - F(.98)) - F(.19) - flare(z) + neck; d = np.maximum(d, np.abs(y) - F(.80) - flare(z) + neck); d = np.maximum(d, np.abs(z - F(3.25)) - F(1.45)); Fd.d = np.minimum(Fd.d, d.astype(F))
        front = 1.17 - neck + (np.interp(Fd.ax[2], [1.9, 2.2, 2.9, 3.7, 4.7], [.48, .40, .30, .24, .22]).astype(F)[None, None]) * np.sqrt(np.clip(1 - (y / F(.79)) ** 2, 0, 1)); d = np.maximum(np.maximum(np.maximum(s * x - front, .9 - s * x), np.abs(y) - F(.79) + neck), np.abs(z - F(3.25)) - F(1.45)); Fd.d = np.minimum(Fd.d, (.8 * d).astype(F))
    # the stone the giants carry, and the top block with the letters in a sunk panel
    Fd.add(slab((-.90, -.93, 3.99), (.90, .93, 4.70), .015), .004); R = letters(['GRANDE·GUERRA'], 2.42, .30, fill=.94); plate = lambda R, k: (np.full_like(R[0], k), R[1]) if light else R; R = plate(R, 1)
    def sunk(X, Y, Z, _):
        for_ = 0
        for s in (-1, 1): q, k = carve(R, X, Z, s * 1.21, 5.11, .028, -s); for_ = for_ + np.where(k & (s * Y > .9), q + F(.030), 0)
        return for_
    Fd.add(slab((-1.40, -.97, 4.68), (1.40, .97, 5.23), .015), .004, disp=sunk)
    # base: chamfered block, the two stones with the hanging-square ornament, plinth with the plaque
    for s in (1, -1):
        Fd.add(slab((-1.92, -.96, .6), (1.92, .96, 1.84), .015), .004); top = [slab((-1.92 + .16 * i, -.96 + .035 * i, 1.6), (1.92 - .16 * i, .96 - .035 * i, 1.84 + .07 * i), .02) for i in range(1, 3)] if s > 0 else []; [Fd.add(q, .10) for q in top]
        Fd.add(slab((s * .70 - .29, -1.06, .6), (s * .70 + .29, 1.06, 2.04), .012), .004); lo, hi = sorted((s * 1.8, s * 2.57)); Fd.add(slab((lo, -.86, .6), (hi, .86, 1.32), .012), .004); Fd.add(slab((lo - (s < 0) * .045, -.90, 1.31), (hi + (s > 0) * .045, .90, 1.385), .02), .004); Fd.add(slab(*np.sort([(s * 2.5, -.34, 1.03), (s * 2.588, .34, 1.26)], 0), .004), .002)
        for v in (-1, 1):      # ornament: a bar from which tongues of three lengths hang
            Y = v * 1.066; b = lambda x0, x1, z0, z1: Fd.add(slab(*np.sort([(s * .70 + x0, Y - .012, z0), (s * .70 + x1, Y + .012, z1)], 0), .006), .003); b(-.19, .19, 1.89, 1.93)
            for i, l in ((-1, .34), (0, .44), (1, .34)): b(i * .125 - .04, i * .125 + .04, 1.62, 1.86); b(i * .125 - .04, i * .125 + .04, 1.62 - l * .5, 1.59)
    R = letters(['AO', 'SERVIÇO', 'DA', 'PATRIA', 'O', 'ESFORÇO', 'DA', 'GREI'], .74, 1.04, .0035, 'Arial Black.ttf', .80); R = plate(R, .7)
    for s in (1, -1):
        out = lambda p: A(s, .9 * p[1], .05); X = lambda q: s * q      # tablet
        Fd.add(slab(*np.sort([(X(1.30), -.41, 3.30), (X(1.445), .41, 4.50)], 0), .015), .006, disp=lambda a, b, c, _: np.where(s * a > 1.38, carve(R, b, c, -s * .37, 4.42, .020, s)[0], 0)); Fd.add(tube([(X(1.37), -.30, 3.32), (X(1.37), .30, 3.32)], .12, .055, (s, 0, 0)), .02)
        for v in (-1, 1):
            # volutes at the corners: a scroll on the front and one on the side, with the small shield between them
            for e, c, o in ((A(0, v, 0), A(X(1.24), v * .76, 4.50), A(s, 0, 0)), (A(s, 0, 0), A(X(1.02), v * .96, 4.50), A(0, v, 0))):
                t = np.linspace(0, 1, 26); a = np.pi / 2 - 2 * np.pi * 1.4 * t; r = .165 * (1 - .82 * t ** .8); q = c + e * .10 + e * (r * np.cos(a))[:, None] + A(0, 0, 1) * (r * np.sin(a))[:, None]; T(np.vstack([[c - e * .16 + (0, 0, .150)], [c - e * .02 + (0, 0, .170)], q]), np.r_[.10, .11, .11 + 0 * t], np.r_[.026, .030, .032 - .012 * t], _nrm(q, c + e * .10), k=.008); Fd.add(ell(c + e * .10 + o * .07, .045), .006)
            n = unit((s * .8, v * .75, .12)); c = A(X(1.10), v * .74, 4.28) + n * .10; w = np.cross((0, 0, 1), n); T([c + (0, 0, .24), c + (0, 0, .08), c - (0, 0, .10), c - (0, 0, .26)], [.155, .160, .125, .015], [.05, .06, .055, .02], n, .02); T([c + n * .045 + (0, 0, .2), c + n * .055 - (0, 0, .24)], .012, k=.05)
            g = np.random.default_rng(5 + v)      # oak leaves behind it, on both faces of the corner
            for i in range(16): f = i % 2; p = A(X(1.18), v * g.uniform(.45, .66), g.uniform(4.0, 4.5)) if f else A(X(g.uniform(.88, 1.05)), v * .81, g.uniform(4.0, 4.5)); o = A(s, 0, 0) if f else A(0, v, 0); a = g.uniform(-2.6, -.5); d = np.cross(o, (0, 0, 1)) * np.cos(a) + A(0, 0, np.sin(a)); leaf(T, p + o * .02, p + d * .13 + o * .03, .034, o, .03)
            Fd.add(ell((X(1.22), v * .80, 3.86), .085), .015); b = [*bunch(T, [(X(1.20), v * .82, 3.80), (X(1.22), v * .84, 3.45), (X(1.22), v * .85, 3.06)], .12, 9, 20 + v, lambda p: A(s, v, .1), .16, .7)]      # rose and the spray that hangs from it
            b += bunch(T, [(X(1.24), v * .74, 3.80), (X(1.35), v * .58, 3.36), (X(1.44), v * .34, 3.05), (X(1.48), 0, 2.94)], .15, 9, 30 + v, out, .21)
            for p in b: Fd.add(ell(p, .024), .006)
        for i in range(9):      # shell of leaves over the tablet, under the block and in front of it
            a = (i - 4) / 4; T([(X(1.40), a * .10, 4.46), (X(1.50), a * .17, 4.60), (X(1.55), a * .25, 4.76 - .10 * a * a), (X(1.60), a * .31, 4.79 - .17 * a * a)], [.03, .042, .044, .012], [.02, .022, .02, .01], (s, 0, .5), .01)
        for v in (-1, 1): t = np.linspace(0, 1, 18); a = np.pi / 2 - 2 * np.pi * 1.3 * t; r = .11 * (1 - .8 * t); q = A(X(1.45), v * .27, 4.55) + A(0, v, 0) * (r * np.cos(a))[:, None] + A(0, 0, 1) * (r * np.sin(a))[:, None]; T(q, .085, .028 - .008 * t, _nrm(q, A(X(1.45), v * .27, 4.55)), .008)
        palms(Fd, T, s)
    return Fd
def _nrm(q, c):
    """Thickness direction of a scroll: away from its eye, with the straight lead-in pointing up."""
    d = np.asarray(q) - c; d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9); return np.vstack([[(0, 0, 1)], [(0, 0, 1)], d])[-len(q) - 2:] if len(q) == 26 else d
def palms(Fd, T, s):
    """Bronze palm and laurel: a heap that leans against the base, bay leaves over it, long feathered palm leaves fanned out on top."""
    g = np.random.default_rng(3); up = A(0, 0, 1); c, e = A(s * 1.94, 0, 1.42), A(s * .46, .72, .42); Fd.add(ell(c, .86 * e), .03)
    def on(a, q): n = A(np.cos(a) * np.cos(q), np.sin(a) * np.cos(q), np.sin(q)); return c + n * e, unit(n / e)      # point of the heap and its normal; a = 0 to the front
    for i in range(85):
        p, n = on(g.uniform(-1.6, 1.6), g.uniform(.0, 1.3)); d = unit(A(s * g.uniform(.0, 1), g.normal(0, .8), g.uniform(-.9, .1))); d = unit(d - n * (d @ n)); leaf(T, p - n * .03, p + d * g.uniform(.17, .25) + n * g.uniform(-.01, .07), g.uniform(.040, .055), n, .03, .015)
    for i in range(8):
        a = (i - 3.5) * .40 + g.uniform(-.1, .1); P = np.array([on(a, q)[0] + on(a, q)[1] * (.05 + .02 * (i % 2)) for q in np.linspace(1.25, .05, 7)]); P[-1] += A(s * np.cos(a), np.sin(a), 0) * .08; T(P, .014, k=.01); u = np.linspace(0, 1, 7)
        for t in np.linspace(.06, .97, 11):
            p = np.array([np.interp(t, u, P[:, j]) for j in range(3)]); d = unit(P[min(6, int(t * 6) + 1)] - P[int(t * 6)]); n = unit((p - c) / e); m = np.cross(n, d); l = .22 * np.sin(np.pi * (.20 + .70 * t))
            for v in (-1, 1): leaf(T, p, p + d * l * .75 + m * v * l * .75 + n * .015, .027, n, .015, .012, .005)
BRONZE = lambda p: ((np.abs(p[:, 0]) > np.where(p[:, 2] > 1.86, 1.78, 1.937)) & (p[:, 2] > 1.392)) | ((np.abs(p[:, 0]) > 2.574) & (np.abs(p[:, 1]) < .345) & (p[:, 2] > 1.025) & (p[:, 2] < 1.265))      # palms and plaque

def crest(h=.03):
    """x outwards from the axis, y to the left of somebody looking out, z as everywhere."""
    Fd = Field((2.35, -1.56, .10), (3.62, 1.56, 1.46), h); T = lambda q, w, t=None, n=None, k=.008, **kw: Fd.add(tube(q, w, t, n, 7), k, **kw); o = A(1, 0, 0)
    Fd.add(slab((2.3, -1.52, .0), (WALL, 1.52, .58), .012), .003); T([(2.86, -1.45, .56), (2.86, 1.45, .56)], .27, .23, (0, 0, 1), .01); Fd.add(slab((2.3, -.98, .5), (2.80, .98, 1.07), .015), .004)
    for v in (-1, 1):
        x, y, z = Fd.ax[0][:, None, None], np.abs(Fd.ax[1][None, :, None] - F(v * .40)), Fd.ax[2][None, None]; wide = np.interp(Fd.ax[2], [.21, .24, .30, .40, .52, .66, .80, 1.2], [.0, .055, .12, .19, .243, .273, .285, .285]).astype(F)[None, None]; face = HANG - .035 - .35 * y * y; d = np.maximum(np.maximum((y - wide) * .75, z - F(1.01)), np.maximum(x - face, F(WALL - .1) - x)); k = np.maximum(.02 - np.abs(Fd.d - d), 0) / .02; Fd.d = (np.minimum(Fd.d, d) - k * k * .005).astype(F)      # heater shield, a little hollow towards its edges
        g = np.random.default_rng(9 + v); C = A(WALL + .02, v * .66, .98)
        for i in range(38):      # laurel fans up over the shield and out past its edge
            a = np.radians(g.uniform(-75, 165)); d = A(g.uniform(-.1, .25), v * np.cos(a), np.sin(a) * .62); p = C + d * g.uniform(.02, .20) + A(g.uniform(-.05, .12), -v * .10 * (a > 1.6), .0); leaf(T, p, p + d * .27, .046, o + d * .4, .035, .016)
    T([(HANG, 0, .20), (HANG, 0, .30), (HANG, 0, .62), (HANG, 0, 1.05)], [.012, .12, .07, .075], [.02, .05, .045, .05], o, .01); T([(HANG + .045, 0, .24), (HANG + .05, 0, .8)], .010, k=.03); Fd.add(slab((HANG - .07, -.17, 1.03), (HANG + .06, .17, 1.11), .02), .01)      # sword, point down
    for z_, r in ((1.13, .055), (1.19, .062), (1.25, .055), (1.33, .058)): Fd.add(ell((HANG, 0, z_), (r, r, .050)), .012)
    for i in range(6): a = (i - 2.5) * .5; leaf(T, (HANG + .04, 0, 1.0), (HANG + .06, np.sin(a) * .13, 1.0 - np.cos(a) * .17), .03, o, .02)
    return Fd

class steps:
    """Octagon slab, four arms of two curved steps, two podiums. mesh() -> vertices, faces (outside counter-clockwise)."""
    def __init__(s, h=0, arc=9, n=3, q=.012): s.arc, s.n, s.q = arc, n, q      # rim points, points along a side, chamfer (0 for far)
    def mesh(s):
        V, Q = [], []
        def add(v, f): k = len(V); V.extend(map(tuple, v)); Q.extend([[i + k for i in q] for q in f])
        w = (np.arange(8) + .5) * np.pi / 4; o = lambda r, z: [(r * np.cos(a), r * np.sin(a), z) for a in w]; ring = lambda i: [[i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j] for j in range(8)]
        add(o(SLAB, -.95) + o(SLAB, -.02) + o(SLAB - .02, 0) + o(2.4, .27), ring(0) + ring(1) + ring(2))
        side = [(4.57, 2.38), (4.26, 2.12), (3.53, 1.57), (2.98, 1.33), (2.5, 1.26)], [(4.43, 1.67), (4.0, 1.28), (3.47, .98), (2.9, .92), (2.0, .90)]; prof = ([4.4, 5.2], [.60, .43]), ([2.5, 4.73], [.955, .64])
        for a in range(4):
            c, d = [(1, 0), (0, 1), (-1, 0), (0, -1)][a]
            for S, (R, H), foot in zip(side, prof, (lambda r: rise(r) - .03, lambda r: float(np.interp(r, [2.5, 5.2], [.86, .43])) - .14)):
                E = spline([(x, y) for x, y in S[::-1]], s.n); n = len(E); r_ = float(np.hypot(*E[-1])); b = np.arctan2(E[-1][1], E[-1][0]); rim = [(r_ * np.cos(t), r_ * np.sin(t)) for t in np.linspace(b, -b, s.arc)][1:-1]; P = [*map(tuple, E * (1, 1)), *rim, *[(x, -y) for x, y in E[::-1]]]; top = lambda p: float(np.interp(np.hypot(*p), [2.5, r_], [H[0] + (0 if S is side[1] else .27), H[1]]))
                m = len(P); q = s.q; c0 = np.mean(P, 0); inn = [tuple(np.array(p) - q * unit(np.array(p) - c0)) for p in P]; v = [(*p, foot(np.hypot(*p))) for p in P] + [(*p, top(p) - q) for p in P] + [(*p, top(p)) for p in inn]
                f = [[(i + 1) % m, i, m + i, m + (i + 1) % m] for i in range(m - 1)] + [[m + (i + 1) % m, m + i, 2 * m + i, 2 * m + (i + 1) % m] for i in range(m - 1)] + [[2 * m + i + 1, 2 * m + i, 2 * m + m - 1 - i, 2 * m + m - 2 - i] for i in range(m // 2 - 1)] + [[2 * m + m // 2 + 1, 2 * m + m // 2, 2 * m + m // 2 - 1]] * (m % 2)      # pairs across the top; an odd corner is left over at the rim
                once = {}; [once.__setitem__(frozenset(e), once.get(frozenset(e), 0) + 1) for g in f for e in zip(g, g[1:] + g[:1])]; assert not any(k == 1 and min(e) >= 2 * m and max(e) < 3 * m and abs(max(e) - min(e)) not in (1, m - 1) for e, k in once.items()), 'open top'
                add([(x * c - y * d, x * d + y * c, z) for x, y, z in v], f)
        for v in (-1, 1):
            y0, y1 = sorted((v * .5, v * 2.89)); q = s.q * 1.25; B = [(-.87, y0), (.87, y0), (.87, y1), (-.87, y1)]; add([(x, y, .5) for x, y in B] + [(x, y, 1.28 - q) for x, y in B] + [(x - np.sign(x) * q, y - np.sign(y - (y0 + y1) / 2) * q, 1.28) for x, y in B], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i] for i in range(4)] + [[8, 9, 10, 11]])
        return np.array(V), Q
class crests:
    """The four pairs of shields in their places, for previews."""
    def __init__(s, h=.03): s.h = h
    def mesh(s):
        v, f = map(np.asarray, crest(s.h).mesh()); V = []
        for i in range(4): a = (i + .5) * np.pi / 2; V.append(np.column_stack([v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a), v[:, 2]]))
        return np.concatenate(V), np.concatenate([f + i * len(v) for i in range(4)])
if __name__ == '__main__':
    v, f = steps().mesh(); n = 0      # self-check: closed volume positive, all faces turned out at the slab's rim
    for q in f: a = v[q]; n += sum(np.dot(a[0], np.cross(a[i], a[i + 1])) for i in range(1, len(q) - 1)) / 6
    print('steps', sum(len(q) - 2 for q in f), 'triangles', v.min(0), v.max(0)); assert n > 0 and v[:, 2].max() < 1.3
