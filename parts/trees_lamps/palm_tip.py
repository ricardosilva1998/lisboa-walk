# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The river palm's crown close by, delivered file left, next/ right: dark bits beyond the tips, gone or not.   python3 tools/slot.py blender -b --factory-startup -P parts/trees_lamps/palm_tip.py -- <out.jpg>"""
import bpy, math, pathlib, sys
from mathutils import Vector
H = pathlib.Path(__file__).resolve().parent; out = pathlib.Path(sys.argv[sys.argv.index('--') + 1]).resolve(); bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
for k, f in enumerate((H / 'river_trees.glb', H / 'next/trees_lamps/river_trees.glb')):
    was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(f)); new = [o for o in bpy.data.objects if o not in was]
    for o in new:
        if o.type == 'MESH' and o.name.startswith('palm_0'): o.location = (k * 6.2, 0, 0); o.parent = None
        else: o.hide_render = True
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .7, .95, 1); bpy.context.scene.world = w
s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 4; s.rotation_euler = (.7, .3, .4); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.lens = 40
for o in (s, c): bpy.context.scene.collection.objects.link(o)
c.location = (3.1, -11, 1.7); c.rotation_euler = (Vector((3.1, 0, 2.5)) - c.location).to_track_quat('-Z', 'Y').to_euler(); R = bpy.context.scene; R.camera = c; R.render.engine = 'CYCLES'; R.cycles.samples = 24; R.cycles.transparent_max_bounces = 64; R.render.resolution_x, R.render.resolution_y = 1800, 900; R.render.image_settings.file_format = 'JPEG'; R.view_settings.view_transform = 'Standard'; R.render.filepath = str(out); bpy.ops.render.render(write_still=True)
