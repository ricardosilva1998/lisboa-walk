# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All image textures, painted with numpy (sRGB 0..1). Poly Haven CC0 scans only lend their fine grain."""
import math, pathlib, bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; PH = HERE / 'cache/ph'
R = np.random.default_rng(1755)

def scan(name):
    p = PH / f'{name}.jpg'
    if not p.exists():
        import urllib.request
        p.parent.mkdir(parents=True, exist_ok=True); slug = name.split('_diff')[0].split('_disp')[0].split('_nor')[0]
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{slug}/{name}.jpg', headers={'User-Agent': 'tex/1'}), timeout=30).read())
    im = bpy.data.images.load(str(p)); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); w, h = im.size; bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[..., :3]          # row 0 is the bottom, as in uv space

def save(a, name, q=88):
    """a: (h, w) or (h, w, 3), row 0 at the bottom."""
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h); im.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones((h, w, 1))], 2).astype(np.float32).ravel())
    im.file_format = 'WEBP'; im.save(filepath=str(TEX / f'{name}.webp'), quality=q); bpy.data.images.remove(im)

def fbm(h, w, beta=1.6, lo=0, seed=None):
    """Tileable cloud noise, mean 0, std 1; lo drops the biggest shapes."""
    r = np.random.default_rng(seed) if seed is not None else R
    fy, fx = np.fft.fftfreq(h)[:, None] * h, np.fft.rfftfreq(w)[None] * w; f = np.hypot(fy, fx); amp = np.where(f > max(lo, .5), 1 / np.maximum(f, 1) ** beta, 0)
    a = np.fft.irfft2(amp * np.exp(1j * r.uniform(0, math.tau, amp.shape)), (h, w)); return (a / a.std()).astype(np.float32)

def aniso(h, w, beta, k, lo=1):
    """Tileable noise drawn out k times along v (rows): wood grain."""
    f = np.hypot(np.fft.fftfreq(h)[:, None] * h * k * w / h, np.fft.rfftfreq(w)[None] * w); amp = np.where(f > lo, 1 / np.maximum(f, 1) ** beta, 0); a = np.fft.irfft2(amp * np.exp(1j * R.uniform(0, math.tau, amp.shape)), (h, w)); return (a / a.std()).astype(np.float32)

def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hexc(s): return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def grain(g, h, w, s):  # tile a scan's luminance over a map at s metres-equivalent pixels
    l = g.mean(2); l = l - l.mean(); iy = (np.arange(h) * l.shape[0] / s).astype(int) % l.shape[0]; ix = (np.arange(w) * l.shape[1] / s).astype(int) % l.shape[1]; return (l / l.std())[iy][:, ix]
def normal(hgt, k):
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * k; dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * k
    n = np.stack([-dx, -dy, np.ones_like(hgt)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def inside(poly, Y, Z):
    p = np.asarray(poly, float); c = np.zeros(np.broadcast(Y, Z).shape, bool)
    for (a, b), (d, e) in zip(p, np.roll(p, -1, 0)):
        if b != e: c ^= ((b > Z) != (e > Z)) & (Y < (d - a) * (Z - b) / (e - b) + a)
    return c

def facade(name, y0, y1, z0, z1, w, h, plaster, ops, seed):
    """One painted map for a whole elevation: plaster, stone, joints, rain streaks, soot, patches."""
    global R; R = np.random.default_rng(seed); px = w / (y1 - y0); pz = h / (z1 - z0)
    big, mid = fbm(h, w, 1.7), fbm(h, w, 1.1, 6); pl = grain(scan('white_plaster_02_diff_1k'), h, w, 2.6 * px); tr = grain(scan('painted_plaster_wall_disp_1k'), h, w, 1.9 * px); cs = grain(scan('concrete_floor_worn_001_diff_1k'), h, w, 1.7 * px)
    c = hexc(plaster)[None, None] * (1 + .016 * big + .012 * mid + .012 * pl)[..., None]; c[..., 2] *= 1 - .018 * big
    hg = .5 * tr + 2.2 * fbm(h, w, 2.2, 3); rg = .9 + .03 * mid
    for _ in range(int((y1 - y0) * 1.1)):   # repaired and repainted patches
        cy, cz = R.uniform(0, w), R.uniform(0, h); ry, rz = R.uniform(.15, .9) * px, R.uniform(.12, .7) * pz; ys, xs = slice(max(0, int(cz - 2 * rz)), int(cz + 2 * rz)), slice(max(0, int(cy - 2 * ry)), int(cy + 2 * ry))
        gy, gx = np.mgrid[ys, xs][:, :h, :w]; gy, gx = np.mgrid[ys.start:min(h, ys.stop), xs.start:min(w, xs.stop)]
        d = np.maximum(abs(gx - cy) / ry, abs(gy - cz) / rz) + .16 * mid[ys, xs]; k = smooth(1.02, .94, d) * R.uniform(.12, .5)
        c[ys, xs] *= 1 + k[..., None] * (np.array([.04, .035, .02]) * R.choice([-1.2, 1]) + R.uniform(-.012, .012, 3)); hg[ys, xs] += 1.2 * smooth(1.04, .98, d)
    st = np.zeros((h, w), bool); lioz = name == 'Nicola' or name.startswith('st_'); cs = cs * (.35 if lioz else 1)
    for op in ops:                          # stonework, one block at a time so every stone has its own tone
        if op[0] != 'stone': continue
        poly, rgb = op[1], op[2]; poly = [(poly[0], poly[2]), (poly[1], poly[2]), (poly[1], poly[3]), (poly[0], poly[3])] if len(poly) == 4 and np.ndim(poly) == 1 else poly
        p = np.asarray(poly); i0, i1 = max(0, int((p[:, 0].min() - y0) * px)), min(w, int((p[:, 0].max() - y0) * px) + 2); j0, j1 = max(0, int((p[:, 1].min() - z0) * pz)), min(h, int((p[:, 1].max() - z0) * pz) + 2)
        if i1 <= i0 or j1 <= j0: continue
        Y, Z = y0 + (np.arange(i0, i1)[None] + .5) / px, z0 + (np.arange(j0, j1)[:, None] + .5) / pz; k = inside(poly, Y, Z); q = (slice(j0, j1), slice(i0, i1))
        blk = 1 + R.normal(0, .035)
        if len(op) > 3:                     # courses of blocks: (height, length)
            bh, bl = op[3]; row = np.floor((Z - p[:, 1].min()) / bh); off = (row % 2) * bl / 2; col = np.floor((Y - p[:, 0].min() + off) / bl); rnd = np.random.default_rng(seed + 9).normal(0, .045, 4096)
            blk = 1 + rnd[((row * 37 + col * 11).astype(int)) % 4096]; jz = abs((Z - p[:, 1].min()) / bh - row - .5) * bh; jy = abs((Y - p[:, 0].min() + off) / bl - col - .5) * bl
            joint = np.maximum(smooth(bh / 2 - .012, bh / 2 - .004, jz), smooth(bl / 2 - .012, bl / 2 - .004, jy)); blk = blk * (1 - .28 * joint); hg[q] -= 5 * joint * k
        v = hexc(rgb)[None, None] * (blk * (1 + .045 * big[q][::-1] + .035 * mid[q] + .03 * cs[q]))[..., None]; v[..., 0] *= 1 + .012 * mid[q][::-1]
        c[q] = np.where(k[..., None], v, c[q]); hg[q] = np.where(k, hg[q] * .35 + .9 * cs[q] * .4, hg[q]); st[q] |= k
    if lioz:                                # polished-by-weather limestone: cloudy veins, chalky patches, pinkish beds
        a, b = fbm(h, w, 1.7, 2), fbm(h, w, 1.9); vein = np.exp(-(a / .07) ** 2) * smooth(-.2, 1.3, b) * st; c *= 1 - vein[..., None] * np.array([.07, .09, .12]); c *= 1 + (.045 * smooth(.6, 2, -b) * st)[..., None]; c[..., 2] *= 1 - .035 * smooth(0, 2, a) * st
        for op in ops:
            if op[0] != 'pits': continue
            for _ in range(op[2]):          # small ragged pits, most of them along an edge or low down
                (a, b), (za, zb) = op[1][:2], op[1][2:]; y = R.uniform(a, b) if R.random() < .3 else R.choice([a + (e := (b - a) * R.beta(1, 9)), b - e]); z = za + (zb - za) * R.beta(1, 1.8); r = R.choice([.003, .005, .008, .012], p=[.4, .35, .2, .05]); i, j = (y - y0) * px, (z - z0) * pz; n = int(r * px * 2.2) + 2; gy, gx = np.mgrid[max(0, int(j) - n):min(h, int(j) + n), max(0, int(i) - n):min(w, int(i) + n)]
                if gy.size: k = smooth(1.15, .7, np.hypot((gx - i) / (r * px), (gy - j) / (r * pz * R.uniform(.7, 1.3))) + .4 * mid[gy, gx]); c[gy, gx] *= 1 - R.uniform(.12, .34) * k[..., None]; hg[gy, gx] -= 4 * k
    yy = np.arange(w); dirt = np.zeros((h, w), np.float32); rust = np.zeros((h, w), np.float32); wander = (fbm(h, 64, 2.2)[:, :1] * 1.6).astype(int)
    for op in ops:
        if op[0] in ('stone', 'pits'): continue
        kind, a, b, z, ln, k = op; i0, i1 = max(0, int((a - y0) * px)), min(w, int((b - y0) * px)); n = i1 - i0
        if n < 2: continue
        dz = (z - (z0 + (np.arange(h) + .5) / pz))[:, None]
        if kind == 'rise': dz = -dz
        if kind in ('drip', 'rust'):
            f1 = np.interp(np.arange(n), np.arange(0, n + 4, 3.1)[:int(n / 3.1) + 2], R.normal(0, 1, int(n / 3.1) + 2)); f2 = np.interp(np.arange(n), np.linspace(0, n, max(3, n // 22)), R.normal(0, 1, max(3, n // 22)))
            s = np.clip(.45 * f1 + .8 * f2 - .25, 0, 2.2); s[:3] += .8; s[-3:] += .8; L = ln * (.35 + .65 * np.abs(f2))
            t = np.where(dz > 0, s * np.exp(-np.maximum(dz, 0) / np.maximum(L, .05)), 0); t = np.take_along_axis(t, (np.arange(n)[None] + wander) % n, 1); dirt[:, i0:i1] += k * t
            if kind == 'rust' or R.random() < .3: rust[:, i0:i1] += k * .7 * t * (R.random(n) > .5)
        else:
            e = smooth(0, .06 * n, np.arange(n)) * smooth(n, .94 * n, np.arange(n)) if n > 40 else 1
            dirt[:, i0:i1] += np.where(dz > 0, k * np.exp(-np.maximum(dz, 0) / ln), 0) * (1 + .35 * mid[:, i0:i1]) * e
    dirt = np.clip((.62 if lioz else .46) * dirt * (1 + .25 * mid), 0, 1.6) + .05 * np.clip(big + .5 * mid - .8, 0, 2)
    c *= 1 - np.clip(dirt, 0, 1)[..., None] * np.array([.42, .45, .52]); c *= 1 - np.clip(rust, 0, .8)[..., None] * np.array([.03, .22, .46])
    for _ in range(int((y1 - y0) * .5)):    # hairline cracks
        a, b = R.uniform(0, w), R.uniform(0, h); d = R.uniform(-.6, .6) - 1.57
        for _ in range(int(R.uniform(80, 340))):
            d += R.normal(0, .22); d = d * .97 - 1.57 * .03; a += math.cos(d); b += math.sin(d); i, j = int(a) % w, int(b)
            if not 0 <= j < h: break
            if not st[j, i]: c[j, i] *= .84; hg[j, i] -= 3
    save(c, f'facade_{name}_c', 86); save(normal(hg, .055), f'facade_{name}_n', 82); save(np.stack([np.ones_like(rg), np.clip(rg - .12 * st + .05 * dirt, .5, 1), np.zeros_like(rg)], 2)[::2, ::2], f'facade_{name}_r', 75)

def tiles():
    """Repeating materials: lioz limestone, soffit plaster, clay, wood, cloth."""
    global R; R = np.random.default_rng(7); n = 1024
    g = scan('concrete_floor_worn_001_diff_1k').mean(2); g = (g - g.mean()) / g.std(); a, b, d = fbm(n, n, 1.5), fbm(n, n, .9, 10), fbm(n, n, 1.9)
    vein = np.exp(-(a / .05) ** 2) * smooth(.2, 1.4, d); pits = np.clip(fbm(n, n, .5, 40) - 2.9, 0, 1)
    c = hexc('d5d1c8') * (1 + .03 * a + .016 * b + .014 * g)[..., None]; c[..., 0] *= 1 + .012 * d; c[..., 2] *= 1 - .012 * d; c *= 1 - vein[..., None] * np.array([.05, .09, .13]); c *= 1 - .3 * pits[..., None]
    save(c, 'stone_c', 86); nn = scan('concrete_floor_worn_001_nor_gl_1k'); m = normal(.6 * b - 6 * pits, .05); save(np.clip((nn - .5) * .8 + (m - .5), -.5, .5) + .5, 'stone_n', 82)
    save(np.stack([np.ones_like(a), .62 + .05 * b + .05 * a + .2 * pits, 0 * a], 2), 'stone_r', 75)
    p = scan('white_plaster_02_diff_1k').mean(2); p = (p - p.mean()) / p.std(); t = scan('painted_plaster_wall_disp_1k').mean(2); t = (t - t.mean()) / t.std()
    save(hexc('dcd5bf') * (1 + .03 * a + .02 * p + .012 * b)[..., None], 'plaster_c', 85); save(normal(.6 * t + 2 * d, .06), 'plaster_n', 80)
    m = 512; a, b, d = fbm(m, m, 1.5), fbm(m, m, .8, 6), fbm(m, m, 1.2, 3); lich = smooth(1.0, 2.0, d); soot = smooth(.6, 2.2, a + .4 * b)
    c = hexc('b4694a') * (1 + .06 * a + .06 * b)[..., None]; c = c * (1 - .5 * soot[..., None]) + 0; c += lich[..., None] * .45 * (hexc('b9ad96') - c); save(c, 'clay_c', 84); save(normal(b + a, .12), 'clay_n', 78)
    g = lambda beta, k, lo: aniso(1024, 512, beta, k, lo); fine = g(.7, 60, 8)      # mahogany: long straight grain that runs along v, with short dark pores; mesh.box lays v along every board
    c = hexc('6a341b') * (1 + .10 * g(1.2, 45, 2) + .05 * fine + .05 * g(1.6, 14, 1))[..., None]; c[..., 1:] *= 1 + .03 * g(1.4, 30, 1)[..., None]; c *= 1 - (.30 * smooth(1.9, 2.7, g(.35, 24, 30)))[..., None]; save(c, 'wood_c', 86); y, x = np.mgrid[0:m, 0:m] / m
    f = np.sin(x * math.tau * 128) * np.sin(y * math.tau * 128); save(hexc('e4e1d8') * (1 + .007 * a + .005 * b + .015 * f)[..., None], 'cloth_c', 86)      # plain linen: the weave, no clouds

def interiors():
    """What is seen behind each upstairs window, 4 x 4 rooms in one sheet; soft and dark, as glass shows them."""
    global R; R = np.random.default_rng(31); W, H = 256, 384; sheet = np.zeros((4 * H, 4 * W, 3), np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); x /= W; y /= H
    def folds(f, k): q = x + .012 * np.sin(y * 5 + f); return 1 + k * (np.sin(q * f * 6.28 + 1.5 * np.sin(q * 9)) * .6 + np.sin(q * f * 13.1 + 1) * .4)
    for i in range(16):
        room = np.array([.075, .068, .06]) * (.55 + .9 * y ** 2)[..., None] * (1 + .25 * fbm(H, W, 1.8)[..., None] * .5)
        room += (np.exp(-((x - R.uniform(.2, .8)) / .28) ** 2 - ((y - .8) / .2) ** 2) * .07)[..., None] * np.array([1, .9, .72])
        for _ in range(3): a, w, t = R.uniform(0, .9), R.uniform(.08, .3), R.uniform(.12, .5); room[(x > a) & (x < a + w) & (y < t)] *= R.uniform(.4, 1.7)
        net = np.array([.46, .45, .42]) * R.uniform(.75, 1.1); k = [0, 1, 2, 3, 1, 4, 0, 5, 1, 6, 2, 3, 7, 1, 0, 5][i]; a = np.zeros((H, W), np.float32); col = net
        if k == 1: a = .80 * np.ones_like(x) * (y > .02); col = net * folds(R.uniform(9, 14), .16)[..., None]                           # net curtain, closed
        if k == 2: s = .30 + .10 * np.sin(y * 3.1); a = .95 * ((x < s) | (x > 1 - s)); col = net * folds(11, .22)[..., None]          # drawn aside
        if k == 3: a = .93 * (y > R.uniform(.35, .65)); col = np.array([.55, .53, .47]) * (1 + .02 * np.sin(y * 240))[..., None]         # roller blind part down
        if k == 4: a = .97 * np.ones_like(x); q = np.abs((x * 4) % 1 - .5); col = np.array([.50, .49, .45]) * (1 - .3 * (q > .46) - .12 * ((q > .3) & (q < .33)))[..., None] # wooden shutters closed
        if k == 5: a = .85 * (y < .55); col = net * folds(12, .18)[..., None] * 1.05                                                  # cafe curtain
        if k == 6: a = .97 * ((x < .24) | (x > .5)); col = np.array([.47, .46, .42]) * (1 - .3 * (np.abs((x * 4) % 1 - .5) > .46))[..., None]  # one leaf open
        if k == 7: a = .9 * (y > .12); col = np.array([.36, .30, .25]) * folds(8, .3)[..., None]                                    # heavy drape
        c = room + a[..., None] * (col - room); c *= (1 - .45 * smooth(.72, 1, y) - .2 * smooth(.1, 0, x) - .2 * smooth(.9, 1, x))[..., None]
        sheet[(i // 4) * H:(i // 4 + 1) * H, (i % 4) * W:(i % 4 + 1) * W] = c
    im = np.zeros((2048, 1024, 3), np.float32); iy = np.arange(2048) * 4 * H // 2048; save(sheet[iy], 'interiors_c', 85)

def hill():
    """The long yellow building above the roofs (four floors of windows), painted flat for 100 m away: smooth plaster, white bands and surrounds."""
    global R; R = np.random.default_rng(3); w, h = 2048, 512; big = fbm(w, w, 2.1)[:h]; c = hexc('e0cf9f') * (1 + .018 * big)[..., None]; m = w / 72; WH = hexc('ddd6c4')     # 72 m by 18 m; square noise, or it stretches into streaks
    def rect(x, y, a, b, col): c[int(y * m):int((y + b) * m), int(x * m):int((x + a) * m)] = np.array(col) * R.uniform(.96, 1.04)
    for z in (4.2, 8.4, 12.4, 16.6): c[int(z * m):int((z + .3) * m)] = WH * .97
    for i in range(0, 10): rect(i * 8.1 + .1, 0, .5, 18, WH * .98)
    for f, (z, hh) in enumerate([(1.2, 2.0), (5.2, 2.1), (9.4, 1.9), (13.2, 2.3)]):
        for i in range(26):
            x = 1.2 + i * 2.7; rect(x - .2, z - .2, 1.5, hh + .4, WH); rect(x, z, 1.1, hh, [.2, .21, .22]); rect(x + .1, z + .2, .35, hh * .4, [.5, .5, .48]); rect(x + .5, z, .1, hh, [.72, .72, .70]); rect(x, z + hh * .66, 1.1, .1, [.72, .72, .70])
            if f == 2: [rect(x + e, z + hh - .14, .16, .14, WH) for e in (0, .94)]                      # rounded heads
            if f == 3: rect(x - .1, z, 1.3, .08, [.10, .11, .11]); rect(x - .1, z + .62, 1.3, .07, [.10, .11, .11]); [rect(x - .1 + e * .2, z, .05, .65, [.12, .13, .13]) for e in range(7)]     # iron balconies of the top floor
    c *= 1 - .05 * smooth(.4, 2, big)[..., None]; save(c, 'hill_c', 84)

def masonry():
    """Weathered ashlar of the Carmo ruins, 12 m to a side: one pale beige with faint streaks (photo 123); the dirt under ledges is in hill.py."""
    global R; R = np.random.default_rng(1389); n = 1024; y, x = np.mgrid[0:n, 0:n] / n; a, b, d = fbm(n, n, 1.7), fbm(n, n, 1, 8), fbm(n, n, 1.2, 3); row = np.floor(y * 34); u = x * 17 + (row % 2) * .5 + .13 * (row % 5); tone = np.random.default_rng(5).normal(0, .035, (34, 18))[row.astype(int), np.floor(u).astype(int) % 17]
    j = np.maximum(smooth(.42, .49, np.abs(y * 34 % 1 - .5)), smooth(.46, .495, np.abs(u % 1 - .5))); streak = np.repeat(fbm(8, n, .9, 5)[:1], n, 0); soot = np.clip(smooth(.3, 2.2, a + .5 * streak + .3 * b), 0, 1)
    c = hexc('d2cabb') * (1 + .8 * tone + .03 * b + .03 * d)[..., None] * (1 - .16 * j)[..., None]; c *= 1 - soot[..., None] * np.array([.09, .095, .10]); save(c, 'masonry_c', 82); save(normal(1.5 * b - 4 * j + 6 * tone, .10), 'masonry_n', 78)

def scales():
    """Carved fish scales in weathered grey stone, 40 cm to a side."""
    global R; R = np.random.default_rng(26); n = 512; y, x = np.mgrid[0:n, 0:n] / n; k = 10; hgt = np.zeros((n, n))
    for row in (1, 0):                      # two offset rows of overlapping discs
        for dy in (0, 1): v = y * k / 2 + row * .5 - dy; u = x * k / 2 + row * .5; dx, dv = (u % 1) - .5, (v % 1) + dy - .5; r2 = np.hypot(dx, dv * .9); hgt = np.maximum(hgt, np.where(r2 < .56, .55 - .5 * dy * 0 + (.5 - dv) * .35 - r2 * .35, 0))
    a, b = fbm(n, n, 1.6), fbm(n, n, .9, 8); e = hgt - (np.roll(hgt, 6, 0) + np.roll(hgt, -6, 0) + np.roll(hgt, 6, 1) + np.roll(hgt, -6, 1)) / 4
    save(hexc('a5a49f') * (1 + .06 * a + .05 * b + np.clip(e * 4, -.35, .15))[..., None], 'scales_c', 82); save(normal(hgt * 9 + .5 * b, .22), 'scales_n', 80)

def small():
    """Blue-and-white tile panel (tobacconist's posts) and woven cane (terrace chairs)."""
    global R; R = np.random.default_rng(1894); h, w = 1024, 256; u, v = (np.arange(w)[None] + .5) / w - .5, (np.arange(h)[:, None] + .5) / h * 6; a, b, d = fbm(h, w, 1.5, 3), fbm(h, w, 1.1, 8), fbm(h, w, 2)
    # one panel of the tobacconist's posts, six tiles tall (photo 295): long blue-and-white cartouche in a yellow frame on dark blue; the motif is mirrored and repeats every two tiles
    e = np.hypot(u, np.maximum(0, np.abs(v - 3) - 2.52)) + .0012 * b; U, V = np.abs(u) + .006 * a, np.abs((v + .5) % 2 - 1) + .004 * b; line = lambda q, t: smooth(t, t * .5, np.abs(q)); ink = np.zeros((h, w)); lobes = lambda x, y, r0, n, k, p=0: smooth(.0, .035, r0 * (1 - k + k * np.abs(np.cos(n / 2 * (np.arctan2(y, x) + p)))) - np.hypot(x, y))
    q = lobes(U, V, .36, 14, .38); ink = np.maximum(ink, q * (.45 + .5 * smooth(.5, .9, np.abs(np.cos(7 * np.arctan2(V, U)))))); ink = np.where(np.hypot(U, V) < .15, 1 - lobes(U, V, .13, 8, .4), ink)      # palmette
    r_, th = np.hypot(U - .20, V - .60), np.arctan2(V - .60, U - .20); ink = np.maximum(ink, smooth(.15, .55, np.cos(th - 4.2 * np.log(np.maximum(r_, .012)))) * smooth(.215, .195, r_)); ink = np.maximum(ink, lobes(U - .20, V - .60, .285, 11, .30, .3) * smooth(.205, .225, r_) * .7)      # leafy scrolls to both sides
    ink = np.maximum(ink, lobes(U, V - 1, .17, 6, .5) * .95); ink = np.maximum(ink, line(U - .03 - .05 * np.sin(math.pi * V) ** 2, .020)); ink = np.maximum(ink, lobes(U - .30, V - 1, .10, 5, .5, 1) * .8); ink = np.maximum(ink, lobes(U - .33, V - .20, .09, 5, .5, .4) * .7)
    ink = np.clip(ink * (.86 + .10 * b) + .08 * smooth(.5, 2, a), 0, 1); c = hexc('e4e2d8') * (1 + .02 * d)[..., None]; c = c + ink[..., None] * (hexc('27458a') - c); out = lambda q, col: q[..., None] * (hexc(col) - c)
    c = c + out(smooth(.372, .382, e), '1f3566'); c = c + out(smooth(.380, .390, e) * smooth(.462, .452, e), 'c9992f'); c = c + out(smooth(.462, .472, e), '1d2f58') * .95; c = c + out(line(e - .421, .012), '8a5a1e') * .6
    j = np.abs((v + .5) % 1 - .5); g = np.maximum(smooth(.018, .009, j), smooth(.488, .494, np.abs(u))); c *= (1 + .035 * np.random.default_rng(4).normal(0, 1, 6)[np.minimum(5, v.astype(int))])[..., None]; c = c + (g * .8)[..., None] * (hexc('8d8878') - c); save(c, 'azulejo_c', 88)
    n = 256; y, x = np.mgrid[0:n, 0:n] / n; k = ((x * 8).astype(int) + (y * 8).astype(int)) % 2; p = np.where(k, np.abs(np.sin(x * 8 * math.pi)) ** .5, np.abs(np.sin(y * 8 * math.pi)) ** .5); c = hexc('c9a672') * (.45 + .6 * p + .05 * fbm(n, n, 1))[..., None]; save(c, 'rattan_c', 82); save(normal(p * 3, .3), 'rattan_n', 80)

def pane():
    """Faint waves of old window glass. Eight bits cannot hold so small a slope, so the picture is stretched to full range and the material turns it down by the same factor (mats.PANE)."""
    from mats import PANE
    global R; R = np.random.default_rng(1894); g = fbm(512, 512, 2.6); dx, dy = [(np.roll(g, -1, k) - np.roll(g, 1, k)) * .44 / PANE for k in (1, 0)]; assert .5 < max(abs(dx).max(), abs(dy).max()) < .95, f'pane slope {max(abs(dx).max(), abs(dy).max())}'
    save(np.stack([-dx, -dy, np.sqrt(np.maximum(.05, 1 - dx ** 2 - dy ** 2))], 2) * .5 + .5, 'pane_n', 100)

def wares():
    """Everything small and printed or painted, in one sheet: glazed plates (8 at 256 px), tiles and tins (8 each at 128), cork, and 40 postcards (128 x 192). fronts.ware() knows the places."""
    global R; R = np.random.default_rng(1147); S = np.ones((1024, 2048, 3), np.float32) * hexc('e8e2d4'); BL, YE, GR, RE, OC, BK, WH = [hexc(k) for k in ('24468c', 'd9a321', '2f6b45', 'b23a22', 'b9702c', '22201f', 'ece8dc')]
    def cell(x, y, w, h, f):            # painted at twice the size, then halved: smooth edges
        X, Y = np.meshgrid((np.arange(2 * w) + .5) / (2 * w), (np.arange(2 * h) + .5) / (2 * h)); c = np.zeros((2 * h, 2 * w, 3), np.float32); f(c, X, Y); S[y:y + h, x:x + w] = c.reshape(h, 2, w, 2, 3).mean((1, 3))
    def put(c, k, col, a=1.): c += (np.clip(k, 0, 1) * a)[..., None] * (np.asarray(col, np.float32) - c)
    poly = lambda p, X, Y: inside(p, X, Y).astype(np.float32); ln = lambda q, t: (np.abs(q) < t).astype(np.float32)
    def rooster(c, u, v, s, body, y0=0.):
        x, z = u / s, (v - y0) / s
        put(c, poly([(-.55, .05), (-.75, .60), (-.45, .75), (-.25, .30), (.10, .22), (.22, .60), (.42, .72), (.52, .52), (.44, .10), (.20, -.35), (-.25, -.35)], x, z), body); put(c, poly([(.22, .62), (.18, .90), (.30, .80), (.36, .95), (.44, .78), (.42, .66)], x, z), RE); put(c, poly([(.50, .60), (.68, .52), (.50, .46)], x, z), YE); put(c, ln(x + .05, .03) * (z < -.3) * (z > -.75) + ln(x - .12, .03) * (z < -.3) * (z > -.75) + ln(z + .75, .05) * (np.abs(x) < .3), YE)
        for a, b, k in ((-.05, 0, RE), (.2, .05, YE), (-.5, .45, YE), (-.25, -.12, WH)): put(c, np.hypot(x - a, z - b) < .08, k)
    def plate(i):
        def f(c, X, Y):
            u, v = X * 2 - 1, Y * 2 - 1; r, t = np.hypot(u, v), np.arctan2(v, u); m = np.random.default_rng(i).normal(0, 1, 3); wob = .008 * np.sin(5 * t + m[0]) + .006 * np.sin(11 * t + m[1]); q = r + wob; c1, c2 = ((BL, BL), (BL, YE), (GR, YE), (RE, GR), (BL, OC), (GR, RE), (OC, BL), (BL, RE))[i]; c[:] = WH; band = (q > .70) * (q < .95)
            n = (16, 12, 20, 14, 24, 10, 18, 12)[i]; p = np.cos(n * t); y = (q - .825) / .125
            if i in (0, 6): put(c, band * (np.abs(y) < .85 * np.abs(np.cos(n / 2 * t)) ** .6), c1); put(c, band * (np.abs(y) < .35 * np.abs(np.cos(n / 2 * t)) ** .6), WH)                # petals
            elif i in (1, 4): put(c, band, c1); put(c, band * (np.hypot(y, (t * n / math.tau % 1 - .5) * 2.0) < .55), WH); put(c, band * (np.hypot(y, (t * n / math.tau % 1 - .5) * 2.0) < .25), c2)     # beads on a band
            elif i in (2, 5): put(c, band * (np.abs(y - .5 * np.sin(n / 2 * t)) < .16), c1); put(c, band * (np.hypot(y + .45 * np.sin(n / 2 * t), (t * n / 2 / math.tau % .5 - .25) * 4) < .30), c2)     # running vine
            else: put(c, band * ((np.floor(t * n / math.tau * 2) + np.floor(y * 1.5)) % 2 == 0), c1)                                                                                # chequer
            for a, w_, k in ((.965, .018, c1), (.685, .012, c1), (.655, .006, c2)): put(c, ln(q - a, w_), k)
            if i in (0, 4): put(c, (r < .52 * np.abs(np.cos(4 * t)) ** .5) * (r > .12), c1); put(c, (r < .40 * np.abs(np.cos(4 * t)) ** .9) * (r > .16), WH); put(c, r < .13, c2); put(c, ln(q - .56, .008), c1)
            elif i in (1, 6): rooster(c, u, v, .52, BK if i == 1 else c1)
            elif i in (2, 7):
                for k, z in enumerate((.24, 0., -.24)): g = 1 if k % 2 else -1; e = (u * g / .40) ** 2 + ((v - z) / .085) ** 2 < 1; put(c, e + poly([(-.36, z), (-.52, z + .10), (-.52, z - .10)], u * g, v), c1); put(c, e * (v > z + .02), (WH * .75 + c1 * .25)); put(c, np.hypot(u * g - .29, v - z - .015) < .018, BK)      # sardines
            elif i == 3: [put(c, np.hypot(u - .30 * math.cos(w), v - .30 * math.sin(w)) < .13, c1) for w in np.arange(5) * math.tau / 5 + .3]; put(c, r < .13, YE); [put(c, (np.hypot((u - .5 * math.cos(w)) / 1.0, (v - .5 * math.sin(w))) < .07), GR) for w in np.arange(5) * math.tau / 5 + .93]
            else: put(c, (r < .60) * (v < -.12), BL, .55); put(c, poly([(-.35, -.12), (.35, -.12), (.25, -.28), (-.25, -.28)], u, v), c2); put(c, poly([(-.05, -.08), (.30, -.05), (-.05, .48)], u, v) + poly([(-.09, -.08), (-.30, -.04), (-.09, .36)], u, v), OC * .6 + WH * .4); put(c, ln(q - .60, .010), c1)
            g = 1 + .03 * np.sin(7 * u + m[2]) * np.sin(6 * v); c *= (g * (1 - .10 * smooth(.60, .69, r) * smooth(.78, .69, r)))[..., None]
        return f
    def tile(i):
        def f(c, X, Y):
            u, v = np.abs(X - .5) * 2, np.abs(Y - .5) * 2; r, k = np.hypot(u, v), np.hypot(1 - u, 1 - v); t = np.arctan2(v, u); c[:] = WH * (.97 if i % 2 else 1.); A, B_ = ((BL, YE), (BL, BL), (GR, YE), (BL, OC), (RE, BL), (YE, BL), (BL, GR), (OC, GR))[i]
            if i in (0, 4): put(c, k < .48, A); put(c, k < .34, WH); put(c, k < .20, B_); put(c, r < .52 * np.abs(np.cos(2 * t)) ** .7, A); put(c, r < .14, B_)
            elif i in (1, 6): put(c, ln(k - .62, .05), A); put(c, ln(k - .46, .022), B_); put(c, np.maximum(u, v) < .20, A); put(c, u + v < .20, WH); put(c, ln(u - v, .035) * (r > .25) * (r < .72), B_)
            elif i in (2, 5): put(c, u + v < .98, A); put(c, u + v < .80, WH); put(c, (u + v < .62) * (np.cos(4 * t) > 0), B_); put(c, r < .20, A); put(c, k < .24, B_)
            else: put(c, (np.maximum(u, v) < .72) * (np.maximum(u, v) > .60), A); put(c, r < .50, B_); put(c, r < .50 * np.abs(np.cos(4 * t)) ** .5, WH); put(c, r < .16, A); put(c, k < .26, A)
            c *= (1 - .45 * smooth(.95, 1., np.maximum(u, v)))[..., None]
        return f
    def tin(i):
        def f(c, X, Y):
            A, B_ = ((RE, YE), (BL, WH), (GR, YE), (YE, RE), (WH * .97, BL), (OC, WH), (BK, YE), (hexc('8fb0c0'), RE))[i]; c[:] = A; put(c, (Y > .78) * (Y < .93), B_); put(c, ln(Y - .74, .010) + ln(Y - .10, .010), B_); u, v = (X - .5) / .36, (Y - .46) / .13; put(c, u * u + v * v < 1, B_); put(c, poly([(-.32, .46), (-.44, .56), (-.44, .36)], X - .5, Y), B_); put(c, (u * u + v * v < 1) * (v > .1), hexc('9aa4ab')); put(c, np.hypot(X - .77, Y - .47) < .014, BK)
            for k, w in ((.855, .30), (.27, .34), (.20, .26)): put(c, ln(Y - k, .022 if k > .5 else .012) * (np.abs(X - .5) < w) * (np.sin(X * 95 + 3 * np.sin(X * 31 + i)) > -.55), A * .3 if k > .5 else B_)
        return f
    def cork(c, X, Y): n = X.shape[0]; c[:] = hexc('b98f5e') * (1 + .10 * fbm(n, n, .5, 6) + .06 * fbm(n, n, 1.4))[..., None]; put(c, fbm(n, n, .8, 8) > 1.7, hexc('5f3f22'), .8)
    def card(i):
        def f(c, X, Y):
            q = np.random.default_rng(900 + i); y = Y * 1.5; n = X.shape; k = i % 10; up = lambda *a: q.uniform(*a); pick = lambda *a: hexc(a[q.integers(len(a))]); hz = up(.45, .75); sky = pick('5f95c8', '86b2d4', 'e7b26a', 'a9c3d2', 'd98a63', '3f79b4'); c[:] = sky; c += (smooth(hz, 1.5, y) * -.16 + .10 * smooth(.5, 0, np.abs(y - hz)))[..., None] + .02 * fbm(n[0], n[1], 1.6)[..., None]
            for _ in range(q.integers(0, 4)): cx, cy = up(0, 1), up(1.0, 1.4); put(c, smooth(1, .3, np.hypot((X - cx) / up(.1, .25), (y - cy) / .04)), WH, .7)
            def houses(z0, dark=1.):    # a slope of small houses with red roofs and windows
                x = -.05
                while x < 1.05:
                    w, h_ = up(.09, .2), up(.08, .3); col = pick('eadfc4', 'e3c98f', 'd9a89a', 'c9d3d6', 'f0ece0', 'dba24f') * dark; top = z0 + h_; put(c, (X > x) * (X < x + w) * (y < top), col); put(c, poly([(x - .01, top), (x + w + .01, top), (x + w * .8, top + .06), (x + w * .2, top + .06)], X, y), pick('b4552f', 'c4663c', '9c4326') * dark)
                    put(c, (X > x + .015) * (X < x + w - .015) * (y < top - .02) * (((X - x) / w * 3) % 1 > .5) * ((y * 14) % 1 > .45), pick('4a5560', '33404c', 'f2efe6') * dark); x += w
            sea = lambda z, col: (put(c, y < z, col), put(c, (y < z) * (np.sin(y * 160 + 5 * np.sin(X * 14)) > .75), WH, .25))
            if k == 0: houses(.55); put(c, y < .42, hexc('8c8a84')); put(c, ln(X - .30 - (y - .42) * -.25, .012) * (y < .42) + ln(X - .72 + (y - .42) * -.25, .012) * (y < .42), hexc('4b4a48')); put(c, (np.abs(X - .5) < .26) * (y > .26) * (y < .78), hexc('e4b226')); put(c, (np.abs(X - .5) < .23) * (y > .52) * (y < .70), hexc('2a3036')); put(c, (np.abs(X - .5) < .26) * (y > .78) * (y < .83), WH); put(c, ln(X - .42, .010) * (y > .5) * (y < .72) + ln(X - .58, .010) * (y > .5) * (y < .72), hexc('e4b226')); put(c, np.hypot(X - .5, y - .40) < .03, WH); put(c, (np.abs(X - .5) < .22) * (y > .22) * (y < .27), BK)      # yellow tram
            elif k == 1: sea(.52, hexc('3e6f8e')); put(c, (np.abs(X - .5) < .30) * (y > .44) * (y < .62), hexc('d9cda9')); put(c, (np.abs(X - .52) < .13) * (y > .6) * (y < 1.12), hexc('e6dbb9')); put(c, (np.abs(X - .52) < .13) * (y > .6) * (y < 1.12) * (X > .57), hexc('b9a983')); put(c, (np.abs(X - .52) < .16) * (y > .92) * (y < .96) + (np.abs(X - .52) < .16) * (y > 1.10) * (y < 1.14), hexc('c9ba92')); [put(c, np.hypot((X - .52 - a), (y - 1.17)) < .03, hexc('e6dbb9')) for a in (-.13, 0, .13)]; [put(c, (np.abs(X - .52 - a) < .02) * (y > z) * (y < z + .08), hexc('5b4d38')) for a in (-.06, .05) for z in (.72, .99)]      # tower by the river
            elif k == 2: put(c, y < hz + .25, hexc('6f8f63')); houses(hz - .12, .92); houses(hz - .36)                                                                       # roofs
            elif k == 3: sea(.55, hexc('5b7f97')); [put(c, ln(X - a, .016) * (y > .4) * (y < 1.15), hexc('a83a26')) for a in (.25, .75)]; put(c, ln(y - .66, .014), hexc('a83a26')); [put(c, ln(y - .68 - .47 * np.clip(np.abs(X - .5) / .25 if s else (np.abs(X - .5) - .25) / .25 * -1 + 1, 0, 1) ** 2, .010) * ((np.abs(X - .5) < .25) if s else (np.abs(X - .5) >= .25)), hexc('a83a26')) for s in (1, 0)]; put(c, (np.sin(X * 90) > .85) * (y > .66) * (y < .72 + .4 * np.clip(np.abs(X - .5) / .25, 0, 1) ** 2) * (np.abs(X - .5) < .25), hexc('a83a26'), .7)      # red bridge
            elif k == 4: g = np.zeros_like(c); tile(int(q.integers(8)))(g, (X * 2) % 1, (y * 2) % 1); c[:] = g                                                                  # tiles
            elif k == 5: put(c, np.ones(n), pick('cfe0e2', 'f0d68a', 'e9b7a0', 'f2efe6')); [(put(c, ((X - .5) * g / .36) ** 2 + ((y - z) / .06) ** 2 < 1, pick('5a7488', '4b6a80', 'b23a22', '2f6b45')), put(c, poly([(-.33, z), (-.44, z + .07), (-.44, z - .07)], (X - .5) * g, y), hexc('4b6a80')), put(c, np.hypot((X - .5) * g - .27, y - z - .01) < .012, WH)) for g, z in ((1, .38), (-1, .62), (1, .86), (-1, 1.10))]      # sardines
            elif k == 6: sea(.62, pick('2f6f96', '3f86a0')); put(c, poly([(.18, .42), (.86, .46), (.74, .30), (.30, .30)], X, y), pick('b23a22', '7a3c14', 'f0ece0')); put(c, poly([(.50, .50), (.84, .55), (.50, 1.20)], X, y), WH); put(c, poly([(.46, .50), (.22, .54), (.46, 1.02)], X, y), pick('d9a321', 'b9702c'))      # sails
            elif k == 7: put(c, np.ones(n), pick('b9241c', 'e08a1c', '1f3f78', 'f0ece0', '2b2b2b')); put(c, np.hypot(X - .5, (y - .85)) < .28, pick('f2c02e', 'ece8dc', 'c33a22')); rooster(c, X - .5, y, .24, BK, .84); [put(c, ln(y - z, .02) * (np.abs(X - .5) < w_) * (np.sin(X * 80 + z * 40) > -.5), WH) for z, w_ in ((.34, .34), (.24, .24))]      # printed cover
            elif k == 8: put(c, y < .5, hexc('b9ab92')); put(c, (np.abs(X - .5) < .44) * (y < 1.12), hexc('e2c15f')); put(c, (np.abs(X - .5) < .17) * (y < .62) + (np.hypot(X - .5, y - .62) < .17), hexc('9fb4c0')); [put(c, (np.abs(X - .5 - a) < .035) * (y > .92) * (y < 1.04), hexc('4a4a44')) for a in (-.32, -.16, 0, .16, .32)]; [put(c, (np.abs(X - .5 - a) < .05) * (y < .55), hexc('6a5a38')) for a in (-.32, .32)]; put(c, ln(y - .86, .012) + ln(y - 1.12, .018), WH); put(c, y < .28, hexc('c9c1b0')); put(c, (y < .28) * (np.sin(X * 25 + 3 * np.sin(y * 30)) > .3), hexc('3c3a38'))      # arcade on the square
            else: put(c, np.ones(n), pick('e9e1cf', 'd8c39a')); put(c, np.hypot(X - .5, (y - .72) * 1.7) < .40, WH); put(c, np.hypot(X - .5, (y - .72) * 1.7) < .36, hexc('dcd4c4')); [(put(c, np.hypot(X - .5 - a, (y - .74 - b_) * 1.5) < .13, hexc('d08a2e')), put(c, np.hypot(X - .5 - a, (y - .75 - b_) * 1.5) < .10, hexc('f0c24a')), put(c, np.hypot(X - .48 - a, (y - .76 - b_) * 1.5) < .035, hexc('6a3312'))) for a, b_ in ((-.15, .05), (.14, .07), (0, -.08))]      # custard tarts
            if k not in (4, 7) and q.random() < .4: put(c, (y < .16), pick('f2efe6', 'b9241c', '1f3f78')); put(c, ln(y - .08, .025) * (np.abs(X - .5) < .3) * (np.sin(X * 85 + i) > -.5), hexc('3a3a3a') if c[4, 4].mean() > .6 else WH)
            put(c, (X < .035) + (X > .965) + (y < .035) + (y > 1.465), hexc('f0ede4'))
        return f
    for i in range(8): cell(i % 4 * 256, i // 4 * 256, 256, 256, plate(i)); cell(i * 128, 512, 128, 128, tile(i)); cell(i * 128, 640, 128, 128, tin(i))
    cell(0, 768, 128, 128, cork)
    for i in range(40): cell(1024 + i % 8 * 128, i // 8 * 192, 128, 192, card(i))
    save(S, 'wares_c', 88)

def edge():
    """Front of a balcony slab, 8 m long by one slab high: white marble, joints, black run-off from the top (photo 296)."""
    global R; R = np.random.default_rng(296); h, w = 128, 2048; y, x = np.mgrid[0:h, 0:w]; v = y / h; a, b, d = fbm(h, w, 1.6), fbm(h, w, 1, 6), fbm(h, w, 1.9)
    c = hexc('dedbd3') * (1 + .03 * a + .02 * b)[..., None]; c *= 1 - (np.exp(-(a / .06) ** 2) * smooth(0, 1.2, d))[..., None] * np.array([.05, .06, .08]); f = np.repeat(fbm(8, w, .8, 4)[:1], h, 0); g = np.repeat(np.clip(fbm(8, w, 1.2, 3)[:1], -1.2, 1.4), h, 0)
    run = np.clip(f + .8 * g - .5, 0, 1.6) * np.exp(-(1 - v) / np.clip(.18 + .30 * g, .06, .8)); moss = smooth(.80, 1.05, v + .09 * b + .05 * f) * smooth(-1, 1.2, g + .5 * f); c *= 1 - np.clip(.50 * run + .55 * moss, 0, .74)[..., None] * np.array([.80, .82, .86])
    c *= 1 - (.30 * smooth(.16, 0, v) * (1 + .3 * b))[..., None] * np.array([.7, .8, 1]); j = np.abs((x / w * 7 + .5) % 1 - .5); c *= 1 - .5 * (j < .0022)[..., None]; save(c, 'edge_c', 86); save(normal(.5 * b + .5 * a, .05), 'edge_n', 78)
    n = 512; a, b, d = fbm(n, n, 1.9), fbm(n, n, 1.2, 3), fbm(n, n, 1.6, 1); vein = np.exp(-(a / .10) ** 2); c = hexc('d8c6a6') * (1 + .04 * d + .03 * b)[..., None]; c += (smooth(-.2, 1.6, b + .6 * d) * .55)[..., None] * (hexc('d6b6a2') - c); c += (vein * .5)[..., None] * (hexc('ebe1cb') - c); c *= 1 - (np.exp(-((d - .4) / .05) ** 2) * .22)[..., None]; save(c, 'marble_c', 86)      # Nicola's two columns: pale yellow-beige clouded with pink (photos 294, 295)

if __name__ == '__main__': tiles(); interiors(); hill()
