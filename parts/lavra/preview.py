# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Eye-level pictures of the whole place with the sun of layout.json, light and camera as in parts/sao_domingos/preview.py.
Before: build.py, and node parts/chiado/rows.mjs parts/lavra/data/houses.json parts/lavra/cache/rows.glb --near=0,0 --r 900
/usr/bin/lockf -k parts/sao_domingos/cache/.jobA.lock python3 tools/slot.py blender -b --factory-startup -P parts/lavra/preview.py -- --views foot,largo --ev 1 [--res 960x640] [--samples 48] -> cache/v_<name>.png"""
import argparse, json, math, pathlib, sys, bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; L = json.loads((HERE.parents[1] / 'layout.json').read_text()); VIEWS = json.loads((HERE / 'views.json').read_text())
a = argparse.ArgumentParser(); a.add_argument('--views', default=','.join(VIEWS)); a.add_argument('--ev', type=float, default=1.); a.add_argument('--res', default='960x640'); a.add_argument('--samples', type=int, default=40); o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
for n in ('floor', 'things', 'trees', 'car', 'cache/rows', '../avenida/no26', '../avenida/heritage'): bpy.ops.import_scene.gltf(filepath=str(HERE / f'{n}.glb'))
for m in bpy.data.materials:
    if m.name.startswith('rows_') and m.node_tree and 'glass' not in m.name: c = m.node_tree.nodes.new('ShaderNodeVertexColor'); m.node_tree.links.new(c.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def mat(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF'].inputs; p['Base Color'].default_value = (*c, 1); p['Roughness'].default_value = .9; return m
wall, roof = mat('body', (.66, .60, .48)), mat('roof', (.33, .13, .07))
for g in json.loads((HERE / 'data/gone.json').read_text()):      # near.js bodies(): plain walls and flat roofs
    n = len(g['p']); v = [(*p, g['z']) for p in g['p']] + [(*p, g['top']) for p in g['p']]; me = bpy.data.meshes.new('body'); me.from_pydata(v, [], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n) if k not in g['front']] + [tuple(range(n, 2 * n))]); me.materials.append(wall); me.materials.append(roof); me.polygons[-1].material_index = 1; s.collection.objects.link(bpy.data.objects.new('body', me))
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
g = nt.nodes.new('ShaderNodeRGBToBW'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], g.inputs[0]); nt.links.new(sky.outputs[0], mx.inputs[6]); nt.links.new(g.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1500; r = s.render; r.resolution_x, r.resolution_y = map(int, o.res.split('x'))
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.use_denoising = True; r.use_simplify = True; s.cycles.texture_limit_render = '1024'; r.image_settings.file_format = 'PNG'; r.use_persistent_data = True; v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20; v.exposure = -.05 + o.ev
for n in o.views.split(','): P, Q, mm = VIEWS[n]; P, Q = Vector(P), Vector(Q); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm; r.filepath = str(HERE / 'cache' / f'v_{n}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', n, flush=True)
