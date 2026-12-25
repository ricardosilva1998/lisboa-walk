# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small things that stand about in numbers (lamps, seats, chairs, tables, parasols, bollards) leave part.glb and go into small.glb, each stored once in two levels: <kind>_<near|mid>_<n>.
near.js deals them out by distance with the code of its trees; where they stand: data/walk.json, "small". Called by build.py before it saves."""
import math, re
import bpy
from base import HERE
# object name: (kind, share of triangles kept in the middle level)
KINDS = [(r'cds_lamp_ornate_\d+$', 'lampornate', .15), (r'cds_red_seat', 'redseat', .12), (r'cds_bollard', 'bollard', .4), (r'cds_dome', 'dome', .4),
         (r'cds_props_metal_chair\.001_', 'chairb', .14), (r'cds_props_metal_chair_', 'chaira', .14), (r'cds_props_table\.001_', 'tableb', .3), (r'cds_props_table_', 'tablea', .3), (r'cds_props_umbrella_', 'parasol', .12),
         (r'cds_kiosk_chair', 'chairk', .14), (r'cds_kiosk_table', 'tablek', .3), (r'cds_kiosk_parasol', 'parasolk', .12)]
def light(me, ratio):
    o = bpy.data.objects.new('lighter', me.copy()); bpy.context.scene.collection.objects.link(o); o.modifiers.new('d', 'DECIMATE').ratio = ratio; bpy.context.view_layer.update()
    r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r.validate(); bpy.data.objects.remove(o); return r
def take(b):
    """Out of the big file into small.glb; returns {kind: [x, y, z, degrees, scale]}."""
    at, made, before = {}, [], 0
    for ob in list(b.top.objects):
        hit = next((k for k in KINDS if re.match(k[0], ob.name)), None)
        if not hit: continue
        _, kind, ratio = hit; p, q, s = ob.matrix_world.decompose(); e = q.to_euler(); assert abs(e.x) + abs(e.y) < 1e-3, ob.name
        if kind not in at:
            at[kind] = []
            for level, me in (('near', ob.data), ('mid', light(ob.data, ratio))):
                me.name = f'{kind}_{level}_0'; me.calc_loop_triangles(); n = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(n); made.append(n)
            b.shared[kind] = ob.data
        assert ob.data == b.shared[kind], f'{ob.name}: {kind} has two shapes'
        at[kind].append([round(v, 3) for v in (*p, math.degrees(e.z), s.x)]); before += len(ob.data.loop_triangles); bpy.data.objects.remove(ob)
    assert all(o.name == o.data.name for o in made), [o.name for o in made]
    for o in bpy.data.objects: o.select_set(o in made)
    f = HERE / 'small.glb'; bpy.ops.export_scene.gltf(filepath=str(f), use_selection=True, export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False)
    print('SMALL', before, 'triangles out of part.glb;', {o.name: len(o.data.loop_triangles) for o in made}, {k: len(v) for k, v in at.items()}, round(f.stat().st_size / 1e6, 2), 'MB', flush=True); [bpy.data.objects.remove(o) for o in made]; return at
