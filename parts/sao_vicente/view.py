# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of what build.py just built, in the same Blender run. -- [--far] --shots p,b --out parts/sao_vicente/cache/x.png [--width 1200] [--samples 40]
Cameras in the building's frame: (angle seen from the middle, distance, height), look height, lens. p stands exactly where photo alfama-castle-1179 was taken (cam.py)."""
import math, pathlib, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import shape
def take(f, d): return sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d
CAM = dict(a=((213.1, 406, 62), 80, 105), b=((190, 95, 58), 74, 24), c=((262, 420, 5), 66, 60), d=((226, 85, 90), 72, 24), e=((320, 170, 110), 66, 26), f=((180, 80, 53.2), 72, 20), g=((180.5, 63, 54.9), 63, 24), h=((197, 76, 54.3), 63, 22), i=((168, 70, 55.2), 68, 20), j=((150, 74, 55.4), 62, 22), p=((0, 0, 0), 0, 0))
s = bpy.context.scene; x, y, a0 = shape.PLACE; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000
('--far' in sys.argv or not (HERE / 'floor.glb').exists()) or bpy.ops.import_scene.gltf(filepath=str(HERE / 'floor.glb')); Z = 45.; me = bpy.data.meshes.new('g'); me.from_pydata([(x - 300, y - 300, Z), (x + 300, y - 300, Z), (x + 300, y + 300, Z), (x - 300, y + 300, Z)], [], [[0, 1, 2, 3]]); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.25, .23, .2, 1); me.materials.append(g); s.collection.objects.link(bpy.data.objects.new('g', me))
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 4.2; sun.data.color = (1, .87, .70); sun.data.angle = .01; s.collection.objects.link(sun); sun.rotation_euler = Vector((math.cos(math.radians(222)) * math.cos(.5), math.sin(math.radians(222)) * math.cos(.5), math.sin(.5))).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .48, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
s.render.engine = 'CYCLES'; s.cycles.samples = int(take('--samples', 40)); s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; W = int(take('--width', 1200)); s.render.resolution_x, s.render.resolution_y = W, W * 2 // 3
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('no GPU', e)
def photo(): t, q = math.radians(53.1), math.radians(5.1); cam.location = (664.8, -424.3, 36.); cam.data.lens = 36 * 3620 / 1280; cam.rotation_euler = Vector((math.sin(t) * math.cos(q), math.cos(t) * math.cos(q), math.sin(q))).to_track_quat('-Z', 'Y').to_euler()
out = pathlib.Path(take('--out', str(HERE / 'cache/v.png'))).resolve()
for k in take('--shots', 'a,b').split(','):
    (a, d, h), look, mm = CAM[k]; a = math.radians(a + a0); cam.location = (x + d * math.cos(a), y + d * math.sin(a), h); cam.data.lens = mm; cam.rotation_euler = (Vector((x, y, look)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); k == 'p' and photo(); s.render.filepath = str(out.with_stem(f'{out.stem}-{k}')); bpy.ops.render.render(write_still=True); print('RENDERED', s.render.filepath, flush=True)
if '--far' in sys.argv and '--single' not in sys.argv:          # one turn in the queue for both: the near version in a Blender of its own
    import subprocess; subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '-P', str(HERE / 'build.py'), '-P', str(HERE / 'view.py'), '--', '--shots', 'p,f,g,d,h', '--width', '1200', '--samples', '40', '--out', str(HERE / 'cache/near.png')], check=True)
