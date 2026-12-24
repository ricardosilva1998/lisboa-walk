# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the five banners: busts of our own statues in side light, no photo and no real person. Only needed again when they should change.
python3 tools/slot.py blender -b --factory-startup -P parts/north/banner_art.py     writes art/bust_<n>.png, 384 x 512, grey; skin.banner prints them."""
import math, pathlib
import bpy, numpy as np
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ST = HERE.parent / 'statues'
# figure, height of the frame in metres, turn of the camera and side of the light in degrees, how far the frame lies below the top of the head
SHOTS = (('mon_justice', .72, -25, 70, .30), ('river_god', .56, 22, -70, .24), ('nymph', .50, -20, 75, .20), ('triton', .80, 25, -75, .30))
for i, (name, high, turn, side, low) in enumerate(SHOTS):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.render.resolution_x, s.render.resolution_y = 384, 512; s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'
    d = np.load(ST / f'cache/{name}.npz'); v = d['v']; me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], d['f'].tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', d['uv'].reshape(-1)); me.shade_smooth(); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob)
    m = bpy.data.materials.new('stone'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; p.inputs['Base Color'].default_value = (.62, .62, .62, 1); p.inputs['Roughness'].default_value = .55; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(ST / f'tex/{name}_n.webp')); t.image.colorspace_settings.name = 'Non-Color'; k = n.new('ShaderNodeNormalMap'); l.new(t.outputs[0], k.inputs['Color']); l.new(k.outputs[0], p.inputs['Normal']); me.materials.append(m)
    top = v[:, 2].max(); head = v[v[:, 2] > top - .22]; c = Vector((*((head.max(0) + head.min(0)) / 2)[:2], top - low)); way = lambda a, up: Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), up)).normalized()
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = high; q = way(turn, .02); cam.location = c + q * 6; cam.rotation_euler = q.to_track_quat('Z', 'Y').to_euler()
    for a, up, e, size in ((side, .55, 22, .5), (turn - side * .4, .1, 1.6, 3.), (turn + 180 - side * .3, .6, 14, .6)): L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); L.data.energy, L.data.size = e, size; q = way(turn + a if a == side else a, up); L.location = c + q * 2.2; L.rotation_euler = q.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(L)
    s.render.filepath = str(HERE / f'art/bust_{i}.png'); bpy.ops.render.render(write_still=True); print('BUST', i, name)
