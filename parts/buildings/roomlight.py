# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light for the shops: the page has none behind glass. Every plain painted face of a room gets its colour times the light of the shop's own lamps (with shadows) as a spot in one picture that shines weakly.
    r = Rooms(); r.shine(whole_mesh, part_mesh) for each shop; r.save('shops_lit_c')   # before build(); the faces then use material 'shops_lit'"""
import math, numpy as np, tex
from mathutils import Vector
from mathutils.bvhtree import BVHTree
LAMP = dict(cool=(.95, .97, 1, 1.), glow=(1, .72, .42, 2.2), cove=(1, .95, .88, 1.2), covewarm=(1, .74, .46, 1.2)); SIZE, SMALL, BIG = 1024, 4, 32

class Rooms:
    def __init__(s): s.cells = []      # (part mesh, face, colours: one or BIG x BIG)
    def shine(s, whole, part, front=-.2, level=.75, extra=()):
        V = np.array(whole.v); solid = [f for f, m in zip(whole.f, whole.m) if m not in LAMP and 'glass' not in m]; tree = BVHTree.FromPolygons([Vector(v) for v in whole.v], solid); lamps = {}
        def normal(v): n = np.cross(v[1] - v[0], v[2] - v[0]) + (np.cross(v[2] - v[0], v[3] - v[0]) if len(v) > 3 else 0); a = np.linalg.norm(n); return n / (a + 1e-12), a / 2
        for f, m in zip(whole.f, whole.m):
            if m in LAMP: v = V[f]; n, a = normal(v); c = v.mean(0); k = lamps.setdefault((m, *(c / (.5, .7, .4)).round()), [np.zeros(3), np.zeros(3), 0.]); k[0] += c * a; k[1] += n * a; k[2] += a
        lamps = [(c / a, n / a, a, np.array(LAMP[k[0]][:3]) * LAMP[k[0]][3]) for k, (c, n, a) in lamps.items()] + [tuple(np.array(x, float) if np.ndim(x) else x for x in e) for e in extra]
        def light(p, n):
            day = .10 * math.exp(-max(0, front - p[0]) / 1.1) * (.35 + .65 * max(0, n[0])); L = np.array([.85, .93, 1]) * day + .012
            for c, ln, a, col in lamps:
                d = c - p; r = math.sqrt(d @ d) + 1e-6; d = d / r; k = max(0, n @ d) * max(.15, -(ln @ d)) * a / (math.pi * (r * r + .15))
                if k > 1e-4 and tree.ray_cast(Vector(p + n * .012), Vector(d), r - .06)[0] is None: L = L + k * col
            return L
        P, T = np.array(part.v), np.array(part.t); new = []
        for i, (f, m) in enumerate(zip(part.f, part.m)):
            if m != 'matte': continue
            v, t = P[f], T[f]; n, a = normal(v)
            if a > .12 and len(f) == 4:
                w = (np.arange(BIG) + .5) / BIG; k = 8; g = (np.arange(k) + .5) / k; at = lambda u, z, q: (q[0] * (1 - u) + q[1] * u) * (1 - z) + (q[3] * (1 - u) + q[2] * u) * z
                L = np.array([[light(at(u, z, v), n) for u in g] for z in g]); ip = lambda A, ax: np.apply_along_axis(lambda y: np.interp(w, g, y), ax, A); c = ip(ip(L, 0), 1) * np.array([[at(u, z, t) for u in w] for z in w])
            else: c = t.mean(0) * light(v.mean(0), n)
            new.append([part, i, c])
        if not new: return
        top = np.percentile([np.max(c) if np.ndim(c) == 1 else np.percentile(c, 90) for *_, c in new], 93); s.cells += [(p, i, np.clip(c / top * level, 0, 1)) for p, i, c in new]; print(f'room light: {len(lamps)} lamps, {len(new)} faces')
    def save(s, name):
        a = np.zeros((SIZE, SIZE, 3), np.float32); big = [c for c in s.cells if np.ndim(c[2]) > 1]; small = sorted((c for c in s.cells if np.ndim(c[2]) == 1), key=lambda c: (round(float(c[2][0] - c[2][2]) * 9), c[2].sum())); n = SIZE // BIG; assert len(big) <= n * n, len(big)
        for j, (p, i, c) in enumerate(big):
            y, x = j // n * BIG, j % n * BIG; a[y:y + BIG, x:x + BIG] = c; e = [(x + 1) / SIZE, (x + BIG - 1) / SIZE, (y + 1) / SIZE, (y + BIG - 1) / SIZE]; p.uv[i] = [(e[0], e[2]), (e[1], e[2]), (e[1], e[3]), (e[0], e[3])]; p.m[i] = name[:-2]
        y0 = math.ceil(len(big) / n) * BIG; n = SIZE // SMALL; room = n * ((SIZE - y0) // SMALL); step = math.ceil(len(small) / room)      # neighbours in colour share a spot when there are too many
        for j, (p, i, c) in enumerate(small): k = j // step; y, x = y0 + k // n * SMALL, k % n * SMALL; a[y:y + SMALL, x:x + SMALL] = c; p.uv[i] = [((x + SMALL / 2) / SIZE, (y + SMALL / 2) / SIZE)] * len(p.f[i]); p.m[i] = name[:-2]
        print('room light picture:', len(big), 'large,', len(small), 'small, shared by', step); tex.save(np.where(a < .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055), name, 92)
