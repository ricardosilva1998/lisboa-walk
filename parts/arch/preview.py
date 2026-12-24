# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test picture from the camera of a real photo (cams.json) or a free one, light as in tools/render.py.
python3 tools/slot.py blender -b --factory-startup -P parts/arch/preview.py -- --out x.png --cam 488 [--blend part.blend] [--pos u,v,z --look u,v,z --mm 28] [--wide 960] [--samples 48] [--ev 0] [--clay]"""
import argparse, json, math, pathlib, sys, bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; L = json.loads((HERE.parents[1] / 'layout.json').read_text())
a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--cam', default='488'); a.add_argument('--blend', default='cache/far.blend'); a.add_argument('--pos'); a.add_argument('--look'); a.add_argument('--mm', type=float, default=28); a.add_argument('--wide', type=int, default=960); a.add_argument('--res', default='3x2'); a.add_argument('--samples', type=int, default=48); a.add_argument('--ev', type=float, default=0); a.add_argument('--clay', action='store_true'); o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
with bpy.data.libraries.load(str(HERE / o.blend)) as (src, dst): dst.collections = ['arch']
s.collection.children.link(dst.collections[0]); T = math.radians(1.0); W = Matrix.Translation((26.37, -633.75, 0)) @ Matrix.Rotation(-T, 4, 'Z')
def mat(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF'].inputs; p['Base Color'].default_value = (*c, 1); p['Roughness'].default_value = .9; return m
for n, box, c in (('ground', (-150, 150, -160, 150, -1, -.02), (.33, .31, .28)), ('w', (-20, -9.15, 7.6, 60, -.5, 15), (.55, .34, .08)), ('e', (9.15, 20, 7.6, 60, -.5, 15), (.55, .34, .08))):      # street and its first houses, only for the light
    bpy.ops.mesh.primitive_cube_add(size=1); q = bpy.context.object; x0, x1, y0, y1, z0, z1 = box; q.matrix_world = W @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)); q.data.materials.append(mat(n, c))
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
g = nt.nodes.new('ShaderNodeRGBToBW'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], g.inputs[0]); nt.links.new(sky.outputs[0], mx.inputs[6]); nt.links.new(g.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1000; r = s.render
if o.pos:
    P, Q = (W @ Vector([float(x) for x in t.split(',')]) for t in (o.pos, o.look)); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = o.mm; ww, hh = map(float, o.res.split('x'))
else:
    c = json.loads((HERE / 'cams.json').read_text())[o.cam]; (ww, hh), (u, v, e, h, p, k, f, sy) = c['size'], c['cam']; fw = Vector((math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p))); rt = Vector((math.cos(h), -math.sin(h), 0)); up = rt.cross(fw); R, U = rt * math.cos(k) + up * math.sin(k), up * math.cos(k) - rt * math.sin(k)
    cam.matrix_world = W @ Matrix.Translation((u, v, e)) @ Matrix((R, U, -fw)).transposed().to_4x4(); cam.data.lens = f / max(ww, hh) * 36; cam.data.shift_y = sy / max(ww, hh)
r.resolution_x = o.wide; r.resolution_y = round(o.wide * hh / ww)
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
if o.clay: s.view_layers[0].material_override = mat('clay', (.55, .53, .5))
r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.use_denoising = True; r.filepath = str(pathlib.Path(o.out).resolve()); r.image_settings.file_format = 'PNG'
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + o.ev; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20; bpy.ops.render.render(write_still=True); print('RENDERED', o.out)
