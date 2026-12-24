# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of this folder's .blend files, several views in one Blender run; same light and lens rules as tools/render.py.
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/preview.py -- --out <start of name> --scene station --views front,doors [--res 1280x853] [--samples 48]"""
import argparse, json, math, pathlib, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; LAY = json.loads((ROOT / 'layout.json').read_text())
VIEWS = {k: v for f in sorted(HERE.glob('views*.json')) for k, v in json.loads(f.read_text()).items()}                   # name: [camera, look at, lens mm, exposure stops]
a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--scene', default='station'); a.add_argument('--views', required=True); a.add_argument('--res', default='1280x853'); a.add_argument('--samples', type=int, default=48); o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
for n in o.scene.split(','):
    with bpy.data.libraries.load(str(HERE / n / 'part.blend')) as (src, dst): dst.collections = src.collections
    [s.collection.children.link(c) for c in dst.collections if c]
if 'square' not in o.scene:                                             # a plain sloping floor until the real one stands
    me = bpy.data.meshes.new('floor'); me.from_pydata([(-140, 60, .4), (60, 60, .2), (60, 200, 2.0), (-140, 200, 2.6)], [], [[0, 1, 2, 3]]); f = bpy.data.objects.new('floor', me); s.collection.objects.link(f); m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .40, .36, 1); me.materials.append(m)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(LAY['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
g = nt.nodes.new('ShaderNodeRGBToBW'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], g.inputs[0]); nt.links.new(sky.outputs[0], x.inputs[6]); nt.links.new(g.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1000
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.time_limit = 25; s.cycles.use_denoising = True; r.use_persistent_data = True; r.resolution_x, r.resolution_y = map(int, o.res.split('x')); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
for n in o.views.split(','):
    pos, look, mm, ev = VIEWS[n]; cam.location = pos; cam.data.lens = mm; cam.rotation_euler = (Vector(look) - cam.location).to_track_quat('-Z', 'Y').to_euler(); v.exposure = -.05 + ev; r.filepath = f'{o.out}{n}.jpg'; bpy.ops.render.render(write_still=True); print('RENDERED', n, flush=True)
