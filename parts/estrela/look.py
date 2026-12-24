# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the finished files with sun and shadow without browser or Blender (depth buffer of parts/panteao/look.py):
sh: uv run -q --with numpy --with pillow python parts/estrela/look.py <view> [...] [--far] [--width 900]     -> cache/look-<view>.jpg. A view of VIEWS, or x,y,z,lookx,looky,lookz,mm"""
import importlib.util as il, json, math, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent / 'panteao')); s = il.spec_from_file_location('p_look', HERE.parent / 'panteao/look.py'); L = il.module_from_spec(s); s.loader.exec_module(L)
C = json.loads((HERE / 'data/church.json').read_text()); W = lambda u, v: (C['origin'][0] + C['U'][0] * u + C['V'][0] * v, C['origin'][1] + C['U'][1] * u + C['V'][1] * v)
VIEWS = dict(front=(*W(0, 62), 66, *W(0, 0), 86, 24), close=(*W(3, 24), 64.7, *W(0, 0), 74, 22), corner=(*W(45, 40), 64.6, *W(0, -15), 84, 24), square=(-1792, 590, 65.2, -1745, 535, 78, 22), dome=(*W(60, 60), 100, *W(0, -40), 105, 60), air=(-1650, 420, 170, -1720, 560, 62, 24),
    garden=(-1650, 640, 72, -1596, 674, 68, 28), band=(-1618, 668, 67.6, -1596, 674, 69, 30), gate=(*W(0, 32), 64.6, *W(0, 62), 65, 24), street=(-1655, 487, 64.2, -1580, 405, 58, 28), down=(-1530, 372, 53, -1430, 325, 44, 28), far=(-240, 230, 95, -1760, 505, 95, 300))
def main():
    far = '--far' in sys.argv; w = int(sys.argv[sys.argv.index('--width') + 1]) if '--width' in sys.argv else 900; h = w * 2 // 3; names = [a for a in sys.argv[1:] if a in VIEWS or a.count(',') == 6]
    parts = [q for n in ('far' if far else 'part', 'floor', *(['houses'] if (HERE / 'cache/houses.glb').exists() else [])) for q in L.load(HERE / (f'cache/{n}.glb' if n == 'houses' else f'{n}.glb'))]; P, N, C_, U = (np.concatenate([p[i] for p in parts]) for i in range(4)); own = np.repeat(np.arange(len(parts)), [len(p[0]) for p in parts]); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    az = math.radians(255); el = .62; sun = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
    if '--morning' in sys.argv: az = math.radians(35); sun = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
    sx = np.cross((0, 0, 1), sun); sx /= np.linalg.norm(sx); sy = np.cross(sun, sx)
    for k in names:
        v = VIEWS[k] if k in VIEWS else [float(c) for c in k.split(',')]; eye, at, mm = np.array(v[:3], float), np.array(v[3:6], float), v[6]; f = at - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); F = w * mm / 36; q = P - eye; z = q @ f; x, y = q @ r, q @ u; see = (z.min(1) > .25) & ((fn * q[:, 0]).sum(1) < 0) & ((x / np.maximum(z, .1)).min(1) < 18 / mm) & ((x / np.maximum(z, .1)).max(1) > -18 / mm) & ((y / np.maximum(z, .1)).min(1) < 12 / mm) & ((y / np.maximum(z, .1)).max(1) > -12 / mm); keep = np.flatnonzero(see); zz = z[keep]
        _, I, K = L.raster(w / 2 + F * x[keep] / zz, h / 2 - F * y[keep] / zz, 1 / zz, w, h); hit = I >= 0; t = keep[I[hit]]; g = K[hit] / z[t]; g /= g.sum(1)[:, None]; mix = lambda A: (A[t] * g[..., None]).sum(1); p, m, c, uv = mix(P), mix(N), mix(C_), mix(U); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-9; o = own[t]
        mid = np.median(p, 0); n = 1400; span = min(260, 2.4 * np.percentile(np.linalg.norm(p - mid, axis=1), 80) + 40); s = n / span; to = lambda p: ((p - mid) @ sx * s + n / 2, (p - mid) @ sy * s + n / 2, p @ sun); a, b, d = to(P); near = (a.max(1) > 0) & (a.min(1) < n) & (b.max(1) > 0) & (b.min(1) < n); shade, _, _ = L.raster(a[near], b[near], d[near], n, n)
        for i, part in enumerate(parts):
            if part[4] is not None:
                e = o == i
                if not e.any(): continue
                T = part[4]; b_ = max(1, int(np.median(z[t[e]].mean(1)) / F * T.shape[0] / 4)); b_ = min(b_, T.shape[0] // 2); T = T[:T.shape[0] // b_ * b_, :T.shape[1] // b_ * b_].reshape(T.shape[0] // b_, b_, T.shape[1] // b_, b_, 3).mean((1, 3)) if b_ > 1 else T; j = uv[e] % 1; c[e] *= T[(j[:, 1] * T.shape[0]).astype(int) % T.shape[0], (j[:, 0] * T.shape[1]).astype(int) % T.shape[1]]
        X, Y, d = to(p + m * .08); lit = np.zeros(len(p))
        for dx, dy in ((0, 0), (.7, .3), (-.4, .6)): i, j = (X + dx).astype(int), (Y + dy).astype(int); inn = (i >= 0) & (i < n) & (j >= 0) & (j < n); lit += np.where(inn, shade[np.clip(j, 0, n - 1), np.clip(i, 0, n - 1)] < d + .15, 1) / 3
        light = 2.9 * lit[:, None] * np.clip(m @ sun, 0, 1)[:, None] * np.array([1, .90, .76]) + (.62 + .28 * m[:, 2:]) * np.array([.70, .80, 1.]) + .16 * np.clip(-m[:, 2:] + .4, 0, 1); im = np.zeros((h, w, 3)); im[:] = (.22, .36, .62); im[hit] = np.clip(c * light, 0, None) * .62; im = 1 - np.exp(-1.35 * im); f_ = HERE / f'cache/look-{k if k in VIEWS else "x"}{"-far" if far else ""}.jpg'; Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(f_, quality=88); print(f_.name, 'visible triangles', len(np.unique(t)))
if __name__ == '__main__': main()
