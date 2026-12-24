# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part.blend from the finished files part.glb and trees_near.glb: python3 tools/slot.py blender -b --factory-startup -P parts/castle/build.py   (near.py and woods.py first)
Images are packed in the file. The weathering of the stone is done in near.js, so the walls are paler here."""
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
for file, name in (('part', 'castle'), ('trees_near', 'castle_trees')):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(HERE/f'{file}.glb')); group = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(group)
    for o in set(bpy.data.objects) - old:
        for c in list(o.users_collection): c.objects.unlink(o)
        group.objects.link(o)
    if name == 'castle_trees': group.hide_viewport = group.hide_render = True      # all ten stand at 0, 0, 0
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'part.blend'))
total = sum(len(p.data.loop_triangles) for p in bpy.data.objects if p.type == 'MESH' and not p.data.calc_loop_triangles()); print('part.blend:', len(bpy.data.objects), 'objects,', total, 'triangles'); assert total > 100000
