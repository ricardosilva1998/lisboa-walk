# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floor pictures of the square, cut stone by stone with the tool of parts/avenida/tex.py (imported, never edited); drawn after photos 117, 878 (looked at only).
maze = the woven bands of the obelisk's island: narrow light bands in three directions that run close beside each other, bend, hook and cross.
uv run -q --with numpy --with pillow --with scipy python parts/restauradores/paving.py [maze] [ship] [slab] [ribbon] [--small]      slab: also the wall blocks and the road without gutters"""
import importlib.util, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('avenida_tex', HERE.parent / 'avenida/tex.py'); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T); T.TEX = HERE / 'tex'
STEP, COLS, ROWS, BAND, GAP = .29, 16, 20, .070, .045                      # distance of the grid's points, their number in one repeat, half width of a band, dark line beside a band that lies on top
TILE = (STEP * COLS, STEP * ROWS * 3 ** .5 / 2)                            # one repeat, metres
def weave(seed=878, rounds=260):
    """One repeat of the weave as edges of a triangular grid: every point has one band through it (a straight piece, a bend or a hook) or two that cross. Found by chance steps that keep all bands closed; points left empty, sharp hooks and too many bends cost."""
    r = np.random.default_rng(seed); D = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]; on = np.zeros((COLS, ROWS, 6), bool)
    def to(i, j, d): a, b = i + D[d][0], j + D[d][1]; return (a + ROWS // 2 * (b // ROWS)) % COLS, b % ROWS      # the repeat is a rectangle: one repeat up is half its rows to the right
    for i in range(COLS):
        for j in range(ROWS): on[i, j, [1, 4]] = True
    cost = {}
    for m in range(64):
        d = [k for k in range(6) if m >> k & 1]; n = len(d)
        if n == 0: c = 5.
        elif n == 2: g = min((d[1] - d[0]) % 6, (d[0] - d[1]) % 6); c = {1: 1.5, 2: .36, 3: .40 if 1 not in d else .26}[g]
        elif n == 4: c = .30 if all((k + 3) % 6 in d for k in d) else 4.
        else: c = 9.
        cost[m] = c
    code = lambda p: sum(1 << k for k in range(6) if on[p][k]); tris = [(i, j, s) for i in range(COLS) for j in range(ROWS) for s in (0, 1)]
    for step in range(rounds):
        heat = .9 * (1 - step / rounds) ** 1.5 + .02
        for n in r.permutation(len(tris)):
            i, j, s = tris[n]; a = (i, j); d = (0, 1) if s == 0 else (1, 2); b, c = to(i, j, d[0]), to(i, j, d[1]); P = (a, b, c); was = sum(cost[code(p)] for p in P)
            def flip():
                for p, q, k in ((a, b, d[0]), (a, c, d[1]), (b, c, (d[0] + 2) % 6)): assert to(*p, k) == q; on[p][k] ^= True; on[q][(k + 3) % 6] ^= True
            flip(); now = sum(cost[code(p)] for p in P)
            if now > was and r.random() > math.exp((was - now) / heat): flip()
    bad = sum(code((i, j)) and cost[code((i, j))] >= 4 or not code((i, j)) for i in range(COLS) for j in range(ROWS)); return on, bad
def maze():
    on, bad = weave(); assert bad < 4, bad; k = T.PX; at = lambda i, j: np.array([STEP * (i + j / 2), STEP * j * 3 ** .5 / 2]); u = [np.array([math.cos(a * math.pi / 3), math.sin(a * math.pi / 3)]) for a in range(6)]; W, H = TILE; low, top = [], []; r = np.random.default_rng(5)
    def ribbon(p, a, b, w):
        """Band through p from the middle of side a to the middle of side b, corner cut as the pavers do."""
        A_, B_ = p + u[a] * STEP * .502, p + u[b] * STEP * .502
        if (a - b) % 6 == 3: q = [A_, B_]
        else: e = STEP * (.16 if (a - b) % 6 in (2, 4) else .30); q = [A_, p + u[a] * e, p + u[b] * e, B_]
        L, R = [], []
        for n in range(len(q)):
            s, t_ = (q[n] - q[n - 1] if n else q[1] - q[0]), (q[n + 1] - q[n] if n < len(q) - 1 else q[-1] - q[-2]); s, t_ = s / np.linalg.norm(s), t_ / np.linalg.norm(t_); m = np.array([-s[1] - t_[1], s[0] + t_[0]]); m /= np.linalg.norm(m); m *= w / float(m @ np.array([-s[1], s[0]])); L.append(q[n] + m); R.append(q[n] - m)
        return [tuple(z * k) for z in L + R[::-1]]
    for i in range(COLS):
        for j in range(ROWS):
            d = [n for n in range(6) if on[i, j, n]]; c = at(i, j)
            for x in range(-3, 3):
                for y in (-1, 0, 1):
                    p = c + (x * W, y * H) + (-W / 2, -H / 2) + (.03, .05)
                    if abs(p[0]) > W / 2 + STEP or abs(p[1]) > H / 2 + STEP: continue
                    if len(d) == 2: low.append({'off': ribbon(p, *d, BAND)})
                    elif len(d) == 4:
                        o = sorted(d[:2], key=lambda n: (n != 1) if (i * 7 + j * 3) % 5 else n == 1); low.append({'off': ribbon(p, o[1], o[1] + 3, BAND)}); g = ribbon(p, o[0], o[0] + 3, BAND + GAP); top += [g, {'off': ribbon(p, o[0], o[0] + 3, BAND)}]
    X, Y = W * k, H * k; return [[(-X, -Y), (X, -Y), (X, Y), (-X, Y)]] + low + top      # dark stone, light bands, then those that lie on top
def tidy(mask):
    """No crumbs: light pieces under 90 cm2, left between two crossings, become dark."""
    from scipy import ndimage as nd
    def f(*a): b = mask(*a); l, n = nd.label(np.pad(b, 40, mode='wrap') < .5); s = np.bincount(l.ravel()); small = s * (a[1] / a[3]) ** 2 < .009; small[0] = False; b = b.copy(); b[small[l][40:-40, 40:-40]] = b.max(); return b
    return f
def ship():
    """Lisbon's ship with its two ravens above the waves, 7 x 7 m, dark on light (photo 36), drawn in metres round the middle, mast up."""
    k = T.PX; P = lambda *q: [(x * k, y * k) for x, y in q]; dense = lambda q: np.concatenate([np.linspace(u, v, max(2, int(np.hypot(*(v - u)) / .01))) for u, v in zip(q, q[1:])]); L = lambda q, w: (lambda d: (d * k, np.full(len(d), w * k)))(dense(np.array(q, float))); both = lambda f: [f(g) for g in (-1, 1)]; s = np.linspace(-1, 1, 60)
    wave = lambda y, w, x0, x1: P(*[(x, y + w / 2 + .09 * math.sin(x * 2.9 + .6)) for x in np.linspace(x0, x1, 60)], *[(x, y - w / 2 + .09 * math.sin(x * 2.9 + .6)) for x in np.linspace(x1, x0, 60)])
    hull = lambda r, d: [(r * v, -d * math.sqrt(max(1 - abs(v) ** 2.3, 0)) - .35) for v in s]; out = [wave(-2.9, .62, -3.2, 3.2), wave(-2.0, .40, -2.9, 2.9), wave(-1.15, .30, -2.75, -1.75), wave(-1.15, .30, 1.65, 2.75)]
    out += [L(hull(2.02, 1.12), .10), L(hull(1.78, .80), .15), L(hull(1.62, .50), .12), L([(-1.5, -.42), (0, -.62), (1.5, -.42)], .07)]; out += [P((-.17, -.55), (.17, -.55), (.075, 2.75), (-.075, 2.75)), P((.12, 2.60), (.95, 2.66), (.95, 2.74), (.12, 2.74)), L([(-1.62, 2.02), (1.62, 2.02)], .12)]
    out += [L([(g * (.14 + .37 * i + .37 * t), 1.98 - .17 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], .07) for g in (-1, 1) for i in range(4)] + [L([(g * .1, 1.9), (g * x, y)], .045) for g in (-1, 1) for x, y in ((1.0, -.42), (1.32, -.38), (1.62, -.32))] + both(lambda g: L([(g * 1.4, 1.95), (g * .2, -.4)], .05))
    for g in (-1, 1):                                                 # the ravens on bow and stern, looking at the mast
        q = lambda *v: P(*[(g * (2.02 - x), y + .02) for x, y in v]); out += [q((.62, .52), (.42, .60), (.30, .66), (.12, .62), (-.15, .44), (-.55, .22), (-.95, .04), (-.55, .06), (-.35, -.02), (-.05, .08), (.18, .24), (.30, .42)), L([(g * 1.95, .12), (g * 1.93, -.16)], .05), L([(g * 1.82, .16), (g * 1.80, -.14)], .05)]
    return out + [{'off': L([(.70, -.05), (2.0, -1.36)], .30)}, L([(.75, -.12), (1.45, -.80)], .10), P((1.30, -.80), (1.58, -.64), (2.22, -1.42), (1.80, -1.55))]      # steering oar
def ribbon():
    """The north strip (photo 274): broad dark bands frame fields 6.5 x 3 m, each filled with a rosette between two leaf scrolls. 7 x 7 m a repeat, drawn in metres round the middle."""
    k = T.PX; out = []
    def stroke(q, r0, r1): q = np.array(q, float); d = np.concatenate([np.linspace(u, v, max(2, int(np.hypot(*(v - u)) / .012))) for u, v in zip(q, q[1:])]); out.append(([tuple(p * k) for p in d], list(np.linspace(r0, r1, len(d)) * k)))
    def box_(x0, x1, y0, y1): out.append([(x * k, y * k) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    for x in (-3.5, 3.5): box_(x - .20, x + .20, -3.5, 3.5)
    for y in (-3.5, 0, 3.5): box_(-3.5, 3.5, y - .20, y + .20)
    for cy in (-1.75, 1.75):
        ring = lambda r, x=0.: [(x + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, math.tau, 61)]
        stroke(ring(.82), .075, .075); stroke(ring(.13), .10, .10)
        for i in range(8): a = i * math.tau / 8; c, s = math.cos(a), math.sin(a); u = np.linspace(0, 1, 12); [stroke([(c * (.22 + .46 * t) - s * g * .15 * math.sin(math.pi * t), cy + s * (.22 + .46 * t) + c * g * .15 * math.sin(math.pi * t)) for t in u], .05, .045) for g in (-1, 1)]
        for g in (-1, 1):                                              # scroll: from the rosette outwards, rolled in at the end, a smaller curl going the other way
            curl = lambda x, y, r, a0, turn, to=.22: [(g * (x + (r * (1 - (1 - to) * t)) * math.cos(a0 + turn * t)), cy + (r * (1 - (1 - to) * t)) * math.sin(a0 + turn * t)) if False else (g * (x + r * (1 - (1 - to) * t) * math.cos(a0 + turn * t)), cy + y + r * (1 - (1 - to) * t) * math.sin(a0 + turn * t)) for t in np.linspace(0, 1, 50)]
            for m in (1, -1):
                q = [(x, cy + m * (y - cy)) for x, y in curl(1.95, .28, .68, -math.pi / 2, math.tau * 1.3)]; stroke([(g * .9, cy + m * .06), (g * 1.35, cy - m * .30), q[0]] if g > 0 else [(g * .9, cy + m * .06), (g * 1.35, cy - m * .30), q[0]], .06, .12); stroke(q, .13, .05)
                q = [(x, cy + m * (y - cy)) for x, y in curl(2.78, .62, .36, math.pi, -math.tau * 1.1)]; stroke(q, .09, .04)
                for x, y, a in ((1.45, .72, 1.0), (2.45, 1.02, .3), (3.0, .20, -.3)): stroke([(g * x, cy + m * y), (g * (x + .26 * math.cos(a)), cy + m * (y + .26 * math.sin(a)))], .10, .015)
            stroke([(g * 2.55, cy), (g * 3.05, cy)], .11, .02)
    return out
def slabs(name, W, w, row, long, white, joint, seed):
    """Sawn limestone: rows `row` m high, stones `long` (shortest, longest) m, W x W m a repeat; every stone its own tone, soft stains, grey joints."""
    from scipy import ndimage as nd
    r = np.random.default_rng(seed); n = round(W / row); y, x = (np.mgrid[0:w, 0:w] + .5) * W / w; N = np.zeros((w, w), int); D = np.full((w, w), 9.); k = 0; j = np.minimum((y / row).astype(int), n - 1); D = np.minimum(y - j * row, (j + 1) * row - y)
    for i in range(n):
        m = max(2, round(W / (sum(long) / 2))); s = r.uniform(*long, m); s *= W / s.sum(); e = np.cumsum(s) - s[0] * (.5 if i % 2 else 0) - s[0] * .3; q = j == i; X = x[q]; b = np.searchsorted(e, X) % m; N[q] = k + b; D[q] = np.minimum(D[q], np.abs((X[:, None] - e[None] + W / 2) % W - W / 2).min(1)); k += m
    f = lambda s: (lambda a: a / a.std())(nd.gaussian_filter(r.normal(0, 1, (w, w)).astype(np.float32), s, mode='wrap')); v, h = r.normal(0, 1, (2, k)); a, b, g = f(w / 14), f(w / 60), f(1.); g2 = np.clip((D - .003) / .004, 0, 1)[..., None]
    c = np.array(white) * (1 + .055 * v[N] + .045 * a + .035 * b + .05 * g)[..., None] * np.stack([1 + .012 * h[N], 1 + 0 * a, 1 - .02 * h[N]], -1); c = c * (1 - .22 * np.clip(a + .6 * b - .9, 0, 1))[..., None]; c = np.array(joint) * (1 + .1 * g)[..., None] * (1 - g2) + c * g2
    z = np.clip(D / .008, 0, 1) * .0025 + .00025 * g + .0004 * b; px = 2 * W / w; gx, gy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / px, (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / px; q = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); T.write(name, c, np.stack([-gx * q, gy * q, q], -1), np.clip(.72 + .05 * f(4), .5, .95), f'{k} slabs')
def sett():
    """Rossio's stone road without its mossy gutter, which showed as a dark line across the Largo every 3.75 m: that strip is covered with three other rows of the same picture."""
    from PIL import Image
    for a, b in (('base', 'c'), ('normal', 'n')):
        im = np.array(Image.open(HERE.parent / f'road/tex/sett_{a}.webp').convert('RGB')); h, w = im.shape[:2]; r = h / 12; p, q, s = round(2 * r), round(3 * r), round(6 * r); im[p:q] = np.roll(im[s:s + q - p], w // 6, 1); Image.fromarray(im).resize((2048, 1024), Image.LANCZOS).save(T.TEX / f'sett_{b}.webp', quality=84, method=5)
def worn(c, N, D, B, n):
    """Old paving: soft dirt, moss in some joints, a few stones sunk (dark, dirt over them) or replaced (their own tone)."""
    from scipy import ndimage as nd
    r = np.random.default_rng(1886); h, w = N.shape; f = lambda s: (lambda a: a / a.std())(nd.gaussian_filter(r.normal(0, 1, (h, w)).astype(np.float32), s * w / 2048, mode='wrap')); far = (D < .004)[..., None]; pick = r.random(n)[N][..., None]
    c = np.where((B < .5)[..., None], c * [1.04, 1.09, 1.23], c)                # the Avenida's light stone has turned yellower since; the square keeps its own
    c = np.where(pick < .014, c * .5 + np.array([.012, .011, .008]), c); c = np.where((pick > .982) & (B < .5)[..., None], c * [1.16, 1.18, 1.24], c); c = np.where((pick > .982) & (B > .5)[..., None], c * [1.5, 1.42, 1.32], c)
    dirt = np.clip(.5 + .5 * f(110) + .22 * f(28), 0, 1)[..., None]; c = c * (1 - .13 * dirt * np.array([.95, 1, 1.05])); moss = np.clip(f(120) + .5 * f(18) - 1.25, 0, .8)[..., None]
    return np.where(far, c * (1 - moss) + np.array([.036, .043, .021]) * moss, c)
def dirt(P):
    """How dark the pavement is at a place, for the floor's points: broad soft patches 6 to 25 m wide that no repeat of the picture shows."""
    x, y = P[..., 0], P[..., 1]; s = np.sin; a = s(x * .31 + 1.7 * s(y * .11)) + s(y * .27 + 1.3 * s(x * .17 + 2)) + .8 * s(x * .71 - y * .53 + s(y * .4)) + .6 * s(x * .9 + y * 1.1); k = np.clip(.5 + .24 * a, 0, 1)[..., None]
    return 1 - k * np.array([.17, .175, .185])
def emblem(w):
    """The ship laid into the ordinary pavement: outside its dark lines this picture is the field's own, stone for stone at the same place on the ground, so no edge can show."""
    from PIL import Image; from scipy import ndimage as nd; from floor import SHIP, AXIS, SIDE
    T.paint('ship', ship(), 7, 7, w, w, 11); away = nd.distance_transform_edt(T.mask(ship(), 7, 7, w, w) < .5) * 7 / w; o = np.array(SHIP.centroid.coords[0]); v, u = np.mgrid[0:w, 0:w]; u, v = (u + .5) / w - .5, .5 - (v + .5) / w; q = (o + 7 * (u[..., None] * np.array(AXIS) + v[..., None] * np.array(SIDE))) / 3
    R = np.array([[AXIS[0], AXIS[1]], [SIDE[0], SIDE[1]]])                    # a slope along the ground's axes, seen along the ship's
    for s in 'cnr':
        F = np.asarray(Image.open(HERE / 'tex/field_c.webp' if s == 'c' else HERE.parent / f'avenida/tex/field_{s}.webp').convert('RGB'), np.float32); h = F.shape[0]; at = [((1 - q[..., 1]) % 1) * h - .5, (q[..., 0] % 1) * h - .5]; g = np.stack([nd.map_coordinates(F[..., i], at, order=1, mode='grid-wrap') for i in range(3)], -1)
        if s == 'n': g[..., :2] = (g[..., :2] - 127.5) @ R.T + 127.5
        f = HERE / f'tex/ship_{s}.webp'; im = Image.open(f).convert('RGB'); size = im.size; own = np.asarray(im.resize((w, w), Image.BILINEAR), np.float32); k = np.clip((away - .012) / .02, 0, 1)[..., None]; Image.fromarray(np.clip(own * (1 - k) + g * k + .5, 0, 255).astype('u1')).resize(size, Image.BOX).save(f, quality=dict(c=84, n=78, r=70)[s], method=5)
if __name__ == '__main__':
    q = 2 if '--small' in sys.argv else 1; which = [a for a in sys.argv[1:] if a[0] != '-'] or ['maze']; T.TEX.mkdir(exist_ok=True)
    if 'ship' in which: emblem(2048 // q)
    if 'ribbon' in which: T.paint('ribbon', ribbon(), 7, 7, 2048 // q, 2048 // q, 3)
    if 'slab' in which: slabs('slab', 4.8, 1024 // q, .60, (.55, 1.15), (.47, .435, .385), (.19, .17, .145), 189); slabs('block', 2.4, 512 // q, .48, (1.1, 1.3), (.66, .635, .575), (.27, .255, .225), 274); sett()
    if 'maze' in which:
        write, mask, stones = T.write, T.mask, T.stones; T.mask = tidy(mask); cut = {}
        def keep(*a, **k): cut['s'] = stones(*a, **k); return cut['s']
        T.stones = keep; T.write = lambda n, c, *a: write(n, worn(c + np.array([.037, .052, .057]) * np.exp(-c / .12), *cut['s']), *a)      # the square's dark stone is a cool grey, not black
        T.paint('maze', maze(), *TILE, 2048 // q, 2048 // q, 7); T.write, T.mask, T.stones = write, mask, stones
