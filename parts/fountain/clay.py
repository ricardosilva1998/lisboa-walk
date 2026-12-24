# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Clay pictures of the carved pieces and one close view of a build, for judging shapes: blender -b --factory-startup -P parts/fountain/clay.py -- <out.png>"""
import math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import carve
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; from mathutils import Vector
m = bpy.data.materials.new('clay'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .4, .36, 1)
for name, h, k, spots in (('console', .006, 1, ((-.55, 0), (.25, 40))), ('beast', .003, 3.2, ((1.0, 0), (1.0, 60)))):
    v, q = getattr(carve, name)(h).mesh(); me = bpy.data.meshes.new(name); me.from_pydata((v * k).tolist(), [], q.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(q)); me.materials.append(m); print(name, len(q), 'quads', v.min(0), v.max(0), 'narrowest place 0.46 to 0.74:', v[(v[:, 2] > .46) & (v[:, 2] < .74)].min(0) if name == 'console' else '')
    for i, (x, t) in enumerate(spots): o = bpy.data.objects.new(name, me); s.collection.objects.link(o); o.location = (x, 0, 0 if name == 'console' else (.45, 1.15)[i]); o.rotation_euler.z = math.radians(t)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .5; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .8, 1)
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(-40))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.location = (.25, -4, .75); cam.data.lens = 62; cam.rotation_euler = (Vector((.25, 0, .72)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 1280, 900; r.filepath = str(pathlib.Path(sys.argv[-1]).resolve()); bpy.ops.render.render(write_still=True)
