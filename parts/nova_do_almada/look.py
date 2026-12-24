# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Eye-height pictures of the ground (cams.json -> shots/): python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/nova_do_almada/look.py
part.glb in a low sun, with plain blocks where the map has houses (not ours: only so that the street reads as a street)."""
import bpy, json, math, pathlib
from mathutils import Vector
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(H / 'part.glb')); S = bpy.context.scene
wall = bpy.data.materials.new('block'); wall.use_nodes = True; wall.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .50, .40, 1)
D = json.loads((H / 'data/osm.json').read_text())
for p in [w['p'] for w in D['ways'] if 'building' in w['tags'] and len(w['p']) > 3] + [w['p'][0] for w in D['areas'] if 'building' in w['tags']]:
    if not any(-145 < x < -95 and -560 < y < -310 for x, y in p): continue
    p = p[:-1] if p[0] == p[-1] else p; n = len(p); V = [(x, y, z) for z in (-8, 24) for x, y in p]; m = bpy.data.meshes.new('block'); m.from_pydata(V, [], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]); m.materials.append(wall); S.collection.objects.link(bpy.data.objects.new('block', m))
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4; sun.color = (1, .96, .9); o = bpy.data.objects.new('sun', sun); S.collection.objects.link(o)
o.rotation_euler = Vector(json.loads((R / 'layout.json').read_text())['sun']['to_sun_xyz']).to_track_quat('Z', 'Y').to_euler()
S.world = w = bpy.data.worlds.new('sky'); w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.45, .6, .85, 1); bg.inputs['Strength'].default_value = .9
S.render.engine = 'CYCLES'; prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices(); S.cycles.device = 'GPU'
S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 1280, 853; S.render.image_settings.file_format = 'JPEG'
cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; c = bpy.data.objects.new('cam', cam); S.collection.objects.link(c); S.camera = c
for name, (eye, look, mm) in json.loads((H / 'cams.json').read_text()).items():
    cam.lens = mm; c.location = eye; c.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = str(H / f'shots/{name}.jpg'); bpy.ops.render.render(write_still=True)
