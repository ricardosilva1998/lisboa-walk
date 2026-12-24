# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes without Blender in seconds, with the sun and its shadows: uv run -q --with numpy --with pillow --with mapbox-earcut python parts/municipio/quick.py out.jpg hall[,square] front[,corner_n] [--far] [--width 1200]
Cameras from cams.json. Checks for holes in numbers and prints triangles."""
import json, math, pathlib, sys, time, types
import numpy as np, mapbox_earcut as cut
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
def tess(rings): p = [np.array([list(v)[:2] for v in r], np.float64) for r in rings]; return cut.triangulate_float64(np.vstack(p), np.cumsum([len(r) for r in p]).astype(np.uint32)).reshape(-1, 3).tolist()
g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = tess; m = types.ModuleType('mathutils'); m.Vector = lambda t: tuple(t); m.Matrix = m.noise = None; m.geometry = g; sys.modules.update({'bpy': types.ModuleType('bpy'), 'bmesh': types.ModuleType('bmesh'), 'mathutils': m, 'mathutils.geometry': g})
import common; t0 = time.time(); M = common.Mesh()
for n in sys.argv[2].split(','): k = len(M.f); __import__(n).build(M); print(n, sum(len(q) - 2 for q in M.f[k:]), 'triangles', round(time.time() - t0, 1), 's')
V = np.array(M.v); print('low', V.min(0).round(2), 'high', V.max(0).round(2)); assert np.isfinite(V).all()
SUN = np.array(json.loads((HERE.parents[1] / 'layout.json').read_text())['sun']['to_sun_xyz']); SUN /= np.linalg.norm(SUN)
I, F = [], []
for i, q in enumerate(M.f):      # fans are right only for convex faces, as in the export of quads
    for j in range(1, len(q) - 1): I.append((q[0], q[j], q[j + 1])); F.append(i)
I = np.array(I); N = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); ok = np.linalg.norm(N, axis=1) > 1e-9; I, N, F = I[ok], N[ok], np.array(F)[ok]; N /= np.linalg.norm(N, axis=1)[:, None]
COLS = np.array([np.array(common.COL[M.m[f]]) * np.array(M.t[M.f[f][0]]) for f in F])
def raster(P, z, W, H, ids, persp=True):
    """z-buffer: depth and number of the nearest triangle."""
    D = np.full((H, W), np.inf); K = np.full((H, W), -1)
    for i in ids:
        a, b, c = P[I[i]]; lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)), 0).astype(int); hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)) + 1, (W, H)).astype(int)
        if (hi <= lo).any(): continue
        x, y = np.arange(lo[0], hi[0]) + .5, (np.arange(lo[1], hi[1]) + .5)[:, None]; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        u = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d; v = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d; q = z[I[i]]; w = q[0] + u * (q[1] - q[0]) + v * (q[2] - q[0]); s = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (w < D[lo[1]:hi[1], lo[0]:hi[0]])
        D[lo[1]:hi[1], lo[0]:hi[0]][s] = w[s]; K[lo[1]:hi[1], lo[0]:hi[0]][s] = i
    return D, K
W = int(sys.argv[sys.argv.index('--width') + 1]) if '--width' in sys.argv else 1100; H = W * 2 // 3
r = np.cross((0, 0, 1), SUN); r /= np.linalg.norm(r); u = np.cross(SUN, r); S = 1600; s2 = np.c_[V @ r, V @ u]; lo = s2.min(0); k = (S - 4) / (s2.max(0) - lo).max(); SP = (s2 - lo) * k + 2; SD, _ = raster(SP, -(V @ SUN), S, S, np.nonzero(N @ SUN > .02)[0]); tiles = []; print('shadow', round(time.time() - t0, 1), 's')
CAM = json.loads((HERE / 'cams.json').read_text())
for name in sys.argv[3].split(','):
    e, l, mm, *sh = CAM[name]; e = np.array(e, float); fw = np.array(l) - e; fw /= np.linalg.norm(fw); rr = np.cross(fw, (0, 0, 1)); rr /= np.linalg.norm(rr); uu = np.cross(rr, fw); f = W * mm / 36; q = V - e; z = q @ fw; cy = H / 2 + (sh[0] * W if sh else 0)
    P = np.c_[W / 2 + f * (q @ rr) / np.maximum(z, .05), cy - f * (q @ uu) / np.maximum(z, .05)]; vis = np.nonzero((z[I].min(1) > .3) & (((V[I[:, 0]] - e) * N).sum(1) < 0))[0]; D, K = raster(P, 1 / -np.maximum(z, .05), W, H, vis); hit = K >= 0
    y, x = np.nonzero(hit); d = -1 / D[hit]; X = e + d[:, None] * (fw + ((x + .5 - W / 2) / f)[:, None] * rr + ((cy - y - .5) / f)[:, None] * uu); n = N[K[hit]]; p = np.c_[X @ r, X @ u]; p = ((p - lo) * k + 2).astype(int).clip(0, S - 1); lit = (-(X @ SUN) < SD[p[:, 1], p[:, 0]] + .12) & (n @ SUN > 0)
    c = COLS[K[hit]] * (1.5 * lit * np.clip(n @ SUN, 0, 1) * np.array([[1], [.95], [.86]]) + (.26 + .10 * n[:, 2]) * np.array([[.92], [1], [1.12]])).T; im = np.full((H, W, 3), (.17, .33, .62)); im[hit] = c; tiles.append(Image.fromarray((np.clip(im / (1 + .25 * im), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))); print(name, round(time.time() - t0, 1), 's')
O = Image.new('RGB', (W, H * len(tiles))); [O.paste(t, (0, H * i)) for i, t in enumerate(tiles)]; O.save(sys.argv[1], quality=88)
