# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds modules of this place, each on its own: python3 tools/slot.py blender -b --factory-startup -P parts/sao_domingos/build.py -- church [palace ...] [--noglb]
-> cache/<module>.blend (for preview.py), floor.glb and green.glb; the others go to cache/raw/ and are finished by: node parts/sao_domingos/pack.mjs <module>"""
import importlib, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import bpy, base as B
from place import COLISEU          # COLISEU=1: only 'street' differs (place.py)
glb = '--noglb' not in sys.argv
for name in [a for a in sys.argv[sys.argv.index('--') + 1:] if a[0] != '-']:
    t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); B.mesh._fonts.clear(); K = B.Kit(name); importlib.import_module(name).make(K); bpy.context.view_layer.update(); (B.HERE / 'cache').mkdir(exist_ok=True)
    obs = [o for o in K.coll.objects if o.type == 'MESH']; one = {}
    for o in obs: o.data.calc_loop_triangles(); one[o.data.name] = len(o.data.loop_triangles)
    drawn = sum(one[o.data.name] for o in obs); used = {m for o in obs for m in o.data.materials}; pics = {n.image for m in used if m for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}
    for p in pics: assert all(v & (v - 1) == 0 for v in p.size), (p.name, tuple(p.size), 'pictures must be a power of two')
    bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(B.HERE / f'cache/{name}{"_next" * COLISEU}.blend'), compress=True); mb = 0
    if glb: f = B.HERE / (f'{name}.glb' if name in ('floor', 'green') else f'cache/raw/{name}{"_next" * COLISEU}.glb'); f.parent.mkdir(exist_ok=True); bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_apply=False, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_vertex_color='MATERIAL', export_tangents=False, export_extras=True); mb = f.stat().st_size / 1e6
    if glb and name == 'floor':                              # the light version is the same floor with small pictures
        for q in pics: q.scale(512, 512)
        bpy.ops.export_scene.gltf(filepath=str(B.HERE / 'floor_light.glb'), export_format='GLB', export_apply=False, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_vertex_color='MATERIAL', export_tangents=False, export_extras=True)
    print(f'BUILT {name}: {len(obs)} objects, {sum(one.values())} triangles stored, {drawn} drawn, {len(used)} materials, pictures {sum(p.size[0] * p.size[1] for p in pics) * 5.33 / 1e6:.0f} MB on the card, {mb:.1f} MB file, {time.time() - t:.0f} s', flush=True)
