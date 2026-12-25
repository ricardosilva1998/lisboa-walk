# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""road_kit.glb on a grey street, as the page draws it (backs hidden): ... -P parts/props/road_look.py -- <out folder> [view ...]"""
import sys, math, pathlib; D = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
import bpy; from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(D / 'road_kit.glb')); S = bpy.context.scene; M = {o.name: o.data for o in S.objects if o.type == 'MESH'}
for o in list(S.objects): bpy.data.objects.remove(o)
for m in M.values():
    for s in m.materials: s.use_backface_culling = True
X0 = 60; hole = (X0 - 1.2, X0 + 1.2, -5.31, 0)      # ground with a hole for the stairs
V = [(-80, -60, 0), (120, -60, 0), (120, hole[2], 0), (-80, hole[2], 0), (-80, hole[2], 0), (hole[0], hole[2], 0), (hole[0], 0, 0), (-80, 0, 0), (hole[1], hole[2], 0), (120, hole[2], 0), (120, 0, 0), (hole[1], 0, 0), (-80, 0, 0), (120, 0, 0), (120, 60, 0), (-80, 60, 0)]
g = bpy.data.meshes.new('g'); g.from_pydata(V, [], [(i, i + 1, i + 2, i + 3) for i in (0, 4, 8, 12)]); mt = bpy.data.materials.new('g'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.36, .34, .30, 1); g.materials.append(mt); S.collection.objects.link(bpy.data.objects.new('g', g))
def put(n, x, y=0, w=0): o = bpy.data.objects.new(n, M[n]); S.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(w), 4, 'Z')
for k, n in enumerate(('meter', 'charger', 'hydrant_light', 'stop_post', 'metro_post')): put(n, -4 + k * 1.3)
for k, n in enumerate(('recycle_blue', 'recycle_yellow', 'recycle_green')): put(n, 6 + k * 1.72)
put('bench', 13); put('bench_back', 15.4); put('shelter', 21); put('stop_post', 24.2); put('lamp', 34); put('lamp_double', 39); put('light_arm', 44); put('metro_stairs', X0); put('metro_post', X0 + 1.9, .5)
for k, n in enumerate(('meter', 'charger', 'hydrant_light', 'stop_post', 'metro_post', 'recycle_blue', 'bench', 'bench_back', 'shelter')): put(n + '_far', -3 + k * 1.9 + (1.6 if n == 'shelter' else 0), -40)
for k, n in enumerate(('lamp', 'lamp_double', 'light_arm')): put(n + '_far', 34 + k * 5, -40)
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (math.radians(48), 0, math.radians(150)); S.collection.objects.link(sun)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.45, .6, .85, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = .8
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c
VIEWS = dict(small=((-1.4, 5.2, 1.65), (-1.4, 0, 1.15), 30), recycle=((5.0, 5.0, 1.65), (7.6, 0, .6), 30), bench=((12.6, 3.6, 1.65), (14.3, 0, .4), 30), shelter=((19.2, 6.2, 1.65), (21.6, 0, 1.3), 26), tall=((30.0, 13.5, 1.65), (39.5, 0, 5.0), 24), head=((37.4, 5.5, 7.6), (39, 1.2, 9.2), 40), stairs=((X0 - 1.6, 4.6, 1.7), (X0 + .2, -1.5, .4), 24), signal=((38.2, 8.5, 1.65), (44, 3.2, 4.4), 28), far=((5.5, -28, 1.65), (5.5, -40, 1.4), 26))
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 24; S.render.resolution_x, S.render.resolution_y = 960, 600; S.view_settings.view_transform = 'AgX'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88
for n in A[1:] or VIEWS: p, q, f = VIEWS[n]; c.location = p; c.rotation_euler = (Vector(q) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = f; S.render.filepath = str(pathlib.Path(A[0]).resolve() / f'{n}.jpg'); bpy.ops.render.render(write_still=True)
