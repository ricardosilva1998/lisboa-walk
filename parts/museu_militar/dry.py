# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Draws the whole museum without Blender and counts triangles, faces without area and faces lost by a bad outline: finds mistakes in seconds, no queue.
uv run -q --with numpy --with mapbox-earcut python parts/museu_militar/dry.py [--far]"""
import math, pathlib, sys, types
from unittest.mock import MagicMock
import numpy as np, mapbox_earcut as ear
class Vector(tuple):
    def __new__(c, v): return tuple.__new__(c, map(float, v))
    def __sub__(a, b): return Vector(x - y for x, y in zip(a, b))
    @property
    def xy(s): return Vector(s[:2])
    length = property(lambda s: math.hypot(*s))
class Matrix:
    def __init__(s, m=None): s.m = np.eye(4) if m is None else np.array(m, float)
    @staticmethod
    def Translation(v): q = Matrix(); q.m[:3, 3] = v; return q
    def __matmul__(s, v): return Vector((s.m @ np.r_[v, 1])[:3])
    def determinant(s): return np.linalg.det(s.m)
def tess(loops):
    v = np.array([tuple(p)[:2] for l in loops for p in l]); return ear.triangulate_float64(v, np.cumsum([len(l) for l in loops]).astype(np.uint32)).reshape(-1, 3).tolist()
g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = tess; mu = types.ModuleType('mathutils'); mu.Vector, mu.Matrix, mu.geometry = Vector, Matrix, g
sys.modules.update({'bpy': MagicMock(), 'mathutils': mu, 'mathutils.geometry': g}); FAR = '--far' in sys.argv; sys.argv = ['museum', '--', *(['--far'] if FAR else [])]
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'buildings')); import mesh
def fuse(m, voxel, faces, *a): n = faces // 2; q = mesh.Mesh(); q.add([(1, 0, 6), (1, 1, 6), (1, 0, 7)], [[0, 1, 2]] * faces, 'stone'); return q
mesh.fuse = fuse; mesh.text = lambda m, *a, **k: m.add([(0, 0, 0), (0, 1, 0), (0, 0, 1)], [[0, 1, 2]] * 400, 'paint')
import museum as M
total = 0
for name, fns in (M.FARPARTS if FAR else M.PARTS).items():
    for f in fns:
        m = mesh.Mesh(); f(m)
        if not m.f: continue
        V = np.array(m.v); assert np.isfinite(V).all(), f.__name__; n = sum(len(q) - 2 for q in m.f); total += n; thin = 0; twice = [q for q in m.f if len(set(q)) < len(q)]; same = len(m.f) - len({tuple(sorted(q)) for q in m.f})
        for q in m.f: p = V[q]; thin += np.linalg.norm(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))) < 1e-7
        print(f'{name:10} {getattr(f, "__name__", ""):14} {n:7} triangles, {thin} without area, {len(twice)} with a corner twice, {same} double, z {V[:, 2].min():.2f} to {V[:, 2].max():.2f}, x {V[:, 0].min() + 1200:.0f} to {V[:, 0].max() + 1200:.0f}, y {V[:, 1].min() - 480:.0f} to {V[:, 1].max() - 480:.0f}')
print('TOTAL', total)
