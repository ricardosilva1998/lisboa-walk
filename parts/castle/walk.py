# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Self-check: where can one walk? Floods from the bridge over all floors of the near castle (same rules as far/main.js: up 1.1 m, down 1.2 m, 45 cm free round the body) and prints what is reached.
uv run -q --with numpy --with scipy python parts/castle/walk.py [picture.png]      after near.py"""
import collections, functools, json, math, sys
import numpy as np
import plan
D = np.load(plan.HERE/'cache/part.npz'); T = np.concatenate([D[k[:-1] + 'P'][D[k]] for k in D.files if k.endswith('/I') and not k.startswith('rail') and not k.split('/')[0].endswith(('_stain', '_soil', '_flag', '_leaf'))]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = n[:, 2]/(np.linalg.norm(n, axis=1) + 1e-12); T, up, d = T[abs(up) > .1], up[abs(up) > .1], n[abs(up) > .1, 2]
C = .25; X0, Y0, X1, Y1 = 365, -375, 650, -40; over = collections.defaultdict(list)
for t, u, dd in zip(T, up, d):
    a, b, c = t; i0, i1 = max(math.ceil((t[:, 0].min() - X0)/C), 0), min(math.floor((t[:, 0].max() - X0)/C), int((X1 - X0)/C)); j0, j1 = max(math.ceil((t[:, 1].min() - Y0)/C), 0), min(math.floor((t[:, 1].max() - Y0)/C), int((Y1 - Y0)/C))
    if i1 < i0 or j1 < j0: continue
    i, j = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing='ij'); x, y = X0 + i*C, Y0 + j*C; v = ((x - a[0])*(c[1] - a[1]) - (y - a[1])*(c[0] - a[0]))/dd; w = ((b[0] - a[0])*(y - a[1]) - (b[1] - a[1])*(x - a[0]))/dd; ok = (v > -1e-4) & (w > -1e-4) & (v + w < 1.0001); z = a[2] + v*(b[2] - a[2]) + w*(c[2] - a[2])
    for p, q, h in zip(i[ok], j[ok], z[ok]): over[int(p), int(q)].append((float(h), float(u)))
g = plan.city_ground(); ix, iy = np.meshgrid(np.arange(-3, int((X1 - X0)/C) + 4), np.arange(-3, int((Y1 - Y0)/C) + 4), indexing='ij'); GR = np.asarray(g((X0 + ix*C).ravel(), (Y0 + iy*C).ravel())).reshape(ix.shape)
@functools.cache
def floor(i, j, top): return max([h for h, u in over[i, j] if u > .6 and h <= top] + [h for h in (float(GR[i + 3, j + 3]),) if h <= top], default=None)
@functools.cache
def solid(i, j, feet): f = [q for q in over[i, j] if q[0] > feet + .6]; return bool(f) and min(f)[1] > 0
RING = [(round(.45*math.cos(k)/C), round(.45*math.sin(k)/C)) for k in np.arange(8)*math.pi/4]
SHUT = set()                                                                                        # the page's wall lines (walls.json): nearer than 25 cm no one stands
for ax, ay, bx, by, *_ in json.loads((plan.HERE/'walls.json').read_text())['walls']:
    for f in np.linspace(0, 1, max(int(math.hypot(bx - ax, by - ay)/.1), 1) + 1): x, y = (ax + (bx - ax)*f - X0)/C, (ay + (by - ay)*f - Y0)/C; SHUT |= {(i, j) for i in range(math.floor(x), math.floor(x) + 2) for j in range(math.floor(y), math.floor(y) + 2)}
def flood(x, y, z):
    s = (round((x - X0)/C), round((y - Y0)/C)); seen = {(*s, round(z))}; todo = [(*s, z)]; out = []
    while todo:
        i, j, z = todo.pop(); out.append((i, j, z))
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p, q = i + di, j + dj
            if not (0 <= p < (X1 - X0)/C and 0 <= q < (Y1 - Y0)/C): continue
            h = floor(p, q, z + 1.1)
            if h is None or h < z - 1.2 or (p, q, round(h)) in seen or (p, q) in SHUT or solid(p, q, h) or any(solid(p + a, q + b, h) for a, b in RING): continue
            seen.add((p, q, round(h))); todo.append((p, q, h))
    return out
if __name__ == '__main__':
    out = flood(483, -194, 83.4); P = np.array([(X0 + i*C, Y0 + j*C, z) for i, j, z in out]); has = lambda x, y, z, r=1.2: bool((np.hypot(P[:, 0] - x, P[:, 1] - y) < r)[abs(P[:, 2] - z) < .8].any()) if len(P) else False
    has = lambda x, y, z, r=1.2: bool(((np.hypot(P[:, 0] - x, P[:, 1] - y) < r) & (abs(P[:, 2] - z) < .8)).any())
    spots = {'square, statue': (plan.STATUE[0] + 2.5, plan.STATUE[1], float(plan.city_ground()(plan.STATUE[0] + 2.5, plan.STATUE[1]))), 'square, west': (412, -315, 76.8), 'square, south corner': (424, -355, 76.9), 'square, east corner': (461, -340, 77.0), 'gate lane': (500, -180, 84.2), 'yard east': (505, -150, 86), 'yard west': (470, -140, 88), 'high terrace': (462, -168, 88.6), 'platform': (500, -171, 89.3), 'outer wall walk': (492, -182.9, 87.15)}
    A, B, L, t, m = plan.unit(plan.STAIR['a'], plan.STAIR['b']); spots['long stairs, half way'] = (*(A + t*L/2), sum(plan.STAIR['z'])/2); spots['tower of São Lourenço'] = (449.9, -56.0, 65.6)
    for w, (a, b, l, r, z, side) in plan.WALLS.items():
        if w[:4] in ('link', 'cour', 'stub', 'ruin'): continue                                # not open to visitors, or ruins
        A, B, L, t, m = plan.unit(a, b); c = A + t*L/2 + m*(l - r)/2; spots[w] = (*c, z)
    miss = [k for k, v in spots.items() if not has(*v)]; print(len(out), 'places reached; NOT reached:', miss or 'none')
    if len(sys.argv) > 1:
        from PIL import Image
        im = np.zeros((int((Y1 - Y0)/C) + 1, int((X1 - X0)/C) + 1, 3), np.uint8)
        for (i, j), f in over.items():
            if not f: continue
            h = max(q[0] for q in f)
            if 0 <= j < im.shape[0] and 0 <= i < im.shape[1]: im[-1 - j, i] = int(np.clip((h - 78)*8, 30, 200))
        for i, j, z in out: im[-1 - j, i] = (np.array([255, 120, 0]) if z > 92.5 else np.array([60, 190, 90]))*np.clip((z - 60)/36, .5, 1)
        Image.fromarray(im).resize((im.shape[1]*2, im.shape[0]*2), 0).save(sys.argv[1])
