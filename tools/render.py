# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared test render, same light for everyone. One GPU render at a time (file lock).
blender -b --factory-startup -P tools/render.py -- --out /path/x.png [--parts calcada,road] [--cam fountain | --pos x,y,z --look x,y,z --mm 35] [--res 1280x853] [--samples 96] [--seconds 45]
Loads parts/<name>/part.blend (all collections in it). A plain ground stands in when calcada/road are not loaded."""
import argparse, fcntl, json, math, pathlib, sys
import bpy
from mathutils import Vector
ROOT = pathlib.Path(__file__).resolve().parent.parent
L = json.loads((ROOT / 'layout.json').read_text())
a = argparse.ArgumentParser()
a.add_argument('--out', required=True); a.add_argument('--parts', default='all'); a.add_argument('--cam', default='fountain')
a.add_argument('--pos'); a.add_argument('--look'); a.add_argument('--mm', type=float)
a.add_argument('--res', default='1280x853'); a.add_argument('--samples', type=int, default=96); a.add_argument('--seconds', type=float, default=45); a.add_argument('--ev', type=float, default=0)
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
lock = open(ROOT / '.render.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX)  # before loading: a waiting render must not hold memory
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
blends = sorted(ROOT.glob('parts/*/part.blend')) if o.parts == 'all' else [ROOT / 'parts' / p / 'part.blend' for p in o.parts.split(',') if p]
loaded = {b.parent.name for b in blends}
for b in blends:
    with bpy.data.libraries.load(str(b)) as (src, dst): dst.collections = src.collections
    top = {c for c in dst.collections if c} - {k for c in dst.collections if c for k in c.children}
    for c in top: s.collection.children.link(c)

def box(name, x0, x1, y0, y1, z0, z1, col):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); ob = bpy.context.object
    ob.name = name; ob.scale = (x1 - x0, y1 - y0, z1 - z0)
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); ob.data.materials.append(m)
if 'south' in loaded: L['context_blocks'][0]['box'][2] = -101   # the yellow corner house starts there
for i, b in enumerate(L['context_blocks']):
    if i == 0 and 'buildings' in loaded:   # leave a hole where the real facade stands
        box('ctx0a', -70, -46.8, b['box'][2], -76.5, 0, b['h'], (.55, .5, .4)); box('ctx0b', -70, -46.8, -28, 90, 0, b['h'], (.55, .5, .4)); continue
    if i and b['part'] in loaded: continue
    x0, x1, y0, y1 = b['box']; box(f'ctx{i}', x0, x1, y0, y1, 0, b['h'], (.55, .5, .4))
box('ground', -200, 200, -250, 250, -1, -0.02, (.25, .24, .22))
if 'calcada' not in loaded: box('square', -22.4, 23.2, -74.8, 74, -.02, .12, (.35, .34, .31)); box('pavement', -46.8, -33.4, -100, 74, -.02, .12, (.35, .34, .31))
if 'east' in loaded: box('pavement_east', 34.7, 48.4, -90, 88.7, -.02, .12, (.35, .34, .31))

w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
d = Vector(L['sun']['to_sun_xyz']).normalized()
sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = 0.06
grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4   # 40 % towards grey: Blender's sky alone turns shaded stone navy
nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
c = L['cameras'][o.cam]; V = lambda t, k: Vector([float(v) for v in t.split(',')]) if t else Vector(c[k])
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam
cam.location = V(o.pos, 'pos'); cam.data.lens = o.mm or c['mm']; cam.data.clip_end = 1000
cam.rotation_euler = (V(o.look, 'look') - cam.location).to_track_quat('-Z', 'Y').to_euler()
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.time_limit = o.seconds; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 64   # the default 8 turns water jets and leaf crowns black
r.resolution_x, r.resolution_y = map(int, o.res.split('x')); r.filepath = str(pathlib.Path(o.out).resolve()); r.image_settings.file_format = 'PNG'
# colour and exposure: parts/sky/build.py reads this line for the browser's table; after a change run it with -- --colour
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -0.05; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
v.exposure += o.ev   # shaded views: the browser's eye adaptation adds up to 2.2 stops (EYE_FS in app/shaders.js)
bpy.ops.render.render(write_still=True)
print('RENDERED', o.out, 'parts:', sorted(loaded))
