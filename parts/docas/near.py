# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Near version of the docks, for 2 to 40 m: part.blend and part.glb. Run through build.py (without --far), then python3 parts/docas/pack.py.
Fixed things are the objects docas_<name>; things that stand in many places (chairs, umbrellas, boats) share one mesh per kind: docas_i_<kind>_<nnn>. Names of shops: brand_<shop>."""
import json, sys, time
import bpy, numpy as np
from mathutils import Matrix
from kit import *
import build as B
from mesh import build
PLACE = Matrix(((-B.V[0], B.U[0], 0, B.O[0]), (-B.V[1], B.U[1], 0, B.O[1]), (0, 0, 1, 0), (0, 0, 0, 1)))          # row frame (o, y, z) to project metres
def modules(): return [__import__(f) for f in ('near_quay', 'near_row', 'near_terrace', 'near_harbour') if (HERE/f'{f}.py').exists()]
def shapes():
    """Fixed things: name -> Mesh in the row frame."""
    out = {}
    for m in modules(): out.update(m.steps())
    return out
def kinds():
    """Things that stand in many places: kind -> Mesh at the origin, kind -> [(x, y, z, turn, lean)] in project metres."""
    a, b = {}, {}
    for m in modules():
        if hasattr(m, 'kinds'): k, p = m.kinds(); a.update(k); b.update(p)
    return a, b
def walk():
    """For near.js: floors one can stand on (four corners each) and walls, railings, tables that stop one (from, to, lower and upper height), in project metres."""
    f, w = [], []
    for m in modules():
        if hasattr(m, 'walk'): a, b = m.walk(); f += a; w += b
    at = lambda o, y: B.O + B.U*y - B.V*o; r = lambda v: [round(float(x), 2) for x in v]
    (HERE/'walk.json').write_text(json.dumps(dict(floors=[r([v for o, y, z in q for v in (*at(o, y), z)]) for q in f], walls=[r([*at(a, b), *at(c, d), z0, z1]) for a, b, c, d, z0, z1 in w]), separators=(',', ':')))
def main():
    selfcheck(); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); top = bpy.data.collections.new('docas'); bpy.context.scene.collection.children.link(top); mats = materials(); count = {}
    for n, m in shapes().items():
        if m.f: ob = build(m, n if n.startswith('brand_') else 'docas_' + n, top, mats, autouv, lightmap=False); ob.matrix_world = PLACE; count[n] = triangles(m)
    for n, parts in dict(terrace=('promenade', 'deck', 'lamps'), row=('row_a', 'row_b', 'row_c', 'gables', 'back'), harbour=('pontoons', 'fingers', 'ropes', 'gangways', 'masts')).items():          # fewer things to draw one by one
        obs = [bpy.data.objects['docas_' + p] for p in parts]
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs): bpy.ops.object.join()
        obs[0].name = 'docas_' + n
    ks, places = kinds()
    for n, m in ks.items():
        first = build(m, f'docas_i_{n}_000', top, mats, autouv, lightmap=False); first.hide_render = True; count[n] = triangles(m)          # 000 is the mould at the origin: near.js reads from it what packing did to the mesh
        for i, (x, y, z, a, roll) in enumerate(places[n], 1):
            ob = bpy.data.objects.new(f'docas_i_{n}_{i:03d}', first.data); top.objects.link(ob)
            ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y')
    walk()
    for m in modules():
        if hasattr(m, 'extra'): m.extra(top, count)                  # furniture of parts/props, ready bpy meshes
    print('TRIANGLES', count, 'all', sum(count.values()), 'seconds', round(time.time() - t0)); assert sum(count.values()) < 330000, 'over the budget'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'part.blend')); bpy.ops.export_scene.gltf(filepath=str(HERE/'part.glb'), export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=84, export_vertex_color='MATERIAL')
    print('SIZE', round((HERE/'part.glb').stat().st_size/1e6, 2), 'MB')
