# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Thinning with places that keep more triangles (hands, heads): thin(object, triangles, [((x, y, z), radius, triangles it keeps), ...]). Self-check: python3 tools/slot.py blender -b --factory-startup -P parts/eca/tools/zones.py"""
import bpy, numpy as np
def count(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def inside(o, zones):
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); return [np.linalg.norm(v - np.array(c), axis=1) < r for c, r, _ in zones]
def step(o, target, free):
    """Collapse only between vertices with free = True until target triangles are left."""
    if target >= count(o): return
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; g = o.vertex_groups.new(name='z'); g.add(np.flatnonzero(free).tolist(), 1., 'REPLACE'); m = o.modifiers.new('m', 'DECIMATE'); m.vertex_group = 'z'; m.vertex_group_factor = 1; m.ratio = target / count(o); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='m'); o.vertex_groups.clear()
def thin(o, tris, zones):
    for i, (c, r, want) in enumerate(zones):      # each zone by itself to its number, without the zones before it (a small ball for the face, then a large one for the head), then the rest to what is left
        Z = inside(o, zones); q = Z[i] & ~np.any(Z[:i] + [np.zeros_like(Z[i])], 0); n = sum(len(p.vertices) - 2 for p in o.data.polygons if q[p.vertices[0]]); step(o, count(o) - max(n - want, 0), q)
    q = np.any(inside(o, zones), 0) if zones else np.zeros(len(o.data.vertices), bool); kept = sum(len(p.vertices) - 2 for p in o.data.polygons if q[p.vertices[0]]); assert kept < .7 * tris, f'the zones alone hold {kept} of {tris} triangles'; step(o, tris, ~q); print('zones keep', kept, 'of', count(o), 'triangles', flush=True); return kept
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7); o = bpy.context.object; a = count(o); k = thin(o, 9000, [((0, 0, 1), .4, 1640), ((1, 0, 0), .2, 9999)]); q = inside(o, [((0, 0, 1), .4, 1), ((1, 0, 0), .2, 1)]); print(a, '->', count(o), 'in zones', k, [int(x.sum()) for x in q]); assert abs(count(o) - 9000) < 200 and q[1].sum() > .8 * a / 2 * .01
