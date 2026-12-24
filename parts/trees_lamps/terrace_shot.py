# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Comércio terrace in front of the zone's own wing, at eye level -> shots/terrace-comercio-N.jpg.
  python3 tools/slot.py blender -b --factory-startup -P parts/trees_lamps/terrace_shot.py"""
import bpy, math, pathlib
from mathutils import Vector
H = pathlib.Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene
for f in ('comercio/part', 'comercio/floor', 'props/cafe_comercio'): bpy.ops.import_scene.gltf(filepath=str(H.parent / (f + '.glb')))
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.5; so = bpy.data.objects.new('s', sun); so.rotation_euler = (math.radians(50), 0, math.radians(70)); scene.collection.objects.link(so)
w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.36, .50, .75, 1); bg.inputs['Strength'].default_value = .9
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); scene.collection.objects.link(c); scene.camera = c
scene.render.engine = 'BLENDER_EEVEE'; scene.render.resolution_x, scene.render.resolution_y = 1600, 900; scene.render.image_settings.file_format = 'JPEG'
for i, (lens, eye, to) in enumerate(((30, (-48, -741, -4.8), (-68, -750, -4.9)), (28, (-66, -733.5, -4.8), (-68, -748, -5.3)), (26, (-70.9, -741, -4.8), (-69, -754, -5.4))), 1):
    cam.lens = lens; c.location = eye; c.rotation_euler = (Vector(to) - c.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(H / f'shots/terrace-comercio-{i}.jpg'); bpy.ops.render.render(write_still=True)
