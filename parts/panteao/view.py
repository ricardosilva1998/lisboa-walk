# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the finished files with sun: python3 tools/slot.py blender -b --factory-startup -P parts/panteao/view.py -- [--far] --shots a,b --out parts/panteao/cache/x.png [--width 1200] [--samples 40]
Cameras in the building's frame: (angle seen from the middle, distance, height), look height, lens. a and b stand like photos 153 and 304."""
import math, pathlib, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent
def take(f, d): return sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d
CAM = dict(a=((219, 520, 58), 66, 190), b=((240, 118, 77), 58, 31), c=((186, 62, 33.6), 48, 24), d=((275, 900, -7), 60, 300), e=((262, 60, 33.2), 47, 24), f=((205, 40, 34.1), 44, 24), g=((230, 55, 80), 74, 45), h=((184, 38, 34.2), 42, 35), i=((200, 21.5, 61), 74, 16), j=((196, 78, 30.5), 52, 24))
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; s = bpy.context.scene; x, y, a0 = 1252.9, -272.2, 13.; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000
Z = 24.; me = bpy.data.meshes.new('g'); me.from_pydata([(x - 90, y - 90, Z), (x + 90, y - 90, Z), (x + 90, y + 90, Z), (x - 90, y + 90, Z)], [], [[0, 1, 2, 3]]); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.25, .23, .2, 1); me.materials.append(g); s.collection.objects.link(bpy.data.objects.new('g', me))
for n in ('far' if '--far' in sys.argv else 'part', 'floor'): bpy.ops.import_scene.gltf(filepath=str(HERE / f'{n}.glb'))
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 4.2; sun.data.color = (1, .87, .70); sun.data.angle = .01; s.collection.objects.link(sun); sun.rotation_euler = Vector((math.cos(math.radians(222)) * math.cos(.5), math.sin(math.radians(222)) * math.cos(.5), math.sin(.5))).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .48, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
s.render.engine = 'CYCLES'; s.cycles.samples = int(take('--samples', 40)); s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; W = int(take('--width', 1200)); s.render.resolution_x, s.render.resolution_y = W, W * 2 // 3
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('no GPU', e)
out = pathlib.Path(take('--out', str(HERE / 'cache/v.png'))).resolve()
for k in take('--shots', 'a,b').split(','):
    (a, d, h), look, mm = CAM[k]; a = math.radians(a + a0); cam.location = (x + d * math.cos(a), y + d * math.sin(a), h); cam.data.lens = mm; cam.rotation_euler = (Vector((x, y, look)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = str(out.with_stem(f'{out.stem}-{k}')); bpy.ops.render.render(write_still=True); print('RENDERED', s.render.filepath, flush=True)
