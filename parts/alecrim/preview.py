# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Look at a module's shapes without Blender, in seconds: plain Python, flat colours, faces seen from behind in magenta. For finding mistakes, not for judging looks.
uv run -q --with numpy --with shapely --with pillow python parts/alecrim/preview.py church 'eye x,y,z' 'look x,y,z' lens [far]  -> cache/pv-<module>.jpg"""
import math, pathlib, sys, types
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; mod, eye, look, mm = sys.argv[1], *[np.array([float(v) for v in a.split(',')]) for a in sys.argv[2:4]], float(sys.argv[4]); fn = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != 'far' else mod
sys.argv = ['x', '--', *(['--far'] if 'far' in sys.argv else [])]
from unittest.mock import MagicMock
class Stub(types.ModuleType):
    def __getattr__(s, k): v = MagicMock(); setattr(s, k, v); return v
for n in ('bpy', 'bmesh', 'mathutils', 'mathutils.geometry', 'mathutils.bvhtree', 'cds_paint'): sys.modules[n] = Stub(n)
sys.modules['mathutils'].geometry = sys.modules['mathutils.geometry']; sys.modules['mathutils'].Vector = lambda p: tuple(p); sys.modules['cds_paint'].SIZE = {}
def tess(polys):
    p = [q[:2] for r in polys for q in r]; g = shapely.Polygon([q[:2] for q in polys[0]], [[q[:2] for q in r] for r in polys[1:]]); at = {(round(a, 7), round(b, 7)): i for i, (a, b) in enumerate(p)}
    if not g.is_valid: print('NOT A CLEAN OUTLINE', shapely.is_valid_reason(g), [tuple(np.round(q[:2], 2)) for q in polys[0]][:6])
    return [[at[(round(a, 7), round(b, 7))] for a, b in t.exterior.coords[:3]] for t in shapely.constrained_delaunay_triangles(shapely.make_valid(g)).geoms]
sys.modules['mathutils.geometry'].tessellate_polygon = tess; sys.path[:0] = [str(HERE), str(HERE.parent / 'cais_do_sodre'), str(HERE.parents[1] / 'far')]
import importlib, base
base.K.fuse = lambda m, *a: m; M = importlib.import_module(mod); m = base.Mesh(); getattr(M, fn)(m)
V = np.array(m.v, float); T = np.array(m.t, float); assert np.isfinite(V).all(); bad = set(m.m) - set(base.PICTURES) - set(base.FLAT) - {'clearglass'}; print('faces', len(m.f), 'triangles', sum(len(f) - 2 for f in m.f), 'materials', set(m.m), 'UNKNOWN' if bad else '', bad, 'box', V.min(0).round(2), V.max(0).round(2))
from PIL import Image
f = look - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); q = (V - eye) @ np.stack([r, u, f]).T; W, H = 1100, 1100; F = mm / 36 * W; sx, sy = W / 2 + F * q[:, 0] / q[:, 2], H / 2 - F * q[:, 1] / q[:, 2]
Zb = np.full((H, W), 1e9); I = np.zeros((H, W, 3)) + (.55, .68, .85); S = np.array([-.62, -.45, .64]); S /= np.linalg.norm(S)
for g, mt in zip(m.f, m.m):
    g = [a for i, a in enumerate(g) if i == 0 or a != g[i - 1]]
    if len(g) < 3 or q[g, 2].min() < .3: continue
    p = V[g]; n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(g) - 1)); l = np.linalg.norm(n)
    if l < 1e-12: continue
    n /= l; back = n @ (eye - p.mean(0)) < 0; k = np.array(base.PICTURES[mt][2]) if mt in base.PICTURES else np.array(base.FLAT.get(mt, ((.5,) * 3,))[0]); c = (T[g].mean(0) * k if mt in base.TINTED else k) * (.45 + .75 * max(0, n @ S) + .15 * n[2]); c = np.clip(c, 0, 1) ** .45
    if back: c = np.array([1, 0, 1.])
    tris = [(g[0], g[i], g[i + 1]) for i in range(1, len(g) - 1)]
    if len(g) > 4:                                                   # may be hollow: cut it properly
        e = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); w = np.c_[p @ e, p @ np.cross(n, e)]
        if shapely.Polygon(w).is_valid: tris = [(g[a], g[b], g[d]) for a, b, d in tess([[(*a, 0) for a in w]])]
    for a, b, d in tris:
        x, y, z = sx[[a, b, d]], sy[[a, b, d]], 1 / q[[a, b, d], 2]; x0, x1, y0, y1 = max(0, int(x.min())), min(W - 1, int(x.max()) + 1), max(0, int(y.min())), min(H - 1, int(y.max()) + 1); D = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if x0 > x1 or y0 > y1 or abs(D) < 1e-9: continue
        X, Yy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); w1 = ((X - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (Yy - y[0])) / D; w2 = ((x[1] - x[0]) * (Yy - y[0]) - (X - x[0]) * (y[1] - y[0])) / D; dz = 1 / (z[0] + w1 * (z[1] - z[0]) + w2 * (z[2] - z[0]) + 1e-12); ok = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (dz < Zb[y0:y1 + 1, x0:x1 + 1]); Zb[y0:y1 + 1, x0:x1 + 1][ok] = dz[ok]; I[y0:y1 + 1, x0:x1 + 1][ok] = c
Image.fromarray((I * 255).astype(np.uint8)).save(HERE / f'cache/pv-{fn}.jpg', quality=88)
