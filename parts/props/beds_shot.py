# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A planted bed at eye height, to judge beds.py: python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/beds_shot.py -- out.jpg [far]. Left the rows of photos 267 and 282, right mound, spider plants, flax and strelitzia of 264 and 405."""
import sys, math, pathlib; D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import bpy, numpy as np; from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True); import beds, trees, cafe
a = sys.argv[sys.argv.index('--') + 1:]; far = 'far' in a; r = np.random.default_rng(4); S = bpy.context.scene
def put(me, x, y, w=None, s=1.): o = bpy.data.objects.new('o', me); S.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r.uniform(0, 6.28) if w is None else w, 4, 'Z') @ Matrix.Scale(s, 4)
cafe.SPEC['beds'] = dict(col='beds_soil', nrm='beds_soil_n', rough=.95)
me = bpy.data.meshes.new('ground'); me.from_pydata([(-9, -2, 0), (9, -2, 0), (9, 16, 0), (-9, 16, 0)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name='UVMap'); me.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', [1.] * 16)
for i, (x, y) in enumerate(((-9, -2), (9, -2), (9, 16), (-9, 16))): me.uv_layers[0].data[i].uv = (x / 2, y / 2)
me.materials.append(cafe.material('beds')); put(me, 0, 0, 0)
for x, y, w, k in beds.scatter([(-6.6, .3), (-.3, .3), (.2, 13), (-6.6, 13)], .52, 4): dark = x < -3.4 + math.sin(y * .7); put(beds.strap(seed=int(r.integers(3)), dark=dark, far=far), x, y, w, k)
for x, y, w, k in beds.scatter([(-6.5, 0), (2, 0), (2, 12), (-6.5, 12)], 1.5, 5, edge=0): put(beds.litter(seed=int(r.integers(2)), far=far), x, y, w)
for x, y, w, k in beds.scatter([(3, 5.3), (7.2, 5.3), (7.2, 11.2), (2.8, 11.2)], .85, 6, gaps=.05, edge=.5): put(beds.mound(seed=int(r.integers(2)), far=far), x, y, w, k)
for x, y, w, k in beds.scatter([(.9, .4), (4.2, .4), (3.8, 3.8), (1., 4.2)], .62, 7): put(beds.spider(seed=int(r.integers(2)), far=far), x, y, w, k)
put(beds.flax(seed=0, far=far), 1.6, 5.2); put(beds.flax(seed=1, far=far), 5.2, 3.4, s=.85); put(beds.strelitzia(seed=0, far=far), 2.2, 10.5); put(beds.strelitzia(seed=1, far=far), 5, 13.5, s=.9)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4; sun.data.color = (1, .92, .8); sun.data.angle = .01; sun.rotation_euler = (math.radians(52), 0, math.radians(-50)); S.collection.objects.link(sun)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.45, .6, .85, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = .7
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.location = (-.6, -2.6, 1.65); cam.rotation_euler = (Vector((-.3, 6, .55)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 24
trees.let_light_through(); S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 24; S.render.resolution_x, S.render.resolution_y = 1280, 720; S.view_settings.view_transform = 'AgX'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88; S.render.filepath = str(pathlib.Path(a[0]).resolve()); bpy.ops.render.render(write_still=True)
