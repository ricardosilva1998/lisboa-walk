# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Far and leaf-card materials as they leave Blender: no specular (pale glint against the sun, Ajuda; grey shards, Restauradores; 23 December).
  python3 tools/slot.py blender -b --factory-startup -P parts/trees_lamps/far_check.py"""
import bpy, json, pathlib, struct, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'props')); sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
import trees
for i, me in enumerate([*trees.plane(level='far'), trees.material('leaf_nettle')]):
    if i == 0 or hasattr(me, 'vertices'): ob = bpy.data.objects.new(me.name, me)
    else: q = bpy.data.meshes.new('q'); q.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)]); q.materials.append(me); ob = bpy.data.objects.new('q', q)
    bpy.context.scene.collection.objects.link(ob)
out = pathlib.Path(tempfile.gettempdir()) / 'far_check.glb'
bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_image_format='NONE')
d = out.read_bytes(); n = struct.unpack('<I', d[12:16])[0]; M = json.loads(d[20:20 + n])['materials']; print('MATERIAL', M)
assert len(M) >= 2 and all(m['extensions']['KHR_materials_specular']['specularFactor'] == 0 for m in M); print('OK no specular on', [m['name'] for m in M])
