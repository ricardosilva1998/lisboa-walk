# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes without Blender and without the queue: finds crashes, counts triangles, draws a rough picture (colour and sun only, no textures).
uv run -q --with numpy --with shapely --with pillow --with scipy python parts/sul_sueste/dry.py view[,view] [module,module] [--far]      (cams.json) -> cache/dry/"""
import importlib, json, math, sys, types
from unittest.mock import MagicMock
import numpy as np, shapely
from PIL import Image
from scipy.spatial import Delaunay
views, mods = sys.argv[1].split(','), (sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2][0] != '-' else ['ground', 'station', 'hall', 'wings', 'terminal', 'things'])
class Vector(tuple):
    def __new__(c, a): return super().__new__(c, map(float, a))
    x, y, z = (property(lambda s, i=i: s[i]) for i in range(3))
    def __sub__(a, b): return Vector(p - q for p, q in zip(a, b))
    def __add__(a, b): return Vector(p + q for p, q in zip(a, b))
    def __mul__(a, k): return Vector(p * k for p in a)
    length = property(lambda s: math.hypot(*s)); normalized = lambda s: s * (1 / (s.length or 1)); cross = lambda a, b: Vector(np.cross(a, b)); dot = lambda a, b: float(np.dot(a, b))
def tessellate_polygon(rings):
    p = np.array([tuple(v) for r in rings for v in r], float); p = p if p.shape[1] == 3 else np.c_[p, 0 * p[:, 0]]; c = p - p.mean(0); ax = np.linalg.svd(c, full_matrices=False)[2][:2]; q = c @ ax.T; n = [len(r) for r in rings]; e = np.cumsum([0, *n]); R = [q[a:b] for a, b in zip(e, e[1:])]
    g = shapely.make_valid(shapely.Polygon(R[0], R[1:])); T = [t for t in shapely.constrained_delaunay_triangles(g).geoms]; return [tuple(int(np.argmin(((q - v) ** 2).sum(1))) for v in list(t.exterior.coords)[:3]) for t in T]
mu = types.ModuleType('mathutils'); mu.Vector = Vector; mu.Matrix = MagicMock(); mu.noise = MagicMock(); ge = types.ModuleType('mathutils.geometry'); ge.tessellate_polygon = tessellate_polygon; ge.delaunay_2d_cdt = lambda p, *a: ([Vector(q) for q in p], [], Delaunay(np.array(p)).simplices.tolist()); mu.geometry = ge; sys.modules.update({'bpy': MagicMock(), 'bmesh': MagicMock(), 'mathutils': mu, 'mathutils.geometry': ge})
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import base, mesh
mesh.text = lambda m, s, *a, **k: None; HERE = base.HERE; P = {**{k: v[2] for k, v in base.PICTURES.items()}, **{k: v[0] for k, v in base.FLAT.items()}, 'clearglass': (.25, .3, .32), 'bluetile': (.24, .31, .45), 'octagon': (.62, .55, .46), 'greymarble': (.24, .27, .30), 'towns': (.6, .45, .15), 'forecourt': (.48, .44, .38), 'skylight': (1.2, 1.25, 1.3)}; tris, cols, count = [], [], {}
class Dry:
    M = MagicMock()
    def piece(s, name, *fns, places=((0, 0, 0, 0),), **k):
        m = base.Mesh(); [f(m) for f in fns]; v = np.array(m.v, float).reshape(-1, 3); t = np.array(m.t, float).reshape(-1, 3); assert np.isfinite(v).all(), name; bad = set(m.m) - set(P); assert not bad, (name, bad); a, c = [], []
        for f, mat in zip(m.f, m.m):
            if len(f) > 4: tr = [[f[i] for i in q] for q in tessellate_polygon([[v[i] for i in f]])]
            else: tr = [[f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1)]
            a += tr; c += [np.array(P[mat]) * t[f].mean(0) if mat in base.TINTED or mat in ('bluetile', 'octagon', 'greymarble', 'towns', 'forecourt') else P[mat]] * len(tr)
        count[name] = [len(a), len(places)]; name == 'ground_floor' and np.save(base.HERE / 'cache/ground_tri.npy', v[np.array(a, int).reshape(-1, 3)]); a = v[np.array(a, int).reshape(-1, 3)]; r = np.random.default_rng(1)
        for x, y, z, w, *q in places: q = q[0] if q else 1; k_, s_ = math.cos(math.radians(w)) * q, math.sin(math.radians(w)) * q; b = np.stack([a[..., 0] * k_ - a[..., 1] * s_ + x, a[..., 0] * s_ + a[..., 1] * k_ + y, a[..., 2] * q + z], -1); tris.append(b); cols.append(np.array(c, float).reshape(-1, 3))
    def copies(s, name, fn, places, **k): s.piece(name, fn, places=places)
for n in mods: importlib.import_module(n).pieces(Dry())
print('triangles drawn', sum(a * b for a, b in count.values()), sorted(((a * b, k, b) for k, (a, b) in count.items()), reverse=True)[:14]); T, C = np.concatenate(tris), np.concatenate(cols); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(n, axis=1) / 2; n /= np.maximum(2 * area, 1e-12)[:, None]
sun = np.array(json.loads((HERE.parents[1] / 'layout.json').read_text())['sun']['to_sun_xyz'], float); sun /= np.linalg.norm(sun); V = json.loads((HERE / 'cams.json').read_text()); out = HERE / 'cache/dry'; out.mkdir(parents=True, exist_ok=True)
for view in views:
    eye, to, mm = V[view]; eye = np.array(eye, float); d = np.array(to, float) - eye; d /= np.linalg.norm(d); r = np.cross(d, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, d); W, H = 1200, 800; F = mm / 36 * W; dep = np.full(W * H, 1e9, np.float32); img = np.tile(np.array((.45, .62, .85)), (W * H, 1)); rng = np.random.default_rng(0)
    mid = T.mean(1) - eye; dist = np.maximum(np.min(np.linalg.norm(T - eye, axis=2), 1), .6); ahead = ((T - eye) @ d).max(1) > .2; need = np.where(ahead, np.minimum(area * (F / dist) ** 2 * abs((n * mid).sum(1)) / np.maximum(np.linalg.norm(mid, axis=1), .1) * 2.6 + 3, 4e6), 0).astype(int); back = (n * mid).sum(1) > 0
    order = np.arange(len(T)); cum = np.cumsum(need); parts = np.searchsorted(cum, np.arange(0, cum[-1] + 4e6, 4e6))
    for a, b in zip(parts, [*parts[1:], len(T)]):
        i = np.repeat(order[a:b], need[a:b])
        if not len(i): continue
        p, q = rng.random((2, len(i))); f = p + q > 1; p[f], q[f] = 1 - p[f], 1 - q[f]; x = T[i, 0] + p[:, None] * (T[i, 1] - T[i, 0]) + q[:, None] * (T[i, 2] - T[i, 0]) - eye; z = x @ d; ok = z > .1; x, z, i = x[ok], z[ok], i[ok]; X, Y = (W / 2 + F * (x @ r) / z).astype(int), (H / 2 - F * (x @ u) / z).astype(int); ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); k = Y[ok] * W + X[ok]; z, i = z[ok], i[ok]; o = np.lexsort((z, k)); k, z, i = k[o], z[o], i[o]; first = np.r_[True, k[1:] != k[:-1]][:len(k)]; k, z, i = k[first], z[first], i[first]; near = z < dep[k]; k, z, i = k[near], z[near], i[near]; dep[k] = z
        nn = np.where(back[i, None], -n[i], n[i]); img[k] = C[i] * (.38 + .12 * nn[:, 2:] + 1.0 * np.maximum(nn @ sun, 0)[:, None]) * np.where(back[i, None], (1.3, .35, 1.0), 1)      # purple: seen from behind, missing in the walk
    Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(H, W, 3)).save(out / f'{view}.jpg', quality=88); print('picture', view, flush=True)
