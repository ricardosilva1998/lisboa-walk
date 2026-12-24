# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All images of the part, made with numpy inside Blender. Evergreen leaves, paint, glass and stone are generated; jacaranda fronds
and bark start from the CC0 Poly Haven jacaranda in assets/ (see assets/README.md), regraded to the photos."""
import pathlib
import numpy as np
try: import bpy
except ImportError: bpy = None
HERE = pathlib.Path(__file__).resolve().parent
TEX, PH = HERE / 'tex', HERE.parent.parent / 'assets' / 'polyhaven-jacaranda' / 'textures'

# ---------- small image kit ----------
lin = lambda s: np.where(s <= .04045, s / 12.92, ((np.maximum(s, 0) + .055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 0) ** (1 / 2.4) - .055)
def save(name, a, q=88):
    """a: HxWx3/4 floats 0..1 as displayed (top row first)."""
    h, w = a.shape[:2]; p = TEX / name; alpha = a.shape[2] == 4
    im = bpy.data.images.new(name, w, h, alpha=alpha, is_data=True); im.alpha_mode = 'CHANNEL_PACKED'; px = np.ones((h, w, 4), np.float32); px[..., :a.shape[2]] = np.clip(a, 0, 1)
    im.pixels.foreach_set(px[::-1].ravel())
    sc = bpy.data.scenes.new('t'); sc.view_settings.view_transform = 'Raw'; r = sc.render.image_settings   # raw values in, raw values out
    r.file_format = 'WEBP' if name.endswith('webp') else 'JPEG'; r.color_mode = 'RGBA' if alpha else 'RGB'; r.quality = q
    im.save_render(str(p), scene=sc, quality=q); bpy.data.scenes.remove(sc); bpy.data.images.remove(im)
def load(p):
    im = bpy.data.images.load(str(p)); im.colorspace_settings.name = 'Non-Color'
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1, :, :3].copy()
def noise(rng, h, w, fy, fx, octaves=1):
    """Tileable noise, about fy x fx features across the image, 0 mean, unit std."""
    f = np.fft.rfft2(rng.standard_normal((h, w))); y = np.fft.fftfreq(h)[:, None] * h; x = np.fft.rfftfreq(w)[None] * w; out = 0
    for o in range(octaves):
        r = np.hypot(y / (fy * 2 ** o), x / (fx * 2 ** o)); n = np.fft.irfft2(f * np.exp(-r * r), s=(h, w)); out = out + n / n.std() * .55 ** o
    return ((out - out.mean()) / out.std()).astype(np.float32)
def normal(hgt, k):
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * k; dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * k
    n = np.stack([-dx, dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5
ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) else t)
C = lambda *v: np.array(v, np.float32) / 255

def rough(name, r, q=60): r = np.clip(r, 0, 1); save(name, np.dstack([np.ones_like(r), r, np.zeros_like(r)]), q)   # glTF layout: roughness in G, metal in B, so the file goes into the GLB as it is

# ---------- leaves ----------
class Sheet:
    """Canvas at 2x size: colour, alpha, normal; stamps leaf shapes back to front."""
    def __init__(s, w, h): s.w, s.h = w * 2, h * 2; s.c = np.zeros((s.h, s.w, 3), np.float32); s.a = np.zeros((s.h, s.w), np.float32); s.n = np.zeros((s.h, s.w, 3), np.float32); s.n[..., 2] = 1
    def leaf(s, x, y, ang, L, W, col, tilt=(0, 0), point=1.0, rib=.25):
        x, y, L, W = x * 2, y * 2, L * 2, W * 2; ca, sa = np.cos(ang), np.sin(ang); r = L * .5 + W + 2; mx, my = x + ca * L / 2, y + sa * L / 2
        x0, x1, y0, y1 = max(0, int(mx - r)), min(s.w, int(mx + r) + 1), max(0, int(my - r)), min(s.h, int(my + r) + 1)
        if x0 >= x1 or y0 >= y1: return
        Y, X = np.mgrid[y0:y1, x0:x1] + .5; X = X - x; Y = Y - y; u = (X * ca + Y * sa) / L; v = (-X * sa + Y * ca)
        uc = np.clip(u, 0, 1); hw = W * .5 * np.sin(np.pi * uc ** (.75 * point)) ** (.8 if point <= 1 else .9) + 1e-6
        m = (u > 0) & (u < 1) & (np.abs(v) < hw); t = v / hw
        shade = 1 + .10 * np.sign(v) + rib * np.exp(-(v / (W * .05 + .6)) ** 2) - .12 * np.abs(t) ** 3 + .06 * np.sin(u * 40 + np.abs(t) * 6)
        s.c[y0:y1, x0:x1][m] = (col * shade[..., None])[m]; s.a[y0:y1, x0:x1][m] = 1
        side = np.sign(v) * .28; nx = -sa * side + tilt[0]; ny = ca * side + tilt[1]
        N = np.stack([nx, -ny, np.ones_like(nx)], -1); s.n[y0:y1, x0:x1][m] = N[m]
    def stem(s, pts, w0, w1, col):
        pts = np.asarray(pts, float)
        for i in range(len(pts) - 1):
            d = pts[i + 1] - pts[i]; L = np.hypot(*d); w = w0 + (w1 - w0) * i / len(pts); n = max(1, int(L))
            for k in range(n + 1):
                p = (pts[i] + d * k / n) * 2; r = w; x0, x1, y0, y1 = (max(0, int(v)) for v in (p[0] - r, p[0] + r + 1, p[1] - r, p[1] + r + 1)); s.c[y0:y1, x0:x1] = col; s.a[y0:y1, x0:x1] = 1
    def out(s):
        d = lambda q: q.reshape(s.h // 2, 2, s.w // 2, 2, -1).mean((1, 3)); a = d(s.a[..., None]); c = d(s.c * s.a[..., None]) / np.maximum(a, 1e-4); n = d(s.n)
        return c, a[..., 0], n / np.linalg.norm(n, axis=-1, keepdims=True)
def bleed(c, a, rounds=10):
    """Push leaf colour outwards into the empty pixels (pull-push), so mipmaps and filtering show no halo."""
    w = (a > .5).astype(np.float32); pyr = [(c * w[..., None], w)]
    while min(pyr[-1][1].shape) > 1:
        q, v = pyr[-1]; h, k = v.shape; pyr.append((q.reshape(h // 2, 2, k // 2, 2, 3).sum((1, 3)), v.reshape(h // 2, 2, k // 2, 2).sum((1, 3))))
    q, v = pyr[-1]; cur = q / np.maximum(v, 1e-6)[..., None]
    for q, v in pyr[-2::-1]:
        up = cur.repeat(2, 0).repeat(2, 1); cur = np.where(v[..., None] > 0, q / np.maximum(v, 1e-6)[..., None], up)
    return cur

def fronds():
    """The three photographed fronds of the asset, cut out by hand-set lines, stalk at the left edge, 2048 px across the sheet. Black counts as empty."""
    c, n = load(PH / 'jacaranda_tree_leaves_diff_2k.jpg'), load(PH / 'jacaranda_tree_leaves_nor_gl_2k.jpg') * 2 - 1; k = c.shape[0] / 1000; x = np.arange(c.shape[1]) / k; y = np.arange(c.shape[0])[:, None] / k
    up, lo = np.interp(x, (0, 160, 345, 450, 1000), (225, 300, 350, 480, 480)), np.interp(x, (0, 200, 262, 300, 345, 430, 560, 1000), (760, 712, 664, 664, 630, 625, 580, 570)); a = ss(.09, .16, c.max(-1)); out = []
    box = lambda r: sum(np.roll(np.roll(a, i, 0), j, 1) for i in range(-r, r + 1) for j in range(-r, r + 1)) / (2 * r + 1) ** 2
    fat = ss(FAT[0], FAT[1], box(2))                           # leaflets a little wider: a frond must stay more than half closed when it gets small on screen, or the sky shows through a whole crown
    for on, p, q in (((y < up) & (x > 240), (246, 247), (985, 222)), ((y >= up) & (y < lo) & (x < 440), (22, 495), (425, 512)), ((y >= lo) & (x < 945), (940, 793), (262, 800))): out.append((c, fat * on, n, np.array(p) * k, np.arctan2(q[1] - p[1], q[0] - p[0]), np.hypot(q[0] - p[0], q[1] - p[1]) * k))
    return out
FAT = (.30, .46)
def stamp(S, F, x, y, ang, L, col, bend=0., flip=1, dim=1., slim=1.):
    """Lay frond F on canvas S (colour, alpha, normal), stalk at x, y, L pixels long, bent sideways by `bend` pixels, `slim` times as wide as scanned, regraded to mean colour col."""
    c, a, n, p, th, l = F; C_, A, N = S; ca, sa = np.cos(ang), np.sin(ang); r = L * 1.15; x0, x1, y0, y1 = max(0, int(x - r)), min(A.shape[1], int(x + r)), max(0, int(y - r)), min(A.shape[0], int(y + r))
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32) + .5; u = ((X - x) * ca + (Y - y) * sa) / L; v = (-(X - x) * sa + (Y - y) * ca - bend * np.sin(np.pi * np.clip(u, 0, 1.1))) / (L * slim) * flip; del X, Y
    sx, sy = p[0] + (u * np.cos(th) - v * np.sin(th)) * l, p[1] + (u * np.sin(th) + v * np.cos(th)) * l; h, w = a.shape; ok = (sx > 1) & (sy > 1) & (sx < w - 2) & (sy < h - 2) & (u > -.01); sx, sy = sx[ok], sy[ok]; i, j = sy.astype(int), sx.astype(int); fy, fx = sy - i, sx - j
    g = lambda t: sum((t[i + e, j + f].T * ((fy if e else 1 - fy) * (fx if f else 1 - fx))).T for e in (0, 1) for f in (0, 1)); al = g(a); q = al > .5; src = g(c)[q]; m = src.mean(0); new = np.clip(col * dim * (src / src.mean(-1, keepdims=True) / (m / m.mean())) ** .8 * (src.mean(-1, keepdims=True) / m.mean()) ** .75, 0, 1)
    nn = g(n)[q]; nx, ny = nn[:, 0], -nn[:, 1] ; t = ang - th if flip > 0 else ang + th; ny = ny * flip; nx, ny = nx * np.cos(t) - ny * np.sin(t), nx * np.sin(t) + ny * np.cos(t); idx = np.flatnonzero(ok)[q]; W = x1 - x0; yy, xx = idx // W + y0, idx % W + x0
    C_[yy, xx] = new; A[yy, xx] = 1; N[yy, xx] = np.c_[nx, -ny, nn[:, 2]]
def sheet(w, h): return np.zeros((h * 2, w * 2, 3), np.float32), np.zeros((h * 2, w * 2), np.float32), np.tile(np.float32([0, 0, 1]), (h * 2, w * 2, 1))
def shrink(S):
    s = Sheet.__new__(Sheet); s.c, s.a, s.n = S; s.h, s.w = s.a.shape; return s.out()
def rib(S, x, y, ang, L, bend, w, col, upto=.8):
    """Middle rib of a stamped frond, drawn over it (canvas pixels): at least 4 px wide in the finished sheet, so a frond never hangs from a hair."""
    q = Sheet.__new__(Sheet); q.c, q.a, q.n = S; q.h, q.w = S[1].shape; u = np.linspace(0, upto, 12); ca, sa = np.cos(ang), np.sin(ang); a, b = u * L, bend * np.sin(np.pi * u); q.stem(np.c_[x + a * ca - b * sa, y + a * sa + b * ca] / 2, w, w * .8, col)
RIB = C(88, 104, 52)
def tuft(rng, F, col, w, h, parts):
    """One card: a frond, or two slim ones that part from one stalk, stalk in the middle of the left edge. parts: (which scan, angle, length in px, bend, flip, slim), back to front."""
    S = sheet(w, h)
    for k, a, L, b, f, t in parts:
        stamp(S, F[k], 4, h, a, L * 2, col * (1 + rng.uniform(-.03, .03, 3)), b * 2, f, rng.uniform(.94, 1.05), t); rib(S, 0, h, a, L * 2, b * 2, 4, RIB * rng.uniform(.9, 1.1))
    return shrink(S)
def mips(a, name):
    """Share of a cell that stays closed (alpha over the viewer's 0.42) at full size and when it is 4, 8, 16 and 32 times smaller."""
    out = []
    for k in (1, 4, 8, 16, 32): h, w = a.shape[0] // k * k, a.shape[1] // k * k; out.append((a[:h, :w].reshape(h // k, k, w // k, k).mean((1, 3)) > .42).mean())
    print('COVER', name, ' '.join(f'{v:.2f}' for v in out), 'mean alpha %.2f' % a.mean(), flush=True)
# colours of the jacaranda sheet (sRGB), from deep inside the crown to its sunny top. Summer leaf of photos 230 and 231, not the yellow April leaf of 298
JAC = ((87, 123, 51), (97, 138, 56), (107, 153, 62), (115, 164, 67))      # red/green .70: comes out at .80 on the sunlit crown in the browser, as in photo 230
def jacaranda(rng):
    """2048 x 1024: a row for each colour, in it four cards of 512 x 256, about 0.4 m long: FROND in trees.py. The outline stays that of a slim frond, never of an open hand."""
    F = fronds(); shapes = (((0, -.05, 455, 0, 1, 1),), ((2, .24, 385, -8, 1, .62), (0, -.13, 490, 6, 1, .62)), ((2, .03, 478, -4, -1, 1),), ((0, -.25, 370, 8, -1, .62), (2, .12, 480, -6, -1, .62)))      # nothing may touch the cell's edge: a cut frond shows as a ruled line
    cell = [[tuft(rng, F, C(*c), 512, 256, q) for q in shapes] for c in JAC]
    for r, row in enumerate(cell):
        for k, x in enumerate(row): mips(x[1], f'row{r} tuft{k}')
    c, a, n = (np.concatenate([np.concatenate([x[k] for x in row], 1) for row in cell], 0) for k in range(3)); save('jacaranda_leaf.webp', np.dstack([bleed(c, a), a]), 84); half(n, a, 'jacaranda_leaf_n.webp')
def old_draws(rng):
    """The evergreen sprays used to be drawn after two jacaranda bunches from the same generator. It takes the same numbers as then, so the accepted evergreen leaves stay exactly as they were."""
    for _ in range(2):
        rng.uniform(-.1, .1); [(rng.uniform(.88, 1.1), rng.uniform(395, 455)) for _ in range(6)]; rng.permutation(6)
        for _ in range(6): rng.uniform(-.035, .035, 3); rng.uniform(-90, 90); rng.random(); rng.uniform(.90, 1.10)
def spray(rng, col, new, side, spread, ahead):
    """Leafy end of an evergreen twig, 512x512 px for about 0.63 m, twig enters at the left. Lanceolate leaves of 6 to 10 cm that all
    point forward along their twig, so a card laid on the crown hangs like a shingle. side: (where, which way, reach) of each side twig."""
    s = Sheet(512, 512); todo = []; bend = rng.uniform(-.045, .045)
    def twig(q, a, n, step, w, k0):
        pts = [np.array(q, float)]; turn = rng.uniform(-.05, .05) + bend
        for k in range(n):
            a += turn + rng.normal(0, .05); pts.append(pts[-1] + np.array([np.cos(a), np.sin(a)]) * step * rng.uniform(.85, 1.15)); t = (k + 1) / n
            if not 80 < pts[-1][1] < 432: pts.pop(); break
            for e in (-1, 1): todo.append((pts[-1], a + e * np.radians(ahead + rng.uniform(-14, 16)) * (1.1 - .45 * t), k0 + t, .8 + .3 * np.sin(np.pi * t)))
        todo.append((pts[-1], a, k0 + 1.1, .95)); s.stem(pts, w, 1.1, C(104, 98, 66)); return pts
    main = twig((3, 256), rng.uniform(-.08, .08), 11, 38, 3, .5)
    for at, e, reach in (*side, *((k, 1 if (k + len(side)) % 2 else -1, .35) for k in (1, 3, 5, 7, 9))): twig(main[min(at, len(main) - 1)], e * spread * rng.uniform(.8, 1.2), max(3, round(reach * 9)), 34, 1.8, .3 + at * .05)
    for p, d, k, g in sorted(todo, key=lambda t: t[2] + rng.normal(0, .5)):
        c = mix(col, C(196, 202, 98), np.clip(k - .75, 0, .6) * new * rng.uniform(.3, 1.2)) * rng.uniform(.74, 1.22) * (1 + rng.uniform(-.05, .05, 3)); L = rng.uniform(54, 84) * g
        s.leaf(p[0], p[1], d + rng.uniform(-.12, .12), L, L * rng.uniform(.25, .34), c, rng.normal(0, .34, 2), .95, .10)
    return s.out()
def leaves(rng):
    old_draws(rng)
    kinds = [((116, 154, 80), 0, ((1, 1, .8), (2, -1, .8), (4, 1, .7), (5, -1, .6), (7, 1, .4)), .80, 34), ((124, 162, 83), .1, ((1, -1, .9), (3, 1, .9), (6, -1, .5)), .62, 38), ((131, 169, 86), .2, ((0, 1, .7), (1, -1, .6), (3, 1, .7), (4, -1, .8), (7, 1, .5), (8, -1, .3)), .95, 30), ((126, 165, 80), .3, ((2, 1, 1.), (3, -1, .6), (5, -1, .7)), .55, 42),
        ((138, 175, 88), .4, ((1, 1, .6), (1, -1, .9), (4, -1, .5), (5, 1, .8)), .75, 32), ((145, 180, 89), .6, ((0, -1, .8), (2, 1, .8), (5, 1, .5), (6, -1, .6)), .88, 36), ((152, 185, 90), .8, ((2, -1, 1.), (3, 1, .9), (7, -1, .4)), .66, 30), ((158, 188, 92), 1, ((1, 1, .7), (2, -1, .7), (4, 1, .6), (5, -1, .6), (8, 1, .3)), .78, 40)]   # deep shade to fresh top, eight different twigs
    cell = [spray(rng, C(*c), *k) for c, *k in kinds]
    grid = lambda k: np.concatenate([np.concatenate([cell[r * 4 + c][k] for c in range(4)], 1) for r in range(2)], 0)
    c, a, n = grid(0), grid(1), grid(2); save('privet_leaf.webp', np.dstack([bleed(c, a), a]), 80); half(n, a, 'privet_leaf_n.webp')
def half(n, a, name):
    n = np.where(a[..., None] > .3, n, [0, 0, 1]); h, w = a.shape; n = n.reshape(h // 2, 2, w // 2, 2, 3).mean((1, 3)); n /= np.linalg.norm(n, axis=-1, keepdims=True); save(name, n * .5 + .5, 80)

# ---------- hard surfaces ----------
def bark(rng):
    d, n, r = (load(PH / f'jacaranda_tree_branches_{m}_2k.jpg') for m in ('diff', 'nor_gl', 'arm')); d, n, r = (x.reshape(512, 4, 512, 4, 3).mean((1, 3)) for x in (d, n, r))
    # 1024 x 2048 is once round a big trunk: plates about 2 cm, as in photos 187 and 023. Laid from random overlapping pieces of the straight-grained left side, so nothing repeats
    x = np.dstack([d.mean(-1), n[..., :2] * 2 - 1, r[..., 1]])[:, :340]; y = np.linspace(0, 511, 1000); i = y.astype(int); f = (y - i)[:, None, None]; x = (x[i] * (1 - f) + x[np.minimum(i + 1, 511)] * f).astype(np.float32); x = (x - x.mean((0, 1)))      # drawn out twice along the trunk: slim plates, not pebbles
    x = x / x.std((0, 1)); h, w, ph, pw = 2048, 1024, 680, 250; out, W = np.zeros((h, w, 4), np.float32), np.zeros((h, w, 1), np.float32); win = (np.outer(np.sin(np.pi * (np.arange(ph) + .5) / ph), np.sin(np.pi * (np.arange(pw) + .5) / pw))[..., None] ** 2.5).astype(np.float32)
    for i in range(0, h, 128):
        for j in range(0, w, 102): y0, x0, u, v = rng.integers(0, 1000 - ph), rng.integers(0, 340 - pw), i + rng.integers(-20, 20), j + rng.integers(-15, 15); I = np.ix_((np.arange(ph) + u) % h, (np.arange(pw) + v) % w); out[I] += x[y0:y0 + ph, x0:x0 + pw] * win; W[I] += win ** 2
    out /= np.sqrt(W); g = out[..., 0]
    # photo 187 (kerb trunk on the right): brown-grey and fairly smooth, fine broken cracks along the trunk, a few irregular patches, no rings. Every cloud is longer
    # than wide: a cloud lying across shows as a band on each trunk and limb (the old ones came every 0.43 m)
    big, mid, fl = noise(rng, h, w, 2, 4, 3), noise(rng, h, w, 10, 14, 2), noise(rng, h, w, 60, 40, 2)
    crack = lambda fy, fx, wide, on: ss(wide, 0, np.abs(noise(rng, h, w, fy, fx, 2))) * ss(-.7, .5, noise(rng, h, w, fy * .8, fx * .45, 2) + on)      # lines 20 to 60 cm long (2.6 m is the whole height), broken here and there
    long = np.maximum.reduce([crack(4, 50, .09, .2), .75 * crack(6, 95, .10, 0), .4 * crack(12, 190, .16, .1)]); ring = ss(1.3, 2.4, noise(rng, h, w, 190, 7, 2)) * ss(.2, 1.4, noise(rng, h, w, 9, 5, 2)); fib = noise(rng, h, w, 40, 260, 2)
    v = np.clip(.60 + .11 * g + .04 * fib - .80 * long - .02 * ring + .017 * mid, 0, 1); col = mix(C(58, 53, 48), C(184, 173, 160), v); col = col * (1 + .033 * big + .02 * mid)[..., None]
    col = mix(col, C(190, 186, 176) * (.72 + .4 * v)[..., None], .22 * ss(1.2, 1.9, noise(rng, h, w, 7, 9, 4)))            # a few pale patches
    col = mix(col, C(172, 132, 100) * (.7 + .5 * v)[..., None], .3 * ss(1.6, 2.1, fl) * ss(0, 1.2, mid))                   # orange where plates fell off
    l = lin(col); col = srgb(l * (.115 / l.mean())); print('BARK linear mean', lin(col).mean((0, 1)).round(3), 'rows std %.4f, columns std %.4f' % (lin(col).mean((1, 2)).std(), lin(col).mean((0, 2)).std()), flush=True)
    save('bark.webp', col, 78); nn = np.dstack([out[..., 1:3] * .09, np.ones((h, w))]); nn[..., :2] += (normal(-1.6 * long - .1 * ring + .12 * fib, .5) * 2 - 1)[..., :2]; nn /= np.linalg.norm(nn, axis=-1, keepdims=True); save('bark_n.webp', nn * .5 + .5, 70); rough('bark_r.webp', np.clip(.82 + .05 * out[..., 3], .6, .98)[::2, ::2])
def paint(rng):
    n = 1024; streak = noise(rng, n, n, 4, 50, 2); blot = noise(rng, n, n, 7, 7, 4); fine = noise(rng, n, n, 160, 160, 2); lump = noise(rng, n, n, 40, 40, 2)
    dust = np.clip(.40 + .08 * streak + .13 * blot + .04 * fine, 0, 1); col = mix(C(43, 45, 46), C(78, 79, 78), dust ** 1.2 * .8)
    chip = noise(rng, n, n, 45, 45, 3); c1, c2 = ss(2.35, 2.5, chip), ss(2.8, 2.95, chip); col = mix(col, C(84, 86, 86), c1 * .7); col = mix(col, C(92, 58, 38), c2)
    save('iron.webp', col, 80); save('iron_n.webp', normal(lump * .16 + fine * .05 - c1 * 1.2, .35), 70); rough('iron_r.webp', (np.clip(.37 + .14 * dust + .3 * c2 + .015 * fine, 0, 1)))
def steel(rng):
    n = 512; streak = noise(rng, n, n, 3, 40, 2); blot = noise(rng, n, n, 6, 6, 4); fine = noise(rng, n, n, 120, 120, 2)
    d = np.clip(.4 + .15 * streak + .15 * blot, 0, 1); save('steel.webp', mix(C(124, 128, 130), C(150, 151, 149), d) * (1 + .02 * fine)[..., None], 86); rough('steel_r.webp', (np.clip(.40 + .3 * d, 0, 1)))
def glass(rng):
    n = 512; v = np.linspace(0, 1, n)[:, None]; streak = noise(rng, n, n, 3, 34, 2); blot = noise(rng, n, n, 8, 8, 4)   # top of image = top of pane
    d = np.clip(.42 + .10 * streak + .10 * blot + .35 * ss(.7, 1, v) + .2 * ss(.12, 0, v), 0, 1); edge = np.minimum.reduce([np.linspace(0, 1, n)[None].repeat(n, 0), 1 - np.linspace(0, 1, n)[None].repeat(n, 0)]); d = np.clip(d + .3 * ss(.10, 0, edge), 0, 1)
    save('glass.webp', np.dstack([mix(C(198, 200, 190), C(150, 148, 134), d), np.clip(.66 + .32 * d, 0, .97)]), 86)   # photo 023: old panes are milky and dusty, the lamp inside only just shows
def stone_base(rng, h, w, ppm):
    """Lioz limestone: pinkish cream, pale fossil blobs, thin wavy dark seams that run along the block."""
    k = lambda m: (h / ppm / m, w / ppm / m); a, b, c = noise(rng, h, w, *k(.5), 4), noise(rng, h, w, *k(.09), 3), noise(rng, h, w, *k(.012), 2)
    col = mix(C(193, 189, 183), C(193, 181, 173), ss(-1.2, 1.8, a + .3 * b)); col = mix(col, C(205, 200, 192), .55 * ss(.6, 2.0, b)); col = mix(col, C(166, 157, 149), .4 * ss(.8, 2.4, -b)); hgt = c * .12
    Y = np.arange(h)[:, None] / ppm; wav = noise(rng, h, w, h / ppm / .16, w / ppm / .30, 4) * .018
    for pitch, wid, amt in ((.043, .0014, .34), (.071, .0022, .5), (.026, .0008, .2)):
        ph = (Y + wav * (1 + pitch * 6)) / pitch; dist = np.abs(ph - np.round(ph)) * pitch; m = np.exp(-(dist / wid) ** 2) * ss(-.7, .9, noise(rng, h, w, *k(.2), 2)); col = mix(col, C(110, 94, 88), amt * 1.25 * m); hgt = hgt - m * .5
    return col * (1 + .022 * c)[..., None], hgt
BENCH = dict(L=2.75, W=.80, H=.43, BH=.11, S=2.9)   # metres; atlas is S x S metres
def bench(rng):
    n = 2048; ppm = n / BENCH['S']; col, hgt = stone_base(rng, n, n, ppm); fos = noise(rng, n, n, 2.9 / .055, 2.9 / .09, 2); col = mix(col, C(201, 184, 175), .42 * ss(-1.2, 1.2, noise(rng, n, n, 9, 5, 4)) * ((np.arange(n)[:, None] + .5) / ppm < .82)); col = mix(col, C(212, 206, 198), .6 * ss(1.0, 1.7, fos)); L, W, H = BENCH['L'], BENCH['W'], BENCH['H']
    big, mid, fin = noise(rng, n, n, 6, 6, 4), noise(rng, n, n, 30, 14, 3), noise(rng, n, n, 200, 200, 2); drip = noise(rng, n, n, 3, 90, 2); Y = (np.arange(n)[:, None] + .5) / ppm; g = np.zeros((n, n), np.float32); warm = g.copy()
    for y0, y1 in ((.85, .85 + H), (1.35, 1.35 + H), (1.85, 1.85 + H)):                        # the standing faces: grime rises from the bottom, runs from the top
        t = np.clip((Y - y0) / (y1 - y0), 0, 1); on = (Y >= y0 - .02) & (Y < y1 + .02); g = np.where(on, .05 + .03 * big + .04 * mid + .62 * ss(.83, 1.0, t + .03 * mid + .02 * big) + .10 * ss(.2, 0, t + .06 * mid) * ss(.2, 1.8, drip) + .03 * ss(.5, 2., drip), g)      # photo 176: dirt only in the lowest 6 to 8 cm, a little under the top edge
    top = Y < .82; seat = (np.exp(-((Y - .20) / .11) ** 2) + np.exp(-((Y - .62) / .11) ** 2)) * ss(-1.2, 1., noise(rng, n, n, 2, 7, 2)); g = np.where(top, .05 + .06 * big + .05 * mid + .35 * ss(1.5, 2.6, noise(rng, n, n, 38, 38, 2)) + .11 * seat, g);      # seat: grey where people sit, along both long edges
    g = np.where(Y > 2.34, .85 + .15 * big + .1 * mid, g)
    X = (np.arange(n)[None] + .5) / ppm; edge = np.full((n, n), 9., np.float32)               # distance to the nearest arris of each face: rubbed pale, with broken bits
    for x0, x1, y0, y1 in ((.05, .05 + L, .01, .01 + W), *((.05, .05 + L, y, y + H) for y in (.85, 1.35)), (.05, .05 + W, 1.85, 1.85 + H), (1., 1. + W, 1.85, 1.85 + H)): e = np.minimum(np.minimum(np.abs(X - x0), np.abs(X - x1)), np.where(y0 < .5, np.minimum(np.abs(Y - y0), np.abs(Y - y1)), np.abs(Y - y0))); edge = np.where((X > x0 - .02) & (X < x1 + .02) & (Y > y0 - .02) & (Y < y1 + .02), np.minimum(edge, e), edge)
    bite = noise(rng, n, n, 75, 75, 3); worn = ss(.018, .003, edge + .005 * bite); gone = ss(.013, .008, edge + .012 * (1.9 - noise(rng, n, n, 34, 34, 3)).clip(-.4, 3)); g = g * (1 - .6 * worn) + .10 * gone
    g = np.clip(g + .03 * fin, 0, 1); col = mix(col, C(208, 203, 195), .35 * worn); col = mix(col, C(150, 140, 130), .7 * gone); hgt = hgt - 3.5 * gone; col = mix(col, C(92, 87, 80), g * .85); col = mix(col, C(44, 42, 40), .75 * ss(3.0, 3.3, noise(rng, n, n, 55, 55, 2)))      # gum, burns
    vein = np.exp(-(noise(rng, n, n, 7, 5, 4) / .035) ** 2) * ss(-.3, .9, noise(rng, n, n, 5, 5, 2)); col = mix(col, C(204, 158, 146), .38 * vein * (1 - .7 * np.clip(g, 0, 1)))      # faint pink veins, as in photo 023's bench
    col *= np.where(top, 1.0, .97)[..., None]; col = col * [.985, .985, 1.02]; save('bench.webp', col, 80); m = col[:int(n * .27)].mean((0, 1)); print('BENCH top sRGB', (m * 255).round(), 'red/blue %.3f' % (m[0] / m[2]), flush=True)      # warm: photo 176 has 173,164,159 under cloud, red/blue 1.09; .96 looked blue-grey in our shade
    nn = normal(hgt + mid * .05, .6); save('bench_n.webp', nn.reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3)), 72); rough('bench_r.webp', (np.clip(np.where(top, .30 + .05 * big, .60) + .3 * g + .3 * gone, 0, 1))[::2, ::2])
def pits(rng):
    n = 1024
    # shared soil/grit tile, 1 m
    grit, sml, big = noise(rng, n, n, 260, 260, 1), noise(rng, n, n, 90, 90, 2), noise(rng, n, n, 5, 5, 4); col = mix(C(74, 62, 50), C(128, 112, 92), np.clip(.45 + .16 * grit + .12 * sml + .14 * big, 0, 1))
    st = noise(rng, n, n, 120, 120, 1); col = mix(col, C(168, 160, 146), ss(2.0, 2.3, st)); hgt = grit * .3 + sml * .5 + ss(1.9, 2.4, st) * 2
    s = Sheet(n, n)
    for _ in range(330): s.leaf(rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, 6.3), rng.uniform(9, 15), rng.uniform(4, 6), mix(C(136, 116, 62), C(92, 70, 44), rng.random()) * rng.uniform(.8, 1.15), rng.normal(0, .3, 2), 1)
    for _ in range(26): x, y, a = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, 6.3); s.stem([(x, y), (x + 60 * np.cos(a), y + 60 * np.sin(a)), (x + 110 * np.cos(a + .2), y + 110 * np.sin(a + .2))], 1.6, .8, C(80, 64, 46))
    for _ in range(9): x, y, a = rng.uniform(20, n - 40), rng.uniform(20, n - 40), rng.uniform(0, 6.3); d = np.array([np.cos(a), np.sin(a)]); s.stem([(x, y), (x, y) + d * 11], 4, 4, C(178, 128, 74)); s.stem([(x, y) + d * 11, (x, y) + d * 26], 4, 4, C(204, 200, 190))
    c, a, _ = s.out(); col = mix(col, c, a); save('soil.webp', col, 76); save('soil_n.webp', normal(hgt + a * 1.5, .5), 62)
    # resin-bound grit, 1 m tile (kerb-side pits)
    ag, ag2, bl = noise(rng, n, n, 230, 230, 1), noise(rng, n, n, 120, 120, 1), noise(rng, n, n, 5, 5, 4); v = np.clip(.5 + .17 * ag + .12 * ag2 + .11 * bl, 0, 1)
    col = mix(C(88, 82, 74), C(150, 142, 128), v); col = mix(col, C(60, 56, 52), .3 * ss(.6, 3, noise(rng, n, n, 9, 9, 4))); save('grit.webp', col, 76); save('grit_n.webp', normal(ag * .5 + ag2 * .6, .4), 62)
    # limestone slab, 1.5 m tile
    col, hgt = stone_base(rng, n, n, n / 1.5); d = np.clip(.38 + .13 * noise(rng, n, n, 8, 8, 4) + .05 * noise(rng, n, n, 120, 120, 2), 0, 1); col = mix(col, C(104, 99, 90), d); col = mix(col, C(52, 50, 47), .7 * ss(2.7, 3.1, noise(rng, n, n, 50, 50, 1))); save('slab.webp', col, 76); save('slab_n.webp', normal(hgt + .25 * noise(rng, n, n, 60, 60, 2), .5), 62)
def foot(rng):
    """Paint of the ornate lamp's lowest 2 m, rolled out: row 0 is 2 m up along the surface, the last row is the ground. Photo 184: street dust and
    splashes on the plinth, pale scuffs and a few chips to rust where bags, bikes and brooms hit it, dull runs below."""
    h, w = 1024, 512; z = (1 - (np.arange(h)[:, None] + .5) / h) * 2.; streak, blot, fine, lump = noise(rng, h, w, 4, 50, 2), noise(rng, h, w, 9, 6, 4), noise(rng, h, w, 200, 110, 2), noise(rng, h, w, 40, 24, 2)
    dust = np.clip(.40 + .08 * streak + .13 * blot + .04 * fine, 0, 1); col = mix(C(43, 45, 46), C(78, 79, 78), dust ** 1.2 * .8)
    col = mix(col, C(138, 130, 114), np.clip(.70 * ss(.34, .02, z + .05 * blot + .02 * lump) + .28 * ss(.11, 0, z), 0, 1))             # dust from the ground, thickest on the plinth's rim and ledge
    col = mix(col, C(104, 100, 92), .30 * ss(.4, 1.8, streak) * ss(.95, .2, z))                                           # runs
    scuff = ss(2.0, 2.5, noise(rng, h, w, 150, 9, 2)) * ss(1.25, .9, z) * ss(.12, .3, z); col = mix(col, C(118, 120, 120), .75 * scuff)
    chip = noise(rng, h, w, 70, 40, 3) + .8 * ss(.5, .1, z); c1, c2 = ss(2.5, 2.7, chip), ss(2.95, 3.1, chip); col = mix(col, C(92, 94, 94), .7 * c1); col = mix(col, C(96, 60, 40), c2); save('iron_foot.webp', col, 80)
MAKE = [(leaves, 'privet_leaf_n.webp'), (bark, 'bark_r.webp'), (paint, 'iron_r.webp'), (steel, 'steel_r.webp'), (glass, 'glass.webp'), (bench, 'bench_r.webp'), (pits, 'slab_n.webp'), (jacaranda, 'jacaranda_leaf_n.webp'), (foot, 'iron_foot.webp')]   # new ones go at the end: each takes its seed from its place
def make(fresh=False, only=None):
    TEX.mkdir(exist_ok=True)
    for i, (f, last) in enumerate(MAKE):
        if only and f.__name__ not in only: continue
        if fresh or only or not (TEX / last).exists(): f(np.random.default_rng(100 + i)); print('TEX', f.__name__, flush=True)
if __name__ == '__main__':
    import sys; make(only=sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None)
