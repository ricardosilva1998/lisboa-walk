# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All building and fountain code without Blender, in seconds and outside the queue: finds mistakes, counts triangles, looks for faces turned inwards.
uv run -q --with numpy --with "shapely>=2.1" python parts/martim_moniz/dry.py [name ...]"""
import sys, types
import numpy as np, shapely
class V(tuple):
    __slots__ = (); x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
    def __sub__(s, o): return V(a - b for a, b in zip(s, o))
    def cross(s, o): return V(np.cross(s, o))
def tess(loops):
    p = [tuple(q[:2]) for q in loops[0]]; g = shapely.Polygon(p); assert g.is_valid, 'outline crosses itself: ' + shapely.is_valid_reason(g); ix = {q: i for i, q in enumerate(p)}; return [tuple(ix[q] for q in shapely.get_coordinates(t)[:3].tolist() and map(tuple, shapely.get_coordinates(t)[:3])) for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g))]
bpy = types.ModuleType('bpy'); mu = types.ModuleType('mathutils'); mg = types.ModuleType('mathutils.geometry'); mu.Vector, mu.geometry, mg.tessellate_polygon = V, mg, tess; sys.modules.update({'bpy': bpy, 'mathutils': mu, 'mathutils.geometry': mg})
import kitw, blocks, water
blocks.text = water.text = kitw.text = lambda m, *a, **k: m.add([(0, 0, 0), (0, 1, 0), (0, 1, 1)], [[0, 1, 2]], 'frame')
W = kitw.World(); only = [a for a in sys.argv[1:] if a[0] != '-'] or None; blocks.fill(W, only); only or water.fill(W); total = 0
for n, m in W.ob.items():
    if not m.v: continue
    t = sum(len(f) - 2 for f in m.f); total += t; v = np.array(m.v); assert np.isfinite(v).all(), n; print(f'{n:18}{t:8}  x {v[:,0].min():.0f}..{v[:,0].max():.0f}  y {v[:,1].min():.0f}..{v[:,1].max():.0f}  z {v[:,2].min():.1f}..{v[:,2].max():.1f}')
print(total, 'triangles', 'BROKEN: ' + ' '.join(kitw.FAILED) if kitw.FAILED else 'all built'); sys.exit(bool(kitw.FAILED))
