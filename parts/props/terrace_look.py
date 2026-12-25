# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Kiosk from the front at eye height and both ends of the tiled wall: ... -P parts/props/terrace_look.py -- out.jpg"""
import sys, math, pathlib; D = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
import bpy; from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(D / 'terrace_kit.glb')); S = bpy.context.scene; M = {o.name: o.data for o in S.objects if o.type == 'MESH'}
for o in list(S.objects): bpy.data.objects.remove(o)
def put(n, x, y, w): o = bpy.data.objects.new(n, M[n]); S.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(w), 4, 'Z')
for m in M.values():
    for s in m.materials: s.use_backface_culling = True      # as the page draws it
g = bpy.data.meshes.new('g'); g.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); mt = bpy.data.materials.new('g'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.45, .42, .37, 1); g.materials.append(mt); S.collection.objects.link(bpy.data.objects.new('g', g))
put('kiosk', -2.2, 0, 180); put('tiled_wall', 1.9, -1.6, 125); put('tiled_wall', 4.4, -1.6, -125); put('tiled_wall_far', 4.6, 2.5, 125); put('tiled_wall_far', 7.2, 2.5, -125)
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); S.collection.objects.link(sun)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.45, .6, .85, 1)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.location = (.4, -6.4, 1.65); c.rotation_euler = (Vector((.9, 0, 1.45)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 24
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 24; S.render.resolution_x, S.render.resolution_y = 1280, 720; S.view_settings.view_transform = 'AgX'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88; S.render.filepath = str(pathlib.Path(sys.argv[-1]).resolve()); bpy.ops.render.render(write_still=True)
