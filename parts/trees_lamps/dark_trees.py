# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Three tall dark kinds for zone_trees.py: cedar (flat branches with needles in storeys, sky between them), evergreen (magnolia, rubber tree: dense, nearly closed crown), araucaria (straight, branches in storeys).
Their leaves stand in a third column of the sheet, only in files that use them: dark_atlas(). Models 9 m high like the others."""
import math
import numpy as np
from PIL import Image, ImageDraw
CELLS = dict(leaves_spray=(1024, 0, 512, 448), leaves_broad=(1024, 448, 512, 320), leaves_storey=(1024, 768, 512, 256))
TINT = dict(cedar=(.235, .365, .175), evergreen=(.195, .345, .105), araucaria=(.195, .345, .135))      # looks light here; in the page the shaded side was black with half of it

def sheet(river):
    """1536 x 1024: the river sheet, right of it sprays in grey (the tree's colour is on its corners)."""
    K = 3; im = Image.new('RGBA', (512 * K, 1024 * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = np.random.default_rng(5)
    grey = lambda lo, hi: (int(v := R.uniform(lo, hi)), int(v * 1.02), int(v * .96), 255)
    def needled(x, y, a, L, side):      # a flat branch: side twigs apart from each other, each with short needles; sky between them
        n = int(L / (5 * K)); px, py = x, y
        for i in range(n):
            t = i / n; a += R.normal(0, .02 if side else .05); qx, qy = px + math.cos(a) * L / n, py - math.sin(a) * L / n; d.line([px, py, qx, qy], fill=(104, 88, 70, 255) if side and t < .8 else grey(80, 130), width=int((4.5 - 3 * t if side else 2.2) * K))
            for e in (-1, 1):      # needles
                if not side or t > .5: r = R.uniform(8, 12) * K; b = a + e * R.uniform(.7, 1.0); d.line([px, py, px + math.cos(b) * r, py - math.sin(b) * r], fill=grey(95, 200), width=int(2.6 * K))
            if side and i % 5 == 2 + (i // 5) % 2: [needled(px, py, a + e * R.uniform(.85, 1.1), (122 * math.sin(math.pi * min(1, .20 + .80 * t)) ** .7 + 10) * R.uniform(.75, 1.08) * K, 0) for e in (-1, 1)]
            px, py = qx, qy
    whole = im
    for c in range(2):      # each in its own picture, so that nothing reaches into the next cell
        one = Image.new('RGBA', (256 * K, 448 * K), (0, 0, 0, 0)); d = ImageDraw.Draw(one); needled(128 * K, 444 * K, math.pi / 2, 424 * K, 1); whole.paste(one, (256 * c * K, 0))
    d = ImageDraw.Draw(im)
    for c in range(2):      # broad oval leaves in tufts
        for i in range(210):
            t = math.sqrt(R.random()); a = R.uniform(0, 6.283); x, y = (256 * c + 128 + 104 * t * math.cos(a)) * K, (448 + 160 + 136 * t * math.sin(a)) * K; b = R.uniform(0, 3.14); L, W = R.uniform(15, 22) * K, R.uniform(5.5, 8) * K; q = np.arange(10) * .6283
            p = [(x + L * math.cos(s) * math.cos(b) - W * math.sin(s) * math.sin(b), y + L * math.cos(s) * math.sin(b) + W * math.sin(s) * math.cos(b)) for s in q]; g = grey(70 + 90 * i / 210, 110 + 110 * i / 210); d.polygon(p, fill=g); d.line([p[0], p[5]], fill=(min(255, g[0] + 28),) * 3 + (255,), width=K)
    for r in range(2):      # one storey branch, foot left, tip right
        y = (768 + 64 + 128 * r) * K; d.line([0, y, 500 * K, y], fill=(120, 104, 84, 255), width=5 * K)
        for i in range(74): t = i / 74; x = (8 + 486 * t) * K; [d.line([x, y, x + R.uniform(16, 30) * K, y + s * (52 * math.sin(math.pi * min(1, .12 + t * .9)) ** .6 * R.uniform(.75, 1.08) + 4) * K], fill=grey(95, 190), width=int(6.5 * K)) for s in (-1, 1)]
    own = im.resize((512, 1024), Image.LANCZOS); out = Image.new('RGBA', (1536, 1024)); out.paste(river, (0, 0)); out.paste(own, (1024, 0)); return out

def grow(R_, kind, far):
    R = np.random.default_rng([31, len(kind)]); t = R_.Tree(); UP, unit = R_.UP, R_.unit; tint = np.array(TINT[kind]); bark = (.30, .24, .19)
    def card(mat, foot, tip, w, side, n, col, c=None):
        c = R.integers(2) if c is None else c; u0, u1 = (.5 * c, .5 * c + .5)
        if mat == 'leaves_storey': uv = [(0, u0 + .02), (0, u1 - .02), (1, u1 - .02), (1, u0 + .02)]
        else: uv = [(u0, 1), (u1, 1), (u1, 0), (u0, 0)]
        s = unit(side) * w / 2; R_.quad(t, mat, [foot - s, foot + s, tip + s, tip - s], uv, col, unit(n))
    def core(rows):      # dark inside, no sky through the middle: [(z, r), ...]
        n = 5 if far else 7; ring = lambda z, r: [np.array((r * math.cos(a), r * math.sin(a), z)) for a in np.arange(n + 1) * math.tau / n]
        for (z0, r0), (z1, r1) in zip(rows, rows[1:]):
            A, B = ring(z0, r0), ring(z1, r1)
            for i in range(n): R_.quad(t, 'kit_bark_palm', [A[i], A[i + 1], B[i + 1], B[i]], [(.3, .30), (.5, .30), (.5, .34), (.3, .34)], tint * .42, unit(A[i] + B[i]) * (1, 1, .3))
    R_.limb(t, 'kit_bark_palm', [(0, 0, -.2), (.04, .02, 3.), (0, 0, 8.2)], [dict(cedar=.25, araucaria=.20).get(kind, .30), dict(cedar=.14, araucaria=.14).get(kind, .19), .03], 4 if far else 8, col=bark, tile=4.)
    if kind == 'cedar':
        core([(1.5, .16), (8.6, .03)]); m = 9 if far else 12
        for k in range(m):      # storeys of flat branches, sky between them; no two alike
            f = k / (m - 1); z = 1.45 + 6.9 * f ** .95 + (R.uniform(-.13, .13) if 0 < k < m - 1 else 0); n = 5 if far else 8 - 2 * (f > .7); turn = R.uniform(0, 6.28)
            for j in range(n):
                a = turn + j * math.tau / n + R.uniform(-.22, .22); out = np.array((math.cos(a), math.sin(a), 0)); side = np.cross(UP, out); L = (2.9 * (1 - f) ** .62 + .34) * (R.uniform(.78, 1.08) if far else R.uniform(.50, 1.16)) * (.86 if k == 0 else 1); y = z + (0 if far else R.uniform(-.24, .24)); at = lambda s: out * L * s + UP * (y + L * (.16 * s - .20 * s * s)); c = tint * R.uniform(.75, 1.22) * (.78 + .30 * f)      # rises, then the tip bends down
                if not far and j % 3 == 0: R_.limb(t, 'kit_bark_palm', [tuple(at(0)), tuple(at(.55))], [.05 * (1.2 - f), .015], 3, col=bark)
                w = .44 * L + (.62 if far else .40)
                for roll in ((.6, -.6) if far else (.12, .75, -.75)): card('leaves_spray', at(.06 if far else .14), at(1.05), w * (1 if roll > .5 or far else .9), side + UP * roll, UP + out * .25, c * (1 if roll < .5 else .86))
                if j % 2 == 0 and f < .9: h = (.75 if far else .62) * (1.15 - f); p = UP * (y + .16) + out * .30 * (1.2 - f); card('leaves_spray', p - side * h, p + side * h, h * 1.15, UP + out * .5, out + UP * .4, c * .72)      # twigs in front of the trunk
                if not far and L > .9:
                    for e in (-1, 1): p = at(R.uniform(.36, .52)); q = out + e * side * R.uniform(.75, 1.05); card('leaves_spray', p, p + unit(q) * L * R.uniform(.46, .62) - UP * .05 * L, .34 * L + .24, np.cross(UP, unit(q)) + UP * R.uniform(-.5, .5), UP + out * .25, c * R.uniform(.8, 1.05))
        card('leaves_spray', np.array((0, 0, 8.1)), np.array((.05, 0, 9.0)), .5, np.array((1., 0, 0)), UP, tint); card('leaves_spray', np.array((0, 0, 8.1)), np.array((.05, 0, 9.0)), .5, np.array((0, 1., 0)), UP, tint)
    elif kind == 'evergreen':
        core([(2.6, .4), (3.5, 1.35), (5.6, 1.35), (7.4, .6), (8.0, .1)]); heaps = [((0, 0, 6.5), (1.85, 1.85, 2.2))] + [((1.45 * math.cos(a), 1.45 * math.sin(a), z), (r, r, r * 1.12)) for a, z, r in ((.3, 3.9, 1.55), (1.6, 4.7, 1.45), (2.7, 3.6, 1.5), (3.9, 4.9, 1.5), (5.2, 3.9, 1.6), (4.6, 6.2, 1.15), (1.0, 6.3, 1.2))]
        many = 12 if far else 62
        for h, (c, s) in enumerate(heaps):
            c, s = np.array(c), np.array(s)
            for i in range(many):
                z = 1 - 1.72 * (i + .5) / many; a = i * 2.39996 + h; f = math.sqrt(1 - z * z); out = np.array((f * math.cos(a), f * math.sin(a), z)); p = c + out * s * R.uniform(.80, 1.02)
                if any(j != h and (((p - np.array(d)) / np.array(e)) ** 2).sum() < .66 for j, (d, e) in enumerate(heaps)): continue
                w = R.uniform(.85, 1.2) * (2.1 if far else 1.); u = unit(UP * R.uniform(.2, 1.) + out * R.uniform(0, .5) + R.normal(0, .5, 3)); side = np.cross(u, out + R.normal(0, .35, 3)); card('leaves_broad', p - u * w * .6, p + u * w * .6, w, side, out + UP * .5, tint * R.uniform(.70, 1.28) * (.50 + .50 * np.clip((p[2] - 1.8) / 5, 0, 1)))
    else:
        core([(1.4, .16), (8.4, .03)]); m = 13
        for k in range(m):
            f = k / (m - 1); z = 1.3 + 7.3 * f ** .95; reach = 2.05 * (1 - f) ** .8 + .22; n = 5 if far else 7
            for j in range(n):
                a = (j + .5 * (k % 2)) * math.tau / n + R.uniform(-.10, .10); out = np.array((math.cos(a), math.sin(a), 0)); side = np.cross(UP, out); L = reach * R.uniform(.88, 1.08); foot = UP * z + out * .05; tip = foot + out * L + UP * (.10 + .10 * f) * L; c = tint * R.uniform(.8, 1.2) * (.75 + .35 * f)
                card('leaves_storey', foot, tip, .40 * L + (.34 if far else .22), side + UP * (.55 * (-1) ** j if far else 0), UP + out * .2, c)
                if not far: card('leaves_storey', foot, tip, .22 * L + .12, UP + side * .3, side * .5 + UP * .5 + out * .3, c * .85)
        card('leaves_spray', np.array((0, 0, 8.4)), np.array((0, 0, 9.0)), .3, np.array((1., 0, 0)), UP, tint)
    return lift(t)

def seen(t, S=.4, STEP=.5):
    """leafSky as the page counts it (crownShade in app/rossio.js), one number a corner"""
    parts = [q for l in t.m.values() for q in l]; T = np.concatenate([q[0] for q in parts]); lo = T.reshape(-1, 3).min(0); n = np.ceil((T.reshape(-1, 3).max(0) - lo) / S).astype(int) + 1; area = np.zeros(n)
    np.add.at(area, tuple(np.floor((T.mean(1) - lo) / S).astype(int).T), np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2)
    ways = [((0, 0, 1), 1.6), ((0, 0, -1), .3)] + [w for k in range(4) for w in (((math.cos(k * 1.571), math.sin(k * 1.571), 1), 1), ((math.cos(k * 1.571 + .785), math.sin(k * 1.571 + .785), .15), .7))]
    g = np.stack(np.meshgrid(*map(np.arange, n), indexing='ij'), -1); sky = np.zeros(n)
    for d, w in ways:
        d = np.array(d, float) / np.linalg.norm(d); leaf = np.zeros(n)
        for r in range(1, 16): k = np.floor(g + d * r * STEP / S + .5).astype(int); ok = ((k >= 0) & (k < n)).all(-1); leaf[ok] += area[tuple(k[ok].T)]
        sky += w * np.exp(-.3 * leaf / S ** 3 * STEP)
    sky /= sum(w for _, w in ways); q = (T.reshape(-1, 3) - lo) / S - .5; f = np.floor(q).astype(int); s = np.zeros(len(q)); W = np.zeros(len(q))
    for k in range(8): j = f + (k & 1, k >> 1 & 1, k >> 2); ok = ((j >= 0) & (j < n)).all(1); w = np.where(ok, np.prod(1 - np.abs(q - j), 1), 0); s += w * sky[tuple(np.clip(j, 0, n - 1).T)]; W += w
    return (s / np.maximum(W, 1e-9)).reshape(-1, 3)

def lift(t, least=.62, most=2.4):
    """The page takes a big leaf card for a solid lump, so crowns of few big cards go black from below: their corners get back what is missing up to `least` of the sky; the far form, with fewer cards, sees about that much, so the change does not jump"""
    s = seen(t); i = 0
    for m, l in t.m.items():
        for k, (T, UV, C, N) in enumerate(l): l[k] = (T, UV, np.minimum(C * np.clip(least / np.maximum(s[i:i + len(T)], .01), 1, most)[..., None], .95), N); i += len(T)
    return t
