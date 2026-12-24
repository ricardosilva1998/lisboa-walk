# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cais do Sodré pieces at eye level -> shots/cais-things.jpg. python3 tools/slot.py blender -b --factory-startup -P parts/trees_lamps/cais_shot.py"""
import bpy, math
from mathutils import Vector
H = 'parts/trees_lamps/'
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene
for f in ('cais_things', 'cais_bikes'): bpy.ops.import_scene.gltf(filepath=H + f + '.glb')
print(len([o for o in scene.collection.all_objects if o.type == 'MESH']), 'mesh objects')
g = bpy.data.meshes.new('g'); g.from_pydata([(-820, -790, -6.73), (-690, -790, -6.73), (-690, -690, -6.73), (-820, -690, -6.73)], [], [(0, 1, 2, 3)]); scene.collection.objects.link(bpy.data.objects.new('g', g))
m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.22, .2, .17, 1); g.materials.append(m)
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.5; so = bpy.data.objects.new('s', sun); so.rotation_euler = (math.radians(50), 0, math.radians(30)); scene.collection.objects.link(so)
w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.36, .50, .75, 1); bg.inputs['Strength'].default_value = .9
cam = bpy.data.cameras.new('c'); cam.lens = 30; c = bpy.data.objects.new('c', cam); scene.collection.objects.link(c); scene.camera = c
c.location = (-756.5, -747.5, -5.1); c.rotation_euler = (Vector((-750.5, -739, -6.1)) - c.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.engine = 'BLENDER_EEVEE'; scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.render.image_settings.file_format = 'JPEG'; scene.render.filepath = H + 'shots/cais-things.jpg'; bpy.ops.render.render(write_still=True)
